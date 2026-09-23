# Independent source-fence driver readiness

2026-09-19. Reviewer: `/root/runtime_preflight_review`, independent of runner,
selection, source and test makers. T0/off-cliff, fictional exchange rehearsal.
Only this report was written; no target import, Docker action or execution.

**READY for one execution of the exact driver below. No material readiness
defect found.** This is not a test result or landing approval.

| Artifact | SHA256 |
| --- | --- |
| `run_db.py` | `3a47a6359a49d423d4161c0605310dc4912bfc8b21416a10d1bc63e8adbb88ef` |
| `SELECTION.json` | `a516c6e8c88b21eb15f7dd17482fa90427bdc1cda35edcf6eb8ea6e787350854` |
| `README.md` after root's wording correction | `c1a59ef89475458531137ff99cfb4c826e26f63836d87a74790829a6539d91be` |
| Legacy selection manifest | `af52498a1160898df71e592c797b43421c7c0e334b478069087ab45f14ef3e64` |
| Typed tenancy replacement | `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc` |

Read all 385 driver lines, the selection and README, all 604 test lines, the
fixture, typed tenancy, its complete difference from old tenancy and the source
fence helper. Inspected the finite module import closure. The only subject
replacement adds `TenantContextError(ValueError)` and changes corresponding
raises; transaction behavior is unchanged and the tests' `ValueError`
assertions remain subclass-compatible.

Static parsing and hashes confirm all 147 selected references: 18 imports and
129 ordered SQL files, with the typed replacement included. The exact 18 test
IDs match the test AST. Seven selected package initializers are actual empty
bound files. No test, fixture, business source or SQL was changed. `run01/` and
the parent cache prefix are absent.

The new full-module loader executes verified snapshots, sets package status for
the seven initializers, and rejects unselected repository imports. It preserves
ordinary import identities and introduces no AST extraction or substitute
business functions. The inspected closure contains no prompts/contracts/full
worker import. Parsing the legacy manifest does not execute its old runner or
read/hash its old runtime/tool paths.

The driver reuses the independently reviewed and actually passed dependency
runtime: helper `f7253636627d0cae444137f83d94ccdfead7955494b50b471ccaed50a97d1d54`,
manifest `76a5cac3cd3f2fefd6f752bb698d4a4570a2048d11ff96818390149c7953784e`,
and passed-parent record
`046174106375c8580e75597e6444e7f437baba1d914b596623737442416cbb7f`.
Source-only loading, explicit origins, runtime/native observations and post-run
drift checks remain. Exact discovery, all 18 executions and zero skips/expected
failures are required; missing evidence cannot become success.

The reviewed owned Docker lifecycle remains intact: pinned local CLI/socket,
empty configuration, cached ARM64 image with no pull, unique owner identity,
bounded calls and child, interruption handling, TERM/KILL escalation, reaping,
identity-checked removal and absence verification. The changed fixed binding
must atomically claim `127.0.0.1:9842` and match inspection. An occupied port
fails; no existing listener is removed. Original `source_fence_candidate`
credentials and fixture privileges remain, including the runtime non-superuser
and non-bypass-RLS assertion. All 129 SQL applications must succeed first.

Use the selected venv Python, `-I -S -B`, the driver's exact fresh parent cache
prefix and the external runner/preflight-result hashes above. Main work is
bounded at 360 seconds, the child at 150 seconds, with bounded cleanup attempts.
The signal guarantee ends at the explicit completion cutoff after lifecycle
and evidence observations. Preserve any failure and first-run output.

Actual results still require inspection of all 18 names, role/lock assertions,
SQL order, origins, drift, child exit and owned-container absence. Trusted-host
and native-code limits remain. This finite writer/fence rehearsal cannot prove
full writer closure, protected storage/retention, operator authority, public
acceptance, latency, proof sealing, migration slots or complete platform status.
