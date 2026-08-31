# DOOR RECORD — THE CENSUS TOOTH, CURE ROUND FOUR (2026-08-30, REFUSE)

**The artifact:** `crucible/check_census.py` sha
`c1cc8077fdbe766fcabc9a027801b4b7481afb8648ed1daeace163936372d6fe`, mtime
`2026-08-30 15:58:05`, 244,364 bytes, 4,024 lines — **identical before and after
every drive** (sha and mtime re-read at close: unchanged). Read-only door, own
worker `SPINE_TEST_WORKER=77`, `PYTHONDONTWRITEBYTECODE=1` and `python3 -B` on
every drive, every plant and fixture outside the repo under the scratchpad.
**Zero `.pyc` written anywhere in the tree** (`find . -name '*.pyc' -newermt
'2026-08-30 16:00:00'` → empty). `git status` at close carries exactly the
untracked `?? crucible/check_census.py` it carried at open.

**The charge came first at the maker's own DISCLOSURES, not at the code** — the
campaign's earned law being that a disclosure is the part a reader will not
re-derive. Nine of the ten clauses reproduce. The tenth is where the file broke,
and the exhaustive-negative hunt is where the round broke.

---

## THE VERDICT

**REFUSE — one FATAL, one SEVERE, two MODERATE, three MINOR.**

*"The two cures this round was dispatched for are REAL, SEPARATELY LOAD-BEARING,
and I broke both apart and watched each half fail on its own row. F49 is
genuinely closed. M9's mechanism is genuinely closed. The file does not fail on
what it cured — it fails on the sentence that closes the sweep, and the closing
sentence is an exhaustive negative. **I was asked to look for a fourth candidate.
There is one, it is in the same `for` loop as the guard that names the third, and
it prints the contents of `.env` to stdout.**"*

---

## FATAL

### F50 · A SYMLINKED **FILE** IS INDEXED, READ, DOUBLE-COUNTED AND ECHOED — AND IT DEFEATS THE SECRET STOP

`repo_files` tests `os.path.islink` on the walk's **directory** list and never on
its **file** list. Every consequence follows from that one arm.

**(a) THE SECRET STOP IS DEFEATED, AND THE SECRET IS PRINTED.** In a scratch tree
with a decoy `.env` (my own, 50 bytes — the real one was never opened) and
`ln -s .env notes.md`:

```
INDEX: ['crucible/check_census.py', 'imported.md', 'notes.md']
opens touching the secret FILE (by realpath): ['…/sl2/t/notes.md', '…/sl2/t/notes.md']
```

Two opens — the NUL sniff and F49's new strict decode — **both landing on the
`.env` inode.** Then the sweep:

```
AMBER UNDECLARED_FOOTPRINT   notes.md:1  `4 files`
      DECOY_SECRET_KEY=zzz-not-real-77 covering 4 files
```

***The tool prints the contents of a `.env` to stdout.*** The file's own comment
at the stop reads *"A SECRET IS NEVER OPENED, not even to sniff it. This test runs
BEFORE the read, because the 8 KB sniff is itself a full read of a 43-byte file."*
The test runs before the read and it tests **the directory entry's name**, so any
other name walks past it. The file's own severity sentence for this stop —
***"A secret must not be one config edit away from being read"*** — now reads: it
is one `ln -s` away from being read **and printed**.

**Driven again in the GIT regime**, which is the realistic one, with `.gitignore`
naming `.env` and the symlink tracked:

```
AMBER UNDECLARED_FOOTPRINT   notes.md:1  `4 files`
      DECOY_KEY=zzz-not-real-77 covering 4 files
  AMBER 129   instrumented 1   unread 0   files scanned 5 of 5 indexed (0 binary
  skipped; git subtracted 0 ignored files and 0 ignored directories …)
```

`.gitignore` names `.env`; it does not name `notes.md`. **Git subtracts nothing.**

