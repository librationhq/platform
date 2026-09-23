# Sealed-strand ownership: independent source review

**Bounded source approval; no concrete blocking defect found in this delta.** T0/off-cliff, exchange-only review. I authored the preceding entry map, but none of this candidate, its dependencies or intended tests. No target import, SQL, service, provider or test execution occurred. This is not runtime or landing approval.

Read the complete patch/README/manifest, new wrapper and caller, unchanged recovery and advance/CAS, selected tenant owner, fence helper/schema, and the explicit `run_forever → beat → _understand` DSN path. Static checks independently matched all six source and three artifact size/digest bindings; reconstructed the exact unified patch; verified original recovery text byte equality; and restored **every parent byte** by reversing only the new import, wrapper and recovery call. Normalized AST equality also passed.

The wrapper (worker 530–551) rejects closed, non-autocommit or non-idle legacy connections before checkout and checks the existing tenant without resetting it. It uses the supplied DSN, not connection introspection or ambient discovery. On the new checkout, the selected real owner rejects inherited tenant/owner settings and registers its actual transaction. Shared source entry precedes the unchanged completion discriminator and card CAS. Its actual KEY SHARE acquisition is retained through the owner; card statement re-entry neither substitutes a marker for a lock nor upgrades to admission mode.

The boolean is stored inside the owner and returned after both owner exit and connection-context exit. Commit or close failure therefore cannot increment `recovered`; the existing per-card error path records failure and continues without provider replay. A close failure after committed recovery remains possible and is accurately disclosed, rather than claimed to roll back. A false result exits the owner before the unchanged ordinary pipeline path resumes.

The original recovery still tests retained completion metadata and performs only the original understanding-state CAS. It adds no staging event, AI run, claim, route or draft. The existing unclaimed-triaged human-waiting path and stale-CAS refusal remain. All provider/routing/ratification code and counters outside the declared replacement are byte-identical.

Remaining evidence is concrete: ordinary-role privileges/bootstrap; actual owner, shared/exclusive lock interaction, commit failure and close behavior; retained staging/folded cases, false result and stale-CAS refusal; no provider/replay on recovery success or refusal. Shared entry does not establish completion authenticity, exact-pass identity, staging/publication coherence or multiworker serialization. A separately supplied DSN is not independently proven to identify the legacy connection's database. Other machine persistence phases, full import/schema closure and runtime qualification remain unestablished, as the README states.

## Exact reviewed versions

Paths are relative to the source-fence directory unless otherwise stated; dependency digests are additionally bound by the verified manifest.

| Subject | SHA-256 |
| --- | --- |
| machine-owner/candidate01/worker.py | `142679e395d8bf64ed143bb700d565f11c96df1872aa158d62d79922fe408473` |
| machine-owner/candidate01/worker.patch | `3e500b99ddd71e858bbd56c209b2b302d4f604b554b8db391b0db2e283933401` |
| machine-owner/candidate01/SOURCE-BINDINGS.json | `f2914673c5afa59597f12c2e8228f29e16317dc8b946ad3ee40110712ee10759` |
| machine-owner/candidate01/README.md | `7ca3431d972af4b713248f6e1de96d4666e0ac2a5eaeb7c9dbe152e1aec1cab8` |
| worker-ratified-owner/candidate02/worker.py | `b53d4f3d2a52a3fd9e09238850b24da7a3ecb5b896425ef131e593be6dd825e8` |
| tenant-context-errors/candidate01/tenancy.py | `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc` |
| candidate01/security_fence.py | `b5da4162d3b919b36179aa8c47f6d72a5fba875977faaf79425e6b14f62a96a9` |
| schema/source_fence.prospective.sql | `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5` |
| repository packages/spine/walk.py | `ecf6b1ba00513ae23872e1643a050d59535a0ec074c8f5d9c39becf28d9aea24` |
