# DOOR RECORD — THE CENSUS TOOTH, CURE ROUND TWO (2026-08-30, REFUSE)

**The artifact:** `crucible/check_census.py`, sha256 `61f24dfa8f3af765…`, 2140 lines.
**The discipline:** maker ≠ checker; read-only, no Docker, no DB, scratch under `/tmp`.

**SUPERSESSION:** this record grades the round answering
`door-the-census-tooth-cure-2026-08-30.md`; that record's reproduction block
describes the build it REFUSED and stays as written.

---

## THE VERDICT

**REFUSE.** *"Four fatal. Three of the four are silent-wrongness in the graded (RED) half — the class this file's own law rules fatal — and one of those was **introduced by this round's F25 cure**. The first charge is worse than stated: the tool's self-RED is not static at 2, it climbed to **3 during this audit**, from a second lane, in a second class."*

### FATAL

**F26 · ONE UNPAIRED `~~` DELETES LIVE TEXT AND RESURRECTS STRUCK TEXT — and it is firing on the tool's own file right now.**
`struck_spans()` closes on any marker whose preceding char is non-whitespace whenever the stack is non-empty, with no parity or validity check. **The idiom `` `~~` `` — a backticked marker, which is how you WRITE ABOUT strikethrough — is flanked by backticks on both sides, so it is always an unpaired opener, and the next real strike's opener closes it.**
```
We write the `~~` marker to retire a line.
CENSUS `files ref=worktree` = 13
The retired form was `~~old~~`, kept for the record.
```
→ *"We write the `old~~`, kept for the record."* — **the false census is gone. No finding. Exit 0.** The mirror is the same mechanism: with a lone `` `~~` `` above it, a fully struck census **survives the cut and grades live** — *"retired words read as current"*, the one direction the docstring says this reading must never fail in.
**Live in the artifact:** **1299 characters of its own docstring deleted across 21 spans**, including one of **357** and one of **321** — *the 321 is the paragraph that states the rule* — and a 194-char span that eats the file's own worked example. Its own `CENSUS_TRY` count drops 71 → 70 across the cut. **Six indexed files carry odd marker parity**, including `sheets/TRANCHE_2_REVIEW_SHEET.md` (183 markers).
The docstring states, verbatim: *"one unmatched `~~` can neither eat a file nor poison the pairing of every later strike in it; an opener that never closes deletes nothing at all."* **Both halves are false.** *"This is not the previous door's withdrawn finding — that was an uncapped lazy-regex artefact. This is the STACK, i.e. the F25 cure itself: a lazy regex would have matched `~~old~~` correctly and ignored the stray. **The cure for the nest opened a wider leak in the direction it was built to protect.**"* The self-test cannot catch it — every fixture it writes has even parity.

**F27 · `_declared` silently discards every un-backticked list token, so an OVER-declared set grades OK.** On the real repo, three files declared, one derives → **OK**. `_declared('[a.py, b.py]')` returns `(0, [])`, indistinguishable from a legitimate `= []`; `CENSUS_MALFORMED` cannot fire because the form parses. **And the verdict again turns on NOTATION — write the same claim `= 3` and it reds.** F17's own asymmetry, one notch over.

**F28 · `run_spec` swallows unknown and mistyped keys; every deriver silently falls back to a default.**
`files reff=HEAD` → the **worktree** (26) where `ref=HEAD` is 19 · `grep … untit=files` → **75 matching LINES** where `unit=files` is 15 · `nott="*x*"` → the exclusion silently dropped. And the fatal shape, on a scratch repo with 16 files at HEAD and a clean worktree:
```
CENSUS `files ref=HEAD`  = 0  →  CENSUS_FALSE   declares 0, derives 16
CENSUS `files reff=HEAD` = 0  →  OK             0 = 0
```
***That is F2 verbatim — "derived the EMPTY SET in silence and graded `= 0` as true" — resurrected in the argument parser after being cured in the deriver.*** The file refuses six distinct ambiguities inside `_derive_set` and accepts arbitrary garbage in its own spec parser.

**F29 · `{*A, 'b'}` counts the splice as ONE member. `**` refuses; `*` does not.** `_ACTS = {*_BASE, 'reject', 'withdraw_from_approved'}` → **3**, truth **5**, so the true `= 5` reds and the false `= 3` grades OK. F6's exact species, in the same function, in the deriver pointed at `_ACTS`. Zero live instances — *a property of today's files, not of the tool, which is the file's own standard.*

