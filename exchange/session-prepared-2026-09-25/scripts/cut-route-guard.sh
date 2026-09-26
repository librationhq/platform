#!/bin/bash
# The route-guard landing (a checker change, ruling 64: run when door 4619 is SAFE and bypass door 4620 is NO on 1111bdc1 and no other landing is open): maker 4618's one commit, the three reports, the register entry (exchange/CHECKER_CHANGES.md, the maker's draft filled at the cut), R-OP.census's witness and evidence unions by the hand's step, the log line. Cut from CURRENT origin/main by cut-unit.sh.
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
[ "$(grep -c EDIT_ME_ "$0")" -gt 1 ] && { echo "REFUSED: a placeholder remains in $0"; exit 2; }
export REPORTS="$S/makers/route-guard-duplicates-MAKER-4618.md:evidence/makers/route-guard-duplicates-2026-09-26/MAKER-4618.md $S/doors/route-guard-duplicates-DOOR-4619.md:evidence/doors/route-guard-duplicates-2026-09-26/DOOR-4619.md $S/doors/route-guard-duplicates-BYPASS-4620.md:evidence/doors/route-guard-duplicates-2026-09-26/BYPASS-4620.md"
MAIN="/Users/deepankerseth/Work/Libration AI Platform"; git -C "$MAIN" fetch -q origin; N=$(( $(git -C "$MAIN" show origin/main:exchange/CHECKER_CHANGES.md | grep -c '^## ') + 1 )); COST=$(python3 "$S/cost-route-guard.py")
python3 - "$S/register-entry-route-guard.md" "$S/register-entry-route-guard-filled.md" "$N" "$COST" <<'PYF'
import sys, pathlib
src, dst, n, cost = sys.argv[1:5]; t = pathlib.Path(src).read_text(encoding="utf-8")
rep = {"ENTRY_NUMBER_AT_CUT": n, "COST_AT_CUT": cost.replace("- **Cost (the 2026-09-25 and 2026-09-26 registers, harness figures; a cumulative row supersedes an agent's earlier rows):** ", "").rstrip(".").rstrip(),
       "ORDINARY_DOOR_ID_AT_CUT": "4619", "ORDINARY_REPORT_PATH_AT_CUT": "`evidence/doors/route-guard-duplicates-2026-09-26/DOOR-4619.md`",
       "BYPASS_DOOR_ID_AT_CUT": "4620", "BYPASS_REPORT_PATH_AT_CUT": "`evidence/doors/route-guard-duplicates-2026-09-26/BYPASS-4620.md`",
       "DIGEST_AT_CUT": "the next digest after the landing (the 2026-09-26 docket carries the unit's dispatch, its doors and its cut)"}
for k, v in rep.items(): t = t.replace(k, v)
pathlib.Path(dst).write_text(t, encoding="utf-8")
PYF
export REGISTER_ENTRY="$S/register-entry-route-guard-filled.md"; [ -s "$REGISTER_ENTRY" ] && ! grep -q 'EDIT_M[E]_\|_AT_CUT\|<landed sha>' "$REGISTER_ENTRY" || { echo "REFUSED: the register entry file $REGISTER_ENTRY is missing or holds a placeholder"; grep -n 'EDIT_M[E]_\|_AT_CUT\|<landed sha>' "$REGISTER_ENTRY"; exit 2; }
cat > "$S/ledger-route-guard-run.py" <<'PY'
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines(); done=[]
def row(id_):
    i=[k for k,l in enumerate(rows) if l.startswith(f"| {id_} |")]; assert len(i)==1, (id_, i); return i[0]
