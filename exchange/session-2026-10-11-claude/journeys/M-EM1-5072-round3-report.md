*Saved verbatim by the orchestrating hand from maker 5072's round-3 SubagentHandback message (EM-1's re-cut: ruling 267 takes the DRAFT mark off W-1 to W-8 on `claude/em1-recut-5072`, `a947eb415..4464fef93`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:58 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5072, round 3: ruling 267 takes the DRAFT mark off W-1 to W-8 on `claude/em1-recut-5072`

The mark is off the texted row and every run below is green. The tip is `4464fef935dcaf92911649ddc06a6152adb7739d` (two commits on top of `a947eb415`, nothing pushed). Nothing was fetched, no `gh`, nothing written in H, no agents spawned, worker 5072 throughout.

**Clock** (`date`, IST): started Tue Oct 13 18:37:23 2026, closed 18:57:12.

| | Start | Close |
|---|---|---|
| W HEAD | `a947eb41512b0e1892e9c627da6f20132fcda539` | `4464fef935dcaf92911649ddc06a6152adb7739d` |
| Porcelain | 0 | 0 |
| Containers named 5072 | 0 | 0 (volumes 0) |

I read the three round-2 door reports whole, ruling 267 (`RULINGS_2026-10-13.md:27`), ruling 147 (`RULINGS_2026-09-30.md:174-177`), the `renders-5096/MANIFEST.md`, and `M-EM1-LAND-5117-report.md` (its decision 2 is what this round answers).

## Commits (oldest first)

**1. `21754d229` — web: the texted row's DRAFT mark comes off — W-1 to W-8 seated by the founder's ruling 267 (round 3)**

In `Holds.tsx`:
- **The mark itself:** `{smsOnly && (<p className="exportnote">DRAFT, not locked</p>)}` is removed. It is kept struck in a dated comment where it stood, with its old ponytail ("it goes when he locks or strikes the row") struck beside it.
  - At this tip the texted row adds only W-1 to W-8, so no state of it carries an unlocked sentence, and I did not keep the mark conditional.
  - The confirmation act it also shows at `contact_attempted` uses pre-147 sentences that the web row shows unmarked too.
- **The three `DRAFT — not seated (SR-5; ruling 126)` comments** (W-2/W-1, W-3 to W-7, W-8) are struck and now read "seated by his ruling 267 (2026-10-13), the mark off at this landing".
- **The header's EM-1 note** gains a dated correction line striking "Each is marked 'DRAFT — not seated'" and "shows the mark … once". Nothing earlier is edited.
- No line carrying ⚑ or ⌁ moved.

In `Holds.test.tsx`, the 2 presence pins on the texted row become absence pins; each old line is kept struck:
- **H-1:** `….split('DRAFT, not locked').length - 1).toBe(1)` → `.toBe(0)`.
- **H-2:** `expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)` → `.toHaveLength(0)`, plus an added `expect(container.textContent).not.toContain('DRAFT, not locked')`.
- No Python witness pins this row's mark. `DRAFT_MARK` in `test_verification.py` and `ride_back.py` belongs to the ride-back page.

**Red first** (test change alone, over the marked row), verbatim:
```
× … H-1 at ENGAGED … AssertionError: expected 1 to be +0 // Object.is equality  ❯ src/console/Holds.test.tsx:556:8
× … H-2 at CONTACT_ATTEMPTED … AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1  ❯ src/console/Holds.test.tsx:597:49
Tests  2 failed | 31 passed (33)
```
**Green:** `Tests  33 passed (33)`, and `tsc --noEmit -p web` exit 0 with no output.

**2. `4464fef93` — register: round-3 note under entries 32a, 32b and 32c (+39 −0, append-only).** It records:
- ruling 267, quoted by its line with the option text as selected;
- every mark removed, before → after;
- the grep for any other mark naming W-1 to W-8: none in `packages`, `web`, `verifier`, `tools` or `evals`;
- both changed assertions verbatim, and the red;
- the frames check;
- that ruling 123 is untouched;
- the stale reason string below, named for the hand;
- the doors owed and the revert order.

## Ruling 147's frames
I appended maker 5096's own capture script (`scratchpad/5096/scripts/em1.capture.tsx`) to a temporary copy of this `Holds.test.tsx`, ran it, then deleted the copy (porcelain back to the two tracked edits).

