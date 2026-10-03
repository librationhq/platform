# L12-A2 composition and capture — independent source door

## 1. Verdict

REFUSED FOR SOURCE READINESS pending two finite corrections, AS-F1 and AS-F2 below. The thirteen approved bindings, exact output set and core composition/history ordering are supported. No copy, projection, candidate, import, helper render, runtime, gate or CI is authorized or performed by this verdict.

B is the different checker of F's composition source. B's separate seven L12-B profiles remain frozen for D; they are not approved here. T0/off cliff. Requested model: GPT-6.1 Sol High; serving telemetry unavailable. Static review completed 2026-10-03 02:49:49 UTC. Root adjudicates actual source and later firing. No new custody or archive permission follows.

## 2. Complete subjects and identities

All locators in this table are relative to exchange/session-prepared-2026-09-25. All files were read completely; Python was inspected as text/AST only. No subject was imported or executed.

| Subject | Bytes | SHA256 |
| --- | ---: | --- |
| briefs/CODEX-L12-A2-COPY-SOURCE-INDEPENDENT-DOOR-2026-10-03.md | 3750 | 730a2d10a26985854483c15aab0aadbf15c85f43eee8f8b7a4125451820f5a39 |
| makers/CODEX-L12-A2-COPY-COMPOSITION-2026-10-03.md | 4999 | e4546ab03170be81404065ee7099292b078f4e6617ae80baa0b2a1673930df92 |
| scripts/l12-a2-copy-composition-2026-10-03/SOURCE-MANIFEST.json | 836 | 528ec4033fec6dcad652f19e217ce8f9646b5ac97698f54b68e525d6d64f81c7 |
| scripts/l12-a2-copy-composition-2026-10-03/compose_a2.py | 28602 | 999a55b54a48c54a25c9bcfbbe5a43a03319c36a00ffcf8481c967c1beeb76f0 |
| scripts/l12-a2-copy-composition-2026-10-03/capture_a2.py | 9293 | 563e830bc6311a62bb1873e00b9039185f83497e2581a25907ea9dec07b64979 |
| scripts/l12-a2-copy-composition-2026-10-03/INPUTS-TEMPLATE.json | 13739 | 708f0f2b2577778edf76f9126375618293aeca9bc3016fa2282fade867653f02 |
| scripts/l12-a2-copy-composition-2026-10-03/PROVENANCE-TEMPLATE.md | 1262 | 1edcb8656e4123ea09744d1915f29842f88a6d46312aed0a974e6ecbeccf5f77 |
| scripts/l12-a2-copy-composition-2026-10-03/CONTRACT.md | 9428 | 39f860856a9ea4c426c0c76f1f77b9c19cf4673d5f497eebfe3afa453a976ce0 |

The manifest is an index, not independent acceptance. The earlier complete thirteen-profile door remains 16402/a2b17d410aff60915d4a9445903a5c0946da83ff944785ed5e76c97bd15e03a6 at doors/CODEX-L12-A2-PROFILES-INDEPENDENT-DOOR-2026-10-03.md. Its privacy/absence review and qualified thirty-control helper results are retained; neither was rerun.

## 3. Required finite source corrections

### AS-F1 — P1: bytecode writes are outside the declared input/output closure

Evidence: capture_a2.py76–77 constructs the child argv as interpreter, -I, -S, composer and arguments; compose_a2.py395 and capture_a2.py59 require isolated/no_site flags only. Both scripts import their standard-library dependencies at module entry. CONTRACT.md's two literal entries likewise omit -B. No code sets or requires dont_write_bytecode.

The new contract and code agree on this omission; agreement does not preserve the earlier qualified bytecode-suppression discipline identified by root. -I and -S do not prohibit Python bytecode cache writes. On a writable import location with a missing/stale cache, standard-library imports can attempt cache creation outside the forty-five payload files and fresh capture home. This review does not claim any cache was actually written or any host location is presently writable.

Consequence: the fixed entries do not establish the advertised bounded write footprint. Binding an interpreter, projection or candidate later cannot add -B to the hard-coded child argv; an isolated parent alone does not transfer that flag to a newly launched interpreter.

