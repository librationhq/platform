*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4648 — persisted case authority, partial checkpoint

## Disposition

**PARTIAL, unpublished, not rollout-ready.** The connected current-approval and
per-item send implementation is committed and ready for independent source
review. The required legacy representation helper is absent because automatic
approval review rejected writing it. Its three acceptance witnesses remain
visible and failing. No complete-unit, AC-2, S2, admission, or product SAFE
verdict is claimed. No real inventory, maintenance execution or send occurred.

Final checkout: `~/.codex/worktrees/platform-landing/Libration AI Platform`.
Final branch: `codex/send-type-authority-r2`.
Final commit: `ee64eed10b929eb0dd4154276876b1540dee39ed`.
Tracked tree: `a0a547ae0cec67767c6b648228e57d567bb0b508`.
Exact base: `ac26388c7d8173a6d0942dbbfb351a58ace913b3`.
Final `git status --short` printed nothing. Original branches remain intact:
`codex/send-type-authority` at `1feb333b1ee4de77662d788a01ca6dbd6f883f7d`,
`codex/walked-reach` at `25dc69f71d4402d7a98899a92683f7039a46b3bd`.

T2 cliff-adjacent with T3 send/authority/proof boundaries; fictional local
preparation under the maker brief, ruling 77, ruling 100 and parent's PR-28.
The parent clarified that PR-28 was its presumed engineering decision, not the
founder's explicit word on the rejected maintenance facility. No agents spawned.
No forbidden vault/lane reads, source outside the scoped unit, checker edits,
new migrations/events, worker/API edits, publication, deployment or full oracle.

Actual repeated pin output on this checkout:

```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  ~/.codex/worktrees/platform-landing/Libration AI Platform/1_Vision.md
```

## Failure and implementation sequence

Before source edits, reported the public approval→beat/no-case/old-epoch/per-item
revocation sequence and maintenance serialization choice. Initial five focused
witnesses were meaningfully red on the unchanged base and committed before the
core cure. A second witness-only commit preserved three missing-helper failures
before attempting its implementation. Expanded boundary witnesses were also
committed separately before the core source checkpoint. No old assertion was
deleted, skipped or weakened to obtain a result.

The first maintenance proposal used SHARE ROW EXCLUSIVE. Parent correctly
identified the approval interleaving: that mode admits approval's ROW SHARE
from SELECT FOR UPDATE; maintenance can then wait for its notice row while
approval waits for a RowExclusive upgrade. The revised **proposed** protocol is
EXCLUSIVE notices first, then EXCLUSIVE approval_tokens. The rejected helper was
never written, so this is not an implemented or runtime-proven maintenance
protocol. Both directions and the history/revocation schedule remain owed.

## Connected source contract

Only four production modules changed:

- `notify/compose.py:874`: issue one case from the immutable approval after the
  successful draft→approved CAS, inside the existing approval/state/event
  transaction. No addition policy, expiry or dispatch intent is inferred.
- `notify/token.py:394,430`: load/select a persisted live case through the actual
  `load_token` producer, validate tenant/approval/kind and its immutable digest,
  and expose a serializable case witness. Expected-ID validation never silently
  chooses a replacement. A locking request requires an expected ID. Expected
  authority refusals have their own type; database/programming exceptions are
  not broadly swallowed.
- `notify/dispatch.py:255,265,478,770`: initial epochs require and pin a selected
  case in addition to the existing full live-token list. Successful
  compare-and-proceed returns the actual loaded typed value when requested by
  run_send; the SQL fence independently validates its persisted identity,
  approval, case kind, unrevoked status and immutable commitment. Default public
  callers still receive the epoch dictionary. No Python object enters JSON or
  a global cache. Hold verification returns a fresh valid case for a new pass,
  retaining frozen-snapshot semantics and existing policy/expiry/freeze checks.
  Old/malformed epoch comparison is inside the durable `_release` path; its
  tenant/claimant/state guards remain unchanged.
