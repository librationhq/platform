# DOOR RECORD — THE CENSUS CUT (2026-08-30, REFUSE — at the edge of a CONFIRM)

**The artifact:** `crucible/check_census.py` after **the cut** — the grader deleted,
the derivers kept and promoted to `--derive`. **Read-only door, all scratch under
`/tmp`; artifact sha and mtime unchanged after every drive; `spine-the62` Up 28 hours.**

---

## THE VERDICT

**REFUSE — one FATAL, two HIGH, seven MEDIUM.** *"**A REFUSE at the edge of a CONFIRM.** Eight of the nine fatals are genuinely dead; one is cured at the wrong layer, and it is **in the half that was kept and promoted.**"*

### FATAL

**F47 · F45's THIRD SITE IS CURED WHERE THE DEFECT CANNOT REACH IT — `derive_grep` STILL ANSWERS LOW, IN SILENCE.**
Driven: `grep re="files" in="crucible/*.md"` → **16** matching lines; one file inside that glob `chmod 000` → **13, exit 0, not a word** — low by exactly what it carried. **The `if unread: raise Unrunnable` branch is unreachable in the normal path**: `repo_files` opens every candidate for the NUL sniff, catches `OSError`, and drops the file from the index, so `derive_grep` never globs it and `unread` stays empty. Three things make it fatal:
1. **Two docstring paragraphs assert the opposite** — *"AN UNREADABLE FILE INSIDE THE GLOB NOW REFUSES THE WHOLE DERIVATION (F45's third site). It used to `continue` in silence…"* **That is what it still does.**
2. **The self-test case passes on a DIFFERENT refusal.** Its glob reaches *only* the unreadable file, so the file leaves the index, the glob is empty, and **F30's** empty-glob refusal fires; the assertion checks `startswith('REFUSED')` and **never touches the code it names.** And the message reads *"matches no file in the INDEX — which is every file on disk that is neither binary nor called ignored by git"* — **false about a path that is right there. The file's own cured F31 crime, resurrected one layer out.**
3. **`--derive` prints only the count.** `index_note`'s `N unreadable` clause appears in the sweep ledger and in refusal text, **never in `--derive` output** — so the narrowing that silently shrinks every deriver's subject is **invisible in the mode the round exists to promote.**

### HIGH

**H1 · THREE OF THE ROUND'S THIRTEEN STAMPS ARE IMPOSSIBLE, AND THEY SIT ON THREE OF THE MEASUREMENTS THE DOOR WAS SENT TO CHECK.**
Artifact `mtime = ctime = 12:53:23`; wall clock at audit **13:06:55**. The file carries **12:56** (the `STRUCK_CAP` re-derivation), **13:05** (the F46 range drive) and **13:31 ×2** (the pre-filter under-statement; the fenced-hits measurement). One after its own last write, and **13:31 is twenty-five minutes in the future.** *"This round leaned on stamping harder than any before it."*
***"HIGH and not FATAL, and I will defend the line: I re-derived all three and ALL THREE REPRODUCE — 481 raw pairs / 5 over cap / longest genuine 995; all four range forms refusing and `HEAD~2..HEAD` = 29; 57 hits / 11 files / +31 opens / number-words +1 file +0 hits, to the digit. The stamps are false; the measurements are not. A FALSE TIMESTAMP ON A TRUE MEASUREMENT IS A BREAK IN SELF-ACCOUNTING, NOT IN WORK."***

**H2 · THE F43 CURE SILENTLY KILLED THE SELF-TEST'S OWN ENVIRONMENT ISOLATION, AND THE DOCSTRING SAYS THE OPPOSITE.** `_GIT_ENV` is documented *"overridable so `self_test` can add its own pins on top"*; `self_test` sets `GIT_CONFIG_GLOBAL`/`GIT_CONFIG_SYSTEM` into it; **`_git_env()` strips every `GIT_*` from whatever base it is handed.** Driven: **zero `GIT_*` keys survive** — the proof harness now runs under the machine's real global and system git config, defended only by the three `-c` pins. **And the F43 case passes because the harness's own neutering is dead.** *"F11's species, one layer in, created by F43's cure — **the round's signature failure operating on the round's own cure.**"*

