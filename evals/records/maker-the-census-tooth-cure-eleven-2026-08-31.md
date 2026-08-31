# MAKER RECORD — THE CENSUS TOOTH, CURE ROUND ELEVEN (2026-08-31)

**The artifact:** `crucible/check_census.py`, sha
`3b8f515f73b738a8eedd9e3c012d05cebfc5cf94721c015db0a98b9b8763a684`,
**373,621 bytes, 5,960 lines**.

**Baseline it is measured against:** the round-ten sha
`507940dfeff45dae2040554c324762fdec0f8ba564c072594eebe8da0eead3af`,
356,880 bytes / 5,717 lines — **copied to disk BEFORE the first edit AND
recorded in the artifact itself**, with its five-class classification, at
`check`'s opens paragraph. A scratchpad does not survive a session; the sha and
its classification do, so a door can close this round's growth three-ended
without the artifact.

**Hygiene.** `SPINE_TEST_WORKER=109` throughout, never unset, never another
number. **`docker info` answered FIRST** (29.7.2, exit 0) and **no database was
started — this tool is pure static analysis and needed none**. `python3 -B` and
`PYTHONDONTWRITEBYTECODE=1` on every drive; **zero `.pyc` written anywhere** —
`crucible/__pycache__/` still holds only its pre-existing 2026-08-30 15:52
`check_cites` entry, and no `check_census` `.pyc` exists on this machine.
`spine-the62` re-checked at close: `Exited (255)`, **untouched** — nothing
`rm`/`stop`/`prune`d, nothing `pkill`ed. Every fixture, decoy and revert copy is
**outside the repo**, each revert root inventoried before it ran. **The real
`.env` was never opened** — it was reached by `os.stat` through the tool's own
walk and by nothing else; every secret in this record is a decoy of this hand's
own writing and every value is redacted. **All twelve §22 sentinels `test -e`'d
and sha'd at open and at close, byte-identical** — eleven files plus `sheets/`
compared file-by-file, all 33 identical. HEAD is still `9670845` at both ends.

---

## CURE (1) · FATAL F56 — THE SECOND DECLARED NAME HAD NO STEM

### The defect, reproduced end to end before anything was written

`SKIP_NAMES = {'.env', '.envrc'}` and `SKIP_STEM = 'env'` — **a set with two
members beside a scalar with one**. The un-derive repaired the MARK axis for
both names and the DOT axis for only the first.

Git fixture outside this repo carrying this repo's own two `.gitignore` env
lines verbatim (`.env`, `*.env`), five decoys of this hand's own writing, root
inventoried to **eight files**:

| | pre-cure `507940df…` | shipped `3b8f515f…` |
|---|---|---|
| `git check-ignore` on all five `.envrc` spellings | **NO ×5** | NO ×5 |
| indexed | **7** — *four of them byte-identical copies of `.envrc`* | **3** |
| `stop_reason('.envrc.bak' / '..envrc.swp' / '.#.envrc' / '.envrc.save')` | **`''` ×4** | `'a protected name in its path'` ×4 |
| `index_note` | *"1 file NOT indexed"* — **while four copies of that file sat in the index** | *"5 files NOT indexed and never opened"* |
| `--derive grep in=".envrc.bak"` | **`s`→1 `sk`→1 `sk_`→1 `sk_l`→1 `sk_liv`→1 `sk_live_A`→1 `zzzz`→0, exit 0** | **REFUSED, exit 1, every prefix** |
| …same on `..envrc.swp`, `.#.envrc`, `.envrc.save` | identical, exit 0 | REFUSED, exit 1 |
| decoy key reaching stdout | 0 | 0 |
| named on the command line | — | `UNREAD … exit 1`, 0 keys |

***A live character-by-character prefix oracle at exit 0 on four spellings —
verbatim the cell F54 and F55 were graded FATAL on.*** Post-cure the refusal is
**byte-identical for `zzzz` and for a full decoy key**: both normalised on the
needle and sha to `9d32d362…`.

### The cure — the stem is derived from the declaration

