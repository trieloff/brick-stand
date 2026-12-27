"""The finished parts: closed, clear of the keyboard, thick enough, steady."""

from functools import cache
from math import cos, pi, sin

import pytest
import trimesh
from build123d import Align, Box, Cylinder, Pos, export_stl
from shapely.affinity import affine_transform
from shapely.geometry import MultiPoint, Point, Polygon

from brick.config import Config
from brick.model import Brick
from brick.voyager import PLATE_OUTLINE, SIDE_SHELL_BALL

VARIANTS = {
    "shell": Config(),
    "shell-steel": Config(process="steel"),
    "shell-discs": Config(magnets="discs"),
    "shell-30": Config(tent=30, tilt=7.1),
    "shell-45": Config(tent=45, tilt=0),
    "thumb": Config(navigator="thumb"),
    "thumb-steel": Config(navigator="thumb", process="steel"),
    "thumb-30": Config(navigator="thumb", tent=30, tilt=7.1),
    "thumb-low": Config(navigator="thumb", tent=20, tilt=7.1, navigator_top=20),
    "none": Config(navigator="none"),
    "none-30": Config(navigator="none", tent=30, tilt=7.1),
}
each = pytest.mark.parametrize("name", VARIANTS)


@cache
def built(name):
    brick = Brick(VARIANTS[name])
    return brick, brick.left()


@each
def test_one_valid_solid(name):
    _, part = built(name)
    assert part.is_valid
    assert len(part.solids()) == 1


@each
def test_stl_is_watertight(name, tmp_path):
    _, part = built(name)
    export_stl(part, str(tmp_path / "a.stl"), tolerance=0.02, angular_tolerance=0.1)
    mesh = trimesh.load(tmp_path / "a.stl")
    mesh.merge_vertices(digits_vertex=5)
    assert mesh.is_watertight
    assert mesh.volume == pytest.approx(part.volume, rel=2e-3)


@each
def test_only_the_pegs_enter_the_keyboard(name):
    brick, part = built(name)
    hit = part & brick.keyboard(gap=0)
    pegs = sum((peg & brick.keyboard(gap=0)).volume for peg in brick.pegs())
    assert (hit.volume if hit else 0) == pytest.approx(pegs, abs=0.5)


def test_halves_are_mirror_images():
    left, right = (Brick(Config(side=side)).build() for side in ("left", "right"))
    assert right.volume == pytest.approx(left.volume)
    assert (right.center().X, right.center().Y) == pytest.approx((-left.center().X, left.center().Y))


def thin_parts(mesh, origin, normal):
    """The pieces of a section that are under 2 mm wide."""
    flat, m = mesh.section(plane_origin=origin, plane_normal=normal).to_2D()
    for area in flat.polygons_full:
        area = affine_transform(area, [m[0, 0], m[0, 1], m[1, 0], m[1, 1], m[0, 3], m[1, 3]])
        thin = area.difference(area.buffer(-1.0).buffer(1.02))
        yield from (g for g in getattr(thin, "geoms", [thin]) if g.area > 1.5 and g.buffer(-0.15).area > 0.5)


@each
def test_no_thin_walls(name, tmp_path):
    """Nothing under 2 mm wide, but for the Navigator's cable catch: 1.5 by design."""
    brick, part = built(name)
    export_stl(part, str(tmp_path / "a.stl"), tolerance=0.05, angular_tolerance=0.2)
    mesh = trimesh.load(tmp_path / "a.stl")
    catch = Point(0, 0).buffer(0)
    if brick.c.navigator == "thumb":
        at = brick.ring_centre() + brick.mouth_direction() * 22.5
        catch = Point(at.X, at.Y).buffer(3.6)
    for z in (brick.c.base + 1, brick.c.base + 6, 15, 25, 28):
        thin = [g for g in thin_parts(mesh, [0, 0, z], [0, 0, 1])
                if not (brick.c.navigator == "thumb" and z > brick.core + 7 and catch.contains(g))]
        assert not thin, f"z={z}: {[tuple(round(c, 1) for c in g.bounds) for g in thin]}"
    if brick.c.navigator == "shell":  # the seat's islands, beside the pocket
        pocket = brick.p.desk(90, 0).X  # nearer the nose, such a slice runs out through the base
        for depth in (1, 3.5):
            thin = [g for g in thin_parts(mesh, list(brick.p.desk(0, 0, -depth)), list(brick.p.ez))
                    if g.bounds[2] > pocket]
            assert not thin, f"{depth} below the seat: {[tuple(round(c, 1) for c in g.bounds) for g in thin]}"


