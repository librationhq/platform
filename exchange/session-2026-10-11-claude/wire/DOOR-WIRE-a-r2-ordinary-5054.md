*Saved verbatim by the orchestrating hand from worker 5054's SubagentHandback message (DOOR-WIRE-a round 2, the ordinary door over the wire's round 2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:45 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5054: ordinary door, round 2 of the Twilio wire unit (`claude/wire-twilio-4979`, `8865b5466..611412197`)

Door 5054 (worker id 5054), report-only. I built none of this unit. Clock (`date`, IST): began Sun Oct 11 19:58:57 and closed at 20:40:27, 2026-10-11.

## Measured opening and close

- **W's HEAD:** `6114121975a707ad427abc1d8a48016ebee51c70` at start and at end, on branch `claude/wire-twilio-4979` (`git -C W rev-parse HEAD`).
- **W's porcelain:** empty at start, and 0 lines at end (`git -C W status --porcelain | wc -l`).
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5054` gave 0 at start and 0 at end.
  - Mid-run, `spine-intake-test-pg-5054` was left running after a `test_twilio_wire` run. Its `TheWireOnTheRecord.tearDownClass` closes the connection but never calls `stop_db()`. `test_sms_inbound` has the same pattern: of the test modules, 119 call `start_db()` and 58 call `stop_db()`.
  - I removed that container, which is my own, with `docker rm -f -v` (exit 0). I touched no other container.
- **Scratch:**
  - The export and its versions were under `/private/tmp/claude-501/5054/` and are deleted (`ls -d` gives "No such file or directory").
  - My helper scripts (`sab.py`, `probe_redirect.py`, `probe_health.py`, `count_asserts.py`, `pii_scan.py`) are in the session scratchpad's `5054/` directory, outside every repository.
- **No writes to any repository:**
  - No fetch, no push, no gate, no provider call, no WebFetch.
  - `merge-tree` ran in its legacy three-argument form, which prints to stdout and writes no objects.
- **Slips, disclosed (none changes a result):**
  1. While I read the trailers, one command printed the commit author's git identity (name and address) to my terminal. It is not reproduced here.
  2. My own probe scripts would not import under `python3 -I`, because `-I` drops user site-packages and psycopg lives there. I ran them with `python3 -P -E -B` instead, which keeps cwd and env paths out. They import the export's modules, which I did not write.
  3. Every run used Python 3.14.3. CI pins 3.12, so this is **not the same oracle**.
  4. `test_fictional_register` walks W's tracked tree on its own. I printed only its tail.

## The mandate, item by item

### 1. Commits, numstat, walls, bindings

- **Commits:** `git -C W rev-list --count 8865b5466..611412197` gave **9**: e119a8e93, 0d1f76585, 6c26b87c4, 89066cf16, 2963f36c8, f2d5021b5, 8a9e82d95, 18ecb89e9, 611412197. Every per-commit +/− in the maker's report matches `git log --numstat` (for example 0d1f76585 is 3+17+48+19 = 87 added and 2+3+8+0 = 13 removed).
- **Round-2 numstat** (`git -C W diff --numstat 8865b5466..611412197`) equals the report exactly:

  | file | added/removed |
  |---|---|
  | ARCHITECTURE_MAP.md | 3/2 |
  | exchange/CHECKER_CHANGES.md | 32/0 |
  | api/app.py | 20/5 |
  | api/console_api.py | 11/9 |
  | notify/sms.py | 158/39 |
  | tests/test_health_seam.py | 13/8 |
  | tests/test_twilio_wire.py | 244/28 |
  | worker.py | 9/4 |

- **Whole unit:** `--shortstat a2eed0dfb..611412197` gave `9 files changed, 1521 insertions(+), 51 deletions(-)`.
- **No walled path:** `git diff --name-only a2eed0dfb..611412197 | grep -E -c '^(sheets/|exchange/founder-lane/|exchange/sealed-lane/)|DOSSIER|crucible/ANSWERS|\.env'` gave 0.
- **No bound file moved:**
  - `git diff --stat a2eed0dfb..611412197 -- tools/stranger_sources.json` was empty.
  - None of the 9 changed paths is named in that file at the tip (each tested by name: all False).
- **Register:** round 2 is a pure tail append (`@@ -738,0 +739,32 @@`). The first 738 lines at the tip hash `0061a806c5cc4f82`, the same as the whole file at 8865b5466, so entry 33 is byte-untouched.

### 2. The eight round-2 items, red re-driven in the export

**Method:**
- Export: `git -C W archive --format=tar 611412197 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!.env' ':!**/.env' | tar -x -C <export>`. Pipestatus was `0 0`, and a `find` for walled names in the export counted 0.
- Every run: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5054 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<module>.<Class>.<test>`.
- After each sabotage I copied the pristine file back and ran `cmp` on `sms.py`, `app.py` and `console_api.py`: exit 0 every time.
- Where an older `sms.py` lacks a symbol the tip test needs at import, I appended one shim line, `WEBHOOK_URL_ENV = "TWILIO_WEBHOOK_URL"`, and say so below. Where a file swap could not reach the tooth, I sabotaged the hunk at the tip instead.

**B1: the route binding.**
- *Red:* `app.py` taken from e119a8e93 (`git diff --quiet 8865b5466 e119a8e93 -- app.py` exit 0), with the tip's `sms.py` and test. `test_the_ROUTE_refuses_UNSIGNED_with_the_outer_guard_INERT` gave `AssertionError: 200 != 403 : b'{"reply":"If this is an emergency, call 911 … it is now opted out of routine texts; …","disposition":"consent",…}'` / `Ran 1 test in 26.079s` / `FAILED (failures=1)`.
- *Green, pristine:* `Ran 1 test in 25.663s` / `OK`.
- The guarantee sits on the handler: `app.py:108` `_twilio_signed`, bound at `app.py:731` `dependencies=[Depends(_twilio_signed)]`.

**B1: the spellings, both layers removed.**
- *Sabotage:* `app.py` from e119a8e93, plus `sms.py`'s outer test reverted to `scope["path"].endswith(INBOUND_PATH)` and `sms.py:379` made `if False:`.
- *Results:*
  - `%0A` and `%0a`: `200 != 403`.
  - Trailing slash: `307 != 403`.
  - `//webhooks//sms//inbound`, `/webhooks/sms/x/../inbound` and upper case: `404 != 403`.
  - The spelling test's write check: `Tuples differ: ((3, 0, 1), ([(True, 'member_sms_stop')], 1)) != ((2, 0, 0), ([(False, 'sis.contacts')], 0))`.
  - The newline STOP test: `([(True, 'member_sms_stop')], 1) != ([(False, 'sis.contacts')], 0)`.
  - `Ran 2 tests in 20.673s` / `FAILED (failures=8)`.
