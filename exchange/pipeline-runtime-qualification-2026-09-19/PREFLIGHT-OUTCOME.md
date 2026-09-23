# Independent runtime preflight outcome — 2026-09-19

**Confirmed within its declared no-database scope.** The saved parent and child
both report success; their exact hashes, source/runtime bindings, observed
origins, validation observations, cleanup flags and empty outputs agree. No
material discrepancy was found. This reviewer did not author the runtime or
preflight and did not rerun/import its targets. Only this report was written.

The root identifies the completed tool run as session 15422, consumed with exit
0. This audit independently checks its persisted evidence and the instrument
that produced it; it does not independently interrogate that finished tool
session or claim a new execution.

| Bound evidence | Independently verified SHA-256 |
|---|---|
| `run01/parent-results.json` | `4f8eaad8cbb1900bf520e3d08cb64a3729a86ed8e8f297c3995196464605040e` |
| `run01/child-results.json` | `7dd8e099f670f333893a9ba516946843cb7b1c700b050ebda680099dcff59ac9` |
| `preflight.py` | `4b7d6fafca559e64853066911f1dff4267b03678c73f659aa99658eae3395955` |
| `RUNTIME.json` | `8160b38841ae8d1a591502d952d1e320e721cb686d1be9bd44473cc2bb10ac4a` |
| Selected interpreter | `30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e` |

The interpreter is the fresh
`/private/tmp/libration-pipeline-runtime-wvhm0djd/venv/bin/python`.
Full preflight source was read. Its real `subprocess.run` completion/timeout
handling supports the recorded child-reaped result; the parent records child
exit 0, no timeout or interruption, and the finalization signal cutoff. Parent
elapsed time is 3.995 seconds; child elapsed time is 3.756 seconds. Both stdout
and stderr files are actually zero bytes and match their recorded empty-file
hashes. Both fresh cache paths remain absent.

Versions agree among the instrument, manifest, child observations and the seven
bound installed METADATA files: annotated-types 0.8.0, psycopg 3.3.4,
psycopg-binary 3.3.4, Pydantic 2.13.5, pydantic_core 2.46.5,
typing_extensions 4.16.0 and typing-inspection 0.4.4. The child observed the
binary psycopg implementation and libpq version 180000.

The actual module constructs all eight claim types and checks their frozen and
extra-forbidden configuration. Nine named smoke checks cover valid fictional
U1 round-trip, frozen-instance rejection,
real ValidationError, invalid raw U1, refused extra field, model decline,
refused runner-only cause, U7 struck field, and U8 addressed group. Inspection
of `validate_contracts` confirms these observations follow actual model/parser
calls and explicit assertions. Runs and contracts share their real type objects;
the models retain frozen/extra-forbidden configuration. Optional Pydantic plugin
discovery is explicitly disabled and the observed plugin collection is empty.
These are runtime/contract smoke checks, not seven PostgreSQL persistence tests.

The audit rehashed all 279 manifest files, seven selected wheels and all 333
observed runtime files, finding no change. All 361 module-origin records were
checked for consistency with their observed file digests. The seven selected
local module origins match exactly: three actual empty package initializers,
typed tenancy, source fence, public contracts and the selected prospective runs.
No additional `packages.*` module appears. All 13 recorded packaged native
images match their manifest and current bytes, including the exact selected
bundled libpq and Pydantic core. Recorded startup, module, observed-file and
input drift lists are empty. These populations overlap; they are not summed.

**Limits:** no SQL, container, provider, prompt or full pipeline execution is
established. No model quality, complete contract coverage, deployment dependency
compatibility, migration acceptance, protected-content handling or platform
completion is earned. Python import/audit restrictions do not constitute a
native-network sandbox. This outcome confirms this precise runtime/source
selection; a change requires the applicable new evidence. It is not a landing
door or approval of a later database wrapper.

**Requested wrapper byte accounting, outside the independent verdict:** this
reviewer authored the database wrapper and does not independently approve it.
The intermediate wrapper `7f46c8839d4c58c01c46e4e7bad711c23f1645b7e953abf84f36f97afc7f0df3`
and final wrapper `f25e50af8cd912add0c89d7ec058c8e95d74d215b6a7587d3ac14c70fa84d700`
differ only in the `SELECTION_SHA` literal: `719a49350f8ceb19629ffa3d2ff808b6742f0d88333edd6d3f8085647fc4e375`
became `e8fcd51a4e598b9beff3ff3eeea01ca0779908485b9e144b3309d98db0c65842`
when the final runtime descriptor was bound. Replacing that one occurrence in
the final bytes, in memory only, exactly reconstructs the intermediate hash.
Actual initializer loading was already present in the intermediate wrapper.
No wrapper edit or execution occurred during this audit.
