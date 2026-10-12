*Saved verbatim by the orchestrating hand from worker 4955's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 14:00 IST, 2026-10-11. Disclosure: the text below is the investigator's own; nothing added or removed.*

INVESTIGATOR 4955: distress cards held at `engaged` on main `a2eed0dfb`

I read the tree from a scratch `git archive a2eed0dfb`, with the walled paths excluded at extraction. I made one drive: TestClient, the real `worker.beat`, the seed fictional campus, an on-call row `fictional-oncall-4955`, and an SMS from +15550147. At the end, containers matching 4955 = `0`. The scratch directory is deleted. The main checkout's `git status --porcelain | wc -l` = `0`, and the worktree's status is the same as the session snapshot.

## 1. What the tree does today

**Drive output (the values are verbatim):**
- **What the member got:**
  - SMS reply: `"If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was still received. Your report was received."`
  - Web receipt: `emergency_redirect:true`.
  - Her read of her own report: `404 "Nothing to tell on this report."`
- **Before the beat:** both cards are `received / engaged / tripwire_lexicon`, with no episode.
- **Beat 1:** `discovered 1, pages.sent 1`.
  - SMS episode: `manual_required / no_compatible_predecessor / discovery_only`, `first_due_at null`, owner null, `recorded_seam`.
  - Web: `episode null`.
- **Queue read with no session:** 200; both rows show `overlay engaged`.
- **`GET /api/console/emergency-handoffs`:** lists the SMS card only.
- **`GET …/cards/{id}/emergency-handoff`:** SMS episode `manual_required`; web `episode null`; both `eligibility no_compatible_predecessor`.
- **`…/holds`:** both `engaged`.
- **Page:** SMS card only. `sent_at 08:23:03.83 → ack_deadline 08:53:03.83`, so the ack window is 30 minutes.
- **`…/handoff-confirmed`:** both answer `409 "the overlay is 'engaged', not 'contact_attempted' …"`.
- **Claim of the SMS episode:** `200`, `dean-rivera`, phase still `manual_required`.
- **Beat 2:** `discovered 0, pages.sent 0`. Nothing moves.

**What the bytes say:**
- **Pass 1** takes only cards at `contact_attempted` (`packages/spine/triage/handoff.py:841-845`). It leaves a web `engaged` card out on purpose: "its deflection may still render, and discovered before it does, it would be absorbed as `no_compatible_predecessor` for good" (:836-838).
- **Pass 1b** takes an `engaged` card only if every report on it is `member_sms` (:858-866).
- **The web page asks for the render once and never retries:** `void fetch(...deflection-rendered)` (`web/src/ReportPage.tsx:205-207`). A queued report has no id to seal (:199-203). Cards from before M5a "heal only when the surface re-confirms … no backfill" (`fix_plan.md:20885-20886`). So a closed tab, a crash, a failed fetch, a queued report or an old card all stay at `engaged`.
- **Who can claim:** any active witnessed operator, first come (`handoff.py:753-759`, :778-783). The claim is not tied to the contact who was paged.
- **Clocks:**
  - SMS: the page goes out at once and has a 30-minute ack window. If nobody acks, the page is sealed stale once, with `"cascade": "none_configured"` (:1386-1395). Once someone claims the episode, no clock runs.
  - Web: no handoff clock. The only clock is the card-waiting one (`escalation.py:114-115`; drive read `{"minutes": 240}`). It keys on the card's base state, not the overlay, and resolving it releases nothing. I did not drive it.
- **What the console shows on an `engaged` card:** "the deflection has not been rendered to the person yet … this row will offer its act once the member surface records the attempt" (`web/src/console/Holds.tsx:380-383`). That is false for both cards.

## 2. What the record rules

- **ARCHITECTURE.md §5.8 (:1384-1394):**
  - "holds open until a named human confirms the handoff landed"
  - "`engaged → contact_attempted(n)` ⟲ retry on a Registry-seeded cadence → `acknowledged` … | no-ack past the seed → the NEXT contact"
  - "the handoff wait is a named member of the W3-2 floor-4 waiting-task clock class, and `handoff_unconfirmed past seed` is on the §8.1 page list by name"
  - §8.1 says the same at :2011.
- **D-045 (`DECISIONS.md:2118-2119`):** the hold is "a visible, escalating, human-completable obligation with no true deadlock".
- **The 13th council's ruling ④ (`fix_plan.md:20582-20587`):** "`overlay_handoff_confirmed` stays a NAMED HUMAN act. The machine never asserts an emergency handoff no signal can witness."
- **The clock M5a left owed (`fix_plan.md:20876-20881`):** "NO floor-4 clock for a card parked at contact_attempted — the retry cadence and the clock member are OWED".
- **Ruling 126 (`exchange/RULINGS_2026-09-30.md:37-41`), for a texted card:**
  - He selected: "A named human records their own contact attempt … which moves the hold from engaged to contact-attempted by a human act".
  - He did not select "Human confirms directly".
  - The hand's reading: "no widened eligibility".
