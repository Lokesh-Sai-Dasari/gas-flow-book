---
kernelspec:
  name: python3
  display_name: Python 3
title: Are the printed tables right?
---

Before replacing a source like this with software, it is worth asking whether the two agree.

The PDF has a hidden text layer, made by a machine that read the scan. It is unreliable: digits are wrong or missing, and columns run together. `gasflow/scan.py` therefore uses the *position* of each character. It corrects the slight tilt of the page, finds the rows from the Mach numbers and the columns from their place, and compares each value with the equation, rounded to the same number of digits.

```{code-cell} python
:tags: [remove-input]
import sys; sys.path.insert(0, "..")
import collections, plotly.graph_objects as go
from gasflow import scan
rows = scan.compare(scan.fetch("../data/report.pdf"))
n = collections.Counter(r["how"] for r in rows)
order = ["same", "digits missing", "no text", "one digit differs", "last digit off by one", "several digits differ", "extra digits"]
fig = go.Figure(go.Bar(y=order[::-1], x=[n[k] for k in order[::-1]], orientation="h", marker_color=["#1f5f8b" if k == "same" else "#b9c4cc" for k in order[::-1]], text=[f"{n[k]:,}" for k in order[::-1]], textposition="outside", cliponaxis=False))
fig.update_layout(template="plotly_white", height=330, margin=dict(l=150, r=50, t=20, b=40), xaxis_title="Printed values")
fig.show()
```

Up to Mach 3.04 the tables hold 3,776 values that can be compared. 2,841 agree digit for digit, which could hardly happen by chance with four or five digits. The values with one wrong digit are the interesting ones, because either the machine or the authors could be at fault. All 111 of them were compared with the picture of the page by eye:

| What the picture shows | Values |
|---|---|
| The print agrees with the equation, and the machine misread it | 80 |
| The print is one unit off in the last digit | 30 |
| The print is wrong | 1 |

**The one misprint** is in table II at Mach 1.19. The report gives $A/A_*$ = 1.026, and the equation gives 1.028. The neighbours show it as well:

```{code-cell} python
import gasflow as f
for m, printed in ((1.17, 1.022), (1.18, 1.025), (1.19, 1.026), (1.20, 1.030), (1.21, 1.033)):
    print(m, printed, round(float(f.area(m)), 4))
```

The 30 values that are one unit off were all close calls. The exact number lies within 0.15 units of the point where rounding changes direction, so a tiny error in an earlier step of the calculation is enough to explain it.

What this cannot say: 824 values have missing text, or text too damaged to compare. They were not checked.
