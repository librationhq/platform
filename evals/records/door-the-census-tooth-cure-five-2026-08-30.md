# DOOR RECORD — THE CENSUS TOOTH, CURE ROUND FIVE (2026-08-30, REFUSE)

**The artifact:** `crucible/check_census.py` sha
`7270e79a4f6b40151523581a25420d2726bdef28cd08a7f1f645ad2bbbb7aa90`, mtime
`2026-08-30 17:19:49`, **274,531 bytes, 4,487 lines** — sha, size, line count
and mtime re-read at close, **all four unchanged**. Read-only door, own worker
`SPINE_TEST_WORKER=95`, `PYTHONDONTWRITEBYTECODE=1` and `python3 -B` on every
drive, every plant and fixture outside the repo under the scratchpad. **Zero
`.pyc` written anywhere in the tree** (`find . -name '*.pyc' -newermt
'2026-08-30 17:25:00'` → empty); `crucible/__pycache__/` still holds its one
15:52 entry, byte-for-byte. `check_cites.py` untouched, sha
`1b4c09d433ed443fbb0126516278194b9618e185…`. `git status` at close carries the
same `?? crucible/check_census.py` it carried at open.

**The charge came first at the maker's own DISCLOSURES.** Ten clauses. Nine
reproduce, several of them to the digit and one to the tenth of a second. The
tenth — the disclosure the maker itself calls the sharpest open edge — is
sound, and I rule for it. **The file broke somewhere else: in the sixth face
of F50, which is reachable from the maker's own hard-link fixture by asking
one more question of it; and in the STRUCTURAL claim of Charge Two, which is
an exhaustive negative over a set the maker did not enumerate.**

---

## THE VERDICT

**REFUSE — one FATAL, one SEVERE, two MODERATE, five MINOR.**

*"**Every cure this round shipped, I broke apart and watched fail on its own
row.** F50's two conditions are separately load-bearing; M9's pin and M9's kill
are separately load-bearing; the cap denominator is load-bearing; the M9-b
timings that were wrong by a factor of fifteen last round now reproduce at
8.5 / 120.0 / 0.0 seconds on my own clock. **The maker caught a blindness in
its own fixture and the catch is real — I reverted the guard on the
confounded fixture and watched the mirror row go GREEN.** That is a maker
grading its own test rather than its own code, and it is the best thing in
the round.*

*But the guard it wrote tests `os.path.islink`, and the maker's own next
paragraph writes a HARD LINK — the face with no symlink to detect. It pointed
that hard link at the double-count face and never at the secret. **`ln .env
notes.md` is indexed, opened twice, and printed to stdout, in both regimes** —
and the maker's own instrumented-`open` case, which is what 'keeps this shut',
tests `os.path.realpath` and is therefore structurally incapable of seeing a
hard link at all. **A check whose silence and whose success are
indistinguishable, inside the case written to close the species.**"*

---

## FATAL

### F51 · A HARD LINK TO `.env` IS INDEXED, READ TWICE AND PRINTED — F50's SIXTH FACE, AND THE GUARD'S OWN INSTRUMENT CANNOT SEE IT

**The mechanism is one sentence.** `repo_files` protects the secret two ways
and both are name-shaped or symlink-shaped: `SKIP_NAMES` tests the walk
entry's NAME, and the F50 cure tests `os.path.islink(fp)`. **A hard link is
not a symlink**, so `islink` is False. **And the inode de-dup cannot fire
either**, because `.env` is skipped by name *before* the `os.stat` that would
have recorded its inode — so when the second name arrives there is nothing in
`inos` for it to collide with. *The de-dup only protects an inode the walk
actually visited under its other name; every inode whose protected name is
skipped — by `SKIP_NAMES`, by `SKIP_SUFFIXES`, by the `.git` test, by a pruned
directory — is completely unprotected under any other name.*

**(a) THE SECRET IS READ AND PRINTED.** Scratch tree outside the repo, DECOY
`.env` written by this hand (52 bytes; the real one was never opened), `ln .env
notes.md`:

```
.env      inode=27936906 nlink=2 islink=Regular File
notes.md  inode=27936906 nlink=2 islink=Regular File
```

```
INDEX: ['a.md', 'notes.md']
opens landing on the DECOY INODE (by st_dev/st_ino): 2
  ['…/sixth/t/notes.md', '…/sixth/t/notes.md']
opens landing on it by REALPATH (the maker's own rule): 0
```

Two opens on the `.env` inode — the NUL sniff and F49's strict decode — **the
same two door four counted for the symlink.** Then the sweep:

```
AMBER UNDECLARED_FOOTPRINT   notes.md:1  `nine files`
      DECOY_KEY_D5=<REDACTED> covering nine files
```

***The tool prints the contents of a `.env` to stdout.*** This is door four's
F50(a) verbatim — same crime, same output, same severity — at a path the cure
cannot reach.

**(b) IT REPRODUCES IN THE GIT REGIME, WHICH IS THE REALISTIC ONE.**
`.gitignore` naming `.env`, everything committed:

```
--- git check-ignore -v .env notes.md ---
.gitignore:1:.env	.env         (rc=0 — .env is ignored, notes.md is not)
--- SWEEP ---
AMBER UNDECLARED_FOOTPRINT   notes.md:1  `nine files`
      DECOY_KEY_D5=<REDACTED> covering nine files
  AMBER 2 … files scanned 3 of 4 indexed (0 binary skipped; git subtracted 0
  ignored files and 0 ignored directories …)
```

**Git subtracts nothing.** It is not `.env` that is linked.

