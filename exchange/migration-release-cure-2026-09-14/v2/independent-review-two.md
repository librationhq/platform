# Independent migration-cure v2 review two — 2026-09-14

Reviewer: `/root/migration_cure_review_two`; made none of the candidate. Model
and effort inherited; actual served identity is not independently established.
T0 report-only local fictional-data review of a proposed T2/T3 release-integrity
change. Only this report and `review-two-*` evidence files are written. No
product/canon/source, historical SQL, Git ref, gate, deployment, protected source
or parked campaign package was changed.

**Checkpoint: REFUSED.** The exact v2 patch is
`6cec01b7d898e65e86729f01425345c32545717bdc9d69e2c0ba42d9b05c2b4f`.
Its original 19-test matrix and the previous review's three confirmation tests
pass independently. One new normal-transport PostgreSQL witness demonstrates a
remaining P1 transaction-envelope failure at an unquoted Unicode identifier
ending in E. Full final disposition and evidence accounting follow below.

The specific mechanism is `statements()`'s E-string prefix test, which treats
any preceding byte outside `[A-Za-z0-9_$]` as an identifier boundary. A UTF-8
identifier can contain non-ASCII bytes. The valid type literal in this fixture
is therefore classified differently by the scanner and PostgreSQL:

```sql
CREATE DOMAIN éE AS text;
SELECT éE'first\'; COMMIT; --';
SELECT missing_review_unicode_function();
```

The surrounding ordinary fixture opens BEGIN, creates its schema/ledger/effect
table, inserts one effect before these statements, and self-records before a
terminal COMMIT afterward. The complete original bytes are retained in
`review-two-unicode-results.json`. Capture accepts them. PostgreSQL evaluates
the domain literal, commits, and then encounters the deliberately missing
function. The first attempt exits 3; the schema and one effect survive; the
ledger is empty; an identical retry exits 3 with `existing empty ledger;
ambiguous history`. There is no dynamic owner routine, setting mutation,
advisory-lock tampering or transport injection in this witness.

This is not a claim that the named main 0001–0123 corpus fails. It is a defect
in the proposed runner's admitted-input boundary for subsequent migrations.
Its deliberately narrow contract should reject a construct it cannot safely
interpret before connecting. Supporting general Unicode SQL parsing is not
required: rejecting unsupported non-ASCII unquoted tokens is a credible narrow
remedy, while retaining UTF-8 inside strings, quoted identifiers and trusted
routine bodies. A token-aware E-prefix implementation is the other possible
remedy, but needs exact PostgreSQL evidence. No cure is made by this reviewer.

Recorded checkpoint stop: finish the bounded report and existing planned
settings verification, then return this refusal to the parent. No implementation,
new review loop, full oracle, landing or deployment is armed by this reviewer.

## Final independent disposition

**REFUSED for the exact bound v2.** This is one review of v2, with a checkpoint
and final report, and one new P1 finding. It does not overturn the successful
correction of the previous review's three findings. Those exact confirmation
witnesses now pass: CR-hidden transaction control and RESET ALL refuse before
application writes; the ambient LATIN1 case stores the intended `café` text.
The separately planned settings suite also passes, including vertical-tab/form-
feed control boundaries, nondefault parsing/encoding, valid CR source hashing,
and refusal of an SQL_ASCII server before application writes.

### Why the new finding is within this review's scope

