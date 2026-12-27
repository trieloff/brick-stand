"""Room for the Navigator: ZSA's side shell on the brick, or the core in our ring."""

import pytest
from build123d import Align, Cylinder, Pos

from brick import navigator as nav
from brick import voyager as v
from brick.config import Config
from brick.model import MIN_ROOF, SHELL_LEAD_IN, SHELL_POCKET_DEPTH, Brick

UP = (Align.CENTER, Align.CENTER, Align.MIN)


def overlap_and_gap(brick):
    o, top = brick.ring_centre(), brick.c.navigator_top
    keyboard = brick.keyboard(gap=0)
    # The core's collar, then its arms and ball.
    core = Pos(o.X, o.Y, top) * (Cylinder(22.45, 6, align=UP) + Pos(0, 0, 6) * Cylinder(17.5, 18, align=UP))
    hit = core & keyboard
    ring = Pos(o.X, o.Y, 0) * Cylinder(nav.OUTER, top, align=UP)
    return (hit.volume if hit else 0.0), ring.distance_to(keyboard)


@pytest.mark.parametrize("tent,tilt", [(30, 7.1), (38, 11), (45, 0)])
def test_side_shell_drops_in(tent, tilt):
    brick = Brick(Config(tent=tent, tilt=tilt))
    part, shell = brick.left(), brick.side_shell()
    assert 0.3 < part.distance_to(shell) < 0.5
    # The pocket is no deeper than it has to be: the shell nearly fills it.
    assert SHELL_POCKET_DEPTH + v.SIDE_SHELL_BOTTOM[0] + v.SIDE_SHELL_BOTTOM[1] * 133 < 0.6
    assert SHELL_LEAD_IN < SHELL_POCKET_DEPTH / 2


def test_side_shell_needs_the_pinky_pegs():
    with pytest.raises(ValueError, match="peg holes"):
        Brick(Config(tent=20, tilt=7)).left()


@pytest.mark.parametrize("tent,tilt", [(30, 0), (30, 4), (30, 7.1), (30, 11), (35, 7.1), (38, 11)])
def test_core_and_ring_clear_the_keyboard(tent, tilt):
    brick = Brick(Config(navigator="thumb", tent=tent, tilt=tilt))
    overlap, gap = overlap_and_gap(brick)
    assert overlap < 0.5
    assert gap > 1.5
    assert brick.deck_roof() >= MIN_ROOF


def test_too_flat_for_the_ring_says_so():
    with pytest.raises(ValueError, match="use at most"):
        Brick(Config(navigator="thumb", tent=20, tilt=7)).left()


def test_lower_ring_fits_a_lower_tent():
    assert Brick(Config(navigator="thumb", tent=20, tilt=7, navigator_top=20)).left().is_valid
