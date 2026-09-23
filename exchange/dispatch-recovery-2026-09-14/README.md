# Dispatch recovery — current process-death evidence and cure boundary

14 September 2026. **Report-only preparation under the active full-platform goal. No product, safeguard, sealed source or parked package is changed.** The approval-review cure remains unlanded, and D10 plus the previously recorded resource/keeper asks remain unanswered. The broader program's decision-session and sequence-amendment conditions are not bypassed here.

## What is now measured

A normal control and six child processes exercised the current send path against one disposable PostgreSQL database. Each selected process stopped at an observed milestone; the parent sent SIGKILL to that exact child and recorded return code −9. The parent then ran the real `worker._dispatch` organ on a fresh call. A separate flushed file recorded the fake sender's accepts so that killing the sending process could not erase them.

The earlier assessment used an injected exception. This run strengthens that evidence with actual process death and extends it to later boundaries. The normal control reached `notice_active` and three fake accepts. Every crash schedule below left a state the normal dispatch organ did not fully recover on the measured pass.

| Kill point | Process return | Outbox after recovery pass | Notice after recovery pass | Delivery rows after recovery pass | Fake accepts |
|---|---:|---|---|---|---:|
| No kill (control) | 0 | executed | notice_active | 3 gateway_accepted | 3 |
| After claim commit | -9 | claimed | approved | none | 0 |
| After authorization commit | -9 | executed | approved | none | 0 |
| After first delivery INSERT, before transaction commit | -9 | executed | approved | none | 0 |
| After recipient work commits, before first send | -9 | executed | dispatching | 3 gateway_accepted | 3 |
| After fake acceptance, before result record | -9 | executed | dispatching | 2 gateway_accepted, 1 sending | 3 |
| After all results, before activation | -9 | executed | dispatching | 3 gateway_accepted | 3 |

The claimed lease was also allowed to expire on the actual database clock, without editing its timestamp. Another real dispatch-organ pass still left it `claimed`, notice `approved`, with zero delivery rows and zero fake accepts. The existing worker has no expired-claim reaper. The prepared delivery rows in the later schedules do recover through `release_deferred`; claiming that all mid-loop work is lost would be wrong. The missing pieces are preparation recovery, ambiguity ownership, and lifecycle completion.

The inside-transaction death left neither the provisional notice transition, its staged event, nor its first delivery row committed. That transaction's atomicity worked. The independently committed outbox authorization is what stranded it. Conversely, the accepted-but-unrecorded schedule left one row at `sending` even though the fake sender's separate record proves it accepted the call. A normal worker pass recovered the other two queued rows and did not promote or reconcile the ambiguous one.

All seven cases retained the same approval identity and rendering hash across the measured steps. No case duplicated an accepted delivery in this run. This does not establish exactly-once provider behavior, absence of duplication in other schedules, or the full AC-10 floor.

## Evidence and limits

- [Runnable characterization instrument](process_death_probe.py), [driver output](run-01-driver.log), [structured results](run-01/results.json), and [source hashes](run-01/source-manifest.json). Each child has its own capture in `run-01/`; `provider.jsonl` records only synthetic delivery identifiers, not addresses or notice bodies.
- Worker identity `24140`, owned container `spine-intake-test-pg-24140`, port `29641`. The instrument checked that this name was unused before setup, then verified the owned container was absent after teardown. Driver exit was 0, meaning the instrument completed; it does **not** mean the recovery requirements passed.
- Real worker-process kills and real PostgreSQL commits/rollbacks; local fake SMS sender, three synthetic recipients per case, no email qualification, provider network, real people or production credentials. The database connection is the privileged existing test fixture, not the still-unqualified deployed application identity.
- Recovery invokes the production dispatch organ, not the whole worker CLI or a deployed service supervisor. No database-server crash, restart-from-backup, random-kill distribution, provider timeout qualification or long-duration soak was performed.
- `notice.dispatched` counts in this probe are **staging rows**. The probe does not fold or timestamp them into the sealed chain. The full durable domain/proof requirement therefore still needs that broader replay test.
- One control plus one kill at each of six selected points is a defect characterization. The ratified floor remains 3,000 iterations across 12 durable boundaries, at least 1,000 per channel, retained seeds, deterministic and random kills, the 100-concurrent CMMS leg, and bounded ambiguity reconciliation/escalation. This report does not substitute its six points for that matrix. [AC-10 floor](../../exchange/MERGED_FLOORS_PROPOSAL.md).

## Consequences for the next cure

The next integrity arc must finish recoverable dispatch, not merely make the original pre-wire example green. Its basis is the existing requirement for a transactional outbox, replay across every durable boundary, expired-claim recovery, visible bounded failure handling and honest provider ambiguity. [Architecture §5.7](../../ARCHITECTURE.md), [AC-10](../../GROUNDWORK.md).

**First-best direction:** make consumption of the authorization claim and durable recipient work one owned database transaction, with no provider call inside it. Keep the external public contract rejecting caller-owned or wrong-isolation transactions. Roll back failed preparation fully, then commit its fail-closed claim release separately on an idle connection. Reuse one authoritative epoch derivation/fence rather than copying its SQL. The final claim, lease, expiry and authorization checks must use a current database clock after waits; moving today's autocommit `now()` predicates into a long transaction without changing their clock semantics would introduce a new stale-lease defect. A successful durable handoff can then be resumed from its own recorded work, retaining notice, approval, audience and per-delivery identity.

