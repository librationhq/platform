*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from door 4699's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Basis
- I am door 4699 (Claude Opus 5.5). My definition pins extra-high effort and the founder asked for high. I ran as defined.
- This door was report-only:
  - I wrote no file anywhere. Every parse ran inline under `python3 -B`, so no scratch file was needed.
  - I started no container and ran no database test.
  - I spawned no agent.
- **W2** (`~/.codex/worktrees/platform-landing/Libration AI Platform`):
  - `git rev-parse HEAD` gave `1be34465a26686865a02027b66069b2bfc4de706` at start and at end.
  - `git status --short` printed nothing.
  - The only ignored bytecode (`evals/__pycache__`) predates this session: `ls -la` shows Sep 29 16:35 and Sep 30 02:18, and `date` shows Sep 30 03:08 IST.
- **Records checkout C** is at `e8cfdca3` (`git log --oneline -3`).
- **Read in full:**
  - this brief;
  - `scratchpad/4692/PLAN.md`;
  - `THE_HANDOFF.md` §8 with its index 8.8 (:1932–2111);
  - `TESTING_DOCTRINE.md`;
  - PRESUMED_RULINGS PR-121, PR-123, PR-125, PR-126, PR-127, PR-132, PR-135 and PR-136.
- **Read at the lines needed:**
  - 0127 (M):
    - :140–260 (tables, `eh_refuse`, `eh_context`);
    - :258–500;
    - :630–1995 (every guard, mirror, validator and trigger declaration).
  - `handoff.py` :190–240, :525–560 and :721–1522.
  - The races module :930–1010, :1570–1660 and :1880–1960, plus its class/test map.
  - `test_governed_handoff.py`:
    - :149–240 (helpers and `handoff_named`);
    - :725–760, :796–870, :1322–1372, :1975–1995, :2425–2460 and :2585–2625;
    - :3180–3560 (the `cutc_*` apparatus and C-W4).
  - `paging.py` :86–130 and :264.
  - `worker.py` :1220–1250 and :1700–1800.
  - `test_migrations.py` :130–146, :1310–1330 and :1700–1730.
  - `ARCHITECTURE_MAP.md` §2 and the 0127 row; `ARCHITECTURE.md` :1000–1025; `tools/stranger_sources.json`.
  - The SEATED_SENTENCES and `lexicon.ts` hits.
- **In C:**
  - TC :23, :53 (the S2 row), :56, :106, :132 and :157;
  - GUARD-DESIGN:22;
  - contract 4650 :29, :67 and :81;
  - door 4670 REPORT :255–307;
  - door 4678 recheck :70–74 and :222–233;
  - door 4679 recheck :132–136;
  - the handoff note :25, :54 and :86.
- **Other units:**
  - the SMS unit's committed `handoff.py` diff (`git diff 276fde73 be93f90d`), whole;
  - maker 4694's branch hunks (`claude/gh-witness-words-4694` at `0425c9f9`);
  - the ride-back PLAN-V2 §4.

## The claims the design stands on
I chose the claims whose falseness would change the design:
- the three store facts;
- the S2 branch and its design row;
- the binding escape;
- the organ's reads;
- the witnesses' apparatus and probe feasibility;
- the anchors behind "no instrument moves".

**The store and the design row**
1. **Attempts are inserted only at the current index — CONFIRMED.** M:1051–1055 refuses `NEW.contact_index IS DISTINCT FROM e.contact_index`, and a slot id other than `e.attempt_ids[index+1]`.
2. **The index moves by +1 only past an observed attempt — CONFIRMED.** M:891–897 is the only branch that moves it.
   - `grep -n "contact_index:=\|contact_index=(" M` finds only :748 (the capture of a guard-built projection) and :799 (INSERT := 0).
   - Of the `permitted_columns` lists (:819–955), only :819 (a captured projection) and :890 name `contact_index`.
   - The attempt, outbox and permit guards never assign `e.contact_index`.
3. **One attempt per index — CONFIRMED** (M:203).
   - **Consequence, CONFIRMED:** "latest" and "current" differ only when the current index has no attempt and a lower index has one.
4. **S2 reads the latest attempt — CONFIRMED.**
   - The read is M:926–927.
   - The three arms are M:929–936.
   - `eh_current_epoch(…,true)` is at :937.
   - M:889 catches any index change first, so OLD.contact_index = NEW.contact_index in this branch.
