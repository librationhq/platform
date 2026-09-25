# Door 4472: U2g, the console text boundary

Checker: worker 4472, Claude Opus 5.5. I built none of this and spawned no agents. This is a report only. Under ruling 89 only a BEHAVIOUR or SECURITY finding blocks; everything else is advisory.

## Tip pinned

- Branch `claude/u2g-console-text-4469` at `2964a05c699933b6aa33210cf607f6ca4b30dba2`. It is one commit (`git rev-list --count 62644f37..2964a05c` = 1) over `62644f37265a8687fc0627c70b079f3d1d851484` (U2f).
- `git diff --numstat 62644f37 2964a05c`:

  | File | + | − |
  |---|---|---|
  | `app.py` | 7 | 14 |
  | `console_api.py` | 22 | 3 |
  | `session.py` | 23 | 1 |
  | `test_cascade_cancel.py` | 12 | 0 |
  | `test_console_text_boundary.py` | 348 | 0 |

  This matches the brief. In `console_api.py` only imports and model lines changed; no route body changed.
- After `git fetch`, `origin/main` = `3cf43416bb5a64e543a6fb4bfd6e9f11ff650500`. U2f (`62644f37`), this unit, and U11g (`92bed13b`) are all absent from main. `git merge-base --is-ancestor` is false for each, and `git cherry` marks `62644f37` and `92bed13b` with `+` (no patch-equivalent on main).
- **The maker's worktree was only read.** All my runs used `PYTHONDONTWRITEBYTECODE=1`. After the last run:
  - HEAD is still `2964a05c`;
  - `git status --porcelain` is empty;
  - `git status --porcelain --ignored` matches the snapshot I took before the first run.

  Sabotages, the base and the landing ran in scratch worktrees that I created and then removed.
- **Evidence** is in `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/4472/`:
  - `probe_db.py`, the DB probe; its outputs are `probe_tip.txt` and `probe_base.txt`;
  - `probe_assign.py`;
  - `enum_fields.py`;
  - door 4466's `probe_nodb.py`, re-run (`probe_nodb_u2f.txt`, `probe_nodb_u2g.txt`);
  - `runs/`, which holds every module log and `SUMMARY.txt`;
  - `sabotage.py` and `run_sabotage.sh`.

  Every marker is door-made, random per run, and never printed. Every printed body and error text is redacted to `<MARK>`.

## Verdict in one paragraph

The tip leaks no credential and no operator word anywhere I could look.
- **Login probes.** I sent a missing handle, over-long values, a NUL, and raw and escaped lone surrogates, in either field. Each answers the handler's value-free 422. No 6-character piece of the marker appears in the body, the headers, the logs (captured at DEBUG on every logger) or stdout/stderr. `session._conn` is never opened, and no statement executes.
- **The base, for comparison.** A login NUL is a 500 (`psycopg.DataError`, no payload in its text). A NUL in any of seven console fields, or a NUL or surrogate in a `harmed_recipients` element, reaches PostgreSQL. PostgreSQL's error text (the CONTEXT line, `str(exc)` and the traceback) then carries the marker placed before the poison.
- **The tip, same probes.** Every one of those is a value-free 422 before the route's connection opens. The cursor spy sees only `require_operator`'s three statements, and none carries the marker.
- **Every listed field** refuses a NUL, a raw surrogate and an escaped surrogate without echoing. Every route's lawful body still answers 200.
- **Tests.** All 25 modules the maker listed are green, and every count matches. The sabotages go red where they should.
- **Landing.** Main + U2f + U2g + U11g cherry-pick without conflicts and are green.