- *Why 8 and not the maker's 7:* I named the spelling test first. At e119a8e93 the module runs in alphabetical order, so the newline test opts the member out first, and the spelling test's final write check then sees nothing new.

**B1: the byte-exact path alone.** With only `sms.py:379` made `if False:`, the whole module gave `Ran 27 tests in 39.823s` / `OK`. See A2.

**B2: the body cap.**
- *Red:* `sms.py` from 0d1f76585 plus the shim line. `TheGuardReadsLittle` gave `403 != 413` for both the declared and the streamed body (`b'{"detail": "This request does not carry the provider\'s signature."}'`) / `Ran 1 test in 14.325s` / `FAILED (failures=2)`. The maker measured 11.679s.
- *Green:* `Ran 1 test in 0.437s` / `OK`.

**Replay.**
- *Why a hunk sabotage:* a file swap to 6c26b87c4 does not reach the tooth in the tip export. That guard signs over the request's Host, so the tip's signed requests get 403 before the replay check runs.
- *Sabotage at the tip:* `sms.py:430` `if sid in self._seen:` made `if False:`. Result: `AssertionError: 200 != 409 : <?xml …><Response><Message>Your report was received. …` / `Ran 1 test in 36.159s` / `FAILED (failures=1)`.
- *Never-release sabotage:* `sms.py:473` `self._seen.pop(sid, None)` made `pass`. Result: `Lists differ: [200, 409] != [200, 200]` / `Ran 1 test in 0.384s` / `FAILED (failures=1)`.

