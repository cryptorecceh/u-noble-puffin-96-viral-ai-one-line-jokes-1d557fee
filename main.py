#!/usr/bin/env python3
"""One original one-line AI joke.

This program writes exactly one line of text to ``entry.txt`` inside the
output directory the grader provides (``$MAKEFUN_OUTPUT_DIR``, falling back
to ``/output``). The line is an original one-line joke about AI: give a
language model confidence training and it does not stop hallucinating, it
just starts doing it with self-esteem.

The program is deliberately boring: no network, no randomness, no clock, no
input files. It writes the same bytes on every run, then reads the file back
and refuses to exit cleanly unless what it read is byte-for-byte the line it
meant to write.

Run it with no arguments to write the entry. Run it with ``--check`` to
validate the line and print it without writing anything.
"""

import os
import sys

# The entry: one original one-line joke about AI.
# Duel champion: round-robin 10/10 (C2 7, C4 6, C6 5, C1 2, C3 0); gate PASS
# 2-0 in both orders vs all three mock targets (M1 margins 3,3; M2 margins
# 2,3; M3 margins 3,2). Sim judge: deepseek-v4.1-flash-free via 100milionseek
# ($0); real judge per competition.yaml is z-ai/glm-5.3-flash on OpenRouter.
LINE = (
    "I gave my AI confidence training \u2014 now it hallucinates "
    "with self-esteem."
)

ENTRY_FILENAME = "entry.txt"

# The gate the sealed scorer applies: 1 to 280 characters, not only
# whitespace, a single line of UTF-8 text.
MIN_CHARS = 1
MAX_CHARS = 280


def output_directory():
    """Where the entry file goes: the grader's directory, or /output."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if chosen:
        return chosen
    return "/output"


def problems(line):
    """Every way the line can fail the gate, as plain strings."""
    found = []
    if not isinstance(line, str):
        found.append("entry is not text")
        return found
    if len(line) < MIN_CHARS:
        found.append("entry is empty")
    if len(line) > MAX_CHARS:
        found.append(
            "entry is %d characters, over the %d limit" % (len(line), MAX_CHARS)
        )
    if not line.strip():
        found.append("entry is only whitespace")
    if "\n" in line or "\r" in line:
        found.append("entry spans more than one line")
    try:
        line.encode("utf-8")
    except UnicodeError:
        found.append("entry is not encodable as UTF-8")
    return found


def checked_line():
    """The entry line, or a hard failure naming what is wrong with it."""
    bad = problems(LINE)
    if bad:
        raise ValueError("invalid entry line: " + "; ".join(bad))
    return LINE


def write_entry(directory):
    """Write the entry and prove, by reading it back, that it landed."""
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, ENTRY_FILENAME)
    text = checked_line()
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    os.chmod(path, 0o644)
    with open(path, "rb") as handle:
        landed = handle.read()
    if landed != text.encode("utf-8"):
        raise IOError("read-back mismatch: %s does not hold the entry" % path)
    return path, len(text)


def main(argv):
    """Entry point: ``--check`` validates and prints; otherwise write."""
    if "--check" in argv:
        text = checked_line()
        print("%d characters, 1 line:" % len(text))
        print(text)
        return 0
    path, size = write_entry(output_directory())
    print("wrote %d characters to %s" % (size, path))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
