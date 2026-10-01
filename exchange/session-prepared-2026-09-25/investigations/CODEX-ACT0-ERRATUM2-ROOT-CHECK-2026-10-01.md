# ACT-0 erratum 2 — root source check, not plan approval

Clock read before this record: 2026-10-01 15:25:34 UTC. T0, off-cliff records-only. Full author report saved unchanged: `CODEX-ACT0-PLAN-ERRATUM-2-2026-10-01.md`, 45,534 bytes, SHA256 5472325ed0d12803a82ccb93b4ff0fc82acaa12bd3bfedecc12b21baee30ea4e.

Root independently hashed all nine source blobs listed in §8 from origin/main f05c1bc6 and matched every complete file digest. Root also derived both SQL constants' expression, assignment and resolved-string digests through Python AST without importing product. Five of the six match.

The author printed a 51-character value for `_LIVE_TOKEN`'s assignment fingerprint. It is not a SHA-256 digest. The exact `ast.get_source_segment(source, assignment_node)` UTF-8 digest is **2fd734d39b669d4c4c38deb80201476528b2f45e5e8aa6b00535e5c062a8b318**. The expression and resolved-string digests in the author report match main. Preserve the original and correct this transcription before admitting an operative declaration. This root check is evidence for the next independent door, not an author rewrite or plan approval.

Complete semantic/buildability recheck of original + errata1/2 is still owed; no ACT witness/product dispatch. The new generated Python payload and evidence-admission specification expand operative paths and require full independent judgment. Actual fixture/capture/partition/runtime and all real acts remain unmeasured/ungranted.
