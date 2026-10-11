*Saved by the orchestrator from door 4802's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# BYPASS DOOR 4802: EM-1's human-act census (commit C) and the bound-file question on commit E (rulings 64, 89 and 123)

## Basis
- **Who I am:** bypass door 4802 (Claude Opus 5.5), worker id 4802, container `spine-intake-test-pg-4802`. I did not make the plan, the witnesses, the build, the census move or the journey-1 words. I did not make any part of this branch, and I spawned no agents. The brief says my definition pins extra-high effort and the founder asked for high. I ran as defined and changed no setting. I did not read door 4801's verdict.
- **What was judged:** branch `claude/em1-texted-end-build-4788`, which is local only. I read it from W2's object store and never opened the maker's worktree.
  - Tip `df4ffa79156141c0b372c72d45c60e870410e0fd`, tree `9d7abbdf9c87…`.
  - Witness base `d91918ece92f…` (tree `8d20720933ff…`), on r17 `d3c31be4`.
  - B `bb9a99df`, C `cbc4e6f4` (the census), E `727674bb` (journey 1), D `78bda7d2`, F `df4ffa79`.
  - I worked in my own detached worktree `<S>/4802/wt`, created from W2 and moved only with `checkout --detach` (tip → B → base → tip → base → tip).
- **What I read, whole:** the unit brief; the standing door brief r17; door 4801's brief (sources only); THE_HANDOFF §8 including 8.8; TESTING_DOCTRINE; PLAN-V2 and PLAN-V2-ERRATA-1 (E1–E3 and the landing table); the builder's REPORT.md; C's and E's commit messages; `test_human_act_actor.py` at the tip (1,076 lines); `fold.py:90-219` and `:370-470`; `release.py` (186 lines); STANDING_AUTHORITY rules 28, 36, 37 and 38; rulings 64, 89 (the `RULINGS_2026-09-24.md` text), 123 and 126.
- **What I read in part:** CHECKER_CHANGES entries 1–3 and 12–23 (entries 4–11 by heading only; 24 by heading); door 4741's errata recheck at its A1.
- **What I did not read:** THE_HANDOFF §2, §3 and §4.7.
- **What I ran:** one container, used sequentially, created and removed by `db_util` (`docker rm -f -v`) on each run: ten census runs, three test-harness drives and one `test_stranger` run. Also AST scripts over git objects, and planted-root `check_source` runs. Every script, log and σ diff is under `<S>/4802/`.
- **Clock (`date`, this machine, IST = UTC+5:30):** started Thu Oct 1 03:37:21 IST 2026 (22:07:21Z Sep 30). Worktree removed by 03:57:07 IST (22:27:07Z).

## Charge 1: the census (commit C), every check before and after

**The moves, the rule, and my re-measurement at both ends.** Tooth two's rule, quoted from the file: "every `.py` under `packages/spine/` outside `tests/`, by AST … `ast.Constant` … `== "human"`". I re-applied it from git objects (`tooth2_measure.py`):

| rev | modules | total mentions | `triage/release.py` |
|---|---|---|---|
| base `d91918ec` | 18 | 26 | 1 |
| B `bb9a99df` | 18 | 27 | 2 |
| tip `df4ffa79` | 18 | 27 | 2 |

- The pin moves `(1, ("redirect.handoff_confirmed",))` → `(2, ("redirect.handoff_confirmed", "redirect.contact_attempted"))`. That is exactly the product's one added constant (`release.py:186`).
- `fold.HUMAN_ACT_LITERALS` goes from 24 to 25 members. The only one added is `redirect.contact_attempted`, and none is removed (AST, base vs tip).
- `fold.py` top level is AST-equal apart from that set. The guard at `fold.py:449-464` is unchanged, so the fold now refuses strictly more.
- `confirm_handoff` is AST-equal with strings blanked; only its refusal words changed.