5. **The TC S2 row — CONFIRMED** (TRANSITION-CORRECTION.md:53): "restored_phase is queued for no/current unentered intent, or awaiting_human for a known refused current intent still on its pinned cadence". PR-125 (3) adopted the current-index reading.
6. **A null `attempt_id` is admitted — CONFIRMED** (M:1556–1557). The `seam_restored` data shape is M:1603–1605.

**The organ**

7. **The organ's restriction — CONFIRMED.**
   - `_CURRENT` is at `handoff.py:879` and is used at :886 and :1124.
   - `_intent`'s current-index join is at :1167–1168.

**The binding escape (E-17)**

8. **The escape — CONFIRMED.**
   - M:813 compares only the caller's NEW.
   - `_state` writes only `phase` (:1009).
   - The branch re-pins at :886, and :962 admits it because :876 permits `artifact_id`.
   - No other permitted list (:819, :844, :854, :867, :890, :901, :922, :940, :955) names `artifact_id`.
   - Predecessor cannot escape the same way: M:390–393 and :399–404 report the source as not eligible, and :880 then refuses.
9. **Discovery pins a pending head as `waiting_proof` with its artifact — CONFIRMED** (M:791–796).
10. **A replacement always revokes, and a head moves only by replacement — CONFIRMED.**
    - The revocation is M:655–662.
    - The head move is M:636–640.
    - Then `eh_invalid_reason` returns `artifact_revoked` (M:1200–1201).

**The apparatus**

11. **Organ order — CONFIRMED.**
    - `emergency_handoff` runs first (`worker.py:1714`) and `chain` runs later (:1736).
    - `_seal` always folds (:1235–1238).
12. **The guard reads its clock before it takes its row locks — CONFIRMED.** `moment` is taken at DECLARE (M:1032), before the FOR UPDATE at M:1045–1046. What follows from this is in the design section.
13. **The probe can run as designed — CONFIRMED, with a correction to the citation.**
    - The cited precedent, `test_rls_probe.py:182–189`, matches a message substring.
    - The exact-shape precedent is `handoff_named` (`test_governed_handoff.py:232–239`): sqlstate plus constraint name, then `SET CONSTRAINTS ALL IMMEDIATE`.
    - In the same class, `_discovered` (races :1631–1637) already runs `SET LOCAL ROLE spine_app` and a guarded write on `self.conn`.
    - `eh_context` (M:258–262) needs the tenant GUC (set by the fixture) and READ COMMITTED (the default).
14. **The witnesses' apparatus — CONFIRMED.**
    - `cutc_ratify` replaces the head (:3252–3261 with :161), and `fold=False` leaves the proof pending.
    - `cutc_card` folds (:3275–3280).
    - `_oncall` is at races :1639.
    - `cutc_after_entry` polls the DB clock with a 90 s bound (:3359–3363).
    - The route read `_episode` exposes `artifact_id` and the attempts (`handoff.py:541–556`).
15. **E-W6's assertions — CONFIRMED** (races :1885–1925).

**Git, shards and anchors**

16. **D-1's git facts — CONFIRMED.**
    - `git log --format='%h %s' -- db/migrations/0127…` prints 12 lines: 1 feat and 11 fix.
    - `git log --oneline origin/main -- …0127… | wc -l` gives 0.
    - `rev-list --count` gives 145 ahead and 0 behind.
17. **Shards — CONFIRMED.** I imported W2's `evals/statespec_shards.py` read-only (`python3 -B`, `discover()`, `partition(mods,6)`):
    - 153 modules, dealt `[26, 26, 26, 25, 25, 25]`;
    - `test_governed_handoff_races` is in shard 1;
    - `test_governed_handoff` is in shard 6.
18. **Bound files — CONFIRMED.** `tools/stranger_sources.json` `files` has 14 keys, and none is among the plan's three paths.
19. **Anchors — CONFIRMED.**
    - `test_migrations.py`: :142 (0127 → two `DROP CONSTRAINT`) and :1715–1725 (104 and 63).
    - The map's §2 regexes and the 0127 row `7 | 30 | 37 | 7 | 0` (:1263).
    - Neither hunk contains a counted or flagged spelling.
