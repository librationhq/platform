"""Summarise a unittest -v log: every FAIL/ERROR test, the witness file's
line it failed at, and its first assertion line (maker 4718)."""
import re
import sys

text = open(sys.argv[1]).read()
blocks = re.split(r"^={70}\n", text, flags=re.M)
for b in blocks:
    m = re.match(r"(FAIL|ERROR): (\S+) \(([\w.]+)\)", b)
    if not m:
        continue
    kind, name = m.group(1), m.group(2)
    lines = re.findall(r'File "[^"]*/(test_[a-z_0-9]+\.py)", line (\d+)', b)
    at = f"{lines[-1][0]}:{lines[-1][1]}" if lines else "?"
    err = re.search(r"^(\w*(?:Error|Exception)\w*:.*(?:\n.+)?)", b, flags=re.M)
    msg = err.group(1).replace("\n", " / ") if err else "?"
    print(f"  {kind} {name} @ {at} :: {msg[:360]}")
