# DOOR RECORD — THE CENSUS TOOTH, CURE ROUND SEVEN (2026-08-30, REFUSE)

**The artifact:** `crucible/check_census.py` sha
`5c2c2f13be3f7c92dd33d3e041c0b5fd27270d7f81f646a0931de27a6701ec9e`, mtime
`2026-08-30 19:58:13`, **322,140 bytes, 5,190 lines** — sha, size, line count and
mtime re-read at close, **all four unchanged**. Read-only door, own worker
`SPINE_TEST_WORKER=101`, `PYTHONDONTWRITEBYTECODE=1` and `python3 -B` on every
drive, every decoy, fixture and revert copy outside the repo under this
session's scratchpad. **Zero `.pyc` written anywhere in the tree**
(`find . -name '*.pyc' -newermt '2026-08-30 20:00:00'` → empty);
`crucible/__pycache__/` still holds its one 15:52 `check_cites` entry,
byte-for-byte. Every §22 sentinel re-hashed at close and **all eleven are
unmoved**, `check_cites.py` included (sha `1b4c09d433ed443fbb0126516278194b9618e185…`).
Nothing under `packages/spine/**` was touched and no
`door-the-unicode-*` record was opened. **The real `.env` was reached by
`os.stat` and by nothing else** — the one measurement I took of it is
`(st_dev, st_ino, st_nlink, islink)`, and `os.stat` opens nothing. Every decoy
in this record is a fake value of my own writing in a tempdir, and every printed
value is redacted.

**The charge came first at the maker's own disclosures.** Twelve clauses.
**Eleven reproduce, most of them to the digit, several to the row, and two to a
count I could only recover by finding the exact rule the maker used.** One —
disclosure 7's own measurement of which needles a swept file can forge — is
**false in one third of itself, and the false third is the one that names the
row.**

**And then the round broke where it asked to be looked at.** Charge Two's
unshipped proposal (f) does not close the cell it was written for, and I drove
that. Charge Three asked for a ninth face and **there is one**: it is an
instantiation of the very structural class the maker defined, built out of the
shape the maker itself discovered one round earlier, and **the tool prints the
key line and the sentence "NOT indexed and never opened" in the same output.**

---

## THE VERDICT

**REFUSE — one FATAL, one SEVERE, two MODERATE, five MINOR.**

*"**This is the strongest round of the seven and I want the first paragraph to
say so.** It refuted its own door's disposition with a drive rather than an
argument, and the refutation is correct — I re-drove both halves and my
predecessor was wrong. It cured M12 by DELETION, which is the second time this
maker has removed a mechanism rather than adding a fourth condition beside it.
It dropped three figures rather than restate them, and they are gone from the
file — I checked, `693`, `228`, `72 code` and the word `substrate` occur ZERO
times. It disclosed an in-the-wild contamination of its own controls and rebuilt
them, and the published matrix is provably from the clean run. It disclosed two
rows it could not cure and said why. **And it declined to ship the option it
spent its Charge Two arguing for.** Every one of those checks out.*

*But the sentence that closes disclosure 7 says which needles a swept file can
forge, and it is wrong about `'RATIO'`. Remove `RATIO` from the tool's own
ledger print and the row named **`THE LEDGER · every run prints the ratio`**
passes green — while its own `got` column displays `False`. The assertion and
the display disagree and only the display is right.*

*And the ninth face is a `.env` DIRECTORY behind a symlinked directory.
`envs/production` is not a symlink, has `st_nlink == 1`, folds to no protected
name, and resolves to the same bytes `stop_reason` refuses under
`.env/production`. A shell glob reaches it with no hand choosing anything. **The
tool reads it, prints its key line, exits 0, and on the line below prints
`2 × a protected name in its path: ['.env/production', 'prod.env/staging'] — 2
files NOT indexed and never opened`.** The seventh face was the `.env`
DIRECTORY. The ninth face is the same directory, one symlink away."*

---

## FATAL

### F53 · A SYMLINKED DIRECTORY STANDING IN FOR A `.env` DIRECTORY — THE NINTH FACE, WITH NO CASE VARIANT, NO HARD LINK AND NO HAND CHOOSING THE SECRET

**The mechanism is one sentence.** `stop_reason`'s name arm tests the folded
components of `os.path.normpath(path)` — a **lexical** normalisation — while the
kernel resolves the path through symlinks. `os.path.islink` is asked about the
**final component only**. So a symlink whose target is a `.env` *directory*
gives every file under it a path that spells nothing protected, is not a link at
its own name, and has exactly one directory entry.

**(a) THE STOP CONTRADICTS ITSELF ON ONE INODE, WHICH IS F52's SENTENCE ONE
ROUND ON.** Fixture outside the repo, decoy of my own writing, no hard link, no
case variant:

```
islink(envs/production) : False    nlink: 1
normpath components     : ['…', 'envs', 'production']
stop_reason('.env/production') -> 'a protected name in its path'
stop_reason('envs/production') -> ''                              <<<
```

**Same bytes. One path refused, one path read.**

**(b) A SHELL GLOB REACHES IT, AND THE TOOL PRINTS THE KEY AND THE DENIAL IN THE
SAME OUTPUT.** Two decoys, one under a `.env/` directory (the `SKIP_NAMES` arm)
and one under a `prod.env/` directory (the `SKIP_SUFFIXES` arm), each behind an
ordinary symlink:

```
$ python3 -B crucible/check_census.py envs/* envs2/*
AMBER UNDECLARED_FOOTPRINT   envs/production:1  `nine files`
      DK_<REDACTED> covering nine files
AMBER UNDECLARED_FOOTPRINT   envs2/staging:1  `eight files`
      DK_<REDACTED> covering eight files
  UNDECLARED_FOOTPRINT   2
  AMBER 2 … 2 of 2 indexed (0 binary skipped; 2 symlinked directories NOT
  followed …; 2 × a protected name in its path: ['.env/production',
  'prod.env/staging'] — 2 files NOT indexed and never opened, because this walk
  cannot say what they are from the name it holds; …)
exit=0
```

***The ledger asserts the two files were never opened, four lines under the two
lines in which it printed their contents.*** Both arms leak. `exit 0`.

**(c) IT IS NOT M10's "A HAND NAMING A PATH IS A HAND CHOOSING IT", AND THAT IS
WHY IT IS FATAL RATHER THAN MODERATE.** M10 was graded MODERATE at round five on
the ground that a hand naming `.env` is a hand choosing the secret — and this
maker then CURED it, shipping **six** `M10` rows that refuse `.env`, `prod.env`,
`lane/.env/production` and `case/.ENV` when a hand names them, all six of which
I drove red on revert R4 at round six. **Here the hand names `envs/production`,
which is not the secret's name and does not look like one, and a hook running
`check_census.py envs/*` or `*/*` names nothing at all.** The file's own
docstring is the standard I am applying: *"**THE ONLY SECRET STOP IN THIS FILE,
AND EVERY ENTRY POINT GOES THROUGH IT**: the walk (`repo_files`), a path a hand
names, **a shell glob a hook expands**, and every deriver."* The glob is one of
the four entry points the stop claims, and the stop is not on it.

