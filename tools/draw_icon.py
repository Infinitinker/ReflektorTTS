"""Draws ReflektorTTS's icon into src/reflektortts/icon.ico, and the README's copy into
docs/images/icon.png.

A studio microphone in a shock mount, with a pop filter on a gooseneck, before a round spotlight in
the overlay's warning orange; transparent outside the light. The pop filter stands between the
microphone and the person who speaks: its back is toward the microphone, on the left, and its cloth
looks right and to the front. At 32 px and less the details would blur, so those sizes show only the
microphone, bigger, with bars for its grille and a large lamp.

Each drawing is scaled to the light: its farthest solid point is at REACH of the light's radius,
measured from the center of the smallest circle around the drawing, which sits LIFT above the light's
center. The small drawing fills the light more, so it has SMALL_REACH and SMALL_LIFT. The stand leaves
the light on purpose, so the rows below COUNTED_ROWS don't count.

Run from the repository root after changing the drawing: python tools/draw_icon.py
"""

from pathlib import Path

import numpy as np
from painting import (
    CANVAS,
    Box,
    Color,
    Stops,
    across,
    both,
    color_at,
    curve,
    ellipse,
    faded,
    fading_down,
    gradient,
    grown,
    hoop,
    lines,
    lit,
    mix,
    paint,
    rounded,
    rows,
    shifted,
    soft,
    stacked,
    stroke,
    top_edge,
)
from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUTPUT = Path("src/reflektortts/icon.ico")
README_ICON = Path("docs/images/icon.png")
README_SIZE = 256
SIZES = (16, 24, 32, 48, 64, 128, 256)
SMALL = 32
"""Sizes up to this one get the small drawing."""

CENTER = CANVAS // 2
RADIUS = 500
"""The light's radius."""
REACH = 0.86
LIFT = 8
SMALL_REACH = 0.80
SMALL_LIFT = 24
COUNTED_ROWS = 850
SOLID = 150
"""Points more opaque than this are solid; shadows and glows are not."""
MEASURE_BLOCK = 4
HALF_SOLID = 128
"""A block counts as solid when at least half of it is."""

HOT_SPOT = (452, 352)
"""Where the light is brightest: behind the microphone's head."""
WARNING = (255, 191, 77)
"""kWarningColor of the settings panel, ImVec4(1.0, 0.75, 0.3)."""
LIGHT: Stops = ((0.0, (255, 227, 160)), (0.25, (255, 208, 116)), (0.6, WARNING))
"""The light's colors from the hot spot out; beyond the last one it deepens to LIGHT_EDGE."""
LIGHT_EDGE = (238, 159, 48)
LIGHT_RING = (191, 111, 16)
"""The darker edge, so the circle reads on light backgrounds too."""
RING_WIDTH = 14

OUTLINE = (8, 8, 10)
RIM = (255, 232, 186)
"""The light from behind, where it catches an upper edge."""
SHADOW = (90, 50, 0)
"""What the drawing casts on the light."""
LAMP = (255, 84, 72)
LAMP_GLOW = (255, 70, 58)

MICROPHONE_LEFT = 262
MICROPHONE_RIGHT = 476
MICROPHONE_CENTER = (MICROPHONE_LEFT + MICROPHONE_RIGHT) // 2
HEAD_TOP = 180
HEAD_BOTTOM = 470
MOUNT_ROWS = (520, 800)
"""The centers of the shock mount's two rings."""
POP_FILTER: Box = (506, 148, 930, 702)
"""The front of the pop filter's hoop."""
HOOP_DEPTH = 40

Layers = list[Image.Image]


def outlined(shape: Image.Image, fill: Image.Image, width: int = 4) -> Layers:
    return [paint(grown(shape, width), OUTLINE), fill]


def metal(shape: Image.Image, high: Color, low: Color = (20, 21, 26)) -> Image.Image:
    """A round metal part, lit from the left: high where the light falls, low in the shade."""
    return gradient(
        shape,
        ((0.0, low), (0.28, high), (0.5, mix(high, low, 0.55)), (0.85, low), (1.0, mix(high, low, 0.7))),
    )


def stand() -> Layers:
    pole = rounded((MICROPHONE_CENTER - 30, 840, MICROPHONE_CENTER + 30, 1100), 8)
    return outlined(pole, metal(pole, (92, 96, 110)))


