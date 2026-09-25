# DOOR 4439 — item 1's follow-up (`87488c8b`) on `claude/item1-on-main-4427`

Checker: worker 4439, Claude Opus 5.5. I built none of this, spawned no agent and wrote only this file. Nothing
was written in the worktree. `git status --porcelain --ignored --untracked-files=all` gave the same 82 lines before
and after all my runs (`diff` printed nothing). Those 82 lines are 80 ignored `__pycache__` entries and the two
pre-existing report addenda. The sha256 of both addenda is also unchanged (`shasum -c` → `OK`, `OK`). Mutations and
probes ran on a `git archive 87488c8b packages db` copy in my scratchpad, never on tracked files. This is stricter
than the brief's edit-and-restore, and it honours "write nothing there". I opened no walled path. The maker was
spawned by the first door, which is a recorded process deviation; I judge only the bytes. Under ruling 89, only a
BEHAVIOUR or SECURITY finding blocks.

## 0. The tip

    $ git rev-parse HEAD                                 → 87488c8b10fdb1150e22ad3f65fddd716e6e0420
    $ git rev-parse origin/claude/item1-on-main-4427     → 87488c8b10fdb1150e22ad3f65fddd716e6e0420
    $ git rev-parse 87488c8b^                            → ec9fb0118958b0cfdf64e320fbd00b1f9c9b2bff
    $ git diff --numstat ec9fb011 87488c8b
    321 0  exchange/item1-on-main-2026-09-24/MAKER-REPORT-4434.md
    14  10 packages/spine/api/console_api.py
    260 6  packages/spine/tests/test_verification.py
    54  13 packages/spine/verification.py

Digests (sha256, first 16 hex characters), all matching the maker's §2: `3576271d439403a0` for verification,
`35ccec6f13f3b7f1` for console_api and `9e1e7388cb4c6ebc` for test_verification. `route/apply.py` is still
`37fda8fee22207f1`. The line counts are 403, 3182 and 1028. The `console_api.py` hunks are docstring-only
(`@@ -3126`, `@@ -3146`).

## 1. The two behaviour changes

### 1(a) `if found is None:` (verification.py:272). Every path traced.

The ratification read (`:254-258`) is unchanged: newest `claim.ratified`/`claim.reratified`, `LIMIT 1`, with no
`IS NOT NULL`.

| newest ratification row | path | result |
|---|---|---|
| has a leaf | `:272` false → `:310` false → `:319` false | attests `leaf_source: ratified` (RW green) |
| JSON null / key missing | `:272` false → `:310` **raises** | its own sentence ("newest ratification names no issue class…"). `LIMIT 1` means no older ratification is consulted, and the fallback is never entered. LEAFLESS (i) and (ii) are green. |
| `""` | same `:310` branch | my probe: `this card's newest ratification names no issue class, and a ratificati…` |
| whitespace or invisible only | `:310` false → map lookup `:337-348` | refused, "has no verification class" (not attested) |
| **no row** | fallback `:284-292`, `->> IS NOT NULL`, newest-first | leaf + run → `machine`; leaf + no run → A5 refusal; no leaf → pre-arc sentence `:319-335` |

**Could a legitimate card now be refused?** No. The only writer of either ratification word is
`ratify` → `commit_action(..., "operator_ratify", ...)` at `triage/ratify.py:335` (REFINEMENT at `model.py:759`).
Every raw `INSERT INTO spine.event_staging` outside tests names another literal or is `commit_action`'s own
(`apply.py:264`). `ratify.py:181-184` refuses an issue class with no visible character. That guard, and the
`"issue_class"` key, date from the file's creation: `git log -S'a blank one owns nobody' -- …/ratify.py` →
only `72b1f79d`, the commit that added the file. So no ratification row that production could ever write reaches
`:310`. Not a finding.

### 1(b) The A5 guard (`:285-286` select the run; `:300-308` refuse a null or empty run)

- **Call sites.** `grep "route_card("` outside tests finds exactly `worker.py:904` and `walk.py:133`. The eval
  runner `evals/tranche/run_tranche.py:504` goes through `understand_and_route`.
- **The walk always seals a run.** `walk.py:137` passes `issue_class_run=result["runs"]["u2"]`. The value comes
  from `runs.py:676` (`… RETURNING run_id`) and `runs.py:714` (`return str(run_id), output`), so it is never
  None or empty.
- **`_route_ratified` passes no run, but its cards are always ratified.** `worker.py:904-909` passes no run, so it
  defaults to None (`apply.py:289`). It selects only cards with `EXISTS` a ratification in `spine.events`
  (`worker.py:875-883`). The only production `INSERT INTO spine.events` is the fold (`store/fold.py:443`), which
  folds staging rows. There are **0** `DELETE`/`TRUNCATE` of `event_staging` outside tests (grep count `0`). So
  that ratification is in staging too, the first read answers, and the A5 branch is unreachable for these cards.