- `notify/send.py:166,557,839,1113,1163`: run_send carries the fence's same typed
  authority through projection mint, without adding a loader between executed
  outbox and queued rows. Shared drive requires that pass. Each would-send
  item validates notice→expected token→delivery in a short transaction. It
  checks tenant, persisted owning card and approval/card binding, lawful
  dispatching/active phase, same case identity/digest and immutable approval,
  owning delivery notice, queued state, channel and due-time, plus the existing
  statement-local freeze predicates. Notice and token locks conflict with
  updates. Sending is sealed under the persisted card only after a successful
  CAS. Commit precedes the adapter call; outcome/callback moves do not renew
  send permission. The outer connection contract remains autocommit/IDLE/READ
  COMMITTED before mutation, outside the internal transaction. Existing named
  artifact refusals run before that guard so their diagnostics remain intact.

The production convergence remains console approval/C1b→record_approval and
worker→run_send, resume_send, release_deferred→the shared drive. Worker/API
callers were not changed. The C1b case does not arm a correction; C1c's separate
expiry/outbox act remains necessary.

The linearization limit is explicit: revocation or ending that wins the item
authorization prevents that call. An item whose queued→sending transaction
already committed may still call the adapter after a later revocation. This is
not database/provider atomicity. Consent, cap and expiry retain their existing
per-pass timing; the new token lock does not fence them per item. Existing
executed/projection crash windows, general retry/reaping, worker resume and
ambiguity scheduling debts remain. No claim that those gaps are cured.

## Scope and fixtures

Exactly 13 tracked paths differ from base: the four production modules above,
new `tests/test_send_type_authority.py`, `ARCHITECTURE_MAP.md`, and seven existing
fixture modules: `test_confession.py`, `test_console_approve.py`,
`test_epoch_hold.py`, `test_notify_dispatch.py`, `test_q34_q35.py`,
`test_walk_join.py`, `test_walking_skeleton.py`.

The five existing manual issuers now load the token produced by record_approval.
Three dummy case INSERTs in epoch-hold/Q34–35 setup now read the actual case and
assert it exists. Low-level raw token tests were untouched. The nonexistent
approval negative in console tests and the case-vs-policy witness remain.
Existing signed-content, recipient, quiet/fallback, lifecycle and callback
assertions remain. An AST comparison of every prior assertion in all seven
edited fixture modules found zero missing or changed assertions:

```
test_confession.py       old 248 current 248 missing_or_changed 0
test_console_approve.py  old  50 current  50 missing_or_changed 0
test_epoch_hold.py       old  29 current  31 missing_or_changed 0
test_notify_dispatch.py  old  52 current  52 missing_or_changed 0
test_q34_q35.py          old  10 current  11 missing_or_changed 0
test_walk_join.py        old  19 current  19 missing_or_changed 0
test_walking_skeleton.py old  20 current  20 missing_or_changed 0
```

## Every actual red/final run

Logs are absolute files under `/private/tmp/`, named below. Commands used
`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4648 /opt/homebrew/bin/python3`
with unittest loaders and pre-registered `finally: db_util.stop_db()`. The new
class also registers its database and connection cleanup before acquisition.

