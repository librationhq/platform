# DOOR 4490 — U11f-b (`audience_added` rides the mint's `impact.assessed`)

Checker: worker 4490, Claude Opus 5.5. I built none of this, spawned no agents and changed no tracked file.
Ruling 89 of 2026-09-24 applies: only a BEHAVIOUR or SECURITY finding blocks.

## Pinned

- Branch `claude/u11fb-assessed-4486`. Tip `5159d6f77eca90824d7ae0501dfee2b840a0e239`, read with `git -C …/u11fb-4486 rev-parse HEAD`. `git status --porcelain` was empty at the start and at the end.
- Two commits over `8f821b5d` (U11h): `974c7f9e` (the unit) and `5159d6f7` (the wording follow-on). Ten files change, +187/−86 (`git diff --stat 8f821b5d 5159d6f7`).
- `origin/main` after `git fetch origin`: `829dc8de`, unchanged by the fetch.

## 1. The model — HOLDS

**Guard and effect are byte-identical apart from the name.** I extracted both versions of `model.py` to scratch and compared the guard and effect lines. `diff <(sed -n '525,530p' base) <(sed -n '547,552p' tip)` printed nothing: **GUARD+EFFECT BYTE-IDENTICAL**. Lines 1–504 are also identical. The only other changes are:
- the comment block (tip `model.py:506-535`);
- the name, now `"audience_added"` (`model.py:536`);
- the source string (`:537-546`);
- `REFINEMENT["audience_added"] = ("impact.assessed",)` (`model.py:837`), with the old row kept struck at `:830-836`.

**Explorer counts: identical at both bounds apart from the name.** I ran `explore()` on archived copies of `packages/spine/statespec` at both commits (script `door4490/explore_cmp.py`):

| Bounds | States | Edges | Actions | Invariant / commutation violations | Edge fires | Unfired |
|---|---|---|---|---|---|---|
| (1,1), base and tip | 7144 | 29492 | 45 | 0 / 0 | 40 | [] |
| (2,1), base and tip | 23156 | 107668 | 48 | 0 / 0 | 1280 | [] |

The per-action `fired` dict at the tip equals the base's after renaming `impact_expanded` to `audience_added`: `True` at both bounds.

**`TRANSITIONS.generated.md`:**
- I regenerated it at the tip with `python3 -m packages.spine.statespec.table`. It matches the committed file byte for byte ("REGEN MATCHES COMMITTED (tip)"). The base also regenerates to its own committed file.
- base-regen against tip-regen differs in exactly one row, row 46. It went from `impact_expanded … | 40 | impact.expanded` to `audience_added … | 40 | impact.assessed`.

**I1 and I6 on the confession timeline:**
- `test_statespec` passes (`Ran 33 tests in 3.352s` / `OK`). This includes `TestConfessionReopens`, `test_statespec.py:453-548`.
- I also drove the timeline on my own database (§2). All invariants hold after the reopen, in flight, and after completing again.

**Is it sound that the edge "rides the mint's seal"? Yes, with two qualifications.**

Nothing requires the performer itself to stage the word:
- `route/apply.py::commit_action` stages `REFINEMENT`'s literal only for actions it performs itself (`apply.py:193-209`, `:262-266`). It cannot perform `audience_added`: its guard runs on a default-axes fiction, and that fiction's protect is `none`. Driven: "fiction protect = none | guard on commit_action fiction = False". So no path through the engine can stage a duplicate `impact.assessed` for this edge.
- `store/fold.py` never reads `REFINEMENT`.
- The statespec's refinement tests (`test_statespec.py:264-293`) check only two things: that the map is total, and that every target is in `CLOSED_LITERALS`.
- The reading has precedent. `notify/draft.py:144-192` (`_estimate_and_guide`) says in words that `impact_estimated_` "RIDES `impact.assessed`, WHICH `seal_assessment` ALREADY STAGED; IT DOES NOT RE-SEAL". That seal lands in an earlier transaction too.

