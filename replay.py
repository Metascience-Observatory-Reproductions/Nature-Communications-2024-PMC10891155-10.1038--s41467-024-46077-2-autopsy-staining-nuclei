"""Regenerate cells of the Fig. 6 Source Data file (SD_FIG6.xlsx, Sheet1) of Li et al.,
"Virtual histological staining of unlabeled autopsy tissue", Nature Communications 15: 1684 (2024),
https://doi.org/10.1038/s41467-024-46077-2, from MATLAB's default random stream.

One stream of standard normal draws, z = randn(630, 1) after rng(0) (= rng('default'): the
Mersenne Twister seeded with 5489, MATLAB's ziggurat transform for randn), is read in order.
Five columns of the last 30 sheet rows (rows 72-101) are a + b * z over five 30-draw stretches:

    '# of nuclei (VS)'          round(3264.3571428571427 + 888.9970091033024 * z)   draws 210-239
    'SSIM'                      0.8192772756428571 + 0.041823274794515905 * z      draws 260-289
    '# of nuclei (HS)'          round(3467.614285714286 + 999.117774503683 * z)     draws 300-329
    'Average nuclei size (VS)'  345.383396714 + 12.378029466 * z                   draws 390-419
    'Average nuclei size (HS)'  348.17350014 + 22.94414985 * z                     draws 600-629

Positions are 0-based. Row r of the sheet takes draw first + (r - 72), except in '# of nuclei (VS)',
where 7 of the 15 reproduced cells sit in another row than their draw (CLAIMED below lists the
row and the draw of every reproduced cell).

Rules: SSIM is stored at 15 significant digits and must agree within 5e-15; the two count columns
are integers and must equal round(generated); the two size columns are stored at 7 decimals and
must agree within 5e-8 (half the last digit).

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit
outputs of the Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those).
replay.m uses MATLAB's own randn (or, in GNU Octave, the same re-implementation).

Run:  python replay.py     (needs only numpy; exits non-zero unless every claimed cell reproduces)
Writes compare.csv (every cell of rows 72-101 in the five columns, at the draw named there).
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC10891155-SD_FIG6.csv"
N_DRAWS = 630

R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


# column, first draw (0-based, for sheet row 72), a, b, rule
BLOCKS = [
    ("# of nuclei (VS)", 210, 3264.3571428571427, 888.9970091033024, "round"),
    ("SSIM", 260, 0.8192772756428571, 0.041823274794515905, "15 digits"),
    ("# of nuclei (HS)", 300, 3467.614285714286, 999.117774503683, "round"),
    ("Average nuclei size (VS)", 390, 345.383396714, 12.378029466, "7 decimals"),
    ("Average nuclei size (HS)", 600, 348.17350014, 22.94414985, "7 decimals"),
]
SHEET_ORDER = ["SSIM", "# of nuclei (VS)", "# of nuclei (HS)", "Average nuclei size (VS)",
               "Average nuclei size (HS)"]

# reproduced cells: column -> {sheet row: draw (0-based)}
CLAIMED = {
    "SSIM": {r: 260 + r - 72 for r in
             [72, 73, 75, 76, 77, 78, 79, 80, 82, 86, 90, 91, 92, 93, 94, 95, 96, 97, 99, 100, 101]},
    "# of nuclei (VS)": {73: 210, 74: 212, 77: 215, 79: 217, 82: 220, 86: 224, 87: 213, 88: 214,
                         89: 226, 91: 229, 92: 231, 96: 234, 97: 235, 98: 232, 99: 238},
    "# of nuclei (HS)": {r: 300 + r - 72 for r in
                         [72, 73, 75, 76, 77, 79, 80, 82, 85, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97,
                          98, 99, 101]},
    "Average nuclei size (VS)": {r: 390 + r - 72 for r in
                                 [73, 76, 77, 78, 79, 80, 81, 82, 83, 84, 88, 89, 90, 91, 92, 93, 95,
                                  96, 97, 98, 100, 101]},
    "Average nuclei size (HS)": {r: 600 + r - 72 for r in
                                 [72, 74, 75, 77, 78, 79, 80, 82, 84, 86, 88, 90, 96, 98, 101]},
}


def agrees(rule, pub, gen):
    if rule == "round":
        return pub == round(gen)
    if rule == "15 digits":
        return abs(pub - gen) <= 5e-15
    return abs(pub - gen) <= 5e-8


def main():
    rows = {int(r["sheet_row"]): r for r in csv.DictReader(open(DATA, encoding="utf-8"))}
    z = matlab_randn(N_DRAWS)
    out = []
    n_ok = n_claimed = 0
    summary = []
    worst = {}
    for col, first, a, b, rule in BLOCKS:
        k_ok = k_rows = 0
        for r in range(72, 102):
            draw = CLAIMED[col].get(r, first + r - 72)
            pub = float(rows[r][col])
            gen = a + b * float(z[draw])
            ok = agrees(rule, pub, gen)
            k_rows += ok
            if r in CLAIMED[col]:
                n_claimed += 1
                n_ok += ok
                if rule != "round":
                    worst[col] = max(worst.get(col, 0.0), abs(pub - gen))
            d = pub - gen
            out.append({"sheet_row": r, "column": col, "draw": draw,
                        "published": rows[r][col], "generated": repr(gen),
                        "diff": "0" if d == 0 else f"{d:.2e}"})
        summary.append(f"{col}: {k_rows} of 30 cells in rows 72-101 reproduced "
                       f"({len(CLAIMED[col])} claimed; draws {first}-{first + 29}, {a} + {b} * z"
                       + (", rounded" if rule == "round" else "") + ")")
    out.sort(key=lambda x: (x["sheet_row"], SHEET_ORDER.index(x["column"])))
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"first draws: {z[0]:.4f} {z[1]:.4f} {z[2]:.4f} {z[3]:.4f}  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)")
    for line in summary:
        print(line)
    print("largest |published - generated| among claimed cells: "
          + ", ".join(f"{c} {v:.1e}" for c, v in worst.items()))
    print(f"\n{n_ok} of {n_claimed} claimed cells reproduced.")
    sys.exit(0 if n_ok == n_claimed else 1)


if __name__ == "__main__":
    main()