**The configured URL and repeated names.**
- *Run:* `sms.py` from 89066cf16 plus the shim line, whole module: `Ran 27 tests in 48.562s` / `FAILED (failures=10)`.
- That is the maker's 9 plus the redirect witness, which did not exist at the maker's 26-test run. The 9:
  - the request signed over its own URL, admitted (`test_a_WRONG_signature…`, `200 != 403`);
  - the unset URL, admitted (`test_a_REPEATED_name_or_an_UNSET_url…`, `200 != 403`);
  - seven positive witnesses refused by the Host-signing guard: `403 != 200` five times (2xx TwiML, 503 TwiML, REPLAYED, SIGNED STOP, SIGNED report), `[403, 403] != [200, 200]` (did-NOT-take), and `403 != 400` (NO reply).
- In that run the repeated-name request was refused because of its URL, so I isolated the tooth: `sms.py:408` `repeated = params is not None and len(` made `repeated = False and len(` gave `200 != 403 : …<Message>processed</Message>…` / `Ran 1 test in 0.235s` / `FAILED (failures=1)`.

**The sender's redirect refusal.**
- *Red:* `sms.py` from 2963f36c8 gave `'twilio refused: HTTP 404, error 20404' != 'twilio refused: HTTP 302, error None'` / `Ran 1 test in 1.052s`.
- *Probe* (my script; it prints booleans only):
  - On the pre-cure sender, the target received 1 request. Its method was GET, an Authorization header was present, and it **equals the sender's own header: True**.
  - At the tip: `twilio refused: HTTP 302, error None`, and the target received 0 requests.

**Health on three names.** `sms.py` from f2d5021b5 gave `AssertionError: 'twilio' != 'unconfigured'` / `Ran 1 test in 53.906s` / `FAILED (failures=1)`.

**Stale texts.**
- *Journey 4's pinned boot line:* I compared main's `test_journey_4_maintainer_recovers.py` expectation with the tip's `worker.py` literal by AST. Both are `'worker: wires unconfigured — sms (no provider), email (no provider)'`; byte-equal: True.
- `git diff --quiet a2eed0dfb 611412197 -- packages/spine/tests/test_journey_4_maintainer_recovers.py` exit 0, and journey 4 is OK (item 5).
- The second boot line meets only substring pins: `test_living_loop.py:1777` and `test_process_export.py:140` use `assertIn`, and no test pins line order. I read these; I did not run them.
- `sms_inbound`'s "no provider adapter yet" is corrected.

**Entry 33a.**
- *Every verdict line it cites matches the saved reports:* 5008 "REFUSED" at line 357, B1 at line 258, B2 at line 283; 5009 "REFUSED" at line 60, B1 at line 28, withheld detail at line 7; 5010 "SAFE" at line 235, "**None.**" at line 185, the bypass answer at line 12.
- *`test_health_seam`, by door 4951's definition* (my `count_asserts.py`, a2eed0dfb against 611412197):
  - Tests 31 → 32; calls in tests 87 → 91; helpers 2 → 2; markers 0 → 0.
  - REMOVED ×1: `self.assertEqual(set(body), {… 'spend_this_month_usd', 'mind'})`.
  - ADDED: ×1 the same set plus `'sms_wire'`; ×3 `self.assertEqual(self._health()['sms_wire'], 'unconfigured')`; ×1 `… 'twilio')`.
  - This is verbatim what 33a says. Round 2 alone is 90 → 91, with one `'unconfigured'` added.
