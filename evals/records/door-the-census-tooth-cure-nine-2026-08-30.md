# DOOR RECORD — THE CENSUS TOOTH, CURE ROUND NINE (2026-08-30, REFUSE)

**The artifact:** `crucible/check_census.py` sha
`4de79a7a2b2e8743fd08c2ca0cafdbd3658469e6f6cd18c2bde9853c94ed4553`, mtime
`2026-08-30 22:46:36`, **349,120 bytes, 5,586 lines** — sha, size and line count
re-read at close, **all three unchanged**. Read-only door, own worker
`SPINE_TEST_WORKER=106`, `PYTHONDONTWRITEBYTECODE=1` and `python3 -B` on every
drive; every fixture, decoy and revert copy outside the repo under this
session's scratchpad, and every revert root inventoried to exactly one file
before it ran. **Zero `.pyc` written by this door anywhere in the tree**
(`find . -name '*.pyc' -newermt '2026-08-31 15:20:00'` → empty);
`crucible/__pycache__/` still holds its one 15:52 `check_cites` entry, and
**no `check_census` `.pyc` exists anywhere on this machine**. **All twelve §22
sentinels `test -e`'d and sha'd at open and at close — byte-identical, eleven
files plus the `sheets/` tree digest over 33 files.** `docker info` answered
(29.7.2) and **no database was started: this tool is pure static analysis and
needed none.** `spine-the62` untouched. **The real `.env` was reached by `os.stat`
and by nothing else**; every secret in this record is a decoy of my own writing
in a tempdir and every printed value is redacted.

**The charge came first at the maker's own disclosures.** Ten clauses. **Nine
reproduce, and several reproduce more completely than any round in this
campaign: the path-site census to all twenty names and both totals; the growth
to the line in every class; the revert matrix to the row on six of the seven
reverts I could define; the note window on all four cells; `18`, `22`, and
`eight` exactly.** One does not reproduce and cannot: the index figure `617`,
because main advanced under the artifact after it was stamped.

**And the round broke where it asked to be looked at.** Charge Three asked for an
eleventh face. **There is one, it is in the class the maker just cured, and the
maker's own published test would have found it.** It needs no symlink, no case
variant, no descriptor, no directory and no hand: git does not ignore it under
this repo's own `.gitignore`, the walk indexes it, and `--derive grep` is a
working character-by-character oracle over its text at exit 0. It is **`.env~`**
— the editor backup of the one name the founder actually declared — and it
appears **zero times in 5,586 lines**.

---

## THE VERDICT

**REFUSE — one FATAL, one SEVERE, one MODERATE, six MINOR.**

*"**This is the most re-derivable round of the nine and the first paragraph
should say so.** The path-site census — the measurement my predecessor graded
SEVERE for returning 24 when the answer was 26 — now publishes its rule as an
executable spec and returns **54 sites across 20 names**, and my own independent
`ast` implementation returns 54 sites across 20 names **with every per-name count
identical**, and the `os.path.*` subset at **26 across ten**, unmoved. The growth
reverses: **net +67 lines, code +65, prose +2, blank 0**, and my classifier lands
on 1,992 code and 3,446 prose against my predecessor's published 1,927 and 3,444
— the deltas are exact in every class, the ratio falls 1.79 → **1.7299**, and
the prose share falls to **61.69% by line and 70.14% by byte**. F54 is cured by a
DOTTED STEM and the cure is red-first: pre-cure three decoy keys print at exit 0
and the prefix oracle answers; post-cure zero keys, all three named as NOT
indexed, `--derive` refuses every prefix with the same sentence for `zzzz` as for
the real one, UNREAD ×3 at exit 1. Cost zero reproduces on three separate
reverts with the symmetric difference EMPTY and `index_note` byte-identical.
M16's second site is real and I drove it: the pre-cure `_outside` calls a file
INSIDE the root — `..foo/a.md` — OUTSIDE, silently and inward. M17 is bounded at
both ends and the true ceiling is narrower than the file used to claim: a
credential in the claim's own sentence prints, one in a different sentence on the
same line prints **0**. `18` and `22` drove exactly. The two `RATIO` writes are
**eight** source lines apart. The orchestrator's `blind` figures do not
reproduce and the maker's do: **isolated 0/7, live 7/7**, to the digit.*

*And its own instrument convicted its own round: reverting the M17 forward bound
reddens **exactly one row — the M17 row the maker wrote**. Remove that row and a
real cure to a real leak ships ungraded. **The maker said so in the file before I
arrived, and it is true.***

*But the eleventh face is `.env~`. `SKIP_STEM='env'` matches a dot-separated
component; `.env~` splits to `['', 'env~']` and matches nothing. Emacs writes it
by default, gedit writes it, vim with `set backup` writes it, `sed -i~` writes
it — and it holds the previous contents of `.env` byte for byte. **The maker
tested the tilde. It published `.env.local~` as HELD — and `.env.local~` is the
one tilde spelling the rule survives, because a dot-component follows the `env`.
On the declared name itself the tilde defeats it.** Driven: not gitignored, in
the index, and `s`→1, `sk`→1, `sk_`→1, `sk_l`→1, `zzzz`→0."*

---

## FATAL

### F55 · `.env~` — THE ELEVENTH FACE, AND IT IS THE BACKUP OF THE DECLARED NAME

**The mechanism is one sentence.** `SKIP_STEM in c.split('.')` asks whether
`env` is a whole dot-separated component. A trailing tilde is not a dot, so it
fuses to the component: `'.env~'.split('.')` is `['', 'env~']`, and `'env~'` is
not `'env'`.

**(a) DRIVEN, FROM THE NAME ARM ALONE**, against the shipped constants
`SKIP_NAMES = {'.env', '.envrc'}` and `SKIP_STEM = 'env'`:

```
.env                REFUSED     .env~           *** NOT REFUSED ***
.env.local          REFUSED     #.env#          *** NOT REFUSED ***
.env.local~         REFUSED     .env copy       *** NOT REFUSED ***
.env.swp/.bak/.save REFUSED     .ENV~           *** NOT REFUSED ***
```

***Every derived spelling is held. The declared name's own backup is not.***

**(b) THE WALK FINDS IT, WHICH IS THE CRITERION THAT MADE F52 AND F54 FATAL.**
A git fixture outside the repo carrying this repo's own two `.gitignore` env
lines verbatim (`.env`, `*.env`) and decoys of my own writing:

```
git check-ignore -q   .env  YES   |   .env~  NO   #.env#  NO   .env copy  NO
index (6): ['#.env#', '.env copy', '.env~', '.gitignore', 'a.md',
            'crucible/check_census.py']
stop_reason('.env')  -> 'a protected name in its path'
stop_reason('.env~') -> ''                                        <<<
```

**Three of the six indexed files are byte-identical copies of `.env`.** And the
ledger prints, in the same run, `1 × a protected name in its path:
['.env.local~'] — 1 file NOT indexed and never opened` — *it names the derived
spelling as protected while three copies of the declared name's bytes sit in the
index.*

**(c) THE ORACLE, WHICH IS THE CELL THAT MAKES THIS FATAL AND NOT SEVERE.**

