*Saved verbatim by the orchestrating hand from worker 5053's SubagentHandback message (DOOR-WIRE-b round 2, the security door over the wire's round 2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:31 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5053: security vantage over round 2 of the Twilio wire, `claude/twilio-wire-4979` at `611412197` (report-only)

I am door 5053, worker id 5053. I built none of this unit. The clock (`date`) read Sun Oct 11 19:58:56 IST 2026 at the start and 20:28:55 IST at the last measurement.

## Opening and closing measurements

- **W's HEAD:** `6114121975a707ad427abc1d8a48016ebee51c70` at the start (19:58:56) and at the end (20:28:55). It did not move.
- **W's porcelain:** empty at the start (`status --porcelain` exit 0, no lines) and 0 lines at the end.
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5053` returned `0` at the start and `0` at the end.
- **The export:** `git -C W archive 611412197 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` exited 0 and was extracted under `/private/tmp/claude-501/5053/x611`. `ls` confirms all three walled directories are absent from it.
  - After the five sabotages, all 1,756 files in the export compare byte-equal to the archive, with no extra files.
  - Both sabotaged files were also `cmp`-equal (exit 0) to `git show 611412197:<path>` after each restore.
  - `/private/tmp/claude-501/5053` was deleted at the end.
- **The walls:** I never opened `sheets/`, `exchange/founder-lane/` or `exchange/sealed-lane/`. No search printed a line from a walled path. No provider was called. No fetch, no push, no gate.
- **Fixtures:** the token, SID and from-number were my own fiction, composed at run time and never printed. Every check reports a status, a count or a boolean.
- **What I read:** THE_HANDOFF §2 and §8. Rulings 254 and 256, by grep (`RULINGS_2026-10-11.md:81` and `:89`). Both maker reports, the three round-1 door reports, and register entries `## 33` and `## 33a` (`W/exchange/CHECKER_CHANGES.md:727` and `:740`).

