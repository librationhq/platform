*Saved by the orchestrator from bypass door 4722 (the ride-back pair; ruling 123 on the journey-1 re-binding)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# BYPASS DOOR 4722: the ride-back pair (U-RP by maker 4718, U-CU by maker 4721) at `6d4a0260`

## Basis
- **What I judged.** Branch `claude/gh-ride-back-windows-end-4721` is at `6d4a02602ae22eab89decebf29dc8a3e8dd9a2f2`, tree `0a3a8134…`, verified with `rev-parse`. It sits on the witness tip `923b9b40` (tree `f05e9716…`). `git log 923b9b40..6d4a0260` lists eight commits:
  - U-RP: `4cf8e55d`, `dacd962f`, `4ca3790f`, `411ceb32`, `f35b8ad4`;
  - U-CU: `2dedd20d`, `f6d8f6b5`, `6d4a0260`.
- **Where I ran.** My own detached worktree `S/4722/wt`, made from W2's object store with the brief's command and moved only by `checkout --detach`. It is now removed. S = the session scratchpad.
  - Worker 4722, container `spine-intake-test-pg-4722` only, runs sequential.
  - Every run was `python3 -B -m unittest -v` with cwd set to the worktree by `S/4722/run.py`. Logs are in `S/4722/runs/`.
- **What I read.**
  - Plan v3 and Errata 1 rev 2.
  - Maker 4718's REPORT and REPORT-r2, maker 4721's REPORT, maker 4696's REPORT-r3.
  - Rulings 123 and 134–137, PR-169 and PR-171, and THE_HANDOFF §8, all from C at `58cbf84f`, read 11:49 IST.
  - Register entries 1–16 at **`origin/main` `f42d6527`**. W2's local `main` ref (`cc207fd5`) is stale and holds entry 1 only.
  - `exchange/TESTING_DOCTRINE.md` at the tip.
  - Door 4720's `REPORT.md` and `U-CU-REPORT.md`. They were filed after my first read (C at `b115bd97` when I looked at 12:36 IST). I read their headings, §7 and verdict lines: **SAFE** (U-RP), **SAFE** (U-CU).
- **Effort.** Run at extra-high, as my definition pins it; the founder asked for high.
- **No harness refusal occurred.**

## The checks, before and after

"Before" is `923b9b40` and "after" is `6d4a0260`. "Cross" means the base's test file run over the tip's tree.

