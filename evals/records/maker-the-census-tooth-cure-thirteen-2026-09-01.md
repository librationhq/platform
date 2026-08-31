# MAKER RECORD — THE CENSUS TOOTH, CURE ROUND THIRTEEN (2026-09-01)

**THE CHARGE WAS THREE NAMED DEBTS THIS LANE'S OWN DOORS LEFT OPEN, AND A NET
DELETION.** Two of the three closed with code. The third closed with a
**refusal to convert**, and the reason is not arithmetic.

**The artifact:** `crucible/check_census.py`. Baseline copied OUTSIDE the repo
before the first edit and recorded here:
`d66e69b5d8b195f45fd9db99d79ebfd62c41bc0fe53d231d57a23133ca8342dc`
(376,224 bytes / 6,004 lines), held at `~/.libration-baselines/` **and** in the
session scratchpad, because a scratchpad has eaten a baseline before.
**At close: 376,375 bytes / 6,005 lines, `--self-test` 190 pass / 0 FAIL,
exit 0.**

**Hygiene.** `docker info` answered FIRST — exit 0, server 29.7.2 — before any
claim below. `SPINE_TEST_WORKER=120` on every drive, never unset, never another
number; my container is `spine-intake-test-pg-120` and it is the only one this
hand created. **`spine-the62` was read once by `docker ps -a --format` and
never touched** — `Exited (255)` at open and at close. `spine-intake-test-pg-118`
belongs to another agent, was seen and left alone. **`run_shard()` was never
called**; shard membership came from `discover()`/`partition()`, `check_complete`
returned `[]`, and the modules were run by this hand under worker 120. Every DB
suite ran **serially**, in one `unittest` invocation. `python3 -B` and
`PYTHONDONTWRITEBYTECODE=1` throughout; **`.pyc` count 207 at open and 207 at
close.** Every fixture, decoy, sabotage and revert root is OUTSIDE the repo
(`~/Downloads/o1a-maker13-fx/`). **The real `.env`/`.envrc` were never opened
and no key or matched value is printed here** — every secret named is a public
convention string or an empty file of this hand's own writing. **Exactly ONE new
file was written: this record.** `fix_plan.md` untouched by this hand; landed
door records untouched.

**§22 sealed paths, sha'd at open AND at close, byte-identical:**
`ai-code-gates.yml`, `.gitignore`, `run_evals.py`, `statespec_shards.py`,
`loop.sh`, `check_pins.py`, `prompts.py`, `PROMPTS_RATIFICATION.md`,
`AGENTS.md`, `Dockerfile`, `spine/pyproject.toml`, `3_Engineering.md`,
`sheets/` file-by-file.

---

## THE SHAPE OF THE ROUND

| | baseline | close | Δ |
|---|---|---|---|
| executable code | 2,107 | **2,111** | **+4** |
| `#:` comment | 1,986 | **1,983** | **−3** |
| docstring | 1,561 | 1,561 | 0 |
| plain `#` | 196 | 196 | 0 |
| blank | 154 | 154 | 0 |
| **total** | 6,004 | **6,005** | **+1** |
| **PROSE (3 classes)** | 3,743 | **3,740** | **−3 · FALLS** |
| ratio prose/code | 1.7765 | **1.7717** | FALLS |
| prose share | 62.34% | **62.28%** | FALLS |

**Diff: 33 out / 34 in, 13 hunks, net +1** — against round twelve's 106 out /
150 in / +44. **Gross churn 106 → 33.**

**THE ABSOLUTE WAS MISSED AND IT IS THE HEADLINE: the file is ONE LINE LARGER,
not smaller.** The whole of the growth is **four lines of executable code** —
one asserted row. Prose fell by three. *A round that adds an assertion cannot
also shrink the file unless it deletes a correct disclosure, and this campaign's
own ruling one round ago is that buying the number that way is the trade it
exists to refuse.* **What came out instead: seven stale numbers, one false
universal driven false by this hand, and one paragraph of history that lives in
the door records.**

---

## DEBT 1 · F62 — THE ROW WHOSE REPORTED HALF COULD GO SILENT

### The cure is a floor, and it is the act row's floor

