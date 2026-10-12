*Saved verbatim by the orchestrating hand from worker 4979's round-4 SubagentHandback message (M-WIRE round 4 on doors 5065 and 5066; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:37 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4979, round 4: all eight items are committed at tip `ac76d2109`, and the nineteen modules passed at `d3ea9ba71`.

**State on resume (05:35 IST, 2026-10-12):**
- HEAD was `d3ea9ba71`, the tree was clean, and no container named 4979 was up.
- Items 1–7 were already committed (hashes below).
- The nineteen-module run at `d3ea9ba71` had finished at 02:32, before the stop: all 19 OK.
- Item 8, the round-4 note 33c, existed only as a draft in my scratch directory. Nothing was lost.
- I finished 33c and committed it as `ac76d2109`.
- The tree is clean, containers are 0, and I deleted the ignored `.pyc` files from my own worktree. That was 70 at round 4's opening: door 5065's archmap file plus journey 4's worker subprocess files. Then 69 more from journey 4's run tonight.
- No push, no fetch, no provider call.

**Commits, oldest first:**
- `5624206fd` (+51/−4) item 4: a refused claim fails closed and closes its connection
- `4b370d8f8` (+88/−36) item 1: only a failed connect runs the route unclaimed
- `4953cfd48` (+10/−3) item 2: the window's real consequence in the docstring
- `661bbbe5c` (+63) item 3: the durable release witnessed
- `07252d9ab` (+55) item 5: the claim row pinned, and the claim run as `spine_app`
- `0999dd47f` (+49/−34) item 6: health in four states
- `d3ea9ba71` (+14/−10) item 7: one redirect target per code, and 0129's header carries its command
- `ac76d2109` (+17) item 8: register entry 33c

Round 4 overall (`git diff --shortstat c942de956..HEAD`): 7 files, +334/−74. The largest are `test_twilio_wire` (+204/−3), `app.py` (+42/−27) and `sms.py` (+27/−12).

**Item 1.** `_claim_inbound` now runs the route unclaimed only when `psycopg.AsyncConnection.connect` raises. Any psycopg error after the connection is open fails closed: the guard answers 503 `REFUSED_UNCLAIMED` and runs nothing.
- Witness: two copies sent at once under `PGOPTIONS='-c lock_timeout=100'` must give `[200, 409]` or `[200, 503]`, and the route must run once.
- Red against the previous claim: "[200, 200] not found in ([200, 409], [200, 503])".
- Door 5066's X6 (every psycopg error run unclaimed) reds this witness and also the refused-claim witness (`200 != 503`).

**Item 2.** The docstring now says the true consequence. A message taken while the claim cannot connect is never claimed. So every later replay of that captured request is processed again, and a replayed START after the member's own later STOP puts them back on. 33c corrects 33b's "unrecorded" sentence.

**Item 3.** On the database, a route fails once with 500, then the same signed sid is sent again: `[500, 200]`, the route runs twice, and one claim row stands.
- Red under X1 (the claim committed right after its INSERT): `[500, 409] != [500, 200]`.

**Item 4.** A signed sid outside 0129's CHECK is refused cleanly: no transaction left idle, 503, no report.
- Red against the round-3 claim: "1 != 0 : the refused claim left its connection open".
- Red when a refused claim runs the route anyway: `200 != 503`.
- **One sabotage did not bite, disclosed in 33c:** leaving the connection unclosed on the normal path stays green, because the connection is garbage-collected when the claim ends. The real leak was on the exception path, and the round-3 red above shows it.

**Item 5.** The stored claim row must be `[(this campus, the form's MessageSid)]`. I seeded a second fictional campus whose id sorts first, so a row stored under the wrong campus is visible.
- X2 (the registry's first campus) and X7 (the header count added to the key) both red on the stored row.
- A leg runs the claim as `spine_app` via a `PGOPTIONS` role setting, under forced row security. `current_user` reads `spine_app`, the claim is taken, and a row for another campus under this campus's context is refused with `InsufficientPrivilege` (door 5066's V2).
- A claim without its tenant context passes as the superuser but reds this leg: "None is not True".

