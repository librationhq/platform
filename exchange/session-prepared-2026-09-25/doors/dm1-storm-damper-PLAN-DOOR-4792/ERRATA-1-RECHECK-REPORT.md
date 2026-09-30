*Saved by the orchestrator from door 4792's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4792 — RE-CHECK of DM-1's PLAN-ERRATA-1 (after my refusal: B1, A1–A16)

**Verdict: SAFE.** B1 is cured. The errata's bounded predicate releases a held person at the bound, and after the settle, even if the detector never runs again; I measured this. Fifteen of the sixteen first-report advisories are cured. A13 is cured by the alternative the investigator rightly argued for, because my own first cure does not exist in the bytes. DM-1a can be built without asking. Batch C needs re-shaping before it is asked (A5 below).

## Basis
- **Who I am.** Door 4792, a re-check of my own refusal. I made none of the plan, the errata, the witnesses or the build. I ran as Claude Opus 5.5 at the extra-high effort my definition pins; the founder asked for high.
- **Clock** (from `date`): start `Thu Oct 1 03:45:42 IST 2026`, closure `Thu Oct 1 03:53:11 IST 2026`.
- **Tips.**
  - r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`, in a fresh detached worktree `<S>/4792/wt` made from W2 and since removed.
  - main `85434a0e` (the product files I cite are unchanged between main and r17).
  - C read at `7f34d82b0`, then `6cf040282` (records only).
- **Judged.**
  - `PLAN-ERRATA-1.md`: sha256 `ee7482817c05111ae16ab9008d6b0043c85cb1b8603fd039a6f2271c30bb55c0`, the same at start and at closure. `wc -l` gives 620; the charge says 618 with the header.
  - `PLAN.md` is unchanged (`fde0ebcb…d07c`).
- **Decisions taken as settled** (the coordinator's addendum): Disagreement 2 is taken; Disagreement 3 is taken against the errata's text, so there is no `hold_expired` and no W-5.
- **Read whole.** The errata; my first report; `QUESTIONS-RESERVED-2026-10-01.md` (68 lines, Batch C as entered).
- **Re-read at r17 against the errata's citations.** Migrations 0002:110-123, 0067:22-29, 0068:33-46, 0070/0071 triggers, 0083:359-512, 0089:81-89 and 0127:1428-1466/1668-1676; `test_walked_reach.py:60-116`; `window.py:85-93`; `Escalations.tsx:445-452`; `test_human_act_actor.py:237`; `exchange/CAPABILITY_LEDGER.md:78-118`; ruling 157; `AUDIT-OF-FORKS:144`.
- **What I ran.** Two scratch measurements (`<S>/4792/errata_probe.py`, `errata_probe2.py`; never committed). Each used prototype tables in a scratch schema of my own container `spine-intake-test-pg-4792`, over the r17 schema. No product byte, no network, no `gh`, no `cd`, no stash, no `acceptance_` method.

## Findings

**(1) B1 is cured.**
- **The bound and the settle are now inside HELD.** HELD (E-5, :217-233) carries `i.opened_at + make_interval(mins => max_hold) > now()` and a NOT EXISTS settle term over the receipt rows themselves. Both are read in `derive_unreached`'s own damper read (:210-213). A missing damper row means nobody is held (Disagreement 2, taken).
- **Measured**, on identical rows under the plan's HELD (:230) and the errata's:

  | case | plan HELD | errata HELD |
  |---|---|---|
  | open 10 min, bound 30 | True | True |
  | open 31 min, bound 30, detector never ran | True | **False** |
  | a return receipt 16 min old, settle 15 | True | **False** |
  | the same, settle 20 | True | True |
  | damper row missing (NULL max_hold and settle) | True | **False** |
  | `max_hold` 0 | True | **False** |
  | kind `receipts_never_seen` | True | **False** |

  So `make_interval(mins => NULL)` yields NULL, and HELD is false for everyone.
- **Per-channel isolation** is stated as transactions: one READ COMMITTED transaction per channel, each inside its own `try`; a failure is recorded as `refused[channel]` and a closed connection re-raised (E-4 :181-184). W-12 witnesses it.
- **The three false lines are corrected to what is true.** :221 by E-4 :201-204; :266 by E-8 :272-277; :288 by E-10 :292-293.
- **The σ is red first by construction.** My measurement shows the plan's predicate keeps both W-13 cases held. W-13's σs (delete the bound term, or delete the settle term) turn it red.
  - Caveats on the patch target and on naming the true first red are in A4.

**(2) The first report's advisories.**
- **Old A1 — cured.**
  - The DM-1a arm is spelled at :151-162.
  - The close words at :120 are `receipts_returned` and `first_receipt_heard`.
  - The link is built in DM-1a (:240-247, :282-288).
  - E-1's DM-1a assertions are at :395-409.
  - The placement is at :308-310.
  - With `hold_expired` dropped, lines must be struck (A1 below).
- **Old A2 — cured.** The cohort is SMS-only (:380). The calm moves to W-10 (:400).
- **Old A3 — cured.**
  - N counts people. My measurement agrees: 9 people over 12 rows gives `dark_people=9`; a 10th person gives 10.
  - The drafts are rewritten (:318-337). One precision remains (A6).
- **Old A4 — cured.** The §2 line is added verbatim (:296). F-5 carries the question, and there is a note for the ladder's planner (:573-576). The reserved file renames the texter ladder "TL-1", which clears my EM-4 collision.
- **Old A5 — cured.** :56-57, :552-554, :579.
- **Old A6 — cured.**
  - Two trips (:90-93). Measured: no receipt ever, 9 people gives `t_last None, dark_people=9`; the SQL also runs on the real `spine.delivery_projections` (`(None, 0)`).
  - The activation line is at :580.
- **Old A7 — cured** (the ponytail comment, :104).
- **Old A8 — cured** (harmed people get their own line at :518-522, and the HELD clause at :235).
- **Old A9 — cured in substance.** :301-305 correct the storm's size and the after-hours pages. D-6 and D-11 become forks. The canon departure is named (:566). The questions' shape needs work (A5).
- **Old A10 — cured** (:556-562). The rows fit the register's eight columns, and none replaces a ratified value.
- **Old A11 — cured** (:584).
- **Old A12 — cured** (:354, :359-362, :570).
- **Old A13 — cured by the pin**, W-11 (:452-457). My "sealed receipt moment" alternative does not exist (Disagreement 4).
- **Old A14 — cured.** INSERT pins `opened_at` to `transaction_timestamp()` (:135-145, on the 0127:1453 precedent). The witnesses age receipt rows and move the damper row instead of aging incidents (:419-423).
- **Old A15 — cured** (:315-316).
- **Old A16 — cured.** Rows are seated, no ratified window is lowered and nothing waits in real time (:376, :479).

**The investigator's "Disagreements with the door", weighed.**
1. **No dispute on the facts.** I agree.
2. **The damper read must not refuse when the row is missing.** The investigator is right: 0083's delete guard names only the kill switch (:498-503), so reusing `_policy`'s refuse-if-missing law would let one deleted row stop every task on the campus.
3. **`hold_expired` is unnecessary.** The investigator is right, and the bytes add a reason. The decided close conflicts with E-3's own `receipt_incident_returned_before_close` CHECK (:126). A `hold_expired` close in a long outage, with no receipt returned, would be refused, and the incident would then error every beat. The hand's decision removes it.
4. **The sealed receipt moment my A13 offered does not exist.** The investigator is right: `spine.events` carries only `recorded_at DEFAULT now()`, the fold's moment (0002:122), and no migration adds a staged moment.
5. **Incidents cannot be aged by seating.** The investigator is right: under E-3's INSERT pin that is impossible. Aging receipt rows and setting `max_hold = 0` (D-14) is the lawful route.
6. **My "the brownout stalls every texter's ladder".** It followed from ruling 182's words ("on the carrier's receipt"), not from a design. The investigator is right not to assert it of an unplanned unit, and F-5 carries it.

**(3) DM-1a can be built without asking.** The arm, the close words, the link, E-1's DM-1a assertions and the block's placement when `.esccard` does not render are all spelled, and the bytes support them:
- `WalkedReach._approved` (`test_walked_reach.py:107-116`) exists as cited.
- Delivery-row INSERT is not gated by any trigger (0070:78/91/97; 0071:57).
- `window.py` returns `"after_hours"`.
- `section.escalations` is at `Escalations.tsx:450`.

The remaining items are precisions a maker can apply without asking (A6).

**(4) SR-13.** F-3 through F-7 each carry every option, the ambitious road named, each option's cost in person terms, and a first and a second recommendation. Their shape for the question tool fails the reserved file's own rule in two places and allows one dangerous combination of answers (A5).

## What a person sees
- **The on-call under DM-1a (the default).**
  - Pages exactly as ruling 4 has them, one per high-need person.
  - Plus one outage page, after hours only by the inherited rule (E-6).
- **The operator.** An incident block marked "DRAFT, not locked", whose words are now true under R5; tasks open as today, each linked to its silence.
- **Held people (DM-1b).** They get a human at the bound or after the settle, even if the detector breaks.
- **A texter in danger.** Untouched by DM-1. F-5 goes to the founder.
- **The verifier.** Unchanged from my first report. Before TH-1, one card-free seal turns a card's export RED [coverage]; I drove that in my first run.

## BLOCKING
**None.**

## Advisory
- **A1. Strike the errata lines the hand's `hold_expired` decision removes, and record that decision beside the errata**, so a DM-1b maker does not build it.
  - Lines: 173-175 (step 4, and "three with step 4", which becomes one `DROP CONSTRAINT`); 197; 265's second sentence; 355; 433-436 (W-5); the W-5 mention in 472; the W-5 mention in 487.
- **A2. Bound the typed arm's numbers before DM-1b.**
  - Measured: the arm ADMITS `{"min_cohort": 10, "settle_minutes": 99999999999}`.
  - HELD then raises `NumericValueOutOfRange integer out of range`, so `derive_unreached`, and with it every task on the campus, would refuse. `max_hold` has the same shape.
  - An out-of-range `min_cohort` is refused by `NumericValueOutOfRange`, not by the constraint's name, so the apply harness's named probe must not use one.
  - Cure: cap the digits (for example `^[0-9]{1,4}$`) so the CHECK refuses by name. Also name that the incumbent `channel_timeout_*` rows (CHECK `> 0`; `int()` at `restore_reach.py:354`) share this class.
- **A3. E-3's "future" refusal races READ COMMITTED.**
  - Measured: a receipt committed by a transaction that began later reads as `> transaction_timestamp()` in an earlier transaction → `True`.
  - So the detector's stamp can be refused for one beat, and the likeliest moment is when receipts return in bulk.
  - Cure: compare against `clock_timestamp()`, or name the transient refusal in §1.7.
- **A4. Aim W-13's patch where the worker actually calls the detector, and name its true first red.**
  - The worker imports by name (`worker.py:273`), and the living loop patches `worker.open_restore_reach_tasks` (`test_living_loop.py:1259-1265`). Patching `receipts_dark.sweep_incidents` (:464) misses a by-name import. The unpatched detector then closes the incident at the settle, so W-13(b)'s σ ("delete HELD's settle term") stays green.
  - W-13(b)'s "fresh silence" needs its own campus or channel, because (a)'s incident stays open and only one may be open per channel.
  - Name the actual first red at the witness commit on DM-1a's base: the precondition ("ten held after a beat") fails, because they are tasked.
- **A5. Re-shape Batch C before it is asked.**
  - The reserved file's rule is "the first option the hand's first recommendation". F-3 offers A first but recommends B; F-7 offers (1) but recommends (2). Reorder both.
  - F-3 bundles two decisions (the hold, and harmed people) and five options. Split it.
  - **The dangerous combination.** Under B, arm 3's `AND r.incident_id IS NULL` drops the linked high-need pages. If F-6 is then answered (2), the outage page is after hours only. The result: during business hours no page goes out for any high-need person unreached in an outage, against his any-hour lift for the gravest class (`restore_reach.py:159-160`, `paging.py:175-186`). B and B+ must carry the any-hour outage page in their own option text, and F-6 is asked only if C or D is chosen.
  - The page counts in the costs ("H + 1" under D, "1 + H" under C) hold only after hours under the default. In business hours it is H.
  - For F-7 (2), name the row's id and kind: `exchange/CAPABILITY_LEDGER.md:83` refuses SCOPE-PHASE-n on `ac`, `loop`, `journey`, `refusal` and `G-` rows. The errata's path lacks the `exchange/` prefix.
- **A6. Precisions a DM-1a maker can apply without asking.**
  - The DM-1a "why" sentence should say a person with a live second channel is tasked "if that window also runs out unanswered": someone reached by email is never tasked.
  - E-1 assertion 2: `spine.pages` has no payload; the member_ref check belongs on the `page.sent` seal's payload.
  - E-12: state that the read returns open incidents only (E-1's assertion 9 implies it).
  - E-1 needs its own beat call, because `WalkedReach._beat` hard-codes `"business_hours"` (`test_walked_reach.py:60-65`).
  - Arm 4's `extra` `"held": n` is always 0 in DM-1a. Carry people instead, or say so.

## Could not verify
- **Unlanded bytes.** SMS-1's (`record_dlr(channel=, wire=)`), U5's and TH-1's head checkpoint. E-1's final GREEN rests on these.
- **Whether a SCOPE-PHASE-2 row for B-13 is admissible.** The founder decides whether real SMS belongs to Phase 2.
- **Numbers and incumbents.** The errata's seconds (estimates), the shard walls, whether incumbents trip either trip, and `test_console_escalations` and `test_console_design` against the new DOM.
- **The design door's verdict** (ruling 147) on a second `.card.esccard` and on reusing `.exportnote`.
- **The question tool's per-question option ceiling.** Not verifiable from the bytes; A5 rests on the reserved file's own shape rule.

## Closure
- **Container.** `spine-intake-test-pg-4792` removed with its volume (`docker rm -f -v`, rc 0). `docker ps -a --filter name=spine-intake-test-pg-4792` counts 0.
- **Worktree.** `<S>/4792/wt` was clean and has been removed (rc 0); `worktree list | grep -c scratchpad/4792` gives 0.
- **Scratch.** `<S>/4792/` holds four measurement scripts, two from each run. None is committed.
- **Nothing else.** Nothing was written in W2, C, any maker's tree or canon. No walled path was opened; the data is fictional. The harness refused nothing. No process of mine is running.

SAFE
