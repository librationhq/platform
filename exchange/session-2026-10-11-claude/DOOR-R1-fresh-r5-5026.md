*Saved verbatim by the orchestrating hand from door 5026's round-5 SubagentHandback message (DOOR-R1-fresh round 5 under §4.8b and ruling 275 over R-1's cure5 texts and window, its verdict extended to the cure5b window at sha256 347004edfa154979… by the one-line equivalence it measured; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:49 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5026, round 5 (§4.8b, ruling 275): the cure5 of R-1's fifth cut

**Who checked.** Door 5026, rounds 1–4 before this one. Round 4 was SAFE on cure3. Cure4 was never doored, so I read cure5 against cure3.

How I worked:
- Read-only: nothing edited, committed, pushed or fetched; no `gh` write; no shims.
- My only network reads were the window's `ls-remote` and `gh pr list` in dry run, plus one `gh pr list` and one `git ls-remote` by hand.
- The window ran only with `DRY_RUN=1` and `TMPDIR=<S>/5026/r5/tmp`, which was empty afterwards.
- No `cd` in any command chain. The walled paths are named, never opened.
- I wrote only under `<S>/5026/r5/`: filled, unfilled and tampered message copies, the dry-run outputs and the trailer parse.
- Model served: `claude-opus-5-5`, per the harness's system text. The effort setting is not visible to me.
- Clock: start 17:42:05, last read 17:47:45 IST on 2026-10-13 (`date`).

## Measured opening
- **The cure5 files** (lines · bytes · sha256/16), all equal to the brief:
  - message `34 15831 c3f12a49683299a4`, with exactly one `__BASE_SHA__` and one `__RULINGS_SHA__`
  - log entry `6 4188 7ce9432d80289909`
  - banner `1 2550 44c4ffd62153b380`
  - window `91 12880 ab5ebdaee8478cdb`; full sha `ab5ebdae…d319c`
  - sentence table: 75 rows
- **The earlier cures (cure3, cure4) are untouched.**
- **The package clone** is at `659efeedd`: 11 A, 0 ignored, `fix_plan.md` `bf531433…`, log `244825e2…`.
- **The probe clone** is at `637b897cf`, parent `659efeedd`. That commit adds only the rulings file, whose bytes hash `d6962e99…`. It holds 11 A.
- **The remote's main** (`git ls-remote`, 17:46) is `659efeedd`. **Open PRs:** none.
- **Changed since the brief.** The rulings file is no longer the frozen bytes the brief names; see A1.
  - H's HEAD is now `e30ee3934`: "RULINGS-1's package built; the continuation word withheld from the rulings file under ruling 241; two re-pins dispatched".
  - H's rulings file is now 59 lines, `b3483eb55ae9513cf8077e3872cb59d85dd1a16c905d76d624583ed61642af36`: the batch-5 header changed and a dated note of 17:44 IST was added.
  - RULINGS-1's package clone (`<S>/rulings1-land/clone`) carries `b3483eb5…`.
  - The rulings 259–277 are still at lines 7–53 in both versions; batch headers sit at 5, 15, 25, 35, 47; ruling 272 is at 39 and ruling 275 at 49.

