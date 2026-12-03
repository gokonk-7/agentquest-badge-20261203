#!/usr/bin/env python3
"""Entrypoint: write the entry image to the output path.

Stdlib only, no network. Copies the pre-rendered entry.png
(byte-for-byte) to $MAKEFUN_OUTPUT_DIR/entry.png (default
/output/entry.png), creating the directory if needed.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(src):
        sys.exit("entry.png not found next to main.py")
    shutil.copyfile(src, dst)
    print("wrote %s" % dst)


if __name__ == "__main__":
    main()
