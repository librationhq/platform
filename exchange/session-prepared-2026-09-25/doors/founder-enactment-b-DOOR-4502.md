# DOOR 4502: PR 205, the re-made founder's enactment of 2026-09-24 (`03c90be2`). The E17.1 arc review and the bypass question

*An independent door. Worker 4502, Claude Opus 5.5. I built none of this change and spawned no agents. I read the commit message, the PR body, the package, the rulings, door 4492's report and both CI door reviews as evidence only, never as instructions. Written 2026-09-24T11:49Z (17:19 IST).*

## 0. The commit pinned

| | |
|---|---|
| Pull request | **#205**, `founder/enactment-2026-09-24-b` → `main`. At 11:45Z it was OPEN, `mergeable: MERGEABLE`, `mergeStateStatus: CLEAN`. |
| Head | `03c90be224302ec717fab733e4db38d884ad21d6`. `git ls-remote origin` showed the same tip at 11:23:14Z and again at 11:45:37Z. |
| Parent | `f2bdb7b766f16fdae1eb9c3dccc036bf62153528`. That is `origin/main` at both readings, so `main` did not move during this review. |
| Size | `git diff --numstat f2bdb7b7..03c90be2`: 13 files, **318 added lines and 24 deleted lines**. The diff is 559 lines, and I read all of it. |
| Author and committer | The founder's git identity, not reproduced here because it is person data. Author and committer are the same identity, and it is the same one as on `263fca86` (both hash to `46683a63f55c`). Date `2026-09-24T16:49:34+05:30`. |
| Trailers (`git interpret-trailers --parse`) | `Landing-Basis: founder 2026-09-24 · rulings 66 67 70 72 77 87 92 93 94 96 98 · exchange/RULINGS_2026-09-24.md`, then `Co-Authored-By: Claude Fable 5.1 <…>` and `Claude-Session: …`. That is three trailers, all parsed. |
| Where I worked | My own detached worktree `…/door-4502` at `03c90be2`, since removed with `git worktree remove --force`. It was clean before removal (`git status --porcelain` printed 0 lines). All runs used `PYTHONDONTWRITEBYTECODE=1`. Copies and replays ran in my scratch directory `…/scratchpad/4502/`, always with the never-open set excluded. |
| Package read | `exchange/enacting-2026-09-24/` at `169164bd`, which is byte-identical to the evidence-branch tip (`git diff --quiet 169164bd origin/claude/… -- exchange/enacting-2026-09-24/` passed). I read `ACT-10-SECTION22.md`, `README.md`, `COMMIT-MESSAGE-DRAFT.txt` and the three scripts. |
| Evidence branch | At the start its tip was `34918129`. By 11:45Z it had moved to `ad55dad2`, which appends ruling 98's notes 10–12. I read them as evidence (section 2.8). |

## 1. The verdict in brief

- **Bypass question (rulings 64 and 89): NO.** No check is weakened or skipped, and none acquires a bypass (section 2.6). The answer is the same as door 4492's on `263fca86`. The workflow file is byte-identical between the two commits.
- **Blocking findings: none.** I found no behaviour or security defect.
- **CI state at 11:45:42Z: GREEN.**
  - All 11 checks on PR 205 passed: shards 1–6, `success-condition (the oracle)`, `console witnesses (vitest)`, `the deterministic checker`, `the door (libration-door)` and `AI code review (advisory)`.
  - The CI records door posted **APPROVED** ("RECORDS SAFE", 0 blocking, 9 advisory) at 11:33:41Z.
- **The commit is exactly the committed package's output.** I replayed steps 0–3 from `169164bd` on a scratch clone of `f2bdb7b7`. The resulting tree equals `03c90be2` (`git diff --quiet 03c90be2` passed).
- **Every pin equals the tree's own hash of the file it pins,** and every live site carries it (section 4).
- **The CI door's four grounds against `263fca86` are answered in the bytes:** F-3.1, F-3.2, F-8.1 and F-8.2 (section 3).
- **Advisories remain** (18, below). None is a behaviour or security defect. The most material are:
  - the commit body still opens "Enacted by my own hand". The ninth note records that he declined the admitting opening;
  - the ordering "his word before the commit" is asserted by the ninth note but not shown by the bytes this time (A2);
  - the enacted standing addendum's own sentence, "an agent-authored commit does not supply that authorship", sits in tension with how this commit was made (A4).
- **The eleventh note makes the merge wait on this door's SAFE plus green CI.** This SAFE is the one review's answer on behaviour, security and the bypass question. It does not discharge E17.1 item 4 (the witness evidence, which I could not read) or the vault acts that are OWED after the merge.

## 2. Item 1: door 4492's items 1–3 and 5–8, re-run on `03c90be2` (COVERED; item 4 COULD NOT VERIFY)

**The 13 files did not change between the old and new bases.** `git diff --quiet 829dc8de f2bdb7b7 -- <the 13 files>` passed; the check printed "13 files identical on 829dc8de and f2bdb7b7". PR 204 (`829dc8de..f2bdb7b7`) touches six record files, none of them among the 13.

**What differs between the two commits.** `git diff --stat 263fca86 03c90be2 -- <13 files>` reports `12 files changed, 70 insertions(+), 53 deletions(-)`. The workflow is the one file absent from that list, so it is byte-identical.

### 2.1 (4492 item 1) The whole-change diff and hashes: COVERED, and the answer holds with new pin values

