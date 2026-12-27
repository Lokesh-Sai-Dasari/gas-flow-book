# Results

27 December 2026, Windows 11 laptop, Python 3.12, mystmd 1.15.0. `python -m pytest -q`: 23 passed. The tests include 16 values read by eye from the report and the conservation of mass, momentum and energy across a shock.

`python check_scan.py`:

| Comparison | Values |
|---|---|
| same | 2,841 |
| digits missing | 497 |
| no text layer (three columns of page 635) | 270 |
| one digit differs | 76 |
| last digit off by one | 35 |
| several digits differ | 29 |
| extra digits | 28 |
| total | 3,776 |

The 111 values in "one digit differs" and "last digit off by one" were compared with enlarged pictures of the page (`out/one_digit.png`, `out/off_by_one.png`) during the AI-assisted build:

- 80: the print agrees with the equation. At Mach 1.38 the "4" of T/Tt = .7242 is worn and looks like a "1".
- 30: the print is one unit off in the last digit. The exact values lie 0.50 to 0.65 units away from the printed ones.
- 1: misprint in table II, Mach 1.19, A/A* = 1.026. The equation gives 1.0276.

Column positions were first guessed from the picture of the page, and 1,819 values matched. Measuring them from the characters and correcting the tilt raised that to 2,839, and rounding exact halves upwards to 2,841.

`myst build --html --execute`: 4 pages built and executed in 9 seconds.
