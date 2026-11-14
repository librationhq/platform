*Saved verbatim from the report of maker 9000 on F-1; nothing below this line is added or removed.*

# Original current-main race-module results

Source: clean F-1 integration commit `9389efeb6cc5c078b62bcf007c24c0fd73796221`, based on main `a7da1b34d8b838444af227059b50637d62a519a5`. The original logs and their result JSONL entries remain unchanged.

- Python 3.12 / worker 9000: `integrated-py312/test_governed_handoff_races.log`, 57 tests in 1765.290 seconds, one failure, process exit 1. C-W21a fails at line 1309. Ten receipts, ten accepted calls and ten permits passed their assertions. The first nine started cards match input order; the eleventh input card started in place of the tenth. `held` was `cap: 0, drift: 0`, versus expected `cap: 1, drift: 0`. The final queued-phase assertion was not reached.
- Python 3.14 / worker 9001: `integrated-py314/test_governed_handoff_races.log`, 57 tests in 1754.943 seconds, one failure, process exit 1. C-W7 fails at line 532, its first `exit_at_lookup` campus. The joined attempt/outbox read is empty, versus expected `claimed` generation 1. The assertion contains only a Starlette deprecation warning from child stderr; it does not expose the child exit code or beat output. Later campuses and recovery assertions were not reached.

Each failed case passed in the opposite interpreter's full module. Neither result explains the failure or establishes an interpreter defect. The affected test bodies and production handoff performer have no F-1 diff; shared fixture setup now supplies the capability to the callback. Both failures remain unresolved and block final F-1 acceptance.

One separate, instrumented C-W21a reproduction preserves the actual test/assertions and captures due nomination, state, permits and organ counts before cleanup. A separate C-W7 observer is being prepared. The remaining four modules run in new log folders. Initial sandbox attempts were denied Docker access and are retained in `integrated-py312-remaining` and `integrated-py314-remaining`; authorized retries use `*-remaining-authorized`. These infrastructure failures are separate from the original assertion failures.

Accounting at 20:16 UTC: three units outside main, oldest about 7h08m; one reviewed outside main, review-to-main still open at about 36m. No unit has been merged.
