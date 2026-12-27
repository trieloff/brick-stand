"""Everything you may want to turn, with the defaults and why."""

from dataclasses import dataclass, replace

NAV_TOP_MIN, NAV_TOP_MAX = 12.5, 31.5


@dataclass(frozen=True)
class Config:
    side: str = "left"  # left | right
    process: str = "fdm"  # fdm | steel

    # Posture: the corner heights measured on the desk, 0, 17 and 79 mm, as
    # angles. See docs/geometry-facts.md.
    tent: float = 38.0  # thumb side up, degrees
    tilt: float = 11.0  # rear edge up, degrees
    clearance: float = 0.5  # the keyboard's lowest point above the desk

    # shell: ZSA's side shell stays on the keyboard, and the brick makes room.
    # thumb: the brick itself holds the Navigator, below the thumb keys.
    navigator: str = "shell"  # shell | thumb | none
    navigator_top: float = 31.0  # thumb only: desk to the ring's top ("core height")

    # legs: two of the Voyager's own leg magnets. discs: four plain Ø5 x 2.
    magnets: str = "legs"  # legs | discs

    corner_radius: float = 6.0  # every vertical corner, so a 12 mm mill fits
    edge_chamfer: float = 0.8
    nose_thickness: float = 3.0  # the thin pinky end is cut off square here

    # 3M Bumpon SJ5012: Ø12.7 x 3.5.
    foot_diameter: float = 13.2
    foot_pocket: float = 2.0
    foot_height: float = 3.5

    def __post_init__(self):
        def check(ok, message):
            if not ok:
                raise ValueError(message)

        check(self.side in ("left", "right"), f"side must be left or right, not {self.side}")
        check(self.process in ("fdm", "steel"), f"process must be fdm or steel, not {self.process}")
        check(self.navigator in ("shell", "thumb", "none"), f"navigator must be shell, thumb or none, not {self.navigator}")
        check(self.magnets in ("legs", "discs"), f"magnets must be legs or discs, not {self.magnets}")
        check(10 <= self.tent <= 45, f"tent must be 10 to 45 degrees, not {self.tent}")
        check(0 <= self.tilt <= 15, f"tilt must be 0 to 15 degrees, not {self.tilt}")
        check(NAV_TOP_MIN <= self.navigator_top <= NAV_TOP_MAX,
              f"navigator_top must be {NAV_TOP_MIN} to {NAV_TOP_MAX} mm, not {self.navigator_top}")

    @property
    def base(self) -> float:
        """The brick's underside: the feet hold it this far off the desk."""
        return self.foot_height - self.foot_pocket

    def with_(self, **changes) -> "Config":
        return replace(self, **changes)
