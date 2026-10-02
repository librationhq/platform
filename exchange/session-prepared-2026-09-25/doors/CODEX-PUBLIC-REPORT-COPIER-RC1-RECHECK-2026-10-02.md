# Public report copier — RC-1 recheck

**Verdict: READY FOR BOUNDED FICTIONAL TESTS.** RC-1 is cured at source and witness-preparation scope. No remaining concrete defect was found in the finite changes or their existing integration connections. Runtime, copied-output and landing acceptance remain separate.

## Frozen identities

Files reside under `/private/tmp/libration-public-report-copy-20261002/`.

| File | Bytes | SHA256 |
|---|---:|---|
| `copy_public_report.py` | 24,646 | `846893eeb8c92af755d907565d67f74082e673bcbac1b56168cb66761625426b` |
| `INTERFACE.md` | 9,559 | `ad8ed448300027f11ad9353506eeb411f7c1b7d7854da17718e2cab7cbafcf0c` |
| `test_copy_public_report.py` | 34,399 | `aa873365d402338ce32a888ef78b99d17043789426227274bdfb63ab38a18e2d` |
| `witness_fixture_guard/pii.py` | 12,848 | `a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e` |

All four identities were rechecked after review. Initial helper/interface/witness identities were authenticated against the preserved snapshots.

## Source cure

The helper diff changes only `read_main`; the interface diff changes its corresponding documentation. Public schemas and existing entry signatures remain unchanged.

Every Git child now receives:

- `GIT_NO_LAZY_FETCH=1`;
- an empty `GIT_ALLOW_PROTOCOL`;
- `-c protocol.allow=never`;
- the retained restricted environment.

Reads request exact object IDs rather than revision/path expressions. Returned commit, tree and blob objects are checked against their requested identity, type, size and Git object hash.

**Authenticated absence now has a constructive basis:** `None` is returned only when a successfully read and authenticated ancestor tree lacks the requested component. Unavailable required commit/tree/blob objects refuse. An available final ordinary-file entry requires its authenticated blob. Unrelated branches need not be traversed.

The CLI still passes this result through the existing approval/main binding, rendering and publication checks. Guard loading and every other previously reviewed protection are unchanged.

## Independent controls

B added **four methods**, making **30 named tests**:

| Control | Lines |
|---|---:|
| Available file plus genuinely absent leaf and parent | 541–551 |
| Unavailable commit, root tree, ancestor tree and blob refuse | 553–567 |
| Actual CLI cannot publish from falsely claimed absence after blob withholding | 569–584 |
| Real Git-child calls retain transport/lazy-fetch restrictions despite local per-protocol permissions | 586–620 |

Object withholding targets exact loose objects created inside each owned fictional case. The witness checks containment, restores the object, and refuses to overwrite an unexpected replacement.

The subprocess observer delegates to real local Git calls. It checks their actual arguments, environment and exact-object requests. Local protocol-permission fixtures contain no remotes and invoke no transport.

The original 26 controls remain unchanged. Added controls use the existing `read_main` and public `Refusal.code` interface. Source AST inspection confirms the 30-method inventory; no behavioral result is claimed.

## Retained limits

The **30-second subprocess timeout is an infrastructure bound**, not a product deadline or measurement. Genuine independent semantic approval, reviewed profile completeness and single-writer custody remain external prerequisites.

No helper/witness import, test, Git-fixture creation, network experiment, transformation, publication or edit occurred. All holds remain; cost remains paused. **Stopped for root’s bounded runtime dispatch.**