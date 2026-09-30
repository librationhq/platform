*Saved by the orchestrator from door 4742 (re-check of OR-1 v2 and CP-1 errata)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4742: re-check of Plan A v2 (OR-1 and OR-1i) and Plan B Errata 1 (CP-1)

**Verdicts.** Plan A v2 is REFUSED on one blocking finding, B1. Plan B Errata 1 is SAFE. The full report follows.

## Basis
- **Who I am.** I am the same plan door, Claude Opus 5.5, run at my definition's extra-high effort. The founder asked for high, and I note it as the brief requires. I made neither the re-cut nor the errata, nor any of investigator 4734's probes, and I spawned no agent.
- **What I judged.** `PLAN-A-V2-AND-PLAN-B-ERRATA-1.md` in C: 538 lines, sha256 `2ea9a1611d2ed5f4…`, tracked and clean at C `83721028`. I judged it against `origin/main` `aec4670ba83f7613a85f83a33628e2034ffa5c3e` in my own detached worktree `<S>/4742/wt`, re-created for this round and now removed.
  - `git status --porcelain` was empty at removal.
  - `evals/run_evals.py` hashed `adb83571…`, `evals/statespec_shards.py` hashed `581bd90c…` (both equal their manifest lines), and `test_suite_integrity.py` hashed `126a6ebe…`, before and after my runs.
- **The decisions I judged it under,** as the hand took them:
  - D-A1 to D-A9 on their first recommendations. That includes the subprocess copies (D-A8) and OR-1i landed now in `test_suite_integrity.py` (D-A9).
  - CP-1's errata as written, with the language leg untouched.
- **What I read whole:** the re-cut document. I listed 4734's `probe2/` but used none of it. Every figure below comes from my own probes.
- **What I ran.** Everything is under `<S>/4742/probe3/`, on fictional modules in `mods/`: I wrote 16 of 4734's shapes independently, plus four new shapes. The walls held throughout:
  - no container this round, and no network;
  - no sealed byte written; every mutation was a copy in a temporary directory;
  - the sealed shard runner was executed unedited, and only on scratch roots (`SPINE_TESTS_ROOT` set, so `REAL_SUITE` is False; `SPINE_SHARD_LOCK` pointed into each root).

  | probe | what it measured | result |
  |---|---|---|
  | `drive3.py` | 19 shapes × 3 interpreters × alone/beside a passing module: raw exit, predicates P1/P2/P3 over `-v` output, and the verdict of a copy of the real oracle | 114 drives, 39.0 s |
  | `integrity3.py` | a copy of `test_suite_integrity.py` on a scratch root, 14 planted modules, on 3.14.3 and 3.12.14 | |
  | `shards3.py`, `shards3b.py` | the sealed shard runner on scratch roots, in three layouts | |
  | `or1i3.py` | my prototype of OR-1i | |
  | `proto_v2_door.py` | my prototype of the v2 drive design | 71 checks |
  | `p4.py` | a stricter wording of the cure | |

- **What I rest on without re-running.** My first report's run of the four wired rows at this same sha: 12, 42, 5 and 27 tests, all OK, with no skip or expected-failure words. The tip has not moved, and the re-cut's Table E agrees (13 + 14 = 27 for `pii-lint`).
- **Clock** (from `date`): 21:24:52 IST at the start and 21:36:37 IST at cleanup, Wed Sep 30 2026.
- **A slip, disclosed.** I piped `shards3b.py` through `tee` for reading. Nothing was gated on it, but its exit status went unread (§3.19). All four result lines printed.

## Charge 1: the plan's statements to the founder, against my measurement

**True, and reproduced independently:**
- **Table A:** every row, on 3.14.3, 3.12.14 and 3.9.6, alone and beside a passing module.
- **Table B:** every shape whose raw exit is 0 reads `✓ pass` and GREEN through the copy, on all three interpreters. A gutted or `load_tests`-empty module alone reads `✗ FAIL (exit 5)` on 3.14.3 and 3.12.14, and `✓ pass` on 3.9.6. Beside a passing module it reads GREEN on all three.
- **Table C,** on 3.14.3 and 3.12.14:

  | planted shape | outcome |
  |---|---|
  | decorator skip or decorator expected failure | refused by `test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL` |
  | `load_tests` returns an empty suite | refused by `test_every_DEFINED…COLLECTED` |
  | `SystemExit(0)` at import | ERROR in both import-driven methods |
  | runtime skips, run-time expected failure, gutted module, `os._exit` in a test | nothing refuses it |
  | `atexit` exit rewrite | the guard's process exits 0 over `FAILED (failures=1)` |
  | forged summary | the guard's process exits 0 with `OK`, `Ran 5` |

