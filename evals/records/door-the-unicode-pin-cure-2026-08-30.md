# DOOR RECORD — THE UNICODE PIN CURE (2026-08-30, REFUSE)

**The artifact:** the deletion of `UNICODE_TABLE` and its `drifted` clause from
`packages/spine/tests/corpus_harness.py`, the docstring half-sentence it
grounded, the now-dead `unicodedata` import, and one sentence in
`scripts/land.sh`. Cured after PR #71 landed green on the local gate
(3.14.3 / unidata 16.0.0) and came back RED on CI (`shard 3 of 6`,
`Ran 381 tests`, `FAILED (failures=6, errors=16)`) at the pinned 3.12.

**The discipline:** maker ≠ checker. The door re-derived every disclosure from
both interpreters, drove the cure's own claim of an exhaustive negative, and
went looking for the successor the file says cannot exist.

---

## THE VERDICT

**REFUSE — narrowly, and the deletion itself is AFFIRMED.** *"The code is
right and every load-bearing measurement reproduces to the digit. What does
not survive is the one sentence that decided a guard would not be built. The
file states, flat and unhedged, that **no replacement pin survives its own
twin question**, on the premise that **any successor must remember
something**. I built one that remembers nothing, drove it red on the pin's own
named hole, and drove it silent across the entire real 15.0.0 → 16.0.0 bump.
A universal refuted by a four-line drive is not a disclosure; it is the round
declining to look."*

---

## SEVERE — the exhaustive negative is false, and it cost a buildable guard

**S1 · A MEMORYLESS SUCCESSOR EXISTS. IT FIRES ON THE DANGEROUS MOVE AND IS
SILENT ON THE HARMLESS ONE.**

The file's argument, in the block that replaces the pin: *"A probe cannot see a
move on one interpreter — only a state — so **any successor must remember
something**, and every rememberable thing … moves on releases where nothing
dangerous happened."* The premise is false. A probe cannot see a move, but it
can see a **structural invariant**, and an invariant is a state.

The candidate — *"every numeric-VALUED character that is ALPHABETIC is a CJK
ideograph"* — is derived wholly from the live table. No version label, no
pinned population, no count. Driven on the local gate:

```
A · LIVE TABLE  -> 0 violations  (SILENT)
B · U+2161 Nl->L injected -> 1 violations  -> [('0x2161', 'ROMAN NUMERAL TWO')]  FIRES
C · replay 15.0.0 -> 0 violations; 16.0.0 -> 0 violations across a bump that moved 4924 code points into L  -> SILENT ON THE HARMLESS BUMP
D · of the 4924 newly-alphabetic code points, numeric-valued AND non-CJK: 0
    (numeric-valued among them at all: 0, all CJK: True)
```

Cell **B** is the pin's own message, honoured: *"A code point moved INTO a
letter category reopens the hole this leg closes."* `'Ⅱ'` is the witness's own
pinned boundary and the sharpest edge the file could find against rule 6's
predicate; if the Consortium made it a letter, rule 6 goes silent on it and
**S1 names it by name**. Cell **C** is the discrimination the struck pin never
had: across the one real bump available, the pin fires and S1 does not.

It is not vacuous, and it is not the tautology the file already refuted:

```
py 3.14.3 | unidata 16.0.0
  numeric-valued code points ..................... 2002
  of which isalpha() (the non-vacuity witness) ... 91
  of which NOT CJK-named (S1 violations) ......... 0 []
py 3.12.14 | unidata 15.0.0
  numeric-valued code points ..................... 1912
  of which isalpha() (the non-vacuity witness) ... 81
  of which NOT CJK-named (S1 violations) ......... 0 []
```

Ninety-one witnesses on the gate's table, eighty-one on CI's — so like the
sweep beside it, S1 needs its own `assertTrue` against the day the numeric
sweep empties, and then its silence and its success are told apart.