def mount_back() -> Layers:
    """The halves of the shock mount's rings behind the microphone."""
    layers = []
    for y in MOUNT_ROWS:
        half = rows(mount_ring(y), 0, y)
        layers += [*outlined(half, paint(half, (20, 21, 26)), 3), lit(half, RIM, 6, strength=0.8)]
    return layers


def mount_front() -> Layers:
    """The shock mount's posts and the halves of its rings before the microphone."""
    layers = []
    for x in (190, 548):
        post = rounded((x - 12, MOUNT_ROWS[0], x + 12, MOUNT_ROWS[1]), 6)
        layers += outlined(post, metal(post, (112, 116, 130)), 3)
    for y in MOUNT_ROWS:
        half = rows(mount_ring(y), y, CANVAS)
        layers += [*outlined(half, paint(half, (40, 42, 50)), 3), lit(half, (150, 154, 170), 7, strength=0.9)]
    return layers


def mount_ring(y: int) -> Image.Image:
    return hoop((184, y - 50, 554, y + 50), 24)


def microphone() -> Layers:
    """The black body, its grille head and the steel band between them."""
    body = rounded((MICROPHONE_LEFT, HEAD_TOP, MICROPHONE_RIGHT, 866), 106)
    black: Stops = (
        (0.0, (14, 14, 18)),
        (0.24, (66, 69, 82)),
        (0.42, (36, 38, 46)),
        (0.8, (13, 13, 17)),
        (1.0, (34, 35, 42)),
    )
    band = rows(body, 452, 490)
    return [
        *outlined(body, gradient(body, black)),
        soft(rows(body, 800, CANVAS), (0, 0, 0), 20, 0.5),
        *grille(body),
        metal(band, (232, 236, 246), (66, 69, 80)),
        paint(rows(body, 488, 494), (6, 6, 8)),
        paint(rows(body, 449, 453), (20, 21, 26)),
        metal(rows(body, 318, 330), (196, 200, 214), (54, 57, 68)),  # The seam over the head.
        lit(body, RIM, 13, reach=0.5),
        *lamp(),
        *(
            paint(rounded((MICROPHONE_CENTER - 58, y, MICROPHONE_CENTER + 10, y + 8), 4), (84, 88, 102))
            for y in (672, 696, 720)
        ),
    ]


def grille(body: Image.Image) -> Layers:
    """The microphone's head: steel under a woven mesh, lighter at the top."""
    head = rows(body, 0, HEAD_BOTTOM)
    steel: Stops = (
        (0.0, (70, 73, 84)),
        (0.27, (214, 218, 230)),
        (0.5, (150, 154, 168)),
        (0.82, (62, 65, 76)),
        (1.0, (92, 96, 108)),
    )
    height = HEAD_BOTTOM - HEAD_TOP
    starts = range(-320, 320, 25)
    falling = [((MICROPHONE_LEFT + x, HEAD_TOP), (MICROPHONE_LEFT + x + height, HEAD_BOTTOM)) for x in starts]
    rising = [((MICROPHONE_RIGHT - x, HEAD_TOP), (MICROPHONE_RIGHT - x - height, HEAD_BOTTOM)) for x in starts]
    mesh = both(lines([*falling, *rising], 8), head)
    return [
        gradient(head, steel),
        paint(faded(mesh, 0.72), (34, 36, 44)),
        paint(faded(fading_down(head, HEAD_TOP, 300), 0.28), (255, 255, 255)),
    ]


def lamp() -> Layers:
    """The red light of a microphone that is on."""
    left, top = MICROPHONE_CENTER - 58, 596
    light = ellipse((left, top, left + 30, top + 30))
    return [
        soft(grown(light, 7), LAMP_GLOW, 24),
        *outlined(light, paint(light, LAMP), 5),
        soft(ellipse((left + 6, top + 4, left + 18, top + 16)), (255, 240, 230), 3),
    ]


def gooseneck() -> Layers:
    """The ribbed arm from the pop filter down to the clamp on the stand."""
    path = curve(((700, 752), (704, 900), (610, 985), (400, 956)), 80)
    arm = stroke(path, 34)
    ribs = range(3, 78, 3)
    return [
        soft(stroke(shifted(path, 10, 18), 34), SHADOW, 14, 0.5),
        *outlined(arm, paint(arm, (30, 31, 38))),
        soft(both(stroke(shifted(path, -5, -6), 9), arm), (190, 194, 210), 3, 0.9),
        *(paint(stroke(across(path, rib, 32), 4), (10, 10, 13)) for rib in ribs),
    ]


