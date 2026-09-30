*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# BF-1 additive receipt witness — focused bypass recheck 4645

**Bounded SAFE: BF-1's stock-witness condition is closed at `de98eb615064cf4889e316d202c273685d45f16a`.** The appended test passes against the unchanged component and independently fails at both public lookup and accept when only receipt-digest verification is omitted. This closes only the original witness-adequacy finding. It neither repairs nor retrospectively alleges a product defect, and does not establish producer/Cut B, worker authority, full integration/oracle or admission.

Reviewer: door_4645, same distinct bypass hand. No agents spawned. PR86 fictional proof-adjacent instrument recheck; no actual real-use cliff. The original CONDITIONAL account remains untouched: `governed-fake-BYPASS-4645.md`, 15,163 bytes, SHA-256 `fb42dd1e5e3fbab1d5bf9cb887a889f042f4a39ee812b311caf82dd0b8602d04`. Its false-idempotency, original-entry, uncertain-commit, unavailable-store, ordinary-SMS and hostile-owner qualifications remain; this is an additive, narrower account.

## Exact source conservation

I read the full commit diff and actual new method before maker runtime receipts. Immutable Git-object comparisons independently establish:

- Head `de98eb615064cf4889e316d202c273685d45f16a`, tree `cd26976f41f883ed996df5952aa3e509f6e5813d`, parent basis `7acd5fd66d79cf45c97e04146c090835837ce603`.
- The entire commit changes one path: `packages/spine/tests/test_governed_handoff_races.py`, exactly 31 added lines and zero removed lines. Its first 11,191 bytes are identical to the old complete file. New size 12,954 bytes, SHA-256 `e0402aa41a6a6a35d458351bb0185e6415d2281c8fbc9235f3f9fba534e3c53d`. All original ten methods, setup and helpers remain exact.
- Product `packages/spine/triage/handoff_fake.py` remains 16,525 bytes, SHA-256 `3d1ecd30d9db5bcce0f88137600c72be63e628888187a6557c360ed47e5e4ee7`, byte-identical to the reviewed original.
- `ARCHITECTURE_MAP.md` remains 86,853 bytes, SHA-256 `35edee999185545eb6edbf05efad57ceb4c4156864c9861f9360dd4d82da5a2f`, identical in both objects. I did not rerun its generator. The unchanged map is consistent with the actual one-path commit; it is not a second changed path merely because regeneration was proposed.
- Because the whole commit's changed-path set contains only this test, all producer, schema, worker and other product bytes remain unchanged relative to the parent. That is conservation, not a producer/authority qualification.

Full source snapshots, candidate diff, hashes and tree/path receipt are in the companion directory. Checkout product, test and map hashes also matched before and after my two finite runs. I changed no checkout source, index, branch or ref.

## Why the witness closes the specific gap

The method `test_corrupt_original_entry_digest_refuses_lookup_and_accept` at test lines 223–252 first creates a legitimate accepted receipt and checks public lookup returns that same lawful receipt. It then copies it using the test's independent canonical encoder, changes only the first entry's timestamp to a different valid UTC timestamp, and asserts that the old digest remains unchanged while entry metadata differs. This preserves syntactic validity and isolates inconsistent hashed evidence.

Fault injection is restricted to the fresh owned SQLite fixture: obtain the exact `receipts_update_refused` trigger SQL, temporarily drop it, replace the one attempt's receipt, restore the same SQL, commit, and assert the restored SQL matches. No application-role ability to disable a production guard is inferred. The fixture has one legitimate attempt; the original-versus-mutant discrimination also demonstrates that injection reached the row rather than silently updating zero rows.

After corruption, the method snapshots **all selected rows and their values** in receipts, calls and store. Both public operations must return `conflict`, carry no receipt, and leave that complete snapshot equal. This is stronger than only checking row counts. An unexpected accepted result cannot pass as mere conservation: status is asserted first. The test retains a lawful positive readback, so a component that simply refuses everything also fails.

My private mutant removes exactly the original comparison `hashlib.sha256(_canonical(bare)).hexdigest() != digest` by replacing it with `False`; all other disjuncts and source bytes are retained. The scratch diff is saved. Neither the production module nor the committed test was changed to make this control.

## Own measured discrimination and closure

I ran only this single new method in each of two fresh child processes, loading the exact immutable test snapshot. Its method and helpers were unchanged; the wrapper recorded its fixture path after ordinary setup. Baseline used the exact original module; the second process bound in-process fake imports to the one-expression private mutant. This new method launches no child process, so the old stock process-exit test's original-source child qualification does not arise in this focused run. I did not repeat the original ten methods or ordinary4651's thirteen probes.

