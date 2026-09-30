*Landed copy: 5 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# Independent BYPASS door 4644 — readability allowance retirement

**SAFE for the exact diff at 5a89646ff84b87e5ad5d6ceeb3e0c9065e4d9fe0 against 6fffab7bac34c1d6e6ca00048e830e6dafb66699.** This is an independent, bounded check of the existing readability assertion using ordinary pure inputs. No source edit, scope ruling, capability admission, or final landing sign-off is made here.

Reviewer: maker_4644, GPT-6 Astra high, no nested agents. I built neither the member outage source nor this allowance change. My separate preflight source remained frozen throughout this review. PR-33 and the assigned brief authorize this distinct bypass door; they do not authorize weakening an instrument. Read in full: the assigned bypass brief, makers/readability-allowance-MAKER-HAND.md, doors/readability-allowance-DOOR-4650.md, and the complete changed test module. Read the Card/pins and only named PR-33 in PRESUMED_RULINGS.md. No prohibited source was followed from historical comments.

## Source identity and scope

Read-only checkout: `~/.codex/worktrees/tripwire-anchor/Libration AI Platform`.

- HEAD: `5a89646ff84b87e5ad5d6ceeb3e0c9065e4d9fe0`.
- Base: `6fffab7bac34c1d6e6ca00048e830e6dafb66699`.
- Pre-outage corpus: `83e253b9639458a3969fd82fbaa14ed4f802ccf3`.
- Initial and final status: clean; HEAD unchanged. No switch or source mutation.
- Diff numstat: `5 1 packages/spine/tests/test_readability_floor.py`.
- `git diff --check BASE HEAD`: exit 0, no output.

Observed pins:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

The sole executable change is `DOCKETED_UNDER_FLOOR = {"member": 2}` becoming `{}`. The other four added lines date and explain the changed corpus count. The full old and current ASTs are equal after normalizing only that assignment value. There is exactly one such assignment in each AST. This is stronger than comparing selected helpers: no assertion, extractor, threshold, test method, function, import, or other executable statement changes. Comments are separately reviewed by the diff.

The unchanged values are FK floor 8.0, short sentence word limit 20, and short sentence percentage 95.0. The actual per-surface method treats 20 words as short and uses a greater-than-or-equal percentage boundary. When a surface clears the floor, its allowance must be zero; below the floor, its long-unit count must equal the recorded allowance. Removing the member allowance therefore removes an exception; the current corpus cannot keep the former exception without failing.

## Independent corpus measurement

The scratch runner materializes the exact tracked non-test/non-spec TSX files from each named Git revision into owned temporary directories. Each corpus has 14 source files. It invokes the real module's `_surface_sentences` with only its `WEB` input root rebound. No extraction helper or assertion is replaced. Counter comparison retains duplicate-unit multiplicity.

| Corpus | Member units | Member over 20 words | Member short fraction | Console units | Console over 20 words | Console short fraction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pre-outage 83e253b | 39 | 2 | 37/39 = 94.87179487179488% | 82 | 1 | 98.78048780487805% |
| Base 6fffab7 | 40 | 2 | 38/40 = 95.0% | 82 | 1 | 98.78048780487805% |
| Reviewed 5a89646 | 40 | 2 | 38/40 = 95.0% | 82 | 1 | 98.78048780487805% |

The one added extracted unit is `ReportPage.tsx`: **“If someone may be in danger”**, six words. No unit is removed. Base and reviewed corpora are identical. Thus the threshold crossing comes from adding one short heading, not shortening either long sentence. Calling this denominator movement must retain the matching increase in short units: 37/39 becomes 38/40. It is not proof that the old long prose was repaired.

Both old long member units remain byte-identical:

- 32 words: “Campus is getting an unusual number of reports right now, so yours is queued rather than opened yet — it is saved, it is not lost, and it will be picked up.”
- 22 words: “campus is receiving an unusual number of reports right now, so it has not been opened yet and has no reference number.”

The unchanged console long unit is 25 words: “Not a queued report — this is a staged event the record could not fold, so there is nothing here to put back through intake.”

The heading is counted under the existing source extractor, including its rule that a multiword heading can be a unit without sentence-ending punctuation. This correction did not add the heading or change extraction. These facts support the narrow allowance retirement, not a general prose-quality claim or an inference about intent to pad metrics.