```python
mine, walked, seen = os.path.abspath(__file__), False, set()
for dp, dns, fns in os.walk(ROOT):
    walked = walked or mine in {os.path.join(dp, x) for x in fns}
```

`walked` enters the `say(...)` conjunction, the `want=` and the `got=`.
**It is `assertTrue(acts)` from `test_reason_visible.py` and it is chosen for
the same reason: the loop's product is meaningless unless the loop ran.**
The invariant it rests on is structural, not observed — **`ROOT` is
`os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`, so this file is
under `ROOT` BY CONSTRUCTION**, in the repo and in any isolated root. A walk
that does not yield it is broken.

### THE SPECIES TEST — the three sabotages door twelve named, driven

Each sabotage applied at ONE site, `assert`ed to exactly one occurrence before
it was written, each in its own root outside the repo, each seeded with
`env.h` · `env.rb` · `env.mjs`, `cwd` at the fixture root.

| the walk | **BASELINE `d66e69b5`** | **CURE** | the row's own `got=` at the cure |
|---|---|---|---|
| control, unsabotaged | 189 / 0 · exit 0 | **190 / 0 · exit 0** | `walked=True` · 3 refused / 3 plain |
| points at a nonexistent directory | **189 / 0 · exit 0** | **189 / 1 · exit 1** | `walked=False` · 0 / 0 |
| drops every file it finds | **189 / 0 · exit 0** | **189 / 1 · exit 1** | `walked=False` · 0 / 0 |
| descends no directory | **189 / 0 · exit 0** | **189 / 1 · exit 1** | `walked=False` · **3 refused / 3 plain** |

**THE CONFOUND CHECK: in all three, the ONE red is the over-refusal row itself.
Private — one revert, one row.**

