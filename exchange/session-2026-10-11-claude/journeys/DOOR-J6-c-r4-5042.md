*Saved verbatim by the orchestrating hand from door 5042's round-4 SubagentHandback message (DOOR-J6-c round 4: the ruling-147 design door over J6's re-cut `claude/j6-recut-4956` at `7cd8223d3`, round 4 `dee1fc7f0..7cd8223d3`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:42 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5042, round 4: the ruling-147 design door's re-read of J6 on the re-cut (`claude/j6-recut-4956`, round 4 `dee1fc7f0..7cd8223d3`)

Worker 5042. Report-only. I built none of this. I wrote nothing in W or H, made no commit, push or git fetch, ran no `gh`, and started no container.

**Verdict: REFUSED, on one sentence.** For a `handoff_unconfirmed` task, the new task-row kicker says "the handoff is unconfirmed past its clock". In present tense, that becomes false as soon as someone confirms the handoff while the task is still open, and nothing closes the task when that happens (B1). Every other round-3 advisory is cured.

## Opening, measured

- **Clock** (`date`): started Mon Oct 12 12:34:17 IST 2026, closed 12:40:38 IST.
- **W at the start:**
  - HEAD `7cd8223d31d79b4d75ba474e6c866327b8369ed1`, branch `claude/j6-recut-4956`.
  - `GIT_OPTIONAL_LOCKS=0 git status --porcelain --ignored` printed only `!! web/node_modules/`.
  - 0 containers carrying 5042.
- **W at the close:** the same HEAD, the same porcelain line, and 0 containers (`grep -c 5042` → `0`, pipestatus `0 1`).
- **Ancestry:**
  - `merge-base --is-ancestor a947eb415 7cd8223d3` exits 0, so EM-1's doored re-cut is underneath.
  - TERM-1's `a9e3f5363` is **not** an ancestor (exit 1). So the composed branch is EM-1 plus J6; TERM-1 is not on it.
- **The delta:**
  - `git log dee1fc7f0..7cd8223d3` lists 12 commits.
  - `--stat`: 6 files, 274 insertions, 24 deletions.
  - The product files are `triage/release.py` and `Holds.tsx`.
