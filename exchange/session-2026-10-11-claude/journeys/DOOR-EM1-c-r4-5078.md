*Saved verbatim by the orchestrating hand from door 5078's round-4 SubagentHandback message (DOOR-EM1-c round 4: ruling 147 over EM-1's `fcbbc7b9f..dc0adf8ee`; the eight pins and the frames); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 21:25 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5078, round 4: the ruling-147 design door over EM-1's `fcbbc7b9f..dc0adf8ee` (`claude/em1-recut-5072`)

**Verdict: SAFE, nothing blocking.** The eight new pins match my captures and the rendered sentences exactly, and J6's new condition never marks the seated row. Worker 5078. Report-only. I wrote nothing in W or H, and every write went under `<S>/5078/r4/`. No fetch, no `gh`, no container. I only read 5096's capture script.

## Opening, measured
- **Clock** (`date`): started Tue Oct 13 21:20:14 IST 2026, closed 21:23:59 IST.
- **W:** HEAD `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2` on `claude/em1-recut-5072`. `GIT_OPTIONAL_LOCKS=0 git status --porcelain --ignored` printed only `!! web/node_modules/` at the start and at the close.
- **Containers named 5078:** `0` at the start and at the close.
- **The delta:**
  - `git diff --stat fcbbc7b9f..dc0adf8ee`: 4 files, 106 insertions, 6 deletions.
  - Five commits: `58f6ba137`, `781d63be7`, `fb897e66d`, `3ebaf99fc`, `dc0adf8ee`.
- **Read:**
  - Round 5's maker report, whole.
  - My round-3 report.
  - J6's round-7 report, whole.
  - The diffs of `Holds.tsx`, `Holds.test.tsx` and `test_console_panel_sentences.py`.
- **Export:** `git archive dc0adf8ee`, excluding the three walled paths. `npm ci` gave `added 167 packages in 1s`, exit 0.

## 1. The pins against my captures, and the frames at the tip
**The pinned strings.** `r4/scripts/seated.py` evaluates the `SEATED` table in `Holds.test.tsx` (single-quoted pieces joined by `+`) and compares each value with my round-3 `r3/sentences/W-n.txt`:

| | Bytes | Equal to my r3 capture |
|---|---|---|
| W-1 | 251 | True |
| W-2 | 151 | True |
| W-3 | 93 | True |
| W-4 | 27 | True |
| W-5 | 52 | True |
| W-6 | 36 | True |
| W-7 | 138 | True |
| W-8 | 76 | True |

- The byte counts equal the maker's.
- The suite's S-1, S-2 and S-3 pass at the tip (§4). Their `toBe`/`toEqual` checks are exact, so each value also equals the rendered sentence. That is a second, independent check on my parse of the TypeScript.

**The frames.**
- I appended 5096's `em1.capture.tsx` to a temporary copy of the tip's `Holds.test.tsx` in my export, then deleted the copy.
- `RENDER5096_OUT=<S>/5078/r4/capture npm --prefix <export>/web test -- src/console/Holds.render5096.test.tsx -t RENDER5096` gave `Tests  3 passed | 36 skipped (39)`, exit 0.
- `cmp` of each against my round-3 captures returned exit 0 six times:
  - `em1-engaged-with-seat`: `.section.html` and `.props.json`;
  - `em1-engaged-no-seat`: `.section.html` and `.props.json`;
  - `em1-contact-attempted-with-seat`: `.section.html` and `.props.json`.
- **The frames did not move; byte-equal ×3 is measured.** `grep -c DRAFT` gives 0 in each.

**The source agrees.** My `codediff.py` strips all comments from `Holds.tsx` at `fcbbc7b9f` and at the tip and diffs the rest: `NO CODE DIFFERENCE`, 453 code lines both sides. This round changed comments only in `Holds.tsx`.

## 2. The selectors, the red and the green
**Each selector reaches the element that renders its sentence.** I read each one against the capture's DOM and my round-3 table of parts:

| Pin | Case | Selector | Element it reaches |
|---|---|---|---|
| W-1 | S-1 | `.esc .escmeta` | the first `.escmeta` in the only `.esc` row: `div.escmeta`, the texted ternary at `engaged` |
| W-3 | S-1 | `label[for="hold-attempt-${CARD}"]` | `label.reasonlabel`, the act's `well` |
| W-4 | S-1 | `btn.childNodes[0]` | the button's first child, its text node "Hold to record your attempt", the `label` prop (before the `<small>`) |
| W-5 | S-1 | `btn.querySelector('small')` | the `small` prop with ReleaseAct's tail |
| W-6 | S-1 | `#weight-attempt-${CARD}` → `b` | `p.wnote > b`, the `lead` |
| W-7 | S-1 | the same `p.wnote` → `.wmeta` | `span.wmeta`, the `meta` |
| W-2 | S-2 | `.esc .escmeta` | at `contact_attempted` |
| W-8 | S-3 | `p.unsigned` (all of them) | `toEqual([W8])`, the only `Unsigned` at `engaged` with no seat |

**The red, reproduced.** In my export I changed `lead="Your attempt is sealed in your name."` to `"…is kept in…"` (`r4/drift-w6.log`):
- H-1 `✓`, H-2 `✓`, **S-1 `×`**, S-2 `✓`, S-3 `✓`.
- `AssertionError: expected 'Your attempt is kept in your name.' to be 'Your attempt is sealed in your name.' // Object.is equality` at `src/console/Holds.test.tsx:641:52`.
- `Tests  1 failed | 35 passed (36)`. The maker's red, line 641 included.

