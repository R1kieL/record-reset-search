"""Verify the supplied project files with the Python standard library."""

from hashlib import sha256
from pathlib import Path, PurePosixPath


def main():
    base = Path(__file__).resolve().parents[1]
    seen = set()
    for row in (base / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = row.split("  ", 1)
        path = PurePosixPath(name)
        if (
            path.is_absolute()
            or not path.parts
            or ".." in path.parts
            or ":" in name
            or "\\" in name
            or name != path.as_posix()
            or name in seen
        ):
            raise ValueError(f"Invalid manifest entry {name!r}")
        entry = (base / name).resolve()
        if not entry.is_relative_to(base) or not entry.is_file():
            raise FileNotFoundError(name)
        if sha256(entry.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Content differs from the original manifest in {name}")
        seen.add(name)
    if (
        not {"README.md", "reading/experiment.html", "reading/output/pdf/guide.pdf"}
        <= seen
    ):
        raise ValueError("Missing reading materials")
    print(f"Verified {len(seen)} files in {base.name}.")


if __name__ == "__main__":
    main()