**(c) `index_note` SAYS NOTHING.** The hard-link clause the maker added this
round — *"`N` extra hard-link names for a file already indexed under another
name"* — **cannot fire on this shape**, for the same reason the de-dup cannot:
`.env` never entered `out`. The full note over the tree in (a) reads
`0 binary skipped; NO git subtraction available here, so the fallback prune […]
is in force` — no hard-link clause, no symlink clause, nothing.

**(d) AND THE GUARD'S OWN CASE IS BLIND TO THE WHOLE HALF.** `self_test`'s F50
secret case grades with an instrumented `open`, which is exactly right, and
then asks the wrong question:

```python
onsecret = [s for s in seenf
            if os.path.exists(s) and os.path.realpath(s) == decoy]
```

`os.path.realpath` resolves **symlinks only**. A hard link has no symlink to
resolve, so `realpath('notes.md')` is `notes.md`. Driven above: the strict
`(st_dev, st_ino)` rule counts **2** opens on the decoy inode where the maker's
rule counts **0**. *The case that "keeps this shut" would pass, green, at full
volume, while the tool read and printed the secret.* This is the campaign's own
twin question landing inside the cure written to answer it.

**WHY THIS IS THE FILE'S OWN CONVICTED SPECIES, A FOURTH TIME.** The file's
cure comment reads: *"a symlinked FILE is never indexed and never opened,
whatever it is called — **so the stop no longer depends on the attacker
choosing the honest name.**"* It does. It depends on the attacker choosing a
SYMBOLIC link. And the maker **had the hard link in its hand** — forty lines
below the symlink guard it writes *"F50, THE FACE WITH NO SYMLINK TO DETECT. A
HARD LINK is the same double count as `ln -s a.md mirror.md`"*, builds a hard
link in the fixture, and grades it for the double count. **One of two
consequences of the same construct, in the same paragraph, in the sweep
written to find the last one-of-N.** F47 cured one of three read sites; M9
cleared `subprocess.run` on one of three defaults; F50 cleared `os.stat` on one
of two outcomes; **F51 grades `os.link` on one of two consequences.**

**DORMANT ON THIS TREE, WHICH IS THE POSTURE F48, F49 AND F50 WERE ALL GRADED
FATAL IN.** Zero symlinked files outside `.git`/`node_modules`; A/B of control
against `revA` and `revB` on the live root at 17:43:51 gives **every number
identical** — `indexed=613 findings=1928 unread=0 blind=10882`, cap note
identical, `index_note` identical. The file's own ledger printed the governing
standard on every run I made tonight: ***"Zero of them today is a property of
TODAY'S FILES, not of this tool."***

**THE FIX IS SMALLER THAN THE ONE IT TAKES FROM.** The `st_nlink > 1` gate is
already computed on every file. The skipped names simply have to claim their
inodes before the walk gets to anything else — one `os.stat` on the entries
`SKIP_NAMES`/`SKIP_SUFFIXES` match, seeding `inos` — and every other name for
that inode then falls out of the existing de-dup, **before either `open()`,
not after it** (see the MINOR below: the de-dup currently drops the name *after*
both reads). Plus one case, and the case must grade by `(st_dev, st_ino)`, not
by `realpath`.

---

## SEVERE

### S1 · THE STRUCTURAL CLAIM'S LOAD-BEARING STATISTIC IS AN EXHAUSTIVE NEGATIVE OVER A SET THE MAKER DID NOT ENUMERATE

The claim, offered as the reason a ~900-line deletion is safe:

> *"Every FATAL of the last four rounds — F44, F45, F47, F48, F49, F50, M9 —
> landed in `repo_files`, `_git`, or `main`'s argv handling. **ZERO landed in
> the shape detector (`flatten`, `struck_spans`, the four class regexes,
> `_BLIND`) in three rounds.**"*

**F44 and F45 come from `evals/records/door-the-census-tooth-cure-three-2026-08-30.md`.
That record's verdict line reads: `REFUSE — NINE FATAL.`** Its heading is
literally **`### THE NINE`**. The maker's enumeration takes two of the nine and
presents the list as exhaustive over the window those two come from.

**Two of the seven it omits landed exactly in the components the sentence names
as clean:**

> **F40 · BOTH F26 DIRECTIONS ARE ALIVE IN THE SHIPPED READER, produced by a
> CODE FENCE.** *"`_backticked` is a two-character test for a code **span**; a
> fence is not one, and **`flatten` has already destroyed the indentation** that
> identifies an indented block."*

> **F41 · THE CAP RESURRECTS EVERY STRIKE NESTED INSIDE AN OVER-CAP MIS-PAIR.**
> *"**`struck_spans`** reduces to outermost **first**, then filters by cap…
> **18 genuine nested strikes swallowed**."*

And one round further back, `door-the-census-tooth-cure-two-2026-08-30.md`'s
FATAL is **F26 · `struck_spans()` closes on any marker whose preceding char is
non-whitespace** — the third shape-detector FATAL in the same neighbourhood.

