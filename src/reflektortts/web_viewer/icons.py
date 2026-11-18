"""The toolbar's icons: line drawings in SVG, drawn for ReflektorTTS, in a color of the system's, so
they are sharp at any display scaling and fit light and dark themes."""

import wx

SIZE = wx.Size(20, 20)
"""An icon's size at 100% scaling; wx scales the drawing to the display."""

DRAWINGS = {
    "back": "M20 12H4M10 6l-6 6 6 6",
    "forward": "M4 12h16M14 6l6 6-6 6",
    "reload": "M19.5 12a7.5 7.5 0 1 1-2.2-5.3M19.5 4v4h-4",
}
"""Each icon's SVG path on a grid of 24 by 24, drawn as a line."""

SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
    'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="{path}"/></svg>'
)


def icon(name: str, color: wx.Colour) -> wx.BitmapBundle:
    """The icon called name (a key of DRAWINGS), drawn in color."""
    svg = SVG.format(color=color.GetAsString(wx.C2S_HTML_SYNTAX), path=DRAWINGS[name])
    bundle: wx.BitmapBundle = wx.BitmapBundle.FromSVG(svg.encode(), SIZE)  # type: ignore[call-overload]  # Takes bytes: its stubs say str.
    return bundle