**(d) FIVE VARIANTS, ALL DRIVEN, ALL THROUGH `_read_text` — the one place every
deriver and `check` open a file.**

| path | `stop_reason` | `_read_text` |
|---|---|---|
| `.env/production` (own name) | `'a protected name in its path'` | refused |
| `envs/production` (symlinked dir) | `''` | **READ** |
| `envs_chain/production` (symlink→symlink→dir) | `''` | **READ** |
| `lane/../envs/production` (`..` through it) | `''` | **READ** |
| `envs/./production` | `''` | **READ** |
| out-of-tree `ext/production` | `''` | **READ** |

**(e) WHAT IS *NOT* OPEN, SAID AS LOUDLY AS WHAT IS.** The **walk does not reach
it**: `os.walk` runs with `followlinks=False` and `repo_files` counts and names
symlinked directories rather than descending them, so a bare
`check_census.py` on this fixture indexes nothing under `envs/` and its ledger
says `2 symlinked directories NOT followed`. **`--derive` does not reach it
either** — `_globbed` runs over `repo_files`, so
`--derive 'grep re="nine files" in="envs/production"'` **REFUSES** with the
index sentence, driven. The blast radius is exactly the `main` path-argument and
glob entry, which is the entry the maker cured M10 for.

**(f) THE PROPOSAL ON THE FOUNDER'S DESK DOES NOT CLOSE IT EITHER.** I built (f)
(seed `(st_dev, st_ino)` from the declared names before the walk) and ran the
same fixture: **byte-identical output, key line printed.** (f) seeds *names*, and
these bytes are protected by their **parent's** name, not their own —
`production` is not a declared name, so its inode is never in the seed set.
**The unshipped answer misses the ninth face for a reason that is structural,
not incidental.**

**WHY THIS IS THE FILE'S OWN CONVICTED SPECIES, A SIXTH TIME.** F47 cured one of
three read sites. M9 cleared `subprocess.run` on one of three defaults. F50
cleared `os.stat` on one of two outcomes. F51 graded `os.link` on one of two
consequences. F52 tested `SKIP_NAMES` on one of sixteen spellings. **F53 asks
`islink` about one of N components**, in the same `if` block where the file
already writes *"TESTED BEFORE `os.stat`, WHICH FOLLOWS THE LINK — the question
here is what the NAME is, not what it resolves to."* That comment is correct
about the final component and silent about every other one, and the seventh face
— the maker's own — established that **every component matters**. The fold was
applied to all components; the link test was not.

**DORMANT ON THIS TREE, WHICH IS THE POSTURE F48, F49, F50, F51 AND F52 WERE ALL
GRADED FATAL IN.** This repo has zero symlinked directories today
(`symdirs=0`, driven, index 616). The file's own ledger prints the governing
standard on every run: ***"Zero of them today is a property of TODAY'S FILES,
not of this tool."***

**THE FIX IS ONE LOOP, IT COSTS THE SUITE NOTHING AND THE TREE NOTHING, AND I
DROVE IT.** Test the folded components of the **resolved** spelling as well as
the lexical one:

```python
    def _folded(p):
        return [c.lower() for c in p.split(os.sep) if c]
    for spelling in (os.path.normpath(path), os.path.realpath(path)):
        if any(c in SKIP_NAMES or c.endswith(SKIP_SUFFIXES)
               for c in _folded(spelling)):
            return 'a protected name in its path'
```

```
$ python3 -B check_census.py --self-test        # isolated copy, cure applied
exit=1 pass=171 FAIL=2        ← identical to the isolated control, to the row
$ python3 -B crucible/check_census.py envs/* envs2/*     # the same glob
UNREAD envs/production: OSError — this tool did not read it…
UNREAD envs2/staging:  OSError — this tool did not read it…
  AMBER 0 … unread 2
```

Live tree with the cure: **index 616, binary 2, git 2 files / 22 directories,
unread 0, symlinked dirs 0, stopped 0** — every field identical to the shipped
file. It over-refuses if the repo's own *resolved* path has a `.env` component,
which is the same hammer this file already accepts out loud, in writing, for the
lexical component test.

---

## SEVERE

### S1 · `THE LEDGER · every run prints the ratio` PASSES OVER A RUN THAT DOES NOT PRINT THE RATIO — AND THE ROW'S OWN `got` COLUMN ALREADY COMPUTES THE RIGHT ANSWER

The disclosure, in the file, at the twin-question sweep:

> *"MEASURED, 2026-08-30 19:52 IST … `'unread 0'` and `'COUNTS ONLY THE'` are
> **already printed out of this file's own SOURCE** … Below, `'blind'` is
> content-printed and **`'RATIO'` and `'strike cap'` are not.** ***So neither row
> is vacuous today.***"*

**TWO THIRDS OF THAT MEASUREMENT ARE EXACT AND I RE-DROVE THEM.** Deleting the
whole `——  AND unread N COUNTS ONLY THE …` clause from the ledger f-string
reddens **L1** and nothing else (`170/3`). Deleting `print(f'  {cap_note()}')`
reddens **THE LEDGER** and nothing else (`170/3`). And with each clause deleted,
`'unread 0'`, `'COUNTS ONLY THE'` and `'blind'` **still appear** in the captured
run, from this file's own source through the 150-character note window, while
`'1 further file never reached the index at all'`, `'in NEITHER counter'` and
`'strike cap'` do not. **Six of seven needles land exactly where the maker says.**

**AND `'RATIO'` IS THE SEVENTH, AND IT IS CONTENT-PRINTED.** One character
changed in the ratio f-string — `RATIO {…:.1f}x` → `RATI0 {…:.1f}x`, so the
tool's own label is gone and nothing else moves:

```
$ python3 -B check_census.py --self-test
exit=1 pass=171 FAIL=2          ← identical to the control
  pass  THE LEDGER · every run prints the ratio and the cap cost
        want=RATIO, blind and cap on the ledger   got=False
```

***The row passes. Its `got` column reads `False`.*** `got` is
`bool(re.search(r'RATIO [\d.]+x', out))` — the correct test, already written,
already run, already displayed — and the assertion beside it is
`'RATIO' in out`, which this file's own 5,190 lines of source satisfy on every
run through the note window.

