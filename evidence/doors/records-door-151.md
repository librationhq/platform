# Records door — pull request #151, "the cure landing's door reports, and a fifth nobody had placed" (landing B3)

**Door:** records door, B3 / package `evidence4`.
**Model:** Opus 5 (1M context), model id `claude-opus-5[1m]`. **Effort:** maximum.
**Read from:** the founder's checkout at `/Users/deepankerseth/Work/Libration AI Platform`, read-only throughout — `git show`, `git diff`, `git log`, `git ls-tree`, `git rev-parse`, `git status`, `git reflog`, `git stash list` only. No branch changed, no pull, no stash, nothing written. GitHub was read with `gh pr view`, `gh api` GETs, `gh run view`, `gh variable list` — nothing posted, nothing merged, no review, no comment. The campaign directory was read; the only file I wrote anywhere is this one. One `--shared` clone under my own scratch (`SPINE_TEST_WORKER=963`) to drive the repository's own `packages/spine/pii.py`; removed at the close.
**Base** `6d87a05070de63789001a7a8acd51c1a9d06afa1` → **head** `cd3b386b5ea8554e74fdcc6f9b0aa96b0a045569`.

---

## §4.7 is `main`'s text, and this landing leaves it alone

I read the merge conditions from `main`, not from the branch: `git show main:exchange/THE_HANDOFF.md`, §4.7 "What a records door checks". Seven facts.

This landing does not touch it. `git diff --name-only 6d87a05...cd3b386` contains no `exchange/` path at all, and `exchange/THE_HANDOFF.md` hashes to `a4b31ff3b9c171079f33dee3077aff2c32bcfd3bf007f5d60e442aaeecc30b51` at **both** `main` and `cd3b386` — the same 64 characters. The rules I am judging by are bytes this landing cannot have moved.

---

## Fact 1 — Shape — **HOLD**

### 1a · The diff touches exactly the expected paths, and nothing else

`git diff --name-status 6d87a05...cd3b386` yields **8** paths and no ninth:

| status | path |
|---|---|
| `A` | `evidence/doors/banner-door-cure.md` |
| `A` | `evidence/doors/code-door-cure.md` |
| `A` | `evidence/doors/code-door-model.md` |
| `A` | `evidence/doors/records-door-147.md` |
| `A` | `evidence/doors/scripts-door-cure.md` |
| `M` | `evidence/doors/README.md` |
| `M` | `fix_plan.md` |
| `M` | `session/HANDOFF_LOG.md` |

Five additions under `evidence/doors/`, plus the landing's own three paperwork paths. `git show --stat cd3b386` agrees: 8 files changed, 10,908 insertions, 8 deletions. The banner declares exactly these eight ("**8 paths in all**, counting this banner, `session/HANDOFF_LOG.md`, and the doors README"). Nothing else is touched.

### 1b · `fix_plan.md` is append-only in the strict sense

`git diff --numstat` → `114  0  fix_plan.md`. **Zero deletions.** Stronger than the numstat: I walked the base file's lines against the head file's in order and matched **20,924 of 20,924** base lines, in order, with nothing reordered and nothing dropped. The head file is 21,038 lines, exactly 114 more.

### 1c · The inserted block is one blockquote directly under the `## Now` anchor

One hunk, `@@ -16,6 +16,120 @@`. The 114 added lines are **106** `> `-opening lines, **6** bare `>` paragraph separators, and **2** trailing blanks separating this banner from the one below it — and **0** lines of any other shape (I enumerated; the "other" bucket is empty). The block begins on the line immediately after the anchor `## Now (top unchecked item = next pass's work)` and its blank line. One blockquote, one anchor, directly under it.

**Read back wrap-safe.** I stripped the `> ` prefixes, rejoined each paragraph across its wrapped lines, and compared against `build/banner-evidence4.txt` paragraph by paragraph under whitespace normalisation: **7 paragraphs reconstructed, 7 paragraphs in the banner, all 7 identical.** The banner in the tree is the doored banner.

### 1d · One appended `session/HANDOFF_LOG.md` entry, of type `landing`

One hunk, `@@ -469,3 +469,50 @@`, **+47 −0**. Exactly one new header: `## 2026-09-11T08:27:05+0530 · claude-code · landing` — type `landing`. **566 words**, which is the count the window's own capture printed before it wrote ("log entry generated and checked (566 words), type `landing`"). The append is a **strict byte prefix**: the head file's 33,587 bytes begin with the base file's 30,186 bytes, character for character.

### 1e · The 8 deletions, located, and whose hand made them

All **8** removed lines live in **one** file, `evidence/doors/README.md` (+8 −8), and every one is a count the shared generator re-derives:

1. the provenance paragraph (`of the 58 files, 31 were written by the door itself` → 63 / 36)
2. `**58 files, measured 2026-09-11.**` → `**63 files, …**`
3. the `records doors` kind row (18 → 19)
4. the `banner doors` kind row (20 → 21)
5. the `code doors` kind row (9 → 11)
6. the `scripts doors` kind row (4 → 5)
7. the sum line `**18 + 20 + 9 + 4 + 4 + 3 = 58.**` → `**19 + 21 + 11 + 5 + 4 + 3 = 63.**`
8. `**58** lines, one per door file` → `**63** lines, …`

