*Saved verbatim by the orchestrating hand from worker 5078's round-2 SubagentHandback message (DOOR-EM1-design round 2, the ruling-147 design door over the words of EM-1's round 2, 50385f18f..a947eb415; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:04 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5078, round 2: the ruling-147 design door over the words of EM-1's round 2 (`claude/em1-recut-5072`, delta `50385f18f..a947eb415`)

**Verdict: SAFE, with nothing blocking.** Every charge you sent was met, with one correction against myself. Worker 5078. Report-only. I wrote nothing in W or H, made no commit, push or fetch, ran no `gh`, and started no container.

## Opening, measured
- **Clock** (`date`): started Mon Oct 12 06:53:51 IST 2026 (your brief said past 07:00; the machine's clock read 06:53). Closed 07:01:41 IST.
- **W:**
  - HEAD `a947eb41512b0e1892e9c627da6f20132fcda539`, as you expected; branch `claude/em1-recut-5072`.
  - `GIT_OPTIONAL_LOCKS=0 git status --porcelain --ignored` printed only `!! web/node_modules/`.
- **Containers named 5078:** `0` (pipestatus `0 1`).
- **My leftovers from round 1:** only my own scratch, `<S>/5078/scripts/` and two vitest logs. Nothing of mine is in W or H.
- **Read:**
  - The round-2 maker report, whole.
  - `git diff 50385f18f..a947eb415`: 5 files, 285 insertions, 10 deletions; nine commits, `e125285c3` to `a947eb415`.
  - The whole diffs of `Holds.tsx` (27 lines changed), `Holds.test.tsx` (23) and `console_api.py` (6).
  - TERM-1's `Holds.tsx` at its tip `8eda4e00a`; J6's tip `ba6d5cdf7` (unchanged since round 1).
- **Export:**
  - A fresh `git archive` of `a947eb415` without the three walled paths. `npm ci`: `added 167 packages in 1s`, exit 0.
  - A second, web-only export was used for one sabotage (item 2) and then deleted.

## 1. W-1 and W-7 (`e125285c3`)
**The text at `Holds.tsx:403-407`.**
- W-1 reads: "This person reported by text. This panel shows no number for them, and nothing on this console can call or text them. If you try to reach them by your campus's own means, record here what you tried and what happened. Then the handoff can be confirmed."
- That third part is my round-1 first recommendation, word for word.
- The first two sentences are byte-identical to `50385f18f`, so A2's two scope claims ("this panel", "this console") stand unchanged.
- **W-1 now asks for the operator's own attempt.** That matches W-4 and W-6, ruling 126's "their own contact attempt" and W-14.
- W-7 (`:451-453`) reads: "your record of what was tried — never a claim that anyone was reached. The emergency hold stays until a named human confirms the handoff". It is split at the semicolon; the only other edits are "the"→"The" and ";"→".".
- The old words are kept struck in dated comments at `:391-398` and `:448-450`.

**Re-measured** with `scripts/measure_r2.py`. It uses the scanner's own sentence splitter and syllable counter.
- Formula: FK = 0.39·(words/sentences) + 11.8·(syllables/words) − 15.59.
- Words are counted two ways: the scanner's whitespace tokens, and letter-words.

| Sentence | Words |
|---|---|
| W-1, sentence 1 | 5 |
| W-1, sentence 2 | 17 |
| W-1, sentence 3 | 19 |
| W-1, sentence 4 | 6 |
| W-7, piece 1 | 13 letter-words (14 tokens) |
| W-7, piece 2 | 11 |

- **EM-1's new words only:** 13 sentences, FK 4.90 (tokens) or 5.18 (letter-words), **100.0% at 20 words or fewer**, 0 over. In round 1 it was 81.8%, FK 5.72/5.99.
- **As rendered,** with the incumbent fragments included: 16 sentences, FK 4.63/5.06, 100%.
- **The console corpus the scanner reads:** 112 sentences, 1 over 20 words, 99.11%. If EM-1's 13 were visible to it: 125 sentences, 1 over, 99.20%.
- **The scanner still sees only "DRAFT, not locked"** from this row. Holds.tsx yields 7 scanner sentences at the tip.

**The departure does not matter, and it is my error, not the maker's.**
- The 12–19 figure was my round-1 A3 line, "Splitting each at its semicolon gives pieces of 12 to 19 words". I wrote it without measuring, and it was wrong.
- Split at its semicolon, the old W-1 gives 19 and 7 words; W-7 gives 13 and 11.
- AC-7's bar is a maximum of 20 words with no minimum. "Then the handoff can be confirmed." (6 words) is a whole, true sentence.

**J6.** J6's `WEB_REACH` still carries the old clause ("If your campus tries … record here what was tried"). See A2.

## 2. A5 — H-2 (`cd233dfbb`)
H-2 now asserts `expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)` and `toContain('A named human recorded an attempt to reach this person.')`.

**My own run,** in a web-only export, with the mark gated to `{smsOnly && !releasable && (`:
- H-1 `✓`, H-2 `×`.
- `AssertionError: expected [] to have a length of 1 but got +0` at `Holds.test.tsx:590:49`.
- `Tests  1 failed | 32 passed (33)`.

**The ruling-147 failure mode I named in round 1 (W-2 and the act unmarked at `contact_attempted`) is now caught.**

## 3. A6 (`2abc977d1`)
- `console_api.py:1175-1179` adds to the ceiling paragraph: "And the guard knows two kinds only, `email` and `phone`: a NAME typed into the reason passes this belt and is sealed into the chain and the export for good (… a name guard touches person-data and is the founder's under ruling 236, so none is added)".
- It is in the paragraph's own voice ("passes this belt", "sealed … for good"), and no guard was added.
- It is true of `pii.py:170-182`, which is unchanged in this delta.

## 4. The header (`4af6affa8`)
- `Holds.tsx:101-106` now reads "in a comment that names it" (the old phrase struck), with a dated line: "three comments mark the eight sentences — one names W-2 and W-1, one W-3 to W-7, and one W-8".
- **True of the file.** `grep -n "DRAFT — not seated"` finds exactly three comments outside the header:
  - `:390` "W-2, then W-1."
  - `:442` "W-3 to W-7."
  - `:458` "W-8."
- The header itself carries no line numbers; those are in the maker's report.

## 5. The two whole-text pins in H-1
`Holds.test.tsx:558` and `:564` compare an element's whole `textContent` exactly:
- W-1 in `.escmeta`;
- W-7 in `.wmeta`.

**My one-word drift runs,** each in the export and restored afterwards:

| Drift | Result |
|---|---|
| W-1: "record here" → "write here" | **red**: `expected [ Array(1) ] to include 'This person reported by text. This pa…'` at `:558:37`; `1 failed \| 32 passed (33)` |
| W-7: "stays" → "remains" | **red**: `… to include 'your record of what was tried — never…'` at `:564:37`; `1 failed \| 32 passed (33)` |
| Six drifts in one run: W-2's second sentence ("records"→"logs"), W-3 ("number"→"phone"), W-4 ("Hold to"→"Press to"), W-5 ("recorded"→"logged"), W-6 ("sealed"→"kept"), W-8 ("record"→"log") | **green**: `Tests  33 passed (33)` |

- After the runs, the restored file was `cmp`-equal (exit 0) to the tip's blob from `git show`.
- **Coverage:** the pins hold 2 of the 8 whole (W-1, W-7). W-2's first sentence is held as a substring. W-4's "record your attempt" is held through `holdFor`'s substring match. W-3, W-5, W-6, W-8, W-2's second sentence and W-4's "Hold to" are not held. See A3.

## 6. Round 1's untaken advisories: does any now block? No.
- **A4 (one face for the mark) is closed on TERM-1's side.** At `8eda4e00a`, TERM-1's lines are each a `div.escmeta` inside an `.esc` row, and its mark is `<p className="exportnote">DRAFT, not locked</p>`. Its comment says this follows `Ledger.tsx` and DESIGN.md §3.1/§3.2. All four sites on the panel now share one face.
- **A7 (screenshots for his lock)** is still the hand's and still owed. It does not block: ruling 147 lands the screen marked, and he locks or strikes it from screenshots afterwards.
- **A8 (one report per card)** still holds. `intake.py` is untouched by this delta, and `card.merged` still has no product performer. It is a forward ceiling, not a defect.

## 7. Scanners, suite, guard (each from the export, one per call, worker 5078)

| Check | Result |
|---|---|
| `test_readability_floor` | `Ran 4 tests in 0.034s` / `OK`, exit 0 |
| `test_console_design` | `Ran 20 tests in 0.141s` / `OK`, exit 0 |
| `test_console_lexicon` | `Ran 17 tests in 0.373s` / `OK`, exit 0 |
| `test_console_panel_sentences` | `Ran 16 tests in 0.093s` / `OK`, exit 0 |
| `npm --prefix <export>/web test` | `Test Files  11 passed (11)` / `Tests  373 passed (373)` / `Duration  30.93s`, exit 0; H-1 `✓` (909ms), H-2 `✓` (7ms) |
| Person-data guard (`pii.non_fictional_pii`) over the 285 added lines (`scripts/pii_r2.py` over `git diff --unified=0` saved to scratch) | per line: 0 hits; whole text: `[]` |

- What each scanner reaches is unchanged from round 1. Only the readability scanner reads text, and it sees just the mark from this row.
- The guard scan also covers the new probe at `test_overlay_release.py:935`, which assembles its number at runtime, as I4 and I4b already do (`:931`, `:961`).

## 8. What goes to his weekly lock from EM-1, as the bytes now stand at `a947eb415`
- **W-1** (texted card, `engaged`; `div.escmeta`, `Holds.tsx:403-407`): "This person reported by text. This panel shows no number for them, and nothing on this console can call or text them. If you try to reach them by your campus's own means, record here what you tried and what happened. Then the handoff can be confirmed."
- **W-2** (texted card, `contact_attempted`; `div.escmeta`, `:400-402`): "A named human recorded an attempt to reach this person. A named human confirms the person reached the emergency channel — or records another attempt."
- **W-3** (the reason well's label, `:443-444`): "What was tried, by what means, and what happened — in your words. Not their number or name."
- **W-4** (the button, `:445`): "Hold to record your attempt"
- **W-5** (the button's small line, `:446`): "recorded". It renders as "recorded by ‹seat display name› · reason required · sealed".
- **W-6** (the weight-note lead, `:447`): "Your attempt is sealed in your name." It renders followed by the incumbent "The hold is the weight."
- **W-7** (the weight-note meta, `:451-453`): "your record of what was tried — never a claim that anyone was reached. The emergency hold stays until a named human confirms the handoff"
- **W-8** (the no-seat act, `:459`): "record a contact attempt". It renders as "Asking is free; acting signs your name. Sign in to record a contact attempt."
- **The mark** "DRAFT, not locked" (`:435`) is his own phrase under ruling 147, not a sentence for the lock.
- **Optional, not built:** a console word for `event:redirect.contact_attempted` (the plan's draft is "Contact attempted"). It renders raw until he seats one.

## 9. Close
- **W:** HEAD `a947eb41512b0e1892e9c627da6f20132fcda539`; porcelain only `!! web/node_modules/`, the same as at the start. No new ignored file of mine.
- **Containers named 5078:** `0`.
- **Exports:** both round-2 exports and their tarballs are deleted (`rm` exit 0 each).
- **Left in `<S>/5078/`:**
  - `scripts/`: round 1's files, plus `measure_r2.py`, `pii_r2.py`, `drift.py`, `drift_multi.py`, `Holds.r2.pristine.tsx`, `Holds.r2.blob.tsx`, `Holds.term1.tsx`;
  - `r2.diff`;
  - logs: `vitest-whole-r2.log`, `drift-w1.log`, `drift-w7.log`, `drift-others.log`, `sabotage-mark.log`, and round 1's two.

## BLOCKING
**None.**

## Advisory
- **A1. My round-1 A3 carried an unmeasured figure, and this round's "departure" is from it.**
  - "Splitting each at its semicolon gives pieces of 12 to 19 words" was wrong. The split gives 19 and 7 for W-1, and 13 and 11 for W-7.
  - The maker's 19/6 and 13/11 meet AC-7's 20-word maximum, and the bar has no minimum.
  - Nothing to cure in the bytes. The hand's record should drop the "12–19" ask rather than carry it as a standard.
- **A2. J6's `WEB_REACH` still asks for the campus's attempt, and EM-1's W-1 now asks for the operator's own.**
  - J6 at `ba6d5cdf7` reads "If your campus tries to reach them by its own means, record here what was tried and what happened."
  - When J6 re-cuts onto EM-1, align it ("If you try to reach them by your campus's own means, record here what you tried and what happened."). Otherwise the texted row and the web row on the same panel ask for different people's attempts.
  - Its other words stay J6's.
- **A3. The H-1 pins hold two of the eight texts whole.**
  - Six one-word drifts across W-2's second sentence, W-3, W-4, W-5, W-6 and W-8 stayed green (33/33).
  - This is not a defect: nothing requires pinning draft words. But if the hand wants every word the lock reads held in the suite, pin all eight whole, or record that the pins are partial (W-1 and W-7 whole; W-2's first sentence; W-4's "record your attempt").
  - Every pin moves with his edits at the lock.
- **A4. W-7's punctuation is now mixed, for his lock.**
  - It is two sentences in the weight-note meta: the first starts lowercase, and the second has no closing full stop.
  - The incumbent metas on the panel are single lowercase fragments with no stop (e.g. the confirmation's "your acknowledgment that the person reached the channel — never a claim that anyone answered them").
  - Cosmetic and true either way. It is a lock-time choice.
- **A5. Standing from round 1, neither blocking:**
  - A7: the screenshots of the texted row, in both states and with and without a seat, are the hand's to bring to his lock.
  - A8: "this person" and `sms_only` rest on one report per card. Re-read both together the day a merge performer lands.

## Could not verify
- **The sheets:** the ratified sheets (`sheets/`) are walled. I cannot confirm that W-1 to W-8 sit on none.
- **Nothing was rendered.** Placement, 320 CSS-pixel reflow, 200% text, target sizes and the mark's contrast inside `.esc.high` are unmeasured; no screenshot exists.
- **The CDC Clear Communication Index:** not mechanical, and not measured.
- **Not mine to re-check:** the round-2 Python witnesses (W-L1, W-B1, I4b-live, leg 12) and the register note are judged by doors 5077 and 5079. I ran none of their modules and judged only the guard scan over their added lines.
- **TERM-1 and J6:** read from their branch bytes only. I have not seen their doors' current verdicts.
- **Walls:** no walled path was opened; the export excluded all three. The harness refused nothing.

SAFE
