# MAKER RECORD — THE CENSUS TOOTH, CURE ROUND TWELVE (2026-08-31)

**The artifact:** `crucible/check_census.py`, sha
`d66e69b5d8b195f45fd9db99d79ebfd62c41bc0fe53d231d57a23133ca8342dc`,
**376,224 bytes, 6,004 lines**.

**Baseline it is measured against:** round eleven's shipped sha
`3b8f515f73b738a8eedd9e3c012d05cebfc5cf94721c015db0a98b9b8763a684`,
373,621 bytes / 5,960 lines — **copied to TWO places outside the repo before
the first edit** (`~/Downloads/o1a-round12-baseline/`, and the scratchpad,
because a scratchpad does not survive) **and recorded in the artifact itself**
with its five-class classification. My classifier reproduces that baseline's
five classes to the digit, which is what makes the deltas below trustworthy.

**Hygiene.** `SPINE_TEST_WORKER=111` throughout, never unset, never another
number. **`docker info` answered FIRST** — exit 0, client 29.7.2 — and **no
database was started; this tool is pure static analysis and needed none.**
`python3 -B` and `PYTHONDONTWRITEBYTECODE=1` on every drive, every run captured
whole to a file, no compound `&` chains. **Zero `.pyc` written anywhere** —
`crucible/__pycache__/` still holds only its pre-existing 2026-08-30 15:52
`check_cites` entry and no `check_census` `.pyc` exists on this machine.
`spine-the62` re-checked at close: `Exited (255)`, **untouched** — nothing
`rm`/`stop`/`prune`d, nothing `pkill`ed. **Every fixture, decoy and revert root
is OUTSIDE the repo** (`~/Downloads/o1a-round12-fx/`), each inventoried before
it ran. **The real `.env`/`.envrc` were never opened** — the four-root walk of
CURE (3) reads NAMES only and `stop_reason`'s name arm returns before any
`os.stat`; every secret named here is a decoy or a public convention string.
**All twelve §22 sentinels `test -e`'d and sha'd at open AND at close** — 45
manifest lines, `sheets/` file-by-file (33 paths) — **byte-identical**. HEAD
`9670845` at both ends. `test_fictional_register`: **`Ran 7 tests … OK`** on
the edited artifact and on this record.

---

## THE HEADLINE, STATED FIRST BECAUSE IT IS THE ONE THING I DID NOT MEET

**The standard was NET PROSE MUST FALL. It did not. Prose rose 3,727 → 3,743,
`+16`.** The ratio and the share both FELL (1.7927 → 1.7765; 62.53% → 62.34%),
gross churn out was **106 lines against last round's 70**, and the marginal
ratio on the delta is **0.57 : 1** against last round's 7.0 : 1 — but the
absolute did not fall and I am not going to call `+16` a deletion. What I cut,
what I declined to cut and why, is the last section.

---

## CURE (1) · SEVERE F58 — THE CONFESSION WAS FALSE ON BOTH HALVES

My predecessor published: *"a fourth declared name would be held by the code on
both axes and probed by my proof on neither."* **Both halves fail, in opposite
directions, and I reproduced both before writing a line.**

### (a) NOT held by the code — and it is the whole PREFIX class

Ten shapes × each declared name, real empty files outside the repo, driven
through `stop_reason` on the SHIPPED artifact:

| declared name | held | OPEN |
|---|---|---|
| `.env` · `.envrc` · `.secrets` *(dotted, no internal dot)* | **10/10** | — |
| **`id_rsa`** *(no leading dot)* | **9/10** | **`.#id_rsa`** |
| `credentials.json` *(internal dot)* | 7/10 | `….local`, `….bak`, `.#…` |

**And the mechanism is exact, structural, and larger than one shape.** Probing
seven PREFIX conventions and six SUFFIX conventions against each declared name:

| declared name | PREFIX closed | SUFFIX closed |
|---|---|---|
| `.env` · `.envrc` · `.secrets` | **7/7** | 6/6 |
| **`id_rsa`** | **1/7** | 6/6 |
| `credentials.json` | 1/7 | 3/6 |