20. **Pager — CONFIRMED.**
    - `paging.py:109–117` reads no subject kind.
    - `page_one_per_subject` is at :264.
    - `oncall_page_ack` is 30 minutes (0120:223).
21. **Words — CONFIRMED.**
    - SEATED_SENTENCES matches "emergency" or "handoff" only at :12 and :40.
    - `lexicon.ts` has :207 and :272 as `null`.

**What moved since the plan was written**

22. **The SMS unit's disjointness — CONFIRMED by line against the committed bytes.** The growth figure is WRONG:
    - `git diff 276fde73 be93f90d -- packages/spine/triage/handoff.py | grep '^@@'` gives `@@ -832,13 +832,37 @@`, which is +24, not +22.
    - After that unit, `_CURRENT` is at :903, `_RESTORABLE` at :905 and `_restore` at :1135.

**Where witnesses are missing**

23. **"The known-refused-current restoration has no committed witness" — CONFIRMED.** `git grep -n "restored_phase\|seam_restored" -- packages/spine/tests/` finds only the `not_seen` and `no_intent` cases.
24. **"Binding is witnessed only for null-artifact episodes" — CONFIRMED.** This matters more than the plan uses it; see B1.

## The design, attacked
**E-19 — every state a seam-manual episode can be in, under the amended read.** "Seam-manual" means `manual_required` with `adapter_missing` or `backend_unavailable`.

**Refused, whatever the attempt state**
- **`recovery_pending` true:** refused at M:923. The organ's `NOT h.recovery_pending` filter never asks. S2 says "P must be false". ✓
- **Any accepted attempt:** refused at M:924–925. The organ's `NOT EXISTS accepted` filter never asks. ✓

**P false, no accepted attempt**
- **No attempt at all:** arm 1, `queued`/`no_intent` only. Unchanged. ✓
- **An older observed attempt, none at the current index:**
  - The older attempt is necessarily refused: fact 2 puts an observed attempt at every lower index, and an accepted one is refused at M:924.
  - Amended: `queued`/`no_intent`.
  - Base: arm 2 on index 0's refusal, which gives `awaiting_human` (the parking).
  - This is what the S2 row says. ✓
- **Current attempt `prepared`, outbox `pending`:**
  - `queued` only with a `not_seen` appended in this transaction (M:934–935).
  - The organ looks up only when the store matches (:890, :1140).
  - If the lookup returns `refused` or `accepted` (U7), the attempt becomes observed and `_restore` returns None. On the next beat that is arm 2, or never (accepted).
  - Unchanged. ✓
- **Outbox `claimed`:** not constructible while P is false.
  - M:904–907 refuses `adapter_missing`/`backend_unavailable` while an outbox row is claimed or reconcile.
  - A claim needs the non-recoverable epoch (M:452–454, :1265).
  - The attempt guard either requires `pending` (M:1100) or sets reconcile and P (M:1125–1136).
  - Both halves refuse it in any case: the organ's `state != 'pending'` and the store's `box.state IS DISTINCT FROM 'pending'`.
- **Outbox `reconcile`:** implies P (M:1730–1732), so refused.
- **Outbox `cancelled`:** needs a non-null invalid reason, which makes the episode absorbing (M:1283–1287) or confirmed (M:1481). So it is never seam-manual, and both halves refuse it anyway.
- **Outbox `observed`:** holds exactly when the attempt is observed (M:1751–1752).
- **Current attempt observed `refused`:** arm 2, `awaiting_human` only. Unchanged. ✓
  - It is reachable through the organ: door 4678 recheck :72 (D10) shows an accept that commits a refusal but returns `unavailable`.
- **Current attempt observed `accepted`:** refused. ✓
- **Observed `unknown`:** impossible, because `eh_attempt_shape` (M:205–206) admits `observed` only with `accepted` or `refused`.

**The two halves**
- **Organ lifted, store not amended:** fails every beat, as the plan says.
  - The organ asks `queued`; the base store reads index 0's refusal and requires `awaiting_human` (M:931–932).
  - It refuses `eh_episode_transition` before :937.
  - `_isolated` files that in `failures` (:1399–1400).
- **Store amended, organ not lifted:** does NOT fail. The plan says only that it "leaves the organ's filter in place", and that is right; the brief's reading of the plan is the error here.
  - `_CURRENT` still excludes the case.
  - On every state it admits, the two reads agree.
  - So behaviour is exactly today's: parked and paged, with no failure.