Minimal cure: coherently require -B at both literal parent and child entries, include it in the actual child argv, and validate sys.dont_write_bytecode or sys.flags.dont_write_bytecode in both entry contracts. Keep -I/-S. Update the two source identities, template binding hashes, manifest and literal contract together. Do not add a new cache permission or rely on existing cache presence. Normal future startup review must bind the exact interpreter and complete admitted import closure separately; -B does not prove arbitrary-code containment.

Falsifiable acceptance: static argv and entry checks require bytecode suppression; the later separately authorized one-shot receipt records that exact argv and qualified startup flags. Missing suppression refuses the entry and no fallback executor is selected. No cache trial is required or authorized now.

### AS-F2 — P1: fatal whitespace-check results can be followed by capture exit0

Evidence: native_git returns its actual returncode in entry at capture_a2.py49–55 and refuses only timeout/OSError through need(not failed). Tracked log --check at124–125 and each new-file --no-index --check at131 append the entry without any returncode validation. Later output reads and ACTUAL-OUTPUTS.json publication at132–142 can succeed, then main returns0 at143.

Counterexample established from control flow, without execution: tracked --check returns128; its stdout/stderr/result are captured; all later native operations and output reads succeed. Nothing tests that128, so ACTUAL-OUTPUTS and capture exit0 follow. The same applies to a fatal no-index --check status or negative signal return. This contradicts CONTRACT.md's native-failures-stop requirement. Retaining the bad code in a JSON list does not make the parent outcome a stopped native sequence.

Minimal cure: freeze an explicit command-specific accepted status table and enforce it immediately after each whitespace-check receipt. Preserve legitimate whitespace diagnostics exactly; do not normalize them, repair the candidate or treat them as a hook verdict. The reviewed no-index/check family must distinguish legitimate 0/1/2/3 diagnostics from actual fatal/signal failure; tracked --check needs its separately stated applicable whitelist. This review does not invent an undocumented universal nonzero-success rule. Reject statuses outside the reviewed command-specific range before subsequent accounting can claim capture success.

The existing non-check rows already require status0, tracked diff0 and nonempty new-file diff1. Retain those predicates. Whitespace evidence may still require independent disposition even after its command terminates in an allowed diagnostic state; an allowed diagnostic code is not a clean whitespace finding.

Falsifiable acceptance: after source cure, each relevant call has an immediately reached whitelist predicate. A fatal128 or signal result remains preserved in its native receipt, stops the sequence, yields nonzero parent outcome and cannot create a successful ACTUAL-OUTPUTS/capture receipt. Legitimate allowed diagnostics stay byte-exact for root review. No Git failure injection or runtime is authorized by this source door.

These are ordinary engineering corrections, not founder policy questions. Future binding qualifications below remain required, but are not substitutes for these source cures.

## 4. Supported static bindings and closed sets

AST literal inspection extracted compose_a2.FIXED, BINDING_KEYS and capture_a2.EXPECTED_PATHS without importing either file. FIXED equals the complete template immutable object. IDs are exactly1–13, source paths are unique and the capture output list equals the composer's thirteen source paths plus the fixed provenance and log paths.

Every one of the thirteen actual profile and thirteen actual detached approval files was reauthenticated by full raw size/SHA against the frozen template; all26 matched. Their exact source/destination/profile/main bindings and checker B_l12_independent matched the retained independent profile review. No new privacy scan, source-policy review or helper test was substituted.

| Quantity | Independently checked value |
| --- | ---: |
| source rows | 13 |
| full raw source bytes bound | 394613 |
| full profile bytes | 11515 |
| full detached approval bytes | 8328 |
| approved account spans | 14 |
| projection payload files | 45 |
| separate closure file | 1 |
| allowed candidate outputs | 15 |

The thirteen row metadata/SHA values in composer lines38–180 and INPUTS-TEMPLATE exactly retain the earlier source/profile/approval bindings. Unchanged qualified helper24646/846893eeb8c92af755d907565d67f74082e673bcbac1b56168cb66761625426b, interface9559/ad8ed448300027f11ad9353506eeb411f7c1b7d7854da17718e2cab7cbafcf0c, guard12848/a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e and two empty initializers remain exactly bound. No new helper semantics are approved.