***A declared name's OWN LEADING DOT is what rescues every prefix.*** Driven
with no filesystem at all: `'.#.env'.split('.')` is `['', '#', 'env']` — the
stem survives any prefix, because the prefix cannot remove the name's own dot.
`'.#id_rsa'.split('.')` is `['', '#id_rsa']` — and nothing rescues it:
`strip('~#')` cuts only at the ENDS, `split(' ', 1)[0]` takes the text BEFORE
the space (`' id_rsa'` → `''`). **The only prefixes left closed on a dot-less
name are those spelled entirely from the mark alphabet `~#`** — `#id_rsa`
closes, `~$id_rsa` does not, because the `$` blocks the strip.

### (b) The proof DOES probe them, on BOTH axes

Isolated root outside the repo, `SKIP_NAMES` extended to four names: the
generated table **rebases 44 → 70 (47 held / 23 free) with no hand touching
it** and goes **187 pass / 1 FAIL, `got=4 wrong: ['.#id_rsa', 'id_rsa',
'id_rsa~', 'id_rsa']`.** The four decompose exactly: **one** is the held side's
prefix hole (F58), **two** are the generated free rule colliding with the
declaration (F59), **one** is the typed tail's own `id_rsa`. *The derived half
breaks first and breaks twice; the tail breaks once.*

### The fix in the artifact

The paragraph headed **"THE DERIVATION'S OWN LIMIT"** named the internal-dot
case and missed this one; the sentence beside it read *"a THIRD declared name
inherits both axes and cannot silently buy less than the first"*, which is
false. **Both are gone.** In their place, at `SKIP_NAMES` — the site where a
hand adds a name — is the leading-dot mechanism with its two `split('.')`
derivations, the driven 1-of-7-against-7-of-7, and the three preconditions
below. **I did not write the confession's history into the file.** That is
this record's job, and putting it in the artifact is how the last round bought
+211.

---

## CURE (2) · MODERATE F59 — THE THREE PRECONDITIONS, PUBLISHED AT THE DECLARATION

`free += [nm.lstrip('.'), nm.lstrip('.') + '~', nm + '-local']` — for a
dot-less name `nm.lstrip('.') == nm`, so **the generated FREE list asserts the
declared name is unprotected while the generated HELD list asserts it is**.
Same string, same run, in the derived half my predecessor offered as the fix.

Driven, one third declared name at a time, each in its own isolated root:

| third name | self-test | wrong |
|---|---|---|
| `.secrets` *(dotted, no internal dot, not in the tail)* | **189 / 0** | 0 |
| `.npmrc` *(dotted, IN the tail)* | 188 / 1 | 1 |
| `id_rsa` *(dot-less)* | 188 / 1 | 4 |
| `credentials.json` *(internal dot)* | 188 / 1 | 6 |

***A name enters the rule AND the table cleanly IFF it (i) begins with a dot,
(ii) has no internal dot, (iii) is not one of the five secrets the table names
unreachable. One choice in four passes.*** Those three sentences are now at
`SKIP_NAMES`, seven lines above the set literal.

**I did NOT patch the collision, and that is a decision, not an omission.** It
reddens — loudly, on the row, with the offending strings in `got=` — so its
direction is safe; patching it would take `id_rsa` from 4 wrong to 1 wrong and
make the table pass more quietly while the REAL hole (`.#id_rsa`, the prefix
class in the RULE) stayed open. **A loud table that names the collision is a
better instrument than a quiet one that hides it behind precondition (i).** The
charge said publish the preconditions; it did not say patch the guard, and the
artifact says this in one clause rather than three.

---

## CURE (3) · THE TWELVE-NAME LIST IS A ROW — THE ROUND'S POINT

**Deleted: 25 lines of `#:` prose naming twelve `env.*` source files with their
occurrence counts.** In its place at `stop_reason`, **7 lines** that keep the
two claims which do not move (the over-refusal is real; the leading-dot
narrowing was priced and declined) and point at the row. In `self_test`, **a
`say(...)` that walks `ROOT` by NAME, applies the shipped rule, and reports the
refused set and its counts as `got=`, recomputed every run.**

