# MAKER RECORD — THE REASON GUARD, FAIL-CLOSED (2026-08-31)

## THE ONE-LINE VERDICT

**MEASURED, NOT BUILT. The hypothesis is FEASIBLE and the decision is a FORK.**

Inverting the default costs **0 of 8 real acts** in this tree — nothing ships
today that a fail-closed guard would refuse. It is also the **only** rule on the
priced menu below that reaches **zero false greens**. And it reds the one shape a
landed door already examined and ruled correct to protect. **That combination is
a founder's call, not a maker's, so this hand measured it and stopped.**

---

## HYGIENE

`docker info` answered **FIRST** — exit 0, server **29.7.2**, 9 containers, 0
running — so no result here can be a dead daemon wearing a regression's face.
`SPINE_TEST_WORKER=114` throughout, never unset, never another number; container
`spine-intake-test-pg-114`, port **5615**. `python3 -B` and
`PYTHONDONTWRITEBYTECODE=1` on every drive; every run captured whole to a file;
no compound `&` chains.

**Zero `.pyc` written by this hand.** 207 total in tree; the 7 modified inside
three hours are all stamped **20:24**, and this session's first command ran at
**21:20**. The 207 total is the same 207 door twelve counted at its open and its
close.

**`spine-the62` was never touched** — read once by `docker ps -a --format`,
`Exited (255)` at open and at close. Nothing `rm`'d, `stop`'d or `prune`d that
this hand did not own; nothing `pkill`ed.

**Every fixture is OUTSIDE the repo**, in `~/Downloads/o1a-reasonguard-114/`
(`census.py`, `acts.py`, `shapes.py`, `parser_price.py`, `parser_price2.py`,
`menu.py`, and their `.log` captures). **The repo tree was never edited.**
`git status --porcelain` is **empty at open and at close**; HEAD `83f603d` at
both ends. All twelve §22 sentinels plus `sheets/` sha'd at open and at close —
**byte-identical**.

**EXACTLY ONE NEW FILE was written by this hand: this record.**

---

## STEP ONE — THE MEASUREMENT

### Method

Every number below was driven by importing **the module's own functions**
(`blocks`, `arming_edges`, `sent_reasons`, `_parse`, `_disjuncts`, `ungated`) —
not a re-implementation — so the census is the guard's own verdict, not this
hand's model of it. The candidate rules are this hand's, swapped in at the single
decision site inside `ungated`'s comprehension, outside the repo.

### Baseline, before anything

`SPINE_TEST_WORKER=114 python3 -B -m unittest
packages.spine.tests.test_reason_visible -v` →
**`Ran 22 tests in 32.913s` · `OK` · 22 of 22 `... ok`, exit 0.**

The subject sits in **shard 6 of 6** (10 cpus → `min(6, 8)` = 6), grouped with 17
other modules: `test_access_matrix`, `test_cascade`, `test_consent_carveout`,
`test_console_holds`, `test_console_posture`, `test_criteria_declared`,
`test_epoch_hold`, `test_health_seam`, `test_living_loop`, `test_notice_templates`,
`test_paging`, `test_proof_merkle`, **`test_reason_visible`**,
`test_runs_domain_separation`, `test_send_worker`, `test_statespec`,
`test_tranche_stop_law`, `test_walk_join`. **`test_console_design.py`, which owns
`ACT_PANELS`, is NOT in this shard.**

### THE HEADLINE NUMBER

The guard covers **6 acting panels · 8 acts · 18 arming edges**. Of the 18 edges,
**8 certify** (one per act) and 10 do not (each act's `!(sending)` edge; an act
passes on having at least one fully-gated edge).

**Every one of the 8 certifying atoms is the gate EXACTLY —
`hasVisibleCharacter(reason)`, bare.** Wrapped certifications: **0**.

| panel | act | certifying atom |
|---|---|---|
| `CaseRoom.tsx` | `SignPanel` | `hasVisibleCharacter(reason)` |
| `CaseRoom.tsx` | `RefusePanel` | `hasVisibleCharacter(reason)` |
| `ConsoleShell.tsx` | `FreezeSwitch` | `hasVisibleCharacter(reason)` |
| `Dispatch.tsx` | `OnBehalfAct` | `hasVisibleCharacter(reason)` |
| `Dispatch.tsx` | `ReassignAct` | `hasVisibleCharacter(reason)` |
| `Escalations.tsx` | `ResolveAct` | `hasVisibleCharacter(reason)` |
| `Holds.tsx` | `ReleaseAct` | `hasVisibleCharacter(reason)` |
| `Quarantine.tsx` | `ReadmitAct` | `hasVisibleCharacter(reason)` |

