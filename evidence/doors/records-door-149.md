# Records door — pull request #149, "the evidence landing" (landing B1)

**Door:** records door (§4.7), independent of the coordinator, the maker and the three doors that judged this package.
**Model:** Claude Fable 5.1 (`claude-fable-5-1`). **Effort:** maximum.
**Pull request:** `librationhq/platform#149` · head `3c45d8e494d7335449729f35151af7305ede349e` · base `main` at `4133a2ba9277685e4ee6d96872cda6ae48d4302f`.
**Judged by:** §4.7 of `exchange/THE_HANDOFF.md`, read from `main`. **This landing does not touch that file** — proved below — so `main`'s text is the mandate without qualification.
**Read from:** the founder's checkout at `/Users/deepankerseth/Work/Libration AI Platform`, read-only throughout — `git show`, `git diff`, `git log`, `git ls-tree`, `git rev-list`, `git rev-parse`, `git status`, `git reflog`, `git stash list` only. No branch changed, no pull, no stash, nothing written. The campaign directory was read; the only file I wrote anywhere is this one, plus scratch under `~/.claude/jobs/b731f75e/tmp/rdoorB1/`, now removed.
**GitHub:** `gh pr view`, `gh api` GETs, `gh run view --log`, `gh variable list`. Nothing posted, no review, no comment, no merge.
**Convention:** every id of ten digits or more carries a middle dot after its fifth digit, so the repository's own fictional-register guard does not read it as a telephone number. sha256 and tree digests are written **whole** — `PHONE` is bounded on both sides by a hex guard, and a dot inside a digest would corrupt the one thing here whose byte-exactness matters most.

---

## §4.7 is `main`'s text, and this landing leaves it alone

```
$ git diff --stat main 3c45d8e -- exchange/
(no output)
$ git diff --name-only main 3c45d8e | grep '^exchange/'
(no output)
```

No path under `exchange/` is in the diff, so `exchange/THE_HANDOFF.md` is untouched. The mandate I applied is `git show main:exchange/THE_HANDOFF.md`, §4.7, literally. (The string `HANDOFF` does appear in the commit *message* and as `session/HANDOFF_LOG.md`; neither is that file.)

---

## Fact 1 — Shape — **HOLD**

### 1a · The diff touches exactly the expected paths, and nothing else

```
$ git show --stat 3c45d8e | tail -1
 44 files changed, 7789 insertions(+), 9 deletions(-)
$ git diff --name-status main 3c45d8e | cut -f1 | sort | uniq -c
  38 A
   6 M
```

**44 paths: 38 additions and 6 modifications.** The six modified are exactly the six the brief names — `fix_plan.md`, `session/HANDOFF_LOG.md`, `evidence/doors/README.md`, `evidence/captures/README.md`, and the two appended records `evidence/identity/harness/research/probe-best-after-ci.md` and `evals/records/door-d132-2026-08-26.md`.

```
$ git rev-list --parents -n 1 3c45d8e
3c45d8e494d7335449729f35151af7305ede349e 4133a2ba9277685e4ee6d96872cda6ae48d4302f
$ git rev-parse main
4133a2ba9277685e4ee6d96872cda6ae48d4302f
```

A single commit whose only parent is the declared base, so the branch diff and the commit diff are the same object and there is no second commit hiding a forty-fifth path.

### 1b · `fix_plan.md` is append-only, in the strict sense, and begins with the banner bytes

```
$ git diff --numstat main 3c45d8e -- fix_plan.md
102	0	fix_plan.md
$ git diff main 3c45d8e -- fix_plan.md | grep -c "^-[^-]"
0
```

Zero deletions is necessary, not sufficient — §4.7 also asks that **every base line is present in order**. I walked the base as a subsequence of the head:

```
base lines: 20696   head lines: 20798   matched in order: 20696   HOLDS
```

**Every one of the 20,696 base lines appears in the head, in order.** The 102 added lines are the whole of the change.

The insertion begins with the banner's own first bytes:

```
@@ -16,6 +16,108 @@ sorted; checked items are pruned once their proof is in the record.*
 
 ## Now (top unchecked item = next pass's work)
 
+> **⟢ 2026-09-11 · THE VERIFICATION CAMPAIGN ENTERS THE REPOSITORY, AND TWO
+> LANDED FILES GAIN A DATED APPEND.** 38 files are added and 2 landed files
```

### 1c · The inserted block is one blockquote directly under the `## Now` anchor

Of the 102 added lines, **100 begin `>`**, and they form **exactly one contiguous run** — one blockquote, no interior break, no second one. The remaining two are the trailing blanks that separate it from the previous banner, the file's existing shape:

```
added lines: 102   '>' lines: 100   blank: 2   contiguous '>' runs: 1
```