| Instrument | Before → after | How I re-measured it | Does the move admit anything beyond the pair? |
|---|---|---|---|
| `test_migrations` ENABLE ALWAYS | 104 → 106 | The test's own `strip_comments` and regex over each commit's corpus (`anchors.py`): 127 files give 104; 128 files give 106; 0128 alone gives 2. Cross: `106 != 104`. Base 10 OK, tip 10 OK. | No. The only migration in the diff is 0128. |
| `test_migrations` ENABLE RLS | 63 → 64 | Same method; 0128 alone gives 1. | No. |
| `test_tenant_coherence` governed FKs | 50 → 53 | Cross: `53 != 50`. Base 6 OK, tip 6 OK. 0128 declares three composite FKs (to cards, reports, approvals); tenant_id→tenants is not counted. | No. |
| `test_tenant_coherence` RI triggers | 440 → 456 | Cross: `456 != 440`. 0128's four FKs × 4 = 16. | No. |
| `test_access_matrix` surfaces | 84 → 85 | Cross: `85 != 84`. Base 6 OK, tip 6 OK. One table. | No. |
| `test_human_act_actor` | `HUMAN_ACTOR_SITES` 17 → 18; `_HUMAN_ACT_PAYLOADS` 23 → 24; the by-name tuple goes from 2 words to 3 | Cross: tooth two FAILs (`ride_back.py` is unclassified), and tooth one ERRORs with `KeyError: 'verification.negative'`. So both entries are forced. Tip 10 OK. The AST count of `"human"` in `ride_back.py` is 1, which the tip's pin enforces. | No. `fold.HUMAN_ACT_LITERALS` goes 23 → 24, which is a strengthening. |
| `test_statespec` | N4 comes from the witness branch (`327fb6f0`, numstat 59/0); the pair does not touch this file. The generated table goes from 45 to 46 actions and from 29492 to 30036 transitions; states stay 7144. | Base: N4 FAILs and the rest pass (34 run). Tip: 34 OK. | No. |
| Model | +1 edge, `resolve_reopen`. The guard is `(ACTIVE, WORK_DONE)` and the effect is `resolve=IN_PROGRESS`, from the shared loop (`model.py:446–467`). `REFINEMENT` +1, `CLOSED_LITERALS` +1. | N4 drives every `(base, resolve)` pair. Its only product caller is `ride_back.answer` (grep over `commit_action(`). | No. |
| `test_journey_1_member_reports` `SESSIONLESS` | 22 → 23 entries (POSTs 7 → 8). This is a bound file, re-bound. | Base 1 OK, tip 1 OK. Reverting commit 5 alone reds it at the census on `'POST /n/{token}/{word}'`. | No. Exact set equality still refuses every other route. |
| Migration 0128 | Two ENABLE ALWAYS triggers on the table's own function `spine.ride_back_ask_moves`; the partial unique index `ride_back_asks_one_open`; ENABLE and FORCE RLS; the `tenant_isolation` policy | Read whole. | See A5. |
| `test_suite_integrity` | File unchanged | Tip 6 OK. My probe masked C1 by the same `locals().update` idiom and the collection guard went red, naming C1. | No. See the masking notes below. |
| `test_verification` | RideBack's bytes are unchanged (the pair's hunk is `@@ -3665,0 +3666,348`). Assert calls 371 → 413; test defs 43 → 47. | RideBack plus RideBackWindowsEnd at the tip: 27 OK in 162 s. | No. |

**Unchanged instruments, green at the tip** (my runs): `test_console_route_guard` 9, `test_console_lexicon` 17, `test_rls_probe` 5, `test_schema_immutability` 5, `test_archmap` 13, `test_notice_templates` 47.

**`test_assignment_words`**: FAILED (failures=1), on the canon leg only. That is red by construction until the §5.7 cell is enacted.

**Removed lines in every test diff of the pair.** The only removed lines are:
- pinned numbers and message prefixes in `test_access_matrix`, `test_migrations` and `test_tenant_coherence`;
- the by-name tuple's closing line and the docstring's close in `test_human_act_actor`.

Assert-call counts per module are unchanged, except `test_verification`, which went up. No assertion was removed or loosened.

**The masking in RideBackWindowsEnd.**
- It binds exactly RideBack's 23 `test_*` names to `None`, and each still runs under RideBack (the loader collects 20 + 23 + 4 = 47).
- Its database comes from the inherited `setUpClass → db_util.start_db()`; there is no override.
- The idiom holds on Python 3.12.14 in a minimal reproduction (`mask312.py`). The real module was collected on 3.14.3 only, because this machine's 3.12 has no psycopg.

## The enclosure and the token

**The synthetic-campus refusal, guard by guard:**
- **approve:** `_fictional` is the first read after `assert_session_tenant` (`ride_back.py:520`). W-ENCL witnesses it.
- **send:** `askable(at="send")` asks `not_fictional` first (`:234`). The wire is reached only when `ok` (`:601–627`).
- **housekeeping:** pass 4a asks `askable(at="withdraw")`, and pass 4b asks `receivable` (`:287–301`). NOT_SENT, RECOVER, LAPSE and COUNT do not read `synthetic`; they only end asks.
- **GET and POST:** `_LIVE_TOKEN` filters `t.synthetic` (`:797`), and `receivable` re-checks. W-TOK's flipped leg covers both.
- **`closable`:** reads **no** `synthetic` term, only the tenant (`:498–506`). This is consistent with plan v3 §1.8, with the errata, and with the module's own list of enclosure sites (`:37–40`). See A3.

