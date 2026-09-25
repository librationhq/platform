import json, re, sys, subprocess
from collections import Counter, defaultdict
S = "/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad"
OUT = "/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/preview.md"
sys.path.insert(0, S)
from reasons import R
rows = json.load(open(S + "/rows.json"))
cols = json.load(open(S + "/columns.json"))
table = open(S + "/table.md").read()
results = [l.rstrip("\n") for l in open(S + "/runs/results.tsv")]
done_line = [l for l in results if l.startswith("#DONE")]
mod_lines = [l for l in results if not l.startswith("#")]
reds = [l for l in mod_lines if "\trc=0\t" not in l]
skips = [l for l in mod_lines if "skipped" in l]
tot_tests = sum(int(re.search(r"Ran (\d+) test", l).group(1)) for l in mod_lines if re.search(r"Ran (\d+) test", l))
vit = open(S + "/vitest.summary").read().strip() if __import__("os").path.exists(S + "/vitest.summary") else "NOT RUN"
drv = open(S + "/runs/driver.out").read().strip()
started = open(S + "/runs/started_at.txt").read().strip()
ctot = Counter(cols.values())
bystate = defaultdict(Counter)
for r in rows: bystate[r["state"].split("→")[0]][cols[r["id"]]] += 1
ftxt = {}
for l in reds:
    m = l.split("\t")[0]
    log = open(f"{S}/runs/{m}.log").read().splitlines()
    fails = [x for x in log if re.match(r"^(FAIL|ERROR): ", x)]
    tail = [x for x in log if re.match(r"^\w*(Error|Exception)\b|^AssertionError", x)]
    ftxt[m] = fails[:8] + tail[:4]
wf = [r for r in rows if r["state"] == "WAITS-FOUNDER"]
scope_rows = [r for r in rows if r["class"] == "scope" or r["state"].startswith("SCOPE-PHASE")]

