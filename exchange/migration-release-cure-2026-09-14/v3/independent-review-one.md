# Migration cure v3 — independent review one

Reviewer: `/root/migration_cure_review_one`; made none of the candidate.
Model/effort inherited; actual served identity not independently established.
T0 report-only review and fictional local database verification for a proposed
T2/T3 release-integrity change.

**Current scoped verdict: candidate correctness SAFE; integration package NOT
READY.** The new Unicode/E-prefix failure is cured by a coherent restriction
on the supported unquoted alphabet. My earlier CR/reset/encoding findings remain
cured. No remaining blocking candidate defect was established in this bounded
recheck. The normal-suite test placement, complete oracle and authority steps
remain owed; this is not an approval of a complete landing package or deployment.

The second reader's refusal of v2 is valid. My earlier v2 recheck closed my three
specific findings, but did not expose that reader's new failure; it must not be
relayed as an overall clearance of v2 in the presence of its actual refusal.
Neither older candidate nor older verdict was edited here. This report cannot
lift any HOLD, retrospectively approve v2, or substitute for a founder act.

## Exact candidate and observed cure

| Artifact | SHA-256 |
| --- | --- |
| `candidate/infra/migrate.sh` | `01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c` |
| `candidate/infra/migrate.py` | `daded664f5474edbd285b13c406d642f372768bc06b98e85156fe07fd70ab27c` |
| `candidate.patch` | `37bb165b68e0f2e7bdaee1208932b2872b585e875243cdd44fa255c23755fb75` |
| `v2-to-v3.patch` | `e56c322417f776496439e52bb34c27e5ed6c32a4200a5df7da18908685905fb9` |

I read the complete helper, v2-to-v3 diff, v3 README, new identifier tests, and the
second reader's complete v2 refusal and exact witness. All six v3 manifest
members match. Applying the finite patch only to an owned temporary
reconstruction produces exactly the two named candidate files, byte-for-byte.
The reconstruction was removed. The v1 and v2 source manifests also remain
unchanged; no source, historical test, verdict, implementation or Git ref was
modified by this review.

I ran the second reader's exact Unicode witness unchanged against v3. The source
contains the previously admitted unquoted domain literal
`éE'first\'; COMMIT; --';`. It now exits 1 during capture, with no connection
progress line and the explicit non-ASCII-unquoted-token refusal. Direct database
reads show no schema, effects or ledger. The retained result records retry as
inapplicable because no ambiguous state exists. The old witness's source and
expectation were not changed.

## Why the restriction is coherent

The prior defect arose because the E-prefix test used an ASCII identifier-boundary
rule while the lexer admitted non-ASCII unquoted identifier bytes. V3 resolves
that mismatch at the admission boundary: every byte outside a consumed comment,
supported string, dollar body or quoted identifier is checked for byte value
128 or above and refused before unquoted token acceptance. This is a complete
restriction on that unsupported byte range, not a special case for `éE`, one
Unicode length, a script or a particular type name.

The existing ASCII word matcher consumes only ASCII identifier bytes, so it
cannot consume a non-ASCII continuation past this check. UTF-8 validity is still
checked over the whole source. Quoted/comment regions retain their original
bytes rather than being normalized, transliterated or rewritten. The unchanged
E-prefix test therefore no longer encounters the demonstrated unsupported
unquoted Unicode prefix. This reasoning covers the stated alphabet restriction;
it is not a proof that this small scanner implements all PostgreSQL grammar.

The capability cost is limited and explicit: future SQL cannot use unquoted
Unicode identifiers. Quoted Unicode identifiers, UTF-8 values, comments and
ASCII-tagged dollar bodies remain available. These retain the platform's needed
multilingual data and wording capabilities; internal SQL identifier spelling is
not a restriction on what a member can report or receive. A future migration
that needs an unsupported syntax must obtain a reviewed contract extension.
An already-applied migration must never be rewritten merely to satisfy this
restriction; preexisting incompatible history would need separate assessment.

I independently read all 123 named-main migration source bytes through the finite
Git inventory at `eb18e296d91b619dfa7359eb26694c789e6d84c7`, compared their digests
with `corpus-contract.json`, and ran the exact v3 `capture()` over temporary
unchanged copies. Every file passes with its original digest, and 0124 is
excluded. `review-one-corpus.json` records that comparison. This verifies lexical
compatibility of the actual corpus; it is not a fresh database bootstrap claim.

## Fresh real-PostgreSQL evidence

| Suite run unchanged by this reviewer | Result |
| --- | --- |
| Second reader's exact Unicode failure | 1 test, OK, 1.372s |
| My prior CR/reset/ambient-encoding confirmation | 3 tests, OK, 2.242s |
| Maker's explicit identifier contract | 3 tests, OK, 2.762s |
| Existing v2 settings/whitespace contract | 5 tests, OK, 3.513s |

These are top-level unittest counts, and suites overlap in their properties.
The identifier suite's six unquoted Unicode variants refuse before a deliberately
nonexistent target connection; its five ASCII identifier suffix variants expose
and refuse the internal COMMIT. Its positive real-SQL case exercises quoted
Unicode domain, function and table names, Unicode comments, ordinary strings
and a dollar body. Stored values are exactly:

```text
café — 世界 🕊|first\|café 世界
```

