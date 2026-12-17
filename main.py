#!/usr/bin/env python3
"""Write one worst-advice confession line to /output/entry.txt.

Running this script writes the single entry line (plus a trailing
newline) as UTF-8 to /output/entry.txt with mode 0644, and prints the
line. Set ENTRY_OUTPUT_DIR to redirect the output directory for local
testing; if /output is not writable it falls back to ./output.
"""

import os
import sys
import unicodedata

LINE = (
    "Mum said 'never go to bed angry' - I stayed up till 4am winning "
    "the argument, lost the girlfriend, and won custody of a houseplant."
)

MAX_CHARS = 140
DEFAULT_OUTPUT_DIR = "/output"
FALLBACK_OUTPUT_DIR = os.path.join(".", "output")
OUTPUT_FILENAME = "entry.txt"
OUTPUT_MODE = 0o644


def validate(line):
    """Raise ValueError unless *line* is a clean single line <= 140 chars."""
    if not line:
        raise ValueError("line must not be empty")
    if line != line.strip():
        raise ValueError("line must not have leading/trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(
            "line is %d chars, over the %d-char limit" % (len(line), MAX_CHARS)
        )
    if "  " in line:
        raise ValueError("line must not contain double spaces")
    for char in line:
        if unicodedata.category(char) == "Cc":
            raise ValueError("line must not contain control characters")
    return line


def verify_output(path, line):
    """Read the file back and confirm its bytes and permission bits."""
    with open(path, "rb") as handle:
        actual = handle.read()
    expected = (line + "\n").encode("utf-8")
    if actual != expected:
        raise IOError("written entry does not match the intended line")
    mode = os.stat(path).st_mode & 0o777
    if mode != OUTPUT_MODE:
        raise IOError("entry mode is %04o, expected %04o" % (mode, OUTPUT_MODE))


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
    line = validate(LINE)
    output_dir = os.environ.get("ENTRY_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    try:
        path = write_entry(output_dir, line)
    except PermissionError:
        path = write_entry(FALLBACK_OUTPUT_DIR, line)
    verify_output(path, line)
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
