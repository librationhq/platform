# Preparer report 4433: act 10, the §22 workflow seal (2026-09-24)

*Transcribed verbatim by the orchestrator from the preparer's hand-back: the harness refused the preparer's own file write ("Subagents should return findings as text, not write report files"), so the preparer returned this text and the orchestrator saved it here unchanged. The orchestrator verified the four files it names (`apply_section22.py` c8d1720f…, `ACT-10-SECTION22.md` 9c4c5529…, `README.md` a1fff92f…, `apply_drafts.py` 054b107e…) and that no `preparer-4433*` overlay remains.*

Worker 4433 (Claude Opus 5.5), report-only. I wrote only under `exchange/enacting-2026-09-24/` in your worktree and committed nothing. No sealed byte changed in any real tree: sealed bytes changed only inside throwaway `git worktree` overlays, and all of them are removed (§4, removal). I read no vault path and opened no never-open path.

## 0. Read first: one deviation and three things I found but did not change

1. **I edited `apply_drafts.py`, which your file list didn't include.** Your order (act 10 before `apply_drafts.py`) cannot run against the committed script. That script refuses any dirty tree, and act 10 leaves three files modified. Scenario A shows it verbatim: `REFUSED: the tree is not clean; start from a fresh branch of origin/main`.
   - **This was already broken before act 10.** README step 1 stages the two record files whenever they are not on `main`, and at `555d21e4` they are not. Scenario C gives the same refusal, so the package at `01240847` stops at step 2 today.
   - **The fix** names five paths that may differ from `origin/main`: act 10's three files and step 1's two record files. Any other difference still refuses (scenario B shows that). The diff is in §6.
   - **The alternative** keeps `apply_drafts.py` untouched: run act 10 after it, with an applier that tolerates its five paths. That loses the byte-for-byte reproduction of the reviewed candidate on his tree. I recommend keeping the edit.
2. **`COMMIT-MESSAGE-DRAFT.txt` does not mention act 10.** I did not edit it. `ACT-10-SECTION22.md` ("Your commit message") has the bullet, the title fragment and ruling 93 for the Landing-Basis line. *(The orchestrator added them to the draft afterwards.)*
3. **README item 5's verification command prints seven lines, not five.** Two of them are regex text inside the canon: `.+` from the bootstrap's `awk` and `(\S+)` from `run_evals.py`'s `_BEGIN`. The anchored form prints exactly the five paths, on `main` and in the final tree: `grep -oE '^<!-- EXECUTABLE: \S+ BEGIN -->$' 3_Engineering.md | sed 's/<!-- EXECUTABLE: //; s/ BEGIN -->//' | sort`. Not edited. *(The orchestrator corrected the README afterwards.)*
4. **README "What the hand did" still names `50e5fd61`; `main` is now `555d21e4`.** `git diff --name-only 50e5fd61 555d21e4` touches none of the eight files the three scripts write, and scenario B applied every anchor on `555d21e4`. Not edited. *(The orchestrator corrected the README afterwards.)*

## 1. The tip

- **`origin/main`:** `555d21e45d93a373c92f6ebf99b384982c6759fc`, fetched 2026-09-24 ("shred: a model's paraphrase gets a home a shred can reach"; the P0 landing).
- **Your branch:** `claude/checkpoint-continuation-20260923` is `01240847` both locally and on origin, and carries ruling 93.
- **Record files:** `exchange/RULINGS_2026-09-24.md` and `exchange/SEATED_SENTENCES_2026-09-24.md` are **not** on `main`.
- **Every act-10 input on main equals the 2026-09-14 baseline:** `3_Engineering.md` is `b7fdd1ac…` and `evals/check_pins.py` is `9d6764ac…`, both equal to derivation.json `inputs`; `.github/workflows/ai-code-gates.yml` is `8212386c…`, the old block; `test_section22_seal.py` is `90ea085c…`, the file both reviews ran; the other four blocks equal `old_manifest`; the pins in force are Vision `19c6fc0a…` and contract `da40bbda…`.
- **The pinned inputs match derivation.json:** supplement `379bd191…`, D10 evidence patch `3aa43154…`, derivation.json itself `82a2f627…`.

## 2. The supplement against main: applied cleanly, nothing re-derived

