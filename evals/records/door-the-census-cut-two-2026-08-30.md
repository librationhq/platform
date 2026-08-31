# DOOR RECORD — THE CENSUS TOOTH, FINAL CURE (2026-08-30, REFUSE on one fatal)

**The artifact:** `crucible/check_census.py` sha `874a8185…`, answering
`door-the-census-cut-2026-08-30.md`. **Read-only door, own worker, wrote nothing;
artifact sha and mtime identical before and after every drive; `spine-the62` Up 29h.**
**Every number stamped — the tree moved under this door three times while it measured.**

---

## THE VERDICT

**REFUSE — one FATAL, one MEDIUM, two LOW.** *"A refuse on **one new defect I was sent to hunt for and found**, not on the cures. **Every cure the maker claimed, I re-drove and every one holds.**"*

### FATAL

**F48 · THE FOURTH CURE THAT DOES NOT REACH WHERE IT WAS AIMED — AN UNREADABLE *DIRECTORY* IS F47 VERBATIM, ONE LEVEL OUT.**
`repo_files` calls `os.walk(root)` with **no `onerror`**, so Python's default discards `scandir`'s `PermissionError` and **an unreadable directory's contents never enter the loop the F47 cure guards.** Driven on the door's own fixture:

| | `grep re="files" in="*.md"` | ledger |
|---|---|---|
| dir readable | **2** | `unread 0 · files scanned 2 of 3` |
| dir `chmod 000` | **1, exit 0, not a word** | `unread 0 · files scanned 1 of 2` |
| **file** `chmod 000` (the cured case) | **REFUSES**, names it | — |

**Three guarantees break at once, and they are the same three F47 broke:** a deriver answers **LOW in silence, exit 0** · **`index_note` — *"the ONE sentence naming every narrowing in force"* — names nothing**, printing `unread 0` while a whole subtree is gone (**and `grep -niE "unreadable director|PermissionError|scandir|onerror"` over the file returns zero hits — the case is never mentioned**, while the symlinked-directory counter proves the maker *did* reason about directory-shaped narrowings and named that one) · and `in="lane/*.md"` refuses with **F30's sentence**, *"…neither binary, nor unreadable, nor called ignored by git"* — **false about a file sitting right there. The cured F31 crime, resurrected exactly where the maker resurrected it before.**
**FATAL and not HIGH:** no live instance today — *"and neither did F47, which this lane's predecessor graded FATAL on a fixture drive in the identical posture."* The file's own ledger prints the governing standard: ***"Zero of them today is a property of TODAY'S FILES, not of this tool."*** **Blast radius is strictly worse than F47's — a subtree, not a file — and directory permissions are the ordinary way permissions are administered.** The fix is **one argument to `os.walk` plus a case**, the same size F47 was.

### MEDIUM
**M8 · THE PARAGRAPH REWRITTEN TO CURE M3 CARRIES M3's OWN CRIME.** It names *"the four survivors"* — but **53 − 48 = 5**, and the per-noun split independently yields five misses. Four are named; **the `tests` false positive is neither counted nor enumerated.** *"A decomposition that does not sum to its own total — in the very sentence rewritten at 13:40 to fix a decomposition that did not sum to its own total — **and it under-states the disclosed cost, the direction this file names as forbidden.**"*

### LOW
The **86** is disclosed in a source comment and **never on the ledger** — the ratio line explains the net is `net minus class-seen` but never says the net omits `_TAIL` and is therefore ~0.8% high. *Same species as F47's third part — a narrowing invisible in the mode a door runs — one notch smaller.* · A file unreadable at index time but readable by glob time still refuses — **errs toward refusal, the file's stated preference everywhere else: a limit, not a defect.**

---

## VERIFIED TRUE — the three cures, re-driven red-first, each with a revert-failing case

