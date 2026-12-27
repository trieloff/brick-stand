"""What the Voyager gives us to mount to. Millimetres, left half.

Frame: the underside of the bottom plate is z = 0 and +z points into the
keyboard. x runs from the pinky edge (0) to the thumb, y from front to rear.
The right half is the mirror image in x.

Sources, see docs/geometry-facts.md:
  [plate] measured from reference/bottom_plate_left.STL (ZSA's own file)
  [zsa]   the Voyager section of ZSA's parametric shell source, where
          x = -u and y = v + 64.262
  [shell] measured from right_navigator_shell.stl in ZSA's Navigator design
          files, where x = 141.9 - X and y = Y + 64.333
"""

PLATE_THICKNESS = 1.0  # [plate] the steel itself; the 2.3 mm is a rim round it
CASE_RIM = 1.5  # the plastic case stands about this far proud of the plate
CASE_HEIGHT = 16.0  # ZSA's figure, keycaps included

# [plate] The bottom plate's outline, simplified to 0.5 mm.
PLATE_OUTLINE = (
    (0.01, 46.61), (0.91, 45.71), (40.05, 45.73), (40.77, 49.25), (42.94, 50.31),
    (66.73, 50.31), (68.81, 49.77), (89.50, 38.30), (91.33, 36.29), (91.69, 34.58),
    (91.78, 26.17), (92.59, 25.20), (102.89, 19.47), (104.54, 17.58), (104.91, 15.87),
    (104.93, 7.72), (105.80, 6.49), (114.12, 2.03), (115.63, 3.10), (121.67, 0.03),
    (122.19, 0.45), (128.69, 12.08), (130.69, 12.08), (137.75, 24.87), (136.95, 26.95),
    (124.84, 33.66), (123.01, 35.67), (122.65, 37.38), (122.63, 45.54), (121.59, 46.86),
    (117.72, 49.10), (116.31, 51.33), (116.18, 56.51), (116.18, 105.52), (114.39, 106.69),
    (114.33, 123.15), (113.99, 123.35), (99.94, 123.35), (97.62, 124.63), (96.94, 127.35),
    (82.44, 127.35), (79.35, 128.68), (78.18, 131.61), (77.82, 135.09), (76.44, 135.75),
    (75.35, 135.75), (75.10, 136.87), (64.23, 136.62), (64.23, 135.75), (0.91, 135.75),
    (0.01, 134.85), (0.01, 49.10),
)

# [plate] Four Ø4.0 through holes. [zsa] pegs the thumb-side pair, Ø3.6 x 1.5.
PEG_HOLE_DIAMETER = 4.0
PEG_HOLES = ((105.4, 29.013), (105.4, 94.013))
PEG_DIAMETER = 3.6
PEG_HEIGHT = 1.5
PEG_CHAMFER = 0.25

# [plate] The pinky-side pair, free when the thumb side carries a Navigator
# shell. Nothing says what is behind them, so no taller than the plate is thick.
PINKY_PEG_HOLES = ((10.4, 59.013), (10.4, 94.013))
PINKY_PEG_HEIGHT = 1.0

# [shell] ZSA's side shell, pegged under the thumb edge: its plan to 0.4 mm, and
# its flat underside, which drops a little toward the thumb. Same on both halves.
SIDE_SHELL_PLAN = (
    (99.4, 26.7), (100.0, 25.1), (101.7, 24.1), (120.5, 23.9), (123.9, 22.9), (127.0, 20.4),
    (128.6, 17.9), (129.8, 14.3), (132.8, 12.3), (123.9, -3.8), (124.5, -5.4), (128.1, -7.1),
    (129.3, -6.3), (158.8, 46.8), (163.1, 52.6), (165.4, 58.7), (166.1, 64.3), (165.4, 70.0),
    (163.8, 74.6), (160.0, 80.5), (159.5, 82.4), (159.2, 122.8), (158.1, 124.1), (156.5, 124.6),
    (126.2, 124.4), (124.9, 123.3), (124.4, 121.9), (124.4, 104.2), (102.0, 104.2), (100.2, 103.3),
    (99.4, 101.8),
)
SIDE_SHELL_BOTTOM = (-0.105, -0.0290)  # z at x = 0, and per mm of x
SIDE_SHELL_TOP = 7.5
SIDE_SHELL_BALL = (141.9, 64.3)

# [plate] The tripod mount's four pin holes: Ø2.6 on a 30.000 mm square.
TRIPOD_CENTRE = (63.099, 81.911)
TRIPOD_PIN_SQUARE = 30.0
TRIPOD_PIN_HOLE_DIAMETER = 2.6

# [plate] Where the stock magnetic legs snap on.
LEG_SOCKETS = ((119.24, 13.66), (105.40, 114.36))

# [zsa] The leg magnet: a countersunk ring, screwed in from above.
LEG_MAGNET_POCKET_DIAMETER = 10.3
LEG_MAGNET_POCKET_DEPTH = 4.75
LEG_SCREW_PILOT_DIAMETER = 1.68
LEG_SCREW_PILOT_DEPTH = 1.8