For engaged-with-seat, engaged-no-seat and contact-attempted-with-seat:
- each `section.holds` outerHTML equals 5096's capture at `a947eb415` with `<p class="exportnote">DRAFT, not locked</p>` deleted, byte for byte (`True` ×3);
- the props are equal.

So nothing else a person reads changes.

Each sentence, with its first line in `Holds.tsx` and `wc -w` of the rendered string:

| Sentence | Line | `wc -w` |
|---|---|---|
| W-1 | `:410` | 47 |
| W-2 | `:407` | 25 |
| W-3 | `:452` | 18 |
| W-4 | `:454` | 5 |
| W-5 (as rendered, "recorded by Dean Rivera · reason required · sealed") | `:455` | 9 |
| W-6 | `:456` | 7 |
| W-7 | `:460` | 25 |
| W-8 (as rendered) | `:469` | 14 |

## Runs at the tip `4464fef93` (one per call, each exit 0)

| Run | Result |
|---|---|
| `test_overlay_release` | `Ran 16 tests in 58.004s` / `OK` |
| `test_human_act_actor` | `Ran 10 tests in 23.718s` / `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 29.199s` / `OK` |
| `test_console` | `Ran 54 tests in 25.208s` / `OK` |
| `test_console_lexicon` (`-v`) | `Ran 17 tests in 0.484s` / `OK`, 17 `ok` |
| `test_suite_integrity` | `Ran 6 tests in 42.989s` / `OK` |
| `test_fictional_register` | `Ran 13 tests in 13.603s` / `OK` |
| `npm --prefix web test` | `Test Files 11 passed (11)` / `Tests 373 passed (373)` |
| `tools/archmap.py --check` | byte-equal, exit 0 |
| Person-data guard over the 70 added lines | `[]` |

- **The load:** I ran `test_overlay_release` last, at 18:56:08, after a bounded background wait. The 1-minute load read 14.91 at 18:43, rose to 17.86, and was 9.58 when the wait ended and 8.42 just before the run. The module has 16 tests on this branch, not 33, and took about a minute, not about 19.
- **`test_console_lexicon`: nothing moved.** Its laws read `lexicon.ts`'s event-word map, which this round does not touch: 17 OK before (door 5078 r2) and after.
- **Ruling 123:** journey 1 and `tools/stranger_sources.json` are untouched this round (`git diff --quiet a947eb415 HEAD -- …` exit 0). 32b's condition 1 is now met by door 5079 r2 (`DOOR-EM1-a-r2-5079.md:103`), as the note records.

## Files, round 3 (`a947eb415..4464fef93`: 3 files, +70 −13)

| + | − | sha256/16 | File |
|---|---|---|---|
| 39 | 0 | 61ee8a65b54ec5fb | `exchange/CHECKER_CHANGES.md` |
| 10 | 2 | 0216f08f3f046e98 | `web/src/console/Holds.test.tsx` |
| 21 | 11 | fc8c5354178a5d81 | `web/src/console/Holds.tsx` |

## Doors owed, none run
Ordinary door 5079 (round 3), the ruling-64(b)/123 door 5077 (round 3), and the ruling-147 design door 5078 (round 3).

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/em1-recut-5072 revert 4464fef93 21754d229`

Reverting `21754d229` puts the mark and both presence pins back together.

## Not done, and disclosures
- **One stale reason string, named for the hand and not changed:** `UNRULED_SURFACES["Holds.tsx"]` in `test_console_panel_sentences.py` still says "No sentence sitting has happened since it existed". His lock has now seated eight of that file's sentences. The rest are unruled, so the file rightly stays in the dict, but the reason's words need dating. It is a checker file outside my run list, so I left it.
- **Trailers:** both commits carry `Claude-Session: libration-phase-1-784211` (the brief's value, as in rounds 1–2) and no `Landing-Basis`. The landing must supply the basis.
- **Advisories still standing:** 5078 r2's A2 (J6's `WEB_REACH`, for J6's re-cut) and A3 (only two of the eight texts are pinned whole). Its A4 (W-7's punctuation) is settled by the lock as rendered.
- **Retried calls:** three Bash calls came back "the classifier gave no verdict". I re-ran each once as-is and each succeeded. No call was refused on judgment.
- **Scratch:** only under `<scratchpad>/5072/` (logs, `r3-capture/`). I read 5096's capture and script in its scratch folder; nothing there was written.

