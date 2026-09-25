# Door 4466: U2f, the validation handler cured at the root

Checker: worker 4466, Claude Opus 5.5. I built none of this and spawned no agents. This is a report only. Under ruling 89 only a BEHAVIOUR or SECURITY finding blocks; everything else here is advisory.

## Tip pinned

- Branch `claude/u2f-validation-root-4459` at `62644f37265a8687fc0627c70b079f3d1d851484`. One commit over `8f831ce3`. Four files, `+360/−27`, matching the brief.
- `origin/main` after `git fetch` is `98c1fdd54618d5db9a0437498bcdfc1ad0a7721e`. U2e landed there as `45d56519`. The unit's four files, and `session.py`, are byte-identical between `8f831ce3` and `98c1fdd5` (`git diff 8f831ce3 origin/main -- <file> | wc -l` = 0 for each). So main's bytes are the base below.
- The maker's worktree was left as found: `git status --porcelain` empty, HEAD `62644f37`.
- Evidence scripts and raw outputs: `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/4466/`. Probes are `probe_nodb.py`, `probe_db.py`, `probe_openapi.py`, `probe_include.py` and `probe_models.py`. Outputs are in `probe_*.txt` and `runs/`. Every password in them is door-made, and every printed body is redacted to `<MARK>`.

## Verdict in one paragraph

The tip echoes no credential anywhere I could look: response body, headers, server-side log records, or the traceback a server would log. On main, the login route echoed the password in seven body shapes. A lone surrogate in the password answered 500, and that 500's chained traceback carried the password. The tip answers all of these with the handler's value-free 422.

All three body routes and a console acting route refuse every probe without echoing, writing, or answering 5xx. That holds at the root, under `root_path`, under a FastAPI mount and under a Starlette `Mount`. Positive controls are unchanged. Fifteen modules are green. The sabotages that should red do red. The cherry-pick onto current main is clean and green.

Two BEHAVIOUR defects exist on main and are untouched by this unit. A NUL in the login handle or password answers 500, with no echo. A surrogate or NUL element in `harmed_recipients` answers 500, and nothing is stored. Both are named below and owed their own unit. They do not block this landing, for the reason given there.

## Item 1: SECURITY, the login route

The route is `POST /api/console/session/login` (`session.py:598–599`). Its body is `LoginIn` (`session.py:548–555`): `handle` 1–64, `password` 1–256, `extra="forbid"`, and no text validator.

Driven with `probe_nodb.py`, with no database and `SPINE_DATABASE_URL` pointed at a closed port. The probe password is a 16-character door-made ASCII marker. The search looked for any 6-character fragment of it in the body, every header value, every log record at DEBUG (all loggers), stdout and stderr. Four modes were run: the root, `TestClient(root_path="/spine")` on the prefixed URL, `FastAPI().mount("/spine", app)`, and `Starlette(routes=[Mount("/spine", app)])`.

| Probe (password present in every body) | Tip, all four modes | Main (`98c1fdd5`), plain |
|---|---|---|
| handle missing | `422 echo=none`; keys `['loc','msg','type']`, loc `["body"]`, msg `Invalid input.` | `422 echo=['body']`; `input` = the whole body, password included (`Field required`) |
| password over-long (256+) | `422 echo=none`, same shape | `422 echo=['body']`; `input` = the password (`String should have at most 256 characters`) |
| raw lone surrogate (`\xed\xa0\x80`) in password | `422 echo=none`, same shape | `500 Internal Server Error` |
| `\ud800` escape in password | `422 echo=none`, same shape | `500 Internal Server Error` |
| body is a JSON string of the password | `422 echo=none` | `422 echo=['body']` (`model_attributes_type`, `input` = the password) |
| body is a JSON array holding it | `422 echo=none` | `422 echo=['body']` |
| `text/plain` body | `422 echo=none` | `422 echo=['body']` (the raw body as `input`) |
| form-encoded body | `422 echo=none` | `422 echo=['body']` |
| password given as an object | `422 echo=none` | `422 echo=['body']` |
| undecodable byte, `text/plain` | `422 echo=none` | `500` |
| undecodable byte, JSON | FastAPI's constant `400 {"detail":"There was an error parsing the body"}`, no echo | same |
| over-long or null handle, extra field, malformed JSON, empty password | `422 echo=none` | 422, no password echo (the extra-field probe echoed the caller-chosen key in `loc`) |

