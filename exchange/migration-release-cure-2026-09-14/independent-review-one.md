# Independent migration-cure review one — 2026-09-14

Reviewer: `/root/migration_cure_review_one`; not the maker. Model/effort inherited
from the parent; actual served identity was not independently established.
T0, report-only, fictional local database verification for a proposed T2/T3
release-integrity change. No candidate, product, canon, historical SQL, Git ref,
cloud resource, protected source or parked campaign package was changed.

**Checkpoint verdict: REFUSED.** The 19 maker tests reproduce successfully, but
two new, real-PostgreSQL witnesses refute the claimed transactional envelope.
The definitive final account will be appended below; this refusal is not erased.

Bound candidate:

- `candidate/infra/migrate.sh`: `01d00029c2839aeb7c1e87181fec0895511e0026730ff3a54b75f33f70e18f9c`
- `candidate/infra/migrate.py`: `415befacb62eca7da1c6dd4e2502338c3a56b4fda794847c48052497d3e03ac2`
- `candidate.patch`: `b4ffa151458236aa3db78e221ba4b854b4a8c8fefdaeeb92f78ed39b9af80a0d`

P1 — `statements()` ends a `--` comment only at LF. PostgreSQL 18.6 also ends
it at CR. The captured fixture `-- ordinary comment\rCOMMIT; BEGIN;\n`
hides an internal transaction boundary from the candidate. A subsequent missing
function makes psql exit 3, yet `spine.probe_effects` remains committed. This
refutes the claim that every admitted migration's effects and checksum share
one commit. The runner's nonzero exit does not roll back the prematurely
committed effects. The fixture used the normal transport, no injection shim.

P1 — `RESET ALL` is admitted although string parsing is claimed to stay on.
With an owned fictional database default `standard_conforming_strings=off`,
`RESET ALL; SELECT 'first\' || '; COMMIT; BEGIN; --';` is parsed differently by
the preparatory lexer and psql/PostgreSQL. A subsequent SQL error exits 3 but
again leaves `spine.probe_effects` committed. This is an ordinary configuration
reset plus string content, not a call to a hostile owner function or an attempt
to defeat advisory locks. Reject unsupported parsing changes before connecting,
and bind the supported parsing environment, or prove another mechanism.

A third witness observes encoding ambiguity: `SET client_encoding='LATIN1'`
in an admitted UTF-8 migration stores `cafÃ©` from source `café` and exits 0 with
`migrate: verified`. The byte hash is still the captured byte hash, so this does
not by itself refute byte capture. It does show that UTF-8 decoding in capture is
not enforcement of UTF-8 execution; its operational severity and exact boundary
are assessed in the final account.

Evidence so far:

- `review-one-reproduction-tests.txt`: 19 tests, OK, 25.912s.
- `review-one-reproduction-results.json`: retained complete rerun observations.
- `review-one-probes.py`: seven independent tests, SHA
  `77ed278aa6c059e946fd6f791bc609de0d0de3e883f8f28c1951db6d8e088e57`.
- `review-one-boundary-tests.txt`: four pass, three fail, 3.362s, outer exit 1.
- `review-one-boundary-results.json`: sources, real psql outputs and state reads,
  SHA `598fd4e859e17bc7a15d9484056ed8bcb4cffcfee6e14b384f3a73022906219b`.
- Both owned containers report exact-name cleanup exit 0. Boundary container was
  `libration-migration-cure-1b773fe33a33`, PostgreSQL 18.6/aarch64, network none,
  no host port or mount, immutable local image, resource bounded.

No full oracle, CI, RDS, real release host, crash/failover or landed behavior is
claimed. The next action is finish the bounded report and return the refusal to
the parent; no landing or deployment is armed.

## Final independent disposition

**REFUSED for this exact candidate.** P1 findings R1 and R2 below are demonstrated
atomicity failures; R3 is a demonstrated execution-encoding defect. No fix was
made by this reviewer. This is one review pass with a checkpoint and added
state observations, not multiple candidate refusals or a landing review.

### R1 — Carriage-return line comments evade the transaction envelope (P1)

In `candidate/infra/migrate.py::statements`, the line-comment branch uses
`source.find(b'\n', i+2)`. The lexer consequently treats the rest of a line through
LF as a comment even when a bare CR has already ended it for PostgreSQL. The
independent normal-transport fixture places the following bytes after table
creation and an effect insert, within the supposed one-transaction envelope:

```text
-- ordinary comment\rCOMMIT; BEGIN;\n
SELECT missing_review_boundary_function();
```

