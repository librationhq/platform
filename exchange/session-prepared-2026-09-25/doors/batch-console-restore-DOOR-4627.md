# DOOR 4627 — the console share's restores after bypass door 4571 (maker 4622's `a462969e` on `e163e359`)

*Door 4627 (Claude Opus 5.5). Brief: `…/546409d0-…/scratchpad/briefs/batch-console-restore-DOOR-4627.md`. I made nothing in this unit, spawned no agents and delegated nothing. I did not touch main, the maker's branch or any other worktree. All runs were in my own throwaway detached worktree, `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4627` at `a462969e`, with `SPINE_TEST_WORKER=4627` and container `spine-intake-test-pg-4627`. Both are removed (§6). Scratch (volatile): `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4627/`. It holds my driver `sab.py`, `astproof.py`, `part.py`, the σ copies under `sigma/`, and 20 run records under `runs/<label>.{json,log}`.*

## 1 · The tip and the bytes

- **Pinned.** `git rev-parse a462969e8fa8b3a81fe1f65516a79698b22f9f46 e163e359 96a6c051` → `a462969e8fa8…`, `e163e359f45d0aa27484d92a0f822b8fed6c3bb4`, `96a6c05129f70a03cc4f224ec58ea096cd113305`.
  - `git log --format='%H %P' -1 a462969e` → parent `e163e359…`: one commit on the share.
  - `origin/claude/batch-console-4556` → `a462969e…`. The local ref `claude/batch-console-4556` still reads `e163e359…` (A3).
- **The diff `e163e359..a462969e` is `test_console.py` only, +220/−0.**
  - `git diff --numstat e163e359 a462969e` → `220	0	packages/spine/tests/test_console.py` (one line).
  - `--stat` → `1 file changed, 220 insertions(+)`.
  - `git diff e163e359 a462969e | grep -c '^-[^-]'` → `0`.
- **Nothing else moved.** `git diff --quiet e163e359 a462969e -- . ':!packages/spine/tests/test_console.py'` → rc `0`.
- **The whole share against its base.** `git diff --numstat 96a6c051 a462969e` lists the same 15 files as `96a6c051..e163e359`, with identical counts on 14 of them. The one change is `test_console.py`: `0 231` becomes `0 11`.
  - That 11-line hunk is the sixth test alone: `@@ -2151,17 +2151,6 @@`, removing `def test_the_queue_is_NOT_EMPTY_and_reaches_the_seeded_cards` through its last `assertIn`.
  - So `test_console.py` at the tip is byte-equal to `96a6c051` except for that one test. Every module-level line, import, constant, fixture and helper is equal.
- **The share's other 22 removals are still removed.**
  - `git diff 96a6c051 a462969e | grep -cE '^-\s+def test_|^-\s+it\('` → `22`, and the same grep for `^\+` → `0`. At `e163e359` the count was `27`.
  - The 22 are 21 `def test_` and 1 vitest `it(`, in 11 Python modules plus `CaseRoom.test.tsx`. Their names are exactly door 4570's 27 less the five restored here.
  - The 14 files other than `test_console.py` are byte-equal to `e163e359`, so each of those 22 removals is exactly what door 4570 judged.

## 2 · The five restorations — my own AST proof

`astproof.py` parses `test_console.py` at the three refs from `git show`. For every class method and module function it hashes the segment from the first decorator through `end_lineno` (sha256, 16 hex). Output, verbatim:

```
base defs 62 share defs 56 tip defs 61
removed by e163e359: 6
RESTORED ConsoleReadPathTest.test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports base L2165-2219 873535f4fa5251f2 tip L2154-2208 873535f4fa5251f2 equal=True
RESTORED ConsoleReadPathTest.test_TERMINAL_cards_are_not_in_the_operators_work_queue base L1176-1218 b9cc8d2e4160e2a7 tip L1176-1218 b9cc8d2e4160e2a7 equal=True
RESTORED ConsoleReadPathTest.test_an_EMPTY_report_nobody_shredded_is_not_called_shredded base L1265-1284 940aa4c0076c2d12 tip L1265-1284 940aa4c0076c2d12 equal=True
RESTORED ConsoleReadPathTest.test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update base L678-739 89c689e4d60c9747 tip L678-739 89c689e4d60c9747 equal=True
RESTORED ConsoleReadPathTest.test_the_queue_sorts_by_the_LAWS_secondary_key base L1286-1320 a6e70bd4ec92d9d6 tip L1286-1320 a6e70bd4ec92d9d6 equal=True
STILL-REMOVED ConsoleReadPathTest.test_the_queue_is_NOT_EMPTY_and_reaches_the_seeded_cards
added at tip not in base: []
defs at tip whose text differs from base: []
defs in share whose text differs at tip: []
RESTORED 5 NOT-EQUAL 0
rc=0
```

