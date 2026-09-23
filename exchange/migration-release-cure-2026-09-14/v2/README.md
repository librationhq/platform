# Migration release cure v2 — maker checkpoint

T0 fictional local preparation for the T2/T3 migration-integrity cure. This v2
preserves the first candidate and all its evidence, including the independent
REFUSED verdict. No product/canon/ref, historical SQL, reserved gate, cloud,
parked package or vault changes are authorized or made here. Model and effort
are inherited; served-model identity is not independently established.

The independent review was read in full and matches SHA-256
`d1d8244fe60c9bf1615c07700b31e7c190b9b2e51499c9e6b3008e980be89c07`.
HEAD/main and the actual runner remain at the original supplied pins.

`corpus-contract.json` captures the exact 123-file named-main inventory and all
source digests. It finds no CR bytes, two top-level settings (both the same
`SET LOCAL app.tenant_id = '<literal>';` form, in 0001 and 0092), and two top-level
SELECTs (both `spine.harden_graph_ri()`, in 0046 and 0047). No top-level RESET,
DISCARD or set_config call occurs in that corpus. Unlanded 0124 is excluded.

Minimal settings contract proposed: retain that tenant-local SET form; refuse
other top-level SET, RESET, DISCARD and direct set_config before connecting;
refuse lexical parser/encoding control names outside trusted routine bodies;
select and verify UTF-8 client/server and known string parsing before the release
lock or any application write. A CR ends a line comment just as LF does; source
bytes are not normalized. Reviewed owner routines remain trusted; this is not a
hostile-owner sandbox.

Current state: reproducing the exact reviewer confirmation before v2 edits.
Next: implement the finite lexer/environment changes and run the unchanged
reviewer fixtures plus the original 19-test matrix. No landing is armed.

Checkpoint — the three exact reviewer confirmations went RED on the preserved
candidate (3 failures/3 tests), and GREEN on the initial v2; the seven reviewer
boundary tests and original 19 also passed. A further isolated whitespace case
found the same lexer class at vertical tab: `\vCOMMIT;` was not recognized as a
transaction statement but PostgreSQL executed it, and a later SQL error left the
schema committed. The first draft of that probe included a separate `BEGIN;`,
whose existing rejection masked the defect; the isolated run removed that
confound and failed. Both captures are retained. The lexer whitespace class now
includes vertical tab, matching the real PostgreSQL witness; the source bytes
are still unchanged. The final suites will be rerun against this one-byte cure.

## Final v2 maker result

**The minimal v2 is prepared; all final local suites pass. Independent review is
still required.** The original candidate remains REFUSED under review one; its
sources, patch, tests and evidence have not been overwritten. This v2 changes
only the proposed Python helper relative to that candidate. The proposed complete
patch still consists of the actual release wrapper change plus the new helper;
it has not been applied to product.

| Final suite, against the bound v2 below | Result |
|---|---|
| Unchanged original matrix (`matrix-final-tests.txt`) | 19 tests, OK, 23.512s |
| Unchanged reviewer confirmation (`confirmation-final-tests.txt`) | 3 tests, OK, 2.118s |
| Unchanged reviewer boundary suite (`boundary-final-tests.txt`) | 7 tests, OK, 2.861s |
| Additional settings/whitespace contract (`settings-final-tests.txt`) | 5 tests, OK, 3.556s |

Those are separate suite counts, with overlap between the review suites; they
are not a count of independent findings or independent reviewers. The settings
suite includes eleven preconnection setting-refusal subcases and two isolated
control-whitespace subcases. Every final suite's detailed SQL observations,
process results, container settings and cleanup are in the correspondingly named
`*-results.json` file. The final original matrix preserves all 49 invocation
records and both full actual 123-file ledgers. A separate maker check compared
those captured ledger hashes against the source manifest and confirmed the
entire repeat ledger, including applied-at timestamps, was unchanged.

### What changed and what the exact witnesses now show

1. **R1, comment boundaries:** both CR and LF terminate a line comment in the
   byte scanner. The unchanged reviewer fixture now exits 1 in capture with
   `internal transaction control is unsupported`; no schema or effect survives.
   A legitimate CR/CRLF-comment file also succeeds and records its original byte
   digest, demonstrating that the cure does not normalize source history.
   The additional vertical-tab case is also now recognized as an internal COMMIT
   and refused before connecting. Form feed remains covered by the existing
   whitespace class. The isolated pre-cure vertical-tab failure is retained as
   `settings-whitespace-isolated-results.json`.
2. **R2, stable parsing:** historical top-level SET support is narrowed to the
   exact token form `SET LOCAL app.tenant_id = literal`. Top-level RESET, DISCARD,
   other SET forms, direct `set_config` calls, and parser/encoding control names
   outside trusted routine bodies refuse during capture. The unchanged RESET ALL
   fixture under a database default of `standard_conforming_strings=off` now exits
   1 with no schema/effects. Eleven setting variants are additionally driven with
   an intentionally nonexistent target database; all refuse in capture, rather
   than reaching and failing a connection. The allowed SET form is precisely the
   one the actual corpus uses in 0001 and 0092.