- **Table D:** `atexit` and the forged summary hide a failing test in their own shard in both views (4/2 and 7/5 tests counted). `SystemExit(0)` at import and `os._exit(0)` in a test read GREEN locally (2) and RED in CI (0).
- **§0.4's thirteen row shapes:** every one reads `✓ pass` and GREEN as stated.
- **P1/P2/P3 "closes" and "does not close" lists:** true as written.
- **§0.5:** true. The all-empty copy exits 1 `✗ ORACLE UNWIRED`; the in-place run exits 1 with both the drift line and `UNWIRED`.

**Not true, or understated:**

**(i) Shapes still missed.** Measured on all three interpreters:

| shape | what the module does | P1/P2/P3 | through the oracle copy | test_suite_integrity's process | own shard, with a red test (local / CI) |
|---|---|---|---|---|---|
| `n_waspatch` | `unittest.TestResult.wasSuccessful = lambda self: True` at import; a failing test | passes all three | `✓ pass`, GREEN | exit 0 over its own failure, prints `OK` | GREEN(4) / GREEN(2) |
| `n_runpatch` | replaces `unittest.TestCase.run` so nothing executes; unittest itself writes `… ok` | passes all three | `✓ pass`, GREEN | exit 0, prints `OK` | GREEN(4) / GREEN(2) |
| `n_atexit_ok` | an `atexit` handler writes `OK` over a FAILED run, then `os._exit(0)` | passes all three | `✓ pass`, GREEN | exit 0, prints `OK` | GREEN(4) / GREEN(2) |
| `n_sysexit_setupclass` | `SystemExit(0)` raised in `setUpClass`; no `Ran` line | P1 closes it (a variant of item 11) | `✓ pass`, GREEN | not planted | not driven |

- **Composed layout.** Here a red test sits in the guard's own shard and the shape sits in the other shard. `atexit` (9/7), forged (10/5), `n_waspatch` (9/7) and `n_atexit_ok` (9/7) all hide that red in both views. `n_runpatch` does not, because the guard imports it after the red test has already run.
- **So P3's stated ceilings are narrower than measured.** The plan names "a module that forges -v lines as well; a named module whose only test asserts nothing". `n_waspatch` and `n_atexit_ok` carry a real failing assertion and forge no `-v` line. `n_runpatch`'s test asserts but never runs.
- **A stricter wording, P4,** measured with `p4.py`: P3, plus no `… FAIL` or `… ERROR` result line and no `FAIL:` or `ERROR:` header.
  - It closes `n_waspatch` and `n_atexit_ok` on all three interpreters.
  - `n_runpatch` passes P1 through P4. No reading of the process's output closes it.
- **OR-1i as worded** refuses `n_atexit_ok` and `n_sysexit_setupclass`, but not `n_waspatch` or `n_runpatch`. Its drafted ceilings do not name them; they are not forged output.
- **The class, stated once so that no further shape can falsify it:** code running inside the row's own process can rewrite unittest's verdict, its run, its output or its exit. So no reading of that process's output or exit status is complete, and neither is any fixed list of names.

**(ii) One overstated reach.** §0.4 lists `SystemExit(0)` at import under "RED at the aggregate through `test_suite_integrity`". I measured it with the shape sharing a shard with a copy of the guard (`shards3b.py`):
- Local view: GREEN, 2 tests counted. The shard died at load and the guard never ran.
- CI view: RED, 0 tests.

At `aec4670b`, `test_console_notices` shares shard 4 with `test_suite_integrity` (measured with `partition()` in my first round). So for the `notice-invariants` row this shape reads GREEN at the local gate and RED only in CI. In the same layout, `load_tests`-empty and the decorator skip read RED in both views, as the plan says.

**(iii) A false count in drafted landing text.** OR-1's register entry says `OracleMetaSuite` has "(28 tests; one more with the pin)". By §1's own members it has 24 + 1 + 1 + 1 = 27 without the pin and 28 with it. The totals of 40 and 39 in §1 and §8 are right.