```python
SKIP_NAMES = {'.env', '.envrc'}
SKIP_STEMS = {n.lstrip('.') for n in SKIP_NAMES}
```
```python
if any(c in SKIP_NAMES
       or ('.' in c and not SKIP_STEMS.isdisjoint(c.split('.')))
       for c in parts):
```

**Is this the forbidden fork?** No, and the line is the same one my predecessor
drew. Fork (a) is a longer list of secret NAMES. This adds no name —
`SKIP_NAMES` is byte-identical to round nine's. It makes an existing rule's
second axis uniform over an existing declaration. **What it changes is that the
index is DERIVED rather than typed**, which is a repair to the extension of a
rule I already shipped, not a new statement about what a secret is. I state the
reasoning rather than assume the answer.

### THE ZERO-OCCURRENCE TEST, RUN ON MY OWN NEW RULE, REBASED ON BOTH NAMES

43 mechanical conventions enumerated by this hand (editor, patcher, file
manager, sync client, download, merge, office lock, SMB trailing space, vendor
suffix), applied to **every** member of `SKIP_NAMES`. Probed by NAME on real
empty files outside the repo; nothing opened.

| | `.env` | `.envrc` |
|---|---|---|
| pre-cure `507940df…` | **40 closed / 3 open** | **12 closed / 31 open** |
| shipped `3b8f515f…` | **40 / 3** | **40 / 3** |

**The residual three are the SAME three on each name** — `N-DESKTOP-A1B2C3`,
`N___jb_tmp___`, `N___jb_old___` — which is the point: the boundary is a
property of the RULE now, not an accident of which name a hand probed.

