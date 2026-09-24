*Landed copy: 5 occurrence(s) of the build machine's home directory path are written as `~` in this copy (the CI records door of 2026-09-25 read the account name in such a path as person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4528 — M-2: the capability ledger v1 and the test that keeps it honest

*Maker 4528, Opus 5.5. I built two files on `claude/m2-capability-ledger-4528`, in the worktree
`~/Work/.libration-platform-worktrees/m2-4528`. I pushed that branch only. I landed nothing, opened no pull request
and spawned no agents. I opened no walled path: no `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`,
`*DOSSIER*`, `crucible/ANSWERS*`, `.env` or vault file. I touched no sealed file. The ledger names no person and carries no
email address or telephone number; `check_landing`'s person-data check is clean over the 794 added lines. Times are UTC.*

## 0. The tip and the branch
- **Fetched** at 20:18 UTC on 2026-09-24 (01:48 IST on 09-25): `origin/main` = `2a52b6a9ca79782c3c930cbc2278f7b4e81d6197`, as the brief
  said. I fetched again at 20:46 UTC and it had not moved (`git log 2a52b6a9..origin/main` printed nothing).
- **Worktree:** `git -C "~/Work/Libration AI Platform" worktree add -b claude/m2-capability-ledger-4528
  ~/Work/.libration-platform-worktrees/m2-4528 origin/main` → `HEAD is now at 2a52b6a9`.
- **Commits, in order.** Each carries `Landing-Basis: unattended · ruling 89 · …`, `Co-Authored-By: Claude Opus 5.5
  <noreply@anthropic.com>` and `Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc`, as one contiguous trailer
  block. `check_landing` requires the basis trailer, so I added it. The brief named only the other two.
  1. `2dd023a3`: the test, red first. No ledger exists at this commit.
  2. `29bf1f8e`: the ledger v1 (200 rows); the test goes green. This commit also adds the four `ponytail:` ceiling comments to the test.
  3. `c797b721`: a correction to the ledger's header. The first paragraph said every row came from map 4526. The refusal rows
     came from inventory 4507, so that overclaimed.
- **Pushed:** `origin/claude/m2-capability-ledger-4528` = **`c797b72148363d1c4a4a3be06b4460de558d3027`** (`git ls-remote`).

## 1. Files changed
Every figure below comes from `wc -l`, `wc -c` and `shasum -a 256 | cut -c1-16` at `c797b721`.

| file | lines | bytes | sha256 (16 hex) |
|---|---|---|---|
| `exchange/CAPABILITY_LEDGER.md` (new) | 271 | 72,254 | `95a493ed33633f20` |
| `packages/spine/tests/test_capability_ledger.py` (new) | 523 | 24,510 | `37811dadbdf297e9` |

`git diff --stat origin/main..HEAD` gives: `2 files changed, 794 insertions(+)`, with 0 deletions.