- **Rulings 182 (:410) and 189 (:428):** the same ladder for people who text; the cadence is "2 min per contact, 3 attempts".
- **Ruling 213 (:500), Q-13:** every console read is to be gated. It is not landed: my queue read worked with no session.
- **Ruling 100 (`exchange/RULINGS_2026-09-25.md:6`):** his are changes to "what a member, reporter or recipient is promised or refused"; the hand's is "engineering inside those promises".
- **EM-1, ruling 126's unit, is not on main.** It lives only at `df4ffa791` on `claude/em1-texted-end-build-4788` (`git merge-base --is-ancestor df4ffa79 a2eed0dfb` → exit 1). It adds `POST /api/console/cards/{card_id}/contact-attempted` and turns away web cards: "a web report's contact attempt is the member surface's rendered deflection, not a recorded one" (`df4ffa79:packages/spine/triage/release.py:158-162`).
- **The web card that never rendered has no ruling, docket entry or fork.** Contract 4650 is a maker's design ("neither amends existing law", :8) and leaves it out (:143, :185).
- **A stale test comment:** W1's docstring still says the card stays unclosable "until the founder rules (FF-8)". He answered FF-8 with ruling 126.

**Ordinary engineering:** seeing and paging a web card that never rendered once a set time has passed (canon already requires this page), putting a clock on a claimed episode, and landing EM-1. **Needs his word:** any way to release a web card that never rendered.

## Options

- **(a) A new pass "1c".** It takes `engaged` cards that have a `member_web` report and no `redirect.contact_attempted` stage, once they are older than N. N is a provisional number under ruling 72; 2 minutes would match ruling 189. It reuses `_discover`; the 0127 guard records `manual_required / no_compatible_predecessor`, pass 5 pages, and claiming works as today. No migration.
  - The member sees nothing new; the operator sees the card listed and paged.
  - Cost: if the render arrives after N, the card loses the automatic ladder. 0127:1490-1494 still closes the episode when someone confirms later; I read that and did not drive it.
  - Tests: one new end-to-end witness, written red first. W1 leg 5 and C-W3 (d) stay green, because their cards are seconds old, and they become the witnesses of the age limit (sabotage: drop the age clause → both go red).
  - Collides with no ruling. It does not release the card.
- **(b) Open the same episode with no age limit.** That takes every web card before it can render, turns W1 leg 5 and C-W3 (d) red, and gives up the ladder for every web card. If (b) instead means letting EM-1's act apply to web cards, that is (d).
- **(c) A human releases without `contact_attempted`.** He turned down exactly this for texted cards in ruling 126. It also breaks §5.8's order and the guard at `packages/spine/statespec/model.py:429-433`.
- **(d) After (a), widen ruling 126's act to a web card that is past N with no render.** This keeps §5.8's order and finishes the obligation. It goes against the hand's reading "no widened eligibility".

**First recommendation:** build (a), add a clock for the claimed owner on ruling 189's cadence, and land EM-1. Canon already requires the page and the clock. None of this changes a promise or seals anything, and it ends the case where nobody is told.

**Second recommendation:** put (d) to him. Under (a) the web card is owned but still cannot be closed, which fails D-045's "human-completable". Ruling 126's reason, that "the machine cannot lawfully claim one", fits this card just as well.

## 4. Numbers

- **Ledger rows bearing on this: 10.** Found with `grep -n -E "overlay|handoff|test_overlay_release|deflection|tripwire|emergency" exchange/CAPABILITY_LEDGER.md`, which gave 14 hits. I dropped five unrelated rows (AC-14, J-all.privacy, R-S7.emergency, G-A14-d, G-A14-e) and added J-2.unavailable, which the brief named.
  - 7 have witnesses: AC-4, J-1.distress and J-2.unavailable (AMBER); R-S1.deflection, R-S1.handoff and R-S3.overlay (GREEN); R-S1.handoff-state (AMBER).
  - 3 are RED with no witness: G-A4-a, G-A4-b, G-A4-c.
  - No row names the SMS-distress witnesses: `grep -c SmsDistressCard` → `0`.
- **Tests that pin today's behaviour: 11.**
  - `test_overlay_release.py`, class `SmsDistressCardIsSeenByTheHumanOnCall`: W1, W2, W3. That is 3; W1 also pins the web card with no episode.
  - `test_governed_handoff.py::…::test_C_W3_discovery_needs_no_adapter_window_or_configuration`, part (d).
  - `test_overlay_release.py::OverlayRelease::test_the_handoff_refuses_every_WRONG_state_with_the_state_NAMED`.
  - `test_deflection_channel.py`: `test_real_sms_report_refuses_without_changing_state`, `test_concurrent_real_sms_callbacks_refuse_without_writes`, `test_old_web_seal_engaged_refuses_sms_sibling_and_web_recovers`, `test_existing_app_role_can_refuse_sms_and_render_web_fixture`. That is 4.
  - `test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG`.
  - `web/src/console/Holds.test.tsx`: "an ENGAGED overlay says why there is no act, and offers none".
- **Places in the product code that write the overlay: 4.**
  - The card is born `engaged` or `none` at `intake.py:113,148`.
  - Two moves: `engaged→contact_attempted` at `app.py:502`, and `contact_attempted→handoff_confirmed` at `release.py:53`.
  - One writer that moves nothing today: `apply.py:398`. No product caller commits an `overlay_*` action.
  - Nothing in `db/` writes the overlay.

## What waits on the founder

- (d): whether a named human's recorded attempt may move a web card that never rendered.

## Could not establish

- A late render after a manual episode, and the 240-minute card-waiting task. Neither was driven.
- Whether a test fixture may backdate `cards.created_at`, which (a)'s witness would need.
- Real browser behaviour.
- EM-1 was read, not driven. Its door verdicts come from the settlement register and I did not re-read them.
- The case with no on-call row was not driven.

REPORT-ONLY