**Then green.** I restored the file; `cmp` with the tip's committed blob from `git show` gave exit 0. The whole suite then passed (§4), S-1 included.

## 3. My A4 and A2
**A4 (precision of the reason string): unchanged.**
- This round's only change to `UNRULED_SURFACES["Holds.tsx"]` adds the docket pointer: "(the docket is recorded in the hand's state notes, exchange/session-2026-10-11-claude/STATE-2026-10-11.md, which land with the session's records)".
- "its two `escmeta` sentences" stands as it was. It is still wording only and not untrue.
- **One new fact about the pointer.** The last-fetched `origin/main` (`659efeedd`) carries `STATE-2026-10-11.md`, but `git grep -c PANEL-SITTING-1 origin/main -- …STATE-2026-10-11.md` finds 0 (exit 1). H's working copy records it at `:1591` and `:1632`. So the citation resolves on main only once that later state copy lands, which is what the string says ("which land"). See A2.

**A2 (J6's mark condition): settled on `claude/j6-recut2-4956` at `12496217a`.** Its merge-base with EM-1 is `fcbbc7b9f`; I read it from `git show`.
- `showsUnlockedJ6Words = !smsOnly && (attemptOpen || renderedLate || !releasable)` gates the overlay row's only mark. The attempt act stays on `attemptable`.
- **The seated row stays unmarked in every state.** On a wholly texted card `smsOnly` is true, so the conjunction is false at `engaged` and at `contact_attempted`, with a seat or without, whatever the other three flags read. The texted branch renders only W-1/W-2 (W-2 through the identical `ATTEMPT_RECORDED` constant) and the attempt act's W-3 to W-8.
- **Each non-texted state is marked exactly when it shows an unlocked J6 word:**

| State (not texted) | Words shown | Marked? |
|---|---|---|
| `contact_attempted` + `renderedLate` | J6's S3 | yes |
| `contact_attempted` + `attemptOpen` | W-2 reused on a web row (a new context; ruling 267 sends J6's sentences to next week's frames) | yes |
| `engaged`, page unrendered | S1 + `WEB_REACH` | yes |
| `engaged`, other | "No attempt can be recorded here for this channel." | yes |
| plain `contact_attempted` | the incumbent "the deflection was rendered — …" (pre-147) | no |

- J6's `TaskRow` keeps its own mark for a `handoff_unconfirmed` task (`:751`). It sits on a separate card and marks J6's unlocked kicker, not the seated row.
- **Not my reading alone:** J6's report records each term biting, and dropping `!smsOnly` reds H-1, H-2 and J6-H10. I did not re-run those; J6's doors judge them.

## 4. Runs (one per shell call; the 1-minute load read before each)
| Run | Load before | Result |
|---|---|---|
| `npm --prefix <export>/web test` | 5.35 | `Test Files  11 passed (11)` / `Tests  376 passed (376)` / `Duration  30.66s`, exit 0. H-1, H-2, S-1, S-2 and S-3 all `✓`. |
| `tsc --noEmit -p <export>/web` (the export's `node_modules/.bin/tsc`) | 4.77 | exit 0, no output |

The two runs inside §1–§2 (the capture run and the W-6 drift run) had load readings of 6.73 and 5.11 beforehand. No reading exceeded 10, so no wait was needed.

## BLOCKING
**None.**

## Advisory
- **A1. J6 is cut on `fcbbc7b9f`, not on EM-1's current tip `dc0adf8ee`.** Its next rebase meets two things:
  - this round's struck ruling-147 comment in `OverlayRow`. J6 carries the unstruck form at `:527-528` and repeats it above its own mark at `:537-538`;
  - the new S-1 to S-3 cases at the foot of the texted `describe` block, where J6 also adds tests.
  - This is mechanical and J6's to do. The state notes' 21:08 entry already plans "J6 then rebases once more (round 8)". The S-pins should pass unchanged on J6, because its texted row renders the same bytes.
- **A2. The reason string's docket pointer resolves on main only after the state notes land again.**
  - As last fetched, `origin/main`'s `STATE-2026-10-11.md` (from #326) does not contain `PANEL-SITTING-1`.
  - The string's "which land with the session's records" is a promise about a future records landing. Keep EM-1's landing after that one, or after RULINGS-1, which my round-3 A3 already requires.
  - I did not fetch, so main may have moved.
- **A3. My round-3 A4 stands as wording only.** "its two `escmeta` sentences" are two texts of four and two sentences; W-5 and W-8 render with incumbent parts. Not untrue.

## Could not verify
- **Current `origin/main`:** nothing was fetched.
- **J6's reds and bites:** I read J6's gate from the bytes and did not run J6's suite. J6's own doors (5040, 5041, 5042) judge it.
- **The 14 frames:** I did not open the PNGs in `renders-5096/shots/`. My captures are jsdom DOM, not layout.
- **The ratified sheets:** `sheets/` is walled.
- **Doors 5077 and 5079:** their round-4 readings run in parallel, and I have not seen them.
- **Walls:** no walled path was opened, and the export excluded all three. The harness refused nothing.
- **Left in `<S>/5078/r4/`:** `capture/` (6 files), `capture.log`, `drift-w6.log`, `vitest-whole.log`, `scripts/seated.py`, `Holds.fcbb.tsx`, `Holds.r4.pristine.tsx`, `Holds.dc0a.blob.tsx`, `Holds.j6recut2.tsx`.
- **Deleted:** the export and `tip.tar` (`rm` exit 0).

SAFE