No committed reopen can exist without its mint's `impact.assessed`:
- `seal_assessment` is the only production writer of `spine.impact_snapshots`. The only production INSERT is `criteria/people.py:1202`; the other hits are tests and `db/apply_harness.py`, a probe harness.
- It stages `impact.assessed{snapshot_id, …, _actor: system_job/criteria.assess}` in the same `conn.transaction()` as the snapshot row (`people.py:1190-1245`).
- The move happens in C1b's one transaction (`confession.py:438-686`), in two parts: the CAS UPDATE at `:548-552`, then the off-span refusal at `:566`.
- That transaction commits only if the bind guard passes. The guard requires that the approval bound exactly `confession_snapshot_id` (`confession.py:619-653`; `:643`). Otherwise the whole act rolls back.
- I drove it (probe E): with a stale mint S1, and with an id no mint wrote, the guard refused ("the confession's approval bound snapshot '…', not the c…"). Axis and staging were unchanged at `('protect_complete', ['served'])`.

The two qualifications:
- (a) The seal comes from the same *act*, not the same *transaction*. On the production path (console → `authorize_confession_send`, C1c) the mint and the move are separate transactions inside one lease-held act.
- (b) The pairing is one-to-one only on C1c. A direct C1b caller can reuse one snapshot for two reopens (advisory A1).

**No stale references remain.** I grepped `impact_expanded` across `packages/ web/src evidence/maps exchange`, excluding the walled directories. It found 6 lines in 4 files, all historical: struck, retired, "renamed from", or in `test_full_loop_rehearsal.py:291` inside the struck SEALED_CHAIN note:
- `model.py:533,833`
- `test_statespec.py:456,529`
- `test_console_holds.py:160`
- `test_full_loop_rehearsal.py:291`

A repo-wide grep outside the walls lists the same four files. No live code or test uses the old name. `web/src`, `evidence/maps` and `exchange` have no hits.

## 2. Behaviour — HOLDS (driven on my own database)

Script: `door4490/drive_timeline.py` on container `spine-intake-test-pg-4490`, through the production C1c path (`issue_correction` → fold → `authorize_confession_send`). Result: **`SUMMARY 31 / 31 passed`**. Verbatim highlights:

**Complete → reopen → complete again (A):**
- `PASS A1 reopened to guiding [served, unserved] :: ('guiding', ['served', 'unserved'])`
- `PASS A1 I1/I6 (all invariants) hold after the reopen`
- `PASS A1 the C1c act staged exactly the mint's impact.assessed + notice.drafted + notice.approved :: ['impact.assessed', 'notice.approved', 'notice.drafted']`
- `PASS A2 flying: all invariants hold`
- `PASS A3 complete again [served, served]`

A second correction on the same card reopens again. Each approval binds a different harm snapshot:
- `PASS A4 … ('guiding', ['served', 'served', 'unserved'])`
- `PASS A5 complete again [served x3]`

**Counts:**
- `PASS A6 exactly one impact.assessed per mint in the CHAIN (both harm snapshots) :: {'43757971': 1, '551c6520': 1, 'c30cb0e6': 1}`
- `PASS A6 zero impact.expanded tenant-wide (staging, chain) :: (0, 0)`

**A confession on a guiding card appends without moving (B):** `PASS B1 guiding stays guiding, slot appended [unserved, unserved]`; invariants hold.

**U11g's frozen path on a reopened card is unchanged (C):**
- `PASS C1 frozen audience-of-record: no slot, protect untouched :: ('protect_complete', ['served'])`
- `PASS C1 confession rides slot 0, approved, harm lineage :: ('approved', 0, True)`

**The U11g/U11h off-span refusals are unchanged (D):**
- D1: C1c is refused above the mint on `resolved_pending_proof`, and no orphan snapshot or staged word is left.
- D2: direct C1b after a mint is refused with `reopen_for_correction`, and nothing moves or is staged.
- D3: `closed_not_campus` with its track at `guiding` is refused by name.
- D4: a resting draft off the span is refused ("has left the live span").

**The cost of this reading, for his ruling.** I read the actors off the chain on card A. Verbatim, per confession: `('impact.assessed','system_job','criteria.assess')`, `('notice.drafted','system_job','notify.compose')`, `('notice.approved','human','door4490-dean')`. Upstream there is `('correction.issued','human','door4490-dean')`.

