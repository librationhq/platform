# DOOR 4448: N2, both fake wires through the worker

- **Checker:** worker 4448 (Claude Opus 5.5). I built none of this change, spawned no agents and wrote nothing in the worktree.
- **Tip pinned:** `claude/n2-fake-wires-4445` @ `e42126ca23290df2b9c2cb4df9854b5ec4afde7b`. Its merge-base with `origin/main` is `d66930950b19567aee391b9c6e7b6ad06ae17301`, and it is exactly one commit ahead. `git diff --stat origin/main...HEAD` gives `test_living_loop.py | 105`, `worker.py | 44` and `2 files changed, 129 insertions(+), 20 deletions(-)`.
- **Landing-Basis:** it cites `exchange/RULINGS_2026-09-24.md at c96283f3`. That commit is an ancestor of `origin/main`, and `git diff c96283f3 origin/main -- exchange/RULINGS_2026-09-24.md` is empty.
- **Rule applied:** ruling 89. Only a BEHAVIOUR or SECURITY finding blocks.

## 1. Behaviour

**Does the email seam reach every send site, and nowhere else? Yes.**
- The call path is: `beat(..., adapter=None, email_adapter=None, ...)` (worker.py:1147) → the dispatch organ's lambda (worker.py:1196-1199) → `_dispatch(..., email_adapter=None)` (worker.py:766-767). From there it goes to `run_send(..., email_adapter=email_adapter)` (worker.py:781-783) and to `release_deferred(..., email_adapter=email_adapter)` (worker.py:802-803).
- I ran `git grep` for non-test callers of `run_send(`, `release_deferred(`, `resume_send(`, `_drive_queued(`, `record_dlr(` and `mark_ambiguous(`. The only hits are worker.py:781, worker.py:802 and api/app.py:699.
  - app.py:699 is `record_dlr` behind the ESP webhook. It records a provider's answer and takes no seam, so the DLR path needs none.
  - `resume_send` and `mark_ambiguous` have no production caller (worker.py:176-180 says they are not run). Neither seam reaches them, which is consistent.
- Retries also carry both seams:
  - An item the fence refuses goes back to `pending` and re-enters `run_send` on the next beat.
  - A freeze mid-loop leaves rows `queued` for `release_deferred`.
- Outside the docstring (worker.py:107), `email_adapter` appears in worker.py only at :767, :783, :803, :1147 and :1198. No other organ receives it.

**Does an email row ever go above `dispatched`? Not in the worker. Does the SMS path change? No.**
- `_ACCEPT_STATE = {"sms": "gateway_accepted", "email": "dispatched"}` (send.py:147). `_drive_queued` moves every accept to `_ACCEPT_STATE[channel]` (send.py:966). email.py:9-18 says the same thing in prose.
- The only move above `dispatched` on email is `record_dlr` (send.py:1336), reached through `/webhooks/email/events` (app.py:641). The worker never calls it.
- The SMS path:
  - `run_send`'s channels are `["sms"] + (["email"] if email_adapter is not None else [])` (send.py:541-542).
  - With no email seam the mint is exactly the old path.
  - With one, SMS still comes first with offset 0 (cascade.py:55, :192-197).
  - The diff touches no line of send.py.
- The tip run is green. R4, below, goes red.

**Does `main()` still pass no wire, and does the boot line name both gaps? Yes.**
- worker.py:1721-1726 prints `worker: wires unconfigured — sms (no provider), email (no provider)`.
- worker.py:1732-1734 calls `run_forever(..., once=..., understanding=..., window_at=...)`. It passes no `adapter` and no `email_adapter`. The dispatch organ therefore reports `unconfigured` through its gate (worker.py:1175-1177).
- No code outside the tests wires either seam. I grepped for `FakeWire|FakeMail|adapter=|email_adapter|worker.beat|run_forever` outside the tests:
  - The only hits are send.py, worker.py, intake/worker.py, understand/provider.py and one evidence text file.
  - One exchange harness names `worker.beat`, and it lists it as a FORBIDDEN code identity.
- Nothing sends before a provider exists.

**Is the ponytail ceiling honest and marked? Yes.**
- The comment is at worker.py:1192-1195. The gate checks the SMS seam alone (worker.py:1199).
- With an email seam only, the organ returns `{"unconfigured": "adapter (the SMS seam — no provider exists at T0)"}` and mints nothing.
- The stated reason holds:
  - `run_send` always mints SMS rows (send.py:541).
  - A row with no seam is skipped and counted `unroutable` (send.py:904-907).
- The comment names the upgrade path.
- One consequence goes unstated. Held email legs are released only inside the gated organ (worker.py:802), so a beat with no SMS seam releases none. That is visible as `unconfigured`, not silent, and it does not bite today.