**No BLOCKING finding.** Two things did not hold as stated:
- The freeze route's only console caller (`ConsoleShell.tsx:361`) renders the handler's list as "[object Object]", not as "no sentence" (A1, the same class as door 4466's A5).
- Two refusals still quote a caller's word, both in store modules outside the unit's files, so the commit title overclaims (A2).

## Item 1: SECURITY

### The login route on the tip

- **Command:** `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4472 python3 4472/probe_db.py <u2g worktree> tip`. It uses `db_util`, container `spine-intake-test-pg-4472`, port 9973.
- **The marker:** a 16-character random alphanumeric password, never seated and never printed. The search covers every 6-character piece of it.
- **Log capture:**
  - a capture handler on the root logger at DEBUG, also attached to every non-propagating logger;
  - every logger lowered to DEBUG;
  - stdout and stderr redirected.
- **Spies:**
  - `session._conn` is wrapped with `mock.patch.object(..., wraps=...)`;
  - `psycopg.Cursor.execute` and `executemany` are wrapped to record every statement and its parameters.

Base results come from a scratch worktree at `62644f37`.

| Probe (marker password in the body) | Tip | Base |
|---|---|---|
| handle missing | 422 `Invalid input.`, echo none, conn not opened, `queries=0` | same |
| password over-long (marker + 300) | 422 `Invalid input.`, same | same |
| handle over-long (65), password present | 422, same | same |
| **NUL in password** | 422 `Value error, Text contains an unsupported null character.`, echo none, conn not opened, `queries=0` | **`500 Internal Server Error`**; conn opened; the login SELECT carried it and psycopg refused client-side |
| **NUL in handle**, password present | 422, the same sentence, `queries=0` | **500** |
| raw lone surrogate (`\xed\xa0\x80`) in password / in handle | 422 `Invalid input.` | 422 |
| escaped `\ud800` in password / in handle | 422 `Invalid input.` | 422 |

Verbatim, tip:
```
[tip] login NUL in password: 422 echo=none route_conn_opened=False wrote=False queries=0 queries_carrying_mark=none | list keys=['loc', 'msg', 'type'] locs=['["body"]'] msgs=['Value error, Text contains an unsupported null character.']
[tip]   strict login NUL in password: no exception, 422
[tip]   strict login NUL in handle, password present: no exception, 422
```
Verbatim, base:
```
[base] login NUL in password: 500 echo=none route_conn_opened=True wrote=False queries=3 queries_carrying_mark=['SELECT o.operator_id, o.handle, o.display_name, '] | body 'Internal Server Error'
[base]   strict login NUL in password: raises psycopg.DataError; marker in str(exc): False; fragment in traceback text: False; fragment in diag.context: False
        str(exc), redacted: 'PostgreSQL text fields cannot contain NUL (0x00) bytes'
```

Controls, identical on tip and base:
- A wrong password and an unknown handle both answer 401 (`login 401 bodies identical: True`), with no echo.
- The seat answers 200 (`cookie set: True`), and its password appears in neither body nor headers.

The login SELECT carries the typed password as the bound argument to `crypt()` (`session.py:672–675`). That is by design, since verification happens in SQL, and it is not an echo.

### Console fields on the base: the payload reached PostgreSQL's error

On the base I placed the marker before and after a JSON `\u0000`, one field per probe, on a fresh fixture each time. The strict client (`raise_server_exceptions=True`) captured the exception text a server would log. Verbatim (`probe_base.txt`):
```
[base]   strict HandoffIn.reason NUL: raises psycopg.errors.UntranslatableCharacter; marker in str(exc): True; fragment in traceback text: True; fragment in diag.context: True
        diag.detail='\\u0000 cannot be converted to text.' diag.context='JSON data, line 1: ..."door-4472-seat", "reason": "<MARK>\\u0000...\nunnamed portal parameter $3 = \'...\''
[base]   strict RatifyIn.entity_ref NUL: raises psycopg.errors.UntranslatableCharacter; marker in str(exc): True; fragment in traceback text: True; fragment in diag.context: True
        diag.context='JSON data, line 1: ...ress_blocked", "entities": ["<MARK>\\u0000...
[base]   strict ManualRouteIn.owner_ref NUL: raises psycopg.errors.UntranslatableCharacter; marker in str(exc): True; fragment in traceback text: True; fragment in diag.context: True
        diag.context='JSON data, line 1: {"owner_ref": "<MARK>\\u0000...
[base]   strict harmed_recipients[1] NUL: raises psycopg.errors.UntranslatableCharacter; marker in str(exc): True; fragment in traceback text: True; fragment in diag.context: True
        diag.context='JSON data, line 1: ...mber-door4472@example.edu", "<MARK>\\u0000...
[base]   strict harmed_recipients[1] raw surrogate: raises psycopg.errors.InvalidTextRepresentation; marker in str(exc): True; fragment in traceback text: True; fragment in diag.context: True
        diag.detail='Unicode low surrogate must follow a high surrogate.' diag.context='JSON data, line 1: ...ber-door4472@example.edu", "<MARK>\\ud800V...
```
The rest of the base behaves like this:
- `RatifyIn.issue_class`, `RatifyIn.reason` (sealed as `ratification_reason`), `ManualRouteIn.reason` (sealed as `override_reason`), `DispositionIn.reason` (`disposition_reason`) and the escaped-surrogate element: the same, with `marker in str(exc): True`.
- Without the strict client, each of these is `500 … queries_carrying_mark=['INSERT INTO spine.event_staging (tenant_id, card']`.
- `StaleResolveIn.reason`: 500 with `psycopg.DataError` and `marker in str(exc): False`, since the refusal is client-side.
- `AttestIn.reason_code` NUL: `409 echo=['body']`, `'<MARK>\x00<MARK>' is not one of the ratified attestation reason codes …`.
- `FreezeIn.reason` NUL: 422, the twin's sentence.

### The same fields on the tip: value-free, and no query carries the payload

The tip ran 33 refusal probes: 10 fields × NUL / raw surrogate / escaped surrogate, plus `harmed_recipients[1]` × 3. Every one:
- answers 422;
- has exactly the keys `['loc','msg','type']` and loc `["body"]`;
- carries `Value error, Text contains an unsupported null character.` for a NUL and `Invalid input.` for either surrogate;
- shows `echo=none`, `route_conn_opened=False`, `wrote=False` and `queries_carrying_mark=none`.

Every strict re-run gives `no exception, 422`. The only statements executed are the three `require_operator` runs before FastAPI validates the body:
- `SELECT spine.current_tenant()` (`tenancy.py:88`);
- the GUC `set_config` in `session._conn` (`session.py:252`);
- `_SEAT_SELECT … o.operator_id = %s` (`session.py:515`).

```
[tip] HandoffIn.reason NUL: 422 echo=none route_conn_opened=False wrote=False queries=3 queries_carrying_mark=none | list keys=['loc', 'msg', 'type'] locs=['["body"]'] msgs=['Value error, Text contains an unsupported null character.']
      statements: ['SELECT o.operator_id, o.handle, o.displa..FROM spine.operators o JOIN spine', "SELECT set_config('app.tenant_id', %s, f", 'SELECT spine.current_tenant()']
[tip] harmed_recipients[1] NUL: 422 echo=none route_conn_opened=False wrote=False queries=3 queries_carrying_mark=none | list keys=['loc', 'msg', 'type'] locs=['["body"]'] msgs=['Value error, Text contains an unsupported null character.']
[tip]   strict harmed_recipients[1] raw surrogate: no exception, 422
```

**Item 1 result: the tip leaks no credential and no operator word. Not blocking.**

## Item 2: Behaviour

**Every listed field, tip:** see the 33 probes above. There is no 5xx anywhere on the tip.

**Positive controls, tip and base alike.** Each answered 200, with the route's connection opened:
- handoff-confirmed: `{"card_id":…,"overlay":"handoff_confirmed","by":"door-4472-seat"}`;
- ratify ×3: `{"ratified":true,…}`;
- route ×2: `{"routed":"manual",…,"owner_ref":"seat-door4472-oncall"}`;
- not-campus: `{"disposed":"not_campus",…}`;
- stale resolve: `{"resolved":true,"task_id":…}`;
- attest: `…"resolve":"verified_resolved","class":"operator_attestation"…`;
- freeze: `…"frozen_for_campus":true,"thrown_by":"door-4472-seat"…`;
- corrections: `{"staged":true,"harm_correction":true,"issued_by":"door-4472-seat"}`;
- login: 200 with the cookie.

### `AttestIn.reason_code`: the quoting 409 is still reachable

`verification.py:243–250` raises `f"{reason_code!r} is not one of the ratified attestation reason codes …"`, and the route passes it through (`console_api.py:3200–3201`, `HTTPException(status_code=409, detail=str(e))`). On the tip, a printable unknown code gives:
```
[tip] attest unknown printable reason_code: 409 echo=['body'] route_conn_opened=True wrote=False queries=7 queries_carrying_mark=none | str "'door4472-<MARK>' is not one of the ratified attestation reason codes (affected_people_unreachable · contact_would_create_safety_or_privacy_risk · eff…"
```
**Judgement: advisory.**
- The word goes back only to the operator who typed it, over their own authenticated session.
- It is at most 64 characters and, since this unit, free of NUL and surrogates.
- Nothing is logged.

It is door 4466's A6 class. The same class sits at `assign/store.py:157` and `:164` (`{ref!r} matches no operator seat …`, `… is a seat that has left`). The assign and reassign routes pass those through as 409s (`console_api.py:2817–2818`, `:2906–2907`). Driven on the tip (`probe_assign.py`): `assign unknown printable assignee_ref: 409 ref echoed in body: True`. The maker did not name this one. See A2.

### `FreezeIn`: the twin, and the console's reading

Tip, verbatim (`probe_tip.txt`):
```
[tip] freeze reason with TAB: 422 … | str 'the recorded reason is one line of plain text — 0083 refuses control characters at the schema, and this reason is read back on a standing row beside t'
[tip] freeze reason with U+0001: 422 … (the same twin sentence; also U+007F and U+2028)
[tip] freeze reason with NUL: 422 echo=none route_conn_opened=False wrote=False queries=3 queries_carrying_mark=none | list keys=['loc', 'msg', 'type'] locs=['["body"]'] msgs=['Value error, Text contains an unsupported null character.']
[tip] freeze whitespace-only reason: 422 … | str "the gravest switch is never unexplained — say what is happening on this campus. …"
```
- On the base, the NUL got the twin's string sentence. The twin (`console_api.py:2251`) still answers every other control character in its own words, before the connection opens.
- **The claim that the console reads a list as "no sentence" does not hold for this route.**
  - The freeze route's only console caller is `FreezeSwitch.commit` (`web/src/console/ConsoleShell.tsx:342–361`). It does `throw new Error(body?.detail || \`the switch was refused (${r.status})\`)` and renders `{refused}` (`:496`).
  - The `typeof parsed?.detail === 'string'` rule exists only in the `post()` helpers of `Dispatch.tsx:212–225` and `Holds.tsx:237–249`, and neither calls the freeze route.
  - Evaluated with node 26 on the tip's list body: `new Error(body?.detail || "…").message` → `"[object Object]"`. The Dispatch/Holds rule on the same body gives `"fallback (422)"`.

  So a NUL-bearing freeze reason, which the base answered with the twin's sentence, would now show the operator "[object Object]". I judge this advisory; see A1.

### `harmed_recipients`

The model is `list[Annotated[str, Field(min_length=1, max_length=200)]]`, the list is capped at 500, and `_refs` runs `storable_text` on each element (`console_api.py:2419–2426`). The route still filters invisible refs (`:2478–2484`).

| Body | Base | Tip |
|---|---|---|
| named + `""` | 200, staged lengths `[[27]]` (empty silently filtered) | **422** `Invalid input.`, nothing staged |
| named + `"   "` | 200, `[[27]]` | 200, `[[27]]` (still filtered) |
| `["", ""]` | 422, the route's "harmed people were named and every ref is blank …" | 422 list, `Invalid input.` |
| `["  ", " "]` | 422, the route's sentence | 422, the route's sentence |
| named + a 200-character ref | 200, `[[27, 200]]` | 200, `[[27, 200]]` |
| named + a 201-character ref | 200, `[[27, 201]]` | 422 |

**Callers.** `grep -rln "corrections\|harmed_recipients" web/src packages --include='*.ts' --include='*.tsx' --include='*.py' --exclude-dir=sheets` finds:
- no web file;
- in `packages`, only `console_api.py`, the notify/triage modules the route calls, and tests.

Nothing relies on the filter:
- `test_correction.py:138` hands `["", "  "]` to `issue_correction` directly, at the store level, which is unchanged.
- `test_reason_visible.py`'s invisible-name probe still gets 422.

The 200 bound refuses no ref that could ever resolve: the confession matches harmed refs against `spine.memberships.member_ref` (`confession.py:156–163`), and 0050 constrains that column with `CHECK (member_ref ~ '^[!-~]{1,64}$')` (`db/migrations/0050_the_memberships_mirror.sql:102–103`). **Not BEHAVIOUR.**

### The A2 guard

- **Count.** `grep -c field_validator` gives app.py 4, session.py 2, console_api.py 23. Less one import line each, that is 3 + 1 + 22 = **26** bindings. Walking the three modules the way the test does also gives 26 (app 3, session 1, console_api 22), all `mode=after`.
- **No other validator kinds.** The three files have no `model_validator`, `@validator`, `root_validator` or `Annotated` `*Validator`; the grep and the decorator walk agree. So the walk is complete today.
- **Interpolation reds it.** In sabotage S3, `storable_text`'s NUL sentence carries `{value!r}`. A2 then fails on all 12 validators that use the rule, and 13 route subtests fail too (`FAILED (failures=25)`).
- **Reach limit.** In sabotage S4, a branch in `_a_reason_is_one_plain_line` interpolates its value on a character none of the four probes carries (U+200B). A2 stays green: `Ran 2 tests in 0.001s` / `OK`. See A3.

### A6

- `app.py:781–786` builds the sentence from `', '.join(ESP_EVENTS)`, the module dict at `app.py:301`: `unknown ESP event — this record knows only delivery, bounce, complaint, and refuses to guess what a provider meant about a person's message`. The sentence is the same for every word.
- A marked word: tip `word echoed: False`, base `True` (the last lines of `probe_*.txt`).
- Door 4466's 224-probe DB-less matrix (`probe_nodb.py`) was re-run on U2f and on U2g. The outputs differ **only** on the unknown-event line, in all four modes (`echo=['body']` → `echo=none`). Both give `probes=224 statuses=[]`.

## Item 3: The rule's home

- **Static import graph.**
  - From its own package, `session.py` imports only `oidc` and `tenancy` (`:187–188`); `oidc.py` imports only `packages.spine.reasons` (`:76`).
  - Nothing outside `packages/spine/api` imports the api package.
  - Inside it, only `app.py:100` imports `console_api`. `app.py:32` (new) imports `session`, and `console_api.py:187–188` imports `storable_text` from it.
- **Dynamic check.** Each module was imported alone:
  - `session` loads `['packages.spine.api', '…api.oidc', '…api.session']`;
  - `console_api` adds only itself;
  - `app` loads all five.

  **No cycle.** No function-level import was added: the only indented imports in the three files are `app.py:388` and `:415`, which the base already has at `:396` and `:423`.
- **The body.** I extracted base `ReportIn.storable_text` (dedented one level) and tip `session.storable_text`. Their code lines are byte-identical: sha1 `985b46af9717d77dd7dce21ce0b2cef5cf0d1f9c` for both. Only a three-line comment was reworded ("these length-bounded fields" → "a length-bounded field").
- **The delegation.**
  - `ReportIn.storable_text` → `session.storable_text` (`app.py:211–216`).
  - `SmsInboundIn` and `EmailEventIn` still call `ReportIn.storable_text` (`:278–283`, `:332–337`).
  - test_sms_inbound `Ran 13 tests in 16.152s` OK, test_cascade_cancel `Ran 22 tests in 16.829s` OK, test_api `Ran 23 tests in 34.092s` OK.
  - The DB-less matrix is identical apart from A6.

## Item 4: Tests

These ran from the maker's worktree root with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4472`, one module per process, in the brief's order (`runs/tip/SUMMARY.txt`). Verbatim:
```
test_tenancy_guard           Ran 11 tests in 16.206s    OK
test_suite_integrity         Ran 6 tests in 22.905s     OK
test_api                     Ran 23 tests in 34.092s    OK
test_session                 Ran 18 tests in 15.900s    OK
test_session_oidc            Ran 40 tests in 33.087s    OK
test_sms_inbound             Ran 13 tests in 16.152s    OK
test_cascade_cancel          Ran 22 tests in 16.829s    OK
test_console                 Ran 55 tests in 16.247s    OK
test_console_route_guard     Ran 7 tests in 0.019s      OK
test_console_dispatch        Ran 21 tests in 17.106s    OK
test_console_holds           Ran 19 tests in 16.801s    OK
test_console_freeze          Ran 15 tests in 16.470s    OK
test_console_instruction     Ran 12 tests in 16.240s    OK
test_console_notices         Ran 16 tests in 16.102s    OK
test_console_approve         Ran 12 tests in 16.109s    OK
test_console_reject          Ran 14 tests in 16.706s    OK
test_reason_visible          Ran 22 tests in 33.245s    OK
test_console_text_boundary   Ran 5 tests in 16.126s     OK
test_triage_exits            Ran 36 tests in 16.669s    OK
test_verification            Ran 19 tests in 16.872s    OK
test_full_loop_rehearsal     Ran 1 test in 16.586s      OK
test_living_loop             Ran 18 tests in 25.115s    OK
```
- I also ran the maker's three other modules: test_confession `Ran 53 tests in 20.618s` OK, test_human_act_actor `Ran 10 tests in 15.959s` OK, test_stale_clock `Ran 23 tests in 16.215s` OK.
- `grep -E "skipped=|^ERROR:|^FAIL:"` over every green log finds nothing. test_session_oidc logs tracebacks from its own fake-IdP error paths, and all 40 of its tests pass.

**Sabotages.** These ran in a scratch worktree of `2964a05c` using exact-match edits (`sabotage.py`). Each was restored with `git checkout -- <path>`, and each time the check read `porcelain=[]`.

| # | Sabotage | Result |
|---|---|---|
| S1 | `LoginIn`'s `_text` line removed | test_console_text_boundary `Ran 5 tests in 16.409s` / `FAILED (failures=3)`: B1 NUL handle and password `500 != 422`, plus A2 (no session validator walked) |
| S2 | `CorrectionIn._refs` removed | `Ran 5 tests in 16.176s` / `FAILED (failures=1)`: B2's NUL element `500 != 422` |
| S3 | the NUL sentence interpolates `{value!r}` | `Ran 5 tests in 16.157s` / `FAILED (failures=25)`: A2 on 12 validators, B1 ×2, B2 NUL, and the sweep's NUL ×10 |
| S4 | a U+200B branch in `_a_reason_is_one_plain_line` interpolates `{v!r}` | A2's class `Ran 2 tests in 0.001s` / **`OK`**, the guard's reach (A3) |
| S5 | the explicit surrogate branch in `storable_text` deleted | A2's class `Ran 2 tests in 0.001s` / `FAILED (failures=1)`: A1's witness (door 4466 A1 is now pinned) |

**The new module against U2f's code** (copied into a scratch base worktree, then removed; porcelain `[]`): `Ran 5 tests in 16.773s` / `FAILED (failures=17)`. That matches the maker exactly.

**Container.**
- The tip run ended with the container already gone.
- Later runs left it up. `test_cascade_cancel` starts its database in `setUpClass` and has no `stop_db`.
- Each time, `docker ps -a --filter name=spine-intake-test-pg-4472` showed it `Up`. `docker rm -f -v spine-intake-test-pg-4472` exited 0 each time, and the final re-check is empty.
- I touched no other container.

## Item 5: Tenancy, fixtures, marks

**Tenancy.**
- The new module has eight statements.
- `L74 set_config('app.tenant_id', %s, false)` binds `T`.
- Four INSERTs bind `tenant_id` to `T` as their first value: `L75` operators, `L92` cards, `L98` event_staging and `L132` escalation_tasks.
- `L135 UPDATE … WHERE tenant_id = %s AND card_id = %s`, `L160 SELECT … WHERE tenant_id = %s AND card_id = %s` and `L267 SELECT payload … WHERE tenant_id = %s AND literal = …` each carry their own tenant predicate bound to `T`.
- The `test_cascade_cancel` addition has no SQL.
- test_tenancy_guard: `Ran 11 tests in 16.206s` OK.

**Fixtures.**
- The only email is `member-zoe@example.edu`, which already exists in `test_intake.py` and `test_human_act_actor.py`.
- There are no phone numbers.
- `space-halvorsen-1` already exists in `test_human_act_actor.py` and `test_triage_exits.py`.
- "she reached 911 on the line" already exists at `test_console_holds.py:721`; 911 is the emergency channel, not a fixture phone.
- Everything else is a `u2g-*` or `SES-*` marker. My probes used `door-4472-*`, `member-door4472@example.edu` and `FS-4472`.

**The marker password.** The test's marker password is a 13-character door-made ASCII constant (`PW`); a second one (`WRONG`) is never seated. I describe them and do not print them. The S3 sabotage log printed pieces of `PW` in its failure diffs, and I redacted them in my copy.

**Marks.** `git diff 62644f37 2964a05c | grep -E '^[+-]' | grep -v '^+++\|^---' | grep -c '⌁\|⚑'` → `0`.

## Item 6: Landing

- **Setup.** After `git fetch`, I made a scratch worktree at `origin/main` `3cf43416` and picked in turn:
  - `git cherry-pick --no-commit 62644f37…` (U2f, not on main): exit 0;
  - `2964a05c…`: exit 0 (`Auto-merging packages/spine/api/console_api.py`);
  - `92bed13b…` (U11g, not on main): exit 0 (`Auto-merging packages/spine/api/console_api.py`, `Auto-merging packages/spine/tests/test_lifecycle.py`).

  **No conflict.** `grep -c '^<<<<<<<\|^>>>>>>>'` returns 0, and 15 files are staged.
- **The combined bytes.**
  - `app.py`, `session.py`, `test_console_text_boundary.py`, `test_cascade_cancel.py`, `test_api.py` and `test_sms_inbound.py` are byte-identical to the tip (`cmp`).
  - `console_api.py` carries all eight bindings: `_text` at `:983, :1000, :1008, :1014, :1236, :2181, :3194` and `_refs` at `:2444`. It also carries the `Annotated` import and the `storable_text` import (`:193–194`).
- **Tests on the combined bytes**, verbatim:
  - test_console_text_boundary `Ran 5 tests in 16.270s` OK;
  - test_console_holds `Ran 27 tests in 20.307s` OK (U11g's tests are included: 19 → 27);
  - test_living_loop `Ran 18 tests in 25.245s` OK;
  - supplementary: test_console `Ran 55 tests in 16.388s` OK, test_reason_visible `Ran 22 tests in 32.597s` OK, test_cascade_cancel `Ran 22 tests in 17.168s` OK.
- **Field coverage** (`enum_fields.py`, every str field on every reachable body model):

  | Bytes | Result |
  |---|---|
  | base | 13 fields with no validator, exactly the unit's list |
  | tip | `routes=47 body models=25 str fields covered by a validator=34`, `NO validator: none` |
  | combined | `routes=49 body models=27 … covered=36`, `NO validator: none` |

  Main's `CloseIn` and U11g's new `ReopenIn` carry the plain-line rule, which refuses a NUL. door 4466's `probe_models.py` gives `text fields with NO max_length bound: []` on all three.
- The scratch worktree was reset and removed.

## Item 7: The maker's claims

| Claim | Result |
|---|---|
| Base: `LoginIn` NUL → 500 (psycopg DataError) | **Holds.** No payload in the error text |
| Base: `HandoffIn.reason`, `RatifyIn.*`, `ManualRouteIn.*`, `DispositionIn.reason` NUL → 500 with the payload in PostgreSQL's error text | **Holds** for all seven: `UntranslatableCharacter`, marker in `str(exc)`, `diag.context` and the traceback |
| Base: `StaleResolveIn.reason` NUL → 500 | **Holds** (`psycopg.DataError`, no payload) |
| Base: `AttestIn.reason_code` NUL → a 409 that quotes it | **Holds** |
| Base: `FreezeIn.reason` NUL → 422 from the twin | **Holds** |
| Base: `harmed_recipients[i]` NUL or surrogate → 500 with the payload in the error | **Holds**: NUL gives `UntranslatableCharacter`; raw and escaped surrogates give `InvalidTextRepresentation` |
| The body moved unchanged to `session.storable_text`; session.py is the cycle-free home; no late import | **Holds** for the code; the comment was reworded |
| `ReportIn`'s delegation leaves SMS and email untouched | **Holds** (modules green; matrix identical apart from A6) |
| 26 validators walked | **Holds** |
| Modules OK ("twenty-four" in the brief; the commit lists 25) | **Holds**: all 25 re-run green, every count identical to the commit body |
| Sabotages red: LoginIn rule → 3; element rule → 1; interpolating sentence → A2 alone 12 | **Hold** (3; 1; the full module gives 25, 12 of them A2's). The "A6 reverted" sabotage was not reproduced |
| The new module on U2f's code → `FAILED (failures=17)` | **Holds** exactly |
| An empty ref among named ones is now a 422 | **Holds.** A ref over 200 is now a 422 too, whitespace refs are still silently filtered, and an all-empty list gets `Invalid input.` instead of the route's sentence |
| A freeze NUL now gets the handler's list, which "the console reads as no sentence" | **The first half holds. The second does not** for this route: `ConsoleShell.tsx:361` shows "[object Object]" (A1) |
| `verification.py:244` still quotes an unknown reason code | **Holds.** The class also includes `assign/store.py:157/:164`, which is not named (A2) |
| `_plain`-family fields refuse a lone surrogate only through the length bound | **Holds.** `_a_reason_is_one_plain_line('x\ud800')` returns its value, and `ReadmitIn(reason='x\ud800')` fails with `string_unicode` |
| "Nothing in web/src calls" the corrections route | **Holds** |
| Commit title: "no refusal quotes a caller's word" | **Overclaims.** It holds for sentences built in the three files, but not for the app's answers (A2) |

## BLOCKING findings

none.

## Advisory

1. **A1. The freeze reader turns the NUL refusal into "[object Object]"** (`web/src/console/ConsoleShell.tsx:361`, rendered at `:496`).
   - What changed: on the base the operator saw the twin's sentence; on the tip they see "[object Object]". The server's side is right: 422, value-free, nothing written.
   - Why advisory:
     - a NUL cannot be typed into the `<input>` (`:432–437`) and could arrive only by paste or script;
     - the same reader already shows "[object Object]" for any list 422. That includes a reason over 512 characters, since the input has no `maxLength`, and a lone surrogate. This is door 4466's A5, pre-existing, and one of its twelve readers.
   - The cure is one line: the Dispatch/Holds `typeof detail === 'string'` rule at `ConsoleShell.tsx:361`. That belongs to the W-refusal-readers unit, and it also cures the over-length case.
   - Alternative: drop `FreezeIn._text`, since the twin already refused a NUL. But `test_console_text_boundary`'s sweep pins the list shape for freeze, so the test would change with it.
   - If ruling 89 is read as making any console-visible regression BEHAVIOUR, this is the one to weigh.
2. **A2. Two refusals still quote a caller's word, both outside the unit's files.**
   - `verification.py:243–250`: an unknown reason code gives a 409 through `console_api.py:3200–3201`.
   - `assign/store.py:157` and `:164`: an unknown or departed assignee ref gives a 409 through `console_api.py:2817–2818` and `:2906–2907`.

   Both were driven on the tip and echo the value. Neither is person data or SECURITY: the value goes back to its own author, over the author's session. The commit title's "no refusal quotes a caller's word" is therefore not true of the app's answers. Door 4466's "make the law exceptionless" line applies to both: name the closed set, or say "no such seat", without the value.
3. **A3. The A2 guard samples; it does not prove.** It calls each validator with four probes, so a branch those probes do not reach can interpolate and stay green (S4). It also walks only `field_validators` on module-level models in the three files; that is complete today, but a future `model_validator` or `Annotated[..., AfterValidator(...)]` would be skipped. A cheap strengthening is an AST check that no `raise ValueError(...)` inside a validator function is an f-string, `.format` or `%` expression, or a closed set of permitted sentences in the handler.
4. **A4. The `harmed_recipients` residue.**
   - Whitespace-only refs among named ones are still filtered silently (200).
   - The route's "every ref is blank" sentence is now reached only by all-whitespace lists; all-empty lists get `Invalid input.`.
   - The element bound (200) is looser than the only place a ref can resolve, `member_ref ~ '^[!-~]{1,64}$'` (0050:102–103). A 65–200-character ref is accepted here and refused later, loudly, at confession time. Restating the column's rule, as `_a_seat_is_a_name` does, would refuse it at the edge. Optional.
5. **A5. The storable_text comment was reworded.** "Moved unchanged" holds for the code only. Trivial.
6. **A6. The `_plain` family refuses a lone surrogate only through the length bound** (maker-disclosed; confirmed). Every text field is bounded today. A field that lost its `max_length` would let a surrogate through to the store.
7. **A7. Test hygiene.** `test_cascade_cancel.py:88` starts the database in `setUpClass` and nothing in the module stops it, so the container outlives the run. This is pre-existing and outside the diff.

## Could not verify

- Whether a browser lets a NUL into the freeze `<input>` by paste. There was no browser run, so A1's reachability is argued, not measured.
- No uvicorn process was run. "Server-side error text" here means the exception message, `diag` fields and traceback text that a server logs with `exc_info`, plus in-process log records. I did not read the PostgreSQL container's own log. Its `CONTEXT:` line would be the same text, but it was not captured.
- The maker's "A6 reverted" sabotage was not re-driven. The base and the tip were compared directly instead (base echoes, tip does not, in four mount modes).

## Deviations from the brief

- The sabotages ran in my own scratch worktree of the tip, not in the maker's worktree, because the brief marks that one read-only. Restoration and the porcelain checks were done there. The maker's worktree was used only as a read-only import root (`PYTHONDONTWRITEBYTECODE=1`), and its porcelain and ignored set are unchanged.
- I ran more than the brief listed: the maker's three other modules on the tip, and three supplementary modules on the combined bytes.
- One scratch log (S3) was redacted after the run, to remove pieces of the test's marker password that unittest had printed.

## Cost

- One agent, this one. I spawned none and delegated nothing.
- About 300k tokens of context.
- 37 test-module processes:
  - 25 on the tip;
  - 5 sabotage runs (3 DB-backed, 2 DB-less classes);
  - 1 new-module-against-base run;
  - 6 on the combined bytes.
- Probes:
  - 3 DB-backed probe runs (tip, base, assign);
  - 2 DB-less 224-probe matrices;
  - 7 model and field enumerations.
- About 50 minutes of wall time.

SAFE