*(My 31 is not the door's 26. The denominators are different 43s — mine was
built without reading the door's. A count of the conventions I found is not a
count of the conventions; this file's own law, and it binds this record.)*

### THE IMPLEMENTATIONS, SCORED ON THE SHIPPED TABLE

44 names, driven through `stop_reason`:

| | wrong |
|---|---|
| **shipped** — un-derive + stems derived from the declaration | **0** |
| round ten — un-derive + one hardcoded stem (**this is F56**) | **7** |
| round nine — no un-derive, one stem (F55) | 19 |
| (A) widen the alphabet to `~ # <space>`, both stems | 4 |
| the door's literal `rstrip('~#')`, both stems | 6 |

### SPECIES TEST

| revert (isolated root, inventoried to one file) | pass | FAIL | **private** |
|---|---|---|---|
| **R1** · `SKIP_STEMS = {'env'}` (round ten's constant) | 187 | 1 | **1 — the membership row, and nothing else** |
| **R1a** · the un-derive line removed | 185 | 3 | the `F55 · .env~` walk row, the membership row, and `F50/F51 · so ONE file of nine is read` |

Control (isolated, no revert): **188 pass / 0 FAIL / exit 0**, identical to the
in-repo run.

**Confound, stated:** R1a's third row is an exact-index assertion that reddens
under any read-gate weakening — structural background, disclosed by my
predecessor and unchanged. **R1 has no confound at all: one revert, one row.**

---

## CURE (2) · THE FALSE UNIVERSAL, AND THE ACCOUNTING

### The false universal

The row read *"holds **EVERY** mechanically derived spelling of the declared
name"* over 28 names of which **27 derived from `.env` and not one from
`.envrc`**. It is now bounded by its own table (*"every derived name BELOW"*),
its counts are `len()` of the lists rather than numerals a future round must
keep in step, and — the part that matters —

***the table is GENERATED from the declaration instead of typed.***

```python
SHAPES = ['{n}', '{n}.local', '{n}.bak', '.#{n}', '{n}~', '{n}~~',
          '#{n}#', '{n} copy', '{n} 2', '{n} - copy']
held = [t.format(n=nm) for nm in sorted(SKIP_NAMES) for t in SHAPES]
```

Ten shapes × every declared name, on both sides of the table. **Driven: adding a
third name to `SKIP_NAMES` grows the row from 44 names (27 held / 17 free) to
57 (37 / 20) with 0 wrong and no hand touching the table** (`R5`, 188 pass / 0
FAIL). That is the same move as deriving `SKIP_STEMS` from `SKIP_NAMES`, one
layer out, on the instrument instead of the rule.

**What is still typed is the TAIL** — per-name spellings no shape generates
(`production.env`, `..envrc.swp`, `.envrc.orig`, …) and the secrets no spelling
reaches (`id_rsa`, `.npmrc`, `.netrc`, `.pgpass`, `credentials.json`). **A
hand-typed tail is still a hand-typed tail, and it is the part of this row F56
can recur in.** Said in the file, at the row.

### The accounting, by diff

The published `~95 out / ~165 in` was an itemization. Measured with `difflib`
against the baseline on disk:

* **pure deletions 0**
* pure insertions **134**
* replace hunks **70 lines out / 179 in**
* **GROSS: 70 out, 313 in, net +243**

The substantive claim survives and survives more strongly than it was made:
nothing was simply cut, everything replaced was rewritten in place. **My own
gross churn is published as a diff, not an itemization, and my growth ledger is
below with the number it actually is.**

---

## CURE (3) · M20 AND M21

### M20 — the boundary was correctly LOCATED and incorrectly DERIVED

The published sentence — *"Stripping at `-` would hold `.env-local`"* — does not
reproduce. Driven:

```
'.env-local'.strip('~#-')     -> '.env-local'      (unchanged)
'.env-local'.split('-', 1)[0] -> '.env'            (held)
```

`str.strip` removes only from the ENDS and neither end of that name is a dash. A
door that took the file at its word would get **neither the benefit nor the
collision**. All four cells, driven on the shipped rule:

| | shipped | `+strip('-')` | `+split('-')` | `+split('_')` |
|---|---|---|---|---|
| `.env-DESKTOP-A1B2C3` *(the benefit)* | open | open | **HELD** | open |
| `.env-local` *(declared non-member)* | open | open | **HELD** | open |
| `.envrc-local` *(now declared too)* | open | open | **HELD** | open |
| `.env___jb_tmp___` *(the benefit)* | open | open | open | **HELD** |
| `.env_notes.md` *(the analogy)* | open | open | open | **HELD** |

The file now names the SPLIT as the mechanism. **The boundary is graded, not
argued**: `.env-local` and `.envrc-local` are both in the row's free list, so
splitting at `-` reddens the membership row.

### M21 — the direction disclosure was two claims, and one is already graded

* **(1) THE VOCABULARY CLAIM** (*`SKIP_DIRS` misses 27 of 27*) genuinely cannot
  redden a row. A miss is not wrong, it is slower.
* **(2) THE DIRECTION CLAIM** (*an unpruned file lands in `files scanned S of
  N`, any finding printing its path*) **is already asserted by five rows**, now
  cited in the file: `F31 · a DIRECTORY sweeps the indexed files under it`,
  `F31 · …and '.' is the ROOT`, `F44 · the same file named TWICE is swept ONCE`,
  `F50 · a symlink OUT of the tree does not inflate the denominator`, `L1 · a
  clean 'unread 0' never stands alone over an index that dropped a file`.

So *"there is no revert that can redden a row for it"* was **false as written
and true only of (1)**, and the round that wrote it owned less coverage than it
had.

**And `F31`'s `want=>1 file swept` is strengthened rather than excused.** Both
rows now assert an equality against the tool's own index filtered to the
argument, computed in the same run:

```
F31 · a DIRECTORY sweeps the indexed files under it — EXACTLY them
        want=10 files swept, the index under that argument   got=[210, 10]
F31 · …and `.` is the ROOT                want=622 …          got=[2391, 622]
```

**SPECIES TEST — R3**, a revert that drops ONE file from a directory expansion,
in a six-file isolated root: **185 pass / 3 FAIL** — both `F31` rows redden
(`want=5 got=4`, `want=6 got=5`) **where the old `>1` assertion would have
passed on both**. Third FAIL is `F44 · a DIRECTORY plus a file under it sweeps
it once` — a genuine confound, named. Control at the same shape: 188 / 0.

**A second thing it bought, unasked:** the equality holds at 1 as well as at
622, so **the two rows are location-independent now and the isolated control
went from `185 pass / 2 FAIL` to `188 / 0`** — identical to the in-repo run. The
inherited "two F31 location artefacts" confound that three doors have had to
carry is gone.

**What it still does not catch, said in the file:** both sides of the equality
move together if the INDEX shrinks. It grades argument handling against the
index, never the index against the disk, and no row here claims otherwise.

---

## CURE (4) · THE STEM REFUSES ORDINARY SOURCE FILES — PRICED, AND THE NARROWING DECLINED BY DRIVE

Walking **401,886 real path components / 104,904 distinct names** across
`~/Work`, `/usr/share`, `/opt/homebrew` and `/Applications` — names only,
nothing opened:

* **The second stem adds ZERO.** `envrc` refuses nothing `env` did not.
* The rule refuses **16 distinct components / 14 case-folded / 135 occurrences**.
* Two of the fourteen are dotenv spellings (`.env`, `.env.example`).
* ***The other TWELVE are ordinary source files, 128 occurrences, and all twelve
  are named in the file***: `env.h`, `env.cc`, `env.js`, `env.mjs`,
  `env.js.map`, `env.d.ts`, `env.d.mts`, `env.d.ts.map`, `env.d4lgay0q.js`,
  `env.rb`, `env.rbi`, `env.1` — a C header, the Vite/Next environment-typing
  modules (37 `env.mjs` alone), Ruby, and a man page.
* **117 are pruned under `node_modules`; ELEVEN ARE NOT** — `env.1` ×2 under
  `/usr/share/man` and `/opt/homebrew`, `env.rb` ×7 and `env.rbi` ×2 under
  Homebrew's own Ruby. **So the door's *"the cost is 0 because all of them land
  under `node_modules`"* is false off this repo**, and zero only on it.

**THE NARROWING WAS BUILT AND PRICED AND IS NOT TAKEN.** Requiring a LEADING DOT
gives back all fourteen and refuses two — and it **OPENS `production.env`**, a
member of the shipped table and the `<mode>.env` spelling F54 was graded on.

**SPECIES TEST — R4**, the narrowing applied: **183 pass / 5 FAIL.** It reddens
the membership row, `F52 · PROD.ENV is stopped where prod.env is`, `F53 ·
envs2/staging is UNREAD at exit 1` (the `prod.env/` decoy that reaches the stem
arm ALONE) and two exact-index rows. ***Twelve unread source files against one
re-opened FATAL cell is the trade, it is driven rather than argued, and the file
takes the hammer out loud for the fourth time.***

*(A correction to the charge: the door's own list is twelve ordinary names, not
thirteen — 12 case-folded, 14 if `ENV.rb` and `ENV.rbi` are counted as distinct
components. I measured both and publish both with the rule.)*

---

## CURE (5) · F57 — THE PROBE COULD NOT SEE ITS OWN SUBJECT

Round nine refused a round for *a name is declared or it is guessed* occurring
**zero times**. Round ten wrote it in — and on the sha that carried it, a
literal `grep -c -i` **still returned 0**, because the sentence is wrapped
across two `#:` lines. Round nine's own probe would report it absent.
***A check whose silence and whose success are indistinguishable, inside the
instrument that detects that species.***

**The prose was not the fix. The probe was.** `flat_prose(src)` is module-level
so a door can point it at a file of its own choosing:

```python
return re.sub(r'\s+', ' ', re.sub(r'(?m)^[ \t]*#:?', ' ', src)).lower()
```

**ITS DIRECTION, WHICH IS WHY THIS SHAPE AND NOT A LOOSER GREP.** Collapsing
whitespace joins lines this file never joined, so it can find a phrase no single
line contains: **it fails toward FINDING where a raw `grep` fails toward
MISSING**. A ZERO here means ABSENT and nothing else, where a raw zero means
*absent or merely wrapped* — and a zero is the only half a zero-occurrence test
needs. Its ONE is the weak half, and the file already says a positive claim
about a name must be a membership row driven through the rule.

**SPECIES TEST — R2**, `flat_prose` reverted to a raw read: **187 pass / 1 FAIL,
private to the F57 row.**

**CONFOUND, STATED IN THE FILE RATHER THAN BURIED:** the row's own `laws` list
spells the twin UNWRAPPED, so a raw `grep` no longer returns 0 for it and the
presence half can no longer redden alone — **writing the probe changed the thing
the probe measures**. What reddens is the third conjunct, on a constructed
fixture (the twin wrapped exactly as the file wraps it), which is stable under a
future round unwrapping the sentence.

**And I ran the probe on my own vocabulary.** One term came back **0 in both raw
and flat**: *"a word count is satisfied by writing the word"* — the file spells
it differently in two places. That is `flat_prose`'s own published limit (it
closes the WRAP, not the SPELLING) firing on the round that shipped it, found by
running it.

---

## THE MINORS

| MINOR | disposition |
|---|---|
| `rstrip('~#')` is 3 wrong of 28, not 2 | **Corrected in the file, and re-derived on the doubled table at 6** — the space family has three members on each declared name, not two. The published `2` is named as wrong, in place. |
| the 24-vs-28 denominators | **Retired structurally.** The row's `want=` is `f'0 wrong of {len(held) + len(free)}'`; a generated table cannot be spelled two ways. |
| `617` occurs 5 times by plain grep, not 4 | **The rule is published — `grep -o '\b617\b' \| wc -l` — and the count is deliberately NOT written**, because writing the paragraph moved it. The false universal *"quoted here and NOWHERE ELSE IN THIS FILE"* is gone; **and the duplicate telling in `check`'s ledger docstring is DELETED rather than re-stamped**, by this file's own `_CNT` finding. Plain grep on the shipped sha: **4**. |
| the `shutil` range excludes its own import site | **Nothing to fix in the artifact** — the file says *"`shutil`'s five are ALL inside `self_test`"*, which is exact; the bad range was a record-level claim. Re-derived: five sites at 3582 (`import shutil`), 3808, 4126, 4197, 5343, all inside `self_test`. `pathlib` is 0 sites of any kind. |
| SMB / exFAT / bind mount, sixth record | **The cell is not in the artifact at all** — `grep -i` for `smb`, `exfat`, `bind mount` returns 0 sites on both shas. Six records have carried a disposition about a paragraph the file does not contain. The trailing-space spelling `.env ` is closed on both declared names (in the 43-convention sweep); the share and the bind mount are still undriven — no share and no sudo in this lane. |

---

## THE NUMBERS, EACH WITH ITS RULE AND ITS SHA

All on `3b8f515f…` unless the baseline is named.

* **`--self-test` in the repo: 188 pass, 0 FAIL, `self-test: ALL PASS`, exit 0**
  (was 187/0). **Isolated control: 188 / 0 / exit 0** (was 185 / 2) — and the
  difference is cure (3), not a hidden row.
* **Path-site census**, re-derived from the file's own published rule (AST,
  excluding every node inside the single `FunctionDef` named `self_test`):
  **57 sites, 21 names** — was **56 / 20**, and **my implementation reproduces
  the baseline's published table to the digit, every per-name count**. join 7 ·
  os.sep 6 · relpath 5 · endswith 5 · stat 4 · replace 4 · fnmatch 3 ·
  realpath 3 · split 3 · abspath 2 · dirname 2 · exists 2 · islink 2 · walk 2 ·
  isdir 1 · isfile 1 · **lstrip 1** · normpath 1 · pardir 1 · rstrip 1 ·
  startswith 1. **The one new site is F56's own cure** — `n.lstrip('.')` carries
  a separator literal the rule counts. *Deriving a constant from another
  constant is a path site, and the census says so rather than being told the
  cure added none.* `os.path.*` subset **26**, unmoved.