**Is the slate-G 15-minute hold respected? Yes. The clock pull brings it forward lawfully and does not bypass it.**
- The seed is `{"minutes": 15}` (0075:151-155), ratified as seeded (0076:44-47).
- The witness asserts that nothing was emailed on the minting beat (test_living_loop.py:895). R6 turns that assertion red.
- It then runs a test-only UPDATE with `tenant_id=%s AND notice_id=%s AND channel='email' AND state='queued'` (test_living_loop.py:896-902). The UPDATE moves `deferred_until` earlier, which 0075's guard permits (0075:201-209: "lifted or brought forward, never pushed back").
- The release then goes through the product's own path: `release_deferred` → `verify_hold_epoch` → `_drive_queued`, with consent asked again.
- R7 probe, in a scratch copy with no change to logic:
  - `PROBE-SECONDS-AHEAD [900, 900, 900]`
  - `PROBE-POLICY ({'minutes': 15}, 'founder (slate G ruled 2026-08-07 — ratified as seeded)')`
  - `PROBE-DETAIL [('staggered 15 min behind the primary channel (the ratified cascade window, slate G)',)]`

## 2. Security and privacy
- **No real adapter, credential or network.** `FakeMail` (test_living_loop.py:152-161) appends to a list and returns `EM-<first 8 of client_ref>`. Its `send(*, endpoint, subject, body, client_ref)` matches `EmailAdapter` (email.py:48-54).
- **My runs made no provider call.** No model-provider key is set in this shell, and there is no dotenv in `packages/`. The logs show `understanding: unconfigured — missing …`.
- **Fixture addresses are reserved.** `MAIL = {ref: f"{ref}@example.edu" ...}` (test_living_loop.py:128) uses an RFC 2606 reserved domain. The phone numbers are the existing fictional 555-01xx.
- **NADIA's suppression holds on both channels.**
  - In the rows: `("endpoint_suppressed", "opted_out")` for sms and email (test_living_loop.py:905-914).
  - In the seals: `delivery.endpoint_suppressed` carries `channel` (test_living_loop.py:1126-1133).
  - Both are green at the tip.
- **No SQL in the product change.** `git diff origin/main...HEAD -- packages/spine/worker.py | grep '^+' | grep -v '^+++' | grep -c -E 'SELECT|INSERT|UPDATE|DELETE|execute\('` → `0`.
- **Every new test statement carries the tenant.**
  - The fixture INSERT has a `tenant_id` column (test_living_loop.py:439-445).
  - The UPDATE has `WHERE tenant_id=%s AND …` (test_living_loop.py:899).
  - The export-check SELECT is tenant-scoped (test_living_loop.py:1117-1119), and so is `_rows` (test_living_loop.py:644-650).
- **No endpoint reaches the logs.** `_log_beat` logs only the counts and notice ids that `run_send` and `release_deferred` return.

## 3. Tests
I ran each module from the worktree root, one module per process, with `SPINE_TEST_WORKER=4448 python3 -m unittest packages.spine.tests.<module>`. That is container `spine-intake-test-pg-4448` on port 9949. Python is 3.14.3.

| module | verbatim |
|---|---|
| test_tenancy_guard | `Ran 11 tests in 16.724s` · `OK` |
| test_suite_integrity | `Ran 6 tests in 22.616s` · `OK` |
| test_send_worker | `Ran 17 tests in 16.004s` · `OK` |
| test_send_deferral | `Ran 9 tests in 15.537s` · `OK` |
| test_confession | `Ran 53 tests in 20.825s` · `OK` |
| test_living_loop (last) | `Ran 18 tests in 24.860s` · `OK` |

**How the re-drives were run.**
- Every re-drive ran in a scratch copy made with `git archive e42126ca… packages db | tar -x` under my scratchpad, with one mutation each.
- The worktree was never written, so the `git checkout -- packages/spine/worker.py` restore the brief allowed for was not needed.
- The mutation script is `doors/n2-4448-redrive/mutate.py`, with each run's log beside it.

| drive | mutation | verbatim result |
|---|---|---|
| **R1** | worker.py replaced by `origin/main`'s | `Ran 18 tests in 17.196s` · `FAILED (failures=1, errors=5)`. The story errors with `TypeError: beat() got an unexpected keyword argument 'email_adapter'`, and 4 more tests error the same way through `_beat`. The process-entry test fails with `AssertionError: 'wires unconfigured — sms (no provider), email (no provider)' not found in ''` |
| R1b | tip, with `email_adapter` removed from the `run_send` call only | `Ran 18 tests in 24.859s` · `FAILED (failures=1)`, at :902: `AssertionError: 0 != 3 : no held email leg per person` |
| R1c | tip, with `email_adapter` removed from the `release_deferred` call only | `Ran 18 tests in 24.023s` · `FAILED (failures=1)`, at :904: `AssertionError: Lists differ: [] != [<the three fixture example.edu addresses>]` |
| **R4** | send.py:147 email accept set to `gateway_accepted` | `Ran 18 tests in 24.228s` · `FAILED (failures=1)`, at :911: the email rows read `gateway_accepted` where `dispatched` is expected (message suffix `: email`) |
| R5 | fixture: NADIA's email `opted_out` set to False | `Ran 18 tests in 23.909s` · `FAILED (failures=1)`, at :902: `AssertionError: 4 != 3 : no held email leg per person` |
| R6 | cascade.py:78: `elevated` added to PARALLEL | `Ran 18 tests in 23.730s` · `FAILED (failures=1)`, at :895: `Lists differ: [<three addresses>] != []` |
| R7 | probe only, no change to logic (§1) | `Ran 1 test in 17.330s` · `OK` |

