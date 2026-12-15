"""Draw the Fig. 6 Source Data values on the published Fig. 6 (overlays/figure_6_overlay.png) and
compare the published box plots with box plots recomputed from the file (figure_comparison.csv).

Fig. 6 of the article is a raster image inside the article PDF, so no plotted point can be read
back as a number. Instead:
  - every box (quartiles, median, whisker ends) is recomputed from PMC10891155-SD_FIG6.csv
    (linear-interpolation percentiles; whiskers at the most extreme values within 1.5 x IQR, as the
    caption states) and drawn as black dashes across the box, with black caps at the whisker ends
    and open black squares at the values beyond the whiskers;
  - the file's 100 values of each box are drawn as short dashes in the right half of the box:
    red for cells that replay.py reproduces (compare.csv), blue for the other cells;
  - the published box lines (grey horizontal lines across the box, and the whisker caps) are read
    off the image and converted with the panel's own tick marks; figure_comparison.csv lists both.

Needs PyMuPDF, NumPy and matplotlib. The PDF is not redistributed: put the article PDF
(10.1038--s41467-024-46077-2.pdf, from https://doi.org/10.1038/s41467-024-46077-2 or the PMC
Open Access bucket, PMC10891155.1) in sources/.
Tick-mark and box positions below are pixel coordinates in the embedded figure image (1947 x 593
pixels), read from the tick marks and box outlines of each panel.
"""
import csv
from pathlib import Path

import matplotlib
import numpy as np
import pymupdf

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41467-024-46077-2.pdf"
DATA = HERE / "PMC10891155-SD_FIG6.csv"
OUT = HERE / "overlays"
PAGE = 8                                   # 0-based page index of Fig. 6
CLIP = (40, 45, 560, 249)                  # page points: the figure with titles and legend
ZOOM = 6                                   # pixels per point

# y calibration per panel: two labelled tick marks, (image row, axis value)
#   SSIM: ticks 0.95 (top) and 0.65 (bottom); PSNR: ticks 24 and 14;
#   # of Nuclei: ticks 7000 and 0; Average size: ticks 450 and 150.
CAL = {
    "SSIM": ((9.5, 0.95), (583.0, 0.65)),
    "PSNR": ((62.5, 24.0), (583.0, 14.0)),
    "count": ((9.74, 7000.0), (582.96, 0.0)),
    "size": ((11.0, 450.0), (584.5, 150.0)),
}
# boxes: panel title, column of the file, calibration, (left, right) inner edges in image columns
BOXES = [
    ("SSIM", "SSIM", "SSIM", (106, 437)),
    ("PSNR", "PSNR", "PSNR", (609, 941)),
    ("# of Nuclei, virtually stained", "# of nuclei (VS)", "count", (1130, 1278)),
    ("# of Nuclei, histochemically stained", "# of nuclei (HS)", "count", (1301, 1447)),
    ("Average size of nuclei, virtually stained", "Average nuclei size (VS)", "size", (1598, 1746)),
    ("Average size of nuclei, histochemically stained", "Average nuclei size (HS)", "size", (1776, 1923)),
]
STATS = ["lower whisker", "Q1", "median", "Q3", "upper whisker"]


def to_value(cal, row):
    (r0, v0), (r1, v1) = cal
    return v0 + (row - r0) * (v1 - v0) / (r1 - r0)


def to_row(cal, value):
    (r0, v0), (r1, v1) = cal
    return r0 + (value - v0) * (r1 - r0) / (v1 - v0)


def box_stats(v):
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    iqr = q3 - q1
    inside = v[(v >= q1 - 1.5 * iqr) & (v <= q3 + 1.5 * iqr)]
    lo, hi = inside.min(), inside.max()
    return {"lower whisker": lo, "Q1": q1, "median": med, "Q3": q3, "upper whisker": hi,
            "outliers": v[(v < lo) | (v > hi)]}


def runs(idx):
    out, cur = [], [idx[0]]
    for r in idx[1:]:
        if r - cur[-1] <= 1:
            cur.append(r)
        else:
            out.append(cur)
            cur = [r]
    out.append(cur)
    return [float(np.mean(c)) + 0.5 for c in out]      # pixel centres


