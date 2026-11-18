"""The web viewer's window: a toolbar with Back, Forward, Reload and the address bar, above the
page. Esc stops a page loading; there is no Stop button, since the view cannot say when a page has
loaded: wxPython's WebView2 backend reports the navigations of the page's frames (its ads, say) as
the page's, and never says they ended."""

import logging
from collections.abc import Callable

import wx
import wx.html2

from reflektortts.web_viewer.address import address_for

HOME = "https://www.youtube.com/"

logger = logging.getLogger(__name__)


class Window(wx.Frame):
    def __init__(self, app_title: str) -> None:
        super().__init__(None, title=app_title, size=wx.Size(1280, 800))
        self._app_title = app_title
        self._toolbar = wx.Panel(self)
        self._back = self._button(wx.ART_GO_BACK, "Back (Alt+Left)", self._go_back)
        self._forward = self._button(wx.ART_GO_FORWARD, "Forward (Alt+Right)", self._go_forward)
        self._reload = self._button(wx.ART_REFRESH, "Reload (F5)", self._do_reload)
        self._address = wx.TextCtrl(self._toolbar, style=wx.TE_PROCESS_ENTER)
        self._address.Bind(wx.EVT_TEXT_ENTER, self._open_typed)
        row = wx.BoxSizer(wx.HORIZONTAL)
        for button in (self._back, self._forward, self._reload):
            row.Add(button, flag=wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, border=2)
        row.Add(self._address, proportion=1, flag=wx.ALIGN_CENTER_VERTICAL | wx.LEFT, border=4)
        self._toolbar.SetSizer(row)

        self._view = wx.html2.WebView.New(self, url=HOME)
        column = wx.BoxSizer(wx.VERTICAL)
        column.Add(self._toolbar, flag=wx.EXPAND | wx.ALL, border=4)
        column.Add(self._view, proportion=1, flag=wx.EXPAND)
        self.SetSizer(column)

        for event in (wx.html2.EVT_WEBVIEW_NAVIGATED, wx.html2.EVT_WEBVIEW_LOADED):
            self._view.Bind(event, lambda _event: self._follow_page())
        self._view.Bind(wx.html2.EVT_WEBVIEW_TITLE_CHANGED, self._on_title)
        self._view.Bind(wx.html2.EVT_WEBVIEW_NEWWINDOW, self._on_new_window)
        self._view.Bind(wx.html2.EVT_WEBVIEW_FULLSCREEN_CHANGED, self._on_full_screen)
        self._view.Bind(wx.html2.EVT_WEBVIEW_ERROR, self._on_error)
        self._bind_keys()
        self._follow_page()

    def _button(self, art: bytes, tooltip: str, action: Callable[[wx.Event], None]) -> wx.BitmapButton:
        bitmap = wx.ArtProvider.GetBitmapBundle(art, wx.ART_TOOLBAR)
        button = wx.BitmapButton(self._toolbar, bitmap=bitmap, style=wx.BORDER_NONE)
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

    def _open_typed(self, _event: wx.Event) -> None:
        address = address_for(self._address.GetValue())
        if address is not None:
            self._view.LoadURL(address)
            self._view.SetFocus()

    def _select_address(self, _event: wx.Event) -> None:
        self._address.SetFocus()
        self._address.SelectAll()

    def _follow_page(self) -> None:
        """Shows the page's address and whether it can go back or forward, also after a page such
        as YouTube's changes its address without loading."""
        if not self._address.HasFocus():
            self._address.ChangeValue(self._view.GetCurrentURL())
        self._back.Enable(self._view.CanGoBack())
        self._forward.Enable(self._view.CanGoForward())

    def _on_title(self, event: wx.html2.WebViewEvent) -> None:
        self.SetTitle(f"{event.GetString()} – {self._app_title}")
        self._follow_page()

    def _on_new_window(self, event: wx.html2.WebViewEvent) -> None:
        """Opens a link meant for a new window or tab in the page: the viewer shows one page."""
        self._view.LoadURL(event.GetURL())

    def _on_full_screen(self, event: wx.html2.WebViewEvent) -> None:
        """A video asks to fill the screen, or to stop."""
        full_screen = bool(event.GetInt())
        self._toolbar.Show(not full_screen)
        self.ShowFullScreen(full_screen)
        self.Layout()

    def _on_error(self, event: wx.html2.WebViewEvent) -> None:
        logger.warning("Could not load %s: %s", event.GetURL(), event.GetString())
