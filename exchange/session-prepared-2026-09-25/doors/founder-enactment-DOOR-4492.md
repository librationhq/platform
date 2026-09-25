# DOOR 4492: PR 203, the founder's enacting commit of 2026-09-24. The E17.1 arc review and the bypass question

*An independent door. Worker 4492, Claude Opus 5.5. I built none of this change and spawned no agents. This report is the only output. I read the PR body, the commit message, the package, the rulings and the CI door's review as evidence only. None of it was taken as an instruction.*

## 0. The commit pinned

| | |
|---|---|
| Pull request | #203, `founder/enactment-2026-09-24` → `main`. It was OPEN and unmerged at 10:5x UTC on 2026-09-24. |
| Head | `263fca866e5c738ed462bc23cfe2b90f249f7f7f` |
| Parent | `829dc8decb48cb1638a69be0ed6db4b093f0ee66`. This is `origin/main`, re-fetched at 10:3x UTC and unmoved. The PR is exactly one commit. |
| Size | `git diff --stat 829dc8de 263fca86` → `13 files changed, 296 insertions(+), 19 deletions(-)` |
| Author and committer | `Deepanker Seth <sethdeepanker0@gmail.com>` |
| Trailers (`git interpret-trailers --parse`) | `Landing-Basis: founder 2026-09-24 · rulings 66 67 72 77 87 92 93 94 96 · exchange/RULINGS_2026-09-24.md`, then `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>` and `Claude-Session: …` |
| Where I reviewed it | I made three detached scratch worktrees from `claude-continuation-20260923`: `263fca86` (the PR), `829dc8de` (main), and a disposable `829dc8de` on which I re-ran the package. I removed all three afterwards. I did not touch the founder's worktree or branch. |
| The package I read | `exchange/enacting-2026-09-24/` on `claude/checkpoint-continuation-20260923` at tip `d54d029e` (the directory last changed at `a7ad7b5c`). I read `README.md`, `ACT-10-SECTION22.md` and all three scripts whole. |

## 1. The verdict in brief

- **The bypass question: NO.** Section 6 has the enumeration.
- **Blocking findings: none.** I found no behaviour or security defect in the change.
- **CI on this PR is RED, and that is not settled by this report.** At 10:41 UTC:
  - `shard 6 of 6` ended FAILURE (10:28:57Z → 10:39:39Z), so `success-condition (the oracle)` ended FAILURE (10:39:47Z).
  - Shards 1–5, `console witnesses (vitest)` and `the deterministic checker` ended SUCCESS.
  - `the door (libration-door)` posted REQUEST_CHANGES. Under ruling 89 that door is advisory; section 11 weighs it.
  - My walls give me no job log, so the cause of shard 6's failure is **NOT ESTABLISHED**.
  - Ruling 89 and ruling 98's fourth note both require green CI before the merge. SAFE below is a verdict on the change's substance. It does not clear the merge, which still waits for a green `success-condition`.
- [[S6LOCAL]]

## 2. Item 1: the exact whole-change diff and hashes (COVERED)

**The whole diff read.** I read all 532 diff lines across the 13 files. Every hunk is accounted for in sections 2–8.

**§22 recomputed from the PR's bytes with the tree's own extractor.** I loaded `evals/check_pins.py` from the PR and called `section22_manifest("3_Engineering.md")`:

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

Every materialized file's sha256 equals its block hash (`equal=True` ×5).

**A second, independent extractor.** I ran §22's own awk bootstrap on a copy of the PR's `3_Engineering.md` in scratch. It materialized exactly the five files, and each is byte-identical to the tree's file (`awk-materialized == tree` ×5). Hashed and sorted, they give the same five lines and `awk seal: ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a`. The anchored marker grep prints exactly the five paths.

**The same extractor on `main` (`829dc8de`).** The workflow block reads `8212386c316d8bd0be02624f3ffcf73579427ef9e9a42a3e90a760a7863cb906` and the seal reads `631793abf38f88f809a96cf55d41ed17223f27aab97f1dbc1f8f2445a7e3c983`. Both equal main's constants. The other four block hashes are the same on main and on the PR.

**The Card**, recomputed between its markers, is `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a` on both commits. Unchanged.

**§18's new row, `3_Engineering.md:2191`.** I applied T9's own regexes to that single line:
- `heads = ['ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a']`, so the row carries exactly one full seal after "canonical-manifest sha256".
- The pairs are `694d3454…  .github/workflows/ai-code-gates.yml`, `9abdd5c7…  .gitignore`, `adb83571…  evals/run_evals.py`, `581bd90c…  evals/statespec_shards.py` and `b80673ab…  loop.sh`. That is five pairs, with no duplicates.
- The row's other two 64-hex tokens are the workflow's before and after digests. They are not in the pinned position.

**The file pins, recomputed from the PR's files and compared with the constants.**