**THIS IS THE CAMPAIGN'S TWIN QUESTION LANDING INSIDE THE ANSWER TO IT, FOR THE
SECOND CONSECUTIVE ROUND.** M12 was *"two red rows went GREEN on a filename"* and
was graded MODERATE because its entry condition was a deliberately ledger-named
file that no honest tree has. **This one has no entry condition at all.** It is
live on the shipped file, in the isolated control, on every run tonight, and the
sentence it guards is the file's own finish line: *"THE LEDGER PRINTS THE RATIO,
ALWAYS. That is the finish line the door named, and a run that stopped printing
it would be a shape detector that had stopped saying how much it cannot see."*
**A run that stopped printing it passes.**

**THE CURE IS ONE EXPRESSION AND IT IS ALREADY IN THE FILE, IN THE DISPLAY SLOT.
DRIVEN BOTH WAYS:**

| variant | pass / FAIL | `THE LEDGER` |
|---|---|---|
| shipped | 171 / 2 | pass |
| shipped, `RATIO` removed from the print | **171 / 2** | **pass** — `got=False` |
| `say(bool(re.search(r'RATIO [\d.]+x', out)) and …)` | **171 / 2** | pass — no cost |
| that cure **+** `RATIO` removed from the print | **170 / 3** | **FAIL** |

**Not FATAL, and I will defend the line.** It is `self_test`-only; no production
path depends on it; nothing leaks. It is SEVERE because it is **not disclosed —
it is mis-disclosed**, in the round's own new sweep, in the direction that makes
a row look safer than it is; because the row it hollows out is the one the file
names as its finish line; and because the cure costs nothing and the file had
already written it down four characters away.

---

## MODERATE

### M14 · PROPOSAL (f) DOES NOT CLOSE `/dev/fd/N`, AND IT FAILS FOR THE SAME DOMAIN MISMATCH THIS ROUND WAS WRITTEN TO CORRECT

The claim, from Charge Two, offered as (f)'s whole justification:

> *seed `(st_dev, st_ino)` from the declared names before the walk and refuse any
> path whose stat matches — closing `.ENV`, `/dev/fd/N`, hard link, symlink and
> case fold **for one reason, because the rule's domain finally matches the
> harm's**.*

**I BUILT (f) AND DROVE IT.** Seeded from the folded declared names over ROOT,
tested after `st_nlink`, one new arm. Cost: **171 pass / 2 FAIL, identical to
the control**, index **616** on the live tree, all fields unchanged. Then the
cell it was written for, on a decoy `.env` with `st_nlink == 1` and no link of
any kind:

```
stat('.env')      = (16777232, 28029142)
stat('/dev/fd/N') = (2065550142, 28029142)   pair equal: False   ino equal: True
stop_reason('/dev/fd/N') -> ''
_read_text('/dev/fd/N')  -> READ 35 chars   <<< SECRET REACHED >>>
```

***macOS's `fdesc` filesystem re-exports the target's inode number under its own
device.*** `st_ino` matches; `st_dev` does not; **the pair does not match and the
arm does not fire.** (f) reads the secret exactly as the shipped file does.

**AND IT IS THE ROUND-SIX LAW, VIOLATED IN THE PARAGRAPH THAT CITES IT.** The
header law this round wrote into the file, in four places, says: *"before closing
a class with `st_nlink`, `islink`, `realpath` or `samefile`, write down what the
function's ARGUMENT is and what the definition's SUBJECT is, and check they are
the same kind of thing."* `(st_dev, st_ino)` is an identity **within one
filesystem namespace**. `/dev/fd/N` is *the* example, named by this same round,
of a **synthetic namespace**. The maker replaced "counts entries, takes a path"
with "identifies within a namespace, takes a cross-namespace path" — **the same
error, one layer down** — and the escape is a vice: `st_ino` alone would match,
and `st_ino` alone is precisely the loose rule this campaign forbade at round
five in favour of the strict pair.

**AND (f)'s NEW ARM IS UNREACHABLE ON TOP OF THE SHIPPED ARMS.** For it to fire,
a path must (i) fold to no protected name, (ii) not be a symlink, (iii) have
`st_nlink == 1`, and (iv) stat into the seed set. (iv) says the bytes are a
declared secret; (iii) says exactly one directory entry reaches them; the seed
pass found them **through that entry**, whose name is by construction a declared
name; and (ii) says the path's own last component is that entry — which (i) then
refuses. The only escape is a different namespace, where (iv) fails on `st_dev`.
**On one filesystem the arm cannot fire; off it, it cannot match.** I drove every
alias shape I could build — hard link in tree, hard link to an out-of-tree
secret, symlink, copy, `/dev/fd/N`, symlinked directory — and **the (f) arm never
fired once**; every refusal came from an arm that already ships. *The empirical
half of that is driven; the closing construction is an argument, and I flag it as
one.*

**MODERATE and not SEVERE, for the reason the maker earned:** it is labelled NOT
SHIPPED and **explicitly NOT DRIVEN**, and saying so is the disclosure this
campaign exists to produce. The grade is for handing a founder a design whose
one-sentence justification is false in the cell it names first.

### M15 · THE `.GIT` EXCEPTION IS UNDER-SCOPED BY AN ORDER OF MAGNITUDE, AND ONE OF ITS THREE REASONS IS FALSE AS WRITTEN

The disclosure names the defect honestly and refuses to call it cleared —
*"Naming a defect is not curing it — this file's own sentence — so this is a
disclosure carrying a debt, not a clearance."* **That posture is right and I am
not grading the posture.** I am grading the two things inside it.

**(a) THE SCOPE IS `config`; THE REALITY IS THE WHOLE DIRECTORY.** Driven, four
fixtures:

```
git init; mv .git .GIT   →  index holds 22 paths under .GIT/
  ['.GIT/COMMIT_EDITMSG', '.GIT/HEAD', '.GIT/config', '.GIT/description',
   '.GIT/hooks/…', '.GIT/info/exclude', …]
  opens on .GIT/config's inode: 3   (NUL sniff · strict decode · sweep)
```

`.GIT/config` is one of twenty-two. `COMMIT_EDITMSG`, `logs/`, `packed-refs` and
`info/exclude` are text, are indexed, are swept and are eligible to produce
findings whose note windows echo their content. **And it reproduces in BOTH
regimes** — with no git at all, and with a working repository, because git itself
resolves `.GIT` on this case-insensitive volume, so `git ls-files` runs normally
and simply never names its own directory as ignored.

**(b) THE CREDENTIAL DOES PRINT, AND I DROVE THE CEILING RATHER THAN ASSERTING
IT.** The note is bounded to the containing line, so a credential on the line
*above* a countable claim is read but not echoed. On the same line — legal git
config, `#` comments are permitted anywhere — it prints:

```
AMBER UNDECLARED_FOOTPRINT   .GIT/config:4  `nine files`
      url = https://ci:DECOY_TOKEN_<REDACTED>@git.example.invalid/t/a.git # nine files
```

**(c) REASON TWO IS FALSE AS WRITTEN.** *"a `.GIT` directory cannot coexist with
`.git` on this volume and git writes `.git`, so no ordinary tree presents the
shape."* The first half is true. The conclusion is not: `git init && mv .git
.GIT` produces a **fully working repository** whose git directory is stored as
`.GIT` — driven above, 22 paths indexed, git regime active — and so does any
archive unpacked from a case-sensitive origin. The honest sentence is *"no tree
**git itself created** presents the shape."*

**(d) REASONS ONE AND THREE HOLD, AND REASON ONE IS STRONGER THAN STATED.** A
fold on the prune costs recall in the no-git regime — `Dist/`, `Build/`, `Venv/`
would start disappearing — and the prune is the one narrowing in `repo_files`
that is **neither counted nor named** (`if d in prune: continue`, no counter).
So folding the prune trades a **loud** failure (sweep wider, everything counted
on the ledger) for a **silent** one, in a tool whose whole doctrine is that a
narrowing must be named. *That is a better argument than the maker made for it.*
And reason three is the right one: the prune is a speed prune, the read gate is
`stop_reason`, and curing a security hole in a speed prune is F47's convicted
crime.

**MY RULING ON THE CHARGE'S QUESTION — IS IT A FATAL WEARING A DISCLOSURE? NO,
AND HERE IS THE DERIVATION.** F52 was FATAL because (i) the walk found it, (ii)
the file was a working secret under its honest consumer's name, and (iii) the key
line printed unconditionally. For `.GIT`: (i) holds, (ii) holds, and **(iii)
holds only under a same-line coincidence that the natural shape of a git config
does not produce.** But the deciding fact is different and it is worth writing
down: **`.git/config` is not in the security layer under ANY spelling.**
`SKIP_NAMES` is `{'.env'}`; `stop_reason` has never protected `.git`. Lower-case
`.git` is excluded by a *prune* and by `fn == '.git'`, both speed tests. So
`.GIT` is not a cured class re-opening — it is a class that was never in the
stop. It is MODERATE, it is a debt, and the maker is right that the place to pay
it is `stop_reason`, not `SKIP_DIRS`.

---

## MINOR

* **`derive_ast`'s `64 prose` is only true under one of the two natural rules,
  and the file states neither.** Derived on the shipped sha: `derive_ast` 61 +
  `_derive_set` 50 + `_derive_calls` 57 + `_literal_members` 49 + `_dedup` 8 =
  **225 physical, exact**; non-blank non-comment non-docstring = **161 code,
  exact**. The remainder splits **46 docstring + 14 comment-only + 4 blank**.
  Prose as *docstring + comment lines* is **60**; the stated **64** is
  `225 − 161`, which counts the four blank lines as prose. **Round six raised
  exactly this and asked for the rule to be stated. The figures are not in the
  file at all** — `225`, `161 code` and `64 prose` occur zero times — so the rule
  lives only in the report, and a reader of the artifact cannot execute it.
* **The tag census moved and the convention that makes it checkable was not
  re-run.** By round six's stated rule `re.findall(r'\b([FM]\d+)\b', src)` the
  shipped sha carries **467 occurrences, 50 distinct**, against round six's
  **442 / 47** on the pre-cure sha. Both are right for their sha; the file
  publishes neither.
* **The `614` in `stop_reason`'s recall-cost paragraph is now two behind its
  neighbour.** The nlink measurement is stamped `18:34:31` and reads *"of 614
  indexed files, ZERO have `st_nlink > 1`"*; the M13 measurement forty lines
  below is stamped `19:55` and reads **616**. Both carry their stamp, which is
  the file's own convention and is why this is MINOR rather than a false
  statement — but the two figures sit in one docstring and a reader must date
  them to reconcile them. **I re-drove the substance: 616 indexed, 0 with
  `st_nlink > 1`, 0 symlinked directories.**
* **The survey's `264` is only reachable under a per-NODE reading, and the rule
  as written admits a per-OP one.** *"every `Compare` carrying
  `In`/`NotIn`/`Eq`/`NotEq`"* counted once per **node** gives **264**; counted
  once per **op** it gives **266**. The whole difference is one chained compare
  carrying three `Eq` ops, inside `self_test`. **`97` outside `self_test` is
  exact under both readings**, which is why I graded this MINOR — but a rule
  whose number changes by two depending on how you read the word "carrying" is
  one word short.
* **The `.GIT` clause says `.git/config` where the file means `.GIT/config`.**
  Small, and it matters in a paragraph whose whole subject is that the two
  spellings are different objects to this tool and the same object to the kernel.

---

## VERIFIED TRUE — the door's own outputs

**THE SELF-ACCOUNTING REPRODUCES, AND THE COUNT CLOSES INDEPENDENTLY.** sha,
**5,190 lines**, **322,140 bytes**, mtime `19:58:13`, all four exact and all four
unchanged at close. `--self-test` in the repo → **173 `pass`, 0 `FAIL`,
`self-test: ALL PASS`, exit 0**. Isolated control (a clean root holding nothing
but `crucible/check_census.py`) → **171 pass / 2 FAIL**, both the disclosed F31
location artefacts, and **171 + 2 = 173**. Zero `.pyc`. Eleven §22 sentinels
re-hashed and unmoved. **`os.stat` and nothing else touched the real `.env`.**

**THE REAL `.env`, RE-DRIVEN BY INODE ON A FULL LIVE SWEEP.** `os.stat` on the
real file (`nlink 1`, `islink False` — it opens nothing), then an instrumented
`open` over a full index build, grading every opened path by `(st_dev, st_ino)`:
**1,234 opens, ZERO on the real `.env` inode**, with the fold and without it.

**F52's CURE IS ONE TOKEN AND IT FOLDS BOTH ARMS AT ONCE — DRIVEN RED-FIRST.**
The cure is `parts = [c.lower() for c in os.path.normpath(path).split(os.sep) if
c]`, and it folds `SKIP_NAMES` **and** `SKIP_SUFFIXES` in one place because both
are already lower-case. On an isolated copy with exactly that token reverted, two
decoys of my own writing, `.ENV` and `PROD.ENV`, no link of any kind:

```
=== PRE-CURE (fold reverted) ===
  index: ['.ENV', 'PROD.ENV', 'a.md', 'crucible/check_census.py']
  opens during repo_files (index build): {'.ENV': 2, 'PROD.ENV': 2}
  opens during main() (sweep)          : {'.ENV': 1, 'PROD.ENV': 1}
  key line printed? True
