# Door 4489: U2i — the confession refusal counts instead of naming, and the act refuses a blank ref

Checker: worker 4489, Claude Opus 5.5. I built none of this. I spawned no agents and delegated nothing. This is a report only. Under ruling 89, only a BEHAVIOUR or SECURITY finding blocks; everything else is advisory.

## Tip pinned

- **Branch.** `claude/u2i-count-not-refs-4485` at `358e1f267826ca7f97b344fc3a601e830df192ce`.
  - `git rev-list --count a2acd700..358e1f26` = 1.
  - Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/u2i-4485`.
- **`git diff --numstat a2acd700 358e1f26` matches the brief:**
  - `console_api.py` 13/6
  - `notify/confession.py` 2/1
  - `notify/correction.py` 7/5
  - `test_confession.py` 27/9
  - `test_console_text_boundary.py` 130/0
- **I only read the maker's worktree.** Every run used `PYTHONDONTWRITEBYTECODE=1`. Before the first run and after the last:
  - HEAD was `358e1f26`;
  - `git status --porcelain` was empty;
  - `git status --porcelain --ignored` matched the first snapshot (20 existing `__pycache__/` entries).
- **Evidence** is in `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/door4489/`:
  - `probe_u2i.py`, with its outputs `probe_tip.txt`, `probe_base.txt` and `probe_combined.txt`;
  - `docstring_diff.py`, `sabotage.py`, `run_sabotage.sh` and `run_modules.sh`;
  - `runs/{tip,tip-extra,sab,land}/`, `land-staged-numstat.txt` and `maker-*.txt`.
- **Markers.**
  - Each ref is `member-<14 random ASCII letters>@example.edu`: door-made, fictional, and new on every run.
  - No marker or ref is printed in any kept file or in this report. Output is redacted to `<MARK>`.

## Verdict in one paragraph

- **The echo is gone.** I drove it through both routes with my own markers:
  - One, two or three ghosts beside a real member get a 409 that starts with the right count.
  - A ghost named twice counts as 1.
  - No 6-character piece of any ref appears in the body, the headers, or any log record. Logs were captured at DEBUG on the root and every logger, plus stderr and stdout, around both POSTs.
  - On U2h the same probe finds 9 pieces per ghost and the whole ref in the body.
- **The act refuses a blank ref among named ones.** Six kinds of blank, a blank first, a blank alone and a `None` each get the act's fixed sentence and stage nothing. On U2h the act admits them and stages the row.
- **The positive control is unchanged:** 200, and the confession is sealed.
- **The retired witnesses bite.** Sabotages 1 and 2 go red where the maker said, and so do two more of my own.
- **Tests.** All 10 modules are green.
- **Landing.** The unit lands on `origin/main` with U2h and U11h without conflict, and it is green there.
- **The two remaining silent drops (C1a, C1c)** cannot be reached with a blank ref from any route after this unit.

**No BLOCKING finding.**

## Item 1: Behaviour

**Probe.** Command: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4489 python3 door4489/probe_u2i.py <root> <label>`. It uses container `spine-intake-test-pg-4489` on port 9990 and removes it at the end.

Each case:
1. takes a fresh card to an approved notice (`assess_and_draft` + `record_approval`) and folds it;
2. POSTs `/corrections` with the harmed list, then folds;
3. POSTs `/confessions` with an expiry two days ahead.

Around both POSTs, the probe captures:
- the body and every header;
- every log record, with the root and every existing logger at DEBUG and the handler also on non-propagating loggers;
- stderr and stdout.

It also records a `_conn` spy, and counts `WHERE tenant_id = %s` in `impact_snapshots`, `event_staging`, `events`, `notices`, `approvals` and `outbox` before and after.

### The confession refusal

Verbatim from `probe_tip.txt`:

