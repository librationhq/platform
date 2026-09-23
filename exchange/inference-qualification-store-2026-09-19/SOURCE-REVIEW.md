# Independent source review — fictional qualification store

Reviewer: `/root/qualification_store_source_review`, 2026-09-19. I made none of
the schema, helper, fixture, tests or preparation manifest. This is T0/off-cliff
source review of prospective T2 fictional mechanics. I imported or executed no
target code, SQL, Docker, provider, launcher or network operation. The only
executed Python was a standard-library JSON/file-hash inventory, not a target
import. No runtime result or landing approval is claimed.

## Scope and exact inspected subjects

I read the whole schema, helper, test module, fixture, scenario list, README and
bindings. I inspected the complete preparation inventory as JSON, its selected
modules and SQL prefix, the actual selected typed tenancy and source-fence
implementations and SQL, the actual router, and migration 0105's route schema
and mutation guards. I used the preceding ordering proposal as design context.
The inherited candidate-codec review is reusable evidence, not a new signature
or model-quality review by this reviewer.

| Subject | SHA-256 |
| --- | --- |
| `schema.sql` | `8a388cfeadb4a55e740c659b465fc42ca652ec5c9bb7f035af77d1a8e5217630` |
| `helper.py` | `2895b70b7e2f780917d3f2fe066252e54e5578af79e215aeaf3871e575f81703` |
| `tests/test_store.py` | `bd7e790762b083730699bc68bb93ae573a4866bdecb90fcd2edb71806c9147a9` |
| `tests/fixture.sql` | `574bbb31115d00a20a71baa5d1e5f738c0407d7a228d904a0847f265f34a5337` |
| `tests/SCENARIOS.md` | `eb4a936fa4eb81ad8a31889a4b3f8d64850dbf3508a0bd5d780953e303119eff` |
| `tests/PREPARATION.json` | `e80efe3f0a92a4470b455270809a8f1b4dd047e8cd14784e55221bb4d88e8ff4` |
| `BINDINGS.json` | `ce88d89bace9f4e43befd059355e1d5af19c4f862720e946f2fe50462e1da501` |
| `README.md` | `fe8e01929415e8405ab6178173da68f765077a754ff9580193894d40d6d8045c` |

The hash instrument checked all 162 reference occurrences (155 distinct paths)
in BINDINGS plus PREPARATION against both byte length and digest; no mismatches
were printed. The 132 SQL predecessors are byte-for-byte the manifest entries
in the named base preparation. The inventory contains 134 SQL files, thirteen
whole selected modules (three empty package initializers) and ten explicit test
identities. This is an inventory check; I did not execute or independently
requalify all predecessor SQL or module behavior.

## Findings requiring a test successor

**F1 — P2: the configuration-head reset check refuses before the guard it
claims to exercise.** In `tests/test_store.py:257–264`, the reset UPDATE runs in
`owned()` without first entering security admission. A typed owner alone does
not supply that mode. `schema.sql:120` invokes
`assert_fictional_qualification_scope` before the head checks at 137–148, and
the missing admission raises 42501 at 104–105. The broad
`assertRaises(psycopg.Error)` therefore passes even if the configuration epoch
guard is defective. This is a falsifiable coverage defect, not evidence that the
guard is defective. The adjacent DELETE, TRUNCATE and immutable qualification
UPDATE are different: their guards occur before this scope check.

Cure: enter actual source admission before the attempted head mutation and
assert the intended primary guard message (or a dedicated existing SQLSTATE,
if one is available). Prefer a shape-valid reset setting epoch to zero and both
configuration/qualification references to NULL; resetting only the epoch also
violates independent table CHECKs and leaves a second false-positive path.
Then verify the original head and transition history survive the refusal.
Keep the genuine positive publication/activation controls.

**F2 — P2: malformed stored-byte current-read coverage is claimed more broadly
than the selected tests exercise.** `test_store.py:419–426` creates malformed
manifest bytes and immediately calls activation; activation's `_configured`
parser refuses and the transaction rolls back. This does not exercise the
parser in `read_fictional_current_locked`. The case at 432–448 does reach the
current reader, but its envelope is structurally valid: it tests a wrong
manifest commitment, not malformed manifest/envelope parsing. Scenario 10 and
the prepared verification description should not be read as evidence for both
current-read parser paths.