## 2. Commands and their verbatim result lines
- **Red, before the ledger existed.** This is the test file's content as committed in `2dd023a3`. The command was `python3 -m unittest
  packages.spine.tests.test_capability_ledger -v`, and it printed:
  - `test_the_LEDGER_tells_the_truth … FAIL`
  - `test_the_SELF_CHECK_every_planted_lie_is_refused_by_name … ok`
  - `test_the_SELF_CHECK_the_honest_fixture_is_clean … ok`
  - `AssertionError: False is not true : ~/Work/.libration-platform-worktrees/m2-4528/exchange/CAPABILITY_LEDGER.md does not exist`
  - `Ran 3 tests in 0.054s` / `FAILED (failures=1)`
- **The brief's pytest command.** `python3 -m pytest packages/spine/tests/test_capability_ledger.py -q` printed
  `/opt/homebrew/opt/python@3.14/bin/python3.14: No module named pytest`.
  - No pytest is installed anywhere on this machine. `which -a pytest` found nothing, and `python3.12 -m pytest` also printed
    "No module named pytest".
  - I installed nothing. The repository's runner is `unittest`, which is what the shard runs, so I used that.
- **Green, at `c797b721`.** `python3 -m unittest packages.spine.tests.test_capability_ledger` printed `Ran 3 tests in 0.289s` /
  `OK`. The wall time was 1.9 s, measured with `time`. The run makes no database, network or subprocess call.
- **The self-check's teeth.** I ran `scratchpad/4528/sabotage_4528.py`. It applies ten one-hunk sabotages to the module's source
  in memory (execed, never written) and reruns the self-check under each. The ten lines it printed:
  - `RED   s1 GREEN-without-witness rule removed: ['lie passed: GREEN with no witness']`
  - `RED   s2 floor record existence not checked: ['lie passed: a floor value with no record']`
  - `RED   s3 witness def looked up at module level only: ['honest fixture refused']`
  - `RED   s4 counts never compared: ['lie passed: a counts block typed by hand']`
  - `RED   s5 qualified-over-stand-in not refused: ['lie passed: an integration that claims qualified over a seam']`
  - `RED   s6 routes not checked: ['lie passed: a route the app does not serve']`
  - `RED   s7 stray table lines ignored: ['lie passed: a row stranded after the table']`
  - `RED   s8 AC completeness not checked: ['lie passed: an AC with no row']`
  - `RED   s9 scope phase range not checked: ['lie passed: a scope row naming Phase 1', 'lie passed: a scope row naming Phase 6']`
  - `RED   s10 evidence paths not checked: ['lie passed: an evidence path that does not exist']`
  - `control (no sabotage): GREEN`
- **Lies planted in the real ledger's text** (in memory):
  - L-S1's witness renamed → `L-S1: witness 'test_the_LOOP_ENDS_nowhere' is not defined in class LivingLoop of 'tests/test_living_loop.py'`
  - AC-9 set to GREEN → `AC-9: GREEN with no witness`, `… no evidence a stranger can open`, `… no mechanism`
  - I-1 tagged `[qualified]` → `I-1: claims '[qualified]' while the code says ['fake', 'seam']`
  - a row deleted → `counts: the '## Counts' block differs from the table …`
- **The landing checker.** `python3 evals/check_landing.py --base origin/main --head HEAD`, run at `29bf1f8e`, printed
  `check_landing: ✓ all five checks clean` with exit 0 (the sealed set, append-only, trailers, digests, and person-data "clean over
  794 added line(s) in 2 file(s)"). I ran it again at `c797b721`, the final tip. It printed `check_landing: base origin/main  head HEAD  3 commit(s)  2 path(s)` … `trailers: ✓ 3 commit(s)` … `check_landing: ✓ all five checks clean`, with exit 0. I read the exit through zsh's `pipestatus[1]`, not through the pipe.
- **The shard.** I ran `scratchpad/4528/run_shard_4528.py` from the worktree root.
  - It builds the partition from the runner's own `discover()`/`partition()`/`check_complete()`. It is 6 wide, as CI sets
    `SPINE_SHARDS: 6`. It found 124 modules, and `test_capability_ledger` falls in **shard 1 of 6**, with 21 modules:
    test_confession, test_adapter_sources, test_capability_ledger, test_check_record, test_console_escalations,
    test_console_notices, test_console_text_boundary, test_criteria_people, test_epoch_hold, test_health_seam,
    test_living_loop, test_notice_page, test_openai_adapter, test_proof_chain, test_q34_q35, test_revoked_during_hold,
    test_send_classes, test_session_tool, test_suite_integrity, test_tranche_stop_law and test_walk_front.
  - It runs the runner's own command shape, `[python, -m, unittest, packages.spine.tests.<m> …]`, under
    `SPINE_TEST_WORKER=4528`.
  - Verbatim: `Ran 501 tests in 467.257s` / `OK` / `exit=0 wall=468.8s ran=['501']`, 20:45–20:53 UTC.
  - My first attempt failed and ran nothing: `ModuleNotFoundError: No module named ' packages'`. zsh does not word-split an
    unquoted variable, so the module list reached unittest as one argument. It is disclosed here, not counted.
  - **One overlap, stated.** Commit 3 (`c797b721`), the ledger header's one-paragraph correction, was written while this shard was
    running. The test files did not change, and neither did the ledger's table. After the shard I reran the module at
    `c797b721`: `Ran 3 tests in 0.277s` / `OK`.

## 3. The state vocabulary
The vocabulary is closed, and the test refuses any other word.
- **GREEN:** every one of these holds:
  - the capability is built (its mechanism exists);
  - it is witnessed by a named E\* test or carve-out test;
  - its floor is measured or `n/a`;
  - a door report a stranger can open is in `evidence`;
  - no door's could-not-verify stands against it.
- **AMBER:** one of these holds:
  - it is built, but its witness is isolated, or it is witnessed only on a stand-in;
  - its floor is `UNMEASURED`;
  - a door's could-not-verify stands;
  - it is partly built;
  - it is `unsettled: <reason>`.
- **RED:** it is not built on `main`. This includes a unit that is in flight, or doored but not landed.
- **WAITS-FOUNDER:** it is blocked on his act. These are the map's 13.
- **SCOPE-PHASE-n**, with n from 2 to 5.
- **SUPERSEDED→id:** `evidence` must then name the landing that superseded it.

## 4. The counts block, copied from the test's own output
The command was `python3 -m packages.spine.tests.test_capability_ledger` (exit 0). It was never typed.
```text
rows: 200
class loop: 14
class ac: 69
class journey: 20
class integration: 19
class refusal: 61
class scope: 17
state GREEN: 62
state AMBER: 52
state RED: 56
state WAITS-FOUNDER: 13
state SCOPE-PHASE-2: 12
state SCOPE-PHASE-4: 2
state SCOPE-PHASE-5: 3
state SUPERSEDED: 0
```
**Which rows those are**, from `parse()` over the ledger:
- **GREEN (62):**
  - 5 loop rows: L-S1, L-S3, L-S4, L-S5, L-S7b.
  - 1 integration: I-5, the local test authority, which is named as a simulator.
  - 56 refusal rows.
  - No AC row can be GREEN in v1: every one has an UNMEASURED floor.
- **RED (56):**
  - 51 gap rows.
  - AC-9 and AC-13.
  - J-1.interrupted and J-1.appeals.
  - SC-standing.
- **AMBER (52)** includes the 3 unsettled gap rows and the 14 ACs that are partly built.

## 5. Gap id → row id, all 67
The rule is identity with a prefix: map gap `X` becomes ledger row `G-X`, whose class follows the gap's table:
- LS → `loop`
- A* and FM → `ac`
- J → `journey`
- I → `integration`, tagged `[absent]` with mechanism `—`

Each gap row's state is below. `WAITS-FOUNDER` marks the map's 13 F-gated gaps (its §3.3: AC 6 + J 1 + I 4 + FM 2).
- **Loop-step gaps:** LS-1→G-LS-1 RED · LS-2→G-LS-2 RED · LS-3→G-LS-3 **AMBER** (unsettled)
- **AC-1 to AC-4:** A1-a→G-A1-a RED · A1-b→G-A1-b RED · A2-a→G-A2-a RED · A2-b→G-A2-b RED · A2-c→G-A2-c RED · A2-d→G-A2-d **AMBER**
  (unsettled) · A3→G-A3 RED · A4-a→G-A4-a RED · A4-b→G-A4-b RED · A4-c→G-A4-c RED · A4-d→G-A4-d RED
- **AC-6 to AC-9:** A6-a→G-A6-a **AMBER** (unsettled) · A6-b→G-A6-b RED · A6-c→G-A6-c WAITS-FOUNDER · A7-a→G-A7-a RED · A7-b→G-A7-b RED ·
  A7-c→G-A7-c RED · A7-d→G-A7-d WAITS-FOUNDER · A8-a→G-A8-a RED · A8-b→G-A8-b RED · A9-a→G-A9-a RED · A9-b→G-A9-b RED · A9-c→G-A9-c RED
- **AC-10 to AC-13:** A10-a→G-A10-a RED · A10-b→G-A10-b RED · A10-c→G-A10-c RED · A10-d→G-A10-d RED · A11-a→G-A11-a RED ·
  A11-b→G-A11-b RED · A12-a→G-A12-a RED · A12-b→G-A12-b RED · A13-a→G-A13-a WAITS-FOUNDER · A13-b→G-A13-b RED · A13-c→G-A13-c RED ·
  A13-d→G-A13-d RED · A13-e→G-A13-e RED
- **AC-14 to AC-16:** A14-a→G-A14-a RED · A14-b→G-A14-b WAITS-FOUNDER · A14-c→G-A14-c RED · A15-a→G-A15-a RED · A15-b→G-A15-b RED (in
  flight, maker 4523; not on `main`) · A15-c→G-A15-c RED · A15-d→G-A15-d RED · A15-e→G-A15-e WAITS-FOUNDER · A15-f→G-A15-f RED ·
  A16-a→G-A16-a RED · A16-b→G-A16-b WAITS-FOUNDER · A16-c→G-A16-c RED · A16-d→G-A16-d RED
- **Journey gaps:** J1-b→G-J1-b WAITS-FOUNDER · J4-a→G-J4-a RED · J4-b→G-J4-b RED · J4-c→G-J4-c RED · J5-c→G-J5-c RED
- **Integration gaps:** I-1g→G-I-1g WAITS-FOUNDER · I-2g→G-I-2g RED · I-3g→G-I-3g WAITS-FOUNDER · I-4g→G-I-4g RED · I-6g→G-I-6g
  WAITS-FOUNDER · I-7g→G-I-7g WAITS-FOUNDER
- **Floor-measurement gaps:** FM-1→G-FM-1 WAITS-FOUNDER · FM-2→G-FM-2 WAITS-FOUNDER · FM-3→G-FM-3 RED · FM-4→G-FM-4 RED

Totals over the 67: RED 51 · WAITS-FOUNDER 13 · AMBER 3, from `parse()` with the ids filtered on `G-`. Every gap is at least one
non-GREEN row. G-A2-a (G-1 + D10) has a SAFE door and a NO bypass door, but it is not on `main`, so it is RED; the vocabulary
counts "not landed" as not built.

**The rest of the map, also in rows.**
- **The loop** (§2.1): S1–S8 and S7b become L-S1 … L-S8 and L-S7b. There are two split rows:
  - L-S4.close: the close stand-in, AMBER.
  - L-S5.verify: attestation built, ride-back missing, AMBER.
- **The ACs** (§2.2): AC-1 … AC-16.
- **The journeys** (§2.3): J-1 … J-5, plus 10 failure-path sub-rows.
  - The map pairs the five roles one-to-one with the five essential journeys (§1.3: member → J1 … verifier → J5), so there
    are five journey rows, not ten.
  - Interrupted sessions has two sub-rows, following the map's own split: J-1.interrupted for the member (RED) and
    J-2.interrupted for the operator (AMBER). That makes the nine failure paths ten rows.
- **The integrations** (§2.4): I-1 … I-13.
- **Scope beyond Phase 1** (§1.6): SC-P2.\* (9 rows), SC-P4.\* (2) and SC-P5.\* (2).
- **Ruling 113:**
  - SC-standing: Phase 1, RED, "G-A13-a's neighbour". Its `evidence` is empty, because `exchange/RULINGS_2026-09-25.md` is not
    on `main`.
  - SC-P5.multilingual: SCOPE-PHASE-5.
- **Map §1.5 items:** SC-P1.dependency-register and SC-P1.judge-charter, both AMBER and unsettled.
- **Phase 3:** the map lists no software rows for Phase 3, so I added none.

## 6. Every rule the test applies
The test is `packages/spine/tests/test_capability_ledger.py`. Its `check(text, tree)` returns refusals of the form `"<row id>: <reason>"`.
- **Rule 1, the table.**
  - Exactly one line equals the fixed header `| id | class | capability | mechanism | witness | floor | evidence | state |`, and
    the next line is the eight-column `|---|` separator.
  - Any other line whose first non-blank character is `|` must lie inside that one contiguous block. Otherwise it is refused as
    "OUTSIDE the one table", which catches a second table or a row stranded after a gap.
  - A row must split into exactly 8 cells on `|`. Otherwise it is refused; the parser never guesses.
- **Rule 2, the vocabulary.**
  - An id matches `^[A-Z][A-Za-z0-9]*(?:[.\-][A-Za-z0-9]+)*$` and is unique.
  - A class is one of `loop ac journey integration refusal scope`.
  - A capability is non-empty.
- **Rule 3, the mechanism.** It is `—`, or `;`-separated items, each one of:
  - `route:<VERB> <path>`: it must be in the app's served-route census. That is `_resolved()`, reused from
    `test_console_route_guard.py`, which resolves the included routers' `effective_candidates()`.
  - `organ:<name>`: it must be the first string argument of an `organ(...)` call inside `worker.beat`, read from `worker.py`'s
    syntax tree. That is the source the beat runs; it gives 10 organs.
  - `migration:<file>`: it must exist in `db/migrations/`.
  - `module::Name[.attr]`: `importlib.import_module` plus a chain of `getattr`. Any exception is the refusal.
  - Anything else is refused. An empty cell is refused too; the empty value is written `—`.
- **Rule 4, the witness.** It is `;`-separated `tests/<module>.py::[<Class>::]<test>`.
  - The module file must exist under `packages/spine/tests/`.
  - When a class is named, a module-level `ClassDef` of that name must exist, and it must contain a `def` or `async def` of that
    test name. With no class, the test must be a module-level def.
  - This is checked on the syntax tree, which is stricter than the brief's "source contains". Nothing is imported or collected.
- **Rule 5, the floor.** It is `UNMEASURED`, `n/a`, or `AC-n: <value> measured <YYYY-MM-DD> box=<name> record=<path>`, where:
  - the date must parse;
  - the record must start with `evidence/floors/`, contain no `..` and be a file;
  - on an `AC-n` row, the floor's AC must equal the row's own.
  - In addition, an `ac`-class row may never carry `n/a`.
- **Rule 6, the evidence.** It is empty, `unsettled: <non-empty reason>`, or `;`-separated repository paths. Each path must be
  relative, contain no `..` and exist, as a file or a directory, **on every row** and not only on GREEN rows.
- **Rule 7, the state.**
  - It is `GREEN`, `AMBER`, `RED`, `WAITS-FOUNDER`, `SCOPE-PHASE-n` with n from 2 to 5, or `SUPERSEDED→<id>`, where the id is
    another row of this ledger and `evidence` is non-empty.
  - An `unsettled:` row must be AMBER.
  - A GREEN row needs a non-empty witness, non-empty evidence that is not `unsettled:`, a mechanism other than `—`, and a floor
    other than `UNMEASURED`.
- **Rule 8, integration rows.** The capability begins with `[tag]`.
  - `[absent]` requires the mechanism `—`.
  - Any other tag requires at least one `module::symbol`, and the tag must appear as a whole word, case-insensitive, in that
    module's docstring or that symbol's docstring. That makes the tag the code's own word.
  - A tag of `qualified` or `real` is refused when those docstrings contain any of `simulator`, `fake`, `stub`, `seam`,
    `test-TSA`, `unconfigured` or `sandbox`.
- **Rule 9, the counts.** The first fenced block under `## Counts` must equal `counts_block(rows)` exactly. That is the row
  total, the rows per class for all six classes, and the rows per state (the four fixed states, every `SCOPE-PHASE-n` present,
  and `SUPERSEDED`).
