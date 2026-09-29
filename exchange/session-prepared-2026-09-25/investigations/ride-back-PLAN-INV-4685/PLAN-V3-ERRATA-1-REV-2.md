*Saved by the orchestrator from investigator 4685's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 5 of 5 in that transcript.*

# PLAN v3 — ERRATA 1, REVISION 2 (investigator 4685)

**What this is.** This replaces Errata 1 whole. It changes v3 only where decisions A1–A13 require, and it adds one further decision: **an ask, once SENT, stays answerable for its whole window while `receivable` holds.** Everything in v3 that is not named below stands. Briefs cite "v3 as corrected by Errata 1, Revision 2".

**What moved from Errata 1, and nothing else did:**
- §1.4 (the `askable` phase used by WITHDRAW);
- §1.5b (the housekeeping, re-derived);
- §1.5d (the window sentence);
- §1.5e (confirmed, unchanged);
- §1.8 (`closable` and lapse, re-derived);
- §3 (what a lapsed card shows);
- part 3 (one digest item added);
- part 4 (N5 restated; W-WITHDRAW changes again; C4 added);
- part 5 (the interface).

**Basis**
- **Product tip:** `8e9a12daa1a1e827421a13e04ec698b807828b31` (re-read now), with the SMS unit integrated. The product and canon lines cited are unchanged from Errata 1. The one new anchor is `console_api.py:1424`, `@router.post("/cards/{card_id}/audiences/{audience_idx}/discharge")`.
- **Nothing run from W2.** I only re-hashed my three founder texts under `S/4685/a3/`: `938582d2…181c` (522 bytes), `d55cece1…6fe0` (222), `4d08a920…d6c7` (89). They are identical to Errata 1's.
- **No harness refusal occurred.**

---

## 1. Replacement text, section by section

### §1.4: add after v3's item 11

**The second predicate: `receivable(cur, tenant_id, ask)`**, home `packages/spine/ride_back.py`, beside `askable` (A1).
- **True only when all four hold:**
  - the tenant is `synthetic`;
  - the ask is live (`sent` or `outcome_ambiguous`, `window_ends_at > now()`);
  - the card is `('active','work_done')`;
  - every report of the card is `shield_level = 'default'`.
- **No other term of `askable()` is asked of it.** The shield term stays for one reason: a shielded card's record gains no reporter-linked fact outside the shield's own process.
- **Who asks which predicate:**

| act | predicate |
|---|---|
| a NO | `receivable` |
| "I can't tell from here" | `receivable` |
| the page's GET | `receivable` |
| a YES | `receivable` **and** `askable(at="answer")`, the full predicate |

- **Why a YES needs the full predicate.** A card is never sealed verified while:
  - its protect track is reopened (`audience_added`, `statespec/model.py:536–550`, effect at `:548–549`);
  - an emergency overlay is engaged;
  - its audience has changed.

**A third phase of `askable`, for the WITHDRAW pass.**
- `askable(at="withdraw")` is `askable(at="send")` without its consent term (v3 §1.4 item 11).
- **Why this phase exists, and where the decision could not be carried literally.** The decision reads "WITHDRAW asks `askable(at="send")` of an ask that is still approved". Carried literally, that brings back the consent term. The `lifecycle` organ runs before `dispatch` in every beat (`worker.py:1725`, `:1730`). So a STOPped reporter's approved ask would be withdrawn by WITHDRAW as `not_askable:opted_out` before T1 could record it `suppressed('opted_out')`. That would make PR-135 A2's reachable `suppressed('opted_out')` unreachable, and break W-STOP's pinned why (`:2668`).
- **The smallest lawful form is this third phase:** WITHDRAW never asks consent, exactly as PR-135 A2 ruled.