def clamp() -> Layers:
    """What holds the gooseneck on the stand, with its screw."""
    x = MICROPHONE_CENTER
    block = rounded((x - 50, 916, x + 62, 996), 18)
    screw = ellipse((x + 14, 938, x + 50, 974))
    return [
        *outlined(block, gradient(block, ((0.0, (74, 78, 92)), (1.0, (22, 23, 29))), down=True)),
        lit(block, RIM, 7, reach=0.6),
        gradient(screw, ((0.0, (150, 154, 170)), (1.0, (70, 74, 86))), down=True),
        paint(stroke(((x + 22, 962), (x + 42, 950)), 5), (20, 21, 26)),
    ]


def pop_filter() -> Layers:
    """The pop filter, turned to the right: its hoop goes back toward the microphone."""
    left, top, right, bottom = POP_FILTER
    side = ellipse(POP_FILTER)
    for depth in range(1, HOOP_DEPTH + 1):
        rise = depth * 0.15
        side = ImageChops.lighter(side, ellipse((left - depth, top - rise, right - depth, bottom - rise)))
    side_colors: Stops = (
        (0.0, (58, 61, 74)),
        (0.06, (30, 31, 39)),
        (0.2, (14, 14, 18)),
        (1.0, (14, 14, 18)),
    )
    front = ellipse(POP_FILTER)
    opening = ellipse((left + 30, top + 34, right - 30, bottom - 34))
    socket = rounded((664, 690, 736, 778), 16)
    return [
        soft(ImageChops.offset(side, -16, 26), SHADOW, 18, 0.45),
        *outlined(side, gradient(side, side_colors)),
        lit(side, RIM, 11, reach=0.6),
        gradient(front, ((0.0, (74, 78, 92)), (1.0, (24, 25, 31))), down=True),
        lit(front, (170, 174, 190), 7, reach=0.5),
        gradient(opening, ((0.0, (12, 12, 15)), (1.0, (44, 46, 56))), down=True),
        *cloth(opening),
        *outlined(socket, metal(socket, (150, 154, 170), (26, 27, 33))),
        paint(rounded((664, 724, 736, 732), 0), (10, 10, 13)),
    ]


def cloth(opening: Image.Image) -> Layers:
    """The pop filter's cloth, woven and a little shiny. It sits deep in the hoop, so the hoop's
    inner wall shows on its right."""
    left, top, right, bottom = POP_FILTER
    fabric = both(opening, ellipse((left + 12, top + 31, right - 48, bottom - 37)))
    threads = range(0, CANVAS, 15)
    weave = lines(
        [*(((x, 0), (x, CANVAS)) for x in threads), *(((0, y), (CANVAS, y)) for y in threads)],
        4,
    )
    return [
        gradient(fabric, ((0.0, (46, 45, 50)), (1.0, (25, 24, 28))), down=True),
        paint(faded(both(weave, fabric), 0.5), (16, 16, 20)),
        soft(both(ellipse((540, 190, 740, 470)), fabric), (150, 140, 130), 48, 0.42),
        paint(faded(top_edge(fabric, 14), 0.8), (6, 6, 8)),  # The hoop's shadow.
    ]


def detailed_drawing() -> Image.Image:
    return stacked(
        [
            *stand(),
            *mount_back(),
            *microphone(),
            *mount_front(),
            *gooseneck(),
            *clamp(),
            *pop_filter(),
        ]
    )


def small_drawing() -> Image.Image:
    """The microphone alone, big and bold."""
    pole = rounded((462, 800, 562, 1100), 10)
    body = rounded((318, 130, 706, 850), 194)
    black: Stops = ((0.0, (20, 20, 26)), (0.25, (74, 77, 92)), (0.5, (34, 36, 44)), (1.0, (14, 14, 18)))
    head = rows(body, 0, 486)
    steel: Stops = (
        (0.0, (120, 124, 138)),
        (0.28, (246, 248, 252)),
        (0.55, (190, 194, 206)),
        (1.0, (104, 108, 122)),
    )
    light = ellipse((450, 596, 574, 720))
    return stacked(
        [
            *outlined(pole, metal(pole, (92, 96, 110)), 8),
            *outlined(body, gradient(body, black), 10),
            gradient(head, steel),
            *(paint(rows(body, y, y + 26), (62, 65, 78)) for y in (250, 330, 410)),
            paint(rows(body, 486, 516), OUTLINE),
            lit(body, RIM, 22, reach=0.35),
            soft(grown(light, 7), LAMP_GLOW, 34),
            *outlined(light, paint(light, LAMP), 10),
            soft(ellipse((476, 612, 526, 656)), (255, 225, 215), 8),
        ]
    )