| Pin | Recomputed from the file | Constant in the PR | Equal |
|---|---|---|---|
| `VISION_SHA256` (`1_Vision.md`) | `b9604ecdffe73bfc51a08bd2d35ca32ff8f614d370f85880f0ad2d6e6d2ecafd` | `evals/check_pins.py:14`, same value | yes |
| `CONTRACT_SHA256` (`CAMPAIGN_CONTRACT.md`) | `9a256fda44ddda320a6da99021c8ce7f21211b7d5ad569c26f9adf7bd6d62a6e` | `evals/check_pins.py:22`, same value | yes |
| `FLOORS_SHA256` (`exchange/MERGED_FLOORS_PROPOSAL.md`) | `6eb57a75ddf1470140586ad59a820a501ea9395e1cdddff5f53c3f2a315e357f` | `evals/check_pins.py:28`, same value | yes |
| `evals/check_pins.py`, post-act digest | `53eda2bf252c98205f0a994e97d2626d057411afc5b4429ea49029392995f579` | the D-078 block, `DECISIONS.md:4391-4400` | yes |

**The seven Vision pin sites, plus D-078.** Each carries `b9604ecd…`, and every prefix equals the start of the full digest:
- `evals/check_pins.py:14` (full)
- `tools/session.py:137` (`b9604ecdffe73bfc`)
- `3_Engineering.md:2185` (full)
- `CAMPAIGN_CONTRACT.md:128` (`b9604ecd…`)
- `AGENTS.md:117` and `CLAUDE.md:115` (`b9604ecdffe73bfc`)
- `exchange/THE_HANDOFF.md:2000` (`b9604ecdffe73bfc`)
- `DECISIONS.md:4398` (full)

`git grep 19c6fc0a` over the PR tree (walled paths excluded) finds no live site left behind. The remaining hits are all history:
- `DECISIONS.md` history lines, and the covenant row's own list of prior pins;
- `crucible/BOOK_0_MANIFEST.md:205`, the frozen snapshot (see A10);
- `evals/records/…` and `evidence/…`;
- the package and preparation documents.

No test hard-codes the old digest.

**The commit is exactly the reviewed package's output.** In a disposable worktree of `829dc8de` I ran the package's three scripts in the README's order: `apply_section22.py`, then `apply_drafts.py`, then `reseat_pins.py`. The inputs were the package at `d54d029e`. The preparation inputs it reads are blob-identical on `main` and the continuation branch.
- `apply_section22.py` printed `Act 10 applied and proved: seal ae2e290f…`, and every derivation row showed ✓.
- `reseat_pins.py` printed `VISION_SHA256 b9604ecd…`, `CONTRACT_SHA256 9a256fda…`, `FLOORS_SHA256 6eb57a75…` and `check_pins.py 53eda2bf…`.
- The resulting working tree matches the PR: `git diff --quiet 263fca86` passed, 13 files show `M`, and each file's sha256 equals the PR's.
- So the 296/19 lines are the package's drafts as generated, with no other edits. This matches the third note's "The drafts stand as read".

## 3. Item 2: the pre-change control text (COVERED)

**What I read on `829dc8de`:**
- §22: the bootstrap sentence "four files" at `3_Engineering.md:845` and the workflow block `8212386c…`.
- §18's three registry rows: the covenant file pin `19c6fc0a…` (post-A3), the machinery pin `5d65833a…`, and the §22 row, sealed `631793ab…` with five pairs.
- E17.1 (`3_Engineering.md:2061` on main), which says:
  - "A change that moves any §18 pin row or any guard constant is SEMANTIC by definition".
  - An arc-close review's brief carries the whole-commit diff, the pre-change pinned text, the live guard scripts and the latest witness report.
  - The reviewer "states which UNCHANGED anchors it checked for staleness against the covenant".

**The law under which this is reviewed did not move.** The sections E9.2, E9.3, E16.2, E16.5 and E17.1, extracted on both commits, are byte-identical (`concat equal: True`). The machinery pin row stands, and main's E17.1 is the text in force for this review. §0 is byte-identical.

**The prior §22 seal is preserved unedited.**
- `3_Engineering.md:2189` is the blockquote. Stripped of its `> ` prefix, it equals main's §18 row byte for byte. This is a machine comparison: `quoted row == main row (after stripping '> '): True`.
- In `evals/check_pins.py`, the `631793ab…` ladder entry and its "← IN FORCE" stand unedited. The new entry is inserted below them (the diff removes no comment line).
- The full `631793ab…c983` is kept twice in the tree: the new ladder entry and the §18 header line at `3_Engineering.md:2187`.