These are the generator's own rewrite of its own derived counts, not landed prose edited by a hand. The window's capture records the generator running ("doors README re-derived: 63 files, 36 door / 10 coordinator / 17 unestablished"), and the banner declares the file "**rewritten in place** by the shared generator from the directory as it then stands." No prose sentence, no provenance name and no anchor was removed — only the numbers inside them moved.

---

## Fact 2 — The doored files are the doored bytes — **HOLD**

### 2a · All 5 pinned files hash to their pins at the landed commit

`git show cd3b386:<path> | shasum -a 256`, compared as full 64-character digests against `build/evidence4-package-pins.txt`:

| path | pin | at `cd3b386` | |
|---|---|---|---|
| `evidence/doors/banner-door-cure.md` | `1a46ac31c9c68999053044eecd332aa60483e32e9a62c618af5df3091c688088` | same | **match** |
| `evidence/doors/code-door-cure.md` | `1a7b85fc35b1c04ff37a273e36b594ac4d7f1aba28c0fb65cc4d3bd4df657938` | same | **match** |
| `evidence/doors/code-door-model.md` | `a53018f95ce09c40a16d19db67fad7166dccd764c7f90c6e13f6a7566655d7d3` | same | **match** |
| `evidence/doors/records-door-147.md` | `f4bf5ae6a678fb217935a5a919955be6d430558a558e1fb0e55d673ab5189f30` | same | **match** |
| `evidence/doors/scripts-door-cure.md` | `369cdaa94a3a450ee977dd5c2c7404a5320c6c8cf5b38d946603f8683ff83047` | same | **match** |

5 of 5, on the full digest and not a prefix. The pins file's first line reads `main  6d87a05070de63789001a7a8acd51c1a9d06afa1`, which is the base this PR is opened against.

### 2b · All five carried reports are byte-identical to their sources under `build/`

Driven per file, `git show cd3b386:<landed> | shasum -a 256` against `shasum -a 256 <source>`:

| landed | source | |
|---|---|---|
| `banner-door-cure.md` | `build/cure/doors/banner-door-cure.md` | **identical** |
| `code-door-cure.md` | `build/cure/doors/code-door-cure.md` | **identical** |
| `code-door-model.md` | `build/model/doors/code-door-model.md` | **identical** |
| `records-door-147.md` | `build/cure/doors/records-door-147.md` | **identical** |
| `scripts-door-cure.md` | `build/cure/doors/scripts-door-cure.md` | **identical** |

**5 of 5 byte-for-byte. No dotting, no inserted note, no header, nothing.** This is the strongest form of the banner's claim and it is met without qualification — unlike B2, where two of six copies carried an inserted line-3 note and one middle dot each. The middle dots that appear *inside* these reports are their own doors' bytes, written by those doors on the days they ran, and they are present identically on both sides of the comparison.

Their sizes sum to the banner's figure: 67,883 + 160,135 + 85,117 + 56,817 + 309,925 = **679,877** bytes.

### 2c · The three artifact digests

| object | brief | measured (sha256[:16]) | bytes | |
|---|---|---|---|---|
| `build/banner-evidence4.txt` | `cf84debc69a06373` | `cf84debc69a06373` | 7,638 | **exact** |
| `build/banner-evidence4-as-doored.txt` | (snapshot) | `cf84debc69a06373` | 7,638 | **identical to live** |
| `build/land-msg-evidence4.txt` | `b8e46e0675b45eff` | `b8e46e0675b45eff` | 7,015 | **exact** |
| `build/land-msg-evidence4-as-doored.txt` | (snapshot) | `b8e46e0675b45eff` | 7,015 | **identical to live** |
| `build/evidence4-package-pins.txt` | `3855dd46c6b368d3` | `3855dd46c6b368d3` | 550 | **exact**, 5 pins |

Both doored snapshots are byte-identical to the live files they snapshot, so nothing moved between the banner door's signature and the window.

### 2d · The three doors' last verdicts, read from their own last lines

| door | rounds | last line |
|---|---|---|
| `build/evidence4/doors/code-door-evidence4.md` | 4 verdict lines (641, 790, 901, 1008) | `CODE SAFE` |
| `build/evidence4/doors/scripts-door-evidence4.md` | initial round + **DELTA ROUNDS 1–8**; 9 verdict lines, `SCRIPTS REFUSED` at 622 and 1423, `SCRIPTS SAFE` at 891, 997, 1120, 1271, 1558, 1719, 1839 | `SCRIPTS SAFE` |
| `build/evidence4/doors/banner-door-evidence4.md` | **one round**, verdict at 699 | `BANNER SAFE` |

The banner door signed **on exactly these render digests**: its own object table reads `build/banner-evidence4.txt` `cf84debc69a06373` (7,638), `build/land-msg-evidence4.txt` `b8e46e0675b45eff` (7,015), `build/evidence4-package-pins.txt` `3855dd46c6b368d3` (550) — each marked **exact** — and it records "every digest above was re-measured at my close and is unchanged."

