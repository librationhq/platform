*Saved by the orchestrator from investigator 4732 (the plan for the member's receipt door and the notice page)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# INVESTIGATOR 4732: THE PLAN for MB-1 (the receipt's door) and NP-1 (the notice page carries its guidance)

**Neither unit needs a migration.** MB-1's receipt is an HMAC capability over the report id, so it stores nothing. NP-1 reads columns that already exist (`spine.approvals.artifact`, `spine.event_staging.payload`).

## Basis

**Tips read**
- `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`. I read it in my own detached worktree of W2 at that sha, and removed the worktree at the end.
- r17 `claude/r17-integration` = `8255e63d9639cc98abae8853d6a7fb926fc97ed4`. Read only through `git diff`/`git show`: `app.py`, journey 1, `tools/stranger_sources.json`, `ride_back.py`.
- Records checkout C, read-only:
  - `PROGRAM-PHASE-1.md`: MB-1 :546-554, NP-1 :427-433, VR-3 :394-400, MB-2 :555-561, MB-D :586-588.
  - `PRESUMED_RULINGS.md`: PR-169 to PR-178.
  - ride-back `PLAN-V3.md` §1.6.
  - `shards-whole-1be34465-20260930/whole-output.txt`.

**Effort.** My definition pins extra-high; the founder asked for high. I ran as defined.

**Measurements.** All without a database or a container:
- the shard partition (importing `evals/statespec_shards.py`; only `discover()` and `partition()` were called, never `main()`);
- the readability floor's own extractor, `_surface_sentences()`, run over `web/src`;
- contrast arithmetic on the hex values in `tokens.css`.

I ran no DB test and no npm command.

**Slip disclosed.** One of my shell calls was `cd <my worktree> && python3 …`, which is a `cd` in a chain and against the walls. It was read-only and inside my own worktree. I re-ran the same measurement without the `cd` and got the same result (shard 5).

**Where the unit brief differs from the bytes**
1. The `app.py` anchors are correct: :521-523, :622, :985-986.
2. **The sentence the brief quotes as ruling 147 is the hand's reading, not the founder's selected words.**
   - The quoted sentence is `RULINGS_2026-09-30.md:178`.
   - His selection (:176) says member pages "get one design round first … Functional work never waits on either".
   - r17 says the same about the mark (`ride_back.py:117-119` at `8255e63d`).
3. **"EmergencyHelp/SafetyLine's seated words": NOT FOUND as seated.**
   - The seated register (`exchange/SEATED_SENTENCES_2026-09-24.md`) has no SafetyLine or EmergencyHelp sentence. Those words are build-authored (quoted in `REHEARSAL.md:239`).
   - The one seated emergency sentence is the first sentence of §1 and §2: "If this is an emergency, call 911 or campus safety now." (:12, :40). It is byte-equal to `SMS_SAFETY_LINE` (`app.py:233-234`).
   - The notice page's own line, "If this is an emergency, call 911." (`app.py:1314`), is build-authored.
4. **"The notice page must never show … the operator" collides with the page and with canon.**
   - The page prints `Approved by {approver_ref}` (`app.py:1255`).
   - That is canon's triad, "owner · approval · expiry/next-update" (`ARCHITECTURE.md:529-530`).
   - Journey 3 pins `f"Approved by {SEAT} on "` (:332), where SEAT = `"dean-rivera"` (`test_living_loop.py:109`).
   - This is §7 F-4. NP-1 changes nothing there.
5. **"Keep each hunk inside `report_read` and `notice_page`" cannot hold for MB-1.**
   - The receipt must be minted at report time, so `ReportOut` (:359-374) and `create_report` (:622-659) change.
   - The SMS receipt would change `sms_inbound`'s reply (:813-828). I cut that out as a separate unit, MB-1s (§8).
6. **Two meanings of "J-1.outsider".** The ledger's J-1.outsider is ruling 117's outside reporter (`CAPABILITY_LEDGER.md:238`), not someone holding another person's receipt. I answer both.
7. **The program's "Touches" lists are short** (PROGRAM :549, :429).
   - MB-1 also owes: a re-binding of the bound journey 1 (ruling 123), `tools/stranger_sources.json`, `test_deflection_channel.py`, `test_disposition_preflight.py`, a new module, the regenerated map, and the ledger's J-1.outsider mechanism line.
   - NP-1 also owes: the bound journey 3, which pins "The notice's own content is not published here yet." (:334), and its re-binding.
8. **NP-1's true end-to-end witness is journey 3**, not `test_notice_page.py`.
   - `test_notice_page`'s `_sent_notice` approves and sends by library calls (:228-247).
   - Journey 3 has a seat sign by route, the beat's wire carry the words, and then opens the page (:283-338).

## §0 What exists

### The receipt today

| channel | what the reporter is given | bytes |
|---|---|---|
| web, admitted | JSON `{disposition:"admitted", card_id, report_id, emergency_redirect, safety_line_elevated}`. The page shows "reference `<card_id first 8>`" and says "A named person owns what happens next; you can ask about this report with that reference." | `app.py:656-659`; `ReportPage.tsx:160-167` |
| web, queued (damper overflow) | no ids; "It does not have a reference number until then." | `app.py:641-648`; `ReportPage.tsx:169-181` |
| web, tripwire | the deflection screen; no reference | `ReportPage.tsx:88-100`, `:211-238` |
| SMS | "Your report was received." plus the safety line, or the redirect first; no id at all | `app.py:813-828`; `SmsInboundOut` :295-298 |

**The banner promises an ask that no route answers.**
- No route accepts an 8-character card prefix. The only `slice(0, 8)` in `web/src` or `packages/spine/api` is the banner itself (`ReportPage.tsx:164`).
- No web code reads `GET /api/reports/{id}`. Grep finds only `POST /api/reports` (:66) and `…/deflection-rendered` (:205).

### `report_read` today (`app.py:521-563`)

Its docstring says: "Everything else — an id that names no report, a report that never went back, one whose card has since left triage — is ONE flat 404, so the read tells no one which reports exist."