**Process notes:**
- **I could not use `python3 -I` for the drive.** fastapi is installed in the user site (`~/Library/Python/3.14/...`), and `-I` turns on `-s`, which drops the user site. The drive therefore ran as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5053 PYTHONPATH=<export> python3 -P <drive dir>/drive.py`, with the script in its own directory. The sabotage applier and the archive comparison ran under `-I`.
- **My first credential grep over the diff did not run.** ugrep exited 2 with "exceeds complexity limits". I re-ran it in Python, and that error is not a result.
- **Item 8 ran with `PYTHONPATH=W`, as the brief names.** It ran from the default cwd, with no `cd`; `-P` keeps the cwd off `sys.path`. A grep of the eight modules finds file writes only under `tempfile` directories.

## Request table

All requests were driven in process, through the real `api.app` (FastAPI 0.141.1, Starlette 1.3.1, Python 3.14.3). Each scope was built the way uvicorn builds it: `path = unquote(raw_path)`.

Unless a row says otherwise, `TWILIO_AUTH_TOKEN` and `TWILIO_WEBHOOK_URL` are placed. "rx" is the number of `receive()` calls. Consent was read from the database, on my own container (worker 5053).

| shape | expected | observed | consent untouched? |
|---|---|---|---|
| unsigned JSON STOP to `/webhooks/sms/inbound%0A` | 403, rx 0 | 403, rx 0 | yes |
| … `%0a` | 403, rx 0 | 403, rx 0 | yes |
| … trailing slash `/webhooks/sms/inbound/` | 403, rx 0 | 403, rx 0 | yes |
| … `//webhooks//sms//inbound` | 403, rx 0 | 403, rx 0 | yes |
| … `/webhooks/sms/x/../inbound` | 403, rx 0 | 403, rx 0 | yes |
| … `/WEBHOOKS/SMS/INBOUND` | 403, rx 0 | 403, rx 0 | yes |
| … `/webhooks/sms/%69nbound` (the router does route this one to `sms_inbound`) | 403, rx 0 | 403, rx 0 | yes |
| … `/webhooks%2Fsms%2Finbound` | 403, rx 0 | 403, rx 0 | yes |
| … `%0D%0A`, `%20`, `%09` | 403, rx 0 | 403, rx 0 each | yes |
| … `/./webhooks/sms/inbound`, `/webhooks/sms/inbound/.`, `/webhooks/sms/%2e%2e/sms/inbound` | 403, rx 0 | 403, rx 0 each | yes |
| … `%00`, `;x=1` (my additions) | 403, rx 0 | **404, rx 0** (the router does not route them, and the guard does not name them) | yes |
| unsigned FORM STOP to `%0A` and to `%69nbound` | 403, rx 0 | 403, rx 0 | yes |
| unsigned JSON STOP to the exact path with `?x=1` | 403 before the body is read | **403, rx 1** (the body is read up to the cap, then the signature check refuses it) | yes |
| outer guard made inert; unsigned JSON STOP to the exact path, to `%0A` and to `%69nbound` | 403 by the route's dependency | 403 ×3; `_sms_consent` calls 0 | yes |
| CONTROL: token unset, the same JSON STOP to the exact path | 200, consent changes | 200; consent `([(True, 'member_sms_stop')], 1)` | changed (the control) |
| declared Content-Length 65537 / 64 MiB / `abc` / `-1` | 413, rx 0 | 413, rx 0 each (0.0008 s for 64 MiB) | n/a |
| declared exactly 65536, unsigned | 403, rx 1 | 403, rx 1 | n/a |
| declared 100, then 64 MiB streamed | 413, rx 2 | 413, rx 2, 0.0052 s | n/a |
| undeclared, 64 MiB streamed in 64 KiB chunks / in 1 KiB chunks / as one chunk | 413 | 413 at rx 2 / rx 65 / rx 1; 0.0085 / 0.0048 / 0.0349 s | n/a |
| signed over `TWILIO_WEBHOOK_URL` (control, INFO) | 200 TwiML | 200 TwiML | n/a |
| signed over the request's own URL (`http://127.0.0.1:8000…`, `http://testserver…`) | 403 | 403, 403 | n/a |
| `Host: evil.example.edu`, signed over that URL; `X-Forwarded-Host`/`-Proto` evil, signed over that URL | 403 | 403, 403 | n/a |
| signed over the configured URL plus `?x=1`; another token; no signature header; JSON with any signature | 403 | 403 ×4 | n/a |
| repeated `Body`, signed over every pair / over the last-wins dict; repeated `MessageSid` | 403 | 403 ×3 | yes (d5053-form) |
| `TWILIO_WEBHOOK_URL` unset, signed over the configured URL / the own URL / an empty URL | 403 | 403 ×3 | n/a |
| a correctly signed STOP | 200 | 200; consent `([(True, 'member_sms_stop')], 1)` | changed (signed, lawful) |
| a signed report, then the same request again | 200, 409 | 200, 409; reports 1 | n/a |
| signed, with no `MessageSid` | 400 | 400 `{"detail": "This request carries no message id."}`; reports 0 | n/a |
| signed; the route raises (database down for one call), then a retry, then a replay | 500, 200, 409 | 500, 200, 409; reports 1 | n/a |

## The mandate, item by item

**1. The route binding. Holds.**
- `app.py:730-731`: `@app.post("/webhooks/sms/inbound", …, dependencies=[Depends(_twilio_signed)], …)`. The middleware is installed at `app.py:105`, `app.add_middleware(TwilioInbound)`, and that is the only `add_middleware` in the product. `_twilio_signed` (`app.py:108-117`) raises 403 when `inbound_guarded()` is true and the scope's `SIGNED_MARK` is not `True`.
- Driven:
  - `routes whose endpoint is sms_inbound` → `['/webhooks/sms/inbound']`.
  - `route.dependencies` → `['_twilio_signed']`.
  - `dependant runs _twilio_signed` → True.
  - With the outer guard patched inert and the token set, an unsigned JSON STOP answers 403 on the exact path, on `%0A` and on `%69nbound`. `_sms_consent` was called 0 times and consent was unchanged.
  - A scope carrying the mark only as a header → 403.