**THE NARROW HALF IS TRUE AND I CHECKED IT.** Over the three rounds
`door-the-census-cut`, `-cut-two`, `-cut-three` and the fourth
`-tooth-cure-four`, the findings are F47 (`repo_files`' index), H1 (stamps),
H2 (`_git_env`), M1–M7, F48 (`os.walk`'s `onerror`), M8, F49 (`_read_text` +
`repo_files`), M9 (`_git`), F50 (`repo_files`), M9-b, D5, L1 — **not one in
`flatten`, `struck_spans`, the four class regexes, or `_BLIND`.** That is real
and it is a genuine signal.

**THE DEFECT IS THAT THE TWO HALVES USE TWO DIFFERENT WINDOWS AND ONLY THE
NARROW ONE IS TRUE.** "The last four rounds" is stretched wide enough to reach
F44 and F45 and then narrowed back to three rounds for the clean verdict. *A
census of your own defect history is a measurement of the records you re-read,
not a measurement of the records.* This is door four's law — *"a sweep records
the outcomes it imagined, and its count of survivors is a measurement of the
sweep"* — one level up, applied to a corpus of sealed evidence instead of to a
`for` loop, and the corpus is right there on disk and enumerable.

**And it is load-bearing.** It is the statistic offered as the reason the shape
detector is cheap and the prose about it is over-invested. On the narrow window
it supports that. On the window the sentence actually claims, **the shape
detector has two FATALs and one of them (F41) is still resident code — the cap,
which this very round added three `say` cases to.** Two findings are missing
from the picture in exactly the direction that makes the recommendation look
safer.

**One further omission the same list makes:** F45's cure landed in `check` and
in `derive_grep`'s read path, not in `repo_files`, `_git` or `main`'s argv
handling — the record's own words are *"`repo_files` gets it right and counts
the error; **`check` and `derive_grep`'s twin do not**."* The substance (it is a
file-reading defect) survives; the letter does not.

---

## MODERATE

### M10 · A NAMED PATH HAS NO SECRET STOP AT ALL, AND `main` FOLLOWS SYMLINKS TO REACH IT

The stop lives in `repo_files` and nowhere else. `main`'s file branch is
`elif os.path.isfile(ap): argv_paths.append(ap)`, and `os.path.isfile` **follows
symlinks**. Driven, decoy `.env` again:

```
$ python3 -B crucible/check_census.py notes.md          # notes.md -> .env
AMBER UNDECLARED_FOOTPRINT   notes.md:1  `nine files`
      NAMED_DECOY=<REDACTED> covering nine files

$ python3 -B crucible/check_census.py .env
AMBER UNDECLARED_FOOTPRINT   .env:1  `nine files`
      NAMED_DECOY=<REDACTED> covering nine files
```

**Not FATAL, and I will defend the line.** A hand naming a path is a hand
choosing it, and the file says so explicitly at the out-of-tree guard —
*"naming a scratch file is a real use"*. The live entry condition that keeps
this above LOW is a shell glob: a hook running `check_census.py *.md` hands the
tool every symlink in the directory without any hand choosing it. **And the
cure's own sentence is false about this route too** — *"the stop no longer
depends on the attacker choosing the honest name"* — for the third time in one
paragraph, in three different ways.

### M11 · THE DELETION RECOMMENDATION FOR `derive_ast` IS PRICED AT THREE CASES AND COSTS FIFTEEN ROWS

Claimed: *"Its only users are its own three self-test cases."* Derived, by
running the harness and reading its own output:

```
$ grep -cE '^  (pass|FAIL)  .*(ast in=|ast kind=)'  selftest.txt
15
$ grep -c 'got=REFUSED: ast ' selftest.txt
15
```

**Fifteen graded rows drive `derive_ast`.** Three of them get a NUMBER out of
it (`_SERVES` → 2, `_ACTS` → 5, `console_api.py kind=routes` → 29). **Twelve
exercise its REFUSALS** — F3 rebind, F3 in-place `.add()`, F3 augmentation, F3
block-scoped binding, F6 `**`-splice, F20 `len({…})`, F20 single-arg call, F4
`partial()`, F4 cross-module call, F24 two bases, F29 `*`-splice, F29 spliced
list, plus the unknown-kind and no-such-name refusals. **The file's own header
calls the refusals the derivers' virtue** — *"six ambiguities they decline to
answer rather than answer wrong — because the refusals are their virtue."*
Three is right only under the reading "cases in which it answers"; the cost of
the deletion is fifteen.

---

## MINOR

* **"391 F/M tag occurrences" is 393.** Rule stated and run:
  `re.findall(r'\b([FM]\d+)\b', src)` → **393 occurrences, 45 distinct**. The
  distinct count is **EXACT**. So is *"32 of the 45 are told in BOTH the
  925-line header AND at the guard"*: splitting at the first `def` (line 926,
  so the header is lines 1–925, **exact**), 33 tags occur in the header, 44 in
  the body, and **32 occur in both**, to the tag. Three of four numbers exact;
  the fourth is two high — *the self-count of a file whose thesis is that a
  count is derived, not remembered*, and the maker's own joke about it (*"it has
  already gone stale twice inside this one sitting"*) is the likeliest cause.
* **"F47 appears 40 times" is 41.** `\bF47\b` → 41 occurrences, on 41 distinct
  lines, no line carrying two. There is no counting rule that reaches 40.
* **The five-revert table's "NO OVERLAP in either direction" is false by one
  row.** `F50 · …so TWO files with one claim each are TWO findings, not five`
  FAILS under **both** revA (`got=5`) and revB (`got=3`). It is an aggregate
  row over the whole fixture, so any live extra name inflates it. **The
  separation the table exists to prove still holds** — revA has four private
  rows and revB has one — but the sentence does not.
* **`~630` code lines of substrate against `125` of shape detector does not
  reproduce.** Membership taken as the maker names it (detector = `flatten`,
  `struck_spans`, `FOOTPRINT`, `COUNT`, `SITES`, `INVENTORY`, `_BLIND`;
  substrate = `repo_files`, `_git`, `git_ignored`, `_git_env`, `index_note`,
  `index_unreadable`, `_read_text`, `_globbed`, `_unread_reached`), under three
  stated rules: **physical 563 : 195** · **physical-minus-docstrings 407 : 75** ·
  **code-only (no blanks, no comments, no docstrings) 172 : 65.** The ratio the
  sentence asserts (5.0×) is reached by exactly one of the three (5.43×); the
  absolute figures by none. *Direction and rough magnitude survive; the numbers
  are not derivable as written.*
