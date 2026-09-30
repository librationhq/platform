*Saved by the orchestrator from investigator 4730 (the plan for the four adapters to their seams)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# THE PLAN: the four real-provider adapters built to their seams (rulings 138 and 139). Investigator 4730

The units are AD-1/AD-2 (Twilio), AD-3/AD-4 (SES and SNS), PF-1 (the production RFC-3161 signer) and MD-1 (the real mind in a running process).

**Migrations, as the brief asks, stated first.**
- AD-1, AD-2, AD-3, AD-4 and MD-1 need none.
- **PF-1 needs one (`01NN`) under my first recommendation.** It is a small global, insert-only ledger that counts every request that leaves for a timestamp authority. That count is what lets ruling 139's ceiling survive a restart and bound failed requests too.
- Under my second recommendation (§6 D-1) PF-1 needs no migration. The price is that its count of *failed* requests does not survive a restart.
- **MD-1 needs no change to `worker.py` at all.** The brief and the program both say it does; see Basis item 1.

## Basis

**Tips read.**
- `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, read in my own detached worktree made from W2's object store and removed at the end.
- `claude/r17-integration` = `8255e63d9639cc98abae8853d6a7fb926fc97ed4`, read only through `git -C W2 show/diff` (ride-back hunks, anchors).
- Records checkout C (`~/Work/.libration-platform-worktrees/claude-continuation-20260923`), read only: `PROGRAM-PHASE-1.md` (Parts A, B "Mind wiring and adapters" and PF-1, C, D, E, G), send-crash `PLAN-V3.md` §1.5, and `PRESUMED_RULINGS.md` PR-180 to PR-182.

**Effort.** Run at the effort my agent definition sets; I did not change it (the founder asked for high).

**Rulings read whole.** 138, 139, 143 and the three corrections (`exchange/RULINGS_2026-09-30.md:115-126,148-152,195-214`); 111 (`RULINGS_2026-09-25.md:42-43`); 71, 85 and 97 (`RULINGS_2026-09-24.md:390`, `:838`, `:1352`); `packages/spine/proof/TSA_CHARTER.md` whole.

Ruling 32's own text is **NOT FOUND** in any `exchange/RULINGS_*` on `main`. It is cited as carried by 97 (`RULINGS_2026-09-24.md:1356,1370`), by 138 (`RULINGS_2026-09-30.md:119`) and by `exchange/ACTIVATION_SHEET.md:35`.

**What the brief says that the bytes do not bear out:**
1. **"worker.py (main) — the running process wires no real mind … today (I-7)."** False for the mind.
   - `worker.py:2407-2411` calls `assemble_understanding(conn, window_at=window_at)`.
   - With `model=None` that reads the FOUNDER_RATIFIED route (0105: fireworks `accounts/fireworks/routers/kimi-k3-us`, `db/migrations/0105_the_mind_is_routed_by_ratified_rows.sql:168-175`) and the price (`:177-184`, $3.00 in / $15.00 out per MTok).
   - It then builds `router.build_call(..., host=host, port=port, tls=host is None, reasoning_effort="medium")` (`worker.py:2115-2125`), which is the real registry endpoint `api.fireworks.ai:443` (`router.py:66-68`).
   - The mind is therefore live whenever `FIREWORKS_API_KEY` and a calendar window are present. The rows are his already.
   - True for the wires: `worker.py:2401-2406` prints "wires unconfigured — sms (no provider), email (no provider)" and passes no adapter.
   - True for the TSA: `assemble_signer` builds a local authority only (`worker.py:2186-2190`).
2. **The program's MD-1 "Touches: worker.py (main), understand/router.py"** (C `PROGRAM-PHASE-1.md:683-686`) is not supported. Neither file needs a change for the wiring. What is missing is a witness of the *routed* assembly (§0.4) and the prepared command.
3. **The program's PF-1 "Migration: no"** (`PROGRAM-PHASE-1.md:517-523`) holds only under the weaker ceiling reading (§6 D-1).
4. **`exchange/PROVISIONAL_SETTINGS.md`** is **NOT FOUND** on `main`. The program's Part E and IF-2's `PLAN-V3.md:302` say the same.
5. Two of the brief's own anchors check out:
   - `sms.py:36` `class SmsAdapter(Protocol):` and `sms.py:8` "call anywhere behind this Protocol." are exact.
   - `email.py:48` `class EmailAdapter(Protocol):` is exact.
6. **Found beyond the brief, and it binds the design.** Two bound files assert the worker's boot line byte for byte:
   - `test_journey_4_maintainer_recovers.py:271-272` and `test_living_loop.py:1777-1778`: `"worker: wires unconfigured — sms (no provider), email (no provider)"`.
   - `test_worker_seams.py:307` asserts the anchoring line.
   - Any later `worker.py` selection must print these unchanged when every switch is off, or it re-binds bound files (ruling 123).

**Slip, disclosed.** One command of mine began `cd "$WT" 2>/dev/null;` (a `cd` in a chain) before a read-only `wc -l`. Nothing was written. Every other command used absolute paths.

## §0 What exists

### 0.1 The SMS and email seams, and what callers rely on

**The Protocols.**
- `packages/spine/notify/sms.py::SmsAdapter:36`: `send(self, *, endpoint, body, client_ref) -> str`, "Deliver `body` to `endpoint`; return the provider's message ref. Raise `SendRefused` on a clean refusal, `SendAmbiguous` on a transport death after dispatch" (`:46-50`).
  - `wire: str` is "Declared, never defaulted" (`:37-44`).
- `packages/spine/notify/email.py::EmailAdapter:48`: the same shape plus `subject`. "The returned ref means ACCEPTED, never delivered and never read" (`:54-59`).
- The vocabulary lives in `notify/provider.py:26-31`, one definition, because "`send.py` catches by type" (`:6-10`).

**The one caller.** `notify/send.py::_drive_queued:803`:
- Moves the row `queued → sending` by compare-and-swap in its own transaction (`:1017-1019`, through `_move:164`).
- Then calls `seam.send(...)` with `client_ref=str(delivery_id)` (`:1020-1026`).
- `except SendRefused` → `failed` with `detail=str(exc)` (`:1027-1031`).
- `except SendAmbiguous` → `outcome_ambiguous` with `detail=str(exc)` (`:1032-1036`).
- On a returned ref → `_ACCEPT_STATE[channel]` (`:1043-1045`), where `_ACCEPT_STATE = {"sms": "gateway_accepted", "email": "dispatched"}` (`:153`).

**Consequences for any adapter:**
- **The exception text is sealed into the chain.** `_move` writes `detail` into the `delivery.state_changed` payload (`:248-251`) and into the row. An adapter's exception message must therefore never carry a recipient's number or address, a body, a subject or a credential.
- **Any other exception class propagates** and leaves the row `sending` ("an adapter error that is neither Refused nor Ambiguous propagates; the row is left 'sending', honestly", `test_send_worker.py:324-327`).
  - `mark_ambiguous:1750` sweeps such rows, and "`older_than_seconds` MUST exceed the adapter's slowest possible call" (`:1755-1757`).
  - The worker does not run it today (`worker.py:196-200`).
  - IF-2 plans `SEND_AMBIGUOUS_AFTER_SECONDS = 60`, "and the real adapter always answers sooner" (C `send-crash-recovery-PLAN-INV-4684/PLAN-V3.md:297`). Every adapter's total bound must therefore be strictly under 60 s.
- **Every seam must declare a visible `wire`** or nothing moves (`send.py::_declared_wires:491`). The value is sealed on every move into and out of `sending` (`:1016`, `_move:169-182`). No console or lexicon reads it; it reaches the export only as event payload. By grep, nothing but `send.py:251,508,1016` reads `"wire"`.
- **A due row whose channel has no seam** is "SKIPPED AND COUNTED (`unroutable`) — visible, still queued, driven by the next properly equipped pass" (`:827-831`). `release_deferred` re-selects NULL-clock `queued` rows every pass (`:1175-1176`).
- **The body is the signed words** plus the person's own link: `base = os.environ.get("SPINE_PAGE_BASE_URL", "https://notice.example.edu")` (`:965`).
  - The email subject is the whole signed body: `subject = rendered` (`:972`).
  - Every email gets ruling 116's stop lines (`:1009-1015`, `EMAIL_STOP_LINES:1299`), signed with `SPINE_SESSION_SECRET` or a per-process key (`_stop_key:1310-1320`).
- **The provider's half is `record_dlr:1548`.** It moves by `(channel, status, state)` only on lawful edges, is idempotent on repeats (`:1662-1679`) and refuses late contradictions loudly (`:1651-1661`).
  - The interim bounce posture holds "because `bounceType` arrives with the real SES adapter at wire-gate 2c" (`:1569-1572`).

**Every fake today.**
- Measured by `git grep -n 'def send(self' -- packages/spine/tests`: **29 definitions in 18 test files**.
- Outside tests there are 3: the two Protocols (`sms.py:46`, `email.py:54`) and one product fake, `triage/handoff_fake.py:219`, which always raises `SendRefused` and declares `wire = "governed_handoff_fake"`.
- `REHEARSAL.md` carries 3 more in documentation code blocks.
- Declared wires in tests plus `triage/`: **23 `wire = "fake"` and 1 `"governed_handoff_fake"`** (`git grep -h -o 'wire = "[a-z_-]*"'`).
- Every one is an in-process object that accepts, raises `SendRefused`, raises `SendAmbiguous`, or raises `RuntimeError`. Examples: `test_send_worker.py::FakeAdapter:68` and the inline `Dies:334`; `test_living_loop.py::FakeWire:139`, `FakeMail:156`.
- **None is an HTTP server. None speaks Twilio's or SES's wire. None can stall in time or die mid-response.**
- `worker.beat` routes a `GovernedHandoffFake` away from the SMS organ by exact type (`worker.py:1674-1675`).

**The inbound routes.**
- `api/app.py::sms_inbound:704` takes JSON `SmsInboundIn{from_number, body}` (`:272-292`): "UNAUTHENTICATED IN THE SANDBOX, AND SAID PLAINLY" (`:275`).
  - It answers JSON `SmsInboundOut{reply, disposition, emergency_redirect}` (`:295-298`).
  - Validation refusals are the fixed 400 `"Invalid inbound message."` (`:76-79`).
  - Replies are built from `SMS_SAFETY_LINE:233`, `SMS_EMERGENCY_REDIRECT:238`, `SMS_STOP_REPLY:253`, `SMS_START_REPLY:257` and `SMS_HELP_REPLY:260`.
- `api/app.py::email_events:831` takes `EmailEventIn{provider_ref, event}` (`:314-347`): "THE FULL SNS ENVELOPE IS NOT PARSED HERE" (`:329-334`).
  - It maps `ESP_EVENTS:310-311` (delivery/bounce/complaint).
  - Unknown words get 422; unmatched refs get 200 (the anti-oracle, `:865-870`).

### 0.2 The store's delivery states

`db/migrations/0089_the_accept_moment_stops_moving.sql` is the latest definition of the edge list; no later migration re-states it. It admits, quoted:
- `('queued','sending')`, `('queued','endpoint_suppressed')`;
- `('sending','dispatched')`, `('sending','gateway_accepted')`, `('sending','failed')`, `('sending','outcome_ambiguous')`;
- `('gateway_accepted','carrier_delivered')`, `('gateway_accepted','failed')`, `('gateway_accepted','confirmed_read')`, `('carrier_delivered','confirmed_read')`;
- `('dispatched','gateway_accepted')`, `('dispatched','failed')`, `('dispatched','confirmed_read')`, `('dispatched','outcome_ambiguous')`;
- `OR OLD.state = NEW.state` (`:132-151`).

Anything else raises "the honest-state machine has no such edge" (`:154-157`). No adapter changes this law; every adapter answer lands on one of the `sending →` edges.

### 0.3 The anchor seam

- `store/anchor.py::checkpoint_card:165` takes an injected `sign(query_der) -> token_der`. It signs "OUTSIDE the transaction" (`:197-202`) and INSERTs the leaves and a checkpoint carrying `tsa1_ref` (`:203-214`).
- The docstring: "PRODUCTION injects a signer that sends the query to a TRUSTED THIRD-PARTY … TSA over RFC-3161-HTTP … which TSA is trusted is a FOUNDER/config choice" (`:16-20`).
- `local_tsa_signer:135` is `openssl ts -reply` in-process: it answers and cannot stall, refuse over HTTP or die.
- `worker.py::assemble_signer:2142` wraps it:
  - It verifies each reply against the pin read once at boot, through `anchor.verify_reply` (`:2209-2217`).
  - It trial-signs at boot (`:2220-2231`).
  - "NAMED BUT BROKEN REFUSES THE BOOT" (`:2154-2161`).
- The chain organ `worker.py::_seal:1220` stops at the first refusal and reports `_Partial` with "ValueError: <sign's sentence>" (`:1239-1250`).
- The terminal's `_checkpoint_over:1260` re-verifies stored tokens with `anchor.verify_token` against `trusted_ca_pem` (`:1280-1305`).
- The export carries `tsa1_ref` only (`proof/export.py:118-129`). `spine.checkpoints` has `issued_at timestamptz DEFAULT now()`, `tsa1_ref` and `tsa2_ref` (`0002_sealed_store.sql:241-251`).
- The charter's pair and its egress already exist: `proof/tsa.py::AUTHORITIES:37-44` (DigiCert `http://timestamp.digicert.com`, Sectigo `https://timestamp.sectigo.com`) and `stamp:127-135`, a single `urllib` POST with `Content-Type: application/timestamp-query` and `timeout=30`. Both are used only by the hand-run chartered act (`:224-253`).
- **Pinned trust anchors for DigiCert and Sectigo: NOT FOUND in the repository.** `test_tsa_charter.py:63-65`: "The captures chain to the two ruled PUBLIC authorities' roots, which no pin of the platform's holds". `git ls-files` shows no `*.crt/*.pem/*.cer`.

