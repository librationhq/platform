*Saved verbatim by the orchestrating hand from door 5095's round-3 SubagentHandback message (DOOR-HARDENER1-banner round 3: the banner door re-reading HARDENER-1's re-made landing package against main `e397136c5`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:50 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 5095, round 3 — the banner door for HARDENER-1, re-read against main at `e397136c5`: REFUSED**

One fact in the hand's texts is now wrong: the anchor count for the next 0129 lander. Everything else holds at the new base, and the window does what it says. The cure is a few words in the banner and the message. No packaged file has to change.

**Opening (measured).**
- Clock: `Tue Oct 13 02:40:00 IST 2026` at start, `02:46:52 IST` at close (`date`).
- clone2:
  - HEAD `e397136c595aa51ca14dbf7da33827b55ab3850f`, one parent `a2eed0dfb`, branch `main`, `core.abbrev 9`.
  - Stash 0, ignored files 0, `fix_plan.md` untouched.
  - The sorted porcelain is `cmp`-equal to my round-1 opening capture: the same eleven lines.
- All eleven files `cmp`-equal round 1's `clone/`. Numstat: 928 added, 3 deleted, 11 files.
- The four code blobs equal `0a8bbce92`'s (`ls-files -s` against `rev-parse 0a8bbce92:<file>`).
- `git diff --name-status a2eed0dfb e397136c5` gives #326's eight paths. None is the register, `STANDING_AUTHORITY.md`, `db/migrations`, `packages`, the map or `evidence` (`diff --quiet` exit 0).
- Texts:
  - banner `aef3bc3b24985495`, the same bytes I signed in round 2;
  - message `49ba7164eeaa8940`;
  - window `ae80b30fb46e95c3`;
  - `land-msg-hardener1.round1-hand.txt` is `1f18493c1bb2eb65`, my round-2 text.
- A word-level diff of the message against it shows exactly one word changed, on line 5: `a2eed0dfb` → `e397136c5`.
- I read `exchange/RULINGS_2026-10-13.md` whole (rulings 259–270) and maker 5092's round-2 report.

