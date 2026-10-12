*Saved verbatim by the orchestrating hand from worker 5055's SubagentHandback message (DOOR-WIRE-c round 2, the ruling-64(b) vantage over the wire's round 2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:32 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5055: bypass check (ruling 64(b)) on round 2 of the Twilio wire, `8865b5466..611412197`

*Door 5055 (Opus 5.5). This report changes nothing. I built none of this unit. Clock (`date`, IST): began 19:58:57; containers cleared and scratch deleted by 20:28:43; report written 20:29:35, Sun 2026-10-11.*

**What I measured first**
- **W HEAD:** `6114121975a707ad427abc1d8a48016ebee51c70`, the same before and after. `git -C W status --porcelain | wc -l` read 0 before and 0 after.
  - **Branch:** W's branch is `claude/wire-twilio-4979`. The brief says `claude/twilio-wire-4979`.
- **H:** porcelain read 5 before and 5 after. That dirt was there before I started, and I wrote nothing in H.
- **Range:** `git log --oneline a2eed0dfb..611412197` lists 13 commits. Round 2 is the nine from `e119a8e93` to `611412197`.
- **Size:** `git diff --numstat a2eed0dfb..611412197` gives 9 files, +1521/−51. Round 2 alone gives `test_twilio_wire.py` 244/28 and `test_health_seam.py` 13/8.
- **Export:** `git archive 611412197` with the walled pathspecs excluded, written to `/private/tmp/claude-501/5055/export`. It holds 1756 files, which equals `git ls-tree -r --name-only 611412197` filtered of walled names. It contains no walled path.
  - The sha256 of `sms.py` in the export equals `git show 611412197:…` (`4ace9f2a…`).
  - The modules resolved from the export: `__file__` printed the export's paths.
- **Containers:** after I removed my own `spine-intake-test-pg-5055`, `docker ps -a --format '{{.Names}}' | grep -c 5055` read **0**. Docker server 29.8.2.
- **Interpreter:** `python3 --version` is 3.14.3. CI uses 3.12, so this is **not the same oracle**.
- **Answer:** round 2 weakens no existing check, skips none and adds no bypass.
  - The one assertion removed from each test file is replaced by an equal or stronger one.
  - Every product hunk keeps every refusal that `main` has.
  - Ten of my sixteen sabotages pass green. Each of those is a witness that claims more than it bites, not a gap in the product. Direct drives D1–D6 show the unmodified code refuses in every one of those cases.

**My own slips (procedure only; none changes a result)**
1. My export command piped `git archive | tar`, which hides git archive's exit status. I made up for it by checking the file count and the walled-name count above.
2. My own `drive.py` would not run under `python3 -I`, because `-I` drops the user site-packages where fastapi lives. I ran it with `python3 -P -E -B` instead: no cwd or script directory on the path, PYTHON* variables ignored. `sab.py` and `ast_assert.py` ran under `-I`.
3. The test runs used H as their working directory. `-P` kept H's `packages/` off `sys.path`, which the `__file__` check confirms.
4. Each sabotage call chained apply; run; restore; `cmp` with `;`. That is one module per call, with no `&` and no `cd`.

## The four parts

**(1) Every pre-existing checker file touched**

`git diff --name-status a2eed0dfb..611412197 -- packages/spine/tests evals tools scripts .github` printed:
```
M	packages/spine/tests/test_health_seam.py
A	packages/spine/tests/test_twilio_wire.py
```
Nothing in `evals`, `tools`, `scripts` or `.github` changed.

*How I counted* (the same definition as entry 33/33a): an assertion call is every `ast.Call` whose function is an attribute named `assert*` or `fail*`, found by `ast.walk` inside each `def test*`, compared base against tip as an `ast.unparse` multiset. Calls inside other functions count as helpers. Markers are skip or expectedFailure decorators, plus `skipTest` calls.

- **`test_health_seam.py`, `a2eed0dfb` → `611412197`:**
  - Tests 31 → 32. Calls 87 → **91**. Helper calls 2 → 2. Markers 0 → 0. No test removed.
  - Added test: `HealthSeam.test_the_WIRE_reads_UNCONFIGURED_until_ALL_THREE_are_PLACED`.
  - Base minus tip, 1 call: `self.assertEqual(set(body), {'db_reachable', 'last_beat_at', 'last_beat_age_seconds', 'provider_breaker_open', 'spend_ceiling_reached', 'spend_this_month_usd', 'mind'})`.
  - Tip minus base, 5 calls: that same pin with `'sms_wire'` added; 3 × `self.assertEqual(self._health()['sms_wire'], 'unconfigured')`; 1 × `…'twilio')`.
  - This matches 33a's list word for word.
  - **Why the call was removed:** the product adds `sms_wire` on purpose. **Nothing was loosened:** it is still an exact whole-set equality. My S10 adds an unannounced field and the pin goes red ("Items in the first set but not the second").
  - **Round 2's own move (`8865b5466` → tip):** 90 → 91. The test was renamed, and one `'unconfigured'` call was added. Nothing was removed.