### 0.4 The mind seam

- `worker.py::Understanding:329`. `call(step, prompt, on_progress)` is built by `router.build_call:162`, whose host override is loopback-only: "build_call's host override is FOR WITNESSES ONLY (loopback)" (`:182-186`). The key is `.strip()`ped because of the header-echo hazard (`:187-190`).
- The spend guard runs in `pipeline.py::_run_pass`: "BEFORE ANY MODEL CALL — THE SPEND CEILING … abstains WHOLE" (`:1634-1665`, `spend_ceiling_reached` at `:1647`). It reads the `ai_spend_ceiling` row (0080) and the per-row ratified price (`spend.py:123-176`).
- The budgets are `first_progress_seconds 6.0`, `card_landing_seconds 4.5` and `hard_timeout_seconds 30.0` (`pipeline.py:95-111`); the breaker opens at `min_samples 4`, with `open_seconds 30.0` (`:126-135`).

**Witnessed today, all on the Anthropic fallback wire:**
- `test_living_loop.py::_assemble:2039-2054` passes an explicit `model=` so the call stays on the Anthropic wire.
- `test_the_ASSEMBLED_MIND_drives_a_BEAT_over_a_REAL_WIRE:2179`, `test_a_DEAD_WIRE_is_recorded_by_the_DURABLE_breaker:2236` and `test_the_SPEND_CEILING_refuses_BEFORE_anything_reaches_the_wire:2266`.
- Client-level stall/die/refuse on the Anthropic adapter: `test_client.py::ClientSeamTest:497-907`.
- The routed OpenAI-compatible wire is witnessed only at the client level (`test_openai_adapter.py::OpenAIWire:318`).
- **The routed production assembly (fireworks, openai_compat, `reasoning_effort="medium"`) is built and never called**: `test_model_routing.py:395`, `test_the_mind_ASSEMBLES_for_the_ROUTED_provider_and_never_calls_it`.

### 0.5 How a running process selects each today

`worker.py::main:2313`:
- The signer comes from `SPINE_LOCAL_TSA_DIR` only (`:2356`).
- The wires: none, and the boot says so (`:2401-2406`).
- The mind: real when its ingredients are present (`:2407-2411`).
- `beat` gates the dispatch organ on the SMS seam alone. The ponytail comment reads "an email-only gate lands with the first campus that has no SMS provider" (`:1726-1733`).
- **Nothing in product code loads `.env`.** The only mention is `tools/session.py:130`'s never-open list.

### 0.6 The incumbent egress guard

- `packages/spine/tests/__init__.py:64-83` (a bound file) arms `socket.socket.connect`/`connect_ex` to raise `RuntimeError("THE TEST SUITE MAY NOT LEAVE THIS MACHINE …")` for any non-loopback address. Its witness is `test_living_loop.py:2127-2159`.
- **It does not reach child processes.** The precedent for children is an allowlisted env: `test_beat_watch.py:52-53`, "no inherited real provider/TSA configuration is available".
- No oracle row scans for network imports. The product egress users are `api/oidc.py:74`, `proof/tsa.py:34` and `understand/client.py:80`.

### 0.7 What the repository records of each provider's wire

| fact an adapter needs | in the repository? |
|---|---|
| RFC-3161 over HTTP: POST `application/timestamp-query`, the two endpoints | **FOUND** `proof/tsa.py:37-44,127-135` |
| Twilio Messages create: URL, auth, form fields, 201 JSON `sid`, error JSON | **NOT FOUND** |
| Twilio inbound: form fields (`From`, `Body`, …), the `X-Twilio-Signature` algorithm, the expected TwiML answer | **NOT FOUND** (only the principle: `WIRE_GATE_CHECKLIST.md:119-127`) |
| SES v2 SendEmail: endpoint, JSON body, SigV4 service name, 200 `MessageId`, error type | **NOT FOUND** (only the permission `ses:SendEmail`, `ACTIVATION_SHEET.md:60`) |
| SNS HTTP(S) delivery: content type, envelope fields, string-to-sign order, `SignatureVersion`, `SigningCertURL` host, `SubscribeURL` | **NOT FOUND** |
| SES event JSON: `eventType`/`notificationType`, `mail.messageId`, `bounce.bounceType` | **NOT FOUND** (only the event words, `app.py:310-311`) |
| the OpenAI-compatible stream shape | **FOUND** as client predicates (`client.py:387-487`) and a documented-frames fake (`test_openai_adapter.py:318-415`) |

