#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261127.

Decodes the pre-built poster (assets/entry.png.b64, a single-line
base64 rendering of the poster produced by generate_poster.py) and
writes the PNG to the output path. Standard library only, no network
access, fully deterministic: every run writes identical bytes.

Usage:
    python3 main.py [output-path]

Default output: /output/entry.png when /output exists (the path the
bounty brief names), otherwise out/entry.png next to this file.
An OUTPUT_PATH environment variable overrides the default.
"""

import base64
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "assets", "entry.png.b64")


def output_path():
    if len(sys.argv) > 1:
        return sys.argv[1]
    env = os.environ.get("OUTPUT_PATH")
    if env:
        return env
    if os.path.isdir("/output"):
        return "/output/entry.png"
    return os.path.join(HERE, "out", "entry.png")


def main():
    dest = output_path()
    parent = os.path.dirname(dest)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(SOURCE, "r", encoding="ascii") as fh:
        payload = base64.b64decode(fh.read())
    with open(dest, "wb") as fh:
        fh.write(payload)
    digest = hashlib.sha256(payload).hexdigest()
    print(f"wrote {dest} (sha256 {digest})")


if __name__ == "__main__":
    main()