**The token:**
- It is UUID-shaped before any read, by the `token: uuid.UUID` annotation. My probe at the tip: `POST /n/not-a-uuid/yes` gives 422 `uuid_parsing`.
- The word is checked before any read, in the route (`app.py`, → 404) and again first in `answer`.
- The first read is the unlocked, filtered SELECT. The card and ask locks come next, then `receivable`, then the full `askable(at="answer")` for a YES only.
- Every refusal is `HTTPException(404, "no such notice page")`. W-TOK compares status, body and headers byte for byte, and a UUID-shaped unknown token gives the same 404 in my probe.
- The exceptions: a non-UUID token gets 422 (disclosed in the route's docstring and in W-TOK), and a server error gets 500.

**The other promises:**
- **No ask without a named operator's approval.** The only `INSERT INTO spine.ride_back_asks` in product code is `approve` (`:551`). Its one caller is the console route behind `require_operator`, which takes the approver from the session (git grep).
- **No seal for "I can't tell".** The `unsure` branch returns after the `unsure_at` update, before any staging (`:881–886`).
- **The machine closes only what it should.** `closable` names only a lapsed newest ask on `('active','work_done','protect_complete')`. The C2 and C3 sabotages confirm it never closes a No or an open window.

## The sabotages

Each sabotage is one hunk, applied in my worktree, with the tree restored clean afterwards (porcelain 0). The target was RideBack plus RideBackWindowsEnd (27 tests) unless named.

| σ | Hunk | Result |
|---|---|---|
| **C2** (U-CU, mandatory; my hunk equals maker 4721's `C2.diff`) | `closable` also names a newest `answered`/`no` | **RED.** Only C2 fails, at `test_verification.py:3878`: `('closed_unverified', …) != ('active', 'work_done', 'protect_complete')`. 26 others ok. |
| **C3** (U-CU; equals 4721's `C3.diff`) | `closable`'s state set becomes `IN ('lapsed','sent')` | **RED.** Only C3 fails, at `:3920`, same shape. |
| **E1-AUTO** (ruling 136; maker 4718's hunk re-made) | `send_due` approves every work_done card as `worker.auto` | **RED.** E1 fails at `:1886`: `[('+15550161', …)] != []`, "the reporter was texted with no named operator's approval". W-TOK ERRORs as a knock-on: `UniqueViolation ride_back_asks_one_open` at the fixture insert `:1619`. |
| **D-ENCL-TENANT** (mine: the enclosure) | `closable`'s `WHERE c.tenant_id = %s` becomes `WHERE %s::uuid IS NOT NULL` | **GREEN, not caught.** Ride-back classes: 27 OK. `test_tenancy_guard`: 11 OK. Tooth two passes because the LATERAL's `a.tenant_id = c.tenant_id` matches its join-leg evidence regex, although that clause scopes nothing to the session. See A1. |
| **D-TOK-SHAPE** (mine: the token) | The answer route's `token: uuid.UUID` becomes `token: str` | **GREEN, not caught.** Ride-back classes: 27 OK. Journey 1: 1 OK. The probe shows the effect: `POST /n/not-a-uuid/yes` raised `psycopg.errors.InvalidTextRepresentation` at `ride_back.py:872` (`cur.execute(_LIVE_TOKEN, …)`), i.e. a 500 after reaching the first read. See A2. |

## Ruling 123, answered
NO

- **The one moved digest equals the file.** It is `ee9e7606…` → `ce73feed64633e2e8b9115df6b29b0b7917a70efd4af02f7c06720c14d1a9fc2`, which is the sha256 of `test_journey_1_member_reports.py` at `6d4a0260`. It is also byte-equal to its bytes at `f35b8ad4` (`diff --quiet` exit 0).
- **Nothing else in the contract moved.** The other 13 digests, `reviewed_base` (`ac26388c`), the 6 required ids, the key order and the file order are unchanged. Each of the 13 equals its file at the tip (`bound.py`).
- **`check_source()`, reproduced over roots assembled from git objects, with no tree edited (`c123.py`):**
  - tip contract over the tip's files → `PASS — 14 files, required_ids 6`;
  - `origin/main`'s contract over the tip's files → `REFUSED — source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`;
  - the base's contract over the tip's files → the same REFUSED;
  - the tip's contract with the base's journey-1 file → REFUSED on journey 1, so the new digest binds only the new bytes;
  - control, base contract over base files → PASS.
  - Note: main's contract also differs from the base's at `test_living_loop.py` (`04402b91…` on main, `2ad86c75…` at the base). That comes from the product line below the pair.
- **The refusal was recorded first.** The maker's log `S/4718/runs/tip/test_journey_1_member_reports.log` (mtime 08:38 IST) holds the `:512` refusal on `'POST /n/{token}/{word}'`. Commit 5 is 10:48:57 IST. I reproduced it: `git revert --no-commit f35b8ad4` gives journey 1 FAILED on that route, and `check_source` PASSes.
- **No other line of the file changed.** Numstat is 7/0: six `#:` lines and one set entry. Assert calls 96 → 96.
- **The census note's answer is true of the route's bytes in substance.** The route takes a per-ask token and a word; it gives a holder of a member's ids nothing; it answers only a live ask on a fictional campus. It is imprecise in two places (A4): a non-UUID token gets 422, not the 404 bytes; and the success page also carries the seated safety line and the DRAFT mark.
- **Neither the replay nor journey 1 is weakened.** `tools/stranger.py` and `stranger_capture.py` are unchanged. Journey 1's exact-set pin still refuses any other route, and it probes no POST before or after.
- **Its ordinary door** is 4720: REPORT §7 reviewed the re-binding, and the verdict is SAFE.

## The landing bar

**What the register entries on `origin/main` were given for:**
- a changed checker's teeth, pins or allowances (1, 4, 5, 6, 7, 9, 10);
- a new instrument (3, 11, 12, 15, 16);
- deletions (8);
- **an anchor move (13: ALWAYS 62→67)**;
- **a bound-file re-binding (14, ruling 123)**;
- the founder's sealed act, recorded for completeness (2).

**What was expressly not entered:**
- test-fixture accommodations (the notes after 2 and after 13);
- migration amendments and added coverage, called "product and added coverage, not checker changes" (13).

**So precedent requires entries for:**
1. the journey-1 re-binding (maker 4718's draft in REPORT-r2 carries the five conditions);
2. the five anchor moves;
3. the `test_human_act_actor` census widening (the pinned-set precedent, 4 and 5);
4. W-NO's REPLACE (the errata's A4 draft; it is below this pair's base).

**Precedent does not require entries for:**
- the model edge and its generated table (product and generated);
- the two ENABLE ALWAYS triggers themselves (product guard objects; their count move is covered by item 2);
- N4 and C1–C4 (added coverage);
- DESIGN §11 and the lexicon (PR-118's precedent).

**Revert of each commit alone** (`revert1.py`: `git revert --no-commit`, run, abort):

| Commit | Applies alone? | What goes red |
|---|---|---|
| `4cf8e55d` | yes | The anchor modules go back to green. Measured red: `test_assignment_words` mirror leg; RideBackWindowsEnd 4 ERROR. RideBack not run. |
| `dacd962f` | yes | N4; `test_human_act_actor` tooth two; `test_assignment_words` mirror and canon legs; C2 ERROR. |
| `4ca3790f` | **CONFLICT** in `ride_back.py` | — |
| `411ceb32` | **CONFLICT** in `ARCHITECTURE_MAP.md` | — |
| `f35b8ad4` | yes | Journey 1 red; `check_source` PASS. |
| `2dedd20d` | yes | Nothing by reading (not run): the witnesses go and `closable` is left unwitnessed. |
| `f6d8f6b5` | yes | C1 and C4 at their tuples; `test_archmap`. |
| `6d4a0260` | yes | `test_archmap`. |

So the working revert path is the pair's whole range, newest first, which is what both makers' revert lines give.

**Digest line and doors:**
- The digest line is to come; its words are drafted in both register drafts.
- Two doors: 4720 SAFE on U-RP and SAFE on U-CU, and this one.

**The bar holds for what the pair must itself carry.** Still outstanding for the landing, each belonging to the hand, the founder or another agent:
- the register entries listed above;
- the founder's ratification and the hand's enactment of the §5.7 cell;
- the full oracle on the combined tip;
- the digest line.

## The bypass question, answered
NO

- **Every instrument the pair moves** was re-measured by its own rule at the base, at the tip and crosswise. Each move equals what 0128 or `ride_back.py` adds, and nothing more.
- **Nothing removed or loosened.** No assertion is removed or loosened, and no test was skipped: the only removed lines are pins and message fragments, and assert counts are unchanged or higher.
- **The masking hides nothing that should run.** The class-body `locals().update` masks only names that run under RideBack. `test_suite_integrity` still reds a masked witness that runs nowhere else (probe).
- **Unchanged instruments stay unchanged and green** (list above).
- **My two survivors are gaps, not changes by the pair.** D-ENCL-TENANT and D-TOK-SHAPE show missing witnesses; neither is a weakening, skip or bypass the pair introduces. The pair's bytes carry the tenant predicate and the UUID annotation. Both are advisory.

## BLOCKING
**None.**

## Advisory
- **A1. `closable`'s tenant predicate has no kept witness, and tooth two of `test_tenancy_guard` cannot see its loss.**
  - D-ENCL-TENANT stays green on both ride-back classes and on `test_tenancy_guard` (11 OK).
  - The reason is that `_SCOPING` accepts `\w+\.tenant_id = \w+\.tenant_id` (`test_tenancy_guard.py:199–210`). The LATERAL's correlation matches it, though it restricts nothing to the session's tenant.
  - The guard's own header says "on the shipped bypassing role such a statement reads/writes ACROSS campuses".
  - The gap is in the instrument and predates the pair. A two-tenant witness, or tightening tooth two, is the orchestrator's to dispatch.
- **A2. "The token is UUID-shaped before any read" (PR-135 A11) has no witness.**
  - The only enforcement is the FastAPI annotation. Under D-TOK-SHAPE a non-UUID token reaches `_LIVE_TOKEN` (`ride_back.py:872`) and 500s. The one UUID-shaped probe still got the 404 bytes; whether the 500 tells a link-holder anything about other asks was not probed.
  - W-TOK excludes non-UUID tokens on purpose (`:3239–3241`), so no kept test sends one.
- **A3. `closable` carries no `synthetic` term, and LAPSE (pass 3) runs before WITHDRAW (pass 4b).**
  - Read, not driven: on a campus flipped non-synthetic whose sent ask's window has also ended by the next beat, the ask lapses instead of being withdrawn `not_fictional`. The next proof beat then closes the card `closed_unverified` and seals `verification.unobtainable`.
  - No person is reached, and this matches the plan's §1.8 and the errata.
  - Also by reading: `receivable`'s synthetic term in pass 4b is unwitnessed, since no witness beats a flipped campus holding a sent ask; GET and POST are double-covered by `_LIVE_TOKEN`.
- **A4. The re-binding's words** (I concur with door 4720's A4).
  - The census note's two imprecisions are listed under Ruling 123.
  - The module docstring (`:68–74`) and the comment above `SESSIONLESS` (`:167–177`) still list the session-less POSTs without the new route.
  - These are words in a bound file, so any cure is another re-binding under ruling 123. They are not a weakening.
- **A5. 0128's `ride_back_ask_moves` has no witness of its refusals** (I concur with door 4720's A5).
  - The ALWAYS anchor counts the two `ENABLE ALWAYS` statements, never the function body, and `test_schema_immutability` does not read this function (plan v3 §4).
  - A later edit that weakens the body, for example widening the empty-TRUNCATE admission, passes every check.
- **A6. The human-act census has a ceiling here.** `ride_back.py` has one `"human"` constant (`_human`) carrying three literals.
  - A fourth human-actor seal routed through `_human` would leave the pinned count at 1. So the tooth's promise ("a SECOND human act inside a module already on this list would otherwise be invisible") does not hold for a shared builder.
  - `verification.py` already has the same shape: 1 constant, 2 literals.
- **A7. The masking idiom is sound but unmarked where it stands** (as door 4720's U-CU A1 says).
  - It works on 3.12 (minimal reproduction) and 3.14.
  - The DB guard sees RideBackWindowsEnd neither reading nor building its database, because both come by inheritance at runtime.
- **A8. Register work owed.**
  - The four entries named in the landing bar are still to be written by the hand.
  - W-NO REPLACE's "Bypass door's answer" slot is outside my charge: the replacement is `0f2f4948`, below `923b9b40`. The orchestrator names who answers it.
- **A9. Name the ref behind "main".**
  - W2's local `main` (`cc207fd5`) is stale; `origin/main` is `f42d6527`.
  - The contract that lands must reconcile with whichever `test_living_loop.py` re-binding precedes it on main.

## Could not verify
- The E\* set under my two sabotages, except journey 1 under D-TOK-SHAPE (green).
- `test_tenancy_guard` on the clean tip; I ran it only under D-ENCL-TENANT.
- The cross-tenant effect of D-ENCL-TENANT. It was not driven: the test database has one tenant and connects as a superuser. "The shipped role bypasses RLS" is that guard's statement, not my measurement.
- The web `Holds.test.tsx`, vitest and the build (not run).
- The real module's collection on 3.12, because psycopg is absent there.
- RideBack under the reverts of `4cf8e55d` and `dacd962f`, and any run for `2dedd20d` (read only).
- The C4 sabotage (the maker's; not re-run by me).
- Door 4720's evidence; I read only its verdicts, headings, §7 and A4/A5.
- The full oracle and Linux CI (forbidden or out of scope).

## Closure
- **Scratch worktree:** removed with `git -C W2 worktree remove` (exit 0) and absent from `worktree list`. It was clean at `6d4a0260` before removal.
- **Containers:** `spine-intake-test-pg-4722` is absent. I touched no other container.
- **Volumes:** equal to my pre-state (6); none new, none gone.
- **Processes:** none of mine alive.
- **Other trees:** W2's HEAD `e07a3e9b` and the branch tip `6d4a0260` are unchanged. I pushed nothing, landed nothing, and wrote nothing under `exchange/`.
- **Slips, disclosed:**
  1. One read-only grep chain began with `cd /private/tmp` (a `cd` in a chain).
  2. `runs/sigma-D-TOK-SHAPE-0.log` was overwritten by a probe that failed on its own SyntaxError. I re-ran the group as `sigma-D-TOK-SHAPE-122416-0.log`, with the same result (27 OK).
  3. The first register read failed on zsh's `$r:e` modifier and was re-issued with braces. That was a shell error, not a harness refusal.
  4. I ran `git status` once on each maker's worktree to confirm it was clean (0 lines each). `git status` can refresh an index's stat cache.
  5. Reverts and checkouts inside my scratch worktree may have left unreachable objects in W2's shared store. No ref moved.
- **Evidence:** all under `S/4722/`: `run.py`, `sigma.py`, `revert1.py`, `bound.py`, `anchors.py`, `c123.py`, `collect.py`, `mask312.py`, `tokprobe.py`, `tokprobe2.py`, and `runs/*.log` and `runs/*.diff`.
- **Cost:** one door, no sub-agents, about 50 minutes (11:47 to 12:38 IST by `date`). Tokens were not measured.

SAFE