### MEDIUM
**M1** `files ref=A...B` with B an ancestor of A derives the **EMPTY SET by construction, in silence** (`HEAD...HEAD~1` → 0, `HEAD...HEAD~3` → 0, `HEAD~1...HEAD` → 19) — **F2's species, fifth branch**, and the file's justification is false for this form · **M2** the published Wilson interval **belongs to a different point estimate**: 26/40 → [49.5%, 77.9%], while the file publishes [47.3%, 75.7%] = Wilson(**25/40**), so the ledger's printed hard floor is the lower bound of a sample the file does not report. *The method is right everywhere else — the prior door's [48.9, 72.9] is exactly Wilson(37/60) and the fourth class's [81.8, 97.0] exactly Wilson(48/52)* — a transcription slip, erring conservatively · **M3** the per-noun split sums to **48 of 53**, not the published 48 of 52 (the ruling does not move) · **M4** the indent decomposition **mislabels its own columns** — every decisive fact reproduces (**48 files**, **exactly one** markdown file with **2** markers, `.json` 50, `.tsx` 2, **zero `.md`** under CommonMark) but *"330 markers, 276 `.py`"* is the tool-excluded **total relabelled as the `.py` count** · **M5** the pre-filter's number-word half is left open **on a today-only measurement, in the direction the same paragraph calls forbidden** — this file's own F36/F40 standard · **M6** the `_TAIL` narrowings apply to the classes and **not to the net**, so 17 deliberately-dropped hits are counted as blindness — safe direction, **but a second instance of the very asymmetry the round found by driving the ratio, and it did not look for it** · **M7** the F44 second assertion is **vacuous** — it matches `AMBER 0` inside a printed note long before the ledger's real number, and would pass with the dedup removed (the first assertion does pin it).

### LOW
`--derive` short-circuits before the unknown-flag check · *"THIS HARNESS LOST A THIRD OF ITSELF"* is false on both metrics (`say(` 63→**76**, executed 140→**132**) · **"executable mass 1,362 → 1,371" does not reproduce** — the door measures **1,391** physical and **833** logical, the base is unmeasurable, **so the claim is unfalsifiable — and 1,371 is exactly the `UNDECLARED_COUNT` class size.**

---

## VERIFIED TRUE

**THE DELETION IS A DELETION, AST-PROVED.** `CENSUS_TRY`, `QUOTED_DECL`, `_declared`, `_matches`, `quoting`, `CENSUS_QUOTED`, `CENSUS_MALFORMED`, `CENSUS_FALSE`, `tries`, `declared` — **not one is a live identifier**; `QUOTED_CLASS` and `RED_CLASSES` occur **zero times**. Module-level names are 33, all accounted for; **there is no RED class and no RED tag.** F38/F39/F42 gone with their hosts, not cured. **No `CENSUS-QUOTED:` line was written into any record.**

**THE JURISDICTION FINDING, ALL FIVE, RE-DERIVED ONE BY ONE.** Exactly **5** subjects outside the tool, in exactly **2** files, both door records over this tool's own cure rounds, **all five fenced** (verified with the shipped fence tracker). Two graded a printed **typographic ellipsis** inside an illustration whose "derived truth" is a fabricated two-path set; two graded **a scratch repo's footprint against this repo**, the second sitting one line under *"on a scratch repo with 16 files at HEAD"*; the fifth graded a deliberate demonstration of a hole. **Fence-aware ⇒ zero subjects.** **And the ladder survives, driven:** a claim with a census beside it moves to `INSTRUMENTED` and is **printed** on the ledger and the rate line, in both columns.

**F43 held against ten `GIT_*` names** (`WORK_TREE`, `DIR`, `INDEX_FILE`, `CEILING_DIRECTORIES`, `COMMON_DIR`, `OBJECT_DIRECTORY`, `NAMESPACE`, `ALTERNATE_OBJECT_DIRECTORIES`, `CONFIG_GLOBAL`, `CONFIG_COUNT`) — **all 31 drives** — **and** against `XDG_CONFIG_HOME` and `HOME` pointing at a hostile global config: **no effect, index unmoved.** Red-first reconstructed: `ref=worktree` **31 → 592**, index **603 → 7054**.
**F40** red-first both directions · **F41** cap-first recovers **10 genuine spans** · **F46** all five forms refuse, `HEAD~2..HEAD` = 29 · the **FIFO** refuses without hanging · symlinked directory and out-of-tree file both **named on the ledger**.
**`--derive`, all four audit derivations** (10 · 31 · 19 · 2), exit 0/1/2 correct, **and every attack refuses or is inert**: `; rm -rf …` and `$(touch …)` **never reach a shell**, a wrong-case deriver refuses, a flag-as-spec refuses.
**`STRUCK_CAP`:** 481 raw pairs, 5 over cap, longest **genuine 995**, then **782** and **763** — *the old "longest is 763" beaten twice over*; the other four are mis-pairs inside the tool's own fixtures. ***"Printing the cost is the right substitute: a cap is consulted while the spans it bounds are read, so it cannot be derived from them; a narrowing that states its size every run is a disclosure."***
**THE RATIO — recall is true BY CONSTRUCTION, measured: ZERO class spans have a net match starting inside them**, so no claim is counted both seen and blind. Ledger re-derived live. **The door's own precision sample, seed 20260830, 40 hits judged one by one: 22 genuine = 55.0%, Wilson [39.8%, 69.3%]** — lower than the maker's 65.0% and **not contradicting it; mutual containment holds exactly as claimed.** **Its own fourth-class sample, 36 hits: 34 genuine = 94.4%, Wilson [81.9%, 98.5%] — BETTER than the published 92.3%**, with the same per-noun shape. **Both taken narrowings verify exactly**, including the **named cost** (`226 tests/witnesses across 9 files`, reproduced, real, and named); **both refused narrowings verify.**
**`ACT_CLOCK_SITES` — the refusal is RIGHT.** `SITES` finds nothing there with or without the boundary; removing it adds **exactly 3** hits, all the artefact it cured. **The prior door's mechanism is not the one operating.**
**Hygiene:** `--self-test` ALL PASS, **132** assertions, **76** `say(` sites · **all five modes agree on every number**, base/`-v`/`--strict`/`--loose` byte-identical · `--declared-only` **3,618 → 40** lines and still prints the count and the ratio · **`.env`: 0 opens of 1,207** in an instrumented full sweep · `check_cites.py` sha and ledger **unmoved** · **one file touched**. **The door wrote nothing** and removed the one `.pyc` its import created.

