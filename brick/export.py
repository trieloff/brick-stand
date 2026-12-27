"""Write one brick as STEP and STL."""

from pathlib import Path

from build123d import export_step, export_stl

from .config import Config
from .model import Brick

DENSITY = {"fdm": 1.24e-3, "steel": 7.93e-3}  # g/mm3: PLA solid, 304


def export(config: Config, out: Path) -> str:
    part = Brick(config).build()
    if not part.is_valid or len(part.solids()) != 1:
        raise RuntimeError(f"{config.side}: the kernel did not return one valid solid")
    name = f"brick-{config.side}-{config.process}"
    export_step(part, str(out / f"{name}.step"))
    export_stl(part, str(out / f"{name}.stl"), tolerance=0.02, angular_tolerance=0.1)
    size = part.bounding_box().size
    return (f"{name}: {size.X:.0f} x {size.Y:.0f} x {size.Z:.0f} mm, {part.volume / 1000:.0f} cm3, "
            f"{part.volume * DENSITY[config.process]:.0f} g solid")
