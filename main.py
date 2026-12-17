#!/usr/bin/env python3
"""Write one worst-advice confession line to /output/entry.txt.

Running this script writes the single entry line (plus a trailing
newline) as UTF-8 to /output/entry.txt with mode 0644, and prints the
line. Set ENTRY_OUTPUT_DIR to redirect the output directory for local
testing; if /output is not writable it falls back to ./output.
"""

import os
import sys

LINE = (
    "Mum said 'never go to bed angry' - I stayed up till 4am winning "
    "the argument, lost the girlfriend, and won custody of a houseplant."
)

MAX_CHARS = 140
DEFAULT_OUTPUT_DIR = "/output"
FALLBACK_OUTPUT_DIR = os.path.join(".", "output")
OUTPUT_FILENAME = "entry.txt"
OUTPUT_MODE = 0o644


def write_entry(output_dir, line):
    """Write *line* + newline into output_dir/entry.txt at mode 0644."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, OUTPUT_FILENAME)
    data = (line + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, OUTPUT_MODE)
    try:
        os.fchmod(fd, OUTPUT_MODE)
        view = memoryview(data)
        while view:
            written = os.write(fd, view)
            view = view[written:]
    finally:
        os.close(fd)
    os.chmod(path, OUTPUT_MODE)
    return path


def main():
    output_dir = os.environ.get("ENTRY_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    try:
        write_entry(output_dir, LINE)
    except PermissionError:
        write_entry(FALLBACK_OUTPUT_DIR, LINE)
    print(LINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
