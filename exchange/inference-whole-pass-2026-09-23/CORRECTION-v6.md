# Typed current-use rejection — candidate06

Root maker, 2026-09-23. T2 fictional preparation under exchange; no landing or activation. The v5 failed run and independent outcome remain unchanged. Candidate06 changes only acceptance.py, composition.py and schema.sql; all other selected product sources remain byte-identical.

The v5 run exposed concrete domain refusals leaking as driver errors or uncertain dispatch: a wrong prior-round map, withdrawn qualification and a superseded pass. The older API distinguishes withdrawn/unavailable qualification from an active replacement with a different authorization epoch. A blanket SQL-error conversion would conceal real defects and commit uncertainty.

Current-use preparation now derives the complete sorted head set from the exact immutable accepted associations plus the next requested stage. It acquires that full set before per-stage registry checks and before card/pass locks. These are the same associations and stages the independent SQL guard discovers. Canonical qualification validation precedes the exact original-attempt comparison: withdrawal/invalidity remains QualificationUnavailable, while same-candidate republication with a new epoch remains AttemptUnavailable. Nonpositive history never becomes a qualified answer. The SQL guard still runs in full, reacquires the owned set, checks the current card/pass and rechecks validity after waits.

Only the thirteen explicit rejections owned by check_fictional_pass_inputs receive SQLSTATE PPI01. Around that exact SQL call, PPI01 becomes CompletionUnavailable and PQL01 becomes QualificationUnavailable. The final explicit time assertion maps only PQL01. Other source errors, driver failures, lock/statement timeouts and errors at outer COMMIT propagate through their existing boundaries. No text matching, savepoint retry, catch-all rejection mapping or weakened predicate is added.

The dispatcher validates the exact prior-round key sets and unique run IDs before opening a claim transaction. Its existing owner boundary now recognizes CompletionUnavailable alongside the two other typed binding failures. Unexpected SQL or close/commit uncertainty still becomes database_uncertain; an unconfirmed claim never permits a request retry.

The separate test correction recognizes an actual breaker-denied/no-call result as not_dispatched. That is not part of this source change. Its no-request, retained-owner and health obligations remain, and the previously unreached four lost-acknowledgment branches still require execution.

Static binding and source review do not establish runtime correctness. Retained regression, full worker journeys, cleanup/control obligations, late evidence and human responsibility, the complete Q5 consumer and platform acceptance remain owed. No parked package, founder-reserved enactment, secret, provider account or production data is changed.