- **The export:**
  - `git archive 7cd8223d3 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, extracted under `<scratch>/5042/r4/export`. A count of walled names in the tar gave `0`.
  - `npm ci`: `added 167 packages, and audited 168 packages in 2s`, exit 0. This is a registry read, and the brief named it.
  - The export, including its `node_modules`, and the tar are deleted (`rm` exit 0 each). Left in `<scratch>/5042/r4/`: `scripts/measure.py` and three logs.
- **What I read:**
  - The round-4 maker report, door 5078's round-2 report, and the render manifest.
  - Round 4's diffs of `release.py`, `Holds.tsx` and `Holds.test.tsx`.
  - `OverlayRow` and `TaskRow` whole at the tip.
  - The confirmation path (`release.py:54-110`; `console_api.py:1107-1140`), 0115's constraints, the holds read's task query (`holds.py:330-337`), and `lexicon.ts`'s redirect and `report.received` entries.
- **Walls:** no walled path was opened. The archive excluded all three.
- **PNGs:** I read three of the fourteen: `em1-engaged-with-seat-1280`, `em1-contact-attempted-with-seat-375` and `term1-all-three-1280`. What they do and do not show is under "Could not verify".

## 1. My round-3 advisories against the bytes at `7cd8223d3`

| Round-3 item | Status | Reading |
|---|---|---|
| A1, WEB_REACH | **cured** | The third sentence (`Holds.tsx:411-412`) reads "If you try to reach them by your campus's own means, record here what you tried and what happened." That is **word for word** EM-1's W-1 (`:443-444`, door 5078 round 2 §1) through "happened.". W-1 alone adds "Then the handoff can be confirmed.", which would also be true on the web row (A4). J6-H6 now pins the third sentence whole. |
| A2, the mark at `contact_attempted` | **cured** | J6-H2 asserts `queryAllByText('DRAFT, not locked')` has length 1. That joins H-1, J6-H1, J6-H3, J6-H4 and J6-H8. The maker's red under `(renderedLate \|\| !releasable)` (J6-H2 and H-2 both failing) is the maker's claim; I ran no sabotage. |
| A3, the render words | **cured, and true** | S3: "The page showed a better door after the attempt was recorded." S1: "The page has not confirmed it showed a better door." Both derive from his ratified headline for this same seal, "Shown a better door" (`lexicon.ts:264-266`, A35-RAT 2026-08-14). The negative keeps "has not confirmed", so it never says "not shown"; that matters because a queued report is shown the guidance with no seal (`ReportPage.tsx:89-93`). |
| A4, the 62-word 409 | **cured on length** | Four sentences of 16, 17, 20 and 18 words, measured with the scanner's own `_sentences`. Every clause survives. Three wording points are in A1 below. |
| A5, the anchor | **cured, right anchor** | S1 and the young-card 409 both say "after this case opened". The opening time is `cards.created_at + N` (`release.py`, `web_unrendered`). His Ledger word "Case opened" names `report.received`, which intake stages in the same transaction as the card insert (`lexicon.ts:283-292`). On the queued path the case opens at the drain, which is where the clock starts. Members never see these words: "case" appears in no member page (grep of the four member files: none), and the member's noun is "report". On the Holds panel itself the noun is "card" (A5). |
| A6, one mark face | **confirmed** | `p.exportnote` in `OverlayRow` (`:514`) and in `TaskRow` (`:706`). EM-1's texted row shares `OverlayRow`'s mark. TERM-1 (not on this branch) uses `p.exportnote` at its tip (5078 round 2 §6), and its frame shows the same quiet-note face. The placement differs (A3). |
| A8, the task kicker | **not cured: now false in a reachable state** | For `handoff_unconfirmed` only: "escalation · the handoff is unconfirmed past its clock", with a visible mark (`:700-707`). Other kinds keep "the clock noticed silence". The row knows only `kind`, `task_id` and `opened_at`, not the current overlay. A present-tense "is unconfirmed" claims a state the row cannot read, and that state changes (B1). It is a DRAFT sentence and belongs in his weekly lock (§3). |
| A7 | the hand's, item 48 | noted only |

## 2. The composed face (EM-1 under J6)

**The order on the panel**, for a texted card whose claimed manual episode ran out its cadence:

1. **The overlay card** ("emergency hold · blocks every terminal"), then `OverlayRow`:
   - the kicker "emergency overlay · the hold is live", then the overlay word;
   - in `.escmeta`, W-1 at `engaged` or W-2 at `contact_attempted`;
   - **one mark**;
   - the attempt act (W-3 to W-7), or W-8 with no seat;
   - at `contact_attempted`, the confirmation act.
2. Any audience or notice rows.
3. **The escalation card** ("1 escalation unanswered"), then `TaskRow`:
   - the kicker "escalation · the handoff is unconfirmed past its clock";
   - **its own mark**, placed directly under the kicker;
   - the raw kind `handoff_unconfirmed`;
   - the id and its age;
   - the answer act, whose reason box is labelled "What you did about the silence, in your words".

So there is **one mark per row**, which means two on a panel that shows both rows. That matches TERM-1's per-row pattern.

**For a web card** at `engaged` past its clock, the overlay row's `.escmeta` carries five sentences: S1's two, then WEB_REACH's three.

**Lines that read twice or contradict:**
- **Contradiction, after a confirmation:** the overlay row disappears (`handoff_confirmed` is not a live overlay), while the task row still says the handoff "is unconfirmed" (B1).
- **Contradiction within the task row:** the kicker no longer says "silence", but the answer act's reason box still asks "What you did about the silence" (A2).
- **Twice in the task row:** the kicker's "the handoff is unconfirmed" sits directly above the raw kind `handoff_unconfirmed` (A2).
- **Twice in the web row:** "a named human may record their own attempt here" is followed two sentences later by "record here what you tried". Two instructions to record, in two grammatical persons (A4).
- **Over 20 words:** none. The longest panel sentences are 20 words (WEB_REACH's second; the young 409's first).

**The suite:**
- `npm --prefix <export>/web test`, whole (exit 0): `Test Files  11 passed (11)` / `Tests  381 passed (381)` / `Duration  30.23s`. H-2, J6-H2 and J6-H8 passed.
- `… test -- src/console/Holds.test.tsx` (exit 0): `Test Files  1 passed (1)` / `Tests  41 passed (41)` / `Duration  12.64s`.
- `node_modules` was removed with the export.

## 3. Ruling 147's DRAFT register: J6 round 4's sentences for item 48

All are **operator-facing**; J6 adds no member-facing word. All are **DRAFT, none locked**, and each carries an in-code `DRAFT — not seated` marker. Word counts use the scanner's whitespace tokens, with letter-words given where they differ.

| # | Sentence (verbatim) | Words | Renders when | Visible mark |
|---|---|---|---|---|
| R4-1 | "The page has not confirmed it showed a better door." | 10 | web card, overlay `engaged`, page not confirmed | yes (`!releasable`) |
| R4-2 | "From ‹N› minutes after this case opened, a named human may record their own attempt here." | 16 (15) | the same, when the read serves the minutes | yes |
| R4-3 | "If you try to reach them by your campus's own means, record here what you tried and what happened." (WEB_REACH, third sentence) | 19 | the same | yes |
| R4-4 | "The page showed a better door after the attempt was recorded." | 11 | web card, `contact_attempted`, page confirmed after a recorded attempt | yes (`renderedLate`) |
| R4-5 | "escalation · the handoff is unconfirmed past its clock" (task kicker) | 9 (8) | any open `handoff_unconfirmed` task, whatever the overlay | yes (`:705-707`) |
| R4-6 | 409, a card that is neither texted nor an open web card: "A contact attempt is recorded here only for a card whose every report arrived by text." / "It is also recorded for a web report whose page never confirmed it showed a better door." / "This card is neither: it holds no report, holds one from another channel, or its page showed a better door." / "For a rendered web report, the member surface's rendered deflection is the contact attempt, not a recorded one." | 16 / 17 / 20 / 18 | API; in the panel only in a race, inside a marked row | inside a marked row |
| R4-7 | 409, a web card younger than its clock: "The page has not confirmed it showed a better door on this web report, and it may still do so." / "A named human may record their own attempt here from ‹time› UTC, ‹N› minutes after this case opened." | 20 / 19 (16) | API only (the panel offers the act only past the clock) | n/a |

**Unchanged J6 words** item 48 should carry beside these:
- WEB_REACH's first two sentences: "This person reported on the web." (6) and "This panel shows no way to reach them, and nothing on this console can call, text or write to them." (20).
- "No attempt can be recorded here for this channel." (9).
- EM-1's W-2, reused at a web card's `contact_attempted`.

"DRAFT, not locked" is his own phrase and not a lock item.

**AC-7, measured with the scanner's `_sentences` and `_syllables`:**

| Set | Sentences | FK (tokens / letter-words) | Share at ≤ 20 words |
|---|---|---|---|
| Panel copy (the web row, S3, the kicker) | 7 | 5.82 / 6.07 | 100% |
| The two 409s alone | 6 | 8.83 / 9.12 | 100% |
| All of round 4's words | 13 | 7.29 / 7.57 | 100% |

The 409s' own FK is above 8. This is not a floor breach: they are operator-only server copy that the scanner cannot see (A1).

## BLOCKING

**B1. The `handoff_unconfirmed` task kicker states a present fact that becomes false once the handoff is confirmed, and the task stays open.**

- **The sentence:** `Holds.tsx:701-703` renders "escalation · the handoff is unconfirmed past its clock" on every open `handoff_unconfirmed` task. `TaskRow` receives only `{task_id, kind, opened_at}`, so the row cannot see the overlay.
- **What opens the task:** the sweep, only while the hold is live (`escalation.py`'s arm: `c.overlay IN ('engaged','contact_attempted')`).
- **Nothing closes it on confirmation:**
  - `confirm_handoff` (`release.py:54-110`) moves the overlay to `handoff_confirmed` and touches no task.
  - The confirm route (`console_api.py:1107-1140`) has no task guard.
  - 0115's `escalation_resolution_is_named` (`:57-59`) lets `resolved_at` be set only together with a name and a note. The only writer is a named human's answer (`escalation.py:467`).
  - The holds read serves every unresolved task whatever the overlay (`holds.py:330-337`), and the panel renders each one.
- **The reachable sequence:** a claimed owner lets the cadence run out, so a task opens (W-J6-3's own F2). The owner then reaches the person and confirms the handoff without answering the task. The panel then drops the overlay row and still says, under J6's DRAFT mark, that the handoff "is unconfirmed past its clock".
- **Why it blocks:** it misleads an operator about what holds. The hold has been released; what still holds the card is the task, which records that the cadence ran out earlier.
- **The witness itself shows the gap:** J6-H8 renders this kicker over `overlay: 'none'` (`CLEAR`, `Holds.test.tsx:68-70`), a state where no handoff is pending.
- **Reach:** this applies to texted cards (EM-1) and web cards (J6) alike, on any claimed manual episode. It was established by reading the code; I drove no product.
- **The cure, the maker's to make:**
  - The kicker should state only what the row knows, in past tense. For example: "escalation · the handoff went unconfirmed past its clock".
  - Add a witness: a fixture with `overlay: 'handoff_confirmed'` and an open `handoff_unconfirmed` task, whose kicker must not contain "is unconfirmed".

## Advisory

- **A1. The split 409 (R4-6) keeps every clause but loosens two of them.**
  - Sentence 1 says "only for a card whose every report arrived by text", and sentence 2 then says "It is also recorded for a web report…". Read alone, sentence 1 is now false. Dropping "only", or opening with "two kinds of card", would fix it.
  - Sentence 4 returns to machine words ("the member surface's rendered deflection") straight after sentences 2 and 3 used "showed a better door".
  - The act's other refusals are lowercase fragments without a full stop ("the overlay is 'none'; …", `ATTEMPT_WITHOUT_REASON`). The two 409s are now capitalised sentences, so the act speaks in two registers.
  - The two 409s measure FK 8.83 as a set. This is for the lock, not a floor breach.
- **A2. The handoff task row's other words still say "silence", and it shows its kind twice.**
  - The reason box (`Holds.tsx:719`, incumbent) asks "What you did about the silence, in your words". It renders inside J6's newly marked row, under a kicker the maker's own comment (`:695-699`) calls untrue for this kind.
  - The raw kind `handoff_unconfirmed` (`.escwho`) sits directly under a kicker that says the same thing in words.
  - Both are for the lock.
- **A3. One face for the mark, two placements.**
  - In `OverlayRow` (and in TERM-1's frame) the mark follows the row's sentences.
  - In `TaskRow` it sits between the kicker and the kind.
  - Placing it after the row's lines would match the rest of the panel.
- **A4. The web row's five sentences give two instructions in two persons.**
  - R4-2 ("a named human may record their own attempt here") is followed by R4-3 ("If you try … record here what you tried").
  - WEB_REACH omits W-1's "Then the handoff can be confirmed." That sentence is true on the web row too (the first recorded attempt moves the card to `contact_attempted`, which the confirmation admits). The omission is not false; the parity is the lock's choice.
  - J6-H7's fallback (a read with no minutes) still drops R4-2's time clause and keeps "record here" for a young card that has no act yet. It is unreachable on a single deploy (`holds.py:291` always serves the minutes).
- **A5. "This case" is a second noun on a panel whose noun is "card".**
  - Elsewhere the panel says "What holds this card open", "Nothing holds this card open", and TERM-1's "on this card".
  - "Case opened" is his drawn Ledger headline. The lexicon records its mapping to `report.received` as the hand's own reading, carried on §11-A35 for his eye (`lexicon.ts:283-291`).
  - Carry R4-2 and R4-7 to his lock with that note, so a decision on either word reaches both.

## Could not verify

- **No J6 state is rendered.** The fourteen frames carry EM-1's three texted states and TERM-1's four.
  - **What they show** (I read three):
    - The mark's face: a quiet sentence-case note in muted body text.
    - Its placement: after the W-sentence and before the act in EM-1's row, and after the lines in TERM-1's card.
    - At 375 px, the texted row reflows to one column with no visible horizontal overflow.
    - W-7 renders in `.wmeta`'s mono uppercase.
  - **What they do not show:**
    - J6's web row: S1 with WEB_REACH, young or past the clock.
    - The late-render row, the other-channel row.
    - The handoff task row, with its kicker and its differently placed mark.
    - The composed panel with both rows.
    - Dark theme, interaction, and 200% text.
  - Screenshots of J6's states for item 48 are still owed.
- **No sabotage and no product drive.**
  - The red-first claims for A1, A2, A3, A4, A5 and A8 are the maker's.
  - B1 is established by reading the code (the confirmation path, 0115's constraint, the holds read, `TaskRow`), not by a run.
- **The ratified sheets are walled.** "Shown a better door" and "Case opened" are read from `lexicon.ts`, which the handoff names as readable. A newer sheet could supersede either; I cannot see it.
- **Doors 5040 and 5041** on round 4 have not been seen. TERM-1 is not on this branch, so the three-unit panel is unread here.

REFUSED