**Where it lives is the sharpest part.** S1 is the CONVERSE of a loop the
witness already runs. `test_corpus`'s rule 6 witness sweeps
`CJK ∧ numeric ⟹ Lo ∧ alphabetic` — the moved-OUT direction. S1 is
`numeric ∧ alphabetic ⟹ CJK` — the moved-IN direction, the one the cure's
*"WHAT IS GIVEN UP"* paragraph prices as unguarded. **The two sets are the same
set today**, and the witness already builds it:

```
  witness han (CJK ^ numeric) ....... 91
  S1 guarded (alphabetic ^ numeric) . 91
  identical sets .................... True
  S1 domain (all numeric-valued) .... 2002
```

The only change is the domain — from the 91 to the 2,002 — which is what lets
it see a new entrant instead of only a departure. Same loop, one assertion,
about four lines. *"The round did not decline a guard it could not build. It
declined one it had already written half of, in the file it cited as the
reason none was needed."*

**The steelman, stated and answered, because the door is held to its own
standard.** One could reply that S1 *does* remember something — the sentence
*"numeric letters are CJK"* is written into the test. Under that loose reading
every assertion is memory and the maker's claim becomes unfalsifiable. But the
maker's argument is not the loose reading; it is specific and it is testable:
*"every rememberable thing … **moves on releases where nothing dangerous
happened**."* S1's asserted invariant **did not move** across the one real
release available, while 4,924 code points changed letterhood under it. **The
premise fails on its own terms, not on a definition.**

**And the disclaimer does not license the sentence.** The maker's own
disclaimer — *"my argument from the structure of the problem plus two drives…
not an exhaustive negative over all possible successors"* — is correct in form
and **it never reached the artifact.** It was said to the orchestrator. What
landed in `corpus_harness.py` is a bold heading with no hedge in it, followed
by a universal quantifier (*"any successor"*, *"every rememberable thing"*).
A reader of the file meets a closed question. *"No drive can produce an
exhaustive negative — which is exactly why a file may not print one."*

**What I tried and rejected, because that is not the same as saying none
exists:**

| candidate | verdict | the drive |
|---|---|---|
| `isalpha() ≡ category().startswith("L")` | **TAUTOLOGY — the maker is right** | 0 disagreements over all 1,114,112 code points, **both** tables |
| `isdigit() ∧ isalpha() = ∅` | TAUTOLOGY — the general categories partition; `Nd`/digit-property points are never `L` | rejected on the same ground as above |
| pin the letterless populations (`Nl`/`No`/`So`) | memory, and it moves on a harmless release | `So` 6,634 → 7,376 across a bump with 0 dangerous moves |
| pin `unidata_version` | the struck pin | fires on every release; 0 of 4,924 dangerous |
| **S1 · numeric ∧ alphabetic ⟹ CJK** | **SURVIVES** | fires on U+2161; silent on all 4,924 |
| S2 · fingerprint the lane's own alphabet | has memory, but its silence and success ARE distinguishable — it fires only on a character this lane actually uses, never on an assignment nobody references | see VERIFIED TRUE: the SHA the maker computed as evidence *is* this guard, unrecognised |

---

## MODERATE

**M1 · *"SWEEPS THE WHOLE PLANE"* OVERSTATES THE ASSERTION BY THREE ORDERS OF
MAGNITUDE, AND IT IS THE CLAUSE THE DELETION RESTS ON.** The file's reason for
striking the pin's stated ground: *"The moved-OUT direction DOES red
elsewhere: `test_corpus`'s rule 6 witness **sweeps the whole plane** and
asserts every numeric-valued CJK ideograph is `Lo` and carries an alphabetic
character, and drives the seven scripts this corpus actually holds."* The
**loop** traverses the plane; the **assertion** is scoped by a filter. Derived:

```
unidata 16.0.0
  letters in the plane (isalpha) .................... 141028
  numeric-valued CJK the sweep ASSERTS on ........... 91
  distinct characters in the 7 corpus-script strings  38  (letters among them: 37)
  distinct characters in the 5 boundary specimens ... 5
  TOTAL distinct characters the witness PINS ........ 132  (letters among them: 126)
  -> moved-OUT coverage: 126/141028 letters = 0.0893%
  -> letters whose loss of letterhood would be SILENT: 140902
  -> moved-IN coverage: 6/973084 non-letters = 0.000617%
```