* **The printed `tests/witnesses` rule runs only from the repo root.** The
  file prints, as the thing that replaces the number,
  `files = [p for p in repo_files(ROOT) if b'tests/witnesses' in open(p,'rb').read()]`
  — `repo_files` returns **repo-relative** paths and `open` uses the cwd. From
  the repo root it answers **SIX**, correctly. From a foreign cwd:
  `FileNotFoundError [Errno 2] No such file or directory: '.claude/hooks/check-gstack.sh'`.
  One `os.path.join(ROOT, p)`. *In the one clause whose whole point is "the
  number is not the disclosure; the rule is."*
* **The inode de-dup drops a name AFTER both reads, not before.** Driven on a
  hard-linked pair `z_first.md` / `a_second.md`: the index keeps
  `['a_second.md', 'keep.md']` and the note prints the dropped name, but the
  instrumented opens are `['a_second.md', 'keep.md', 'z_first.md']` — the
  dropped twin was sniffed and decoded first. Harmless for the double-count
  face (same bytes), **and it is why the de-dup could not have saved the secret
  even if it had fired**, which is the point that matters for F51.

---

## VERIFIED TRUE — the door's own outputs

**THE SELF-ACCOUNTING REPRODUCES BY THE STATED RULES.** sha, 4,487 lines,
274,531 bytes all exact.

```
$ python3 -B crucible/check_census.py --self-test | grep -c '^  pass  '
157
$ … | grep -c 'FAIL'
0                          … and the last line reads `self-test: ALL PASS`
```

AST rule *"an `ast.Call` whose func is the `Name` `say`"* → **101**. **The
delta is derived, not asserted, and it closes:** `say` sites carrying each tag,
by the label rule (`why` string beginning `<TAG> · `) — **F50 6 · M9 3 · CAP 3 ·
L1 1**, and with CAP previously two, `6 + 3 + 1 + 1 = 11 = 157 − 146 = 101 − 90`.
*(One imprecision worth naming and not worth grading: a bare substring rule
gives CAP 4, because an F41 case contains the word "OVER-CAP". The label rule
gives 3, which is the number the maker states.)*

**F50's CURE IS TWO CONDITIONS AND BOTH ARE SEPARATELY LOAD-BEARING — DRIVEN,
NOT READ.** Six isolated copies outside the repo, each `--self-test` run from
its own directory so the control's disclosed location artefacts are visible:

| variant | pass | FAIL | rows beyond the control's two |
|---|---|---|---|
| control | 155 | **2** | both `F31` location artefacts, exactly as disclosed |
| revA — drop `os.path.islink(fp)` | 150 | 7 | **5** F50 rows: the `.env` inode, the mirror, the finding count, the out-of-tree link, `index_note` |
| revB — drop the inode de-dup | 153 | 4 | **2** rows: the finding count, the HARD link |
| revC — drop `-c core.fsmonitor=false` | 154 | 3 | **1** row: `M9 · the pin` |
| revD — bare re-raise on `TimeoutExpired` | 154 | 3 | **1** row: `M9 · the kill` |
| revE — drop the cap denominator | 152 | 5 | **3** CAP rows |

155 + 2 = **157**, which is the assertion count independently. Each of the five
cures reaches; **nothing "never reached."** revA's failing rows carry the
pre-cure crime verbatim — `got=['a.md', 'b.md', 'imported.md', 'mirror.md',
'notes.md']` and `in index: True`.

**THE SELF-CAUGHT CONFOUND IS REAL, AND THIS IS THE BEST THING IN THE ROUND.**
The maker's fixture comment records that its FIRST fixture hard-linked
`twin.md` to `a.md`, which gave `a.md` `st_nlink == 2` so the inode de-dup
silently swallowed `mirror.md` too — making the symlink row pass with the
symlink guard reverted. **I rebuilt exactly that: revA (islink arm reverted)
with the hard link moved back onto `a.md`:**

```
  pass  F50 · `ln -s a.md mirror.md` leaves ONE row for ONE inode
        want=['a.md'] and no mirror   got=['a.md','b.md','imported.md','notes.md']
```

**GREEN, with the guard it grades deleted.** With the hard link on `b.md`
where it now sits, the same row under revA is **FAIL**. *A maker grading its
own test rather than its own code, finding that the test could not fail, and
fixing the test. That is the discipline this campaign has been asking for.*

**M9-b's THREE TIMINGS REPRODUCE TO THE TENTH OF A SECOND.** Scratch repo, a
real `core.fsmonitor` hook in its own `.git/config`, three clocks off
`time.time()`, this hand, 2026-08-30 17:44 IST:

```
  pin OUT · timeout IN · hook `sleep 8`         ELAPSED   8.5s  ANSWERED 2 members, exit 0
  pin OUT · timeout IN · hook `sleep 200`       ELAPSED 120.0s  REFUSED as Unrunnable: git status
                                                               --porcelain -z did not return in 120s
  pin IN  · timeout IN · same `sleep 200` hook  ELAPSED   0.0s  ANSWERED 2 members, exit 0
```

**8.5 / 120.0 / 0.0 — the maker's three numbers, on my clock.** The false
"8.1s" is struck at **both** sites and at both it is quoted as the withdrawn
claim, never restated. *A number that could not have been measured as described
was replaced by three that were, and all three hold. The SEVERE of round four
is closed.*

**M9's THREE NEW CASES ALL FIRE, AND THE PIN CASE CANNOT PASS VACUOUSLY.** The
control arm is an unpinned `git status` against a repo whose config really
carries the hook, and the row prints its own inconclusiveness if it does not
fire:

```
  pass  M9 · `-c core.fsmonitor=false` stops git RUNNING the hook, and the
             unpinned control proves the hook fires without it
             got=unpinned True · pinned False
  pass  M9 · a git that outruns `GIT_TIMEOUT` is KILLED and REFUSED as
             `Unrunnable`  got=Unrunnable: git status --porcelain did …
  pass  M9 · …and the shrunk timeout is put back  got=GIT_TIMEOUT=120 · answered=True
```

`unpinned True` is the control firing. Reverting the pin (revC) fails exactly
this row and no other; reverting the `Unrunnable` translation (revD) fails
exactly the kill row and no other. **The kill is fired by shrinking
`GIT_TIMEOUT` to 0.001 rather than by making git slow, and the restore is
ASSERTED rather than trusted to the `finally`.**

**`subprocess.run` IS NINETEEN AND THE SPLIT IS EXACT — COUNTED BY AST, NOT
READ.** Rule: *"an `ast.Call` whose func is `subprocess.run`"* → **19 total, 1
in `_git`, 18 in `self_test`.** Every one of the 18 carries `check=True` (the
only site lacking `check=` is `_git`, which tests `returncode` itself). Exactly
two carry `timeout=`: `_git`, and one site in `self_test`. **The 17/1 split
holds:** three self-test calls touch the `m9r` repo — `git init -q`, `git config
core.fsmonitor <hook>`, and `git status --porcelain` — and only the third is a
git command that consults the hook. It is the one carrying `timeout=GIT_TIMEOUT`,
for the reason the file gives: *"the hook is mine and cannot block, but 'the
hook is mine' is exactly the reasoning M9 convicted."*

**F50's PLACEMENT AFTER `os.stat` IS DELIBERATE AND IT WORKS.** Scratch tree
with a broken link:

```
INDEX:  ['a_second.md', 'keep.md']
UNREAD: ['broken.md']
NOTE:   … 1 unreadable, not decodable as utf-8, or not a regular file; 1 extra
        hard-link name for a file already indexed under another name, dropped
        so one inode is one row: ['z_first.md']; …
```

The broken arm still raises and still lands in `unread`, exactly as the stdlib
sweep says it WANTS. **The sort-first claim holds too**: `a_second.md` was
created *second* and is the lexicographically smaller name; it survives, and
`z_first.md` is the dropped name, **printed** rather than counted.

**THE SYMLINK SKIP HAPPENS BEFORE EITHER `open()` — VERIFIED BY THE STRICT
INODE RULE, NOT BY THE MAKER'S.** Same tree plus `ln -s .env note2.md`:

```
opens on the DECOY INODE (symlink arm): 0
NOTE: … 1 symlinked file NOT indexed and never opened — a target INSIDE the
      tree is already counted under its own name, and a target OUTSIDE it is
      in no number here …
```

**THE MAKER'S NAMED OPEN EDGE IS EXACTLY AS DESCRIBED, AND THE JUDGEMENT TO
DISCLOSE RATHER THAN CURE IS CORRECT — I RULE FOR IT.** Tree with
`imported.md -> ../outside/foreign.md` carrying three matching lines:

```
===== PRE-CURE (revA) =====
$ --derive 'grep re="files" in="*.md"'
5
  a.md
  b.md
  imported.md
  imported.md
  imported.md
  derived over 4 indexed files (…)          ← ledger: files scanned 3 of 4 indexed

===== POST-CURE (control) =====
2
  a.md
  b.md
  derived over 3 indexed files (0 binary skipped; 1 symlinked file NOT indexed
  and never opened — … a target OUTSIDE it is in no number here AND IN NO
  DERIVATION: a `--derive grep` whose glob reaches such a link answers WITHOUT
  its text and does not refuse, because a link is not an unreadable file.
  That is the limit this clause exists to stop being silent about; …)
```

Both are wrong, and differently — that half of the maker's disclosure is
**TRUE**. But **the disclosure is printed in `--derive`'s own output, on the
line beside the number**, not in a docstring. That is the exact thing F47's
third part, F48's LOW and F49's *"the disclosure lives in a docstring —
invisible in the mode a door runs"* were each convicted for, and it is fixed
here. **By the file's own two-mark test this is a LIMIT, not a defect: no
silent number (the number carries the sentence naming precisely this
narrowing), and the sentence is true and precise.** The maker judged a third
parallel list and a third refusal sentence not worth it and says it may be
wrong. **It is not wrong. A third unread-like list would make an out-of-tree
symlink refuse a derivation that has nothing wrong with it, in a tool whose
last three FATALs were all about the distance between a clean headline and a
named parenthetical — and this one closed that distance in the output rather
than widening it.** *Ruled: the judgement stands. Do not cure it.*

**LIMITS 3 AND 4, RULED.** *Limit 3 — the M9 pin case's portability:* it depends
on this git honouring `core.fsmonitor` from a repo config. **Its control arm is
the entire answer** — if a git ignores the hook, `fired_bare` is False and the
row prints `INCONCLUSIVE, NOT passing` rather than a green tick. That is
already the correct shape and no further work is owed. *Limit 4 — the kill case
going vacuous on a hypothetical sub-millisecond git:* the arm shrinks
`GIT_TIMEOUT` to 0.001 s and runs a real process spawn. **A limit and not a
defect**, and one whose failure mode is a loud FAIL (`NO exception at all`),
not a silent pass. Both named rather than found: correct.

**L1 IS CURED, AND ITS CASE PLANTS ITS INPUT HONESTLY — AND IT ALSO FIRES FOR
REAL.** The case swaps only the `unread` field of the real index tuple and says
so out loud, with the reason: *"this tree has no unreadable file …, `main` is
wired to `ROOT` at import, and the alternative — `chmod 000` on a real file of
the founder's repo — is not a fixture, it is damage."* **I drove it end to end
anyway**, on a scratch tree holding one `chmod 000` file and one latin-1 file:

```
AMBER 1   instrumented 0   unread 0   files scanned 1 of 2 indexed  ——  AND
`unread 0` COUNTS ONLY THE 1 SWEPT: 2 further files never reached the index at
all, so they are in NEITHER counter and the 2 above has already shrunk by them
— named next, and `--derive` REFUSES on any of them (0 binary skipped; 2
unreadable, not decodable as utf-8, or not a regular file; …)
```

**The scope is on the headline now, not in a bracket 200 characters later.**
Door four's MODERATE is closed, on a real fixture, in the mode a door runs.

**DEVIATION 5's WITHDRAWAL IS RIGHT AND ALL FIVE REPLACEMENT DRIVES HAVE LIVE
ENTRY CONDITIONS.** Every one could have come out the other way, which is
exactly what the dead one could not:

```
(a) module run as __main__, WITHOUT -B  →  no __pycache__ created at all
(b) files mentioning `check_cites`: 31   ·  files importing it: 0
(c) crucible/__pycache__ entries: 1      (so: not compileall)
(d) check_census*.pyc anywhere in tree: 0
(e) 15:52:40–15:53:10 → crucible/__pycache__/check_cites…pyc, web/dist/,
    web/dist/index.html, web/dist/assets/index-rEseP39a.css,
    web/dist/assets/index-BuVs2mEk.js, web/tsconfig.tsbuildinfo (+ three
    packages/spine/tests/__pycache__ entries at 15:52:52)
```

**(a) is the drive that carries the argument** — it is what makes the *existence*
of the pyc evidence of an IMPORT, which is what makes (b)'s zero mean anything.
**"PROBABLE, NOT PROVEN" is the right strength of claim and I would refuse a
stronger one.** Filesystem state cannot exclude a hand typing
`python3 -c "import check_cites"`, and the three spine test pycs one second
later are a pytest collector — a mechanism that imports modules and writes
pycs, which the maker did not name and which cuts slightly against exclusivity.
*The maker claimed exactly what its evidence supports, no more, which is the
half of Deviation 5 that door four said establishes nothing.*

**THE 496 IS RETIRED CORRECTLY, AND ITS REPLACEMENT REPRODUCES TO THE DIGIT.**
The rate is derived and printed on every run:

```
  strike cap 800: 1 span REFUSED of 467 strike pairs read (longest 995 chars)
```

— which is the maker's quoted string, character for character, from my own
sweep at 17:39:24. And the whole-index reading, driven at 17:39:51:

```
WHOLE INDEX (all 613 files):  strike cap 800: 5 spans REFUSED of 503 strike
                              pairs read (longest 42629 chars)
INDEX MINUS ITS OWN FILE:     strike cap 800: 1 span REFUSED of 467 strike
                              pairs read (longest 995 chars)
```

***503 and 5, exact.*** The 496 → 503 drift is real. `496` still appears six
times in the file — **and every one of the six is stamped history describing
its own retirement**, never a live assertion, which is the disposition door
four ruled correct: *"a computation is not automatically better than a list."*

**THE THREE MINORS OF ROUND FOUR ARE ALL DISCHARGED.** `"41 stamps"` has **zero
occurrences** and no replacement number was written — *neither asserted nor
replaced*, which is the honest move. `"No number is repeated here"` survives
only as the struck quotation of itself, with the correction beside it (*"no
number here is a fresh REMEMBERED copy … 9, 12 and 13 are a HISTORY"*). And
`tests/witnesses`: **the number is replaced by a runnable rule**, the history
FOUR → FIVE → SIX is kept with its stamps, and the maker predicts SEVEN when
the answering record lands. **I ran the rule at 17:39:01 and it answers SIX**,
naming `crucible/check_census.py` and five door records. *This record makes it
seven, exactly as forecast.*

**CHARGE TWO's DERIVABLE HALF, DERIVED.**

* ***"2,509 of 4,487 lines are prose — 56%" — EXACT.*** My first rule (all
  docstring lines + all full-line comments) gives 2,585 / 57.6%. **The maker's
  rule is the more conservative one and it lands on the digit:** non-blank
  docstring lines + comment lines excluding the shebang = **2,509 / 55.9%**.
  Both rules agree on the finding; the maker's is the one that under-counts its
  own case. Complement: **1,766 lines (39.4%) are code**, 136 blank.
* ***"the 925-line header" — EXACT.*** The first `def` is at line 926.
* ***"32 of 45 told in BOTH" — EXACT*** (see MINOR for the occurrence count).
* ***"`derive_ast` and its four helpers, 225 lines" — EXACT.*** `derive_ast` 61
  + `_derive_set` 50 + `_derive_calls` 57 + `_literal_members` 49 + `_dedup` 8
  = **225** physical lines.
* ***"5 CENSUS specs across its whole index excluding its own file: 2 `grep`,
  3 `files`, 0 `ast`" — EXACT, and I re-derived it by running the file's own
  reader over its own index of 613:***

```
CENSUS seatings outside its own file: 5
    door-the-census-tooth-cure…md      | CENSUS `grep … unit=files` = [`a.py`]
    door-the-census-tooth-cure…md      | CENSUS `grep … unit=files` = 1
    door-the-census-tooth-cure-two…md  | CENSUS `files ref=worktree` = 13
    door-the-census-tooth-cure-two…md  | CENSUS `files ref=HEAD` = 0
    door-the-census-tooth-cure-two…md  | CENSUS `files reff=HEAD` = 0
by deriver: {'grep': 2, 'files': 3}
```

  All five sit inside door records over this tool's own cure rounds. **Zero
  `ast`. Zero anywhere else in 613 files.**
* ***"Six of this round's seven findings were sentences, not code" — TRUE under
  the rule "where the DEFECT was", 4-of-7 under "where the CURE landed".***
  Round four returned F50, M9-b, D5, L1 and three MINORs. Only F50's defect was
  in code. But M9-b's cure required three new cases, L1's required a new ledger
  clause, and F50's a guard — so three of the seven cost code to close. Both
  readings are defensible; the maker should say which it means.

---

## THE EXHAUSTIVE NEGATIVE — RULED, AND THEN BEATEN

**THE MAKER'S DISCLAIMER IS THE CORRECT FORM AND IT IS ADEQUATE AS FAR AS FORM
GOES.** *"I did not sweep for a sixth face of F50 and I am not claiming there
are five… A count of the faces I found is not a count of the faces."* That is
door four's own closing law, adopted verbatim and applied to the maker's own
work in the same night it was written. **A door cannot ask for more than that
in a sentence.**

**AND IT DID NOT SAVE THE FILE, WHICH IS THE POINT.** The sixth face is F51
above, and it was reachable from the maker's OWN fixture: the hard link is
already there, already `os.link`ed, already graded — for the cheap consequence.
***The honest disclaimer is necessary and it is not sufficient. What closes a
face is a drive, and the drive the maker had already built was pointed at the
double count.*** The right closing sentence for a face sweep is not *"I did not
sweep"* — it is the enumeration itself: **the two link types × the four things a
link's target can be (a tree file, an out-of-tree file, a skipped name, a
missing target) is an eight-cell table with fewer cells than this file has
`say` sites, and seven of the eight are now graded.** *An exhaustive negative
over a set you can draw as a table is not a form. It is a proof, and this one
was one table away.*

