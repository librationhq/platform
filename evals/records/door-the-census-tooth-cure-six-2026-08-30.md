# DOOR RECORD — THE CENSUS TOOTH, CURE ROUND SIX (2026-08-30, REFUSE)

**The artifact:** `crucible/check_census.py` sha
`8828b1f13e6de04cda35ac3cf740de896d077799cfaa3230d492675608a403f9`, mtime
`2026-08-30 18:35:39`, **298,432 bytes, 4,855 lines** — sha, size, line count and
mtime re-read at close, **all four unchanged**. Read-only door, own worker
`SPINE_TEST_WORKER=98`, `PYTHONDONTWRITEBYTECODE=1` and `python3 -B` on every
drive, every plant, decoy and revert copy outside the repo under the
scratchpad. **Zero `.pyc` written anywhere in the tree**
(`find . -name '*.pyc' -newermt '2026-08-30 18:40:00'` → empty);
`crucible/__pycache__/` still holds its one 15:52 entry, byte-for-byte.
`check_cites.py` untouched, sha `1b4c09d433ed443fbb0126516278194b9618e185…`,
mtime `2026-08-29 19:19:22`. **No real `.env` was ever opened by this hand or by
the tool** — every secret in this record is a decoy of my own writing in a
tempdir, every printed value is redacted, and the one measurement taken against
the real file was `os.stat`, which opens nothing.

**The charge came first at the maker's own DISCLOSURES.** Twelve clauses.
**Ten reproduce, several of them to the digit and one to the line of a sealed
record.** One is a definitional near-miss. One — the structural claim of
disclosure 7 — is **false, and I falsified it with a drive rather than an
argument.**

**And then the round broke where it was asked to be looked at: Charge Two.**
The exhaustive claim is offered from POSIX semantics rather than from a sweep,
which is the stronger kind of argument and I credit it for that. **It is still
false, and it is false on the default filesystem of the machine this tool runs
on, with no link of any kind.** The eighth face was found, it needs no
attacker, the walk finds it by itself, and the tool prints the key.

---

## THE VERDICT

**REFUSE — one FATAL, one SEVERE, two MODERATE, five MINOR.**

*"**This round did the hardest thing a maker on this campaign has done.** It
stopped curing faces and cured the SHAPE: one identity test replacing three
name conditions, called from the two places in the file that open anything,
with the de-dup it replaces DELETED rather than kept beside it. It found a
seventh face in its own cure while writing it. It corrected M11 UPWARD, against
its own recommendation, by execution. It withdrew three of its own claims. It
caught a defect in its own new work — the `index_note` `[:4]` slice — by the
campaign's own twin question, and cured it. **Every one of those checks out, and
I drove every one of them to red on a revert.***

*But the sentence that closes it is `st_nlink`'s definition, and `st_nlink`
counts DIRECTORY ENTRIES while `stop_reason` takes a PATH. **On APFS as this
repo is mounted — case-insensitive, verified — one inode has sixteen paths and
`st_nlink` says 1.** A secret stored as `.ENV` is a working `.env` for every
consumer on this machine, it has no link, no second entry, and no symlink; it
is INDEXED, opened TWICE, and its key line is PRINTED TO STDOUT. The tool's own
stop answers `''` for `.ENV` and `'a protected name in its path'` for `.env`
**on the same inode.** The identity test still has a NAME test as its first arm,
and a name test on a case-insensitive filesystem is the one-of-N this round was
written to escape."*

---

## FATAL

### F52 · A CASE-VARIANT SPELLING OF A PROTECTED NAME IS INDEXED, READ TWICE AND PRINTED — THE EIGHTH FACE, WITH NO LINK OF ANY KIND, FOUND BY THE WALK ITSELF

**The filesystem first, because the whole finding rests on it.** The repo is on
`/System/Volumes/Data`, APFS, **case-insensitive** — driven, not assumed:

```
$ python3 -B -c "import os; print(os.path.exists('/Users/…/Libration AI Platform/CRUCIBLE/CHECK_CENSUS.PY'))"
True
```

**The mechanism is one sentence.** `stop_reason`'s first arm is
`any(c in SKIP_NAMES or c.endswith(SKIP_SUFFIXES) for c in parts)` — an
**exact-case** string compare, on a filesystem where the kernel compares names
case-**insensitively**. `SKIP_NAMES` is `{'.env'}`, one spelling of sixteen.

**(a) THE SECRET IS READ AND PRINTED.** Fixture outside the repo, a decoy `.ENV`
written by this hand, no link of any kind:

```
stored name(s): ['.ENV', 'a.md']
open('.env') works?  True  31 bytes        ← the SAME inode under the honest name
.ENV  nlink= 1   islink= False
```

```
INDEX  : ['.ENV', 'a.md', 'b.md']
opens on SECRET INODE (st_dev,st_ino): 2       ← the NUL sniff and F49's strict decode
```

```
$ python3 -B crucible/check_census.py
AMBER UNDECLARED_FOOTPRINT   .ENV:1  `nine files`
      CASE_DECOY_KEY=<REDACTED> covering nine files
```

***The tool prints the contents of a working `.env` to stdout.*** Two opens on
the decoy inode, graded by `(st_dev, st_ino)` and not by `realpath` — the strict
rule this campaign established in round five.

**(b) THE STOP CONTRADICTS ITSELF ON ONE INODE.** This is the finding in two
lines, and it is the reason it is FATAL rather than a limit:

```
stop_reason('…/case/.ENV') -> ''
stop_reason('…/case/.env') -> 'a protected name in its path'
os.stat('.env').st_ino == os.stat('.ENV').st_ino  ->  True
```

**Same bytes. Same inode. One path refused, one path read.** The function whose
docstring says *"`stop_reason` reads what the file IS"* reads what the file is
CALLED, and on this filesystem a file is called sixteen things.

**(c) IT IS NOT A HAND NAMING A PATH.** This is the distinction that separates
F52 from round five's M10 and from `/dev/fd` below. **`os.walk` returns the
stored spelling**, so the WALK finds `.ENV` on its own: no hand, no glob, no
argument. `INDEX: ['.ENV', …]` above is the walk's own output over a tree
nobody pointed at.

**(d) AND `git subtracts it` IS ONE CONFIG EDIT — WHICH IS THE FILE'S OWN
SEVERITY SENTENCE, VERBATIM.** In the git regime with `.gitignore` naming
`.env`, macOS git defaults `core.ignorecase=true` and subtracts `.ENV`, so the
face is dormant. Then:

```
$ git config core.ignorecase false
$ git check-ignore -v .ENV
rc=1                                   ← git no longer subtracts it
$ python3 -B crucible/check_census.py
AMBER UNDECLARED_FOOTPRINT   .ENV:1  `nine files`
      CASE_DECOY_KEY=<REDACTED> covering nine files
```

The file's own words at the stop: ***"A secret must not be one config edit away
from being read."*** It is one config edit away from being read **and printed**,
and the config is git's, which is the mechanism this round's own closing
paragraph names as *"the exact reasoning F50 and F51 both convicted."*
`self_test` runs in a bare tempdir on purpose — and in a bare tempdir there is
no `core.ignorecase` to save it at all.

**WHY THIS IS THE FILE'S OWN CONVICTED SPECIES, A FIFTH TIME — AND WHY THE
REDESIGN DID NOT ESCAPE IT.** The round's thesis is right: *"A name test can
only ever enumerate spellings."* **The cure kept the name test as arm one and
enumerated one spelling.** F47 cured one of three read sites; M9 cleared
`subprocess.run` on one of three defaults; F50 cleared `os.stat` on one of two
outcomes; F51 graded `os.link` on one of two consequences; **F52 tests
`SKIP_NAMES` on one of sixteen spellings, on the filesystem the tool is sitting
on while it says so.** The identity arms (`islink`, `st_nlink`) cannot help,
because there is nothing to identify: one entry, one link, one inode, one name
— spelled sixteen ways by the kernel.

**DORMANT ON THIS TREE, WHICH IS THE POSTURE F48, F49, F50 AND F51 WERE ALL
GRADED FATAL IN.** No file in this repo is a case-variant of a protected name
today. The file's own ledger printed the governing standard on every run I made:
***"Zero of them today is a property of TODAY'S FILES, not of this tool."***

**THE FIX IS ONE `.lower()`, IT COSTS THE SUITE NOTHING, AND I DROVE IT.**

```
    if any(c.lower() in SKIP_NAMES or c.lower().endswith(SKIP_SUFFIXES)
           for c in parts):
```

```
$ python3 -B crucible/check_census.py           # the .ENV fixture, fixed copy
AMBER UNDECLARED_FOOTPRINT   a.md:1  `nine files`
  AMBER 1 … 1 of 2 indexed (0 binary skipped; 1 × a protected name in its path:
  ['.ENV'] — 1 file NOT indexed and never opened, …)
$ python3 -B crucible/check_census.py --self-test
exit=1 pass=167 FAIL=2        ← identical to the isolated control, to the row
```

It over-refuses on a case-SENSITIVE volume — a genuinely distinct `.ENV` would
be refused there — and **that is the safe direction and the same hammer the
maker already accepted, out loud, for the path-component test**: *"run this tool
inside a tree whose own path has a component named `.env` and it refuses every
file… That is loud and correct rather than silent and wrong."* The same sentence
covers this, and it is already written in the file.

---

## SEVERE

### S1 · THE EXHAUSTIVE CLAIM IS FALSE, AND IT IS FALSE BECAUSE `st_nlink` COUNTS DIRECTORY ENTRIES WHILE `stop_reason` TAKES A PATH

The claim, offered as the reason a redesign closes a class:

> *"A directory entry can reach an existing inode in exactly two ways: another
> entry (a hard link, which `st_nlink` counts) or a symlink (which
> `os.path.islink` sees at the link). That is `st_nlink`'s definition, not a
> list of attacks I imagined."*

**THE FORM OF THE ARGUMENT IS RIGHT AND I WANT TO SAY SO FIRST.** A claim from
POSIX semantics is a different and better kind of argument than a claim from a
sweep, and this campaign has graded four sweeps FATAL for pretending to be
proofs. *An enumeration you can derive from a definition is the only exhaustive
negative a maker can honestly offer.* **The maker reached for exactly the right
instrument.**

**AND THE PREMISE IS TRUE. THE CONCLUSION DOES NOT FOLLOW, BECAUSE THE
FUNCTION'S ARGUMENT IS NOT A DIRECTORY ENTRY.** `st_nlink` counts *links* —
directory entries in the filesystem's own namespace. `stop_reason(path)` is
handed a **path**, and a path is resolved by a lookup routine that is not
required to be injective on names. Two independent counterexamples, both driven
on this machine, both with `st_nlink == 1` and `islink == False`:

**(i) THE CASE-INSENSITIVE LOOKUP — F52 above.** Sixteen paths, one entry,
`st_nlink == 1`. This is not a link; it is the *same* entry answering to more
than one spelling. The definition of `st_nlink` is silent about it because
`st_nlink` is not the thing that resolves names.

**(ii) `/dev/fd/N` — A PATH WITH NO DIRECTORY ENTRY AT ALL.** macOS's `fdesc`
filesystem gives every open descriptor a path. Driven, against a decoy `.env`:

```
/dev/fd path        : /dev/fd/3
  islink            : False
  st_nlink          : 1   isreg: True
  stop_reason       : ''
  _read_text        : READ 46 chars  <<< SECRET REACHED >>>
```

`_read_text` — the one place every deriver and `check` open a file — **read the
secret through it.** Its entry condition is weaker than F52's (a hand or a
parent process must hold the descriptor and name the path, which is M10's
*"a hand naming a path is a hand choosing it"*), so it is not the FATAL. **It is
here because it is a second, independent way the enumeration is not closed**, and
because two independent counterexamples is what turns "you missed one" into
"the argument does not hold."

**WHAT I TRIED AND WHAT I CLEARED — because saying what I tried is not the same
as saying none exists.**

