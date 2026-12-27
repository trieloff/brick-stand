"""Where the keyboard sits: the one place that knows about the two angles.

The old model took its slope as height over the keyboard's own width
(atan(79 / 137.85)). That width is the hypotenuse once the board is tented, so
every height came out short. Here the keyboard is rotated as a rigid body and
the brick, the pegs and the clearances all come from that one transform.
"""

from math import atan2, cos, degrees, radians, sin

from build123d import Plane, Vector

from .config import Config
from .voyager import PLATE_OUTLINE


class Posture:
    def __init__(self, c: Config):
        t, l = radians(c.tent), radians(c.tilt)
        # Tent about the front-rear axis, then tilt about the desk's x axis.
        self.ex = Vector(cos(t), -sin(t) * sin(l), sin(t) * cos(l))
        self.ey = Vector(0, cos(l), sin(l))
        self.ez = Vector(-sin(t), -cos(t) * sin(l), cos(t) * cos(l))
        lowest = min(x * self.ex.Z + y * self.ey.Z for x, y in PLATE_OUTLINE)
        self.lift = c.clearance - lowest

    def desk(self, x: float, y: float, z: float = 0.0) -> Vector:
        """A point on the keyboard, in desk coordinates."""
        return self.ex * x + self.ey * y + self.ez * z + Vector(0, 0, self.lift)

    def seat_height(self, dx: float, dy: float) -> float:
        """Height of the keyboard's underside over a point of the desk."""
        n = self.ez
        return self.lift - (n.X * dx + n.Y * dy) / n.Z

    def plane(self, x: float = 0.0, y: float = 0.0) -> Plane:
        """The keyboard's underside, centred on (x, y), z pointing into it."""
        return Plane(origin=self.desk(x, y), x_dir=self.ex, z_dir=self.ez)

    @property
    def slope(self) -> float:
        """The steepest slope of the seat, degrees."""
        return degrees(atan2((self.ez.X**2 + self.ez.Y**2) ** 0.5, self.ez.Z))
