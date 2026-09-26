# DOOR 4612: every email carries a working opt-out link, and using it withholds routine email and nothing else (ruling 116; row G-J1-b2; maker 4599)

I am door 4612 (Opus 5.5, xhigh). I built none of this unit. I spawned no agents, made nothing and landed nothing. I did not touch `main`, the branch or the maker's worktree. Every wire was fake and every datum fictional (`example.edu`, `+1555015x`). I worked in a throwaway detached worktree, `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4612`, at the tip. I ran my one container, `spine-intake-test-pg-4612`, under `SPINE_TEST_WORKER=4612`. I removed both at the end: `docker rm -f -v` gave exit 0, and a later count of that name in `docker ps -a` was `0`. `git worktree remove` gave exit 0, and the path is gone. My captures are in `<the session scratchpad>/4612/`. That directory holds `red-main-bytes.txt`, `green-tip-5.txt`, `one-process-10.txt` and `.meta`, `drive.txt`, `drive2.txt`, `sabotage-summary.txt` and `sigma-*.txt`, `check-landing.txt`, `archmap.txt`, and the three scripts `door_drive_4612.py`, `door_drive2_4612.py` and `sabotage_4612.py`.

## 1 · The tip and the bytes
- **Tip:** `origin/claude/first-email-optout-4599` = `3d0166a01cc522292e6b4ba5dcaff1164851c3cc`. I read it at the start (01:19 UTC) and again after cleanup (01:38 UTC), and it was unchanged. It is one commit on `df55890c` (`git rev-list --count df55890c..HEAD` = `1`).
- **numstat** (`git diff --numstat df55890c HEAD`), with `wc -l` and the first 16 hex of sha256 at the tip. All seven rows equal the maker's §1:

| file | +/− | lines | sha256 |
|---|---|---|---|
| `packages/spine/notify/send.py` | +123 −0 | 1753 | `047c0d4907cc7bc5` |
| `packages/spine/api/app.py` | +93 −2 | 1494 | `a3efd70243541c68` |
| `packages/spine/notify/compose.py` | +9 −2 | 884 | `6e56ba0d63ae6236` |
| `packages/spine/tests/test_notice_page.py` | +282 −1 | 1121 | `bb31721fa67a0dae` |
| `packages/spine/tests/test_journey_1_member_reports.py` | +13 −10 | 684 | `e4823d0a79ad6074` |
| `packages/spine/tests/test_journey_3_recipient_guided.py` | +26 −4 | 548 | `9eca808b95a78756` |
| `ARCHITECTURE_MAP.md` | +9 −2 | 1429 | `c97910932fa82abd` |

- **Main has moved.** `origin/main` is now `ce2ecb52`, one records commit past the base ("records: part 10 v3"). That commit touches only `exchange/`, `evidence/` and `session/` records, and it shares no path with the unit's seven files (`git diff --stat df55890c origin/main`).

## 2 · The token (item 1)
I read the code line by line (`send.py:1303-1352` at the tip) and then drove it (`drive.txt` D1, D2 and D9; `drive2.txt` E1).

**What it binds.** The token is `base64url(tenant uuid ‖ email delivery_id ‖ HMAC-SHA256(key, b"libration.email-stop\x00" ‖ those 32 bytes))`, unpadded. D1 measured `(86, 64)`: 86 characters, 64 decoded bytes. Bytes 0–16 equal the tenant and bytes 16–32 equal her email row: `(True, True)`.

**What it never carries.** The link holds no `@`, no member ref and no address: `(False, False, False)`. The address is looked up from the row on the server (`stop_email_by_link`).

**The checks, in order, before any connection opens.**
- `len(token) != 86`;
- strict base64 decoding (`validate=True`; `ValueError` is caught, which covers non-ASCII input);
- `hmac.compare_digest(mac, _stop_mac(ids))`, a constant-time compare;
- the token's tenant compared with `SPINE_TENANT_ID`.

`app.py::_email_stop` calls `read_email_stop_token` before `_conn()`. The row lookup then also requires `tenant_id`, `channel = 'email'` and `endpoint IS NOT NULL`.