* **Compare survey**, same published rule: per NODE **283**, per OP **285**,
  **98 outside `self_test`** — was 277 / 279 / **99**. **The outside count FELL
  by one and that fall is the cure**: `SKIP_STEM in c.split('.')` was a
  `Compare`; `not SKIP_STEMS.isdisjoint(...)` is a method call. Group (a) is
  **SEVEN** now, not eight, and the file says why.
* **Cost on the live tree, three ways:** shipped index **622**; with the stem
  hardcoded singular **622**; **symmetric difference EMPTY**; `index_note`
  **byte-identical**.
* **`test_fictional_register`: `Ran 7 tests … OK`**, on the edited artifact and
  on this record before it was finished.

---

## GROWTH ACCOUNTING — BASELINE NAMED, RECORDED IN THE FILE, AND NOT DRESSED UP

Classifier: `ast`, docstring-first, trailing comments count as code — the rule
two doors have published. **It reproduces the baseline's five classes exactly**,
which is what makes the deltas trustworthy.

| class | baseline `507940df…` | shipped `3b8f515f…` | delta |
|---|---|---|---|
| executable code | 2,049 | **2,079** | **+30** |
| `#:` comment | 1,813 | 1,975 | +162 |
| docstring | 1,507 | 1,556 | +49 |
| plain `#` | 196 | 196 | 0 |
| blank | 152 | 154 | +2 |
| **total** | 5,717 | **5,960** | **+243** |
| **prose (3 classes)** | 3,516 | **3,727** | **+211** |
| ratio prose/code | 1.7160 | **1.7927** | **RISES** |
| prose share by line | 61.50% | **62.53%** | RISES |

