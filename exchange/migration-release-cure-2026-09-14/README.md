# Migration release cure — maker checkpoint

The final maker report is appended under **Final outcome** below. Earlier
checkpoints and failed captures are retained; they are not the current verdict.

T0 fictional-data preparation for a T2/T3 migration-integrity change. Delegated,
report-only: only this exchange directory is owned. No product, canon, refs,
reserved safeguard, deployment, vault or parked campaign package is changed.

Verified at arrival:

```
HEAD 8cdf05de0c1f59aa5f3cbb9bbba02f378873e233
main eb18e296d91b619dfa7359eb26694c789e6d84c7
infra/migrate.sh 051164aa1c4c539529c027b8c02de398fe4ebbafda01287cb5091e92664f9730
CARD_SHA256 e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
1_Vision.md 19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0
```

The working tree already contains unrelated approval changes; they are frozen.
Source inventory is the exact `git ls-tree -r --name-only` migration list at the
named main commit, 0001–0123. Unlanded 0124 is excluded. Each inspected historical
file ends in its self-record with the common placeholder and COMMIT. A lexical
validation must establish the boundary before any candidate executes it.

Proposed narrow design: capture all files once; Python standard-library
preparation emits one psql script; one psql session holds a database advisory
release lock across preflight, pending-suffix application and final verification.
Insert reconciliation immediately before the lexically validated historical
terminal COMMIT, preserving every source byte and its hash. This preserves
psql-in-order and adds a Python release-host prerequisite; no general framework or
new third-party dependency is proposed. No startup migration is introduced.

Current state: preparing failing regressions before candidate implementation.
Next: execute the ordinary regressions against the unchanged runner on an owned
local PostgreSQL, then implement and run the recovery matrix. No oracle or landing
is armed. Model/effort inherited; served-model identity is not established here.

Checkpoint — first candidate run: 14 of 15 DB tests passed. The full corpus
stopped at migration 0092 because my initial `search_path = pg_catalog` caused
`CREATE EXTENSION pgcrypto` to target pg_catalog and collide with its builtin.
No historical SQL was changed; candidate preparation now explicitly selects
`public`, preserving the extension's ordinary installation schema. The first
run's capture and JSON remain as `candidate-tests.txt` / `candidate-results.json`.
The source-edit fixture's first old-runner run mutated on unrelated `-c` calls;
that injection bug was corrected before candidate implementation and the isolated
corrected regression then failed on the intended stored-versus-executed hash.

Checkpoint — v3 passed 18 tests. The later candidate-final run added exact
historical 0001 client-kill tests (passed) and an E-string continuation case.
That continuation exposed a disagreement with real psql statement splitting:
psql submitted a truncated string and the server refused, leaving the preceding
migration committed and the current one uncommitted. This was an added dialect
capability, outside the actual 123-file corpus. The candidate now refuses E-string
continuations before connecting, with an explicit reason. The failed run remains
in `candidate-final-tests.txt` / `candidate-final-results.json`; its “final”
filename is historical, not the final verdict. An ordinary single E-string,
doubled quotes, dollar bodies, nested comments and quoted identifiers remain
positively exercised. No test expectation about supported corpus behavior moved.

## Final outcome

**A finite two-file candidate is prepared and its 19-test local PostgreSQL matrix
passes. It is not independently reviewed, integrated, oracle-qualified or landed.**
The candidate patch changes the release wrapper and adds its standard-library
preparation helper. No actual product file or historical migration was changed.

The definitive run is `candidate-verified-tests.txt` with detailed observations
in `candidate-verified-results.json`:

```
Ran 19 tests in 24.681s

OK
```

The 19 count is top-level unittest methods in `test_release.py`; the malformed
SQL method contains ten rejection subcases and the bootstrap-interruption method
contains two kill subcases. The JSON records 49 runner invocations: 24 successful,
9 SQL/lock/history refusals (exit 3), 11 capture refusals (exit 1), 1 missing-gate
refusal (exit 2), and 4 intentional SIGKILL exits (137). These are runner
invocations, not migration counts. The actual corpus is exactly the 123 filenames
and digests recorded under `observations.test_full_corpus.source_manifest`, read
from main at the named base; unlanded 0124 was never copied into this test corpus.