=== SHIPPED ===
  index: ['a.md', 'crucible/check_census.py']
  opens during repo_files: {}      opens during main(): {}
  key line printed? False
  ledger| … 2 × a protected name in its path: ['.ENV', 'PROD.ENV'] — 2 files
          NOT indexed and never opened …
```

***Two opens each on the index build — the disclosure's figure exactly, over the
window the disclosure measures — a third on the sweep, and the key printed;
against zero, zero and the ledger naming both by name with the reason.*** Both
arms, one token.

**AND THE PREMISE IS RE-DRIVEN, NOT INHERITED.**

```
crucible/check_census.py   exists: True
crucible/CHECK_CENSUS.PY   exists: True
same st_ino: True    same st_dev: True    nlink 1    islink False
mount: /System/Volumes/Data
```

**F52's COST IS ZERO ON THIS TREE, DERIVED BOTH WAYS ON THE LIVE REPO.**

```
with the fold   : index=616  binary=2  git_files=2  git_dirs=22  unread=0  stopped=0
without it      : index=616  binary=2  git_files=2  git_dirs=22  unread=0  stopped=0
```

**616 with and 616 without**, and every other field identical.

**M12 IS CURED BY DELETION AND THE CURE IS SOUND.** `_LEDGER` is a two-slot module
global set at the print site (`_LEDGER[:] = [amber, len(paths)]`) and read by a
helper that clears it first, so a run that returns before printing yields
`[None, None]` and reddens its row. **Nothing is parsed.** The `LEDGER` regex is
gone from the file entirely.

**AND MY PREDECESSOR'S DISPOSITION IS REFUTED, WHICH IS THE MOST IMPORTANT
SENTENCE IN THIS SECTION.** Round six's disposition 3 was
`s.rsplit('-' * 78, 1)[-1]` before the search, offered as *"genuinely by
construction"*. **It is not, and both counterexamples reproduce exactly.** Two
fixture trees, each holding one symlink and nothing else exotic:

```
--- (a) name = ('-'*78) + ' AMBER 7   instrumented 0   unread 0   files scanned 9'
    TRUTH (_LEDGER)  : [0, 2]
    findall(whole)   : [('0','2'), ('7','9')]
    rsplit-anchored  : [('7','9')]
    anchored[0]      : ('7','9')        anchored[-1] : ('7','9')

--- (b) name = '-'*78
    TRUTH (_LEDGER)  : [0, 2]
    rsplit-anchored  : []               anchored[0] : IndexError / []
```

***(a) is worse than no anchor at all*** — unanchored `[0]` would have been
right, and the anchored region holds **only** the forgery, so first and last are
both wrong. ***(b) makes the numbers vanish***, because `index_note` splices file
PATHS onto the ledger's own line **after** its numbers, so a filename of 78
dashes moves the last separator past them. Both names are legal filenames.
**My predecessor's disposition was wrong, the maker drove it dead rather than
arguing it dead, and I re-drove both halves. Ruled for the maker, against my
predecessor.**

**THE IN-THE-WILD CONTAMINATION REPRODUCES TO THE ROW, AND THE CURE CLOSES IT.**
One ledger-named symlink placed in a control's ROOT and nothing else:

```
R2 (the parse restored)          exit=1  pass=171  FAIL=2
  pass  F31 · a DIRECTORY sweeps the indexed files under it        GOT=[7, 9]
  pass  F31 · …and `.` is the ROOT …                               GOT=[7, 9]
  FAIL  F44 · the same file named TWICE is swept ONCE              GOT=[7, 9]
  FAIL  M12 · a STOPPED FILE NAMED LIKE A LEDGER LINE …            GOT=[7, 9]

ctrl (the `_LEDGER` cure)        exit=1  pass=171  FAIL=2
  pass  F44 · the same file named TWICE is swept ONCE              GOT=[150, 1]
  pass  M12 · a STOPPED FILE NAMED LIKE A LEDGER LINE …            GOT=[150, 1]
  FAIL  F31 · a DIRECTORY …   FAIL  F31 · …and `.` is the ROOT …   GOT=[150, 1]
```

***Two F31 rows flip RED → GREEN on numbers a FILENAME spelled, and `F44 · the
same file named TWICE is swept ONCE` grades a filename — four mis-graded rows,
exactly the four the maker discloses.*** Under the shipped cure the same
contamination moves nothing.

**AND THAT SETTLES THE CHARGE'S QUESTION ABOUT THE REBUILD.** A contaminated
control turns both F31 rows GREEN. **The published control is `171 / 2` with
exactly those two rows RED**, which is what a clean isolated root produces and
what my own clean roots produced. ***The published matrix is from the clean
run.*** The rebuild happened.

**THE REVERT MATRIX REPRODUCES TO THE ROW — I BUILT MY OWN RATHER THAN RE-RUNNING
THE MAKER'S.** Each revert is one isolated copy in its own clean root outside the
repo, `--self-test` run from its own directory.

| revert | pass | FAIL | private rows beyond the control's two |
|---|---|---|---|
| **control** | **171** | **2** | both F31 location artefacts, as disclosed |
| **R1** · drop `.lower()` | **166** | **7** | **5** — both F52 rows, both F50/F51 aggregates, `M10 · case/.ENV` |
| **R2** · restore `findall[-1]` | **170** | **3** | **1** — the M12 planted row |
| **R3** · stop above `os.stat` | **170** | **3** | **1** — `F50 · a BROKEN symlink still RAISES` |
| **R1 + R2** | **165** | **8** | **6 — exactly the union, 5 + 1** |

***Every figure the maker publishes, to the digit, including the private counts.
The confound is clean in both directions: R1's five rows are untouched by R2 and
R2's one row is untouched by R1, and the combination is the union with nothing
added and nothing cancelled.*** **And R3 closes round six's one unmeasured row** —
the broken-symlink case my predecessor reported as unproved is now driven red by
the revert that moves the stop above `os.stat`.

**THE TWIN-QUESTION SWEEP ACROSS EVERY ROW READING STDOUT IS EXACTLY TWO ROWS,
DERIVED BY AST.** Rule executed on the shipped sha: every `Compare` inside
`self_test` carrying `In`/`NotIn` whose right-hand side is a variable bound to a
captured run. **Eight such compares, and all eight belong to two `say` calls** —
the `L1` row (`'unread 0'`, `'COUNTS ONLY THE'`, `'1 further file never reached
the index at all'`, `'in NEITHER counter'`) and the `THE LEDGER` row (`'RATIO'`,
`'blind'`, `'strike cap'`). **"Two rows and nothing else" is TRUE and exactly
derivable.** The five `in note` compares the rule excludes are excluded
correctly: `note = index_note(sf)` is built over the harness's own tempdir
fixture, so no swept file can inject into it. *That exclusion is right and it is
not stated; a rule's membership is part of its number, which is this file's own
sentence.*

