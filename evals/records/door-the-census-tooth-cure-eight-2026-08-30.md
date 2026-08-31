# DOOR RECORD — THE CENSUS TOOTH, CURE ROUND EIGHT (2026-08-30, REFUSE)

**The artifact:** `crucible/check_census.py` sha
`2548dbe0e0abbdbcde7b95a6862090fd75c2aeabbd8c1db8af61d75e0b2406e3`, mtime
`2026-08-30 21:11:53`, **345,092 bytes, 5,519 lines** — sha, size, line count and
mtime re-read at close, **all four unchanged**. Read-only door, own worker
`SPINE_TEST_WORKER=104`, `PYTHONDONTWRITEBYTECODE=1` and `python3 -B` on every
drive; every fixture, decoy and revert copy outside the repo under this
session's scratchpad. **Zero `.pyc` written anywhere in the tree**
(`find . -name '*.pyc' -newermt '2026-08-30 21:20:00'` → empty);
`crucible/__pycache__/` still holds its one 15:52 `check_cites` entry,
byte-for-byte. **Zero files created or modified inside the repo** by this door
except this record (`find . -newermt 21:20:00 -type f` → empty before it was
written). Nothing under `packages/spine/**` was touched and no
`door-the-unicode-*` record was opened. **The real `.env` was reached by
`os.stat` and by nothing else**; every secret in this record is a decoy of my
own writing in a tempdir and every printed value is redacted.

**The charge came first at the maker's own disclosures.** Twelve clauses.
**Eleven reproduce, most to the digit, several to the row, and two — the revert
matrix and the MINORs — reproduce so completely that I could not find a digit to
argue with.** One does not: **the instrument census, the round's own headline
measurement, is wrong, and the name it omits is `realpath`.**

**And the round broke where it asked to be looked at.** Charge Three asked for a
tenth face. **There is one, and it is not in the class the maker has been
searching.** It needs no symlink, no case variant, no descriptor and no hand: the
walk finds it, git does not ignore it under this repo's own `.gitignore`, the key
prints at exit 0, and `--derive grep` is a working character-by-character oracle
over its text. It is `.env.local`, and it appears **zero times in 5,519 lines**.

---

## THE VERDICT

**REFUSE — one FATAL, one SEVERE, three MODERATE, seven MINOR.**

*"**This is the most completely re-derivable round of the eight and the first
paragraph should say so.** Every number in the revert matrix reproduces — RA, RB,
R1, RC, the two unions, both disjointness claims, the private counts, to the row.
Every MINOR reproduces, including the two figures it DROPPED and the one it
resolved. It refuted its predecessor's diagnosis of S1 with a cleaner mechanism
and the mechanism is correct — the twin `RATIO` is eight lines below the first,
in the same `_pr` block, **and it is right in the one environment that could have
saved my predecessor: in the isolated control the only swept file IS the tool, and
after both prints are corrupted the source still holds 25 `RATIO`s and the row
still goes RED.** All five vacuous conjuncts are real and there is no sixth. It
found a second defect BY RULE and extracted `_outside` to cure it. It corrected
the orchestrator on two sealed paths and it was right about both. **I could not
break the arithmetic anywhere: 178 = 176 + 2, and 1,852 opens with zero on the
`.env` inode, derived two independent ways that agree.***

*But the round's own new instrument — the AST census it offers the founder as the
falsifiable trend — **returned 24 when the answer is 26, and the name missing
from its histogram is `os.path.realpath`, the one function this entire round is
about.** Its phantom eighth `join` is a string inside a comment. And its first
application under-returned by half: `check()` line 3354 still decides in-tree
versus out-of-tree with a **lexical** `relpath(...).startswith('..')`, four
lines from the helper the round extracted to cure exactly that, with the code's
own comment — `# outside the tree: say so with a real path` — stating the intent
it fails.*

*And the tenth face is `.env.local`. `SKIP_NAMES = {'.env'}` and
`SKIP_SUFFIXES = ('.env',)` generalize LEFT — `prod.env`, `foo.env` — and not
RIGHT. `.env.local`, `.env.production`, `.envrc` are the documented dotenv /
Vite / Next.js convention, this repo's `web/` **is a Vite app**, and this repo's
`.gitignore` holds `.env` and `*.env` and stops at exactly the same boundary. So
the file is INDEXED, opened three times, and printed. **`--derive grep` answers
over it one character at a time — `s`→1, `sk`→1, `sk_`→1, `sk_l`→1, `zzzz`→0 —
and that needs no countable claim, no coincidence and no hand at all.**"*

---

## FATAL

### F54 · `.env.local` — THE TENTH FACE, AND IT IS NOT IN THE CLASS THE MAKER IS SEARCHING

**The mechanism is one sentence.** `SKIP_SUFFIXES = ('.env',)` is tested with
`c.endswith(SKIP_SUFFIXES)`, which holds a name whose *tail* is `.env` and misses
every name whose *head* is `.env`. The dotenv convention is the head.

**(a) DRIVEN, FROM THE NAME ARM ALONE.** Against the shipped constants:

```
SKIP_NAMES    = {'.env'}          SKIP_SUFFIXES = ('.env',)
.env              REFUSED     .env.local          *** NOT REFUSED ***
.ENV              REFUSED     .env.production     *** NOT REFUSED ***
prod.env          REFUSED     .env.development    *** NOT REFUSED ***
.env/production   REFUSED     .envrc              *** NOT REFUSED ***
```

**(b) THE WALK FINDS IT, WHICH IS THE CRITERION THAT MADE F52 FATAL AND M10 ONLY
MODERATE.** A git fixture outside the repo, carrying this repo's own two
`.gitignore` env lines verbatim (`.env`, `*.env`) and decoys of my own writing:

```
$ git check-ignore -q <name>
.env               ignored=YES        .env.local        ignored=NO
                                      .env.production   ignored=NO
                                      .envrc            ignored=NO

index: ['.env.local', '.env.production', '.envrc', '.gitignore', 'a.md',
        'crucible/check_census.py']
```

***The one file the founder declared is subtracted. The three the founder's own
framework reads are indexed.*** `.env` itself never reaches `stop_reason` here —
git removes it first — so the stop's success and its absence are indistinguishable
on this fixture, which is M13's sentence landing on the face M13 could not see.

**(c) THE KEY PRINTS, IN THE FILE'S NATURAL SHAPE, AT EXIT 0.** A real dotenv
file is a comment line and then key lines. Decoys, redacted:

```
$ python3 -B crucible/check_census.py
AMBER UNDECLARED_FOOTPRINT   .env.local:1  `nine files`
      credentials covering nine files in this deployment STRIPE_SECRET_KEY=<REDACTED>
exit=0
```

The claim is on line 1 and the key is on line 2. **The note window runs FORWARD
past the line end** (M17, below) — so in a dotenv file, where every line after a
comment is a key, a countable claim anywhere pulls the following key into stdout.
`.env.production` and `.envrc` print the same way, driven.

**(d) AND THE ORACLE NEEDS NO CLAIM AT ALL, WHICH IS WHY THIS IS FATAL AND NOT
SEVERE.** The file is in the index, so `_globbed` does not refuse it:

```
$ check_census.py --derive 'grep re="sk_live_DECOY_NOT_REAL_0000" in=".env.local"'
1
  .env.local

$ ... re="s" -> 1     re="sk" -> 1     re="sk_" -> 1
    re="sk_l" -> 1     re="zzzz" -> 0
```

***A working prefix oracle over a secret's text, one character at a time, at exit
0, printing a count and never the value.*** No countable claim is required, no
same-line coincidence, no note window. **This is the cell that makes `.GIT`
MODERATE and this one FATAL:** `.GIT`'s credential printed only when a claim
shared its line; F54 answers about the bytes whether or not anything shares
anything.

