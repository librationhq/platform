*Saved verbatim by the orchestrating hand from door 5078's round-3 SubagentHandback message (DOOR-EM1-c round 3: ruling 147's frames over EM-1's `a947eb415..fcbbc7b9f`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:24 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5078, round 3: the ruling-147 design door over EM-1's mark removal (`claude/em1-recut-5072`, `a947eb415..fcbbc7b9f` as one delta)

**Verdict: SAFE, nothing blocking.** The maker's claims hold: the three frames match 5096's minus the mark, byte for byte. Worker 5078. Report-only. I wrote nothing in W or H; all writes were under `<S>/5078/r3/`. No fetch, no `gh`, no container. I only read 5096's scratch.

## Opening, measured
- **Clock** (`date`): started Tue Oct 13 19:13:22 IST 2026, closed 19:19:15 IST.
- **W:**
  - HEAD `fcbbc7b9f7a024148be0b2a526238a2f104f1a4e` on `claude/em1-recut-5072`.
  - `GIT_OPTIONAL_LOCKS=0 git status --porcelain --ignored` printed only `!! web/node_modules/`, at the start and at the close.
- **Containers named 5078:** `0` at the start and at the close (pipestatus `0 1`).
- **My leftovers:** round 1–2 files in `<S>/5078/` only.
- **The delta:**
  - `git diff --stat a947eb415..fcbbc7b9f` gives 4 files, 94 insertions, 14 deletions.
  - Commits: `21754d229`, `4464fef93`, `3cfcd001e`, `fcbbc7b9f`.
- **Read whole:**
  - Both maker reports (round 3 and round 4).
  - Ruling 267 (`RULINGS_2026-10-13.md:27`), ruling 147 (`RULINGS_2026-09-30.md:174-177`), and rulings 259 and 275 for context.
  - My round-2 report.
  - Item 48's addenda of 07:04 and 12:24 (`FOUNDER-BATCH-2026-10-11.md:370-392`).
  - 5096's `MANIFEST.md` head and its `em1.capture.tsx`.
- **Export:**
  - `git archive fcbbc7b9f`, excluding the three walled paths.
  - `npm ci`: `added 167 packages in 1s`, exit 0. The 1-minute load read 3.89 before it.

## 1. The three frames, re-captured at the tip
**Method.**
- I concatenated the tip's `Holds.test.tsx` and 5096's `em1.capture.tsx` into a temporary `Holds.render5096.test.tsx` inside my export (never in W).
- I ran it with `RENDER5096_OUT=<S>/5078/r3/capture npm --prefix <export>/web test -- src/console/Holds.render5096.test.tsx -t RENDER5096`: `Tests  3 passed | 33 skipped (36)`, exit 0. Then I deleted the copy.
- `r3/scripts/compare.py` deletes the exact string `<p class="exportnote">DRAFT, not locked</p>` (43 bytes) from each of 5096's captures and compares bytes.

| Frame | 5096's capture | Marks in it | 5096's minus mark | Mine at the tip | Byte-equal | Props equal (bytes) |
|---|---|---|---|---|---|---|
| engaged, with seat | 1555 | 1 | 1512 | 1512 | **True** | True |
| engaged, no seat | 716 | 1 | 673 | 673 | **True** | True |
| contact_attempted, with seat | 2318 | 1 | 2275 | 2275 | **True** | True |

**Byte-equal ×3 is measured, not only claimed.**

**A cross-check from the source.** `r3/scripts/codediff.py` strips all comments from `Holds.tsx` at `a947eb415` and at the tip, then diffs the code that remains. The whole difference is three removed lines:

```
-      )}
-      {smsOnly && (
-        <p className="exportnote">DRAFT, not locked</p>
```

That is 456 code lines before and 453 after.

## 2. The mark is absent in every state of the texted row
- `DRAFT` occurs **0** times in each of my three captures. That includes the `contact_attempted` frame's incumbent confirmation act: "How you know the person was handed off, in your words" / "Hold to confirm the handoff" / "confirmed by Dean Rivera · reason required · sealed" / "The emergency hold releases. The hold is the weight." / "your acknowledgment that the person reached the channel — never a claim that anyone answered them".
- Those confirmation sentences predate ruling 147, and the web row shows them unmarked too, as the maker says.
- **The readability scanner** (`_visible_texts`, with JSX comments stripped) now finds 6 sentences in `Holds.tsx`, down from 7: "DRAFT, not locked" is gone. The struck code kept inside the new JSX comment is not read as text.
- **The pins:**
  - H-1 now pins `…split('DRAFT, not locked').length - 1` to `0` at `engaged`.
  - H-2 pins `queryAllByText('DRAFT, not locked')` to length `0`, and `not.toContain('DRAFT, not locked')`, at `contact_attempted`.
  - No test pins the no-seat state; my capture shows it unmarked.