**MY RULING ON WHETHER DISCLOSURE IS ADEQUATE FOR THOSE TWO ROWS: FOR `L1`, YES.
FOR `THE LEDGER`, NO — see S1.** `L1` is load-bearing on two of its four needles,
the maker says which two, and the two it names are the two I measured. The maker
also says the right thing about the boundary — *"neither is safe by construction:
a swept file quoting all four needles satisfies L1 over a tool that stopped
printing the clause"* — and names the entry condition precisely (*"a file in the
tree quoting this file's sentences — which is what a door record IS, and this
campaign has produced eight of them"*). **That is an adequate disclosure of a
defect that genuinely cannot be cured by asserting on values, because what the
row grades IS the text.** `THE LEDGER` is a different case: its `'RATIO'`
conjunct is not merely forgeable in principle, it is **satisfied on every run
today**, the maker's measurement says it is not, and one expression already
present in the row cures it at zero cost.

**S1 IS CORRECTED IN THE FILE, IN ALL FOUR PLACES IT STOOD, WITH BOTH
COUNTEREXAMPLES AND THE NEW LAW.** The header narrative, the `F45/F47` ladder
block, the `SKIP_NAMES` paragraph and `stop_reason`'s docstring. All four carry
*"`st_nlink` counts DIRECTORY ENTRIES … and this function takes a PATH"*; the
`.ENV` counterexample and the `/dev/fd/N` counterexample are both named, the
second explicitly as **"DISCLOSED AND OPEN"**; and the header law is written
verbatim as the charge states it: *"before closing a class with `st_nlink`,
`islink`, `realpath` or `samefile`, write down what the function's ARGUMENT is
and what the definition's SUBJECT is, and check they are the same kind of
thing."* **The restatement over the true domain is there too**, in
`stop_reason`, naming its own boundary and saying *"a count of the faces I found
is not a count of the faces."*

**M13 IS IN THREE PLACES WITH ITS OWN MEASUREMENT, AND THE MEASUREMENT IS
EXACT.** The header narrative, `stop_reason`'s docstring and the `index_note`
clause. I re-derived every field on the live tree from the cached index tuple:
**`index 616 · binary skipped 2 · git subtracted 2 ignored files and 22 ignored
directories · unread 0 · symlinked dirs 0 · stopped 0`.** *"The round's central
guarantee is unobservable in the mode it ships in"* is the file's own sentence
and it is true.

**THE DROPPED FIGURES ARE GONE — VERIFIED, NOT ASSUMED.** On the shipped sha,
`'693'` → **0 occurrences**, `'228'` → **0**, `'72 code'` → **0**, and the word
`'substrate'` → **0**. `'detector'` occurs four times and every one is the phrase
*"a shape detector"* in prose about what the tool is. ***Three rounds asserted a
ratio no door could execute; this round deleted it rather than restating it, and
that is the correct disposition of a number you cannot hand a reader a rule
for.***

**`F47` IS 43 ON THE SHIPPED SHA.** Rule stated and run:
`re.findall(r'\bF47\b', src)` → **43**. Round six derived 43 on the pre-cure sha
`8828b1f1…` in its own MINOR, so *"43 on both shas"* holds — with the caveat that
the pre-cure half is round six's derivation and not mine, because that file no
longer exists on disk for me to hash.

**THE CASE-SENSITIVITY SURVEY'S GROUPS ARE ALL REAL AND ALL FIVE-FIVE-TWO.**
Every named site exists and I located each one: (a) `stop_reason`'s two arms,
`repo_files`'s `d in prune` and `fn == '.git'`, `main`'s `p !=
'crucible/check_census.py'` — five; (b) `main`'s `q.startswith(pre)`,
`derive_ast`'s `p == in_` and `p.endswith('/' + in_)`, `_unread_reached`'s two
`startswith` — five; (c) `rel in drop_files` and `pre + d in drop_dirs` — two.
**And `fnmatch.fnmatch` is called exactly twice**, and neither call is a
`Compare` nor an `endswith`, so the rule genuinely cannot see them — **the maker
found and published the hole in its own rule's membership, which is the thing
this campaign has asked four rounds running.**

**AND THE RULING THAT THEY ARE NOT THE SAME DEFECT IS CORRECT — *"same
mechanism, opposite consequence"* — AND I WOULD GO FURTHER.** A missed read-gate
opens and prints a secret. A missed prune sweeps **wider**: every extra file
lands in `files scanned N of M indexed` on the ledger and any finding in it
prints with its path. **The asymmetry is sharper than the file states**, because
the prune is the one narrowing in `repo_files` that is neither counted nor named
— so its *misses* are loud and its *hits* are silent, and folding it would move
the silence to the side that loses files. *The direction of the failure is the
whole argument and the maker got it right.*

**THE `_LEDGER` CURE'S DISCLOSED LOSS IS REAL AND I DROVE IT.** *"These rows no
longer prove the LINE carries the number, only that the tool counted it — a
change to the f-string alone would not redden them."* Deleting
`f'   files scanned {len(paths)}'` from the ledger print — removing the number
from the published line entirely — leaves the suite at **171 pass / 2 FAIL, not
one row red.** ***The disclosure is exact.*** *(And the cure it does not name is
small: build the line into a variable, store it in `_LEDGER`, and assert on the
string the tool CONSTRUCTED rather than on the stdout it produced. That grades
the f-string with nothing a swept file can touch. I raise it as a disposition,
not a finding, because the loss is disclosed.)*

---

## THE THREE RULINGS THE CHARGE ASKED FOR

### 1 · THE DECLARATION / CLASSIFICATION SPLIT — **RIGHT, AND IT IS THE BEST SENTENCE IN SEVEN ROUNDS**

*"A name test's one correct job is DECLARATION, never classification."* That is
correct and it is load-bearing. It rescues arm one from F52's verdict: arm one is
not a failed classifier, it is the only thing in the file that **declares** which
bytes the founder means, and a declaration is allowed to be a name because the
founder wrote the name. **Faces 1–7 were architecture — the stop in the wrong
place or testing the wrong thing about a path — and they are genuinely closed; I
drove all of them and every cure reaches.** Face 8's difference in kind is real:
the name test's domain is path strings under an equality the kernel does not use.

### 2 · *"PROVABLE, NOT EMPIRICAL"* — **IT IS A PROOF ABOUT THE RULE, NOT A BOUND ON THE RESIDUAL**

*"You cannot enumerate the preimage of a function you do not own"* is a genuine
proof, and it proves exactly one thing: **no name test can classify.** It does
not prove that the identity arms close what the name arm cannot, and the maker's
own framing — *"the residual is a named structural class: any path that resolves
to the protected bytes without spelling the protected name"* — is a **definition
of the class, not a bound on it.** Defining a class is not emptying it.