Every NOT FOUND line must be read from the provider's public documentation before a maker builds (§6 D-7). Where §1 names a shape below it is **general knowledge, not verified today**, and marked (gk).

## §1 The design

### 1.1 Common to the four

**One bounded request, reused** by AD-1, AD-3, AD-4 and PF-1: `post_bounded(...)` in `packages/spine/notify/provider.py`. Rung 2: `router.build_call` is the precedent for the override, `understand/client.py::stream_call:509-678` for the bounded read.
- Signature: `post_bounded(*, host, port, tls, method, path, body, headers, connect_seconds, total_seconds) -> (status, body_bytes)`. Standard library only (`http.client`, `threading`).
- `conn.connect()` runs under `connect_seconds`. **Any `OSError`/`http.client.HTTPException` there raises `SendRefused(f"could not connect ({type(exc).__name__})")`**: no application byte has left.
- Then `conn.sock.settimeout(total_seconds + 5)` (the clamp lesson, `client.py:542-545`) and a `threading.Timer(total_seconds, …)` that does `sock.shutdown(SHUT_RDWR)` and sets a flag. This is `client._Watchdog`'s act (`:246-260`) without its progress window, which request/response calls do not need.
- **Any `OSError`/`HTTPException` after `request()` begins raises `SendAmbiguous`**: "the provider did not answer within {total}s" when the flag is set, else `f"the connection failed after the request ({cls})"`.
- The response is read with `resp.read(MAX + 1)`, `MAX = 64 KiB`.
- **It catches only `(OSError, http.client.HTTPException)`, never `Exception`.** The tripwire's `RuntimeError` must propagate: that is what makes an egress mistake visible in a witness.
- No retry. No redirect is followed (`http.client` follows none).

**Error mapping, per adapter.**
- A 2xx with a readable id → return the id.
- A 2xx without one → `SendAmbiguous("accepted status, unreadable answer")`.
- 4xx → `SendRefused(f"<provider> http {status}[ code <token>]")`. The token is the provider's error code only: an integer for Twilio, `[A-Za-z]{1,64}` for AWS. **Never the provider's message text**, which can echo the recipient's number or address.
- 5xx → `SendAmbiguous(f"<provider> http {status}")`. See §6 D-3.

**Logging law.**
- **Never logged or sealed:** a number, an address, a body, a subject, a credential, a signature header, the SNS `Token`/`SubscribeURL`, or the provider's free text.
- **Logged:** the provider's name, the HTTP status, the code token, the exception class, and the names (never values) of missing variables.

**Selection and activation law.** Each real wire has **one explicit switch that only he sets**. Credentials alone never select a wire; that makes his activation-sheet step "the values are in place" separate from "send".
- SMS: `SPINE_SMS_WIRE`, whose only accepted value is `twilio`.
- Email: `SPINE_EMAIL_WIRE`, only `ses`.
- Signer: `SPINE_TSA_SIGNER`, only `production`.
- The mind keeps its existing law: the key's presence (C3-1a, `worker.py:1914-1928`; see §7 F-7).

Assembly functions live beside each adapter, in `(thing, reason)` shape like `assemble_signer`:
- `sms.assemble_sms_wire(env)`, `email.assemble_email_wire(env)`, `anchor.assemble_production_signer(env, connect)`.
- Switch unset → `(None, <today's words>)`.
- Switch set to any other value → `SystemExit` naming the variable and the one accepted value.
- Switch set with a required variable missing, invisible (`reasons.has_visible_character`) or containing a control character → `SystemExit` naming the missing **names**. This is the header-echo lesson, `router.py:187-190`.
- A real SMS or email wire also refuses to start with `SPINE_PAGE_BASE_URL` unset; the default is the fictional `https://notice.example.edu`, `send.py:965`.
- A real email wire also refuses to start with `SPINE_SESSION_SECRET` unset; otherwise ruling 116's link dies across processes, `send.py:1310-1320`.

**Witness redirect.** Each adapter takes an optional `host`/`port` override, **loopback-only and then plain HTTP** (`tls = host is None`). This is the door-proven `build_call` precedent (`router.py:182-186`) and it adds no environment variable. The assembly functions never pass it.

### 1.2 AD-1: the Twilio adapter (`notify/sms.py`)

`class TwilioSms` with `wire = "twilio"` (the word `sms.py:39-40` already reserves).
- **Configuration.** Constructor `(account_sid, auth_token, from_number, *, host=None, port=None, connect_seconds=5.0, total_seconds=20.0)`. The two numbers are provisional (ruling 72) and must stay under IF-2's 60 s.
- **The request (gk).** `send(endpoint, body, client_ref)` →
  - `POST /2010-04-01/Accounts/{sid}/Messages.json` to `api.twilio.com:443`;
  - HTTP Basic `sid:token`;
  - form `To=endpoint&From=from_number&Body=body`.
- **The answer.** 201 JSON `sid` → the ref (a non-empty printable string of at most 64 characters). Anything else follows §1.1.
- **No idempotency key.** Canon: "no major messaging API accepts idempotency keys" (`ARCHITECTURE.md:812-813`). One row is one handoff because of the store's compare-and-swap, and the adapter never retries.
- `client_ref` is not sent.

**Not built here, named:**
- Twilio's `StatusCallback` and the SMS DLR route. `send.py:47-49` says it "lands with the real Twilio adapter"; it is owned by no row of this unit.
- A retry on 429.

### 1.3 AD-2: inbound Twilio (`notify/sms.py` and `api/app.py`)

- **The signature helper.** `sms.twilio_signature(token, url, params) -> str`: base64 of HMAC-SHA1(token, url + concatenation of each sorted key followed by its value) (gk; recorded in R-0).
- **The route.** A **new** route `POST /webhooks/sms/twilio`, `async def twilio_sms(request)` in `app.py`:
  1. If `SPINE_SMS_WIRE != "twilio"` → 404, before the body is read.
  2. If the auth token or `SPINE_TWILIO_WEBHOOK_URL` is missing → 503 with a fixed body; the log names the missing names.
  3. Read the raw body, at most 64 KiB (else 400). **Parse with `urllib.parse.parse_qsl`**: FastAPI's `Form` needs `python-multipart`, which the sealed `packages/spine/pyproject.toml` does not declare (its dependencies are `psycopg[binary]`, `fastapi`, `uvicorn` and `procrastinate`).
  4. Compare `X-Twilio-Signature` with `hmac.compare_digest` against `twilio_signature(token, SPINE_TWILIO_WEBHOOK_URL, params)`. The URL is the configured public one, never reconstructed, because a proxy changes scheme and host. A mismatch or absence → **403 `{"detail": "Invalid request signature."}`**. Nothing is opened, written or sealed, and one warning line carries no content.
  5. Build `SmsInboundIn(from_number=From, body=Body)`. A `pydantic.ValidationError` → the same fixed 400 as `app.py:76-79`.
  6. `out = await run_in_threadpool(sms_inbound, model)`, reusing the handler whole with no edit inside it.
  7. Answer `200 text/xml`: `<Response><Message>{escape(out.reply)}</Message></Response>` (`xml.sax.saxutils.escape`). See §7 F-3.
- **The one guard line.** The first line of `sms_inbound` returns 404 when `SPINE_SMS_WIRE == "twilio"`, so a live campus has exactly one inbound SMS door and it is signed.
- **Replay** of a signed request files a second report. This is today's behaviour: dedupe on `MessageSid` needs a migration (`exchange/PROGRAM_2026-09-02.md:22`, D-09). Named, not built.

### 1.4 AD-3: the SES adapter (`notify/email.py`)

`class SesEmail`, `wire = "ses-sandbox"` (§7 F-2; `email.py:49-51` reserves `"ses"`).
- **Configuration.** `(region, access_key_id, secret_access_key, from_address, recipient, *, host=None, port=None, connect_seconds=5.0, total_seconds=20.0)`.
- **Ruling 97, in code.** `send(endpoint, subject, body, client_ref)` ignores `endpoint` and **always** sends to `recipient`, the one verified address from the environment. The fictional row's address never leaves; his address never enters the store.
- **At most one message per adapter instance** (one `--once` run is one rehearsal): after one send that did not raise `SendRefused`, every later call raises `SendRefused("not sent: the sandbox allows one message per run (ruling 97)")` before any byte leaves.
- **The request (gk).** `POST /v2/email/outbound-emails` to `email.{region}.amazonaws.com`, JSON `{FromEmailAddress, Destination{ToAddresses:[recipient]}, Content{Simple{Subject{Data,Charset:"UTF-8"}, Body{Text{Data,Charset}}}}}`.
  - Signed with SigV4, service `ses`, in about 30 lines of `hmac`/`hashlib`.
  - 200 `MessageId` → the ref, matched later by `record_dlr` on `receipt_ref`.