**F47.** Post-cure **both** cases refuse with F45's sentence, including the glob reaching only the unreadable file. Reverting the seeding → **13, exit 0, silent**, and the alone-case falls to F30's text; the self-test then fails `"beside a readable one"` with **got=1** and `"alone in the glob"` with F30's text — exactly as claimed. **The ORDER is independently load-bearing:** keep the seeding but hoist the empty-glob check and only the alone-case fails. Control fails neither. `--derive` names the narrowings on **stderr with stdout flushed first**. Attacks: **broken symlink** caught and named; **readable at index, unreadable at glob** → the loop's own `except` fires and refuses.
**H2.** Pins survive, hostile `GIT_WORK_TREE` dies, the harness's global config reads **`(none — neutered)`**, **zero leaks** from the real `~/.gitconfig`. Reverting → the H2 assertion fails with **got=[]** and a third crashes `KeyError`, **while the F43 case still passes — confirming the prior door's finding that F43 was passing because the neutering was dead.**
**M1–M7, the LOWs, `INSTRUMENTED`.** M1 all three degenerate forms refuse while `HEAD~1...HEAD` = **19** and `HEAD~2..HEAD` = **29** still measure · **M2 exact** — Wilson(26/40) = **[49.5%, 77.9%]**, floor re-derived to **2.9×** · **M3 exact** — Wilson(48/53), 90.6%, the split sums 53, **no stale `52`/`92.3` anywhere** · **M4** decisive facts reproduce and the one markdown file is **named**; the `.py` column reads 238 vs a published 234 — **the column the file itself discloses as moving** · **M5 taken and STRUCTURAL** — the `_CNT` splice admits 0 more files and 0 more hits over 606, closing the hole **by construction rather than on a day's count** · **M7** with `dict.fromkeys` removed **all three** F44 cases fail, the second reading 103 vs 206 — *the maker's 94/188 doubling with today's numbers* · `--stict --derive` now **exit 2** · **"executable mass 1,362 → 1,371" has ZERO occurrences** — withdrawn, and the coincidence confirms: `UNDECLARED_COUNT` reads **1401** · **`INSTRUMENTED` all three parts**, with the spec on the line and a `--derive`-ready copy, and **the false scratch-repo reason withdrawn inside the file.**
**THE STAMPS.** **Every timestamp is ≤ 13:56 against mtime 13:59:32** — none in the file's own future, none post-dating its last write. **The three impossible ones are re-taken, not re-labelled, and the file says so at each site** (*"the stamp that stood here was three minutes…"*, *"twenty-five minutes in this file's own future"*). Ten inherited stamps all ≤ the previous artifact's last write.
**LEDGER AND HYGIENE.** `--self-test` **ALL PASS, 138 assertions, 82 `say` sites** · base/`-v`/`--loose` **byte-identical**, `--strict` differs in **one line**, `--declared-only` **41 lines** still printing count and ratio · `AMBER 1820 · instrumented 0 · unread 0 · 604 of 605 indexed` · `strike cap 800: 1 span REFUSED (longest 995)` · **RATIO 3.8× · floor 2.9×** · the four audit derivations **10 · 33 · 19 · 2** · **every attack inert — `; rm -rf` and `$(touch …)` never reached a shell, no file created** · **`.env`: 1,213 opens, zero of them `.env`** by path or basename · `check_cites.py` sha, **mtime unmoved**, ledger **RED 0 · AMBER 123 · files 6 · banners 148** exact · **one file touched**, and the door removed the `__pycache__` its own import created.
**ON THE DISAGREEMENTS (496/481, 288/276, 1821/1777) — the mechanism is real and the door PROVED IT IN ITS OWN WINDOW:** between 14:05 and 14:22 three further files changed under it, the index went **605 → 606**, `.py` markers **234 → 238**. ***"No disagreement survives it. The maker's practice of deriving rather than quoting these is correct."***

---

## THE FOUR ANSWERS
**1 · The generalization is right, and it understates itself AGAIN — there is a fourth.** All three verified with revert-failing cases. ***"The fourth is F48, and it is the sharpest of the four, because it sits inside F47's own cure: the maker taught the index to hand back unreadable PATHS, and never asked what happens when the thing that is unreadable is the DIRECTORY — where `os.walk` swallows the error before the guard can see it. The round found the pattern and stopped one level short of its own edge."***
**2 · M6: the argument holds and the net must NOT be narrowed** — the **86 reproduces exactly**; the `per` half is **8** exactly, the `/` half reads 10 against a published 9, drift in the conservative direction. ***And the door supplies a stronger argument the maker did not make: "the 17 are precisely the claims the class narrowings CREATED blindness about. Splice `_TAIL` into the net and `226 tests/witnesses` falls off BOTH sides of the ledger — neither seen nor blind — which is worse than counting it blind. For those 17 the current behaviour is not merely the safe direction, it is the CORRECT one."*** Refusing was right; printing the size was the right discharge; **put the 86 where the ratio is printed.**
**3 · Declining the two-line `ast` residue was RIGHT, and it is not the fourth cure.** It differs from F47 on **both** marks that made F47 fatal — **no silent number**, and its sentence is *imprecise* rather than *false*. ***"Hold the line. F48 is where the two lines should go instead — and there they are not polish, they are the fix."***
**4 · Not this build — AND THE DESIGN IS FINISHED.** *"**Everything I found other than F48 and one arithmetic slip is limits, priced decisions and disclosures rather than defects.** The three cures hold under revert. The stamps are honest, and the clause the last door wrote — *a stamp is a measurement* — was obeyed. The withdrawals are real withdrawals. M6 is a refusal correctly priced. The residue is a refusal correctly declined. **A shape detector that issues no verdict, publishes its own blindness as a derived ratio with a stated lower bound and a printed floor, prints what its cap refused, names its unreadable files, hands a door `--derive` for every sum, and refuses six ambiguities rather than answer wrong — that is a finished design, and this build is it. It is one FATAL away, and the FATAL is one argument.**"*

---

## DISPOSITION (the orchestrator's)

**One argument, one case, one paragraph, one ledger line — and this lane is done.** `os.walk(root, onerror=…)` feeding `unread`, with a fixture that goes **2 → 1** on a `chmod 000` directory and **fails when reverted** · M8's fifth survivor counted and named · the **86** printed where the ratio is printed.

**F48 IS THE NIGHT'S LESSON AT ITS SHARPEST, AND IT IS WORTH KEEPING PAST THIS FILE.** The maker named the species — *a cure that does not reach where it was aimed* — generalized it correctly from three instances its own door had reported as three separate items, and then **shipped the fourth inside the cure for the third.** Naming a pattern is not the same as sweeping for it. **The test is mechanical and cheap: revert the cure and watch a case fail. If nothing fails, the cure never reached.** F48 exists because `os.walk`'s default answer to a permission error is silence — **which is the same defect one abstraction lower, in the standard library, and the guard inherited it without asking.**