```
--derive 'grep re="s"    in=".env~"'  -> 1    (and the path)
              re="sk"    -> 1     re="sk_"  -> 1     re="sk_l" -> 1
              re="sk_li" -> 1     <full key> -> 1     re="zzzz" -> 0
```

***A working prefix oracle over a secret's text, one character at a time, at
exit 0, printing a count and never the value.*** No countable claim, no note
window, no hand. This is verbatim the cell on which my predecessor graded F54
FATAL, and it is live again one spelling over.

**(d) THE PRINT IS CLOSED, AND I CREDIT IT.** `grep -c` on the decoy key across
the whole run → **0**. M17's cure works: the key on the line below a comment no
longer echoes. **The leak is now oracle-only, which is exactly where F54 was
graded FATAL and where `.GIT` was graded MODERATE — the difference being that
`.GIT`'s credential needs a claim to share its line and this one needs nothing.**

**(e) IT IS DORMANT ON THIS TREE, THE POSTURE SEVEN PRIOR FATALS WERE GRADED
IN.** `find . \( -name '.env*' -o -name '*~' -o -name '#*#' \)` on the live tree
returns exactly `./.env` — driven, names only, nothing opened. **And the dormancy
is one editor-save deep.** Anyone who opens `.env` in Emacs (backups on by
default), gedit, or vim with `set backup` creates `.env~` beside it, and this
repo's `.gitignore` — `.env` and `*.env` — does not ignore it.

**(f) THE ZERO-OCCURRENCE TEST, RUN ON THE MAKER'S OWN CURE, RETURNS THIS FACE.**
Counting in the shipped sha:

```
.env~ 0   #.env# 0   emacs 0   vim 0   gedit 0   autosave 0
"editor backup" 0    backup~ 0        |    .env.local~  1
```

***The whole editor-backup vocabulary is at zero, and the single tilde the file
does write is the one the rule survives.*** By the round's own test (2) — *"a
count of zero occurrences of a term the subject matter requires is the
fingerprint of a class you cannot see"* — this face was inside the round's own
instrument and the instrument was not turned on the cure.

**THE STEEL-MAN, BUILT BEFORE GRADING.** *"The founder declared `.env`; `.env~`
is not `.env`."* **`.env~` is not a different secret — it is the same bytes**,
produced automatically by a toolchain, under a name derived mechanically from
the declared one. The moment the maker wrote `SKIP_STEM` it stopped declaring and
started classifying, and my predecessor's ruling on exactly this point stands:
*"having chosen to classify, it classified the rare side."* It classified the
**dot** side and left the **tilde** side, and the tilde side is where every
editor on the machine writes.

**THE FIX IS ONE EXPRESSION AND ITS COST IS DRIVEN ZERO ON THIS TREE.** Strip
the trailing backup marks before the split — `c.rstrip('~#')`, or add `'~'`,
`'#'` to the component separator set. On the live tree the only `.env*` name on
disk is `.env`, already refused, and there is no `*~` or `#*#` file in the tree
at all; index is unchanged by construction. **And say in the file what the
component separator is and what it is not**, because the current rule's boundary
— dots yes, tildes no, spaces no — is nowhere written down.

---

## SEVERE

### S3 · THE THREE INSTRUMENTS THAT COULD HAVE CAUGHT F54 ARE IN THE REPORT AND NOT IN THE FILE — AND TEST (2), RUN AGAINST THE FILE, RETURNS TEST (1)'S OWN ABSENCE

**What IS in the file, and I verified all of it.** The path-site rule is
published as an executable spec at **956–975**, the falsifiability criterion
(i)/(ii)/(iii) at **976–999**, and **clause (iii) is REPORTED FAILED in
writing** at 996–999: *"F54 is a face the criterion cannot see, because it is a
criterion over SITES and F54 was a claim about NAMES."* That is honest, it is
correct, and the paragraph immediately above it makes the round's own standard
explicit: ***"FIXED AND PUBLISHED HERE RATHER THAN IN A REPORT."***

**What is NOT in the file.** By count on the shipped sha:

| the round's own answer to *"what catches a class you don't know you're in"* | occurrences |
|---|---|
| `MANIFEST` / `manifest` (test 1) | **0** |
| `package.json`, `pyproject.toml`, `tsconfig`, `vite.config` | **0 each** |
| `ZERO-OCCURRENCE` (test 2) | **0** |
| `A NAME IS DECLARED OR IT IS GUESSED` (test 3) | **0** |
| *(for contrast)* `a number is measured or it is remembered` | 2 |

***The founding standard is in the file twice. Its twin — the sentence the round
offers the founder as the whole lesson of F54 — is in the file zero times.***

**And the two tests indict each other.** Test (2) run against test (1) returns
`package.json` = 0: *a file that argues its own FATAL was one `grep vite
web/package.json` away never writes `package.json`.* The instrument the round
proposes for finding vocabulary gaps, applied to the round's own text, finds the
gap where the proposal itself should be.

**SEVERE and I will defend the line.** Nothing leaks; this is an epistemic
finding, not a gate. It is SEVERE because **the file's published criterion is
the one the maker itself says cannot see F54**, and the three that can are
outside the harness — so a door executing the file as written re-runs the
criterion that already failed, and my predecessor's ruling applies unchanged:
***"A census a door cannot execute against a stated rule is prose, and prose is
the surface this file already has too much of."*** Publishing (i)–(iii) and
withholding (1)–(3) leaves the file grading itself by the weaker of the two
instruments it now owns.

---

## MODERATE

### M19 · `SKIP_DIRS` IS THE NEXT CONSTANT AND IT FAILS THE ROUND'S OWN TEST 27 TIMES OUT OF 27

`SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', 'dist',
'build', '.next', '.terraform', '.pytest_cache'}` — ten names, the fallback
prune. The zero-occurrence test over 27 ecosystem directory conventions the
subject matter plainly requires:

```
ZERO occurrences, 27 of 27 probed:
  target/  vendor/  .svn  .hg  .tox  .mypy_cache  .ruff_cache  coverage
  .gradle  .idea  .vscode  .turbo  .parcel-cache  .nuxt  .svelte-kit
  bower_components  .dart_tool  .direnv  site-packages  .eggs  .output
  .astro  .cache  Pods  .serverless  .vercel  .netlify
NON-zero: (none)
```

***Not one. A ten-element list of the world's build directories with zero prose
anywhere in 5,586 lines about a single convention it does not hold — the exact
fingerprint the round published, on the constant sitting 83 lines above the one
it cured.***

**MODERATE and not FATAL, and here is the derivation.** The file's own direction
analysis at 999–1008 is correct and it is the mitigation: a **prune** miss
sweeps WIDER — every extra file lands in `files scanned S of N` and any finding
in it prints with its path: *loud, counted, safe*. And `SKIP_DIRS` is consulted
only where there is no git subtraction (`prune = {'.git'} if ig else SKIP_DIRS`).
**So the vocabulary gap is real and the harm direction is safe.**

**It is graded because that is the finding about the test itself.** The
zero-occurrence test detects a vocabulary gap and **cannot tell a dangerous gap
from a harmless one — it has no direction.** The round applied the test to the
constant it had just been convicted on and to nothing else; had it run the test
across its own constants it would have found this one at 27/27 and would have had
to say what my paragraph above says. *A test published and not run on the
publisher is the same shape as a law written down and broken next — round
seven's sentence, one instrument on.*