### 2e · The maker's deltas

`build/evidence4/MAKER-REPORT.md`, 1,395 lines, carries DELTA sections through **DELTA 13** — DELTA (the fifth report), 2, 3, 4, 5, 8, 9, 10, 12, 13 — each with its own re-drive (`RE-DRIVEN ON main AT 3e16142`), plus the appended `SUPERSEDED INDEX — DELTA 13` correcting five of its own earlier figures. Working paper, not a landed byte; see finding 5.

---

## Fact 3 — Banner facts, sentence by sentence — **HOLD**

Every figure below I derived myself from the tree or from the campaign directory, not from a door's report.

| banner claim | my measurement | |
|---|---|---|
| "5 files are added under `evidence/doors/`" | 5 `A`, all under that prefix | **VERIFIED** |
| "**8 paths in all**" | 8 | **VERIFIED** |
| "679877 bytes of records" | 67,883 + 160,135 + 85,117 + 56,817 + 309,925 = **679,877** | **VERIFIED** |
| "Of the 5 staged paths there is no append and no edit: every one is an addition" | 5 of 5 `A`, each `new file mode 100644` from `/dev/null`; none present at `6d87a05` | **VERIFIED** |
| "the banner is inserted at the top of `fix_plan.md`'s `## Now` (append-only…)" | +114 −0, one blockquote, one anchor | **VERIFIED** (1b/1c) |
| "one entry is **appended** to `session/HANDOFF_LOG.md`" | +47 −0, strict byte prefix, one `landing` header | **VERIFIED** (1d) |
| "`evidence/doors/README.md` is **rewritten in place** by the shared generator" | +8 −8, all derived counts | **VERIFIED** (1e) |
| "Measured on `main` at `6d87a05`" | base is `6d87a05070de…`; pins line 1 names it | **VERIFIED** |
| "the land message is `b8e46e0675b45eff`" | `b8e46e0675b45eff` | **VERIFIED** |
| "the pins digest is `812e5f74e5cbe2bc`" | the pins **set** digest (file minus its `main` line) is `812e5f74e5cbe2bc`; the pins **file** digest is `3855dd46c6b368d3` | **VERIFIED** — see finding 1 |
| "the records door… refuses above its own 800,000-byte cap" | `git diff 6d87a05...cd3b386 -- . ':(exclude)evidence/captures/'` = **711,578 bytes**, under the cap by 88,422 | **VERIFIED** |
| "7 reports, 791667 bytes, staged across 2 packages" | 679,877 (evidence4) + 111,790 (evidence5) = **791,667**; 5 + 2 = 7; 2 packages | **VERIFIED** |
| "This is the first of them and carries 85.9 % of those bytes" | 679,877 ÷ 791,667 = 0.85879 → **85.9 %** | **VERIFIED** |
| "2 door reports are staged under 1 other evidence landings' packages… `banner-door-manifest2`, `records-door-148`, 111790 bytes between them" | `build/evidence5/pkg/evidence/doors/` holds exactly those two; 58,834 + 52,956 = **111,790**; both absent from `main` at `6d87a05`; **1** other package (`evidence5` alone) | **VERIFIED** — see finding 3 on the plural |
| the five names and their kinds; "1 records door, 1 banner door, 2 code doors and 1 scripts door" | README kind rows gain exactly those; 1+1+2+1 = 5 | **VERIFIED** |
| "the four doors of the landing that merged as pull request 147… and a fifth… the model-rule landing's code door" | `records-door-147.md` line 1 names PR #147; the three `*-cure` reports are that landing's; `code-door-model.md` line 1 is the model-rule landing's code door; at base the README listed `banner-door-model` but **no** `code-door-model` | **VERIFIED** |
| each file's sha256 first 16 (five of them) | all five match their pins on the full 64 characters | **VERIFIED** (2a) |
| "`evidence/doors/` holds 58 reports before this landing and 63 after" | `git ls-tree` at `6d87a05`: **58**; at `cd3b386`: **63**; README says 58 then 63 on four independent statements each | **VERIFIED** |
| "**36** written by the door itself, **10** the coordinator's record, **17** whose typing this landing does not claim to know" | README head paragraph 36/10/17; 36+10+17 = 63; base 31+10+17 = 58, i.e. +5 door-written for 5 `PROV_DOOR` additions | **VERIFIED** |
| "0 telephone hits over the package" | I ran the repository's own `packages/spine/pii.py` at `cd3b386` over all **8,691 added lines**: `PHONE` **0** raw hits, **0** bare runs after `ALLOWED_PHONE`, `FICTIONAL_LOCAL_PHONE` **0** | **VERIFIED, independently** |
| "3 occurrences of the one address the guard already pins under `evidence/`" | **3**, all in `records-door-147.md`; 0 in the other four | **VERIFIED** |
| "219 occurrences of the 6 spellings of the never-open wall… appear inside 5 of these reports" | I extracted the six spellings from `tools/session.py` at `cd3b386` (`NEVER_OPEN` = `/sheets/`, `/exchange/founder-lane/`, `/exchange/sealed-lane/`, `/crucible/ANSWERS`; `NEVER_OPEN_SUBSTR` = `DOSSIER`, `.env`) and counted: 23 + 115 + 6 + 9 + 66 = **219**, in **5 of 5** reports | **VERIFIED, independently** |
| "6 of those occurrences — all in `code-door-model` — are the `.env` inside `os.environ`" | `code-door-model.md`: exactly **6** `.env`, exactly **6** `os.environ`, and **0** occurrences of the other five spellings | **VERIFIED** |
| "no staged path is behind a wall" | none of the 8 paths is under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `crucible/ANSWERS`, nor contains `DOSSIER` or `.env` | **VERIFIED** |
| "5 of the 5 carried reports are byte-identical to the door's own file under `build/*/doors/`… ids dotted in copy: 0 — none" | 5 of 5 byte-identical; 0 bytes changed, therefore 0 dots inserted | **VERIFIED** (2b) |
| dates: banner `⟢ 2026-09-11`; log stamp `2026-09-11T08:27:05+0530`; README "measured 2026-09-11" | all 2026-09-11, the day of the window and the gate | **VERIFIED** |
| "an account of another door's refusal" | the banner, commit body, PR body and log entry contain no account of another door's refusal — the copying rule is satisfied vacuously | **N/A, vacuous** |