| Log basename | Actual result | Interpretation |
|---|---|---|
| `send-type-4648-red.log` | 25 tests, 30.817s, 5 failures | Initial loader accidentally discovered 20 imported sibling tests plus the five new tests; all five new witnesses failed meaningfully. Changed import to the fixture module to isolate discovery. |
| `send-type-4648-red-focused.log` | 5 tests, 15.646s, 5 failures | Unchanged product base: public approval minted zero cases; no-case send, revocation before/within drive, and old-epoch release lacked the required behavior. Committed red. |
| `send-type-4648-core.log` | 5 tests, 15.428s, 1 failure | Four core negatives passed. Whole beat also sent a prior test's valid leftover notice (4 calls versus expected 2). Added own-class cleanup revoking prior fixture authorities; did not relax expected calls. |
| `send-type-4648-maintenance-red.log` | 10 tests, 15.642s, 3 errors | Seven core/rollback/policy tests passed; three helper imports failed. Preserved witness-only checkpoint. |
| `send-type-4648-regression.log` | 244 tests, 456.230s, 2 failures | Initial 16-module regression caught changed refusal ordering: missing approval component lost its named diagnostic, and the connection guard hid the pre-existing signed-content belt refusal. Both fixed in production ordering; no old assertions changed. |
| `send-type-4648-focus-expanded.log` | 18 tests, 16.009s, 4 errors | Three absent-helper errors plus a random fixture graph ID resembling a phone number. Changed generated fixture suffixes to alphabetic characters, preserving the person-data guard. |
| `send-type-4648-final-tests.log` — FOCUS | 18 tests, 16.114s, 3 errors | All 15 core witnesses passed; only the three blocked-helper imports failed. |
| same log — REGRESSIONS | 157 tests, 294.708s, OK | Corrected source: affected send/dispatch/hold/confession and relevant journey/export/cascade/consent regressions passed. |
| `send-type-4648-final-focus-r2.log` | 18 tests, 16.440s, 3 errors | Exact final replacement checkpoint, including added C1b approval/token/event residue assertions. All 15 core witnesses pass; exactly three `ModuleNotFoundError` errors for `packages.spine.notify.legacy_cases`. |

The initial 16 modules were notify_token, notify_compose, console_approve,
notify_dispatch, send_worker, send_deferral, epoch_hold, q34_q35, send_policy,
send_classes, confession, lifecycle, worker_seams, drain_worker, walk_join and
walking_skeleton (all `test_` prefixed). The final 157-test rerun covered
notify_dispatch, send_worker, send_deferral, epoch_hold, q34_q35, send_policy,
confession, journey_2_operator_accepts, journey_3_recipient_guided,
journey_4_maintainer_recovers, journey_5_verifier_establishes, proof_export,
cascade_wire, cascade_cancel and consent_carveout. Do not add the counts as
distinct tests: these runs overlap. Early runs tested intermediate source;
the final regression's production files equal the final checkpoint's files.

The 15 passing focused tests cover actual console login→approve→beat using
one real persisted case and exact signed body/recipients; known no-case refusal;
revocation immediately after executed preserving dispatching/queued recovery;
revocation after one call with truthful outcome; mid-pass explicit rotation
refusing the next item and a new resume adopting its replacement; case-vs-policy
hold refusal; malformed/old epochs releasing only their own claimed rows;
wrong-card/wrong-delivery subject refusal without a sending seal; real two-
connection schedules where notice ending or token revocation wins while sending
waits at its lock; approval issuance/staging rollback; and C1b rollback plus
approved-but-unarmed restraint through a whole beat. All adapters are fake.

## Metadata defect and append-preserving repair

The first red commit used a message file with contiguous trailers. Maker then
mistakenly used separate `git commit -m` paragraphs for three trailers in each
of the next three commits. Actual `check_landing` refused check 3; Git parsed
only Co-Authored-By. Checks 1, 2, 4 and 5 passed. This was not environmental
could-not-judge. Original failure log: `/private/tmp/send-type-4648-check-landing.log`.

Parent explicitly authorized a fresh metadata-only replay branch, preserving
all original commits and branches. No amend/rebase/reset, replacement/deletion
or force push was used. First valid witness replayed with cherry-pick -x;
the other three used cherry-pick --no-commit -x and message files with the
same trailer values in one contiguous final block. Original body/provenance
and author name/email/date were preserved. Every corresponding Git tree was
asserted equal, then the final trees compared equal again. Replay log:
`/private/tmp/send-type-4648-replay.log`.