**One "newest ask" helper (A9).**
- The ordering is written once, as `ORDER BY created_at DESC, ask_id DESC`.
- It is used through `ride_back.newest_ask(cur, tenant_id, card_id)`, and through one SQL fragment `_NEWEST_ASK` (a `LATERAL` subquery) that `newest_ask` is built on.
- Users: the attestation gate, `approve`, `closable`, the holds read, and the `answered_no` count. No other place orders asks.

### §1.5a: step 4 now reads (A3)

4. Refuse when the newest ask is `lapsed`, or when an escalation of kind `ride_back_negatives` is open on the card.

**The open-ask refusal is gone from this step.** The partial unique index `UNIQUE (tenant_id, card_id) WHERE state IN ('approved','sending','sent','outcome_ambiguous')` is the ONE fence against two open asks. The route maps its violation to 409 with the store's sentence, as in v2.

**Re-checked, where v3 relied on the removed clause:**
- *W-RACE:* its σ (drop the index) now bites as written.
- *N2's second approval* comes after a NO, when no ask is open. Unaffected.
- *N3's refusal while the escalation is open* is step 4's other clause, and it stays.
- *The attestation gate* refuses on an open ask in its own right (§1.5e).
- **No other place relied on it.**

### §1.5b: the housekeeping, re-derived

It runs first in `_expire` (the ungated `lifecycle` organ), in its own catch, before the notices' expiry (PR-135 A1). Each ask is isolated, and each move is its own transaction under the card and ask locks. Its report rides out under `lifecycle["ride_back"]` only when non-zero. Failures are recorded as the exception's type name plus a fixed code.

**The passes, in this order:**

| pass | which asks | the predicate or clock it asks | what it writes |
|---|---|---|---|
| 1. NOT_SENT | `approved` | age: older than PROVISIONAL `UNSENT_ASK_SECONDS = 900`, counted from the later of `created_at` and the end of the ratified quiet window | `withdrawn('not_sent')` |
| 2. RECOVER | `sending` | age: older than PROVISIONAL `STALE_SENDING_SECONDS = 300` | → `outcome_ambiguous`, with the window set; seals `verification.ride_back_sent{…, outcome: "outcome_ambiguous", recovered: true}`; never re-sends |
| 3. LAPSE | `sent`, `outcome_ambiguous` | the clock: `window_ends_at <= now()` | `lapsed`, on the row |
| 4a. WITHDRAW, not yet sent | `approved` | `askable(at="withdraw")`, i.e. no consent term | on failure, `withdrawn(<why>)` |
| 4b. WITHDRAW, sent | `sent`, `outcome_ambiguous` that survived LAPSE | `receivable` | on failure, `withdrawn(<why>)` |
| COUNT | active cards | whose newest ask is `answered/no`, of any `resolve` | `answered_no` |

**The why-codes of WITHDRAW (A2):**
- `not_fictional`: the enclosure (the tenant is not synthetic).
- `card_moved`: the card left `('active','work_done')`.
- For 4a only, `not_askable:<term>` for any other failing term of `askable(at="withdraw")`. Examples: `not_askable:elevated`, `not_askable:overlay`, `not_askable:protect_incomplete`, `not_askable:people_beyond_the_reporter`.
- For 4b only, `not_askable:elevated`, the shield: the one remaining term of `receivable` besides the window, which LAPSE already handled.

**Consequence of 4b.** A sent ask is **never** withdrawn because the card's protect track reopened, an overlay engaged, or its audience changed. It stays answerable, for a NO and "I can't tell from here", until its window ends.

### §1.5d: replaces v3's GET and POST paragraphs

