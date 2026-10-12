*Saved verbatim by the orchestrating hand from worker 5084's round-3 SubagentHandback message (DOOR-TERM1-design round 3, the design door's final re-read over TERM-1's round 5, 8eda4e00a..a9e3f5363; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:21 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5084, round 3: the design door's last re-read of TERM-1's round 5 (`claude/term1-correction-hold-5056`, delta `8eda4e00a..a9e3f5363`)

Worker 5084. Report-only. Nothing was written in W or H; no commit, push, fetch or `gh`; no container. **Verdict: SAFE.** My round-2 A1 is closed and S4 now goes red. No word on screen changed, and the 409's text is unchanged. The precisions and the citation I asked for are present and exact, and the lock record covers what my §8 asked. One count in your brief differs from the bytes: Holds.test.tsx has **40** tests, not 42. Round 5 added assertions inside two existing cases and no new case.

## Opening, measured
- **Clock** (`date`): started `Mon Oct 12 07:16:36 IST 2026`, closed `07:20:55 IST`.
- **W:** HEAD `a9e3f53636f3c0815b9ae0a668d24699b189927f`; porcelain `!! web/node_modules/` only; containers named 5084: `0` (pipestatus `0 1`). The same at the close.
- **The delta:** `git log --oneline 8eda4e00a..a9e3f5363` lists seven commits.
  - `--numstat`: CHECKER_CHANGES 44/0, the witness 17/0, ratify.py 12/1, worker.py 15/1, Holds.test.tsx 9/3, Holds.tsx 8/1, which is 105 lines added.
- **The export:** `git archive a9e3f5363` with the three walled paths excluded; walled names in the tar `0`. `npm ci`: `added 167 packages, and audited 168 packages in 2s`.
- I read the maker's round-5 report whole.

## 1. My round-2 A1 is closed (`a81d101fe`)
- **What changed:** the triage case and the no-correction case now assert `queryByText(NEUTRAL_LINE)` is null and `queryAllByText('DRAFT, not locked')` has length 0.
- **At the tip:** `npm --prefix <export>/web test -- src/console/Holds.test.tsx` gives `Tests  40 passed (40)`. Both cases pass: "a card going back to TRIAGE owes no confession…" and "a reopen with NO correction yet asserts none…".
- **S4** (`reopen_not_sealed` and `returns_to_triage` added to `UNSTAGED`, in the export only) gives `Tests  2 failed | 38 passed (40)`. The two failures are exactly those cases, both `expected <div class="escmeta"></div> to be null`.
- **Restored:** `git show a9e3f5363:web/src/console/Holds.tsx | cmp -` gives `cmp exit=0`.

## 2. No word on screen changed
- **Holds.tsx:** the only change is a single hunk inside the JSDoc above `UNSTAGED` (`:146-156`): one closing `*/` moved, plus seven comment lines.
  - The rendered card block, from `{(confessing || reaching || unstaged) && (` to `</section>`, hashes `e93d2978…` at both `8eda4e00a` and `a9e3f5363`.
  - The whole file with comment lines stripped hashes `99d79e60…` at both.
  - The three lines and the `p.exportnote` mark are byte-identical to round 4.
  - The scanner's extractor gives the same counts as round 4: Holds.tsx 10 sentences; operator corpus 115, 1 over 20 words, FK 4.5986.
- **The 409:** the refusal block (`ratify.py:453-459` at the tip) hashes `d9056e08…` at both commits. The one changed line in ratify.py is the docstring's "so the confession can run first", which gains its dated qualifying clause.

## 3. My round-2 A2: the precisions and the citation
- **Both precisions are in both places** (`633dd7130`):
  - `worker.py::_terminal`: "Until the fold seals such a correction it holds as `correction_not_sealed`; the `awaiting_confession` word with its id comes only after sealing. It binds the close leg as it binds the gate: `_correction_held` reads both."
  - The witness module docstring carries the same two sentences.
  - Both are true by the round-2 reading of `_correction_held`, which is asked of both the `rows` and `closing` sets.
- **The citation** (`fef690935`): `_terminal`, the witness module and `dispose_not_campus` now cite `exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md`, "Addendum to item 42 (06:58 IST, 2026-10-12)", and say the file is not in this tree.
  - `grep -n -F` finds the heading in H at line 360.
  - Its body carries ceiling 4, the founder's two options, the three console lines as they now stand, the 409 text, and the four-state renders owed.
  - The citation now points at a record that says what is claimed.