The insertion starts on the line after the single blank under the anchor. `## Now` occurs once in the file (the window's own anchor check).

### 1d · One appended `session/HANDOFF_LOG.md` entry, of type `landing`

```
$ git diff --numstat main 3c45d8e -- session/HANDOFF_LOG.md
41	0	session/HANDOFF_LOG.md
$ git diff main 3c45d8e -- session/HANDOFF_LOG.md | grep "^+## "
+## 2026-09-11T05:05:05+0530 · claude-code · landing
```

**Exactly one entry, and its type is `landing`.** The file at `main` is a strict byte prefix of the file at the head, so the entry is appended at the end and nothing above it moved. 451 words, the figure the window reported.

### 1e · The two appends are append-only **by byte prefix**, not by a deletion count

This is the strong test, and it is the one the landing claims. `git show main:<path>` is a strict prefix of `git show 3c45d8e:<path>` in both cases:

| path | numstat | base bytes | head bytes | strict byte prefix |
|---|---|---|---|---|
| `evidence/identity/harness/research/probe-best-after-ci.md` | **46 0** | 2,545 | 6,121 (+3,576) | **YES** |
| `evals/records/door-d132-2026-08-26.md` | **68 0** | 8,012 | 12,104 (+4,092) | **YES** |

Both base sizes are the banner's own figures (2545, 8012), and both deltas are the window's (+3576, +4092). A line rewritten and re-added in order would pass a deletion count and fail this; neither does.

### 1f · The 9 deletions, located, and whose hand made them

```
$ git diff --numstat main 3c45d8e | awk '$2>0'
7	3	evidence/captures/README.md
6	6	evidence/doors/README.md
```

**All 9 deletions are in the two `evidence/` READMEs, and nowhere else.** Every one is a count line, a table row or a sum that the **shared generators re-derive** from the directories as they stand after the copy — not landed prose edited by hand. Verbatim, the nine:

- `evidence/captures/README.md` (3): the whole-directory sentence (`91 files … 90 others`), the *"measured 2026-09-10"* attribution line, and the added-captures line (`34 added captures: 23 GREEN, 7 RED, 4 with no RESULT:`).
- `evidence/doors/README.md` (6): the `50 files … 23 written by the door itself` split sentence, the `50 files, measured 2026-09-10` headline, the `records doors | 17` and `banner doors | 19` table rows, the `17 + 19 + 6 + 1 + 4 + 3 = 50` sum, and the `50 lines, one per door file` recipe line.

The window capture names both rewrites as its own work — *"doors README re-derived: 52 files, 25 door / 10 coordinator / 17 unestablished"* and *"captures README: whole-directory sentence re-derived (92 files); section over 37 added captures"* — and the banner names the exception in the same paragraph that makes the claim (see **finding 5**).

---

## Fact 2 — The doored files are the doored bytes — **HOLD**

### 2a · All 40 pinned files hash to their pins at the landed commit

I re-derived every one: `git show 3c45d8e:<path> | shasum -a 256` against `build/evidence2-package-pins.txt`.

```
header: main  4133a2ba9277685e4ee6d96872cda6ae48d4302f
pin entries: 40
MATCHED: 40   MISMATCHED: 0
```

**Forty of forty, full 64-character digests, no exceptions.** The pins' first line names the base this landing declares, and `git rev-parse main` agrees.

The pinned set is exactly the landing's package: the 40 pinned paths are all in the commit, and the four commit paths not pinned are precisely `fix_plan.md`, `session/HANDOFF_LOG.md` and the two generator READMEs — the four the window writes rather than copies.

```
$ comm -23 <pinned paths> <commit paths>   →  (empty)
$ comm -13 <pinned paths> <commit paths>   →  evidence/captures/README.md
                                              evidence/doors/README.md
                                              fix_plan.md
                                              session/HANDOFF_LOG.md
```

### 2b · The three artifact digests the brief pins

| artifact | measured (first 16) | brief | bytes |
|---|---|---|---|
| `build/banner-evidence2.txt` | **`45f6e5a42292e5c4`** | `45f6e5a42292e5c4` | 6,622 |
| `build/land-msg-evidence2.txt` | **`20aac60c8e840a1a`** | `20aac60c8e840a1a` | 5,745 |
| `build/evidence2-package-pins.txt` | **`da658e0386800da8`** | `da658e0386800da8` | 4,629 |

All three equal the values the brief carries. Each doored snapshot is **byte-identical to its live file** — `banner-evidence2-as-doored.txt` also hashes `45f6e5a42292e5c4` and `land-msg-evidence2-as-doored.txt` also hashes `20aac60c8e840a1a` — so nothing drifted between the dooring and the window.

**One digest looks like a mismatch and is not.** The banner says *"the package's pins digest is `df4f7af92ca64f63`"*, which is not the pins file's own sha. It is the digest **of the 40 pin lines without the `main` header**, which is the banner door's stated recipe and the window's `PYPIN` marker:

```
$ shasum -a 256 build/evidence2-package-pins.txt          → da658e0386800da8…
$ tail -n +2 build/evidence2-package-pins.txt | shasum    → df4f7af92ca64f63…
```

Two digests of one file, both correct, each in its own register — the file digest for the artifact table, the pins-only digest for the banner. The window capture states both in one line (*"pins digest df4f7af92ca64f63, message 20aac60c8e840a1a, both in the doored banner"*).

### 2c · The banner in the tree is the doored banner, read back wrap-safe

The banner lands wrapped at 76 columns behind `> ` prefixes; the doored snapshot is unwrapped. I unwrapped the tree's copy — strip `> `, join runs of non-blank lines with a single space, keep paragraph breaks — and compared:

```
blockquote lines: 100   unwrapped paragraphs: 8   doored paragraphs: 8
UNWRAPPED-FROM-TREE == build/banner-evidence2-as-doored.txt  →  True
```

**Character for character, all eight paragraphs.** Read back wrap-safe, so no span that wrapped could be missed.

### 2d · The three doors' last verdicts, read from their own last lines

| door | report | rounds | last line |
|---|---|---|---|
| code | `doors/code-door-evidence2.md` (732 lines) | `CODE REFUSED` (:581) → **DELTA ROUND** | **`CODE SAFE`** |
| scripts | `doors/scripts-door-evidence2.md` (1,482 lines) | round 1 + **DELTA ROUNDS 1–10**, 11 verdicts | **`SCRIPTS SAFE`** |
| banner | `doors/banner-door-evidence2.md` (942 lines) | `BANNER REFUSED` (:770) → **DELTA ROUND** | **`BANNER SAFE`** |

Each refusal is cured and re-witnessed by the door that made it. The scripts door's ten delta rounds run 2026-09-10 23:25 IST to 2026-09-11 05:04 IST.

The scripts door's **last** round is the one that matches what landed, and it matches on every figure:

> *"**Happy path, clone of `main` at `4133a2b`:** rc **0**, **44 dirty**, `fix_plan` **+102 −0** … 451-word entry, doors README 52, captures README 37, pre-proof digest `fe3a51104c85fd1a` printed and matched, **0 temporaries and 0 pre-proof directories left**."*
>
> *"`banner` `89b30f3c13ba` → `45f6e5a42292`, `land message` `af4576ef4b5a` → `20aac60c8e84`, pins unchanged at `da658e038680` … they hash the same at my close as at my open."*

**+102, 44 dirty, 451 words, 52, 37, and all three landed digests** — the scripts door's closing measurement is the commit. (An earlier round's rehearsal row carries different figures; see **finding 4**.)