```
[tip] 1 ghost(s) beside 1 real member: corrections 200 (frags in body/headers/logs=0, payload staged exactly as sent=True, log lines=24) -> confessions 409 frags in body/headers/logs=0 whole refs in body=0 log lines=24 route_conn_opened=True | detail starts with '1 of the named harmed members': True | delta={}
[tip]    detail[:150]="1 of the named harmed members cannot be resolved to a membership in this tenant: a confession's Recipients are built from REAL membership evidence, so"
[tip] CONTROL: 2 real members, no ghost: corrections 200 (frags in body/headers/logs=0, …) -> confessions 200 frags in body/headers/logs=0 whole refs in body=0 … | delta={'impact_snapshots': 1, 'event_staging': 3, 'notices': 1, 'approvals': 1, 'outbox': 1}
```

The other cases, in the same form:

| Case | Status | Pieces found | Count as stated | Change in counts |
|---|---|---|---|---|
| 2 ghosts beside 1 real member | 409 | 0 | `2 of the named harmed members`: True | `{}` |
| 3 ghosts beside 1 real member | 409 | 0 | `3 of …`: True | `{}` |
| 1 ghost named twice beside 1 real member | 409 | 0 | `1 of …`: True | `{}` |
| 2 ghosts and no real member | 409 | 0 | `2 of …`: True | `{}` |

- **Every refused confession writes nothing.** The change in counts is `{}` in every case: no snapshot, notice, approval, outbox row, event or staged row.
- **The base shows the probe can see an echo.** On U2h, in a scratch worktree at `a2acd700`, the same probe gives:

  ```
  [base] 1 ghost(s) beside 1 real member: … -> confessions 409 frags in body/headers/logs=9 whole refs in body=1 … | detail starts with '1 of the named harmed members': False | delta={}
  [base]    detail[:150]="harmed members ['member-<MARK>@example.edu'] have no resolvable membership in this tenant: …"
  ```

  With 2 ghosts it finds `frags=18 whole refs in body=2`; with 3, `frags=27 whole refs in body=3`.
- **Code.**
  - `notify/confession.py:168–177` interpolates only `len(unresolvable)`.
  - The confession route passes the text through unchanged: `console_api.py:2623`, `detail=str(e)`.
  - An AST map of every `raise` that interpolates in `confession.py` finds no other refusal carrying a harmed or member ref. The others carry ids, literals, `urgency`, `expiry`, notice states, or the sealed actor on the machine-authored arm.

### A blank ref among named ones: the route and the act

The probe put each blank beside a real member's ref: `""`, `"   "`, U+200B, U+FEFF, U+3000 and TAB. Verbatim, tip:

```
[tip] route, blank among named [empty]: 422 frags=0 route_conn_opened=False delta={} detail=[{"type": "string_too_short", "loc": ["body"], "msg": "Invalid input."}]
[tip] act, blank among named [empty]: ValueError value-free=True text='harmed_recipients were named but a ref among them is empty — a confession must know who it is owed to' | delta={}
[tip] act, None among named: ValueError: 'harmed_recipients were named but a ref among them is empty — a confession must know who it' | delta={}
[tip] act CONTROL, clean list: harm_correction=True (expected True) | delta={'event_staging': 1}
[tip] act CONTROL, empty list: harm_correction=False (expected False) | delta={'event_staging': 1}
[tip] act CONTROL, None: harm_correction=False (expected False) | delta={'event_staging': 1}
```

- **The other five blanks.** Through the route, each gets a 422 carrying the rule's words; the connection is not opened and the counts do not change. Through the act, each gets the same value-free `ValueError`, and `delta={}` covers `event_staging`, `impact_snapshots` and `events`.
- **Blank first, blank alone.** Both are refused, with `delta={}`.
- **The base.** Every act case with a blank among named ones answers `ADMITTED (no refusal) | delta={'event_staging': 1}`. That is the silent filter.
- **Code.** `notify/correction.py:76–86` is `harmed = list(harmed_recipients or [])`, then `if not all(map(has_visible_character, harmed))`, then the fixed sentence.
  - The check sits inside `with conn.transaction()`, after the two existence reads and before the only INSERT (`:95–98`).
  - `[]` and `None` are still a routine correction: `all([])` is true, and the function returns `bool(harmed)`.

### Do the retired witnesses' new assertions bite?

Yes. See item 3: S1 reddens both witnesses at "the refusal names a ref", and S4 reddens both at their count assertion.