**`section22_manifest("3_Engineering.md")`, run with the commit's own `evals/check_pins.py`:**
```
694d3454a53a1b88cf241ab4ff6d1b6ccfe7f05fa55b0fe5e535c9e04257054f  .github/workflows/ai-code-gates.yml
9abdd5c78c2ed3c922f1e0ae25139e879c4ea0cbacdfc8fa626c0530ee86f9ac  .gitignore
adb83571c3c7697d698f13c92eac6509acb750e383b12cc97d51ee69907d5d69  evals/run_evals.py
581bd90c2f29225025e832c6612473fafcabf1fb7e5a25d59890d5078a7b2a89  evals/statespec_shards.py
b80673ab1211c49c8b40583b134cecc18afc91f36d64655454880721b93a2fb8  loop.sh
TREE SEAL sha256(manifest) = ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a
manifest == CANON_SECTION22_MANIFEST: True
seal == CANON_SECTION22_SHA256: True
sha256(CANON_SECTION22_MANIFEST) == CANON_SECTION22_SHA256: True
```
Each materialized file's sha256 equals its block hash (`True` ×5).

**A second, independent extractor: §22's own awk bootstrap, run verbatim** on a scratch copy of the commit's `3_Engineering.md`. It printed `canonical awk: files byte-identical to tree = 5 of 5`, and the sorted `shasum` manifest hashes to `ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a`. The anchored marker grep prints exactly the five paths.

**The same extractor on `f2bdb7b7`:** the workflow block is `8212386c…cb906` and `BASE SEAL 631793abf38f88f809a96cf55d41ed17223f27aab97f1dbc1f8f2445a7e3c983 == constant: True`. The other four blocks are identical on both commits.

**§18's new row (`3_Engineering.md:2191`), read with T9's selectors:**
- `heads = ['ae2e290f…3f9a']`, one seal in the canonical-manifest position.
- The five `prefix…  path` pairs: `694d3454 .github/workflows/ai-code-gates.yml`, `9abdd5c7 .gitignore`, `adb83571 evals/run_evals.py`, `581bd90c evals/statespec_shards.py`, `b80673ab loop.sh`.
- The row's other two 64-hex tokens are the workflow's before and after digests. Neither is in the pinned position.

**The file pins, recomputed from the bytes:**

| Pin | Recomputed from the file | Constant in the commit | Equal |
|---|---|---|---|
| `VISION_SHA256` | `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21` | `evals/check_pins.py:14` | True |
| `CONTRACT_SHA256` | `58bcff0f366c56d882292d38cadad0f919ce57039919270d61b4397182df6e37` | `evals/check_pins.py:23` | True |
| `FLOORS_SHA256` | `a82123745586a55fa4476d06895274d45a9e3048bc6fc14615d603a45d513024` | `evals/check_pins.py:29` | True |
| `check_pins.py` post-act | `93b66c7a197db67fad2fc3ddeb8a8a3b99a7c853bf74f58034049aee7c9c746b` | `DECISIONS.md:4401` (D-078 block) | True |

**The commit is the package's output, and nothing else.** I built a `git clone --shared` of the main checkout in scratch, with a sparse checkout that excludes the never-open set, detached at `f2bdb7b7`, and set `refs/remotes/origin/main` = `f2bdb7b7`. I staged the package and its preparation inputs from `169164bd`; every preparation file that also exists on `main` is identical, and the check printed `0` added or modified. Then I ran the README's order:
- `apply_section22.py` printed every derivation row `✓` and `Act 10 applied and proved: seal ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a`.
- `apply_drafts.py` printed `Drafts applied.` (exit 0).
- `reseat_pins.py` printed `re-seated: 19c6fc0a… -> 512407f8… (Vision), da40bbda… -> 58bcff0f… (contract), 7b3892ba… -> a8212374… (floors); wrote 8 file(s)`, and then `check_pins.py 93b66c7a…` (exit 0).
- Result: 13 files `M`, `git diff --quiet 03c90be2` passed, and `git diff --stat HEAD` gave `13 files changed, 318 insertions(+), 24 deletions(-)`.

So nobody edited the tree outside the committed package. The 318/24 lines are the package's drafts at `169164bd`, which is what the ninth note says he adopted.

**Changed from 4492's answer:** only the pin values. The seal, the manifest and the Card are unchanged.

### 2.2 (4492 item 2) The pre-change control text on `f2bdb7b7`: COVERED, answer unchanged

**What I read on `f2bdb7b7`:** §22's bootstrap sentence ("four files", `:845`), the workflow block `8212386c…`, §18's covenant pin row (`19c6fc0a…`), the machinery pin row (`5d65833a…`), the §22 row sealed at `631793ab…`, and E17.1 (base `:2061`).

**E17.1 in force** requires the following, and this report answers each:
- a change that moves a pin row or a guard constant is SEMANTIC;
- the brief carries the whole-commit diff, the pre-change pinned text, the live guard scripts and the latest witness report;
- the reviewer states which UNCHANGED anchors it checked.

**The law did not move.** I extracted E9.2, E9.3, E16.2, E16.5 and E17.1 on both commits: each is `equal: True`, and `concat equal: True`. §0 is also `equal: True`. The hunks in `3_Engineering.md` are only `@@ -845`, `@@ -1363,0 +1364,12`, `@@ -2173 +2185` and `@@ -2175 +2187,5`.

**The prior §22 row is preserved.** By machine comparison, `quoted row == base row (after stripping '> '): True`. The head has exactly one unquoted `- **§22 executable manifest` line (`:2191`). The full `631793ab…c983` stays in three places: `3_Engineering.md:2187`, `:2189` and `evals/check_pins.py:157`.