- The variables are named `SPINE_SES_*`, not `AWS_*`, so an ambient administrator profile is never picked up (`infra/README.md:26` names that hazard).

### 1.5 AD-4: SNS signature validation (`notify/email.py` and `api/app.py`)

**A new route `POST /webhooks/email/sns`:**
1. If `SPINE_EMAIL_WIRE != "ses"` → 404.
2. Read the raw body, at most 256 KiB, then `json.loads` (SNS posts `text/plain` (gk), so the pydantic JSON body cannot be used).
3. `email.sns_verified(envelope, topic_arn, region)`. **Any refusal → 403 with a fixed body, nothing written.** It requires:
   - `Type` in {Notification, SubscriptionConfirmation, UnsubscribeConfirmation};
   - `TopicArn == SPINE_SES_TOPIC_ARN`. A valid AWS signature proves only that *some* SNS topic sent it; anyone can point a topic at the endpoint.
   - `SignatureVersion == "2"` (SHA256withRSA; §6 D-5);
   - `SigningCertURL` over https, host exactly `sns.{region}.amazonaws.com`, path ending `.pem`;
   - the certificate fetched through `post_bounded` (GET) and cached per process by URL;
   - the canonical string built in the documented field order (gk; R-0), verified with `openssl dgst -sha256 -verify` on the certificate's public key. Argument lists, a temporary directory and timeouts, following `anchor.py:22-25`: there is no `cryptography` package (`tsa.py:15-16`).
4. **SubscriptionConfirmation** → one GET to `SubscribeURL` under the same host rule (§6 D-4), then 200. The token and URL are never logged.
5. **Notification** → `json.loads(Message)`; word = `eventType` or `notificationType`, lowercased; `provider_ref = mail.messageId`; then `email_events(EmailEventIn(provider_ref=…, event=…))` called directly. That reuses the anti-oracle, the 422 for unknown words, and `record_dlr`.
6. **One guard line** at the top of `email_events`: 404 when `SPINE_EMAIL_WIRE == "ses"`.

**Not built, named:** ruling 6 of 2026-08-11's hard-bounce suppression. The `bounceType` evidence now arrives, but the unit's row does not carry it (`send.py:1564-1573`).

### 1.6 PF-1: the production signer (`store/anchor.py`)

`production_signer(pin_path, connect, *, authorities=tsa.AUTHORITIES, connect_seconds=5.0, total_seconds=20.0)` returns `sign(query_der) -> token_der` with `sign.pin = <pin bytes>`, which the terminal needs (`worker.py:2378`).
- **Order.** For each authority in order (DigiCert, then Sectigo; ruling 139):
  1. **Count the request first:** `_take_a_stamp(connect)`.
  2. `post_bounded` the DER query with `Content-Type: application/timestamp-query`.
  3. **Verify the reply with the existing `anchor.verify_reply(query, reply, pin_path)` before returning it.** That is the same check `assemble_signer` makes and the same acceptance the terminal's `verify_token` applies, so a stored token is always sealable.
  4. Any failure moves to the next authority.
- **When both fail** → `ValueError("no authority answered with a token the pin verifies")`. `_seal` records it in `errors["chain"]`, the card stays unanchored and is retried next beat (`worker.py:1239-1250`). **Nothing is forged; nothing is stored.**
- **The ceiling (Option A, §6 D-1).** `TSA_DAILY_CEILING = 100` is provisional (rulings 72 and 139). `_take_a_stamp`, on its own autocommit connection:
  - one short transaction: `LOCK TABLE spine.tsa_requests IN SHARE ROW EXCLUSIVE MODE` (self-conflicting, so two processes serialise);
  - `SELECT count(*) … WHERE requested_at >= date_trunc('day', now() AT TIME ZONE 'UTC') AT TIME ZONE 'UTC'` (the database's clock, ruling 132's spirit);
  - `n >= ceiling` → `ValueError("the day's stamp ceiling is reached (provisional: 100 requests per UTC day, every authority, every campus) — the anchor waits for the next UTC day")`, with nothing inserted and nothing sent;
  - else INSERT `(authority)` and COMMIT, **then** POST.
  - The lock is never held across the POST and never nested: `checkpoint_card` signs outside its own transaction (`anchor.py:199-201`).
  - A death after the commit and before the POST counts a request that never left: an overcount, the safe direction.
- **The migration `01NN`.** It adds `spine.tsa_requests(request_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, authority text NOT NULL, requested_at timestamptz NOT NULL DEFAULT now())`.
  - GLOBAL: no `tenant_id`, no RLS. The ceiling is the platform's, and the table holds no person-data.
  - Insert-only by an `ENABLE ALWAYS` trigger refusing UPDATE, DELETE and TRUNCATE, following `ai_model_routing_insert_only` (`0105:117-120`).
  - Grants ride 0116's default privileges (`0116_the_role_that_rls_binds.sql:67`).
- **Assembly.** `assemble_production_signer(env, connect)`, with no trial stamp at boot: a crash loop would spend the ceiling.
  - Refuses the boot when `SPINE_TSA_SIGNER` has any value but `production`.
  - Refuses with `production` plus `SPINE_LOCAL_TSA_DIR` set: two authorities named.
  - Refuses with `SPINE_TSA_CA` unset (the pin is explicit; never the local `ca.crt`, never the system bundle, `TSA_CHARTER.md:39-45`), unreadable, or not parsed by `openssl x509 -noout`.
- **Transport.** DigiCert over HTTP is by charter: "transport carries no trust" (`TSA_CHARTER.md:9-11`).
- **What leaves:** the DER request, holding the checkpoint digest and a nonce. "Never content. Never names." (`TSA_CHARTER.md:15-17`).
- **What the proof says of a Sectigo stamp.** Nothing different. The export carries `tsa1_ref` (`export.py:118-129`), and a token verifies against the pin bundle holding both roots. The token names its own signer inside its signed certificate chain, readable by a stranger with `openssl ts -reply -text`. No record claims DigiCert for it.
- **Canon.** It asks for two tokens per checkpoint ("timestamped by **two independent RFC 3161 TSAs**", `ARCHITECTURE.md:923`); writing `tsa2_ref` is PF-2's row (G-A12-a). PF-1 fills `tsa1_ref` from the first authority that answers, which is a step toward canon, not a collision.
- **Measured caveat (§7 F-5).** The in-tree checkers `anchor.verify_reply`/`verify_token` and `proof/verify._token_refusal` (`verify.py:265-285`) run plain `openssl ts -verify`, with no ESS-id composed path. `tsa.verify` has one (`tsa.py:167-211`), and so does the published verifier (`verifier/verify_libration_export.py:303-341`).
  - My offline probe on this machine (OpenSSL 3.6.3, `/opt/homebrew/bin/openssl`) ran the same argument shape against the captured tokens and the charter test's bundle, `openssl ts -verify -digest <recorded> -in evals/records/tsa/<a>.tsr -CAfile /opt/homebrew/etc/openssl@3/cert.pem`.
    - DigiCert rc 0, "Verification: OK".
    - **Sectigo rc 1, "ESS routines:find:ess cert id not found … Verification: FAILED".**
  - The `-queryfile` form that `verify_reply` uses was **not** measured: the chartered query no longer exists.
  - On such a build a Sectigo token is refused before storage and the anchor waits (fail safe, one request counted).

### 1.7 MD-1: the real mind in a running process

**No product code.** The wiring exists (§0.4 and Basis item 1). What MD-1 adds:

1. **The witness module `test_wire_mind.py`.** It drives **the routed production assembly**, with no `model=`: `worker.assemble_understanding(conn, window_at=…, host="127.0.0.1", port=fake.port)`, with `FIREWORKS_API_KEY` set to a fictional value by `mock.patch.dict`. It goes through `worker.beat` against a local OpenAI-compatible streaming fake that answers, stalls, refuses (HTTP 429 with an error envelope) and dies (reset mid-stream).
   - Witnesses may pass `prompts_for=_scripted_prompt` (`test_living_loop.py`) because the fake keys its answers to the step; his texts are driven elsewhere (`test_prompts`).