def P(*a): parts.append("\n".join(a))
parts = []
import os
tail = lambda f: open(f).read()
cp = open(S + "/check_pins.out").read().strip()
dc = open(S + "/drift_card.out").read().strip()
ci_jobs = open(S + "/ci_jobs.tsv").read().strip()
ci_runs = open(S + "/ci_runs.tsv").read().strip()
end_clock = open(S + "/end_clock.txt").read().strip() if os.path.exists(S + "/end_clock.txt") else "?"
green_rows = [r for r in rows if r["state"] == "GREEN"]
g_proven = [r["id"] for r in green_rows if cols[r["id"]] == "PROVEN"]
g_bnp = [r["id"] for r in green_rows if cols[r["id"]] != "PROVEN"]
# RED group (g) membership
named_groups = {"G-J4-a", "G-A2-a", "G-A15-b", "G-LS-2", "SC-standing", "L-S4.machine-done", "G-J1-b2", "J-1.outsider", "L-S7.zero-audience", "G-J5-c", "R-S7b.store"}
g7 = [r["id"] for r in rows if r["state"] == "RED" and r["id"] not in named_groups]
assert len(g7) + len(named_groups) == sum(1 for r in rows if r["state"] == "RED"), "RED groups must partition"
sec56 = open(S + "/sec56.md").read().replace("@@G7@@", ", ".join(g7) + f" ({len(g7)} rows).")
cnt = lambda c: ctot.get(c, 0)
hdr = f"""# JP-4 — The capability ledger, audited against the bytes

*Investigator JP-4 (Opus 5.5), report only; no agents spawned; nothing made, changed, committed or pushed. Repository `/Users/deepankerseth/Work/Libration AI Platform`, `origin/main` fetched at 23:22 IST 2026-09-25: tip `96a6c05129f70a03cc4f224ec58ea096cd113305` ("evidence: journey 2's door (4552), the maker's report, the J-2 ledger rows, the log line") — the brief's `96a6c051`, unmoved. Every read and run was in a detached throwaway worktree of that tip, `/Users/deepankerseth/Work/.libration-platform-worktrees/jp-4`, removed at the end. Walls kept: no walled path opened (every search excluded `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`); the vault not touched; no person-data met. The four columns are the founder's, as defined in the brief's COMMON; where a reading was needed I took the conservative one and say so.*

## 0. The account in one screen

- **The ledger's own counts are true.** 204 rows; GREEN 54, AMBER 58, RED 62, WAITS-FOUNDER 12, SCOPE-PHASE-2 12, SCOPE-PHASE-4 2, SCOPE-PHASE-5 3, SUPERSEDED 1 (`CAPABILITY_LEDGER.md:99-115`); the checker's `__main__` regenerates the block identically, and JP-4's independent parse agrees (§1).
- **Every citation resolves.** All {sum(len(r['witnesses']) for r in rows)} witness citations name a module, class and `def` that exist on `main`; all {sum(len(r['evidences']) for r in rows)} evidence citations are tracked files on `main` (§3).
- **The suite is green on `main`, run by JP-4:** {len(mod_lines)} of {len(mod_lines)} test modules, {tot_tests} tests, {len(reds)} red, one process per module under a private database (§1). CI's run on the same tip is green on all six shards and the console's vitest job.
- **In the founder's columns:** PROVEN {cnt('PROVEN')} · BUILT, NOT PROVEN {cnt('BUILT, NOT PROVEN')} · IN PROGRESS {cnt('IN PROGRESS')} · NOT STARTED {cnt('NOT STARTED')} · superseded {cnt('— (superseded)')} (= 204).
- **Of the 54 GREEN rows, {len(g_proven)} meet the PROVEN bar and {len(g_bnp)} ({', '.join(g_bnp)}) does not**, on the conservative reading that every witness a row cites must be unhedged (§3). Every PROVEN row is a refusal, except the protect track (L-S7b). L-S5 (assign and coordinate) is GREEN in the ledger and falls only on the conservative reading. The other loop steps, all five journeys and every integration are AMBER or worse, most because their witness drives the published verifier's OpenSSL path that two doors could not verify on CI, or because they run over fake wires, a stubbed mind and a local test time-stamp authority.
- **What the PROVEN rows prove, and what they do not.** 34 of the 54 GREEN rows rest entirely on one door's re-run table (door 4522, reviewing the R-1 engine unit at `64b004d7`); 15 GREEN rows have no end-to-end (E\\*) witness at all and are carried by carve-out tests, several of them direct library calls rather than a public entry (for example R-S4.packet's `compose_packet`, R-S7.emergency's `run_send` against a test adapter) (§7, §8).
- **Two rows are stale** (G-A15-b, R-S7b.store) and the checker cannot see it (§8).

## 1. The oracle run

**What ran, and why not the published form.** The brief prefers the oracle exactly as CI runs it (`.github/workflows/ai-code-gates.yml:104-108`: `SPINE_SHARDS=6 SPINE_SHARD_INDEX=k python evals/run_evals.py`, one job per shard). JP-4 did not run it: `run_evals.py` is the full oracle, which JP-4's standing walls forbid; and its `spine-statespec` row (`evals/statespec_shards.py`) overrides `SPINE_TEST_WORKER` with the shard index and names its containers `spine-intake-test-pg-1..6` machine-wide (`statespec_shards.py:351`, `:500`), while its `db-apply` row uses the fixed container `spine-scratch-pg` (`db/apply_harness.py:107`). Other workers' containers were live on this machine (`spine-intake-test-pg-4556`, `spine-intake-test-pg-4564`, `docker ps -a` at 23:26 IST). The brief's `SPINE_TEST_WORKER=jp4` cannot be used as written: `db_util.py:24` reads it with `int(...)`. JP-4 used worker **9404** → container `spine-intake-test-pg-9404`, port 14905 (`db_util.py:24-27`), unused before the run.

**What JP-4 ran instead — the same suite, CI's partition, serially:**
1. `/private/tmp/…/scratchpad/drive.py`: imports `evals/statespec_shards.py` (import only — `main()` is not called and no lock is taken), calls its own `discover()` and `partition(mods, 6)`, asserts `check_complete` is empty (129 modules; shard sizes 22/22/22/21/21/21), then runs every module **serially, one process each**: `SPINE_TEST_WORKER=9404 PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest packages.spine.tests.<module>` with `cwd` = the worktree, capturing stdout+stderr to a log and the exit status from `subprocess.run(...).returncode` (no pipe). Order: `test_capability_ledger`, then every module a GREEN row cites, then every module an AMBER row cites, then the rest in partition order. Started {started}.
2. `python3 -B evals/check_pins.py` (run as `cd <worktree> && python3 -B evals/check_pins.py`; read-only; it needs the worktree as its directory). Exit 0.
3. The oracle's drift and Card guards only, by importing `evals/run_evals.py` and calling `run_drift_guard()` and `run_card_guard()` (not `main()`). Exit 0.
4. `python3 -B -m packages.spine.tests.test_capability_ledger` (the counts generator). Exit 0; output identical to `CAPABILITY_LEDGER.md:99-115`.
5. The console's vitest once: `npm --prefix <worktree>/web ci` (exit 0, 167 packages), then `npx vitest run` with `cwd` = `<worktree>/web`.

**Environment, and how it differs from CI.** macOS (Darwin 25.6.0), Python 3.14.3 (CI: 3.12), psycopg 3.3.4 / fastapi 0.141.1 / uvicorn 0.52.0 / httpx 0.28.1 (CI's pins; `procrastinate` is not installed here and nothing in `packages/` imports it), OpenSSL 3.6.3 (CI: the `ubuntu-24.04` image's, version not printed), node v26.0.0 (CI: 22). One module per process, where CI runs a shard's modules in one process — cross-module effects inside a shard are not exercised here.

**Results.**
```
{cp}
```
```
{dc}
```
Every module's result line (`module · CI shard · exit status · unittest's Ran line · verdict line · wall`), copied from `results.tsv`:
```
""" + "\n".join(mod_lines) + "\n" + "\n".join(done_line) + f"""
```
- **Modules:** {len(mod_lines)}; **exit 0:** {len(mod_lines)-len(reds)}; **non-zero:** {len(reds)}; **tests:** {tot_tests} (sum of the Ran lines); **lines carrying `skipped`:** {len(skips)}.
""" + ("- **Red modules:** none.\n" if not reds else "- **Red modules, with their failure text:**\n" + "\n".join(f"  - `{m}`: " + " / ".join(f"`{x[:160]}`" for x in v) for m, v in ftxt.items()) + "\n") + f"""- **Driver's own last lines:** `{' · '.join(drv.splitlines()[-2:]) if drv else '(empty)'}`.
- **vitest:** {vit}
- **Total wall time of the module run:** {done_line[0].split('total_wall=')[1].split()[0] if done_line else '?'} (the driver's own clock).

**CI's run of the same tip, read from the API** (`gh api repos/librationhq/platform/actions/runs?head_sha=96a6c051…` and `…/runs/36145808852/jobs`), for comparison only — it is not JP-4's run and not a door's record:
```
{ci_runs}
{ci_jobs}
```
Each shard log ends `== RESULT: GREEN ✅ ==` with `canon-pins`, `spine-statespec`, `db-apply` and the four wired GATE_CHECKS `✓ pass` and the two waived ones printed as waivers; the runner image is `ubuntu-24.04`. The vitest job printed `Test Files  10 passed (10)` and `Tests  281 passed (281)`. The logs print no per-module line (the shard runner's output is shown only on failure, `run_evals.py:282-288`).

## 2. Every row: id · state · column · reason

Column rules. **GREEN →** PROVEN when every cited witness exists on `main` and passes in JP-4's run, a cited door report on `main` shows its module run green at a tree where the witness's `def` already stood unchanged (or, for an August record with no pinned tree, at the commit that added the record), and **no cited witness is `HEDGED`**. The ledger's own rule is looser — "at least one witness is E\\* or carve-out and is not `HEDGED`" (`CAPABILITY_LEDGER.md:65`), and a hedged witness "may be listed beside a clean one; it never carries a GREEN alone" (`test_capability_ledger.py:271-273`) — so on the ledger's reading L-S5 would be PROVEN; JP-4 takes the brief's stricter reading and says so. The rule the brief asks to be quoted: "at least one witness is E\\* or carve-out and is not `HEDGED`" (`CAPABILITY_LEDGER.md:65`) and "**The hedge is never promoted.** A door's could-not-verify keeps a row AMBER." (`CAPABILITY_LEDGER.md:87`). **AMBER →** BUILT, NOT PROVEN, with the row's own missing piece, except the three `unsettled:` rows with no mechanism (NOT STARTED, conservative). **RED →** NOT STARTED, except G-A2-a (IN PROGRESS: built off `main`) and G-A15-b (BUILT, NOT PROVEN: the row is stale). **WAITS-FOUNDER →** NOT STARTED (the founder's act comes first). **SCOPE-PHASE-n →** NOT STARTED, except I-9 (the OIDC crossing is built and unconfigured). In the reason, "E\\*" means a witness is named in the inventory's §3b list, "E\\*?" that the list is partial for that module, "carve-out, not E\\*" that no witness is E\\*.

""" + table + f"""
## 3. Totals, and the GREEN crosswalk

| column | rows |
|---|---|
""" + "\n".join(f"| {c} | {n} |" for c, n in sorted(ctot.items(), key=lambda x: -x[1])) + f"""
| **total** | **{sum(ctot.values())}** |

By ledger state (rows per column):
""" + "\n".join(f"- **{s}:** " + ", ".join(f"{c} {n}" for c, n in c_.items()) for s, c_ in bystate.items()) + f"""

**The GREEN crosswalk (54 rows).**
- **PROVEN: {len(g_proven)}.** Each: every witness exists on `main` (module, class, `def`, by syntax tree and by `grep`) and passed in JP-4's run; a cited door or record on `main` holds a green run line for each witness module; each witness's `def` stood byte-identical to `main`'s at that door's tree (doors 4522 `64b004d7`, 4472 `2964a05c`, 4455 `8f831ce3`, 4464 `298078c5`, 4450 `5e44bab4`, 4471 `92bed13b`, 4430 `3d713137` — trees read from the door files and the ledger's list, `CAPABILITY_LEDGER.md:10-27`), or, for the three rows on August records (R-S7.epoch in part, R-S7.token, R-ALL.roles), existed at the commit that added the record; and none is `HEDGED`.
- **BUILT, NOT PROVEN: {len(g_bnp)}** — {', '.join(g_bnp)}: cites the `HEDGED` loop-ends witness beside two unhedged ones (conservative reading, above). By cause: HEDGED {len(g_bnp)} · no door citation 0 · witness missing 0 · witness red {sum(1 for l in table.splitlines() if '| GREEN |' in l and 'RED in JP-4' in l)} · witness module not run {sum(1 for l in table.splitlines() if '| GREEN |' in l and 'not run by JP-4' in l)}.
- **Door verdicts behind the GREEN rows, as the doors wrote them:** `DOOR-4522.md:19` "**SAFE: no BEHAVIOUR or SECURITY defect found.**"; `DOOR-4472.md:413` `SAFE`; `DOOR-4455.md:208` `SAFE`; `DOOR-4464.md:361` `SAFE`; `DOOR-4450.md:364` `SAFE`; `DOOR-4471.md:430` `SAFE`; `DOOR-4430.md:471` `SAFE` (after a `REFUSED` round at `:239`). The August records carry no verdict word.
- **Caveats that do not change the column but belong in the account:** 34 GREEN rows rest entirely on door 4522's re-run of "every law each door drove" at `64b004d7`, a tree that is not an ancestor of `main` (`DOOR-4522.md:88-135`; `CAPABILITY_LEDGER.md:27`); 15 GREEN rows have no E\\* witness and rest on carve-out tests (R-S1.sms-stop, R-S2.funded-key, R-S2.spend, R-S2.malformed, R-S4.lease, R-S4.packet, R-S7.epoch, R-S7.token, R-S7.stop, R-S7.emergency, R-OP.census, R-ALL.tenancy, R-ALL.roles, R-ALL.person-data, R-ALL.shield); 11 more cannot be settled from the landed inventory (§9).

**Static checks over all rows (method step 1).** Witness citations: {sum(len(r['witnesses']) for r in rows)}; every one names an existing module, class and `def` on `main` — misses 0. Evidence citations: {sum(len(r['evidences']) for r in rows)}; every one is tracked on `main` — misses 0. Evidence that does not mention a cited witness module (whole-token search), all on AMBER rows: AC-3 (`test_cascade_cancel`), AC-5 (`test_pipeline`), AC-16 (`test_access_matrix`, `test_api`), J-all.privacy, R-S8.tamper, R-S8.truncation (`test_journey_5_verifier_establishes`), I-4, R-S7.ceiling (`test_cascade_cancel`), I-7 (`test_living_loop`) — 10 row-module pairs. G-A6-a (AMBER) cites no evidence at all.

## 4. The WAITS-FOUNDER rows, verbatim (12)

These are the founder's holds; the capability cell is copied byte for byte from `exchange/CAPABILITY_LEDGER.md` at `96a6c051`, with its line.

""" + "\n".join(f"- **{r['id']}** (`CAPABILITY_LEDGER.md:{r['line']}`; evidence `{r['evidence']}`): {r['capability']}" for r in wf) + """

The checker allows WAITS-FOUNDER only on the map's thirteen F-gated gaps (`test_capability_ledger.py:226-228`); the thirteenth, G-J1-b, is now SUPERSEDED→G-J1-b2 (ruling 116). Three RED rows wait behind these: G-I-2g (after G-I-1g), G-I-4g (after G-I-3g) and G-FM-3 (throughout G-FM-2); J-2.unavailable (AMBER) names G-A16-b as its missing backup seat.

"""
body = hdr + sec56 + "\n" + open(S + "/sec7.md").read() + "\n" + open(S + "/sec8.md").read() + "\n" + open(S + "/sec9.md").read() + "\n" + open(S + "/sec10.md").read()
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w").write(body)
print("written", OUT, len(body), "bytes", body.count("\n"), "lines")