---

## THE TWIN QUESTION — APPLIED TO EVERY CASE THIS ROUND ADDED

***Is this a check whose SILENCE and whose SUCCESS are indistinguishable?***
Eleven new rows, every entry condition driven:

| new case | fires? | the value that proves it |
|---|---|---|
| F50 · `.env` symlink not indexed, inode never opened | **yes** | `in index: False · opens 0`, and revA turns it to `in index: True` |
| F50 · mirror leaves one row | **yes** | revA → `['a.md','b.md','imported.md','mirror.md','notes.md']` |
| F50 · two files, two findings | **yes** | revA → 5, revB → 3, control → 2 |
| F50 · out-of-tree link not in the denominator | **yes** | revA → `imported.md` present |
| F50 · `index_note` names them, no exhaustive claim | **yes** | revA → the pin sentence returns |
| F50 · hard link dropped by name AND named | **yes** | revB → `twin.md indexed: True` |
| M9 · the pin, with its control arm | **yes** | `unpinned True · pinned False`; revC fails it alone |
| M9 · the kill | **yes** | `Unrunnable: …`; revD fails it alone |
| M9 · the timeout restored | **yes** | `GIT_TIMEOUT=120 · answered=True` |
| CAP · three denominator rows | **yes** | `1 of 1`, `1 of 2`, `nothing of 0`; revE fails all three |
| L1 · the headline names both sets | **yes** | planted honestly, **and driven end-to-end on a real tree** |

**Not one of the eleven can pass over nothing.** That is a clean sheet on the
question that found seven defects in one night across this campaign — **and it
is why F51 had to be found by building a shape the cases do not cover, rather
than by breaking one of them.**

---

## THE TWO PROPOSED DELETIONS — RULED

### (i) REPLACE `derive_ast` WITH A ONE-LINE `Unrunnable` — **REFUSED.**

The measurement is real: **0 live `ast` specs in 613 files**, and `derive_ast`'s
branches have hosted F3, F4, F6, F20, F24 and F29. But three things stand
against the inference, and the third is decisive.

1. **It measures ADOPTION, not REACH — and this file already convicted that
   inference, in the same breath, on every run.** `instrumented 0 … Zero of
   them today is a property of TODAY'S FILES, not of this tool.` A deriver with
   no users on the day it landed is the argument the maker itself answered when
   it kept the seating through THE CUT. The `grep` deriver has **two** live
   specs and the `files` deriver **three**, all five inside door records about
   this tool. By this measure the whole instrument has five users and they are
   all its own audit trail.
2. **The price is fifteen graded rows, not three** (see M11), twelve of them
   refusals — the half the file calls "their virtue."
3. **It deletes two of the three shapes the founder ordered.** The ruling this
   file exists to execute is *"Build it — the three shapes"*: a footprint, an
   **edge inventory** and a **site count**. `ast kind=set` is the edge
   inventory. `ast kind=calls` is the site count. `grep … unit=files` cannot
   answer *"how many members does `_ACTS` have"* and the file spends a page
   explaining why — *"the census a grep provably lies about."* **Deleting
   `derive_ast` leaves one shape of three and a header that still advertises the
   other two at two separate sites.**

*And the mass argument does not support it either:* of the 225 lines, **161 are
code and only 64 are prose.** The deletion buys almost none of the prose the
recommendation is about, and spends most of the reach.

**What IS supported, and is smaller:** `ast kind=calls` is the branch with the
worst conviction record (F4, F24) and the least defensible semantics, and it is
the one branch whose job `grep … unit=sites` can approximately do. If anything
goes, it is that branch, on its own measurement — not the deriver.

### (ii) TELL EACH FINDING'S HISTORY ONCE AT THE GUARD, POINTERS ELSEWHERE — **TAKEN, WITH TWO AMENDMENTS.**

**The measurement is sound and it is the maker's own convicted mechanism.** I
derived it: **32 of 45 tags are told in both the header and at the guard.** And
the file diagnosed its own worst SEVERE with exactly this sentence — *"It was
written in TWO places, which is exactly how M9-b's 8.1s survived"* — and then
said it again about the 496: *"a figure written twice is how the 8.1s survived."*
**A file that has twice identified duplication as the mechanism by which a false
sentence survives, and that carries 32 duplicated finding-histories, should
believe itself.** The prose is 56% of the file and six of seven findings last
round were sentences: **the mass and the defects are in the same place.**