2. **The prepared fire (ruling 143)**, drafted by MD-1's maker and placed on the activation sheet by the hand:
   - **The command.**
     - Stand-up: `REHEARSAL.md:21-56` §0 ①–②, a local database and the API.
     - One fictional report: `POST /api/reports` with `content_text` fictional.
     - Then, in his shell only: `FIREWORKS_API_KEY="$(grep '^FIREWORKS_API_KEY=' .env | cut -d= -f2-)" env -u SPINE_SMS_WIRE -u SPINE_EMAIL_WIRE -u SPINE_TSA_SIGNER python3 -m packages.spine.worker --once`. Nothing is printed and the key goes to that one process.
   - **The dry run, by the hand, without the key.** It must log exactly `understanding: unconfigured — missing FIREWORKS_API_KEY` (the format is `worker.py:2095`). That proves the route, price, release and calendar window are all in place and only the key is owed.
   - **The measured expected cost.** The record's order-independent figure is the mean: `evals/records/the-47-split-2026-08-28.json` `spend_total_usd` 2.783565 over `cases_run` 59 = **$0.047179 per case** (my arithmetic on the record's two fields; that run's price basis is not established by me). The output-side ceiling is 7 dispatched steps (U5 is never dispatched, `test_living_loop.py:2210-2223`) × `MAX_TOKENS_PER_STEP` 2048 (`worker.py:1873`) × $15.00/MTok (0105) = **$0.2150**. The input side is not bounded by code.
   - **What it proves.** One fictional report is understood by the ratified routed model in a running process. `spine.ai_runs` carries `provider = fireworks` with the vendor's tokens, the spend is priced, and the card is routed or held for a human. The hand reads the record afterwards.
3. **Optional (§6 D-9), after IF-2 releases `worker.py`:** one boot line saying the mind is live, and on what.

### 1.8 WIRE-SEL: the `worker.py` hunks, after IF-2 has landed

- `assemble_signer(env)`: its first line delegates to `anchor.assemble_production_signer` when `SPINE_TSA_SIGNER` is set, with `connect` built from `SPINE_DATABASE_URL`.
- `main()`:
  - assembles `sms.assemble_sms_wire(os.environ)` and `email.assemble_email_wire(os.environ)`;
  - **prints exactly `worker: wires unconfigured — sms (no provider), email (no provider)` when both are unset**, which two bound files assert (Basis item 6); otherwise it prints one line per wire;
  - passes `adapter=`/`email_adapter=` to `run_forever`.
- `beat`: the dispatch organ's seam argument becomes `sms_adapter or email_adapter` (`worker.py:1730-1733`). An SES-only campus, the activation sheet's likely first act, otherwise never drives email. SMS rows then wait `queued` and are counted `unroutable` (§0.1).

### 1.9 Failures, one line each

| what happens | the result |
|---|---|
| **The worker dies mid-call.** | The row stays `sending`; IF-2's sweep (60 s > 20 s + 5 s) marks it `outcome_ambiguous`. |
| **The provider stalls.** | The timer fires at `total_seconds` and the row reads `outcome_ambiguous`. |
| **The process is gone (connection refused).** | `SendRefused` and `failed`; nothing left the machine. |
| **The connection resets after the request.** | `outcome_ambiguous`. |
| **The provider refuses (4xx).** | `failed` with the status and code only. |
| **The provider answers 5xx.** | `outcome_ambiguous`. |
| **The database refuses the move.** | `EpochStale` propagates as today. |
| **A freeze is thrown during a slow call.** | The current person's bytes are the per-item boundary, unchanged (`send.py:184-193`), now bounded at 20 s. |
| **Two workers race a delivery row.** | The compare-and-swap (`_move`) refuses the second. |
| **Two workers race the TSA ceiling.** | The table lock serialises them. |
| **The clock moves.** | The TSA day is the database's; adapter timers are monotonic. |
| **SIGTERM arrives.** | It is honoured between organs, as today (`worker.py:1682-1684`). |
| **The switch is off but credentials are present.** | Unconfigured, and said aloud. |
| **The switch is on but half-configured.** | The boot is refused. |
| **The SNS signing certificate rotates.** | The fetch picks up the new URL. |
| **SNS retries.** | `record_dlr` is idempotent. |
| **The approval is stale.** | The fence is upstream and unchanged. |

## §2 What the machine may not do

- **It never reaches a provider from any test or any run of the hand's.**
  - The tripwire covers in-process code.
  - New witnesses spawn no worker child. If one ever does, it uses the allowlisted env (`test_beat_watch.py:52-53`).
  - Every command the hand runs against a worker is prefixed `env -u FIREWORKS_API_KEY -u SPINE_SMS_WIRE -u SPINE_EMAIL_WIRE -u SPINE_TSA_SIGNER`.
- **It never holds, prints, logs or seals a credential,** a recipient's number or address, a body or a subject (§1.1).
- **It never selects a real wire by default.** No switch → no wire. It never sends email to anyone but the one verified recipient, never more than one message per run (97), and never a text before his separate word (136; `ACTIVATION_SHEET.md:324-325`).
- **It never stores a timestamp token the pin does not verify, never forges an anchor, and never exceeds the ceiling.** At the ceiling the anchor waits.
- **It never fires a paid call.** Each fire is his act (143).
- **It never retries a send that may have left,** and never dresses an unknown outcome as failed or delivered.
- **It never follows a redirect,** and never contacts a host outside the code's allowlist:
  - `api.twilio.com`;
  - `email.{region}.amazonaws.com`;
  - `sns.{region}.amazonaws.com`;
  - the charter's two authorities;
  - the router's three providers.

## §3 What a person sees

**Recipient (member), after activation only.**
- The signed words and their own link, and for email ruling 116's stop lines, from the existing composition (`send.py:1008-1015`).
- **SES:** only his verified recipient receives anything.
- The honest limit, unchanged: `gateway_accepted` means Twilio took it; `dispatched` means SES took it (`send.py:133-153`). Who is responsible and what to do next are on the notice page, unchanged.
- Before activation, nothing reaches anyone.

**Texter.** A reply as TwiML carrying the existing sentences `SMS_STOP_REPLY`, `SMS_START_REPLY`, `SMS_HELP_REPLY`, the received line and `SMS_EMERGENCY_REDIRECT` (`app.py:233-261`).
- **Whether these are seated is not established.** In the permitted tree the sentences exist only in `app.py`; `SEATED_SENTENCES_2026-09-24.md` holds the ride-back's sentences, not these. They are shown only after his activation (§7 F-8).

**Operator.** No new screen and no new word. The case room shows each row's state as today. A `failed` or `outcome_ambiguous` row is handled by the existing last inch. The `wire` value is not rendered. **No design door is owed (ruling 147).**

**Maintainer.** Boot lines, "DRAFT — not seated":
- "worker: wires — sms twilio (live), email ses-sandbox (one verified recipient, one message per run)";
- "worker: anchoring on — production signer, DigiCert then Sectigo, at most 100 requests per UTC day (provisional)";
- optionally "worker: understanding live — fireworks accounts/fireworks/routers/kimi-k3-us, every call metered".
- **At the ceiling,** the beat line's `errors.chain` carries the ceiling sentence (§1.6) every beat until the next UTC day. A card resolved in that window holds visibly at `seal`, as today. No page is built; none is ruled.

**Verifier (stranger).**
- The export carries `wire: twilio` or `wire: ses-sandbox` on each wire answer (the existing mechanism, `send.py:248-251`).
- A production token verifies against the pinned bundle and names its signer inside itself.

**Founder.** The activation sheet's lines (§7 F-1 to F-7).

## §4 The paths

**AD-1**
- `packages/spine/notify/provider.py`: `post_bounded`.
- `packages/spine/notify/sms.py`: `TwilioSms`, `assemble_sms_wire`. The docstring's "NOTHING in this repo can reach a phone" (`:6-8`) must become true-and-narrower.
- `packages/spine/tests/wire_fakes.py` (*new*, not matched by `test*.py`): a loopback fake with the four behaviours.
- `packages/spine/tests/test_wire_twilio.py` (*new*).
- `ARCHITECTURE_MAP.md`, regenerated by `python3 tools/archmap.py > ARCHITECTURE_MAP.md`.

**AD-2**
- `notify/sms.py`: `twilio_signature`.
- `packages/spine/api/app.py`: the new route `twilio_sms`, one guard line at the top of `sms_inbound`, and the `Response` import. Its hunks sit in its own route; the ride-back's `app.py` hunks are at `:29`, `:1070`, `:1315` on r17.
- `test_wire_twilio.py` (AD-1 owns it; AD-2 follows it).
- The map.

**AD-3**
- `notify/email.py`: `SesEmail`, SigV4, `assemble_email_wire`; the docstring's `"ses"` becomes `"ses-sandbox"`.
- `packages/spine/tests/test_wire_ses.py` (*new*).
- The map.

**AD-4**
- `notify/email.py`: `sns_verified` and the confirm GET.
- `app.py`: the new route `ses_sns`, and one guard line at the top of `email_events`.
- `test_wire_ses.py`.
- The map.