| test (`ConsoleReadPathTest.`) | base `96a6c051` lines | tip `a462969e` lines | sha16 | equal |
|---|---|---|---|---|
| `test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update` | 678–739 | 678–739 | `89c689e4d60c9747` | yes |
| `test_TERMINAL_cards_are_not_in_the_operators_work_queue` | 1176–1218 | 1176–1218 | `b9cc8d2e4160e2a7` | yes |
| `test_an_EMPTY_report_nobody_shredded_is_not_called_shredded` | 1265–1284 | 1265–1284 | `940aa4c0076c2d12` | yes |
| `test_the_queue_sorts_by_the_LAWS_secondary_key` | 1286–1320 | 1286–1320 | `a6e70bd4ec92d9d6` | yes |
| `test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports` | 2165–2219 | 2154–2208 | `873535f4fa5251f2` | yes |

- The last row sits 11 lines higher because the sixth test above it is gone. Its bytes are equal.
- **Decorators and helpers.** No restored test carries a decorator: each segment starts at its `def`, which is where the first-decorator rule starts. No helper was removed or changed: "defs at tip whose text differs from base: []" covers every method of every class, `setUpClass` and the fixtures included. The whole-file diff (§1) shows module level equal as well.
- **These agree with the maker's pasted proof** (its §2): the same five hashes and the same line spans.

## 3 · Red first, then green, under each σ (door 4571's O5–O9, copied read-only)

- **The σ copies.** I copied `O5`…`O9` from `…/scratchpad/4571/sigma/` to my `sigma/`. `sha256` of each diff's text, 16 hex:
  - O5 `60b2ae13031e8381`; O6 `d2540c45098b280c`; O7 `44c60d7a85fd176c`; O8 `2a1906d272b78b2e`; O9 `2e9786eed39127fb`;
  - one `@@` hunk each.
  - These equal door 4571's §3a and the maker's §3.