### Candidate and contract

- `candidate/infra/migrate.sh`: retains the explicit
  `I-AM-THE-GATED-RELEASE-STEP` word, separate `SPINE_MIGRATE_DATABASE_URL`, and
  ordinary `psql` requirement. Adds a `python3` standard-library prerequisite and
  execs the adjacent helper. No service/image/startup path invokes it.
- `candidate/infra/migrate.py`: captures each SQL file once into immutable bytes
  before connecting, hashes those bytes, rejects duplicate/noncontiguous versions
  and unsupported SQL envelopes, then builds one complete input stream and execs
  `psql -X -w -v ON_ERROR_STOP=1 -qtA -f -`. The exec means psql's exit status is
  the outer command's status; no producer's failed query is hidden in process
  substitution. No credentials are logged or copied into the script.
- `candidate.patch`: finite proposed source diff, one modified file and one new
  helper. `git apply --check` passed against this unchanged runner. It has not
  been applied. `source-manifest.json` binds the two candidate sources, proposed
  diff and standalone witness source.

This preserves the scaffold's **psql-in-order** contract; there is no switch to
psycopg, migration service or framework. It intentionally changes one-process-per
SQL-file into **one PostgreSQL session per release**, and makes Python available
on the release host. That operational prerequisite must be reviewed before
integration. The ordinary `public` search path is explicit so historical
`CREATE EXTENSION pgcrypto` installs in the expected namespace. The full runbook
is absent from this named committed tree; `infra/README.md` contains its readable
§IV-A excerpt, and that plus the actual runner and apply harness supplied the
public implementation contract. No vault specification was read.

The same session acquires the stable, database-local, two-int advisory lock
`(1279873618, 1296648018)` **before preflight**, and retains it through every
transaction commit and final ledger verification. Contention is an immediate
bounded refusal, with an explicit instruction to rerun. A rerun reacquires the
lock and reads the ledger again. This is serialization among cooperating release
runners; it cannot fence arbitrary SQL issued by the trusted schema owner or a
superuser.

Preflight compares the existing ledger with the captured manifest's exact prefix.
Changed hashes, holes, unknown versions, old placeholders, an existing empty
ledger, and an existing `spine` schema without its ledger refuse. There is no
history repair. Temporary manifest/state tables are the only preflight writes;
no application schema, historical ledger or migration effect is written before
preflight succeeds. Only the pending suffix enters the SQL execution branch.

The helper does **not** put an unproven outer transaction around historical
transactions. Its lexical scanner locates top-level statements while respecting
nested comments, single/E/doubled quotes, quoted identifiers and dollar bodies.
Every admitted file must contain one initial `BEGIN;`, one terminal `COMMIT;`,
and no intervening transaction-control statement or psql metacommand. The helper
inserts checksum seating and a complete prefix check immediately before that
terminal COMMIT; both original byte slices remain in the stream, and concatenating
them reconstructs the exact captured source. The original self-record must exist
exactly once with its historical placeholder, or the transaction fails. Migration
effects, that self-record, and its real source checksum therefore share the
historical commit boundary. No historical file is rewritten or relabelled.

This deliberately supports the existing transactional corpus. E-string
continuations, transaction chaining, psql commands, changed string-parsing modes,
unquoted `BEGIN ATOMIC` routine bodies and nonstandard transaction envelopes
refuse. Nontransactional operations such as concurrent index creation are not
provided by this runner. Reviewed migrations and their schema-owner execution
remain trusted; this is not a hostile-SQL sandbox or a replacement for review.

### Observed acceptance