**I did not hit +2 and I am not going to dress up +211 as earned by silence.
Here is the ledger, both directions, and the bad news first: the marginal ratio
is 7.0 : 1 against a standing 1.72 : 1, and this is the first round in three
where the file's ratio and prose share both RISE.** That is the honest number.

**What went in.** Five cures were charged and every one of them required a
disclosure with figures in it: F56's red-first drive and *what a declared name
BUYS* (nowhere in 5,717 lines before this round, and the whole of the finding);
M20's four driven cells; M21's five cited rows and what the new equality does
not catch; cure (4)'s twelve named source files with their occurrence counts and
the priced narrowing; F57's direction argument. **The largest single block is
cure (4)'s, and it exists because the charge said *name them all, or narrow the
rule* — naming twelve files with their counts is prose by construction.**

**What came out, and it is thin — 70 lines gross, 0 pure deletions.** The one
genuine cut is `check`'s ledger docstring re-telling the index absolute and its
three-day drift, **deleted rather than re-stamped** by this file's own `_CNT`
finding (*a figure written twice is how the 8.1s survived*) — and that duplicate
was itself what made the *"nowhere else in this file"* claim false, so the cut
and the minor are the same act. Everything else out was rewritten in place.

**And I trimmed my own additions before shipping rather than after being told
to**: 48 lines cut from the first draft of my five blocks (the `flat_prose`
docstring, the F57 row comment, the F56 constant block, the M20/cost block, M21
and the F31 comment), each re-read against the block that carries the same claim
elsewhere. **The generated table is the one place the cure made the file
SMALLER**: fourteen typed strings replaced by a comprehension that a third
declared name enters for free.

