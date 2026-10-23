Private campaign record copy of /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5954/REPORT.md. Source SHA256: 9e52e2cc6ab03334839b46b01d4646fc298d8233098f604ad559885c71f0bf91. Body below is unchanged. This is not public publication, source adoption or runtime acceptance.

# 5954 — complete source-only publication fixture correction

Decision: hand back a frozen proposed source component for independent review.
ALL 48 TESTS ARE UNRUN. This is not source adoption, runtime qualification,
acceptance, a retry, a replacement actor, or authority to execute anything.

T2, off-cliff, STATIC. Work remained inside private unit5954. The original
registration was2026-10-23T06:31:07.984713+00:00; mandatory completion remains
06:51:07.984713 and hard stop06:56:07.984713. No clock was reset. Prior expired
actor reports remain partial evidence, not completed independent reviews.

## Confirmed source discrepancy

Unchanged5504/candidate/capture_core.py, lines31–39, publishes a JSON record by
exclusive temporary-file open, one write, flush, file fsync, context-manager
file close, hard link to the final name and temporary-name unlink. It does not
open, fsync or close the containing directory. Actual supervise calls this
publisher for LAUNCH at line190. Its full source is12,358 bytes, SHA256
`ae61b449e54da9c4ce154217fa8c870925c1e9cb96cf5f372f4969c2e1c78d0c`.

In contrast,5872/candidate/capture_js.py's own publisher includes a containing-
directory open/fsync/close. Its actual main uses that publisher for START,
TERMINAL and FINALIZATION. The5947 fake supervisors wrongly called this wrapper
publisher for LAUNCH. R44 consequently manufactured a directory fault site
that is absent from the real core. This correction also supersedes the same
prospective LAUNCH claim in5945/REPORT.md implementation condition4. Both old
reports and all old source remain unchanged. Required coverage is real producer
operation/failure behavior; no founder acceptance floor is lowered, and core
hardening is outside this component.

## Proposed correction

Both invoke_main and composed_triplet now load unchanged5504 source and call
its actual publish function. The new fixture_core_publication.py reads that
full source once, verifies both its fixed SHA and the wrapper's expected pin,
and compiles/loads the same bytes in a future fixture. None of that target
loading or execution happened during preparation. The authored loader and its
imports remain unqualified runtime behavior. It calls only publish and remember;
actual supervise and all process/custody operations remain uncalled. The
production wrapper's separate digest-then-import seam is unchanged and is not
qualified by this fixture's same-buffer loader.

The invoke_main fake sole supervisor still supplies fictional stdout, direct-
child completion and group state. For a publication error it invokes actual
core.remember, then actual wrapper.main determines failure. This preserves the
real publisher and wrapper verdict without pretending to exercise production
supervise's cleanup/error path. The separate composed route preserves actual
wrapper-to-bridge joins and never repairs emitted records.

R44 now covers six real wrapper directory conditions: START, TERMINAL and
FINALIZATION, each with fsync and close failures. Its provisional finalization
witnesses remain intact. R46 requires the real core's seven ordered operations,
no LAUNCH directory generation, actual wrapper success and exact raw closes.
R47 adds seven publication failure conditions. Open, write, flush, file-fsync,
link and unlink fail before the selected explicit effect. File-close raises
after real close. The resulting partial/final names and failed wrapper verdict
must match each operation. Unknown native file-close behavior and crash
durability are not demonstrated. File close can internally flush; these are
Python operation observations, not a complete native syscall trace.

R48 deliberately reinstates the old wrong wrapper publisher. It may return0
with an accepted terminal, but the fidelity witness must reject it specifically
because a LAUNCH directory publication appeared. A generic nonzero exit cannot
satisfy this causal control. The real missing directory fsync is disclosed as
a limitation; the fixture adds none to the core.

## Preserved coverage and static inspection

All35 original names remain. R01–R13 and R15–R35 keep their original AST bodies.
R14 keeps5947's strengthened nonacceptance and two-generation requirements.
Among5947 test bodies, only R44 changes; three named tests are added. Shared
invoke_main and composed_triplet change, so unchanged test bodies do not prove
unchanged behavior. The full resource observer is byte-identical to5947.

That preserves deterministic modeled descriptor reuse, actual wrapper-main
positives, skipped-observation and inherited-injection mutants, duplicate and
unknown/unowned close controls, both timings of raw close uncertainty, unknown
child/group debt, exact path roles, failed-open ownership, separately owned
fixture-directory cleanup and honest native reuse observation. No raw debt is
fixture-cleaned. Native reuse is never forced or inferred from the model.

Nonexecuting AST parsing accepted the three proposed Python source texts.
JSON/text comparisons found48 sorted named cases matching the matrix, retained
all original names and confirmed the resource-helper byte identity. These are
syntax and identity observations only. Static expansion predicts39 invoke_main
calls, one standalone observer trace, and five main calls in the separate
composed route:44 prospective main calls and40 resource-envelope traces. These
are not measured execution totals. Captured stderr carries the proposed full
traces; stdout retains its original strict six-key result schema.

The inert patch was generated against5872/candidate's original test and matrix,
with both helpers added. It was not applied. No existing candidate, production
wrapper, core, lifetime, canon or outside file was changed. No target was
imported, compiled, evaluated, executed or tested. No native/process/network/DB
probe, claim, adoption, publication, deployment, spending or product act occurred.

## Frozen artifacts and limits

SOURCE-FREEZE.json: 2128 bytes; SHA256 `18602db09035009f7e66f784ea8cf4b35714ec2553df91314e6bd5adfce9abdc`.
It identifies the three source files,48-case matrix, inert patch, mapping,
integration notes, input index and static inspection. INPUT-INDEX.json records
input identities and read scope. OUTPUT-INDEX.json identifies the final unit's
files except itself and explicitly records that self-exclusion. REPORT.md and
FINAL.md are byte-identical. COMPLETION.json records this source-only stop.

The test source SHA256 is
`0153f911792210df58b13a3d51077866dc571e59b6700ca2a1db09891e608a98`.
The exact-core publication helper SHA256 is
`7e626d353c69f2a8a9e965768562d737b295e3bb044ac78b64e5eeedbd70cb2c`.
The unchanged generation helper SHA256 is
`3dc6b513d46b817d32cb0df9bd2b8429793998a401e378eeea8566c22915b5eb`.

Root integration, independent ordinary/bypass source review, full binding/path/
loader reconciliation and any exact future execution authorization remain owed.
Review must examine shared os/Path hook interactions, exceptional paths,
resource/time limits and the enlarged diagnostic output. Static inspection
cannot substitute for actual qualification. The failed/nonconforming5941 attempt,
consumed lifetime and exact5876 no-retry boundary remain stopped. This component
does not repair the independent root outer-module submission mismatch. Node
observation and the19/20 JavaScript programs remain unrun.5935/5936 service
refusals are unchanged. No next firing is armed by this child; STOP after the
frozen source handback, with no unscheduled follow-on.
