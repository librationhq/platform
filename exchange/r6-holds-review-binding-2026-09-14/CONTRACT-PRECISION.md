# Client reason validation clarification

Root, 14 September 2026. T0/off-cliff exchange preparation, following the first
independent review's source finding. The frozen CONTRACT.md and candidate remain
unchanged; this clarification controls the forthcoming consumer.

CONTRACT.md's sentence “It must not reproduce Python stripping in JavaScript”
is too broad. The client must send and bind the exact decoded human reason,
without trimming or substituting a locally computed stored reason. It must also
validate that the server's separately echoed recorded_reason equals the selected
Python 3.12 strip projection of that raw reason for discharge and notice ending.
Use the already qualified finite whitespace projection from noticeReview; do not
substitute JavaScript trim. Display the separately named stored representation.
Stale resolution requires recorded_reason to equal the unchanged raw reason.

This resolves a client-contract inconsistency, adds no reason predicate or
authority, and changes no server candidate, test result, or historical evidence.
Both independent server reviewers are asked to assess this precision. Exact
consumer code and its wire-validation tests remain required.

Field-name correction to the earlier stale sentence: the actual stale proposal
and result contain only `reason`, not `recorded_reason`. Validate `reason`
against the unchanged raw proposal; add no `recorded_reason` field. The first
independent reviewer identified this wording error before any consumer was built.

## Result evidence boundary

The frozen README's “An incorrect result rolls back” is broader than the
verifier establishes. The actual discharge and notice-ending stores take their
own immediately preceding INSERT RETURNING record directly. The response helper
checks that record against persisted content, the reviewed actor/reason and
resulting target state/count, and rolls back the mismatches those checks detect.
That helper is not an independent detector of every possible substitution by a
modified internal performer: an older otherwise identical staging record can
pass those content/state checks. The first independent review's injected
substitution witness remains evidence of that limit, not a supported natural
path or a green fault-containment test. Root inspected both actual return sites
and the verifier. No additional runtime mechanism is justified solely to defeat
an arbitrarily replaced trusted store. Qualification still requires the exact
reviewed stores, their direct return association and their integrated tests.
