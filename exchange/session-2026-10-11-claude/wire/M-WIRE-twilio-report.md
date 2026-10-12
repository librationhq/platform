*Saved verbatim by the orchestrating hand from worker 4979's SubagentHandback message (M-WIRE, the Twilio adapter on test credentials and magic numbers, rulings 251/254/256; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:28 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4979: wire unit (rulings 251/254/256). Built on `a2eed0dfb`. Local only, no push. Branch `claude/wire-twilio-4979`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/wire-twilio-4979`. The tree is clean, and container `spine-intake-test-pg-4979` is removed (count 0).

**Commits:** `7f1259982` adds the witnesses, red against the base product. `97013d074` adds the product. `f96ea15d1` adds the register entry. `8865b5466` cures two docstrings for the person-data scan.

**Files changed (numstat / sha256-16 / lines):**
- ARCHITECTURE_MAP.md: 18/8, 233d3f69cdb35a9f, 1628
- exchange/CHECKER_CHANGES.md: 13/0, 0061a806c5cc4f82, 738
- api/app.py: 20/8, 28bcd905b401284e, 1682
- api/console_api.py: 19/3, 58c78f2a4265c62a, 3659
- notify/send.py: 9/8, 28d612f0c69aa10a, 1776
- notify/sms.py: 324/10, cb3b5a4c7006fa47, 364
- tests/test_health_seam.py: 21/3, 0c4b34374d4f1abf, 942
- tests/test_twilio_wire.py (new): 690/0, d0b7497e3fa7bdb5, 690
- worker.py: 4/3, bf8728d97da5258b, 2468

**Env names (for the activation sheet):** `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_FROM_NUMBER`. No value is ever logged.

**What I built:**
- **TwilioSender** posts to Twilio's Messages API using the standard library only.
- **DryRunSender** is what `sms_sender_from_env` returns while any of the three names is unset. It sends nothing; the row lands `failed`, sealed `wire: "dry_run"`, with a character count and never the body (the body carries the capability link).
- **TwilioInbound** is an ASGI guard that `app.py` installs in front of `POST /webhooks/sms/inbound`.
- **Health line:** the operator console health now has `sms_wire: twilio|unconfigured`, read through the one predicate `wire_configured()`. I did not add it to `/healthz`, which is byte-pinned "up" only by his ruling. I named it `sms_wire` rather than `wire` because archmap lists any class with a `wire` attribute as a seam, and email has its own wire.