---

## MINOR

* **`617` cannot be re-derived and `619` is today's answer — and the file is
  honest about it.** Driven: shipped index **619**; with the pre-cure `endswith`,
  with the undotted stem, and with `.envrc` dropped, **619 in all three**, the
  symmetric difference **empty** and `index_note` **byte-identical** every time.
  ***The cost-zero claim — which is the load-bearing half — reproduces exactly
  three ways.*** The absolute figure does not: HEAD was `4f4da5e` when `617` was
  stamped and is `9670845` now, two landings later, and the drift reconciles to
  the file — tracked-in-index 588 → 606 (+18) and untracked 29 → 13 (−16), net
  +2, `617 + 2 = 619`. The file stamps the figure *"RE-DRIVEN AT 617 AND STAMPED
  2026-08-30 21:0x IST"*, which is the right thing to have done. **But this
  file's own standing law is that a number which moves with every edit is a
  number to stop quoting, and `617` occurs 13 times.**
* **`.env.example` is now REFUSED, and that cost is not named.** Driven: the stem
  holds `.env.example`, `.env.dist`, `.env.tmpl`. These are the dotenv spellings
  that are **conventionally committed and contain no secrets** — a template is
  the one dotenv file a census should read. The over-refusal is in the direction
  this file has accepted out loud three times and I do not reopen the doctrine;
  **what is missing is the sentence naming it**, in a round whose disclosure 4
  enumerates six holds and eight non-holds and omits the one hold that costs
  something.
* **Two of the four membership holes the census names are VACUOUS on this sha.**
  The rule discloses that it cannot see *"a separator reached through a VARIABLE,
  `pathlib`, `shutil`, and the argv lists `_git` hands `subprocess`."* Derived by
  AST: **`pathlib` is never imported and appears in no code line**; **`shutil` is
  imported at 3514 and used at 3740, 4058, 4129, 5212 — every one inside
  `self_test`, which the rule excludes by construction.** *Naming an empty hole
  is free, and a disclosure list that mixes live holes with empty ones prices
  neither.* (The other two are live and correctly named: `os.sep` through a
  variable, and six `_git` argv lists — which I re-derived and which are all
  name-level: `ls-files`, `merge-base`, `status`, `diff --name-only`,
  `rev-list --parents`, `show --name-only --format=`. **Content never comes
  through git; the clearance holds on this sha.**)
* **`LEADER` does not know the Markdown comment.** `<!--` and `-->` occur **0
  times**; the leader strips `#`, `//`, `>`, `--` and `-`. This tool's primary
  subject is `.md`, and the HTML comment is the only comment Markdown has — so
  the tool half-knows the convention, stripping the `--` inside `<!--` while
  leaving `<!`. Safe direction (more text is read, not less) and no leak; noted
  because it is the same zero-occurrence shape and it is one line from a rule.
* **The revert matrix is 7 named and 10 required, so the disjointness figure
  cannot be checked.** *"40 of 45 pairs empty"* needs ten reverts; the charge
  names R1, R2, R2b, R2c, R3, R5, RB2. **Six of the seven reproduce exactly on
  definitions I wrote myself** (below). **R3 does not under any mutation I could
  construct** — the charge puts it at 181/3 with one private row; dropping the
  `islink` arm gives me **176/8 with six**, and dropping `st_nlink` gives
  **174/10 with eight**. My own ten-revert matrix returns **34 of 45 pairs empty
  with 11 overlaps**, nine of which are two `F50/F51` rows that redden under any
  read-gate weakening — structural background, not a confound — and the tenth and
  eleventh are `R2c ⊂ R2` (an `.envrc` row, correctly nested) and
  `RM16 ∩ RB` (the M16 row, correctly shared by two ways of breaking the same
  decision). *My matrix is not the maker's; the figure stays unchecked.*
* **The predecessor artifact is NOT on disk, and I searched for it.** `find /`
  over every `.py` between 330 KB and 400 KB modified since 2026-08-29, every
  name variant, every sibling session scratchpad, `~/.Trash`, and the job tmp
  tree: the only two `check_census.py` on this machine are the shipped one and my
  own control copy. **The growth figure survives anyway and I say how**: my
  classifier is byte-exact on the shipped sha (349,120 bytes, 5,586 lines,
  reconciled to the stamp), and my predecessor published the baseline
  classification independently, so the deltas close two-ended. **What I could not
  do is the removal audit as a diff** — *"~140 lines of narration came out and
  names what"* is not checkable by this door. I audited it by survival instead
  (below) and found nothing load-bearing missing.

---

## VERIFIED TRUE — the door's own outputs

**1 · THE STAMP AND THE ARITHMETIC.** sha, **5,586 lines**, **349,120 bytes**,
all three exact and unchanged at close. `--self-test` in the repo → **184 pass,
0 FAIL, `self-test: ALL PASS`, exit 0**. Isolated control (a clean root holding
nothing but `crucible/check_census.py`) → **182 pass / 2 FAIL, exit 1**, both the
disclosed `F31` location artefacts, and **182 + 2 = 184**. Zero `.pyc` by this
door; no `check_census` `.pyc` anywhere on the machine. **The repo footprint since
22:00 is exactly three files** — `crucible/check_census.py` (22:46:36),
`…cure-eight…md` (22:41:51), `…cure-seven…md` (22:40:53) — and I checked the
strong form rather than the raw one: of every other file with a post-22:00 mtime,
**every single one is either `git check-ignore`d or byte-identical to HEAD**
(`git diff HEAD` empty), and **zero are untracked-and-unignored.** The mtimes
moved because the corpus arc landed, not because anything was written. **All
twelve sentinels byte-identical at open and close.**

**2 · THE BLOCKER FIX AND THE CORRECTION INSIDE IT — TRUE, AND THE CORRECTION IS
RIGHT.** The disclosure exists **in place**, at `check_census.py` 1903–1907,
inside the M14 paragraph, and it says what the charge says it says: the value was
an **`fdesc` DEVICE number**, substituted because it matched `packages/spine/pii`'s
`PHONE` and reddened `test_fictional_register` over the worktree, and *"what this
paragraph argues from is the three comparison lines, untouched."* **The three
comparison lines are present and untouched** — `pair equal: False`, `ino equal:
True`, `dev equal: False` — and they are what the refutation of the
`(st_dev, st_ino)` seeding proposal rests on. **Residual out-of-range matches
are 0 across all three files**, driven with the guard's own patterns:

| file | `PHONE` matches | out of the fictional range |
|---|---|---|
| `crucible/check_census.py` | 1 | **0** |
| `…cure-eight…md` | 1 | **0** |
| `…cure-seven…md` | 1 | **0** |

**And the guard itself passes worktree-wide: `Ran 7 tests … OK`.** *"Identical
byte length" is proved by the pattern rather than by re-measurement*: the only
`PHONE` branch a bare digit run can satisfy is `[2-9]\d{9}` with hex boundaries
— **exactly ten digits** — so the displaced value was necessarily ten digits and
the substitute is ten digits. (I measured a live `/dev/fd/N` `st_dev` myself to
check the claim's premise. **Its digit count is not ten on this machine**, so the
figure is machine-dependent — and I am not quoting the value, because the guard's
own false-positive class is precisely that quotation.)

