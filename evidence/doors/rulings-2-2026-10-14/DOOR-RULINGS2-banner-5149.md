*Saved verbatim by the orchestrating hand from door 5149's SubagentHandback message (the fresh banner door on RULINGS-2's package: SAFE, BLOCKING none, seven advisories; this file is the report RULINGS-2's window takes as its banner-door input and carries at run time; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:26 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed; trailing blank lines after the verdict word, if any, are dropped so the last line is the door's.*

# DOOR 5149, the banner door on RULINGS-2: the window, the banner, the message, the log entry, the README and SUMS, with the payload, read before the window

*Door 5149. I built none of this package. I wrote only under my own scratch directory, and nothing in H, the package, the maker's scratch or any clone of the hand's. I made no fetch into H, no push, no gh write and no module, and ran only dry runs on my own copies.*

## STATE
- **Clock** (`date`, IST): opened 18:08:27, closed 18:23:10, at the final measurement of H. The final dry run on these bytes followed, and then `<S>/5149/` was deleted.
- **H at open:** `a84b381bf`; porcelain 3 lines (two of the hand's records modified, the maker's report untracked). **H at close:** `35ba87b13`; porcelain 0 lines. The three commits between are records-only: `git diff --name-only a84b381bf..HEAD` lists seven paths, 0 of them outside `exchange/`. The payload's sha256/16 was `15b93064f4453e35` at open and at close. At close H holds no `DOOR-RULINGS2-*` file.
- **Main:** `git ls-remote` of the GitHub remote printed `35ce008d8` for `refs/heads/main` (a read; nothing fetched). clone3's `origin/main` is the same commit, and so is the maker's stand-in.
- **Load** (1-minute, `sysctl vm.loadavg`): 4.28 before my first run, 4.39 before the dry run and 3.56 at the close measurement. Before each dry run on this text's own cuts I read the load first, and every reading was below 8.
- **What I wrote** (under `<S>/5149/` only, deleted at close):
  - copies of the window and the four texts;
  - a copy of the maker's bare stand-in and stand-in H;
  - my own clone of that stand-in (origin configured as the GitHub URL, rewritten by insteadOf);
  - a probe copy of the window whose only change (line 105, the trap) keeps its temporary clone;
  - a second stand-in H holding the payload and this report;
  - my filled message, two helper scripts and the run outputs.

## The package, measured
`shasum -a 256 | cut -c1-16` and `wc -l`:
- window `323e3254b351b8e7` (228 lines)
- banner `104551d6f44b2539` (1)
- message `ce64247bcb033aa3` (33)
- entry `32670b8f5f8ac6b2` (6)
- README `e9930096659c6534` (21)
- SUMS `69d8048f4e2ca156` (9)
- the payload in H, `15b93064f4453e35` (51)

Each equals the brief's figure. A script compared SUMS's six full digests with the files, and the window's five `PIN_` lines with the files: all True.

## 1. The texts, against the bytes
- **Sixteen.** `grep -c -E '^\*\*[0-9]+ — '` on the payload prints 16, numbered 278 to 293 with none missing. I read each of the message's sixteen lines, and each clause of the banner's list, against its paragraph. Each states the selected option in the hand's words, and none quotes his words. See A6 for three wordings.
- **Quotations.** A script counted straight and curly double quotes across the four texts. There is one quoted span, the message's clause of ruling 275, and it is found verbatim at line 49 only of main's `exchange/RULINGS_2026-10-13.md`. The banner, the entry and the README hold none. Ruling 13's three conditions appear unquoted, in the hand's words. That keeps ruling 241 (`exchange/RULINGS_2026-10-11.md:29` on main), under which a public record carries of his words only the clauses a landing rests on.
- **Counts and typed values.** "sixteen" is the only count of rulings (see A5). The other numerals are:
  - ruling and rule numbers;
  - the dates in file names;
  - the names RULINGS-2, REG-1, R-1, FLAKE-BEAT-1 and Phase 1;
  - the cited line numbers;
  - "11:33" and "5.1" in the trailer the brief prescribes;
  - the maker's worker number in the README.

  There is no typed run date, sha, round number or cut descriptor.
- **Placeholders.**
  - The base placeholder and the door placeholder each occur once in the message.
  - The date placeholder occurs once in the banner and once in the entry, and the door placeholder once in the banner.
  - The README's three placeholders occur once each.
  - The window's `fill()` refuses on any other count and on any placeholder left after filling, and the dry run passed it.
- **The trailer paragraph.** A script found the message ending in a blank line followed by the brief's three trailer lines, byte for byte, with no blank line between them. `git interpret-trailers --parse` returns all three. Main's `evals/check_landing.py --message`, run from my stand-in clone on my own filled copy (base `35ce008d8`, the door path ending `DOOR-RULINGS2-banner-5149.md`), exits 0. The basis it prints opens `founder 2026-10-14 · his word in session`.
- **Rule 36.** I read each cited line on main at `35ce008d8` with `git --git-dir=<clone3>/.git show`, and each opens as cited:
  - `RULINGS_2026-09-12.md:262` opens `## 13. `
  - `RULINGS_2026-10-13.md:49` opens `**275 — `
  - `STANDING_AUTHORITY.md:143` opens `**36 · `
  - `STANDING_AUTHORITY.md:158` opens `**38 · `

  The texts' accounts of rules 36 and 38 match those lines and the lines below them.