## Actual assertion probes

The runner executes the exact current/prior test-module source bytes, read from the specified Git revisions, using Python compilation. It does not reproduce the assertion in a second comparison. Temporary fixture roots supply ordinary JSX text. The prior module and current module have the full-AST equivalence described above apart from the allowance value.

| Input and module | Executed method instances | Observed outcome |
| --- | ---: | --- |
| Current full corpus, current empty allowance | 4 | All four existing module methods pass |
| Current full corpus, former module with member allowance 2 | 1 | Expected assertion failure: `2 != 0`, member now 95% of 40 units |
| Pre-outage full corpus, current empty allowance | 1 | Expected assertion failure: `2 != 0`, member 94.8718% of 39 units |
| 20 member units, one 21-word unit; current method | 1 | Pass at exactly 95% |
| 19 member units, one 21-word unit; current method | 1 | Expected assertion failure: `1 != 0`, 94.7368% |
| One 20-word member unit; current method | 1 | Pass: 20-word boundary is inclusive |
| One 21-word member unit; current method | 1 | Expected assertion failure: `1 != 0`, 0% short |

Totals: seven runner calls, ten unittest method instances: six pass and four deliberately fail with the expected assertions, zero errors. The scratch runner exits 0 because it verifies these expected outcomes. This must not be represented as ten green product tests. Its JSON `expected_failures` field is the harness's expected failure count, not unittest's `expectedFailure` decorator.

The tiny boundary specimens test only the actual per-surface percentage/word boundary through the actual extractor. They do not satisfy the full corpus visibility/vacuity checks and are not claimed to. The full current corpus separately passes all four actual tests, including visibility, pooled short percentage, pooled FK, and the per-surface assertion.

Raw prior-module traceback source excerpts have one display limitation: compilation uses the actual module path, whose on-disk text is the current revision. Python's displayed line excerpt can therefore be offset for the prior module after the four added comment lines. The bytecode is the exact prior Git source; the traceback method identity, assertion result and failure message come from that execution. No conclusion depends on that displayed line excerpt.

## Evidence and cleanup

Preserved scratch artifacts beside this report:

- `readability-allowance-BYPASS-4644-check.py`: complete independent runner.
- `readability-allowance-BYPASS-4644-measurements.json`: structured corpus units, complete test output, expected outcomes, old/new AST result, thresholds, source identity and cleanup result.
- `/private/tmp/readability-bypass-4644.log`: complete process output, also reproduced below.

Command: `PYTHONDONTWRITEBYTECODE=1 python3 <scratchpad>/doors/readability-allowance-BYPASS-4644-check.py > /private/tmp/readability-bypass-4644.log 2>&1`; exit 0. Only scratch output files were authored. The owned temporary corpus root `/private/tmp/readability-inputs-4644-h0fs56bn` was removed by its registered context-manager cleanup, and absence was verified. No database, server, provider, browser, install, external action, branch switch, source edit, or nested agent was used. There was no automatic approval rejection. Final source status and identity were checked again after the runner, with diff whitespace validation.

## Limits and disposition

No finding blocks this exact allowance retirement. It neither changes the ratified thresholds nor bypasses the implemented assertion. Reintroducing the obsolete allowance fails today, and a genuinely below-floor input fails with the empty allowance. Restoring the allowance alone is therefore not a green rollback; parent owns the register/revert closure, including the associated corpus rollback basis from PR-33.

This source extractor does not establish deployed page quality: runtime text can be missed; source nodes and interpolation can fragment what people read; pooled and per-surface averages do not prove every paragraph or template is readable. This door does not settle the founder's pooled-versus-per-surface/per-template scope fork, assess CDC human scoring, prove full assistive-technology acceptance, admit a capability or E* claim, or replace final combined-oracle/CI evidence. The four preserved module tests are the bounded local evidence. I did not rerun all-five, map, or the full oracle as this bypass hand; the ordinary door's distinct runs are its evidence, not mine. Register/revert closure and eventual combined landing checks remain parent-owned.

**Disposition: independent BYPASS SAFE on the named exact tip and diff, with the above scope. Source remains clean and frozen.**

## Complete preserved runner output