**140,902 letters could stop being letters with nothing in this tree going
red.** Hangul, Cyrillic, Devanagari, Thai, Hebrew — every one of them is
covered only at the specific characters the seven strings happen to contain.

**And the corpus itself is not a second guard here**, which is the part that
makes 126 the whole number rather than a floor. The witness's own comment says
so and it re-derives: `cases: 179 | authoring u8.suggested_recipient_groups: 0`.
No authored case exercises this leg, so no case's declared expectation can red
when a character under it moves. The 126 constructed specimens in
`test_corpus` are the entire live guard on rule 6's ground.

The consequence is in the pricing, not the code. The block headed **"WHAT IS
GIVEN UP, SAID PLAINLY SO THE NEXT HAND MEETS IT AS A FACT"** prices exactly
one direction: *"An assigned code point that moves INTO `L` and is neither
`'Ⅱ'` nor `'2'` nor a numeric CJK ideograph would widen this leg's hole with
nothing in this tree going red."* True, and honestly said. **The OUT direction
is not priced at all — because two paragraphs earlier it was declared covered.**
The honest sentence the next hand needs is the one the file does not carry: *an
assigned letter that stops being a letter, and is not one of 126 characters,
reds a lawful group name with nothing in this tree going red either.*

*"The deletion is right. The argument for it is stronger than the evidence
supports, and the half of the price it declared paid is the half it did not
measure."*

---

## MINOR

**m1 · THE 258-CHARACTER FINGERPRINT IS 259, AND THE CURE'S OWN EDIT BROKE
IT.** The file asserts *"the **258** distinct characters occurring anywhere
across the 13 corpus files, this file, `test_corpus` and
`understand/prompts.py` agree on `(isalpha, isdigit, category)` to a matching
SHA-256 under both interpreters."* The invariance holds — see VERIFIED TRUE —
but the count does not:

```
### at HEAD (before the cure)
  distinct characters ....... 258
--- which characters differ between HEAD and the cured file ---
  only in HEAD  : []
  only in cured : ['≡']
```

Measured at HEAD, written into the file the measurement was taken from, after
the edit. **The one character that broke the count is the `≡` the cure added
to state the `isalpha() ≡ L*` tautology that justifies the deletion** — it
enters the file on exactly one line, the one reading *"is a TAUTOLOGY on the
`isalpha() ≡ L*` identity driven"*. Zero consequence; perfect species. *"A
figure every citation of makes staler."*

**m2 · THE 8,527 FIGURE IS WRITTEN TWICE AND ONLY ONE COPY LEARNED THE
LESSON.** The rewritten header block now correctly writes the letterless
populations as a measurement at a named version **and gives both**: *"at
15.0.0 the same sweep finds `Nl` 236 · `No` 915 · `So` 6,634."* The second
copy, inside rule 6's own body, still reads *"code points at
`unicodedata.unidata_version` 16.0.0: `Nl` 236/236 · `No` 915/915 · `So`
7,376/7,376 red — 8,527 letterless code points."* **It is correctly scoped to
a named version and it is not false** — but a reader who meets that copy on
CI's interpreter gets no signal that the number there is `So` 6,634 and 7,785.
Both counts re-derived from both tables; both correct as written. Named, not
charged.

**m3 · THE `check_census.py` DEBT DOES NOT EXIST.** The disclosure says the
tool *"carries a tree-wide figure of **496 raw pairs** that becomes 495 once
this lands."* It does not. That file's own paragraph reads: *"**AND THE RAW
TOTAL IS NO LONGER WRITTEN DOWN ANYWHERE — `cap_note` DERIVES IT ON EVERY RUN
AND THE LEDGER PRINTS IT.** It stood here as `496 raw pairs`, IN TWO PLACES,
and it was the one figure in the paragraph that MOVED under its own
measurement: 491 at 13:35, 496 at 13:56 … one of them was mid-cure on
`corpus_harness.py`."* The figure was retired, and this cure is named in the
retirement. **Almost certainly true when written** — `crucible/check_census.py`
carries mtime `17:19:49` against `corpus_harness.py`'s `17:08:48`, so the other
lane dissolved the debt eleven minutes after the cure was written. Reported as
staleness, not as a fabrication. The file was read only; it was not run and not
touched.