- **The plan's cut makes a half-landed state impossible.** Commit 1 is tests only, and commit 2 carries both hunks. Either half alone reddens AM2-W1 at its first assertion (restored 0). Only a partial revert could produce a half state, and D-3's revert path does not make one.

**E-17**
- The added clause is inert when `OLD.artifact_id` is null. So the awaiting-fold binding the contract requires still passes (C-W4, and `test_governed_handoff.py:2450`).
- Held under the rows `_state` locks (:1005–1007), the organ clause makes `_BINDABLE` the same predicate as the guard.
- For a pinned episode whose head was replaced:
  - `_BINDABLE` is false and `_INVALID` is true (A was revoked).
  - `_state` then writes `_manual('artifact_revoked')`, which the manual branch admits (M:901, :914).
  - No outbox row exists to cancel, and pass 5 pages it (`_PAGE_OWED`, :904–911).
  - It cannot strand in `waiting_proof` with a failure every beat unless the two clauses disagree. That is a σ, and one direction of it is unwitnessed: B1.

**The failure table** — each row CONFIRMED against the code it names:
- `_DUE` :894–901;
- refusal routing :1397–1400;
- no seam, :1501;
- a regressed clock, :1131–1132 → `_clock`;
- the re-read requires `manual_required` (:1124–1129);
- the confirmation mirror, M:1474–1484;
- M:463 → `_drift`.

**Not listed by the plan:**
- a seam that returns on a different store uuid (A4);
- a second worker on the same campus widening E-17's window (A9);
- the refused-current arm (A3);
- the lawful pinned same-artifact binding (B1).

**What the machine can now do.** All three are stated in the plan's §1 and §3, and §2's prohibitions still bound them:
- send the fixed fictional referral (M:1059–1061) to index ≥1 after an outage between contacts;
- stage `seam_restored{no_intent}` with a null attempt at index ≥1;
- manualize a pinned episode whose head was replaced as `artifact_revoked` and page it, instead of running the replacement's ladder.

**E-16 by contention.**
- **The ordering is real:** the clock is taken at M:1032, before the row locks at :1045–1046.
- **E-16 itself is not reached by contention.**
  - E-16 is what door 4670's A1 defines (REPORT :256–263): "a not_seen append on an expired claim … new_state NULL", with the row still `claimed`, refused at :1306.
  - It has one organ writer, `_recover`. `_recover` takes ROWS first (:1072 → :929–941): the card, the head row, the episode and, through `FOR UPDATE` on `outbox JOIN attempts` without `OF`, the attempt row too.
  - It checks `clock_timestamp()<h.last_observed_at` under those locks (:1075, :1084).
  - PostgreSQL locks an UPDATE's target row before a BEFORE ROW trigger's body runs. That is my knowledge of the executor, not measured here.
  - So no transaction can commit an episode move between `_recover`'s lock and the guard's clock. D-2's "the organ never reaches it" stands.
- **The contention reading is real for a different writer, and ends differently.** That writer is `_uncertain` (:977–982), which takes PRE only.
  - Its UPDATE takes the attempt row, which `claim_handoff` never locks: :765–768 lock the card and the episode only.
  - It enters the trigger (clock t0) and waits up to 250 ms (:212) for the card lock that a human claim holds.
  - If the claim's `owner_claimed` UPDATE fires after t0 and commits (t1 > t0), the uncertainty branch (M:1116–1123) runs and then the clock branch (M:1154–1157).
  - **The write COMMITS.** The new state is reconcile, and `a_eh_attempt_mirrors` moves the row claimed→reconcile before the episode UPDATE (admitted at M:1237–1248).
  - Result: a false, absorbing `clock_uncertain` with P set, and `last_observed_at` stepping back to t0. Nothing is wrong with the clock.
  - Against another worker's ROWS, the same race resolves as 55P03 contention.
- **The measurement that would settle it (two connections):**
  1. B takes `claim_handoff`'s card lock.
  2. A runs `_uncertain`'s shape on a claimed attempt.
  3. Confirm in `pg_stat_activity` that A is waiting.
  4. B runs the `owner_claimed` UPDATE and commits.
  5. Read the episode: expect `clock_uncertain`, with `last_observed_at` below B's.
  - Control: B commits without the UPDATE; expect no `clock_uncertain`.