### 2e · The maker's deltas and the coordinator's recipe

`build/evidence2/MAKER-REPORT.md` (62,666 bytes) carries `# DELTA` (:440), `# DELTA 2` (:637), `# DELTA 3` (:786) and the coordinator's `## DELTA 4 — the recipe, corrected by the coordinator (2026-09-11)` (:978). DELTA 4 corrects §D8's recipe from one snapshot copy to two, because since the window's DELTA ROUND 4 the land message is bound the way the banner is. Its own words: *"Nothing above this line is edited; this section is appended."* The recipe it prints is the five-input window the scripts door drove.

---

## Fact 3 — Banner facts, sentence by sentence — **HOLD**, with the advisories at findings 1–3 and 5

Every figure below is re-derived here from the tree, the diff or a door's own text. The CI door marked several NOT VERIFIED because its brief gave it the diff and not the repository; I have the repository, so I close them.

### 3a · Paragraph 1 — shape, bytes, digests

| claim | measurement | verdict |
|---|---|---|
| "38 files are added" | 38 `A` | ✅ |
| "2 landed files are appended to" | 2 pure end-of-file appends, byte-prefix proved (1e) | ✅ |
| "**44 paths in all**" | `44 files changed` | ✅ |
| "614344 bytes of records" | **sum of the 40 pinned files, whole, at `3c45d8e` = 614,344** | ✅ — see **finding 2** |
| pins digest `df4f7af92ca64f63` | `tail -n +2 … \| shasum` (2b) | ✅ |
| "on `main` at `4133a2b`" | `git rev-parse main` = `4133a2ba9277…` | ✅ |
| land message `20aac60c8e840a1a` | `shasum -a 256 build/land-msg-evidence2.txt` | ✅ |
| "Both appends are proven append-only by byte prefix" | both strict prefixes (1e) | ✅ |
| "**No landed line is edited**" | 9 deleted lines, all generator-rewritten README counts | **loose, disclosed in the same sentence** — **finding 5** |

The 614,344 is the figure the CI door had to leave open ("no definition … not derivable from the diff"). It is exact, and its population is the 40 staged files whole. Two rival definitions do **not** produce it — 38 added files whole is 596,119; 38 whole plus the two append deltas is 603,787 — so the figure is well-determined even though the banner does not say which population it is over.

### 3b · Paragraph 3 — `evidence/verify/`

```
$ git ls-tree -r --name-only 3c45d8e evidence/verify/ | wc -l        → 35
                                     …/artifacts/ | wc -l           → 25
  top level: 10  (README.md + DOOR-continuity, DOOR-enforcement, ENFORCEMENT-AUDIT,
                  MATRIX, PROMISES, READINESS, cold-exam-claude, edge-cases, resume-exam)
```

**35 files = 9 documents + 25 raw artifacts + the README.** The README states it in its own words — *"**34 files besides this README, measured 2026-09-10** — 9 documents and 25 artifacts"* — and 34 = 9 + 25. **Its counts are true against the commit.** The claim "the independent door that refused three of its six findings" is at **finding 1**.

### 3c · Paragraph 4 — the report backlog and the two READMEs

| claim | measurement | verdict |
|---|---|---|
| "2 door reports join `evidence/doors/`" | 2 `A` under that prefix (`banner-door-ruling.md`, `records-door-146.md`) | ✅ |
| "that directory holds **52** reports after this landing" | `ls evidence/doors/*.md \| grep -vc README` at `3c45d8e` = **52** | ✅ |
| the README's own split | *"of the 52 files, **25** … **10** … **17**"* — 25+10+17 = 52 | ✅ |
| the README's own sum row | *"**18 + 20 + 6 + 1 + 4 + 3 = 52**"* | ✅ |
| the README's recipe line | *"**52** lines, one per door file"* | ✅ |
| "1 gate capture joins `evidence/captures/`: `land-capture-ruling.txt`" | 1 `A` under that prefix | ✅ |
| "GREEN, `BINDING HOLDS` 2 times, naming pull request #146" | the window drove it: *"capture land-capture-ruling.txt: GREEN, BINDING HOLDS x2, pull #146"* | ✅ |
| "Both READMEs re-derive their own counts from the directories as they stand after the copy" | captures README: **92** files in the tree, its sentence says 92; its section says **37 added captures: 25 GREEN, 7 RED, 5 with no `RESULT:`** — the window's own re-derivation | ✅ |

