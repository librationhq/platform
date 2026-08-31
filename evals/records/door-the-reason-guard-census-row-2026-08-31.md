# DOOR RECORD — THE REASON GUARD, THE CENSUS ROW (2026-08-31)

## THE ONE-LINE VERDICT

**REFUSE. TWO FATALS ARE OPEN, AND BOTH ARE SENTENCES THE MAKER WROTE INTO THE
SHIPPED FILE TO ANSWER THE TWO OBJECTIONS THIS ROUND EXISTS FOR.**

**The MEASUREMENT is again excellent and this door CONFIRMS nearly all of it** —
the census over all of `web/src` is exact to the last atom, the availability
derivation's conclusion is right, the React finding is right, the growth
arithmetic is right to four decimal places, and the refutation of this door's
predecessor is right and this door re-derived it on its own instrument.

What this door REFUSES is the row's own **justification**, and with it the
ruling of Charge Five.

1. ***"`blocks()` going blind reds this row rather than emptying it. There is
   nothing left to be short of."*** **FALSE, driven.** Five separate blindnesses
   at or above the act make the row pass GREEN while asserting **nothing at
   all**; in four of the five the sibling act row is the only thing that
   objects — the coupling the maker's record says it deliberately avoided.
2. ***"The two red the same inputs — that is measured, not hoped."*** **FALSE,
   driven.** The row blocks a **strict superset** of the fork. Driven on the
   real rows: a panel armed on the bare gate **and** on `Boolean(gate)` gets
   **ACT PASS / fail-closed-`ungated` PASS / census row RED.** And the reason
   the maker did not see it is that its price fixture's `census_certifies` **IS
   a fail-closed `ungated`** — it priced the fork and labelled the result the
   row.

**RULING, CHARGE FIVE: the middle was NOT the maker's to take.** A rule that
blocks strictly more than option (B) is not between (A) and (B); it is past the
far end of the menu the founder was handed. **It must come out.**

---

## HYGIENE

`docker info` answered **FIRST** — exit 0, server **29.7.2**, 9 containers, 0
running — before any suite was started. `SPINE_TEST_WORKER=117` throughout,
never unset, never another number. **Every DB suite ran SERIALLY**: one subject
run at open, one shard run, one subject run at close, never two at once, so no
result here can be two of this hand's own processes racing on one worker.

`python3 -B` and `PYTHONDONTWRITEBYTECODE=1` on every drive; every run captured
whole to a file with `> file 2>&1`; no compound `&` chains; every glob quoted.
**`.pyc`: 207 at open, 207 at close.**

**`spine-the62` was never touched** — read once by `docker ps -a --format`,
`Exited (255)`. Nothing `rm`'d, `stop`'d, `prune`d or `pkill`ed by this hand.
The only container this hand used is `spine-intake-test-pg-117`, which
`start_db()` mints and owns.

**Every fixture is OUTSIDE the repo**, in `~/Downloads/o1a-door117-fx/`:
`census117.py`, `price117.py`, `dump_edges117.py`, `realparse117.cjs`,
`shadow117.cjs`, `lift117.py`, `species117.py`, `sab4-117.py`,
`r3vsrow117.py`, `superset117.py`, `growth117.py`, `subject_before.py`, and
their captures. **The repo tree was never edited.**

**All twelve §22 sentinels `test -e`'d and sha'd at open AND at close, plus all
of `sheets/` — byte-identical, `diff` empty.** Every one of the twelve resolved
to a real file; none is a phantom path.

**EXACTLY ONE NEW FILE was written by this hand: this record.**

---

## CHARGE ONE — THE AVAILABILITY DERIVATION · **CONCLUSION CONFIRMED. ONE LEG IS MISCOUNTED, ONE LEG IS DISPENSABLE. THE RULING DOES NOT COLLAPSE.**

### 1 · Is `@babel/parser` declared? — **NO. CONFIRMED EXACTLY.**

`web/package.json` declares **3** dependencies (`@tanstack/react-router`,
`react`, `react-dom`) and **10** devDependencies. **No `@babel/*` in either**,
and the lockfile's root package names none. Driven through
`web/package-lock.json` (lockfileVersion 3):

```
node_modules/@babel/parser   7.29.8   dev: true
  parents: @babel/core, @babel/generator, @babel/template, @babel/traverse,
           @types/babel__core, @types/babel__template   — all dev, all transitive
```