## Charge 2: the two claims that go beyond my first report
- **(a) Confirmed.** An `atexit` rewrite, or a forged summary, in any test module silences `test_suite_integrity`'s own process:
  - `atexit`: exit 0 over `FAILED (failures=1)`;
  - forged summary: exit 0 with `OK`, `Ran 5`;
  - on 3.14.3 and 3.12.14.

  With the shape in the other shard, a red test in the guard's shard reads GREEN locally and in its CI job: 9/7 for `atexit`, 10/5 for the forged summary. The class is wider than the plan says: `n_waspatch` and `n_atexit_ok` do the same.
- **(b) Confirmed.** Each hides a red test in its own shard, locally and in CI: `atexit` GREEN(4) / GREEN(2), forged GREEN(7) / GREEN(5).

## Charge 3: the subprocess drive design
My prototype (`proto_v2_door.py`) ran 71 checks with 0 failures: 64 drives in 12.0 s, 0.192 s per leg drive.

**The four legs on wired labels:**

| leg | exit | row line | mark |
|---|---|---|---|
| PASSES | 0 | `"  ✓ pass"` | present |
| ABSENT | 1 | the full `command not found — a missing gate is a FAILURE, not a skip: libration-no-such-command-9d3f1a` line | absent |
| NONZERO | 1 | `"  ✗ FAIL (exit 1)"` | present |
| FALSELY | 1 | `"  ✗ FAIL (exit 5)"` | present |

**The two waived labels.**
- With the waiver in force: exit 0, the `⊘` line printed, no row line, no mark.
- With the waiver withheld: exactly the wired outcomes.

**The empty-list mutation (W2).**
- The all-empty copy exits 1 with `✗ ORACLE UNWIRED` and five `• drift: ✓` lines.
- In place in a sandbox: the anchor `GATE_CHECK_WAIVERS: dict[str, str] = {` occurs once. The run exits 1 with `• drift: ✗ evals/run_evals.py diverged — edit the embedded block in 3_Engineering.md, then re-materialize` and `UNWIRED`.

**The aggregation drives.**
- clean sandbox: exit 0;
- `loop.sh` diverged: exit 1, `• drift: ✗ loop.sh diverged`;
- Card tampered: exit 1, `• card:  ✗ TAMPERED`;
- a gate stub exiting 1: exit 1.

**The eight sabotages (σ).** Every anchor occurs once, and every flip is as tabled:

| σ | what it breaks | drive | base → mutant |
|---|---|---|---|
| σA | nonzero exit treated as pass | NONZERO leg | 1 → 0 |
| σD | `and checks_ok` dropped | ABSENT leg | 1 → 0 |
| σB | the unwired guard disabled | all-empty | 1 → 0 |
| σC | waived and wired rows swapped | a PASSES leg | mark and row line both gone |
| σ-exit5 | exit 5 treated as pass | FALSELY leg | 1 → 0, `✓ pass` |
| σ-drift, σ-card, σ-gates | one term dropped from the verdict | the matching red sandbox | 1 → 0 |

**The disclosure pin.** All 13 of its drives read exit 0 and `✓ pass`.

**Safety of the drives.**
- **A real gate command:** not reachable as designed. Every row is a stub or a fictional module in the temporary directory; the recursion guard refuses anything else before a drive; the only in-place run (W2) has GATES and GATE_CHECKS empty.
- **A sealed byte:** not touched. Copies and sandboxes live only in `TemporaryDirectory`.
- **Two conditions the text must state** (see A2):
  - The aggregation drives must run the list-substituted copy with `cwd` set to the sandbox. An in-place run of the sandbox's unmodified oracle would execute the real GATES. The sandbox holds `statespec_shards.py`, and inside it `ROOT == REPO`, so it would try to take the real `/tmp` lock the outer gate holds.
  - Pin module names must not exist at the repository root, because the copy runs from `ROOT` and `-m unittest name` puts the working directory first on `sys.path`.

**Does the copy prove the real oracle's logic? Yes.**
- Every function in the copy is the sealed bytes. Only the four globals are re-assigned, before `def main() -> int:` (that anchor occurs once at `aec4670b`), and `main()` reads them when called.
- The copy's drift and Card guards read the real tree and pass, because the copy is not at a tree path. That is sound: the guards' subject is the tree file, which is untouched, and the aggregation drives prove the guards' refusals separately.

**Count and seconds.**
- By members: 12 existing tests (T0–T5, the extraction test, T7, T8, T8b, T8c, T9) + 24 legs + 1 empty-list + 1 aggregate + 1 σ method + 1 pin = 40, or 39 without the pin. §1 and §8 are right.
- 59 designed drives at about 0.19 s each is about 11 s, so the plan's "about 8–13 s" holds.

