*Saved verbatim by the orchestrating hand from worker 5010's structured hand-back through the Workflow runner (DOOR-WIRE-c, the ruling-64(b) vantage; run wf_ec4d8266-c4b, agent aad7453a9f4765913; the harness refuses sub-agent report writes); extracted from the run's journal by scratchpad/wfreport.py at 17:10 IST, 2026-10-11. Disclosure: the text below is the agent's own 'report' field; nothing added or removed. Served model per its transcript: claude-opus-5-5.*

# DOOR 5010: bypass vantage (ruling 64(b), third vantage) on the Twilio wire unit, `claude/wire-twilio-4979` at `8865b5466`

*Door 5010 (Opus 5.5), report-only. I built none of this unit. Clock (`date`, IST): began 16:30:09; final measurements at 17:06:50; scratch deleted at 17:07:26; report finished at 17:08:31, Sun 2026-10-11.*

**Measured opening.**
- **Subject HEAD:** `8865b546606fcd36b195f3c5f42aea8fb3121915` before and after (`git -C <worktree> rev-parse HEAD`), on branch `claude/wire-twilio-4979`.
- **Worktree porcelain:** `git status --porcelain | wc -l` read **0** before and **0** after.
- **Containers whose name carries 5010:** **0** at the end (`docker ps -a --format '{{.Names}}' | grep -c 5010`). I removed my own `spine-intake-test-pg-5010` with `docker rm -f -v`. No other worker's container was touched.
- **Docker:** `docker info` reported server 29.8.2 with MemTotal 16482107392 bytes and 10 CPUs.
- **Answer to the bypass question:** the unit removes no check, skips none and weakens none.
  - The one base assertion it changes is still an exact whole-set equality. It admits exactly one named field more.
  - Every new check I sabotaged went red, and so did the existing check whose expected set changed.
  - With the token placed, no path variant I drove reached the route unsigned.
  - With the credential env unset, partly set or set to fakes, no row can reach an accept rung without a provider answer.
  - The worker's `main()` builds no sender from env alone. I confirmed this by reading the code and by one drive.
- **Sabotage location:** every sabotage ran in a `git archive` export of `8865b5466` under my scratch directory, never in the worktree. The walled paths were excluded by pathspec, and a count of walled names in the archive listing was 0. The pristine sha256-16 of `notify/sms.py` (`cb3b5a4c7006fa47`), `notify/send.py` (`28d612f0c69aa10a`) and `api/console_api.py` (`58c78f2a4265c62a`) was restored and re-checked after each sabotage. All nine changed files' sha256-16 and line counts equal the maker's table.
- **Other doors:** I had no other door's refusal of this unit in front of me. Entry 33 says *"No door has read any of it."*

**My own slips, disclosed (procedure only; none changes a result):**
1. My first `test_health_seam` run was `cd <worktree> && <test command>`. That is a `cd` inside a chain, against the brief. The cwd was the worktree and the result stands. Every later run used a runner whose Python process changes directory itself (`os.chdir`), with no shell `cd`.
2. One read-only `grep` was prefixed `cd <scratch> 2>/dev/null;`. All its paths were absolute, but it is a second `cd` in a chain.
3. One shell call ran four modules in a loop: the S22 drive over `test_twilio_wire` and the three end-to-end modules. That is against "one module per shell call". Each module's exit status and summary printed separately, so none was hidden. Every later sabotage run was one module per call.
4. One truncated assertion line in my own terminal output printed part of a composed magic number. It appeared in no file and is not in this report.
5. `python3` on this machine is 3.14 (the starlette warning path showed `Library/Python/3.14`). CI installs 3.12, so this is **not the same oracle**.

## Mandate, item by item

**(1) Enumeration, `a2eed0dfb` → `8865b5466`.**

*Definition.* An "assertion call" is every `ast.Call` whose function is an attribute named `assert*` or `fail*`, found by `ast.walk` inside each `def test*` (sync or async, class-qualified), compared base against tip as an `ast.unparse` multiset. Calls inside any other function count separately as helpers. "Markers" are decorators containing `skip` or `expectedFailure`, plus calls to `skipTest`.