| Variant | Actual unittest result | Method time | Outer process time |
|---|---|---:|---:|
| Unchanged component | 1 method PASS, 0 failures/errors/skips | 0.032 s | 0.12926787498872727 s |
| Private missing-comparison mutant | 1 method, 2 expected assertion failures: lookup and accept; 0 errors/skips | 0.025 s | 0.10237170901382342 s |

Both mutant subtests observed **`accepted` instead of `conflict`**, at the new status assertion. Thus the test catches the exact formerly surviving mutant through both public recovery paths. The owned wrapper exits 0 only after verifying the expected two failure identities; this is not a claim that mutant unittest passed. Because each failed subtest stops at status, I do not claim the mutant executed its subsequent no-receipt/conservation assertions; the unchanged component passed all of them.

The interpreter was Python 3.14.3 at `/opt/homebrew/opt/python@3.14/bin/python3.14`, `-B`. Each child had its own session/process group, 20-second communication timeout and bounded 3-second TERM/3-second KILL reap fallback, unused. Baseline PID/group **81921** and mutant PID/group **81922** were reaped normally and each explicit group-existence check reported absence. Each named temporary fixture path was positively absent after unittest cleanup; both retained fixture-parent directories were empty. Raw results include exact path identities. Source hashes before/after were identical. No DB server, Docker, port, provider, network, browser or full oracle was acquired. The private SQLite/process work is closed and released; no further runtime is needed for this condition.

## Parent evidence and preserved operational corrections

I read PR86's complete five fields, the root source receipt, normal and mutant outputs, initial `results.json`, final closure receipt, all-five output and the source-guard log's result tail. These are parent evidence, not my executions:

- Root's full eleven-method run: 11 PASS / 0.156 seconds. Its focused mutant: one method / two expected assertion failures / 0.024 seconds. Its named 27 source guards report PASS / 15.310 seconds; I did not independently rerun them or read every guard implementation here.
- Initial root results retain `fixture_root_empty=false` after the source guards despite their exit 0 and reaped/absent group. The final closure receipt records a single 491-byte `xcrun_db` cache moved to `retained-xcrun-cache`, SHA-256 `4d62589acad172d2e1d4c689d2fb2a0c7381614fdf5df35a8bb7cc8fd51b1f64`, followed by empty owned fixture root. I hashed the retained bytes for the input receipt. This is a preserved controller cleanup correction, not a product/test failure, and not my own process observation.
- The initial source preparation account says its changed-path assertion wrongly required the regenerated map to differ and stopped before commit/runtime. I read the retained continuation, which checks exact prefix, unchanged generated map and actual one-path diff before committing. The immutable candidate independently confirms the final one-path result. I did not execute either source-writing script, replay its initial failure, or erase it.
- Root's separately continued all-five receipt reports exit 0, group 81673 reaped/absent, and all five checks clean for the declared source range. This is not a full oracle or admission. The initial source record's `runtime: unrun` remains truthful for that earlier source checkpoint; later receipts do not rewrite it.

PR86's proposed test/map envelope permits the actual narrower test-only change. The unchanged generated map is an explicit no-op, not a missing unreported edit or a reason to force a meaningless map change.

## Preserved limits and stop

The original deep-refusal-config hypothesis remains **not reproduced** at the three earlier measured depths; this recheck adds no claim about it. The receipt digest is unkeyed and detects inconsistent stored evidence, not coherent forgery by a hostile owner. Trigger-name checks do not authenticate trigger bodies. Declared fake entry data does not itself prove PostgreSQL lease, permit, actor, sealed artifact, current authority or historical authorization. Process-exit/local-filesystem durability is not hostile filesystem, power-loss or physical-delivery qualification.

This SAFE closes **BF-1 only**, on the exact test/product bytes above. It grants no producer/Cut B/C performer signature, institution-level authority, full AC4/E*/floor completion, integration, full-suite success, capability/status admission or external action. All original failures, the prior CONDITIONAL account, PR63/PR76, metadata/token/EXCLUSIVE maintenance, queued rendering, sealed/vault/provider/real-person/external-sequencing and admission holds remain preserved. No held action or broader runtime was attempted. Stop after this handback.

Companions are under `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/governed-fake-BYPASS-CURE-4645.artifacts`. The sibling manifest binds this whole report, own source/probe/results and exact parent input identities. Original reports and their manifests remain unchanged.
