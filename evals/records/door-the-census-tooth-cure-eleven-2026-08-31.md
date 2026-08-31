# DOOR RECORD — THE CENSUS TOOTH, CURE ROUND ELEVEN (2026-08-31, CONFIRM)

**MAKER ≠ CHECKER.** This hand did not write `crucible/check_census.py` and
owes it nothing. Every number below was re-derived by an implementation of this
hand's own writing, from the file's own published rules, or measured on a
fixture this hand built. Where a figure was taken from the maker's disk it is
named as such and it is self-authenticating by sha.

**The artifact:** `crucible/check_census.py`, sha
`3b8f515f73b738a8eedd9e3c012d05cebfc5cf94721c015db0a98b9b8763a684`,
**373,621 bytes / 5,960 lines** — **confirmed at open AND at close, unmoved.**
HEAD `9670845` at both ends.

**Hygiene.** `docker info` answered FIRST: **exit 0, Server 29.7.2, 9
containers** — the daemon was alive before a single measurement was taken, so
no result here can be a dead daemon wearing a regression's face. **No database
was started; this tool is pure static analysis and needed none.**
`SPINE_TEST_WORKER=110` throughout, never unset, never another number. `python3
-B` and `PYTHONDONTWRITEBYTECODE=1` on every drive, every run captured whole to
a file, no compound `&` chains. **`spine-the62` was never touched** — not
`rm`'d, not `stop`'d, not `prune`d, not looked at with anything that writes;
nothing was `pkill`ed. **Every fixture, decoy and revert root is OUTSIDE the
repo**, each inventoried before it ran. **The real `.env`/`.envrc` were never
opened** — the walk of §CHARGE FIVE reads NAMES only and opens nothing, and
every secret in this record is a decoy of this hand's own writing. **All twelve
§22 sentinels `test -e`'d and sha'd at open and at close** (`sheets/` compared
file-by-file, 33 paths, 45 lines of manifest) — **byte-identical**.

---

## THE VERDICT

**CONFIRM — no FATAL. One SEVERE, three MODERATE, four MINOR.**

**F56 is cured, and it is cured red-first on this hand's own fixture.** The
prefix oracle that made it FATAL is dead on all four spellings. The symmetry
that is the whole point of the cure reproduces on a **60-convention set this
hand built without reading the maker's 43 or the door's 26** — 55 closed / 5
open on `.env` and on `.envrc`, **open-sets identical**. Every published number
this hand could re-derive reproduced **to the digit**: the path-site census
(57/21, per-name table exact, `os.path.*` 26), the compare survey
(283/285/98), the full growth ledger across five classes, and the diff
accounting. Every revert landed on the rows it was said to land on. The `F31`
strengthening is proved **both ways** — the same revert that reddens the
shipped sha **passes** on the baseline's `>1`.

**The findings are not in the cure. They are in the round's own confession and
in one disclosure paragraph that leaves this file.** The maker published a
bound on its residual defect and that bound is false on both halves — and the
half that is false in the file's own favour is a claim of REACH, which is the
species this campaign convicts.

---

## SEVERE

### F58 · A DECLARED NAME WITH NO LEADING DOT LOSES THE ENTIRE PREFIX CLASS — UNDISCLOSED IN THE ARTIFACT, AND DENIED IN THE RECORD

**The charge said to attack the confession. It does not survive.** The maker
wrote:

> *"my generated table still has a **hand-typed tail**, so a fourth declared
> name would be held by the code on both axes and probed by my proof on
> neither. I shrank the defect; I did not close it."*

Two claims. **Both are false, and they are false in opposite directions.**

**(a) NOT held by the code.** Fixture outside the repo, `SKIP_NAMES` extended
to a third and a fourth name, ten shapes × every declared name driven through
`stop_reason` on real empty files:

| declared name | shape | held | OPEN |
|---|---|---|---|
| `.env` | 10 | **10/10** | — |
| `.envrc` | 10 | **10/10** | — |
| `.secrets` *(dotted, no internal dot)* | 10 | **10/10** | — |
| **`id_rsa`** *(no leading dot)* | 10 | **9/10** | **`.#id_rsa` — DOT axis** |
| **`credentials.json`** *(internal dot)* | 10 | **7/10** | `…​.local`, `…​.bak`, `.#…` |

