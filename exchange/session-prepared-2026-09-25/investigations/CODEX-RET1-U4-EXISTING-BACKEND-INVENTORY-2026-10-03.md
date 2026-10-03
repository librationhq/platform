# RET1/U4 existing backend inventory

## Finding and scope

Two existing local Linux/arm64 image candidates have PostgreSQL18 labels and
immutable image/RepoDigest identities, through root's separately authorized
metadata observations. Neither is a qualified PostgreSQL18 + plpython3u backend.
PLPython presence, library linkage, embedded interpreter and import/ACL behavior
remain UNKNOWN. Inaccessible metadata is not backend absence.

B, T0/off cliff read-only investigator; requested GPT-6.1 Sol High, no serving
telemetry. Source observations completed 2026-10-03; clock receipt06:54:29UTC.
Root's image inspection receipt is06:55:20UTC. F continues actual implementation;
this report provides artifact metadata, not an implementation delay or runtime
grant. B remains the different witness/adapter maker. All71r4 cases remain UNRUN.

## Basis

- Complete inventory brief2697bytes,
  SHA256d7fddf2ddc7f7f850e5ecdad3633e3937598c386ab4537f750d040e33924e7fc.
- Complete accepted public contract
  exchange/session-prepared-2026-09-25/investigations/CODEX-OV1B-U4-FINAL-BOUNDARY-AND-BACKEND-2026-10-03.md,
  22340bytes/SHA2563c4b09d03b8b2aa599b16e49f63daa8a9d28d251bcda129898415885e94a37fb.
  Section4, lines81–95, governs actual artifact/import/function/ACL/behavior/recovery
  qualification. The contract is admitted prior preparation; its moving reference
  PostgreSQL18 and Python3.14 documentation is not installed-backend evidence.
  No additional named fixture receipt was supplied in this charge, and no raw
  historical capture was opened to infer extension presence.
- Native command `git -C C rev-parse origin/main` returned
  f05c1bc6be77437b03643cf3e9b7aac83a8eb36b, exit0. C is the charged continuation
  worktree. No product/canon bodies were needed beyond the admitted contract.

## B's exact local metadata observations

### Docker step stopped without retry

Actual command:

```sh
/usr/local/bin/docker --host unix:///var/run/docker.sock image ls --no-trunc --digests --format '{{.ID}} {{.Repository}} {{.Tag}} {{.Digest}}'
```

Native exit1; delivered output, verbatim:

```text
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
```

This is a native local-socket permission diagnostic, not an automatic approval
rejection. No image information was observed by that command. B stopped the step,
reported it promptly and made no retry or alternate-daemon request. Root then
made its own normal authorized escalation; that observation is attributed below.
The wrapper did not separate stdout/stderr for B's failed command, so no distinct
empty-stream assertion is made.

### Installed package metadata

Actual command was `python3 -` with this inert standard-library stdin program:

```python
from pathlib import Path
import json,hashlib
cellar=Path('/opt/homebrew/Cellar')
for name in ['postgresql@18','postgresql','python@3.14']:
 p=cellar/name
 print(json.dumps({'package':name,'directory_present':p.is_dir()}))
 if p.is_dir():
  for v in sorted(p.iterdir()):
   if not v.is_dir():continue
   out={'package':name,'version_directory':v.name}
   receipt=v/'INSTALL_RECEIPT.json'
   if receipt.is_file():
    b=receipt.read_bytes();j=json.loads(b)
    out['receipt_bytes']=len(b);out['receipt_sha256']=hashlib.sha256(b).hexdigest()
    out['built_as_bottle']=j.get('built_as_bottle');out['poured_from_bottle']=j.get('poured_from_bottle')
    out['runtime_dependencies']=[{'name':x.get('full_name'),'version':x.get('version'),'revision':x.get('revision')} for x in j.get('runtime_dependencies',[])]
   if name.startswith('postgresql'):
    out['plpython_artifacts']=[str(x.relative_to(v)) for pattern in ['share/postgresql*/extension/plpython3u.control','lib/postgresql*/plpython3.so','lib/postgresql*/plpython3.dylib'] for x in v.glob(pattern)]
   print(json.dumps(out))
```

Native exit0. Exact PostgreSQL package directories postgresql@18 and postgresql
under that Cellar were absent. This proves those two directory predicates only;
it does not survey other installation locations or establish system-wide absence.
No PostgreSQL version directory was entered and no extension-file contents read.