| Witness | Observed result |
|---|---|
| Actual 0001–0123 bootstrap and repeat | Both exit 0. All 123 recorded source hashes match. The full version/hash/applied-at ledger is retained before and after the repeat and compares exactly equal. |
| Synthetic repeat and pending append | Repeat preserves the effect count at 1 and the entire ledger. A newly appended 0002 applies once; its repeat changes neither effects nor ledger. |
| Historical tamper, duplicate version, hole, placeholder, unknown row | Each refuses before migration writes. Existing ledger/effects stay unchanged where present; the duplicate-file case leaves no ledger at all. |
| Concurrent releases | Contender refuses with `release lock busy`. A new attempt after the first finishes rereads and succeeds without replay. A separate test observes 0001 already committed while 0002 is paused and confirms the same lock still excludes the contender. |
| SQL error | Migration 0001 remains committed; 0002's created table and row roll back; 0003 never runs. Correcting only the unapplied 0002 allows retry; the successful prefix including applied-at remains unchanged. |
| Actual historical 0001 SIGKILL | Before COMMIT: no `spine` schema survives. After COMMIT: the exact 0001 digest survives and retry preserves its applied-at. No placeholder is admitted or repaired. |
| Pending migration SIGKILL | Before 0002 COMMIT only the verified 0001 prefix survives; after COMMIT both real hashes survive. Later 0003 is absent until retry. Both retries succeed. |
| Required final read failure | Injected SQL failure exits 3; no final success line. The old runner's corresponding process-substitution query fault exited 0. |
| File edit after capture | Stored digest equals the original executed source and differs from the changed disk file. A later release sees that changed file and refuses without replay. |
| Transaction lexing | Ten malformed/unsupported envelopes refuse before connecting; quoted COMMIT/BEGIN text, nested comments, doubled quotes, ordinary E-strings and dollar bodies execute successfully. |
| Explicit gate | Missing release word exits 2 and creates no schema. |

The kill witnesses pause the real container psql client at the identified
before/after boundary, read its exact owned PID from its launch record, and send
SIGKILL to that PID. PostgreSQL naturally observes disconnection; no backend
termination, checksum correction or separate recovery SQL is used in the final
run. Pauses and faults exist only in the witness transport shim, never in the
candidate. The source-edit shim mutates the owned fixture after capture; the
final-query shim injects a missing SQL function immediately before the final
check. These are deliberate faults, not observed production outages.

### Reproduction, provenance and limits

Run from this repository after obtaining the normal local Docker permission:

```bash
RUNNER="$PWD/exchange/migration-release-cure-2026-09-14/candidate/infra/migrate.sh" \
RESULTS="$PWD/exchange/migration-release-cure-2026-09-14/reviewer-results.json" \
python3 exchange/migration-release-cure-2026-09-14/test_release.py
```

Choose a new results filename. The test uses the already-local immutable image
`postgres@sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2`
with `--pull=never`, a unique container name, network none, no published port or
host mount, a read-only root, tmpfs database storage, 1 GiB memory, 2 CPUs and a
128-process bound. The final server reported PostgreSQL 18.6 on aarch64 Linux.
Its container `libration-migration-cure-d8e53f4c63ff` was removed by exact name,
exit 0. All seven owned container runs in the retained result files record
cleanup exit 0; fixture copies were temporary and removed. The shared image was
retained. Python AST and Bash syntax checks passed.

`before-tests.txt` records the ordinary old-runner REDs before candidate
implementation. The corrected capture witness is separately preserved as
`before-capture-corrected-tests.txt`. The first candidate search-path failure,
intermediate passing runs, and later unsupported continuation failure remain in
their named captures with the explanations above. None of those maker runs is an
independent door verdict.

Limits: no full oracle was run; no gate/CI wiring or sealed path was edited; no
RDS, IAM, cloud transport, production role/permissions, AWS/ECS deployment,
server/host crash, failover, PITR or real data was exercised. The final kill tests
cover client termination at deterministic commit boundaries, not loss of a
running PostgreSQL host. An already-ambiguous deployed ledger is deliberately
refused and requires a separate concrete recovery assessment. This preparation
does not settle Q11/Q12, authorize infrastructure activation, change the pilot
integration choice, or enact any reserved amendment. The four parked campaign
packages and doctrine HOLD remain untouched.

**Recorded stop:** candidate and evidence are ready for the parent/root's
independent review. No source enactment, ref operation, PR, merge, release, oracle
or next scheduled firing is armed by this artifact. The next dependent act is
independent review and the existing authority path, not deployment.
