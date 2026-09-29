*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

import json, subprocess, re
W2 = "~/.codex/worktrees/platform-landing/Libration AI Platform"
rows = json.load(open("/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4681/rows.json"))
changed = set(subprocess.run(["git","-C",W2,"diff","--name-only","ac26388c","HEAD"],capture_output=True,text=True).stdout.split())
routes_file = {"route:": ["packages/spine/api/app.py","packages/spine/api/console_api.py","packages/spine/api/session.py"]}
def files(r):
    out=set()
    for it in [i.strip() for i in r["mechanism"].split(";") if i.strip() and i.strip()!="—"]:
        if it.startswith("migration:"): out.add("db/migrations/"+it[10:].strip())
        elif it.startswith("organ:"): out.add("packages/spine/worker.py")
        elif it.startswith("route:"): out.add("(route)"+it[6:].strip())
        elif "::" in it: out.add(it.split("::")[0].replace(".","/")+".py")
    for it in [i.strip() for i in r["witness"].split(";") if i.strip()]:
        m=re.match(r"tests/(test\w*)\.py", it)
        if m: out.add("packages/spine/tests/"+m.group(1)+".py")
    return out
for r in rows:
    if r["state"] in ("AMBER",):
        f=files(r)
        t=sorted(x for x in f if x in changed)
        print(r["id"], "touched:", t if t else "-")