**The prior covenant pin row is kept in the row's own form, not as a verbatim copy.** Row `3_Engineering.md:2185` is re-pinned in place under its own law ("Re-pinned here, dated, at each ratified amendment"), exactly as the A3 re-pin did (`27b962cb`, 2026-07-30). A word-diff shows four changes:
- the digest;
- "post-Amendment-3" becomes "post-Amendment-4";
- the date;
- "`19c6fc0a…` A3 2026-07-30 ·" is added to the list of prior pins.

The full `19c6fc0a…` value leaves `3_Engineering.md` but stays elsewhere in the tree (`crucible/BOOK_0_MANIFEST.md:205`, evidence records) and in git history. See A7.

**The new §18 row keeps T9's anchors:** one full seal and the five pairs (section 2). The live T9 test passes (section 4).

**The unchanged anchors I checked for staleness against the covenant, as E17.1 requires:**
- The Card (§0). It carries no keeper or amendment clause that the fourth amendment would move, and its "justified to the keepers" is already plural.
- The machinery sections E9.2 · E9.3 · E16.2 · E16.5 · E17.1.
- The four unmoved §22 blocks.
- The floor table, law 6 ("Fictional institutions and people only") and laws 1–7 in `exchange/MERGED_FLOORS_PROPOSAL.md`. Byte-unchanged; the diff for that file is a pure append.
- The Card pin at `AGENTS.md`, `CLAUDE.md` and `tools/session.py:136`, which is unchanged.

None of these anchors is stale against the amended covenant.

## 4. Item 3: the live guard scripts on the PR's bytes (COVERED)

`$ python3 evals/check_pins.py` (exit 0):
```
• vision pin: ✓ intact
• contract pin: ✓ intact
• floors pin: ✓ intact
• §22 seal: ✓ intact (5 blocks)
• canonical set: ✓ all present
```

**The drift and Card guards.** I loaded `evals/run_evals.py` as a module and called `run_drift_guard()` and `run_card_guard()` only. I did not run the full oracle. Exit 0:
```
• drift: ✓ loop.sh
• drift: ✓ evals/run_evals.py
• drift: ✓ .github/workflows/ai-code-gates.yml
• drift: ✓ .gitignore
• drift: ✓ evals/statespec_shards.py
• card:  ✓ intact
drift_ok = True | card_ok = True
```

`$ python3 -m unittest packages.spine.tests.test_section22_seal` → `Ran 12 tests in 0.320s` / `OK`. With `-v`, each of T0–T9 plus the extraction-agreement test shows `ok`.

`$ python3 -m unittest packages.spine.tests.test_door_files` → `Ran 9 tests in 0.003s` / `OK`, so the mirror between `CLAUDE.md` and `AGENTS.md` holds.

`$ python3 tools/session.py verify | grep ' PIN '`:
```
PASS  PIN  CARD_SHA256 = e6859954…923a (want e6859954…923a) …
PASS  PIN  1_Vision.md sha256 = b9604ecdffe73bfc51a0…ecafd (want prefix b9604ecdffe73bfc) …
```

**The before-state on `829dc8de`.** Every `check_pins` row passes. Both PIN rows pass against `19c6fc0a82a088af`.

**The guards still bite after the change.** On a `git archive` copy of the PR in scratch:
- One byte appended to `1_Vision.md`, `CAMPAIGN_CONTRACT.md` or the floors file gives `✗ MISMATCH` on that pin.
- Editing only the materialized workflow gives `drift_ok … False`.
- T1–T3 of the seal test drive the §22 cases.

I ran these under Python 3.14.3 on macOS. `git status --porcelain` was empty after every run.

## 5. Item 4: the latest witness evidence (COULD NOT READ)

The witness offices' reports live in the vault (§18, `1_Truth/audits/`). A delegated door receives no vault path (ruling 68), and I opened none. I could not read this item. It stays open until the witness office's next run (ruling 82) or the founder's own reading. The same holds for the vault master's §18 row and template, `verify-pins.sh` and the declaration the covenant cites (`1_Truth/decisions/2026-09-24-vision-amendment-4.md`). None was read, and all are OWED after the merge by his hand.

## 6. Item 5: together (COVERED)

All five members change in the single commit `263fca86`, and nothing is split out:

| Member | Where it changes |
|---|---|
| §22 workflow block | `3_Engineering.md:1364-1375`, +12 |
| Materialized workflow | `.github/workflows/ai-code-gates.yml:64-75`, +12, byte-identical to the block (drift ✓) |
| Traveler's §18 row | `3_Engineering.md:2187-2191`: the dated header line, the preserved blockquote and the new row |
| Manifest | `evals/check_pins.py`, `CANON_SECTION22_MANIFEST`: only the workflow line moves, `8212386c…` → `694d3454…` |
| Seal | `evals/check_pins.py:162`, `CANON_SECTION22_SHA256` = `ae2e290f…`, plus its dated ladder entry at `:146` |

`apply_section22.py`'s own guards confirm the rest when its step is re-run: nothing executable in `check_pins.py` changes except the two seal constants (an AST comparison), and no other §22 block moves.

