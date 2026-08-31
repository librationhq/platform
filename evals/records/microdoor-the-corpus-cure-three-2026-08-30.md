# MICRO-DOOR — THE CORPUS CURE, ROUND THREE (2026-08-30, REFUSE)

**The artifact:** the round answering `microdoor-the-corpus-cure-two-2026-08-30.md`
— rule 7's unreachable antecedent, the eleven-field class check, and the widening
of rule 6. **Read-only, no Docker, no DB.**

---

## THE VERDICT

**REFUSE.** *"Not for the artifact on disk — **which is the cleanest this lane has produced** — but for the round's actual product. This round's deliverable was FOUR CORRECTIONS. Three are right. The fourth convicts another party of a falsehood it did not commit. And the round's central act, the class check, has a stated safety property its own code does not honour, reproducible in one line of ordinary Python."*

### FATAL

**F1 · THE CLASS CHECK'S STATED SAFETY PROPERTY IS FALSE FOR THE CALL SHAPE, and `u5.duplicates` reproduces exactly through it.**
The docstring: *"**AN UNRESOLVABLE ARGUMENT IS A FAILURE, NOT A SKIP** — a field name this sweep cannot see is a field name it cannot check, which is the silence it exists to break."* But the harvest matches `ast.Call` with `func.id == "_authored"` **and exactly three positional args**, so a call it cannot resolve at the **shape** level is a `continue` in total silence:

| edit | sweep | pairs |
|---|---|---|
| `_authored(case, step="u5", field="duplicates")` | **SILENT** | 11→10 |
| `_args = (case,"u5","duplicates"); _authored(*_args)` | **SILENT** | 11→10 |
| `_a = _authored; _a(case,"u5","duplicates")` | **SILENT** | 11→10 |
| `sys.modules[__name__]._authored(...)` | **SILENT** | 11→10 |
| *control* `_authored(case,"u5",f"dup{''}licates")` | RED (unreadable) | — |

**The first is ordinary, idiomatic Python.** Driven end to end with it: the sweep returns `[]`, the module imports, the anchors hold, 179 cases give zero contradictions, and **rule 7 fires unconditionally on the lawful paired case.** *"That is F1 from the round-two door, restored byte for byte, **by the guard built to make it impossible.**"* The only thing left standing is `test_corpus`'s hand-typed `assertEqual(11, len(pairs))` — **and the sweep's own docstring says why that is not a guard**: *"a hand-typed list of 'the eleven fields' would be a second thing to keep agreeing, and the whole defect it guards is a name that stopped agreeing with a model."* It reds `11 != 10`, a counting message a hand renumbers, not *"a rule escaped."*

### HIGH

**H1 · THE DISCLOSURE IS WRONG IN MECHANISM AND NAMES THE LEAST LIKELY OF EIGHT DOORS.**
The maker: *"both the harvest and the escape-check are scoped to the function NAMED `turn_contradictions`."* **The harvest is not** — it walks the whole module, and a ghost field read through `_authored` **inside a helper is CAUGHT**. *"The maker understated its own guard in one direction — and missed strictly worse holes in the other."* Ten evasions driven against the `_authored`-only assertion: **all five the brief named are CAUGHT** (local alias, `getattr`, dict unpack, comprehension, nested function). Four evade — `case["expect" + "_model"]`, a module-level `_EM` constant, `case[chr(101)+"xpect_model"]`, and the disclosed helper. **Eight doors; seven need no second function; the maker disclosed the one that does.**
**The judgment, since it was asked for directly:** *"'One function today' is not sufficient — but that is not the disease either. `u5.duplicates` was a branch whose ANTECEDENT COULD NOT BE SATISFIED; the generalization here is a branch whose antecedent is satisfied the moment a hand extracts a method. **Unreachable is not the same as unbuilt.** But building 'every function reachable' would close ONE of my eight and leave SEVEN. **The disease is not the scope. It is that a SYNTACTIC sweep is being asked to make a SEMANTIC guarantee** — both checks are anchored to a FORM (a call shape; a string literal) rather than a property. A guard whose subject is a typed name is exactly right as a diagnosis, and the maker applied it to the function name while its own two anchors are the call shape and a string literal."*
***"Which risk is real: neither, as posed. The real risk is that the guard's silence is indistinguishable from its success."***