The helper says unsupported envelopes fail before connecting and rejects
internal transaction statements specifically to preserve the effects/checksum
commit boundary. This fixture is admitted instead. PostgreSQL's output contains
the evaluated domain value `first\`, corroborating the different lexical
interpretation before the later missing-function error. The observed durable
effect and empty ledger establish the consequence directly; a nonzero exit
alone cannot undo the escaped COMMIT. No assertion about a hostile schema owner
is needed. A deliberately narrow dialect may refuse unquoted Unicode identifiers
altogether, but it cannot accept this one while claiming that boundary holds.

The observed state is preserved in the exact JSON; the test captures the retry
before failing its rollback assertion. The witness source is frozen at SHA-256
`1447bd4c42a2dfeade952b1674b61a0a56eaa9e7bccc5f83f86e3fd573c26311`.
No change to its expectation or the candidate was made after the result.

### What is positively established

I read both complete candidate files and the finite patch, the original maker
report, the first independent failure history, and the public `infra/README.md`
release contract. The relevant `db/apply_harness.py` application loop uses a
separate post-application checksum update; it does not itself exercise this new
runner's repeat or interruption behavior. The proposed wrapper keeps the
explicit release word, separate owner DSN and psql transport. Python's standard
library is the only added release-host requirement; no migration framework or
third-party parser was introduced.

The single-session advisory lock, captured-source manifest, prefix comparison,
pending-only application and in-transaction checksum reconciliation are a sound,
small approach under the stated trusted-owner and supported-SQL boundaries.
The independent full matrix passes on real PostgreSQL and establishes actual
0001–0123 bootstrap/repeat, append once, history refusal, cooperating contender
refusal across commits, SQL rollback/retry, before/after-commit client SIGKILL,
source edit after capture, and required final-query failure. I independently
compared all 123 captured ledger digests with the named main source manifest;
the complete repeat ledger, including applied-at values, is unchanged. These
positive results remain valid even though the additional boundary witness fails.

### Reproduction and bound evidence

Run the new witness from the repository root, selecting a fresh results file:

```bash
PYTHONDONTWRITEBYTECODE=1 \
RUNNER="$PWD/exchange/migration-release-cure-2026-09-14/v2/candidate/infra/migrate.sh" \
RESULTS="$PWD/exchange/migration-release-cure-2026-09-14/v2/review-two-new-reproduction.json" \
python3 exchange/migration-release-cure-2026-09-14/v2/review-two-unicode-boundary.py
```

| Independent run | Observed result | Results SHA-256 |
| --- | --- | --- |
| Original matrix, unchanged | 19 tests, OK, 23.843s | `db497ca746e525382c041bec87b4151fb2e3a7bb8d7072d6e08a13bf9bd00894` |
| Prior review's unchanged confirmation | 3 tests, OK, 2.264s | `3255583d18ef4e59bf2c04ab3ff6dabed5c3f731e49226083c5b3e31d91250ee` |
| Maker's unchanged settings suite | 5 tests, OK, 3.909s | `e6d3c201e4fc8c38f6ce03ec3e3f4cdb5d2376fcb60ba1735b546d918e9c495f` |
| New Unicode identifier boundary | 1 test, 1 failure, 2.022s | `9c1c2bfa6542bebd793fbc7d289101cc7640e11873a264b308081910894a6d81` |

Counts are top-level unittest methods, not independent findings; suites overlap
in the properties they exercise. `review-two-integrity.json` carries the exact
capture/script hashes, all five supplied v2 manifest checks, patch apply-check
exit 0, and the 123-file source/ledger comparison. Its runtime observations name
all four unique containers. Each used PostgreSQL 18.6/aarch64, the existing
immutable local image, network none, no published port or host mount, read-only
root, temporary database storage, 1 GiB memory, 2 CPUs and a 128-process limit.
Each exact-name cleanup returned 0. No test or container remains running from
this review. The shared image was retained.

The actual release wrapper is still
`051164aa1c4c539529c027b8c02de398fe4ebbafda01287cb5091e92664f9730`;
HEAD is `8cdf05de0c1f59aa5f3cbb9bbba02f378873e233`; named main is
`eb18e296d91b619dfa7359eb26694c789e6d84c7`. Unlanded 0124 was excluded.
The proposed wrapper and helper still match
`01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c` and
`3a9ff6b9afddd612cdad3cdfb9f963e96a0f126fd8bf647d60a2349be40ed749`.

### Integration limits and next act

The two-file patch carries no maintained regression module into the ordinary
test discovery. The standalone witnesses are genuine review evidence; they are
not ongoing gate coverage. Before integration, preserve meaningful tests for
repeat/history/lock/rollback/interruption and this lexical refusal through
existing test discovery. No new oracle row or acceptance-rule weakening is
requested by that requirement. That test placement and its review remain work
to do, separate from this code refusal.

Python 3.14.3 on this machine and container psql/PostgreSQL 18.6 were exercised.
Real release-host Python/psql availability and supported versions, schema-owner
permissions, RDS/IAM/TLS/network posture, server crash/failover, backup/PITR,
full oracle, CI, reserved enactment and deployment were not qualified. Existing
ambiguous history remains a separately assessed recovery problem; no automatic
repair is authorized. Reviewed routines and arbitrary owner SQL remain trusted,
and cooperative advisory locking is not a hostile-owner fence.

**Recorded stop:** return the exact v2 refusal and frozen witness to the parent.
A maker may prepare a narrow corrected candidate under the applicable authority;
this reviewer neither implements nor approves that future cure. No further
experiment, landing, activation, purchase, founder decision or parked-package
action is armed. This report does not lift any HOLD.

REFUSED — DO NOT LAND