**Item 6: I picked `refusing` for the URL-unset state,** because it says what the webhook does with every inbound request, in the guard's own word (refused 403). `wire_state()` now answers:
- `unconfigured`: the token unset or blank, so the webhook is open;
- `refusing`: the token placed and the URL unset, so every inbound request is refused;
- `guarded`: the token and URL placed, the sid or from-number missing;
- `twilio`: all four placed.

`ConsoleHealth.sms_wire`'s allowed values gain `refusing`. The health legs are re-pinned from eight to ten, including door 5066's token-absent leg (a checker change in the 33 series; before and after are quoted in 33c).
- Red against the three-state line: `'guarded' != 'refusing'` on two legs.
- X4: `'guarded' != 'unconfigured'`.

**Item 7.**
- Redirect witness: under 5055's S5b it now reds exactly 301 and 303.
- 0129's header carries the command that lists the sibling claimants instead of a count.
- 33c corrects my round-3 figure to git's `492 insertions(+), 116 deletions(-)`.
- 33c states the J1 resolution the way 33b does: keep J1's contract sentence (J1's OpenAPI test reads it), J1's "THE DATABASE DOWN IS A 503" paragraph, and the wire's corrected sentences in place of J1's stale ones.

**Item 8, entry 33c** (it points back to 33, 33a and 33b, which are unedited). It carries:
- the two SAFE verdicts quoted with paths and line numbers;
- both corrections;
- the product change;
- the health legs before and after;
- the sixteen added assertions;
- every red;
- the green runs;
- the ceilings;
- the doors owed;
- the revert order.

**Assertion counts:**
- `test_twilio_wire`: 31 → 36 tests, 96 → 112 calls, none removed.
- `test_health_seam`: 88 → 88 calls. Only the loop's data moves.

**Runs at `d3ea9ba71`, each module once, `SPINE_TEST_WORKER=4979`, all OK:**
- twilio_wire 36, health_seam 32, sms_inbound 13, api 23
- send_worker 20, cascade_wire 11, delivery_receipt_matrix 16
- fictional_register 13, pii 18, suite_integrity 6
- sms_help 4, tenancy_guard 11, journey_3 1, journey_4 1
- migrations 10, schema_immutability 5, access_matrix 6, tenant_coherence 6, governed_handoff 91

At `ac76d2109`: `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check` is byte-equal, and the person-data scan over all 2179 added lines since `a2eed0dfb` finds 0 hits.

**Things to know:**
- **The guard's new 503 carries no reply.** When no claim can be taken, the texter gets no 911 line. J1's contract asks that a reply-bearing 503 reach the wire; this one carries none. That is for the integration to weigh.
- **J1 merge:** against `c4f105b96` there are still 5 conflict blocks (map 1, register 1, `app.py` 3), resolved as above.
- **Doors owed:** re-checks of round 4 by doors 5065 and 5066; the integration's witness of J1's real 503 through the guard; the founder's fork on ruling 254's premise; doctrine S2 against the end-to-end set, which no round has established.

**Revert, newest first:**
- Round 4 alone: `git -C <repo> revert --no-edit ac76d2109 d3ea9ba71 0999dd47f 07252d9ab 661bbbe5c 4953cfd48 4b370d8f8 5624206fd`
- The whole unit continues: `c942de956 77a4255d1 9244b0838 3ef541e7b acc0c7504 967cc1d0a 21fa5b648 409156ce1 f9b458706 344339864 611412197 18ecb89e9 8a9e82d95 f2d5021b5 2963f36c8 89066cf16 6c26b87c4 0d1f76585 e119a8e93 8865b5466 f96ea15d1 97013d074 7f1259982`

ac76d2109528a96a026fd82e9b5007ac8bd1230a
