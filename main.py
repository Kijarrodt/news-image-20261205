#!/usr/bin/env python3
"""Entrypoint for the news-image-20261205 entry (Python 3.13, stdlib only).

The front page image is drawn by render_front.py and stored in this
repository as entry.png. This program's only job is to place that exact
file at $MAKEFUN_OUTPUT_DIR/entry.png, so both grader runs produce
identical bytes.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().with_name("entry.png")
TARGET_NAME = "entry.png"


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 2
    if not SOURCE.is_file():
        print(f"missing {SOURCE}", file=sys.stderr)
        return 2
    dest = Path(out_dir) / TARGET_NAME
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, dest)
    # The grader collects outputs as another user: leave it world-readable.
    os.chmod(dest, 0o644)
    with dest.open("rb") as fh:
        magic = fh.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        print(f"{dest} is not a PNG", file=sys.stderr)
        return 2
    print(f"copied {SOURCE.name} -> {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
