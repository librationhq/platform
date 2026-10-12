*Saved verbatim by the orchestrating hand from worker 5008's structured hand-back through the Workflow runner (DOOR-WIRE-a, the ordinary door; run wf_ec4d8266-c4b, agent aa33e0da43512dcd7; the harness refuses sub-agent report writes); extracted from the run's journal by scratchpad/wfreport.py at 17:10 IST, 2026-10-11. Disclosure: the text below is the agent's own 'report' field; nothing added or removed. Served model per its transcript: claude-opus-5-5.*

# DOOR 5008: ordinary door on `claude/wire-twilio-4979` at `8865b5466`

Door 5008 (worker id 5008), report-only. I built none of this unit. I started at 16:30:05 IST and finished at 17:04:59 IST on 2026-10-11, both times read with `date`.

## Opening: what I measured

- **HEAD:** `git rev-parse HEAD` gave `8865b546606fcd36b195f3c5f42aea8fb3121915` at the start, and `git rev-parse --short=9 HEAD` gave `8865b5466` at the end. It did not move.
- **Worktree porcelain line count:** 0 before and 0 after (`git -C <worktree> status --porcelain | wc -l`).
- **Commits over `a2eed0dfb`:** 4, from `git log --oneline a2eed0dfb..HEAD`: `7f1259982`, `97013d074`, `f96ea15d1`, `8865b5466`.
- **The diff:** `git diff --numstat a2eed0dfb..8865b5466` shows 9 files, 1,118 lines inserted and 43 deleted. Every per-file pair matches the maker's table. At the tip, all nine sha256-16 values (`git show 8865b5466:<f> | shasum -a 256 | cut -c1-16`) and all nine line counts (`wc -l`) also match the maker's table.
- **Docker:** I counted containers whose name carries 5008 with `docker ps -a --format '{{.Names}}' | grep -c 5008`. The count was 0 at the start and 0 at the end.
  - My test runs and drives created only `spine-intake-test-pg-5008`. I removed it twice with `docker rm -f -v`, at 16:59 and at 17:03.
  - I touched no other worker's container.
  - No stray uvicorn is left: a `ps` filtered on `uvicorn packages.spine.api.app` counted 0 processes.
- **Scratch:** I created `/private/tmp/claude-501/5008/` at 16:35 and deleted it at 17:03; `ls -d` now reports "No such file or directory".
- **Network:**
  - No request left 127.0.0.1. Every drive imported `packages.spine.tests` first, which arms that package's socket-connect tripwire (`packages/spine/tests/__init__.py`).
  - Every sender I drove pointed at the tests' local `FakeTwilio`.
  - The one `TwilioSender` built with the default `https://api.twilio.com` base was the factory check, and it never called `send`.
  - I made no WebFetch and no provider call.
- **Git writes outside the worktree, disclosed:** besides read-only commands, I made one `git clone --shared --bare` into my scratch directory and ran `git merge-tree --write-tree` inside that clone. Objects went only into the scratch clone, which is now deleted.
- **Walls:**
  - I opened no walled path.
  - Each `git archive` export excluded `sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`. `ls` confirmed the three walled directories were absent from the export.
  - `test_fictional_register` walks the tracked tree on its own. I printed only its tail.
- **Disclosure: the brief's checklist path is wrong.** `exchange/WIRE_GATE_CHECKLIST.md` does not exist. The file is `WIRE_GATE_CHECKLIST.md` at the repository root. Its sha256 `6d6613bb…d3419` is the same in the phase-1 worktree, in the subject worktree and in `a2eed0dfb`.
- **Disclosure: B1 is not an independent discovery.** I read door 5009's report (DOOR-WIRE-b) at 17:01, after my own drives were done. Before that I had probed eight path variants and none reached the route (item 4 below). I found the variant in B1 only after reading 5009's withheld-detail claim. B1 is therefore my reproduction of 5009's class of finding, prompted by it. I cannot say whether my variant is the same as 5009's, because 5009 withheld its detail.

## The mandate, item by item

### (1) The whole diff `a2eed0dfb..8865b5466`

I read every hunk of the nine files.