**m4 · A DATE ON THE CONSORTIUM'S ACT.** `land.sh` now says *"a stdlib that
moves between them — `unicodedata`'s table did, on 2026-08-30 — reds there and
is silent here."* The honest reading is *"was observed to differ on
2026-08-30"*, and that is defensible. The other reading — that the table moved
on that date — is false; 16.0.0 is not a 2026-08-30 release. One word (`showed`,
`was found to`) closes it.

---

## VERIFIED TRUE — the door's own outputs, every clause of Charge One

**Both interpreters, stated once for the whole record:**
`local 3.14.3 unidata 16.0.0` · `oracle 3.12.14 unidata 15.0.0`.

**① THE MEASUREMENT THE WHOLE DELETION RESTS ON — TRUE, TO THE DIGIT.**
Alphabetic sets dumped from both interpreters over all 1,114,112 code points
and differenced:

```
15.0.0 alpha=136104  16.0.0 alpha=141028  delta=4924
moved INTO letter (in 16, not in 15): 4924
moved OUT of letter (in 15, not in 16): 0
  their category AT 15.0.0: {'Cn': 4924}
  assigned-non-letter -> letter (the pin's named hole): 0 of 4924
```

Every clause: 4,924 in, **0 out**, **all 4,924 `Cn`**, and the transition the
pin's own message names — **0**. The full category churn is 5,813, of which
`('Cn','Lo')` 4,865 and `('Cn','So')` 742; **assigned → assigned: exactly one**,
`0x1171E` `Mn` → `Mc`. The pin fired on a release whose only assigned
recategorisation was a Malayalam mark changing spacing class.

**② THE TAUTOLOGY — TRUE ON BOTH TABLES.**

```
3.14.3 | unidata 16.0.0 | total cp 1114112 | alpha 141028 | isalpha != L* disagreements: 0
3.12.14 | unidata 15.0.0 | total cp 1114112 | alpha 136104 | isalpha != L* disagreements: 0
```

The memoryless successor the file names — *"`Nl`/`No`/`So` carry no letter"* —
genuinely can never fire. The reason given for not building **that** guard is
sound. It is not a reason for not building **any**.

**②b THE TABLE-INVARIANCE CLAIM HOLDS, AND ITS PREMISE CHECKS OUT.** The file
claims *"Every string-level predicate this lane builds is a function of those
three [`isalpha`, `isdigit`, `category`], so the lane is table-invariant over
everything it actually holds."* Grepped for the table-dependent predicates that
are **not** functions of those three — `.lower()`, `.casefold()`, `.upper()`,
`.title()`, `.swapcase()`, `.isspace()`, `.isalnum()`, `.isnumeric()`,
`.isdecimal()`, `.isprintable()`, `unicodedata.normalize` — across
`corpus_harness.py` and `test_corpus.py`: **one hit in the harness and none in
the witness**, and the one is `step.upper()` on an ASCII rule-step name
(`"u8"`). The premise is sound as written. And the SHA it is offered as
evidence for reproduces byte-identically on both interpreters:
`3fa9276ebab9442bc9a7a384b9a70bd950ceb30cbe1639d35fa372228b92eff6`.

**③ THE 3.12 EVIDENCE — TRUE, AND THE PINS ARE CI'S.** `ai-code-gates.yml`
declares `python-version: "3.12"` and installs exactly
`psycopg[binary]==3.3.4`, `fastapi==0.141.1`, `uvicorn==0.52.0`,
`procrastinate==3.9.0`, `httpx==0.28.1` — all five, no sixth. A venv built from
the 3.12 oracle with those five and nothing else:

```
RUNNER python 3.12.14 unidata 15.0.0
Ran 53 tests in 25.311s
OK
```

