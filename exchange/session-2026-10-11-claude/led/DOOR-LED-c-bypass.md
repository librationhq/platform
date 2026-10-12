# DOOR-LED-c — the third-vantage bypass door under ruling 64(b) over 73280ee0 (worker 4847)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. Harness figures: 227,371 tokens, 67 tool uses, 1180 s.*

---

# DOOR-LED-c: third-vantage bypass door (ruling 64(b)) over the LED composition. Worker 4847

**Verdict up front:** every check that ran on this path at main still runs at `73280ee0`, and each one is either unchanged or stricter. The new LED-1 guard only adds refusals. It has real limits (A1–A5) but takes no protection away from anything that existed before. One landing-readiness defect stands: `check_landing` check 3 refuses this head because it has no `Landing-Basis` trailer (A7).

**Report file:** not written. The harness tells sub-agents not to write report `.md` files, and my door instructions forbid writing in any worktree. This message is the whole report, for the root to save verbatim at `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/led/DOOR-LED-c-bypass.md`. Clock: 2026-10-11 02:21 IST (`date`).

**Subject, checked before any work:** `git -C W log -1 --format='%H %T %P'` gave `73280ee01b5bd9be2d0af9a5387afb13b1c7ef6e a5ce8029986d97ae88661ec1906ea49b35995e99 a2eed0dfb42a3416b5ef437168285d245d555c81`. `git diff --name-status a2eed0dfb HEAD` lists 25 paths: 5 modified (M) and 20 added (A), as the brief says. `W` was clean before and after. `git status --porcelain --ignored` printed nothing and I found no `__pycache__` in W. Every experiment ran in scratch copies made with `git archive` under `<scratchpad>/4847/`.

## Mandate answers

**1 and 2. Before and after.** The gate-chain files are byte-identical at both commits. `git diff --quiet a2eed0dfb HEAD -- evals/check_landing.py evals/run_evals.py evals/statespec_shards.py scripts/land.sh .github/ tools/stranger.py tools/session.py packages/spine/tests/stranger_capture.py` exited 0, and the same command over `tools/stranger_ceremony.py`, `test_stranger.py` and `test_stranger_ceremony.py` also exited 0.

Inside the checker, `git diff` has exactly two hunks:
- `IDS_PINNED`: `(212, "d32f7bb4…")` → `(320, "0aebd073…")`
- `CapabilityLedger._refusals`: the body keeps `refusals = check(text, self.tree) + _id_refusals(text, ids)` word for word, then appends the LED-1 refusals. A loader that returns neither inputs nor refusals now raises `RuntimeError`, so it fails closed.

`tools/stranger_sources.json` changed in one line: the digest for `test_capability_ledger.py` moved from `ae3e9fed…` to `dc209f8b…`. `shasum -a 256` of the committed checker gives `dc209f8b0c63df29…`, so the new digest matches the bytes.

