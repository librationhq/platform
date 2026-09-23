# Source-fence driver preparation

T0/off-cliff exchange work. No target import, Docker action or test execution
occurred during preparation. Root reads the frozen instrument and selected
executable sources, obtains independent readiness review and owns execution.
The previous failed rehearsal is preserved.

`SELECTION.json` pins the original `../DB-BOUND-FILES.json` and selects only its
129 ordered SQL paths and 18 module entries, including seven empty package
initializers and the test module. The legacy manifest is parsed, but its old
runtime/tool files are not read or hashed. The sole subject substitution is the already reviewed
typed tenancy module at `../tenant-context-errors/candidate01/tenancy.py`.
All other source, fixture and schema bytes remain the original selections.

Compatibility was checked without importing: typed tenancy adds
`TenantContextError(ValueError)` and changes 12 raises to that subtype. Removing
the new class and normalizing those raises makes the old and new ASTs identical.
The full 604-line test module uses subclass-compatible `assertRaises(ValueError)`
checks. Its exact 18 method identities are frozen in the selection. Import
inspection found no new dependency outside the selected closure. All 147 old
SQL/import paths matched their original bindings; the current typed replacement
matched its independent pin. These are source checks, not passing test results.

The driver reuses the reviewed runtime preflight's binding, source-only import
gate and native-image checks. It carries the dispatch rehearsal's owned Docker
lifecycle, with the explicit local socket, isolated Docker configuration,
immutable cached image, unique container name/label, bounded child, reaping,
input/runtime drift checks and identity-checked disposal. It omits all dispatch
AST-extraction machinery. The full-module loader executes only selected bound
source snapshots and refuses unselected repository imports.

The original `configure` function fixes port 9842 and the fictional
`source_fence_candidate` role. The driver preserves both. Docker must atomically
bind 127.0.0.1:9842 for the new owned container; an occupied port fails the run,
and existing listeners/containers are never stopped. The inspected mapping must
match before schema application or test launch. The original fixture alone
grants the ordinary test role its selected structural privileges.

Execution uses the qualified Python with `-I -S -B`,
`-X pycache_prefix=<absolute driver-rehearsal>/parent-pycache-absent`, the absolute
runner, `--runner-sha <reviewed SHA256>` and
`--preflight-result-sha <verified dependency parent-result SHA256>`.
`run01` is created exclusively; existing output is not overwritten. Main work
is bounded at 360 seconds and the test child at 150 seconds, with separately
bounded disposal. A pass requires all 18 exact methods, no skipped or expected
failures, all 129 SQL inputs applied, stable bindings, readable outputs, a
reaped child and an absent owned container. Interrupted runs cannot pass.

This qualifies only the finite source-fence/writer contracts if execution
actually succeeds. It does not qualify the full writer population, protected
storage, operator authority, actual notices/providers, latency, proof sealing,
migration slots, a landing or full platform completion. The Python audit hook
is not a native-code or whole-host sandbox; actual libpq is pinned and uses the
explicit loopback DSNs. Old failures remain valid historical evidence.