Every count, ordinal, PR number, sha, byte count and date in the banner re-derives.

---

## Fact 4 — Commit = PR — **HOLD**

### 4a · The commit message is the doored land message

`git log -1 --format=%B cd3b386` is **7,016** bytes; `build/land-msg-evidence4.txt` is **7,015**. They are equal character for character; the single byte is git's own trailing newline on `%B`. Compared after stripping trailing newlines: **equal**.

### 4b · The PR body is that body, less the subject

The PR body (6,942 bytes) equals the commit body (6,940 bytes after the subject and its blank line are removed) **exactly**, once surrounding newlines are normalised — the two-byte difference is leading/trailing newline framing, not a word. Equality holds in the strong form here: both trailers are present in the PR body, so it is not merely "modulo trailers".

### 4c · The subject is the title

Commit subject: `evidence: the cure landing's door reports, and a fifth nobody had placed`
PR #151 title: `evidence: the cure landing's door reports, and a fifth nobody had placed`
**Equal.** The land message's own first line is the same string.

### 4d · The trailers

The commit's last two lines, in order:

```
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

Both present in the commit, both present in the PR body.

---

## Fact 5 — Nothing of his — **HOLD**

### 5a · No `-` line carries ⌁ or ⚑

The whole diff has **8** removed lines (enumerated in 1e, all in the generated README). **0** carry ⌁ or ⚑.

This is the check that matters most here, because `fix_plan.md` at the landed commit carries **61** ⌁/⚑ marks — the founder's own — and `fix_plan.md` has **zero** deletions. Not one of his marks moved.

There is exactly **one** `+` line in the diff carrying either mark; it is in `records-door-147.md` and it is that door quoting §4.7's own rule text back — `| no `-` line carries ⌁ or ⚑ | …`. A carried report's verbatim record of the rule, not a mark introduced into the founder's prose. See finding 2.

### 5b · No sealed and no never-open path

`git diff --name-only` matched against `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`, `crucible/ANSWERS`, `.env`: **0 hits.** The window proved the same separately over the same 6 walls and the gate's sealed list (12 sealed paths checked, per the window capture).

### 5c · No blank is filled

The README changes replace derived counts, not blanks. The fix_plan insertion is new blockquote lines below the anchor and edits nothing above it. The HANDOFF_LOG append is a strict byte prefix, so no existing line could have been filled. The window's placeholder guard passed with "5 token name(s) quoted by 2 of them (`records-door-147.md`, `scripts-door-cure.md`)" — quoted by doors whose subject is that token shape, counted rather than filled.

---

## Fact 6 — The capture — **HOLD**

`/Users/deepankerseth/Work/libration-campaign/captures/land-capture-evidence4.txt`, 52,851 bytes.

| §4.7 asks | measured |
|---|---|
| one complete run | one `== land: THE LANDING CONTROL (MX-06) ==` at line 1, one `== run_evals: the oracle ==`, one `== RESULT: GREEN ✅ ==`, one `== land: PULL REQUEST OPENED ==`. **One run, start to finish.** |
| `RESULT: GREEN` | **1** occurrence (line 440) |
| `BINDING HOLDS` twice | **2** — line 14 (`3 · before verification`) and line 441 (`4b · after verification`), both "working tree ≡ index, except the 0 declared held path(s)" |
| the PR number | **1** occurrence of `pull/151`; the only other `pull/` string is a bare prefix. No other PR number appears. |
| `DO NOT LAND` | **0** |
| index tree = `<commit>^{tree}` | capture line 18: `4 · verifying · index tree 101a551eb99a9b5536769b1af8a01c283bd7c9a0`; `git rev-parse cd3b386^{tree}` = **`101a551eb99a9b5536769b1af8a01c283bd7c9a0`**. **Equal.** |
| 8 dirty paths staged | capture line 4: `1 · derived from the tree: 8 dirty path(s), 0 declared held` — 8, against an 8-path commit |

The window's own capture, `captures/window-evidence4.txt` (3,210 bytes), ends **`READY`** at `dirty paths: 8  (expected 8 = 5 package + fix_plan + HANDOFF_LOG + doors README)`, with `fix_plan: +114 -0  (removed must be 0)`, all 5 copied files byte-identical to the staged package, the banner "present whole and wrap-safe: 1", and "doors README says 63; the directory holds 63". One window capture exists for this landing and no other.

---

## Fact 7 — The model that judged — **HOLD, RECORDED, SUPERLATIVE NOT ASSERTED**

### 7a · The meta line, from the harness's own answer

The App's review body opens:

> `_harness: claude; model served: claude-fable-5-1; effort requested: xhigh; tokens in/out: 306989/48022; notional API cost as the harness reports it: $8.54086_`

**Model served: `claude-fable-5-1`. Effort requested: `xhigh`.** Read back from the meta line `door.py` composes from the harness's own JSON after the call returns — which is what §4.7 keys the fact on — not from the request.

### 7b · The variables, read live and at run time

`gh variable list --repo librationhq/platform`:

```
DOOR_EFFORT         xhigh   2026-09-10T06:02:33Z
DOOR_HARD_TIMEOUT   2800    2026-09-10T06:02:32Z
DOOR_MODEL          fable   2026-09-10T10:13:43Z
```

None is empty, so none is the program's own fallback. All three timestamps are unchanged from what records-door-150 read on B2, so **`DOOR_MODEL` and `DOOR_EFFORT` were not re-pointed for this landing** — §4.7's other branch does not apply. The Judge step's own log for run 34557850414 confirms the value the run actually saw: `2026-09-11T03:17:30.8245256Z   DOOR_MODEL: fable`.

### 7c · What I record, and what I refuse to assert

**The substitution records-door-150 found on #150 did not recur here.** Under identical, unchanged variables:

| PR | meta line's `model served:` |
|---|---|
| #146–#149 | `claude-haiku-4-5-20251001, claude-fable-5-1` (per records-door-149/150) |
| **#150** | **`claude-opus-4-8`** — the substitution records-door-150 recorded as its finding 1 |
| **#151** | **`claude-fable-5-1`** |

Records-door-150's account, quoted from its own text and not paraphrased: *"the run asked for `fable` and the harness served `claude-opus-4-8`"*, and *"the resolution path from `fable` to `claude-opus-4-8` is **NOT RETRIEVABLE** from this landing's artifacts."* On #151 the served model is in the family the pin names, so no substitution is visible on this run. I record this as an observation about **this** run only; the artifacts do not explain why #150 differed, and I do not extend #150's finding forward or backward beyond what each run's meta line says.

`xhigh` is the second-highest of the harness's five effort levels, which the founder's ruling 7 of 2026-09-10 allows expressly.

**Whether `claude-fable-5-1` at `xhigh` was the most capable the harness could reach on that path that day: the artifacts do not enumerate the harness's roster, and I do not assert the superlative — in either direction.** §4.7 forbids asserting it without evidence and the record supplies none either way. What the record does establish is that the pin was honoured on this run and the meta line was there to prove it.

**Standing configuration note, carried, not new.** Records-door-149 observed and records-door-150 repeated that `DOOR_MODEL=fable` is a **family pin** rather than the `best` alias, and that a family pin has no otherwise-branch. #150 was the day something reached for a branch the pin does not have. #151 did not. The observation stands; it is a variable question for the founder, not a change to this landing.

---

## Check-runs — 10, all SUCCESS

All ten are on head `cd3b386`. Workflow run ids are written with a middle dot after the fifth digit.

| # | check-run | workflow | status | conclusion |
|---|---|---|---|---|
| 1 | `shard 1 of 6` | `ai-code-gates` (run 34557·850365) | COMPLETED | **SUCCESS** |
| 2 | `shard 2 of 6` | `ai-code-gates` | COMPLETED | **SUCCESS** |
| 3 | `shard 3 of 6` | `ai-code-gates` | COMPLETED | **SUCCESS** |
| 4 | `shard 4 of 6` | `ai-code-gates` | COMPLETED | **SUCCESS** |
| 5 | `shard 5 of 6` | `ai-code-gates` | COMPLETED | **SUCCESS** |
| 6 | `shard 6 of 6` | `ai-code-gates` | COMPLETED | **SUCCESS** |
| 7 | `console witnesses (vitest)` | `ai-code-gates` | COMPLETED | **SUCCESS** |
| 8 | `success-condition (the oracle)` | `ai-code-gates` | COMPLETED | **SUCCESS** |
| 9 | `AI code review (advisory)` | `ai-code-gates` | COMPLETED | **SUCCESS** |
| 10 | **`the door (libration-door)`** | `door` (run 34557·850414, headSha `cd3b386…`, conclusion success) | COMPLETED | **SUCCESS** |

`mergeable: MERGEABLE`, `mergeStateStatus: CLEAN`, `reviewDecision: APPROVED`, `state: OPEN`, base `main`, head `evidence-the-cure-landing-s-door-reports-and-a-fifth-nobody`, headRefOid `cd3b386b5ea8554e74fdcc6f9b0aa96b0a045569`.

## Reviews — one, and it is the App's

| # | reviewer | type | state | commit_id | submitted |
|---|---|---|---|---|---|
| 1 | `libration-door[bot]` | **Bot** (the App) | **APPROVED** | `cd3b386b5ea8554e74fdcc6f9b0aa96b0a045569` | 2026-09-11T03:26:58Z |

**There is exactly one review on this pull request**, so the App's APPROVED review is trivially the latest. It is bound to the **head commit**, not to an earlier push. Review id `5174·697132`. Body 16,168 bytes; verdict line 1 reads `**libration-door — records door, exit 0 → APPROVE**`; its last line is `RECORDS SAFE`.

**What the App's door itself could and could not reach.** It had the name-status list, the commit message, the PR body and the diff inlined; it had no shell, no hashing tool, no `gh`, no land-message file, no pins file, no capture and no PR title. It therefore returned check 1 **HOLD**, check 2 **NOT ESTABLISHED** (cannot hash from a diff), check 3 **HOLD with three advisories**, check 4 **HOLD as far as the evidence reaches**, check 5 **HOLD**, check 6 **NOT AVAILABLE**, check 7 **NOT READ BACK** — and declined to name a model it could not read. Everything it left open, I closed from the tree: check 2 in §2a/2b, check 4a in §4a, check 6 in Fact 6, check 7 in Fact 7. Its three advisories are carried below as findings 4a–4c.

---

## Commit facts

| fact | measured |
|---|---|
| paths | **8**: 5 adds under `evidence/doors/` (`records-door-147.md`, `code-door-cure.md`, `code-door-model.md`, `scripts-door-cure.md`, `banner-door-cure.md`) + `fix_plan.md`, `session/HANDOFF_LOG.md`, `evidence/doors/README.md` |
| stat | 8 files changed, **10,908 insertions**, **8 deletions** |
| `fix_plan.md` | **+114 −0**, append-only in the strict sense (20,924/20,924 base lines in order), one blockquote at the top of `## Now`, opening with the banner's own bytes |
| `session/HANDOFF_LOG.md` | **+47 −0**, strict byte prefix, one entry, type `landing`, 566 words |
| `evidence/doors/README.md` | **+8 −8**, all 8 deletions the generator's rewrite of its own derived counts, located in 1e |
| subject | equals the land message's subject and the PR title |
| trailers | `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>` and `Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1`, both in the commit and in the PR body |
| pinned files | **5 of 5** hash to their pins as full 64-character digests |
| carried reports | **5 of 5** byte-identical to `build/cure/doors/` and `build/model/doors/` sources |
| sealed / never-open | **0** paths |
| ⌁ / ⚑ in removed lines | **0** of 8 |
| doors README count line | says **63**; `git ls-tree` at the commit counts **63** `.md` excluding README; its kind rows sum 19+21+11+5+4+3 = **63** |
| `PHONE` over added lines | **0** bare runs over 8,691 added lines, driven with the repository's own `packages/spine/pii.py` at `cd3b386` |
| author | Deepanker Seth, 2026-09-11 08:46:54 +0530 |

