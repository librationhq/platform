# Effective-spend rehearsal run01 — failed, evidence preserved

**Disposition: FAIL.** The saved run executed all **28 selected methods: 27 passed, one failed, zero errors, skips, expected failures or unexpected successes**. Both child and parent recorded `passed: false`; child exit code is **1**. The exact-cost failure is a substantive unresolved result, not a pass with a harmless warning. Do not rerun this unchanged selection or claim effective-spend qualification from it.

Independent saved-artifact audit, **2026-09-23 IST**. I authored none of the selected product, tests, fixtures or instrument. This is T0/off-cliff report-only work; I read and rehashed saved inputs/results with Python's standard library, parsed source without importing it, and wrote only this report. I did not execute the target, SQL, Docker, provider code or a new rehearsal. The run's own Docker creation timestamp is `2026-09-19T21:21:02.163192625Z`; the date of this audit does not redatetime that execution. The task's process handle was reported missing by the orchestrator; this audit relies on the completed parent/child artifacts, not an inferred live process.

## Exact artifacts inspected

Paths below are relative to this rehearsal directory unless prefixed `../`.

| Artifact | SHA-256 |
|---|---|
| Disabled `run_db.py` | `d08939c02d9176a00f78fc075158e022b2332676ff1f1f3e57ecd4fc5589c6a3` |
| Disabled `SELECTION.json` | `fcee70b8b5649e707558991fb00f6e45fe91b1086d7f59be7e495cdc4f962eff` |
| `launcher.patch` | `d872ade8f999b74bb2ecbe4b84962a5d153674c6aaec5b9ca85763800d0d83b3` |
| `READINESS.md` | `f81f7a71adac3da69d80a2f69590206014ece93f276316bc98ab23882c6cfc75` |
| Enabled `run_db-enabled.py` | `06d39ea5899490189262435c853bd822482d515fd7106abc87d5ac67fc706925` |
| Enabled `SELECTION-enabled.json` | `08d118972edd11cb9922ce25d9733afc3a7a73beca3822d48418579c3b97e242` |
| `enabling-only.patch` | `170906c135c2b707d14c65e4593e38dace5be583811abd1d5c727f84dcc445c2` |
| `run01/parent-results.json` | `ad8d2428fce67f50ae144a70abb127c3cc7df21658d3a2d9c2c438e821f9e26e` |
| `run01/child-results.json` | `6cc4a04456810e21122cf4e2fc9906a408b5382c660542f33dd82372ee6abe83` |
| `run01/tests.txt` | `5977bc458f409e0dac0d6d67be13269059a49ac3d6b969d47197e6a1e533a19d` |
| `run01/child-terminal.txt` | `36c7f968ddaa1fe51d08b3a80b1389987ba4c342108a8056c6488cb6863a68d1` |
| `../tests/PREPARATION-v2.json` | `7e8777cc19d5538d077aa7b6f992531c1a8d56e3ba6f7e26dfda5189f4b798b5` |
| `../tests/test_effective.py` | `0da3707568b35faf75f1790ec77f6f3af359d53cefb2b83c18c6af7b84d4bbc1` |
| `../tests/legacy-bootstrap-v2.sql` | `00c67c083158044df47a95f2741dff151ae29a5f678efb904669e23c46a91a83` |
| `../BINDINGS.json` | `b22a440668ffcbced71dfc9ca2dc9b186089e2a24ae23a718dfb4d014e53eb0c` |

The three enabled review references are source review `ee7cd528e71f2f8d6de207919a9ac5a58dfac8a3921a24f6198bfdc34d59a6fc`, source/test review `aac3119d9636b7ba261baf2d65a1653c6ba29d59fea90845e29fb59e5de8d793`, and the readiness hash above. Their presence supports the preparation history; it cannot overrule the measured failure.

## Binding and execution audit

The parent-recorded runner, selection, runtime and preflight prerequisite hashes agree with their files and selection. Its three saved output hashes agree with the actual child/test/terminal files. I rehashed **505 structured `path`/`sha256` reference occurrences over 273 distinct resolved paths** in the enabled selection and test preparation, with zero hash or declared-size mismatches. Separately, the runtime manifest contains **602 such hashed reference occurrences over 599 distinct paths**, all matching. These are reference/file counts, not test counts.