**If a door rules +211 unearned, the honest remedy is not to delete a
disclosure — it is that cure (4)'s twelve-name list belongs in a record and a
pointer belongs in the file. I chose the file because a criterion that lives in
a report cannot convict the next round, and I say so knowing it is the most
expensive line in this ledger.**

---

## EVERY CLAIM I COULD NOT FULLY DERIVE

1. **I did not confirm `617` was right when it was stamped** and did not try.
   The tree reads **622** today with my own record in it. What re-derives is the
   invariant, and it re-derives three ways.
2. **My 43 conventions are mine and are not exhaustive.** The door read 26 open
   on `.envrc` where I read 31; the denominators are different 43s, both built
   independently, and I make no claim that either is the set of conventions.
   *A count of the faces I found is not a count of the faces.*
3. **My over-refusal walk is a walk of this machine.** 104,904 distinct names is
   a property of these four roots on this laptop today. The *direction* of the
   claim (safe, loud, named in `index_note`) is structural; **the twelve names
   are not** — another machine has other `env.*` files, and a machine with a
   `.envrc` in it would move the cost figure that reads zero here.
4. **I did not drive the SMB share or the bind mount** — no share and no sudo in
   this lane, seventh record. What I did instead is establish that the cell is
   **not in the artifact at all**, which is a smaller and checkable claim.
