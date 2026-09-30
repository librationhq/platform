# door 4716, item 2: re-derive the doored-bytes manifest. Read-only.
import subprocess, re, sys, json
WT, INV = sys.argv[1], sys.argv[2]
BASE, PH, ORIGBASE = "6192c2f387c141a850ca3008d9726615b879fdcc", "eabc90be426c173b999ec0ddf53789e325eaca8d", "ac26388c7d8173a6d0942dbbfb351a58ace913b3"
def run(*a, ok=(0,)):
    r = subprocess.run(["git", "-C", WT, *a], capture_output=True)
    if r.returncode not in ok: raise SystemExit("git %s rc=%d %s" % (a, r.returncode, r.stderr[:300]))
    return r
def out(*a): return run(*a).stdout.decode()
def blob(rev, p):
    r = run("rev-parse", "%s:%s" % (rev, p), ok=(0, 128))
    return r.stdout.decode().strip() if r.returncode == 0 else None
def hunks(c, p):
    d = run("diff", "--no-color", "--no-renames", c + "^", c, "--", p).stdout
    return [l for l in d.split(b"\n") if (l.startswith(b"+") or l.startswith(b"-")) and not l.startswith(b"+++") and not l.startswith(b"---")]
inv = json.load(open(INV))["units"][:20]
SIGNED = {"worker_cleanup": ["989a8d42"], "fixture_init": ["37b4be3a"], "migration_host_docs": ["c94da155"], "sms_help": ["4aca8539", "8ea5a6f8"], "process_export": ["dbbe5a29"], "outage_surface": ["6fffab7b"], "walked_reach": ["25dc69f7", "3314aa48"], "tripwire_anchor": ["82dce495"], "readability_allowance": ["5a89646f"], "late_disposition_preflight": ["ae19132e"], "pending_preflight_word_docket": ["43456879"], "fictional_stopped_beat_observer": ["1296b7a7"], "observed_console_session_reads": ["b2abf8b4"], "direct_preflight_tenant_guard": ["67b51cf5"], "accessibility_matrix": ["7eb61363"], "server_document_language": ["f72717b4"], "writer_order_prerequisite": ["4189f050"], "bounded_stranger_stage1_reviewed_binding": ["cc50e961", "543f302c"], "stored_terminal_holds_and_truthful_refusal": ["95f65585"], "stored_hold_integration_compatibility": ["0ae84714"]}
picks = [(u["unit"], p) for u in inv for p in u["picks"]]
carried = out("rev-list", "--reverse", BASE + ".." + PH).split()
assert len(picks) == 52 == len(carried), (len(picks), len(carried))
# check pick <-> carried pairing by the first -x line (or identity for #53)
pair_bad = []
for (u, p), c in zip(picks, carried):
    xs = re.findall(r"cherry picked from commit ([0-9a-f]{40})", out("log", "-1", "--format=%B", c))
    if p not in xs: pair_bad.append((c[:8], p[:8], [x[:8] for x in xs]))
print("pick<->carried pairing mismatches:", pair_bad)
files = [f for f in out("diff", "--name-only", "--no-renames", BASE, PH).split() if not (f.startswith("exchange/") or f.startswith("evidence/") or f == "session/HANDOFF_LOG.md")]
allf = out("diff", "--name-only", "--no-renames", BASE, PH).split()
print("files changed base..PH (all):", len(allf), " product:", len(files))
mainmoved = out("diff", "--name-only", ORIGBASE, BASE).split()
print("main moved since ac26388c:", len(mainmoved), sorted(set(x.split("/")[0] for x in mainmoved)))
touch = {}
for i, ((u, p), c) in enumerate(zip(picks, carried)):
    for f in out("diff", "--name-only", "--no-renames", p + "^", p).split():
        touch.setdefault(f, []).append((i, u, p, c))
cls = {"identical": [], "main": [], "multi": [], "generated": [], "unexplained": []}
signed_cmp = {"eq": [], "ne": []}
hunk_mis = []
for f in files:
    ts = touch.get(f, [])
    if f == "ARCHITECTURE_MAP.md":
        cls["generated"].append(f); continue
    if not ts:
        cls["unexplained"].append((f, "no pick touches it")); continue
    i, u, p, c = ts[-1]
    bp, bh = blob(p, f), blob(PH, f)
    for (j, uu, pp, cc) in ts:
        if hunks(pp, f) != hunks(cc, f): hunk_mis.append((f, pp[:8], cc[:8]))
    units = sorted(set(t[1] for t in ts))
    for uu in units:
        for s in SIGNED[uu]:
            bs = blob(s, f)
            (signed_cmp["eq"] if bs == bh else signed_cmp["ne"]).append((f, uu, s, (bs or "absent")[:12], bh[:12]))
    if bp == bh: cls["identical"].append(f)
    elif f in mainmoved: cls["main"].append(f)
    elif len(ts) > 1 and len(set(t[1] for t in ts)) > 1: cls["multi"].append((f, len(ts), units))
    else: cls["unexplained"].append((f, "single-unit differs", len(ts), p[:8], bp, bh))
for k, v in cls.items(): print(k, len(v))
for k in ("multi", "unexplained"): 
    for x in cls[k]: print("  ", k, x)
print("sum", sum(len(v) for v in cls.values()))
print("per-pick hunk mismatches (all files incl. map):", len([h for h in hunk_mis]), [h for h in hunk_mis if h[0] != "ARCHITECTURE_MAP.md"])
print("door-signed-tip blob == product-head blob:", len(signed_cmp["eq"]), "differs:", len(signed_cmp["ne"]))
for x in signed_cmp["ne"]: print("   signed-ne", x)
json.dump({"files": files, "cls": cls}, open(sys.argv[3], "w"), indent=1, default=str)