**Seam shape: the reply goes back as TwiML on the webhook's own 200, not through the send API.** J1's constant, verbatim: "The outbound seam sends the reply of every answer that carries one, 2xx or 503: a 503 whose reply does not reach the wire drops the standing 911 line, so the wire gate's acceptance must check that the adapter sends it. The provider must receive a 2xx that carries the reply, or the reply goes out through the provider's send API; this route's status is for the seam, never for the provider."
- Any answer whose JSON carries `reply` (200, or J1's 503) becomes `200 <Response><Message>…`.
- An answer with no reply (the fixed 400) passes through, so it shows in Twilio's console.
- Why TwiML: no outbound call inside an inbound request, no second use of the credential, and the reply can only reach the sender Twilio just vouched for.
- `sms_inbound` itself is untouched. The integration still owes J1's constant, and app.py:746–747 ("there is no provider adapter yet") is left stale to avoid J1's hunk.
- `git merge-tree` against `89e6a236d`: app.py merges cleanly. Conflicts are only in the generated map (regenerate it) and the register tail (order 32 then 33).

**Magic-number map (by suffix; the fake follows Twilio's test-credentials page, cited from memory, not fetched):**
- To 0001/0002/0003/0004/0009 give errors 21211/21612/21408/21610/21614. Each becomes `SendRefused`, recorded as `failed` with the detail "twilio refused: HTTP 400, error N".
- From 0001/0007/0008, or any other From, gives 21212/21606/21611/21606, recorded as `failed`.
- From 0006 to any other number gives a 201 with a sid, recorded as `gateway_accepted`.
- A 401 (20003) is `failed`.
- A 5xx, a 201 without a sid, or a death or stall after the request left is `outcome_ambiguous`.
- A request that never completed (connection refused or DNS failure, a URLError) is `failed`.
- 21610 records no suppression: the adapter never decides consent.

**Runs (verbatim):**
- At `7f1259982`: test_twilio_wire `Ran 19 tests` / `FAILED (errors=25)` (each an AttributeError for a missing symbol); test_health_seam `Ran 32 tests` / `FAILED (failures=1, errors=1)`.
- At `97013d074`: test_twilio_wire `Ran 19 tests in 21.161s` / `OK`; test_health_seam `Ran 32 tests in 17.170s` / `OK`.
- At `f96ea15d1`, each `OK`: sms_inbound 13, api 23, deflection_channel 12, overlay_release 11, send_worker 20, cascade_wire 11, delivery_receipt_matrix 16, sms_help 4, full_loop_rehearsal 1, governed_handoff_races 57, living_loop 20, tenancy_guard 11, journey_3_recipient_guided 1, suite_integrity 6, journey_4_maintainer_recovers 1, pii 18, health_seam 32, twilio_wire 19.
- **At `f96ea15d1`, test_fictional_register: `FAILED (failures=1)`.** It named `test_twilio_wire.py`: two docstrings spelled the magic prefix in a phone's shape. My earlier "0 hits" check was a diff that excluded the then-untracked file.
- At `8865b5466`: fictional_register 13 `OK`, pii 18 `OK`, twilio_wire 19 `OK`, suite_integrity 6 `OK`. `archmap --check`: "byte-equal to regeneration".

**Sabotages:** 23, each one hunk, restored by sha, and each reddened its witness.
- S01 unsorted params: 5 FAIL, "403 != 200".
- S02 wrong signature admitted: "200 != 403".
- S03 absent signature admitted: "200 != 403".
- S04 the 403 echoes the signature: dict differs.
- S05 the refusal logs the request: the marker is found in the logs.
- S06 sandbox closed while unset: "403 != 200".
- S07 JSON passes with the token placed: "200 != 403".
- S08 Body dropped: STOP "400 != 200".
- S09 2xx reply not carried / S10 503 reply not carried: ParseError / "503 != 200".
- S11 no escaping: ParseError.
- S12 no-reply answer dressed as 200: "200 != 400".
- S13 4xx recorded ambiguous: errors=10, plus "(1, 0, 5) != (1, 5, 0)".
- S14 5xx recorded refused / S15 death after send recorded refused / S16 never-left recorded ambiguous: an ERROR on each mode.
- S17 URL logged at DEBUG: the SID is found.
- S18 body on the row: "'/n/' unexpectedly found".
- S19 dry run returns a sid: "SendRefused not raised".
- S20 partial credentials go live: "'twilio' != 'dry_run'".
- S21 guarded path drifts: 6 FAIL.
- S22 `_ACCEPT_STATE` set to carrier_delivered: an ERROR in the magic end-to-end test.
- H1 health line always "twilio": "'twilio' != 'unconfigured'".
- **No end-to-end set (E*) was run on any sabotage**, so the doctrine's S2 condition is not established.

**Base assertion changed (one):** test_health_seam's whole-set pin gains `'sms_wire'`. Assertion calls go 87 → 90, tests 31 → 32. No assertion was removed or skipped.

**Register entry:** "## 33 · 2026-10-11 — the operator health picture's whole-set pin gains `sms_wire`, and the Twilio wire's witnesses arrive (the wire unit; rulings 235, 251, 254 and 256; rulings 64 and 89)".

**Drafted checklist lines for the hand (WIRE_GATE_CHECKLIST.md is untouched):**
- *2a acceptance:* a witnessed run of `TwilioSender` against Twilio's real API with his **test** credentials. From is the documented valid magic number (suffix 0006). To is each documented magic number plus one 555-01xx number. Every outcome must equal `test_twilio_wire`'s table. No message is delivered to any phone: test credentials never deliver, and every number is magic or fiction. The worker's `main()` constructs no sender until Phase 2's activation act.
- *2b:* BUILT (`TwilioInbound`). Once `TWILIO_AUTH_TOKEN` is placed, only an exact-URL signed form post is admitted; an absent or wrong signature gets 403, nothing echoed, no row written. Unset leaves the sandbox open and health reads `sms_wire: unconfigured`. Still owed: a Twilio-originated signed request, which needs a real number and the live token (Phase 2), because test credentials receive no webhooks.

**Not done, and why:**
- **No SMS delivery-receipt route.** Checklist line 132 is SES/SNS (2c), and no Twilio StatusCallback route exists, so SMS rows never reach `carrier_delivered`.
- **Worker not wired.** Fork under ruling 236. First recommendation: leave it unwired, so placing live credentials cannot by itself deliver; journey 4 also pins the boot line. Second: wire the dry run as the worker's default.
- **Magic numbers composed at run time** to stay inside the person-data guard. Fork. First recommendation: keep composing. Second: admit the 8 numbers by name as a checker change.
- **Signature algorithm:** checked in scratch against two published known-answer vectors (Twilio's docs and twilio-python); both matched. They are not carried in the tree because they contain real-shaped numbers.
- **STOP reply not established:** Twilio's own opt-out handling may block our STOP reply (21610), dropping its 911 line.
- **Disclosure:** under sabotage S20, the test resolved api.twilio.com once over DNS. The suite's guard refused the connection. That test now stubs the HTTP opener.
- Behind a TLS-terminating proxy, uvicorn needs `--proxy-headers` or every signature check refuses 403.
- I ran four modules outside the brief's list (health_seam, journey_4, fictional_register, pii) because my change touches what they read.

**Revert:** `git -C <repo> revert --no-edit 8865b5466 f96ea15d1 97013d074 7f1259982`

8865b546606fcd36b195f3c5f42aea8fb3121915