*Scope.* `git diff --name-only a2eed0dfb 8865b5466 -- packages/spine/tests evals tools scripts .github` printed exactly two paths: `packages/spine/tests/test_health_seam.py` and `packages/spine/tests/test_twilio_wire.py`. Nothing in `evals`, `tools`, `scripts` or `.github` moved.

*`test_health_seam.py`:*

| | tests | calls in tests | calls in helpers | markers |
|---|---|---|---|---|
| base | 31 | 87 | 2 | 0 |
| tip | 32 | 90 | 2 | 0 |

- Tests removed: none.
- Test added: `HealthSeam.test_the_WIRE_reads_UNCONFIGURED_until_the_token_is_PLACED`.
- Base minus tip: **1** call. Tip minus base: **4** calls (the new pin, plus three `assertEqual(self._health()['sms_wire'], …)`: unset, blank, placed). Helpers unchanged.
- One test changed: `test_the_honest_picture_CARRIES_the_four_facts_with_a_session`.

The pin before (base, `test_health_seam.py:303–307`):
```
        self.assertEqual(
            set(body),
            {"db_reachable", "last_beat_at", "last_beat_age_seconds",
             "provider_breaker_open", "spend_ceiling_reached",
             "spend_this_month_usd", "mind"})
```
The pin after (tip, `test_health_seam.py:304–308`):
```
        self.assertEqual(
            set(body),
            {"db_reachable", "last_beat_at", "last_beat_age_seconds",
             "provider_breaker_open", "spend_ceiling_reached",
             "spend_this_month_usd", "mind", "sms_wire"})
```
*Judgment: additive.* It is still exact set equality, so any unannounced field still turns it red. The admitted set grows by the one field the product adds on purpose (`console_api.py:563`, `sms_wire: Literal["twilio", "unconfigured"]`). The other changes are the docstring's "SEVEN" becoming "EIGHT" and the field's name. Nothing was removed, skipped or loosened to a subset check. Item (4) shows the changed pin bites when the field is removed.

*`test_twilio_wire.py` (new):* 19 tests, 60 assertion calls inside them, 4 more in the helper `TheWireOnTheRecord._refused`, 4 `TestCase` classes, 0 markers. Calls per test:
- `TheSenderAgainstTheFake`:
  - `test_each_MAGIC_TO_is_REFUSED_with_its_documented_code` 2
  - `test_each_MAGIC_FROM_is_REFUSED_with_its_documented_code` 2
  - `test_WRONG_credentials_are_REFUSED_and_say_so` 2
  - `test_the_VALID_magic_FROM_to_any_other_number_is_ACCEPTED` 2
  - `test_a_death_AFTER_the_bytes_left_is_AMBIGUOUS` 1
  - `test_a_request_that_NEVER_LEFT_is_REFUSED_not_ambiguous` 2
  - `test_PARTIAL_credentials_are_a_DRY_RUN_never_live` 5
- `TheReplyContract`:
  - `test_a_503_REPLY_reaches_the_provider_as_a_2xx_TwiML` 5
  - `test_a_2xx_REPLY_reaches_the_provider_as_TwiML` 2
  - `test_an_answer_with_NO_reply_passes_through_unchanged` 2
  - `test_the_GUARDED_path_IS_the_inbound_route` 2
- `NothingSecretInTheLogs`:
  - `test_no_CREDENTIAL_and_no_BODY_reaches_any_log_at_DEBUG` 3
- `TheWireOnTheRecord` (the database class):
  - `test_a_SIGNED_STOP_reaches_the_CONSENT_STORE_and_the_PROVIDER` 5
  - `test_a_SIGNED_report_is_RECORDED_and_its_reply_rides_back_as_TwiML` 3
  - `test_a_WRONG_signature_is_403_NOTHING_echoed_NOTHING_written` 3
  - `test_an_ABSENT_signature_is_403_and_the_JSON_shape_is_CLOSED_too` 2
  - `test_UNCONFIGURED_the_sandbox_JSON_path_still_answers` 3
  - `test_the_MAGIC_numbers_land_on_LAWFUL_rungs_and_never_above_accept` 9
  - `test_the_DRY_RUN_records_on_the_row_and_SENDS_NOTHING` 5

