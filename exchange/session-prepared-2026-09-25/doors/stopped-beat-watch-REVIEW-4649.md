*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# REVIEW 4649 — independent stopped-beat observer design

**READY WITH CONDITIONS for the bounded fictional local source unit described below.** The proposed observer is a useful part of the already-committed G-J4-c capability. It is more than a contract or log statement: a real independent process can observe the persisted completion mark after a finite worker exits, and a separate fictional receiver can durably accept its incident. That would still be partial capability. This review is not implementation authorization, a runtime SAFE verdict, deployability evidence, E* admission or permission to reach a person. G-J4-c stays RED in this review.

The conditions are behavioral requirements for the later maker brief, not optional prose improvements. In particular, a larger but still-old mark must not close a current stale incident; restart must not reset startup/retry history; lost journal state must not silently initialize a new history; and recovery must not overtake an unaccepted opening. The smallest implementation-ready decisions below settle the plan's alternatives without choosing a production clock or transport.

## Scope, identity and method

T0, read-only independent design review. No agents spawned. No source, canon, DB, configuration, register, capability or ledger change; no tests, observer, worker, service, network, container, fault mechanism, grant, install or external action was run. The earlier send-core review and its artifacts remain unchanged. The rejected helper and held verifier work were not reopened.

Assigned checkout: `~/.codex/worktrees/percard-sort-door/Libration AI Platform`.

- Checkout HEAD: `dce1a1b6dfd3afc595ff0d15d291c0de71269980`, initially clean; no branch switch.
- Source authority for this review: locally recorded `origin/main`, resolved to `ac26388c7d8173a6d0942dbbfb351a58ace913b3`. No fetch occurred.
- All load-bearing source reads below used `git -C <absolute-checkout> show origin/main:<path>` or a scoped Git search on that ref. Orientation was also read in the assigned checkout; the source-ref pins were independently repeated.
- Full plan read: `makers/stopped-beat-watch-PLAN-4644.md`, all 230 long lines, in three bounded portions (1–80, 81–155, 156–230), without truncation. The brief was read in full.
- Card first, START_HERE, Codex adapter and relevant handoff walls/laws read. The brief's restriction on the state instrument took precedence; `session.py status` was not run. No vault, .env, sheets, forbidden lane, dossier or answers file was opened.

