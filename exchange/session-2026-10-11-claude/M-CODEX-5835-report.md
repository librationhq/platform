2026-10-21T17:21:54.750062+00:00 — saved unit5835 maker report verbatim; STATIC only, all tests UNRUN.

5835 maker handback: the narrow test-helper restoration is prepared privately and **UNREVIEWED; all 48 tests remain UNRUN**. Production source is unchanged. I made this correction and cannot independently sign it.

Actual start: 2026-10-21 17:10:36 UTC. Original mandatory 17:34:16.153104 UTC and hard stop 17:39:16.153104 UTC were retained. T2 off-cliff STATIC, own5835 only, no children.

Only `assert_schema_refusal` changes, from original lines273-287 to candidate273-344. The corrected range in5833 REPORT was used; its historical PRIMARY remains unchanged. The helper now explicitly observes a positive borrowed and acquired journal before corruption, restores persistent-corruption acquired-open refusal, and registers cleanup before an unexpected-success assertion can fail. TEMP corruption still refuses on the borrowed connection while a separate acquired connection positively observes the unchanged persistent journal and closes.

The helper preserves original named transition columns and identity/inventory/transitions/current-head rows across deliberate DDL corruption. It snapshots the complete persistent and TEMP schema plus complete corrupted transition rows, including any generated columns. It asserts all schema/base/transition/head snapshots unchanged after each refused operation, and after the separate TEMP-positive acquisition. Existing causal DDL faults and all row contents are retained; no production checker is weakened and no new framework or test method is introduced.

Inert checks passed: candidate AST parses; all 48 test method names, order and AST bodies are identical; every byte outside the helper is unchanged; forward and inverse patches reconstruct exact source bytes in memory. All seven existing literal DDL replacements checked against actual production DDL still change their intended source text. These checks are not test collection, SQL execution or native qualification.

Exact test preimage:40168bytes SHA256 `2d866bea90f9a3e45745e30fdec2ffd5803574350ea71f0b360db1bba0894c06`. Candidate:44758bytes SHA256 `4febf5610a689e4a6da2d884aa628bbb313d5fe69f0b1f838291c83d5624388a`. Unchanged production reference:38202bytes SHA256 `2926f6d34a7278b01184bdfccb51b7d65e4ae4c7df79b4b6ed89d852ead0f25c`.

No target imports, compile/eval, tests, native/DB/process/network/browser/host/public action or predecessor/canon edits occurred. This is a source correction for5833's P2, not independent acceptance or runtime evidence. Existing P/R resolver, factory/readiness/profile/protocol and qualification limits remain.

Deliverables: [candidate helper](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5835/candidate/packages/spine/tests/test_command_admission_journal.py:273), [static checks and exact patches](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5835/STATIC-CHECKS.json), and [complete output index](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5835/OUTPUT-INDEX.json). REPORT.md equals FINAL-TEXT.md. STOP; no automatic follow-on.
