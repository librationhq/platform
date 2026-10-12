*Saved verbatim by the orchestrating hand from worker 5065's round-2 SubagentHandback message (DOOR-WIRE-a round 2, the ordinary door over the Twilio wire's rounds 4 and 5, c942de956..ed2893051 on claude/wire-twilio-4979; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:36 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5065, round 2: ordinary door over rounds 4 and 5 of the Twilio wire, `c942de956..ed2893051` (report-only)

Round 4 and round 5 fix every item they were sent to fix, and every sabotage I drove went red. One new test is unreliable, though: the refused-claim test went red once on unchanged code, and that is the one blocking finding (B1). The product itself is correct.

I am door 5065 (worker id 5065). I built none of this unit and wrote nothing in W or H. No fetch, no push, no gate, no provider call. The clock (`date`, IST) read Mon Oct 12 05:51:38 at the start and 06:34:15 at the close. Python 3.14.3; CI pins 3.12, so this is **not the same oracle**.

## State, measured first and last
- **W at the start:**
  - HEAD `ed28930510b285965ee1024512ecf836f94740cf`, branch `claude/wire-twilio-4979`, porcelain 0 lines.
  - `packages/spine/statespec/__pycache__/` is gone; the maker removed it.
  - No container named 5065, no `/private/tmp/claude-501/5065`, `env | grep -c '^TWILIO_'` → 0.
- **W at the close:** same HEAD, porcelain 0, `find W -name '*.pyc' | wc -l` → **0** (nothing written into W this round).
- **H:** porcelain 5 lines (pre-existing), at `a2eed0dfb`.
- **Containers:** `docker ps -a … | grep -c 5065` → **0** after I removed my own `spine-intake-test-pg-5065` (exit 0).
- **The export:**
  - Built by `git -C W archive --format=tar -o …/ed28.tar ed2893051 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!.env' ':!**/.env'`, exit 0; tar exit 0.
  - 1,757 files, equal to the filtered `ls-tree`; no walled names.
  - After every sabotage I restored the file from the archive and checked it with `cmp` against `git show ed2893051:<path>`: exit 0 each time. At the end all 1,757 archive members compared byte-equal. The only extra files were 69 `.pyc` written by journey 4's worker subprocess (A6).
  - The export is deleted (`ls`: No such file or directory).
- **Process deviations, disclosed:**
  - I ran journey 4 from the export, not from W. Its worker subprocess gets a clean environment and writes `.pyc` files into whichever tree it runs from (A6).
  - The apply harness ran as `python3 -P -E -B -c "…"` instead of `-I`, so no bytecode was written.
- **What I read whole:** `M-WIRE-4979-round4-report.md`, `M-WIRE-4979-round5-report.md`, `DOOR-WIRE-c-r3-5066.md`, and entries 33c and 33d (`W/exchange/CHECKER_CHANGES.md` from line 796).

## The delta
- **Ten commits.** `git rev-list --count c942de956..ed2893051` → 10.
- **Per commit, all as the reports say:** +51/−4, +88/−36, +10/−3, +63, +55, +49/−34, +14/−10, +17, +84/−28, +12.
- **Totals, all as the reports say:**
  - round 4 `--shortstat c942de956..ac76d2109` → `7 files changed, 334 insertions(+), 74 deletions(-)`;
  - round 5 → `4 files changed, 96 insertions(+), 28 deletions(-)`;
  - whole unit → 2,247 insertions.
- **Register:** 33c and 33d are a pure tail append. The first 795 lines hash the same as the whole file at c942de956 (`54421af0…`).
- **Walled paths in the unit:** 0.

## Item 1: your A1 / 5066's A1, the lock timeout
- **Read.** `app.py:136-143`: only `AsyncConnection.connect` raising `OperationalError` runs the route unclaimed. Any `psycopg.Error` after that (`:160-162`) sets `taken = None`. The guard then answers the unrecorded reply and runs nothing (`sms.py:495-505`), and the connection is closed on every path.
- **D4b re-driven** through the real app and the real route, slowed at its first `_conn`, under `PGOPTIONS='-c lock_timeout=100'`. Result: `[(200, 'SMS_UNRECORDED_REPLY'), (200, 'route reply')]`. The route ran **once** (2 `_conn` calls, which is one run), reports 1, claim rows 1.
- **Control, without the timeout:** `[(200, 'route reply'), (409, None)]`. One backend was waiting on a lock mid-route.
- **5066's X6** (an error after connect runs the route unclaimed: `taken = True`) is red on both witnesses:
  - `[(200, 'taken'), (200, 'taken')] not found in (…)`;
  - the refused-claim witness: `'Your report was received. …' != 'If this is an emergency, call 911 or camp[145 chars]tes.'`.

