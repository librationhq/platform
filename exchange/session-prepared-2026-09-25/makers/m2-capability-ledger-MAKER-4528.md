# MAKER 4528 — M-2: the capability ledger v1 and the test that keeps it honest

*Maker 4528, Opus 5.5. I built two files on `claude/m2-capability-ledger-4528`, in the worktree
`/Users/deepankerseth/Work/.libration-platform-worktrees/m2-4528`. I pushed that branch only. I landed nothing, opened no pull request
and spawned no agents. I opened no walled path: no `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`,
`*DOSSIER*`, `crucible/ANSWERS*`, `.env` or vault file. I touched no sealed file. The ledger names no person and carries no
email address or telephone number; `check_landing`'s person-data check is clean over the 794 added lines. Times are UTC.*

## 0. The tip and the branch
- **Fetched** at 20:18 UTC on 2026-09-24 (01:48 IST on 09-25): `origin/main` = `2a52b6a9ca79782c3c930cbc2278f7b4e81d6197`, as the brief
  said. I fetched again at 20:46 UTC and it had not moved (`git log 2a52b6a9..origin/main` printed nothing).
- **Worktree:** `git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree add -b claude/m2-capability-ledger-4528
  /Users/deepankerseth/Work/.libration-platform-worktrees/m2-4528 origin/main` → `HEAD is now at 2a52b6a9`.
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
  - `AssertionError: False is not true : /Users/deepankerseth/Work/.libration-platform-worktrees/m2-4528/exchange/CAPABILITY_LEDGER.md does not exist`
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
  794 added line(s) in 2 file(s)"). RERUN_PLACEHOLDER
- **The shard.** SHARD_PLACEHOLDER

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
- **Container:** CONTAINER_PLACEHOLDER
- **Worktree:** it is left in place for the door, at `/Users/deepankerseth/Work/.libration-platform-worktrees/m2-4528`; it is clean at `c797b721`.
- **Scratch:** under `…/scratchpad/4528/`. It holds `where.py` and `kind.py` (my classifiers), `sabotage_4528.py`,
  `run_shard_4528.py`, `shard1.log` and `counts.txt`.
- **Cost:** this worker only, with no agents spawned. TOKEN_PLACEHOLDER