projection_inputs256–269 enumerates45 exact payload paths. validate_projection271–294 checks bound closure digest, its exact expected list, selected sizes/digests and names-only confined extra/missing/symlink rejection. The closure file is additional, giving46 files. Authenticating helper bytes before load_helper243–254 prevents arbitrary projection code substitution under the binding contract. The private module is created fresh, including the explicit sys.modules registration needed by its dataclasses; no existing helper module is borrowed. Future startup/stdlib qualification remains external.

strict210–218 rejects duplicate JSON keys and constants. Closed manifest/binding/invocation key checks are reached at403–418. Full reviewed bound inputs, not a self-asserted custody string, must establish actual custody. Only null bindings may be concretely filled after separate root qualification; immutable subject drift requires another source decision. The null template cannot fire: projection/base/log/interpreter/roots/limits/custody remain unbound and reached validation refuses before publication. Capture also cannot resolve its null interpreter/root values into a runnable command. No template was executed to establish that fact.

## 5. Candidate history, outputs and publication ordering

Supported current fixed identities are S2 commit97eb8baaa0a65d4dc6892099b3e38e79ea8b8dca/tree43b479a3d433fba137c6f11f8ebf6cd2d01f35c7, profile-mainf05c1bc6be77437b03643cf3e9b7aac83a8eb36b and local unlanded A1 commit385642f02f11d86aee8dc2d3e37b772f0260616a. This review makes no future-main freshness or landing assertion.

prepare296–316 requires clean candidate/actual HEAD, fixed-main ancestry, six exact required A1 record/provenance blob sizes/hashes, the complete130212-byte A1 log prefix, full newly bound firing-log size/hash, and exact base guard/initializers. The contract truthfully permits a separately reviewed content-carrying merge or squash without asserting that the unlanded local A1 commit itself has landed. Actual future base, six-blob carry and full fresh log remain unbound prerequisites; no new base or candidate was inspected here.

For every destination prepare321–322 requires genuine positive absence both at actual firing base and fixed profile main through qualified read_main. Missing/unavailable object failure remains a refusal rather than fabricated absence. Actual provenance absence is checked at360. Existing candidate bytes are then checked against expected old bytes before publication at385–386. Candidate/projection/protected-root overlap checks are explicit at420–425 and rely on later real canonical-path and single-writer qualification.

All thirteen render results are computed and exact consumed_lines/counts checked at325–331 before the first helper.publish at437. Provenance, full-log append and generated guard checks are completed before publication too. Exactly fifteen paths are enforced at379 and used at435: thirteen whole Markdown destinations, exchange/RETRIEVABLE-2026-10-03-L12-A2.md, session/HANDOFF_LOG.md. No profile, approval, helper, raw capture or script is published into the candidate.

Publication is sequential. completed.append follows a successful helper.publish and precedes report_success. A later reporting/publication error returns4 after a recorded completed publication, otherwise2, with sanitized code and completed-path list; no multi-file atomicity, rollback, repair or retry is claimed. This source review does not certify OS-level filesystem failure behavior or single-writer custody by reading the code. Actual partial candidate remains unaccepted and requires exact failure/custody disposition; no task is armed to repair it.

The old log is appended verbatim before the fixed new note; none of the six A1 blobs are rerendered. Provenance's fixed words preserve audit scope, paused cost, ceiling removal, retired Q22, unavailable originals, pending questions and remaining four L12-B support reports. Typed metadata is machine-marked with disclosed middle dots; generated provenance/note use the pinned guard. This is static support, not actual output-format or privacy acceptance.

## 6. Capture, native footprint and truthful limits

The clean literal environment disables global/system Git config, replacement objects, optional locks, lazy fetch and all transports. Composer's read-only Git commands and qualified read_main remain bounded to selected candidate objects/paths. No Git command was run by this checker; future actual Git path, object availability and host behavior remain to be qualified.

