*Saved by the orchestrator from investigator 4732 (MB-1/NP-1 plan v2)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# INVESTIGATOR 4732 — PLAN v2 for MB-1 (the receipt's door) and NP-1 (the notice page carries its guidance)

This v2 replaces v1 whole. It is built on `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`. **Neither unit needs a migration.**

## What changed since v1, and why

| # | change | why (door 4740 finding, or the hand's decision) |
|---|---|---|
| 1 | The base is `d3c31be4`: `main` plus the ride-back pair, the ratified canon texts and two small cures. Every anchor is re-read there. | A10; the coordinator's base. |
| 2 | The refusal page and the outage page carry the hand's words under ruling 100, not drafts. The title they share is the hand's too. Every status word stays a draft, reachable only on a fictional campus. | B1 cure (a), the hand's decision. It is recorded as a presumed ruling he can strike. |
| 3 | The module is `packages/spine/api/receipt_door.py`, imported as `receipt_door`. `_place_of` is called with its real signature. The refusal is returned as an `HTMLResponse`, never an `HTTPException`. | A5 |
| 4 | The one-spelling check: the decoded bytes are re-encoded, and the result must equal the input. | A6. My drive: 0 of 4,042 single-character substitutions open anything. |
| 5 | The route reuses the pair's page shell `ride_back._html`, its `SAFETY`, `DRAFT_MARK` and `_place_of`, and `app.py`'s `_PAGE_HEADERS`. There is no third copy of the shell. | A10 |
| 6 | M1's GETs run as `spine_app`. The old M3 is removed. | A3: its σ reddens M1. |
| 7 | Every first red is either a reachable assertion or a named ERROR. M2, M4, M5 and M7 are restructured. | A4 |
| 8 | M5 gains a two-campus case (the tautology σ, run as the bypassing role) and an escaping case (a label with `<` and `&`). | A7, A17 |
| 9 | The rewritten teeth keep or strengthen what they replace: the deflection snapshot, a valid receipt over no report, whole-answer equality, and N5's added leg. Journey 1 references words only through module constants. | A8, A9 |
| 10 | The preflight rewrite sets `resolve='owner_assigned'` beside `base='active'`. | A2 |
| 11 | D-1's obligation is written into the module docstring, the maker's brief and the ledger line. The 503's log line carries no ids. The access log's copy of the capability is named. | A11 |
| 12 | A merged card gets its own draft. The unknown-state sentence is reworded so it is true in every case it covers. The reopened page's default draft explains nothing (F-1 asks about the fuller one). | A12, A13 |
| 13 | M6 asserts that every sentence of the words table is 20 words or fewer, using the floor's own splitter. Its subject is named: `BASE_KEY`, `RESOLVE_KEY`, the words table. | A14, A19 |
| 14 | "DRAFT, not locked" appears once beside each new member-page element (the status page, the web receipt, and the deflection link if D-9 is taken). W1 witnesses it. | A15 |
| 15 | Rows J-1, J-1.interrupted and J-1.outsider, and matrix row M, change in MB-1's landing. Matrix row N changes in NP-1's. The RED→AMBER move names its half. The banner says a lost link cannot be given again. §3 says a queued web reporter gets no receipt. | A16 |
| 16 | F-3 is offered a narrower SQL. F-4 is reworded: both options conform to canon. F-2 lists every closing page. | A18, A1, A13 |
| 17 | `create_report` reads the campus flag inside its existing overlay statement. A failed mint answers `receipt: null`, never a 500. | A20 |
| 18 | The owner table and the register entries are completed. | A21 |
| 19 | `include_in_schema=False` on `/r/{receipt}`. The dev proxy is named. The claim "the body labels itself" is corrected. | A22 |

## Basis

**Tips**
- Base `d3c31be4` (in W2, which I read in my own detached worktree, now removed).
- `git log aec4670b..d3c31be4` lists 16 commits.
- `git diff --stat 8255e63d d3c31be4` touches only `ARCHITECTURE.md`, `design/console/DESIGN.md` and `web/src/console/Holds.test.tsx`. So v1's r17 product reads still hold.
- Records C at `6f5db3c3`, read-only: door 4740's report, rulings 150-156, and PR-180 to PR-186.

**Effort.** My definition pins extra-high (the founder asked for high); I ran as defined.

**What I ran.** No database, no container, no npm. All drives are stdlib or no-DB imports:
- `partition()` at `d3c31be4`: `test_member_door` → shard 5; 77 of 153 modules move. Sizes go from [26, 26, 26, 25, 25, 25] to [26, 26, 26, 26, 25, 25], and `check_complete` gives `[]`. `test_notice_page` 4→5, `test_stranger` 1→2, `test_readability_floor` 6→1, `test_tenancy_guard` 6→1, `test_verification` 3→4. Journeys 1 and 3, the deflection test and the preflight test stay put.
- The floor extractor at `d3c31be4`: member surface 40 sentences, 38 at 20 words or fewer, 95.0 %.
- Word counts of every proposed sentence with `test_readability_floor._sentences`: all at or under 20 (§3).
- `<S>/4732/py/receipt_v2_drive.py` (stdlib, Python 3.14.3).
  - "len 43 opens True".
  - "single-char substitutions tried 4042 that open anything: 0". A substitution is each of the 43 positions × each printable ASCII character 33-126 plus 'é', minus the original.
  - Other campus, raw report id, "x", a trailing "=" and a rotated key are each refused.

**Where the door is wrong by the bytes.** I found none of its findings wrong.
- A3 holds: `assert_session_tenant` raises `ValueError` on any role when `app.tenant_id` is unset (`tenancy.py:102-113`).
- A5's `_place` signature holds: `(conn, *, tenant_id, entities)` (`templates.py:289`).
- A22 holds: `ordinary.critical` and the correction open with `{instruction}` (`0106:124`, :162).
- One addition to A16: matrix row **N** (:25), "Notice content is explicitly not published here yet", also changes, in NP-1's landing.

## §0 What exists at `d3c31be4`

### The receipt today

| channel | what the reporter gets | where |
|---|---|---|
| web, admitted | `{disposition, card_id, report_id, emergency_redirect, safety_line_elevated}`. The banner shows `card_id.slice(0, 8)` and says "you can ask about this report with that reference"; no route accepts that. | `app.py:623-660`; `ReportPage.tsx:160-167` |
| web, queued (damper overflow) | no ids; "It does not have a reference number until then." | `app.py:642-649`; `ReportPage.tsx:169-181` |
| web, tripwire | the deflection screen, no reference | `ReportPage.tsx:88-100`, :211-238 |
| SMS | reply text only, with no id | `app.py:814-829` |