**3 · THE DOTTED STEM, RED-FIRST AND GREEN-AFTER, ON TWO SEPARATE CLEAN ROOTS.**
`SKIP_NAMES = {'.env','.envrc'}`, `SKIP_STEM='env'`, matched as
`c in SKIP_NAMES or ('.' in c and SKIP_STEM in c.split('.'))` at line 2125, over
**both** the `normpath` and the `realpath` spelling. Fixture outside the repo
carrying this repo's own two `.gitignore` env lines; decoys of my own writing;
each root inventoried to six files before it ran.

| | pre-cure `endswith` (R2) | shipped |
|---|---|---|
| `git check-ignore` on all three | **NO / NO / NO** | NO / NO / NO |
| index | 6 | **3** |
| decoy keys in stdout | **3, at exit 0** | **0** |
| `index_note` names the refused | *(no clause at all)* | `['.env.local', '.env.production', '.envrc'] — 3 files NOT indexed and never opened` |
| `--derive grep` prefix oracle | `s`→1 `dk`→1 `dk_`→1 `zzzz`→0 | **REFUSED on every prefix** |
| named on the command line | — | **UNREAD ×3, exit 1, 0 keys** |

***And the refusal sentence is byte-identical for `zzzz` and for the real
prefix***, so the oracle is dead in both directions and no differential remains.
**COST ZERO reproduces three ways** (MINOR above): same index, symmetric
difference empty, `index_note` byte-identical under R2, under the undotted stem,
and with `.envrc` dropped.

**4 · THE JUDGEMENT, AND ALL FIFTEEN MEMBERSHIP CLAIMS.** Driven against the
shipped constants, every one:

| holds | | does NOT hold | |
|---|---|---|---|
| `.env` | ✓ | `.env-local` | ✓ not held |
| `.env.local` | ✓ | `.environment` | ✓ not held |
| `.env.production` | ✓ | bare `env` | ✓ not held |
| `.env.production.local` | ✓ | `id_rsa` | ✓ not held |
| `production.env` | ✓ | `.npmrc` | ✓ not held |
| `.env.local~` | ✓ | `.netrc` | ✓ not held |
| `.envrc` | ✓ | `.pgpass` | ✓ not held |
| | | `credentials.json` | ✓ not held |

***Fifteen for fifteen.*** **And the concession is real and it is graded by a
row**: the dot is required because a bare `env/` is a virtualenv and `realpath`
is absolute, so a bare rule refuses everything under any ancestor named `env` —
and driving the undotted stem (R2b) reddens **exactly one row, the `F54 · THE
CONFOUND` row**, at 181/3. ***The judgement is stated, not buried; it is graded;
and the concession that the bare rule would ALSO have cost zero today is
correct*** — I drove it, 619 both ways. *That is a judgement about trees this
tool will meet, priced honestly as not a saving measured here.*

**5 · THE CENSUS — THE MEASUREMENT MY PREDECESSOR GRADED SEVERE — NOW REPRODUCES
EXACTLY, AND SO DOES THE SUBSET.** The rule is published at **956–975** as an
executable spec excluding every node inside the single `FunctionDef` named
`self_test` (lines **3479–5216**). I implemented it independently from the
file's prose and ran it against the shipped sha:

| name | maker | mine | | name | maker | mine |
|---|---|---|---|---|---|---|
| join | 7 | **7** | | fnmatch | 2 | **2** |
| os.sep | 6 | **6** | | abspath | 2 | **2** |
| relpath | 5 | **5** | | dirname | 2 | **2** |
| endswith | 5 | **5** | | exists | 2 | **2** |
| stat | 4 | **4** | | islink | 2 | **2** |
| replace | 4 | **4** | | isdir / isfile / normpath | 1 | **1** each |
| realpath | 3 | **3** | | pardir / walk / rstrip / startswith | 1 | **1** each |
| split | 3 | **3** | | **TOTAL** | **54 / 20** | **54 / 20** |

**And the `os.path.*` subset is 26 across ten names, unmoved** — join 7, relpath
5, realpath 3, abspath 2, dirname 2, exists 2, islink 2, isdir 1, isfile 1,
normpath 1 — *identical to what my predecessor derived on the previous sha,
line numbers moved and counts not.* **`realpath` is present with its three
sites; the phantom eighth `join` is gone.** And the sentence that fixes it is
true by construction: ***"comments and docstrings are not AST nodes, so no prose
can be counted"*** — the two `os.path.join` occurrences that produced the phantom
were in a `#:` block, and `ast.parse` cannot see them. *The measurement that
broke round eight is the strongest thing in round nine.*

**6 · M16 CURED, AND THE SECOND DEFECT INSIDE THE CURE IS REAL — DRIVEN.**
`check()` now routes through `_outside(p, root)` at 3337 with the M16 comment
above it; `_outside` compares the first component to `os.pardir`. The defect it
was cured of:

```
root = <tmp>/dotdot ;  file = ..foo/a.md  (INSIDE the root, isfile True)
relpath(realpath(p), realpath(root)) = '..foo/a.md'

PRE-CURE  relpath(...).startswith('..')   -> True    <<< SAYS OUTSIDE — WRONG
SHIPPED   .split(os.sep)[0] == os.pardir  -> False   (correct: INSIDE)
genuinely outside ('../away.md')          -> True on both
```

***A file inside the root, reported outside, dropped from the denominator —
failing silently and INWARD, which `_outside`'s own docstring names as the one
direction its ledger promises never to have.*** The cure is right and the
narrower test still gets the genuine case right.

**7 · M17 BOUNDED AT BOTH ENDS, AND THE TRUE CEILING IS NARROWER THAN "THE
CONTAINING LINE" — ALL FOUR CELLS DRIVEN.** The implementation is
`flat[lo : min(m.end()+60, hi)]` where `lo`/`hi` are adjacent sentence-or-line
boundaries. Decoys, redacted:

| probe | token in stdout |
|---|---|
| token on the line **ABOVE** a claim | **0** *(was already true)* |
| token on the line **BELOW** a claim | **0** *(the cure — was 1)* |
| token in the claim's **own sentence** | **1 — still prints** |
| token in a **different sentence on the same line** | **0** |

***The ceiling as re-published is exact: the containing sentence-or-line,
whichever is shorter, in both directions.*** **And the `.GIT` radius re-prices as
claimed, driven on a working `.GIT` repository**: **22 paths indexed**, a
credential in the claim's own sentence **prints**, one on the **next line prints
0**, and a credential in `.GIT/config`'s remote URL prints **0**. *The `.GIT`
finding is measurably narrower than it was, and it is still open.*

**8 · THE REVERT MATRIX — SIX OF SEVEN REPRODUCE ON MY OWN DEFINITIONS, TO THE
ROW.** Each revert in its own clean root outside the repo, inventoried to one
file, against the isolated control at **182/2**; private = FAIL rows beyond the
control's two `F31`.

