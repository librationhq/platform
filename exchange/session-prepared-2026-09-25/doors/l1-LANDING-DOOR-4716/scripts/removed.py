import subprocess, sys
W = sys.argv[1]
for spec in sys.argv[2:]:
    c, p = spec.split(":", 1)
    d = subprocess.run(["git", "-C", W, "diff", "-U0", "--no-color", c + "^", c, "--", p], capture_output=True, text=True, check=True).stdout.splitlines()
    rem = [l[1:] for l in d if l.startswith("-") and not l.startswith("---")]
    add = [l[1:] for l in d if l.startswith("+") and not l.startswith("+++")]
    norm = lambda s: " ".join(s.split())
    addn = {norm(a) for a in add}
    gone = [r for r in rem if norm(r) and norm(r) not in addn]
    asserts_rem = sum(1 for r in rem if "assert" in r); asserts_add = sum(1 for a in add if "assert" in a)
    print("=== %s %s  removed %d, added %d, removed-not-readded %d; assert-lines removed %d added %d" % (c[:8], p, len(rem), len(add), len(gone), asserts_rem, asserts_add))
    for r in gone: print("   - " + r[:170])
