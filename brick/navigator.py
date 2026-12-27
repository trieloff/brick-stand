"""The Navigator's ring, in its own frame: centre on z, cable mouth along +y.

The dimensions are those of ZSA's shells, so the Navigator core drops in as it
does there. The geometry is written afresh. z = 0 is the bottom of the part of
the ring that holds the core; below it the bore just carries on down.
"""

from math import cos, radians, sin, sqrt, tan

from build123d import (
    Align, Axis, Box, Circle, Cone, Cylinder, Part, Plane, Polyline, Pos, Rot, Sketch, Solid, Vector,
    extrude, fillet, make_face, revolve,
)

TOP = 10.9787  # the ring's top
SHELF = 8.9787  # the bore's two drafts meet here; also the cable deck's underside
LIP = 10.5787  # the top chamfer starts here
BORE = 21.3602  # radius at the shelf
RELIEF_DRAFT = 0.5
SEAT_DRAFT = 2.0
LIP_DRAFT = 46.0
LEAD_IN_TOP, LEAD_IN_DRAFT = 2.714, 6.0

MOUTH_LEAN = 15.0  # the mouth narrows outward by this much a side
MOUTH_SIDE = 19.0997
MOUTH_CORNER = 2.8896
MOUTH_REACH = 23.6

KEY_HALF_WIDTH = 4.6865
KEY3_APEX, KEY3_HALF_ANGLE = -1.3936, 13.0
NUB_RADIUS, NUB_Y, NUB_APEX, NUB_HALF_ANGLE = 4.2859, -24.3259, -17.8499, 20.0
RIB_BOTTOM, RIB_HALF_WIDTH = 7.4787, 2.8376
RIB_FRONT, NOTCH_BACK, NOTCH_HALF_WIDTH = BORE + 0.05, 22.1924, 1.30

WALL = 3.0  # ZSA's is 1.9; ours is a brick
OUTER = BORE + WALL
CHANNEL_HALF_WIDTH = 11.22
CORRIDOR_HALF_WIDTH = 17.0  # leaves a full wall beside the mouth

BELOW = 60.0


def _tan(a):
    return tan(radians(a))


def _mouth(r: float, side: float, corner: float, reach: float) -> Sketch:
    """The bore's circle and the mouth's strip as one outline, corners rounded."""
    s, k = sin(radians(MOUTH_LEAN)), cos(radians(MOUTH_LEAN))
    x = lambda y: (side - s * y) / k
    strip = make_face(Polyline((-x(0), 0), (x(0), 0), (x(reach), reach), (-x(reach), reach), close=True))
    sketch = Circle(r) + strip
    # Where the strip's sides leave the circle, on the mouth's side.
    y0 = side * s + k * sqrt(r * r - side * side)
    at = [v for v in sketch.vertices() if abs(v.Y - y0) < 1e-3 and abs(abs(v.X) - x(y0)) < 1e-3]
    if len(at) != 2:
        raise RuntimeError(f"the mouth should leave the bore at two corners, found {len(at)}")
    return fillet(at, corner)


def bore() -> list[Part]:
    """What the core and its connectors need empty, as cuts to make in turn.

    A list, not one solid: the drafted pieces share edges to within a hair, and
    fusing them hangs the kernel. Cutting them one after another does not.
    """
    t = _tan(RELIEF_DRAFT)
    low = _mouth(BORE + SHELF * t, MOUTH_SIDE, MOUTH_CORNER, MOUTH_REACH)
    side = MOUTH_SIDE - SHELF * t
    corner = MOUTH_CORNER + SHELF * t
    seat = _mouth(BORE, side, corner, BORE)
    rise = (LIP - SHELF) * _tan(SEAT_DRAFT)
    lip = _mouth(BORE + rise, side + rise, corner - rise, BORE + rise)
    return [
        extrude(low, amount=-BELOW),
        extrude(low, amount=SHELF, taper=RELIEF_DRAFT),
        extrude(Pos(0, 0, SHELF) * seat, amount=LIP - SHELF, taper=-SEAT_DRAFT),
        extrude(Pos(0, 0, LIP) * lip, amount=TOP - LIP, taper=-LIP_DRAFT),
    ]


def _half_space(normal, offset, size=200.0) -> Solid:
    """The side of a plane where normal . p <= offset."""
    n = Vector(*normal)
    plane = Plane(origin=n * (offset / n.length**2), z_dir=n)
    return plane * Box(size, size, size, align=(Align.CENTER, Align.CENTER, Align.MAX))


def keys() -> Part:
    """What the core sits on and is turned by: three keys and a nub."""
    t2 = _tan(SEAT_DRAFT)
    r0, relief0 = BORE - SHELF * t2, BORE + SHELF * _tan(RELIEF_DRAFT)
    over = 0.3  # into the wall, so the pieces join
    band = revolve(Plane.XZ * make_face(Polyline(
        (r0, 0), (relief0 + over, 0), (BORE + over, SHELF), (BORE, SHELF), close=True)), Axis.Z)
    sides = band & _half_space((0, 1, -t2), KEY_HALF_WIDTH) & _half_space((0, -1, -t2), KEY_HALF_WIDTH)
    a = radians(KEY3_HALF_ANGLE)
    third = (band & _half_space((cos(a), sin(a), -t2), sin(a) * KEY3_APEX)
             & _half_space((-cos(a), sin(a), -t2), sin(a) * KEY3_APEX))
    r_top = BORE - (SHELF - LEAD_IN_TOP) * t2
    third -= Cone(r_top + LEAD_IN_TOP * _tan(LEAD_IN_DRAFT), r_top, LEAD_IN_TOP,
                  align=(Align.CENTER, Align.CENTER, Align.MIN))
    b = radians(NUB_HALF_ANGLE)
    nub = (Pos(0, NUB_Y, LEAD_IN_TOP) * Rot(0, 90, 0) * Cylinder(NUB_RADIUS, 20)
           & _half_space((cos(b), sin(b), 0), sin(b) * NUB_APEX)
           & _half_space((-cos(b), sin(b), 0), sin(b) * NUB_APEX)
           & Cylinder(OUTER - 0.5, TOP, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return Part() + sides + third + nub


def rib() -> Part:
    """The catch under the deck's edge, behind the core's connectors."""
    height = SHELF - RIB_BOTTOM
    align = (Align.CENTER, Align.MIN, Align.MIN)
    body = Pos(0, RIB_FRONT, RIB_BOTTOM) * Box(2 * RIB_HALF_WIDTH, MOUTH_REACH - RIB_FRONT, height + 0.2, align=align)
    notch = Pos(0, RIB_FRONT - 1, RIB_BOTTOM - 1) * Box(
        2 * NOTCH_HALF_WIDTH, NOTCH_BACK - RIB_FRONT + 1, height + 1, align=align)
    return body - notch
