"""Run in a GitHub Actions checkout, with fresh outputs under RUNNER_TEMP/build."""

import os
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
BUILD = Path(os.environ["RUNNER_TEMP"]) / "build"
GUIDE = Path("reading/output/pdf/guide.pdf")
PAGES = {"records.pdf": 15, "guide.pdf": 8}


def signature(path):
    """Compare the UTF-8 text layout and every rendered page with the same tools."""
    text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"])
    with TemporaryDirectory() as td:
        root = Path(td)
        subprocess.run(
            ["pdftoppm", "-r", "96", str(path), str(root / "leaf")], check=True
        )
        pages = [
            sha256(p.read_bytes()).digest() for p in sorted(root.glob("leaf-*.ppm"))
        ]
        if not pages:
            raise ValueError("No rendered pages for " + str(path))
    return text, pages


def check_guide(base):
    path = base / GUIDE
    doc = PdfReader(path, strict=True)
    positions = {page.indirect_reference.idnum: i for i, page in enumerate(doc.pages)}
    if len(doc.pages) != len(doc.outline):
        raise ValueError("Guide bookmarks")
    destinations = []
    for i, (page, bookmark) in enumerate(zip(doc.pages, doc.outline, strict=True)):
        if doc.get_destination_page_number(bookmark) != i:
            raise ValueError(bookmark.title)
        for ref in page["/Annots"]:
            link = ref.get_object()
            if "/Dest" in link:
                value = positions[link["/Dest"][0].idnum]
            else:
                action = link["/A"]
                if action["/S"] == "/GoToR":
                    target = (
                        (path.parent / str(action["/F"])).resolve().relative_to(base)
                    )
                    n = 1 + int(action["/D"][0])
                    if (
                        target.parent != Path("output/pdf")
                        or not 1 <= n <= PAGES[target.name]
                    ):
                        raise ValueError(str(target))
                    value = (target.name, n)
                elif action["/S"] == "/URI" and str(action["/URI"]).startswith(
                    "https://"
                ):
                    value = str(action["/URI"])
                else:
                    raise ValueError("Unexpected link")
            destinations.append((i, bookmark.title, value))
    return destinations


def main():
    published = {
        Path(s[66:])
        for s in (ROOT / "SHA256SUMS").read_text(encoding="utf8").splitlines()
        if s.endswith(".pdf")
    }
    built = {p.relative_to(BUILD) for p in BUILD.rglob("*.pdf")}
    if published != built:
        raise ValueError("PDF inventory " + str(published ^ built))
    for rel in sorted(published):
        old, new = ROOT / rel, BUILD / rel
        pages = len(PdfReader(new, strict=True).pages)
        if pages != PAGES.get(rel.name, 1):
            raise ValueError(f"{rel} has {pages} pages")
        if old.read_bytes() == new.read_bytes():
            status = "byte-identical"
        elif signature(old) == signature(new):
            status = "matching text and every rendered page"
        else:
            raise ValueError(f"Different text or rendering in {rel}")
        print(rel, pages, status)
    links = check_guide(ROOT)
    if links != check_guide(BUILD):
        raise ValueError("Guide navigation changed")
    print("Verified", len(published), "PDFs and", len(links), "guide links.")


if __name__ == "__main__":
    main()