***The third cell is the one worth the round.*** A walk that descends nothing
still sees the seeds at the top level, so **the reported count is
byte-identical to the control's** — `3 refused, 3 of them ordinary source
files ['env.h','env.mjs','env.rb']` — while the walk is broken. The count
cannot tell you; only the floor can.

### The asserted half was NOT broken — driven red in both directions

| revert at ONE site | pass / FAIL | rows reddened |
|---|---|---|
| **D4** · leading-dot **narrowing** of the dot arm | **184 / 6** | the over-refusal row + door eleven's `R4` five: `F52 PROD.ENV`, membership, both `F50/F51`, `F53 envs2/staging` |
| **D5** · substring **widening** of the same arm | **188 / 2** | the over-refusal row + membership |

**Both confound sets are door twelve's, member for member, unchanged.** The
asserted half fires both ways exactly as it did before the floor went under it.

### The second half of F62 — AND THE CHARGE'S PREMISE IS REFUTED

The charge said *"the over-refusal cost lives OUTSIDE `ROOT`"*. **It does not.
It lives inside `ROOT`, behind the row's own prune.** Measured on this tree,
same walk, same `stop_reason`, names only, nothing opened:

| | files walked | distinct refused | ordinary source | time |
|---|---|---|---|---|
| `SKIP_DIRS` pruned *(what the row did)* | 637 | 1 `['.env']` | **0** `[]` | 0.016 s |
| **unpruned** | 15,331 | 3 | **2** `['env.D4Lgay0q.js','env.mjs']` | 0.561 s |

**So the `0 ordinary source files` was the PRUNE, not the tree**, and the fix is
a **deletion**: `dns[:] = [x for x in dns if x not in SKIP_DIRS]` came out. The
row now prints, on this repo, `under ROOT: 3 refused, 2 of them ordinary source
files ['env.D4Lgay0q.js', 'env.mjs']`. **The quantity is converted, not
restored — nothing is hand-typed, and the names are printed by the walk, not by
a hand.** Cost: **+0.545 s on a 17.29 s suite (+3.2%)**, disclosed in the file.

**The argument for taking the prune out, stated so a door can refuse it:**
`SKIP_DIRS` is disclosed in this file as *"a speed prune"*, demoted from a
census. **A prune is not a price.** The price of a NAME rule is every name that
exists under the tree it is asked about; a rule that refuses `env.mjs` refuses
it whether or not a prune happened to hide it, and the day someone un-ignores
that directory or declares a stem `secrets`, the refusal is real. The
consequence, named: **this row's number is now larger than the number of files
the guard would actually index**, because the index subtracts git-ignored paths
and this walk does not. *That is the honest denominator for a price and the
wrong one for an index, and the `got=` says `under ROOT` so no reader is told
otherwise.*

**One landmark had to move with it.** Line 4694 named the over-refusal row *"the
other is priced at `SKIP_DIRS`"* — a cross-reference to a prune that no longer
exists there. It now reads *"the other is priced two rows below."*

### The twin question, asked of every half of this row

* `walked` — **silence ≠ success.** False exactly when the walk fails to reach a
  file it is guaranteed to reach. Cannot be true under a broken walk; cannot be
  false under a working one, except if this module is loaded through a symlink,
  in which case `ROOT` is wrong too and **it fails LOUD, not silent.**
* `shape == {five cells}` — driven red both ways (D4, D5). Unmoved.
* `len(seen)` / `plain` — **still a report, and still cannot be a `want=`**: it
  is a property of a moving tree. What changed is that it can no longer be
  produced by a walk that did not happen. **Its remaining blindness is named:
  if `stop_reason` stopped refusing anything, `seen` would be empty and
  `walked` would still be True — that arm is held by the shape assertion three
  lines up, not by the floor.** The two together cover both halves of the
  machinery that produces the number. Neither covers the tree.

---

## DEBT 2 · F61 — AND THE ANSWER WAS NOT TO CORRECT THE FOUR NUMBERS

### Re-derived on both shas, one third name at a time, each in its own root

| third declared name | **BASELINE** | **CURE** | wrong-count, BOTH shas |
|---|---|---|---|
| `.secrets` | 189 / 0 | **190 / 0** | **0** |
| `.npmrc` | 188 / 1 | **189 / 1** | **1** `['.npmrc']` |
| `id_rsa` | 188 / 1 | **189 / 1** | **4** |
| `credentials.json` | 188 / 1 | **189 / 1** | **6** |

Door twelve's baseline figures reproduce **to the digit**. The artifact's
printed `188/0 · 187/1 · 187/1 · 187/1` were low by one, as it found.

***AND HERE IS WHY THEY WERE DELETED RATHER THAN CORRECTED, DRIVEN RATHER THAN
ARGUED.*** Had this round written in door twelve's correct
`189/0 · 188/1 · 188/1 · 188/1`, **this round's own added row would have made
all four stale inside the same commit** — the cure column above reads
`190/0 · 189/1 · 189/1 · 189/1`. *A correction that rots before it lands is not
a correction.* **The wrong-counts — 0 / 1 / 4 / 6 — did not move on either sha,
because they are a property of the RULE. The pass totals are a property of the
SUITE'S SIZE.** Only one of those two is information.

### So the cure is a ROW, and what it asserts is a SPELLING

```python
stale = re.findall(r'\b\d{3}\s*(?:pass\s*)?/\s*\d\b', flat)
say(not stale, 'F61 · a `--self-test` total may not be SPELLED in '
    'this file — nothing asserts it, every row added invalidates it, '
    'and seven of seven here were stale', 'no such token', stale)
```

It reuses the `flat` the F57 row already computes, so it costs **four lines and
no second read of the file**. It carries **no `#:` block at all** — the `name=`
prints every run and is the disclosure; a `#:` paragraph beside it would be the
duplicate-live-number species itself.

***THE ROW FOUND THREE MORE INSTANCES OF F61 THAT THE TWELFTH DOOR DID NOT.***
The charge named four. The probe returned **seven**, and **all seven were
stale**:

| line | token | what it claimed | why stale |
|---|---|---|---|
| 1206–1207 | `188/0`, `187/1`×3 | the four F61 figures | low by 1 at landing |
| 5494 | `185 pass / 2`, `187/0` | an isolated-root control against in-repo | the suite is 190 now |
| 5598 | `173/2` | a revert of the `unread` headline | suite was 175 then |
| 5700 | `182/2` | *"reverting slot 2 alone moves NO row"* | suite was 184 then |