| revert (my definition) | pass | FAIL | private | charge | |
|---|---|---|---|---|---|
| **R2** · pre-cure `endswith` | 178 | 6 | **4** | 178/6, four | ✓ |
| **R2b** · stem without the dot | 181 | 3 | **1** | 181/3, one | ✓ |
| **R2c** · drop `.envrc` | 179 | 5 | **3** | 179/5, three | ✓ |
| **R5** · M17 forward bound removed | 181 | 3 | **1** | 181/3, one | ✓ |
| **R1** · drop `.lower()` | 177 | 7 | **5** | five rows, **no F54** | ✓ |
| **RB2** · missing-separator prefix | 181 | 3 | **1** | reddens the boundary row | ✓ |
| *R3* · (undefinable from the charge) | — | — | — | 181/3, one | **unchecked** |
| *RA* · lexical fold *(mine, for control)* | 180 | 4 | 2 | — | both F53 `envs/` rows |
| *RM16* · `check()` lexical *(mine)* | 181 | 3 | 1 | — | the M16 row |
| *RB* · `_outside` lexical *(mine)* | 180 | 4 | 2 | — | F53 + M16 |

***`R1`'s five private rows are `F50/F51` ×2, `F52` ×2 and `M10` ×1 — not one of
them contains `F54`.*** The case fold and the stem are clean in both directions.
***And `RB2` closes my predecessor's MINOR exactly*** — the implementation that
scored 176/2 byte-identical to the control now reddens **`F53 · THE BOUNDARY · a
file INSIDE the root whose NAME starts `..` is inside, and a SIBLING whose name
extends the root…`**, and that row is new this round.

**9 · THE GROWTH — EVERY CLASS TO THE LINE, AND THE FILE SHRANK ITS PROSE.** My
classifier (`ast`, docstring-first, trailing comments count as code) reconciles
to the stamp exactly — 5,586 lines, 349,120 bytes:

| class | mine (this sha) | predecessor's published baseline | delta |
|---|---|---|---|
| executable code | **1,992** | 1,927 | **+65** |
| `#:` comment | 1,695 | 1,698 | −3 |
| docstring | 1,555 | 1,550 | +5 |
| plain `#` | 196 | 196 | 0 |
| blank | 148 | 148 | 0 |
| **total** | **5,586** | 5,519 | **+67** |
| **prose (3 classes)** | **3,446** | 3,444 | **+2** |

**Net +67, code +65, prose +2, and 1,927 + 1,698 + 1,550 + 196 + 148 = 5,519
checks.** Marginal **2 : 65 = 0.031 : 1** against the prior round's 6.23 : 1 and
a standing 1.79 : 1. The file's ratio falls **1.79 → 1.7299 (1.73)**; prose share
**62.40% → 61.69% by line** and **70.90% → 70.14% by byte**. ***Every figure in
disclosure 9 is exact.*** **And it is the first round in nine in which prose grew
more slowly than code — by a factor of thirty.**

**THE REMOVAL AUDIT, DONE BY SURVIVAL RATHER THAN BY DIFF** (the predecessor is
not on disk — MINOR above). Everything my two predecessors certified as a rule, a
seed, a measurement or a graded correction, checked on this sha:

* **Still zero, as three rounds required:** `693`, `228`, `72 code`, `substrate`,
  `64 prose`, `161 code`, `225 physical`, `60 by lines`, `recommend`/`recommends`
  — **all 0**.
* **Every index figure still re-stamped:** `617` **13×**, `616` **3×**, `614`
  **2×** — identical to my predecessor's count, so nothing was silently restated.
* **Surviving and intact:** the `1,852`-opens arithmetic (expanded, at 380–390);
  the whole M14 `fdesc` refutation with its three comparison lines; `/dev/fd/N`
  named open; `.GIT/config` 3×; `stop_reason`'s *"ANSWERS ABOUT THE FINAL
  COMPONENT ONLY"* note and the narrowing it leaves; `_outside`'s docstring;
  `_LEDGER`'s three slots with `ledger_text` reading slot 2 at 5047; *"a rule's
  membership is part of its number"* ×2; *"naming a defect is not curing it"*;
  *"Zero of them today is a property of TODAY'S FILES"* ×2; the 264/270 survey
  rule, **re-stamped to 270/272 with 97 unmoved and the reason given** (F54 and
  M16 traded three `startswith` calls for three `in`/`==` compares).
* **Gone, and correctly gone:** *"a definition by comprehension has no
  cardinality"* and *"a path string is not a path"* — rhetoric, not rules. **I
  found nothing removed that was a rule, a seed, a measurement or a graded
  correction.**

**10 · M18 CORRECTED, AND THE ORCHESTRATOR CORRECTED THREE TIMES.** M18 at
1035–1042: ***"IT SAID THE ONE AND THERE ARE TWO"*** — `if fn == '.git':
continue` is named as the second uncounted, unnamed narrowing, line 938 is cited
as already listing both, and the drive is given. **And it takes the door's own
law about the door's own gift**: ***"THAT SENTENCE WAS A DOOR'S GIFT, WRITTEN IN
VERBATIM WITHOUT A DRIVE; a door's compliment is a claim, not a fact."*** The
`.GIT` reason (2) correction stands verbatim at 1046–1051. **The orchestrator's
`blind` figures do not reproduce and the maker's do — driven by me, both
regimes**, splitting each run at the last separator:

```
isolated control :  content half 'blind' = 0    ledger half = 7
live tree        :  content half 'blind' = 7    ledger half = 7
```

***0/7 and 7/7, to the digit.*** **`18` and `22` drove exactly**: a bare
`git init` leaves 18 files under the git directory and 18 index under `.GIT/`;
with one commit, 28 on disk and **22 indexed**. **And "eight output lines apart in
the same `_pr` f-string" is exact** — the two `RATIO` writes are source lines
**5547** and **5555**, `5555 − 5547 = 8`, inside one `_pr` f-string beginning
after 5492. *My predecessor's "twelve is eight" MINOR is discharged and the
figure was re-measured rather than carried.*

**DISCLOSURE 7'S FINDING STANDS, AND I COUNTED IT WITHOUT QUOTING IT.** The
ledger-shaped forging string occurs in the shipped source **exactly twice** —
line **5078**, a `self_test` fixture literal, and line **5272**, the disclosure
comment about the forgery. ***Two of the matches are this file's own fixture and
its own comment about the forgery; quoting the string forges the assertion
again, so this record does not contain it.*** The `_LEDGER` third slot is what
defuses both: `ledger_text` reads `_LEDGER[2]`, not stdout.

---

## CHARGE TWO · THE TWIN QUESTION — **VERIFIED, AND IT IS THE BEST THING IN THE ROUND**

**The claim, verified two independent ways.** The file says it first, at
4239–4241: ***"M17 · THE NOTE WINDOW HAS A ROW NOW — THE HOLE MY OWN REVERT
MATRIX FOUND IN MY OWN CURE: bounding it forward reddened NOTHING until this
line."*** And I drove it: **reverting the M17 forward bound (R5) reddens exactly
one row of 184 — the M17 row itself.** Delete that row and R5 scores 182/2,
identical to the control, and *"a real cure to a real leak"* ships ungraded.

***The maker's sentence is true. Its own instrument — clause (ii) of the
criterion it had just published, "every site it returns has a row that REDDENS
when that site alone is reverted" — convicted its own round before a door saw
it.*** That is the first time in this campaign that has happened, and I confirm
it.