Axis rollup on the four-name fixture: literal **4/4**, MARK **24/24**, DOT
**11/12**. *The dot axis is the one this round derived, and it is the one that
fails.*

**And it is much larger than one shape.** This hand's own 60-convention sweep,
rebased on every declared name:

| declared name | closed | open |
|---|---|---|
| `.env` | 55 | 5 |
| `.envrc` | 55 | 5 |
| `.secrets` | 55 | 5 |
| **`id_rsa`** | **50** | **10** |

The five extra are **the whole prefix class**: `.#N` (emacs lock), `~$N`
(Office lock), `._N` (AppleDouble), `Copy of N`, `` `N` `` (leading space).
**The mechanism is exact and it is structural:** for a declared name that
BEGINS with a dot, any prefix leaves that dot in place, so `split('.')` still
yields the stem and the dot axis rescues every prefix ever invented. For a
dot-less declared name nothing rescues it — `strip('~#')` only strips at the
ENDS, and `split(' ', 1)[0]` takes the text BEFORE the first space, so a
leading space yields `''`.

**(b) The proof DOES probe them, on both axes.** The generated table rebased
from 44 rows to **70 (47 held, 23 free)** with no hand touching it, probed
every shape × every new name, and **went RED with exactly the holes found by
hand** — 187 pass / 1 FAIL, `got=4 wrong: ['.#id_rsa', 'id_rsa', 'id_rsa~',
'id_rsa']`. The maker said its proof would probe a fourth name *on neither*
axis. It probes on both.

**Where this lives in the artifact, which is why it is SEVERE and not a record
correction.** Lines 1213–1216 carry a paragraph headed ***"THE DERIVATION'S OWN
LIMIT"***. It names ONE limit — the internal dot, `credentials.json`, "*a miss,
not an over-refusal, named here for the next hand that adds one*" — and misses
the larger one beside it. `grep -i` for `leading dot`, `no leading`, `dotless`,
`dot-less`, `bare stem` returns the internal-dot paragraph and nothing else.
**A paragraph that names itself the derivation's own limit and enumerates half
of it is this file's own convicted species**, and it is the paragraph a founder
declaring a fourth name will read.

**Not a FATAL.** `SKIP_NAMES` ships `{'.env', '.envrc'}`, both dotted; nothing
leaks today and no walk of this tree reaches it. It is a latent defect that
fires on the next declaration — and the maker's own founder fork ("*is a hand
allowed to write anything about a secret except the declaration itself?*") is
an argument for making exactly that declaration.

---

## MODERATE

### F59 · THE GENERATED FREE LIST COLLIDES WITH THE DECLARATION — IN THE HALF THE ROUND CALLS TRUSTWORTHY

```python
free += [nm.lstrip('.'), nm.lstrip('.') + '~', nm + '-local']
```

For a dot-less declared name `nm.lstrip('.') == nm`. **The generated FREE list
asserts that the declared name itself is NOT protected, while the generated
HELD list asserts it is** — the same string, both sides, same run. That is not
the hand-typed tail. It is the derived half, and it is the half the maker
offers as the fix.

**And the typed tail is not merely silent either — it is actively false.** It
names five secrets as unreachable: `id_rsa`, `.npmrc`, `.netrc`, `.pgpass`,
`credentials.json`. Declaring any of them makes the table contradict itself.
Driven, one third name at a time:

| declared third name | self-test | wrong |
|---|---|---|
| `.secrets` *(dotted, not in the tail)* | **188 / 0** | 0 |
| `.npmrc` *(dotted, IN the tail)* | 187 / 1 | 1 |
| `id_rsa` *(dot-less, in the tail)* | 187 / 1 | 4 |
| `credentials.json` *(internal dot, in the tail)* | 187 / 1 | 6 |

***A third declared name enters this table cleanly if and only if it (i) begins
with a dot, (ii) has no internal dot, and (iii) is not one of the five secrets
the tail names. Three preconditions, none checked, none written down.*** The
maker's `R5` satisfies all three — this hand reproduced it exactly, **44 (27
held / 17 free) → 57 (37 / 20), 188 pass / 0 FAIL** — and it is the one choice
in four that does.