Host python@3.14 version directory3.14.3_1 was present. Its INSTALL_RECEIPT.json
is3566bytes/SHA256ee8fdc4ce869f32b08e36f6060697813c0cb0f004a780c7d67efaef59e81bc00;
built_as_bottle=true and poured_from_bottle=true. Receipt dependency metadata:
mpdecimal4.0.1r0, ca-certificates2026-03-19r0, openssl@3 3.6.1r0,
readline8.3.3r0, sqlite3.51.3r0, xz5.8.3r0, lz4 1.10.0r0, zstd1.5.7r1.
These are receipt declarations, not loaded-library or extension observations.
No Python binary/version/import or product execution was performed. The stdin
reader's interpreter was not independently version-qualified by this inventory.

## Root-attributed image observations

Root reported normal sandbox escalation, no guard refusal. Its literal listing:

```sh
docker --host unix:///var/run/docker.sock image ls --digests --format '{{json .}}'
```

Reported exit0, empty stderr. Root next inspected exactly the two immutable IDs
below with a format selecting ONLY Id, RepoDigests, Os and Architecture, also
reported exit0/empty stderr at06:55:20UTC. The exact inspect format argument was
not delivered in the observation message; this report does not invent that argv
or claim an independently reproduced receipt.

| Candidate label | Actual image Id | RepoDigests | Platform |
|---|---|---|---|
| pgvector/pgvector:pg18 | sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a | pgvector/pgvector@sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a | linux/arm64 |
| postgres:18-alpine | sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2 | postgres@sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2 | linux/arm64 |

Labels identify candidates; digests identify observed local image objects. Neither
proves an exact PostgreSQL patch/build or PLPython inclusion. Root did not start
or exec a container, connect to a DB, read image filesystem/content or inspect
container configuration/environment. B did not inspect these images itself.

## Exact remaining qualification facts

| Contract closure | Current evidence | Still unobserved |
|---|---|---|
| Immutable artifact pair | Two root-attributed local image IDs/RepoDigests and linux/arm64; one host Python receipt | PostgreSQL release/source/patch/package/build identity inside a selected image; plpython3u control/handler/library identities and dependency linkage; embedded CPython release/build/libpython, json/encoder/decoder/_json closure |
| Producer/driver pairing | Accepted source-level contract only | Actual selected record_step interpreter/stdlib/flags and driver JSON loader paired with that embedded backend |
| Execution/import basis | No backend content or execution inspected | Immutable stdlib resolution, startup/global-import mutation exclusion, effective private-function execution set |
| Function/installation/privilege closure | Exact section4 proposed function, owner and transaction/ACL contract | Installed definition/body hash, extension/language/handler/owner legality, no PUBLIC window, actual inherited/default grants and valid runtime replacement/execute denials |
| Finite behavior | Prior contract's required discriminating controls | Canonical/JSONB/no-echo/SQLSTATE/driver chains, lexical storage/hash, erasure/view compatibility and rollback/recovery; no positive/red result here |

Smallest next artifact-identification fact: for one of the two fixed local image
IDs, obtain permitted immutable build/package metadata establishing whether
plpython3u is present and, if present, the exact library-to-libpython/stdlib pair.
That information is not available from Id/RepoDigests/platform metadata alone.
No particular candidate is endorsed and no install, download, procurement,
container-content inspection or execution is proposed or authorized here. If the
pair cannot be evidenced, backend qualification remains UNKNOWN; lack of a
metadata result cannot be promoted to absence or compatibility.

## Closure and stop

Only this new ordinary report is saved. Source/witness fixtures unchanged; no
container start/exec, DB connection, product import/test, installation/download,
network/provider/paid, Git mutation, cost work, held/private/secret/config-env/
vault/transcript/raw-capture reading occurred. The public contract display was
sanitized before output, with whole sensitive-topic lines withheld; raw digest
identity is distinct from delivered display coverage. No guard refusal occurred;
B's native Docker permission failure and no-retry boundary remain recorded.
Q39–Q41 and all specific holds survive. This inventory does not qualify U4/U5,
close71witness cases, select a runtime or delay F's source implementation.
STOP for root/D disposition of any later concrete qualification charge.

## A1 — exact root inspection command received after initial save

Root subsequently supplied the literal second command. This closes only the
missing-argv detail above, preserving the original8916-byte report prefix:

```sh
docker --host unix:///var/run/docker.sock image inspect sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2 --format '{"Id":{{json .Id}},"RepoDigests":{{json .RepoDigests}},"Os":{{json .Os}},"Architecture":{{json .Architecture}}}'
```

Root-attributed native exit0 and empty stderr; these four properties only.
B did not execute this command. No qualification conclusion changes. STOP.