**53 is the real collected count** — `grep -c "    def test" test_corpus.py`
→ `53`, and 53 ran. **`TheStructuralMode`'s 14 ran against a live database**:
14 method definitions in the class, 14 names in the verbose log, `setUpClass`
green, `db_util.start_db()` on `spine-intake-test-pg-93` at port 5594. Not a
skip anywhere in the run.

**④ THE SPECIES TEST — REPRODUCES, INCLUDING THE SPLIT.** HEAD extracted with
`git archive` into a scratch tree (the live worktree was never disturbed), run
on the same 3.12 venv:

```
Ran 32 tests in 16.108s
FAILED (failures=6, errors=16)
```

**The same 6/16 split CI reported**, not merely the same 22. The 32-vs-53 gap
is fully accounted: `setUpClass` errors collapse `TheCorpusOnDisk` and
`TheStructuralMode`, so their 21 tests never enter the count. Every one of the
16 errors carries one message and it is the pin's:

> `DefectiveCase: rule 6's 'Plain words only' leg is grounded in str.isalpha(), whose extension is the Unicode Consortium's table, pinned here at 16.0.0 and now 15.0.0.`

**At case level, all four cells driven:**

| | pin | 3.12 / 15.0.0 | 3.14 / 16.0.0 |
|---|---|---|---|
| reverted | PRESENT 16.0.0 | **`DefectiveCase` 179/179`, 1 distinct message** | 0/179 |
| cured | ABSENT | **0/179** | 0/179 |

`_the_anchors_still_hold()` → **1 entry** reverted on 3.12, **0** in all three
other cells. **179/179 and 0/179, exactly as disclosed.**

**⑤ THE REVERT IS SILENT ON 3.14 — TRUE, AND THE READING IS RIGHT.** Same
extracted HEAD, same worker, local interpreter: `Ran 53 tests in 23.939s` /
`OK`. *"That silence is the defect, not an exemption"* — **the door agrees, and
would put it harder.** A guard that is green on the machine that decides
whether to land and red on the machine that decides whether to merge has
inverted its own purpose: it is not detecting drift, it is manufacturing it,
and it manufactures it on the only leg that can block a merge. The local gate's
green was not luck; it was structurally guaranteed by the pin equalling the
gate's own table. *"A pin whose value is derived from the machine that must
never fail it can only ever fire on the machine nobody is watching."*

**⑥ `Ran 1898 tests` / `OK` — RE-DERIVED, AND IT IS THE SAME NUMBER.** See
THE CLOSING NUMBER below.

**⑦ THE `land.sh` EDIT — TRUE ON ALL FOUR CLAUSES.** `bash -n scripts/land.sh`
→ clean. It touches **only** the false sentence: *"and it is the same oracle"*
becomes *"and IT IS NOT THE SAME ORACLE"*, with the necessary/sufficient
distinction added; *"Neither is a person. This control does not merge, by
decision — see this file's header."* survives verbatim as a sentence, re-wrapped
across the added lines and otherwise untouched. It **derives** rather than
asserts, and the
derivation is sound: the gate runs `python3 evals/run_evals.py` in the same
shell with the same PATH, and every leg inside `run_evals.py` shells out to
`python3` too. Rendered for real:

```
   second, and IT IS NOT THE SAME ORACLE. This gate ran Python 3.14.3;
   `ai-code-gates.yml` pins python-version 3.12, and a stdlib that moves
   between them — `unicodedata`'s table did, on 2026-08-30 — reds there