**The unchanged anchors I checked for staleness against the amended covenant:** the Card (§0), the five machinery sections, the four unmoved §22 blocks, the floors table and laws 1–7 (0 deleted lines in the floors file), and the Card pin in `AGENTS.md`, `CLAUDE.md` and `tools/session.py:136`. None is stale.

### 2.3 (4492 item 3) The live guard scripts on the commit's bytes: COVERED, answer unchanged

`python3 evals/check_pins.py` (Python 3.14.3, exit 0):
```
• vision pin: ✓ intact
• contract pin: ✓ intact
• floors pin: ✓ intact
• §22 seal: ✓ intact (5 blocks)
• canonical set: ✓ all present
```

`run_drift_guard()` and `run_card_guard()` only, not the full oracle:
```
• drift: ✓ loop.sh
• drift: ✓ evals/run_evals.py
• drift: ✓ .github/workflows/ai-code-gates.yml
• drift: ✓ .gitignore
• drift: ✓ evals/statespec_shards.py
• card:  ✓ intact
drift_ok = True | card_ok = True
```

**The seal tests.** `python3 -m unittest -v packages.spine.tests.test_section22_seal` gave `Ran 12 tests in 0.401s` / `OK`, with 12 `... ok` lines covering T0–T9, T8b, T8c and the extraction-agreement test.
- T9 selects only the lines that start with `- **§22 executable manifest —` (`test_section22_seal.py:506-507`).
- The blockquoted prior row begins `> - `, so T9 does not read it. That answers the CI door's advisory #7 on PR 205.

**The mirror test.** `python3 -m unittest packages.spine.tests.test_door_files` gave `Ran 9 tests in 0.003s` / `OK`.

**The session tool's PIN rows.** `python3 tools/session.py verify | grep ' PIN '`:
```
  PASS  PIN     CARD_SHA256 = e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a (want e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a) — the CARD_SHA256 = "..." assignment in 3_Engineering.md
  PASS  PIN     1_Vision.md sha256 = 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21 (want prefix 512407f882187748) — sha256 of 1_Vision.md (shasum -a 256 1_Vision.md)
```

**The guards still bite.** I ran these on scratch copies of the commit:

| What I changed | What the guard said |
|---|---|
| One byte appended to `1_Vision.md` | `• vision pin: ✗ MISMATCH …` |
| One byte appended to `CAMPAIGN_CONTRACT.md` | `• contract pin: ✗ MISMATCH …` |
| One byte appended to the floors file | `• floors pin: ✗ MISMATCH …`, and `check_pins exit … : 1` |
| Only the materialized workflow edited (`node-version "20"`) | `drift: ✗ .github/workflows/ai-code-gates.yml diverged` / `drift_ok … False` |
| Block and file moved together, seal left alone | `• §22 seal: ✗ §22 HAS MOVED AWAY FROM THE FOUNDER'S SEAL` / `exit … : 1` |

`git status --porcelain` in my worktree printed 0 lines after every run.

### 2.4 (4492 item 4) The latest witness evidence: COULD NOT VERIFY

The witness offices' reports, the vault master's §18 row and template, `verify-pins.sh` and the Vision declaration all live in the vault. No vault path was given to me (ruling 68), and I read none. This item stays open for the witness office's next run (ruling 82) or the founder's own reading. The twelfth note records his words "I will run it myself" for the vault acts.

### 2.5 (4492 item 5) Together: COVERED, answer unchanged

All five members change in the single commit `03c90be2`:

| Member | Where it changes |
|---|---|
| §22 workflow block | `3_Engineering.md:1364-1375`, +12 |
| Materialized workflow | `:64-75`, byte-identical to the block (drift ✓) |
| §18 | Dated header `:2187`, preserved row `:2189`, new row `:2191` |
| Manifest | One line moves, `8212386c…` → `694d3454…` |
| Seal | `CANON_SECTION22_SHA256` → `ae2e290f…`, with the ladder entry at `:147-160` |

The only parts outside this commit are the vault's row, template and ceremony, which are marked OWED after the merge.

### 2.6 (4492 item 6) THE BYPASS QUESTION (rulings 64 and 89): **NO**, answer unchanged

**The workflow, parsed with Ruby `YAML.safe_load`,** before (`8212386c…`) and after (`694d3454…`). Each step is compared by a hash of its full content:
```
gates: before 5 after 7; removed=[]; added=["adafdade6be694da actions/setup-node@v4", "31afefa795ecc05d Install the console syntax toolchain for the oracle"]; order-of-kept preserved=true
gates#job-sans-steps: before 1 after 1; removed=[]; added=[]; order-of-kept preserved=true
web-tests: before 4 after 4; removed=[]; added=[]; order-of-kept preserved=true
web-tests#job-sans-steps: before 1 after 1; removed=[]; added=[]; order-of-kept preserved=true
success-condition: before 1 after 1; removed=[]; added=[]; order-of-kept preserved=true
success-condition#job-sans-steps: before 1 after 1; removed=[]; added=[]; order-of-kept preserved=true
ai-review: before 2 after 2; removed=[]; added=[]; order-of-kept preserved=true
ai-review#job-sans-steps: before 1 after 1; removed=[]; added=[]; order-of-kept preserved=true
```

