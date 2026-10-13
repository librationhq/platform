*Saved verbatim by the orchestrating hand from maker 5072's round-7 SubagentHandback message (EM-1's landing package: the carry widened to 24, the entry read as 37 after the hand's order correction, re-pinned; the branch frozen at `dc0adf8ee`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:25 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. This file is EM-1's window's `MAKER_R7` input.*

MAKER 5072, round 7: EM-1's landing package (carry widened, entry read as 37, re-pinned)

Worker 5072. I wrote only under `<S>/5072/` (the `land/` package, a round-6 snapshot in `land-r6/`, and my edit scripts in `r7/`). Nothing was pushed or committed, nothing was fetched, there were no `gh` writes, nothing was written in H, no module ran, there was no `cd` in a chain and no `git -C H status`.
- Clock (`date`, IST): started Tue Oct 13 22:11:30 2026, closed 22:24:16.
- Branch: W is still at `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2` (frozen) with porcelain 0. No containers are named 5072. Nothing was pushed this round.

## 1. The carry is 24 files, not 23

**Doors, 16 files** under `evidence/doors/em1-2026-10-13/`:
- 6 reports of rounds 1 and 2: `DOOR-EM1-a-5079`, `-b-5077`, `-design-5078`, `-a-r2-5079`, `-b-r2-5077`, `-design-r2-5078`.
- 6 reports of rounds 3 and 4.
- 2 round-5 reports.
- The banner door's report.
- README.md.

**Makers, 8 files** under `evidence/makers/em1-2026-10-13/`:
- 7 reports: `M-EM1-RECUT-5072-report`, `-round2-report`, then `M-EM1-5072-round3` through `round6` (all four fixed), and round 7 (supplied at run time).
- README.md.

**Why not 23:** the parts you listed (6 + 8 + 2 + 1 + 2 + 2) add up to 21. They leave out my round-3, 4 and 5 reports, which have been carried since round 6. Adding those three gives 24.

**Staged and residue counts:**
- Staged goes from 43 to **52** (28 branch-side + 24).
- Residue goes from 45 to **54** (52 + fix_plan + log).

**Guard and pins:** all 18 fixed records are guard-clean.
- Rounds 1, 2, 3 and 6: `non_fictional_pii` returns `[]`. Rounds 4 and 5 return `['email']` (the trailer address only) and `[]` once it is set aside.
- Every door report ends SAFE.
- No record contains a line in check_landing's digest-claim shape.

New pins, by sha16 (full shas are in SUMS):

| file | sha16 |
|---|---|
| DOOR-EM1-a-5079 | 2f05e6dc8b0760eb |
| DOOR-EM1-b-5077 | bda666d97f1e2b26 (last two lines "NO", "SAFE") |
| DOOR-EM1-design-5078 | e8095e7912d900d9 |
| DOOR-EM1-a-r2-5079 | a81f5811f9e5d28b |
| DOOR-EM1-b-r2-5077 | a249dff3e6254533 |
| DOOR-EM1-design-r2-5078 | c9f4e24fad4abd63 |
| M-EM1-RECUT-5072-report | d864577f5bcf6664 |
| M-EM1-RECUT-5072-round2-report | 488e656bb3c7fcc0 |
| M-EM1-5072-round6-report | 3574db773bf54bfc (saved by the hand at 22:11; stable at 22:22) |

## 2. Your addendum, applied: EM-1 is 37, the appeals 36, MB-1 35a to 35e