**(2) Sabotage on the send path, under the three end-to-end modules the maker lists as green.**

The maker gave labels, not hunks, so I wrote each hunk myself under the maker's label. "S08 Body dropped" has two readings. The maker's reported red (*"STOP '400 != 200'"*) fits only the inbound mapping. The brief calls it a send-path sabotage, which fits the outbound form. I drove both.
- **S08-in:** `sms.py` `TwilioInbound`, `(("from_number", "From"), ("body", "Body"))` → `(("from_number", "From"),)`.
- **S08-out:** `TwilioSender.send`, `{"To": endpoint, "From": self._from, "Body": body}` → without `"Body"`.
- **S13:** the final `raise SendRefused(f"twilio refused: …")` → `raise SendAmbiguous(…)`.
- **S22:** `send.py:154` `_ACCEPT_STATE = {"sms": "gateway_accepted", …}` → `"carrier_delivered"`.

| σ | `test_twilio_wire` (the witness) | `test_send_worker` | `test_delivery_receipt_matrix` | `test_cascade_wire` |
|---|---|---|---|---|
| S22 | `FAILED (errors=1)`: `test_the_MAGIC_numbers…` | `FAILED (errors=16)`, 16 of 20 tests | `FAILED (failures=2, errors=3)` | `FAILED (errors=8)`, 8 of 11 tests |
| S13 | `FAILED (failures=1, errors=10)`: MAGIC_TO ×5, MAGIC_FROM ×4, WRONG_credentials ×1, plus `(1, 0, 5) != (1, 5, 0)` | `Ran 20 tests` `OK` | `Ran 16 tests` `OK` | `Ran 11 tests` `OK` |
| S08-in | `FAILED (failures=3)`: 503 TwiML, signed STOP and signed report (`400 != 200`) | `OK` (20) | `OK` (16) | `OK` (11) |
| S08-out | `FAILED (failures=1, errors=1)`: `KeyError: 'Body'` in MAGIC; VALID_magic lists differ | `OK` (20) | `OK` (16) | `OK` (11) |

- Every S22 red, in all four modules, is the same database refusal: `psycopg.errors.RaiseException: delivery … may not move sending → carrier_delivered: the honest-state machine has no such edge — a record that walked it would be dressing one fact as another`.
- **What this means:**
  - For S22 the witness is **REDUNDANT** with all three end-to-end modules, because the record's own edge law refuses it.
  - For S13 and both S08 readings, the three end-to-end modules stay green **by construction**: none of them builds `TwilioSender` or passes through `TwilioInbound`. Their only use of `notify.sms` is importing the two exception types (`test_send_worker.py:58`). So against these three modules, the unit's witnesses are the only ones that refuse those sabotages.
  - The doctrine's S2 against the full **E\*** is still **not established**. I ran the three named modules, not E\*.
- My S13 and S22 reds match the maker's reported text. My S08-in red matches the maker's "STOP '400 != 200'".

**(3) Can the dry-run default bypass the send path?**

*Drive with no DB.* Before importing, I replaced `socket.socket.connect`, `socket.create_connection` and `urllib.request.urlopen` with a function that raises. Nothing raised it.

`sms_sender_from_env` by env shape:
- Env unset → `DryRunSender`, `wire=dry_run`; `send` raises `SendRefused("dry-run: not sent — 9 characters held …")`.
- Each of the six partial combinations (one name or two names set) → `DryRunSender`; `send` raises `SendRefused`.
- All three set to fictional values → `TwilioSender`, `wire=twilio`, repr `TwilioSender()`. I did not call `send`: its default base is the live provider host.
- All three set but the token whitespace-only → `DryRunSender`.