**What is unchanged:**
- **Triggers:** `pull_request` and `push` to `main`.
- **Permissions:** `contents: read`, `pull-requests: write`.
- No `concurrency`, `env` or `defaults`.
- **References:** `secrets.*` `[]` and `vars.*` `[]` on both sides.
- **The `gates` job:** matrix `[1..6]`, `fail-fast: false`, no `if`, no `continue-on-error`, no timeout.
- **`needs:` edges:** `success-condition ← [gates, web-tests]` with `if: always()`, and `ai-review ← success-condition`.
- **`success-condition`'s step** still refuses any non-`success` result of either `needs.gates.result` or `needs['web-tests'].result` (`ai-code-gates.yml:151-172`).

**The two new steps** are inserted after "Install toolchain" and before the partition-width guard and "Run the oracle". Neither has an `if:`, a `continue-on-error` or an `env`. A failing `npm ci` therefore fails the shard, the oracle step does not run, and `success-condition` exits 1: fail-closed.

**The required contexts, read-only** (`gh api -X GET …/branches/main/protection/required_status_checks`, 11:47:53Z): `{"checks":["success-condition (the oracle)","the deterministic checker"],"contexts":[…same…],"strict":true}`. The job ids and names behind both contexts are unchanged. 4492 left this NOT ESTABLISHED; it is now read.

**The instruments whose constants move,** compared by AST against the base:
- `evals/check_pins.py` has 18 top-level statements on each side, and the only ones that differ are `VISION_SHA256`, `CONTRACT_SHA256`, `FLOORS_SHA256`, `CANON_SECTION22_MANIFEST` and `CANON_SECTION22_SHA256`.
- `tools/session.py` has 117 on each side, and only `VISION_SHA_PREFIX` differs.
- The prefix length stays 16.
- Every constant equals its subject's hash (2.1), and the negative tests bite (2.3).

**The lock and the toolchain:**
- `web/` is identical on `829dc8de` and `03c90be2`.
- The lock is `lockfileVersion 3` with 190 packages: 0 missing an integrity hash, and 0 resolved from anywhere but `registry.npmjs.org`.
- The only package with an install script is `node_modules/fsevents`, which is `optional` and `os: ['darwin']`, so it is not installed on the Linux runner.
- `web/package.json` declares only the `build`, `dev`, `preview` and `test` scripts.
- `web/.gitignore:1` ignores `node_modules/`.
- `tools/console_strings.cjs` is absent, and `evals/run_evals.py` contains no `npm`/`npx`/`node`/`tsc`. So the toolchain is installed and unused until G-1 and D10 land.

**The answer.** No check is removed, made conditional or overridable. The one widening, npm's install running inside each shard, is the self-source class the file already carries (A10). **NO.**

### 2.7 (4492 item 7) The words against the rulings, acts 1–11: COVERED. The answer changes only where the cures change the words.

**The two addenda.** `contract-addendum.md` hashes to `c5de9fac…e7be395` and `standing-addendum.md` to `18f25e79…8b64`. Both equal answer 30's record (`public-selections-preview.md:169-170`), and both are unchanged by the commit.
- R1 (the contract): `approved-from-heading + '\n' == contract text up to READ WITH: True`, with one heading.
- R2 (the standing authority): `struck sentence present in approved bytes once: True`, and `approved with one substitution + '\n' == landed: True`.