### The member read (`report_read`, `app.py:522-564`)
- **What it answers.** 200 `{"state":"reentered_triage","words":REENTERED_TRIAGE}` only for a `triaged` card with a staged `card.reterminalized` whose payload carries `verdict_error`. Everything else is one flat 404, `{"detail":"Nothing to tell on this report."}`. A non-UUID gets 422.
- **Its key is not secret.** It is keyed by `report_id`, which the open queue serves to anyone (journey 1 :210-214) and which is sealed as `report_ref`.
- It seals nothing and bounds no attempts.
- `REENTERED_TRIAGE` (:383-395) is the hand's under ruling 100, "his to strike or amend", and is served on any campus. That is B1's precedent.

### The notice page (`app.py:986-1149`; `_notice_html` :1248-1335)
- **The token read.** The SELECT runs :1061-1071. The pair's ask-page miss branch runs :1073-1095, and an unknown token still gets 404 JSON (:1095).
- **What the page prints:**
  - the h1 "Campus notice";
  - a banner per state or clock (`LIVE_STATES` :675, `OVER_STATES` :693, `UNKNOWN_STATE` :701);
  - the triad `Owner:` / `Approved by …` (:1275-1278, :1301-1302);
  - "This page carries the record of who authorized this notice. The notice's own content is not published here yet." (:1306-1307);
  - the fetch sentence (:1326-1333) and "If this is an emergency, call 911." (:1334).
- **Headers.** The pair defined `_PAGE_HEADERS` at :1340-1342.
- **The signed words it does not show.** The wire sends `f"{rendered}\n{base}/n/{page_token}"`, with `rendered = artifact["rendered_body"]`. `send.signed_words(artifact)` is the one lawful reader (`send.py:778-800`).
- **What a correction carries.** `correction.issued` carries an optional `corrects_notice_id` (`correction.py:40`, :93-104). Nothing moves the corrected notice's state.

### The pair's reusable parts (`ride_back.py`)

| name | where | what it gives |
|---|---|---|
| `SAFETY` | :116 | "If this is an emergency, call 911 or campus safety now.", the seated §1 sentence, byte-equal to `SMS_SAFETY_LINE` `app.py:234-235` |
| `DRAFT_MARK` | :120 | "DRAFT, not locked" |
| `_place_of(conn, tenant_id, card_id)` | :321-339 | Reads the newest `ROUTING_LITERALS` payload with `reached`, then `_place`, then the person-data check. Raises `ValueError` or its subclass `PersonDataInNotice`; `page` catches `ValueError` (:823-826). |
| `_html(title, *parts)` | :800-809 | D-3's shell: `lang`, charset, viewport, escaped title; appends `<p><small>DRAFT, not locked</small></p>` |
| the `t.synthetic` join | `_LIVE_TOKEN` :792-797 | the fictional enclosure |

`reached` is the route's known input entities (`route/resolve.py:164-166`). On the living campus it is `[HALL]`, so the place is "Loop Hall".

### The store
- **Row checks** (0003:47-78): the base, resolve and overlay CHECKs; I2, I3, I4, I7.
- **The deferred hold trigger** (`0126:174-176`) refuses a terminal only with an unserved audience or a live notice.
- **Transitions** (model.py): `routing_success` :256, `routing_exception` :262, `manual_route` :267, `merge` :288, `reopen_for_correction` :321, `reopen_verdict_error` :342.
- **`merge`** is "operator-ratified duplicate merge (points at survivor)" (`ARCHITECTURE.md:1476`). It has no product caller; `worker.py:436` says it "needs §5.2's card merge, which is unbuilt".

### Roles
- `spine_app` (NOBYPASSRLS) holds `SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine`, `SELECT ON ALL TABLES IN SCHEMA graph` and `EXECUTE` on spine functions (0116:38, :45-52, :62-63), with default privileges for later tables (:68-78).
- `graph.nodes` is a definer view filtered by `spine.current_tenant()` (0031:175-195).

### Incumbent witnesses at `d3c31be4`
- **Journey 1 (bound):**
  - `SESSIONLESS` :182-208 (the member read at :183);
  - ① :395-399; ② :424-428;
  - ④'s census :459-466 and `nowhere` :467-472;
  - the probe ids :536-537;
  - `mine` :619; `untold` :621-628, called at :678, :694, :702 and :738;
  - ⑥b :714-720;
  - its local `receipt` variable is the POST's dict (:319-324, :395).
- **Journey 3 (bound):** `said` at :313, the page at :323, the line tuple :332-338.
- **`test_notice_page`:** :255-277 (pins "not published here" at :276), :416-489, :606-643, the node-seed tuple :173-176.
- **`test_deflection_channel`:** :256-271, and the `SET ROLE spine_app` pattern at :273-292.
- **`test_disposition_preflight`:** :146-164. It is also A1-2's file (program :421).
- **`a11y.test.tsx`:** :173-217.

## §1 The design

### 1.1 In one paragraph