## Charge 4: OR-1i, the interim static guard
- **Reach.** My prototype, written from §7(4)'s own words, refuses 12 of the plan's 13 shapes when they are written in a named module. It misses the skip reached through a helper imported at top level, and it refuses the harmless `sys.exit` in a test body — both exactly as the plan states.
- **It lands green.**
  - It finds 0 in the five named modules and their direct `packages.spine.tests` helpers: `db_util`, and `sqltext`, which `test_understand.py:369` imports inside a function.
  - It finds 0 in `test_section22_seal.py`.
  - The scan took 0.090 s.
  - It also finds 0 under the wider string rule and under the candidate rule below.
- **Trivial evasions.** The computed name `getattr(unittest, "Skip"+"Test")` passes, and a helper one level deeper passes; both are named. Two that pass and are **not** named:
  - an aliased import, `from unittest import SkipTest as S`;
  - an in-process monkeypatch of unittest (`n_waspatch`, `n_runpatch`).

  A candidate rule closes the monkeypatch: refuse any assignment, or `setattr`, whose target is rooted at `unittest`. Measured, it refuses both shapes and finds nothing in the five modules or their helpers.
- **The home.** `test_suite_integrity.py` is lawful under rulings 64 and 89:
  - it is not in `tools/stranger_sources.json` and not in `tools/session.py`'s SEALED (`git grep`: no match);
  - it is not among the sealed fifteen, and no register entry names it;
  - it is in shard 4.

  Its process imports every module, so the class in Charge 1 (i)–(ii) silences it too. The drafted ceiling "shard-level masking by modules outside the named set" covers that.
- **Over-refusal.** Nothing today. The ceilings name only `sys.exit` in a body. They should also name `self.assertRaises(SystemExit)` around a product CLI, and any variable or attribute called `skip`, `exit` or `quit`.

## Charge 5: F-A1 as it would reach the founder
- **The alternatives are real ones,** and fairly stated, except P3's ceilings (Charge 1 (i)) and OR-1i's (Charge 4).
- **Nothing of his is resolved.** (1) and (2) stay his. (3) is not recommended. (4) is the hand's lawful addition under ruling 64: it touches no sealed byte and forecloses nothing.
- **The recommendation is supported** — his cure with P3's requirements, and OR-1i meanwhile — as the strongest measured option. It must reach him with three additions:
  - the class ceiling: nothing that reads output closes in-process subversion;
  - P4 as a measured, stricter wording;
  - the candidate rooted-assignment rule for OR-1i.

## Charge 6: CP-1's Errata 1
- **The correction to my report: confirmed.** `"u8.over_inclusive"` sits at `corpus_harness.py:287` in ZERO_TOLERANCE, and `:286` is `u7.invalid_or_abstain`. My `:290` was wrong.
- **E1:** `STEPS` holds u1…u8, 8 steps, so 3 + 8 = 11 axes. The constant as written is valid, and keying abstention by step is sound.
- **E2: the proof holds by reading `disagreements`.**
  - A declared step present in the claims must be `Abstained` (`:2161-2165`).
  - An undeclared authored step present must not be `Abstained` (`:2254-2258`).
  - The route is compared directly (`:2150`).
  - TRV-1 uses the same call with `is not` (`:2216-2221`).
  - For emergency, the field loop compares `got != want` (`:2283`). A missing or abstained U1 is already a finding.

  With E2's two exclusions, `disagreements == []` implies every pair agrees. The loss is named.
- **E3:** `person_implicating(None, None)` returns `None` (measured). Reading only through `.get` makes the new function total over the runner's error shape. W4's σ (indexing `out["claims"]["u1"]`) raises `KeyError` on `{}`, so it reddens W4. CP-1b's line spells none of the five markers.
- **E4:** the two readers at `test_corpus.py:2877-2891` and `:3036-3042` are unaffected. `test_corpus` holds 53 tests today (loader count, measured), so 56 after.
- **E5 and E6:** true.

## Charge 7: can a maker build from these documents asking nothing?
- **Plan B:** yes.
- **Plan A:** not yet. Nine points must be answered first; they are listed in A2 below.

## What a person sees
- Neither unit touches a person surface.
- The maintainer sees failures in the failing shard's tail.
- The founder sees F-A1. It must reach him with the class ceiling and the measured shapes of Charge 1.

