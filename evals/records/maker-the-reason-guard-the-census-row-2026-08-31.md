# MAKER RECORD — THE REASON GUARD, THE CENSUS ROW (2026-08-31)

## THE ONE-LINE VERDICT

**BUILT. The class is CLOSED — and NOT by the cure the door proved, because
that cure CANNOT RUN HERE.**

The door was right that a real parse closes the class, and this hand confirms it
by driving one. **It was wrong that this makes `R5real` a cure this repo can
have.** Derived three ways below: `@babel/parser` is a transitive dev package no
manifest declares, `web/node_modules` is git-ignored and absent from a clean
checkout, **the CI job that runs this module's shard installs Python and nothing
else**, and the shipped runtime image carries no node at all. **A guard that
cannot fire in CI is an ABSENT guard.**

So the middle was taken. **`test_no_act_certifies_on_an_atom_this_guard_cannot_read`
closes the same class with no parser, no dependency and no CI change** — 0 of 14
escapes survive it, including the always-armed `useCallback` the door found and
today's guard greens, **at a measured cost on this tree of ZERO.**

---

## HYGIENE

`docker info` answered **FIRST** — exit 0, alive — and again the moment a run
came back red, which is how that red was correctly read as a container-name
collision between two of this hand's own concurrent runs rather than a code
regression. `SPINE_TEST_WORKER=116` throughout, never unset, never another
number. `python3 -B` and `PYTHONDONTWRITEBYTECODE=1` on every drive; every run
captured whole to a file; no compound `&` chains; every glob quoted.

**`.pyc`: 207 at open, 207 at close.** **`spine-the62` never touched** — read
once by `docker ps -a --format`, `Exited (255)`; nothing `rm`'d, `stop`'d,
`prune`d or `pkill`ed. The only container this hand used is
`spine-intake-test-pg-116`, which is its own.

**Every fixture is OUTSIDE the repo**, in `~/Downloads/o1a-mk116-fx/`
(`sweep116.py`, `realparse116.cjs`, `shadow116.cjs`, `price116.py`,
`species116.py`, `accounting.py`, `subject-BEFORE.py`, and their captures).

**Twelve §22 sentinels plus `sheets/` sha'd at open AND close — byte-identical.**
**EXACTLY ONE NEW FILE: this record.** One edited file: the subject.

---

## PART ONE — THE AVAILABILITY DERIVATION, WHICH DECIDES THE ROUND

The door closed the class with `R5real`, built on `@babel/parser` 7.29.8 in
`web/node_modules`. The subject is a **Python** module in **shard 6 of 6** of the
sharded oracle. **Can a real parse run here, at test time, in CI?**

### 1 · Is `@babel/parser` DECLARED, or merely installed today? — **UNDECLARED.**

`web/package.json` declares 3 dependencies and 10 devDependencies. **`@babel/*`
appears in none of them.** Driven through `web/package-lock.json`:

```
node_modules/@babel/parser   7.29.8   dev: true
  parents: @babel/core, @babel/generator, @babel/template, @babel/traverse,
           @types/babel__core, @types/babel__template   — all dev, all transitive
```

The lockfile's root package (`""`) names no babel at all. It arrives beneath
`@vitejs/plugin-react`. **A package you did not declare is a `node_modules` you
do not control** — a dedupe or a minor bump of the plugin can move it, and
nothing in this repo would notice. Using it means **promoting it to a declared
dependency**, which is an edit to `web/package.json` and the lockfile. That is a
FORK, not a build, and it is outside this hand's bounds by the charge's own
words.

### 2 · Does the CI job that runs this module's shard have node and those modules? — **NO.**

`.github/workflows/ai-code-gates.yml` is SEALED and readable. The `gates` job —
`name: shard ${{ matrix.shard }} of 6`, the job this module runs inside — has
exactly four steps:

| step | what it installs |
|---|---|
| `actions/checkout@v4` | the repo |
| `actions/setup-python@v5` | Python 3.12 |
| `Install toolchain` | `psycopg[binary]`, `fastapi`, `uvicorn`, `procrastinate`, `httpx` |
| `Run the oracle` | `python evals/run_evals.py` |

**No `actions/setup-node`. No `npm ci`. No `working-directory: web`.** And
`web/node_modules` is git-ignored — `web/.gitignore:1`, and
`git ls-files web/node_modules` returns **0 tracked files**, so a clean checkout
has no `node_modules` to find. The runner image happens to carry a `node`
binary; **it does not carry `@babel/parser`, and nothing in this job puts it
there.**

The console's own `web-tests` job DOES run `actions/setup-node` + `npm ci` — but
that job runs `vitest`, not the Python oracle. **It is a different module and a
different decision.**

### 3 · Does the shipped runtime carry node? — **NO, and the Dockerfile says so.**