| candidate | result | how |
|---|---|---|
| hard link (`ln .env x`) | **CLOSED** | `st_nlink > 1`; revert R3 fails 3 rows |
| symlink (`ln -s .env x`) | **CLOSED** | `islink`; revert R2 fails 4 rows |
| `.env` / `foo.env` **directory** component | **CLOSED** | components test; revert R1 fails it |
| hard link whose `.env` is OUTSIDE the tree | **CLOSED** | `st_nlink` needs no search — driven |
| **case-variant spelling** (`.ENV`, `PROD.ENV`) | **OPEN — F52** | driven; key printed |
| **`/dev/fd/N`** | **OPEN** | driven; `_read_text` read it |
| Unicode NFC/NFD (`café.env`) | **cleared, not a face** | `.env` is pure ASCII and has no normalization variant; both spellings return `'a protected name in its path'` — driven |
| trailing `.` / trailing space (`.env.`) | **cleared on APFS** | distinct inodes here (driven); would need re-testing on SMB/exFAT, which strip them — **untested** |
| second mount / bind mount | **cleared by reasoning, not driven** | macOS has no file bind mount; a second mount aliases a DIRECTORY and preserves basenames, so no file acquires an unprotected name. **No sudo; reasoned only.** |
| APFS clone (`cp -c`), plain copy | **disclosed by the maker**, outside any identity rule | driven in Charge Four below |
| FUSE lying about `st_nlink` | **disclosed by the maker** | not driven |
| firmlinks (`/Users` ↔ `/System/Volumes/Data/Users`) | **cleared** | `islink` False and a second path, but the basename survives, so arm one catches it |
| `normpath`'s lexical `..` collapse dropping a `.env` component | **cleared** | every collapse that removes it resolves away from the secret |

**THE CORRECT RESTATEMENT, WHICH IS STILL STRONG AND WHICH I WOULD ACCEPT.**
*"Within one filesystem namespace, the ways a second DIRECTORY ENTRY reaches an
inode are exactly two, and both are closed. What is not closed is the mapping
from PATH STRINGS to entries: a case- or normalization-insensitive lookup, and
synthetic namespaces like `/dev/fd`, give one entry many paths, and `st_nlink`
does not count those because they are not links."* That sentence is true, it is
derivable, and it names its own boundary — which is all the maker was reaching
for.

---

## MODERATE

### M12 · THE M7 CURE IS ITSELF A CHECK WHOSE SILENCE AND SUCCESS ARE INDISTINGUISHABLE — `findall(...)[-1]` IS NOT "BY CONSTRUCTION"

The disclosure:

> *"THE RULE IS `finditer(...)[-1]` AND IT IS A RULE, NOT A LONGER SHAPE: every
> finding prints BEFORE the `---` separator and the ledger prints after it, so
> the tool's own line is the LAST match **by construction**, whatever any file
> it swept happens to quote. A longer anchor would only be the next thing a
> record quotes."*

**THE HALF THAT IS TRUE IS TRUE AND I RE-DROVE IT.** Findings do print before
the separator, so for text a swept file *quotes* the rule holds. I reproduced
the real failure end to end — see VERIFIED TRUE.

**AND THE "BY CONSTRUCTION" IS FALSE, BECAUSE THE LEDGER LINE ECHOES ARBITRARY
TEXT AFTER ITS OWN CAPTURED NUMBERS.** The `print` that carries `AMBER … files
scanned N` continues, **on the same line**, with `({index_note(ROOT)})` — and
`index_note` prints file **paths**: the stopped list, the unread list, the
symlinked-directory list. A path is arbitrary text. Driven — one symlink whose
NAME is ledger-shaped:

```
$ ls -1
a.md
AMBER 7   instrumented 0   unread 0   files scanned 9
b.md
crucible

all matches: [('142', '3'), ('7', '9')]
search  -> ('142', '3')      ← the PRE-CURE rule, and here it is CORRECT
[-1]    -> ('7', '9')        ← the CURE, reading a FILENAME
```

**THE CURE MOVED THE BLINDNESS RATHER THAN CLOSING IT**, and in this fixture it
moved it onto the side where the pre-cure rule was right.

**AND IT GOES VACUOUS, WHICH IS THE CHARGE'S OWN QUESTION LANDING INSIDE THE
ANSWER TO IT.** The isolated control fails two F31 rows (the disclosed location
artefacts). Add that one symlink to the same tree and **nothing else**:

```
control                  exit=1  pass=167  FAIL=2
+ one ledger-named link  exit=1  pass=168  FAIL=1
  pass  F31 · a DIRECTORY sweeps the indexed files under it        want=>1 file swept got=('7', '9')
  pass  F31 · …and `.` is the ROOT, not an empty prefix …          want=>1 file swept got=('7', '9')
  FAIL  F44 · the same file named TWICE is swept ONCE              want=… got=('7', '9')
```

***Two red rows went GREEN on a number the tool never printed, and a third row
graded a filename.*** That is *"a check whose silence and whose success are
indistinguishable"* — the campaign's own twin question — **inside the cure
written for a self-test row that the file itself says "would have passed with
the dedup removed."**

**Not FATAL, and I will defend the line.** It is `self_test`-only; no production
path parses stdout; the entry condition is a file deliberately named like a
ledger line, which no honest tree has. **It is MODERATE because the CLAIM is
load-bearing** — *"a RULE, NOT A LONGER SHAPE"* is the whole reason the maker
declined a longer anchor, and `[-1]` is a longer shape: the next thing a *path*
spells rather than the next thing a *record* quotes. The correct rule is one
line and it really is by construction: take the text after the last separator
(`s.rsplit('-' * 78, 1)[-1]`) before searching, or capture the two numbers
before `index_note` is spliced onto the line.

### M13 · ON THE LIVE TREE THE SECRET STOP FIRES ON NOTHING AND THE LEDGER CANNOT SAY WHETHER IT IS IN FORCE

Disclosure 8's arithmetic is **TRUE** and I ruled for it below: the old `1` did
under-count, because the pre-cure name test ran *above* the git-ignored test and
took `.env` out of the walk before `n_df` could count it. `git subtracted 2
ignored files` is the honest number.

**The consequence the correction creates is not disclosed.** `n_df` and
`stopped` are mutually exclusive branches of the same loop, and the git test now
runs first. Driven on the live tree:

```
index: 614   binary skipped: 2   stopped: 0   unread: 0
  AMBER 1972 … 613 of 614 indexed (2 binary skipped; git subtracted 2 ignored
  files and 22 ignored directories …)
```

***`stopped: 0`.*** The `.env` in this repo is excluded by **git**, not by the
stop; `stop_reason` never sees it. So `index_note`'s clause — the one that
claims to name *"every file the stop refused, by name and with its reason"* —
prints **nothing at all**, and a reader asking the ledger *"is my secret
protected by this tool or by my `.gitignore`?"* gets no answer either way.

**This is not a leak** — the file is not read on either path — and I am not
grading it as one. **It is a MODERATE because it makes the round's central
guarantee unobservable in the mode a door runs**, on the tree it ships to, and
because the tool's whole doctrine is that git-subtraction is not a security
boundary. One clause: count and name the protected paths git already removed,
or run the stop before the git test and let `stopped` claim them. *The stop that
never fires is indistinguishable from the stop that is not there.*

---

## MINOR