*The direction is safe: it reddens. A hand declaring `.npmrc` tomorrow is
stopped by a loud row, not by silence. That is why this is MODERATE.*

### THE AXES, ENUMERATED — DERIVED versus TYPED

The charge asked for the count. Measured by AST over the rule and its proof.

**THE RULE — six axes; ONE derived from the declaration, FIVE typed.**

| # | axis | mechanism | derived? |
|---|---|---|---|
| 1 | literal | `c in SKIP_NAMES` | **is the declaration** |
| 2 | dot / stem | `SKIP_STEMS.isdisjoint(c.split('.'))` | **DERIVED — this round's cure** |
| 3 | mark | `.strip('~#')` | **TYPED** — the alphabet is a hand's guess |
| 4 | space | `.split(' ', 1)[0]` | **TYPED** |
| 5 | fold | `.lower()` | **TYPED** (disclosed) |
| 6 | spelling | `normpath` + `realpath` | **TYPED** (disclosed) |

Five string literals decide membership in the whole name test: `'~#'`, `' '`,
`'.'`, `'.'`, and `lstrip('.')` at the declaration. **The axis the campaign
keeps losing on — the mark alphabet, F54 and F55 — is untouched by this round's
principle**, and my sweep's five open conventions are all its cost:
`-DESKTOP-…`, `___jb_tmp___`, `___jb_old___`, `-backup`, `_backup` — *any
suffix joined by a character that is not `.`, ` `, `~` or `#`.*

**THE PROOF — 33 string literals; 18 are fully hand-typed name strings.**
7 in the held tail, 11 in the free tail; the other 13 are typed *rules* (10
`SHAPES`, 3 free-generation suffixes) crossed with the declaration. On the
shipped two names the 44-row table is **26 generated / 18 typed — 41% still
hand-typed.**

**So the confession UNDERSTATES the problem.** It locates the residual defect in
the proof's tail, one layer out, on the instrument. Measured, the rule itself
still carries **four hand-typed axes**, the derived one has an undisclosed
structural hole (F58), and the derived half of the proof self-contradicts
(F59).

### F60 · *"A ZERO HERE MEANS ABSENT AND NOTHING ELSE"* IS FALSE THREE WAYS

`flat_prose` works, and its central purpose is confirmed twice over — see
CHARGE SEVEN. What is overstated is the direction sentence, which is the entire
justification for the function's shape. Driven on constructed fragments:

| fragment | `flat_prose` finds the law |
|---|---|
| the file's own wrapped fixture (`*` outside the phrase) | **yes** |
| a sentence this file never joined, wrapped at a space | **yes** |
| `**A NAME IS DECLARED** OR IT IS\n#: GUESSED` — bold INSIDE the phrase | **no** |
| `` a name is `declared` or it is\n#: guessed `` — backticks inside | **no** |
| `…it is gue-\n#: ssed` — a word hyphen-broken across the wrap | **no** |

The stated limit is *"a term spelled DIFFERENTLY rather than wrapped… It closes
the WRAP, and nothing about vocabulary."* **None of the three misses is a
different spelling.** Two are the same spelling with this file's own dominant
markup interposed — and this file is written almost entirely in `**bold**` and
`` `backticks` ``. The third is *literally a wrap*, one character deeper than
the one that fired. **It closes the wrap-at-a-space, not the wrap.**

*Direction is safe — the row asserts PRESENCE, so a hidden law reddens rather
than passing. It is graded MODERATE because the sentence is written as a
closure and a future round will rely on it as one.*

### THE TWELVE-NAME LIST SHOULD BE A ROW, NOT A PARAGRAPH — see CHARGE SIX

---

## MINOR

1. **`37 env.mjs` is 36, and it contradicts the artifact's own total in the same
   paragraph.** Line 2264 reads *"(37 `env.mjs` alone)"*. Counted two
   independent ways today — this hand's walker and a plain `find` — it is
   **36 / 36**. And the same paragraph's own **135** total requires 36: the
   sixteen per-name counts this hand measured sum to exactly 135, and 37 would
   make 136. *A figure written twice, disagreeing with itself, inside the file
   whose `_CNT` finding is that a figure written twice is how the 8.1s
   survived.*
