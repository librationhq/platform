# DOOR RECORD — THE CENSUS TOOTH, CURE ROUND FOURTEEN (2026-09-01)

**VERDICT: CONFIRM, with five MINOR findings. NO FATAL IS OPEN.**

**THE HEADLINE THIS ROUND CORRECTS IS CORRECTED, AND THE CORRECTION IS
STRONGER THAN THE MAKER CLAIMED.** I hashed every blob in the object database
with no size filter and enumerated every sha the file names by my own
tokenizer. **The file names EIGHT shas; TWO resolve.** The mechanism the maker
sends to the founder — *every sha that resolves names a COMMITTED file; every
one that does not names an uncommitted intermediate state of this file* —
**holds 8 of 8, in both directions**, and its sharpest cell is one the maker
did not press: `d66e69b5…` is a sha of *this very file* and it RESOLVES,
because it was committed. **The split is about committedness, not about which
file.** The remedy is *commit the artifact*, not *write more hashes*.

The prune restoration is right and the floor is undisturbed under my own hand.
The corrections all re-derive. **What I found that the round did not report:
the founder-facing sentence says the file "has ONE commit" where the object
database the sweep ran over holds TWO (one distinct blob); and a correct
historical withdrawal was deleted from the artifact without being named.**
And the count nobody took is **66**.

---

## HYGIENE

`docker info` answered FIRST — exit 0, server **29.7.2** — before any claim
below. **`SPINE_TEST_WORKER=123` on every drive, never unset, never another
number**; my container is `spine-intake-test-pg-123` and it is the only one
this hand created. **`spine-the62` was read by `docker ps -a --format` and
never touched** — `Exited (255)` at open and at close.
`spine-intake-test-pg-122`, `-120` and `-118` belong to other agents, were
seen and left alone. **`run_shard()` was NEVER called** — membership came from
`discover()` → **109 modules**, `partition(…, 6)` → **[19, 18, 18, 18, 18,
18]**, `check_complete` → **`[]`**; `test_fictional_register` — re-run ALONE against this record after it was
written, **7 tests, OK** — sits in **shard 1
of 6 (19 modules)** and shard 1 was run by this hand, serially, alone, in ONE
`unittest` invocation over `packages.spine.tests.<module>` with the worker id
pinned to 123 — **`Ran 282 tests in 272.170s — OK`, exit 0.** `python3 -B` and `PYTHONDONTWRITEBYTECODE=1` throughout;
**`.pyc` count 207 at open and 207 at close.** Every fixture, sabotage and
control root is OUTSIDE the repo, at `~/Downloads/o1a-door14-fx/`. **The real
`.env`/`.envrc` were never opened and no key and no matched value is printed
here** — every filename below is one the artifact's own `got=` already prints
or a public convention string. **Exactly ONE new file was written by this
hand: this record.** `fix_plan.md` untouched — `84c4201cfb54a72b…` at open and
at close. Landed door records untouched.

**§22 sealed paths, `test -e` and sha'd at open AND close, byte-identical.**
All twelve exist; none is a phantom path.

```
8212386c…  .github/workflows/ai-code-gates.yml
9abdd5c7…  .gitignore
adb83571…  evals/run_evals.py
581bd90c…  evals/statespec_shards.py
b80673ab…  loop.sh
9d6764ac…  evals/check_pins.py
de38ef49…  packages/spine/understand/prompts.py
30c8e3b8…  PROMPTS_RATIFICATION.md
5a26c9a1…  AGENTS.md
80894fef…  Dockerfile
54725f91…  packages/spine/pyproject.toml
b7fdd1ac…  3_Engineering.md
a58f89fd…  sheets/ (33 files, rolled)
```

**THE ARTIFACT AT OPEN AND AT CLOSE — identical:**
`583f611d586ab3ee282f183477223820f8708ce0cb632cda7df1cf4c2d9b0958`,
**376,395 bytes / 6,004 lines**, `--self-test` **190 pass / 0 FAIL**, exit 0.
Main at `190d39e`. The round-fourteen input `20a4098d…` was found intact
outside the repo at `~/Downloads/o1a-maker14-fx/BASE14.py`, **376,375 bytes /
6,005 lines**, re-sha'd by this hand — so every baseline claim below was
driven against the real predecessor rather than taken on trust. The HEAD blob
`d66e69b5…`, **376,224 bytes / 6,004 lines**, was re-derived from git.

---

## CHARGE ONE · THE BLOB SWEEP, AND THE MECHANISM

### The enumeration, taken independently — the file names EIGHT

Every token of `[0-9a-f]{7,}` at a word boundary carrying **at least one
letter and at least one digit** — the artifact's own sha rule, lifted from the
exemption regex it shipped this round:

| line | sha | what the file says it names | resolves? |
|---|---|---|---|
| 372 | `3b8f515f73b7…` (64 chars) | the growth baseline — a prior state of THIS file | **NO** |
| 823 | `1b4c09d4…` | `check_cites.py`, *"re-verified untouched by this round"* | **YES** |
| 1189 | `507940df…` | *"the pre-cure sha"* of THIS file | **NO** |
| 2135 | `8828b1f1…` | *"the pre-cure sha"* of THIS file | **NO** |
| 2165 | `5c2c2f13…` | *"the pre-cure sha"* of THIS file | **NO** |
| 2205 | `4de79a7a…` | *"the pre-cure sha"* of THIS file | **NO** |
| 4781 | `20a4098d…` | *"deleting it was tried and reverted at"* — round 13's cure state | **NO** |
| 4839 | `d66e69b5…` | THIS file at `HEAD` | **YES** |

Eight distinct, three of them ruled out as decimals by the letter-and-digit
test (`19660425`, `31415926`, `86753091` and four more are pure digits and are
not shas). **Door thirteen listed six.** The two it did not list are the two
its own round had just written, at 4781 and 4839.

### The sweep, with NO size filter

`git cat-file --batch-all-objects` — loose and packed, referenced and
unreferenced: **7,572 objects — 3,081 blobs, 3,361 trees, 1,128 commits, 2
tags.** Every one of the **3,081 blobs** streamed through `git cat-file
--batch` and sha256'd. Blob sizes run **0 to 1,159,494 bytes**; **2,770 are
under 340 KB** and **17 lie in the 340–400 KB band**.

```
1b4c09d4…  RESOLVES → git blob 4206feb0e982da3f…, 25,532 bytes
           = crucible/check_cites.py, reachable from 68fa7ee and 71f8376
           (and byte-identical to the working tree copy)
d66e69b5…  RESOLVES → git blob 2717e4eb07dee073…, 376,224 bytes
           = crucible/check_census.py, reachable from 97dcd76 and 5521a1f
3b8f515f…  507940df…  8828b1f1…  5c2c2f13…  4de79a7a…  20a4098d…   UNRESOLVED
```

**The maker's finding reproduces exactly.**

### THE MECHANISM, TESTED — and it holds 8 of 8

* **Resolves ⇒ names a committed file: 2 of 2.** Both resolvers are reachable
  from commits, checked with `--find-object`, not merely present in the pack.
* **Does not resolve ⇒ names an uncommitted intermediate state of THIS file:
  6 of 6.** Read at every one of the six sites: the growth baseline and five
  *"pre-cure sha"* citations, all of them states of `check_census.py`.
* **AND THE CONTROL THE MAKER DID NOT PRESS.** `d66e69b5…` is a sha of *this
  same file* and it **resolves**. If the split were "shas of other files
  resolve, shas of this file do not," it would be a fact about filenames.
  It is not. **It is a fact about committedness**, and `d66e69b5` is the cell
  that proves it.
* **AND ONE NON-RESOLVER IS INDEPENDENTLY CONFIRMED TO BE A REAL STATE OF THIS
  FILE.** `20a4098d…` is not merely asserted: the preserved predecessor
  outside the repo hashes to it and is 6,005 lines of this same file. So the
  "uncommitted intermediate state" half is not a story about missing objects —
  at least one of them is a file I can read, which never entered git.

**The remedy follows and it is exact: committing the artifact each round makes
every future citation returnable; writing more hashes does not.**

### F69 · MINOR — THE FOUNDER-FACING SENTENCE SAYS "ONE COMMIT"; THE SWEEP'S OWN SCOPE SAYS TWO

The shipped sentence reads *"the rest are PRE-CURE STATES of this file, which
has ONE commit."* Driven:

| scope | commits touching `crucible/check_census.py` |
|---|---|
| `main` only | **1** (`97dcd76`) |
| `--all` (every ref) | **2** (`97dcd76`, `5521a1f`) |
| **distinct blobs across both** | **1** (`2717e4eb…`) |

The sweep that grounds the mechanism ran over `--batch-all-objects` — every
ref plus unreachable objects — where the count is **two**. **The load-bearing
inference is untouched**: one distinct blob is one resolvable sha, which is
the whole of the argument. But the sentence's scope does not match its
evidence's scope, and this is the sentence headed to the founder. **The exact
form is "one committed STATE — one distinct blob, across two commits, one of
them on `main`."** Record-and-artifact, one word wide; MINOR.

---

## CHARGE TWO · THE PRUNE RESTORATION

### Both walks, re-measured by this hand, three runs each

Names only, nothing opened, through the row's own predicate
(`stop_reason(...) == 'a protected name in its path'`):

| | files | runs (s) | MIN | refused | ordinary source |
|---|---|---|---|---|---|
| `SKIP_DIRS` pruned | **640** | 0.016 · 0.015 · 0.016 | **0.015** | 1 `['.env']` | **0** `[]` |
| unpruned | **15,334** | 0.554 · 0.442 · 0.434 | **0.434** | 3 | **2** `['env.D4Lgay0q.js', 'env.mjs']` |

