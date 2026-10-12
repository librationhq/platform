*Saved verbatim by the orchestrating hand from door 5095's round-5 SubagentHandback message (DOOR-HARDENER1-banner round 5 under §4.8b and ruling 259 class 1: the re-read of the hand's complete cure; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:05 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 5095, round 5 — HARDENER-1's banner and land message after the cure (§4.8b): SAFE**

The round-4 blocking phrase is gone from the message, and A1 is taken in the banner. Every sentence about the collision is now true in any landing order, and none conflicts with another.

**Opening (measured).**
- Clock: `Tue Oct 13 03:01:39 IST 2026` at start, `03:03:26 IST` at close (`date`).
- clone2 at open is `cmp`-equal to my round-4 close capture (exit 0): HEAD `e397136c5`, the eleven-line sorted porcelain with ignored files, stash empty, `fix_plan.md` sha256 and mtime/size unchanged.
- Claimant tips in H, nothing fetched: AC-10 `b999170f4`, STAGING-1 `b394962ed`, HARDENER-1 `0a8bbce92`. Unchanged.
- Texts (sha256/16, lines):

  | file | sha256/16 | lines |
  |---|---|---|
  | banner | `b50aa5bcafab0140` | 1 |
  | message | `789d66cb552ea0cc` | 21 |
  | `banner-hardener1.round4-door.txt` | `4f60b0c8280376cd` | 1 |
  | `land-msg-hardener1.round4-door.txt` | `83bde77676e9596e` | 21 |
  | window | `ae80b30fb46e95c3` | 74 (unchanged) |

**(1) The diff against round 4.** A common-prefix/suffix check isolates exactly one contiguous span in each text.
- Banner, old: ": other unlanded units (AC-10, STAGING-1)". New: " with AC-10: other unlanded units, among them AC-10 and STAGING-1,".
- Message, old: "the second lander re-keys to 0130 and moves the anchor to 108 — in entry 32". New: "each later lander re-keys to the next free number and re-counts the anchor — in entry 32, which records door 5086's 108 as measured at AC-10's `0ab86deae`".
- Nothing else changed.

**(2) Every occurrence, read in context.** I counted with a script.
- **Banner:** `108` 0, `0130` 0, "second" 0, "moves the" 0, "anchor" 4.
  - Three of the four are HARDENER-1's own 106 → 107 and its three dated places, unchanged.
  - The fourth is the collision sentence: "Register entry 32 carries … the collision with AC-10: other unlanded units, among them AC-10 and STAGING-1, also claim 0129; each later lander re-keys to the next free number and re-counts its anchor over the merged corpus."
  - Entry 32's "Collision" line does name AC-10.
  - "Among them" no longer reads as a complete list (H's tips carry 17 other distinct 0129 files).
  - The rule names no number and no order, and the gate enforces it (L3, L6, the anchor assertion).
- **Message:** `108` 2, `0130` 1, "second" 0, "moves the" 0, "anchor" 5.
  - Line 5 and line 15: HARDENER-1's own 106 → 107. True.
  - Line 13, the "What no door read" clause: "AC-10's re-keying to 0130 noted with door 5086's anchor figure of 108 as measured at AC-10's `0ab86deae` — AC-10 has since moved, so the merged anchor is re-counted at each later landing". This describes the integration lines, which say "Door 5086's A1: it renumbers to 0130 … moves the anchor to 108". 5086 read AC-10 at `0ab86deae` (its item 2), and AC-10 has since moved to anchor 109.
  - Line 13, the advisories list: "5085's A2 and 5086's A1 (the AC-10 collision: each later lander re-keys to the next free number and re-counts the anchor — in entry 32, which records door 5086's 108 as measured at AC-10's `0ab86deae`)". The general rule matches 5085's A2 ("must still be recounted over the merged corpus"), and the 108 is now credited to 5086 alone, with the sha it was measured at.
- No sentence about the collision is false. The "0130 noted" clause reports the register's record, and the rule beside it is the general case, so the two agree.

**(3) The banner wrapped as the window wraps it.**
- One line, no blank lines, starting `**⟢ 2026-10-`.
- `textwrap.fill` at width 78 with the `> ` prefix gives 46 lines, widest 78, none over.
- Backticks paired (82), bold markers paired (2).
- No wrapped line starts with a list, heading, quote or table marker (regex `> (?:[-+*]\s|\d{1,9}[.)]\s|#{1,6}\s|>|\|)` matched nothing).
- No attribution address, domain or `@` in the banner, and no placeholder in either text.

**(4) Trailers, the landing reader and the dry run.**
- `git interpret-trailers --parse > file` exits 0: 3 lines, `Landing-Basis`, `Claude-Session`, `Co-Authored-By`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P clone2/evals/check_landing.py --message <msg>` exits 0 and prints `unattended · ruling 19 of 2026-09-13 (exchange/STANDING_AUTHORITY.md:53-55) · …`.
- Dry run, once: `DRY_RUN=1 BANNER=… LANDMSG=… bash free-tree-window-hardener1.sh` printed, verbatim:
  ```
  DRY RUN — nothing written. Would insert 46 banner lines + 1 blank (+47 -0) at fix_plan.md line 19, above #326's RESTORE POINT banner; longest line 78 chars
    first: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PINS ITS SEARCH PATH
    last:  > function's own `0046`/`0047` precedent.
  DRY RUN — every refusal passed; the window was not opened
  ```
  It exited 0. clone2's state is `cmp`-equal before and after (exit 0).

**(5) Round 4's §1–§4.**
- §1 (the cured banner sentence, true in every landing order) stands, now with the "with AC-10" and "among them" wording.
- §2 (one changed span per text) stands for this round's edit.
- §3 (the dry run) stands: the output is identical, and the open-PR read returned 0.
- §4 (round 3's §1–§5: entry 32, migration 0129, records and doors, date order; line 5, the register's first 725, numstat, `cmp`, line 17, the basis; the window writing only `fix_plan.md` by insertion; the READMEs' `a2eed0dfb` header not misleading; rule 38) stands. Nothing packaged moved: the porcelain matches and the dry run's eleven-digest check passed.

## BLOCKING

**None.**

## Advisory

**None.**

## Could not verify

- Whether main or the claimant branches have moved upstream. Nothing was fetched: claimant tips are as H's refs stand at 03:02 IST, and the window's HEAD check is local. The dry run's `gh pr list` read returned 0 open PRs.
- The window outside dry-run, the gate and CI were not run.

**Close.**
- clone2's state at close is `cmp`-equal to its opening.
- `clone/` is still at `a2eed0dfb`.
- The texts and window are as measured: `b50aa5bcafab0140`, `789d66cb552ea0cc`, `ae80b30fb46e95c3`.
- H's porcelain is its 7 entries, untouched.
- I wrote only in `<S>/5095/r5/`: clone2's open and close state, the trailer parse and the `check_landing` output.
- No walled path was opened.

SAFE