- **How the migration σ get a fresh database.** O5–O8 edit `db/migrations/0038_…sql`. `db_util.start_db()` (`packages/spine/tests/db_util.py:52-78` at the tip) opens with `docker rm -f -v` on the worker's container, runs a new one, and applies every `db/migrations/[0-9]*.sql` from the worktree. My driver also removes the container before and after each run, as door 4571's §3 driver does. So every run built its database from the σ'd bytes.
- **The driver** (`sab.py`, mine, after door 4571's), in order:
  1. asserts HEAD = `a462969e…` and `git status --porcelain` empty;
  2. asserts one hunk, runs `git apply --check` then `git apply`, and asserts the target's sha before equals HEAD's blob;
  3. removes the container and runs `python3 -P -m unittest -v <test id>` in one process, with `SPINE_TEST_WORKER=4627` and `PYTHONPATH` = the worktree (the subprocess's cwd is the worktree; no shell `cd`);
  4. removes the container, then `git apply -R`;
  5. asserts the target sha after = before = HEAD blob, `git diff --quiet HEAD` rc 0, and porcelain empty.

Each restored test ran **alone**, under its σ and then without it. Verbatim, except that the random fixture UUIDs in the O5 and O9 messages are elided as marked:

```
RF-O5 ['Ran 1 test in 16.732s'] ['FAILED (failures=1)'] rc=1 wall=17.0s
    FAIL test_console.ConsoleReadPathTest.test_TERMINAL_cards_are_not_in_the_operators_work_queue @ test_console.py:1213 | AssertionError: '<fixture uuid>' unexpectedly found in {'<fixture uuid>', … }
    sigma db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql diff 60b2ae13031e8381 file 3f09b1490d7938eb -> 7fe271c8b7447fdc -> 3f09b1490d7938eb restored(=HEAD blob)=True
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
GF-O5 ['Ran 1 test in 16.467s'] ['OK'] rc=0 wall=16.7s
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
RF-O6 ['Ran 1 test in 16.286s'] ['FAILED (failures=1)'] rc=1 wall=16.5s
    FAIL test_console.ConsoleReadPathTest.test_the_REPRESENTATIVE_is_stable_under_an_unrelated_update @ test_console.py:735 | AssertionError: '00000000-0000-4000-8000-000000000009' != '00000000-0000-4000-8000-000000000000'
    sigma db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql diff d2540c45098b280c file 3f09b1490d7938eb -> 753e8744312b223a -> 3f09b1490d7938eb restored(=HEAD blob)=True
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
GF-O6 ['Ran 1 test in 16.335s'] ['OK'] rc=0 wall=16.6s
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
RF-O7 ['Ran 1 test in 16.775s'] ['FAILED (failures=1)'] rc=1 wall=17.0s
    FAIL test_console.ConsoleReadPathTest.test_ONE_CARD_IS_ONE_ROW_no_matter_how_many_reports @ test_console.py:2206 | AssertionError: datet[22 chars]26, 9, 10, 43, 739577, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')) != datet[22 chars]26, 9, 10, 43, 738505, tzinfo=zoneinfo.ZoneInfo(key='Etc/UTC')) : the row reports when 
    sigma db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql diff 44c60d7a85fd176c file 3f09b1490d7938eb -> 8c9cc051088166f1 -> 3f09b1490d7938eb restored(=HEAD blob)=True
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
GF-O7 ['Ran 1 test in 16.519s'] ['OK'] rc=0 wall=16.8s
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
RF-O8 ['Ran 1 test in 15.976s'] ['FAILED (failures=1)'] rc=1 wall=16.2s
    FAIL test_console.ConsoleReadPathTest.test_an_EMPTY_report_nobody_shredded_is_not_called_shredded @ test_console.py:1281 | AssertionError: True is not false : an empty report NOBODY shredded is being reported as a member exercising a right
    sigma db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql diff 2a1906d272b78b2e file 3f09b1490d7938eb -> 5e6e9f403f7209dd -> 3f09b1490d7938eb restored(=HEAD blob)=True
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
GF-O8 ['Ran 1 test in 15.494s'] ['OK'] rc=0 wall=15.7s
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
RF-O9 ['Ran 1 test in 15.796s'] ['FAILED (failures=1)'] rc=1 wall=16.0s
    FAIL test_console.ConsoleReadPathTest.test_the_queue_sorts_by_the_LAWS_secondary_key @ test_console.py:1316 | AssertionError: Lists differ: ['<fixture uuid A>', '<fixture uuid B>'] != ['<fixture uuid B>', '<fixture uuid A>']
    sigma packages/spine/console/queue.py diff 2e9786eed39127fb file 47af37566cc272cb -> a9b8dc15d9277c56 -> 47af37566cc272cb restored(=HEAD blob)=True
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
GF-O9 ['Ran 1 test in 15.788s'] ['OK'] rc=0 wall=16.0s
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
```

- **Five of five are red alone under their σ on `a462969e`'s product bytes, and green alone without it.** The failing lines (`:1213`, `:735`, `:2206`, `:1281`, `:1316`) are the ones the maker's §3 and the commit message give.
- The target file's sha before → with σ → after equals door 4571's §3a triple for every σ. Every σ was restored to HEAD's blob, and the tree was unchanged after each run (`git diff --quiet HEAD` rc 0, porcelain empty).
- The tip's product bytes are `96a6c051`'s: the only commits above it, `e163e359` and `a462969e`, touch tests only (§1).

## 4 · The six rows kept deleted (door 4571's A5 console rows)

**The maker's σ, read.** I copied its six diffs from `…/scratchpad/4622/sigma/`. Their sha16 equal its §4 table:
- P22 `c7a7784e7d0d2651`; P24 `51a6d3f31b244286`; P50 `13947f51bd88bba1`; P58 `dd8e37879ea6b280`; V044 `627381de6da3c432`;
- #45 = O10 `e67c4a5306e92c32`, which also equals door 4571's.

**Re-driven by my own hand: #45 (both sides) and P22, P24, P50, P58.** That is five of the six; V044 was read, not run.
- **How the deleted tests ran.** Each was run from its `96a6c051` text, placed in my scratch, against the tip tree:
  - `base_test_verification.py` under `basemods/`: its `sys.path.insert(parents[3])` lands on a scratch ancestor with no `packages/`, so `packages.spine` resolves to the worktree. The traceback confirms it (`…/door-4627/packages/spine/verification.py`, line 401).
  - The three P modules under `mirror/packages/spine/tests/`, where `mirror/` symlinks the worktree's top-level entries. Their `REPO = parents[3]` therefore reads the worktree's `web/`, `db/` and `design/`, with the σ applied.
- Verbatim:

```
RF-45-deleted-under-O10 ['Ran 1 test in 16.628s'] ['FAILED (errors=1)'] rc=1 wall=17.0s
    ERROR base_test_verification.Attestation.test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge @ ?:? | ValueError: a live notice holds the resolve edge
    sigma packages/spine/verification.py diff e67c4a5306e92c32 file 1bc3e3d6674c079b -> d378a334d24d8673 -> 1bc3e3d6674c079b restored(=HEAD blob)=True
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
GF-45-deleted-no-sigma ['Ran 1 test in 16.394s'] ['OK'] rc=0 wall=16.7s
RF-45-J2-under-O10 ['Ran 1 test in 17.991s'] ['FAILED (failures=1)'] rc=1 wall=18.8s
    FAIL test_journey_2_operator_accepts.OperatorAccepts.test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT @ test_journey_2_operator_accepts.py:583 | AssertionError: 409 != 200
    sigma packages/spine/verification.py diff e67c4a5306e92c32 file 1bc3e3d6674c079b -> d378a334d24d8673 -> 1bc3e3d6674c079b restored(=HEAD blob)=True
    after: diff --quiet HEAD rc=0 porcelain_empty=True container_rm_rc=0
P22-sigma ['Ran 1 test in 0.000s'] ['OK'] rc=0 wall=0.1s
    sigma web/src/console/lexicon.ts diff c7a7784e7d0d2651 file 03f52bfa233677b0 -> d7377e032daf78cc -> 03f52bfa233677b0 restored(=HEAD blob)=True
P24-sigma ['Ran 1 test in 0.000s'] ['OK'] rc=0 wall=0.1s
    sigma web/src/console/lexicon.ts diff 51a6d3f31b244286 file 03f52bfa233677b0 -> 399ac8a516288c66 -> 03f52bfa233677b0 restored(=HEAD blob)=True
P50-sigma ['Ran 1 test in 0.000s'] ['OK'] rc=0 wall=0.1s
    sigma web/src/console/Ledger.tsx diff 13947f51bd88bba1 file 51906daca19e61f3 -> 7854014a7073ee4f -> 51906daca19e61f3 restored(=HEAD blob)=True
P58-sigma ['Ran 1 test in 0.000s'] ['OK'] rc=0 wall=0.1s
    sigma web/src/router.tsx diff dd8e37879ea6b280 file 26dae1ab07c335be -> d336448a222acb2e -> 26dae1ab07c335be restored(=HEAD blob)=True
P-ctrl-no-sigma ['Ran 4 tests in 0.000s'] ['OK'] rc=0 wall=0.1s
```
(Every run's `after:` line read `diff --quiet HEAD rc=0 porcelain_empty=True`. The #45 base traceback runs from base `:608` in the test, through `_attest` `:125`, to `verification.py:401`, the σ's `raise`.)

**Row by row — is any a lie the suite refused before and by nothing after?**
- **#45 `test_verification…IN_FLIGHT_notice_does_NOT_block_the_resolve_edge` — not a lie; DELETE naming journey 2 holds.**
  - Before: the deleted test refuses O10, on the tip's product bytes (`RF-45-deleted`), and is green without it.
  - After: E\* journey 2 refuses O10 at `:583` (`409 != 200`). Journey 2 is admitted to E\* by doctrine §8.9, on `origin/main`.
  - Journey 2 carries the deleted test's own assertion class. With the notice armed (`test_journey_2_operator_accepts.py:562`, `["dispatch"]["armed"], 1`), it asserts the attest answers 200 (`:583-584`) and reads back `("active", "verified_resolved")` (`:585`). That is the deleted test's `_tracks(card)[:2] == ("active", "verified_resolved")` under a live notice.
- **P22, P24, P50, P58 — not lies; nothing in the product can redden them.**
  - Each stays green alone under the maker's product σ, and the control is green.
  - By reading, each assertion reads only a literal defined in its own test module, or its own file:
    - P22: `DELIBERATELY_RAW`, `test_console_lexicon.py:98`;
    - P24: `RULED_RAW` `:170` and `RATIFIED` `:144`;
    - P50: `UNRULED_SURFACES`, `test_console_panel_sentences.py:175`;
    - P58: `pathlib.Path(__file__).read_text()[:4000]`.
  - So C(T) holds no product byte, and no product σ can be refused by them before or after. This is doctrine §8.6's own reading ("a test that pins a constant defined in the test module itself (P22, P24, P50), a test that asserts a sentence in its own module's header (P58)").
- **V044 (vitest) — not a lie, by reading; not re-run by me** (Could not verify).
  - The deleted case asserts `.signhold` is truthy under `withAct(draft({ state }))` for `draft` and `pending_approval`.
  - The kept `CaseRoom.test.tsx:752-761` (the selector at `:759`) and `:763-776` (at `:774`) assert the stricter `.theact:not(.refuseact) .signhold` under `withRefuse(pending())` and `withRefuse(pending({ state: 'draft' }))`.
  - Those fixtures are field-for-field the same notice (`draft()` at `:462`, `pending()` at `:736`: `approved()` spread, `approval: null`, `deliveries: []`, `words: UNSIGNED`). Both harnesses render the full `<CaseRoom>` over the same read body; the mocks differ only on the `/approve` and `/reject` POSTs.
  - A σ that empties `.signhold` therefore also empties the stricter selector. Whatever V044 refused, a kept case refuses too. Those kept cases are not E\*, and whether a kept non-E\* red confers "no signal" is the reading doctrine §8.9's last sentence leaves open. Either way, no detection is lost.
  - The maker's one σ was green on V044 and red on three kept cases (its §4), which agrees with this.

## 5 · The runs

- **`test_console` in one process at the tip:** `RUN-test_console ['Ran 54 tests in 16.952s'] ['OK'] rc=0`. That is 55 at the base less the sixth.
  - The five restored tests each print `... ok` in that log.
  - `test_the_queue_is_NOT_EMPTY…` is absent from the run.
- **Journeys 1 and 2 in one process at the tip:** `RUN-journeys-1-2 ['Ran 2 tests in 39.328s'] ['OK'] rc=0`. Both print `... ok`:
  - `test_journey_1_member_reports.JourneyOne.test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG`;
  - `test_journey_2_operator_accepts.OperatorAccepts.test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT`.
- **The six-way partition** (`statespec_shards.discover/partition/check_complete` by import; `main` not run). I used `git archive` exports of `packages/spine/tests` at the two older refs in my scratch, via `SPINE_TESTS_ROOT`:
  - `96a6c051`: `modules 129 sizes [22, 22, 22, 21, 21, 21] check_complete [] test_console (4, 1) test_damper (5, 1) sha16 e4e81c6789d64256`
  - `e163e359`: `… test_console (5, 1) test_damper (4, 1) sha16 808418f8bb121f78`
  - `a462969e`: `… test_console (4, 1) test_damper (5, 1) sha16 e4e81c6789d64256`, the base's partition exactly.

## 6 · The walls

- **`check_landing`** (`python3 -P <wt>/evals/check_landing.py`, run as its own command, exit read directly):
  - `--base e163e359… --head a462969e…` → **exit 0**: `1 commit(s)  1 path(s)`; `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`; append-only ✓ (`fix_plan.md untouched`, `session/HANDOFF_LOG.md untouched`); trailers ✓ (`a462969 declares: unattended · rulings 89 99 110 · …`); digests ✓; `person-data: ✓ clean over 220 added line(s) in 1 file(s)`; `check_landing: ✓ all five checks clean`.
  - `--base 96a6c051… --head a462969e…` → **exit 0**: `2 commit(s)  15 path(s)`, all five clean, `person-data: ✓ clean over 157 added line(s) in 8 file(s)`.
- **`tools/archmap.py --check`** → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **No ⚑ or ⌁ line removed** across the share: `git diff 96a6c051 a462969e | grep -c '^-.*[⚑⌁]'` → `0`.
- **Fictional data only.** The added lines' only phone-shaped matches are the tests' own synthetic UUID templates (`00000000-0000-4000-8000-…`). This report elides the random fixture UUIDs and quotes no key and no person-data.
- **Sealed set.** My six σ targets checked against `tools/session.py`'s `SEALED` by import: `SEALED count 12`, `sealed among my sigma targets: []`.
  - The 0038 migration σ were applied only transiently in my throwaway and reversed sha-equal, as door 4571 did.
- **The tree.**
  - `git status --porcelain` was empty after every one of the 20 runs, and at the end at HEAD `a462969e…`.
  - `--ignored` printed nothing: no `__pycache__`, and no `node_modules`, because I ran no npm.
- **Nothing left behind.**
  - `docker ps -a … | grep -c 'pg-4627'` → `0`.
  - `git worktree remove …/door-4627` rc 0; `worktree list | grep -c door-4627` → `0`; the directory is gone.
  - I touched no other worker's container.
- **Nothing walled was opened.** I read nothing under `sheets/`, `exchange/founder-lane/` or `exchange/sealed-lane/`, and no `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault.
  - Every `git grep` I ran carried the wall exclusions or was scoped to named product and test paths.
  - `TESTING_DOCTRINE.md` was read by `git show` into my scratch. `THE_HANDOFF.md` §2, §3, §5 and §8 were read from the main checkout's file.
- **Disclosed.** Building the scratch mirror, a loop symlinked every top-level entry of my worktree, `sheets`, `exchange` and `crucible` among them. I deleted those three symlinks before any run, without reading through them. The remaining links dangle now that the worktree is gone.
- **Not done:** no push, merge or pull request; no freeze or stamp; no `land.sh` or `boot.sh`; no full oracle; no `cd`; no `&` chains.

## BLOCKING

**None.** The commit adds 220 lines to one test file and removes nothing, so it can only add refusals.
- Each of the five restorations is byte-equal to `96a6c051` by my own AST proof, and red alone under door 4571's σ on the tip's product bytes, green without.
- The share's other 22 removals are untouched.
- Of the six A5 rows kept deleted, none is a sabotage the suite refused before and nothing refuses after:
  - #45's O10 is refused by E\* journey 2;
  - P22, P24, P50 and P58 have no product byte in their reach;
  - V044's assertion is contained in two kept cases' stricter one.
- `test_console` and journeys 1 and 2 are green, and the walls hold.

## Advisory

- **A1. A sentence in the share's own bytes now says the opposite of the measured disposition of #45.**
  - `packages/spine/tests/test_verification.py:64-66` at `a462969e` (added by `e163e359`) reads: "property 7's witness was deleted with "nothing caught" named (ruling 110) — no sabotage of its covered code reddened it; this file no longer holds a witness of property 7."
  - O10 reddens that witness (door 4571's §3a; the maker's §4; my `RF-45-deleted-under-O10`). The disposition is now DELETE naming journey 2 (the maker's §6; this commit's message).
  - This commit does not touch the sentence. Written into a module docstring, it would land false (THE_HANDOFF §3.15).
  - A comment-only cure (for example: "deleted naming journey 2: door 4571's O10 reddens it, and journey 2 refuses O10 at `:583`") belongs in the combined landing's re-cut. The cure is the orchestrator's to dispatch; I commission none.
- **A2. Doctrine §8.9's console bullet is now one-sixth true.**
  - §8.9 (on `origin/main` `47c82414`) says the six `ConsoleReadPathTest` deletions are "DELETE naming journey 1".
  - After this commit, five are restored. Only `test_the_queue_is_NOT_EMPTY…` stays deleted naming journey 1, and on door 4570's gross `LIMIT 0` σ alone.
  - The file is append-only, so the record needs a dated append. The register entry should carry the maker's §6 console paragraph with door 4570's A1 wording and door 4571's O5–O9, as the maker proposes.
- **A3. The local branch ref lags the remote.** `claude/batch-console-4556` reads `e163e359` locally and `a462969e` on `origin`. The maker pushed `HEAD:refs/heads/…` from a detached worktree, and the local branch is checked out in maker 4556's worktree. The re-cut should take `a462969e` by sha, not by the local branch name.
- **A4. Door 4570's advisories against this commit.**
  - Its A1 is answered: the five are restored, red-first proven, and the sixth is DELETE naming journey 1 under §8.9, qualified as in A2 above.
  - Its A9 is answered: the maker's §6 now proposes the console register paragraph. Its figures re-add on the bytes: 22 = 10 folded + 7 naming E + 5 "nothing caught"; 27 = 22 + 5; 11 Python modules and 1 vitest file.
  - Its A10 no longer holds for this share: at `a462969e` the six-way partition equals the base's (`sha16 e4e81c6789d64256`; `test_console` (4, 1), `test_damper` (5, 1)), where `e163e359` had swapped them. Door 4571's 131-module combined partition was not re-measured by me.
  - Its A2, A3, A4, A5, A6, A7 and A8 are untouched by this commit, and they stand.
- **A5. The maker's "30 E\* modules" for #45 were not re-run by me.** I re-drove journey 2 alone under O10 (red at `:583`). That one red settles the act, so the other 29 modules do not bear on it.

## Could not verify

- **V044 was not run by me.** Running it needs `npm ci` into a worktree. Its containment in the kept `:752-761` (the selector at `:759`) and `:763-776` (at `:774`) cases is my reading of the fixtures, the harnesses and the selectors (§4). The maker's vitest runs (its §4) are its measurement, not mine.
- **O6 is probabilistic** by the restored test's own account (door 4571 quotes "measured catch rate was 4/5"). It went red in my one run. That it always does is not established.
- **The sixth test's `LIMIT 0` measurement** is door 4570's. I did not re-drive it. By reading, the kept `test_console.py:366`, `:476`, `:553` and `:2215` assert that the `own`, `shielded` and `urgent` seeds reach the queue.
- **E\* beyond the two journeys** under O5–O9 was not re-run on these bytes. That "nothing after the batch refuses O5–O9" is door 4571's measurement at `e4b8af5e`. My runs establish only that the restored tests now refuse them.
- **The combined batch on current main** (`origin/main` `47c82414`, which moved `verification.py` among other files) was not measured. The O10 hunk applied here to the share tip's bytes, with context matching at an offset.
- **CI's interpreter.** Every run was local `python3` 3.14.3 on macOS. CI pins 3.12 (THE_HANDOFF §3.13).

## Cost

- **Tokens:** about 0.24 M by my context counter: 14,986,938 at the brief, 14,748,594 at the last read-back of this report. That is the counter's granularity, not a billing figure.
- **Tool uses:** 68, counted from my transcript, the report write, two citation fixes and the hand-back included.
- **Wall time:** 2026-09-26 14:36:33 IST (09:06:33Z, the first command's `date`) to about 14:55 IST.
  - Machine time: 20 run records, about 4.6 min, serial on worker 4627 (red-first 09:09:19Z–09:12:05Z; the six rows 09:15:43Z–09:16:38Z; the module runs 09:16:57Z–09:17:54Z).
- **Agents spawned:** none. **Delegated:** nothing.

SAFE

## Addendum · 2026-09-26, from 15:02:54 IST — the cures of this report's A1 (`d713d39e`) and A2 (the prepared §8.9 bullet)

*This addendum answers the coordinator's follow-up. The verdict above, on `a462969e`, stands as written. This addendum judges `d713d39eac0ff0cd280619a772595ebfe672dd88` and the bullet's text.*
- *It is read-only. I made no worktree, started no container and ran no suite: the commit moves docstring lines only, and the bullet is in no commit.*
- *I spawned no agents, used no `cd`, and touched neither main nor the share branch.*
- *Scratch: `…/scratchpad/4627/a1/` (`docproof.py`, `msg.txt`) and `…/scratchpad/4627/a2/` (my copies of the doctrine, and `applytest/`).*

### The cure of A1 — `d713d39e`: confirmed, docstring lines only

- **Pinned.** `git fetch -q origin` → rc 0.
  - `origin/claude/batch-console-4556` → `d713d39eac0ff0cd280619a772595ebfe672dd88`, whose parent is `a462969e8fa8…` (`git log --format='%H %P' -1`).
  - `origin/main` → `47c82414f79afe2a290f63de1f1d05cc80a4c60f`.
- **The diff.** `git diff --numstat a462969e d713d39e` → `8	3	packages/spine/tests/test_verification.py`, and nothing else.
  - With context it is one hunk, `@@ -61,9 +61,14 @@`; `-U0` gives `@@ -64,3 +64,8 @@`.
  - The three removed lines are the old sentence. The eight added lines are the new sentence, at lines 64–71 of `d713d39e`.
- **Only the docstring moved: my own proof.** `docproof.py` parses the file at both refs, checks that body[0] is the module docstring, then hashes two things: `ast.dump` of every statement after it, and the raw bytes after its closing line. Verbatim:
  ```
  a462969e docstring L1-71 ast-after-docstring a4a519ab82b9116f bytes-after-docstring aefab57d3a416047 def test_ 19 lines 1028
  d713d39e docstring L1-76 ast-after-docstring a4a519ab82b9116f bytes-after-docstring aefab57d3a416047 def test_ 19 lines 1033
  ast after docstring equal: True | bytes after docstring equal: True | def test_ equal: True
  rc=0
  ```
  - The docstring's closing `"""` is at line 76, and the file has 19 `def test_` at both refs, as the hand counted.
  - The hunk (61–71) lies inside the docstring (1–76), and the bytes before it are unchanged.
  - Nothing reads this module's text. `git grep -n 'test_verification' d713d39e -- packages tools evals` (walls excluded) finds only `attest_verification` substrings, in product and test code, and no reader of the file.
- **Every claim in the new sentence, against the measurements:**
  - "property 7's witness (`test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge`) was deleted and the deletion stands, but not as "nothing caught"". True: §1 lists it among the 22 removals, and the sections above it are unchanged.
  - "Door 4571's one-hunk σ O10 (`verification.py`: a live notice refuses the resolve edge) reddens it". True.
    - Door 4571 §3a O10: `FAILED (errors=1)`.
    - Mine: `RF-45-deleted-under-O10` → `ValueError: a live notice holds the resolve edge`, on the share tip's product bytes, and green without the σ (§4).
    - O10 is one `@@` hunk in `packages/spine/verification.py`.
  - "E* journey 2 refuses O10 as well — its attest after the work order closes answers 409, not 200". True.
    - Mine: `RF-45-J2-under-O10` → `test_journey_2_operator_accepts.py:583 | AssertionError: 409 != 200`.
    - At `a462969e` that assertion is the second `post(attest, json=vouched)`, which expects 200 (`:583-584`). It comes after the work-order close answers 200 (`:577-579`) and after the card reads `("active", "work_done")` (`:582`).
    - Journey 2 is in E\* by doctrine §8.9 on main.
  - "It is DELETE naming journey 2". This is the disposition of the maker's §6, and of my §4.
  - "this file no longer holds a witness of property 7". True: the test is absent at both refs.
- **No line number that main's movement would falsify.** The sentence names the module, not a line. The assertion sits at `:583` at `a462969e` and at `:585` on `origin/main` (`git show origin/main:… | grep -n 'post(attest, json=vouched).status_code'` → `574`, `585`).
- **The walls for this commit.**
  - `git interpret-trailers --parse` of its message returns the three contiguous trailers (`Landing-Basis: unattended · rulings 89 99 110 · …`, `Co-Authored-By`, `Claude-Session`).
  - The added-line phone, email and URL shape scan → `0`. Removed ⚑/⌁ lines → `0`.
  - `test_verification.py` is not in the sealed set.
  - The message's own account ("Docstring lines only … Nothing else in the file moves") matches the bytes.
- **Cured: this report's A1.**

### The cure of A2 — the prepared bullet: confirmed as text, with one clause to tighten; it is in no commit yet

- **Why it is not on the branch holds.**
  - The branch's doctrine at `d713d39e` has 109 lines and seven `### 8.` headings (8.1–8.7).
  - `head -109` of main's file equals it byte for byte (`cmp` rc 0), so an append on the branch would land under §8.7.
- **The bytes.**
  - `bullet.md` sha256 `717d6d8fe54a0645dbf1…`, and the patch `efd867b5d507deff…`, both as stated.
  - My own copy of `47c82414:exchange/TESTING_DOCTRINE.md` has 151 lines, sha256 `2f6661bef05e03dd…`, and is `cmp`-equal to the maker's copy.
  - `git -C <scratch>/applytest apply --check <patch>` → rc 0, then `apply` → rc 0. The result has 152 lines: the first 151 are byte-equal to main's, and the one added line is `bullet.md`'s text.
  - **It edits no existing line.** Main's line 149 is the bullet it corrects ("What this changes for the deletion batch (ruling 110)"), and in an append-only file its "(line 149)" cannot move.
- **Sentence by sentence:**
  1. *Lead-in* ("Correction under … (line 149), 2026-09-26 14:58 IST (door 4627's A2; maker 4622, …)"). Holds.
     - The line is right, and the attribution is right: this report's A2.
     - The stamp takes the form of the correction above it (`2026-09-26 04:03 IST`) and is later than it.
     - That 14:58 was read from the clock is the maker's account; its files' mtimes agree to the minute.
  2. "of that bullet's six `ConsoleReadPathTest` deletions, five are restored and one stays DELETE naming journey 1". Holds on the bytes of `a462969e` and `d713d39e` (§1, §2). It is true on main only when it lands together with those commits (A7).
  3. "Bypass door 4571 (B1; FINDINGS 5–9) cut a one-hunk σ of each deleted test's own assertion class — O5–O8 in `db/migrations/0038_…sql`, O9 in `packages/spine/console/queue.py` — and found each refused at the base only by the deleted test, and at the tip by nothing in the 14 modules that name the queue, journey 1 among them (`Ran 281 tests … OK`, its §3a)."
     - B1 and FINDINGS 5–9 are right, and so are the files (each σ's `+++ b/` header, §3).
     - "Ran 281 … OK" over 14 modules is right: door 4571's report lines 150–154, the `W-O5`…`W-O9` rows of §3a's sweep table.
     - "journey 1 among them" is right: its §3a says "FL and journey 1 among them".
     - "refused at the base only by the deleted test" is door 4571's FINDINGS wording. Its base runs covered `test_console` alone (`1 mod, Ran 55 tests`).
     - **One phrase reads wider than the evidence: "each deleted test's".** Placed after "that bullet's six", it can be read as all six. Door 4571 cut five σ, one per restored test, and says of the sixth "I did not re-drive it (Could not verify)" (its line 338). See A6.
  4. "Maker 4622 restored the five byte-equal to `96a6c051` (… at `a462969e`), each red alone under its σ and green without; door 4627 re-drove them on that commit and passed it SAFE." Holds: §2, §3 and the verdict above.
  5. *The five names and their glosses* (O5 `merged` left off the terminal list; O6 the representative's tiebreak dropped; O7 the row takes the representative's arrival; O8 an empty report read as shredded; O9 the queue sorted by report arrival). Hold: each name pairs with its σ exactly as in door 4571's FINDINGS 5–9 and in the diffs (§3).
  6. "The one that stays is `test_the_queue_is_NOT_EMPTY_and_reaches_the_seeded_cards`: door 4570's `LIMIT 0` σ (its A1) is refused at the tip by journey 1 and by kept `test_console` tests, so the bullet's reading holds for it alone." Holds as scoped.
     - Door 4570's A1: at `e163e359`, 16 kept `test_console` tests are red (plus one `test_console_ledger` test, which the bullet omits harmlessly), and journey 1 is red at `:495`.
     - The "so" ties the conclusion to that one σ.
     - Nobody σ-probed the sixth's per-seed `assertIn`s (own, urgent, shielded). By my reading, kept tests that are not E\* assert each seed (Could not verify above). This is not an overstatement, because the basis is named in the sentence.
  7. "Door 4570's A1 had said the six were not "nothing caught"; journey 1's admission answered it for the gross σ only, and door 4571's O5–O9 are the properties it did not reach." Holds.
     - Door 4570's A1 heading says so.
     - Door 4571's line 320: "§8.9's "DELETE naming journey 1" holds for the gross σ only".
     - Its `W-O5`…`W-O9` runs leave journey 1 green.
- **Cured as text: this report's A2**, once the hand appends it where and when A7 says.

### Addendum findings

Blocking on `d713d39e` and on the bullet's text: **None.** The commit moves docstring lines only, and every claim in it is measured. The bullet edits no line, and none of its sentences contradicts the bytes or the reports.

- **A6. Tighten one phrase in the bullet before it is appended.** In sentence 3, "cut a one-hunk σ of each deleted test's own assertion class" should read, for example, "cut a one-hunk σ of each of five of them, in the test's own assertion class". As written it can be read to cover the sixth, which door 4571 did not probe (its line 338). A wording point, not a behaviour; the maker's text is its own to cure.
- **A7. The bullet is true on main only in the landing that also carries `a462969e` and `d713d39e`.** It says "five are restored". Appended in any records commit before the batch's code lands, it would be false on main. The hand's plan puts it in the batch landing's own records commit, after main's line 151, and that satisfies this. If main's doctrine grows first, the patch's context moves, but the "(line 149)" citation cannot.

**Could not verify (addendum).**
- `check_landing`, `archmap --check` and the `test_verification` run at `d713d39e` are the maker's (exit 0; `Ran 19 tests … OK`). I re-ran none of them. My AST and bytes proof shows the code after the docstring unchanged.
- The 14:58 IST stamp's clock read is the maker's own account.
- A σ of the sixth test's per-seed assertions, as above.

**Cost of the addendum.**
- **Tokens:** about 0.03 M by my context counter: 14,747,264 after the first hand-back, about 14,716,000 at this writing.
- **Tool uses:** 12, counted from my transcript, this append and the hand-back included.
- **Wall time:** 15:02:54 IST (the first command's `date`) to about 15:10 IST.
- **Machine time:** none beyond git and the scripts.
- **Agents spawned:** none. **Delegated:** nothing.

SAFE