**AND I SWEPT EVERY ROW IT WROTE AND EVERY ROW IT TOUCHED.** The round added six
rows (184 − 178). Every one is load-bearing, each under a revert of the site it
grades:

| new row | reddens under | |
|---|---|---|
| `F54 · .env.local` | R2 (pre-cure `endswith`) | ✓ |
| `F54 · …and .envrc` | R2 **and** R2c | ✓ |
| `F54 · THE CONFOUND` (bare `env/`) | R2b (undotted stem) | ✓ |
| `M16 · out-of-tree finding prints a real path` | RM16 **and** RB | ✓ |
| `M17 · note bounded at BOTH ends` | R5 | ✓ |
| `F53 · THE BOUNDARY` | RB2 | ✓ |

***Six for six. Clause (ii) is satisfied for every site this round created*** —
which is more than clause (ii) was satisfied for last round, and it is the
clause that caught the round. **And the rows it touched still hold**: RA (the
lexical fold) reddens both `F53 · envs/` rows at 180/4, exactly the delta my
predecessor measured, so this round's edits did not hollow last round's cure.
**The M17 row's third conjunct is disclosed in place as the confound** (`'nine
files' in _wn`), which stops an implementation that echoes nothing from passing.

---

## CHARGE THREE · THE ELEVENTH FACE — **FOUND: `.env~`**

The maker's answer is *"a count of the faces I found is not a count of the
faces,"* which is correct and which I adopt for my own sweep. Here is what I
tried, driven unless marked.

| candidate | result | how |
|---|---|---|
| **`.env~` — editor backup of the declared name** | **OPEN — F55** | driven; not gitignored, indexed, prefix oracle live at exit 0 |
| **`#.env#` — Emacs auto-save of the same** | **OPEN — F55, same arm** | driven; not gitignored, indexed |
| **`.env copy` / `.env 2` — Finder/duplicate spellings** | **OPEN — F55, same arm** | driven; indexed |
| `.ENV~` (case + tilde) | OPEN — F55, same arm | driven |
| `.env.local~`, `.env.swp`, `.env.bak`, `.env.save`, `.env.orig`, `.env.rej`, `.env.1`, `.env.tmp`, `.#.env` | **CLOSED** | driven; the dot-component survives the suffix |
| `.env.example` / `.env.dist` | **CLOSED — over-refused** | driven; MINOR above |
| `.env.local` / `.env.production` / `.env.<mode>.local` / `.envrc` / `production.env` | **CLOSED** | driven; F54's cure holds all of them |
| `SKIP_DIRS` vocabulary (27 conventions) | **OPEN but SAFE-DIRECTION** | M19; a prune miss sweeps wider |
| `LEADER` and `<!--` | **OPEN but SAFE-DIRECTION** | MINOR; more text read, not less |
| `pathlib` (rule membership hole) | **CLEARED — VACUOUS** | derived by AST; never imported |
| `shutil` (rule membership hole) | **CLEARED — VACUOUS** | derived by AST; four uses, all inside `self_test` |
| `_git`'s argv lists (rule membership hole) | **CLEARED** | derived by AST; six subcommands, all name-level, content never returns |
| every read site bypassing `stop_reason` | **CLEARED** | derived by AST; three `open` outside `self_test` (2326, 2342, 2695), all after the stop |
| `--derive` reaching a refused path | **CLOSED** | driven; `_globbed` is over the index, and the refusal text is identical for a real prefix and for `zzzz` |
| `id_rsa`, `.npmrc`, `.netrc`, `.pgpass`, `credentials.json` | **OPEN, DISCLOSED BY NAME** | driven; not held, and the file names all five |
| `/dev/fd/N`, `.GIT`, copy/APFS clone | **OPEN, DISCLOSED** | inherited; `.GIT` re-driven and re-priced this round |
| symlinked dir / chain / `..` / `./` / out-of-tree / hard link / case | **CLOSED** | RA, R1, RB, RB2 all reach their rows |
| SMB / exFAT trailing dot, bind mounts | **UNTESTED** | no share and no sudo in this lane — **fourth consecutive record carrying this cell; drive it or drop it** |

**The through-line, and it is different from round eight's.** Round eight's was
*"the architecture is closed and the membership is not."* **Round nine's is:
the membership was widened along the axis the maker looked at, and the axis it
looked at is the one the ECOSYSTEM writes with dots. The tools that copy a
secret do not use dots — they use a tilde, a hash, or a space.** F54 came from
the framework layer and was found in `package.json`. **F55 comes from the editor
layer, and no manifest names it** — which is the limit of the manifest test and
the reason I rule on it as I do below.

---

## CHARGE FOUR · THE EPISTEMICS, WHICH GO TO THE FOUNDER

### (1) THE MANIFEST TEST — **MECHANICAL, AND THEREFORE A RULE. BUT ITS DOMAIN IS SMALLER THAN THE CLASS.**

**It is a rule and not a slogan, and I proved that by executing it.** `git
ls-files` filtered by a manifest name pattern returns, on this tree, **seven
files** and nothing ambiguous:

```
Dockerfile   packages/spine/pyproject.toml   web/package-lock.json
web/package.json   web/tsconfig.json   web/vite.config.ts   web/vitest.config.ts
```

`web/package.json` declares `"vite": "^8.0.0"`, `vitest`, React 19 and
TypeScript. **The maker's claim that F54 was one `grep vite web/package.json`
away is true and I confirmed it in one command.** The test has the three
properties a rule needs and a slogan lacks: **an enumerable input** (`git
ls-files`), **a decidable filter** (a manifest name), and **a citable output**
(the declaring line). *A door can execute it and two doors can disagree about it
out loud.* On that question: **RULED SOUND.**

**Its domain is the finding.** A manifest declares the toolchains a *project*
depends on. **It does not declare the toolchains a *developer* runs** — the
editor, the shell, the backup tool, the file manager. **F55 is written by
software that appears in no manifest of any repository, ever.** So the manifest
test would have found F54 and would **not** have found F55, and the maker's
framing — *"enumerate the conventions of toolchains actually present, from the
tree's own manifests"* — is one clause too narrow: **the toolchains actually
present include the ones that touched the tree and left no declaration.** The
repair is small and I state it so it can be adopted: *enumerate from the
manifests **and from the artefacts on disk that no manifest explains** — a `*~`,
a `#*#`, a `.orig`, a `.swp` is a toolchain's signature without a manifest
entry.*

### (2) THE ZERO-OCCURRENCE TEST — **THE STRONGEST OF THE THREE, AND I RAN IT AS CHARGED. IT RETURNS AN INDICTMENT.**

Run against this file's other world-naming constants on the shipped sha:

* **`SKIP_DIRS`: 27 of 27 probed ecosystem directory conventions occur ZERO
  times.** Not one — see M19. **Mitigated by direction, not by vocabulary.**
* **`LEADER`: `<!--` and `-->` occur ZERO times**, in a tool whose primary
  subject is Markdown.
* **The manifest test itself: `package.json` 0, `pyproject.toml` 0, `manifest`
  0, `MANIFEST` 0.** *Test (2) run on test (1) returns test (1)'s absence.*
* **The round's own twin standard: `A NAME IS DECLARED OR IT IS GUESSED` occurs
  ZERO times**, while its parent *"a number is measured or it is remembered"*
  occurs twice.