**The link is outside the signed bytes.** D1 drove this:
- the email body equals `rendered_body + "\n" + base/n/<page_token> + EMAIL_STOP_LINES(link)` exactly: `True`;
- the subject equals the signed words: `True`;
- no SMS body carries a stop link: `True`;
- the two residents' links differ: `True`.

**Can a reader of one email forge a link for another address? No.** D2 drove eleven forgeries. Every one read `None` at the reader and answered `404` on both GET and POST:
- a flipped tenant byte, row byte or MAC byte;
- her tenant with B's row and her MAC (a splice);
- B's ids with her MAC;
- her ids with B's MAC;
- another tenant under the same key;
- the token cut to 85 characters, or padded to 88;
- a non-ASCII character at 86 characters;
- a `=` mid-token.

Every table was counted before and after all eleven, and nothing changed (`rows changed by all forgeries: {}`). A token under another key reads `None` (D9: the "after rotation" leg). The only road to another address's link is the deploy's key.

## 3 · The acts driven (item 2)
All of these ran on the fake wires. In D3, D4, D6 and D7 I counted the rows of every `spine.*` table, plus `max(updated_at)` of the delivery rows, before and after each act. D5 checks the send outcomes.

**The GET writes nothing (D3).** Five GETs gave `[200, 200, 200, 200, 200]` and a HEAD gave `405`. The rows changed were `{}`. The WAL LSN moved from `0/1C642F0` to `0/1C64328`. I dumped that span with `pg_waldump` in my own container. It holds one record: `rmgr: Standby … tx: 0 … desc: RUNNING_XACTS`. That is the server's own background snapshot, with no transaction id, so no transaction wrote. The GET headers were `no-referrer`, `nosniff` and `no-store`.

**The POST (D4)** answered `200`. The only table that changed was `{'channel_suppressions': (0, 1)}`. The new rows equal `{('email', <her address>, True, 'email_link:<her row>')}`: `True`. The page prints no address, row id or tenant: `(False, False, False)`.

**The gate (D5)**, after her stop. Each run was minted by `run_send` and then released by `release_deferred`:

| notice | texts | emails that reached anyone | her email row |
|---|---|---|---|
| routine | both phones | the other resident only | `('endpoint_suppressed', 'opted_out')` |
| elevated | both phones | the other resident only | `('endpoint_suppressed', 'opted_out')` |
| routine + safety_adjacent | both phones | both | `('dispatched', None)` |
| urgent | both phones | both | `('dispatched', None)` |
| critical | both phones | both | `('dispatched', None)` |

This is `_consent_why`'s law, unchanged by the unit (`send.py:374-396`): the Q-38 band passes, and routine and elevated email is withheld. I read R1's `harm_correction` veto and did not drive it.

**A used link, and a forged one (D6).**
- The used link's GET and POST, and a forged POST, each answered `404`, all with one identical body.
- The rows changed were `{}`.
- A second spelling of a genuine token (E1) is the same authority, used once. Its POST answered `200`, and the genuine token then answered `(404, 404)`.

**An address already stopped by an ESP complaint (D7).** The address's link answered `(404, 404)`, and the rows changed were `{}`.