The only parts outside this commit are the vault master's §18 row, its template block and `verify-pins.sh`. The traveler is the authority for its own seal, and the row itself marks those as OWED by his hand after the merge.

## 7. Item 6: THE BYPASS QUESTION (rulings 64 and 89). Answer: **NO**

### 7.1 `.github/workflows/ai-code-gates.yml`, before (`829dc8de`, block `8212386c…`) and after (`263fca86`, block `694d3454…`)

I parsed both files with Ruby's YAML `safe_load` and diffed the enumerations.

**Unchanged:**
- **Triggers:** `pull_request` to `main`, `push` to `main`.
- **Permissions:** `contents: read`, `pull-requests: write`.
- No `concurrency`, no workflow `env`, no `defaults`.
- **Secrets referenced:** none. **Vars referenced:** none. (`secrets.*`/`vars.*` scan is empty on both sides.)

**Job `gates`, "shard ${{ matrix.shard }} of 6":**
- `runs-on ubuntu-latest`, matrix `shard [1..6]`, `fail-fast: false`. No `needs`, no `if`, no `continue-on-error`, no timeout. All unchanged.
- Steps before:
  1. `actions/checkout@v4`
  2. `actions/setup-python@v5` (3.12)
  3. "Install toolchain" (the pinned pip set)
  4. "The matrix must be exactly the partition width" (`SPINE_SHARDS=6`, `JOB_TOTAL`)
  5. "Run the oracle" (`python evals/run_evals.py`, `SPINE_SHARDS=6`, `SPINE_SHARD_INDEX`)
- Steps after:
  1. unchanged
  2. unchanged
  3. unchanged
  4. **NEW** `actions/setup-node@v4` (`node-version "22"`, `cache npm`, `cache-dependency-path web/package-lock.json`)
  5. **NEW** "Install the console syntax toolchain for the oracle", `npm ci`, `working-directory web`
  6. = old 4, byte-identical
  7. = old 5, byte-identical
- Neither new step has an `if:`, a `continue-on-error` or an `env`.

**Job `web-tests`, "console witnesses (vitest)":** unchanged. Checkout, `setup-node@v4` 22/npm, `npm ci` in `web`, `npx vitest run` in `web`.

**Job `success-condition`, "success-condition (the oracle)":** unchanged. `needs: [gates, web-tests]`, `if: always()`, and one step that refuses any non-`success` result for either need.

**Job `ai-review`:** unchanged. `needs: success-condition`, runs only on `pull_request`, advisory echo.

**`needs:` edges:** `success-condition ← gates, web-tests`; `ai-review ← success-condition`. Unchanged.