- **Rule 10, completeness.** Every `AC-n` in `exchange/MERGED_FLOORS_PROPOSAL.md`'s `| **AC-n` rows must have a row with id
  `AC-n`. There are 16 today.
- **The self-check.**
  - The fixture has 5 rows and is checked against the real tree. It must return `[]`.
  - `LIES` holds 30 planted lies: at least one per rule, and per failure mode the brief named. Each must be refused with the
    reason fragment written beside it.
  - This runs as two test methods, beside the one that checks the real ledger.
- **The four ceilings**, as `ponytail:` comments:
  - (a) Whether a GREEN row's witness is in E\* or the carve-out is not machine-checked. The inventory is not in the tree.
    Upgrade: read its §3b once it lands.
  - (b) A deleted row shows only as counts drift. Upgrade: refuse an id that is present at the merge base and absent here.
  - (c) The integration rule is a docstring word match. Upgrade: a declared `INTEGRATION_CLASS` constant per adapter.
  - (d) There is no positive fixture for a measured floor until the first record exists.

## 7. What I could not settle from the map, and what I did instead
- **G-LS-3 (AMBER, unsettled).** The map does not settle whether §5.5 step 2 is Phase-1 scope (map §5 item 14).
- **G-A6-a (AMBER, unsettled). The map and the bytes differ here.**
  - The map says the grading law is "NOT BUILT".
  - At the same tip, `packages/spine/tests/corpus_harness.py::grade` refuses a zero-tolerance miss and any stratum under 90%.
    `test_corpus::TheGradingLaw` witnesses this: "AC-6's law is implemented and witnessed against synthetic results".
  - Whether this is the floor's law (Wilson intervals, confusion matrices) is not established.
  - AC-6's mechanism is that function. It lives in the tests package, but it is importable, and it is the only grader in the tree.