- *`test_twilio_wire`, round 2:* tests 19 → 27; calls 60 → 84; one removed (`self.assertFalse(sms.wire_configured())`) and 25 added, among them `self.assertFalse(sms.inbound_guarded())`. The 8 added tests are exactly the eight 33a names.
- *The `FORWARDED_ALLOW_IPS` correction holds:* the installed uvicorn 0.52.0 has `proxy_headers` defaulting to True and `forwarded_allow_ips` to None, and the Dockerfile pins `uvicorn==0.52.0`. The comment near `sms.py:161` says what 33a says.

### 3. The J1 conflict

- **J1's branch tip is not 89e6a236d.** `git branch --list 'claude/j1*'` gives `claude/j1-intake-doors-4943` at **`c4f105b96`**; `89e6a236d` is its parent. The only commit after it, c4f105b96, changes `exchange/CHECKER_CHANGES.md` alone (5/4).
- **Merge-base:** a2eed0dfb for both.
- **The conflicts:** `git -C W merge-tree a2eed0dfb 611412197 89e6a236d` and the same against `c4f105b96` both give exactly **4** conflict blocks in 3 "changed in both" files:
  - `ARCHITECTURE_MAP.md`: the symbol count, `502` against `496`;
  - `exchange/CHECKER_CHANGES.md`: entries 33/33a against J1's 32, both appended at the tail;
  - `app.py`: the route decorator (`dependencies=[Depends(_twilio_signed)]` against J1's `503: {"model": SmsUnrecorded, "description": "Nothing was saved. " + SMS_REPLY_CONTRACT}`);
  - `app.py`: the `sms_inbound` docstring (the wire's corrected sentence against J1's unchanged stale one plus its new paragraph "THE DATABASE DOWN IS A 503 …").
- `test_api.py` and `test_sms_help.py` merge cleanly.
- **The decorator resolution is sound, read from both sides:**
  - J1's 503s are `JSONResponse(status_code=503, content={"reply": …})` (J1 `app.py:870` and `:938-939`). So `_reply_of` finds the reply, the guard releases the sid on a non-2xx, and Twilio gets 200 TwiML.
  - The dependency adds no OpenAPI parameter or response. J1's `_openapi()` 422-pop is unaffected.
  - `Depends` is imported on the wire side, on a line J1 does not touch. `SmsUnrecorded` and `SMS_REPLY_CONTRACT` are defined above the decorator in J1's file.
  - J1's OpenAPI test reads the route description for the contract sentence. That sentence sits in an auto-merged span of the docstring, not in the conflict.
- See A3 for what the maker's resolution leaves unnamed.

### 4. The health gap: reproduced and graded

My `probe_health.py` drives the console's predicate (`console_api.py:606` reads `wire_configured()`) beside the guard. There is no database: the route's `_conn` is patched to raise, and every request is either refused before the route or is an INFO that never touches the database.

| env placed | console `sms_wire` | `inbound_guarded` | signed form (console URL / own URL) | unsigned JSON |
|---|---|---|---|---|
| none | unconfigured | False | 400 / 400 | 200 |
| token only | **unconfigured** | True | 403 / 403 | 403 |
| sid + token + from, URL unset | **twilio** | True | **403 / 403** (`refused 403 — TWILIO_WEBHOOK_URL unset`) | 403 |
| all four | twilio | True | 200 / 403 | 403 |
| token + URL only | **unconfigured** | True | 200 / 403 | 403 |

- **The maker's gap is reproduced:** with three names placed and the URL unset, the console reads `twilio` while every inbound request is refused.
- **Grade: advisory, not blocking.** It fails closed. Every refusal logs its cause, and 33a and the round-2 report disclose it. `twilio` never appears while the webhook is open, because `twilio` implies the token, which implies the guard. So nothing falsely reassures in the dangerous direction.
- **Also measured:** the inverse states, which 33a does not name. See A1.

### 5. Modules, map, person-data, containers

- **Modules:** `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5054 PYTHONPATH=W python3 -P -m unittest packages.spine.tests.<module>`, one per shell call, no `cd`. A `-c` check shows the modules resolve from W (`…/wire-twilio-4979/packages/spine/notify/sms.py`).

  | module | result |
  |---|---|
  | test_twilio_wire | 27 in 54.962s, OK |
  | test_health_seam | 32 in 54.956s, OK |
  | test_sms_inbound | 13 in 57.108s, OK |
  | test_api | 23 in 112.238s, OK |
  | test_send_worker | 20 in 50.589s, OK |
  | test_cascade_wire | 11 in 52.902s, OK |
  | test_delivery_receipt_matrix | 16 in 281.462s, OK |
  | test_fictional_register | 13 in 14.457s, OK |
  | test_pii | 18 in 47.822s, OK |
  | test_suite_integrity | 6 in 47.686s, OK |
  | test_sms_help | 4 in 34.665s, OK |
  | test_tenancy_guard | 11 in 33.350s, OK |
  | test_journey_3_recipient_guided | 1 in 55.248s, OK |
  | test_journey_4_maintainer_recovers | 1 in 48.077s, OK |

  Every count equals the maker's. `env | grep -c '^TWILIO_'` gave 0 before the runs.
- **Map:** `python3 -P W/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. The script roots itself at `Path(__file__).parents[1]`, which is W.
- **Person-data:** `non_fictional_pii` over every added line of `git diff -U0 a2eed0dfb..611412197` gave `added lines: 1521`, `per-line hits: 0`, and `joined: []`.
- **Containers:** 0 at the end (see the opening).

### 6. Trailers on the round-2 commits

From `git log -1 --format='%(trailers)'`; git parses both trailers on each commit:
- **e119a8e93, 0d1f76585, 6c26b87c4, 89066cf16:** `Claude-Session: libration-phase-1-784211`, then `Co-Authored-By: Claude Opus 5.5 <the no-reply address>`.
- **2963f36c8, f2d5021b5, 8a9e82d95, 18ecb89e9, 611412197:** `Co-Authored-By: …`, then `Claude-Session: https://claude.ai/code/session_0156…` (the URL form of THE_HANDOFF §4.9).
- The maker's account is correct.
- **No commit carries `Landing-Basis`.** That is expected of maker commits, but see A8.

## BLOCKING

**None.**

## Advisory

- **A1. The health line no longer says what entry 33 said it was for. It is now true in one direction only.**
  - `twilio` reliably implies the guard is on. But `unconfigured` now covers three states: open (nothing placed), guarded and refusing everything (token only), and guarded and working (token + URL, without sid and from).
  - Entry 33's "Why" made the line "whether the inbound webhook demands Twilio's signature". 33a moves that meaning to the sender's state ("Its meaning moves with the product"), and `console_api.py:552-564` says so. The sms.py comment at `:74-82` tells the open case only in one direction.
  - With the maker's named gap (item 4), a mis-placed activation can leave the console reading `twilio` while every member's texted report and STOP is refused. The cause is logged.
  - Before activation, consider making `twilio` require all four names, or adding a value for "guarded, not live".
  - The activation line must name the fourth env, `TWILIO_WEBHOOK_URL`. The maker says the sheet line "needs placing by the hand"; I cannot read `sheets/`.
- **A2. The byte-exact path refusal (`sms.py:379`) has no witness of its own.**
  - Made `if False:` alone, it leaves `test_twilio_wire` green: 27 OK.
  - Unsigned spellings are still refused, by the signature check after `_names_inbound` routes them into the guard. So the maker's "refused 403 before the body is read" is unwitnessed, and a *signed* request on another spelling has no test.
  - This is not a hole: the guarantee is the route dependency, which the inert-guard test witnesses, red at `200 != 403`.
- **A3. The J1 resolution is named for half the conflict.**
  - J1's tip is `c4f105b96` (register-only over `89e6a236d`, the commit the brief and the maker name). The conflicts are the same against both.
  - The docstring conflict also needs a resolution: keep the wire's corrected sentence and J1's "THE DATABASE DOWN IS A 503" paragraph.
  - Regenerate the map rather than hand-merging 502 against 496. Order the register 32, then 33 and 33a.
  - In the merged tree, a 500 after save (J1's `raise`) releases the sid, so a replay files a duplicate. J1 already accepts a duplicate over a loss.
  - Door 5010's round-1 A8 still stands: one witness of J1's *real* 503 through `TwilioInbound` is owed. Door 5008 drove it at c4f105b96 in a scratch merge; no landed tree has it.
- **A4. The replay memory is per process (the disclosed `ponytail:` at `sms.py`'s `__init__`).**
  - Door 5009's A1 asked that replay be closed "or named as a residual in 2b, before any live token is placed".
  - It is named in 33a and in the code. `WIRE_GATE_CHECKLIST.md` 2b, which is the hand's, does not carry it yet.
- **A5. One refusal input was retired by design.**
  - In `test_a_WRONG_signature_is_403…`, the case "the right token over the WRONG url: the query is signed" became "the request's OWN url". With the configured URL, the request's query string is no longer signed.
  - That is harmless here: the route reads no query parameter in either J1's or the wire's version, and replay is refused.
  - 33a's "No assertion was weakened" is true by the assertion-call definition, but this input change is not itemised.
- **A6. Wording.**
  - `app.py:757` "the outbound seam carries it at the wire gate" stays. That is the second half of door 5008's round-1 A4; the reply now rides back as TwiML on the inbound 200.
  - 33a says "in `git log --oneline 8865b5466..` order" but lists the commits oldest first. `git log` prints newest first.
- **A7. Round-1 advisories that round 2 leaves open.** None blocks; each was already non-blocking.
  - Door 5008's A1: ruling 254's premise against test credentials receiving no webhooks. This is a fork for the founder.
  - Door 5008's A2: the fake accepts the 8-digit fiction To.
  - Door 5008's A8: the STOP reply's 911 line under Twilio's opt-out handling.
  - Door 5008's A10: the tests are coupled to `TWILIO_*` being unset, and now to `TWILIO_WEBHOOK_URL` as well.
  - Door 5008's A11: 21610 leaves no record.
  - Door 5008's A12 and door 5010's A1: S2 against E\* is not established.
  - The composition fork (door 5008's A7, door 5010's A3) sits at the person-data boundary, which ruling 236 halts for the founder.
- **A8. Every commit needs its own trailers.**
  - `evals/check_landing.py`'s `check_trailers` reads every commit in base..head for a `Landing-Basis`, a session trailer by shape (`^[a-z0-9]+-session$`, which both forms here pass), and `co-authored-by`.
  - None of the unit's 13 commits carries a basis, so the landing has to cut its own commits rather than carry these as they are.

## Could not verify

- **Twilio's live behaviour:** the signature against a Twilio-originated request; whether a TwiML `<Message>` is delivered; whether Twilio's opt-out handling passes our STOP reply; whether a real redirect from api.twilio.com would ever occur. The network is forbidden.
- **The activation sheet:** whether it carries the fourth env name. `sheets/` is walled.
- **The composed J1 + wire tree:** I resolved and drove nothing, by the brief's "by reading". J1's OpenAPI and HELP tests on the merged route are unrun.
- **Other readers of the boot output:** `test_living_loop`, `test_process_export` and `test_worker_seams` all read the worker's boot output. I read them (substring pins only) but did not run them, because they are outside the brief's list.
- **The maker's exact reds at their own commits:** my re-drives ran in the tip export, with one disclosed shim line and three hunk sabotages. The red strings match the maker's; the counts differ, as explained (8 against 7, and 10 against 9).
- **The worker fork:** 33a's "The hand takes the first option: the worker stays unwired" attributes a decision to the hand. I did not find its record in the files I was given.
- **The `root_path` claim:** I did not drive 33a's "a `root_path` deployment is refused whole". By reading, it holds only where the proxy does not strip the prefix.
- **The interpreter:** Python 3.14 here, 3.12 in CI. Not the same oracle.

SAFE