### HIGH
**F30** `derive_files` derives `[]` in silence when a glob matches nothing, and `= 0` grades OK — while `derive_grep` refuses in the identical situation with a paragraph about its own narrowing. F2's species in the sibling branch. · **F31** a directory or nonexistent path as an argument is a **clean bill**: `check_census.py packages/spine/` prints `RED 0 AMBER 0 · 1 of 598 · declared 0 of 0` and **exits 0**. · **F32 · THE FIRST CHARGE, AND IT IS WORSE THAN POSED: THE SELF-RED IS CLIMBING.** 2 at 10:22; **3 at 10:36**, the third from the **guard layer's** record — a lane with no interest in this tool — in a different class, because `CENSUS_TRY` fires on **the English word "CENSUS" followed by a backtick**. *"The failure is not 'a door reproduced census syntax' — it is 'anyone wrote the word census before a backticked identifier.'"* · **F33** the supersession is incomplete, and **the missed sentence is the one that predicted F32**: the comment documenting `CENSUS_TRY` still says that form *"occurs ZERO times outside this file, so the class costs nothing today and cannot be silent tomorrow."* It costs three REDs and the whole exit code. · **F34** the maker said `npx vitest run` *"would not start in its sandbox"*; **it starts and completes here in 23.5s, run twice, both 10 files / 255 tests.** The FILE half reproduces exactly through the tool's own deriver. 255 vs 253 is genuine live drift (the guard lane took `a11y.test.tsx` from 9 `it(` to 10). *"One failed invocation was generalised into a property of the tool's reach, in the bullet whose subject is exactly that distinction."*

### MEDIUM
**F35** a file with no sentence terminator lets ONE census silence the entire file — 20 undeclared claims + 1 census → **1 finding**; the same text with full stops → **19**. **26 of 598 indexed files flatten to a single sentence today.** An *unbounded* scope, strictly worse than the 600-character window F15 removed. · **F36** `_CNT`'s leading boundary excludes only `[\w-]`, so `§22 files` → 22, `3.5 files` → 5, `p.14 files` → 14. Zero live instances (all 291 FOOTPRINT and 61 SITES leading boundaries checked) — **but 4 of the 30 hits the dropped `paths` noun would have added were exactly this artefact.** · **F37** the docstring's own glob example is wrong for a top-level suite: `not="*/tests/*"` drops nothing on a repo whose `tests/` is at the root.

### LOW
`.git`-as-a-**file** (linked worktree / submodule pointer) is indexed and swept · the subtracted set carries **2** undeclared hits, not the stated *"ZERO countable claims"* (zero censuses is exact) · `= [\`a\`] + 3` silently grades only the list · `index_note` names every narrowing and not the `core.excludesFile` **widening** in force.

---

## VERIFIED TRUE
`--self-test` **94 ALL PASS** · sweep exits 1 in all four modes; `--loose` the identity; `--declared-only` prints the full denominator. **F17 re-driven, matrix exact**, plus four fresh attacks — a token seating zero paths, a duplicated token, cross-seating tokens, and three ambiguous tokens over three paths (the ambiguity check correctly precedes the count check). **10 duplicate basenames over 40 files — exact.** **F18 re-driven**: worktree **24 members, zero trailing slashes**, identical to `git status -uall`; `ref=HEAD` and the range both 19, member-for-member.
**On the `core.excludesFile` pin — it is RIGHT and correctly shared.** Under a hostile global ignore (injected via env, nothing on disk touched), unpinned the footprint collapses **24 → 17** and the subtraction removes **8 more paths from the index including `check_census.py` itself and every door record** — *"the tool would silently stop sweeping the files under audit."* Pinning widens only toward *sweep more, hide less*.
**F19: the direction is right and it is the strongest decision in the file.** Five hostile roots driven — a root inside a repo (→ `None`, fallback, **disclosed**), a `.git` **file** in a real linked worktree, **git absent from PATH (index still 599, `.env` still out, a `files` census refuses loudly)**, a corrupt pointer, a symlinked root. *"A git-DEFINED index would have returned zero indexed files and swept nothing, in silence — F2 one level up."* **`.env`: 1195 opens, ZERO of any path named `.env`.**
**The widening deltas all re-derived independently**; the trailing guard kills exactly the two claimed; **zero narrow-class hits lost**; SITES **61 / 38 files / 8 digits exact**; longest real struck span **763** exact. **Strike removal takes exactly TWO and adds none — the maker's self-report is exactly right and honest, not a defect.** `'\x08' not in __doc__`; compiles and imports clean under full `-W error`.
**Hygiene:** `check_cites.py` sha unchanged, ledger **RED 0 · AMBER 123 · files 6 · banners 148 — all four exact** · `check_pins` all ✓, §22 seal recomputing to its in-force value · `AGENTS.md`, `3_Engineering.md`, six BOOKs, `prompts.py`, **123 migrations**, 32 of 33 `sheets/` clean · **zero modified landed records.** One boundary crossing named: `fix_plan.md`'s 52-line pure append about this tool — orchestrator ledger narrative, and the only one.
**A finding the door WITHDREW:** its first pass reported 158 findings in the subtracted set; *"that was my own harness bypassing the binary sniff and reading `.pyc` as text. Withdrawn."*

---

## THE FOUR ANSWERS

