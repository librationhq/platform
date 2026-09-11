# BANNER DOOR — landing B1, the EVIDENCE landing

**Door:** independent banner door for `build/banner-evidence2.txt`,
`build/land-msg-evidence2.txt` and the window's log-entry template.
**Model:** Claude Fable 5.1 — `claude-fable-5-1`. **Effort:** maximum.
**Date:** 2026-09-11. **Worker id:** `SPINE_TEST_WORKER=913` (mine alone).
**Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB1/` — one clone of the
founder's checkout, removed at the close.
**Founder's checkout** `/Users/deepankerseth/Work/Libration AI Platform` — cloned from,
never run against, never written; measured `4133a2b`, `main`, **0 dirty** at open and at close.

*I judged this; I made none of it. Every number below was measured by my own command against
the bytes, never read off the fill's report. Where a number is a judgement rather than a
measurement I say so. I never ran `build/free-tree-window-evidence2.sh`; the fill was run
only without `--write`.*

---

## §0 — THE OBJECTS, MEASURED FIRST

Measured at open (04:35) and again at close (04:51). Every digest is sha256, first 16 hex.

| object | claimed in my charge | measured | bytes |
|---|---|---|---|
| `build/banner-evidence2.txt` | `89b30f3c13ba3a3b` | **`89b30f3c13ba3a3b`** | **6,738** |
| `build/land-msg-evidence2.txt` | `af4576ef4b5a3fc3` | **`af4576ef4b5a3fc3`** | **5,896** |
| `build/evidence2-package-pins.txt` | `da658e0386800da8` | **`da658e0386800da8`** | 4,629 |
| `build/banner-evidence-draft.md` | `c35f4846aeb9b1c9` | **`c35f4846aeb9b1c9`** | 6,842 |
| `build/land-msg-evidence-draft.txt` | `677f9d55d54f31fe` | **`677f9d55d54f31fe`** | 5,819 |
| `build/fill-banner-evidence.py` | — | `c0004517cdeab6e6` | — |
| `build/free-tree-window-ceremony.sh` (PYDOORS) | — | `8d18b770fbf7c31c` | — |
| `build/free-tree-window-proof.sh` (PYCAPS) | — | `65e9784d5fef640e` | — |

**All five charged digests match exactly.** The last two agree with the scripts door's own
identities (`8d18b770`, `65e9784d`), and the fill agrees with its Delta Round 6–8 identity
`c0004517cdeab6e6`.

**The pins bind the package exactly.** I re-hashed all 40 staged files in byte order and
diffed against the pins' 40 `<sha256>  <path>` lines: **identical, 40/40, no path missing,
no path extra.** First line `main  4133a2ba9277685e4ee6d96872cda6ae48d4302f`; 41 lines in
the file, 40 pins.

### ONE OBJECT MOVED WHILE I WAS DOORING — RECORDED, NOT ROUNDED AWAY

`build/free-tree-window-evidence2.sh` measured **`d1ed1979a5687358`** when I opened (04:35)
and **`73351d86a33acbeb`** at 04:44:35, with a matching doored snapshot appearing beside it.
The banner, the land message, the pins, both drafts, the fill, the 40-file package and the
held-back split were **all byte-identical across that window** — I re-measured every one of
them at close. I diffed the two window versions in full: the change adds an anchor-**order**
check to `PYANCHOR` and a doors-README pre-proof plus its post-copy digest comparison. **The
log-entry template is byte-identical across the change** — the `PY2` block hashes
`9dbd1c3b62ffaacf` in both — so the entry I drove below is the one that will run. Nothing in
my charge moved. I record the movement because a door that measures once and reports later is
reporting a state it no longer holds.

---

## §1 — THE THREE BINDINGS (§7 of my charge), RE-MEASURED FROM THE BYTES

The banner's first paragraph must carry all three, and the window's `PYPIN` anchors on the
*sentence*, not the bare run. Each re-derived by me, then located in the banner as a literal
span:

| binding | my command | my value | the banner's span | found |
|---|---|---|---|---|
| pins digest | `tail -n +2 build/evidence2-package-pins.txt \| shasum -a 256` | **`df4f7af92ca64f63`** | `` pins digest is `df4f7af92ca64f63` `` | **1×** |
| `main` | `git rev-parse --short main` on my clone | **`4133a2b`** | `` on `main` at `4133a2b` `` | **1×** |
| land message | `shasum -a 256 build/land-msg-evidence2.txt` | **`af4576ef4b5a3fc3`** | `` land message is `af4576ef4b5a3fc3` `` | **1×** |

**The message on disk IS the rendered message.** The fill (no `--write`) rendered the land
message from its draft and reported `MSGDIGEST af4576ef4b5a3fc3` — the same digest the file
carries. So the banner's third binding names the bytes that will be committed, not a stale
snapshot.

**The pins' first line binds `main`**, and the live `main` is that commit:
`4133a2ba9277685e4ee6d96872cda6ae48d4302f` = my clone's `HEAD` = the founder's checkout's
`HEAD`. **All three bindings hold.**

---

## §2 — EVERY NUMBER, RE-DERIVED BY MY OWN COMMAND

The fill was run once, `LIBRATION_REPO=<my clone>`, **without `--write`**, purely to
enumerate the marker set. Every value below is then measured again independently.

| marker | banner/message says | my measurement | my command |
|---|---|---|---|
| `ADDS` | **38** | **38** | package paths minus `git ls-tree -r --name-only main`, C-collated |
| `EDITS` | **2** | **2** | the intersection — exactly `evals/records/door-d132-2026-08-26.md` and `evidence/identity/harness/research/probe-best-after-ci.md`, and no third |
| `TOTALPATHS` | **44** | **44** | 40 staged + `fix_plan.md` + `session/HANDOFF_LOG.md` + `evidence/doors/README.md` + `evidence/captures/README.md` |
| `PKGBYTES` | **614344** | **614344** | `find build/evidence2/pkg -type f -exec wc -c {} +` |
| `DOORSNOW` | **52** | **52** | 50 `.md` under `evidence/doors/` on `main` (README excluded) + 2 staged |
| `DOORSADDED` | **2** | **2** | `banner-door-ruling.md`, `records-door-146.md` |
| `SPLITLANDINGS` | **3** | **3** | `build/evidence3\|4\|5/pkg` |
| `SPLITCOUNT` | **12** | **12 at 04:51 — 13 at 04:57. SEE §13** | walked, `.DS_Store` skipped |
| `SPLITBYTES` | **1455438** | **1455438 at 04:51 — 1514887 at 04:57. SEE §13** | 716,727 + 679,877 + 58,834 |
| `PROBEMAIN` | **2545** | **2545** | `git show main:… \| wc -c` |
| `PROBEADDLINES` | **46** | **46** | newlines past `main`'s prefix |
| `D132MAIN` | **8012** | **8012** | same |
| `D132ADDLINES` | **68** | **68** | same |
| `VERIFYFILES` | **35** | **35** | `grep -c '^evidence/verify/'` over the package |
| `VERIFYDOCS` | **9** | **9** | `evidence/verify/*.md` minus README |
| `VERIFYARTIFACTS` | **25** | **25** | `evidence/verify/artifacts/` |
| `PHONEHITS` | **0** | **0** | `main`'s own `PHONE` minus `ALLOWED_PHONE`, plus `FICTIONAL_LOCAL_PHONE`, over all 40 |
| `PINNEDTRAILER` | **3** | **3** | the one address `_COMMIT_TRAILER` pins under `evidence/`; **0** other addresses survive `registered_email` |
| `STALEHITS` | **0** | **0** | both strings of `test_corpus.py`'s own `stale` tuple, read from the guard, not typed |
| `TOKENFILES` | **3** | **3** | `grep -rlE '__[A-Z][A-Z0-9_]*__'` → exactly the three the banner names |
| `CAPTURESADDED` / verdict / PR / bind | **1 / GREEN / #146 / 2** | **1 / GREEN / #146 / 2** | `ls`; `== RESULT: GREEN`; `pull/[0-9]+` distinct → `pull/146`; `grep -c 'BINDING HOLDS'` |
| `MAINSHA` | **4133a2b** | **4133a2b** | `git rev-parse --short main` |
| `LANDDATE` (banner head) | **2026-09-11** | **2026-09-11** | today |

**Every marker in the banner and the message re-derives. No marker is wrong.**

**The held-back set, enumerated rather than sampled** — my own walk of the three later
packages returns exactly the twelve names the banner lists, in the banner's order:
`banner-door-cure`, `banner-door-manifest2`, `code-door-cure`, `code-door-evidence2`,
`code-door-manifest2`, `code-door-model`, `code-door-ruling`, `records-door-147`,
`scripts-door-cure`, `scripts-door-evidence2`, `scripts-door-manifest2`,
`scripts-door-phase2`. `evidence3` 6 files / 716,727 B; `evidence4` 5 / 679,877 B;
`evidence5` 1 / 58,834 B. **Sum 12 files, 1,455,438 bytes — the banner's figure exactly.**

**And they are all declared.** `build/doors-provenance.py` executes and holds **64**
entries; all twelve held-back names are present (kind `door`), and both staged names are
present as `door`. The banner's *"stay declared in the provenance meanwhile"* is driven, not
asserted.

**`SPLITBYTES` is a live measurement of files still being written**, and I say so rather
than presenting it as fixed: the scripts door measured 342,734 in its round 1, 1,361,667 in
Delta Round 3 and 1,420,501 in Delta Round 6. It is **1,455,438 now**, which is what the
banner carries. It is correct at the moment of my measurement and at the moment of the fill;
a further append to any held-back report moves it, and the pins do not bind it. *This is a
property of the number, not a defect in the banner* — but a hand that re-fills must re-door
this figure.

---

## §3 — THE TWO APPENDS

### 3a. Append-only, proven by byte prefix — **BOTH HOLD**

```
git show main:<path> > base ; head -c $(wc -c < base) staged | cmp - base
```

| path | `main` bytes | staged bytes | appended | prefix proof |
|---|---|---|---|---|
| `evidence/identity/harness/research/probe-best-after-ci.md` | **2545** | 6121 | +3576 | **`cmp` identical — strict prefix** |
| `evals/records/door-d132-2026-08-26.md` | **8012** | 12104 | +4092 | **`cmp` identical — strict prefix** |

Appended-region newline counts: **46** and **68** — the banner's and the message's figures.
`git diff --numstat` in a clone with the package applied prints `46 0` and `68 0`; the
banner is right that this is the **weaker** test and right to rest on the prefix instead.
The banner's *"`main`'s copy is a strict prefix of the staged copy in each, which is the only
test that a line rewritten and re-added in order cannot pass"* — **true, and it is the test
that was actually run.**

### 3b. The D-132 `CORRECTION 2026-09-10` — every leg of its reasoning driven

| the correction's claim | my drive |
|---|---|
| the struck clause is quoted **verbatim** | Read **wrap-safe** (blockquote markers stripped, lines joined, whitespace normalised): the quoted span is present in `main`'s copy character for character. A line-by-line grep would have missed it — the quote is rewrapped across three lines. |
| the corrected line is left standing word for word | The byte-prefix proof covers it: `main`'s line 38 is inside the untouched prefix. |
| `run62.sh`'s `OUT` default is `…/the-62-$(date -u +%Y-%m-%d).json` | `git show main:evals/tranche/run62.sh` line 24: `OUT="${TRANCHE_OUT:-$REPO/evals/records/the-62-$(date -u +%Y-%m-%d).json}"` — **exact**, and the file is **byte-identical at `2961a1f` and at `main`**, so re-reading it at the record's base changes nothing. |
| the record's own commit is `5ee1299`, author `2026-08-26T03:47:33+05:30`, author = committer | `git log` on that path returns **one** commit, `5ee1299`, author **and** committer `2026-08-26T03:47:33+05:30`. **No rebase artifact.** |
| that instant is `2026-08-25T22:17:33Z`, so `date -u +%Y-%m-%d` printed `2026-08-25` | Converted: `2026-08-25T22:17:33+00:00`, date **`2026-08-25`**. **Exact.** |
| the file a re-fire would have written already existed, and is the file the same sentence's `cmp` is about | `evals/records/the-62-2026-08-25.json` **exists on `main`**, and the C9 line's own `cmp` is between it and `the-62-2026-08-25-stop3.json`. **Both true.** |
| **C9's verdict stands on its primary grounds, re-driven** | I re-drove them myself rather than believing the correction: `cmp` of `the-62-2026-08-25.json` and `the-62-2026-08-25-stop3.json` → **BYTE-EQUAL**; `cases_run` = **13**; `ran_at` = `2026-08-25T21:16:22…Z`. **The primary grounds hold.** |
| the second defect: `the-62-2026-08-26.json` exists today, added by `a278670`, *"D-136: the Tenth Council"*, nine hours later | The file **exists on `main`**; `git log --diff-filter=A` → **`a278670`**, author `2026-08-26T12:54:32+05:30`, subject `D-136: the Tenth Council — twelve rulings; the boundary law is the (#41)` — the correction's quoted fragment is a true prefix. Gap **9 h 06 m 59 s**: *"nine hours"* is accurate, not rounded up. |
| TEST 3's two quotes | Both **verbatim** in `evidence/verify/edge-cases.md`, matched wrap-normalised, including the six-of-eight summary that names `door-d132-2026-08-26.md:38`. The correction states in its own text that the count is TEST 3's and is not re-derived there — **honest**. |
| the clock audit lands beside it | `evidence/verify/artifacts/edge-t3-clock-audit.py` and `.txt` are both in the package and both pinned. **True.** |
| *"This record names no clock anywhere"* / *"there is no landed statement of a repository-wide clock convention"* | The record carries no time-zone statement; I found none. This is a negative over the tree that I did not exhaustively drive — it is the correction's claim, and I mark it **NOT INDEPENDENTLY DRIVEN** rather than pass it as verified. The banner does not repeat it. |

**The banner's rendering of all this is accurate**, with one phrasing I record in §11 (A-1).

### 3c. The probe addendum's redaction note — **ACCURATE**

- **Exactly one distinct dotted id in the appended section**: `51663·07677`, in **2 spans** —
  once declared in the note, once used in the body. The note's own *"1 span"* refers to the
  body use. **`PROBEREDACTIONS` = 1 is a true count of distinct redacted ids here.**
- **Zero** bare ten-digit runs anywhere in the staged probe file.
- **The guard really does force it**: `main`'s `PHONE` **matches** the undotted form, and
  `ALLOWED_PHONE` does **not** clear it; `PHONE` does **not** match the dotted form. So the
  banner's *"because the repository's own person-data guard reads a bare ten-digit run as a
  telephone number"* is driven, not believed.
- **The note under the file's title is a landed line and is not edited** — it sits inside
  `main`'s prefix, which `cmp` proved untouched. It covers the **other** id (`51636·04680`,
  2 spans, both in the landed prefix), exactly as the appended note says.
- **The stale sentence is declared.** The landed text's own closing paragraph names the open
  experiment (*"The experiment that settles it: one door run with the repository variable
  `DOOR_MODEL=fable`"*) and the addendum runs precisely that. The banner's *"the experiment
  its landed text left open was run"* is **exact**, not a paraphrase.

---

## §4 — THE GUARDS, DRIVEN AGAINST THE PACKAGE

Not the fill's word: I `exec`'d `main`'s own `packages/spine/pii.py` and walked all 40 files
with its `EMAIL`, `PHONE`, `ALLOWED_PHONE`, `FICTIONAL_LOCAL_PHONE` and `registered_email`.

- **0 telephone hits.** **0 addresses survive outside the pin.**
- **3 occurrences of the pinned no-reply commit trailer**, all in
  `evidence/doors/records-door-146.md`, under the `evidence/` prefix `_COMMIT_TRAILER` names.
  The banner's *"the only address that survives the register"* is **true**.
- **0 occurrences of either retired claim string**, read from `test_corpus.py`'s own `stale`
  tuple. *(Neither string is reproduced in this report, nor is either in the banner or the
  land message — I checked all three.)*

**And I ran the repository's own tests rather than trusting my regex** — the lesson a prior
door paid for. Fresh clone of `main` at `4133a2b`, package applied,
`SPINE_TEST_WORKER=913`:

| run | printed |
|---|---|
| `python3 -m unittest packages.spine.tests.test_fictional_register` | **`Ran 12 tests in 5.395s` · `OK`** |
| `python3 -m unittest packages.spine.tests.test_corpus` | **`Ran 53 tests in 24.058s` · `OK`** |

The code door's round-1 negative control already proved these guards walk
`evidence/verify/`; I did not re-plant a violation, and I say so rather than implying I did.

**The 3 files quoting the fill-marker token shape** are exactly `banner-door-ruling.md`,
`edge-t4-repo-guard-inventory.txt` and `edge-cases.md` — my own `grep -rlE`, not the fill's.
Each is a verbatim record whose subject is that shape.

---

## §5 — EVERY SENTENCE OF THE BANNER, ENUMERATED

### ¶1 — the head

| quoted | verdict |
|---|---|
| *"38 files are added and 2 landed files are appended to"* | **TRUE** — driven, §2 |
| *"**44 paths in all**, counting this banner, `session/HANDOFF_LOG.md`, and the two `evidence/` READMEs the shared generators re-derive"* | **TRUE on the count** (40 + 4). On *"the shared generators"* see **A-2** |
| *"614344 bytes of records"* | **TRUE** — measured |
| *"the package's pins digest is `df4f7af92ca64f63`, on `main` at `4133a2b`, and the land message is `af4576ef4b5a3fc3`"* | **TRUE** — all three re-measured, §1 |
| *"**No landed line is edited.**"* | **TRUE** — the only two tracked files in the package are appends, proven by prefix; every other staged path is absent from `main` |
| *"Both appends are proven append-only by byte prefix, not by a deletion count … the only test that a line rewritten and re-added in order cannot pass"* | **TRUE**, and it is the test the fill and the window actually run (`new.startswith(base)`), not a claim about a test nobody ran |

### ¶2 — why these files are here

| quoted | verdict |
|---|---|
| *"The founder's ruling 3 of 2026-09-05 put the campaign's evidence in the repository, because a harness on another machine or a fresh clone had none of it."* | **TRUE** — `main:evidence/README.md` quotes ruling 3 verbatim, including *"a harness on another machine or a fresh clone had none of them"* |
| *"On 2026-09-10 he ordered the architecture verified by trying to break it rather than by re-reading its report."* | **TRUE** — `MATRIX.md:3` quotes the order: *"Verify the architecture by trying to break it, not by re-reading the report."* |
| *"What that order produced had been living outside version control ever since. It lands."* | **TRUE of the records**, which is the paragraph's subject. See **A-4**: landing A (`68f5d7a`) already carried the *cures* that order produced, and this banner does not say so. |

### ¶3 — `evidence/verify/`

| quoted | verdict |
|---|---|
| *"35 files, 9 documents and 25 raw artifacts"* | **TRUE** — 9 + 25 + README = 35 |
| *"a `README.md` that declares per file what each one says about its own hand and refuses to guess where a file declares nothing"* | **TRUE** — every one of the eight declarations is present in its file's own head (only markdown emphasis markers dropped); `READINESS.md` genuinely carries no author line and the README says so. Driven in §6 |
| *"The register of the canon's promises with each promise's own sentence and hedge"* | **TRUE as the register frames itself** — `PROMISES.md`'s own head says *"each with its exact sentence, its `file:line` … and the hedge the canon states elsewhere"*. But `MATRIX.md` measures **38 of the 105 with no hedge**; a promise without one carries no hedge line. See **A-3** |
| *"the matrix that tried them"* | **TRUE** |
| *"the enforcement audit and the independent door that refused three of its six findings"* | **TRUE, exactly** — `DOOR-enforcement.md` carries **6** `## FINDING n` headings and **3** `VERDICT: **OVERSTATED**` (findings 1, 4, 6); the other three are `CONFIRMED`. Its own head names its subject as *"six findings"* |
| *"the continuity door; the runtime edge cases; the cold boarding exam and the resume exam"* | **TRUE** — the four remaining documents, correctly characterised |
| *"The directory is not classified by the window that writes `evidence/doors/README.md`, so its names are free."* | **TRUE** — the shared `PYDOORS` block walks `evidence/doors` only; the window's `PYPKG` classifies `evidence/verify/` by its own document/artifact/README split, not by door-name prefix |

### ¶4 — the backlog, split

| quoted | verdict |
|---|---|
| *"2 door reports join `evidence/doors/` — `banner-door-ruling` (banner doors), `records-door-146` (records doors)"* | **TRUE** — and the two kinds are the ones the shared generator's own `RULES` give those prefixes |
| *"each placed by the shared generator's own prefix rules rather than by hand"* | **TRUE today.** The scripts door's **N-i** records that the fill's `RULES` and the window's two copies are hand restatements of `PYDOORS`'s rules rather than extractions, and that **all four copies carry identical patterns today**. I carry that hedge forward rather than dropping it: the sentence is true by the agreement of four copies, not by construction |
| *"each declared in the provenance the generator reads"* | **TRUE** — both present in `PROVENANCE`, kind `door` |
| *"that directory holds 52 reports after this landing"* | **TRUE** — 50 on `main` + 2. Landings A and C added **no** door reports (50 at `2961a1f`, at `68f5d7a` and at `4133a2b`), so the figure is not stale |
| *"**12 more are deliberately held back**"* + the twelve names + *"1455438 bytes between them"* | **TRUE** — enumerated, §2 |
| *"because the records door reads the whole diff inlined and refuses above its own cap"* | **CONSISTENT with the landed mechanism** — `tools/door.py`'s cap is 800,000 with `evidence/captures/` manifested (landing C's own message says so). This is a **reason**, not a measurement, and I do not certify it as one |
| *"They are staged for the next 3 evidence landings"* | **TRUE** — three packages, `evidence3\|4\|5` |
| *"and stay declared in the provenance meanwhile"* | **TRUE** — all twelve declared |
| *"1 gate capture joins `evidence/captures/`: `land-capture-ruling.txt`, GREEN, `BINDING HOLDS` 2 times, naming pull request #146"* | **TRUE** — all four driven off the capture's own bytes; `pull/[0-9]+` yields exactly `pull/146` |
| *"Both READMEs re-derive their own counts from the directories as they stand after the copy."* | **TRUE of the mechanism.** I did not run the window (charged not to), so I drove the pre-conditions instead: `main`'s doors README still carries `**50** lines, one per door file`; `main`'s captures README still carries `**This directory holds 91 files: this README, and 90 others**` (no trailing period — matched by the maker's period-optional pattern, refused by the upstream one); `evidence/manifest.tsv` and `evidence/captures/` were **untouched by landings A and C**, so every PHASE-1 anchor the scripts door drove at `68f5d7a` still holds at `4133a2b`. `## Now` occurs **once** in `main`'s `fix_plan.md` |

### ¶5 — the first append

Every clause driven in §3a and §3c. *"46 lines appended to the file's 2545 bytes"* —
**both exact**. *"`DOOR_MODEL=fable` served Fable on the runner"* — the addendum's quoted
meta line reads `model served: claude-haiku-4-5-20251001, claude-fable-5-1`, and the
addendum reads the Haiku entry as the harness's own side call, exactly as fact 1 does.
**TRUE.** *"in the same form this file already used when it landed"* — **TRUE**: the landed
prefix carries `51636·04680` in the identical dotted form.

### ¶6 — the second append

Every clause driven in §3b. *"68 lines appended to the file's 8012 bytes"* — **both exact**.
*"the line it corrects is left standing word for word"* — **TRUE** (inside the proven
prefix). *"**C9's verdict stands** on its primary grounds, which the correction re-drove"* —
**TRUE, and I re-drove them myself.** *"The clock audit that found it lands beside it in
`evidence/verify/artifacts/`"* — **TRUE**. The one phrasing I flag is **A-1**.

### ¶7 — the guards

| quoted | verdict |
|---|---|
| *"Every staged file was driven against `main`'s own `packages/spine/pii.py` patterns when this package was staged"* | **TRUE** — the fill refuses otherwise, and I re-drove it |
| *"and the window drives them again before it copies a byte"* | **TRUE** — PHASE 1 carries the same walk; it is a claim about the window, which I read but did not run |
| *"0 telephone hits over the package"* | **TRUE** — driven |
| *"the only address that survives the register is the 3 no-reply commit trailer the guard already pins under `evidence/`"* | **TRUE on the facts** (3 occurrences; no other address survives). The phrase reads awkwardly because a count was substituted into an article slot — **A-5**, cosmetic |
| *"0 occurrences of either retired claim string, read from the guard's own tuple rather than typed here"* | **TRUE** — and the strings genuinely are read from `test_corpus.py`, not typed, in both the fill and the window |
| *"3 staged files quote the fill-marker token shape — `banner-door-ruling.md`, `edge-t4-repo-guard-inventory.txt`, `edge-cases.md` — and every one is a verbatim record whose subject is that shape; they are counted and reported, never filled, and no landed guard objects to them."* | **TRUE** — the three are exactly what my own `grep -rlE` returns; `test_fictional_register` and `test_corpus` are green over the applied tree, so *"no landed guard objects"* is driven, not asserted |

### ¶8 — what this landing does not claim

| quoted | verdict |
|---|---|
| *"It does not re-verify anything."* | **TRUE** — the package is 38 records plus 2 appends; nothing here re-runs a campaign test |
| *"These documents are one campaign's measurements on 2026-09-10 against `2961a1f`, and carrying them into the repository makes them retrievable, not true."* | **TRUE, and correct as written.** The literal `2961a1f` is the base the ten `evidence/verify/*.md` documents actually name (`PROMISES.md`, `MATRIX.md`, `READINESS.md`, `ENFORCEMENT-AUDIT.md`, `DOOR-enforcement.md`, `DOOR-continuity.md`, `edge-cases.md` all state it in their heads). **This is the cure of the scripts door's F-D** — a live `MAINSHA` here would today render `4133a2b`, a commit that appears **nowhere** in the 40-file package. The literal is the right thing in this sentence and a live marker would be wrong |
| *"It does not claim the two doors' verdicts are correct, nor reconcile them with the audit they refuse — the disagreement is the record."* | **TRUE**, and it matches the README's *"May"* clause |
| *"It closes no promise that stands `NOT VERIFIED`: nothing here was driven on another machine, in Cursor or Windsurf, or in any cloud harness."* | **TRUE** — `READINESS.md` rows: **Cursor, Windsurf → NOT VERIFIED**; **any cloud harness → NOT VERIFIED**; `MATRIX.md` Theme 4 → *"P29–P33: NOT VERIFIED, all five."* Nothing in the package is a run on another machine or harness |
| *"Of the two Codex cold boots `MATRIX.md` cites by glob, both witnesses land as answer files and **one glob still misses**: `codex-*sol*` matches its file and `codex-*out5*` matches nothing"* | **TRUE, present tense, driven now**: `find … -name 'codex-*out5*'` → **0**; `-name 'codex-*sol*'` → **1**, `codex-coldboot-gpt-5.6-sol-answer.txt` |
| *"because the globs were written against the names those runs had on the machine that made them"* | **TRUE** — both answers' headers record the transcripts as `codex-coldboot-out5.txt` and `codex-coldboot-sol.txt` |
| *"One artifact is named by no document."* | **TRUE as the README qualifies it** — the README's own loop returns **ten**, of which nine are named under another form or collectively and exactly one, `instrument-fresh-clone-normal-env.txt`, is named nowhere in any form. The banner points the reader at the README for the qualification, which is the right place for it |
| *"Neither is fixed — `MATRIX.md` is a record this hand did not write, and a record edited after the fact stops being a record — and both are stated in `evidence/verify/README.md`."* | **TRUE** — both are stated there, in the glob section and in *"### One artifact no document names"* |
| *"The two answer files are the models' **final answers only** — each whole, from its first line to its own `COLD BOOT COMPLETE`, with the full transcripts machine-local and not landed."* | **TRUE** — both headers say exactly that; both last lines are `COLD BOOT COMPLETE.`; both are ANSI-clean (0 `ESC`); transcript sizes 846134 and 619286 are printed in the files' own headers |
| *"The door reports of the cure landing and of the manifest landing are not here either; they are still being written and arrive later."* | **TRUE** — `*-door-cure` (3) and `*-door-manifest2` (3) are among the twelve held back, all declared |

### THE CURED-DEFECT TEST — the banner passes it

Landing A (`68f5d7a`) cured four defects the campaign named: the stale checkpoint
(`LOG_TYPES` now reads `("pause", "resume", "landing")` on `main` — I checked), the
never-open wall (`defect-B-…`), the self-test that could not fail (`defect-A-…`), and
`START_HERE.md`'s `tail -40` plus `THE_HANDOFF.md` §2.2. Landing C (`4133a2b`) cured the
door's rename-into-a-manifested-prefix defect.

**The banner describes none of these as open.** It names no defect as live except two that
I drove and found live now — the `codex-*out5*` glob and the uncited artifact — and the
D-132 clock leg, which is void by construction and not curable by a landing. It claims no
cure it does not carry. **The sentence that does the work is the `2961a1f` disclaimer**,
which tells a reader the base these measurements were taken against, three commits back.

---

## §6 — `evidence/verify/README.md`, THE FILE THIS LANDING WROTE

The code door drove this and I repeated it rather than trusting it. **Note that the README
moved after the code door's first round** (its DELTA ROUND cured findings 3-A and 3-B): the
digest the code door cleared in round 1 was `b39d6449…` at 14,599 B; the staged file is
**`6cac9fd7bda45923…` at 14,579 B**, which is the round-2 cured file and the one the pins
carry. **Every command below was run against the staged bytes, in a clone with the package
applied.**

| the README prints or states | it says | I measured |
|---|---|---|
| `find evidence/verify -type f ! -name README.md \| wc -l` | 34 | **34** |
| `ls evidence/verify/*.md \| grep -vc README` | 9 | **9** |
| `ls evidence/verify/artifacts \| wc -l` | 25 | **25** |
| `9 + 25 = 34` | — | **sums** |
| `find … -name 'codex-*out5*' \| wc -l` | 0 | **0** |
| `find … -name 'codex-*sol*' \| wc -l` | 1 | **1** |
| the uncited-by-exact-name loop | ten | **10**, and I listed them |
| its split of the ten: 3 `edge-t1-*` + 6 `codex-*` + 1 instrument control | **3 + 6 + 1 = 10** | **exact** — `edge-t1-probe.py`, `edge-t1-isolate.py`, `edge-t1-probe-py314-unicode16.json`; the prompt, three attempts, two answers; `instrument-fresh-clone-normal-env.txt` |
| *"`REFUTED` … appears **zero** times in that output"* (the cured 3-B) | zero | **0** — the bolded-span recipe returns `PASS 51, PARTIAL 6, TRUE 5, DIFFERS 5, LOCAL 4, CONFIRMED 4, OVERSTATED 3, …` and no `REFUTED` |
| *"That `DOOR-enforcement.md` disagrees with `ENFORCEMENT-AUDIT.md` on three findings"* (the cured 3-A) | three | **3 OVERSTATED, all in `DOOR-enforcement.md`**; `DOOR-continuity.md` contains **0** `OVERSTATED` and **0** mentions of `ENFORCEMENT-AUDIT`. **The cure is correct and the plural is gone** |
| `105 promises across 11 themes` | — | **11** `## Theme` headings; per-theme counts `10·10·8·5·9·12·12·6·10·8·15` **sum to 105** |
| every author line quoted | 8 declarations across 8 files | **all 8 present in the files' own heads**, differing only by the markdown emphasis markers the README's italic quotation drops |
| *"`READINESS.md` … no author line"* | — | **TRUE** — the single `model\|author\|coordinator\|examiner\|effort` hit is a table row about Codex CLI, not a declaration |
| `edge-t1-*` (7), `edge-t2-*` (3), *"all thirteen `edge-t*` files"* | 7 / 3 / 13 | **7 / 3 / 13**, and `edge-cases.md:10` carries the collective `Artifacts: …/artifacts/edge-t*` line |
| *"All three end in a vendor HTTP 400 and none completed a boot"* | — | **TRUE** — each of the three attempts ends on `ERROR: {"type":"error","status":400,…}`; 32/31/32 lines, no answer |
| transcript sizes `846,134` and `619,286` | — | **both printed in the answers' own headers.** Not re-derivable (the transcripts are machine-local, as the README states) and not invented |
| *"Both are whole"* / `COLD BOOT COMPLETE` | — | **both last lines are `COLD BOOT COMPLETE.`**; both `ESC` counts **0** |
| *"the person-data guard … refused none of them"* | — | **TRUE** — `test_fictional_register` **`Ran 12 · OK`** over the applied tree, worker 913 |
| *"34 files besides this README, measured 2026-09-10"* | 34 | **34** |

**Not one count and not one command in this README is wrong.** One prose locator is loose —
**A-6**.

---

## §7 — THE LAND MESSAGE

The message is the banner's content re-cut for a commit. I checked it as its own object.

- **Every marker rendered**; **0** placeholders survive.
- **The integer sets are identical.** Extracting every standalone integer (excluding runs
  bound into shas, dates, `#146`, the dotted id and `+05:30`) from each file and comparing:
  **the sets are identical, and so are the multiplicities** —
  `0×2, 1, 2×3, 3×4, 05×2, 9, 12, 17, 25, 35, 38, 44, 46, 47, 52, 68, 2545, 8012, 614344, 1455438`.
  The banner and the message cannot disagree on a number, because they carry the same ones.
- **Wording differences are refinements, not divergences**: the message says *"four runtime
  edge cases"* where the banner says *"the runtime edge cases"* — **four** is correct
  (`edge-cases.md` is titled *"four cases, executed"*), and `four` is a word, not a
  standalone integer, so the integer-set identity is not broken. The message says *"tried
  them at their edges"* where the banner says *"tried them"* — both true of `MATRIX.md`,
  whose own title is *"the architecture's promises, tried at their edges"*.
- **Duplication splice: clean.** 893 words, **0** repeated tokens under the window's own
  test. (Banner: 1,038 words, 0 repeated — the scripts door's Delta Round 7 figures.)
- **0** bare ten-digit runs; **0** retired claim strings; **0** telephone hits under `main`'s
  own pattern.
- **The trailer is exactly the two lines this session is required to end on:**
  ```
  Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
  ```
  Landings A and C carry the same two trailers in the other order and with `Co-authored-by`
  lowercased; git trailer keys are case-insensitive and order-free, so this is **correct**,
  not a divergence.
- **Subject:** *"evidence: the verification campaign's own records land, and two landed files
  gain a dated append"* — 96 characters; `scripts/land.sh` cuts to 60 for the branch name,
  which the scripts door drove and found lands.

---

## §8 — THE LOG ENTRY (the `PY2` / `PYENTRY` heredoc), CLAIM BY CLAIM

Extracted from the window and read as text; **byte-identical across the mid-door window
change** (block sha `9dbd1c3b62ffaacf` in both versions).

| the entry's claim | verdict |
|---|---|
| header type `· landing` | **VALID ON TODAY'S `main`** — `tools/session.py:2493` reads `LOG_TYPES = ("pause", "resume", "landing")`. Landing A added `landing`; before it this entry's type would have been the unnamed one. **The entry depends on a cure that has landed** |
| *"**commit** `%s` — `git rev-parse --short HEAD` at the moment this entry was written, on `main`"* | **TRUE** — derived at run time, not typed |
| *"the register of the canon's promises, the matrix that tried them at their edges, the enforcement audit and the independent door that refused three of its six findings"* | **TRUE** — 6 findings, 3 OVERSTATED |
| *"the continuity door, four executed runtime edge cases, a cold boarding exam, a resume exam"* | **TRUE** — `edge-cases.md` is *"four cases, executed"*; the two exams are the two remaining documents |
| *"and every raw artifact those documents were written against"* | **TRUE of the 25 staged**, with the honest exception the README itself states: the two `MATRIX.md` globs, one of which resolves to nothing. The entry does not claim completeness beyond what landed |
| *"Its own README declares per file what each one says about its own hand and refuses to guess where a file declares nothing"* | **TRUE** — driven, §6 |
| *"both directories re-derive their own counts through the shared generators rather than being told what they hold"* | **TRUE of the mechanism**; see **A-2** on *"shared"* for the captures half |
| *"Two landed files gain a dated append and neither loses a line"* | **TRUE** — prefix proofs, §3a |
| *"a correction naming the one corroborating leg of its check C9 that was void on the day it was written, because it took `today` on the local clock while the filename it predicted is minted on UTC"* | **TRUE** — and this phrasing is **more careful than the banner's**: it says the leg *took today on the local clock* and that the filename *is minted on UTC*, without asserting which filename the leg named. See **A-1** |
| *"Both appends are proven append-only by byte prefix rather than by a deletion count, which is the only test a line rewritten and re-added in order cannot pass."* | **TRUE** |
| *"Nothing landed before this is reverted and no landed line is edited."* | **TRUE** |
| *"that check's verdict stands on its primary grounds, which the correction re-drove"* | **TRUE** — I re-drove them: `cmp` byte-equal, `cases_run: 13`, `ran_at` frozen |
| *"one marked redaction, a ten-digit review id dotted after its fifth digit … and it declares the redaction in its own text rather than editing the note the file already carried"* | **TRUE** — one distinct dotted id in the section; the landed note is inside the untouched prefix |
| *"Every promise standing NOT VERIFIED still stands so — nothing here was driven on another machine, in Cursor or Windsurf, or in any cloud harness."* | **TRUE** — `READINESS.md` and `MATRIX.md` Theme 4 |
| *"The door reports of the cure landing and of the manifest landing are still being written and ride a later landing; each needs a row in the shared provenance before its own window will run."* | **TRUE** — six such reports are among the twelve held back, all six already declared |
| `FLOOR = 445` against a re-measured 451 | **NOT VACUOUS** — 6 words of headroom on a static literal; the comment names the earlier guessed floor and tells the next hand to re-measure. The scripts door drove `451 words` on three fresh clones and again in Delta Rounds 3–8. **Above its floor** |
| the entry's own duplication check | runs **before** the write, and refuses rather than writing and then complaining. **Correct shape** |

**Every claim in the log entry is true, and the entry is at or above its measured floor.**

---

## §9 — THE UNIVERSALS AND THE STRIP RULE

| universal | driven |
|---|---|
| *"**No landed line is edited.**"* | **HOLDS** — 38 adds are absent from `main`; the 2 edits are byte-prefix appends. The fill refuses if the edited set is anything but those two |
| *"every one is a verbatim record whose subject is that shape"* (the 3 token files) | **HOLDS** — all three are records about the token shape, not templates |
| *"0 occurrences of either retired claim string"* | **HOLDS over all 40 files**, and over the banner and the message |
| *"0 telephone hits over the package"* | **HOLDS over all 40 files** |
| *"the only address that survives the register"* | **HOLDS** — enumerated, not sampled: 3 pinned occurrences, 0 others |
| *"each placed by the shared generator's own prefix rules"* | **HOLDS today** — carried with the scripts door's N-i hedge (four copies agree; not extraction) |
| *"Both READMEs re-derive their own counts"* | **HOLDS at the mechanism level**; pre-conditions re-driven at `4133a2b` |
| *"It closes no promise that stands `NOT VERIFIED`"* | **HOLDS** |
| *"Neither is fixed"* (the glob and the uncited artifact) | **HOLDS** — `MATRIX.md`'s staged bytes are `cmp`-identical to the campaign source per the code door, and I confirmed the two globs still resolve as stated |

**THE STRIP RULE — HOLDS.** I grepped the banner and the message for every forbidden class
and read each hit in context:

- **No sentence about the drafts.** The words `draft`, `fill`, `marker`, `as-doored`,
  `snapshot` appear **zero** times in either file.
- **No sentence about a door's refusal as process.** The only `refus*` hit in either file is
  *"the independent door that refused three of its six findings"* — a description of a
  **landed record's content**, not of this landing's own doors. No `CODE REFUSED`,
  `SCRIPTS REFUSED`, `DELTA`, `cured`, `round` anywhere.
- **`banner door` appears once** in each, as `` `banner-door-ruling` (banner doors) `` — the
  **name and generator-assigned kind of a report joining `evidence/doors/`**. That is the
  landing's content, not a sentence about this landing's banner door.
- **No sentence about the coordinator's conduct.** No first person, no `I`, no `coordinator`,
  no `maker`.
- **`the window` appears twice** in each, describing the landing mechanism
  (*"the window that writes `evidence/doors/README.md`"*, *"the window drives them again
  before it copies a byte"*) — the same species of sentence landings A and C's own messages
  carry (*"the fill checks the package … and the window checks again"*). **Allowed.**

**Draft fidelity, driven:** every non-blank line of `banner-evidence-draft.md` starts with
`>`; **8 draft paragraphs → 8 banner paragraphs**; **every literal span survives verbatim and
in order** (0 missing, 0 reordered); **0** surviving `> ` prefixes; **0** surviving markers in
either output; the banner opens `**⟢`.

---

## §10 — WHAT THE TWO DOORS VERIFIED, AND WHETHER THE BANNER CLAIMS MORE

I read both reports whole, including every advisory, nit and hedge.

**Code door** (`3cb728241738506d`, 732 lines) — `CODE REFUSED` on FINDING 3-A, then
`CODE SAFE` after the README's two sentences were cured. Its final state measures the package
at **614,344 bytes** with `evidence/verify/README.md` at `6cac9fd7bda45923…` — **exactly the
bytes staged now.** Its eight checks all PASS. It records that the maker's `585,013` is the
full-window figure and the package alone is `567,533`; **the banner states neither**, so no
inlined-size claim is exposed.

**Scripts door** (`b7bf87e9d39289aa`, 1,320 lines) — round 1 `SCRIPTS REFUSED` (F-A, F-B,
F-C), then eight DELTA ROUNDS ending `SCRIPTS SAFE`. Its last-round identities are the ones on
disk: fill `c0004517cdeab6e6`, drafts `c35f4846aeb9b1c9` / `677f9d55d54f31fe`, window
`d1ed1979a5687358` (since superseded by `73351d86a33acbeb`, §0). **`SPLITBYTES` and `MSGDIGEST`
have moved since its rounds** (1,361,667 → 1,420,501 → **1,455,438**; `f5175a7f68e69478` →
**`af4576ef4b5a3fc3`**), which is expected — the drafts gained the `D132MAIN` binding after
Delta Round 6 and the held-back reports keep growing. **I re-derived both from today's bytes
and both agree with the banner.**

**Where the doors hedged, I carry the hedge rather than promoting it:**

- **N-i** — the prefix rules are four agreeing copies, not one extraction. Carried into §5.
- **N-e / Delta Round 6** — `PROBEREDACTIONS` is a guard verdict (`1`/`−1`), not a count, and
  the banner types the numeral *"one marked redaction"* beside it. The scripts door
  recommended binding it or dropping it and said plainly *"None of these is a wrong number."*
  **I drove the underlying fact independently: exactly one distinct dotted id in the appended
  section. The typed numeral is true.** Recorded as **A-7**, not a ground.
- **F-9** — the message is not re-wrapped; 4 lines over 92 characters. Carried, not blocking.
- **The placeholder-exemption soft spot (§5)** — the banner declares the exemption's
  population (3 files, named) rather than hiding it. **Correct disclosure.**

**The banner claims nothing the two doors did not verify**, and in three places it claims
**less**: it states no inlined-diff size, no `fix_plan` line count and no captures-README row
count — three figures that moved between door rounds and would have gone stale in the banner.

---

## §11 — ADVISORIES. NONE IS A GROUND.

**A-1 — the D-132 paragraph attributes to the struck leg the filename it did *not* name.**

> *"The record's own commit is `2026-08-26T03:47:33+05:30`, which is `2026-08-25T22:17:33Z`,
> so the filename that leg predicted was `the-62-2026-08-25.json`"*

The leg's own words name `the-62-2026-08-26.json` as the absent file. The correction's own
sentence is unambiguous and different: ***"A re-fire then would have written
`the-62-2026-08-25.json`"***. Two readings of the banner survive, and I name the competitor
rather than picking one silently: (i) *the filename the leg's own quoted formula yields once
the clock is supplied* — which the `so` forces and which is **true**; (ii) *the filename the
leg wrote down* — which is `2026-08-26` and would make the clause **false**. The appositive
that follows (*"a file that already existed, and the very file the same sentence's `cmp` is
about"*) can only be `the-62-2026-08-25.json`, so a reader is not led to the wrong file.
**Reading (i) is the one the sentence's grammar supports, and it is true.** The log entry's
phrasing (§8) avoids the ambiguity entirely. Worth one clause if the banner is re-filled;
**not a ground**, because no reader reaches a false fact by it.

**A-2 — *"the shared generators"* is exact for one of the two.** `PYDOORS` is genuinely
shared: the window `sed`-extracts it at run time from `build/free-tree-window-ceremony.sh`,
`ast.parse`s it, and refuses if the extraction is empty. `PYCAPS` is **not** extracted — it is
an inline copy of `build/free-tree-window-proof.sh`'s block **with fixes**, disclosed in the
window's own comment (*"WITH ONE FIX"*) and in the maker's deviation 5 (*"two fixes"*), and
the upstream shared copy **refuses on today's tree** (its anchor regex requires a trailing
period that `main`'s README no longer carries). The load-bearing claim — that both READMEs are
**re-derived rather than hand-typed** — is **true of both**. *"Shared"* is a provenance
adjective that is exact for the doors half and loose for the captures half. **Not a ground.**

**A-3 — *"each promise's own sentence and hedge"*.** `PROMISES.md` frames itself this way in
its own head, and the banner echoes the record. But `MATRIX.md` measures **38 of the 105 with
no hedge**, and a promise without one carries no hedge line (`P2` has none; `P1` carries
*"hedge: none found"*). The register is a register of sentences with hedges **where the canon
states one**. **Not a ground** — it is the landed record's own self-description, and the
banner does not claim a hedge count.

**A-4 — the banner does not say that landing A already carried this campaign's cures.**
*"What that order produced had been living outside version control ever since. It lands."*
reads, in the paragraph's own frame, as being about the **evidence** — which is true. Landing
A's message says so explicitly from the other side (*"the campaign's own report … rides a
later landing"*), and A's banner sits above this one in `fix_plan.md`, so a reader of the file
is not misled. **Not a ground**, and the `2961a1f` disclaimer carries the weight that matters.

**A-5 — *"the 3 no-reply commit trailer"*** reads as a count substituted into an article slot.
The facts are right (3 occurrences, one address, one tree). Cosmetic.

**A-6 — `evidence/verify/README.md`: *"`READINESS.md` says the opposite in its first line."***
The file's first line is its `#` title; the sentence meant is *"Ready on this machine, in this
harness, now. Not verified anywhere else."* at line 8, under `## The answer`. **The substance
is exactly right**; only the locator is loose. Neither a count nor a command, so it does not
touch §6's clean sheet. The banner does not repeat the locator.

**A-7 — *"carries **one marked redaction**"* is a typed numeral beside an unused measurement**
(`PROBEREDACTIONS`), which the scripts door named in Delta Round 6. **I drove the fact
independently and it is true.** The marker as it stands is a guard verdict, not a count, so
substituting it would not improve the sentence — which is what that door concluded too.

**A-8 — `SPLITBYTES` and `SPLITCOUNT` are unbound.** The pins bind the 40 staged files and
`main`; nothing binds the held-back reports, which are actively being written. `1455438` was
true at the fill and still true at 04:51 when I measured it.

> **A-8 WENT LIVE AT 04:51:58 AND IS NO LONGER AN ADVISORY. IT IS THE GROUND. SEE §13.**

---

## §12 — CUSTODY AND ACCOUNTING

- **Founder's checkout:** `/Users/deepankerseth/Work/Libration AI Platform` — `4133a2b`,
  `main`, `git status --porcelain --untracked-files=all` → **0**, at open **and** at close.
  **Cloned from; never run against; never written.**
- **`build/free-tree-window-evidence2.sh` was never executed**, with or without a dry run.
  The fill was run **once, without `--write`**, against my clone.
- **No sealed or never-open path was opened.** No `sheets/`, no `exchange/founder-lane/`, no
  `exchange/sealed-lane/`, no `DOSSIER*`, no `crucible/ANSWERS*`, no `.env`, no
  `~/Work/Libration Docs`. No key, token or person datum is printed here; the two retired
  claim strings appear nowhere in this report; the one ten-digit id is written dotted.
- **No model call. No GitHub post.** Nothing was written under the real `build/` except this
  report. **No `__pycache__` and no `.pyc` under `build/evidence2/`** — checked; I created
  none.
- **Worker id 913 throughout**, mine alone; no other worker's container was touched.
- **Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bdoorB1/`, removed at the close.
- **Claims driven: 136**, and here is the split beneath the headline rather than the headline
  alone:

  | where | driven |
  |---|---|
  | §0 objects and digests measured | **8** |
  | §1 the three bindings | **3** |
  | §2 markers and numbers | **23** |
  | §3a append prefix proofs | **2** |
  | §3b the D-132 correction's legs | **11** |
  | §4 guard runs (`test_fictional_register`, `test_corpus`) | **2** |
  | §5 banner sentences, ¶1 / ¶2 / ¶3 / ¶4 / ¶7 / ¶8 | **6 + 3 + 7 + 10 + 6 + 10 = 42** |
  | §6 counts and commands in the authored README | **19** |
  | §8 log-entry claims | **17** |
  | §9 universals | **9** |
  | **total** | **136** |

  ¶5 and ¶6 of the banner are driven in §3a/§3b/§3c and are counted there, not twice. The
  land message (§7) carries the banner's claims re-cut and is checked as one object against
  the banner's integer set, its trailer, its duplication splice and its guard sweeps.
- **Claims refused: 3** — all three in banner ¶4 and repeated verbatim in the land message:
  the held-back **count**, the held-back **byte figure**, and the **twelve-name enumeration**
  beneath them. All three were true at the fill and at my 04:51 measurement and are false at
  04:57. Enumerated with their true values in **§13**.
- **Advisories: 8** (A-1 … A-8), of which **A-8 is no longer an advisory** — it named this
  exact risk before it fired, and §13 is that risk having fired. The remaining seven are
  cosmetic or carried hedges and none is a ground.
- **Claims that survive the cure unchanged: 133 of 136.** Re-measured after the split moved:
  `PKGDIGEST` `df4f7af92ca64f63`, `MAINSHA` `4133a2b`, `PKGBYTES` 614,344, `DOORSNOW` 52 and
  all 40 pins — **none moved**. A re-fill touches the three split markers and `MSGDIGEST`
  only.
- **Guards run by me:** `test_fictional_register` **`Ran 12 · OK`**, `test_corpus`
  **`Ran 53 · OK`**, worker 913, on a fresh clone of `4133a2b` with the package applied.

---

---

## §13 — THE REFUSAL. THE BANNER'S HELD-BACK FIGURES WENT STALE WHILE I DOORED, AND NOTHING REFUSES.

**Appended 2026-09-11 04:57. Nothing above this heading is changed except two pointers into
this section (the two `SPLIT` rows in §2 and advisory A-8), added so a reader of either does
not stop there. Everything else in this report stands as measured.**

### What moved, and when

| clock | `SPLITCOUNT` | `SPLITBYTES` | what happened |
|---|---|---|---|
| at the fill | 12 | 1,455,438 | the banner was rendered from these |
| **04:51:21** — my §2 measurement | **12** | **1,455,438** | **agreed with the banner; I recorded it as TRUE** |
| **04:51:58** | — | — | `build/evidence5/pkg/evidence/doors/records-door-148.md` written, **52,956 B** |
| **04:56:28** | — | — | `build/evidence3/pkg/…/scripts-door-evidence2.md` grew 75,492 → 81,985 B |
| **04:57:44** — my re-measurement | **13** | **1,514,887** | **the banner is now false on both** |

**I did not infer this; I re-ran the maker's own fill against a fresh clone of `4133a2b`,
without `--write`, at 04:57.** It derives, from its own glob and walk:

```
SPLITCOUNT   13
SPLITBYTES   1514887
SPLITNAMES   … `records-door-147`, `records-door-148`, `scripts-door-cure` …
MSGDIGEST    69146b58977c3250
```

### The three claims that are now false

**1.** Banner ¶4 and the land message: ***"12 more are deliberately held back"*** →
**13**. `records-door-148.md` is staged in `build/evidence5/pkg/evidence/doors/`, is
**declared** in `doors-provenance.py` as `door` (which now holds **65** entries, up from 64),
and the fill's own cross-checks confirm it is cleanly in the split and not in this landing.
It is a held-back report by every test the fill applies. **The banner's count omits it.**

**2.** Banner ¶4 and the land message: ***"1455438 bytes between them"*** → **1,514,887**.
Short by **59,449 bytes**.

**3.** The banner presents the twelve as an **enumerated, complete list** — twelve names
between the count and the byte figure. **`records-door-148` is missing from it.** An
enumeration offered as the split beneath a headline count is the one shape a reader is
entitled to treat as exhaustive; this campaign's own law is that a headline count must
enumerate the N beneath it.

### Why nothing catches this, which is why it is a ground and not an advisory

I traced every binding that runs between here and the commit:

| binding | binds | catches this? |
|---|---|---|
| the pins' 40 lines | the staged package | **no** — the package did not move; I re-hashed all 40 and they still match the pins exactly |
| the pins' `main` line | live `main` | **no** — still `4133a2b` |
| `PYPIN`: doored banner carries the pins' digest | `df4f7af92ca64f63` | **no** — unchanged |
| `PYPIN`: doored banner carries `main`'s short sha | `4133a2b` | **no** — unchanged |
| `PYPIN`: doored banner carries the land message's digest | `af4576ef4b5a3fc3` | **no** — the message on disk still hashes to exactly that. **The banner and the message are still consistent with each other; they are both stale against the tree** |
| the window's PHASE-1 walks | the package, the appends, the guards, the anchors | **no** — none of them reads `build/evidence*/pkg` |

**The window would run this to `READY` and land a banner that miscounts its own backlog by one
report and by 59,449 bytes.** The fill is the only thing that reads the split, and the fill
does not run again before the window.

### This is a named species, and this campaign has treated it as blocking twice

- The cure landing's **F-13** — *"the banner's numbers are not bound to the package, and I
  watched them go stale"* — was ruled **BLOCKING** by that door.
- The scripts door's **F-D** on this very landing — a marker that rendered a true value at
  fill time and a false one at door time — was **`SCRIPTS REFUSED`**, and was cured only by
  re-rendering.

This is the same shape with a plainer failure mode: F-D needed a reader to know that
`68f5d7a` was not the campaign's base, whereas this one is a count a reader re-runs in one
command and finds wrong.

**The banner was TRUE when it was filled.** This is staleness, not fabrication, and I say so
plainly — the maker measured correctly and the campaign kept writing. But a banner is a
landed record, and a landed record that a reader can falsify with one `find` is not a record.

### The cure, and it is one command

```
python3 build/fill-banner-evidence.py --write
cp build/banner-evidence2.txt   build/banner-evidence2-as-doored.txt
cp build/land-msg-evidence2.txt build/land-msg-evidence2-as-doored.txt
```

Then re-door. **Nothing else moves**: I re-measured `PKGDIGEST` (`df4f7af92ca64f63`),
`MAINSHA` (`4133a2b`), `PKGBYTES` (614,344), `DOORSNOW` (52) and the 40 pins after the split
moved — **all unchanged**. Only the three split markers change, and `MSGDIGEST` with them
(`af4576ef4b5a3fc3` → `69146b58977c3250`, because the message carries the same three). Every
other verdict in this report stands and does not need re-driving.

### And the structural point, which one re-fill does not fix

The split moved **twice in six minutes** while I doored, and the scripts door watched it move
from 342,734 to 1,361,667 to 1,420,501 to 1,455,438 across its own rounds. **A re-fill now can
go stale again before the window opens.** Two durable answers, neither of which I am the hand
to choose:

1. **Bind it.** Extend the pins with a second block over the held-back set — a
   `<sha256>  <path>` line per file, digested into the banner the way the package's is — so a
   moved byte in the backlog **refuses** instead of going quiet.
2. **Or stop counting it.** The held-back set is not part of this landing. The banner could
   name *which reports* are held back and *why*, and drop the count and the byte figure — the
   two facts that cannot be true for longer than the campaign is idle.

Either closes the class. The re-fill above closes today's instance.

---

## THE VERDICT

**Everything I drove is right, and one thing has since gone wrong.**

The banner's three bindings re-measure to the bytes it carries: pins digest
`df4f7af92ca64f63`, `main` `4133a2b`, land message `af4576ef4b5a3fc3` — and the land message
on disk **is** the rendered message, so nothing sits between the digest and the commit. Both
appends are strict byte prefixes of `main`'s bytes, and the D-132 correction's every factual
leg — the `run62.sh` template, the commit's own clock, the UTC conversion, the file that
already existed, the `a278670` attribution, the nine-hour gap, TEST 3's two quotes — is exact;
I re-drove C9's primary grounds myself and they hold. The redaction is one distinct dotted id,
forced by a guard I drove against the pattern rather than believed. The guards are green over
the applied tree by the repository's own tests, not by a regex of mine. The README this
landing wrote is right on **every count and every command**. The banner describes no cured
defect as open, claims no cure it does not carry, names the literal `2961a1f` its records were
measured against, and states **less** than the doors verified in the three places where a
figure would have gone stale. The banner and the message carry an **identical set of standalone
integers**, so they cannot disagree with each other — and today that is the problem, because
**they are wrong together.**

**I refuse on §13.** Three claims in ¶4 of the banner, repeated verbatim in the land message,
are false as of 04:57 today: the held-back count (**12**, actually **13**), the held-back byte
figure (**1455438**, actually **1514887**), and the twelve-name enumeration offered as the
split beneath that count (**`records-door-148` is missing**). No binding between here and the
commit catches any of the three, and the window would land them. They were true when the fill
ran; the campaign wrote a thirteenth report at 04:51:58 and nothing told the banner.

**One command cures it, and every other verdict in this report survives the re-fill
unchanged.** I would clear this banner the moment it is re-filled and re-doored — and I would
say, in the same breath, that a figure which moved twice in the six minutes I spent writing
this ought to be bound to the pins or dropped from the banner, because the next hand will not
be dooring at the minute it moves.

BANNER REFUSED

---

## DELTA ROUND — 2026-09-11 05:04 IST

Same door, `claude-fable-5-1`, maximum effort, worker **913**. Founder's checkout
`/Users/deepankerseth/Work/Libration AI Platform` — cloned from, never run against, never
written; `4133a2b`, `main`, **0 dirty** at open and close. The window was not executed; the
fill was run once, **without `--write`**, against a fresh clone. Scratch created and removed.

### Identity, as given and as measured

| object | given | measured | bytes |
|---|---|---|---|
| `build/banner-evidence2.txt` | `45f6e5a42292e5c4` | **`45f6e5a42292e5c4`** | **6,622** |
| `build/land-msg-evidence2.txt` | `20aac60c8e840a1a` | **`20aac60c8e840a1a`** | **5,745** |
| `build/evidence2-package-pins.txt` | `da658e0386800da8` | **`da658e0386800da8`** | unchanged |
| `build/banner-evidence-draft.md` | `f570d9bde34252ba` | **`f570d9bde34252ba`** | — |
| `build/land-msg-evidence-draft.txt` | `912b9e6b453d9209` | **`912b9e6b453d9209`** | — |
| `build/free-tree-window-evidence2.sh` | `73351d86a33acbeb` | **`73351d86a33acbeb`** | — |
| `build/fill-banner-evidence.py` | `c0004517cdeab6e6` | **`c0004517cdeab6e6`** | — |

**All seven as given.**

### §13's three refusals — CURED AT THE ROOT, not restated

The banner and the land message **no longer quote the held-back count, byte figure or names
at all.** Driven by exhaustive grep over both files for every value the growing set can take:
`1455438`, `1514887`, `1420501`, `1361667`, `12 more`, `13 more`, and each of the
thirteen report basenames — **0 hits in the banner, 0 hits in the land message.** The three
markers are gone from both drafts, and the fill now reports
`measured but unused in either draft: ['D132NEW', 'PROBENEW', 'PROBEREDACTIONS',
'SPLITBYTES', 'SPLITCOUNT', 'SPLITNAMES']` — the three are measured, printed for a door, and
bound to nothing. **This is the right cure and it is the stronger of the two §13 offered:**
the numbers that could not stay true were dropped rather than re-rendered.

**The two replacement sentences, quoted and driven:**

> **Banner:** *"More door reports are deliberately held back — the ones staged for the later
> evidence landings, which count and size them in their own banners because their sources are
> still growing as their doors append rounds — because the records door reads the whole diff
> inlined and refuses above its own cap, and one landing's worth of reports per landing is
> what the campaign has always done."*

> **Message:** *"More door reports are deliberately held back (the later evidence landings
> count and size them in their own banners, since their sources still grow as their doors
> append rounds): the records door reads the whole diff inlined and refuses above its own
> cap, and one landing's worth of reports per landing is what the campaign has always done."*

**TRUE AND STABLE.** Every clause is either a standing fact or a disclosure:

- *"More door reports are deliberately held back"* — **TRUE**: 13 staged under
  `build/evidence3|4|5/pkg`, all declared in `doors-provenance.py` as `door`, none of them in
  this landing's package. **No cardinality is asserted**, so no arithmetic can go stale.
- *"the ones staged for the later evidence landings"* — **TRUE**, and it is the same
  population the fill's own glob walks.
- *"which count and size them in their own banners"* — the correct place for those figures: a
  landing's banner counts its **own** package, which its pins bind.
- *"because their sources are still growing as their doors append rounds"* — **TRUE, and I
  watched it happen**: `records-door-148.md` appeared at 04:51:58 and
  `scripts-door-evidence2.md` grew at 04:56:28, inside the six minutes of §13. This sentence
  now **discloses the very instability that produced my refusal**, which is better than a
  number that hides it.
- *"the records door reads the whole diff inlined and refuses above its own cap"* — carried
  from the previous round as a **reason, not a measurement**, unchanged in status.

**Stability, stated as a property rather than a hope:** the two sentences contain **no
quantity derived from the held-back set**. The set can gain a report, lose one, or grow by a
megabyte and neither sentence moves. That is what makes this a cure and not a re-render.

### `SPLITLANDINGS` — re-derived by my own glob

`ls -d build/evidence*/pkg` minus `evidence2` → **3**: `evidence3`, `evidence4`,
`evidence5`. The fill derives **3**. Both files carry *"staged for the next 3 evidence
landings"* exactly once. **AGREES.**

*Carried, not a ground:* `SPLITLANDINGS` is the one live marker still read off that glob. It
moves only when a whole new `build/evidence<N>/pkg` package is created — a far slower and
far more deliberate event than a door appending a round, and the scripts door's Delta Round 6
drove that the glob does reach a package added later. **A fourth package before the window
opens would stale this `3`.** It is one integer with a coarse trigger, where the cured three
were fine-grained and moved twice in six minutes.

### The three bindings, re-measured on the new bytes

| binding | my command | my value | the banner's span | found |
|---|---|---|---|---|
| pins digest | `tail -n +2 …pins.txt \| shasum -a 256` | **`df4f7af92ca64f63`** | ``pins digest is `df4f7af92ca64f63``` | **1×, UNCHANGED** |
| `main` | `git rev-parse --short main` | **`4133a2b`** | ``on `main` at `4133a2b``` | **1×, UNCHANGED** |
| land message | `shasum -a 256 build/land-msg-evidence2.txt` | **`20aac60c8e840a1a`** | ``land message is `20aac60c8e840a1a``` | **1×, NEW AND CORRECT** |

The fill's rendered `MSGDIGEST` is **`20aac60c8e840a1a`** — the same value the file on disk
carries and the same the banner names. **The message on disk is still the rendered message.**
All three anchored in the sentence form `PYPIN` searches for.

### Integer sets — still identical, and two integers are gone from both

```
0×2 1×1 2×3 3×4 05×2 9×1 17×1 25×1 35×1 38×1 44×1 46×1 47×1 52×1 68×1 2545×1 8012×1 614344×1
```

**Identical sets AND identical multiplicities** between banner and message. `12` and
`1455438` — the two integers §13 refused — **are absent from both.** The banner and the
message still cannot disagree with each other on a number, and now neither carries a number
that anything outside the pins can move.

### Strip rule, retired strings, markers — RE-RUN

| test | banner | message |
|---|---|---|
| surviving `__MARKER__` tokens | **0** | **0** |
| retired claim strings (both, from `test_corpus.py`'s own tuple) | **0** | **0** |
| bare ten-digit runs under `main`'s `PHONE` minus `ALLOWED_PHONE` | **0** | **0** |
| duplication splice | 1,051 words, **0 repeated** | 900 words, **0 repeated** |
| `draft` / `coordinator` / `maker` / `DELTA` / `as-doored` / `snapshot` / `cured` / first person | **0 each** | **0 each** |
| `refus*` | **1** — *"the independent door that refused three of its six findings"*, a landed record's content | **1**, same |

**The strip rule holds.** The one `refus*` hit is the same allowed one as the previous round.

**Draft fidelity on the new drafts:** every non-blank line of `banner-evidence-draft.md`
starts with `>`; **8 draft paragraphs → 8 banner paragraphs**; **every literal span survives
verbatim and in order** (0 missing, 0 reordered); the banner opens `**⟢`.

### The other 133 verdicts — CARRY BY DIGEST

**The pins are byte-identical (`da658e0386800da8`), so all 40 staged files are unmoved.**
Everything I drove against those bytes carries without re-driving: §2's markers, §3a's two
byte-prefix proofs, §3b's eleven correction legs, §3c's redaction, §4's two guard runs, §6's
nineteen README counts and commands, §9's universals.

**Files I re-read this round**, in full or in the spans named:

| file | why | result |
|---|---|---|
| `build/banner-evidence2.txt` | **new bytes** — read whole | 21 previously-verified claim spans each still present **exactly once**; only ¶4's held-back clause changed |
| `build/land-msg-evidence2.txt` | **new bytes** — read whole | same, in its prose form |
| `build/banner-evidence-draft.md` | **new bytes** | strip rule + span fidelity re-driven |
| `build/land-msg-evidence-draft.txt` | **new bytes** | rendered output re-derived from it by the fill |
| `build/evidence2-package-pins.txt` | to confirm the package did not move | **unchanged**, 40 pins + the `main` line |
| `build/free-tree-window-evidence2.sh` (`PY2` block) | the log entry lives here | **`9dbd1c3b62ffaacf` — byte-identical to the block I drove in §8**, and it carries **0** occurrences of any held-back count, byte figure or report name |
| `build/fill-banner-evidence.py` | to confirm the markers are unbound, not re-valued | **unchanged**; the three now print in the unused list |

**§8's log entry needs no re-drive**: its template did not move, and it never quoted the
held-back set — its only sentence on the subject is *"The door reports of the cure landing and
of the manifest landing … ride a later landing; each needs a row in the shared provenance
before its own window will run"*, which names **kinds, not counts**, and which I drove true in
§8 and re-confirmed above (all such reports declared).

### Accounting

- **§13's three refusals: 3 of 3 CURED**, at the root — the unstable quantities are removed
  from the banner, the message and both drafts, not re-rendered.
- **Bindings: 3 of 3 re-measured on the new bytes.** `PKGDIGEST` unchanged, `MAINSHA`
  unchanged, `MSGDIGEST` new and correct.
- **`SPLITLANDINGS` re-derived by my own glob: 3.** Agrees.
- **Integer sets identical**; the two refused integers absent from both.
- **Strip rule, retired strings, markers, duplication, draft fidelity: all re-run, all clean.**
- **133 of 136 verdicts carry by digest**; the 3 refused are cured; **0 new findings.**
- **Advisories:** A-1 … A-7 carried unchanged, none a ground. **A-8 is closed** — its subject
  no longer appears in the banner. One new carried note, above: `SPLITLANDINGS` is the last
  live marker read off the `build/evidence*/pkg` glob.
- **Custody:** founder's checkout `4133a2b`, **0 dirty**, cloned only. Window never executed.
  No sealed or never-open path opened. No key, token or person datum printed; the two retired
  claim strings appear nowhere in this report; the one ten-digit id is written dotted. No
  model call, no GitHub post. **No `__pycache__` and no `.pyc` under `build/evidence2/`.**
  Worker 913 throughout. Scratch removed.

The banner now states what is true and stops where it stops being able to stay true. Every
number it still carries is bound — to the pins, to `main`, to the message, or to the landed
tree — and the one it dropped was the only one nothing could bind.

BANNER SAFE