| Preserved original | Replacement on r2 |
|---|---|
| `43d673d44846171663d32a7a06ffdceae6154284` | `7fbe046030163ab9f039d77f51206774204bc3b9` |
| `eee9ff1deeb338ccdab675e657f185bbf46a7f5a` | `a044c9bb0465a61394943a64eea8b8f604d3f789` |
| `e173040592782d658b84b4510d1b424a5bddbd9f` | `f1eb382f4f6f1d672a13c60f766d782681608f58` |
| `1feb333b1ee4de77662d788a01ca6dbd6f883f7d` | `ee64eed10b929eb0dd4154276876b1540dee39ed` |

Final exact check command was `PYTHONDONTWRITEBYTECODE=1
/opt/homebrew/bin/python3 evals/check_landing.py --base
ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD` in the assigned checkout.
Log `/private/tmp/send-type-4648-check-landing-r2.log` reports **all five checks
clean**: sealed set, append-only, trailers, digests, person-data. Four commits,
13 paths, 729 added lines; no could-not-judge. Archmap reports byte-equality
with regeneration; base-to-head diff-check exits 0. These mechanical passes
do not erase the three red acceptance tests or supply an independent review.

## Rejected facility and pending decision

Exact automatic approval-review rejection:

> Adds a persistent maintenance API that can mint dispatch-authorizing case tokens for legacy approvals and takes database-wide EXCLUSIVE locks; the transcript lacks trusted user authorization for this security-sensitive capability and blast radius.

No alternate route or retry was attempted. Verified absent:
`packages/spine/notify/legacy_cases.py` and `tools/LEGACY_CASE_AUTHORITY.md`.
Concrete proposal: sibling artifact `legacy-case-APPROVAL-4648.md` in this
scratchpad makers directory. It covers explicit trusted inventory, callability
and database privileges, rollback and the alternative of leaving old notices
refused pending fresh human action.

Proposed bounds remain 1–20 explicit UUIDs, dry-run by default with rollback,
EXCLUSIVE notices→EXCLUSIVE tokens, 1-second lock wait configurable only
100–2000ms, 5-second statement timeout, 15-second PostgreSQL 18 transaction
timeout, no automatic retry, no real operation. Both dry-run and execute would
revalidate under the same exclusion. Absence alone could not establish legacy
provenance or reconstruct deleted/revoked history. Exact eligibility,
idempotence, valid replacement, revoked-only/invalid/expired/ended refusal and
frozen-held cohort handling remain requirements, not implemented claims.

The three missing-helper tests are deliberately not skipped, removed, renamed
out of discovery or reclassified as passing. The two schedules in those tests
have not run beyond import. Additional inverse-order and full invalid/held-
cohort eligibility witnesses are still owed if the facility is authorized.

## Closure and handback

Owned worker was 4648 only, container `spine-intake-test-pg-4648`, port 10149.
All runs ended; own database cleanup completed. Final command
`docker ps -a --filter 'name=^/spine-intake-test-pg-4648$' --format '{{.Names}}'`
exited 0 and printed nothing. No sibling workers were touched. Source status
is clean. Local test threads and test-owned subprocesses are joined/reaped by
their fixtures. Commands used PYTHONDONTWRITEBYTECODE; pre-existing regression
fixtures that construct their own reduced subprocess environments control those
child environments, so this is not a claim of a machine-wide bytecode audit.

Suggested evidence candidate after this artifact exists:
`E*-G-A2-b-case-authority-4648-partial`, restricted to the exact core checkpoint
and stated local witnesses. Parent owns naming/admission/S2/ledger and must not
admit it as a complete cure. Independent ordinary and bypass source reviews
remain required. Full oracle on this branch was not run, as instructed.

Separate debts remain G-A2-a/G-1/D10 reviewed-artifact binding, G-A2-c complete
matrices, G-A2-d policy floors, addition-policy production integration, and
general crash/retry/reaping/dead-letter/ambiguity recovery. No costs or usage
figures are available and none are invented.

**Explicit stop:** hand back this unpublished partial source checkpoint and
approval proposal. No maintenance facility implementation, real action or next
runtime firing is armed. Parent may commission independent source review of
the exact checkpoint while awaiting the user's separate maintenance decision.