**And the class is not empty. F53 is an instantiation of it**, drawn from the
`.env` DIRECTORY shape the maker itself discovered one round earlier, and it
needs no case variant, no hard link and no descriptor. **So the residual claim is
honest in form and false in the implication that only exotic namespaces remain.**

### 3 · (d) vs (f) — **THE MAKER IS RIGHT THAT (d) IS INSUFFICIENT, WRONG THAT IT IS F47's SPECIES, AND (f) DOES NOT DO WHAT IT CLAIMS**

**On (d), refuse-to-print.** The maker: *"the door is right about the harm and
wrong that it is sufficient… containment at the last hop is F47's convicted crime
in this very file: a cure at the wrong layer."*

* **Right on sufficiency, and for a reason it does not give.** (d) leaves the
  bytes read, decoded and in memory, and — decisively — **`--derive grep` would
  still ANSWER over the secret's text.** A count derived from a secret is an
  oracle over it, and this tool's whole product is derived counts. That is a
  stronger argument against (d)-alone than the harm argument.
* **Wrong on the analogy, and the analogy matters.** F47's crime was a cure
  landing in a branch the defect **could not reach** — a cure at a site that
  never runs. (d)'s site is the one place a finding's `note` reaches stdout, and
  it runs on **every one of the nine faces**; that is the opposite of F47. The
  right criticism of (d) is *insufficiency*, not *wrong layer*.
* **And (d) is the only proposal whose domain matches the harm exactly.** Every
  other candidate tests a **path**; (d) tests **the value about to be printed**,
  which is precisely what the harm is. Nine faces, nine printed keys. **It should
  ship BESIDE the read gate, not instead of it**, and the false-positive worry is
  answered by redacting the value inside the note while still reporting the
  finding — the record still says a countable claim is undeclared, it simply
  stops quoting it.

**On (f), seed the inodes.** **Refused, and I drove it rather than arguing it.**
It costs the suite nothing (171/2) and the tree nothing (616), and it closes
nothing: `/dev/fd/N` is read through it because `fdesc` re-exports the inode
under a different `st_dev` (M14), the ninth face is read through it because the
seed is keyed on names and `production` is not a declared name (F53(f)), and its
new arm is unreachable on top of the arms that already ship. **The maker's
instinct to ask for the identity of the bytes is right. `(st_dev, st_ino)` is not
the instrument, for the same reason `st_nlink` was not: it is true inside one
namespace and the harm crosses namespaces.**

**What I would put on the founder's desk instead, in this order:** (i) F53's
`realpath` loop, which is one loop, closes the ninth face at every entry at once,
and costs the suite and the tree zero — **it belongs in the cure round, not the
fork**; (ii) **(d)**, as defence in depth, priced as a fork because it changes
what a finding prints; (iii) **(c)**, the content stop, unchanged in its
framing — it remains the only option that closes the COPY, and it remains the
founder's to price. **(f) should not ship.**

---

## THE NINTH FACE — WHAT I TRIED, AND WHAT I CLEARED

The class, as the maker defines it: *a path that resolves to the protected bytes
without spelling the protected name.* **I instantiated it. Here is the whole
sweep, driven unless marked.**

| candidate | result | how |
|---|---|---|
| **symlinked DIRECTORY → a `.env` directory** | **OPEN — F53** | driven; key printed, exit 0 |
| **symlinked DIRECTORY → a `prod.env` directory** | **OPEN — F53, suffix arm** | driven; key printed |
| **chain of symlinked directories** | **OPEN** | driven |
| **`..` traversal through a symlinked directory** | **OPEN** | driven |
| **out-of-tree symlinked directory, named as an argument** | **OPEN** | driven |
| `/dev/fd/N` | **OPEN** | driven; and (f) does not close it (M14) |
| a directory stored as `.GIT` | **OPEN, disclosed** | driven; 22 paths, credential printable (M15) |
| case variant `.ENV` / `PROD.ENV` | **CLOSED** | R1 → 5 rows red, key printed on the revert |
| hard link, in tree or to an out-of-tree secret | **CLOSED** | `st_nlink`; R3 reaches its row |
| symlink to the FILE | **CLOSED** | `islink`; driven |
| `.env` / `foo.env` as a directory, walked or named | **CLOSED** | components test; driven |
| **relative path with cwd inside `.env/`** | **CLOSED** | driven — `main` abspaths first; `UNREAD .env/production` |
| **glob expanded from inside `.env/`** | **CLOSED** | driven — same |
| `envs/./production` normalisation | folds into F53 | driven |
| `--derive grep` reaching a symlinked-dir path | **CLOSED** | driven — `_globbed` runs over the index; REFUSED |
| copy / APFS clone | **OPEN, outside any identity rule** | the maker's own disclosure; unchanged |
| trailing dot / trailing space | **cleared on APFS** | distinct inodes here; SMB/exFAT **untested** |
| NFC/NFD | **cleared** | `.env` is pure ASCII |
| firmlinks | **cleared** | basename survives; arm one catches |
| second mount / bind mount | **cleared by reasoning, NOT driven** | no sudo in this lane |
| FUSE lying about `st_nlink` | **disclosed by the maker** | not driven |

**The through-line: `os.path.normpath` is lexical and `os.path.islink` asks about
one component.** Every open cell above is a place where the kernel's resolution
and the file's string differ, and the two cured cells (`.ENV`, the `.env`
directory) are the two where they happen to agree.

---

## THE FINDING THAT OUTRANKS THE FINDINGS

*"**This round applied its own law to its own door and won, and that is new.**
My predecessor issued a disposition — anchor the ledger parse to the separator —
and this maker did not argue with it; it **built the two filenames that defeat
it and printed the outputs**. `('7','9')` out of an anchored region that holds
nothing else, and `[]` out of an anchored region the separator moved past. I
re-drove both and my predecessor was wrong. **A maker that answers a door's
disposition with a drive instead of a paragraph is the thing seven rounds have
been trying to produce, and it produced it while also cutting the mechanism the
disposition was about.**"*

*"**And it cured M12 by deletion, which is the campaign's own law applied
twice.** Round six's law was *'a cure that has to be kept alongside the rule that
makes it unreachable is a fourth condition racing an open class.'* Three parse
rules had now failed — `search` read a door record, `findall[-1]` read a
filename, the separator anchor read both — and instead of writing a fourth, the
maker **deleted the parse** and had `main` hand `self_test` the numbers it had
just printed. The `LEDGER` regex is gone from the file. **That is the second
consecutive round this maker removed a mechanism rather than adding a condition
beside it**, and it is why the contamination that mis-graded four rows moves
nothing today."*