What exists now:
- **Human-attributed:** `notice.approved{notice_id, approval_id}`, whose actor is the approver (`compose.py:832-838`). Its INSERT-only `spine.approvals` row carries `approver_ref`, the verbatim `reason` and the artifact binding the confession's `snapshot_id`. On the C1c path only, there is also `correction.issued{harmed_recipients, reason, corrects_notice_id}`, whose actor is the naming human. A direct C1b caller has no correction event.
- **Machine-attributed:** `notice.drafted` carries the new slot (`audience_idx`, `system_job`), and the mint's `impact.assessed` carries the harmed set (`snapshot_id`, `recipient_count`, `system_job`). Its payload has no harm-lineage marker.
- **The reopen itself is recorded by no event.** It must be joined back together: notice.approved → approvals.artifact.snapshot_id → impact_snapshots.harm_correction → impact.assessed.

What `impact.expanded` would have been: one chain row per reopen, `impact.expanded{audience_ref, snapshot_id, by, reason}` with `_actor{human, approver}`. It would have named the slot, the harmed audience, the person and the reason together, and the fold would have refused it without a human. The operator's ledger now reads "Correction issued / Audience assessed / Notice signed" (`web/src/console/lexicon.ts:175,191,199`), with no row that says an audience was added.

## 3. Security and tenancy — HOLDS

- **Every new SQL statement is tenant-scoped.** The unit adds exactly four, all in `test_lifecycle.py` (diff lines `+SELECT count(*) …` at 889-892 and 909-925). Each carries `tenant_id = %s`. The unit's only production SQL change is removing the `impact.expanded` INSERT, and the CAS UPDATE (`confession.py:548-552`, which carries `tenant_id = %s`) is untouched. The other code changes in `confession.py` are the name string at `:543` and docstrings.
- **The human-act set shrinks by exactly one word, which has no producer.** I compared `HUMAN_ACT_LITERALS` by AST: base 22 members, tip 21, "removed ['impact.expanded']", "added []". The only non-comment line removed from `fold.py` is `-    "impact.expanded",`.
- **No producer remains:**
  - In code, the only mentions are comments, the `CLOSED_LITERALS` entry (`model.py:705`), `verification.py:62` ("has no producer"; true again) and the lexicon's null mapping.
  - In SQL, only the vocabulary row (`db/migrations/0002_sealed_store.sql:51`) and a comment (`0007:61`).
  - At the pre-U11f parent `2d6009a8`, `fold.py` had no `impact.expanded` member, so an actor-less row now folds as `system_job/unattributed`, which was the pre-U11f behaviour (`fold.py:374-376, 410-425`).
- **Fixtures.** The added lines contain no email or phone pattern (regex scan: empty). My own fixtures used 555-01xx numbers and `door4490-*` refs only.
- **Glyph lines.** `git diff 8f821b5d 5159d6f7 | grep '^[-+].*[⌁⚑]'` was empty, so no changed line carries ⌁ or ⚑.

## 4. Tests — ALL GREEN; the sabotage goes RED

I ran each module in its own process from the worktree root, with `SPINE_TEST_WORKER=4490` (container `spine-intake-test-pg-4490`, port 9991) and `PYTHONDONTWRITEBYTECODE=1`. Verbatim results:

| Module | Result |
|---|---|
| test_tenancy_guard | `Ran 11 tests in 16.607s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 25.208s` / `OK` |
| test_statespec | `Ran 33 tests in 3.352s` / `OK` |
| test_human_act_actor | `Ran 10 tests in 15.968s` / `OK` |
| test_confession | `Ran 53 tests in 21.544s` / `OK` |
| test_lifecycle | `Ran 31 tests in 17.995s` / `OK` |
| test_console_holds | `Ran 27 tests in 20.905s` / `OK` |
| test_notify_compose | `Ran 24 tests in 33.150s` / `OK` |
| test_console_approve | `Ran 12 tests in 17.417s` / `OK` |
| test_full_loop_rehearsal | `Ran 1 test in 17.266s` / `OK` |
| test_walk_join | `Ran 1 test in 16.198s` / `OK` |
| test_living_loop (last) | `Ran 18 tests in 25.704s` / `OK` |