The base's surrogate 500 also leaks through logs. Probe `probe_tb.py` ran the base with `raise_server_exceptions=True`. The chained traceback, which a server logs with `exc_info`, contained this line (redacted here): `{'type': 'string_unicode', 'loc': ('body', 'password'), ..., 'input': '<THE PASSWORD>\ud800'}`. That is the rendered `RequestValidationError`, raised while the default handler was failing to encode. On the tip the same request answers `422` and `password in body: False`, with no exception.

With a real database (`probe_db.py`, worker 4466), for tip and main alike:
- **NUL in the password: `500 Internal Server Error`.** Also a NUL in the handle. This is **not** the handler's refusal. `LoginIn` has no NUL rule, so the value reaches `cur.execute(..., (tenant_id, body.handle, body.password))` (`session.py:653`). psycopg then refuses it client-side: `psycopg.DataError: 'PostgreSQL text fields cannot contain NUL (0x00) bytes'`. No password fragment was found in the body, the headers, the captured server logs, or the traceback text (`password fragment in traceback text: False; in captured logs: False`). No credential is echoed. It is a pre-existing BEHAVIOUR defect, B1 below.
- Wrong password: `401`, the flat sentence, no echo. Correct seat: `200` with the cookie set, and the seat password in neither body nor headers.

**Item 1 result: the tip echoes no credential. Not blocking.**

## Item 2: Behaviour

**Probe matrix** (`probe_nodb.py`, 56 probes × 4 modes = 224 per run). The report route was probed with a NUL, a raw surrogate and an escaped surrogate in `content_text` and in `reporter_ref`. The other report probes were an extra field (key and value are markers), malformed JSON, over-length on each field, a malformed `occurred_at`, a JSON-string body and a `text/plain` body. The SMS and email routes got the same set on each of their fields: `from_number`/`body` and `provider_ref`/`event`. The email route also got door 4455's `{"d4455":"\ud800"}` and an unknown event word. Also probed: malformed path ids on a console-router GET (`/api/console/cards/{id}/notices`), on an app GET (`/cards/{id}/evidence`) and on `POST /api/reports/{id}/deflection-rendered`, plus malformed JSON on the console assign route.

- **Tip: `probes=224 statuses=[]`**, meaning no 5xx in any mode.
  - Report route: always `422 {"detail": "Invalid report input."}`. SMS: always `400 {"detail": "Invalid inbound message."}`. Email and console: always a list with exactly `type`/`loc`/`msg`.
  - `loc` is always `["body"]` or `["path"]`, and no caller-chosen key appears.
  - `msg` is `Invalid input.` except a NUL on the email route, which gets `Value error, Text contains an unsupported null character.`
- **Echoes on the tip: only two, both expected.**
  - The email route's unknown-word refusal quotes the word by design (see 3b).
  - The path-id marker showed up in logger `httpx` INFO `HTTP Request: GET http://testserver/api/console/cards/<MARK>/notices "HTTP/1.1 422 ..."`. That is the test client logging its own URL, not a server echo.
- **Main, same probes:** 500s in all four modes. The body echoes include a NUL in `event` quoted back, over-length `provider_ref` and `event` echoed, and the path id echoed as `input` plus one character in `uuid_parsing`'s `msg`. Under `root_path` and both mounts, the report and SMS routes echo or answer 500, which is door 4455 A1 and door 4447 A6.
- **Combined bytes (main + the unit):** the same result as the tip, `probes=224 statuses=[]`.