### The two remaining silent drops

- **C1a** is `confession.py:99–100`, inside `mint_correction_audience`.
  - Its only production caller is `_authorize_under_the_lease` at `:1248`, which passes the list C1c has already filtered.
  - `grep -rn mint_correction_audience packages`, excluding tests, finds only the definition, docstrings and `:1248`.
- **C1c** is `confession.py:1145–1146`. It filters the SEALED payload.
  - Its only production path is `console_api.py:2618` → `authorize_confession_send` → `_authorize_under_the_lease`.
  - **The payload has one writer, `issue_correction`** (`correction.py:95–98`):
    - the generic `VALUES (%s, %s, %s, %s)` writers (escalation, paging, send, lifecycle, pipeline, runs, route/apply, assign/store, workorder/store) stage their own literals;
    - no statespec action refines to `correction.issued` (a `REFINEMENT` scan returns `{}`).
- **After this unit, no route can bring a blank ref to either drop.**
  - The model admits only `[!-~]{1,64}`, and every character in that range is visible (door 4479's exhaustive proof).
  - The act now refuses a blank as well.
  - **Not a finding.** Advisory A4 records one nuance about legacy rows.

**Item 1 result: holds. No BEHAVIOUR or SECURITY finding.**

## Item 2: Records hygiene

- **The route docstring.** `docstring_diff.py` takes the AST docstring of `console_issue_correction` at U2g, U2h and U2i and normalises the whitespace.
  - U2h's text, with only `2026-09-24 ` inserted into its mark, survives whole in U2i. The date matches U2h's commit (`a2acd700`, 2026-09-24 14:11 +0530).
  - The only other differences are two insertions:
    - `~~because a caller who named harmed people and handed empty strings must never silently declass a harm_correction to a routine one~~ — RETIRED 2026-09-24 (U2h, door 4472 A4) … struck here rather than paraphrased (U2i, door 4479 A4);`
    - `~~and the blank-reason and empty-harmed arms are refused above~~ — RETIRED 2026-09-24 (U2h, door 4472 A4) … struck here rather than rewritten (U2i, door 4479 A4).`
  - Both struck clauses are U2g's words verbatim (`verbatim in U2g: True`), and each sits beneath the text that replaced it.
  - The rest of `console_api.py` is untouched: the module's AST, with that one docstring set aside, is identical at `a2acd700` and `358e1f26` (`True`).
- **test_confession.py.** There are two strikes, at `:287–292` and `:3015–3027`.
  - Each `# ~~…~~` block equals the removed U2h lines, `# `-prefixed: 3 lines in the first; 9 in the second, whose 3 enclosed `# POSITIVE CONTROL` comment lines are unchanged.
  - Each is followed by `— RETIRED 2026-09-24 (U2i, door 4479 A1)`.
- **test_console_text_boundary.py:26.** The stale "the one rule" sentence is kept, with a dated note beneath it.
- **correction.py:78–83.** The existing comment is kept, and three dated lines are added under it.
- **Every removed line is accounted for.** There are 21. Each is either a record line re-wrapped or struck as above, or code: the sentence, the filter, the old refusal text, and the three assertions.
- **Marks.** `git diff a2acd700 358e1f26 | grep -E '^[+-]' | grep -v '^+++\|^---' | grep -c '⌁\|⚑'` → `0`. Per-file counts are equal on base and tip: `console_api.py` 5/5, the others 0/0.
- **Fixtures.**
  - The only emails in added lines are the templates `member-{m}@example.edu` and `member-{mark}@example.edu`.
  - The only digit runs are dates (`2026-08-10`, `2026-09-24`); nothing is phone-shaped.
  - `dean-rivera`, `ops-lead` and `sis.housing` already exist on the base in the tests. `Door Hall`, `space-u2i-1` and `u2i-graph/v1` are new synthetic labels.

**Item 2 result: holds.**

## Item 3: Tests

These ran from the maker's worktree root with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4489`, one module per process, in the brief's order (`runs/tip/SUMMARY.txt`). Verbatim:

| Module | Ran | Result |
|---|---|---|
| test_tenancy_guard | `Ran 11 tests in 16.731s` | `OK` |
| test_suite_integrity | `Ran 6 tests in 24.107s` | `OK` |
| test_confession | `Ran 53 tests in 20.810s` | `OK` |
| test_correction | `Ran 7 tests in 15.796s` | `OK` |
| test_console_text_boundary | `Ran 8 tests in 16.727s` | `OK` |
| test_console | `Ran 55 tests in 16.337s` | `OK` |
| test_console_dispatch | `Ran 22 tests in 17.323s` | `OK` |
| test_reason_visible | `Ran 22 tests in 34.386s` | `OK` |
| test_full_loop_rehearsal | `Ran 1 test in 16.631s` | `OK` |
| test_living_loop | `Ran 18 tests in 25.276s` | `OK` |

- **Supplementary, on the tip:**
  - test_human_act_actor `Ran 10 tests in 16.546s` `OK`;
  - test_cascade_wire `Ran 12 tests in 16.197s` `OK`.
- **Clean logs.** `grep -E "skipped=|^ERROR:|^FAIL:"` over all 12 logs finds nothing.
- **Counts against door 4479's U2h run.** test_console_text_boundary goes from 6 to 8: the new A1 and A3. Every other module has the same count.

### Sabotages

These ran in a scratch worktree at `358e1f26` (see Deviations). Each was an exact-match edit, asserted to occur once, and was restored with `git checkout -- <path>`. `porcelain=[]` after every one.

| # | Sabotage | Result (verbatim) |
|---|---|---|
| S1 (brief) | U2h's quoting sentence restored in `confession.py` | test_confession `Ran 53 tests in 20.923s` / `FAILED (failures=2)`: `test_a_harmed_member_with_no_membership_FAILS_LOUD` and `test_C1as_refusal_names_a_twice_named_ghost_ONCE`, each at its new no-ref assertion (`Lists differ: ['corr-…'] != []`). test_console_text_boundary `Ran 8 tests in 16.834s` / `FAILED (failures=2)`: A1 `(ghosts=1)` and `(ghosts=2)` at the no-fragment assertion |
| S2 (brief) | U2h's silent filter restored in `correction.py` (`given = …`, the filter comprehension, `if given and not harmed:`) | test_console_text_boundary `Ran 8 tests in 16.762s` / `FAILED (failures=4)`: A3 `ValueError not raised` ×3 (`''`, `'   '`, `'​'`) and `6 != 3 : a refused correction was staged`. test_correction `Ran 7 tests in 15.345s` / `OK`: its all-blank witness refuses either way |
| S3 (the maker's third) | C1a's set un-deduped (`sorted({…})` → `sorted([…])`) | test_confession `Ran 53 tests in 20.598s` / `FAILED (failures=1)`: the twin-ghost witness, "the refusal's count is not the deduped set of the unresolvable" |
| S4 (mine) | the named set counted in place of the unresolvable (`len(unresolvable)` → `len(harmed)`) | test_confession `Ran 53 tests in 20.223s` / `FAILED (failures=2)`: both retired witnesses, at their count assertions. test_console_text_boundary `Ran 8 tests in 16.702s` / `FAILED (failures=2)`: A1 ghosts=1 and 2, "the refusal does not state the count" |

S1 shows the no-ref assertions bite. S4 shows the count assertions bite on their own, since under S4 no ref is named and only the count is wrong.

### Container

- **Four modules leave the container running.** test_correction, test_console_dispatch, test_lifecycle and test_cascade_wire never call `stop_db()` in `tearDownClass`. The next `start_db()` removes it first.
- **Final check.** `docker ps -a --filter name=spine-intake-test-pg-4489` showed `spine-intake-test-pg-4489 Up 30 seconds`, left by test_cascade_wire.
  - `docker rm -f -v spine-intake-test-pg-4489` exited 0.
  - The re-check was empty.
  - I touched no other container.

## Item 4: Landing

- **Fetch.** `git fetch origin` exited 0. `origin/main` was `829dc8decb48cb1638a69be0ed6db4b093f0ee66` before and after.
- **Neither U2h nor U11h is on main.**
  - `git merge-base --is-ancestor` says no for `a2acd700`, `8f821b5d` and `358e1f26`.
  - `git cherry origin/main a2acd700 2964a05c` → `+ a2acd700…`.
  - `git cherry origin/main 8f821b5d` → `-` for the four commits before it since the merge base (`687bbab8`, `2d6009a8`, `4cf9788f`, `92bed13b`: already on main as equivalent patches), `+ 8f821b5d…`.
  - So all three were picked.
- **The cherry-picks.** In a scratch worktree at `origin/main`, `git cherry-pick --no-commit` of:
  1. `a2acd700`: Auto-merging `console_api.py`, `store.py` and `test_console_dispatch.py`;
  2. `8f821b5d`: Auto-merging `console_api.py` and `test_lifecycle.py`;
  3. `358e1f26`: Auto-merging `console_api.py`, `confession.py`, `correction.py` and `test_confession.py`.

  After each there were 0 unmerged paths, and there were 0 conflict markers. **No conflict.** Eleven files are staged (`land-staged-numstat.txt`).
- **The combined bytes.**
  - These are byte-identical to the tip (AST source segments): the whole of `console_issue_correction`, `mint_correction_audience` and `issue_correction`.
  - `test_console_text_boundary.py` is identical to the tip file.
  - `confession.py` carries U11h's off-span edits beside U2i's sentence (`:173`).
  - The confession route still answers 409 with `detail=str(e)`.
- **Tests on the combined bytes**, verbatim:
  - test_confession `Ran 53 tests in 20.693s` `OK`;
  - test_console_text_boundary `Ran 8 tests in 16.752s` `OK`;
  - supplementary: test_correction `Ran 7 tests in 15.624s` `OK`;
  - supplementary: test_lifecycle (U11h's witnesses) `Ran 31 tests in 17.210s` `OK`.
- **The probe on the combined bytes** matches the tip line for line, with one exception: in the control, `event_staging` changes by 4 instead of 3.
  - The extra row comes from main's protect-track work, `c33ea6b2` and `58181190`, which already stages one more event on the confession path.
  - It is unrelated to U2i.
- **Cleanup.** The three scratch worktrees (tip, base, land) were removed. `git worktree list | grep -c door4489` → 0.

## Item 5: The maker's claims

| Claim | Result |
|---|---|
| `confession.py` +2/−1: the sentence names the count and no ref | **Holds.** Tip: 0 pieces; the count is right for 1, 2 and 3 ghosts, and a twin counts as 1. Base: 9 pieces per ghost |
| `correction.py` +7/−5: refuses a blank ref among named ones (`""`, whitespace, zero-width), value-free, instead of dropping it | **Holds.** Six blank kinds, blank first, blank alone and `None` are refused, with `delta={}`. The base admits and stages |
| `console_api.py` +13/−6: docstring only; the retire mark dated; two struck clauses beneath | **Holds.** The AST is identical apart from that docstring. U2h's text is kept with the date, and both strikes are U2g's words verbatim |
| test_confession +27/−9: two witnesses struck in the dated retire form, now asserting no ref and the count | **Holds.** The strikes are verbatim. S1 bites the no-ref assertions; S4 bites the count assertions |
| test_console_text_boundary +130: A1 through both routes (1 ghost → 409, no piece, "1 of…"; 2 → 2; control → 200); A3 direct-call witnesses with a clean-list control; the header's dated note | **Holds.** One nuance: A1 captures logs only around the confession POST (A3 below). My probe measured both POSTs |
| "ten modules OK" | **Holds** (the table in item 3) |
| Three sabotages red as described | **Holds.** S1 reddens the no-piece and no-ref assertions. S2 gives three "not raised" and "a refused correction was staged". S3 reddens the twin-ghost witness |
| Outside the unit: C1a ≈:99 and C1c ≈:1143 still drop silently, reachable only by a hand-made staging row or a direct call | **Holds** for route input and for every row written since 2026-08-19. C1c is at `:1145–1146`. The nuance about earlier rows is A4 |
| `test_correction.tearDownClass` never calls `stop_db()` (pre-existing) | **Holds**, and it is not alone (A5) |

## BLOCKING findings

none.

## Advisory

1. **A1. The retire note's reason is narrower than it reads.** `test_confession.py:290–292` says "the operator has their own input in front of them". That is true only when the seat that confesses is the seat that typed the correction.
   - The confession route lets another seat confess (`console_api.py` route docstring: **flagged §11-A39**).
   - The ledger withholds payload values: "THE PAYLOAD'S KEYS TRAVEL; ITS VALUES DO NOT" (`console/ledger.py:57–62`).
   - So that seat learns a count and cannot see which ref failed.

   Door 4479 left the choice between a count and a position to the orchestrator. A value-free position ("the 2nd named ref") remains the middle option. This is documentation and product, not a defect.
2. **A2. A test name no longer fits.** `test_C1as_refusal_names_a_twice_named_ghost_ONCE` now names no one; it counts the ghost once. Cosmetic.
3. **A3. A1 captures logs around the confession POST only.** The corrections POST carries the same refs. My probe covered it and found 0 pieces. Widening the capture is optional.
4. **A4. Legacy rows and C1c.**
   - Between 2026-08-13 (`b6f7a37a`, when the route was born) and 2026-08-19 (`49a422f9`), the route (`named = [h for h in … if h.strip()]`) and the act (`(h or "").strip()`) both kept a lone U+200B.
   - A correction sealed in that window could carry one, and C1c now drops it silently.
   - No route can create such a row now.
   - Optional: C1c could refuse a blank ref in a sealed payload, the act's own law, rather than filter it. That would block confessing such a correction until a new one is sealed, so it is the orchestrator's call.
5. **A5. Four modules leave their container running.** test_correction (disclosed), test_console_dispatch, test_lifecycle and test_cascade_wire have no `stop_db()` in `tearDownClass`. This is pre-existing and outside the unit. A hand run leaves one container behind until the next `start_db()`.

## Could not verify

- **Logs.** No uvicorn process was run. "Logs" means the in-process records at DEBUG on the root and every logger, plus stderr and stdout. A server access log was not measured; it would carry the path, not the body.
- **Legacy data.** I could not check whether any live tenant holds a correction sealed between 2026-08-13 and 2026-08-19 with an invisible ref (A4).
- **The maker's sabotages.** The maker described them but did not publish the edits. I drove my own versions of all three, plus S4.

## Deviations from the brief

1. **Where the sabotages ran.** They ran in a scratch worktree at `358e1f26`, not "in place" in the maker's worktree, which the brief marks read-only. Restoration and the porcelain checks were done there. The maker's worktree is unchanged (see Tip pinned).
2. **The fetch.** `git fetch origin` ran under item 4's explicit "fetch first", despite the general "No network" wall. It is read-only, and `origin/main` did not move.
3. **One marker was printed.** My first probe run hit a fixture bug: a duplicate membership insert. Its unredacted psycopg traceback printed one of my door-made, random, fictional refs to this session's tool output.
   - It is not in any kept file or in this report.
   - I fixed the probe (`ON CONFLICT DO NOTHING`, and a redacted traceback), re-ran it, and overwrote the output file.
4. **Grep scope.** Some early greps ran over `packages tools evals crucible scripts db web docs` rather than `packages/` alone.
   - A names-only `find` shows no walled path under any of them: no `sheets`, `founder-lane`, `sealed-lane`, `*DOSSIER*`, `ANSWERS*` or `.env*`.
   - So no walled file was read.
5. **Extra runs.** Beyond the brief I ran:
   - two supplementary modules on the tip and two on the combined bytes;
   - sabotages S3 and S4;
   - the probe on the base and on the combined bytes.

## Cost

- **Agents.** One agent, this one. I spawned none and delegated nothing.
- **Context.** About 225k tokens.
- **Test-module processes: 23.**
  - 12 on the tip: 10 required, 2 supplementary;
  - 7 under sabotage;
  - 4 on the combined bytes.
- **Probe runs: 4.** One failed on the fixture bug; then the tip, the base and the combined bytes.
- **Wall time.** About 40 minutes.

SAFE