- **Anchors:** all five hunks were found exactly once (2 in `3_Engineering.md`, 2 in `check_pins.py`, 1 in the workflow). The evidence patch's other files (guard, tools, catalog, doors, test) are untouched.
- **Stage 1 reproduces the reviewed candidate byte for byte:** `eb1a63a5…`, `83d41091…`, `694d3454…`. The applier asserts this.
- **No hash was typed by hand.** At run time the tree's own `section22_manifest()` computes the manifest and seal. The applier refuses unless they equal derivation.json's `proposed_manifest`/`proposed_seal`, the new constants, and each other.
- **Stage 2 changes wording only.** Committed as-is in the enacting commit, the candidate's "D10 COUPLING PROPOSAL, NOT ENACTED" and "The currently enacted seal remains `631793ab…`" would be false. The preparation README reserved the final enactment attribution for enactment. So stage 2 rewrites three prose spans as a draft in his voice: the §18 header line; the new §18 row; the checker's history entry.
- **Every hash in those spans is computed at run time,** and the quoted old row is untouched. The applier verifies that nothing executable, no block and not the Card moved (by comparing the checker's syntax tree, the manifest and the Card hash).
- **The two 2026-09-14 reviews did not read this new wording;** his PR's one review (ruling 89) will. The exact drafted words (the §18 header, the new §18 row, and the checker's history entry) are in `ACT-10-SECTION22.md` and are what `apply_section22.py` writes; he edits them in his own words before committing.

**Which check proves the seal.** Three checks together, all read-only: `evals/check_pins.py`, run directly, proves the seal; `run_evals.py`'s `run_drift_guard()` proves the materialized files equal the canon's blocks; `run_card_guard()` proves the Card is intact. The applier runs all three, and the seal tests' T4 runs them again. `tools/session.py verify` does not check §22's content (only that the sealed paths exist, the Card line, and the Vision prefix), so it is not the check here.

**The workflow wording.** The actual bytes are `run: npm ci` with `working-directory: web`, which is equivalent to `npm --prefix web ci`. The steps go into the `gates` job, after the Python toolchain step.

## 3. `apply_section22.py` (sha256 `c8d1720f…`)

It runs as step 0, from the worktree's top level.
- **It refuses when:** the tree is dirty; it is run from anywhere other than the top level; a pinned patch's hash differs from derivation.json's; or any anchor or supplement line is not found exactly once.
- **Before the first write, it verifies in memory:** the reproduction of the reviewed bytes; exactly one unquoted §18 row, with the old row quoted exactly once; the Card, by region and by `e6859954…`; the checker's syntax tree, unchanged outside the two seal constants; that only the workflow block moves; that the workflow file equals the canon's block; the manifest and seal, via the new checker's own extractor, against derivation.json; that main's seal equals `old_seal`.
- **After writing, it runs** the seal tests, `check_pins.py`, and the drift and Card guards. It prints every block hash, the seal and the Card beside derivation.json's.
- **On any difference it refuses loudly** and prints the restore command.
- **It touches exactly three files.** Its docstring gives the order and why.

## 4. The dry run (commands and verbatim results; abbreviated paths `$W` = `/Users/deepankerseth/Work/.libration-platform-worktrees`, `$HAND` = `$W/claude-continuation-20260923/exchange/enacting-2026-09-24`)

Environment: Python 3.14.3 on macOS (Darwin 25.6.0). Scripts tested: A, B and D ran on the final scripts (`apply_section22.py` `c8d1720f…`, `apply_drafts.py` `054b107e…`, `reseat_pins.py` `3a6e14b6…`); C used only the original `apply_drafts.py` (`ea6adc29…`). Every overlay sat outside every checkout, was detached, carried 4433 in its name, and was removed with `git worktree remove --force`.

**A. The original order against the committed `apply_drafts.py`:** overlay at `555d21e4`; `apply_section22.py` → `applied: 3_Engineering.md`, `applied: evals/check_pins.py`, `applied: .github/workflows/ai-code-gates.yml`; `python3 -m unittest packages.spine.tests.test_section22_seal` → `Ran 12 tests in 0.313s · OK`; `python3 evals/check_pins.py` → vision ✓, contract ✓, floors ✓, `§22 seal: ✓ intact (5 blocks)`, canonical set ✓; the drift guard ✓ on all five blocks and `card: ✓ intact`; the tree's own extractor beside derivation.json: every block, the seal `ae2e290f…`, `CANON_SECTION22_SHA256` as written, and the Card `e6859954…` each ✓; exit 0. `git diff --stat` → the three files, 45 insertions, 3 deletions. Then `apply_drafts.ORIGINAL.py` → `REFUSED: the tree is not clean; start from a fresh branch of origin/main` (exit 2). Overlay removed.

