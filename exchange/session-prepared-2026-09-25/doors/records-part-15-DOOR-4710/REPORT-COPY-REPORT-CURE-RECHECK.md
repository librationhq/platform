*Saved by the orchestrator from records door 4710 (re-check of the records tool's cure)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 5 of 5 in that transcript.*

# Records door 4710: re-check of maker 4709's cure of the records tool's phone marking (my part-15 A1)

## Basis
- **Door.** Records door 4710, resumed. I run as Claude Opus 5.5 at the extra-high effort my definition pins; the founder asked for high. I made none of this cure.
- **What I judged:**
  - `S/4709/cure/copy-report.py`: sha256 `41203bad03da2d8494d44d18b9cc9c3f9ec9177351a68932f2ab80d46fd63517`, matching the brief.
  - `S/4709/cure/test_copy_report.py`: sha256 `7071d1554a3dc37ade3d8d9a76b58d6a05237b4a27e76ea3849246ff329d63f0`, matching the brief.
  - The maker's report in C, read whole.
  - The five sabotages in `S/4709/cure/sab/`, each checked against the cure: every one is a single-line change doing what its name says.
- **Against:** C's scripts at HEAD `6f5db3c3`: `copy-report.py` `c145ee4a…`, witness `4e823876…`. They are unchanged in C's working tree (`git diff --quiet HEAD`, exit 0).
  - My own `diff -u` of C's script against the cure has the same body as the maker's `copy-report.diff` (`cmp`, exit 0).
- **My test bed.** A local scratch clone `S/4710/cure/rc` (`clone --shared --no-checkout` of W2, no network), detached at `aec4670b` with `origin/main` = `aec4670b`. It supplies `packages/spine/pii.py` and the replay tree. W2 and C were only read.
- **Values.** Every phone-shaped value I used was built at run time and compared in memory. None is printed here or in my logs; the one log that could hold digits (`mine-prints-source.txt`) was deleted after its result was read.
- **Clock.** 18:34 IST at the close, read from `date`.
- **A correction to my previous report (the full reading).** Its "label note" was wrong, and the coordinator's numbering is right.
  - My transcript holds two texts of the part-15 report. The last hand-back call, which the coordinator saved, has A4 = the merge condition and A5 = the trailer paragraph. The plain-text restatement I emitted after it swapped the two.
  - I compared against the restatement. The substance of both is the same.

## Findings

**1. The bypass question, answered whole.**

**Every check the tool makes, before and after the cure:**

| # | check or transform | before (`c145ee4a`) | after (`41203bad`) |
|---|---|---|---|
| 1 | arguments | three positional; extra arguments silently ignored | three positional plus an optional `--machine-numbers <file>`; any other extra argument exits with usage. Stricter. |
| 2 | is `dst` on `origin/main` (`cat-file -e`) | yes | unchanged |
| 3 | `align()`: main's copy must be the redacted source with disclosures skipped, else exit 2 | yes | byte-identical code |
| 4 | account name → `~` / `<user>`, counted and disclosed | yes | unchanged (the first line of the old `redact`, now inside `_pre`) |
| 5 | co-founder's name → `[the co-founder]`, disclosed | yes | unchanged |
| 6 | guard-refused address → placeholder; fictional domains stay | yes | unchanged |
| 7 | guard-refused phone-shaped run | every run marked (a dot after the fifth digit), never refused, and the disclosure asserts "here machine numbers such as a GitHub review id" | `gate()` over exactly the bytes to be written. Each run must match a list row on source realpath, source line and sha256, else exit 2 with nothing written, printing only the path and line numbers. Listed runs are marked as before, and the disclosure names each as "source line N: kind". |
| 8 | fictional `555-01xx` | untouched | untouched (`_phone` is unchanged, the same test the guard's `non_fictional_pii` makes) |
| 9 | writing | `mkdir` before anything, even when about to refuse | `mkdir` only after the gate passes |

- **Nothing weakens and nothing is skipped.**
  - Rows 2–6 and 8 are byte-identical in logic.
  - `gate()` checks per line while `redact()` works on the whole text. I verified this cannot differ: `pii.PHONE` separators are `[ .-]` only, so no match crosses a newline, and `_pre` is line-local.
  - The gate skips the prefix `align()` consumed. That prefix is main's own bytes and is never rewritten (finding 5).
- **What the tool acquires: one admission path, the list, by design.**
  - It lets through exactly the runs a row names: that source file (by realpath), that source line, and that exact run (the sha256 covers the separators too). Each is marked with every digit kept and named in the disclosure.
  - It cannot let through (measured in finding 2):
    - an unlisted run;
    - the listed run on another line;
    - another file;
    - a run differing in any byte;
    - a second refused run on the same line, unless that run is listed too.
- **What a careless or hostile list can do.**
  - It can land any real number, dotted, under any kind word. The script checks only the match.
  - Nothing downstream refuses it: the guard `check_landing` uses does not see the dotted form. `pii.non_fictional_pii` over a marked line returned `[]` (finding 5, and the listed control in finding 2).
  - The kind word is written verbatim into main's disclosure. A phone-shaped run placed in the kind lands unmarked (measured: rc 0). The guard would then refuse the landed copy (`['phone']`), but a name in the kind would pass.
- **Is the disclosure enough for a reader of `main`? No, not by itself.**
  - It names a line of the records-branch source, not the landed line, and a kind word, not the origin.
  - A reader can catch a false row only by removing the dot and checking the run at an origin the disclosure does not identify.
  - It becomes enough when two procedural conditions hold, and both go in the register note (item 7): the kind names the origin, and the records door re-verifies every marked run at that origin.
- **Committing a list.** A list file must never be committed to any branch that reaches the remote. That includes C, which is pushed.
  - A ten-digit run's sha256 is reversible by enumeration (about 10^10 candidates), so every row publishes its run.
  - For a row whose run lands, that adds nothing main does not already show (the landed copy keeps every digit). A stale, rejected or mistaken row publishes a number that nothing else shows.
  - Measured: both lists (the maker's and mine) carry the build machine's account name, 2 occurrences in 2 rows each. The path column holds absolute scratch paths, because the script matches on realpath.
  - **The hand's rule:**
    - The list is a working file in the landing's scratch only.
    - Each row is a run verified at its origin by GET, compared in memory, never printed.
    - The landing message names each marked run by landed path, landed line, kind and origin.
    - If a list must ever name anything but a verified machine number, key its digests with an HMAC whose key never enters a repository. The maker's `ponytail:` comment says the same.

**2. My probe, re-run against the cure** (`S/4710/cure/probe2.py`).

Refused cases. Each gave rc 2, no file, no directory, and no form of the run in stdout, stderr or the output tree. I searched for the run as written, its digits only, its last ten digits and its marked form.
- the five shapes: `NNN-NNN-NNNN`, `(NNN) NNN-NNNN`, `NNN.NNN.NNNN`, `+1 NNN NNN NNNN`, ten bare digits;
- my additions:
  - E.164 grouped `+44 NN NNNN NNNN`;
  - a run inside a URL;
  - a run inside a code span;
  - two runs on one line with the first listed;
  - two runs on one line with the second listed;
  - a listed run repeated on an unlisted line.

Other cases:
- **Extension path.** A file on main with an unlisted run in the new tail: rc 2, the file's bytes unchanged, the refusal naming "source line(s) 3;", and no digits printed. The fixture's one status line is its own `packages` symlink, present before the copy (checked).
- **Control.** A listed run alone: rc 0, the landed copy guard-clean, and the first line naming `line 2: probe-listed`.
- **Not refused, and not refused by the guard either** (guard on source `[]`; see A4):
  - compact E.164 `+1NNNNNNNNNN`: rc 0, the number lands unchanged;
  - a compact `tel:` URI: rc 0, the same;
  - a number split across a line break: rc 0, written as it stood.

  The cure uses the guard's own pattern and cannot refuse what the guard cannot see. C's script and `check_landing` pass these too, so this is no regression and no new path.

**3. The witness.**
- **Red against C's current script** (`COPY_REPORT` = C's file): exit 1, "Ran 7 tests in 2.465s", "FAILED (failures=12)".
  - 8 × "the script did not refuse": five shapes plus line, digest and path.
  - 2 × "the disclosure names the run's kind" and 2 × "the phone paragraph names the run's kind".
- **Green against the cure:** exit 0, "Ran 7 tests in 2.891s", "OK", all 7 `ok`.
- **The maker's five sabotages, re-run by me:**
  - never-refuse: FAILED (failures=8);
  - no-digest, no-line, no-path: FAILED (failures=1) each;
  - no-kinds: FAILED (failures=4).
- **Mine** (`S/4710/cure/sab/`):
  - **prints-source**, the refusal printing the source bytes: FAILED (failures=5, "the refusal printed the run").
  - **first-line-fixed**, extensions numbered from line 1: FAILED (failures=2).
  - **first-run-only**, the gate checking only the first refused run on a line: **stays green**. The cure's behaviour is right (finding 2 refuses both two-run cases), but no witness pins it. See A1.
  - **mkdir-early**, the directory made before the gate: **stays green**, since the witness checks only the file. See A1.
- **C's witness literal.**
  - The guard over C HEAD's `test_copy_report.py` reports one hit, line 26, `['phone']`. It is one ten-digit run. It is not one of the two verified review ids, and it equals, compared in memory, the fixture value the cure's witness now builds at run time: the witness's own made-up number, not a person's.
  - Where it is:
    - `main` (`aec4670b`): 0 files.
    - PR #316's head tree: 0 files.
    - PR #316's added bytes: absent.
    - C HEAD: that one file only, introduced by `92bec3b6`, which the pushed records ref contains (`branch -r --contains`).
  - The guard over the cured witness: `[]`. History keeps the old blob (append-only), and nothing is owed beyond the cure.

**4. The replay, by my own method** (`S/4710/cure/replay2.py`).
- **Sources.** Fresh from C at pin `9062cac4` with `git show`. The 40 map rows equal the PR's changed paths less `CHECKER_CHANGES.md`, `RETRIEVABLE-2026-09-30.md` and `HANDOFF_LOG.md` (40 = 40, none extra).
- **With no list:** exactly 2 refusals, the docket at source line 1014 and `DOOR-4710.md` at source line 110.
- **Verifying the two runs.** On each line I took the one refused run and compared it in memory with every review id from `gh api --paginate …/pulls/{302,313}/reviews` (GET).
  - Docket line 1014: one match, #313, `libration-door[bot]`, `APPROVED`, commit `d5a06693`.
  - Line 110: one match, #302, `libration-door[bot]`, `COMMENTED`, commit `33f452df`.
- **My own list.** I wrote a two-row list from those; its (line, sha256, kind) equal the maker's rows: True.
- **With my list:** 40 copied, "byte-identical to the head 38". The other two:
  - **Docket:** differs only at landed line 965, a disclosure line on both sides (+89 bytes). The new text names `source line 1014: github-review-id`. Marked lines are equal.
  - **`DOOR-4710.md`:** differs only at line 1, a disclosure line on both sides (+23 bytes). The old text's "GitHub review id" claim is gone, and the new one names the list's kind. Marked lines are equal.
- **The maker is right that your items 3 and 5 could not both hold.** Item 3 changes the disclosure's words by design, so byte-identity fails exactly on the two files that carry a mark. The landed copies stay as they are.
- **A later extension still aligns.** With `origin/main` set to `e68edeae`, the cure with no list over both sources gives rc 0, "0 bytes appended", and output equal to main's copy. The clone was reset afterwards (0 status lines).

**5. `align()` reading marks main already carries: sound, not a hole** (`S/4710/cure/smuggle.py`).
- **The fixture.** Main carries a marked non-fictional run on line 2, as if landed some other way. The guard over that line gives `[]`.
- **Results:**
  - A clean extension: rc 0, and the output is main's bytes plus exactly the new line.
  - The same run on a new line with no list: rc 2, the file unchanged.
  - A source whose run differs by one digit from main's marked run: rc 2 (align cannot rebuild the prefix).
- **Why this is sound.** `align()` only lets the tool keep bytes main already has; the tool never rewrites the prefix and never adds a run to main.
- **The real ceiling is elsewhere.** The dotted form is invisible to the landing guard, so any landing can put a dotted number on main by hand. That is a property of the mark and the guard, not of this tool.

**6. Lean and honest.**
- **Nothing added that nothing needs:**
  - `_pre` exists so a run inside a redacted address is not gated;
  - the late `mkdir` makes "nothing written" true;
  - the usage line stops a mistyped flag from silently dropping the list.
- **Ceilings the maker did not name:**
  - the guard's blindness (finding 2);
  - the dotted form's invisibility to `check_landing` (finding 5);
  - the kind word written unfiltered into main (finding 1);
  - the disclosure naming the source line, not the landed line;
  - the account name in every list's path column (finding 1);
  - two unwitnessed properties (finding 3);
  - a malformed list row stops with a traceback, exit 1, which fails closed.
- **Ceilings the maker did name:** the reversible digest, the unvalidated kind, and realpath matching.

**7. Verdict for the hand: SAFE.**
- The cured pair may replace C's and be used by the next records landing.
- **It is strictly stronger than C's script.** The one admission path it adds is the designed one, and every refusal it had is kept.
- **The next landing's maker writes a register note in `exchange/CHECKER_CHANGES.md` that must contain:**
  1. What changed. Before and after for the two files, with their sha256 (`c145ee4a…` → `41203bad…`, `4e823876…` → `7071d155…`), and table rows 1, 7 and 9 of finding 1.
  2. Exactly what the list admits and cannot admit (finding 1), and that the script checks only the match.
  3. The hand's rule for the list (finding 1): never committed, rows verified at origin by GET and never printed, the kind naming the origin, the landing message naming each marked run by landed path, line, kind and origin.
  4. The records door's added duty: re-verify every marked run in the landing's added bytes at its origin, dot removed, compared in memory, GET only, and refuse any it cannot verify.
  5. The ceilings in finding 6.
  6. That part 15's landed copies keep their old disclosure words, and that `align()` reads them (0 bytes appended, measured).
  7. The witnesses' red and green figures, the ten sabotages and their results including the two survivors (or their cure, A1), and this door's report as the answer to the bypass question.
  8. The revert path: restore the two previous blobs. That re-opens the bypass, so no phone-marked copy may land under a revert until the tool is re-cured.

## BLOCKING
**None.**

## Advisory
- **A1. Add two witnesses before the pair is committed.** The behaviour is already right; these pin it.
  - (i) Two refused runs on one line, one listed, must be refused. My first-run-only sabotage stayed green, so a regression here would silently reopen the bypass for any line that holds a listed run.
  - (ii) No directory on a refusal (my mkdir-early sabotage stayed green).
  - Both are a few lines in `MachineNumbersOnly`.
- **A2. Constrain the kind word.**
  - For example, a full match on lower-case words and hyphens plus an origin token such as the pull-request number. It goes verbatim into main's disclosure, and only the landing guard reads it.
  - Naming the origin in it is what lets a door re-verify.
- **A3. Name the landed line in the disclosure,** besides the source line, so a reader of main can find each marked run in the file they have.
- **A4. Route the guard's blindness to the phone-guard plan.** Compact E.164, compact `tel:` and split numbers pass `pii.PHONE`, this tool and `check_landing` alike. C holds an untracked brief whose name says it concerns the guard and E.164; I read only its file name.
- **A5. My own part-15 report carries one guard-refused run.**
  - `exchange/session-prepared-2026-09-25/doors/records-part-15-DOOR-4710/REPORT.md:51` in C holds the #302 review id, which I printed in full in finding 3. The guard reads `['phone']`; my full-reading report there reads `[]`.
  - Under the cure, a records landing carrying that report must list the run after verifying it at #302, or the copy is refused. It is my error of form; it is a machine number, not person data.
- **A6. Ruling 64 may want two agents.** This report answers both the ordinary question (behaviour, witness, replay) and the bypass question. If the hand reads ruling 64 as requiring two distinct agents for an instrument change, one more door is owed. I could not settle that from ruling 64's text, which I did not re-read.

## Could not verify
- Ruling 64's exact requirement (A6).
- Whether the cured pair behaves the same on CI's Linux and Python 3.12. I ran on this machine's `python3` only.
- The two lists' reversibility, beyond the arithmetic: I did not enumerate.
- The phone-guard plan's content: I did not open the brief.
- **Actions and slips:**
  - GETs to `gh api …/pulls/{302,313}/reviews` compared ids in memory and printed only PR, user, state and commit.
  - A local `--shared` clone in my scratch, with no network.
  - Two scratch scripts needed a fix after their first run: my replay script carries one dead line (never executed), and my smuggling script's first run compared against the wrong "before" state; both re-run correctly.
  - No `cd` this round.

## Closure
- **C, W2 and #316.** C is unchanged: its scripts equal HEAD, and I wrote nothing there. W2 is clean at `5d5a58eb`. #316 was not touched.
- **Left in place:**
  - my clone `S/4710/cure/rc`: clean, detached at `aec4670b`, `origin/main` reset to `aec4670b`;
  - my sources `S/4710/cure/src/`, which hold unredacted source bytes;
  - my list `S/4710/cure/machine-numbers-door4710.tsv`, which carries the account name in its paths;
  - scripts and logs: `probe2.py`, `replay2.py`, `smuggle.py`, `literal.py`, `red.txt`, `green.txt`, `sab/`, `my-copy-report.diff`.
- **Nothing else done.** No push, merge, comment, container, test suite beyond the witness, or `git stash`.

SAFE
