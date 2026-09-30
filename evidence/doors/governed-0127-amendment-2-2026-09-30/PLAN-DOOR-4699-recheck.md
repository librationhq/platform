*Saved by the orchestrator from door 4699's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

## Basis
- I am door 4699 (Claude Opus 5.5), re-judging investigator 4692's PLAN v2. My definition pins extra-high effort and the founder asked for high; I ran as defined.
- This was reading only:
  - no file written anywhere;
  - no container started, no database test run;
  - no agent spawned.
- **Tips at my reads:**
  - W2: `git -C W2 rev-parse HEAD` gives `0425c9f981a8cb5e9e357b9ec8c92dd5ebb8d3a5`, and `git status --short` is empty.
  - The SMS unit: `git -C W2 log --oneline 276fde73..249bbac2` lists 4 commits (`249bbac2`, `7b44f85c`, `be93f90d`, `8f72e59d`). `git diff --numstat 276fde73 249bbac2` gives `test_governed_handoff.py` 5/3, `test_overlay_release.py` 332/0 and `handoff.py` 45/11.
  - C: HEAD `1cd24cb6`.

## What I read
- `S/4692/PLAN-V2.md`, whole (616 lines, `wc -l`).
- PRESUMED_RULINGS PR-133, PR-137, PR-138 and PR-139, whole.
- The plan's second-column anchors, against committed bytes only:
  - `git show 249bbac2:packages/spine/triage/handoff.py`;
  - `git show 249bbac2:packages/spine/tests/test_governed_handoff.py`;
  - `git show 0425c9f9:packages/spine/tests/test_governed_handoff_races.py`.
- `packages/spine/store/fold.py:194–335`, the selection is at :334–335.
- `handoff_fake.py:36–50` and `:270–350`.
- Door 4678's `S/4678/recheck/drive2_4678.py`, whole, and `drive2.log:3–5`, pretty-printed.
- `TRANSITION-CORRECTION.md` rows U2a/U2b/U4/U7 (:25–31), S3 (:54), S4a–c (:55–57), S5a/S5b (:58–59) and :90.
- `C/exchange/CHECKER_CHANGES.md` headings, and W2's register entry 7 (`exchange/CHECKER_CHANGES.md:136–147`) as the register's shape.
- Everything my v1 report read stands; I re-used it where cited.

## A — B1: AM2-W3, the step order, the sabotages, and a third mistake
**The step-order correction is right.** My v1 cure put the unfolded ratification before the card, and that order does not reach the state.
- `cutc_card` is `handoff_web` followed by `handoff_fold` (`test_governed_handoff.py:3275–3280`).
- `handoff_fold` calls `fold_staging` (:175–178).
- `fold_staging` selects every unfolded staging row of the tenant, card-free rows included: `FROM spine.event_staging WHERE tenant_id = %s AND folded = false` (`fold.py:334–335`).
- So a ratification staged before `cutc_card` is sealed before discovery. The INSERT then parks `queued`, not `waiting_proof` (M:795–796).
- With the card first:
  1. The card's source is folded, so it is eligible.
  2. `cutc_ratify(fold=False)` leaves A pending.
  3. Beat 1: discovery pins A as `waiting_proof` (M:782–796, with `eh_artifact_proof` giving `pending` at M:308).
  4. Pass 2a leaves it alone (`_BINDABLE` needs sealed; `_INVALID` is null).
  5. `chain` then seals A (`worker.py:1736`; `_seal` folds always, :1235).
  6. Beat 2, pass 2a: `_BINDABLE` is true (head A sealed, and the new clause is true for `x.artifact_id=h.artifact_id`). `_state` binds (`BASE:1032–1035`). The store's new clause is false (head = pinned), so it admits `authority_bound`, with `next_due_at := origin_at` (M:888).
  7. Pass 4 dispatches index 0 to the fake, which accepts.
  - (a)–(d) hold at BASE and after the build. **CONFIRMED by reading.**

**Each sabotage reddens the binding's own fact, and nothing earlier.**
- **σ-S** (`OR (OLD.artifact_id IS NOT NULL)`):
  - Beat 1 never asks to bind, because A is pending.
  - In beat 2 the store refuses `eh_episode_transition`. `_isolated` files it (`BASE:1424`); `bound` is not counted, because it follows the UPDATE (`BASE:1035`).
  - No `authority_bound` is staged, so (a) goes red. The step-4 assertions are untouched.
