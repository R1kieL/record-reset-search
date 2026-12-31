# Rebuilding the reading materials

[Illustrated guide](output/pdf/guide.pdf) · [Offline experiment](experiment.html) · [Worked check](reproduce.md) · [Paper build and research notes](../RESEARCH.md)

## Read or run

Download the project, extract it and open `reading/experiment.html` directly in a current browser with JavaScript enabled. Its code, data and type are local. The experiment requires no server, tracking, account or package installation. A repository preview may show the HTML source instead of running it.

The PDF has bookmarks. The cover leads to the example or the last page. The bottom right folio returns to the cover. In the final directory, the left column jumps within the guide and the right column links to the original papers. Keep the directory structure intact. Some viewers block relative links to other PDF files. In that case use the printed filename and page in [output/pdf](../output/pdf/).

## Rebuild

Run from this repository’s root with Python 3.12.

```sh
python -I -S -B reading/demo.py
python -I -S -B reading/check.py
```

The first command runs the worked check. The second verifies the files listed in [the manifest](../SHA256SUMS). Both use only the standard library. The numerical or algebraic checks cover the examples described in [reproduce.md](reproduce.md). The mathematical arguments still require independent review.

To regenerate the illustrations, the PDF and the offline experiment, use an environment with the pinned ReportLab dependencies in [requirements.txt](../requirements.txt). The guide does not need a TeX installation. The following commands install the project dependencies and rebuild only the reading materials.

```sh
python -m pip install -r requirements.txt
python -B reading/guide.py
python -I -S -B reading/check.py
```

The rebuild replaces `reading/output/pdf/guide.pdf`, `reading/frontispiece.svg` and `reading/experiment.html`. File hashes describe the supplied bytes. Changing library versions, platforms, input files or line endings can alter them.

- [guide.py](guide.py) contains the page text, calculations and illustrations.
- [plate.py](plate.py) draws the cover and repository illustration with the same vector instructions.
- [edition.py](edition.py) handles type, layout, navigation and glyph checks.
- [experiment.js](experiment.js) implements the experiment. [experiment.py](experiment.py) packages it for local use.

## Type

The unmodified static fonts in [type](type/) are [Source Serif 4](https://github.com/adobe-fonts/source-serif) and [Source Sans 3](https://github.com/adobe-fonts/source-sans) from Adobe. Their respective [serif](type/source-serif-LICENSE.md) and [sans](type/source-sans-LICENSE.md) notices give the SIL Open Font License 1.1 terms for the fonts. The same notices accompany the embedded browser type. No project license is implied by the font licenses.
