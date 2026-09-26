# DOOR REPORT — re-check of the engine share's cure (door 4582; branch `claude/batch-engine-4574`, tip `2e411352`)

*Door 4582 (Claude Opus 5.5). Brief: `…/546409d0-…/scratchpad/briefs/batch-engine-recheck-DOOR-4582.md`. I built none of this unit (maker 4557 made the share, maker 4574 the cure, door 4569 the refusal). I spawned no agents and wrote nothing in any checkout. Every sabotage σ was applied and restored in my own detached throwaway worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4582-batch-engine`, which is now removed. My scripts, outputs and logs are under `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4582/` (called `4582/` below): `sigrun.py`, `sigrun2.py`, `byteeq.py`, `removed.py`, `suite.py`, `suite_run.py`, `walls.py`, the `*.out` files, and 141 per-run logs in `4582/logs/`. Container `spine-intake-test-pg-4582` (`SPINE_TEST_WORKER=4582`). Written 2026-09-25 22:26Z (2026-09-26 03:56 IST); both times come from `date -u`, converted in Python.*

## 0. The tip and the bytes

- **Pinned at my start** (21:25:41Z, `git fetch` then `git rev-parse`): `origin/claude/batch-engine-4574` = `2e41135207607c9c8f78b5f4e931990b832d2fa3`, the brief's tip. `origin/main` = `12c32372…`. `git merge-base` with `96a6c051` = `96a6c05129f70a03cc4f224ec58ea096cd113305`. `git log --oneline 96a6c051..tip` shows 2 commits: `beadafd0` (maker 4557's share) and `2e411352` (maker 4574's cure).
- **The gate.**
  - `git diff --stat 96a6c051 HEAD` → `18 files changed, 124 insertions(+), 610 deletions(-)`.
  - The 18 names, filtered with `grep -vc '^packages/spine/tests/test_[a-z0-9_]*\.py$'`, gave `0`: test files only. No product file, no migration and no map change.
- **The cure alone** (`git diff --numstat beadafd0 HEAD`), 5 files, equal to maker 4574's §8:

  | file | +/− |
  |---|---|
  | `test_console_holds.py` | +2/−0 |
  | `test_console_posture.py` | +8/−2 |
  | `test_criteria_dedupe.py` | +75/−0 |
  | `test_full_loop_rehearsal.py` | +10/−2 |
  | `test_notify_compose.py` | +15/−0 |

- **The cure commit's message** carries the trailer block: `Landing-Basis: unattended · rulings 89 99 110 · …`, `Co-Authored-By`, `Claude-Session`. `check_trailers` parsed it (§4).
- **Main moved during this review, twice.**
  - At 22:24Z `origin/main` = `3978695a7583fc5cf4118c0bad045e05fc4ea26a`, 10 commits over `96a6c051`, from `b0a3bc54` (records part 8 v6) through `3978695a` (G-J4-d's cure, "the standing worker reconnects after a database restart").
  - `git diff --name-only 96a6c051 3978695a` → 37 paths. Their intersection with the branch's 18 (`comm -12`) → 0.
  - Its non-records paths are `ARCHITECTURE_MAP.md`, `test_journey_4_maintainer_recovers.py`, `test_living_loop.py`, `test_rls_probe.py`, `test_worker_seams.py`, and one product file, `packages/spine/worker.py`.
  - `git merge-tree --write-tree 3978695a 2e411352` → rc 0 (no conflict).
  - The landing must still be re-cut on current main (the landing-branch rule).

## 1. The σ driven

**How each σ was run** (`4582/sigrun.py`, adapted from door 4569's `door.py`):
1. Assert `git status --porcelain` is empty and `HEAD` = `2e411352`.
2. `git apply` door 4569's own diff and record the target's sha256.
3. Run each test id or module in its own `python3 -m unittest` process.
4. `git checkout --` the target and compare the full sha256.
5. Re-run the restored test, then `docker rm -f -v` my container and re-assert an empty porcelain.

**The σ files.**
- The brief's path `…/546409d0-…/scratchpad/4569/sigma/` does not exist. The five diffs survive at `…/383a960a-…/scratchpad/4569/sigma/D4569-{N1,J1,B2,M1,L1}-*.diff`.
- Each is one hunk (`hunks=1`) and matches door 4569's one-hunk description word for word.
- Applied at this tip, each gives exactly the with-σ sha256/16 door 4569 recorded (N1 `d1daa97a9646bf67`, B2 `a87fe510b78db99f`, M1 `395e1da2731ca351`, J1 `96e05febba9550d7`, L1 `fe854b6ed08d3c7a`). These are the same sabotages, byte for byte.

**Which modules ran under each σ.**
- N1, B2 and M1 are `criteria/people.py` σ. Under each, I ran all 26 E\* modules whole: the inventory's 25 plus `test_terminal_organ` (doctrine §8.8 on main). That is a superset of the E\* modules that reach `dedupe_recipients`.
- J1 and L1 ran the exact module set door 4569 ran.

| σ (hunk) | restored T **with σ** — the failing line, quoted | T with σ removed (sha256/16 before = after) | E\* and siblings under σ (tip bytes) | as door 4569 measured? |
|---|---|---|---|---|
| **D4569-N1** `criteria/people.py:712` `high_need=any(r.high_need for r in rs)` → `rs[-1].high_need` | row 24 `test_criteria_dedupe.py:73` `self.assertTrue(dedupe_recipients(order)[0].high_need)`, subTest `order=[True, False]`, `AssertionError: False is not true` | `Ran 1 test … OK`; `2e243784c103a2cf` restored | **26/26 E\* modules OK** (e.g. `test_full_loop_rehearsal` `Ran 1 … OK`, `test_living_loop` `Ran 20 … OK`); journeys 1, 2, 3, 5 OK | yes (dN1: all green) |
| **D4569-B2** `people.py:750` `…possible_member_ref_case_mismatch=skew, rules_applied=())` | row 21 `test_criteria_dedupe.py:189` `self.assertEqual(getattr(after, f.name),`, subTest `field='rules_applied'`, `Tuples differ: () != (('contains', 'fwd'),)` | OK; `2e243784c103a2cf` restored | **26/26 E\* OK**. Non-E\*: `test_criteria_seal` `Ran 34`, `failures=1` (`NO_KEY_ESCAPES_THE_CONTENT_LAW` `:373` `ValueError not raised`) | yes (dB2/dB2b) |
| **D4569-M1** `people.py:706` group by `(member_ref, entity_ref)` | row 20 `:120` `self.assertEqual(len(people), 1)` `3 != 1`; row 23 `:56` the same line, `3 != 1` | both OK; `2e243784c103a2cf` restored | **26/26 E\* OK**. Non-E\*: `test_criteria_seal` `failures=4` (`:591`, `:113`, `:894`, `:657`); `test_notify_compose` `Ran 21`, `failures=2` (`:480` `6 != 2`, `:698` `13 != 8`) | yes (dM1) |
| **D4569-J1** `db/migrations/0106…sql:223` `'D-086 clause (2)…` → `'The clause (2)…` | row 13 `test_notify_compose.py:981` `self.assertIn("D-086", comment)`, `AssertionError: 'D-086' not found in 'The clause (2)\'s immutability-after-approval rule — …` | OK; `725aeec037d580cf` restored | `test_notify_compose` whole `Ran 21`, `failures=1` (T alone); `test_console_instruction` (E\*) `Ran 12 … OK`; `test_migrations` `Ran 10 … OK`; `test_schema_immutability` `Ran 5 … OK` | yes (dJ1) |
| **D4569-L1** `console/posture.py:81` campus default `false` → `true` | row 11 `test_console_posture.py:171` `self.assertTrue(p.sends_open)`, `AssertionError: False is not true` | OK; `752890f70a61bf36` restored | E\* `test_session` 18, `test_health_seam` 31, `test_console_text_boundary` 8, `test_reason_visible` 22, `test_console_freeze` 15, FL 1, `test_living_loop` 20: **all OK**; `test_model_routing` 17 OK. Non-E\*: `test_console_posture` whole `Ran 11`, `failures=6` — T plus the five kept tests door 4569 named (`FOREIGN` `:360`, `GLOBAL` `:294`, `UNATTRIBUTED` `:343`, `LAST_BEAT` `:394`, `display_AGREES` `:149`) | yes (dL1) |

**Result.**
- Each restored test goes red under its σ at the tip and green once the σ is removed.
- Every E\* module stays as door 4569 measured: green under all five σ.
- **B1 and B2 are cured:** the only witnesses of N1 and J1 are back, and each bites.
- **A2 (rows 20, 21, 23) and A4 (row 11) are acted on as the hand read them.**
- Why the line numbers differ from door 4569's base figures (`:86`, `:232`, `:147`/`:69`, `:1069`, `:171`): the tip's modules still lack the tests that stay deleted above them. The quoted source lines are the same assertions.
- Logs: `4582/{N1,B2,M1,J1,L1}.out` and `4582/logs/`.

## 2. Byte-equal

**The method.** `4582/byteeq.py` is my own extraction. It reads `git show 96a6c051:<f>` and `git show 2e411352:<f>` (never the working tree). It takes each method's full lines, indentation included, from its first decorator or `def` line through `end_lineno`. Verbatim (`4582/byteeq.out`):

```
row 24 …Dedupe.test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP base=78-88 tip=65-75 lines=11 sha256/16 base=d26222b2e466b846 tip=d26222b2e466b846 EQUAL=True
row 13 …TheSignedContent.test_the_trigger_says_WHY_in_the_catalog base=1056-1069 tip=968-981 lines=14 sha256/16 base=18aebd1e4e1cad53 tip=18aebd1e4e1cad53 EQUAL=True
row 20 …Dedupe.test_A_PERSON_IS_ONE_PERSON_ACROSS_ENTITIES_NOT_PER_ENTITY base=142-148 tip=115-121 lines=7 … base=e689dcdb2b1dae65 tip=e689dcdb2b1dae65 EQUAL=True
row 21 …Dedupe.test_DEDUPE_PRESERVES_EVERY_FIELD_IT_DOES_NOT_OWN base=202-236 tip=159-193 lines=35 … base=d6555a206ef92b8f tip=d6555a206ef92b8f EQUAL=True
row 23 …Dedupe.test_EVERY_REASON_SURVIVES_THE_MERGE_NOT_THE_FIRST_ONE_FOUND base=59-76 tip=46-63 lines=18 … base=143029b0cbb89b5e tip=143029b0cbb89b5e EQUAL=True
row 11 …SendPostureTest.test_a_campus_that_never_threw_its_switch_is_OPEN base=165-172 tip=165-172 lines=8 … base=974dc389f794022a tip=974dc389f794022a EQUAL=True
ALL SIX EQUAL
```

- **Why my hashes differ from maker 4574's.** Its `ast.get_source_segment` drops the first line's indentation, so its sha16s are not mine. Both extractions report equal.
- **Method order.** In each module, the tip's method order is the base's order minus the tests that stay removed (`True` for dedupe, compose and posture).
  - Still missing from dedupe: `ONE_PERSON_REACHED_TWICE`, `DEDUPE_PUTS…`, `A_LATER_REASON…`.
  - Still missing from compose: rows 15, 16, 17.
- **The section-6 header.**
  - Base lines 890 (`''`) and 891 (`    # ── 6 · THE PROTECT AXIS MOVES (D-6) ─…`) equal tip lines 898 and 899, and the next line (`def test_the_LAST_obligation_ending_moves_the_PROTECT_AX…`) is equal too.
  - The line above the header at the tip is the row-18 fold's last line (`"claims a move that did not happen")`).
  - At `beadafd0` the header was absent (`[]`).
- **`test_console_posture.py`** is byte-equal to base as a whole file (`True`).
- **Base → tip numstat.**
  - dedupe `0/43`: only the three methods that stay removed.
  - compose `+2/−90`: the added lines are only the rows 15–17 pointer comment.
  - holds `+8/−0`: the row-18 fold.
  - posture: no diff.

## 3. The share spot-checked

**The count.** `4582/removed.py` runs an AST count of `test*` methods over all 129 modules on each side, by `git show`. Output: `test methods base 2549 tip 2526 (diff 23); removed 23 in 14 modules; added 0`. Against maker 4557's table:
- **15 DELETE rows** (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 15, 16, 17) in **11 modules**.
- **8 FOLD rows** (18, 19, 22, 25, 26, 27, 28, 29).
- 15 + 8 = 23 in 14 modules. This is the maker's corrected count.

**Folds, E red under the group's σ.** These run at the tip, where T is gone. Each restore was sha256-equal and each E was green after:

| row | σ | E red at | failing line / message |
|---|---|---|---|
| 18 | G2a-042 (`4541/sigma`, refusal swallowed) | `test_console_holds.py:888` | `self.assertEqual(r.status_code, 409, r.text)` → `200 != 409 : {"disposed":"not_campus",…}` (a pre-existing assertion, as door 4569 found) |
| 18 | D4569-A (door 4569's σ on the moved assertion) | `:895` | `self.assertEqual(self._staged(card), [],` → `Lists differ: ['report.dispositioned'] != []` — **the moved assertion bites** |
| 28 | G6a-S51 (`4538/sigma`, `connects_to` loses `expands`) | FL `:560` | `1 != 0 : an edge type carries NO \`expands\` law …` — **the moved ⓪** |
| 29 | G5-007 (maker 4557's re-creation, children swapped) | verifier `:779` | `RED [merkle]: card … — no checkpoint carries this card's recomputed Merkle root` |
| 22/25 (extra) | G2b-206 (first reason only) | FL `:669` | `Lists differ` on the sealed `reason_refs` — the moved (b). This is door 4569's `:661` moved +8 by the cure's ponytail lines. |

**The ponytail line.**
- There is exactly one `ponytail:` line in the 18 files: `test_full_loop_rehearsal.py:644`.
- It names the four restored dedupe tests as the carriers of the shapes FL does not walk: several entities (rows 20 and 23), either order (row 24), and non-default fields (row 21).
- That matches what §1 measured.
- Rows 11 and 13 were DELETE rows with no fold, so no ponytail line is owed for them.

**The full-loop comment block.**
- `test_full_loop_rehearsal.py:631-643` still reads: "THE AUDIENCE AS SEALED — FOLDED 2026-09-25 (the deletion batch; INV-4542 §5: each σ that reddened these tests reddens this one, and each test's own assertion lives here now…)". It lists nine tests, four of which are now restored (rows 20, 21, 23, 24).
- For those four the sentence is **false by measurement**: N1, B2 and M1 redden them and leave FL green (§1).
- The ponytail line directly below qualifies the sentence, but it does not withdraw it.
- My reading: it reads false. Being code, it cannot be corrected by the landing's records alone. It should be corrected in the re-cut. Advisory A2.

**Beyond the brief's three: the still-deleted tests under N1, B2 and M1.**
- The question is whether the hand's reading (S2 counts E\* only) reaches any row the cure left deleted.
- **The setup.** I copied `96a6c051`'s bytes of five modules to `4582/basecopy/` (outside the worktree) and ran 12 still-deleted tests: rows 1, 2, 3, 4, 15, 16, 17, 19, 22, 25, 26 and 27. The runner was `4582/sigrun2.py`, with cwd = the worktree.
- **Control, no σ:** all 12 OK (`X0.out`).
- **Under N1:** 0 red. **Under B2:** 0 red.
- **Under M1: row 25 red.** `base_test_criteria_dedupe.py:55` `self.assertEqual([p.member_ref for p in people],` → `Lists differ: ['member-1', 'member-1', 'member-2'] != ['member-1', 'member-2']` (`XM1.out`).
- The other 11 stay green under M1, and all 26 E\* modules are green under M1 (§1).
- Door 4569's M1 base run named only rows 20 and 23. Row 25 under M1 was never measured before this. Advisory A1.

## 4. The suite

**The one-process run.** `4582/suite.py` is door 4569's logic unchanged. It runs maker 4557's 19 modules in ONE process, in shard order, one `TextTestRunner` per module. Log: `4582/suite_tip.log`, 22:12:44Z → 22:19:02Z.
- Header: `tip-4582 modules 129 | shards [22, 22, 22, 21, 21, 21] | check_complete [] | sha16 c1efd675d8ad4feb`. This is identical to maker 4557's, door 4569's and maker 4574's.
- End: `tip-4582 TOTAL-BAD 0`, `suite rc 0`, `container-rm rc 0 | porcelain-empty True`.

| shard · module | maker 4557 after | mine (`Ran N`, all OK) | Δ |
|---|---:|---:|---:|
| 1 · test_adapter_sources | 16 | 16 | 0 |
| 1 · test_campus_window | 6 | 6 | 0 |
| 1 · test_criteria_expand | 27 | 27 | 0 |
| 1 · test_graph_release | 22 | 22 | 0 |
| 1 · test_route | 29 | 29 | 0 |
| 2 · test_criteria_people | 23 | 23 | 0 |
| 2 · test_notify_compose | 20 | 21 | **+1** |
| 2 · test_proof_merkle | 1 | 1 | 0 |
| 3 · test_criteria_seal | 34 | 34 | 0 |
| 4 · test_console_holds | 27 | 27 | 0 |
| 4 · test_console_posture | 10 | 11 | **+1** |
| 4 · test_freeze | 13 | 13 | 0 |
| 5 · test_criteria_declared | 24 | 24 | 0 |
| 5 · test_full_loop_rehearsal | 1 | 1 | 0 |
| 5 · test_third_party_verifier | 21 | 21 | 0 |
| 6 · test_criteria_dedupe | 9 | 13 | **+4** |
| 6 · test_proof_chain | 1 | 1 | 0 |
| 6 · test_q34_q35 | 2 | 2 | 0 |
| 6 · test_tranche_stop_law | 40 | 40 | 0 |

- **Sum.** `awk` over the `Ran` lines (`4582/suite_ran.txt`) gives **332**, against maker 4557's 326: **+6**, which is dedupe +4, compose +1, posture +1, as the brief expects.
- All 19 figures equal maker 4574's after-column.

**The walls checks** (`4582/walls.py`: each command is its own subprocess with cwd = the worktree, each judged by its own exit status, no pipe; `walls.out`):
- `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, **rc 0**.
- `python3 evals/check_landing.py --base 96a6c05129f70a03cc4f224ec58ea096cd113305 --head HEAD` → **rc 0**:
  - `check_landing: base 96a6c05129f7  head HEAD  2 commit(s)  18 path(s)`
  - `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `append-only: ✓ 2 path(s) checked; 2 standing, 0 declared …`
  - `trailers: ✓ 2 commit(s) …`
  - `digests: ✓ 0 claim(s) added, 0 checkable against the tree`
  - `person-data: ✓ clean over 124 added line(s) in 9 file(s)`
  - `check_landing: ✓ all five checks clean`
- **The branch sits on `96a6c051`; main has moved** (§0).
- `python3 evals/check_landing.py --base origin/main --head HEAD`, where `origin/main` was `3978695a` at that moment → **rc 1**: `check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD. Both shas are in this checkout, so this is the range as given.` This is the ancestry refusal the brief expects. It comes from main's move, not from the bytes. `git merge-base HEAD origin/main` → `96a6c051…`.

**The end state.**
- `git status --porcelain` was empty at the start and before and after all 14 runner invocations (14 × `porcelain-empty=True`, 0 × `False`). All 13 σ applications printed `RESTORED-OK`.
- It was empty again before the worktree was removed (`wc -l` → 0).
- `docker ps -a --format '{{.Names}}' | grep -c 4582` → `0`, and no process of mine is left running.
- `git worktree remove …/door-4582-batch-engine` → rc 0. `git worktree list | grep -c door-4582` → 0.

## 5. A7 — rows 9 and 28 and the carve of `test_graph_release`

**The two rows.**
- Row 9, `test_graph_release::GraphReleaseTest.test_a_CONJECTURE_must_say_how_it_was_PRODUCED`: DELETE, "nothing caught".
- Row 28, `…test_routings_edge_set_is_DERIVABLE_from_the_ratified_ontology`: FOLD into FL ⓪.

**Why they need a reading.** Both are deletable only if the inventory's module-wide FIRM carve of `test_graph_release` is rejected for them. G6a's report says so itself:
- `exchange/investigations/dispositions-G6a-INV-4538.md:361` (on main): "R1. My rejection of 11 of `test_graph_release`'s module-wide carve."
- `:385`: "Under the first recommendation of R1: 1 DELETE (`say_how`) and 1 FOLD (`DERIVABLE`)". Under "the inventory's carve kept whole" it says: "nothing".

**The reading that decides it** is the hand's, recorded at `exchange/DOCKET-2026-09-25.md:306`. It landed on main by `b0a3bc54` and is not in the branch's base `96a6c051`. Copied: "The hand's readings: R1 — its first recommendation taken (the carve kept for the type-system refusals under §8.4, rejected for the three non-refusals): `say_how` DELETE (nothing caught), `DERIVABLE` FOLD, `MIX` KEEP as the ontology pin's only witness".

**What the batch records say now.** The batch list reads the G6a entry as "firm (no other group named)" and names no reading (`…/546409d0-…/scratchpad/batch-list.md:39-42`).

**What the landing body should say.** Rows 9 and 28 rest on the hand's R1 reading of G6a, at `exchange/DOCKET-2026-09-25.md:306`: G6a's first recommendation taken, the carve kept for the type-system refusals under doctrine §8.4 and rejected for the three non-refusals.
- It is a reading by the hand, not a founder ruling. If the body calls it a ruling, it should say whose.
- Substantively, row 28's moved ⓪ bites (§3, S51 at FL `:560`).

## 6. The walls

**What I read and searched.**
- **Walled paths.** I opened nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault.
- **Searches.** Every repository-wide `git grep` carried the exclusions `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env'`. My one search of `origin/main:exchange/` excluded both lanes. No search printed a walled line.
- **What I read:**
  - the brief, door 4569's report, both makers' reports and `batch-list.md` (scratchpad);
  - `exchange/THE_HANDOFF.md` §2, §3, §5 and §8, and `exchange/TESTING_DOCTRINE.md` §1–§3 and §8 (with §8.8 on main);
  - the inventory's §3b and G6a's report on main;
  - `DOCKET-2026-09-25.md` and `DOCKET-2026-09-26.md` by `git show`;
  - test and product files.

**Sealed and product files.**
- No sealed path was touched, even uncommitted: `check_landing`'s sealed check is clean, and my σ targets were `criteria/people.py`, `db/migrations/0106…sql`, `console/posture.py`, `route/apply.py`, `db/migrations/0005_releases.sql` and `store/merkle.py`.
- The two migration σ lived only uncommitted in my throwaway worktree. Each was restored and sha256-compared.

**Data.** Fictional only. This report carries test names, line numbers and hashes. Fixture UUIDs in two failure messages are elided, and it carries no author metadata.

**Slips, disclosed.**
- My first N1 launch began with a `cd` into my own scratch directory. It had no effect on any record and did nothing in a checkout.
- The same launch passed the E\* list as one word under zsh, which gave a single ImportError run. I discarded it and re-ran it with the list split. The σ it applied was restored (`RESTORED-OK`) and porcelain was empty.
- One foreground `sleep` was refused by the harness and never ran.

## BLOCKING

**None.**

## Advisory

- **A1. Row 25 (`test_criteria_dedupe::Dedupe.test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT`) is KEEP by the hand's own reading. The cure leaves it deleted.**
  - The measurement (§3): under D4569-M1, T's base bytes go red at `:55` (`['member-1', 'member-1', 'member-2'] != ['member-1', 'member-2']`), and all 26 E\* modules are green (§1).
  - The hand's reading of 2026-09-26 is "a kept test outside E\* does not make T redundant — S2 counts E\* only" (`DOCKET-2026-09-26.md:24` at `2529b007`). By that reading row 25 has signal by doctrine §1, and §3's table says KEEP. That is the standing on which rows 20, 21 and 23 (A2) were restored.
  - Not blocking, because detection holds at the tip: restored rows 20 and 23, four kept `test_criteria_seal` tests and two kept `test_notify_compose` tests all go red under M1.
  - The hand's choice before the landing: restore row 25 byte-equal to main (a cure like 4574's, one method), or record why the reading stops at the rows door 4569 named.
  - The other 11 still-deleted criteria and compose tests I measured stay green under N1, B2 and M1.
- **A2. The full-loop fold's comment block (`test_full_loop_rehearsal.py:631-643`) now reads false for four of its nine names.**
  - "each σ that reddened these tests reddens this one, and each test's own assertion lives here now" is refuted for rows 20, 21, 23 and 24 by N1, B2 and M1 (§1). Those tests are kept again.
  - The ponytail line below qualifies it without withdrawing it.
  - It is a comment, not behaviour. Because it is code, the landing's records cannot correct it.
  - My recommendation: correct it in the re-cut the landing needs anyway (name the four as "one shape carried here; the test itself kept"). If the hand keeps the bytes, name the false sentence in the landing body and the register entry.
  - If A1 is acted on, row 25's name joins that correction.
- **A3. Re-cut on current main.**
  - Main is at `3978695a` (10 commits over `96a6c051`). It adds a product change (`packages/spine/worker.py`, the standing worker's reconnect) and changes `test_living_loop.py`, an E\* module.
  - None of the branch's 18 files is touched, and `merge-tree` is clean.
  - The re-cut must re-run the touched modules and `check_landing` against current main. The ancestry refusal recorded in §4 is expected until then.
  - Door 4569's A8 stands: the four-way merged FL (4554, 4555, 4556 and this share) has not been run by anyone I can see, me included.
- **A4. Records the batch landing should carry.**
  - The G3a investigation on main still disposes rows 11 and 13 "DELETE — nothing caught" (`dispositions-G3a-INV-4517.md:163`, `:284`, `:366`, `:382` at the tip). The register entry should record the reversal and its measurement (door 4569 B2 and A4; this report §1).
  - The brief's σ path `…/546409d0-…/scratchpad/4569/sigma/` does not exist. Door 4569's diffs are at `…/383a960a-…/scratchpad/4569/sigma/`, and any record that cites them should use that path.
  - The name A7 asks for is `DOCKET-2026-09-25.md:306` (§5).

## Could not verify

- **Journey 4 under N1.** It exists only on main, not at this tree, so I did not run it. Door 4569's caveat for B1 (N1 is unobservable on today's live paths) is a reading, not my measurement.
- **Modules beyond my set under N1.** Under N1 I ran the 26 E\* modules and journeys 1, 2, 3 and 5 (30 modules). Door 4569's other 35 modules under N1 are its measurement, not mine.
- **Main's E\* under any σ.** No E\* module at main's bytes (`3978695a`, with its changed `test_living_loop.py` and `worker.py`) was run under any σ.
- **CI's interpreter.** Every run of mine used the local `python3` (`Python 3.14.3`); CI installs 3.12. A local green is not a CI green.
- **The four-way merged full-loop test** (A3): not run.
- **Row 12** (`test_freeze::…ON_CONFLICT_DO_NOTHING_records_NOTHING`) stays as door 4569 left it: "nothing caught" rests on a reading of `0083`, not a measurement. I did not construct a σ for it.
- **J1 and the db-apply oracle row.** Not run under J1: it is the oracle's, and a door does not run it.
- **The revert** (`git revert 2e411352`, then `beadafd0`): judged by construction (test files only), not executed.

## Cost

- **Tokens:** about 265,000. This is from this session's context counter: 14,987,334 at the brief's read, about 14,722,000 at this writing. It is not a billing figure.
- **Tool uses:** about 65, counted by hand, so an estimate.
- **Wall time:** 21:25:41Z → about 22:30Z, about 1 h 5 min (`date -u` at the start and before writing).
- **Machine time** (serial, worker 4582):
  - N1: about 12 min (T + 30 modules).
  - B2: 21:41:35Z → 21:52:08Z.
  - M1: → 22:03:07Z.
  - J1: → 22:04:59Z.
  - L1: → 22:09:35Z.
  - Five fold σ: → 22:12:44Z.
  - The one-process suite: 22:12:44Z → 22:19:02Z (6 min 18 s).
  - The still-deleted sweep, a control plus three σ: 22:19:17Z → 22:24:04Z.
  - In all, 14 runner invocations with a σ or a control, plus one suite run.
- **Agents spawned:** none. **Deliberately not delegated:** everything, because the brief forbids it.

SAFE

## Re-check of b7bc2e7f

*Appended 2026-09-25 22:57Z (2026-09-26 04:27 IST, from `date -u`) at the coordinator's message. Nothing above this heading is edited. The `SAFE` line above is my verdict on `2e411352`; my verdict on `b7bc2e7f` is this file's last line. The re-check ran in a fresh detached throwaway worktree at the same path, now removed, on container `spine-intake-test-pg-4582`. Scripts and outputs are under `4582/r2/`, copies of §1–§4's scripts with the tip changed to `b7bc2e7f` (`sigrun.py`, `byteeq.py`, `removed.py`, `suite.py`, `suite_run.py`, `walls.py`, `queue.sh`, the `*.out` files and `r2/logs/`). I spawned no agents.*

### R0. The bytes

- **Pinned** (22:39:55Z, after `git fetch`): `origin/claude/batch-engine-4574` = `b7bc2e7f712cbf570b057e6a29ceea8caca9a788`, whose parent is `2e41135207607c9c8f78b5f4e931990b832d2fa3`. Merge-base with main: `96a6c051`.
- **The new commit** (`git diff --numstat 2e411352 b7bc2e7f`): `test_criteria_dedupe.py +13/−0` and `test_full_loop_rehearsal.py +13/−13`.
- **The branch over `96a6c051`:** `18 files changed, 124 insertions(+), 597 deletions(-)`. The name filter `grep -vc '^packages/spine/tests/test_[a-z0-9_]*\.py$'` gave `0`, so it is still test files only.

### R1. Row 25: byte-equal, red under M1, green without

**Byte-equal.** By `4582/r2/byteeq.py` (my own extraction, from `git show`):
- `row 25 test_criteria_dedupe::Dedupe.test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT base=46-57 tip=46-57 lines=12 sha256/16 base=08967ffea170bdfc tip=08967ffea170bdfc EQUAL=True`.
- The other six rows print the same sha16s as in §2, and the script ends `ALL SEVEN EQUAL`.
- Dedupe's method order is the base's, minus the two tests still removed (`DEDUPE_PUTS…` and `A_LATER_REASON…`).
- The holds header and the posture file are unchanged from §2.

**Under D4569-M1 at this tip** (`r2/M1.out`; the with-σ sha256 is `395e1da2…`, the same as in §1):
- Row 25 is red at `test_criteria_dedupe.py:55`, `self.assertEqual([p.member_ref for p in people],`, with `Lists differ: ['member-1', 'member-1', 'member-2'] != ['member-1', 'member-2']`.
- `test_criteria_dedupe` as a whole: `Ran 14`, `failures=3`, namely rows 25 (`:55`), 20 (`:133`, `3 != 1`) and 23 (`:69`, `3 != 1`).
- `test_full_loop_rehearsal` is **OK** under M1.
- After the restore (`RESTORED-OK`, sha256 `2e243784…a461808`), rows 25, 20 and 23 each print `Ran 1 test … OK`.

### R2. The comment block, for all nine names

The block at `b7bc2e7f` is `test_full_loop_rehearsal.py:631-653`. I checked every claim in it against a run at this tip; each restore was `RESTORED-OK`.

**The four names still under "FOLDED…each σ that reddened these tests reddens this one"** (rows 22, 19, 26 and 27; they appear nowhere else in `packages/spine/tests/`):

| row | σ | FL at `b7bc2e7f` |
|---|---|---|
| 22 | G2b-279 | red `:629`, `1 != 4 : the audience is not the hall's four residents` |
| 22 | G2b-278 | ERROR `:624`, `ValueError: the graph release is missing…` |
| 22 | D4569-B1 (dedupe drops `coverage_gap`) | red at the moved (d) `:679`, the sealed payload |
| 19 | G2b-198 | red `:629`, `1 != 4` |
| 19 | D4569-C1 (union drops `coverage_gap`) | red at the moved (d) `:679` |
| 26 | G2b-166 | red at the moved (b) `:669`, `Lists differ: [[''], [''], [''], …` |
| 27 | G2b-177 | ERROR `:624`, `ValueError: this audience names no card and no tenant…` |

- Under N1, B2 and M1, the four still-deleted tests stayed green at base bytes (§3's sweep). So no σ I or door 4569 measured reddens one of them and leaves FL green.
- The claim holds for all four as far as it is measured. Door 4569's §3 caveat stands: row 27's moved (a) cannot be reached by a one-hunk σ.

**The five names under "One shape carried here; the test itself kept … D4569-M1 the first three, D4569-N1 HIGH_NEED…, D4569-B2 DEDUPE_PRESERVES…":**

| σ | the kept test | FL under the σ |
|---|---|---|
| M1 | rows 25, 20, 23 red (R1) | **OK** |
| N1 (`r2/N1.out`) | row 24 red at `:86`, `self.assertTrue(dedupe_recipients(order)[0].high_need)`, `False is not true` | **OK** |
| B2 (`r2/B2.out`) | row 21 red at `:202` (`field='rules_applied'`), `Tuples differ: () != (('contains', 'fwd'),)` | **OK** |

- Each of the three restored tests printed `OK` after its restore.
- **The block is now true for all nine names**, by these runs.
- The ponytail line's shapes also match what bites: several entities (rows 25, 20, 23 under M1), either order (row 24 under N1), non-default fields (row 21 under B2).
- My A2 is cured.

### R3. The corrected count

`4582/r2/removed.py` (an AST count over all 129 modules on both sides) prints `test methods base 2549 tip 2527 (diff 22); removed 22 in 14 modules; added 0`.

I mapped each removed name to its act in maker 4557's §2 table (parsed mechanically, 30 rows):
- `DELETE 15 rows [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 15, 16, 17] modules 11`
- `FOLD 7 rows [18, 19, 22, 26, 27, 28, 29] modules 6`
- `removed 22 modules 14`

**The maker's correction is right:** 22 tests in 14 modules, 15 deleted and 7 folded. Row 25 was a FOLD row.

### R4. The suite and the walls

**The one-process run.** 19 modules, `r2/suite_tip.log`, 22:44:15Z → 22:50:18Z.
- Header: `tip-4582-b7bc modules 129 | shards [22, 22, 22, 21, 21, 21] | check_complete [] | sha16 c1efd675d8ad4feb`.
- Every module OK, `TOTAL-BAD 0`, `suite rc 0`, `container-rm rc 0 | porcelain-empty True`.
- `Ran` per module, in shard order: `test_adapter_sources 16`, `test_campus_window 6`, `test_criteria_expand 27`, `test_graph_release 22`, `test_route 29`, `test_criteria_people 23`, `test_notify_compose 21`, `test_proof_merkle 1`, `test_criteria_seal 34`, `test_console_holds 27`, `test_console_posture 11`, `test_freeze 13`, `test_criteria_declared 24`, `test_full_loop_rehearsal 1`, `test_third_party_verifier 21`, `test_criteria_dedupe 14`, `test_proof_chain 1`, `test_q34_q35 2`, `test_tranche_stop_law 40`.
- **Sum by `awk`: 333**, against maker 4557's 326 (+7: dedupe +5, compose +1, posture +1). Only dedupe moved from §4 (13 → 14).

**The walls** (`r2/walls.out`; each command judged by its own exit status, no pipe):
- `archmap --check`: `byte-equal to regeneration`, rc 0.
- `check_landing --base 96a6c05129f70a03cc4f224ec58ea096cd113305 --head HEAD`: **rc 0**.
  - `3 commit(s)  18 path(s)`; sealed ✓; append-only ✓.
  - `trailers: ✓ 3 commit(s)`, `b7bc2e7` among them, declaring `unattended · rulings 89 99 110 · …`.
  - digests ✓; `person-data: ✓ clean over 124 added line(s) in 9 file(s)`.
  - `✓ all five checks clean`.
- `check_landing --base origin/main --head HEAD`: **rc 1**, `✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD`. By then `origin/main` was `7bd83e50…`, one more commit ("records: part 9 v4 of 2026-09-26…").
  - `git diff --name-only 96a6c051 7bd83e50` gives 54 paths; their intersection with the branch's 18 is 0.
  - `git merge-tree --write-tree 7bd83e50 b7bc2e7f` → rc 0.

**The end state.**
- 12 runner invocations: 10 σ in `queue.sh` plus the 2 journey sweeps in R5. All 12 printed `RESTORED-OK` and `porcelain-empty=True`, and the porcelain was empty before the removal.
- `docker ps -a … | grep -c 4582` → 0, and no process of mine is left running.
- `git worktree remove` → rc 0, and `git worktree list | grep -c door-4582` → 0.

### R5. What main's §8.9 changes

`7bd83e50` appends doctrine §8.9: **E\* = 200**, adding the five journey rehearsals. It says a "nothing caught" row "is measured against E\* as it stands at the batch's landing". Four of the five journeys exist at this tree, and I ran them under the σ that make the five kept dedupe tests KEEP:
- Journeys 1, 2, 3 and 5 are all OK under M1 and under B2 (`r2/JM1.out`, `r2/JB2.out`; restores OK).
- Under N1 they were OK at `2e411352` (§1). The journeys' bytes and the product bytes are identical at both tips.

So rows 20, 21, 23, 24 and 25 stay KEEP under E\* = 200, minus journey 4, which is not at this tree. The wider E\* can only make a kept test redundant; it cannot make a deleted test necessary.

## BLOCKING

**None.**

## Advisory

- **A5. The commit message of `b7bc2e7f` miscounts my advisories.** It says "door 4582's re-check of 2e411352, SAFE with two advisories that the hand takes". My report above carries four (A1–A4), and this commit takes two of them (A1, A2).
  - Its other figures hold by my measurement: 22 tests in 14 modules, 15 deleted in 11 modules, 7 folded, and "all 26 E\* modules green" under M1.
  - The landing body, or the re-cut's message, should read "four advisories, of which A1 and A2 are taken here" (THE_HANDOFF §3.3, §3.18).
- **A6. Re-cut on current main, now `7bd83e50`** (11 commits over `96a6c051`; 54 paths, none shared with the branch; `merge-tree` clean).
  - My A3 stands: re-run the touched modules and `check_landing` against the new base, and run the four-way merged FL (door 4569's A8).
  - Under §8.9, the register entry should measure its "nothing caught" rows (5, 6, 7, 8, 9, 12) against E\* = 200 and name the E where a journey catches one.
- **A7. The comment block cites door ids and σ names** (`doors 4569 and 4582`, `D4569-M1`, `-N1`, `-B2`) whose diffs live only in scratchpads (`…/383a960a-…/scratchpad/4569/sigma/`).
  - The citation resolves for a stranger only when the two door reports land in `evidence/doors/`. The batch's records landing should carry them.

## Could not verify

- **Journey 4 (E\* by §8.9) under any σ.** It is not at this tree, so it was not run. Row 11's L1 and row 13's J1 were not run against journeys 1, 2, 3 or 5 either. Either could only make a kept test redundant, not unsafe.
- **The 26 E\* modules under M1, N1 and B2 at `b7bc2e7f` itself.** Only FL was re-run at this tip. The whole-set runs are §1's, at `2e411352`. Between the two tips only `test_criteria_dedupe.py` (+13) and FL's comment lines (13/13) differ, and no product byte differs.
- **CI's Python 3.12.** Every run here was local `Python 3.14.3`.
- **The four-way merged FL and the revert of `b7bc2e7f`.** Neither was run. The revert is judged by construction: test files only.

## Cost

- **Tokens:** about 7,000 for this re-check, by the session's context counter (14,722,419 at the coordinator's message → about 14,715,000 at this writing). It is not a billing figure.
- **Tool uses:** about 12, counted by hand.
- **Wall time:** 22:39:55Z → about 22:58Z, about 18 minutes (`date -u`).
- **Machine time** (serial, worker 4582):
  - 10 σ runs: 22:41:15Z → 22:44:15Z.
  - The one-process suite: 22:44:15Z → 22:50:18Z.
  - The walls: to 22:50:20Z.
  - The journey sweeps under M1 and B2: 22:50:48Z → 22:53:52Z.
- **Agents spawned:** none. **Deliberately not delegated:** everything, because the brief forbids it.

SAFE

## Confirmation of c5d3222f (maker 4622's restore after bypass door 4571's A5)

*Appended 2026-09-26 09:34Z (15:04 IST, from `date -u`, converted in Python) at the coordinator's message. Nothing above this heading is edited. The two `SAFE` lines above are my verdicts on `2e411352` and `b7bc2e7f`; my verdict on `c5d3222f` is this file's last line.*

*The runs were made in a fresh detached throwaway worktree at `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4582-batch-engine`, now removed, with `SPINE_TEST_WORKER=4582` and container `spine-intake-test-pg-4582`, removed. Scripts, outputs and 57 per-run logs are under `…/383a960a-…/scratchpad/4582/r3/`: `sigrun.py`, `sigrun_multi.py`, `byteeq.py`, `removed.py`, `suite.py`, `suite_run.py`, `walls.py` and `queue.sh`. Maker 4622's σ diffs were copied read-only into `r3/sigma/`, and their sha16s equal the maker's §4.*

*I read maker 4622's report whole, and door 4571's A4, A5 and Could-not-verify. I spawned no agents.*

### C0. The bytes

- **Pinned at 09:03:21Z, after `git fetch`.**
  - `origin/claude/batch-engine-4574` = `c5d3222f64fb6cd54d12f27377b144c956174f0f`, with parent `b7bc2e7f712cbf570b057e6a29ceea8caca9a788`.
  - `origin/main` = `47c82414f79afe2a290f63de1f1d05cc80a4c60f`.
- **`git diff --numstat b7bc2e7f c5d3222f`** → `64	0	packages/spine/tests/test_tranche_stop_law.py`. That is the one file, with 0 deleted lines.
- **The branch over `96a6c051`** → `17 files changed, 124 insertions(+), 533 deletions(-)`.
  - The 17 names filtered by `grep -vc '^packages/spine/tests/test_[a-z0-9_]*\.py$'` → `0`: test files only.
  - It was 18 files at `b7bc2e7f`. `test_tranche_stop_law.py` now equals its base bytes, so it drops out of the diff.

### C1. Byte-equal, by my own proof

`r3/byteeq.py` uses `git show` and extracts each function by `ast`, from its first line through `end_lineno`:

```
TrancheStopLaw.test_the_BY_PATH_LOAD_of_the_harness_stays_TRIPWIRE_FREE base L125-160 tip L125-160 sha256/16 base=8b609a18e6abbc1c tip=8b609a18e6abbc1c EQUAL=True at-b7bc2e7f=False
TestTheScopeDisclosureAgainstTheReference._reference_sites base L412-423 tip L412-423 sha256/16 base=d235d1e91295564f tip=d235d1e91295564f EQUAL=True at-b7bc2e7f=False
TestTheScopeDisclosureAgainstTheReference.test_the_REFERENCES_class_set_has_not_drifted_under_the_pin base L425-437 tip L425-437 sha256/16 base=9937b5bb793f9e4a tip=9937b5bb793f9e4a EQUAL=True at-b7bc2e7f=False
method order tip == base: True | methods base 49 tip 49 b7bc2e7f 46
whole file byte-equal base == tip: True
ALL THREE EQUAL
```

**The count.** `r3/removed.py` runs an AST count over all 129 modules on each side: `test methods base 2549 tip 2529 (diff 20); removed 20 in 13 modules; added 0`. I mapped each removed name to maker 4557's §2 act, parsed mechanically:
- `DELETE 13 rows [1, 2, 3, 4, 5, 6, 9, 10, 12, 14, 15, 16, 17] modules 10`
- `FOLD 7 rows [18, 19, 22, 26, 27, 28, 29] modules 6`
- `removed 20 modules 13`

This equals maker 4622's §6: "20 tests in 13 modules: 13 deleted and 7 folded". The share restores 9 byte-equal to `96a6c051`: rows 11, 13, 20, 21, 23, 24 and 25 (§2 and R1), plus 7 and 8 (above). 20 + 9 = 29.

### C2. Red first on `c5d3222f`'s bytes, green without

Each σ was applied at the tip with `git apply`. Each test ran alone in its own process, and the module and the other `corpus_harness` readers ran whole. Each σ was reverted by `git checkout --` and its full sha256 compared (`r3/E7.out`, `r3/E8.out`).

**A5-E7** (`corpus_harness.py:120` gains `from packages.spine.tests import db_util  # noqa: F401`; diff sha16 `c95dbaee2f9765d2`; one hunk):
- sha256 `36657fe8…` → `1b6b550c…` → `36657fe8…` `RESTORED-OK`.
- Row 7 `…BY_PATH_LOAD…` alone: red at `test_tranche_stop_law.py:153` `self.assertEqual(`, with `Lists differ: ['120: from packages.spine.tests import db_util  # noqa: F401'] != []`.
- Green after: `Ran 1 test … OK`.
- `test_tranche_stop_law` whole: `Ran 42`, `failures=1` (T alone).
- `test_corpus` `Ran 53` OK; `test_damper` `Ran 60` OK; `test_session_tool` `Ran 186` OK.

**A5-E8** (`corpus_harness.py:2153-2156`: `disagreements()` loses its `degraded` class; `f6428c5e195bd64a`; one hunk):
- sha256 `36657fe8…` → `5347011d…` → `36657fe8…` `RESTORED-OK`.
- Row 8 `…REFERENCES_class_set…` alone: red at `:430` `self.assertEqual(`, with `12 != 13 : \`corpus_harness.disagreements\` gained or lost a disagreement class. …`.
- Green after.
- The module whole: `Ran 42`, `failures=1` (T alone).
- `test_corpus`, `test_damper` and `test_session_tool`: all OK.

Both with-σ sha16s equal the maker's §3 (`1b6b550c0ed227da`, `5347011dca97f9e2`).

### C3. The four rows kept deleted (5, 6, 9, 12), re-driven by my own hand

**The method.** Each deleted test ran alone on `96a6c051`'s bytes of its module: the module file was swapped in with `git checkout 96a6c051 -- <file>` for that one run and swapped back, and the diff asserted clean. Everything else was at the tip.
- **Control, no σ** (`r3/CTRL.out`): all four OK.
  - rows 5, 9 and 12 each `Ran 1 test … OK` (about 16 s);
  - row 6 `Ran 1 test in 0.000s / OK`.

| row | σ (diff sha16) | T alone at base under σ | at the tip under σ | refused before and by nothing after? |
|---|---|---|---|---|
| 5 `test_criteria_expand…A_REPEATED_SEED_IS_ONE_SEED` | A5-E5 `criteria/expand.py:339` frontier keeps duplicates (`de6f7f821d9377da`) | `Ran 1 test in 16.609s / OK` (green) | not needed | **No.** T is green before. By reading, `seen` is a dict keyed by node (`expand.py:335-339`) and `reached = tuple(sorted(seen.values(), …))` (`:470`), so a repeated seed cannot change `reached` in one hunk. I found no σ of this class that reddens T. |
| 9 `test_graph_release…CONJECTURE_must_say_how_it_was_PRODUCED` | A5-E9a `0036:105` `OR TRUE` (`9bcd1c15246dc807`) | `Ran 1 test in 16.021s / OK` | — | **No** (see the two-hunk run below) |
| 9 | A5-E9b `0037:41` `OR TRUE` (`8a26578d3e01adbe`) | `Ran 1 test in 15.439s / OK` | — | — |
| 9, both hunks together (mine, `r3/E9ab.out`; two hunks, outside the one-hunk rule) | E9a + E9b | **red** at base `:426` `with self.assertRaises(psycopg.errors.CheckViolation):` → `CheckViolation not raised` | the kept `…CONJECTURE_must_carry_ALL_THREE_companions` is **red on all three subtests** (`:439`, `missing='method_model'`, `'confidence'`, `'expiry'`); `test_graph_release` whole `Ran 22`, `failures=3` | **No.** Even the two-layer failure is refused after the batch, by a kept sibling. |
| 12 `test_freeze…ON_CONFLICT_DO_NOTHING_records_NOTHING` | A5-E12 `0083:239` `IF TG_WHEN = 'AFTER' OR TG_OP = 'INSERT'` (`27f2b32716905ea2`) | `Ran 1 test in 15.757s / OK` (green) | — | **No** by the one-hunk rule. The two-hunk failure (a BEFORE-INSERT seat plus this branch) was not constructed. It is door 4571's A4 doctrine question and is listed below under Could not verify. |
| 6 `test_adapter_sources…test_the_adapter_directory_is_there` | tree σ: `session/harness` renamed aside and back; `git diff --quiet HEAD -- session/harness` → `RESTORED-OK` | **red** at base `:273` `self.assertTrue(`, `False is not true : session/harness/ is missing: …` | `test_adapter_sources` whole `Ran 16`, `failures=2`: the kept `test_every_claim_carries_a_source` (`:310`) and `test_the_population_is_the_whole_section` (`:293`, `aider.md missing`). `test_session_tool` `Ran 186` OK. **All 30 E\* modules present at this tree** (the 26 of §1 plus journeys 1, 2, 3 and 5) OK. After: `test_adapter_sources` `Ran 16` OK. | **No.** The failure is refused after the batch by two kept siblings. |

- **Result.** None of the four is a failure the suite refused before and refuses by nothing after, by my runs (and by reading for row 5).
- Every σ printed `RESTORED-OK`. Across the round, 8 σ applications, and 9 runner invocations with the control, all printed `porcelain-empty=True`.

### C4. My readings (stated as readings, not measurements)

**(a) A σ in `packages/spine/tests/corpus_harness.py` confers signal, and rows 7 and 8 are rightly restored, not merely "in the safe direction".**
- Doctrine §1 speaks of "product bytes". But §8.1's ruling on G7 ("oracle + tooling") put that group's tooling and oracle code under the method: "sabotages of `evals/check_landing.py`, … `tools/session.py` are allowed only in the group's scratch worktree and never land". Rows 7 and 8 are G7 rows, so their C(T) is tooling.
- `corpus_harness.py` is not incidental test support. Its header opens "AC-6's GOLDEN CORPUS — the cases, their contract, and the grading law", and `evals/tranche/run_tranche.py:140-141` loads it by path.
- E8 removes a whole disagreement class (`degraded`) from that grading law. E7 makes the by-path load execute the tests package.
- Under each σ, the restored test is the only red I found. The module's other 41, `test_corpus` (53), `test_damper` (60) and `test_session_tool` (186) all stay green.
- Whether row 8 is also a §5 carve-out, as the only witness of the AC-6 grading law's shape, is the hand's to rule. I note it and do not decide it.

**(b) Row 6's tree σ is not a σ by §1's letter.** A renamed directory of adapter markdown is neither one hunk nor product.
- As a measurement, it shows that T's failure is still refused after the batch, but only by two kept siblings of its own module, which are not E\*.
- The maker keeps row 6 deleted as "redundant with its kept siblings". That is the opposite of the hand's reading for rows 20, 21, 23, 11 and 25 (`DOCKET-2026-09-26.md:24`: "a kept test outside E\* does not make T redundant — S2 counts E\* only").
- The two stances are consistent only if the tree σ is not a σ. Then row 6 is "nothing caught" by §1, which is G7's own line ("nothing caught by any one-hunk σ; the module's three kept tests red on the same absence").
- Doctrine §8.9 on main adds only: "The hand did not read the doctrine to say that kept tests outside E\* confer no signal."
- Not blocking: the failure is still refused after. Advisory A8.

### C5. The suite and the walls

**The one-process run.** 19 modules in shard order, `r3/suite_tip.log`, 09:23:00Z → 09:28:36Z.
- Header: `tip-4582-c5d3 modules 129 | shards [22, 22, 22, 21, 21, 21] | check_complete [] | sha16 c1efd675d8ad4feb`.
- All 19 OK, `TOTAL-BAD 0`, `suite rc 0`, `container-rm rc 0 | porcelain-empty True`.
- `Ran` per module: `test_adapter_sources 16`, `test_campus_window 6`, `test_criteria_expand 27`, `test_graph_release 22`, `test_route 29`, `test_criteria_people 23`, `test_notify_compose 21`, `test_proof_merkle 1`, `test_criteria_seal 34`, `test_console_holds 27`, `test_console_posture 11`, `test_freeze 13`, `test_criteria_declared 24`, `test_full_loop_rehearsal 1`, `test_third_party_verifier 21`, `test_criteria_dedupe 14`, `test_proof_chain 1`, `test_q34_q35 2`, `test_tranche_stop_law 42`.
- **Sum by `awk`: 335**, which is R4's 333 + 2 (`test_tranche_stop_law` 40 → 42). Nothing else moved.

**The walls** (`r3/walls.out`; each command judged by its own exit status, no pipe):
- `archmap --check` → `byte-equal to regeneration`, rc 0.
- `check_landing --base 96a6c05129f70a03cc4f224ec58ea096cd113305 --head HEAD` → **rc 0**:
  - `4 commit(s)  17 path(s)`; sealed ✓; append-only ✓.
  - `trailers: ✓ 4 commit(s)`, `c5d3222` among them, declaring `unattended · rulings 89 99 110 · …`.
  - digests ✓; `person-data: ✓ clean over 124 added line(s) in 9 file(s)`.
  - `✓ all five checks clean`.
- `check_landing --base origin/main --head HEAD` (`47c82414`) → **rc 1**, `✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD`.

**Main has moved 58 commits past `96a6c051`.**
- `git diff --name-only 96a6c051 47c82414` → 133 paths, among them product files: `notify/{compose,send,lifecycle,dispatch,correction}.py`, `api/{app,console_api,session}.py`, `worker.py` and `verifier/verify_libration_export.py`.
- **One path is shared with the branch's 17:** `packages/spine/tests/test_third_party_verifier.py`. Main touched it in `f7e7b424`, `6155c629`, `6775384f` and `854e3f75`, and it holds the G5 fold's RFC 6962 known answers.
- `git merge-tree --write-tree 47c82414 c5d3222f` → rc 0.

**The end state.**
- `git status --porcelain` was empty before the removal.
- `docker ps -a … | grep -c 4582` → 0, and no process of mine is left running.
- `git worktree remove` → rc 0, and `git worktree list | grep -c door-4582` → 0.

**A slip, disclosed.** My runner's `line:` field, for the two base-swapped red runs (row 6 and row 9's two-hunk run), read the line from the tip's file after the swap back, so the logs quote the wrong text. The two lines quoted above were re-read from `git show 96a6c051:<file>` (`:273` `self.assertTrue(`; `:426` `with self.assertRaises(psycopg.errors.CheckViolation):`). The file:line and the assertion messages in the logs are correct.

### C6. The earlier advisories

- **A1 and A2:** cured at `b7bc2e7f` (R1, R2). This commit does not touch them.
- **A3 and A6 (re-cut on current main): they stand, and are now heavier.** Main is 58 commits ahead, with product changes, and shares one file with the branch (`test_third_party_verifier.py`) beside `verifier/verify_libration_export.py` changes. Advisory A9.
- **A4 (records):** stands. The register should now also carry rows 7 and 8's restoration and C4(a)'s reading.
- **A5 (`b7bc2e7f`'s message miscount):** unchanged by this commit.
- **A7 (the comment block cites door ids whose σ live only in scratchpads):** unchanged. The σ this commit rests on are equally scratch-only (`…/4622/sigma/`), and the records landing should carry maker 4622's report and σ.
- **§5's A7 reading (G6a R1, rows 9 and 28):** stands. Row 9's deletion now also rests on C3's measurement (two one-hunk σ green; the two-hunk σ refused by the kept `ALL_THREE`).

## BLOCKING

**None.**

## Advisory

- **A8. Row 6's disposition rests on a reading that the batch applies the other way elsewhere.**
  - Under the tree σ, T is red at base, and at the tip only two kept non-E\* siblings are red: all 30 E\* modules present at this tree stay green (C3).
  - The maker records it as "redundant with its kept siblings". For rows 20, 21, 23, 11 and 25, the hand read a kept non-E\* sibling as not conferring redundancy.
  - Consistent only if a tree σ is not a σ. The register should say which: "nothing caught (no one-hunk σ; a tree σ is refused by two kept siblings)". It should not say "redundant with its kept siblings" as a measured §3 disposition.
- **A9. The re-cut must re-run `test_third_party_verifier`, and the whole 19, on main's bytes.**
  - The G5 fold's known answers (row 29) now sit in a file main changed four times.
  - Main changed the CLI verifier those answers are asserted against.
  - Main changed the notify product code that the row-15, -16 and -17 σ (C26, C27, C16) target.
  - The folds' teeth (§3, and door 4569 §2–§3) were measured on `96a6c051`'s product bytes. Whether each fold's σ still applies and still bites on main's bytes is not established.
- **A10. Maker 4622's register paragraph for the engine should drop "in the safe direction" as the ground for rows 7 and 8, or keep it and add the measurement it rests on.**
  - Each restored test is the only red under its σ across the module, `test_corpus`, `test_damper` and `test_session_tool` (C2).
  - The maker's 34-module reach set is green too (its §4).
  - That is signal under §8.1's G7 ruling (C4(a)), not a precaution.

## Could not verify

- **E7 and E8 over the maker's 34-module reach set.** I ran only the module and the three other modules that name `corpus_harness`. The E\* modules under E7 and E8 are the maker's measurement (`Ran 865 … OK`), not mine.
- **Row 12 under a two-hunk σ** (a BEFORE-INSERT seat plus E12). It was not constructed, so whether a kept test refuses it after the batch is not established. This is door 4571's A4.
- **Row 5 beyond E5.** "No one-hunk σ of the class reddens T" rests on my reading of `expand.py:335-339,470`. It is not a search of every σ.
- **Main's bytes** (`47c82414`) under any σ, the combined four-share batch, and CI's Python 3.12. Every run was local `Python 3.14.3`.
- **The revert of `c5d3222f`.** Judged by construction (one test file, +64/−0), not executed.

## Cost

- **Tokens:** about 80,000 for this round, by the session's context counter (14,706,528 at the coordinator's message → about 14,625,000 at this writing). It is not a billing figure.
- **Tool uses:** about 25, counted by hand.
- **Wall time:** 09:03:21Z → about 09:35Z, about 32 minutes (`date -u`).
- **Machine time** (serial, worker 4582):
  - the queue, 09:06:48Z → 09:28:39Z: 8 σ/control invocations, with row 6's tree σ over 32 modules the longest, then the one-process suite at 09:23:00Z → 09:28:36Z, then the walls;
  - the two-hunk row 9 run, 09:28:47Z → 09:29:35Z.
- **Agents spawned:** none. **Deliberately not delegated:** everything, because the brief forbids it.

SAFE
