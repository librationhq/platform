5391 independent STATIC bypass verdict: the exact 5387 recovery source has no identified weakening or gained bypass within this review, but I withhold approval of the combined source/witness proof package. One P2 verification defect, 5391-W1, remains in the witness's claim that it detects every forbidden extra wait. No candidate source behavior defect was found. This is not native qualification or execution authority.

T2 off-cliff, report-only. I made none of the candidate, witness or inherited source. I consulted no sibling current review and performed only file/text/JSON/hash and nonexecuting AST inspection. Root's live 5377 ceremony and session 26568 were untouched. All target imports, evaluation, compilation, tests, process/resource/Git/network/Docker acts remain UNRUN. Only new 5391 reports were written.

Exact reviewed identities, labeled SHA256:

- Brief: `afd4336514c0c3aa8523f05caf478b2758ec215e2a7930085f654824f4a3a16a`.
- Candidate, 38,656 bytes: `6cd43948d93e9351f8e8c582e4c5803c1699dfd8f73d44a70697544a9550b9d1`.
- Witness, 10,121 bytes: `ab824f20a43eb8a3d582b712318f4fd9e6400b4126e6e28ecf3b31513c2f23d5`.
- Maker complete final: `97615dac1dc2f9bea4073d2341467291da22e7b0a728f7acdda41027c4fad5f7`.

All 12 maker output identities and all 221 finite maker input rows match. All 12 predecessor output identities also match. These are identity checks, not runtime reapproval of the historical collection. My finite input register contains 241 distinct paths, with semantic reading separated from identity-only verification. Vision SHA256 is `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`; the constitution's declared Card pin is `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`. The Card, complete Vision, START_HERE and Codex adapter were read.

The candidate is exactly the 27-byte deletion of the unused inner observation from 5383. Every byte outside reconcile equals both 5383 and original 5373, including all 23 other functions, caller/finalizer, result-first ancestor, source/native/default-handler checks, freshness, ownership, reservation, resource gates and time limits. Shared core, qualifier and guest identities remain unchanged. No runnable assembly, local binding, adoption or receipt is supplied.

Before/after safeguard accounting for the full 5373-to-5387 cure:

| Boundary | Original 5373 | Candidate 5387 |
|---|---|---|
| Registration before effects or completion flags | Exact LAUNCH/binding/PID/PGID/supervisor/argv/time equality and strict PID checks | Identical, including resolve_attempt's separate authentication |
| Already-complete return | Could ignore prior observation debt | Refuses retained observation debt before return |
| Presence observation | Only ProcessLookupError meant absence; other errors escaped | Successful probe means present; ProcessLookupError alone means absent; other errors remain unknown and are recorded permanently |
| Signal permission | Stage followed a non-absent probe | Positive presence, unretired custody and no encountered observation failure are all required |
| Probe error while owning an unreaped child | Could unwind the remaining waits | Stops further sends but preserves bounded owned wait opportunities |
| Absence with an unreaped child | Could break before reaping | Grants no send and does not discharge the reap obligation |
| Actual reap or non-null exit cache | Could reach a later numeric signal stage | Retires further sends and status waits; a cache alone cannot fabricate direct_child_reaped |
| ECHILD | Refused without a known reap | Records the error and unresolved-reap debt, retires custody, never fabricates a status |
| Inner loop observation | Fallible, with no necessary decision beyond final state | Removed; required pre-stage and final observations remain |
| Final resolution | Reap plus observed absence | Same conjunction, additionally no encountered observation failure |
| Errors, interruptions and work outcome | Preserved by note, pending state, clean and final exit | All surrounding bytes identical; physical cleanup cannot erase the original failed work |
| Bounds | Three graces .3/.3/.6 and .025 sleeps | Identical; no additional timeout or signal capability |

The deleted call's observation/error effects are explicitly removed. A hypothetical error at an uncalled observation is not an encountered failure; errors actually encountered at retained mandatory observations remain debt. That distinction is valid source reasoning, not an explanation of native EPERM. A still-live or unknown-reap child cannot satisfy group_done, and observed numeric presence after consumed completion grants no renewed send or wait authority. Later absence cannot clear an earlier recorded observation failure.

5391-W1 is a concrete witness gap. In W/5387/test_postkill_probe_reap.py, lines 59–63, waitpid validates PID, flags and unconsumed status before appending to waits/events. An AssertionError from these checks is caught by the very resolve_attempt being tested, at candidate lines 300–305. Several refusal branches do not reject that unexpected AssertionError.

A complete static counterexample is the completed-with-prior-probe-debt branch. Hypothetically insert, after reconcile's registration authentication and before its fast path, only: if group_done(r), call os.waitpid(pid, os.WNOHANG). This wrongly attempts another wait on a consumed child. The double raises before recording the attempt. resolve_attempt catches that AssertionError, preserves the existing completed flags, original cause, pending TERM and retained PermissionError/debt, adds the expected unresolved debt and returns False. Every assertion at witness lines 156–164 still succeeds: effects, waits and events remain empty, physical completion remains true, and the old PermissionError/debt remain present. The other four variants enter with group_done false and are unaffected. Thus this whole five-variant witness can miss that prohibited operation. No mutant was written or executed; this is a source-derived counterexample, not an observed test result.

This gap was carried from 5383's double; it was not introduced by the 27-byte recovery-source deletion. The minimal correction is to record attempted operations before validation and check outside resolve_attempt that unexpected double assertion/validation failures were not swallowed. No framework redesign or recovery-source change follows from this finding. The corrected witness needs fresh independent review and the later actual modeled qualification already owed.

The revised causal schedules themselves are sound on inspection: post-KILL exit becomes available on the second post-KILL wait independently of probes; the mandatory initial-error case becomes waitable at fixed fictional time .50; mandatory final error, consumed completion and retained prior debt remain distinct. The five stated baseline failures and candidate outcomes are plausible source predictions only. None was executed. The new witness's actual construction order is disclosed; saving it before the candidate file does not establish independently witnessed test-first development.

Ruling 64(b), source-only: NO identified check weakening or gained bypass in the reviewed source change, within the stated static scope. The required registration, custody, presence, permanent encountered-error debt, completion and final outcome protections remain. Ruling 64(b)/123 for the combined proof package: I cannot supply an unqualified NO because 5391-W1 permits the witness to miss a forbidden operation. No new re-binding or acceptance of unreviewed bytes is approved by this report.

The old actual result remains six supported finite native cases, new-cleanup-signal FAILED actual125/child125, old-interruption UNRUN, and the complete qualification incomplete. Original work cause and later cleanup errors remain recorded; OS cause is UNKNOWN. All eight native obligations remain owed as a complete set. No modeled prediction or source acceptance authorizes a retry, resource/backend advancement, platform acceptance or real use.

STATIC-CHECKS.json and INPUT-IDENTITIES.json accompany this complete saved final; OUTPUT-HASHES.json identifies outputs and excludes itself. One file-only report preparation attempt lacked the H alias for two pin inputs and raised ValueError before writing anything; only that alias mapping was corrected, without changing evidence. Root owns the next action. STOP.
