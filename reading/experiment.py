"""Build a self-contained local experiment with all type and code inline."""

from base64 import b64encode
from html import escape
from pathlib import Path
from string import Template


def publish(meta, paper, page, check):
    if paper not in meta.papers or not 1 <= page <= meta.papers[paper]:
        raise ValueError("Unknown manuscript or page")
    base = Path(__file__).resolve().parent

    def text(name):
        return (base / name).read_text(encoding="utf8").strip()

    fonts = []
    for style, name in [
        ("font-weight:400", "SourceSans3-Regular"),
        ("font-weight:600", "SourceSans3-Semibold"),
        ("font-weight:400", "SourceSerif4Display-Regular"),
    ]:
        family = "PlateSans" if "Sans" in name else "PlateSerif"
        data = b64encode((base / "type" / (name + ".ttf")).read_bytes()).decode("ascii")
        fonts.append(
            "@font-face{font-family:"
            + family
            + ";"
            + style
            + ";font-display:swap;src:url(data:font/ttf;base64,"
            + data
            + ") format('truetype')}"
        )
    prefs = dict(
        paper=meta.paper,
        manuscript=paper,
        page=page,
        check=escape(check),
        accent=meta.accent,
        second=meta.second,
        ink="#1d2825",
        field=escape(meta.field),
        title=escape(meta.website),
        sub=escape(meta.prompt),
        name=escape(meta.name),
        number=f"{meta.number:02d}",
        js=text("experiment.js"),
        font="\n".join(fonts),
        license=text("type/source-serif-LICENSE.md")
        + "\n\n"
        + text("type/source-sans-LICENSE.md"),
    )
    if "</script" in prefs["js"].lower():
        raise ValueError("Use plain JS without script tags")
    # A small geometric device in each masthead echoes its printed plate.
    shapes = [
        '<circle cx="24" cy="24" r="18" fill="none" stroke="currentColor"/>'
        + "".join(
            f'<circle cx="24" cy="6" r="2.6" fill="var(--paper)" stroke="currentColor" transform="rotate({i * 360 / 11} 24 24)"/>'
            for i in range(11)
        )
        + '<path d="M24 12V24L33 29" fill="none" stroke="currentColor" stroke-width="1.6"/>',
        "".join(
            f'<path d="M1 {32 + i * 2}Q10 -4 16 {16 + 3 * i}T24 {30 + i} T32 {16 + i * 3} Q38 -4 47 {32 + i * 2}" fill="none" stroke="currentColor"/>'
            for i in range(4)
        )
        + '<circle cx="24" cy="9" r="4" fill="var(--second)"/>',
        '<path d="M8 8L40 40 M8 40L40 8" stroke="currentColor"/>'
        + "".join(
            f'<circle cx="{x}" cy="{y}" r="5" fill="var(--paper)" stroke="currentColor" stroke-width="1.35"/>'
            for x in [9, 39]
            for y in [9, 39]
        )
        + '<circle cx="24" cy="24" r="6.5" fill="currentColor"/>',
        "".join(
            f'<path d="M{x} {y - 4}l5 4 -5 4 -5 -4z" fill="{ink}" stroke="currentColor" stroke-width=".92"/>'
            for i in range(4)
            for j in range(4)
            for x, y, ink in [
                (
                    24 + (j - i) * 6,
                    9 + (i + j) * 5,
                    "currentColor" if i == j else "none",
                )
            ]
        ),
        '<path d="M2 39L11 24L16 29L23 16L29 23L37 7L46 16 M2 39V24H11V16H23V7H37" fill="none" stroke="currentColor" stroke-width="1.3"/><circle cx="37" cy="7" r="3" fill="var(--second)"/>',
    ]
    prefs["device"] = shapes[meta.number - 1]
    raw = Template("""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; font-src data:; img-src data:; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'">
<title>$title</title>
<style>
$font
:root{--paper:$paper;--ink:$ink;--accent:$accent;--second:$second;--muted:#515d59;--rule:color-mix(in srgb,var(--ink) 23%,var(--paper));--soft:color-mix(in srgb,var(--accent) 7%,var(--paper));--sans:PlateSans,Arial,sans-serif;--serif:PlateSerif,Georgia,serif;--mono:ui-monospace,SFMono-Regular,Consolas,monospace}
*{box-sizing:border-box}
body{color:var(--ink);background:var(--paper);font:17px/1.42 var(--sans);margin:0;padding:clamp(14px,2.1vw,28px) clamp(18px,4vw,45px) 26px}
svg{display:block;max-width:100%}
button,input,select{font:inherit;color:inherit;accent-color:var(--accent)}
button,select,input[type=range]{cursor:pointer}
button:disabled{cursor:default}
a{color:var(--accent);text-underline-offset:.22em}
a:focus-visible,button:focus-visible,select:focus-visible,input:focus-visible,[tabindex]:focus-visible{outline:2px solid var(--second);outline-offset:4px}
#experiment,.journal-header,.journal-end,.replay{max-width:1060px;margin-inline:auto}
.journal-line{display:flex;justify-content:space-between;align-items:center;gap:16px;min-height:44px;border-bottom:1px solid var(--rule);padding-bottom:11px;font-size:12px;letter-spacing:.14em;font-weight:600;text-transform:uppercase;color:var(--accent)}
.journal-line span{display:flex;align-items:center;gap:15px}
.journal-line svg{width:34px;height:34px;flex-shrink:0}
.journal-header h1{font:400 clamp(34px,5vw,54px)/1.08 var(--serif);margin:22px 0 8px;letter-spacing:-.017em;text-wrap:balance}
.journal-header p{color:var(--muted);font-size:clamp(16px,1.7vw,18px);margin:0 0 24px;max-width:860px}
.journal-end{padding-top:16px;border-top:1px solid var(--rule);margin-top:32px;font-size:14px;color:var(--muted);display:flex;justify-content:space-between;gap:12px 24px;align-items:baseline;flex-wrap:wrap}
.journal-end nav{display:flex;gap:9px 22px;flex-wrap:wrap}
.replay{margin-top:18px;padding-top:15px;border-top:1px solid var(--rule);font-size:16px}
.replay summary{color:var(--accent);font-weight:600;cursor:pointer;min-height:27px}
.replay summary:focus-visible{outline:2px solid var(--second);outline-offset:3px}
.replay p{max-width:775px;margin:12px 0 0}
.replay code{display:inline-block;color:var(--accent);background:var(--soft);font:14px/1.6 var(--mono);padding:.65em 1em;margin:12px 0 0;overflow-wrap:anywhere;max-width:100%;user-select:all}
.replay[open]{padding-bottom:6px}.journal-end{margin-top:18px}

@media(max-width:550px){.journal-line{font-size:10px;letter-spacing:.11em}.journal-line span{gap:8px}.journal-line svg{width:27px}.journal-line b{display:none}.journal-header h1{margin-top:15px}.journal-header p{margin-bottom:19px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;scroll-behavior:auto!important;transition:none!important}}
@media print{body{background:white}.journal-end{margin-top:14px}#experiment svg{break-inside:avoid}}
</style>
</head><body>
<header class="journal-header"><div class="journal-line">
<span><svg viewBox="0 0 48 48" aria-hidden="true">$device</svg>$field</span>
<span><b>Interactive study</b> $number</span></div>
<h1>$title</h1><p>$sub</p></header>
<main id="experiment"><noscript>Enable JavaScript in a local browser to run this experiment.</noscript></main>
<details class="replay" id="reproduce"><summary>Reproduce the example in Python</summary>
<p>$check</p>
<p>From the project root, run this command with Python 3.12. Only the standard library is needed.</p>
<code>python -I -S -B reading/demo.py</code>
<p><a href="reproduce.md">Read the calculation notes</a> · <a href="demo.py">View the Python source</a></p></details>
<footer class="journal-end"><nav><a href="output/pdf/guide.pdf">Illustrated guide</a><a href="../output/pdf/$manuscript.pdf#page=$page">Original argument · $manuscript.pdf, p. $page</a></nav>
<span>OpenAI Codex · Working papers awaiting independent review</span></footer>
<script>
$js
if (location.hash === "#reproduce") {
  const section = document.getElementById("reproduce");
  section.open = true;
  window.addEventListener("load", () => section.scrollIntoView({block: "start"}));
}
</script>
<!--
Embedded typefaces and original license notices
$license
-->
</body></html>
""").substitute(prefs)
    (base / "experiment.html").write_bytes(raw.encode("utf-8"))
    print("Built offline experiment for", meta.name)
