import re, sys
text = open(sys.argv[1]).read()
blocks = re.split(r"\n={70}\n", text)
for b in blocks:
    m = re.match(r"(FAIL|ERROR): (\S+) \(([^)]+)\)", b)
    if not m:
        continue
    frames = re.findall(r'File "[^"]*/(test_\w+\.py)", line (\d+), in (\w+)', b)
    err = [ln for ln in b.splitlines() if ln.startswith(("AssertionError", "ValueError", "KeyError", "TypeError"))]
    print(m.group(1), m.group(2)[:60], "|", " -> ".join(f"{f}:{n}({fn})" for f, n, fn in frames), "|", (err[0][:110] if err else "?"))
