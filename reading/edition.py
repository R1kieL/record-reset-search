"""Typesetting and offline publishing helpers for an independent reading guide.

The geometry is in points, with y measured down from the top. The same vector
operations draw the cover plate in the guide and in the repository illustration.
"""

import math
import os
from dataclasses import dataclass
from functools import lru_cache
from html import escape
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.pdfdoc import PDFArray, PDFDictionary, PDFName, PDFString
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parent
W, H, M, R = 576, 768, 43, 533
B, D, ITALIC, S, F = "Text", "Display", "Italic", "Sans", "Strong"
FILES = {
    B: "SourceSerif4-Regular",
    D: "SourceSerif4Display-Regular",
    ITALIC: "SourceSerif4Display-It",
    S: "SourceSans3-Regular",
    F: "SourceSans3-Semibold",
}
for name, stem in FILES.items():
    fm.registerFont(TTFont(name, str(ROOT / "type" / (stem + ".ttf"))))
os.environ["SOURCE_DATE_EPOCH"] = "1798761600"  # 2027-01-01 UTC


@lru_cache(None)
def color(s):
    return HexColor(s)


def mix(a, b, p):
    """Mix two six-digit sRGB inks."""
    p = max(0.0, min(1.0, p))
    return "#" + "".join(
        f"{round(int(a[j : j + 2], 16) * (1 - p) + int(b[j : j + 2], 16) * p):02x}"
        for j in [1, 3, 5]
    )


def lin(a, b, u):
    return (a[0] * (1 - u) + b[0] * u, a[1] * (1 - u) + b[1] * u)


def polar(x, y, r, t):
    return (x + r * math.cos(t), y + r * math.sin(t))


def arc(x, y, r, a, b, n=48):
    return [polar(x, y, r, a + (b - a) * i / n) for i in range(n + 1)]


def length(s, face, size, tracking=0):
    return fm.stringWidth(s, face, size) + tracking * max(0, len(s) - 1)


def write_text(path, content):
    path.write_bytes((content.rstrip() + "\n").encode("utf-8"))


def pts(x):
    return f"{x:.3f}".rstrip("0").rstrip(".") or "0"


@dataclass(frozen=True)
class Edition:
    number: int
    field: str
    name: str
    accent: str
    second: str
    dark: str
    light: str
    paper: str
    art_bg: str
    art_fg: str
    art_mark: str
    website: str
    prompt: str
    papers: dict[str, int]
    short: str


class Art:
    """Shared path renderer. The SVG contains no fonts or external references."""

    def __init__(self, c, bg, fg, mark, y=94):
        self.bg, self.fg, self.mark = bg, fg, mark
        self.c = c
        self.y = y
        self.source = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1152" height="760" viewBox="0 0 576 380" role="img" aria-labelledby="desc">',
            f'<rect width="576" height="380" fill="{bg}"/>',
        ]
        c.saveState()
        cap = c.beginPath()
        cap.rect(0, H - y - 380, W, 380)
        c.clipPath(cap, fill=0, stroke=0)
        c.setLineCap(1)
        c.setLineJoin(1)
        self.source.append('<g stroke-linecap="round" stroke-linejoin="round">')

    def dot(self, x, y, r, c, edge=None, lw=0.5):
        svg = f'<circle cx="{pts(x)}" cy="{pts(y)}" r="{pts(r)}" fill="{c or "none"}"'
        if c:
            self.c.setFillColor(color(c))
        if edge:
            self.c.setLineWidth(lw)
            self.c.setStrokeColor(color(edge))
            svg += f' stroke="{edge}" stroke-width="{pts(lw)}"'
        self.c.circle(x, H - self.y - y, r, fill=bool(c), stroke=bool(edge))
        self.source.append(svg + "/>")

    def line(self, xy, c=None, lw=0.6, fill=None, close=False):
        seq = list(xy)
        path = self.c.beginPath()
        path.moveTo(seq[0][0], H - self.y - seq[0][1])
        for x, y in seq[1:]:
            path.lineTo(x, H - self.y - y)
        if close:
            path.close()
        if c:
            self.c.setStrokeColor(color(c))
            self.c.setLineWidth(lw)
        if fill:
            self.c.setFillColor(color(fill))
        self.c.drawPath(path, stroke=bool(c), fill=bool(fill))
        d = (
            "M"
            + " ".join(pts(x) + "," + pts(y) for x, y in seq)
            + ("Z" if close else "")
        )
        self.source.append(
            f'<path d="{d}" stroke="{c or "none"}" stroke-width="{pts(lw)}" fill="{fill or "none"}"/>'
        )

    def finish(self, alt):
        self.c.restoreState()
        self.source.insert(1, '<title id="desc">' + escape(alt) + "</title>")
        write_text(
            ROOT / "frontispiece.svg", "\n".join(self.source + ["</g>", "</svg>"])
        )


