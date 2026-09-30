*Saved by the orchestrator from door 4688 (send-crash recovery plan, re-check of v5)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 6 of 6 in that transcript.*

# DOOR 4688: re-check of the send-crash recovery plan v5, which replaces v4 and Errata 1, judged at r17 `d3c31be4`

## Basis
- **Who I am.** I am DOOR 4688, Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined.
- **What I made.** None of v5. Investigator 4684 wrote it, maker 4702 wrote the ten witnesses, and no build exists. My only part is having judged its earlier versions.
  - In my own scratch worktree I wrote a re-derivation of v5's two web witnesses and of its `CaseRoom.tsx`/`Holds.tsx` design. That was a measurement, not a maker's product. It never left `S/4688/`, and the worktree is removed.
- **Tips.**
  - Product: r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`. `git -C W2 rev-parse claude/r17-integration` returns the same sha.
  - Witnesses: `55a1000c`.
  - Records C: HEAD `7fb00e4b`. PR-187 and PR-188 were read there.
- **Read whole:**
  - `PLAN-V5.md` (1,477 lines);
  - PR-187 and PR-188;
  - my round-5 report's findings (the file `RECHECK-V4-ERRATA-1-REPORT.md` that v5 cites).
- **Re-read at `d3c31be4`, for the anchors v5 adds:**
  - `CaseRoom.tsx` (`:64-98`, `:134-145`, `:217-240`, `:336-356`, `:374`, `:660`);
  - `Holds.tsx` (whole), `notice_read.py` (`:158-175`, `:415-435`);
  - `protect.py:147-235`; `lifecycle.py` (`:132-135`, `:165`, `:505-515`); `reassess.py:77-80`; `model.py:626-634`;
  - `restore_reach.py:200-226` and `:584-800`; `confession.py` (`:150-260`, `:1160-1170`, `:1360-1375`, `:1436-1580`);
  - the census files `test_console_panel_sentences.py`, `test_console_lexicon.py`, `test_console_route_guard.py:150-172`;
  - journey 4 (`:40-75`, `:425-455`), `test_living_loop.py:1318-1440`;
  - every bound file, grepped for sentences the unit falsifies;
  - `web/tsconfig.json` and `package.json`.
- **What I ran**, from my own worktree and my own container:
  1. **The two web witnesses, before the build.** v5's W-CR and W-H as I re-derived them from §5.3, on the unbuilt tip:
     - `tsc -b` exited 0;
     - vitest: **3 failed | 99 passed**, each case failing at v5's predicted first expectation.
  2. **With v5's design applied:**
     - `tsc -b` exited 0; vitest **374 passed (11 files)**; `npm run build` exited 0;
     - the console censuses (panel sentences, lexicon, design, readability): **57 tests OK**;
     - tooth 4's diff over `CaseRoom.tsx`: added `[]`, removed `[]`, unratified `[]`.
  3. **Two of v5's sabotages, applied and then restored** (`cmp` equal after restore): drop `!ended`, and compute `live` from both lists. Both turned red at the predicted expectations.
  4. **The ten at r17**, with `55a1000c`'s file placed in my worktree: **16 tests, 10 FAIL (no ERROR), 6 pass**.
  5. **E10 item 4, re-driven at r17** (`Ran 1 test … OK`).
  6. **The canon cell, recomputed from v5's own bytes.**
- **Clock.** 22:40:59 to 22:59:43 IST, 2026-09-30, read with `date`.
- **A correction to my round-5 report, append-only.**
  - That round's E10 drive ran under `python3 -m`, which puts the working directory ahead of `PYTHONPATH`. It therefore imported the session's own tree, `ac26388c7` (migrations only to 0125), not r17. Its words "driven at r17" are not true of that run.
  - The other round-5 measurements put my worktree first on `sys.path`, and they stand.
  - I re-drove it today at r17 with `python3 -P`, printing the imported module paths from my worktree. The result is the same (finding 5).

## Findings

### (1) My B1: cured, judged against the bytes
- **Nothing reads the ended confession as pending, on either surface.**
  - Measured with my re-derivation of v5 §1.11 on the ended card of W-CR's fixture:
    - the case-room kicker reads exactly `approved · send_ended · urgent · harm correction`;
    - the card's text matches no `\byet\b`, and none of "signed, not yet sent", "standing", "has not finished" or "recalled in the case-room";
    - it has no `.nodeliv`.
  - The ordinary approved card still reads "signed, not yet sent" and "Nothing has been dispatched for this notice yet.", both true.
  - On the Holds panel:
    - the ended send is its own card: "DRAFT, not locked", `1 · send_ended`, the row `notice · send_ended`;
    - it is in no in-flight row;
    - slot 0 reads `obligation · send_ended`, marked, with none of the live sentences and no act;
    - the in-flight slot 1 still reads "a notice is standing to these people … has not finished";
    - a card held only by an ended send renders neither the calm sentence nor the refusal.
- **The panel-sentence census, over v5's edits.**
  - v5 hoists the comparison above `return (` and changes the ratified block's condition to `n.deliveries.length === 0 && !ended`.
  - Tooth 4 sees no string added or removed and nothing unratified. The whole census passes, including the marker-proximity tooth.
  - The same comparison written inside the rendered block would be read as prose (measured in round 5). v5 avoids that.
- **No act is offered that the store refuses.**
  - The third-state slot and the `EndedRow` carry no act. The store refuses a discharge while a notice on the slot is in flight (`protect.py:147-157`).
  - The case room offers Sign and Refuse only for `draft`/`pending_approval` (`CaseRoom.tsx:374`, `:660`).
- **Nothing points the ended confession's operator at a screen that does not exist.**
  - The new rows carry no meta.
  - The confession-page draft drops "Withdraw … in the case room".
  - The field comment names the route and says it has no screen.
  - The withdraw screen is §7's U4.
- **What is left, and why it does not block.**
  - **F1.** His drawn "The correction reaches the same audience through the same machinery." still renders on the ended card.
    - v5 is right that it cannot be conditioned without rewriting the pinned `confession:sealed` ternary (`test_console_panel_sentences.py:560-570`).
    - It is named in §2 and §3, is in his screenshot set, and goes to him (§8 item 6).
  - **The incumbent pointers for an ordinary approved notice** are named and left to U4 (A6).
  - Neither is a claim the plan makes falsely.

### (2) A1–A14 of my round-5 report, one by one
- **A1: cured by a lawful path.**
  - The flag rides on the nested `Confession` object: `send_ended`, computed server-side with `SEND_ENDED_CONFESSION`.
  - Journey 1 pins only the top-level key set (`:218-220`, `:571`), and no test pins `Confession`'s keys (grep).
  - `Confession` is built only when `correction_event_id` is set (`notice_read.py:425-430`), and the one production writer sets it (`confession.py:1366` via `:1168`).
  - No bound file moves and no instrument is weakened. A ceiling is noted at A10.
- **A2: cured.** There is no `??`. The census passes, including the fallback-site equality (measured).
- **A3: cured; the order is one thing.**
  - `confession_reach` runs first, under D1's locks.
  - Then the ending is staged with `last_inch_tasks = len(members)`, then the inserts and their stagings. `staging_seq` keeps that order.
  - A plain INSERT either returns its row or raises and rolls the whole candidate back, so the count is exact.
- **A4: cured.** The named-resolution check and `ON CONFLICT` are gone, and the sabotage aimed at them is withdrawn. 0091's index turns an impossible duplicate into a loud refusal. The sweep's opener remains the only other production writer (grep: `restore_reach.py:772`).
- **A5: cured.**
  - Every candidate is isolated with `except Exception`, re-raised if the connection is closed.
  - A refusal is recorded as `outbox {id}: TypeName` plus a count for `UnclassifiablePerson` (`member_refs` exists, `:205-223`). The exception's sentence is never recorded.
  - DL-4 gains a second candidate, and its hook text (D2's two markers) is unique to D2.
- **A6: cured.** Every such task is `high_need = false`, stated with its cause, and goes to him (§8 item 5).
- **A7: cured.**
  - Both roads are stated. (b) reaches road 1 only; (c) reaches both.
  - Letting the machine end an expired apology is flagged as his word.
- **A8: cured.**
- **A9: cured.** `SEND_ENDED_CONFESSION` spells the correlation once. Because the kicker keys on it, a freshly re-approved ordinary notice is unaffected.
- **A10: cured (measured).** The fixtures go through the `unknown`-typed readers, and `tsc -b` is green at the witness tip and at the build tip, with no cast.
- **A11: cured** by U3's entry and the screenshot set.
- **A12: cured**, with one new wrong prediction (A2 below).
- **A13: cured,** and extended by journey 4, which v4 had docketed and I missed. v5 is right that its `:58-67` gap list becomes false: no reaper, `mark_ambiguous` with no production caller, no last-inch task for an ambiguous-only person, no dead-letter. It is bound at `stranger_sources.json:20`, digest `0856af7b…` equal to the file.
- **A14: cured.**

### (3) The plan-door charge over what v5 changed, and the consolidation check
- **The design against the bytes.**
  - The holds split is now one statement over alias `n`, split in Python, so the union equals the in-flight clause by construction.
  - `_assert_connection_contract` enforces READ COMMITTED (`dispatch.py:154-215`).
  - The model, homes and counts are unchanged from what I measured in round 5 (7144 / 30,620 / 48).
  - The canon cell, recomputed from v5's bytes: **807 bytes, sha256 `10c4f7d0…2d`**. Line 997 is 70 bytes, `4cbbd4b2…a9bd`. The parse goes 93 → 94, adding exactly `notice.send_ended`.
  - Journey 4 comes under PR-187 (1)'s rule.
  - `test_living_loop`'s expired-apology witness (`:1318-1440`) is unaffected: its `dispatch` without a wire is skipped, and nothing in it is due.
- **Nothing refuted earlier is carried back.** SKIP LOCKED on both sides, the seal in both branches, ruling 147 attaching, no `?? []`, no pointer to a case-room recall in the new rows, and no unreachable sabotage are all kept.
- **Lost in the consolidation.** v5 says "A maker reads only this document", yet it points back to v4 for text a maker needs:
  - DL-2, DL-3 and FC say "As v4";
  - the rail read says "unchanged from v4": `unknown`'s scope and `since`, `paged`, the orderings and the docstring contract are only in v4 §1.10;
  - `correction.py:197-199`'s new definition, the reason CHECK comments' text, journey 3's re-worded message, and the lexicon and register placements are gone.
  - This is A1 below, mechanical but needed before any maker starts.
- **Anchors named wrong.** `restore_reach.py:640-647` is cited for the refs-bearing message; that range is the query, and the two raises are at about `:647-661`. Every other anchor I checked is true.

### (4) The ten witnesses at `55a1000c`: v5's "each carries unchanged, re-cut by cherry-pick, none replaced" is verified
- **By the bytes.**
  - `55a1000c` adds only `test_send_deferral.py` (+1455).
  - That file is identical at `1be34465` and `d3c31be4` (`git diff --stat` is empty).
  - `1be34465` is not an ancestor of r17 (exit 1).
  - The borrowed race helpers hash `20c0188b…` at both commits.
  - The helpers the new witnesses use exist in the file: `_correct`, `_confess` with a two-day expiry, `_age_lease`, `_refusals`, `_watch`, `_newer_snapshot`, `_end_own`, `QUIET`.
- **By a run at r17.** Each of the ten FAILs, none ERRORs, at exactly its table first red:
  - `'reap: RuntimeError: fictional fault' not found in ''`;
  - `0 != 1`;
  - `(1) Y never reached a claim`;
  - `0 not greater than or equal to 1`;
  - `(1) Y never listed the item…`;
  - `(1) Y never reached its statement 2…`;
  - `{} != {'loop-okafor': …}`;
  - `('executed', 0) != ('executed', 1)`;
  - `'dispatching' != 'notice_active'`;
  - `[] != [('loop-okafor', …)]`.
  - The six `Deferral` tests pass.

### (5) What goes to the founder (§8)
Each item is his, says what it decides, gives a first and second recommendation and what is built meanwhile, and resolves nothing of his:
1. the words to seat;
2. the four provisional numbers;
3. the count fork;
4. the reopened card on two roads;
5. most-at-risk standing for harmed people;
6. F1;
7. the screenshot set.

The present behaviour behind item 4 is true at r17 (re-driven today):
- the expired apology rests `('pending', 0, 'approved', True)`;
- the withdraw answers 200 and the next beat reports `recalled: 1`, yet the correction still holds `awaiting_confession`;
- re-confessing answers 409, "ALREADY been confessed";
- a second correction's apology flies once and is resolved;
- three beats later: `returned 0`, the card is still `reopened_for_correction`, and the holds read is `[(c1, one, 'awaiting_confession', 1)]`.

One fairness gap: (c) is now the first recommendation, but its whole cost is not stated (A5).

### (6) Can a witness maker and a builder build from v5 alone, asking nothing?
Not quite. They would have to ask for:
- DL-2, DL-3 and FC, and the rail read's `unknown` and `paged` definitions (A1);
- the right expectation for DL-5′ (10) (A2);
- who makes journey 4's words commit (A3).

Everything else is buildable as written. The web half and the ten are proven by run.

## What a person sees
- **The harmed resident.** Nothing is sent. A last-inch task opens under `send_ended` (always ordinary need). A named human reaches them and closes it in their name.
- **The on-call.** A page with facts and the raw kind (where a contact and a window seam exist). The words wait for his seating.
- **The operator in the case room.**
  - The kicker reads `approved · send_ended · urgent · harm correction`, and no Delivery sentence renders.
  - The triad and the confession line with its tie still show, including his drawn sentence F1, which is not true of this apology and is his to strike.
  - No act is offered.
- **The operator on the Holds panel.** A marked `send_ended` card, and a marked third-state slot `obligation · send_ended`, with no act. The panel is never calm.
  - After a withdraw (route only) the slot offers the discharge.
- **For an ordinary approved notice, unchanged:** the Holds panel still says it is "recalled in the case-room", which no screen offers (A6).

## BLOCKING

**None.**

## Advisory
- **A1. Make v5 self-contained before any maker starts.** Inline, verbatim from v4:
  - DL-2, DL-3 and FC (v4 §5.3);
  - the rail read's SQL and contract (v4 §1.10: `refused`'s order; `unknown` over `outcome_ambiguous` rows of `dispatching`/`notice_active` notices with `since = min(updated_at)`; `paged`; the orders);
  - `unreached`'s new definition (v4 §1.9);
  - the reason CHECK comments (v4 §1.9 and Errata E5);
  - journey 3's new message words (v4 §4.3);
  - the lexicon and register placements (v4 §1.6 items 5–6).
  - Or say in the maker's brief exactly which v4 passages stand.
- **A2. DL-5′'s sabotage "D0 and D2 also take `dead_letter` → (10)" is wrong by reading.**
  - `outbox_dead_letter_guard` (BEFORE UPDATE WHEN `OLD.state = 'dead_letter'`) refuses D2's write on the dead item. The candidate is rolled back and recorded as refused, so (10) stays green.
  - Add to (10) that b2's `errors.get("dispatch")` is None, which the sabotage then turns red; or name the trigger as what holds (10).
- **A3. Have someone other than the builder make journey 4's words-only commit** (the witness maker or the hand), so the ordinary door's witness-untouched check stays clean on a bound end-to-end file.
  - Reconcile the count too: PR-187 (1) says "five conditions" of ruling 123, v5 says six.
- **A4. The mark "DRAFT, not locked" renders twice on one screen** (the block, and each third-state slot), while the design door's charge reads "rendered once as text". Name it for the design door and for his weekly lock.
- **A5. §8 item 4 (c), now the first recommendation, should state its whole cost:**
  - a new sealed human act (likely a new literal, a route, and a screen under ruling 147);
  - `correction_holds`' rule changed;
  - canon §5.9's return row in his exact words (ruling 95).
- **A6. Docket, with a date, the two incumbent Holds sentences that are false for an ordinary approved notice** ("recalled in the case-room" at `Holds.tsx:505-509`; "end the notice below, and this row ends with it" at `:451-454`).
  - v5 Read-first 1 assigns them to U4, which cures them by adding the screen or removing the words.
  - Name `protect.py:176-184`'s API-only refusal sentence beside them.
- **A7. Qualify §4.5's surviving prose.** "An ended confession is not shown as a send still to come" should add "(except F1, his, §2)" so that the sentence is true.
- **A8. Check the provenance of v5 Basis item 5**, the re-drive that "Ran 21 tests … passed at r17".
  - A `python3 -m unittest` run puts the working directory ahead of `PYTHONPATH`. From the session tree, that imports `ac26388c7`, as mine did in round 5.
  - Confirm by printing the module's `__file__`, or rest on my r17 re-drive.
  - Put `python3 -P` (or a named `sys.path`) in every maker's and door's run lines.
- **A9. Correct the anchor.** `restore_reach.py:640-647` should be the two raises at about `:647-661`.
- **A10. Name the ceiling of the case-room flag.** It rides on `n.confession`, which exists only when `correction_event_id` is set. A confession composed without a correction tie (no production caller) would still read "signed, not yet sent" once ended. Name it beside §1.5's `null` note; the Holds split is unaffected.

## Could not verify
- Every Python witness's first red and sabotage at r17 for the new witnesses (DL-1…DL-5′, FC, the model witness). They are unwritten, and predicted by reading. The ten are measured.
- The builder's exact code. I measured my own re-derivation of v5's text, not theirs.
- The design door's questions: two marks on one screen, accessibility of the new rows, and the screenshots.
- Whether a container named `spine-intake-test-pg` belonging to another agent existed when my first census run started (see Closure). Docker's event buffer no longer covers the window.
- CI's Python 3.12.

## Closure
- **My container.** `spine-intake-test-pg-4688` ran the ten (94.7 s) and the E10 re-drive (24.6 s), and was removed with `-v` by `db_util` each time. `docker ps -a | grep -c 4688` → 0.
- **Volumes.** 9 before and 9 after. The three that differ belong to `-4755`, `-4758` and `-4759`, not mine.
- **Processes.** None of mine alive.
- **Worktree.** `S/4688/wt` is removed with `--force`, because it carried my measurement edits and `web/dist`. `git worktree list | grep -c 4688` → 0.
- **Walls.** No network, no `gh`, no walled path. The harness refused nothing.
- **Three slips, disclosed.**
  1. **My first census run** had no `SPINE_TEST_WORKER` and used `-m` from the session tree.
     - It imported `ac26388c7`'s modules, so it measured nothing of v5; I discarded it and re-ran with `-P`.
     - Its `test_reason_visible` Acts and Routes classes started and removed the legacy container `spine-intake-test-pg` (worker 0, port 5501) twice, through `db_util`'s `docker rm -f -v`.
     - I cannot say whether another agent held that name at that moment. None exists now.
  2. **My first run of the ten** also imported the session tree (6 tests, in my own container). I discarded it and re-ran with `-P`.
  3. **A failed `npm --prefix … exec -- vitest run`** with the session tree as working directory created `node_modules/.vite/vitest/<hash>/` there (one 165-byte results file, 22:45). I removed exactly that directory; `git status --porcelain` in that tree → 0 lines.
- **Written only under `S/4688/`:**
  - `apply_v5.py`, `canon_cell_v5.py`, `tsd_55a1000c.py`, `CaseRoom.v5.tsx`, `Holds.v5.tsx`;
  - logs: `tsc-*.log`, `vitest-*.log`, `web-build.log`, `census-build*.log`, `ten-r17*.log`, `drive_e10-r17.log`;
  - `volumes-before-6.txt`, `volumes-after-6.txt`.
  - The drive log carries one fictional 555-01xx number.

SAFE