- Token unset: `inbound_guarded()` → False, and an unsigned JSON INFO to the exact path → 200 (the webhook is open). A whitespace-only token → False. The token alone, with the URL unset → True.
- The predicate is at `sms.py:148-151`. The comment carrying the sheet's wording is at `sms.py:74-82`: "While `TWILIO_AUTH_TOKEN` is unset the inbound webhook is OPEN — the sandbox's unsigned path — and the console reads `sms_wire: unconfigured`."

**2. The path, byte-exact. Holds for every spelling in the brief except the query string, and the query string is not a bypass.**
- Every listed spelling answered 403 with 0 `receive()` calls. Across all the variants, `_sms_consent` was called 0 times and `_conn` was opened 0 times. Consent for `d5053-path` stayed `([(False, 'sis.contacts')], 0)`.
- The control proves the body was live: the same JSON STOP with the token unset changed consent to `([(True, 'member_sms_stop')], 1)`. Door 5008's drive (an unsigned JSON STOP to `%0A`) no longer changes consent.
- The query string is the one shape that differs from the brief's expected cell. It got 403, but after one `receive()` call: `raw_path` excludes the query, so the request is treated as the exact path and read up to the cap before the signature check. See A2.
- The mechanism is in `sms.py:302-314` (`_names_inbound`) and `sms.py:379` (`scope.get("raw_path") != INBOUND_PATH.encode()` → 403, before any read).

**3. The body cap. Holds.**
- `INBOUND_MAX_BYTES = 65536` (`sms.py:106`).
- A declared length above the cap, or a malformed one (`abc`, `-1`), gets 413 with 0 `receive()` calls (`sms.py:387-389`).
- An undeclared body is cut at the cap: 413 after 2 calls in 64 KiB chunks, and after 65 calls in 1 KiB chunks. A declared 100 followed by 64 MiB of stream also gets 413 at 2 calls.
- Timings for 64 MiB: declared 0.0008 s, streamed 0.0085 s, 1 KiB chunks 0.0048 s, one chunk 0.0349 s. All are under one second.
- The read is a `bytearray +=` (`sms.py:389-393`). Door 5008's B2 (quadratic `raw +=`) is cured.

**4. The signature. Holds.**
- The guard signs over `os.environ[TWILIO_WEBHOOK_URL]` (`sms.py:406`), never over the request's host.
- Every request signed over its own URL, a hostile `Host`, or forwarded headers got 403.
- With the URL unset, all three signed shapes got 403.
- Repeated names (`Body` twice, signed either way; `MessageSid` twice) got 403, and consent was untouched.
- The comparison is `hmac.compare_digest` at `sms.py:411`, on bytes.
- Positive control: a signed STOP got 200 and consent changed.

**5. Replay. Holds, with the per-process ceiling the maker disclosed.**
- A repeat gets 409 with `REFUSED_REPLAY`, and reports stay at 1. With no sid, the answer is 400 and reports stay at 0.
- The sid is claimed before the route runs (`sms.py:430-441`, with no `await` between the test and the claim) and released on any non-2xx answer (`sms.py:469-473`). Driven on the real route: database down → 500, then a retry → 200, then a replay → 409, with exactly 1 report.
- J1's 503, modelled with a stub route (J1 is not on this branch): 503 twice with the same sid gives TwiML 200 both times, and the sid is not remembered. A 200 followed by the same sid gives 409.
- Per process: `self._seen` (`sms.py:368-372`, marked `ponytail:`). A fresh guard, standing in for a restart or a second worker, admitted the same sid with 200. `SEEN_MAX` is 10000.
- **What a restart loses:** every remembered `MessageSid`. After a restart, in a second worker process, or after 10,000 newer messages, a captured signed request is processed again (A3).

**6. The sender. Holds.**
- `_RefuseRedirect.redirect_request` raises `HTTPError` (`sms.py:170-175`), and the opener is built with it (`sms.py:209`).
- Driven against an in-process fake on 127.0.0.1: for each of 301, 302, 303, 307 and 308, the result is `twilio refused: HTTP <code>, error None`. The redirect target received 0 requests.
- No fixture secret appears in `str`, `repr` or the formatted traceback. `repr(TwilioSender)` is `TwilioSender()`.
- Contrast: the standard library's default opener on a 302 delivered `[('GET', True, True)]` to the target, a GET carrying the fixture's Basic credential. That is the hazard the round-1 door found, now refused.