**With a session** (`probe_db.py`, a door-made seat and duty seat, tenant `…0001`), on `POST /api/console/cards/{card}/assign`, in plain, `root_path=/spine` and FastAPI-mount modes:
- A NUL in `assignee_ref` gives `422`, loc `["body"]`, msg = the validator's own "printable ASCII…" sentence (`console_api.py:2736–2739`). The space probe gives the same.
- Raw and escaped surrogates give `422 string_unicode` / `Invalid input.`.
- An extra field and a smuggled `assigned_by` give `422 extra_forbidden` / `Invalid input.`, and the key is not echoed.
- Malformed JSON, over-length input, `ack_minutes` as a string and a malformed card id give the same value-free list.
- `wrote=False` for all of them (assignment states plus staging unchanged). No echo in body, headers or server logs.
- On main the same probes echo `input`, the extra key in `loc` and the uuid character, and answer 500 on both surrogates.

**Positive controls, unchanged. All `200` in all three modes, on both tip and main:**
- well-formed report: keys `card_id, disposition, emergency_redirect, report_id, safety_line_elevated`;
- SMS `STOP` from `+15550142`: `disposition=consent`, reply equal to `SMS_STOP_REPLY`;
- email event on an unmatched ref: `{'disposition': 'accepted'}`;
- console login, then assign: keys `assigned_by, assignment_id`.

**The handler, read** (`app.py:51–81`):
- **Is the `value_error` pass-through exact? Yes, at this tip and on the combined bytes.**
  - In the installed pydantic 2.13.4, pydantic's own `value_error` producers are `pydantic/networks.py:1305–1308, 1322–1324`, for EmailStr and NameEmail. Their message `value is not a valid email address: {reason}` quotes email_validator's reason, which can quote input characters. The other is `pydantic/main.py:1431`, the deprecated `parse_raw`, which FastAPI never reaches. pydantic-core emits `value_error` only for a Python `ValueError` raised in a validator.
  - `probe_models.py` enumerated the request side of 47 routes at the tip and 48 on main, walking FastAPI 0.141.1's `_IncludedRouter` entries. That covers 25 body models (26 on main, with `CloseIn`) and the non-body params: UUID paths, `int` `audience_idx`, cookies `flow`/`session` as `str|None`, and query `code`/`state` as `str|None`.
  - No network type is present. Every validator binding resolves to one of four functions, and each raises a fixed literal sentence. Those are `app.py:214` and `app.py:223` (`storable_text`), `console_api.py:698` (`_a_reason_is_one_plain_line`), and `console_api.py:2736` and `:2917` (`_a_seat_is_a_name`). Main's `CloseIn._plain` reuses the reason function.
  - The only library call inside a validator that can raise `ValueError` is `value.encode('utf-8')`, and it is caught and replaced (`app.py:219–223`).
- **Is `Invalid input.` the answer for everything else? Yes.** Observed types: `missing`, `string_too_long`, `string_unicode`, `string_type`, `extra_forbidden`, `json_invalid`, `model_attributes_type`, `int_parsing`, `uuid_parsing`. All carry `Invalid input.`.
- **OpenAPI** (`probe_openapi.py`):
  - The unit's own change was isolated by diffing main against main + the unit. It adds the `Refusal` component. The report route's 422 becomes `Refusal`, "Invalid report input.". The SMS route's generated 422 is gone and its 400 becomes `Refusal`, "Invalid inbound message.". The SMS description text changes. Nothing else changes.
  - Structure on tip and combined: `openapi 3.1.0`, 62 `$ref`s on combined, dangling none, operations with empty responses none, unreferenced components none.
  - `app.openapi()` returns the identical cached object on a repeat call, and the served `/openapi.json` equals it. Served under `root_path=/spine`, it has the same paths and `servers [{'url': '/spine'}]`.
  - No OpenAPI validator is installed (`openapi_spec_validator`, `jsonschema` absent; no network), so no formal validation ran. The schema tests that exist are test_api's two OpenAPI tests, and they are green.