```text
CORPUS {
  "83e253b9639458a3969fd82fbaa14ed4f802ccf3": {
    "member": {
      "units": 39,
      "long": [
        [
          "ReportPage.tsx",
          "Campus is getting an unusual number of reports right now, so yours is queued rather than opened yet \u2014 it is saved, it is not lost, and it will be picked up.",
          32
        ],
        [
          "ReportPage.tsx",
          "campus is receiving an unusual number of reports right now, so it has not been opened yet and has no reference number.",
          22
        ]
      ],
      "short_percent": 94.87179487179488
    },
    "console": {
      "units": 82,
      "long": [
        [
          "console/Quarantine.tsx",
          "Not a queued report \u2014 this is a staged event the record could not fold, so there is nothing here to put back through intake.",
          25
        ]
      ],
      "short_percent": 98.78048780487805
    },
    "source_files": 14
  },
  "6fffab7bac34c1d6e6ca00048e830e6dafb66699": {
    "member": {
      "units": 40,
      "long": [
        [
          "ReportPage.tsx",
          "Campus is getting an unusual number of reports right now, so yours is queued rather than opened yet \u2014 it is saved, it is not lost, and it will be picked up.",
          32
        ],
        [
          "ReportPage.tsx",
          "campus is receiving an unusual number of reports right now, so it has not been opened yet and has no reference number.",
          22
        ]
      ],
      "short_percent": 95.0
    },
    "console": {
      "units": 82,
      "long": [
        [
          "console/Quarantine.tsx",
          "Not a queued report \u2014 this is a staged event the record could not fold, so there is nothing here to put back through intake.",
          25
        ]
      ],
      "short_percent": 98.78048780487805
    },
    "source_files": 14
  },
  "5a89646ff84b87e5ad5d6ceeb3e0c9065e4d9fe0": {
    "member": {
      "units": 40,
      "long": [
        [
          "ReportPage.tsx",
          "Campus is getting an unusual number of reports right now, so yours is queued rather than opened yet \u2014 it is saved, it is not lost, and it will be picked up.",
          32
        ],
        [
          "ReportPage.tsx",
          "campus is receiving an unusual number of reports right now, so it has not been opened yet and has no reference number.",
          22
        ]
      ],
      "short_percent": 95.0
    },
    "console": {
      "units": 82,
      "long": [
        [
          "console/Quarantine.tsx",
          "Not a queued report \u2014 this is a staged event the record could not fold, so there is nothing here to put back through intake.",
          25
        ]
      ],
      "short_percent": 98.78048780487805
    },
    "source_files": 14
  }
}

CASE current corpus, current empty allowance, all four actual tests 
test_BOTH_surfaces_meet_AC7s_READING_GRADE_floor (readability_current4644.ReadabilityFloorTest.test_BOTH_surfaces_meet_AC7s_READING_GRADE_floor)
Flesch-Kincaid ≤ 8. This one PASSED on first measurement ... ok
test_BOTH_surfaces_meet_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_BOTH_surfaces_meet_AC7s_SENTENCE_LENGTH_floor)
≥ 95% of sentences ≤ 20 words. **This failed when first ... ok
test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor)
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick ... ok
test_this_guard_can_actually_SEE_the_copy_on_BOTH_surfaces (readability_current4644.ReadabilityFloorTest.test_this_guard_can_actually_SEE_the_copy_on_BOTH_surfaces)
**THE VACUITY HALF, and it comes first on purpose.** ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.014s

OK


CASE current corpus, former module and former allowance 
test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_prior4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor)
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick ... 
  test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_prior4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor) (surface='member')
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick ... FAIL

======================================================================
FAIL: test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_prior4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor) (surface='member')
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/tripwire-anchor/Libration AI Platform/packages/spine/tests/test_readability_floor.py", line 626, in test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor
    pct = 100.0 * (len(rows) - len(long)) / len(rows)
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    ...<7 lines>...
                f"sentences), and `DOCKETED_UNDER_FLOOR` still "
                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 2 != 0 : the member surface now CLEARS AC-7's sentence floor on its own (95.0000% of 40 sentences), and `DOCKETED_UNDER_FLOOR` still allows it 2. The debt is paid; delete the entry in the same commit that paid it. A docket that outlives its fact is a comment that outlives its fact, which is the class this file exists for

----------------------------------------------------------------------
Ran 1 test in 0.004s

FAILED (failures=1)


CASE prior 39-unit member corpus, current empty allowance 
test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor)
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick ... 
  test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor) (surface='member')
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick ... FAIL

======================================================================
FAIL: test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor) (surface='member')
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/tripwire-anchor/Libration AI Platform/packages/spine/tests/test_readability_floor.py", line 640, in test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor
    self.assertEqual(
    ~~~~~~~~~~~~~~~~^
        len(long), allowed,
        ^^^^^^^^^^^^^^^^^^^
    ...<9 lines>...
        "is genuinely larger than was disclosed, which is a "
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        "finding for the founder and not for this number")
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 2 != 0 : the member surface reads 94.8718% of 39 sentences ≤ 20 words against AC-7's ratified ≥ 95.0%, with 2 over-long where 0 is docketed. Over-long: [ReportPage.tsx] (32w) Campus is getting an unusual number of reports right now, so yours is queued rather than opened yet — it is saved, it is not lost, and it will be picked up. | [ReportPage.tsx] (22w) campus is receiving an unusual number of reports right now, so it has not been opened yet and has no reference number.. Either the copy grew a new long sentence — fix it, do not raise the allowance — or the shortfall is genuinely larger than was disclosed, which is a finding for the founder and not for this number

----------------------------------------------------------------------
Ran 1 test in 0.004s

FAILED (failures=1)


CASE exact95percent_20units_one21word 
test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor)
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick ... ok

----------------------------------------------------------------------
Ran 1 test in 0.000s

OK


CASE below95percent_19units_one21word 
test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor)
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick ... 
  test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor) (surface='member')
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick ... FAIL

======================================================================
FAIL: test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor) (surface='member')
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/tripwire-anchor/Libration AI Platform/packages/spine/tests/test_readability_floor.py", line 640, in test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor
    self.assertEqual(
    ~~~~~~~~~~~~~~~~^
        len(long), allowed,
        ^^^^^^^^^^^^^^^^^^^
    ...<9 lines>...
        "is genuinely larger than was disclosed, which is a "
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        "finding for the founder and not for this number")
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 1 != 0 : the member surface reads 94.7368% of 19 sentences ≤ 20 words against AC-7's ratified ≥ 95.0%, with 1 over-long where 0 is docketed. Over-long: [ReportPage.tsx] (21w) path path path path path path path path path path path path path path path path path path path path path.. Either the copy grew a new long sentence — fix it, do not raise the allowance — or the shortfall is genuinely larger than was disclosed, which is a finding for the founder and not for this number

----------------------------------------------------------------------
Ran 1 test in 0.001s

FAILED (failures=1)


CASE twenty_words_is_short 
test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor)
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick ... ok

----------------------------------------------------------------------
Ran 1 test in 0.000s

OK


CASE twenty_one_words_is_long 
test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor)
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick ... 
  test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor) (surface='member')
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick ... FAIL

======================================================================
FAIL: test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor (readability_current4644.ReadabilityFloorTest.test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor) (surface='member')
**THE DISTRIBUTIVE READING, MEASURED — the leg the pooled tick
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/tripwire-anchor/Libration AI Platform/packages/spine/tests/test_readability_floor.py", line 640, in test_EACH_SURFACE_SEPARATELY_meets_AC7s_SENTENCE_LENGTH_floor
    self.assertEqual(
    ~~~~~~~~~~~~~~~~^
        len(long), allowed,
        ^^^^^^^^^^^^^^^^^^^
    ...<9 lines>...
        "is genuinely larger than was disclosed, which is a "
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        "finding for the founder and not for this number")
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 1 != 0 : the member surface reads 0.0000% of 1 sentences ≤ 20 words against AC-7's ratified ≥ 95.0%, with 1 over-long where 0 is docketed. Over-long: [ReportPage.tsx] (21w) path path path path path path path path path path path path path path path path path path path path path.. Either the copy grew a new long sentence — fix it, do not raise the allowance — or the shortfall is genuinely larger than was disclosed, which is a finding for the founder and not for this number

----------------------------------------------------------------------
Ran 1 test in 0.000s

FAILED (failures=1)

AST: complete equivalence after ONLY allowance-value normalization
Temporary input removed: True
Final source: clean 5a89646ff84b87e5ad5d6ceeb3e0c9065e4d9fe0

```