## BLOCKING
**B1. Plan A v2 still tells the founder a narrower hole than measured, overstates one reach of the aggregate, and drafts a false count for the register.** I measured with `drive3.out`, `integrity3.out`, `shards3.py`, `shards3b.py` and `p4.out`, on 3.14.3, 3.12.14 and 3.9.6 unless marked. Three shapes read `✓ pass` and GREEN through the real oracle's bytes and pass every wording P1, P2 and P3: `n_waspatch`, `n_runpatch` and `n_atexit_ok`. Each also turns `test_suite_integrity`'s own process to exit 0, on 3.14.3 and 3.12.14. Each hides a red test in its own shard, locally and in CI. `n_waspatch` and `n_atexit_ok` also hide a red in the guard's shard from another shard. So P3's stated ceilings ("forges -v lines", "a test that asserts nothing") are narrower than measured. OR-1i as worded misses two of the three, and its drafted ceilings do not name them. §0.4 lists `SystemExit(0)` at import as "RED at the aggregate through `test_suite_integrity`", but that is false for the local view when the module shares the guard's shard, and `test_console_notices` does (GREEN(2) locally, RED(0) in CI). The OR-1 register entry says "28 tests; one more with the pin" where §1's members give 27 without the pin and 28 with it. The cure is text only; the OR-1 build and its 40 tests are unchanged:
1. Add the measured shapes to §0.4 and correct the `SystemExit(0)`-at-import cell for shard 4.
2. State the class once, in §0.4, in F-A1, in P3's ceilings, in (3)'s and in OR-1i's: code inside the row's own process can rewrite unittest's verdict, run, output or exit, so no output reading and no fixed list of names is complete. A class statement ends this line of refusal, because no further shape can falsify it.
3. Offer P4 as a measured, stricter wording beside P3.
4. Fix the register count.

Then a door re-checks the text.

## Advisory
- **A1. Two additions to OR-1i, both measured to land green.**
  - Refuse any assignment or `setattr` rooted at `unittest`. It closes `n_waspatch` and `n_runpatch` in named modules.
  - Check `ImportFrom` alias names against the list. It closes `from unittest import SkipTest as S`.
  - Name in the ceilings the over-refusal of `assertRaises(SystemExit)` and of names `skip`, `exit` and `quit`.
- **A2. Charge 7's ambiguities, each a sentence for the maker.**
  1. The aggregation drives run the list-substituted copy with `cwd` set to the sandbox, never the oracle in place.
  2. The recursion guard for pin drives must be defined over module names (bare names that are files the test wrote in the temporary directory), not over "paths".
  3. Pin module names must not exist at the repository root, and the drives must assert that.
  4. OR-1i's string rule: §7(4) says "equal to one of those attribute names" and the register says "naming a skip or expected-failure attribute". Pick one; both land green today.
  5. State whether OR-1i's "direct import" includes a function-level import (`test_understand.py:369`).
  6. Decide whether OR-1i scans `test_section22_seal.py`.
  7. Specify OR-1i's can-it-fail control: which shapes it plants, and the scan's interface (source text in, findings out).
  8. Fix the register count (B1).
  9. On whether the pin carries the three new shapes: its docstring should say it pins its listed members only.
- **A3. Plan B, two nits.** W2's "the other axes are []" now means ten axes. The E1 constant's comment should name "routing only" beside the route axis, as E6 does.

## Could not verify
- The whole oracle with a module planted in the real tree. Like the plan, I composed it from driven layers.
- CI's Ubuntu 3.12 build. I measured 3.12.14 on macOS.
- The seconds for OR-1 and OR-1i as modules, locally or in CI.
- The wired rows this round. They were not re-run; I rely on my first report's run at the same sha.
- Whether 4734's own probes reproduce its tables. I reproduced them independently and did not run theirs.
- The walled founder-lane text (not opened).

## Closure
- **Worktree:** removed; `worktree list | grep -c 4742` returns 0.
- **Container:** none started this round; `docker ps -a | grep -c 4742` returns 0.
- **Lock:** `/tmp/spine-shard-gate.lock` is dated 17:57:19 IST, before this round. No run of mine takes it: `REAL_SUITE` was False and `SPINE_SHARD_LOCK` pointed into each scratch root.
- **Written:** only under `<S>/4742/probe3/`.
- **Refusals and slips:** the harness refused nothing. The one slip, the `tee`, is disclosed in Basis.

PLAN A: REFUSED
PLAN B: SAFE
REFUSED
