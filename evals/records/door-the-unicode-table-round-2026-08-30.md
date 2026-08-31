# DOOR RECORD — THE UNICODE TABLE ROUND (2026-08-30, REFUSE)

**The artifact:** three separable pieces over six files. (1) **S1 landed** —
`test_corpus.py`'s rule 6 witness gains the converse assertion
`numeric ∧ alphabetic ⟹ CJK`, and `corpus_harness.py`'s prose is rewritten to
retract the universal that said no successor could exist. (2) **The intake
disclosure** — `damper._script_evidence`, `damper.content_key` and
`tripwire._fold` each gain a measured, uncured note on their dependence on the
interpreter's Unicode table, with the obvious cure refused on measurement.
(3) **Two witnesses** — `test_damper`'s
`test_the_LANE_A_REPORT_LANDS_IN_MOVES_WITH_THE_UNICODE_TABLE` and
`test_intake`'s `test_the_TRIPWIRE_FOLD_DEPENDS_ON_THE_INTERPRETERS_UNICODE_TABLE`.
**No behaviour changes.** The round answers the REFUSE recorded in
`door-the-unicode-pin-cure-2026-08-30.md`.

**The discipline:** maker ≠ checker. Every disclosure re-derived on both
interpreters from the door's own scripts; every plant run in a `git archive`
scratch mirror; the live worktree never modified.

**Both interpreters, stated once:** `local 3.14.3 · unidata 16.0.0` ·
`oracle 3.12.14 · unidata 15.0.0` (a venv built from the 3.12 oracle with CI's
five pins and nothing else).

---

## THE VERDICT

**REFUSE — narrowly, and every line the round SHIPPED is AFFIRMED.** *"S1 is
real, I drove it red on the plant and I drove the reverted tree green on the
same plant, so it is the only thing in this tree catching that event. The
refutation of the `Cn` strip reproduces to the digit and it is the right call.
Both witnesses go red when I break what they watch, so their silence and their
success are told apart. What does not survive is the sentence that says the
sweep is finished. **`damper.py` measures the `\w` class moving under 5,004
code points, prints the number, and never asks where else `\w` is read. It is
read two files over, in `tripwire.py`'s `_PATTERN`, in the emergency lane, in
the file the round was editing in the same minute — and there the same 5,004
flip the verdict in the direction where PRODUCTION is the interpreter that
misses.** The round wrote *'the SHIPPING interpreter has the intended
behaviour'* three times. On the tripwire it does not."*

---

## FATAL

**None.** The round shipped no behaviour change, and every line it did ship
drives correctly. Nothing here is a regression and nothing here is fabricated.

---

## SEVERE

*(Named `B1` for the boundary, not `S1` — in this record `S1` is the maker's own
memoryless successor, which is affirmed.)*

**B1 · THE SWEEP DECLARED COMPLETE MISSES A FOURTH TABLE-READING LEG IN THE
FILE THE ROUND WAS EDITING, AND THE MISSED LEG PUTS PRODUCTION ON THE WRONG
SIDE.**

`damper.py` prints the header **"THE REST OF THE INTAKE PATH, SWEPT RATHER THAN
ASSUMED — TWO CLEAN, TWO NOT."** `tripwire.py` prints **"ALL THREE LEGS OF THIS
FOLD READ THE UNICODE TABLE"** — NFKD, `.lower()`, `combining()`. There is a
fourth leg, two lines below `_fold`, inside the same function's only caller:

```python
_PATTERN = re.compile(
    "|".join([r"\b" + re.escape(_fold(t)) + r"\b" for t in _EXACT]
             + [r"\b" + re.escape(_fold(t)) for t in _STEMS]))
```

**`\b` is defined by `\w`, and `\w` is the Unicode table.** Driven by me, whole
plane, both interpreters, through the REAL imported `tripwire_hit` — not a
lifted copy:

```
raw  re.search(r"\bgas\b", chr(cp)+"gas")   16.0.0 = 971172   15.0.0 = 976176
      DISAGREE 5004   (16-only 0 · 15-only 5004)
real tripwire_hit(chr(cp)+"gas")            16.0.0 = 970467   15.0.0 = 975493
      DISAGREE 5026   (16-only 0 · 15-only 5026)
      of the 5026: 4920 are in the 4,924 newly-LETTERED · 106 are not (Nd 80 · So 26)
```

Through `priority_of`, which is the lane a member's report lands in:

```
### unidata 16.0.0  — PRODUCTION (Dockerfile's last FROM is python:3.14-slim, line 58, CMD line 123)
   U+1C89 + 'gas'     fold='ᲊgas'      bare_hit=True  dressed_hit=False  priority_of='lep_low_confidence'
   U+A7CB + 'fire'    fold='ɤfire'     bare_hit=True  dressed_hit=False  priority_of='lep_low_confidence'
   U+A7CB + 'gunshot' fold='ɤgunshot'  bare_hit=True  dressed_hit=False  priority_of='lep_low_confidence'
### unidata 15.0.0  — CI, the only gate that can block a merge
   every one of the above:  dressed_hit=True   priority_of='tripwire_lexicon'
```

Swept the way the round swept `_fold` — 64 live lexicon terms × six of the
newly-lettered code points, LEADING position:

```
16.0.0   330 of 384 EVADE   -> all 330 land in 'lep_low_confidence'
         55 distinct terms of the 64
15.0.0     0 of 384 evade
trailing position (only 'gas' carries a trailing \b):  6 of 384 at 16.0.0, 0 at 15.0.0
```

**The direction is what convicts it.** `_fold`'s gap is on 15.0.0, so
production sits on the safe end and CI is the odd one out — which is exactly
what the round says, three times, in three files:

> *"`Dockerfile`'s runtime stage is `FROM python:3.14-slim`, so the SHIPPING
> interpreter is on 16.0.0 and has the intended behaviour."* (`tripwire.py`)
>
> *"**THIS IS NOT A PRODUCTION INCIDENT AND MUST NOT BE READ AS ONE.** …the
> shipping interpreter has the intended behaviour."* (`test_intake.py`)
>
> *"the SHIPPING interpreter is on 16.0.0 and already has the behaviour door F7
> intended."* (`damper.py`)

Each sentence is scoped to *"this function"* and each is true of that function.
**But they sit under headers that claim the path was swept**, and the leg the
sweep missed runs the other way: on the tripwire, the interpreter that ships is
the one that misses, and CI is structurally unable to see it. A reader of these
three files meets a closed reassurance about the emergency lane.