3. **R3, UTF-8 interpretation:** the ASCII-only session preamble explicitly sets
   `client_encoding=UTF8`, `standard_conforming_strings=on`, and
   `backslash_quote=on`, then verifies them and `server_encoding=UTF8` before the
   release lock or application writes. `PGCLIENTENCODING=UTF8` also binds psql's
   startup environment. The review's explicit LATIN1 change is rejected before
   connection. Its unchanged ambient-LATIN1 fixture succeeds and stores exactly
   `café`, where the old candidate stored `cafÃ©`. A combined nondefault database
   case (LATIN1 client, standard strings off, backslash quoting off) also stores
   the intended UTF-8 text, escaped quote and ordinary backslash. An SQL_ASCII
   server database is explicitly refused before application writes.

The two exact old-candidate runs happened before v2 implementation:
`old-confirmation-tests.txt` reports three failures out of three, and
`old-boundary-tests.txt` reports the review's three failures plus four passing
controls. Their JSON retains the committed effect count of 1, empty ledger,
ambiguous retry refusals for R1/R2, and changed café text for R3. These are actual
normal-transport PostgreSQL failures, not injected SQL mock responses. The final
reviewer scripts and original matrix were used unchanged; the additional tests
are confined to this v2 directory.

### Preserved release behavior and limits

The explicit release word, separate owner DSN, immutable captured source bytes,
unique ordered manifest, prefix refusal, pending-only suffix, one real psql
session, advisory lock across commits, atomic self-record/checksum seating,
ON_ERROR_STOP and truthful outer exit status retain the first candidate's
mechanism. No migration history, boot/startup path or gate is changed. Original
19-test coverage still includes actual 0001–0123 bootstrap/repeat, append once,
tamper/hole/placeholder/unknown/duplicate refusal, concurrent releases, SQL error
rollback and retry, exact 0001/pending client SIGKILL before and after commit,
final-query failure and post-capture source edits.

This is a narrow transactional SQL contract, not a general SQL parser or a
hostile-owner sandbox. Reviewed function/DO bodies and called owner routines are
still trusted; arbitrary or dynamically assembled owner SQL is not structurally
fenced. The actual corpus has two calls to the reviewed `spine.harden_graph_ri()`
routine. Future migrations needing new session settings or unsupported envelopes
need a reviewed contract extension rather than an implicit reset. UTF-8 server
encoding is now an explicit release prerequisite. The test transport does not
forward the host PGCLIENTENCODING environment into Docker; the nondefault tests
therefore establish the SQL preamble's correction without relying on that
startup environment setting.

Real PostgreSQL 18.6/aarch64 ran in owned uniquely named containers using the
already-local immutable image, no network, ports, host mounts or persistent
volume, read-only root and tmpfs storage, 1 GiB memory, 2 CPUs and a 128-process
bound. All result files record exact-name cleanup exit 0; the shared image was
retained. No cloud, real data, RDS role posture, real release-host installation,
server crash/failover, backup/PITR, full oracle, CI, reserved enactment, staging
activation or deployment was exercised. Q11/Q12, pilot integration choices,
founder-only doctrine HOLD and the four parked packages remain untouched.

### Bound artifact and integrity

| Artifact | SHA-256 |
|---|---|
| `candidate/infra/migrate.sh` | `01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c` |
| `candidate/infra/migrate.py` | `3a9ff6b9afddd612cdad3cdfb9f963e96a0f126fd8bf647d60a2349be40ed749` |
| `candidate.patch` | `6cec01b7d898e65e86729f01425345c32545717bdc9d69e2c0ba42d9b05c2b4f` |
| `test_settings_contract.py` | `18424990d773d097ab269a6899cff0abe4b23d094e79ce3706fe16de5cd04cf6` |

`source-manifest.json` binds those files and the exact corpus inventory.
`integrity-check.json` records all result-file hashes, cleanup statuses, unchanged
original candidate/witness hashes, unchanged actual 123 historical files and
actual runner, unchanged HEAD/main, the direct captured-ledger comparison, and
`git apply --check` exit 0. Python AST and Bash syntax checks passed. The complete
finite patch targets only `infra/migrate.sh` and proposed `infra/migrate.py`;
no test or safeguard is silently added to the gate by that patch.

To reproduce, use the commands in the original/reviewer reports, setting RUNNER
to `$PWD/exchange/migration-release-cure-2026-09-14/v2/candidate/infra/migrate.sh`
and RESULTS to a fresh filename under this v2 directory. The additional suite is
`v2/test_settings_contract.py`. Set `PYTHONDONTWRITEBYTECODE=1` to avoid writing
import caches alongside the preserved original witness scripts.

**Recorded stop:** return the v2 patch, hashes and complete local evidence for
independent review. This maker does not withdraw the first candidate's refusal or
approve its own cure. No product enactment, full oracle, ref, PR, merge, reserved
amendment, release or scheduled continuation is armed here.