**My AST comparison of the census file, base against C** (`census_ast.py`; C's file is byte-equal at the tip, `cmp` exit 0):
- The only differing top-level nodes are `HUMAN_ACTOR_SITES` (the one value above) and `_HUMAN_ACT_PAYLOADS`, which gained one key, `redirect.contact_attempted`.
- All 18 class methods are AST-equal. The file has 10 `def test_` at both ends and 43 `assert*` calls at both ends.
- `MIXED_ACTOR_LITERALS`, `_CARD_FREE_HUMAN_ACTS`, `_LIFECYCLE_LITERALS`, `SPINE`, `T` and `setUp` are all AST-equal.
- **The MIXED set is unchanged.** `diff` of the `MIXED_ACTOR_LITERALS = frozenset({ … })` block, base against C, exits 0. Its value at both ends is `{notice.expired, route.resolved, workorder.linked, workorder.closed, delivery.endpoint_suppressed}`. The dated note sits above the assignment, in comments.

**Each check at `d91918ec`, and what it is at C:**

| # | check | at C |
|---|---|---|
| 1 | F5 drive inverted (5 assertions) | same |
| 2 | machine literal with no actor seals as system_job (2) | same |
| 3 | tooth one: every member of the product's set is refused without its human and sealed with one (loop over `sorted(HUMAN_ACT_LITERALS)`; card-free arm for 2) | **stronger by one literal**: 22→23 card-bound members plus 2 card-free; loop code identical |
| 4a | tooth two: module set equals `HUMAN_ACTOR_SITES` keys | same (18 = 18; `release.py` already listed) |
| 4b | tooth two: per-module count, exact equality | same rule, no slack; `release.py` 1→2 = measured |
| 4c | tooth two: every listed literal is in HUMAN ∪ MIXED | **stronger by one literal**; this is the census's only tooth on the seating (see a3 below) |
| 4d | HUMAN ∩ MIXED = ∅ | same code; now also refuses excusing the new literal (σ d) |
| 4e | HUMAN ∪ MIXED ⊆ CLOSED_LITERALS | same code; covers the new member (0002:72 carries it) |
| 5–10 | 3c verification words; 4 blank ref; 4b explicit machine; 4c whitespace reporter; 4d wider actor; 5 dead-letter surface | same |

No check is removed, skipped or loosened. No exclusion, `continue` or excusal is added.

**The cross-runs, §5.6, both ways, driven by me** (runner `run.py` imports only from my worktree and prints its module path, HEAD and dirty count):
- **(i) The old census over the built product.** At B, where the census is still the base's (`git diff --quiet d91918ec bb9a99df -- test_human_act_actor.py` exit 0): `ERROR: test_EVERY_member_REFUSES…` → `KeyError: 'redirect.contact_attempted'`, and `FAIL: test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED` with `-  'triage/release.py': 2,` / `+  'triage/release.py': 1,`. Result: `Ran 10 tests in 17.762s` / `FAILED (failures=1, errors=1)`. Both teeth are red.
- **(ii) The new census over the base product.** C's file laid over `d91918ec`, uncommitted: `FAIL: …CLASSIFIED`, with `-  'triage/release.py': 1,` / `+  'triage/release.py': 2,`. Result: `Ran 10 tests in 19.929s` / `FAILED (failures=1)`. The count fires first. To make the literal-absent check speak on its own, I set that count to the base's 1 in memory: `AssertionError: 'redirect.contact_attempted' not found in frozenset({…})` with "triage/release.py seals 'redirect.contact_attempted' with a human actor and the literal is in neither set — the exact hole the F5 docket named, one literal over". Result: `Ran 1 test` / `FAILED (failures=1)`. Restored: 0 dirty lines.
- **(iii) The new census over the built product (tip):** `Ran 10 tests in 19.056s` / `OK`, HEAD `df4ffa791`, DIRTY 0.
- **(iv) The literal unseated over the built product.** I removed `"redirect.contact_attempted",` from `fold.HUMAN_ACT_LITERALS`, uncommitted: `FAIL: …CLASSIFIED` → `AssertionError: 'redirect.contact_attempted' not found in frozenset({…})`. Result: `Ran 10 tests in 17.766s` / `FAILED (failures=1)`. Restored: 0 dirty lines.

**Bypass sabotages** (each one uncommitted in my worktree at the tip unless marked, then restored with `git checkout HEAD --`, with 0 dirty lines after each; diffs are in `<S>/4802/sigma/`):

| σ | what | census result |
|---|---|---|
| a1 | revert the pin move alone, back to `(1, (handoff_confirmed,))` | FAIL, found 2 vs pinned 1 |
| a2 | revert the payload fixture alone | ERROR `KeyError: 'redirect.contact_attempted'` |
| a3 | revert only the tuple's added literal, keeping the count 2 | **OK (green)** |
| a3 + iv | a3 plus the literal unseated from `fold.py` | **OK (green)**: without the tuple entry the census cannot see an unseating |
| b | widen the pin by one, to 3 | FAIL, 2 vs 3 |
| c | drop the act's own `_actor` from `release.py` (removes the guard the unit adds) | FAIL, found 1 vs pinned 2 |
| d | my own: excuse the literal in the test's MIXED set | FAIL, "a literal is both refused and excused" |
| e | my own: seal a second literal (`redirect.deflection_sealed`) from the same one "human" mention in `release.py` (count stays 2) | **OK (green)**: invisible |
| e-base | the same shape at `d91918ec` on `confirm_handoff` | **OK (green)**: the gap already existed at the base |

The first attempt at e was refused by my own helper ("old text occurs 2 times"), so that run tested the clean tip and is discarded (log renamed `…NOT-APPLIED…`). I re-anchored it and re-ran.

**The answer to ruling 64's question for C: NO.**
- C moves one count and its literal tuple by exactly what B adds.
- It adds one fixture and changes no assertion.
- It refuses everything it refused before, plus the new literal both ways.
- Each move reverted alone is refused, except the tuple half (a3), which is load-bearing only together with the seating. C carries the tuple entry.

## Charge 2: the seating's teeth (driven through the fold, container 4802)
I staged five `redirect.contact_attempted` rows on five cards of a fictional synthetic campus and ran each tree's own `fold_staging` (`seat_drive.py`):

| row | base `d91918ec` (not seated) | tip `df4ffa79` (seated) |
|---|---|---|
| N1 `{variant: human_recorded, by, reason}`, **no `_actor`** | sealed `('system_job','unattributed')` | **quarantined** "human-act literal without its human: redirect.contact_attempted" |
| N2 same, `_actor` human with blank ref | sealed `('human','   ')` | **quarantined**, same reason |
| N3 same, `_actor` human `dean-rivera` | sealed `('human','dean-rivera')` | sealed `('human','dean-rivera')` |
| N4 web shape, explicit `system_job/member_web_surface` | sealed as declared | sealed as declared |
| N5 web shape, no `_actor` | sealed `('system_job','unattributed')` | **quarantined** |
| totals | `{'sealed': 5, 'quarantined': 0}` | `{'sealed': 2, 'quarantined': 3}` |

**What a forged or nameless attempt can do.**
- **At the base,** a staging with no actor or a blank name enters the permanent chain as a machine's attempt, or as a human act signed by nobody. A stranger's verifier would read it as authentic.
- **At the tip,** it is quarantined whole, the chain is not stalled, and the reason names the defect.
- **At both ends:**
  - A forged row that *declares* an actor still folds as declared. That covers a declared machine (N4) and a declared named human (N3), and it is ruling P-5's line, unchanged.
  - No staging moves `spine.cards.overlay`. Only the UPDATEs at `app.py:502` and `release.py:172` move it past `engaged`.
  - An actor-less web-shaped stage is already `source_incompatible` to 0127's predecessor (`0127:332-336`, exact-payload check). A quarantined one reads as `quarantined_predecessor` (`:337-340`).
- **The seating cannot break an incumbent writer.** All three product writers declare an explicit actor: `app.py:510-515`, `0127:1408` via `eh_contact_payload`, and `release.py:186`. I found them by `git grep` with the walls excluded.

## Charge 3: commit E (the bound file) — ruling 123's question
- **My AST comparison, E's parent `cbc4e6f4` against E** (`j1_ast.py`):
  - AST-equal with docstrings neutralised: `True`.
  - `assert*` calls `96 -> 96`; `def test_` `1 -> 1`.
  - Four docstring-bearing nodes at both ends. The only one that differs is `('Module', '<module>')`.
  - Every changed line lies inside the module docstring: new side 92–112, within lines 1–139; old side 92–101.
  - Added 21 lines, removed 10; the longest added line is 78 characters.
  - The before-block sha256 is `5fedc11a18e7a7124de5f28187e6da1eb34643f84c26b38de164aeff6ce775fb`, the Errata's value.
  - All four struck spans are verbatim in the parent: `[True, True, True, True]`.
  - No fixture, helper, assertion or comment outside the docstring is touched.
- **The departure from Errata E2's exact 21 lines** is named in E's body as the hand's decision on door 4741's A1. It leaves "Not a lawful path … which the open queue serves," unstruck. I checked that this is true:
  - `deflection_rendered(report_id: uuid.UUID)` has no dependency (`app.py`).
  - `GET /api/console/queue` is in journey 1's `SESSIONLESS`, and the queue serves `report_id` (`queue.py:393`).
- **Each corrected sentence against the built bytes:**
  - Only two writers move an overlay past `engaged`: the render (`app.py:502`) and the recorded attempt (`release.py:172`). No product caller commits an `overlay_*` action.
  - The handoff moves only from `contact_attempted` (`release.py:65-67`).
  - So a texted-only card reaches a terminal only through the attempt and then the handoff: true.
  - The render refuses non-web reports (`app.py:444-447`). PR-79 is on `main` (`85434a0e:exchange/PRESUMED_RULINGS.md:998`, "2026-09-29 … incumbent web-deflection report-channel compatibility"), and its commit `83476e3d` (2026-09-29) is an ancestor of the tip.
  - The route `POST /api/console/cards/{card_id}/contact-attempted` exists (prefix `/api/console`, `console_api.py:260`; decorator `:1143`).
  - Journey 1 does not walk the attempt, and ③'s card is asserted `("received", "engaged")` at `:459`.
  - The map file exists and carries "SMS: dead end".
  - One exception, **"Re-bound under ruling 123."**, is not yet true at E or at the tip (see A3).
- **The binding, reproduced on planted roots built from git objects** (`binding.py`; `tools/stranger.py` is unchanged from base to tip):
  - `tools/stranger_sources.json` is unchanged over `d91918ec..tip` and over `d3c31be4..tip` (`diff --quiet` exit 0 both).
  - Of the 14 bound files, only journey 1 differs over either range.
  - The contract's journey-1 digest equals the file's sha256 at the base and at E's parent.
  - sha256 at E = sha256 at the tip = `c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105`, the maker's claim.
  - Old contract over E's parent's files: `PASS: 14 files, required_ids 6`.
  - Old contract over the tip's files: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
  - A contract with only journey 1's digest moved to `c3284e34…`, over the tip's files: `PASS: 14 files, required_ids 6`. The same moved contract over the base's files: REFUSED on the same path.
  - Moved against old: top-level keys equal, `reviewed_base` (`ac26388c…`) and `required_ids` (6) unchanged, names in order equal, and exactly one digest differs.
  - `test_stranger` at the tip: `Ran 34 tests in 1.592s` / `FAILED (errors=44)`, all 44 `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
  - The refusal is recorded verbatim in E's body. The re-binding is not made.
- **Ruling 123's question, in one line:** NO. E binds nothing (the contract is untouched). A one-digest re-binding to `c3284e34…` on this base binds exactly the bytes compared above, and the instrument stays as strict. **This answer covers those bytes only.** E's hunk laid over EM-2's build tip `552eeac9` applies cleanly (`patch` exit 0; EM-2's before-block equals `5fedc11a…`, at line 90). The result has sha256 `d36c4f9a02e9f5ad…`, not `c3284e34…`. PII-1's `954e5804` changes neither journey 1 nor the contract, so the re-cut is forced by EM-2.

## Charge 4: the maker's register-entry drafts, against rulings 64 and 89 and the register's precedent (entries 14, 21, 23)
- **The landing owes two entries** by that precedent: one for C (like entry 21), and one for the hand's re-binding of journey 1 under ruling 123 (like entries 14 and 23), naming E as the doored change.
- **The census draft has:** what changed (without the old value), why, the commit (local sha), a generic doors line, two ceilings, the revert "with B, never alone", and the digest.
- **The census draft lacks:**
  - The doors by id, verdict and retrievable report path. Ruling 64 (c) and rule 38 require these.
  - The basis.
  - The old → new values.
  - "MIXED unchanged".
  - The second revert direction: B reverted alone reds the new census, which is my (ii).
  - The ceilings measured here, listed in A1.
- **The re-binding draft lacks:**
  - That its digest is valid on this base only.
  - That `reviewed_base`, `required_ids` and the other 13 digests must stay unchanged, stated as a check.
  - Door 4704's standing ceilings, as entry 23 carries them.
  - That conditions 1, 2 and 4 must be re-established on the landing base's bytes (A2).

## What a person sees
- **A verifier of an export** can no longer be shown an attempt nobody made. At the base, an actor-less or blank-named `redirect.contact_attempted` sealed as a machine's act or as nobody's. At the tip it never reaches the chain.
- **An operator** would find such a row on the dead-letter surface, carrying the sentence "human-act literal without its human: redirect.contact_attempted". That is test 5's rule; I did not drive the surface for this literal.
- **The texter** sees nothing from C or E.
- **A reader of journey 1** reads the corrected story, except one sentence that states a re-binding not yet made (A3).

## BLOCKING
**None.**

## Advisory
- **A1. The census draft should disclose three measured ceilings. None was introduced by C.**
  - The seating's only census tooth is the hand-listed tuple entry. With it removed and the literal unseated, the census stays `OK` (σ a3 + iv).
  - No end-to-end test can refuse an unseating, because every writer declares its actor. I established this by reading, not by a run.
  - A second literal sealed from an existing "human" mention is invisible to tooth two, at the tip and at the base (σ e, e-base: `OK` both). Cure: name these in the entry. Pinning each module's staged literals from source is its own instrument unit.
- **A2. My "NO" on E covers `c3284e34…` at `727674bb` only.**
  - At the landing base, after EM-2's re-binding, journey 1's bytes will be EM-2's plus E's hunk (measured on EM-2's build tip: `d36c4f9a…`), and no door has signed that whole file.
  - The cure, before the hand re-binds: an ordinary door signs the re-cut file's sha256 at the landing head (or shows `git diff <landing base> <landing head> -- journey1` equals E's hunk). The refusal is re-recorded against the contract EM-2 left, and a ruling-123 door re-answers on those bytes.
- **A3. E's closing words "Re-bound under ruling 123." are false at E and at the tip.**
  - The contract is untouched and `check_source` refuses.
  - They become true only if the hand's re-binding lands in the same landing. They cannot reach `main` alone, because `test_stranger` is red without it.
  - Cure: land the re-binding with E (as planned), or reword to "to be re-bound".
- **A4. Outside my charge, read in passing.** The witness commit's replacement of `test_overlay_release`'s `assertEqual(gh.cutc_store(path, other), ([], {}))` is not a weakening. The new assertions are exact: receipts equal the web control's attempt ids, and `calls == {"accepted": 1}`. Any send for the texted card still reds. The ordinary door owns it.

## Could not verify
- The hand's re-binding commit does not exist. `check_source` PASS "at the tip" with a moved digest is established only on a planted root, not on a commit.
- The landing base: EM-2 and PII-1 are not landed. The composed sha `d36c4f9a…` is on EM-2's build tip, not on any landing base.
- That no end-to-end test refuses an unseating of the literal: by reading only. I ran no E\* test.
- The dead-letter surface's rendering for this literal: not driven.
- CI timings: every figure here is local.

## Closure
- **Container:** `spine-intake-test-pg-4802` is absent (`docker ps -a | grep -c` → 0). Every run's `db_util.stop_db` ran `docker rm -f -v`. No other container was touched.
- **Processes:** none of mine is running.
- **Scratch worktree:** `<S>/4802/wt` was clean at `df4ffa791` and was removed (`git -C W2 worktree remove`, exit 0; `worktree list | grep -c 4802/wt` → 0).
- **Written, only under `<S>/4802/`:** scripts, `logs/` (22 files), `sigma/` (9 diffs), `E.diff`, and the census copies. The planted roots and `compose/` are deleted.
- **Slip 1, disclosed.** My first run of (iii), at 03:41:16 IST, was `python3 -m unittest` from the session's working directory. It imported that checkout's modules at `ac26388c`, not my worktree's.
  - I discarded it (`logs/SLIP-wrong-cwd-ac26388c-DISCARDED.log`).
  - That checkout's `git status --porcelain` read 0 lines afterwards, and I had run with `-B`.
  - Every run after it goes through `run.py`, which prints the imported module path.
- **Slip 2, disclosed.** At closure I ran `git -C W2 status --porcelain` (read-only, 0 lines). It can refresh W2's index stat cache, and it was not needed.
- **Walls:** no walled path was opened. No push, no `gh`, no network, no `cd` in a chain, no stash.
- **The harness refused nothing.**

SAFE
NO
