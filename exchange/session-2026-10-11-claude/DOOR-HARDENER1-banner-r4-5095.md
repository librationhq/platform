*Saved verbatim by the orchestrating hand from door 5095's round-4 SubagentHandback message (DOOR-HARDENER1-banner round 4 under §4.8b: the re-read of the hand's cure of its round-3 B1; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:59 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 5095, round 4 — HARDENER-1's banner and message after the B1 cure (§4.8b): REFUSED**

**The banner's cured sentence passes.** What still blocks is in the land message: line 13 keeps the exact phrase I quoted in round 3's B1. This is the uncured half of round 3's B1, not a new defect.

**Opening (measured).**
- Clock: `Tue Oct 13 02:54:41 IST 2026` at start, `02:58:36 IST` at close (`date`).
- clone2:
  - HEAD `e397136c5`;
  - `status --porcelain --ignored | sort` is `cmp`-equal to my round-3 opening capture (exit 0, the eleven lines);
  - stash empty;
  - `fix_plan.md`'s sha256 and mtime/size are `cmp`-equal to round 3's.
- Claimant tips in H, nothing fetched: `claude/ac10-crash-5021` `b999170f4` (its `origin/` equals it), `claude/staging1-5100` `b394962ed`, `claude/hardener1-5081` `0a8bbce92`. All are as in round 3.
- Texts and script (sha256/16):
  - banner `4f60b0c8280376cd` (1 line), message `83bde77676e9596e` (21 lines), window `ae80b30fb46e95c3`;
  - the refused copies `banner-hardener1.round3-door.txt` = `aef3bc3b24985495` and `land-msg-hardener1.round3-door.txt` = `49ba7164eeaa8940`.

**(2) The diff against round 3.**
- `diff` shows one changed line in each text (banner line 1; message `13c13`).
- A common-prefix/suffix check isolates exactly one contiguous span in each.
- Banner, old: "AC-10's unlanded migration also claims 0129, and whichever lands second re-keys to 0130 and moves the anchor to 108". New: "other unlanded units (AC-10, STAGING-1) also claim 0129; each later lander re-keys to the next free number and re-counts its anchor over the merged corpus".
- Message, old: "and anchor 108 noted". New: "noted with door 5086's anchor figure of 108 as measured at AC-10's `0ab86deae` — AC-10 has since moved, so the merged anchor is re-counted at each later landing".
- Nothing else changed.

**(1) The cured sentences against the facts.**
- **The banner sentence is true in every landing order.**
  - Both named units claim 0129 on their branches: AC-10 with `0129_an_ambiguous_send_reconciles_or_resends.sql`, STAGING-1 with `0129_a_staged_event_is_kept.sql`. Neither is on main: main's latest is `0128_the_reporter_is_asked.sql`.
  - "Each later lander re-keys to the next free number and re-counts its anchor over the merged corpus" names no number and no order.
  - The gate enforces it: L3 holds the corpus gapless, L6 needs a key for the new number, and the anchor assertion goes red on a stale count. Ruling 259 class 7's contiguity rule says the same.
  - A later lander cannot falsify it and still land.
- **The message's new clause is true.**
  - The 19 integration lines do note AC-10's re-keying to 0130 with "Door 5086's A1 … moves the anchor to 108".
  - 5086 read AC-10 at `0ab86deae` (5086 item 2).
  - AC-10 has since moved: anchor `109` at `b999170f4`. By my round-3 count with the test's own stripper, AC-10's 0129 alone spells ALWAYS 3 times.

**(3) The dry run, once.** `DRY_RUN=1 BANNER=… LANDMSG=… bash free-tree-window-hardener1.sh` printed, verbatim:
```
DRY RUN — nothing written. Would insert 46 banner lines + 1 blank (+47 -0) at fix_plan.md line 19, above #326's RESTORE POINT banner; longest line 78 chars
  first: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PINS ITS SEARCH PATH
  last:  > function's own `0046`/`0047` precedent.
DRY RUN — every refusal passed; the window was not opened
```
It exited 0, and the open-PR read returned 0. clone2's state is `cmp`-equal before and after (exit 0).

