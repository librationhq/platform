# MICRO-DOOR — THE CORPUS CURE, ROUND FOUR (2026-08-30, REFUSE on one fatal)

**The artifact:** the round answering `microdoor-the-corpus-cure-three-2026-08-30.md`.
**Read-only door, `SPINE_TEST_WORKER=57`, DB suites strictly serial, all scratch
under `/tmp`; wrote nothing to the repo. `spine-the62` Up 27h → Up 28h, untouched.**

---

## THE VERDICT

**REFUSE — on one fatal, and it is the same organ a third time.** *"**This is the strongest round this lane has produced and it fails on one finding.**"*

### FATAL

**F1 · THE ESCAPE-CHECK'S ENTRY CONDITION IS A SILENT SKIP. One character in the signature retires BOTH properties — including the literal check this round proved load-bearing — and `u5.duplicates` comes back a third time.**

The loop matches `ast.FunctionDef` **and** `node.name == "turn_contradictions"` **and** `node.args.args`, and **nothing asserts the loop ever matched anything.** Driven, one at a time, end to end:

| edit | sweep | driven |
|---|---|---|
| `def turn_contradictions(case: dict, /, *,` | **SILENT** | import clean · anchors `[]` · 179 cases clean · **0 callers need changing** |
| `def turn_contradictions(*, case: dict,` | **SILENT** | same |
| `async def turn_contradictions(case: dict, *,` | **SILENT** | same |
| *control* | RED | — |

With the `/` in place the door planted **the maker's own test's "case spelled directly" escape** — the one `test_corpus` asserts must RED: **sweep `[]`, anchors hold, 179 cases clean, zero callers changed, and rule 7 fires unconditionally on the lawful paired case.** *"That is F1 from the round-two door, restored byte for byte, **for the third time**, by the cure built to make it impossible."*

**Three things make it fatal rather than residual:**
1. ***"The kept literal check dies with it.*** The maker proved by deletion in both directions that neither check contains the other — I re-drove it and it is exactly right. **But in the code the literal check sits INSIDE the parameter loop, under a gate that has nothing to do with literals. The independence the maker proved is not the independence the code has. They share one door and fail together."***
2. **It fails the guard's own stated reader test.** The file says *"THE READER THIS GUARD ASSUMES IS A BUILD HAND, NOT AN ADVERSARY… against a hand that is simply refactoring, they are closed."* **Adding `/` to a signature IS a hand simply refactoring** — no frame introspection, no computed key, no caller change.
3. **The false sentence is three lines above the hole:** *"the parameter is read from the SIGNATURE and never typed here, so renaming it cannot quietly retire this check."* **Renaming cannot — driven, it REDs. Re-kinding retires it entirely**, and nothing in the tree guards the signature.

**The repair is ~8 lines and the door drove it:** match `FunctionDef|AsyncFunctionDef` **by name only**, take the parameter from `posonlyargs + args + kwonlyargs`, and append an `unreadable` finding when there is no parameter **or when no such function was found at all.** All three variants RED; clean source still `[]`; no false positive.

*"This is the round's own diagnosis, unhealed one level up. The door that opened this round ruled 'the guard's silence is indistinguishable from its success.' **The maker made every FAILURE of both properties loud, and left the ENTRY CONDITION silent.**"*

### MEDIUM
**M1 · Clause 5's count is false, and the shape of the error is the campaign's own subject.** *"Exactly THREE routes survive both checks"* — **there is a fourth, and it is categorically worse: the three are a rule EVADING a running guard; the fourth is the guard NOT RUNNING.** All three disclosed routes are real and the door planted and drove each. **What fails is the claim of completeness.**
***"The maker opened with 'every sentence about my own guard's reach names the drive that produced it. Nothing here is inferred.' THAT CLAIM IS ITSELF THE ONE THAT FAILS. 'Exactly three' was not a drive — NO DRIVE CAN PRODUCE AN EXHAUSTIVE NEGATIVE. It is an inference wearing a measurement's clothes, and it is the third consecutive round to break there: round six in a field name, round seven in its testimony, round eight in the one sentence of its testimony that quantifies what it could not see."***
**M2** declining to publish 91/36/3/29 was right, **but the correction is half-made — the reconstruction was reachable and they all hold.**
**LOW** two fuzz sizes in one file for two different predicates, both correct for their own subject · *"the 26 Han ideographic numerals"* is hand-enumerated, not derived — the checkability point again, benignly; **the door swept all 75 numeric-valued Han ideographs and every one is `Lo`, 0 red** · property 2's refusal names no FORK escape.

