## RC-1 source cure frozen

Read the complete3470-byte cure brief and6461-byte D verdict; both matched their supplied digests.

| Owned file | Bytes | SHA256 |
|---|---:|---|
| [copy_public_report.py](/private/tmp/libration-public-report-copy-20261002/copy_public_report.py) | 24646 | `846893eeb8c92af755d907565d67f74082e673bcbac1b56168cb66761625426b` |
| [INTERFACE.md](/private/tmp/libration-public-report-copy-20261002/INTERFACE.md) | 9559 | `ad8ed448300027f11ad9353506eeb411f7c1b7d7854da17718e2cab7cbafcf0c` |

The correction changes `read_main` and its interface documentation:

- Every Git child suppresses lazy fetching with `GIT_NO_LAZY_FETCH=1` and denies all transports with the empty `GIT_ALLOW_PROTOCOL` allowlist, alongside `-c protocol.allow=never`. The empty allowlist covers repository-local per-protocol permissions.
- Reads use exact object IDs. Available commit and complete ancestor-tree bytes are authenticated against their Git object identities.
- Only a component absent from a successfully read ancestor tree returns `None`.
- Missing required commit/tree/blob refuses with `MAIN_OBJECT_UNAVAILABLE`; malformed objects refuse with `MAIN_READ`; unsupported selected path modes refuse with `MAIN_PATH_TYPE`.
- A present ordinary-file entry requires its available raw blob. Unrelated branches are not traversed.

Public signatures and schemas remain unchanged. B received the literal refusal and subprocess contract.

**Checks:** AST syntax passed; byte/hash measurement confirmed both initial snapshot files remain unchanged. No helper/guard import, test, Git operation, real transformation or publication occurred. B’s files were neither read nor edited.

Frozen for D/root’s independent recheck. Runtime remains unarmed; all holds remain.