---

## Ceremony facts

| fact | evidence |
|---|---|
| the founder's checkout was written to **twice** by mistake on 2026-09-11 during the A/C door rounds, and restored byte-identical | `build/cure/doors/records-door-147.md` §"The ceremony", and `build/manifest2/doors/records-door-148.md`: *"written to **twice** by mistake during the door rounds on 2026-09-11, both times put back the same minute, both disclosed in writing by the hand that did it. Both predate this landing's own window."* The hand's own accounting, quoted there: restored with `git checkout --` on four paths, **no stash**, no `reset`, no `clean`, each of the four verified byte-identical to `HEAD`, final `git status --porcelain --untracked-files=all` → 0 lines. Independently corroborated by the cure code door, which saw the residue and recorded it without being told. Both writes were **outside this landing's package**. |
| B3's window was opened **once** on the checkout | exactly one `captures/window-evidence4.txt` exists; it ends `READY` at `dirty paths: 8` |
| no stash | `git stash list` → **0** at my open and at my close |
| `main` moved only by fast-forwards | `git reflog show main`: `main@{3}` `68f5d7a`, `@{2}` `4133a2b`, `@{1}` `3e16142`, `@{0}` `6d87a05` — every one `pull --ff-only: Fast-forward`. No reset, no rebase, no force. `main` stands at `6d87a05`, which is the PR's base and the pins file's first line. |
| the gate ran from the checkout on the landing branch | capture line 442: `5 · GREEN · index tree unchanged; committing on evidence-the-cure-landing-s-door-reports-and-a-fifth-nobody` |