Stage 1 is `FROM node:26-slim AS console`. Stage 2 is `FROM python:3.14-slim`.
The file's own comment, unedited:

> *"Node is pinned to the version that produced the measured build (v26 local),
> and it is BUILD-ONLY: nothing from this stage but `dist/` reaches the runtime,
> and **no node process exists in the deployed image**."*

### THE CONCLUSION, AND IT IS THE ROUND'S RESULT

**`R5real` is not a cure this repo can have in this module.** Running it here
requires (a) editing the SEALED `gates` job to add node and `npm ci`, and (b)
promoting a transitive dev package to a declared dependency. Both are sealed or
forbidden ground. And the fallback that would dodge both — *skip the parse if
node is absent* — is exactly **F62**, a check whose silence and success are
indistinguishable: CI would print a green it never earned.

**The door's sentence *"a real parser closes the class"* is TRUE. Its sentence
*"R5real strictly dominates"* is true only over axes it measured, and
AVAILABILITY is not one of them. On this tree, a rule that cannot execute scores
zero on every axis at once.**

---

## PART TWO — WHAT WAS BUILT, AND WHY IT IS THE MIDDLE AND NOT THE FORK

`test_no_act_certifies_on_an_atom_this_guard_cannot_read`, plus two small
functions: `_carries` (the ONE decision `ungated` makes about an atom, lifted so
one predicate serves both rows) and `certifications` (the atoms `ungated`
BELIEVED, as against the disjuncts it REFUSED).

**The lift is behaviourally identical** — the full price table is byte-for-byte
unchanged across it, `diff` empty.

### The price, driven over ALL of `web/src`, not a construction

| measured | value |
|---|---|
| files walked (`.ts`/`.tsx`, all of `web/src`) | **26** |
| arming edges | **31** — the same 31 door five measured independently |
| **distinct atoms in the whole console** | **12** |
| atoms touching `hasVisibleCharacter` | **3** — `(reason)`, `(assignee)`, `(card)` |
| of those, the BARE call | **3 of 3** |
| disagreements between R0 / R5real / the census row, by site | **0** |

**There is not one wrapped gate atom in the entire console.** That is why the
row's cost is zero, and it is a stronger footing than any constructed
population: it is the census, not a model of one.

| rule | escapes still GREEN (of 14) | lawful reddened (of 8) | real acts reddened |
|---|---|---|---|
| **R0 — shipped** | **14 / 14** | 0 / 8 | 0 / 8 |
| **the census row** | **0 / 14** | 3 / 8 | **0 / 8** |

The three lawful shapes it reds are `useMemo(() => gate && !sending, deps)`,
`Boolean(gate)` and `gate === true` — **each measured ZERO times across all 28 tracked `.ts`/`.tsx` files in the repo.**
`!!gate` and `draft ? gate : gate` stay GREEN for free, being structure `_parse`
already reads.

### SPECIES TEST — driven on the REAL rows, with the confound check

The module was served a mutated `CaseRoom.tsx::SignPanel` **in memory**; the repo
tree was not edited.

| mutation | ACT ROW (shipped) | CENSUS ROW (new) |
|---|---|---|
| `useCallback(() => gate, deps)` — **armed ALWAYS** | **PASS** | **RED** |
| `Boolean(!gate)` — armed while the reason is EMPTY | **PASS** | **RED** |
| `[draft, gate].some(Boolean)` — arms on `draft` | **PASS** | **RED** |
| **CONTROL** — the shipped gate, untouched | PASS | **PASS** |

**CONFOUND CHECK, both directions.** The act row PASSES on all three escapes, so
the census row is not a second spelling of a check that already exists — it reds
what nothing else sees. The control passes on both rows, so the red tracks the
mutation and not the harness. **And the confound check earned its keep: its first
run showed the control RED, which was a wrong row name in this hand's driver, not
a defect in the guard. A species test without a control would have shipped that
as a finding.**

### THE TWIN QUESTION, ANSWERED ON THIS ROW

*Is this a check whose SILENCE and whose SUCCESS are indistinguishable?* **No,
and the reason is a landed idiom in this file.** The row asserts its own
denominator INSIDE the loop: every act, for every reason it posts, must yield at
least one certifying atom. `blocks()` going blind reds this row rather than
emptying it. It does not lean on the sibling act row for that floor, because a
denominator asserted in another row is a coupling one edit can break.

### AND THE HONEST HALF: IT REDS THE SAME INPUTS A FAIL-CLOSED `ungated` WOULD

**Stated in the file, not glossed.** The census row and R3 have the same trigger
and the same remedy — write the bare gate. **The blocking effect on a build is
identical.** What differs, and it is the whole of the difference:

