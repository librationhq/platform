import subprocess, re, sys
W = sys.argv[1]
BASE, PH = "6192c2f387c141a850ca3008d9726615b879fdcc", "e94eab45ff480e524376188650a68f1fc332e17a"
def g(*a): return subprocess.run(["git", "-C", W, *a], capture_output=True, check=True).stdout.decode("utf-8", "replace")
C = g("rev-list", "--reverse", BASE + ".." + PH).split()
pos = {i + 1 if i < 51 else 53: c for i, c in enumerate(C)}
def files(n): return set(g("diff", "--name-only", "--no-renames", pos[n] + "^", pos[n]).split())
def numstat(a, b, *paths):
    rows = [l.split("\t") for l in g("diff", "--numstat", "--no-renames", a, b, "--", *paths).splitlines() if l]
    return rows
# entry 9
print("E9 #23 numstat:", numstat(pos[23] + "^", pos[23]))
d = g("diff", "-U0", pos[23] + "^", pos[23])
print("E9 removed:", [l for l in d.splitlines() if l.startswith("-") and not l.startswith("---")])
print("E9 added:", [l[:120] for l in d.splitlines() if l.startswith("+") and not l.startswith("+++")])
print("E9 SHORT_SENTENCE_PCT at PH:", re.findall(r"^SHORT_SENTENCE_PCT.*$", g("show", PH + ":packages/spine/tests/test_readability_floor.py"), re.M))
# entry 10
print("E10 #29 numstat:", numstat(pos[29] + "^", pos[29]))
cnt = lambda rev, p: len(re.findall(r"^\s*def test_", g("show", "%s:%s" % (rev, p)), re.M))
print("E10 def test_ main/PH:", cnt(BASE, "packages/spine/tests/test_console_panel_sentences.py"), cnt(PH, "packages/spine/tests/test_console_panel_sentences.py"))
f2429 = set().union(*[files(n) for n in range(24, 30)])
later = {n: sorted(files(n) & f2429) for n in list(range(30, 52)) + [53] if files(n) & f2429}
print("E10 later carried commits touching #24-#29's files:", later)
# entry 11
f3037 = set().union(*[files(n) for n in range(30, 38)])
pre = [p for p in f3037 if g("ls-tree", BASE, "--", p).strip()]
print("E11 files of #30-37 existing on main:", pre, " map touched at:", [n for n in range(30, 38) if "ARCHITECTURE_MAP.md" in files(n)])
print("E11 def test_ in test_beat_watch at PH:", cnt(PH, "packages/spine/tests/test_beat_watch.py"))
# entry 12
rows = numstat(pos[44], pos[49])
a = sum(int(r[0]) for r in rows); dd = sum(int(r[1]) for r in rows)
nm = [r for r in rows if r[2] != "ARCHITECTURE_MAP.md"]
print("E12 #45-49 paths", len(rows), "+%d -%d" % (a, dd), " without map:", len(nm), "+%d -%d" % (sum(int(r[0]) for r in nm), sum(int(r[1]) for r in nm)))
for r in rows: print("    ", r)
print("E12 def test_ in test_stranger at PH:", cnt(PH, "packages/spine/tests/test_stranger.py"))
# entry 13 numstat
print("E13 #53 numstat:", numstat(pos[53] + "^", pos[53]))
print("#50-51 numstat on the two noted modules:", numstat(pos[49], pos[51], "packages/spine/tests/test_lifecycle.py", "packages/spine/tests/test_terminal_organ.py"))