- **Product changes:**
  - `notify/sms.py` gains these symbols: `wire_configured`, `twilio_signature`, `TwilioSender`, `DryRunSender`, `sms_sender_from_env`, `TwilioInbound`, and the constants (env names, `TWILIO_API`, `INBOUND_PATH`, `REFUSED_UNSIGNED`).
  - `api/app.py` installs `TwilioInbound` with `app.add_middleware` at lines 98–104 and rewrites two docstrings.
  - `api/console_api.py` adds `sms_wire` to `ConsoleHealth` and sets it at line 604 in both return paths.
- **Docstring-only changes:** `notify/send.py` and `worker.py`.
- **Tests:** the new `test_twilio_wire.py`, and two changes to `test_health_seam.py`.
- **Records:** register entry 33, and the regenerated `ARCHITECTURE_MAP.md`.
- **Nothing in the running system constructs a sender:** `git grep` for `sms_sender_from_env|TwilioSender|DryRunSender` outside tests and the map finds no product caller. `worker.py`'s `main()` still passes no SMS seam to `run_forever`.

### (2) The `TwilioSender` adapter

**From the bytes:**
- The URL is `f"{api_base}/2010-04-01/Accounts/{account_sid}/Messages.json"` (sms.py:150), with `api_base` defaulting to `https://api.twilio.com` (:76).
- The header is `Authorization: Basic base64(sid:token)` (:152).
- The body is a form-encoded POST of `To`/`From`/`Body` with `Content-Type: application/x-www-form-urlencoded` (:167).
- The timeout defaults to 10 s.
- Twilio's `status` word is never read. Only the HTTP status, `sid` and the integer `code` are read.

**Driven:** I spied on the opener and the fake answered.
- Method `POST`; the URL equals the expected path (True); the Authorization header equals `Basic` + b64(sid:token) (True); the content type is `application/x-www-form-urlencoded`; the form keys are `['Body', 'From', 'To']`.
- `repr` prints `TwilioSender()`.

**From memory (not fetched, because the brief forbids the network):**
- Twilio's Messages create call is `POST /2010-04-01/Accounts/{AccountSid}/Messages.json`, with HTTP Basic auth (AccountSid:AuthToken) and form fields `To`, `From` (or a messaging service) and `Body`.
- Success is a 201 whose JSON carries an `SM…` `sid`. Errors are JSON `{code, message, more_info, status}`: HTTP 400 for validation codes, and 401 with code 20003 for bad credentials.
- The test-credential magic numbers, by suffix:
  - From 0006 passes validation; From 0001 gives 21212, 0007 gives 21606, 0008 gives 21611, and any other From gives 21606.
  - To 0001 gives 21211, 0002 gives 21612, 0003 gives 21408, 0004 gives 21610, 0009 gives 21614, and any other To is validated normally.
- My memory agrees with the maker's table on all eleven magic-number rows (five From rows and six To rows, each set counting its "any other" row) and on the 401 row. The maker discloses that its table is "cited from memory, not fetched". Two memories agreeing is not a fetch.

**The outcome map, driven through the tests' `FakeTwilio` on 127.0.0.1.** First at unit level, by calling `send` directly:

| Class | Exception and detail, verbatim |
|---|---|
| To 0001 / 0002 / 0003 / 0004 / 0009 | `SendRefused` `twilio refused: HTTP 400, error 21211` / `21612` / `21408` / `21610` / `21614` |
| From 0001 / 0007 / 0008 / other (fiction 555-0198) | `SendRefused` `… error 21212` / `21606` / `21611` / `21606` |
| From 0006 to fiction 555-0170 | returned the fake's `SM…` sid |
| wrong token | `SendRefused` `twilio refused: HTTP 401, error 20003` |
| 500 | `SendAmbiguous` `twilio answered HTTP 500 — whether it accepted the message is unknown` |
| 201 without sid | `SendAmbiguous` `twilio answered HTTP 201 with no message sid — it may have accepted, and no receipt could match it` |
| death after send (`die`) | `SendAmbiguous` `twilio: the connection died after the request left (RemoteDisconnected) — accepted or not is unknown` |
| stall (timeout 0.3 s) | `SendAmbiguous` `… (TimeoutError) — accepted or not is unknown` |
| never left (closed port) | `SendRefused` `twilio: the request never completed (ConnectionRefusedError) — nothing was accepted` |

