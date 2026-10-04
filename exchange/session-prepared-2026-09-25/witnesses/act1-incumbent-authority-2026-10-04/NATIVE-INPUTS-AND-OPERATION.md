# ACT1 — native inputs and one proposed two-case operation

2026-10-04. F2, GPT-6.1 Sol High; T2 preparation. Different checker/root judge the operation. **All behavior UNRUN.** Only metadata queries and this ordinary report were executed/written; the operation below is proposed.

Authority: TWO-CASE-NATIVE-INPUTS brief 5126 / `fc81d8d031961a07726267659db3ebef08ffd4e22c20d8a389167c430ff40e7d`. Read the independent door's complete final 6030-byte appendix; full door 17924 / `4ba5061fc14ca7035383fabdb0acb7466f720a9b46460325b97dc96efefa4c2c`. Reuse SOURCE-CLOSURE 25414 / `529aac48a3f71de0291b97d07ab40ebad69d4a7511ecaf91d104a397d7fdb5f9`. Corrections carried here: wire checking is `send._declared_wires`491–519; provider.py defines exceptions. Migration0116 grants SELECT/INSERT/UPDATE broadly on spine tables, function EXECUTE and future default privileges; its role is nonowner/NOSUPERUSER/NOBYPASSRLS, not a narrow event-staging writer. Frozen witness18307/f2e4c258… and HANDOFF19067/3c44a458… stay unchanged.

## Observed candidates

- Exact Homebrew interpreter: `/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14`; 52448 bytes / SHA256 `cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43`. Isolated `-I -S` standard-library metadata returned CPython3.14.3, Clang17, arm64, cpython-314, SOABI cpython-314-darwin, macosx-26.0-arm64. Its linked Python.framework binary is 5438400 / `e5728c35bdc26dee85e45b3fb94780afc1c9f97ced6b0af64d54e4eab3422e0a`; otool also lists system libSystem. This is observed identity, not a product execution result.
- Bundled Codex candidate resolves to `/Users/deepankerseth/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3.12`, 18058560 / `b33be71b340c3829b6610a70cf5a89123a11d0afd23bc8ec5de385b410efb43a`. Root's brief reports3.12.14 and installed Pydantic/core/transitive metadata, with no psycopg/binary. No installed package was imported. Select the observed Homebrew3.14 interpreter plus a fresh isolated environment; do not inherit the bundled package installation or its provenance.
- Homebrew bundled installer wheel: pip-26.0-py3-none-any.whl, 1787564 / `1ab61ea65559aee4de1f1775468577d54c3e5850cf0ee1ccdef45510c9a6102a`. Its bytes were hashed, not executed.
- Docker CLI resolves `/Applications/Docker.app/Contents/Resources/bin/docker`, 42998560 / `1ab15b88db480318cc18a8b9def555e21b3c6afae1543bfa28191ec9b4fc8ce0`; observed client/engine29.8.1, Docker Desktop4.93.0(240920), linux/arm64 server.
- A local PostgreSQL candidate is already present: image ID and RepoDigest both `sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2`, RepoDigest `postgres@sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2`, linux/arm64, created2026-08-13T19:17:15.385105296Z. Inventory tag was18-alpine; the proposal uses the immutable ID with pull disabled. Exact PostgreSQL/psql/pgcrypto versions and installed extension availability were not observed: no image process/container ran. Other inventory entries were not inspected or adopted; no RET/ACT0 image/apparatus ownership is reused.

### Qualified metadata invocation actually used

Before Docker invocation, hashed the CLI and verified `/var/run/docker.sock` is a local Unix socket and `/private/tmp/act1-native-metadata-config-20261004-f2` does not exist. Commands used exactly:

```text
env -i PATH=/usr/bin:/bin /usr/local/bin/docker --config /private/tmp/act1-native-metadata-config-20261004-f2 --host unix:///var/run/docker.sock version --format '{{json .}}'
env -i PATH=/usr/bin:/bin /usr/local/bin/docker --config /private/tmp/act1-native-metadata-config-20261004-f2 --host unix:///var/run/docker.sock image ls --no-trunc --digests --format '{{json .}}'
env -i PATH=/usr/bin:/bin /usr/local/bin/docker --config /private/tmp/act1-native-metadata-config-20261004-f2 --host unix:///var/run/docker.sock image inspect sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2 --format '{{json .Id}} {{json .RepoDigests}} {{json .Architecture}} {{json .Os}} {{json .Created}} {{json .RootFS.Layers}}'
```