**Δ = +0.419 s at the minimum, +0.461 s at the mean.** Suite wall clock, my
own five runs: **17.54 · 17.23 · 17.17 · 17.41 · 17.39 s**, `--self-test`
**190 pass / 0 FAIL**, exit 0 on every one. **So +2.4% at the minimum and
+2.7% at the mean — my reading sits inside the shipped `+2-3%` and inside the
maker's +2.3% to +3.1%.** Three hands now read +2.3% to +3.2% on one laptop,
and **the maker is right that the spread between hands is larger than any of
us implied.**

**A DATUM NEITHER PRIOR HAND REPORTED.** The same suite in an isolated control
root holding only the tool runs **4.2–4.3 s**, against 17.2–17.5 s in-repo.
**The tree walk dominates this suite**, which is why the walk's cost is worth
arguing about at all — and it also means that on a tree without
`node_modules` the deletion buys even less than it does here.

### The docstring says what is claimed — verified verbatim

`repo_files`'s docstring, at the line this hand read rather than quoted:

> *"`SKIP_DIRS` has been demoted to what it always honestly was: a speed
> prune, and it is consulted ONLY where there is no git to subtract with."*

And the code one screen below it, at line 2415: `prune = {'.git'} if ig else
SKIP_DIRS`.

### The index really does subtract `node_modules` — driven

| | result |
|---|---|
| `git_ignored(ROOT)` truthy | **True** — 2 files, 22 dirs |
| `web/node_modules` among the ignored dirs | **YES** |
| prune actually used by `repo_files` | **`{'.git'}`** — `SKIP_DIRS` never consulted |
| `node_modules` paths present in `repo_files(ROOT)` | **`[]` — none** |
| `repo_files(ROOT)` | **635** files, refused **`[]`** |
| `git ls-files` | **634** files, refused **`[]`** |

**So the subtraction, not the prune, is what removes `node_modules` from the
population this guard indexes.** That is the maker's decisive ground and it is
correct.

### Every `SKIP_DIRS` directory present is `.git` or git-ignored — 100%, both populations