1. **The accusation is TRUE.** R3 tells an engineer whose `useMemo` really does
   gate that *"your control is not gated"* — false, and door five's maxim is
   about exactly that kind of red. This row says *"this guard accepted an atom it
   cannot read"*, which is true of the guard and not an accusation about the code.
2. **`ungated`'s contract is untouched.** The ACT still passes; every other
   consumer of `ungated` keeps today's meaning. R3 changes what the guard
   CERTIFIES, which is the contract ground the predecessor was right about.
3. **Widening is one predicate in one place** (`_carries`), and can only ADD
   certifications — so it is the direction that must be measured before it ships.

**This hand does not claim that difference settles the founder's question. It
claims the question is now narrower and cheaper than either predecessor stated
it.**

---

## PART THREE — THE FOURTEENTH ESCAPE, VERIFIED FROM SOURCE

`useCallback(() => hasVisibleCharacter(reason), [reason])`. Read from React's own
source in `web/node_modules`, **both paths, not from memory** —
`react-dom/cjs/react-dom-client.development.js:8758`:

```js
function mountCallback(callback, deps) { …; return callback; }
function updateCallback(callback, deps) { …; return prevState[0]; …; return callback; }
function mountMemo(nextCreate, deps) { var nextValue = nextCreate(); …; return nextValue; }
```

`useCallback` returns **the callback**; `useMemo` returns **its value**. So the
binding is a FUNCTION, always truthy, `!ready` is always `false`, and **the
control is ARMED ALWAYS** — not merely while the reason is empty, which is what
made the two the file calls worst. **Today's `|` rule GREENS it.** It is now in
the file's disclosed set, and the superlative it invalidates was corrected in the
same edit.

**Not a live defect:** all 19 `useCallback` sites in `web/src` wrap a
side-effecting function or a setter; **not one is a boolean gate.** Re-derived
here, and the door's idiom census re-derived with it: `useMemo` **0**,
`Boolean(` **0**, `=== true` **0** across all 28 tracked `.ts`/`.tsx` files.

---

## PART FOUR — THE THREE CORRECTIONS THE FOUNDER MUST NOT RECEIVE UNCORRECTED

`maker-the-reason-guard-fail-closed-2026-08-31.md` is DIRTY, not landed. It is
corrected here by name; not one byte of it was edited.

1. **FATAL — *"the file's remedy sentence is false."*** It is **TRUE**. A real
   parse does close the class; this hand drove `@babel/parser` over every atom in
   `web/src` and confirms the door. **Do not send this claim.** *(And the file's
   sentence now carries the further finding that the remedy is unreachable from
   this module — which is not the same as false.)*

2. **SEVERE — *"a sealed door already blessed this decline."*** Door five
   examined the `,` cut; it never reached fail-closed. **And the predecessor's own
   headline — *"nobody measured whether fail-closed reds anything"* — contradicts
   its own ground 1: both cannot stand.** It leans on a seal as precedent while
   proving in the same record that the seal never reached the question. **Do not
   send this framing.**

3. **SEVERE — the fork presented as a binary.** (A) keep R0 / (B) take R3 omits
   the middle the predecessor declared foreclosed. **It is not foreclosed: it is
   built, driven, and it costs zero.** It closes what (A) leaves open without
   changing the contract (B) changes. **Do not send the menu without it.**

**And the predecessor's own strongest sentence stands and is confirmed:** *"an
empty population … a measurement with no discriminating power at all."* That is
the honest reading of 0-refused-for-0-caught and this hand did not improve on it.

---

## PART FIVE — A CORRECTION THE DOOR OWES, DRIVEN

The door named `path.scope.getBinding` as the closure for `R5real`'s shadowing
ceiling and drove it on **three synthetic programs**. The charge asked for it on
real console code. Driven:

| case | door's test (binding ⇒ shadowed) | by `kind` | by import SOURCE |
|---|---|---|---|
| **HONEST `useMemo` imported from `react` — the console's own shape** | **SHADOWED** ✗ | safe | safe |
| HONEST `Boolean`, unshadowed global | safe | safe | safe |
| ATTACK `useMemo` shadowed by a local `const` | SHADOWED ✓ | SHADOWED ✓ | SHADOWED ✓ |
| ATTACK `Boolean` shadowed by a local `const` | SHADOWED ✓ | SHADOWED ✓ | SHADOWED ✓ |
| ATTACK `useMemo` imported from NOT-`react` | SHADOWED ✓ | **safe** ✗ | SHADOWED ✓ |

**The door's closure, as driven, reds the honest React import** — and an import is
what real React code always is. Swept over the console itself: **28 of 28**
references to `Boolean`/`useMemo`/`useCallback`/`hasVisibleCharacter` in
`web/src` return a binding of kind `module`, i.e. an import. The door's three
programs used two local `const`s and one global and so never met the case the
console actually writes. Refining by `kind` fixes that but opens a false GREEN.
**Only resolving the import source separates all five, and that is a third step
the door named neither as done nor as owed.** Its own disclosure 3 says the scope
check was driven separately from the parse; this is the cost of that.

