"""The brick itself, one half at a time.

Modelled as the left half in desk coordinates: z = 0 is the desk, x runs from
the pinky edge to the thumb. The right half is its mirror image.
"""

from math import cos, radians, sin

from build123d import (
    Align, Axis, Box, Cone, Cylinder, Keep, Kind, Part, Plane, Polyline, Pos, Rot, Sketch, Vector,
    chamfer, extrude, fillet, make_face, mirror, offset, split,
)

from . import navigator as nav
from . import voyager as v
from .config import Config
from .posture import Posture

UP = (Align.CENTER, Align.CENTER, Align.MIN)
DOWN = (Align.CENTER, Align.CENTER, Align.MAX)

# The plan, on the keyboard's underside: straight walls just inside the plate's
# edge, without its small steps. The two nose corners' x comes from the config.
FRONT_Y, REAR_Y = 51.5, 134.5
OUTLINE = (
    (68.1, 51.5), (93.0, 37.7), (93.0, 26.4), (106.1, 19.1), (106.1, 9.4), (121.0, 1.7),
    (135.1, 26.5), (113.1, 38.8), (113.1, 122.1), (58.0, 122.1), (51.0, 134.5),
)

SIDE_X, REAR_THUMB_Y = 113.1, 122.1  # the long thumb-side wall, and the rear one beside it

# With ZSA's side shell on, the thumb wall runs straight back from the lobe. That
# puts a foot under the Navigator, which would else hang well outside them.
SHELL_SIDE_X = OUTLINE[6][0]
SHELL_OUTLINE = OUTLINE[:7] + ((SHELL_SIDE_X, REAR_THUMB_Y),) + OUTLINE[-2:]

# The pocket for the shell, open to the front, the thumb side and the rear. It
# leaves the seat's two outer islands, round the leg sockets. Its floor is flat
# and touches nothing: the plate alone carries.
SHELL_POCKET = (
    (99.0, 104.6), (99.0, -40), (104.5, -40), (104.5, 23.5), (120.0, 23.5), (129.3, 14.2),
    (129.3, -40), (220, -40), (220, 180), (113.1, 180), (113.1, 104.6),
)
SHELL_POCKET_DEPTH, SHELL_POCKET_CORNER, SHELL_LEAD_IN = 4.5, 2.0, 0.6

# Feet: two along the nose, one between the cable channel and the side wall, one
# in the thumb lobe. As far out as they go, so that a light print stays put.
NOSE_FEET_Y = (62.0, 124.0)
LOBE_FOOT = (118.2, 21.0)
FOOT_WALL = 3.6  # least material beside a foot

# In the thumb lobe, and amidships. The plate is plain steel, so the first need
# not meet the leg socket: there the leaning outer wall would run into the pocket.
LEG_MAGNETS = ((114.5, 14.5), v.TRIPOD_CENTRE)
DISC_RADIUS, DISC_POCKET, DISC_DEPTH = 9.0, 5.2, 2.1

# ZSA's thumb position for the ring, as a point on the keyboard's plane by tent
# angle: its x moves a little as the thumb notch leans.
RING_X = ((10.0, 67.59), (20.0, 66.48), (30.0, 64.41))
RING_Y = 22.094
RING_TURN = 30.6063  # the cable mouth, off straight back, toward the thumb
RING_PER_TILT = (-0.28, -0.62)  # mm a degree, fitted; tests/test_navigator.py holds it
MIN_ROOF = 1.6  # ZSA's least seat over the cable deck
GAP = 0.4  # air between the Navigator's mount and the keyboard

CHANNEL_HALF = 9.6  # the cable channel's straight run
EXIT_HALF, EXIT_HEIGHT = 7.0, 9.0
REAR_WALL = 4.0


def _ring_x(tent: float) -> float:
    points = RING_X
    a, b = (points[0], points[1]) if tent <= points[1][0] else (points[1], points[2])
    return a[1] + (tent - a[0]) * (b[1] - a[1]) / (b[0] - a[0])