The enabled selection differs from the preserved disabled selection only in `execution_enabled`, `required_reviews` and `unmet_prerequisites`. The enabling patch exactly reproduces the two file differences. All six operational function ASTs are unchanged; the runner delta is its descriptive docstring and selector filename/hash. I read the complete enabled launcher and complete selected 167-line parent lifecycle (`aa84bfe168aba57c19037a4933b8d1517e7d9eead4e3640c8fe448c8755b9e13`).

The run's **45 selected whole-module origins** exactly match the selection, including **four genuinely empty package initializer files**. It adds only the observation, effective-spend test and effective-spend relay aliases to the predecessor42 and replaces only `packages.spine.understand.spend`. No ordered-observer successor is selected. The module inventory digest is `2dd6e7daa3541a726e34647330970ec98a6f7be781610869d6ddb229f10c9313`.

All **149 ordered SQL inputs** match the saved application list, and all 149 corresponding `psql -X ... -v ON_ERROR_STOP=1 -q` commands returned zero. The exact recipe is predecessor146[:144], corrected bootstrap-v2 at index144, predecessor146[144:] at indices145–146, effective schema at147 and fixture at148. Thus every original SQL input retains its relative order. SQL inventory digest: `848a10006aa5a626ff380c875a79652d39f9264d3d05c3d0d4cd93a61e226bb2`. The corrected bootstrap now actually ran before installation of terminal/observation schemas. Its explicit SQL transaction context is a cooperating declaration, not evidence that Python's owner registry executed during bootstrap.

All **28 unique discovered method IDs** exactly match the selection and text transcript. The split is **9 composition + 8 acceptance + 5 terminal + 6 effective-spend** methods. All predecessor22 and five new effective methods passed; one new effective method failed. There is no hidden inherited helper suite or skipped selected method in the saved result.

## Failure and the precise coverage boundary

`inference_effective_spend_contracts.EffectiveContracts.test_exact_numeric_cap_latest_prices_and_no_ceiling` failed at `../tests/test_effective.py:171`:

```text
AssertionError: Decimal('18446744073709.551720000000000000000000')
            != Decimal('18446744073709.551734')
```

The test inserted a legacy run with both counts equal to `2**63 - 1`, alongside the terminal priced at `$0.000120`. The asserted exact sum is `2 * (2**63 - 1) / 1,000,000 + 0.000120`. The recorded actual subtotal is **$0.000014 below** that expected value. This audit establishes the disagreement and its selected code/test basis; the orchestrator separately owns source diagnosis and repair. A later fix requires a preserved reviewed successor and new runtime evidence.

Before this failure, the method reached and passed the initial model-rate calculation, ratified date/serial-ID precedence, and exclusion of the newer SEED price. **It did not reach** its `1e-20` above/equal/below ceiling assertions, nonfinite needed-price handling, the established-zero/nonfinite-price case, public `AccountingUnavailable` behavior, or absent-policy/no-ceiling behavior. The `EFFECTIVE_DECIMAL` completion marker is absent. Those branches are not qualified by this run, even though they exist in the source and earlier static review described them. The saved failure is not evidence that any one of those later branches itself fails.

The five passing effective methods provide these bounded results, assessed against their actual assertions and saved markers:

- Terminal/projection union counts one charge, retains terminal logical UTC attribution, and honors half-open legacy month boundaries. Equivalent timezone representation and tenant exclusion pass. The next-month observation timestamp is an explicit supplied fixture; no actual month elapsed.
- Per-field observations replace missing/estimated values with reported values, preserve reported zero, reject unresolved ordering as unavailable, retain 17/5 across later invalid/overflow wire fields, and preserve original meter/health comparison rows. Deliberately contradictory and discarded-observation fixtures exercise consumer boundaries; they do not establish a naturally late producer or a natural crash.
- Real insert/deferred-COMMIT faults (`PX951`/`PX952`) roll back observations. Two actual transaction owners contend and reconcile one immutable result. The observation relay logs a real withheld `COMMIT` plus idle `ReadyForQuery`, tied to attempt, tenant, settlement, run and observation IDs. Exact retry preserves rows, meter and health with no accepted result/run/staging trio.
- Ordinary-role direct mutation and truncate are refused; the wrong scoped runner is refused despite its function grant. Closed shape/protocol/int64/terminal identity negatives reach their expected failures. Historical read/retry survives withdrawal, supersession and shred without authorizing current use. Production entry remains refused.
- Bounded keyset discovery passes. The actual pre-terminal fixture preserves **three settlement snapshots plus one unsettled attempt** through schema installation, including one genuinely associated predecessor result/run. It distinguishes unallocated executed history, proven no-call and unsettled history without inventing terminal meters or month assignments. The fixture's source/wire facts remain declared synthetic SQL inputs, not vendor qualification.

