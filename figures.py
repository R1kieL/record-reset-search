"""Generate the two vector figures with ReportLab."""

import os
from pathlib import Path
from math import log
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from policy import width, threshold

os.environ.setdefault("SOURCE_DATE_EPOCH", "1798675200")
OUT = Path(__file__).resolve().parent / "paper" / "figures"
NAVY = "#1d2934"
MUTE = "#4b5e68"
TEAL = "#006c6b"
ORANGE = "#aa431d"
GRID = "#ccdadb"
PALE = "#e6f4f1"
LIGHT = "#f8efe3"


def start(name, w, h, title):
    OUT.mkdir(exist_ok=True)
    p = canvas.Canvas(str(OUT / (name + ".pdf")), pagesize=(w, h), invariant=1)
    p.setTitle(title)
    p.setAuthor("")
    p.setLineCap(1)
    p.setLineJoin(1)
    return p


def label(c, x, y, s, color=NAVY, size=11, font="Helvetica", align="left"):
    c.setFont(font, size)
    c.setFillColor(HexColor(color))
    fn = {
        "left": c.drawString,
        "center": c.drawCentredString,
        "right": c.drawRightString,
    }
    fn[align](x, y, s)


def line(c, points, color=GRID, size=0.65, dash=None, fill=None):
    c.saveState()
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(size)
    if dash:
        c.setDash(dash)
    path = c.beginPath()
    path.moveTo(*points[0])
    for point in points[1:]:
        path.lineTo(*point)
    if fill:
        path.close()
        c.setFillColor(HexColor(fill))
    c.drawPath(path, stroke=int(not fill), fill=int(bool(fill)))
    c.restoreState()


def dot(c, x, y, color):
    c.setFillColor(HexColor(color))
    c.circle(x, y, 3, stroke=0, fill=1)


def retreat():
    c = start("retreat", 560, 216, "A retreat threshold follows the outward record")

    def X(r):
        return 36 + (r - 1) * 81

    def Y(r):
        return 38 + r * 29

    rs = [1 + i / 100 for i in range(401)]
    hi = [(X(r), Y(r)) for r in rs]
    lo = [(X(r), Y(threshold(r, 1, True))) for r in rs]
    line(c, hi + lo[::-1], fill=PALE)
    for j in range(6):
        line(c, [(X(1), Y(j)), (X(5), Y(j))])
        label(c, 25, Y(j) - 3, str(j), MUTE, 10, align="right")
    for i in range(1, 6):
        label(c, X(i), 22, str(i), MUTE, 10, align="center")
    line(c, hi, NAVY, 1.5)
    line(c, lo, TEAL, 2.1)
    for r in [2, 3, 5]:
        y = threshold(r, 1, True)
        line(c, [(X(r), Y(y)), (X(r), Y(r))], ORANGE, 1.15, [2, 2])
        dot(c, X(r), Y(y), TEAL)
        dot(c, X(r), Y(r), NAVY)
        label(c, X(r), Y(y) - 16, f"{y:.3f}", TEAL, 10, "Helvetica-Bold", "center")
    label(c, 36, 200, "Distance from home / scale", NAVY, 12, "Helvetica-Bold")
    label(c, 198, 2, "Running record / scale", MUTE, 10.5, align="center")
    label(c, 391, 174, "Reading the boundary", NAVY, 12, "Helvetica-Bold")
    for y, col, s, sub in [
        (146, NAVY, "Record", "Furthest point reached"),
        (100, ORANGE, "Allowed retreat", "Before jumping home"),
        (54, TEAL, "Reset threshold", "Updated at each record"),
    ]:
        line(
            c, [(391, y + 4), (411, y + 4)], col, 1.8, [2, 2] if col == ORANGE else None
        )
        label(c, 419, y, s, col, 11, "Helvetica-Bold")
        label(c, 419, y - 15, sub, MUTE, 10)
    c.save()


def residual():
    c = start("residual", 560, 195, "Pointwise bounds and width errors")
    c.setFillColor(HexColor(LIGHT))
    c.rect(321, 35, 216, 124, stroke=0, fill=1)
    for j, (left, info) in enumerate(
        [(40, "Width difference"), (321, "Local performance test")]
    ):
        low, high = [(-0.002, 0.004), (0.95, 0.96)][j]
        ytick = [[-0.002, 0, 0.002, 0.004], [0.950, 0.955, 0.960]][j]

        def X(u):
            return left + 216 * u

        def Y(v):
            return 35 + 124 * (v - low) / (high - low)

        for a in ytick:
            line(c, [(X(0), Y(a)), (X(1), Y(a))])
            label(c, X(0) - 6, Y(a) - 3, f"{a:.3f}", MUTE, 9.5, align="right")
        xvals = [i / 1000 for i in range(1001)]

        def calc(x):
            w = 2 + 0.8 * (1 - x) / (1 + 7 * x)
            if j == 0:
                return 0 if x == 0 else width(-log(x) / 2, True) - width(-log(x) / 2)
            return (
                1
                + w
                + x * w * w / (1 + x) ** 2
                - 12.8 * x * x * w / ((1 + x) * (1 + 7 * x) ** 2)
            ) / 4

        ys = [calc(x) for x in xvals]
        if min(ys) < low or max(ys) > high:
            raise ValueError((min(ys), max(ys)))
        c0 = 0 if j == 0 else 0.95628897648572
        line(c, [(X(0), Y(c0)), (X(1), Y(c0))], NAVY, 1, [3, 3])
        line(
            c,
            [(X(x), Y(v)) for x, v in zip(xvals, ys)],
            TEAL if j == 0 else ORANGE,
            1.8,
        )
        for i in range(5):
            label(c, X(i / 4), 20, f"{i / 4:g}", MUTE, 9.5, align="center")
        label(c, left, 181, info, NAVY, 12, "Helvetica-Bold")
        label(
            c,
            left,
            168,
            ["Rational minus polynomial rule", "H / 4, with the minimax value dashed"][
                j
            ],
            MUTE,
            10,
        )
        label(c, X(0.5), 2, "Squared scale / squared record", MUTE, 10, align="center")
    c.save()


if __name__ == "__main__":
    retreat()
    residual()