- **Endpoint identity under a mount and `include_router`: robust.**
  - FastAPI 0.141.1 keeps included routers as `_IncludedRouter` and copies `route.endpoint` into the effective route (`fastapi/routing.py:1436–1438`). `matches()` sets `{"endpoint": self.endpoint}` (`:1522`). A Starlette `Mount` sets `endpoint` to the inner app, and the inner router then overwrites it with the route's function.
  - `probe_include.py` checked three cases. Nested `include_router` under two prefixes gave `422 {'detail': 'Invalid report input.'}` and `400 {'detail': 'Invalid inbound message.'}`. `app.router` included into another app under `/x`, with `root_path=/rp`, gave the same fixed bodies. A different function registered at the same path (named `create_report`) fell to the value-free default. So the match is by object, not by path or name.

## Item 3: Judging the departures and the findings

**(a) The list-shaped default with a value-free `msg` is the smaller honest shape.** A plain `{"detail": "Invalid input."}` would have:
- changed the declared contract (`HTTPValidationError`) on some 45 routes;
- dropped the validators' own sentences, which `test_console_dispatch.py:577–579` pins as "the malformed-ref refusal lost its words";
- replaced the act-naming fallback sentences in the `Dispatch.tsx:212–225` and `Holds.tsx:243–249` helpers with "Invalid input.".

The list keeps all three and still sends nothing the caller sent. The `[object Object]` readers predate this unit, since main also sent a list. There are **twelve**: `Dispatch.tsx:733`, `Quarantine.tsx:198` and `:411`, `Holds.tsx:579`, `Escalations.tsx:189` and `:415`, `Ledger.tsx:203`, `ConsoleShell.tsx:361`, `CaseRoom.tsx:433`, `:727` and `:867`, and `Storm.tsx:212`. The maker's list omitted `ConsoleShell.tsx:361`. The typed-reason posts among them can reach a list 422: readmit, close, approve, reject and switch, for a reason carrying a control character. **Recommended cure, advisory, its own web unit (call it W-refusal-readers):** one shared helper, the Dispatch/Holds `typeof detail === 'string'` rule, optionally surfacing `detail[0].msg` when `type === 'value_error'`, since those are now server-authored sentences. Apply it to the twelve readers. It does not belong in this unit.

**(b) The email route's unknown-word echo** (`app.py:789–793`) is not person-data. It is an ESP event word of at most 64 characters, NUL- and surrogate-free since this unit, `repr`-escaped, in a JSON body, returned only to the caller that sent it. It is not a SECURITY or BEHAVIOUR problem. **Recommendation, advisory and low priority:** make the law exceptionless anyway. Answer a fixed sentence ("unknown ESP event — this record refuses to guess …") and keep the word in the WARNING log only, where it is bounded and storable. The ESP already holds the word it sent, so the echo tells the caller nothing new, and a "never" with no remembered exception is cheaper to keep than one with an exception. `record_dlr`'s ref in the log (`notify/send.py:1322`, logged at `app.py:822–823`) is by design and stays advisory.

**(c) `harmed_recipients: list[str]` (`console_api.py:2408`), driven with an operator session.** It reaches a 500, so under the brief's own test it is **BEHAVIOUR**. It predates this unit and is B2 below.
- A `\ud800` element, raw or escaped, and a NUL-bearing element pass validation, because the elements are bare `str`. They survive the visibility filter (`:2460`) and reach `issue_correction`'s `json.dumps(payload)` INSERT (`notify/correction.py:93–96`).
- The payload column is `jsonb` (`event_staging.payload type: jsonb`), and PostgreSQL refuses the value. The errors are `psycopg.errors.InvalidTextRepresentation` ("Unicode low surrogate must follow a high surrogate") and `psycopg.errors.UntranslatableCharacter` ("\u0000 cannot be converted to text"). The route catches only `ValueError` (`:2476`), so the answer is `500 Internal Server Error`. **Nothing is stored:** `staged correction rows 0 -> 0` each time. The same holds on main.
- The PostgreSQL error's `CONTEXT:` line quotes the JSON near the fault. For the NUL case that included the start of the harmed ref, so a production error log would carry up to about 30 characters of a person-ref.
- A 100,000-character element is accepted and staged (`0 -> 1`). The element length is unbounded, and only the 500-element list bound and the request size limit apply.

