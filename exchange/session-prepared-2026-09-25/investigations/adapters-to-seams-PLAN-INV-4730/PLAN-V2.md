*Saved by the orchestrator from investigator 4730 (adapters plan v2)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# THE PLAN v2 — the four real-provider adapters, built to their seams (rulings 138, 139, 143). Investigator 4730

The four units:
- **AD-1/AD-2:** the Twilio adapter and its signed inbound route.
- **AD-3/AD-4:** the SES adapter and its SNS-signed inbound route.
- **PF-1:** the production RFC-3161 signer.
- **MD-1:** the real mind, witnessed in a running process.

v2 replaces v1 whole. It answers door 4743's refusal (B1, B2), its advisories A1–A18, the R-0 record (investigator 4744), and the hand's decisions. Where the door or R-0 is wrong by the bytes, v2 says so with evidence.

**Migrations, stated first.**
- **PF-1 needs one (`01NN`) under my first recommendation.** It is a global, insert-only ledger of requests to the timestamp authorities, and it is what lets the daily ceiling and Sectigo's spacing survive a restart (§6 D-1).
- None of the other units needs a migration.
- **MD-1 still changes no product file.**

## What changed since v1, and why

| # | v1 said | v2 says | why |
|---|---|---|---|
| 1 | One guard line at the top of each sandbox handler; the signed route calls that handler "whole" | **A route-level dependency on each sandbox route's decorator.** The handler bodies are unedited, and both signed routes call the plain handlers through the threadpool (§1.3, §1.5) | B1. The door's replica showed the signed route answering 404. My replica of the cure (`<S>/4730/probe/b1.py`), measured: `ON signed sms -> 200`, `ON sandbox sms valid -> 404`, `ON sandbox sms invalid (extra field) -> 404`, `ON signed sns delivery -> 200`. The door's sabotage (guard back in the body) gives `ON signed sms -> 404`. |
| 2 | "The fourteen bound files: none changes" | **The inbound unit changes one bound file**, journey 1's `SESSIONLESS` pin (+2 routes). That owes the ruling-123 ceremony, and **both routes land in ONE landing** (§4, §8) | B2. The pin is at `test_journey_1_member_reports.py:178-190`, asserted at `:512`. It holds 22 entries at `main` and 23 at r17 `d3c31be4`, where the ride-back already re-bound it (`tools/stranger_sources.json`: one digest moved). |
| 3 | SNS: host "exactly `sns.{region}.amazonaws.com`"; certificate fetched before verification; any refusal 403 | Cheap refusals first. One exact URL rule for the certificate URL and SubscribeURL alike, with a bounded cache and one named fetch function. **Transient causes answer 503; forged or foreign envelopes answer 403.** Unknown event types get 200 and are counted. The route is bounded inside SNS's ~15 s (§1.5) | A1, A2, and R-0 items 16–19. The rule was measured against every door trick (`<S>/4730/probe/urls.py`): the documented URLs pass and each trick is refused. |
| 4 | `parse_qsl` defaults; str compare; cap after read | `keep_blank_values=True`; **bytes** compare; the cap is enforced while streaming; the route states a 10 s bound (§1.3) | A3 and R-0 item 6 ("this MUST include all received parameters"). Measured: the default parse drops `FromCity=`/`ToCity=`, and a str compare raises `TypeError` on non-ASCII. |
| 5 | Replay: "a second report" | **A replayed START after a STOP reverses consent.** Named in §2 and taken to the founder (F-3) | A4 |
| 6 | Per-request 503 when half-configured | **The API refuses to START** (its switch config is frozen at import), and the sheet proves the unsigned route is 404 before any webhook is pointed | A5 |
| 7 | Watchdog after connect | **The timer is armed before the TCP connect and holds the raw socket.** Name resolution is the one named ceiling (§1.1) | A6 |
| 8 | "A failed or outcome_ambiguous row is handled by the existing last inch" | **False at `main`.** An ambiguous-only person "is dropped PERMANENTLY" (`restore_reach.py:98`). D-3's rationale holds only once IF-2 v4's `outcome_unknown` task has landed, and WIRE-SEL is sequenced after it | A7; C `PLAN-V4.md:642-662, 711, 776` |
| 9 | Replies verified against `pin_path`; "any failure" caught | **Pin bytes read at boot,** written per call. The exact exceptions caught are named, and the tripwire's `RuntimeError` propagates. One consistent authorities rule (§1.6) | A8 |
| 10 | F-6 named the self-signed R46 as Sectigo's root | **The self-signed R46 is exactly the pin that fails.** Why, established offline: the token's ESS attribute names the *cross-signed* R46. Three measured options go to him (F-5, F-6) | A9, and my own probes (§0.3) |
| 11 | Ceiling witness "99 rows inserted" | **The ceiling runs in its own fresh class:** top up to exactly 99 for the database's current UTC day, and assert it. Stamps per walked card are measured by the unit. The outage burn is named | A10, A11 |
| 12 | Three paid-fire guards | **A fourth guard is its own first unit (U0).** Measured, the door's census missed a real loader: **`evals/tranche/run62.sh:60` runs `set -a; . "$REPO/.env"; set +a`** (§0.6) | A12; my census |
| 13 | A fire command that would not fire on REHEARSAL's stand-up | **A stand-up step seats the tenant's timezone.** The dry run's line, the card bound (≤ 10) and the per-card cost are stated | A13 (`window.py:40-43`; `0075:73`; `worker.py:339`) |
| 14 | Unnamed variables, undrafted sheet lines | **Every variable is named per process, every activation drafted,** and how HIS shell puts values in is said | A14 |
| 15 | WIRE-SEL "after IF-2 has landed on main" | **After the stack lands on main.** Ruling 150 ratified the three texts, so the stack is free to land (§8) | A15; ruling 150 |
| 16 | Dispatch gate `sms or email` unwitnessed with the handoff fake | **WIRE-SEL witnesses the GovernedHandoffFake + email combination, and the organ still says SMS is unconfigured** | A16 |
| 17 | `build_call`'s rule copied | Literal `127.0.0.1` only. `urllib.request` is forbidden in new code. No-database classes carry no `.connect(` | A17 |
| 18 | `test_wire_*` × 4 | **Five modules.** The guard is named `test_wire_zero_dotenv` so the one module with no database lands on S6 (§5) | measured `partition()` |
| 19 | 5xx → ambiguous only | Plus **Twilio 429: one retry after 1 s, inside the same deadline** (Twilio: "aren't processed and are safe to retry"). SES 429 → failed | R-0 item 4 |
| 20 | Sectigo unspaced | **At most one request per 15 s** (Sectigo's own guidance), counted in the ledger | R-0 item 22 |
| 21 | Ref "printable ≤ 64" | Twilio `sid` must match `^(SM\|MM)[0-9a-fA-F]{32}$`, else ambiguous | R-0 item 2 |
| 22 | — | G-1 and G-2 are named as dependencies only (§7), not designed | the hand's instruction |

**Where I found the door or R-0 wrong by the bytes:**
- **Door (b):** "No product, tool or eval code loads a `.env`" is false. See `evals/tranche/run62.sh:60` above.
- **Door A12:** the named exception `crucible/check_census.py` lies outside the four scanned directories, so it needs no exception. The real exception candidate is `run62.sh`.
- **R-0 item 20 / D-7:** R-0 is right that the scanner cannot see E.164 numbers. Committing KV-T1 is still refused, by the repository's fictional-data law rather than the scanner: `+18005551212` and `+14158675310` are outside `555-01xx`.
- **Otherwise I re-ran every result I rest on, and all of them reproduced:**
  - KV-T1 → `L/OH5YylLD5NRKLltdqwSvS0BnU=` and KV-A1 → both `True` (`<S>/4730/probe/vectors.py`);
  - the pin table;
  - G-1;
  - the partition.

## Basis

**Tips.**
- `origin/main` `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, read in my own detached worktree, since removed.
- r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`, read through `git show`/`diff`/`ls-tree` only: 16 commits over main, migration 0128, journey 1's pin 23, anchors ALWAYS 106 / RLS 64 (`test_migrations.py:1731,1737` there), access matrix 85 (`:254` there).
- C at `6f5db3c3`.

**Read whole:**
- the door's report;
- R-0;
- rulings 150–156 (C `RULINGS_2026-09-30.md:220-265`);
- the send-crash v4 and Errata 1 at the cited ranges.

**Effort.** As my definition sets; not changed.

**Probes.** Offline only, under `<S>/4730/probe/`:
- `b1.py`: the FastAPI replica (FastAPI 0.141.1 locally, the pinned version);
- `vectors.py`, `urls.py`;
- the pin runs `pin-*.txt`, and ESS reads `sectigo-cms.txt`, `r46cross.pem`, `cross*.txt`;
- `r17_modules.txt`.

No network, no container, no database, no test module, no key value printed.

## §0 What exists

### 0.1 Seams and callers

As v1 §0.1, re-verified:
- `SmsAdapter` (`sms.py:36`, `send(endpoint, body, client_ref)`) and `EmailAdapter` (`email.py:48`, with `subject`).
- The one caller is `send.py::_drive_queued` (`:1020-1045`): `SendRefused` → `failed`, `SendAmbiguous` → `outcome_ambiguous`. `detail=str(exc)` is sealed into the chain (`_move:248-251`), and any other exception class leaves the row `sending`.
- The fakes: **29 `def send(self` in 18 test files; 23 `wire = "fake"`, 1 `"governed_handoff_fake"`.** None speaks HTTP.
- `test_send_worker.py`'s `Dies` class is at `:330`; its raise is at `:334`. This corrects v1.

### 0.2 The last inch at `main`

- `restore_reach.py:98`: "an ordinary person with one ambiguous leg is dropped PERMANENTLY".
- `:64-67`: "NOT ruled".
- `_CLOSED` (`:262-265`) counts `failed` and lapsed clocks, never `outcome_ambiguous`.
- IF-2 v4 builds ruling 131's task:
  - `_CLOSED` counts `outcome_ambiguous`;
  - the reason `outcome_unknown` is added;
  - the task opens in the same beat;
  - `SEND_AMBIGUOUS_AFTER_SECONDS = 60` (C `PLAN-V4.md:652-658, 711`).

### 0.3 The anchor seam, and the trust anchors

As v1 §0.3 (`checkpoint_card:165`; `assemble_signer:2142-2232`; `_seal:1220-1251`; `_checkpoint_over:1260-1305`; `tsa.AUTHORITIES:37-44`). No `.crt/.pem/.cer` is tracked.

**Measured, on OpenSSL 3.6.3 (`/opt/homebrew/bin/openssl`).** The form is plain `openssl ts -verify -digest <recorded> -in evals/records/tsa/<a>.tsr -CAfile <pin>`, with `SSL_CERT_DIR`/`SSL_CERT_FILE` unset. It is the form `anchor.verify_token` and `proof/verify._token_refusal` run.

| pin | DigiCert | Sectigo |
|---|---|---|
| G4 self | OK | FAILED (unable to get local issuer) |
| R46 self | FAILED | **FAILED (ess cert id not found)** |
| USERTrust | FAILED | OK |
| {G4, USERTrust} | OK | **OK** |
| {G4, R46 self} | OK | **FAILED (ess cert id not found)** |
| cross-signed R46, plain | — | FAILED (unable to get issuer) |
| cross-signed R46, `-partial_chain` | — | **OK** |

`tsa.verify` (the composed path) passes both tokens with {G4, R46 self}: Sectigo by "cms-verify + imprint-bytes". It also passes both with {G4, USERTrust}, both by path one.

**Why, established offline.**
- Sectigo's token carries the v1 attribute `id-smime-aa-signingCertificate` (`1.2.840.113549.1.9.16.2.12`), listing three SHA-1 certificate IDs: `E97818A9…` (signer R37), `65C32869…` (CA R41) and `853D632D…`.
- `853D632D…` is the **cross-signed** R46, issued by USERTrust.
- The self-signed R46 hashes to `52421AEA…`, which is **not in the list**.
- So a verifier anchored at the self-signed R46 builds a chain that the token's own attribute does not name.
- The OpenSSL-internals reading is an inference consistent with every row above.

### 0.4 The mind

The wiring exists (`worker.py:2407-2411` → `assemble_understanding` → `build_call(host=None, tls=True)`). Journey 4 pins that on a campus with a timezone the only gap is the key (`test_journey_4_maintainer_recovers.py:274`).

**On a migration-only REHEARSAL stand-up the fire does not fire:**
- `window.py:40-43` returns "the tenant carries no timezone";
- `0075:73` adds the column with no seed;
- the ratified `campus_window` row is global (`window.py:46-47`, 0119).

`CARDS_PER_BEAT = 10` (`worker.py:339`). The pending-card filter is `c.base IN ('received', 'understanding')` (`worker.py:473-474`).

### 0.5 Inbound routes and the census

- `sms_inbound:704` (JSON; validation handler identity check `app.py:76`) and `email_events:831` (ESP_EVENTS `:310-311`).
- Journey 1's census comes from `test_console_route_guard._resolved:180`. `_is_gated:279-304` is true only if `require_operator` is in the dependency tree, so **a route-level guard dependency keeps the sandbox route session-less and moves no pin.**
- The pin's comment block is `:167-177`; the docstring counts the unprobed POSTs at `:71-73` ("for those four"; r17 made it five).

### 0.6 Paid-fire exposure: what can put the funded key into a process

- **Loaders, measured by `git grep` over the tracked tree under `packages tools scripts evals`** (excluding `evals/records`, and excluding `os.environ`):
  - `evals/tranche/run62.sh:60` `set -a; . "$REPO/.env"; set +a` (**code**);
  - `evals/tranche/probe_dag.py:32` (a docstring instructing it).
- **Non-loading mentions:** `tools/session.py:130` (the never-open list), and test fixtures that pass `.env` to guards (`test_archmap.py:191`, `test_session_tool.py:372`, `test_fictional_register.py:291`).
- **Live-when-keyed entry points under `evals/tranche/`:** `run_tranche.py:485` (`assemble_understanding`), `probe_dag.py:112` (`build_call` with no host), `canary62.py:92` (reads the key) and `run62.sh`. Their own headers say "MIND-RUNS ARE HELD" (`run_tranche.py:13`, `run62.sh:5-7`).
- The tripwire covers in-process code only (`tests/__init__.py:64-83`). Children get allowlisted environments (the door lists them).

### 0.7 What the providers document

R-0, re-checked against these points:
- **Twilio:**
  - create is `POST /2010-04-01/Accounts/{sid}/Messages.json`, Basic auth, form, 201, `sid` `^(SM|MM)[0-9a-fA-F]{32}$`;
  - 429 is "safe to retry";
  - inbound is form-encoded, and its signature is the documented HMAC-SHA1 over URL + sorted parameters, "MUST include all received parameters";
  - the webhook's total timeout defaults to 15000 ms (connection-overrides page; whether that binds Messaging is not established);
  - TwiML `text/xml`.
- **SES v2:**
  - `POST /v2/email/outbound-emails`, JSON, 200 `MessageId`;
  - a retry after a 5xx or timeout "may" duplicate;
  - the SigV4 service name `ses` is not established from any API page;
  - the error name's wire location is not established.
- **SNS:**
  - default `text/plain`, changeable, so the route does not key on it;
  - the string to sign is byte-sorted `Key\nValue\n`, with `Subject` only if present and `SubscribeURL`/`Token` for confirmations, then one trailing newline and escapes decoded;
  - version 1 is SHA1 and version 2 SHA256, topics default to 1;
  - 5xx/429 are retryable and everything else is permanent; ~15 s timeout; 3 retries 20 s apart;
  - **no provider-published signature vector exists.**
- **Sectigo:** documented at `http://timestamp.sectigo.com` only, "15 seconds or more between each one". The charter names `https` (`TSA_CHARTER.md:12`, `tsa.py:43`).

## §1 The design

### 1.1 One bounded request

`notify/provider.py::post_bounded(*, host, port, tls, method, path, body, headers, connect_seconds, total_seconds) -> (status, body_bytes)`. Standard library only, and **`urllib.request` is forbidden** in new code: it honours proxy variables and redirects.

1. `t0 = monotonic()`; `infos = socket.getaddrinfo(host, port, type=SOCK_STREAM)`.
   - **Name resolution is the one named ceiling.** It is bounded only by the operating system's resolver (the glibc default is `timeout:5 attempts:2` per nameserver; general knowledge, not established per deployment).
   - A literal `127.0.0.1` resolves locally.
2. Create the socket and **arm a `threading.Timer(total_seconds - (monotonic()-t0))` that holds this raw socket**. On firing it sets a flag and calls `shutdown(SHUT_RDWR)`.
   - `sock.settimeout(connect_seconds)`; `sock.connect(addr)`.
   - For TLS, wrap with `ssl.create_default_context()`, `server_hostname=host`.
   - **Any `OSError` here → `SendRefused("no connection (<Class>)")`**: no application byte has left.
3. Attach the socket to an `http.client.HTTPConnection(host, port)` as `conn.sock`, then `request`, `getresponse`, and `read(MAX+1)` with `MAX = 64 KiB`.
   - **`OSError`/`http.client.HTTPException` after `request()` begins → `SendAmbiguous`**: "no answer within {total}s" when the flag is set, else "the connection failed after the request (<Class>)".
4. Cancel the timer in `finally`.
   - Nothing catches `Exception`, so the test tripwire's `RuntimeError` (raised from `socket.connect`) propagates.
   - No redirect is followed. There is no retry, except Twilio's one 429 retry, which sits inside the same deadline (§1.2).

**Placement.** `notify/provider.py`, beside `SendRefused`/`SendAmbiguous` (the boundary vocabulary). `store/anchor.py` importing from `notify/` is accepted: it is the first such import, and there is no layering rule in the tree.

**Error text sealed:**
- `"<provider> http <status>"`, plus a code token: Twilio's integer `code`, or for AWS a `[A-Za-z]{1,64}` word read from the `x-amzn-ErrorType` header or the JSON `__type`/`code` (whichever exists; neither location is documented).
- **Never the provider's message text.** SES's sandbox refusal names addresses (R-0 item 13), and Twilio's messages can echo numbers.

**Witness overrides.** `host="127.0.0.1"` exactly, then plain HTTP; any other value → `ValueError` before any socket. No environment variable redirects anything.

### 1.2 AD-1: `notify/sms.py::TwilioSms`, `wire = "twilio"`

- **Constructor:** `(account_sid, auth_token, from_number, *, host=None, port=None, connect_seconds=5.0, total_seconds=20.0)`. The two numbers are provisional; the total holds across everything after name resolution, so it is under IF-2's 60 s.
- **The request:** `POST /2010-04-01/Accounts/{sid}/Messages.json`, Basic `sid:token`, form `To`, `From`, `Body` (R-0 item 1). The Account SID and Auth Token are used instead of an API key because the inbound signature needs the Auth Token anyway: one credential pair.
- **The answer:**
  - 201 with a `sid` matching `^(SM|MM)[0-9a-fA-F]{32}$` → the ref;
  - 2xx otherwise → `SendAmbiguous`;
  - **429 → one retry after a 1 s pause if the deadline allows, else `SendRefused("twilio http 429 code …")`**;
  - other 4xx → `SendRefused`;
  - 5xx → `SendAmbiguous`.
- **Not built:** StatusCallback (DLR). Named.
- **`assemble_sms_wire(env)`:**
  - `SPINE_SMS_WIRE` unset → `(None, "sms (no provider)")`;
  - `twilio` → requires `SPINE_TWILIO_ACCOUNT_SID`, `SPINE_TWILIO_AUTH_TOKEN`, `SPINE_TWILIO_FROM` and `SPINE_PAGE_BASE_URL`, each visible and printable ASCII;
  - any other value, or anything missing → `SystemExit` naming the names only.

### 1.3 AD-2: the signed inbound SMS route (`api/app.py`, `notify/sms.py`)

- **Frozen at import:** `_INBOUND_SMS = sms.inbound_config(os.environ)`.
  - `None` when `SPINE_SMS_WIRE` is unset.
  - `(auth_token_bytes, webhook_url)` when it is `twilio` with `SPINE_TWILIO_AUTH_TOKEN` and `SPINE_TWILIO_WEBHOOK_URL`. The URL must be https, with no port and no fragment.
  - Otherwise `RuntimeError` naming the names. **Import fails, so uvicorn refuses to start (A5).**
- **The guard (B1):** `def _sandbox_sms_open(): if _INBOUND_SMS is not None: raise HTTPException(404)`. It is attached as `dependencies=[Depends(_sandbox_sms_open)]` on `@app.post("/webhooks/sms/inbound", …)`. **The handler body is unedited.**
  - I chose this over a thin wrapper: the wrapper would move the decorator off `sms_inbound` and break `validation_refused`'s identity check (`app.py:76`). The dependency is one keyword and one three-line function.
  - Measured: it runs before body validation (an invalid body → 404), and `_is_gated` does not count it.
- **The route:** `@app.post("/webhooks/sms/twilio") async def twilio_sms(request)`.
  1. `_INBOUND_SMS is None` → 404, before the body is read.
  2. Stream the body with `async for` over `request.stream()`. **Over 64 KiB → 413 immediately.**
  3. `params = parse_qsl(body.decode("utf-8", "strict"), keep_blank_values=True)`. A decode error → the fixed 400.
  4. `expected = base64(HMAC-SHA1(token, url + "".join(k+v for k, v in sorted(params))))`. `hmac.compare_digest(expected, header.encode("latin-1"))`, **as bytes**. A mismatch or missing header → **403 `{"detail": "Invalid request signature."}`**: nothing opened, nothing written; one log line carrying a running refusal count since start, and no content.
  5. `SmsInboundIn(from_number=From, body=Body)`. A `ValidationError` → the fixed 400 (`app.py:76-79`'s sentence).
  6. `out = await asyncio.wait_for(run_in_threadpool(sms_inbound, model), TWILIO_ANSWER_SECONDS)`, where `TWILIO_ANSWER_SECONDS = 10.0` (provisional, under Twilio's documented 15 s).
  7. 200 `text/xml` with `<?xml version="1.0" encoding="UTF-8"?><Response><Message>{escape(out.reply)}</Message></Response>`.
  8. **On the 10 s bound:** answer `<Response><Message>{SMS_SAFETY_LINE}</Message></Response>` (`app.py:233`) and count a log line. The handler thread finishes; the report is still filed or fails as today.
- **Not established:** how repeated keys and ports enter Twilio's signature (R-0). The sheet requires a URL with no port and no query.

### 1.4 AD-3: `notify/email.py::SesEmail`, `wire = "ses-sandbox"` (F-2)

- **Constructor:** `(region, access_key_id, secret_access_key, from_address, recipient, *, host=None, port=None, connect_seconds=5.0, total_seconds=20.0)`. The region's shape `^[a-z]{2}(-[a-z]+)+-\d+$` is checked at assembly.
- **`send` always sends to `recipient`,** never to `endpoint`. At most one message per instance (per process): after a send that did not raise `SendRefused`, later calls raise `SendRefused("not sent: the sandbox allows one message per run (ruling 97)")`.
  - A crash-looping worker sends at most one per restart, bounded by the due email rows. Named (A18).
- **The request:** `POST /v2/email/outbound-emails`, JSON as R-0 item 12, SigV4 over `content-type;host;x-amz-date` with service `ses` (not established from an API page; §9). 200 `MessageId` (1–256 printable) → the ref.
- **429 → `SendRefused`, no retry.** SES documents no "not processed" guarantee, and documents duplicates on retry after a 5xx.
- **`assemble_email_wire(env)`:** `SPINE_EMAIL_WIRE=ses` requires `SPINE_SES_REGION`, `SPINE_SES_ACCESS_KEY_ID`, `SPINE_SES_SECRET_ACCESS_KEY`, `SPINE_SES_FROM`, `SPINE_SES_RECIPIENT`, `SPINE_PAGE_BASE_URL` and `SPINE_SESSION_SECRET` (ruling 116's link must open across processes, `send.py:1310-1320`).
- **Events reach SNS by the identity's feedback notifications** (`notificationType` Bounce/Complaint/Delivery; general knowledge). That needs no configuration set and no further variable (§6 D-4).

### 1.5 AD-4: the SNS-signed inbound route (`api/app.py`, `notify/email.py`)

**Frozen at import:** `_INBOUND_EMAIL = email.inbound_config(os.environ)`. It is `None`, or `(region, topic_arn)` when `SPINE_EMAIL_WIRE=ses` with a valid `SPINE_SES_REGION` and `SPINE_SES_TOPIC_ARN` (`^arn:aws:sns:<region>:\d{12}:[A-Za-z0-9_-]{1,256}$`); otherwise the import fails. `dependencies=[Depends(_sandbox_email_open)]` goes on `/webhooks/email/events`.

`@app.post("/webhooks/email/sns") async def ses_sns(request)`, **in this order, nothing leaving before step 6:**
1. `_INBOUND_EMAIL is None` → 404.
2. Stream the body, cap 1 MiB → 413. SNS's maximum is not established, so the cap is generous. Do not key on Content-Type.
3. `json.loads`; `Type` in {Notification, SubscriptionConfirmation, UnsubscribeConfirmation}; `TopicArn` equal; `SignatureVersion == "2"`; `Signature` base64-decodes. **Any failure → 403** (permanent, correctly: a forged or foreign envelope).
4. `SigningCertURL` passes `aws_url_ok(u, cert=True)`: ASCII, no `\` or whitespace, `scheme == "https"`, `hostname == netloc == f"sns.{region}.amazonaws.com"`, port `None`, no userinfo or fragment, empty query, path `^/SimpleNotificationService-[0-9A-Za-z]{1,64}\.pem$`. Else 403.
5. For confirmations, `SubscribeURL` passes the same host rule, with path `/` and query `Action=ConfirmSubscription` and `TopicArn` equal. Else 403.
6. Certificate: from a cache bounded at 8 entries (oldest dropped; only successful fetches cached), else **`email._aws_get(url)`, the one module-level fetch function and the witness's injection point.** It is `post_bounded(GET, host=hostname, port=443, tls=True, connect 2 s, total 5 s)`.
   - **A transport failure or AWS 5xx → 503** (transient: SNS retries).
   - AWS 4xx → 403.
7. Build the string to sign **exactly as the verification procedure page says**: byte-sorted `Key\nValue\n`; Notification = `Message, MessageId, [Subject if present], Timestamp, TopicArn, Type`; confirmations add `SubscribeURL, Token`; one trailing newline; `json.loads` has already decoded escapes.
   - **The two documentation conflicts no maker may copy:**
     - (a) the confirmation format pages' Signature description omits `SubscribeURL`/`Token`;
     - (b) the page's script lists `Subject` unconditionally, and `jq` prints `null`.
   - Verify with `openssl x509 -pubkey -noout` then `openssl dgst -sha256 -verify` (argument lists, a temporary directory, timeouts). A failure → 403.
   - The documented "issued by Amazon SNS" check is **not built**: its form is not documented. Provenance is the TLS-verified fetch from the exact host. Named.
8. **SubscriptionConfirmation** → `_aws_get(SubscribeURL)` (transient failure → 503) → 200. **UnsubscribeConfirmation** → 200, logged.
9. **Notification:** `msg = json.loads(Message)`; `word = msg.get("eventType") or msg.get("notificationType")`.
   - `Bounce`/`Complaint`/`Delivery` → `await run_in_threadpool(email_events, EmailEventIn(provider_ref=msg["mail"]["messageId"], event=word.lower()))`.
   - **Every other or unknown type (Send, Reject, Open, Click, Rendering Failure, DeliveryDelay, Subscription, or a future word) → 200 and a counted log line naming the type, never the id.**
   - Why 200 and not 422: SNS treats every 4xx except 429 as permanent and drops silently, so 422 buys no retry and no visibility, while our count is visible.
   - Reject is safe unrecorded: the `dispatched` row's own email clock later opens the last inch.
10. The route is wrapped in `asyncio.wait_for(…, 10.0)`, under SNS's ~15 s. On timeout → 503 (retryable), and the thread may still record: `record_dlr` is idempotent (`send.py:1662-1679`).

**Not built:** a Timestamp freshness refusal. SNS may retry for up to 3,600 s, and `record_dlr`'s lawful edges bound a replay. Also not built: ruling 6's hard-bounce suppression (named follow-on).

### 1.6 PF-1: `store/anchor.py::production_signer`

**Signature:** `production_signer(pin_bytes, connect, *, authorities=tsa.AUTHORITIES, connect_seconds=5.0, total_seconds=20.0, spacing=SPACING, backoff_seconds=300.0)`.
- `authorities` must equal `tsa.AUTHORITIES`, or be pairs whose name is in {digicert, sectigo} and whose URL matches `^http://127\.0\.0\.1:\d{1,5}/?$`. Otherwise `ValueError` before any socket (consistent with W8).
- `SPACING = {"digicert": 0, "sectigo": 15}` seconds, from Sectigo's own guidance.

**`sign(query)`, per authority in order:**
1. Skip the authority if it failed in this process within `backoff_seconds` (provisional 300 s; §6 D-15).
2. `_take_a_stamp(connect, name)`, in one transaction on its own autocommit connection:
   - `SELECT pg_advisory_xact_lock(hashtextextended('spine.tsa_requests', 0))`. Advisory, so no table privilege coupling.
   - Count today's rows (`requested_at >= date_trunc('day', now() AT TIME ZONE 'UTC') AT TIME ZONE 'UTC'`), and read `max(requested_at)` for this authority.
   - **Count ≥ `TSA_DAILY_CEILING` (100, provisional) → `ValueError("the day's stamp ceiling is reached …")`**; within the authority's spacing → skip to the next authority.
   - Else INSERT `(authority)` and COMMIT. **Then POST.**
3. `post_bounded` the query (TLS from the URL's scheme; the charter's endpoints are unchanged).
4. 2xx → write `pin_bytes` to a temporary file (the `worker.py:2209-2217` pattern), then `anchor.verify_reply(query, reply, tmp)`. `True` → return the reply.

**Caught per authority:** `SendRefused`, `SendAmbiguous`, a non-2xx status, `verify_reply` returning `False`, and `subprocess.SubprocessError` or `OSError` from the verify step. Never `Exception`: the tripwire's `RuntimeError` propagates, and so does a `psycopg.Error` from the count, before anything is sent.

When all authorities fail → `ValueError("no authority answered with a token the pin verifies")`. `_seal` records it and the anchor waits.

**`assemble_production_signer(env, connect)`:**
- It reads the pin **once, as bytes**, and checks it parses (`openssl x509 -noout`). **There is no trial stamp at boot.**
- It refuses the boot on:
  - a `SPINE_TSA_SIGNER` value other than `production`;
  - `production` with `SPINE_LOCAL_TSA_DIR` also set;
  - `SPINE_TSA_CA` missing or unreadable;
  - a pin with no certificate.

**The migration `01NN`:** `spine.tsa_requests(request_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, authority text NOT NULL CHECK (authority IN ('digicert','sectigo')), requested_at timestamptz NOT NULL DEFAULT now())`. Global; insert-only by an `ENABLE ALWAYS` trigger (the `0105:117-120` precedent).

**The burn, named.**
- With both authorities down and no backoff, one DigiCert request plus one Sectigo request per 30 s beat (Sectigo is spaced at 15 s, and the beat interval is 30 s) spends 100 in about 25 minutes (100 ÷ 2 × 30 s). There is then no stamp until 00:00 UTC.
- With the 300 s backoff: 2 requests per 5 minutes, about 4 h 10 m.
- **Stamps per walked card:** U4 measures and records them (§8). I could not measure them offline.

### 1.7 MD-1

No product change. Two parts.

**1. The witness: `test_wire_mind.py`.** It covers the routed assembly (`model=None`, fireworks, `reasoning_effort="medium"`) through `worker.beat`, against a local OpenAI-compatible streaming fake with four modes: answer, stall, refuse (429), and die (reset mid-stream).

**2. The prepared fire.** The maker drafts it and the hand places it on the sheet.
- **Stand-up:** REHEARSAL §0 ①–② (`REHEARSAL.md:21-42`), then **the campus clock**:
  `docker exec -i libration-rehearsal-pg psql -U postgres -v ON_ERROR_STOP=1 -c "UPDATE spine.tenants SET timezone = 'America/Los_Angeles' WHERE tenant_id = '00000000-0000-4000-8000-000000000001'"`
  (the living loop's own zone, `test_living_loop.py:481-483`).
- **One fictional report:** `curl -s -X POST localhost:8000/api/reports -H 'content-type: application/json' -d '{"content_text":"The east stair light is out in the fictional hall."}'`.
- **The hand's dry run, with no key:**
  - `env -u FIREWORKS_API_KEY -u SPINE_SMS_WIRE -u SPINE_EMAIL_WIRE -u SPINE_TSA_SIGNER SPINE_DATABASE_URL=… SPINE_TENANT_ID=00000000-0000-4000-8000-000000000001 python3 -m packages.spine.worker --once`.
  - It must log exactly `understanding: unconfigured — missing FIREWORKS_API_KEY` (format `worker.py:2095`).
  - And `SELECT count(*) FROM spine.cards WHERE tenant_id = '…0001' AND base IN ('received','understanding')` must return `1`.
- **His fire, in his own terminal:** `FIREWORKS_API_KEY="$(sed -n 's/^FIREWORKS_API_KEY=//p' .env)" env -u SPINE_SMS_WIRE -u SPINE_EMAIL_WIRE -u SPINE_TSA_SIGNER SPINE_DATABASE_URL=… SPINE_TENANT_ID=… python3 -m packages.spine.worker --once`. Nothing is printed.
- **Bound:** at most `min(pending, 10)` cards (`CARDS_PER_BEAT`, `worker.py:339`); the dry run proves pending = 1.
- **Cost:**
  - Measured mean $0.047179 per card: `spend_total_usd` 2.783565 over `cases_run` 59 in `evals/records/the-47-split-2026-08-28.json`. That run's price basis was not established.
  - Output-side ceiling $0.2150 per card: 7 dispatched steps × 2,048 × $15.00/MTok.
  - The input side is not bounded by code.

### 1.8 WIRE-SEL (`worker.py`, after the stack lands)

- `assemble_signer`'s first line delegates to `anchor.assemble_production_signer` when `SPINE_TSA_SIGNER` is set.
- `main` assembles both wires.
  - **With both switches off it prints exactly `worker: wires unconfigured — sms (no provider), email (no provider)`.** The bound files `test_journey_4…:271-272` and `test_living_loop.py:1777-1778` assert it, and `test_worker_seams.py:307` asserts the anchoring line.
  - Otherwise it prints one line per wire.
  - It passes `adapter`/`email_adapter` to `run_forever`.
- In `beat`, the dispatch organ's seam becomes `sms_adapter or email_adapter`. When `sms_adapter is None`, `_dispatch`'s report carries `"unconfigured": "sms (no provider)"` beside its counts. That keeps Contract §5's "the ordinary SMS organ gets no adapter and says so" (`worker.py:1670-1675`) under a GovernedHandoffFake. The `ponytail:` comment at `:1726-1729` is updated.
- Optional (§6 D-9): a boot line "understanding: live — fireworks …, every call metered". **It prevents nothing;** it is visibility only.

## §2 What the machine may not do

- **It never reaches a provider from a test or from any run of the hand's.**
  - The tripwire guards in-process code.
  - The new witnesses spawn no worker child; process-entry legs spy `run_forever` without calling it.
  - No module under `packages/`, `tools/`, `evals/` or `scripts/` loads a `.env` (U0).
  - Every hand-run command against a worker **or any entry point under `evals/tranche/`** is prefixed `env -u FIREWORKS_API_KEY -u SPINE_SMS_WIRE -u SPINE_EMAIL_WIRE -u SPINE_TSA_SIGNER`.
- **It never holds, prints, logs or seals** a credential, number, address, body, subject, signature, SNS token or SubscribeURL, or the provider's free text.
- **It never selects a real wire by default,** and never starts an API process half-configured.
- **It never keeps the unsigned sandbox routes open while a real wire is on.**
- **It never follows a redirect.** It never contacts a host outside the code's list.
- **It never sends email to anyone but the verified recipient, and never more than one message per run.**
- **It never stores a timestamp token the boot-read pin does not verify.** It never exceeds the ceiling, and never asks Sectigo twice within 15 s.
- **It never fires a paid call.**
- **It never retries a send that may have left** (Twilio's 429 is documented as unprocessed).
- **Replay, named and not closed:** a captured signed Twilio request replays. A replayed **START after a member's STOP silently re-opts them in**: a consent reversal. Closing it needs `MessageSid` dedupe, which is a migration (`PROGRAM_2026-09-02.md:22`, D-09) and goes to him (F-3).

## §3 What a person sees

**Recipient.**
- After activation only. SES: only the founder's verified inbox receives anything.
- `gateway_accepted` means Twilio took it. That rests on `send.py:153` and R-0's G-2 (§7).
- **At `main` a person whose only leg ends `outcome_ambiguous` is dropped from the last inch** (`restore_reach.py:98`). Once IF-2 lands, a human reaches them under `outcome_unknown`. That is why WIRE-SEL comes after it.

**Texter** (after activation):
- The TwiML reply carries the existing sentences (`app.py:233-261`; seated status not established, F-8).
- On the route's 10 s bound, only the standing safety line.
- **A signature misconfiguration (a wrong URL or token) refuses every genuine text with 403.** The texter gets nothing, no report is filed, and Twilio logs 11200. **The maintainer sees a running refusal count in the API log.** The sheet's step proving the unsigned route is 404, and one test text from his phone, catch it at activation.

**Operator.** No new screen and no new word; no design door owed.

**Maintainer.** Boot lines (DRAFT — not seated) and log counts:
- inbound signature refusals;
- the Twilio answer bound reached;
- SNS unknown event types;
- SNS transient 503s;
- the TSA ceiling sentence in `errors.chain`.

**Verifier (stranger).**
- `wire: twilio` or `wire: ses-sandbox` appears as raw payload, and no verifier reads it.
- A production token verifies only if the pin covers its chain (F-5, F-6).

## §4 The paths

- **U0:**
  - `packages/spine/tests/test_wire_zero_dotenv.py` (*new*);
  - `evals/tranche/run62.sh` (line 60 replaced by a presence check that exits 2 unless `FIREWORKS_API_KEY` is already set, printing its name and never its value; §6 D-14);
  - `evals/tranche/probe_dag.py:32` (the docstring's run line becomes his-shell wording).
- **U1:** `notify/provider.py` (`post_bounded`), `notify/sms.py` (`TwilioSms`, `assemble_sms_wire`; the docstring's "NOTHING … can reach a phone", `:6-8`, made true and narrower), `packages/spine/tests/wire_fakes.py` (*new*), `test_wire_twilio.py` (*new*), and `ARCHITECTURE_MAP.md` (regenerated).
- **U2:** `test_wire_mind.py` (*new*).
- **U3:** `notify/email.py` (`SesEmail`, SigV4, `assemble_email_wire`), `test_wire_ses.py` (*new*), and the map.
- **U4:** `store/anchor.py`, `test_wire_tsa.py` (*new*), and the map. Under D-1 A it also owns:
  - `db/migrations/01NN_the_stamps_are_counted.sql`;
  - `test_migrations.py`: `GLOBAL_TABLES:56` +1; the ALWAYS anchor +1 from what it reads at integration (104 at main, 106 at r17 `d3c31be4`, 107 after IF-2 per its v4) and its docstring;
  - `test_access_matrix.py:254`: +1 from what it reads (84 at main, 85 at r17) and its message;
  - `db/apply_harness.py::GLOBALS:68-103` +1, with the insert-only refusal witnessed by name.

  **Each is an instrument change under ruling 64:** a register entry, an ordinary door and a bypass door.
- **U5 (inbound, both routes, one landing):**
  - `api/app.py`: the two routes, the two dependencies, the frozen configs, imports;
  - `notify/sms.py`: `inbound_config`, the signature;
  - `notify/email.py`: `inbound_config`, `aws_url_ok`, `_aws_get`, `sns_verified`;
  - legs added to `test_wire_twilio.py` and `test_wire_ses.py`;
  - the map;
  - **the bound file `packages/spine/tests/test_journey_1_member_reports.py`:**
    - `SESSIONLESS` (`:178-190` at main) +2 entries, `"POST /webhooks/sms/twilio"` and `"POST /webhooks/email/sns"`, each with an inline `#:` comment in r17's precedent. The comment names the route, its authenticity check, and what it gives a holder of a member's ids: nothing, since every refusal is a fixed 403/404/413 with no echo;
    - the comment block `:167-177` ("the two provider webhooks" → four: two unsigned sandbox routes closed while the real wire is on, and two signed);
    - the docstring's count at `:71-73` (four at main, five at r17) +2;
  - **`tools/stranger_sources.json`: exactly one digest moved** (journey 1's), equal to the file's sha256 at the landing tip.

  **Owed under rulings 123 and 64:**
  - the named replay's refusal, recorded first;
  - a register entry;
  - an ordinary door;
  - a bypass door answering "does this bind unreviewed bytes or weaken the instrument?";
  - a revert path (`git revert` of the landing);
  - a digest line.
- **U6 (WIRE-SEL):** `worker.py` (§1.8), process-entry legs in the `test_wire_*` modules, one combination leg in `test_governed_handoff.py` (it already builds a GovernedHandoffFake store), and the map. `test_archmap`'s `worker.py` anchors (`test_archmap.py:127`) are checked.

**Incumbent instruments.** As v1, plus:
- journey 1's pin (U5, above);
- `test_console_route_guard` (unchanged: the guard dependency is not `require_operator`);
- `test_suite_integrity:282-351`: every database class calls its own `start_db()` and then `loop.prepare_living_campus(cls)` (`test_walked_reach.py:30-48` precedent); no-database classes carry no `.connect(`.

**Bound files:** only journey 1 changes (U5). **Sealed fifteen:** none. **Canon:** none.

## §5 The witnesses, red first

**Placement, measured with `partition()` at main (the same at r17 `d3c31be4`, 153 modules):**
- Each module alone lands in S2 and moves `test_worker_seams` S2→S3 and `test_writer_order` S3→S4.
- All five together: `test_wire_mind` S2, `test_wire_ses` S3, `test_wire_tsa` S4, `test_wire_twilio` S5, **`test_wire_zero_dotenv` S6** (the one module with no database, beside the S6 giant). This moves `test_worker_seams` S2→S1 and `test_writer_order` S3→S2; the giants stay at S6/S1.
- Re-run `partition()` at each landing tip.

**Seconds, estimated by the program's formula** (18 s per database class, 30 s per CLI journey, 6 s per beat end-to-end, plus waits): zero_dotenv ~1; twilio ~58; ses ~55; tsa ~81 (with its fresh ceiling class); mind ~65. None were measured.

**Common:** no skip, no clock override, no trigger disabling, no `session_replication_role`. Every fake stall holds at most 30 s on an event the cleanup sets. Parameters such as `total_seconds`, `spacing` and `backoff_seconds` are passed small, which is configuration of the unit, not the clock.

**U0**

- **W0: no module the hand runs may load a `.env`.**
  - Failure mode: a loader puts his funded key or credentials into a hand-started process (a paid fire or real send by the hand; rulings 143, 138).
  - Scan: `git ls-files` under `packages/ tools/ evals/ scripts/`, `*.py` and `*.sh`.
  - **Python rule (AST):**
    - (P1) any import of a module whose top name is `dotenv`;
    - (P2) a `Call` to `open`, `io.open`, `codecs.open`, `os.open`, `Path`/`pathlib.Path`/`PurePath`, any `.open`/`.read_text`/`.read_bytes`, `subprocess.run/call/check_call/check_output/Popen`, `os.system` or `os.popen`, whose arguments (searched recursively through `BinOp`, `JoinedStr`, nested `Call` and container literals) contain a `str` constant with a path component equal to `.env` or beginning `.env.`, or containing a shell `. `/`source ` of such a path.
  - **Shell rule (per line, comments stripped):** `(^|[;&|(]\s*)(\.|source)\s+\S*\.env([\s"';]|$)` or `\bcat\s+\S*\.env\b`.
  - **Named exceptions: none** once `run62.sh:60` is changed (D-14; else exactly that one line).
  - **Can-it-fail control (PR-17's rule):** in-memory sources `open(".env")`, `Path(REPO, ".env").read_text()`, `from dotenv import load_dotenv`, `. ./.env`, `source "$REPO/.env"` are each flagged. The fixtures' shape (`guard(p)` over a tuple holding `".env"`) and `NEVER_OPEN_SUBSTR = ("DOSSIER", ".env")` are not flagged.
  - **First red:** `run62.sh:60` is flagged (assertEqual on the offender list, before U0's fix).
  - **σ:** delete the shell rule.
  - Finite: a walk of about 280 files.
  - It joins the carve-out ("guards that are themselves the law") by a dated append.

**U1**

- **W1 (end-to-end): a named human's notice reaches the Twilio wire and each answer is recorded as what it is.**
  - Own `start_db()` + living campus, borrowed helpers.
  - `_beat(wire=TwilioSms(fictional, host="127.0.0.1", port=fake.port, total_seconds=1.0), sign=sign)`, with a `wire_fakes` Twilio fake keyed by `To`:
    - Okafor → 201 `{"sid": "SM" + 32 hex}`;
    - Wren → 400 `{code: 21211, message echoing her number}`;
    - Tam → reset after reading the request;
    - Nadia's STOP keeps her off.
  - **Rows:** Okafor `gateway_accepted` with the sid; Wren `failed` with `twilio http 400 code 21211`; Tam `outcome_ambiguous`; Nadia `endpoint_suppressed`.
  - The fake saw 3 requests with Basic auth, the row's `To`, and `Body` = signed words + her link. `errors == {}`.
  - `_skeptic` is GREEN, and neither the token nor any number appears in a `detail`.
  - **First red:** ImportError of `TwilioSms`.
  - **σ:** 4xx → `SendAmbiguous`.
- **W6 (isolated): a stall holds the worker past IF-2's 60 s promise.** `SendAmbiguous` within 2.0 s monotonic at `total_seconds=1.0`. **σ:** the timer removed.
- **W7 (isolated): process gone.** `SendRefused`, with 0 requests seen. **σ:** a connect failure mapped to ambiguous.
- **W8 (isolated): an override off-loopback would carry the credential away.**
  - `host="localhost"` or `"10.0.0.1"` → `ValueError` (by type; the tripwire would raise `RuntimeError`).
  - Assembly from a full env yields the real host with TLS on, never called.
  - A half-configured env → `SystemExit` naming names without the fictional token.
  - **σ:** the guard removed.
- **W9 (isolated): the provider's text would seal a number.** **σ:** include the message.
- **W12a (isolated): 429 is retried once inside the deadline, then failed.** **σ:** retry removed (the fake sees 1 request, the row is `failed` at the first 429).

**U2**

- **W5 (end-to-end), four legs:**
  - answer: owned card; `ai_runs.provider = fireworks` with model `accounts/fireworks/routers/kimi-k3-us`; requests carry `reasoning_effort: "medium"`, `max_completion_tokens: 2048`, the Bearer header and the path;
  - stall: abstentions, `triage_review`, and the fireworks breaker records;
  - 429: abstentions;
  - reset: truncation.
  - Spend ceiling 0 → 0 connections.
  - **First red:** none by construction (its product exists). Its red is shown under **σ: drop `reasoning_effort` from the OpenAI-compatible body.**

**U3**

- **W3 (end-to-end): `_beat(urgency="urgent", wire=loop.FakeWire(), mail=SesEmail(…, recipient="verified-recipient@example.edu", host, port))`.**
  - `"urgent"` is in `cascade.PARALLEL:78`. Q-38's band (`send.py::_consent_why:254`) sets the fates.
  - Exactly **one** SendEmail: Destination the recipient, never a row address; SigV4 recomputed and equal.
  - One row `dispatched` with `wire: ses-sandbox`; the rest `failed` with the per-run sentence.
  - `_skeptic` GREEN.
  - **First red:** ImportError. **σ:** send to `endpoint`. **σ2:** the one-per-run bound removed.
- **W10a (isolated): KV-A1 (AWS's published Glacier vector) reproduces through `SesEmail`'s SigV4 chain** (D-7). **σ:** reorder the canonical headers.
- **W6/W7/W9 for SES** as for Twilio.

**U4**

- **W4 (end-to-end).** Two local authorities, `_generate_local_tsa(d, name="Fake First")` and `name="Fake Second"`, labelled `digicert`/`sectigo`, served by `wire_fakes` (answering with `local_tsa_signer`). The pin is the two CAs' bytes. `production_signer(pin, connect=…, authorities=((…"http://127.0.0.1:p1"), (…"http://127.0.0.1:p2")), total_seconds=1.0, spacing={"digicert": 0, "sectigo": 2}, backoff_seconds=1.0)`. One report and one beat per leg:
  1. first answers;
  2. first stalls → second;
  3. first 503 → second;
  4. first answers a third authority's token → refused → second;
  5. first resets → second;
  6. both die → no checkpoint, "no authority answered"; after ≥1 s (backoff) and ≥2 s (spacing), first healthy → anchored (retried);
  7. **spacing:** two consecutive needs of second within 2 s → the second waits.
  - Each checkpoint is read back with `verify_token`; `_skeptic(last, bundle)` GREEN.
  - **Stamps per walked card:** a counting wrapper on `anchor.checkpoint_card` over one card's walk from report to resolved; recorded.
  - **First red:** ImportError. **σ:** return without `verify_reply`.
- **W11 (own fresh class, own `start_db()`): the ceiling.**
  - Top up to exactly 99 for the database's current UTC day, assert `count == 99`, and re-read the UTC day after the sign (a changed day re-runs once).
  - First dies (the 100th request) → second receives **0**, and `errors.chain` names the ceiling.
  - **Race:** a second connection holds the advisory lock and inserts the 100th row; the signer's thread blocks, then refuses; 0 requests.
  - **σ:** `>=` → `>`. **σ2:** the lock removed.
- **W12 (isolated): boot.** Each broken env → `SystemExit` naming names; a good env → 0 requests (no trial stamp). **σ:** a trial sign added.

**U5**

Its legs live in modules that exist by then. **First red for every leg:** POST to the new route → 404 (route absent) where 200 is expected.

- **W2 (end-to-end, in `test_wire_twilio`'s class).** `mock.patch.object(app_module, "_INBOUND_SMS", (b"fictional-token", "https://notice.example.edu/webhooks/sms/twilio"))`; fictional E.164 `From` `+12025550151`.
  - (a) Signed `STOP`, with blank `FromCity=` → 200 TwiML with the escaped `SMS_STOP_REPLY`, and the suppression written.
  - (b) A wrong signature → 403, nothing written. A Latin-1 header → 403, not 500.
  - (c) A signed report → a card on `/api/console/queue`.
  - (d) The JSON `/webhooks/sms/inbound` → 404 while on.
  - (e) Off → 404 before the body is read.
  - (f) Body > 64 KiB → 413.
  - (g) `spine.reports` locked by a second connection, with `TWILIO_ANSWER_SECONDS` patched to 0.5 → 200 with the safety line. The lock is then released and the report is filed.
  - **σ (B1):** the guard back inside `sms_inbound` → (a)/(c) 404. **σ (A11):** the `_INBOUND_SMS is None` check removed → (e) 500. **σ:** `keep_blank_values` dropped → (a) 403.
- **W14 (end-to-end, in `test_wire_ses`'s class, after W3's accept).** A local RSA key and certificate. `mock.patch.object(email, "_aws_get", fetch_from_loopback_fake)`.
  - A signed Notification (`notificationType: Bounce`, `mail.messageId` = the id) → 200, and the row reads `failed`.
  - Forged, other `TopicArn`, `SignatureVersion "1"`, or a bad cert URL → 403, unmoved.
  - A certificate fetch stall → **503**, nothing written.
  - `eventType: Open` → 200, counted, nothing written.
  - A signed SubscriptionConfirmation → exactly 1 GET.
  - The JSON route → 404 while on.
  - `_skeptic` GREEN.
  - **σ:** the TopicArn check removed. **σ:** a fetch before the TopicArn check (the fake sees a GET on a forged envelope).
- **W15 (isolated): the URL rule.** The table in `<S>/4730/probe/urls.py` (15 cases). **σ:** compare `netloc` only.
- **W16 (isolated): the string to sign.** Subject absent/present; confirmation fields; escaped `\n`; one trailing newline. **σ:** doc conflict (b) copied (Subject always).

**U6**

- **W18: process entry.** `worker.main(["--once"])` in-process with the switches and fictional values; the spy records seams and **does not call `run_forever`**.
  - Asserts: adapter types, real hosts, TLS; the boot lines; and the byte-identical unconfigured line with switches off.
  - **First red:** the spy sees `adapter=None` (main passes none, `worker.py:2412-2414`).
- **W19:** `beat(adapter=GovernedHandoffFake(…), email_adapter=FakeMail())`: the handoff organ is unchanged, the dispatch report says `"unconfigured": "sms (no provider)"`, and the fake's `send` is never called for ordinary SMS.
  - **First red:** dispatch reports `unconfigured` whole (the gate at `:1733`).

## §6 Decisions for the orchestrator

- **D-1 · Where the ceiling is counted.**
  - (A) The `01NN` ledger: every request counted before it leaves, deployment-wide, survives restarts, carries Sectigo's spacing.
  - (B) Tokens obtained per campus from `spine.checkpoints.issued_at`, with in-process spacing and failure caps.
  - **First: A. Second: B.**
- **D-2 · `post_bounded` in `notify/provider.py`,** owned by U1, the anchor import accepted. **First.** Second: a new neutral module.
- **D-3 · 5xx → ambiguous.** **First.** It is sound once IF-2's task exists, which is why U6 comes after the stack. Second: → failed.
- **D-4 · SNS.**
  - First: the certificate fetched from the one host with a bounded cache; auto-confirm; identity feedback notifications (no configuration set).
  - Second: a pinned PEM that he places, with manual confirmation (no runtime egress; a rotation drops events until he re-places it).
- **D-5 · `SignatureVersion "2"` only.** **First.** Second: also accept "1" (SHA1, the topic default).
- **D-6 · New routes (the hand's decision), one landing.** Both routes land in one landing because:
  - each re-binding is a full ceremony;
  - two landings would also force the stack's own journey-1 re-binding to be redone twice if they cross it;
  - neither route is urgent (activation is his);
  - ruling 155's "single units" is kept: U5 is one unit.

  **Sequence: build now; land after the stack** (the pin goes 23 → 25 once).
- **D-7 · Vectors.**
  - KV-A1 is committed (AWS's documented fictitious example values; no person-data) in W10a.
  - **KV-T1 is not committed:** `+18005551212` and `+14158675310` are outside `555-01xx`. U5's door runs `twilio_signature(b"12345", url, params)` offline and records `L/OH5YylLD5NRKLltdqwSvS0BnU=` in its report.
  - **SNS has no provider vector.** The only independent route: after U5 is built and before its landing door, a different author (a witness maker or door that did not write `sns_verified`), in a scratch environment the orchestrator grants **package-registry access only (never an AWS endpoint)**, runs a maintained third-party SNS message validator. Examples are AWS's PHP `MessageValidator` or the npm `sns-validator`. Whether either accepts a custom certificate fetcher is not established. It runs on the same locally signed envelopes, and must agree with `sns_verified` accept for accept and refuse for refuse.
  - **Until then G-I-4g says:** "witnessed on locally signed envelopes built from one reading of AWS's page; no provider-published vector exists".
  - The first genuine envelope is his subscription confirmation at activation. A refusal there leaves the subscription "pending", which is safe.
- **D-8 · U6 after the stack lands on main** (first). Second: in the r17 queue after IF-2 and U4.
- **D-9 · The mind's live boot line:** include it, said plainly to prevent nothing (first). Second: skip.
- **D-10 · Module names** as in §5.
- **D-11 · A witness maker who is not the builder writes W1, W2, W3 and W14.**
- **D-12 · Twilio 429: one retry inside the deadline** (first). Second: failed, which is a human task.
- **D-13 · The Twilio route's 10 s bound answers the safety line** (first). Second: no bound (Twilio's 15 s; 11200).
- **D-14 · `run62.sh:60`:** replace the loader with a presence check (first; the rule is then exceptionless). Second: name it as the guard's one exception.
- **D-15 · The in-process 300 s per-authority backoff** (first; the burn goes from ~25 min to ~4 h). Second: none.
- **D-16 · Ledger states.**
  - RED when re-worded under ruling 138 (a records act; not a capability claim).
  - AMBER when each unit lands (mechanism named; witness on a local stand-in).
  - GREEN only with an E\* or carve-out witness and a door record.
  - G-I-7g stays WAITS-FOUNDER (143).

## §7 Forks and dependencies

**Dependencies, named and not resolved.**
- **G-1** (the person-data guard cannot see E.164; another investigator's unit). My units add fictional E.164 fixtures shaped `^\+1[2-9]\d{2}55501\d{2}$` (e.g. `+12025550151`).
  - `ALLOWED_PHONE` (`pii.py:68`) already matches that shape (measured). **The cure must admit it** and keep admitting the living loop's `+1555015x`.
  - No ordering constraint otherwise. If the cure lands first and refuses this shape, U5's witness fails loudly.
- **G-2** (canon's SMS accept rung). My words that depend on it:
  - W1's expected `gateway_accepted` for a 201;
  - §3's "gateway_accepted means Twilio took it";
  - the Twilio sheet line;
  - G-I-1g's words.

  All rest on `send.py:153`, which my units do not change.

**Rows, drafted** (the hand moves them, ruling 125):
- **G-I-1g:** "[adapter] The Twilio adapter behind `SmsAdapter` (`packages.spine.notify.sms::TwilioSms`), witnessed only against a local fake that stalls, refuses and dies; nothing is sent until the founder's switch (138); activation — account, toll-free verification and his separate word — is his (85, 136, 138)".
- **G-I-2g:** "[signature] The signed inbound SMS route (`route:POST /webhooks/sms/twilio`): Twilio's form body with every received parameter in the HMAC-SHA1 signature as Twilio documents it, a fixed 403 that writes nothing, a stated 10 s answer bound, and the unsigned sandbox route closed whenever the real wire is on; witnessed on locally signed requests (138)".
- **G-I-3g:** "[adapter] The SES adapter (`packages.spine.notify.email::SesEmail`), SigV4-signed, sending fictional mail only to the one verified recipient and at most one message per run (97); witnessed only against a local fake; activation his (85, 97, 138)".
- **G-I-4g:** "[signature] The SNS-signed email-events route (`route:POST /webhooks/email/sns`): SignatureVersion 2 as AWS documents it, the pinned topic, the exact certificate host, refusals before any fetch, transient causes answered retryable, the unsigned route closed while live; witnessed on locally signed envelopes — no provider-published vector exists".
- **G-I-6g:** "[signer] The production RFC-3161 signer (`packages.spine.store.anchor::production_signer`): DigiCert first, Sectigo second and at most once per 15 s, every token verified against the pin read at boot before storage, under a provisional ceiling of 100 requests a day counted before each leaves (111, 138, 139); witnessed only against local authorities; activation his".
- **Dated lines** for I-1, I-3, I-6 and I-7 (I-7: "until both rows are his" — the rows are his since 0105).
- The tag rule: the maker runs the ledger's test.

**The forks** are written for him in the closing list.

## §8 The cut

**Units:**
- **U0 (the fourth guard): first,** lane M.
- **U1 ∥ U2,** lane M.
- **After U1:**
  - **U3,** lane M;
  - **U4,** lane S under D-1 A (its migration numbered at integration), or lane M under B.
- **U5 after U1 and U3:** built now, landed after the stack. It is the owner of journey 1's pin, and of `app.py` for its hunks (the ride-back's `app.py` hunks at r17 sit at `:29`, `:1070`, `:1315`).
- **U6 after the stack (IF-2 and U4 inside it) has landed,** and after U1 and U3. It is the owner of the `worker.py` hunks.

**Done, per unit:**
- `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.<module> -v`:
  - red commit → `FAILED` with the named first red;
  - build → `OK` with `Ran N`.
- Each σ: diff applied → the named witness red; restored → green.
- `python3 tools/archmap.py --check` → exit 0.
- `git diff --exit-code origin/main --` over the sealed fifteen → 0, and over the bound fourteen → 0 **except U5**, where exactly `test_journey_1_member_reports.py` differs and `tools/stranger_sources.json` differs by one line.
- `python3 -c "import hashlib;print(hashlib.sha256(open('packages/spine/tests/test_journey_1_member_reports.py','rb').read()).hexdigest())"` equals the new digest.
- The re-run `partition()` output.
- **U4:** the measured stamps-per-card figure.
- **U2:** the fire's text, and the hand's dry-run output (exactly the one gap line and a pending count of 1).

## §9 What I could not establish

- The SigV4 service name `ses` for SES v2, and where SES's error name arrives on the wire.
- SNS's certificate issuer check.
- SNS's maximum message size.
- Whether a real SNS SubscriptionConfirmation follows the topic's SignatureVersion.
- How often the certificate rotates.
- Twilio's handling of repeated keys and ports in the signature.
- Whether the 15 s override defaults bind Messaging webhooks.
- **Twilio's own opt-out handling (Advanced Opt-Out) interplay with our TwiML STOP reply and 21610.**
- The operating system resolver's ceiling per deployment.
- The pin results under the `-queryfile` form, under CI's OpenSSL 3.0.13, and for a live Sectigo token today.
- Whether AWS's PHP validator or `sns-validator` accept a custom certificate fetcher.
- Stamps per walked card (the database is needed; U4 measures).
- Every seconds figure, every σ and every first red beyond the ImportErrors (nothing was run).
- SES Subject rules for a multi-line signed body.
- The held unit `4b28f9a3`'s line-level overlap (not opened, as instructed).

---

# WHAT GOES TO THE FOUNDER

Nothing below is decided by the plan. The build proceeds meanwhile on the lawful default named in each item. No real provider is contacted and no credential is held by anything the hand runs.

**F-1 · Who presses the button for the first real email?**
- **Why it is his:** ruling 97 said the hand may send one fictional email to his own verified address once his domain is verified. Ruling 138, later, said every activation is one act of his.
- **First:** he runs the prepared command himself, and the hand reads the result.
- **Second:** the hand runs it after he says "the SES domain is verified".
- **Meanwhile:** everything is built and tested on fakes.

**F-2 · How does the test email reach only him, and what does the record say?**
- **Options:**
  - The adapter sends every email to his one verified address, never to the fictional person's address, at most once per run, and the record names the wire "ses-sandbox". His real address never enters the platform's data.
  - The alternative puts his real address into a fictional person's record.
- **First:** "ses-sandbox". **Second:** the same, but recorded as plain "ses", which overstates what happened.
- **Meanwhile:** built as the first.

**F-3 · When Twilio is switched on, who gets texts, and how do replies work?** This is the question ruling 136 promised to bring back.
- **To whom:**
  - (a) the real numbers on each notice;
  - (b) only his own verified phone, like SES.
- **Replies** ride Twilio's answer to our webhook (TwiML).
- **Also asked:** should Twilio's own STOP handling be on?
- **Also shown:** a recorded, signed "START" message can be replayed after someone texts STOP, silently re-subscribing them. Closing that needs a small database change to refuse repeated message ids.
- **First:** (a) plus TwiML replies, plus the message-id fix. **Second:** (b) for the first pilot.
- **Meanwhile:** the adapter and the signed route are built; nothing sends until his switch.

**F-4 · What does "100 stamps a day" count?**
- **Draft:** at most 100 requests to either timestamp service per day (UTC, by the database's clock), all campuses together, failed requests included.
- **Also stated:**
  - Sectigo is asked at most once every 15 seconds, as it requests.
  - If both services are down, the 100 could be spent in about 4 hours (about 25 minutes without the planned back-off), after which proofs wait until midnight UTC.
  - The builder will report how many stamps one report's whole life uses.
- **First:** as drafted. **Second:** count only stamps actually obtained, per campus.
- **Meanwhile:** built as drafted, ratified weekly (ruling 72).

**F-5 · How should Sectigo's stamps be trusted?**
- **The problem:** on this machine, Sectigo's token fails ordinary verification when we trust Sectigo's own time-stamping root. The token itself names a version of that root signed by a broader authority (USERTrust).
- **Options:**
  - (a) Trust DigiCert's root plus USERTrust. Everything verifies with no code change, but any timestamp signer that USERTrust vouches for would also be accepted: wider than "exactly two authorities".
  - (b) Trust only Sectigo's own root and change the checkers to handle it. That touches `packages/spine/proof/verify.py`, a file the held verifier unit also changes, so it is his under ruling 124.
  - (c) Trust Sectigo's root as signed by USERTrust, with a flag change in every checker (the same files).
  - (d) DigiCert only for now.
- **Also:** Sectigo's own pages list only an `http://` address, while the charter he ruled names `https://`. Should the charter change?
- **First:** (d) until he chooses (b) or (a). **Second:** (a).
- **Meanwhile:** the signer is built with DigiCert first and Sectigo second. Where Sectigo fails verification the proof simply waits: safe, one request spent.

**F-6 · The trusted-roots file he places, and how he checks it.**
- **For option (a):** the file holds "DigiCert Trusted Root G4" and "USERTrust RSA Certification Authority". His check, which passes on this machine: `openssl ts -verify -digest $(sed 's/.*= //' evals/records/tsa/DIGEST.txt) -in evals/records/tsa/<digicert|sectigo>.tsr -CAfile <his file>` → "Verification: OK" for both.
- **For option (b):** the file holds "DigiCert Trusted Root G4" and "Sectigo Public Time Stamping Root R46". His check is the platform's own verifier path: `SPINE_TSA_CA=<his file> python3 -c "…tsa.verify(…)…"` → OK for both.
- **First:** he places the file (no roots committed). **Second:** the hand commits the two public roots for his approval.

**F-7 · Guarding against paid runs he did not start.**
- **Today** the AI provider key alone switches the real model on (his earlier ruling C3-1a).
- **Guards:**
  - a new test proving no code loads the `.env` file;
  - the hand strips keys from every process it starts;
  - a boot line that only says the model is live and prevents nothing.
- **Found:** the old tranche script `evals/tranche/run62.sh` does load `.env`. The plan changes it to require the key already in his own shell, so his fire command changes by one line.
- **First:** keep the key as the switch, with these guards. **Second:** also require a per-run flag on every paid run, which narrows his earlier ruling.

**F-8 · Words a real person will read, to seat before any real wire.**
- **No new sentences.** The existing SMS replies (the STOP, START, HELP and "received" replies, the 911 redirect, and the standing safety line that is sent if the platform is slow) and the email opt-out lines become real words to real people.
- **Seat or reword them before activation.**
- **Meanwhile:** they stay as written, on fakes.

**F-9 · Numbers for weekly ratification (provisional):**
- 5 s to connect and 20 s total per provider request;
- 10 s for the platform to answer Twilio;
- one Twilio retry after 1 s on its "too many requests" answer;
- 64 KiB and 1 MiB inbound size caps;
- the 100-a-day ceiling;
- Sectigo's 15 s spacing;
- a 5-minute pause before re-asking a failed timestamp service.

"One email per run" is his own ruling (97), not provisional.

---

**What I could not verify:** as §9 above.

**Closure.**
- The scratch worktree `<S>/4730/wt` (at `aec4670b`) was removed with `git worktree remove --force`, rc 0, after `git status --porcelain --ignored` printed 0 lines. `worktree list | grep -c 4730` → 0.
- No container, no database, no network, no `gh`, no push, no stash, no `cd`.
- Written only under `<S>/4730/probe/`.
- No key value was printed. AWS's and Twilio's published example values appear only in my probe files, and as quoted from R-0.

**Clock:** `Wed Sep 30 18:39:21 IST 2026` (13:09:21 UTC, `date` / `date -u`).