**1. The banner at `e397136c5`.**
- **Entry 32 is right.** `git show e397136c5:exchange/CHECKER_CHANGES.md`: 725 lines, last numbered heading `## 31`.
- **Migration 0129 is right.** `ls-tree e397136c5 -- db/migrations/ | tail` gives `0128_the_reporter_is_asked.sql`, and there is no 0129.
- **AC-10 is unlanded and claims 0129.** It is `claude/ac10-crash-5021` at `b999170f4` (`origin/` equals the local ref in H), carrying `0129_an_ambiguous_send_reconciles_or_resends.sql`.
- **The records and doors are right.** Same files; `cmp` exit 0 ×4 against H's saved copies.
- **The anchor projection is false. See B1.**
- **The date order is not misleading.** The banner heads in `## Now` read 2026-10-11 (#326), 2026-10-04, 2026-09-24 and so on: newest landing on top, dates never rising. HARDENER-1's 2026-10-12 goes above #326's 2026-10-11 and keeps that order. It also follows #326's own convention: a banner carries the work's date (#326's work was dated 10-11 and landed 10-13). A tail-first reader meets the live state at the tail and this banner at the head of `## Now`, where nothing contradicts it.

**2. The land message at the new base.**
- Line 5's `a2eed0dfb..0a8bbce92` is the branch's own range and stays right. "Applied to main at e397136c5" is right.
- "Its first 725 equal main's": `head -n 725` of the staged register `cmp`-equals `e397136c5`'s register (exit 0). The file is 760 lines.
- Line 7: `cmp` exit 0 ×4.
- Line 17: maker 5092's clone2 captures read 13 / 3 / 10 / 6 `OK`:
  - `run2-test_fictional_register`: `Ran 13 tests in 14.648s`;
  - `run2-test_capability_ledger`: `Ran 3 tests in 0.694s`;
  - `run2-test_migrations`: `Ran 10 tests in 0.468s`;
  - `run2-test_suite_integrity`: `Ran 6 tests in 44.881s`.

  The archmap and person-data results rest on the round-2 report's lines 130–131.
- `git show e397136c5:exchange/STANDING_AUTHORITY.md` lines 53–55 are ruling 19 exactly. Doors 5085 and 5086 are named at `0a8bbce92`.
- `git interpret-trailers --parse > file` exits 0 and gives exactly 3 trailers: `Landing-Basis`, `Claude-Session`, `Co-Authored-By`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P clone2/evals/check_landing.py --message <msg>` exits 0, prints `unattended · ruling 19 of 2026-09-13 (exchange/STANDING_AUTHORITY.md:53-55) · …` and writes 0 bytes to stderr. The checker is `cmp`-equal to round 1's.
- Line 13 carries the same false anchor count as the banner (B1).

**3. The window against the new `fix_plan.md`.**
- clone2's `## Now` (line 17) is followed at line 19 by `> **⟢ 2026-10-11 · THE BUILD SESSION'S RESTORE POINT AND THE FOUNDER'S RULINGS`, the phrase the script asserts.
- What the script can write: grepping it for every write-capable command finds one write, `open(p, "w")` on `fix_plan.md` at line 69. Before that write sit the anchor check, the banner-head check and the insertion-only assertion (line 63). Everything else is a read; line 74 only echoes the gate command.
- The register is read (`git diff --cached --numstat`), never written.
- Dry run: `DRY_RUN=1 BANNER=… LANDMSG=… bash free-tree-window-hardener1.sh` printed, verbatim:
  ```
  DRY RUN — nothing written. Would insert 46 banner lines + 1 blank (+47 -0) at fix_plan.md line 19, above #326's RESTORE POINT banner; longest line 78 chars
    first: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PINS ITS SEARCH PATH
    last:  > function's own `0046`/`0047` precedent.
  DRY RUN — every refusal passed; the window was not opened
  ```
  It exited 0. That includes the read-only `gh pr list` check, so no PR was open at about 02:43.
- `fix_plan.md`'s sha256 and mtime/size were recorded before and after the dry run and are `cmp`-equal (exit 0).
- Refusal controls: each is a stream-edited copy piped to `bash` with `DRY_RUN=1`, and none writes anything.

  | control | output | exit |
  |---|---|---|
  | (A) round-1 HEAD pin | `REFUSE: HEAD e397136c5 != a2eed0dfb` | 1 |
  | (B) a sabotaged write that drops the anchor (`s.replace(anchor, b, 1)`) | `AssertionError: insertion only` | 1 |
  | (C) round-1 anchor phrase | `AssertionError: #326's RESTORE POINT banner must sit directly below the anchor` | 1 |
  | (D) wrong register digest | `REFUSE: exchange/CHECKER_CHANGES.md is not the packaged file (0000000000000000)` | 1 |

  Control (B) shows the insertion-only guard actually bites. It is not a tautology.

**4. The READMEs and entry 32's dated header ("in a fresh clone of `main` at `a2eed0dfb`"): a reader is not misled about the landing's base.** Each sentence is a true, dated statement of where the file was written. Every fact those lines carry also holds at `e397136c5`:
- entry 31 is the last numbered entry;
- 0128 is the latest migration;
- HARDENER-1 is the first 0129 claimant to land.

#326 touched none of those paths. The base itself is recorded where a reader looks for it: in the landing commit's parent, which git records, and in message line 5, "applied to main at e397136c5". No README sentence says the landing commit sits on `a2eed0dfb`. The makers README says its two reports are "claims about `a2eed0dfb` … None is a claim about the landing commit", which stays true. No cure line is needed. Keeping the bytes keeps the eleven digests the window pins.

**5. Rule 38: unchanged.**
- `exchange/session-2026-10-11-claude/INV-HARDENER-1-5076.md` is cited at `0129…sql:24`, `test_hardener_names_its_catalogs.py:4` and `test_migrations.py:1318` (grep).
- At `e397136c5` that directory tracks four other files and not this one. `ls-files` for it gives 0, and the landing does not add it.
- The carried copy under `evidence/makers/hardener-1-2026-10-12/` and the mapping in entry 32's integration lines and both READMEs stand as in rounds 1 and 2.

## BLOCKING

**B1. The banner's "and moves the anchor to 108" is now false, and message line 13 says the same.**

The banner says "AC-10's unlanded migration also claims 0129, and whichever lands second re-keys to 0130 and moves the anchor to 108." Message line 13 says "the second lander re-keys to 0130 and moves the anchor to 108". At AC-10's current tip `b999170f4`, AC-10 landing second moves the anchor to 110. The evidence:
- AC-10's own anchor now reads `for s in stripped), 109,` (`test_migrations.py:1836`). At `0ab86deae` and `e4717859e` it read 107.
- AC-10's register records "the ALWAYS anchor's second move, 107 → 109".
- I counted with the test's own `sqltext.strip_comments` and regex (`ENABLE\s+ALWAYS\s+TRIGGER`):
  - corpus 0001–0128: 106;
  - with HARDENER-1's 0129: 107;
  - AC-10's 0129 alone: **3**;
  - STAGING-1's 0129 alone (`claude/staging1-5100` at `b394962ed`): 2.
- So the merged corpus with AC-10 second is 107 + 3 = 110. STAGING-1 second would give 109. No current claimant gives 108.

How this happened: door 5086's A1 measured 108 against AC-10 at `0ab86deae`. My round-2 SAFE held true on AC-10's tip at that moment (`e4717859e`, anchor 107). AC-10's round-3 commits from 11:50 IST on 2026-10-12, three minutes after I signed, moved its anchor to 109.

Cure, in the two texts only:
- either "whichever lands second re-keys to 0130 and re-counts its anchor over the merged corpus";
- or keep the figure as attributed: "door 5086's A1 measured 108 against AC-10 at `0ab86deae`; AC-10 has since moved".

This is a refusal on a count. Under ruling 259 class (1) it pages the founder, and the routing is the hand's. Nothing in the package changes.

## Advisory

- **A1. Entry 32's integration line repeats the stale 108, attributed.** The packaged line reads "Door 5086's A1: it renumbers to 0130, adds key "0130" and moves the anchor to 108".
  - As a citation of what 5086 said, it is true, so no packaged bytes need to change.
  - When the hand cures B1, the message can say that the register's 108 is 5086's measurement at AC-10's `0ab86deae`.
- **A2. There are now two later 0129 claimants, and both also claim register entry 32.**
  - AC-10 (`b999170f4`) carries `## 32 (provisional)` (line 727).
  - STAGING-1 (`b394962ed`) carries `0129_a_staged_event_is_kept.sql`, key `"0129": []`, anchor 108 on its own corpus, and `## 32 (provisional)` whose heading already plans "migration 0131 (provisional)".
  - So the planned queue is HARDENER-1 at 0129, AC-10 at 0130, STAGING-1 at 0131, and each later lander renumbers its entry as well as its migration.
  - The banner's "whichever lands second" is a two-party sentence. That is not a defect, but B1's cure should not name a number that depends on the order.
- **A3. Rule 38's dangling citation is unchanged in substance, but it now points into a directory that exists on main.** The directory holds four other files and not this one. Entry 32's mapping line and both READMEs are what carry the reader to the copy under `evidence/makers/`, as before.

## Could not verify

- The archmap and person-data results in clone2. There are no capture files for them; they rest on maker 5092's round-2 report (lines 130–131). I did not re-run them because the brief does not name them.
- Whether AC-10 or STAGING-1 will move again. My counts are of `b999170f4` and `b394962ed` as H's refs stood at about 02:42 IST. Nothing was fetched.
- The window outside dry-run, the gate and CI were not run, and their results are unknown.
- The doors' and makers' module runs were taken from their reports, not re-run.

**Close.**
- clone2: `status --porcelain --ignored | sort` is `cmp`-equal to the opening capture (exit 0), HEAD `e397136c5`, stash 0, `fix_plan.md` untouched.
- `clone/` is untouched: `a2eed0dfb`, 11 lines.
- The texts and window are unchanged: `aef3bc3b24985495`, `49ba7164eeaa8940`, `ae80b30fb46e95c3`.
- H's porcelain is its 7 entries, untouched.
- I wrote only in `<S>/5095/r3/`: the two claimants' 0129 copies, porcelain and `fix_plan` captures, the e397136c5 register extract, the trailer parse and `check_landing` output.
- No walled path was opened.

REFUSED