- **The elevated refusal branch** seals `issue_class_run` (`apply.py:351`). It holds the walk's real id, or None
  only on a ratified card, which is answered by the ratification. ELEVATED drives the elevated branch with a run
  and attests `machine`.
- **`override` seals neither key** (`apply.py:464-469`), so `IS NOT NULL` skips it. My probe drove
  excepted → override → attest and got `RoutingException condition.security_hardware machine`. The A5 guard does
  not refuse the production override road.
- **History.** `git log --all -G'"issue_class"' -- packages/spine/route/apply.py` returns only `ec9fb011`, which
  added both keys together. No committed code ever sealed a leaf without the run key.

**Conclusion.** No production path seals a routed leaf with a null run on a card without a ratification row.
The guard refuses nothing that F-010 (A) meant to attest. Not a finding.

## 2. Witnesses and mutations (re-driven on the scratchpad copy; `-k`; restore digest checked)

Control: the unmutated copy with `-k LEAFLESS -k NO_RUN -k RE_ROUTED` gave `Ran 3 tests … OK`.

| mutant | witness | verbatim result | maker's claim |
|---|---|---|---|
| M1: `if found is None or not found[0]:` | LEAFLESS | `FAILED (failures=2)`: (i) `ValueError not raised : a leafless ratification was read past`; (ii) `'newest ratification names no issue class' not found in "the map verifies 'access.entrance' by 'reporter_ride_back'; … WEAKENING …"` | held, exactly |
| M2: `IS NOT NULL` on the ratification read | LEAFLESS | `FAILED (failures=2)`, both `ValueError not raised` | held |
| M3: A5 guard → `if False:` | NO_RUN | `FAILED (failures=1)` `ValueError not raised : a routed leaf no seal attributes was attested as the machine's` | held |
| M4: a third source reads the card's u2 `ai_runs` leaf | PRE_ARC | `FAILED (failures=1)` `ValueError not raised : a card routed before the seal existed was attested on a guess` | held |
| M5: fallback `ASC` | RE_ROUTED | `FAILED (failures=1)` `('access.entrance', 'reporter_ride_back') != ('access.vertical_transport', 'affected_sample')` | held, exactly |
| MX (mine): the `:310` branch removed, `:272` kept | LEAFLESS | `FAILED (failures=2)`: the pre-arc "neither…" sentence was raised. The "own sentence" requirement is therefore witnessed. | n/a |

After each run the driver printed `restored packages/spine/verification.py 3576271d439403a0 (was 3576271d439403a0)`.
I did not re-drive M6–M8; my reading of the code agrees with the maker's table.

**Nothing was weakened.**

- The only removed test lines are 2 lines of docstring item 4, the old `def` name, 2 lines of the H4 comment, and
  PA's docstring closer (`git diff … | grep '^-'`).
- Tests went 14 → 19 and `self.assert` calls 79 → 96.
- The only "skip" match is the docstring word at `:35`.
- PA (`:712`) only gains lines: the u2 run is seeded through the real `record_step`, with a floor leaf, and
  asserted present (`:744-755`). M4 shows it now bites.

**A7 rename.** The function body is byte-identical to its parent (`diff` → `A7 renamed test: body byte-identical`).
The test drives `unknown` plus a card with no ratification and no routing seal, so "NO_LEAF" is the truer name.
Since F-010 (A), an unratified card with a routed leaf attests (MR). No gate or pin names the old test
(`evals/check_pins.py`, `statespec_shards.py`, `run_evals.py` and the workflows all return nothing).

## 3. Security and tenancy

- **SQL.** `verification.py` has the same statement count before and after: `cur.execute(` 6 → 6, `INSERT` 1 → 1
  (the pre-existing `class_selected`), `UPDATE`/`DELETE` 0, `FROM spine.ai_runs` 0. The only SQL change is one
  more projected column in the fallback SELECT. It keeps the same `tenant_id = %s AND card_id = %s` predicate, is
  still parameterized, and runs on the same cursor after `assert_session_tenant` (`:216`) and the `FOR UPDATE`
  lock (`:218-220`). No new write path, route, grant or connection.
- **Fixtures.** The added lines contain no `@`, no URL and no run of 7+ digits (grep → nothing). The only
  person-shaped fixtures the new tests use are pre-existing: the operator handle at `:94`, and the reporter
  fixtures at `:229`, `:434` and `:673` (the same count on the parent). ELEVATED's added report row carries no
  reporter reference. The asset and leaf ids are 0032/0005 seeds.
- **Refusal sentences.** The A2 sentence (`:311-318`) interpolates nothing. The A5 sentence (`:301-308`)
  interpolates only the leaf (`found[0]!r`): no run id, actor or scope. Both reach the operator as `409 str(e)`
  (`console_api.py:3181-3182`), exactly as the pre-existing map and weakening refusals already do with the leaf
  (`:343`, `:375`). ELEVATED asserts that no seat of the shielded refusal's presumed scope appears in either
  `verification.*` seal.

