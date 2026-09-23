# Overflow error classification — frozen maker candidate

2026-09-15. T0/off-cliff, exchange-only. Maker: delegated `/root/r6_combined_review_two`. Independent reviews are owed; this is not an approval, landing, privilege amendment or full intake qualification.

The current drain treats almost every exception outside `WORLD` as malformed input. With only a disposable overflow DELETE grant, an actual destination permission failure moves a valid report to quarantine under `undrainable intake_overflow row: InsufficientPrivilege`, returning no error. Root's [preserved PostgreSQL witness](../overflow-permission-analysis-2026-09-15/run01/results.json) established that specific consequence. This candidate separates explicit input-contract violations from failures of the intake engine, permissions, schema or transaction.

## Exact scope and basis

Parent is the frozen common61 [source manifest](../dispatch-session-integration-2026-09-15/source-manifest.json), SHA256 `b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11`. `source-manifest.json` selects that exact base plus these two targets:

- `packages/spine/intake/damper.py`: the selected parent source, not the different live-tree copy. Existing functions changed: `_validate`, `submit_report`, `_drain_locked`. Added: `InvalidIntakePayload(ValueError)` and `_queued_report_fields`.
- `packages/spine/tests/test_overflow_error_classification.py`: seven ordinary regression methods. The module owns its real test-database lifecycle and imports no fixture TestCase into ordinary discovery.

Own patch: `candidate.patch`, SHA256 `176940266940317b10b97424c21800fbe405071a705afe38024efb5a6d747a3d`. Selected62 manifest SHA256 `e72ed9d49a3f1be1806f9f7df5412f7ec028b76358022cf92595a0b0fcb2562d`. `source-verification.json` records exact two-file zero-fuzz/no-offset reconstruction, verification of all62 selected hashes, and compilation of all59 selected Python sources. This is an incremental patch over the named parent, not a claim to have requalified its entire ancestry.

## Behavior and classification boundary

The drain validates queued report fields **before persistence**, reusing the new-submission validator. Only its explicit `InvalidIntakePayload` can enter the existing quarantine branch. All database errors and ordinary unexpected Python failures propagate after the row transaction/savepoint rolls back. There is no SQLSTATE or constraint-name category silently treated as member-data poison.

The stored JSON remains untouched. Required-field/type/provenance/content/time failures receive explicit validation errors. Strings accepted by the existing Python ISO timestamp rule are normalized to datetime arguments before SQL, as entry already does. This repairs a raw legacy ISO-week string that the old drain sent to PostgreSQL and quarantined despite entry's accepted dialect. Null/blank reporter refs still follow the existing anonymous normalization. Non-string/non-null reporter refs are now explicitly invalid at both entry and drain, rather than relying on accidental `.strip()` behavior; this implements the existing `str | None` performer contract. Source/channel and tier membership checks safely reject non-string values without an incidental unhashable-value exception. No allowed vocabulary, threshold, lane or rate rule changes.

The finite caller trace found `_validate` also used by the selected Quarantine review helper, which intentionally excludes the private reporter-ref field and already hides non-string channel/tier claims. Its call signature remains valid and the exception remains ValueError-compatible. That helper and its HTTP actions are unchanged; no new full Quarantine journey qualification is claimed here.

`WORLD` is **unchanged**. It remains the standing worker's reconnect/backoff set. The worker's existing `except damper.WORLD` continues to retry known operational failures; other programming/schema faults remain visible to its supervisor. The drain no longer infers poison from the complement of that retry set. Finite inspection covered the intake package and manifest-selected public runtime sources; references are recorded in `source-verification.json`.

The following remain byte/AST unchanged where applicable: all module-level assignments including `WORLD`, vocabularies, cap/burst settings and SQL constants; the intake performer; worker runtime; source claim ordering and locks; normal and poison DELETE SQL; quarantine payload preservation and0110 uniqueness; unchanneled sweep; human re-admission/receipt code. No production privileges, migration/schema, retention mechanism, sealed literal, caller authority or checker changes are included.

## Actual evidence, with provenance

