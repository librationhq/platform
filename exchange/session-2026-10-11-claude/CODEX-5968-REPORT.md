Private campaign record copy of /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5968/REPORT.md. Source SHA256: a1f827d72bd1456a0494a90377175f03d37e7d50a719f96f553016306945eff0. Body below is unchanged. This is not public publication, source adoption or runtime acceptance.

# 5968 — independent review of corrected native admission and reader-witness integration

Judgment: SOURCE ACCEPTABLE for the six exact held correction files identified below, within this review's bounded scope. No new supported P0, P1 or P2 finding. The source corrections resolve 5967-F1 and 5967-F2, and S27–S30 are causally directed prospective regressions. This is not acceptance of the complete5964 candidate, execution permission, actual qualification, host attestation or platform acceptance. Every behavior remains UNRUN.

T2, off-cliff, independent report-only. The reviewer did not build these targets and wrote only under5968. Registered2026-10-23T07:39:32.398391UTC; mandatory07:54:32.398391UTC; hard07:59:32.398391UTC. Completed2026-10-23T07:46:05.435502+00:00, before the original mandatory deadline, with no reset or extension. No target import, compile to runnable code, eval, test, actual reader invocation, native/process/network/database operation, claim, adoption, selection, retry or public act occurred. The5941 failure/STOP and5935/5936 service refusals remain preserved and unaffected.

## Exact reviewed targets

All paths below are under `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5964/candidate`. INPUTS.json contains absolute paths, sizes and SHA256 identities for all32 inspected/comparison/identity inputs. The whole input set was rechecked unchanged before report publication.

| File | Bytes | SHA256 |
| --- | ---: | --- |
| staged_records.py | 23711 | fd001e497fbf3ebfe5554e3abf0f6fb11039639ce7336adf189ec4b77cc1e99a |
| test_staged_records.py | 27867 | 9faadb1d1d4d1a7ec1d08cbe745823b3875f442657cb64d01a8347ac4afa1fd0 |
| test_js_route.py | 65234 | 96ec6405c68a45005904a072f564d375cdb9cc7014937918fe1403b4ba7f8956 |
| route_bootstrap_models.py | 3895 | 6ca8363031b98db0ea5a48258203003f6b3d3054a281729b13ca9c662f92f4c8 |
| test_reader_host_models.py | 13421 | 1128e052e689ddf5a546dc1836a74f041546dbadd694bc00d42eeaaba50ea225 |
| READER-HOST-MODEL-MATRIX.json | 3238 | f55f655b767cfe63c476264401190d7596ad182784963090eb54e3a6ffbc7902 |

## 5967-F1 — corrected without admitting source text as metadata

The change at staged_records.py:153–157 removes the two substring refusals from nested_reader only. It now requires a dictionary result, string output, and truncation metadata that is absent or exactly the singleton False. True, numeric0/1, null, empty string and other values are not silently treated as false. Literal truncation-checking text inside the payload remains ordinary data.

The original-output/envelope equality, completed exit0 without a session ID, positive stable polling handle, exact request metadata, closed expected envelope, contract/payload identity and canonical serialization checks remain intact. The remainder of the normalized staged_records.py diff is empty. No payload-operation guard was removed, no preserved output is normalized, and no new authority route was introduced.

A separate data-only JSON construction over the actual12557-byte payload (SHA25610083552d4937f1bfee9aef4177099fb89377659441a4b2892e36b91248acfde) produces a13213-byte canonical envelope containing both `tokens truncated` and `Warning: truncated output`. Its SHA256 is64a1b167102ce0ccda58f52b21872c260e8fefd458e5e51cafa960b922fe0e07, using fictional B/A values. This demonstrates the exact data condition that caused5967-F1 without executing the reader or validator.

## S27–S30 — direct causal regression designs

All26 prior staged test bodies and fixture helpers remain exact after the disclosed5960→5964 label binding. Four tests and two helpers are added; the staged class has30 named tests. The setup still copies the full delivered payload, not a simplified source string.

- S27 first asserts that both literal phrases occur in the actual fixture output and that baseline admission returns the original-record identity. It then reintroduces the substring guard at the one production seam and requires the specific truncation refusal on that same fixture. The restored defect is one of the two original substring conditions, which suffices to reproduce the F1 failure; the positive includes both phrases.
- S28 first admits absent metadata, then separately admits exactly False and refuses True,0,1,None and empty string with the intended reason. Its control removes only the metadata conjunct; the same invalid fixtures then have to reach the returned record identity. Dictionary/output checks remain in the mutant. The `is False` assertion branch correctly distinguishes False from0.
- S29 first admits baseline, then clips only the preserved original output while keeping the saved envelope complete. It requires the exact output/envelope-disagreement refusal. Removing only that equality check must admit the same clipped-original fixture, demonstrating which join is responsible.
- S30 first admits baseline, then prefixes the identical space to both original output and the saved envelope. JSON values and source identity remain equal, so the specific canonical-byte check must refuse it. Removing only that guard must admit the same noncanonical fixture.

Each mutation seam occurs exactly once. The original sources and all four text-mutated sources parse as nonexecuting AST. No candidate function or test was called, and AST validity does not establish that any test passes. The helper's future exec/compile operations are test source, not actions performed by this review. STATIC-OBSERVATIONS.json records the exact four derived source identities and guard substitutions.

