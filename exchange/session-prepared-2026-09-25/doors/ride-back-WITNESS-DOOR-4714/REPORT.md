*Saved by the orchestrator from door 4714's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4714: the ride-back's second-round witnesses (maker 4696, branch `claude/gh-ride-back-witness-4696-r2`)

## Basis
- **The tip judged.** `327fb6f0b08777d7310be70515e8566b1b45576d`, tree `3e90b445482cba4dd5c504bbaaf7b6de5d169e79`.
  - `git log 8e9a12da..HEAD` shows three commits: `2d168052` (parent 8e9a12da), `0f2f4948` and `327fb6f0`.
  - `git diff --stat 8e9a12da HEAD` shows three paths, insertions only: `test_verification.py` +2403, `test_statespec.py` +59, `Holds.test.tsx` +30.
  - Per commit: `2d168052` is 1939/0 plus 30/0; `0f2f4948` is 658/194; `327fb6f0` is 59/0.
  - The cherry-pick is byte-equal to the first round: `git diff --stat f7b82e81 2d168052 -- <both files>` printed nothing (exit 0).
- **Where I ran.** Everything ran from my own detached worktree, `S/4714/wt`, made with `git -C W2 worktree add --detach … 327fb6f0`.
  - The command form was `SPINE_TEST_WORKER=4714 PYTHONPATH=<wt> python3 -B -P -m unittest …`.
  - The `-P` flag keeps the session's own checkout off `sys.path`. I checked this: the imported module's `__file__` resolved inside `S/4714/wt`.
  - Docker was up (`docker info`) before any run.
  - The worktree was removed at the end.
- **What I read whole:** PLAN-V3.md; PLAN-V3-ERRATA-1-REV-2.md; door 4689's V3-REPORT.md; PR-146, PR-149 and PR-151; rulings 134–137 and 147 (records checkout at `c4c4575d`); maker 4696's REPORT-r2.md; THE_HANDOFF §8.
- **Effort.** I ran at extra-high effort, as my definition sets; the founder asked for high.

## 1. The red re-run (worker 4714, container `spine-intake-test-pg-4714`, port 10215, one run at a time)
- **`RideBack`:** `Ran 22 tests in 137.772s` / `FAILED (failures=22)`, exit 1, wall 138 s.
  - `grep -c '^FAIL:'` gives 22 and `grep -c '^ERROR:'` gives 0.
  - I extracted the first-red frames with the maker's own `firstreds.py` and diffed them against their `red-tip.firstreds.txt`, dropping only the AssertionError lines (they carry per-run UUIDs). The diff is empty (exit 0, 50 lines).