**In every one of the seven, the digit carried nothing the words did not.**
5700's parenthetical sits beside *"moves NO row"*, which already says it.
5598's says the mutation *"left the suite at 173/2"* where the point is that it
**left this row GREEN**. 5494's compares a control to a repo where the point is
that they now **AGREE**. Each site is shorter for the deletion and says the
same thing.

### THE SPECIES TEST

| | pass / FAIL | rows reddened |
|---|---|---|
| **CURE**, one stale `187/1` put back into the F61 sentence | **189 / 1 · exit 1** | **the ban row alone — PRIVATE** |
| **BASELINE**, the same insertion | **189 / 0 · exit 0** | ***SILENT — this is F61*** |
| CURE, unmodified | 190 / 0 · exit 0 | — |

### The twin question, and the ban's honest ceiling

**Silence ≠ success:** the row's `got=` is the list of offending tokens, so a
green means the search ran and found nothing — an empty `flat` would fail the
F57 row three lines up, which asserts positive counts in the same string.
**The ceiling, named:** this bans a **spelling**, not a concept. A hand
determined to publish a suite total can write *"one hundred and ninety"*. The
ban is worth its four lines because **the spelling is the only one anybody has
ever used — seven for seven** — and because the escape is free: a genuine ratio
is written the way this file already writes one, ***133 refused FOR 2***, never
`133/2`. A `\d{3}/\d` token in this file has never once been anything but a
suite total.

---

## DEBT 3 · THE 21-NAME PATH-SITE CENSUS TABLE — **NOT CONVERTED**, AND THE REASON IS NOT ARITHMETIC

**This hand re-derived the census independently first, from the published rule,
before deciding anything.** An `ast` implementation of the three sub-rules,
written against the rule text and not against the digits:

**57 sites / 21 names on both shas, and all twenty-one per-name digits identical
to the published table.** `os.path.*` subset **26 across 10**. **Zero nodes
match more than one sub-rule** — the partition is clean. Decomposition by rule:
**35 · 7 · 15**. *This is the fourth independent re-derivation of this table in
the campaign and the third consecutive one to reproduce it exactly.*

**One correction taken, and it is one token.** The table labelled twenty of
twenty-one names by their **last dotted component** and the twenty-first
`os.sep` in full — door twelve's labelling nit. It now reads **`sep 6`**, so the
labelling rule is uniform and needs no sentence to state it. *A clause
explaining an inconsistency is the inconsistency plus prose.*

### WHY IT DID NOT BECOME A ROW

**A row is buildable — I built the implementation, it is ~20 lines, and it
reproduces.** It was not shipped, for three reasons in ascending order of
weight.

1. **It is not in the species.** The species is *a claim in prose that nothing
   executes.* This table is executed every round — **by a door, under the
   file's own published falsifiability criterion (i)**: *"the census above
   REPRODUCES against a door's own AST under the stated rule."* That is a
   written obligation on a fresh hand, and doors ten, eleven, twelve and now
   thirteen have discharged it. **F61 and F62's report half had no such
   criterion. That is the whole difference.**

2. **A row would swap a second implementation for a first one.** The value door
   twelve extracted came from an implementation written *by a hand that had not
   written the table*. A shipped row is written by the hand that publishes the
   digits: its green means *"the table matches the code I wrote from the
   table"*. **The reason-guard lane's governing ruling applies exactly — *an
   `assertEqual` in a required shard row certifies the build*.** Two
   implementations can reach 57 by errors that cancel; a row makes the
   cancellation structural rather than accidental.

3. **Worse, it retires the check that works.** A number that looks asserted is
   a number the next door does not re-derive. **The row would buy
   rot-resistance and spend the only mechanism that has ever caught this table
   wrong** — it published `24` and nine names when the answer was `26` and ten,
   and a door found that, not a row.

**What I will not claim:** that no row could ever be right here. If criterion
(i) is ever dropped, or if a round lands that a door does not follow, this table
becomes class-(a) prose and a row becomes correct the same day. **The table is
protected by a protocol, and a protocol is only as good as the next door.** That
is a weaker guarantee than a row on every axis except the one that matters here.

---