- **σ-O** (`AND (h.artifact_id IS NULL)`):
  - The episode is never nominated.
  - `_INVALID` is null, because A is valid (M:1200–1210 all false).
  - So (a) goes red, first.

**Other one-hunk mistakes in the two clauses.**
- **Caught, but by a witness the plan does not name.** Dropping the store clause's FIRST conjunct, or the organ clause's FIRST disjunct, refuses or never nominates every null-artifact binding.
  - Incumbent C-W4 catches both (`BASE:3524`, asserts `authority_bound` at :3552 and one receipt).
  - `test_governed_handoff.py:2450` catches the store one (a direct `phase='queued'` UPDATE on an awaiting-fold episode).
  - The plan runs that module whole but logs neither σ (A2).
- **Caught by no witness of the plan: the organ clause written without its parentheses** (`" AND h.artifact_id IS NULL OR x.artifact_id=h.artifact_id"`).
  - Inside `_BINDABLE`'s WHERE this parses as `(every head condition AND h.artifact_id IS NULL) OR x.artifact_id=h.artifact_id`.
  - A pinned episode whose own head is still the head is then bindable whether that head is sealed, revoked, expired, shadow-mode or has invalid actors.
  - The store refuses each ask, so the episode files a failure every beat and never reaches `_INVALID`'s lawful exit (`artifact_revoked`, `artifact_expired` or `owner_unavailable`).
  - AM2-W2 is green: its head is B, and `x.artifact_id=h.artifact_id` is false.
  - AM2-W3 is green: A is sealed by beat 2, and beat 1's failure is not asserted.
  - It is below the bar of v1's B1, for three reasons:
    - the plan gives the clause parenthesized;
    - the lawful ordinary path still binds;
    - the stranded case is a pinned head that becomes invalid while pending, which still pages at the first deadline (`_PAGE_OWED`, `BASE:928–929`).
  - The cure is two assertions (A1).

## B — AM2-W4, the refused-current arm
- **The construction is lawful.**
  - It patches a method of the test double inside `with patch.object(GovernedHandoffFake, 'accept', …)`, exactly as committed P-W3 does (races `0425c9f9:2246–2251`). No product byte, clock or trigger changes.
  - The wrapper calls the real `accept`, which commits a `refused` receipt (`handoff_fake.py:316`, :329, :337–343), and then returns `Lookup('unavailable')`.
  - That is TC U4 (`TRANSITION-CORRECTION.md:28`: "SQLite may have committed before the unavailable result"). The fake's own `except` says the same: "A failed commit acknowledgement does not assert that nothing was accepted" (:345–348).
  - It is door 4678's D10 (`drive2_4678.py:66–92`).
- **What D10 measured at `276fde73`, whose `_recover`, `_restore`, `_intent`, `_enter` and M bytes equal BASE's** (the SMS unit's hunks at `249bbac2` do not touch them):
  - Beat 1 (`drive2.log:3`): `[0,"prepared",null,null,"accept_result","unavailable","reconcile",1]`; the episode `manual_required`/`backend_unavailable`, P true; store `{"refused":1}`.
  - Beat 2 (`:4`): `recovered 1`, `restored 1`; attempt observed `refused`; `awaiting_human` at index 0, P false; `seam_restored` `{"from_reason":"backend_unavailable","resolution":"refused","restored_phase":"awaiting_human"}`.
  - The plan's step-4 assertions and (a)–(c) are those observations.
- **(d) holds.** `next_due_at` = `entry_at + 60 s` is set at M:1148, and the restoration branch permits only `phase` and `manual_reason` (M:922, :962).
- **(e) holds.** `lookup` writes no calls row (:288–304), and pass 4 does not dispatch, because `awaiting_human` is not due about 10 s after entry.
- **The first assertion and the sabotage are what the plan says.**
  - At BASE, "latest" is "current" (index 0), so the case restores: green at birth.
  - Under `… AND x.contact_index=OLD.contact_index AND x.status<>'observed'`, the store reads none, so arm 1 requires `queued` (M:929–930).
  - The organ asks `awaiting_human` (`BASE:1162`, `phase = "awaiting_human"`), so the store refuses and the refusal is filed.
  - No `seam_restored` is staged, so (a) goes red, and the step-4 assertions are untouched.
  - Disclosure owed: A3.