Then on a real database, through `run_send`, with one authorized notice per class and one recipient each:
- **Accept:** the row is `gateway_accepted`, the detail is `None`, and the receipt is the fake's sid.
- **The magic-number refusal (To 0004), From 0001 and 401:** each row is `failed`, with the detail above.
- **500, no sid, die and stall:** each row is `outcome_ambiguous`, with the detail above.
- **Never left:** the row is `failed` with the `never completed` detail.
- **Seals:** every one is `queued→sending` followed by one of `sending→gateway_accepted`, `sending→failed` or `sending→outcome_ambiguous`, sealed `wire: "twilio"`.

**21610 records no suppression:**
- By reading: `sms.py` imports no database driver and `send()` takes no connection, so the adapter cannot write consent.
- By drive: before and after the 21610 send, the pair (rows in `spine.channel_suppressions`, `member_contacts` rows with `opted_out`) was `(0, 0)` both times.

**The signature algorithm, an extra check:** `twilio_signature` matched both published signature vectors I recall from memory (twilio-python's unit test and Twilio's webhook-security page), each with its own parameter set. The numbers in them were composed at run time and never printed.

### (3) `DryRunSender`

- **The factory:** `sms_sender_from_env` returns `DryRunSender` (wire `dry_run`) in all ten partial cases I tried: each of the three names set to `''`, set to `'   '` or absent (nine cases), plus `{}`. With all three placed it returns `TwilioSender`.
- **On a real database, with the token unset, through `run_send`:**
  - The row is `failed` with receipt `None`. The detail is `'dry-run: not sent — 314 characters held because the twilio wire is unconfigured (TWILIO_AUTH_TOKEN unset)'`.
  - The body the seam received was 314 characters, which equals the count.
  - The seals are `queued→sending` and `sending→failed`, sealed `wire: "dry_run"`.
- **The body never lands:** I grepped three places for the whole body, for its `/n/<token>` link and for the bare `/n/`. All three counts were 0 in each place:
  - the delivery row (`row_to_json`);
  - every staged event of the card (five literals);
  - a root-logger DEBUG capture.
- **It sends nothing:** I patched `urllib.request.urlopen` and `http.client.HTTPConnection.request` to raise; neither fired, and the fake received 0 requests.
- **Its one log line:** `sms dry-run: delivery <uuid> not sent, 314 characters held`.

### (4) The TwiML reply

These drives went through the real app (`api.app`) with the token placed.
- **The 200:** a signed report answers `200 application/xml` with one `<Message>`: `'Your report was received. If this is an emergency, call 911 or campus safety now.'`. A signed INFO answers 200 TwiML carrying the help reply.
- **The 400 passes through:**
  - A signed form with no `Body` answers `400 application/json {"detail":"Invalid inbound message."}`.
  - A signed `Body` carrying a NUL answers the same 400.
- **Refusals:** an unsigned request answers 403 with `{"detail": "This request does not carry the provider's signature."}`.
- **Token unset:** the sandbox JSON INFO answers 200 `application/json`.