The `\r` and `\n` above are escaped notation; the retained JSON's `source` field
and reproduction Python reconstruct the actual CR/LF bytes. Capture accepts the
file. PostgreSQL executes the hidden `COMMIT`, begins another transaction, and
fails at the missing function. The final confirmation observed:

```text
runner exit:                 3
committed effect table:      present
committed effect row count:  1
schema_migrations contents:  empty
identical retry exit:        3
retry reason:                existing empty ledger; ambiguous history
```

The same runner has therefore created the ambiguous history it correctly refuses
to repair. An SQL-error exit is insufficient protection once an earlier COMMIT
escaped the envelope. No psql shim fault, special owner function, metadata rewrite
or nontransactional DDL is needed. The 123 current main files contain no CR bytes
(the finite `git ls-tree` inventory and `git show` byte reads establish that), so
this is not a claim that the current main corpus reproduced this failure.
It is a failure in the admitted input boundary for subsequent releases.

**Narrow cure:** recognize PostgreSQL's comment terminators correctly, or reject
unsupported CR forms during capture before connecting. Preserve original source
bytes and digests. The same fixture must refuse before any application schema
survives; do not normalize historical bytes and hash the normalized result.

### R2 — RESET ALL restores an unmodelled parser mode (P1)

`statements()` rejects a token naming `STANDARD_CONFORMING_STRINGS`, but
`capture()` admits `RESET ALL`. A legitimate database default of
`standard_conforming_strings=off` is not neutralized for the entire release by
the initial `SET ... = on`. The reset restores that default. A string
concatenation that contains transaction-looking text is then split differently:

```sql
RESET ALL;
SELECT 'first\' || '; COMMIT; BEGIN; --';
SELECT missing_review_reset_function();
```

This fixture used only the owned database's ordinary `ALTER DATABASE ... SET`
default and the runner's normal transport. Psql emitted the nonstandard-string
warning and printed `first' || `, which corroborates its different literal
boundary. The same exact state as R1 survived: one committed effect, an empty
ledger, and an identical retry refused as ambiguous. No administrative attack
on the release advisory lock was involved.

**Narrow cure:** establish and maintain a documented parser environment, and
reject supported-looking reset/control statements that invalidate it before
connecting. Explicitly cover `RESET ALL` and the parser/encoding controls;
continue to treat migration owners and reviewed routine bodies as trusted. A
full hostile-SQL sandbox is not the requirement. The non-default database case
must be part of qualification, not hidden as an unstated release-host assumption.

### R3 — UTF-8 capture does not establish UTF-8 execution (P1 release-readiness)

The helper strictly decodes every source as UTF-8, but never selects or checks
psql's client encoding. Two real witnesses stored `cafÃ©` from UTF-8 source
`café`, then printed `migrate: verified` and exited 0:

1. The first explicitly set `client_encoding='LATIN1'` within the migration.
2. More consequentially, the confirmation used a database default of LATIN1 and
   a migration with **no encoding statement at all**. The observer used an
   explicit UTF-8 result encoding and confirmed the stored value was changed.

The captured SHA remains the SHA of the submitted bytes. This finding is not a
claim that byte capture failed; it is that interpreting those bytes under a
different encoding silently changes the SQL's text values. That can corrupt
stored wording while the checksum proof passes. Current default-environment
bootstrap evidence does not qualify a release session with an unstated encoding.

**Narrow cure:** explicitly bind UTF-8 execution before submitting source, refuse
unsupported in-stream encoding changes, and test the non-UTF-8 database/session
default. Alternatively enforce an equivalent release precondition mechanically
before any application write. Merely documenting that callers should remember
UTF-8 is weaker than the required honest release result.

### What the candidate did establish

I read the complete two-file candidate and compared all four manifest hashes,
including its proposed patch and witness source. The patch remains preparation;
I did not apply it. I read the original failure report, old runner and public
`infra/README.md` operational excerpt. No absent runbook or protected source was
used as an imagined additional contract.

The independent reproduction ran the maker's 19 top-level tests unchanged:

```text
Ran 19 tests in 25.912s
OK
```

Its JSON records 49 runner invocations, including the exact 123-file main
bootstrap and repeat, complete retained ledger before/after, captured hashes,
contender refusal, lock survival across a migration commit, SQL rollback/retry,
client termination before/after commits, and deliberate final-query failure.
Those tests provide real positive evidence for the proposed one-psql-session
architecture; R1/R2 identify where its envelope validation is still insufficient.

Four independent first-pass witnesses also passed:

- Existing empty ledger refuses without creating migration effects.
- Existing spine schema without its ledger refuses without creating effects.
- A pending migration that self-records the wrong version rolls back its effects;
  the already successful first migration remains the only ledger row.
- A real connection failure exits nonzero and produces no final verified line.

`-X`, `ON_ERROR_STOP=1`, direct exec of psql, fixed advisory key, temporary manifest
and strict prefix comparison are appropriate narrow mechanisms. Existing
ambiguous history is deliberately refused; no automatic recovery authority is
inferred. A schema owner can issue arbitrary SQL outside this cooperative runner,
so the advisory lock is not a hostile-owner fence and is correctly disclosed as
such. The observed lexical failures are within the runner's claimed structural
check, which is why that disclosure does not dismiss them.

### Evidence, reproduction and limitations

Run the existing matrix once with a new results filename:

```bash
RUNNER="$PWD/exchange/migration-release-cure-2026-09-14/candidate/infra/migrate.sh" \
RESULTS="$PWD/exchange/migration-release-cure-2026-09-14/review-one-new-reproduction.json" \
python3 exchange/migration-release-cure-2026-09-14/test_release.py
```

Run the independent seven-case first pass or three-case confirmation by replacing
the script with `review-one-probes.py` or `review-one-confirmation.py`, again using
a new results filename. The confirmation deliberately exits 1 on the present
candidate; its two transaction tests capture state and retry before asserting
rollback. The encoding assertion accepts either truthful refusal or correct
stored text. It cannot pass simply because the runner printed success.

| Retained evidence | SHA-256 |
| --- | --- |
| `review-one-reproduction-results.json` | `d990fbe1bc8be3f7b5c9dd4d81b3a8f3a84afa8473fd96222fac9022d7d5df8c` |
| `review-one-reproduction-tests.txt` | `788e5bbf2e22c5a36400af511f9e8406b2591e553017810bb1d537f7c72af6cb` |
| `review-one-probes.py` | `77ed278aa6c059e946fd6f791bc609de0d0de3e883f8f28c1951db6d8e088e57` |
| `review-one-boundary-results.json` | `598fd4e859e17bc7a15d9484056ed8bcb4cffcfee6e14b384f3a73022906219b` |
| `review-one-boundary-tests.txt` | `bcf2423a22027ecec57cf0a71f28665e357a36be7fdcf6e165d638df8ee904ee` |
| `review-one-confirmation.py` | `4b1470cc9e3bdc923dafa08bfcc006592bfb43a2bfcdaf18290223ec4c036df1` |
| `review-one-confirmation-results.json` | `cc88abba0b556a3222345b3d00c709342f667946543aaf6055bad80e7746e140` |
| `review-one-confirmation-tests.txt` | `67ae886559775d1e666f17748d35519de26b00cad650d410767b9e6a8826e408` |

The three owned containers were `libration-migration-cure-4bbb838bc994`,
`libration-migration-cure-1b773fe33a33`, and
`libration-migration-cure-7dbde1e1f7ef`. Each was removed by exact name with
cleanup exit 0. Each used the already-local immutable image named in the maker
README with no network, published port, host mount or persistent database,
read-only root and bounded CPU/memory/processes. The shared image was retained.
The test transport runs real container psql, not a SQL model. The independent
boundary fixtures use its normal mode; only the existing matrix's named
interruption/final-query cases use its documented fault modes.

No full oracle or CI run, actual release-host Python/psql installation, managed
PostgreSQL/RDS role configuration, IAM/TLS/network transport, server crash,
failover, backup/PITR, production data or deployed recovery was exercised.
Python is a new standard-library release-host requirement, and its supported
version plus the real psql/server environment must be seated and qualified before
activation. Local PostgreSQL superuser success does not prove the eventual
schema-owner role can run the corpus. No founder resource answer is presumed.

After the experiments, the candidate wrapper, helper and patch hashes still
match the bound values above. No historical migration or actual implementation
file was edited. The current 123-file inventory is from named main
`eb18e296d91b619dfa7359eb26694c789e6d84c7`; unlanded 0124 was excluded.
The initial instrument's sandboxed authentication/fetch failures do not establish
broken credentials; the existing corrected parent record governs that unrelated
access question. No remote mutation was attempted by this review.

**Recorded stop:** return these three concrete findings to the maker through the
parent for a minimal new candidate, preserving this candidate and its evidence.
No further experiments, implementation, oracle, gate, landing or deployment are
armed by this reviewer. A new candidate requires a recheck of the three witnesses
and its regression evidence; the reserved enactment and ordinary landing
conditions remain separate.

REFUSED — DO NOT LAND