- **Landing note** (`register-note-em1-landing.md`), three word changes: "entry 36" → "entry 37", "(round 6)" → "(rounds 6 and 7)", "the appeals (entry 35)" → "(entry 36)".
- **Message:** "entry 36 … after the appeals' 35" → "entry 37 … after the appeals' 36".
- **Banner:** "thirty-six … thirty-five" → "thirty-seven … thirty-six".
- **Log entry:** "read as entry 36" → "37".
- **Makers README:** one bullet added. It says the carried round-6 report reads the entry as 36 after 35, and that the corrected order makes it 37.
- **Window's turn check:**
  - It now first requires MB-1's five headings on main, anchored and as MB-1's branch wrote them: `^## 32a (provisional, MB-1 (i)) · 2026-10-12 — ` through `32e (provisional, MB-1 (v))`. I read these from local `claude/mb1-recut-5080` at db89321a7, without a fetch.
  - Then it requires the appeals' 32 and 33 headings, with the refusal message now reading "entry 36".
  - It refuses a literal `^## 37[ (·a-z]` (it previously refused `^## 36`).
  - The 0132 migration check is unchanged.

## 3. Changes, round 6 → round 7

Each line is: file, sha16 and line count before → after.
- **`free-tree-window-em1.sh`**: fc9137adefa3d918, 323 lines → 5935e2f196903a7c, 339 lines. Template: 21654c257038bdc4 → 08b1fbd081cb72c9.
  - `CARRY_FIXED` goes from 9 to 18 lines, and `FIXED_NAMES` gets the nine new names.
  - `MAKER_R6` is renamed `MAKER_R7` throughout (`R7`, `__R7_NAME__`/`__R7_SHA16__`, `__MAKER_R7__`). Its regex is tightened to `M-EM1-5072-round7-report\.md`, because the texts say "rounds 1 to 7".
  - The evidence count check goes from 15 to 24.
  - The header comment now reads "fifteen door reports and seven maker reports".
  - The turn check is as in §2.
  - New, which you did not ask for: a refusal of any carried record holding a `<sha256>  <path>` line (the shape `check_landing.check_digests` reads as a claim and can refuse). It is the appeals' window's rule; none of the 18 trips it.
- **`land-msg-em1.txt`** (56 lines): e36f0bb600293985 → dfe0bad3b5156235.
  - "rounds 1 to 5 are carried".
  - Round-1 and round-2 bullets now name their carried paths.
  - "the twelve reports of rounds 1 to 4".
  - "maker 5072's reports of rounds 1 to 7 — … M-EM1-5072-round6-report.md and __MAKER_R7__".
  - "these twenty-four".
  - 37/36 as in §2.
- **`banner-em1.txt`** (1 line): 0d6b67b9f3e9e34c → 0def3822c3c026c1.
  - "rounds one to five … rounds one to seven", and 37/36.
  - The doors' clause is reworded to "doors 5079 (ordinary), 5077 (rulings 64(b) and 123) and 5078 (design, ruling 147)". Without that, the 37/36 edit made a wrapped line open with "5078".
  - The wrap rule is clean under five sets of fills: 65 or 66 lines, longest 78, 0 bad.
- **`log-entry-landing-em1.txt`**: c8ab3836ed8d552d → bb22f55917e7665c. Still six lines, starts with "\n## ", and has no "@".
- **`README-doors-em1.md`**: 7d461f33b8e31fde, 39 lines → ca42eda22c1c8f02, 45 lines. Says "fifteen"; six new table rows; "rounds 1 to 4 are checks on the branch"; the "not carried here" sentence is deleted.
- **`README-makers-em1.md`**: 0ad8a5ac9558847e, 33 lines → 172453543a013c69, 40 lines. Says "seven reports"; round 1, 2 and 7 bullets added; table rows for rounds 1, 2 and 6, with the `__R7_*__` row; guard sentence updated.
- **`register-note-em1-landing.md`** (15 lines): e9028dbbcb52fff5 → ec0b5434f7c4961a.
- **`fill_5072.py`**: 762400bb4b96277e → 428c40188fe0336b (`__MAKER_R7__`).
- **`pin_5072.py`**: e2a460a10e8d8e6a → 6b1274a9a56a360a. It now writes the window to a new inode, so a window that is already running keeps its bytes.
- **Unchanged:** `resolve_5072.py`, 044edc4f490addcd.

## 4. Re-pin and dry run (b)