## 3. The eight sentences as rendered
`r3/scripts/extract.py` parses each capture by element and writes one file per sentence; then `wc -w`:

| | Element | Text as rendered | `wc -w` | Maker's figure |
|---|---|---|---|---|
| W-1 | `.escmeta` (engaged) | "This person reported by text. This panel shows no number for them, and nothing on this console can call or text them. If you try to reach them by your campus's own means, record here what you tried and what happened. Then the handoff can be confirmed." | 47 | 47 |
| W-2 | `.escmeta` (contact_attempted) | "A named human recorded an attempt to reach this person. A named human confirms the person reached the emergency channel — or records another attempt." | 25 | 25 |
| W-3 | `label.reasonlabel` | "What was tried, by what means, and what happened — in your words. Not their number or name." | 18 | 18 |
| W-4 | the button's text node | "Hold to record your attempt" | 5 | 5 |
| W-5 | `small` | "recorded by Dean Rivera · reason required · sealed" | 9 | 9 |
| W-6 | `.wnote > b` | "Your attempt is sealed in your name." | 7 | 7 |
| W-7 | `.wmeta` | "your record of what was tried — never a claim that anyone was reached. The emergency hold stays until a named human confirms the handoff" | 25 | 25 |
| W-8 | `p.unsigned` (no seat) | "Asking is free; acting signs your name. Sign in to record a contact attempt." | 14 | 14 |

**All eight equal the maker's table.**

**Against ruling 267's "as they stand."** `r3/scripts/addendum.py` checks each rendered text against item 48's 07:04 addendum, the list ruling 267 seats:
- Each is quoted there verbatim: `True` ×8.
- For W-5, the addendum's placeholder "recorded by ‹seat display name› · …" equals the rendered string with the fixture name substituted.

**No word of W-1 to W-8 changed in this delta.**
- The code diff in §1 is the mark only.
- Every `-` line in `git diff a947eb415..fcbbc7b9f -- web/src/console/Holds.tsx` is a comment (the three `DRAFT — not seated` marks) or the mark's block. None is a sentence literal.

**Readability (`measure_r2.py`), unchanged from round 2:** 13 sentences of new words, FK 4.90 (tokens) or 5.18 (letter-words), 100% at 20 words or fewer.

