*Saved verbatim from the report of door 9072 on F-B1; nothing below this line is added or removed.*

# Corrected release312 V2 — independent actual-evidence reading9072

Signed 2026-11-12, reviewer9072. **Scoped PASS: complete ordinary release module20/20 on the corrected frozen source.** This is not unit SAFE,314 evidence, template acceptance or a main landing. I ran no test/import/build/resource operation and made no product edit.

Whole raw log, run metadata and saved POSTFLIGHT were read. SHA256s independently match:

- raw `a31f84b34145cef1e0c9953196566fc4fd9c194cfd17c61da4fff74db7892e0b`;
- run.json `15f0b6c962f2b12e99c546e352b2a47d9d54cc57ba985958258c045ad4447927`;
- POSTFLIGHT.json `f1dbddbf65da0444a966e086241188882021bf5aaa872a4a46a624ecb5d94643`.

Actual argv is the pinned Python312 interpreter, `-B -m unittest -v packages.spine.tests.test_migration_release`, in owned platform-f-9007-bootstrap-ri. Run starts17:48:15.883453 and ends17:54:45.022867 with exit0; unittest reports20 tests in387.970s/OK, all20 named methods `ok`, no skip/failure/error footer. Worker9098/port14599 is recorded. Three separate class startup/cleanup pairs report the pinned2ba9ca5f…67e7a image and actual PostgreSQL18.6 Debian binary string.

The live test source matches reviewed class-split candidate `a24641dd4d3386390df4e1ef7188d593c4c8c5decc04dd14aacdcdd8fa1b6895`. All14 current core-v5 path pins matched independently at reading; core manifest SHA `8daf726b4343ad6486d4ceb829ccee6c6416693ffa9877a5f3bb5c60f2403b27`. Root's saved full-source manifest identity ca360ece…f2ed7 and2206 unchanged inputs remain the broader execution binding. No fresh live process/container inquiry was made by me.

## What is newly established

The formerly unreached disconnect method now completes in its own BootstrapReleaseRecovery fixture after BootstrapPending47Recovery has separately completed/cleaned its cluster. Under its unchanged body, `ok` means initial45 replay succeeded, then all three checkpoint/client-kill subtests ran: pre-COMMIT interruption retains soft triggers and no committed receipt; acknowledged post-COMMIT/pre-receipt interruption has pending0 without a receipt; after-receipt interruption retains that receipt. Every interrupted attempt remains nonzero without verified completion and preserves the exact45-row ledger. Fresh full retry succeeds with a newly observed zero-target receipt, preserves original45 rows, and complete repeat preserves all history without another bridge receipt. These are actual assertions reached now, not in the first RED.

The distinct prefix46/pending47 method also passes its real broader-backlog refusal/no-repair and no-backfill resume assertions. All18 ordinary methods pass, including real lock contention, unchanged full135 corpus/repeat hashes and timestamps, captured-source mutation, ledger/input/parser refusals, transaction/client interruption and final-query failure/retry. These remain their written representative/finite witness scopes. The post-COMMIT checkpoint is not re-labelled lost acknowledgement; the actual server-COMMIT-reply-withholding relay is a separate boundary witness.

## Preserved failure and limits

Original raw `de92fe1cb90c13c854c939c812c2a9b9afd81caad5cb4fabe5fbcec2ee8939c1` remains21 tests/20pass/1fail. It failed at initial45 setup on0015's existing cluster role before disconnect assertions. The corrected pass supports the reviewed fixture-isolation cure; it does not erase the failure or establish an old product recovery defect. Earlier312 maintainer J4 scoped PASS remains separate; it was not rerun in this20-case invocation.314 release/J4 remains a separate obligation.

Saved root postflight at17:55:32 records exact three successive container IDs absent (6a5eadfa…7567,7578f69d…d1e,21469a76…cfc9), wrapper23495/test23564 absent, worker name absent, port free and no changed source among2206 files. Raw class cleanup lines support normal fixture lifecycle, but only observed identities/known PIDs are covered; there is no universal descendant census or retained full successful child stdout claim. Cleanup is root's recorded observation, not a new probe. Remaining both-interpreter consumers/templates and independent final acceptance are not inferred from this scoped PASS.