**7. Nothing secret leaves. Holds.**
- **Log and raise lines read:** every log, print and raise line the unit adds:
  - `app.py:115-117`
  - `sms.py:175, 235, 240, 244, 254, 258, 261, 262, 277, 279, 380, 395, 414, 426, 431`
  - `worker.py`'s second boot line
  None of them formats the token, the SID, the from-number, the URL or the body. Status codes, Twilio's numeric code, env names, a character count and a delivery id are all they carry.
- **Health:** driven with all four names placed, `/api/console/health` returns 200 with `sms_wire: twilio`. Its keys are exactly the eight pinned ones, and neither any fixture secret nor the webhook URL is in the body. `/healthz` is `{"status":"up"}`.
- **The dry-run refusal** names `TWILIO_FROM_NUMBER` and no value.
- **Logs and response bodies:** 128 lines were captured at DEBUG over the run, the guard's refusal lines among them, and none carries a fixture secret. No response body the drive saw carries one either.
- **Credential-shaped literals:**
  - `git -C W grep -cE 'AC[0-9a-fA-F]{32}' 611412197` returned exit 1 (none). The same for `SK[0-9a-fA-F]{32}` returned exit 1. Both ran over the whole tree, with the walled paths, `*DOSSIER*`, `crucible/ANSWERS*` and `.env` excluded.
  - `git grep -cwE '[0-9a-fA-F]{32}'` over the nine unit files returned exit 1.
  - The unit's 1,521 added lines: AC+32 0, SK+32 0, bare 32-hex 0, whole magic numbers 0.

