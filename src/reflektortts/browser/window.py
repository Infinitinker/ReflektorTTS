"""The browser's window: a toolbar with Back, Forward, Reload and the address bar, above the
page. The toolbar follows the page by asking it for its address a few times a second, since pages
such as YouTube's change their address without loading and the view tells nothing of it.

Esc stops a page loading; there is no Stop button, since the view cannot say when a page has loaded:
wxPython's WebView2 backend reports the navigations of the page's frames (its ads, say) as the
page's, and never says they ended."""

import logging
from collections.abc import Callable

import wx
import wx.html2

from reflektortts.browser.address import address_for
from reflektortts.browser.address_bar import AddressBar
from reflektortts.browser.captions import HANDLER, Captions, page_script
from reflektortts.browser.icons import app_icons, icon

HOME = "https://www.youtube.com/"

DEFAULT_SIZE = wx.Size(1280, 800)
"""The window's size at 100% scaling, room for YouTube's video beside its list of videos; smaller on
a screen without room for it."""

MINIMUM_SIZE = wx.Size(480, 360)
"""The smallest the window can be made at 100% scaling, its frame included: the toolbar, and below it
a 16:9 video of about 480 by 270, under which YouTube switches to its narrow layout."""

FOLLOW_MS = 250
"""How often the toolbar asks the page for its address."""

logger = logging.getLogger(__name__)