## 5967-F2 — standalone population shape now agrees

The only normalized change in test_js_route.py is line724: the standalone runner now reads `populations.wrapper_bridge.required_cases`. That is the same object/list shape used by the aggregate runner. All48 wrapper test definitions and their fixture methods are unchanged. This closes the source interface mismatch; actual alignment with the final combined matrix remains a separate integration obligation, because that matrix is outside this review.

## Original21 file witnesses remain a separate population

The entire test_reader_host_models.py was reconstructed byte-for-byte from5961/candidate/test_reader_models.py by adding the disclosed two-line header, renaming ReaderModels to ReaderHostModels, and changing method prefixes test_LR to test_RH. No other byte differs. The source original is13251bytes/SHA256d4088d814caf6031687f3fc23fd0705caa97aea88227981cb309ef0bb5c93f17.

The21 actual RH method names match the separate matrix exactly; its mapping, count and original-source identity are correct. Actual temporary-file cases, symlink/open/read observations, canonical vectors and injected fault witnesses are retained. These are not all pure host observations: several patch OS operations or test guards. Their existing either-refuse-or-preserve-the-exact-buffer alternatives remain unchanged. The header and matrix explicitly disclaim general host qualification.

The new aggregate SPECS entry uses a distinct module, class and population key: reader_host_files/test_reader_host_models.py/ReaderHostModels. RH names do not collide with the existing R, LR or S prefixes. Aggregate census enforcement still requires each population's complete exact list, a globally unique complete union, and testsRun equal to that union. Errors, failures, skips, expected failures and unexpected successes all prevent acceptance. The original file witnesses are therefore preserved as obligations rather than silently replaced by incoming deterministic models.

## Aggregate diagnostic integration and remaining reconciliation

The only aggregate changes beyond the root label are the separate RH population and a stderr JSON record carrying `modules['reader'].READER_EVIDENCE`, under schema fictional-reader-model-evidence/v1. Its wording distinguishes deterministic file/descriptor models from the retained real temporary-file witnesses. The six-key stdout result contract is unchanged.

The incoming5966 reader model implementation, incoming5965 loader corrections and final combined matrix were expressly excluded from this task. Before whole-candidate review or use, root must reconcile the exact incoming ReaderModels class and its READER_EVIDENCE export with this aggregator, confirm the export is JSON serializable and contains the intended traces, and bind the complete four-population matrix including48 wrapper,30 staged and21 retained-file names plus the final independently checked deterministic-reader population. The per-population and total counts must be derived from those final bytes; this report does not supply or certify that final total.

The diagnostic write is outside the aggregate exception handler, following the existing wrapper-diagnostic pattern. A missing export or serialization/write failure can therefore prevent the final JSON output and produce a failing child outcome; it cannot produce a truthful completed PASS through that path. This review does not excuse such an integration defect. The final source reconciliation and actual evidence review must establish the successful diagnostic path. The volume and runtime cost of full traces are unmeasured, as are the final aggregate's execution time and fit within its resource limits. No assumption that raw stderr fits a tool-output or transfer bound is made here.

## Custody, source identity and authority unchanged

capture_js.py and js_evidence_bridge.py compare exactly with5962 after the six and three respective5960→5964 label substitutions. The complete capture main() tail matches5872 byte-for-byte:10224bytes/SHA25686f882a7dd984850802a00e9d8765b4279ac2a18be26317f317be15c267a0bd0. The unchanged5504 core remains12358bytes/SHA256ae61b449e54da9c4ce154217fa8c870925c1e9cb96cf5f372f4969c2e1c78d0c. Both5954 fixture helpers are byte-identical. No child/process-custody API was introduced by the corrections, and the known trusted Python hash-then-import seam is not promoted to same-buffer host attestation.

The staged evidence chain remains the source-reviewed sequence of genuine external authority, Phase A selection and actuals, admission, separate Phase B selection and original evidence. The fixed5864 lifetime, replacement-triplet-1 and replacement-1-* identity for route-bootstrap, and original Node/JS attempt identities remain unchanged. Source recutting cannot renew them. Local file shapes and hashes continue to bind external judgments rather than authenticate a founder, host, unused allowance, continuing owner or successful outer tool completion. No correction here relaxes those judgments or changes the prior stopped attempt's disposition.

## Method and handback

I read the full six held targets, preceding5967 report, correction/rebinding records and current fixed reader source/contract. Complete normalized diffs were inspected for the five5962 native/test originals and the5960 aggregate. Data-only comparisons checked the original21-file-witness reconstruction, class names and matrix mapping, inherited-method preservation, exact source/payload identity and core/helper/main equivalence. Seven Python sources and four textual mutants were inspected as nonexecuting AST. All32 input identities remained unchanged at the final recheck.

One review helper initially assumed nonexistent5954/candidate helper paths and failed before writing the input manifest. An rg filename inventory located the actual5954 root paths; the corrected data-only identity check succeeded. This was an inspection-path mistake, not a candidate execution, permission refusal, test result or workaround around a stopped invocation.

This completed review closes the two named source findings for these pinned corrections only. The exact final combined candidate still needs its planned independent ordinary/bypass review, remaining source/evidence reconciliation and any required authentic source adoption and fresh exact execution authority. REPORT.md and FINAL.md are identical. STOP: no follow-on task is armed by this reviewer.
