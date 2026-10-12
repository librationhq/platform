*Saved verbatim by the orchestrating hand from door 5042's round-5 SubagentHandback message (DOOR-J6-c round 5: the ruling-147 design door re-reading the cure of its round-4 refusal over `7cd8223d3..a07e56a0b` on `claude/j6-recut-4956`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:33 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5042, round 5: the ruling-147 design door re-reads the cure of its refusal (`claude/j6-recut-4956`, round 5 `7cd8223d3..a07e56a0b`)

Worker 5042. Report-only. I built none of this. I wrote nothing in W or H, made no commit, push or git fetch, ran no `gh`, and started no container.

**Verdict: REFUSED, on one sentence, and a different one from round 4.**
- **My round-4 B1 is cured.** The kicker now reads "escalation · the handoff went unconfirmed past its clock". That is true in every state in which the row can appear.
- **The new refusal is the fifth sentence of the split 409:** "When a page showed a better door, that showing is the contact attempt, and no other is recorded."
  - It is false on a web card where a named human recorded an attempt first and the page showed a better door afterwards.
  - The unit's own witness, W-J6-5, drives exactly that card and pins the sentence there.
- **I missed this earlier.** The clause it replaces carried the same false claim in rounds 2, 3 and 4 ("…the member surface's rendered deflection, not a recorded one"), and I did not catch it in any of them.
- Every other round-4 advisory is cured.

## Opening, measured

- **Clock** (`date`): started Tue Oct 13 02:27:53 IST 2026, closed 02:31:56 IST.
- **W at the start:**
  - HEAD `a07e56a0b4592b645a649045a499b2dd9d1fa9a6`.
  - `GIT_OPTIONAL_LOCKS=0 git status --porcelain --ignored` printed only `!! web/node_modules/`.
  - 0 containers named 5042.
- **W at the close:** the same HEAD, the same single line, and 0 containers (`grep -c 5042` → `0`, pipestatus `0 1`).
- **The delta:**
  - `git log 7cd8223d3..a07e56a0b` lists 8 commits.
  - The numstat equals the brief's five rows: CHECKER_CHANGES 63/0, `test_overlay_release.py` 90/2, `release.py` 14/8, `Holds.test.tsx` 69/2, `Holds.tsx` 24/5.