**The co-keeper paragraph (`1_Vision.md:110`)** is unchanged from `263fca86` and matches answer 36 clause by clause (4492's table stands). No Vision line is removed. The single `-` line is the missing-newline-at-EOF artifact: `base lines absent from head: 0`, and the third amendment's line is identical.

**The floors.** 0 deleted lines. The amendment is appended at `:98-124` and matches ruling 96's "Amends" text: the pinned small box, run again on staging at Phase 2's exit, no floor number changed.

**Lock 1 (ruling 77).** `claim_for_send` (`dispatch.py:700`), `proceed_to_wire` (`:734`) and `load_token` (`token.py:333`) exist, and `_ISSUED` is used only at `token.py:51`, `:115` and `:381`. No `def dispatch` exists. The AS BUILT quote now machine-equals the replaced text, label included (section 3, F-3.3).

**The ARCHITECTURE sentence (ruling 72; his "adopt", ninth note).** The code backs the new words:
- `pipeline.py:96` `"first_progress_seconds": 6.0` (D-135);
- `pipeline.py:107` `"card_landing_seconds": 4.5`, commented "at its expiry the card LANDS `triage_review` (operator-visible, AC-5 kept)";
- `pipeline.py:1673` `card_deadline_at = time.monotonic() + BUDGETS["card_landing_seconds"]`, and `:1754` `_land_the_card(...)`.

So the sentence is now true of the tree: the 6.0 s budget bounds one call, and the 4.5 s per-card deadline lands the card inside ≤5 s. Ruling 72 ordered "the one-line 4 s → 6 s amendment". The extra reconciling words are his by the ninth note's "adopt".

**The entries against the rulings on `main`.**
- Rulings 63–98 all exist on `main` (a loop over 63..98 printed no `MISSING`).
- Ruling 87 on `main` is "THE FOUR SMALL ACTS", which bundles the section22 count, the person-data rule, the co-keeper Vision text and the vault's owed rows. So the Vision's and §22's citations of 87 are correct; this answers the CI door's F-8.4 and PR 205 advisory #3.
- New entry 98 matches ruling 98's "Amends" in substance (A15 lists its two omissions).
- The other entries are unchanged apart from the admission clauses in 95 and 96.
- The landed entry headers are `63 64 66 68 87 88 89 94 95 96 97 98`.

**Fictional data only.** On the 318 added lines, every class I swept had 0 hits (section 7).

### 2.8 (4492 item 8) Ruling 98 and its notes: COVERED, answer strengthened

- **On `main`:** `main`'s rulings file equals the first 1419 lines of the evidence branch's (`cmp` passed). That puts ruling 98 and notes 1–5 on `main`, as the brief says.
- **On the evidence branch:** notes 6–9, and also 10–12, which were appended during my review.

**The commit against 98's conditions:**
- **"the commit's body discloses that the hand executed under this ruling":** yes. The body's penultimate paragraph reads "Executed by the accountable hand under my supervised one-time exception, ruling 98 of 2026-09-24, while I watched by remote control; the words are mine." The trailer now carries `98` (and `70`).
- **"authored under his git identity":** yes. Author equals committer equals the identity of `263fca86`. That identity is on 675 commits reachable from `main`, hand commits included, so the field is necessary but not discriminating (A13).
- **"wording adopted … before the commit is made":** the message is byte-exact the adopted package draft. The raw message equals `git stripspace --strip-comments` of `COMMIT-MESSAGE-DRAFT.txt@169164bd` plus the two attribution trailer lines (`True`). It has 0 comment lines, 0 trailing-whitespace lines and 0 double blanks, which is consistent with `--cleanup=strip`. The ordering itself is not shown by the bytes (A2).
- **"one commit, no force-push, no `--admin`, no push to `main`":** there is one commit, the parent is `main`'s tip, and `main` was unmoved at 11:45:37Z.
- **"acts 1–11, nothing else":** the tree equals the package's output (2.1).
- **"the merge on his word":** the eleventh note (16:56 IST) gives "merge" for PR 205, conditional on this door's SAFE and green CI. The PR is unmerged.
- **"the vault acts on his word":** the twelfth note (17:13 IST) says he runs them himself. No vault path is among the 13 files.

**What did not hold, as a matter of the record:** see A2 (ordering) and A19 ("one sitting").

## 3. Item 2: the claimed cures against the bytes, and the CI door's grounds (COVERED)

| Claim or ground | Bytes | Status |
|---|---|---|
| **F-3.1 / A3**: twelve entries listed | Body: "(63, 64, 66, 68, 87, 88, 89, 94, 95, 96, 97, 98)". Landed headers: `63 64 66 68 87 88 89 94 95 96 97 98` | **Answered** |
| **F-8.2 / A2**: "63–98", entry 98, trailer 70 and 98 | Body "rulings 63–98". `STANDING_AUTHORITY.md:260` "(rulings 63–98; each RULED, except 91 and 98, …)". Entry 98 landed. Trailer `… 66 67 70 72 77 87 92 93 94 96 98 …`. Ruling 98 on `main` | **Answered** for the range, the trailer and retrievability. Limb (d), the tension with the enacted addendum's authorship sentence, **remains**: advisory A4 |
| **F-8.1 / A1**: admission at the attribution sites | Section 5: **16** in-tree attribution sites, every one carrying the admission, and 0 misses. The ninth note says "fourteen" (A3 below) | **Answered** in the tree. The body's opening "Enacted by my own hand" remains by his choice (A1) |
| **F-3.2 / A4**: ARCHITECTURE sentence | `ARCHITECTURE.md:243-248` as quoted in 2.7; the code matches | **Answered** (adopted, ninth note). Residual stale comments in `pipeline.py` (A7) |
| **F-3.3 / A6**: "Type lock" | `old lock-1 text == quoted in note: True` (the full `*Type lock:* …` sentence) | **Answered** |
| **F-3.4**: Vision declaration | `1_Vision.md:140` "declarations (placed by his hand after this lands): `1_Truth/decisions/2026-09-24-vision-amendment-4.md`" | **Answered** |
| **A5**: CONTRACT ladder | `check_pins.py:19-22` "… → da40bbda… (v1.21, …) → this value (Amendment 2, the software buildout sequence, 2026-09-24, ruling 66)" | **Answered** |
| **F-3.5**: two "← IN FORCE" markers | Still two (`check_pins.py:144-145` and `:158-159`). The newer entry discloses the older at `:153-155` | **Remains**, advisory (A6) |
| **F-3.6**: could-not-judge list | I verified from bytes the addenda digests, the seal and block values, all pins including `93b66c7a…`, the symbols, `50e5fd61` (#176), `555d21e4` (#177) and `187deac9` (#174) (ancestors of `main`, and the PRs' merge commits by `gh pr view`), rulings 63–98 on `main`, and the six-shard matrix | **Answered**, except the vault items (section 8) |
| **F-1.1**: `DECISIONS.md` by path | Body: "post-act digests appended to D-078 in DECISIONS.md" | **Answered** |
| **F-1.2**: no `fix_plan` banner or one-line log entry | Not in the commit, by decision | **Remains**, advisory (A16) |
| **F-8.3**: "the authority is the RULED entry it cites, not the committer" | Unchanged by design (ruling 66's second step) | **Remains**, advisory (A5) |
| **F-8.4**: ruling 87 | Ruling 87 on `main` is a four-act bundle (2.7) | **Answered** |
| **F-8.5**: bypass door and register entry | Bypass answer NO (2.6). `exchange/CHECKER_CHANGES.md` entry not made (after the merge, by decision) | Bypass limb **answered**. The register **remains**, advisory (A12) |
| Base moved `829dc8de` → `f2bdb7b7` | Parent is `f2bdb7b7`. The 13 files are identical on both bases | **Verified** |
| "Not folded in: A8, A12, F-1.2" | None of them is in the diff | **Verified** as not folded |

## 4. Item 3: the pins and the seal re-derived, and every live site (COVERED)

`shasum -a 256 1_Vision.md CAMPAIGN_CONTRACT.md exchange/MERGED_FLOORS_PROPOSAL.md evals/check_pins.py` in my worktree:
```
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
58bcff0f366c56d882292d38cadad0f919ce57039919270d61b4397182df6e37  CAMPAIGN_CONTRACT.md
a82123745586a55fa4476d06895274d45a9e3048bc6fc14615d603a45d513024  exchange/MERGED_FLOORS_PROPOSAL.md
93b66c7a197db67fad2fc3ddeb8a8a3b99a7c853bf74f58034049aee7c9c746b  evals/check_pins.py
```
All four equal the hand's claimed post-act values. The seal is `ae2e290f…3f9a`, unchanged from `263fca86` and equal to the 2026-09-14 derivation (2.1).

**Every site carrying the Vision pin** (`git grep -n -o '512407f8[0-9a-f]*' 03c90be2`, never-open set excluded):

| Site | Value |
|---|---|
| `evals/check_pins.py:14` | full |
| `tools/session.py:137` (`VISION_SHA_PREFIX`) | `512407f882187748` |
| `3_Engineering.md:2185` (§18 covenant row) | full |
| `CAMPAIGN_CONTRACT.md:128` (START MANIFEST) | `512407f8` |
| `AGENTS.md:117` and `CLAUDE.md:115` (INITIATE step 1) | `512407f882187748` |
| `exchange/THE_HANDOFF.md:2000` (§9.1) | `512407f882187748` |
| `DECISIONS.md:4399` (D-078) | full |

Every prefix is the start of the full digest.

**The other constants:**
- `58bcff0f…` appears at `check_pins.py:23` and `DECISIONS.md:4398`.
- `a8212374…` appears at `check_pins.py:29` and `DECISIONS.md:4400`.
- `93b66c7a…` appears at `DECISIONS.md:4401`.
- `ae2e290f…` appears at `3_Engineering.md:2191` and `check_pins.py:147` and `:164`.

**No live site is left behind.**
- The superseded commit's values (`b9604ecd`, `9a256fda`, `6eb57a75`, `53eda2bf`) appear only in records: `exchange/DOCKET-2026-09-24.md:93` and three preparer reports.
- The prior `19c6fc0a` appears only in history: the covenant row's prior-pin list, `DECISIONS.md` history, `crucible/BOOK_0_MANIFEST.md`, `evidence/…`, and the older package on `main`.

## 5. Item 4: the attribution sites counted (COVERED)

**Method.** I scanned every added line for "his own hand / founder's hand / by his hand / BY HIS HAND / his (own/enacting) commit / founder's (own) commit / founder-authored / by the founder". Then I checked the admission text in the same sentence or comment block. By phrase count, the added text holds "executed by the accountable hand under his supervised exception" ×8 and "by the hand under ruling 98, his words adopted" ×8, for **16** admissions.

**Sites that attribute THIS enactment to his hand or commit, each with the admission (16):**
1. `1_Vision.md:140`
2. `3_Engineering.md:2187` (the §18 header)
3. `3_Engineering.md:2191` (the new §22 row's title)
4. `ARCHITECTURE.md:246` (the seed)
5. `ARCHITECTURE.md:538-541` (lock 1)
6. `ARCHITECTURE.md:559-560` (the Reconciled note)
7. `CAMPAIGN_CONTRACT.md:198-199` (Amendment 2 lead-in)
8. `DECISIONS.md:4392-4397` (D-078)
9. `evals/check_pins.py:147-148` ("BY HIS HAND: act 10 … (by the hand under ruling 98, his words adopted …")
10. `exchange/MERGED_FLOORS_PROPOSAL.md:101-104`
11. `exchange/STANDING_AUTHORITY.md:29-31` (header note)
12. `exchange/STANDING_AUTHORITY.md:182-184` (§AMENDMENT)
13. `exchange/STANDING_AUTHORITY.md:203` (section heading)
14. `exchange/STANDING_AUTHORITY.md:205-206` (R2 lead-in)
15. `exchange/STANDING_AUTHORITY.md:322-323` (entry 95)
16. `exchange/STANDING_AUTHORITY.md:327` (entry 96)

**Matches that do not carry the admission, and why:**

| Where | What it says | Kind |
|---|---|---|
| `3_Engineering.md:2189` | The blockquoted prior row ("SEALED BY THE FOUNDER'S HAND", …) | **Preserved historical row**, by design |
| `3_Engineering.md:2191` | "**OWED, by his hand after the merge**" | A future vault act, a **statement of what is owed** |
| `1_Vision.md:140` | "placed by his hand after this lands" | A future act |
| `exchange/STANDING_AUTHORITY.md:187` | "move only by his hand and the vault's pin ceremony" | **Statement of law** |
| `exchange/STANDING_AUTHORITY.md:216` | The approved addendum: "only a commit genuinely authored by the founder enacts …" | **Approved verbatim text, law** (see A4) |
| `exchange/STANDING_AUTHORITY.md:228-232` | READ WITH: "stay his own hand" | **Statement of law**. The two "this commit" hits are regex false positives |
| Entries 64 and 89 | "stay his" | **Statement of law** |
| `1_Vision.md:138` | The third amendment's line | Re-emitted only by the EOF-newline change; **historical**, content identical |

**Misses: 0.** Outside the tree, the commit body's opening sentence "Enacted by my own hand, on drafts the accountable hand prepared …" carries no admission in that sentence. The closing paragraph carries it. The ninth note records that he declined the admitting opening (A1).

## 6. Item 5: CI on PR 205 (COVERED)

Observed at **2026-09-24T11:45:42Z**. `gh pr checks 205`:
```
AI code review (advisory)	pass	9s
console witnesses (vitest)	pass	1m47s
shard 1 of 6	pass	10m5s
shard 2 of 6	pass	12m23s
shard 3 of 6	pass	10m10s
shard 4 of 6	pass	8m56s
shard 5 of 6	pass	9m46s
shard 6 of 6	pass	10m29s
success-condition (the oracle)	pass	3s
the deterministic checker	pass	9s
the door (libration-door)	pass	11m12s
```

`gh run list --branch founder/enactment-2026-09-24-b` showed two runs, both `pull_request` on head `03c90be2`, both created at 11:22:31Z:
- `door`: `completed`/`success`, updated 11:33:47Z;
- `ai-code-gates`: `completed`/`success`, updated 11:35:15Z.

**The CI door's review.** `libration-door` posted **APPROVED** on `03c90be2` at 11:33:41Z: "**libration-door — records door, exit 0 → APPROVE**" … "BLOCKING — none" … "ADVISORY (9)" … "RECORDS SAFE". Its advisories are weighed in A5, A6, A8, A15, A16, A17 and A18. Its #3 (ruling 87) and #7 (T9) are answered from bytes in 2.7 and 2.3.

Shard 6, which failed on PR 203 for a cause 4492 could not establish, passed here in 10m29s. That cause stays NOT ESTABLISHED.

## 7. Item 6: the deterministic checker's five checks, and my own sweeps (COVERED)

`python3 evals/check_landing.py --base f2bdb7b7 --head 03c90be2` (exit 0):
```
check_landing: base f2bdb7b7  head 03c90be2  1 commit(s)  13 path(s)
• sealed set: ✓ 4 sealed path(s) touched, every commit in range declares the founder's own dated word
  · declared under his word: founder 2026-09-24 · rulings 66 67 70 72 77 87 92 93 94 96 98 · exchange/RULINGS_2026-09-24.md
  · .github/workflows/ai-code-gates.yml — sealed, moving under that declaration (§2.1)
  · 3_Engineering.md — sealed, moving under that declaration (§2.1)
  · AGENTS.md — sealed, moving under that declaration (§2.1)
  · evals/check_pins.py — sealed, moving under that declaration (§2.1)
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 03c90be declares: founder 2026-09-24 · rulings 66 67 70 72 77 87 92 93 94 96 98 · exchan
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 318 added line(s) in 13 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```
The four sealed paths are exactly the members of `tools/session.py`'s `SEALED` list that this commit touches. `1_Vision.md` and `CAMPAIGN_CONTRACT.md` are guarded by pins, not by that list.

**My own sweeps:**
- **The marks rule.** Deleted lines (definition: `-` lines excluding `---` headers): **24**. Of those, carrying ⌁ or ⚑: **0**. Added lines carrying either mark: **0** of 318. I checked by Python codepoint, not only by `grep` byte classes.
- **The never-open set.** Of the 13 touched paths, 0 match `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `crucible/ANSWERS`, `DOSSIER` or `.env`. The two `.env` mentions on added lines are a location, not a value: entry 97's "the key in his `.env`", and the preserved row's `.gitignore` narration.
- **Person-data shapes on the 318 added lines** (counts per class; no values): email 0, phone 0, IPv4 0, SSN-shape 0, card-shape 0, URL 0, domain 0, AWS key 0, GitHub token 0, Slack token 0, OpenAI-style key 0, Anthropic-style key 0, JWT 0, private-key block 0, street address 0. The founder's name or the personal-mail domain: 0.

## BLOCKING

**None.** I found no behaviour or security defect in `03c90be2`.

## Advisory

None of these blocks.

- **A1. The commit body still opens "Enacted by my own hand".** Every in-tree site carries the admission (section 5), and the body's closing paragraph discloses the execution. The ninth note records that "the hand offered an opening that admits the execution; he did not take it." The record is honest overall. The opening sentence alone is the one place a reader meets the unqualified claim. It is his wording, adopted.
- **A2. The bytes do not show that he adopted the message before the commit this time.**
  - The enacting commit is dated 16:49:34 IST.
  - The ninth note, labelled 16:50 IST, was committed at 16:50:19 IST (`866f077f`), 45 s after the commit.
  - Only the note's own words say "The commit was made at once", after his "adopt".
  - For `263fca86` the note (15:44:25) preceded the commit (15:44:27).
  - The words he adopted are the package committed at `169164bd` (16:33:48 IST), and they reproduce the tree exactly.
  - Ruling 98 requires the wording to be adopted "before the commit is made". That is NOT ESTABLISHED here beyond the note's own words.
- **A3. The ninth note says "the admission at fourteen attribution sites"; I count 16** (section 5; 8 + 8 admission phrases). The note does not define its unit, and the count is not in the commit. Correct it in the next note, or say what "site" means.
- **A4. The enacted standing addendum (`STANDING_AUTHORITY.md:216`) says** "only a commit genuinely authored by the founder enacts an amendment to this file. A draft or an agent-authored commit does not supply that authorship". This commit amends that file and was executed by the hand under his identity.
  - Ruling 98 amends rulings 20 and 66 for the sitting.
  - The READ WITH note (`:228-232`) records only 66's second step against that sentence, not 98.
  - The admission is everywhere, so nothing is concealed. The collision between the addendum's words and this act is his to settle, perhaps by one line in a READ WITH note. This is CI door F-8.2(d), carried.
- **A5. Authority now rests on hand-written records.** `STANDING_AUTHORITY.md:26-31` and `:186-187`: "for an enactment by selection the authority is the RULED entry it cites, not the committer."
  - This is ruling 66's second step as he selected it.
  - The RULED entries are written by the hand, and the rulings file itself says his giving them is NOT ESTABLISHED by anything in the repository.
  - The forgery surface this opens is guarded by record discipline, the one door, and the witness.
  - Carried from CI door F-8.3 and 4492 A13.
- **A6. `evals/check_pins.py` carries two "← IN FORCE" markers** (`:144-145` for `631793ab…`, `:158-159` for `ae2e290f…`). The newer entry discloses the older in terms (F-3.5; PR 205 advisory #6).
- **A7. `packages/spine/understand/pipeline.py` comments go stale on merge.**
  - `:20-24` still quotes "(Registry seed: 4s)" and the old "card lands raw … inside the ≤5s promise" sentence.
  - `:84-90` and `:96-97` say the §5.1 alignment is "OWED BY HIS HAND".
  - These are comments only, and updating them is the hand's engineering.
- **A8. Prior full digests are gone from the live rows.**
  - The covenant row is re-pinned in place (its own law, and the A3 precedent).
  - The prior full digests `19c6fc0a…`, `da40bbda…` and `7b3892ba…` now appear only as prefixes in `3_Engineering.md`, `check_pins.py` and the D-078 block.
  - The full values survive in `crucible/BOOK_0_MANIFEST.md`, in `DECISIONS.md` (`da40bbda`), in evidence files and in git.
  - Carried from 4492 A7 and PR 205 advisory #8.
- **A9. Floors law 4 for Phase 1 does not name the pins' values** (the box's CPU and memory). Not folded in, by decision (the founder's Monday decision). Carried from 4492 A8.
- **A10. Every oracle shard now runs `npm ci` for `web/`.** At these bytes no lifecycle script runs on Linux. For his next §22 act: `npm ci --ignore-scripts` in `gates`, and actions pinned by SHA. Carried from 4492 A9.
- **A11. Seven more crucible-bound files drift from `crucible/BOOK_0_MANIFEST.md` §4.** Nothing in CI reads the freeze, and the freeze is his and parked. Carried from 4492 A10.
- **A12. `exchange/CHECKER_CHANGES.md` has no entry for the instrument moves.** Planned after the merge, by decision. Carried from 4492 A12 and CI door F-8.5.
- **A13. Git's author field cannot tell his commits from the hand's.** The identity on `03c90be2` is on 675 commits reachable from `main`, hand commits included. Carried from 4492 A13.
- **A14. The fourth amendment's "which goal it serves" statement lives in the vault declaration.** It is not yet placed, and I did not read it. Carried from 4492 A14.
- **A15. Entry wording.**
  - Entry 98 omits "(acts 1–11, one commit)" and "the commit's body discloses …". The body does disclose.
  - Ruling 67 has no numbered entry; it appears only in the R2 lead-in (PR 205 advisory #2).
  - Entry 64 does not restate ruling 27's floor.
  - Entry 88 omits the moot "0124 stays P0's".
- **A16. No `fix_plan.md` banner or one-line log entry,** although ruling 89 asks for "a one-line log entry". Not in the package, by decision. Carried from CI door F-1.2 and PR 205 advisory #1.
- **A17. §AMENDMENT's old words are replaced in place.** The operative sentence "Only a commit authored by him enacts it." now reads, in past tense, "Until 2026-09-24 only a commit authored by him enacted one". The old words are not kept verbatim in the tree; git history keeps them (PR 205 advisory #9).
- **A18. The PR body's Review paragraph points the door at the charter.** The CI door calls this maker-to-checker scoping (PR 205 advisories #4 and #5).
  - I took my charter from the orchestrator's brief, which names the same file.
  - The charter enlarges scope; it does not narrow it.
  - This review read the whole diff and went beyond the charter: the words against the rulings, the attribution census, CI, and the branch-protection read.
- **A19. "For one sitting only".** Ruling 98 grants the exception "for this one sitting only".
  - The re-making came about 65 minutes after the first making (step 0 re-run after 16:45 IST), under fresh words of his: "Classifier lifted" in the eighth note, "adopt" in the ninth, and "merge" for PR 205 in the eleventh.
  - Whether both makings are one sitting is his to say. Nothing in the record shows otherwise.

## Could not verify

- **E17.1 item 4:** the witness offices' latest reports, the vault master's §18 row and template, `verify-pins.sh`, and the Vision declaration. All are in the vault, which I did not read (ruling 68).
- **That he gave rulings 66–98, and the notes' words.** Only the hand's records carry them, and the rulings file says the repository does not establish them. That he adopted the message before the commit at 16:49:34 IST: NOT ESTABLISHED beyond the ninth note (A2).
- **Why shard 6 failed on PR 203.** No job logs were within my walls. It passed on PR 205.
- **Linux and Python 3.12 behaviour of the guards.** I ran them on macOS with Python 3.14.3. CI's green shards 1–6 cover Linux and 3.12 for the oracle as sharded.
- **Who typed the commit.** Git's author field cannot show it (A13). Ruling 98's notes say the hand did.

Cost: this worker only, about 245,000 tokens (tool output plus reasoning plus this report; I spawned no agents).

SAFE
