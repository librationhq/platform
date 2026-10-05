# ACT tmpfs inspection cure — source handback, 2026-10-05

T2 fictional validation; activation remains off. A made this six-file successor under PR304/R244. N and root must qualify source and the actual unit command. No authored module was imported, no unit or E test ran, and no resource, probe or Git mutation occurred.

## Observed cause and exact correction

The original attempt stopped in setup with `ACTSupportRefused: OWNERSHIP_MISMATCH` at `ACTOwner.start` line 415. It recorded zero tests and zero capture calls: INSTRUMENT_FAILURE, with all four E behaviors unearned. The retained container inspection is 7883 bytes / SHA256 `8abbdd4ebebd1f9d217afbc421e650716c499cc85b18e5858d4f877312876567`. All original ID/image/labels/running/network/port predicates passed. Docker's exact `--tmpfs` request appeared in `HostConfig.Tmpfs`; runtime `Mounts` was empty. The scripted positive instead synthesized tmpfs entries in `Mounts`.

The helper now requires the exact declared empty-option `HostConfig.Tmpfs` map, present-null `Binds`, no alternate structured mount request, and a present empty runtime `Mounts` list. Required Tmpfs/Binds/runtime-Mounts fields may not be missing. Null Tmpfs or runtime Mounts is refused. Alternate `HostConfig.Mounts` may be absent (the actual observed shape) or explicitly null (no structured request); any list, object or scalar there is refused, including an empty list. There is no fallback for the old scripted tmpfs-Mounts representation.

Only three functions change: `ACTOwner.start`, `ScriptedNative.__call__`, and `FutureOwner.test_O12_native_image_and_container_inspection_guards`. The corrected scripted positive mirrors the captured storage shape. O12 adds explicit absent/null alternate-field positives and 18 storage refusal vectors. Its original 5 image and 12 container controls remain, for 35 negative subcases total. Each damaged case still records the original response, refuses READY and both readiness/migration operations, retains owned IDs/quarantine, verifies ID cleanup and restores a fresh positive. These are scripted unit claims awaiting execution.

## Source preservation and custody

MANIFEST.json records all source pins and every literal replacement. Reversing those replacements reproduces each original exactly. Inert AST comparison preserves all other 36 helper and 60 witness functions, and every function name. The capture and runner replicas are byte-identical to the accepted originals; they solely preserve the unchanged loader's closed three-subject root. No create/retirement command, config/source loader, E witness, product or acceptance criterion changes.

Original support, unit witnesses and failed native evidence stay unchanged. Early inert construction checks caught an indentation-match error and an incorrect class-name expectation; both were corrected before any write. No subject executed in those checks. Compilation here means built-in compile of source buffers only, never exec/import.

## Concrete existing unit road

Reuse the already-qualified 26-selector operation from `witnesses/act0-support-a2-operation-2026-10-04/RUN-PROPOSAL.md`: controller bytes 22551:54102, 31551 / SHA256 `2e144e3861f9abc7a98aa403e95bffd5525fd9976b5dad51537c27efab7f08b7`, with its embedded child 17424 / SHA256 `0e144ba2dab300ef357445d7aa55607f8d8e6846402c8f0a981a67b81a8a99c7`. Keep PS132–136's 60/2/2/90 supervision, isolated no-site Python, exact 26 IDs/order, setup-vs-assertion classification and original controller/child retirement rules. Do not use the E native bounds or run an E selector.

The finite rebinding is: SOURCE becomes this package's `test_act0_owned_support.py` with its new pin; EXPECTED_ROOT and the admission root become this package; the three admission rows use this package's helper/capture/runner pins; the witness closure substitutes this successor test for the original test, retaining the other accepted closure files; allocate fresh outer/inner/admission/capture names, then update only the derivative child/controller/outer identity constants. No selector, algorithm, timeout, signal, public interface or controller policy changes. MANIFEST.json supplies exact source-relative rows and inherited operation identities; an operator must materialize and freeze the literal private command/prelaunch binding for N/root before firing. The old command must never be executed with stale source or custody constants. This is a concrete reuse proposal, not an execution-ready or passing invocation.

## Remaining native limitation

The retained inspection had configured loopback HostConfig.PortBindings but an empty NetworkSettings.Ports entry. Setup stopped before readiness or a host connection. The helper's readiness and migrations run via docker exec; READY does not establish host reachability. The unchanged E witness earns its actual DSN connection separately at ActivationEnclosure.setUpClass line 70, before fixture SQL/tests; a failure there remains setup INSTRUMENT_FAILURE. No host connection, kernel-mount proof, global firewall or whole-host retirement is inferred. Internal-network isolation stays unchanged.

Next: different source and exact unit-operation review; separately authorized unit evidence; then a separately qualified native attempt if root arms it. Original E evidence is neither replayed nor relabeled.

## Source handback precision — 2026-10-05

The earlier counts came from a direct class/function-body traversal: 37 helper functions with 36 unchanged, and 62 witness functions with 60 unchanged. The complete AST walk has 37/36 for the helper and 64/62 for the witness. The two additional witness definitions are unchanged. Only the same three intended functions change; all four Python files remain exact.

O12's damaged-case cleanup loop checks that each issued removal operand is one of the acknowledged owned IDs. It does not independently require both removals or final RETIRED for every damaged case. The explicit positive-shape controls do require final RETIRED. The unchanged cleanup implementation and other retained controls remain bound separately. Actual R1 custody recorded retirement of both acknowledged created resources; that observed result is distinct from the scripted per-damage assertion. No additional unit/native result or acceptance is inferred.
