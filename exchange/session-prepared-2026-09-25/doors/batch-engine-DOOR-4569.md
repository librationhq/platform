# DOOR REPORT — the deletion batch, engine share (G2a · G2b · G7 · G6a · G5 · G3a) — door 4569 (maker 4557)

*Door 4569 (Claude Opus 5.5). Brief: `…/546409d0-…/scratchpad/briefs/batch-engine-DOOR-4569.md`. I built none of this unit, made nothing that lands, spawned no agents and wrote nothing in any checkout. Every sabotage σ was applied and restored in my own detached throwaway worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4569-batch-engine` (removed at the end), by my runner `…/383a960a-…/scratchpad/4569/door.py`: it asserts `git status --porcelain` empty before, applies the diff, runs each test id in its own `python3 -m unittest` process (`SPINE_TEST_WORKER=4569`), swaps `packages/spine/tests` to the base bytes (`git checkout 96a6c051 -- packages/spine/tests`) for the "base" runs and back, restores with `git checkout --`, compares sha256/16 and re-asserts an empty porcelain. My σ diffs: `…/4569/sigma/D4569-*.diff`; every run's log: `…/4569/logs/`; every run's summary: `…/4569/*.out`. Written 2026-09-25 19:55Z (2026-09-26 01:25 IST, from `date -u`).*

## 0. The tip and the bytes

- **Pinned at my start** (`git fetch`, then `git rev-parse`, 18:03:21Z): `origin/main` = `96a6c05129f70a03cc4f224ec58ea096cd113305`; `origin/claude/batch-engine-4557` = `beadafd0ee54921c0a309986961cc6921e510624`; `git rev-list --count 96a6c051..beadafd0` → `1`; `git merge-base` → `96a6c051…`.
- **The gate, re-driven.** `git diff --numstat 96a6c051 beadafd0` → 19 paths, every one `packages/spine/tests/test_*.py`; the name list piped through `grep -v '^packages/spine/tests/test_[a-z0-9_]*\.py$'` printed nothing (exit 1); `--stat` → `19 files changed, 118 insertions(+), 710 deletions(-)`. No product file, no migration, no map change.
- `python3 tools/archmap.py --check` at the tip → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc 0.
- `git status --porcelain` → empty at the start, before and after each of my 36 runner invocations (each printed `porcelain-empty=True`), and immediately before the worktree was removed (`wc -l` → 0).
- **Main moved during this review.** `origin/main` is now `e04556f53c33540b384a729d2c4e7f25e55865e0` (4 commits: `b0a3bc54` records part 8 v6, `bc351064` journey 4, `9d8b22ca` a living-loop test fix, `e04556f5` journey 4's door). None touches the 19 files (`git diff --name-only 96a6c051 origin/main` ∩ this branch's list → empty); legacy `git merge-tree 96a6c051 origin/main beadafd0` → 0 conflict markers. The landing must be re-cut on current main (the landing-branch rule); `b0a3bc54` also appended doctrine §8.8 (E\* = 195), which I used below.

## 1. The table checked

**30 rows verified** (17 DELETE, 12 FOLD, 1 STRENGTHEN): for each I read the cited line of the investigator's report and the §5 / open-item line. The removed set equals the table exactly: an AST count of `test*` methods per module, base vs tip, gives **29 removed in 15 modules** (`…/4569/removed.txt`), and it equals the table's 17 DELETE + 12 FOLD names with nothing left over either way.

What each cited line says matches the maker's act for 29 rows. **Mismatches:**
- **Row 14** (`test_q34_q35::…LEAVES_a_notice_whose_clock_has_NOT_passed`): G3a:233 and G3a:368 dispose it "DELETE — nothing caught (provisional on G3b)"; the maker deleted it **naming E** on G3b σ 115 (G3b:1983). The report line does not make that act; the maker's §3 discloses the reading, and I re-drove it: T and E red on the same property (§2).
- **Three citation slips** in the maker's table, rows 11–13: it cites G3a:379, G3a:374, G3a:365; those lines are `display_AGREES`, `three_tenant_acts` (a FOLD row) and `AN_UNCHANGED_EPOCH_PROCEEDS`. The right lines are G3a:380, G3a:372, G3a:364 (the per-test lines 282, 271, 161 it also cites are right).

**The "met" readings this share leans on, each against its source** (maker 4554's lesson):
- **Row 13** (`test_notify_compose::TheSignedContent.test_the_trigger_says_WHY_in_the_catalog`) — G3a:161 and G3a:364: "the σ that could catch it (dropping the comment) is G6's. If G6's ledger shows it reddens T alone, T is KEEP." **Does not hold.** G6b's catalogue has no σ class that edits a COMMENT's text (G6b §0.4 class table), and its Appendix A rows for 0106 (224–229) are CHECK, SEED, RAISE, RAISE, TRIGGER, ALWAYS — the σ G3a named was never run. I ran it: T red alone (B2).
- **Row 11** (`test_console_posture::…campus_that_never_threw_its_switch_is_OPEN`) — G3a:282/380, closes on G4a/G3b. **Does not hold as a measurement:** G4a's five posture σ (G4a:242-246, 173–177) never invert the missing-campus-row default. I ran that σ: T red, every covering E\* module green, and five kept `test_console_posture` tests red (A4).
- **Row 12** (`test_freeze::…ON_CONFLICT_DO_NOTHING_records_NOTHING`) — G3a:271/372, closes on G6 (0083). G6b's classes only relax laws ("every other σ relaxes a law", G6b §0.4), and T guards against over-recording, so G6 silence is not a measurement. My reading of `0083` (the episode writer is `IF TG_WHEN = 'AFTER'` at `:239`; the global row's only BEFORE seat is `BEFORE UPDATE` at `:359-362`) is that no one-hunk σ makes a `DO NOTHING` insert record an episode. **Not measured** (Could not verify).
- **Row 10** (`test_proof_chain::…THE_WALK_FOLDS_INTO_A_CHAIN_THAT_RECOMPUTES`) — G5:64-70 and G5:756, conditional on G3a. G3a ran 31 σ on a reduced set that never included `test_proof_chain` (G3a §1), among them the `draft.py` σ DR3–DR8 that reddened no E\*. Silence there is unmeasured. By reading, `_estimate_and_guide` (`notify/draft.py:144-195`) stages no event and its CAS on `base = active` misses T's `triaged` card, so DR3/DR4 cannot reach T; I did not examine the others (A6).
- **G2b rows 1, 3, 4, 5, 19–27** — conditional on G5's tenancy σ 001–003, whose per-test reds are lost (G5:777-779 give only counts: 1, 2, 1 red, 0 E\*). G2b §4 item 2 says this is "an expectation, not a measurement". The batch list (line 49) takes these as met where silent. That is the hand's reading and it binds. By reading it holds: 002/003 remove refusals these tests never trigger.
- **Row 18** — G2b:271 ("C(T) runs no G2b function") holds. The G5/G4b silence is a reading only.
- **KEEP-side readings in the maker's §3** (these leave tests, so they are conservative):
  - `test_epoch_hold::NullClockRows.test_a_NULL_clock_row_on_an_ACTIVE_notice_is_swept` "KEEP. G6b σ 003 … with no E\* red" is **contradicted**. The raw ledger `4539/ledger/G6b-003-…json` key `ecore` shows 5 named E\* red: living loop ONE_INCIDENT, EXPIRED_APOLOGY, LOOP_ENDS, RAIL_REFUSES, and the full loop. G6b §2.2 says the same ("σ 3: … 7 E\*-core tests, including all 5 named E\* tests there"), and so does Appendix A row 3.
  - The KEEP readings via σ 135/137 (`bare_sql_flip`, `one_GLOBAL_upsert`) and σ 141 (`three_tenant_acts`, `campus_freeze_carries`, `OPEN_switch`) rest on E\*-core **never having run** on those σ: `ecore` is absent, and the Appendix A flag is `-`. "No E\* red" there is not a measurement (A5).
  - The readings via σ 002 and 009 (ecore green) and σ 140 (`s`, G6b's stated tgenabled argument) hold.

## 2. Red-first, re-driven (every FOLD, plus six DELETE rows)

"base" = T's and E's pre-batch bytes (96a6c051); "tip" = the maker's bytes (T gone, folds in). The σ diffs are the investigators' own (`4541/sigma`, `4542/sigma/<id>/`, `4538/sigma`, `4518/diffs`), except G5-007/008/034 and G3a-C16/C26/C27, which are the maker's re-creations (`4557/sigma/`; §5 item 2). Each restore was sha-checked, and the values match the maker's §6.3 table: `route/apply.py 0bfd1c908fae178e`, `criteria/people.py 2e243784c103a2cf`, `0005 af116937959cdf5b`, `store/merkle.py 23d7b7a6004f3ed8`, `store/fold.py ede317e4306685c7`, `notify/lifecycle.py 17caee40a7731f1b`, `notify/compose.py 0166ab18ec259534`, `window.py 9196d626e9eb813b`.

| row (act) | σ | T at base — failing line | E at base — failing line | E on the maker's bytes (T gone) |
|---|---|---|---|---|
| 18 FOLD `test_route…card_MOVE_and_its_EVENT_are_atomic` | G2a-042 (refusal swallowed) | `test_route.py:625` `AssertionError: ValueError not raised` | `test_console_holds.py:888` `200 != 409 : {"disposed":"not_campus",…}` | `:888` same (the refusal leg; same property: the engine's refusal reaches the caller) |
| 19 FOLD `…UNION_ADDS_TO_WHAT_STEP_3_FOUND` | G2b-198 | `test_criteria_declared.py:143` `1 != 2 : the union dropped the people step 3 had already found` | FL `:614` `1 != 4 : the audience is not the hall's four residents` | FL `:629` same |
| 20, 23, 25, 24 FOLD (dedupe) | G2b-206 (first reason only) | `test_criteria_dedupe.py:148` `1 != 3`; `:70` `['sis.housing'] != [3 sources]`; `:57` `1 != 2`; `:86` `False is not true` | FL `:783` `…the resident who DECLARED this building blocks them opened ORDINARY…` | FL `:661` (moved (b)) `Lists differ: [[…]] != [[…, '…']]` |
| 21, 22 FOLD | G2b-278 (dedupe rebuilds the Audience) | `test_criteria_dedupe.py:232` 14 subTests, e.g. `(field='coverage_gap') () != (('role', None),)`; `:139` same | FL `:609` ERROR `ValueError: the graph release is missing…` (`people.py:1009`) | FL `:624` same ERROR |
| 22, 25 FOLD; 2 DELETE | G2b-279 (one person kept) | `:138` `1 != 2`; `:55` `['member-1'] != ['member-1','member-2']`; `:181` `1 != 2` | FL `:614` `1 != 4` | FL `:629` `1 != 4` |
| 24 FOLD `…HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP` | G2b-280 (always high) | `:87` `True is not false : high_need is set for someone no reason flagged` | FL `:814` `'rehearsal-nadia' != 'rehearsal-wren'` | FL `:667` (moved (c)) `[True, True, True, True] != [False, False, False, True]` |
| 24 FOLD | G2b-200 (all, not any) | `:86` `False is not true` (both orders) | FL `:783` (as 206) | FL `:667` `[False, False, False, False] != [False, False, False, True]` |
| 26 FOLD `…A_TIED_SORT_KEY…` | G2b-166 (ref blanked) | `test_criteria_people.py:339` `1 != 2 : both slots hold the same row…` | FL `:677` ERROR `psycopg.errors.InvalidTextRepresentation: invalid input syntax for type uuid: ""` (`notify/send.py:463`) | FL `:661` (moved (b)) `[[''], [''], [''], ['', …]] != […]` |
| 27 FOLD `…CARD_BINDING_SURVIVES…` | G2b-177 (card id blanked) | `test_criteria_people.py:433` `'' != '00000000-0000-4000-8000-00000000c001'` | FL `:609` ERROR `ValueError: this audience names no card and no tenant…` (`people.py:732`) | FL `:624` same ERROR |
| 28 FOLD `…DERIVABLE…` | G6a-S51 (connects_to loses `expands`) | `test_graph_release.py:813` `1 != 0 : an edge type carries NO \`expands\` law…` | FL `:609` ERROR `ValueError: ratified edge types ['connects_to'] carry a mark this engine does not know how to honour…` | FL `:560` (moved ⓪) `1 != 0 : an edge type carries NO \`expands\` law…` |
| 29 FOLD `…RFC6962_known_answers` | G5-007 (children swapped) | `test_proof_merkle.py:149` `… : MTH of two leaves is not node(a,b)` | verifier `:779` `1 != 0 : RED [merkle]: card … — no checkpoint carries this card's recomputed Merkle root` | `:779` same |
| 29 FOLD | G5-008 (one leaf re-hashed) | `:148` `… != b'aaaa…' : MTH of one leaf is the leaf` | `:779` RED [merkle] | `:779` same |
| 1 DELETE `…HIGH_NEED_COMES_FROM_THE_ONTOLOGY…` | G2b-188 | `test_criteria_declared.py:111` `[False, False] != [True, True]` | FL `:783` `…most-at-risk mark did not survive to the seat` | FL `:667` `[False, False, False, False] != […, True]` |
| 3, 4 DELETE (seal) | G2b-210 | both ERROR at `test_criteria_seal.py:93` `ValueError: threshold 'doubt_expansion_ceiling' is shaped like a \`not_consumed()\` declaration but does not declare anything…` | (not run at base) | FL `:624` same ERROR (both only crash — G2b's stated DELETE line) |
| 10 DELETE `test_proof_chain` | G5-034 (row_hash unchained) | `test_proof_chain.py:185` `seq 2: sha256(prev‖canonical) does not reproduce row_hash…` | (not run at base) | verifier `:779` `RED [chain]: event seq 2 — row_hash is not sha256(prev ‖ canonical)` |
| 14 DELETE `…LEAVES…` | G3b-115 (sweeper expires the not-yet-due) | `test_q34_q35.py:196` `'expired' != 'notice_active'` | (E unchanged by the batch) | living loop `:1322` `0 != 1 : the fixture's own premise is gone: the notice is not active…` (the ordinary active notice was expired early — T's property); ONE_INCIDENT `:794` red too |
| 15 DELETE `…BINDS_THE_CURRENT_ASSESSMENT…` | G3a-C26 (binds the oldest) | `test_notify_compose.py:517` `8 != 12 : the approval sealed the STALE count…` | FL `:917` `4 == 4 : the resident who moved out is still in the follow-up's audience…` | FL `:987` same |
| 15, 17 DELETE | G3a-C27 (digest is not the commitment) | `:793` `… : the approval does not bind the snapshot it was shown`; `:521` `… : the digest binds a snapshot that is not the current one` | FL `:657` `… : the approval does not bind the audience the machine sealed` | FL `:727` same |
| 16 DELETE `…NEEDS_AN_ASSESSMENT_TO_BIND` | G3a-C16 (refusal removed) | `test_notify_compose.py:546` ERROR `TypeError: 'NoneType' object is not subscriptable` (`compose.py:738`) | (not run at base) | `test_console_reject.py:177` (`_approve`) ERROR, same TypeError at `compose.py:738` |

**Result.** On every investigator σ, T went red at base and E went red at the tip with T gone. No deletion's E fails to redden under its own σ. In 7 of the 13 fold-σ runs (042, 198, 279, 278, 177, 007, 008), E reddens at a pre-existing assertion or crash. For those I drove the moved assertion itself (§3).

## 3. The folds' teeth — one sabotage of my own per moved assertion

| moved assertion | my σ (one hunk) | E on the maker's bytes | pre-fold E | T at base |
|---|---|---|---|---|
| console_holds: a refused act stages no event | D4569-A `route/apply.py` a refused act stages its word | **red** `test_console_holds.py:895` `Lists differ: ['report.dispositioned'] != []` | green | red `test_route.py:630` `Lists differ: [('route.resolved', …)] != []` |
| FL ③(b) reasons per person, in order | D4569-D1 dedupe reverses each person's reasons | **red** FL `:661` | green | red `test_criteria_dedupe.py:70` (order) |
| FL ③(c) high-need marks | D4569-E1 `any(… for r in recipients)` (every person high if anyone is) | **red** FL `:667` `[True, True, True, True] != [False, False, False, True]` | red `:814` | green |
| FL ③(d) the sealed payload (coverage gap) | D4569-B1 dedupe drops `coverage_gap` | **red** FL `:671` | green | red `:232`/`:139` |
| FL ③(d) via the union | D4569-C1 union drops `coverage_gap` | **red** FL `:671` | green | red `test_criteria_declared.py:148` |
| FL ③(a) the card binding | none reachable: every σ of the binding I found is refused upstream (dedupe's refusal `people.py:732`, the snapshot's FK) before the seal | not driven | — | — |
| FL ⓪ every edge type has an `expands` law | D4569-G1 `0005`: `group_covers` key typo `"expand"` | **red** FL `:560` | ERROR `expand.py:198` | red `:813` |
| verifier: RFC 6962 known answers against the CLI's `merkle_root` | D4569-H12 CLI **and** producer split off by one (`k*2 < n-1`), agreeing with each other | **red** `test_third_party_verifier.py:796`, subTests n=3 and n=5 `MTH of 3 leaves is not RFC 6962's split` | **GREEN** | red `test_proof_merkle.py:151` |

The CLI-only (D4569-H1) and producer-only (D4569-H2) variants are caught earlier, at `:779` `RED [merkle]`. Every moved assertion I could reach bites. (a) cannot be reached by a one-hunk product σ.

**Beyond the moved assertions: does E carry T's whole property?** I probed the shapes FL's one walk does not take:
- **D4569-N1** `people.py:712` `high_need=any(r.high_need for r in rs)` → `high_need=rs[-1].high_need`. Row 24's T is red at base (`test_criteria_dedupe.py:86`, subTest `order=[True, False]`, `False is not true`). On the maker's bytes **65 modules are green**: the 25 E\* modules whole, journeys 1/2/3/5, and every test module whose text names `high_need`, `declared_dependencies`, `dedupe`, `assess_and_draft`, `union_declared` or `reassess_notice` (`git grep -l`, listed in `dN1.out` and `dN1b.out`). → B1.
- **D4569-B2** dedupe drops `rules_applied`. Row 21's T is red (`:232` `field='rules_applied'`). All 25 E\* modules are green, and the kept `test_criteria_seal::…NO_KEY_ESCAPES_THE_CONTENT_LAW` is red (`:373` `ValueError not raised`). → A2.
- **D4569-M1** dedupe groups per (member, entity). Rows 20 and 23 are red (`:147` `3 != 1`; `:69` `3 != 1`). All 25 E\* modules are green. Four kept `test_criteria_seal` tests and two kept `test_notify_compose` tests are red (e.g. `:591` `3 != 2 : the sealed count is REASONS…`). → A2.

## 4. LEFT rows checked (the stated reason against its source)

- `test_route::…unresolvable_route_seals_route_exception_with_its_path` — KEEP by G2b:267 ("red on σ: 8†, 19°"; ° = no E\* runs the code). **Holds.**
- `test_route::…statespec_REFUSES_routing_from_a_state_it_does_not_rule` — KEEP by G2b:268 ("269\*"). **Holds.**
- `test_workorder::…FOREIGN_closed_at_acknowledged_WALKS_THROUGH_in_progress` — KEEP by G2b:289 ("8†, 18\*, 43\*, 44"). **Holds.**
- `test_console_posture::…LAST_BEAT_is_served_and_ABSENCE_is_a_VALUE` — G4a σ 176: raw `g4a/ledger.jsonl` `estar_red: []`. Its living-loop red is `test_the_BEAT_RECORDS_ITS_OWN_LAST_BEAT`, which is not in `estar.json`. **Holds.**
- `test_q34_q35::…SWEEPER_expires_a_notice_on_the_human_set_clock` — G3b σ 116: `results/G3b-116…/p3_test_q34_q35.json` has it FAIL and every other covering module (including all 19 living-loop tests) ok. **Holds.**
- `test_epoch_hold::NullClockRows…` — G6b σ 003. **Does not hold** (E\* red; §1).
- The fixture-routing claim (maker §4.1) that the living loop reads only `(base, resolve)`, after the beat that routes and drafts: `test_living_loop.py:688-705`. **Holds.** So `target_state` was rightly not folded.
- The literal test (maker §4.4): `4542/ledger2.jsonl` shows REFINEMENT σ 082–086 with phase A = `test_assignment`, `test_statespec` only, and B and C empty. **Holds.**

## 5. The maker's open concerns, judged

1. **§4.8 — "6 of the 13".** The list names **seven** σ (042, 198/279, 278/177, 007/008), and the "moved assertion fired" list names six including σ 188, which is a DELETE row's σ, not a fold's. Each was driven through its moved assertion (§3):
   - 042 → D4569-A bites.
   - 198 → C1 bites.
   - 279 → D1 bites (b); B1 bites (d).
   - 278 → B1 bites for `coverage_gap`; B2 shows (d) cannot see a dropped field whose FL value is the default.
   - 177 → (a) not reachable.
   - 007/008 → H12 bites while pre-fold E stays green.
2. **§4.7 — the re-created σ against the appendix sentences.** All six are the same sabotage.
   - G5-007: "interior node children swapped" = `node_hash` `left + right` → `right + left`.
   - G5-008: "a one-leaf root re-hashed instead of the leaf itself" = `n == 1` returns `sha256(leaf)`.
   - G5-034: "row_hash no longer chains prev (sha256(canonical) alone)" = exactly that.
   - G3a-C16: "no-assessment refusal removed" = `if snap is None:` → `if False:`.
   - G3a-C26: "`NEWEST_SNAPSHOT` … binds the OLDEST" = `DESC` → `ASC`.
   - G3a-C27: "`snapshot_digest` is not the snapshot commitment" = the commitment replaced by `artifact_hash(artifact)`.
3. **§4.5 — `display_AGREES` LEFT: right.** `console_api.py:378-382` and the module header `test_console_posture.py:4` both name it. It is also the kept test that caught my σ D4569-L1 (`:149`, `[seeded — neither switch thrown] the rail says sends_open=False while the fence says True`). I agree with the hand's reading.
4. **The STRENGTHENED assertion.** One word, `"timezone"` → `"no timezone"`, plus a 4-line comment (`test_campus_window.py`, one hunk, +5/−1). It turns the test into the witness of σ 083, the no-timezone refusal disabled.
   - Red-first, re-driven: σ G2a-083 → tip red at `:132` `'no timezone' not found in "the tenant's timezone None is not an IANA zone this clock can read…"`; the base bytes under σ 083 are **green**.
   - No other test in the module changed: Ran 6 before and after.
5. **§4.4 — the literal test LEFT: right.** No REFINEMENT σ ever ran `test_route` (§4).
6. **§4.6 — rows resting on G3a's "nothing caught" alone:** rows 11, 12 and 13 (row 14 was converted by G3b σ 115). My measurements:
   - Row 13: B2.
   - Row 11: A4.
   - Row 12: not measured.

   Rows 15–17 rest on G3a's re-made C16/C26/C27, which I re-drove (§2). Row 10 and the G2b rows rest on G3a's silence as a condition (§1).
7. **The §8 open concerns, one by one:**
   - 8.1 (landing beside 4555/4556/4554): the hunks are distinct (item 8).
   - 8.2 (one E carries ten folds): agreed. FL now pins the whole `impact.assessed` payload. It also walks one shape (one entity, declaration last, FL's field values), which is where B1 and A2 come from.
   - 8.3 (six rows left): I agree with leaving all six.
   - 8.4 (σ 045 unwitnessed): out of this unit's scope; agreed.
   - 8.5 (re-created σ): compared in item 2, same sabotage.
8. **Merge overlap.** Hunks in base coordinates:
   - `test_full_loop_rehearsal.py`: this share inserts after 549 (+15) and after 615 (+55). 4555 inserts after 176, 196 and 604 (+50). 4556 inserts after 186, 638 (+18) and 845 (+14). 4554 inserts after 675 (+9).
   - `test_console_holds.py`: this share replaces 890–891. 4556 deletes 371–392 and 404–416 and inserts after 752.

   Legacy `git merge-tree 96a6c051 beadafd0 <other>` gives **0 conflict markers** for each of 4555, 4556 and 4554. The hunks are **distinct**. 4555's ② block, read, is SELECTs only. The four-way merged FL was not run.

## 6. The suite after

Partition by import of `evals/statespec_shards.py` (`discover`, `partition(m, 6)`, `check_complete`; its `main` not run): `modules 129 | shards [22, 22, 22, 21, 21, 21] | check_complete [] | sha16 c1efd675d8ad4feb`, identical at base and tip and identical to the maker's line. The 19 touched modules ran **in one process**, in shard order, one `TextTestRunner` per module (`…/4569/suite.py`, logs `suite_base.log` and `suite_tip.log`). A first attempt failed to import (`No module named 'packages'`: the script's `sys.path` lacked the worktree root). It is kept as `suite_*.failed-import.log`, cured, and re-run.

| shard · module | base "Ran" | tip "Ran" | maker before → after |
|---|---:|---:|---|
| 1 · test_adapter_sources | 17 | 16 | 17 → 16 |
| 1 · test_campus_window | 6 | 6 | 6 → 6 |
| 1 · test_criteria_expand | 28 | 27 | 28 → 27 |
| 1 · test_graph_release | 24 | 22 | 24 → 22 |
| 1 · test_route | 30 | 29 | 30 → 29 |
| 2 · test_criteria_people | 25 | 23 | 25 → 23 |
| 2 · test_notify_compose | 24 | 20 | 24 → 20 |
| 2 · test_proof_merkle | 2 | 1 | 2 → 1 |
| 3 · test_criteria_seal | 36 | 34 | 36 → 34 |
| 4 · test_console_holds | 27 | 27 | 27 → 27 |
| 4 · test_console_posture | 11 | 10 | 11 → 10 |
| 4 · test_freeze | 14 | 13 | 14 → 13 |
| 5 · test_criteria_declared | 26 | 24 | 26 → 24 |
| 5 · test_full_loop_rehearsal | 1 | 1 | 1 → 1 |
| 5 · test_third_party_verifier | 21 | 21 | 21 → 21 |
| 6 · test_criteria_dedupe | 16 | 9 | 16 → 9 |
| 6 · test_proof_chain | 2 | 1 | 2 → 1 |
| 6 · test_q34_q35 | 3 | 2 | 3 → 2 |
| 6 · test_tranche_stop_law | 42 | 40 | 42 → 40 |

Every module is OK in both runs (`TOTAL-BAD 0` both). The sums from `awk` over the `Ran` lines are **355 → 326** (−29). All 19 figures equal the maker's. Nothing is left running (`ps` → 0 matching processes). No container of mine is left (`docker ps -a --format '{{.Names}}' | grep -c 4569` → 0). The worktree was removed (`git worktree list | grep -c door-4569` → 0).

## 7. The walls

- **The landing checker, by its own exit status** (a Python wrapper, never through a pipe):
  - `python3 evals/check_landing.py --base origin/main --head HEAD` → rc **1**, `✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD`. This is main's move (§0), not the bytes.
  - `--base 96a6c05129f70a03cc4f224ec58ea096cd113305 --head HEAD` → rc **0**, `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched` · `append-only: ✓` · `trailers: ✓` · `digests: ✓ 0 claim(s)` · `person-data: ✓ clean over 118 added line(s) in 10 file(s)` · `✓ all five checks clean`.
  - Re-run it on the re-cut branch.
- **Fictional data only:** the added lines carry test names, comments and hashes of fixture bytes. My σ and this report carry no person-data.
- **No walled path opened:**
  - I read the investigators' reports and ledgers in the orchestrator's scratchpad, and `packages/`, `db/`, `evals/`, `verifier/`, `tools/`, `exchange/THE_HANDOFF.md` and `exchange/TESTING_DOCTRINE.md` in my worktree.
  - My one repository-wide `git grep` carried `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`.
  - Nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault was read.
  - No sealed file was edited, even uncommitted. My σ touched `route/apply.py`, `criteria/people.py`, `0005`, `0106`, `console/posture.py`, `store/merkle.py` and `verifier/verify_libration_export.py`, each restored and hash-checked.
- **Disclosed slips:** three of my shell commands used `cd`. They ran the read-only archmap check in my worktree, built σ files in my scratch directory, and ran a `pyflakes --version` probe. None was a record act.

## 8. The register entry

The maker proposes **no** `CHECKER_CHANGES.md` entry (report §4.10). Its counts and revert, against the bytes:
- "17 deleted, 12 folded, 1 strengthened", "29 removed", 15 modules: **true** (§1).
- The commit message's "17 tests **in 14 modules**": **false**. The 17 DELETE rows span **12** modules (`test_adapter_sources`, `test_console_posture`, `test_criteria_declared`, `test_criteria_dedupe`, `test_criteria_expand`, `test_criteria_seal`, `test_freeze`, `test_graph_release`, `test_notify_compose`, `test_proof_chain`, `test_q34_q35`, `test_tranche_stop_law`), and all 29 removals span 15.
- "Folded … 10 into FL, 1 into console_holds, 1 into the verifier": true.
- Revert `git revert beadafd0`: the branch's single commit touches only the 19 files, so its revert restores their base bytes by construction. Main's four new commits touch none of them. I did not run a revert.

## BLOCKING

**B1. Row 24 is not a fold: `test_criteria_dedupe::Dedupe.test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP` has signal by doctrine §1, and the batch deletes its only witness.** My one-hunk σ D4569-N1 (`…/4569/sigma/D4569-N1-high_need_from_last_reason.diff`, at `criteria/people.py:712`: `high_need=any(r.high_need for r in rs)` → `high_need=rs[-1].high_need`) turns T red at base: `test_criteria_dedupe.py:86`, subTest `order=[True, False]`, `AssertionError: False is not true`. On the maker's bytes every one of the 65 modules I ran under it is green (`dN1.out`, `dN1b.out`). Those are the 25 E\* modules run whole (the 172 named E\* tests), `test_terminal_organ` (the rest of doctrine §8.8's 23 additions on main), journeys 1/2/3/5, and every test module whose text names `high_need`, `declared_dependencies`, `dedupe`, `assess_and_draft`, `union_declared` or `reassess_notice`. So S1 and S2 both hold, the doctrine's §3 table says KEEP, and the FOLD basis of G2b:203 ("every σ that reddens T also reddens E") is false for this σ. The fold's (c) walks one order: FL's WREN carries her residence, then her declaration (`test_full_loop_rehearsal.py:661-667`). It cannot see a law T's own docstring names: "the flag would be decided by which row happened to come first". **The caveat, stated plainly:** at this tree every production path hands `dedupe` memberships (high_need False) before declarations, and all declarations carry the rule's one `blocks` value (`people.py:547`, `:582`, `:618`); confession audiences carry no high_need. So N1 is unobservable on today's live paths. That is exactly why no end-to-end test can ever witness it, and why T is its only possible witness. **Cure:** take row 24 out of the batch (restore T), or leave T as the maker did for the three rows FL "cannot carry without changing its story" (its §4.1–4.2).

**B2. Row 13's "nothing caught" is refuted by measurement: `test_notify_compose::TheSignedContent.test_the_trigger_says_WHY_in_the_catalog` catches a one-hunk σ that nothing else at the tip catches.** My σ D4569-J1 (`…/4569/sigma/D4569-J1-0106_comment_loses_its_ruling.diff`, one hunk at `db/migrations/0106_the_signed_words_cannot_move.sql:223`: the function comment's `'D-086 clause (2)…` → `'The clause (2)…`) turns T red at base: `test_notify_compose.py:1069` `AssertionError: 'D-086' not found in 'The clause (2)'s immutability-after-approval rule…'`. On the maker's bytes `test_notify_compose` (20 tests), `test_console_instruction`, `test_migrations` and `test_schema_immutability` are green (`dJ1.out`). A `git grep` over `packages/spine/tests`, `evals`, `db` and `tools` finds no other reader of this function's comment: the only `obj_description` readers are `test_console.py:1993` (`console.queue`) and `db/apply_harness.py:1718` (`endpoint_suppressions`), and no E\* test can read it. G3a:161 made this deletion conditional on exactly this σ ("If G6's ledger shows it reddens T alone, T is KEEP"), and G6 never ran it (§1). Ruling 110 authorises deleting "a test that catches nothing"; this one catches something, so the deletion is outside the rule it cites. The maker applied the stricter standard itself to the literal test (its §4.4: "an absence of the right σ, not a measurement"). The lost property is the schema's own "say so" for D-086 (2): documentation in the live catalog, not a runtime path. **Cure:** take row 13 out of the batch.

## Advisory

- **A1. Records slips in the maker's report and commit.**
  - The commit message says "17 tests in 14 modules"; it is 12 (§8).
  - §4.8 says "6 of the 13" fold-σ runs and lists seven; its 13 counts σ 188, which is a DELETE row's σ.
  - Rows 11–13 cite G3a:379/374/365; the right lines are 380/372/364.
  - The console_holds fold **deleted the section header** `# ── 6 · THE PROTECT AXIS MOVES (D-6) ─…` and the blank line before the next method (base `test_console_holds.py:891`; section 6 is gone from the tip's header list). The maker reports "+8 lines" and discloses no removal. Restore the header on the re-cut.
- **A2. The dedupe folds carry FL's one shape, not the tests' whole property. The doctrine's letter says KEEP for rows 20, 21 and 23; detection is kept today by non-E\* siblings.**
  - D4569-B2 (dedupe drops `rules_applied`): row 21's T red; all 25 E\* modules green. Only the kept `test_criteria_seal::…NO_KEY_ESCAPES_THE_CONTENT_LAW` (`:373`) catches it.
  - D4569-M1 (dedupe per entity): rows 20 and 23 red; all 25 E\* modules green. Caught only by four kept `test_criteria_seal` tests and two kept `test_notify_compose` tests.
  - The maker's `ponytail:` comment discloses the one-entity ceiling. By §1 each of these rows has signal (S2 counts E\* only), so the §3 table reads KEEP. The hand should rule whether a kept non-E\* sibling is enough.
- **A3. The G5 fold changes the subject from the producer's `store/merkle.py::merkle_root` to the CLI's, as G5:757 instructed.**
  - Shown by D4569-H12: the producer's RFC 6962 conformance is now witnessed only for the leaf counts some test's card actually walks.
  - The pair's agreement plus the CLI's known answers catch every σ I tried: CLI-only, producer-only, and both together.
  - A producer-only deviation at a leaf count no fixture walks would pass. That is G5's design, recorded here.
- **A4. Row 11** (`…campus_that_never_threw_its_switch_is_OPEN`). D4569-L1 (`console/posture.py:81` campus default `false` → `true`) reddens T (`test_console_posture.py:171`) and no covering E\* module: `test_session`, `test_health_seam`, `test_console_text_boundary`, `test_reason_visible`, `test_console_freeze`, FL and the living loop are all green. Five kept `test_console_posture` tests catch it, among them `display_AGREES` (`:149`). "Nothing caught" is false by measurement, and the doctrine's letter reads KEEP. The suite does not lose detection.
- **A5. The maker's KEEP-side re-derivations** (§3 of its report).
  - σ 003 is contradicted: E\* are red (§1). `NullClockRows` therefore reads DELETE/FOLD naming E, not KEEP — a deletion missed, not a risk.
  - σ 135/137/141 rest on E\*-core never having run, so those KEEPs are not measured.
  - Leaving tests is conservative. The §3 lines should not be copied into the register as measured.
- **A6. Row 10's condition on G3a** rests on a reduced run set that never ran `test_proof_chain`. My reading clears DR3/DR4 only. Record it as a hedge, in G3a's own words, and do not state it as met.
- **A7. Row 9 and row 28 rest on G6a's R1 rejection of the inventory's module-wide FIRM carve of `test_graph_release`** (inventory §4b rule M "privilege: class gate"; G6a §4 R1 calls it "the readings only the orchestrator can make").
  - The batch list reads both rows as "firm" without recording that ruling.
  - Substantively nothing is lost: `…ALL_THREE` witnesses each companion; my D4569-G1 shows ⓪ bites.
  - Name the ruling in the landing body.
- **A8. Re-cut on current main.** Main moved to `e04556f5`, which adds `test_journey_4_maintainer_recovers.py` and doctrine §8.8 (E\* = 195). Re-run the landing checker and the touched modules on the re-cut. The four-way merged FL (4554/4555/4556/4557) has not been run by anyone I can see.

## Could not verify

- **Row 12** (`test_freeze::…ON_CONFLICT_DO_NOTHING_records_NOTHING`): I did not construct or run a σ. "Nothing caught" rests on my reading of `0083` (an AFTER-only episode writer; the global row's BEFORE seat is UPDATE-only), not on a measurement. G6b's catalogue could not have reached it either.
- **B1 across the whole suite:** 65 of 129 modules ran under D4569-N1. The other 64 were not run. A `git grep -l` at `beadafd0` confirms that none of them names the symbols listed: every module that does is in the 65, and the tip has 129 test modules. Journey 4 exists only on the moved main and was not run. By the caveat in B1 it cannot observe N1 either.
- **B2 and the db-apply oracle row:** `db/apply_harness.py` was not run under D4569-J1 (it belongs to the oracle, which a door does not run). My grep shows it reads a different comment.
- **G5's tenancy σ 001–003 and the rest of G3a's reduced σ:** their per-test reds are lost. The rows conditional on them are judged by reading only (§1).
- **The four-way merge of the batch branches:** textual distinctness is measured pairwise; the combined full-loop test was not run.
- **The revert:** judged by construction, not executed.

## Cost

- **Tokens:** ≈ 580,000. This comes from this session's context counter (14,987,707 at the brief → ≈ 14,409,000 at this writing) and is not a billing figure.
- **Tool uses:** about 135, counted by hand, so an estimate.
- **Wall time:** 18:03:21Z → about 20:00Z, about 1 h 57 min (`date -u` at the start and before writing).
- **Machine time (serial, worker 4569):** 36 runner invocations. 31 were narrow: one to five test ids or modules each. Five were wide sweeps under one σ: B2 (33 modules), N1 (34), N1 again (31 more), M1 (34) and L1 (10). On top of these, two one-process suite runs of the 19 touched modules took about 9 minutes each.
- **Agents spawned:** none. **Deliberately not delegated:** everything, because the brief forbids it.

REFUSED