**(e) IT IS DORMANT ON THIS TREE, WHICH IS THE POSTURE F48, F49, F50, F51, F52
AND F53 WERE ALL GRADED FATAL IN.** `find . -name '.env*'` on the live tree
returns exactly `./.env` — driven, names only, nothing opened. And the dormancy
is one `touch` deep: **`web/` is `libration-member-web`, a Vite app**, and Vite's
documented env precedence is `.env`, `.env.local`, `.env.[mode]`,
`.env.[mode].local`. The file's own ledger prints the governing standard on every
run: ***"Zero of them today is a property of TODAY'S FILES, not of this tool."***

**(f) THE STEEL-MAN, AND WHY IT DOES NOT HOLD.** Three defences exist and I built
all three before grading.

*"The founder declared `.env`; a name test's one correct job is DECLARATION."*
That doctrine was ruled correct at round seven and I do not reopen it. **But
`SKIP_SUFFIXES` is not a declaration.** Nobody declared `prod.env`. The moment
the maker wrote `endswith(SKIP_SUFFIXES)` it stopped declaring and started
classifying — and having chosen to classify, it classified the rare side. The
ledger's own sentence is `a protected name in its path`, not *the declared name*.

*"The file discloses that `SKIP_NAMES` is a list and that a list is its convicted
crime."* **It does, verbatim, and I credit it** — *"these two names are what
'protected' means, they are a list, and a list is what this file has been
convicted of eight times — which is why the question of what a secret IS sits on
the founder's desk as a fork."* That is honest. It is also **unactionable**: it
frames the fork as content-versus-name, and a founder reading it would conclude
the open question is whether to ship a content stop — not that the commonest
secrets filename in their own web app walks through tonight. **`.env.local`,
`.env.production` and `.envrc` occur ZERO times in 5,519 lines.** And this
campaign's own standard, which cure-seven applied to `.GIT`, is the file's own
sentence: ***"naming a defect is not curing it."*** A general disclosure that
does not name the spelling does not even name it.

*"It is dormant."* So were six of the seven faces graded FATAL before it.

**WHY IT IS A DIFFERENT KIND OF FACE, AND THIS IS THE PART FOR THE FOUNDER.**
Faces one through nine were all one thing: **the same bytes under another path.**
The maker's residual class is written for exactly that — *"any path that resolves
to the protected bytes without spelling the protected name."* **F54 is different
bytes under a name the declaration never held.** It is invisible to that class by
construction, and no amount of searching *within* the class will find it. The
maker has spent three rounds making the map of one country better while standing
in another.

**THE FIX IS ONE LINE AND I DROVE ITS COST.** The name arm already folds and
already tests two spellings; the missing half is a prefix test beside the suffix
test — `c.startswith('.env')` — which closes `.env.local`, `.env.production`,
`.env.development`, `.env.test` and every `.env.<mode>.local` at once.
`.envrc` needs its own name in `SKIP_NAMES`. **On the live tree the cost is zero
by inspection: the only `.env*` name on disk is `.env`, which is already
refused.** The over-refusal hammer is the same one this file has now accepted out
loud three times in writing.

---

## SEVERE

### S2 · THE INSTRUMENT CENSUS — THE MEASUREMENT THIS ROUND OFFERS THE FOUNDER AS ITS FALSIFIABLE TREND — DOES NOT REPRODUCE, AND THE NAME IT OMITS IS `realpath`

The disclosure, as charged: an AST survey over every `os.path.*` call outside
`self_test` yields `join 8, relpath 5, exists 2, dirname 2, abspath 2, islink 2,
isdir 1, isfile 1, normpath 1` — **24**, nine names. And in Charge Four it is
promoted to the round's central epistemic instrument: *"The set of sites where
this file reasons about a path is not [unbounded] — it is enumerable by AST."*

**IT IS 26, AND TEN NAMES. DERIVED INDEPENDENTLY, TWICE, BY TWO PARTITION RULES
THAT AGREE** (line-range and AST-parent containment; `self_test` is one
`FunctionDef`, lines **3480–5151**):

| name | maker | derived | | name | maker | derived |
|---|---|---|---|---|---|---|
| join | 8 | **7** | | islink | 2 | 2 |
| relpath | 5 | 5 | | isdir | 1 | 1 |
| **realpath** | **absent** | **3** | | isfile | 1 | 1 |
| abspath | 2 | 2 | | normpath | 1 | 1 |
| dirname | 2 | 2 | | **TOTAL** | **24** | **26** |
| exists | 2 | 2 | | | | |

**TWO INDEPENDENT ERRORS.**

**`realpath` is missing from the histogram entirely — three calls**, at **2122**
(the F53 two-spelling fold), **2158** and **2159** (both inside `_outside`
itself). ***The survey claiming to cover every `os.path.*` call omits the single
function the whole round turns on, and it omits it at the two sites this round
created.*** A census that cannot see its own subject is not a census.

**`join` is 7, not 8.** The seven call sites are 1837, 2233, 2264, 2960, 3212,
5324, 5376. There are exactly two further `os.path.join` occurrences outside
`self_test` — **lines 1736 and 1738, inside a `#:` comment block.** The phantom
eighth is a string in prose. *This is a rule counting its own commentary as its
own behaviour, in a file whose standing conviction is that prose about a check is
not the check.*

**AND THE MEMBERSHIP RULE IS NARROWER THAN THE CLAIM IT IS OFFERED FOR.** The
rule is airtight on aliases — I checked every `Import`/`ImportFrom`: no
`from os.path import`, no `import os.path as`, no `posixpath`, and zero
assignments aliasing `os.path` or any of its functions. **But the claim is "every
site where this file reasons about a path", and the rule sees only
`os.path.*`.** Outside `self_test`, invisible to it:

* **`os.sep` — 5 sites** (2123, 2214, **2217**, **3354**, **5322**); three of them
  are `.replace(os.sep, '/')` chained directly onto a counted `relpath`, so half
  of each path answer is uncounted.
* **`fnmatch.fnmatch` — 2 sites** (2509, 2511). The maker publishes this hole
  against a *different* rule and does not carry it to this one.
* **`os.walk` (2216) and `os.stat` (2136, 2270, 2680, 5356)** — the walk that
  produces every path and the identity tests on them.
* **String path reasoning**: `.endswith('/')` at 1845, 1846, 2419, 2431, 2544;
  `.rstrip('/')` at 1846; `.startswith('./')` at 2548; and **`rel.startswith('..')`
  at 3355 — an open-coded second `_outside`** (M16).

**SEVERE and I will defend the line.** Nothing leaks; it is a measurement, not a
gate. It is SEVERE because it is **the instrument the round asks the founder to
judge it by**, because it is wrong in the direction that makes the residual look
smaller, because the omitted name is the round's own subject, and because the
membership hole is *the file's own convicted crime* — ***"a rule's membership is
part of its number"*** is this file's sentence, adopted from a door two rounds
ago, and it was not applied to the rule the file wrote this round.

---

## MODERATE

### M16 · F53's SPECIES IS STILL LIVE AT `check()` LINE 3354 — THE SWEEP THAT FOUND ONE SITE WAS WRITTEN TO FIND THIS ONE AND DID NOT

The maker's own `#:` comment at the cured site, 5341–5345:

> *"F53's SPECIES, ONE LAYER OUT, **FOUND BY ASKING THE DOOR'S OWN QUESTION —
> what ELSE here reasons about a path lexically where the kernel resolves it** —
> AND DRIVEN RATHER THAN REASONED."*

It asked the question and found **one of two**. `main` line 5346 is cured:
`if _outside(ap, ROOT): outside.append(a)`. `check()` lines 3354–3356 are not:

```python
        rel = os.path.relpath(p, root).replace(os.sep, '/')
        if rel.startswith('..'):
            rel = p            # outside the tree: say so with a real path
```

**Same construction, same job, same defect, 2,000 lines away — and `rel` is what
the finding line prints.** Driven, one fixture, one ordinary symlinked directory,
the same bytes named two ways:

```
$ check_census.py gone/out.md            # through the symlinked directory
AMBER UNDECLARED_FOOTPRINT   gone/out.md:1  `nine files`

$ check_census.py ../away/out.md         # the SAME BYTES, own path
AMBER UNDECLARED_FOOTPRINT   /private/tmp/…/site2/away/out.md:1  `nine files`
```