### MEDIUM
**M1 · *"The door's 29 complete same-line does not reproduce"* IS FALSE.** Reconstructing the page as it stood before this round (un-strike the three spans it added; remove the correction prose it appended, which carries the fourth inline-code `~~`) gives **183 raw markers — an odd count** — so a naive scanner mis-pairs from there and sweeps in the demonstration span. On that page: **91 spans ✓ · 36 lines ✓ · 3 wrapping ✓ · 29 complete same-line ✓ — four independent statistics, four exact hits, one method held fixed.** *"The maker vindicated three quarters of the door's tuple — including correctly diagnosing the 91's mechanism — and then declared the fourth unreproducible using a DIFFERENT method on a DIFFERENT page state. That is the 'one sentence, two counting methods' error committed inside the paragraph named for fixing it, facing the other way: **the page was allowed to move while the method was swapped.**"* **This is the correction of an orchestrator and a third party, and it is the one that had to be right.**
**M2 · `str.isalpha()`'s EXTENSION IS OWNED BY A VERSIONED EXTERNAL TABLE THAT NO ANCHOR HOLDS.** `unicodedata.unidata_version == 16.0.0`; nothing in the lane pins it. A code point recategorised into `L` silently reopens the hole; one out silently creates a false positive; **neither event reds anything.** *"The rule has a **second author — the Unicode Consortium** — and the map holds nothing to it."*

### LOW
**L1** a second tautology sits unlabelled beside the labelled one: *"ZERO under the contract alone"* is a **theorem, not a measurement** — `contracts.py`'s predicate is byte-identical to rule 6's leg 2 and rule 6 adds a disjunct, so contract-alone is empty by construction. Of the four counts beside the correctly-labelled tautology, **three are real and one is not.** · **L2** `floor 12` is **not a place word** — both `floor 12` and `floor 16` mean a ratified stratum floor in build prose; the true count of digit-bearing place words in the 179 cases is **three**. The maker's arithmetic is exact and its correction of the prior door is right. · **L3** the AMBER report names a class and reads as a total: **1** `DEAD_LINE_CITE`, **122** `UNRECOVERED_LEGACY_CITE`, all 123 proven pre-existing by byte-identical output against a clean `git archive HEAD`.

---

## VERIFIED TRUE — the door's own drives
**93 is right**, and every figure in the sheet's paragraph is exact (190 markers · 4 inside inline code · 186 → **93** spans · 88 same-line + 5 wrapping · 37 lines), **and the maker's explanation of the 91 is correct and reproduced**. **`floor 16` → `floor 12`: correct.** **`52/52` was TRUE when written: correct**, independently derived by AST on the day. **The class check red-first:** replant → the module imports, anchors hold, and `turn_contradictions` raises on every case; neutered → 179 cases, zero contradictions; **the sweep is the only thing in the tree that sees it.** Harvest **11 pairs, all real**, `unreadable = []`, rule 1's loop variable correctly resolved.
**Every H1 band, through `H.turn_contradictions` and never a copy:** three holes RED with *"Plain words only"* and **not** *"telephone"*; four counterexamples silent, contract-accepted, passing whole, digits **8·8·9·8 exact**; every lawful name, U8's own three examples, the golden's group, twelve scripts — silent. **Language census derived: en 158 · es 13 · zh-Hans 3 · ar 3 · ko 1 · vi 1 = 179, EXACT.**
**The `Ⅱ` family swept exhaustively: `Nl` 236/236 · `No` 915/915 · `So` 7,376/7,376 red; CJK ideographic numerals 0 red — 8,527 letterless code points, ~30× the single specimen disclosed.** Substance holds; extent was understated. **The residue is exact** and every realistic composite is silent.
**15 anchors, `_the_anchors_still_hold() == []`, every one occurring exactly once (3+5+3+1+1+1+1); the 14→15 correction landed in exactly three places.** `test_corpus` **53** by AST, 43 → 53, **none removed, no duplicates, no parametrize, no skips**; fictional_register 6 · pii 14 · tranche_stop_law 42 · understand 35 · prompts 42 · suite_integrity 6. **Eleven field-tallies multiset-identical to the claim; total contradictions 0 across all 180.**
**Hygiene: 220 of 220 sha256 comparisons IDENTICAL**, including all five §22 sealed paths, 123 migrations, 9 crucible files and 75 landed records. **Sheet: ⌁ 20·20 · ⚑ 0·0 · mark bodies sha256-identical · 15 blanks, identical set, none filled · zero mark glyphs on any `+`/`-` line.** Footprint exactly three by mtime, with lane attribution read from content.

---

## THE FOUR ANSWERS