```

And the block is unreachable under the `LAND_VERIFY` override, so it can never
report an interpreter for a gate that did not run. `test_landing_control`
asserts nothing about it: its two anchors are the checkout line and the HEAD
post-condition, and a grep of the whole witness for `same oracle`, `first
witness`, `NECESSARY`, `python3 -V`, `unicodedata`, `3.12` and `ai-code-gates`
returns **nothing**.

**⑧ THE PROVENANCE — TRUE, EXACTLY ONE COMMIT.**
`git log -S'UNICODE_TABLE = "16.0.0"'` over all paths returns one line:
`7bba82d the corpus grows a guard that asks whether it ran…`. At `4f4da5e` the
string `UNICODE_TABLE` appears **0** times in the file; at `7bba82d`, **3**.
The pin was born and killed inside one night.

**⑨ THE SELF-REPORTED DISCREPANCY — THE ATTRIBUTION IS SOUND, AND THE DOOR CAN
NAME THE MECHANISM THE MAKER COULD NOT.** Four cells driven:

| | mismatch at IMPORT time | patched AFTER import |
|---|---|---|
| **3.12 / 15.0.0** | `failures=6, errors=16` | `failures=6, errors=16` |
| **3.14 / 16.0.0** | `failures=6, errors=16` | **`failures=5, errors=17`** |

Only the post-import patch on 3.14 differs, and 3.12's post-import cell does
not differ because on 3.12 the mismatch **already existed at import** —
`16.0.0` against a 15.0.0 table — so the patch changed nothing about when the
guard could fire. **Exactly one test moves, and it is
`test_EVERY_FIELD_EVERY_RULE_READS_IS_A_REAL_CONTRACT_FIELD`:** FAIL in the
three import-time cells, ERROR in the fourth. The mechanism is that test's own
plant-and-exec idiom — it re-compiles `corpus_harness`'s **source text** and
asserts `namespace["_the_anchors_still_hold"]()` is empty. A monkeypatch on the
imported module never reaches the re-exec'd copy: the source literal still says
`16.0.0` and the live table still says 16.0.0, so that assertion **passes**,
and the test runs on to `H.load()`, where the patched module raises. FAIL → ERROR,
6/16 → 5/17. *"The maker's attribution was right for the right reason and it
did not know why; the discrepancy is the campaign's own plant idiom being
honest about a monkeypatch."*

**⑩ THE COLLATERAL — THE STRIKETHROUGH HALF IS EXACT.**

```
HEAD (reverted/pinned): paired spans=27  raw '~~' marks=54  (marks/2=27.0)
worktree (cured):       paired spans=26  raw '~~' marks=52  (marks/2=26.0)
```

**27 → 26, one pair removed**, both by regex span and by raw-mark count. The
`check_census.py` half is m3 above.

---

## CHARGE FOUR — THE TWIN QUESTION, RE-DRIVEN

**Six FIRES, zero SILENT, on BOTH tables.** Each of the six rule-6 witness
assertion sites was exercised as it stands (must be green) and against a
planted violation (must be red), using the campaign's own plant-and-exec idiom
against the real compiled source:

```
py 3.14.3 | unidata 16.0.0 | |han| = 91
  A · the seven corpus scripts stay silent             live=green planted=red   -> FIRES
  B · the 'Ⅱ'/'2'/'Ⅱa'/'二'/'a1' boundary               live=green planted=red   -> FIRES
  C1 · assertTrue(han) — the sweep's own entry condition live=green planted=red   -> FIRES
  C2 · every numeric CJK is category Lo                live=green planted=red   -> FIRES
  C3 · every numeric CJK carries a letter              live=green planted=red   -> FIRES
  C4 · the hand list is a STRICT subset of the sweep   live=green planted=red   -> FIRES
  ALL SIX FIRE, ZERO SILENT

py 3.12.14 | unidata 15.0.0 | |han| = 81
  … identical, all six FIRES
```

Site **B**'s plant is the pin's own named hole made real —
`c.isalpha() or c == 'Ⅱ'`, an assigned non-letter becoming a letter — and
the boundary specimen catches it. Site **A**'s plant is
`c.isalpha() and c.isascii()`, the day CJK/Arabic/Hangul stop being letters, and
the seven corpus scripts catch it. Site **C1** is the anti-vacuity guard the
cure round four added, and narrowing the sweep's filter to `CJKX` empties it and
reds it, so it is not decorative. *"The witness the cure leans on genuinely
carries its own weight — at the 126 characters it names."*

**The two guards the cure leaves standing in `_the_anchors_still_hold` both
fire, and its entry condition holds.**

```
LIVE            _the_anchors_still_hold() -> 0 entries (must be 0)
guard 1 · EMPTY MAP planted   -> 1 entries -> FIRES
    `TURN_ANCHORS` is empty, so this door checked NOTHING and would have let every rule enforce on the founder's behalf with no ratified sentence standing