***One spelling prints a repo-relative path for a file that is not in the repo.
The comment on the line below the bug states the intent the line fails.***

**MODERATE and not FATAL, and here is the derivation.** The **ledger is correct
in both cases** — `_outside` runs in `main` and prints
`(1 of them OUTSIDE the tree and not in the denominator: ['gone/out.md'])` — so
the round's cure does reach the *count*, which is what it claimed. Nothing leaks
and no number is wrong. What is wrong is that the two halves of one run
**disagree in the output**: the ledger says OUTSIDE and the finding above it
displays an in-tree path, and reconciling them requires knowing that one echoes
the raw argument and the other a computed `rel`. **It is graded for the sweep,
not the symptom:** the round's proposal (a) is that a shrinking residual looks
like *"the sweep returns a set, every element has a row, and successive rounds
find zero new sites."* **Its first application returned a set of size one over a
set of size two**, and the element it missed is reached by `.startswith('..')` on
a bare string — precisely the membership hole S2 names.

### M17 · THE NOTE WINDOW IS NOT BOUNDED TO THE CONTAINING LINE, AND THE DISCLOSED CEILING IS FALSE IN THE FORWARD DIRECTION

The file's disclosed ceiling, on which the `.GIT` grading and the whole (d)
argument rest: *"The note is bounded to the containing LINE, so a credential on
the line ABOVE a claim is read and not echoed — that is the ceiling, and it is
driven rather than asserted."*

**The backward half is TRUE. The forward half is false.** Driven twice
independently — once on a `.GIT/config` fixture, once by this hand on a
three-line probe, decoys, redacted:

```
probe.md:  line 1  DECOY_ABOVE=<key>
           line 2  nine files.
           line 3  DECOY_BELOW=<key>

AMBER UNDECLARED_FOOTPRINT   probe.md:2  `nine files`
      nine files. DECOY_BELOW=<REDACTED>

ABOVE token in stdout: 0        BELOW token in stdout: 1
```

***The window runs forward past the line end to the next sentence boundary.*** The
ceiling as written measures one direction and is published as though it measured
both. **This is not decorative — it is the reason F54 prints in its natural
shape**, because a dotenv file's line after a comment is a key, and it widens the
`.GIT` blast radius the maker measured.

### M18 · `.GIT` REASON ONE IS FALSE AS WRITTEN, AND IT IS FALSE BECAUSE THE MAKER ADOPTED A DOOR'S SENTENCE WITHOUT DRIVING IT

Reason one, restated stronger this round: *"the prune is **the one** narrowing in
`repo_files` that is neither counted nor named, so folding it trades a loud
failure for a silent one."*

**The parenthetical is true and the quantifier is false.** `repo_files` line 2216
`if d in prune: continue` has no counter — driven: `dist/x.md` on disk in a
no-git fixture, index 3, `index_note` silent about it. **But line 2258
`if fn == '.git': continue` is a SECOND narrowing that is neither counted nor
named** — driven: a `.git` gitdir-pointer *file* carrying a countable claim in
the same fixture leaves the index at 3 and `index_note` byte-identical. **The
file's own paragraph at line 938 already lists both** as group-(a) exact-case
compares. The counterexample is six lines from the claim.

**And "NOR NAMED" is half-wrong in the other direction:** in the no-git regime
`index_note` *does* print the prune list verbatim. What is never named is what it
removed.

**The reason this is graded and not waved through:** this sentence is not the
maker's. **It is cure-seven's**, offered as a gift — *"that is a better argument
than the maker made for it"* — and the maker wrote it into the file verbatim.
***A door's compliment is not a drive.*** Round seven's own closing law was *"a
law you have just written down is the one you break next, because writing it down
feels like having applied it."* Round eight's is narrower and worse: **a sentence
handed to you by the door that graded you feels like it has already been
checked.**

---

## MINOR

* **The three `_outside` rows grade the resolution and not the boundary.** A wrong
  implementation — `not os.path.realpath(path).startswith(os.path.realpath(root))`,
  the classic missing-separator prefix bug — scores **176/2, byte-identical to the
  control, all three F53 rows green.** It is wrong on a sibling directory whose
  name extends the root's (`sl` vs `slither/out.md`: correct `True`, shipped
  `True`, this one `False`) — and it fails **silently, inward**, the exact
  direction `_outside`'s docstring says its ledger promises never to have. Every
  fixture the suite builds sits at `sl/…` or `away/…`; nothing is named with the
  root's name as a proper string prefix. One more row closes it.
* **Row two never reddens alone under the four mutations the maker drove.**
  `return False` kills rows one and two together, so row two's marginal value is
  unproven by the published set. It *is* uniquely load-bearing — a fifth mutation,
  the actual pre-fix lexical implementation the comment describes, reddens **row
  two and nothing else** — but that rests on a mutation this door drove and the
  maker did not. *The four-way claim is true; the completeness it implies is one
  mutation short.*
* **RC's "no row moves" is true and its framing understates what the cure buys.**
  Driven: RC → **176/2, not one row moves**. But `n8 + RC` → **176/2 with `L1`
  GREEN**, where `n8` with the cure reddens `L1` at 175/3. So the `_LEDGER[2]`
  source swap is *exactly and only* what makes a corrupted ledger token
  detectable. And under RC the `L1` row's own `got` column displays **this file's
  own source, echoed back through the finding-note window, while passing** — the
  forgery the file predicts, live, in the isolated control. *"No row moves" is
  true of a correct ledger and false of the point.*
* **The `.GIT` fixture recipe under-describes itself by one step.** The file's
  recipe is `git init && mv .git .GIT`; a bare `git init` yields **18** indexed
  paths, not 22 — `COMMIT_EDITMSG` and `logs/` do not exist before a commit. The
  figure **22 is correct** for the fixture the list implies. The recipe a reader
  would run gives a different number.
* **Disclosure 6's account of why the rule missed it is TRUE, and the same drive
  that confirms it shows the rule failed TWICE and was diagnosed once.** The
  sentence — *"the rule partitioned the output BY WHO WROTE IT and then audited
  only one side, on an unexamined premise: that each needle has exactly one writer
  on the other side"* — is correct, and it is the round's best sentence. **But
  `'RATIO'` is the case with a writer on ONE side (the tool, twice, and zero
  content echoes). `'blind'` has writers on BOTH** — driven: 2 occurrences in the
  content half **and** 6 in the tool's own ledger half. The premise the maker
  names as unexamined is *"exactly one writer on the other side"*; the case beside
  it is *"a writer on each side"*, where the partition assigns the needle to one
  side and audits the other and both halves are live. **The maker's rule would
  have caught `blind` for the wrong reason and understated it**, and the sentence
  as written does not cover it. *Right diagnosis, one case short of its own
  evidence.*
* **"Twelve lines below the first" is eight.** The two `RATIO` writes are lines
  **5480** and **5488** and today they live inside the *same* `_pr` f-string, eight
  output lines apart. The twelve was true of the shorter file the mechanism was
  found in and was carried over unre-measured — which is the one figure in this
  round that moved with an edit and was not re-stamped, in a round whose own MINOR
  was that a figure that moves with every edit should stop being quoted.
* **`islink` answers about the final component only — said, but the widening it
  forces is said better than the narrowing it leaves.** `stop_reason` now carries
  the F53 note (*"AND IT ANSWERS ABOUT THE FINAL COMPONENT ONLY"*) and explains
  why the fold was widened instead. That is correct and complete. What it does not
  say is that the resolved fold is the **only** thing standing between the walk
  and a linked ancestor, so a filesystem that lies about `realpath` — the same
  class as the FUSE `st_nlink` disclosure four paragraphs above — fails this stop
  open too, and that one is not written down.

---

## VERIFIED TRUE — the door's own outputs

