from math import asin, degrees, sin, radians

import pytest

from brick.config import Config
from brick.posture import Posture
from brick.voyager import PLATE_OUTLINE

ANGLES = [(30, 7.1), (30, 0), (38, 11), (12, 15)]


@pytest.mark.parametrize("tent,tilt", ANGLES)
def test_seat_is_the_plane_the_keyboard_lies_in(tent, tilt):
    p = Posture(Config(tent=tent, tilt=tilt))
    for x, y in PLATE_OUTLINE:
        q = p.desk(x, y)
        assert p.seat_height(q.X, q.Y) == pytest.approx(q.Z, abs=1e-9)


@pytest.mark.parametrize("tent,tilt", ANGLES)
def test_lowest_corner_just_clears_the_desk(tent, tilt):
    c = Config(tent=tent, tilt=tilt)
    assert min(Posture(c).desk(x, y).Z for x, y in PLATE_OUTLINE) == pytest.approx(c.clearance)


def test_tent_is_the_angle_across_the_real_board():
    # The width is the hypotenuse: rise = width * sin(tent).
    p = Posture(Config(tent=30, tilt=0))
    assert p.desk(137.85, 60).Z - p.desk(0, 60).Z == pytest.approx(137.85 * sin(radians(30)))
    assert degrees(asin(79 / 137.85)) == pytest.approx(35.0, abs=0.1)  # what 79 mm really means