Capture starts one composer process group at82, waits the bound timeout, requests TERM/grace/KILL and reaps its direct child. It detects a surviving group after parent exit, requests KILL and marks failure. This supports the intended stop path; successful cleanup/absence is not observed here. Native post-copy Git calls use subprocess.run timeout and native stdout/stderr/result receipts; they do not themselves create the composer's owned group. Therefore no arbitrary-descendant or arbitrary-native containment is established. Qualification must preserve the actual trusted native dependency/host boundary and report any cleanup failure; the code is not a generic sandbox.

On child setup/timeout/group-survival/nonzero, capture stops before its post-copy native sequence. The direct command stdout/stderr and RESULT.json preserve native child status and timeout/setup/cleanup flags when that recording path completes. Errors before a capture home exists or I/O errors in receipt writing still require the outer firing receipt; generic nonzero is not evidence that every internal record exists. Real output/receipt existence must be checked after any firing, not presumed from source.

The child-zero path intends exactly31 native commands: one full porcelain status, one tracked-log diff/check pair and fourteen new-file diff/check pairs. It records all stdout/stderr/code receipts, expects14 untracked outputs plus one unstaged log modification, and reads all15 final output sizes/digests. AS-F2 blocks accepting the present success path until fatal check statuses stop.

Patch sources are the one tracked-log diff and fourteen new-file diff stdout values. They are summed once and hashed as one in-memory concatenation; no duplicate concatenated patch file is generated. This is correct distinct-source accounting. Diff-check streams and result records still count in the later complete footprint. Native stderr warnings are preserved, not required to be empty or mislabeled guard failures.

The in-memory diff threshold at384 can only reject DIFF_ALONE_OVER_CAP. The successful return marks complete actual review-size/cap acceptance OWED. ACTUAL-OUTPUTS likewise leaves that acceptance owed. Thus no800000-byte pass is asserted from source totals, in-memory patch alone or native-diff-only accounting. Root must count the entire actual package, including all applicable inputs/source/provenance/native receipts and ceremony. All temporary raw receipts stay in a fresh reviewed capture home; this package gives no archival/publication permission.

## 7. Exact remaining preparation and stop

After the two source cures receive different review, root must separately qualify and bind:

- projection_sha256 over the actual closed46-file projection; unchanged immutable subject and updated source identities;
- candidate_base_commit with exact six A1 blobs, fixed-main ancestry, positive absence of13 destinations/provenance, qualified guard and clean single-writer candidate;
- candidate_log_bytes and candidate_log_sha256 over the full fresh log, preserving the130212-byte A1 prefix;
- protected_a1_root and protected_primary_root, real candidate/projection/capture paths and their non-symlink/disjoint custody;
- custody as an independently established fact, not merely the required string;
- the real interpreter/startup/import closure, literal parent/child argv with bytecode suppression, exact clean environment and native dependency;
- separately selected/registered runtime_timeout_seconds, cleanup_grace_seconds and git_timeout_seconds;
- exact one-shot dispatch and temporary evidence home, outer parent result capture and later output/receipt/complete-footprint review.

No actual projection/base/candidate/invocation or limits are supplied here. Actual source readiness after cure remains distinct from READY TO RUN, successful copy, cap/output acceptance, local checkpoint or gate/CI/main landing.

PR271's decision audit closure, R232's cost pause, R233's spending-ceiling removal with paid approval/safety holds retained, all five actual earlier founder choices and unavailable Q33/Q38 originals remain exact. Q39/DL1-only, Q40/A1-only and Q41 are pending; the stopped raw37 custody action remains stopped. Neither publication nor CI diagnostic exposure is granted by this source review. No new founder question or speculative prerequisite chain is proposed.

Source output was redacted before display; source identities refer to raw bytes, not sanitized display text. No new guard refusal occurred. No subjects, seven frozen B profiles, source/helper/capture, product/test/canon/sealed bytes or Git state were changed. No imports, execution, copy/projection/candidate, DB/container/provider/network/paid, private/vault/transcript/held44/SQL/original-bypass access or raw37 save occurred. Only this named source door is saved. STOP for root adjudication and finite maker cure.