`DryRunSender.send` has no return path. `send.py:1028–1046` moves a row to `_ACCEPT_STATE[channel]` only when the seam *returns* a reference. `SendRefused` goes to `failed`, and `SendAmbiguous` goes to `outcome_ambiguous`. `TwilioSender.send` returns only a non-empty string `sid` from a 2xx answer, and raises otherwise. No SMS delivery-receipt route exists, so no SMS row reaches `carrier_delivered` in the running system, and S22 shows the database refuses `sending → carrier_delivered` outright. The witness `test_the_DRY_RUN_records_on_the_row_and_SENDS_NOTHING` was green in my worktree run: row `failed`, receipt `None`, seals `{"dry_run"}`.

*Worker, read.* `worker.py:2450–2463`: `main()` calls `run_forever(dsn, tenant_id=…, interval=…, once=…, understanding=…, window_at=…, sign=…, trusted_ca_pem=…)` and passes no `adapter`. I searched the product (outside tests) for `adapter=` handed a concrete seam. The only hits were `understand/provider.py:154,282`, the LLM adapters. Nothing in the product calls `sms_sender_from_env`.

*Worker, driven.* I called `worker.main(["--once"])` with all three `TWILIO_*` names set to fakes. The DB and signer seams were stubbed, `run_forever` was captured, and `sms.sms_sender_from_env` was patched to raise if called.
- Return code 0.
- `run_forever` received `['interval', 'once', 'sign', 'tenant_id', 'trusted_ca_pem', 'understanding', 'window_at']`: no `adapter` key and no `email_adapter` key.
- A spy on `TwilioSender.__init__` recorded `[]`.
- The factory was never called.
- The boot line read `worker: wires unconfigured — sms (no provider), email (no provider)`.

**Confirmed:** env alone cannot make the worker construct `TwilioSender`.

**(4) The health pin and the predicate.** Every run below is `test_*` in the export with exactly one sabotage applied.

- **HPX, `sms_wire` removed from `ConsoleHealth`** (the field line and both constructor kwargs; this is three hunks, because `extra="forbid"` at `console_api.py:440` turns a one-hunk field deletion into a 500 rather than a missing field). `test_health_seam` `FAILED (failures=1, errors=1)`:
  - ERROR `test_the_WIRE_reads_UNCONFIGURED_until_the_token_is_PLACED`, `KeyError: 'sms_wire'`.
  - FAIL `test_the_honest_picture_CARRIES_the_four_facts_with_a_session`, `AssertionError: Items in the second set but not the first:`.
  - This matches the red-first control text in entry 33.
- **H1T, `wire_configured()` → `return True`:**
  - `test_health_seam` `FAILED (failures=1)`: `'twilio' != 'unconfigured'` in `test_the_WIRE…`.
  - `test_twilio_wire` `FAILED (failures=1)`: `True is not false` in `test_UNCONFIGURED_the_sandbox_JSON_path_still_answers`.
  - The existing `test_sms_inbound` `FAILED (failures=31, errors=6)`, 12 of 13 distinct tests red with `403 != 400` and `403 != 200`. Its pristine control in the export ran `Ran 13 tests` `OK`.