*"**The place it did not hold the line is the same place, one level in.** The
round wrote the header law — *check that the definition's SUBJECT and the
function's ARGUMENT are the same kind of thing* — into the file four times, and
then, in the Charge Two it wrote in the same hour, reached for
`(st_dev, st_ino)` to close `/dev/fd/N`. **`(st_dev, st_ino)` is an identity
within one filesystem namespace and `/dev/fd` is another namespace — the exact
example the round itself had just named.** Round four: a sweep records the
outcomes it imagined. Round five: a census of your own defects measures the
records you re-read. Round six: an argument from a definition measures the
definition you reached for. **Round seven: a law you have just written down is
the one you break next, because writing it down feels like having applied it.**
The maker said (f) was not driven. It was right to say so, and the cell it names
first is the cell it fails."*

*"**And the ninth face says something the eighth could not.** F52 was a
*spelling* defect — the name arm compared under the wrong equality — and one
`.lower()` closed it. **F53 is not a spelling defect. It is the same lexical
assumption, one layer out**: `normpath` is a string operation and `islink` asks
about one component, so the file's model of 'the path's components' is a model of
the string it was handed and not of the route the kernel takes. **The seventh
face taught this file that every component matters. The fold was applied to every
component. The link test was not.** The cure the maker shipped for face seven and
the cure it shipped for face eight are in the same three lines, and face nine is
the third thing those three lines do not do."*

*"**The corollary, and it is for every instrument here.** A path is not a
directory entry — that was round six. **A path string is not a path** — that is
round seven. `normpath` collapses `..` lexically, `islink` answers about a
terminal name, `realpath` answers about a route, and `(st_dev, st_ino)` answers
about a namespace. Four instruments, four different subjects, and this file has
now been convicted once for each of the first two. **Before you protect bytes,
write down which of those four you are holding and which one the kernel used to
get there.**"*

---

## DISPOSITION (the door's)

1. **Fold the RESOLVED spelling as well as the lexical one** (F53). One loop over
   `(os.path.normpath(path), os.path.realpath(path))`, driven: **171/2, identical
   to the control; index 616, every field unchanged; both arms of the ninth face
   closed at every entry point at once.** Plus two cases: a decoy under a `.env/`
   directory and one under a `prod.env/` directory, each behind a symlinked
   directory, graded by `(st_dev, st_ino)` opens. **And say in the docstring that
   `islink` answers about the FINAL component only**, beside the three things arm
   one already admits it cannot see.
2. **Assert on the regex the row already computes** (S1). Change
   `'RATIO' in out` to `bool(re.search(r'RATIO [\d.]+x', out))` — driven both
   ways: no cost green, and red the moment the ratio stops printing. **And
   correct the sentence: `'RATIO'` IS content-printed, out of this file's own
   source, on every run.**
3. **Withdraw (f), and put the `realpath` loop where (f) was going to stand.**
   (f) closes neither cell it names and its arm is unreachable beside the arms
   that ship. If an identity seed is still wanted, it must be justified by a cell
   it actually closes, and I could not find one.
4. **Take (d) as defence in depth, priced honestly.** Not as a substitute for the
   read gate — the maker is right — but because nine faces have ended in a
   printed key and (d) is the only rule whose subject is the printed value. State
   the cost: the finding still reports, it stops quoting.
5. **Widen the `.GIT` disclosure to the directory and fix reason two** (M15).
   `.GIT/config` is one of twenty-two indexed paths in a real repository whose
   git directory is stored that way, `git init && mv .git .GIT` produces exactly
   that repository, and the credential does print when the claim shares its line.
   Reasons one and three hold and reason one is stronger than written — say that
   the prune's narrowing is the one narrowing this file neither counts nor names.
6. **Grade the CONSTRUCTED ledger line, not stdout.** Build it into a variable,
   put it in a third `_LEDGER` slot, and assert the numbers are in it. That
   recovers what the parse proved with nothing a swept file can touch, and closes
   the one loss the `_LEDGER` cure discloses.
7. **State the `derive_ast` prose rule IN THE FILE, or drop the figure** — the
   way the substrate/detector figures were dropped this round, which was correct.
   `64` is `225 − 161` and counts four blank lines as prose; by lines it is 60.

---

## MY OWN CLAIMS I COULD NOT FULLY DERIVE — stated separately, as the charge requires

1. **`F47 = 43` on the PRE-CURE sha.** I derive **43** on the shipped sha
   `5c2c2f13…` by the stated rule. The pre-cure sha `8828b1f1…` is not on disk in
   any form I can reach, so the other half of *"43 on both shas"* rests on round
   six's own derivation and not on mine.
2. **`derive_ast`'s prose rule.** The figures `225 / 161 / 64` occur **nowhere in
   the artifact**, so I graded them against the charge's summary of the maker's
   report rather than against a rule a reader of the file can execute. 225 and
   161 are exact; 64 holds only under `physical − code`. **If the report states
   that rule, disclosure 12 is TRUE and my MINOR is only that the file does not
   carry it.** I did not read the report.
3. **The claim that (f)'s new arm is unreachable.** The empirical half is driven —
   I built every alias shape I could construct and the arm never fired once. The
   closing step (that within one namespace no path can satisfy all four
   conditions) is an **argument from `st_nlink`'s definition**, which is the exact
   instrument this campaign has now convicted twice. **I am offering it as an
   argument and not as a measurement**, and it binds me the way it binds the file.
4. **Bind mounts, second mounts, and any filesystem that is not APFS.** No sudo in
   this lane. SMB and exFAT strip trailing dots and spaces and would give further
   spellings of a protected name; **I did not test a share**, and neither did my
   predecessor.
5. **The `.GIT` blast radius beyond text.** I verified 22 indexed paths and three
   opens on `config` in a fresh repository. A repository with history would put
   `logs/HEAD` and `COMMIT_EDITMSG` in the index too and their content would reach
   the note window; **I did not build a repository with enough history to measure
   what that prints**, and I am not asserting a figure for it.
6. **The exhaustive negative I did not close.** I found one new face and cleared
   fourteen candidates. **I am not claiming there is no tenth.** The table above is
   what I tried, and *a count of the faces I found is not a count of the faces* —
   the maker's own law, adopted from my predecessor, and it binds this record
   exactly as it binds that file.

---

*2026-08-30 — the decoy telephone number in this record (one occurrence) was replaced with one inside the 555-01xx range reserved for fiction. No verdict text was altered: not a finding, not a ruling, not a count, not a word. The change was required by `packages/spine/tests/test_fictional_register.py`, which reddens the whole worktree while any file on disk carries a telephone number outside that range; the value originated as a fixture of my own lane's writing in `crucible/check_census.py` and this record quoted it faithfully. — the maker, cure round nine*