| # | Check (main `a2eed0dfb` → `73280ee0`) | Status | Evidence |
|---|---|---|---|
| 1 | `scripts/land.sh` real gate: `npm --prefix web ci`, `web test`, `web run build`, `python3 evals/run_evals.py` (the `else` of `LAND_VERIFY`) | unchanged | the gate-chain diff above |
| 2 | Oracle row `canon-pins` (`evals/check_pins.py`) | unchanged; it names no changed path | `grep -n -E 'CAPABILITY_LEDGER\|stranger_sources\|test_capability_ledger\|CHECKER_CHANGES\|ledger_disposition' evals/check_pins.py` exited 1 |
| 3 | Oracle row `spine-statespec`. It is the only row that reaches the ledger checker: `statespec_shards.discover()` globs `GLOB = "test*.py"` over `packages/spine/tests`, non-recursively | unchanged | test modules: 154 before, 154 after, same set (`cmp` = 0). My replication of `partition()` at `SPINE_SHARDS=6` gives the same partition, with the ledger in shard 4 at both commits |
| 4 | Oracle row `db-apply` | unchanged; not on this path | diff |
| 5 | Four wired gate checks (`notice-invariants`, `action-plane-typed`, `policy-floors`, `pii-lint`) and two waivers (`judgment-invariants`, `exit-drill`) | unchanged | `run_evals.py` unchanged |
| 6 | CI `ai-code-gates.yml`: six-leg matrix, matrix-width check, `success-condition`, console vitest | unchanged | diff |
| 7 | `door.yml`: the checker job (`check_landing.py` from the PR's own ref) and the door job | unchanged | diff |
| 8 | `check_landing` pre-checks: base and head present (else could-not-judge), ancestry, empty range, `pr_path`, `-z`, `--no-renames`, `--text`, the `.gitattributes` lock | unchanged | diff |
| 9 | check 1, sealed set and never-open lanes | unchanged; passes on this range | run: `✓ none of the 12 sealed paths touched, no never-open lane touched` |
| 10 | check 2, append-only (`fix_plan.md`, `session/HANDOFF_LOG.md`, plus trailer declarations) | unchanged; passes | run: both files `untouched`; `exchange/CHECKER_CHANGES.md` is `19 0` in `--numstat` |
| 11 | check 3, trailers | unchanged; **refuses this head** | run: `no landing-basis trailer — git parsed 2 trailer(s): claude-session, co-authored-by` (A7) |
| 12 | check 4, digests | unchanged | run: `0 claim(s) added` |
| 13 | check 5, person-data | unchanged; passes | run: `✓ clean over 78583 added line(s) in 25 file(s)` |
| 14 | `tools/stranger.py::check_source`: selection equals the six `REQUIRED` ids; the coverage set equals 14 files; each file's digest matches. The oracle enforces it in `test_stranger.test_source_contract_matches_actual_capture_bindings` (shard 1) | code unchanged; one digest re-pinned exactly; coverage set unchanged | scratch run: `check_source: OK` at HEAD. Main's checker bytes placed in the HEAD tree are refused: `source differs from reviewed contract: packages/spine/tests/test_capability_ledger.py` |
| 15 | Ledger rules 1–24 (the header lists 24, not 22): 1 table shape; 2 id, class and state vocabulary; 3 witness exists (static AST); 4 mechanism exists (symbol, route, organ, migration); 5 floor record, and no `n/a` on an `ac` row; 6 GREEN completeness, `unsettled:` only AMBER, evidence exists; 7 integration tag against docstring; 8 counts regenerated; 9 SCOPE and SUPERSEDED forms; 10 every ratified AC has a row (fails closed); 11 state earned by its columns; 12 evidence tracked, inside the tree, unwalled (fails closed); 13 green-run marker; 14 `HEDGED` never promoted; 15 full module token; 16 the surviving-sabotage lies; 17 leaving RED on a shown ground; 18 class from id (`ID_CLASS`); 19 supersession form; 20 not-green markers and segments; 21 `SUPERSEDED_ONTO_RED`; 22 id file; 23 bar-less rows and lookalike blanks; 24 table, fence and math whitelist | unchanged (code byte-identical outside the two hunks) | `git diff` hunks. Main's checker run over HEAD's data: `RESULT GREEN`. Controls: a counts lie alone is refused at main and at HEAD (`counts: the ## Counts block differs…`) |
| 16 | The self-check tests (`test_the_SELF_CHECK_*`) and the rule-22 plant subtest | unchanged | diff; scratch runs show 3 tests OK at both commits |
| 17 | Rule 22's id pin | **strengthened** | new id file: 320 lines; its first 212 hash to `d32f7bb4…`, the old pin; the first 212 lines equal main's whole file; first 320 hash to `0aebd073…`; duplicates: none; `--numstat` gives `108 0` |
| 18 | The pinned constants `WAITS_FOUNDER`, `PHASE_ONE`, `LATER_PHASE_CLASSES`, `UNSETTLED`, `HEDGED`, `SUPERSEDED_ONTO_RED`, `ID_CLASS` | unchanged | diff |
| 19 | **NEW:** the LED-1 disposition guard (`tools/ledger_disposition.py`, called from `_refusals`) | **new; adds refusals only.** Its limits are A1–A5 | experiment s1: setting `R-S7.emergency` to GREEN, which main's checker accepts, is refused with `LED1 STATE_MISMATCH [R-S7.emergency]` |

**3. The new acceptance surface.**
- **Can a row be GREEN that the old checker refused?** No. The incumbent refusals are computed exactly as before, and the LED-1 refusals are added to them. The module has no module-level side effects, imports no `sys` and never touches the checker. The new pin implies the old one. Main's own checker accepts HEAD's data (`RESULT GREEN`), so HEAD's ledger relies on nothing newly permitted.
- **Outside reads, environment, network, time:** none. Its imports are `errno hashlib json os pathlib re stat typing`; it calls no subprocess, reads no `environ` and uses no socket. `_read_fixed` opens ancestor directories from `/` with `O_NOFOLLOW` but reads file content only inside the repository root. The only time values are file mtime and ctime from `fstat`/`lstat`, compared for equality within a single read; a mismatch refuses.
- **Can a maker satisfy it by editing the data in the same commit?** Not with data edits alone: changing map, baseline and view without the manifest is refused with `LED1 BASELINE_MISMATCH` for `[baseline]`, `[map]` and `[view]`. Yes if the maker also re-pins `APPROVED_INPUTS` in the same tree: experiment repin turned GREEN, and `check_source` stayed OK.
- **What `APPROVED_INPUTS` pins:**
  - `schema_version` 1;
  - the three artifacts (baseline, map, view), each by its fixed path, byte count and sha256;
  - 25 sources, each by path, sha256, byte count and `ref` (20 carry a ref string, 5 carry `None`).
- **What it does not pin:**
  - `ref` is never resolved against git. It is compared only as a string; the bytes are read from the working tree.
  - The live ledger and id-file bytes: LED-1 checks only id order, each row's capability digest and its state.
  - `tools/ledger_disposition.py` itself: it is in no register, not sealed and not tested.
  - The live checker: the `CHECKER` source is a data snapshot of main's `ae3e9fed`.
  - Any approval outside this tree: the "external" manifest is a constant in the same commit.
  - The baseline's `accepted_record_manifest` and progression `records` are empty, so `EARNED_PROMOTION` cannot pass without a baseline edit.

**4. The register.** `check_source` reads only the tracked `tools/stranger_sources.json`. It has no environment variable or override, and its coverage set is hard-coded in the bound `tools/stranger.py` together with `capture.REQUIRED`, both unchanged. The coverage set stays the same 14 files. Neither the old checker nor a third one can be bound except by a commit, which must pass this same gate. The old checker's bytes now sit in the tree at `…/snapshots/CHECKER.py`. That file is data: it is not discovered by the glob, imported by anything, or scanned (the repo-wide `rglob("*.py")` tests are rooted at `packages/spine`). Binding `tools/ledger_disposition.py` would also need a `tools/stranger.py` change, because a key added only to the JSON trips `source contract coverage changed`.

**5. Discovery.** `git -C W diff --stat a2eed0dfb HEAD -- evals/ scripts/ .github/ packages/spine/tests/` gives `packages/spine/tests/test_capability_ledger.py | 24 +++…`, `1 file changed, 21 insertions(+), 3 deletions(-)`. No test module was added, removed or renamed; the partition and the oracle's row list are unchanged.

**6. Sealed set.** `SEALED` in `tools/session.py` at W lists 12 paths, and none of the 25 changed paths is among them. `check_landing` check 1 passes.

**7. Append-only files.** `exchange/CHECKER_CHANGES.md` is `19 0` in `--numstat`, a pure append at the end (`@@ -723,3 +723,22 @@`). `fix_plan.md` and `session/HANDOFF_LOG.md` are untouched.

## BLOCKING

**None.**

## Advisory

- **A1. The LED-1 guard is unbound and has no test that would catch it being disabled.**
  - Experiment "gut": appending `validate_disposition = lambda **kw: []` to `tools/ledger_disposition.py` on top of the s1 plant gives `RESULT GREEN` and `check_source: OK`.
  - `git grep ledger_disposition HEAD` (walled paths excluded) finds only the checker, `CHECKER_CHANGES.md` and an erratum snapshot. No test plants a lie for any of the LED-1 refusal codes.
  - The testing doctrine (ruling 99) asks for such a test. Recommendation: put one in the bound checker, and/or widen `check_source` coverage to the checker's import closure. Either is a checker change for the orchestrator to send to a maker.
- **A2. Re-pinning in the same tree satisfies the guard; "externally pinned" overstates it.**
  - Experiment "repin": setting `R-S7.emergency` to GREEN with reason `KEEP` in map and baseline, re-rendering the view and updating three sha/byte pairs in `APPROVED_INPUTS` gives `RESULT GREEN`.
  - The `_refusals` docstring ("externally pinned LED-1 disposition guard") and the module's own comments call the manifest external; it is a constant in the same commit. The module docstring concedes this ("a caller trust boundary").
  - A door reading any future change to `APPROVED_INPUTS` must compare the decoded row dispositions, not the bytes.
- **A3. The checker's verdict can be rewritten through an unbound import. This change adds a second route, not a new kind.**
  - Experiment "sidefx" at HEAD: a counts lie, plus a filter on the checker's `check` installed from the body of `tools/ledger_disposition.py`, gives `RESULT GREEN` and `check_source: OK`.
  - The same attack at main through the unbound `packages/spine/tests/test_console_route_guard.py` (wrapping `_resolved`) also gives `RESULT GREEN` and `check_source: OK`, with the counts-only control refused.
  - By reading `run_shard` (not by experiment): a whole shard runs in one `python -m unittest` process, so any module in shard 4 has the same reach.
- **A4. The guard pins 25 source files and fails on unrelated edits.**
  - Experiment "stale": appending one line to `exchange/PRESUMED_RULINGS.md` gives `LED1 SOURCE_FORBIDDEN [PRESUMED]` and `RESULT RED`.
  - How often the pinned files move on main (`git rev-list --count a2eed0dfb -- <f>`): `ARCHITECTURE.md` 53, `verifier/EXPORT_FORMAT.md` 16, `exchange/PRESUMED_RULINGS.md` 9 (4 since 2026-09-25), `GROUNDWORK.md` 61, `FORKS.md` 22.
  - Each such edit will turn the oracle red until roughly 13.5 MB of artifacts and the manifest are re-pinned. That is the A2 route, so routine re-pins can hide a state change inside a multi-megabyte diff. Nothing is weakened; this is an availability and review-load cost.
- **A5. What LED-1 constrains in the ledger is narrow.**
  - Experiment "cell": setting the empty evidence cell of RED row `AC-9` to `exchange/MERGED_FLOORS_PROPOSAL.md` gives `RESULT GREEN`.
  - LED-1 compares only id order, capability digest and state. The class, mechanism, witness, floor and evidence cells stay governed only by the incumbent rules, as before.
- **A6. Stale prose beside the trust constants.**
  - `tools/ledger_disposition.py:19-20`, above `APPROVED_INPUTS`: "Deliberately unbound. … None always refuses." That is false at this commit.
  - `test_capability_ledger.py:250-258`, the comments above `IDS` and `IDS_PINNED`: still say "the pinned 212 as the table stood at 7bd83e50", while the pin is now 320.
  - The checker's header and rule list do not mention the LED-1 guard.
- **A7. Landing readiness. Not a weakened check, but this head cannot land as it is.**
  - `check_landing` check 3 refuses it: the commit has no `Landing-Basis` trailer.
  - The register entry "LED operational checker binding — 2026-10-10" says "landing pending" and names its doors by off-repo `T/exchange/led-final-binding-20261009/…` paths. It declares no landing basis, its revert is "No automatic rollback is authorized" plus an off-repo inverse diff, and it says the records are "not yet committed" even though they are in this commit.
  - SR-1(c) needs "the landing, its basis, the three doors by report path, and the revert path".
  - `CHECKER_CHANGES.md` is not declared append-only through `Landing-Append-Only`, so check 2 does not guard it; it shows 0 deletions anyway.
- **A8. Brief citations.**
  - The quoted §4.10 sentence ("A bypass-vantage door enumerates…") is not in `exchange/THE_HANDOFF.md` at main or at HEAD: `git grep -i 'bypass.vantage'` finds no such line.
  - The checker lists rules 1–24, not 1–22.
- **A9. Platform behaviour fails closed.** `_read_fixed` requires every ancestor of the resolved repository root to be a real directory, and the artifacts are pinned by raw bytes. A CRLF or autocrlf checkout therefore fails RED, whereas the incumbent's A24 control tolerates CRLF. It never turns GREEN by mistake.

## Could not verify

- I ran no full oracle, `scripts/land.sh`, CI or Docker. The ledger module ran only in scratch copies on macOS with Python 3.14.3: 3 tests OK at both commits. The LED-1 guard alone ran on Python 3.12.14 on macOS with 0 refusals. I did not run it on CI's Ubuntu Python 3.12 with the app's dependencies installed.
- The shard placement (ledger in shard 4, stranger test in shard 1) comes from my own replication of `partition()` using source code and `ls-tree` sizes, not from running the runner.
- I did not open or verify the off-repo evidence the register entry names, the AI door's handling of the change, or GitHub branch protection.
- Whether the content of the baseline and map is right is outside the bypass charge, and I did not judge it.
- My own slips, all harmless and read-only:
  - I used `cd` in two command chains: one hash loop and one scratch-run subshell.
  - Once a pipe hid `grep`'s exit status; I re-ran it without the pipe and got exit 1.
  - My first runner used `python3 -I`, which dropped the user site-packages; I re-ran with `-E -P`.

SAFE