**This does not overturn the door's headline** — a real parse still closes the
class. It means `R5real`'s named ceiling is not yet closed, on top of not being
runnable.

---

## THE CLOSE

`test_reason_visible` at open **`Ran 22 tests in 34.232s` · `OK`**; at close
**`Ran 23 tests in 33.080s` · `OK`** — the new row is the 23rd.

**Shard 6 in full, all 18 modules, one invocation, `SPINE_TEST_WORKER=116`:
`Ran 313 tests in 369.969s` · `OK` · exit 0.** That is the predecessor's 312
plus this row, and the subject's own 23 are inside it.

**A FIRST SHARD RUN CAME BACK `FAILED (errors=2)` AND WAS NOT A REGRESSION.**
`docker info` was answered first, then the errors read: `setUpClass` on
`test_criteria_declared` and `test_epoch_hold`, both
`relation "schema_migrations" already exists` — this hand had left a
subject-only run and the shard run concurrent on the SAME worker container.
Serialised, with a fresh container this hand owns, the shard is green. **Two of
this hand's own processes on one worker id read exactly like a code regression,
and only the daemon-first habit and the error text told them apart.**

`test_fictional_register` on this record: **`Ran 7 tests in 3.247s` · `OK`**.

Twelve §22 sentinels + `sheets/` sha'd at open and close — **`diff` empty.**
`.pyc`: **207 at open, 207 at close.** HEAD `83f603d` at both ends.

### GROWTH ACCOUNTING

**Baseline sha of the subject at open:**
`f4340618ee5296fe4a55a2bf191b4675266e6bee33bfffbb0046843e68e2f604`
(`packages/spine/tests/test_reason_visible.py`, HEAD `83f603d`).

| | prose | code | total | ratio | share |
|---|---|---|---|---|---|
| before | 798 | 673 | 1579 | 1.1857 | 54.25% |
| after | 851 | 721 | 1685 | **1.1803** | **54.13%** |
| delta | **+53** | **+48** | +106 | **−0.0054** | **−0.12pp** |

**Prose grew and this hand says so.** What came out to pay for it: the
`_OPAQUE_ALT` note (−2, its "open class" language is now false), the widening
paragraph folded to one sentence (−6), and **this hand's own row docstring cut
from 43 lines to 28 (−15)** when the first draft duplicated the ceiling note's
price. **The ratio and the share both FELL**, and the mechanism is stated rather than
claimed: this change's MARGINAL ratio is 53:48 = **1.10**, below the file's
standing **1.19**, so adding it lowers both. **Prose still grew by 53 lines in
absolute terms and this hand does not dress that up as a cut.** What it bought:
a fourteenth escape that arms a control ALWAYS, the availability derivation that
retires the parser remedy for this module, and a row that closes the class.

---

## WHAT THIS HAND COULD NOT FULLY DERIVE

1. **CI behaviour is read from the workflow file, not observed.** No CI run was
   triggered. The three availability findings are read off
   `ai-code-gates.yml`, `web/package-lock.json`, `web/.gitignore` and the
   `Dockerfile` — every one of them a file in the tree, sha'd, and quoted above.
   **What is NOT derived is whether a GitHub runner image's preinstalled node
   would matter; it cannot, because `web/node_modules` is absent regardless.**

2. **The 8 lawful and 14 escape shapes are a construction**, inherited from the
   file's own disclosed ten plus the door's additions plus the fourteenth. **The
   figures that depend on NO construction are the ones this record leans on: 26
   files, 31 edges, 12 distinct atoms, 3 gate-bearing, 3 of 3 bare, and 0
   disagreements by site.** Those are a census of the tree.

3. **The census row's cost is zero TODAY and is not zero in general.** It reds
   three lawful wrappers. That they occur zero times is measured; that they will
   keep occurring zero times is not derivable.

4. **`R5real` was re-driven only over the real atom census, not over the door's
   full 15-shape set.** This hand had no need to: the availability derivation
   retires the rule before its accuracy matters. **The door's escape arithmetic
   is inherited, not re-measured**, except where the price table above re-drove
   it.

5. **Whether the middle is a maker's to take at all** is the one thing here that
   is a judgement and not a measurement. It reds the same inputs a fork would.
   This hand built it on the ground that the ACT's verdict and `ungated`'s
   contract are untouched, that the message is true, and that the charge asked
   for the best thing that CAN run. **A founder who reads that difference as
   cosmetic should revert one row; the diff is one method and two small
   functions, and `_carries` is the single place a widening lives.**

6. **`Dispatch.tsx:547` was not re-chased.** The door settled it on three
   independent grounds. Inherited.
