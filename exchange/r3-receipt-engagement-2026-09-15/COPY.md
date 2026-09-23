# Exact copy scope

There is no new UI or HTTP copy. The new status tokens are internal `pending`, `sealed`, `quarantined`, `unavailable`; these describe exact store evidence, not delivery, acceptance, disposition or authorization. Their consumer semantics and uncertainty limit are in INTERFACE-AND-NEXT.md.

The fixed new diagnostics are:

- A fold outcome requires its current pending staging row
- The sealed outcome does not match its staging source
- The quarantined outcome does not match its staging source
- Fold outcomes are immutable
- A completed staging identity cannot be reused
- A recorded fold identity cannot be changed or reopened
- A recorded quarantine identity cannot be reused
- A quarantine origin requires its exact pending staging source
- A recorded fold quarantine identity cannot be changed
- An unavailable quarantine binding cannot be restored
- A fold outcome must commit with its completed staging row
- The exact fold outcome could not be recorded

These contain no private field values. They describe enforced technical failures and fall within routine factual diagnostic wording, not consequential action instructions, promised outcomes or a policy amendment. This maker classification is evidence for independent D10 review. The selected bounded delegation does not enact the still-reserved initial wording/guard act. Existing literal-bearing poison messages and actor semantics remain byte-identical to their original code. No closed copy allowlist or external response body is extended here.