class Window(wx.Frame):
    def __init__(self, app_name: str, captions: Captions) -> None:
        self._name = f"{app_name} browser"
        super().__init__(None, title=self._name)
        self.SetIcons(app_icons())
        self._size_to_screen()
        # The toolbar has the page's background, with a line below it, as browsers' toolbars do.
        self._toolbar = wx.Panel(self)
        self._toolbar.SetBackgroundColour(wx.SystemSettings.GetColour(wx.SYS_COLOUR_WINDOW))
        self._back = self._button("back", "Back (Alt+Left)", self._go_back)
        self._forward = self._button("forward", "Forward (Alt+Right)", self._go_forward)
        self._reload = self._button("reload", "Reload (F5)", self._do_reload)
        self._address = AddressBar(self._toolbar, self._open_typed)
        row = wx.BoxSizer(wx.HORIZONTAL)
        for button in (self._back, self._forward, self._reload):
            row.Add(button, flag=wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, border=self.FromDIP(6))
        row.Add(self._address, proportion=1, flag=wx.ALIGN_CENTER_VERTICAL | wx.LEFT, border=self.FromDIP(4))
        padding = wx.BoxSizer(wx.VERTICAL)
        padding.Add(row, flag=wx.EXPAND | wx.ALL, border=self.FromDIP(6))
        self._toolbar.SetSizer(padding)

        # Without a border of its own: the window's frame and the line above it are enough.
        self._view = wx.html2.WebView.New(self, style=wx.BORDER_NONE)
        self._captions = captions
        # Before the first page, so the page script runs in it too.
        if not (self._view.AddScriptMessageHandler(HANDLER) and self._view.AddUserScript(page_script())):
            logger.warning("The web view does not run the page script: captions cannot be read")
        self._view.LoadURL(HOME)
        self._line = wx.Panel(self, size=wx.Size(-1, self.FromDIP(1)))
        self._line.SetBackgroundColour(wx.SystemSettings.GetColour(wx.SYS_COLOUR_3DLIGHT))
        column = wx.BoxSizer(wx.VERTICAL)
        column.Add(self._toolbar, flag=wx.EXPAND)
        column.Add(self._line, flag=wx.EXPAND)
        column.Add(self._view, proportion=1, flag=wx.EXPAND)
        self.SetSizer(column)

        self._view.Bind(wx.html2.EVT_WEBVIEW_TITLE_CHANGED, self._on_title)
        self._view.Bind(wx.html2.EVT_WEBVIEW_NEWWINDOW, self._on_new_window)
        self._view.Bind(wx.html2.EVT_WEBVIEW_FULLSCREEN_CHANGED, self._on_full_screen)
        self._view.Bind(wx.html2.EVT_WEBVIEW_ERROR, self._on_error)
        self._view.Bind(
            wx.html2.EVT_WEBVIEW_SCRIPT_MESSAGE_RECEIVED, lambda event: self._captions.receive(event.GetString())
        )
        self._bind_keys()
        self._following = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, lambda _event: self._follow_page(), self._following)
        self._following.Start(FOLLOW_MS)
        self._follow_page()

    def come_forward(self) -> None:
        """Shows the window in front, restored if it was minimized, as asked by a browser started again."""
        if self.IsIconized():
            self.Iconize(iconize=False)
        self.Show()
        self.Raise()

    def _size_to_screen(self) -> None:
        """Gives the window its default size, or the screen's usable area if that is smaller, and
        centers it."""
        area = wx.Display().GetClientArea()
        size = self.FromDIP(DEFAULT_SIZE)
        self.SetMinSize(self.FromDIP(MINIMUM_SIZE))
        self.SetSize(wx.Size(min(size.width, area.width), min(size.height, area.height)))
        self.Centre()

    def _button(self, name: str, tooltip: str, action: Callable[[wx.Event], None]) -> wx.BitmapButton:
        """A flat button with the icon called name: in the text's color, the system's accent color
        under the mouse, and gray when it cannot be used."""
        button = wx.BitmapButton(
            self._toolbar,
            bitmap=icon(name, wx.SystemSettings.GetColour(wx.SYS_COLOUR_WINDOWTEXT)),
            style=wx.BORDER_NONE,
        )
        button.SetBackgroundColour(self._toolbar.GetBackgroundColour())
        button.SetBitmapCurrent(icon(name, wx.SystemSettings.GetColour(wx.SYS_COLOUR_HOTLIGHT)))
        button.SetBitmapDisabled(icon(name, wx.SystemSettings.GetColour(wx.SYS_COLOUR_GRAYTEXT)))
        button.SetToolTip(tooltip)
        button.Bind(wx.EVT_BUTTON, action)
        return button

    def _bind_keys(self) -> None:
        """The shortcuts, while the focus is outside the page: the page has its own for Back,
        Forward and Reload."""
        keys = [
            (wx.ACCEL_ALT, wx.WXK_LEFT, self._go_back),
            (wx.ACCEL_ALT, wx.WXK_RIGHT, self._go_forward),
            (wx.ACCEL_NORMAL, wx.WXK_F5, self._do_reload),
            (wx.ACCEL_NORMAL, wx.WXK_ESCAPE, self._do_stop),
            (wx.ACCEL_CTRL, ord("L"), self._select_address),
            (wx.ACCEL_ALT, ord("D"), self._select_address),
            (wx.ACCEL_NORMAL, wx.WXK_F6, self._select_address),
        ]
        entries = []
        for flags, key, action in keys:
            command = wx.NewIdRef()  # type: ignore[no-untyped-call]  # Untyped in wxPython's stubs.
            self.Bind(wx.EVT_MENU, action, id=command)
            entries.append(wx.AcceleratorEntry(flags, key, command))
        self.SetAcceleratorTable(wx.AcceleratorTable(entries))

    def _go_back(self, _event: wx.Event) -> None:
        if self._view.CanGoBack():
            self._view.GoBack()

    def _go_forward(self, _event: wx.Event) -> None:
        if self._view.CanGoForward():
            self._view.GoForward()

    def _do_reload(self, _event: wx.Event) -> None:
        self._view.Reload()

    def _do_stop(self, _event: wx.Event) -> None:
        self._view.Stop()

    def _open_typed(self, typed: str) -> None:
        address = address_for(typed)
        if address is not None:
            self._view.LoadURL(address)
            self._view.SetFocus()

    def _select_address(self, _event: wx.Event) -> None:
        self._address.select()

    def _follow_page(self) -> None:
        """Shows the page's address and whether it can go back or forward."""
        self._address.show(self._view.GetCurrentURL())
        self._back.Enable(self._view.CanGoBack())
        self._forward.Enable(self._view.CanGoForward())

    def _on_title(self, event: wx.html2.WebViewEvent) -> None:
        self.SetTitle(f"{event.GetString()} – {self._name}")

    def _on_new_window(self, event: wx.html2.WebViewEvent) -> None:
        """Opens a link meant for a new window or tab in the page: the viewer shows one page."""
        self._view.LoadURL(event.GetURL())

    def _on_full_screen(self, event: wx.html2.WebViewEvent) -> None:
        """A video asks to fill the screen, or to stop."""
        full_screen = bool(event.GetInt())
        self._toolbar.Show(not full_screen)
        self._line.Show(not full_screen)
        self.ShowFullScreen(full_screen)
        self.Layout()

    def _on_error(self, event: wx.html2.WebViewEvent) -> None:
        logger.warning("Could not load %s: %s", event.GetURL(), event.GetString())