## The witnesses
**AM2-W1 (replaces E-W6)**
- Its construction is E-W6's (races :1902–1914).
- Step 4 keeps E-W6's still-true half and adds the page before the seam returns: attempts `[(0,observed,refused)]`, `adapter_missing` at 1, one page.
- The first red at base is `restored` 0 (`_CURRENT` excludes the episode at :886). Every earlier assertion exercises the same incumbent code at base and tip.
- The σs, checked by reading:
  - the store read reverted to latest → RED first ✓;
  - `_restore`'s read reverted to latest → RED first ✓;
  - M:930's `queued` requirement dropped → RED only at the probe ✓;
  - `_RESTORABLE`'s read alone reverted to latest → witnessable (A4).
- The probe at the tip: M:837–840 pass, the M:921 branch is taken, :923–925 pass, the read finds nothing, and :930 refuses. No other `eh_episode_transition` source exists on that walk.
  - At base the probe is admitted (arm 2), then rolled back.
- The wait is one DB-clock poll with a 90 s bound. It measured 59.8–60.1 s (door 4678 recheck :231).
- **Honesty of the replacement:**
  - Nothing E-W6 witnessed goes unwitnessed.
  - The organ parking at `awaiting_human` is refused end to end (the store refuses, so `restored` stays 0).
  - The store admitting it is caught by the probe.
  - `{'refused': 1}` becomes the exact dict `{'refused': 1, 'accepted': 1}`, which still catches any extra call.

**AM2-W2**
- The construction is feasible (claims 9–11 and 14).
- The first red at base is `artifact_id` = B (pass 2a binds, M:886). The step-4 assertions are identical at base and tip.
- The σs:
  - store clause dropped → RED only at the probe;
  - `_BINDABLE` clause dropped → RED at assertion 2 (the bind is refused and the episode stays `waiting_proof`);
  - both dropped → RED at assertion 1.
- On the binding walk the probe is refused only by the new clause: the source is eligible, B is sealed, `fake_auto`, unexpired, unrevoked, and the actors are valid.
- **The gap is B1.**

**E-W6b**
- Green at the tip (arm 1, index 0).
- Its σ is to be re-measured, as the plan says.

**The probes, as the brief asked**
- They can run as designed.
- An error of another kind, or a read that matches zero rows, gives a tuple other than `('23514','eh_episode_transition')`, so it reads RED, never a pass.
- The only evidence of each probe's teeth is its σ log (A6).

## The instruments
- **The plan's "not moved" column is right for every row I read.**
  - `test_migrations`: the anchors, `ALLOWED_WEAKENINGS` and `_WEAKENING`.
  - The map: the regexes and the 0127 row.
  - The refusal census: E-17 adds a disjunct to the existing IF at M:880–884, with no new `eh_refuse`.
  - The fourteen bound files.
  - `test_stranger` stays RED on PR-132's cause.
- **Unlisted:** `db/apply_harness.py::probe_0127_governed_handoff` (:204–294, the db-apply row). It inserts an episode and pages, and touches neither branch. Not moved (A8).
- **Maker 4694's unit — no shared line.**
  - `git diff -U0 1be34465 0425c9f9` hunks start at `-1969,0`, `-2006,0`, `-2145,0`, `-2213` and `-2258,0`.
  - The plan's regions are :1579–1590, :1614–1620 and :1885–1950, plus an append at the class end, after E-W7b's body. 4694 changes only E-W7b's docstring.
- **The ride-back (0128) — no shared anchor, count, digest or map row, by reading.**
  - It changes `test_migrations.py` and three other anchor tests, adds a new module in shard 4 that moves no module, and regenerates the map.
  - The plan changes 0127's function bodies only. That moves no summed anchor, no map row and no module deal.
  - Its `test_archmap` comparison stays empty whichever lands first.
  - The migration's sha is computed at apply time (`db/apply_harness.py:345–350`), and no digest pins 0127.
  - PR-135 (3) nonetheless records "the second amendment of 0127 waits for it".

## The forks
- **F-1 is real.**
  - Option B changes `page_one_per_subject` and what the on-call human is told. That is contract §4 (:81), and door 4678's A2 was recorded for the founder (PR-127).
  - Its options are incomplete (A5).