**And the sharpest part is that the round already had the number.** The
`content_key` note it wrote in the same minute states:

> *"`_PUNCT_EDGE`'s `\W` class, which is `str`'s word-character table:
> **5,004** code points change class between the two."*

That is the same 5,004. It measured the `\w` class moving, printed it against
`damper.content_key`, and did not carry it one file over to the regex whose
word boundaries are built from the same class. *"The round asked which
functions call `unicodedata`. The question its own measurement licensed was
which expressions read the table — and `\b` is not a `unicodedata` call, so no
sweep shaped like a grep for the table's name can find it."*

**Nothing here is fabricated and nothing here is a behaviour regression.** Every
figure the round printed about `_fold` is true. What fails is the completeness
claim and the reassurance it licensed. Scope is the round's to draw; it drew it
at `_fold` in the prose and at *"the intake path"* in the headers, and the
headers are what a reader meets.

---

## MODERATE

**M1 · THE INDISTINGUISHABILITY PROOF IS FALSE ON ITS OWN ENUMERATION — THERE
ARE TWO CLASSES, AND THE SEPARATOR IS A PREDICATE THE FILE ITSELF NAMES.**
`damper.py` states:

> *"At 15.0.0 the 744 collapse into exactly ONE property-class under every
> predicate `unicodedata` and `str` expose (category, combining, bidirectional,
> **east_asian_width**, mirrored, decomposition, name-exists,
> numeric/digit/decimal, the nine `str.is*`, and whether
> lower/upper/casefold/NFD/NFKC are identity), and that class is shared with
> the other **824,601** unassigned code points."*

Driven on the oracle over a 42-slot property vector (the file's own list, plus
`isidentifier`, `isascii`, `swapcase`, NFC/NFKD, `is_normalized`, and the nine
`ucd_3_2_0` predicates):

```
### unidata 15.0.0
Cn at this table: 825345
distinct property-classes among ALL Cn: 2
   class size 764241 first: 0x378   | ucd320 cat: Cn
   class size  61104 first: 0xfa6e  | ucd320 cat: Cn
WHAT SEPARATES THE TWO Cn CLASSES AT 15.0.0:
   east_asian_width    U+0378='N'   U+FA6E='W'
   320.eaw             U+0378='N'   U+FA6E='W'
the 744: in the U+0378 class: 744 | in the other class: 0
744's class minus the 744 = 763497
```

**Two classes, not one. The separator is `east_asian_width`, which the file's
own predicate list names.** The 744 share a class with **763,497** other
unassigned code points, not 824,601 — that figure is `825,345 − 744`, i.e. *all
other `Cn`*, which is not the same thing as *the class*.

**The conclusion survives and I say so plainly:** `east_asian_width` does not
isolate the 744 from anything — it splits `Cn` into two blocks — so no
memoryless rule separates them, the `Cn`-strip refutation is untouched, and the
ruling *"the class is closed by ONE table running everywhere, not by a
predicate here"* stands.

**What does not survive is the sentence.** It is exhaustive-negative shaped, it
is printed unhedged in the paragraph carrying the round's central refusal, and
it is offered as the part a reader will not re-derive. **Ruling on the door's
question — proof or form: it is a PROOF SHAPE, and the round did not run it.**
The shape is legitimate because the predicate space is finite and enumerable
and because identity of the full property VECTOR closes composition too (any
function of identical inputs is identical), which is the one thing that makes
this different from the false universal over *"all possible successors"* the
same round correctly retracted. But an enumeration is only a proof if you run
it, and running it here produces two classes. *"The round retracted one
exhaustive negative and printed another one four hundred lines later."*

**M2 · `1900 = 1898 + 2` IS ARITHMETICALLY RIGHT AND THE BASELINE IS NOT THIS
ROUND'S TREE.** The `+2` attribution is exact — I derived it independently by
loading the suite three ways with `unittest.TestLoader().discover()`:

```
LIVE WORKTREE (all lanes)              COLLECTED: 1900 | load errors: 0
HEAD ONLY (git archive 7bba82d)        COLLECTED: 1882 | load errors: 0
HEAD + THIS ROUND'S SIX FILES ONLY     COLLECTED: 1884 | load errors: 0
```

**HEAD collects 1882.** This round's own contribution is `1882 → 1884`, exactly
`+2`, exactly the two witnesses. The other **16** tests between HEAD and the
gate belong to other lanes, derived by counting `    def test` at HEAD against
the worktree file by file:

```
test_console_design.py         +3   (mtime 10:53)
test_console_panel_sentences.py +2  (11:09)
test_reason_visible.py         +2   (15:23)
test_readability_floor.py      +1   (15:25)
test_fictional_register.py     +1   (15:33)
test_console_route_guard.py    +7   (11:04, new untracked file)
  ------------------------------------------------  16
test_damper.py                 +1   (18:18)   <- this round
test_intake.py                 +1   (18:45)   <- this round
1882 + 16 + 2 = 1900
```

So *"1898 baseline"* is the SHARED worktree's count at the moment before this
round's two witnesses — a real prior measurement, inherited from the previous
round's record and from `7bba82d`'s commit message — and it is **16 above
HEAD**. A reader takes *"baseline"* to mean the committed tree. It does not.
Named as MODERATE and not higher because the load-bearing claim (`+2`, and
which two) is exactly right and independently reproduces.

**M3 · THE STATED REASON THE TWELVE `_fold` SURVIVORS SURVIVE IS WRONG, AND THE
372/384 IS A FLOOR, NOT A CEILING.** The disclosure says the survivors are
*"two two-word terms × six marks, where the midpoint insertion falls on the
space and leaves the pattern intact."* Driven at 15.0.0, printing which lexicon
entry actually matches:

```
'school shooting' -> folded 'there is a school ␁shooting in the stairwell'
     its OWN pattern matches: False | ALL matching lexicon entries: ['shooting in']
     with the carrier sentence 'downstairs' instead:  []  -> hit=False  (IT EVADES)
'shots fired'     -> folded 'there is a shots␁ fired in the stairwell'
     its OWN pattern matches: False | ALL matching lexicon entries: ['fire']
```

