"""Build the versioned download set from the verified project manifest.

Run with Python 3.12 and its standard library in the extracted repository.
The HTML download embeds its fonts and code. Only its document links change.
"""

import hashlib
import io
import posixpath
import re
from html import escape
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

NAME = "record-reset-search"
VERSION = "v0.1"
TAG = f"https://github.com/R1kieL/{NAME}/blob/{VERSION}"
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output" / VERSION


def sha(data):
    return hashlib.sha256(data).hexdigest()


def manifest(files):
    return "".join(f"{sha(v)}  {k}\n" for k, v in sorted(files.items())).encode("utf8")


def read():
    raw = (ROOT / "SHA256SUMS").read_bytes()
    files = {}
    for row in raw.decode("utf8").splitlines():
        code, name = row.split("  ", 1)
        path = PurePosixPath(name)
        if (
            not path.parts
            or path.is_absolute()
            or ".." in path.parts
            or path.as_posix() != name
            or re.search(r"[:\\]", name)
            or name in files
            or name == "SHA256SUMS"
        ):
            raise ValueError(f"Invalid manifest entry {name!r}")
        source = (ROOT / name).resolve()
        if not source.is_relative_to(ROOT) or not source.is_file():
            raise FileNotFoundError(name)
        data = source.read_bytes()
        if sha(data) != code:
            raise ValueError(f"Checksum mismatch in {name}")
        files[name] = data
    if manifest(files) != raw:
        raise ValueError("Noncanonical manifest")
    files["SHA256SUMS"] = raw
    return files


def archive(files, folder):
    buf = io.BytesIO()
    with ZipFile(buf, "w") as z:
        for name, data in sorted(files.items()):
            info = ZipInfo(folder + name, (2027, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = ZIP_DEFLATED
            z.writestr(info, data)
    blob = buf.getvalue()
    with ZipFile(io.BytesIO(blob)) as z:
        for name, data in files.items():
            if z.read(folder + name) != data:
                raise ValueError(f"Archive mismatch in {name}")
    return blob


def standalone(files):
    def link(match):
        target = match[1]
        if target.startswith(("#", "https://")):
            return match[0]
        href, mark, anchor = target.partition("#")
        resolved = posixpath.normpath(posixpath.join("reading", href))
        if resolved not in files:
            raise ValueError(f"Broken document link {target}")
        return f'href="{TAG}/{resolved}{mark}{anchor}"'

    html = files["reading/experiment.html"].decode("utf8")
    notice = escape(files["LICENSE"].decode("utf8"))
    rights = (
        '<details class="replay"><summary>Code and illustration licenses</summary>'
        "<p>Original text and illustrations · CC BY 4.0 · R1kieL. "
        "Code · MIT. The embedded fonts retain their SIL OFL notices.</p>"
        f'<a href="{TAG}/LICENSE">License file</a>'
        f'<pre style="white-space:pre-wrap;font-size:13px;overflow-wrap:anywhere">{notice}</pre></details>'
    )
    html = html.replace("</footer>", "</footer>\n" + rights)
    return re.sub(r'\bhref="([^"]+)"', link, html).encode("utf8")


def main():
    files = read()
    assets = {
        f"{NAME}-{VERSION}.zip": archive(files, f"{NAME}-{VERSION}/"),
        "experiment.html": standalone(files),
        "guide.pdf": files["reading/output/pdf/guide.pdf"],
    }
    for name, data in files.items():
        if name.startswith("output/pdf/") and name.endswith(".pdf"):
            assets[PurePosixPath(name).name] = data
    subset = {
        name.removeprefix("certificate-review/"): data
        for name, data in files.items()
        if name.startswith("certificate-review/")
    }
    if subset:
        subset.pop("SHA256SUMS")
        subset["LICENSE"] = files["LICENSE"]
        subset["SHA256SUMS"] = manifest(subset)
        assets["certificate-review.zip"] = archive(subset, "")
    assets["SHA256SUMS"] = manifest(assets)
    OUT.mkdir(parents=True, exist_ok=True)
    for name, data in sorted(assets.items()):
        item = OUT / name
        if not item.exists() or item.read_bytes() != data:
            item.write_bytes(data)
        print(sha(data), name)


if __name__ == "__main__":
    main()
