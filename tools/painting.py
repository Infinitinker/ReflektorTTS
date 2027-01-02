"""What tools/draw_icon.py paints with: shapes, and the layers of color, light and shade made from them.

A shape is a grayscale image, white where the shape is; a layer is a transparent image with one thing
painted on it. Both are CANVAS pixels square, so they combine without moving anything.
"""

import math
from collections.abc import Callable, Iterable, Sequence
from itertools import pairwise

from PIL import Image, ImageChops, ImageDraw, ImageFilter

CANVAS = 1024

type Color = tuple[int, int, int]
type Point = tuple[float, float]
type Box = tuple[float, float, float, float]
type Stops = Sequence[tuple[float, Color]]
"""The colors along a gradient, each with its place, from 0.0 to 1.0."""


def mix(start: Color, end: Color, t: float) -> Color:
    """The color between two others: start at 0.0, end at 1.0."""
    red, green, blue = (int(a + (b - a) * t) for a, b in zip(start, end, strict=True))
    return red, green, blue


def color_at(stops: Stops, t: float) -> Color:
    for (start, first), (end, second) in pairwise(stops):
        if t <= end:
            return mix(first, second, (t - start) / (end - start))
    return stops[-1][1]


def _shape(draw: Callable[[ImageDraw.ImageDraw], None]) -> Image.Image:
    shape = Image.new("L", (CANVAS, CANVAS), 0)
    draw(ImageDraw.Draw(shape))
    return shape


def ellipse(box: Box) -> Image.Image:
    return _shape(lambda draw: draw.ellipse(box, fill=255))


def hoop(box: Box, width: int) -> Image.Image:
    """The outline of an ellipse, width thick, inside its box."""
    return _shape(lambda draw: draw.ellipse(box, outline=255, width=width))


def rounded(box: Box, radius: float) -> Image.Image:
    return _shape(lambda draw: draw.rounded_rectangle(box, radius=radius, fill=255))


def stroke(points: Iterable[Point], width: int) -> Image.Image:
    """A line through points, with round ends."""
    path = [(round(x), round(y)) for x, y in points]

    def draw_line(draw: ImageDraw.ImageDraw) -> None:
        draw.line(path, fill=255, width=width, joint="curve")
        for x, y in (path[0], path[-1]):
            draw.ellipse((x - width / 2, y - width / 2, x + width / 2, y + width / 2), fill=255)

    return _shape(draw_line)


def lines(segments: Iterable[tuple[Point, Point]], width: int) -> Image.Image:
    """Separate straight lines, as of a mesh."""

    def draw_lines(draw: ImageDraw.ImageDraw) -> None:
        for segment in segments:
            draw.line(segment, fill=255, width=width)

    return _shape(draw_lines)


def curve(controls: Sequence[Point], steps: int) -> list[Point]:
    """The points of the Bézier curve with these control points, by De Casteljau's algorithm."""
    points = []
    for step in range(steps + 1):
        t = step / steps
        level = list(controls)
        while len(level) > 1:
            level = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for (x0, y0), (x1, y1) in pairwise(level)]
        points.append(level[0])
    return points


def shifted(points: Iterable[Point], dx: float, dy: float) -> list[Point]:
    return [(x + dx, y + dy) for x, y in points]


def across(points: Sequence[Point], index: int, width: float) -> tuple[Point, Point]:
    """The line of this width that crosses the path through points at one of them, at a right angle."""
    (x0, y0), (x1, y1) = points[index - 1], points[index + 1]
    angle = math.atan2(y1 - y0, x1 - x0)
    dx, dy = -math.sin(angle) * width / 2, math.cos(angle) * width / 2
    x, y = points[index]
    return (x - dx, y - dy), (x + dx, y + dy)


def both(first: Image.Image, second: Image.Image) -> Image.Image:
    """Where two shapes overlap."""
    return ImageChops.multiply(first, second)


def rows(shape: Image.Image, top: int, bottom: int) -> Image.Image:
    """The part of a shape from one row to another, the last one included."""
    return both(shape, _shape(lambda draw: draw.rectangle((0, top, CANVAS, bottom), fill=255)))


def grown(shape: Image.Image, width: int) -> Image.Image:
    return shape.filter(ImageFilter.MaxFilter(2 * width + 1))


def faded(shape: Image.Image, strength: float) -> Image.Image:
    return shape.point(lambda value: int(value * strength))


def fading_down(shape: Image.Image, top: float, bottom: float) -> Image.Image:
    """A shape that fades out from top to bottom."""
    fade = Image.new("L", (1, CANVAS))
    for y in range(CANVAS):
        fade.putpixel((0, y), max(0, min(255, int(255 * (1 - (y - top) / (bottom - top))))))
    return both(shape, fade.resize((CANVAS, CANVAS)))


def top_edge(shape: Image.Image, width: int) -> Image.Image:
    """The part of a shape within width of its upper outline."""
    return ImageChops.subtract(shape, ImageChops.offset(shape, 0, width))


def blank() -> Image.Image:
    return Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))


def paint(shape: Image.Image, color: Color) -> Image.Image:
    layer = blank()
    layer.paste((*color, 255), (0, 0), shape)
    return layer


def gradient(shape: Image.Image, stops: Stops, *, down: bool = False) -> Image.Image:
    """A shape in colors that change from its left side to its right, or from its top down."""
    left, top, right, bottom = bounds(shape)
    start, end = (top, bottom) if down else (left, right)
    strip = Image.new("RGBA", (1, CANVAS) if down else (CANVAS, 1))
    for place in range(CANVAS):
        t = max(0.0, min(1.0, (place - start) / (end - start)))
        strip.putpixel((0, place) if down else (place, 0), (*color_at(stops, t), 255))
    layer = blank()
    layer.paste(strip.resize((CANVAS, CANVAS)), (0, 0), shape)
    return layer


def soft(shape: Image.Image, color: Color, blur: float, strength: float = 1.0) -> Image.Image:
    """A blurred shape: a shadow, a glow or a shine."""
    return paint(faded(shape.filter(ImageFilter.GaussianBlur(blur)), strength), color)


def lit(shape: Image.Image, color: Color, width: int, *, reach: float = 1.0, strength: float = 1.0) -> Image.Image:
    """Light on a shape's upper edge, which fades out at reach, a part of the shape's height."""
    _, top, _, bottom = bounds(shape)
    edge = fading_down(top_edge(shape, width), top, top + (bottom - top) * reach)
    return paint(faded(edge, strength), color)


def stacked(layers: Iterable[Image.Image]) -> Image.Image:
    """Layers as one, the first at the back."""
    image = blank()
    for layer in layers:
        image = Image.alpha_composite(image, layer)
    return image


def bounds(shape: Image.Image) -> tuple[int, int, int, int]:
    box = shape.getbbox()
    if box is None:
        raise ValueError("The shape is empty: is it drawn outside the canvas?")
    return box
