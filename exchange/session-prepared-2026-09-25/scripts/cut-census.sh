#!/bin/bash
# The census landing (a checker change, ruling 64: run when door 4605 is SAFE and bypass door 4606 is SAFE on 561332f2 and no other landing is open): maker 4594's one commit, the three reports, the register entry (exchange/CHECKER_CHANGES.md, section form), and the ledger deltas the maker proposed (J-1.interrupted, J-all.privacy text; R-OP.census witness + evidence) by the hand's step.
S=/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad
[ "$(grep -c EDIT_ME_ "$0")" -gt 1 ] && { echo "REFUSED: a placeholder remains in $0"; exit 2; }
export REPORTS="$S/doors/census-head-options-DOOR-4605.md:evidence/doors/census-head-options-2026-09-26/DOOR-4605.md $S/doors/census-head-options-BYPASS-4606.md:evidence/doors/census-head-options-2026-09-26/BYPASS-4606.md $S/makers/census-head-options-MAKER-4594.md:evidence/makers/census-head-options-2026-09-26/MAKER-4594.md"
MAIN="/Users/deepankerseth/Work/Libration AI Platform"; git -C "$MAIN" fetch -q origin; N=$(( $(git -C "$MAIN" show origin/main:exchange/CHECKER_CHANGES.md | grep -c '^## ') + 1 ))
sed -e "s/ENTRY_NUMBER_AT_CUT/$N/" -e "s/Landed as \`<landed sha>\`/Landed by this pull request's cherry-pick of \`561332f2\` (its sha on main is assigned by the rebase merge, so it is not written here; found in main's history by its \`cherry picked from commit\` line) and the landing commit that carries this entry/" "$S/register-entry-census.md" > "$S/register-entry-census-filled.md"
export REGISTER_ENTRY="$S/register-entry-census-filled.md"; [ -s "$REGISTER_ENTRY" ] && ! grep -q 'EDIT_M[E]_\|<landed sha>' "$REGISTER_ENTRY" || { echo "REFUSED: the register entry file $REGISTER_ENTRY is missing or holds a placeholder"; grep -n 'EDIT_M[E]_\|<landed sha>' "$REGISTER_ENTRY"; exit 2; }
cat > "$S/ledger-census-run.py" <<'PY'
import sys, pathlib, re, subprocess, os
W=pathlib.Path(sys.argv[1]); p=W/"exchange/CAPABILITY_LEDGER.md"; rows=p.read_text(encoding="utf-8").splitlines(); done=[]
def row(id_):
    i=[k for k,l in enumerate(rows) if l.startswith(f"| {id_} |")]; assert len(i)==1, (id_, i); return i[0]