- **F-2 is real and correctly deferred.**
- **Nothing the plan settles as engineering is his.**
  - E-19's lift is anticipated by PR-125 (3), the TC S2 row and contract :67.
  - E-17 conforms to contract :67 ("existing episodes remain bound…"), GUARD-DESIGN:22 and PR-123.
  - D-3's register entry is his (the FF-3 precedent), and the plan drafts it for him.

## BLOCKING
**B1. E-17's cure rewrites how an ordinary lawful path is admitted, and nothing in the plan or the suite witnesses that path.**

The path is a pinned `waiting_proof` episode binding to its OWN head once that head's proof seals. Because it has no witness, a one-hunk sabotage of either of the unit's own new clauses can strand every such episode and still pass every witness.

*The lawful path.*
- Discovery under a head whose proof is still pending pins that head and parks the episode `waiting_proof` (M:791–796).
- The chain organ seals the head later in that beat (`worker.py:1736`, `_seal` :1235).
- The next beat's pass 2a binds it (`_BINDABLE` :809–816; M:875–888).
- This is lawful: contract 4650:67 says "Waiting_proof may become queued once its exact retained predecessor successfully seals", and GUARD-DESIGN:22 forbids only a change of identity.
- It occurs whenever a new or replacement ratification meets a card sealed in the same interval.

*σ-S, the store clause without its second conjunct: `OR (OLD.artifact_id IS NOT NULL)`.*
- AM2-W2 stays green. Its probe still reads `('23514','eh_episode_transition')`, and its beat still manualizes `artifact_revoked`, because `_BINDABLE` is false against head B.
- Yet every pinned episode whose own head seals is refused at binding.
- It logs a failure every beat and is never contacted: FM-4 for the lawful case.

*σ-O, `_BINDABLE`'s clause without its second disjunct: `(h.artifact_id IS NULL)`.*
- AM2-W2 is green again.
- Yet such an episode is never nominated to bind, and `_INVALID` is null for it.
- It sits `waiting_proof`, never contacted, and is paged only when its first deadline passes.

*No committed test reaches the path.*
- `git grep -n waiting_proof -- 'packages/spine/tests/*.py'` finds only null-artifact episodes: `test_governed_handoff.py` :2445, :2497 and :2993, and C-W4 at :3545.
- `git grep -n authority_bound -- 'packages/spine/tests/*.py'` finds only C-W4 (:3550, null artifact).
- Only these two modules drive the ratification route; `git grep -c "emergency-handoff/artifacts"` finds none in `test_access_matrix` or `test_tenant_coherence`.
- The unfolded ratifications (:1404, :2599, :2605, and races :966) never discover a pinned `waiting_proof` episode.

The plan applied exactly this discipline to E-19 (FM-5, with E-W6b kept under a mandatory σ) but not to E-17.

*The cure stays inside the plan's paths and cut, and changes nothing in its design.*
- Add FM-6: "a pinned episode whose own head seals is refused, or never nominated, and strands".
- Write its witness in commit 1. It is green at base by construction and carries two mandatory σs, E-W6b's pattern:
  - `cutc_ratify(fold=False)`, `cutc_card`, `_oncall`, `cutc_fake`;
  - a beat with no seam leaves the episode `waiting_proof`, pinned to A;
  - a beat with the seam gives `authority_bound`, `artifact_id` A and `{'accepted': 1}`;
  - σ-S and σ-O are each RED at `authority_bound`.
- No real wait is needed.

## Advisory
- **A1. The SMS unit's committed growth is +24 lines, not +22.**
  - `git diff 276fde73 be93f90d -- packages/spine/triage/handoff.py | grep '^@@'` gives `@@ -832,13 +832,37 @@`, then the docstring hunks and the pass-1b loop.
  - Disjointness by line still holds. The plan's anchors land at :809, :903, :905 and :1135 (`git show be93f90d:… | grep -n`).
  - Its new `recovered` sentence stays true after AM2.
- **A2. D-2's framing of E-16 should be corrected.**
  - Contention does not reach E-16's refusal.
  - It reaches a different residual: a committed false `clock_uncertain` from `_uncertain` racing `claim_handoff` (see the design section).
  - Record that as its own residual, with the two-connection measurement. Do not build it here.
