#!/usr/bin/env python3
"""t3_trail.py — the verifier of `exchange/T3_TRAIL.md`, the T3 trail.

The trail is the interim log 3_Engineering.md:2248 defines (every on-cliff
action, with date, actor, cliff class and action; for a founder ratification,
the cited loop-record hash or the explicit null), kept in this repository
because the vault copy has had no agent writer since
exchange/RULINGS_2026-09-24.md:293-296 (ruling 68) and :785 (ruling 82).
Standard library only; 3.12.

  python3 evals/t3_trail.py [FILE]   # default: exchange/T3_TRAIL.md

  exit 0  prints one line: the row count and the last row's SHA-256. The
          design the founder adopted takes that line as the anchor he
          records at each weekly sitting, once he seats §18's text for it
  exit 1  prints the first defect found

`verify(data)` is the whole check. This program's own `main()` calls it, and
so does the landing checker's check 6 (`evals/check_landing.py`), which loads
this file by path from the checkout under test. It refuses, by raising `TrailError`:
  * bytes that are not UTF-8, a carriage return, or no final line feed;
  * a header without exactly one `SEPARATOR` line;
  * a malformed row (wrong field count, an empty field, a `|` inside a field,
    a field with outer spaces, a date that is not a real YYYY-MM-DD);
  * a sequence number that is not the row's position (a gap, a drop, a
    reorder, an insertion);
  * a capture date earlier than the act's date, or than the previous row's;
  * a founder row whose record field is not `null` or a 64-hex hash;
  * a predecessor hash that is not the SHA-256 of the previous row's bytes.

WHAT THE CHAIN CANNOT SEE, said here so no reader infers it: a rewrite of the
LAST row breaks no link, and neither does a rewrite of the header, which is
not chained. The landing checker's check 6 holds both: the trail's bytes
at the base must be a byte-exact prefix of its bytes at the head. And no
program here can tell whether a row is TRUE of its act; the doors judge that.
"""
from __future__ import annotations

import datetime
import hashlib
import re
import sys

PATH = "exchange/T3_TRAIL.md"

#: The field names, in row order. A row is `| ` + the nine fields joined by
#: ` | ` + ` |`, which is also a Markdown table row.
FIELDS = ("seq", "act date", "captured", "actor", "cliff", "act",
          "citation", "record", "prev")

#: The line that ends the header. Every line after it is a row; there is no
#: closing line, so a new row is always an append at the end of the file.
SEPARATOR = "| " + " | ".join("---" for _ in FIELDS) + " |"

#: The stated predecessor hash of row 1.
GENESIS_PREV = "0" * 64

_HEX64 = re.compile(r"[0-9a-f]{64}")
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


class TrailError(ValueError):
    """The trail's bytes are not a valid trail; the message names the defect."""


def row_hash(line: str) -> str:
    """SHA-256 of a row's canonical bytes: the line's UTF-8, without its LF."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def row(fields: list[str] | tuple[str, ...]) -> str:
    """The one way a row is written: the nine fields, in canonical form."""
    return "| " + " | ".join(fields) + " |"


def _date(value: str, n: int, name: str) -> datetime.date:
    if not _DATE.fullmatch(value):
        raise TrailError("row %d: %s %r is not YYYY-MM-DD" % (n, name, value[:40]))
    try:
        return datetime.date.fromisoformat(value)
    except ValueError:
        raise TrailError("row %d: %s %r is not a real date" % (n, name, value)) from None


def verify(data: bytes) -> int:
    """Parse the whole file and recompute the chain. Returns the row count."""
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise TrailError("not UTF-8 (byte %d)" % exc.start) from None
    if "\r" in text:
        raise TrailError("carries a carriage return; rows end with LF only")
    if not text.endswith("\n"):
        raise TrailError("does not end with a line feed")
    lines = text[:-1].split("\n")
    if lines.count(SEPARATOR) != 1:
        raise TrailError("the header separator line appears %d times, not once"
                         % lines.count(SEPARATOR))
    rows = lines[lines.index(SEPARATOR) + 1:]
    prev, last = GENESIS_PREV, None
    for n, line in enumerate(rows, 1):
        if not (line.startswith("| ") and line.endswith(" |")):
            raise TrailError("row %d is not a `| … |` row" % n)
        fields = line[2:-2].split(" | ")
        if len(fields) != len(FIELDS):
            raise TrailError("row %d has %d fields, not %d"
                             % (n, len(fields), len(FIELDS)))
        for name, value in zip(FIELDS, fields):
            if not value or value != value.strip() or "|" in value:
                raise TrailError("row %d: field %r is empty, padded or holds `|`"
                                 % (n, name))
        if fields[0] != str(n):
            raise TrailError("row %d carries sequence %r (a gap, drop, reorder "
                             "or insertion)" % (n, fields[0][:12]))
        act = _date(fields[1], n, "act date")
        captured = _date(fields[2], n, "captured")
        if captured < act:
            raise TrailError("row %d: captured %s is earlier than its act %s"
                             % (n, captured, act))
        if last is not None and captured < last:
            raise TrailError("row %d: captured %s is earlier than row %d's %s"
                             % (n, captured, n - 1, last))
        if fields[3].lower().startswith("the founder") and not (
                fields[7] == "null" or _HEX64.fullmatch(fields[7])):
            raise TrailError("row %d: a founder row's record must be a loop-record "
                             "hash or the explicit null" % n)
        if fields[8] != prev:
            raise TrailError("row %d: prev does not match the hash of row %d "
                             "(an edit, drop, reorder or insertion above it)"
                             % (n, n - 1))
        prev, last = row_hash(line), captured
    return len(rows)


def anchor(data: bytes) -> tuple[int, str]:
    """(row count, last row's hash) of a trail that verifies."""
    n = verify(data)
    lines = data.decode("utf-8")[:-1].split("\n")
    return n, (row_hash(lines[-1]) if n else GENESIS_PREV)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = args[0] if args else PATH
    try:
        with open(path, "rb") as fh:
            n, last = anchor(fh.read())
    except (OSError, TrailError) as exc:
        print("t3_trail: REFUSED — %s: %s" % (path, exc))
        return 1
    print("t3_trail: %s verifies: %d row(s), last row sha256 %s" % (path, n, last))
    return 0


if __name__ == "__main__":
    sys.exit(main())
