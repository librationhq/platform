# Pipeline dependency acquisition — 2026-09-19

T0/off-cliff, preparation only, author `/root/import_authority_audit`.
**Seven packages are proposed for a fresh local runtime; none was installed or
imported.** The earlier qualified runtime and all product/canon/Git files remain
unchanged. No database, provider or application was run. Scratch ownership is
`/private/tmp/libration-pipeline-runtime-wvhm0djd`; `SCRATCH.txt` records it.

## Actual acquisition and selection

Two approved network acquisitions used the existing Python 3.12.14 pip tool with
`PIP_CONFIG_FILE=/dev/null`, `-I -B`, `--isolated`,
`--disable-pip-version-check`, `--no-cache-dir`, `--only-binary=:all:`, and the
explicit index `https://pypi.org/simple`. No source builds or target imports ran.
The first downloaded only `fastapi==0.141.1` with `--no-deps`; it exited 0.
The second resolved/downloaded `pydantic>=2.9.0,<3`; session 69791 exited 0.
The two `acquisition-*.txt` files retain the actual pip output.
Wheel destinations were explicit; pip's transient temporary directories were not
bound or inventoried. This is not a claim that acquisition wrote only inside the
owned scratch. A later installer should set its temporary directory explicitly.

FastAPI's downloaded wheel metadata requires `pydantic>=2.9.0`.
`FASTAPI-METADATA.json` preserves its complete requirements. The stable v2
selection actually returned by the resolver was:

| Package | Version | Purpose |
| --- | --- | --- |
| pydantic | 2.13.5 | Actual contracts and validation |
| pydantic-core | 2.46.5 | Exact version required by Pydantic |
| annotated-types | 0.8.0 | Satisfies Pydantic's `>=0.6.0` |
| typing-inspection | 0.4.4 | Satisfies Pydantic's `>=0.4.2` |
| typing-extensions | 4.16.0 | Meets the tightest selected bound, `>=4.15.0` |
| psycopg / psycopg-binary | 3.3.4 each | Reuse the already selected driver wheels |

All seven package versions satisfy their inspected ordinary runtime metadata
requirements for Python 3.12/macOS. Pydantic's email/timezone extras are not
selected. Psycopg's binary extra is selected explicitly. This is dependency
metadata compatibility, not application compatibility or provider qualification.

`INSTALL-PLAN.json` names all seven exact wheel paths, full SHA256 hashes,
Requires-Python/Requires-Dist, the unchanged interpreter digest, and the prior
runtime manifest binding. The three old driver/typing wheels were only rehashed
and their metadata read; none was copied. The newly downloaded typing-extensions
wheel is byte-identical to the old one, and the plan reuses the old path.
`requirements.proposed.txt` supplies exact versions/hashes for a later reviewed
offline, no-dependency-resolution installation. It has not been executed.

FastAPI is metadata-only and excluded from the install plan. Starlette,
annotated-doc, Uvicorn, Procrastinate and HTTPX are unnecessary for the seven
selected pipeline persistence tests and were not acquired by this preparation.

## Archive and native evidence

The stdlib-only `inspect_wheels.py` inspected all six downloaded archives and
wrote `WHEEL-INSPECTION.json`. It verified 197 hashed RECORD members across 203
files: 137/142 in the five Pydantic-closure wheels, plus 60/61 in FastAPI. Each
RECORD itself is the sole unhashed member of its wheel. Member sets and sizes
agree; there are no duplicate members, unsafe paths, symlinks, special files,
startup `.pth`/sitecustomize/usercustomize hooks, or bytecode in these archives.

**The inspection correctly ended with “Archive requires further review”:**
FastAPI contains a console-script entry point `fastapi = fastapi.cli:main`.
That observation is preserved, not converted into an all-clear. FastAPI is
excluded from installation; the five selected Pydantic-closure archives contain
no entry points. The inspection script and its complete JSON remain unchanged.

The sole native member among the newly downloaded wheels is
`pydantic_core/_pydantic_core.cpython-312-darwin.so`, SHA256
`99f6e390f31a425535161fdb7720ee26643331b08732ba2509bb885a412f2e61`.
Its wheel is tagged `cp312-cp312-macosx_11_0_arm64`. The member was copied only to
the owned `native-inspection/` directory for static inspection. `file` identifies
ARM64 Mach-O. `otool -D` identifies the `@rpath` name as its own dylib ID; the
remaining `otool -L` dependencies are `/usr/lib/libiconv.2.dylib` and
`/usr/lib/libSystem.B.dylib`. `NATIVE-INSPECTION.json` preserves all three commands,
exit-0 outputs and empty stderr. The extension has not been loaded.

These checks establish archive consistency and selected static metadata, not
independent upstream authenticity, absence of malicious behavior, or a complete
runtime/native sandbox. Package initialization and dynamic discovery still need
review; actual module/native origins and authentic contract validation need an
owned bounded preflight after a separately approved installation step.

## Handoff

Root must review this selection and independent archive findings before creating
or installing the successor environment. Bind installed files and native origins,
then prepare/review the smallest no-database validation preflight. Preserve the
old runtime and previous evidence. No model quality, test pass, full pipeline,
protected-storage, landing or real-use claim follows from this acquisition.