class Brick:
    def __init__(self, config: Config):
        self.c = config
        self.p = Posture(config)

    # -- plan -------------------------------------------------------------------

    def nose_x(self) -> float:
        """Where the seat is just thick enough to stop the brick."""
        c, p = self.c, self.p
        need = c.base + c.nose_thickness
        return (need - p.desk(0, FRONT_Y).Z) / p.ex.Z * p.ex.X

    def outline(self) -> Sketch:
        p, nose = self.p, self.nose_x()
        def at_nose(y):  # the straight front or rear edge, carried to the nose
            a, b = p.desk(20, y), p.desk(60, y)
            return (nose, a.Y + (b.Y - a.Y) * (nose - a.X) / (b.X - a.X))
        plan = SHELL_OUTLINE if self.c.navigator == "shell" else OUTLINE
        points = [at_nose(FRONT_Y)] + [(q.X, q.Y) for q in (p.desk(x, y) for x, y in plan)] + [at_nose(REAR_Y)]
        face = make_face(Polyline(*points, close=True))
        return fillet(face.vertices(), self.c.corner_radius)

    # -- the Navigator in ZSA's side shell ----------------------------------------

    def side_shell(self, gap: float = 0.0) -> Part:
        """The room ZSA's side shell takes, and `gap` of air round it."""
        plan = offset(make_face(Polyline(*v.SIDE_SHELL_PLAN, close=True)), gap) if gap else make_face(
            Polyline(*v.SIDE_SHELL_PLAN, close=True))
        z0, per_x = v.SIDE_SHELL_BOTTOM
        under = Plane(origin=(0, 0, z0 - gap), x_dir=(1, 0, per_x), z_dir=(-per_x, 0, 1))
        block = extrude(Pos(0, 0, -15) * plan, amount=15 + v.SIDE_SHELL_TOP)
        return self.p.plane() * (Part() + split(block, under, keep=Keep.TOP))

    def shell_pocket(self) -> list[Part]:
        """What the shell needs cut from the seat: the pocket, all the way down
        (left() puts its floor back in), and a lead-in round its rim."""
        plan = make_face(Polyline(*SHELL_POCKET, close=True))
        corner = [k for k in plan.vertices() if (k.X, k.Y) == SHELL_POCKET[0]]
        plan = fillet(corner, SHELL_POCKET_CORNER)
        return [self.p.plane() * extrude(Pos(0, 0, -200) * plan, amount=201),
                self.p.plane() * extrude(Pos(0, 0, -SHELL_LEAD_IN) * plan, amount=2 * SHELL_LEAD_IN, taper=-45)]

    # -- the Navigator at the thumb -----------------------------------------------

    @property
    def core(self) -> float:
        """Height of the ring's own bottom."""
        return self.c.navigator_top - nav.TOP

    def ring_centre(self) -> Vector:
        """ZSA's place for it, moved a little for the tilt ZSA does not have.

        Tilting brings the case's front edge and thumb notch toward the ball.
        RING_PER_TILT keeps the clearance at least what it is in ZSA's shell.
        """
        c = self.c
        at = Posture(c.with_(tilt=0)).desk(_ring_x(c.tent), RING_Y)
        dx, dy = RING_PER_TILT
        return Vector(at.X + dx * c.tilt, at.Y + dy * c.tilt, 0)

    def _at_ring(self, part, z: float = 0.0):
        """From the ring's frame, drawn for a right half, to this left one."""
        o = self.ring_centre()
        return Pos(o.X, o.Y, z) * mirror(Rot(0, 0, RING_TURN) * part, about=Plane.YZ)

    def mouth_direction(self) -> Vector:
        a = radians(RING_TURN)
        return Vector(sin(a), cos(a), 0)

    def rear_foot_x(self) -> float:
        side = SHELL_SIDE_X if self.c.navigator == "shell" else SIDE_X
        return side * self.p.ex.X - FOOT_WALL - self.c.foot_diameter / 2

    def channel_x(self) -> float:
        """The straight run's middle: as far to the thumb as the rear foot lets it."""
        return self.rear_foot_x() - self.c.foot_diameter / 2 - FOOT_WALL - CHANNEL_HALF

    def _corridor_length(self) -> float:
        """From the ring's centre, along the mouth, to the channel's middle."""
        return (self.channel_x() - self.ring_centre().X) / self.mouth_direction().X

    def ring_foot(self) -> tuple[float, float]:
        o, d = self.ring_centre(), self.mouth_direction()
        return (o - d * 12.5).X, (o - d * 12.5).Y

    def navigator_mass(self) -> Part:
        height = self.c.navigator_top - self.c.base
        ring = Cylinder(nav.OUTER, height, align=UP)
        corridor = Box(2 * nav.CORRIDOR_HALF_WIDTH, self._corridor_length() + 8, height,
                       align=(Align.CENTER, Align.MIN, Align.MIN))
        mass = self._at_ring(Part() + ring + corridor, self.c.base)
        # Fill the crevice between the ring and the thumb lobe.
        o, a, b = self.ring_centre(), self.p.desk(98, 25), self.p.desk(98, 50)
        web = make_face(Polyline((o.X, o.Y), (a.X, a.Y), (b.X, b.Y), close=True))
        mass += extrude(Pos(0, 0, self.c.base) * web, amount=height)
        return mass - self.keyboard()

    def keyboard(self, gap: float = GAP, rim: float = v.CASE_RIM) -> Part:
        """The room the keyboard takes: its case, and GAP of air round it."""
        plan = offset(make_face(Polyline(*v.PLATE_OUTLINE, close=True)), rim + gap, kind=Kind.INTERSECTION)
        return self.p.plane() * extrude(Pos(0, 0, -gap) * plan, amount=v.CASE_HEIGHT + gap)

    def deck_roof(self) -> float:
        """The least thickness left over the cables where they pass under the
        keyboard's front edge."""
        o, d, p = self.ring_centre(), self.mouth_direction(), self.p
        ceiling = self.core + nav.SHELF
        a, b = p.desk(45, 50.31 - v.CASE_RIM), p.desk(66, 50.31 - v.CASE_RIM)
        slope = (b.Y - a.Y) / (b.X - a.X)
        roofs = []
        for s in (-1, 1):
            q = o + Vector(-d.Y, d.X, 0) * (s * nav.CHANNEL_HALF_WIDTH)
            k = (a.Y + slope * (q.X - a.X) - q.Y) / (d.Y - slope * d.X)
            q += d * k
            roofs.append(min(p.seat_height(q.X, q.Y) - GAP, self.c.navigator_top) - ceiling)
        return min(roofs)

    def channel(self) -> list[Part]:
        """The cables' way: from the ring's mouth, under the seat, out the back."""
        c, o, d = self.c, self.ring_centre(), self.mouth_direction()
        ceiling = self.core + nav.SHELF
        low = c.base - 1
        length = self._corridor_length()
        mouth = self._at_ring(
            Pos(0, 20, 0) * Box(2 * nav.CHANNEL_HALF_WIDTH, length - 20 + 4, ceiling - low,
                                align=(Align.CENTER, Align.MIN, Align.MIN)), low)
        turn, x = o + d * length, self.channel_x()
        rear = self.p.desk((x + CHANNEL_HALF) / self.p.ex.X, REAR_THUMB_Y).Y - REAR_WALL
        run_y0 = turn.Y - 3  # both front corners lie inside the mouth's cut
        run = Pos(x, run_y0, low) * Box(2 * CHANNEL_HALF, rear - run_y0, ceiling - low,
                                                align=(Align.CENTER, Align.MIN, Align.MIN))
        run = fillet(run.edges().filter_by(Axis.Z).group_by(Axis.Y)[-1], 4.0)
        way_out = Pos(x, rear - 5, low) * Box(2 * EXIT_HALF, 40, EXIT_HEIGHT + 1,
                                                      align=(Align.CENTER, Align.MIN, Align.MIN))
        way_out = fillet(way_out.edges().filter_by(Axis.Y).group_by(Axis.Z)[-1], 5.0)
        return [mouth, run, way_out]

    # -- what sits on and in the seat -------------------------------------------

    def pegs(self) -> list[Part]:
        shell = self.c.navigator == "shell"  # it fills the thumb-side holes
        places, h = (v.PINKY_PEG_HOLES, v.PINKY_PEG_HEIGHT) if shell else (v.PEG_HOLES, v.PEG_HEIGHT)
        r, k = v.PEG_DIAMETER / 2, v.PEG_CHAMFER
        spare = min(self.p.desk(x - r, y).X for x, y in places) - self.nose_x() - self.c.edge_chamfer
        if spare < 0.3:
            raise ValueError(f"at {self.c.tent}° tent and {self.c.tilt}° tilt the brick ends before the pinky-side "
                             "peg holes, which the side shell leaves as the only ones: use more of either")
        shaft = Pos(0, 0, -1) * Cylinder(r, h - k + 1, align=UP)
        peg = shaft + Pos(0, 0, h - k) * Cone(r, r - k, k, align=UP)
        return [self.p.plane(x, y) * peg for x, y in places]

    def magnet_places(self) -> list[tuple[float, float]]:
        if self.c.magnets == "legs":
            return list(LEG_MAGNETS)
        x, y = v.TRIPOD_CENTRE
        return [(x + dx * DISC_RADIUS, y + dy * DISC_RADIUS) for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0))]

    def magnet_pockets(self) -> list[Part]:
        if self.c.magnets == "legs":
            r, depth = v.LEG_MAGNET_POCKET_DIAMETER / 2, v.LEG_MAGNET_POCKET_DEPTH
        else:
            r, depth = DISC_POCKET / 2, DISC_DEPTH
        pocket = Pos(0, 0, 1) * Cylinder(r, depth + 1, align=DOWN)
        if self.c.magnets == "legs" and self.c.process == "fdm":
            # The leg's own screw cuts its thread in plastic. In steel: epoxy.
            pocket += Pos(0, 0, -depth + 0.5) * Cylinder(
                v.LEG_SCREW_PILOT_DIAMETER / 2, v.LEG_SCREW_PILOT_DEPTH + 0.5, align=DOWN)
        return [self.p.plane(x, y) * pocket for x, y in self.magnet_places()]

    def foot_places(self) -> list[tuple[float, float]]:
        x = self.rear_foot_x()
        rear = self.p.desk(x / self.p.ex.X, REAR_THUMB_Y - 11.5)
        nose = (self.nose_x() + FOOT_WALL + self.c.foot_diameter / 2) / self.p.ex.X
        at = [*(self.p.desk(nose, y) for y in NOSE_FEET_Y), rear, self.p.desk(*LOBE_FOOT)]
        places = [(q.X, q.Y) for q in at]
        return places + ([self.ring_foot()] if self.c.navigator == "thumb" else [])

    def foot_pockets(self) -> list[Part]:
        c = self.c
        pocket = Cylinder(c.foot_diameter / 2, c.foot_pocket + 1, align=UP)
        return [Pos(x, y, c.base - 1) * pocket for x, y in self.foot_places()]

    # -- the whole ---------------------------------------------------------------

    def body(self, below: float = 0.0, from_x: float | None = None) -> Part:
        """The plain block: vertical walls, cut off by the keyboard's underside,
        or that far below it. from_x keeps only the thumb side of that x."""
        c, seat = self.c, self.p.plane().offset(-below)
        top = self.p.desk(137.75, 135).Z + 10
        block = extrude(Pos(0, 0, c.base) * self.outline(), amount=top - c.base)
        block = split(block, seat, keep=Keep.BOTTOM)
        if from_x is not None:
            block = split(block, Plane.YZ.offset(self.p.desk(from_x, 0).X), keep=Keep.TOP)
        def rim(plane):  # the edges lying wholly in a plane
            return [e for e in block.edges()
                    if all(abs(plane.to_local_coords(e @ t).Z) < 1e-4 for t in (0, 0.37, 1))]
        for plane in (seat, Plane.XY.offset(c.base)):
            block = chamfer(rim(plane), c.edge_chamfer)
        return Part() + block

    def left(self) -> Part:
        c = self.c
        part = self.body()
        if c.navigator == "shell":
            for cut in self.shell_pocket():
                part -= cut
            # The same block, cut off at the pocket's floor, so that the floor's
            # outer edge comes out chamfered like the seat's. Its pinky end is
            # buried in the rest.
            part += self.body(SHELL_POCKET_DEPTH, from_x=SHELL_POCKET[0][0] - 15)
        if c.navigator == "thumb":
            roof = self.deck_roof()
            if roof < MIN_ROOF:
                raise ValueError(
                    f"at {c.tent}° a navigator_top of {c.navigator_top} mm leaves {roof:.1f} mm over the cables: "
                    f"use at most {c.navigator_top - MIN_ROOF + roof:.1f} mm, or more tent")
            part += self.navigator_mass()
            for cut in nav.bore():
                part -= self._at_ring(cut, self.core)
            for cut in self.channel():
                part -= cut
            part += self._at_ring(nav.keys(), self.core)
            part += self._at_ring(nav.rib(), self.core)
            # A floor in the front half of the ring, for a foot under the ball.
            floor = Cylinder(nav.BORE + 0.5, c.foot_pocket + 3, align=UP)
            floor &= Pos(0, -4, 0) * Box(80, 80, 80, align=(Align.CENTER, Align.MAX, Align.CENTER))
            part += self._at_ring(floor, c.base)
        for cut in self.magnet_pockets() + self.foot_pockets():
            part -= cut
        for peg in self.pegs():
            part += peg
        return Part() + part

    def build(self) -> Part:
        part = self.left()
        return mirror(part, about=Plane.YZ) if self.c.side == "right" else part
