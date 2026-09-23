# MAKER REPORT — worker 4424 — two instrument changes, branch `claude/instruments-2026-09-24`

Maker: Claude Fable 5.1, worker id 4424. Maker ≠ checker: I reviewed nothing of my own; every
claim below is what I ran, with its result line pasted. No claim is made about a run that did
not happen. Two commits, one branch, no landing, no PR, no push to `main`.

## 0 · The tip built on, and the branch

- `git -C …/claude-continuation-20260923 fetch origin main` → `* branch main -> FETCH_HEAD`
- `git rev-parse origin/main` → `50e5fd614d1db998ca000f3cfd6c0d83505d6955` (`50e5fd61 doctrine: the
  sealed pair stops teaching a retired rule`) — the expected tip; P0's merge is not on it.
- `git worktree add -b claude/instruments-2026-09-24 …/instruments-4424 origin/main` → `HEAD is now
  at 50e5fd61`.
- Commits on the branch, in order: **`c8a34601`** (commit 1, the D10 v3 guard) and **`3d713137`**
  (commit 2, the register's subject). This report is a third commit on top; its sha is the
  branch tip and is named in the hand-back, not here (a file cannot carry its own commit's sha).
- Every commit carries the three trailers as briefed (`Landing-Basis: unattended · rulings 70
  and 88 · exchange/RULINGS_2026-09-24.md (work branch, not a landing)`, the co-author line,
  the session line), verified with `git log -1 --format=%B | git interpret-trailers --parse` on
  each: three trailers parsed, no blank line inside the block. The address itself is not
  written in this file: the register admits it under `evidence/` only.
- Walls: `git diff --name-only 50e5fd61..HEAD` lists ten paths; a case-match against the sealed
  set (both the brief's spelling and `tools/session.py`'s), `sheets/`, the two founder lanes,
  `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, P0's files and `db/migrations/` printed
  `no sealed, never-open, P0 or migration path touched`. Nothing under `sheets/` was opened; the
  only contact was `git ls-files sheets/ | wc -l` → `33` (names counted, contents never read).
- Two of the brief's sealed spellings are phantoms on this tree — `crucible/loop.sh` and
  `pyproject.toml` are ABSENT; the real files are `loop.sh` and `packages/spine/pyproject.toml`
  (THE_HANDOFF §2.1 warns of exactly this). Both real ones were protected as well; neither moved.

## 1 · Commit 1 — `c8a34601` — the D10 v3 wording guard (ruling 70)

### 1.1 What was applied, and from where

Ruling 70 enacts *"the D10 v3 wording guard (`exchange/wording-enactment-2026-09-14/`, its v3 and
its two readers)"*. The v3 README says v3's own `candidate.patch` (`b752f363…`) *"seats no review
references"* and that its catalog method produces *"exactly 11 expected missing-review subcase
refusals"* — a guard RED on its own tip. The two v3 readers both return `SAFE TO LAND` for the
**final eight-target candidate** `evidence-candidate/candidate.patch` (`3aa43154…`), which review
one describes as *"replac[ing] the complete earlier guard candidates; those complete patches are
not cumulative"*, and the evidence-candidate README says *"Use this complete guard patch instead
of the earlier v1/v2/v3 guard patches"*. So the bytes ruling 70 enacts — v3 with its two
readers — are the evidence-candidate: the six v3 targets (five byte-identical to v3, verified
with `cmp`; the catalog differing only in eleven entries' `reviews` fields, verified with
`diff`) plus the two readers' reports verbatim under `evidence/doors/`. That is what I applied.

- `git apply --check evidence-candidate/candidate.patch` on `50e5fd61` → exit 0.
- `git apply --exclude=.github/workflows/ai-code-gates.yml evidence-candidate/candidate.patch` →
  exit 0. The withheld hunk is the sealed workflow (+12 lines: `setup-node@v4` 22 + `npm ci` in
  the shard job). `git diff --quiet -- .github/workflows/ai-code-gates.yml` → `workflow: UNCHANGED`.
- `git apply --check product-cure.patch` on `50e5fd61` → `error: patch failed:
  web/src/console/CaseRoom.tsx:439` / `patch does not apply` (exit 1). Per file:
  `CaseRoom.tsx` fails, `ConsoleShell.tsx` OK, `ConsoleShell.test.tsx` OK.
- `git apply --include='web/src/console/ConsoleShell.tsx' --include='web/src/console/ConsoleShell.test.tsx' product-cure.patch` → exit 0.
- `shasum -a 256 web/src/console/ConsoleShell.tsx` after the cure →
  `3354a0b9e8e0554cedb94262ea196b20418e275e77781bf9833be8de3cbaa8df`, which is exactly the
  `source_sha256` the catalog pins for every `ConsoleShell.tsx` entry. Escalations and
  Quarantine on main already equal their catalog pins (`ba641301…`, `6fed48f1…`).

### 1.2 Files changed (numstat · lines after · sha256/16 after)

| file | +/− | lines | sha256 | provenance |
|---|---|---|---|---|
| `A43_PANEL_SENTENCES.md` | +89/−0 | 683 | `967dcde79ea274c7` | package, byte-identical (`cmp`) |
| `A44_PANEL_SENTENCES_2.md` | +13/−0 | 716 | `aa39b54341efb22a` | package, byte-identical |
| `design/console/COPY_CATALOG.json` | +3187/−0 | 3187 | `7471bdcc98479c7c` | package, byte-identical (whole-file sha `7471bdcc…` on both sides) |
| `evidence/doors/d10-source-review-one-2026-09-14.md` | +212/−0 | 212 | `206d1857b41aa2da` | reader one's report, byte-identical to the sha the catalog cites |
| `evidence/doors/d10-source-review-two-2026-09-14.md` | +186/−0 | 186 | `91f52e593147d24b` | reader two's report, byte-identical to the sha the catalog cites |
| `packages/spine/tests/test_console_panel_sentences.py` | +487/−324 | 1454 | `570f5843d2a5f27d` | package (+468/−324) plus my 29-line delta, §1.4 |
| `tools/console_strings.cjs` | +85/−0 | 85 | `a53c97d688bc3e4e` | package, byte-identical |
| `web/src/console/ConsoleShell.test.tsx` | +55/−0 | 950 | `eafd2df72b2eae67` | product cure, byte-identical to the package's adjacent copy |
| `web/src/console/ConsoleShell.tsx` | +25/−11 | 937 | `3354a0b9e8e0554c` | product cure, byte-identical to the package's adjacent copy |

The A43 appendix and the A44 pointer are at the repository ROOT (`A43_PANEL_SENTENCES.md`,
`A44_PANEL_SENTENCES_2.md`), not under `sheets/`; THE_HANDOFF §2.2 names them as the readable
ratified records. They were touched; nothing under `sheets/` was.

### 1.3 What the package asked that I did NOT do, and why

1. **The sealed workflow hunk** (`.github/workflows/ai-code-gates.yml`, +12): sealed (§22
   block; `tools/session.py` `SEALED[0]`). Withheld. The founder's change is quoted in §1.7.
2. **The product cure's `CaseRoom.tsx` hunk** (+9/−3: the six W1–W6 markers and the three
   reworded sentences of the ReviewSignPanel `<details>`): it has NO anchor on `origin/main`.
   `grep -c 'review' web/src/console/CaseRoom.tsx` on the tip → `0`; the review-fetch block the
   hunk edits (`signal: controller.signal` … `response.json()` … `Audience evidence for this
   approval`) is G-1's, and G-1 is not landed (ruling 70: *"G-1 is then re-doored on the green
   oracle and lands after P0"*). There is nothing to rebase onto; porting G-1's panel is not a
   rebase and not mine. Not applied.
3. **Everything else the package's READMEs reserve** — §22 mirror/reseal, the workflow, the R1/R2
   checker combination, a gate, a landing — is the founder's or the landing hand's; none of it
   was done.

### 1.4 My one addition to the guard, disclosed whole

`diff` of the committed guard against the package's `evidence-candidate/files/…/test_console_panel_sentences.py`
is 29 lines, two hunks, nothing else:

- In `_syntax_many`, the `subprocess.run(["node", …])` call is wrapped so that
  `FileNotFoundError` (no `node` on PATH) becomes a NAMED refusal — `AssertionError("console
  syntax extraction refused: `node` is not on PATH. The D10 guard needs Node 22 and the locked
  web toolchain (`npm --prefix web ci`); the oracle shard installs neither until the sealed
  workflow change lands")` — instead of an unnamed error. The package's other refusal (the
  extractor exits non-zero, e.g. `typescript` unresolvable from `web/node_modules`) is untouched
  and already named by the extractor's own stderr.
- One witness, `TheSyntaxBoundaryIsHeld.test_missing_node_refuses_by_name`: patches
  `subprocess.run` to raise `FileNotFoundError` and asserts the named message.

The package's own design sentence this implements: *"Missing Node/TypeScript, invalid production
TSX and malformed parser output refuse."* Before the addition, a missing `node` was a
`FileNotFoundError` traceback (still non-green, but not a refusal that names its cause).

### 1.5 Every check the guard performed — before and after

**Before (`50e5fd61`), 16 methods** — `python3 -m unittest packages.spine.tests.test_console_panel_sentences`
→ `Ran 16 tests in 0.094s` / `OK`:
`test_every_ratified_sentence_is_IN_ITS_FILE` · `test_every_ratified_sentence_carries_ITS_MARKER_in_that_file` ·
`test_every_marker_SITS_AT_the_sentence_it_cites` · `test_no_marker_names_a_sentence_THIS_TABLE_NEVER_HEARD_OF` ·
`test_every_marker_carries_a_cite_of_ONE_OF_TWO_SHAPES` · `test_every_L_cite_is_REALLY_ON_that_line_of_the_drawing` ·
`test_every_RATIFIED_cite_is_RECORDED_IN_HIS_REGISTER` · `test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE` ·
`test_EVERY_console_surface_is_RULED_or_DOCKETED_never_merely_NEW` · `test_every_UNRULED_SURFACE_carries_its_REASON` ·
`test_the_SCAN_would_SEE_a_sentence_nobody_ratified` · `test_the_SCAN_would_SEE_a_sentence_planted_in_a_JSX_ATTRIBUTE` ·
`test_the_SCAN_would_SEE_a_sentence_in_an_ARROW_COMPONENT` · `test_a_RATIFIED_sentence_PLANTED_ON_ANOTHER_SURFACE_is_REFUSED` ·
`test_a_FORGED_CITE_on_a_DUPLICATED_KEY_is_READ` · `test_a_THIRD_AUTHORITY_HIDING_BEHIND_A_STAR_is_READ`.

**After (`c8a34601`), 28 methods = 16 retained (all sixteen names above, unchanged) + 11 from the
package + 1 mine.** The package's eleven: `test_every_catalog_entry_has_a_real_authority_and_local_marker`
(17 subtests, one per catalog entry) · `test_runtime_type_argument_expressions_are_seen_but_types_are_not` ·
`test_types_comments_and_projection_do_not_become_prose` · `test_fallback_local_helper_state_and_assignment_are_seen` ·
`test_prose_attributes_and_both_branches_are_seen` · `test_invalid_production_tsx_refuses` ·
`test_scoped_dispositions_require_one_unambiguous_approval` · `test_every_reported_local_syntax_attack_is_seen` ·
`test_global_census_cannot_borrow_an_unrelated_entry` · `test_reusing_a_machine_value_requires_new_source_context_review` ·
`test_physical_review_identity_and_source_binding`. Mine: `test_missing_node_refuses_by_name`.
The package's README counts 27; 27 + 1 = 28, and `grep -c '    def test_'` → `28`.

What the sixteen retained checks now consume: the census they read comes from the syntax
extractor (`tools/console_strings.cjs` over TypeScript's parser) instead of the regex splitter,
so tooth 4's subject grew from the package's measured 175 legacy pieces to a per-surface census
(`LEGACY_SOURCE_UNITS = 175` is pinned in the guard as the number catalog entries may not move).

### 1.6 The guard's result on this branch — RED, one cause, and it is a fork for the founder

`python3 -m unittest packages.spine.tests.test_console_panel_sentences` on `c8a34601` →
`Ran 28 tests in 12.408s` / `FAILED (failures=9)`. The nine, by name:

- `test_every_catalog_entry_has_a_real_authority_and_local_marker` × 7 subtests: `key='review:summary'`,
  `'review:attribution'`, `'review:limit'`, `'review:reload'`, `'review:invalid'`,
  `'review:unavailable'`, `'machine:caseroom'`;
- `test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE`;
- `test_global_census_cannot_borrow_an_unrelated_entry`.

All nine die at `validate_instances`: `AssertionError: copy classification is not bound to
current surface bytes` (the ninth as `"per-entry occurrence" does not match "copy classification
is not bound to current surface bytes"`). **One cause:** every entry whose `surface` is
`CaseRoom.tsx` pins `source_sha256 = 0d876978cc3405b371ae5a75bf031c78c6b22d687cbf75d47df26dfa026bce39`;
`CaseRoom.tsx` on `origin/main` is `98bac2ce61e5da2a493ac50b8e2563954bac42d6c391a3209bbf6d9bb1f062b2`
(measured with `shasum`). The pinned bytes are G-1's `CaseRoom.tsx` with the product cure's
CaseRoom hunk applied — the ReviewSignPanel with W1–W6 in it — and G-1 is not on main. The other
25 methods pass, including all sixteen retained, the four syntax-boundary teeth, the three
review-binding teeth (which OPEN the two real reader reports at their canonical paths), and mine.

**Why the package is coupled to G-1, as far as the bytes show.** Reader one's measured input
names the tip `8cdf05d test: expose restricted audience flags in approval preview`;
`git merge-base --is-ancestor 8cdf05d origin/main` → NOT an ancestor (merge-base `eb18e296`;
three commits on `8cdf05d` not on main, four on main not on it; the three are G-1's tests). Yet
`git show 8cdf05d:web/src/console/CaseRoom.tsx | shasum` → `98bac2ce…`, main's bytes — so the
CaseRoom hunk did not apply to that commit's tree either, while both readers record `git apply
--check` passing. That is *consistent with, not proof of* (§3.5) G-1's uncommitted maker change
sitting in the orchestrator's working tree on 2026-09-14 when the package was cut (§4.1: a maker
leaves its change uncommitted). I did not open that worktree's history to prove it.

**The collision.** Ruling 70's order of use is *"D10 v3 lands first … then G-1 is re-doored on
the green oracle and lands after P0."* The enacted bytes cannot be green on `main` before G-1:
the guard hard-wires the six W1–W6 keys as founder-adopted CaseRoom entries (`_FOUNDER_D10`, and
`assertEqual(_FOUNDER_D10, {…founder-adopted…})`), and the catalog binds them and
`machine:caseroom` to G-1's `CaseRoom.tsx`. Re-deriving the catalog against main would alter the
six founder-adopted entries (his) and change `machine:caseroom`'s `entry_digest`, voiding the
two readers' `D10-COPY-REVIEW` lines for it; dropping the six reds the guard's own assertion.
Either is deciding his fork. So the bytes are committed faithfully and RED, and the decision is
his:

- **A (first recommendation):** land G-1 and D10 v3 together — G-1's product change (with the
  CaseRoom cure hunk, which applies to it) in the same landing as, or immediately before, this
  guard. The readers' `SAFE TO LAND` is on exactly that combination (both reconstructed all four
  surface hashes *"after the unchanged product patch was reconstructed"*). Reversible by revert.
  Cost: the order in ruling 70's *"Executed"* line flips (G-1 first or joint), nothing else.
- **B (second):** re-derive `COPY_CATALOG.json` against main's `CaseRoom.tsx` — hold the six
  founder-adopted entries and re-bind `machine:caseroom` — and send it back through two readers;
  the guard's `_FOUNDER_D10` assertion must change with it. Cost: a fresh reader pass and a
  guard-code change; the six W1–W6 entries would be re-seated when G-1 lands.
- **C (not recommended):** land as-is; the guard reds every shard on `main` until G-1 lands.

### 1.7 CI: can the guard run in the existing shards without the sealed change? — NO, with evidence

- `.github/workflows/ai-code-gates.yml` (read only; sealed): the `gates` job's steps are
  `actions/checkout@v4` → `actions/setup-python@v5` (`python-version: "3.12"`) → `pip install` of
  five pins → the matrix-width check → `python evals/run_evals.py`. There is no
  `actions/setup-node` and no `npm ci` in that job; those exist only in the separate `web-tests`
  job, which runs `npx vitest run` and nothing Python.
- `evals/run_evals.py` (read only; sealed) runs `python3 evals/statespec_shards.py`, and
  `evals/statespec_shards.py` (read only; sealed) discovers `packages/spine/tests/` with
  `GLOB = "test*.py"` — so `test_console_panel_sentences.py` runs in every shard today (16
  methods) and would run there with 28.
- `tools/console_strings.cjs` line 5: `require(require.resolve('typescript', { paths:
  [process.cwd() + '/web'] }))` — it needs `web/node_modules/typescript`. `web/.gitignore` line 1
  is `node_modules/`, so a checkout has none (`git check-ignore -v web/node_modules` → ignored;
  this worktree had `web/node_modules: ABSENT` before I ran `npm ci`).
- The `Dockerfile` is NOT what the shards run in: the workflow never references it; its stage 1
  (`node:26-slim`) is build-only and its runtime stage is `python:3.14-slim` with no node. It
  is irrelevant to the CI question and was read only to answer it.
- Whether `node` itself is on the `ubuntu-latest` runner's PATH I cannot measure from here (GitHub
  documents Node as preinstalled on that image; unverified by me). It does not matter: with or
  without `node`, `typescript` is absent, the extractor exits non-zero, and `_syntax_many`
  raises `AssertionError("console syntax extraction refused: …")`. If `node` is absent, my
  addition names that instead. **Either way every shard REDs on the guard's first extractor
  call, `success-condition` reads the aggregate as failed, and a landing carrying this guard
  cannot merge until the sealed change lands.** Locally (`npm ci` done, Node 26.0.0) the guard
  runs; §1.6 is its verdict on the content, not on the toolchain.

**The §22 change the founder must make** — quoted from the package's
`section22-preparation/candidate.patch` (sha256 `379bd191e24fa2860589dc614ff1720afcdcaace9f0f9bf450967a3628ea588a`,
32 added / 3 removed lines across two files), which I did NOT apply. Its first hunk, the
embedded workflow block in `3_Engineering.md` §22 (the materialized `ai-code-gates.yml` moves with it):

```
--- a/3_Engineering.md
+++ b/3_Engineering.md
@@ -1361,6 +1361,18 @@
             "fastapi==0.141.1" "uvicorn==0.52.0" "procrastinate==3.9.0" \
             "httpx==0.28.1"
 
+      # D10 keeps the copy tooth in the standalone Python oracle and gives
+      # its single syntax extractor the same locked toolchain as web-tests.
+      # Missing Node/TypeScript refuses; no skip or second copy definition.
+      - uses: actions/setup-node@v4
+        with:
+          node-version: "22"
+          cache: npm
+          cache-dependency-path: web/package-lock.json
+      - name: Install the console syntax toolchain for the oracle
+        run: npm ci
+        working-directory: web
+
       # THE MATRIX AND THE PARTITION WIDTH MUST BE THE SAME NUMBER, and one
```

Its second hunk (`@@ -2172,7 +2184,11 @@`) adds to the §18 registry, under the preserved row,
one blockquoted verbatim copy of the current row and one new row headed **`§22 executable
manifest — D10 COUPLING PROPOSAL, NOT ENACTED (2026-09-14)`** carrying the proposed seal
`ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a` and the five proposed pairs
(`694d3454…  .github/workflows/ai-code-gates.yml` · `9abdd5c7…  .gitignore` · `adb83571…
evals/run_evals.py` · `581bd90c…  evals/statespec_shards.py` · `b80673ab…  loop.sh`); it is
too long to paste whole here and is in the file named above. Its `evals/check_pins.py` hunks:

```
-    "8212386c316d8bd0be02624f3ffcf73579427ef9e9a42a3e90a760a7863cb906  .github/workflows/ai-code-gates.yml\n"
+    "694d3454a53a1b88cf241ab4ff6d1b6ccfe7f05fa55b0fe5e535c9e04257054f  .github/workflows/ai-code-gates.yml\n"
…
-CANON_SECTION22_SHA256 = "631793abf38f88f809a96cf55d41ed17223f27aab97f1dbc1f8f2445a7e3c983"
+CANON_SECTION22_SHA256 = "ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a"
```

plus a thirteen-line history comment. The package's §22 README warns: *"Do not copy this
standalone `files/evals/check_pins.py` over an R1/R2-amended checker"* — the `CONTRACT_SHA256`
constant is owned by a separate amendment. `section22-preparation/candidate-pins.txt` records
the candidate overlay passing the pin checker (`§22 seal: ✓ intact (5 blocks)`). All of this is
founder-reserved (§2.1's one authorized exception, ruling 6 of 2026-09-03, is for a different
edit — `python-version` 3.14 and node in the shard, Q9/Q12 — and the two overlap on the node
half; that reconciliation is his too).

### 1.8 Commands run for commit 1, with their verbatim result lines

- `cd web && npm ci` → exit 0 (the locked set from `web/package-lock.json`; `typescript` 5.9.3).
  Local toolchain: `node v26.0.0`, `npm 11.12.1`, `python3 Python 3.14.3`.
- `python3 -m unittest packages.spine.tests.test_console_panel_sentences` on `50e5fd61` →
  `Ran 16 tests in 0.094s` / `OK`.
- the same on `c8a34601` → `Ran 28 tests in 12.408s` / `FAILED (failures=9)` (§1.6).
- `cd web && npx vitest run src/console/ConsoleShell.test.tsx` → `Test Files  1 passed (1)` /
  `Tests  56 passed (56)` / `Duration  26.19s`. 56 = the 31 existing ConsoleShell tests + the
  package's 24 seat-response regressions + 1 switch regression, the "25 regressions" the brief
  names; both `describe('D10 — …')` blocks ran. jsdom's `Window.scrollTo` warnings remain, as the
  package says.
- `python3 -m unittest packages.spine.tests.test_fictional_register` with the two door reports in
  the tree (they are scanned; `grep -c '@'` on each → `0`) → `Ran 12 tests in 6.665s` / `OK`.
- No Postgres was needed; no container was started; `spine-inst-4424` was never created.

## 2 · Commit 2 — `3d713137` — the register's subject is the tracked tree (ruling 88, SR-2(ii))

### 2.1 The cure

`packages/spine/tests/test_fictional_register.py` (+143/−38; 1337 lines after; sha256/16
`8bfcc61c11b3de19`). Executable changes, each with its reason:

- `_trees()` retired (its docblock kept, struck, with the date and ruling). `_files(root=ROOT)`
  yields `root / os.fsdecode(rel)` for every `rel` in `git -C <root> ls-files -z` (the INDEX —
  what `scripts/land.sh` binds to the tree and what CI checks out), filtered by the unchanged
  `_scannable` (suffix, vendor, self). `check=True`: a root that is not a repository refuses
  rather than scanning nothing.
- `_everything(root=_WITNESS_ROOT)` runs its OWN `git ls-files -z` from its own root, with its
  own `_WITNESS_VENDOR` / `_WITNESS_SKIP` and `samefile()` — the pair still shares no name.
- The announcing sentences (§3.15) are struck and superseded in place: the `_SKIP_SUFFIX`
  docblock's *"THE SUBJECT IS NOW THE REPO'S OWN TOP-LEVEL DIRECTORIES"*, `_files`'s old
  root-half comment, `_everything`'s *"walks `ROOT.iterdir()`"*, and the reach test's message
  (`.env` is no longer named as a file the root half must reach: it is ignored, hence out of
  scope by the ruling's definition).
- `_name_closure` completes its own stated rule (*"`- imported` … both walks legitimately read
  `pathlib`"*), which it applied only in the alias branch: one predicate `knobs = defined -
  (imported - set(alias))` — an import is a shared knob only once this module rebinds it — used
  by both the alias branch and `_reads`. Needed because both walks now read `subprocess` and
  `os`; without it `test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT` REDs on the shipped file
  (`shared = ['os', 'subprocess']`, measured). Two `_CLOSES` rows drive it (17 rows now, 15
  before): the unrebound-import control (expects `[]`) and the rebound-import row (expects
  `['_BASE', 'subprocess']`), the second of which DIES on HEAD's old closure — driven by loading
  `git show 50e5fd61:…test_fictional_register.py` as a module and running the row through it:
  `old=[] new=['_BASE', 'subprocess'] expect=['_BASE', 'subprocess'] -> old DIES, new passes`.
- Imports added: `os`, `subprocess`, `tempfile`.

Every existing tooth is retained: the twelve methods before are the same twelve after, by name,
plus one new. `_VENDOR` and `_SKIP_SUFFIX` still apply (belt-and-braces: nothing tracked lives
under a vendor name today, but a tracked file under one would still be excluded on both sides).
`sheets/` (33 tracked files) stays in scope exactly as before — the machine reads them, prints
no value, and I opened none.

### 2.2 The new test — `test_the_SUBJECT_is_the_TRACKED_tree_and_NOT_the_FILESYSTEM`

In a throwaway `git init` repository under `tempfile.TemporaryDirectory()`, never in this tree:
a tracked `kept/note.md` carrying the module's own planted bytes (the exact `planted` string
`test_a_PLANTED_violation_is_caught` already holds — no new number enters the file), a tracked
clean `README.md`, an UNTRACKED `stray/note.md` and an untracked `stray.md` with the same bytes.
Four legs: (1) `_files(repo)` is exactly `{"README.md", "kept/note.md"}` — the untracked
directory and file are not scanned; (2) the tracked violation IS caught by the shared `_EMAIL` /
`_PHONE` / `_ALLOWED_PHONE` patterns (`caught == ["kept/note.md"]`); (3) `_everything(repo) ==
scanned`; (4) `_files(repo / "kept")` — a subject aimed at one subtree — leaves
`_everything(repo) - narrowed == ["README.md"]`, the witness's RED.

### 2.3 Drives on THIS tree (runtime mutations, one each, the reach test alone)

`clean tree, reach: GREEN` · `_VENDOR |= {'research'} -> RED` · `ROOT = <repo>/packages -> RED` ·
`git ls-files -- packages` (a pathspec on the subject's own call) `-> RED` · `_SKIP_SUFFIX +=
('.py',) -> RED`. And the widening direction, in a throwaway repo with one untracked file: an
`iterdir()`-style subject against the cured witness → `scan-witness = ['stray/x.md']`
(non-empty = the witness would RED). Census on this worktree at `50e5fd61`: `git ls-files` →
1112; the old filesystem walk → 1110 on both sides; the two tracked-but-unwalked are
`exchange/sealed-lane/MANIFEST.sha256` (suffix-excluded) and this module (self) — i.e. on a
clean single-worktree checkout the two subjects coincide, and they diverge exactly where ruling
88 says: worktrees and scratch directories inside the checkout.

### 2.4 Commands run for commit 2, with their verbatim result lines

- `python3 -m unittest packages.spine.tests.test_fictional_register` on `50e5fd61` →
  `Ran 12 tests in 6.590s` / `OK`.
- the same on `3d713137` → `Ran 13 tests in 6.296s` / `OK`. (An intermediate run before the
  closure rule was completed → `Ran 13 tests` / `FAILED (failures=1)` on
  `test_the_WITNESS_SHARES_NO_NAME_WITH_THE_SUBJECT`, the tooth doing its job; recorded so the
  cure's reason is on the record.)
- `python3 -m pytest …` → `No module named pytest`; the tree's own way (THE_HANDOFF §4 /
  `run_evals.py` `pii-lint`) is `unittest`, used above.
- the `pii-lint` row exactly as `evals/run_evals.py` spells it,
  `python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii`
  → `Ran 27 tests in 21.511s` / `OK`.
- name closures after the cure: subject `['ROOT', '_SKIP_SUFFIX', '_VENDOR', '_scannable']`,
  witness `['_WITNESS_ROOT', '_WITNESS_SKIP', '_WITNESS_VENDOR']`, shared `[]`.

### 2.5 A stale sentence outside my lane

THE_HANDOFF §4.9 says the register *"scans the working tree"*; after this commit it scans the
tracked tree. Doctrine is not mine to edit as a delegated hand; noted for the orchestrator.

## 3 · Reverts

- commit 2: `git revert 3d713137`
- commit 1: `git revert c8a34601` (revert 2 first if both; commit 1 adds five new files and
  the revert removes them cleanly — nothing else on the branch depends on them).

## 4 · What I could not verify, and did not claim

- CI itself: not run (no PR, by the brief). §1.7 is read from the sealed bytes, not observed.
- Whether `node` is on the `ubuntu-latest` PATH: unmeasured; immaterial to the answer.
- The provenance inference in §1.6 (G-1 uncommitted in the 09-14 working tree): hedged as such.
- The full oracle, `scripts/land.sh`, `crucible/boot.sh`: not run, by the brief.