def published_lines(img, x0, x1):
    """Rows of the grey lines across the box (Q3, median, Q1) and of the whisker caps."""
    g, sat = img.mean(2), img.max(2) - img.min(2)
    grey = (g < 170) & (sat < 30)
    w, cx = x1 - x0, (x0 + x1) // 2
    full = grey[:, x0 + 5:x1 - 5].mean(1)
    cap = grey[:, cx - w // 5:cx + w // 5].mean(1)
    full_rows = [r for r in runs(np.nonzero(full > 0.8)[0]) if 20 < r < 570]     # drop the frame
    cap_rows = runs(np.nonzero((cap > 0.8) & (full < 0.8))[0])
    q3, med, q1 = full_rows
    return {"upper whisker": min(cap_rows), "Q3": q3, "median": med, "Q1": q1, "lower whisker": max(cap_rows)}


def main():
    OUT.mkdir(exist_ok=True)
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    data = {c: np.array([float(r[c]) for r in rows]) for c in rows[0] if c != "sheet_row"}
    sheet_rows = [int(r["sheet_row"]) for r in rows]
    reproduced = set()
    for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")):
        pub, gen = float(r["published"]), float(r["generated"])
        ok = (pub == round(gen)) if r["column"].startswith("# of") else \
            abs(pub - gen) <= (5e-15 if r["column"] == "SSIM" else 5e-8)
        if ok:
            reproduced.add((int(r["sheet_row"]), r["column"]))

    doc = pymupdf.open(PDF)
    page = doc[PAGE]
    info = page.get_image_info(xrefs=True)[0]
    bx0, by0, bx1, by1 = info["bbox"]
    pix = pymupdf.Pixmap(doc, info["xref"])
    emb = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(int)
    sx, sy = (bx1 - bx0) / pix.width, (by1 - by0) / pix.height      # points per image pixel
    crop = page.get_pixmap(matrix=pymupdf.Matrix(ZOOM, ZOOM), clip=pymupdf.Rect(*CLIP))
    base = np.frombuffer(crop.samples, np.uint8).reshape(crop.height, crop.width, crop.n)[:, :, :3]

    def px(col):            # image column -> crop pixel x
        return ((bx0 + col * sx) - CLIP[0]) * ZOOM

    def py(row):            # image row -> crop pixel y
        return ((by0 + row * sy) - CLIP[1]) * ZOOM

    comp, worst_px = [], 0.0
    fig, axes = plt.subplots(2, 1, figsize=(crop.width / 150, 2 * crop.height / 150 + 0.9), dpi=150)
    for ax in axes:
        ax.imshow(base)
        ax.set_axis_off()
    ax = axes[1]
    n_red = n_blue = 0
    for title, col, calname, (x0, x1) in BOXES:
        cal = CAL[calname]
        v = data[col]
        st = box_stats(v)
        pub = published_lines(emb, x0, x1)
        unit = abs(to_value(cal, 1.0) - to_value(cal, 0.0))
        for s in STATS:
            fig_val = to_value(cal, pub[s])
            comp.append({"panel": title, "statistic": s, "from_file": f"{st[s]:.6g}",
                         "read_off_figure": f"{fig_val:.6g}", "diff": f"{st[s] - fig_val:.4g}",
                         "pixel_size": f"{unit:.4g}"})
            worst_px = max(worst_px, abs(to_row(cal, st[s]) - pub[s]))
        cx = (x0 + x1) / 2
        w = x1 - x0
        for s in ["Q1", "median", "Q3"]:
            y = py(to_row(cal, st[s]))
            ax.plot([px(x0), px(x1)], [y, y], color="black", lw=1.2, ls=(0, (3, 2)))
        for s in ["lower whisker", "upper whisker"]:
            y = py(to_row(cal, st[s]))
            ax.plot([px(cx - w / 4), px(cx + w / 4)], [y, y], color="black", lw=1.2, ls=(0, (3, 2)))
        for o in st["outliers"]:
            ax.plot(px(cx), py(to_row(cal, o)), marker="s", mfc="none", mec="black", ms=6, mew=1.0)
        for r, val in zip(sheet_rows, v):
            red = (r, col) in reproduced
            n_red += red
            n_blue += not red
            y = py(to_row(cal, val))
            xa, xb = (px(cx + w * 0.12), px(cx + w * 0.42)) if red else (px(cx + w * 0.12), px(cx + w * 0.30))
            ax.plot([xa, xb], [y, y], color="red" if red else "#1f5fd6", lw=0.9 if red else 0.6,
                    alpha=0.95 if red else 0.7)
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, list(comp[0]))
        wr.writeheader()
        wr.writerows(comp)
    n_close = sum(1 for c in comp if abs(float(c["diff"])) <= 1.5 * float(c["pixel_size"]))
    axes[0].set_title("Fig. 6 as published", fontsize=14)
    axes[1].set_title(f"Fig. 6: {n_close} of {len(comp)} box lines (quartiles, medians, whisker ends) recomputed "
                      f"from SD_FIG6.xlsx lie within 1.5 pixels of the published ones", fontsize=13)
    from matplotlib.lines import Line2D
    handles = [
        Line2D([], [], color="black", lw=1.2, ls=(0, (3, 2)), label="box and whisker ends recomputed from SD_FIG6.xlsx"),
        Line2D([], [], color="black", marker="s", mfc="none", ls="none", label="values beyond the whiskers (file)"),
        Line2D([], [], color="red", lw=1.2, label=f"file value reproduced by MATLAB rng(0); randn ({len(reproduced)} cells)"),
        Line2D([], [], color="#1f5fd6", lw=1.2, label="other file values"),
    ]
    axes[1].legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2, fontsize=11,
                   frameon=False)
    fig.tight_layout()
    fig.savefig(OUT / "figure_6_overlay.png", dpi=150)
    print(f"overlays/figure_6_overlay.png: {n_red} red and {n_blue} blue dashes; "
          f"{n_close} of {len(comp)} box lines within 1.5 pixels (largest difference {worst_px:.2f} pixels)")


if __name__ == "__main__":
    main()