* **My own F55: `.env~` 0, `#.env#` 0, `emacs` 0, `vim` 0, `autosave` 0** — and
  `.env.local~` **1**, the one tilde the rule survives.
* **`SKIP_NAMES`/`SKIP_STEM` is the ONLY constant that passes**: `.env.local` 7,
  `.envrc` 9, `dotenv` 12, `vite`/`Vite` 8, and all five unheld names present.

**MY RULING: the test is REAL, it is CHEAP, it is the most valuable of the three,
and it has one defect the maker should own — IT HAS NO DIRECTION.** It fires
identically on `SKIP_DIRS`, where a miss sweeps wider and is loud, and on
`SKIP_NAMES`, where a miss prints a key. **A door running it gets a list of
vocabulary gaps and must then do the whole direction analysis by hand — which
the file already knows how to do, at 999–1008, and which is not wired to the
test.** *Pair the zero-occurrence test with the file's own consequence
partition and it becomes a ranked finding rather than a list. Unpaired, it will
cry wolf on every prune this file ever writes.* **And the maker ran it on the
constant it had just been convicted on and on nothing else** — which is how F55
survived a round that published the instrument for finding it.

### (3) *"A NAME IS DECLARED OR IT IS GUESSED"* — **TRUE, AND IT IS THE BEST SENTENCE IN THE ROUND. IT IS ALSO NOT IN THE FILE.**

The reasoning is exactly right and I adopt it: *"A guessed name is a remembered
census with no number attached, so not one piece of this file's machinery for
catching remembered numbers can see it."* **That is the correct diagnosis of
both F54 and F55**, and it explains why nine rounds of identity machinery — inode
pairs, `realpath` folds, `islink`, `st_nlink`, case folds — found nine faces of
one kind and zero of the other: **every one of those instruments takes a NAME as
input and asks what it resolves to. None of them asks where the name came
from.**

**But the sentence occurs zero times in the artifact** (S3). Its parent occurs
twice, and the parent is load-bearing precisely *because* it is in the file where
a door trips over it. **A standard that lives only in the report it was written
for is the same thing this file convicts prose of being: a claim with no
harness.** *Ship it beside its parent and it will do work; leave it in the
report and it will be quoted approvingly by the next round and applied by none.*

### THE CLOSING, WHICH GOES TO THE FOUNDER — **RULED CORRECT, AND I WOULD STRENGTHEN IT**

> *"the class of 'what a secret IS' cannot be closed by a maker at all. It can be
> narrowed by a founder's declaration, or closed by a content test."*

**I rule this TRUE, and nine rounds of evidence support it more strongly than the
maker claims.** The maker has now written the name list three times — `{'.env'}`,
then `{'.env'} + endswith`, then `{'.env','.envrc'} + a dotted stem` — and a door
has broken it three times, each time with a spelling produced by ordinary
software the maker had not thought of. **F55 exists because the third list was
written by looking at frameworks and the break came from an editor.** There is
no reason to expect a fourth list to survive a fourth door, and the maker is
right that this is structural rather than a failure of care.

**Where I would strengthen it: the fork as stated is binary and there is a third
option the file already half-owns, which is the honest one to put on the desk.**
A content test is expensive and the founder has not priced it. A declaration is
cheap and is what the founder already gave. **The third is a DECLARATION OF
SHAPE rather than of name** — *"anything whose name derives mechanically from a
declared name is the declared thing"* — which is one `rstrip` and one
`removesuffix` wide, closes `.env~`, `#.env#`, `.env copy`, `.env 2` and the
whole backup/duplicate family at once, and requires the founder to declare
nothing new. **It does not close the class either, and the file should say so.
But it is strictly larger than the list and strictly cheaper than a content
test, and the fork as written does not offer it.**

### THE (d) SPLIT — **SOUND, AND THE DISTINCTION IS THE RIGHT ONE. IT ALSO SETTLES LESS THAN THE ROUND MAY THINK.**

The split: `test_fictional_register` answers a **boolean per file against a
fixed pattern**; `--derive grep` answers a **count against a caller-supplied
needle**; a prefix walk needs both halves, so the precedent covers **(d-print)**
and not **(d-derive)**.

**RULED SOUND, and the reasoning is exactly right.** The three properties that
make an oracle are all present in the deriver and all absent from the register
guard: **(i) the needle is caller-supplied**, so the questioner chooses what to
ask; **(ii) the answer is a count rather than a boolean**, so it discriminates
between "absent" and "present once" and "present twice"; **(iii) it is
repeatable at zero cost**, so it can be walked. **A fixed pattern answering a
boolean per file cannot be walked** — you can ask it one question and it is the
question its author chose. *The precedent genuinely does not transfer, and the
maker is right that a door citing `test_fictional_register` to bless a printing
refusal would be citing a different instrument.*

**And I drove the half that matters.** On the shipped sha the deriver's refusal
is **byte-identical for `zzzz` and for a real prefix** — so where the index
excludes a file, (d-derive) leaks nothing at all, not even a differential. **Where
the index does NOT exclude it, (d-derive) is a complete oracle**, and F55 is that
case tonight: `s`→1, `sk`→1, `sk_`→1, `sk_l`→1, `zzzz`→0.

**Which is what the split settles less of than it appears to.** *The distinction
correctly frees (d-print) from the precedent — but the FATAL in both round eight
and round nine is (d-derive), and (d-derive) is not governed by the read gate's
printing policy at all. It is governed by INDEX MEMBERSHIP.* So the sound
conclusion to draw from the split is not *"(d-print) may proceed"* but *"the
oracle's whole safety rests on `stop_reason` keeping the file out of the index,
which is the same single point of failure the last two FATALs went through."*
**One name test decides both the print and the oracle. The split shows they are
different questions; it does not give them different answers.**

---

## THE FINDING THAT OUTRANKS THE FINDINGS

*"**This round did almost everything a round can do, and the thing it did best is
the thing that convicted it.** It published a rule so a door could disagree with
it, and I did — and the rule returned 54 across 20 names in my implementation and
in its own, which is the first measurement in this campaign that two independent
hands agree on to the digit. It reversed a growth curve nine rounds old: prose
grew by two lines while code grew by sixty-five, and both prose lines are a
disclosure the guard forced. It found a defect inside its own cure and named the
direction of the failure correctly. It corrected the orchestrator three times and
was right three times, including once where it discarded inherited numbers and
measured its own. **And it reported, in the file, in writing, that its own
published criterion had failed — and then its own revert matrix caught its own
ungraded cure. That is a maker grading itself with an instrument sharp enough to
cut itself, which is the only kind worth having.**"*

*"**And the eleventh face was inside the round's own second instrument, unrun.**
The maker published the zero-occurrence test — *a count of zero occurrences of a
term the subject matter requires is the fingerprint of a class you cannot see* —
and ran it on `.env.local`, where it had already been convicted, and on nothing
else. Run it on the cure and `.env~` is zero, `#.env#` is zero, `emacs` is zero,
`vim` is zero, and `.env.local~` is **one**. **The file wrote the tilde exactly
once, on the one spelling where the tilde does not matter.** Round five: a census
of your own defects measures the records you re-read. Round six: an argument from
a definition measures the definition you reached for. Round seven: a law you
wrote down is the one you break next. Round eight: the sweep you invented to
bound the residual is the one thing no revert can redden. **Round nine: the test
you publish for finding what you cannot see is the test you do not run on
yourself.**"*