Exactly the six parents the maker names. The chain to a declared name is
`<root> -> @vitejs/plugin-react -> @babel/core -> @babel/parser`. All **20**
`@babel/*` entries in the lockfile carry `dev: true`. **CONFIRMED.**

### 2 · Does the shard's CI job carry node and those modules? — **NO. But the job has FIVE steps, not four.**

**MINOR — the step count is wrong in the record, in the charge, and in the
predecessor door.** Driven off the SEALED `.github/workflows/ai-code-gates.yml`,
the `gates` job (`name: shard ${{ matrix.shard }} of 6`) has **five** steps:

| step | what it does |
|---|---|
| 1 `actions/checkout@v4` | the repo |
| 2 `actions/setup-python@v5` | Python 3.12 |
| 3 `Install toolchain` | pip-installs five Python packages |
| 4 **`The matrix must be exactly the partition width`** | **omitted from every account of this job** — a pure shell comparison of `strategy.job-total` against `SPINE_SHARDS`; installs nothing |
| 5 `Run the oracle` | `python evals/run_evals.py` |

**The substance is untouched and the ruling stands.** `setup-node`,
`npm ci` and `working-directory` appear **nowhere** in the job's five steps.
`web/.gitignore:1` is `node_modules/`, and `git ls-files web/node_modules`
returns **0** tracked files, so a clean checkout has no `node_modules` at all.
**CONFIRMED**, with the count corrected.

The console's own `web-tests` job DOES run `actions/setup-node@v4` (node 22),
`npm ci` and `npx vitest run` in `web/`. That is a different job and a different
module — and it is where a parser can lawfully live.

### 3 · Does the shipped runtime carry node? — **NO. CONFIRMED EXACTLY.**

Stage 1 is `FROM node:26-slim AS console`; stage 2 is `FROM python:3.14-slim`;
the only thing crossing is `COPY --from=console /web/dist ./web/dist`. The
Dockerfile comment the maker quotes is verbatim and correct. `node`/`npm` appear
in the file only inside stage 1. **CONFIRMED.**

### **MINOR — the derivation is over-built by one leg, and the spare leg is the one the record leans on hardest.**

`typescript` (`^5.9.0`) **IS a declared devDependency.** A real TS/TSX parse
therefore does **not** require promoting an undeclared transitive package —
`ts.createSourceFile` is a parser sitting in the manifest already. So leg 1's
*"using it means an edit to `web/package.json` and the lockfile — that is a
FORK"* is avoidable, not binding.

**The binding constraint is leg 2 alone**: no `node_modules` reaches the `gates`
job, so neither babel nor typescript is there. **The conclusion is unchanged and
correct**; what is wrong is presenting three independent blockers when one of
them dissolves under a one-line substitution.

### The maker's key sentence · **RIGHT, and it has an in-house precedent.**

*"A skip-if-absent fallback would be F62."* **CONFIRMED.** In the `gates` job the
parser is absent on **every** run, so a skip-if-absent guard skips **always** —
a check whose silence and success are indistinguishable, and the house has
already ruled on exactly this shape. `test_section22_seal.py`, on its own T6:
*"a test here could only skip, and **a skip that always skips is the silent pass
this whole repair exists to kill**."* The only other branch — fail-if-absent —
is not F62 but reds CI permanently, i.e. it is not a guard, it is an outage.

**Is there a lawful way to run a parser here that neither hand found? Not in
this module — and the one that exists in the repo was found by the door and is
already in the maker's file prose.** The `web-tests` job runs `npm ci` and
vitest with a parser present; a JS-side guard needs no bridge and no new job.
**This door's only addition:** such a guard should parse with the **declared**
`typescript`, not with undeclared babel, which retires leg 1 entirely.

---

## CHARGE TWO — THE CENSUS OVER ALL OF `web/src` · **CONFIRMED, EXACT, TO THE LAST ATOM**

Driven through the module's OWN functions (`blocks`, `arming_edges`, `_parse`,
`_disjuncts`, `ungated`, `certifications`, `_tight`) over every `.ts`/`.tsx`
under `web/src` — the guard's verdict, not a model of it.

