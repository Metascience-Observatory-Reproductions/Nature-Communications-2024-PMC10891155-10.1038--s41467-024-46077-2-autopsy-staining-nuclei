"""Print the README's "Published vs generated values" table (HTML) from compare.csv.

Generated values are rounded as the sheet prints them; a generated value in italics does not
reproduce the published cell (see "Not explained" in README.md).
"""
import csv
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
COLS = [("SSIM", 15), ("# of nuclei (VS)", 0), ("# of nuclei (HS)", 0),
        ("Average nuclei size (VS)", 7), ("Average nuclei size (HS)", 7)]

cells = defaultdict(dict)
for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")):
    cells[int(r["sheet_row"])][r["column"]] = r


def fmt(v, dec):
    if dec == 0:
        return str(round(v))
    if dec == 15:
        return f"{v:.15g}"
    return f"{v:.{dec}f}".rstrip("0")


def same(col, pub, gen):
    if col.startswith("# of"):
        return pub == round(gen)
    return abs(pub - gen) <= (5e-15 if col == "SSIM" else 5e-8)


out = ["<table>", "<tr><th rowspan=2>sheet row</th>"
       + "".join(f"<th colspan=2>{c}</th>" for c, _ in COLS) + "</tr>",
       "<tr>" + "<th>published</th><th>generated</th>" * len(COLS) + "</tr>"]
for row in sorted(cells):
    tds = [f"<td>{row}</td>"]
    for col, dec in COLS:
        r = cells[row][col]
        pub, gen = float(r["published"]), float(r["generated"])
        g = fmt(gen, dec)
        if dec == 15:
            g = f"{gen:.10f}" if not same(col, pub, gen) else g
        tds.append(f"<td>{r['published']}</td>")
        tds.append(f"<td>{g}</td>" if same(col, pub, gen) else f"<td><i>{g}</i></td>")
    out.append("<tr>" + "".join(tds) + "</tr>")
out.append("</table>")
print("\n".join(out))
