# Installed runtime and preflight preparation — 2026-09-19

T0/off-cliff, author `/root/import_authority_audit`. Root performed the reviewed
offline installation and reported exit 0; `install.txt` records the exact seven
versions. This assignment performed static verification and authored only this
note, `RUNTIME.json`, and `preflight.py`. **The new preflight has not run.**

## Installed bytes

Against the seven exact wheels in `INSTALL-PLAN.json`, all 250 non-RECORD wheel
members match installed bytes. Each installed RECORD names exactly its wheel's
members plus INSTALLER/REQUESTED; all 264 non-RECORD installed hashes/sizes match.
There are 271 selected installed files, no extra files within their package or
metadata roots, and no symlinks. The old runtime was read only and remains separate.

`RUNTIME.json` binds those 271 files, the new pyvenv.cfg, and seven local module
files: three real empty package initializers, selected typed tenancy/source fence,
public contracts, and selected case-access runs. Total: **279 bound files**, plus
seven wheel archives and the unchanged Python 3.12.14 binary identity. Seeded pip
is present in the environment but excluded from selected runtime imports. The
manifest retains the old helper keys and adds the actual Pydantic-core path,
finite module map and explicit plugin setting.

Thirteen native files are bound: twelve unchanged driver binaries/libraries and
the selected Pydantic core. The driver static dependency map is carried from the
previous manifest because these wheel/installed bytes match; the new core's static
inspection is in `NATIVE-INSPECTION.json`. Runtime image observations are still
owed. These are not whole-host or native-code sandbox claims.

## What the proposed preflight does

The runner is derived from the fully reviewed prior preflight
`f7253636627d0cae444137f83d94ccdfead7955494b50b471ccaed50a97d1d54`.
Static AST comparison shows its parent lifecycle, deadlines, interruption cutoff,
reaping, drift, flags, module-origin inventory, action audit and native-image
enumerator are unchanged. Existing function changes are confined to
`load_manifest`, `install_import_gate` and `child`, plus the new
`validate_contracts` function; paths and exact versions also change.

- The parent keeps the existing isolated `-I -S -B` child, 30-second deadline,
  exact source snapshot, durable output/hash records and reaping. No service or
  database is started. The audit hook refuses Python network/process actions;
  it is not a native sandbox.
- The gate retains verified source-only imports and explicit stdlib/site paths.
  Its finite local module map admits the seven bound files without adding the
  repository to module discovery. Actual empty package initializers execute;
  no neighboring module, prompt or provider is admitted.
- `install_import_gate` sets `PYDANTIC_DISABLE_PLUGINS=__all__`. Root approved
  this explicit rehearsal boundary after reading the actual loader. Static
  source shows this setting returns before entry-point discovery. No selected
  wheel declares plugins, and real validation is retained. This prevents the
  optional loader from discovering pip or ambient added distributions.
- The child verifies all seven distribution versions, actual binary psycopg,
  real contracts/parser type identity, construction of all eight claim types,
  a valid fictional U1 round trip, actual ValidationError/frozen behavior,
  invalid raw/extra-field refusal, permitted model abstention, rejected runner
  cause, and two actual U7/U8 field validators. The nine named observations are
  smoke checks of this source/runtime combination, not comprehensive contract
  or model-quality acceptance.
- `native_images` remains callable after psycopg import before Pydantic is
  loaded. After actual model/parsing checks the preflight separately requires
  `required_pydantic_native` in the observed images. The future database wrapper
  must make the equivalent check after its subject imports; it must not import
  Pydantic as an implicit side effect of native enumeration.

The selected runs module is imported but `record_step` is never called here.
There is no SQL, provider, prompt construction, source-minimization amendment,
full pipeline or protected-content qualification claim.

## Handoff

All file/wheel/interpreter bindings were rehashed with zero mismatches after
preparation; both Python files were parsed statically, without target execution.
`run01/` does not yet exist. Independent readiness review and root's complete
source read remain prerequisites for the first execution. Helpers preserve
`load_manifest`, `require_flags`, `install_import_gate`, `module_origins`,
`native_images` and `drift` signatures for the database wrapper.
