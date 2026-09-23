# Independent archive and installation-readiness review

2026-09-19 · T0/off-cliff · reviewer `runtime_preflight_review`, not the
acquisition author. Static archive/metadata review only. No packages installed,
imported or loaded; no database, provider or application execution.

**No material archive or selection defect found. The seven exact selected
wheels are ready for a fresh, separately owned offline installation with hash
enforcement, no dependency resolution, no source builds and no compilation.**
This is installation readiness, not runtime execution approval or a test pass.

Reviewed packet bindings:

| File | SHA-256 |
| --- | --- |
| `README.md` | `e8be1a078d1700b28f41432002acc66abd689ce30468b21be3cb80f4d4e4eb07` |
| `INSTALL-PLAN.json` | `ccf69345fe1900c9ec2cd1716acc9df12aadc19ffe1496b382a54362019f541e` |
| `requirements.proposed.txt` | `d3d16828d795a35e0b7ef27562ef07873f360f973d6d78aeb0b4f98498b5d8eb` |

I read the complete plan, README, requirements, acquisition outputs, inspection
script and FastAPI/native metadata records. Independent stdlib-only inspection
of the actual archives confirmed every selected wheel SHA-256, Name, Version,
Requires-Python and Requires-Dist against the plan. The bound Python executable
and prior runtime manifest also match. All three reused wheel paths/hashes
match the prior manifest; the newly acquired typing-extensions wheel has the
same bytes as the reused one.

The seven selected wheels contain 257 files, with 250 verified SHA-256 RECORD
members and exactly one unhashed RECORD file per archive. Member sets and sizes
match; there are no duplicate members, unsafe paths, symlinks, special files,
startup hooks, bytecode, entry points, wheel scripts or cross-package file
collisions. Tags are `py3-none-any` or
`cp312-cp312-macosx_11_0_arm64`, consistent with the selected Python 3.12 ARM64
runtime. The selection contains 13 native files: the 12 previously selected
psycopg-binary members and one Pydantic-core extension.

The actual FastAPI 0.141.1 metadata requires Pydantic >=2.9.0. The chosen
Pydantic 2.13.5 requires exactly core 2.46.5, annotated-types >=0.6.0,
typing-extensions >=4.14.1 and typing-inspection >=0.4.2; the selected versions
satisfy these, including typing-inspection's tighter extensions >=4.15.0.
Psycopg's Python-3.12 typing requirement and explicit binary extra are satisfied.
No applicable ordinary runtime dependency is omitted. Optional email, timezone,
pool, development and test extras are not selected. Every exact version/hash
in the requirements file agrees with the seven-package plan.

FastAPI remains metadata-only. Its actual archive has 61 files/60 hashed RECORD
members and the console entry point `fastapi = fastapi.cli:main` (its GUI section
is empty). This explains the preserved inspection's further-review result; it does not affect
the seven selected archives, which have no entry points. Excluding FastAPI also
means this selection does not establish an operational FastAPI application.

I independently parsed the Pydantic-core member's Mach-O header/load commands:
ARM64, macOS minimum 11.0, its own `LC_ID_DYLIB` at the recorded `@rpath` name,
and only `/usr/lib/libiconv.2.dylib` and `/usr/lib/libSystem.B.dylib` as load
dependencies; no `LC_RPATH`. Both archive member and static-inspection copy
hash to `99f6e390f31a425535161fdb7720ee26643331b08732ba2509bb885a412f2e61`.
The extension was never loaded.

Use the exact local wheel paths/hashes with `--no-index`, `--no-deps`,
`--require-hashes`, `--only-binary=:all:`, `--no-compile` and an explicit owned
temporary directory. Preserve the old runtime. Installed-file binding and a
separately reviewed bounded preflight must establish actual import/native
origins and contract behavior afterward.

Archive consistency and publisher-supplied RECORD integrity are not independent
upstream authenticity, a malicious-code audit, application compatibility or a
hermetic/native security boundary. Package initialization and dynamic discovery
remain for runtime preparation. No provider, protected-storage, whole-pipeline,
landing or real-use qualification follows from this review.
