*Saved by the orchestrator from investigator 4685's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 4 of 4 in that transcript.*

# PLAN v3 — ERRATA 1 (investigator 4685), under the orchestrator's decisions on door 4689's thirteen advisories

**What this is.** Errata 1 changes v3 only where decisions A1–A13 require. Everything v3 says that is not named below stands. Briefs cite "v3 as corrected by Errata 1".

**Basis**
- **Product tip:** `8e9a12daa1a1e827421a13e04ec698b807828b31`. The SMS unit is integrated: `git diff --stat 99b3b45b 8e9a12da` names only `triage/handoff.py`, `test_governed_handoff.py` and `test_overlay_release.py`. Every other product and canon line cited in v3 is unchanged, and each new line cited below was re-grepped at this tip.
- **Nothing run from W2.** One Python script (`S/4685/a3/texts.py`) read `ARCHITECTURE.md` and `model.py`, the latter by AST without executing it.
- **No harness refusal occurred.**
- **v3's first-draft files are untouched:** `S/4685/a2/cell.txt`, `s59.txt` and `cell.py` still carry their earlier timestamps.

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
  - its protect track is reopened (`audience_added`, `statespec/model.py:536–550`, whose effect `protect=GUIDING, audiences + (UNSERVED,)` is at `:548–549`);
  - an emergency overlay is engaged;
  - its audience has changed.

**One "newest ask" helper (A9).**
- The ordering is written once, as `ORDER BY created_at DESC, ask_id DESC`.
- It is used through `ride_back.newest_ask(cur, tenant_id, card_id)`, and through one SQL fragment `_NEWEST_ASK` (a `LATERAL` subquery) that `newest_ask` is built on.
- Users: the attestation gate, `approve`, `closable`, the holds read, and the `answered_no` count. No other place orders asks.

### §1.5a: step 4 now reads (A3)

4. Refuse when the newest ask is `lapsed`, or when an escalation of kind `ride_back_negatives` is open on the card.

**The open-ask refusal is gone from this step.** The partial unique index `UNIQUE (tenant_id, card_id) WHERE state IN ('approved','sending','sent','outcome_ambiguous')` is the ONE fence against two open asks. The route maps its violation to 409 with the store's sentence, as in v2.

**Re-checked, where v3 relied on step 4's open-ask refusal:**
- *W-RACE:* its σ ("drop the partial unique index") now bites as written, because nothing else stops a second open ask.
- *N2's second approval* comes after a NO, when no ask is open. Unaffected.
- *N3's refusal while the escalation is open* is step 4's other clause, and it stays.
- *The attestation gate* refuses on an open ask in its own right (§1.5e). Untouched.
- **No other place relied on it.**

### §1.5b: the why rule now reads (A2)

A withdrawn ask's why is:
- `not_fictional` for the enclosure;
- `card_moved` when the card left `('active','work_done')`;
- `not_askable:<term>` for every other term of `askable`.

W-ENCL stays KEEP: its pinned `not_fictional` at `test_verification.py:2054` holds.

### §1.5d: replaces v3's GET and POST paragraphs

