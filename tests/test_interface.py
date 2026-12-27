"""The numbers we mount to, held against ZSA's own plate."""

from functools import cache
from pathlib import Path

import numpy as np
import pytest
import trimesh
from shapely.geometry import Polygon

from brick import voyager as v
from brick.config import Config
from brick.model import Brick

PLATE = Path(__file__).resolve().parent.parent / "reference" / "bottom_plate_left.STL"


@cache
def holes():
    section = trimesh.load(PLATE).section(plane_origin=[0, 0, 0.6], plane_normal=[0, 0, 1])
    found = []
    for loop in section.discrete:
        p = loop[:-1, :2]
        a = np.c_[2 * p, np.ones(len(p))]
        c = np.linalg.lstsq(a, (p**2).sum(1), rcond=None)[0]
        r = np.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)
        if np.abs(np.linalg.norm(p - c[:2], axis=1) - r).max() < 0.03:
            found.append((c[0], c[1], 2 * r))
    return found


def hole_at(x, y):
    return min(holes(), key=lambda h: np.hypot(h[0] - x, h[1] - y))


@pytest.mark.parametrize("place", v.PEG_HOLES + v.PINKY_PEG_HOLES)
def test_pegs_meet_their_holes(place):
    x, y, d = hole_at(*place)
    assert np.hypot(x - place[0], y - place[1]) < 0.02
    assert d == pytest.approx(v.PEG_HOLE_DIAMETER, abs=0.02)
    assert 0.2 <= d - v.PEG_DIAMETER <= 0.5


def test_pinky_pegs_stay_within_the_plate():
    assert v.PINKY_PEG_HEIGHT <= v.PLATE_THICKNESS


@pytest.mark.parametrize("sx", (-1, 1))
@pytest.mark.parametrize("sy", (-1, 1))
def test_tripod_pins_stand_on_a_30_mm_square(sx, sy):
    cx, cy = v.TRIPOD_CENTRE
    h = v.TRIPOD_PIN_SQUARE / 2
    x, y, d = hole_at(cx + sx * h, cy + sy * h)
    assert np.hypot(x - cx - sx * h, y - cy - sy * h) < 0.02
    assert d == pytest.approx(v.TRIPOD_PIN_HOLE_DIAMETER, abs=0.02)


@pytest.mark.parametrize("tent,tilt", [(30, 0), (30, 7.1), (38, 11), (15, 3)])
def test_the_brick_hides_under_the_plate(tent, tilt):
    brick = Brick(Config(tent=tent, tilt=tilt, navigator="none"))
    plate = Polygon([(q.X, q.Y) for q in (brick.p.desk(x, y) for x, y in v.PLATE_OUTLINE)])
    wire = brick.outline().faces()[0].outer_wire()
    plan = Polygon([(q.X, q.Y) for q in (wire @ (i / 600) for i in range(600))])
    assert plate.buffer(-0.7).contains(plan)