5. **I did not confirm any editor on this machine writes `.envrc~`.** The
   dormancy is one `direnv` user deep and `find` for `.envrc*` on the live tree
   returns nothing; the phrase *"one editor-save deep"* is read from knowledge,
   not from a config in this tree. Same as my two predecessors, not improved on.
6. **The generated table's TAIL is still typed**, so the defect I diagnosed is
   still present in the instrument that proves my cure — see the founder answer.
   I state this rather than let the word "generated" carry more than it holds.
7. **My reverts are mine.** R1, R1a, R2, R3, R4, R5, all defined by this hand,
   all published above with their rows. **I make no disjointness claim**, and
   the round-nine 40-of-45 figure stays unverified rather than refuted — a third
   hand has now not reconstructed it.
8. **I am not claiming there is no thirteenth face.** I probed 43 conventions ×
   every declared name, closed 40 on each, named 3 open on each with the reason,
   and drove the walk, the ledger and the oracle on all four spellings the door
   found. That is a bound on the conventions I enumerated, not on the class.

---

## THE QUESTION FOR THE FOUNDER — WHY A NAME RULE KEEPS LOSING THIS CELL, AND WHETHER F56 STRENGTHENS MY PREDECESSOR'S POSITION

**It weakens it. I am the one who inherits that position and I am saying it
weakens.**

My predecessor's conclusion was *"the fork is not printing policy or not, it is
what may be ADMITTED"* — and it was right about F54 and F55, which were failures
of REACH: the rule did not cover enough spellings, and the answer was a
different admission policy (a shape declaration beat a longer list, and neither
closes the class).

**F56 is not a failure of reach, and that is the structural finding.** The shape
declaration was already in the file. It was already correct. It was already
proved by a driven table. **No improvement to the admission POLICY would have
prevented F56** — a longer list would not have, and a content test would only
have prevented it by replacing the mechanism. What lost was smaller and more
mechanical:

> ***`SKIP_NAMES` was a SET and `SKIP_STEM` was a SCALAR. A name rule has more
> than one axis, every axis is a separate mapping from the declaration, and each
> one is an independent chance to be short. The number of ways to be wrong is
> (axes × declared names) — and only the diagonal ever gets tested, because a
> maker probes the name it was last convicted on.***

That is the structural reason, and it is founder-actionable in one sentence:
**the DECLARATION is the only thing a hand may write, and every index and every
proof must be derived from it in code.** This round did that twice —
`SKIP_STEMS` is derived from `SKIP_NAMES`, and the membership table is generated
by crossing the shapes with the declaration. **Driven: a third declared name
enters the rule on both axes and enters the proof on both sides, 44 names → 57,
0 wrong, no hand touching either.**

**And here is where it weakens my own position, not only my predecessor's.** The
generated table has a hand-typed TAIL — `production.env`, `..envrc.swp`,
`.envrc.orig`, the five unreachable secrets. Those are exactly the rows a hand
typed because a hand thought of them. **If a fourth name is declared tomorrow,
the code holds it on both axes and my tail does not probe it at all.** The
defect I just diagnosed is still living in the instrument I built to prove I
fixed it, one size smaller. I did not close it, I shrank it, and I would rather
say that than let "generated" do work it has not earned.

**So the desk gets a sharper fork than it had.** Not *"declare more names"*, not
*"declare what a declared name buys"* — that is written down now — but:

> ***Is a hand allowed to write anything about a secret except the
> declaration itself?*** Every round of this campaign that has lost, has lost on
> a hand-maintained mapping BESIDE a declaration: a list beside a walk (F19), a
> name beside an inode (F50/F51), a spelling beside a filesystem (F52), a suffix
> beside a convention (F54), a literal beside a mark (F55), **a scalar beside a
> set (F56)**. The admission question is still the founder's and it is still
> open. But it is no longer the thing that decided the last FATAL, and a founder
> who resolves it tomorrow will find this cell can still lose.