**Shape re-checks on the cured texts.**
- `git interpret-trailers --parse > file` exits 0, with exactly `Landing-Basis`, `Claude-Session`, `Co-Authored-By`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P clone2/evals/check_landing.py --message` exits 0.
- The banner has 0 hits for the address, the domain or `@`, and neither text has a placeholder.
- Wrapped as the window does: 46 lines, widest 78, backticks paired. One wrapped line begins `> 0129;`. That is not a list marker (`;`, not `.` or `)`), so it renders as text.

**(4) Round 3's §1–§5.**
- §1 (entry 32, migration 0129, records and doors, date order) stands. Nothing moved, and the banner's anchor clause is now cured.
- §2 (line 5, the register's first 725, numstat, line 7's `cmp`, line 17, the basis paragraph) stands, except line 13 (B1 below).
- §3 (the window writes only `fix_plan.md`, by insertion, with the register untouched) stands. The script is unchanged (`ae80b30fb46e95c3`), the dry run is as above, and the round-3 refusal controls still apply.
- §4 (the READMEs and entry 32's `a2eed0dfb` header do not mislead) stands. The package is unchanged: the porcelain matches and the dry run's eleven-digest check passed.
- §5 (rule 38) stands, unchanged.

## BLOCKING

**B1. Message line 13 still says "the second lander re-keys to 0130 and moves the anchor to 108". That is the exact phrase quoted in round 3's B1, and it was not cured.**

Round 3's B1 named two places: the banner, and "Message line 13 says 'the second lander re-keys to 0130 and moves the anchor to 108'". The hand cured the banner and a different 108-phrase in line 13 (the "What no door read" clause). The phrase I quoted is in line 13's advisories list, unchanged: "5085's A2 and 5086's A1 (the AC-10 collision: the second lander re-keys to 0130 and moves the anchor to 108 — in entry 32)". It is at character 3849 of the cured message and at 3709 of the round-3 copy.

It is false at the claimants' current tips:
- AC-10 landing second takes the anchor to 110 (107 + 3);
- STAGING-1 landing second takes it to 109 (107 + 2).

It also contradicts the clause cured earlier in the same line ("AC-10 has since moved, so the merged anchor is re-counted at each later landing"). And it credits 108 to 5085's A2, which said the opposite: the anchors "must still be recounted over the merged corpus, because AC-10's 0129 may carry its own spellings".

Cure, one phrase in the message only, no packaged file: "5085's A2 and 5086's A1 (the AC-10 collision: each later lander re-keys to the next free number and re-counts the anchor — in entry 32, which records door 5086's 108 as measured at AC-10's `0ab86deae`)".

## Advisory

- **A1. Two optional wording points in the banner's cured sentence.** Its facts are true, so neither blocks; take them in the same pass if wanted.
  - The colon after "Register entry 32 carries … the collision:" can read as if entry 32 names STAGING-1. It does not: its "Collision" line names AC-10 only.
  - The parenthetical "(AC-10, STAGING-1)" can read as the full list. H's local tips carry 28 branch tips with a 0129 file: 18 distinct files, 17 besides HARDENER-1's. The doored 0129 header itself says claimants "are read, not listed".
  - Suggested: "… and the collision with AC-10: other unlanded units, among them AC-10 and STAGING-1, also claim 0129; each later lander …".

## Could not verify

- Whether the claimants or main have moved upstream. Nothing was fetched: claimant tips are as H's refs stand at about 02:55 IST, and clone2's HEAD check is local. The dry run's `gh pr list` read returned 0 open PRs.
- The window outside dry-run, the gate and CI were not run.

**Close.**
- clone2's state at close is `cmp`-equal to its opening (HEAD, sorted porcelain with ignored files, stash, `fix_plan.md` sha256 and mtime/size).
- `clone/` is still at `a2eed0dfb`.
- The texts and window are unchanged: `4f60b0c8280376cd`, `83bde77676e9596e`, `ae80b30fb46e95c3`.
- H's porcelain is its 7 entries, untouched.
- I wrote only in `<S>/5095/r4/`: clone2's open and close state, the trailer parse, the `check_landing` output and the 0129 claimant list.
- No walled path was opened.

REFUSED