Actual pin output on the source ref:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  -
```

The second line hashes `git show origin/main:1_Vision.md` bytes. The working-copy pin matched too. An initial guessed `packages/spine/tenant.py` read returned absent; the actual guard was located and read at `packages/spine/tenancy.py:78–123`. A combined doctrine/walls output exceeded its limit; the load-bearing doctrine, rulings and sealed-set sections were reread separately. No conclusion depends on truncated text or the guessed path.

In citations below, source paths mean the exact `ac26388c…` tree, not unpublished checkout bytes. Plan line references refer to the complete 4644 artifact in the scratchpad.

## Independent source account

**The complete G-J4-c row**, `exchange/CAPABILITY_LEDGER.md:210`, is:

```text
| G-J4-c | journey | A watcher on `last_beat_at` that pages on a stopped beat | — |  | n/a |  | RED |
```

The same ledger's state rules at lines 60–84 require mechanism, named qualifying witness, tracked independent evidence and no outstanding hedge for GREEN. A partial mechanism or fictional stand-in is explicitly AMBER. A prospective local source unit can justify a *proposal* for that partial state after its implementation and independent evidence; neither the plan nor this review changes the row.

`exchange/TESTING_DOCTRINE.md:16–18` permits a public entry ending in a stored record read through its own reader, or a boundary refusal, as an end-to-end shape. Its named E* set grows only through dated admission. Ruling 110 and doctrine §8.5 retain that broader definition. Thus a process command → durable observer record → independent reader is a plausible artifact boundary. It is not automatically an admitted witness and is not a proof export merely because the product also has a proof CLI.

`packages/spine/worker.py:1600–1621` verifies the tenant context and stamps `last_beat_at=now()` in its own autocommit statement. Lines 1756–1769 place that act last and record a stamping error without claiming the mark exists. A completed beat can contain organ errors or unconfigured seams. The timestamp identifies neither the writer process nor its deployment/version; multiple workers can write the same tenant's column. `db/migrations/0098_the_heartbeat_leaves_one_honest_mark.sql:42–55,69–82` makes it nullable, without a default, and explicitly says completion rather than health. Accordingly, this observer measures recorded completion, not process death, successful dispatch or campus safety.

The unchanged console boundary is load-bearing, not an optional presentation preference. `console/posture.py:184–204` and `web/src/console/ConsoleShell.tsx:634–660` require ordinary elapsed age, no colour/health boolean, and ordinary absence text. `read_send_posture` intentionally coalesces missing tenant row and null mark for that display; the observer must distinguish them. `api/console_api.py:424–446,521–594` distinguishes not-read from never-recorded in its model, but its authenticated HTTP route can fail before the handler when the DB is down. `test_health_seam.py:436–480` explicitly tests that limitation by calling the handler directly. The observer should therefore perform its own narrow read, not scrape the authenticated console. `api/app.py:1431–1465` deliberately keeps public healthz about the responding API process only. Its full-body test at `test_health_seam.py:223–238` pins `{"status":"up"}`; the console field-set test at 288–307 pins all seven existing fields.

`ARCHITECTURE.md:1931–1966` labels the SLO values proposals except separately ruled commitments, and preserves business-hours human response with automated degradation/visibility, not a staffed overnight NOC. `worker.py:339–346` explicitly calls its 30-second cadence unratified engineering. `infra/README.md:81–83` uses about two beats for deployment smoke observation; 96–102 names a staleness alarm but gives no precise production stale/startup/retry policy. `infra/cloudwatch.tf`, read in full, has an SNS topic with no subscriber (16–31), an API 5xx alarm with expressly guessed numbers (33–57), and the stopped-beat metric/probe as open work (59–64). None supplies the observer's numerical promise. The existing 5xx alarm's `notBreaching` setting is not a lawful default for missing observer evidence.

The current pager does not cure this gap. `paging.py:1–61,249–294` is an in-beat, DB-dependent seam which records rows/staging, not real acceptance or reach. Its one-page-per-subject-ever dedup would be wrong if a tenant ID were reused for every distinct outage. `0120_the_page_lane.sql:60–80` already allows card-free system-scoped page events; therefore “all pages require a card” would be a false objection. But stopped-beat subject/incident semantics and an independent functioning delivery path are absent. No fabricated card, quarantine or page row belongs in this slice.

The package choice is plausible without a sealed edit. `packages/spine/pyproject.toml` declares Python >=3.12 and four runtime pins; httpx is test-only. `Dockerfile:58–89,98–123` uses Python 3.14-slim, installs those pins, copies packages whole, uses non-root, and leaves the API as default command. `infra/fargate.tf:30–97` has one heartbeat task/service, not an observer. `infra/gate.tf` remains structurally closed. The new module may be invoked with explicit argv from the existing package layout; no Dockerfile comment, manifest, default command, gate or service change is needed or authorized. Stdlib SQLite is a viable proposed dependency, but actual interpreter support and writable persistent storage remain future runtime checks, not conclusions from reading the image text.

## Conditions and independent findings

### C1 — Recovery needs both progress and current evidence (P1 if left literal)

Plan lines 140 and 183 say a later larger credible mark establishes recovery. That is insufficient if “larger” is implemented as the whole predicate. Example using ordinary evaluator data: the prior mark is 10:00, the source says 12:00, and the next mark is 10:01. The record advanced; it remains outside any fixture freshness bound shorter than that age. Closing the stale episode would turn continued stale evidence into an all-clear. A future/regressed mark or a changed source generation is also not recovery.

Required distinction: persist **progress observed** separately from **stale condition resolved**. In the ordinary clock-consistent case, recovery needs the same configured source generation, a strictly newer credible completion than the incident baseline, and source-relative age within the configured fresh bound. Use the same stale duration as the fresh boundary for this first unit rather than inventing a second production number; equality behavior must be defined in tests. After inconsistent clock evidence, reacquire a consistent sample pair before closing; retain uncertainty until then. A larger still-old mark records partial progress without closure or a recovery submission. The connected worker control must also prove the positive fresh recovery, so an evaluator refusing every recovery cannot pass.

### C2 — Choose an exact temporal rule and preserve restart uncertainty (P1 correctness condition)

Plan 123–125 correctly rejects direct reuse of another process's monotonic origin but leaves the operative rule to the later policy. That rule must be in the maker brief, not emerge accidentally in code.

For the smallest unit, choose two explicit evidence routes: (a) source-clock age at/above the configured stale duration, corroborated by unchanged marks across two readable samples separated by the configured corroboration interval; or (b) a continuously measured unchanged mark for the stale duration within one observer run, labelled with age/clock uncertainty when the absolute clock is inconsistent. Both operate only with an explicitly enabled deployment expectation. A first old sample is a candidate. Unreadable intervals are not silently counted as observed unchanged time. Save monotonic start/end brackets around reads, because read latency affects the clock-delta comparison; timestamp differences need the configured tolerance plus those bounds, not exact equality.

A new process has a new run/timing epoch. It preserves incident IDs, attempts, accepted receipts, explicit expectation origin, and last good facts, but does not subtract raw monotonic samples across runs or treat observer downtime as a known no-progress interval. It reports the observation gap and reacquires corroboration. Repeated observer restarts can defer new detection under this bounded contract; that is a supervisor/check-in failure condition, not a proof of uninterrupted coverage. `--once` alone cannot accumulate same-process monotonic corroboration across fresh invocations; it must say candidate/reacquiring where appropriate. The primary source unit should therefore include a standing sampling loop.

Never regrant startup grace by recomputing expected-since at boot. Persist the configured expectation identity/origin and consumed *observed* grace. Across a gap, use a documented credible source-clock anchor if available; otherwise retain startup-timing uncertainty rather than invent elapsed coverage. Retry attempt counts/caps survive restart; a restart may re-arm one bounded retry delay, not reset attempts or produce a tight immediate retry loop. No production timing value is selected here.

### C3 — Source generation is configured identity, not a measurement this column contains (P1 truth condition)

The plan correctly recognizes the column lacks process/deployment identity. Preserve that limit in the artifact schema: `configured_generation`/`configured_source` are configuration labels, while returned tenant identity, source time and mark are observations. Do not claim to have verified the expected binary or distinguish two workers. A regressed mark or explicit source/generation change suspends normal recovery and requires a recorded rebaseline transition; it must not silently close the old incident as recovered. A manually changed label cannot prove that a restore occurred. New policy versions also cannot silently relabel old evidence: retain the policy snapshot governing each decision and append a policy-change record. The first unit may require restart for configuration changes; hot reload is unnecessary.

### C4 — Freeze one incident/message/attempt model and one recovery ordering (P1 acceptance condition)

Plan 140's “same episode or linked incidents” and 153's “ordered/combined” allow materially different implementations. Choose one for this slice:

- One open episode for one configured tenant/source generation; observation reasons may change stale→unreadable→stale without creating a new episode or closing it. Retain each reason transition. After credible recovery, a later stopped interval creates a new episode even if older messages are still unaccepted.
- One immutable opening message and one immutable recovery message per episode, with separate stable IDs. An attempt is a separate append with its own ID. No attempt creates a new logical message merely to evade dedup. Payloads describe observations **at recorded times**, not an indefinitely current “worker dead” claim.
- Persist observation/decision/pending message in one short journal transaction; persist attempt-start before I/O; submit outside that transaction; append the validated outcome after I/O. A started attempt without a durable terminal result on restart is **outcome unknown**, not refused or accepted.
- Recovery's transmission depends on opening acceptance. If recovery is observed while opening is refused/unknown/pending, keep both records and reconcile/retry the *same* opening first. After acceptance, send the recovery linked to its incident/opening identity. This ordered option avoids adding a combined-message dialect. If retry budget is exhausted, retain unsent recovery and the unaccepted historical incident visibly; do not send contextless good news or reset the cap. A later explicit retry policy change is recorded, not implied by restart.
- The fictional receiver atomically stores message identity plus exact payload before issuing a receipt. Same ID/same payload returns the same accepted receipt; same ID/different payload is a typed refusal. Validate receipt/message identity and boundary kind. HTTP success alone is not acceptance. A local receiver is not a person, pager, device or subscriber.

This does not claim exactly-once transport: a response can be unknown to the sender while a durable receiver record exists. Receiver idempotency bounds logical duplicates for this fictional contract; no general provider guarantee follows.

### C5 — Journal loss and singleton lifetime must fail visibly (P1 durability condition)

SQLite's presence alone does not establish the plan's cross-process history. Select a fixed single-host path and one process-lifetime exclusive file lock for the configured observer/journal identity, acquired before observations or submission; a second process refuses without doing either. Prefer a non-expiring OS lock to a hand-written lease that can expire while its original owner still sends. Hold it until graceful exit, and do not unlink/recreate the held lock inode. This is one host and one configured state directory, not distributed single-writer enforcement across different paths/hosts.

Require explicit first-time initialization, with a persisted journal/schema/observer identity. Normal run opens an existing journal; status/export opens it read-only and never creates it. Missing, mismatched or unreadable state must not be mistaken for first boot, because reinitialization would forget dedup and unknown acceptance. Record append-only observations/transitions/attempts, and derive the current view in a fresh reader. Use explicit transaction boundaries and documented durable SQLite settings; neither SQLite commits nor this review proves host/storage survival. State must live on a deployment-provided writable persistent volume, not /app or ephemeral task storage. No automatic history truncation or deletion is needed for the first unit; growth/storage exhaustion is a named operational limit.

If the journal cannot commit intent, do not submit. If it fails after receiver acceptance, stop nonzero: the receiver may have accepted while the observer cannot record the result. Preserve that ceiling; do not print “sent” as a repair. A later reader may only show historical facts when the observer is absent. The independently supervised process deadline/check-in is still required to discover absent/hung/storage-failed observation; it is not supplied by a stale journal row.

### C6 — Make fictional transport structurally explicit and keep the test finite (P2 scope/control condition)

“No real transport default” must be executable configuration behavior, not merely a label. Default invocation refuses to advertise monitoring/alert readiness. Observation-only is an explicit mode; alerting requires complete typed policy plus an explicitly selected **fictional local** receiver. The fixture transport must not accept an arbitrary remote URL, use ambient proxies, follow redirects or load a generic real-provider plugin. Prefer a local Unix socket for the declared Darwin/Linux source unit, or a tightly fixed numeric loopback protocol if that is the recorded choice. A source-level contract with bounded local I/O is enough; do not add a general webhook sender. Production adapter kind remains absent.

The real-process test needs a natural observer lifetime. Provide a finite sample-count/run-budget option using the same loop as standing mode, alongside one-observation `--once`; this avoids introducing a kill-based harness merely to end tests. The receiver fixture likewise has a finite budget or ordinary typed shutdown. Distinguish process execution exit from measured source state: completing a check does not mean the source is healthy or the alert accepted. Exit nonzero for configuration/storage/singleton/runtime failure; expose source/incident/submission state as typed reader fields. An ordinary stale observation can complete successfully while still carrying an open incident. The later operations document must pin the exact exit table before its tests are written.

## Smallest implementation-ready slice

The later brief should contain the six conditions above and these exact boundaries:

1. **One new operations package entry** (`packages.spine.operations.beat_watch`) with immutable validated configuration, a narrow tenant-bound read-only probe, explicit evaluator, short SQLite journal transactions, standing/finite/once process modes, and a separate read-only status/export mode. Separate functions are useful; a general scheduler framework is not. Reject nonfinite/negative policy durations and invalid bounds by named nonsecret errors. Do not record DSN, credentials, endpoints with secrets or contacts in the effective-config fingerprint.
2. **One small typed local alert port/adapter** with accepted/refused/unknown outcomes, stable message identities and bounded I/O. A separate-process fictional receiver belongs in test fixtures and has its own durable store and reader. No real transport, subscription, human ack, escalation cascade, worker restart or remediation.
3. **Versioned operational JSON artifact:** source/config identity distinction, journal/schema/run IDs, observation sequence and raw clock/mark facts, outcome categories, last-good sample, observed coverage/gaps, policy identity, incident reason history, immutable messages, attempts, validated receiver receipts, recovery evidence and explicit unavailable/unconfigured/exhausted status. It is an application journal, not a sealed spine chain. Existing proof verification must not be quoted as verification of it.
4. **No persistent writes to the monitored DB.** Session tenant configuration and the existing `tenancy.assert_session_tenant` guard accompany an explicit tenant predicate. Query the tenant identity, nullable mark and DB time together. Connection/statement/I/O timeouts are bounded; an unknown error is not coerced into a stale or healthy observation. No imports of worker.main, API session handling, send fences or paging sweep to perform a probe. The later environment supplies read-only permissions; no grants are created by this unit.
5. **Nonsealed usage/contract document**, affected architecture-map regeneration and normal test modules in `packages/spine/tests/test*.py`. The current shard walker already discovers that pattern (`evals/statespec_shards.py:134–140,262`). No eval runner, CI, package manifest or Dockerfile edit. Packaging support is a future declared-interpreter check, not an excuse to change a sealed file.

Explicit expectation of a running deployment, not tenant existence, enables no-first-completion/stale incident policy. Observation-only or disabled with NULL remains absence, never an alarm. Missing visible tenant is a context/visibility condition; unreachable source is not-read; neither is converted to NULL/never-recorded. If unreadability itself is alertable, name that engineering policy and the message “source observation unavailable.” Do not call it a stopped worker. Disablement is administrative suspension, not recovery; outstanding acceptance history survives it.

## Required later witnesses — ordinary, finite and independently readable

No witness below was run during this review. No new kill, network alteration, backend termination, clock manipulation, sabotage or cryptographic mechanism is required.

| Witness | Independent positive/negative evidence required |
|---|---|
| Committed red before observer implementation | A test using the proposed process entry expects a real incident/accepted-record path and fails on the old source's absent entry/artifact. Preserve that exact failure. This initial absent-entry red is not itself evidence that each later decision branch is discriminating. |
| Natural stopped beat | Start fictional receiver and observer as distinct processes; run an actual `python -m packages.spine.worker --once` against the allocated fictional tenant; allow natural exit. Independently SELECT its nonnull mark. Observe unchanged mark through the configured interval after the worker is gone. Require one opening incident, a receiver-durable accepted record through its own fresh reader, and an observer accepted-at-fictional-boundary record through its fresh CLI reader. Logs, evaluator return or local pending row alone fail the witness. |
| Continued-beat control | Run a finite series of real --once workers while the observer runs. Independently verify advancing marks and no stale opening across the fixture's observed intervals. Configure complete test timing explicitly with enough scheduling margin; bound all waits. No direct mark UPDATE in this connected control. |
| Natural recovery and second episode | After the accepted opening, run one real --once worker. Independently read the larger fresh mark, then require same incident, separate accepted recovery identity and receipt. Let the finite observer finish normally; restart against the same journal, require no duplicate accepted opening/recovery. A subsequent unchanged interval creates a different incident. |
| False recovery control | Pure typed evaluator records: larger-but-still-old mark, equal mark, future mark, regressed mark, changed generation, clock jump and unreadable interval cannot publish recovery. Pair them with a fresh advancing control that does. Do not change any system or DB clock. |
| Refusal then acceptance | The ordinary receiver returns a typed temporary refusal, then accepts on the configured allowed attempt. Before readback there is no accepted claim. Same message/incident IDs, distinct attempts, one receiver logical receipt. Generic success without valid receipt identity is not acceptance. |
| Unknown result and ordered recovery | At the port/journal contract level, typed unknown outcome and ordinary persisted started-without-result fixtures preserve ambiguity. Reconcile the same ID against a durably accepting local receiver. If source progress occurs first, no recovery submission precedes accepted opening; exhaustion retains both debts. No dropped response/packet/kill harness. |
| Startup, expectation and identity | Naturally NULL fresh tenant in observation-only/disabled mode has no incident. Explicitly expected-running fixture breaches its configured no-first-completion policy only after the named grace. Missing policy/sink/context/tenant is its own state. Restart does not reset expectation or attempt count. Configured deployment identity is never presented as measured process identity. |
| Unreadable source | Use the existing health test's ordinary unreachable local DSN shape (`test_health_seam.py:250–258,454–457`) or a typed unavailable probe result. No DB is stopped. Assert not-read, last-good sample preserved, no recovery. With explicit source-unavailable incident policy, receiver/state still work independently of the unavailable monitored DB. |
| Singleton, finite lifetime and state refusal | Two normal observer processes aimed at the same journal: one holds the lifetime lock, the second refuses without polling/submitting. First exits normally. Fresh process reads its records. Run against an ordinary missing required state directory/journal and invalid config: named nonzero refusal, no accepted receipt, no silently created replacement state. No host/disk-fault injection is requested. |
| Existing boundary preservation | Retain and run appropriate existing health/posture tests (including whole body/whole field set), console Last beat rendering checks, and relevant packaging/map checks after source exists. Do not weaken their assertions, add a healthy boolean/colour, alter public healthz, change send fences or pretend the existing page seam delivered. |

The future process fixture must explicitly set an allocated worker ID, own its DB/children/socket/directories, register cleanup before acquisition, and use a clean explicit child environment that leaves real provider/TSA credentials unconfigured. The primary worker has a naturally empty fictional workload; its own current source already says unconfigured organs can still complete. Existing living-loop evidence (`test_living_loop.py:1680–1768`) and the J-4 process segment (`test_journey_4_maintainer_recovers.py:456–479`) establish the source shape to reuse; neither currently proves an independent observer accepted an incident. No held verifier work is needed for this operational artifact.

Save the exact fixture policy, independent DB mark/time samples, each child command and exit, complete observer exported record, and receiver's independent accepted-message/receipt record. Assertions must compare identities and raw measurements, not call the maker's evaluator again as the expected-value oracle. Unit clock/receipt tables complement the connected process control; neither substitutes for it. Broader gate/CI runs belong to the accountable hand after source exists.

## Instrument ceremony and future review scope

**Treat this future unit as a new measuring/operational guard under ruling 64, as narrowed by ruling 89.** This is an explicit application of their instrument definition, not a claim that they name this future file. It converts observations and thresholds into incident/acceptance verdicts on which a maintainer may rely. Putting it under packages rather than tools does not remove that measurement role. The register's existing new-architecture-map entry also demonstrates that an instrument can require the ceremony without changing a pre-existing check.

The exact standing requirement is one ordinary independent non-builder review **plus** one distinct review charged only with “enumerate every check before and after; does any weaken, skip or acquire a bypass?”, then the checker-change register entry, revert path and digest, alongside the required green gate/CI and retrievable landing basis. Ruling 89 replaces 64's original three-door count; do not reimpose that obsolete count. Sealed paths remain reserved. Ordinary regression tests alone do not automatically make every feature an instrument change; the observer's verdict-producing measurement role is the reason here.

The later ordinary door should trace the complete process→probe→journal→submission→receiver→reader path and independently reproduce the finite red/control/recovery chain. The bypass door's bounded charge should enumerate the newly added guards: expectation/config completeness, tenant scoping, timing/epoch consistency, source freshness versus progress, incident identity, no loss of unaccepted history, immutable message/receipt matching, lifetime singleton, required state, typed failure/unknown outcomes, fictional-only local boundary and unchanged console/public semantics. It should compare source checks and acceptance rules before/after and use already-scoped ordinary controls. This is not a commission for a new adversarial/security/crypto campaign, the held verifier exercise, external endpoint probing or source sabotage.

Register/revert/digest content is due with the later actual landing, using its real commits and door paths. A revert removes the new observer runtime and tests/documentation, leaving existing mark/display semantics intact; historical local journals/receipts are not silently deleted by a source revert. No register entry is made for this read-only design report.

## Engineering decisions versus genuine promise forks

Choosing SQLite, module boundaries, message IDs, bounded retries, incident sequencing and explicit alert-policy configuration is reversible engineering inside the already-named watcher. Ruling 100 supports recording those choices as engineering. Missing code is not in itself a founder fork, and no new software-approval ceremony is invented here.

The following remain genuine reserved changes if desired: changing C3-4's fact-only console into a health verdict; promising a numerical maximum detection time or human response outside the existing commitment; reaching a real operator/device or granting credentials/privileges/spend; opening infra or changing sealed files. First recommendation is the local source slice with all those boundaries preserved. A managed independent probe with real subscriber is a valid later deployment option, but needs its own actual schedule, source access, storage/check-in failure behavior and accepted-recipient evidence. Neither SNS topic acceptance nor desired_count=1 supplies it.

I would not frame “unknown means success” as a selectable alternate implementation fork. It contradicts truth-first evidence and the current plan; reject it within engineering. If a new service claim is requested, present its exact new promise and required operating capability for the founder's decision. No endpoint, production timing value, response commitment or real operational act is selected by this report.

## Disposition and explicit stop

The plan has the right bounded aim and source boundaries. Incorporate C1–C6 verbatim in substance into the later implementation brief, with the ordered-message and standing-loop choices made above. The resulting source unit can earn evidence for an independent *fictional* acceptance path, not production paging, universal liveness or human reach. It must retain the no-first-beat, observation-unavailable, clock-uncertain, unaccepted and observer-failed cases as facts rather than erase them to look complete.

**Explicit stop:** this read-only design review is complete. No runtime is SAFE or deployed by it; G-J4-c remains RED, and no E*/capability/register/ledger entry changes. No resources were acquired and no next execution is armed. The next maker assignment, any engineering-policy record and the later ordinary+bypass/landing ceremony belong to the accountable hand. No cost or runtime result is invented.

### Final read-only closure

After writing the report, absolute `git -C` reads returned:

```text
rev-parse HEAD origin/main:
dce1a1b6dfd3afc595ff0d15d291c0de71269980
ac26388c7d8173a6d0942dbbfb351a58ace913b3
branch --show-current:
codex/land-walked-reach-source-only-2026-09-28
status --short:
[no output]
```

No product process, database, receiver or container was started. Only this new report was written for the assignment; the prior send-core report was not modified.