- **The export:**
  - `git archive a07e56a0b -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, extracted under `<scratch>/5042/r5/export`. A count of walled names in the tar gave `0`.
  - `npm ci`: `added 167 packages, and audited 168 packages in 2s`, exit 0 (a registry read the brief named).
  - The export (with its `node_modules`) and the tar are deleted, `rm` exit 0 each. Left in `<scratch>/5042/r5/`: `scripts/measure.py` and two logs.
- **What I read:**
  - The maker's round-5 report.
  - `RULINGS_2026-10-13.md` whole: 259 class 3, 265 and 267 apply here.
  - The round-5 diffs of `release.py` and `Holds.tsx`.
  - `TaskRow` whole; J6-H8 to J6-H11; W-J6-5 and W-J6-6.
  - Every row's kicker and machine word in `Holds.tsx`.
  - The lines J6 removes from EM-1's `Holds.tsx`.
- **Walls:** no walled path was opened. I read no PNG this round.

## 1. Round-4 B1: cured

**The new kicker.** For `handoff_unconfirmed` tasks only, the kicker is "escalation · the handoff went unconfirmed past its clock" (`Holds.tsx:713-716`). It is past tense and says only what opened the task.

**Checked against the row and the sequence I traced in round 4.** `TaskRow` receives only `{task_id, kind, opened_at}`. The holds read serves only unresolved tasks (`holds.py:330-337`). So the row can appear in two states:
- **The hold is live and the task is open.** The task opened because the cadence ran out with the overlay still live. The kicker is true.
- **The hold has been confirmed and the task is still open.** `confirm_handoff` closes no task. 0115's named-resolution rule leaves only a named human's answer to close one. The kicker states history, so it stays true. J6-H9 renders exactly this state (`overlay: 'handoff_confirmed'`, one open task) and asserts that no overlay row appears and that the kicker does not contain "is unconfirmed".
- **The task has been answered.** It is never served, so the row is never shown.

**The words, judged as the design door.** "Went unconfirmed past its clock" is the right description of what opened the task. The arm opens one when `now() − cadence_from` exceeds the per-contact minutes while the overlay is `engaged` or `contact_attempted`: the cadence ran out with no confirmation. "Its clock" is right to stay unspecific, because any named human's attempt resets the clock (the hand's reading of ruling 189). "The owner's clock" would be false. The kicker is DRAFT, marked in code (`:696-705`), and the row shows the visible mark.

## 2. Round-4 A1: the five sentences

| # | Sentence | Words | True alone? |
|---|---|---|---|
| 1 | "A contact attempt is recorded here for two kinds of card." | 11 | yes |
| 2 | "One is a card whose every report arrived by text." | 10 | yes |
| 3 | "The other is a web report whose page never confirmed it showed a better door." | 15 | yes. The young-card case gets its own refusal. |
| 4 | "This card is neither: it holds no report, holds one from another channel, or its page showed a better door." | 20 | yes, in every branch that raises it |
| 5 | "When a page showed a better door, that showing is the contact attempt, and no other is recorded." | 18 | **no** (B1) |

- Every clause of the round-4 text survives.
- Round 4's false "only for…" is gone.
- Every sentence uses the panel's words: "a better door" replaces "rendered deflection".
- **The two registers** (these capitalised 409s against the act's lowercase refusal fragments) are left for the lock, as the maker records. Noted only (A2).

## 3. Round-4 A2: the reason box, and `.escwho`

**Accepted, both.**
- For `handoff_unconfirmed` the box asks "What you did after the handoff went unconfirmed, in your words" (`:736-738`). That is true of every task the row can show. Other kinds keep "…about the silence…".
- The maker's reason for keeping `.escwho` holds on the bytes. Every row on the panel puts its machine word under its kicker: the overlay row its overlay (`:426-427`), the audience row `audience ‹n›` (`:594-599`), the notice row its state (`:647-648`), and the task row its kind (`:707-712`). That word is the one the Ledger and the sealed record carry. The kicker restating it in plain words is the panel's pattern, not a duplication.

## 4. Round-4 A3: the mark's placement

**One placement across the panel now.** In the task row the mark follows `.escmeta` and comes before the act (`:723-727`). That is the overlay row's order: kicker, machine word, `.escmeta`, mark, act. J6-H8 asserts the mark's previous sibling is `escmeta`. TERM-1 is not on this branch; its frame from round 4 shows its mark after its lines as well.

## 5. The composed face (J6-H10, from 5040's round-4 A3)

**The order** for a texted card at `engaged` with an open handoff task:
1. The overlay card: "emergency hold · blocks every terminal".
2. `OverlayRow`: "emergency overlay · the hold is live", `engaged`, W-1, **mark**, then the attempt act (W-3 to W-7) or W-8.
3. "1 escalation unanswered".
4. `TaskRow`: "escalation · the handoff went unconfirmed past its clock", `handoff_unconfirmed`, the id · open ‹age›, **mark**, then the answer act.

J6-H10 asserts two marks in total, one in each `.esc` row (`[1, 1]`), and both kickers in that order. The order is right, and the two rows follow one rhythm.

**After this round:**
- **Nothing reads twice** beyond the panel's own kicker-plus-machine-word pattern (§3).
- **Nothing contradicts while the hold is live:** W-1's "Then the handoff can be confirmed." sits with "went unconfirmed".
- **After a confirmation** the overlay row leaves and the kicker is history.
- **One contradiction remains, and it is not on this composed face.** On a web card with a late render, the row's S3 ("The page showed a better door after the attempt was recorded.") and refusal sentence 5 ("that showing is the contact attempt, and no other is recorded") describe the same record in opposite orders (B1).

## 6. The DRAFT register for item 48

All three items are operator-facing. Counts use the scanner's own `_sentences`; words are whitespace tokens.

| Id | Text, verbatim | Words | Note |
|---|---|---|---|
| R5-1 | "escalation · the handoff went unconfirmed past its clock" | 9 tokens, 8 letter-words | The maker's note says 9 words; it counts the "·" as one. Both are true. |
| R5-2 | "What you did after the handoff went unconfirmed, in your words" | 11 | |
| R5-3 | the five sentences in §2 | 11 / 10 / 15 / 20 / 18 | **Sentence 5 should not go to the lock as it stands (B1).** |

- The note misses no sentence. Round 5 adds no other words a person reads. The round-4 sentences R4-1 to R4-4 and R4-7 are unchanged and stay on next week's list.
- R5-1 replaces R4-5, and R5-3 replaces R4-6.
- For the round's words, FK is 6.72 over 7 sentences, with no sentence over 20 words.
- Under ruling 267, EM-1's W-1 to W-8 are now locked. J6 changes none of their words. The only lines J6 removes from EM-1's `Holds.tsx` are:
  - W-2 written inline, hoisted byte-identical into `ATTEMPT_RECORDED`;
  - the `smsOnly &&` gates, widened to J6's conditions;
  - the incumbent sentences J6 replaced earlier.

## 7. Runs

- **`npm --prefix <export>/web test`** (exit 0): `Test Files  11 passed (11)` / `Tests  384 passed (384)` / `Duration  33.51s`. This equals the 384 expected. J6-H8, H9, H10 and H11 each passed.
- `node_modules` was removed with the export.
- **Not run:** the round-5 Python witnesses. They are the ordinary and bypass doors' to run, and B1 rests on reading W-J6-5's assertions together with the product code.

## BLOCKING

**B1. Refusal sentence 5 is false on the late-render card, and the unit's own witness pins it there.**

**The sentence.** "When a page showed a better door, that showing is the contact attempt, and no other is recorded." (`release.py:238-246`)

**When it is raised.** It comes with every refusal on the "neither" branch, including a web card where:
1. a named human recorded an attempt, which moved the card to `contact_attempted` and staged `redirect.contact_attempted{variant: human_recorded}`;
2. the page then confirmed it showed the guidance.

After step 2, `web_unrendered` returns `None` because the seal is staged, so the next attempt takes this branch.

**What the record holds on that card.** The render route's compare-and-set fires only from `engaged` (`app.py:501-506`). On this card it therefore staged only `redirect.deflection_sealed`, with no contact attempt. So:
- the card's one contact attempt is the human's recorded one;
- the showing is not a contact attempt on the record;
- another attempt *is* recorded.

**The witness pins the false sentence.** W-J6-5 drives this order, from R1 (the attempt) through R4 (the refusal):
- at `test_overlay_release.py:1639` it pins the substring "that showing is the contact attempt" in the refusal;
- one line later (`:1640`) it asserts exactly one `redirect.contact_attempted` staged, which is the human's.

**Who reads it.**
- Anyone calling the console's attempt route for such a card.
- In the panel, the operator who opened the attempt act while the page confirmed in between (the row's refusal note). That operator recorded the earlier attempt minutes ago, and is now told "no other is recorded".
- The row's own S3 says the reverse order.

That misleads a person about what was done.

**The cure is one sentence.** It should be true on all three rendered shapes (a normal render, a render after a recorded attempt, the pre-M5a seal). For example: "Once a page has shown a better door, no further attempt is recorded here." That is 14 words, measured. W-J6-5 and W-J6-6 would re-pin to it, and a case should hold the late-render order.

## Advisory

- **A1. Ruling 267's lock and J6's mark condition will meet at EM-1's landing.**
  - The lock takes the DRAFT mark off EM-1's texted sentences "at their landings". J6's condition `attemptable || renderedLate || !releasable` still marks every texted row through `attemptable` (`smsOnly`). It would therefore print "DRAFT, not locked" over W-1 to W-8 once they are locked, a false claim about their lock.
  - When J6 re-cuts onto the landed EM-1, mark only J6's own states: `attemptOpen || renderedLate || (!releasable && !smsOnly)`, plus the task row.
  - J6-H10's `[1, 1]` and EM-1's H-1 and H-2 counts move with it.
  - The web row at `contact_attempted` with an attempt open shows only locked words (W-2, W-3 to W-7) in a context he has not seen. Keeping the mark there until his next lock is the safe direction.
- **A2. Two registers among the act's refusals**: these capitalised 409s and the lowercase fragments (`ATTEMPT_WITHOUT_REASON`; "the overlay is 'none'; …"). This is the maker's own note, left for the lock. It is not a truth issue.
- **A3. J6-H9 pins only an absence.** `not.toContain('is unconfirmed')` would stay green if the kicker drifted to, say, "remains unconfirmed". Pinning the whole kicker in H9, as H8 does, holds the confirmed state to the past tense.

## Could not verify

- **Nothing was driven.** B1 rests on reading `release.py`'s branch, `app.py`'s compare-and-set and W-J6-5's own assertions. I made no product run. The maker's reds, and W-J6-5's pass on the real code, are the maker's runs.
- **No frame of J6's states exists.** I read no PNG this round. Under ruling 147, J6's words (R4-1 to R4-4, R4-7, R5-1 to R5-3, the reused W-2 on a web card) need frames before his next weekly lock.
- **The ratified sheets are walled.** "Shown a better door" and "Case opened" are read from `lexicon.ts`.
- **Doors 5040 and 5041** on round 5 have not been seen.

REFUSED
