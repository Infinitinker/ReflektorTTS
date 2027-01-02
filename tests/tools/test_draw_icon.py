"""The icon tools/draw_icon.py draws: how far each drawing reaches in the light, and the files it wrote."""

import math
from collections.abc import Callable
from pathlib import Path

import numpy as np
import pytest
from draw_icon import (
    COUNTED_ROWS,
    LIFT,
    OUTPUT,
    REACH,
    README_ICON,
    SIZES,
    SMALL_LIFT,
    SMALL_REACH,
    SOLID,
    detailed_drawing,
    enclosing_circle,
    fitted,
    small_drawing,
)
from painting import CANVAS, ellipse, paint, rounded, stacked
from PIL import Image
from PIL.IcoImagePlugin import IcoFile

ROOT = Path(__file__).parents[2]
BLACK = (0, 0, 0)


@pytest.mark.parametrize(
    ("draw", "reach", "lift", "farthest", "center"),
    [(detailed_drawing, REACH, LIFT, 430, (512, 504)), (small_drawing, SMALL_REACH, SMALL_LIFT, 400, (512, 488))],
    ids=["detailed", "small"],
)
def test_a_drawing_reaches_its_part_of_the_lights_radius(
    draw: Callable[[], Image.Image], reach: float, lift: int, farthest: int, center: tuple[int, int]
) -> None:
    drawing = draw()
    _, y, radius = enclosing_circle(drawing)
    counted = int(center[1] + (COUNTED_ROWS - y) * farthest / radius)

    alpha = np.asarray(fitted(drawing, reach=reach, lift=lift).getchannel("A"))
    rows, columns = np.nonzero(alpha[:counted] > SOLID)

    distances = np.hypot(columns + 0.5 - center[0], rows + 0.5 - center[1])
    assert distances.max() == pytest.approx(farthest, abs=2)


def test_the_circle_around_a_drawing_is_the_smallest() -> None:
    # Dots at the corners of a flat triangle: its longest side is the circle's diameter.
    dots = [ellipse((x - 3, y - 3, x + 3, y + 3)) for x, y in ((200, 300), (800, 300), (400, 400))]

    x, y, radius = enclosing_circle(stacked(paint(dot, BLACK) for dot in dots))

    assert math.dist((x, y), (500, 300)) < 4
    assert radius == pytest.approx(303, abs=4)


def test_the_stand_below_the_counted_rows_does_not_count() -> None:
    body = paint(ellipse((312, 212, 712, 612)), BLACK)
    stand = paint(rounded((500, COUNTED_ROWS + 1, 524, CANVAS), 0), BLACK)

    assert enclosing_circle(stacked([body, stand])) == enclosing_circle(body)


def test_the_icon_file_holds_every_size_round_with_a_transparent_outside() -> None:
    with (ROOT / OUTPUT).open("rb") as file:
        icon = IcoFile(file)

        assert icon.sizes() == {(size, size) for size in SIZES}
        for size in SIZES:
            alpha = np.asarray(icon.getimage((size, size)).convert("RGBA").getchannel("A"))
            assert alpha[[0, 0, -1, -1], [0, -1, 0, -1]].max() == 0
            assert alpha[size // 2, size // 2] == 255


def test_the_readmes_icon_is_the_icon_files_largest() -> None:
    with (ROOT / OUTPUT).open("rb") as file, Image.open(ROOT / README_ICON) as readme:
        largest = IcoFile(file).getimage((256, 256)).convert("RGBA")

        assert np.array_equal(np.asarray(readme.convert("RGBA")), np.asarray(largest))
