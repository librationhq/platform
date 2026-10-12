*Saved verbatim by the orchestrating hand from worker 5009's structured hand-back through the Workflow runner (DOOR-WIRE-b, the security vantage over the Twilio wire; run wf_ec4d8266-c4b, agent addb2192d1975b003; the harness refuses sub-agent report writes); extracted from the run's journal by scratchpad/wfreport.py at 16:54 IST, 2026-10-11. Disclosure: the text below is the agent's own 'report' field; nothing added or removed. Served model per its transcript: claude-opus-5-5.*

# DOOR 5009: security vantage on `claude/wire-twilio-4979` at `8865b5466` (short report)

Door 5009, report-only. I built none of this unit. The clock read 16:50:02 IST on 2026-10-11.

**My first, detailed report was stopped by a safety classifier before it was delivered, and I am not reproducing it.** What follows is a short account. The detailed reproduction is not in this file; any further detail has to come from a re-run that the orchestrator dispatches and reviews.

**Housekeeping, measured:**
- HEAD was `8865b5466` at the start and at the end, so it did not move.
- The worktree's porcelain line count was 0 before and 0 after.
- No container whose name carries 5009 is left: the count is 0 at the end. My own test container was removed.
- The scratch directory `/private/tmp/claude-501/5009/` has been deleted.

**Checks that passed:**
- **Maker's file table:** for all nine changed files, the sha256-16 values, line counts and numstat match the maker's table.
- **J1's constant:** the maker's quotation of J1's `SMS_REPLY_CONTRACT` is byte-equal to the constant in the J1 worktree.
- **Test runs:** `test_twilio_wire` ran 19 tests and passed. `test_sms_inbound` ran 13 tests and passed.
- **Sabotages S05 and S17:** I re-drove both in an export outside the worktree, and each one turned its witness red.
- **Credentials:** the signature comparison is constant-time. No log line, exception message or 403 body I drove carried a credential.
- **TLS:** the outbound request uses the standard library's default certificate-verifying context.
- **Nothing in the running system sends:** the worker builds no SMS sender.

## BLOCKING

### B1 · The inbound signature guard can be bypassed

**B1. A path-handling mismatch lets unsigned requests through once the token is placed.** With `TWILIO_AUTH_TOKEN` placed, there is a path variant that the web framework's router sends to `sms_inbound`, but that the guard's suffix test in `packages/spine/notify/sms.py:297` does not recognise. Requests on that variant reach the route with no signature at all.

I drove it three ways, all on 127.0.0.1 only: in process, through a real uvicorn server, and end to end on a real database. In the database run, unsigned requests changed a fictional member's consent and filed a report. During the same run the operator health line read `sms_wire: twilio`.

This reopens the spoofed STOP and START surface that checklist item 2b exists to close. No current test witnesses it: both test modules above are green on this code. The cure, and a witness that fails before it and passes after, are the orchestrator's to dispatch.

## Advisory

- **A1. Replay.** Nothing stops a captured, validly signed request from being processed a second time. The guard drops Twilio's message identifier before the route sees it. This should be closed, or named as a residual in 2b, before any live token is placed.
- **A2. Further hardening on the inbound guard.** Each of these needs its own decision:
  - The guard signs whatever URL the request says it was sent to, rather than a URL configured on our side.
  - Repeated parameter names are accepted.
  - The request body is read with no size cap before the signature is checked.
- **A3. Outbound redirects.** The sender's standard-library client follows redirects and carries the Basic credential to the new address. An opener that refuses redirects would remove this.
- **A4. Wording.**
  - The activation sheet still shows placeholder env names. It also never says that, while the token is unset, the webhook is open and health reads `unconfigured`.
  - The maker's proxy note names `--proxy-headers`. In uvicorn 0.52.0 that is already on by default; the setting that matters is `FORWARDED_ALLOW_IPS`.
  - The maker's drafted 2b line is not true until B1 is cured.

## Could not verify

- **Twilio's real behaviour:** the magic-number outcomes, whether test credentials deliver, how its opt-out handling treats our STOP reply, and the published known-answer signature vectors. All of these need network access, which this brief forbids.
- **J1 merged with the wire:** I read both branches but did not run them merged.
- **The remaining sabotages:** I re-drove only S05 and S17 of the maker's 23. The maker's own caveat, quoted exactly: "**No end-to-end set (E*) was run on any sabotage**, so the doctrine's S2 condition is not established."
- **The detail behind B1 and A1–A4:** it is held back from this short report, as explained at the top.

**Process notes:**
- One read-only `git grep` was run after a `cd` in the same command chain.
- One pipe hid a drive script's exit status. That script hung, and I stopped it by its own PID.
- `test_twilio_wire` ran from my session directory rather than the subject worktree; I confirmed its modules loaded from the subject worktree.
- The brief gives the checklist as `exchange/WIRE_GATE_CHECKLIST.md`, but the file is at the repository root.

REFUSED