**1 · HOW SHOULD THIS TOOL BE QUOTABLE? Two parts, because it is two problems and only one is policy.**
**Part A is a plain bug.** `CENSUS_TRY` fires on the English word plus a backtick; the declared form's first token is always a deriver name and the form always carries `=`. Narrowing it, driven tree-wide: **7 MALFORMED → 4, all four inside `check_census.py` itself (which the sweep excludes) — the guard layer's false RED gone, and zero genuine attempts lost.** *"This is not the tool deciding a census is an illustration — it is the tool declining to read English as machinery."*
**Part B is the policy, and the right form is a per-FILE count, not a per-census escape:** `CENSUS-QUOTED: 2`, written once near the top; equal → all are reproductions, reported and counted, never dropped; unequal → RED with both numbers. ***"The exemption is itself a census the tool derives. You cannot smuggle a live census in behind it, because the moment you add one the count is wrong and the file reds. That is the file's own law applied to its own escape hatch — measured, not remembered."*** It must not be per-census, must not suppress the AMBER classes, must not default, and **must not be inferred from a fence, an extension, a path, or git-tracked-ness — "both are the tool deciding, and both are trivially wrong in one direction."**
**The case that breaks its own choice, named by the door:** **retroactivity.** The three records reddening the tree must each gain the line, and adding a line to a sealed record *is* an edit to a persisted verdict. It costs nothing today — all three are untracked. **But the first time a LANDED record needs the exemption, "never edit a landed record" and "never red forever" collide head-on and one has to give.** Second break: `fix_plan.md` is appended by every lane, so a quoted census there becomes a shared mutable integer three lanes fight over.
Both alternatives rejected with reasons: *records written differently* destroys evidence, does not scale from syntax to **vocabulary**, and cannot be retroactive; *exit 1 is correct* fails on the measured trajectory **0 → 2 → 3 in two hours from two lanes**, and *"a door record is evidence, not assertion; grading it is a category error."*

**2 · DID THE WIDENING COST PRECISION? No — measured on the WHOLE class.** Seed `20260830904`, **30 of 291: 30 genuine, 0 false** (13 pre-existing, 17 added). And it is **provably purely additive** — the narrow class diffed against the current one on (file, line, token), **zero narrow hits lost**. Five independent samples now agree. `sites`-without-`call`: **20 of 61, 20 genuine, 0 false**; the trailing guard is structural, not a fit to two examples. **And dropping `paths` was right, proven harder than the maker's sample of four: all 30 hits judged — 10 genuine, 20 false, 33% precision** — and narrowing it *"means a hand-written allowlist of adjectives — a remembered census inside the tool, the exact crime `SKIP_DIRS` was convicted of. Drop was the only lawful move."*

**3 · IS THE RATCHET SOUND? NO.** *"**The baseline is derived. The threshold is declared. The threshold is the census, and it is the worst kind — unwritten, unauthored, undated.**"* It gates not on the number but on the ungrounded judgment that HEAD's count is acceptable — *"grandfathered by fiat… less auditable than `SKIP_DIRS` ever was"*, and **it decays by design: every landed commit silently re-baselines.** Built and measured: **cost +97%** · **it reds right now at delta +54, of which 45 sits in seven door records written by three lanes that did not exist at HEAD** — *"each lane's exit code becomes a function of every other lane's prose"* · a deletion buys credit, indistinguishable from good hygiene · **"it taxes documentation specifically"** · and it cannot run where there is no git, the same trap the file already refused once. **Gate on the RED count; let AMBER stay a printed floor.**

**4 · WHAT DID THIS ROUND MISS?** *"Four fatals, and the shape of the miss is consistent: **every one is a cured defect resurrected one layer away from where it was cured.**"* F26 the F25 cure created · F28 and F30 are F2's silent zero reachable through the parser and an empty glob · F27 is F17's asymmetry in the dropped-token direction · F29 is F6's splice for `*` · F33 the supersession done at one site and missed at the one that predicted F32. ***"The method that found them was not more sampling. It was DRIVING THE INPUT SURFACES RATHER THAN THE LOGIC — what a mistyped key does, what an odd marker count does, what a missing backtick does, what a path that isn't a file does. This round drove its derivers hard and its parsers not at all."***

---

## DISPOSITION (the orchestrator's)

**The ratchet is withdrawn. It was the orchestrator's proposal, the door built it rather than argued it, and it is wrong for six measured reasons — the sharpest being that it would tax the exact discipline this campaign runs on.** Gate on RED.

**The quoting cure is taken in the door's own two-part form**, Part A first because it is a bug and not a policy. **The retroactivity collision is NAMED AND OWED, not decided by a hand** — it costs nothing while the three records are untracked, and the day a landed record needs the line it is the founder's law that has to move, not a maker's convenience.

**And the door's closing is adopted as the standing charge for the next round in every lane:** *drive the input surfaces, not the logic.* Three rounds have now hardened derivers, predicates and subjects while leaving parsers, spec keys, marker parity and argument paths untouched — **and every fatal found tonight was a cured defect standing one layer away from its cure.**
