# Geometry facts

Millimetres, left half, in the frame of `reference/bottom_plate_left.STL`: underside at z = 0, x from the pinky edge to the thumb, y from front to rear. The right half is the mirror image in x.

Sources:

- **Plate**: measured from ZSA's bottom plate STL. `tests/test_interface.py` repeats the measurement.
- **ZSA shells**: the OpenSCAD source behind [ZSA's shell configurator](https://www.zsa.io/navigator/parametric-shells?model=voyager), read December 2026. Its Voyager seat maps to this frame by `x = -u`, `y = v + 64.262`. It states no licence, so its dimensions are used here but none of its code.
- **Side shell**: measured from `right_navigator_shell.stl` in ZSA's Navigator design files. It maps to this frame by `x = 141.9 - X`, `y = Y + 64.333`, which puts its pegs within 0.05 of the plate's holes. The left file is its mirror image.
- **Photos**: ZSA's product pictures, scaled by the 30 mm pin square, and pictures of the keyboard this is for.

## The Voyager's underside

| What | Value | Source |
|---|---|---|
| Material | Flat steel, 1.0 thick, so a magnet holds anywhere | ZSA, plate |
| Peg holes, thumb side | Ø4.0 at (105.4, 29.013) and (105.4, 94.013) | Plate |
| Peg holes, pinky side | Ø4.0 at (10.4, 59.013) and (10.4, 94.013) | Plate |
| Pegs for them | Ø3.6 × 1.5, 0.25 chamfer | ZSA shells |
| Tripod pin holes | Ø2.6 on a 30.000 square round (63.099, 81.911) | Plate |
| Leg sockets | (119.24, 13.66) and (105.40, 114.36) | Plate |
| Leg magnet pocket | Ø10.3 × 4.75, screw pilot Ø1.68 × 1.8 below | ZSA shells |
| Tripod mount magnets | Four countersunk rings, about Ø10 | Photo |

## The Navigator in its side shell

| What | Value |
|---|---|
| Under the keyboard | x from 99.4, y 24.0 to 104.2; it fills the thumb-side peg holes |
| Underside | One flat face, steel bar included: 3.0 below the plate at x = 99.4, falling 1.66° toward the thumb |
| Ball | Centred on (141.9, 64.3) |
| Left free | Both leg sockets, the tripod pin holes, the pinky-side peg holes |

So the brick pegs into the pinky-side holes, 1.0 tall because nothing says what is behind the plate there. The shell's pocket is 4.5 deep and touches nothing: ZSA's own mesh clears the brick by at least 0.37. Its long side doubles as a stop, should the board ever slip off the pegs.

The ball hangs outside the plate, so the thumb wall runs straight back from the thumb lobe to put a foot near it. A light print then takes over 3 N on the trackpad's edge before it tips; with the plain outline it was about 2.

## The Navigator at the thumb

The ring's bore, keys and nub follow the ZSA shells. Slice by slice, they agree with ZSA's own ring to within 0.06 mm over the height that holds the core. The wall is 3.0 thick instead of 1.9.

ZSA's shell only tents. Ours also tilts, which brings the board toward the ball, so the ring moves 0.28 toward the pinky and 0.62 forward for each degree of tilt. `tests/test_navigator.py` checks that it stays clear.

`model=thumb` in ZSA's configurator is the **Moonlander** shell. The Voyager's is `model=voyager`.

## What the first version had wrong

| | Was | Is |
|---|---|---|
| Tent angle from 79 mm of rise | atan(79 / 137.85) = 29.8° | The width is the hypotenuse: asin gives 35.0° |
| Corners used for the heights | (0, 0) and others where there is no keyboard | The real corners, such as (0, 46.6) |
| Lowest pinky corner | 5.7 above the desk, meant to touch | 0.5 |
| Pegs | 1.5 tall in the 1.0 deep tripod holes | In ZSA's Ø4.0 peg holes |
| Peg square in the docs | 33.26 | 30.000 |
| Tripod mount magnets | Ø5, to match hidden magnets | About Ø10, on plain steel |
| 3M SJ5012 foot | Ø10 × 2 | Ø12.7 × 3.5 |
| Hollow for printing | 36 % of it lay outside the outline and opened the walls | Solid; the slicer's infill does the job |
| STL files | Not watertight | Watertight, tested |

## The posture

The heights measured on the desk were 0 (front pinky), 17 (rear pinky) and 79 (front thumb). At the plate's real corners that means **38° tent and 11° tilt**, the defaults. They give 0.5, 17.3 and 79.6. The 30° in ZSA's configurator, with the first version's 7.1° tilt, gives 0.5, 11 and 66; it is tested too.
