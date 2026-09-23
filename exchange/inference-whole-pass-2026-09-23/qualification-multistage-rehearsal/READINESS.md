# Qualification multistage: independent disabled-instrument review

2026-09-23. Reviewer: `/root/whole_regression_review`. T0, off-cliff, static review only. I made none of the selected registry, fixture, selection or launcher. This report approves the finite disabled instrument and exact fourteen-method selection for an enabling review; it is not execution, qualification, landing, or platform acceptance.

## Exact evidence

Paths below are relative to `exchange/inference-whole-pass-2026-09-23/` unless stated otherwise. SHA-256 values were independently recomputed from file bytes.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `qualification-multistage-rehearsal/run_db.py` | 19619 | `6c65ed321fd84b0c3881c979e63649de43dac4da14c43e02603a1357676b8c43` |
| `qualification-multistage-rehearsal/SELECTION.json` | 35535 | `59d5f3c3f6496b9581943b4df79b02283adf218128d7668c3afa765d67016949` |
| `qualification-multistage-rehearsal/launcher.patch` | 3434 | `3e3355c65672f1606a1a9b79e4c8c430bbc55a234474fefb143d1513d39d772f` |
| `tests/PREPARATION-QUALIFICATION-MULTISTAGE-v1.json` | 37167 | `cb7fe30f8dee6e302be2e80e2732b787cae9a8d6fa1b81ab3da2da3452b464a8` |
| `tests/test_qualification_store_multistage_v2.py` | 54967 | `5fa4ef3f4d1ca6bd05de5434c05dc2f3946a9f75343cce9e7d83760c651066b8` |
| `tests/QUALIFICATION-MULTISTAGE-REVIEW-v1.md` | 8010 | `6a1283b1200bedb7f1235eb8fd5f4d2e402cf9656ac38a02b3b5de8e7274d8c2` |
| `BINDINGS-v8.json` | 43846 | `5a02886bda33991c280efced855ea8ea93d7e6a0934df3d7644fec76c3746dca` |
| `candidate08/qualification_store.py` | 16964 | `49ee47433e1ff8b1257c01eae0c97e325c7080713c2c033e31dc98956c2950c7` |

The fixture review above remains the substantive independent review of the retained ten methods and four added multistage cases. The v1-to-v2 fixture diff changes only `METHODS = PROPOSED_METHODS` and `load_tests` to construct that explicit suite. Both complete class ASTs, all method bodies/assertions, configuration and imports are identical. The fourteen names match preparation order and each names an actual test method. The current selector remains disabled, with no required reviews attached and an explicit unmet prerequisite.

## Selection and source boundary

All 324 structured path/hash references across the current selector and preparation match their actual bytes and declared lengths, covering 174 distinct paths. The selected module and SQL inventories and test identities are identical between selector and preparation. Canonical inventory digests independently reproduce `e4efac5598f1c109422f2be9cb6cf135093d1491ea8e0d827a6538d6aea71810` (modules) and `1581fe4170ff12eb79b3b31912c4a109f3c390c2c39c3ce1232fcb77cc2acb78` (SQL).

There are exactly thirteen whole-file module aliases, three empty package initializers, 134 ordered SQL files and fourteen unique test identities. SQL is byte-for-byte the predecessor recipe: the exact 132-file base prefix plus the unchanged qualification-store schema and fixture. No target AST extraction or product substitution is added. Relative to the original store selection, only `qualification_store` and its test alias change. The selected registry exactly matches the source08 binding's registry entry. Old store source bindings and outcome are preserved historical evidence; they do not approve the new registry.

The only launcher changes from the bound original store enabled runner are the local selector name/hash, checks changing ten identities/results to fourteen, the corresponding diagnostic text, and the required-review count changing two to three. `launcher.patch` independently reproduces the entire textual diff. The only changed operational function ASTs are `bindings`, `child` and `main`, for those specific constants/messages. Module loading, guards, runtime observation and parent lifecycle are otherwise unchanged.

## Guards and lifecycle

The runtime/preflight/Python/native dependencies remain the original hash-bound selection. Prerequisite parent and child results must both be successful and mutually bound to the selected preflight/runtime; source/runtime/tool hashes are checked before and after the run. Whole selected modules are loaded through the existing source and runtime import gates. Unselected repository aliases are refused. The run imports actual router/provider/client/run definitions under the call guard; it does not claim they are absent.

I verified each forbidden function remains a unique undecorated top-level definition at the bound location: router `build_call:162`; provider `make_anthropic_call:107` and `make_openai_compat_call:220`; client `stream_call:509`; selected runs `record_step:355`. The trace guard is installed for current and new threads before subject imports and remains through fixture cleanup. Any forbidden hit, audit refusal, unexpected live thread, changed trace/profile state, cache creation, input/runtime drift or final origin failure defeats success. The inherited audit rejects Python process/network operations and nonpermitted dynamic loading; it is not represented as a general native-network sandbox. Native libpq is bounded here by the exact fictional loopback fixture configuration and reviewed source, not by a false claim that Python socket auditing intercepts it.