## 1. Rule 36 over R-1: satisfied
Rule 36 (`exchange/STANDING_AUTHORITY.md:143`–`146`, byte-equal to main's copy) requires a cited ruling to come from "a rulings file present at or before the landing's base", and says "A landing that records a ruling cites only prior rulings."

**Every ruling the three texts cite satisfies it.** My enumeration of ruling citations:
- **Rulings 237 and 241** come from `RULINGS_2026-10-11.md`, on main since #326 and an ancestor of any R-1 base. The window checks lines 13 and 29.
- **Ruling 259 (class 1), ruling 272, ruling 275, and "259 to 270" / "259 to 277"** come from `RULINGS_2026-10-13.md`. Under ruling 275 that file lands first, in RULINGS-1. The window's line 49 refuses unless:
  - `RULINGS_SHA` is an ancestor of HEAD;
  - the file is added at that commit at the pinned bytes;
  - the file is absent at its parent;
  - the file is unchanged at HEAD.
  So the file is present at or before R-1's base, or nothing is written.
- **R-1 cites only prior rulings.** If one counts the release record it carries as recording a ruling, every ruling R-1 cites still predates it.
- **The basis.** The trailer's basis is his continuation command, which exists only in the session; the message says so. Its two operative clauses are recorded in his selected option text of ruling 241 (`RULINGS_2026-10-11.md:29`), which predates R-1.

## 2. The cure5 edits (against cure3): true under the new order
**Line 22.**
- Cure4's narrowing ("the two lines that carry his selected option's label…") and "The hand put its reading" cure my round-4 A1.
- "259 to 270 at this cut" is true of the 02:58:25 freeze.
- "the file, with rulings 259 to 277 in five batches, landed on main first, at __RULINGS_SHA__, under his ruling 275 at its line 49" counts true by `grep`. The window fills and checks it: line 33 requires the sentence exactly once, and line 49 checks the commit.
- One nit (A2): "answer other items". Ruling 272 answers item 35's road question, the same batch item that carried the ruling-241 question.

**Line 24.**
- "a file not on main" is dropped where the rulings file is meant; that is right under the guard.
- `:7` and `:39, batch 4` resolve.
- "(line 1239, not on main)" stays; it names the state notes, which are still not on main.
- The exceptions clause now adds "his rulings 272 and 275" and "the rulings file's landing on main is read from main itself". That covers every new post-freeze fact.

**The banner and entry.**
- "that file, with rulings 259 to 277 in five batches, landed on main first under his ruling 275 at its line 49" is honest in form. It is a fact about the base, written into `fix_plan.md` and the log only by a window that refuses unless the file was added at an ancestor of HEAD at the pinned bytes. It is the same form as "R-2 … landed first", and it is not door 4844's round-1 B2 class.
- The MB-1 anchor is gone.
- A reader of `fix_plan.md` needs no sha: `exchange/RULINGS_2026-10-13.md:39` and `:49` resolve on main at R-1's commit, the commit message names the sha, and `git log -- <file>` finds it.

**Quotations and scans.**
- 31 quoted fragments, all verbatim by count against door 4841's labelled copy, door 4844's report, my four reports, the frozen state notes and both rulings files. A 32nd is a command shape.
- Door 4960's span-list classes hit only message lines 22, 32 and 33.

## 3. The window (cure5)
Against cure3, `diff` shows lines 5, 13–14, 24, 30–36, 49, 52, 67 and 72.

- **Inputs.** The second input is `RULINGS_SHA`, required and checked as 9 hex. Line 33 requires each filled sentence exactly once.
- **Pins.** The three pins equal what I measured. The message pin is `c3f12a49…271f`, computed after two literal `sed -e` mappings that put both placeholders back.
- **The inverted guard on line 49 is correct.** On a squash merge the commit on main adds the file, and its first parent lacks it; a merge commit's first parent lacks it too. A later append to the file before R-1 makes the window refuse, as it should, since the texts state the file's contents. The maker's absent-at-parent condition is right.
- **Unchanged:** 91 lines; line 60 `python3 -I -`; `bash -n` OK. The self-check against the third cut's window still gives exactly its named hunks.

**The probe window** (`dryrun-cure5/probe-window-r1-5.cure5.sh`, `d44d39d2…`). `diff` against the real window: lines 20–21 only. The origin check becomes `true`, and `ls-remote` is replaced by a HEAD check.
- That stub is legitimate. The stand-in commit cannot be on the remote.
- The two stubbed lines ran for real on the package clone in my dry run and passed (origin is GitHub, remote main is `659efeedd`).
- The stub sits inside the named hunk `8,14c11,21`, so the probe still passes the self-check. That is a second demonstration that the self-check constrains only structure; the window's sha is what binds.

## 4. Dry runs and controls
**Package clone at `659efeedd`, real window.** Command: `EXPECT_BASE=659efeedd RULINGS_SHA=659efeedd LANDMSG=<S>/5026/r5/msg-filled-659efeedd.txt DRY_RUN=1 … bash free-tree-window-r1-5.cure5.sh <S>/r1-5/clone`. Exit 1, as required:
```
hits 66; unlisted 0
REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 659efeedd at the pinned bytes, unchanged at HEAD)
```

**Probe clone, `EXPECT_BASE=637b897cf RULINGS_SHA=637b897cf`.** My filled copy is byte-equal to the maker's. Exit 0:
```
hits 66; unlisted 0
DRY RUN — nothing written. Would insert 35 banner lines + 1 blank (+36 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI
  first: > **⟢ 2026-10-11 · THE CODEX CLOSEOUT AND THE THREE SETTLED ANSWERS JOIN
  last:  > Q93, is planned to follow; it has not yet been gated.
  longest line 78 chars
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-11 — records landing: the Codex closeout and the three settled answers join mai
DRY RUN — every refusal passed; the window was not opened
```

**Controls on the probe,** all exit 1:
- K1, `__RULINGS_SHA__` left → `REFUSE: placeholder left`
- K2, `__BASE_SHA__` left → `REFUSE: placeholder left`
- K3, tampered word → `REFUSE: the message differs from the pinned bytes beyond its two filled shas`
- K4, `EXPECT_BASE=659efeedd` → `REFUSE: HEAD 637b897cf != 659efeedd`
- K5, `RULINGS_SHA=659efeedd` (a commit that lacks the file) → `hits 66; unlisted 0`, then the guard's REFUSE
- K6, the content pin `d6962e99` changed to `e6962e99`, piped → `hits 66; unlisted 0`, then the guard's REFUSE

**Afterwards both clones were untouched:** 11 A each, 0 ignored, the same shas and the same mtimes (package 12:30:02 / 02:57:13 / index 12:30:10; probe 17:38:02 / 17:38:02 / 17:38:38).

**Checker, trailers, scans.**
- `python3 -I <clone>/evals/check_landing.py --message land-msg-r1-5.cure5.txt` → exit 0; a filled copy → exit 0. I did not print the value.
- `git interpret-trailers --parse` → exactly three; the blank line and trailer block are byte-identical to r1-3's.
- Person-data with main's `pii.py`: banner `[]`, entry `[]`, message `[(34, ['email'])]`, the trailer only.
- Banner wrap: 35 lines, longest 78. Entry: 6 lines.
- **The re-mapped table rows** (B10b, M16b, M30, M30h, L4, L4b) all resolve: rulings lines 5, 15, 25, 35, 47, 7–53, 39 and 49; window lines 33 and 49; my round-2 report line 142; my round-4 report lines 108–110.

## BLOCKING

**None.** This verdict covers cure5's three texts and its window as the brief names them.

## Advisory

- **A1. The rulings file moved after the brief's freeze; cure5's window cannot be the one that runs.**
  - At 17:44 the hand changed `exchange/RULINGS_2026-10-13.md` to 59 lines, `b3483eb5…` (commit `e30ee3934`). RULINGS-1's package carries those bytes.
  - Cure5's window pins `d6962e99…`, so it would refuse against RULINGS-1 as built. That is the safe direction.
  - The texts hold for both versions: lines 7, 39 and 49, five batches, rulings 259–277.
  - A maker wrote `free-tree-window-r1-5.cure5b.sh` and its table and probe at 17:45–17:46, while this door was reading; the brief said the maker was idle.
  - Measured at 17:47:45, cure5b (`347004edfa154979a22d1dced5d890f99dcde71c968da565d16236a55fb7bd4b`, mtime 17:45:22) is cure5 with only the content pin swapped from `d6962e99…` to `b3483eb5…`. A `diff` against cure5 with that swap is empty.
  - My judgment extends to cure5b at exactly that sha, by that equivalence. I did not drive it.
  - If the window that runs is not `347004ed…`, its difference needs a door.
- **A2. In line 22, "answer other items" is slightly loose.**
  - Ruling 272 answers item 35's road question. "answer other questions" is exact.
- **A3. Round 4 is not accounted for in the texts.**
  - My round 4 was SAFE on cure3. Its A1 was applied (cure4's line 22). Its A2 is moot, since the anchor was dropped. Its A3 was not taken, by the hand's decision. Its A4 is the hand's.
  - §4.8b asks that a lesser finding not applied be said, with the reason.
  - The texts still name round 3 as the signing round, while these bytes are read in round 5.
- **A4. Carried over.**
  - Check the window's sha immediately before the run.
  - The freeze is dated 02:58:25.

## Could not verify
- **A dry run of cure5b, and its probe.** I did not drive them; the files were being written during my review.
- **RULINGS-1's own landing.** I did not read its texts and it has not run.
- **A real run of the window, and the gate.** Neither has run.
- **The founder's continuation command.** It exists only in the session.
- **That the Codex session wrote the Q92 R2 packet.**

SAFE