**PF-1**
- `packages/spine/store/anchor.py`: `production_signer`, `assemble_production_signer`, `TSA_DAILY_CEILING`.
- `packages/spine/tests/test_wire_tsa.py` (*new*).
- The map.
- **Option A adds** `db/migrations/01NN_the_stamps_are_counted.sql` and moves these instruments, **each an instrument change under ruling 64** (a register entry in `exchange/CHECKER_CHANGES.md`, entries 1–24 on `main`; one ordinary door and one bypass door):
  - `packages/spine/tests/test_migrations.py`: `GLOBAL_TABLES:56` +1 with its reason. The `ENABLE ALWAYS TRIGGER` anchor +1 (reads 104 at `main`, `:1716`; 106 at r17) and its docstring. The RLS anchor is unmoved (63 at `main`, `:1722`; 64 at r17).
  - `packages/spine/tests/test_access_matrix.py:254`: surfaces 84 → +1, and its message.
  - `db/apply_harness.py::GLOBALS:68-103` +1, and the insert-only refusal witnessed by name.
  - `test_rls_probe.py:83` reads `GLOBAL_TABLES` and needs no edit.

**MD-1**
- `packages/spine/tests/test_wire_mind.py` (*new*) only.

**WIRE-SEL**
- `packages/spine/worker.py` (§1.8).
- The process-entry legs in the `test_wire_*` modules.
- The map. `test_archmap`'s `_ANCHORS["packages/spine/worker.py"]` (`test_archmap.py:127`) is checked.

**Incumbent instruments met, and the lawful move for each:**

| instrument | move |
|---|---|
| `test_migrations`, `test_access_matrix`, `apply_harness` | Option A only, as above |
| `test_tenant_coherence` | none (no foreign key) |
| `test_rls_probe` | none |
| `test_console_lexicon`, `DESIGN.md` §11 | none (no new event literal; `delivery.state_changed` is reused) |
| `test_human_act_actor` | none (no human act) |
| `test_notice_templates` | none |
| `test_statespec` | none (no state or edge) |
| `test_living_loop`'s organ list | none (no organ) |
| `test_suite_integrity` | every new database class calls `db_util.start_db()` in its own `setUpClass`, then `loop.prepare_living_campus(cls)`; precedent `test_walked_reach.py:30-48`. The AST guard at `test_suite_integrity.py:282-351` refuses a class that reads `DSN`/`TENANT` or calls `.connect(` without its own `start_db()`, so borrowing `LivingLoop.setUpClass` as journey 3 does is not enough for classes that build a production signer or mind. |
| `test_capability_ledger` | none. The `WAITS_FOUNDER` pin (`:229-231`) only refuses a row *in* that state outside the set (`:656-658`), so rows may leave it with no test change. |
| `test_archmap` | regenerate |

- **The fourteen bound files: none changes.** Helpers are imported only, never edited. The unconfigured boot line is kept byte-identical (Basis item 6).
- **Sealed fifteen: none on any list.**
- **Canon: nothing edited.**

## §5 The witnesses, red first

Common to every new module:
- **Before the build, each module errors at import**, for example `ImportError: cannot import name 'TwilioSms' from 'packages.spine.notify.sms'`. That is the first red, committed red.
- **MD-1 is the one exception:** its product exists, so its red is shown under σ only (said plainly; §9).
- **Finiteness.** No skip. Every fake's stall holds for at most 30 s on an event the cleanup sets. All waits are real and stated. No clock override, no trigger disabling, no `session_replication_role`.

**Seconds and shards.**
- Seconds are estimates by the program's own formula (`PROGRAM-PHASE-1.md` Part B: 18 s per database class, 1 s per store/API test, 6 s per beat-driven end-to-end, 30 s per CLI-verified journey) plus the stated waits.
- The shard placement was measured at `main` with the runner's own `partition()`: `discover()` gives 153 modules; `check_complete` returns `[]`.
  - Each `test_wire_*` module alone lands in **S2** and moves 2 modules (`test_worker_seams` S2→S3, `test_writer_order` S3→S4).
  - All four together land in S2 (mind), S3 (ses), S4 (tsa) and S5 (twilio), and move `test_worker_seams` to **S6** and `test_writer_order` to S1. S6 is the slowest shard (1,188.2 s locally at `1be34465`, C Part D; not re-measured by me).
  - The two giants stay put (`test_governed_handoff` S6, `test_governed_handoff_races` S1).
  - The program's `test_adapter_*` names would move 146–147 of 153 modules.
  - Command: import `evals/statespec_shards.py` by path, `ss.partition(ss.discover() + [names], 6)`.

**W1 · E2E, AD-1 · "a named human's notice reaches the Twilio wire, each answer recorded as what it is, and a stranger verifies it."** Module `test_wire_twilio.py`, class with its own `start_db()`.
- **Construction:**
  - `test_living_loop.py::prepare_living_campus:404`;
  - borrowed `LivingLoop._report:702`, `_notice_of:639`, `_rows:679`, `_sign_in:696`, `_authority:2491`, `_skeptic:2597`, `_beat:558`;
  - the approve route as in journey 3 (`test_journey_3_recipient_guided.py:277-292`);
  - `_beat(wire=TwilioSms(fictional sid/token/from, host="127.0.0.1", port=fake.port, total_seconds=1.0), sign=sign)`.
- **The fake is keyed by `To`:** Okafor answers 201 `{sid}`; Wren gets 400 `{code: 21211, message echoing her number}`; Tam's connection resets after the request. Nadia's STOP (elevated) keeps her off the wire.
- **Assertions:**
  - `_rows`: Okafor `gateway_accepted` with the fake's sid as `receipt_ref`; Wren `failed` with detail exactly `twilio http 400 code 21211`; Tam `outcome_ambiguous`; Nadia `endpoint_suppressed`/`opted_out`.
  - The fake received exactly 3 requests, each with Basic auth, `To` = the row's endpoint, and `Body` = the signed words + "\n" + her own link.
  - `out["errors"] == {}`. A tripwire `RuntimeError` would land there.
  - `_skeptic(card, ca_path)` is GREEN in its own process.
  - The served export bytes contain neither the fictional auth token nor any `EP` number inside a `detail`, and the verified events carry `wire: twilio`.
- **σ:** in `TwilioSms.send`, map 4xx to `SendAmbiguous`; Wren reads `outcome_ambiguous`.
- **Seconds:** ≈ 50.

**W2 · E2E, AD-2 · "a forged inbound text files a report or stops a number."** Same module and class. TestClient with `SPINE_SMS_WIRE=twilio`, a fictional token and the webhook URL:
- (a) A signed form `STOP` from `+15550151` → 200 TwiML carrying the escaped `SMS_STOP_REPLY`, and the suppression row written, read back through the existing contact reads.
- (b) The same body with a wrong signature → 403, no row, no report.
- (c) A signed report → 200 TwiML containing "Your report was received.", and a card on `GET /api/console/queue`.
- (d) The JSON `/webhooks/sms/inbound` → 404 while the switch is on.
- (e) Switch off → `/webhooks/sms/twilio` 404 before the body is read.
- **σ:** the signature compare always true; (b) is admitted.
- **Seconds:** ≈ 5.

**W3 · E2E, AD-3 + AD-4 · "the one verified recipient, and only once, and the bounce answers the row it is about."** Module `test_wire_ses.py`; own `start_db()` and living campus.
- `_beat(urgency="urgent", wire=loop.FakeWire(), mail=SesEmail(…, recipient="verified-recipient@example.edu", host, port))`.
  - `"urgent"` is in `cascade.PARALLEL:78`, so the email rows are due now.
  - Q-38's band sends urgent notices past a STOP (`send.py::_consent_why:254`); the maker reads it for the expected fates.
- **The SES fake:**
  - receives exactly **one** SendEmail;
  - its Destination is the configured recipient, never a row's address;
  - its Subject and Body are the signed words (with link and stop lines);
  - it recomputes SigV4 with the fictional secret and requires equality.
- **The rows:** the first email row `dispatched` with the fake's `MessageId` and `wire: ses-sandbox`; the others `failed` with "not sent: the sandbox allows one message per run (ruling 97)".
- **Then AD-4,** with a local RSA key and certificate served by a loopback fake:
  - a signed SNS `Notification` (`eventType: Bounce`, `mail.messageId` = that id) → 200, and the row reads `failed` through the card's notices route;
  - a forged signature, another `TopicArn`, or `SignatureVersion "1"` → 403 each, row unmoved;
  - a signed `SubscriptionConfirmation` → exactly one GET reached the fake;
  - the JSON `/webhooks/email/events` → 404 while the switch is on;
  - finally `_skeptic` GREEN.
- **σ:** send to `endpoint` (the Destination mismatch). **σ2:** drop the `TopicArn` check.
- **Seconds:** ≈ 55.

