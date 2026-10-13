*Saved verbatim by the orchestrating hand from door 5079's round-5 SubagentHandback message (DOOR-EM1-a round 5: ruling 123's first condition on EM-1's landing — the merged journey 1 signed at `02df1781…` on the stand-in; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:22 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. This file is EM-1's window's `DOOR_5079_R5` input and is carried.*

# DOOR 5079, round 5: ruling 123's first condition on EM-1's landing (journey 1's merged bytes)

## Opening, measured
- **Who I am.** Door 5079, worker 5079. Report-only. I built none of the landing package, the resolver or the stand-in. I spawned no agents.
- **What I did not do.** No fetch, no `gh`, nothing written in H or W, and nothing run inside the maker's clones: I cloned `stand-b.git` into my own folder and worked there.
- **Paths.** `<S>` is the session scratchpad; my writes are under `<S>/5079/r5/`. W is EM-1's re-cut worktree.
- **Clock** (`date`, IST): started Tue Oct 13 22:11:20; closed 22:21:31.
- **State at start:**
  - W HEAD `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2`; porcelain, ignored entries included, `!! web/node_modules/` only.
  - Containers named 5079: 0. Load 4.59.
- **Read whole:**
  - the maker's round-6 report (decisions 1 and 2 first);
  - `resolve_5072.py` (`<S>/5072/land/`, copied to my folder, sha256 `044edc4f490addcd`);
  - the landing note `register-note-em1-landing.md` (copied, sha256 `e9028dbbcb52fff5`);
  - the dry run (b) output.

## 1. The resolver, and my own run of it
- **What it does.** It resolves exactly five conflicted files with exact-text checks, and anything else refuses.
  - The register: HEAD's whole, then the tip's addition whole, then the pinned note.
  - The map: regenerated, keeping every route row.
  - `console_api.py`: three hunks, each matched against both sides' exact text, with no word dropped (a token-subset check).
  - Journey 1: each bullet from the side that moved it. A bullet moved on both sides, or on neither, refuses. It then requires the result to equal HEAD's file with only the distress bullet replaced.
  - The contract: base, HEAD and tip digests must each differ and each match its side's file; `check_source` must REFUSE with HEAD's contract and PASS after the re-bind; only journey 1's digest may move.