- **Each first red on the tip** (in brackets, the errata's anchor at f7b82e81, re-anchored to the same statement):
  - E1 `:1861` (errata `:1811`), inside `_refused`, at `:1637`: `200 != 409`.
  - W-AT `:2025` (errata `:1966`), at `:1637`: `200 != 409`.
  - W-PRIV `:2729` (`:2370`): `404 != 200`.
  - W-TOK `:3128` (`:2738`): `404 != 200`.
  - W-WHO `:3274` (`:2856`), inside `refused`, at `:3265`: `404 != 409`.
  - W-WITHDRAW `:3343` (`:2903`): `404 != 200`.
  - W-WORDS `:3400` (`:2941`): `404 != 200`.
  - N1 `:2299`, N2 `:2408`, N3 `:2471` and N5 `:2582`: each the first approval, `404 != 200`, as the errata predicted ("not 200").
  - The KEEP rows: ENCL `:2099`, FREEZE `:2146`, HOLDS `:2197`, LAPSE `:2248`→`:1637`, NW `:2653`→`:1637`, QUIET `:2833`, RACE `:2933` (`[404, 404] != [200, 409]`), RECOVER `:2970`→`:1637`, STOP `:3032`, UNSURE `:3199`, WORDS_CHANGED `:3474`.
  - I printed each errata line at f7b82e81 and at the tip; they are the same statement.
- **`test_statespec`:** `Ran 34 tests in 3.160s` / `FAILED (failures=1)`.
  - The one failure is `TestReopenEdge…` at `test_statespec.py:581`: `'resolve_reopen' not found in [...]`. That is a FAIL at its first assertion.
- **`test_verification`, as collected:** `Ran 42 tests in 153.786s` / `FAILED (failures=22)`, wall 154 s. All 22 are RideBack; 0 ERROR.
- **As a script** (`python3 -B <wt>/packages/spine/tests/test_verification.py`): `Ran 42 tests in 154.388s` / `FAILED (failures=22)`, wall 155 s. All 22 are RideBack; 0 ERROR.
- **The incumbents:**
  - `test_suite_integrity`: `Ran 6 tests in 33.640s` / `OK`
  - `test_archmap`: `Ran 13 tests in 4.865s` / `OK`
  - `test_tenancy_guard`: `Ran 11 tests in 16.579s` / `OK`

## 2. The witnesses against the errata's table and the rulings
- **Count.** 22 = 11 KEEP + 7 CHANGE (E1, W-AT, W-PRIV, W-TOK, W-WHO, W-WITHDRAW, W-WORDS) + 4 NEW (N1, N2, N3, N5). N4 is in `test_statespec`. W-NO is gone.
- **N1** (`:2265–2363`) asserts:
  - the ask `answered/no` with `answered_at`;
  - exactly one staged `verification.negative`, with `{class, leaf, ask_id, answer, negatives: 1}` and actor `reporter-of:<report_id>`;
  - the tuple `('active','in_progress','protect_complete')`;
  - the thank-you page and the holds row;
  - the attestation 409 in the store's own sentence (`verification.py:236`; the route maps ValueError to 409 with `str(e)`, `console_api.py:3372`), with nothing written;
  - approve 409 naming `not_work_done`, with nothing written;
  - three dead words on the spent link;
  - `answered_no == _answered_no()`;
  - the ledger lists the literal;
  - a proof beat with `errors == {}` and no `unobtainable`.
  - This matches v3 §5 N1 with A5 and A8: `_refused` is not used, and the helper is redefined.
- **N2** (`:2381–2437`): the NO; the next fix by `_next_fix` (a beat, then the console close); `ask the reporter first`; the old link dead by GET and by POST; approve 200; a new token on a new SMS; YES → `verified_resolved`; the staged order negative, then confirmed. As v3.
- **N3** (`:2440–2541`):
  - One open task of the right kind, and `stale_pending`.
  - Payloads `[(1, None), (2, task)]`.
  - The stale lane and the holds `open_tasks`, each filtered by the task's own id.
  - An after-hours beat, then the `spine.pages` row filtered by `subject_id = task`.
  - The next fix BEFORE the resolve (`:2520`).
  - Approve 409 and the attestation's escalation sentence while the task is open.
  - The resolve clears `stale_pending`, and approve is then 200.
  - No `_answer_clocks` runs on the card after the walk. All as v3 N3 with A8.
- **N5** (`:2544–2621`): the four steps in the errata's order — the GET renders; YES gets the unknown token's bytes with nothing staged and the ask unchanged; after one no-adapter beat the ask is still `sent`; NO gives 200, the thank-you, exactly one `negative`, `answered/no`, and `('active','in_progress','guiding')`.
- **W-TOK:**
  - Leg (a), `:3156–3163`: the GET is 200; YES is dead; the overlay is restored in `finally`.
  - Leg (b), `:3164–3172`: `resolve='in_progress'` by fixture; the GET and all three words are dead; restored in `finally`.
  - `_written()` is compared across the whole block, and no beat runs after `:3129`.
- **W-WITHDRAW:**
  - Leg 1: approved, elevated, one no-adapter beat → `('withdrawn','not_askable:elevated')`, plus the count and the holds row.
  - Leg 2: sent, elevated, a beat → the same why, then POST `no` is dead.
- **W-WHO's ruling-137 row:** provenance `'false'`; a roster write; approve 409 naming `number_unmatched`; nothing written.
- **W-PRIV's NO leg:** its own card; the NO scanned as a staged payload and as a sealed actor; escalation rows scanned. `endpoint` in the NO's payload is caught through `number[-7:]`.
- **W-AT:** the `answered/no` row (`:2036`) expects `ask the reporter first`; the escalation row (`:2037–2041`) expects "a named human answers the escalation first".
- **E1:** the key at `:1896`. **W-WORDS:** `ride_back.DRAFT_MARK` and the mark on the page (`:3444–3447`).
- **Promises of rulings 134–137:**
  - 134 is witnessed: seal and edge by N1 and N4; visibility to the operator by the holds read and ledger, and to the maintainer by the beat report (N1); re-ask by N2; escalation by N3.
  - 135 is witnessed: N1 and N4.
  - 137's texted half is witnessed by W-WHO. Its web half is not built.
  - **136's negative half — no ask without a named operator's approval — is witnessed nowhere** (A2).
- **The 11 KEEP rows are byte-identical.** The maker's `keep.py` gives identical 16-hex digests at f7b82e81 and at the tip, equal to their published values (ENCL `83736207e22324fd` … WORDS_CHANGED `7e5d0fe871f51cbb`). My own script (`keep4714.py`: padded source segment and `ast.dump`) also finds all 11 equal.

## 3. Would each designed sabotage give a FAIL, never an ERROR? (by reading)
- **Each designed sabotage lands on an `assertEqual` or `assertIn`, so each is a FAIL:**
  - E1 at `_refused`'s 409.
  - W-AT: the `approved` row, and the escalation clause at `_refused`'s `assertIn` (the other sentence answers).
  - N1: tuple `:2321`.
  - N2: second approval `:2417`.
  - N3: `len(tasks)` `:2494`.
  - N5: σ1 `:2612`, σ2 inside `_dead`, σ3 `:2607`.
  - N4: `assertFalse` at the `in_progress` case.
  - W-PRIV: `assertNotIn`.
  - W-TOK: `:3158`, and the expired link in `_dead`.
  - W-WHO: `refused`'s `:3265`.
  - W-WITHDRAW: `:3348` and `:3366`.
  - W-WORDS: `:3445`.
- **No vacuous assertion that decides a verdict.** Where one leg alone could pass on a wrong product, a sibling covers it:
  - N5 step 3 would pass with no WITHDRAW at all → W-WITHDRAW leg 2 catches that.
  - N5 step 2 would pass if every word were refused → N5 step 4 catches that.
- **The fixture states match what the product writes.**
  - W-AT's task row plus `stale_pending` is exactly what `escalation._open` and `open_task` write.
  - N5's rows equal the engine's (section 4).
  - Two assertions are vacuous by construction, and the maker says so: W-PRIV's escalation-row scan, and E1's zero half (N1 covers its non-zero half).
- **ERROR paths off the designed sabotage:** see A4.

## 4. The maker's departures
- **N5's fixture, driven.**
  - Driver: `S/4714/drive/drive4714.py`, a scratch subclass of `RideBack` with one method, `test_drive`, on my container. Result: `Ran 1 test in 20.657s` / `OK`.
  - Negative control, a lone owed slot on a `protect_complete` card: `CheckViolation stored card holds are inconsistent`, raised at COMMIT from `validate_card_holds`. The audiences stayed `[(0,'served')]`. So 0126's deferred trigger is live.
  - N5's exact code committed. Tuple `('active','work_done','guiding')`; audiences `[(0,'served',None,None),(1,'unserved',None,None)]`.
  - The store's own engine, `commit_action(conn, T, card, "audience_added", None, rides="impact.assessed")`, on a sibling card wrote the same tuple and the same audiences (`rows equal … True`). It stages nothing (rides).
  - So the rows are exactly what `audience_added` writes (`model.py:548–549`; `apply.py:396–419`). What the fixture lacks is only what the surrounding confession adds: its `impact.assessed` on a harm-correction snapshot, and its notice. No N5 assertion reads either.
  - The beats that followed reported `errors {}` (no adapter, then the wire), with `discovered` 0. A fresh `_walk` afterwards passed; its beats assert `errors == {}`.
- **The two sentences.**
  - "A named human answers the escalation first" is the plan's own: v3 §1.5e quotes it.
  - The kind `ride_back_negatives` in the approve 409 is the maker's choice. v3 §1.5a step 4 names the condition, not the detail (A3).
- **`card_moved` is pinned by no witness** (the maker's disclosure is true). The cost, and where a witness is owed, are in A1.
- **The shared helpers changed; no KEEP row's behaviour changes.**
  - `_beat` passes `window_at=None`, which is `worker.beat`'s own default (`worker.py:1648`).
  - `setUpClass` adds four slots that only the new rows read.
  - `_held_by_no` is removed, and no remaining method calls it (grep shows only `_answered_no` at `:1708`, `:2351`).
  - `_next_fix` is used only by N2 and N3. The new constants do not collide.
  - Rows the new tests leave behind do not reach a KEEP assertion:
    - N3 ends by leaving one `approved` ask, and W-AT leaves an open escalation. KEEP rows filter by their own phone, `client_ref` and card.
    - The send cap is `RATIFIED_PER_BEAT = 10` (`worker.py:878`), and at most two approved asks meet any wire beat.

## 5. The SMS distress arm
- `_SMS_ONLY_ENGAGED` selects `overlay='engaged'` cards only (`handoff.py:857–865`).
- The class engages an overlay at exactly two sites: W-TOK `:3157` and W-WHO `:3273`. Each is restored in a `finally` (`:3163`, `:3276`).
  - Between each engage and its restore there are only HTTP calls (page GET/POST, approve) and SQL reads.
  - No `api/` module imports the worker (grep is empty), so no route runs a beat.
  - W-WITHDRAW no longer engages.
- So once the product exists and those legs run in full, no beat meets an engaged card from this class.
- The maker's probe output (`handoff-probe.out`) reads `BEATS 44`, `…alive: 0`, `SUM discovered: 0`. That is their measurement; I re-derived the conclusion by reading and by the drive (`discovered 0`), not by re-running their probe.

## 6. The register entry and the INTERFACE AS WITNESSED
- **The register entry.**
  - Items 1–15 match f7b82e81's `:2230–2261` word for word, apart from line joins.
  - Items 16 and 17 are paraphrases, not "verbatim" (A5).
  - The span is `2201–2267` by AST; line 2268 is blank. The maker says so in a note.
  - The retired set (7, 8, 10, 13, 16) and the surviving set (1–6, 9, 11, 12, 14, 15, 17) together cover all 17. Every surviving line is in N1.
  - As run: `:2299`, `404 != 200`. The disclosed changes to other expectations cover every weakening in `0f2f4948`. I read its removed lines; W-PRIV, W-WHO and W-WORDS only gain assertions.
- **The 18 interface items.**
  - Pinned on the tip: 1, 3, 4, 5, 6, 7, 8, 9, 11 (the five fixture writes all driven lawful), 12, 13 (`_next_fix` driven: organ 9 drafted exactly one order for a reopened card, and the close walked it to `work_done`), 14 (the stale lane, `open_tasks` keys, the after-hours page row `(card, ONCALL)`, and the resolve clearing `stale_pending` — all driven on the tip), 15 (the ledger has `entries[].literal`, driven), 16 and 18.
  - Item 17 is pinned by `Holds.test.tsx`, which I did not run.
  - Item 2's "present only when non-zero" is pinned by a RideBack witness only for `answered_no`.
  - Item 10's `card_moved` is pinned by nothing.
- **Constraints the plan did not fix:** the kind in approve's 409 (item 5), and `escalation_task_id` absent rather than null at n=1 (item 8, N1 `:2319`) (A3).

## 7. Runtime
- **Measured:** the class red takes 137.772 s (wall 138 s); the module takes 153.786 s collected and 154.388 s as a script. The 20 incumbent tests account for about 16 s, by difference.
- **Shards, by the runner's own code.** I imported `statespec_shards.py` read-only at the tip and ran `discover()` / `partition(…, 6)`:
  - 153 modules; shard sizes `[26,26,26,25,25,25]`; `check_complete` returns `[]`.
  - `test_verification` is in shard 3; `test_statespec` is in shard 2.
- **The same at earlier tips.** I replicated the partition at 276fde73 and at 8e9a12da from `git ls-tree` and `cat-file -s`: the placement is identical, shard 3's membership is identical, and no shard-3 test module changed between 276fde73 and 8e9a12da (empty `diff --stat`).
- **Arithmetic, not a measurement:** PR-132's 673.8 s for shard 3 plus the measured 137.8 s red gives about 812 s red.
- **Green is not measured.** The plan's 850–1,075 s is 0.47–0.60 of the 1,800 s per-command cut-off (`evals/run_evals.py:267`). The workflow sets no `timeout-minutes`.

## 8. Bound and sealed files
- `git diff --quiet 8e9a12da HEAD -- <path>` exited 0 for all 30 paths I checked:
  - the 14 files bound by `tools/stranger_sources.json`;
  - the 12 paths in `tools/session.py`'s `SEALED` list;
  - `1_Vision.md` and `CAMPAIGN_CONTRACT.md`;
  - `tools/session.py` and `tools/stranger_sources.json` themselves.

## BLOCKING
**None.**

## Advisory
- **A1. `card_moved` is pinned by no witness, and a witness is owed in THIS unit (U-RP), not the window's-end unit.**
  - WITHDRAW is part of U-RP's housekeeping (errata §1.5b, passes 4a and 4b). U-CU owns only `closable` and `_terminal`.
  - What it costs: the why's spelling can drift with no red. A build could also omit the moved-card branch entirely:
    - approved asks would then end by T1 or NOT_SENT, under another why;
    - sent asks would sit `sent` until LAPSE, up to 72 h, while answers are refused (W-TOK (b)).
    - There is no harm to a person. The operator's holds read would show an open ask on a card that left `work_done`, and "withdrawn visibly with its why" would go unwitnessed for this cause.
  - A cheap leg, before the build: a fixture move to a `resolve` that organ 9 does not draft for (for example `verified_resolved`), one no-adapter beat, then `withdrawn('card_moved')`. Do it for an approved ask and for a sent one.
- **A2. Ruling 136's "a named operator approves each ask" has no negative witness.**
  - Every test approves before its first wire beat on a `work_done` card.
  - W-ENCL leaves its second card askable with no ask, and later wire beats run with nobody reading that card.
  - So an auto-asker would pass every witness.
  - The plan's table did not ask for this witness. One assertion in E1 would pin it: a wire beat after the walk and before the approval sends nothing to the reporter and writes no ask.
- **A3. Two pins that go beyond the plan's letter bind the builder through the maker's interface.**
  - N3 `:2524`: the approve 409 must contain `ride_back_negatives`. v3 §1.5a names only the condition.
  - N1 `:2319`: `escalation_task_id` must be ABSENT at n=1. `null` would fail, although v3 writes it `[escalation_task_id]`.
  - Adopt both explicitly in the build brief, or relax them.
- **A4. Some undesigned breaks go red as ERROR, not FAIL.**
  - N1's first named failure mode, "not sealed", raises ValueError at `[negative] = …` (`:2310`) → ERROR.
  - The same idiom appears at `_next_fix` `:2371`, N2 `:2422`, N3 `:2483` and W-WITHDRAW `:3365`.
  - Designed sabotages are unaffected, and this is round 1's house style. The cure is a count assertion before unpacking.
- **A5. The drafted register entry calls items 16 and 17 "verbatim", and they are paraphrases.**
  - The bytes are f7b82e81 `:2262–2264`, `assertEqual(self._tuple(card), ("active", "work_done", "protect_complete"), "the machine closed a card over a person's NO")`, and `:2265–2266`, `assertEqual([lit for lit, _p in self._staged(card) if lit == "verification.unobtainable"], [])`.
  - The span is `2201–2267`. The hand should write these.
- **A6. A compressed quotation is attributed to ruling 147.**
  - The comment at `test_verification.py:1274–1277` quotes ruling 147's "own words: "carry the mark 'DRAFT, not locked'"".
  - `RULINGS_2026-09-30.md` §147 has no such string. The founder's selected text marks operator screens ("land marked 'DRAFT, not locked'"). The member-page mark is the hand's reading ("carry the same mark").
  - This is the errors ledger's species of quotation marks around compressed canon. Correct it in a later commit.
- **A7. Unwitnessed plan rules, and citation nits.**
  - Approve's refusal on a `lapsed` newest ask (errata §1.5a, §1.8) is witnessed nowhere; C4 as tabled asserts only the attestation.
  - v3 §3 says the export's `verification.negative` lets a stranger tell a No from silence. No witness reads the NO through the verifier; a `_skeptic` read in N1 would pin it.
  - W-PRIV's escalation scan is vacuous, and N3 does not scan the n=2 seal or the task row.
  - In the interface, item 12 cites `:3295–3298`; the provenance read is at `:3299–3302`.

## Could not verify
- Any green behaviour and any sabotage run. No product exists; every leg past each first red is judged by reading, or by driving its fixture on the product tip.
- `Holds.test.tsx` and the web run: not in my mandate, and not run.
- Whether N3's final `stale_pending == False` holds on a green run. I reasoned it from the stale arms (`escalation.py:188–306`): none clocks an active card with an acknowledged assignment. Not run.
- Whether C4's export verifies over N5's fixture state. My proof beat had no terminal work to do (`{"resolved": 0, "returned": 0, "held": []}`), so nothing is established.
- The maker's 44-beat probe: read, not re-run.
- PR-132's 673.8 s: not re-measured. The shard itself was not run.

## Closure
- **Wrote only under `S/4714/`:** run logs; `firstreds.py`; `keep4714.py`; `drive/drive4714.py` and `drive/drive.log`; `r2.diff`; `tv-f7b.py` (a scratch copy of the f7b82e81 file); `shard3.txt`; volume lists.
- **The scratch worktree** was created and removed through W2 (`worktree remove` exit 0). That registered and then deregistered it in W2's shared git metadata, as the brief directs.
- **W2** is at `8e9a12da` and clean. The maker's branch tip is still `327fb6f0`.
- **Container** `spine-intake-test-pg-4714` is absent (count 0). No new volume: 7 before, 6 after, none new.
- No network, no `gh`, no push, no `git stash`, no walled path opened, no other worker's container touched. No harness refusal occurred.

SAFE