**(b) A SILENT DOUBLE COUNT — F44's CONVICTED CRIME AT A PATH F44's CURE CANNOT
REACH.** `a.md` carrying one claim, `ln -s a.md mirror.md`:

```
AMBER UNDECLARED_FOOTPRINT   a.md:1  `12 files`
AMBER UNDECLARED_FOOTPRINT   mirror.md:1  `12 files`
  AMBER 128 … files scanned 3 of 3 indexed
```

One sentence, one inode, **counted twice** in AMBER, in `seen`, in `blind`, and in
the published RATIO — *"the ledger line this file names as the strongest
mechanism, because it is unconditional."* F44's cure is `dict.fromkeys` over the
paths a hand typed; it cannot see two **different** paths resolving to one file.
(A hardlink is the same finding with no symlink to detect.)

**(c) A FILE OUTSIDE THE TREE ENTERS THE DENOMINATOR.**
`ln -s ../outside/foreign.md imported.md` → `imported.md` is indexed and swept,
its text reported at a repo-relative path it does not have. `main` has an explicit
guard for an out-of-tree file named on the command line (*"it must not silently
inflate `S of N`"* — counted separately and named on the ledger). **The index has
no such guard**, so the same inflation arrives through the walk with nothing said.

**(d) AND `index_note` PRINTS A FALSE SENTENCE ABOUT ITSELF.** The one sentence
claiming to name *"every narrowing in force"* — and, since this round's own
`core.excludesFile` clause, the one widening too — prints, over trees (b) and (c):

```
… core.excludesFile pinned to /dev/null, so a machine's GLOBAL ignore subtracts
  nothing here (a WIDENING, and the only one)
```

***"and the only one"* is FALSE.** Two symlinked files are widenings in force and
the sentence does not name them. By the file's own two-mark test this is not a
limit: it is **a silent number AND a false sentence**, in the mode a door runs.

**WHY THIS IS THE FILE'S OWN CONVICTED SPECIES AND NOT A NEW ONE — THREE
INDEPENDENT ONE-OF-N's, ALL IN THE SAME GUARD:**

* `os.walk` yields symlinks in **two** lists. `repo_files` tests `os.path.islink`
  on `dns`. It does not test `fns`. **One of two, in the same `for` statement.**
* The sweep that found F48 reached this exact default and cleared it:
  *"`os.stat` FOLLOWS SYMLINKS by default — WANTED: a broken symlink raises and
  lands in `unread`, counted and named."* **I verified the broken arm and it is
  exactly right** — `1 unreadable, not decodable as utf-8, or not a regular file`,
  and the deriver `REFUSED … ['broken.md']`. The **working** arm was never asked
  about. **One of two outcomes.**
* `self_test` contains `SYMLINK · a symlinked directory is not followed AND is
  named`, built with `os.symlink('real', …)`. **There is no symlinked-FILE case.
  One of two, in the test written for the guard.**

**Dormant on this tree** — `find . -type l` excluding `.git`/`node_modules`
returns nothing — **which is the posture F48 and F49 were both graded FATAL in,
and the file's own ledger prints the answer to it on every run I made tonight:**
*"Zero of them today is a property of TODAY'S FILES, not of this tool."*

---

## SEVERE

### M9-b · THE PUBLISHED NUMBER FOR THE TIMEOUT IS NOT A REFUSAL, AND CANNOT BE ONE

The file states, **twice** (in the stdlib sweep and again in the M9 section):

> *"with the pin REMOVED the timeout alone refuses loudly at **8.1s** instead of hanging."*

`GIT_TIMEOUT = 120`. A `timeout=`-driven refusal cannot occur before 120 s under
any hook. Driven on a scratch repo with `core.fsmonitor` set to a two-line
`sleep` — the file's own fixture description — and the `-c core.fsmonitor=false`
pin removed, `timeout=GIT_TIMEOUT` kept:

```
=== H1: hook = two-line 'sleep 8', pin REMOVED, timeout KEPT ===
ELAPSED 8.3s
EXIT=0
2
  NEW.md
  crucible/check_census.py
```

**At ~8 s the tool does not refuse. It ANSWERS, at exit 0.** The thing the
disclosure calls a loud refusal is a slow success.

The refusal is real — at the real number:

```
=== H2: hook = 'sleep 200' (outlives GIT_TIMEOUT=120), pin REMOVED, timeout KEPT ===
ELAPSED 120.1s
EXIT=1
REFUSED  files ref=worktree
  git status --porcelain -z did not return in 120s — it was KILLED, not waited
  on.  `subprocess.run` defaults to `timeout=None`, so one `core.fsmonitor` line
  in a repo's own config used to block this forever … (M9).
```

**120.1 s, not 8.1 s — wrong by a factor of fifteen, and wrong in kind.** Either
the number was measured under a `GIT_TIMEOUT` the shipped file does not have and
carried forward unstamped, or a delayed answer was read as a refusal. Both are the
species this campaign names: ***a stamp is a measurement — read the clock or do
not write the time.*** It is the one clause of the M9 disclosure that vouches for
the second half of the cure being load-bearing, which is precisely the clause a
reader will not re-derive.

**And M9's cure carries NO test.** Of the 90 `say` call sites, **zero** mention
`M9`, `timeout`, `TimeoutExpired` or `fsmonitor` (AST-counted). The 146/90 delta
is exactly F49's four cases and nothing else. The one new guard whose entry
condition I had to build a hanging repo to fire is the one guard with no case.

---

## MODERATE

### D5 · DEVIATION 5's PROOF OF NON-AUTHORSHIP HAS A DEAD ENTRY CONDITION

Claimed: `crucible/__pycache__/check_cites.cpython-314.pyc` appeared at 15:52:51
and is not the maker's, *"proven by re-running under `-B` at 15:57:14 and
observing the mtime did not move."*

**CPython never rewrites a fresh `.pyc` — with or without `-B`.** Driven:

```
--- run 1: WITHOUT -B (creates pyc) ---   pyc 16:21:13
--- run 2: WITHOUT -B again, pyc fresh --- pyc 16:21:13
--- run 3: WITH -B ---                     pyc 16:21:13
--- source touched, run WITHOUT -B ---     pyc 16:21:20
```

And this pyc is fresh, conclusively:

```
pyc header … source-mtime recorded: 2026-08-29 19:19:22   size recorded: 25532
actual check_cites.py mtime:        2026-08-29 19:19:22   size: 25532
PYC IS FRESH (would never be rewritten, -B or not): True
```

The observation was **guaranteed before it was made**. It establishes neither
non-authorship nor non-recreation — it establishes nothing. *A check whose silence
and whose success are indistinguishable, inside the maker's own accounting of its
hygiene.*

**The CONCLUSION is probably TRUE on evidence the maker did not offer**, and the
door supplies it: 15:52:51 is a burst — `web/dist/index.html`,
`web/dist/assets/index-rEseP39a.css`, `index-BuVs2mEk.js`,
`web/tsconfig.tsbuildinfo` — **a web build**, with three
`packages/spine/tests/__pycache__/*.pyc` at 15:52:52. A census-tooth maker has no
reason to run vite. *"The right answer, reached by a route that cannot reach it."*

### L1 · `unread 0` AND `1 unreadable` SHARE A LEDGER LINE AND DISAGREE

Over a tree holding one latin-1 file, in **every** sweep mode:

```
AMBER 127   instrumented 1   unread 0   files scanned 2 of 2 indexed (0 binary
skipped; 1 unreadable, not decodable as utf-8, or not a regular file; …)
```

`unread` counts command-line reads that failed; the note counts index drops. Both
are true and both are named — but the **headline counter a reader scans reads
clean** while the tree has an unread file, and `2 of 2 indexed` is a denominator
that already shrank. F45/F47/F48 were fought over exactly the distance between a
clean headline and a named parenthetical.

---

## MINOR

* **"41 stamps in the file"** is not derivable under any counting I could
  construct. Line-wrap-joined: **72 occurrences, 35 distinct**; header prose 33,
  body 39; `2026-08-30` 81; `' IST'` 73; distinct ≥15:00 → 8. *The self-count of
  a file whose thesis is that a count is derived, not remembered.* The
  substantive half of the claim is TRUE: latest stamp **15:54**, every stamp
  ≤ mtime 15:58:05.
* **"No number is repeated here"** appears in the `/`-clause paragraph one
  sentence after *"it read 12 at 14:40 and 13 at 15:50"*, which repeats two.
* **"FOUR files in the tree now carry `tests/witnesses`"** — derived at 16:28:57,
  there are **FIVE**, and the fifth is `crucible/check_census.py` itself, which
  now quotes `226 tests/witnesses` inside the very paragraph disclosing the cost.
  *The disclosure's count of the instances its disclosure creates omits the
  disclosure.* (This is the maker's own thesis, one turn further on.)
* **Examined and cleared, not defects:** `stdin=subprocess.DEVNULL` has no live
  entry condition — no command `_git` issues reads stdin — and the file says so
  itself (*"these two close the CLASS"*); `index_note` cannot distinguish *"no
  git here"* from *"git timed out and `git_ignored` fell back"*, but the sentence
  it prints is true in both and the file names the fallback at `_git`.

---

## VERIFIED TRUE — the door's own outputs

**THE F49 REVERT TABLE REPRODUCES EXACTLY, INCLUDING ITS DISCLOSED CONTROL
FAILURES.** Three isolated copies outside the repo, control run from the same
copied location:

| variant | pass | FAIL | the extra failure |
|---|---|---|---|
| control | 144 | **2** | both `F31` location artefacts, exactly as disclosed |
| revert `_read_text` → `errors='replace'` | 143 | 3 | **the BY-NAME SWEEP row**, `got=1, 0, []` |
| revert `repo_files` → drop the strict decode | 143 | 3 | **the INDEX row**, `got=[]` |

*"Each half fails on a different row and neither fails on the other's. The species
test — revert the cure and watch a case fail — passes in both directions, and the
pre-cure crime reproduces verbatim in `revA`'s `got=1, 0, []`: one finding for the
utf-8 file, ZERO for the latin-1 twin, and no `UnicodeDecodeError` anywhere."*
The control's 2 FAILED are real and location-borne: from the repo the same file
is **146 pass · ALL PASS · exit 0**.

**`--self-test` · ALL PASS · 146 assertions · 90 `say` sites · 0 FAIL** — all
three counted by running, not read: `grep -c '^  pass  '` → 146; AST `say` call
sites → 90; `grep -c FAIL` → 0. **The 146/90 delta from 142/86 is exactly F49's
four cases** — exactly four `say` calls carry `F49` (AST), and no other tag
accounts for a delta.

**`subprocess.run` — SIXTEEN sites, ONE in `_git`, FIFTEEN in `self_test`,
counted by AST and not read.** All fifteen carry `check=True`; only `_git`'s
carries `timeout=` and `stdin=`. **The maker's corrected 15 is right.**

**M9's cure lands on ALL THREE defaults, and the pin is load-bearing.** On a
scratch repo whose `.git/config` really holds
`fsmonitor = …/slowfsm.sh`: pre-cure (pin, `timeout=`, `stdin=` all removed)
→ **`EXIT=124 ELAPSED=40s`, output 0 bytes** — blocked, no output, no exit code,
the FIFO sentence through git, exactly as testified. Cured, same repo, same hook
→ **`EXIT=0 ELAPSED=0s`**, correct answer. `core.fsmonitor` verified unset local,
global and system on this machine (`rc=1` all three).

**0 FILES FAIL A STRICT DECODE — and wider than claimed.** At 16:10, index
**611**, `index_unreadable []`: **0 of 611 fail.** Walking the whole tree outside
`.git`/`node_modules`: **826 non-binary files, 0 non-utf-8 among the NUL-free.**

**THE A/B IS IDENTICAL PRE- AND POST-CURE, DRIVEN BOTH WAYS.** Loading control,
`revA` and `revB` side by side against the live root at 16:10:36:

```
control                      indexed= 611 findings= 2023 unread=0 net_tail=106
revA_read_text_replace       indexed= 611 findings= 2023 unread=0 net_tail=106
revB_repo_files_nodecode     indexed= 611 findings= 2023 unread=0 net_tail=106
  index identical: True · findings identical: True · unread identical: True
  blind identical: True · index_note identical: True · net_tail identical: True
```

**The maker's `indexed 609 · swept 608` is internally exact**, and I reproduce its
shape: the bare sweep prints `files scanned 610 of 611 indexed` — the file
excludes its own fixtures unless named, defeasibly and by design.

**THE `.env` CLAIM HOLDS, AND ITS ARITHMETIC CLOSES TO THE UNIT.** Instrumented
`open`, full index + sweep at 16:20:26: **1,835 opens; 0 by basename, 0 by suffix,
0 carrying the string at all; `.env` not in the index** while it sits on disk at
43 bytes. And the count is derivable rather than reported: 2 binary × 1 sniff +
611 indexed × (sniff + F49 decode) + 611 swept = **1835 exactly**. The maker's
**1,828** is exactly a *bare* sweep at index 609: 2 + 609×2 + 608 = **1828**.
*The cure added one `open()` per indexed file and the stop still holds, because
`SKIP_NAMES` is tested on the walk's entry before the `try` — verified by drive,
not by reading.* **F50 does not touch this: it is a different door into the same
inode, and the maker's instrument measured the path it opened, not the inode it
read.**

**`check_cites.py` UNTOUCHED**: sha `1b4c09d433ed443fbb0126516278194b9618e185…`,
mtime `2026-08-29 19:19:22` unmoved, ledger exactly
**`RED 0   AMBER 123   files 6   fix_plan.md banners 148`**.

**THE COST OF THE CURE IS NAMED IN EVERY OUTPUT PATH A READER MIGHT USE** —
driven over a tree with one latin-1 file, all five sweep modes
(default, `-v`, `--loose`, `--declared-only`, `--strict`) print
*"1 unreadable, not decodable as utf-8, or not a regular file"* on the ledger, and
`--derive` **REFUSES by name at exit 1**. **The read-site count is four and I
derived it**: `_read_text` has exactly three production callers (`derive_ast`,
`derive_grep`, `check`) plus `repo_files`' two `open`s; `UnicodeDecodeError` is
caught at three of them and `derive_ast`'s propagates through `run_spec` into an
`Unrunnable`. **There is no fifth reader** — no `pathlib`, no `read_text`, no
`mmap`, no `os.read` anywhere in the file.

**THE MEASUREMENT UNDER CHARGE FOUR IS CHECKABLE, AND THE MECHANISM ADVANCED
AGAIN WHILE I MEASURED IT.** The net-tail size is genuinely derived every run —
my sweep printed *"106 of the 11034 raw hits"*, computed live. The `/` and `per`
class costs remain as **stamped history with a pointer forward**, which is the
right answer: I re-derived them by the maker's own splice method and they are
re-derivable by anyone (my coarser approximation, strike-cut not applied, reads
`/` 26 and `per` 10 at 16:29 against the maker's 13 and 8 at 15:50 — the direction
and the mechanism both reproduce). ***The number was not "removed"; the file keeps
9, 12, 13 and 8 with their stamps and adds a live derivation beside them, and
keeping both is correct — a computation is not automatically better than a list.***

---

## THE EXHAUSTIVE NEGATIVES — RULED ONE BY ONE

**1 · *"`run_spec` has exactly two callers, `n_of` and `argv[i+1]`; THE CUT
removed the last path by which a file could feed it."* — A CLAIM A DRIVE CAN
SUPPORT, AND I CLOSED IT.** AST: `run_spec` is referenced at exactly two call
sites, `main` and `n_of`, with no other textual occurrence and no dynamic
dispatch. The class is small, enumerable and closed; both argument sources
(`argv[i+1]`, a self-test literal) are readable at the site. *"An exhaustive
negative over a set you can enumerate is not a form — it is a proof, and this one
is."* Same for ***"the tree has no path to it"*** of the unbounded `pat.search`:
`derive_grep`'s `re_` reaches only through `run_spec`, so it follows.

**2 · *"Nothing left changes what the code does. I swept for it rather than
asserting it, and three candidates all fail the file's own two-mark test."* — A
FORM. THE CLASS IS OPEN AND THE FOURTH IS F50.** The three named residues
(`fnmatch` normcase, unbounded `pat.search`, the self-test's fixture writes) do
fail the two-mark test — I checked each and agree. **The fourth does not fail it.**
It produces a silent number, a false printed sentence, and a secret on stdout.
*"A count of the candidates you found is not a count of the candidates. The guard
lane was convicted this same night for exactly this shape, and the shape survived
into the record that quotes the conviction."*

---

## THE FINDING THAT OUTRANKS THE FINDINGS

*"**Three rounds, three sweeps, three one-of-N clearances — and the constant is
not the defect, it is the SWEEP'S METHOD.**"*

*"F47 was cured at one of three read sites. M9 found `subprocess.run` cleared on
one of three defaults. **F50 is `os.stat`-follows-symlinks cleared on one of two
outcomes, `os.path.islink` applied to one of two lists, and a self-test case
written for one of two arms** — all three inside the same `for` loop, all three
in the sweep written to find the previous one. The lane's law was *naming a
pattern is not sweeping for it*; the next round's was *naming a defect is not
curing it*. **This round's is narrower and worse: a sweep that reaches a default
stops at the first outcome it has already handled.** `os.stat` follows symlinks —
the file asked *what happens when the target is missing?*, answered it correctly,
wrote WANTED, and never asked *what happens when the target is there?*"*

*"**And that is why the closing sentence has to be a form.** A sweep that stops at
the first handled outcome cannot know how many outcomes it did not enumerate, so
its count of survivors is a count of what it looked at. 'Three candidates' is not
a measurement of the class; it is a measurement of the sweep. The file knows this
about everything except itself — it prints, on every run I made tonight, ***'Zero
of them today is a property of TODAY'S FILES, not of this tool'*** — and the
symlink count on this tree is zero."*

*"**The one place the maker held the line is worth saying as loudly as the
FATAL.** Asked for a number that moves under measurement, it refused to write a
fresh remembered copy and shipped a pointer plus a live derivation instead — and
it kept the historical numbers with their stamps rather than deleting them.
**That is the correct answer to the checkability question, and it is the opposite
mistake from the 8.1s**, where a number that could not have been measured as
described was written down twice. *The same file, in the same hour, got the hard
half right and the easy half wrong.*"*

---

## DISPOSITION (the door's)

**Three edits, and none of them is large.** One `os.path.islink` test on the walk's
**file** list — counted into `n_sl` or a sibling, named in `index_note`, with the
existing symlinked-directory case's twin written for the file arm, so that the
`.env` stop is on the **inode** and not on the entry name · the **8.1s** struck at
both sites and replaced with the measured **120.1 s** (or the whole clause cut —
`timeout=`'s load-bearingness is provable without a number) · one `say` case for
the `TimeoutExpired` path, which is the only new guard this round shipped
untested.

**F49 and M9's mechanism are closed and I could not break either.** Both cures
hold under revert, separately, on distinct rows, with a control that fails in the
control and a fixture that fires. **The distance from here is one guard and one
number.**

**And the corollary this round earned, which is for every instrument in this
campaign and not only this file:** *a sweep records the outcomes it imagined, and
its count of survivors is a measurement of the sweep, not of the class. The only
honest closing sentence for a residue sweep names the outcomes it enumerated —
never how many are left.*