**C. README step 1 then the committed `apply_drafts.py` (the pre-existing defect):** overlay at `555d21e4`; step 1 stages the two record files (`A  exchange/RULINGS_2026-09-24.md`, `A  exchange/SEATED_SENTENCES_2026-09-24.md`); `apply_drafts.ORIGINAL.py` → the same refusal (exit 2). Overlay removed.

**B. The final package, the README's sequence exactly (steps 0, 1, 2, 3), with no founder edits:** overlay at `555d21e4`. Step 0: as in A, every row ✓, exit 0. Step 1: the two record files staged. Step 2: `apply_drafts.py` → `appended: CAMPAIGN_CONTRACT.md`, `drafted: exchange/STANDING_AUTHORITY.md` ×2, `appended: exchange/STANDING_AUTHORITY.md`, `drafted: ARCHITECTURE.md` ×3, `drafted: 3_Engineering.md`, `drafted: 1_Vision.md` ×2, exit 0. Step 3: `reseat_pins.py` → `re-seated VISION_SHA256 and CONTRACT_SHA256 (evals/check_pins.py) and VISION_SHA_PREFIX (tools/session.py); appended the post-act block inside D-078 in DECISIONS.md`, printing `VISION_SHA256 b9604ecd…`, `CONTRACT_SHA256 8a45afad…`, `check_pins.py c635c6b2…`; then `check_pins.py` every row ✓ and the seal tests `Ran 12 tests in 0.490s · OK` (the gate-check lines printed after it are the seal test's own planted-gate witnesses, expected). `git diff --stat HEAD` → 11 files: `.github/workflows/ai-code-gates.yml` 12, `1_Vision.md` 6, `3_Engineering.md` 20, `ARCHITECTURE.md` 17, `CAMPAIGN_CONTRACT.md` 19, `DECISIONS.md` 9, `evals/check_pins.py` 22, `exchange/RULINGS_2026-09-24.md` 1200, `exchange/SEATED_SENTENCES_2026-09-24.md` 67, `exchange/STANDING_AUTHORITY.md` 93, `tools/session.py` 2 — 1454 insertions, 13 deletions. Final state: the drift and Card guards ✓; `CARD_SHA256 = "e6859954…"` present once in `3_Engineering.md`; the Card region's sha256 equals `e6859954…` in the final tree and on main; the anchored EXECUTABLE grep prints exactly the five paths; `check_pins.py` lines 14/22/28/162 carry `VISION_SHA256 b9604ecd…`, `CONTRACT_SHA256 8a45afad…`, `FLOORS_SHA256 7b3892ba…`, `CANON_SECTION22_SHA256 ae2e290f…`; `shasum -a 256 evals/check_pins.py` → `c635c6b2…`; `DECISIONS.md:4398` records that same post-act sha (the D-078 binding matches). Refusals on the now-dirty tree: `apply_section22.py` → `REFUSED: the tree is not clean; act 10 runs FIRST (step 0) …` (exit 2); `apply_drafts.py` → `REFUSED: the tree differs from origin/main beyond act 10's three files and step 1's two record files …` (exit 2); from `evals/` → `REFUSED: run this from the worktree's top level` (exit 2). Overlay removed; `git worktree prune`; `git worktree list | grep -c preparer-4433` → 0; no `preparer-4433*` directory remains.

**D. Missing anchor, an overlay at `339ed294` (before the 2026-08-29 re-seal):** `apply_section22.py` → `REFUSED: 3_Engineering.md: a hunk's anchor should occur exactly once and occurs 0×. Main has moved since 2026-09-14; re-derive the supplement (ACT-10-SECTION22.md, 'If main has moved').` (exit 2); `git status --short` empty; overlay removed.

## 5. Expected pins and seal after his commit