**The GET** (`notice_page`'s miss branch): the page renders when `receivable` holds, read without locks. Otherwise it returns the unknown token's bytes (`404 {"detail":"no such notice page"}`, `api/app.py:1075`).

**The POST** takes the card lock, then the ask lock, then re-checks:
- `receivable` for every word;
- for `yes` only, also `askable(at="answer")`.

**A YES that fails the full predicate** is refused with the unknown token's bytes, and the ask is left as it is. The housekeeping's WITHDRAW pass withdraws it on its next run, because `askable(at="send")` is false.

**Said where a reader of the route will look.** This goes in the POST handler's docstring and in `notice_page`'s miss-branch comment, in these words:
> In that window the page offers three answers while its POST will refuse one of them. The window lasts one beat while the worker runs (`BEAT_SECONDS = 30`, `worker.py:343`) and is unbounded while it does not run. It is left so because the alternative is a page whose buttons differ by state: a new surface for the founder's design round (ruling 147), not this unit.

**A consequence of A1 as decided, disclosed rather than changed.** The same WITHDRAW that closes the page's window also ends the ask. So a NO that arrives after that beat is refused like any other. A1 keeps a NO receivable only until the next housekeeping pass. If the orchestrator wants a NO kept for the whole window, the smallest change is one hunk: WITHDRAW asks `receivable`, instead of `askable(at="send")`, of an ask already `sent` or `outcome_ambiguous`. That is not built here; it is the orchestrator's to decide.

**Everything else in v3 §1.5d stands:**
- the word is validated and the token is UUID-shaped before any read;
- the first read is an unlocked, filtered SELECT, so a dead token takes no lock;
- `unsure` records `unsure_at` once;
- `yes` goes through `resolve_verified`;
- `no` counts, may escalate, and goes through `resolve_reopen`;
- the actor is `reporter-of:<report_id>`.

### §3: two additions (A11)

- **The queue row.** For a second No, the operator's queue row shows " · stale escalation open". `web/src/console/Storm.tsx:141` renders it whenever `r.stale_pending` is true, and the escalation sets `stale_pending`. The escalation-axis move **seals no escalation word**: its record is the task row, plus the task id inside the second No's `verification.negative` payload.
- **A residual, not this unit's.** A kind-aware label on the queue row (saying *why* the clock is open) is recorded for the operator-screens work under ruling 147.

### §6 D-5 now reads (A12)

"The register moved where the guard forces it": PR-118's in-place move of A35's list and A20's derived counts in `design/console/DESIGN.md` §11. It is not an appended entry.

### §5: see part 4 (the whole table) and part 5 (the interface)

### §7: replaced whole by part 2 and part 3 below

### §8: two additions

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
> **Retired by the founder's rulings 134 ("The No is sealed, the card returns from work-done to in-progress") and 135 (the word):** 7, 8, 10, 13 and 16.
>
> **Surviving into the replacement:** 1–6, 9, 11, 12, 14, 15 and 17.
>
> **Replacement:** `test_W_NO_a_reporters_NO_is_SEALED_and_REOPENS_the_work` (N1).
> - *Failure mode:* a person's "not fixed" is not sealed, not visible, or does not reopen the work.
> - *First red:* the approval, "not 200" (predicted, not run).
> - *Sabotage:* the NO seals but omits the edge; the card stays `work_done`.
>
> **Bypass door's answer:** [the bypass door's written answer, filled in by the hand].
>
> **Revert path:** the PAIR (U-RP with U-CU), never this commit alone. A lone revert restores a witness that asserts the interim against a product that reopens, and is red.
>
> **Digest line:** "A reporter's No, once held by the machine, now reopens the work (rulings 134, 135): the witness that asserted the hold is replaced by one that asserts the seal and the reopening."
>
> **The same commit's other expectation changes, disclosed:**
> - W-AT's `answered/no` row now expects "ask the reporter first";
> - W-WITHDRAW's cause is the elevated shield, with why `not_askable:elevated`;
> - E1's key is `answered_no`;
> - W-TOK's moved-card leg (part 4).

---

## 2. The three founder texts (A7): drafted by the hand, his to ratify by digest

Each is saved as its own file under `S/4685/a3/`. They replace the named lines of `ARCHITECTURE.md` at `8e9a12da`.

**(i) The cell** (`a3/cell.txt`, 522 bytes, sha256 `938582d2d8d96051af4eea76f8f1bc4c84a90945133e587574e998318171181c`).
- Replaces line **1045** (80 bytes, "class_selected · ride_back_sent · sample_sent · confirmed · unobtainable ·").
- Changed from v3: "the reporter's own act" becomes **"the reporter's answer by the ask's link"**.
- **Re-checked.** I re-implemented `test_assignment_words.py:87–114`'s parse in `a3/texts.py`; I did not run the test. Canon before the change equals `model.CLOSED_LITERALS`. After the change, canon equals `CLOSED_LITERALS ∪ {verification.negative}`, and the only addition is `verification.negative`.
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

**(ii) §5.9, no longer optional** (`a3/s59.txt`, 222 bytes, sha256 `d55cece161d6810e6cf8331e0a2ca3d6e433eb5a9a8db42f2d6b89f52e446fe0`).
- Replaces line **1516**, "`closed_unverified`." (21 bytes).
- It keeps that line's text and appends the sentence, wrapped in the paragraph's own shape.

```
`closed_unverified`. A reporter's No to the ride-back ask moves the track
`work_done → in_progress`, sealed `verification.negative` (his ruling
134): the work reopens, and after the next fix the reporter is asked again.
```

**(iii) §5.7's prose shorthand** (`a3/s57.txt`, 89 bytes, sha256 `4d08a920f33091e3ab10098a4f798888e4a13f303d3aed652f4c95086bf3d6c7`).
- Replaces line **964**, 77 bytes.
- The door placed this shorthand near `:1503`; the bytes place it at `:963–964`, the "Event taxonomy" paragraph under "#### The closed taxonomy (one table)".
- `git grep` for "Event taxonomy" and "cures BP-6" over `packages/spine/tests/`, `evals/` and `tools/` found no instrument that parses it.

```
confirmed · negative · unobtainable — cures BP-6) · **retention.\*** (`shredded` ·
```

---

## 3. Every word drafted for seating (unchanged by these errata), each **DRAFT — not seated**