def enclosing_circle(drawing: Image.Image) -> tuple[float, float, float]:
    """The center and the radius of the smallest circle around a drawing's solid part.

    It is measured in blocks of MEASURE_BLOCK pixels, which is close enough: the radius is right to
    about a pixel. The center starts amid the outline and moves toward the farthest point, less each time.
    """
    alpha = drawing.getchannel("A").point(lambda value: 255 if value > SOLID else 0)
    alpha.paste(0, (0, COUNTED_ROWS, CANVAS, CANVAS))
    blocks = CANVAS // MEASURE_BLOCK
    solid = np.asarray(alpha.resize((blocks, blocks))) >= HALF_SOLID
    y = np.flatnonzero(solid.any(axis=1))
    first = solid[y].argmax(axis=1)
    last = blocks - 1 - solid[y, ::-1].argmax(axis=1)
    outline = (np.concatenate([np.column_stack([first, y]), np.column_stack([last, y])]) + 0.5) * MEASURE_BLOCK
    center = outline.mean(axis=0)
    for step in np.geomspace(0.1, 1e-6, 4000):
        farthest = outline[np.square(outline - center).sum(axis=1).argmax()]
        center += (farthest - center) * step
    return float(center[0]), float(center[1]), float(np.hypot(*(outline - center).T).max())


def fitted(drawing: Image.Image, *, reach: float, lift: int) -> Image.Image:
    """A drawing scaled and moved to its place in the light."""
    x, y, radius = enclosing_circle(drawing)
    scale = reach * RADIUS / radius
    # The transform goes from each point of the result to its point in the drawing.
    to_drawing = (1 / scale, 0, x - CENTER / scale, 0, 1 / scale, y - (CENTER - lift) / scale)
    return drawing.transform(drawing.size, Image.Transform.AFFINE, to_drawing, Image.Resampling.BICUBIC)


def spotlight() -> Image.Image:
    """The light, before it is cut to a circle."""
    image = Image.new("RGBA", (CANVAS, CANVAS), (*LIGHT_EDGE, 255))
    draw = ImageDraw.Draw(image)
    x, y = HOT_SPOT
    last, deepest = LIGHT[-1]
    steps = 160
    for step in range(steps, 0, -1):
        t = step / steps
        r = int(RADIUS * 1.3 * t)
        color = color_at(LIGHT, t) if t < last else mix(deepest, LIGHT_EDGE, ((t - last) / (1 - last)) ** 2)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(*color, 255))
    return image.filter(ImageFilter.GaussianBlur(6))


def icon(*, small: bool) -> Image.Image:
    """The whole icon at CANVAS pixels: the small drawing or the detailed one, in the light."""
    drawing = (
        fitted(small_drawing(), reach=SMALL_REACH, lift=SMALL_LIFT)
        if small
        else fitted(detailed_drawing(), reach=REACH, lift=LIFT)
    )
    circle = (CENTER - RADIUS, CENTER - RADIUS, CENTER + RADIUS, CENTER + RADIUS)
    ring = paint(hoop(circle, RING_WIDTH), LIGHT_RING)
    image = stacked([spotlight(), drawing, ring])
    image.putalpha(ellipse(circle))
    return image


def main() -> None:
    detailed, small = icon(small=False), icon(small=True)
    images = [(small if size <= SMALL else detailed).resize((size, size), Image.Resampling.LANCZOS) for size in SIZES]
    largest = images[-1]
    largest.save(OUTPUT, sizes=[(size, size) for size in SIZES], append_images=images[:-1])
    README_ICON.parent.mkdir(parents=True, exist_ok=True)
    detailed.resize((README_SIZE, README_SIZE), Image.Resampling.LANCZOS).save(README_ICON, optimize=True)
    print(f"Wrote {OUTPUT} and {README_ICON}")


if __name__ == "__main__":
    main()