## Item 4: Tests

These ran from the maker's worktree root with `SPINE_TEST_WORKER=4466` (container `spine-intake-test-pg-4466`, port 9967), one module per process, in the order given. Verbatim:

```
test_tenancy_guard        Ran 11 tests in 16.672s   OK
test_suite_integrity      Ran 6 tests in 24.556s    OK
test_api                  Ran 23 tests in 34.787s   OK
test_sms_inbound          Ran 13 tests in 16.166s   OK
test_cascade_cancel       Ran 21 tests in 17.235s   OK
test_intake_interstitial  Ran 4 tests in 15.961s    OK
test_health_seam          Ran 31 tests in 16.754s   OK
test_console              Ran 55 tests in 15.957s   OK
test_console_dispatch     Ran 21 tests in 17.179s   OK
test_console_instruction  Ran 12 tests in 16.779s   OK
test_console_notices      Ran 16 tests in 16.671s   OK
test_session              Ran 18 tests in 15.876s   OK
test_reason_visible       Ran 22 tests in 33.446s   OK
test_full_loop_rehearsal  Ran 1 test in 17.639s     OK
test_living_loop          Ran 18 tests in 26.308s   OK
```

No skips and no errors (`grep -E "skipped|Traceback|ERROR:|FAIL:"` found nothing). The counts match the maker's 23, 13 and 21.

**Sabotages, re-driven.** I made them in a scratch worktree of `62644f37` that I created and removed, not in the maker's worktree, because the brief marks that one read-only and another door may be reading it. Each was an exact-match edit of `app.py`, restored with `git checkout -- packages/spine/api/app.py`, and each time the check read `porcelain=[]`.

| # | Sabotage | Result |
|---|---|---|
| S1 | restore FastAPI's echoing default | test_api `Ran 23 tests in 34.505s` / `FAILED (failures=6)` (both login probes and the notices id, both roots); test_cascade_cancel `Ran 21 tests in 16.734s` / `FAILED (failures=18)`; test_sms_inbound `OK` (its branch is fixed, as expected) |
| S2 | restore the literal path match, both branches | test_api `Ran 23 tests in 34.631s` / `FAILED (failures=8)` (every `/spine` report probe); test_sms_inbound `Ran 13 tests in 16.085s` / `FAILED (failures=10)`; test_cascade_cancel `OK` |
| S3 | delete the explicit `value.encode('utf-8')` check | test_api, test_sms_inbound and test_cascade_cancel all **`OK`**. This line is unwitnessed (advisory A1) |
| S4 | drop `app.openapi = _openapi` | test_api `FAILED (failures=1)` (the OpenAPI test) |
| S5 | pass pydantic's `msg` for every type | test_api `FAILED (failures=6)`; test_cascade_cancel `FAILED (failures=14)` |
| S6 | keep the whole `loc` | test_api `OK`; test_cascade_cancel `FAILED (failures=4)` (the extra-key and `d4455` probes) |
| S7 | drop `EmailEventIn`'s validator | test_cascade_cancel `FAILED (failures=4)` (the NUL probes) |

**Container.** After the landing runs, `docker ps -a --filter name=spine-intake-test-pg-4466` showed `spine-intake-test-pg-4466 Up About a minute`. `test_console_dispatch`'s teardown does not stop its database. `docker rm -f -v spine-intake-test-pg-4466` exited 0, and the re-check was empty. I touched no other container.

## Item 5: Tenancy and fixtures

