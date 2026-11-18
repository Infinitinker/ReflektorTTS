"""The address bar: the page's address in a rounded field, with a padlock for a secure page or a globe
for any other. It shows the page's address until the user types in it; Enter opens what they typed,
and leaving it puts the page's address back."""

from collections.abc import Callable

import wx

from reflektortts.browser.icons import icon

BADGE = wx.Size(16, 16)
"""The padlock's or the globe's size at 100% scaling."""

BADGE_LEFT = 12
"""How far the badge is from the field's left end, at 100% scaling."""

HEIGHT = 34
"""The field's height at 100% scaling."""

SHADE = 0.07
"""How far the field's gray goes from the window's color towards the text's."""


class AddressBar(wx.Panel):
    def __init__(self, parent: wx.Window, open_address: Callable[[str], None]) -> None:
        # Painted whole on each resize: the rounded ends move with the width.
        super().__init__(parent, size=wx.Size(-1, parent.FromDIP(HEIGHT)), style=wx.FULL_REPAINT_ON_RESIZE)
        self.SetBackgroundStyle(wx.BG_STYLE_PAINT)
        self._open_address = open_address
        self._page_address = ""
        window = wx.SystemSettings.GetColour(wx.SYS_COLOUR_WINDOW)
        self._focused_fill = window
        self._fill = _mix(window, wx.SystemSettings.GetColour(wx.SYS_COLOUR_WINDOWTEXT), SHADE)
        self._outline = wx.SystemSettings.GetColour(wx.SYS_COLOUR_HOTLIGHT)
        gray = wx.SystemSettings.GetColour(wx.SYS_COLOUR_GRAYTEXT)
        self._badges = {secure: icon("lock" if secure else "globe", gray, BADGE) for secure in (True, False)}

        self._text = wx.TextCtrl(self, style=wx.TE_PROCESS_ENTER | wx.BORDER_NONE)
        self._text.SetBackgroundColour(self._fill)
        self._text.Bind(wx.EVT_TEXT_ENTER, self._on_enter)
        self._text.Bind(wx.EVT_SET_FOCUS, self._on_focus)
        self._text.Bind(wx.EVT_KILL_FOCUS, self._on_focus_lost)
        row = wx.BoxSizer(wx.HORIZONTAL)
        # The badge is painted in the space left of the text.
        row.AddSpacer(self.FromDIP(BADGE_LEFT) + self.FromDIP(BADGE.width) + self.FromDIP(8))
        row.Add(self._text, proportion=1, flag=wx.ALIGN_CENTER_VERTICAL)
        row.AddSpacer(self.FromDIP(14))
        self.SetSizer(row)

        self.Bind(wx.EVT_PAINT, self._on_paint)
        self.Bind(wx.EVT_LEFT_DOWN, lambda _event: self.select())

    def show(self, address: str) -> None:
        """Shows the page's address, unless the user is typing in the field."""
        if address == self._page_address:
            return
        self._page_address = address
        if not self._text.HasFocus():
            self._put_back()
        self.Refresh()

    def select(self) -> None:
        """Puts the focus in the field, with all its text selected to type over."""
        self._text.SetFocus()
        self._text.SelectAll()

    def _on_enter(self, _event: wx.CommandEvent) -> None:
        self._open_address(self._text.GetValue())

    def _on_focus(self, event: wx.FocusEvent) -> None:
        # After the click that gave the focus has placed the caret, as browsers do.
        wx.CallAfter(self._text.SelectAll)
        self._text.SetBackgroundColour(self._focused_fill)
        self.Refresh()
        event.Skip()

    def _on_focus_lost(self, event: wx.FocusEvent) -> None:
        self._put_back()
        self._text.SetBackgroundColour(self._fill)
        self.Refresh()
        event.Skip()

    def _put_back(self) -> None:
        """Shows the page's address from its start, as a long one is read."""
        self._text.ChangeValue(self._page_address)
        self._text.SetInsertionPoint(0)

    def _on_paint(self, _event: wx.PaintEvent) -> None:
        """A rounded field: gray, or with the window's color and an outline in the accent color while
        the user types in it."""
        dc = wx.AutoBufferedPaintDC(self)
        dc.SetBackground(wx.Brush(self.GetParent().GetBackgroundColour()))
        dc.Clear()
        context = wx.GraphicsContext.Create(dc)
        width, height = self.GetClientSize().Get()
        focused = self._text.HasFocus()
        line = self.FromDIP(2) if focused else 0
        context.SetPen(wx.Pen(self._outline, line) if focused else wx.TRANSPARENT_PEN)
        context.SetBrush(wx.Brush(self._focused_fill if focused else self._fill))
        inner = height - line
        context.DrawRoundedRectangle(line / 2, line / 2, width - line, inner, inner / 2)
        secure = self._page_address.startswith("https://")
        badge = self._badges[secure].GetBitmapFor(self)
        size = self.FromDIP(BADGE.width)
        context.DrawBitmap(badge, self.FromDIP(BADGE_LEFT), (height - size) / 2, size, size)


def _mix(color: wx.Colour, other: wx.Colour, amount: float) -> wx.Colour:
    """color moved amount (0 to 1) of the way towards other."""
    channels = zip(color.Get(includeAlpha=False), other.Get(includeAlpha=False), strict=True)
    return wx.Colour(*(round(own + (to - own) * amount) for own, to in channels))
