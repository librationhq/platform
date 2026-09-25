# Static audit of every row: witness file/class/def on origin/main; evidence tracked; door mentions.
import json, re, subprocess, sys, ast
W = "/Users/deepankerseth/Work/.libration-platform-worktrees/jp-4"
REPO = "/Users/deepankerseth/Work/Libration AI Platform"
TIP = "96a6c05129f70a03cc4f224ec58ea096cd113305"
rows = json.load(open(sys.argv[1]))
tracked = set(subprocess.run(["git", "-C", REPO, "ls-tree", "-r", "--name-only", TIP], capture_output=True, text=True, check=True).stdout.splitlines())
def show(path):
    return subprocess.run(["git", "-C", REPO, "show", f"{TIP}:{path}"], capture_output=True, text=True).stdout
HEDGED_KEYS = ["tests/test_living_loop.py::LivingLoop::test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT",
               "tests/test_third_party_verifier.py", "tests/test_proof_verify.py", "tests/test_tsa_charter.py", "tests/test_worker_seams.py"]
def hedged(w): return any(w == k or w.startswith(k + "::") for k in HEDGED_KEYS)
GREEN_RUN = re.compile(r"\bOK\b|Ran \d+ tests?|rc=0|all OK")
NOT_GREEN = re.compile(r"FAIL|ERROR|errors=|skipped=|Ran 0 tests|\b[Nn]ot OK\b")
astc = {}
out = []
for r in rows:
    rec = {"id": r["id"], "state": r["state"], "wit": [], "ev": []}
    for w in r["witnesses"]:
        m = re.match(r"^tests/(test\w*)\.py::(?:(\w+)::)?(test\w*)$", w)
        mod, cls, test = m.groups()
        path = f"packages/spine/tests/{mod}.py"
        exists = path in tracked
        src = show(path) if exists else ""
        grep_def = bool(re.search(r"^\s*def " + re.escape(test) + r"\(", src, re.M))
        in_cls = False
        if exists:
            t = astc.setdefault(path, ast.parse(src))
            for n in t.body:
                if isinstance(n, ast.ClassDef) and n.name == cls:
                    in_cls = any(isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) and f.name == test for f in n.body)
        rec["wit"].append(dict(w=w, mod=mod, cls=cls, test=test, exists=exists, grep_def=grep_def, in_cls=in_cls, hedged=hedged(w)))
    for e in r["evidences"]:
        ex = e in tracked
        txt = show(e) if ex else ""
        mods = {}
        for mod in r["wmods"]:
            name = re.compile(r"(?<!\w)" + re.escape(mod) + r"(?!\w)")
            mention = bool(name.search(txt))
            green = any(not NOT_GREEN.search(line) and any(name.search(s) and GREEN_RUN.search(s) for s in re.split(r"[;,·]", line)) for line in txt.splitlines())
            tests_named = [x["test"] for x in rec["wit"] if x["mod"] == mod and x["test"] in txt]
            mods[mod] = dict(mention=mention, green_line=green, tests_named=tests_named)
        rec["ev"].append(dict(path=e, tracked=ex, mods=mods))
    out.append(rec)
json.dump(out, open(sys.argv[2], "w"), indent=1)
# summaries
miss_w = [(o["id"], x["w"]) for o in out for x in o["wit"] if not (x["exists"] and x["grep_def"] and x["in_cls"])]
miss_e = [(o["id"], e["path"]) for o in out for e in o["ev"] if not e["tracked"]]
print("witness citations:", sum(len(o["wit"]) for o in out), "misses:", miss_w)
print("evidence citations:", sum(len(o["ev"]) for o in out), "untracked:", miss_e)
for o in out:
    if o["wit"] and o["ev"]:
        for x in sorted({x["mod"] for x in o["wit"]}):
            if not any(e["mods"].get(x, {}).get("mention") for e in o["ev"]):
                print("NO-EVIDENCE-MENTION", o["id"], o["state"], x)