* **`finditer` in the comment, `findall` in the code.** The disclosure says
  *"THE RULE IS `finditer(...)[-1]`"*. `re.finditer` returns an iterator and
  `iterator[-1]` raises `TypeError`; the code is `LEDGER.findall(s)` then
  `m[-1]`, which is correct. **The sentence describes code that would not run**,
  in the file whose thesis is that a written claim is derived or it is
  remembered.
* **`F47` occurs 43 times on the shipped file, not 41.** Rule stated and run:
  `re.findall(r'\bF47\b', src)` → **43**. Round five derived **41** on the
  pre-cure sha and that was exact there. If the `41` is quoted against the
  pre-cure sha it is right; **against the shipped file it is two low**, and the
  round's own convention of stamping each count with its sha is what makes the
  difference checkable — so stamp this one too.
* **The substrate/detector figures do not re-derive, except the one that
  matters most.** Under the membership round five recorded, plus `stop_reason`
  in the substrate (it is new and it is substrate): **substrate code-only = 181,
  EXACT.** Physical is **711** with blanks and **690** without, against the
  stated **693**. Detector under that same membership is **177 / 58**, against
  the stated **228 / 72**; I searched every subset of fifteen further detector
  candidates up to size four and **found no membership giving 228 physical with
  72 code** (several give 72 code, none with 228). The stated ratios are
  internally consistent (693/228 = 3.04, 181/72 = 2.51), so **the arithmetic is
  right and the membership is what I cannot recover.** *This is the third round
  running that this pair of numbers has been asserted without a membership a
  reader can execute; the fix is to print the member list beside the figures,
  exactly as `tests/witnesses` was fixed by printing its rule.*
* **`derive_ast`'s "64 prose" needs its rule stated; 225 and 161 are exact.**
  `derive_ast` 61 + `_derive_set` 50 + `_derive_calls` 57 + `_literal_members`
  49 + `_dedup` 8 = **225 physical**, and non-blank non-comment non-docstring =
  **161 code** — both to the line. Prose counted as *docstring + comment lines*
  is **60**; the stated **64** is `225 − 161`, which counts the 4 blank lines as
  prose. Both defensible, neither stated.
* **One new row I could not drive to red.** *"F50 · a BROKEN symlink still
  RAISES and lands in `unread` — the stop sits after `os.stat` for exactly
  this"* is the one case in the F50/F51/M10 block whose revert (moving
  `stop_reason` above the `os.stat`) I did not build, so I have not proved it
  can fail. Every other new or reworked row in the block I drove red on a
  revert; this one I am reporting as unmeasured rather than as passing.

---

## VERIFIED TRUE — the door's own outputs

**THE SELF-ACCOUNTING REPRODUCES.** sha, **4,855 lines**, **298,432 bytes** all
exact. `--self-test` → **169 `pass` rows, 0 `FAIL`, `self-test: ALL PASS`, exit
0**, and the count closes independently: the isolated control copy is
**167 pass / 2 FAIL** and **167 + 2 = 169**. Zero `.pyc`. `check_cites.py`
sha and mtime unmoved.

**EXACTLY ONE FILE WRITTEN — ATTRIBUTION CHECKED, INCLUDING THE ENTRIES THAT
APPEARED UNDER ME.** `git status` carries thirteen ` M` entries at my close,
two more than the maker's eleven. **Every one of the thirteen is under
`packages/spine/`, `scripts/land.sh` or `web/src/`; not one is under
`crucible/`.** The two that appeared during MY round —
`packages/spine/intake/tripwire.py` (18:44:15) and
`packages/spine/tests/test_intake.py` (18:45:34) — carry mtimes **after the
artifact's own 18:35:39**, which is independent corroboration that they are not
the maker's; the coordinator attributes them to a live lane on worker 97. **The
attribution holds.**

**`stop_reason`'s FOUR ARMS AND ITS TWO PRODUCTION CALL SITES — DERIVED BY AST,
NOT READ.** Rule: `ast.Call` whose func is the `Name` `open` or `_read_text`,
attributed to the enclosing **top-level** function:

```
_read_text             open         1        check                  _read_text   1
repo_files             open         2        derive_ast             _read_text   1
self_test              open        56        derive_grep            _read_text   1
                                             self_test              _read_text   1
```

**Exactly as claimed, to the call.** The four `Return` arms are `'a protected
name in its path'`, `'a symbolic link'`, `f'{st.st_nlink} names reach it and
this walk holds one'`, `''`. `stop_reason` is called from **`repo_files` 1 ·
`_read_text` 1 — two production sites, and nothing else.** I also swept the
attribute form (`io.open`, `os.open`, `pathlib.read_text`, `.popen`, `.read`)
and found **no other read path anywhere in the file**. *One caution I owe:
attributing by the INNERMOST enclosing function moves one `open` to a nested
`def scan`, which is lexically inside `self_test` — "everything else inside
`self_test`" is true either way, but the enumeration is only clean under
top-level attribution, and the rule should say which.*