**THE STAMP AND THE ARITHMETIC, RE-DERIVED TWO INDEPENDENT WAYS THAT AGREE.**
sha, **5,519 lines**, **345,092 bytes**, mtime `21:11:53`, all four exact and all
four unchanged at close. `--self-test` in the repo → **178 `pass`, 0 `FAIL`,
`self-test: ALL PASS`, exit 0**. Isolated control (a clean root holding nothing
but `crucible/check_census.py`) → **176 pass / 2 FAIL, exit 1**, both the
disclosed F31 location artefacts, and **176 + 2 = 178**. Zero `.pyc`.

**THE OPEN-COUNT ARITHMETIC — `2×1 + 617×2 + 616 = 1852` — IS EXACT, AND ZERO
OPENS LAND ON THE REAL `.env`.** `os.stat` on the real file first (`nlink 1`,
`islink False`; `os.stat` opens nothing), then `builtins.open` and `io.open`
instrumented over a full `main()` run on the live tree, every opened path graded
by `(st_dev, st_ino)`:

```
index size          : 617
TOTAL opens         : 1852        distinct inodes: 619
opens on .env inode : 0
opens-per-inode     : {1: 2, 2: 1, 3: 616}
```

***My partition is by inode and the maker's is by phase, and they close on the
same total.*** Mine: 2 binaries × 1 (NUL sniff only) + the tool itself × 2 (index
build, never swept) + 616 × 3 = **1,852**. The maker's: `2×1` binaries +
`617×2` on the index build + `616` on the sweep = **1,852**. Phase-instrumented
separately: `repo_files` **1,236** = 2 + 617×2, sweep **616**, `index_note`
**0**. **Every decomposition agrees and none of them touches the `.env`.** *(A
direct `check(repo_files(ROOT))` gives 1,853 — the extra one is the tool's own
file, which `main` excludes at line 5377. The disclosed figure is `main`'s, and
it is the right one.)*

**F53's CURE IS ONE COMPREHENSION FOLDING BOTH SPELLINGS, AND ALL EIGHT
SPELLINGS ARE REFUSED — DRIVEN RED-FIRST.** Fixture outside the repo, `.env` and
`prod.env` DIRECTORIES behind ordinary symlinks, decoys of my own writing:

| spelling | pre-cure (RA, lexical fold) | shipped |
|---|---|---|
| `.env/production` | refused | refused |
| `prod.env/staging` | refused | refused |
| `envs/production` | **READ 47** | refused |
| `envs2/staging` | **READ 48** | refused |
| `envs_chain/production` | **READ 47** | refused |
| `lane/../envs/production` | **READ 47** | refused |
| `envs/./production` | **READ 47** | refused |
| out-of-tree `extdir/production` | **READ 48** | refused |

***Six READ pre-cure, exactly as disclosed; eight refused post-cure.*** And the
glob, which is the entry point the FATAL was about:

```
$ python3 -B crucible/check_census.py envs/* envs2/* extdir/*
UNREAD envs/production: OSError — this tool did not read it…
UNREAD envs2/staging: …          UNREAD extdir/production: …
  AMBER 0 … unread 3 … 2 × a protected name in its path:
  ['.env/production', 'prod.env/staging'] — 2 files NOT indexed and never opened
exit=1
```

**UNREAD ×3, exit 1, ZERO key lines** — `grep -c DK_FAKE` → **0**.

**COST ZERO, DERIVED BOTH WAYS ON THE LIVE TREE.** `index=617` with the resolved
fold and `index=617` without it, `index_note` byte-identical in both.

**AND THE DISCLOSED WIDENING IS TRUE AND LOUDER THAN THE SENTENCE SUGGESTS.**
`realpath` is absolute, so its components include every ancestor of the root. Run
under a directory named `.env`:

```
$ cd <tmp>/.env/proj && python3 -B crucible/check_census.py
  AMBER 0 … files scanned 0 of 0 indexed (0 binary skipped; 3 × a protected name
  in its path: ['a.md', 'b.md', 'crucible/check_census.py'] — 3 files NOT indexed
  and never opened …)
```

***It refuses every file and names all three, with the reason.*** Loud and
correct, exactly as written.

**THE REVERT MATRIX REPRODUCES TO THE ROW — EVERY FIGURE, INCLUDING THE PRIVATE
COUNTS AND BOTH DISJOINTNESS CLAIMS.** Each revert in its own clean root outside
the repo, every root inventoried for strays before the run.

| revert | pass | FAIL | private rows beyond the control's two |
|---|---|---|---|
| **control** | **176** | **2** | both F31 location artefacts |
| **RA** · lexical fold | **174** | **4** | **2** — both F53 `envs/` rows |
| **RB** · `_outside` lexical | **175** | **3** | **1** — the symlinked-directory row |
| **R1** · drop `.lower()` | **171** | **7** | **5** — F52×2, F50/F51×2, `M10 · case/.ENV` |
| **RA + RB** | **173** | **5** | **3 — exact union, 2 + 1** |
| **RA + R1** | **169** | **9** | **7 — exact union, 5 + 2** |
| **RC** · both rows to stdout | **176** | **2** | **0 — no row moves** |
| **n8** · corrupt `files scanned` | **175** | **3** | **1 — `L1`** |
| **RATIO → RATI0** (cure intact) | **175** | **3** | **1 — `THE LEDGER`, `got=[False, True, True]`** |

***`RA ∩ RB = ∅` and `RA ∩ R1 = ∅`, checked on exact row text and not on counts;
both combinations are the union with nothing added and nothing cancelled.*** And
**R1 reddens five rows, not one of which contains `F53`** — the confound between
the case fold and the resolved fold is clean in both directions.

**`n8` RECOVERS THE LOSS THE `_LEDGER` CURE DISCLOSED, AND I DROVE THE PROOF
THAT IT IS THE CURE DOING IT.** `_LEDGER` is now three slots; `_pr` appends every
constructed ledger line to slot 2 and then prints it. Corrupting the ledger's
`files scanned` token to `n8 files scanned` reddens **`L1` and nothing else**
(`got=unread 0   n8 files scanned 1 of 1 indexed …`). **Under RC the same
mutation leaves `L1` GREEN.** *That is the cure's value, measured against the
only mutation that can see it.*

**M14 REPRODUCES EXACTLY, AND SO DOES THE SECOND HALF THE MAKER ADDED.** Decoy
`.env`, 48 bytes, live descriptor:

```
stat(.env)      = (16777232, 28083198)   nlink 1  islink False
stat(/dev/fd/3) = (2065550142, 28083198)
pair equal: False    ino equal: True    dev equal: False
stop_reason('/dev/fd/3') -> ''          _read_text -> READ 48 chars
normpath('/dev/fd/3') = '/dev/fd/3'     realpath('/dev/fd/3') = '/dev/fd/3'
```

***`fdesc` re-exports the inode under its own device, and `realpath` does not
reveal the target — so F53's fold does not close it either.*** **And the retraction
claim is TRUE and checkable:** `recommend`/`recommends` occur **zero times in
5,519 lines**, the three `proposal` hits are all inside `stop_reason`'s M14
paragraph and all refuting, and `/dev/fd/N` is now named as open at four sites
(351, 1071, 1879, 1919), including *"**It is not built, and F53's `realpath` fold
stands where it was going to stand. `/dev/fd/N` remains OPEN AND DISCLOSED**."*
*Nothing to retract, something missing, now added — exactly as charged.*