- **A3. The refused-current arm has no committed witness, while the unit rewrites the read it depends on.**
  - It is reachable through the organ (door 4678 recheck :72, D10).
  - The plan's exact hunk leaves the arm unchanged. Its minimal σs (revert to latest, drop the index predicate, key on ±1) are caught by AM2-W1, C-W19 or `test_governed_handoff.py:1344–1346`.
  - A read narrowed to prepared attempts would not be caught.
  - A witness on D10's construction, or one more probe leg (a refused current attempt: `awaiting_human` admitted, `queued` refused), would close it.
- **A4. The `_RESTORABLE`-only σ can be witnessed, and it is not benign when the seam returns on a different store uuid.**
  - `cutc_fake` makes a fresh uuid on every call (:3287).
  - With index 0 refused under store S1 and the seam returning as S2:
    - at the tip the episode is nominated (:890) and index 1 is dispatched on S2 (:1192–1199);
    - under the σ it is never nominated, which is the parking again.
  - FF-5 concerns the SAME uuid. The product models other uuids (`_RECONCILE` :869, U0 at :1192–1193).
  - Either add a two-store leg or reword the disclosure.
- **A5. F-1's options are incomplete, and one of the plan's sentences overclaims.**
  - Missing option (C): at restoration, resolve or withdraw the outage page, or keep its stale seal from firing once the ladder is live.
  - Missing option (D): re-page on any later absorbing manualization of an already-paged episode. Option B is only the post-restoration slice of this.
  - The evidence should also say that a human paged "manual required" may be acting by hand while the machine resumes. That is already true at index 0 today (E-W6b).
  - §3's "even though contact 1 was reached" should read "the fake accepted contact 1's referral".
- **A6. The probe legs.**
  - Cite `handoff_named` (:232–239) as the precedent.
  - Because each probe is asserted last and each witness goes red earlier, no red run ever shows a probe's base outcome.
  - So make the "M:930 dropped" and "store clause dropped" σ logs mandatory evidence.
- **A7. Doctrine §6 bars landing this checker change while the oracle is red.** §6 says "No batch lands on a red oracle". Under D-3's first option the unit is integrated locally only until FF-9 (PR-132 (7)). §8 should say so.
- **A8. Name `probe_0127_governed_handoff` as an instrument, and date the comment instead of rewriting it.**
  - Add `db/apply_harness.py::probe_0127_governed_handoff` to the instrument list (not moved).
  - For the section comment's "RED on the performer's tip (419912b4)" (races :1584–1586), prefer an appended dated sentence to rewriting that history.
- **A9. E-17's reach is wider with two workers on one campus.** One worker's chain can fold a replacement between the other worker's organ-1 passes. Not measured, and it changes nothing in the cure.

## On the orchestrator's provisional answers
- **D-1 (FIRST): agree.** Its precondition, that no non-test database has applied 0127, is outside what I can read.
- **D-2 (FIRST): agree, with A2's correction.**
- **D-3 (FIRST): agree.**
  - Also charge the bypass door with B1's green-at-birth witness.
  - Also charge it with A7's landing bar.
- **D-4 (FIRST): agree,** with B1's witness added.
- **D-5 (FIRST): agree.**
- **D-6 (FIRST): agree.** B1's witness costs about +2–4 s, derived and not measured.
- **D-7 (FIRST): agree, with A6.**
- **Ride-back beside AM2:** I found no contention by reading. PR-135 (3) records the opposite order; changing that is yours to record.

## Could not verify
- Nothing ran on a database. The state table, the σ outcomes, the probes, the first reds, E-17's routing and the contention outcome all rest on reading.
- The executor order that locks a row before a BEFORE ROW trigger runs: from my knowledge of PostgreSQL's source, not measured.
- Whether the `_uncertain` × `claim_handoff` race fits inside the 250 ms lock timeout.
- Whether any non-test database has applied 0127.
- The bytes of migration 0128: they do not exist yet. My no-contention answer rests on the ride-back's PLAN-V2 §4.
- "No witness of the pinned same-artifact binding" is established by grep and by reading the unfolded-ratification sites, not by a coverage run.
- Runtimes of AM2-W2 and of B1's witness: derived, not measured.
- Not read: doors 4678 and 4679's first-round reports, and TC and GUARD-DESIGN beyond the rows cited.
- Maker 4694's branch was read at `0425c9f9`; it may move before integration.

REFUSED