class Book:
    def __init__(self, meta, filename="guide.pdf"):
        self.meta = meta
        self.num = 0
        self.fn = ROOT / "output" / "pdf" / filename
        self.fn.parent.mkdir(exist_ok=True, parents=True)
        self.c = Canvas(
            str(self.fn),
            pagesize=(W, H),
            invariant=1,
            pageCompression=1,
            initialFontName=S,
            initialFontSize=12,
        )
        self.c.setTitle(meta.name)
        self.c.setSubject(meta.field + " | Illustrated guide to the working papers")
        self.c.setAuthor("")
        self.c.setCreator("OpenAI Codex")
        self.c.setViewerPreference("DisplayDocTitle", "true")
        self._canvas(False)
        self.pages = []
        self.text_boxes = []

    def _canvas(self, dark):
        m = self.meta
        self.reverse = dark
        self.bg = m.dark if dark else m.paper
        self.ink = "#fbf5e8" if dark else "#202522"
        self.a = m.light if dark else m.accent
        self.b = (
            m.art_mark
            if dark and m.art_bg == m.dark
            else ("#ebbe83" if dark else m.second)
        )
        self.faint = mix(self.bg, self.ink, 0.25 if dark else 0.23)
        self.tint = mix(self.bg, self.a, 0.105 if dark else 0.084)
        self.gray = mix(self.bg, self.ink, 0.74 if dark else 0.72)
        self.c.setLineCap(1)
        self.c.setLineJoin(1)

    def box(self, x, y, w, h, fill):
        self.c.setFillColor(color(fill))
        self.c.rect(x, H - y - h, w, h, fill=1, stroke=0)

    def dot(self, x, y, r, fill=None, stroke=None, lw=1):
        if stroke:
            self.c.setStrokeColor(color(stroke))
            self.c.setLineWidth(lw)
        if fill:
            self.c.setFillColor(color(fill))
        self.c.circle(x, H - y, r, stroke=bool(stroke), fill=bool(fill))

    def line(self, xy, c=None, lw=0.75, dash=None, fill=None, close=False):
        seq = list(xy)
        p = self.c.beginPath()
        p.moveTo(seq[0][0], H - seq[0][1])
        for x, y in seq[1:]:
            p.lineTo(x, H - y)
        if close:
            p.close()
        self.c.saveState()
        if dash:
            self.c.setDash(dash)
        if c or not fill:
            self.c.setStrokeColor(color(c or self.ink))
            self.c.setLineWidth(lw)
        if fill:
            self.c.setFillColor(color(fill))
        self.c.drawPath(p, fill=bool(fill), stroke=bool(c or not fill))
        self.c.restoreState()

    def arrow(self, x1, y1, x2, y2, c=None, lw=1.2, tip=5, dash=None):
        c = c or self.a
        angle = math.atan2(y1 - y2, x1 - x2)
        self.line([(x1, y1), polar(x2, y2, 0.55 * tip, angle)], c, lw, dash)
        self.line(
            [
                polar(x2, y2, tip, angle - 0.45),
                (x2, y2),
                polar(x2, y2, tip, angle + 0.45),
            ],
            fill=c,
            close=True,
        )

    def rule(self, y, x=M, end=R, c=None, lw=0.55):
        self.line([(x, y), (end, y)], c or self.faint, lw)

    def text(self, x, y, s, sz=12, face=S, col=None, align="left", tr=0, limit=None):
        s = str(s)
        w = length(s, face, sz, tr)
        xx = x - ({"left": 0, "mid": 0.5, "right": 1}[align] * w)
        if xx < 6 or xx + w > W - 6 or y > H - 7 or (limit and w > limit + 0.01):
            raise ValueError(
                f"Page {self.num} ({xx:.2f}, {y:.2f}) width {w:.2f}/{limit}: {s}"
            )
        table = fm.getFont(face).face.charToGlyph
        missing = {ch for ch in s if not table.get(ord(ch))}
        if missing:
            raise ValueError(f"{face}: missing {missing} on page {self.num}")
        self.text_boxes.append((self.num, xx, y, xx + w, sz, s))
        self.c.setFillColor(color(col or self.ink))
        t = self.c.beginText(xx, H - y)
        t.setFont(face, sz)
        if tr:
            t.setCharSpace(tr)
        t.textOut(s)
        if tr:
            t.setCharSpace(0)
        self.c.drawText(t)
        return w

    def mid(self, x, y, s, sz=12, face=S, col=None, **kw):
        return self.text(x, y, s, sz, face, col, "mid", **kw)

    def right(self, x, y, s, sz=12, face=S, col=None, **kw):
        return self.text(x, y, s, sz, face, col, "right", **kw)

    def cap(self, x, y, s, col=None, sz=9.8, align="left", tr=1.15):
        return self.text(x, y, s.upper(), sz, F, col or self.a, align, tr=tr)

    def para(
        self,
        x,
        y,
        width,
        s,
        sz=13.8,
        face=B,
        col=None,
        leading=None,
        limit=None,
        align="left",
    ):
        """Balanced ragged right text. Keep short final words with a neighbor."""
        leading = leading or sz * 1.405
        words = s.split()
        best = {len(words): (0, [])}
        for i in reversed(range(len(words))):
            options = []
            for j in range(i + 1, len(words) + 1):
                line = " ".join(words[i:j])
                w = length(line, face, sz)
                if w > width:
                    break
                if j not in best:
                    continue
                cost, tail = best[j]
                penalty = (
                    ((width - w) / width) ** 2
                    if j < len(words)
                    else max(0.34 - w / width, 0) ** 2 * 2.6
                )
                options.append((cost + penalty + 0.12, [line] + tail))
            if options:
                best[i] = min(options)
        if 0 not in best:
            raise ValueError(f"Impossible line on p{self.num}: {s}")
        lines = best[0][1]
        if limit and y + (len(lines) - 1) * leading > limit + 0.01:
            raise ValueError(
                f"Page {self.num} text ends at {y + (len(lines) - 1) * leading:.1f} > {limit}: {s}"
            )
        for j, line in enumerate(lines):
            self.text(x, y + j * leading, line, sz, face, col, align)
        return y + (len(lines) - 1) * leading

    def link(self, x, top, w, height, to):
        rect = (x, H - top - height, x + w, H - top)
        if isinstance(to, int):
            self.c.linkRect("", f"p{to}", rect, relative=0, thickness=0)
        elif isinstance(to, tuple):
            stem, page = to
            if stem not in self.meta.papers or not 1 <= page <= self.meta.papers[stem]:
                raise ValueError(f"Bad reference: {to}")
            remote = PDFDictionary(
                {
                    "S": PDFName("GoToR"),
                    "F": PDFString("../../../output/pdf/" + stem + ".pdf"),
                    "D": PDFArray([page - 1, PDFName("Fit")]),
                }
            )
            annotation = PDFDictionary(
                {
                    "Type": PDFName("Annot"),
                    "Subtype": PDFName("Link"),
                    "A": remote,
                    "Rect": PDFArray(rect),
                    "Border": PDFArray([0, 0, 0]),
                }
            )
            self.c._addAnnotation(annotation)
        else:
            if not to.startswith("https://"):
                raise ValueError(to)
            self.c.linkURL(to, rect, relative=0, thickness=0)

    def begin(self, name, reverse=False):
        self.num += 1
        self.pages.append(name)
        self._canvas(reverse)
        self.c.bookmarkPage("p" + str(self.num))
        self.c.addOutlineEntry(name, "p" + str(self.num), level=0)
        self.box(0, 0, W, H, self.bg)

    def cover(self, draw, title, blurb, alt, size=52):
        m = self.meta
        self.begin(m.name, m.art_bg == m.dark)
        self.box(0, 0, W, H, m.art_bg)
        fg = m.art_fg
        self.cap(M, 45, m.field, fg, 10, tr=1.48)
        self.cap(
            R, 45, f"Illustrated guide   /   {m.number:02d}", fg, 9.6, "right", 1.2
        )
        self.rule(62, c=mix(m.art_bg, fg, 0.47))
        art = Art(self.c, m.art_bg, fg, m.art_mark, 78)
        draw(art)
        art.finish(alt)
        for j, (s, face) in enumerate(title):
            self.text(M, 525 + j * size * 1.015, s, size, face, fg, limit=495)
        self.para(M, 633, 470, blurb, 16.2, S, fg, 21.5, 683)
        self.rule(709, c=mix(m.art_bg, fg, 0.44))
        self.cap(M, 734, "Read the opening example", fg, 9.5)
        self.arrow(M + 172, 730, M + 190, 730, fg, 0.9, 5)
        self.link(M - 4, 711, 209, 35, 2)
        self.cap(R, 734, "Sources and further reading", fg, 9.2, "right")
        self.c.linkRect(
            "Sources and further reading",
            "sources",
            (R - 186, H - 746, R + 4, H - 711),
            relative=0,
            thickness=0,
        )
        self.c.showPage()

    def leaf(self, section, title, deck="", dark=False, size=35.6, face=D):
        self.begin(title, dark)
        self.cap(M, 37, self.meta.short, self.gray, 9.6, tr=1.2)
        self.cap(R, 37, section, self.a, 9.6, "right")
        self.rule(51)
        self.text(M, 109, title, size, face, self.ink, limit=R - M + 1)
        if deck:
            self.para(M, 145, 486, deck, 15.45, B, self.ink, 21.5, 191)

    def finish(self, stem=None, page=None, desc=None, next_page=1):
        self.rule(709)
        if stem:
            text = f"{stem}.pdf   /   {desc or 'p. ' + str(page)}"
            w = self.text(M, 733, text, 10.4, S, self.gray, limit=401)
            self.link(M - 3, 713, w + 6, 31, (stem, page))
        else:
            self.text(
                M,
                733,
                "OpenAI Codex    /    Working papers awaiting independent review",
                10.05,
                S,
                self.gray,
            )
        self.right(R, 735, f"{self.num:02d}", 15.6, D, self.ink)
        self.line([(R - 34, 731), (R - 25, 731)], self.a, 0.85)
        self.link(R - 46, 712, 52, 33, next_page)
        self.c.showPage()

    def heading(self, y, s, x=M, width=R - M, size=21.5):
        self.text(x, y, s, size, D, self.a, limit=width)

    def aside(self, x, y, w, title, copy, limit=690, sz=12.0):
        self.cap(x, y, title, self.a, 9.75, tr=0.94)
        return self.para(x, y + 22, w, copy, sz, S, self.ink, sz * 1.35, limit)

    def references(self, entries, y):
        for i, (title, url) in enumerate(entries):
            yy = y + i * 19
            w = self.text(M, yy, title, 11.35, S, self.a, limit=463)
            self.arrow(M + w + 6, yy - 1, M + w + 12, yy - 7, self.a, 0.78, 4)
            self.link(M, yy - 13, w + 18, 18, url)

    def routes(self, rows, y=220, pitch=49):
        """A final reading directory. Left goes to guide, right to manuscript."""
        self.c.bookmarkPage("sources")
        self.cap(M, y, "Guide", self.gray, 9.35)
        self.cap(M + 63, y, "Question", self.gray, 9.35)
        self.cap(R, y, "Manuscript", self.gray, 9.35, "right")
        for i, (p, title, stem, dest, pp) in enumerate(rows):
            yy = y + pitch * i + 12
            self.rule(yy)
            baseline = yy + pitch * 0.59 + 0.9
            self.text(M, baseline + 1.1, f"{p:02}", 18, D, self.a)
            self.text(M + 63, baseline, title, 13.05, B, self.ink, limit=288)
            self.right(
                R, baseline, f"{stem}.pdf   /   {pp}", 11.65, F, self.a, limit=132
            )
            self.link(M - 3, yy + 1, 357, pitch - 2, p)
            self.link(R - 133, yy + 1, 137, pitch - 2, (stem, dest))
        yy = y + pitch * len(rows) + 12
        self.rule(yy)
        return yy

    def end(self, expected):
        if self.num != expected:
            raise ValueError((self.num, expected))
        self.c.save()
        print(f"{self.meta.name} / {self.num} pages")
        self.lint()

    def lint(self):
        # Overlapping text rectangles are reported for the visual inspection.
        for i, (n, x, y, r, s, a) in enumerate(self.text_boxes):
            for j in range(i - 1, -1, -1):
                p, u, v, k, f, b = self.text_boxes[j]
                if n != p:
                    break
                if (
                    min(r, k) - max(x, u) > 1.5
                    and min(y + 0.1 * s, v + 0.1 * f) - max(y - 0.7 * s, v - 0.7 * f)
                    > 1
                ):
                    print(f"Check {n} at {x:.0f},{y:.0f}: {a!r} / {b!r}")