- **G-A2-d (AMBER, unsettled). The map and the bytes differ here too.**
  - The map, quoting `dispatch.py:36-39`, says the policy floors in the epoch are "NEITHER BUILT".
  - `packages/spine/tests/test_policy_floors.py` exists. It witnesses E5.3's four floors failing closed as a set.
  - I cannot tell whether that is AC-2's lock-3 policy floor.
- **R-S7b.store (AMBER, unsettled).** The I1/I5 terminal CHECKs at the store wait on "a migration with a ruling attached" (map
  §5 item 7). A test pins the store's current permissiveness. The engine's refusal is GREEN, as R-S7b.holds.
- **SC-P1.dependency-register and SC-P1.judge-charter (AMBER, unsettled).** Map §1.5 did not establish either: the register may
  exist under another name, and the charter is owed only before a judging feature.
- **The evidence paths.** The map and the inventory are not on `main` at `2a52b6a9`: `exchange/investigations/` does not exist.
  - The test refuses any evidence path that is not in the tree. So the ledger cites both only in its header, by the paths they
    land at (`exchange/investigations/capability-map-INV-4526.md` and `…/testing-inventory-INV-4507.md`).
  - Row evidence names door reports that ran the witness module green. For most rows that is door 4522's list of 58 modules at
    R-1's tip (`DOOR-4522.md:90-137`). The others are doors 4464, 4472, 4510, 4455, 4430 and 4454, and the August records
    redoor-d122, d124 and d127 for modules no 09-24 door ran.
  - Once the map lands, a later landing may add it to a row's evidence.