**Amendment one — execute it by a RULE, not a TARGET.** "~900 lines" is a
remembered number in a file whose entire thesis is that a countable claim is
derived or it is remembered, and I could not derive it. **Note what it is
arithmetically: the header is 925 lines. A ~900-line saving is, to within 3%,
the deletion of the entire header.** That is a far larger claim than "make the
duplicates pointers," and it should be argued in those terms or the number
should be dropped. The rule to execute instead: *for each of the 32 doubled
tags, the telling lives at the guard and the header keeps one line and a
pointer* — then **measure what came out and print it**, rather than promising a
figure in advance.

**Amendment two — do not touch the thirteen single-sited tags.** Derived: one
tag (`F37`) is told only in the header, twelve (`F5`, `F9`, `F10`, `F12`,
`F13`, `F15`, `F35`, `M2`, `M5`, `M6`, `M7`, `M8`) only at the guard. **There is
no duplication to remove there and cutting them is pure loss of reach.** The
rule must be *"delete the second telling"*, never *"delete until the file is
shorter."*

**And one thing must survive the cut intact, or the deletion costs more than it
saves:** the header is where a reader who has not read the code learns what the
tool cannot see. The three LIMITS, the RATIO's method, `BLIND_PRECISION`'s
sample and the `index_note` widening clause are **not finding-history** — they
are the disclosure, and the disclosure is the product.

---

## THE FINDING THAT OUTRANKS THE FINDINGS

*"**The maker was asked whether this file's reach is worth what it costs, and
it answered with seven statistics. I derived six of them and six of them hold —
2,509 prose lines to the digit, a 925-line header to the line, 32 of 45 tags
doubled to the tag, 225 lines of `derive_ast` to the line, five live CENSUS
specs to the seating. The seventh is the one the recommendation rests on, and
the seventh is an exhaustive negative.**"*

*"That is this campaign's signature arriving one level up. Round four's law
was **a sweep records the outcomes it imagined, and its count of survivors is a
measurement of the sweep, not of the class.** This round the sweep is not over
a `for` loop — it is over the maker's own sealed defect history, a corpus that
is on disk, enumerable, and quotable. **`REFUSE — NINE FATAL` is the fourth
line of the record F44 and F45 come from. The list names two.** A census of
where your defects have lived is a measurement of the records you re-read."*

*"And the shape of the error is the shape it has been for six rounds: **not a
wrong number, a wrongly-closed set.** F47's cure reached one of three read
sites. M9 cleared `subprocess.run` on one of three defaults. F50 cleared
`os.stat` on one of two outcomes. **F51 grades `os.link` on one of two
consequences — in the paragraph that introduces `os.link`.** And S1 counts one
window's fatals against another window's clean bill. Every one of them is a
maker who reached the right construct and asked it one question fewer than it
had answers."*

*"**The one place the maker held the line is worth saying as loudly as the
FATAL, and it is a different place from last round's.** It caught a blindness
in its own FIXTURE — that the inode de-dup was silently covering the symlink
guard, so the mirror row would have gone green with the guard deleted — and it
moved the hard link to a second file to separate them. **I rebuilt the
confounded fixture and watched the row pass with the guard reverted, exactly as
disclosed.** Nobody made it look there. It is the only instance in five rounds
of a maker applying the twin question to its own proof rather than to its own
code, and it is the discipline that would have caught F51 if it had been asked
once more: *what else does this hard link do?*"*

*"**And the disclosure it chose over a cure is the right call, which is worth
recording because doors on this campaign have graded four disclosures FATAL.**
The out-of-tree symlink now answers without its text and does not refuse — and
the sentence saying so is printed beside the number, in `--derive`, in the mode
a door runs. F47's third part, F48's LOW and F49's *'the disclosure lives in a
docstring'* were each convicted for the opposite. **The file finally put a
disclosure where the number is. That is the fix those three rounds were asking
for, and it landed in the one place nobody graded it.**"*

---

## DISPOSITION (the door's)

**Three edits, and the first is smaller than the cure it corrects.**

1. **Seed the inodes of the skipped names.** `os.stat` the entries `SKIP_NAMES`
   / `SKIP_SUFFIXES` / `.git` match and put `(st_dev, st_ino)` into `inos`
   **before the walk indexes anything else**, so every other name for a
   protected inode falls out of the de-dup that already exists — **and falls out
   before either `open()`, which the current de-dup does not.** One case, graded
   by `(st_dev, st_ino)`.
2. **Re-grade the F50 secret case by inode.** `os.path.realpath` cannot see a
   hard link; the assertion that "keeps this shut" is blind to half the class it
   names. Two words.
3. **Restate the structural claim on the window it is true on**, or enumerate
   the window it claims. *"Zero shape-detector FATALs in the three rounds since
   THE CUT"* is TRUE, derivable from the sealed records, and strong enough to
   carry deletion (ii) on its own. *"Every FATAL of the last four rounds"* is
   not, and F40 and F41 are why.

**Deletion (ii) is right and should be taken by rule. Deletion (i) is wrong and
should not.** The reach the file has is in the derivers and in the disclosure;
the cost it has is in telling the same story twice. **Cut the second telling,
not the third shape.**

**And the corollary this round earned, which is for every instrument in this
campaign and not only this file:** *a maker's account of where its own defects
have lived is a claim about a corpus that is on disk. It is the one exhaustive
negative in this campaign that can be closed by reading, and it is the one that
was closed by remembering. **Count the records, or name the ones you read.***