All PostgreSQL executions used existing Python3.12.14 and the cached pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`; no installation/pull. Exclusive worker4319, loopback9820, 1GiB/2CPU/256PIDs, label-checked removal with volumes. Every completed capture records unchanged inputs and the owned worker absent afterward.

| Capture / command | Result and meaning |
|---|---|
| `run.py --output baseline01` | Initial7-method baseline:6 genuine failure records across2 methods, plus4 later fixture setup errors. Cleanup attempted to delete parent cards required by inherited hold guards. `baseline01/used-test.py` and `PRESERVATION.json` retain the exact earlier fixture. Only fixture cleanup was corrected to retain parent cards; classification assertions were not removed. |
| `run.py --output baseline02` | Corrected fixture on unchanged runtime:7 methods,12 failure records across5 methods,0 errors;17.334s;282 inputs unchanged. Permission, all five SQL fault subcases, four unexpected Python errors, invalid list content and raw legacy ISO-week handling exposed the old behavior. Cancellation and the worker's loud programming-failure boundary already passed. |
| `run.py --candidate --output candidate01` | The **same seven method bodies** pass,0 failures/errors/skips;18.599s;283 inputs unchanged. Actual role is set to `spine_app` inside a tenant-owned transaction. A fixture-only table DELETE grant isolates classification from the separately unresolved production permission gap. |
| `compat_run.py --candidate` | Nine unchanged existing methods pass;47.784s;284 inputs unchanged. One original damper method covers bad provenance/missing/null body plus the arriving good member; five original intake methods cover atomicity, provenance, admission and salted commitment; three original interstitial methods cover closed/open/unreadable breaker behavior. These are legacy superuser fixtures, not app-role evidence. Their broad AST scanner method was not selected. |
| `discovery.json` | Standard unittest discovery of the exact new filename finds7 unique methods, no loader errors, without starting a database. No gate/checker source was changed or run. |

The new suite's permission failure is a real revoked destination INSERT grant. Missing-table/column/function, division-by-zero and an internal check failure are real PostgreSQL errors from a deliberately installed test trigger **after** report insertion. Statement cancellation is an actual100ms timeout during a test trigger's sleep. Each successful refusal check compares the queue, quarantine, reports, staged events, envelope registry and cards against its prior snapshot, removes the fictional fault, and proves one admission followed by an empty retry.

Deadlock/serialization/interface/resource and unexpected Python exceptions are constructed performer-fault injections, not claimed real deadlock schedules. Their exact exception object propagates, input remains queued and the healthy control admits once. Malformed payload tests preserve the original JSON in quarantine and show the subsequent good queued report progressing. The worker test proves unknown schema errors do not become a reconnect loop; no worker runtime is modified.

These are16 distinct selected methods across the final two runs, **not** one16-method application-role run. The initial bad fixture and every baseline failure remain preserved.

## Wording and limits

New diagnostic forms are `reporter_ref must be a string or None`, `queued payload must be an object`, `queued payload is missing {field!r}`, and the existing quarantine prefix with the new suffix: `undrainable intake_overflow row: InvalidIntakePayload`. They describe explicit type/field validation; they do not blame infrastructure on the report, echo private reporter content, authorize an act or alter recipient guidance. Maker proposes classification as routine technical diagnostic copy under the selected D10 boundary. Independent classification and any required initial wording/guard enactment remain owed. Existing diagnostic sentences otherwise retain their text.

The whole application role still lacks legitimate queue consumption under0116. The fixture DELETE grant is counterfactual and not a proposed migration. The separate guarded-delete/destination-association design, raw-data retention/shred behavior, poison fallback concurrency boundary, current migration sequence, deployment credentials/pooler and full intake acceptance remain unqualified. This candidate preserves the existing poison fallback transaction/uniqueness rather than resolving those separate issues. No broad scanner, full oracle, protected/vault/parked source, real data or provider was accessed.

Next step: independent reviewers examine these exact two changed sources and the preserved evidence. I authored the cure and tests and do not review or approve my own candidate. Root owns integration and all subsequent authority decisions.
