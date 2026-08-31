# DOOR RECORD — THE CENSUS TOOTH, FINAL CURE ROUND (2026-08-30, REFUSE)

**The artifact:** `crucible/check_census.py` sha `baf4b744…`, mtime 15:01:24 — **identical
before and after every drive.** Read-only door, own worker, `-B` throughout, scratch
under `/tmp` only, zero `.pyc`, nothing written in the repo. `spine-the62` **Up 30h**.
**The tree moved under this door three times; every tree-wide number carries its own stamp.**

---

## THE VERDICT

**REFUSE — one FATAL, one MEDIUM, two LOW.**

### FATAL

**F49 · `errors='replace'` IS THE SILENT NUMBER, AND IT REACHES THE INSTRUMENT — NOT JUST THE SWEEP.**
Driven three independent ways on constructed files, each passing the NUL sniff:

| subject | UTF-8 | byte-identical text, latin-1 |
|---|---|---|
| `The lane holds 12<NBSP>files today.` | **AMBER 1** | **AMBER 0, exit 0, `unread 0`, not a word** |
| `It ships three café files.` | **AMBER 1** | **AMBER 0, exit 0, not a word** |
| `--derive 'grep re="café files" in="*.md"'`, 3 files, 2 carrying it | — | **ANSWER 1**, names only the UTF-8 one |

***"The third row is the one that decides it.*** The whole design now rests on *'a door still does every sum, and `--derive` is what a door does it with.' **That instrument returns a count LOW by one, in silence, at exit 0** — which is F45/F47/F48 verbatim, at the same function, with the same broken guarantees."*
**And the argument is the file's own, not the door's.** The maker adopted M6's reasoning into the source: *"splice `_TAIL` into the net and `226 tests/witnesses` falls off BOTH sides of the ledger — neither seen nor blind — which is worse than counting it blind."* ***A claim mangled by U+FFFD falls off both sides. It is not in `seen`, not in `blind`, not in `unread`, not in `index_note`. The published RATIO — the file's finish line — is computed over text the tool did not read. The strongest argument in the file convicts this line of the file.***
**Independently sufficient:** the file's own two-mark test grades a residue a LIMIT when it produces **no silent number** and its sentence is **imprecise rather than false**. This produces a silent number and there is **no sentence at all** — strictly worse than a false one. ***And the maker says so itself, in bold: "THAT FAILS BOTH MARKS… It is not graded a limit and it is not claimed cured." The door agrees with the grading and disagrees only with the decline.***
**Both halves of the defence tested.** *"No live subject"* — **TRUE and reproduced: 0 of 608 indexed files fail a strict decode** — *"but this is the exact argument the file's own ledger prints and rejects every run: **Zero of them today is a property of TODAY'S FILES, not of this tool.** F48 was graded FATAL in the identical posture, on a fixture, with no live instance."* *"The pin removed the only external mechanism"* — **half true**: it removed the **locale** mechanism, not the **file** mechanism (one document saved by a Windows editor), and ***F48's own severity sentence transposes without changing a word: "directory permissions are the ordinary way permissions are administered" → "cp1252 is the ordinary way text gets saved elsewhere."***
**Disclosure does not convert it** — the file drew that line itself at `derive_ast`, whose residue is disclosed **and** a limit because it fails neither mark. *"A tool whose single job is to refuse silent numbers cannot ship one because it wrote the silent number down. And the disclosure lives in a docstring — **invisible in the mode a door runs**, which is the file's own LOW from last round sitting on top of a FATAL."*
**THE CURE IS THE FIRST BRANCH ONLY.** Decode **strict** in `_read_text` and `repo_files`; land the failure in **`unread`**, catching `UnicodeDecodeError` beside the `OSError` already caught at all three call sites; add *"not decodable as utf-8"* so the refusal stays **true**; one red-first case that **fails when either half is reverted**. ***The second branch — keep `replace`, count substitutions into `index_note` — is "a cure at the wrong layer, F47's exact crime": it makes the sweep honest and leaves `derive_grep` still answering a wrong count from mangled text.*** *"All three broken guarantees close in one move, on machinery already built and already pinned by four passing cases. **This is smaller than the cure it did take.**"*