## THE INSTRUMENTS, RUN ON MY OWN CHANGES BEFORE SHIPPING

**`flat_prose` on every new sentence — the zero-occurrence probe, rebased on my
own prose.** Six new claims, all six invisible to a raw search and all six found
through the wraps:

| new claim | raw | flat |
|---|---|---|
| *"what reddens is the shape and that the walk ran; what is reported is the count"* | **0** | **1** |
| *"walked is the floor and it is assertTrue(acts) from test_reason_visible.py"* | **0** | **1** |
| *"and SKIP_DIRS came out, which is where the quantity went"* | **0** | **1** |
| *"the 0 was the prune, not the tree"* | **0** | **1** |
| *"a suite total being the one number the row below forbids"* | **0** | **1** |
| *"this file is under ROOT by construction"* | **0** | **1** |

***Six for six. Every sentence this round wrote carries the F57 species, and
the file's own instrument catches all of them.***

**The membership table rebased on every declared name** — the four drives above,
both shas, wrong-counts unmoved.

**`--self-test`: 190 pass / 0 FAIL, `self-test: ALL PASS`, exit 0**, in repo.
Isolated control root, `cwd` at the root: **190 / 0 / exit 0 — identical.**
Round eleven's cure to the F31 location confound survives this round.

**The full shard.** `crucible/check_census.py` has **no test module of its own**
— `grep` for `check_census` across every `*.py` in the repo returns the file
itself and nothing else. The module that actually reads it is
**`test_fictional_register`**, which sweeps the tree including `crucible/`, and
it sits in **shard 1 of 6** (19 modules). `discover()` → 109 modules,
`partition(…, 6)`, `check_complete` → `[]`. **Shard 1 run in full, serially, in
one `unittest` invocation under `SPINE_TEST_WORKER=120`, never through
`run_shard()`. **`Ran 282 tests in 295.982s — OK`, exit 0.**

**`test_fictional_register` re-run alone, on the tree carrying BOTH this
record and the modified artifact: `Ran 7 tests … OK`, exit 0.**

---

## ONE DELETION TAKEN OUTSIDE THE THREE DEBTS, DECLARED

Door twelve's **MINOR 2** — *"only a prefix spelled entirely from the mark
alphabet survives"* — is a **false universal**, and it sits inside the sentence
DEBT 2 required me to rewrite. **Driven by this hand before cutting it**, with
`hostkey` declared: `'.hostkey'` is **CLOSED** (`split('.')` → `['', 'hostkey']`,
the stem is a whole component) and a bare leading dot is not in the mark
alphabet `~#`. `.~lock.hostkey#` is CLOSED too. **The clause is false, its
direction was safe — it understates the guard — and it is gone.** The counted
claim beside it (*1 of 7 against 7 of 7*) is untouched.

*This is the "something comes out" the charge required, and it is a false
sentence rather than a working disclosure.*

---

## EVERY CLAIM I COULD NOT FULLY DERIVE

1. **My growth classifier is mine.** It agrees with door twelve's *exactly* on
   code (2,107), `#:` (1,986) and plain `#` (196) at the baseline, and differs
   by 94 on the docstring/blank split — blank lines *inside* docstrings. The
   figures above use door twelve's convention so they are comparable. **The
   deltas are unaffected by the convention.**
2. **The 0.545 s cost of removing the prune is this machine's.** It is a
   function of how much `node_modules` this checkout carries; **on a clean CI
   checkout `node_modules` is absent** (0 tracked files, gitignored), so the
   unpruned walk there is far smaller and the row's `got=` will read closer to
   `1 refused / 0 plain`. **Not measured on CI. The number in the file is
   labelled as this tree's.**
3. **`spine-the62`.** Read once by `docker ps -a --format`, `Exited (255)` at
   open and at close. Nothing else about it is known to this hand.
4. **The four separator conventions and the twelve-member prefix class** are
   door twelve's measurements. I did not re-derive them and I make no claim
   about them.
5. **Whether any editor on this machine writes `.envrc~`** — not driven,
   **sixth record.** Dormancy unimproved.
6. **The round-nine 40-of-45 disjointness figure** stays unverified. A seventh
   hand has now not reconstructed it.
