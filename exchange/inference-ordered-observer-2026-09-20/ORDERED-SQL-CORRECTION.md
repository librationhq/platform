# Ordered observation SQL correction — 2026-09-23

T0/off-cliff source preparation for prospective T2 fictional qualification. The failed rehearsal-v2/run01 is preserved. No target import, database execution, canon, Git, production or landing change occurs here.

The actual positive ordered append failed in spine.inference_observation_follows: `operator does not exist: boolean -> text`, at `NOT (f->k @> previous_facts->k)`. Both JSON operands need explicit parentheses before the containment comparison. Candidate03 changes precisely that expression to `NOT ((f->k) @> (previous_facts->k))`; every other SQL byte and every selected Python module stays unchanged. It retains the existing obligation that later refusal, identity-conflict and usage-error arrays contain all previously observed entries. No validator is removed, no exception swallowed, no observed count/position changed.

The first whole-prefix and additional-refusal races reached committed terminal storage but failed while storing the final observation. The direct positive append exposes the SQL error. The lost-ACK scenario bound the actual observation identity but never reached its observation COMMIT, so it did not establish lost-ACK recovery. These obligations require rerun after independent review.

Two separate test-fixture defects are also being corrected by the test author: local process interruption expects no provider-health sample under the retained settlement contract; a non-intervening relay must correlate and forward a legitimate automatic observation instead of comparing its IDs with an absent intervention tuple. Those are not source-policy changes. No pass is claimed until actual execution and independent outcome review.