**J1's 503:**
- *Stub:* `TwilioInbound` around a stub that answers 503 `{"reply": …}` gives 200 TwiML carrying the reply.
- *Real route, composed:* I built a scratch tree from `merge-tree --write-tree 8865b5466 c4f105b96` (J1's current tip). `app.py` auto-merged; the conflicts are only in `ARCHITECTURE_MAP.md` and `exchange/CHECKER_CHANGES.md`. I stopped the database (`docker stop` of my own container) and drove J1's real route:
  - A signed report answers 200 TwiML. Its reply equals J1's `SMS_UNRECORDED_REPLY` (True) and leads with `SMS_EMERGENCY_REDIRECT` (True).
  - A signed STOP answers 200 TwiML equal to `SMS_STOP_UNRECORDED` (True).
  - With the token unset, the JSON path answers J1's own `503 application/json`.

**Edge drives through the stub:**
- 400 with no reply passes through unchanged.
- 500 with a string reply is converted to 200 TwiML (any status that carries a string reply is converted).
- `{"reply": 7}` (not a string) passes through as JSON.

**Escaping (S11):** I drove a reply containing `& < > " ' ]]> <![CDATA[x]]> </Message><Redirect>…</Redirect> é ✓`. The answer parses; `<Response>` has exactly one child, `Message`; and the text round-trips exactly (`xml.sax.saxutils.escape`, sms.py:364).

**J1's words are carried:**
- The maker's report quotes J1's constant word for word. It is byte-equal to `SMS_REPLY_CONTRACT` at J1 `app.py:349-355`.
- `TwilioInbound`'s docstring carries the first part of J1's contract verbatim: "the provider must receive a 2xx that carries the reply".

**The one divergence:** the reply travels as TwiML on the webhook's own 200 rather than through the send API. J1's contract admits it: "The provider must receive a 2xx that carries the reply, or the reply goes out through the provider's send API". TwiML on a 200 is the first of those two options.

**What remains owed for J1:**
- Witnessed in a merged tree, not a landed one: the "acceptance must check that the adapter sends it" is witnessed in the tree only against a stub, because J1 is not on this base. My composed drive is a scratch trial merge, not a landing.
- Not exercised: that Twilio delivers a TwiML `<Message>` is Twilio's documented behaviour as I remember it. It has never been exercised.

**Path probes made before I read 5009's report:**
- I tried eight variants against the guard with the token placed and an unsigned JSON STOP.
  - `/webhooks/sms/inbound/` and `…%2F` answered 307 to the guarded path.
  - `?x=1`, `/.` and `%69nbound` answered 403.
  - `//…`, a doubled slash and an upper-case path answered 404.
- The rows (contacts, reports, suppressions) went from `(1, 0, 0)` to `(1, 0, 0)`.
- I missed the variant in B1.

### (5) Health

- **`sms_wire`:** `console_api.py:604` sets it to `"twilio" if wire_configured() else "unconfigured"`. `wire_configured()` (sms.py:102–105) reads only `TWILIO_AUTH_TOKEN`, with whitespace stripped. `test_health_seam`'s new test drives three states: unset, blank and placed.
- **`/healthz` is untouched:**
  - Driven with the token placed and with it unset, it answered `200 b'{"status":"up"}'` both times. The bodies are byte-equal (True) and the headers are equal (True).
  - `app.py`'s three hunks are at about lines 98–104, 169–175 and 283–293, none in the healthz route.
  - `test_health_seam`'s byte pin is green.

### (6) Register entry 33, line by line

- **Heading:** it matches the maker's quotation.
- **Italic paragraph:**
  - The provisional numbering after J1's 32 is accurate: `89e6a236d` is "Register entry 32 (provisional)" and an ancestor of J1's tip `c4f105b96`.
  - It names commits #1 to #3 correctly.
  - It does not name #4 `8865b5466`, which came afterwards and edited docstrings of the checker file `test_twilio_wire.py`.
  - "No door has read any of it" was true when written and is stale now (doors 5009 and 5008).
- **"What changed (the checker)":** this is measured by door 4951's definition: every call to an attribute named `assert*`/`fail*` inside each `def test*`, compared base against tip as an `ast.unparse` multiset.
  - `test_health_seam`: tests 31 → 32; assertion calls 87 → 90; skip/xfail markers 0 → 0.
  - The multiset change is 1 removed and 4 added. The four added are the replaced pin plus three new calls, one of which appears twice.
  - The base assertion entry 33 quotes matches the bytes. Verbatim from the source, at `a2eed0dfb` `test_health_seam.py:303-307`:
    ```
            self.assertEqual(
                set(body),
                {"db_reachable", "last_beat_at", "last_beat_age_seconds",
                 "provider_breaker_open", "spend_ceiling_reached",
                 "spend_this_month_usd", "mind"})
    ```
    At `8865b5466` `:304-308` the last line reads `"spend_this_month_usd", "mind", "sms_wire"})`. The pin is still an exact whole-set equality, so it still refuses any unannounced field.
- **New witnesses:** 19 tests in 4 classes, one of them a database class (`TheWireOnTheRecord`), with 60 assertion calls; all confirmed. The assertion multiset at `f96ea15d1` equals the one at `8865b5466` (True), so #4 moved no assertion.
- **"The control, red first":** I reproduced all three runs in scratch exports.
  - `test_twilio_wire` at `7f1259982`: `Ran 19 tests` / `FAILED (errors=25)`. All 25 are `AttributeError`: `TwilioSender` 14, `AUTH_TOKEN_ENV` 5, `TwilioInbound` 3, `ACCOUNT_SID_ENV` 1, `INBOUND_PATH` 1, `sms_sender_from_env` 1.
  - `test_health_seam` at `7f1259982`: `Ran 32 tests` / `FAILED (failures=1, errors=1)`.
  - The tip's `test_health_seam` with `a2eed0dfb`'s `console_api.py`: `Ran 32 tests` / `FAILED (failures=1, errors=1)`, with `KeyError: 'sms_wire'` and `AssertionError: Items in the second set but not the first:`. This is exactly as entry 33 says.
- **Sabotages:** I did not re-run the 23.
- **"The bypass question":** "nothing gains a bypass" holds for the checker by my count. The product guard has one (B1); that is not a checker bypass, and the entry makes no claim about it.

### (7) Drafted checklist lines 2a and 2b

**The checklist's own text:**
- 2a, MY MOVE (`WIRE_GATE_CHECKLIST.md:116-118`): "the real adapter, witnessed the understand-client way against a local fake that stalls, refuses, and dies mid-call — never against the live carrier".
- 2b (`:122`): "The real endpoint validates Twilio's signature". Its MY MOVE (`:124-127`): "the validation middleware — this is what closes the spoofed-STOP / spoofed-START surface the D4 door named, and it gates **Q-36**".
- `grep -c -i phase WIRE_GATE_CHECKLIST.md` gives 0.

**The maker's 2a** is not a narrowing of the checklist's MY MOVE, because the fake that stalls, refuses and dies is built. It adds a live run on test credentials, which comes from ruling 254 ("exercise the real API"), not from the checklist. It silently drops the checklist's 2a YOUR MOVE of "a toll-free number + 10DLC/TF verification" (`:109`, `:114`). Ruling 254 asks only "You create the Twilio account".

**The maker's 2b:**
- "Still owed … a Twilio-originated signed request … (Phase 2)" is the maker's own wording. Neither the checklist nor ruling 254 says it.
- Ruling 254's chosen option says test credentials "exercise the real API, signatures and STOP semantics" and "The wire gate closes on that evidence; real delivery stays a Phase 2 activation act". It moves only *delivery* to Phase 2, not the signed inbound.
- 2b's "BUILT" is false while B1 stands.

### (8) No SMS delivery-receipt route

**My answer: an accepted ceiling, not a Phase 1 floor gap.**
- AC-3 is "Delivery states never coerce upward | Per-channel upward-coercion bite tests refused" (GROUNDWORK.md:236; criterion :271). Its floor is the pair matrix and sequences over `record_dlr`/`_move` (MERGED_FLOORS_PROPOSAL.md:55), which needs no provider route.
- An SMS row that stops at `gateway_accepted` cannot coerce upward.
- AC-1 asks only that both channels be "dispatched with delivery states" (GROUNDWORK.md:234).
- The acceptance map row (evidence/maps/acceptance-2026-09-24.md:89) says: "Real carrier states (F-6, **85**): the SMS `carrier_delivered` rung needs a status-callback route and a provider; not needed for the matrix."
- Ruling 254 says "real delivery stays a Phase 2 activation act".
- *Hedge:* no ruling names the SMS StatusCallback route itself. "Accepted" rests on ruling 254's words by reading, and on a map row, which is not a ruling.

### (9) The modules, each run once at the tip

Every run used `SPINE_TEST_WORKER=5008`, one module per shell call. "Result" is the final status line of `python3 -P -m unittest packages.spine.tests.<module>`.

| Module | Ran | Result |
|---|---|---|
| test_twilio_wire | 19 tests in 31.452s | OK |
| test_health_seam | 32 tests in 29.773s | OK |
| test_sms_inbound | 13 tests in 20.822s | OK |
| test_api | 23 tests in 54.306s | OK |
| test_send_worker | 20 tests in 25.330s | OK |
| test_cascade_wire | 11 tests in 27.690s | OK |
| test_delivery_receipt_matrix | 16 tests in 95.265s | OK |
| test_sms_help | 4 tests in 25.583s | OK |
| test_fictional_register | 13 tests in 13.986s | OK |
| test_pii | 18 tests in 24.708s | OK |
| test_suite_integrity | 6 tests in 41.179s | OK |

`python3 -P tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. That makes 12 runs, all green.

Before running, I grepped the nine listed test modules for network calls (`urlopen|create_connection|httpx|requests.|api.twilio|getaddrinfo`); there were no hits.

### (10) Person-data over the added lines

- **`non_fictional_pii`:** run over every added line of `git diff -U0 a2eed0dfb..8865b5466` (1,118 lines), it gives 0 hits per line and `[]` over all lines joined.
- **My own regex:**
  - 10-digit runs: 0.
  - `+` followed by 7–15 digits: 31 occurrences, all in `test_twilio_wire.py`. 30 are the tree's fiction form, `+1` followed by 555-01xx. 1 is the 7-digit magic prefix at :94, which sits below `pii.PHONE`'s E.164 branch floor of 8 digits (`pii.py:103`). That is the run-time composition the brief names.
- No whole magic number appears in the diff.

## Door 5009's refusal (DOOR-WIRE-b, security vantage), quoted

From `exchange/session-2026-10-11-claude/wire/DOOR-WIRE-b-security.md`, verdict `REFUSED`:

> ### B1 · The inbound signature guard can be bypassed
>
> **B1. A path-handling mismatch lets unsigned requests through once the token is placed.** With `TWILIO_AUTH_TOKEN` placed, there is a path variant that the web framework's router sends to `sms_inbound`, but that the guard's suffix test in `packages/spine/notify/sms.py:297` does not recognise. Requests on that variant reach the route with no signature at all.
>
> I drove it three ways, all on 127.0.0.1 only: in process, through a real uvicorn server, and end to end on a real database. In the database run, unsigned requests changed a fictional member's consent and filed a report. During the same run the operator health line read `sms_wire: twilio`.
>
> This reopens the spoofed STOP and START surface that checklist item 2b exists to close. No current test witnesses it: both test modules above are green on this code. The cure, and a witness that fails before it and passes after, are the orchestrator's to dispatch.

Door 5009 also says its "first, detailed report was stopped by a safety classifier before it was delivered", and that its detail is held back. My B1 below reproduces the same class of bypass. Whether it is the same variant is not established.

## BLOCKING

### B1: An unsigned request reaches `sms_inbound` through a trailing encoded newline once the token is placed

**B1. With `TWILIO_AUTH_TOKEN` placed, a request to `/webhooks/sms/inbound%0A` skips the signature guard and is served by `sms_inbound`, so an unsigned JSON STOP or START changes a member's consent.**

*The cause:*
- uvicorn and the test client percent-decode the path to `/webhooks/sms/inbound\n`.
- The guard's test at `packages/spine/notify/sms.py:297`, `or not scope["path"].endswith(INBOUND_PATH)):`, is False for that path, so the guard passes the request straight through.
- Starlette 1.3.1's compiled route regex ends in `$` (`compile_path`: `path_regex += re.escape(path[idx:]) + "$"`), and `Route.matches` calls `self.path_regex.match(route_path)`. In Python, `$` also matches just before a trailing newline, so the router matches the route.

*Driven on a real database (container 5008, fixture member `tw-stop-00` on fiction 555-0161):*
- In process (TestClient):
  - The control, an unsigned JSON STOP to the exact path, answered 403.
  - The same unsigned JSON STOP to `/webhooks/sms/inbound%0A` answered `200 application/json` with the route's reply.
  - The member's live contact went from `(False, 'sis.contacts')` to `(True, 'member_sms_stop')`, and `channel_suppressions` went from 0 to 1.
- Through a real `uvicorn packages.spine.api.app:app` on 127.0.0.1, with the token in its environment:
  - An unsigned JSON START to the exact path answered 403.
  - The same START to the `%0A` path answered 200, and the contact went back to `(False, 'member_sms_start')`, with suppressions at 2.
- The health line reads `twilio` throughout, because `wire_configured()` is True.

*Why it blocks:* this reopens the spoofed-STOP and spoofed-START surface that checklist 2b exists to close (`WIRE_GATE_CHECKLIST.md:124-127`).

*The witness gap:* `test_the_GUARDED_path_IS_the_inbound_route` compares only the path strings, so no current test witnesses this. The eight variants I tried first all missed it.

*Where a cure could start (the orchestrator dispatches it):* `app.py:61-63` already matches its sentences "by the routed endpoint, not the raw path". The cure should take the same stance, and come with a witness that is red first.

### B2: The guard's pre-signature body read is quadratic on an unauthenticated path

**B2. Once the token is placed, `TwilioInbound` reads the whole request body before it checks anything, with `raw += message.get("body", b"")` (`packages/spine/notify/sms.py:303`, after `raw, more = b"", True` at :300). Each chunk copies everything read so far, so an unsigned body costs CPU in proportion to the square of its size.**

*Driven* by calling the real `api.app` directly over ASGI, with no network, sending the same body in 64 KiB chunks:

| Body | Token unset (FastAPI's own read) | Token placed (the guard's read, then 403) |
|---|---|---|
| 32 MiB | HTTP 400 after 0.08 s | 3.24 s |
| 64 MiB | HTTP 400 after 0.07 s | 13.10 s |

On the bare guard: 8 MiB took 0.18 s, 16 MiB 0.57 s, 32 MiB 2.93 s and 64 MiB 13.25 s. Joining 64 MiB once took 0.002 s.

*Why it matters:*
- The copies run in the server's single event loop and hold the GIL, so a few unsigned uploads stall the whole API process, member intake included.
- The Dockerfile's CMD is a single uvicorn on 0.0.0.0:8000 with no body cap, and `git grep` finds no body limit anywhere in the product.
- The base path reads the same body linearly. The amplification is therefore this diff's, even though the base already accepts unbounded bodies.

*A cure, for the orchestrator to dispatch:* read the body linearly (collect the chunks and join them once) and cap it at a size far above any SMS webhook body, with a witness that is red first.

## Advisory

- **A1. Ruling 254's premise against the 2b and STOP evidence: a fork for the founder, not a maker's call.**
  - Ruling 254's chosen option says test credentials "exercise the real API, signatures and STOP semantics" and "The wire gate closes on that evidence".
  - The maker says test credentials receive no webhooks, which matches my memory. If so, no Twilio-signed inbound request and no Twilio STOP handling can be in the evidence ruling 254 names.
  - The maker's "(Phase 2)" placement of the owed signed request is its own wording (item 7). Under START_HERE law 3 this collision is the founder's to rule, with options.
  - The drafted 2a also drops the checklist's toll-free number and verification without naming them as deferred.
- **A2. The fake accepts a To number that real Twilio would likely refuse.**
  - `FakeTwilio` accepts any non-magic To, including the tree's fiction form: `+1` followed by 555-01xx, eight digits in all, which is not a valid NANP length.
  - From memory, Twilio validates any non-magic To "normally" and would answer 21211 for that.
  - The drafted 2a line says "plus one 555-01xx number. Every outcome must equal `test_twilio_wire`'s table". That would likely diverge on that row.
  - An area-coded fiction number (NPA-555-01xx) for the live run, modelled the same way in the fake, would avoid it. Not verified: this needs the network.
- **A3. Entry 33's wording.**
  - It lists commits #1 to #3 but not #4 `8865b5466`, which edited docstrings of the checker file. I measured that #4 moved no assertion.
  - "No door has read any of it" is now stale.
  - "(one changed, four added)" reads like five moves. By the definition it is 1 removed and 4 added, so 87 − 1 + 4 = 90.
- **A4. Stale sentences left at the tip.**
  - `app.py:758-759`: "there is no provider adapter yet (`notify/sms.py`: the real Twilio adapter lands at the wire gate)". The maker cites the base's line numbers, 746–747.
  - `app.py:742-743`: "the outbound seam carries it at the wire gate".
  - `worker.py`'s boot line "wires unconfigured — sms (no provider), …" and its comment "no provider exists for either seam".
  - The maker disclosed the `app.py` ones, deliberately left to avoid J1's hunk. Journey 4 pins the boot line.
- **A5. The proxy note names the wrong uvicorn setting (from memory).**
  - In uvicorn 0.52 (the Dockerfile's pin), proxy headers are on by default but trusted only from `--forwarded-allow-ips` / `FORWARDED_ALLOW_IPS`, which defaults to 127.0.0.1.
  - The setting that matters behind an external TLS proxy is therefore that one, not `--proxy-headers` as the ponytail comment at sms.py around :118 says.
  - It fails closed (every request 403). The sealed Dockerfile carries neither setting.
  - Door 5009 makes the same point.
- **A6. The health value `twilio` can read as "wire live".**
  - `sms_wire: twilio` means only that the inbound guard demands a signature. The outbound side stays unwired either way.
  - The field's comment says so, but the operator-facing value does not.
- **A7. The magic-number composition is an open fork.**
  - At `test_twilio_wire.py:94` the 7-digit prefix is joined to a suffix at run time, which keeps it under `pii.PHONE`'s 8-digit E.164 floor.
  - The numbers address no person and ruling 254 authorises them.
  - Whether composing them or admitting them by name (a checker change) is right sits at the person-data boundary, which ruling 236 halts for the founder. The maker's first recommendation is to keep composing. I relay it and do not decide it.
- **A8. The STOP reply's 911 line.** The maker's hedge, verbatim: "**STOP reply not established:** Twilio's own opt-out handling may block our STOP reply (21610), dropping its 911 line."
  - From memory: Twilio's default opt-out handling answers STOP with its own message and does not deliver the app's TwiML reply unless Advanced Opt-Out is configured.
  - No checklist item names that configuration.
- **A9. Outbound redirects.**
  - From memory: urllib's redirect handler carries non-content headers, the `Authorization` header included, to the new location, and turns POST into GET on 301, 302 or 303.
  - `api.twilio.com` is not known to redirect and the base is fixed, so the risk is theoretical. An opener without the redirect handler would close it.
  - Door 5009 makes the same point.
- **A10. The tests depend on `TWILIO_AUTH_TOKEN` being unset.**
  - If the test process inherits a placed token, every JSON-path witness of the SMS route answers 403. That includes `test_sms_inbound`, `test_sms_help`, `test_api` and the journeys.
  - The failure is loud, not silent. Removing the variable in the package's test set-up would decouple them.
- **A11. 21610 leaves no record.** A carrier-side opt-out (21610) is recorded only as `failed`, and nothing learns it, so every later notice to that endpoint will try again and fail again. The adapter is right not to decide consent; a route-level decision is owed if it is wanted.
- **A12. Doctrine S2.** The maker's hedge, verbatim: "**No end-to-end set (E*) was run on any sabotage**, so the doctrine's S2 condition is not established." I re-ran no sabotage, so it remains not established.

## Could not verify

- **Twilio's live behaviour:** whether the magic-number table holds; whether test credentials deliver and whether they ever produce a webhook or a StatusCallback; how Twilio treats a TwiML reply to STOP; whether Twilio validates the eight-digit fiction form; whether a TwiML `<Message>` is delivered. All of these need the network, which the brief forbids. My statements about them are memory, and I have marked them as memory.
- **The published signature vectors:** I checked them from memory, not from a fetched page. Both matched.
- **The maker's 23 sabotages:** I re-ran none. Door 5009 reports re-driving S05 and S17.
- **Whether my B1 variant is door 5009's:** 5009 withheld its detail.
- **The J1 composition beyond my scratch trial merge:** the landing order, the renumbering of register entries 32 and 33, and the regeneration of `ARCHITECTURE_MAP.md`.
- **Deployment exposure for B2:** whether a proxy in front of the deployed API caps body size, and whether the token will be placed on an internet-reachable deploy in Phase 1. Nothing in the tree caps the body.
- **The maker's runs at `f96ea15d1` of modules outside my list:** deflection_channel, overlay_release, full_loop_rehearsal, governed_handoff_races, living_loop, tenancy_guard, journey_3, journey_4. I did not run them, because the brief limits me to its list.

REFUSED