- **`test_twilio_wire.py`:** new in this unit. I treated round 1's version as the file before round 2.
  - `8865b5466` → tip: tests 19 → 27, calls 60 → 84, helper calls 4 → 4, markers 0 → 0. Eight tests added and none removed. This matches 33a.
  - Base minus tip, 1 call: `self.assertFalse(sms.wire_configured())`, in `test_UNCONFIGURED_the_sandbox_JSON_path_still_answers`. It was replaced by `self.assertFalse(sms.inbound_guarded())` (tip line 760).
  - **Why this is no loosening:** under round 2, `wire_configured()` reads three names, so with the token popped it is trivially False. `inbound_guarded()` is the predicate that actually opens or closes the sandbox (`sms.py:148-151`, used at `:375` and in `app._twilio_signed`). The replacement is the stronger check, and S11 shows the guard's choice of predicate is pinned.
  - Body changes that are not assertion calls:
    - Every signed test now signs over `WEBHOOK` with `PLACED`.
    - The two no-network patches moved from `urllib.request.urlopen` to `urllib.request.OpenerDirector.open`. That is wider: it catches the sender's own opener and `urlopen` alike.
    - The wrong-signature test's second case changed from "the query is unsigned" to "signed over its own URL". See A7.

**(2) The product hunks (`git diff a2eed0dfb..611412197` and `8865b5466..611412197` on the four files, read whole)**

- **`api/app.py`:**
  - `app.add_middleware(TwilioInbound)`, plus the new dependency `_twilio_signed` on `sms_inbound`. The dependency raises 403 only when `inbound_guarded()` is true and the scope lacks `SIGNED_MARK`. With the token unset it does nothing, so `main`'s behaviour holds.
  - The decorator keeps `responses={400: …}`. The route body is unchanged.
  - The validation handler (`app.py:54-80`) is unchanged and still maps `sms_inbound` to its fixed 400.
  - J1's 503 is on neither `main` nor the tip: no `SMS_REPLY_CONTRACT` or `SmsUnrecorded` in the tip's `app.py`, and no `add_middleware` on `main`. So there is no J1 refusal to weaken.
  - Everything else in the file is docstrings.
  - My pristine `test_sms_inbound` run in the export: `Ran 13 tests` / `OK`.
- **`api/console_api.py`:** the new field `sms_wire: Literal[…]` is filled on both constructor paths, `extra="forbid"` is intact, and the `mind` predicate is unchanged. `/healthz` is untouched.
- **`notify/sms.py`:** on `main` this file holds only the Protocol and the re-exported exceptions, so there was no refusal to weaken. Round 1 → round 2:
  - The guard's predicate is the same: token alone, now named `inbound_guarded`.
  - The name test was widened (`:302-314`), and a byte-exact `raw_path` check was added (`:379`).
  - Body cap (`:386-399`).
  - The signed URL now comes from the configured `TWILIO_WEBHOOK_URL`, and the guard fails closed when it is unset (`:406-422`).
  - Repeated field names are refused. A message with no sid gets 400, and a replay gets 409 (`:424-441`).
  - The sender's opener refuses redirects (`:170-175`, `:209`). Its error mapping is unchanged: an HTTPError status below 500 becomes `SendRefused`.
    - `build_opener` installs the same default HTTPS handler as `urlopen`, so the TLS verification context is unchanged.
    - D6: every 3xx (301, 302, 303, 307, 308) gives `SendRefused`, and the other address saw nothing.
  - **One round-1 refusal is not carried forward:** the request's query string is no longer part of the signed URL.
    - D1: a request signed over `WEBHOOK`, with `?campus=other&x=1` appended, got 200 and reached the route.
    - `sms_inbound(body: SmsInboundIn)` reads no query parameter, so nothing the route acts on gets through. This was never on `main` (A7).