**MB-1 (the receipt's door)**
- `POST /api/reports` returns `receipt`, an HMAC capability over (campus, report). Only a fictional campus gets one.
- `GET /r/{receipt}` replaces the member read in place (`report_read`).
- It is server-rendered with the pair's shell and states that one report's status. Seated words are used where they apply; marked drafts otherwise.
- On a campus that is not fictional, or for any receipt that does not verify, it answers one flat page in the hand's words. A receipt that does not verify opens no connection.
- It writes nothing.
- **Function and look are separate.** The function is `receipt_door.status()`, the key tables and the words. The look is `receipt_door.render()` over `ride_back._html`.

**NP-1 (the notice page)**
- The page shows `signed_words(artifact)`, byte-equal to the wire's text before the link.
- A notice named by a staged `correction.issued` keeps today's page without its words until the founder rules (F-3).

### 1.2 The capability (`receipt_door.token` / `read`)

**`token(tenant_id, report_id) -> str`**
```
urlsafe_b64(report_uuid.bytes + HMAC-SHA256(session._secret(),
            b"libration.receipt\x00" + tenant_uuid.bytes + report_uuid.bytes)[:16]).rstrip("=")
```
It is 43 characters and pure.

**`read(s, tenant_id) -> str | None`** (no database). It returns `None` on the first failure:
1. `len(s) != 43`, or `s` is not ASCII.
2. `base64.b64decode(s + "=", altchars=b"-_", validate=True)` raises `ValueError`, or does not give 32 bytes.
3. **The one-spelling check:** `urlsafe_b64encode(raw).rstrip(b"=").decode() != s`. This refuses the three sibling last characters and `+`/`/`.
4. The MAC fails `hmac.compare_digest` against the MAC recomputed with this process's tenant.

It returns the report uuid. Do **not** use `session._b64d`; it is lenient.

**The receipt carries the report id in clear.** Only the stdlib is available (`pyproject.toml` pins no crypto library). Today that gives nothing the open queue does not. Once Q-13 closes, it names the id that keys `POST /api/reports/{report_id}/deflection-rendered`. That is one of D-1's triggers.

**D-1's obligation.** It goes verbatim into the module docstring, the maker's brief and the J-1.outsider ledger text:
> "Before any real campus: this receipt is keyed by the operator-session secret `SPINE_SESSION_SECRET`, so rotating that secret voids every receipt a person holds; a dedicated receipt key held as current-plus-previous, or a stored per-report token, is owed first (PR-184)."

`ponytail:` one key, no keyring. The upgrade is the one named above.

### 1.3 The route (in `app.py`, at `report_read`'s place)
```python
@app.get("/r/{receipt}", response_class=HTMLResponse, include_in_schema=False)
def report_read(receipt: str) -> HTMLResponse:
```
- `include_in_schema=False` because this is a person's page, not the typed API, and the parameter can never 422. The precedent is the catch-all at :1625 and :1633.

1. `rid = receipt_door.read(receipt, tenant_id)`. If `None`, return `HTMLResponse(receipt_door.refused_page(), status_code=404, headers=dict(_PAGE_HEADERS))`. **No connection is opened.**
2. `with _conn() as conn`: `set_config('app.tenant_id', …)`, then `st = receipt_door.status(conn, tenant_id, rid)`.
3. On `psycopg.Error`, return `HTMLResponse(receipt_door.unavailable_page(), status_code=503, headers=…)`. Log `logging.getLogger(__name__).warning("receipt door: the status read failed (%s)", type(exc).__name__)`. **The log names neither the receipt nor the report id.**
4. If `st` is `None`, return the refused page (404), the same bytes as step 1.
5. Otherwise return 200 with `receipt_door.render(st)`.

The parameter name `receipt` does not shadow the module, because the module is `receipt_door`.

**`status(conn, tenant_id, report_id) -> Status | None`**
- Call `assert_session_tenant(cur, tenant_id)`, then one statement:
  ```sql
  SELECT r.card_id, c.base, c.resolve,
         EXISTS (SELECT 1 FROM spine.event_staging s WHERE s.tenant_id = c.tenant_id AND s.card_id = c.card_id
                 AND s.literal = 'card.reterminalized' AND s.payload ? 'verdict_error'),
         (SELECT s.payload->>'owner_ref' FROM spine.event_staging s WHERE s.tenant_id = c.tenant_id
                 AND s.card_id = c.card_id AND s.literal = 'route.resolved'
                 ORDER BY s.created_at DESC, s.staging_seq DESC LIMIT 1)
  FROM spine.reports r
  JOIN spine.cards c ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id
  JOIN spine.tenants t ON t.tenant_id = r.tenant_id AND t.synthetic
  WHERE r.tenant_id = %s AND r.report_id = %s
  ```
  - Write it as adjacent literals. Tooth two reads each constant; the join legs and `r.tenant_id = %s` carry the scoping.
- `key = "returned"` if `base == 'triaged'` and the `verdict_error` seal exists (the incumbent predicate, byte for byte). Otherwise `BASE_KEY[base]`; where that is `None`, `RESOLVE_KEY[resolve]`.

| `BASE_KEY` | key |
|---|---|
| `received`, `understanding`, `triage_review`, `triaged` | `received` |
| `routing_exception` | `unrouted` |
| `active`, `resolved_pending_proof` | `None` (decided by resolve) |
| `resolved` | `closed_verified` |
| `closed_unverified` | `closed_unverified` |
| `closed_not_campus` | `not_campus` |
| `merged` | `merged` |
| `reopened_for_correction` | `reopened` |

| `RESOLVE_KEY` | key |
|---|---|
| `none` | `unknown` |
| `owner_assigned`, `acknowledged`, `in_progress` | `routed` |
| `work_done`, `verified_resolved` | `done` |
| `closed_unverified` | `unknown` |

**Filling the slots.** Only for `received`, `routed`, `done`, `closed_verified` and `closed_unverified`:
- `place` = `ride_back._place_of(conn, tenant_id, card_id)`; on `ValueError`, `None`.
- `role` = `SELECT label FROM graph.nodes WHERE release_id = %s AND node_id = %s AND node_type = ANY(%s)`, with `graph_release_in_force(conn)`, `owner_ref` and `ROLE_TYPES = ("duty_seat","response_team","org_unit")`. A `non_fictional_pii` hit, or no row, gives `None`.
- The raw `owner_ref` is never printed.

`Status(key, card_id, place, role)`. `card_id` is never rendered.

**What VR-3 needs from this door, and nothing is built for it:**
- `read()`, to authorize a later answer POST keyed by the receipt;
- `Status.card_id`, to find the ask;
- `render()` gaining a parameter for the question's form. VR-3 adds that parameter; MB-1 does not.

### 1.4 The page (`receipt_door.render`, `refused_page`, `unavailable_page`)

**Order on the status page:**
1. `<p>SAFETY</p>`
2. `<h1>TITLE</h1>`
3. the state paragraph(s): seated sentences as `<p>…</p>`, drafts as `<p>… <small>DRAFT — not seated</small></p>`; `not_campus` is two paragraphs (seated, then draft); `returned` is `<p>REENTERED_TRIAGE</p>`
4. `<p>D11 <small>DRAFT — not seated</small></p>` at `received`, `unrouted`, `routed` and `reopened` only
5. `<p>D12 <small>DRAFT — not seated</small></p>`
6. `ride_back._html(TITLE, …)` appends "DRAFT, not locked" once.

- Each filled sentence is escaped with `html.escape(sentence.replace("{place}", place).replace("{owner role}", role))`. **Every slot is escaped** (A17).
- `refused_page()` = `_html(TITLE, p(SAFETY), h1(TITLE), p(REFUSED))`.
- `unavailable_page()` = `_html(TITLE, p(SAFETY), h1(TITLE), p(UNAVAILABLE))`.
- The look is D-3's server shape, the same as the ask and notice pages. The member design round replaces `render` and `_html` only.

### 1.5 The web receipt (`web/src/ReportPage.tsx`)
- `Result` (:18-23) gains `receipt: string | null`.
- The admitted banner (:160-167) keeps "Received." and "Your report is on the record." and drops the `card_id` fragment and both false clauses.
- **When `receipt` is set it adds:**
  - D15 with `DRAFT — not seated`;
  - `<a href={`/r/${receipt}`}>Your report's status</a>`;
  - one "DRAFT, not locked" beside the link (A15; the Ledger precedent, `Ledger.tsx:363`).
- If D-9 is taken, the non-queued deflection (:226-231) gains the same link and mark at its foot.
- The queued banner is unchanged: a queued report has no report and no receipt.

### 1.6 `create_report` (:623-660)
The overlay statement (:653-656) becomes:
```sql
SELECT c.overlay, t.synthetic FROM spine.cards c JOIN spine.tenants t ON t.tenant_id = c.tenant_id
WHERE c.tenant_id = %s AND c.card_id = %s
```
Then `receipt = receipt_door.token(...)` only if `synthetic`, inside `try/except Exception → None`. The warning names no id. No statement is added after the save.

**The one import line** goes beside the late imports (:102-113). The pair's `ride_back` import sits at :32.

### 1.7 NP-1
**The read**
- The SELECT (:1061-1071) adds `a.artifact` and:
  ```sql
  EXISTS (SELECT 1 FROM spine.event_staging s WHERE s.tenant_id = n.tenant_id AND s.card_id = n.card_id
          AND s.literal = 'correction.issued' AND s.payload->>'corrects_notice_id' = n.notice_id::text)
  ```
- Unpack at :1096-1097.
- `words = None if corrected else signed_words(artifact)`. Add `signed_words` to the `notify.send` import (:39-41).

**The render (`_notice_html`)**
- When `words` is set, put `<p id=notice-words style='white-space:pre-line'>{esc(words)}</p>` after the banner and before `Owner:`, and omit :1306-1307.
- Otherwise leave the page unchanged.
- The mark comes before `</body>`.

**No new sentence.** The existing h1 "Campus notice" labels the words. v1's "the body labels itself" was false: `ordinary.critical` and the correction open with `{instruction}` (`0106:124`, :162). The page shows the message exactly as sent, including its sentence "Open the link in this message …".

**NP-1 does not touch the ask branch** (:1073-1095).

### 1.8 Failure handling

| event | MB-1 | NP-1 |
|---|---|---|
| a worker dies | N/A: reads only | unchanged |
| the database refuses or is down | 503 with the hand's words (on any campus); the log carries no id | a 500 today; owed (D-12) |
| no graph release, no routing seal, no role node | the draft fallback | `signed_words` is None: today's sentences |
| the clock moved | nothing on the page is time-bearing | today's clock logic |
| a race, or a human acting at that moment | one statement, one snapshot; the graph read is a second statement; `no-store` | same |
| a session is interrupted | there is no session | — |
| the approval is stale | N/A | the words of the approval the row names (the wire's reader) |
| the key is unset or rotated | every receipt gets the refused page | — |
| the campus is flipped to non-synthetic | the refused page (the read re-checks); the POST answers `receipt: null` | — |
| a malformed receipt, or a MAC that fails | refused before any connection | uuid path unchanged |
| **the POST's overlay read fails after the report is saved** | a 500 after the save. **This is not new:** the statement is today's; MB-1 adds no statement. | — |
| **the mint fails after the report is saved** | `receipt: null`, never a 500 | — |
| idempotence | a pure read | counting unchanged |

**Access logs.** The receipt rides in the request path. uvicorn's default access log (the image's command, Dockerfile:123, sets no `--no-access-log`) records it, as it records `/n/{token}` and `/stop-email/{token}`. So whoever reads the API's access log can open that page until the key rotates. **Owed before a real campus, with D-1:** an access log that does not keep the path.

## §2 What the machine may not do

**The receipt's door never shows:**
- any other report, `reporter_ref`, a contact, or an operator's name (neither the raw `owner_ref` nor an approver);
- the reporter's words, `report_id`, `card_id`, the audience, a recipient, a literal, or a reason a human typed.

**It never:**
- writes a row, a seal or a counter, or moves an overlay (`redirect.deflection_sealed` stays with its POST route);
- accepts a public id as a receipt;
- varies its refusal;
- renders a draft on a campus that is not fictional. The refused and outage pages use only the seated safety sentence, the hand's words and the ruling-147 mark;
- promises an appeal before MB-4, a callback or a time;
- sends anything.

**The notice page never shows:** another recipient, the audience count, the email-stop link, any token, `approval.reason`, a correction's words or harmed recipients, or a read claim. A notice a correction names does not show its words, by default.

**What stays with people:** the appeal (MB-4), the code door to the whole record (MB-2), a correction and its confession, the seating of words, and the design choice.

## §3 What a person sees (the words)

Every sentence below measures 20 words or fewer with the floor's own splitter.

### The hand's words under ruling 100
Shown on any campus, and marked in the code as the hand's, his to strike or amend (A):
- **TITLE:** "Report status". A title changes no promise.
- **REFUSED (404):** "This link does not open a report here. Check that the whole link was copied. To tell the campus about a problem, make a new report."
  - The first sentence is true for every cause: unknown, forged, another campus, rotated key, mistyped.
  - The other two name acts a person always has.
  - Nothing is promised, and no cause is claimed.
- **UNAVAILABLE (503):** "This page cannot be shown right now. Please try again later." It is true when the database cannot answer, and it claims nothing about any report.
- **`REENTERED_TRIAGE`:** unchanged (`app.py:391-395`). It moves into `receipt_door`.

### The status words, by state (fictional campus only)
S = seated at `SEATED_SENTENCES_2026-09-24.md`:line. D = DRAFT, not seated.

| key | words |
|---|---|
| `received` | S:50 if a routing seal names a place; otherwise **D2** "We have your report. It is with the campus. This page will say what happens next." Then D11. |
| `returned` | `REENTERED_TRIAGE` |
| `unrouted` | **D3** "We have your report. The campus has not yet decided who will handle it. A person will look at it next." Then D11. |
| `routed` | S:51 "Your report about {place} has been given to {owner role}." when both slots fill; otherwise **D4** "Your report has been given to the people responsible for it." Then D11. |
| `done` | S:52, otherwise **D5** "The work you reported has been recorded as done." |
| `closed_verified` | S:53, otherwise **D6** "Your report is closed. The fix held." |
| `closed_unverified` | S:54, otherwise **D7** (S:54 without "about {place}") |
| `not_campus` | S:55's first sentence, then **D8** "If you think that is wrong, report it again and say why." (F-2) |
| `reopened` | **D9** "Your report was opened again. We do not know yet what happens next." (F-1 asks about the fuller form) Then D11. |
| `merged` | **D10m** "Your report was joined with another report of the same problem. The campus handles them together." (canon :1476) |
| `unknown` | **D10** "The campus has your report, but this page cannot say where it is now." It is true for any unmapped tuple. |

**Lines on every status page**
- **D11** "You do not need to report it again." Shown for `received`, `unrouted`, `routed` and `reopened` only.
- **D12** "Anyone with this link can see this page, so keep it to yourself."

**The web receipt**
- **D15** "Keep this link to see what happens to your report. We cannot give it to you again." The link text is "Your report's status".
- **MB-1s, later:** **D16** "Keep this link to see what happens to your report:" followed by the link.

**Measured word counts per sentence:**
- the hand's: REFUSED [8, 7, 11]; UNAVAILABLE [7, 4];
- the drafts: D2 [4, 5, 7]; D3 [4, 10, 7]; D4 [11]; D5 [9]; D6 [4, 3]; D7 [4, 8, 10]; D8 [12]; D9 [5, 8]; D9b [17, 8]; D10 [14]; D10m [11, 5]; D11 [8]; D12 [13]; D15 [10, 7]; D16 [10];
- `REENTERED_TRIAGE` [6, 18, 14, 9, 8].

A filled slot with a long label can push S:51 past 20 words. That depends on the data and is named, not closed.

### Who sees what
- **A web reporter on a fictional campus.** "Received.", D15, the link and the mark. The page works days later, twice, and on any device.
- **One who closed the tab before keeping the link.** Nothing can give it again; D15 says so. They can report again, and MB-2's code door is the later cure.
- **A queued web reporter.** No receipt at all: no report exists yet. The banner already says it has no reference number.
- **A texter.** Nothing new until MB-1s.
- **Someone holding a forwarded link.** That report's status and nothing about any person; D12 says so.
- **A guessed or broken link.** REFUSED.
- **A recipient (NP-1).** The words they were sent, under the h1, still shown after the notice ends.
- **Operators, maintainers and verifiers.** Nothing new.

### Accessibility, tied to `design/ACCESSIBILITY_MATRIX.md`

| criterion (matrix line) | how it is met | witness |
|---|---|---|
| 3.1.1 (:89) | `lang=en` (through `_html`) | M1 |
| 2.4.2 (:79) | a title | M1 |
| 1.3.1 (:58) | one h1 | M1 |
| 1.3.2 (:59) | safety first | M1's ordered text list |
| 2.4.4 (:81) | the link's name | W1 |
| 4.1.3 (:101) | the existing live region `ReportPage.tsx:139-145` | incumbent a11y :191-217, plus W1 |
| 2.1.1, 2.2.2, 2.3.1 (:72, :76-77) | no control, motion or script | — |
| 1.4.3, 1.4.4, 1.4.10 | the D-3 shape; manual | owed to the auditor (ruling 141) |

Matrix 3.1.1 (:89) says N/O show no html language. That is false: `lang=en` is at `app.py:1295` and in `_email_stop_html`.

## §4 The paths

### MB-1-W (the witness maker)
- `packages/spine/tests/test_member_door.py`, new.
- `packages/spine/tests/test_journey_1_member_reports.py`, bound (J1).
- `tools/stranger_sources.json`: journey 1's digest only. This is ruling 123: record the refusal first, one digest, an ordinary door, a second door, a register entry, a revert path and a digest line.
- `packages/spine/tests/test_deflection_channel.py`, one test.
- `packages/spine/tests/test_disposition_preflight.py`, one test, renamed.
- `web/src/a11y.test.tsx`: W1 (and W1b).
- `ARCHITECTURE_MAP.md`, regenerated.

### MB-1-B (the builder)
- `packages/spine/api/receipt_door.py`, new.
- `packages/spine/api/app.py`:
  - move `REENTERED_TRIAGE` and its comment (:383-395) out;
  - delete `ReportReadOut` (:398-400);
  - `ReportOut.receipt` (:360-375);
  - `create_report`'s overlay statement and mint (:650-660);
  - `report_read` (:522-564);
  - one import near :102-113.
- `web/src/ReportPage.tsx`.
- `ARCHITECTURE_MAP.md`, regenerated.
- The same landing also carries:
  - `exchange/CAPABILITY_LEDGER.md` rows J-1 (:222) and J-1.outsider (:238): words, and the mechanism `route:GET /r/{receipt}`, which the ledger test requires;
  - `design/ACCESSIBILITY_MATRIX.md` row M (:29) and 3.1.1 (:89).
  - J-1.interrupted's state move (:230) is the hand's, in the landing (D-14).

### NP-1-W and NP-1-B
- **NP-1-W:** `test_journey_3_recipient_guided.py` (bound), journey 3's digest in `tools/stranger_sources.json`, and `test_notice_page.py`.
- **NP-1-B:** `app.py` (:39-41, :1061-1097, :1248-1335), the map if it changes, and matrix row N (:25) in the same landing.

### Instruments and their lawful moves

| instrument | move |
|---|---|
| `test_migrations`, `test_tenant_coherence`, `test_rls_probe`, `test_access_matrix`, `db/apply_harness.py` | none: no database object |
| `test_console_lexicon`, `DESIGN.md` §11, `test_human_act_actor`, `test_notice_templates`, `test_statespec`, `test_console_route_guard` | none |
| `test_living_loop` (bound) | imported only |
| `test_capability_ledger` (bound) | unchanged; kept green by J-1.outsider's route |
| `test_archmap` | regenerate |
| `test_suite_integrity` | own `start_db`; no skips |
| `test_tenancy_guard` | scoping in each literal; `assert_session_tenant(cur, tenant_id)` |
| `test_readability_floor` | exactly at 95 %: add no sentence over 20 words and keep 38 or more short ones |
| `test_stranger` | `check_source` must pass after each re-binding |
| `test_fictional_register` | fictional data only |
| vitest a11y :173-217 | 'Received' stays when `receipt` is absent |

**No sealed path** and no canon file is on any list.

## §5 The witnesses, red first

**The class.** `MemberDoor` in `test_member_door.py` (shard 5):
- `setUpClass`: `db_util.start_db()`, then `test_living_loop.prepare_living_campus(cls)` (:404).
- Methods assigned from `living.LivingLoop` as journey 1 does (:247-249): `_beat`, `_understanding`, `_notice_of`, `_work_orders_of`, `_tuple_of`, `_sign_in`, `_authority`, `_one_authority`, and `_close_the_circuit` in `setUp`.
- **Order:** M1 sorts first (`test_a_MEMBER…`). Later tests run no beat.

**Imports.** Witnesses import `receipt_door` inside the body, after their first assertion.

**The page-reading helper.** `_page_texts(html) -> list[str]`: stdlib `html.parser`, the text of each `<p>`/`<h1>` in order, whitespace-joined. It is defined in journey 1 (bound, reviewed by the re-binding), and `test_member_door` imports it from there.

Every run is finite: no sleep, no clock override (beats pass the incumbent `now=NOW`), no trigger disablement.

**M1, the end to end: `test_a_MEMBER_holds_her_RECEIPT_from_REPORT_to_CLOSE`**
- *Failure mode:* the member cannot follow her report through its states, or a restricted-role deploy cannot read it.
- *Steps:*
  1. POST as `wren@example.edu`; `receipt = created.json().get("receipt")`.
  2. GET: received.
  3. BEAT, then GET: routed, "Your report about Loop Hall has been given to Loop Facilities." (DESK is `duty_seat` "Loop Facilities", `test_living_loop.py:435-437`).
  4. `_to_the_gate`'s steps inlined (:2525-2576). After `record_poll(... "closed")`: done. After attest: done (D-6).
  5. `_authority()`, `_one_authority(sign)`, a beat with the CA: closed_verified.
  6. The received GET again, then on a fresh `TestClient`: byte-equal. The `event_staging` count is unchanged across the GETs.
- **Every GET runs as `spine_app`**: `_conn` is patched to `SET ROLE spine_app`, the pattern of `test_deflection_channel.py:278-292`.
- *Assertions:*
  - 200 and the three headers;
  - `_page_texts == [SAFETY, TITLE, <state paragraphs>, …, DRAFT_MARK]`, built from `receipt_door` and `ride_back` constants;
  - none of `report_id`, `card_id`, the reporter, the words, `seat-loop-desk`, `dean-rivera`.
- *First red:* `assertIsNotNone(receipt)`. `ReportOut` has no field, so `.get` gives `None`.
- *σ:*
  - (a) `create_report` omits the receipt;
  - (b) `RESOLVE_KEY["owner_assigned"] = "received"`;
  - (c) delete the route's `set_config`: `assert_session_tenant` raises;
  - (d) delete both `set_config` and `assert_session_tenant`: under `spine_app`, RLS hides the rows and the page is REFUSED. **Only a restricted-role run catches (d).**
- *Seconds:* not measured. The program forecasts +40 s.

**M2: `test_every_BAD_RECEIPT_gets_ONE_flat_page_and_opens_NO_connection`**
- *First,* before any import: `GET /r/x` → 404 whose `_page_texts == [SAFETY, "Report status", REFUSED, DRAFT_MARK]`, with SAFETY and DRAFT_MARK from `ride_back` and the rest written out, since the module cannot be imported yet.
  - **The first red is this assertion:** the base answers `{"detail":"Not Found"}`.
- *Then,* with `_conn` patched to a recorder that fails if called, the route cases:
  - one flipped character per position (43 requests);
  - her receipt with a zeroed MAC;
  - `receipt_door.token(uuid4(), rid)`;
  - a token made under another `SPINE_SESSION_SECRET`, then restored;
  - the raw `report_id` and `card_id`;
  - `send.email_stop_token(T1, uuid4())`; `session.mint_token(...)`; the receipt plus "=".
  - All must give the REFUSED bytes, the three headers and zero connections.
- *And* `receipt_door.read` over every substitution: 43 positions × (the base64url alphabet + `+ / =`), all `None`.
- *Separately,* a valid MAC over no report, `token(T1, uuid4())`, gives the same bytes; it reaches the database.
- *σ:* skip `compare_digest` (the zeroed MAC opens); drop the re-encode check (a sibling last character opens).

**M4: `test_a_REAL_campus_gets_NO_draft_words`** (SR-5)
- *Steps:* POST gives a receipt (**first red** `assertIsNotNone`). GET gives 200. Then `UPDATE spine.tenants SET synthetic=false` (precedent `test_governed_handoff_races.py:1667`, restored by `addCleanup`).
- *Assertions:* the GET now gives the REFUSED bytes, and no draft constant appears in the body. A new POST's `receipt` is `None`.
- *σ:* drop `AND t.synthetic` from `status`; or ignore `synthetic` when minting.

**M5: `test_the_STATE_TABLE_says_each_state_in_its_own_words`**
- *Construction:* each case POSTs (**first red** `assertIsNotNone(receipt)`), then direct rows per the preflight precedent. Each move is admissible on a fresh card: no audience, no notice, overlay none (0003's checks; 0126).
- *The cases:*
  - `routing_exception` → D3.
  - `active`/`owner_assigned` with a staged `route.resolved {owner_ref: "dean-rivera", reached: [HALL]}` → D4, and "dean-rivera" absent.
  - `closed_unverified` with resolve `closed_unverified` → D7.
  - `closed_not_campus` → S:55a and D8; "ask for it to be looked at again" absent.
  - `reopened_for_correction` with `prior_terminal` → D9.
  - `merged` → D10m.
  - `active`/`none` → D10.
  - **Escaping (A17):** a new `space` node "Loop <Wing> & Annex" in the release in force, with `route.resolved {reached: [it], owner_ref: DESK}`. Raw `<Wing>` is absent from the body, `&lt;Wing&gt; &amp; Annex` is present, and `_page_texts` has the unescaped sentence. The label is insertable: 0031 and later constrain only `node_id` and the inference fields.
  - **Two campuses (A7), as the bypassing default role:** a second synthetic tenant T2 with a direct report; `token(T1, t2_report)` gives the REFUSED bytes.
- *σ:* print the raw `owner_ref`; `html.escape` removed; `r.tenant_id = %s` → `true` (the T2 case opens).

**M6** (no-DB class): **`test_the_WORDS_are_TOTAL_SEATED_and_SHORT`**
- *Assertions:*
  - `set(BASE_KEY) == {b.value for b in model.Base}`;
  - `set(RESOLVE_KEY) == {r.value for r in model.Resolve}`;
  - every key value has words;
  - every seated constant is a substring of `SEATED_SENTENCES_2026-09-24.md`;
  - every sentence of every constant (seated, drafts, the hand's, `REENTERED_TRIAGE`) has 20 words or fewer by `test_readability_floor._sentences`.
- *First red:* **ERROR** at import: `ModuleNotFoundError: packages.spine.api.receipt_door`.
- *σ:* drop `merged`; alter one byte of S:51; lengthen D12 past 20 words.

**M7: `test_the_door_says_so_when_the_DATABASE_cannot_answer`**
- POST gives a receipt (**first red**). Patch `_conn` to raise `OperationalError`.
- *Assertions:* 503; texts `[SAFETY, TITLE, UNAVAILABLE, DRAFT_MARK]`; under `assertLogs`, the output contains neither the receipt nor the `report_id`.
- *σ:* remove the `except` (the TestClient raises); or log the receipt.

**W1** (vitest, `a11y.test.tsx`)
- The POST mock carries `receipt:'RCPT'`.
- *Assertions:* a link "Your report's status" → `/r/RCPT`; "DRAFT, not locked" exactly once; no ids; no "you can ask about this report"; 'Received' present.
- A mock without a receipt gives no link and no mark.
- *First red:* the link query.
- *σ:* the href from `report_id`; or the mark removed.
- **W1b** (D-9): the same on the deflection.

**J1: journey 1, MB-1-W, first red at ①**
- ① `assertIsNotNone(receipt.get("receipt"))`.
- `SESSIONLESS` :183 → `"GET /r/{receipt}"`. The count stays 23.
- The comment at :169-181 is re-worded.
- ④ :459-466 gives the list `["POST /api/reports", "POST /api/reports/{report_id}/deflection-rendered"]`.
- :467-472:
  - `nowhere = GET /r/` + 43 × "A";
  - her receipt on a fresh client: 200 with the received texts;
  - `/r/{receipt['report_id']}`: `.text == nowhere.text`.
- :536-537 gains `"receipt"`.
- :619 becomes `/r/{smoke['receipt']}`.
- `untold` becomes `told(when, texts)`: whole-list equality plus 200.
  - :678 received;
  - :694 not_campus;
  - :702 reopened;
  - :738 routed, "Your report about Loop Hall has been given to Loop Facilities.".
- ⑥b :714-717 becomes whole-list equality `[SAFETY, TITLE, REENTERED_TRIAGE, D12+mark, DRAFT_MARK]`. The kept-words loop (:718-720) is unchanged.
- All words come through `receipt_door`/`ride_back` constants imported as `door`. The fixture labels are the only literals.
- The docstring (:35, :44-47, :78-84, :102-103, :118-122) is re-worded.

**The two rewrites (MB-1-W)**
- **Deflection :256-271.** First `assertIn(ride_back.SAFETY, GET /r/x .text)` (red at the base). Then `token(self.tenant, report)`: D2 before the return and `REENTERED_TRIAGE` after, **with `self._snapshot(report)` equal around each read**. `token(self.tenant, uuid4())` gives the REFUSED bytes.
- **Preflight :146-164** becomes `test_the_reporters_status_opens_only_through_her_receipt`. The POST's receipt (red at `assertIsNotNone`):
  - `triaged` plus `verdict_error` → `REENTERED_TRIAGE`;
  - `UPDATE base='active', resolve='owner_assigned'` → D4 (no routing seal);
  - `closed_not_campus` → S:55a and D8;
  - `/r/{report_id}` → REFUSED;
  - `self.read(card)` stays interleaved.

**NP-1 witnesses (shard 3 and 4→5)**
- **N1: journey 3's re-binding.**
  - At :334, the "not published" element is replaced by `#notice-words` text == `said`, extracted by a small `html.parser` in journey 3 with no whitespace change.
  - "not published here" is absent; `count(ride_back.DRAFT_MARK) == 1`; "/stop-email/" is absent.
  - First red: the extraction (no such element).
  - σ: delete the words paragraph.
- **N2:** :276 inverted. The words equal `adapter.sent[0][1].rsplit("\n", 1)[0]`.
- **N3:** a staged `correction.issued{corrects_notice_id}` keeps "not published here" and no words.
  - **Green at birth** (precedent PR-171 C2/C3). σ after the build: drop the flag.
- **N4:** built as :416 is. Banner and words together. σ: words only when live.
- **N5:** keep the `people=3` leg, and **add** `email=True, people=2`: no "/stop-email/", no other token, words present. σ: render the whole wire body.
- New suffixes are added to :173-176.

## §6 Decisions for the orchestrator

- **D-1.** Taken with the obligation (§1.2). Its triggers: before any real campus, or when Q-13 closes. Second option: a stored token.
- **D-2.** 43 characters, first. Second: email-stop's 86-character shape.
- **D-3.** Server-rendered, reusing `ride_back._html`, first. Second: inline token values with a drift witness.
- **D-4.** Per-sentence "DRAFT — not seated", plus the page mark once, first.
- **D-5.** The enclosure at both the read and the mint, first.
- **D-6.** `verified_resolved` before `resolved` shows the done sentence, first. Second: the verified sentence.
- **D-7.** `ROLE_TYPES` = `duty_seat`/`response_team`/`org_unit`, first. Second: never fill the role.
- **D-8.** MB-1s after EM-2, with its own journey-1 re-binding, first.
- **D-9.** The deflection's foot link, first.
- **D-10. Register entries,** each its own (PR-175 (8)'s precedent):
  - (1) journey 1's re-binding;
  - (2) the census moves (the `SESSIONLESS` swap, 23→23; ④'s list loses its read);
  - (3) the preflight REPLACE (rename and new comparison);
  - (4) the deflection rewrite (moved privacy-boundary teeth);
  - (5) journey 3's re-binding;
  - (6) `test_notice_page:276`'s inverted pin.
- **D-12.** NP-1's database-failure page is its own later unit, first.
- **D-13.** `test_member_door` (shard 5), first.
- **D-14.** The builder writes the ledger words and J-1.outsider's route, and matrix M; the hand moves J-1.interrupted RED→AMBER in the landing, first.
  - J-1.interrupted AMBER **says which half moved:** "returning with the link, on any device or day, reads her status; a link lost before keeping it still leaves only a new report (MB-2's code door)".
- **D-15.** Matrix row N moves in NP-1's landing.
- **D-16 (A18). F-3's narrower predicate, offered.** Add to the flag:
  ```sql
  OR s.payload->>'corrects_event_id' IN (SELECT e.event_id::text FROM spine.events e WHERE e.tenant_id = n.tenant_id AND e.card_id = n.card_id AND e.payload->>'notice_id' = n.notice_id::text)
  ```
  - That the folded `notice.approved` payload keeps `notice_id` is not re-read by me beyond `fold.py:355-359` ("NEVER mutate the staged payload") and `compose.py:893-896`.
  - First: adopt it. Second: the plain flag.

## §7 Forks for the founder
All of these are listed plainly at the end. The plan resolves none.

**F-1. The words to seat.**
- D2–D16 and D10m.
- The reading that the seated "received (queued)" (:50) covers every state before routing.
- How the reopened page reads during a harm-correction reopen. The confession guard blocks "Libration's own outward explanation … beyond the harmed people" (`ARCHITECTURE.md:1148-1152`). The default D9 explains nothing; the fuller D9b ("…because something about how it was handled needs to be put right") is his to allow.

**F-2. The appeal clause.**
- The seated appeal link belongs "on every closing sentence" (:57), and no appeal exists until MB-4.
- So the not-campus page (S:55; default: its first sentence plus D8), the closed-verified page (S:53) and the closed-unverified page (S:54) all show no appeal link until then.

**F-3. A corrected notice's page.** The default keeps its words off (and D-16 is offered).

**F-4. Who the notice page names.**
- The page prints the approver's name. The build's reading is the docstring at `test_notice_page.py:606-613` ("it may name the STAFF accountable").
- **Both options conform to canon.** Canon's triad is a schema law (`ARCHITECTURE.md:529-530`); no canon text says what the page prints.
- It is his under ruling 100.

**F-5.** An optional canon cell (the text drafted in v1).

**F-6.** The receipt's lifetime: no expiry (a provisional number if he wants one), with D-1's obligation.

**The hand's refusal and outage words** are a presumed ruling he can strike.

**Provisional numbers:** none.

## §8 The cut

**The units**
1. **MB-1-W**: M1, M2, M4, M5, M6, M7, W1 (and W1b), J1 and the two rewrites. Done when each is red at its named first red, and `test_stranger` is OK after the digest.
2. **MB-1-B**, a different agent.
3. **An ordinary door and a bypass door.** The bypass door answers ruling 123's question separately and reads register items (1) to (4).
4. **NP-1-W** (N1–N5), then **NP-1-B**, then the ordinary and bypass doors (items (5) and (6)).
5. **MB-1s**, after EM-2.

**Running and landing**
- MB-1 and NP-1 run in parallel. They land one at a time, each a single unit (ruling 155).
- NP-1 leaves the ask branch alone.

**Shared files, one owner at a time**

| file | who else touches it |
|---|---|
| journey 1 | MB-1, EM-2's words-only unit (PR-184 D-8), the screens' abstention walk (PR-184), MB-1s. Each re-cuts on the `main` of its day. |
| `test_disposition_preflight.py` | MB-1 and A1-2 (program :421) |
| `app.py` | MB-1-B (`ReportOut` through `create_report`, `report_read`), NP-1-B (the notice functions), EM-2 and AD-2 (their own functions) |
| `tools/stranger_sources.json` | each re-binding, on its own line |
| `exchange/CAPABILITY_LEDGER.md` | the ledger unit (4726, door 4737) lands first; MB-1 re-cuts its lines on top |

**Done** (`SPINE_TEST_WORKER=<id>`, one container)
- `python3 -m unittest packages.spine.tests.test_member_door packages.spine.tests.test_journey_1_member_reports packages.spine.tests.test_deflection_channel packages.spine.tests.test_disposition_preflight` → `OK`.
- The `test_stranger`, `test_archmap`, `test_capability_ledger`, `test_tenancy_guard`, `test_readability_floor`, `test_console_route_guard`, `test_suite_integrity` and `test_fictional_register` set → `OK`.
- The modules that POST reports (`test_api`, `test_full_loop_rehearsal`, `test_governed_handoff`, `test_governed_handoff_races`, `test_intake_interstitial`, `test_journey_4…`, `test_living_loop`, `test_overlay_release`, `test_process_export`, `test_verification`) → `OK`.
- `npm --prefix web test` and `npm --prefix web run build` → exit 0.
- The map regenerated with no diff.
- For NP-1: `test_notice_page` and `test_journey_3_recipient_guided`, plus the set → `OK`.

**Ledger moves** (the hand's, on landing):
- J-1 stays AMBER; J-1.interrupted RED→AMBER (the returning half); J-1.outsider stays AMBER.
- NP-1: J-3 stays AMBER (its content clause) and R-S7.page stays GREEN.

## §9 What I could not establish

- **Seconds.** The runtime of every new or changed witness, and the shard times after the 77-module re-deal. I ran no database test.
- **The `spine_app` reads.** M1's `spine_app` reads (`_place_of`, the graph read, `spine.tenants` under RLS) are predicted by reading 0116, 0031 and `tenancy.py`, and were not run.
- **M5's direct moves.** Their admissibility (0003, 0126, 0115) is by reading only.
- **The deploy's access-log handling** beyond uvicorn's default.
- **The folded payload's `notice_id`** for D-16.
- **A multi-line signed body** through N1's extraction.
- **EM-2's and A1-2's exact hunks.**
- **Python 3.12's handling** of the re-encode check. I drove 3.14.3 only.

## Closure
- **Worktree:** removed (`git worktree list | grep -c 4732` → 0).
- **Container:** none (`docker ps -a | grep -c 4732` → 0).
- **Written under `<S>/4732/`:** `py/receipt_v2_drive.py`, and `ride_back_r17.py` from v1.
- **Clock** (`date`): 18:22:41 IST at the start; **18:34:31 IST, Wed Sep 30 2026,** at closure.

---

## WHAT GOES TO THE FOUNDER (plain words; nothing here is decided by the plan)

1. **The words a reporter reads about her report (drafts).**
   - *What it decides:* the sentences on the status page and the web receipt: D2–D16 and D10m above.
   - It also decides whether "received (queued)" means every state before the campus routes the report.
   - *First:* seat them as drafted. *Second:* strike or amend any.
   - *Meanwhile:* they show only on the fictional campus, marked "DRAFT — not seated".
2. **The words on the "link doesn't work" page and the "page can't load" page.** These are the hand's, shown on any campus: "Report status"; "This link does not open a report here. Check that the whole link was copied. To tell the campus about a problem, make a new report."; "This page cannot be shown right now. Please try again later."
   - *What it decides:* what anyone sees for a broken, guessed or old link, or when the system is down.
   - *First:* keep. *Second:* amend.
   - *Meanwhile:* in use as the hand's words under your ruling 100, which you may strike.
3. **When a report is turned away, and on the closed pages: what we say about asking again.**
   - Your seated sentence promises the reporter can "ask for it to be looked at again", but no way to ask exists yet (MB-4). The same goes for the appeal link your seated words put under the two "closed" sentences.
   - *First:* until the appeal exists, show your first sentence plus "If you think that is wrong, report it again and say why.", and no appeal link on the closed pages. *Second:* show only your first sentence.
   - *Meanwhile:* the first option.
4. **What a reporter is told when her report is reopened while a harm correction is under way.**
   - *What it decides:* whether the page may say why it was reopened before the harmed people have been told.
   - *First:* keep the bare "Your report was opened again. We do not know yet what happens next." *Second:* allow "…because something about how it was handled needs to be put right."
   - *Meanwhile:* the bare sentence.
5. **A notice that was later corrected: what its old link shows.**
   - *What it decides:* whether the old words, which the correction says were wrong, stay visible on that page.
   - *First:* keep the old words off that page, as today. *Second:* show them with a note that they were corrected, but only after the harmed people are reached.
   - *Meanwhile:* the words are kept off.
6. **Whether the notice page names the person who approved the notice.**
   - Both options fit the architecture.
   - *First:* keep naming them. *Second:* name the role instead.
   - *Meanwhile:* unchanged.
7. **An optional line in the architecture recording that a receipt opens one report's status.**
   - *First:* adopt as drafted. *Second:* leave it out.
   - Nothing waits on it.
8. **How long a receipt lasts, and the key behind it.**
   - Receipts do not expire. They stop working if the operator-session secret is changed, so a dedicated key or a stored token is owed before any real campus.
   - *First:* no expiry, with that obligation. *Second:* set an expiry.
   - *Meanwhile:* fictional campus only.
9. **The look of the member pages** (the design round). This is the look only; the function is built without waiting.