**Neither pattern is intact.** `school shooting` survives only because the probe
sentence's own tail supplies the word *"in"*, so the unrelated stem
`shooting in` matches; change the carrier to *"downstairs"* and it evades.
`shots fired` survives because the stem `fire` matches inside *"fired"* — and
its cut falls BEFORE the space, not on it. So the headline 372/384 is a
property of the probe sentence, not of the lexicon: with a different carrier,
373 of 384 evade, and the true count of terms whose own pattern is broken is
**64 of 64**. Under-statement in the safe direction, in the emergency lane, in
the one number the disclosure leads with.

---

## MINOR

**m1 · THE 26 ARE NOT "NEWLY-CASED LETTERS" — THEY ARE SYMBOLS, IN A ROUND
ABOUT LETTERHOOD.** `content_key`'s note splits its 5,030 as
*"5,004 from `_PUNCT_EDGE`'s `\W` class + `casefold()` / NFKC, for the 26
newly-CASED letters."* The total and the split reproduce exactly —

```
content_key divergence: 5030
  of which in the \W-class flip set: 5004
  of which NOT: 26   -> by 16.0.0 category: {'So': 26}
  of the 26, casefold(c) != c at 16.0.0: 0
  of the 26, newly Lu/Ll across the bump: 0
  first: U+1CCD6 'OUTLINED LATIN CAPITAL LETTER A' … U+1CCEF (26 code points)
```

— but the 26 are `So`, not letters, and **none of them is cased**. The channel
is NFKC alone: `NFKC(U+1CCD6) = 'A'` at 16.0.0 and `'\U0001ccd6'` at 15.0.0, so
`.casefold()` sees an ASCII capital on one table and a symbol on the other. The
count is right, the mechanism half is right, the noun is wrong.

**m2 · THE REFUTED-ALLOWLIST ROW'S POPULATION CELLS DO NOT REPRODUCE UNDER ANY
DEFINITION I COULD CONSTRUCT.** Three of the four rows are exact to the digit
(see VERIFIED TRUE). The fourth, reported as `141836 / 136900 / 4936 / 963573`:

```
  allowlist cat[0] in "LM"          143327  138352  div=4975  moved16=961946
  allowlist isalpha() or combining() 141760  136824  div=4936  moved16=963513
```

The **divergence 4,936 is exact** and it is the only cell of that row that
reached the artifact. The two populations are 76 high on both tables and the
moved figure 60 high, under a consistent offset I could not attribute; and
because `_script_evidence` on a bare character is additive over categories, I
searched every subset of the 30 general categories for a sum of 141,836 and
found only nonsense combinations (`Cf+Co+Ll+Mn+Zs`, `Cs+Ll+Lm+Lo+Nd`, …). Named
as MINOR because the figure never entered the file and nothing rests on it.

**m3 · "REPRODUCE TO THE DIGIT ON BOTH TABLES' OWN TERMS" IS THE ONE PLACE THE
FILE STOPS WRITING BOTH TABLES.** `corpus_harness.py` says *"The 126, the
141,028 and the 140,902 reproduce to the digit on both tables' own terms."* At
15.0.0 those three numbers are **116 · 136,104 · 135,988**. The charitable
reading — *the derivation* reproduces, each table with its own numbers — is
available and is probably what was meant. The file's own standard everywhere
else is to print both (`Nl` 236 · `No` 915 · `So` 7,376→6,634; 91 and 81; 2,002
and 1,912), and here it does not.

