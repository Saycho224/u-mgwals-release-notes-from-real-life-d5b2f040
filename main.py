#!/usr/bin/env python3
"""Release Notes From Real Life - entry program (program/v1).

Writes the single changelog line to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output/entry.txt), then verifies the written copy byte for byte
(size and SHA-256) against the expected text. Fails loudly on any mismatch.

Python 3 standard library only; no network, no secrets, no input files.
"""

import hashlib
import os
import sys

ENTRY = "v2.0.3: Fixed a bug where checking 'one last notification' cost 47 minutes and returned zero messages that mattered."


def main() -> int:
    text = ENTRY

    # Validate: UTF-8, 1-160 characters, single line, not only whitespace.
    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        print(f"ERROR: entry is not valid UTF-8: {exc}", file=sys.stderr)
        return 1
    if not 1 <= len(text) <= 160:
        print(f"ERROR: entry is {len(text)} chars, must be 1-160", file=sys.stderr)
        return 1
    if text.strip() == "":
        print("ERROR: entry is only whitespace", file=sys.stderr)
        return 1
    if text != text.strip():
        print("ERROR: entry has leading or trailing whitespace", file=sys.stderr)
        return 1
    if "\n" in text or "\r" in text:
        print("ERROR: entry must be a single line", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, "entry.txt")
    os.makedirs(out_dir, exist_ok=True)
    with open(out_path, "wb") as f:
        f.write(data)

    # Verify the written copy by size and SHA-256.
    with open(out_path, "rb") as f:
        written = f.read()
    if len(written) != len(data):
        print(
            f"ERROR: size mismatch: wrote {len(written)} bytes, "
            f"expected {len(data)}",
            file=sys.stderr,
        )
        return 1
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        print("ERROR: SHA-256 mismatch on written entry.txt", file=sys.stderr)
        return 1

    # Cross-check against the shipped entry.txt: the program and the
    # repository must agree on the entry text; fail loudly on drift.
    here = os.path.dirname(os.path.abspath(__file__))
    shipped = os.path.join(here, "entry.txt")
    if os.path.exists(shipped):
        with open(shipped, "rb") as f:
            shipped_data = f.read()
        if shipped_data != data:
            print("ERROR: shipped entry.txt differs from the embedded entry", file=sys.stderr)
            return 1

    print(f"Wrote {out_path} ({len(data)} bytes, {len(text)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