## C — AM2-W1 with the seam returning on a second store
**Every sabotage's first red, re-derived.** The episode is at index 1, with no attempt there and index 0 refused on `fake1`. `fake2` has a fresh `store_uuid` (`cutc_fake`, :3287).
- **BASE:** `_CURRENT` (`BASE:910`) excludes it, and so does the store filter (`BASE:914`, index 0's store ≠ `fake2`). `restored` 0, so (a) is red.
- **σ1 (store read back to latest):** it is nominated (no current attempt, so the store is NULL). The organ asks `queued`; the store reads index 0 `refused` and requires `awaiting_human` (M:931–932), so it refuses. (a) is red.
- **σ2 (`_restore`'s read back to latest):** it is nominated. `_restore` sees observed `refused` and asks `awaiting_human`; it runs no store check on an observed attempt (`BASE:1160–1162`). The amended store reads none and requires `queued`, so it refuses. (a) is red.
- **σ3 (`_RESTORABLE` alone back to latest):** the latest attempt is index 0 on `fake1`'s store, and `(a.expected_store_uuid IS NULL OR a.expected_store_uuid=%s)` with `fake2` excludes it. `restored` 0, so (a) is red. v1's "masked" is correctly struck.
- **σ4 (M:930's requirement removed):** the end-to-end run is unchanged, and only the probe (g) is admitted, so it records None: red at (g) only.

**Restoring on a new store is what the product intends when the current index has no attempt.**
- `_intent`'s U0 check (`BASE:1216`) is `fake is None or (store is not None and str(store) != fake.store_uuid)`. `store` is the current-index attempt's (`BASE:1191–1192`), so with no current attempt a new attempt is inserted with `fake.store_uuid` (`BASE:1220–1223`).
- M:1058 requires only a non-null `expected_store_uuid`. No store check ties an episode's attempts to one store.
- TC U0 (:23) and S2 (:53) require the pinned store only "if an intent exists"/"if present".

**The second store changes no earlier assertion.**
- `fake2` is made at step 9, after step 5 (the beat with `fake1`), step 7 (no seam) and the probe (step 8).
- Every earlier read (attempts, episode, pages) is unchanged.
- (d) must be read through `gh.cutc_attempts`, because the route's attempts carry no `expected_store_uuid` (`handoff.py:553–555`). See A5.

## D — The replaced witness and the register entry
**True and nearly complete.**
- It says:
  - what E-W6 asserted: `restored [0, 0, 0]`, no `seam_restored`, `{'refused': 1}`, one page;
  - what replaces it and on what construction;
  - what is kept;
  - how it is reverted.
- The revert is right. Reverting commit 2 first restores `_CURRENT`, the latest-attempt read, the S5a comment and P-W3's note. Reverting commit 1 then restores E-W6. A lone revert of either commit leaves a red witness: E-W6 against the lifted organ, or AM2-W1 and AM2-W2 against the base.
- "Integrated locally only; lands after the founder rules FF-9" is there (§8).

**Against the register's own shape** (`W2/exchange/CHECKER_CHANGES.md:136–147`), it lacks three lines (A4):
- "The control that shows it can fail": the σ logs.
- "Disclosed ceilings":
  - each probe's base outcome is never shown by a red run;
  - D-1's precondition;
  - E-17's unmeasured windows.
- "Cost".

"What is kept" names the parking refused end to end and by the probe. It should also name the pre-return assertions kept verbatim: attempts `[(0,observed,refused)]`, `adapter_missing` at index 1 with one attempt, and one page before the seam returns.

## E — The PR-133 (2) comment
**The corrected comment is true.**
- `_recover`'s branch (`BASE:1127–1131`) runs only for an unresolved attempt with P true.
- It appends the first known receipt, which makes the attempt observed (the `outcome_observed` source, M:1138–1151), and clears `recovery_pending` in the same transaction (the guard's `recovery_completed` branch, M:866–874).
- That is TC S3 (:54): "r+1 outcome_observed … If P was true before … r+2 recovery_completed … two distinct facts".
- S5a (:58) is a same-receipt replay of a still-open projection; :90 places the S5a intermediate inside S3's own transaction.

**The dated note is the honest form.**
- P-W3's sentence "`_recover`'s comment names the close S5a" (`0425c9f9:2214–2216`) becomes false the moment the comment changes.
- Appending "(PR-133 (2): the second 0127 amendment corrected that comment to name S3.)" keeps the history and makes the pair true.
- It touches no line of the witness-words unit's P-W3 hunk (`0425c9f9:2227–2238`).

## F — Anchors, disjointness, instruments
**The second column is CONFIRMED on the committed bytes.** From `git show 249bbac2:…/handoff.py | grep -n`, `_BINDABLE` 809 and `_INVALID` 822 are `=`, and:

| Symbol | BASE line |
|---|---|
| `_RECONCILE` | 887 |
| `_CURRENT` | 903 |
| `_RESTORABLE` | 905 (LATERAL :909, filter :914) |
| `_pre` | 946 |
| `_rows` | 953 |
| `_uncertain` | 1001 |
| `_state` | 1021 (UPDATE/`bound` 1032–1035) |
| `_recover` | 1091 (regression 1108–1109; S5a comment 1128) |
| `_restore` | 1135 (read 1142–1151) |
| `_intent` | 1176 (join 1191–1192; U0 1216–1218) |
| `_enter` unavailable | 1307–1310 |
| `_isolated` failure | 1424 |
| `sweep` | 1434 (entry 1519; keys 1521–1524; arms 2 and 3 at 1535–1539) |

- `test_governed_handoff.py` at `249bbac2`: helpers :149, :175, :232, :796 and :3227–3384 are `=`; C-W4 is at :3524.
- Races at `0425c9f9`, all as the plan gives:
  - section rule :1579–1590; class docstring :1614–1620;
  - `SET LOCAL ROLE` :1635; `_oncall` :1639; `_session_gone` :1700–1704;
  - E-W6 :1885–1925; E-W6b ends :1950; E-W7 comment :1952;
  - P-W3 :2211–2256; class end :2037.
- The fake's anchors are right: `Lookup` :42, `lookup` :288, :300, `accept` :305, :316, :329, :337, :341, :343, :344.

**Disjointness.**
- **The SMS unit:** its hunks are at new :832–868 and the `sweep` docstring and pass-1b loop (:1444+, :1464+, :1479+, :1524+). None meets the plan's :809–816, :896–915, :1128 or :1142–1151.
- **The witness-words unit, integrated:** `git diff -U0 1be34465 0425c9f9` hunks are at old :1969, :2006, :2145, :2213 and :2258.
  - The plan's races hunks are :1579–1590, :1614–1620, after :1704, :1885–1950 and after :1950.
  - The P-W3 note appends after :2216, beside that unit's P-W3 text at :2227–2238.
  - No line is shared.

**Instruments.** The plan's table is right:
- `probe_0127_governed_handoff` (`db/apply_harness.py:204–294`) is named and not moved;
- no new `eh_refuse`, and no counted or flagged spelling;
- no new class or duplicate name (`grep "def _probe\|def test_AM2"` finds none in the races module).

## G — E-16 and E-27
- **The E-16 paragraph is true to my reading.** `_recover` holds ROWS, including the attempt row (`BASE:953–965`), before its regression check (`BASE:1108–1109`), so contention does not reach E-16's refusal.
- **The E-27 paragraph is true, with one precision** (A6): the false `clock_uncertain` needs the claim's `owner_claimed` UPDATE to fire after `_uncertain`'s guard took its clock (M:1032), not merely to commit during the wait.
- Opening E-27 separately and building nothing here is right (PR-138 (3)).

## H — What the founder is told
- **F-1** now has four options, (A)–(D). It says a human paged "manual required" may be acting by hand while the machine resumes, true today at index 0 (E-W6b). Its recommendations are reasoned. **Complete.**
- **The two-worker window** is told (§7), unmeasured, and changes nothing in the cure.
- **The wording** "the fake accepted contact 1's referral" is in §3 and §7; "reached" appears only as "never reached the fake".
- **No new word** is drafted.

## I — What v2 does that my v1 did not foresee
- **The step-order correction to my own cure text:** right (A above).
- **The `_probe` helper, as class apparatus.** It uses `handoff_named`'s exact tuple and `force_rollback` (`test_lifecycle.py:1130`), and returns None or `(sqlstate, constraint)`. Any other error, or a zero-row update, reads red, never a pass.
- **The P-W3 note in commit 2:** the fix commit touches the test module. It is disclosed, and numstat is still the three paths.
- **AM2-W2 to AM2-W4 inserted between E-W6b and E-W7** (D-8), not at the class end.
- **AM2-W1's (d),** which needs `gh.cutc_attempts` (A5).
- **AM2-W4's patch of the fake,** which needs its docstring disclosure (A3).
- **Runtime:** about +16 to +20 s in shard 1, derived; the brief cites 927.1 s at the tip against 1,800.

## BLOCKING
**None.**

## Advisory
- **A1. The organ clause written without its parentheses is caught by no planned witness. Assert, in the shared construction, that the first beat bound nothing and filed nothing.**
  - In AM2-W2's and AM2-W3's step 4, add `gh.cutc_organ(<beat-1 out>).get('bound') == 0` and `.get('failures') == []`.
  - Green at BASE and after the build: A is pending in beat 1, so nothing asks to bind.
  - Red under the unparenthesized clause: the organ asks while A is pending, and the store refuses.
  - Optionally add a pinned-own-head-revoked leg (a revocation without a replacement, then expect `artifact_revoked`). It is the lawful exit that clause strands.
- **A2. Name C-W4 as the witness of both clauses' null-artifact halves, and log those two sabotages.** Name `test_governed_handoff.py` :3524 and :2450. The two σs are the store clause without its first conjunct and the organ clause without its first disjunct. Otherwise "each new clause is witnessed" rests on an incumbent test the plan does not cite.
- **A3. AM2-W4's docstring should say its state is an apparatus construction.** Carry the same sentence PR-127 required of E-W7 and E-W7b: the wrapper forces TC U4's "committed, then unavailable". The frozen fake reaches it only if its own COMMIT acknowledgement fails (`handoff_fake.py:345–348`), which this campaign has not observed.
- **A4. The register entry should gain the register's other lines.**
  - "The control that shows it can fail": AM2-W1 σ1–σ4, with σ4 mandatory, and E-W6b's re-measured σ.
  - "Disclosed ceilings":
    - probe base outcomes are never shown in a red run;
    - D-1's precondition;
    - E-17's unmeasured windows.
  - "Cost".
  - In "what is kept", list E-W6's pre-return assertions kept verbatim.
- **A5. Say where AM2-W1's (d) and (e) read from.**
  - (d) reads `gh.cutc_attempts` (to_jsonb includes `expected_store_uuid`); the route does not expose it (`handoff.py:553–555`).
  - (e) is `gh.cutc_store(path1, db_util.TENANT)[1]` and `gh.cutc_store(path2, db_util.TENANT)[1]`; `cutc_store` takes the tenant.
- **A6. E-27's sentence, made precise.** "A claim whose `owner_claimed` UPDATE runs after `_uncertain`'s guard took its clock (M:1032), and commits while `_uncertain` waits on the card lock (M:1045)". This matters for the measurement agent's construction, not for this unit.

## On PR-138's decisions
- I would decide none otherwise:
  - B1's cure as written;
  - A3 and A4 adopted;
  - A7 local-only until FF-9;
  - E-27 measured separately;
  - built after the SMS and witness-words units and beside the ride-back.
- The orchestrator's D-1 to D-9 as the plan states them: agree.
- D-9 is right to ride with commit 2, because PR-133 (2) names this unit and the note announces the change.

## Could not verify
- **Nothing ran.** Every first red, every green at birth and every σ outcome here is by reading, including the unparenthesized-clause behaviour and the two-store reds.
- **AM2-W4** rests on D10's run at `276fde73` and on my reading that its paths are byte-equal at BASE.
- **The SMS unit's integration sha** is unknown. Its door (4695) had not returned when I read. If it changes the file, the maker re-greps.
- **Runtimes** are derived.
- **Whether any non-test database has applied 0127** is unknown.
- **The executor order** (a BEFORE ROW trigger's body runs after its row is locked) is my knowledge of PostgreSQL, not measured.

SAFE