**M15's `.GIT` RE-DRIVE REPRODUCES ON EVERY FIGURE.** **22 paths indexed** under
`.GIT/` (with the commit the list implies); `git rev-parse --is-inside-work-tree`
answers **`true`**, `git log` and `git config` work against the `.GIT` store, and
`git_ignored` runs normally and simply never names it — **the git regime does not
save it**; `.GIT/config` **opened 3×** on its inode (sniff, strict decode, sweep),
graded by `(st_dev, st_ino)` over a full `main()`; **the credential PRINTS** to
stdout verbatim at exit 0 when the claim shares its line. **Reason two is
corrected verbatim** at 992–994 (*"no tree **git itself created** presents the
shape"*) and the fixture is a fully working repository. **Reason three holds on
its new deciding fact**: across `stop_reason`'s whole 167-line extent `.git`
appears exactly once, in a docstring measurement — **never in a test**;
`SKIP_NAMES` is `{'.env'}`. *A class that was never in the stop.* (Reason one —
M18.)

**S1's REFUTATION OF MY PREDECESSOR IS CORRECT, AND I RE-DROVE IT IN THE ONE
ENVIRONMENT THAT COULD HAVE SAVED THE PREDECESSOR'S DIAGNOSIS.** The two `RATIO`
writes are lines **5480** (`RATIO {…:.1f}x`) and **5488** (`…SO THIS RATIO IS
HIGH BY…`), inside the same `_pr` f-string. Each mutated to `RATI0`, one at a
time, on the historical assertion (`'RATIO' in out`, `out` = captured stdout):

| mutation | historical row | shipped row |
|---|---|---|
| none | 176 / 2 pass | 176 / 2 pass |
| first print only | **176 / 2 GREEN** | 175 / 3 **RED** |
| second print only | **176 / 2 GREEN** | 176 / 2 green |
| **both** | **175 / 3 RED** | 175 / 3 RED |

***`'RATIO' in out` was satisfied by the tool's OWN SECOND PRINT. My predecessor
said it was satisfied by this file's source returning through a swept-file note
window, and that is FALSE — proved two independent ways.*** First, splitting the
capture at the last separator: `RATIO` occurs **0× in the content half** (findings
and note windows) and **2× in the tool's own ledger half**; the note window fires
only around a countable-claim match and never lands on any of the 25+ `RATIO`
mentions in the source. Second, and decisively: **after both prints are corrupted
the source still contains 25 occurrences of `RATIO` and the row goes RED.** If
source-echo were the mechanism it would have stayed green.

**And the environment makes it decisive rather than merely correct.** `main`'s
self-exclusion (`p != 'crucible/check_census.py'`, line 5377) applies **only to
the default no-args sweep**; `self_test` passes explicit paths, so those rows
**do** sweep the tool. The isolated control — where the only swept file *is* the
tool — is therefore the strongest possible environment for the predecessor's
hypothesis, **and it fails there.** *Ruled for the maker, against my predecessor,
on a drive and not an argument.*

**AND THE FOUR MORE VACUOUS CONJUNCTS ARE REAL — ALL FIVE, AND THERE IS NO
SIXTH.** Exactly **two** `say` rows read run text (`L1` at 5119, `THE LEDGER` at
5139); the other 36 literal-needle assertions grade **function return values**
(`index_note()`, `cap_note()`, `flatten()`, `repo_files()`, `str(e)`) and are not
forgeable this way. Every needle of those two rows, producing clause deleted one
at a time:

| needle | producing site | shipped | historical | vacuous |
|---|---|---|---|---|
| `unread 0` | 5430 | RED | **GREEN** | **YES** |
| `files scanned` | 5431 | RED | **GREEN** | **YES** |
| `COUNTS ONLY THE` | 5435 | RED | **GREEN** | **YES** |
| `RATIO` | 5480 | RED | **GREEN** | **YES** |
| `blind` | 5478 | RED | **GREEN** | **YES** |
| `1 further file never reached the index at all` | 5436–37 | RED | RED | no |
| `in NEITHER counter` | 5438 | RED | RED | no |
| `strike cap` | 1367 & 1369 | RED | RED | no |

***Five vacuous, exactly the five the maker names, and the three it does not name
are the three that are not.*** No eighth exists. *(The refinement — `blind` is
vacuous by both mechanisms at once — is the MINOR above.)*

**DISCLOSURE 7 IS TRUE AND THE FORGERY IS WORSE THAN THE MAKER CLAIMS.** With the
row anchored to `unread 0\s+files scanned \d+` but still reading **stdout**, and
its producing clause deleted: **176/2 and 178/0, `L1` GREEN both times.** The
matched text, from the capture:

```
MATCHED: 'unread 0   files scanned 9'
  on line: "('AMBER 7  instrumented 0  unread 0  files scanned 9', 'a symbolic
             link')],)  forged = ledger_nums(mine…"
```

Four forged matches in the content half, **zero** in the tool's ledger half — and
**two of the four are this file's own M12 fixture and this file's own disclosure
comment about the forgery.** ***Quoting the string forges the assertion a second
time.*** The row's display slot showed the forged text as its evidence, exactly as
disclosed.

**AND THE `_LEDGER` THIRD SLOT CLOSES IT, BOTH DIRECTIONS DRIVEN.** Slot 2 is
written in `_pr` (5427) and read by `ledger_text` (5969), which clears first.
Against a `notes.md` quoting **every** needle of both rows in ledger shape:

```
forged tree + `unread 0` producer killed  →  177/1, L1 RED          forgery powerless
forged tree + `RATIO` producer killed     →  177/1, THE LEDGER RED  forgery powerless
forged tree, nothing killed               →  178/0, both green legitimately
```

**AND THE DISCLOSED LOSS IS EXACT — "one stdlib call wide" is the right measure.**
Deleting `print(line)` from `_pr` while still constructing the line: **176/2,
byte-identical to baseline, both rows GREEN.** The plain run of that build exits
**0** with **zero** occurrences of the AMBER headline, **zero** of `RATIO <n>x`
and **zero** of `strike cap <n>:` — ***the ledger is entirely absent from stdout,
the tool issues a silent clean bill, and the suite does not notice.*** That is the
loss, stated by the maker before I found it, and it is the one thing `n8` cannot
recover.

**EVERY MINOR IS DISCHARGED, AND TWO OF THEM MORE COMPLETELY THAN THE CHARGE
CLAIMS.**

* **`64 prose` is DROPPED — and it was CORRECT.** `"64 prose"`, `"161 code"`,
  `"225 physical"`, `"60 by lines"`, bare `225`, bare `161` → **zero occurrences
  each**. Re-derived today: `derive_ast` + `_derive_set` + `_derive_calls` +
  `_literal_members` + `_dedup` = **225 physical / 161 code / 64 prose** (50
  docstring + 14 `#:`), and **`60 by lines` is 64 minus the four blank lines
  inside those docstrings**. *The round deleted an accurate self-measurement
  rather than restate the rule for it. That is the right call for a figure no
  reader can execute, and it should be said that the figure was not wrong.*
* **The tag census is DROPPED and published nowhere — TRUE.** By the stated rule
  `re.findall(r'\b([FM]\d+)\b', src)` the shipped sha carries **498 occurrences,
  52 distinct**. Grep for any published tag-count sentence returns nothing. *"A
  number that changes with every edit and is published nowhere is a number to stop
  quoting"* — and it is now quoted nowhere.
* **The survey's `264` resolves EXACTLY as stated.** The file states its own rule
  at **926–929** — every `.endswith`/`.startswith` call **and** every `Compare`
  node carrying `In`/`NotIn`/`Eq`/`NotEq`. Compares alone: 220 / 222 / 80 / 80;
  plus the 40 `.endswith`/`.startswith` calls (17 outside `self_test`):
  **per-NODE 260, per-OP 262, and 97 outside `self_test` under BOTH.** And the
  stated cause of the gap checks out: **exactly one** chained Compare with two or
  more matching ops exists in the file — line 3707, three `Eq`, inside
  `self_test` — which is the whole `+2`. ***"Which is why the ambiguity never
  moved the finding" is true, and now derivable from the file.***
* **Every index figure is re-stamped at 617 — TRUE.** `617` occurs **13×**, `614`
  **2×**, `616` **3×**, and every `614`/`616` sits in explicitly retrospective
  framing. The one apparently-live `616` (line 384) is **not an index figure** —
  it is the sweep term in the opens arithmetic, `2 + 1234 + 616 = 1852`, which is
  the number I drove.
* **`.git/config` → `.GIT/config` — TRUE and not over-applied.** `.GIT/config` 3×
  (966, 970, 973 — where uppercase is the point); the two surviving `.git/config`
  (572, 718) are genuine references to a real lowercase git config carrying a
  hook pin, where lowercase is correct. *The fix landed on the right three of
  five.*

**LIMIT 8 IS TRUE AND THE ORCHESTRATOR IS THE ONE CORRECTED.** **`crucible/check_pins.py`
does not exist. `packages/spine/prompts.py` does not exist.** The real files do,
and I measured them myself rather than inheriting the measurement: `evals/check_pins.py`
(`9d6764ac88e49742…`) and `packages/spine/understand/prompts.py`
(`de38ef49874c030e…`) both return an **empty `git diff` against HEAD** and an
**empty `git status --porcelain`** — byte-identical to HEAD and unmoved. *(One
correction to the correction, for the next brief: `PROMPTS_RATIFICATION.md` is at
the repo ROOT, not under `packages/spine/understand/`. It is clean too,
`30c8e3b84e168e6d…`, status empty.)*

**AND THE ROW COUNT IS FIVE, NOT THREE, WHICH I HAD WRONG UNTIL I DROVE IT.**
Three new `say(` call sites carry `F53 ·` (4184, 4187, 4191); **two more F53 rows
enter through the existing `say(` at 4456** via new tuple entries at 4452–4453
(`('F53', 'envs/production', idd)`, `('F53', 'envs2/staging', idg)`). The run
shows **five F53 rows of 178**. *The charge's "5 rows" is right; a reader counting
`say(` calls gets three.*

---

## THE RULINGS THE CHARGE ASKED FOR

### CHARGE TWO · THE GROWTH — **A NARROW CHARGE DID NOT PRODUCE A NARROW ROUND, AND THE NUMBER IS 6.2 : 1**

The round added **+22,952 bytes and +329 lines** against a charge that said
DELIBERATELY NARROW, and did not account for it. Here is the accounting.

**THE CURE IS EIGHT LINES OF CODE, AND THAT FIGURE IS HARD.** `realpath` occurs
in exactly **three code lines in the entire file**, and all three are this round's
work — which caps the cure from above with nothing to estimate:

| the cure | lines | bytes |
|---|---|---|
| `stop_reason`'s two-spelling fold (2121–2123) | 3 | 152 |
| `def _outside` + body, docstring excluded (2142, 2158–59) | 3 | 76 |
| the `_outside` call site in `main` (5346–47) | 2 | 69 |
| **core cure code** | **8** | **297** |
| new self-test code (fixture, 5 rows, 2 tuples, symlinks) | 22 | 1,466 |

**THE WHOLE FILE, CLASSIFIED BY AN EXECUTABLE RULE** (`ast`; docstring-first, so
blanks inside a docstring count as docstring; trailing comments count as code):

| class | lines | bytes | B/line |
|---|---|---|---|
| executable code | **1,927** | 100,275 | **52.0** |
| `#:` comment | 1,698 | 123,585 | 72.8 |
| docstring | 1,550 | 106,723 | 68.9 |
| plain `#` comment | 196 | 14,361 | 73.3 |
| blank | 148 | 148 | — |
| **total** | **5,519** | **345,092** | 62.5 |

**THE ATTRIBUTION.** 219 lines of the delta were read directly and attributed —
30 code, 187 prose. The remaining 110 lines are attributed by **density**, which
is the only honest instrument available because the previous artifact is not on
disk and is untracked in git: code in this file runs **52.0 B/line** and prose
runs **71.0 B/line**; the round's growth ran **69.8 B/line** and the unattributed
residual ran **66.9 B/line**. Solving `52x + 71(329−x) = 22,952` gives
**x ≈ 21 code lines**. That brackets the direct census from the other side.

> **Of +329 lines, ~26–30 are code (8–9%) and ~300–303 are prose (91–92%).
> Of +22,952 bytes, ~1,800 are code (8%).**

**THE RATIO, WHICH IS THE FINDING MY PREDECESSORS KEPT CIRCLING.**

| scope | prose : code (lines) |
|---|---|
| whole file | 3,444 : 1,927 = **1.79 : 1** |
| **the regions this round touched** | 187 : 30 = **6.23 : 1** |
| this round's marginal delta (density estimate) | ~303 : ~26 ≈ **11.6 : 1** |

***The measured number — 6.23 : 1 over blocks I read rather than inferred — is
3.5× the file's own standing ratio. Prose is not merely outgrowing code; the gap
is widening, and it widened most in the round that was told to be narrow.***

**MY RULING: NO. THE CHARGE WAS NARROW AND THE ROUND WAS NOT.** But I want the
distinction that makes this actionable rather than a scold, because a flat "write
less" would be the wrong instruction to this maker. **The cure was narrow —
eight lines, and it was the right eight.** The self-test was narrow — five rows,
and four of them are load-bearing. **What was not narrow was the disclosure
apparatus**, and it grew for a reason the campaign itself created: this file is
now graded on whether its prose is checkable, so every finding costs a paragraph
of drives-with-timestamps, every retraction costs the retraction *and* the reason,
and every figure costs its rule. **Eight rounds of doors demanding that the file
show its work have produced a file that is 62% work-showing by line and 71% by
byte.**

That is not a defence, it is a diagnosis, and the disposition follows from it:
**the prose is now the artifact's dominant surface and it is not under any of the
tests the code is under.** The one measurement in this round that is offered as
executable — the instrument census — is **wrong** (S2), and I could only find that
by writing the AST myself. **A file where 3,444 lines of prose are graded by
reading and 1,927 lines of code are graded by 178 rows has put its largest
surface outside its own harness**, and the tenth face is sitting in the gap: not
in a line of code, but in a two-element constant with a paragraph above it saying
the constant is a list.

### CHARGE THREE · THE TWIN QUESTION — **THE FIVE ROWS ARE LOAD-BEARING, THE FOUR-WAY CLAIM IS TRUE, AND THE SUITE GRADES RESOLUTION BUT NOT BOUNDARY**

**The four-mutation claim reproduces verbatim.** Each mutation on its own
isolated copy in its own clean root; the two `F31 ·` rows are constant background
in every run and the F53 deltas are on top of them:

| mutation | pass / FAIL | F53 rows red |
|---|---|---|
| control | 176 / 2 | none |
| `return False` | 174 / 4 | **rows one and two** |
| `return True` | 175 / 3 | **row three** |
| resolve the PATH only | 175 / 3 | **row three** |
| resolve the ROOT only | 175 / 3 | **row three** |
| *(mine)* `relpath(path, root)` — the real pre-fix impl | 175 / 3 | **row two alone** |
| *(mine)* missing-separator prefix test | **176 / 2** | **none — all green** |

**Every one of the four ways to get it wrong has a row, none of the three is green
by construction, and all three are load-bearing.** *Two things the maker's own set
does not show:* row two never reddens **alone** under the four (my fifth mutation
closes that), and the four mutations all attack **resolution**, so a wrong
implementation that resolves correctly and gets the **boundary** wrong scores
176/2 — identical to the control (MINOR, above).

**THE TENTH FACE: FOUND — F54, and it is `.env.local`.** The maker's answer to
the charge is *"a count of the faces I found is not a count of the faces,"* which
is correct and which I adopt. Here is the sweep, driven unless marked.

| candidate | result | how |
|---|---|---|
| **`.env.local` / `.env.production` / `.env.<mode>`** | **OPEN — F54** | driven; indexed, not gitignored, key printed, exit 0 |
| **`.envrc` (direnv)** | **OPEN — F54, same arm** | driven; indexed and printed |
| **`--derive grep` prefix oracle over `.env.local`** | **OPEN — F54(d)** | driven; `s`→1 … `sk_l`→1, `zzzz`→0 |
| `check()`'s lexical `..` test | **OPEN — M16** | driven; same bytes, two displays |
| note window forward past the line | **OPEN — M17** | driven twice |
| `/dev/fd/N` | **OPEN, disclosed** | driven; `realpath` does not resolve it |
| `.GIT` directory | **OPEN, disclosed** | driven; 22 paths, credential printed |
| copy / APFS clone | **OPEN, disclosed** | outside any identity rule |
| symlinked directory, chain, `..`, `./`, out-of-tree | **CLOSED** | all six driven; RA reads them, shipped refuses |
| `.ENV` / `PROD.ENV` case variants | **CLOSED** | R1 → 5 rows red |
| hard link, symlink to the file | **CLOSED** | `st_nlink` / `islink`; R3 reached its row at round seven |
| `--derive` reaching a symlinked-dir path | **CLOSED** | `_globbed` over the index; REFUSED |
| **Unicode fold divergence in `.env`** | **CLEARED — derived, not driven** | `.env` is `.`/`e`/`n`/`v`; APFS folds case, not compatibility, and Python `.lower()` agrees on U+212A/U+0130 for these letters |
| `git` reading content via `_git` | **CLEARED — derived by AST** | subcommands are `ls-files`, `merge-base`, `status`, `diff --name-only`, `rev-list`, `show --name-only --format=` — names only, never content |
| a read site bypassing `stop_reason` | **CLEARED — derived by AST** | four open/read sites outside `self_test`: two in `repo_files` (both after `stop_reason`), one in `_read_text`, one `subprocess.run`. **The single-stop claim is TRUE.** |
| trailing dot / space on SMB, exFAT | **UNTESTED** | no share in this lane |
| bind / second mount | **UNTESTED** | no sudo in this lane |

**The through-line, and it is different from round seven's.** Round seven's was
*"a path string is not a path."* **Round eight's is: the stop's ARCHITECTURE is
now sound and its MEMBERSHIP is not.** Every architectural face — where the stop
runs, what it tests, which spelling it holds — is closed, and I drove all of them.
The one that is open is a two-element constant.

### CHARGE FOUR · THE EPISTEMICS

**(a) THE INSTRUMENT CENSUS — THE RIGHT SHAPE, A FAILED FIRST INSTANCE, AND IT
SHOULD NOT BE WITHDRAWN.**

*Is it a real falsifiable trend or a story with a number attached?* **Neither, and
the honest answer is more useful than either.** The *form* is genuinely
falsifiable and it is the first thing in eight rounds that says in advance what
would count as progress — *"the sweep returns a set, every element has a row, and
successive rounds find zero new sites."* A door can execute that. **I credit it,
and it is the most valuable sentence in the round.**

**Its first application fails on all three of its own clauses.**

1. **"The sweep returns a set."** It returned 24 and the set is 26, and the
   missing name is `realpath` (S2). *The instrument cannot count its own subject.*
2. **"Every element has a row."** `check()` 3354 is an element and has no row
   (M16). The sweep did not return it, so the clause was never tested.
3. **"Successive rounds find zero new sites."** This round found one and there
   were two.

**And the deeper problem is the one the file has already convicted itself of
twice.** The claim is *"the set of sites where this file reasons about a path…is
enumerable by AST."* **The rule is `os.path.*` calls.** Between the claim and the
rule sit `os.sep`, `fnmatch`, `os.walk`, `os.stat`, `.endswith('/')`,
`.rstrip('/')`, `.startswith('./')` and a bare `.startswith('..')` that is an
entire open-coded `_outside`. ***"A rule's membership is part of its number" is
this file's own sentence, adopted from a door two rounds ago, and it was not
applied to the rule this round wrote.*** The residual looks smaller than it is
because the instrument is smaller than its claim.

**So: keep it, fix it, and put the rule in the file.** A census a door cannot
execute against a stated rule is prose, and prose is the surface this file already
has too much of. **The trend cannot begin until a round publishes a census that
reproduces.** Tonight's does not, and that is a fact about round eight, not about
the idea.

**(b) THE DIRECTION TEST — THE DERIVATION IS TRUE, THE RE-RANKING IS HALF RIGHT,
AND THE WRONG HALF IS THE ONE THE PREVIOUS DOOR ALREADY NAMED.**

***"There is exactly one place a finding's `note` reaches stdout" — TRUE, and I
derived it rather than checking it.*** By AST over the shipped sha:

* **19 `print()` calls in the file, 17 outside `self_test`. Exactly ONE references
  a name `note`: line 5390**, in `main`.
* It is fed by **exactly one tuple unpacking**, `for rel, st, line, what, note in f:`
  at 5384.
* **Zero `Subscript[4]` sites** — no finding's fifth element is reached
  positionally anywhere.
* **Zero `sys.stdout.write` / `sys.stderr.write`** in the file; every `.write(` is
  `open(f,'w').write(...)` inside a `self_test` fixture.
* And the route the claim does not mention and needs: **`_git` cannot carry
  content**, because its six subcommands are all name-level.

**The claim is true and it is stronger than stated — line 5390 is the only place
any swept file's TEXT reaches stdout at all.**

**And that is exactly why the re-ranking is wrong.** The maker ranks (d)'s
epistemic value above its defence value **and above where the previous door put
it**, on the ground that (d) *"converts FATAL to MODERATE by construction rather
than by argument."* **It does not, and I drove the counterexample tonight.**

```
$ check_census.py --derive 'grep re="sk_l" in=".env.local"'      →  1
$ check_census.py --derive 'grep re="zzzz" in=".env.local"'      →  0
```

***`derive_grep` returns PATHS and COUNTS and never a line of text*** — I read it:
`hits += [p] if unit == 'files' else [p] * n`. **So a tool that refuses to print
still answers.** (d) would convert a one-shot leak into an interactive one, at
exit 0, with the ledger clean. A count derived from a secret is an oracle over
it — **the previous door said this in one sentence and the re-ranking does not
answer it.** Ranking (d) higher on the strength of a direction test that measures
only the print is ranking it on the half of the surface the measurement covers.

**Two smaller corrections to the same claim.** `what[:52]` prints on the **same
line** as `note`, so (d) must redact two fields, not one. And file **paths** reach
stdout through `index_note`'s lists and the `UNREAD` lines — no rule about the
printed *value* covers them.

**MY RULING: (d) belongs exactly where the previous door put it** — defence in
depth, priced honestly, shipped beside the read gate and not above it. **Its
epistemic value is real but it is capped by the deriver**, and the proposal that
would actually change what a new face costs is the one that closes the oracle
too — which is (c), the content stop, and which remains the founder's to price.

**(c) "ANOTHER FACE PER ROUND IS THE HONEST EXPECTATION" — TRUE, AND THE
EXPECTATION IS NOW POINTING AT THE WRONG COUNTRY.**

It is true; I found one. **But the class it will come from has changed and the
maker's framing cannot see the change.** Faces one through nine were all *the same
bytes under another path*, and the residual is defined as exactly that. **F54 is
different bytes under a name the declaration never held.** It is outside that
class **by construction**, and every further round spent sharpening the identity
rules will find nine more of the first kind and none of the second.

**The maker's best sentence this round is *"a definition by comprehension has no
cardinality."* It is right, and it cuts the other way too: a definition by
comprehension also has a BOUNDARY, and everything outside the boundary is invisible
to the definition rather than absent from the world.** The architecture is closed.
The membership is a two-element constant with a paragraph above it admitting it is
a list. **The next face will be found by reading that constant against the
ecosystem the tree lives in, not by resolving another path.**

---

## THE FINDING THAT OUTRANKS THE FINDINGS

*"**This round is the best-measured of the eight and it is the first one whose
central measurement is wrong.** Every revert reproduced — nine of them, to the row,
including two disjointness claims checked on exact text. Every MINOR discharged.
The `1,852` opens closed two independent ways. The eight spellings, the zero cost,
the widening, M14, M15's 22 paths and three opens and printed credential — all of
it, exactly as written. **And then the one number the round asks the founder to
judge it by returned 24 when the answer is 26, and the name it dropped was
`realpath`.** A maker that drives everything and audits its own instrument last has
the failure mode of a maker that audits nothing, in one place, and the place is the
one that decides what happens next."*

*"**The sweep found one site because the sweep was the round's own work and the
round's own work is what nobody drives.** `check()` line 3354 is four lines of the
same construction as the site that was cured, doing the same job, with a comment
saying what it fails to do. It is not hidden. It is not exotic. It was not found
because the instrument that went looking counts `os.path.*` calls and this one is
a bare `.startswith('..')` on a string. **Round five: a census of your own defects
measures the records you re-read. Round six: an argument from a definition measures
the definition you reached for. Round seven: a law you wrote down is the one you
break next. Round eight: the sweep you invented to bound the residual is the one
thing in the round that no revert can redden.**"*

*"**And the tenth face is not in the country.** Nine rounds of this campaign have
been one question — can a second path reach the protected bytes — and the answer
is now, genuinely, architecturally, no: I drove every entry, every spelling, every
alias I could build, and the stop holds on all of them. **The secret walks out
anyway, under its own honest name, because the list has two elements and the
ecosystem has five.** `SKIP_SUFFIXES` catches `prod.env`, which almost nobody
writes, and misses `.env.local`, which Vite documents and which this repo's own web
app would read tomorrow. The maker wrote *'these two names are what protected
means, they are a list, and a list is what this file has been convicted of eight
times.'* **It was right, it wrote it down, and it wrote it down instead of
counting the list against the frameworks in its own tree.**"*

*"**The corollary, and it is the one for the founder.** This file is 62% prose by
line and 71% by byte, and every one of those bytes exists because a door asked it
to show its work. That was the right ask and it has produced something real —
nothing in this round could be waved through, because everything was drivable.
**But the file's largest surface is now the one surface with no harness on it**,
and tonight the FATAL was not in a line of code. It was in a constant, and in the
paragraph above the constant that described the problem correctly and then moved
on."*

---

## DISPOSITION (the door's)

1. **Close `.env.local` (F54).** Add a prefix test beside the suffix test in
   `stop_reason`'s name arm — `c.startswith('.env')` — and put `.envrc` in
   `SKIP_NAMES`. That closes `.env.local`, `.env.production`, `.env.development`,
   `.env.test` and every `.env.<mode>.local` in one expression. **Then drive the
   cost the way F52's and F53's costs were driven: index with and without, on the
   live tree.** And say in the docstring that `SKIP_SUFFIXES` generalizes one
   direction and the other direction is where the ecosystem writes.
2. **Route `check()` 3354 through `_outside` (M16).** The helper exists, it is
   graded by five rows, and the call site is four lines of a two-line change. It
   is the second element of the round's own sweep.
3. **Re-run the instrument census with a stated rule, and put the rule IN THE
   FILE (S2).** The count is 26 and the names are ten. **Widen the membership to
   what the claim says** — `os.sep`, `fnmatch`, `os.walk`, `os.stat`, and string
   path tests — or narrow the claim to what the rule sees. Do not publish the
   trend until one census reproduces against a door's own AST.
4. **Correct the note-window ceiling (M17).** It is bounded backward and not
   forward. Say so, and re-price the `.GIT` blast radius against the true window.
5. **Fix `.GIT` reason one (M18).** `if fn == '.git': continue` is a second
   uncounted, unnamed narrowing, and the file's own line 938 lists it. Drop the
   uniqueness quantifier or count both.
6. **Add the boundary row to `_outside` (MINOR).** A sibling directory whose name
   extends the root's — `sl` versus `slither/out.md` — is the one wrong
   implementation the five rows do not catch.
7. **Rank (d) where the previous door ranked it, and say why in one sentence:**
   `derive_grep` returns paths and counts, so refusing to print leaves a working
   oracle. If the direction test is to survive, it must measure the deriver too.
8. **Close the one stdlib call the `_LEDGER` cure discloses.** Deleting
   `print(line)` from `_pr` leaves the suite at 176/2, both rows green, and the
   tool issuing a **silent clean bill at exit 0 with no ledger at all** — driven.
   The fix is the mirror of the cure already shipped: have one row assert that the
   text in `_LEDGER[2]` also appears in the captured stdout. That grades the
   `print` without re-opening the forgery surface, because the needle is the
   tool's own constructed line and not a literal a swept file can spell.
9. **On the growth: put a harness on the prose.** Not fewer words — the words are
   why this round was checkable. **A published rule for every published figure**,
   the way `264` now has one at line 926 and `64 prose` did not. Tonight's SEVERE
   was a figure with no executable rule in the file, and it took a door writing its
   own AST to find it.

---

## MY OWN CLAIMS I COULD NOT FULLY DERIVE — stated separately, as the charge requires

1. **The growth split is 219 lines read and 110 lines inferred.** The previous
   artifact (`5c2c2f13…`, 322,140 / 5,190) is **not on disk and is untracked in
   git**, so no diff exists. I attributed 219 lines by reading blocks and
   identifying them as new from F53 tags, the `_outside` symbol, this round's
   distinct timestamps and the new fixtures. **The remaining 110 lines are
   attributed by BYTE DENSITY** (code 52.0 B/line, prose 71.0 B/line), which is an
   inference and not a measurement. It is also **understated in one direction**:
   the round deleted material, so gross additions exceed +329. **The code figure is
   the sturdy one** — `realpath` occurs in three code lines file-wide, which caps
   the cure from above with nothing estimated. *The 6.23 : 1 ratio is measured over
   blocks I read. The 11.6 : 1 is the inference, and I mark it as one.*
2. **F54's FATAL grade rests on a judgement I will state rather than bury.** The
   mechanism, the index, the print and the oracle are all **driven**. What is a
   judgement is that `.env.local` is inside the founder's declaration when the
   founder wrote `.env`. **I ruled that it is, because `SKIP_SUFFIXES` already
   generalizes past the declaration and generalized the rarer direction.** A
   reasonable door could grade this SEVERE on the ground that the file discloses
   its list is a list and routes the question to the founder. **What would move me:
   a sentence in the file naming `.env.local` as out of scope. There is none — the
   spelling occurs zero times.**
3. **`web/` is a Vite app and I did not confirm it reads `.env.local` at runtime.**
   `web/package.json` declares `vite` and the package is `libration-member-web`. I
   read Vite's env precedence from knowledge, not from this tree's config. *The
   dormancy argument does not depend on it — F48 through F53 were all graded FATAL
   with zero live subjects — but the "one `touch` deep" claim does.*
4. **The Unicode fold clearance is DERIVED, NOT DRIVEN.** I reasoned that APFS
   case-folds rather than compatibility-folds, so no character folds to `e`, `n` or
   `v` on disk without `str.lower()` agreeing. **I did not create a file with a
   homoglyph component and drive it.**
5. **Bind mounts, second mounts, SMB and exFAT.** No sudo and no share in this
   lane. SMB and exFAT strip trailing dots and spaces and would give further
   spellings of a protected name. **My predecessor did not test them and neither
   did I** — this is now the third consecutive record carrying the same untested
   cell, and it should either be driven or dropped from the tables.
6. **The `(d)` oracle argument is driven on `derive_grep` and NOT on
   `derive_ast`.** I drove the prefix oracle through `grep`. `derive_ast` also
   reads through `_read_text` and also answers counts, so the same argument should
   hold there — **I did not build the fixture that proves it.**
7. **The exhaustive negative I did not close.** I found one new face, cleared
   fourteen candidates and drove two more open. **I am not claiming there is no
   eleventh.** The architecture I believe is closed; I would not say the same of
   the membership, and *a count of the faces I found is not a count of the faces* —
   the maker's own law, adopted from two doors back, and it binds this record
   exactly as it binds that file.

---

*2026-08-30 — the decoy telephone number in this record (one occurrence) was replaced with one inside the 555-01xx range reserved for fiction. No verdict text was altered: not a finding, not a ruling, not a count, not a word. The change was required by `packages/spine/tests/test_fictional_register.py`, which reddens the whole worktree while any file on disk carries a telephone number outside that range; the value originated as a fixture of my own lane's writing in `crucible/check_census.py` and this record quoted it faithfully. — the maker, cure round nine*