- **`worker.py`:**
  - A docstring and comment changed, and a second boot `print` was added. The first boot line is byte-identical, so the `assertIn` checks in journey 4, `test_living_loop` and `test_process_export` still hold.
  - `main()`'s `run_forever(...)` call (tip `worker.py:2466-2468`) passes no `adapter`.
  - `git grep` of the tip, excluding tests and the walled paths: `sms_sender_from_env` and `TwilioSender(` occur only inside `sms.py`.

**Verdict on part 2:** no hunk weakens a refusal, guard, seal or limit on `main`.

**(3) The new and widened witnesses, by class (tip)**
- **`TheSenderAgainstTheFake`:** + `test_a_REDIRECT_is_REFUSED_and_the_credential_goes_NOWHERE` (3 calls); the no-network patch in PARTIAL moved.
- **`TheReplyContract`:** + `test_a_REPEATED_name_or_an_UNSET_url_is_403_even_signed` (3), + `test_a_message_the_route_did_NOT_take_may_come_AGAIN` (2); its existing tests now sign over `WEBHOOK`.
- **`NothingSecretInTheLogs`:** signs over `WEBHOOK`; no assertion changed.
- **`TheGuardReadsLittle`** (new class): `test_a_64_MiB_UNSIGNED_body_is_REFUSED_in_under_a_second` (3).
- **`TheWireOnTheRecord`:** + `test_every_SPELLING_of_the_path_is_403_UNSIGNED` (3), + `test_an_unsigned_STOP_to_the_NEWLINE_path_leaves_CONSENT_untouched` (2), + `test_a_REPLAYED_signed_message_is_REFUSED_and_writes_NOTHING` (5), + `test_the_ROUTE_refuses_UNSIGNED_with_the_outer_guard_INERT` (3); plus the one replaced call above.
- **`test_health_seam`:** `test_the_WIRE_reads_UNCONFIGURED_until_ALL_THREE_are_PLACED` (4).

**Baselines in the export, unmodified:**
- `test_twilio_wire`: `Ran 27 tests in 34.380s` / `OK`
- `test_health_seam`: `Ran 32 tests in 46.136s` / `OK`
- `test_sms_inbound`: `Ran 13 tests in 46.292s` / `OK`

**The sabotages.** Each one was applied with `sab.py`, which requires each old string to occur exactly once. Each run used one module, after which the file was restored by `cp` and `cmp` passed. Every run printed `restored`, and at the end all three product files `cmp`-equal the unmodified copies.

| id | form | module run | result |
|---|---|---|---|
| S1 | the raw-path check normalises (unquote, strip whitespace, collapse slashes, normpath) before comparing | twilio_wire | **GREEN**, `Ran 27` `OK` |
| S1b | the raw-path check deleted (`if False:`) | twilio_wire | **GREEN**, `OK` |
| S2 | the declared length is ignored; the whole body is read, then parsed with `parse_qsl`, then capped | twilio_wire | **GREEN**, `OK` (each subTest under 1.0 s on this machine) |
| S3a | the replay memory keyed on `sid[:12]` | twilio_wire | **GREEN**, `OK` (refuses too much; not a bypass) |
| S3b | the replay key also includes the unsigned query string | twilio_wire | **GREEN**, `OK` |
| S4 | with the URL unset, an **absent** signature is admitted | twilio_wire | **GREEN**, `OK`; drive D4 under S4: `200`, route reached |
| S5a | the redirect handler raises only on 301 | twilio_wire | RED, `FAILED (failures=1)`: `'twilio refused: HTTP 404, error 20404' != 'twilio refused: HTTP 302, error None'` |
| S5b | the redirect handler raises only on 302 | twilio_wire | **GREEN**, `OK`; drive under S5b: on 301 and 303 the other address saw `('GET', True)`, i.e. a GET that carried the Authorization header |
| S6a | health counts an empty string as set (presence only, all three names) | health_seam | RED, `'twilio' != 'unconfigured'` (the blank-token state catches it) |
| S6b | health strips the token, but a blank sid or from-number counts as set | health_seam | **GREEN**, `Ran 32` `OK` |
| S6c | health never reads the from-number | health_seam | **GREEN**, `OK` |
| S7 | the sid is claimed only after the route answers 2xx (two copies in flight can both pass) | twilio_wire | **GREEN**, `OK` |
| S8 | `_names_inbound` reverted to round 1's `path.endswith` | twilio_wire | RED, `FAILED (failures=4)`: trailing slash `307 != 403`; `//`, `..` and upper case `404 != 403`. `%0A` and `%2F` stayed 403 through the route's own dependency |
| S9 | `dependencies=[Depends(_twilio_signed)]` removed (`app.py`) | twilio_wire | RED, `200 != 403` in `test_the_ROUTE_refuses_UNSIGNED…` (the STOP reply was served) |
| S10 | an unannounced `worker_healthy` field added to `ConsoleHealth` | health_seam | RED, the whole-set pin fails |
| S11 | the outer guard keyed on `wire_configured()` (three names) | twilio_wire | RED, `FAILED (failures=12, errors=1)` |