### MEDIUM
**M9 · A STDLIB DEFAULT THE SWEEP MISSED: `subprocess.run` HAS NO `timeout=`, AND THE SWEEP CLEARED IT ON `check=` ALONE.** **Driven: exit 124, blocked forever** — one `core.fsmonitor` line in a repo's own config hangs `git status --porcelain -z` with no output and no exit code. *"`subprocess.run`'s defaults are `check=False`, **`timeout=None`**, and `stdin` inherited; the sweep cleared the call on one of three. **This is the FIFO's signature verbatim, in the file's own words.**"* **Sharpened by the file's own precedent:** `core.excludesFile` is pinned to `/dev/null` **precisely because** a machine's global git config must not change the answer — *"`core.fsmonitor` sits in the same global config, is not pinned, and does worse than change the answer: it stops the tool dead."* Not FATAL by the file's own law — no silent number, no false sentence, **no number at all**. One keyword argument. Not live here.

### LOW
A stale **86** two paragraphs below its own 87 correction — *"the M8 species in miniature, in the paragraph that cures M6"*, though the ledger derives it live so no door reads it wrong in the mode a door runs · the `/` narrowing's original justification still reads 9/8 with the corrected **12** sitting 170 lines away and no pointer forward.
**Examined and cleared, not defects:** `_git`'s strict `errors` — *"a non-utf-8 filename CANNOT EXIST on this filesystem (APFS: `Errno 92: Illegal byte sequence`), so the strict side is both correct and costless here. **Which sharpens F49: the file pinned encoding at both sites and chose `strict` where it cannot fail and `replace` where the claims live.**"*

---

## VERIFIED TRUE — the door's own drives
**THE REVERTS, in identical isolated trees with a control run from the same location:**
| | pass | F48 cases failing | control |
|---|---|---|---|
| control | 141 | — | passes |
| revert `onerror=` | 138 | **3 of 4** — `got=2, then 1`, `index_unreadable []`, F30's false sentence back | passes |
| revert `_unread_reached` | 139 | **2 of 4, and the `index_note` case still PASSES** | passes |
| **hammer** (refuse on any dark dir) | 140 | **0 of 3** | **FAILS — the only failure** |
***"The FATAL was two arguments. Both separately load-bearing. Exactly as testified."*** `fnmatch('lane','lane/*.md')` is **False**, verified directly, *"and it is the reason the second cannot be the first."* The one shared failure is a genuine location artefact that **fails in the control too, which is how it is told apart.** **The hammer proves the fourth case is the instrument-keeping control.**
**Its own red-first F48 fixture**: dir readable → 2; `chmod 000` → **1, exit 0, `unread []`, index_note names nothing**; the sub-glob → **F30's sentence, false about a file sitting right there.** Post-cure both globs refuse naming `lane/`, `index_note` says *"a DIRECTORY whose ENTIRE SUBTREE never entered the walk"*, the control still answers 1, **and `crucible/*.py` keeps answering while `lane/` is dark.** The reach test is on the pattern's literal prefix and sound in both directions.
**The live encoding defect re-driven on the door's own clock:** **AMBER 1850 vs 1849** under latin-1, the vanishing hit exactly the file, line and text testified — **and the mechanism identified**: the line carries a UTF-8 `…` whose first byte decodes to `â` under latin-1, which is `\w`, so `_TAIL`'s guard kills the match. **Post-cure both locales give AMBER 1851, rawnet 10647, nettail 87 — identical.**
**The three sites verified — and the FOURTH SITE IS REAL AND THE MAKER UNDER-CLAIMED IT.** With the index warm, *which is how the tool runs*, a path regular at index time and a FIFO at read time reaches `derive_ast`'s open: **pre-cure exit 124, blocked forever; post-cure a named refusal.** *"Not merely hygiene — **a live hang closed by a routing change nobody was looking for.**"*
**The refusals spot-checked three ways**, including the harness under latin-1 dying **loudly** at `say`'s printer, exit 1.
**The 87 by two independent methods — anchored re-match and set difference, identical** — and the `/` 9 → 12 **mechanism reproduced mechanically: three of the twelve are door records over this tool, each quoting `226 tests/witnesses`. 9 + 3 = 12.**
**M8 closes both ways**: per-noun genuine 48, totals 53, misses 5, and the paragraph now reads *"THERE ARE FIVE SURVIVORS, NOT FOUR."*
**Ledger and hygiene, the door's stamps:** `--self-test` **ALL PASS · 142 assertions · 86 `say` sites** · base vs `-v` and base vs `--loose` **byte-identical** · `--strict` exit 1 with one structural line · `--declared-only` 51 lines still printing count and ratio · `--stict --derive` exit 2 · **attacks inert, no file created** · four audit derivations **10 · 36 · 19 · 2** · **`.env`: 1,217 `open()` calls, ZERO by basename or suffix, not in the index, while a real `.env` exists on disk** · `check_cites.py` sha and **mtime unmoved**, ledger exact · **no `check_census*.pyc` anywhere** · **every stamp ≤ 15:00 against mtime 15:01:24** · one file written.
**Deviation 6 verified:** *"a decision, not an oversight"* — **zero occurrences**; the current wording *"A RESIDUE THIS FILE MUST NOT UNDER-PRICE… THAT FAILS BOTH MARKS… not graded a limit and not claimed cured."* ***"It prices it correctly — it prices it as a FATAL and then declines to fix it."***

