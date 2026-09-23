# Holds owned tenant unit

T0/off-cliff, exchange-only maker candidate by `/root/holds_tenant_unit` under
root's bounded implementation brief. No landing or independent approval is
claimed. Basis is the frozen dispatch/session integration selection61,
`b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11`,
and Architecture §7.2's explicit transaction and local tenant requirement.

Only `_holds_review_or_act` changes in production. The three existing acts
(audience discharge, notice resolution, stale-task resolution), their preparation
and confirmation, use `tenant_connection` and the existing current-cookie and
current-directory guard on that same connection. The existing business helper
keeps its domain savepoint, input/directory lock order, review commitment and
exact-result verification. Python target refusals receive a current-session
check inside the owner before their details escape. Outer HTTP mappings enclose
owner exit and deferred COMMIT. Other console families keep their current
connection factories. Production function signatures and all literal string
values are unchanged; no policy, human authority, copy or schema changes.

The existing Holds `IntegrityError` to409 mapping remains, including actual
`card_hold_i5`. Errors outside the existing mapped classes are not caught by the
new Python refusal guard. A real unexpected deferred SQLSTATE XX000 is observed
as500 with rollback and recovery. This is not a claim that every SQL error class
is unmapped: the inherited generic IntegrityError mapping is intentionally
preserved, rather than silently changed in an ownership refactor.

The four-target patch also contains three ordinary test files:

- `test_console_holds.py`: extract the existing post-start fixture statements
  into `prepare_holds_fixture`; the owning class still explicitly starts its
  database. One inherited assertion is corrected against measured parent
  behavior: statespec-first stale refusal names `stale_pending=True`, with added
  exact unchanged card/stale state and zero disposition-event assertions.
- `test_holds_review.py`: explicit start lifecycle; module-qualified fixture
  references remove imported-TestCase duplicate discovery. Existing wait probes
  now observe the owned connection. The unsupported-isolation probe requires
  the helper itself to reject actual REPEATABLE READ, plus unchanged state and
  zero events; a later owner rejection alone cannot satisfy it.
- `test_holds_transactions.py`: five ordinary methods use one effective
  `spine_app` backend, assert the owner before review, check idle/empty tenant
  and owner-marker return, and reuse the existing real three-act, lock,
  expiration/disabled-seat and result-corruption assertions. Added actual
  deferred `card_hold_i5` and XX000 controls require complete rollback and a
  subsequent successful action/event on the same pool.

Authorship: this agent authored the runtime delta, fixture/probe adaptations,
new transaction cases and off-tree harnesses. Existing Holds/HoldsReview methods
are reused from the named parent; their original authorship is not claimed.
The bounded runner and pool-checking pattern derive from the named dispatcher
packet. This maker cannot independently approve this delta. Root must arrange
two reviewers who authored none of the delta, adjudicate every actual refusal,
and perform eventual composition/landing qualification.

Actual measurements, with each run's complete inputs/results preserved:

| Run | Result | Meaning |
| --- | --- | --- |
| `baseline01` | One method, four failure records, zero errors;15.646s | Three act subtests fail the instrumented ownership check; the fourth failure proves three legacy review backends differ from the configured one-slot pool. This is not an assertion of preexisting production409 behavior or an observed pool timeout.283 inputs unchanged during run. |
| `candidate01` |51/53 methods pass;61.028s | One new fixture assertion selected an unrelated second audience. The other failure is the inherited stale-refusal wording expectation.284 inputs unchanged. |
| `parent-control01` |One method fails;15.602s | The exact stale-refusal assertion fails identically against the frozen parent API.283 inputs unchanged. |
| `candidate02` |53/53 pass;60.780s |19 original Holds,29 HoldsReview, five transaction methods after the two explicit test corrections.284 inputs unchanged. |
| `candidate03` |One method passes;16.555s | Final strengthened isolation method against actual PostgreSQL. Only that method changed after candidate02; its previous source is preserved.284 inputs unchanged. |

Counts are method counts, with reused methods/subtests inside the five new
methods; counts across runs overlap and are not summed. Candidate02 is the full
three-module runtime run. Candidate03 verifies the only subsequent method
change; no all53 runtime claim is made for the final exact file version.
`preserved-source.json` in candidate01, parent-control01 and candidate02 binds
changed former test bytes to retained snapshots. Runtime input-change checks
refer to stability during their respective executions, not a claim that later
successor files have the same historical hashes.

On final sources, normal module discovery is53 unique cases (19+29+5), exactly
the defined top-level test methods. The existing collection and database-lifecycle
checker methods both pass with their path inventory restricted to these three
files. No checker changes, broad scan or full oracle. The four-target patch
reconstructs exact bytes with no fuzz/offset;62 selected files verify and59
selected Python files compile. Only the named production function AST changes.

Runtime: existing Python3.12.14 and cached PostgreSQL18.6 image
`sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`,
fictional historical127 migration basis, owned worker4318/loopback9819, no pull,
1GiB/2CPU/256PIDs and ownership-label verification before removing that worker
and its volumes. All five runs record final worker absence. Effective app role
is non-superuser/non-bypass; this is a client-pool fixture, not a separate
server transaction-pooler or deployment qualification. Fixture admin connections
seed the synthetic data; there is no production role/grant amendment.

Source manifest:
`316a16f2e0467ad4c274526a12fa9dff48afde84a77e283c676994f45d31f657`.
Exact four-target patch:
`54464acb8b8bc4256c6188f6bd57ceb745c78579066598a96ecd46cd353ac182`.
`source-verification.json` and `evidence-manifest.json` name the finite evidence.
To rerun this packet on its exclusively assigned available worker:
`python run.py --candidate --compat --output <a-new-direct-child-directory>`.
The runtime overlay selects only the named public parents/dependencies and
these four targets; parent/candidate control selection is explicit.

Remaining: independent reviews; integration with other concurrent units;
current-numbered migration and full-oracle qualification; remaining console and
worker tenancy; actual server transaction pooling; complete role/zone/purpose
access and the rest of the committed platform. Parked campaign packages, their
contents and founder HOLD were not accessed or advanced. No Git/index/ref,
product/canon, provider, account, spend, secret or activation action occurred.
Next action is root's independent review and explicit delta composition.