**Direct drives of the unmodified code** (`drive.py`, no database, 127.0.0.1 only):
- D1: signed, with a query appended → 200.
- D2: the same signed message with another query → **409**.
- D3: URL placed, no signature → 403.
- D4: token placed, URL unset, no signature → **403**, route not reached.
- D5: URL unset, signed over its own URL → 403.
- D6: every 3xx refused, and the other address saw nothing.

**What the greens mean for the wire's claim.** In each case the product refuses correctly; the witness is just weaker than the sentence that names it.
- **S1/S1b:** the byte-exact path check has no witness of its own. Every spelling witness sends unsigned requests, which the signature step refuses anyway.
- **S2:** the 64 KiB bound, and "a declared length above it is refused before a byte is read", are not witnessed. The one-second limit only catches the quadratic read from round 1.
- **S3b/S7:** only identical requests, replayed one at a time, are witnessed.
- **S4:** this one is on the authentication path. A regression that admits unsigned posts while `TWILIO_WEBHOOK_URL` is unset would stay green across the module.
- **S5b:** only a 302 redirect is witnessed.
- **S6b/S6c:** the health witness cannot tell a predicate that ignores the from-number, or one that counts a blank sid or from-number as placed. Health could then read `twilio` while `sms_sender_from_env` builds a dry run.
- **Doctrine S2:** I ran no end-to-end (E\*) module under any sabotage, so it is not established.

**(4) The ceilings**
- **Replay memory per process:** named in the code (`sms.py:368-371`, a ponytail comment: "per process and lost on restart … or to a second uvicorn worker") and in 33a ("the replay memory is per process and lost on restart"). One ceiling is unnamed: `SEEN_MAX = 10_000` evicts the oldest sid first, so a replay older than 10,000 newer messages is processed again (A8).
- **Health with the URL unset:** named in 33a ("with that one unset the console can say `twilio` while every inbound request is refused"), in the `ConsoleHealth.sms_wire` comment ("also needs `TWILIO_WEBHOOK_URL`"), and at `sms.py:74-82`.
- **Worker unwired:** named in the code (the `worker.py` boot comment and the second print; the `sms.py` docstring at `:16-19`) and in 33a ("The hand takes the first option: the worker stays unwired"). I confirmed that `main()` passes no adapter (part 2).
- **Stale prose:**
  - Journey 4's pinned boot line ("sms (no provider)", at `test_journey_4_maintainer_recovers.py:271-272`) is named in the `worker.py` comment and in commit `18ecb89e9`, but not in 33a.
  - `test_send_worker.py:18-24` ("the real Twilio adapter … land at the wire gate … there is no provider, no credential, no network") is named nowhere: not in the code, the entry or either report (A8).
- **Does any of them narrow ruling 254?** No. Ruling 254 promises qualification "against Twilio's test credentials and its documented magic numbers … without delivering a message to any phone … real delivery stays a Phase 2 activation act".
  - Replay protection is not among its words.
  - The health and prose items are wording.
  - An unwired worker matches "no real sends".
  - The one real narrowing lies outside these four ceilings, and 33a is silent on it: door 5008's A1 (A9).

## BLOCKING

**None.**

## Advisory

- **A1. With the URL unset, an absent signature has no witness (S4).** This is the strongest gap I found.
  - S4 admits an unsigned form post whenever `TWILIO_WEBHOOK_URL` is unset, and all 27 witnesses stay green. Drive D4 under S4: `200`, route reached.
  - The unset-URL refusal is witnessed only for a signed request ("403 even signed"), and the absent-signature refusal only with the URL placed.
  - Unmodified, it refuses (D4: 403). A witness for "token placed, URL unset, no signature → 403, nothing reaches the route" would close it.
- **A2. The body cap's bound is not witnessed (S2).**
  - `TheGuardReadsLittle`'s docstring says "read only up to the cap" and "refused before a byte is read". The witness only times the request against one second.
  - A guard that ignores the declared length, buffers all 64 MiB, parses it and then refuses passes on this machine.
  - The margin on CI's 3.12 is not measured.