**Cleanup.**
- `docker ps -a --filter name=spine-intake-test-pg-4448` shows the header only. Each tearDownClass had already run `docker rm -f -v`, so no `docker rm` was needed.
- `git status --porcelain` is empty.
- `git status --porcelain --ignored` is identical to my snapshot from before the runs.
- HEAD is still `e42126ca`.

## 4. The two things not built

### (a) No fake marker in the export
**My reading.** Ruling 71 does require the export itself to carry the disclosure. The ruling reads "with their states disclosed as a fake's states in the export" (RULINGS_2026-09-24.md:415-416 on main, and "honest states of a fake, present in the export", :401). The acceptance map books N2 as "both channels' states in the export, disclosed as a fake's" (evidence/maps/acceptance-2026-09-24.md:139-140). N2 delivers the states in the export but not the disclosure, and the maker says so.

**What the export actually contains.**
- `export_card` returns `{"events", "card_merkle", "checkpoints"}` (proof/export.py:120). No projection is included.
- A move's seal is `{"delivery_id","from","to","detail"}` plus `_actor {"type":"system_job","ref":"notify.send"}` (send.py:150-156 and :227-229). It carries no channel, no receipt and no wire.
- The fakes' `SM-`/`EM-` refs live only in `delivery_projections.receipt_ref` (send.py:198).
- `notice.dispatched` names both channels and their clocks, but no wire.
- Sealed envelopes carry no time (fold.py:434-439).

**What an auditor reading only the export would conclude:** that a provider accepted each message, SMS at the gateway rung and email at the ESP rung. A real Twilio or SES accept reads exactly the same, and nothing in the bundle marks the difference. The auditor also cannot tell which channel a move was on except by inferring it from the rung. The witness itself has to join `delivery_projections` to do that (test_living_loop.py:1116-1121).

**Why this is not a BEHAVIOUR finding at this tip.** No export that leaves a test process can carry a fake's accept:
- `main()` wires nothing (worker.py:1732-1734).
- No harness outside the tests wires a fake (grep in §1).

The problem becomes real the day a demonstration export is minted from a database run on the fakes. That is N4, the AC-1 story over the route export.

**Smallest honest shape (advisory, for a follow-up unit before N4 or any AC-1 claim that rests on an export):**
1. Each adapter declares its wire: `wire = "fake"` on FakeWire and FakeMail; the real adapters name their provider at the wire gate.
2. `_drive_queued` reads `seam.wire` and passes it into `_move`. If the attribute is missing, it refuses loudly, as `_ACCEPT_STATE` already does for an unknown channel.
3. `_move` adds `"wire"` and `"channel"` to the `delivery.state_changed` payload on every move out of `sending`, since those moves are the wire's own answer.

Why this shape:
- It goes in the payload, never in `_actor`: fold.py:428 quarantines any `_actor` that is not exactly `{type, ref}`.
- It is per move, not per notice, because a later beat drives the email leg with its own seam, not the minting beat's.
- It needs no migration: `delivery.state_changed` has no ruled payload band (0002:65).
- A top-level "wires" line in each export would be weaker. `verify_export` checks events, merkle and checkpoints only, so that line would be an unsealed claim by whoever exports.

### (b) NADIA's email opt-out is a fixture belief
**My reading.** No production path exists today for a member to opt out of email before a first email. Every door I checked:
- The member's own STOP door, `/webhooks/sms/inbound`, writes the SMS channel only (app.py:758, :772, :786-791).
- The only email suppression writer is the ESP complaint inside `record_dlr` (send.py:1427-1433). It needs a delivery row with a provider ref, which means an email has already been sent.
- `/n/{token}` is a GET with no consent action (app.py:794), and the link only arrives inside a message.
- No console POST route touches contacts or suppressions (console_api.py:728-3115).
- Nothing in `packages/` writes an email `member_contacts` row. Only the institution's mirror does, and here the fixture plays it (test_living_loop.py:439-445).
- R5 confirms it. With the fixture flag false, NADIA's email leg is minted like everyone else's. Her SMS STOP, her own act through the real route, does not reach email.