**m4 · THE `test_damper` WITNESS'S ANTI-VACUITY GUARD CANNOT FAIL.**
`assertIsNotNone(newly_symbol, "…its silence and its success would be the same
thing")` is the right instinct and, uniquely in this round, an unfailable
instance of it: `ucd_3_2_0` is FROZEN, so *"a symbol at the live table that was
unassigned at UCD 3.2.0"* exists on every interpreter that ships both, forever.
Driven: `newly_symbol` is **U+02EF MODIFIER LETTER LOW DOWN ARROWHEAD on BOTH
interpreters** — the same character, which is the witness's virtue and its
guard's problem. Compare its sibling in `test_intake`, whose `assertTrue(marks,
…)` is a genuine live-table entry condition. Zero consequence; named because
this campaign's whole subject is guards that cannot fire.

**m5 · "TWO CLEAN, TWO NOT" HEADS A LIST OF FIVE**, of which one is clean
(`_ignorable`), three are not (`tripwire_hit`, `content_key`,
`has_visible_character`) and one is contingent (`combining()`), and the closing
bullet then says *"the widest blast radius of the four."* A reading that makes
it consistent exists (`combining()` counted as clean, `tripwire_hit` counted as
already-disclosed). Named, not charged.

**m6 · `_ignorable`'s PARENTHETICAL IS ONE OF ITS THREE LEGS.** *"`_ignorable`
(`category(c) == "Cf"`) … 426 code points on both."* The **426 is exact and it
is the whole function** — `Cf` is 170 on both tables, plus the 16 variation
selectors at U+FE00–FE0F and the 240 at U+E0100–E01EF. The number is the
function's; the parenthetical is one third of its definition.

**m7 · `~60 call sites` IS 58–63.** `has_visible_character(` appears **63**
times outside its own `def`, **58** of them outside `tests/`, and
`packages/spine/api/oidc.py:434` is the subject check named:
`if not isinstance(subject, str) or not has_visible_character(subject):`.
Correct as an approximation; recorded because the door counted it.

---

## VERIFIED TRUE — every clause of Charge One, with the drive

### ① THE GATE — `Ran 1900` RE-DERIVED, AND IT IS GREEN

`SPINE_TEST_WORKER=99 PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest discover -s packages/spine/tests -t .`
on a frozen snapshot of the gate's tree (`git archive HEAD | tar -x`, every
modified tracked file overlaid, plus the one untracked test file), 3.14.3,
serial, worker 99 held alone for the whole run:

```
Ran 1900 tests in 1846.083s

OK
```

**1,900 exact.** `^FAIL:` / `^ERROR:` lines: **0**. Summary is a bare `OK` — no
`(skipped=N)`, no expected failures, no unexpected successes. The single textual
`skipped` in the capture is a test's own stdout naming a probe command
(`~ skipped: libration-no-such-command-9d3f1a`), not a unittest skip. `gaierror`
appears **0** times.

**The maker ran it at `1883.093s` and reported `FAILED (errors=2)`; I ran it at
`1846.083s` and got `OK`** — 37 seconds apart on a 31-minute wall clock, which
is agreement, and the two errors are gone with connectivity restored. **The
outage attribution is therefore confirmed by outcome, and I derived its
mechanism independently rather than taking it.** `packages/spine/tests/__init__.py`
arms a process-wide tripwire on **`socket.socket.connect`**. A DNS failure
raises `socket.gaierror` inside **`getaddrinfo`**, one layer earlier — so the
tripwire never fires and `assertRaises(RuntimeError)` errors instead of passing.
**Exactly two tests in the whole tree can hit that**, and both are in
`test_living_loop.py`: they are the only two that call
`worker.assemble_understanding(...)` with **no `host=`** and then `.call(...)`,
which builds against `api.anthropic.com` by name —

```
1829: def test_NO_WITNESS_CAN_EVER_REACH_THE_REAL_PROVIDER
        (its part (a) uses the IP literal 192.0.2.1 and is DNS-free by design;
         its part (b), line 1854, is the one that resolves a hostname)
2106: def test_the_machine_is_ONE_ENV_VAR_from_THINKING_and_is_NOT_thinking
        (line 2184)
```

**Two tests, exactly as reported, and they are the only two candidates in the
tree.** `git status --porcelain` on the three traceback files is empty because
they are not this round's files at all.

### ② THE TRIO — 131 TESTS, GREEN ON BOTH INTERPRETERS, ZERO SKIPS

`ai-code-gates.yml` declares `python-version: "3.12"` and installs exactly
`psycopg[binary]==3.3.4`, `fastapi==0.141.1`, `uvicorn==0.52.0`,
`procrastinate==3.9.0`, `httpx==0.28.1` — all five, no sixth. A venv built from
the 3.12 oracle with those five and nothing else:

```
RUNNER python 3.12.14 unidata 15.0.0
Ran 131 tests in 62.495s
OK
```

Same three modules on the local gate:

```
python 3.14.3 unidata 16.0.0
Ran 131 tests in 61.289s
OK
```

**131 is the real collected count**: `grep -c "    def test"` gives 53 + 60 + 18
= 131, and **131 `ok` lines** appear in each verbose log. Both summaries are a
bare `OK` — **zero unittest skips**; the single textual `skipped` in the 3.12
capture is a docstring reading *"**NOT A SKIP, AND THAT IS DELIBERATE.**"* Both
runs held `SPINE_TEST_WORKER=99` alone, serially, and `TheStructuralMode`,
`DamperTest` and `IntakeSliceTest` all ran against a live database.

### ③ S1's FOUR CELLS, AND EVERY POPULATION FIGURE BESIDE THEM

```
letters(isalpha)  16.0.0=141028   15.0.0=136104   delta=4924
moved INTO letter=4924   moved OUT of letter=0
  their category AT 15.0.0: {'Cn': 4924}
  assigned-non-letter -> letter (the struck pin's own named hole): 0
  total category churn=5813
  churn pairs: {('Cn','Lo'):4865, ('Cn','So'):742, ('Cn','Nd'):80, ('Cn','Mn'):36,
                ('Cn','Lu'):27, ('Cn','Ll'):25, ('Cn','Mc'):15, ('Cn','Po'):12,
                ('Cn','Lm'):7, ('Cn','Sm'):2, ('Cn','Pd'):1, ('Mn','Mc'):1}
  assigned->assigned churn: 1 -> [('0x1171e','Mn','Mc')]

16.0.0: numeric-valued=2002  numeric^alphabetic=91  S1 violations=0
15.0.0: numeric-valued=1912  numeric^alphabetic=81  S1 violations=0
of the moved-IN 4924: numeric-valued at all = 0 ; numeric AND not CJK = 0
```

**A · live → 0 violations on both. C · the real bump → 4,924 into `L`, 0
violations either side. D · numeric-valued among the 4,924 at all: 0.**
`91`/`81` and `2,002`/`1,912` exact. `141,028`/`136,104` exact.
**Assigned→assigned churn exactly one, `0x1171E` `Mn`→`Mc`** — exact.
The witness sets are set-identical to `han` on both tables: I derived `han` on
each interpreter natively (91 at 16.0.0, 81 at 15.0.0) and the
`numeric ∧ alphabetic` set has the same cardinality and zero violations, so the
sets coincide.

**Cell B, driven through the REAL compiled witness in a scratch mirror** —
`git archive HEAD | tar -x` into scratch, the worktree's six files overlaid, the
plant applied by one textual rule (`(\w+)\.isalpha()` → `_planted_isalpha(\1)`
plus a module-level helper returning `_s.isalpha() or _s == "Ⅱ"`):

```
AssertionError: Lists differ: [] != [('0x2161', 'ROMAN NUMERAL TWO')]
First extra element 0:
('0x2161', 'ROMAN NUMERAL TWO')
… : a NON-CJK character now carries a numeric value AND counts as alphabetic
Ran 1 test in 0.230s
FAILED (failures=1)
```

**`[('0x2161', 'ROMAN NUMERAL TWO')]`, by name, verbatim as disclosed.**

### ④ THE REVERT TEST — THE LOAD-BEARING CELL, AND IT HOLDS

The same textual plant rule applied to a clean `git archive HEAD` extraction.
It lands on **2** sites at HEAD and **3** in the cured tree — the extra site is
exactly the one S1 added:

```
CELL 1 — CURED, NO PLANT (live worktree, read-only run)   Ran 1 test in 0.236s  OK
CELL 2 — CURED + PLANT B                                  FAILED (failures=1)  [('0x2161','ROMAN NUMERAL TWO')]
CELL 3 — REVERTED (HEAD), NO PLANT                        Ran 1 test in 0.146s  OK
CELL 4 — REVERTED (HEAD) + THE SAME PLANT B               Ran 1 test in 0.147s  OK
```

**Cell 4 is the whole argument: the same simulated table event, the same
textual plant, and the reverted tree is GREEN.** S1 is the only thing in this
tree that catches it. **Exactly one assertion fires in cell 2** (`failures=1`,
one traceback) — the pre-existing `assertTrue(han)`, `assertEqual({"Lo"}, …)`,
the alphabetic-carrier check and the `assertLess` hand-list subset check are all
untouched by the plant, exactly as claimed.

And the same four cells on CI's interpreter say something the round did not
claim and I will record: cured + plant on 3.12 reds **by the same name**, so S1
fires on both tables; reverted + plant on 3.12 reds too — but with
`rule 6's 'Plain words only' leg is grounded in str.isalpha() … pinned here at
16.0.0 and now 15.0.0`, i.e. **the struck pin firing about the version, not
about the plant.** The previous door's ruling that the pin's red was never
about the dangerous move is confirmed a second way.

### ⑤ THE DAMPER REFUTATION — THREE ROWS EXACT, AND THE MECHANISM CONFIRMED

Bare-character over all 1,114,112 code points, through the real
`_script_evidence` with the real `_TYPOGRAPHIC` table:

```
                              TRUE@16    TRUE@15    divergence   moved on 16.0.0
  current   strip S           1105273    1106017        744             0
  candidate strip S + Cn       285740     280672       5068        819533
  no-strip                    1113760    1113760          0          8487
```

**Every cell of those three rows is exact.** The 744:

```
direction: TRUE@15 & FALSE@16 = 744 | TRUE@16 & FALSE@15 = 0
their category at 16.0.0: {'So': 742, 'Sm': 2}
their category at 15.0.0: {'Cn': 744}
first few: 0x2427 0x2428 0x2429 0x2ffc 0x2ffd 0x2ffe
category().startswith('S'): 16.0.0 = 8514 · 15.0.0 = 7770  (delta +744)
```

**`So` 742 · `Sm` 2 · `Cn` 744 · U+2427–2429 and U+2FFC–2FFE — every clause
exact.** Through the real `priority_of`, on the round's own probe body:

```
### unidata 16.0.0 | the 744, through priority_of: {'normal': 744}
### unidata 15.0.0 | the 744, through priority_of: {'lep_low_confidence': 744}
   control (body with no extra char): 'normal' on both
```

**744 of 744, opposite lanes.** And the round's own arithmetic for *why* the
`Cn` strip costs 819,533 is confirmed from a second direction: the number of
unassigned code points that are TRUE under the current filter is **exactly
819,533**, so stripping `Cn` moves precisely them. The 6.6× ratio is
4,924 / 744 = 6.62.

### ⑥ THE `_fold` MEASUREMENTS AND THE REFUSED FOLD CANDIDATE

```
_fold CHANGES the character for: 19016 @16.0.0 | 18921 @15.0.0
_fold DISAGREES between the tables for: 95
  83 case-mapping-only
  12 DROPPED at 16.0.0 and SURVIVING at 15.0.0:
     0x897  ARABIC PEPET
     0x10d69-0x10d6d  GARAY VOWEL SIGN E / CONSONANT GEMINATION MARK /
                      COMBINING DOT ABOVE / COMBINING DOUBLE DOT ABOVE /
                      CONSONANT NASALIZATION MARK
     0x113ce-0x113d0  TULU-TIGALARI SIGN VIRAMA / LOOPED VIRAMA / CONJOINER
     0x1612f          GURUNG KHEMA SIGN THOLHOMA
     0x1e5ee-0x1e5ef  OL ONAL SIGN MU / SIGN IKIR
combining() moved for exactly those 12; min = 0x897; all > 0x24F
CANDIDATE (drop combining AND Cn):
  outputs MOVED on 16.0.0 vs current _fold: 819533
  cross-table divergence CURRENT 95  ->  CANDIDATE 5800
```

**19,016 / 18,921 · 95 · 12 · the names verbatim · 819,533 · 95 → 5,800 — every
figure exact**, and the file's printed list is the correct one (see CHARGE
THREE).

### ⑦ THE `_fold` EVASION, AND THE ORCHESTRATOR'S CORRECTED EXAMPLE

**The correction is right.** On both interpreters:

```
tripwire_hit('help')      = False
tripwire_hit('heࢗlp')     = False
tripwire_hit('there is a help in the stairwell') = False
'help' occurs in the lexicon at all: False
```

*"help"* is in neither `_EXACT` nor any `_STEMS` entry, so a decorated *"help"*
demonstrates nothing on any table. The re-drive:

```
lexicon terms: 64 | that HIT undecorated in the probe body: 64
16.0.0 : 64 x 12 marks = 768 -> EVADE 0     | restricted to six marks: 0 of 384
15.0.0 : 64 x 12 marks = 768 -> EVADE 744   | restricted to six marks: 372 of 384
         lanes the evading bodies land in: {'lep_low_confidence': 744}
         terms that survive: ['school shooting', 'shots fired']  (2 x 6 = the 12)
```

**0 of 384 and 372 of 384, exact**, the survivors are exactly the two two-word
terms the round names, and the evading bodies land in `lep_low_confidence`
exactly as the file says. (Why they survive is M3.)

### ⑧ THE TWO NEW FINDINGS FROM THE SWEEP

```
content_key digest differs for: 5030 code points
  \W-class channel: 5004 · NFKC channel: 26
_ignorable TRUE: 426 @16.0.0 | 426 @15.0.0 | divergence 0
has_visible_character TRUE: 154809 @16.0.0 | 148997 @15.0.0 | divergence 5812
  one direction only (TRUE@16 & FALSE@15): 5812
```

**5,030 · 5,004 · 26 · 426 both · 154,809 / 148,997 / 5,812 all in one
direction — every figure exact.** (`str.isprintable()` alone is 154,810 /
148,998; the figures printed are `has_visible_character`'s own, which is the
right function to have measured.)

**The persistence exposure is SOUND, and it is now observed rather than
reasoned** (the round listed this as a limit; it is discharged here).
`damper.py` line 706: `burst = record_content_key(conn, …, key=content_key(content_text))`;
`record_content_key` executes
`INSERT INTO intake_meta.content_keys (tenant_id, source_channel, content_key, expires_at) … ON CONFLICT (tenant_id, source_channel, content_key) DO UPDATE SET seen_count = …`;
and `db/migrations/0011_content_keys.sql` declares `content_key bytea NOT NULL`
inside `PRIMARY KEY (tenant_id, source_channel, content_key)`. **The digest is
the primary key the burst count collides on.** A key written by one interpreter
and looked up by another cannot collide, and nothing reds. The one bound the
disclosure does not state is the clock: `expires_at = now() + 60s`
(`BURST["window_seconds"] = 60`), so the exposure is a mixed-interpreter
60-second burst window rather than an unbounded one — which narrows the blast
radius without touching the mechanism.

### ⑨ `m1` VINDICATED LIVE — 258 → 259 → 261, AND THE ROUND STRUCK THE COUNT

Rule: the distinct characters occurring anywhere across the 13 corpus JSON files
in `packages/spine/tests/corpus`, plus `corpus_harness.py`, `test_corpus.py` and
`packages/spine/understand/prompts.py` — 16 files.

```
files: 16
distinct characters at HEAD .....: 258
distinct characters in WORKTREE .: 261
  only in WORKTREE: [('∧','LOGICAL AND'), ('≡','IDENTICAL TO'), ('⟹','LONG RIGHTWARDS DOUBLE ARROW')]
  only in HEAD    : []
  (isalpha,isdigit,category) SHA over the WORKTREE set:
      f633f1d30b671965db749d91cde01092bdab7b532bbdafb8b59619d964f12394
  — byte-identical under BOTH interpreters
```

**258 at HEAD, 259 after the previous cure's `≡`, 261 after this round's `∧` and
`⟹` — three restatements in two rounds, exactly as claimed.** And the file now
reads *"**THE COUNT IS DELIBERATELY NOT WRITTEN HERE** … the INVARIANCE across
the two tables is the load-bearing claim and it needs no count."* **It struck
the count rather than bumping it, and the invariance it kept is the thing that
actually reproduces.**

### ⑩ `m3` — THE 496 DEBT IS NOT IN `corpus_harness.py`; THE TREE'S ONLY 496 IS UNRELATED

```
'496' in corpus_harness.py (worktree) : NONE
'496' at HEAD in corpus_harness.py    : NONE
'496' under packages/ (tracked)       : packages/spine/tests/test_corpus.py:99
    "…number is wrong in the expensive direction.** 62 x 8 = 496 is what a"
```

**One hit in the whole of `packages/`, and it is dispatch arithmetic —
62 × 8 = 496 — with nothing to do with any census.** The maker's claim is TRUE.
`crucible/check_census.py` was NOT opened by this door and is excluded from that
sweep; see WHAT THE DOOR COULD NOT FULLY DERIVE.

### ⑪ THE PROSE CORRECTIONS LANDED IN THE FILE — ALL FOUR

```
964: **AND NO *REMEMBERING* REPLACEMENT PIN SURVIVES ITS OWN TWIN QUESTION.**
976: said *"NO replacement pin survives its own twin question"*, on the
978: a state — so ANY successor must remember something.** The first
980: **structural invariant**, and an invariant IS a state. One exists,
983:     every numeric-VALUED character that is ALPHABETIC
1004: **Whether a better successor than S1 exists is OPEN.**
933: TELLING OF THIS SAID *"SWEEPS THE WHOLE PLANE"*, WHICH [OVERSTATED IT…]
939: count what is actually asserted on: **130 distinct characters at
940: `unidata_version` 16.0.0, 126 of them letters — 126 of 141,028
941: letters in the plane, 0.0893%.** So **140,902 letters could stop
```

The universal is hedged to *REMEMBERING*; the refuted premise is quoted and
answered; S1 is printed in the file; the question is closed as **OPEN**; and
*"sweeps the whole plane"* survives only as a quoted self-correction. Derived:

```
|han| = 91 · 7 corpus strings = 38 distinct (37 letters) · 5 boundary specimens = 5 (2 letters)
UNION of the three asserted sets = 130  (letters: 126)
letters in the plane 141028 | covered 126 -> 0.0893% | uncovered 140902
```

**130 · 126 · 141,028 · 0.0893% · 140,902 — every figure exact.**

### ⑫ THE COLLATERAL CLAIMS

`Dockerfile`'s last `FROM` is `python:3.14-slim` (line 58) and it carries
`CMD ["uvicorn", "packages.spine.api.app:app", …]` (line 123) — **the shipping
interpreter really is 16.0.0**. `packages/spine/pyproject.toml` line 8:
`requires-python = ">=3.12"` — **the declared floor really is 3.12**. Both
sealed files were read only. `scripts/land.sh` carries mtime `16:35:47`,
outside this round's edit window (`18:18:59`–`18:45:34`): **this round shipped
no `land.sh` change**, and the previous round's `m4` is untouched by it.

---

## CHARGE TWO — THE RULING ON "A PIN ON AN OPEN HOLE"

**Driven both directions, on both interpreters, through the real production
function:**

```
### unidata 16.0.0 py 3.14.3
  newly_symbol the witness picks: U+02EF 'MODIFIER LETTER LOW DOWN ARROWHEAD' cat_now=Sk cat_320=Cn
  DIRECTION 1 (as it stands): live-table lane='normal' ; ucd_3_2_0 lane='lep_low_confidence' -> GREEN
  DIRECTION 2 (hole CLOSED by strip S+Cn): live='normal' ; ucd_3_2_0='normal' -> WITNESS REDS
### unidata 15.0.0 py 3.12.14
  newly_symbol: U+02EF — THE SAME CHARACTER
  DIRECTION 1: GREEN     DIRECTION 2: WITNESS REDS
```

**RULING: it is a legitimate artifact, and the campaign's own test is what
settles it.** The twin question is not *"is it green?"* — it is *"can I make it
red by breaking the thing it claims to watch?"* I closed the hole with the
round's own refused candidate and the witness went red on both interpreters. Its
silence and its success are therefore **distinguishable**, which is precisely
what the struck `UNICODE_TABLE` pin could not say for itself.

**What makes it legitimate rather than a form is three things, and all three are
IN the artifact, not in a report.** (i) It declares its own species in its first
line — *"**PINS AN OPEN HOLE. IT IS GREEN BECAUSE THE HOLE IS OPEN, AND IT GOES
RED THE DAY ANYONE CLOSES IT**"* — so no reader can take a green suite as
evidence the hole is shut. (ii) It carries its own **disarm instruction** in the
failing assertion's message: *"If this reds because `_script_evidence` was made
table-independent, **THAT IS THE CURE** — strike this witness and the disclosure
above `_script_evidence` with it."* A pin that reds on the fix is a trap unless
it says so; this one says so, at the exact point the next hand will read it.
(iii) It derives from `ucd_3_2_0` rather than listing the 744, so it runs
identically on both interpreters instead of being green here and unrun there —
and I confirmed that: **the same character, U+02EF, on both.**

**And the maker's own description of it is the most accurate sentence in the
round:** *"Neither — it closes the SHAPE… be clear about what it is: a pin on an
open hole… It would not have PREVENTED this defect."* That is exactly right, and
I will state the consequence harder than the round does: **this witness never
touches the 744.** It fires on U+02EF, a symbol whose symbol-hood post-dates
UCD 3.2.0 by two decades, and it would stay green on an interpreter where the
15.0.0↔16.0.0 divergence had been fully resolved. What it actually asserts is
*"`_script_evidence`'s answer is a function of the interpreter's table"* — a
true, live, checkable structural property, and a **tripwire on the cure**, not a
guard on the defect.

**Its sibling in `test_intake` passes the same test, and I drove it too.** Its
four assertions run green on both tables as they stand, and applying the refused
`Cn`-dropping fold reds its last one on both:

```
### unidata 16.0.0
  DIRECTION 1 (as it stands)               assertions: (True, True, True, True)  -> GREEN
  DIRECTION 2 (hole CLOSED, fold drops Cn) assertions: (True, True, True, False) -> WITNESS REDS
### unidata 15.0.0
  identical in both directions
```

Note the difference between the two, because it matters for what each can see:
the `test_damper` witness derives a **cross-table** comparison from `ucd_3_2_0`;
the `test_intake` witness is **entirely live-table** — it picks `marks[-1]`
(U+1E94A ADLAM NUKTA, assigned on both) and `next(Cn)` (U+0378, unassigned on
both), so it asserts a structural property true on either interpreter and cannot
itself detect that the two tables disagree. That is a coherent design for
*"pins an open hole"*, and its docstring's 372/384 is a measurement stated
beside the test rather than made by it. Both are honest; only one is a
comparison.

**The one thing I hold against it is m4**: the anti-vacuity guard it wrote to
protect against exactly this species cannot itself fire, because `ucd_3_2_0` is
frozen. The discipline is present; this instance of it is a decoration. Its
sibling in `test_intake` — `assertTrue(marks, …)` against the live table — is
the real thing.

**The general ruling, for the next hand:** a witness that is green because a
hole is open is legitimate **iff** (a) breaking the watched property reds it,
driven and shown; (b) the file states that its green is not a claim the hole is
shut; and (c) the failure message names the cure as a lawful cause of the red.
This round met all three. A witness meeting none of them is a check whose
silence and success are indistinguishable, wearing a disclosure — and the
difference between the two is four lines of drive, not a judgement call.

---

## CHARGE THREE — THE THINGS IT COULD NOT DERIVE, ADJUDICATED

**① THE WITNESS-REACH TOTAL: THE MAKER IS RIGHT. IT IS 130. THE DOOR'S 132 WAS
WRONG, AND THE RULE IS NOT UNDERDETERMINED.**

```
|han| (numeric-valued CJK)              = 91
distinct chars in the 7 corpus strings  = 38  (letters: 37)
distinct chars in the 5 boundary specs  = 5   (letters: 2)
raw sum                                 = 134
overlaps: han∩7 = ['三','二'] · han∩5 = ['二'] · 7∩5 = ['a','二'] · han∩7∩5 = ['二']
inclusion–exclusion: 134 − 2 − 1 − 2 + 1 = 130
UNION of the three asserted sets        = 130  (letters: 126)
non-letters in the union: SPACE · ROMAN NUMERAL TWO · DIGIT ONE · DIGIT TWO
```

The previous door's 132 deducted two of the four distinct overlap terms. **The
union is exactly computable and it is 130.** Both hands agree on 126 letters,
and 126 is correct. **The maker had the right answer and declined to claim it,
writing the disagreement into the file instead** — an honest move with a cost:
the file now carries an open disagreement over settled arithmetic. It is settled
here: **130. The next hand may strike the parenthetical.**

**② THE `_fold` VANISH LIST: THE FILE IS CORRECT AND THE MAKER'S SELF-REPORT IS
CORRECT.** The first dropped code point is **U+0897 ARABIC PEPET** (combining
class 230 at 16.0.0, unassigned at 15.0.0), and `tripwire.py` prints U+0897. The
maker's own scratch list said U+0898, which is **ARABIC SMALL HIGH WORD AL-JUZ**
— assigned on **both** tables and therefore not in the disagreement set at all.
So: the orchestrator's value is right, the maker's shifted list was wrong, the
maker said so, and **the artifact carries the right one**. My per-character
drive is the arbiter and it agrees with the direct drive the maker cited over
its own list.

**③ THE `content_key` PERSISTENCE REASONING: SOUND, AND NOW OBSERVED.** See
VERIFIED TRUE ⑧ — the write path, the `ON CONFLICT` clause and the migration's
`PRIMARY KEY (tenant_id, source_channel, content_key)` are all in the tree, and
the 60-second `expires_at` is the one bound the disclosure does not state.

---

## CHARGE FOUR — HYGIENE

**Clean, on everything an artifact can carry.**

```
git stash list                       -> empty (open and close)
git status --porcelain | md5         -> 240c2b81e730afa7296a34c3348e53d0 at open; identical at close
                                        once my own new record file is excluded (it is the ONLY delta)
plant residue in the six live files  -> NONE  (_planted / PLANT B / planted_isalpha: no hits)
stray .bak / .orig / ~ / .tmp        -> NONE
the round's diff mentions check_census -> NO MENTION
containers before my work: 9-11-13-14-15-16-31-88-the62
containers during        : the same nine, plus my own spine-intake-test-pg-99
containers after         : the same nine; mine stopped itself in tearDownClass
six round files' mtimes  -> unchanged across my 31-minute run (18:18:59 … 18:45:34)
scripts/land.sh mtime 16:35:47       -> outside this round's window; no land.sh change shipped
```

Every container that existed when I opened still exists; the only new one is
mine. No `pkill`, no `docker rm`/`stop`/`prune`. Both plants ran in
`git archive HEAD | tar -x` scratch extractions under my scratchpad — the live
worktree was read but never written, and the only run I made against it was the
unplanted control (`Ran 1 test … OK`).

**On the maker's two self-reported kills:** a process killed hours ago leaves no
artifact, so I cannot verify the PIDs. What I can verify is the shape of the
claim — a file edited mid-run does invalidate a gate, the six files' mtimes
(`18:18:59` → `18:45:34`) straddle a plausible run, and the tree carries no
half-written state. **On `crucible/check_census.py`: I did not open it, and
neither can I prove the maker did not.** Its mtime is `18:35:39`, inside this
round's edit window — but that file is another lane's live artifact and a write
by that lane explains it completely. Reads leave no trace on any filesystem, so
*"never opened"* is not a verifiable claim about anyone; what IS verifiable is
that the round's diff never references it and never ran it, and that holds.

**Worker 99 throughout, never unset, never another number.** Every DB suite run
serially: the 3.12 trio, then the 3.14 trio, then the four single-test plant
cells, then the full gate — one at a time, the worker held alone.
`PYTHONDONTWRITEBYTECODE=1` and `-B` on every invocation. No `.env` opened; no
key or matched value printed.

---

## THE FINDING THAT OUTRANKS THE FINDINGS

*"**The round did the previous door's closing move — sweep the neighbours — and
swept for the table's NAME instead of the table's REACH. So it found every
place `unicodedata` is spelled and none of the places the table is read through
a third party. `re`'s `\w` is one of those places; it is in the emergency lane;
and the round measured its divergence, printed the number 5,004, and left it in
the wrong file.**"*

The previous door's finding was that a round measured its own file and printed a
law about the tree. This round's finding is one level in: it measured the *tree's
functions* and printed a law about the *tree's predicates*. Both times the
evidence to go further was already in hand.

`damper.py`'s `content_key` note is the proof that the knowledge existed:

> *"`_PUNCT_EDGE`'s `\W` class, **which is `str`'s word-character table**:
> **5,004** code points change class between the two."*

`tripwire.py`'s `_PATTERN` builds `\b` from that same `\w` class, in the same
package, in a file the round had open. There the same 5,004 flip
`tripwire_hit`, and the round's own sweep-shaped question — *which lane does a
member's report land in?* — has the answer **`lep_low_confidence` on the
interpreter that ships and `tripwire_lexicon` on the interpreter that merges**,
which is the reverse of the direction the round told its reader three times.

**And neither witness this round shipped can see it.** `test_damper`'s pins
`_script_evidence`; `test_intake`'s pins `_fold` and then asserts, on the live
table, that the fold does not remove unassigned characters. Neither ever places
a **letter** adjacent to a lexicon term, so `\b` is untouched by both. A reader
who trusts the green suite and the three reassurances has been told the
emergency path is characterised. It is characterised at three of its four legs.

**AND THE POPULATION IS THREE.** Swept the whole of `packages/spine/`, excluding
tests, for a Unicode-aware regex word class — the one third-party table reader
that a name-based sweep is structurally blind to:

```
packages/spine/intake/damper.py:111   _PUNCT_EDGE = re.compile(r"^\W+|\W+$", re.UNICODE)   <- MEASURED (5,004)
packages/spine/intake/tripwire.py:139 "|".join([r"\b" + re.escape(_fold(t)) + r"\b" ...     <- MISSED
packages/spine/intake/tripwire.py:140          + [r"\b" + re.escape(_fold(t)) for t in _STEMS]))
packages/spine/pii.py:75              DIALLING_URI = re.compile(rb"\b(?:tel|sms|mailto|callto):", re.I)
```

**Three files. Two of them are the round's own two intake files.** The third is
a **bytes** pattern (`rb"…"`), where `\b` is ASCII-only and therefore
table-independent — genuinely clean. So the entire exposed population was two
sites, in two files the round had open in the same minute, and it measured one
and missed the other. *"The sweep was one grep away from complete, and the grep
it needed was for the character class, not for the module name."*

*"The lesson is not 'the round missed one.' It is that **a table-dependence
sweep implemented as a search for the table's name is structurally blind to
`re`, to `locale`, to `str.format`, to `encode('idna')`, to sorting, and to
every other library that reads the same table without saying so.** The next
sweep must enumerate the PREDICATES, not the CALLS — and this round's own
`\W`/5,004 measurement is the receipt showing that was already possible."*

---

## WHAT THE DOOR COULD NOT FULLY DERIVE — ITS OWN CLAIMS, NAMED

1. **The refused-allowlist row's definition.** I could not construct the filter
   producing `141,836 / 136,900 / 963,573`. I proved no general-category subset
   yields it and that the closest natural reading (`isalpha() or combining()`)
   is 76 low on both populations and 60 low on `moved`, with its divergence
   exactly the file's 4,936. **I am asserting that it does not reproduce under
   any definition I tried, not that no definition exists.**

2. **`crucible/check_census.py` is excluded from my `496` sweep**, on the
   standing instruction not to touch it. So *"the tree's only 496"* is verified
   over every tracked file and every untracked file except that one. If it
   carries a `496`, the maker's sentence is imprecise in a way I did not see.

3. **The maker's killed suite runs are unverifiable in principle.** I can
   confirm no live process or container of another lane is missing; I cannot
   confirm which PIDs were signalled or by whom.

4. **The gate is re-derived on a FROZEN mirror, not on the live worktree.**
   Other lanes edited spine test files today between 10:53 and 15:33, and a
   31-minute run on a shared worktree can be perturbed mid-flight, so I ran on
   a `git archive HEAD` + every modified tracked file + the one untracked test
   — a snapshot that loads to the same 1900. In the event nothing moved:
   `git status --porcelain` excluding my own record file hashes to
   `240c2b81e730afa7296a34c3348e53d0` at close, byte-identical to the opening
   value, and all six round files carry their pre-run mtimes. **But the figure
   is still of my snapshot.** And I never observed the two errors myself — I
   reproduced the green, derived the only two tests that could have produced
   them, and inferred the rest.

5. **The `\b` finding is measured on 64 terms × 6 code points at two positions**
   (leading, trailing) and on the whole plane for one term (`gas`). I did not
   sweep all 64 terms × all 5,004 code points × all insertion positions, and I
   did not test multi-character prefixes. **The 330/384 is a floor for the
   probe shape I chose.**

6. **My reading of the `\b` mechanism is that it is not a NEW evasion — it is
   `\b`'s ordinary semantics, and any letter has always broken a leading
   boundary** (`xfire` never fired either, on any table). What Unicode 16.0.0
   changed is *which* code points count as letters, and therefore where the two
   interpreters disagree. **The cross-table divergence is the defect I am
   charging; the prefix-evasion itself is older than this round and is not its
   fault.** I say so explicitly because the difference decides whether the next
   hand writes a cure or a disclosure, and that ruling is not mine.

7. **My "76 offset" and "60 offset" in m2 are arithmetic observations, not
   diagnoses.** I do not know what they are.
