# Independent successor-runtime preflight readiness

2026-09-19 · T0/off-cliff · reviewer `runtime_preflight_review`, author of the
archive review but none of this implementation. Static review only; no target
imports, native loading, installation, database or preflight execution here.

**No material readiness defect found. The exact frozen instrument is ready for
the root hand's bounded no-database execution. This is not an observed pass.**

| Reviewed artifact | SHA-256 |
| --- | --- |
| `preflight.py` | `4b7d6fafca559e64853066911f1dff4267b03678c73f659aa99658eae3395955` |
| `RUNTIME.json` | `8160b38841ae8d1a591502d952d1e320e721cb686d1be9bd44473cc2bb10ac4a` |
| `RUNTIME-PREPARATION.md` | `b06452bcd1ff0b0203e20df068260a13fb077e0581b83b7d3a3c8ed0e72badac` |

I read the complete new preflight and preparation, its finite manifest,
necessary actual contracts/parser source and selected import closure, plus
Pydantic's initialization, version/core import and plugin/schema-validator paths.
All 279 bound files, seven wheels and the interpreter rehash correctly. The
seven local module bindings agree with file hashes; the three package
initializers are actual empty files. Static AST comparison to reviewed
predecessor `f7253636…` confirms only `load_manifest`, `install_import_gate` and
`child` changed, with `validate_contracts` added. The parent lifecycle and
native-image helper are unchanged.

Independent installed-tree comparison found 250 non-RECORD wheel members
byte-identical, 264 verified installed RECORD digests, and 271 selected files.
Only INSTALLER and empty REQUESTED files were added to the wheel contents.
Seeded pip is present but outside the selected import closure. The manifest
adds pyvenv.cfg and seven local files, without selecting pip or FastAPI.

The source-only gate verifies snapshots before execution, refuses bytecode and
unbound file origins, and retains explicit stdlib/site paths. Local packages and
modules are mapped to their exact files; neighboring repository files cannot
execute through the gate. Pydantic initialization checks the actual core
version. Its inspected plugin loader returns before metadata discovery for
`PYDANTIC_DISABLE_PLUGINS=__all__`, which the gate sets before model creation.
This keeps real native validation while disabling optional plugin discovery.

The new checks use the actual `runs.parse_response` and contract classes with
shared type identity. They construct the eight model classes and inspect their
configuration; they do not instantiate and exhaustively test every claim type.
The fixed cases exercise a valid U1 JSON-mode round trip, actual frozen-instance
and raw-model ValidationErrors, invalid raw/extra-field classification, allowed
model decline, refusal of a model-supplied runner cause, and the selected U7/U8
field validators. The U8 case also checks its specific refusal kind. No parser,
model, validator or source-fence implementation is substituted; `record_step`
and its SQL are never called.

The unchanged `native_images` helper still works after psycopg loading and
before Pydantic imports; it does not load Pydantic implicitly. After actual
validation the child separately requires the bound Pydantic-core image, in
addition to bundled libpq. All 13 selected native files remain bound. The
future database wrapper must independently require that core image after its
subject imports.

The parent preserves exclusive output creation, exact child source delivery,
`-I -S -B`, fresh absent cache prefixes, minimal environment, the 30-second child
timeout and reaping, durable output hashes, drift checks and interruption
reporting. The explicit signal cutoff remains after child completion and
observations; later signals stay blocked through immediate finalization/exit.
`run01/` and the parent cache prefix were absent at review.

These are source/runtime smoke checks, not model-quality or comprehensive
contract acceptance. No SQL, provider, prompt construction, full pipeline,
protected-content or landing qualification follows. Python audit restrictions
are not a native sandbox, and trusted Python/macOS components do not become a
whole-host hermetic boundary through this review.