**Confirmed a second way, at source and independent of the module**, by
`grep -rn hasVisibleCharacter web/src`: every console use site is the bare call
at the top level of an `&&` chain (`Dispatch.tsx:308,389`, `Quarantine.tsx:166`,
`Holds.tsx:277`, `CaseRoom.tsx:405,698`, `ConsoleShell.tsx:330`,
`Escalations.tsx:155`). **No `useMemo`, no `Boolean`, no array, no template, no
wrapper of any kind anywhere in the console.**

### SO: HOW MANY REAL COMPONENTS DOES FAILING-CLOSED REFUSE?

**ZERO. 0 of 8 acts change verdict.** Every act reads `TODAY=PASS
STRICT=PASS`. There are no newly-refused components to classify, because the
population that fail-closed would refuse is **empty**.

**AND THE HONEST SECOND HALF, WHICH THE CHARGE DID NOT ANTICIPATE: an empty
population is not the census lane's 133-for-2. It is a measurement with no
discriminating power at all.** 133/2 told that lane something because both
numbers were non-zero. **0-refused-for-0-caught says only that the tree does not
exercise the rule** — neither `_OPAQUE_ALT` nor any fail-closed rule fires on a
single line of shipped console code. *Every candidate here is a purely
future-tense instrument, and no measurement of this tree can separate them.*
So the false-positive question had to be asked of a **constructed** population
instead, and that is the menu below.

---

## THE PRICED MENU — FIVE RULES, THREE POPULATIONS

11 lawful spellings (genuinely gated — a RED is a false positive) and 13 escapes
(not gated on that reason — a GREEN is the defect), the 13 being the file's own
ten disclosed GREENs plus the three it already reds. Third column is the real
tree.

| rule | lawful REDDENED | escapes still GREEN | real acts reddened |
|---|---|---|---|
| **R0 — TODAY, ban `\|`** | **0 / 11** | 10 / 13 | **0 / 8** |
| R1 — ban `\|!` | 1 / 11 | 8 / 13 | **0 / 8** |
| R2 — ban `\|!?` | 1 / 11 | 5 / 13 | **0 / 8** |
| **R3 — STRICT fail-closed (atom IS the gate)** | 5 / 11 | **0 / 13** | **0 / 8** |
| R4 — real JS parser, arrow-aware | 1 / 11 | 5 / 13 | **0 / 8** |

**Every rule reds 0 of 8 real acts. The choice is free of present cost,
entirely — that is the fork's central fact.**

**R3's five false positives**, by name: the file's own named-standard idiom
`useMemo(() => hasVisibleCharacter(reason) && !sending, [reason])`;
`useMemo(() => hasVisibleCharacter(reason), [reason])`;
`Boolean(hasVisibleCharacter(reason))`;
`useCallback(() => hasVisibleCharacter(reason), [reason])`;
`hasVisibleCharacter(reason) === true`.

**R3 is the only rule that closes the class.** It is also the only rule that
stops guessing: R0, R1, R2 and R4 all *classify* an opaque expression, and R3
*declares* one shape and refuses the rest.

**R1 and R2 are enumeration and are offered only to be priced, not taken.** R1
buys the two worst escapes — `Boolean(!gate)` and `useMemo(() => !gate,
[reason])`, the pair that arm on the exact negation of the file's subject — for
exactly one lawful shape. It closes nothing. It is one more spelling off an open
class, which is the move twelve census rounds convicted.

---

## THE PARSER, PRICED — AND THE FILE'S OWN REMEDY DOES NOT WORK

The file says the class *"closes when the atoms stop being opaque — the
JavaScript parser `blocks()` already records as owed"*, and door six lists that
parser as the one debt that *"genuinely needs one."*

