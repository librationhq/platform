*Saved verbatim by the orchestrating hand from door 5026's second round-5 SubagentHandback message (DOOR-R1-fresh round 5 continued: the cure5 texts with the cure5b window driven on the new probe clone; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:51 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The first round-5 report, `DOOR-R1-fresh-r5-5026.md`, extended its verdict to cure5b by equivalence; this one drives it.*

# DOOR 5026, round 5 (§4.8b): R-1's cure5 texts with the cure5b window

**Who checked.** Door 5026, rounds 1–4 before this one.

How I worked:
- Read-only: nothing edited, committed, pushed or fetched; no `gh` write; no shims.
- Every window ran with `DRY_RUN=1` and `TMPDIR=<S>/5026/r5/tmp`, which was empty afterwards.
- No `cd` in any command chain. The walled paths are named, never opened.
- I wrote only under `<S>/5026/r5/`: filled and control copies of the message, and the dry-run outputs.
- Model served: `claude-opus-5-5`, per the harness's system text. The effort setting is not visible to me.
- Clock: 17:42:05 to 17:50:11 IST on 2026-10-13 (`date`).

## Measured opening, and the change during my read
- **The rulings file moved under me.** At 17:42 it was 57 lines, `d6962e99…`. At 17:44 the hand changed it, and H's HEAD is now `e30ee3934`.
  - It is now 59 lines, `b3483eb55ae9513cf8077e3872cb59d85dd1a16c905d76d624583ed61642af36`.
  - Ruling 259 is at line 7, ruling 272 at 39 and ruling 275 at 49. Batches start at lines 5, 15, 25, 35 and 47; the rulings run 259–277 (19); the dated notes are at 57 and 59.
  - RULINGS-1's package clone (`<S>/rulings1-land/clone`) carries the file at `b3483eb5…` (measured).
- **The three texts are unchanged:** message `c3f12a49…271f`, entry `7ce9432d…6608`, banner `44c4ffd6…68ca`.
- **The cure5b window** is `347004edfa154979a22d1dced5d890f99dcde71c968da565d16236a55fb7bd4b`, 91 lines.
  - `diff` against cure5 shows `49c49` only.
  - It equals cure5 with the content pin swapped `d6962e99…` → `b3483eb5…`; cure5 with that swap is byte-identical to it.
- **The package clone:** `659efeedd`, 11 A, 0 ignored.
- **The new probe** `clone-cure5b-probe`: stand-in commit `07c61e246`, parent `659efeedd`, adding only the rulings file at `b3483eb5…`; 11 A. The old probe is gone.
- **Open pull requests:** 0.

## 1. Rule 36 over R-1: satisfied under ruling 275's order
Rule 36 (`exchange/STANDING_AUTHORITY.md:143`–`146`, the same on main) says a ruling is citable only from "a rulings file present at or before the landing's base". It also says "A landing that **records** a ruling cites only **prior** rulings".

- **Rulings 237 and 241** come from `RULINGS_2026-10-11.md`, on main since #326.
- **Rulings 259 (class 1), 272, 275 and the ranges "259 to 270" / "259 to 277"** come from `RULINGS_2026-10-13.md`. The window's line 49 refuses unless that file was added at `RULINGS_SHA`, an ancestor of R-1's base, at the pinned bytes, and is unchanged at HEAD.
- **So every ruling citation in the three texts cites a file present before R-1's base.**
- **R-1 records no ruling.** It cites them. Even if its release record is read as recording the Q92/Q93/Q94 selections, every ruling it cites is prior.
- **The basis.** The trailer rests on his continuation command. Its two operative clauses are recorded in ruling 241's selected option text at `RULINGS_2026-10-11.md:29`, on main since #326.

**Plainly, as door 5113 asked:** with RULINGS-1 on main first, R-1 satisfies rule 36.

## 2. The cure5 edits
I read cure5 against cure3, the last bytes I had read; cure4 was never doored.
- **Line 22.**
  - "259 to 270 at this cut" is true of the 02:58:25 freeze.
  - "the file, with rulings 259 to 277 in five batches, landed on main first, at __RULINGS_SHA__, under his ruling 275 at its line 49" is true of the frozen bytes. The window fills that sha and checks it.
  - My round-4 A1 is applied: "the two lines that carry his selected option's label…" and "The hand put its reading".
- **Line 24.**
  - The `:7` and `:39` citations lose "not on main" correctly.
  - "(line 1239, not on main)" stays, correctly; it points at the state notes.
  - The exceptions clause now includes ruling 275 and "the rulings file's landing on main is read from main itself".
- **Banner and entry.** The MB-1 anchor is gone, and "landed on main first under his ruling 275 at its line 49" replaces it.
- **"Landed on main first" is honest.** These texts reach `fix_plan.md`, the log and the commit only through a window that refuses unless the file was added at an ancestor of the base, absent at that commit's parent, at the pinned bytes, and unchanged at HEAD. It is the same form as "R-2 … landed first".
- **No text claims a run that has not happened.** Every fact the window cannot check is dated to the freeze or names its file.
- **`fix_plan.md` needs no sha.** `exchange/RULINGS_2026-10-13.md:39` and `:49` resolve on main at R-1's commit, and the same commit's message names `RULINGS_SHA`.