- **Sentences checked against main.**
  - No landing before RULINGS-1 cited the 2026-10-13 file: `git log --first-parent -S RULINGS_2026-10-13 89416c7b7^` printed nothing.
  - Main at `35ce008d8` carries no cite of the 2026-10-14 file or of rulings 278 to 293 (`git grep`: 0 lines). It also holds no `rulings-2` evidence (`ls-tree`: 0).
  - The engine branch's texts name rulings 278 and 279 (`git grep` on `claude/landing-engine-5143`).
  - `fix_plan.md` and `session/HANDOFF_LOG.md` are not in main's `SEALED` (`tools/session.py:108-121`), so "no sealed path" holds.

## 2. The window, as code
- **Syntax.** `bash -n` exits 0, and the Python block compiles.
- **Refusal sites: 60.** `grep -c 'echo "REFUSE: '` prints 34. `refuse(` occurs 27 times in the Python block, and one of those is its `def`, which leaves 26 calls.
- **Order of the checks** (window line numbers):
  1. usage, :23
  2. inputs, :35-45. `STAND_IN_H` is refused on a real run at :38, before H is read.
  3. pins, :49-53
  4. on main, :56; HEAD equals `EXPECT_BASE`, :58
  5. the door by name, :60-66: the fixed rows, a name already carried on main, the regex, and a second RULINGS-2 report in H
  6. the payload not already on main, :67; the evidence directory absent, :68
  7. the remote, :71-85:
     - exactly one configured URL, and it is anchored;
     - an insteadOf expansion is refused on real runs (:76);
     - every push URL is anchored;
     - no pushInsteadOf;
     - the push URL equals the fetch URL;
     - the remote's main.
  8. `SEALED` by ast, :88-92, before the clean-tree check at :94
  9. no merge in progress, :95; no open PR on a real run, :99
  10. in Python:
      - rule 36's table, :129 and :132;
      - the quoted span, :137 and :140;
      - the fills, the banner head and the at-sign;
      - the wrap at 78 with the opener rule, :157;
      - the six-line entry, :159;
      - the heading, :162 and :164;
      - person-data and the account name (`id -un`), :173-176;
      - the one Now anchor, insertion only, and append only, :181-189;
      - `check_landing`, :193-194.
- **Where the writes fall.** The first write in the clone is :197, and the read-back follows at :214-222: exactly three staged paths, `cmp` of both copies, the payload's index blob, no sealed path, no removed line, and the residue. On a real run the filled message is written beside the package at :191, before `check_landing` reads it, and not in the clone.
- **What a dry run leaves.** After my dry run my clone's `git status --porcelain --untracked-files=all` printed 0 lines, and no `dry.*` directory was left in my package copy.

## 3. The dry run and the eleven controls
- **The dry run.** I re-ran it on my copies with the maker's stand-in report (`EXPECT_BASE=35ce008d8`). It exited 0, and `diff` against the maker's `dry-run.txt` exits 0.
- **The probe.** The probe kept its temporary clone, and I read it:
  - the staged set is exactly the three paths, and fix_plan.md and the log show ` M`;
  - the banner is inserted at fix_plan.md line 19, directly under the Now anchor and above STAGING-1's banner, with 37 lines added and 0 removed;
  - the entry is appended after the log's line 1639;
  - the README's row is filled.
- **The controls.** Each of the eleven `ctl-out` refusal lines is the window's own string. `grep -n -F` finds them at window lines 48, 58, 94, 81, 92, 132, 63, 157, 38, 66 and 64.
- **Control 8.** `diff` of its window against the package prints line 29, `PIN_BANNER`, and nothing else. A word diff shows its banner differs from the package's by the words "the paging rule of", removed. Its message, entry and README hash to the package's.
- **My own dry-run controls,** on copies of this report:
  - a `|` in the first heading: refused, exit 1, `REFUSE: DOOR-RULINGS2-banner-5149.md's heading carries '|' or '__', which the README's row cannot hold`.
  - the account name (from `id -un`) appended to the report: refused, exit 1, `REFUSE: evidence/doors/rulings-2-2026-10-14/DOOR-RULINGS2-banner-5149.md carries the account name` (the line names the path, never the name).
  - My clone's porcelain stayed at 0 lines after both.