**The GET** (`notice_page`'s miss branch): the page renders when `receivable` holds, read without locks. Otherwise it returns the unknown token's bytes (`404 {"detail":"no such notice page"}`, `api/app.py:1075`).

**The POST** takes the card lock, then the ask lock, then re-checks:
- `receivable` for every word;
- for `yes` only, also `askable(at="answer")`.

**A YES that fails the full predicate** is refused with the unknown token's bytes, and the ask is left as it is. It stays `sent` (§1.5b, pass 4b).

**Said where a reader of the route will look.** This goes in the POST handler's docstring and in `notice_page`'s miss-branch comment, replacing Errata 1's "one beat" sentence, in these words:
> While the card's protect track is reopened, an emergency overlay is engaged or its audience has changed, this page offers three answers and its POST refuses one of them. A No and "I can't tell from here" are taken; a Yes is refused with the unknown token's bytes and the ask is left as it is. That state lasts as long as the card stays in it, and never past the ask's ratified window (72 hours from the send), after which the ask lapses and the page refuses every answer. It is left so because the alternative is a page whose buttons differ by state: a surface for the founder's member design round (ruling 147), not this unit.

**Everything else in v3 §1.5d stands:**
- the word is validated and the token is UUID-shaped before any read;
- the first read is an unlocked, filtered SELECT, so a dead token takes no lock;
- `unsure` records `unsure_at` once;
- `yes` goes through `resolve_verified`;
- `no` counts, may escalate, and goes through `resolve_reopen`;
- the actor is `reporter-of:<report_id>`.

### §1.5e: the attestation gate, confirmed unchanged, case by case

- **An escalation open:** refuse. Unchanged.
- **The newest ask open** (`approved`, `sending`, `sent`, `outcome_ambiguous`): refuse. Unchanged. A sent ask on a card whose protect track reopened now stays open for up to its whole window, and the gate refuses attestation throughout, by this same clause.
- **The newest ask `lapsed`:** refuse. Unchanged. Its exit is U-CU (§1.8).
- **No current ask, and `askable(at="approve")` true:** refuse "ask the reporter first". Unchanged. "No current ask" means no ask, the newest `answered/no`, or the newest `withdrawn` for a why other than `not_sent`.
  - A sent ask can now be withdrawn only as `card_moved`, `not_fictional` or `not_askable:elevated`.
  - For the last two, `askable` is false and the gate falls through. For `card_moved`, the card is off `work_done` and the store's tuple refusal (`verification.py:231`) answers first.
- **Falls through** (`withdrawn('not_sent')`, `suppressed`, `failed`, or `askable` false): unchanged.
- **Nothing else in the gate changes.**

### §1.8: U-CU and the window's end, re-derived

**The rule.** `closable` names cards `('active','work_done')` with `protect_complete` whose newest ask is `lapsed`. That is unchanged. **What is new:** a sent ask on a card whose protect track reopened now runs to its window's end and lapses on such a card.

**Until protect completes, the card and the ask show:**
- the card stays `('active','work_done','guiding')`, and the ask `lapsed`;
- the holds read carries the `ride_back` row `{state: "lapsed", …}`, and the protect clause that holds it (`unserved`, and `in_flight` while the confession notice flies);
- attestation is refused (the newest ask is `lapsed`), and a new approval is refused (step 4);
- the terminal organ does not select the card, so there is no `held` entry, because `closable` filters on `protect_complete`.

**Each hold has a bounded end or a named human's lever** (v3 §2's promise):
- the confession notice ends at its own §5.6 expiry, which the confession's authorization seats and `expire_due_notices` enforces in the `lifecycle` organ. Its audience is then served, and `complete_protect` completes the track. **Or** a named human discharges the owed audience (`POST /api/console/cards/{card_id}/audiences/{audience_idx}/discharge`, `console_api.py:1424`);
- then `closable` names the card, and the next configured terminal beat closes it `closed_unverified`;
- **an emergency overlay:** if one is engaged instead, `close_unverified`'s guard (`terminals_unblocked`) holds the card at `guard` in `terminal.held`. The lever is the named human's handoff confirmation.
- **No hold in this unit is left without either.**

### §3: three additions (A11 and this decision)