Derived by the tree's own extractor, equal to derivation.json:
```
CANON_SECTION22_MANIFEST =
.github/workflows/ai-code-gates.yml · sha256 `694d3454a53a1b88cf241ab4ff6d1b6ccfe7f05fa55b0fe5e535c9e04257054f` (the value AFTER act 10; the tree today differs where act 10 moves it)
.gitignore · sha256 `9abdd5c78c2ed3c922f1e0ae25139e879c4ea0cbacdfc8fa626c0530ee86f9ac` (the value AFTER act 10; the tree today differs where act 10 moves it)
evals/run_evals.py · sha256 `adb83571c3c7697d698f13c92eac6509acb750e383b12cc97d51ee69907d5d69` (the value AFTER act 10; the tree today differs where act 10 moves it)
evals/statespec_shards.py · sha256 `581bd90c2f29225025e832c6612473fafcabf1fb7e5a25d59890d5078a7b2a89` (the value AFTER act 10; the tree today differs where act 10 moves it)
loop.sh · sha256 `b80673ab1211c49c8b40583b134cecc18afc91f36d64655454880721b93a2fb8` (the value AFTER act 10; the tree today differs where act 10 moves it)
CANON_SECTION22_SHA256 = ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a   (prior 631793ab…)
Card (CARD_SHA256, unchanged) = e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
FLOORS_SHA256 (unchanged)     = 7b3892ba160d2e33f5ebed7e05d8e1997b4c594f5b4ba8c45a518cfa64403532
```
Not derived, because they depend on his final words: `VISION_SHA256`, `CONTRACT_SHA256`, `VISION_SHA_PREFIX`, `check_pins.py`'s post-act sha256. With the drafts unedited the dry run got `b9604ecd…`, `8a45afad…`, `b9604ecdffe73bfc` and `c635c6b2…`. These are a reference only; any edit he makes changes them.

## 6. The diffs (the orchestrator's worktree)

`README.md` (a1fff92f…): act 10 added as item 10 and as step 0 (`python3 "$HAND/apply_section22.py"`, expect `Ran 12 tests … · OK` and every row ✓); step 2's comment reads "refuses on a tree dirty beyond steps 0 and 1"; after `reseat_pins.py` the sequence runs `python3 evals/check_pins.py && python3 -m unittest packages.spine.tests.test_section22_seal`; `git diff --stat` became `git diff --stat HEAD` (plain `git diff` never lists the staged record files) and `.github/workflows/ai-code-gates.yml` and `tools/session.py` join the expected list. Act 10 is numbered step 0 so the other steps keep their numbers.

`apply_drafts.py` (054b107e…): the docstring says it refuses a tree dirty beyond act 10's three files and step 1's two record files; the check became `MAY_DIFFER = {"3_Engineering.md", "evals/check_pins.py", ".github/workflows/ai-code-gates.yml", "exchange/RULINGS_2026-09-24.md", "exchange/SEATED_SENTENCES_2026-09-24.md"}` and `if {ln[3:] for ln in st.stdout.splitlines()} - MAY_DIFFER: die("the tree differs from origin/main beyond act 10's three files and step 1's two record files; start from a fresh branch of origin/main")`.

## 7. What is not established

- **No CI run.** GitHub Actions has not executed setup-node and `npm ci` in the six shards, and the extra minutes are unmeasured. Python 3.12 on Linux was not run; the only platform was Python 3.14.3 on macOS. The dry run used a full checkout, so all canonical files were real, not the empty stand-ins the 2026-09-14 probe used.
- **The D10 guard is not on `main`.** Nothing here runs it, and the Node step sits unused until G-1 and D10 land.
- **E17.1's formal arc review** (the preparation README's precondition 3) is not established by either bounded 2026-09-14 review, by the 12 tests, or by this dry run. Neither review read the enactment wording.
- **The full oracle, `land.sh` and `session.py verify` were not run.**
- **The vault master's current §18 row and template were not read.**
- **The founder's own edits** are proven only by step 3's final check.

## 8. Files written

New: `apply_section22.py` (c8d1720f…), `ACT-10-SECTION22.md` (9c4c5529…). Edited: `README.md` (a1fff92f…), `apply_drafts.py` (054b107e…). Not written by the preparer: this report file (refused by the harness; transcribed by the orchestrator).
