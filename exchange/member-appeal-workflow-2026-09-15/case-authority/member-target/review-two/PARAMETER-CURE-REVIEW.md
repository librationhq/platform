# Independent report-parameter cure review

**Approve candidate02's narrow source cure and one bounded run of the exact successor.** T0/off-cliff, exchange-only source/evidence review; no imports or runtime executed by this reviewer. Candidate01 has a supported P1 report-admission defect. The earlier bounded source approval missed SQL parameter-type inference and does not override this actual failure.

`dbtest02` now reaches test bodies. It records21 methods,3 failures,20 errors (including subtest errors),0 skips and8 top-level methods marked `ok`, including all notice methods. Each of the20 error blocks reports `UndefinedFunction: operator does not exist: text = uuid` at the initial `_OWN_REPORT` execute, identifying `r.reporter_ref=$1`. The timeout assertion records SQLSTATE42883 instead of55P03. Two expected-wait assertions observe an already-finished job. These failures are consistent with report-query rejection before the intended wait; they do not qualify those lock/expiry paths or establish a separate locking defect.

The extracted query first uses the repeated named member parameter as `s.member_id=%(member_id)s::uuid`; its later text `reporter_ref` comparison lacks a cast. This differs from the predecessor own-record query's textual first use. Candidate02 changes exactly one line to `r.reporter_ref=%(member_id)s::text`. The member identifier is already server-derived and UUID-normalized. Explicit text conversion supplies the comparison's actual type while preserving identity equality, receipt/provenance predicates, lock order, post-wait reauthentication and refusal behavior. No test, grant, schema or other candidate line changes.

| Exact successor | SHA-256 |
| --- | --- |
| `candidate02/member_target.py` | `7fd6f275ee844eaeca9e82542f1d11d9eea21ec98f863a7d831e5f7527c2919b` |
| `DB-BOUND-FILES-04.json` | `2baf0e4cb5f4ee6ec604ae33174a08191ecdfa8cebe2a1784c756044891fd907` |
| `run_db04.py` | `1f1bb1f3b04b8599caf63a9dfd975491ecd18832f1199c9868bc289c66e70df5` |
| Unchanged `tests03/test_member_target_independent.py` | `6834f178844a9b025d3ddb6be9e570c6ceca7dc97498a6e07fc4f0f1e9b3aaa2` |
| Unchanged `tests03/fixture.sql` | `a7ae66997098e2f7cbfdff6b61d6573e4160f22245b4998c5dfb5abcb411a986` |

All141 bindings match, all10 import and128 SQL paths are bound, and the complete SQL order is unchanged. The manifest delta selects only candidate02's path/hash. The runner delta changes only the two manifest-name occurrences and its digest; worker4338/localhost9839, all bounds, cached image/interpreter, isolation and disposal remain unchanged. All21 assertions/methods remain required; no skipping or expectation relaxation.

The preserved failed run records128 SQL applications in exact bound order,10 matching loaded imports, no input drift, complete drift checking, child exit1/reaped, worker absent and scratch removed; scratch is absent on disk. Test duration1.589 seconds; parent15.013162165996619 seconds. Empty child terminal. Cleanup is audited from the existing instrument record, not freshly rerun.

| Preserved `dbtest02` evidence | SHA-256 |
| --- | --- |
| `results.json` | `1d157ea13f4d574d0ae3baf95727e59de5f965a6875597ed6647c90594d62086` |
| `child-results.json` | `0dc307a5386292273c44782ea1ed599ee35030f01af0dbb90e87b9926fe44330` |
| `tests.txt` | `b485fc69d2a652142bec1a3c45f381ef7516d131edb148d3b57a8a1dcb27f0da` |
| `child-terminal.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

Keep both failed runs and candidate01 unchanged. This approves the corrected source for qualification, not a passing result, complete appeal workflow, real-campus authorization or landing.