- **The queue row.** For a second No, the operator's queue row shows " · stale escalation open". `web/src/console/Storm.tsx:141` renders it whenever `r.stale_pending` is true. The escalation-axis move **seals no escalation word**: its record is the task row, plus the task id inside the second No's `verification.negative` payload.
- **A residual, not this unit's.** A kind-aware label on the queue row is recorded for the operator-screens work under ruling 147.
- **A lapsed ask on a card whose protect track is reopened** shows as §1.8 says: the `lapsed` row and the protect clause on the holds read, until the protect track completes or a named human discharges it.

### §6 D-5 now reads (A12)

"The register moved where the guard forces it": PR-118's in-place move of A35's list and A20's derived counts in `design/console/DESIGN.md` §11. It is not an appended entry.

### §7: replaced whole by parts 2 and 3 below

### §8: two additions (unchanged from Errata 1)

**A6: the witness branch.**
- `claude/gh-ride-back-witness-4696` is not rewritten and not merged into. It stays as the record.
- A NEW branch, named by the orchestrator, is cut from the product tip the build will start from (`8e9a12da`, or its successor if the tip moves before dispatch).
- `f7b82e81` is cherry-picked onto it, getting a new sha.
- The changes of part 4 are new commits on top.
- **The red re-run is made on that new branch's tip.** The done condition: every witness red at its named first assertion, 0 ERROR, and `Holds.test.tsx` red as before.

**A4: the register entry for the REPLACE of W-NO.** It is a checker change. The hand writes the entry into `exchange/CHECKER_CHANGES.md`; I draft its words:

> **Withdrawn:** `packages.spine.tests.test_verification.RideBack.test_W_NO_a_reporters_NO_is_RECORDED_HELD_and_NEVER_closed` (committed at `f7b82e81`, `test_verification.py:2201–2268`).
>
> **Its assertions, verbatim:**
> 1. `self.assertEqual(r.status_code, 200, r.text)` (approve)
> 2. `self.assertEqual(ask["state"], "sent")`
> 3. `self.assertEqual(r.status_code, 200, r.text)` (POST `no`)
> 4. `self.assertIn(self._flat(self._seated()["thanks"]), self._page(r.text).flat)`
> 5. `self.assertEqual((ask["state"], ask["answer"]), ("answered", "no"))`
> 6. `self.assertIsNotNone(ask["answered_at"])`
> 7. `self.assertEqual(self._staged(card), staged, "a reporter's NO staged or sealed something")`
> 8. `self.assertEqual(self._tuple(card), ("active", "work_done", "protect_complete"))`
> 9. `self.assertEqual([(h["ask_id"], h["state"], h["answer"]) for h in self._holds(card)["ride_back"]], [(ask["ask_id"], "answered", "no")])`
> 10. `self._refused(card, "'answered'", "'no'")`
> 11. `self._dead(ask["page_token"], word, ref, get=False)` for `yes`/`no`/`unsure`
> 12. `self.assertEqual(self._asks(card), [ask], "a spent link moved the ask")`
> 13. `self.assertEqual(out["lifecycle"].get("ride_back", {}).get("held_by_no"), self._held_by_no())`
> 14. `self.assertEqual(out["errors"], {}, out)`
> 15. `self.assertNotIn("unconfigured", out["terminal"])`
> 16. the tuple still `("active", "work_done", "protect_complete")`, "the machine closed a card over a person's NO"
> 17. no `verification.unobtainable` staged
>
> **Retired by the founder's rulings 134 and 135:** 7, 8, 10, 13 and 16.
>
> **Surviving into the replacement:** 1–6, 9, 11, 12, 14, 15 and 17.
>
> **Replacement:** N1, `test_W_NO_a_reporters_NO_is_SEALED_and_REOPENS_the_work`.
> - *Failure mode:* a person's "not fixed" is not sealed, not visible, or does not reopen the work.
> - *First red:* the approval, "not 200" (predicted, not run).
> - *Sabotage:* the NO seals but omits the edge; the card stays `work_done`.
>
> **Bypass door's answer:** [the bypass door's written answer, filled in by the hand].
>
> **Revert path:** the PAIR (U-RP with U-CU), never this commit alone.
>
> **Digest line:** "A reporter's No, once held by the machine, now reopens the work (rulings 134, 135): the witness that asserted the hold is replaced by one that asserts the seal and the reopening."
>
> **The same commit's other expectation changes, disclosed:**
> - W-AT's `answered/no` row;
> - W-WITHDRAW's cause, and its sent-ask leg;
> - E1's key;
> - W-TOK's two legs.