7. **The SMB share, exFAT and the bind mount** — no share and no sudo in this
   lane, **eleventh record.** Unimproved.
8. **My sabotages and reverts are mine** — S1–S3, D4, D5 and the F61 revert,
   each defined at ONE named site, each `assert`ed to exactly one occurrence
   before it was written, each run in its own root outside the repo. **I make
   no disjointness claim about them.**
9. **I did not audit whether the ban's regex has a false positive nobody has
   written yet.** I enumerated its hits on this file — seven, all stale — and
   named the escape. A three-digit-over-one-digit ratio that a future round
   genuinely needs would red falsely, and the row's message does not say so.
10. **I am not claiming the floor bounds the class of ways this row can go
    silent.** It closes the three sabotages a door named and the arm it does
    not close is stated above.

---

## THE QUESTION THE CHARGE ASKED — IS THERE A RULE THAT MAKES THE SPECIES STRUCTURALLY IMPOSSIBLE?

**No single rule, and the honest reason is that "a claim in prose that nothing
executes" is not one species. It is three, and only one of them is curable by a
rule.**

**(a) A number about the artifact AS IT STANDS, which nothing executes and no
protocol obliges anyone to execute.** F61's seven totals. F62's report half.
**Curable, and curable by a row, because the number is re-derivable at run
time by definition.**

**(b) A number about the artifact as it stands which a PUBLISHED CRITERION
obliges a fresh hand to re-derive every round.** The 21-name census table,
under falsifiability criterion (i). **Already executed — by a person, on a
schedule, with independence a row cannot supply. A row here trades a second
implementation for a first one and is a downgrade.**

**(c) A number about a PAST DRIVE — a fixture that no longer exists, a prior
sha, a wall-clock timing, a revert result on a suite that has since grown.**
**Structurally incurable. It cannot be asserted because it cannot be
re-derived.** Any rule that tried to reach it would become a suppression list,
which is the species wearing a permit.

**So the rule the file could adopt is not "every number gets a row". It is a
triage, and it is one sentence:**

> ***Every live number in this file is either asserted by a row or named in the
> falsifiability criterion as a door's obligation. A number that is neither is
> DELETED, not corrected. A number about a past drive carries its sha and is
> never re-derived.***

**That rule decided all three of this round's debts and it decided them
differently** — a row for F61, a floor for F62, a refusal for the table — which
is the test of whether a rule is doing work or is a slogan.

**AND THERE IS ONE ENFORCEABLE SUBCLASS INSIDE (a), WHICH IS WHAT THIS ROUND
BUILT.** *A number whose value is a function of the SUITE rather than of the
SUBJECT is never information.* The `--self-test` pass total is the pure case:
it changes whenever anyone adds a row, and the informative half — *which rows
reddened* — is independent of it. **Seven of seven in this file were stale.**
Its members are enumerable and each is a spelling a row can refuse: the pass
total, the row count, this file's own line count, the `#:` line count. **The
ban shipped here covers the first. The other three are unwritten and are the
next site.**

**What no rule reaches, and it goes to the founder as the finding:** *(c) is
permanent.* This file is 62% prose and a large fraction of that prose is
historical drives on shas that are gone. **Those numbers cannot be made
executable and they should not be deleted — they are the campaign's evidence.**
The only discipline available for them is the one the file already keeps:
**write the sha beside the number.** Where the sha is missing, the number is
unfalsifiable, and there are numbers in this file with no sha beside them. *That
is the honest residue, it is not curable by a rule, and a hand that promises
otherwise is writing a claim nothing executes.*

---

## THE ARTIFACT AT CLOSE

`crucible/check_census.py` — **376,375 bytes / 6,005 lines**, sha
`20a4098df41b83a2b61879a96ec2d3fbef87e44d05c75f79f1391e2b9518285e`,
`--self-test`
**190 pass / 0 FAIL**, exit 0. Baseline `d66e69b5…` intact outside the repo and
re-sha'd at close. Twelve §22 sentinels and `sheets/` byte-identical. `.pyc` 207
at open and 207 at close. **Nothing in the repo was written by this hand except
this record and the artifact.**