**1 · 33 / 91 / 93 — and should a sheet publish it?** *"**93 is right for today's page; 91 was right for the page it was written on, by the method it was written with; 33 was never derived by anyone.** All three are true of their own page and method — which is precisely the trouble."*
**"NO. A sheet should not publish it."** *"The founder was asked to judge the device's SIZE — and size is a property the next strike falsifies, which makes it a promise the sheet cannot keep for the length of one edit. The chain has now produced FOUR published values in one night, and the sheet's cure was to publish **SEVEN numbers where it had published two**. That is not an end to the chain; it is the chain with a wider face."* The honest form is the sentence the paragraph already contains and buries: ***"the last committed version of this page carries `~~` zero times, and every struck span on it is uncommitted work you have not read."***
**And the deeper ruling, which corrects the orchestrator:** *"Of `50/50`, `seven witnesses`, `52/52` and `33` — **exactly ONE is provably stale-not-false, and ZERO are provably false at publication.** The other three sit in a bucket this campaign has not named: **undetermined**… `33` was TRANSCRIBED, NEVER DERIVED — so it was never true or false to its author, which is worse than either. **Staleness and falsity are properties of a number; CHECKABILITY is a property of whether anyone derived it. That is the campaign's real subject, one turn deeper.**"*

**2 · Is the name-scoped sweep sufficient?** *"Neither — and the question as posed cannot be answered correctly, which is itself the finding."* See H1.

**3 · Is `str.isalpha()` lawful, and is the residue acceptable?** **Lawful — yes**, on the hardest attack available: 8,527 letterless code points swept and not one plausible category of people in plain words among them; every realistic composite silent on one ordinary character; and **the direction of error runs the safe way, because this guard refuses a CASE AUTHOR, not a model.** **The residue is acceptable, and the honesty is worth more than the coverage would have been** — *"a guard that reds a lawful case is worse than one that misses an unlawful one, because a corpus is authored by hand and a false red gets argued away."* **One thing named against it:** `'5550142'` reds with *"carries no word in it at all"* while `'call 5550142'` is silent — **the refusal message teaches its own bypass.** Harmless against a build hand, not against an adversary; the comment should say which reader it assumes. **What is NOT lawful is leaving the extension unpinned (M2).**

**4 · Where does this round break?** ***"In the account the guard gives of itself."*** *"The prose holds — every measurable appositive I drove is exact. The predicate holds — clean through every band, every script, every hole, and 8,527 letterless code points. The field names hold — eleven of eleven, red-first driven. **It breaks in the DISCLOSURE**: 'an unresolvable argument is a failure, not a skip' is false of the call shape; 'both the harvest and the escape-check are scoped to the function named turn_contradictions' is false of the harvest; 'the door's 29 does not reproduce' is false by the maker's own method. **Three claims, none decorative, none in the sheet or the comments — all in the round's self-accounting.** A disclosure is the single thing a reader will not re-derive: **it is OFFERED as the part you don't have to check.** The round-two door said the disease had moved back into the argument. **It has moved into the META-ARGUMENT — the maker's testimony about its own reach — and it arrived wearing the round's best virtue.** The maker built the escape-check unprompted, named its hole unprompted, and asked to be judged on it. Every one of those acts was right. **The testimony was wrong three times, and it was wrong in the direction that looks most like honesty: understating its own guard, over-reporting another party's error, and naming the least likely of eight doors as though it were the door.**"*

---

## DISPOSITION (the orchestrator's)

**F1 is cured before anything lands**, and the cure is not a wider call-shape match: **a syntactic sweep cannot make a semantic guarantee, so the guard must fail LOUD on any call it cannot fully resolve** — the property its docstring already claims — and the hand-typed `assertEqual(11, …)` must go, because the sweep's own doctrine convicts it.

**M1 IS OWED BACK TO THE PARTY IT CONVICTED.** The correction of `29` was wrong, and it was the one correction aimed at an orchestrator and a prior door — the position where nobody re-derives. It is retracted in the lane's own dated-strike form.

**M2 pins the Unicode version** or names it as a second author the map cannot hold.

**The struck-span figures are struck from the sheet and replaced by the sentence the door named**, which is true on every future page and needs no number.

**AND THE DOOR'S CLOSING IS ADOPTED AS A STANDING LAW OF THIS CAMPAIGN:** *a disclosure is the part a reader will not re-derive.* **Every door brief from here charges the maker's own self-accounting FIRST — quoted, clause by clause — before its code.** Six rounds broke in the prose, the predicate and a field name; the seventh broke in its testimony, and it did so **in the direction that looks most like honesty.**