## Item 2: your A2, the window
- **D4 re-driven** (the claim's connect raises, the route's connections work):
  - START → 200, claim rows 0, consent `[False]`;
  - STOP with the claim healthy → 200, `[True]`;
  - **the START replayed → 200, `[False]`.**
- **The words.** The docstring (`app.py:126-133`) and 33c now say exactly this: "never claimed, so every later replay of that captured request is processed again — and a replayed START after the member's own later STOP puts them back on". The words match the drive.
- **One ceiling is no longer named** (A2). A claim commit lost after the route's own commit (R2b: commit made to raise) gave 200, claim rows 0, reports 1. Replaying it gave 200 and **reports 2**.

## Item 3: your A3 and A4
- **D3 re-driven** (the route's database down): 500, claim rows 0, reports 0. Retry: 200, claim rows 1. Replay: 409, reports 1.
- **The release is now witnessed.** X1 (commit right after the INSERT) made `test_a_message_the_route_did_NOT_take_is_RELEASED_on_the_database` fail with `Lists differ: [500, 409] != [500, 200]`.
- **D5 re-driven** (a signed sid outside 0129's CHECK): **200** `application/xml`, the message equal to `SMS_UNRECORDED_REPLY`, reports 0, idle-in-transaction connections 0 before and 0 after.
  - The brief's "503" is round 4's answer; round 5 made it 200 TwiML.
  - The product closes the connection. The witness that checks it is unreliable (B1).

## Item 4: 5066's A4, A5 and A6, and your A8
- **The claim row.** `[(this campus, the exact form sid)]` = `[(True, True)]`.
  - X2 (stored under the registry's first campus, with the second campus sorting first): `Lists differ: [('00000000-0000-4000-8000-000000000000', …)] != [('00000000-0000-4000-8000-000000000001', …)]`.
  - X7 (the header count added to the key): the stored sid differs, red.
- **The `spine_app` leg.** The claim without its tenant context gave `AssertionError: None is not True`, red: it fails closed under forced RLS.
  - My own extra drive: **the whole signed path as `spine_app`** (`PGOPTIONS='-c role=spine_app'`, `current_user` = `spine_app`) gave 200 with the route's reply, the replay 409, rows `[(True, True)]`, reports 1.
- **The token-absent health leg.** X4 (`guarded` while the token is absent and the sid placed) gave `'guarded' != 'unconfigured'` on two legs ("the token absent, the rest placed" and "the token blank"). There are 10 legs.
- **Four states, each measured against a real signed post:**

| env placed | `wire_state` | signed post |
|---|---|---|
| nothing | unconfigured | 400 (open sandbox path) |
| token only | refusing | 403 |
| token, sid, from; URL unset | refusing | 403 |
| token and URL | guarded | 200 |
| everything but the token | unconfigured | 400 (open) |
| all four | twilio | 200 |

- **`refusing` is the right word.** It names what the webhook does, and the console can now tell "works" (`guarded`, `twilio`) from "refuses everything" (`refusing`). The residual is in A5.

## Item 5: round 5, the unclaimed answer
- **What the provider gets:** 200, `application/xml`, the message equal to the app's `SMS_UNRECORDED_REPLY`, nothing processed (D5: reports 0; R1: the route ran once).
- **Byte-equal to J1's words.** `constcmp.py` evaluates the constants from the AST without running anything: J1 at `c4f105b96` versus the tip gives `byte-equal True`, length 192/192, sha256-16 `bfc1a21e27d6eafb` on both, and the reply leads with J1's redirect.
- **R5a** (sent on a 503): red, `503 != 200 : <?xml …` and `[(200, 'taken'), (503, 'If this is an emergency…')]` not in the allowed set.
- **R5b** (the guard's own words): red, `'Please try again.' != 'If this is an emergency, call 911 or camp[145 chars]tes.'`, on both witnesses.
- **My judgement: the departure is right, and the hand was right to accept it.**
  - The in-repo reviewed contract (J1's `SMS_REPLY_CONTRACT`, door 4950 A6) says a provider drops a reply carried by a non-2xx. So a 503, with or without a body, gives no 911 line to a texter who may be in distress, and §5.1a says guidance never waits.
  - A provider retry would not help when the cause is deterministic. A refused row, such as the CHECK, would refuse again on every retry, with the texter never told anything.
  - The 200 asks for a resend in words already reviewed for J1's database-down path. In this tree that path also reaches the provider as 200 TwiML. The cost is one resend: a duplicate, never a silent loss.
  - Whether Twilio retries a 5xx at all is not established (Could not verify). A3 names the one case where the reply's sentence is not true.

## Item 6: your A5, A6 and A7
- **A5:** 33c carries git's figure, `16 files changed, 492 insertions(+), 116 deletions(-)`.
- **A6:** S5b now reds exactly 301 and 303 (`'twilio refused: HTTP 404, error 20404' != '… HTTP 301, error None'` and `… 303 …`, `FAILED (failures=2)`), one target per subtest.
- **A7:** 33c states the J1 resolution as 33b does, and explicitly drops J1's two stale sentences.
- **33d's J1 note.** `git -C W merge-tree a2eed0dfb ed2893051 c4f105b96` (legacy form, no objects written) gives 5 conflict blocks (app.py 3, map 1, register 1). The two `SMS_UNRECORDED_REPLY` definitions merge **without** a conflict marker (A4).
- **33c's quoted verdict lines match:** my `DOOR-WIRE-a-r3-5065.md` lines 151 and 204; 5066's lines 7, 184 and 227.
- **Assertion counts match 33c and 33d** (`asserts.py`):
  - `test_twilio_wire`: 31 → 36 tests, 96 → 112 calls, 16 added, none removed;
  - then 112 → 113, with 3 removed and 4 added, exactly as listed;
  - `test_health_seam`: 88 → 88.

## Item 7: modules, harness, map, scans
Each module ran as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5065 PYTHONPATH=W python3 -P -m unittest packages.spine.tests.<m>`, one per call, and resolved from W (`app.__file__` is W's). Journey 4 ran from the export (A6).

| module | result |
|---|---|
| test_twilio_wire | 36 in 28.653s, OK |
| test_health_seam | 32 in 20.867s, OK |
| test_sms_inbound | 13 in 20.415s, OK |
| test_api | 23 in 42.685s, OK |
| test_send_worker | 20 in 18.632s, OK |
| test_cascade_wire | 11 in 19.055s, OK |
| test_delivery_receipt_matrix | 16 in 37.361s, OK |
| test_fictional_register | 13 in 11.975s, OK |
| test_pii | 18 in 18.221s, OK |
| test_suite_integrity | 6 in 38.695s, OK |
| test_sms_help | 4 in 19.924s, OK |
| test_tenancy_guard | 11 in 19.959s, OK |
| test_journey_3_recipient_guided | 1 in 33.142s, OK |
| test_journey_4_maintainer_recovers (export) | 1 in 31.395s, OK |
| test_migrations | 10 in 0.489s, OK |
| test_schema_immutability | 5 in 22.985s, OK |
| test_access_matrix | 6 in 23.047s, OK |
| test_tenant_coherence | 6 in 22.854s, OK |
| test_governed_handoff | 91 in 721.713s, OK |

- **Apply harness** (`CONTAINER='spine-scratch-pg-5065'`, from the export): exit 0. `• applied 0129_an_inbound_message_is_taken_once.sql · sha reconciled 73b6a7012888…`, then `db-apply: GREEN`.
- **Map:** `PYTHONDONTWRITEBYTECODE=1 python3 -P W/tools/archmap.py --check` → byte-equal, exit 0, and 0 new `.pyc` in W.
- **Person-data:** `non_fictional_pii` over the added lines found 0 hits: 2,247 lines for the unit and 410 for rounds 4–5.
- **Credential shapes** over rounds 4–5's added lines: AC+32 hex 0, SK+32 hex 0, bare 32-hex 0, a whole magic number 0.
- **Close:** `env | grep -c '^TWILIO_'` → 0; containers 0; export deleted.

## BLOCKING

**B1. A witness this round adds goes red on correct product code, so the suite's green is not a function of the bytes.** `test_a_REFUSED_claim_FAILS_CLOSED_and_leaks_NO_connection` asserts `self._idle_in_transaction() == 0` immediately after the request.
- **Its first run failed.** My first, unmodified run of `test_twilio_wire` in the export failed with `Ran 36 tests in 34.395s` / `FAILED (failures=1)`, `AssertionError: 1 != 0 : the refused claim left its connection open` (test_twilio_wire.py:1219).
- **The product does not leak; the test races the database.** My `leakprobe.py` repeated that exact request 20 times:
  - immediate counts were `[0,0,0,0,0,0,0,0,0,1,0,0,1,0,0,0,0,1,0,0]`;
  - each `1` fell to 0 within 0.031, 0.028 and 0.026 s;
  - "never reached zero: 0".
  - The claim's connection is closed (`app.py:174`). The query races the database backend's exit after the close.
- **How often:** 1 red in 9 whole-module runs that reached the assertion, at load about 26–28, and 0 in 6 isolated runs at load 15–20.
- **Why it blocks:** the local gate runs on this machine under load (the R-2 gate ran at load 43). Landed, this witness would red the gate and CI on correct bytes now and then, on every later landing.
- **The cure is small and deterministic:** assert the claim connection's own `.closed`, or poll the count with a bounded deadline.
- The orchestrator dispatches the cure; I do not.

## Advisory

- **A1. Stale "503" texts after round 5.**
  - `app.py:115` "(503, below)", `:124` "the guard answers 503 so the message may come again", and the comment at `:158` "the guard answers 503 and runs nothing".
  - Since `58400e2e8` the guard answers 200 TwiML. Per 33d the provider does not retry a 200, so the message "comes again" only if the texter resends (THE_HANDOFF §3.15).
- **A2. A live ceiling is no longer named.**
  - The round-4 docstring names only the failed-connect window. A claim commit lost after the route's own commit still leaves a recorded, unclaimed, replayable message: R2b gave reports 1 → 2 on replay, with the log line "the replay claim did not settle".
  - 33c's "Both halves were wrong" overstates. Only the word "unrecorded" was wrong in that half.
- **A3. The unclaimed reply's "nothing was saved" is untrue when the cause is a lock wait behind a copy in flight.**
  - In R1 the second copy got `SMS_UNRECORDED_REPLY` while the first copy's report was saved.
  - This needs a lock or statement timeout, and nothing in the tree sets one. The cost is a resend that becomes a duplicate.
  - STOP and START sent while no claim can be taken get the generic text, not J1's per-act `SMS_STOP_UNRECORDED` / `SMS_START_UNRECORDED`. The generic text is accurate ("send it again"); the guard does not parse keywords, by design.
- **A4. The merge duplicates the constant silently.**
  - In the J1 merge, `SMS_UNRECORDED_REPLY` merges without a conflict marker, so the merged `app.py` defines it twice (J1's, then the wire's). They are byte-equal and the later one wins.
  - Only 33d's note catches it. If the duplicate is not dropped, the wire's comment ("this branch's redirect still ends 'Your report was still received.'") becomes false.
- **A5. Health residuals, small.**
  - Only presence is read: a URL that is placed but not the one Twilio signs reads `guarded` or `twilio` while every signed request is refused. The comment discloses this.
  - No leg covers a whitespace-only URL.
- **A6. Journey 4 writes bytecode into whatever tree it runs from.**
  - Its worker subprocess (`test_journey_4_maintainer_recovers.py:208-212`) runs with only `PATH`, `SPINE_DATABASE_URL` and `SPINE_TENANT_ID` and `cwd=REPO`. It wrote 69 `.pyc` files into my export.
  - Briefs that run it from a worktree write into that worktree. This predates the unit.
- **A7. Still open:** the founder's fork on ruling 254's premise; the composed tree's witness of J1's real 503 and of this unclaimed answer through the guard; doctrine S2 against E\*, not established in any round, including mine.

## Could not verify
- **Twilio's real behaviour:** whether it retries a 5xx, or a 200 (I reasoned only from J1's in-repo contract); its signatures; its sids. No provider call or fetch.
- **The composed J1 + wire tree:** not built or run. My merge findings come from `merge-tree` and reading.
- **The B1 flake rate on CI's runners:** not measured. My rates come from this machine.
- **Whether a deployment will set `lock_timeout` or `statement_timeout`** (A3's reach).
- **Doctrine S2:** no end-to-end module was run under any sabotage.
- **The activation sheet:** walled, never opened.
- **The interpreter:** 3.14 here, 3.12 in CI. Not the same oracle.
- **Door 5066's round-4 findings:** not read; it is re-reading in parallel.

REFUSED