Cure: preserve the existing activation and binding regressions. Add explicitly
fictional direct-SQL fixtures with coherent row references and advanced heads
but malformed immutable manifest bytes, then separately malformed envelope
bytes, and call the actual current reader. Assert its bounded parser refusal
and preserve older valid records. The granted fixture issuer may create these
robustness controls; label them as corrupt fictional records, never successful
publication or signature validation. Narrowing the prose is possible, but
covering both actual read paths is the stronger course before this slice runs.

## Source conclusions, bounded to this packet

I found no concrete implementation defect in the declared fictional,
cooperating-caller mechanics during this review. The following are supported by
source inspection, not observed execution:

- Every public fictional helper checks the actual typed transaction registry,
  enters source admission, and verifies the explicit scope's tenant and current
  synthetic flag. Writers additionally compare the actual SQL role with the
  immutable scope issuer. The fixture roles are ordinary logins with no role
  memberships and no production grants. RLS is forced on scoped tables; scope
  lookups carry their explicit tenant predicates. The helper is not an
  arbitrary-SQL sandbox, which the README correctly states.
- Immutable configurations and envelopes are separate from current heads and
  append-only transitions. The head guard requires exactly the next epoch and
  its same-transaction transition. Deferred checks reject an orphan transition
  at owner commit, while allowing multiple ordered transitions in one owner.
  The selected tenancy owner retains its LOCAL tenant through those deferred
  checks. Candidate generation is not the authorization epoch; withdrawing and
  republishing the same candidate advances the latter.
- Reads acquire source admission before routing revision, sorted stage heads,
  then sorted qualification heads. Issuer helpers also enter admission first.
  Calls mixed within one owner may revisit already-held stages/qualifications;
  their safety relies on the actual same-tenant source UPDATE lock serializing
  cooperating writers, not on a claim that any arbitrary sequence of helpers
  creates one globally sorted acquisition list. Heads in different scopes or
  tenants are distinct. Direct trusted SQL can violate that entry protocol and
  is expressly outside this helper boundary.
- The actual routing INSERT statement trigger advances and locks the dedicated
  revision before row insertion, in the same transaction. Existing route
  UPDATE/DELETE/TRUNCATE refusal remains. Reader SHARE and writer UPDATE locks
  therefore cover newer exact routes and wildcard insertions rather than only
  yesterday's selected row. The revision is a conservative serialization
  witness, not a ratification. A zero-row INSERT may advance it.
- The fixed-search-path definer functions expose exact row locks without
  granting ordinary readers UPDATE privileges. They explicitly check the
  requested scope/tenant/synthetic binding and source-mode declaration. The
  routing trigger validates its relation, timing, operation and trigger level.
  Table/function privileges are revoked from PUBLIC and spine_app; the
  separate fixture provides only the test grants described in the packet.
- The helpers do not catch 55P03 or retry inside a retained owner. The NOWAIT
  test propagates the error through the actual outer owner and attempts a
  fresh source-admission owner on an independent connection. The ordinary
  reader/withdrawal schedules serialize at source admission; the route/read
  schedules exercise the separate global revision. These are distinct pieces
  of evidence and should remain distinct in the eventual run report.
- Currentness uses `clock_timestamp()` after lock entry, parsing and route
  checks, then checks not-before and expiry. The test waits on an actual
  PostgreSQL source blocker before releasing after expiry; it does not replace
  the product clock. The route identity check reproduces the actual router's
  rank/authority/exact-step/date/id ordering, and then invokes that router's
  allowlist reader. Endpoint/protocol/TLS agreement is checked separately.
- The tests use actual SQL roles, INSERTs, deferred-commit faults and
  `pg_blocking_pids` observations rather than a mock registry. Their finite
  connect/statement/lock timeouts and thread cleanup are visible in source.
  Runtime termination, database cleanup, actual test success and import/egress
  enforcement still require the independently reviewed finite instrument.

No signature is verified; no quality floor, served identity, provider,
production issuer, attempt, health ownership, accepted run, late safety
consumer or activation is established. The production entry points explicitly
refuse. That is honestly unfinished production implementation, not a defect in
this explicitly fictional slice and not permission to describe Q5 as complete.

## Verdict and stop

The schema/helper have no specific source defect found within this review's
scope. The prepared test packet is **REFUSED pending F1/F2 test cures and
successor binding review**. This is not a runtime, full oracle, independent
door-identity or landing verdict. No target was executed. I stop after this
report; the maker may prepare the bounded test successor for re-review.
