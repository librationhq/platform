# Independent recovery rehearsal outcome

2026-09-19 · T0/off-cliff · `runtime_preflight_review` · saved-evidence audit
only; no rerun, selected imports, Docker calls or source changes.

**The completed run establishes a pass for the exact seven selected fictional
recovery regressions. No material inconsistency found.** The root observed
session 49317 complete with exit 0; this review independently checked the saved
records against the frozen readiness instrument.

| Evidence under `run01/` | SHA-256 |
| --- | --- |
| `parent-results.json` | `ca8c4e9a59f5057cd0f4eaad5d7deee8b31c0e5403722e1a938a8491b34bbb7d` |
| `child-results.json` | `413c3b3b4ca998839ee5bbae0af4a03453f6729871a0225d868b6c821f019b2c` |
| `tests.txt` | `cce2cb03cdb8a9e75f1497fe9cc633a7d4a0f88aaf92fe2be6b8882dd86cc65b` |

All seven exact method identities ran in their expected sorted order: 7 tests
in 0.700 seconds, zero failures, errors, skips, expected failures or unexpected
successes. Parent elapsed time was 21.0046 seconds; child elapsed time was
1.3691 seconds. Both result records pass, their scope records agree, and parent
output hashes match the actual child record, tests and empty child terminal.
Runner `b1769d06…` and selection `14f6a542…` still match the reviewed bytes.

The ordered 132 schema sources plus unchanged recovery fixture match the
preparation and applied-SQL records; I rehashed all 133. All 133 recorded psql
commands succeeded against the owned container with `-X` and `ON_ERROR_STOP=1`.
All six selected module origins and source hashes match; worker/walk origins
identify their source files while the reviewed loader executes only the seven
bound nodes. I rehashed all 294 observed files without drift, checked all 332
module origins against selected sources, selected runtime and trusted stdlib,
and verified the same 12 selected native images before/after against current
bytes. No unexpected file origin, cache creation or reported drift appeared.

The assertions now have execution evidence for committed structural-completion
recovery, false/refused/stale cases, exact deferred commit failure with rollback
and honest queue counts, actual source-lock ordering and shared compatibility,
fresh-checkout closure and unchanged legacy context. The two-card queue case
recovers twice, skips continuation and has no later eligible recovery work.
These claims rely on the specific assertions described in readiness, including
the counted negative continuation tripwires and exact fixture refusal message.

Both container inspections match ID
`7222ffb8c280e38aaae5267fe2f2bebe68bdd744e1b6dd3e5a9aff239b6e59ab`,
owner label `93f5623637f94f0b8924a55ab78a3eef`, the bound image and loopback
port 9845. Three initial readiness probes returned no response, followed by
accepting connections before SQL began. The child was reaped with exit 0;
identity-checked `rm -f -v` succeeded and the final exact-name query was empty.
No interruption was recorded before the explicit finalization cutoff.

This does not qualify completion authenticity, fold/chain/TSA/current-pass
identity, provider continuation, full worker/walk integration, broader
concurrency, protected retention or whole-platform acceptance. The synthetic
event remains structural evidence; negative continuation controls establish
only that those calls were not reached in these cases. No landing approval is
given by this outcome.