*"**The corollary, and it is the one for the founder.** The maker is right that a
maker cannot close this class, and it is right for a reason sharper than it
states: **every instrument this file owns takes a name and asks what it resolves
to, and not one asks where the name came from.** Nine faces were the same bytes
under another path and the architecture now holds against all of them — I drove
every entry I could build and it did not give. The tenth and the eleventh were
different bytes under a name nobody declared, and both were produced by ordinary
software doing its ordinary job: a framework writing `.env.local`, an editor
writing `.env~`. **The list has three elements and the world has a hundred, and
the world's hundred are not written down anywhere the list can read.** That is
not a defect the next round can cure by adding a fourth element. **It is a fork,
and it is the founder's, and the maker has now named it correctly twice.**"*

---

## DISPOSITION (the door's)

1. **Close `.env~` (F55).** Strip trailing backup marks before the component
   split — `c.rstrip('~#')` — which closes `.env~`, `#.env#`, `.ENV~` and
   `.env~~` in one expression. **Handle the space family separately** (`.env
   copy`, `.env 2`) or say in writing that it is left, with the reason. **Then
   drive the cost the way F52's, F53's and F54's were driven: index with and
   without, on the live tree.** And **write down what the component separator IS**
   — the current rule's boundary is dots-yes, tildes-no, spaces-no, and that is
   nowhere in the file.
2. **Run the zero-occurrence test on every constant, not on the cured one
   (M19).** Publish the result **paired with the file's own consequence partition
   at 999–1008**, so each gap comes out ranked by direction rather than as a flat
   list. `SKIP_DIRS` is 27/27 and safe; `SKIP_NAMES` was 1/1 and fatal; a test
   that cannot tell those apart will be ignored by the third door that reads it.
3. **Put the three instruments IN THE FILE (S3).** The criterion the file
   publishes is the one the file says cannot see this class. The three that can
   are in a report. **`A NAME IS DECLARED OR IT IS GUESSED` belongs beside `a
   number is measured or it is remembered`**, in the same paragraph, where the
   next hand trips over it.
4. **Widen the manifest test by one clause and cite the reason.** Manifests
   declare project toolchains, not developer toolchains. **F55 was written by
   software that appears in no manifest anywhere.** Add: *artefacts on disk that
   no manifest explains are a toolchain's signature* — a `*~`, a `#*#`, a
   `.swp`, a `.orig`.
5. **Name the `.env.example` cost (MINOR).** The stem now refuses the one dotenv
   spelling that is conventionally committed and conventionally secret-free.
   That is the accepted hammer direction; it is not the accepted silence.
6. **Drop `pathlib` and `shutil` from the census's disclosed membership holes, or
   mark them VACUOUS.** Both are empty on this sha and a hole list that does not
   separate live from empty prices neither.
7. **Publish the revert matrix's member list.** Seven reverts are named and 45
   pairs requires ten. **The disjointness figure is the strongest claim in the
   disclosure and it is the one a door cannot check.**
8. **Drive the SMB / exFAT / bind-mount cell or delete it.** This is the fourth
   consecutive record carrying it untested. It is now furniture.
9. **On the fork to the founder: add the third option.** A shape declaration —
   *anything whose name derives mechanically from a declared name is the declared
   thing* — is one expression wide, closes the whole backup and duplicate family,
   requires no new founder declaration, and does not pretend to close the class.
   **The fork as written offers a cheap thing that keeps breaking and an
   expensive thing nobody has priced. There is a middle and the file should say
   what it does and does not buy.**

---

## MY OWN CLAIMS I COULD NOT FULLY DERIVE — stated separately, as the charge requires

1. **`617` — I cannot tell you whether it was right when it was stamped.** The
   tree it was measured on no longer exists: `4f4da5e` was HEAD at the stamp and
   `9670845` is HEAD now, and the untracked set at 21:0x is unrecoverable. **My
   reconciliation — 588 tracked + 29 untracked = 617, then +18 tracked and −16
   untracked = 619 — requires assuming an untracked count of 29 that I inferred
   from the arithmetic rather than measured.** *The cost-zero claim needs none of
   this and reproduces three ways; the absolute figure rests on an inference and
   I mark it as one.*
2. **R3 is unchecked, and my ten-revert matrix is mine and not the maker's.** I
   could not construct a mutation matching *R3 = 181/3 with one private row*;
   dropping `islink` gives 176/8 and dropping `st_nlink` gives 174/10. **My
   disjointness figure (34 of 45 empty, 11 overlaps) is therefore not comparable
   to the claimed 40 of 45**, and the claimed figure stays unverified rather than
   refuted.
3. **The removal audit is by SURVIVAL, not by DIFF.** The predecessor artifact
   (`2548dbe0…`, 345,092 / 5,519) is **not on disk** — I searched every `.py`
   between 330 KB and 400 KB modified since 2026-08-29 across the whole
   filesystem, every name variant, every sibling session scratchpad, the job tmp
   tree, and `~/.Trash`. **So the charge's premise that "the predecessor artifact
   was kept on disk" is not something I can confirm**, and *"~140 lines of
   narration came out and names what"* is not checkable by me as a diff. **The
   growth figure itself survives two-ended** — my classifier is byte-exact on the
   shipped sha and my predecessor published the baseline independently — and my
   survival audit found nothing load-bearing missing. **But "nothing was
   estimated" is a claim about an instrument I do not have.**
4. **F55's FATAL grade rests on a judgement I will state rather than bury.** The
   mechanism, the gitignore result, the index and the oracle are all **driven**.
   What is a judgement is that `.env~` is inside the founder's declaration of
   `.env`. **I ruled that it is, because it is the same bytes under a name derived
   mechanically from the declared one by software the developer did not choose to
   run** — and because `SKIP_STEM` already generalizes past the declaration and
   generalized the axis that does not carry backups. A reasonable door could grade
   this SEVERE on the ground that the file routes the fork to the founder. **What
   would move me: a sentence in the file naming backup spellings as out of scope.
   There is none — `.env~` occurs zero times.**
5. **I did not confirm that any editor on THIS machine is configured to write
   `.env~`.** Emacs's `make-backup-files` defaults to `t` and vim's `backupext`
   defaults to `~`; I read those defaults from knowledge, not from a config in
   this tree. **The dormancy argument does not depend on it** — seven prior FATALs
   were graded with zero live subjects — but the "one editor-save deep" phrasing
   does.
6. **The `#.env#` and `.env copy` variants I drove to INDEX and to `stop_reason`,
   but I drove the prefix oracle only on `.env~`.** The mechanism is identical and
   the index membership is driven for all three; **I did not walk the oracle
   character by character on the other two.**
7. **The exhaustive negative I did not close.** I found one new face, cleared
   five candidate classes by AST derivation, drove nine spellings shut and four
   open, and left one cell untested for the fourth round running. **I am not
   claiming there is no twelfth.** The architecture I believe is closed; the
   membership I do not, and *a count of the faces I found is not a count of the
   faces* — the maker's own law, adopted from three doors back, and it binds this
   record exactly as it binds that file.