**The sabotage (staging `impact.expanded` again).** In place, I restored the original U11f INSERT after `confession.py:571` (`door4490/sabotage_expanded.py`; the diff was 8 insertions). Then:
- **test_lifecycle:** `Ran 31 tests in 17.549s` / `FAILED (failures=1)`. The failure is `test_a_CONFESSION_REOPENS_…` at **`test_lifecycle.py:882`**, the staged-words check: "First differing element 2: 'impact.expanded'".
- **test_human_act_actor:** `Ran 10 tests in 16.763s` / `FAILED (failures=1)`. The sites pin fired: confession.py found 2, pinned 1.
- **test_full_loop_rehearsal:** `Ran 1 test in 16.976s` / `FAILED (failures=1)`. The SEALED_CHAIN tooth fired on `'impact.expanded': 1`.

I restored with `git checkout -- packages/spine/notify/confession.py`. Afterwards `porcelain:[]` and HEAD was still `5159d6f7…`.

**Container.** `docker ps -a --filter name=spine-intake-test-pg-4490` showed `spine-intake-test-pg-4490 Up 23 seconds`. `docker rm -f -v spine-intake-test-pg-4490` returned rc=0, and a recheck showed `after: []`.

## 5. Landing — CLEAN

I created a scratch worktree with `git worktree add --detach door4490/land origin/main` (829dc8de). U11h is **not** on main: `merge-base --is-ancestor 8f821b5d origin/main` returned rc=1, and main's log has no U11h subject. main carries U11f and U11g under the landing shas `c33ea6b2` and `58181190`.

**Cherry-picks, in order:** `cherry-pick --no-commit 8f821b5d` (auto-merged console_api.py and test_lifecycle.py), then `974c7f9e` (auto-merged test_full_loop_rehearsal.py and test_lifecycle.py), then `5159d6f7`. After each, `git diff --name-only --diff-filter=U` was empty: **no conflict**.

**On the combined bytes:**
- test_statespec: `Ran 33 tests in 3.236s` / `OK`
- test_lifecycle: `Ran 31 tests in 17.273s` / `OK`
- test_living_loop: `Ran 18 tests in 25.241s` / `OK`
- Extra: test_full_loop_rehearsal `Ran 1 test in 17.196s` / `OK`, and test_human_act_actor `Ran 10 tests in 15.877s` / `OK`.

**U11j.** `claude/u11j-reopened-drafts-4488` is **not on main** (rc=1). It exists locally only (no `origin/` ref), checked out at `…/u11j-4488`, and its own commit is `85c43276` on top of U11h. That commit touches `compose.py`, `protect.py` and `test_lifecycle.py`. Cherry-picked after the stack, it auto-merged test_lifecycle.py with **no conflict**. With it applied:
- test_lifecycle: `Ran 34 tests in 17.952s` / `OK`
- test_statespec: `Ran 33 tests in 3.394s` / `OK`

U11j's own diff has no `impact_expanded` or `audience_added`.

I removed the scratch worktree with `git worktree remove --force` (rc=0) and pruned; `git worktree list` has 0 matches for it.

## 6. The maker's claims

**Held:**
- Guard and effect unchanged.
- The refinement row.
- The mint staging with the snapshot, and it being the only writer.
- The bind-guard pairing.
- Nothing stages a second `impact.assessed` or any `impact.expanded`.
- `impact.expanded` leaves the fold set with no producer.
- The pin at `(1, ())` (`test_human_act_actor.py:303`).
- SEALED_CHAIN at 47 (`test_full_loop_rehearsal.py:296`).
- The table regenerated at 7144/29492/45 and 23156/107668/48, with fires 40 and 1280.
- The timeline witness's assertions (`test_lifecycle.py:857-926`).
- The U11f assertions struck in dated retire form.
- Twelve modules OK.
- Sabotage one reddens the staged-words check.
- The follow-on's basis wording matches PR-10's dated note (i)/(ii) on main (`d4f8ecca`, `99d5b0ad`) and SR-7's text in ruling 88 (`RULINGS_2026-09-24.md:942-987` at `c96283f3`). "Set Two's ruling 20" reads as ruling 20 of 2026-09-13, the never-ask line, which includes "rule a fork" (`RULINGS_2026-09-13.md:32`).
- The three stale docstrings the maker named are exactly these three: `test_lifecycle.py:840`, `test_statespec.py:454` and `test_console_holds.py:162` (grep, struck lines excluded).