**W4 · E2E, PF-1 · "the anchor rests on the first authority that answers with a token the pin verifies, never on anything else, and waits at the ceiling."** Module `test_wire_tsa.py`; own `start_db()` and living campus.
- **Two local authorities** made with `local_tsa._generate_local_tsa(d, name="Fake First")` and `name="Fake Second"`. Distinct names matter: `local_tsa.py:15-20` measured that a same-named CA masks the other.
- **Each is served by `wire_fakes`**, answering with `anchor.local_tsa_signer(d)(body)`. The pin is a bundle of both `ca.crt` files.
- **The signer:** `production_signer(bundle, connect=lambda: psycopg.connect(db_util.DSN, autocommit=True), authorities=((…"http://127.0.0.1:p1"), (…"http://127.0.0.1:p2")), total_seconds=1.0)`.
- **Legs, one report each, one beat each:**
  1. first answers → the token is first's;
  2. first stalls (1 s) → second's;
  3. first answers 503 → second's;
  4. first answers a third authority's token → refused before storage → second's;
  5. first resets mid-response → second's;
  6. both die → no checkpoint, and `errors.chain` begins `ValueError: no authority answered`; the next beat with first healthy anchors the card (retried, not re-triggered);
  7. **ceiling:** 99 ledger rows inserted by SQL; first dies (the 100th request) → second receives **0** requests and `errors.chain` names the ceiling.
- **Then** each checkpoint is read back with `verify_token` against the bundle, and `_skeptic(last_card, bundle)` is GREEN.
- **σ:** return the reply without `verify_reply`; leg 4 stores the foreign token. **σ2:** `>=` → `>` in the ceiling; second receives 1.
- **Seconds:** ≈ 60.

**W5 · E2E, MD-1 · "the mind the process builds, the routed Fireworks wire, carries a card through the beat, and fails honestly."** Module `test_wire_mind.py`; own `start_db()` and living campus.
- The routed assembly (§1.7) against an OpenAI-compatible fake that accepts many connections. Its lessons are carried: shut down before close (`test_living_loop.py:297-324`); drain before close (`test_openai_adapter.py:334-345`).
- **answer:** the card is owned by a desk. `ai_runs` has `provider = fireworks` and `model_id = accounts/fireworks/routers/kimi-k3-us` with the fake's tokens. The requests carried `reasoning_effort: "medium"`, `max_completion_tokens: 2048`, a Bearer header with the fictional key, and path `/inference/v1/chat/completions`.
- **stall:** the card lands at `triage_review`; each dispatched step seals an abstention; the `fireworks` breaker records failures.
- **refuse (429):** abstentions carry the provider's HTTP refusal.
- **die:** truncation → abstention.
- **spend ceiling at 0:** the fake receives 0 connections. The restore pattern is `test_living_loop.py:2279-2293`.
- **σ:** drop `reasoning_effort` from the OpenAI-compatible body (`router.py:200-202` path); the fake's assertion goes red.
- **Seconds:** ≈ 65 (the stall costs up to 3 × 6.0 s).

**Isolated witnesses, one written failure mode each, no database unless stated:**
- **W6 (AD-1): a stalled provider holds the worker past IF-2's 60 s promise.** `TwilioSms(total_seconds=1.0)` against a stall fake raises `SendAmbiguous` in under 2.0 s by `time.monotonic`. σ: remove the timer (the call ends only at the socket timeout, 6 s). Wait 1 s.
- **W7 (AD-1/AD-3): the process is gone, so nothing left.** `SendRefused`, and the fake saw 0 requests. σ: map a connect failure to `SendAmbiguous`.
- **W8 (AD-1/AD-3/PF-1): a non-loopback override would carry a credential off the machine.**
  - Constructing with `host="10.0.0.1"`, or `authorities` naming a non-loopback URL, raises `ValueError` **by type**; the tripwire would raise `RuntimeError`.
  - Assembly from a full env yields the real host with TLS on, never called.
  - A half-configured env → `SystemExit` naming names, and the fictional secret is absent from the message.
  - σ: delete the loopback guard.
- **W9 (AD-1/AD-3): the provider's error text would seal a person's number or address.** A 400 whose message echoes `+15550151` or `okafor@example.edu` → `str(exc)` is exactly the status-and-code form. σ: include the message text.
- **W10 (AD-2/AD-3/AD-4): known-answer vectors** for `twilio_signature`, SigV4 and SNS verification, from R-0 (§6 D-7). σ: sort parameters by value, or change the canonical header order. This is the only check independent of the maker.
- **W11 (PF-1, database, in `test_wire_tsa`'s class): two processes race the ceiling.** The witness holds the table lock on a second connection at count 99 and inserts the 100th row; the signer's thread blocks, then reads 100 and refuses; the fake receives 0. σ: remove the `LOCK TABLE`.
- **W12 (PF-1): the boot never spends a stamp and refuses what it cannot trust.** Assembly with each broken env (§1.6) → `SystemExit` naming names; a good env → the fakes receive 0. σ: add a trial sign at boot, or drop the both-selectors refusal.

## §6 Decisions for the orchestrator

- **D-1 · Where the TSA ceiling is counted.**
  - (A) The global insert-only `spine.tsa_requests` ledger (migration `01NN`, §1.6). It counts every request that leaves, deployment-wide, on the database's clock; survives restarts; and serialises racers.
  - (B) No migration. Count tokens obtained today per campus from `spine.checkpoints.issued_at`, plus an in-process cap on failed requests that a restart resets. A persistent outage then costs up to 2 requests per beat (`BEAT_SECONDS = 30`, `worker.py:343`) until the in-process cap bites, and again after every restart.
  - **First: A.** 139's reading bounds *reaching* an authority. **Second: B,** lane M now, with the weakness written on the activation sheet.
  - A puts PF-1 in the migration queue on r17 (lane S). B keeps it in lane M.
- **D-2 · `post_bounded`'s owner.** AD-1 lands it; AD-3, AD-4 and PF-1 start from `main` after AD-1 lands. Second: three private copies (duplication, refused).
- **D-3 · 5xx → `outcome_ambiguous`** (first), since the provider may have accepted and ruling 131 reaches the person through a human. Second: → `failed`.
- **D-4 · The SNS certificate is fetched** from the one allowlisted host with an in-process cache, and `SubscriptionConfirmation` is auto-confirmed on the same host (first). Second: a pinned PEM that the founder places, with manual confirmation. That means no runtime egress, but a certificate rotation drops events until he re-places it.
- **D-5 · `SignatureVersion "2"` only** (first; one activation step sets it on his topic, gk). Second: accept "1" (SHA1withRSA).
- **D-6 · New signed routes plus one guard line each on the sandbox routes** (first). Second: convert the existing routes. That breaks their fake-shape witnesses and collides with other units' hunks.
- **D-7 · R-0 before any maker.** The orchestrator, or an investigator it grants read of public documentation pages only, records each NOT FOUND row of §0.7 in one file under `exchange/`, with URLs, fetch dates and the three known-answer vectors.
  - A doc vector carrying a phone-shaped token outside `555-01xx` would be refused by the person-data scanner (`test_fictional_register.py`). In that case the independent vector is computed by a different author with the provider's own library in a scratch environment.
  - Second: makers build from the (gk) lines and doors verify later. Refused: a fake written from the same reading as the adapter cannot catch the misreading.
- **D-8 · WIRE-SEL** lands after IF-2 has landed on `main` (first). Second: built on r17 directly after IF-2, in the queue.
- **D-9 · MD-1's "live" boot line** in WIRE-SEL (first; §8.4's honest visibility, and a paid mind should say so aloud). Second: skip.
- **D-10 · Module names `test_wire_*`,** with `partition()` re-run at each landing tip (first). Second: the program's `test_adapter_*`, which re-deals nearly every module.
- **D-11 · A witness maker who is not the builder** writes W1 to W3 red first; they are promises to people. The builders write W4 to W12.

## §7 Forks for the founder

**F-1 · Who fires the SES rehearsal.**
- **The collision.** Ruling 97: "One fictional send per rehearsal to your verified address; SES stays in its sandbox; nothing to any other address". The activation sheet reads it as "The hand runs one rehearsal" (`ACTIVATION_SHEET.md:77`). Ruling 138: "Nothing real is contacted … Each activation becomes one act of yours", with the reading "no unit of the four opens a socket to a real provider in any test or any run of the hand's" (`RULINGS_2026-09-30.md:117-119`).
- **First:** he runs the prepared command himself, and the hand reads the record. This is 138, the later and stricter ruling.
- **Second:** the hand runs it under 97 after his words "the SES domain is verified".
- **Buildable without him:** everything.

**F-2 · How ruling 97's one recipient is reached, and what the record says.**
- (A) The adapter delivers to the verified recipient named in the environment, never to the row's fictional address, at most once per run, and seals `wire: ses-sandbox`.
- (B) A fictional member's address is set to his real one. That puts real person-data in the fictional campus's store; refused by law 4.
- (C) Refuse every row whose address is not his. That reduces to B.
- **First: A.** **Second:** A with the wire word `ses`, which the export would then overstate.
- **Buildable: A.**

**F-3 · Twilio at his separate word** (ruling 136: "connecting any real SMS provider brings the question back to you first").
- **To whom:**
  - (a) the row's own number, which is the seam's contract;
  - (b) one verified phone of his, `wire: twilio-sandbox`, like F-2.