Each used require_escalated and succeeded. No config directory was created. Empty environment removes inherited context/proxy/TLS variables; explicit --config avoids the user's client configuration and credential subtree, and --host pins the local socket. These CLI flag meanings were checked against [official Docker documentation](https://docs.docker.com/reference/cli/docker/). No container listing, image configuration/credentials, remote context, pull/build or existing DB connection was inspected. Inventory's incidental aggregate container-count field was not used.

## Exact absent artifacts: one acquisition/install proposal

Root's permitted installed-distribution metadata found no psycopg/binary in either candidate. Official publisher JSON was read in memory, using isolated standard-library urllib; **no executable wheel was downloaded or installed**. The following exact seven-wheel candidate meets Python>=3.12 and current psycopg[binary]==3.3.4. Pydantic versions are runtime fixture choices, with no change to product declarations.

| Exact wheel | Bytes | SHA256 | Official metadata |
|---|---:|---|---|
| psycopg-3.3.4-py3-none-any.whl | 213001 | b6bbc25ccf05c8fad3b061d9db2ef0909a555171b84b07f29458a447253d679a | [PyPI](https://pypi.org/pypi/psycopg/3.3.4/json) |
| psycopg_binary-3.3.4-cp314-cp314-macosx_11_0_arm64.whl | 4687023 | 1fbaa292a3c8bb61b45df1ad3da1908ccee7cb889db9425e3557d9e34e2a4829 | [PyPI](https://pypi.org/pypi/psycopg-binary/3.3.4/json) |
| pydantic-2.13.5-py3-none-any.whl | 472589 | 346a034f080da3755d8e9cb5e00e8b07de1d39e4f6e2c87d8ab7cafa0b269a73 | [PyPI](https://pypi.org/pypi/pydantic/2.13.5/json) |
| pydantic_core-2.46.5-cp314-cp314-macosx_11_0_arm64.whl | 1920497 | 1a353f84de772f423b5ffb11d7ae352fbbef0f446f3c0b0af0f8236d7233606e | [PyPI](https://pypi.org/pypi/pydantic-core/2.46.5/json) |
| annotated_types-0.8.0-py3-none-any.whl | 13427 | f072f4d804ea359e4eaf198b1af7a8b0943881a87f31bb764f8bf219bb9419e0 | [PyPI](https://pypi.org/pypi/annotated-types/0.8.0/json) |
| typing_inspection-0.4.4-py3-none-any.whl | 14750 | 65b8397ba37ccbce054456aaccddfc91e6e3083c92824df348d96ca832f3f147 | [PyPI](https://pypi.org/pypi/typing-inspection/0.4.4/json) |
| typing_extensions-4.16.0-py3-none-any.whl | 45571 | 481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8 | [PyPI](https://pypi.org/pypi/typing-extensions/4.16.0/json) |

All selected publisher entries are unyanked. Pydantic2.13.5 requires core==2.46.5, annotated-types>=0.6, typing-extensions>=4.14.1, typing-inspection>=0.4.2; inspection0.4.4 raises typing-extensions minimum to4.15.0. This seven-wheel closure meets those markers. Windows timezone/email/test/dev extras are not selected. Binary installation bundles its own libpq; exact loaded libpq numeric version is unobserved and must be recorded during the separately authorized operation. [Publisher installation documentation](https://www.psycopg.org/psycopg3/docs/basic/install.html#binary-installation) and [3.3.4 implementation-selection source](https://raw.githubusercontent.com/psycopg/psycopg/3.3.4/psycopg/psycopg/pq/__init__.py) support forcing PSYCOPG_IMPL=binary so missing binary fails instead of falling back.

**One concrete acquisition/install step for separate review:** exclusively create `R=/private/tmp/libration-act1-f2-20261004` (stop if present), create a fresh venv there with the pinned Homebrew interpreter and its bundled ensurepip, download only the seven selected files from their exact files.pythonhosted.org URLs in the linked version JSON, verify filename/byte length/SHA256 before extraction/install, then install offline with:

```text
R/venv/bin/python3 -I -m pip --isolated install --no-index --no-deps --no-cache-dir --require-hashes -r R/wheels.lock
```

wheels.lock contains the seven exact local wheel paths with the table's --hash=sha256 values; no resolver/source build is allowed. Use an empty child environment and PIP_CONFIG_FILE=/dev/null to disable config-file loading; no package-manager credentials or cache are inspected. Side effects: public HTTPS downloads totaling7366858 bytes, fresh R/wheels, R/venv and installation metadata; execution of the pinned bundled installer. No system/bundled environment changes, registry image acquisition, product dependency change or native test occurs in this acquisition step. Preserve installer output/hash verification as operation evidence. The directory names in this report are proposals only and were not created.

## One future owned operation for two selectors

Proposed stable names:

- R as above; product snapshot `R/product`, containing only the 22 modules/eight empty initializers from SOURCE-CLOSURE at committed f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. No working-tree imports, .pth loading or broad product checkout.
- Native payload/ledger inputs `R/migrations`: the exact full128 SQL stream already bound by filename7028/a3bbf1dd… and content16010/4d36f4f6…; frozen witness copied byte-exact to `R/test_activation_incumbent.py`.
- Container `act1-incumbent-f2-20261004`; owner label `libration.act1.owner=act1-f2-20261004`; record its returned CID at `R/cid.txt`. Endpoint **127.0.0.1:55441**, exclusive database **act1_incumbent_f2_20261004**, creator/fixture login **act1_fixture_f2**, application login **spine_app**.
- Evidence `R/two-cases.json`, `R/bootstrap.txt`, `R/native-identities.json`, `R/retirement.json`; afterward publish only these fictional/redacted operation records to a separately authorized ordinary exchange evidence destination. No evidence destination is granted by this preparation brief.

The later packet must authorize ownership, creation/use/retirement and these exact bindings before any connection. On a name/path/port collision or identity mismatch, stop without adopting/deleting an existing object or choosing an ambient fallback.

### Ordered operation, proposed only

1. Acquire the isolated environment as above. Recheck pinned interpreter/framework/installer/image/witness/product/migration identities. From this clean interpreter, native imports can be explicitly authorized once; record exact versions/module locations and bundled libpq version, binary implementation and UTC zoneinfo. No product import precedes fixture ownership. If a native import/version/location or extension check fails, retain apparatus failure and stop before the cases.
2. Create exactly one new container using the immutable image ID, `--pull never`, `--restart no`, the proposed name/owner label, `--publish 127.0.0.1:55441:5432`, and fresh `--tmpfs /var/lib/postgresql:rw,nosuid,nodev,size=536870912`; no existing data/host mount. Set POSTGRES_USER=act1_fixture_f2, POSTGRES_DB=act1_incumbent_f2_20261004, POSTGRES_HOST_AUTH_METHOD=scram-sha-256, POSTGRES_INITDB_ARGS='--auth-host=scram-sha-256 --auth-local=trust', and a newly generated private bootstrap password carried only in the owner process/child environment. No existing config/credential is used. Bind the operation to the newly returned CID; all later exec/stop/remove commands use only that CID. A bounded owned readiness check is allowed by the future packet; no scan of other containers or databases.
3. Bootstrap only this new cluster/database as act1_fixture_f2. The creator is the isolated cluster's LOGIN superuser/object owner; it is the fixture writer, never the send connection. Apply every SQL file0001–0128 in the declared order using the image's `psql -X -v ON_ERROR_STOP=1` and explicit database/user. Each original blob is hashed first. Substitute only the single SQL literal `'(computed by the apply harness at apply time)'` with the original blob's SHA256 in memory before applying; static source inspection confirmed exactly one such literal in all128 files. Keep original input and applied-stream hashes in evidence. No migration helper is imported. Compare the installed schema_migrations rows/version/hash to all128 original hashes before case setup. Record server/psql/pgcrypto identities and extension version; missing pgcrypto or DDL/ledger failure is apparatus failure, not safety red.
4. **NOLOGIN arrangement:** 0116 creates spine_app NOLOGIN, NOSUPERUSER/NOBYPASSRLS, nonowner, with broad grants/default privileges. The frozen witness requires info.user and current_user both equal spine_app. SET ROLE through the creator would fail that contract. In this newly owned isolated cluster only, explicitly ALTER ROLE spine_app LOGIN with a new ephemeral password, retaining all nonowner/RLS flags and original grants. No product migration is changed. Creator's login/effective role stays act1_fixture_f2. No extra ownership role is needed. Verify the role/table ownership and exact login/effective identity through the owned connections.
5. Run exactly two fresh TestCase instances, baseline first, using the caller below. Controlled child environment contains only necessary PATH, PSYCOPG_IMPL=binary, SPINE_PAGE_BASE_URL=https://notice.example.edu, TZ=UTC; use Python -I -S and explicit clean package/product roots. Supply creator/app passwords privately through the owner-controlled input, never argv or evidence. Both connections are created only after the packet/CID/endpoint/database ownership binding, with host/port/db/user/password explicit, application_name fixed, connect_timeout=5, autocommit=True, tuple rows and READ COMMITTED. No PG environment/service/default database fallback. Product entropy is allowed by this exact operation; FakeSMS is the sole wire object, no real SMS/email provider or URL request.
6. Collect TestResult failures/errors/skips, each case's evidence before/after/result/exception/callbacks and the exact signed artifact. Fresh setUp generates a different campus/notice for each selector. Baseline succeeds only with its exact one-fake-call oracle; companion's incumbent normal-return violation is expected behavioral red. A setup/import/native exception remains an error; do not reinterpret it as red/refusal. Baseline failure stops before safety. An unexpected exception's traceback/structured evidence is retained with credentials removed. No typed D3 refusal/authorized-positive acceptance is claimed.
7. In finally, close every owned connection/process pipe; restore spine_app NOLOGIN if available, then stop/remove only the recorded owned CID and its fresh tmpfs data. Retain evidence before retirement. No DELETE/TRUNCATE of append-only fixture rows or broad Docker removal/prune. Never remove an object after failed ownership binding. Record CID/image/label/retirement success or exact failure; no orphan or cleanup success claim without evidence. Preserve R/evidence and environment for inspection; no recursive host deletion is proposed.

### Small caller body for later authorization

This body is a proposal embedded in this report; no caller file was created or run. The owner passes only its newly bound connection parameters/passwords via stdin. R is a closed literal in the future payload. It imports the byte-checked frozen witness via runpy; that witness's missing-fixture discovery mode is not used.

```python
import json, pathlib, runpy, sys, unittest
R = pathlib.Path("/private/tmp/libration-act1-f2-20261004")
sys.path[:0] = [str(R / "product"),
               str(R / "venv/lib/python3.14/site-packages")]
import psycopg
from psycopg.rows import tuple_row
Witness = runpy.run_path(str(R / "test_activation_incumbent.py"))["IncumbentAuthority"]
owned = json.load(sys.stdin)  # supplied only after CID/endpoint ownership binding
assert (owned["host"], owned["port"], owned["database"], owned["fixture_role"]) == (
    "127.0.0.1", 55441, "act1_incumbent_f2_20261004", "act1_fixture_f2")
selectors = [
    "test_baseline_only_reaches_fake_without_campus_authority",
    "test_safety_requires_refusal_before_claim_and_preserves_queue",
]
records = []
for name in selectors:
    connections = []
    try:
        for role, password in [(owned["fixture_role"], owned["fixture_password"]),
                               ("spine_app", owned["app_password"])]:
            connections.append(psycopg.connect(
                host=owned["host"], port=owned["port"], dbname=owned["database"],
                user=role, password=password, connect_timeout=5,
                application_name="act1-incumbent-f2-20261004",
                autocommit=True, row_factory=tuple_row))
            connections[-1].execute(
                "SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL READ COMMITTED")
        case = Witness(name, fixture_connection=connections[0],
                       send_connection=connections[1], host=owned["host"],
                       port=owned["port"], database=owned["database"],
                       fixture_role=owned["fixture_role"])
        result = unittest.TestResult()
        case.run(result)
        records.append({"selector": name, "tests_run": result.testsRun,
                        "errors": [text for _, text in result.errors],
                        "failures": [text for _, text in result.failures],
                        "skipped": [reason for _, reason in result.skipped],
                        "evidence": case.evidence,
                        "artifact": getattr(case, "artifact", None)})
        (R / "two-cases.json").write_text(json.dumps(records, indent=2) + "\n")
        if result.errors or result.skipped or (name == selectors[0] and result.failures):
            break
    finally:
        for connection in reversed(connections):
            connection.close()
```

A connection/caller/evidence serialization failure is an owner-level apparatus error captured in bootstrap/native operation evidence; it never manufactures a TestCase result. Strict JSON serialization prevents silently replacing unsupported values with lossy strings. The owner must retain evidence and retire its CID even if the caller process fails. This is a two-selector caller, not a replacement runner/framework or an ACT0 apparatus adoption.

## Smallest next action

Different checker/root review this concrete artifact set, isolated LOGIN arrangement and one owned operation. The next separately authorized action is the **seven-wheel clean environment acquisition/install** (7366858 bytes), followed within the same accepted operation by the new exclusive PostgreSQL fixture and the two selectors. There is no need for another product-source closure plan or image pull. Remaining unknowns are downloaded/native bits verification, numeric engine/libpq/pgcrypto identities and actual ownership/bootstrap/evidence/retirement results; those can be measured only in the proposed owned operation. D3 product-cure contract and post-cure acceptance remain open.

No refusal occurred in these permitted metadata steps. No native package/product import, package install/download, image pull/build, container creation/probe/adoption, DB/test/provider action, private/held-source read, Q39–Q45 continuation, RET/ACT0 reuse or Git mutation occurred. **UNRUN; no self-acceptance.**

## Correction — exact F1–F3 payloads, 2026-10-04

The original19111-byte prefix is preserved. The independently reviewed native door13298/f5f1281726f412cb95eabf0dff2023841722fabc47818cdf1b291827e2736707 requires executable F1–F3 corrections. The original inline caller/operation above is superseded where inconsistent by:

- source/act1-two-case-native-2026-10-04/operate.py: 48557 bytes / SHA256 26a60570c4d7af75d84356609688767e006f7103d5fee13a79fd887cdccfa5fc.
- source/act1-two-case-native-2026-10-04/case_caller.py: 12588 bytes / SHA256 604d75c4a9a28c60309107461ea464f8064d7b4be417eeeccf3f895930275750.
- source/act1-two-case-native-2026-10-04/HANDOFF.md carries scope, dispatches, deadlines and limits; its exact identity is returned in the new handback receipt.

Both connects bind sslmode=disable, gssencmode=disable and passfile=/dev/null. Structured classification requires the completed baseline and expected incumbent safety failure at the frozen line327 with exact normal callback/row evidence. A and B have separate explicit dispatches; acquisition ends before native/product imports or Docker. Fixed origin/main158-file materialization, fresh apparatus nonce/CID ownership, uncertain-create recovery, numeric deadlines, all-exit cleanup and sanitized publication are concrete. Both payloads passed AST/compile-only/static identity checks; neither ran. All acquisition/native/database/test behavior remains UNRUN, pending distinct checker/root acceptance. A acceptance does not authorize B. Prior witness/source-closure artifacts remain unchanged.

## Command-boundary correction — 2026-10-04

The preceding20679-byte report is preserved. source/act1-two-case-native-2026-10-04/operate.py is now48596 bytes / SHA256 01aca2bd52e482427d6061d0c52b294945c90efe9bb0350ab520802e8ef529b9: acquisition venv creation explicitly uses -I -S -B, and CID-owned pg_isready explicitly targets -h 127.0.0.1 -p 5432. These two commands and this source identity supersede the earlier candidate where inconsistent. The caller remains12588/604d75c4a9a28c60309107461ea464f8064d7b4be417eeeccf3f895930275750. Both changes precede acquisition; source-hash receipt binding is unchanged and no oldreceipt adaptation exists. AST/compile-only passed; no run/download/install/import/Docker/SQL/test/Git action occurred. Both stages remain unarmed/UNRUN for independent checker/root disposition.

## B2 controller/path correction (2026-10-04; source only)

First B is preserved apparatus failure before any subprocess; cases UNRUN. Supersede prior B working/public paths and dispatch with exclusive R/attempt-b2 and /Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/evidence/act1-two-case-native-2026-10-04/attempt-b2/RESULT.json. All new captures/config/materialized source/case/retirement metadata stay in the fresh attempt; collision refuses. A and first-B bytes are untouched.

B2 verifies A receipt174090/506e230a7d02dd409f4ccb461274184ac1971508644268c9b86e48abb2d72544, A intent286/2dac5df4d83cd2549044770e75938de5e2f664ecb52ec8b9bdf622d348813a2c, original A owner01aca2bd52e482427d6061d0c52b294945c90efe9bb0350ab520802e8ef529b9 and caller604d75c4a9a28c60309107461ea464f8064d7b4be417eeeccf3f895930275750, every acquired wheel/installed/native identity, and separately binds corrected controller/caller in fresh intent. No acquisition adaptation/rerun.

Frozen operate.py 49849 / 9f52895a8494f414eaf00c87e76a9f4e202f12f95e4b322ae97c470b4e6bd8b8; case_caller.py 12637 / 4f4e7e51588fee826add34a60b89387f37982aaf67c664554e855b678e1a1c3d. AST parse+compile-only PASS. Full command is in source/HANDOFF.md; stage B dispatch becomes ACT1-TWO-CASES-B2-20261004. B2 remains UNRUN pending different-checker/root review and separate authorization. Fixture/witness/hold boundaries are unchanged.