**The doors README's count line is true against the commit**, on all three of its independent statements (headline, table sum, recipe count).

### 3d · Paragraphs 5 and 6 — the two appends

| claim | measurement | verdict |
|---|---|---|
| "46 lines appended to the file's 2545 bytes" | numstat **46 0**; base **2,545** bytes | ✅ |
| "one marked redaction: a ten-digit review id written with a middle dot after its fifth digit" | the appended section carries `51663·07677`, twice, dotted | ✅ |
| "68 lines appended to the file's 8012 bytes" | numstat **68 0**; base **8,012** bytes | ✅ |
| "the line it corrects is left standing word for word" | 0 deletions, byte prefix holds | ✅ |
| "`2026-08-26T03:47:33+05:30`, which is `2026-08-25T22:17:33Z`" | arithmetic holds | ✅ |
| "The clock audit … lands beside it in `evidence/verify/artifacts/`" | `edge-t3-clock-audit.py` and `.txt` both `A` | ✅ |

**Zero bare ten-digit runs in the appended section**, and the one review id is dotted as claimed. One bare **eleven**-digit run is present; it is at **finding 3**, and it is not a guard failure.

### 3e · Paragraph 7 — the guards

I ran `main`'s own `packages/spine/pii.py` patterns, as read from the landed commit, over every added line of the diff:

```
added bytes scanned: 617,562
PHONE raw matches: 0    BARE (outside the 555-01xx fiction range): 0
FICTIONAL_LOCAL_PHONE matches: 0
no-reply address occurrences in added lines: 3
```

