# Machine-tail tests: independent source compatibility review

**Disposition: bounded source compatibility approved.** No material mismatch was found in the inspected test, fixture, selected implementation and schema boundaries. This is not execution readiness, a test pass, or landing approval. T0/off-cliff, exchange-only. I authored neither this tail implementation nor these maker-authored tests/fixture; my prior independent tail source review is disclosed.

Exact subject, under `machine-owner/tail-tests/`:

- `test_machine_tail.py`: `29b3a72235dbc0b8c02ba4b3e9c6984d689d0abc857583f5c8da44b4313e9924`
- `fixture.sql`: `46dae9eb7eaae47c06338f3a4cd60e741ab3a8b2ce6cbf32d26ba5dde56eea8e`
- `README.md`: `732e8d725ff2389703b7a0633694dd064c1c98bbdd50095120906dcbd5b09c53`
- `PREPARATION.json`: `8ef37fa752fb6588628e0ebf4195365ff9ff4e7a31272d6903f5cdd1e9393b42`

I read all four files. Finite stdlib-only checks verified every listed input (35) and artifact (3), the first 132 schema hashes/order from the bound case SQL-v2 manifest, exclusion of its old fixture, and the five-method inventory. All five extraction digests match exact `ast.get_source_segment` text, without a trailing newline. The target is tail walk `9cf0ab7b…`; recovery remains worker `142679e…`. Future extraction must preserve the declared real globals and future annotations, not import full walk/worker or replace their collaborators.

The positive fixture supplies actual graph nodes/typed route edges, current tenant release and three valid memberships. Real resolver semantics support the unscheduled seat and the deliberately unmatched issue-class exception. Actual assessment/draft behavior supports the populated and zero-recipient outcomes. Tests check persisted tuple, exact event sequence and IDs, counts, returned fields, highest-ranked entity, preserved completion and closed fresh connection. Structural `SimpleNamespace` claims deliberately establish none of the parser/model prerequisites.

The ordinary application uses historical `spine_app`, with its existing broad capabilities and explicit new fence privileges; it is not a least-privilege deployment qualification. Privileged bootstrap uses the real owner and early source-X. Existing guards remain enabled. Actual route/draft nested transactions are savepoints under the extracted helper's owner.

The two real notice-trigger faults are discriminating: exact synthetic tenant/card/seat/application-name selectors and prior route/snapshot/audience predicates precede the expected, distinct refusal messages. Deferred failure additionally requires notice and draft staging. A prerequisite error cannot satisfy those assertions. Whole observed state is compared after rollback, then the actual recovery helper must preserve completion and advance only to unclaimed triaged.

The duplicate schedule observes PostgreSQL blocker identities, first at a notices relation and then at source-X, rather than treating timeouts as success. Its observer avoids the deliberately locked notices table. It requires no committed partial advance/staging, one complete tail and the second caller's actual CAS refusal. Owned threads use bounded waits, unique application names and cancellation/join cleanup before connection closure; future parent process/service bounds remain owed.

No target imports, tests, SQL or services ran. Full finite transitive closure and an intact authorized runtime remain prerequisites; no contracts/Pydantic or sealed prompt closure was read. These tests do not establish public sticky/human orchestration, provider behavior, counters, current-pass identity, claim/source freshness, lease races, proof/fold, uncertain commit outcomes, waiting-clock execution or completed human responsibility.
