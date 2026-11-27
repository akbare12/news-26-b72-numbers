#!/usr/bin/env python3
"""news-26 b72 — layout V70 entry runner (STDLIB ONLY).

Copies the pre-rendered entry.png (built by gen.py at build time and
committed in this repo) into the grader output directory. Layout V70:
masthead, DATE CHECK, tall map + 2x5 cards left, 3 hero bands + ALSO
2 columns right, timeline strip, footer.

The grader runs with a read-only repo and stdlib-only Python, so this
file must not import anything outside the standard library and must
not run gen.py or write anywhere except MAKEFUN_OUTPUT_DIR.
"""
import hashlib
import os
import shutil
import sys


def source_path():
    """Absolute path of the committed entry.png next to this file."""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "entry.png")


def output_dir():
    """Grader output dir, defaulting to ./out for local runs."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "out")


def output_path():
    """Full destination path for the entry image."""
    return os.path.join(output_dir(), "entry.png")


def sha256_of(path):
    """Hex SHA-256 digest of a file, read in blocks."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def file_size(path):
    """Size of a file in bytes."""
    return os.path.getsize(path)


def check_source(path):
    """Refuse to run unless the committed image exists and is a PNG."""
    if not os.path.isfile(path):
        raise SystemExit(f"entry.png missing next to main.py: {path}")
    with open(path, "rb") as handle:
        magic = handle.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG file")
    size = file_size(path)
    if size < 10000:
        raise SystemExit(f"entry.png suspiciously small: {size} bytes")
    return size


def copy_entry(src, dst):
    """Copy the image into the output dir, creating it if needed."""
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    return file_size(dst)


def verify_copy(src, dst):
    """The copy must be byte-identical to the committed source."""
    if file_size(src) != file_size(dst):
        raise SystemExit("copied entry.png size does not match source")
    if sha256_of(src) != sha256_of(dst):
        raise SystemExit("copied entry.png does not match source")
    return True


def run():
    """Copy entry.png to MAKEFUN_OUTPUT_DIR/entry.png and report."""
    src = source_path()
    size = check_source(src)
    dst = output_path()
    copied = copy_entry(src, dst)
    verify_copy(src, dst)
    print(f"copied entry.png ({size} bytes) -> {dst} ({copied} bytes)")
    print(f"sha256: {sha256_of(dst)}")
    return 0


def main(argv):
    """Entry point: no arguments expected."""
    if len(argv) > 1:
        print("usage: main.py (no arguments)", file=sys.stderr)
        return 2
    return run()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