def cells(i): return [x.strip() for x in rows[i].strip().strip("|").split("|")]
def put(i,c): rows[i]="| "+" | ".join(c)+" |"
i=row("R-OP.census"); c=cells(i)
w="tests/test_console_route_guard.py::TheConsoleAuthorizationCensusIsDerived::test_a_SHADOWED_DUPLICATE_route_is_REFUSED"; assert w not in c[4]
c[4]="; ".join([x.strip() for x in c[4].split(";") if x.strip()]+[w])
c[6]="; ".join([x.strip() for x in c[6].split(";") if x.strip()]+["evidence/doors/route-guard-duplicates-2026-09-26/DOOR-4619.md","evidence/doors/route-guard-duplicates-2026-09-26/BYPASS-4620.md"]); put(i,c); done.append("R-OP.census witness + evidence")
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  "+"; ".join(done)+"; no state move; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
PY
export LEDGER_FIX="$S/ledger-route-guard-run.py"
bash "$S/cut-unit.sh" route-guard-duplicates evidence/doors/route-guard-duplicates-2026-09-26 \
 "landing: the console route guard refuses a shadowed duplicate route (bypass door 4606 A1) — a checker change under ruling 64: maker 4618; door 4619 SAFE; bypass door 4620 NO on 1111bdc1; the register entry; R-OP.census's witness and evidence, no state move; ruling 89's one line" \
 "test: the route guard refuses a shadowed duplicate console route (bypass door 4606's A1)" \
 "The route guard's shadowed-duplicate blindness is cured under rulings 64 and 89 (green CI; the ordinary door 4619 SAFE on 1111bdc1 — \"BLOCKING: None\"; its own plants Y1, Y2, Y3, L2 and D17 red on the tip and Y1 green on main, the live answers matching the served label; journey 1 green and still refusing Y1; the ledger green on the landing's shape; its A1 names one shape where the totality tooth's own verdict moves from red to green while the refusal moves to the new witness and the module stays red; the bypass door 4620 NO — \"Every refusal the old module carried is red before and red after, in the same tests\" (fourteen one-hunk sabotages over the eight old tests' ten refusals, 59 guard runs), the four keep-last lookups reading \"exactly the row the old dict read\", the one shape whose refusal moved (D5) refused after by the new witness by name, the witness's own three sabotages red, the ledger green before and after, the oracle's module set and partition equal; its A1: the witness is now the only refusal in the module for four duplicate shapes and so belongs in R-OP.census's witness union — it does, by the hand's step; the register entry appended to exchange/CHECKER_CHANGES.md from the maker's draft, filled at the cut). The finding: bypass door 4606's A1 — console_routes() built a dict keyed on 'VERB path', so the last row with a key won while Starlette serves the first: an ungated GET /api/console/dup-words followed by a gated twin was served live to a caller with no session (200, the words in the body) while the route guard ran green. The cure (packages/spine/tests/test_console_route_guard.py, +86/−15 by numstat, no product byte): console_routes() returns every console row in walk order as (VERB path, gated); shadowed_console_routes() names every key served more than once with each row's gating, the first being the row Starlette serves; the totality tooth counts every row; a committed witness builds an ungated route and a gated twin under the console prefix in memory and requires them named, then requires no duplicate key in the app (the module 8 → 9 tests); the four lookups keep their meaning through dict(console_routes()) or the key set; _resolved() is unchanged, so journey 1 and the ledger test, which read it directly, are unchanged. Can it fail, driven by the maker with door 4606's plant re-made: Y1 (an ungated route then a gated twin) — main's guard green, the tip red naming it in the tooth and the witness; Y2 (two gated twins) red in the witness; Y3 (an ungated second handler above the console include at a declared-open key, served live in place of the real read) — main green, the tip red; the old teeth (an unguarded POST uphold; door 4550's OPTIONS-only plant) still red; the witness's own sabotages (the detector silenced; the census collapsed to one row per key) red, and under the collapse with Y1 planted the tooth is green again — the finding reproduced. Journey 1 unchanged, green, still refusing Y1. Disclosed ceilings (the register entry): walk order stands for serving order (no low-priority route in the app today); only exact key identity is named. Cost: the register entry's last bullet, summed from the 2026-09-26 register by script at the cut." \
 "unattended · rulings 64 89 99 · exchange/RULINGS_2026-09-25.md" \
 1111bdc1e6f37fe190933b8e542f6af4ec987abb
