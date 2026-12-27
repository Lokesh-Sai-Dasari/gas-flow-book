# gas-flow-book

NACA Report 1135 (1953) is a classic reference for air moving near or above the speed of sound: 70 scanned pages of equations, tables and charts. This project turns its central part into an interactive online book and a small Python library, and checks the printed tables against the equations on the way.

Built with AI pair-programming (Claude Code); I reviewed and ran it.

![A page of the book: a chart of shock wave angles with a slider for the Mach number](docs/shocks.png)

## What it found

- 3,776 printed values up to Mach 3.04 were compared with the equations. **2,841 agree digit for digit.** 111 differ in one digit, and those were looked at on an enlarged picture of the page: 80 were misread by the machine that made the PDF's text layer, 30 are printed one unit off in the last digit, and **one is a misprint**: at Mach 1.19 the area ratio should be 1.028, not 1.026.
- The other 824 values have missing or badly damaged text and were not checked.

## What is in it

- `gasflow/`: the equations as functions for numbers or whole arrays, for any gas: flow without losses, shock waves, and wedges.
- `gasflow/scan.py`: reads the scanned tables. The text layer runs columns together, so it uses the position of every character and corrects the tilt of the page.
- `book/`: four chapters written in MyST Markdown, the format behind Jupyter Book. The code in them runs when the book is built, and the Plotly charts have sliders that work without a server.

## Run it (Python 3.12, Node.js 20 or later for the book)

```
pip install -r requirements.txt
python -m pytest -q
python check_scan.py                                 # downloads the report, writes out/comparison.csv
cd book && myst build --html --execute               # the book, in book/_build/html
```

Source: Ames Research Staff, *Equations, Tables, and Charts for Compressible Flow*, [NACA Report 1135](https://ntrs.nasa.gov/citations/19930091059), a work of the US government.