---

## VERIFIED TRUE — the door's own drives
**The sweep:** clean source → **11 pairs, `unreadable == []`**, enumerated and all real; `lru_cache` does not accumulate; wired at the door, raising on both anchor and field checks.
**The 20 routes — exact independent reproduction on the door's own battery: 11 SILENT→RED, 9 already red.** Exactly the maker's split. **A 21st of the door's own (module `__getattr__`) also reds**, and five further exotic attacks on property 1 — import-as, module-level import-as, walrus alias, class-attribute holder, **`exec()` of a rule from a string** — **all RED**, with no false positives on four lawful refactors.
**THE RECONCILIATION — SETTLED, AND THE MAKER'S ACCOUNT IS FAIR.** *"Two subjects, one word each: the DOOR measured **LOCATION** (a resolvable call in a helper, nested def, comprehension) — `OLDpairs=11`, **all three CAUGHT**; the MAKER measured **CALL SHAPE** (alias, `getattr`, dict-unpack) — `OLDpairs=10`, **exactly the 11→10 it described**, **SILENT**. Both true of different subjects."* And the corollary holds: **at 10 pairs the only thing catching those three was the hand-typed `assertEqual(11, …)`.**
**The regression it caught and did not ship — exact, both directions, six routes:** `locals()`, `sys._getframe`, and a stashed global all **SILENT with the literal deleted** and RED with the property deleted; the module-constant, `chr()`-computed and concatenated keys the mirror image. ***"Neither contains the other. This is genuinely good engineering discipline and it was measured, not assumed."***
**Unicode:** exhaustive sweep of all **1,114,112** code points — `Nl` **236** · `No` **915** · `So` **7,376** = **8,527**, exact; `〇` inside the 236; drift reds naming the Consortium and FORK. **Place words:** an independent census over all 179 cases finds **exactly four** digit-bearing matches, three in report text and `floor 12` in a NOTE reading *"a ratified U4 stratum (floor 12)"* — **true count three**, exactly the ids the maker names; **0 of 179** author the U8 field. **The AMBER report is byte-identical against a clean `git archive HEAD`** (sha `70e2253…` both sides): **122 + 1, RED 0, this round added zero.**
**7 rules · 15 anchors (5+3+3+1+1+1+1), each exactly once · 179 cases · 0 contradictions · 7/7 rules fire on a probe.** `test_corpus` **43 → 53, ten added, all turn-guard witnesses, none removed, no dupes, no parametrize, no skips**; **full spine suite `Ran 1896 tests`, zero skips.**
**The one failure in the 1896 is not this maker's** — `test_suite_integrity::test_every_DEFINED_test_is_actually_COLLECTED` on a **guard-layer** file edited **13:19:24, mid-run**; re-run after, 6 OK. ***"Worth naming: that failure was a test DEFINED BUT NEVER COLLECTED — a check whose silence and success are indistinguishable. THREE INSTANCES OF THAT DISEASE IN ONE NIGHT: the maker's waiter, that test, and my F1. The maker named the pattern twice and shipped it once."***
**Sheet hygiene:** ⌁ 20·20 · ⚑ 0·0 · mark bodies sha256-identical · 15 blanks unfilled · zero mark glyphs on a `+`/`-` line · **HEAD carries `~~` zero times, so the kept sentence is true.** **Footprint exactly three**, in a contiguous 11:55–12:09 window. **Dead citations: the door swept 137 distinct backticked names across 2,559 added lines — broader than the maker's 26 — ZERO dead.**
**The three deviations:** worker 94 — **no `-94` container survives; the other lane's seven-hour database is gone and unrecoverable.** *"Reported in the right form — the harm, not the recoverability. **The act was wrong; the disclosure was right.**"* The racing hazard is corroborated (strictly serial on 57 → zero conflicts across 1,896 tests). The dead citation caught and swept, verified under a broader sweep.