## 4. My standing advisories
- **A2 (J6's `WEB_REACH`): settled on J6's re-cut.**
  - `claude/j6-recut-4956` at `76468cbbe` (merge-base `a947eb415`) reads "If you try to reach them by your campus's own means, record here what you tried and what happened."
  - The texted and web rows now ask for the same person's attempt. J6's mark condition carries a new point (A2 below).
- **A3 (two of the eight pinned whole): carried, and it weighs more now the words are seated.** See A1 below.
- **A4 (W-7's punctuation): settled.**
  - The 07:04 addendum put it to him in words: "two sentences; the first lowercase, the second unstopped — the panel's incumbent metas are lowercase fragments; your call".
  - Ruling 267 then locked the eight "as rendered". **Confirmed.**
- **Round 1's other two:**
  - A7 (screenshots for his lock): answered by the 14 frames in `renders-5096/shots/` (12:24 addendum).
  - A8 (one report per card): still a forward ceiling. Nothing in this delta touches it.

## 5. The exemption's dated reason (`test_console_panel_sentences.py:200-214`)
It names "the texted branch of `OverlayRow`: its two `escmeta` sentences, the attempt act's `well`, `label`, `small`, `lead` and `meta`, and its `Unsigned` act".

**Those are exactly the parts that render W-1 to W-8:**

| Named part | What it renders | Line at the tip |
|---|---|---|
| The two `escmeta` texts | W-2 and W-1 | the ternary at `Holds.tsx:399-407` |
| `well` | W-3 | (attempt act) |
| `label` | W-4 | (attempt act) |
| `small` | W-5 | (attempt act) |
| `lead` | W-6 | (attempt act) |
| `meta` | W-7 | (attempt act) |
| `Unsigned` `act` | W-8 | `act="record a contact attempt"` |

- It adds no `TABLE` row and no `SITTINGS` entry, and the dict keeps its six keys.
- It says plainly that the eight are "named and unchecked by the teeth: an exemption is not a cite". That is true; see A1.
- Two precision notes are in A4 below. Neither makes it untrue.

## 6. Runs (one per shell call; the load read before each)
- **`npm --prefix <export>/web test`.**
  - Load before: 9.14.
  - Result: `Test Files  11 passed (11)` / `Tests  373 passed (373)` / `Duration  32.50s`, exit 0. H-1 `✓` (911ms), H-2 `✓` (6ms).
- **`tsc --noEmit -p <export>/web`.**
  - The first load reading was 10.19, above 10, so I ran a bounded 60-second background wait. Load after it: 8.19, then 7.94.
  - I invoked the export's own `node_modules/.bin/tsc` directly: exit 0, no output.

## BLOCKING
**None.**

## Advisory
- **A1. The seated sentences are held whole by no instrument except two pins (my A3, carried).**
  - Since ruling 267, W-1 to W-8 are his words. The instruments hold only some of them:
    - W-1 and W-7 whole (H-1, exact element text);
    - W-2's first sentence (a substring);
    - W-4's "record your attempt" (`holdFor`'s substring).
  - The panel guard reads none of them; the new exemption reason says so itself.
  - My round-2 drift runs showed one-word drifts in W-2's second sentence, W-3, W-4's "Hold to", W-5, W-6 and W-8 all staying green.
  - A later edit could therefore change a seated sentence and land green.
  - **Recommendation:** pin all eight whole as rendered (the texts in §3) in `Holds.test.tsx`, or settle PANEL-SITTING-1.
  - Not blocking: the bytes at this tip equal the seated words, which I measured.
- **A2. J6's re-cut must re-derive its mark condition when it lands on this tip.**
  - At `76468cbbe`, J6's mark shows on `(attemptable || renderedLate || !releasable)`, where `attemptable = smsOnly || attemptOpen`. That would put "DRAFT, not locked" back on the seated texted row.
  - EM-1's tip deleted the very block J6 edits, so the rebase conflicts there by construction.
  - The re-cut should keep the texted row unmarked while marking J6's own unlocked words. Those are S1, S2, S3 and W-2 reused on a web row; ruling 267 sends J6's sentences to next week's frames.
  - This is J6's door's question.
- **A3. Landing order under ruling 275.**
  - The tip cites ruling 267 by path (`exchange/RULINGS_2026-10-13.md:27`) in the exemption string and in the register notes.
  - That file is not in the EM-1 tip. It is not on the last-fetched `origin/main` either (`659efeedd`, #327; `git ls-tree` printed nothing).
  - Under rule 36 as ruling 275 keeps it, EM-1 lands after RULINGS-1. I did not fetch, so `origin/main` may have moved. This is the hand's.
- **A4. Two precision notes on the exemption reason (wording only).**
  - "its two `escmeta` sentences" are two texts of four and two sentences.
  - What ruling 267 seated for W-5 and W-8 renders with incumbent parts: ReleaseAct's " by … · reason required · sealed" tail, and Unsigned's "Asking is free; acting signs your name. Sign in to …".
  - The founder locked them as rendered, so nothing is untrue. "Sentences" is loose.

## Could not verify
- **5096's captures:** that they were taken at `a947eb415` rests on its `MANIFEST.md` (lines 12, 75, 117, 151). I did not re-capture at `a947eb415`; that run was not named. The source code diff (§1) agrees with them independently.
- **The 14 frames:** I did not open the PNGs in `renders-5096/shots/`. My captures are jsdom DOM, not layout.
- **`origin/main`:** its current state; nothing was fetched.
- **The ratified sheets:** `sheets/` is walled.
- **Doors 5077 and 5079:** their round-3 readings run in parallel, and I have not seen them.
- **Walls:** no walled path was opened. The export excluded all three, and every read of other branches was `git show` or `merge-base`. The harness refused nothing.
- **Left in `<S>/5078/r3/`:**
  - `capture/` (6 files) and `sentences/` (W-1 to W-8);
  - `scripts/`: `compare.py`, `extract.py`, `codediff.py`, `addendum.py`;
  - `Holds.a947.tsx`, `Holds.j6recut.tsx`, `addendum48.txt`, `capture.log`, `vitest-whole.log`.
- **Deleted:** the export and `tip.tar` (`rm` exit 0).

SAFE