- **E\* membership for GREEN rows.** I checked it with `scratchpad/4528/kind.py`:
  - E\* is the 171 ids parsed mechanically from the inventory's §3b table.
  - The carve-outs are the inventory's §4b rules: module list M and the name regexes N, applied to each name.
  - I added the §4c F-list by hand, and the loop-ends test, which map 4526 classified E\*.
  - **All 62 GREEN rows have at least one E\* or carve-out witness.** One GREEN row, I-5, also lists an isolated witness beside
    its E\* one: `test_worker_seams`'s process entry. R-S1.handoff was split so that its wrong-state refusal, which has an
    isolated witness only, is its own AMBER row (R-S1.handoff-state).
  - The classifier is my reading of the inventory's rules. A door should re-derive it.
- **Integration tags.** I-6 is tagged `[charter]` and I-11 `[standalone]`: each is the word the module's own docstring uses
  ("THE CHARTER", "STANDALONE ON PURPOSE"). The map's words "UNQUALIFIED ADAPTER" are the investigator's classification, not
  the code's, so the rule cannot use them.
- **AC-7's mechanism.** The mechanism grammar has no form for a web file. AC-7 names `notify/templates.py::render_body` and
  `route:GET /n/{token}`. The automated axe layer (`web/src/a11y.test.tsx`) is named in the capability text only.
- **Doctrine §8.5** is not on this branch; the doctrine here ends at §8.3. I read §8.5 in
  `claude-continuation-20260923/exchange/TESTING_DOCTRINE.md` (lines 94-98, which rules 110 and 112). Nothing in it changes a
  row: E\* stands as §2 wrote it.
- **The map's "13" WAITS-FOUNDER rows** are the F-gated gaps counted in its §3.3. G-J1-b is F only conditionally. Ruling 102 makes
  "STOP across channels" his, so it is WAITS-FOUNDER. Rulings 111 and 113 of 09-25 do not act; they grant or schedule, so the 13
  still wait.

## 8. What the brief asked that I did not do, and why
- **`python3 -m pytest …`.** pytest is not installed on this machine (§2). I ran the same module under `unittest`, which is the
  repository's and the shard's runner.