| input | answer |
|---|---|
| not UUID-shaped | 422 `{"detail":[{"type":"uuid_parsing","loc":["path"],"msg":"Invalid input."}]}` (handler :80-83) |
| unknown id; another campus's report; card not `triaged`; `triaged` without a staged `card.reterminalized` carrying key `verdict_error` | 404 `{"detail":"Nothing to tell on this report."}` (:561-562). An unknown id and a wrong one are indistinguishable. |
| `triaged` plus that staged seal | 200 `{"state":"reentered_triage","words":REENTERED_TRIAGE}` (:552-563; words :390-394, the hand's under ruling 100) |

- **Can the key be enumerated?** It does not need to be.
  - Report ids are `gen_random_uuid()` (`0004:65`), but the open queue serves every one of them to anyone. `QUEUE_ROW` carries `report_id` (journey 1 :192-196, :542-545; posture Q-13).
  - They are also sealed in payloads as `report_ref` (`app.py:469`, :512), and so reach exports.
  - The route's own upgrade note: "ponytail: keyed by the receipt's id; an opaque per-ask token (…F-009 (A)) when the queue closes or this read says more" (:542-545). MB-1 makes it say more.
- **What bounds attempts:** nothing in app code.
- **What is sealed on a read:** nothing. It is one SELECT.

### The notice page today (`app.py:985-1129`; `_notice_html` :1228-1315)

**The read and its refusal**
- The read joins deliveries, notices and approvals by `d.page_token` (:1060-1070).
- An unknown token, or one from another campus, gets 404 `{"detail":"no such notice page"}` (:1072-1075).

**The live/over split**
- `LIVE_STATES` :674-675, `OVER_STATES` :692-699, `UNKNOWN_STATE` :700-701.
- Expiry by the clock: :1094-1096.
- A fetch is counted only while the notice is not over (:1098-1119).

**What it prints**
- The h1 "Campus notice", then a banner per state or clock.
- The triad: `Owner:`, then `Approved by …` or the no-approval sentence.
- The validity line.
- "This page carries the record of who authorized this notice. The notice's own content is not published here yet." (:1286-1287)
- The fetch sentence (:1306-1313) and "If this is an emergency, call 911." (:1314).
- It has `lang=en` (:1275) and three headers (:1123-1129).

**The signed words it does not show**
- The wire sends `f"{rendered}\n{base}/n/{page_token}"` (`send.py:1008`), where `rendered = artifact["rendered_body"]` (:916).
- For email, the stop lines are appended after that (:1009-1015).
- `send.signed_words(artifact)` is "THE ONE LAWFUL TEXT" reader, shared by the wire and the console (`send.py:778-800`; `notice_read.py:333-342`).
- The page selects no artifact.

**Corrections.** `correction.issued`'s payload is `{corrects_event_id, reason, harmed_recipients, _actor[, corrects_notice_id]}` (`correction.py:93-104`). Nothing moves the corrected notice's state.

### The states the door reads

**Row checks on cards (0003)**
- `base` CHECK (:47-51), `resolve` (:52-54), `overlay` (:58-59).
- I2 `overlay_blocks_terminals`, I3 `resolved_requires_verified`, I4 `closed_unverified_honest`, I7 `prior_terminal_discipline` (:66-78).
- FORCE RLS on cards and reports (`0003:81-84`, `0004:84-87`).

**Transitions (model.py)**
- `routing_success` triaged → active (:256); `routing_exception` (:262); `manual_route` routing_exception → active (:267).
- `merge` (:288). Its product caller is **NOT FOUND**: no `commit_action(…"merge")` outside statespec and tests.
- `reopen_for_correction` (:321); `reopen_verdict_error` (:342).
- They refine to `route.resolved`, `route.exception` and `route.resolved` (:811-813).

**Routing payloads**
- `routing_success` carries `owner_ref` and `reached` (`route/apply.py:524-555`).
- The exception branches carry `reached` (:501-511, :559-567).
- `override(…, owner_ref, actor_ref, reason)` is typed by a human (:574).

### Mechanisms reused

| mechanism | where | why it matters here |
|---|---|---|
| `session._secret()` | `session.py:278-295` | "Read from the env EVERY call (not cached) so a deploy can rotate it and a test can sabotage it." |
| the email-stop token | `send.py:1303-1353` | Same key, NUL-bearing domain `b"libration.email-stop\x00"` ("a session signature … can never read as a stop signature"). `read_email_stop_token` touches no database: "a forged link costs the public route no connection". |
| `templates._place` | :289-327 | the NAMEABLE gate for place names |
| `verification.ROUTING_LITERALS` | :187-188 | the routing seals |
| `pii.non_fictional_pii` | :117-129 | the person-data check |
| `spine_app`'s graph grants | `0116:47`, :52 | `GRANT USAGE ON SCHEMA graph` and `SELECT ON ALL TABLES IN SCHEMA graph` |
| the fictional enclosure | `spine.tenants.synthetic` (`0001:37`) | r17's ask page requires `t.synthetic` (`ride_back.py:792-797`); `triage/handoff.py:200-206` |
| the server page shape | `_notice_html` (D-3); r17 `ride_back._html` (:800-809) | the r17 version appends `<p><small>DRAFT, not locked</small></p>` |
| the SPA catch-all | `app.py:1524`, :1559-1588, :1594-1595 | registered last; refuses only `api` and `webhooks`; any route declared above it wins |
| the test fixtures | `test_living_loop.prepare_living_campus(cls)` (:404-498; reused at `test_walked_reach.py:46`); `LivingLoop._to_the_gate` (:2515-2576), `_authority` (:2491), `_one_authority` (:2578) | journey 1 reuses `LivingLoop` methods by assignment (:229-231); `SET ROLE spine_app` pattern at `test_deflection_channel.py:278-292` |

### What is witnessed today
- Journey 1 (**bound**):
  - ④ :441-454;
  - `untold` at :601-610, :660, :676, :684, :720;
  - ⑥b :696-702;
  - the `SESSIONLESS` pin :178-190 and :512;
  - the GET probe :516-535;
  - ② reply equality :406-410.
- `test_deflection_channel.py:256-271`.
- `test_disposition_preflight.py:146-164` ("keeps its existing triage-only scope").
- `test_notice_page.py:255-345` (asserts "not published here", :276-277), :557, :606.
- Journey 3 (**bound**) ③ :321-340.
- `web/src/a11y.test.tsx:173-217`. Its mocks carry no receipt, and it waits for 'Received'.

## §1 The design

### 1.1 In one paragraph

**MB-1 (the receipt's door)**
- `POST /api/reports` returns a `receipt`: an HMAC capability bound to this campus and this report, which no public id can produce.
- `GET /r/{receipt}` replaces `GET /api/reports/{report_id}` in place, as `report_read`. It is server-rendered, with no script.
- It answers that one report's status in the founder's seated words where they apply, and in marked drafts otherwise.
- It refuses everything else with one flat page, opening no connection for a malformed or forged receipt. It writes nothing and seals nothing.
- It opens only on a fictional campus (SR-5).
- **Function and look are separate.** The function is `receipt.status()` plus the words table. The look is `receipt.render()` plus one page shell. The design round replaces only the look.

**NP-1 (the notice page's guidance)**
- The notice page adds the signed words: `send.signed_words(artifact)`, byte-equal to what the wire sent before the link.
- There is one exception: a notice that a staged `correction.issued` names keeps today's no-words page until the founder rules (§7 F-3).
- Nothing else on the page changes except the mark.

### 1.2 The receipt: new module `packages/spine/api/receipt.py`

**`token(tenant_id, report_id) -> str`** (pure):
```
base64url(report_uuid.bytes + HMAC-SHA256(session._secret(),
                                          b"libration.receipt\x00" + tenant_uuid.bytes + report_uuid.bytes)[:16])
```
It is stripped of `=`, so it is 43 characters.

**`mint(cur, tenant_id, report_id) -> str | None`**: `None` unless `spine.tenants.synthetic` is true for that campus (one SELECT with a tenant predicate). Otherwise `token(...)`.

**`read(receipt, tenant_id) -> str | None`** (no database):
- The length must be 43.
- Decode strictly: `base64.b64decode(receipt + "=", altchars=b"-_", validate=True)`, and require 32 bytes.
  - Do **not** use `session._b64d` (:302-303). `urlsafe_b64decode` silently discards characters outside the alphabet.
- `hmac.compare_digest` against the MAC recomputed with **this process's** tenant.
- Return the report uuid.

**Properties**
- **Unguessable:** 128-bit MAC.
- **Not derivable from ids the queue serves:** `report_id` and `card_id` are refused.
- **Refused on another campus:** the tenant is inside the MAC.
- **Domain-separated** from sessions and from email-stop tokens (86 characters, another domain).
- **Rotation:** rotating `SPINE_SESSION_SECRET` voids every receipt. The refusal page's key clause says so.
- **Unset key:** a per-process key (`session.py:288-295`), so receipts die with the process.
- **The report id is visible inside the receipt** (base64, not encrypted). Only stdlib is available; `pyproject.toml` pins psycopg, fastapi, uvicorn and procrastinate, and no crypto library. This discloses nothing that the open queue does not already give anyone (Q-13). Reassess when the queue closes (§6 D-1).

`ponytail:` one key, no keyring. The upgrade is a dedicated key held as current plus previous, the same upgrade `send.py:1311-1318` names.

### 1.3 The door (the function)

**The route** stays at `app.py`'s `report_read` position, so it is registered before the catch-all:
```python
@app.get("/r/{receipt}", response_class=HTMLResponse)
def report_read(receipt: str) -> HTMLResponse
```
1. `rid = receipt.read(receipt, tenant_id)`. If `None`: `REFUSED` (404), and no connection is opened.
2. `with _conn() as conn`: `set_config('app.tenant_id', …)`, then `status = receipt.status(conn, tenant_id, rid)`.
3. On `psycopg.Error`: `UNAVAILABLE` (503), logged.
4. If `status` is `None`: `REFUSED` (404), the same bytes as step 1.
5. Otherwise: 200 with `receipt.render(status)`.
- All three responses carry the notice page's three headers (Referrer-Policy no-referrer, nosniff, no-store).
- The path parameter is typed `str`, so it can never 422 and never 500. This is door 4722's A2 lesson (PR-175).

**`receipt.status(conn, tenant_id, report_id)`**
- It calls `assert_session_tenant(cur, tenant_id)`, then runs one statement.
- It takes no lock and writes nothing.
- Every tenant-touching literal carries its own scoping, as tooth two requires (`test_tenancy_guard.py:199-210`, :603-639). Write the SQL as adjacent string literals, never `+`.

```sql
SELECT r.card_id, c.base, c.resolve,
  EXISTS (SELECT 1 FROM spine.event_staging s WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id
          AND s.literal = 'card.reterminalized' AND s.payload ? 'verdict_error'),
  (SELECT s.payload->'reached' FROM spine.event_staging s WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id
          AND s.literal = ANY(%s) AND s.payload ? 'reached' ORDER BY s.created_at DESC, s.staging_seq DESC LIMIT 1),
  (SELECT s.payload->>'owner_ref' FROM spine.event_staging s WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id
          AND s.literal = 'route.resolved' ORDER BY s.created_at DESC, s.staging_seq DESC LIMIT 1)
FROM spine.reports r
JOIN spine.cards c ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id
JOIN spine.tenants t ON t.tenant_id = r.tenant_id AND t.synthetic
WHERE r.tenant_id = %s AND r.report_id = %s
```
- The first parameter is `list(ROUTING_LITERALS)`. The place read is r17's `_place_of` rule (`ride_back.py:326-331`).
- Staged rows survive the fold ("the fold never removes a staged row", `verification.py:260-262`).

**The state key**

| key | condition |
|---|---|
| `returned` | `triaged` and the `verdict_error` seal (the incumbent predicate, byte-for-byte) |
| `received` | `received`, `understanding`, `triage_review` or `triaged` |
| `unrouted` | `routing_exception` |
| `routed` | `active` with `owner_assigned`, `acknowledged` or `in_progress` |
| `done` | `active` or `resolved_pending_proof`, with `work_done` or `verified_resolved` |
| `closed_verified` | `resolved` |
| `closed_unverified` | `closed_unverified` |
| `not_campus` | `closed_not_campus` |
| `reopened` | `reopened_for_correction` |
| `unknown` | everything else, including `merged` and any tuple not listed |

**Filling the slots**
- `{place}` = `templates._place(conn, entities=list(reached))`. On `ValueError`, it is unresolvable. A `non_fictional_pii` hit also makes it unresolvable.
- `{owner role}` = the label in `graph.nodes`, in the release in force (`graph_release_in_force`), where `node_id = owner_ref AND node_type = ANY(ROLE_TYPES)`.
  - `ROLE_TYPES = {"duty_seat", "response_team", "org_unit"}` (§6 D-7). `external_maintainer` is excluded because it can be a sole trader's name.
  - A `non_fictional_pii` hit means unresolvable.
- The raw `owner_ref` is **never** printed.

**Words.** Use the seated sentence when the key has one and all its slots filled; otherwise the key's draft (table in §3).

**Return value.** `Status(key, card_id, place, role)`. `card_id` is never rendered; it is VR-3's seam.

### 1.4 The page (the look)
- It is server-rendered on D-3's shape: `lang=en`, charset, viewport, `<title>`, no script.
- In order: the seated safety sentence; the h1; the state sentence(s); the next-step line; the privacy line; then once, `<p><small>DRAFT, not locked</small></p>`.
- Each unseated sentence is followed by `<small>DRAFT — not seated</small>`.
- The shell is one private function, `receipt._page(title, *parts)`.
  - `ponytail:` this is a third copy of the server-page shell, after `_notice_html` and r17's `ride_back._html`. Fold them into one when r17 lands.
- The look is D-3's (system-ui, 16px/1.5, max-width 34rem), not the SPA's tokens (§6 D-3).
- `render(status, *extra)` leaves room for VR-3's form. VR-3 is not designed here.

### 1.5 The web receipt (`web/src/ReportPage.tsx`)
- `Result` gains `receipt: string | null`.
- The admitted banner (:160-167) drops the `card_id` fragment and both false clauses. It shows "Received." plus the D15 draft and `<a href={`/r/${receipt}`}>Your report's status</a>` with its SR-5 mark. It shows only "Received. Your report is on the record." when `receipt` is null.
- If §6 D-9 is adopted: the same link at the foot of the non-queued deflection (:226-231).
- The queued banner is unchanged: no report exists, so there is no receipt.

### 1.6 NP-1 (`app.py`)
**The read**
- The SELECT (:1060-1070) adds `a.artifact` and this flag:
  ```sql
  EXISTS (SELECT 1 FROM spine.event_staging s WHERE s.tenant_id = n.tenant_id AND s.card_id = n.card_id
          AND s.literal = 'correction.issued' AND s.payload->>'corrects_notice_id' = n.notice_id::text)
  ```
- Unpack two more columns (:1076-1077).
- `words = None if corrected else signed_words(artifact)`. Add `signed_words` to the existing `notify.send` import (:38-40).

**The render (`_notice_html`)**
- When `words` is set, place `<p id=notice-words style='white-space:pre-line'>{esc(words)}</p>` right after the banner and before `Owner:`.
- Omit the two-sentence paragraph (:1286-1287) only in that case.
- Add the mark before `</body>`.

**What does not change:** the counting, the triad, the headers, the flat 404, the page's own emergency line, and the lifecycle maps.

**No new sentence.** The signed body labels itself ("Campus notice about {place}." or "Safety notice about {place}.", `0106:124-154`) under the existing h1.

### 1.7 Failure handling (each case of the standing list)

| event | MB-1 | NP-1 |
|---|---|---|
| the worker dies | N/A: the door reads committed state and writes nothing | unchanged |
| the database refuses or is down | 503 page with the seated safety sentence (D14) | a 500 today; owed (§6 D-12) |
| a seam is absent (no graph release, no routing seal, no role node) | the draft fallback, never an error | `signed_words` returns None: the incumbent sentences |
| the clock moved | nothing on the page is time-bearing | the incumbent clock logic |
| two workers race, or a human acts at that moment | one statement is one snapshot; the graph read is a second statement (a newer release may name the place differently; harmless); `no-store` makes a reload re-read | the same |
| a session is interrupted | there is no session | — |
| the approval is stale | N/A | shows the words of the approval the row points at (the wire's reader) |
| the key is rotated or unset | every receipt gets the flat refusal (its key clause) | — |
| the campus is flipped to non-synthetic | refused at read (the SELECT re-checks); mint returns None | — |
| a malformed receipt | refused before any connection | the uuid path, unchanged |
| idempotence | a pure read; opening it twice gives the same bytes | counting unchanged |

- Locks: none. Transactions: autocommit single statements.
- Timeouts: none are set. This is the posture of the routes it replaces; a hung database hangs the request, as it does on every route.

## §2 What the machine may not do

**The receipt's door (MB-1) never discloses:**
- any other report, or any person: no `reporter_ref`, no contact, no operator name (neither a raw `owner_ref` nor an approver);
- the reporter's words, `report_id`, `card_id`, the audience or any recipient;
- a literal (`card.reterminalized`, …), a reason a human typed (reopen, not-campus, override), or the evidence or claims.

**It never writes:** no seal, no counter, no staged row, no overlay move, and never `redirect.deflection_sealed`, which stays with `POST …/deflection-rendered`.

**It never:**
- accepts a public id as a receipt;
- lets the refusal tell its causes apart;
- renders a draft on a non-fictional campus;
- promises an appeal before MB-4 (§7 F-2), a callback, a time, or "a named person owns" before routing;
- sends anything; ruling 137's web reporter gets "no outbound message at all";
- decides anything.

**The notice page (NP-1) never shows:**
- another recipient, the audience count, the email-stop link, any page token, or `approval.reason`;
- the instruction except inside the signed bytes;
- a correction's words or its harmed recipients, or the words of a notice a correction names (the default until F-3);
- a read claim. Counting is unchanged.

**What stays a named human's act:**
- the appeal (MB-4) and the code door to the whole record (MB-2);
- seating the words, the design choice, a correction and its confession (the founder, and the named human, as each applies).

## §3 What a person sees

**The status page, by state.** Every page opens with the seated safety sentence.

| key | words (**S** = seated at `SEATED_SENTENCES_2026-09-24.md:line`; **H** = the hand's, under ruling 100; **D** = DRAFT, not seated) |
|---|---|
| `received` | S :50 "We have your report about {place}. It is with the campus. This page will say what happens next." only if a routing seal names a place (rare before routing); otherwise **D2** "We have your report. It is with the campus. This page will say what happens next." Then **D11**. |
| `returned` | **H** `REENTERED_TRIAGE` (`app.py:390-394`), unchanged |
| `unrouted` | **D3** "We have your report. The campus has not yet decided who will handle it. A person will look at it next." Then **D11**. |
| `routed` | S :51 "Your report about {place} has been given to {owner role}.", otherwise **D4** "Your report has been given to the people responsible for it." Then **D11**. |
| `done` | S :52 "The work you reported at {place} has been recorded as done.", otherwise **D5** "The work you reported has been recorded as done." |
| `closed_verified` | S :53 "Your report about {place} is closed. The fix held.", otherwise **D6** "Your report is closed. The fix held." |
| `closed_unverified` | S :54, otherwise **D7** (the same three sentences without "about {place}") |
| `not_campus` | S :55's first sentence "Your report is not something the campus can act on." Then **D8** "If you think that is wrong, report it again and say why." (the default until F-2) |
| `reopened` | **D9** "Your report was opened again because something about how it was handled needs to be put right. We do not know yet what happens next." Then **D11**. |
| `unknown` | **D10** "The status of your report could not be read, so this page does not say what is happening with it." |

**Fixed parts of the page**
- **D1** title and h1: "Your report".
- **D11** "You do not need to report it again." It is not shown at `done` or in any closed state, so it cannot discourage reporting a fix that failed.
- **D12** "Anyone with this link can see this page, so keep it to yourself."
- The mark "DRAFT, not locked", once.

**The refusal page** (404, byte-identical for every cause): the safety sentence, D1, then **D13** "This link does not open a report here. It may not be a link this campus gave. Or the campus now checks its links in a new way. If the problem is still there, please report it again."

**The outage page** (503): **D14** "This page cannot read the status of your report right now. Please try again later."

**Uncertainty and responsibility.** Uncertainty is said in plain words (D3, D9, D10, and the D4/D5 fallbacks). Responsibility is named by role only at `routed`; otherwise it is "the campus".

**Every draft sentence is 20 words or fewer.** D10 is exactly 20.

**Web reporter.** The banner reads "Received." and **D15** "Your report is on the record. Keep this link to see what happens to it:" followed by the link "Your report's status".

**SMS reporter (MB-1s, later).** **D16** "Keep this link to see what happens to your report: {link}". The link is `SPINE_PAGE_BASE_URL + "/r/" + receipt`, the base `send.py:965` already uses. It appears only on a synthetic campus.

**Interrupted and returning (J-1.interrupted)**

| situation | what happens |
|---|---|
| returns days later | works; there is no expiry |
| opens it twice | the same bytes; nothing is written |
| another device | works; it is a bearer link with no session |
| closed the tab before copying the link, or lost it | cannot recover it in MB-1. They can report again: a second card, the first untouched (journey 1 ④'s property). MB-2's code door is the cure. The SMS reporter keeps the link in their messages once MB-1s lands. |
| the key was rotated | D13 |

**Outsiders**
- Someone holding another person's receipt sees that one report's status. There is no person, no words and no id on it; D12 says so.
- A guessed or forged receipt gets D13. Nothing is sealed or logged.

**Recipient (NP-1).** The page adds the words they were sent, under the h1. An over, expired or unknown-state notice still shows them under its banner ("It is shown so the record of what you were told does not vanish.").

**Operators, maintainers and verifiers see nothing new.** No console screen or chain event is added.

**Accessibility rows** (`design/ACCESSIBILITY_MATRIX.md`)

| criterion | how the page meets it | witness |
|---|---|---|
| 3.1.1 (:89) | `lang=en` | M1 |
| 2.4.2 (:79) | a title | M1 |
| 1.3.1 (:58) | one h1, sentences as paragraphs | M1 |
| 1.3.2 (:59) | the safety sentence first | M1 checks the order |
| 2.4.4 (:81) | the link names its purpose | W1 |
| 4.1.3 (:101) | the link lands in the existing live region `#report-status` (`ReportPage.tsx:139-145`) | the incumbent a11y :191-217, plus W1 |
| 2.1.1 (:72) | the status page has no control (VR-3 adds a form) | — |
| 2.2.2 and 2.3.1 (:76-77) | no motion and no script; reduced motion has nothing to act on | — |
| 1.4.3, 1.4.4, 1.4.10 (:65, :66, :68) | nothing new; see below | owed to a human or an auditor (ruling 141) |

- On 1.4.3: the incumbent shape uses browser defaults. The token pairs compute at 7.59:1 or better (text on bg 15.71; dim on bg 8.41; accent on bg 7.59; danger on danger-bg 7.91; text on danger-bg 14.43). That is arithmetic on `tokens.css:7-15`, not a rendered measurement.
- A correction to the matrix: its 3.1.1 row says "N/O generators show no explicit html language" (:89). Both `_notice_html` (:1275) and `_email_stop_html` (:1363) carry `lang=en` (P3; §6 D-15).

## §4 The paths

**MB-1-W (witness maker)**
- `packages/spine/tests/test_member_door.py`, new: M1-M7.
- `packages/spine/tests/test_journey_1_member_reports.py`, **bound**: the forced changes listed in §5 J1.
- `tools/stranger_sources.json`: journey 1's one digest. This is a re-binding under ruling 123: the refusal recorded first, then `check_source` with the old contract, then the new digest.
- `packages/spine/tests/test_deflection_channel.py`: one test rewritten.
- `packages/spine/tests/test_disposition_preflight.py`: one test rewritten and renamed.
- `web/src/a11y.test.tsx`: W1, and W1b if §6 D-9 is adopted.
- `ARCHITECTURE_MAP.md`: regenerated for the new test file name (register entry 3's consequence, `CHECKER_CHANGES.md:29`).

**MB-1-B (builder)**
- `packages/spine/api/receipt.py`, new: token, mint, read, status, words, render, `_page`.
- `packages/spine/api/app.py`:
  - delete `ReportReadOut` (:397-399);
  - move `REENTERED_TRIAGE` and its comment (:382-394) into `receipt.py`, because `receipt.py` must not import `app.py`;
  - `ReportOut.receipt: str | None = None` (:359-374);
  - `create_report` mints inside its open cursor block (:649-655);
  - replace `report_read` in place (:521-563);
  - add one import line, placed near the late imports (:101-112) rather than :32, where r17 inserts `from packages.spine import ride_back`.
- `web/src/ReportPage.tsx` (:18-23, :160-167; :226-231 if D-9 is adopted).
- `ARCHITECTURE_MAP.md`, regenerated.
- `exchange/CAPABILITY_LEDGER.md`: J-1.outsider's mechanism `route:GET /api/reports/{report_id}` → `route:GET /r/{receipt}` only (§6 D-14). The ledger test refuses a route the app does not serve (`test_capability_ledger.py:521-524`).

**NP-1-W (witness maker)**
- `packages/spine/tests/test_journey_3_recipient_guided.py`, **bound** (N1).
- `tools/stranger_sources.json`: journey 3's one digest.
- `packages/spine/tests/test_notice_page.py` (N2-N5; new `_sent_notice` suffixes must be added to the node seed at :173-176).

**NP-1-B (builder)**
- `packages/spine/api/app.py`: `notice_page` (:1060-1077), `_notice_html` (:1228-1315), and the `notify.send` import (:38-40).
- `ARCHITECTURE_MAP.md`, regenerated if it changes.

**MB-1s (later):** `app.py`'s `sms_inbound` reply (:813-828) and its witnesses.

**Migration:** none. **Sealed:** none touched. **Canon:** none on any list (an optional cell is drafted in §7).

**Incumbent instruments, each with its lawful move**

| instrument | move |
|---|---|
| `test_migrations`, `test_tenant_coherence`, `test_rls_probe`, `test_access_matrix` (catalogue surfaces), `db/apply_harness.py` | none: no database object added |
| `test_console_lexicon`, `DESIGN.md` §11, `test_human_act_actor`, `test_notice_templates`, `test_statespec` | none: no word event, no human act, no template, no model change |
| `test_living_loop` (bound) | imported only, unchanged |
| `test_capability_ledger` (bound) | file unchanged; kept green by D-14's line |
| `test_archmap` | regenerate the map (not an instrument change) |
| `test_suite_integrity` | a new DB class calls `db_util.start_db()` in its own `setUpClass`; no skips |
| `test_tenancy_guard` | receipt SQL scoped in each literal, plus the `assert_session_tenant` call |
| `test_console_route_guard` | `/r/{receipt}` is outside `/api/console`: untouched |
| `test_readability_floor` | **measured:** the member surface is 40 sentences, 38 of them 20 words or fewer, 95.0 %, exactly on the floor. The admitted banner contributes one extracted sentence ("Your report is on the record — reference", 8 words). So the new banner must add no sentence over 20 words and keep at least 38 short ones. |
| `test_stranger` | `check_source` (`tools/stranger.py:132-150`; `test_stranger.py:385-395`) must PASS after each re-binding |
| `test_fictional_register` | fictional data only |
| vitest a11y :173-217 | keep 'Received' when `receipt` is absent |

**Bound files.** Journey 1 (MB-1) and journey 3 (NP-1) each owe ruling 123's re-binding:
- the refusal recorded first;
- one digest per file;
- an ordinary door and a second door answering "does this bind unreviewed bytes or weaken the instrument?";
- a register entry, a revert path, and a digest line.

The other twelve bound files are unchanged.

## §5 The witnesses, red-first

**Common rules.** Witnesses import `packages.spine.api.receipt` inside the test body, after the first assertion, so the first red is the named assertion and not a module import error (which would also redden `test_suite_integrity`'s collection check). Every run is finite: synchronous beats; no sleep; the only time seam is the incumbent `worker.beat(..., now=NOW)` every journey passes (`test_living_loop.py:562-566`); no trigger disablement; no `session_replication_role`.

**Placement.** `test_member_door` lands in **shard 5** by `partition()`.
- Adding it moves 77 of the 153 existing modules to another shard. "Moved" means the module's index under `partition(modules+new, 6)` differs from `partition(modules, 6)`.
- `test_notice_page` goes 4→5, `test_stranger` 1→2, `test_readability_floor` 6→1, `test_tenancy_guard` 6→1.
- The journeys, `test_deflection_channel` and `test_disposition_preflight` do not move.
- The new sizes are [26, 26, 26, 26, 25, 25], and `check_complete` returns `[]`.

**M1 (end to end): `MemberDoor.test_a_MEMBER_holds_her_RECEIPT_from_REPORT_to_CLOSE`**
- *Failure mode:* a member holding her receipt cannot follow her report through its states.
- *Construction:*
  - `db_util.start_db()`, then `living.prepare_living_campus(cls)`.
  - Assign `LivingLoop._beat`, `_understanding`, `_notice_of`, `_work_orders_of`, `_tuple_of`, `_sign_in`, `_authority`, `_one_authority` and `_close_the_circuit` (in `setUp`), as journey 1 does at :229-231.
  - POST a report as `wren@example.edu` about the Loop Hall corridor, then GET (received).
  - BEAT, then GET. Expect "Your report about Loop Hall has been given to Loop Facilities." (DESK is `duty_seat` "Loop Facilities", `test_living_loop.py:435-437`).
  - Inline `_to_the_gate`'s remaining steps (:2525-2576). After `record_poll(... "closed")`, GET (done). After attest, GET (done).
  - Run `_authority()`, `_one_authority(sign)` and a beat with the CA, then GET (closed_verified).
  - GET twice: byte-equal. A fresh `TestClient(app)`: byte-equal. The `event_staging` count is unchanged across all GETs.
- *Assertions on each page:* 200; the three headers; `lang=en`; a title; one `<h1`; the seated safety sentence before the state sentence; the expected sentence; `count("DRAFT, not locked") == 1`. None of these appear: `report_id`, `card_id`, the reporter, the content text, `seat-loop-desk`, `dean-rivera`, `space-loop-hall`.
- *First red:* `assertIn("receipt", created.json())`, because `ReportOut` has no such field (`app.py:359-374`).
- *σ:* `create_report` omits the receipt (red there); or `routed` is mapped to `received` (red at the routed GET).
- *Seconds:* not measured. One container is about 18-20 s by the standing brief, plus the gate walk (the same steps as `test_the_LOOP_ENDS…`). The program forecasts +40 s.

**M2: `test_every_BAD_RECEIPT_gets_ONE_flat_page_and_opens_NO_connection`**
- *Failure mode:* a refusal that varies (an oracle); a forged receipt that opens a report; a malformed one that reaches the database or 500s.
- *Construction:* one admitted report. Cases:
  - `"x"`; the receipt minus one character; plus one; one character flipped; a zeroed MAC;
  - `receipt.token(uuid4(), rid)` (another campus);
  - a token made with `SPINE_SESSION_SECRET` set to another value, then restored;
  - the raw `report_id`; the raw `card_id`;
  - `send.email_stop_token(T1, uuid4())`; `session.mint_token(...)`.
  - All run under `patch.object(api, "_conn", <fails the test if called>)`.
- *Assertions:* all 404; one body, byte-identical; the three headers; the safety sentence and D13 in the body.
- *First red:* the safety sentence. Today `/r/…` matches nothing: `{"detail":"Not Found"}` without a build, the SPA shell with one.
- *σ:* skip `compare_digest` → the zeroed MAC opens the report.
- *Seconds:* about 1 s.

**M3: `test_the_RECEIPT_door_reads_under_the_RLS_BOUND_role`**
- *Construction:* `SET ROLE spine_app`, patched in as `test_deflection_channel.py:278-292` does.
- *Assertions:* 200 with the state sentence; the roles recorded are `["spine_app"]`.
- *First red:* 404 ≠ 200.
- *σ:* delete the route's `set_config` → FORCE RLS hides the rows → flat 404. The superuser tests stay green under this σ, which is why this witness exists.

**M4: `test_a_REAL_campus_gets_NO_draft_words`** (SR-5)
- *Construction:* mint on T1; `UPDATE spine.tenants SET synthetic=false` (precedent `test_governed_handoff_races.py:1667`), with `addCleanup` restoring it; GET; then POST.
- *Assertions:* a 200 before the flip; after it, the refusal bytes; and after it, a POST's `receipt` is null.
- *First red:* the 200 before the flip.
- *σ:* drop `AND t.synthetic` (red after the flip); or `mint` ignores the flag (red at the null).

**M5: `test_the_STATE_TABLE_says_each_state_in_its_own_words`**
- *Failure mode:* a state told as another; a slot filled with a person; an unkeepable appeal promise.
- *Construction:* direct fixture rows, per the precedent "Valid direct rows; this is not evidence for an intake producer" (`test_deflection_channel.py:59-60`), each satisfying 0003's checks. Cases:
  - `route.exception` with `reached`;
  - a `route.resolved` with `owner_ref="dean-rivera"` and no `reached`;
  - `merged`; `closed_unverified`; `closed_not_campus`;
  - `reopened_for_correction` with `prior_terminal`;
  - `triaged` plus `verdict_error`;
  - each opened with `receipt.token`.
- *Assertions:* each expected sentence; `"dean-rivera"` absent (D4); on `not_campus`, S :55's first sentence and D8, and "ask for it to be looked at again" absent; `merged` gives D10.
- *First red:* the first case's 200.
- *σ:* print the raw `owner_ref` when no role resolves.

**M6** (a no-DB class): **`test_the_WORDS_cover_every_BASE_and_the_SEATED_words_are_HIS_bytes`**
- *Assertions:* `{b.value for b in model.Base}` (model.py:29-41) equals the map's keys; each seated constant is a substring of `exchange/SEATED_SENTENCES_2026-09-24.md`.
- *First red:* the import of the not-yet-existing module (a red by ERROR, disclosed).
- *σ:* delete `merged` from the map; or change one byte of a seated constant.

**M7** (no-DB): **`test_the_door_says_so_when_the_DATABASE_cannot_answer`**
- *Construction:* patch `_conn` to raise `psycopg.OperationalError`, and present a valid token.
- *Assertions:* 503; the safety sentence and D14; no traceback text.
- *First red:* 503 ≠ 404.
- *σ:* remove the `except` → the TestClient raises.

**W1 (vitest, `a11y.test.tsx`): "the admitted result LINKS her receipt, never a public id"**
- *Construction:* `at('/')`; the POST mock returns `{…, card_id:'c-1111-card', report_id:'r-2222-report', receipt:'RCPT'}`.
- *Assertions:* a link named "Your report's status" with href `/r/RCPT`; the status contains neither id and not "you can ask about this report"; 'Received' is still present.
- *First red:* the link query. Today the banner renders `<code>` and no link (:162-167).
- *σ:* the href built from `report_id`.
- **W1b** (if D-9 is adopted): the deflection shows the link after the 911 guidance.

**J1: journey 1's forced re-binding (MB-1-W)**
- ① `assertIn("receipt", receipt)`. This is the first red.
- `SESSIONLESS`: `"GET /api/reports/{report_id}"` → `"GET /r/{receipt}"`.
- The ④ census list becomes `["POST /api/reports", "POST /api/reports/{report_id}/deflection-rendered"]`, and its message is re-worded.
- ④ inverts:
  - her receipt, on a fresh client (another device), reads D2;
  - an unknown receipt and `/r/<her report_id>` both equal the flat refusal bytes;
  - the second report and its card are unchanged, as today.
- The probe's `ids` gains `"receipt"` (:518-519). Its `with_ids` and `with_words` expectations are unchanged.
- `mine` becomes `/r/{smoke['receipt']}`. The four `untold` calls become `told(when, sentence)`: D2 at :660; S :55's first sentence plus D8 at :676; D9 at :684; the filled S :51 at :720.
- ⑥b checks a 200 page containing `receipt.REENTERED_TRIAGE`; the kept-words loop is unchanged.
- The docstring prose is re-worded (:44-48, :78-82, :100-101, :116-120).
- ② is unchanged until MB-1s.

**The two rewrites (MB-1-W)**
- `test_deflection_channel::test_nonweb_successful_reentry_readback_remains_channel_neutral` keeps its property through `receipt.token(self.tenant, report)`: D2 before the return, `REENTERED_TRIAGE` after, flat for an unknown receipt. `_tenant()` is synthetic (:54-55).
- `test_disposition_preflight::test_reporter_read_keeps_its_existing_triage_only_scope` becomes `test_the_reporters_status_opens_only_through_her_receipt`:
  - returned → H; `active` → D4; `closed_not_campus` → S :55's first sentence plus D8;
  - the raw `report_id` → flat;
  - `self.read(card)` stays interleaved.
  - This is a privacy-boundary witness, so it is kept and never deleted (doctrine §5); ruling 144 moves the boundary.

**N1: journey 3 ③'s re-binding (NP-1-W; the end-to-end)**
- In the tuple (:332-338), replace "The notice's own content is not published here yet." with:
  - `words == said`, where `words` is `#notice-words` extracted with stdlib `html.parser` (which unescapes character references) and `said` is her phone's bytes before the link (:313-316);
  - "not published here" absent;
  - `count("DRAFT, not locked") == 1`;
  - "/stop-email/" absent.
- *First red:* the words extraction; the page has no such element (:1274-1315).
- *σ:* delete the words paragraph.
- *Seconds:* +0.

**N2 to N5 (`test_notice_page`, shard 4→5, about +4 s, not measured)**
- **N2:** `:276-277` inverted. The words equal `adapter.sent[0][1].rsplit("\n", 1)[0]`, and "not published here" is absent. First red: the words.
- **N3:** `test_a_notice_a_CORRECTION_names_keeps_its_words_OFF_the_page`. Stage `correction.issued{corrects_notice_id}` in the payload shape of `correction.py:93-104`. Expect "not published here" and no words.
  - It is **green at birth** (precedent: PR-171's C2/C3). σ after the build: drop the `corrected` predicate.
- **N4:** built as `test_a_notice_CLOSED_BY_STATE…` (:416) is. The over banner and the words appear. First red: the words. σ: words only when not over.
- **N5:** extend `test_the_page_carries_NO_OTHER_PERSONS_ANYTHING` (:606) with `email=True, people=2`. Expect no "/stop-email/", no other token, and the words present. σ: render the whole wire body.

## §6 Decisions for the orchestrator

- **D-1. What the receipt is.**
  - Options: (a) the HMAC token above; (b) a stored `receipt_token` column, which takes MB-2's migration slot; (c) `report_id` itself.
  - Evidence: (c) is served by the open queue and sealed into payloads, and the route's own upgrade note names this trigger (`app.py:542-545`). (a) needs no migration and can land on `main` now, but carries the report id in clear and has one rotation-wide revocation. (b) hides the id and can revoke one receipt.
  - **First: (a). Second: (b)**, if rotation or single revocation bites, or once Q-13's queue closes.
- **D-2. The token shape.** First: 43 characters (report uuid plus a 128-bit MAC over tenant and report; short for SMS). Second: email-stop's 86-character shape with a new domain.
- **D-3. How the page renders, and its look.**
  - Server-rendered, not SPA. The reasons:
    - the one-bar floor, "400kbps/400ms/1%" (`MERGED_FLOORS_PROPOSAL.md:59`), against the whole console bundle (Dockerfile:5 quotes "the 320 KB console build"; I did not measure it);
    - a deploy without `web/dist` serves no SPA (`app.py:1596-1604`);
    - the end-to-end test reads the page bytes;
    - VR-3 reuses the server ask page.
  - For the look: **first,** D-3's server shape, the same as the notice and ask pages. This is the r17 precedent, doored SAFE by 4720 under ruling 147's reading (PR-173). There is no palette copy to drift.
  - **Second:** inline `tokens.css`'s values, with a witness comparing them to `tokens.css` (the image ships no `web/src`: Dockerfile :89, :96).
  - The first reads the hand's "on the existing tokens" as the existing server shape for server pages. That reading is the orchestrator's to accept.
- **D-4. How drafts are marked.** Mark each unseated sentence "DRAFT — not seated", and the page "DRAFT, not locked" once. That is first. Second: one page-level line.
- **D-5. The enclosure.**
  - First: the door refuses on non-synthetic campuses, and `mint` returns null there. This is r17's `_LIVE_TOKEN … AND t.synthetic`.
  - It also closes `REENTERED_TRIAGE` on a real campus. Nobody could reach it there anyway: "no screen links to the read" (ledger :238).
  - Second: no gate.
- **D-6. What `resolved_pending_proof` and `active`+`verified_resolved` show.** First: the done sentence, which is true and seated. Second: the verified sentence.
- **D-7. The source of `{owner role}`.** First: the role-type node label (`duty_seat`, `response_team`, `org_unit`). Second: never fill it (always D4).
- **D-8. The SMS receipt.** First: MB-1s after the in-flight `sms_inbound` unit lands, with a second journey-1 re-binding (② exact reply :406-407; the anti-oracle at :408 then compares replies with the receipt masked). Second: fold it into MB-1 if that unit has already landed.
- **D-9. The deflection's foot link.** First: yes, so no admitted reporter is left without a receipt. Second: no.
- **D-10. Register entries.** First: one for journey 1's re-binding, and one for the moved privacy-boundary witnesses (the preflight rename and rewrite, the deflection rewrite, journey 1's `untold` legs). For NP-1, one for journey 3's re-binding together with `test_notice_page`'s inverted pin. Second: re-bindings only.
- **D-11. The shared file with r17.** MB-1 and r17 both change journey 1's `SESSIONLESS` region and prose. First: MB-1 lands first and r17 re-cuts its journey-1 change and re-binds, because r17 waits on the founder. Second: MB-1 waits.
- **D-12. NP-1 and a database failure.** First: not in NP-1. It is owed as its own small unit (a 503 with the line), because it restructures the `with _conn()` block where r17's hunk sits. Second: in NP-1.
- **D-13. Where MB-1's end-to-end lives.** First: `test_member_door` (shard 5; MB-2 reuses it per the program). Second: journey 1 only, which is a larger change to a bound file.
- **D-14. J-1.outsider's mechanism line.** First: the builder changes it, without moving the row's state; otherwise the ledger test is red. Second: the hand does it at landing.
- **D-15. The accessibility matrix.** First: MB-1-B adds a surface row for `/r/{receipt}`, updates row M (:29), and corrects 3.1.1 (:89). Second: leave it to the audit preparation (ruling 141).

## §7 Forks for the founder

**F-1. The words to seat** (SR-5; ruling 144's reading: "Every word a member reads at either door is drafted by the hand and seated by him").
- D1 to D16 as drafted in §3.
- `REENTERED_TRIAGE`, which is still his to strike or amend (ledger :238).
- *What is built meanwhile:* everything, marked and fictional-only.

**F-2. The not-campus appeal clause**
- Seated: "If you think that is wrong, you can ask for it to be looked at again." (:55). The appeal link is to sit "on every closing sentence" (:57).
- There is no appeal producer until MB-4 (J-1.appeals is RED).
- Canon: "No verdict in this system — including `not_campus` … — is unappealable or secret." (`ARCHITECTURE.md:1125-1126`).
- Ruling 100 makes "any change to what a member … is promised" his.
- Options: (a) the seated sentence verbatim now, a promise that cannot be kept until MB-4; (b) the first sentence plus D8 until MB-4, then the seated sentence with its link; (c) the first sentence alone.
- **First: (b). Second: (c).**
- *Built meanwhile:* (b).

**F-3. The page of a notice that was corrected**
- Once NP-1 publishes words, the original link would show guidance that was later corrected, and nothing moves the corrected notice's state.
- Canon's confession guard "blocks only Libration's own outward explanation of the incident (our operator-broadcast beyond the harmed people …)" (`ARCHITECTURE.md:1148-1152`).
- Options: (a) keep today's no-words page for a notice a correction names; (b) show the words plus a sentence that it was corrected, only after the confession's terminal condition; (c) always show the words.
- **First: (a) now; offer (b) as the target. Second: (b) at once.**
- *Built meanwhile:* (a).
- Ceiling: `corrects_notice_id` is optional (`correction.py:40`), so an unlinked correction's original page shows its words. The confession's re-notify refuses a correction without it (`confession.py:1255-1258`).

**F-4. The approver's name on the notice page**
- The brief says "never … the operator". Canon's triad names the approval (`ARCHITECTURE.md:529-530`), and the page prints `approver_ref` (`app.py:1255`).
- Options: keep the name, or show a role.
- **First: keep** (canon). **Second: a role**, which would be his amendment of canon.
- NP-1 changes nothing here.

**F-5. An optional canon cell** for his ratification, in §5.7 after :1134:
> "*Phase 1 (ruling 144):* the receipt given at report time is a bearer link that opens that one report's status in the reporter's-return words and nothing else, discloses nothing of any other report or person, is keyed by a capability no public identifier derives, and writes nothing when opened; the member's whole record and standing open through the one-time code."

It blocks nothing.

**F-6. The receipt's lifetime.** No expiry, as with the notice token's precedent (Q-29, `app.py:1028-1034`). If he wants an expiry, it is a provisional number (ruling 72).

**Provisional numbers in these units:** none. **The member design round (MB-D):** the look only; the function is built without waiting.

## §8 The cut

**The units, in order**
1. **MB-1-W**, a witness maker who is not the builder. Commits: (a) `test_member_door` (M1-M7) plus the regenerated map; (b) journey 1 (J1) plus its digest, with the refusal recorded first; (c) the two rewrites; (d) W1 (and W1b).
   - Done when M1-M7, J1, the two rewrites and W1 are each red at their named first assertion, and `test_stranger` is OK.
2. **MB-1-B**, the builder: `receipt.py`, the `app.py` hunks, `ReportPage.tsx`, the map, D-14's line.
3. **The MB-1 doors.** An ordinary door: every witness red at the base and green at the tip; the σs; privacy by reading; the person's view driven through the routes. A bypass door: every check before and after; the census pin; the moved privacy-boundary teeth; and ruling 123's question on journey 1, answered separately.
   - Ruling 147 names a design door for operator screens only. The ordinary door reads the accessibility rows in §3.
4. **NP-1-W**: N1 (journey 3 plus its digest) and N2-N5.
5. **NP-1-B**, the builder.
6. **The NP-1 doors**: ordinary, and bypass with ruling 123's question on journey 3.
7. **MB-1s**, later (D-8).

**What runs beside what**
- MB-1 and NP-1 can run in parallel. Their files are disjoint except `app.py`, where they touch separate functions, and `stranger_sources.json`, where they touch separate lines (journey 1 at line 17, journey 3 at line 19).
- They land one at a time (§3.20). The second rebases and regenerates the map.
- NP-1's hunks and r17's `notice_page` hunk are separated by unchanged lines (:1071-1075, and :1316-1317 before `_PAGE_HEADERS`). The integrator verifies the merge with a trial merge.

**File owners**

| file | owner |
|---|---|
| `app.py` | MB-1-B (`ReportOut`, :382-399, `report_read`, `create_report`, one import); NP-1-B (`notice_page`, `_notice_html`, :38-40); MB-1s (`sms_inbound`) |
| journey 1 | MB-1-W |
| journey 3 | NP-1-W |
| `stranger_sources.json` | each re-binding, on its own line |
| the map | each builder |
| the ledger | the hand, except D-14 |

**Done, as evidence (with `SPINE_TEST_WORKER=<id>`, one container each)**
- `python3 -m unittest packages.spine.tests.test_member_door packages.spine.tests.test_journey_1_member_reports packages.spine.tests.test_deflection_channel packages.spine.tests.test_disposition_preflight` → `OK`.
- `python3 -m unittest packages.spine.tests.test_stranger packages.spine.tests.test_archmap packages.spine.tests.test_capability_ledger packages.spine.tests.test_tenancy_guard packages.spine.tests.test_readability_floor packages.spine.tests.test_console_route_guard packages.spine.tests.test_suite_integrity packages.spine.tests.test_fictional_register` → `OK`.
- Because `ReportOut` gains a field, run the other modules that POST reports: `test_api`, `test_full_loop_rehearsal`, `test_governed_handoff`, `test_governed_handoff_races`, `test_intake_interstitial`, `test_journey_4_maintainer_recovers`, `test_living_loop`, `test_overlay_release`, `test_process_export` → `OK`.
- `npm --prefix web test` → all pass; `npm --prefix web run build` → exit 0.
- `python3 tools/archmap.py > ARCHITECTURE_MAP.md` gives no diff at the tip.
- For NP-1: `test_notice_page` and `test_journey_3_recipient_guided`, plus the second list → `OK`.
- The full oracle is the orchestrator's.

**Ledger moves** (the hand's, on landing, ruling 125)
- MB-1: J-1 stays AMBER (text changes); **J-1.interrupted RED→AMBER** (a lost receipt still waits on MB-2; the words are drafts); J-1.outsider stays AMBER (the mechanism, and "no screen links to the read", change).
- NP-1: J-3 stays AMBER, with its content clause re-worded; R-S7.page stays GREEN.
- M1 qualifies for E\* by §2's letter, but joins only by the hand's dated append.

## §9 What I could not establish

- **The runtime of M1 to M7, J1 and N1 to N5.** I ran no database test. Measure: each module in a worker container.
- **Shard times after the re-deal.** 77 modules move, so the 1be34465 times do not predict them. Those times were 927.1 s (✗), 733.9, 667.6, 545.2, 585.4 and 1188.2 s (C `whole-output.txt:2-6`, :32). Measure: a whole shards run.
- **The SPA bundle's gzip size.** The only figure I have is Dockerfile:5's quoted "320 KB". Measure: `npm --prefix web run build`, then the size of `web/dist/assets`.
- **Whether `spine_app` may SELECT `spine.tenants` and the other tables the status read joins.** I read 0116's grants for schema `graph` only. M3 measures it.
- **Whether a `manual_route` payload carries `reached`.** I did not read it. M5 exercises the fallback when it is absent.
- **Whether the `html.parser` extraction matches a multi-line signed body.** The fixture's body is one line.
- **The in-flight `sms_inbound` and inbound-adapter units' branches.** I did not read them.
- **The exact textual merge of NP-1 with r17.** It needs a trial merge at integration.
- **The founder's design direction** (server or SPA pages) is his choice.

## Closure

- My detached worktree was removed: `git worktree list | grep -c 4732` → 0.
- I created no container: `docker ps -a | grep -c 4732` → 0.
- I wrote only `<S>/4732/ride_back_r17.py`, a `git show` extract of r17's `ride_back.py` for reading, plus the worktree, now removed.
- No report file was written; the harness refuses one, so this text is the plan.