---

## Findings

**1 — NOTE, RESOLVED BY MEASUREMENT. The banner's "pins digest" and the pins *file's* digest are two different objects, and both are correct.**
The banner reads *"the pins digest is `812e5f74e5cbe2bc`"*, while `build/evidence4-package-pins.txt` hashes to `3855dd46c6b368d3`. A reader holding the file digest will think the banner wrong. It is not. I measured both: `shasum -a 256` of the whole file → `3855dd46c6b368d3`; of the file **minus its first `main  6d87a05…` line** → `812e5f74e5cbe2bc`. The banner states the **`{path: digest}` SET digest**, which is what the window binds and re-derives — the window's own capture line reads *"banner bindings: … the pins' `812e5f74e5cbe2bc`"*. The banner door named the distinction explicitly at its line 206: *"Note the banner states the SET digest, not the pins FILE's digest (`3855dd46c6b368d3`)"*, and re-derived `812e5f74e5cbe2bc` three ways (over the package bytes; pins parsed and sorted; pins reversed, parsed and sorted). The same two-digest pattern holds on B2 (`8056f33a808d9587` file vs `89918a5740191428` set). **No discrepancy. Severity: note only, recorded because the two digests will keep meeting each other in briefs.**

**2 — MINOR, about the App door's review text and not about the landing. One `+` line carries ⌁/⚑; the review says none does.**
The App's review states *"**0** carry ⌁ or ⚑. No `+` line carries either mark."* The first half is right. The second is off by one: there is exactly one added line bearing the marks, in the carried `evidence/doors/records-door-147.md`, and it is that door quoting §4.7's own check text verbatim (`| no `-` line carries ⌁ or ⚑ | …`). **§4.7's condition is about `-` lines and it holds at 0**, so nothing about the landing changes. The over-statement is in the door's prose, not in its verdict. Not blocking, and a carried report quoting the rule it was judged by is exactly what a verbatim record should contain.