## 3. The window (cure5b)
- **The second input.** `RULINGS_SHA` must be 9 hex (line 13).
- **Line 33** requires "This landing's base is main at $EXPECT_BASE." and "landed on main first, at $RULINGS_SHA, under his ruling 275" exactly once each.
- **The message pin.** It is computed after two `sed -e` expressions map both fills back. My own fill, mapped back, hashes `c3f12a49…271f`, equal to the pin. The banner and entry pins equal their shas.
- **The inverted guard on line 49** is correct, and correct for a squash merge: the squash commit's single parent is the previous main, so the file is absent at `RULINGS_SHA^`. For a two-parent merge, `^` is the first parent, also right.
  - Its four tests: `merge-base --is-ancestor`; the file at `RULINGS_SHA` at the pinned bytes; absent at `RULINGS_SHA^`; at the pinned bytes at HEAD.
  - A failing test, including an unknown sha, falls through to `REFUSE`.
- **Unchanged:** the self-check against the third cut's window gives its named hunks; `python3 -I -` stays; `bash -n` exits 0.
- **The usage line** still names cure5's file (A3).

## 4. Dry runs and controls
**The real cure5b window on the package clone at `659efeedd`** (both fills `659efeedd`). Exit 1, as it should be: it passed the origin, `ls-remote`, open-PR, pin, staged-payload and R-2 checks, then refused at line 49:
```
hits 66; unlisted 0
REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 659efeedd at the pinned bytes, unchanged at HEAD)
```

**The probe window.** `diff` against cure5b shows lines 20–21 only. The origin check becomes `true`, and `ls-remote` becomes a HEAD check that repeats line 19. Both are network checks that a local stand-in commit cannot meet, and the real lines 20–21 passed in the run above. Between the two runs, every check was driven.

**The probe** (`EXPECT_BASE=07c61e246 RULINGS_SHA=07c61e246`, my fill). Exit 0:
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
- Base placeholder left → `REFUSE: placeholder left`
- Rulings placeholder left → `REFUSE: placeholder left`
- Tampered word ("more broadly than he granted it" → "as he granted it") → `REFUSE: the message differs from the pinned bytes beyond its two filled shas`
- Wrong base `659efeedd` → `REFUSE: HEAD 07c61e246 != 659efeedd`
- The old content pin `d6962e99…` planted (piped) → `hits 66; unlisted 0`, then `REFUSE: … (added at 07c61e246 at the pinned bytes, unchanged at HEAD)`
- `RULINGS_SHA=659efeedd`, a commit that does not add the file → `REFUSE: … (added at 659efeedd …)`

Afterwards both clones were untouched: the same 11 A and HEADs, the same `fix_plan.md` and log shas and mtimes, `.git/index` mtimes 12:30:10 and 17:46:14. Earlier I also drove the cure5 window and the old probe (`637b897cf`): the same refusal at `659efeedd`, the same passing dry run, and its controls all refused.

**Checker, trailers, scans.**
- `python3 -I <clone>/evals/check_landing.py --message land-msg-r1-5.cure5.txt` → exit 0, and a filled copy → exit 0. I did not print the value.
- `git interpret-trailers --parse` exit 0, exactly three: Landing-Basis, Claude-Session, Co-Authored-By. The block is identical to r1-3's.
- Person-data: banner `[]`, entry `[]`, message `[(34, ['email'])]`, the attribution trailer.
- Span-list classes: message lines 22, 32 and 33 only.
- Quotations: 31 fragments, all verbatim by count against door 4841's labelled copy, door 4844's report, my four reports, the frozen state notes and both rulings files. A 32nd is a command shape.
- Shapes: banner wrap 35 lines, longest 78; entry 6 lines.
- Sentence table `cure5b` (`7e75c422…`, 75 rows): the six re-mapped rows (B10b, M16b, M30, M30h, L4, L4b) resolve. Their pin cells now cite `b3483eb5…`; the old sha survives only in the key's "was" sentence. Ruling lines 7–53, batches 5/15/25/35/47 and my round-4 lines 108–110 all resolve.

## BLOCKING

**None.**

## Advisory

- **A1. Line 22's "answer other items" is loose for ruling 272.**
  - Ruling 272 answers item 35's road question, and item 35 also carries the ruling-241 question.
  - It is true in substance: none of rulings 259–277 answers the 241 reading. "Answer other questions" would be exact.
- **A2. The accounting stops at round 3.**
  - My round 4 (SAFE on cure3) is not mentioned. Its A1 was applied in line 22; its A2 became moot when the MB-1 anchor was dropped; its A3 was not taken, by the hand's decision; its A4 is the hand's. §4.8b asks that lesser findings not applied be said, with the reason.
  - The banner and entry say round 3 "signed the cure", but the texts that land are cure5's, read in this round.
- **A3. The cure5b usage line (line 5) still says `bash free-tree-window-r1-5.cure5.sh`.**
  - A hand that copies it runs cure5's window, which now refuses at line 49 on the stale pin. That fails safe, but the run must be cure5b, by its sha `347004ed…4bd4b`.
- **A4. The rulings file moved after the brief called it frozen** (`d6962e99…` → `b3483eb5…` at 17:44).
  - Any further change before RULINGS-1 lands, including another dated note, makes this window refuse and needs a re-pin. The guard is the protection.
- **A5. The probe's stub sits inside a named self-check hunk, so the probe copy passes the self-check.**
  - This shows round-3 A3 again: only the window's sha binds its bytes.
- **A6. The cure5b table's key reads "CURE5b (17:4x IST)".**
  - That is a clock by estimate (the §8.8 E-11 class). `date` gives the minute.

## Could not verify
- **A real run of the window, and the gate.** Neither has run; I ran only dry runs.
- **RULINGS-1's landing and its sha.** It does not exist yet.
- **The founder's continuation command.** It exists only in the session.
- **His rulings beyond the hand's record of them.**
- **That `cut/` equals the live files at 02:58:25.**
- **That the Codex session wrote the Q92 R2 packet.**

SAFE