## 4. The fill for my name
A dry run in a second stand-in H that holds the payload and this text as `exchange/session-2026-10-11-claude/DOOR-RULINGS2-banner-5149.md`:
- It exits 0. The banner wraps to 36 lines and 1 blank, longest 78 characters, with 2633 bytes inserted and no line breaking the wrap or the opener rule. The README's row is filled with this report's first heading and its sha16. Person-data is `[]` for all five files, and the account name is in none of them or the message. `check_landing --message` exits 0, the read-back finds exactly the three paths, and my clone's porcelain is 0 lines afterwards.
- The name regex admits `DOOR-RULINGS2-banner-5149.md`, and `grep -c 5149` over the four texts prints 0 for each.
- This report's first `# ` line holds no `|` and no `__`. I name the account only as `<HOME>`, and the text has no at-sign. Main's register rule, applied by my helper as for a file under `evidence/` (`EMAIL` unless registered or the trailer row, `PHONE` unless `ALLOWED_PHONE`, and `non_fictional_pii`), finds 0, 0 and `[]` in it.

## 5. What is still the hand's at the real run
- **The real run itself.** It runs in a fresh clone of the GitHub remote, on main after MB-1 lands, with `EXPECT_BASE` set to that main's first 9 hex.
  - Its real-run branches have run nowhere: the insteadOf refusal, `gh pr list`, the filled message written beside the package, and READY.
  - If MB-1 moves a cited line, the window refuses on rule 36 and the texts need a re-cut.
- **The steps after the window:** the gate (`scripts/land.sh`, with Docker up), the records door at the pull request, CI and the CI door, and the merge on ruling 13's three conditions.
- **Saving this report.** Save it in H byte for byte as `exchange/session-2026-10-11-claude/DOOR-RULINGS2-banner-5149.md`. A save header must not carry the `<S>` path, because the path holds the account name. The window refuses the name rather than redacting it.

## BLOCKING
**None.**

## Advisory
- **A1. The Landing-Basis's first clause rests on his 2026-10-14 word, which is recorded only in the file this landing carries.**
  - On a strict reading of rule 36's first sentence, that word is not a prior artifact.
  - Door 5115's A1 on RULINGS-1 made the same reading and did not block, because ruling 275's selected option names that basis. RULINGS-1's commit message on main records that, and records that the founder kept the basis at the hold.
  - Ruling 275's option names it for the 2026-10-13 file. Its application to the 2026-10-14 file is the hand's reading. The texts disclose that reading: "on ruling 275's road", and "walks that road for the file of 2026-10-14".
  - The message's "the basis below cites none of the rulings it records" is true by ruling number. Its first clause still cites the word those rulings record.
  - If a records door reads this as a collision with rule 36, it is a fork for the founder, not a re-wording.
- **A2. The read-back's "at its pin" is checked against H's current file, not against `PIN_PAY`.**
  - :215 compares the staged blob with `git hash-object` of H's payload as it stands at read-back.
  - The README's sha16 (:165) and the carried copy (:199) are two separate reads of the report.
  - If H changed between :53 and :215, unpinned bytes would be staged under that sentence.
  - The cure is to compare the staged blob's sha256 with `PIN_PAY`, and the carried report's sha16 with the README's. The hand does not edit these files during a window.
- **A3. The entry's second sentence opens "It carries the report…".** Its grammatical antecedent is the rulings file, and the landing is what carries the report. "The landing carries" would remove the misreading.
- **A4. The trailer's "his word in session from 11:33 IST" drops the file's "about".**
  - The payload says he was present from about 11:33 IST, and batch 1 was answered at about 11:37 IST.
  - The brief prescribes the clause verbatim, and the hand's state notes put his first word at 11:33, so it is not false.
- **A5. The README's "its three placeholders" is a count beyond "sixteen".**
  - It is true, and the window enforces it: `fill()` requires each of the three exactly once and refuses on any placeholder left. The README is also pinned.
  - Ruling 14 (`exchange/RULINGS_2026-09-12.md`) asks every number in a banner for its producing command. "sixteen" carries its definition but no command. RULINGS-1's banner carried "nineteen rulings in five batches" in the same way, and it landed.
- **A6. Wording.**
  - The banner's "ruling 281 cures REG-1 now" and the message's "REG-1 is cured now" can read as a state rather than an order ("orders REG-1 cured now").
  - Ruling 290's line leaves out the file's "ruling 28 for any remainder".
  - In the banner, "set that road" has no road before it.
- **A7. Some failures stop the window under `set -e` without a `REFUSE:` line,** printing git's or Python's own error instead:
  - a failed `git ls-remote` (:84);
  - a failed `git show HEAD:tools/session.py`;
  - a non-literal `SEALED`.

  A failing `gh` reads as "a PR is open". All of these stop the window, so this is about the message only.

## Could not verify
- The real-run branches (see section 5). The brief admits dry runs only, and I made none other.
- That main at the real base still opens the four cited lines as cited, and still lacks the payload and the evidence directory. The window re-checks all of these at the run.
- The gate's verdict, CI, the records door and the CI door on this landing.
- Any of the founder's words beyond what the payload, main's rulings files and the hand's state notes record.

SAFE