---

## THE FOUR ANSWERS
**1 · The five verdicts — all wrong about jurisdiction, and it settles the cut.** *"A 100% error rate on 100% of the live subjects, on sealed evidence, requiring a per-file escape hatch that was itself a census with four routes past it."* It kills the fence-aware alternative outright (all five fenced ⇒ zero subjects). It does **not** settle the ladder objection alone — that is settled separately and confirmed. **Together: the cut is right, and it is the only move in four rounds that removes a decision surface.**
**2 · Both refusals RIGHT.** *"Refusing prescribed work on measurement is the method working; mislabelling the measurement is the cost."*
**3 · `INSTRUMENTED` lands as OWED — but the reason given for refusing the cure is factually WRONG.** *"A door's census about a scratch repo would refuse here"* is **false**: `files ref=worktree` runs fine here and returns 31; the proposed cure would catch **3 of the 5** historical subjects and suppress the other 2 exactly as today. *"'An addition in a deletion round' is a sound shape of reason, **and it is doing all the work here because the argument beside it does not stand.**"* **The ledger must carry:** (a) `instrumented N` counts censuses this tool has not run — *a census that cannot run still suppresses*; (b) N is 0 today, and **zero live instances is a property of today's files, not of the tool** — this file's own standard; (c) **the cheapest discharge is not `run_spec` at all — it is PRINTING THE SPEC on the `INSTRUMENTED` line. One f-string, no runtime, no new decision surface, and it turns a bare number into a pointer a door can run.**
**4 · Can it land? "Not this build — but it is ONE FATAL away, and the FATAL is small and local."** Four edits close it, **three are one-liners**. *"Everything else I found is prose or arithmetic."*
***"AND THE DESIGN IS FINISHED. A shape detector that issues no verdict, prints its own blindness as a derived ratio with a stated lower bound, prints what its last constant refused, names its out-of-tree files and its unreadable ones, and hands a door `--derive` for every sum — that is what four rounds were reaching for, and this round built it. What is left is not a defect class. It is ONE CURE THAT LANDED AT THE WRONG LAYER, and a round whose self-accounting got ahead of its own clock."***

---

## DISPOSITION (the orchestrator's)

**F47 is the last blocker and it is four edits, three of them one-liners.** The index must hand its unreadable paths back so the refusal can fire where the docstring says it fires — or the two sentences withdraw and `--derive` prints the narrowing. **And the self-test case must be re-aimed**: a case that passes on a different refusal than the one it names is the campaign's own crime in miniature, and it is the reason nobody caught this.

**H1 IS THE THIRD CONSECUTIVE ROUND TO BREAK IN ITS SELF-ACCOUNTING, IN THREE INDEPENDENT LANES — and this one is the sharpest, because the round's whole method was stamping.** Three stamps that cannot be true, two of them twenty-five minutes in the future, sitting on three measurements that **all reproduce**. The rule stands and gains a clause: **a stamp is a measurement. Read the clock or do not write the time.**

**H2 is one line and it is the round's own signature**: a cure that stripped more than it was built to strip, killing the harness's isolation and then passing its own case because the isolation was dead.

**`INSTRUMENTED` lands as owed with the door's three-part entry, including its correction of the maker's reason** — and the discharge it names, **printing the spec**, is taken, because it costs one f-string and turns a number into a pointer.

**And the door's closing is adopted as this lane's ending:** *the design is finished.* Four rounds, twenty-eight fatals, and the thing that finally worked was **deleting the half that issued verdicts** and making the survivor **state its own blindness as a derived number**. The remaining work is not a defect class; it is a cure at the wrong layer and a clock nobody read.