**Zero telephone hits over the package**, from the repository's own pattern rather than a regex of mine — and the gate ran the same guard as its own oracle and passed it (`gate-check: pii-lint  $ python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii  ✓ pass`). The banner's "3 no-reply commit trailer" occurrences re-derive exactly. The window drove the retired-claim strings (0, from the guard's own tuple) and the fill-marker files (3 verbatim records) and reported both; the CI door independently found the same three files.

### 3f · Paragraph 8 — what the landing does not claim

| claim | measurement | verdict |
|---|---|---|
| "`codex-*sol*` matches its file and `codex-*out5*` matches nothing" | `codex-coldboot-gpt-5.6-sol-answer.txt` is the only `*sol*`; no path carries `out5` | ✅ |
| "One artifact is named by no document" | the CI door checked all 25 against the 9 documents: `instrument-fresh-clone-normal-env.txt` | ✅ (its count, corroborated by the README's own fuller accounting) |
| "both are stated in `evidence/verify/README.md`" | the README carries the glob section with its own `find … | wc -l # 0` / `# 1` recipes | ✅ |
| "against `2961a1f`" | the base two landings back; `main@{2}` in the reflog | ✅ |

The landing's own hedge — *"carrying them into the repository makes them retrievable, not true"* — is carried here verbatim and governs every carried record's internal arithmetic. The CI door's A7 (arithmetic inside `MATRIX.md` and `edge-cases.md` that does not sum) is a finding **about carried records, not about this landing**, and the landing says so in the sentence above. I do not re-open it.

---

## Fact 4 — Commit = PR — **HOLD**, in the strongest form available

### 4a · The commit message IS the doored land message

```
commit %B : 5,746 bytes    build/land-msg-evidence2.txt : 5,745 bytes
rstrip-equal: True
```

`git show -s --format=%B` terminates its output with a newline of its own; **that one byte is the whole of the difference and it is git's, not the landing's.** `build/land-msg-evidence2-as-doored.txt` hashes identically to the live file, so the doored message is the landed message.

### 4b · The PR body is that body, trailers included

```
$ diff <commit body> <PR body>
@@ -1,3 +1 @@
-evidence: the verification campaign's own records land, and two landed files gain a dated append
-
 The founder's ruling 3 of 2026-09-05 put the campaign's evidence in the repository,
```

**One hunk, and it is only the subject line and the blank beneath it.** The commit body is exactly `subject + blank + PR body`, verified as an exact string equality; all 81 remaining lines including **both trailers** are identical on both sides. §4.7 asks for equality *modulo trailers*; here the trailers are present on both sides and equal, which is stronger.

### 4c · The subject is the title

```
commit subject : evidence: the verification campaign's own records land, and two landed files gain a dated append
PR title       : evidence: the verification campaign's own records land, and two landed files gain a dated append
land msg line 1: evidence: the verification campaign's own records land, and two landed files gain a dated append
equal          : YES, all three
```

The CI door could not check this — the PR title was not in its brief, and it said `NOT ESTABLISHED` rather than assuming. **It holds.**

### 4d · The trailers

```
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

Both present, both exactly as the brief specifies, on the commit and on the PR body.

---

## Fact 5 — Nothing of his — **HOLD**

### 5a · No `-` line carries ⌁ or ⚑

```
removed lines in the diff: 9
⌁ in removed lines: 0      ⚑ in removed lines: 0
```

**Zero, over the complete population of 9.** The CI door reported 6, which was the complete population *it could see* — its brief manifested `evidence/captures/` rather than inlining it, hiding that file's 3 deletions. I have all nine and they are all clean. See **finding 6**.

The 12 marks that *are* in the diff are all in **added** lines, all inside carried verbatim records:

| file | marks |
|---|---|
| `evidence/doors/banner-door-ruling.md` | 4 |
| `evidence/doors/records-door-146.md` | 2 |
| `evidence/verify/DOOR-enforcement.md` | 2 |
| `evidence/verify/PROMISES.md` | 2 |
| `evidence/verify/artifacts/instrument-fresh-clone-empty-HOME.txt` | 1 |
| `evidence/verify/artifacts/instrument-fresh-clone-normal-env.txt` | 1 |

Quoting a mark inside a record is not carrying one on a removed line, which is what §4.7 forbids.

### 5b · No sealed and no never-open path

```
paths under sheets/                : NONE
paths under exchange/founder-lane/ : NONE
paths under exchange/sealed-lane/  : NONE
paths under exchange/ at all       : NONE
DOSSIER / crucible/ANSWERS / .env  : NONE
```

The window drove the same walls before it copied a byte — *"no sealed path (12 checked) and no never-open path (4 walls, 2 name substrings) in the package"*. Wall paths appear as **names** inside carried records (a decoy under `sheets/` in `defect-B-state-reads-through-never-open-wall.txt`, a `sheets/` file named in `records-door-146.md`'s own disclosure); naming is not touching.

### 5c · No blank is filled

The window's placeholder guard: *"no new token in any staged file (0 pre-existing kept; 17 token name(s) quoted by 3 verbatim record(s): banner-door-ruling.md, edge-cases.md, edge-t4-repo-guard-inventory.txt)"*. My own scan of added lines finds `__TOKEN__`-shaped literals in exactly those three files and no other, each a record whose subject is that shape. **No blank is filled.** No key, token or secret **value** appears; secret **names** only.

---

## Fact 6 — The capture — **HOLD**

`captures/land-capture-evidence2.txt`, 505 lines, counted by me:

| §4.7 asks | measured | |
|---|---|---|
| one complete run | one `== land: THE LANDING CONTROL (MX-06) ==` header, one commit, one push, one PR line, no second run | ✅ |
| `RESULT: GREEN` | **1** (`== RESULT: GREEN ✅ ==`, line 442) | ✅ |
| `BINDING HOLDS` twice | **2** — line 16 (*before verification*) and line 443 (*after verification*), each *"working tree ≡ index, except the 0 declared held path(s)"* | ✅ |
| the PR number | **1** × `pull/149` (line 493). The only other `pull/` is the remote's `pull/new/<branch>` push hint, which names no PR | ✅ |
| `DO NOT LAND` | **0** | ✅ |
| index tree = `<commit>^{tree}` | capture line 20: `index tree 762b810ade87a7efa15e1e80c40191a06bca853e`; `git rev-parse 3c45d8e^{tree}` → **`762b810ade87a7efa15e1e80c40191a06bca853e`** | ✅ |

Line 444 adds *"GREEN · index tree unchanged; committing"*, so the tree that was verified is the tree that was committed.

**The 10-versus-44 reading is arithmetic, not a discrepancy.** The gate says *"derived from the tree: 10 dirty path(s)"* and *"staged 10 path(s)"* because it lists the untracked directory `evidence/verify/` as **one** entry; the other nine are the six modified files and the three individually-added files. Git expands that one directory into its 35 files at staging, and the commit's own stat is the check:

```
[… 3c45d8e] evidence: the verification campaign's own records land, and two landed files gain a dated append
 44 files changed, 7789 insertions(+), 9 deletions(-)
```

**44**, as the window's read-back also said (*"dirty paths: 44 (expected 44 = package + fix_plan + HANDOFF_LOG + doors README + captures README)"*).

---

## Fact 7 — The model that judged — **RECORDED; the superlative NOT ASSERTED**

### 7a · The meta line, from the harness's own answer

The App's review carries it:

> `_harness: claude; model served: claude-haiku-4-5-20251001, claude-fable-5-1; effort requested: xhigh; tokens in/out: 252575/62201; notional API cost as the harness reports it: $8.355511_`

**Model served: `claude-haiku-4-5-20251001`, `claude-fable-5-1`. Effort requested: `xhigh`.**

The two-model shape is the established one for this configuration, not an anomaly: records-door-147 records that PR #145 and #146 posted the same pair under the same variables, and records-door-148 read the identical pair on #148. This is the fourth consecutive landing to show it.

### 7b · The variables, read live

```
$ gh variable list --repo librationhq/platform
DOOR_EFFORT         xhigh   2026-09-10T06:02:33Z
DOOR_HARD_TIMEOUT   2800    2026-09-10T06:02:32Z
DOOR_MODEL          fable   2026-09-10T10:13:43Z
```

None is empty, so none is the program's fallback. The Judge step's own env, from the run log of run `34544·285848` (`door`, success), agrees at run time:

```
2026-09-10T23:56:05.6240831Z   DOOR_MODEL: fable
2026-09-10T23:56:05.6241138Z   DOOR_EFFORT: xhigh
2026-09-10T23:56:05.6241455Z   DOOR_HARD_TIMEOUT: 2800
```

### 7c · Why they are set that way, and what I will and will not assert

`xhigh` is the **second-highest** of `low|medium|high|xhigh|max`. Ruling 7 of 2026-09-10 asks for the most capable model at its highest **or second-highest** effort, so `xhigh` is inside the ruling, not a substitution needing forgiveness; the drop from `max` and the raise of the timeout to 2,800 s were made after PR #143's first attempt hit the 2,400 s ceiling, and are recorded. `DOOR_MODEL=fable` is a **family pin** rather than the `best` alias — a standing configuration note carried from records-door-147 and -148, not a defect of this landing: a family pin has no otherwise-branch and would not degrade gracefully if Fable were ever unreachable. Here it did not have to.

**Whether Fable 5.1 at `xhigh` is the most capable the harness could reach on that path that day: the artifacts name it as ruling 7's own target, but they do not enumerate the harness's roster, and I do not assert the superlative.** A substitution recorded is not a refusal. The door's own §7 says `NOT ESTABLISHED` for the same fact; that is **finding 7**, and §4.7 keys the fact on the meta line, which is present and legible here.

---

## Check-runs — 10, all SUCCESS

| check-run | status | conclusion | completed (UTC) |
|---|---|---|---|
| AI code review (advisory) | COMPLETED | **SUCCESS** | 2026-09-11T00:08:04Z |
| console witnesses (vitest) | COMPLETED | **SUCCESS** | 2026-09-10T23:57:18Z |
| shard 1 of 6 | COMPLETED | **SUCCESS** | 2026-09-11T00:03:44Z |
| shard 2 of 6 | COMPLETED | **SUCCESS** | 2026-09-11T00:05:55Z |
| shard 3 of 6 | COMPLETED | **SUCCESS** | 2026-09-11T00:04:54Z |
| shard 4 of 6 | COMPLETED | **SUCCESS** | 2026-09-11T00:07:45Z |
| shard 5 of 6 | COMPLETED | **SUCCESS** | 2026-09-11T00:03:48Z |
| shard 6 of 6 | COMPLETED | **SUCCESS** | 2026-09-11T00:03:04Z |
| success-condition (the oracle) | COMPLETED | **SUCCESS** | 2026-09-11T00:07:53Z |
| the door (libration-door) | COMPLETED | **SUCCESS** | 2026-09-11T00:08:25Z |

**Ten check-runs, ten SUCCESS, none pending, none skipped.** `mergeable: MERGEABLE`, `mergeStateStatus: CLEAN`, `reviewDecision: APPROVED`, one commit on the branch. Two workflow runs on this head: `34544·285848` (`door`, success) and `34544·285878` (`ai-code-gates`, success).

---

## Reviews — one, and it is the App's

| # | submitted (UTC) | author | type | state | on commit |
|---|---|---|---|---|---|
| 1 | 2026-09-11T00:08:22Z | **`libration-door[bot]`** | **Bot** | **APPROVED** | `3c45d8e494d7335449729f35151af7305ede349e` |

`gh pr view --json reviews` returns **exactly one review**, and `gh api …/pulls/149/reviews` returns exactly one. **The App `libration-door`'s APPROVED review is trivially the latest — it is the only one.** It is on the head commit, not a stale one. No human review, no CHANGES_REQUESTED, no dismissal. Review id `51735·53708`.

Its verdict line is `RECORDS SAFE`, with `**BLOCKING: none.**` and eight advisories. The door graded checks 2, 6 and 7 `NOT ESTABLISHED` / `NOT AVAILABLE` for want of the repository, the capture and a readable meta line; **I close 2 and 6 above and record 7**, and I close two of its eight advisories outright (findings 2 and 3).

---

## Commit facts

| fact | measurement |
|---|---|
| paths | **44** = 38 `A` + 6 `M`; 7,789 insertions, 9 deletions |
| parent | single, `4133a2ba9277685e4ee6d96872cda6ae48d4302f` = `main` |
| `fix_plan.md` | **+102 −0**, all 20,696 base lines in order, one 100-line blockquote under `## Now`, opening with the banner bytes |
| the two appends | **+46 −0** and **+68 −0**, each a **strict byte prefix** of its base |
| the 9 deletions | 3 in `evidence/captures/README.md`, 6 in `evidence/doors/README.md` — generator rewrites, not landed prose edits |
| log | one entry, `## 2026-09-11T05:05:05+0530 · claude-code · landing`, 451 words |
| subject | equals the land message's first line **and** the PR title |
| trailers | `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>` · `Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1` |
| pins | **40 of 40** files hash to their pins at the commit |
| walls | no sealed path, no never-open path |
| marks | **0** ⌁/⚑ on removed lines (9 of 9 clean) |
| person-data | `PHONE` **0** matches over 617,562 added bytes, from the repository's own pattern; gate's `pii-lint` passed |
| `evidence/verify/README.md` | 35 files = 9 + 25 + README — **true against the commit** |
| `evidence/doors/README.md` | **52**, on all three of its own count statements — **true against the commit** |
| tree | `762b810ade87a7efa15e1e80c40191a06bca853e`, equal to the capture's verified index tree |

---

## Ceremony facts

- **The window was opened once on the checkout.** `captures/window-evidence2.txt` is a single run ending `READY — gate with:`, and its read-back says `dirty paths: 44`. The branch reflog shows the branch created from HEAD at `4133a2b` and exactly one commit on it — no second window, no amend, no force.
- **`main` moved only by fast-forwards.** Every entry in `git reflog show main` is `pull --ff-only: Fast-forward`, without exception: `… 2961a1f (main@{2}) → 68f5d7a (main@{1}) → 4133a2b (main@{0})`. No reset, no rebase, no force, no merge commit.
- **No stash.** `git stash list` → **0 entries**, at my open and at my close.
- **The two accidental writes to the founder's checkout are recorded and were cured.** On 2026-09-11, during landings A and C's door rounds, the checkout was written to **twice by mistake**, both times restored the same minute and **verified byte-identical to `HEAD`**, both disclosed in writing by the hand that did it, and both recorded in `records-door-147.md` (:468–472) and `records-door-148.md` (:580–588). Both predate this landing's window; the state they were restored to was `main` at `2961a1f`, 0 dirty, 0 stashes. Neither touched this landing's package.
- **The doors worked off clones, not the checkout.** The scripts door's closing round: *"Founder's checkout cloned only; **B1's real renders byte-identical at my open and my close**; no `__pycache__`; no `evidence2-*` temporary or pre-proof directory left; scratch removed."*
- **A pre-gate informational reading is not a gate result.** The window prints `session.py verify (pre-gate, informational): 63 of 64 checks hold; 1 FAILED`. This is the **pre-existing baseline** — the scripts door calls it *"baseline `63 of 64`"* at :509 — and its cause is recorded in a file this very landing carries: `session/STATE.toml` points at another existing clone rather than this checkout, and the verifier treats that exact condition as failure. It is not caused by this landing, and the gate itself ran to `RESULT: GREEN`.

---

## Findings

**1 — ADVISORY — "refused three of its six findings" is a paraphrase where §4.7 asks for a copy, and two doors read it differently.**
Banner ¶3 and `evidence/verify/README.md`: *"the enforcement audit and the independent door that refused three of its six findings"*. The landed `DOOR-enforcement.md` carries **6** `## FINDING n` headings, marks findings 1, 4 and 6 `VERDICT: **OVERSTATED**`, and its own last line is `ENFORCEMENT FINDINGS REFUSED`. Its own definition, at its :14–15, is the friction: *"OVERSTATED = the conclusion survives but a load-bearing sentence of the finding is false, and I name which. REFUTED = the finding as stated does not hold."* By that definition the three it did not confirm were not refuted — their conclusions survive.
**The banner door adjudicated this sentence and ruled it TRUE**, twice, on its own measurement: *"**TRUE, exactly** — `DOOR-enforcement.md` carries **6** `## FINDING n` headings and **3** `VERDICT: **OVERSTATED**` (findings 1, 4, 6); the other three are `CONFIRMED`. Its own head names its subject as *'six findings'*"*. **The CI door recorded the opposite reading** as its advisory A3: *"A paraphrase, not a copy, where §4.7 check 3 asks for the door's own words."*
I record both verbatim and pick neither beyond what the record supports. The word "refused" **is** the door's own, as its collective last line; the count of three **is** measured; the imprecision is that the three carry a per-finding verdict whose own gloss is milder than "refused". §4.7's clause is satisfied in letter — the account is anchored in that door's own text — and strained in spirit. **Not blocking.** A door drove it; a door ruled on it; the cure, if the founder wants one, is one word in a future banner, not a change to this landing.

**2 — RESOLVED (the CI door's A2) — "614344 bytes of records" is exact, and its population is now named.**
The CI door could not verify it from a diff and wrote *"No definition (which files, whole or delta) and not derivable from the diff; the campaign's own law is define-or-report-no-number. **ADVISORY** (could not verify)."* I have the repository: the sum of the **40 pinned files, whole, at `3c45d8e`, is 614,344 bytes exactly.** Two rival definitions miss it (38 added whole = 596,119; 38 whole + 2 deltas = 603,787), so the figure is well-determined. **The number is true.** What survives of the advisory is the CI door's real point — the banner states the figure without stating its population — which is a **style note for the next banner**, not a false statement. Severity: **note.**

**3 — RESOLVED (the CI door's A6) — the bare eleven-digit run id does not trip the guard.**
The CI door flagged that `probe-best-after-ci.md`'s addendum dots the ten-digit review id (`51663·07677`) but leaves an eleven-digit Actions run id (`34468·683091`, dotted here by my own convention, bare in the file) bare, and said *"Whether the `PHONE` or fictional-register patterns read an eleven-digit run I cannot determine from the diff."* I determined it: `main`'s own `PHONE` finds **0** matches over all 617,562 added bytes, and `FICTIONAL_LOCAL_PHONE` finds 0. The gate's `pii-lint` — the repository's own oracle, not my reading — passed on the same bytes. **No guard objects.** What remains is a cosmetic inconsistency inside one file: a sibling record (`records-door-146.md`) dotted its run id and this one did not. Severity: **cosmetic.**

**4 — NOTE — a stale rehearsal row stands in the scripts door's own text.**
`scripts-door-evidence2.md` :1093 records *"Happy path, clone of `68f5d7a` checked out on `main`: rc 0, 44 dirty, `fix_plan` **+103 −0** … message `f5175a7f68e69478`"*. None of those three figures is what landed: the base is `4133a2b`, `fix_plan` is **+102 −0**, and the message is `20aac60c8e840a1a`. This is **DELTA ROUND 4**, a rehearsal on a superseded base, and the same door's **DELTA ROUND 10** re-drove it on the real base and got **+102 −0, 44 dirty, `20aac60c8e84`** — the landed figures, and it states plainly why the count moved (*"two lines shorter than Delta Round 9's +104, because the banner no longer carries the held-back names"*). A door's last round governs. **No defect in the landing**; recorded so that a later reader grepping that door for `fix_plan +` meets the round-4 number without its date.

**5 — ADVISORY, carried from the CI door's A1 — "No landed line is edited" is literally loose, and names its own exception in the same breath.**
The commit deletes and rewrites **9** landed lines. All 9 are count lines, table rows and sums in the two `evidence/` READMEs, rewritten by the **shared generators** from the directories as they stand — none is landed prose edited by hand. The same banner sentence that makes the claim names the exception: *"counting this banner, `session/HANDOFF_LOG.md`, and the two `evidence/` READMEs the shared generators re-derive."* Disclosed, correct, and the CI door's suggested cure — *"no landed **record** line is edited"* — would close it. **Not blocking.**

**6 — NOTE — the CI door's removed-line population was short by three, and the fact holds on the full population.**
Its §5 reports *"The diff has exactly **6** `-` lines, all in `evidence/doors/README.md`"*. The commit has **9**: the 3 it did not see are in `evidence/captures/README.md`, which its brief **manifested** rather than inlined (it correctly noted that file was `M` and that the two `evidence/captures/` paths were manifested). Its conclusion is unaffected — **zero of all nine carry ⌁ or ⚑** — but the count in its text is over a smaller population than the commit's. This is the manifest mechanism working as designed, not a door error; recorded because a reader comparing "6" against `git diff` will find 9.

**7 — CARRIED WART, not a defect of this landing — the review says `NOT ESTABLISHED` under a meta line that answers the question.**
Section 7 of the posted review reads *"Model served: … I cannot record a served model for this run"* while the header of the same review names `claude-haiku-4-5-20251001, claude-fable-5-1` and `effort requested: xhigh`. Both statements are true about different observers: `door.py` composes the meta line from the harness's JSON **after** the model has returned, so the model never sees it. §4.7 keys the fact on the meta line expressly, so **the fact holds**. This is the same shape recorded on #145, #146, #147 and #148, and here the door is at its best about it — it refuses to infer the answer from the request, and correctly identifies the `Co-Authored-By` trailer as naming the *maker's* model and not the door's. The fix is a **program change to `tools/door.py`** (have the rendered section state that the meta line is written after the fact and is the authoritative answer), not a landing change. **Carried, not new. Not blocking.**

**No finding is blocking. Nothing here asks for a change to this package.**

---

## Verdict

Seven facts, seven hold. The shape is exactly 44 paths — 38 additions, two appends proved append-only by **byte prefix** rather than by a deletion count, `fix_plan.md` append-only in the strict sense with all 20,696 base lines present in order and one 100-line blockquote opening with the banner's own bytes directly under the `## Now` anchor, one appended log entry of type `landing`, and 9 deletions that live entirely in the two READMEs the shared generators re-derive. Every doored byte is the byte that landed: **40 of 40 pinned files match their pins as full 64-character digests**, the three artifact digests are the brief's to the character, each doored snapshot is byte-identical to its live file, and the banner unwraps out of the tree to its doored snapshot character for character across all eight paragraphs. Every banner number the repository can answer re-derives — 38, 2, 44, **614,344**, 35 = 9 + 25 + README, **52** on three independent statements, 92 and 37 in the captures README, 46/2545, 68/8012, 3 addresses, 3 token-bearing files, the two globs — and the three the CI door had to leave open for want of the repository are closed here. The commit message is the doored land message to git's own trailing newline, the PR body is that body less the subject with both trailers intact, and the subject is the title. Nothing of the founder's moved: no mark on any of the **nine** removed lines, no sealed path, no never-open path, no blank filled, and the repository's own `PHONE` pattern finds **zero** over 617,562 added bytes. The capture is one complete GREEN run with `BINDING HOLDS` twice, one `pull/149`, zero `DO NOT LAND`, and an index tree equal to the commit's — the 10-entry staging list and the 44-path commit reconcile through one untracked directory, as the commit's own stat proves. Ten check-runs, ten SUCCESS; one review, the App's, APPROVED on the head commit. And the door judged on **Fable 5.1 at `xhigh`** — the pin its variables asked for, at the second-highest effort ruling 7 allows, read back from the harness's own answer — with the superlative recorded as unestablished rather than asserted.

---

## ACCOUNTING

**The founder's checkout, at my open:**

```
branch : evidence-the-verification-campaign-s-own-records-land-and-tw
HEAD   : 3c45d8e494d7335449729f35151af7305ede349e
dirty  : 0
```

**The founder's checkout, at my close:**

```
branch : evidence-the-verification-campaign-s-own-records-land-and-tw
HEAD   : 3c45d8e494d7335449729f35151af7305ede349e
dirty  : 0
stash  : 0
main   : 4133a2ba9277685e4ee6d96872cda6ae48d4302f
```

**Unchanged in every field.** I did not change branches, pull, fetch, stash, reset or clean. Every read was `git show`, `git diff`, `git log`, `git ls-tree`, `git rev-list`, `git rev-parse`, `git status`, `git reflog` or `git stash list`.

**Nothing was posted.** No merge, no `--admin`, no `--auto`, no review, no comment, no label, no variable written. GitHub was read with `gh pr view`, `gh api` GETs, `gh run view --log` and `gh variable list` only.

**Nothing was opened that may not be.** No `sheets/`, no `exchange/founder-lane/`, no `exchange/sealed-lane/`, no `DOSSIER`, no `crucible/ANSWERS*`, no `.env`, no `~/Work/Libration Docs`. No token, key or person-datum is printed in this report.

**No model was called.** Every judgment here is my own reading of bytes.

**Scratch:** `~/.claude/jobs/b731f75e/tmp/rdoorB1/` — five short Python scripts and one copy of the landed `pii.py`, run under `SPINE_TEST_WORKER=937`, writing nothing outside itself. **Removed at my close.**

**The only file I wrote anywhere is this one.**

RECORDS SAFE