```
pass  the stem arm refuses ORDINARY SOURCE FILES, and that cost is MEASURED
      every run rather than typed — the twelve names that stood at
      `stop_reason` were a REMEMBERED number and one of them rotted in a day
      want=the over-refusal is the DOT-COMPONENT test — `env.<ext>` and
           `.env.<mode>` refused, `envs.<ext>` and `notenv.<ext>` not
      got={'env.h': True, 'env.rb': True, 'envs.h': False, 'notenv.h': False,
           '.env.example': True} · under ROOT: 1 distinct names refused,
           of which 0 ordinary source files []
```

**THE TWIN QUESTION, ANSWERED IN THE ROW'S OWN SHAPE.** A count over a live
tree cannot be a `want=` without becoming the remembered number again — so
**what reddens is the SHAPE and what is reported is the COUNT**, and the row
says so in the file rather than letting a reader assume the live half is
asserted. The shape is a five-cell fixture built in the same run, so **the
leading-dot narrowing reddens it and so does any widening that reaches
`envs.h`.** The row costs 0.02s and 629 files on this tree; a full `ROOT` walk
was already `self_test`'s existing exposure through `repo_files`.

**And the number it replaces was wrong.** Walking `~/Work`, `/usr/share`,
`/opt/homebrew`, `/Applications` — 358,042 file names, names only, nothing
opened — the rule refuses **16 components / 14 case-folded / 135 occurrences**
(reproducing the artifact's totals exactly) of which **`env.mjs` is 36, not
37**. The sixteen per-name counts sum to **exactly 135**, so 37 would have made
136: *the figure contradicted the total three lines above it.* 117 under
`node_modules`, 18 not — balancing the door's decomposition to the unit.

**SPECIES TEST.** Isolated root, the leading-dot narrowing applied: **183 pass
/ 6 FAIL.** The new row reddens, and the other five are **exactly** the set the
door's own `R4` found — `F52 · PROD.ENV`, the membership row, both `F50/F51`
exact-index rows, `F53 · envs2/staging`. *One new red, five enumerated
confounds, and the confound set is the predecessor's own, unchanged.*

---

## CURE (4) · MODERATE F60 — TWO OF THREE CLOSED, THE THIRD NARROWED TO

*"A ZERO here means ABSENT and nothing else"* was false three ways. **Closing
was cheaper than confessing**, so `flat_prose` strips `*` and `` ` `` with the
comment markers now — one `re.sub`, and this file is written almost entirely in
bold and backticks.

| fragment (all raw-`grep` 0) | before | after |
|---|---|---|
| wrapped at a space | FOUND | FOUND |
| `**A NAME IS DECLARED** OR IT IS` / `GUESSED` | **MISS** | **FOUND** |
| `` a name is `declared` or it is `` / `guessed` | **MISS** | **FOUND** |
| `…it is gue-` / `ssed` *(hyphen-broken)* | MISS | **MISS — disclosed** |

**The hyphen-break is NOT closed and the direction is narrowed to what ships:**
joining at `-` would fuse two real words, which is a guess beside a
declaration. The docstring now says *it closes the WRAP AT A SPACE and the
MARKUP*, and *a zero means absent-or-hyphen-broken*.

**AND THE WIDENING IS ASSERTED, BECAUSE A BEHAVIOUR CHANGE WITH NO ROW IS THIS
FILE'S OWN CONVICTED SPECIES.** The F57 row gained a `bolded` fixture — the
phrase broken by bold rather than by a wrap — as a fourth and fifth conjunct.
**SPECIES TEST:** revert the strip, **188 pass / 1 FAIL, PRIVATE to the F57
row.** Without that conjunct the revert was silent, which I found by running it
on myself rather than by reasoning about it.

---

## CURE (5) · THE AXES, CORRECTLY COUNTED

The confession located the residual defect in the proof's tail. **Measured, it
understates by a lot, and the artifact says so at the table:**

* **THE RULE — SIX axes, exactly ONE derived.** literal (`c in SKIP_NAMES`, the
  declaration) · **DOT (derived — this round's predecessor's cure)** · mark
  `.strip('~#')` TYPED · space `.split(' ', 1)[0]` TYPED · fold `.lower()`
  TYPED · spelling `normpath`+`realpath` TYPED. **The mark alphabet F54 and F55
  were both graded on is untouched by the derivation.**
* **THE PROOF — on the two shipped names the 44-row table is 26 generated / 18
  typed, 41% still a hand.**
* **And F56 can recur in the DERIVED half, not the tail** — F59 above.

---

## THE MINORS

| minor | disposition |
|---|---|
| `37 env.mjs` | **36**, driven on a 358,042-name walk, and 37 contradicted the same paragraph's own 135. The list is deleted; the row measures it. |
| *"index 622"* | **The running tally of absolutes is DELETED rather than extended.** It read 619, 620, 622 on three days; the door read **623 INDEXED against the 622 SCANNED** the artifact was quoting; **the tool prints `files scanned 624 of 624 indexed` today.** Four hands, four numbers, one rule, a moved tree — and it was being re-stamped *inside the paragraph that forbids re-stamping*. |
| *"622 with my own record in it"* | Record-level, and a landed record is sealed. Named here: it was made false by the act of writing it, exactly as the paragraph one section above it predicted for `617`. |
| the compare survey | **Re-stamped by re-running the rule, not carried: 289 per NODE / 291 per OP / 98 outside `self_test`.** All six new NODES are inside `self_test` — four in the over-refusal row, two in the F57 markup conjunct. **The outside count is UNMOVED at 98**: *a row that measures a cost adds no compare to the gate that pays it.* Its own running tally (277/279, 270/272) is deleted with the others. |

---

## THE NUMBERS, EACH WITH ITS RULE AND ITS SHA

All on `d66e69b5…` unless named.

* **`--self-test` in the repo: 189 pass, 0 FAIL, `self-test: ALL PASS`, exit 0**
  (was 188/0). **Isolated control: 189 / 0 / exit 0 — identical to the in-repo
  run**, so round eleven's cure to the F31 location confound holds under my
  edits.
* **Path-site census**, re-derived by my own `ast` implementation of the file's
  published rule: **57 sites / 21 names, `os.path.*` subset 26 across 10 —
  UNMOVED from the baseline, every per-name count identical.** My
  implementation reproduces the baseline's published table to the digit before
  I touched anything, which is the only reason the "unmoved" is worth printing.
* **Compare survey**, same treatment: baseline **283 / 285 / 98**, reproducing
  the artifact's published figures exactly; shipped **289 / 291 / 98**.
* **`flat_prose` run on MY OWN new prose**: all sixteen probed claims found.
  **Two are raw-0 / flat-1** — *"the whole prefix class opens"* and *"26
  generated / 18 typed"* — **so my own sentences carry the F57 species and my
  own instrument catches them.** The probe fires on the round that ships it
  again, and this time it finds what it is looking for.
* **`test_fictional_register`: `Ran 7 tests … OK`** on the artifact and on this
  record.

---

## GROWTH ACCOUNTING — AGAINST MY RECORDED BASELINE SHA

Classifier: `ast`, docstring-first, trailing comments count as code — and **it
reproduces the baseline's five classes exactly**, which is the check that makes
the deltas mean anything.

| class | baseline `3b8f515f…` | shipped `d66e69b5…` | delta |
|---|---|---|---|
| executable code | 2,079 | **2,107** | **+28** |
| `#:` comment | 1,975 | 1,986 | +11 |
| docstring | 1,556 | 1,561 | +5 |
| plain `#` | 196 | 196 | 0 |
| blank | 154 | 154 | 0 |
| **total** | 5,960 | **6,004** | **+44** |
| **prose (3 classes)** | 3,727 | **3,743** | **+16** |
| ratio prose/code | 1.7927 | **1.7765** | **FALLS** |
| prose share by line | 62.53% | **62.34%** | **FALLS** |
| marginal on the delta | | **0.57 : 1** | *(was 7.0 : 1)* |

**Diff, `difflib` against the baseline: 0 pure deletions, 2 pure-insert hunks /
41 lines in, 16 replace hunks / 106 out / 109 in. GROSS 106 out, 150 in, net
+44.** *106 gross out against last round's 70 is the deletion work; it did not
cover the SEVERE.*

### WHAT CAME OUT, AND WHY EACH ONE

1. **The twelve-name list — 25 lines**, replaced by 7 lines and a row.
2. **The running tally of index absolutes** (619 / 620 / 622) and **the running
   tally of compare shas** (277/279, 270/272) and **the running tally of census
   shas** (56/20, 54/20) — *the same species at three sites, and this file's own
   law names it.*
3. **The growth-baseline CHAIN collapsed to ONE sha.** Round nine's full
   five-class line is gone; its withdrawn claim is kept in a clause. A chain
   that grows four lines a round is the remembered number.
4. **The third telling of the same red-first cell.** F54's, F55's and F56's
   drives told one transcript three times — the artifact itself says F56 was
   *"verbatim the cell F54 and F55 were graded FATAL on"* and then re-told it.
   F56's keeps only what was NEW (the `index_note` certifying *"1 file NOT
   indexed"* over four indexed copies) and the post-cure numbers.
5. **Three hand-typed lists a ROW now owns**: F54's dotenv spellings (generated
   by `SHAPES`), F55's five unreachable secrets (in the row's `free` list),
   and the `.env.example` hammer enumeration (now measured every run by the new
   row's fixture).
6. **Five quoted ROW TITLES in M21's prose**, replaced by their F-numbers — *a
   title quoted in prose is a hand's copy of a string the row owns, and two of
   those five were reworded in one round.*
7. **A stale denominator** — *"which is the 28 names"* where the table is 44 and
   its `want=` is a `len()`.

### WHAT I DECLINED TO CUT, AND WHY

**The per-name path-site census table** — 21 counts, five lines, nothing
asserts it. **It is the same species as the twelve names and it is the next
site for the row treatment.** I left it because it is CORRECT today (two
independent implementations agree to the digit, mine and a door's) and because
the per-name breakdown is the strong form of the cross-check: two
implementations can both reach 57 by errors that cancel, and only the
breakdown catches that. **Cutting a working disclosure to make my own arithmetic
come out is the trade this campaign convicts, and I would rather report `+16`
than buy a `−4` with it.** The remedy is a row that recomputes the table into
`got=`; it is ~25 lines of code and it is not in this round's charge.

**I also did not gut the F50/F51, F52, F54 or `.GIT/` disclosures.** Each is
live, driven and load-bearing. The +16 is the price of a SEVERE cure that
needed the prefix mechanism written down where a hand declares a name, and I am
naming it rather than dressing it.

---

## EVERY CLAIM I COULD NOT FULLY DERIVE

1. **My predecessor's `401,886 path components` and `104,904 distinct names`.**
   My walk of the same four roots today reads **358,042 file names and 98,852
   distinct case-folded** — against a door's 104,332 and the maker's 104,904.
   Three hands, three numbers, one moving tree. I do not claim any is wrong; my
   walk counts FILE names where theirs counted components, and the artifact's
   own disclosure #3 concedes the class.
2. **The 25-line figure for the deleted block.** My predecessor's record and the
   door both say 32 lines; I measured the contiguous `#:` run I deleted at
   **25** (baseline lines 2252-2276, and my revert file is 25 lines). The
   difference is where the block is judged to start — the four lines above it
   are M20's boundary paragraph, a different disclosure. **I first wrote 26
   here and in the artifact, from an off-by-one on the span, and caught it by
   counting rather than by re-reading.** I publish mine and name the
   discrepancy rather than adopting a number I did not measure.
3. **My conventions are mine and are not exhaustive.** Seven prefixes and six
   suffixes, built to test one MECHANISM rather than to enumerate a class. *A
   count of the faces I found is not a count of the faces*, and I make no claim
   that the prefix class has seven members.
4. **I am not claiming there is no further axis hole.** F58 is a bound on the
   shapes I drove against three declared-name structures. Precondition (i)
   closes the prefix class for dotted names; **it does not close the class for a
   declared name of a shape I did not think of.**
5. **The SMB share, exFAT and the bind mount** — no share and no sudo in this
   lane, **ninth record.** Unimproved.
6. **Whether any editor on this machine writes `.envrc~`** — not driven, fourth
   record. Unimproved.
7. **The round-nine 40-of-45 disjointness figure** stays unverified. A fifth
   hand has now not reconstructed it.
8. **The "48 lines trimmed pre-ship" of round eleven** remains unverifiable in
   principle; not refuted, not derived.
9. **My reverts are mine** — four, each defined at a single named site, each
   `assert`ed to exactly one occurrence before it was written, each run in its
   own inventoried root outside the repo. **I make no disjointness claim.**

---

## THE ARTIFACT AT CLOSE

**`crucible/check_census.py` — sha
`d66e69b5d8b195f45fd9db99d79ebfd62c41bc0fe53d231d57a23133ca8342dc`, 376,224
bytes, 6,004 lines. 189 pass / 0 FAIL / exit 0, in repo and in an isolated
control.** All twelve §22 sentinels re-`test -e`'d and re-sha'd, 45 manifest
lines including `sheets/` file-by-file: **byte-identical to open.** HEAD
`9670845`. Nothing else in the repo was written by this hand except this
record.

---

## THE RULING THAT GOES TO THE FOUNDER — AGAINST MY OWN PREDECESSOR, ON BOTH COUNTS

**I ACCEPT BOTH. Plainly, and against the hand whose position I inherit.**

### 1 · Deriving does not remove the hand — it moves it one layer out

The door found: *"deriving doesn't remove the hand, it moves it one layer out —
from N typed facts to one typed rule — and a rule is as capable of being short.
`lstrip('.')` is already that successor."* **This is correct and I drove it.**
F56 was `set` versus `scalar`. Its successor is `lstrip('.')` versus *what a
stem is*, and it is not a hypothetical: **the whole prefix class opens on a
dot-less declared name, and the file's own free list names one such secret.**
The rule that replaced fourteen typed strings is itself a hand's guess, made in
the round that proposed derivation as the answer, and it was short in exactly
the way the thing it replaced was short.

**What survives, and it is not nothing: derivation moved the failure from
SILENT to LOUD.** F56 was a set beside a scalar and no row saw it. Its
successor at the derivation layer is found by declaring a name and reading a
red row — 44 → 70, `got=4 wrong`, no hand touching the table. *That is a real
change in kind and it is what a generator buys. It is not what "derived" was
sold as.*

### 2 · The economic reversal — a longer list is a GOOD BUY NOW

**I accept it, and I confirm the measurement that carries it.** Before the
cure, a second declared name bought one axis of two: `.envrc` closed **12** of
a hand's 43 conventions against `.env`'s 40. After it, **`.secrets` enters both
axes and both sides of the proof for one line — 10/10 shapes, 7/7 prefixes,
6/6 suffixes, the table grows 44 → 57 untouched, and the self-test reads 189 /
0.** My own drive, on my own fixtures, on the shipped sha. **Declaring is
cheap now. It was not two rounds ago.**

**WHAT IT COSTS, BECAUSE IT GOES ON THE DESK AS A CHANGED PRICE AND NOT AS A
RECOMMENDATION:**

* **It is conditional on the three preconditions and the conditions bind
  HARD.** One choice in four passes. `.npmrc`, `id_rsa` and `credentials.json`
  — three of the five secrets this file's own free list names as the ones it
  cannot reach — **all fail**, and they are precisely the names a founder would
  reach for first. *The cheap option is cheap for names that look like `.env`.*
* **Each name costs over-refusal on a live tree, and the cost is not zero off
  this repo.** A stem `secrets` refuses `secrets.h`, `secrets.rb`, `secrets.js`
  the way `env` refuses twelve source files today; the new row will print them
  but nothing narrows them. **The narrowing that would fix it re-opens
  `production.env`, a FATAL cell.** That trade is already taken and taking it
  again per name compounds it.
* **It does not close the class and it moves the failure mode.** A longer list
  makes a name rule better at names. Every FATAL this campaign has graded was a
  spelling the list did not contain, and the eleventh, twelfth and now
  thirteenth faces were all found by someone probing a name nobody had typed.
  **A longer list buys more diagonal; it buys no off-diagonal.**

**So the honest form of the price:** *a longer list is now a GOOD BUY for
dotted, internally-undotted names, at the cost of over-refusal the new row
finally measures — and it is still not an answer to what a secret is.* The
founder's fork the door wrote stands unchanged by this round, and this round
supplies one more datum for it: **the generator branch is reachable and it is
already short.** `lstrip('.')` is the proof that one typed rule fails the same
way N typed facts did, and the only thing that changed is that the failure now
reddens instead of leaking.