guard 2 · DRIFTED ANCHOR planted -> 1 entries -> FIRES
    u8.groups_are_not_identifiers: the U8 turn no longer contains its anchor 'Plain words only: no email addressesXYZ' …
entry condition: len(TURN_ANCHORS) = 7 | total anchor pairs = 15
```

Seven rules, fifteen anchor pairs — the comprehension runs on real data, and
the deletion left the function with two live teeth and no dead ones. **The one
thing the cure removed is the one thing in that function whose silence and
success were indistinguishable at home and distinguishable only in CI.**

**And the file no longer imports `unicodedata` at all** — proven, unintentionally,
by my own first attempt at site B: a plant referencing `unicodedata.category`
died with `NameError: name 'unicodedata' is not defined` inside the compiled
harness. The import is genuinely dead and genuinely gone; two prose mentions
remain and neither is code.

---

## THE FINDING THAT OUTRANKS THE FINDINGS

*"**The cure removed the tree's only announcement of a Unicode table move from
the one place the move was harmless. The place it is NOT harmless is
`packages/spine/intake/damper.py`, it is production code, it is live right now,
and nobody looked.**"*

`damper.py`'s `_script_evidence` strips symbol characters before deciding
whether text carries non-Latin script evidence:
`"".join(c for c in t if not unicodedata.category(c).startswith("S"))`. That
predicate's answer moved between CI's table and the gate's:

```
  category().startswith('S')  15.0.0=  7770   16.0.0=  8514   delta=+744
  category() == 'Cf'          15.0.0=   170   16.0.0=   170   delta=+0
  code points whose S-verdict FLIPS between CI's table and the gate's:  744
```

Driven through the real function, on both interpreters, on all 744:

```
### local gate (3.14 / 16.0.0)
  _script_evidence('the lights are out <c>') TRUE for 0/744 of the 744 S-flipping code points
    U+2427 cat='So'   _script_evidence=False  _looks_lep_or_low_confidence=False
### CI       (3.12 / 15.0.0)
  _script_evidence('the lights are out <c>') TRUE for 744/744 of the 744 S-flipping code points
    U+2427 cat='Cn'   _script_evidence=True   _looks_lep_or_low_confidence=True
```

**744 of 744. Opposite answers, every one.** `_looks_lep_or_low_confidence` —
the limited-English-proficiency read that steers routing — returns `True` on
the interpreter that merges the code and `False` on the interpreter that
blesses it, for every code point whose symbol class moved with Unicode 16.0.0.
Nothing reds. No test names them.

This is not a regression the deletion caused: the struck pin raised
`DefectiveCase` on authored corpus cases and never reached `damper.py`. It is
worse than a regression. **It is the exact law the cure itself wrote into
`land.sh`** — *"a stdlib that moves between them … reds there and is silent
here"* — asserted as a general truth about this tree by a round that had both
interpreters built, warm, and in hand, and that ran the comparison on exactly
one file: its own.

*"The round asked 'what does rule 6 lose if the table moves?' and answered it
completely. The question the evidence in front of it licensed was 'what does
THIS TREE lose if the table moves?' — and the answer to that one is not in rule
6. `str.isalpha()` is a test harness reading a corpus nobody's safety depends
on. `unicodedata.category(c).startswith('S')` is the intake damper deciding
whether a resident who does not write English gets read as one. **The pin was
in the harness. The exposure is in the intake.**"*

The three files that import `unicodedata` are `test_corpus.py`,
`intake/tripwire.py` and `intake/damper.py`. Two of the three are production
intake. Neither is measured. That is the next round, and it is larger than this
one.

---

## THE CLOSING NUMBER

**⑥ TRUE, AND THE FIRST INDEPENDENT DERIVATION OF IT.**
`SPINE_TEST_WORKER=93 python3 -B -m unittest discover -s packages/spine/tests -t .`
on the CURED worktree, 3.14.3, serial, the worker held alone for the whole run:

```
Ran 1898 tests in 1865.884s