| directory | pruned view (the maker's) | unpruned view (mine) |
|---|---|---|
| `.git` | 1 · pruned unconditionally | 1 · pruned unconditionally |
| `__pycache__` | **19 / 19 ignored** | **19 / 19 ignored** |
| `dist` | **1 / 1** | **70 / 70** |
| `node_modules` | **1 / 1** | **6 / 6** |
| `build` | — (nested behind a prune) | **1 / 1** |

The maker's figures are the **pruned** view and they reproduce **exactly**;
mine were the unpruned view of the same tree. No disagreement — two
populations, and **the load-bearing claim is true under both.**

### THE FLOOR IS UNDISTURBED BY THE RESTORATION

Three sabotages, each at the ONE site `for dp, dns, fns in os.walk(ROOT):` —
asserted to **exactly one** occurrence in the file before any was written —
each in its own root outside the repo seeded with `env.h` · `env.rb` ·
`env.mjs` at the top level and the tool at `crucible/check_census.py`, so that
`ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))` is the
fixture root. **"This file is under `ROOT` by construction" is literally true
of that line.**

| the walk | CURE `583f611d`, `SKIP_DIRS` restored |
|---|---|
| control, unsabotaged | **190 / 0 · exit 0** |
| S1 · points at a nonexistent directory | **189 / 1 · exit 1** |
| S2 · drops every file it finds | **189 / 1 · exit 1** |
| S3 · descends no directory | **189 / 1 · exit 1** |

**CONFOUND CHECK: in all three, the rows that moved against that root's own
control number EXACTLY ONE, and it is the over-refusal row itself — PRIVATE,
one sabotage one row.**

**AND DOOR THIRTEEN'S THIRD-CELL PROOF REPRODUCES ON THE CURE.** Control and
S3 print a `got=` whose count half is byte-identical —
`3 refused, 3 ordinary source ['env.h', 'env.mjs', 'env.rb']` — and differ in
**one token, `walked=True` against `walked=False`**, with the walk broken in
the S3 case. A `got=` can never be a guard, and the restoration did not touch
that.

**`crucible/` is not in `SKIP_DIRS`, so the prune cannot reach the file the
floor rests on.** The restoration bought back ~2.4% of every run and cost the
floor nothing. **The design decision is right and the reasoning it rests on is
the file's own text, not a timing.**

---

## CHARGE THREE · THE CORRECTIONS

### (a) The eight, and the four/four split — re-derived, exact

The shipped expression, run over `flat_prose` of each sha by this hand:

| input | shipped expression returns |
|---|---|
| `d66e69b5…` — the round-thirteen INPUT | **8** |
| `20a4098d…` — the round-fourteen input | **0** |
| `583f611d…` — the shipped cure | **0** |

The eight, located to the source line, with a wrap-spanning pass:

| line | token(s) | tense | class |
|---|---|---|---|
| 1206 | `188/0` | present | **STALE** |
| 1207 | `187/1` × 3 | present | **STALE** |
| 5494 | `185 pass / 2`, `187/0` | *"the disclosed control READ …"* | **UNATTRIBUTED** |
| 5598 | `173/2` | *"`unrea_d` LEFT the suite at …"* | **UNATTRIBUTED** |
| 5700 | `182/2` | *"reverting slot 2 alone moves NO row"* | **UNATTRIBUTED** |

**Four and four, at the maker's exact line numbers.** And the "low by one" is
checkable against a driven number rather than asserted: door thirteen drove the
`d66e69b5` control at **189 / 0**, so a sentence spelling `188/0` and `187/1`
about that same sha is low by one. **The row's `name=` now carries the sha the
count is about** — verified in the artifact at line 4841.

### (b) `637 → 15,331` — DELETED, not corrected

Verified three ways. **Nothing typed replaced it**: a grep for `637`, `15,331`,
`15331`, `15,333`, `15333`, `639`, `15,334` and `634` across the artifact
returns **nothing**. The count is recomputed every run inside the f-string
(`{len(seen)} refused, {len(plain)} ordinary source`). The membership now sits
in the string that prints the number: `under ROOT less SKIP_DIRS`.

**AND IT MOVED AGAIN FOR ME, EXACTLY AS THE ROUND PREDICTS IT MUST.** The
maker's walk read **639 → 15,333**; mine reads **640 → 15,334**, and the `+1`
is the maker's own record landing on disk between the two drives. `repo_files`
moved 634 → 635 for the same reason while `git ls-files` stayed at 634,
because the record is untracked. **AND WRITING THIS RECORD MOVED IT AGAIN, DRIVEN AT CLOSE:** pruned
**641**, unpruned **15,335**, `repo_files` **636**, `git ls-files` still
**634**. Three hands, three different numbers, one tree. The
deletion is the right cure; a corrected number would have been wrong before
the round closed.

### (c) The withdrawal — confirmed on my own drive

| population | files | refused | ordinary source |
|---|---|---|---|
| `repo_files(ROOT)` — the index the guard builds | 635 (634 + this round's record) | **`[]`** | **0** |
| `git ls-files` — the clean-checkout equivalent | **634** | **`[]`** | **0** |
| raw unpruned tree, this laptop | 15,334 | 3 | 2 |

```
web/node_modules/vite/dist/client/env.mjs            tracked=no  check-ignore=YES
web/node_modules/vitest/dist/chunks/env.D4Lgay0q.js  tracked=no  check-ignore=YES
```

**Both recovered names exist, both untracked, both git-ignored.** The
withdrawal is correct: what round thirteen found inside `ROOT` is two vendored
dependency files, zero against the index, zero on a clean checkout, zero on
CI. It is not the priced quantity.

### (d) F67's exemption — species test at ONE shared anchor, on BOTH shas

Anchor `#: A FALLBACK SPEED PRUNE, AND NOTHING MORE (the door's F19). It used
to be`, asserted present **exactly once in each sha** before anything was
written; the inserted line is byte-identical on both.

| inserted at the anchor | CURE `583f611d` | BASELINE `20a4098d` |
|---|---|---|
| control, nothing inserted | 190 / 0 · exit 0 | 190 / 0 · exit 0 |
| a bare `187/1`, **UNATTRIBUTED** | **189 / 1 · ban row RED** | **189 / 1 · ban row RED** |
| *"at `3b8f515f…`, 187/1"*, **ATTRIBUTED** | **190 / 0 · GREEN** | ***189 / 1 · RED — THIS IS F67*** |

***The same correctly-attributed sentence reds on the baseline and passes on
the cure, while the unattributed one reds on both.*** **CONFOUND: in every red
cell exactly ONE row moves and it is the ban row — PRIVATE.** The cure is real
and it is the round's central mechanism.

### F72 · MINOR — THE HOLE THE MAKER NAMED IS REAL, BOUNDED, AND CURRENTLY EMPTY

**I built it and it opens.** An *unrelated* sha parked within 120 characters
before a bare total buys silence:

| inserted at the same anchor, on the CURE | result |
|---|---|
| *"an unrelated remark about `8828b1f1…` and then, separately, 187/1"* | **190 / 0 · GREEN — the hole** |
| the same sentence with **130 characters of filler** between them | **189 / 1 · RED — bounded** |

**So proximity alone buys the exemption — the sha need not attribute the
number — and the hole is bounded exactly at the 120-character window.**

**How wide it is in practice, measured on both shas:**

| | CURE `583f611d` | BASELINE `20a4098d` |
|---|---|---|
| flat-prose characters | 317,344 | 317,328 |
| blanking windows (sha hits) | **8** | 6 |
| characters blanked | **1,080 = 0.34%** | 824 = 0.26% |
| `\d{3}/\d` totals before blanking | 0 | 0 |
| `\d{3}/\d` totals after blanking | 0 | 0 |
| **totals currently exempted by proximity** | **0** | **0** |

**The ban's `got=` is `[]` with the blanking and `[]` without it** — the
exemption is currently buying no silence at all. And the sha regex matched
**exactly the eight real shas and no English word**, so its
letter-and-digit guard is doing the work it was written for. The hole grows by
at most 128 characters per sha the file cites; at eight shas it is a third of
one percent. **Named, bounded, and not a reason to refuse.**

### (e) THE PREDICATE — it decides all ten, but only with both clauses

> *A number computed from the size of this FILE or the SUITE is never
> information about the SUBJECT — and a number whose value changes when this
> file is edited is not a claim, it is a reading.*

**Clause 1 reaches nine of the ten** — byte count, total lines, executable
code lines, `#:` lines, docstring lines, plain `#` lines, blank lines, prose
total and prose/code ratio are all literally computed from the size of this
file. **It does not reach suite wall-clock**, which is a duration and not a
size. **Clause 2 catches that tenth.** Together they decide every member the
enumeration omitted.

**But clause 2 is ambiguous, and I drove the ambiguity.** Adding ONE prose
line to the file and recomputing:

| member | unedited | +1 prose line | moved? |
|---|---|---|---|
| byte count | 376,395 | 376,451 | **YES** |
| total line count | 6,004 | 6,005 | **YES** |
| `#:` comment line count | 1,982 | 1,983 | **YES** |
| prose total | 3,738 | 3,739 | **YES** |
| prose/code ratio | 1.7699 | 1.7704 | **YES** |
| suite wall-clock | 4.34 s | 4.22 s | **YES** (and it moves with no edit at all — 0.19 s of noise) |
| executable code line count | 2,112 | 2,112 | **no** |
| docstring line count | 1,560 | 1,560 | **no** |
| plain `#` line count | 196 | 196 | **no** |
| blank line count | 154 | 154 | **no** |

**Read per-edit, clause 2 decides only 6 of 10.** Read existentially — *there
exists an edit to this file that changes it* — it decides all ten, and that is
plainly the reading intended. Worth one word in the file if it is ever
restated.

**AND IT DOES NOT OVER-REACH, which is the harder half.** The three numbers in
this file that ARE information about the subject were **all unmoved** by the
same edit: the over-refusal `len(seen)`/`plain` report, `swept('.')` (the
index size the F31 pair grades against), and the suite's own row count. **The
predicate spares exactly what it should.** Its `want=` at the `swept` site is
computed by `swept(arg)` in the same run — a reading, correctly never typed.

---

## CHARGE FOUR · THE COUNT NOBODY TOOK — IT IS 66

`flat_prose` strips `#:` markers, strips `*` and backticks, collapses
whitespace and lowercases. **It does not remove quote characters**, so a
sentence written across a Python implicit string concatenation reads
`…at ' 'd66e69b5…` and is invisible to it. Counted, on the shipped artifact:

| | CURE `583f611d` | BASELINE `20a4098d` | HEAD `d66e69b5` |
|---|---|---|---|
| implicit-concatenation boundaries (adjacent STRING tokens) | **145** | 145 | 143 |
| of those, inside a `say(...)` call | **68** | 68 | 66 |
| of those, MID-SENTENCE (prose reads across) | **67** | 67 | 65 |
| **whose joined phrase is NOT findable in `flat_prose`** | **66** | **66** | **64** |

**SIXTY-SIX existing graded claims in shipped rows sit across a boundary where
this instrument's silence and its absence are indistinguishable.** Verified
end-to-end by hand at lines 3805–3806, not inferred:

```
'F43/H2 · …so the harness really does grade under a NEUTERED '
'global config, not the machine\'s',
   joined probe : "ally does grade under a neutered global config, not the machine's"
   in flat_prose: False
```

**THE RULING: a disclosed ceiling with a live and now-quantified blast radius,
not a live hole in a shipped row.** Two things separate them and both are
driven. **First, no shipped row currently depends on reading across a
boundary** — the F57 row's two `laws` live in `#:` prose and `flat_prose`
finds them **4 and 3 times**, so every row is green for the right reason.
**Second, this round added NONE of the 66** (66 → 66); round thirteen added
two (64 → 66). The maker reflowed its own sentence into a single literal
rather than shipping a sixty-seventh, which is the behaviour the disclosure is
supposed to produce.

**F71 · MINOR (STRUCTURAL, disclosed and now counted).** The maker was right to
disclose rather than cure — the cure changes `flat_prose`, which several rows
grade — and right that it is outside this charge. **The number it declined to
take is 66, and 66 is large enough that this belongs in `fix_plan.md` by name
rather than in a record's footnote.** It is F57's own convicted species one
level out, inside the instrument that detects the species.

---

## CHARGE FIVE · GROWTH, AND WHETHER THE TRADE WAS RIGHT

### My own splitter — `ast`, docstring-first, trailing comments as code

Written by this hand and reconciled against BOTH prior columns before it was
trusted: **it reproduces door thirteen's `d66e69b5` column on all five classes
first try**, and every cell of the maker's.

| | `d66e69b5` HEAD | `20a4098d` input | `583f611d` CURE | Δ |
|---|---|---|---|---|
| executable code | 2,107 | 2,111 | **2,112** | **+1** |
| `#:` comment | 1,986 | 1,983 | **1,982** | **−1** |
| docstring | 1,561 | 1,561 | **1,560** | **−1** |
| plain `#` | 196 | 196 | 196 | 0 |
| blank | 154 | 154 | 154 | 0 |
| **total lines** | 6,004 | 6,005 | **6,004** | **−1 · FALLS** |
| **PROSE (3 classes)** | 3,743 | 3,740 | **3,738** | **−2 · FALLS** |
| ratio prose/code | 1.7765 | 1.7717 | **1.7699** | FALLS |
| prose share | 62.34% | 62.28% | **62.26%** | FALLS |
| bytes | 376,224 | 376,375 | **376,395** | **+20 · RISES** |

**Every figure the maker published is exact.**

### The diff — 17 out / 16 in / 6 hunks at `-U0`, and it reproduces

Identical under `git diff --no-index -U0`, `--histogram`, `--minimal`,
`--patience` and BSD `diff -U0`: **6 hunks, 17 out, 16 in, net −1.** Unlike
round thirteen's figures, which door thirteen had to correct at F66, **this
round's diff reproduces under every convention I tried.** The `+1` of code is
one hunk, `@@ -4791,0 +4790 @@`, a pure insertion of the restored line
`dns[:] = [x for x in dns if x not in SKIP_DIRS]`.

### THE RULING ON THE TRADE: IT WAS RIGHT

**The +20 bytes buy the exemption regex, and I proved the regex load-bearing
before ruling on its price** — it is the difference between a RED and a GREEN
on a correctly-attributed disclosure, driven at one shared anchor on both
shas. A round that adds an assertion and still lands one line and two prose
lines smaller has not gamed anything. The regex line is 142 characters, the
fourth longest in a file whose longest is 228 and which carries 245 lines over
79 — **no convention is broken**, and I say so here so it is not re-raised.

**The prose fell mostly by deleting a promise F68 proved false**, which is a
cure and not a concession: *"A door checks growth against these figures
without the predecessor artifact. A baseline in a scratchpad does not survive
a session; a sha here does"* is gone, replaced by the true mechanism. **That
is F68's target, cured by the round that corrected F68's headline.**

### F70 · MINOR — A CORRECT DISCLOSURE WENT OUT IN THE SAME HUNK, UNNAMED

The same hunk also deleted *"round nine's* nothing estimated in it *stays
WITHDRAWN as unconfirmable because its artifact was searched for and not
found."* Driven: `nothing estimated` **1 → 0**, `WITHDRAWN` **2 → 1** in the
artifact.

The maker's record says *"The historical figures are NOT deleted"* and lists
four sealed-record debts; **this deletion is in none of them.** It is part of
the −2 prose the round books as its headline, and the campaign's own standing
ruling is against buying the number that way.

**What keeps it MINOR, and I checked before grading it:** the withdrawal
survives in **three sealed records** — `maker-…-ten`, `door-…-ten` and
`door-…-eight` — and the file's own convention, in the very sentence deleted
beside it, was that *"earlier shas are in the door records."* **Nothing
durable was lost.** What is owed is the accounting, not the text: **a round
that deletes a correct disclosure should name it even when the deletion is
right.**

---

## THE INSTRUMENTS, RE-RUN ON THE MAKER'S OWN CHANGES

**The nine new claims reproduce cell for cell**, raw against flat, by my own
call into the shipped `flat_prose`:

| new claim | raw | flat |
|---|---|---|
| *"and `SKIP_DIRS` stays — deleting it was tried and reverted at"* | **0** | **1** |
| *"every sha named here was hashed against every blob in this repository"* | **0** | **1** |
| *"the ones that resolve are the ones naming a committed file"* | **0** | **1** |
| *"a sha survives; the object survives if it was committed, not if it was named"* | **0** | **1** |
| *"the growth baseline is a sha recorded here, which saves the figures and not the artifact"* | **0** | **1** |
| *"a `--self-test` total may not be spelled here without a sha"* | **0** | **1** |
| *"of the eight at `d66e69b5…` four were stale and four merely unattributed"* | **0** | **1** |
| *"+2-3% a run to see what the index drops"* | 1 | 1 |
| *"under ROOT less SKIP_DIRS"* | 1 | 1 |

**Seven of nine are invisible to a raw search and found through the wraps** —
including the seventh, which the maker reflowed after its probe caught it.
**The `+2-3%` carries its sha**: `20a4098d…` sits immediately before it in the
same sentence.

**The maker's claim that nothing in this repository runs this file's
`--self-test` is confirmed**: `git grep -l check_census -- . ':(exclude)*.md'`
returns **`crucible/check_census.py` and nothing else.**

---

## WHAT THE SEALED RECORDS OWE — NAMED, NEVER EDITED

* **`door-…-thirteen`, F68 — WRONG IN BOTH HALVES, and the corrected form is
  stronger.** *"Every sha in this file is unresolvable"*: the file names
  **eight**, not six, and **two resolve**. *"Of 1,043 figures … the number that
  can currently be returned to a retrievable artifact is ZERO"*: it is **two**.
  **Two independent errors compounded.** The *sweep* opened only the
  **340–400 KB** band — **17 of 3,081 blobs** — where `check_cites.py` at
  25,532 bytes could never have been found. The *enumeration* listed six where
  the file named eight, so `d66e69b5…` was missed **even though the same
  paragraph had already hashed that very blob and named it**. The door held
  the resolving object in its hand and did not count it as one of the file's
  own shas.
* **`door-…-thirteen`, the sweep sentence is internally contradictory.** *"This
  hand hashed every blob in the object database — 729 commits, 3,081 blobs,
  every candidate between 340 KB and 400 KB opened and sha256'd"* — 3,081 is
  the enumeration, 17 is what was opened. **A sweep claim must name which
  number is the search space.** Its `729` is `git rev-list --all --count`; the
  object database holds **1,128** commits. Both are defensible; only one was
  named.
* **`door-…-thirteen`, F68's TARGET IS CURED by this round** — the false
  promise about a sha surviving where the object does not is deleted and
  replaced by the mechanism. Worth saying beside the correction.
* **`door-…-thirteen`, F66 — ACCEPTED and re-driven.** Its correction of round
  thirteen's diff figures stands, and this round's diff (17/16/6) reproduces
  under five conventions where round thirteen's did not reproduce under any.
* **`maker-…-fourteen`** — F69 and F70 above are what this round's own record
  owes: *"which has ONE commit"* is true only on `main`, and the deleted
  round-nine withdrawal is unnamed.

---

## EVERY CLAIM I COULD NOT FULLY DERIVE

1. **My timings are this machine's**, taken while other agents' containers were
   up. Pruned 0.015–0.016 s, unpruned 0.434–0.554 s, suite 17.17–17.54 s.
   **None of the three hands' figures is CI's**, and on CI `node_modules` does
   not exist, which makes the restoration stronger there, not weaker.
2. **The blob sweep is complete for THIS repository and says nothing about any
   other.** 3,081 of 3,081 blobs, no size filter. A sha could resolve in a
   clone, a stash, another worktree, or a remote. **I queried no remote**;
   `--batch-all-objects` plus `--find-object` was my whole reachability.
3. **"Every one that does not resolve names an uncommitted intermediate state"
   rests on reading what the file SAYS each sha names** at six sites, plus one
   independent confirmation (`20a4098d…` hashes the preserved predecessor). For
   the other five I have the file's word and no object.
4. **A blob can reach the object database without a commit** — `git add` alone
   writes one. Both resolvers here are reachable from commits, checked. So the
   founder sentence is accurate for this repository; the general rule is
   "committed *or* otherwise written into the database", and **commit is the
   right remedy because it is the durable one.**
5. **I did not re-derive the 21-name path-site census** and make no claim
   about it. **I did not re-derive the membership table** (`.secrets`,
   `.npmrc`, `id_rsa`, `credentials.json`) — outside my charge; the maker's
   round adds and removes no row, which my control totals corroborate at
   190/0 on both shas.
6. **I did not re-count the residue** — door thirteen's 1,043 figures / 16
   within ±120 characters. I measured the blanking windows instead (8 windows,
   1,080 characters) and those are not the same statistic.
7. **My sabotages, reverts and insertions are mine** — S1–S3 and four anchor
   insertions — each at ONE named site, each asserted to exactly one occurrence
   before it was written, each in its own root outside the repo. **I make no
   disjointness claim about them.**
8. **The 66 counts boundaries inside `say(...)` calls.** A claim written across
   a boundary in a docstring or a `#:` comment is NOT in that number, because
   `flat_prose` joins those correctly; a claim in some other string
   construction is also not in it. **66 is the count for the shape the maker
   disclosed, not an upper bound on the instrument's blindness.**
9. **`spine-the62`** was read by `docker ps -a --format`, `Exited (255)` at
   open and at close. Nothing else about it is known to this hand.
10. **Whether any editor on this machine writes `.envrc~`** — not driven,
    **ninth record.** Dormancy unimproved.
11. **The round-nine 40-of-45 disjointness figure** stays unverified. A tenth
    hand has now not reconstructed it.
12. **The SMB share, exFAT and the bind mount** — no share and no sudo in this
    lane, **fourteenth record.** Unimproved.

---

## VERDICT

**CONFIRM. NO FATAL IS OPEN.**

Nothing asserted in the artifact is wrong. No guard behaviour is weaker than
the round claims. The floor reproduces cell for cell under my own hand, the
ban's cure is driven on both shas at one shared anchor, the prune restoration
rests on the file's own docstring plus a measured subtraction rather than on a
timing, and every published growth figure is exact.

| the round's claims | this door |
|---|---|
| **the sha mechanism** | **CONFIRMED and STRENGTHENED.** 8 of 8, both directions, with `d66e69b5` as the control that makes it about committedness rather than filenames. |
| **the prune restoration** | **CONFIRMED.** Right decision, right ground, floor undisturbed, ~2.4% on my clock. |
| **the four/four split** | **CONFIRMED** at the exact line numbers. |
| **`637 → 15,331` deleted** | **CONFIRMED.** Nothing typed replaced it; it moved again for me. |
| **the withdrawal** | **CONFIRMED.** |
| **F67's exemption** | **CONFIRMED**, and its hole built, bounded and measured — currently empty. |
| **the predicate** | **DECIDES all ten**, with both clauses and an existential reading of the second. |
| **the `flat_prose` ceiling** | **DISCLOSED CEILING, not a live hole. The count is 66; this round added none.** |
| **the byte trade** | **RIGHT.** The regex is load-bearing; the prose fell by curing F68's target. |

**Five MINOR findings, none blocking:** F69 (the "ONE commit" scope, in the
founder sentence), F70 (a correct disclosure deleted unnamed), F71 (the
66-claim `flat_prose` ceiling), F72 (the exemption's bounded, currently-empty
hole), F73 (the predicate's second clause needs an existential reading).
**All five are carriable by name; none of them stops a landing.**

### WHAT IS SAFE TO PUT IN FRONT OF THE FOUNDER

**Safe, and I re-derived every number in it:**

> *This file cites eight shas. Two of them can be returned to an object in
> this repository; six cannot. The split is not luck and it is not about
> hashing: **the two that resolve are the two that name a file which was
> committed** — `crucible/check_cites.py`, and this file's own state at
> `HEAD`. The six that do not resolve name intermediate states of this file
> that were measured, cited, and never committed. **A sha survives in the
> text; the object survives only if it was committed.** So the campaign's
> remedy is not to write more hashes — it is to **commit the artifact each
> round.** Naming a hash costs a line and returns nothing; committing the file
> costs a commit and returns everything. The historical figures should be kept
> either way, because they are the evidence.*

**Two corrections to make before it goes, both mine, both small and both
load-bearing on precision:**

1. **Say "one committed STATE," not "one commit."** `crucible/check_census.py`
   has **one distinct blob** across **two commits** (one on `main`, one on the
   branch it was squashed from). The sweep that proves the mechanism ran over
   every ref, so the sentence should carry the scope its evidence had. The
   artifact currently says *"which has ONE commit."*
2. **Say "committed" and mean it as the remedy, not as the mechanism's only
   door.** A blob also reaches the object database via `git add`. Both
   resolvers here are reachable from commits — I checked — so the sentence is
   true of this repository; and **commit is still the right prescription,
   because it is the only one that survives garbage collection.**

**Not safe to send as-is:** door thirteen's F68 sentence, *"of 1,043 figures in
this file's prose, the number that can currently be returned to a retrievable
artifact is ZERO."* It is **two**, and the record it sits in is sealed. If any
of that record has already reached the founder's desk, **the correction should
travel to the same desk**, because it changes the ask from *"your evidence is
unverifiable"* to *"your evidence is verifiable exactly where you committed
it."* That is a different question and a much better one.

---

## THE ARTIFACT AT CLOSE

`crucible/check_census.py` —
`583f611d586ab3ee282f183477223820f8708ce0cb632cda7df1cf4c2d9b0958`,
**376,395 bytes / 6,004 lines**, `--self-test` **190 pass / 0 FAIL**, exit 0,
in repo; and in an isolated control root holding only the tool,
**190 / 0 / exit 0 — identical.** **UNCHANGED at close.** Main still
`190d39e`. Twelve §22 sentinels and `sheets/` (33 files, rolled) byte-identical
at open and at close. `fix_plan.md` `84c4201c…` at open and at close. `.pyc`
207 at open and 207 at close. **Nothing in this repository was written by this
hand except this record**, and the artifact was not touched at all.