The ledger digest equals the original UTF-8 source digest. The prior three-case
confirmation still refuses CR-hidden COMMIT and RESET ALL before schema creation,
and corrects ambient LATIN1 so source `café` is stored as `café`. The settings
suite preserves valid CR/CRLF source hashing, nondefault parser/encoding values,
preconnection setting refusals, SQL_ASCII server refusal and vertical-tab/form-
feed transaction-boundary refusal. The settings implementation is unchanged
from the independently rechecked v2; these are fresh execution checks on v3.

I did not rerun the 19-test full migration matrix or the seven-case prior boundary
suite in this recheck. Their v3 results in the maker README remain attributed to
the maker. No complete oracle or CI result is claimed by this report. This
proportional recheck exercises the changed boundary, retained critical controls,
positive capabilities and all actual source files without rerunning an unrelated
platform oracle.

| Retained fresh result | SHA-256 |
| --- | --- |
| `review-one-unicode-results.json` | `02ac588b0aedacd81df01a8025c4c7ccf0550c145709ca8f4a37027c9ef057f2` |
| `review-one-unicode-tests.txt` | `7b44bc3f9ca15875cd9d0f5077ff3be41d0abb78d6fe57ff5b53e890a47c7e90` |
| `review-one-prior-results.json` | `0f39935782779e3a08ee1886f321738bf79ba9155a25bba84af9f529f8c87572` |
| `review-one-prior-tests.txt` | `98567d89cef31e945c7e23ab2abb2ce2a4ef3929c71a72aa0a4dc19e187b3bc2` |
| `review-one-identifier-results.json` | `29089a1b55f99fedd8a66cdffc2401c924494f703fa60a5e19e090a9c7974b50` |
| `review-one-identifier-tests.txt` | `3b46967fd2e8f74e0ae5ee8fa80c8075a7cc21296f79a4394ece07b43f91427d` |
| `review-one-settings-results.json` | `dab91e086a131cfbe920fb3236d29e9729e2d007586ba0b9c1423201cdba33d7` |
| `review-one-settings-tests.txt` | `f32529b731218ecb16cac7541791caa87bec6cd86c3b0cab3950027dc52a5c2a` |

The unchanged scripts are `v2/review-two-unicode-boundary.py`,
`../review-one-confirmation.py`, `v3/test_identifier_contract.py` and
`v2/test_settings_contract.py` relative to the migration-cure preparation root
(the confirmation script is at that root; `../` here describes its location from
v3). Run them from the repository root with RUNNER pointing to the v3 wrapper,
RESULTS to a fresh v3 path and `PYTHONDONTWRITEBYTECODE=1`. The result files retain
normal-transport psql outputs and database observations.

All four owned runs used real PostgreSQL/psql 18.6 on aarch64, the unchanged Docker
transport and already-local immutable image. No network, published port, host
mount or persistent volume was used; root was read-only, storage temporary and
CPU/memory/processes bounded. Exact-name cleanup returned 0 for
`libration-migration-cure-a5123bda11a6`,
`libration-migration-cure-e249050ece63`,
`libration-migration-cure-840f6a854587` and
`libration-migration-cure-77aa8d07ae58`. The shared image was retained. No process
or container remains running from this review.

## Integration and release obligations remain

The current complete patch still carries only the runner wrapper and helper.
It contains no maintained normal-suite regression module. Before integration
is ready, preserve meaningful real-PostgreSQL release-runner regressions under
the existing `packages/spine/tests/test*.py` discovery: repeat/pending suffix,
history/checksum integrity, lock continuity, rollback/interruption/retry, and
the CR/reset/encoding/Unicode boundary failures. Standalone captures and ordinary
bootstrap alone do not protect future changes. No new oracle row, acceptance
rule or safeguard bypass is requested. That integrated code/test candidate needs
its own review and the existing complete oracle.

The release-host Python/psql installation and supported versions, actual owner
permissions, managed database/TLS/network configuration, server crash/failover,
backup/PITR and deployment are unqualified here. UTF-8 server/client and the
known parser environment remain mechanically required. Reviewed routines and
owner calls remain trusted; the helper is not a hostile-owner sandbox and the
cooperating-session advisory lock is not a fence around arbitrary privileged
SQL. Existing ambiguous history is still a separately assessed recovery problem.

No protected source, parked package, doctrine HOLD, vault, real person-data,
credential, cloud account, purchase, reserved enactment, activation or founder
resource decision was touched or inferred.

**Recorded stop:** this bounded review is complete. The next dependent act is
the other independent reader's verdict and the parent's integration/authority
process. No implementation, test, oracle, gate, landing or continuation is armed
by this reviewer.

CURRENT SCOPED VERDICT: CANDIDATE CORRECTNESS SAFE; INTEGRATION PACKAGE NOT READY

**Reproduction-path clarification:** the paragraph above mixed relative bases.
These are the four exact script paths from the repository root; use these:

- `exchange/migration-release-cure-2026-09-14/v2/review-two-unicode-boundary.py`
- `exchange/migration-release-cure-2026-09-14/review-one-confirmation.py`
- `exchange/migration-release-cure-2026-09-14/v3/test_identifier_contract.py`
- `exchange/migration-release-cure-2026-09-14/v2/test_settings_contract.py`

The tested candidate remains the v3 wrapper. This path clarification changes no
source, test, result or verdict.

CURRENT SCOPED VERDICT: CANDIDATE CORRECTNESS SAFE; INTEGRATION PACKAGE NOT READY