- **My run of it.**
  - Cloned `stand-b.git` (`--no-hardlinks`) to `<S>/5079/r5/merge`. HEAD is `e7cbf35a3`. It differs from `d28928c9f` only by `exchange/RULINGS_2026-10-13.md`, whose sha256 `475970897b525c61` equals H's file. The merge base with `dc0adf8ee` is `a2eed0dfb`, and the tip's tree is W's.
  - Ran `git -c merge.conflictStyle=merge merge --no-ff --no-commit dc0adf8ee`. The conflicts are exactly the five files: `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `packages/spine/api/console_api.py`, `packages/spine/tests/test_journey_1_member_reports.py`, `tools/stranger_sources.json`.
  - Ran my copy of the resolver: exit 0. Its printed lines match the dry run's: the register 1351 + 228 lines plus the 15-line note; the map hunks; the three `console_api.py` hunks; journey 1's three bullets; the contract's REFUSED then PASS.
- **Its three written files equal the window's pins:**
  - `console_api.py` `bf35755626c1f0e13c271298bd4cbe84229ea538d0c5d2805bbce51ca696e64b`;
  - journey 1 `02df1781d732a02254e0384c3419658a7d731f45affdeb556b1857858f7368d9`;
  - `tools/stranger_sources.json` `18f1d559c6954987d292933b9fdfdc4e74bd894b3781c7c64203215729426ad3`.
- No conflict marker remains in the five files.

## 2. The merged journey 1, my own three-way read
- **The three sides** (sha256):
  - base `a2eed0dfb` `65c7ab56d8c6ad36…`;
  - main, the appeals' side `e7cbf35a3`, `754072608c3c362d…`;
  - EM-1 `dc0adf8ee`, `c3284e34e4405d06…`.
- **My merge (`merge3.py`)** is a line-level three-way merge from git's own `-U0` hunks of each side against the base. It refuses any overlap and applies every hunk of both sides.
  - Main has 40 hunks; EM-1 has 1 (base lines 92–101 → 21 lines). Overlaps: 0.
  - Two adjacent pairs: main's base 90–91 (the J-1.appeals bullet) next to EM-1's 92–101 (J-1.distress), and EM-1's 92–101 next to main's 102–103 (J-1.interrupted's cure). Base lines 90–103 are exactly those three bullets.
  - So each bullet moved on one side only: appeals and interrupted on main's, distress on EM-1's. None moved on both.
  - **My merge's sha256 is `02df1781d732a02254e0384c3419658a7d731f45affdeb556b1857858f7368d9`, and `cmp` with the resolver's output gives exit 0.**
- **No line of either side lost:**
  - merged vs main: one hunk (main's `:126-135` → 21 lines), whose `-`/`+` lines equal EM-1's own change over the base (`diff` exit 0);
  - merged vs EM-1: its `-`/`+` lines equal main's whole change over the base (489 changed lines, `diff` exit 0).
- **The code is identical.** Syntax tree with docstrings neutralised: merged equals main, `True`. `assert*` calls 123 on main and 123 merged (EM-1's file had 96). EM-1 moves no assertion.
- **The corrected distress bullet, re-read on the merged product:**
  - The movers of an overlay past `engaged` are still only `app.py:546-548`, the web render (which refuses every non-web report at `app.py:488`), and `release.py:172-174`, the attempt. The handoff moves only from `contact_attempted` (`release.py:65-67`).
  - The appeals add `appeal.py:393-395`, a CAS from `none` to `engaged`. That moves a card into `engaged`, not past it.
  - ③'s card is still asserted `("received", "engaged")` (`:637`). The journey's only mention of the attempt route is the docstring (`:142`).
  - The re-binding the bullet's last sentence names is the one this landing makes.

## 3. `console_api.py`'s merged router docstring
- `^@router.post(` lines: base 29, main 30, EM-1 30, **merged 31**.
- **The count sentence** (`:111`) reads "~~THIRTY~~ THIRTY-ONE (the measured count below)". **The measurement sentence** (`:121-123`) keeps both THIRTY sentences struck — ruling 252's (maker 4976) and EM-1's (maker 4788) — beside "THIRTY-ONE, RE-MEASURED 2026-10-13 (EM-1's landing, maker 5072)".
- **The route list** names 31 routes. My parse, between "route table rather than from memory:" and "— every", gives 31, ending `… 'ride-back', 'appeal-answer', 'contact-attempted'`.
- **Nothing else moved.** Merged-vs-main's `-`/`+` lines differ from EM-1's own `console_api.py` change only in those three docstring places (the count line, the measurement sentence and the list's tail). Every other line of EM-1's change (the route, the import, the refusal tail, the `HandoffIn` note) applies identically.

## 4. The contract and `check_source`
- **The contract's diff.** Merged against main is one line: journey 1's digest moves from `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` to `02df1781d732a02254e0384c3419658a7d731f45affdeb556b1857858f7368d9`. Every other field and digest is main's.
- **Reproduced in my own export of the merged tree.** I committed the resolved merge in my clone (`a82125b7a`, scratch only; `28 files changed, 4440 insertions(+), 41 deletions(-)` against `e7cbf35a3`). Then I `git archive`d it excluding the walls: 0 walled names in the listing, 1,813 files, made an indexed scratch repo.
  - With main's contract laid in: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
  - With the re-bound contract restored: `PASS: 14 files, required_ids 6`.
  - Export porcelain afterwards: 0.

## 5. The merged state's first runs (my export, one per call, `SPINE_TEST_WORKER=5079`)
- **The load rule.** I read the load before each module.
  - At 22:17 it read 14.37 before the web suite. I waited in bounded one-minute steps until `22:18:56 load1 8.94`, then ran it at 8.71.
  - `test_stranger` (4.9 s), the route guard and the panel checker run under 10 s. They ran at load 15.82 and 14.37 with no wait.

| run | load before | result |
|---|---|---|
| `test_journey_1_member_reports` | 9.45 | `Ran 1 test in 22.261s` OK |
| `test_human_act_actor` | 9.16 | `Ran 10 tests in 19.826s` OK |
| `test_stranger` (indexed copy) | 15.82 | `Ran 34 tests in 4.826s` OK |
| `test_console_route_guard` | 14.37 | `Ran 9 tests in 0.027s` OK |
| `test_console_panel_sentences` | 14.37 | `Ran 16 tests in 0.116s` OK |
| `npm --prefix web test` | 8.71 | exit 0, `Test Files 12 passed (12)`, `Tests 382 passed (382)`, 30.25 s |

- **The web count.** It is 382: EM-1's 376 plus main's additions. `Holds.test.tsx` passed 36 (EM-1's H-1, H-2 and S-1 to S-3 included). `ReportPage.test.tsx`, main's new file, passed 2.

## 6. The landing note (15 lines), against the bytes
- **True:**
  - The router-count bullet: item 3.
  - The journey-1 bullet: each bullet from the side that moved it; words only; no assertion moves (item 2).
  - The re-binding bullet: the three digests, every other field main's, and the cite of ruling 123 at `RULINGS_2026-09-30.md:15` (that line opens "## 123 · A RE-BINDING OF THE NAMED REPLAY'S SOURCE CONTRACT…" on the stand-in main).
  - Conditions 3 and 4, reproduced in item 4.
  - Conditions 1 and 2: this report and door 5077's, by name.
  - The first correction to my round-4 A1: only `21754d229`'s message quotes the label with the tag.
  - PANEL-SITTING-1, which matches my round-4 A2.
  - The guard over the note: `[]`.
- **Not exact:** the second correction's time. It says the remote tip held the old line 867 "until the hand pushed `dc0adf8ee` at 21:44 IST". W's remote-tracking ref records `dc0adf8ee … @{2026-10-13 21:45:11 +0530}: update by push`, so the push was at 21:45 (A2).
- **Stale against the hand's own numbering:** the note's entry numbers (A1).

## 7. The signature
I read every line of the merged file's difference from both sides (item 2). EM-1's distress bullet is true on the merged product (item 2). The code is byte-for-byte main's, and the file runs green on the merged state (item 5). The J-1.appeals and J-1.interrupted bullets are main's bytes as the appeals' doors signed them at `754072608c3c362d…`; I did not re-judge them, and nothing in this merge moves them.

**I sign journey 1's bytes at `02df1781d732a02254e0384c3419658a7d731f45affdeb556b1857858f7368d9` on this merged base** (`packages/spine/tests/test_journey_1_member_reports.py`; the stand-in `e7cbf35a3` merged with `dc0adf8ee` and resolved by `resolve_5072.py` sha256 `044edc4f490addcd…`; equal byte for byte to my own three-way merge; `shasum -a 256` of my export).

## Close
- **W:** HEAD `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2`; porcelain `!! web/node_modules/` only. Unchanged.
- **Docker:** containers named 5079 `0`; volumes `0`.
- **Deleted:** the export, my merge clone and the tarball.
- **What remains in `<S>/5079/r5/`:**
  - the three sides' journey-1 files and my merge;
  - `merge3.py`, the resolver and note copies, both contracts;
  - `run.py` and the logs.
- **The maker's package** is untouched: its listing is unchanged, 24 lines.
- **Slips:**
  - One shell call began with `cd /tmp`, against the no-`cd` rule. It was unneeded (every path was absolute) and changed nothing.
  - The merge clone checked out the stand-in's 43 walled files on disk in my folder, as any checkout does. I opened none; every search was path-limited to `packages`, `db` or named files; the clone is deleted.
  - I read H's state notes (`STATE-2026-10-11.md`) to check the note's docket and numbering claims.

## BLOCKING
**None.**

## Advisory
- **A1. The pinned landing note's entry numbers disagree with the hand's own queue.**
  - The note (sha256 `e9028dbbcb52fff5`) says EM-1's entries are "read together as entry 36", after the appeals as "entry 35".
  - The hand's state notes give the appeals 36 and EM-1 37, "by addendum" to the package makers: `STATE-2026-10-11.md:1725`, after door 5120's refusal of AC-10, and the queue at `:1754`. The addendum is recorded as decided between 21:55 and 22:14; the note was pinned at 21:58.
  - The window also encodes the old scheme ("no `^## 36[ (·a-z]` heading").
  - No register line on the stand-in says "entry 35", and no commit there does either (`git log --all --grep` found nothing). The maker sources it to the appeals' landing message, which I did not see.
  - Re-cutting the note, the window and the message is the hand's call. As pinned, the note would carry a number the hand's queue contradicts.
  - This is records, not behaviour, and does not touch journey 1's bytes.
- **A2. The note's push time is about a minute early.** "21:44 IST" against the reflog's `21:45:11 +0530` for the push of `dc0adf8ee`. A clock reading cures it.
- **A3. The merged register will carry duplicate entry headings.**
  - Main's register already has MB-1's `## 32a`, `## 32b` and `## 32c` (`:1160`, `:1198`, `:1210` at `e7cbf35a3`, MB-1's 32a also a journey-1 re-binding). It also has STAGING-1's `## 32` and the appeals' `## 32`.
  - EM-1 adds its own `## 32a`, `## 32b` and `## 32c`, and its notes cite "32b's condition 1".
  - The landing note's "read together as entry N" disambiguates. No code reads the headings; `test_appeals.py` only names the register in a comment.
  - A citation by bare number becomes ambiguous on main. That is the records door's question.
- **A4. Outside the unit, observed on the merged base.**
  - `appeal.py:380-383` births a card with no report at `engaged`.
  - No product act moves a report-less `engaged` card past `engaged`: the render needs a web report, and EM-1's act refuses a report-less card by design (W-I1's card (c)).
  - Whether the appeals unit releases such a card by another act is not established by me; I read `appeal.py:370-410` only. EM-1 does not make it worse.
  - This is for the appeals' owners.

## Could not verify
- The real base. The stand-in merges the appeals at `051965c62` and AC-10 at `77b93485c` and lacks R-1 (maker's decision 6). My signature covers the bytes `02df1781…`, which the window pins, refusing any other bytes on the real base. If the real base merges to different bytes, this signature does not cover them.
- The appeals' landing message (the source of "entry 35"), and #329's or #328's current state on GitHub.
- Door 5077's round-5 answer (condition 2). I did not read it.
- The window script itself and its controls: not part of my charge, not run.
- CI timings: everything here is local, on Python 3.14.3, with the hand's other work sharing the host.

SAFE