**THE INODE DE-DUP WAS DELETED, NOT MOVED, AND THE STOP PRECEDES BOTH
`open()`s.** No `inos` set survives anywhere in the file; the comment where it
stood says so and says why (*"A cure that has to be kept alongside the rule that
makes it unreachable is a fourth condition racing an open class"*). In source
order inside the `for fn in fns` loop: `os.stat` → `stop_reason` → the NUL
sniff `open` → the F49 strict-decode `open`. **Round five's MINOR — that the
de-dup dropped a name AFTER both reads — is closed by deletion, which is the
better of the two available cures.**

**THE SEVENTH FACE: THE PRE-CURE DEFECT REPRODUCES AND THE CURE CLOSES IT — BOTH
DRIVEN.** Isolated copy with `stop_reason`'s components test reverted to a
basename test (which is what round five shipped), a `.env/` directory and a
`foo.env/` directory, each holding a decoy:

```
=== PRE-CURE (basename test) ===
AMBER UNDECLARED_FOOTPRINT   .env/production:1  `nine files`
      DECOY_D7=<REDACTED> covering nine files
AMBER UNDECLARED_FOOTPRINT   foo.env/staging:1  `eight files`
      DECOY_D8=<REDACTED> covering eight files

PRE-CURE   index=['.env/production', 'a.md', 'foo.env/staging']  opens-on-decoy-inodes=4
SHIPPED    index=['a.md']                                        opens-on-decoy-inodes=0
```

**Both shapes indexed, each opened twice, both keys printed — and the shipped
file indexes neither and opens neither.** The `SKIP_SUFFIXES` half (`foo.env/`)
is cured too, which the disclosure claims and which I confirm. The named-path
and glob halves are covered by the six `M10` rows, all six of which I drove red
on a revert. **This is a maker finding a face in its own cure while writing the
cure, and it is the best thing in the round.**

**THE REVERT MATRIX — I BUILT MY OWN RATHER THAN RE-RUNNING THE MAKER'S.** My
rule: for each cure this round shipped, one isolated copy outside the repo with
exactly that cure reverted, `--self-test` run from its own directory so the
control's disclosed F31 location artefacts are visible.

| revert | pass | FAIL | rows beyond the control's two |
|---|---|---|---|
| **control** | 167 | **2** | both `F31` location artefacts, exactly as disclosed |
| R1 · components → basename | 163 | 6 | 4: the `.env` DIRECTORY, the named `lane/.env/production`, and both aggregate rows |
| R2 · drop `os.path.islink` | 159 | 10 | 8: four F50 symlink rows, `index_note`, `M10 notes.md`, both aggregates |
| R3 · drop `st_nlink > 1` | 159 | 10 | 8: three F51 hard-link rows, `index_note`, `M10 far.md` + `hardnote.md`, both aggregates |
| R4 · drop the stop in `_read_text` | 161 | 8 | **6: every `M10` row** |
| R5 · `m[-1]` → `m[0]` (M7) | 167 | 2 | **0 — exactly as disclosed** |
| R6 · grouped reasons → flat `[:4]` | 166 | 3 | 1: `index_note` names every stopped file WITH ITS REASON |
| R7 · drop the stop from the walk | 156 | 13 | 11 — the superset, incl. `F19 · the key file is neither INDEXED nor OPENED` |

**167 + 2 = 169**, the assertion count independently. **Every cure reaches.
Nothing "never reached."** Private rows under my matrix: R1 → 1 (`.env`
DIRECTORY), R2 → 4, R3 → 3, R4 → 2. R6's single row is shared with R2 and R3 —
**which is precisely the "nested, no private row" shape the maker discloses, and
the disclosure is ADEQUATE**: the cure demonstrably reaches (revert it alone and
a row goes red), it simply shares its row with two neighbours that change what
is in `stopped`. *Privacy is a property of the matrix you choose, not of the
cure; saying so out loud is the right disclosure and the maker said it.*

**THE `revE` DISCLOSURE IS ADEQUATE, AND I CLOSED IT BY BUILDING THE ENTRY
CONDITION IT NAMES.** The maker says the M7 revert has no failing row in an
isolated copy *because its entry condition is a door record living in the tree*.
I copied `door-the-census-tooth-cure-five-2026-08-30.md` into two fixture trees
outside the repo and re-ran:

```
control (with the record present)   exit=1 pass=168 FAIL=1
  pass  F31 · …and `.` is the ROOT …          want=>1 file swept got=('183', '2')
revert m[-1] → m[0]                exit=1 pass=167 FAIL=2
  FAIL  F31 · …and `.` is the ROOT …          want=>1 file swept got=('1', '1')
```

***`got=('1', '1')`.*** That is the round-five record's own line 515 —

```
AMBER 1   instrumented 0   unread 0   files scanned 1 of 2 indexed  ——  AND
```

— **character for character**, at that line number, in a record whose mtime is
`2026-08-30 17:52:37` over a tool whose mtime that round was `17:19`. **The
disclosure is exact, the cure reaches, and the reason it has no isolated row is
the reason given.** *(It is also the second file in this tree carrying a
ledger-shaped line; `door-the-census-tooth-cure-four-2026-08-30.md` is the
other.)*

**THE CONFOUND SEPARATION IS REAL AND THE CROSS-CHECK HOLDS.** The fixture
comment is explicit — *"`.env` carries the symlink, `prod.env` carries the hard
link, and each row grades its own inode"* — and the matrix proves the separation
rather than asserting it: **the F50 symlink row is GREEN under R3 (nlink
dropped) and the F51 hard-link row is GREEN under R2 (islink dropped).** Neither
guard is covering for the other. *This is round five's self-caught confound,
carried forward one level and kept.*

**M11 IS CORRECT AND IT WAS CORRECTED UPWARD, AGAINST THE MAKER'S OWN
RECOMMENDATION, BY EXECUTION.** I wrapped `derive_ast` with its signature
preserved, patched both the module global and `DERIVERS['ast']`, printed a
marker on each answer and each `Unrunnable`, and attributed each marker to the
`say` row that printed next:

```
invocations: 34   answered: 16   refused: 18   unattributed tail: 0
graded rows driving derive_ast: 28
refusal-only rows: 15    rows getting a number: 13
```

***28 · 34 · 16 · 18 · 15 · 13 — every figure exact.*** And the maker's reading
of my predecessor is right: **fifteen was a FLOOR, not the count.** Thirteen
further rows drive the deriver and print `want=N got=N` with no spec text for a
textual rule to see. *A maker that re-derives a door's number by execution and
finds it LOW — in the paragraph where a higher number argues against its own
deletion proposal — is doing the thing this campaign exists to produce.*
`derive_ast` + four helpers = **225 physical / 161 code**, both to the line.

**THE REAL `.env`, RE-DRIVEN BY INODE, AND THE ARITHMETIC CLOSES TO THE DIGIT.**
The previous proof was *"by basename or by suffix"* — a path test, blind in the
same direction as the old stop. The maker said so about its own prior work; I
took the strict rule instead. `os.stat` on the real file (which opens nothing),
then a full instrumented sweep of the live tree comparing every `open` by
`(st_dev, st_ino)`:

```
real .env EXISTS (stat only, never opened); nlink= 1  islink= False
TOTAL opens: 1843
opens on the REAL .env INODE: 0
index: 614   binary skipped: 2   stopped: 0   unread: 0
ARITHMETIC: 2 binary x1 sniff + 614 x(sniff+decode) + 613 swept = 1843
```

***1843 · 0 · 614, and 2×1 + 614×2 + 613 = 1843 exactly.*** The maker's own
admission that its earlier proof was blind in the same direction as the defect
it was proving cured is the sharpest self-criticism in six rounds, and the
replacement is the right instrument.

**THE COST OF THE RECALL WIDENING IS ZERO ON THIS TREE, DERIVED.** *"Of 614
indexed files, ZERO have `st_nlink > 1`, and zero regular files in the whole
tree outside `.git` and `node_modules` do either."*

```
indexed: 614
indexed files with st_nlink > 1: 0  []
regular files outside .git/node_modules: 829   with nlink>1: 0  []
```

**Both halves exact.** And the maker prints the governing caveat itself —
*zero of them today is a property of TODAY'S FILES* — which is the standard this
campaign made four FATALs out of. **The widening is real, it is stated in three
places (the docstring, `repo_files`, `index_note`), and it is the safe
direction.** *An honestly hard-linked pair now leaves the index entirely, both
names; I would take that trade and I would take it for the reason given — the
alternative requires finding the secret first.*

**THE MAKER'S REJECTION OF MY PREDECESSOR'S DISPOSITION IS RIGHT, AND IT IS
DRIVEN RATHER THAN ARGUED.** Round five's disposition was to seed the inodes of
the skipped names. The maker declined it: *"it must FIND the secret to protect
it,"* while *"`stop_reason` never has to find the secret."* **That reasoning is
correct and the fixture proves it.** The third decoy sits at `slf/hidden/.env`,
**outside the walked root**, with `far.md` a hard link to it inside the tree. No
seeding of the skipped names can ever reach an inode the walk does not visit;
`st_nlink` refuses `far.md` without ever looking for the secret. Driven: R3
(nlink dropped) fails exactly that row —

```
FAIL  F51 · …and so is a hard link whose `.env` is OUTSIDE THE WALKED TREE,
            which no seeding of the skipped names could ever reach
```

***Ruled for the maker, against my predecessor.*** A rule that does not have to
find the secret is strictly stronger than a rule that does, and the maker built
the row that shows it.

**THE A/B ON THE LIVE TREE, AND THE ONE NUMBER THAT MOVED.** My live sweep at
close: **indexed 614 · findings 1972 · unread 0 · 522 of 613 swept files carry a
blind hit · net_tail 91 · `git subtracted 2 ignored files and 22 ignored
directories`.** Findings, index, unread, the 522 and the 91 all match the
maker's report to the digit; **raw net reads 11,056 against the reported
11,036**, a 20-hit gap I attribute to the live lane on worker 97 — four files
under `packages/spine/` were rewritten between the artifact's mtime and my
sweep, and a file can gain twenty blind hits without gaining a finding or
changing whether it carries one. *I am naming that as an attribution and not as
a match.*

**AND "THE OLD 1 UNDER-COUNTED" IS RIGHT.** The pre-cure loop tested
`SKIP_NAMES` *above* the git-ignored branch, so `.env` left the walk before
`n_df` could count it — while `git check-ignore` really does list it. **A count
of "files git subtracted" that excludes a file git subtracts is low by one.**
The new `2` is the honest number and the reordering that produced it is correct.
(The observability consequence is M13 above.)

**THE WITHDRAWN CLAIMS ARE WITHDRAWN AND THE ONE SENTENCE ROUND FIVE CONVICTED
IS NOT RESTATED.** `no overlap in either direction` — **zero occurrences**, in
any casing. Tag occurrences on the shipped sha by the stated rule
`re.findall(r'\b([FM]\d+)\b', src)` → **442 occurrences, 47 distinct — both
exact.** *A round that withdraws a number rather than replacing it with a better
remembered one is applying its own thesis to itself, and it did that three
times.*

**THE STRUCTURAL CLAIM'S RECORD ENUMERATION IS EXACT, CHECKED AGAINST THE SEALED
FILES.** `door-the-census-tooth-cure-three-2026-08-30.md`'s verdict is
**`REFUSE — NINE FATAL`**, its section is **`### THE NINE`**, and the nine are
**F38, F39, F40, F41, F42, F43, F44, F45, F46** — enumerated, in order, in that
record. **F40** is *"`_backticked` is a two-character test for a code span; a
fence is not one, and `flatten` has already destroyed the indentation"* and
**F41** is *"`struck_spans` reduces to outermost first, then filters by cap"* —
**the two shape-detector defects, correctly named as the ones that falsified the
wide reading.** And `door-the-census-tooth-cure-two-2026-08-30.md`'s FATAL is
**F26 · `struck_spans`**, also named. *Round five's SEVERE said the maker's
census of its own defect history was a measurement of the records it re-read.
**This round the maker read the records.** That is the one exhaustive negative in
this campaign that can be closed by reading, and it was closed by reading.*

**AND THE MAKER NAMES THE READING THAT WEAKENS ITS OWN RESTATEMENT.** `M8` occurs
twice in the file, both times in module-level `#:` disclosure prose: once at the
`BLIND_PRECISION` sample (*"THERE ARE FIVE SURVIVORS, NOT FOUR … 53 − 48 = 5"*)
and once in the `_CNT`/`_BLIND` paragraph (*"the figure that stood here was 86,
the stale reading, two paragraphs under its own correction to 87: the M8 species
in miniature"*). **Both sit in prose ABOUT the shape detector and neither is a
shape-detector code defect** — so under "where the defect was" the restatement
holds, and under "in what neighbourhood" it does not. *The maker named the
adverse reading itself, which is the correct disposition and is exactly what
round five asked for.*

**THE SELF-CAUGHT DEFECT IN THE ROUND'S OWN NEW WORK IS REAL, AND I DROVE IT.**
The `index_note` clause: *"GROUPED BY REASON, NOT TRUNCATED TO THE FIRST FOUR
PATHS. A flat `[:4]` slice is alphabetical, so a reason in force could be
entirely invisible behind four names carrying a different one … **That is this
file's own F31 species inside the clause written to cure F51.**"* Revert R6
restores the flat slice and **exactly one row goes red** — *"`index_note` names
every stopped file WITH ITS REASON, and makes no exhaustive claim."* **The
maker's account is accurate: the row went red, and the cure is a grouping, not a
longer slice.** *That is the second consecutive round in which this maker applied
the twin question to its own proof rather than to its own code and found
something. It is the discipline the campaign has been asking for, and it is why
F52 had to be found by leaving the maker's model entirely — by asking the
filesystem what a name is — rather than by breaking one of its cases.*

---

## THE TWIN QUESTION — APPLIED TO EVERY CASE THIS ROUND ADDED

***Is this a check whose SILENCE and whose SUCCESS are indistinguishable?***

| new / reworked case | fires? | the value that proves it |
|---|---|---|
| F51 · a `.env` **DIRECTORY** not indexed, never opened | **yes** | R1 → `in index: True`, key printed |
| F51 · `ln prod.env hardnote.md` (hard link) | **yes** | R3 → red, alone |
| F51 · hard link whose `.env` is OUTSIDE the tree | **yes** | R3 → red, alone |
| F51 · honest hard-linked PAIR loses BOTH names | **yes** | R3 → red, alone |
| F50 · `ln -s .env notes.md`, graded by `st_dev/st_ino` | **yes** | R2 → red; R3 leaves it GREEN (separation) |
| F50 · mirror leaves ONE row · out-of-tree link · own-spelling control | **yes** | R2 → all three red |
| F50/F51 · one file of nine read · one claim ONE finding | **yes** | R1, R2, R3 → red |
| F50/F51 · `index_note` names each stopped file WITH ITS REASON | **yes** | R2, R3, **R6** → red |
| M10 · six named-path / glob rows | **yes** | R4 → **all six** red, and nothing else |
| M7 · the two F31 ledger rows | **yes** | red under R5 **once the record is in the tree** |
| F50 · a BROKEN symlink still raises into `unread` | **UNMEASURED** | I did not build the revert — see MINOR |

**Ten of eleven fire, one is unmeasured, and none of the ten can pass over
nothing.** *That is a better sheet than any round before it.*

**AND THE SWEEP FOUND ONE THAT CANNOT — IN THIS ROUND'S OWN NEW WORK, AND THE
MAKER DID NOT FIND IT.** The M7 cure (M12): two graded rows flip RED → GREEN on
a filename. **The maker found the `index_note` failure of this test and cured
it; it did not ask the same question of the fix it wrote in the same hour.**

---

## THE FORK — RULED, WHICH IS THE MOST IMPORTANT THING IN THE ROUND

**FIRST, THE CLAIM, VERIFIED WITH DECOYS.** One tree, no git, eight decoys of my
own writing:

```
AMBER UNDECLARED_FOOTPRINT   .aws/credentials:1   DECOY__aws_credentials=<REDACTED>
AMBER UNDECLARED_FOOTPRINT   .npmrc:1             DECOY__npmrc=<REDACTED>
AMBER UNDECLARED_FOOTPRINT   .pgpass:1            DECOY__pgpass=<REDACTED>
AMBER UNDECLARED_FOOTPRINT   credentials.json:1   DECOY_credentials_json=<REDACTED>
AMBER UNDECLARED_FOOTPRINT   id_rsa:1             DECOY_id_rsa=<REDACTED>
AMBER UNDECLARED_FOOTPRINT   notes.md:1           DECOY_ENV=<REDACTED>        ← `cp .env notes.md`
AMBER UNDECLARED_FOOTPRINT   secrets.yaml:1       DECOY_secrets_yaml=<REDACTED>
AMBER UNDECLARED_FOOTPRINT   server.pem:1         DECOY_server_pem=<REDACTED>
  AMBER 8 … 9 of 10 indexed (… 1 × a protected name in its path: ['.env'] …)
```

***Every one of the seven named shapes is indexed, read and printed. So is the
COPY.*** Only `.env` itself is stopped. **The maker's claim is TRUE in full, and
the copy is the case no identity rule can ever reach.**

**IS IT A FORK OR A BUILD DECISION? IT IS A FORK, AND I AGREE THE MAKER WAS
RIGHT NOT TO TAKE IT.** Option (c) changes what the tool **is** — a shape
detector that finds uninstrumented countable claims would become a tool that
classifies file *content* by sensitivity — and it has a false-positive cost the
founder must price, not the maker: **this very campaign's sealed evidence is full
of `KEY=VALUE` lines.** `door-the-census-tooth-cure-four-2026-08-30.md` carries
`DECOY_SECRET_KEY=zzz-not-real-77` in its own FATAL. *A content stop would refuse
the records that prove the tool works.* That is a product question with a
defensible answer either way, which is the definition of a fork.

**IS THE FRAMING OF THE THREE OPTIONS FAIR? SUBSTANTIALLY YES — AND IT LEAVES
ONE OUT.**

* **(a) a longer list — the maker is right to recommend against it, and F52
  strengthens the argument beyond what the maker had.** *The list does not have
  to grow to become a one-of-N: it already is one.* `SKIP_NAMES` has ONE element
  and sixteen spellings on this filesystem. A longer list multiplies the
  spelling problem by its own length.
* **(b) derive the protected set from git-ignored — right to reject, and my own
  drive convicts it twice over.** `core.ignorecase=false` is one config edit that
  changes what git ignores (F52(d)); `self_test` runs in a bare tempdir with no
  git at all; and it makes the secret stop depend on the exact mechanism the
  file's doctrine refuses. **Fairly characterised as "inverts the design."**
* **(c) a CONTENT stop — the maker's characterisation is right, and F52 adds an
  argument the maker did not have.** It is the only option that closes the COPY,
  and **it is also the only one of the three that closes F52**, because (a) and
  (b) are both NAME rules and F52 is a name defect. *The eighth face makes (c)
  stronger than the round argued.*

**THE OPTION THE FRAMING LEAVES OUT — (d) REFUSE TO PRINT, NOT ONLY TO READ.**
Every one of the eight faces ends in the same clause: *"and the key line is
PRINTED TO STDOUT."* The read is the breach; **the echo is the harm.** A
redaction rule on the one place a finding's `note` reaches stdout — never echo a
span matching a secret's shape — removes the printed key from **all eight faces
and from the copy at once**, at ONE site, with no classification of files at all
and no false-positive cost on the tool's own records (the finding still reports,
it simply does not quote the value). It does **not** close the read, so it is not
a full answer and I would not offer it as one. **But it is the smallest change
that would have prevented the actual harm in every round of this campaign, it is
not on the maker's list, and it belongs on the fork the founder is being handed.**
*(A fifth, (e) "index only `git ls-files`", is a distinct design the framing
collapses into (b); I would reject it for (b)'s reasons and mention it only so
the founder sees it was considered.)*

**THE MAKER'S CLOSING SENTENCE IS THE RIGHT DIAGNOSIS AND IT IS ONE FACE SHORT
OF ITS OWN CONCLUSION.** *"Six rounds have cured six ways a NAME could be wrong;
the seventh round found a seventh; and the thing all seven have in common is
that a list of names is being asked to say what a secret is."* **Eight.** And the
eighth is the strongest version of the maker's own argument, because it needs no
link, no attacker, no configuration and no hand — **only the filesystem the tool
is already sitting on.**

---

## THE FINDING THAT OUTRANKS THE FINDINGS

*"**This maker stopped curing faces and cured the shape, which is the right
move and the first time anyone on this campaign has made it.** One identity test
replaced three name conditions; the de-dup it superseded was DELETED rather than
kept beside it, with the reason written down — *'a cure that has to be kept
alongside the rule that makes it unreachable is a fourth condition racing an open
class.'* That sentence is the campaign's law, discovered by the maker, applied to
the maker's own code, in the round it was discovered."*

*"**And the redesign kept a name test as its first arm.** `stop_reason`'s
docstring says it *'reads what the file IS'* — and its first three lines read
what the file is CALLED. Two of its arms are identity; one is the old
enumeration, unchanged, one element long. **The one-of-N did not survive in a
list the maker forgot to extend. It survived in the arm the maker did not
notice was still a list.**"*

*"That is this campaign's signature at a new depth. Round four: a sweep records
the outcomes it imagined. Round five: a census of your own defects is a
measurement of the records you re-read. **Round six: an argument from a
definition is a measurement of the definition you reached for.** `st_nlink` is
the right definition for the question *'how many directory entries reach these
bytes'* — and the question `stop_reason` actually asks is *'how many paths reach
these bytes'*, which no `stat` field answers. **The maker reached for the correct
instrument and did not check that its domain matched the argument's type.** Every
finding in six rounds has been a maker who reached the right construct and asked
it one question fewer than it had answers; **this one asked the right construct a
question about a different construct.**"*

*"**The place the maker held the line is worth saying as loudly as the FATAL.**
It re-derived a door's number by execution, found it LOW — fifteen rows became
twenty-eight — and printed the higher figure in the paragraph where the higher
figure argues against its own deletion proposal. It withdrew three claims rather
than replacing them with better remembered ones. It read the sealed records
instead of remembering them, and the enumeration F38–F46 is exact. It caught the
`[:4]` slice in its own new work by its own twin question. **And it admitted, in
writing, that its previous proof about the real `.env` was blind in the same
direction as the defect it was proving cured.** I have not seen a maker say that
about itself on this campaign, and it is worth more than any single cure in the
round."*

*"**The corollary, which is for every instrument here and not only this file:**
an argument from a definition is the strongest exhaustive negative a maker can
offer, and it is stronger than any sweep — **but only over the domain the
definition is about.** Before you close a class with `st_nlink`, `islink`,
`realpath` or `samefile`, write down what the function's ARGUMENT is and what the
definition's SUBJECT is, and check they are the same kind of thing. **A path is
not a directory entry, and a filesystem is free to disagree with your string
comparison.***

---

## DISPOSITION (the door's)

1. **Lower-case the name arm.** `c.lower() in SKIP_NAMES or
   c.lower().endswith(SKIP_SUFFIXES)` — one line, driven, closes F52, costs the
   suite nothing (167/2 identical to control). Plus one case: a decoy stored as
   `.ENV`, graded by `(st_dev, st_ino)` opens, and a second stored as `PROD.ENV`
   for the suffix arm. **And say in the docstring that arm one is a NAME test and
   what that costs**, beside the two things the rule already admits it cannot see.
2. **Restate the exhaustive claim over the domain it is true on.** *"Within one
   filesystem namespace the ways a second directory entry reaches an inode are
   exactly two, and both are closed; the mapping from PATH STRINGS to entries is
   not one-to-one — a case-insensitive lookup and synthetic namespaces like
   `/dev/fd` give one entry many paths, and `st_nlink` does not count those."*
   That is true, derivable, and strong enough to carry the redesign.
3. **Anchor the M7 rule to the separator, not to position.**
   `s.rsplit('-' * 78, 1)[-1]` before the search — genuinely by construction,
   because `main` prints that separator exactly once and prints it *before* the
   ledger. And add the row that fails today: a stopped file whose NAME is
   ledger-shaped.
4. **Give the stop something to say on a tree where git wins the race** (M13):
   count and name the protected paths git already subtracted, or move the stop
   above the git test. Today the live ledger reads `stopped: 0` and a reader
   cannot tell the stop from its absence.
5. **Print the membership beside the substrate/detector figures**, the way
   `tests/witnesses` was fixed by printing its rule. Three rounds have now
   asserted that ratio and no door has been able to execute it.

**The fork is the founder's and I agree it is a fork.** Options (a) and (b) are
fairly characterised and correctly rejected; **(c) is stronger than the round
argued, because F52 is a name defect that only a content rule closes.** And there
is a fourth the framing omits: **(d) refuse to PRINT.** Every face in eight rounds
ended in a printed key. The read is the breach; the echo is the harm; and one
redaction at one site removes the harm from all eight at once.

---

## MY OWN CLAIMS I COULD NOT FULLY DERIVE — stated separately, as the charge requires

1. **The substrate/detector figures.** I re-derived **181 code lines of
   substrate EXACTLY** under the natural membership, and **could not reach 693,
   228 or 72 together** under any membership I could state, having searched every
   subset of fifteen further detector candidates up to size four. **I am not
   asserting the maker's figures are wrong — I am reporting that I cannot execute
   them**, which is the same complaint round five made and which the fix in
   disposition 5 closes.
2. **The `raw net` 20-hit gap** (11,056 mine vs 11,036 reported). I attribute it
   to the live lane on worker 97 rewriting four `packages/spine/` files between
   the artifact's mtime and my sweep. **That is an attribution, not a
   measurement** — I did not reconstruct the maker's exact tree state and cannot
   prove the gap is theirs.
3. **Bind mounts and second mounts of the same filesystem** I cleared by
   reasoning (macOS has no file bind mount; a mount aliases a directory and
   preserves basenames) and **not by driving**, because I have no sudo in this
   lane. If a reviewer can mount, that cell is still open.
4. **Filesystems that strip trailing dots or spaces** (SMB, exFAT) would give
   `.env.` and `.env ` as further spellings of the protected name. **APFS does
   not** — driven, they are distinct inodes here. **I did not test a share.**
5. **`F47 = 41`.** I derive **43** on the shipped sha and round five derived
   **41** on the pre-cure sha. **I do not know which sha the maker's `41` is
   quoted against**, so I graded it MINOR with the ambiguity named rather than as
   a false statement.
6. **The exhaustive negative I did not close.** I found two counterexamples and
   cleared eleven candidates. **I am not claiming there is no ninth face.** The
   table above is what I tried; a count of the faces I found is not a count of the
   faces, and that law is the maker's own, adopted from my predecessor, and it
   binds me exactly as it binds the file.