OK
```

**1898, exact.** `^FAIL:`/`^ERROR:` lines: **0**. Expected failures: **0**.
**Zero skips** — the summary is a bare `OK` with no `(skipped=N)`, and the
single textual `skipped` in the capture is a test's own stdout naming a probe
command (`~ skipped: libration-no-such-command-9d3f1a`), not a unittest skip.
The maker ran it on worker 91 and reported `1865.416s`; this door ran it on
worker 93 and got `1865.884s` — 468 ms apart on a 31-minute wall clock, which
is agreement, not a discrepancy. The figure appears in `7bba82d`'s landed
commit message as *"Full spine suite 1898, OK, zero skips."* **It had never
been independently derived by anyone until this run.**

---

## A PROPERTY OF THE DISPATCH, NOT OF EITHER AGENT — RECORDED SO THE NEXT HAND MEETS IT AS A FACT

**Both the corpus MAKER and this door stalled at the same place, for the same
reason: each launched the 31-minute full suite detached and then waited for a
completion notification the harness was never going to send.** A detached run
is not a tracked child of the turn that started it; nothing wakes the agent
when it exits. The maker hit this before me and I hit it after, independently,
without either of us having done anything wrong with the suite itself — mine
was alive and healthy at 13:20 elapsed while I sat waiting on a message.

**The cure is one line and it belongs in the next hand's reflex, not in a
file:** poll your own capture with a bounded `until grep -aqE "^Ran |^OK$|^FAILED"`
loop and read the result, rather than arming a watcher and waiting.

*"This is worth writing down for the same reason everything else in this record
is: it is a silence that reads exactly like work in progress. A door whose
suite has finished and a door whose suite has hung look identical from the
inside — which is this campaign's own twin question, asked of the harness that
runs it rather than of the code it runs. **The orchestrator names three
destroyed databases tonight from the sibling mistake — a second run on a
worker already held. Both failures are the same shape: a worker isolates an
agent from other agents, and a notification isolates an agent from nothing at
all.**"*

## HYGIENE

Worker 93 throughout, never unset, never another number. Every DB suite run
**serially** — the full suite held the worker alone; the six-site witness
drives, the successor drives and the plane sweeps touch no database.
`PYTHONDONTWRITEBYTECODE=1` and `python3 -B` on every invocation. No `pkill`.
No `docker rm`/`stop`/`prune` of any container not opened by the harness on
worker 93. **The live worktree was never modified**: the reverted runs used a
`git archive HEAD | tar -x` extraction into scratch, so no `git checkout`, no
`git stash`, no window in which another lane could read a reverted
`corpus_harness.py`. `git status --short` and `git stash list` are byte-identical
to the state at the door's opening. `crucible/check_census.py` and
`evals/records/door-the-census-*` were read and **never run and never written**.
No `.env` opened; no key or PII value printed.

## WHAT THE DOOR COULD NOT FULLY DERIVE — ITS OWN CLAIMS, NAMED

1. **CI's `Ran 381 tests` was not reproduced.** The 6/16 split reproduces
   exactly on the pinned interpreter; the 381 belongs to `shard 3 of 6` of the
   whole oracle and this door ran `test_corpus` alone. The split is the
   signature; the total is not derived here.
2. **S1 was driven against exactly two Unicode tables.** I can say it fires on
   the pin's named hole and is silent across 15.0.0 → 16.0.0. I **cannot** say
   it has never fired spuriously on an earlier release — I have no earlier
   tables. A maker adopting it should say so in the same breath.
3. **S1 covers the number-like half of rule 6's hole, not all of it.** A
   letterless *non-numeric* code point moving into `L` is still silent under
   S1. It is a strictly better guard than the pin, not a complete one, and it
   must be landed as that.
4. **m3's exculpation is inferred from mtimes, not observed.** I did not watch
   `check_census.py` change; I read two timestamps eleven minutes apart and
   concluded the debt was real when written. Another lane owns that file.
5. **The 0.0893% coverage figure counts characters, not risk.** It is the
   honest denominator for *"could move in silence"*; it is not a claim that
   140,902 letters are equally likely to move. No table of historical
   recategorisation rates was available to weight it.