def cells(i): return [x.strip() for x in rows[i].strip().strip("|").split("|")]
def put(i,c): rows[i]="| "+" | ".join(c)+" |"
i=row("J-1.interrupted"); c=cells(i); old="the route census (the route guard's `_resolved()`, every method but HEAD and OPTIONS)"; assert c[2].count(old)==1, c[2][:300]
c[2]=c[2].replace(old,"the route census (the route guard's `_resolved()`; HEAD and OPTIONS counted only where they are all a route has)"); put(i,c); done.append("J-1.interrupted text")
i=row("J-all.privacy"); c=cells(i)
old1="(its `_resolved()` rows, every method but HEAD and OPTIONS)"; assert c[2].count(old1)==1, c[2][:300]
c[2]=c[2].replace(old1,"(its `_resolved()` rows; HEAD and OPTIONS counted only where they are all a route has, so a HEAD- or OPTIONS-only route is pinned)")
old2="an OPTIONS- or HEAD-only route and the contents of a mount are not seen (the shared census's blindness, door 4550's A15, named and not fixed)"; assert c[2].count(old2)==1, c[2][:600]
c[2]=c[2].replace(old2,"the contents of a mount are not seen, and a HEAD or OPTIONS beside another method of a route is counted under that method's row (door 4550's A15, cured for HEAD- and OPTIONS-only routes by maker 4594, doors 4605 and 4606)")
c[6]="; ".join([x.strip() for x in c[6].split(";") if x.strip()]+["evidence/doors/census-head-options-2026-09-26/DOOR-4605.md","evidence/doors/census-head-options-2026-09-26/BYPASS-4606.md"]); put(i,c); done.append("J-all.privacy text + evidence")
i=row("R-OP.census"); c=cells(i)
c[4]="; ".join([x.strip() for x in c[4].split(";") if x.strip()]+["tests/test_console_route_guard.py::TheConsoleAuthorizationCensusIsDerived::test_a_route_made_ONLY_of_HEAD_or_OPTIONS_is_IN_the_census"])
c[6]="; ".join([x.strip() for x in c[6].split(";") if x.strip()]+["evidence/doors/census-head-options-2026-09-26/DOOR-4605.md"]); put(i,c); done.append("R-OP.census witness + evidence")
p.write_text("\n".join(rows)+"\n", encoding="utf-8")
env={**os.environ,"PYTHONPATH":str(W)}
out=subprocess.run([sys.executable,"-m","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env).stdout
t=p.read_text(encoding="utf-8"); m=re.search(r"(## Counts\n```text\n)(.*?)(```)", t, re.S); p.write_text(t[:m.start(2)]+out.strip()+"\n"+t[m.end(2):], encoding="utf-8")
r=subprocess.run([sys.executable,"-m","unittest","packages.spine.tests.test_capability_ledger"],cwd=W,capture_output=True,text=True,env=env)
print("  "+"; ".join(done)+"; no state move; counts, whole:\n"+"\n".join("    "+l for l in out.strip().splitlines())+"\n  module:", "OK" if r.returncode==0 else "RED")
if r.returncode: print("\n".join(r.stderr.strip().splitlines()[-8:]))
sys.exit(r.returncode)
PY
export LEDGER_FIX="$S/ledger-census-run.py"
bash "$S/cut-unit.sh" census-head-options-v2 evidence/doors/census-head-options-2026-09-26 \
 "landing: the route guard's census keeps HEAD- and OPTIONS-only routes (door 4550 A15) — a checker change under ruling 64: maker 4594; door 4605 SAFE; bypass door 4606 SAFE on 561332f2; the register entry; J-1.interrupted, J-all.privacy and R-OP.census deltas, no state move; ruling 89's one line" \
 "test: the route census keeps a HEAD- or OPTIONS-only route (door 4550's A15)" \
 "The route census's blindness is cured under rulings 64 and 89 (green CI; the ordinary door 4605 SAFE and the bypass door 4606 SAFE on 561332f2 — door 4605's A1 corrects the brief's figures to numstat (52/1 and 14/9), its A3 asks that J-1.interrupted, J-all.privacy and R-OP.census move in this landing — they do, by the hand's step — its A4 asks the cut from current main with the modules re-run on it, its A5 names the consumers' pre-existing divergences (opaque mounts by design; duplicate method+path keys by reading); bypass door 4606 drove its eleven lies of §2, red on main and red on the tip (its words: 'All eleven lies in §2'), its A1 names a shadowed-duplicate blindness that predates this unit, its A2 the root catch-all outside the guard's reach by design, its A3 the fold ceiling unchanged; the register entry appended to exchange/CHECKER_CHANGES.md). The finding: door 4550's A15 — an OPTIONS-only console route (its plant D17) served a card's words with no session, live-probed 200, while test_console_route_guard stayed green, because the census's verbs() dropped HEAD and OPTIONS on every route. The cure (packages/spine/tests/test_console_route_guard.py, +52/−1 by numstat): verbs() drops HEAD and OPTIONS only beside another method and keeps them where they are all a route has; the one function is read by the route guard, journey 1 and the ledger test's Tree.routes; a committed witness builds OPTIONS-only, HEAD-only and both-only probe routes under the console prefix in memory and requires each in the census as ungated (the module 7 → 8 tests). Journey 1's three sites stating the old rule — one docstring and two comments — are corrected (+14/−9 by numstat). Can it fail, driven by the maker with door 4550's own plants byte-identical: D17 red at the totality tooth naming the route; a HEAD-only plant red; the pre-cure line with D17 planted → the witness red and the totality tooth green over D17, the finding reproduced; the subtraction removed entirely → journey 1 red on the four HEAD schema-page rows. Disclosed ceilings (the register entry): a HEAD or OPTIONS beside another method folds into that method's row; what a mount serves is seen by no census. Cost: the register entry's last bullet, summed from the 2026-09-26 register." \
 "unattended · rulings 64 89 99 · exchange/RULINGS_2026-09-25.md" \
 561332f2f7e56ea12e22463ceadfd69b65425d34