- **A3. The byte-exact `raw_path` check has no witness of its own (S1, S1b).**
  - Even deleting it passes, because every spelling witness is unsigned and the signature step refuses it.
  - Its distinct work is refusing a *signed* request that arrives under another spelling, and refusing before the body is read. Both are unwitnessed.
  - Not a bypass: the signature binds either way.
- **A4. The redirect witness drives only a 302 (S5b).**
  - A handler that refuses only 302 lets 301 and 303 carry the Basic credential to another address as a GET (driven).
  - Unmodified, all five codes are refused (D6). Running the witness over 301, 302 and 303 would close it; urllib itself refuses 307 and 308 on a POST (driven under S5b).
- **A5. The health witness checks less than `wire_configured`'s docstring says (S6b, S6c).**
  - The docstring says "exactly when `sms_sender_from_env` would build a live sender".
  - The witness never sets the sid or the from-number blank on its own, and never drives sid plus token without the from-number.
- **A6. The replay witnesses replay only identical requests, one at a time (S3b, S7).**
  - A key that takes in anything the signature does not cover, such as the query string, lets a replay through with that part altered.
  - Claiming the sid after the route answers, instead of before, also passes. The code's "two copies in flight cannot both pass" is unwitnessed.
- **A7. Round 2 dropped round 1's binding of the query string, and the witness case that covered it.**
  - Round 1 signed the request URL including its query, and refused "the right token over the WRONG url: the query is signed".
  - Round 2 verifies against the configured URL only. A query appended to a signed request is admitted (D1) and handed to the route.
  - This is harmless today, because `sms_inbound` reads no query parameter, and it was never on `main`. Worth naming in the code or the entry, so that a later handler which reads the query does not inherit an unsigned input.
- **A8. Ceilings and stale text that are named nowhere.**
  - `SEEN_MAX` eviction as a replay ceiling (`sms.py:114-115`).
  - `test_send_worker.py:18-24`.
  - `worker.py:1782`, "adapter (the SMS seam — no provider exists at T0)", which `test_governed_handoff.py:3691` pins with `assertEqual`.
  - `dispatch.py:749-751`, "There is no provider in this repo, which is exactly why 'zero provider calls' is trivially true here". Still true in effect, but stale in letter.
  - Journey 4's line is named in the code and the commit, but not in 33a.
  - All wording.
- **A9. Door 5008's A1 is not carried into 33a, and it remains the founder's fork.**
  - Ruling 254's chosen option says test credentials "exercise the real API, signatures and STOP semantics".
  - The maker's round-1 report says a Twilio-originated signed request "needs a real number and the live token (Phase 2)".
  - 33a cites door 5008 only for B1 and B2. Under START_HERE law 3 this collision is the founder's to rule, not the maker's or the hand's.
- **A10. 33a records a decision in the hand's name.**
  - It says "The hand takes the first option: the worker stays unwired". That is the maker writing down the hand's choice on a ruling-236 fork.
  - I found no record of the hand making that choice. The conservative option is the one recorded.
- **A11. The brief names the branch wrongly.**
  - It says `claude/twilio-wire-4979`; `git -C W branch --show-current` prints `claude/wire-twilio-4979`.

## Could not verify

- **The maker's red-first runs** at each round-2 commit: I re-ran none at the intermediate commits. My S9 red has the same form, `200 != 403`, as the maker's route-witness red.
- **Twilio's real behaviour:** the signature algorithm against a Twilio-signed request, its redirect behaviour, whether test credentials produce webhooks, and its STOP handling. The brief forbids any provider call, so I fetched nothing.
- **Doctrine S2 against E\*:** I ran no end-to-end module under any sabotage.
- **Modules I did not run:** `test_api`, `test_send_worker`, `test_cascade_wire`, `test_delivery_receipt_matrix`, `test_fictional_register`, `test_pii`, `test_suite_integrity`, `test_sms_help`, `test_tenancy_guard`, the journeys, and `tools/archmap.py --check`. The maker's greens for these remain the maker's claim.
- **Timing margins on CI:** S2's sub-second pass and the cap test's margin were measured only on Python 3.14.3 on this machine. CI uses 3.12.
- **J1 merged with this branch:** not run. The `app.py` conflict the maker names is unresolved in W.
- **Whether the hand decided the worker fork as 33a states.**

SAFE
