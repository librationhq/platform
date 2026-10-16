*Saved verbatim by Codex at 2026-10-16 13:03:23 IST; independent worker5174 static preparation review.*

STATIC PREPARATION REVIEW — DEFECT FOUND.

P1 privacy: `M/candidate/tools/door.py::call_harness` screens `result` for session markers and UUIDs, but `subtype`, `stop_reason` and `error_code` receive only an identifier-shape check plus current-token exclusion. The fictional value `session_id-FICTIONAL_SESSION` matches the sensitive-result pattern **and** passes the status-field pattern. With that value in `error_code` after more than 300 characters of usage metadata, the baseline prefix omits it; the candidate selects it into the public diagnostic. This is a static, falsifiable disclosure path, not an executed reproduction. The added tests cover unsupported status types and current-token echoes, but miss sensitive identifier-shaped status values. The status publication boundary needs correction before integration.

Frozen identities independently verified:

- BASE: `fafca3cf05ba1b347f7acb46300c9fe9c4bc96e5`
- Patch SHA256: `c0dad09cfcdc868160acf421b3ac7cb9f36b4a89f9760e054d464b0a79dfc740`
- Manifest SHA256: `be0bb51bf2f71d7de2f8563ec93ad01ae9e4bb22d4b7cb80fb6c308b8e0b7d3f`
- Register draft SHA256: `fe14d5bd450f67d72ff313770fdb81c201e9f2cbaa0f6626ee5241365b6d7503`

MAIN pin measurements:

```text
Card SHA256: e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
Vision SHA256: 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21
```

All nine inventoried artifacts match their recorded hashes and sizes; both baseline snapshots match their BASE Git objects. The patch exactly represents the snapshot differences. Production AST outside the nonzero diagnostic branch is identical. All 58 existing test methods remain unchanged by AST; 11 are added. Red-control production equals baseline and its tests equal candidate.

Static inspection supports retained exit 2, SAFE/REFUSED separation, cap handling, stderr priority, credential/call isolation and successful-path behavior. Structural fallbacks deliberately suppress malformed/plain output; recognized-sensitive suppression can also hide useful reasons. These tradeoffs are disclosed. The register draft includes coupled reversal preserving records/evidence, a dated reversal entry, and the owed final base, heading, reviews and runtime evidence.

I built none of this and made no writes. Runtime remains entirely UNRUN; no imports, tests, fake harness, network or settings operations occurred. Existing zero-exit publication paths are unchanged. Heuristics do not establish absence of arbitrary secrets or person-data. This is neither landing approval nor the separate ruling-64(b) bypass review.
