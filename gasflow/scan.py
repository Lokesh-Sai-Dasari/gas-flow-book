"""Reads tables I and II (to Mach 3.04) of the scanned report and compares every value with the equations.

The text layer of the scan is poor: digits are missing or wrong and columns run together. So the position of each character is used.
Rows are found by fitting a line through the Mach numbers that can be read, and columns by their place on the page.
"""
import os
import urllib.request
from dataclasses import dataclass

import numpy as np

import gasflow as f

URL = "https://ntrs.nasa.gov/api/citations/19930091059/downloads/19930091059.pdf"
SCALE = 1.6                                             # the column edges below are in pixels of a page drawn at this scale
SUB = ["pressure", "density", "temperature", "beta", "dynamic_pressure", "area", "speed"]
SUPER = SUB + ["turning_angle", "mach_angle", "shock_mach", "shock_pressure", "shock_density", "shock_temperature", "shock_total_pressure", "pitot"]
PLACES = dict(pressure=4, density=4, temperature=4, beta=4, dynamic_pressure=4, area=3, speed=5, turning_angle=3, mach_angle=2, shock_mach=4,
              shock_pressure=3, shock_density=3, shock_temperature=3, shock_total_pressure=4, pitot=4)


@dataclass
class Block:
    page: int
    first: float
    rows: int
    top: tuple          # y of the first and last row, in drawn pixels from the top
    spans: list         # left and right edge of the Mach column and of every other column; None where the scan has no text at all
    names: list


BLOCKS = [
    Block(21, 0.00, 50, (208, 741),
          [(79, 109), (124, 162), (181, 217), (235, 277), (293, 326), (335, 370), (391, 441), (452, 494)], SUB),
    Block(21, 0.50, 51, (199, 757),
          [(517, 543), (558, 598), (619, 656), (671, 712), (722, 758), (770, 805), (832, 878), (887, 933)], SUB),
    Block(21, 1.00, 25, (891, 1153),
          [(84, 120), (126, 159), (185, 222), (244, 279), (311, 350), (356, 388), (422, 461), (468, 503), (543, 573), (583, 621), (634, 669), (687, 722), (727, 762), (781, 820), (827, 865), (887, 923)], SUPER),
    Block(22, 1.25, 90, (194, 1172),
          [(98, 138), (139, 181), (198, 239), (258, 298), (318, 367), (370, 410), (437, 480), (482, 532), (544, 594), (598, 645), (648, 692), (702, 744), (746, 788), (797, 844), (842, 887), (898, 943)], SUPER),
    Block(23, 2.15, 90, (198, 1179),
          [(72, 106), (114, 148), (173, 203), (232, 263), None, (344, 378), (410, 447), (456, 498), (518, 559), (573, 610), (624, 657), None, None, (771, 807), (818, 851), (877, 912)], SUPER),
]


def fetch(path="data/report.pdf"):
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        urllib.request.urlretrieve(URL, path + ".part")
        os.replace(path + ".part", path)
    return path


def digits(text):
    """Digits of a printed number, without leading zeros. Letters that a scanner confuses with digits are turned back."""
    return "".join(c for c in text.translate(str.maketrans("OolI|", "00111")) if c.isdigit()).lstrip("0")


def printed(name, m):
    """The digits the report should show: a fixed number of places, or four figures and a power of ten for small values."""
    v, places = float(getattr(f, name)(m)), PLACES[name]
    if name == "beta" and v >= 1: places = 3
    if name == "area" and m < 1: places = 4
    if name == "turning_angle" and v < 1: places = 4
    if name == "shock_pressure" and v >= 10: places = 2
    if not np.isfinite(v): return ""
    v *= 1 + 1e-12                                       # exact halves, such as 1.6875, round up as people do
    if name in ("pressure", "density", "dynamic_pressure", "pitot") and 0 < v < 0.1:
        return digits(f"{v:.3e}".split("e")[0])
    return digits(f"{v:.{places}f}")


def line_of(i): return i + 0.6 * (i // 5)               # rows come in groups of five with a small gap


def cells(pdf, b):
    """({(row, column): text}, y of every row, tilt of the page)"""
    page = pdf[b.page]
    text, height = page.get_textpage(), page.get_height()
    chars = []
    for i in range(text.count_chars()):
        c = text.get_text_range(i, 1)
        if c.strip() and c.isprintable():
            x0, y0, x1, y1 = text.get_charbox(i)
            chars.append(((x0 + x1) / 2 * SCALE, (height - (y0 + y1) / 2) * SCALE, c))
    grid = np.array([line_of(i) for i in range(b.rows)])
    y = b.top[0] + grid * (b.top[1] - b.top[0]) / grid[-1]

    # Scanned pages are slightly turned. The right tilt puts the digits closest to the lines.
    x0 = b.spans[0][0]
    ds = np.array([(x, cy) for x, cy, c in chars if c.isdigit() and x0 < x < b.spans[-1][1] and y[0] - 6 < cy < y[-1] + 6])
    tilts = np.arange(-0.016, 0.0161, 0.0005)

    def tilt():
        off = [np.abs((ds[:, 1] - t * (ds[:, 0] - x0))[:, None] - y[None, :]).min(axis=1).clip(max=4).mean() for t in tilts]
        return tilts[int(np.argmin(off))]
    lean = 0.0

    def gather():
        out = {}
        gap = np.diff(y).min() / 2
        for x, cy, c in chars:
            cy = cy - lean * (x - x0)
            k, r = next((k for k, e in enumerate(b.spans) if e and e[0] <= x <= e[1]), None), int(np.abs(y - cy).argmin())
            if k is not None and abs(y[r] - cy) <= gap:
                out.setdefault((r, k), []).append((x, c, cy))
        return out
    for _ in range(3):                                  # settle the rows on characters that already read as the right Mach number
        found = gather()
        good = [(line_of(r), np.mean([c[2] for c in v if c[1].isdigit()])) for (r, k), v in found.items()
                if k == 0 and digits("".join(c[1] for c in sorted(v))) == digits(f"{b.first + r / 100:.2f}") != ""]
        if len(good) > b.rows / 3:
            slope, start = np.polyfit(*zip(*good), 1)
            y = start + slope * grid
        lean = tilt()
    return {k: "".join(c[1] for c in sorted(v)) for k, v in gather().items()}, y, lean


def compare(path=None):
    """One record per printed value: where it is, what was read, what the equations give, and how the two relate."""
    import pypdfium2
    pdf, out = pypdfium2.PdfDocument(path or fetch()), []
    for n, b in enumerate(BLOCKS):
        found, y, lean = cells(pdf, b)
        for r in range(b.rows):
            m = round(b.first + r / 100, 2)
            for k, name in enumerate(b.names, 1):
                want, got = printed(name, m), digits(found.get((r, k), ""))
                if want == "": continue                  # zero or infinity
                if b.spans[k] is None: how = "no text"
                elif got == want: how = "same"
                elif len(got) != len(want): how = "digits missing" if len(got) < len(want) else "extra digits"
                elif abs(int(got) - int(want)) == 1: how = "last digit off by one"
                elif sum(a != c for a, c in zip(got, want)) == 1: how = "one digit differs"
                else: how = "several digits differ"
                out.append(dict(block=n, page=b.page, row=r, column=k, mach=m, name=name, read=got, computed=want, how=how, y=float(y[r]), tilt=float(lean)))
    return out