- **The shard "the way statespec_shards.py builds it", with one departure.** The partition (6 wide, from CI's `SPINE_SHARDS: 6`)
  and the command shape are the runner's own; I called `discover()`, `partition()` and `check_complete()`. The departure is the
  worker id: I ran it under `SPINE_TEST_WORKER=4528`, so the container is mine (`spine-intake-test-pg-4528`), rather than the
  shard index 1. `spine-intake-test-pg-1` is the name a real sharded gate or another hand would use.
- **"Every row from the map".** The map's rows are all present, as §5 says. The refusal rows come from the inventory, not the
  map, as the design's §2.9 asks. I composed them by class, one per refusal class a capability makes (61 rows). This is not
  one row per E\* refusal test: the E\* set holds 106 refusal tests.

## 9. Revert
Nothing is landed, so nothing on `main` needs reverting. If the branch lands as it stands, the revert is
`git revert --no-edit c797b721 29bf1f8e 2dd023a3`, which touches only the two new files. To retire the unlanded branch, the
orchestrator's act is `git push origin --delete claude/m2-capability-ledger-4528`. I did not run it.

## 10. The end state
- **Branch pushed:** `claude/m2-capability-ledger-4528` at **`c797b72148363d1c4a4a3be06b4460de558d3027`**.
- **Container:** `spine-intake-test-pg-4528` existed after the shard (count 1). I removed it with `docker rm -f -v spine-intake-test-pg-4528`, and `docker ps -a | grep -c 4528` then gave 0. I touched no other container.
- **Worktree:** it is left in place for the door, at `~/Work/.libration-platform-worktrees/m2-4528`; it is clean at `c797b721`.
- **Scratch:** under `…/scratchpad/4528/`. It holds `where.py` and `kind.py` (my classifiers), `sabotage_4528.py`,
  `run_shard_4528.py`, `shard1.log` and `counts.txt`.
- **Cost:** this worker only, with no agents spawned. The harness's remaining-token counter read 15,000,000 at the start and 14,549,872 after the last run: about 0.45M tokens. Two test runs took real time: the shard, 468.8 s wall, and the module runs, under 2 s each.

## 11 · The cure (door 4533)

*Written 2026-09-24, 21:49 UTC (03:19 IST on 09-25). I built on my own branch, as new commits only: nothing was amended or
force-pushed, and I spawned no agents. I read door 4533's report whole
(`…/scratchpad/doors/m2-capability-ledger-DOOR-4533.md`, 246 lines), and doctrine §8.7 in the continuation worktree. During the
cure the harness announced a new primary directory, `…/m1-4527`. That is another worker's worktree, and I did not touch it. All
my work stayed in `…/m2-4528`, by absolute path.*

### 11.1 The branch after the cure
- **Base.** `origin/main` is still `2a52b6a9`: I fetched at 21:48 UTC.
- **New commits, in order:**
  1. `56760fa6`: the new lies, red first.
  2. `d6b249e3`: the new rules. The self-check turns green; the real ledger is red.
  3. `aa531db4`: the ledger cured. Everything is green.
  4. `245b27a6`: the lie for rule 12's fail-closed arm.
- **Pushed:** `c797b721..245b27a6`. `git ls-remote` gives **`245b27a6d4aef7d7446b3047d9c3e63c12ec8ded`**.
- **Files, at `245b27a6`:**

  | file | lines | bytes | sha256 (16 hex) |
  |---|---|---|---|
  | `exchange/CAPABILITY_LEDGER.md` | 316 | 77,899 | `f9448807652e3d68` |
  | `packages/spine/tests/test_capability_ledger.py` | 726 | 36,143 | `dab8cb5c2375635d` |

  `git diff --stat origin/main..HEAD` gives `2 files changed, 1042 insertions(+)`. Over the cure alone,
  `git diff --stat c797b721..HEAD` gives `2 files changed, 294 insertions(+), 46 deletions(-)`.

### 11.2 Red first, pasted
- **Commit `56760fa6`: the lies without their rules.** I ran `python3 -m unittest packages.spine.tests.test_capability_ledger`.
  Its log is `scratchpad/4528/cure-red-A.log`. Thirteen lies were not refused:
  - `an evidence path that does not exist: not refused`. The refusal's wording changed to "not a tracked file".
  - `X10 a floors file that yields no AC: not refused`
  - `X12a an absolute evidence path: not refused`
  - `X12b an evidence path climbing out: not refused`
  - `OWN-4 GREEN evidence given as a bare directory: not refused`
  - `evidence behind a wall: not refused`
  - `GREEN evidence with no run of its witness: not refused`
  - `GREEN resting only on a witness a door could not verify: not refused`
  - `RED over a mechanism the tree has: not refused`
  - `OWN-1 an unbuilt ac gap moved RED to AMBER: not refused`
  - `OWN-8 an unbuilt loop gap moved RED to AMBER: not refused`
  - `OWN-5 WAITS-FOUNDER on a gap that is not F-gated: not refused`
  - `OWN-6 a Phase-1 row moved to a later phase: not refused`

  The run ended `Ran 3 tests in 0.277s` / `FAILED (failures=13)`, exit 1. The honest fixture stayed clean. The X-lies for rules
  that already existed (X1–X9, X11, X13–X16) were refused already. They are the A2 cure, and their red-first proof is the
  sabotage table in §11.3.
- **Commit `d6b249e3`: the rules against the uncured ledger.** The run ended `Ran 3 tests in 0.367s` / `FAILED (failures=1)`.
  Both self-checks were green; only `test_the_LEDGER_tells_the_truth` was red. Its nine refusals
  (`scratchpad/4528/cure-red-B-refusals.txt`):
  - `L-S1: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (ubuntu-latest)`.
    L-S3, L-S4, I-5, R-S8.tamper, R-S8.truncation and R-S8.egress were refused with the same words.
  - `R-S7.token: GREEN evidence shows no green run of test_notify_token (a line naming it beside OK, Ran N tests, rc=0 or all OK)`
  - `R-S8.immutable: GREEN evidence shows no green run of test_schema_immutability (…)`
- **Commit `aa531db4`, the ledger cured, and `245b27a6`:**
  - `python3 -m unittest packages.spine.tests.test_capability_ledger` gives `Ran 3 tests in 0.329s` / `OK`.
  - With the suite guard, `SPINE_TEST_WORKER=4528 python3 -m unittest packages.spine.tests.test_capability_ledger
    packages.spine.tests.test_suite_integrity` gives `Ran 9 tests in 28.368s` / `OK`. Afterwards,
    `docker ps -a | grep -c 4528` gives `0`.
  - `python3 evals/check_landing.py --base origin/main --head HEAD` gives `check_landing: base origin/main head HEAD 7 commit(s)
    2 path(s)` … `trailers: ✓ 7 commit(s)` … `person-data: ✓ clean over 1042 added line(s) in 2 file(s)` …
    `check_landing: ✓ all five checks clean`, with exit 0 read through `pipestatus[1]`.
  - I regenerated the counts from the module's own `__main__`. `diff <(python3 -m packages.spine.tests.test_capability_ledger)
    <(the fenced block)` printed nothing: "counts block == module output".

### 11.3 The teeth: 35 sabotages, in memory
I ran `scratchpad/4528/sabotage_cure_4528.py`; its log is `sabotage_cure.log`. Each sabotage is exec'd in memory, never written,
and then the module's own three `TestCase` methods run. The control gave `control: ran 3, failed []`. **All 35 go RED.**
- **The maker's s1–s10:** each fails the planted-lie test. s3 also fails the honest fixture and the real ledger.
- **Door 4533's X1–X16:** each fails.
  - X1–X9 and X11–X16 fail the planted-lie test.
  - X10 (the floors regex rots) fails `test_the_LEDGER_tells_the_truth`. Rule 10 now fails closed on an empty set.
- **The cure's own N1–N9:** each fails. They are AMBER-unbuilt, RED-over-mechanism, WAITS-FOUNDER, PHASE_ONE, walls,
  green-run, hedge, empty-floors and empty-tracked-tree.
  - N9 was GREEN, and so survived, until `245b27a6` planted its lie, "a tree git cannot list". After that commit it is RED.

### 11.4 Each block and advisory: its new state
- **B1: CURED.**
  - R-S7.token now cites `evals/records/redoor-d122-2026-08-24.md`. Line `:86` is the green run that names `test_notify_token`,
    and both witness defs predate it, as door 4533 checked.
  - The sweep is now a tooth, rule 13, the door's own run-marker scan. A GREEN row's evidence must name each witness module
    beside `OK`, `Ran N tests`, `rc=0` or `all OK`, with no `FAIL`.
  - That sweep turned **R-S8.immutable AMBER**. Its one record, redoor-d124 `:67`, runs "the three modules" without naming them,
    and `git grep` over the tracked records finds no green run that names `test_schema_immutability`. The reason is in the
    capability text.
- **B2: CURED.**
  - The header no longer admits tests "where the 4526 map classified" them. E\* is now "the inventory's 171 plus the tests
    admitted by a dated append to `exchange/TESTING_DOCTRINE.md` §8". §8.7 admits the loop-ends test, which makes E\* 172; the
    header notes that §8.7 lands with the seventh records landing.
  - The header says an isolated or hedged witness may be listed beside a counted one without counting. I-5's `test_worker_seams`
    witness is named as that case.
  - Under A7, L-S1, L-S3, L-S4 and I-5 are now AMBER in any case. See below.
- **A1: CURED.** Rule 11 makes each state earn its word:
  - **AMBER** needs a mechanism, or an `unsettled:` reason. This gives **RED over AMBER** for an unbuilt `ac` row with an
    UNMEASURED floor, and the precedence is stated in the vocabulary.
  - **RED** refuses a mechanism the tree has, unless the capability says in flight, not on `main`, or unlanded.
  - **WAITS-FOUNDER** is allowed only for the pinned thirteen, `WAITS_FOUNDER`.
  - **SCOPE-PHASE-n** is refused on a row in `PHASE_ONE`. That set pins SC-standing, by ruling 113.
  - OWN-1, OWN-5, OWN-6 and OWN-8 are planted in the fixture and refused (§11.2). They were also planted in the **real** ledger,
    with the counts regenerated (`scratchpad/4528/plant_real_4528.py`, log `plant_real.log`):
    - OWN-1: `G-A9-a: AMBER with no mechanism and no unsettled: reason — an unbuilt row is RED (RED over AMBER)`
    - OWN-5: `G-A9-a: WAITS-FOUNDER is not one of the map's thirteen F-gated gaps (WAITS_FOUNDER)`
    - OWN-6: `SC-standing: SCOPE-PHASE-2: this row is Phase 1 by ruling 113 of 2026-09-25`
    - OWN-8: `G-LS-1: AMBER with no mechanism … (RED over AMBER)`
    - The control on the real ledger gave `[]`.
- **A2: CURED.**
  - `LIES` now holds one lie per sub-rule: X1–X16, fixture-adapted, 17 entries, because X12 is split into absolute and `..`.
    It also holds lies for every new rule, plus the empty-tree subTest.
  - Rule 10 fails closed: `check()` refuses "the floors file yields no AC-n row" when the required set is empty. Today
    `Tree.acs` is 16.
- **A5: CURED.** The law line quotes design §0's functional-completion sentence verbatim. It names the open scope question, map
  §5 item 26, with ruling 113 pointing to Phase 1 first, and says the ledger does not decide it. Readiness is quoted as §0's full
  set.
- **A7: CURED, and applied uniformly.**
  - `HEDGED` pins the witnesses that drive the path doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x: the loop-ends
    test, `test_third_party_verifier`, `test_proof_verify`, `test_tsa_charter` and `test_worker_seams`.
  - Rule 14 refuses a GREEN row whose every witness is hedged.
  - As a result, **L-S1, L-S3, L-S4, I-5, R-S8.tamper, R-S8.truncation and R-S8.egress are AMBER**, each with the reason in its
    capability text. L-S8 and I-11 were AMBER already.
  - **L-S5 stays GREEN** on `test_console_dispatch`'s two E\* witnesses. Its capability was trimmed to what those two witness:
    assignment, acknowledgement, reassignment and the ack clock. The stale clocks now belong to J-2.unavailable, and
    `organ:stale` left its mechanism.
  - The planted lies are refused on the real ledger: "L-S1 back to GREEN" and "R-S8.tamper back to GREEN" each give the hedge
    refusal.
- **A8: CURED in the header.** The header states the rule for door evidence: a door shows the module green at the door's tree,
  the oracle re-runs every witness on every landing, and the static check shows the `def` on this tree. It gives each cited
  door's tree, with 4522's `64b004d7` marked as not an ancestor of `main`, and says the August records pin no tree.
- **A10: CURED.** Rule 12 applies to evidence and floor records:
  - existence is checked by `git ls-files -z`, the tracked tree, and not by `Path.exists()`, so a bare directory is refused (OWN-4);
  - any path behind `tools/session.py`'s `NEVER_OPEN`/`NEVER_OPEN_SUBSTR` walls is refused, using `check_landing`'s own
    matching rule;
  - an empty `ls-files` fails closed.

  This adds one subprocess (`git`) to the module, and the header comment says so.
- **A4: as disclosed.** The header now says the map and the inventory land "with the seventh records landing of 2026-09-25".
- **A6: acted on where the record settles it.**
  - **R-S7b.store → RED.** Nothing of it is built. Ruling 100 puts migrations' CHECKs on the hand's side, so a presumed ruling
    may supersede the row.
  - **SC-P1.dependency-register → RED.** It cites `3_Engineering.md:2156`, "⚠ Stub — first entry at the first pinned
    dependency", and `GROUNDWORK.md:400`.
  - **G-A6-a → AMBER as "partly built".** `grade()` computes a Wilson interval per stratum plus the other legs, but no confusion
    matrix. The map's "NOT BUILT" is contradicted by the bytes. It is no longer `unsettled:`.
  - **G-LS-3, G-A2-d and SC-P1.judge-charter** stay AMBER with their `unsettled:` reasons, which the door judged honest.
- **A3: not changed, because the neighbouring guard covers it (by reading; I did not drive it).**
  `test_suite_integrity::…test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL` refuses a `@unittest.skip` anywhere in the suite, and
  `…test_every_DEFINED_test_is_actually_COLLECTED` refuses a defined `def test_*` that the loader never collects. The latter is
  the module-level case. Both guards ride the same shard.
- **A9: not changed.** Shard 1 of the new partition ran green before the cure (§2). The cure keeps the module's name, so the
  partition is unchanged. I did not re-run shard 1 after the cure. Instead I ran the changed module and its collection guard,
  `test_suite_integrity` (§11.2). The other five shards meet their new composition first in the landing's CI.
- **A11: unchanged, by design.** Ceilings (a) and (b) stand as disclosed. Planted in the real ledger, OWN-2 (R-S2.pin to GREEN)
  and OWN-3 (a row deleted, counts regenerated) are still not refused (`plant_real.log`). Two new ceilings are named in the
  module:
  - (e) `HEDGED` is kept by hand;
  - (f) rule 13's marker proves a door's tree, not `main`.
- **A12: left for the hand.** Rulings 115–118 were given after this unit. For example, ruling 116 may move G-J1-b out of
  WAITS-FOUNDER. That is a later append, not this unit's to make.

### 11.5 Counts, from the module's own `__main__`, after the cure
```text
rows: 200
class loop: 14
class ac: 69
class journey: 20
class integration: 19
class refusal: 61
class scope: 17
state GREEN: 54
state AMBER: 58
state RED: 58
state WAITS-FOUNDER: 13
state SCOPE-PHASE-2: 12
state SCOPE-PHASE-4: 2
state SCOPE-PHASE-5: 3
state SUPERSEDED: 0
```
**The movement since v1**, which sums exactly:
- GREEN 62 → 54, losing 8: the seven hedged rows and R-S8.immutable.
- AMBER 52 → 58: +8 from those rows, then −2 when R-S7b.store and SC-P1.dependency-register went RED.
- RED 56 → 58: +2.

### 11.6 Slips, disclosed
- **A stray file in `/tmp`.** One verification command wrote a scratch file to `/tmp/x`: the module's counts output, 272 bytes.
  That breaks the rule to write only under my scratch directory. I removed it at once (`rm -f /tmp/x`; `ls` then gave "No such
  file"). If a file of that name already existed, belonging to someone else, this command overwrote it. I cannot establish
  whether one did.
- **The door's X-list, re-spelled.** The X-sabotages in §11.3 are the door's list, re-spelled against the cured source. X2, X12
  and the evidence arm were rewritten because the rule text moved. Their meaning is unchanged.

### 11.7 Revert, and the end state
- **Revert, if landed:** `git revert --no-edit 245b27a6 aa531db4 d6b249e3 56760fa6 c797b721 29bf1f8e 2dd023a3`. It touches only
  the two new files.
- **Containers:** none of mine. `docker ps -a | grep -c 4528` gives `0`.
- **The worktree** `…/m2-4528` is clean at `245b27a6`.
- **New scratch:** `sabotage_cure_4528.py`, `plant_real_4528.py`, `cure-red-A.log`, `cure-red-B.log`,
  `cure-red-B-refusals.txt`, `sabotage_cure.log` and `plant_real.log`.
- **Cost of the cure:** this worker only, with no agents spawned. The harness counter read 14,547,597 when the coordinator's
  message arrived and 14,438,017 before this section: about 0.11M tokens.