This direction is an engineering proposal, not implemented code or accepted authority to alter a safeguard. It must retain every existing refusal witness and gain tests for the owned transaction, rollback/release boundary, lock waits and time changes. The source's claim that the constitution requires the wire before all durable preparation is a maker interpretation: separation of provider acceptance from its outcome record does not prohibit durable recipient work before the call. A specific contrary founder ruling would govern; none has been established by this investigation.

**Second-best direction:** a distinct durable preparation record before authorization consumption, with a single resumable owner and exact references to the sealed approval, audience and delivery identities. This may earn its extra state if measured fan-out size makes one preparation transaction too costly. It otherwise introduces another ledger, more partial states, reconciliation work and possible duplication of sensitive audience material. It must not become a second mutable audience or a new authority source. A fresh outbox row, notice duplication, `executed → pending`, or an unguarded `resume_send(approved)` shortcut is not a credible cure.

Both directions require regular-worker recovery ownership. Merely exposing a manual helper leaves the operational failure intact. In particular:

| Obligation | Observable acceptance for this arc |
|---|---|
| Expired claims | The regular worker reclaims expired, unconsumed work under a single-winner CAS, revalidates authority and makes progress; a live claimant cannot be stolen. Retry accounting and visible bounded failure behavior remain truthful. |
| Preparation | A kill at every preparation write/commit boundary leaves either recoverable unconsumed work or the complete durable handoff. No orphan `executed + approved + zero work` state is newly created. |
| Legacy stranded work | Detect already existing stranded states by evidence. Recover only when no provider attempt could have occurred and current authority permits it; otherwise preserve ambiguity and route to a named operator. Do not erase outbox history. |
| Concurrent recovery | Two restarting workers cannot create duplicate recipient work or both acquire the same send attempt. Existing approval and audience identities remain fixed. |
| Current authority | Recovery and actual send-attempt entry honor revocation, the relevant epoch, freeze, caps, expiry, consent/STOP and declaration withdrawal. Test changes while waiting on locks as well as between ordinary Python calls. Frozen work is not permanent authorization. |
| Provider ambiguity | A lost result never becomes a fabricated delivery. The regular worker owns timed transition/reconciliation and bounded resend-or-escalation under the existing duplicates-over-drops rule. Provider timing values require their qualification; no invented production timeout is accepted. |
| Completion | Restart after the last result completes the notice/outbox lifecycle idempotently, with the required domain/proof relationship. Define acknowledgment as the specific completed handoff it proves; it must never imply recipient comprehension or completion of outstanding protective duties. |
| Deferred and suppressed legs | Quiet-hours clocks, fallback ordering, withheld evidence and unresolved reach obligations survive recovery. Finishing initial fan-out must not silently cancel those responsibilities. |
| Operability | Stalled work has a visible reason, accountable recovery owner, next action and bounded escalation. A permanent visible queue is not successful recovery. |
| Full evidence | Fold and verify the domain/proof record, exercise the restricted app identity and full worker path, then qualify both adapters and the full ratified crash matrix before claiming platform readiness. |

The amendment/landing classification must be made from the concrete implementation. Ordinary product regression tests are permitted by answer 29; any actual change to gate machinery, acceptance rules or a weakening/replacement of a safeguard remains founder-reserved. The retry/reconciliation clock settings already reserved for provider qualification remain reserved. No new product policy is inferred from this report.

## Session continuation

The previous goal turn made progress by producing the exact wording proposal and independent authority review. This goal turn made progress through a new executable instrument and stronger, scope-limited evidence that changes the recovery arc's required contents. There is no live probe process left to wait on: session 87136 completed with exit 0, and its owned container was removed. The full platform is not complete, and the goal remains active.

Next independent preparation is the recovery implementation contract and its meaningful negative regressions, subject to the current report-only boundary; implementation/landing still follows the answered authority and remaining decision-session conditions. D10 is not re-asked or presumed answered. The parked packages and doctrine HOLD remain untouched.

**Independent evidence audit, appended.** The reviewer matched all seven
snapshots to the driver capture and confirmed six distinct SIGKILL milestones,
the lease-expiry observation and unchanged source hashes. The fake sender file
contains 12 records with 12 distinct delivery identifiers; the sum of the
per-case counted accepts is also 12. The [accounting check](run-01/accounting-check.json)
preserves that result. This resolves unmatched-call accounting for this run;
the instrument's per-case snapshot still filters by current delivery identity
and is not a general oracle for hypothetical calls made before a durable row
exists. A future normative regression should count unbound calls explicitly.
The unchanged rendering hash is the stored hash column, not a fresh digest of
all artifact JSON bytes. No broader artifact-immutability claim is made by this
probe. The surviving parent invoked the recovery organ; the killed subprocess
ran `run_send`. No supervisor/CLI restart qualification is inferred.

**Preparation verification and stop record.** The existing fictional-register
suite passed all 12 tests (6.757 seconds). That validates its declared register
checks only, not recovery. Main was freshly measured at `eb18e29` on the primary
checkout with zero dirty entries. All 21 reviewed approval-cure files remain
byte-identical to their review manifest. This continuation authored only the
probe, report and evidence beneath this directory. Both instrument sessions
(87136 and 86606) completed; the independent reviewer finished. There is no
remaining process to poll. This bounded report-only preparation stops here,
with the full platform goal active and its unresolved decisions preserved.
