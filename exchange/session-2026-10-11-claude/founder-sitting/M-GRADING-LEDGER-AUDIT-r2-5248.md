Saved 2026-10-17T02:48:54.449982+05:30 — maker5248 round2, source prepared/all tests UNRUN; original body SHA256 145eb754acc521c5cd13e7721972098954a0c593d564c2a898683112ce8d1a9e.

5248 round 2: the bounded additive Ledger.audit_snapshot source and 17 focused test methods are prepared. All tests are UNRUN. This is a maker report, not independent approval or runtime qualification.

T2, off-cliff, STATIC ONLY. I acted as a fresh delegated maker without assuming continuity with the earlier 5248 maker. Root retains sole runtime authority and STOP. W denotes /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16; prototype denotes W/isolated-grading-prototype. MAIN HEAD observed: 9bcf98d6cc5c2dea2cd2e467c443f2c76d66e85b. Prototype HEAD observed: bf73e788baeb9a8a785c696115b9cd5a3421c05e. No fetch or current remote-state claim.

Observed constitution pin output: CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a". Computed VISION_SHA256: 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21. THE LAWS remain binding; canon, vault and existing authorization were untouched.

Accepted interface: Ledger.audit_snapshot(*, expected_prefix_seq=0, expected_prefix_chain_sha256="0"*64). It validates exact integer 0..4096 and exact lowercase Hex64; zero requires the zero chain. The existing serialized guard encloses one existing transaction. Private _load optionally checks the requested sequence/hash while retaining its complete schema, hash-chain and semantic reconstruction. A matched ancestor does not stop later validation. Missing or mismatched ancestry raises public_test_ledger_refused through LedgerError. Existing callers supply no prefix and retain their reconstruction path.

The result is newly allocated immutable bytes using sorted compact ASCII stdlib JSON with allow_nan=False and a checked 5 MiB encoded-byte ceiling. Its exact closed keys are schema, plan_raw_hex, plan_sha256, request_digest, seq, chain_sha256, admitted, revoked, reserved, actual, calls, evidence, low_level_terminal_sha256, low_level_published. Schema is grading-public-test-ledger-audit/v1. Boolean/null values retain their types. Exact frozen plan bytes, recomputed plan hash, request digest, checked chain, original reconstructed completion records and accounting maps are retained. Nested closure follows the existing checked plan/event/evidence reconstruction. Valid low-level staged/published state is observed rather than refused solely for existing; the future coordinator must apply integration policy. Matching ancestry alone supplies no release authority.

Actual source changes: grading/ledger.py adds the json import, AUDIT_MAX, private optional _load prefix instrumentation, and audit_snapshot. The focused ledger patch has 35 added lines and one replaced signature line. No other existing Ledger method AST changed, including snapshot and its return shape. No recursive public Ledger call, separate unchecked SQL reader or new mutable public state was introduced. New tests/test_ledger_audit.py reuses existing fictional LedgerTests constructor/helpers through a module reference without inheriting or rediscovering the old tests.

Tests-first source preparation is recorded in W/5248/round2/TESTS-FIRST.json. At that checkpoint the original ledger hash still matched the required pin and the new test file already had its final hash. It remained unchanged during implementation. The original pinned Ledger lacks audit_snapshot, so calls are expected to fail before implementation; this is causal source reasoning, not an executed RED. No commit was made, so this checkpoint does not claim committed red/green history.

The 17 authored methods cover closed immutable canonical bytes and original plan/flags; completion originals/totals and restart; uncertain versus not_sent accounting; ancestral prefixes after later append/restart; checked row chains including an interior reservation event; wrong/missing prefixes; type/domain edges; later semantic corruption; later hash corruption; schema damage; valid low-level terminal/publication observability; revoked unpublished aggregate observability; encoded-size bounds; one transaction without public recursion; reentrant audit preserving the owner permit transaction; failed-BEGIN/closed-instance boundaries; and COMMIT denial without returned audit bytes. The size witness uses the fixed 5 MiB constant plus a controlled smaller ceiling around actual encoded bytes to isolate its boundary. It is not a maximum-size provenance fixture. These are authored tests, not passes.