---

## 2. The three founder texts (A7): UNCHANGED by this revision

The decision moved nothing in any of them. Bytes and digests are re-hashed and identical. Each is its own file under `S/4685/a3/`, and each replaces the named line of `ARCHITECTURE.md` at `8e9a12da`.

**(i) The cell** (`a3/cell.txt`, 522 bytes, sha256 `938582d2d8d96051af4eea76f8f1bc4c84a90945133e587574e998318171181c`).
- Replaces line **1045** (80 bytes).
- **Re-checked earlier.** I re-implemented `test_assignment_words.py:87–114`'s parse in `a3/texts.py`; I did not run the test. It adds exactly `verification.negative`, and canon afterwards equals `CLOSED_LITERALS ∪ {verification.negative}`.
- It names migration 0128. If SR-3 allocates another number, the bytes and digest change and the hand re-brings them.

```
class_selected · ride_back_sent · sample_sent · confirmed · negative
*(founder-ruled 2026-09-30 — his ruling 135, the spelling of his fork
ruling F-009's option A and of the ride-back sentence he seated on
2026-09-24, minted in 0128: a reporter's No to the ride-back ask, sealed
against the card the ask's token names, which moves the resolve track
from work_done back to in_progress by his ruling 134. Card-scoped; the
reporter's answer by the ask's link, seated in the fold's human-act
census)* ·
unobtainable ·
```

**(ii) §5.9** (`a3/s59.txt`, 222 bytes, sha256 `d55cece161d6810e6cf8331e0a2ca3d6e433eb5a9a8db42f2d6b89f52e446fe0`).
- Replaces line **1516** (21 bytes).
- It is brought as NOT optional.

```
`closed_unverified`. A reporter's No to the ride-back ask moves the track
`work_done → in_progress`, sealed `verification.negative` (his ruling
134): the work reopens, and after the next fix the reporter is asked again.
```

**(iii) §5.7's prose shorthand** (`a3/s57.txt`, 89 bytes, sha256 `4d08a920f33091e3ab10098a4f798888e4a13f303d3aed652f4c95086bf3d6c7`).
- Replaces line **964** (77 bytes). The bytes place it at `:963–964`, not near `:1503` as the door wrote.
- No instrument parses it.

```
confirmed · negative · unobtainable — cures BP-6) · **retention.\*** (`shredded` ·
```

---

## 3. Words drafted for seating (UNCHANGED), each **DRAFT — not seated**, and the digest items

**The drafted words** (none is wired; `lexicon.ts` keeps `null`):
- `event:verification.negative`, the console headline: DRAFT — not seated: "Not fixed: the reporter answered No, and the work reopened."
- The escalation kind `ride_back_negatives`: DRAFT — not seated: "The reporter has said twice that the fix did not hold."
- The holds `ride_back` row for an answered No: DRAFT — not seated: "The reporter answered No; the work is reopened until the next fix."

**For the founder's digest, the hand's readings for him to strike:**
- **A10.** While a second-No escalation is open, a new ask is refused, so ruling 134's re-ask waits on a named human's answer.
- **A13.** The reporter's page is server-rendered and uses none of `web/src/tokens.css`. The member design round covers it.
- **New: a disclosed ceiling, with a question.** While a card's protect track is reopened, an overlay is engaged or its audience has changed, the reporter's page offers a Yes its POST refuses, for up to the ask's 72-hour window. The question for his member design round (ruling 147): what should the page say when a Yes cannot be taken?