- **H1F, `wire_configured()` → `return False`** (the guard's bypass):
  - `test_twilio_wire` `FAILED (failures=5, errors=1)`: the 2xx TwiML test (`ParseError`), the 503 TwiML test (`503 != 200`), signed STOP and signed report (`400 != 200`), wrong signature and absent signature (`400 != 403`).
  - `test_health_seam` `FAILED (failures=1)`: `'unconfigured' != 'twilio'`.
- **H1C (the maker's H1), the console line set to the constant `"twilio"`:** `test_health_seam` `FAILED (failures=1)`, `'twilio' != 'unconfigured'`.

*Path variants with the token placed.* The DB opener was patched to raise, and it was never reached:

| request | answer |
|---|---|
| `/webhooks/sms/inbound` | 403 |
| `/webhooks/sms/inbound/` (trailing slash) | 307 to the guarded path; the route did not run |
| `/webhooks/sms/%69nbound` | 403 |
| `…?x=1` | 403 |
| `root_path="/campus-root"` | 403 |
| case-changed path | 404 |
| `//webhooks/…` | 404 |
| GET, PUT, DELETE | 403 |

No variant reached the route unsigned. `TwilioInbound` is the only user middleware in `app.py` (`app.py:102–104`). No other route in the product serves the SMS webhook.

**(5) Entry 33's counts, by my definition.**
- Tests 31 → 32: **agrees**.
- Assertion calls 87 → 90: **agrees**.
- Markers 0 → 0: **agrees**.
- `test_twilio_wire` has 19 tests and 60 assertion calls, in four classes with one database class: **agrees**. The 4 calls in the helper `_refused` sit outside that definition, and the entry does not mention them.
- "(one changed, four added)" is true only as a multiset (1 removed, 4 added, one of the four being the changed pin's new form). Only **three** calls are new (A2).
- The split "twenty-two in `notify/sms.py` and `notify/send.py`, one in `api/console_api.py`" cannot be checked: no hunks are in evidence.

**(6) The five modules, once each, in the subject worktree** (brief's env; `PYTHONDONTWRITEBYTECODE=1`, `SPINE_TEST_WORKER=5010`, `python3 -P`):
- `test_health_seam`: `Ran 32 tests in 23.242s` / `OK`
- `test_twilio_wire`: `Ran 19 tests in 28.664s` / `OK`
- `test_send_worker`: `Ran 20 tests in 27.133s` / `OK`
- `test_delivery_receipt_matrix`: `Ran 16 tests in 68.587s` / `OK`
- `test_suite_integrity`: `Ran 6 tests in 42.585s` / `OK`

I read `test_twilio_wire` whole before running it. Its fake binds 127.0.0.1 only, and wherever a sender aimed at the live host could be reached (`test_PARTIAL…`, `test_the_DRY_RUN…`), the test patches `urllib.request.urlopen` to raise.

## BLOCKING

**None.**

## Advisory

- **A1. S2 is established only against three modules, and the S22 witness is redundant there.**
  - Under S13 and both S08 readings, the three end-to-end modules stay green because they never exercise the adapter or the inbound guard, so the unit's witnesses are the only refusal among the four modules.
  - Under S22, all three end-to-end modules go red through the record's edge law (0089), so that part of `test_the_MAGIC_numbers…` is REDUNDANT for that σ.
  - The test asserts more than S22, so this is no deletion case. S2 against the full E\* still waits on an E\* run.
- **A2. Entry 33's wording "(one changed, four added)" can be read as 87 + 4 = 91.**
  - A reading that cannot be misread: "one removed and four added, as an `ast.unparse` multiset; one of the four is the changed pin's new form, and three are new".
  - The entry's own definition excludes the 4 helper assertion calls in `_refused`. Saying so would close the count.
- **A3. The magic numbers stay out of the person-data guard's sight by being composed at run time.**
  - The unit changes no guard. The values are Twilio's documented test numbers, not person data.
  - Precedent: a number composed at run time is invisible to a source-shape scan. That is a limit of the guard, and the fork should be settled before the pattern recurs with something that is person-data.
  - Failure output prints the whole composed number. That is run output, not tree content.
  - The maker's fork, verbatim: "**Magic numbers composed at run time** to stay inside the person-data guard. Fork. First recommendation: keep composing. Second: admit the 8 numbers by name as a checker change."
- **A4. Some text has gone stale.**
  - `app.py:758–759` at the tip (the maker cites base numbering, 746–747) still says "there is no provider adapter yet (`notify/sms.py`: the real Twilio adapter lands at the wire gate)". The maker disclosed this one.
  - `worker.py:2450–2453` says "no provider exists for either seam", and the boot line says `sms (no provider)`. An adapter now exists in the tree, unconstructed.
  - Wording only.
- **A5. `sms_wire: twilio` reads the token alone (`wire_configured`), while a live sender needs all three names.**
  - So health can say `twilio` while every send would be a dry run.
  - The field's comment says "**It says nothing about delivery**" (`console_api.py:559–561`). To an operator, the word `twilio` may still read as "the wire is live". Wording.
- **A6. Twilio's signature carries no timestamp, so a captured signed request (a STOP or START) can be replayed against the guard.**
  - Nothing de-duplicates on `MessageSid`.
  - This is inherent to Twilio's scheme, and the guard strictly narrows the surface against the base, which had none. Worth naming before the Phase 2 activation.
- **A7. If the worker fork's second option is taken, every delivery driven while unconfigured lands terminal `failed` (`send.py:1028–1032`) and is never re-sent.**
  - I did not trace what reads a failed SMS row (for example the email cascade).
  - Today nothing in the running system constructs `DryRunSender`, so behaviour is unchanged now.
  - The maker's fork, verbatim: "**Worker not wired.** Fork under ruling 236. First recommendation: leave it unwired, so placing live credentials cannot by itself deliver; journey 4 also pins the boot line. Second: wire the dry run as the worker's default."
- **A8. J1's 503 is covered by reading, not yet by a drive.**
  - On `claude/j1-intake-doors-4943`, `SMS_REPLY_CONTRACT` (`app.py:349–355`) equals the maker's quotation word for word. J1's 503 body model `SmsUnrecorded` carries `reply: str` (`app.py:358–360`), and `_reply_of` reads exactly that key. So the two shapes agree by reading.
  - `TheReplyContract` drives a stand-in route because J1 is not on `main`. The integration owes one witness of J1's real 503 through `TwilioInbound`.
  - The maker's hedge, verbatim: "**STOP reply not established:** Twilio's own opt-out handling may block our STOP reply (21610), dropping its 911 line."
- **A9. The brief's checklist path is wrong.**
  - `exchange/WIRE_GATE_CHECKLIST.md` does not exist. The checklist is `WIRE_GATE_CHECKLIST.md` at the repository root, and the unit leaves it unchanged (`git diff --quiet a2eed0dfb 8865b5466 -- WIRE_GATE_CHECKLIST.md`, exit 0).
  - Its 2a "MY MOVE" asks for a fake "that stalls, refuses, and dies mid-call". `FakeTwilio`'s `stall`/`die`/`500`/`nosid` modes plus a port nobody listens on cover all three.

## Could not verify

- **How faithful the fake is to Twilio.** The maker's hedge, verbatim: "the fake follows Twilio's test-credentials page, cited from memory, not fetched". The brief forbids any network call to the provider, so I fetched nothing. Every magic-number outcome is witnessed against that remembered table, not against Twilio.
- **The signature algorithm against a real Twilio-signed request.**
  - The product's `twilio_signature` and the test's `_sign` were written by the same maker. They agree with each other: they are equivalent for unique field names.
  - They also agree with the algorithm as I know it (URL, then fields sorted by name, HMAC-SHA1, base64), but I did not fetch Twilio's document.
  - The maker's known-answer check "in scratch" is not in the tree. In the maker's words, a Twilio-originated signed request "needs a real number and the live token (Phase 2)".
- **The maker's red-first runs at `7f1259982`.** I did not re-run them. My HPX run reproduces the health control's failure text.
- **The 23-sabotage list and its split.** No hunks are in evidence. I re-derived only S08 (two readings), S13, S22, H1 (three variants) and the health pin.
- **Modules outside my list.** I did not run them pristine: `test_fictional_register`, `test_pii`, `test_journey_4_maintainer_recovers`, `test_cascade_wire` in the worktree, `tools/archmap.py --check`, and the rest of the suite. I ran `test_cascade_wire` only in the export under sabotages that cannot reach its paths (green each time), and `test_sms_inbound` once pristine and once under H1T, in the export.
- **Interpreter.** Every run here used Python 3.14. CI uses 3.12. Not the same oracle.

SAFE