@each
def test_magnets_keep_a_floor_over_the_cables(name):
    brick, part = built(name)
    depth = 4.75 + 1.8 if brick.c.magnets == "legs" else 2.1
    for x, y in brick.magnet_places():
        floor = brick.p.plane(x, y) * Pos(0, 0, -depth) * Cylinder(3, 1.2, align=(Align.CENTER, Align.CENTER, Align.MAX))
        assert (part & floor).volume == pytest.approx(floor.volume, rel=0.01)


@each
def test_magnets_have_walls_all_round(name):
    brick, part = built(name)
    radius, depth = (5.15, 4.75) if brick.c.magnets == "legs" else (2.6, 2.1)
    for x, y in brick.magnet_places():
        down = (Align.CENTER, Align.CENTER, Align.MAX)
        wall = brick.p.plane(x, y) * (Pos(0, 0, -0.05) * (Cylinder(radius + 2, depth, align=down) - Cylinder(radius, depth, align=down)))
        assert (part & wall).volume == pytest.approx(wall.volume, rel=0.005)


@each
def test_steady_on_its_feet(name):
    brick, part = built(name)
    feet = MultiPoint(brick.foot_places()).convex_hull
    centre = part.center()
    assert feet.contains(Point(centre.X, centre.Y))
    assert feet.exterior.distance(Point(centre.X, centre.Y)) > 10


@each
def test_a_hard_press_does_not_tip_a_light_print(name):
    """3 N straight down on any edge of the keyboard that hangs off the desk, or
    anywhere on the ball or trackpad of a side shell.

    Bottoming out a key takes some 1 to 2.5 N, and keys sit in from the edge.
    """
    brick, part = built(name)
    centre, middle = part.center(), Polygon(PLATE_OUTLINE).centroid
    weights = [  # g, and where
        (200.0, brick.p.desk(middle.x, middle.y)),  # the keyboard: a low guess
        (part.volume * 1.24e-3 * 0.3, centre),  # PLA at about 15 % infill
    ]
    presses = list(PLATE_OUTLINE)
    if brick.c.navigator == "shell":
        x, y = SIDE_SHELL_BALL
        weights.append((120.0, brick.p.desk(x, y)))  # shell and Navigator: a high guess
        presses += [(x + 17 * cos(a * pi / 6), y + 17 * sin(a * pi / 6)) for a in range(12)]
    feet = list(MultiPoint(brick.foot_places()).convex_hull.exterior.coords)
    for a, b in zip(feet, feet[1:]):
        length = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        inward = lambda x, y: ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) / length
        sign = 1 if inward(centre.X, centre.Y) > 0 else -1
        holds = sum(g * 9.81e-3 * sign * inward(at.X, at.Y) for g, at in weights)
        for x, y in presses:
            q = brick.p.desk(x, y)
            if q.Z > 3:  # lower than that it comes to rest on the desk
                assert -3 * sign * inward(q.X, q.Y) < holds, (x, y)


@each
def test_feet_sit_on_solid_material(name):
    brick, part = built(name)
    c = brick.c
    for x, y in brick.foot_places():
        pad = Pos(x, y, c.base + c.foot_pocket) * Box(8, 8, 1.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
        assert (part & pad).volume == pytest.approx(pad.volume, rel=0.01)


def test_bad_settings_are_refused():
    for wrong in ({"tent": 60}, {"side": "up"}, {"navigator_top": 50}, {"magnets": "glue"}):
        with pytest.raises(ValueError):
            Config(**wrong)