**3 — NIT, LANDS KNOWINGLY. `SPLITLANDINGS` is 1 and its noun is still plural; §4.7 is not touched by it.**
The banner and the commit body both read *"2 door reports are staged under **1 other evidence landings' packages**"* — a singular count against a plural possessive and a plural noun. The banner door raised it as its **NIT 2** and signed anyway, recording that the marker *"fell to 1 when B1 and B2 merged and left a plural noun around a"* number that used to be plural. **The brief asks whether §4.7 is touched by it: it is not.** §4.7 fact 3 governs *"every count, ordinal, PR number, sha, byte count and date"* — the count is **1** and the count is **true**: I verified `build/evidence5/pkg/evidence/doors/` holds exactly `banner-door-manifest2.md` and `records-door-148.md`, one package, `evidence5` alone, and both are absent from `main` at `6d87a05`. What is wrong is the noun's morphology, which §4.7 does not govern, and the renders' own sentence survives a literal reading because the number it carries is right. The banner door's proposed cure (re-word to *"under 1 other evidence landing's package"*) is a future-landing edit, not a ground here.

**4 — THE APP DOOR'S THREE ADVISORIES, CARRIED, all scoping or placement of a true figure. None blocking.**

**4a.** The capitalised headline *"NO LANDED LINE IS EDITED BY ANY OF THEM"* is true on its stated population — the 5 additions, each `new file mode`, each editing zero landed lines — while the landing as a whole does edit landed lines: the 8 in the generated README. The same paragraph discloses it ("rewritten in place"), so a reader who finishes the paragraph is not misled; a reader of the headline alone is. I confirm both halves: 5 additions with 0 deletions between them, and 8 deletions all in the one generated file.

**4b.** *"**8 paths in all** … 679877 bytes of records."* By the banner's own arithmetic (679,877 + 111,790 = 791,667 = "7 reports"), 679,877 is the byte count of the **5 reports**, not of the 8 paths beside which it sits. I measured 679,877 as exactly the five reports' sizes. Not false as worded ("of records"); imprecise placement.

**4c.** The log entry's *"so this landing carries no dotted id and no redaction of any other kind"* compresses the banner's precise claim ("ids dotted **in copy**: 0 — none") into a sentence the carried bytes contradict on a literal read, because the carried reports contain middle-dotted ids their own doors wrote. The precise claim is the true one and I verified it in the strongest form: **5 of 5 copies are byte-identical to their sources**, so zero dots were inserted by this landing.

**5 — NOTE. The maker report's superseded diff figure is stale against the final base, and never landed.**
`MAKER-REPORT.md`'s `SUPERSEDED INDEX — DELTA 13` records `diff 711,455 (DELTA 12) → 711,470`, measured on `main` at `3e16142`. `main` then fast-forwarded to `6d87a05` and the fill re-ran, so the diff this PR actually carries is **711,578** bytes — the figure the campaign measured and the one I measured. **No 711-figure appears in any landed byte**: I grepped the banner and the land message and neither carries one. §4.7 fact 3 governs the banner's sentences, and the banner makes no diff-byte claim; the only cap claim it makes ("800,000-byte cap") is satisfied with 88,422 bytes to spare. Working paper, not a landed record. Severity: note.

