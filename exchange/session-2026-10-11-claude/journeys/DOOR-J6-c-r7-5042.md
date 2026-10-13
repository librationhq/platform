*Saved verbatim by the orchestrating hand from door 5042's round-7 SubagentHandback message (DOOR-J6-c round 7: ruling 147 over J6's `dc0adf8ee..96c551829`, read first under §4.8b on the mark; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:30 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5042, round 7: the ruling-147 design door, read first under §4.8b on the mark (`claude/j6-recut3-4956`, `dc0adf8ee..96c551829`)

Worker 5042. Report-only. I built none of this. I wrote nothing in W or H, made no commit, push or git fetch, ran no `gh`, and started no container.

**Verdict: SAFE, nothing blocking.**
- **The mark is right.** "DRAFT, not locked" renders on exactly the states that show an unlocked J6 sentence, and on no state of the seated texted row. I captured 18 states to check this.
- **EM-1's three seated frames are byte-equal** to door 5078's round-3 captures.
- **No J6 word moved in the replay.**
- **One advisory: the comment pair needs one line.**

## Opening, measured

- **Clock** (`date`): started Tue Oct 13 21:24:58 IST 2026, closed 21:28:58 IST.
- **W at the start:**
  - Path `/Users/deepankerseth/Work/.libration-platform-worktrees/j6-recut2-4956`, branch `claude/j6-recut3-4956`, HEAD `96c5518296a07546927ff3a469517e323ac5f622`.
  - `GIT_OPTIONAL_LOCKS=0 git status --porcelain --ignored` printed only `!! web/node_modules/`.
  - 0 containers named 5042. Load 4.34.
- **W at the close:** the same HEAD, the same single line, and 0 containers (pipestatus `0 1`). Load 17.16 at the close; the host was busy.
- **The delta:**
  - `git log dc0adf8ee..96c551829` lists 51 commits.
  - The numstat covers 11 files. It equals the round-8 report's table: `Holds.tsx` 148/14, `Holds.test.tsx` 304/5, the register 506/0, the rest as listed.
