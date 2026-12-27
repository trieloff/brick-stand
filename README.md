# brick-stand

**The Brick**: a one-piece tenting stand for each half of the [ZSA Voyager](https://www.zsa.io/voyager), with room for a Navigator in ZSA's side shell. Print it to check the fit, then have it made in steel.

![Both halves in use, and the left brick on its own](docs/images/brick-v2.png)

The keyboard and Navigators in the picture are stand-ins for scale.

## Build

```sh
uv sync
uv run python -m brick                    # both halves, for printing, into output/
uv run python -m brick --process steel    # the same for a machine shop: no screw pilots
uv run python -m brick --navigator thumb --side right --out output/thumb
uv run python -m brick --tent 30 --tilt 7
uv run pytest
```

Each half comes as STEP and STL. `--help` lists every setting; [`brick/config.py`](brick/config.py) says what each one does.

The defaults are 38° tent and 11° tilt. `--navigator` says where the Navigator goes, the same for each half you build:

- `shell` (default): ZSA's side shell stays on the keyboard, and the seat has a pocket for it. Needs at least 26° of tent at 11° tilt, 34° with no tilt.
- `thumb`: the brick holds the Navigator itself, below the thumb keys.
- `none`: a plain seat.

## Make one

| | Per half |
|---|---|
| Magnets | 2 from the Voyager's own legs, with their screws. Or `--magnets discs`: 4 plain Ø5 × 2 mm |
| Feet | 4 × 3M Bumpon SJ5012 (Ø12.7 × 3.5 mm), 5 with `--navigator thumb` |

Print it standing on its base, solid, with 15 % infill or more: more infill makes it steadier. In steel, glue the magnets in with epoxy; a half weighs about 3.4 kg.

## Where things are

- `brick/voyager.py`: the keyboard's interface, with a source for every number
- `brick/posture.py`: tent and tilt, the only place that handles them
- `brick/navigator.py`: the ring that holds the Navigator at the thumb
- `brick/model.py`: the brick
- [`docs/geometry-facts.md`](docs/geometry-facts.md): what was measured, and what the first version had wrong
- `legacy/forgecad/`: the first version, for reference