**Driven, that sentence is false.** A parser hands you the AST. It does not hand
you the semantics of a call. The strongest rule an AST alone affords is
*"an atom carries the gate if some argument inside it carries the gate,
recursively, and an arrow function's body is its return value"* — modelled and
driven as R4. Result: **false positives fall to 1 of 11, and 5 of 13 escapes stay
GREEN.**

The five survivors are the five whose truth depends on **what a callee returns**,
which no parse can know:

| escape | what closing it would require |
|---|---|
| `[draft, gate].some(Boolean)` | a model of `Array.prototype.some` |
| `Math.max(Number(draft), Number(gate)) > 0` | a model of `Math.max` |
| `` `${gate}${draft}`.includes('true') `` | template semantics + `String.includes` |
| `maybe?.(gate)` | whole-program types; `maybe` is a prop |
| `[gate, true][pick]` | index semantics |

**So a real JavaScript parser MOVES THE CEILING — from "text between brackets" to
"the return value of an arbitrary call" — and does not close the class.** The
survivors are not a list either: they are *every callee whose truthiness is not
determined by its arguments' truthiness*, which is the same unbounded shape one
layer out. **Closing the class needs an abstract interpreter, not a parser, and
`maybe?.(gate)` is not closed even by that.**

**Its cost, stated:** a dependency the file forbids in writing, or a hand-written
TS/JSX-capable parser inside a test module, to buy the ternary and the arrow
while leaving the gravest half of the class open. **Priced and declined.**

---

## THE RULING — FORK, NOT CURE

**Three grounds, in ascending order of weight.**

**1 · It reverses a decision a landed door already examined and blessed.**
`door-the-guard-layer-derive-five-2026-08-30.md`, answer 3: *"Taking the `|` rule
and rejecting the `,` cut were BOTH right, on all three conditions and for
exactly the stated reason — `[|,]` reds the lawful `useMemo`, driven. **'A guard
that reds the ordinary idiom is a guard someone deletes.'**"* Door six's
disposition files the whole matter under *"debts, disclosures and one correctly
priced decline, not defects."* **R3 reds that same lawful `useMemo` — measured
above.** It is the same trade, reaching the same shape, and a door certified
declining it. Landed door records are sealed.

**2 · It changes what the guard CERTIFIES, which is a contract, not an
implementation.** Today's contract is *"we certify unless we see a `|`."* R3's is
*"we certify only what we can read."* The console team inherits a house rule —
**you may not write your gate inside any wrapper** — that nobody has agreed to,
enforced by a test module, on pain of a red gate.

