# SHEET DRAFTS — lines the hand drafts for the founder's walled sheets

*Class 9 of ruling 259 (2026-10-13): the hand drafts activation-sheet lines here; the founder pastes them into the walled sheet at his cadence; no landing waits on the paste. The walls stay walls: nothing here is read from a sheet, and nothing here names a value. Append-only; each entry dated; a pasted entry is marked by the founder's own note or left as the draft it was.*

*Branch note (maker 4976, `claude/appeals-recut-4976`, 07:24 IST, 2026-10-13):*
- *This branch had no `exchange/SHEET-DRAFTS.md`. The hand's copy, carrying entries 1 and 2 (the wire's four names; the mind's key), is untracked in the session worktree, which this maker did not write.*
- *So this file holds the header above, verbatim from that copy, and only the appeals' entry below.*
- *At landing it merges under the hand's entries 1 and 2 as one more dated entry.*

## The appeals' seated why-not sentences, ruling 263 — drafted 07:24 IST, 2026-10-13

For the member sentences sheet. All of these are the hand's words, DRAFT under class 3 of ruling 259: they ship under the mark until the founder's weekly lock (ruling 267 queues the per-outcome "why not" sentences for next week's frames).

**Her receipt page's "why not": one sentence per outcome the code names** (`appeal.OUTCOMES`; `appeal.WHY_NOT`, `packages/spine/appeal.py`). Each follows "Answered: <outcome>." on her page and is never shown for another outcome. Word counts are `len(sentence.split())`.

| outcome | words | sentence |
|---|---|---|
| `covered` | 11 | The person who checked found that our notice did reach you. |
| `should_have_been` | 18 | The person who checked found that you should have been told, and that we did not tell you. |
| `correctly_not_covered` | 18 | The person who checked found the problem was not where you were, so no notice went to you. |
| `record_expired` | 18 | We no longer keep the record that would show what happened, so we cannot say more than this. |

- **The mapping the hand should confirm.** Ruling 263's option text names the classes "(record expired, should have been, held, answered)".
  - In the code, `record_expired` and `should_have_been` are two of the four answer outcomes.
  - "Held" and its counterpart "unheld" are the contest's two states before any answer. They carry no outcome, and their sentences already exist: "You said this was wrong. A named human holds that." and "You said this was wrong.".
  - The other two answer outcomes are `covered` and `correctly_not_covered`. Each gets its own sentence above.

**D12, widened by ruling 261** (`receipt_door.ANYONE_WITH_THE_LINK`, on her report's page):

| words | sentence |
|---|---|
| 18 | Anyone with this link can see this page and contest in your name, so keep it to yourself. |

- It was a DRAFT already (shown with "DRAFT — not seated"), so its bytes changed under the mark.
- An un-anchored appeal's own page has no form, so it keeps D12's first words (`ANYONE_WITH_THE_APPEAL_LINK`, 13 words): "Anyone with this link can see this page, so keep it to yourself."

**The receipt page's contest form** (`receipt_door.CONTEST_LABEL` and `CONTEST_BUTTON`):

| words | text |
|---|---|
| 8 | What is wrong with how this was handled? |
| 4 | Say this is wrong |

## The appeals' deflection page from her receipt page (doors 5063 and 5064, round 6, B1) — drafted 12:37 IST, 2026-10-13

For the member sentences sheet. When an emergency is written into her receipt page's contest form, the page answers with the §5.8 deflection (`receipt_door.deflection_page`, `packages/spine/api/receipt_door.py`). These are the hand's words, DRAFT under class 3 of ruling 259. The heading and the first two sentences are the member page's own deflection words, which this page reuses.

| words | text | where |
|---|---|---|
| 9 | If someone may be in danger, call 911 now | the page's heading |
| 8 | Your words suggest this could be an emergency. | first sentence |
| 13 | Call 911, or Campus Safety at 555-0199 (demo) — a person answers, immediately. | second sentence |
| 12 | We received what you said, and the campus will see it too. | last, when her contest was received |
| 17 | We saved what you said, but it is still waiting in line. Do not wait for it. | last, when it is queued |