## 4. The lock record (`a9e3f5363`)
The round-5 note, under "The lock batch, extended", covers everything my §8 asked:
- the renders in four states: confession, reach, neutral, all three;
- the 409 sentence, as text;
- ceiling 4's product question under item 42, in the 06:58 addendum;
- `LateDisposition.tsx:96` excluded, as a separate checker change.

It also keeps TERM-1's lines with item 48's W-1 to W-8 and J6's S1/S3, and `never_sent`/`no_last_inch` with item 42.

## 5. The scanners, Holds.test.tsx and the person-data guard
| run | result |
|---|---|
| `test_readability_floor` | `Ran 4 tests in 0.024s` / `OK` |
| `test_console_design` | `Ran 20 tests in 0.160s` / `OK` |
| `test_console_lexicon` | `Ran 17 tests in 0.508s` / `OK` |
| `test_console_panel_sentences` | `Ran 16 tests in 0.104s` / `OK` |
| `npm … test -- src/console/Holds.test.tsx` (exit 0) | `Test Files  1 passed (1)` / `Tests  40 passed (40)` / `Duration  11.00s` |
| person-data guard over the round-5 added lines | `added lines scanned: 105 \| lines with kinds: 0 \| kinds: {} \| whole-text kinds: []` |

Each scanner ran once, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5084 PYTHONPATH=<export> python3 -P -m unittest …`.

## 6. Close
- **W:** HEAD `a9e3f53636f3c0815b9ae0a668d24699b189927f`; porcelain `!! web/node_modules/`, unchanged.
- **Containers:** `0`.
- **Export:** the export and `tip.tar` are deleted (`rm exit=0`).
- **Left in `<S>/5084/r3/`:** `Holds.tip.tsx`, `r5.diff`, `vitest-holds.log`, `sab-s4.log`.

**Does anything in TERM-1 still wait on the design round before his lock?** Nothing in TERM-1's bytes waits on the design round. What remains is the hand's four-state renders and the founder's own acts: the weekly lock, and his answer to item 42, which decides whether L2's "waits" stands for `never_sent`/`no_last_inch` and what the line should say under the 06:58 addendum's option (2).

## BLOCKING
**None.**

## Advisory
- **A1. The 06:58 addendum's option (2) says "with the DRAFT line saying so", but no line says it.** This is for the hand's batch, not TERM-1's bytes.
  - For a harm correction that names no notice, the panel shows L1, "A harm correction on this card waits for its confession." That is true in content (no confession has ended), but it does not say the card has no exit.
  - The read cannot tell this shape apart from an ordinary unconfessed correction. `CorrectionHold` serves the confession's `notice_id`, not `corrects_notice_id`, and both shapes read `notice_id: None` before a confession exists.
  - If he picks option (2), either the read must carry the shape and the line gain words for it, or the option's text should drop "saying so". Worth one clause in the addendum before he answers.
- **A2. "Until a human ratifies them" names only the exit from triage** (the new triage-side sentence in `_terminal`, the witness module and `dispose_not_campus`).
  - By reading, once ratified, such a card still carries a correction that names no notice, and it meets ceiling 4 again at the terminal gate.
  - That is a precision for the ordinary door, whose finding (5060 r4 A2) this sentence answers; it is not a design defect.

## Could not verify
- **Nothing was rendered in a browser.** The four-state renders are the hand's and are not yet made.
- **DB-backed assertions were read, not run:** the refusal's tail pins in V1/V2 (`264adf030`). Their reds are the maker's.
- **The ratified sheets are walled.** The lines are judged as DRAFT, and they are marked.
- **Doors 5060 and 5061 on round 5** I have not seen.
- **Token cost** was not measured.
- **Walls and slips, disclosed:**
  - No walled path was opened.
  - I read the founder batch's 06:58 addendum (lines 360–362; it is the hand's session file, not walled). The `awk` that printed it also showed the next item (51) and the 07:04 addendum to item 48, which I did not use.
  - The maker reports applying its S4 and tail sabotages in W itself and restoring them; W was clean at my start and close.
  - `npm ci` read 167 packages from the registry.
  - The harness refused nothing. No `cd` in any chain, no `&`, no shell variable named `path`.

SAFE