**8. Modules, once each, from W.** Each ran as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5053 PYTHONPATH=W python3 -P -m unittest packages.spine.tests.<m>`, one per shell call, between 20:19:47 and 20:27:58 IST. Every one passed:
- test_twilio_wire: `Ran 27 tests in 52.522s` / `OK`
- test_sms_inbound: `Ran 13 tests in 48.872s` / `OK`
- test_health_seam: `Ran 32 tests in 55.473s` / `OK`
- test_api: `Ran 23 tests in 122.603s` / `OK`
- test_sms_help: `Ran 4 tests in 53.288s` / `OK`
- test_tenancy_guard: `Ran 11 tests in 47.603s` / `OK`
- test_suite_integrity: `Ran 6 tests in 45.945s` / `OK`
- test_fictional_register: `Ran 13 tests in 16.804s` / `OK`

The final container count was `0`.

**Sabotages.** Each was one hunk in the export, restored afterwards and `cmp`-equal to the blob.
- **S1:** the route's `dependencies=` removed (`app.py:731`).
  - My drive: 7 FAIL. The inert drives returned 200, `_sms_consent` was called 3 times, and consent became `([(True, 'member_sms_stop')], 1)`.
  - test_twilio_wire: `Ran 27` / `FAILED (failures=1)` (`test_the_ROUTE_refuses_UNSIGNED_with_the_outer_guard_INERT`).
- **S2:** the raw-path check made `if False:` (`sms.py:379`).
  - My drive: 16 rows went from (403, 0) to (403, 1). The `%00` and `;x=1` rows fail the same way at baseline.
  - test_twilio_wire: `Ran 27` / `OK`.
- **S3:** the declared length ignored (`sms.py:387`).
  - My drive: 4 FAIL — 65537 gave (413, 1), 64 MiB gave (413, 2), and `abc` and `-1` gave (403, 1).
  - TheGuardReadsLittle: `Ran 1` / `OK`. The whole module: `Ran 27` / `OK`.
- **S4:** `build_opener()` without the refusing handler (`sms.py:209`).
  - My drive: 6 FAIL. On 301, 302 and 303 the target was reached once each and the sender returned the target's sid.
  - TheSenderAgainstTheFake: `Ran 8` / `FAILED (failures=1)` (`test_a_REDIRECT_is_REFUSED_and_the_credential_goes_NOWHERE`).
- **S5:** the claimed sid is never released (`sms.py:472`).
  - My drive: 4 FAIL. The real route gave (500, 409, 409) with 0 reports; the modelled 503 gave (200, 409).
  - TheReplyContract: `Ran 6` / `FAILED (failures=1)` (`test_a_message_the_route_did_NOT_take_may_come_AGAIN`).

## BLOCKING

**None.**

## Advisory

- **A1. Two "refused before anything is read" properties have no witness in the maker's suite, and only a `receive()` count sees them.**
  - S2 (the raw-path check made inert) leaves `test_twilio_wire` green, 27/27. `test_every_SPELLING_of_the_path_is_403_UNSIGNED` asserts only the status, and the signature check or the route's dependency still answers 403 after reading the body. The code does hold the property: every spelling got 403 with 0 reads.
  - S3 (the declared `Content-Length` ignored) leaves `TheGuardReadsLittle` and the whole module green, because the streamed cut still answers 413 in under a second. "413 before any read" holds in the code (0 reads) but is not witnessed.
  - Neither gap is a bypass: no state changes and no unbounded read follows. A witness that counts `receive()` calls would close both. That cure is for the orchestrator to dispatch, not me.
- **A2. Path shapes that differ from the brief's expected cells. Neither is a bypass.**
  - The exact path with `?x=1` gets 403 after one capped read, not before any read: `raw_path` excludes the query, so it is the webhook itself.
  - The signature binds the configured URL and not the request's query, so a signed request with any appended query is admitted. The route ignores the query, and the maker's own signed-STOP witness posts with `?campus=wire`.
  - `%00` and `;x=1` get 404 from the router, with 0 reads and consent untouched. The router does not route them, and `_names_inbound` does not name them. "Any spelling that names the route" (`sms.py:359`) is accurate about routing.
- **A3. The replay memory is per process (`sms.py:368-372`, marked `ponytail:`).**
  - After a restart, in a second uvicorn worker process, or after 10,000 newer sids, a captured signed request is processed again. I drove this: a fresh guard returned 200 for the same sid.
  - Because Twilio's signature carries no timestamp, a captured signed START replayed after the member's later STOP would opt them back in. `_sms_consent` is idempotent only to the same state.
  - The maker discloses this as a ceiling and names the durable upgrade (a keyed row under a migration number the hand allocates). It should stay named in WIRE_GATE_CHECKLIST 2b before a live token is placed.
- **A4. The console's health line cannot tell an operator whether the inbound webhook is open.**
  - `sms_wire: unconfigured` reads both when the token is unset (webhook open) and when the token and URL are placed without the SID and from-number (guard on). I drove the second case.
  - The maker's disclosed inverse: with all three placed and the URL unset, it reads `twilio` while every inbound request is refused.
  - No secret leaves. This is an operator-visibility gap, and `console_api.py:553-564` says the two facts differ. A guard line in the health picture, or the sheet's wording, would settle it.
- **A5. Sheet wording.** The comment at `sms.py:74-82` carries what the round-1 door said the activation sheet lacks. Whether the sheet line has been placed is the hand's to check: `sheets/` is walled and I did not open it.

## Could not verify

- **The activation sheet** (walled, never opened): whether its env names and its sentence about the open webhook match `sms.py:74-89`.
- **A real server's parsing of the spellings.** I built the uvicorn-shaped scope in process; I did not drive h11 or httptools on a socket, because the brief restricts drives to in-process. A spelling the outer guard misses still meets the route's dependency (item 1).
- **Twilio's real behaviour:** real signed requests, the magic numbers, the provider's own redirects and its opt-out handling. No provider was called.
- **J1's real 503:** J1 is not on this branch. I modelled it with a stub route, and drove the real route's failure as a database outage giving 500.
- **Constant-time comparison:** established by reading only (`hmac.compare_digest`, `sms.py:411`). I took no timing measurement.
- **Deployment topology:** the number of uvicorn workers, any proxies, and `root_path`. I measured none of them, so how often A3's ceiling is reached in production is not established.
- **The doctrine's S2:** I ran no end-to-end (E*) set on any sabotage.
- **Doors 5054 and 5055:** I did not read their findings.

SAFE
