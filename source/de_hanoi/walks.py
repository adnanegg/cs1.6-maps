"""Stairs, ladders and the drain that lab/walks.py tries with a real player. Positions in cells of 128 units."""
UNIT, MID = 128, (2560, 2496)
U = lambda z: (">", z - 6)  # noqa: E731
R1, DR = 176, -128
TESTS = [
    ("cafe stairs", (14.65, 8.7, 0), [("go", 90, 2.4)], (None, None, U(R1))), ("tailor stairs", (18.55, 14.6, 0), [("go", 180, 2.4)], (None, None, U(R1))), ("herb stairs", (14.9, 23.7, 0), [("go", 270, 2.4)], (None, None, U(R1))),
    ("noodle stairs", (26.55, 11.35, 0), [("go", 180, 2.4)], (None, None, U(R1))), ("bike stairs", (23.4, 21.35, 0), [("go", 0, 2.4)], (None, None, U(R1))), ("tea stairs", (27.1, 24.5, 0), [("go", 90, 2.4)], (None, None, U(R1))),
    ("cafe stairs down", (14.65, 11.9, R1), [("go", 270, 2.4)], (None, None, ("<", 6))), ("tailor stairs down", (15.3, 14.6, R1), [("go", 0, 2.4)], (None, None, ("<", 6))), ("herb stairs down", (14.9, 20.4, R1), [("go", 90, 2.4)], (None, None, ("<", 6))),
    ("noodle stairs down", (23.4, 11.35, R1), [("go", 0, 2.4)], (None, None, ("<", 6))), ("bike stairs down", (26.6, 21.35, R1), [("go", 180, 2.4)], (None, None, ("<", 6))), ("tea stairs down", (27.1, 27.7, R1), [("go", 270, 2.4)], (None, None, ("<", 6))),
    ("south steps west", (10.8, 3, 0), [("go", 0, 2.6)], (None, None, U(R1))), ("south steps east", (30.7, 2.5, 0), [("go", 180, 2.6)], (None, None, U(R1))),
    ("north steps west", (10.3, 36, 0), [("go", 0, 2.6)], (None, None, U(R1))), ("north steps east", (30.2, 36, 0), [("go", 180, 2.6)], (None, None, U(R1))), ("north steps track", (17.75, 29.6, 0), [("go", 90, 2.4)], (None, None, U(R1))),
    ("drain west up", (14.1, 16.2, DR), [("climb", 180, 2.4), ("go", 90, .8)], (None, None, U(0))), ("drain east up", (25.9, 14.2, DR), [("climb", 0, 2.4), ("go", 90, .6)], (None, None, U(0))),
    ("through the drain", (14.6, 16.25, DR), [("go", 0, 1.8), ("go", 337, 2.2), ("go", 342, 2.2), ("go", 0, 1.4)], ((">", 25.2), None, ("<", DR + 8))),
    ("drain west in", (14.6, 16.2, 0), [("go", 180, .5), ("swim", 180, 1.6, 70)], (None, None, ("<", DR + 10))), ("drain east in", (25.4, 14.2, 0), [("go", 0, .5), ("swim", 0, 1.6, 70)], (None, None, ("<", DR + 10))),
    ("pit ladder", (6.1, 19.2, -72), [("climb", 90, 1.8)], (None, None, U(0))), ("under the coach", (6.1, 15.2, -72), [("go", 90, 3)], (None, (">", 18.8), None)),
    ("catwalk ladder", (3.55, 20.6, 0), [("climb", 180, 2.4)], (None, None, U(160))), ("gallery ladder", (31.6, 21.35, 0), [("climb", 90, 2.4)], (None, None, U(152))),
    ("tunnel to signal room", (20.2, 6.85, 0), [("go", 180, 2)], (("<", 18.3), None, None)), ("tunnel to pump room", (20.8, 31.75, 0), [("go", 0, 2)], ((">", 22.8), None, None)),
]
