*Saved by the orchestrator from investigator 4730 (the adapters v2's Errata 1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

# ERRATA 1 to PLAN v2: the four real-provider adapters (investigator 4730)

Read this beside PLAN v2. Where the two differ, this document governs. It folds in:
- door 4743's re-check of v2 (SAFE, advisories A1–A11);
- the hand's decisions on those advisories (PR-189 (4));
- the founder's ruling 161, the SMS accept rung;
- PII-1's status.

Every other part of v2 stands unchanged.

## Section map

| v2 section | changed by | in one line |
|---|---|---|
| §1.1 `post_bounded` | **E2** | The timer shuts the live TLS socket; the TLS handshake runs after the re-point; the read phase has an explicit timeout. A TLS-trickle witness is added. |
| §1.2 AD-1 | **E1**, E7 | The adapter sends `StatusCallback`. What an SMS accept records follows SMS-1. The 429 retry carries R-0's [Q] hedge. |
| §1.3 AD-2, §1.5 AD-4 | **E1**, E5, E10, E11 | A third signed route, the carrier's status report, joins U5. SNS's blocking steps move into the threadpool. Exactly one TopicArn. Minor mappings. |
| §1.6 PF-1 | E4, E11 | The count uses a clock read after the lock. The spacing skip gets its own words. The backoff is named as lost on restart. |
| §2, §3 | E1, E7 | The SMS reach sentences follow ruling 161. The hedges are carried. |
| §4 paths, §8 cut | **E1**, E9, E12 | U5 owns the status route and the pin moves +3. `wire_fakes.py` is U1's alone. U5 is rebased after the stack; U1 and U5 land after PII-1. |
| §5 witnesses | E1, E2, E3, E4 | W21 (status route) is new, and so is W22 (TLS trickle). W0 is broadened. W11 is split into two classes. W1 reads the rung by symbol. |
| §6 D-7, D-12 | E10, E7 | KV-A1 is assembled from fragments and never committed whole. If no validator takes an injected fetcher, that route closes. The 429 hedge is carried. |
| §7, the founder's list | E1, E8, E13 | F-3 is rewritten for ruling 161. F-5 and F-6 are reworded. The whole list is restated. |
| (new) | **E6** | The activation sheet, drafted per adapter. |

## Basis

**Tips and sources read.**
- `main` `aec4670b`, in my own detached worktree, since removed.
- C at `7fb00e4b8` (read-only). From it:
  - the door's re-check report (`V2-RECHECK-REPORT.md`) whole;
  - rulings 157–164 (`RULINGS_2026-09-30.md:265-320`), with the hand's readings;
  - PR-189;
  - INV-4749's report at §5 (option B, and what is safe meanwhile, `:239-343`).

**Probes.** Offline only, under `<S>/4730/probe/`:
- `tls_trickle.py`, `tls_trickle2.py`: loopback TLS, with a self-signed certificate for `127.0.0.1` made for the probe;
- `w0_broad.py`;
- the earlier `b1.py`, `urls.py`, `vectors.py`, whose results v2 already carries.

No network, container, database or test module was used. No key value was printed.

**Where I differ from the door or the hand.**
1. **The door's non-loading `.env` list is short by four.** The broadened rule, run over the tracked tree, also flags docstrings in:
   - `test_model_routing.py` (its module docstring: "`.env` is never opened");
   - `test_openai_adapter.py:221`;
   - three docstrings of `test_fictional_register.py` (starting at `:277`, `:314`, `:449`).
   
   All four are non-loading and are named in E3.
2. **The hand's reading of ruling 161 plans the carrier-report route "as their own units."** I recommend folding it into U5, and E1 gives the reasons. The orchestrator decides (D-17).

## E1. Ruling 161: an SMS accept is `dispatched`; the carrier's report is the only road to `gateway_accepted`

**What changes for my units.**
- **The seam is unchanged.** `TwilioSms.send` returns the sid or raises. The rung is `send.py`'s: `_ACCEPT_STATE:153` and `_DLR_MOVE`, which SMS-1 changes (INV-4749 option B, `REPORT.md:241-261`).
- **Witnesses that read an SMS rung, and the order they land in:**
  - **W1 (U1)** asserts the row's accept rung **by symbol, `send._ACCEPT_STATE["sms"]`,** never by a literal. That is `test_living_loop.py:2067-2070`'s rule, "asserted through the same symbols production reads". The same applies to the wire-answer moves `_skeptic` reads from the export. So W1 is right both before SMS-1 (`gateway_accepted`, as built) and after it (`dispatched`). **U1 may land on either side of SMS-1, and SMS-1 needs no edit to `test_wire_twilio.py`.** SMS-1's own witnesses pin the literal.
  - **W21 (U5, new, below)** asserts ruling 161's **literal** rungs: `delivered` on a `dispatched` row → `gateway_accepted`; `undelivered`/`failed` → `failed`. **So U5 lands after SMS-1.**
  - W2 (inbound) carries no rung. W3 and W14 (email) are unchanged under ruling 161.
- **Sentences that follow SMS-1:**
  - v2 §3's recipient line becomes: "an SMS the provider took reads `dispatched` (ruling 161, once SMS-1 lands; `gateway_accepted` as built before it). Only the carrier's delivery report, through U5's status route, moves it to `gateway_accepted`, and only that counts as reached."
  - The Twilio sheet line (E6).
  - G-I-1g and G-I-2g (below).
  - F-3.
- **No unit of mine promises a person "reached" on SMS.** That was already true; it is now stated.

**The carrier-report route: its owner, decided.**
- **First recommendation: fold it into U5**, which becomes "the three signed provider webhooks", in one landing with one journey-1 re-binding. Reasons:
  - It is a second signed Twilio webhook. It uses the same `X-Twilio-Signature` check, the same frozen config, the same body parse and cap, and the same threadpool and bound. Built separately, the same security review would be done twice.
  - It moves the same bound pin. Separate units cost two ruling-123 ceremonies and two crossings of the stack's own journey-1 edit.
  - U5 already lands after the stack. SMS-1, which the route's witness needs, is expected at or before that point, because SMS-1 also changes r17's `ride_back.py:649` word (INV-4749 `:278`).
- **Second recommendation: its own unit, DLR-1, after U5 and SMS-1.** Take it if SMS-1 slips and U5 should not wait. It costs a second re-binding.
- The hand's reading ("planned as their own units") is the second.

**The adapter side (U1).** When the switch is on, `TwilioSms` sends `StatusCallback=<SPINE_TWILIO_STATUS_URL>` with every create (R-0 row 94). `assemble_sms_wire` requires that variable, under the same URL rule as the webhook URL (E11). W1 asserts the fake received it.

**The route (U5).** `@app.post("/webhooks/sms/twilio-status") async def twilio_status(request)`:
1. If `_INBOUND_SMS is None` → 404, before the body is read.
2. Stream the body; above 64 KiB → 413.
3. Parse with `parse_qsl(…, keep_blank_values=True)`.
4. Check the signature over the configured `SPINE_TWILIO_STATUS_URL`, compared as bytes. A mismatch → 403, nothing written, and a counted log line.
5. If `MessageSid` does not match `^(SM|MM)[0-9a-fA-F]{32}$` ([Q]; it fails safe) → 400.
6. Map `MessageStatus`:
   - `delivered` → `record_dlr(status="delivered")`;
   - `undelivered` and `failed` → `record_dlr(status="failed")`;
   - every other word (accepted, scheduled, canceled, queued, sending, **sent**, receiving, received, read, or a future word) → acknowledged, not recorded, and counted.
   - `sent` is "the nearest upstream carrier accepted", not delivered. Canon has no cell for it (INV-4749 `:161`).
7. Run `record_dlr` through `run_in_threadpool` under `asyncio.wait_for(…, 10.0)`. `ValueError`/`EpochStale` → acknowledged, as in `email_events` (the anti-oracle). A timeout → 503.
8. Answer **204** (R-0 row 98: "either a 204 No Content or a 200 OK … empty `<Response/>`").

Out-of-order callbacks ("no guarantee … in the order", R-0 row 96) meet `record_dlr`'s lawful edges. A `failed` after `delivered` takes whatever SMS-1 decides for `(sms, failed, gateway_accepted)`: demote or refuse (INV-4749 `:249`). W21 reads that decision from `_DLR_MOVE` and names it.

**W21 (end-to-end, in `test_wire_twilio`'s database class; U5).** After W1's send (the row at the send path's accept rung):
- a signed `delivered` callback → 204, and the row reads `gateway_accepted` through the card's notices route;
- a replayed `delivered` → 204 and no second seal (the identity path, `send.py:1662-1679`);
- a signed `sent` → 204, unchanged;
- a forged signature → 403, unchanged;
- a second row's signed `undelivered` → `failed`;
- `_skeptic` GREEN.

First red: 404 (the route is absent). **σ:** map `sent` to `delivered` (the row claims reached on a carrier's accept).

**The pin (U5), now +3.** `"POST /webhooks/sms/twilio"`, `"POST /webhooks/sms/twilio-status"` and `"POST /webhooks/email/sns"`, each with an inline `#:` comment (the r17 precedent).
- The comment block (`:167-177` at `main`): "the two provider webhooks" becomes "five provider webhooks: two unsigned sandbox routes, closed while the real wire is on, and three signed".
- The docstring's count of unprobed POSTs (`:71-73`): five at r17 → **eight**.
- Exactly one digest moves in `tools/stranger_sources.json`. The ceremony is unchanged from v2 §4.

**Before any real SMS account is switched on (his act), all of these must hold:**
- SMS-1 has landed;
- U5 has landed, with the status route;
- canon's B-13 storm damper, its own unit and not mine, has landed;
- U6 has landed;
- ruling 136's question is answered.

**Ledger words** (redrafts of v2 §7):
- **G-I-1g:** "[adapter] The Twilio adapter behind `SmsAdapter` (`packages.spine.notify.sms::TwilioSms`), sending a status-callback address with every message; witnessed only against local fakes; what an accept records is the send path's (ruling 161); nothing is sent until the founder's switch (138); activation his (85, 136, 138)".
- **G-I-2g:** "[signature] The signed Twilio webhooks — inbound texts (`route:POST /webhooks/sms/twilio`) and the carrier's status reports (`route:POST /webhooks/sms/twilio-status`, the only road for an SMS to `gateway_accepted`, ruling 161) — every received parameter in the HMAC-SHA1 signature, a fixed 403 that writes nothing, stated answer bounds, the unsigned sandbox route closed while live; witnessed on locally signed requests".
- Whether the status route earns its own ledger row is the hand's call. INV-4749 notes that no row exists today.

## E2. The timer shuts the live TLS socket (door A1; the hand's decision)

**Measured by me** (`tls_trickle2.py`): `http.client` over a pre-connected TLS socket to `127.0.0.1`, a fixed per-operation timeout of 0.5 s, a total of 1.0 s, and a server trickling 1 byte every 0.1 s for 6 s.
- The timer holding the raw socket (v2's shape) gave `ConnectionResetError elapsed 6.16s timer=['fired', 'OSError']`.
- The timer re-pointed to the `SSLSocket` before the handshake gave `BrokenPipeError elapsed 1.01s timer=['fired']`.

**§1.1 steps 2–3 are replaced by:**
- `live = [raw]`, with a lock. The timer, armed before `raw.connect`, sets `fired` and calls `live[0].shutdown(SHUT_RDWR)` under the lock.
- `raw.settimeout(connect_seconds)`, then `raw.connect(addr)`.
- For TLS: `tls = ctx.wrap_socket(raw, server_hostname=host, do_handshake_on_connect=False)`. Under the lock, re-point `live[0] = tls`; if `fired` is already set, raise `SendRefused` ("no connection within {total}s").
- `tls.settimeout(connect_seconds)`, then `tls.do_handshake()`. Any failure → `SendRefused`, since no application byte has left.
- **The read phase has an explicit per-operation timeout:** `sock.settimeout(min(read_seconds, remaining))`, with `read_seconds = 5.0` (provisional). The timer remains the total bound.
- Then attach to `http.client` (`conn.sock = live[0]`) and continue as v2. The name-resolution ceiling is still named as it was.

**Test-only TLS.** `post_bounded` and each adapter accept `tls_context=` **only when `host == "127.0.0.1"`**; anything else → `ValueError`. A real host always gets `ssl.create_default_context()`.

**W22 (U1, isolated): "a trickling TLS provider holds the worker past its promise".** Against a `wire_fakes` TLS server (a probe-style self-signed certificate made in the test's temporary directory) trickling 1 byte every 0.1 s, `post_bounded(total_seconds=1.0, tls_context=ctx)` raises `SendAmbiguous` within 2.0 s monotonic.
- **σ:** hold the raw socket (no re-point). Measured shape: 6 s.
- It joins W6, which covers the plain-HTTP stall. About 2 s.

## E3. W0, broadened (door A2; the hand's decision)

**The rule.** Flag any Python `str` constant (docstrings and f-string parts included) and any non-comment shell line containing a token equal to `.env`, beginning `.env.`, or equal to `.envrc`. Tokens are split on whitespace and `/ \ " ' = ; : , ( ) [ ] { } | & $ < >` and backtick. Also flag any import whose top name is `dotenv`. The scope is `git ls-files` of `*.py` and `*.sh` under `packages/`, `tools/`, `evals/` and `scripts/`.

**Measured** (`w0_broad.py`), everything flagged:
- `open('.env')`, `Path(REPO, '.env').read_text()`, `(Path(REPO) / '.env').read_text()`;
- `p = os.path.join(REPO, '.env')` + `open(p)`, `ENV = REPO / '.env'` + `ENV.read_text()`;
- `from dotenv …`, a `subprocess.run` shell string, `open(f'{REPO}/.env.local')`;
- `. "$REPO/.env"`, `source .env`, `export $(grep -v '^#' .env | xargs)`;
- **the fire's own `KEY="$(sed -n 's/^FIREWORKS_API_KEY=//p' .env)"`**;
- a `read` loop `< .env`, and `env $(cat .env) …`.

**The ceiling, stated.** Missed by design: `'.e' + 'nv'`, a path read from an environment variable, and comments. W0 catches honest mistakes, not an adversary.

**The tree, measured.** Nine files are flagged, and the witness pins exactly this set, keyed by path plus anchor, never by line:

| file | anchor | kind |
|---|---|---|
| `evals/tranche/run62.sh` | line 60, the loader | **removed by U0 (D-14)** |
| `evals/tranche/probe_dag.py` | module docstring (`:30`, `:32`) | **rewritten by U0**: "the key, placed in your own shell's environment" |
| `tools/session.py` | `NEVER_OPEN_SUBSTR` | exception, non-loading |
| `tools/archmap.py` | `_WALLED` (`:48`) | exception, non-loading |
| `packages/spine/tests/test_archmap.py` | the walled-paths tuple (`:191`) | exception |
| `packages/spine/tests/test_session_tool.py` | `TestWalls.test_guard_refuses_every_wall_relative_and_absolute` | exception |
| `packages/spine/tests/test_fictional_register.py` | its three docstrings (starting `:277`, `:314`, `:449`) | exception |
| `packages/spine/tests/test_model_routing.py` | module docstring | exception |
| `packages/spine/tests/test_openai_adapter.py` | `test_the_RE_MINTED_provider_…` docstring (`:221`) | exception |

**Pinning and control.** The witness asserts that the flagged set equals the seven exceptions exactly: a new mention or a vanished one both redden it, as journey 1's `SESSIONLESS` does. The can-it-fail control (PR-17) plants in-memory sources: each loader shape above is flagged, and each exception's shape passes only under its anchor.

**First red:** `run62.sh` and `probe_dag.py`, flagged before U0's edit. **σ:** delete the shell rule.

**The fire's text** is kept only on the activation sheet (`exchange/`, markdown), never as a script under the scanned directories.

## E4. W11 split, and the ceiling's clock (door A3; the hand's decision)

**Two fresh classes, each with its own `start_db()`**, about +18 s:
- `TsaCeiling`: top up to exactly 99 for the current UTC day, assert the count, then the 100th request fails and the second authority receives 0.
- `TsaCeilingRace`: the advisory-lock race.

**`_take_a_stamp`, restated:**
1. `SELECT pg_advisory_xact_lock(hashtextextended('spine.tsa_requests', 0))`.
2. `SELECT clock_timestamp()` → `t`.
3. Count rows with `requested_at >= date_trunc('day', t AT TIME ZONE 'UTC') AT TIME ZONE 'UTC'`.
4. Read `max(requested_at)` for the authority.
5. `INSERT (authority, requested_at) VALUES (…, t)`.
6. COMMIT, then POST.

A request that waits across 00:00 UTC is counted and stamped in the day it leaves. The column's `DEFAULT now()` stays for any other writer.

## E5. SNS: blocking steps in the threadpool (door A4)

The async route does only step 1 (the switch) and step 2 (the streamed body). Steps 3–9 become one synchronous function, `email._sns_handle(body_bytes, config) -> (status, payload)`, called as `await asyncio.wait_for(run_in_threadpool(_sns_handle, …), 10.0)`, with a timeout → 503.

The door measured locally that `wait_for` bounds `run_in_threadpool` (anyio 4.14.2, starlette 1.3.1). CI's versions are not established; W14's certificate-stall leg is the witness.

## E6. The activation sheet, drafted per adapter (door A5; the hand's decision)

**Which process reads which variable:**

| process | reads |
|---|---|
| **API** (`python3 -m uvicorn packages.spine.api.app:app`), at import | `SPINE_SMS_WIRE`, `SPINE_TWILIO_AUTH_TOKEN`, `SPINE_TWILIO_WEBHOOK_URL`, `SPINE_TWILIO_STATUS_URL`, `SPINE_EMAIL_WIRE`, `SPINE_SES_REGION`, `SPINE_SES_TOPIC_ARN` |
| **API**, per request (existing) | `SPINE_DATABASE_URL`, `SPINE_TENANT_ID`, `SPINE_SESSION_SECRET` |
| **Worker** (`python3 -m packages.spine.worker`) | `SPINE_SMS_WIRE`, `SPINE_TWILIO_ACCOUNT_SID`, `SPINE_TWILIO_AUTH_TOKEN`, `SPINE_TWILIO_FROM`, `SPINE_TWILIO_STATUS_URL`, `SPINE_EMAIL_WIRE`, `SPINE_SES_REGION`, `SPINE_SES_ACCESS_KEY_ID`, `SPINE_SES_SECRET_ACCESS_KEY`, `SPINE_SES_FROM`, `SPINE_SES_RECIPIENT`, `SPINE_TSA_SIGNER`, `SPINE_TSA_CA`, `SPINE_PAGE_BASE_URL`, `SPINE_SESSION_SECRET`, `SPINE_DATABASE_URL`, `SPINE_TENANT_ID`; `FIREWORKS_API_KEY` for the mind's fire only |

**How his shell puts values in.**
- In a terminal of his own, never the hand's: `set -a; . ./.env; set +a`. This loads every line into that shell only. It needs `.env` to be plain `NAME=value` lines, with a value containing spaces quoted.
- Every process started from that shell inherits the values. Each run removes what it must not carry with `env -u NAME …`.
- **No product code reads `.env`; U0's witness proves it.** Ruling 97's "read by the application process" is met by the process environment his shell fills.

**SES (his; after U3, U5 and U6).** Steps 0–5 of the current sheet §1 (account, domain, DKIM, the verified recipient, a narrow IAM user), then:
6. Create an SNS topic, and run `aws sns set-topic-attributes --topic-arn <topic> --attribute-name SignatureVersion --attribute-value 2` (R-0 row 222, [V]). Point the identity's bounce, complaint and delivery feedback notifications at the topic (general knowledge).
7. Write the `.env` lines: `SPINE_EMAIL_WIRE=ses`, the six `SPINE_SES_*`, `SPINE_PAGE_BASE_URL` and `SPINE_SESSION_SECRET`.
8. Start the API from his shell with `env -u FIREWORKS_API_KEY python3 -m uvicorn packages.spine.api.app:app --port 8000`. A half-configured value refuses the start.
9. Prove the unsigned door is closed: `curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8000/webhooks/email/events -H 'content-type: application/json' -d '{"provider_ref":"x","event":"delivery"}'` must print `404`.
10. Subscribe `https://<his public host>/webhooks/email/sns` to the topic. The route confirms the subscription itself, and the console must then show it Confirmed.
11. The rehearsal (F-1): after one fictional urgent notice is approved by a seat, run `env -u FIREWORKS_API_KEY -u SPINE_SMS_WIRE -u SPINE_TSA_SIGNER python3 -m packages.spine.worker --once`. The boot line names the `ses-sandbox` wire, and one fictional message arrives in his inbox.

Words he hands back: "the SES domain is verified", "the SES values are in place".

**Twilio (his; after SMS-1, U1, U5, U6, B-13's damper, and ruling 136's answer).** Steps 1–5 of the current sheet §7, then:
6. In Twilio's console, set the messaging webhook URL to exactly `SPINE_TWILIO_WEBHOOK_URL` (https, no port, no query), method POST. Choose Twilio's own opt-out behaviour per F-3.
7. Write the `.env` lines: `SPINE_TWILIO_ACCOUNT_SID`, `SPINE_TWILIO_AUTH_TOKEN`, `SPINE_TWILIO_FROM` (E.164), `SPINE_TWILIO_WEBHOOK_URL`, `SPINE_TWILIO_STATUS_URL` and `SPINE_PAGE_BASE_URL`. Add `SPINE_SMS_WIRE=twilio` **only on his separate word**.
8. Start the API. Prove `/webhooks/sms/inbound` answers `404`, with the curl form of step 9 above.
9. Send one text from his own verified phone; the TwiML reply arrives.

Words he hands back: "the Twilio number is verified", "the switch is on".

**Timestamps (his; after the stack, with U4 inside it, and U6).**
1. Place the pin file his F-5 choice names, and run F-6's check.
2. Write the `.env` lines `SPINE_TSA_SIGNER=production` and `SPINE_TSA_CA=<path>`, with `SPINE_LOCAL_TSA_DIR` unset.
3. Start the worker. The boot line names the production signer.

**The mind.** As v2 §1.7, with the fire's dry run by the hand and the fire by him.

## E7. The [Q] hedge carried (door A6)

- D-12, §2, G-I-1g and F-9 now read: "Twilio's page, as R-0 quotes it [Q] (a summary model's quotation, not byte-verified), says 429 requests 'aren't processed and are safe to retry'."
- The one retry is built on that quotation. U1's door byte-verifies it before landing where it can; otherwise the code comment and G-I-1g state the hedge.
- The `sid` pattern is [Q] as well. A mismatch fails safe to `outcome_ambiguous`.

## E8. F-5 and F-6, reworded (door A7)

The founder's list below carries these changes:
- (d) **sets aside ruling 139's second authority** for as long as it stands.
- The https question's basis is given: R-0's http-only reading is [Q]. The charter's https endpoint is the one the chartered act posts to (`tsa.py:43`, used at `:246-249`), and its recorded Sectigo token verifies. That this token came through the https endpoint is inferred; no log shows it.
- Both checks name **an OpenSSL 3 binary.** On macOS `/usr/bin/openssl` is LibreSSL; my measurements used `/opt/homebrew/bin/openssl`, version 3.6.3.
- Option (b)'s command is written out in full.

## E9. Ownership and bases (door A9; the hand's decision)

**`packages/spine/tests/wire_fakes.py` is U1's alone.** It holds only the generic loopback server (plain HTTP or test-only TLS, with answer/stall/refuse/die/trickle behaviours). Each provider's fake lives in its own witness module:
- the SES fake in `test_wire_ses.py` (U3);
- the two local authorities in `test_wire_tsa.py` (U4);
- the SNS certificate server and the Twilio callback signer in the modules U5 extends.

No unit after U1 edits `wire_fakes.py`.

**U5's timing.** U5 is built now. **It is rebased onto `main` after the stack lands and after SMS-1, before its doors.** Its `SESSIONLESS` edit (23 → 26), the docstring count (five → eight), the comment block, and the digest are all made at that tip.

## E10. Vectors and the SNS route (door A10; the hand's decision)

- **KV-A1 is never committed in any form a secret scanner reads.** The AWS documentation example key id and secret are assembled at run time from fragments, as `test_corpus.py:164`'s `_LEAK_PHONE = "415" + "-555-" + "2671"` is, so the key-id prefix never appears whole in the tree. **D-7 now says so.**
- **The SNS validator route closes if no third-party validator accepts an injected fetcher.** It is never pointed at AWS. G-I-4g keeps its hedge, "no provider-published vector exists", until an independent check is recorded.
- **"TopicArn equal" means exactly one value:**
  - the envelope is parsed with `object_pairs_hook` refusing duplicate keys (the precedent is `triage/handoff_fake.py::_pairs:48-54`) → 403;
  - `TopicArn` must equal the configured value exactly;
  - in the SubscribeURL, `parse_qs(…, strict_parsing=True)["TopicArn"] == [arn]`: exactly one value.

## E11. Minor items (door A11)

**Sectigo's spacing skip gets its own sentence:** "sectigo asks 15 s between requests; the anchor waits for the next beat". It no longer reads as "no authority answered".

**The 300 s backoff is lost on restart,** said plainly. A crash-looping worker re-asks DigiCert at every restart, bounded only by the ceiling and by Sectigo's spacing.

**SNS mappings:**
- A signed Notification whose `Message` is not JSON (a hand-published test) is treated as an unknown type: 200, counted.
- The SubscribeURL GET: 2xx → 200; AWS 4xx → **400** (permanent; logged "subscription confirmation refused by AWS (HTTP n)"; the subscription stays pending); transport failure or 5xx → 503.

**The URL rule is one rule.** At import and on the sheet, `SPINE_TWILIO_WEBHOOK_URL` and `SPINE_TWILIO_STATUS_URL` must each be https with an exact host, no port, no userinfo, no query and no fragment.

## E12. PII-1 sequencing (the hand's note)

The cured guard admits `+1NPA55501xx` and `+1555015x` (door 4751 measured). Two of my units carry those shapes:
- U1: W9's echoed number, and the living loop's `EP` values it reads;
- U5: W2's `From` of `+12025550151`.

**U1 and U5 land after PII-1.** U0, U2, U3 and U4 carry no such fixture.

## E13. The cut, as it now stands

1. **U0,** the fourth guard: first, on lane M.
2. **U1** and **U2**, side by side, on lane M. U1 lands after PII-1.
3. After U1: **U3** on lane M, and **U4** on lane S under D-1 A.
4. **U5,** the three signed webhooks: built after U1 and U3; rebased and landed after the stack, SMS-1 and PII-1.
5. **U6:** after the stack.

**Changes to the "done" lines:**
- U5's pin line reads 23 → 26 with one digest moved.
- W21 and W22 join the lists.
- W0's pinned set is the seven exceptions.
- `test_wire_tsa` carries three database classes: the walk, the ceiling, the race.

**Seconds, estimated.** Five module names, placed as in v2 §5: `test_wire_mind` S2, `test_wire_ses` S3, `test_wire_tsa` S4, `test_wire_twilio` S5, `test_wire_zero_dotenv` S6. Per module:

| module | about |
|---|---|
| `test_wire_zero_dotenv` | 1 s |
| `test_wire_twilio` | 65 s (+W21, +W22) |
| `test_wire_ses` | 55 s |
| `test_wire_tsa` | 99 s |
| `test_wire_mind` | 65 s |

## What goes to the founder (as it now stands)

Nothing below is decided by the plan. The build proceeds meanwhile on the lawful default named in each item. No real provider is contacted, and no credential is held by anything the hand runs.

**F-1 · Who presses the button for the first real email?**
- Ruling 97 let the hand send one fictional email to his verified address. Ruling 138, later, made every activation his own act.
- **First:** he runs the prepared command himself (E6, SES step 11), and the hand reads the result.
- **Second:** the hand runs it after he says "the SES domain is verified".
- **Meanwhile:** everything is built on fakes.

**F-2 · How does the test email reach only him, and what does the record say?**
- The adapter sends every email to his one verified address, never to the fictional person's, at most once per run, and records the wire as "ses-sandbox". His real address never enters the platform's data.
- **First:** as described. **Second:** the same, but recorded as plain "ses", which overstates what happened.
- **Meanwhile:** built as the first.

**F-3 · When Twilio is switched on: to whom, how replies work, and what must exist first.**
- **His ruling 161 means a text counts as reached only when the carrier reports it delivered.** Before any real SMS account is switched on, four things must exist:
  - the send-path change (SMS-1);
  - the carrier-report route (in U5);
  - canon's storm damper;
  - his answer to ruling 136's question.
- **His choices:**
  - (a) texts go to the real numbers on each notice, or (b) only to his own verified phone;
  - replies ride Twilio's answer to our webhook;
  - whether Twilio's own STOP handling is on;
  - whether to close the replay hole, where a recorded signed "START" replayed after someone's STOP silently re-subscribes them. Closing it needs a small database change that refuses repeated message ids.
- **First:** (a), with the replay fix. **Second:** (b) for the first pilot.
- **Meanwhile:** the adapter and all three signed routes are built. Nothing sends until his switch.

**F-4 · What does "100 stamps a day" count?**
- **Draft:** at most 100 requests to either timestamp service per UTC day (by the database's clock, read when each request leaves), across all campuses, failed requests included.
- Sectigo is asked at most once every 15 seconds, as its pages ask ([Q]).
- If both services are down, the 100 could be spent in about 4 hours with the planned back-off, or about 25 minutes without it (the back-off is lost if the process restarts). Proofs then wait until midnight UTC.
- The builder will report how many stamps one report's whole life uses.
- **First:** as drafted. **Second:** count only stamps obtained, per campus.
- **Meanwhile:** built as drafted; he ratifies it weekly.

**F-5 · How should Sectigo's stamps be trusted?**
- **The problem.** On this machine, measured with OpenSSL 3.6.3, Sectigo's token fails ordinary verification when only Sectigo's own time-stamping root is trusted. The token itself names a copy of that root signed by a broader authority, USERTrust.
- **Options:**
  - (a) Trust DigiCert's root plus USERTrust. Everything verifies with no code change, but any timestamp signer USERTrust vouches for would also be accepted, which is wider than "exactly two authorities".
  - (b) Trust only Sectigo's own root, and change the checkers to handle it. This touches `packages/spine/proof/verify.py`, which the held verifier fix also changes. That fix is now being finished under his ruling 162, so this option waits behind it.
  - (c) Trust Sectigo's root as USERTrust signed it, with a flag change in every checker (the same files).
  - (d) DigiCert only for now. **This sets aside the second authority of his ruling 139** for as long as it stands.
- **Also for him:** Sectigo's pages list only an `http://` address (R-0's [Q] reading). His charter names `https://`, the address the chartered act posts to (`tsa.py:43`, used at `:246-249`), and the recorded Sectigo token from that act verifies. That it came through https is inferred; no log shows it. Should the charter change?
- **First:** (a) or (b), his choice of trust width; (d) only as a stop-gap. **Second:** (d) until the held fix lands, then (b).
- **Meanwhile:** the signer asks DigiCert first and Sectigo second. Where Sectigo fails verification the proof waits: safe, one request spent.

**F-6 · The trusted-roots file he places, and how he checks it.** Both checks need an OpenSSL 3 binary; on a Mac that is `/opt/homebrew/bin/openssl`, not `/usr/bin/openssl`.
- **For option (a):** the file holds "DigiCert Trusted Root G4" and "USERTrust RSA Certification Authority". For each of `digicert` and `sectigo`:

  `env -u SSL_CERT_FILE -u SSL_CERT_DIR /opt/homebrew/bin/openssl ts -verify -digest "$(sed -n '1s/.*= //p' evals/records/tsa/DIGEST.txt)" -in evals/records/tsa/<name>.tsr -CAfile <his file>`

  must print "Verification: OK". Both passed on my machine.
- **For option (b):** the file holds "DigiCert Trusted Root G4" and "Sectigo Public Time Stamping Root R46". Run:

  `env -u SPINE_LOCAL_TSA_DIR SPINE_TSA_CA=<his file> python3 -c "from pathlib import Path; from packages.spine.proof import tsa; d = Path('evals/records/tsa/DIGEST.txt').read_text().split('=')[1].strip(); [print(n, tsa.verify(Path(f'evals/records/tsa/{n}.tsr'), d).splitlines()[0]) for n, _ in tsa.AUTHORITIES]"`

  It must print `digicert path: ts-verify` and `sectigo path: cms-verify + imprint-bytes …`. Both passed on my machine.
- **First:** he places the file himself. **Second:** the hand commits the two public roots for his approval.

**F-7 · Guarding against paid runs he did not start.**
- Today the AI provider key alone switches the real model on (his ruling C3-1a).
- **The guards:**
  - a new test that no code loads the `.env` file;
  - the hand strips keys from every process it starts;
  - a boot line that only says the model is live, and prevents nothing.
- The old tranche script `evals/tranche/run62.sh` does load `.env`. The plan changes it to require the key to be already in his own shell, so his fire command changes by one line.
- **First:** keep the key as the switch, with these guards. **Second:** also require a per-run flag on every paid run, which narrows his earlier ruling.

**F-8 · Words a real person will read, to seat before any real wire.**
- **No new sentences.** The existing SMS replies (STOP, START, HELP, "received", the 911 redirect, and the standing safety line sent if the platform is slow) and the email opt-out lines become real words to real people.
- Seat or reword them before activation. **Meanwhile** they stay as written, on fakes.

**F-9 · Numbers for his weekly ratification (provisional):**
- 5 s to connect, 5 s per read and 20 s total per provider request;
- 10 s for the platform to answer Twilio or SNS;
- one Twilio retry after 1 s on its "too many requests" answer ([Q]);
- 64 KiB and 1 MiB inbound size caps;
- the 100-a-day ceiling;
- Sectigo's 15 s spacing;
- a 5-minute pause before re-asking a failed timestamp service.

"One email per run" is his own ruling (97), not provisional.

---

## What I could not verify

- **Every [Q] Twilio quotation, byte for byte:** 429's "aren't processed"; the `sid` pattern; the 15 s webhook bound and whether it applies to Messaging; the status-callback transport and its 204 answer. Also Twilio's retry behaviour for status callbacks, and whether Twilio signs status callbacks exactly as it signs inbound texts. The security page says all webhooks; that is not re-read by me.
- **Whether shutting down an `SSLSocket` from another thread cuts a stalled handshake.** It is measured for a trickle only. A stall that sends no handshake bytes was ended by the per-operation timeout in my probe, not by the timer.
- **SMS-1's placement** (r17 or `main`), its decision on `(sms, failed, gateway_accepted)`, and its landing date.
- **B-13's damper unit** (not mine; not read).
- **Unchanged from v2 §9:** the SigV4 service name and the location of SES's error word; the SNS certificate-issuer check; whether a real SubscriptionConfirmation follows the topic's `SignatureVersion`; the pin results under `-queryfile` and under CI's OpenSSL.
- **The `wait_for` bound under CI's anyio and starlette versions.**
- **Every seconds figure, σ and first red.** Nothing was run.

## Closure

- My scratch worktree was re-created at `aec4670b` and removed with `git worktree remove --force`, rc 0; it showed 0 status lines before removal, and `worktree list | grep -c 4730` → 0.
- No container, database, network, `gh`, push, stash or `cd`.
- Written only under `<S>/4730/probe/`: `tls_trickle.py`, `tls_trickle2.py`, `w0_broad.py`, and `lo.crt`/`lo.key`, a self-signed loopback certificate for `127.0.0.1` made for the probe.
- No key value was printed. AWS's example pair is referred to only by R-0's vector name.

**Clock** (`date`, machine clock): `Wed Sep 30 22:46:52 IST 2026` (17:16:52 UTC). Started at 22:41:07 IST.