I read the exact selected parent function, lines 204–370 of `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/driver-rehearsal/run_db.py`. Its inclusive trailing-newline span independently hashes to `80df4f4b0211cf2a1fbf6316c852f58bbdce03c8f6ea133ad3438edf761b7872`; the whole source is `3a47a6359a49d423d4161c0605310dc4912bfc8b21416a10d1bc63e8adbb88ef`. The launcher checks these exact bytes before compiling that unchanged parent.

The parent retains the pinned cached ARM image with `--pull=never`, unique name/owner label, one explicit loopback binding on port 9874, no host mount, and memory/CPU/PID limits. Exact container identity, image, label and port are checked before use. All 134 SQL inputs go to that owned container with `psql -X` and `ON_ERROR_STOP=1`. The child uses independently hash-verified runner bytes, the selected isolated Python, a clean environment, absent bytecode-cache path and its own process group. Ordinary work retains the 360-second parent deadline and 150-second child bound; Docker calls and startup are finite. Interruption or timeout terminates only the owned child process group, escalates if necessary and reaps it. Cleanup rechecks ownership before removing only the owned container and verifies its absence. Cleanup has its existing separately bounded commands rather than a claim that all shutdown work fits inside 360 seconds. Parent success also requires reaped child, complete SQL recipe, output hashes and clean drift/cache/interrupt records.

## Evidence correction needed before enabling

The preparation contains inherited metadata that is not current validation: `static_validation.method_identity_count` still says 10, `assertion_call_count` says 74, and the first `boundaries` entry says “Only named ten tests.” Its inherited `successor` block describes an earlier two-method amendment and says `no_subject_fixture_or_schema_changes: true`. These do not match this successor's scope unless explicitly labeled historical. The actual execution gates and inventories correctly require fourteen. My AST count of `self.assert*` calls in the complete selected test class is 127; this is a static count, not a count of runtime assertions or coverage.

I reported this discrepancy to the maker. Preserve the current preparation and attach a bound explicit correction or corrected successor before enabling. This is an evidence-description correction, not a discovered failure in test selection or runtime safeguards. Its exact successor delta must be checked with the enabling review.

## Disposition

No concrete execution-scope, guard, ownership or lifecycle defect was found in these exact disabled bytes. Enable only through a reviewed successor that binds independent source08 approval, the exact fixture review and this instrument review, resolves the preparation metadata discrepancy explicitly, and preserves all operational/test/source/SQL boundaries above. A source refusal would defeat readiness; this report cannot overrule it.

No target import, SQL, Docker, runtime or Git operation was performed. `run01` did not exist at the final static check. This does not establish that the fourteen tests pass, the batched registry is qualified, the whole worker succeeds, Q5 human follow-up is implemented, or the platform is complete. No founder reservation, activation gate, parked-package boundary or later adversarial-pass boundary changes.

APPROVED DISABLED INSTRUMENT; ENABLING REVIEW AND EXPLICIT METADATA CORRECTION REQUIRED.

## Same-session successor: metadata correction verified

Before any enabling, the maker preserved the reviewed predecessor and supplied the following exact disabled successor. This section closes the metadata correction above; the preceding observations remain the record of what was found.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `tests/PREPARATION-QUALIFICATION-MULTISTAGE-v2.json` | 37844 | `db3a790f0208d96aac9af7e35c7f9de615cbf4b3c05667dbe1ce1953cb1125d6` |
| `qualification-multistage-rehearsal/SELECTION-v2.json` | 35535 | `9d5edaa3daeec3fd718527b8daa0ad6bdf4eeb240d3bd8b67c770cef77002bc1` |
| `qualification-multistage-rehearsal/run_db-v2.py` | 19622 | `86116a372b6978f5d4dd8f6b2e1c4e130c30304ac19d853ed90f4d69167fcd2f` |

I independently read the complete three diffs and recomputed their hashes. Preparation now expressly marks the inherited validation and amendment descriptions `predecessor_static_validation` and `predecessor_successor_note`. Current validation says fourteen methods, ten retained, four added, and no qualified runtime; the current scope sentence says fourteen. It binds the preserved v1 preparation and explains this correction. Source, selected tests, actual configuration, SQL and runtime references are unchanged. Selector changes only its preparation reference. Runner changes only selector filename/hash; all seven function ASTs remain identical. All 325 structured references in the successor preparation/selector match, covering 175 distinct paths.

There is no remaining metadata objection. The exact v2 disabled runner/selector above are approved for the separately reviewed enabling-only successor, which still must bind the independent source08 approval and the two exact fixture/instrument reports. All earlier execution, acceptance and authority limits remain.

APPROVED EXACT V2 DISABLED INSTRUMENT; SEPARATE ENABLING REVIEW REQUIRED.