- **The export:**
  - `git archive 96c551829 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, extracted under `<scratch>/5042/r7/`. A count of walled names in the tar gave `0`.
  - `npm ci`: `added 167 packages, and audited 168 packages in 3s`, exit 0. This is a registry read, and the brief named it.
  - The export (with its `node_modules`) and the tar are deleted (`rm` exit 0).
  - Left in `<scratch>/5042/r7/`: `capture/` (21 files), `scripts/` and `logs/`.
- **What I read, whole:**
  - The maker's round-7 and round-8 reports.
  - EM-1's round-3 and round-5 maker reports.
  - Door 5078's round-3 report.
  - 5096's `em1.capture.tsx`.
  - `OverlayRow` at the tip (`Holds.tsx:419-560`), and the J6-H10, J6-H11 and J6-H12 cases.
- **Ruling 267** is cited by reference only (`exchange/RULINGS_2026-10-13.md:27`).
- **Walls:** no walled path was opened, and I read no PNG.
- **One slip, disclosed:** I ran `tsc` at a 1-minute load of 11.99 without taking the bounded wait. Its result is below. I did not re-run it, because a second run would only add load on a busy host.

## 1. The mark condition: every state captured

**What I ran.** 5096's own capture script, extended with 15 states of my own (`scripts/j6.capture.tsx`):
- I appended both to a temporary copy of the tip's `Holds.test.tsx` inside my export, never in W.
- I ran it with `-t 'RENDER5096|RENDER5042'`: `Tests  18 passed | 48 skipped (66)`, exit 0.
- Then I deleted the copy.
- Every payload is built from the fixture's own `holds`, `CLEAR`, `TEXTED`, `UNRENDERED`, `SEAT` and `TASK`.
- `scripts/analyse.py` parses each `section.holds` by `.esc` row and counts the marks and J6's sentences in each row.

**The code.** `showsUnlockedJ6Words = !smsOnly && (attemptOpen || renderedLate || !releasable)` (`Holds.tsx:438-439`). Its dated comment (`:428-437`) names exactly the states the captures show. With comments stripped, the whole code difference between round 6's `76468cbbe` and this tip is these two lines: the condition's definition, and the mark gated on it.

**Texted states:**

| State | Marks | Words shown |
|---|---|---|
| texted `engaged`, seat (5096's frame) | **0** | W-1 (seated) |
| texted `engaged`, no seat (5096's frame) | **0** | W-1, W-8 (seated) |
| texted `contact_attempted`, seat (5096's frame) | **0** | W-2 (seated) |
| texted `engaged`, `attempt_open: true` (as the product serves it), seat / no seat | **0 / 0** | W-1 |
| texted `contact_attempted`, `attempt_open: true`, seat / no seat | **0 / 0** | W-2 |

**Web and other-channel states:**

| State | Marks | Words shown |
|---|---|---|
| web `engaged`, young (no attempt open), seat | **1** | S1, its time sentence, WEB_REACH |
| web `engaged`, attempt open, seat / no seat | **1 / 1** | S1, its time sentence, WEB_REACH |
| web `contact_attempted`, attempt open, seat / no seat | **1 / 1** | W-2 on a web row |
| web, rendered late | **1** | S3 |
| `engaged`, neither texted nor unrendered web | **1** | S2 |
| releasable, rendered normally (the incumbent row) | **0** | none of J6's |

**Composed panels and the task row:**

| State | Marks per `.esc` row |
|---|---|
| texted `engaged` + open `handoff_unconfirmed` task | **[0, 1]** (the task row carries R5-1 and R5-2) |
| web `engaged` + open `handoff_unconfirmed` task | **[1, 1]** |
| the task row alone, overlay `handoff_confirmed` | **[1]** |

**The reading:**
- **Every texted state is unmarked.** That holds with and without a seat, at both overlays, with `attempt_open` set or unset, and in the composed panel.
- **Every state that shows an unlocked J6 sentence carries exactly one mark in that row.** The unlocked sentences are S1, S2, S3, WEB_REACH, W-2 on a web row, and the task row's R5-1 and R5-2.
- **The incumbent rendered row carries none.**
- The pins agree: J6-H10 `[0, 1]`, J6-H12 `[1, 1]`, J6-H11 `0`.
- **Two shared word strings.** WEB_REACH's third sentence is word for word W-1's third sentence, and W-2 is reused as is. So two strings of seated words appear under the mark on web rows. That is the safe direction: the frames ruling 267 seated were texted ones, and J6's web context goes to next week's frames.

## 2. EM-1's seated frames, unchanged

My three `RENDER5096` captures at this tip against door 5078's round-3 captures (`<S>/5078/r3/capture/`):

| Frame | Bytes, mine / 5078's | HTML byte-equal | Props byte-equal |
|---|---|---|---|
| engaged, with seat | 1512 / 1512 | **True** | **True** |
| engaged, no seat | 673 / 673 | **True** | **True** |
| contact_attempted, with seat | 2275 / 2275 | **True** | **True** |

`DRAFT` occurs 0 times in each. The `SEATED` pins (S-1, S-2, S-3) and H-1, H-2, J6-H10, J6-H11 and J6-H12 all pass in the whole run (§5).

## 3. The words: none moved in the replay

- **The server files are unchanged.** `git diff --quiet 76468cbbe 96c551829 -- packages/spine/triage/release.py packages/spine/console/holds.py packages/spine/escalation.py` exits 0. The refusal's five sentences (11 / 10 / 15 / 20 / 14) and the young-card refusal are byte-for-byte round 6's.
- **`Holds.tsx` keeps every sentence literal.** Its only code change since round 6 is the condition (§1). No sentence literal changed; the one changed line that carries a quote is inside a JSX comment.
- **As rendered, each J6 sentence matches my earlier tables** (`split()`, from my captures):

| Id | Sentence | Words |
|---|---|---|
| S1 | "The page has not confirmed it showed a better door." | 10 |
| S1, time | "From 2 minutes after this case opened, a named human may record their own attempt here." | 16 |
| WEB_REACH 1 | "This person reported on the web." | 6 |
| WEB_REACH 2 | "This panel shows no way to reach them, and nothing on this console can call, text or write to them." | 20 |
| WEB_REACH 3 | "If you try to reach them by your campus's own means, record here what you tried and what happened." | 19 |
| S2 | "No attempt can be recorded here for this channel." | 9 |
| S3 | "The page showed a better door after the attempt was recorded." | 11 |
| W-2 on web | "A named human recorded an attempt to reach this person." / "A named human confirms the person reached the emergency channel — or records another attempt." | 10 / 15 |
| R5-1 | "escalation · the handoff went unconfirmed past its clock" | 9 |
| R5-2 | "What you did after the handoff went unconfirmed, in your words" | 11 |

## 4. The comment pair

**At `Holds.tsx:527-545`, two blocks sit back to back.**
- **EM-1's struck block** strikes "RULING 147 — a changed operator screen carries his phrase "DRAFT, not locked" once…". It explains the strike: "(struck 2026-10-13, door 5079's A3: this row no longer carries the mark; the dated lines below say why.)". It ends: "his ruling 267 locked W-1 to W-8, the only words this row adds, as rendered, so the row is no longer a draft in any state and carries no mark."
- **J6's block follows at once.** It repeats the same "RULING 147 — …carries his phrase … once" comment, unstruck, and renders the mark.

**Is it misleading?** No person reads it, so it is not a blocking matter. But a developer would be misled.
- On this file, "this row" is all of `OverlayRow`, which does carry the mark on web states. "The only words this row adds" is no longer true now that J6 adds S1, S2, S3 and WEB_REACH.
- A reader sees a rule declared retired and then the same rule live, one line apart.
- The correct explanation is in the condition's own comment (`:428-437`), about 100 lines above.

**It needs one line (A1).**

## 5. Runs (one per shell call)

| Run | Load before (1 min) | Result |
|---|---|---|
| `npm --prefix <export>/web test` | 4.92 | `Test Files  11 passed (11)` / `Tests  388 passed (388)` / `Duration  31.22s`, exit 0. S-1, S-2, S-3, H-1, H-2, J6-H10, J6-H11 and J6-H12 are all `✓` (8 lines). |
| `tsc --noEmit -p <export>/web` (the export's own `node_modules/.bin/tsc`) | **11.99**, above the rule (the slip above) | exit 0, 0 bytes of output |
| The capture run (§1) | 6.05 | `Tests  18 passed \| 48 skipped (66)`, exit 0 |

## BLOCKING

**None.**

## Advisory

- **A1. The comment pair at `Holds.tsx:527-545` reads as a contradiction and needs one dated line in J6's block.**
  - EM-1's struck block says "this row" no longer carries the mark and that W-1 to W-8 are "the only words this row adds". Both are true of the texted branch, and false of `OverlayRow` as composed.
  - Directly below, J6's block restores the struck rule unstruck.
  - **The cure** keeps the register append-only and EM-1's words untouched. Add, inside J6's block, a dated line such as: "(2026-10-13, J6 round 7: the struck lines above speak of the texted row; on a web card this row still adds J6's unlocked words, so the mark returns for those states only — `showsUnlockedJ6Words`, above.)"
  - It is a comment; no person reads it.
- **A2. Two shared word strings render under the mark on web rows, as noted in §1.** WEB_REACH's third sentence matches seated W-1's third sentence word for word, and W-2 is reused as is.
  - The mark is correct for now: the seated frames were texted ones, and J6's web context waits for next week's frames.
  - When he locks J6's words, the lock list should name both strings in their web context, so that the mark can come off them there by his word rather than by inference.

## Could not verify

- **Layout and appearance:** jsdom captures give DOM, not layout. Placement, reflow and contrast of J6's web states are unrendered, and no PNG exists for them.
- **The Python modules:** none were run by me this round. The brief names only the web suite and `tsc`; doors 5040 and 5041 read after me.
- **The no-seat task row:** captured with a seat only. The mark's gate does not read the seat (`t.kind === 'handoff_unconfirmed'`), which I established by reading, not by a capture.
- **The ratified sheets** are walled.

SAFE