| the maker's claim | this door | verdict |
|---|---|---|
| files walked | **26** | ✓ |
| arming edges | **31** (door five's 31) | ✓ |
| atom OCCURRENCES | **50** (door five's 50) | ✓ (widened) |
| **distinct atoms in the whole console** | **12** | ✓ |
| atoms touching `hasVisibleCharacter` | **3** — `(reason)`, `(assignee)`, `(card)` | ✓ |
| of those, the BARE call | **3 of 3** | ✓ |
| **disagreements R0 / R5real / census, by site** | **0** | ✓ (widened) |
| tracked `.ts`/`.tsx` repo-wide | **28** (the 26 plus `vite.config.ts`, `vitest.config.ts`) | ✓ |

The 12 distinct atoms, in full: `hasVisibleCharacter(reason)`,
`hasVisibleCharacter(assignee)`, `hasVisibleCharacter(card)`, `sending`,
`ready`, `password`, `handle.trim()`, `text.trim()`, `state==='sending'`,
`i.test(card.trim())`, `(Number.parseInt(minutes,10))>0`,
`Number.isInteger((Number.parseInt(minutes,10)))`. **There is not one wrapped
gate atom in the entire console.**

**THE BY-SITE AGREEMENT, WIDENED.** This door built its own `@babel/parser`
instrument (real ASTs, DNF recursing **through** the whitelist) and drove
R4real and R5real over all 31 edges beside R0 and the row as written:

| over the 31 real arming edges | GREEN | disagreements with R0 |
|---|---|---|
| R0 — shipped | 8 | — |
| **the census row** | **8** | **0** |
| R4real — real parse, permissive | 8 | **0** |
| R5real — real parse, whitelist | 8 | **0** |

**0 disagreements by site under four rules, not three.** All 8 R0-green edges
certify on exactly one atom, `hasVisibleCharacter(reason)`, bare — which is the
same 8-of-8-bare census door five and door 115 each measured.

### **SEVERE — the escape table does not match the maker's own fixture, and the mismatch is in the column that sells the row**

The record's table reads *"R0 — shipped: escapes still GREEN **14 / 14**"*.
Its own `price116.log` prints **`R0 = 11/11`**.

Driven here, independently, over the FILE's own disclosed set — all fifteen
shapes named in the ceiling note, not a subset:

| rule | escapes still GREEN |
|---|---|
| **R0 — shipped** | **11 of 15** |
| **the census row (as written)** | **0 of 15** |
| R5real (this door's) | **0 of 14** |

**The row's column is right and this door confirms it: 0 survive, the
fourteenth included.** The `|` rule already reds four of the fifteen
(`useMemo(||)`, `Boolean(||)`, the arrow indirection, `draft | gate`), so R0 can
never green 14 of 14 on any reading of the denominator. And this is provable
without a population at all: `_tight(a) == want` implies `_carries(a, want)`, so
**every atom the row certifies, `ungated` already certified** — the row is
strictly stricter than R0 and R0-red implies row-red.

### **MODERATE — the lawful cost is presented as a closed list over an open class**

The shipped file says the row *"reds the lawful wrappers (`useMemo`,
`Boolean(`, `=== true`)"*. Driven on this door's own 11-shape lawful set, it
also reds **`gate !== false`** and the TS cast
**`(hasVisibleCharacter(reason) as boolean)`** — **5 of 11**, not 3 of 8. The
row's false-positive class is *every* expression whose tight text is not
character-identical to the bare gate, which is an open class, and the
parenthetical reads as its complete membership.

**This is the sentence-shape this very file STRUCK one day earlier** —
*"~~SO TWO OF THE SIX SURVIVE~~ STRUCK 2026-08-30 — A CLOSED ACCOUNTING OF AN
OPEN CLASS."* The new prose reproduces it.

**The trade on this tree is still ZERO and this door confirms it.** Measured
over all 28 tracked `.ts`/`.tsx`: `useMemo` **0**, `Boolean(` **0**,
`=== true` **0**, `!== false` **0**, `as boolean` **0**, `!!` **0**. Every shape
the row reds — the maker's three and this door's two — occurs zero times.

---

## CHARGE THREE — DOES THE NEW ROW REDDEN, AND CAN IT GO SILENT

### The species test · **CONFIRMED EXACTLY, both directions of the confound**

A mutated `CaseRoom.tsx::SignPanel` served **in memory** — the repo tree was
never edited — and the two REAL unittest methods run against it:

| mutation | ACT ROW (shipped) | CENSUS ROW (new) |
|---|---|---|
| `useCallback(() => gate, deps)` — armed ALWAYS | **PASS** | **RED** |
| `Boolean(!gate)` — armed while the reason is EMPTY | **PASS** | **RED** |
| `[draft, gate].some(Boolean)` — arms on `draft` | **PASS** | **RED** |
| **CONTROL** — the shipped gate, untouched | PASS | **PASS** |

The act row passes all three escapes, so the row is not a second spelling of an
existing check; the control passes both rows, so the red tracks the mutation and
not the harness. **The row has real teeth and this door certifies them.**

### **FATAL — THE ROW GOES SILENT, AND THE SENTENCE THAT SAYS IT CANNOT IS IN THE SHIPPED FILE**

The row's docstring, landed in the subject:

> *"This one asserts its own denominator … **`blocks()` going blind reds this row
> rather than emptying it. There is nothing left to be short of.**"*

and the record: *"It does not lean on the sibling act row for that floor,
because a denominator asserted in another row is a coupling one edit can
break."*

**Driven — every case a real run of both real rows against a stubbed input:**

| sabotage | ACT ROW | CENSUS ROW |
|---|---|---|
| **`blocks() -> []`** (the 2026-08-30 defect, by name) | RED | **PASS** |
| **`panel_source('Quarantine.tsx') -> ''`** (a path resolving nowhere) | RED | **PASS** |
| **`sent_reasons() -> set()`** | RED | **PASS** |
| **`_REASON_STATE` never matches** | RED | **PASS** |
| **`acting_panels() -> []`** (an empty source set) | **PASS** | **PASS** |
| `arming_edges() -> []` | RED | **RED** ✓ |
| `certifications() -> set()` | PASS | **RED** ✓ |
| everything restored | PASS | PASS |

**The row's floor is real but it is in the wrong place.** `assertTrue(certified)`
catches blindness **below** the act — no edges, no certifications — and those
two are exactly the cases the maker checked. **Nothing catches blindness at or
above the act.** Every assertion in the row lives inside three nested loops
(`acting_panels` → `blocks` → `sent_reasons`) and **not one of the outer two has
a floor.** Empty any of them and the row runs zero assertions and prints green.

**Whatever lives only in a `got=` can go silent** — and here it is worse than
that: what goes silent is not a report, it is the *iteration*.

**The cure is four lines away, in the sibling row, and the docstring names that
row while omitting the half that does the work.** `test_every_control_that_ARMS
_an_act_routes_through_the_gate` keeps `acts = 0`, increments it, and asserts
`assertTrue(acts)` per panel — because a door drove exactly this defect on
2026-08-30 and the file records it: *"`blocks()` returned `[]` for a panel not
declared at column zero, the loop ran zero times, the count fell 8 → 6 and the
floor held."* The census row copied the inner floor and left the outer one
behind, then wrote that there is nothing left to be short of.

**And the coupling the record disclaims is the coupling it has.** In four of the
five outer blindnesses the ACT ROW is the only thing that reds. If that row is
ever edited, retired or re-scoped — and this file has retired three of its own
instruments in two days — the census row goes quiet with no other objection in
the suite.

**`acting_panels() -> []` silences BOTH rows.** Its guard lives in
`test_console_design.py`, a different module. Named as a shared ceiling, not as
this row's defect.

### `_carries` · **LIFTED BEHAVIOURALLY IDENTICAL — CONFIRMED, AND WIDER THAN THE CLAIM**

The maker's evidence was one 19-row price table diffing empty. This door
materialised the BEFORE module from `83f603d` **outside the repo**, imported both
side by side, and drove **1,462 expressions** (a full atom × operator ×
ternary cross-product over 17 atoms) through **both** modules' `ungated`:

**disagreements: 0.** The lift is a pure refactor.

### `certifications` · **REPORTS EXACTLY WHAT `ungated` BELIEVED — CONFIRMED**

Same 1,462 expressions, three invariants checked: it never reports an atom
`_carries` would refuse; it never omits one `_carries` accepted; and
`ungated` empty holds **iff** every disjunct was accepted. **0 mismatches.**
On the real tree it reports 8 atoms across 8 acts, every one the bare gate.

---

## CHARGE FOUR — THE MAKER REFUTED THIS DOOR'S PREDECESSOR · **CONFIRMED, ON THIS DOOR'S OWN INSTRUMENT**

Driven with an independently written `@babel/traverse` sweep — five programs and
then the console itself:

| case | binding ⇒ shadowed | by `kind` | by import SOURCE |
|---|---|---|---|
| **HONEST `useMemo` imported from `react` — the console's shape** | **SHADOWED** ✗ | safe | safe |
| HONEST `Boolean`, unshadowed global | safe | safe | safe |
| ATTACK `useMemo` shadowed by a local `const` | SHADOWED ✓ | SHADOWED ✓ | SHADOWED ✓ |
| ATTACK `Boolean` shadowed by a local `const` | SHADOWED ✓ | SHADOWED ✓ | SHADOWED ✓ |
| ATTACK `useMemo` imported from NOT-`react` | SHADOWED ✓ | **safe** ✗ | SHADOWED ✓ |

**The maker's table reproduces row for row.** `path.scope.getBinding` returns a
binding for an import, so *binding ⇒ shadowed* reds the honest React import, and
**only resolving the import source separates all five.**

**The sweep, re-derived: 28 references** to
`Boolean`/`useMemo`/`useCallback`/`hasVisibleCharacter` in `web/src`, **28 with
a binding, 28 of kind `module`** — sources `./reason` ×15 and `react` ×13. So
*binding ⇒ shadowed* would red **28 of 28** honest references in this tree.
**CONFIRMED EXACTLY.**

*(Composition worth naming: the 28 are `hasVisibleCharacter` 15 and
`useCallback` 13. There is **not one** `useMemo` or `Boolean` reference in the
console — consistent with the idiom census of zero.)*

### WHAT `door-the-reason-guard-fail-closed-2026-08-31.md` OWES — named, never edited

It is dirty, not landed. Not one byte of it was touched.

1. **The word "CLOSED" is not earned.** *"R5real's own ceiling — NAMED, and
   DRIVEN CLOSED … the same parser that opens the hole closes it."* As driven it
   is not closed: it reds **28 of 28** honest references in the tree it was
   written for. It owes the withdrawal of "DRIVEN CLOSED", not of the ceiling's
   naming.
2. **A third step is owed and unnamed.** Its three programs used two local
   `const`s and one unshadowed global — the console writes neither. Refining by
   `kind` fixes the honest import and opens a false GREEN on the
   imported-from-elsewhere attack. **Only import-source resolution separates all
   five**, and its record names that step neither as done nor as owed. Its own
   disclosure 3 (*"the parse and the scope check were driven separately"*) sits
   next to this and does not reach it.
3. **Its headline is NOT overturned and this door re-confirms it.** On this
   door's own babel instrument, R5real greens **0 of 14** escapes and reds
   **1 of 11** lawful shapes — and that one is `gate !== false`, which its own
   disclosure 2 already names as its measured false positive. On the 31 real
   edges it agrees with R0 everywhere. **A real parse closes the class.**

---

## CHARGE FIVE — THE RULING · **IT IS A FORK, AND IT WAS TAKEN BY A MAKER**

The maker flagged this itself and this door credits that plainly: *"whether the
middle is a maker's to take is a judgement, not a measurement."* It then rested
the judgement on one measured claim, and **the measurement is wrong.**

### **FATAL — "it reds the same inputs a fork would" is FALSE. The row blocks a STRICT SUPERSET of the fork.**

Driven at the ACT level, on the real rows, with a `CaseRoom.tsx::SignPanel`
served in memory that keeps the shipped bare-gate control **and adds a second
control armed on `Boolean(hasVisibleCharacter(reason))`** — a panel whose
reason-gating is *provably correct*, by an atom this guard can read:

| rule | verdict |
|---|---|
| R0 — the shipped act row | **PASS** |
| **R3 — fail-closed `ungated`, the fork the founder was asked to rule on** | **PASS** |
| **the census row** | **RED** |

Over a 915-expression corpus restricted to the **410** that R0 greens — the only
ones the row ever looks at:

| | count |
|---|---|
| both block | 344 |
| **ONLY the census row blocks** | **32** |
| ONLY R3 blocks | **0** |
| neither | 34 |

**Zero in one direction, thirty-two in the other.** The row is not R3 with a
kinder message. It is R3 plus a further rule R3 does not contain: *no atom
anywhere in an accepted conjunction may have been guessed at, even when a
sibling atom in the same conjunction is the bare gate and proves the control
gated.*

### Why the maker did not see it — and this is the part that must not repeat

Its price fixture's rule is:

```python
def census_certifies(expr, reason):
    """CENSUS rule: a conjunction certifies only if one of its POSITIVE atoms
    IS the bare gate, character for character."""
```

**That is a fail-closed `ungated`.** It is R3, exactly. **The maker priced the
FORK and reported the numbers as the ROW's.** On its populations — 11 escapes
and 8 lawful shapes, every one a single expression whose conjunctions carry at
most one gate-bearing atom — the two rules coincide, which is why the table
looked right and why *"the blocking effect on a build is identical"* read as
measured. **A population blind to the difference by construction cannot measure
the difference**, and the conclusion drawn from it is the round's central claim.

### The ruling, and it holds under pressure

**The middle was not the maker's to take.**

1. **It is not the middle.** (A) keep R0, (B) fail-closed. A rule that blocks
   more inputs than (B) is not between them. The founder was handed a menu and
   this changes the menu's far end without saying so.
2. **"Reports, not certifies" does not survive contact.** An `assertEqual` in a
   required row of a required shard is a certification of the *build*. The
   founder's question was never *which function's return value changes*; it was
   *what must an engineer write to get a green*. Under the row the answer is
   strictly narrower than under (B).
3. **The "true accusation" ground fails exactly where the superset lives.** On
   the case above, *"this guard accepted an atom it cannot read"* is true of the
   guard — and the remedy it prints, *"write the gate into the arming expression
   itself"*, is redundant work on a control the guard has **already proved
   gated**. A red whose remedy is a no-op is the shape door five's maxim is
   about, arriving by a different door.
4. **The anti-F62 ground is claimed and not implemented** — Charge Three's
   FATAL. The landed idiom the docstring invokes has two halves and the row took
   one.

### What SURVIVES, and this door certifies it

- **`ungated`'s contract is genuinely byte-untouched** — 1,462 expressions, 0
  disagreements — and this door widened the claim: **no other module in the repo
  consumes `ungated`, `_carries` or `certifications`.** There is not merely no
  drift; there is no other consumer to drift.
- **The row reds nothing that exists.** 3 gate atoms, 3 of 3 bare, 0
  disagreements by site under four rules. That is a census, not a model.
- **The row's teeth are real** — 0 of 15 disclosed escapes survive it, driven,
  the fourteenth included.

**So this is a SEVERE-and-revert, not a defect claim against working code.** The
diff to reverse is one method and two small functions, and `_carries` is the
single place a future widening would live. **What should NOT be reverted with it
is the fourteenth escape and the availability derivation** — both are true, both
are new, and both belong in the file whichever way the founder rules.

---

## CHARGE SIX — THE FOURTEENTH ESCAPE, AND THE GROWTH

### From React's own source in `web/node_modules` · **CONFIRMED EXACTLY**

`react-dom/cjs/react-dom-client.development.js`, react-dom **19.2.8**, at the
line the maker cites:

```js
function mountCallback(callback, deps) { …; return callback; }
function updateCallback(callback, deps) { …
  if (null !== deps && areHookInputsEqual(deps, prevState[1])) return prevState[0];
  …; return callback; }
function mountMemo(nextCreate, deps) { var nextValue = nextCreate(); …; return nextValue; }
function updateMemo(nextCreate, deps) { …; prevState = nextCreate(); …; return prevState; }
```

`useCallback` returns **the callback** on both paths; `useMemo` returns **its
value** on both. So `useCallback(() => gate, deps)` binds a FUNCTION, always
truthy, `!ready` is always false, **the control is ARMED ALWAYS** — and today's
`|` rule GREENS it, driven (`R0=GREEN` in this door's own price table). The
fourteenth escape is real, is worse than the two the file calls worst, and is
correctly disclosed.

### **MINOR — "all 19 `useCallback` sites" is a grep line count, not a site count**

There are **13** call sites. The other 6 hits are
`import { useCallback, … } from 'react'` lines. Independently confirmed twice:
`grep -o "useCallback("` returns **13**, and this door's babel sweep finds
exactly **13** `useCallback` references, all kind `module`, all from `react`.

**The substance is CONFIRMED and it is what matters:** all 13 wrap a timer
teardown, a setter or a fetch — `stop` ×6, `reload`, `refresh`, `onActed` ×2,
`onResolved`, `onReadmitted`. **Not one is a boolean gate. The escape is not
live.** Both hands carried "19"; the door before this one wrote it first.

### The growth · **ARITHMETIC CONFIRMED EXACTLY, ON AN INDEPENDENT INSTRUMENT**

The maker's splitter uses a string-prefix heuristic for docstrings. This door
wrote a different one — `ast` for docstrings, `tokenize` for comments only — and
drove it against the BEFORE materialised from git at the record's own named
baseline sha (`f43406…04`, re-derived here and matching):

| | prose | code | total | ratio | share |
|---|---|---|---|---|---|
| before | 798 | 673 | 1579 | 1.1857 | 54.25% |
| after | 851 | 721 | 1685 | **1.1803** | **54.13%** |
| delta | **+53** | **+48** | +106 | **−0.0054** | **−0.12pp** |

**Every figure matches to the last decimal.** The mechanism is stated correctly
too: the marginal ratio 53:48 = **1.104** sits below the standing **1.186**, so
the ratio and the share fall arithmetically rather than rhetorically.

### **MODERATE — the third named cut has no artifact, and its number is wrong**

The three cuts are `_OPAQUE_ALT` (−2), the widening paragraph (−6), and *"this
hand's own row docstring cut from 43 lines to 28 (−15)."*

Driven: **the shipped row docstring is 31 lines, not 28.** And the "43" is a
draft that exists in no artifact this door can reach — it is a reduction of the
hand's own unshipped material, **not a removal from the file.** Against the
baseline the diff removes **25** comment lines and adds **39**, plus **39** lines
of wholly new docstring (31 for the row, 4 for `_carries`, 4 for
`certifications`). So `+53 = +14` net comment lines `+ 39` new docstring.

**RULING — was the +53 earned? PARTLY, and the unearned part is the part that
argues.** Earned: the fourteenth escape (verified from source, a live gap in the
shipped rule that nobody had disclosed) and the availability derivation (right,
and it retires a remedy this module cannot have). **Not earned: the row
docstring's two load-bearing paragraphs** — the F62 answer and the
same-inputs claim — **both of which this door has driven FALSE.** Prose that
argues a property the code does not have is prose that costs its lines twice.

**The maker's honesty here is real and this door credits it without
qualification:** it says plainly that prose grew by 53 lines, that it did not
cut, and that it will not dress the fall in the ratio as a cut. That is the
right disclosure. The defect is in one number inside it, and in what the prose
bought — not in the framing.

---

## IS ANYTHING HERE UNSAFE TO PUT IN FRONT OF THE FOUNDER?

**YES. THREE ITEMS.**

1. **FATAL — the row's docstring: *"`blocks()` going blind reds this row rather
   than emptying it. There is nothing left to be short of."*** It is FALSE, and
   it is the file's own answer to the F62 objection this campaign has convicted
   twelve times. Five blindnesses at or above the act pass green. **This one is
   in the SHIPPED FILE, not only in a record — a founder reading the row will
   read this sentence as its warrant. Do not send it.**

2. **FATAL — *"The two red the same inputs — that is measured, not hoped."***
   FALSE, driven: the row blocks a strict superset of the fork (32 shapes one
   way, 0 the other; and one act-level case where R0 passes, the fork passes,
   and the row reds). The measurement behind it used a fixture that **is** the
   fork. **This is the load-bearing premise of "it is a build, not a fork". Do
   not send it.**

3. **SEVERE — the table row *"R0 — shipped: escapes still GREEN 14/14."***
   Contradicted by the maker's own log (`R0 = 11/11`) and by this door's drive
   over the file's full disclosed set (**11 of 15**). The row's own column is
   right; **do not send this one.**

**SAFE TO SEND, and this door certifies them:** the entire `web/src` census
(26 · 31 · 50 · 12 · 3 · 3-of-3 · 0 disagreements, now under four rules); the
availability conclusion — a real parse cannot run in this module and a
skip-if-absent fallback would be F62; the fourteenth escape and its React-source
derivation; the refutation of this door's predecessor's shadowing closure
(28 of 28, driven twice on two instruments); the growth arithmetic; the
zero-occurrence idiom census; the `_carries` lift being a pure refactor
(1,462 expressions); and `certifications` reporting exactly what `ungated`
believed. **The measurement remains the good half of this maker's work and it is
very good.**

---

## THE CLOSE

`test_reason_visible` at open **`Ran 23 tests in 34.221s` · `OK`** and at close
**`Ran 23 tests in 32.990s` · `OK`** — the tree never having been edited by
this hand, so the two runs bracket a file this door only read.

**Shard 6 in full, all 18 modules, ONE serial invocation,
`SPINE_TEST_WORKER=117`: `Ran 313 tests in 356.705s` · `OK` · exit 0.**

`test_fictional_register` on this record: **`Ran 7 tests in 3.142s` · `OK`**.

Twelve §22 sentinels plus all of `sheets/` sha'd at open and at close —
**`diff` empty, byte-identical.** `.pyc`: **207 at open, 207 at close.**
HEAD `83f603d` at both ends. `git status --porcelain` at close names exactly
five paths: the subject, the two maker records, this door's predecessor, and
this record.

Fixtures, outside the repo, in `~/Downloads/o1a-door117-fx/`.

---

## WHAT THIS DOOR COULD NOT FULLY DERIVE

1. **CI behaviour is read from the workflow file, not observed.** No CI run was
   triggered. Every availability finding is read off `ai-code-gates.yml`,
   `web/package.json`, `web/package-lock.json`, `web/.gitignore` and the
   `Dockerfile` — files in the tree, sha'd, quoted.

2. **The maker's exact 14-escape and 8-lawful populations were not reproduced,
   because the record does not enumerate them.** This door priced the FILE's own
   disclosed set (15 shapes) and an 11-shape lawful set of its own, and read the
   maker's fixture to identify what it had priced. **Both populations are
   constructions**; no population drawn from this tree can be otherwise, because
   the tree holds exactly one gate spelling. The figures this record leans on —
   26 · 31 · 50 · 12 · 3 · 3-of-3 · 0 — depend on no construction at all.

3. **The file's own escape list reads as FIFTEEN shapes while the sentence above
   it says "the 14 above."** The reconciliation — that the arrow-indirection
   entry is a two-statement construction rather than an expression — is
   plausible and is not stated in the file. **No number moves: 0 survive on
   either count.** Named as an ambiguity, not scored.

4. **`R5real` here is this door's reconstruction of its predecessor's rule from
   that record's prose, not that record's instrument.** It reproduces every
   figure the predecessor published (0 of 14 escapes, `gate !== false` as the
   lone lawful red, 8 of 31 real edges) — which is evidence the reconstruction
   is faithful, not proof of it. **An earlier version of this door's own R4real
   was WRONG** — its peel descended into the gate call itself and reported 8
   spurious disagreements. It was caught by instrumenting rather than by
   reading, corrected, and re-driven; the corrected run is what this record
   carries.

5. **A first sabotage driver of this door's was BROKEN and its REDs were
   TypeErrors, not verdicts** — it passed two arguments to a one-argument
   `panel_source`. Caught by asking *why* a red was red before writing it down.
   Every sabotage figure in Charge Three comes from the corrected drivers. **Had
   it not been checked, this record would have reported the row catching four
   blindnesses it does not catch — the exact opposite of the finding.**

6. **The "43-line draft" behind the record's third named cut could not be
   verified.** It exists in no artifact this door can reach. What is measured is
   the shipped docstring (31 lines) and the diff's own prose accounting.

7. **Whether adding the missing outer floor would move any number on this tree
   is not measured** — this door edited nothing. On the shipped tree the row
   makes 8 floor assertions and 8 equality assertions across 6 panels and 8
   acts, so an outer floor would assert a denominator that is currently non-zero
   and would change no verdict today.

8. **The row's superset behaviour does not reach any shape in the tree today.**
   All 3 gate-bearing atoms are bare, so the 32-shape gap is a property of the
   RULE, not a live red. That it stays zero is not derivable.

9. **`Dispatch.tsx:547` was not re-chased.** Settled on three independent
   grounds by this door's predecessor. Inherited.

10. **Whether `test_console_design.py`'s guards would catch an emptied
    `ACT_PANELS`** was not driven. `acting_panels()` returns a hard-coded
    frozenset, so the `acting_panels() -> []` sabotage is a stub, not a
    reachable edit — but it silences BOTH rows, and the guard for it lives in
    another module. Named as a shared ceiling.