---

## 4. The witness table, whole

All tests are in `packages/spine/tests/test_verification.py`, class `RideBack`, unless named otherwise. Line numbers are at `f7b82e81`. "Before the build" means on the new branch's tip. "(this revision)" marks what moved since Errata 1.

| # | test id (short) | verdict | the change, the first red, the sabotage |
|---|---|---|---|
| 1 | `test_E1_the_REPORTER_is_ASKED_and_a_YES_ends_the_card_through_the_VERIFIER` | CHANGE | `:1845` reads `"answered_no"`. First red `:1811`: 200 ≠ 409. |
| 2 | `test_W_AT_…FALLS_THROUGH_otherwise` | CHANGE | The `answered/no` row expects `ask the reporter first`. New row: an open `ride_back_negatives` task refuses with the escalation sentence. First red `:1966`. |
| 3 | `test_W_ENCL_…` | KEEP | A2: `not_fictional`. |
| 4 | `test_W_FREEZE_…` | KEEP | — |
| 5 | `test_W_HOLDS_…` | KEEP | — |
| 6 | `test_W_LAPSE_…` | KEEP | Unmoved: LAPSE still takes a sent ask past its window. |
| 7 | `test_W_NO_a_reporters_NO_is_RECORDED_HELD_and_NEVER_closed` | REPLACE, by N1 | A checker change (§8's entry). |
| 8 | `test_W_NW_…` | KEEP | Unmoved: NOT_SENT is unchanged. |
| 9 | `test_W_PRIV_…` | CHANGE | Adds a NO leg on its own card; the scan covers the `verification.negative` payload and actor, and the escalation row. First red `:2370`. New σ leg: `endpoint` added to the NO's payload. |
| 10 | `test_W_QUIET_…` | KEEP | — |
| 11 | `test_W_RACE_…` | KEEP | A3: the index is the one fence, so its σ bites. |
| 12 | `test_W_RECOVER_…` | KEEP | — |
| 13 | `test_W_STOP_…` | KEEP | Unmoved *because* WITHDRAW asks `askable(at="withdraw")`, with no consent term (§1.4), so T1 still writes `suppressed('opted_out')` (`:2668`), and a STOP after the send still leaves the link answerable (`receivable` has no consent term). |
| 14 | `test_W_TOK_…BYTE_for_BYTE` | CHANGE (as Errata 1; **does not change again**) | See the W-TOK rows below. First red `:2738`. |
| 15 | `test_W_UNSURE_…` | KEEP | — |
| 16 | `test_W_WHO_…` | CHANGE | The ruling-137 row. First red `:2856`. |
| 17 | `test_W_WITHDRAW_…VISIBLY` | CHANGE (**changes again**, this revision) | See the W-WITHDRAW rows below. First red `:2903`. |
| 18 | `test_W_WORDS_…a_person_can_use` | CHANGE | The page carries `DRAFT, not locked`. First red `:2941`. |
| 19 | `test_W_WORDS_CHANGED_…` | KEEP | — |
| N1 | `test_W_NO_a_reporters_NO_is_SEALED_and_REOPENS_the_work` | NEW | v3 §5 N1, with A5 and A8 (below). |
| N2 | `test_W_REASK_after_a_NO_the_NEXT_FIX_asks_the_reporter_AGAIN` | NEW | As v3 §5. |
| N3 | `test_W_ESCALATE_the_SECOND_NO_opens_a_clock_a_NAMED_HUMAN_answers` | NEW | v3 §5 N3, with A8 (below). |
| N4 | `test_statespec.py::TestReopenEdge.test_the_NO_edge_fires_only_from_WORK_DONE_and_moves_only_RESOLVE` | NEW | As v3 §5. |
| N5 | `test_W_REOPENED_a_sent_ask_stays_ANSWERABLE_a_NO_is_TAKEN_and_a_YES_is_NOT` | NEW (restated, this revision) | Below. |
| — | `web/src/console/Holds.test.tsx` (the never-calm case) | KEEP | — |
| C1 | `RideBackWindowsEnd.test_C1_…` | NEW (U-CU) | As v3 §5. |
| C2 | `RideBackWindowsEnd.test_C2_…` | NEW, green at birth | As v3 §5. |
| C3 | `RideBackWindowsEnd.test_C3_…` | NEW, green at birth | Its σ is restated (below). |
| C4 | `RideBackWindowsEnd.test_C4_a_LAPSED_ask_on_a_REOPENED_protect_track_waits_and_then_CLOSES` | NEW (U-CU, this revision) | Below. |

**#14, W-TOK: the two legs.**
- **(a) The moved-card leg.** After the overlay is engaged (`:2766`), the GET renders (200), and a POST `yes` returns the unknown token's bytes with nothing written. Then `overlay = 'none'` is restored in a `finally`.
- **(b) An added leg.** The card's `resolve` is moved to `in_progress` by the smallest fixture write, said so in the docstring. The GET and every POST word then return the unknown token's bytes.
- **Sabotage:** the GET asks the full `askable` → red at leg (a).
- W-TOK runs no beat between its legs, so pass 4b cannot reach it: **it does not change again.**

**#17, W-WITHDRAW: its two legs.**
- **Leg 1, an approved ask** (as Errata 1). The shield is elevated by the fixture idiom W-AT uses at `:1996–1997`. One beat with no adapter → the ask is `withdrawn('not_askable:elevated')` (pass 4a), and the holds row carries the why.
  - *σ:* WITHDRAW skipped.
- **Leg 2, NEW in this revision: a sent ask.** A second card's ask is sent; its shield is then elevated the same way. One beat → `withdrawn('not_askable:elevated')` (pass 4b), and a POST `no` then returns the unknown token's bytes.
  - *σ:* `receivable` drops its shield term → the ask stays `sent`, and the test is red where the ask is expected withdrawn.

**N1: what A5 and A8 add** (unchanged from Errata 1).
- After the No, approve returns 409 naming `not_work_done`, and nothing is written.
- It does not use `_refused` for the tuple sentence (`_refused` asserts `reporter_ride_back`, `:1591`), and asserts the store's own "an attestation expected the card in ('active', 'work_done')" directly.
- It redefines the class helper `_held_by_no` (`:1661`) as `_answered_no`: active cards whose newest ask is `answered/no`, of any `resolve`.

**N3: what A8 adds** (unchanged from Errata 1).
- The next fix comes *before* the task is resolved.
- It does not call `_answer_clocks` on its own card before asserting.
- It filters the `spine.pages` row by its own `task_id`.

**N5, restated whole.** Errata 1's card 1 is folded into this one card's later leg.
- *Failure mode:* a person's "not fixed" is dropped because the card's protect track reopened after the send. Or a YES is sealed as verified on such a card. Or the housekeeping withdraws a sent ask that is still answerable.
- *Construction:* one askable card; its ask approved and sent. Then protect is reopened:
  - **first choice:** by the product's own act, the correction route then the confession route (`console_api.py:2549`, `:2656`), reaching `audience_added` through `notify/confession.py:492`;
  - **otherwise:** the smallest fixture write, in one transaction: INSERT an owed `spine.audiences` slot at the next `audience_idx`, and UPDATE `protect = 'guiding'`, the state `audience_added` writes (`model.py:548–549`). The docstring says which was used.
- *Assertions, in order:*
  1. The GET renders.
  2. POST `yes` returns the unknown token's bytes; nothing is staged; the ask is `sent`.
  3. One beat with no adapter → the ask is **still `sent`**.
  4. POST `no` → 200 with the seated thank-you; exactly one staged `verification.negative`; the ask is `answered/no`; the card is `('active','in_progress','guiding')`.
- *First red:* the approval, "not 200" (predicted, not run).
- *Sabotages, each one hunk:*
  - σ1: the NO asks the full `askable` → red at step 4's 200;
  - σ2: a YES asks only `receivable` → red at step 2's refusal;
  - σ3: WITHDRAW asks the full predicate of a sent ask → red at step 3, where the ask is found `withdrawn`.

**C3, as A8 restates it.**
- Green at birth, declared in its docstring.
- σ: `closable`'s state set names `sent` as well as `lapsed` → red at its tuple.

**C4, NEW in this revision (U-CU).**
- *Failure mode:* a card whose reporter was asked and did not answer, and whose protect track still owes people, is either closed before its protect track completes, or never closed after it does.
- *Construction:*
  - N5's reopened-protect state on a card whose ask lapsed;
  - a beat with `sign` and the CA;
  - then a named human discharges the owed audience (`POST /api/console/cards/{card_id}/audiences/{audience_idx}/discharge`, `console_api.py:1424`);
  - a second beat with `sign` and the CA.
- *Assertions:*
  - after the first beat, the tuple is unchanged; `terminal.held` names nothing for this card; the holds read shows `lapsed` and the owed audience; attestation is refused;
  - after the second beat, the tuple is `closed_unverified`, with `verification.unobtainable` sealed.
- *First red, before U-CU:* the second tuple assertion. Nothing closes the card. Predicted, not run.
- *σ:* `closable` drops its `protect_complete` clause → the card enters `terminal.held` at `guard` after the first beat → red at "`held` names nothing".

---

## 5. What this revision changes in "THE INTERFACE AS WITNESSED"

- **Predicates.**
  - `receivable(cur, tenant_id, ask)`, as Errata 1.
  - `askable(cur, tenant_id, card_id, *, at)` gains `at="withdraw"`, which is `"send"` without the consent term.
  - `newest_ask` and `_NEWEST_ASK`, as Errata 1.
- **The housekeeping** (§1.5b).
  - WITHDRAW asks `askable(at="withdraw")` of `approved` asks, and `receivable` of `sent` and `outcome_ambiguous` asks.
  - A sent ask's why is `card_moved`, `not_fictional` or `not_askable:elevated`, and never another `not_askable:<term>`.
- **The page and the YES refusal (item 13).** The page renders when `receivable` holds. Where a YES fails the full predicate, it is refused with the unknown token's bytes. That state lasts while the card stays in it, bounded by the ask's window. It is not "one beat".
- **Why codes (item 10).** `not_fictional`; `card_moved` only when the card left `('active','work_done')`; `not_askable:<term>` otherwise, restricted as above for sent asks.
- **Approve (item 5).** The index is the one fence; after a NO, 409 naming `not_work_done`. As Errata 1.
- **Report key (item 2).** `lifecycle.ride_back.answered_no`, and the helper `_answered_no`. As Errata 1.
- **Holds rows (item 3).** Keys are unchanged. A `lapsed` row now also stands beside an owed protect clause until that clause ends (§1.8).
- **Constants, seals, attestation sentences:** unchanged.

---

## Could not verify

- **Whether the correction-then-confession path reaches `audience_added` cheaply** on the RideBack campus (N5's and C4's first choice). Not run.
- **Whether N5's and C4's fixture write, W-TOK's resolve fixture, and C4's discharge of a fixture-seated slot pass** `0126`'s deferred hold-consistency trigger and `discharge_audience`'s own guards. Not run.
- **Every first red and sabotage above.** Predicted, not run; the witness maker's re-run on the new branch is the measurement.

## Closure

- **Written:** nothing new in this revision. My three founder texts under `S/4685/a3/` were only re-hashed (unchanged). The `a2` files are unmodified.
- **No tree edited**, no container, no network, no `gh`, no walled path opened. No harness refusal occurred.