2. **"Index 622" is the SCANNED count; the index is 623.** The tool's own
   ledger prints `files scanned 622 of 623 indexed`. Measured through
   `repo_files` directly: **623 shipped, 623 with the stem hardcoded singular.**
   The same conflation runs through the fixture table — *"indexed 7 → 3"* is
   the tool's `scanned 7 of 8` → `scanned 3 of 4`; the **index** is 8 → 4.
   *Record-level. The load-bearing half of that claim — symmetric difference
   and `index_note` — is exactly right; see CHARGE ONE.*
3. **"622 today with my own record in it" was made false by writing it.**
   Measured: the index is 623 **with** the maker's record, 622 without. The
   maker states this exact mechanism for `617` (*"writing the paragraph moved
   it"*) one section earlier and then commits it.
4. **Door ten's *"thirteen"* is settled at TWELVE** — see CHARGE FIVE. Door
   ten's own body says fourteen refused names of which two are dotenv; only its
   disposition line says thirteen, by counting `.env` itself as an ordinary
   source file. *A landed door record is SEALED — this names what it owes and
   edits nothing.*

---

## CHARGE ONE · THE DISCLOSURES, DRIVEN

### THE RED-FIRST CELL — reproduced end to end on this hand's own fixture

Git fixture outside the repo, this repo's own two `.gitignore` env lines
verbatim (`.env`, `*.env`), decoys of this hand's own writing, four
byte-identical copies of `.envrc` (one sha across all five spellings), root
inventoried to **nine files + the tool**.

| | pre-cure `507940df…` | shipped `3b8f515f…` |
|---|---|---|
| `git check-ignore`, five `.envrc` spellings | **NO ×5** | NO ×5 |
| index | **8** — *four of them copies of `.envrc`* | **4** |
| ledger | `scanned 7 of 8` | `scanned 3 of 4` |
| `index_note` | ***"1 file NOT indexed and never opened"*** | *"5 files NOT indexed and never opened"* |
| `stop_reason` on the four derivations | **`''` ×4** | `'a protected name in its path'` ×4 |
| `--derive grep` prefix oracle, each of the four | **1 / 1 / 1 / 1 / 1 / 1, `zzzz`→0, EXIT 0** | **REFUSED, exit 1, every prefix** |

***A live character-by-character prefix oracle at exit 0 on four spellings,
while the ledger certified that exactly one file had been held back.*** That is
verbatim the cell F54 and F55 were graded FATAL on, and it is dead.

**The refusal leaks nothing.** Normalised on the needle, the refusal for a
`zzzz` that matches nothing and the refusal for the full decoy token are
**byte-identical, same sha `57f114aa…`**.

### THE SWEEP — this hand's own 60 conventions, on every declared name

Built from producer categories (editor, patcher, lock, file manager, sync
client, download, merge, JetBrains, archive, separator, whitespace) **without
reading the maker's 43 or door ten's 26**, probed by NAME on real empty files
outside the repo; nothing opened.

| | `.env` | `.envrc` |
|---|---|---|
| pre-cure `507940df…` | **55 closed / 5 open** | **12 closed / 48 open** |
| shipped `3b8f515f…` | **55 / 5** | **55 / 5** |

**The open-sets are IDENTICAL across the two names post-cure**, and the
pre-cure asymmetry is exactly the shape the maker published on its own
denominator (40/3 vs 12/31 — and *both* denominators agree that `.envrc` closed
**12** pre-cure, which is the count that needs no stem). ***The boundary is a
property of the rule now, not of which name a hand probed.*** My five open
against the maker's three is not a contradiction: neither set is the set, and
the maker's own record says so. *A count of the conventions I found is not a
count of the conventions, and it binds this record too.*

### THE REVERTS — every one landed where it was said to

Each in its own isolated root, inventoried before it ran.

| revert | site | pass | FAIL | rows reddened |
|---|---|---|---|---|
| **R1** | `SKIP_STEMS = {'env'}` (round ten's scalar — **this is F56**) | 187 | **1** | the membership row, **and nothing else** |
| **R1a** | the un-derive line removed | 185 | 3 | `F55 · .env~` walk, membership, `F50/F51 · ONE file of nine` |
| **R2** | `flat_prose` → a raw read | 187 | **1** | the `F57` row, **private** |
| **R3** | directory expansion drops one file | 185 | 3 | **both `F31` rows**, + `F44` (the disclosed confound) |
| **R4** | the leading-dot narrowing | 183 | 5 | `F52 · PROD.ENV`, membership, two `F50/F51`, `F53 · envs2/staging` |
| **R5** | a third declared name `.secrets` | **188** | **0** | table grows 44 → 57 untouched |

**R1 has no confound: one revert, one row.** R1a's third row and R3's `F44` are
the two the maker disclosed, and they are the only two that appeared.

### `F31` — THE STRENGTHENING, PROVED BOTH WAYS

The same revert (`argv_paths += under[1:]`), the same six-file isolated root:

* **shipped** — `want=6 files swept, the index under that argument` → **both
  `F31` rows RED at `got=[5, 5]`**
* **baseline** — `want=>1 file swept` → **both `F31` rows PASS at `got=[5,
  5]`**

***A directory expansion silently dropped a file and round ten's assertion
passed on it.*** The equality is strictly stronger, and its control at the same
root shape is **188 / 0**.

### THE SELF-TEST AND THE CONTROL

* **In repo: 188 pass, 0 FAIL, `self-test: ALL PASS`, exit 0.**
* **Isolated control** (a clean root holding only `crucible/check_census.py`):
  **188 / 0 / exit 0** — *identical to the in-repo run.*
* **Baseline in the same isolation: 185 / 2**, both the disclosed `F31`
  location artefacts. **The inherited confound three doors have carried is
  genuinely gone**, and by row-title diff the cause is cure (3), not a hidden
  row: 185 distinct titles → 186, **one genuinely new row (`F57`)** and two
  reworded (`F31 · …EXACTLY them`, `F55/F56`).

### THE CENSUSES AND THE COMPARES — re-derived, and exact

Implemented from the file's published rules by this hand, run on both shas:

| | baseline | shipped | published |
|---|---|---|---|
| path sites / names | **56 / 20** | **57 / 21** | 57 / 21 ✓ |
| `os.path.*` subset | **26** | **26** | 26, unmoved ✓ |
| compares per NODE | **277** | **283** | 283 ✓ |
| per OP | **279** | **285** | 285 ✓ |
| outside `self_test` | **99** | **98** | 98, *fell by one* ✓ |

**The per-name census table reproduces to the digit**, all twenty-one names,
and the one new name is `lstrip` — **F56's own cure**, exactly as the file
claims. The outside-compare fall by one is the same cure turning a `Compare`
into a method call. *Two independent implementations of a published rule
agreeing on both shas is what that rule was written for.*

### THE LIVE-TREE COST

Measured through `repo_files` and `index_note` directly, shipped versus the
stem hardcoded singular:

* index **623** both ways
* **symmetric difference EMPTY** (0 paths)
* **`index_note` byte-identical** (729 characters each)

*The absolute is 623, not 622 — MINOR 2. The claim that carries the round, that
the second stem costs this tree nothing, is exactly right.*

---

## CHARGE FIVE · THE CONTRADICTION, SETTLED — THE MAKER IS RIGHT ON ALL THREE COUNTS

Independent walk of the four roots (`~/Work`, `/usr/share`, `/opt/homebrew`,
`/Applications`), **NAMES ONLY, nothing opened**, the shipped rule applied to
each component:

| | this hand | maker | door ten |
|---|---|---|---|
| distinct spellings refused | **16** | 16 | — |
| case-folded | **14** | 14 | 14 |
| occurrences | **135** | 135 | — |
| under `node_modules` | **117** | 117 | *"all of them"* |
| **NOT under `node_modules`** | **18** | *(11, see below)* | **0** |

**1 · WHICH COUNT IS RIGHT — TWELVE.** Of the fourteen case-folded names, two
are dotenv (`.env`, `.env.example`); **twelve are ordinary source files**, and
the artifact names exactly those twelve — `env.h`, `env.cc`, `env.js`,
`env.mjs`, `env.js.map`, `env.d.ts`, `env.d.mts`, `env.d.ts.map`,
`env.d4lgay0q.js`, `env.rb`, `env.rbi`, `env.1`. **All twelve are correctly
named, and the set is complete against my walk.** Door ten's *"thirteen"* comes
from 14 − 1 and counts `.env` itself as an ordinary source file; door ten's own
body implies twelve.

**2 · THE CONTAINMENT CLAIM WAS WRONG.** My 18 outside `node_modules` = the
maker's **11** ordinary-source occurrences (`env.1` ×2, `env.rb` ×7 case-folded,
`env.rbi` ×2) **plus 7 dotenv** (`.env.example` ×6, `.env` ×1). The maker's 11
is scoped to the ordinary files, and **128 = 117 + 11 balances exactly**, as
does 135 = 128 + 7. ***Door ten's "the cost is 0 because all of them land under
`node_modules`" is FALSE***: the eleven live in `/usr/share/man/man1`,
Homebrew's `coreutils` gnuman, and `/opt/homebrew/Library/Homebrew/extend`. The
maker's correction is precisely scoped — *"false off this repo, and the cost is
zero only ON it."* Both halves of that sentence check out.

**3 · The one figure inside the claim that does not hold is `37 env.mjs`** —
MINOR 1.

*What I did not verify: the maker's `401,886 path components`. My walker counts
components of the full path per entry and reads 4,445,586; the maker's is a
different measurement of the same walk. The comparable figure, distinct
case-folded names, is mine **104,332** against door ten's 104,327 and the
maker's 104,904 — a walk of this machine on this day, which the maker's own
disclosure #3 already concedes.*

---

## CHARGE SIX · THE GROWTH — MEASURED EXACTLY, AND RULED

**Every figure in the ledger reproduces.** Classifier written by this hand from
the published rule (`ast`, docstring-first, trailing comments count as code),
run against the baseline **found on disk and self-authenticating by sha against
the value the artifact itself records at line 369**:

| class | baseline | shipped | delta | claimed |
|---|---|---|---|---|
| executable code | 2,049 | 2,079 | **+30** | +30 ✓ |
| `#:` comment | 1,813 | 1,975 | +162 | ✓ |
| docstring | 1,507 | 1,556 | +49 | ✓ |
| plain `#` | 196 | 196 | 0 | ✓ |
| blank | 152 | 154 | +2 | ✓ |
| **total** | 5,717 | 5,960 | **+243** | ✓ |
| **prose (3)** | 3,516 | 3,727 | **+211** | ✓ |
| ratio prose/code | **1.7160** | **1.7927** | **RISES** | ✓ |
| prose share | **61.50%** | **62.53%** | **RISES** | ✓ |
| marginal on the delta | | | **7.0 : 1** | ✓ |

**And the diff accounting, `difflib` against that baseline:** **0 pure
deletions**, 5 pure-insert hunks / **134 lines in**, 20 replace hunks / **70 out
/ 179 in**, **GROSS 70 out, 313 in, net +243.** Every figure exact. **The one
genuine deletion verifies**: the baseline carried *"it moved 617 → 619 → 620 in
three days"* inside `stop_reason` at line 2019; the shipped sha replaces it with
a sentence saying it was deleted. Plain `grep -o '\b617\b' | wc -l` on the
shipped sha: **4**, as published.

### THE RULING

**The accounting is honest and it is exact — that is not the finding. The
finding is where the round declined its own principle.**

The maker names cure (4)'s twelve-file list as the most expensive line and
chooses the file over a record, *"because a criterion that lives in a report
cannot convict the next round."* **That is the right reason attached to the
wrong remedy.** A paragraph cannot convict the next round either. Measured, the
block is **32 lines of `#:` prose**, and one day later:

* one of its figures is already wrong (**37 → 36**) and contradicts the total
  three lines above it;
* the maker's own disclosure #3 concedes the twelve names are **not
  structural** — *"another machine has other `env.*` files"*;
* **nothing asserts any of it.** No row reddens if a thirteenth name appears
  tomorrow or if `env.rb` leaves Homebrew.

***A hand-typed list of files that exist on one machine today is a remembered
number, and this file's own law is that a number is measured or it is
remembered.*** This round's entire insight is *derive from the declaration, do
not hand-type* — applied twice, to `SKIP_STEMS` and to the membership table, and
**declined at the third site, which is the one that rotted first.**

**The remedy is neither deletion nor a record. It is a ROW** — a `say(...)` that
walks named roots, applies the shipped rule, and prints the refused set and its
counts as `got=`, recomputed every run, the way the census and the compare
survey already are and the way the membership table became this round. It would
cost fewer lines than the paragraph it replaces, it would convict, and it would
have caught the `37` before a door did. **On that basis the +211 is not earned
at this block**, and the file's ratio rising for the first time in three rounds
is a real cost that bought a criterion which cannot fire.

---

## CHARGE SEVEN · THE PROBE, AND ITS LIMIT

**The defect is real and it reproduces.** On the baseline sha — the round that
wrote the sentence in — for *a name is declared or it is guessed*:

```
BASELINE   raw grep = 0     flat_prose = 1
```

***The sentence is there and a literal `grep -c -i` returns 0***, because it is
wrapped across two `#:` lines. Round nine's own probe would report absent. That
is a check whose silence and whose success are indistinguishable, inside the
instrument built to detect that species.

**The cure works, and it works on a sentence this file never joined.** A
fragment of this hand's own writing, wrapped at a space: `raw = False`,
**`flat_prose = True`**. The direction claim — *fails toward FINDING, so a zero
means absent* — is **DRIVEN and holds** for the wrap-at-a-space case, and
`R2` shows the row is private to it.

**The maker's own limit firing is real.** Run on its own vocabulary, *"a word
count is satisfied by writing the word"* returns **raw 0, flat 0**, while the
fragment *"satisfied by writing the word"* returns **2** — the term is in the
file, spelled two ways, and the probe cannot see the canonical form. **That is
the published limit firing on the round that shipped it, found by running it,
and reported.** Honest.

**But the limit is under-scoped as written — F60 above.** *"It closes the
WRAP"* is a universal, and three constructed cases falsify it: inline bold,
inline backticks, and a word hyphen-broken across the wrap. The first two are
this file's own dominant prose markup. **It closes the wrap-at-a-space.** The
consequence is safe — the presence row reddens rather than passing — so the
limit does not excuse a class it should catch. It over-claims one.

---

## EVERY CLAIM I COULD NOT FULLY DERIVE

1. **The "48 lines trimmed pre-ship."** There is no draft on disk and no sha for
   one. Unverifiable in principle from the shipped artifact. Not refuted —
   **not derived.**
2. **The maker's `401,886 path components` and `104,904 distinct names.**` My
   walk of the same four roots reads 4,445,586 components (a different
   measurement) and **104,332** distinct — close to door ten's 104,327, 572
   below the maker's. I cannot reconstruct the maker's denominator and I do not
   claim it is wrong; the tree moves, and the maker disclaims it itself.
3. **My 60 conventions are mine and are not exhaustive.** I found five open
   where the maker found three; the sets were built independently and neither
   is the set. *A count of the faces I found is not a count of the faces.*
4. **The SMB share, exFAT and the bind mount** — no share and no sudo in this
   lane, **eighth record**. I confirmed the maker's smaller and checkable claim
   instead: `grep -i` for `smb`, `exfat`, `bind mount` returns **0 sites on the
   shipped sha.** The cell is not in the artifact.
5. **Whether any editor on this machine writes `.envrc~`.** Not driven, same as
   three predecessors. Dormancy unimproved.
6. **The round-nine 40-of-45 disjointness figure** stays unverified. A fourth
   hand has now not reconstructed it.
7. **My reverts are mine** — R1, R1a, R2, R3, R4, R5, each defined by this hand
   at a single named site, each `assert`ed to exactly one occurrence before it
   was written. I make no disjointness claim.
8. **I am not claiming there is no further axis hole.** F58 is a bound on the
   shapes I enumerated against the declared-name structures I chose (dotted,
   dot-less, internally dotted). It is not a bound on the class.
9. **The baseline used for the growth and diff accounting was found on the
   maker's own disk.** It is self-authenticating: it hashes to
   `507940dfeff45dae…`, the value the **artifact itself** records at line 369
   with its five-class classification, and my independent classifier reproduces
   all five of those classes from it. I did not take the maker's word for any
   figure derived from it.

---

## THE ARTIFACT AT CLOSE

**`crucible/check_census.py` — sha
`3b8f515f73b738a8eedd9e3c012d05cebfc5cf94721c015db0a98b9b8763a684`, 373,621
bytes, 5,960 lines. UNCHANGED.** All twelve §22 sentinels re-`test -e`'d and
re-sha'd, 45 manifest lines including `sheets/` file-by-file: **byte-identical
to open.** HEAD `9670845`. Nothing in the repo was written by this hand except
this record.

---

## THE RULING THAT LEAVES THIS FILE — A FORK FOR THE FOUNDER

The maker's answer to the founder is that F54 and F55 were failures of REACH,
that F56 was not, that *"`SKIP_NAMES` was a SET and `SKIP_STEM` was a
SCALAR… only the diagonal gets tested because a maker probes the name it was
last convicted on,"* that no admission policy would have prevented it, and that
the sharper fork is ***"is a hand allowed to write anything about a secret
except the declaration itself?"***

**The diagnosis holds. The fork does not survive its own round.**

**What is right, and it is worth keeping.** F56 was an INDEX defect, not a REACH
defect. The shape declaration was already in the file, already correct, already
driven. No longer list and no different admission rule would have made
`SKIP_STEM` a set. That is a genuine structural finding and this hand confirms
it.

**What is wrong.** The proposed fork — *a hand writes only the declaration;
every index and every proof is derived in code* — **was applied twice this
round, and this round still ships a hole in exactly the shape it was meant to
close.** Driven, on the maker's own instrument:

* `SKIP_STEMS = {n.lstrip('.') for n in SKIP_NAMES}` is derived — **and
  `lstrip('.')` is a hand's guess about what a stem is.** It is right for
  `.env`, `.envrc`, `.secrets`; disclosed-wrong for `credentials.json`;
  **undisclosed-wrong for `id_rsa`, where the whole prefix class opens**;
* the table is generated — **and its generated free rule collides with the
  declaration** for the same dot-less name.

***Deriving does not remove the hand. It moves the hand one layer out, from
typing N facts to typing one rule — and a rule is exactly as capable of being
short as a list was.*** F56 was `set` versus `scalar`. Its successor at the
derivation layer is `lstrip('.')` versus *what a stem is*, and it is already
present, in the round that proposed derivation as the answer, found by declaring
a fourth name the file itself names in its own free list.

**So the fork is the right question one layer too low.** The founder's actual
fork is:

> ***Does a declared secret get a machine-checkable CONTRACT — one generator of
> its derivations that the RULE and the PROOF both consume, so that adding a
> name cannot be short on any axis because there is only one axis — or does this
> campaign accept that a name rule is a bounded enumeration and buy the
> unbounded half somewhere that is not a name at all (content, capability, or
> not reading the file)?***

Both branches are evidenced by this round. **That the first is reachable:** two
axes derived, symmetric across every declared name, on 60 conventions this hand
built without reading the maker's. **That it is not yet sufficient:** a fourth
name of an ordinary shape breaks the code on one axis and the generated proof on
another, and five of the file's own named secrets cannot be declared today
without reddening the table.

**And one correction to the maker's own framing, offered as a measurement.** The
maker says F56 *weakens* its predecessor's admission-policy position. **It does
neither — the two are orthogonal, and this round made admission CHEAPER, not
less relevant.** Before this cure, declaring a second name bought one axis of
two and left the other silently short: `.envrc` closed **12 of my 60**
conventions against `.env`'s 55. After it, a declared name enters both axes and
both sides of the proof for one line: `.secrets` closed **55 of 60** and the
table grew 44 → 57 at **188 / 0** with no hand touching it. ***A longer list was
a bad buy two rounds ago because each name entered on one axis. It is a good buy
now.*** That reverses the standing recommendation, it is founder-actionable, and
it is conditional on the three preconditions in F59 being written down and
checked — which is a smaller ask than any admission policy.

**Reported as measurements, not rulings, because they are outside my charge:**
the mark alphabet's five open conventions and their unbounded class; the
`str.lower` fold against a volume's own; `/dev/fd/N`; the copy and the APFS
clone. *A finding is not a ruling, and a ruling is a fork for the founder.*