**Two racing POSTs of one link (D8, run at the SQL level through the route's own function).** The results were `winner_returned: True`, `loser_blocked_before_commit: True`, `loser_raised: UniqueViolation` and `rows_for_that_address: 1`. At the route, the loser's exception is uncaught, and E2 answers `(500, 'Internal Server Error')`. This is the maker's disclosed ceiling.

**The key (D9).**
- With the key unset, a token signed in another process reads `None` here.
- With the key set, the same key reads `True`, and after a rotation the token reads `None`.
- Both are the maker's disclosed `ponytail:` ceiling.

`infra/secrets.tf:61-72` hands `SPINE_SESSION_SECRET` to both runtimes. I read this and did not measure it.

## 4 · The words a member reads (item 3)
The words below are as served (D10 prints the pages whole):
- **Email:** "To stop routine campus notices by email, open this link: {link}" / "Emergency alerts may still be sent. Text messages are not affected."
- **GET page:** "This stops routine campus notices by email to the address this link was sent to. Emergency alerts may still be sent to it. Text messages are not affected." / "Opening this page changed nothing. Only the button below stops the email." / [Stop routine email] / "If this is an emergency, call 911."
- **POST page:** "Routine email to this address is stopped. Emergency alerts may still be sent to it." / "Text messages are not affected: to stop routine texts, reply STOP to a campus text." / "Nothing here can turn routine email back on yet." / 911.
- **Refusal:** `{"detail":"This link stops nothing: it is not one this campus sent, it was already used, or email to this address is already stopped."}`

Every clause holds against the bytes in a configured deploy:
- "routine … stopped" holds by D4 and D5.
- "Emergency alerts may still be sent" holds by D5's urgent, critical and safety-adjacent rows.
- "Text messages are not affected" holds by D5, where both phones got every notice, and by D4, which wrote one email row only.
- "the address this link was sent to" holds because the suppression is on the row's own endpoint.
- "Opening this page changed nothing" holds by D3.
- "reply STOP to a campus text" holds because `/webhooks/sms/inbound` writes the SMS suppression (`app.py:880`).
- "Nothing here can turn routine email back on yet" holds because the only production writers of `channel_suppressions` are the SMS STOP/START, the ESP complaint (`suppressed=True`) and this link. No email START exists.
- No page prints the address or the person. D4 and witness (a) cover this.

No clause promises beyond the bytes, with two exceptions that A1 and A2 name: the refusal sentence under the key ceilings, and the reach of the word "routine".

## 5 · Red first (item 4)
**Main's product bytes under the tip's tests** (`git checkout df55890c --` the three product files, then restored and sha-checked). The command was `SPINE_TEST_WORKER=4612 python3 -m unittest packages.spine.tests.test_notice_page.EmailStopLink packages.spine.tests.test_journey_1_member_reports packages.spine.tests.test_journey_3_recipient_guided`. It gave `Ran 5 tests in 50.133s` / `FAILED (failures=5)`, exit 1. The five FAILED lines:
- `FAIL: test_a_FIRST_EMAIL_carries_a_WORKING_link_and_so_does_the_NEXT (packages.spine.tests.test_notice_page.EmailStopLink.test_a_FIRST_EMAIL_carries_a_WORKING_link_and_so_does_the_NEXT)`, with `AssertionError: unexpectedly None : the email carries no opt-out link — ruling 116: it arrives with the email`
- `FAIL: test_a_FORGED_or_USED_link_is_REFUSED_flat_and_WRITES_NOTHING (…EmailStopLink…)`, with the same assertion
- `FAIL: test_the_link_withholds_ROUTINE_EMAIL_to_that_address_and_NOTHING_ELSE (…EmailStopLink…)`, with the same assertion
- `FAIL: test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG (packages.spine.tests.test_journey_1_member_reports.JourneyOne…)`, with `Items in the second set but not the first: 'POST /stop-email/{token}' 'GET /stop-email/{token}'`
- `FAIL: test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them (…RecipientGuided…)`, with `AssertionError: 404 != 200 : 116: her first email carries no opt-out link that opens`

**Green at the tip** (same command): `Ran 5 tests in 61.944s` / `OK`, exit 0.

**My own sabotages.** Each was one hunk in `send.py`, applied in my worktree and restored. Each restore was byte-equal to `HEAD:` (`restored: True 047c0d4907cc7bc5`), and `git status --porcelain` counted `0` after all five.

| σ | hunk | target | result |
|---|---|---|---|
| sA: the gate ignores the email suppression | `(ch, endpoint) in suppressed_endpoints` → `… and ch != "email"` | EmailStopLink | `Ran 3 tests in 16.532s` / `FAILED (failures=1)`: (b) `Tuples differ: ('queued', 'staggered 15 min …') != ('endpoint_suppressed', 'opted_out')` |
| sB: the token check skips the MAC | `not hmac.compare_digest(…)` → `False` | EmailStopLink | `Ran 3 tests in 16.681s` / `FAILED (failures=3)`: (c) `200 != 404 : a flipped byte` on GET and on POST, and "Items in the first set but not the second" (it wrote) |
| sC: the stop line goes on SMS too | `if channel == "email":` → `if True:` | `test_send_worker.SendWorker.test_the_WIRE_carries_the_SIGNED_body_plus_each_PERSONAL_link` | `Ran 1 test in 15.932s` / `FAILED (failures=1)` (the SMS byte pin) |
| sD: no domain separation | `_STOP_DOMAIN = b""` | EmailStopLink | `Ran 3 tests in 16.410s` / `OK`, which **survives** (A5) |
| sE: the used-check by source dropped | `source = %s OR` → `source = %s AND false OR` | EmailStopLink | `Ran 3 tests in 17.105s` / `OK`, which **survives** (A5) |

S2 (E\* run on each σ) was not measured.

## 6 · The runs (item 5)
**One process.** The command was `SPINE_TEST_WORKER=4612 python3 -m unittest` over the modules `test_notice_page`, `test_journey_3_recipient_guided`, `test_journey_1_member_reports`, `test_api`, `test_notify_compose`, `test_send_worker`, `test_tenancy_guard`, `test_console_route_guard`, `test_suite_integrity` and `test_archmap`, each as `packages.spine.tests.<module>`.
- The result was `Ran 127 tests in 216.811s` / `OK`, `unittest-exit=0`.
- By `date -u` it started at 01:27:28 UTC and ended at 01:31:05 UTC.
- `grep -c '^ERROR:\|^FAIL:'` = `0`, and no `skipped`.
- The one logged traceback (`ReadOnlySqlTransaction: standby`) is `test_notice_page.py:354`'s deliberate page-survives-a-failed-fetch witness.

## 7 · The walls and the checks (item 6)
- **check_landing.** `python3 evals/check_landing.py --base df55890c --head HEAD` exited `0`, with every line equal to the maker's §5:
  - `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `append-only: ✓ 2 path(s) checked`
  - `trailers: ✓ 1 commit(s)`
  - `digests: ✓ 0 claim(s) added`
  - `person-data: ✓ clean over 555 added line(s) in 7 file(s)`
  - `check_landing: ✓ all five checks clean`
- **archmap.** `python3 tools/archmap.py --check` exited `0`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. The map's deltas are consistent with the diff: symbols 393 → 398 (the five new public defs) and routes 50 → 52 (`api/app.py::app` 9 → 11).
- **The tree.** `git status --porcelain` counted `0` after every run and after every sabotage restore.
- **No migration.** `git diff --name-only df55890c HEAD -- db` counted `0`. The unit's SQL touches only 0081's columns (`tenant_id, channel, endpoint, suppressed, source, superseded_at`). 0087 and 0090 name the table in comments only.
- **Person-data.** The fixtures are `stop-*@example.edu` and `+15550150`/`+15550151`. My drives printed only those fictional values. The two keys my drives set were fictional strings, and I never printed them.
- **The routes in the census.** Journey 1's `SESSIONLESS` pin names both new routes: red on main's bytes, green at the tip. `test_console_route_guard` sees only `/api/console` prefixes, as the maker says. The SPA catch-all is mounted after them (`app.py:1485`), so it cannot shadow them. I judged both routes myself in §2–§3.
- **The walls, my side.** Every repository search carried the walled exclusions, or read one named unwalled file. No walled path was opened or printed.

## 8 · The ledger delta (item 7)
- **The four witnesses exist by full dotted name, and all ran green here:**
  - `packages.spine.tests.test_notice_page.EmailStopLink.test_a_FIRST_EMAIL_carries_a_WORKING_link_and_so_does_the_NEXT`
  - `…EmailStopLink.test_the_link_withholds_ROUTINE_EMAIL_to_that_address_and_NOTHING_ELSE`
  - `…EmailStopLink.test_a_FORGED_or_USED_link_is_REFUSED_flat_and_WRITES_NOTHING`
  - `packages.spine.tests.test_journey_3_recipient_guided.RecipientGuided.test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them`

  The proposed mechanism names importable symbols and served routes. RED → AMBER is right.
- **"Why not GREEN", by rules 13 and 14 as written** (`test_capability_ledger.py:51-55`, `274-282`):
  - Rule 13 refuses a GREEN today, because no tracked door report shows the witness modules green. It stops refusing once this report is tracked as evidence.
  - Rule 14 does **not** refuse. Journey 3 is not a `HEDGED` key, and neither is any `EmailStopLink` test.
  - The header's prose rule ("not GREEN when **every** witness it names drives that path") does not apply, because the three `EmailStopLink` witnesses never run the verifier.
  - The vocabulary's first GREEN condition, "at least one witness is E\* or carve-out and not HEDGED", is already met by journey 3 (E\* by doctrine §8.9).
  - So by the letter, only rule 13 stands, and only until this report lands. The AMBER rests on the door's reading, the test's ceiling (a)/(g): the owed act is "using it withholds email and nothing else", and it is witnessed only by the isolated (b). Journey 3 opens the link and never POSTs it.
  - Door 4610's A2 had the same shape: the maker's verifier-path clause is true as description (journey 3's docstring, lines 97-98) and is not a ground by the letter. A4 says what to write.
- **The ceilings are true:**
  - SC-standing is RED with mechanism `—` (ledger line 310).
  - `List-Unsubscribe` appears only in `app.py:1281`'s docstring, and wire gate 2c is the SES identity (`WIRE_GATE_CHECKLIST.md:128`).
  - There is no email START writer.
  - The key and the race ceilings were driven (D8, D9, E2).

  The proposed row carries the first three and not the last two (A1).

## 9 · The maker's figures against my captures (item 8)
These agree with my captures:
- the numstat, lines and sha, all seven rows (§1);
- the red run: five failures with the same five FAIL names and assertion texts (mine at 50.133s; theirs at 51.919s);
- the green run, `OK` (mine at 61.944s; theirs at 65.687s);
- the check_landing lines, identical;
- the archmap line;
- their σ s2 (`failures=3`), which equals my sB;
- "86 characters";
- "four things before any database connection";
- "seven forgeries" (the test's `forged` dict);
- the race → 500 and the rotation voiding links.

Their one-process run is not the same population as mine. Theirs was 11 modules, `Ran 140 tests in 221.436s`. Mine is the brief's 10, `Ran 127`, without `test_fictional_register`. That file has 13 `def test_` lines (grep count, not the loader's). I did not re-run their σ table beyond s2's analogue.

## BLOCKING
**None.**

## Advisory
- **A1. The refusal sentence is false exactly when the key ceiling bites, and the proposed ledger row does not carry the key or race ceilings.**
  - With `SPINE_SESSION_SECRET` unset in either runtime, or after a rotation, a genuine link the campus sent is refused with "it is not one this campus sent, it was already used, or email to this address is already stopped". D9 drove this, and none of the three clauses is then true. The member is also left with no working stop until the next email.
  - A double-submitted POST shows the member `500 Internal Server Error` while the stop stands (D8, E2).
  - Both are disclosed as `ponytail:` in code and in the maker's §7.8. The ledger row's "Not built" names only the standing surface, the email START and `List-Unsubscribe`. Add the two, so a reader of the row sees them.
- **A2. "Routine" in the member's words covers more, and less, than routine, and the words are an unseated hand's draft (THE_HANDOFF §2.2).**
  - The bytes also withhold `elevated` email (D5) and a `harm_correction` apology (R1; read, not driven).
  - A routine-urgency `safety_adjacent` notice still reaches the address (D5).
  - This is the same mapping `SMS_STOP_REPLY` already uses ("opted out of routine texts … Emergency alerts may still be sent"), so it is consistent with the precedent. It is still the founder's to seat knowingly. The maker disclosed the seating question (§7.10). §2.2 says a new member-facing sentence is his, so the orchestrator should put the four texts before him or record the hand's call.
  - Two smaller points. "Only the button below stops the email" reads as page-local, although an ESP complaint also stops email. And a member who re-opens a used link sees the refusal as raw JSON, which is the notice page's own 404 shape (`app.py:978`).
- **A3. D-086 (2): the email now carries member-facing lines outside the signed words.** `LINK_RULE` names the line by reference ("ruling 116's opt-out line and its own link"), not by its words. For any approval sealed before this commit, the stored `link_rule` does not mention the line at all, yet its emails carry it. `compose.py`'s own comment says so. Per-person links are outside the signed bytes by F-A45-7 fork (a). Whether fixed opt-out prose may ride there too is the founder's reading of D-086 (2). The code comment in `_drive_queued` ("the machine authoring member-facing prose, the one thing this architecture refuses") sits beside it.
- **A4. The ledger delta's words.**
  - Rest the AMBER on the one ground the letter supports: the act (the POST withholds email and nothing else) is witnessed only by the isolated (b), and the E\* witness only opens the link. Keep the OpenSSL clause as description, not as the reason (§8).
  - The maker's first GREEN path ("a dated append admitting the refusal witness to the carve-out") would not witness the act. (c) witnesses the refusal, and journey 3 already meets the E\*/carve-out condition. The GREEN path is an E\* leg that POSTs the link and shows the next routine email withheld.
  - Two further edits for the landing. J-3's row cites `send.py:952-958` for the appended page link; at the tip those lines are the `_consent_why` call, and the comment is at 957-963 (§3.15). And `SUPERSEDED_ONTO_RED`'s `G-J1-b` pin becomes unnecessary once G-J1-b2 leaves RED, because rule 19 passes without it. Leaving it is harmless; shrinking it is a door-read edit.
  - Regenerate the counts (RED −1, AMBER +1) with the module's own command.
- **A5. Two properties the code claims have no witness (sabotages survive).**
  - sD, domain separation removed, left EmailStopLink `OK`. No exploit follows today: session MACs sign server-built ASCII base64, never 32 raw id bytes.
  - sE, the used-by-source check dropped, left it `OK`. A used link stays refused through the "already stopped" branch while no email START exists. The docstring's "refused for good — even after a later START" is therefore unwitnessed until a START exists.
  - Name both, or give each a witness when the START or a second key use lands.
- **A6. A token has 16 spellings.** The last character's 4 unused bits are not checked by `b64decode`: D2 counted `15` other last characters reading as the same row. E1 shows every spelling is the same authority, used once. This is harmless while nothing keys on the token string. Name it if anything ever does, for example a log dedupe or a rate limit.
- **A7. The stop keys on the address's exact bytes, and no email endpoint is case-normalized anywhere** (`git grep` for `lower()`/`casefold`/`citext` in `packages` and `db` found none). A roster sync that re-cases an address would escape the stop at the mint. I read this and did not drive it. It is a property of 0081's one store, shared by the ESP complaint, and not introduced here. Shared addresses are stopped together (disclosed in the maker's §7.9).
- **A8. A narrow residual oracle.** A holder of a fresh, unused link (for example a forwardee) can tell from 404 versus 200 on the GET whether the recipient's address is already stopped. "One refusal for every cause" hides the cause only from someone who cannot rule out forged or used.
- **A9. Journey 1's docstring says the email-stop GET, "asked with her ids above, is refused flat".** That is true of the bytes: a 36-character id fails the length check and gets a 404. The loop asserts only that no words, ids or contact appear, not the 404. The maker's §5 repeats it. It could be asserted, or worded as "asked".
- **A10. My own procedural slips, disclosed.**
  - I ran one read-only listing as `cd <scratchpad>/doors && ls | grep`.
  - My test, check and drive runs used a guarded subshell `(cd "$W" || exit 97; pwd; …)` with `pwd` printed, because the modules need that working directory. Every git command used `git -C`.
  - One zsh `$R:exchange` expansion failed (the `:e` modifier), was harmless, and was re-run as `${R}:exchange`.

## Could not verify
- S2 for any σ: E\* was not run on sA, sB or sC. S1 only.
- Two processes signing and verifying with a real deploy key. Every run was one process. `infra/secrets.tf` giving the key to both runtimes is read, not measured.
- CI's Python 3.12: every run here was the local `python3` (3.14, per THE_HANDOFF §3.13), and CI was not run.
- R1's `harm_correction` withheld through the email stop: read in `_consent_why:374-396`, not driven.
- An RFC 8058 one-click POST carrying a form body: read (the route declares no body), not driven.
- `resume_send` carrying the link: it is the same `_drive_queued` (`send.py:1097`); I drove `run_send` and `release_deferred` only.
- Real mail scanners' fetch behaviour: read from `app.py`'s docstrings, not measured. My drive covered GET (writes nothing) and HEAD (405).
- Whether the rest of the oracle stays green over the changed email body (`test_cascade_wire`, `test_confession`, `test_living_loop` and others): not run, as the brief's list did not name them.
- Whether a seated version of these words exists under `sheets/`: that wall was not opened.

## Cost
- **Tokens:** about 255,000, read from the harness's remaining-token counter (15,000,000 at the start; 14,745,462 at my last reading before writing). That is a counter reading, not a measurement of this unit alone.
- **Tool uses:** about 65, counted by hand (±5).
- **Wall time:** 01:19:34 UTC (the first `date -u`) to 01:40:32 UTC (the `date -u` right after the report was first written). The one-process run took 3m37s, the red and green runs 50s and 62s, the five sabotages about 16–17s of test time each, and the two drives about 20s each.
- **Not delegated:** nothing. I spawned no agents.

SAFE

## Confirmation at 7c65b4ad (2026-09-26 02:01 UTC)

The coordinator asked door 4612 to confirm the maker's second commit. This section is appended, and the report above stays unedited. I worked in a new throwaway detached worktree, `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4612-c`, at `7c65b4ad134c20d4509b1ede21654669ad7a4fae`, with container `spine-intake-test-pg-4612` (`SPINE_TEST_WORKER=4612`). I removed both at the end: `docker rm -f -v` gave exit 0 and a later count of `0`; `git worktree remove` gave exit 0 and the path is gone. The branch tip, re-read after cleanup, is still `7c65b4ad`. My captures are in `<the session scratchpad>/4612/confirm-7c65b4ad/`. I spawned no agents.

**The diff.** It is two commits on `df55890c`: `7c65b4ad` on top of `3d0166a0`. `git diff --numstat 3d0166a0 7c65b4ad` lists three files: `packages/spine/api/app.py` +26/−14, `packages/spine/notify/send.py` +16/−11 and `packages/spine/tests/test_notice_page.py` +98/−2. That is exactly the coordinator's list.
- **`app.py`.** The refusal gains the key clause. `_email_stop` wraps its connection in `try … except psycopg.errors.UniqueViolation: raise HTTPException(404, EMAIL_STOP_REFUSED) from None`.
- **`send.py`.** The change is comment and docstring only. Its AST with docstrings blanked is identical at the two commits (`True`). The domain-separation code is unchanged, and its witness is in the test file.
- **`test_notice_page.py`.** It adds two tests: `test_two_RACING_POSTs_of_one_link_one_STOPS_the_other_REFUSED_flat` (the interleaving forced by a third writer's uncommitted row) and `test_a_SESSION_signature_never_reads_as_a_STOP_link` (with a control). It also adds one assertion that the refusal carries "a different key".

**The race, driven by my own interleaving (`drive.txt` C1).** My interleaving differs from the maker's third writer. POST 1's insert was held before its commit. POST 2 was then started, and it waited at the one-live index (`True`, one ungranted `transactionid` lock). POST 1 was then released. The results:
- the status codes were `(200, 404)`;
- the loser's body is the flat refusal (`True`);
- the suppression rows for that address went from `(0, 1)`, and the one row is `('email', <her address>, True, 'email_link:<her row>')`;
- the winner's stop stands. The next routine notice minted her email row `('endpoint_suppressed', 'opted_out')`, and both phones got their texts.

My earlier E2 answered `500`. It now answers the flat `404`.

**The refusal's clauses, key unset (my D9, now `drive.txt` C2).** A genuine link signed in another process with the key unset answers `(404, 404)` with the body:
`{"detail":"This link stops nothing: it is not one this campus sent, it was already used, email to this address is already stopped, or this campus now checks links with a different key than the one that signed it."}`
- The facts measured for that link: it is this campus's email row (`True`), it was not used (`False`), the address was not stopped (`False`), and the key differs (`True`). So the new last clause is the true one. Before this commit, none of the clauses was true.
- A rotated key gives `404` with the same flat body (`True`).
- An address already stopped by an ESP complaint answers `(404, 404)`, and the rows stayed `2 → 2` (C3).

**The sabotages, each one hunk, restored and sha-checked** (`restored: True c75f048801fc910b`, equal to `git show HEAD:packages/spine/notify/send.py`; `git status --porcelain` counted `0` after):

| σ | result at 7c65b4ad |
|---|---|
| sD (`_STOP_DOMAIN = b""`) | **now red**: `Ran 5 tests in 16.277s` / `FAILED (failures=1)`: `FAIL: test_a_SESSION_signature_never_reads_as_a_STOP_link`, with `AssertionError: '31313131-3131-3131-3131-313131313131' is not None : an operator-session signature reads as an email stop link` |
| sE (`source = %s` leg dropped) | `Ran 5 tests in 16.284s` / `OK`: survives, **as the maker now states it**. The docstring reads "that leg is UNWITNESSED (door 4612's A5, its sE: dropping it leaves every witness green); its witness lands with the START." |
| sF, my own (the "already stopped" leg dropped: `suppressed))` → `suppressed AND false))`) | `Ran 5 tests in 16.368s` / `OK`: **survives** (A11) |

**The runs, one process** (the brief's item 5 modules, as in §6). The result was `Ran 129 tests in 213.492s` / `OK`, `unittest-exit=0`, from 01:56:54 to 02:00:28 UTC. `grep -c '^ERROR:\|^FAIL:'` = `0` and `skipped` = `0`. There was one logged traceback, the same deliberate `ReadOnlySqlTransaction: standby` witness. The count of 129 is 127 plus the two new EmailStopLink tests.

**check_landing** (`--base df55890c --head HEAD`) exited `0`, with `2 commit(s)  7 path(s)`:
- `sealed set: ✓`;
- `append-only: ✓`;
- `trailers: ✓ 2 commit(s)` (both declare `unattended · rulings 89 99 110`);
- `digests: ✓`;
- `person-data: ✓ clean over 668 added line(s) in 7 file(s)`;
- `check_landing: ✓ all five checks clean`.

**archmap.** `python3 tools/archmap.py --check` exited `0`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.

### Blocking at 7c65b4ad
**None.** A1's race and key-clause halves and A5's sD are cured and witnessed. sE is now stated as unwitnessed, which is true.

### Advisory at 7c65b4ad
- **A11. The new docstring's "That branch is what refuses a used link today, and it is witnessed" is not true of the branch alone** (`send.py::stop_email_by_link`, the USED ONCE paragraph).
  - Under my sF, dropping only the "already stopped" leg leaves all five EmailStopLink tests green. A used link is refused by either leg today, so what the witnesses bite is the removal of both legs (the maker's s3), not of this branch.
  - The branch's own case, a link whose address was stopped by another source (an ESP complaint, or another email's link), is refused only by it. I drove that case in D7 and C3, and no test does.
  - The sentence could read "a used link is refused by either leg today; the pair is witnessed, and neither leg alone is". Alternatively, a witness could POST a link whose address an ESP complaint already stopped.
- **A12. My earlier A1's ledger point carries over in part.** The race is now cured. The key ceiling remains a ceiling: a member holding a genuine link after a rotation still has no working stop until the next email. The G-J1-b2 row's "Not built" still does not name it.

### Could not verify at 7c65b4ad
- S2 (E\* on sD or sF). Journey 3 and journey 1 were in the one-process run on the unsabotaged tree only.
- The maker's own race witness under load or on CI. I ran it once, green, inside the one-process run. Its forcing waits on `pg_locks` counting exactly `2`, which I read and did not stress.
- Everything in the report's first "Could not verify" still stands.

### Cost of this confirmation
- **Tokens:** about 17,000 on the counter (14,745,462 → about 14,727,861 at the last reading before this append).
- **Tool uses:** about 15.
- **Wall time:** 01:53:56 UTC to the label above.

SAFE
