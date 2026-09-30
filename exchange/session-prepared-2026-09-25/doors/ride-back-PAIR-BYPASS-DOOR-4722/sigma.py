"""Door 4722's sabotage driver. `sigma.py <NAME> <target>...`: applies the
named one-hunk sabotage to the scratch worktree (exact-once replace), saves
its diff to runs/sigma-<NAME>.diff, runs the targets through run.py, then
restores with `git checkout -- <file>` and asserts the tree is clean."""
import os, subprocess, sys, time
TAG = time.strftime("%H%M%S")
S = os.path.dirname(os.path.abspath(__file__))
WT = os.path.join(S, "wt")
RB = "packages/spine/ride_back.py"
APP = "packages/spine/api/app.py"
SIGMAS = {
    # U-CU's mandatory C2 (maker 4721's C2.diff, re-made): closable also
    # names a newest answered/no.
    "C2": (RB,
           "        \"JOIN LATERAL (SELECT a.ask_id, a.state FROM spine.ride_back_asks a \"\n",
           "        \"JOIN LATERAL (SELECT a.ask_id, a.state, a.answer FROM spine.ride_back_asks a \"\n",
           "        \"AND c.protect = 'protect_complete' AND n.state = 'lapsed' \"\n",
           "        \"AND c.protect = 'protect_complete' AND (n.state = 'lapsed' OR (n.state = 'answered' AND n.answer = 'no')) \"\n"),
    # U-CU's C3 (maker 4721's C3.diff, re-made): closable's state set names sent.
    "C3": (RB,
           "        \"AND c.protect = 'protect_complete' AND n.state = 'lapsed' \"\n",
           "        \"AND c.protect = 'protect_complete' AND n.state IN ('lapsed', 'sent') \"\n"),
    # E1's ruling-136 assertion (maker 4718's E1-AUTO, re-made): the send
    # approves every work_done card as the machine before sending.
    "E1-AUTO": (RB,
           "    report: dict = {}\n"
           "    if not has_visible_character(getattr(adapter, \"wire\", None)):\n",
           "    report: dict = {}\n"
           "    with conn.cursor() as cur:  # SIGMA: the auto-asker\n"
           "        cur.execute(\"SELECT card_id FROM spine.cards WHERE \"\n"
           "                    \"tenant_id = %s AND base = 'active' AND \"\n"
           "                    \"resolve = 'work_done'\", (tenant_id,))\n"
           "        auto = [str(c) for (c,) in cur.fetchall()]\n"
           "    for c in auto:\n"
           "        try:\n"
           "            approve(conn, tenant_id=tenant_id, card_id=c,\n"
           "                    approver_ref='worker.auto', reason='auto')\n"
           "        except Exception:  # noqa: BLE001\n"
           "            pass\n"
           "    if not has_visible_character(getattr(adapter, \"wire\", None)):\n"),
    # DOOR 4722's OWN, the enclosure: closable ignores the tenant (the
    # parameter is kept so the statement still binds).
    "D-ENCL-TENANT": (RB,
           "        + _NEWEST_ASK + \") n ON true WHERE c.tenant_id = %s \"\n",
           "        + _NEWEST_ASK + \") n ON true WHERE %s::uuid IS NOT NULL \"\n"),
    # DOOR 4722's OWN, the token: the answer route takes any string as a
    # token (no UUID shape before the first read).
    "D-TOK-SHAPE": (APP,
           "def ride_back_answer(token: uuid.UUID, word: str) -> HTMLResponse:\n",
           "def ride_back_answer(token: str, word: str) -> HTMLResponse:\n"),
}
name, *targets = sys.argv[1:]
path, *pairs = SIGMAS[name]
f = os.path.join(WT, path)
src = open(f).read()
for old, new in zip(pairs[::2], pairs[1::2]):
    assert src.count(old) == 1, (name, old)
    src = src.replace(old, new)
open(f, "w").write(src)
diff = subprocess.run(["git", "-C", WT, "diff"], capture_output=True, text=True).stdout
open(os.path.join(S, "runs", f"sigma-{name}.diff"), "w").write(diff)
print(f"sigma {name}: {diff.count(chr(10) + '@@')} hunk(s) in {path}")
try:
    for i, group in enumerate(" ".join(targets).split(" ; ")):
        if group.startswith("probe:"):
            out = subprocess.run([sys.executable, os.path.join(S, group[6:])],
                                 capture_output=True, text=True)
            open(os.path.join(S, "runs", f"sigma-{name}-{TAG}-{i}.log"), "w").write(out.stdout + out.stderr)
            print(out.stdout.strip())
            continue
        subprocess.run([sys.executable, os.path.join(S, "run.py"),
                        f"sigma-{name}-{TAG}-{i}", *group.split()])
finally:
    subprocess.run(["git", "-C", WT, "checkout", "--", path], check=True)
    left = subprocess.run(["git", "-C", WT, "status", "--porcelain"],
                          capture_output=True, text=True).stdout
    print("restored; porcelain lines:", len(left.splitlines()))