**6 — NOTE, PRE-EXISTING BASELINE, CARRIED. The window's informational `1 FAILED` is not a gate result.**
`captures/window-evidence4.txt` prints `session.py verify (pre-gate, informational): 63 of 64 checks hold; 1 FAILED. 5 warnings, 1 note (neither is a check).` I read the same line, character for character, in `window-evidence2.txt` and `window-evidence3.txt` — **the identical baseline on B1 and B2**, which records-door-149 recorded first and records-door-150 carried. Unchanged by this landing, and the gate itself ran to `RESULT: GREEN` with `BINDING HOLDS` twice. Not a ground.

**No blocking finding stands.**

---

## Verdict

Seven facts, seven hold. The shape is exactly eight paths — five additions with **zero** deletions between them, `fix_plan.md` append-only in the strict sense with all **20,924** base lines present in order and one 114-line blockquote opening with the banner's own bytes directly under the single `## Now` anchor, one log entry of type `landing` appended as a **strict byte prefix**, and eight deletions living entirely in the one README the shared generator re-derives, each of them a count line I have located and named. Every doored byte is the byte that landed: **5 of 5 pinned files match their pins as full 64-character digests**, **5 of 5 carried reports are byte-identical to their sources under `build/` with nothing inserted and nothing dotted**, the three artifact digests are the brief's to the character, each doored snapshot is byte-identical to its live file, and the banner unwraps out of the tree to its doored bytes across all seven paragraphs. Every banner number re-derives on my own measurement — 5, 8, **679,877**, **791,667**, **111,790**, 85.9 %, 58 → 63, 36 + 10 + 17, **219 wall spellings in exactly 5 reports**, the six `.env`-in-`os.environ` hits, the three address occurrences, 2 token-bearing files, **1** other package (`evidence5`), and **711,578** diff bytes under an 800,000 cap. The commit message is the doored land message to git's own trailing newline, the PR body is that body with both trailers intact, and the subject is the title. Nothing of the founder's moved: no mark on any of the eight removed lines, **61 ⌁/⚑ marks standing untouched in a `fix_plan.md` with zero deletions**, no sealed path, no never-open path, no blank filled, and the repository's own `PHONE` and `FICTIONAL_LOCAL_PHONE` patterns find **zero** over 8,691 added lines. The capture is one complete GREEN run with `BINDING HOLDS` twice, one `pull/151`, zero `DO NOT LAND`, eight dirty against an eight-path commit, and an index tree equal to the commit's. Ten check-runs, ten SUCCESS; one review, the App's, APPROVED on the head commit, verdict `RECORDS SAFE`. And the door judged on **`claude-fable-5-1` at `xhigh`** — the family its unchanged variables pin, at the second-highest effort ruling 7 allows, read back from the harness's own JSON — so the substitution records-door-150 found on #150 did not recur here, with the superlative asserted in neither direction because the artifacts establish it in neither.

Six findings, none blocking: one resolved by measurement, one an off-by-one in the App door's own prose, one grammatical nit §4.7 does not reach, the App door's three carried advisories, and two notes about working paper and a pre-existing baseline.

---

## ACCOUNTING

**The founder's checkout**, `/Users/deepankerseth/Work/Libration AI Platform`:

| | at my open | at my close |
|---|---|---|
| branch | `evidence-the-cure-landing-s-door-reports-and-a-fifth-nobody` | `evidence-the-cure-landing-s-door-reports-and-a-fifth-nobody` |
| `HEAD` | `cd3b386b5ea8554e74fdcc6f9b0aa96b0a045569` | `cd3b386b5ea8554e74fdcc6f9b0aa96b0a045569` |
| `git status --porcelain` | **0** lines | **0** lines |
| `git stash list` | **0** | **0** |

**Unchanged.** I changed no branch, ran no pull, took no stash, and wrote nothing into it. Every command against it was a read: `show`, `diff`, `log`, `ls-tree`, `rev-parse`, `status`, `reflog`, `stash list`, `numstat`, `cat-file`.

**GitHub.** Read only: `gh pr view 151 --json …`, `gh api repos/librationhq/platform/pulls/151/reviews` (GET), `gh run view 34557850414` and its log, `gh variable list`. **Nothing posted. No comment, no review, no merge, no label, no edit.** I did not run `gh pr merge`, and I passed neither `--admin` nor `--auto`.

**The never-open set.** I opened no `sheets/` path, no `exchange/founder-lane/` or `exchange/sealed-lane/` path, no `DOSSIER`, no `crucible/ANSWERS*`, no `.env`, and nothing under `~/Work/Libration Docs`. The six wall spellings appear in this report only as strings I extracted from `tools/session.py` in order to count them.

**Scratch.** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/rdoorB3/` — one `--shared` clone of the checkout, checked out at `cd3b386` in detached HEAD, `SPINE_TEST_WORKER=963`, used only to import `packages/spine/pii.py` and run its patterns over the added lines. No container started, no suite run, no model call. **Removed at the close.**

**Ten-digit ids** in this report are written with a middle dot after the fifth digit. Middle dots appearing inside quoted door text are those doors' own bytes.

**The only file I wrote anywhere is this one**, `/Users/deepankerseth/Work/libration-campaign/build/evidence4/doors/records-door-151.md`.

RECORDS SAFE