The predecessor22 remain passing regression evidence for their existing bounded dispatch, acceptance and terminal behaviors. The terminal log contains nine `PASS_BLOCKED` observations, four dispatch lost-ACK markers and one each for acceptance, terminal, projection and observation lost ACK. All eight ACK records name `COMMIT`, idle `I`, and `dropped: true`; corresponding tests passed their identity assertions. These markers support the real contention/ACK paths exercised here, not every possible race schedule.

## Runtime and owned cleanup

Measured elapsed times: test runner **112.480 seconds**, child **113.93927008309402 seconds**, parent **136.00682308303658 seconds**. These fit the unchanged child240/parent360-second bounds. The parent logged 162 Docker commands; the only three nonzero returns are early `pg_isready` probes returning2 before readiness. No SQL application or cleanup command failed.

The selected runtime remains Python3.12 with psycopg3.3.4 binary and real Pydantic-core on the bound macOS26.6.2/25G83 arm64 host. Runtime manifest SHA is `9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946`; helper SHA is `82a8d306769d4f47f44a381a6c31096b1910e2daac12a1e4374dd5db8a4355ec`; passed preflight-parent SHA is `e308fe85acd58feb3c922abec4a09bde4a1ddf23a10ad5254664397479217132`. All 390 observed runtime-file hashes, all 394 file-backed entries among 430 final module origins, and all 14 before/15 after native-image hashes still match their files. The added native image is the required real Pydantic-core extension.

Saved startup, runtime and input drift lists are empty, as are forbidden calls, audit refusals and unexpected live threads. All eleven forbidden code identities remained guarded through cleanup; test profiles were restored. Parent/child cache flags are false and both named cache paths remain absent. Host and default public-CA identities were revalidated at cleanup. The two shared-cache system images are identified by dyld path under the explicit host trust basis, not by standalone binary hashes; the default CA directory's contents were not inspected. None of this establishes TLS/provider qualification or a complete hostile-native-code sandbox.

The parent used cached ARM PostgreSQL18.6 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, `--pull=never`, 1GiB/2CPU/256pid bounds and the sole DB publication `127.0.0.1:9878`. Saved inspection shows no host bind mounts. The child lane was bounded to numeric loopback DB9878, HTTP9890 and relay9891; native libpq uses the selected explicit DSNs, not a universal Python socket interception claim.

Exact owned container: `bcaeba3571ae6ddfbdc6b15b79f4f1092367fb30ce7bbb1a97e76d5e3fbba94a`; owner label: `72592f3cc1b240d0b15e2c6c2e00a757`. The saved cleanup sequence checks the same name, ID, label and image, removes that exact container with return0, then obtains an empty name-filtered listing with return0. Parent records `child_reaped: true`, `owned_container_absent: true`, no interruption and the finalization signal cutoff. This proves the instrument's recorded cleanup at completion; I did not issue a fresh Docker/process query during this read-only audit.

## Next action and remaining scope

Preserve this red run and the static reviews. Correct the source defect under the existing scope, preserve the exact-cost assertion, independently review the successor and execute it only through a newly bound reviewed selection. Reassess every assertion after line171 because this run did not execute it. The separately identified decimal-token/Python-integer handling issue is **not discharged** by these results and needs its own corrected-source regression evidence.

No ordered late-observation producer, Q5 event/safety/responsible-human consumer, complete worker recovery, accounting-unavailable UI, atomic spend reservation, production served-model identity, real provider/TLS, field activation, full oracle, canonical integration or full-platform acceptance is established. All work here used fictional local fixtures. No parked campaign package, hold, Git state, production setting, purchase or founder-reserved authority was advanced by this audit.
