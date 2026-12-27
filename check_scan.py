"""python check_scan.py   Compares the printed tables with the equations and writes out/comparison.csv and pictures of the doubtful ones to out/."""
import collections
import csv
import json
import os

import pypdfium2
from PIL import Image, ImageDraw

from gasflow import scan

rows = scan.compare()
os.makedirs("out", exist_ok=True)
with open("out/comparison.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, rows[0].keys())
    w.writeheader()
    w.writerows(rows)
n = collections.Counter(r["how"] for r in rows)
by = {i: round(sum(r["how"] == "same" for r in rows if r["block"] == i) / sum(r["block"] == i for r in rows), 3) for i in range(len(scan.BLOCKS))}
print(json.dumps({"values": len(rows), "counts": dict(n), "share_same_by_block": by}, indent=1))
KINDS = {"last digit off by one": "off_by_one", "one digit differs": "one_digit"}      # a slip of the scanner, or of the authors?
pdf, zoom = pypdfium2.PdfDocument(scan.fetch()), 3
pages = {b.page: pdf[b.page].render(scale=scan.SCALE * zoom).to_pil() for b in scan.BLOCKS}
for kind, name in KINDS.items():
    doubt = [r for r in rows if r["how"] == kind]
    sheet = Image.new("RGB", (1320, 62 * -(-len(doubt) // 4)), "white")
    for i, r in enumerate(doubt):
        left, right = scan.BLOCKS[r["block"]].spans[r["column"]]
        x, y = i % 4 * 330, i // 4 * 62
        # the right-hand columns sit a little higher on the page than the left-hand ones
        up = r["tilt"] * (left - scan.BLOCKS[r["block"]].spans[0][0])
        sheet.paste(pages[r["page"]].crop((int(left * zoom), int((r["y"] + up - 7) * zoom), int((right + 8) * zoom), int((r["y"] + up + 7) * zoom))), (x + 4, y + 16))
        ImageDraw.Draw(sheet).text((x + 4, y + 2), f"M {r['mach']} {r['name'][:16]} calc {r['computed']} read {r['read']}", fill="blue")
    sheet.save(f"out/{name}.png")