---

## THE FOUR ANSWERS
**1 · Every clause is true and the door could not break one.** *"**Yes — the FATAL was two arguments.** Not rhetoric: `onerror` restores the RECORD, `_unread_reached` restores the REACH, and `fnmatch('lane','lane/*.md') == False` is the reason the second cannot be the first… **The maker corrected its own door twice and was right both times. And it under-claimed once more.**"*
**2 · `errors='replace'` BLOCKS. FATAL.** *"There is a live subject — I built three and drove them — and the sharpest one is the deriver, not the sweep… 'No live instance today' is the argument the ledger prints and rejects on every run. **Disclosure does not convert a silent number into a limit — the file drew that line itself and put this on the wrong side of it.**"*
**3 · Yes — `subprocess.run`'s `timeout=None`.** Driven to a 124.
**4 · Not this build — but the design is finished, and the distance is now genuinely one clause.** *"Everything I found other than F49 and the `timeout` miss is **limits, priced declines and disclosures rather than defects.** Both cures hold under revert, separately. The control is a real control and the hammer proves it. **The refusals are measured, not preferred.** The withdrawals are real. **And the M8 refusal — counted, not reconstructed, because the index moved and re-running the seed would draw a different 53 — is the best small judgment in this round: reconstruct and you fabricate, drop it and you under-price, count-without-naming is the only honest third thing, and it errs safe. A stamp is a measurement, applied by the file to itself.**"*

---

## DISPOSITION (the orchestrator's)

**One decode, one keyword argument, two pointers — and this lane is done.** Strict decode landing in `unread` at all three sites with the refusal sentence made true and one revert-failing case · `timeout=` on `subprocess.run` (and a `core.fsmonitor` pin if it is free) · the stale 86 and the 9/8 block pointed forward.

**AND THE COROLLARY THIS ROUND EARNED, WHICH IS THE NIGHT'S LESSON TURNED ONE TURN FURTHER:** the lane's law was *naming a pattern is not sweeping for it.* ***This round proves: naming a DEFECT is not curing it.*** **F48 was `os.walk`'s silence inherited without asking. F49 is `open()`'s silence — named, measured, priced correctly as a FATAL by the maker's own hand, and then left in.** A file that grades its own residues by a two-mark test cannot decline the one residue that fails both marks; the grading was right and only the disposition was wrong.

**And one observation to carry past this file, because it is true of every honest instrument:** *"**writing down the cost of a narrowing creates instances of it.** Three of the twelve slash-losses are the door records that named the cost. **A tool that discloses its own blindness in a tree it also measures is measuring a tree its disclosure changes. That is not a defect; it is a property of honest instruments, and this one found it in itself.**"*