**Advisory gap (member rights). Where the door would live.**
- It belongs beside `/webhooks/sms/inbound` in packages/spine/api/app.py.
- It would write through `record_endpoint_suppression(channel="email", source="member_email_…")` (send.py:1164), the one store under ruling 5. It would supersede the `member_contacts` email row the way `_sms_consent` does (app.py:727).
- To work before a first email, it needs one of two things: a member-authenticated surface (U7's member session; F-15/Q-36), or an operator-witnessed console act recorded on the member's behalf.

**Open questions.**
- Whether an SMS STOP should also withhold email is a canon question (per-channel consent under Q-37/Q-38), and it is the founder's to rule.
- On the brief's tag: GROUNDWORK.md:236 defines AC-3 as "Delivery states never coerce upward". This gap is on the consent side, so I would file it under member rights rather than AC-3.

## 5. Claims beyond evidence

| maker's claim | verdict and evidence |
|---|---|
| `email_adapter` is threaded `beat` → `_dispatch` → `run_send` and `release_deferred` | **Held** (§1) |
| `main()` passes neither wire, and its boot line names both gaps | **Held** (worker.py:1721-1734); the literal is pinned at test_living_loop.py:1648-1651; R1 goes red |
| `FakeMail` has `EmailAdapter`'s shape | **Held** |
| Each resident has an example.edu email contact, NADIA's opted out | **Held** (test_living_loop.py:128, :439-445) |
| The follow-up passes both wires, pulls the clock and beats again | **Held**, with a tenant predicate (§1) |
| SMS rows reach `gateway_accepted`, email rows exactly `dispatched`, NADIA is suppressed on both | **Held**; green at tip, and R4 goes red |
| "Email … never higher" | **Held within the story.** In general, `record_dlr` lawfully lifts email on an MX 250 |
| Both channels' `delivery.state_changed` moves are in the route export | **Held, with a qualifier:** the channel of each move is attributed by a DB join, not by the bundle (test_living_loop.py:1116-1121) |
| `release_deferred` is the worker's only door to the staggered email leg | **Held** (no caller of `resume_send` outside the tests) |
| No SQL in the product change | **Held** (count 0) |
| R1–R4: the witness fails as the change is withdrawn piece by piece | **Held for my equivalents:** R1, R1b and R1c each withdraw one piece and each goes red, as does R4. I could not see the maker's exact R2 and R3 edits |
| The two things not built | **Both disclosed accurately:** export.py:120 and send.py:227-229 carry no marker, and R5 shows the fixture belief is the only thing withholding NADIA's email |

## BLOCKING findings
None.

## Advisory
- **A1: the export does not disclose the fake** (§4a). A sealed `wire`+`channel` field on the `delivery.state_changed` moves out of `sending` is owed before N4 or any AC-1 claim that rests on an export.
- **A2: no member door for email opt-out before a first email** (§4b). Put it beside `/webhooks/sms/inbound`, writing through `record_endpoint_suppression`. Whether a STOP should cross channels is his to rule.
- **A3: the schema does not stop an email accept landing at `gateway_accepted`.**
  - The edge `('sending','gateway_accepted')` is the same for both channels (0089:142-143), and the database accepted that move on email rows in R4.
  - "An ESP accept is `dispatched`" is held only by `_ACCEPT_STATE` (send.py:147) and the witnesses.
  - A per-channel leg in `delivery_moves_are_lawful()` belongs to N7 (AC-3's pair matrix), not to N2. This is not part of this diff.
- **A4: the boot line is a fixed string.**
  - worker.py:1725-1726 prints a literal, and the test pins that literal.
  - It is true only while `main()` passes no wire. The unit that wires the first provider must derive the line from the seams it actually passes, or it will print "no provider" over a live wire with every test green.
  - The same unit should decide how an SMS-only beat records that email is off. Today only the boot line says so (worker.py:113-116).
- **A5: the witness infers the hold rather than pinning its length.**
  - It infers the slate-G hold from `mail.sent == []` (test_living_loop.py:895). Adding `deferred_until > now() + interval '14 minutes'` before the pull would pin the length; R7 shows the value is 900 seconds.
  - Sealed events carry no time. An export produced through this clock pull therefore shows a sealed 15-minute plan without any way to show whether it was honoured. That is fine for a witness, but N4's demonstration export should not be minted through an unsealed clock pull.

## Could not verify
- The maker's exact R1–R4 edits. I drove equivalents (R1, R1b, R1c, R4) plus R5–R7.
- CI (the oracle and the checker) on this tip. Not run, per the walls.
- The sealed lane's per-channel AC-3 conditions. Not opened, per the walls.
- Any real provider's behaviour. None exists.
- The CI interpreter. I ran locally on 3.14.3 only.

SAFE