---

## THE FOUR ANSWERS
**1 · Six of seven clauses true, four exact to the digit. Clause 5 is false** — four routes, not three, and the fourth is open to *"a hand that is simply refactoring."*
**2 · Declining to publish was RIGHT — and they hold, all four.** Right because publishing an underived number is the `33` error the round itself ruled on, and because the round adopted the law that a size *"must be printed from the file at read time, never transcribed."* **But the reconstruction was reachable and the door made it:** 190 − 7 = **183 raw markers, ODD** ✓ · **91** spans ✓ · **36** lines ✓ · **3** wrapping ✓ · **29** complete same-line ✓ — ***"four for four, one method held fixed. So it is not two independent failures to reconstruct — it is ONE FAILURE AND ONE SUCCESS, and the record should say so."*** The maker was more cautious than its evidence required. **The disposition does not change: these belong in a door record, not on the sheet.**
**And one thing more than was owed: the false claim was NEVER ON THE SHEET.** HEAD carries it zero times; the only occurrence on disk is inside the retraction quoting itself. ***"The maker published a correction in a place the error never appeared. That is the generous direction, and it was unprompted."***
**The seven figures all hit on the reconstructed page** — 190 · 4 · 186 · 93 · 88 · 5 · 37 — and the maker's finding against itself confirmed: lines **carrying** a marker **37**, lines a span **touches** **40**, lines a span **starts** on **32**. *"Three definitions, three answers, one page."* **The current page reads 192 · 4 · 188 · 94 · 88 · 6 · 38 — striking the sentence moved the count by exactly one span, precisely as the paragraph claims.**
**3 · The fourth route is THE SIGNATURE ITSELF**, and **the residue does not survive its own stated assumption**: the disclosure's honesty rests on *"each surviving route needs deliberate frame introspection or a deliberately computed key."* True of the three. **False of the fourth, which needs a signature marker a build hand adds without thinking, in the one place a reviewer reads last. The three disclosed routes are honest about a guard that no longer runs.**
**4 · Not yet — and it is ONE FINDING WIDE**, about eight lines. *"Everything else I found is a limit, a residue, or a disclosure, and I say that plainly — the prose is exact, the predicate is clean, the field names hold eleven of eleven, the deletion proof is real, the retraction is right and generous, the hygiene is perfect, the footprint is three, the citations are clean, and the seven figures and the door's four all re-derive."* ***"That is not the same round repeating. But it is the same lesson repeating… Close the front door and say so, and I expect the next round has nothing left in it that changes the code."***

---

## DISPOSITION (the orchestrator's)

**F1 is the last blocker: eight lines, in the round's own idiom.** Match by name across both function kinds, take the parameter from all three arg lists, and **append an `unreadable` finding when the function is not found at all** — because the defect is not that a check failed, it is that **nothing asked whether the check ran.**

**M1's cure is a sentence, and the epistemics behind it are the campaign's:** *"exactly three"* comes out and is replaced by what a drive can support — **these three are driven open; an exhaustive negative is not a thing a drive can produce.** Three consecutive rounds have now broken in the one clause of their testimony that quantifies what the maker could not see.

**The 91/36/3/29 stay off the sheet and go into the record, where the door reconstructed them** — one failure and one success, not two failures, and the record says so.

**And the night's own pattern is named here because it appeared three times in three unrelated places:** a waiter whose exit code read failure while the artifact read OK · a test defined but never collected · and a guard whose entry condition could not fire. **The maker named that disease twice in its own report and shipped it once in its own code.** *A check whose silence and whose success are indistinguishable is this campaign's single most productive question, and it is still finding things at round eight.*