## BLOCKING findings

none

## Advisory (none blocks)

- **A1 — The refinement row describes riding, not sealing.**
  - The move's own transaction stages only `notice.drafted` and `notice.approved`. `REFINEMENT`'s header still says "the literals its runtime transaction seals" (`model.py:789-791`).
  - The pairing is guaranteed and one-to-one on C1c, the only production caller: the console → `authorize_confession_send` mints fresh every time.
  - A **direct** C1b caller that reuses one snapshot gets two reopens on one `impact.assessed`. Driven with `door4490/probe_reuse.py`: "C1b #2 with the SAME snapshot: ACCEPTED -> ('guiding', ['served', 'served', 'unserved'])" and "impact.assessed rows for that snapshot: 1". Under U11f that second reopen would have left its own `impact.expanded`.
  - A chain-only reader also cannot tell a confession mint that reopened the track from an ordinary reassessment or an orphaned mint without joining `impact_snapshots.harm_correction` and the notice and approval rows.
  - Worth one sentence at `model.py:830-837` and in his digest. The alternative, marking the edge INTERNAL like `guide`, is his call along with the word.
- **A2 — The cost, for his ruling** (§2): the reopen has no human-attributed chain row of its own. The human is `notice.approved`'s actor (plus `correction.issued` on C1c), and the reason sits in `spine.approvals`.
- **A3 — Three test docstrings still say "presumed ruling (SR-7)":** `test_lifecycle.py:840`, `test_statespec.py:454` and `test_console_holds.py:162`. The last is in text this unit wrote at 974c7f9e. Recommended home: a U11f-b wording follow-on on this branch, the same shape as 5159d6f7. If not, the next unit that edits these files, which is U11j for test_lifecycle.py.
- **A4 — Re-seating `impact.expanded`.** Out of `HUMAN_ACT_LITERALS`, a doctored `impact.expanded` staged with no actor would fold as `system_job/unattributed` instead of being quarantined. That is the pre-U11f state and matches the policy that the set is derived from producers (`fold.py:21-35`). When his ruling brings a producer, it must re-seat the word with that producer (the comment at `fold.py:139-146` says so).
- **A5 — Records work.** Once this lands, PR-10's "What the hand assumed" (sealing `impact.expanded`) and its lexicon note will describe a state that is no longer on main. The presumed-rulings ledger needs an append-only dated note that the reversal shape of note (ii) landed. This is records work, not code.

## Could not verify

- That the pin and SEALED_CHAIN moves were made **red-first**; there is no transcript. What I verified is that both teeth are live now: the re-staging sabotage reddens both.
- The maker's second sabotage (drop the CAS): not re-driven, because the brief did not ask for it.
- Ruling 33's own text: I found no ruling-33 heading in `exchange/RULINGS_2026-09-12.md` or `RULINGS_2026-09-13.md` (headings 19–26). It is cited by the ledger (`STANDING_AUTHORITY.md:179`) and by PR-10's dated note. The records claims are the records doors' remit.

## Housekeeping

- The only network use was the `git fetch origin` that mandate item 5 asked for. This contradicts the brief's "No network" wall; I followed the specific instruction, and the fetch moved nothing (main was 829dc8de before and after).
- No walled path was opened; every grep excluded `sheets`, `founder-lane`, `sealed-lane`, `*DOSSIER*` and `ANSWERS*`.
- Container 4490 was removed. The scratch worktree was removed. The reviewed worktree is clean at `5159d6f7`.
- I spawned no agents.

SAFE