**3 · Q10 already named this fork, and named its owner.** The census lane's
conclusion is *"a name test's one correct job is DECLARATION, never
classification — because you cannot enumerate the preimage of a function you do
not own,"* and that the class *"can be narrowed by a **founder's declaration**,
or closed by a content test."* **The mapping is exact.** "What a secret IS" is
"what an expression EVALUATES TO"; the pattern over atom text is the name test;
R4 is the content test — **and it was driven here and it does not close**; and
**R3 is the founder's declaration**, spelled `the gate is
`hasVisibleCharacter(reason)` and nothing else counts`. *A declaration is the
founder's instrument. Q10 says so in the sentence this lane exists to apply.*

**So the hypothesis was RIGHT about the mechanism and lands on the wrong hand.**
Fail-closed is one decision instead of an enumeration; it does make the guard's
ignorance loud; it is the only thing on the menu that closes anything. **And it
is a declaration, so it is his.**

### The two options, with prices

**(A) KEEP R0.** Cost: 10 of 13 escapes stay GREEN, two of them arming on the
exact negation of the file's subject. Benefit: 0 false positives; the ordinary
React idiom stays writable; the guard survives contact with whoever meets it
next. **Today's cost in shipped code: zero — nothing exercises it.**

**(B) TAKE R3.** Cost: 5 of 11 lawful spellings red, including the standard
`useMemo` gate; a house style rule the console must learn. Benefit: the class
CLOSES — 0 of 13 escapes survive; the guard stops certifying what it cannot read.
**Today's cost in shipped code: zero — 8 of 8 acts unaffected.**

**What this hand adds that neither the file nor the door had:** door five
measured *"31 edges, 50 atoms, 0 carrying a `|`"* — that answers *"does the `|`
rule red anything."* **Nobody measured whether FAIL-CLOSED reds anything.** It
does not. **So option (B)'s price is not "reds the ordinary idiom" — it is
"forbids an idiom nobody in this repo has written."** That is a materially
cheaper fork than the door priced, and the founder should be told, because it
may change his answer.

**NO RECOMMENDATION between (A) and (B).** This hand's ruling is only on
authority: **it is his.**

---

## WHY THIS HAND BUILT NOTHING AT ALL, INCLUDING THE OBVIOUS MIDDLE

The tempting non-fork move is a **witness** that counts certifications resting on
an unreadable atom and keeps the fork's price live as the tree changes. **It is
not available, and the reason is worth recording so the next hand does not spend
a round on it:**

- A row that **asserts** the count is zero **is R3 wearing a census** — it reds
  the first lawful `useMemo` anyone writes, which is the fork, taken by a maker
  through the back door.
- A row that only **reports** the count is exactly the species
  `door-the-census-tooth-cure-twelve` convicted three lines from the row that
  names it: **F62, a check whose SILENCE and whose SUCCESS are
  indistinguishable.** A broken walk and a clean tree would print the same `0`.

**Answering the twin question honestly forecloses the middle.** Every route to
making this measurement durable is either the fork or the convicted species.
**So the measurement is handed over as a measurement, and the file is unchanged.**

**And no prose was added to the subject, because the subject is already right
about its own ceiling.** The one sentence in it this hand would change is the
remedy clause — *"the class closes when the atoms stop being opaque"* — which R4
shows to be **false**. Correcting it is one strike and one clause, and it belongs
in whichever act resolves the fork, not in a round that resolves nothing.

---

## THE CLOSE

`test_reason_visible` at close: **`Ran 22 tests` · `OK`** — unchanged, the tree
never having been edited.

**Shard 6 in full — all 18 modules, one invocation, `SPINE_TEST_WORKER=114`:
`Ran 312 tests in 355.262s` · `OK` · exit 0.** The subject's own 22 are inside
that 312.

`test_fictional_register` on this record: **`Ran 7 tests in 4.009s` · `OK`.**

Twelve §22 sentinels sha'd at open and at close — **`diff` empty, byte-identical**.
`git status --porcelain` at close names exactly one path: this record.

Fixtures, self-authenticating by sha (`~/Downloads/o1a-reasonguard-114/`):
`census.py` `de1a0b67…` · `acts.py` `3f362d5b…` · `shapes.py` `1afaccbc…` ·
`parser_price.py` `f1e2175e…` · `parser_price2.py` `10372687…` ·
`menu.py` `732ad33f…`.

---

## WHAT THIS HAND COULD NOT FULLY DERIVE

1. **The 11 lawful and 13 escape shapes are this hand's construction, not a
   census of anything.** Ten of the thirteen escapes are the file's own published
   set, so that half is inherited and checkable; **the eleven lawful shapes are
   invented**, and a different eleven would move R3's `5/11` and R4's `1/11`.
   The three figures that do NOT depend on the construction are the ones that
   matter — **0 of 8 real acts for every rule, and R3's 0 of 13 escapes** — and
   both are exact.

2. **R4 is a MODEL of a real parser, not a real parser.** No JavaScript parser
   was run; this hand implemented bracket-descent plus arrow-body transparency
   and reasoned about what an AST does and does not carry. **The five survivors
   are argued from the absence of call semantics in any AST**, which this hand
   believes is airtight and did not prove by running a real parser. A hand that
   disagrees should drive one before spending the dependency.

3. **`Dispatch.tsx:547` (`hasVisibleCharacter(card)`) is a ninth arming binding
   that the act census does not reach**, because its block carries no
   `_REASON_STATE` marker. This hand did not chase whether that is correct —
   it is outside the charge, it is not a reason binding, and no number above
   depends on it. **Named because it is the only use site in `web/src` that the
   8-act table does not account for.**

4. **The claim that the door-five decline is binding on a maker rests on
   `evals/records/` being sealed**, which is the charge's own constraint, not
   something this hand derived from a founder document.

5. **`_OPAQUE_ALT` fires zero times on this tree** — derived from the census (all
   8 certifiers exact, so nothing reaches the `|` test with a remainder), and
   consistent with door five's independently measured *"50 atoms, 0 carrying a
   `|`"*. **Not separately instrumented by this hand.**