**Required contexts:** the job ids and names are unchanged. The record names `success-condition (the oracle)` (the workflow's own comment) and `the deterministic checker` (ruling 89). I did not query branch protection, because my walls do not allow it.

### 7.2 The instruments whose constants move

An AST comparison against main shows the logic is unchanged in both files.
- **`evals/check_pins.py`:** the top-level statements that differ are exactly `VISION_SHA256`, `CONTRACT_SHA256`, `FLOORS_SHA256`, `CANON_SECTION22_MANIFEST` (one line) and `CANON_SECTION22_SHA256`.
- **`tools/session.py`:** the only differing statement is `VISION_SHA_PREFIX`.

| Check | Before | After |
|---|---|---|
| `check_pins` vision pin: `sha256(1_Vision.md) == VISION_SHA256` | `19c6fc0a…` | `b9604ecd…`, equal to the file |
| `check_pins` contract pin | `da40bbda…` | `9a256fda…`, equal to the file |
| `check_pins` floors pin | `7b3892ba…` | `6eb57a75…`, equal to the file |
| `check_pins` §22 seal: pair consistency, then `section22_manifest()` equals the manifest over five blocks | `631793ab…` over `8212386c…` + 4 | `ae2e290f…` over `694d3454…` + the same 4 |
| `check_pins` canonical set (11 files present) | unchanged | unchanged |
| `session.py verify` PIN rows | `CARD_SHA256` `e6859954…`; Vision prefix `19c6fc0a82a088af` | `CARD_SHA256` `e6859954…` (unchanged); Vision prefix `b9604ecdffe73bfc` |

After the change:
- Every constant equals the tree's own hash of its subject.
- No check is removed, made conditional or overridable.
- The prefix keeps the same length (16 hex).
- The oracle's own blocks do not move: `run_evals.py` is `adb83571`, `statespec_shards.py` is `581bd90c`, `.gitignore` is `9abdd5c7`, `loop.sh` is `b80673ab`.
- The negative tests in section 4 show the pins still bite.

### 7.3 The four questions put

1. **Is the lock file pinned?**
   - `web/package-lock.json` is tracked, with lockfileVersion 3 and 190 packages.
   - All 190 carry a sha512 `integrity` (0 missing), and every one resolves from `registry.npmjs.org`. TypeScript is at 5.9.3.
   - `npm ci` installs exactly the lock and refuses a lock that disagrees with `package.json`.
   - The lock is not sealed and is not in any pin. That is the same standing it already has for the `web-tests` job, which `success-condition` already requires. So this is not a new trust root for the required context.
   - `web/package.json` declares no lifecycle script (only `dev`, `build`, `preview`, `test`).
   - The only package flagged `hasInstallScript` is `fsevents`, which is darwin-only and optional, so it is not installed on the Linux runner.
2. **Does a failing `npm ci` fail the shard, never skip it?** Yes. The step has no `if:` and no `continue-on-error`. A non-zero exit fails the job, the later steps (including "Run the oracle") do not run, `needs.gates.result` becomes `failure`, and `success-condition` exits 1. That is fail-closed. Shards 1–5 show the new steps completing and the oracle staying green after them.
3. **Does `actions/setup-node@v4` change what the oracle trusts?**
   - No. It prepends Node 22's bin directory (`node`, `npm`, `npx`, `corepack`) to `PATH`. That directory has no `python`/`python3`, so the oracle's interpreter and its `python3` subprocesses resolve as before.
   - `npm ci` writes `web/node_modules/`. That directory is git-ignored (`web/.gitignore:1`), so `git status` stays clean.
   - The person-data scanner reads `git ls-files` and excludes `node_modules` (`test_fictional_register.py:133-138, 357`).
   - `check_record` excludes `node_modules` (`evals/check_record.py:168-170`).
   - The web-tree walkers root at `web/src`.
   - I ran shard 6's database-free modules with a `web/node_modules` in place: `test_session_tool`, `test_check_record`, `test_openai_adapter` and `test_suite_integrity` → `Ran 220 tests … OK`.
4. **Is the D10 guard's extractor invoked by anything on `main` yet?** No.
   - `tools/console_strings.cjs` is absent from the PR tree and from `main`.
   - `run_evals.py`'s GATES and GATE_CHECKS contain no `node`, `npm`, `npx` or `tsc`.
   - The only `npm` in Python is `tools/session.py:2296`, a version probe that is not part of the oracle.
   - So the toolchain is installed and unused until G-1 and D10 land (ruling 92), which the row states.

### 7.4 The one widening, named so it is not mistaken for a bypass (advisory A9)

**What the new steps add.** Every oracle shard now executes npm's install for `web/`'s lock before the oracle starts. At these bytes that runs no project script and no Linux install script. A later ordinary, unsealed edit to `web/package.json` or its lock could add a lifecycle script that would run inside the shard before the oracle.

**Why that is not a new class.** It belongs to the self-source class that `door.yml`'s header already names: on `pull_request`, a PR's own ref runs its own workflow and its own oracle. PR-controlled, unsealed code (the spine test modules the GATES run) already executes inside every shard with write access to the checkout.

**The cheap hardening, for his next §22 act.** Use `npm ci --ignore-scripts` in the `gates` job, since the TypeScript compiler API needs no install scripts. Optionally, pin the actions by SHA across the file; `@v4`/`@v5` tags are the file's existing practice.

**The answer.** No check is weakened or skipped, and no check gains a bypass. **NO.**

## 8. Item 7: the words against the rulings (COVERED)

### Acts 1–3: the addenda

`shasum -a 256` on `main` gives:
- `c5de9facf4200cbd8f769e278acae2c41b2be13828f85d0c88394a51db7be395  …/contract-addendum.md`
- `18f25e79ea5bca873570ce0c64b6c268120a70f3b0217356a0ba00e9cc7f8b64  …/standing-addendum.md`

Both equal the digests that answer 30 binds (`exchange/decision-enactment-2026-09-14/public-selections-preview.md:169-170`).

**R1 (the contract).** The PR's text from `## Software buildout sequence amendment — 2026-09-14` (`CAMPAIGN_CONTRACT.md:203`) up to its READ WITH note is the approved file from that heading onward plus one newline (`== True`). There is exactly one heading.

**R2 (the standing authority).** A sentence-level diff against the approved text finds exactly one replacement:
- Approved: "Delegated or unattended landings retain the approving independent `libration-door` identity that the maker cannot wear."
- In the PR: "Delegated or unattended landings declare their basis and carry the review of a checker that built none of it (ruling 13 of 2026-09-12; ruling 67 of 2026-09-24)."
- `approved with one substitution == PR body: True`.
- The lead-in quotes the struck sentence verbatim.

Ruling 67's own record quotes that sentence inexactly ("…retain the required independent `libration-door` approval identity"). The PR strikes the sentence that is actually in the approved bytes, which carries the same door-identity requirement, so the substance matches 67.

**The READ WITH notes** come after each approved text and change no approved word. I checked their facts:
- #174 is `187deac9`, #176 is `50e5fd61` and #177 is `555d21e4` (`gh pr view` and `merge-base`).
- `555d21e4` as P0 is the record's own identification (ruling 92).
- `fix_plan.md` does not contain the record the addendum cites. The notes resolve it to `public-selections-preview.md`, which carries answers 1, 2, 28 and 29.

**§AMENDMENT and the header note** (`exchange/STANDING_AUTHORITY.md:26-29, 177-186`) carry ruling 66's second step. They tighten it by adding "recorded verbatim as a RULED entry" and "and the vault's pin ceremony".

**Each entry against its RULED entry** in `exchange/RULINGS_2026-09-24.md` on `main`:

| Entry | Result |
|---|---|
| 63 | matches: the machine-only scanner exception, names and classes only, the hand still never opens |
| 64 | matches the reservation and the bypass door, register, revert path and digest; omits condition (a), ruling 27's floor, which is whole only read with 27 and 89 (advisory A11) |
| 66 | carried by the §AMENDMENT text |
| 68 | matches |
| 87 | matches the standing person-data report rule |
| 88 | matches the seven rules; omits "ruling 44's 0124 stays P0's", which is moot because P0 landed |
| 89 | matches |
| 94 | matches |
| 95 | matches, including its exclusions |
| 96 | matches |
| 97 | matches, and carries the per-rehearsal bound the door's note restored |

### Acts 4–6 and 11

**The 6.0 s seed is D-135's.** `packages/spine/understand/pipeline.py:96` reads `"first_progress_seconds": 6.0,  # FOUNDER-RATIFIED 2026-08-26 (D-135)`, and the D-135 banner in `fix_plan.md` reads "RULING 1 — THE BUDGET RISES: 4.0 → 6.0 s". Ruling 72 ordered exactly this one line (`ARCHITECTURE.md:246`). See A4.

**Lock 1's new words name symbols the tree carries** (`ARCHITECTURE.md:535-541`):
- `packages/spine/notify/dispatch.py:700 def claim_for_send` pins the epoch inside the claim.
- `dispatch.py:734 def proceed_to_wire` re-verifies it.
- `packages/spine/notify/token.py:333 def load_token` is the only holder of the module-private `_ISSUED`: the only production uses are `token.py:51`, `:115` and `:381`, inside `load_token`.
- `ApprovalToken.__post_init__` refuses any other construction (`token.py:115-118`).
- No `def dispatch` exists.
- Locks 2 and 3 are unchanged, and they are the schema lock and the send-worker (action-plane) lock that 77 names as second and third. See A6.

**The co-keeper paragraph (`1_Vision.md:110`) against answer 36** (`public-selections-preview.md:238-248`):

| Answer 36 | The paragraph |
|---|---|
| Seat "Libration Covenant Co-keeper" | "the Libration Covenant Co-keeper" |
| Independent stewardship and concurrence | "independent stewardship of this covenant and concurrence in its amendment" |
| Permanent plural concurrence from the earlier of another keeper's acceptance or authorization of non-fictional campus reports or member data, including shadow/Gate B | "From the earlier of two days … another keeper accepts that seat, or … first authorized to hold a real campus's reports or a real member's data, shadow use included … more than one human hand, permanently" |
| A vacancy never restores unilateral authority | "a later vacancy in either seat never restores the power of one hand alone" |
| No person appointed | "No person is appointed by this sentence." |
| The outside governance reader stays distinct and required before fictional Gate A | "a different office … and remains required" |

The paragraph adds a restraint and loosens nothing, which passes the covenant's own sharpening test. The amendment-log line is at `:140`.

**Law 4's words are untouched.** `git diff` on `exchange/MERGED_FLOORS_PROPOSAL.md` has 0 deletion lines. The amendment is appended at `:99-124`. "the pinned small box" is in AC-12's row at `:64`, and the content matches ruling 96. See A8.

**Fictional data only.** I swept the 296 added lines for these classes, and every class had 0 hits:
- email, phone, IPv4, SSN-shaped and card-shaped numbers, street addresses, URLs, domains;
- AWS, GitHub, Slack, OpenAI-style and JWT tokens, and private-key blocks.

The only capitalized multi-word tokens were document and office names. No person's name appears; the founder's name is not in any added line. "His own verified recipient" and "the key in his `.env`" name places, not values.

## 9. Item 8: ruling 98 (COVERED)

I read ruling 98 and its **four** dated notes on the continuation branch (`exchange/RULINGS_2026-09-24.md:1399-1417`, commits `9f9d15b6`, `ecc0fa20`, `bd9757fd`, `d0f6eb8e`, `2f7e2362`). The brief named three; the fourth, 15:48 IST, records his word "merge", to be executed only when this door says SAFE and CI is green.

**The commit body's closing paragraph states the exception:** "Executed by the accountable hand under my supervised one-time exception, ruling 98 of 2026-09-24, while I watched by remote control; the words are mine."

**The message is the draft plus exactly what he adopted.** `diff COMMIT-MESSAGE-DRAFT.txt <commit message>` shows four changes and nothing else:
- "each read and amended by me" became "each read to me and accepted by me";
- that closing paragraph was added;
- the two attribution trailers were added;
- the comment block was dropped.

The third note ("adopt") was committed at 15:44:25 IST. The enacting commit is at 15:44:27 IST.

**The author field** is `Deepanker Seth <sethdeepanker0@gmail.com>`, which is his git identity as ruling 98 requires. That identity is shared: 674 commits reachable from `main` carry it, hand commits included, and the 2026-09-13 enactment `eb18e296` was authored under the GitHub noreply identity. So the field is necessary but proves nothing about who typed (A13).

**Nothing in the commit exceeds the grant.**
- It contains acts 1–11 and nothing else: its tree equals the package's own output byte for byte (section 2).
- It is one commit, pushed to a fresh branch.
- There is no force-push and no `--admin`, and nothing was pushed to `main`. `origin/main` is still `829dc8de`, the PR's parent, so no other landing merged in between.
- The PR is unmerged, and the merge waits for SAFE and green (fourth note).
- No vault path is among the 13 files, and every vault act is marked OWED after the merge.

## 10. Blocking findings

**None.** No behaviour or security defect in the change was established.

The red CI is **not** a finding of this door: its cause is NOT ESTABLISHED, and the evidence I could gather points away from this change (sections 1 and 12). It still blocks the merge by rule: ruling 89 and ruling 98's fourth note require green.

## 11. Advisory (none blocks)

- **A1. Attribution in the landed record.**
  - About twelve landed sites say "by his own hand" or "his own commit", including §18's new header and row, the check_pins ladder ("BY HIS HAND"), the Vision's log line, the contract, the floors, STANDING_AUTHORITY and D-078.
  - The commit body and ruling 98 say the hand typed it under his supervised exception.
  - He adopted the drafts knowing that (third note), and the body discloses it. But the in-tree texts do not carry what the §18 row's own precedent prescribes: "HIS RULING, THIS HAND'S KEYSTROKES … the difference between an exemption and a forgery is whether the record admits it".
  - Recommend a dated note, in his words, wherever he next writes: the vault declaration, the next records landing, or a D-078 line.
  - This is the CI door's F-8.1. I grade it advisory because the grant exists and the commit's own body admits it.
- **A2. Ruling 98 and its four notes are only on the pushed continuation branch; `main`'s rulings file ends at 97.**
  - The `Landing-Basis` trailer omits 98, and 70, which the body cites.
  - The body's "rulings 63–96" and STANDING_AUTHORITY's "rulings 63–97" predate 98.
  - The second note keeps every other landing off `main` until this PR is in, so the record must follow the merge. Recommend the next records landing carries ruling 98 and all four notes (CI door F-8.2).
- **A3. The body's list of entries recorded against STANDING_AUTHORITY, "(63, 64, 66, 68, 87, 88, 89)", is four short.** Eleven landed: 94, 95, 96 and 97 are missing from the list (CI door F-3.1). The commit is immutable, so correct it in the one-line log entry.
- **A4. `ARCHITECTURE.md:241-248`.**
  - With the seed at 6.0 s, "no first token … within it ⇒ the call aborts, the card lands raw in `triage_review` inside the ≤5s promise" cannot hold for a first-progress abort alone.
  - The ≤5 s landing is carried by D-135's per-card deadline, `BUDGETS["card_landing_seconds"] = 4.5` (`pipeline.py:107, 1673`), which §5.1 does not name.
  - Ruling 72 ordered exactly this one line. The "cures the ≤5s promise" clause was already falsified at 4 s for three rounds (D-082). The code is unchanged and AC-5 stays green.
  - Recommend his next ARCHITECTURE act names the per-card deadline (CI door F-3.2).
  - `pipeline.py:21`'s docstring ("Registry seed: 4s") and `:84-90`'s "owed by his hand" go stale on merge. Those are the hand's engineering to update.
- **A5. `evals/check_pins.py:16-20`.** The `CONTRACT_SHA256` comment ladder "… → this value (v1.21, 2026-08-19 …)" now labels `9a256fda…` as v1.21's value, and the ladder was not extended. It is comment-only, and D-078's third entry holds the truth. The `631793ab…` entry's "← IN FORCE" is now the second such marker; the new entry discloses that.
- **A6. Lock 1's replaced label "Type lock" is not quoted in the "Reconciled" note.** Only the sentence body is quoted (CI door F-3.3).
- **A7. The covenant pin row is re-pinned in place (its own law, and the A3 precedent), not preserved as a verbatim row.** The full `19c6fc0a…` leaves `3_Engineering.md` but survives in the tree and in git.
- **A8. Floors law 4 for Phase 1.**
  - The pins are "recorded in every run's record", but their values are not named.
  - AC-12's "pinned 2vCPU/8GiB Multi-AZ" cannot hold on one container, so a Phase-1 run could be graded on a generous box.
  - This is mitigated by the staging re-run "before any real use", and it is exactly what ruling 96 selected (preparer 4441 flagged the same).
  - Recommend naming the pins (e.g., AC-12's 2 vCPU/8 GiB) in the first run's record or in a dated note.
- **A9. Every oracle shard now runs npm's install for `web/`.** Section 7.4 has the detail. Recommend `npm ci --ignore-scripts` in `gates` at his next §22 act, and SHA-pinned actions.
- **A10. Seven more crucible-bound files move off `crucible/BOOK_0_MANIFEST.md` §4:** `1_Vision.md`, `3_Engineering.md`, `ARCHITECTURE.md`, `CAMPAIGN_CONTRACT.md`, `DECISIONS.md`, `evals/check_pins.py` and the floors file.
  - `main` already has eight bound files drifted: `AGENTS.md`, `CLAUDE.md`, `FORKS.md`, `REHEARSAL.md`, `fix_plan.md` and three statespec files.
  - Nothing in CI or the oracle reads the freeze (`test_crucible_boot` uses mkdtemp sandboxes).
  - The freeze and the stamp are his and parked. I did not run `boot.sh`.
- **A11. Entry wording.**
  - Entry 64 does not restate ruling 64's condition (a), ruling 27's floor. The law is whole only read with entries 27 and 89.
  - Entry 88 omits the moot "0124 stays P0's".
  - Ruling 67's record misquotes R2's sentence; the PR strikes the right bytes.
  - Ruling 95's own text lists `VISION_SHA256` among the constants SR-12 may re-seat while excluding `1_Vision.md`. Entry 95 reproduces that tension faithfully; it belongs to the ruling.
- **A12. `exchange/CHECKER_CHANGES.md` has no entry** for this commit's instrument moves: the workflow steps, the `check_pins` constants and the `session.py` prefix. As his sealed-set act this may sit outside the hand's 64/89 lane. Recommend the build hand records it after the merge with the revert command (`git revert <merge sha>`; reverting sealed files is also his act).
- **A13. The authority test is not discriminating in this environment.** `git log --format='%an %ae' -1 -- exchange/STANDING_AUTHORITY.md` names his identity for hand commits too, so the new header's "the command above then names the hand" will not be literally true here. After 66's second step, the operative test is the cited RULED entry.
- **A14. The fourth amendment's "which goal it serves" statement lives in the vault declaration**, which is not yet placed and not read by me. The in-repo log line states only how it raises the bar: "A restraint added, nothing loosened".
- **A15. The CI records door (`libration-door`, advisory under 89) REFUSED on four grounds.** I weighed each: F-3.1 is A3, F-3.2 is A4, F-8.1 is A1 and F-8.2 is A2. None is a behaviour or security defect of the change.
  - Its F-8.4 is settled from `main`: ruling 87 is a bundle of four acts (the section22 count re-seal, the pii-report-gap rule, the co-keeper Vision text, the vault owed rows). So the Vision's and §22's citations of 87 are correct.
  - Its F-3.6 limbs I verified from bytes: the addenda digests, the seal and block values, all the pins, the symbols, the commit and PR identities, the rulings' existence and the six shards.

## 12. Could not verify

- **Item 4:** the witness offices' latest reports; the vault master's §18 row, template, `verify-pins.sh` and the Vision declaration. All are in the vault and were not read (ruling 68).
- **Why `shard 6 of 6` failed on CI.** I have no log access within my walls. What I have:
  - Its module set is deterministic (`statespec_shards.partition`, 20 modules: `test_access_matrix … test_walk_join`, including `test_session_tool` and `test_check_record`).
  - The same set was green on each of #195–#202, including #201, which landed `main`'s tip.
  - Shards 1–5 ran the identical new steps and the identical non-sharded oracle rows green.
  - None of shard 6's database-backed modules reads any of the 13 changed files.
  - The database-free ones pass on the PR's bytes with and without `web/node_modules`.
  - [[S6LOCAL2]]
  - Shard 6 also started 13 minutes after its siblings (10:28:57Z against 10:15:0xZ). Whether that was a queue or a re-run is not visible to me.
- **Branch protection's actual required contexts:** not queried (walls).
- **Linux and Python 3.12 behaviour of the guards:** I ran them on macOS with Python 3.14.3; CI's green shards 1–5 cover Linux and 3.12 for the non-sharded rows.
- **That he gave rulings 66–98:** the rulings file itself says this is NOT ESTABLISHED by anything in the repository.

SAFE