Re-pinned: `pin_5072.py` printed PIN_BANNER 0def3822…, PIN_LOGENTRY bb22f559…, PIN_MSG dfe0bad3…, PIN_README_DOORS ca42eda2…, PIN_README_MAKERS 17245354…, PIN_RESOLVER 044edc4f…, PIN_NOTE ec0b5434…

**The three pinned resolver outputs are unchanged.** The window compared each written file with its pin and printed "the resolver's three written files are the pinned bytes the round-5 doors read":
- `console_api.py`: `bf35755626c1f0e13c271298bd4cbe84229ea538d0c5d2805bbce51ca696e64b`
- journey 1: `02df1781d732a02254e0384c3419658a7d731f45affdeb556b1857858f7368d9`
- `stranger_sources.json`: `18f1d559c6954987d292933b9fdfdc4e74bd894b3781c7c64203215729426ad3`

Dry run (b) setup: `DRY_RUN=1 H_DRY=land/h-dry EXPECT_BASE=e7cbf35a3`, with MAKER_R7 pointing at a stand-in round-7 report in h-dry, against `probe-b`. Result `exit=0`. Verbatim lines:
- origin and push: stand-b.git, "a real run would REFUSE"; pull requests open: 0, "a real run would PASS it" (a `gh pr list` read).
- rule 36: 14 cited lines open as cited.
- register: 1 hunk; HEAD whole (1351 lines) plus the tip whole (228 lines); dropped 0; then the landing note (15 lines, sha256 ec0b5434f7c4961a).
- map: two hunks, each dropping only count lines; regenerated; the tip's contact-attempted row kept.
- `console_api.py`: 3 hunks; `^@router.post(` counted 31.
- journey 1: sha256 02df1781…
- `stranger_sources.json`: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`, then "re-bound 754072608c3c362d (HEAD) / c3284e34e4405d06 (tip) -> 02df1781d732a022 … PASS: 14 files, required_ids 6".
- "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration".
- 4 clean files by patch-id; "= tip's blob: the other 19 branch-side files".
- register: "HEAD's 407797 bytes are a byte-prefix; the tail is the branch's addition byte for byte (229 lines, 41717 bytes), then the landing note (15 lines)".
- 24 "carried:" lines; every door report "ends SAFE"; rounds 4 and 5 show `pii ['email'] (the trailer address only)`, the rest `[]`.
- "staged: 52 paths = 28 branch-side + 24 carried records; the working tree equals the index".
- banner at fix_plan.md line 19 (65 lines + 1 blank, longest 78); log entry after line 1621.
- read-back: "fix_plan: +66 -0 log: +6 -0"; "residue: 54 lines … as expected".
- inserted bytes: fix_plan block sha256 285c678a32d935eb, log entry sha256 90d10ee6846e5991.
- final line: "DRY RUN — every refusal passed …".

## 5. The five controls, dry run (a) and the message checks

Every control exited 1:
- **Wrong SHA:** "REFUSE: HEAD e7cbf35a3 != 659efeedd".
- **Not SAFE** (`DOOR-J3-round4.md`): "REFUSE: the report does not end SAFE: …DOOR-J3-round4.md".
- **Mirror fetch URL** (real run, throwaway clone): "REFUSE: origin is not the GitHub remote: https://mirror.example.org/github.com/librationhq/platform.git", porcelain 0.
- **Mirror push URL:** "REFUSE: a push URL of origin is not the GitHub remote: https://mirror.example.org/…", porcelain 0.
- **Message pin off:** "REFUSE: the message differs from the pinned bytes beyond its four fills".

Both throwaway clones are removed.

**Dry run (a)** (stand-a main 659efeedd, which has no MB-1) exited 1 with "REFUSE: main does not hold MB-1's register entry '## 32a (provisional, MB-1 (i))' (MB-1, read as 35a to 35e, lands before the appeals), so this is not EM-1's turn". That is the red witness of the new MB-1 guard.

**Message checks:**
- `check_landing.py --message filled/land-msg-em1.standin-b.txt`: `check_landing_exit=0`.
- `interpret-trailers --parse` gives exactly Landing-Basis, Claude-Session, Co-Authored-By; 56 lines, last blank line 53.
- Person-data guard: the six texts and six filled copies return `[]`, except the four messages, which return `['email']` (the trailer address only) and `[]` once it is set aside.

## 6. `land/filled/` for the banner door

Door 5077's round-5 report now exists in H (`DOOR-EM1-b-r5-5077.md`, 22:18). I measured it mechanically only: sha `1a42f5c560351ee0…`, last line SAFE, guard `[]`, no digest-shaped lines. I did not read its findings. It is filled where it is named. Door 5079's round-5 report was not in H at 22:22.
- `filled/land-msg-em1.banner-door.txt` (66024534ff95a67b): placeholders left are `__BASE_SHA__`, `__DOOR_5079_R5__`, `__MAKER_R7__`.
- `filled/banner-em1.banner-door.txt` (e652c19d27d92a44): left are `__BANNER_DOOR__`, `__DOOR_5079_R5__`.
- `filled/README-doors-em1.banner-door.md` (77d9a228c474c3cb): left are `__R5_A_*__`, `__BANNER_*__`.
- The entry and the note have no placeholders, so the banner door reads them from `land/`.
- The stand-in messages are re-filled: standin-a f3150ea580ca140d, standin-b 7a8b43593b4ee666, pin-off 80b6b740c010f8cc.

`SUMS-em1.txt` is rewritten at 22:24:03 with every package file, the 18 fixed records, the run-time 5077 r5, the three outputs, the rulings pin and `filled/`.

## 7. Disclosures and what I did not do

1. **Doors 5079 and 5077 round 5 were dispatched on round 6's note `e9028dbb…`.** Round 7's note `ec0b5434…` differs only by the three word changes in §2, so the merged register's tail differs only there; the three pinned outputs are unchanged. While they were running, I kept round 6's bytes at `<S>/5072/land-r6/` and replaced every `land/` file atomically (a new inode). Whether they re-read the note is your call.
2. **New, not asked:** the digest-claim refusal (§3), and tightening `MAKER_R7` to `round7`.
3. **Not witnessed red this round:** the appeals' heading check (unchanged except its message; it was red in round 6 at 659efeedd) and the "no entry 37" guard. Dry run (a) now stops at MB-1 first. A stand-in at db89321a7 would witness the appeals line; I did not build one.
4. **The appeals' package does not yet match your order.** I read it read-only to learn its numbering. As of 21:56/21:58, `<S>/4976/land/` still reads the appeals as entry 35, and its window refuses `^## 35`. Making the two units consistent is yours.
5. **The round-6 pin will refuse a re-save.** The round-6 report is pinned with the first-line disclosure you added; if it is saved again, the window refuses.
6. **Left as placeholders:** `__BASE_SHA__`, `__DOOR_5079_R5__`, `__BANNER_DOOR__` and `__MAKER_R7__`, because their files do not exist yet.
7. **Notifications about other agents** appeared in my context. I acted on none.

**Revert:** `cp -p <S>/5072/land-r6/{free-tree-window-em1.sh,free-tree-window-em1.template.sh,register-note-em1-landing.md,land-msg-em1.txt,banner-em1.txt,log-entry-landing-em1.txt,README-doors-em1.md,README-makers-em1.md,fill_5072.py,pin_5072.py,SUMS-em1.txt} <S>/5072/land/`. Then delete `land/filled/*.banner-door.*` and the new files in `land/h-dry/…/journeys/` (the eight round-1/2 copies, the real round-6 report and the stand-in round-7 report).

**Branch:** none pushed this round; it is unchanged at dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2.

Paths:
- /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5072/land/
- …/scratchpad/5072/land-r6/
- …/scratchpad/5072/r7/edit_r7.py
- …/scratchpad/5072/r7/edit_window_r7.py
- …/scratchpad/5072/land/dryrun/dryrun-b.txt
- …/scratchpad/5072/land/SUMS-em1.txt