- **The reply** carried as TwiML in the webhook's answer (Twilio sends it) versus an outbound API send.
- **First:** (a) plus TwiML, brought with 136's question. **Second:** (b).
- **Buildable:** everything. Nothing sends without the switch.

**F-4 · The ceiling's definition** (provisional, ruling 72).
- Draft: "at most 100 requests leave this platform for either authority per UTC day, by the database's clock, all campuses together; a request that returns no verifying token counts; at the ceiling nothing is sent and the anchor waits".
- **First:** this (D-1 A). **Second:** "100 tokens obtained per campus per day" (D-1 B).
- **Note, the program's Part G risk 11:** AC-12's freshness leg on a real authority may exceed 100. PF-4 plans on the local authority unless he rules otherwise.

**F-5 · Sectigo second, against the measured ESS-id wrinkle** (§1.6).
- (a) Build as ruled. Where the wrinkle trips, a Sectigo token is refused before storage and the anchor waits. The cure is the composed path in `anchor.verify_reply`/`verify_token` and `proof/verify._token_refusal`: a checker change under ruling 64. **The orchestrator must first check whether it falls inside the held verifier sequence of ruling 124; if it does, it is his.**
- (b) Do not ask Sectigo until that cure lands.
- **First: (a).** **Buildable: all of PF-1.**

**F-6 · The pin's content.**
- NOT FOUND in the repository. Measured offline from the captured tokens' embedded certificates:
  - DigiCert's token chains through "DigiCert Trusted G4 TimeStamping RSA4096 SHA256 2025 CA1" to "DigiCert Trusted Root G4";
  - Sectigo's chains through "Sectigo Public Time Stamping CA R41" to "Sectigo Public Time Stamping Root R46", each root also cross-signed.
- **First:** the sheet names both roots by subject, plus a one-line offline check he runs: both captured tokens verify against his file. He places the file (`SPINE_TSA_CA`).
- **Second:** commit the two public roots with their fingerprints, for his ratification.

**F-7 · The paid-fire guard.**
- Ruling 143, "no paid run is ever started by the hand on a standing word", beside C3-1a, "unconfigured honesty preserved until his funded key lands in the environment" (`worker.py:1915-1916`).
- **First:** keep C3-1a (the key's presence is live) with three guards: no product code reads `.env`; the hand's `env -u …` prefix; the live boot line.
- **Second:** a per-run `--fire` flag. That narrows C3-1a and needs his word.

**F-8 · Words to seat before real reach.**
- **No new word.** The existing `SMS_STOP_REPLY`, `SMS_START_REPLY`, `SMS_HELP_REPLY`, the received line, `SMS_EMERGENCY_REDIRECT` (`app.py:233-261`) and `EMAIL_STOP_LINES` (`send.py:1299-1301`) become words a real person reads. Their seated status is not established in the permitted sources.
- Drafts = the text as it stands. The maintainer's boot lines are in §3.

**F-9 · Provisional numbers, each the hand's to set and his to ratify weekly:**
- adapter `connect_seconds` 5 and `total_seconds` 20, for Twilio, SES and each authority, which must stay under IF-2's 60;
- the response cap 64 KiB;
- the TSA ceiling of 100 on F-4's definition.
- Ruling 97's one message per run is his ruled bound, not provisional.

**No canon cell is needed.**

## §8 The cut

**The units, in order:**
1. **R-0** (D-7): not a maker unit; before any maker.
2. **U1 = AD-1** and **U2 = MD-1**, beside each other. U1 owns `notify/provider.py`, `notify/sms.py`, `wire_fakes.py` and `test_wire_twilio.py`. U2 owns `test_wire_mind.py` and the fire's text; its fake stays inside its own module.
3. After U1 lands, beside each other:
   - **U3 = AD-2**, owning `app.py` (its route plus one guard line);
   - **U4 = AD-3**, owning `notify/email.py` and `test_wire_ses.py`;
   - **U5 = PF-1**, owning `store/anchor.py` and `test_wire_tsa.py`; plus `01NN` and the four instrument moves under D-1 A, which puts it on r17 in the queue.
4. **U6 = AD-4** after U3 and U4. It owns `app.py` after U3, and `email.py` after U4.
5. **U7 = WIRE-SEL** after IF-2 has landed and after U1, U4 and U5. It is the sole owner of the `worker.py` hunks.

**Records, the hand's:**
- ledger row moves on each landing (ruling 125);
- the activation sheet regenerated with the real variable names;
- `exchange/PROVISIONAL_SETTINGS.md` lines;
- under D-1 A, one register entry and its bypass door.

**Proposed ledger words** (from the program's Part A items 7–10):
- **G-I-1g → AMBER:** "The Twilio adapter behind `SmsAdapter`, witnessed against a local fake that stalls, refuses and dies (ruling 138); activation — account, toll-free verification and his separate word — is the founder's (85, 136, 138)".
- **G-I-2g → AMBER** (`route:POST /webhooks/sms/twilio`).
- **G-I-3g → AMBER:** "…to his verified recipient only, one message per run (97)".
- **G-I-4g → AMBER.**
- **G-I-6g → AMBER:** "…DigiCert first and Sectigo second, pinned, under a provisional ceiling of 100 a day (111, 138, 139); activation his".
- **I-3's** "The real SES adapter lands at the wire gate" and **I-6's** "No production signer posts to either" are corrected by dated lines.
- **G-I-7g stays WAITS-FOUNDER** until a fire's record exists (143's reading).
- **I-7's** "until both rows are his" gains a dated line: the rows are his since 0105; only the key and the window are owed.
- Each integration row's `[tag]` must be a word its module's docstring uses (`CAPABILITY_LEDGER.md` "What a row is").

**"Done", per unit, as evidence** (commands the maker pastes):
- `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_wire_<x> -v`:
  - at the red commit, `FAILED (errors=1)` with the `ImportError` (MD-1: red under σ, the σ diff kept);
  - at the build, `OK` with `Ran N tests`.
- Each σ: its diff applied → the named witness red; restored → green.
- `python3 tools/archmap.py --check` → exit 0.
- `git diff --exit-code origin/main --` over the fourteen bound files and the sealed fifteen → exit 0. For U7, specifically, the boot line in `test_journey_4_maintainer_recovers.py:271-272` and `test_living_loop.py:1777-1778` still passes.
- The re-run `partition()` output naming each new module's shard.
- Under D-1 A: `test_migrations`, `test_access_matrix` and `test_rls_probe` green with the moved anchors.
- The full oracle at landing is the hand's (the never-line), not the maker's.

## §9 What I could not establish

- **Every provider shape marked (gk)** (§0.7). No network, by the walls.
- **The Sectigo refusal under `verify_reply`'s `-queryfile` form,** and on CI's OpenSSL 3.0.13. Measured only for `-digest` on this machine's OpenSSL 3.6.3.
- **Whether SES accepts the whole signed body as a Subject** (`send.py:972`) when it holds a newline, or exceeds a length limit. If SES refuses, the row reads `failed` honestly.
- **Twilio's 1,600-character body limit** against the signed body plus link.
- **Every σ outcome and every first red.** Predicted from the design, not run. The code does not exist.
- **Every seconds figure.** Estimates by the program's formula.
- **`test_worker_seams`' and `test_writer_order`'s own wall times** (`testing-inventory-INV-4507.md:154` records "n.r."), and so S6's load after all four land.
- **Whether the rehearsal campus has a calendar window configured.** The hand's dry run of the fire command establishes it.
- **The price basis of the-47-split's $2.783565.**
- **Whether D-1 A's anchor moves are exactly +1 at the tip where it integrates.** r17 reads ALWAYS 106 and RLS 64.
- **The Twilio 429 rate, the SNS retry policy, and SNS certificate rotation frequency.**
- **The hard-bounce suppression of ruling 6 (2026-08-11).** Its evidence now arrives with AD-4; it is not in any of these rows, so it is named as a follow-on.

## Closure

- **Worktree.** My detached worktree `<S>/4730/wt` (at `aec4670b`) was removed with `git -C W2 worktree remove --force`, rc 0; `git worktree list | grep -c 4730` → 0.
- **No container, no database, no test run, no network, no `gh`, no push, no stash.**
- **Measurements, all read-only and offline:**
  - the shard runner imported by path, `discover()`/`partition()` only;
  - `openssl ts -verify` and `openssl pkcs7 -print_certs` on the two captured public tokens;
  - arithmetic on `evals/records/the-47-split-2026-08-28.json`.
- **Written, only under `<S>/4730/`:** `probe-digicert.txt`, `probe-sectigo.txt`, `digicert.token.der`, `sectigo.token.der` (public token extracts).
- **Walls.** No walled path opened. Fictional data only.
- **The one slip.** The `cd` in a chain, disclosed in Basis.
- **The harness refuses a sub-agent's report file,** so this whole plan is the hand-back text.
