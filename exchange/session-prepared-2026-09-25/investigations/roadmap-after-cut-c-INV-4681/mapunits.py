*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

import json, subprocess
W2 = "~/.codex/worktrees/platform-landing/Libration AI Platform"
inv = json.load(open("~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/local-integration-inventory-r16.json"))
def pid(sha):
    show = subprocess.run(["git","-C",W2,"show",sha], capture_output=True)
    if show.returncode: return None
    r = subprocess.run(["git","-C",W2,"patch-id","--stable"], input=show.stdout, capture_output=True)
    out = r.stdout.decode().split()
    return out[0] if out else "EMPTY"
w2 = subprocess.run(["git","-C",W2,"rev-list","--reverse","ac26388c..HEAD"], capture_output=True, text=True).stdout.split()
w2pid = {}
for s in w2:
    w2pid.setdefault(pid(s), []).append(s[:8])
unit_of = {}
for u in inv["units"]:
    hits = []
    for p in u["picks"]:
        q = pid(p)
        hits.append((p[:8], q is not None, w2pid.get(q, ["NOMATCH"])))
        for h in w2pid.get(q, []): unit_of[h] = u["unit"]
    print(u["unit"], hits)
json.dump(unit_of, open("/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4681/unit_of.json","w"), indent=1)
print("W2 commits mapped:", len(unit_of), "of", len(w2))
print("unmapped W2 commits up to 76ba356a:")
for s in w2:
    if s[:8] not in unit_of:
        print(" ", s[:8], subprocess.run(["git","-C",W2,"log","-1","--format=%s",s],capture_output=True,text=True).stdout.strip()[:100])
