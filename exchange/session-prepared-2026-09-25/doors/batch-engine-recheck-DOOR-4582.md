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
