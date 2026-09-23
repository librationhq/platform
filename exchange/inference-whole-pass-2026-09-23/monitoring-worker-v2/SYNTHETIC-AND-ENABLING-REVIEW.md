# Independent synthetic evidence and enabling review

**Enabling REFUSED for the exact successor below.** The synthetic mechanics evidence is satisfactory within its narrow scope, but the successor cannot pass its own unchanged admission check. T0, off-cliff, static reads/hash/AST/diff only; no product or adapter execution by this reviewer.

## Actual synthetic evidence

I independently read the full saved `../monitoring-synthetic-v2-result.json` (7,124 bytes; SHA-256 `c11c2b84e2984607086cfb4da89c5e6f321f4d91452a893153a568df7ba377a0`). It binds adapter `911220bcb86ed73b1d5c20dc5da61332a87c6c13da80d290f1ddd76978c9910f`, executed by the previously reviewed script `7c512a773c50c3c9fdeeacb6344a88a1f0324590ec10e4e9890279f203b2fc36`.

All six recorded cases retain the expected distinction. Main-thread and new-thread ordinary forbidden calls never enter the body across two attempts, preserve the exact exception object, retain sticky errors, and report qualification false. Normal returns preserve the actual receipt; exceptional exits record return/None with the receipt still present in the actual frame and separately count one unwind. Both nested-callback cases enter the synthetic body unguarded, as explicitly disclosed; the original profile baseline has the same exclusion. Every case clears owned tool IDs and global/local masks, with fixture observation inactive. Intentional forbidden cases retain `intact_through_cleanup=false`; cleanup does not erase their failure. The result explicitly records no product module execution. This establishes the tested adapter mechanics, not product correctness or performance.

## Exact enabling defect

Reviewed successor:

- `run_db-enabled.py`: 31,794 bytes, `15fda565c0662f21bae5c675d1f6cb87d5373d14ed3c48d5af22671b9b5c5d73`.
- `SELECTION-enabled.json`: 62,423 bytes, `8a84240b9fe40422debbab24ca38318c4eb5480588f5628780dcbe27b21dca84`.
- `enabling.patch`: 1,000 bytes, `a9600ec31561c086c462fa01b671cf4e40cb4f997de26bcbf48b04723377a058`.

The patch reproduces exactly; all six operational function ASTs are unchanged. The selector changes only `execution_enabled`, `required_reviews` and `unmet_prerequisites`. All four newly bound files match their hashes and byte counts.

**P1 — four entries do not satisfy the exact three-review admission rule.** `required_reviews` contains source08 review, instrument review, the synthetic script, and its result: four entries. Unchanged `main()` requires `len(selection['required_reviews']) == 3` before binding or dispatch. These bytes therefore exit with `UNEXECUTABLE PREPARATION` and cannot run the selected method. The script and result are evidence, not additional independent reviews. Preserve these refused bytes; prepare a successor with the actual three source/test/instrument review records and bind the synthetic script/result as separate prerequisite evidence. This needs no weakening of the launcher guard and no repeated source audit.

Product execution is not approved by this report. The prior v2 static review remains valid for its exact instrument scope and explicit callback exclusion.
