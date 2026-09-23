# Effective-spend test and fixture review

**Disposition: no remaining material static test/fixture defect found in the exact v2 preparation below.** It is suitable for the separately reviewed bounded fictional rehearsal. This is T0/off-cliff source review of prospective T2 mechanics, not execution evidence or permission to activate a provider, policy, production grant or platform. No target was imported or executed; no SQL, Docker, socket or provider call was made.

I authored none of this effective-spend source, six tests, observation relay, fixture, bootstrap or forthcoming launcher. I previously authored unchanged retained-pass/helper and fixture ancestry; this report does not independently reapprove those components. I reused the exact independent effective-spend source review and the accepted terminal22 outcome, and inspected the new source interfaces needed to assess these tests.

## Frozen inputs

Paths in this table are relative to this packet.

| Input | SHA-256 |
|---|---|
| `tests/PREPARATION-v2.json` | `7e8777cc19d5538d077aa7b6f992531c1a8d56e3ba6f7e26dfda5189f4b798b5` |
| `tests/BINDINGS-v2.json` | `7306d679729b06805c9c64fb40916fc0bf4778d5a6f5a0b84940099a28be48fa` |
| `tests/test_effective.py` | `0da3707568b35faf75f1790ec77f6f3af359d53cefb2b83c18c6af7b84d4bbc1` |
| `tests/legacy-bootstrap-v2.sql` | `00c67c083158044df47a95f2741dff151ae29a5f678efb904669e23c46a91a83` |
| `tests/fixture.sql` | `0cc21e0670862ac89c7eeb40bdd0b5045126b78fa351bcdaaa59e29d90798ce4` |
| `tests/wire_fixture.py` | `0d2d25e993ff0ae9fc5bbe34ccb4a45f363c782b13e891bd7ee6bc2d3941b56f` |
| `tests/README-v2.md` | `042bc9efbdd2838371c08eba42f0b93510b53de1d37f0652dadda41c8ee4fe22` |
| `tests/CORRECTION-v2.md` | `ea972e62ca0d28376e648c7d3d772625a1fa868e91150ff37dd2843560b76197` |

The selected product basis is `BINDINGS.json` **b22a440668ffcbced71dfc9ca2dc9b186089e2a24ae23a718dfb4d014e53eb0c**, with independent `SOURCE-REVIEW.md` **ee7cd528e71f2f8d6de207919a9ac5a58dfac8a3921a24f6198bfdc34d59a6fc**. The accepted predecessor terminal22 outcome is **65740a4a30510a6117147fdda3bae2e5627690e1fb3a3e89d11cc0a20c7b3b4e**; it does not establish a pass for this new selection.

## Correction preserved and checked

The unexecuted v1 bootstrap omitted `app.tenant_transaction`, which the actual selected `case_source_fence_mode` requires (PFS03). It also created its tenant without the fence row required by actual admission (PFS02). I reported the first omission; root independently identified the second. Both remain documented in the preserved v1 and correction record.

The complete v2 patch matches the actual file difference. All seven explicit transactions now set their tenant and a fresh transaction-local UUID nonce and enter unchanged SQL admission. The schema owner creates the tenant fence before the first admission. Role changes stay outside the transactions; local state and locks remain through deferred COMMIT checks. The final snapshot transaction has the same context. This exercises the SQL cooperating-declaration contract, **not Python's owner registry**. Runtime test bodies retain actual typed ownership. No guard, RLS policy, trigger, constraint or privilege boundary is disabled to construct the predecessor history.

I checked the actual issuer/runner scope and grant contracts, ordinary predecessor function paths, inherited fence setup, report priority, generated report/DEK version witnesses and pass metadata. The synthetic manifest and envelope are canonical JSON; the computed domain-separated manifest commitment matches the envelope's `38e4d6c9636ed25fab4ca34202398e30f1514a4e01a43873318d066d7b7b23ec`. That confirms byte binding, not qualification authenticity. The fourth predecessor uses the actual guarded result/run/event association; its synthetic wire facts and SQL-assembled source metadata are disclosed.

## What the tests establish if they pass

- The terminal/projection union charges one terminal, preserves actual logical UTC attribution, and retains half-open legacy month boundaries. Supplied next-month observation time is explicitly a value fixture, not elapsed-month evidence.
- Actual numeric pricing tests cover ratified date/serial-ID precedence, ignored newer SEED prices, global fallback, int64-sized totals, and cap equality with a `1e-20` discriminator under Decimal precision80. Needed nonfinite rates become unavailable; established zero does not require a finite rate. The disposable no-ceiling control preserves counts and existing public API behavior, then restores the policy.
- Per-field supplementation distinguishes missing, estimated, reported zero and conflicting unsequenced counts. A genuine frame sequence retains valid 17/5 before invalid/overflow fields. Synthetic contradictory and discarded-observation cases exercise the consumer's closed value boundary, not an implemented late producer. Original meters and health remain comparison controls.
- Real PX951 insert and PX952 deferred-commit failures require rollback. Two actual typed owners contend on the same observation and reconcile one immutable result. The relay checks the seven-parameter store call's tenant/attempt/settlement/run/observation identities and withholds only a real COMMIT plus idle ReadyForQuery. Retry retains original rows and health without another accepted trio.
- Direct observation writes/mutation/truncate remain unavailable to the ordinary runner. A wrong runner with the same function grant still fails scope authorization; protocol/type/int64/terminal-identity negatives assert their specific errors. Historical read/retry after withdrawal, supersession and shred does not grant current-use authority.
- Keyset issue/observation discovery has explicit fresh-snapshot limits. The upgrade fixture distinguishes associated predecessor result/run, unallocated executed facts, proven no-call and unsettled attempt. Three original settlement snapshots survive schema installation without invented terminal meters or month assignment.

The complete separate relay was read. Its added observation mode retains real sockets, 45-second lifetime, 16 accepts, 262144-byte frames, 8 MiB aggregate relay limit, five-second cleanup and tracked non-daemon threads. This source review is not a measured descriptor census or evidence that those cleanup paths have run.

## Static selection evidence and remaining boundary

I rehashed **268 structured reference occurrences / 245 distinct paths** across final preparation and bindings: zero mismatches. The selection contains **45 whole modules / four actual empty package files / 149 SQL inputs / 28 exact methods**. The only predecessor module replacement is spend; the three additions are observations, six-method suite and its separate relay. All 22 predecessor method identities and their complete modules remain exact. The new suite has six direct methods and 102 assertion calls; explicit `load_tests` prevents inherited helper suites being silently added. The nine new selected repository from-import symbols resolve statically. No extraction or target replacement is used.

SQL is exactly `base146[:144] + bootstrap-v2 + base146[144:] + effective schema + effective fixture`; every original SQL input remains in its original relative order. V2 changes only index144 from the preserved first preparation. Module inventory digest is **2dd6e7daa3541a726e34647330970ec98a6f7be781610869d6ddb229f10c9313**; SQL inventory digest is **848a10006aa5a626ff380c875a79652d39f9264d3d05c3d0d4cd93a61e226bb2**.

Independent instrument review must still bind these exact inputs, the existing 240/360-second bounds and loopback-only resources, followed by an actual run and saved-outcome audit. No actual ordered observer lineage, Q5 emitter/safety/responsibility consumer, accounting-unknown UI, complete worker recovery, atomic spend reservation, production identity/TLS, deployment or full-platform acceptance follows from this review. No cap, rate authority, abandonment rule or additional vendor/call authority is introduced.