Static evidence executed: standard-library AST parsing of the modified ledger and new tests; AST comparison of existing Ledger methods; text diff generation; SHA256 correspondence checks. All seven pre-existing test files match their original SOURCE-PINS entries byte for byte. Existing contracts.py, basis.py and observe.py match their source pins. AUTHORIZATION.md retains its original hash and remains untracked. Final prototype status is modified grading/ledger.py, existing untracked AUTHORIZATION.md, and new untracked tests/test_ledger_audit.py; no other prototype edit is reported.

Read scope: whole round 2 brief, independent 5251 clearance, exact 5248 amendment, 5248 READ-PINS, 5234 SOURCE-PINS, staged authorization, local AUTHORIZATION, original ledger.py, test_ledger.py, basis.py and contracts.py. Read relevant observe.py interfaces at lines 1–100 and 196–214 plus its symbol inventory. Inspected the three fixtures explicitly referenced by test_ledger.py as public JSON shapes; initial raw fixture output was truncated, so no full semantic fixture review is claimed. Read MAIN door, AGENTS, Codex adapter and Vision; constitution Card first and lines 1–132 plus pin matches. Initial current-workspace door and constitution lines 1–150 were also read. READ-PINS.json records byte pins and actual extents. No full doctrine/history or vault reading is claimed; no session instrument ran.

Labeled SHA256 entries:

- BRIEF_SHA256: 1fedc8f4cfe9482de4e7aa6c9db478c33007e9e95f9eda3e5cb87168c6d7f306
- INDEPENDENT_CLEARANCE_SHA256: 0d33039d1f5f4b965323a6a3de4810a3a6b77b76b7d215eb5d3783e74ecc4c2b
- AMENDMENT_SHA256: 3e5c254e34e61c6e312a70b63675151277e43bd7bc40bd974e4e0112369865d1
- STAGED_AUTHORIZATION_SHA256: 27e8d0355537003d67c70a4b2240cabca723ff70910b27bf766330477b15f7cb
- LOCAL_AUTHORIZATION_SHA256: 854935cc263cd8cdc5ba470d54f8e264e3a24dd551a755d43ed3bbe4f3d946df
- ORIGINAL_LEDGER_SHA256: 52e01341050497f413c40061332c9ee66829af9621aad6df51322de9512cc401
- PREPARED_LEDGER_SHA256: 236750e261895d04e45e77dfab30349427512b6d7e7a6c31f475a541c5f9af27
- ORIGINAL_TEST_LEDGER_SHA256: 42db70bb68ecb17de1c397509361cce85b17658af68c6743d9ce9d6b26470fdf
- AUDIT_TEST_SHA256: 50f27281c6fdc87e8d830a81713d2c7903f4fcb41e324cda5f826324ef2415be
- TESTS_FIRST_SHA256: d05942dfe956aaf281235e0973e7533e67bab393cfef27b6715132bcaba988e8
- READ_PINS_SHA256: ca07b61d2a750789f5aedc1ef45414ac65c37b9710fea7a7ac1ef3029681df92
- STATIC_CHECKS_SHA256: 1dc6055492c2fcdf89930bd9d1c20fb6712780fa2089e5189dffdc66a4aa876d
- FOCUSED_PATCH_SHA256: 5636ebc5a09fe9bc24279a484dc57b013daba2f59b164e26cba6b471202b3103

Changed artifacts under W/5248/round2 only: ledger-original.py.txt, READ-PINS.json, TESTS-FIRST.json, LEDGER.patch, STATIC-CHECKS.json, FINAL-TEXT.md and ARTIFACT-HASHES.json. The artifact manifest hashes the other artifacts and the two prepared source files, omitting its own digest. This complete returned report is identical to saved FINAL-TEXT.md.

No tests, project imports/helpers, SQL, provider/signing/guest execution, process fixtures, resource probes, dependencies, network, account/spending/host changes, publication, commit, concealed/protected material or subdelegation occurred. Static scripts used standard-library text/AST/hash operations and finite local Git metadata only. No coordinator, signer or front door was implemented. The prior 154 qualified methods remain prior root evidence; runner25 remains UNRUN here. Real custody, isolation, provider trust and platform acceptance remain unqualified/not_assessed.

Next concrete action belongs to root: obtain independent source/spec review of this exact prepared patch and its focused tests, then perform affected regressions only after runner and its outer instrument qualify under root's separately authorized serial interval. No runtime permission follows from this report.

Recorded stop: bounded static maker preparation complete; no further action or runtime is armed by this worker. Root retains STOP.