## 4. Tests (Python 3.14.3, psycopg 3.3.4, from the worktree root, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4439`, in order)

    $ docker ps -a --filter name=spine-intake-test-pg-4439      → header only (before)
    test_route         Ran 29 tests in 46.032s   OK   rc=0   (29 "... ok")
    test_walk_front    Ran 5 tests in 15.837s    OK   rc=0
    test_verification  Ran 19 tests in 16.367s   OK   rc=0   (19 named ok, incl. the five new and the renamed)
    test_living_loop   Ran 18 tests in 23.799s   OK   rc=0   (18 ok markers; 0 FAIL/ERROR/skipped; ResourceWarnings only)
    $ docker ps -a --filter name=spine-intake-test-pg-4439      → header only

Each module's own `tearDownClass` removed the container, so `docker rm -f -v` was not needed and was not run. The
same was true after the mutation and probe runs. I touched no other container. The expected counts 29 / 5 / 19 / 18
all reproduced.

## 5. The maker's claims

**Held:**

- The tip and the parent.
- Numstats, line counts and digests (§2), and that `apply.py` is untouched.
- The 4 paths are outside `SEALED` (`tools/session.py:108-121`), and none is under `db/`.
- Every cited line number I checked: `verification.py` `:123-130`, `:196-199`, `:266-272`, `:285-286`, `:293-309`,
  `:310-318`, `:353-362`; `test_verification.py` `:483`, `:557-560`, `:596`, `:712`, `:744-755`, `:810`, `:872`,
  `:899`, `:953`, `:990`; `worker.py:875-883`; `ratify.py:181-184`; `3_Engineering.md:515` (the attribution rule).
- `reopen_verdict_error` has no performer outside tests: grep finds it only at `model.py:342`, `model.py:769` and
  the `worker.py:818` comment.
- M1–M5 as tabled, and the 29/5/19/18 runs.
- "A8 fixed": the one added founder-attribution line (`:354-356`) cites `FORKS.md` F-010's Recommendation and
  Ruling. The Ruling says "Chosen as the first recommendation" (`FORKS.md:529-530`).

**Did not hold (trivial; no code consequence):**

- The report says "The same door re-checks it" (line 9) and "door 4428 re-checks" (§4). An independent door, 4439,
  re-checked it.
- The commit message files the A2 and A5 witnesses under "A4 and A6: five new witnesses". The report's §2 counts
  them correctly.

**Not verifiable by me:**

- The brief's wording, which the maker says contradicted itself on A2. The build matches the orchestrator's
  reading given to me: a ratification ROW stops the fallback.
- M6–M8, which I read but did not re-drive.

## BLOCKING (behaviour or security)

none

## Advisory

- **A-1. Ambiguous doc wording.** `console_api.py:3129-3130` says "…the newest ratification's, or, only when it
  carries none, the newest routing seal's". "It" can be read as the ratification. That reading describes the
  pre-A2 behaviour this commit removed. The refusal list at `:3151-3155` disambiguates. Suggested wording: "only
  when the card carries no ratification".
- **A-2. An empty-string routed leaf.** `""` is not null, so the fallback's `->> IS NOT NULL` admits it, while it
  skips a JSON null. My probe staged a newest `route.resolved` with `"issue_class": ""` and a run. It is refused
  by the pre-arc sentence, which claims the card "was routed before routing sealed the leaf"
  (probe: `says 'routed before routing sealed': True`), and it hides the real leaf one row behind. This is
  unreachable: `route_card` is handed only U2's release leaf or a visible ratified one. If hardened, use
  `NULLIF(payload->>'issue_class','') IS NOT NULL` and add a witness.
- **A-3. A5 sentence wording.** It says "its newest routing seal names the leaf". The row is the newest
  *leaf-bearing* seal, and a newer leafless `manual_route` seal may stand in front of it. Unreachable in
  production; wording only.
- **A-4. What "read off the seal" means.** It means a run is *present* in the seal. The act does not resolve that
  run in `ai_runs`, and should not, since the ruling says attestation does not read that table. So a seal naming
  a nonexistent run would read `machine`. This is true at this tip because the only caller that passes a run hands
  over the `RETURNING` id. Carry it to the future backfill arc, where the run is what makes the backfill provable.
- **A-5. One shape unwitnessed.** LEAFLESS pins the JSON-null leaf only. The `""` leaf takes the same `:310`
  branch (my probe) but has no committed witness. Optional.
- **A-6. Carried from door 4428, still open by design:**
  - A3: there is no `leaf_seq` pointer in `class_selected`, and the headline's wording for the machine case is the
    founder's.
  - A9: the trailer's `exchange/RULINGS_2026-09-24.md` is on a work branch, not on `main`.

## What I could not verify

- A Python 3.12 run (CI's pinned interpreter).
- M6, M7 and M8, which I did not re-drive.
- The maker's brief.
- Live data. Whether any deployed database holds a leafless ratification, or a null-run routing seal without a
  ratification, is unmeasured. Repo history shows no committed writer could make either.
- The full closure or oracle, and `test_fictional_register.py`, which are out of mandate.
- The live database's role posture, which this commit does not change.

SAFE
