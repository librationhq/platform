# Independent retained-pass source and test review

T0, off-cliff; prospective T2 integrity component. I authored none of these subjects or tests. This review used source, JSON, byte hashes and stdlib AST inspection only; no target import, SQL, test, provider or runtime execution occurred.

**Finite conclusion: source/test preparation approved for a separately reviewed bounded rehearsal. No material defect found within the stated internal-producer contract.** This is neither a runtime result nor a landing, security-clearance or platform-acceptance verdict.

Exact reviewed identities (SHA-256):

| Subject | Digest |
| --- | --- |
| `candidate01/schema.sql` | `d59686e8e52c94cc22dc122b62c0226fdaa06d931113c1494143a364b8c0ac83` |
| `candidate01/pass_basis.py` | `7a4bd305e5a0be5505a9b7cd5f8da24b7eb03e9dba0ac0c077e0d9d554148914` |
| `candidate01/runs.py` | `8e0e08068a5ee5e4cf585b22014b64ad742bea5fe5cfe0a8c501fd285a6b80b4` |
| `candidate01/SOURCE-BINDINGS.json` | `044a12f62b0ff387d457b9f5fa51c0d70804ab5cc03bd4f9fee6467b9b9b60f0` |
| `tests/test_pass_basis.py` | `c0873edb8691677ed84590940ba39ddf4c013a67fa2f40d21a5b27d33f289027` |
| `tests/fixture.sql` | `e35b651286b2fe7298273c9004ab78d3e7f69d0f0695116a9baf1dc010bb8b4c` |
| `tests/PREPARATION.json` | `254f8ee89d1469579c8c71a2bcc255dc6e26eaadb8791431ffc5c53e2816b66b` |
| `README.md` | `e1b78497c12d810c7783c857aeba03e1ae6ff8c541e32808e582be99104b81eb` |

All 43 direct binding records (33 distinct paths), plus all 135 materialized SQL entries, matched current bytes. The ordered SQL digest is `9d4abde3cf7fc3a9a75e4821ddeb7b233c49278ad77db0ab6c7c3ad972903639`; 16 whole modules, four empty package files, nine exact new test methods and IDs match. Static comparison found only `record_step` changed among eight existing top-level definitions; the other seven spans are identical. Its complete patch adds the optional handle validation and actual INSERT column/value, preserving the existing parse/run/event transaction. The new column/schema is therefore also required for selected legacy calls with NULL association.

The source preserves the intended distinctions:

- Begin/current/final paths require the actual typed owner and admission before card/head locking. A committed newer incomplete or unavailable head cannot fall back to an older conclusion. The actual run INSERT binds the original pass; its source-reference guard permits honest late observations under that pass without changing the head. Selected conclusion IDs are checked against actual same-pass rows. The map is explicitly a selection, not a census of every committed observation or evidence of absence for omitted steps.
- Metadata retains identifiers, versions and relationships, excluding report prose, graph labels, model output and content digests. Source comparison excludes self-changing card/run revisions. It reconstructs reports, receipts, ancestry, DEKs and release members under admission and takes the captured global taxonomy parent with NOWAIT before a fresh leaf statement. Only structural incompleteness becomes unavailable; a database lock refusal propagates so the whole owner must unwind. A human-error conclusion can preserve history without claiming current input eligibility.
- Conclusion insertion and its actual staging identity are atomic inside the caller's owner. Exact retry compares UUID, literal, selected map, route and actual pending or sealed payload/actor. Erased pending evidence and quarantine cannot be silently restaged. The AFTER raw-source guard uses default VOLATILE visibility after unique arbitration and rejects same-tenant identity reuse, including another literal. Its reservation is deliberately tenant-bound; global retained-conclusion uniqueness is not global reservation of every raw UUID.
- Tables force RLS and history guards prohibit mutation/truncation; no SECURITY DEFINER bypass or production grant is introduced. The packet openly trusts its reviewed internal producer, rather than treating a constructible dataclass or declared producer string as authentication of arbitrary application SQL.

The nine methods contain meaningful executable obligations: real run insertion, exact pending/sealed receipt through the existing publisher, original-identity retry after erasure, newer incomplete/unavailable starts, actual map-splice refusal, late observation retention, source staleness without card/run self-invalidation, real PX971 INSERT and deferred PX972 commit failures, taxonomy lock refusal/unwind and opposite writer order, both source-lock supersession schedules, and commit/rollback erase/reinsert controls. They use actual ordinary connections and `pg_blocking_pids`/Lock observations. The original ten capture test bodies remain excluded by strict `load_tests`; their corrected setup/helpers are reused. No test target is replaced. The fixture's extra UPDATE permission on immutable pass history makes that explicit refusal reach its guard; the separate ai-run UPDATE refusal does not by itself distinguish privilege refusal from its immutable trigger.

Remaining qualification is specific. The nine methods have not executed. Actual schema application, grants, trigger visibility/arbitration, both NOWAIT orders, commit rollback, all strict outcomes and complete thread/container cleanup still need the bounded instrument and saved results. Every affected raw writer now needs tenant-scoped SELECT access to the new conclusion metadata; these disposable fixture grants are not production role seating. Other raw-writer compositions and isolation levels are not qualified here. The suite uses degraded human-review conclusions; it does not execute full pipeline/worker/walk completion, provider behavior, lost commit acknowledgement, every receipt/graph/DEK mutation, or the entire maintenance schedule space. Exact source provenance does not establish model quality, absence of person-implication, operator/card jurisdiction, or permission to expose protected content. Those consumer obligations remain separate.