- `event:verification.negative`, the console headline: DRAFT — not seated: "Not fixed: the reporter answered No, and the work reopened."
- The escalation kind `ride_back_negatives`, on the stale lane and the holds read: DRAFT — not seated: "The reporter has said twice that the fix did not hold."
- The holds `ride_back` row for an answered No: DRAFT — not seated: "The reporter answered No; the work is reopened until the next fix."

None is wired: `web/src/console/lexicon.ts` keeps `null` and the code renders raw codes.

**Also for the founder's digest, as the hand's readings for him to strike:**
- **A10.** While a second-No escalation is open, a new ask is refused. So ruling 134's re-ask waits on a named human's answer.
- **A13.** The reporter's page is server-rendered and uses none of `web/src/tokens.css`. The member design round of ruling 147 covers it.

---

## 4. The witness table, whole

All tests are in `packages/spine/tests/test_verification.py`, class `RideBack`, unless named otherwise. Line numbers are at `f7b82e81`. "Before the build" means on the new branch's tip.

| # | test id (short) | verdict | the change, the first red, the sabotage |
|---|---|---|---|
| 1 | `test_E1_the_REPORTER_is_ASKED_and_a_YES_ends_the_card_through_the_VERIFIER` | CHANGE | `:1845` reads `"answered_no"`. First red `:1811`: 200 ≠ 409. |
| 2 | `test_W_AT_…FALLS_THROUGH_otherwise` | CHANGE | The `answered/no` row expects `ask the reporter first`. New row: an open `ride_back_negatives` task refuses with the escalation sentence. First red `:1966`. |
| 3 | `test_W_ENCL_…` | KEEP | A2: `not_fictional` holds. |
| 4 | `test_W_FREEZE_…` | KEEP | — |
| 5 | `test_W_HOLDS_…` | KEEP | — |
| 6 | `test_W_LAPSE_…` | KEEP | — |
| 7 | `test_W_NO_a_reporters_NO_is_RECORDED_HELD_and_NEVER_closed` | REPLACE, by N1 | A checker change (§8's entry). |
| 8 | `test_W_NW_…` | KEEP | — |
| 9 | `test_W_PRIV_…` | CHANGE | Adds a NO leg on its own card; the scan covers the staged `verification.negative` payload and actor, and the escalation row. First red `:2370`. New σ leg: `endpoint` added to the NO's payload. |
| 10 | `test_W_QUIET_…` | KEEP | — |
| 11 | `test_W_RACE_…` | KEEP | A3: the index is the one fence, so its σ bites. |
| 12 | `test_W_RECOVER_…` | KEEP | — |
| 13 | `test_W_STOP_…` | KEEP | — |
| 14 | `test_W_TOK_…BYTE_for_BYTE` | CHANGE | See the W-TOK rows below. First red `:2738`. |
| 15 | `test_W_UNSURE_…` | KEEP | `unsure` follows `receivable`, and its card is askable anyway. |
| 16 | `test_W_WHO_…` | CHANGE | The ruling-137 row (v3 §5). First red `:2856`. |
| 17 | `test_W_WITHDRAW_…VISIBLY` | CHANGE | The cause is the elevated shield (the fixture idiom W-AT uses at `:1996–1997`); the why is `not_askable:elevated`. First red `:2903`. |
| 18 | `test_W_WORDS_…a_person_can_use` | CHANGE | The page carries `DRAFT, not locked`. First red `:2941`. |
| 19 | `test_W_WORDS_CHANGED_…` | KEEP | — |
| N1 | `test_W_NO_a_reporters_NO_is_SEALED_and_REOPENS_the_work` | NEW | v3 §5 N1, with A5 and A8 (below). |
| N2 | `test_W_REASK_after_a_NO_the_NEXT_FIX_asks_the_reporter_AGAIN` | NEW | As v3 §5. |
| N3 | `test_W_ESCALATE_the_SECOND_NO_opens_a_clock_a_NAMED_HUMAN_answers` | NEW | v3 §5 N3, with A8 (below). |
| N4 | `test_statespec.py::TestReopenEdge.test_the_NO_edge_fires_only_from_WORK_DONE_and_moves_only_RESOLVE` | NEW | As v3 §5. |
| N5 | `test_W_REOPENED_a_NO_is_TAKEN_while_protect_is_reopened_and_a_YES_is_NOT` | NEW (A1) | Below. |
| — | `web/src/console/Holds.test.tsx` (the never-calm case) | KEEP | — |
| C1 | `RideBackWindowsEnd.test_C1_…` | NEW (U-CU) | As v3 §5. |
| C2 | `RideBackWindowsEnd.test_C2_…` | NEW, green at birth | As v3 §5. |
| C3 | `RideBackWindowsEnd.test_C3_…` | NEW, green at birth | Its σ is restated (below). |

**#14, W-TOK: the two legs that change.**
- **(a) The moved-card leg.** After the overlay is engaged (`:2766`), `receivable` still holds, so the GET renders (200), and a POST `yes` returns the unknown token's bytes with nothing written. Then `overlay = 'none'` is restored in a `finally`.
- **(b) An added leg.** Move the card's `resolve` to `in_progress` by the smallest fixture write, said so in the docstring. The GET and every POST word then return the unknown token's bytes.
- **Sabotage:** the GET asks the full `askable` → red at leg (a).

**N1: what A5 and A8 add.**
- After the No, approve returns 409 naming `not_work_done`, and nothing is written.
- It does not use `_refused` for the tuple sentence. `_refused` asserts `reporter_ride_back` (`:1591`), which the tuple sentence does not carry, so N1 asserts the 409 and the store's own words "an attestation expected the card in ('active', 'work_done')" directly.
- It redefines the class helper `_held_by_no` (`:1661`) as `_answered_no`: active cards whose newest ask is `answered/no`, of any `resolve`.

**N3: what A8 adds.**
- The next fix (the new work order's console close) comes *before* the task is resolved.
- It does not call `_answer_clocks` on its own card before asserting, because that would answer the escalation.
- It filters the `spine.pages` row by its own `task_id`.

**N5 (A1).**
- *Failure mode:* a person's "not fixed" is dropped because the card's protect track was reopened after the send, or a YES is sealed as verified on such a card.
- *Construction:* two askable cards, each with its ask approved and sent. Protect is then reopened on both:
  - **first choice:** by the product's own act, the correction route then the confession route (`console_api.py:2549`, `:2656`), which reaches `audience_added` through `notify/confession.py:492`;
  - **otherwise:** if the witness maker finds that path not cheap on this campus, by the smallest fixture write, one transaction per card: INSERT an owed `spine.audiences` slot at the next `audience_idx`, and UPDATE `protect = 'guiding'`. That is the state `audience_added` writes (`model.py:548–549`). The docstring says which was used.
- *Assertions, card 1, POST `no`:* 200 with the seated thank-you; exactly one staged `verification.negative`; the card is `('active','in_progress','guiding')`.
- *Assertions, card 2:*
  - the GET renders;
  - POST `yes` returns the unknown token's bytes, nothing is staged, and the ask stays `sent`;
  - one beat then withdraws it as `not_askable:protect_incomplete`.
- *First red:* the approval, "not 200" (predicted, not run).
- *Sabotages:*
  - σ1: the NO asks the full `askable` → red at card 1's 200;
  - σ2: a YES asks only `receivable` → red at card 2's refusal.

**C3, as A8 restates it.**
- Green at birth, declared in its docstring.
- σ: `closable`'s state set names `sent` as well as `lapsed`. The open-window card then closes, and the witness goes red at its tuple.

---

## 5. What Errata 1 changes in "THE INTERFACE AS WITNESSED"

- **Predicates.** `receivable(cur, tenant_id, ask)` is new, beside `askable(cur, tenant_id, card_id, *, at)` in `ride_back.py`. So is `newest_ask(cur, tenant_id, card_id)`, with its SQL fragment `_NEWEST_ASK`.
- **The page (item 13).** The GET renders when `receivable` holds. It refuses a card that left `('active','work_done')`, a closed or spent ask, a non-synthetic tenant, or an elevated shield. An overlay-engaged or protect-reopened card's page renders, and there only a YES is refused.
- **Why codes (item 10).** `not_fictional` for the enclosure; `card_moved` only when the card left `('active','work_done')`; `not_askable:<term>` otherwise. W-WITHDRAW pins `not_askable:elevated`.
- **Approve (item 5).** A second approval while an ask is open is refused by the partial unique index alone, with the route's 409 for it. After a NO, approve returns 409 naming `not_work_done`.
- **Report key (item 2).** `lifecycle.ride_back.answered_no` counts active cards whose newest ask is `answered/no`, of any `resolve`, present only when non-zero. The class helper is `_answered_no`.
- **Holds rows (item 3).** Unchanged keys. After a withdrawal the row shows the why as above.
- **Constants, seals and the attestation sentences.** As v3 §5 already set them; unchanged here.

---

## Could not verify

- **Whether the correction-then-confession path reaches `audience_added` cheaply** on the RideBack campus (N5's first choice). Not run.
- **Whether N5's fixture write and W-TOK's resolve fixture pass** `0126`'s deferred hold-consistency trigger. Not run.
- **Every first red and sabotage above.** Predicted, not run; the witness maker's re-run on the new branch is the measurement.
- **Whether A1's one-beat NO window meets the orchestrator's intent.** The one-hunk alternative is disclosed in §1.5d and not decided here.

## Closure

- **What I wrote:** `S/4685/a3/texts.py`, `cell.txt`, `s59.txt` and `s57.txt`. The `a2` files are unmodified.
- **No tree edited**, no container, no network, no `gh`, no walled path opened. No harness refusal occurred.