- Every SQL statement the maker wrote carries its own tenant predicate. `test_api.py` `_intake_rows` has four sub-selects, each `tenant_id = %s`, bound `(db_util.TENANT,) * 4`. `test_cascade_cancel.py` `_written` has three, each `tenant_id = %s`, bound `(T1, T1, T1)`. `app.py` and `test_sms_inbound.py` add no SQL. `test_tenancy_guard` is `OK`.
- Fixtures: the only new phone value is `+15550142`, seven times, the 555-01xx range already used throughout the file. No new email addresses. Every other new value is a `u2f-*`, `SES-*` or `d4455` marker.
- No added or removed line carries ⌁ or ⚑ (count 0).

## Item 6: Landing

- A scratch worktree of `origin/main` (`98c1fdd5`) took `git cherry-pick --no-commit 62644f37` cleanly (exit 0). The resulting four files are byte-identical to the tip's (`cmp`).
- Combined bytes: test_api `Ran 23 tests in 34.723s` / `OK`, test_sms_inbound `Ran 13 tests in 16.188s` / `OK`. Additionally, test_cascade_cancel `Ran 21 tests in 17.022s` / `OK`, and test_console_dispatch (main's version, one more test) `Ran 22 tests in 17.908s` / `OK`.
- The DB-less probe matrix on the combined bytes gave `probes=224 statuses=[]` with the same two expected echoes.
- The OpenAPI diff against main is the unit's change only (item 2). Main's new `CloseIn` (work-order close) validator reuses the fixed reason sentence.
- The scratch worktree was reset and removed.

## Item 7: The maker's claims

| Claim | Result |
|---|---|
| Matched by the routed endpoint; sentences and codes unchanged | **Holds.** Probed at the root, under `root_path`, under both mounts and under nested `include_router`; a same-path, different function is not matched |
| The default keeps the list, every field the server's own, no `input` or `ctx`, `loc` cut to the source | **Holds.** Keys are exactly `{type, loc, msg}` in every probe |
| `msg` is our validator's sentence for `value_error`, else `Invalid input.` | **Holds.** All reachable validators raise fixed literals (item 2) |
| `storable_text` refuses what UTF-8 cannot encode; `EmailEventIn` delegates | **Holds in code and behaviour.** The encode line itself is unwitnessed (S3 green) |
| `responses=` with `Refusal`; the override drops the SMS 422 | **Holds.** The OpenAPI diff is exactly that |
| 20→23, 20→21, 12→13; fifteen modules OK | **Holds** (verbatim above) |
| "A dozen sabotages red" | **Not verified individually.** Six of my seven go red; S3 does not |
| Main's login refusal echoed the password (whole body if the handle is missing; the password if too long) | **Holds**, and it was wider: JSON string, array, `text/plain`, form and object bodies echoed it too, and a surrogate 500 put it in the logged traceback |
| `web/src` reads no `loc`/`msg`/`input`; Dispatch and Holds treat a list as no sentence | **Holds** (grep; `Dispatch.tsx:218–224`, `Holds.tsx:243–249`) |
| `uuid_parsing` quotes a character; `loc` can end in a caller key | **Holds** (main: ``found `r` at 7``; `loc ["body","<MARK>"]`) |
| The unknown-word echo, `record_dlr`'s logged ref, the `[object Object]` readers, `harmed_recipients` unbounded | **Hold.** The readers are 12, not 11 (`ConsoleShell.tsx:361`). `harmed_recipients` goes further than "passes": it answers 500 (B2) |

## BLOCKING findings

none.

## BEHAVIOUR findings outside this unit (pre-existing on main, not blocking this landing)

This unit neither creates nor worsens either finding, and both sit in code its diff does not touch. Refusing it would keep main's password echo, a SECURITY defect this unit cures. The precedent is door 4447's advisory 7 and door 4455's A5, both same-class 500s outside their packet. If the orchestrator reads ruling 89 as making every BEHAVIOUR finding blocking whatever its origin, these are the two to weigh.

- **B1. The login route answers 500 on a NUL in the handle or password** (`session.py:548–555`, `:653`). It is psycopg's client-side `DataError`. No credential is echoed and no query reaches PostgreSQL. The cure is one line: `LoginIn` gets `ReportIn.storable_text` (or a shared `storable_text`), so the handler answers its value-free 422.
- **B2. A surrogate or NUL `harmed_recipients` element answers 500 on `POST /api/console/cards/{id}/corrections`** (`console_api.py:2408`, `notify/correction.py:96`). Nothing is stored. PostgreSQL's error text carries a fragment of the payload into the server's error log. The cure is `list[Annotated[str, Field(min_length=1, max_length=<a ref's bound>)]]` plus the same storable-text rule, which also bounds the element length.
- **Recommended unit (call it U2g, the console text boundary):** B1 and B2, plus a sweep of the text fields no NUL rule covers. `probe_models.py` lists them: `AttestIn.reason_code`, `DispositionIn.reason`, `FreezeIn.reason` (it has an in-handler twin), `HandoffIn.reason`, `ManualRouteIn.owner_ref/reason`, `RatifyIn.issue_class/entity_ref/reason` and `StaleResolveIn.reason`. I did not drive these; some may 500 the same way.

## Advisory

1. **A1. The explicit surrogate check is unwitnessed** (`app.py:216–223`). S3 deletes it and all three modules stay green, because every field using it is length-bounded, so pydantic-core's `string_unicode` refuses first. The behaviour is witnessed; the line is not. A one-line test, `ReportIn.storable_text('x\ud800')` raising, would pin door 4455's A3.
2. **A2. The `value_error` pass-through rests on authoring discipline.** It is exact today (item 2). A future validator that interpolates its value, or a field typed `EmailStr` (pydantic's own `value_error` quotes the email_validator reason), would pass input through. A cheap guard: a test that walks every request model's validators, or a closed set of permitted sentences in the handler.
3. **A3. The OpenAPI `ValidationError` still declares optional `input` and `ctx`.** This is FastAPI 0.141.1's own schema. The server never sends them now. The doc is harmless but advertises more than the wire.
4. **A4. `_openapi()` names the SMS path literally** (`app.py:84–93`). A renamed route would raise `KeyError` at schema generation. `test_the_OPENAPI_document…` would catch it (S4), so this is fragility, not a defect.
5. **A5. Console `[object Object]` readers:** 12 sites, pre-existing (3a); belongs to a web unit.
6. **A6. The unknown-word echo:** make the law exceptionless (3b).
7. **A7. The email route logs the caller's `provider_ref`** on an unmatched ref (`send.py:1322`, `app.py:822–823`). It is by design, bounded and storable since this unit, and it is not person-data.

## Could not verify

- Formal OpenAPI validation: no validator is installed and there is no network. Only the structural checks and the repo's two schema tests ran.
- A uvicorn process was not run. "Server log" here means log records captured in-process plus the traceback text a server would log with `exc_info`. Uvicorn's access log records request lines (paths), which this unit does not govern.
- The console text fields listed under U2g were not driven.
- The maker's own dozen sabotages were not reproduced one by one.

## Deviations from the brief

- The sabotages ran in my own scratch worktree of the tip, not in the maker's worktree ("read-only; write nothing there"). The restoration and porcelain checks were done there. The maker's worktree was never written by me, apart from Python's ignored `__pycache__` from the test runs, and its porcelain stayed empty.
- The base comparison used a scratch worktree of `origin/main` rather than a lone copy of `app.py`, because `session.py` and the rest of the app are needed for the login route. Its `app.py` is main's byte for byte.

## Cost

- One agent, this one. I spawned no agents.
- About 270k tokens of context.
- About 30 test-module processes: 15 for item 4, 12 for sabotages, 4 for landing.
- Four DB-backed probe runs (tip and base, twice each after one table-name fix) and five DB-less probe scripts.
- About 25 minutes of wall time.
- Everything was done here. Nothing was delegated, as the brief requires.

SAFE
