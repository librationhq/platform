# Correction to the frozen first submission

2026-09-15. The original README, source/packet manifests, patches and all earlier evidence remain unchanged. The first submission is not acceptable as the causal foundation; its passing bounded tests did not cover origin creation before source creation.

The parent identified that events had no insertion-time source check. Actual `spine_app` already has event INSERT permission under0116 (NOSUPER, NOBYPASSRLS). `retro-link-probe/predecessor-01/pg.txt` confirms a SQL-valid event with a chosen nonnull origin could be inserted before the source, then a matching source, outcome and folded marker could commit. The expected refusal did not happen: one test failed, zero errors, 16.94s. The first statement used canonical event bytes, not a malformed-proof shortcut. No container remained after label-checked cleanup.

The parent also relayed an independent review finding: an unrelated pending source could UPDATE its ID to a completed source ID after cleanup, bypassing the INSERT-only destination reuse check. The analogous quarantine destination-ID path also needed a guard. This paragraph records the received finding; it is not a claim that this maker independently executed that reviewer's original probe.

The successor in `v2/` addresses the complete insertion/association/commit and destination-identity paths. An immediate AFTER INSERT trigger creates the exact association for every nonnull-origin event/quarantine insertion; it cannot be added later. The existing association validation and deferred folded-source check apply. Identity-changing UPDATE checks the destination key as well as the original key. There is no second Python association writer. Null-origin legacy semantics and current raw cleanup rights after completed transactions remain unchanged.

Original source manifest: `e7216fbc89d19be416e7408b8bebd601e2f64eb51730b5fcf97c8ecfd1726efe`.
Probe: `c46ebda6d812c02e20f4221e214c0f316a9754ce381110861ab70f1e721d864f`.
Probe runner: `9fea8214cc22771d3e3eea63065c7ee998fb5e5de050610ea0740acad1b8876d`.
Failing log: `eb7be30ea3784f8ab25d5aeee8fce5a0b08d55671f60b2754bfedea825da959a`.
Summary: `21bfb75897e13678f7e0a1cb5f53b76cd8453d4613c3cb898f0e9be96fd65221`.
