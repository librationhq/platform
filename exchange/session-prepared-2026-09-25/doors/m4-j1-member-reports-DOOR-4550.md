# DOOR REPORT — M-4, journey rehearsal 1 of 5: Member, reporting a problem (door 4550; the maker was 4544)

Door: Opus 5.5 (xhigh), worker 4550. I made nothing in this unit, spawned no agents, and wrote nothing in any checkout; my only writes were the throwaway worktree (removed at the end), my scratch files under `<scratchpad>/4550/`, and this report. I read `exchange/THE_HANDOFF.md` §2, §3, §5, §8 (with §8.8's index) and `exchange/TESTING_DOCTRINE.md` whole, at `origin/main` `8ca02dcf`, before any command chain. `<scratchpad>` = `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad`.

## The tip and the bytes

- **Pinned** at `2026-09-25T07:30:11Z` (`date -u`): `git fetch origin claude/m4-j1-member-reports-4544 main`, then `rev-parse` → branch `124e2d977e8b9afb8d1091456f8853e58ebd1ed0`, `origin/main` `8ca02dcf68a0a7fdb2d042ea5f2190495794faa2`.
- **Worktree:** `git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree add --detach <scratchpad>/4550/wt 124e2d97…` → `HEAD is now at 124e2d97 test: essential journey 1 — …`, exit 0.
- **One commit on `9cda4210`:** `git log --oneline 9cda4210..124e2d97` prints one line (`124e2d97`); `rev-parse HEAD^` = `9cda4210a37651d7d04307e6afe46e7abb8083de`; `merge-base --is-ancestor 9cda4210 origin/main` → 0.
- **Only the module and the map:** `git diff --stat 9cda4210 124e2d977e8b9afb8d1091456f8853e58ebd1ed0` →
  ```
   ARCHITECTURE_MAP.md                                |   3 +-
   .../spine/tests/test_journey_1_member_reports.py   | 551 +++++++++++++++++++++
   2 files changed, 553 insertions(+), 1 deletion(-)
  ```
  (exit 0). `--numstat`: `2 1 ARCHITECTURE_MAP.md`, `551 0 packages/spine/tests/test_journey_1_member_reports.py`. No product file, no migration, no `pyproject.toml`, no ledger.
- **The map is byte-equal to regeneration:** `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. Its diff is the count line at 838 (`131 files … 125 match` → `132 files … 126 match`) and one added line at 903 (`- \`test_journey_1_member_reports.py\``).
- **Hashes and sizes at the tip** (`shasum -a 256`, `wc -l`): module `179edb5a081abb83a2ea2443b2fc05692db04b1f9e11c128456e16d31ba46677`, 551 lines; map `20a3ca144c7693e9dc2d0d232f60f2d2b07ef8504e667fbbed66a4b70a41a6c4`, 1417 lines.
- **Main moved:** `git log --oneline 9cda4210..origin/main` → `8ca02dcf` and `d107ad49`, both records ("the seventh records landing … exchange/investigations/"); `git diff --stat 9cda4210..origin/main -- ARCHITECTURE_MAP.md packages db exchange/CAPABILITY_LEDGER.md exchange/TESTING_DOCTRINE.md verifier tools evals` printed nothing, exit 0.

## The legs

Every leg is on the real organ: member and human acts go through `TestClient` against the real `app` (`api.app`), machine acts through `worker.beat`, and the rest are reads of the store, the live app's route census (`_resolved()`) or one refused `TRUNCATE`. After `setUpClass`, the module has no `INSERT`/`UPDATE` and no organ call (its only `INSERT`s are the campus fixture at `:159-204`). The beat's seams are injected as the base modules inject them: the stub model (declared), `FakeWire` (declared), the local TSA (declared), and a window stub (see A5). The σ columns name the sabotages below that turned the leg red.

| leg | property asserted | refusal asserted | organ or seam | verdict |
|---|---|---|---|---|
| ① web receipt | the receipt's `card_id`/`report_id` are a `received` card and a report sealed `member_web`/`unverified` (`:284-297`) | a body asserting `verification_tier` → exactly `422 {"detail": "Invalid report input."}`, and 0 reports written (`:277-283`) | route `POST /api/reports`; reads of `spine.reports`/`spine.cards` | real; S1, S2, D9 red |
| ② SMS receipt | the reply is exactly `"Your report was received. " + SMS_SAFETY_LINE` (`:313`); `relay`/`unverified`, `endpoint_matched` true for the resident and false for the visitor (`:318-327`) | an extra field → exactly `400 {"detail": "Invalid inbound message."}`, nothing written (`:302-308`); the visitor's whole response equals the resident's (`:315`) | route `POST /webhooks/sms/inbound` | real; S3, S4, D7 red |
| ③ Spanish distress by SMS | `emergency_redirect`, the reply leads with `SMS_EMERGENCY_REDIRECT`, card `(received, engaged)` (`:334-337`); after BEAT 1 it is row 0 of the queue (`:389`) | the model-free tripwire is the refusal | route; `GET /api/console/queue` | real; S5, D8 red |
| ④ interrupted member | a second report is a second card and report, and both rows read back unchanged, in order (`:349-364`) | the census rows containing `" /api/reports"` are exactly the two POSTs (`:343-348`) | route; the live app's census | property real (S6 red). **The refusal is narrower than the docstring claims: B1** (D10 green) |
| BEAT 1 | 5 understood and 5 drafted; every notice `draft` and owned by the desk (`:369-378`) | the ledger answers 401 without a session (`:383-386`); the open queue lists every card and none of the four contacts (`:387-395`) | `worker.beat` (stub mind); GET routes | real, on the declared stub model; S7, D1 red |
| ⑤ ambiguity | `to_a_human` 1, `triage_review`, no `route.resolved` staged (`:402-406`; staging rows are marked `folded`, never deleted, `store/fold.py:464,490`, so the count is not vacuous); ratify → `triaged` (`:419-422`); BEAT 3's organ gives `{"routed": 1, "drafted": 1, …}` and the card is `active` (`:423-426`) | ratify with no session → 401 (`:410-413`); `actor_ref` in the body → 422 (`:414-418`); in ⑧, `claim.ratified` is by `(human, dean-rivera)` (`:521`) | beats; route | real; S8, S9, D2 red |
| ⑥ English distress on the web | `engaged` (`:436-437`); one seal and `contact_attempted` (`:452-459`); BEAT 4 gives `triage_review` (`:460-463`); the handoff is `by` the seat (`:472-474`); `(closed_not_campus, handoff_confirmed)` (`:475-478`) | handoff with no session → 401 (`:440-441`); before the render → 409 (`:443-446`); a render for the ordinary card → 409 and 0 seals (`:448-451`); a second render → `already_sealed` and one seal (`:455-458`); not-campus under the live hold → 409 naming the overlay, base unchanged (`:466-471`) | routes; beat | real; S10, S11, S13 red; S12 green (A1) |
| ⑦ appeals | no census route contains "appeal", and 0 rows (`:483-487`) | `TRUNCATE spine.appeals` → `RaiseException` carrying "none can remove it" (`:488-490`) | census; SQL against 0112's trigger | an honest witness of absence: no producer exists (`git grep "spine.appeals" -- packages/spine ':!packages/spine/tests'` → no hits), so there is no product σ to plant |
| ⑧ the stranger | GREEN with the head pinned (`_skeptic`); all 7 cards in the verified chain, each beginning `report.received`; her actor is `(human, okafor@example.edu)`; ⑤'s and ⑥'s literals in order; ratify and handoff by the seat (`:495-523`) | her `report.received` re-attributed → the CLI exits 1 with `RED [canonical]` (`:525-547`) | BEAT 5; route `GET …/export`; the CLI in a subprocess | real; S13, S14, D2, D4, D5 red; D6 green (A2) |

**Nothing is faked, in the doctrine's sense.** No leg passes on an empty system: ① counts reports before any exists and then reads its report back; the queue checks first require every evening card to be present (`:391-392`); ⑧ requires all 7 cards (`:501-503`); ⑦ is an absence by design.

**What the rehearsal adds.** The journeys map J-1 cites says "No loop witness drives a tripwire report" and "The emergency arc is split across two tests and never joined" (`evidence/maps/journeys-2026-09-24.md:61`, `:70`). ⑥ walks that arc on real routes: render → `contact_attempted` → a named handoff → a terminal, into a verified export.

**The "not walked" list against the ledger's rows** (`exchange/CAPABILITY_LEDGER.md:215-231` at the tip, unchanged on main):
- **Nothing unwalkable is claimed.**
  - J-1.outsider: `git grep -n reopen_verdict_error -- packages web` finds only the statespec, its generated table, two test comments, and `worker.py:885` ("no performer"). Ruling 117 (`exchange/RULINGS_2026-09-25.md:60-61`) owes it "one unit after U11i".
  - J-1.appeals: no producer.
  - The SMS seal: see concern 1 below.
  - The status door: none.
- **Walkable but left out, with no mention in the docstring (A4):**
  - U3 *abstention* (J-1.ambiguity reads "ambiguity or abstention").
  - The SMS reserved words (`EMERGENCY`/`911`/`URGENT`/`SOS`) redirect the reply but engage no hold. That is a built dead end the journeys map names at `:109`.
  - The queued-web tripwire dead end (map `:95`).
- **Walkable, left out, and said so:** the breaker's elevation and the manual route door.

## The sabotages

**Method:** my own driver `<scratchpad>/4550/sab4550.py`, never committed.
- **One hunk at a time,** in the throwaway worktree. The journey module runs alone on container 4550.
- **Restore:** by `git checkout -- <file>`. The driver then asserts `git status --porcelain` is empty and `git hash-object <file>` equals `git rev-parse HEAD:<file>` before the next hunk.
- **Every run was restored:** each of the 28 runs in `sab.log` (23), `sab-D10.log` (1) and `s12-others.log` (4) ends `restored by git checkout --: clean=True blob==HEAD:True`, driven by `grep -c`. For the one manual S12 `-v` run of `test_statespec`, `git checkout --` was followed by `git status --porcelain | wc -l` → 0.
- **Nothing touched:** no sealed path and no migration.

**The maker's fourteen, re-driven:** 13 red + 1 survived, the same as its table, at the same lines.

| σ | exit · first failing line of the journey module · first assertion (verbatim, truncated) |
|---|---|
| S1 `ReportIn` forbid→ignore | 1 · `:281` · `(200, {'disposition': 'admitted', …}) != (422, {'detail': 'Invalid report input.'})` |
| S2 no-echo special case off | 1 · `:281` · `(422, {'detail': [{'type': 'extra_forbidden', …}]}) != (422, {'detail': 'Invalid report input.'})` |
| S3 SMS reply drops the 911 line | 1 · `:313` · `'Your[15 chars]eived.' != '… If this is an emergency, call 911 or campus safety now.'` |
| S4 reply varies with the match | 1 · `:313` · `'… (on file) If this is an emergency, call 9…' != …` |
| S5 `humo` leaves the tripwire | 1 · `:334` · `False is not true` |
| S6 unauthenticated `GET /api/reports/{report_id}` | 1 · `:344` · `['GET /api/reports/{report_id}', …] != ['POST /api/reports', …]` |
| S7 ledger loses `require_operator` | 1 · `:384` · `200 != 401 : the read that names the reporter answered a stranger` |
| S8 U3 gap check → `False` | 1 · `:403` · `0 != 1` |
| S9 ratified organ looks for `triage_review` | 1 · `:424` · `{'routed': 0, 'drafted': 0, …} != {'routed': 1, 'drafted': 1, …}` |
| S10 deflection seal allowed for `none` | 1 · `:448` · `200 != 409 : a deflection was sealed for a card that never had one` |
| S11 handoff CAS accepts `engaged` | 1 · `:444` · `200 != 409 : a handoff was confirmed before the deflection was ever shown to her` |
| **S12** `early_not_campus` drops `terminals_unblocked` | **0 · `Ran 1 test … OK` — survived** (A1; concern 3 below) |
| S13 handoff seal's actor → a constant | 1 · `:522` · `('redirect.handoff_confirmed', 'human', 'dean-rivera') not found in […]` |
| S14 verifier skips its canonical layer | 1 · `:544` · `0 != 1 : GREEN: 7 anchored card(s); all 110 events covered …` |

**My own ten:** 7 red, 3 survived.

| σ (one hunk) | kind asked | result |
|---|---|---|
| D1 `notify/compose.py`: the machine's draft is inserted `'approved'`, not `'draft'` | forged approval | red · `:370` · `Tuples differ: (5, 0) != (5, 5)`. The store refused all five approved-born drafts, and the count caught it before the state assertion at `:375` |
| D2 `console_api.py` ratify: `actor_ref="desk-console"` in place of `operator.handle` | forged approval | red · `:521` · `('claim.ratified', 'human', 'dean-rivera') not found in […]`. Only the verified export catches it |
| D3 `notify/dispatch.py`: the expiry fence `if expired:` → `if False:` | expired notice | **survived** (`exit=0 … OK`). Not a claimed leg: the docstring says "Nothing is approved or sent" (`:69-71`), so nothing reaches the fence (A3) |
| D4 `console_api.py` export route: seq 1's `actor_ref` altered before it is served | export altered before the stranger | red · `:496` (`test_living_loop.py:2526`) · `1 != 0 : RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns` |
| D5 `console_api.py` export route: the trailing event dropped before it is served | export altered before the stranger | red · `:496` (`:2526`) · `RED [truncation]: the chain head is seq 109, not the pinned head seq 110 …` |
| D6 `verifier/verify_libration_export.py`: the pinned-head check skipped, its words kept | the stranger's own tool | **survived** (A2) |
| D7 `app.py`: `endpoint_matched` always `True` | privacy (directory) | red · `:324` · `[('relay', True, …), ('relay', True, …)] != [(…True…), ('relay', False, 'unverified')]` |
| D8 `app.py`: the tripwire reply puts the redirect last | distress | red · `:335` · `False is not true : Your report was received. If this is an emergency…` |
| D9 `app.py`: `_witnessed_tier` returns `authenticated_member` | forged tier | red · `:294` · `(…, 'member_web', 'authenticated_member') != (…, 'member_web', 'unverified')` |
| **D10** `app.py`: an unauthenticated `GET /api/console/reports/{report_id}` (S6's read-back, one prefix over) | a door back, on ④'s claimed refusal | **survived** (`exit=0 Ran 1 test in 30.290s OK`): **B1** |

## The stranger's process

- **The call.** `_skeptic` (`test_living_loop.py:2498-2531`, bound at `:142`) and the module's own forged run (`:540-543`) are each `subprocess.run([sys.executable, VERIFIER, path, "--ca", ca_path, "--head", f"{head_seq}:{bytes(head_hash).hex()}"], …)`. `VERIFIER` is `<repo>/verifier/verify_libration_export.py` (`test_third_party_verifier.py:55-56`). Its imports are stdlib only (`:107-118`).
- **Nothing in-process.** The module imports nothing from `verifier/` or `proof.verify` (`:78-100`), and no in-process verification stands where the docstring says "another process". The only in-process verification in the run is the product's own terminal organ inside BEAT 5 (`worker.py:1398`), which the module does not present as the stranger.
- **Captured** by my wrapper `<scratchpad>/4550/stranger4550.py`, which runs the module unchanged, keeps a copy of each bundle and CA, and exits 0 with `Ran 1 test in 26.869s` / `OK`:
  ```
  COMMAND: /opt/homebrew/opt/python@3.14/bin/python3.14 <scratchpad>/4550/wt/verifier/verify_libration_export.py /var/folders/…/libration-terminal-proof-bhhov86r/proof.json --ca /var/folders/…/libration-terminal-tsa-8994lgch/ca.crt --head 110:bdc454a807cbbe86eb16e9e46dbf945e15a0a0353d38573265812de9c313f365
  EXIT: 0
  VERDICT: GREEN: 7 anchored card(s); all 110 events covered and verified against your CA bundle(s) (head pinned and reached)
  COMMAND: … /var/folders/…/libration-journey-1-wpc7tiwa/re-attributed.json --ca …/ca.crt --head 110:bdc454a8…f365
  EXIT: 1
  VERDICT: RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns
  ```
- **By hand, in a fresh process, on the kept export** (`bundle0.json`, sha256 `e081d4bc4754fdc6…`):
  - `python3 <wt>/verifier/verify_libration_export.py <scratchpad>/4550/stranger/bundle0.json --ca <scratchpad>/4550/stranger/ca0.crt --head 110:bdc454a8…f365` → exit 0, first line `GREEN: 7 anchored card(s); all 110 events covered and verified against your CA bundle(s) (head pinned and reached)`, 8 lines of output.
  - The kept re-attributed bundle → exit 1, `RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns`.
  - My own control, the honest bundle with the head pinned one short (`--head 109:…`) → exit 1, `RED [truncation]: the chain head is seq 110, not the pinned head seq 109 — a trailing card may have been deleted after export`.
- **The figures:** 110 events, 7 cards, 0 null-card events, 7 `report.received`, read from the kept file by `json`. They match the maker's "7 anchored cards", "110 events" and "8 stdout lines".

## The base modules

Each was run once on the tip by `SPINE_TEST_WORKER=4550 PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.<module>`, with its exit status read on its own line (`<scratchpad>/4550/run.sh` → `base.status`), never through a pipe:
- `test_full_loop_rehearsal exit=0`: `Ran 1 test in 26.226s` / `OK`
- `test_living_loop exit=0`: `Ran 20 tests in 54.065s` / `OK`
- `test_walk_join exit=0`: `Ran 1 test in 23.984s` / `OK`

The maker's two SQL-law modules, driven for item 7:
- `test_tenancy_guard exit=0`: `Ran 11 tests in 24.307s` / `OK`
- `test_suite_integrity exit=0`: `Ran 6 tests in 29.399s` / `OK`

The journey module:
- first run: `Ran 1 test in 29.918s` / `OK`, `exit=0` (`green1.log`)
- final run, after every sabotage was restored: `test_journey_1_member_reports exit=0`: `Ran 1 test in 31.340s` / `OK`. After it, `git status --porcelain` → 0 lines, and `docker ps -a` shows no `spine-intake-test-pg-4550` (`grep -c` → 0). The worktree was then removed: `git -C … worktree remove <scratchpad>/4550/wt` → exit 0, and `worktree list | grep -c 4550/wt` → 0

## The walls

- **Fictional data only.**
  - `packages.spine.pii.non_fictional_pii` over the 553 added lines of `git diff 9cda4210 124e2d97` → `added lines: 553 · kinds: []`.
  - The module's addresses are `okafor@example.edu` and `wren@example.edu` (`:108-109`). `VISITOR` is `+15550159` (`:112`, the 555-01xx shape), and the residents' numbers are the living loop's `+1555015x`.
  - The kept export's 7 reporter refs are 4 `…@example.edu` and 3 `+1555…`.
- **Nothing from the vault.** No walled path is named in the module. A grep for `sheets|founder-lane|sealed-lane|DOSSIER|Libration Docs` found none; the `.env` pattern matched only `os.environ` at `:147-149`.
- **No sealed file touched.** `tools/session.py`'s `SEALED`, read by syntax tree, names 12 paths, and the diff names neither of its two files among them.
- **No product change, and nothing new.** No dependency, no migration and no mechanism (the diff is one test module and the regenerated map). The imports are the tree's own.
- **Ledger not edited.** `exchange/CAPABILITY_LEDGER.md` is not in the diff.
- **The proposed rows** (maker's report, §"Ledger"). No state moves, no unbuilt leg GREEN, `## Counts` unchanged. That keeps the law: the AMBER rows rest on the hedge, and the RED rows have mechanism `—`.
  - **J-1 is true to the module. So are J-1.appeals and J-1.outsider.**
  - **J-1.distress** is true as far as it goes, but it omits the SMS dead end that the map it cites names (A6).
  - **J-1.ambiguity**'s "from a real report" rests on the stub model (A6).
  - **J-1.interrupted**'s "no read-back route in the served table" is false as stated (B1).
  - **J-all.privacy**'s "the open queue names no reporter" is true of contacts only (A6).

## The maker's open concerns, measured

1. **"An SMS emergency card has no path to any terminal."** Read from code, not driven: so, for any lawful path, on the real routes.
   - The card is born `engaged` on a tripwire hit (`intake/intake.py:113`).
   - The only writers that move the overlay past `engaged` are the web render route (`api/app.py:460-464`) and the handoff CAS, which moves only from `contact_attempted` (`triage/release.py:52-56`). `git grep` finds no other writer outside tests. The engine's `_write` (`route/apply.py:396-402`) moves the overlay only by a statespec action, and no mover calls an overlay action through it.
   - `sms_inbound` (`app.py:621-730`) calls neither writer.
   - 0003's `overlay_blocks_terminals` (`0003_cards_and_tuple.sql:69-71`) refuses every terminal, `merged` included, while the overlay is `engaged` or `contact_attempted`.
   - **This is not new** (§3.6). The journeys map that J-1 already cites says "**SMS: dead end.** … Under 0003's I2 CHECK it can never reach a terminal" (`evidence/maps/journeys-2026-09-24.md:98-106`). Only the ledger's J-1.distress text leaves it unnamed.
   - **One qualification, from reading only.** The render route is unauthenticated and keyed by `report_id` alone, with no `source_channel` check (`app.py:378-411`). The open queue serves every card's `report_id` (`console/queue.py:90-92`, `QueueRow.report_id` at `:136`). So anyone with the queue could move an SMS card past `engaged`. The route would then seal a *false* `surface: member_web` deflection (`app.py:427-431`) on a card the web surface never showed. That is a false-event hazard, not a lawful path, and a product finding for `J-1.distress`, not a ground against this unit.
2. **"The export carries every reporter's contact."**
   - **What it carries, measured on the kept export.** Each of the 7 `report.received` events carries:
     - the reporter's contact verbatim as `actor_ref`;
     - its `channel` and `tier`;
     - `provenance` {`source`, `chain`, `time`, `endpoint_matched`}. For SMS, `endpoint_matched` says whether the number is on the roster: `[True, False, True]` here, so the file tells its holder which texting numbers belong to members;
     - `tripwire.hit`, which says who reported an emergency (2 here);
     - the content only as a salted commitment (`alg`, `hex`, `dek_ref`). No report text appears in any payload.
   - **What else, from the route's own docstring** (`console_api.py:1446-1451`): `member_ref` in `delivery.endpoint_suppressed`, and the harmed roster in `correction.issued`.
   - **Who can fetch it:** any witnessed operator seat of the tenant, with any card id of the tenant, by `GET /api/console/cards/{card_id}/export`. Behind `Depends(require_operator)` (`console_api.py:1422-1426`), a caller without a session gets the flat 401.
   - **For `J-all.privacy`:** the gated export is, to any seat, the campus's reporter list, a roster-match oracle for every number that texted, and a list of who reported an emergency. The *un*gated open queue serves `report_id` and `content_text` (B1). This module asserts the ledger's 401, not the export's (A7).
3. **"S12 … whether any other module catches it."** Driven with the same hunk and restore:
   - **`test_statespec` catches it:** exit 1, `Ran 33 tests in 3.484s`, `FAILED (failures=7)`. The seven, from a `-v` re-run: `test_no_invariant_violations` and `test_no_commutation_violations` (`TestExhaustiveModelCheck`), `test_every_terminal_blocked_under_live_overlay`, the re-engagement test (Door F-4), `test_stale_moves_nothing_else`, the zero-audience default-bound test, and `test_table_current` (`TRANSITIONS.generated.md` drift).
   - **`test_overlay_release` catches it:** exit 1, `Ran 8 tests`, `FAILED (errors=1)`, in `test_a_LIVE_overlay_still_blocks_the_terminal_at_the_STORE` (`:76`). The test expects the engine's `ValueError`, and under S12 the CHECK's `CheckViolation` arrives instead.
   - **`test_console_holds` catches it:** exit 1, `Ran 27 tests`, `FAILED (failures=1)`, in `test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM` at `:855`: `200 != 409 : the engine let a card reach a terminal over an OWED audience and a LIVE notice`.
   - **`test_triage_exits` does not:** exit 0, `Ran 36 tests … OK`.
   - **S12 is more than defence in depth.** The dropped guard also carries the obligations and in-flight-notice clauses, which no CHECK backs, and `test_console_holds` shows a card reaching `closed_not_campus` over both. ⑥'s card carries neither, so this module cannot see it.

## The maker's report, figure by figure (item 7)

**Driven and matching:**
- `RETURN_HOLDS` has 9 words at `9cda4210` (syntax tree).
- Main's movement and the empty diff over the maker's path list.
- The numstat `+551/−0` and `+2/−1`, with 551 and 1417 lines.
- The module's full sha256 and the map's 16-hex prefix `20a3ca144c7693e9`.
- 553 added lines with no PII kinds.
- The shards: `discover`/`partition(…, 6)`/`check_complete` → `modules discovered: 126 · journey discovered: True`, six shards of 21, the journey in shard 6/6, `check_complete problems: []` (CI's `SPINE_SHARDS: 6` at `ai-code-gates.yml:88`). `main()` was not run.
- The archmap before and after, with the diff at 838 and 903.
- The module's `Ran 1 test` and the base modules' test counts (1, 20, 1). My times differ, as times do.
- The `test_tenancy_guard` count of 11 (the `test_suite_integrity` figure is in the base-modules section).
- 7 cards, 110 events and 8 lines of GREEN output.
- The 14-row sabotage table: the same exit and the same line for every row.
- The `reopen_verdict_error` hits and the overlay-writer hits.
- The branch sha on the remote (my fetch).

**Not driven:**
- The maker's cost, tool count, wall time and run counts.
- Its per-run head hash (it differs by run, as it says).
- Its container removal.
- Its push line.

## BLOCKING

**B1. Leg ④'s refusal is narrower than the docstring claims, and the docstring's claim is false on the tip's served table.**
- **The claim.** The docstring says "there is no door back, for her or for anyone holding the id" (`:41-42`). The leg's comment says "There is no door back — not for her, and not for anyone else holding the id" (`:339-342`). The assertion's own message names the property: "a report can be read back by a route with no member session behind it" (`:347-348`).
- **The assertion reads only census rows that contain `" /api/reports"`** (`:343-346`).
- **What the tip serves.** In the live app's census (my run of `_resolved()`), three reads with no session give back, to whoever holds her ids, either her report's words and state or what the system made of her card:
  - `GET /api/console/queue` (`app.py:481-505`) serves every card's `report_id`, `source_channel`, base and overlay beside the report's `content_text`, unless the shield withholds it (`console/queue.py:90-94`, `QueueRow` `:130-152`). The module's own session-less call to it at `:383-388` answers 200 with the rows.
  - `GET /api/console/cards/{card_id}/evidence` gives the U-steps' claims for her card, by the `card_id` her receipt carries (`ReportOut.card_id`, `app.py:355`).
  - `GET /api/console/cards/{card_id}/notices` gives the card's notices and their triad, by the same `card_id`.
  - The first two are ratified open and the third is docketed open (`test_console_route_guard.py:84` `RATIFIED_PUBLIC`, `:159` `DOCKETED_OPEN`). Q-13 records the posture (`fix_plan.md:18759`).
- **The sabotage.** My D10 adds an unauthenticated `GET /api/console/reports/{report_id}`: the maker's own S6, one prefix over. It left the module green: `exit=0 Ran 1 test in 30.290s OK`.
- **Why it blocks.**
  - By the brief's rule this is a surviving sabotage on a leg the docstring claims.
  - The claim is about a privacy boundary, and a reader of the witness would take it at its word.
  - The proposed J-1.interrupted row carries the same overstatement into the ledger: "no read-back route in the served table".
- **The cure is the witness's, not the product's,** because the product's posture is declared and, by my reading (not run), `test_console_route_guard` would refuse D10 itself. Two ways:
  - narrow the words (the docstring, the comment, the message and the proposed row) to what the assertion proves: no route under the member surface `/api/reports` reads a report back, and the console's declared-open reads are reachable by anyone holding the ids;
  - or widen the assertion over every session-less read in the census, and say what each one carries.

  I made no cure; the orchestrator dispatches one.

## Advisory

- **A1. S12 survives this module, as the maker said.**
  - The property ⑥ asserts, no terminal under a live hold, is still kept by 0003's CHECK, and `_a_refusal` maps both layers to one sentence (`console_api.py:956-964`).
  - Other modules catch S12 (concern 3). The half this module cannot see is the guard's non-overlay clauses.
- **A2. D6 survives.**
  - The module's "head pinned" rests on the verifier's own words, `(head pinned and reached)`, which the verifier prints whenever `--head` is given (`verify_libration_export.py:473`).
  - D5 shows the module does catch a truncated *route* export through the real verifier.
  - `test_third_party_verifier.py:397` (`test_a_pinned_head_NOT_REACHED_is_refused_as_truncation`) reads as the witness of the verifier's own check. I did not run it under D6.
- **A3. D3 (an expired notice flies) survives.** It is outside every leg this module claims: nothing is approved or sent. I did not measure which module catches it.
- **A4. Walkable legs left out and not named in the docstring's "not walked" list:**
  - U3 abstention (J-1.ambiguity says "ambiguity or abstention").
  - The SMS reserved words, which redirect the reply and engage no hold (journeys map `:109`).
  - The queued web tripwire dead end (map `:95`).
  - The breaker's elevation and the manual route door are named as not reached. Both are walkable; the choice is disclosed.
- **A5. The campus window is a stub for a built mechanism.** `WINDOW = lambda now: "business_hours"` (`:113`) stands in for `packages/spine/window.py::assemble_window` (0119's ratified row, used by the process entry at `worker.py:2194`).
  - It is the base modules' shared seam, and it is disclosed only in a code comment.
  - "WHAT THIS CANNOT DO" names the stub model, the fake wire and the local TSA, but not the window.
- **A6. The proposed ledger text:**
  - J-1.distress should name the SMS dead end, which its own cited map already records.
  - J-all.privacy's "the open queue names no reporter" is true of contacts only. It should add that the open queue serves `report_id` and `content_text` (Q-13), and that the gated export carries each reporter's contact, SMS `endpoint_matched` and `tripwire.hit`.
  - J-1.ambiguity's "from a real report" is a real report on a stub model's answer.
  - I agree with the maker's recommendation (a): add the module to `HEDGED` if any row cites it (`test_capability_ledger.py:140-148`; its ceiling (e)).
- **A7. The export's gate is not asserted here.** The docstring leans on it ("which is why the route answers only a witnessed seat", `:75-76`), but the module asserts the ledger's 401, not the export's.
- **A8. ① claims more than it probes.** The comment says a body claiming "either" the channel or the tier is refused (`:274-276`), but only `verification_tier` is probed. `extra="forbid"` covers both, so this is a wording note.
- **A9. The fixture clock seals six stale escalations.** The verified chain carries six `report.stale_escalated` events and six `understand.abstained` events that the story does not narrate (literal counts from the kept export). I did not trace them. A reader of the stranger's file will see them.
- **A10. My own command discipline, disclosed.** Four of my read-only commands used a guarded `cd` (`cd <wt> || exit 1`, or a subshell) to run tools that read their working directory: `archmap --check`, the shard functions, the route census and the `-v` statespec run. My module runner `run.sh` also opens with `cd "$W" || exit 99`. No record command used `cd`, and every git act used `git -C`.

## Could not verify

- CI's OpenSSL 3.0.x path. I ran on `OpenSSL 3.6.3 9 Jun 2026` and Python 3.14.3 only; the hedge of doors 4506 and 4510 stands. I also did not verify CI's shard cost for the module.
- Which module catches D3 and D6. Whether `test_console_route_guard` refuses D10: predicted from its census assertion (`:335-345`), not run.
- The SMS false-seal path in concern 1's qualification. It is read from code, not driven.
- The six `report.stale_escalated` events: not traced.
- The maker's cost, run counts, container removal and push line.

## Cost

- **Tokens:** about 323,000, by the session counter's remaining-budget figure (15,000,000 at my start; 14,677,090 at `2026-09-25T07:56:47Z`, before this report was finalised). That is the counter's figure, not a per-call meter
- **Tool uses:** about 165, counted by hand from this transcript; not instrumented. About forty of them were polls of my own background runs
- **Wall time:** about 27 minutes to the last measurement, `07:30:11Z` → `07:56:47Z` by `date -u`, plus the time to finalise this report
- **Module runs on container 4550:**
  - 1 green;
  - 24 sabotage runs of the journey module (14 + 10);
  - 3 S12 runs on other DB-backed modules;
  - 1 wrapper run for the stranger;
  - 5 base and SQL-law modules;
  - 1 final green.

  Plus two DB-free `test_statespec` runs under S12.

REFUSED

---

## Re-check of the cure, tip 97bb1f45 — appended 2026-09-25, door 4550 (measured 10:35:46Z–10:47:12Z)

The coordinator asked for a re-check of maker 4544's cure for B1. It is commit `97bb1f4558b44016c301417f55e0ae856a12e59f` on `claude/m4-j1-member-reports-4544`. Everything above this line is round one, kept as written. The three bare headings below are this round's, and the verdict on the last line is this round's.

### The tip and the bytes

- **Pinned** at `2026-09-25T10:35:46Z` by `git fetch origin claude/m4-j1-member-reports-4544 main`:
  - branch and `ls-remote`: `97bb1f4558b44016c301417f55e0ae856a12e59f`;
  - `origin/main`: now `d96e4277c8b1bf72ea762a0dcefe0bf117b00764` (see A13).
- **Fresh throwaway:** `git -C … worktree add --detach <scratchpad>/4550/wt2 97bb1f45…` → exit 0.
- **Two commits on `9cda4210`, a fast-forward of round one's tip:** `git log --oneline 9cda4210..HEAD` lists `97bb1f45` and `124e2d97`, and `merge-base --is-ancestor 124e2d97 HEAD` → 0.
- **The module and the map only:** `git diff --numstat 9cda4210 97bb1f45` → `2 1 ARCHITECTURE_MAP.md`, `640 0 packages/spine/tests/test_journey_1_member_reports.py`.
- **The cure alone touches only the module:** `git diff --numstat 124e2d97 97bb1f45` → `126 37 packages/spine/tests/test_journey_1_member_reports.py`.
- **The map:**
  - `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0;
  - `git diff --quiet 124e2d97 HEAD -- ARCHITECTURE_MAP.md` → 0 (unchanged by the cure).
- **Module at the tip:** 640 lines, sha256 `55a369466402ccc8bc7d22097dd692a12813491f783519200d8e9b0fb66553c5`. Map: 1417 lines, `20a3ca144c7693e9…`, the same as round one.
- **Person-data:** `non_fictional_pii` over the 642 added lines of `git diff 9cda4210 97bb1f45` → `kinds: []`.
- **Scope:** no sealed path, no product file, no migration and no dependency.

### Leg ④ and the new open-reads block, against the code and the ruled posture

**Leg ④'s own claim is now what its assertion proves.**
- The docstring (`:41-43`) and the comment (`:381-386`) say the member surface `/api/reports` has no route that reads a report back.
- The assertion (`:387-392`) checks exactly that, over the census.
- The message now reads "the member surface grew a route: a read-back door for a report, with no member session behind it". **Round one's B1 is cured as to leg ④.**

**The new block after BEAT 1 (`:423-484`):**
- **The set.** It takes every `GET` in `_resolved()` that `_is_gated` calls ungated. `_is_gated` walks the served dependant tree for `require_operator` (`test_console_route_guard.py:269-294`). The SPA shell `GET /{spa_path:path}` is discarded by name (`:436`). The comment says it is HTML only and a flat 404 under `/api` and `/webhooks`, which matches `app.py:1376-1377`. The set is pinned to `OPEN_READS`, 13 routes (`:131-143`). My census at the tip also counts 13 session-less GETs.
- **The probe.** Each open read is requested with her ids and no session (`:444-454`). No body may contain any of the evening's four contacts. Only the queue may carry her words; only the queue and the notices may carry her ids.
- **The fields.** The queue row, the evidence rows and the notice are pinned by field name, and her queue row by `report_id`, `source_channel`, `content_withheld` and `content_text` (`:460-480`).
- **The gates.** `…/ledger` and `…/export` must answer 401 with no session (`:481-484`). That closes round one's A7.

**The ruled posture.**
- **Right:**
  - Q-13 is the queue's and the evidence read's posture (`app.py:528`; `fix_plan.md:18759`).
  - `RATIFIED_PUBLIC` holds the queue and the evidence read, and `DOCKETED_OPEN` holds the notices (`test_console_route_guard.py:84`, `:159`). The docstring's "(docketed open)" is right.
- **Imprecise: "R3 and C2-3 gated the two that name people"** (docstring `:46-47`, comment `:424-425`):
  - R3 gated `/escalations` (`console_api.py:600-602`: "THE FIRST GATED READ ON THIS ROUTER (R3, ruled 2026-08-12…)").
  - C2-3 gated the export (`console_api.py:1441-1443`).
  - The ledger was gated by the founder's ruling of 2026-08-27, "Extending the C2-3 / R3 gate from the export route to the ledger" (`console_api.py:872-879`).
  - The maker followed `console_api.py`'s own header (`:14-21`), which is stale: it still lists "the card ledger" under the open posture. See A11.

**The docstring's broader sentence is not what the block proves (B2).** The docstring says "every session-less read the app serves is enumerated from its own table … nothing else serves her words, no open read names a reporter's contact" (`:43-50`). The table row (`:30`) and the comment (`:425`) say `GET`. The code enumerates `GET` only (`:432-433`).

### The plants

**Method:** driver `<scratchpad>/4550/sab4550b.py`, never committed.
- One hunk at a time, the journey module run alone on container 4550.
- Restored by `git checkout -- <file>`, then the driver asserts the tree is clean and the file's blob equals HEAD's.
- All 6 runs in `sab2.log` end `restored by git checkout --: clean=True blob==HEAD:True` (`grep -c` → 6). So do the 4 runs in `sab2-others.log`, each of which ends the same line.
- D10 is round one's exact hunk, the tuple in `sab4550.py`: an unauthenticated `GET /api/console/reports/{report_id}` returning `{"report_id": …}`, inserted before `@app.post("/api/reports", …)`. The other routes are inserted at the same place.

**Six plants: 4 red, 2 survived.**

| plant (one hunk) | kind asked | result on the journey module |
|---|---|---|
| **D10** unauthenticated `GET /api/console/reports/{report_id}` | round one's plant | **red** · exit 1 · `:437` · `AssertionError: Items in the first set but not the second:` / `'GET /api/console/reports/{report_id}' : a session-less read was added or removed — say what it gives a holder of a member's ids` |
| D11a a new unauthenticated `GET /api/intake/reporter/{report_id}` returning `reporter_ref` from `spine.reports` | a read that serves her contact | **red** · `:437` · `'GET /api/intake/reporter/{report_id}' : a session-less read was added or removed …` |
| D11b the **existing** notices read (`console/notice_read.py` `_NOTICES`) selects the card's `reporter_ref` as `owner_ref` | a read that serves her contact | **red** · `:450` (the per-read probe, not the set) · `AssertionError: 'okafor@example.edu' unexpectedly found in '{"card_id":…,"notices":[{…,"owner_ref":"okafor@example.edu",…` |
| D11c a new unauthenticated `POST /webhooks/reporter/{report_id}` returning `reporter_ref` | a read that serves her contact, by POST | **survived** · exit 0 · `Ran 1 test in 24.822s OK` |
| D12a a new unauthenticated `GET /webhooks/reports/{report_id}` returning `content_text` | her words under a different prefix | **red** · `:437` · `'GET /webhooks/reports/{report_id}' : a session-less read was added or removed …` |
| D12b a new unauthenticated `POST /api/intake/reports/{report_id}` returning `content_text` | her words under a different prefix, by POST | **survived** · exit 0 · `Ran 1 test in 25.923s OK` |

**Does anything else catch the two survivors?** Driven with the same hunks and restore; run beyond the letter of the re-check, to answer the doctrine's S2 question:
- `test_console_route_guard`: D11c → `Ran 7 tests in 0.023s OK`; D12b → `Ran 7 tests in 0.024s OK`. Its census covers only the console prefixes.
- `test_api`: D11c → `Ran 23 tests in 42.224s OK`; D12b → `Ran 23 tests in 43.068s OK`.

I did not re-run the maker's 16-plant table. Only D10 was re-driven, and it failed where the maker says, line 437.

### The module, the base modules, the stranger

Each was run once on `97bb1f45` by `<scratchpad>/4550/run2.sh`, with its exit status read on its own line (`r2.status`):
- `test_journey_1_member_reports exit=0`: `Ran 1 test in 26.646s` / `OK`
- `test_full_loop_rehearsal exit=0`: `Ran 1 test in 23.331s` / `OK`
- `test_living_loop exit=0`: `Ran 20 tests in 47.224s` / `OK`
- `test_walk_join exit=0`: `Ran 1 test in 20.568s` / `OK`
- `test_tenancy_guard exit=0`: `Ran 11 tests in 21.387s` / `OK`
- `test_suite_integrity exit=0`: `Ran 6 tests in 28.565s` / `OK`

**The stranger** (`stranger4550b.py`, the module run unchanged, `stranger exit=0`):
- The module's own CLI call: `… verify_libration_export.py …/proof.json --ca …/ca.crt --head 110:985b1e28…82ae` → `EXIT: 0`, `GREEN: 7 anchored card(s); all 110 events covered and verified against your CA bundle(s) (head pinned and reached)`.
- The re-attributed bundle → `EXIT: 1`, `RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns`.
- **By hand, in a fresh process, on the kept `stranger2/bundle0.json`** with the same CA and head → exit 0, the same `GREEN: 7 anchored card(s); all 110 events covered … (head pinned and reached)`.

**Afterwards:**
- `git status --porcelain` → 0 lines.
- No `spine-intake-test-pg-4550` container (`grep -c` → 0).
- The throwaway was removed: `git -C … worktree remove <scratchpad>/4550/wt2` → exit 0, `worktree list | grep -c 4550/wt` → 0.

### The four re-proposed ledger rows, against what the module witnesses

- **J-1.distress: true to the module, with one qualification (A12).**
  - The rehearsal's own claims are the built half, and the module walks them.
  - The added sentence, that an SMS tripwire card "keeps `engaged` and can reach no terminal", is attributed to the journeys map. The module names it without asserting it (`:65-70`).
- **J-1.ambiguity: true.** "the ambiguity half … on a stub model's answer … U3 abstention is not walked" matches `:76-77` and ⑤.
- **J-1.interrupted: true as to what the module asserts,** with two imprecisions (A11):
  - "(R3, C2-3)" for the ledger's gate: the ledger's gate is the 2026-08-27 ruling.
  - "anyone holding her ids reads her words on the open queue": the queue needs no ids. It serves every card's words and hands out the ids to anyone (`:460-469`).
- **J-all.privacy: not true as written. It carries B2.** The row says "every session-less read is enumerated and none names a reporter's contact". The module enumerates session-less GETs, and D11c (a session-less POST serving her contact) leaves it green. The rest of the row matches the module:
  - the open queue serves `report_id` and `content_text`;
  - the ledger and the export refuse no session;
  - my export measurement is attributed as mine.

## BLOCKING

Round one's B1 is cured. Leg ④'s docstring, comment, message and row now claim only the member surface, and the assertion proves it. D10 is red at `:437`.

**B2. The cure's broader sentence has B1's shape: the words claim every session-less read, and the assertion covers GETs only.**
- **The claim.** The docstring says "every session-less read the app serves is enumerated from its own table … nothing else serves her words, no open read names a reporter's contact" (`:43-50`). The proposed J-all.privacy row carries the same sentence into the ledger.
- **The assertion** keeps only `v.startswith("GET ")` (`:432-433`). The tip serves six session-less non-GET routes, none enumerated or probed (my census at the tip):
  - `POST /api/console/session/login`
  - `POST /api/console/session/logout`
  - `POST /api/reports`
  - `POST /api/reports/{report_id}/deflection-rendered`
  - `POST /webhooks/email/events`
  - `POST /webhooks/sms/inbound`
- **The sabotages.**
  - D11c, a new session-less `POST /webhooks/reporter/{report_id}` that returns her contact, left the module green (`Ran 1 test in 24.822s OK`).
  - D12b, a session-less `POST /api/intake/reports/{report_id}` that returns her words, left it green (`Ran 1 test in 25.923s OK`).
  - Neither `test_console_route_guard` nor `test_api` catches either one.
- **Why it blocks.** By the brief's rule, these are surviving sabotages on a privacy claim the docstring makes, and the proposed row would carry it into the ledger. I read no session-less POST at the tip as serving her words or a contact. So the claim is unwitnessed rather than false at the tip; the sabotages show its gap.
- **The cure is small.** Either:
  - narrow "read" to "GET" at `:44` and in the J-all.privacy row, and name the six session-less POSTs as not probed for what they return;
  - or pin the full session-less route set of every verb, as `OPEN_READS` pins the GETs, so a new session-less route of any verb turns the module red. That catches D11c and D12b.

  Neither catches a changed body in an existing POST (for example, an SMS reply that echoed a prior report). Whichever is chosen should say so. I made no cure; the orchestrator dispatches one.

## Advisory

- **A11. The posture citations.**
  - "R3 and C2-3 gated the two that name people" (docstring `:46-47`, comment `:424-425`, and the J-1.interrupted row's "(R3, C2-3)") should read along these lines: the export is gated by C2-3; the ledger by the founder's ruling of 2026-08-27 on the R3/C2-3 precedent (`console_api.py:872-879`); R3 itself gated `/escalations` (`console_api.py:600-602`).
  - `console_api.py`'s header (`:14-21`) still lists the ledger under the open posture. That is a stale product docstring, owed to the hand.
  - J-1.interrupted's "anyone holding her ids reads her words on the open queue" understates: the queue answers anyone, with no ids, for every card.
- **A12. J-1.distress's "can reach no terminal"** should say "by any lawful path". Round one's concern-1 qualification stands, from reading, not driven: the render route is unauthenticated and keyed by `report_id` alone. The queue hands out the `report_id`, so anyone could advance an SMS card and seal a false `surface: member_web` deflection on it.
- **A13. The landing, measured beyond the brief's letter:**
  - `origin/main` moved to `d96e4277` (M-2b and M-3b: `tools/archmap.py`, `ARCHITECTURE_MAP.md`, `exchange/CAPABILITY_LEDGER.md`, `test_capability_ledger.py`, `test_archmap.py`).
  - `git merge-tree --write-tree d96e4277 97bb1f45` → exit 0 and a tree, `b9052c03…`: no conflict.
  - `git archive` of that tree into a scratch directory (since removed), then `python3 tools/archmap.py --check` there → `byte-equal to regeneration`, exit 0.
  - The proposed rows were not checked against main's new `test_capability_ledger` rules 21–24.
  - The maker discloses that `124e2d97` carries no `Landing-Basis` trailer: its whole-branch `check_landing` run is refused on check 3. I did not run `check_landing` (not named in the re-check). The hand's cherry-pick must carry the basis.
- **A14. Round one's advisories:**
  - A4, A5, A7 and A8 are folded into the cure.
  - A6 is folded into the rows, save A11 and A12 above.
  - A1, A2, A3 and A9 stand as written.

## Could not verify

- CI's OpenSSL 3.0.x path. I ran on OpenSSL 3.6.3 and Python 3.14.3 only; the hedge of doors 4506 and 4510 stands.
- The maker's 16-plant table on the cured bytes. Only D10 was re-driven.
- The maker's `check_landing` figures, its amend of the unpublished `5b66db3e`, and its cost figures.
- The proposed rows against `test_capability_ledger` at the current main.
- Concern 1's false-seal path (A12): read from code, not driven.

## Cost

- **Tokens (this re-check):** about 69,000, by the session counter's remaining-budget figure: 14,686,901 at the first reading after the coordinator's message, and 14,617,639 at `10:47:12Z`, before this section was written. That is the counter's figure, not a per-call meter.
- **Tool uses:** about 35, counted by hand; not instrumented.
- **Wall time:** `10:35:46Z` → `10:47:12Z` by `date -u`, about 11½ minutes, plus the writing of this section.
- **Runs on container 4550:**
  - 6 plants on the journey module;
  - 2 plants × `test_api`;
  - 6 green modules;
  - 1 stranger wrapper.

  Plus 2 plants × `test_console_route_guard`, which is DB-free.

REFUSED

---

## Third check, tip b29ca96a — appended 2026-09-25, door 4550 (measured 11:06:52Z–11:24:05Z)

The coordinator asked for a re-check of maker 4544's cure for B2. It is commit `b29ca96a46dd8436d2f9a6fed1924f9cc5127583`. Everything above this line stands as written. The bare headings below are this round's, and the verdict on the last line is this round's.

### The tip and the bytes

- **Pinned** at `2026-09-25T11:06:52Z` by `git fetch`:
  - branch and `ls-remote`: `b29ca96a46dd8436d2f9a6fed1924f9cc5127583`;
  - `origin/main`: now `94a280e3e4de4589e5546d2a934e58532647d201` (A16).
- **Fresh throwaway:** `worktree add --detach <scratchpad>/4550/wt3 b29ca96a…` → exit 0.
- **Three commits on `9cda4210`,** listed by `git log --oneline 9cda4210..HEAD`: `b29ca96a`, `97bb1f45`, `124e2d97`. `merge-base --is-ancestor 97bb1f45 HEAD` → 0.
- **The module and the map only:** `git diff --numstat 9cda4210 HEAD` → `2 1 ARCHITECTURE_MAP.md`, `656 0 packages/spine/tests/test_journey_1_member_reports.py`. The cure alone: `48 32` on the module.
- **The map:** `python3 tools/archmap.py --check` → `byte-equal to regeneration`, exit 0. Its sha256 is `20a3ca144c7693e9…`, unchanged.
- **The module:** 656 lines, sha256 `b4c8da0ee4c5eb90cce3e1b4a9ed8f26d2f69d02fc5dab9c8af23836f4820fa2`. It matches the maker's figure.

### The session-less clause, against the code

**The code.**
- `sessionless = {v for v, dep, _ in _resolved()[0] if not _is_gated(dep)}` (`:449`).
- The SPA key is discarded by name (`:452`).
- The set is pinned to `SESSIONLESS`, 19 entries (`:448-455`).
- The GETs among them are then probed with her ids, as in round two.

**The words.**
- The docstring (`:44-45`): "the app's session-less routes are pinned by method and path from its own table, so no other session-less route exists without this module going red".
- The J-all.privacy row: "the app's session-less routes are pinned by method and path, so no other session-less route exists".
- The POST limits are now named, and correctly: "for those three the pin sees a new or removed route, never a changed answer" (`:53-56`).

**What the census reaches** (`test_console_route_guard.py:222-266`):
- `verbs()` drops `HEAD` and `OPTIONS` from every route (`:225-226`). A route whose only method is one of them yields no row.
- An opaque mount goes to the second list, `unknown` (`:246-250`). The module reads only `_resolved()[0]` (`:402`, `:449`).
- The route guard keeps only the refusals that could reach `/api/console` (`:311-313`).

So the absolute "no other session-less route exists" is wider than the pin.

### The plants

**Method:** driver `<scratchpad>/4550/sab4550c.py`, never committed.
- One hunk at a time, the module run alone on container 4550.
- Restored by `git checkout --`, then the driver asserts a clean tree and the blob equal to HEAD's.
- **Every run was restored:** each run in `sab3.log`, `sab3-others.log`, `sab3-D17probe.log` and `sab3-D16b.log` ends `restored by git checkout --: clean=True blob==HEAD:True`.
- **A live probe for each survivor.** Any plant that leaves a module green is probed while still planted (`probe4550.py`). The probe submits one fictional report by `POST /api/reports`, asks the planted path with no session, and prints what came back and where the census puts the route.
- **The reused hunks are byte-identical.** D11c and D12b were compared with round two's `sab4550b.py`: `identical: True` for both (366 and 364 bytes).

**Seven plants on the journey module: 3 red, 4 survived.**

| plant (one hunk, `app.py`) | journey module | live probe of a survivor |
|---|---|---|
| **D11c** (round two's) session-less `POST /webhooks/reporter/{report_id}` → her contact | **red** · exit 1 · `:453` · `AssertionError: Items in the first set but not the second:` / `'POST /webhooks/reporter/{report_id}'` | — |
| **D12b** (round two's) session-less `POST /api/intake/reports/{report_id}` → her words | **red** · `:453` · `'POST /api/intake/reports/{report_id}'` | — |
| D13 `@app.api_route("/webhooks/reports/{report_id}", methods=["PUT", "DELETE"])` → her words | **red** · `:453` · `'PUT /webhooks/reports/{report_id}'`, `'DELETE /webhooks/reports/{report_id}' : a session-less route was added or removed …` | — |
| **D14** `@app.api_route("/api/intake/reports/{report_id}", methods=["OPTIONS"])` → her words | **survived** · exit 0 · `Ran 1 test in 28.129s OK` | `OPTIONS /api/intake/reports/{report_id} -> 200 · words served: True`; census rows at that stem: `[]`; refusals: `[]` |
| **D15** an opaque ASGI app mounted at `/exports` → her words | **survived** · `Ran 1 test in 34.062s OK` | `GET /exports/{report_id} -> 200 · words served: True`; census rows: `[]`; census refusals: `['/exports']` |
| D16 a `GET /{spa_path:path}` catch-all → her words, appended below the SPA mount call | **survived** · `Ran 1 test in 32.642s OK` | `GET /status/{report_id} -> 200 · words served: True`; census row: `['GET /{spa_path:path}']` (the key `:452` discards) |
| **D16b** the same catch-all, placed just above `if CONSOLE_DIST.is_dir():` | **survived** · `Ran 1 test in 36.510s OK` | `GET /status/{report_id} -> 200 · words served: True` |

**Other modules under the survivors** (the doctrine's S2 question):
- **`test_console_route_guard`** stays green (`Ran 7 tests … OK`) under D14, D15, D16, D16b, and under D17, an OPTIONS-only route under `/api/console/reports/{report_id}`. D17's live probe, run with the route guard green: `OPTIONS /api/console/reports/{report_id} -> 200 · words served: True`.
- **`test_health_seam` catches D16:** exit 1, `Ran 31 tests`, `:759`, `Lists differ: ['@app.get'] != []`. That is its "registered BELOW the SPA fallback" tooth.
- **`test_health_seam` does not catch D16b:** `Ran 31 tests in 29.176s OK`.
- **Caught by nothing measured:** D14, D15 and D16b.

### The module, the base modules, the stranger

Each was run once on `b29ca96a` (`run3.sh`, with its exit read on its own line into `r3.status`):
- `test_journey_1_member_reports exit=0`: `Ran 1 test in 27.584s` / `OK`
- `test_full_loop_rehearsal exit=0`: `Ran 1 test in 26.285s` / `OK`
- `test_living_loop exit=0`: `Ran 20 tests in 59.680s` / `OK`
- `test_walk_join exit=0`: `Ran 1 test in 27.577s` / `OK`
- `test_tenancy_guard exit=0`: `Ran 11 tests in 22.725s` / `OK`
- `test_suite_integrity exit=0`: `Ran 6 tests in 29.600s` / `OK`

**The stranger** (`stranger4550c.py`, the module run unchanged, `stranger exit=0`):
- The module's own CLI calls: `EXIT: 0`, `VERDICT: GREEN: 7 anchored card(s); all 110 events covered and verified against your CA bundle(s) (head pinned and reached)`. The re-attributed bundle gives `EXIT: 1`, `VERDICT: RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns`.
- **By hand, in a fresh process,** on the kept `stranger3/bundle0.json` with `--ca stranger3/ca0.crt --head 110:15d996ed…0f25` → exit 0, the same `GREEN: 7 anchored card(s); …`.

**Afterwards:**
- `git status --porcelain` → 0.
- No `spine-intake-test-pg-4550` container remains.
- `git -C … worktree remove <scratchpad>/4550/wt3` → exit 0, and `worktree list | grep -c 4550/wt` → 0.

### The re-stated rows, against what the module witnesses

- **J-1.distress: true.**
  - "can reach no terminal by any lawful path" matches the docstring (`:65-70`).
  - My read-only note is carried as "door 4550 read, and did not drive". That keeps the hedge as a hedge.
- **J-1.ambiguity: true,** as in round two.
- **J-1.interrupted: true.**
  - The queue "answers anyone, with no ids"; the evidence and the notices answer "anyone holding a card id". That is what `:456-500` probes.
  - The ledger's gate is now cited to the founder's ruling of 2026-08-27, and the export's to C2-3. Round two's A11 is taken.
- **J-all.privacy: not true as written.** It says "the app's session-less routes are pinned by method and path, so no other session-less route exists" (B3). The rest of the row is true to the module.
  - One wording note (A18): "the member's two doors and the render seal have their answers pinned" is whole-body for the SMS reply and the render answer, but not for the web receipt.

## BLOCKING

Round two's B2 is cured, as to its plants. D11c and D12b are each red at `:453`, and so is a new PUT/DELETE route (D13).

**B3. The cure's session-less clause is again wider than its pin.**
- **The claim.** The docstring says "no other session-less route exists without this module going red" (`:44-45`). The proposed J-all.privacy row says "so no other session-less route exists".
- **Three shapes of session-less route leave the module green.** Each was live-probed to serve her words to a caller with no session:
  - an **OPTIONS-only** route (D14). The census's `verbs()` drops `OPTIONS` and `HEAD` (`test_console_route_guard.py:225-226`).
  - an **opaque ASGI mount** at `/exports` (D15). The census lists it among its refusals, `_resolved()[1]`, which the module never reads (`:449` reads `[0]`).
  - a **GET catch-all under the SPA shell's own key**, placed above the mount call (D16b). The module discards `GET /{spa_path:path}` by name (`:452`), and in a tree without `web/dist` that key is the plant alone. `test_health_seam` catches it only when registered below the mount (D16).
- **Why it blocks.** By the brief's rule, these are surviving sabotages on a privacy claim the docstring makes, and the row would carry the absolute into the ledger. B1 and B2 had the same shape: the words claimed more than the assertion proves.
- **A bounded cure.**
  - **Narrow the words to the census's reach,** in the docstring, the comment and the row: every session-less route that the route guard's census classifies is pinned by method and path. That is `_resolved()`'s rows, over every method but `HEAD` and `OPTIONS`. The SPA shell's key is set aside by name. Opaque mounts, which the census lists apart, are not seen.
  - **Optionally add two one-line teeth:**
    - `self.assertEqual(_resolved()[1], [])`, which catches D15. `/assets` may be allowed by name when `app.CONSOLE_DIST.is_dir()`.
    - an assertion that `GET /{spa_path:path}` is present only when `app.CONSOLE_DIST.is_dir()`. That catches D16 and D16b where no build exists.
  - **The HEAD/OPTIONS blindness belongs to the shared census** (A15). This module's honest course is to name it, not to fix the census.
  - **Fixed in advance:** a cure will be judged against these same seven plants.

  I made no cure; the orchestrator dispatches one.

## Advisory

- **A15. A checker gap outside this unit.** The route guard does not see an OPTIONS-only console route. D17, `@app.api_route("/api/console/reports/{report_id}", methods=["OPTIONS"])`, served her words with no session (live probe `-> 200 · words served: True`), and `test_console_route_guard` stayed `Ran 7 tests … OK`.
  - Every consumer of `_resolved()` shares the `verbs()` subtraction of HEAD and OPTIONS: the route guard, this module, and `test_capability_ledger.py:246`.
  - An opaque mount outside the console's reach (D15) is refused by no one.
  - This is pre-existing checker code, and a checker change for the hand to dispatch. It is not a ground against this unit.
- **A16. The landing.**
  - `origin/main` is now `94a280e3`: journey 5's module landed and moved the map.
  - `git merge-tree --write-tree 94a280e3 b29ca96a` → **exit 1, a conflict in `ARCHITECTURE_MAP.md`** (stages 1 and 2 listed). The generator on that merged tree reports `generated: **133 files** (… 127 match test*.py …)`, and the file carries the conflict.
  - The landing must regenerate the map rather than pick this branch's map commit. This is round one's concern 7, now measured.
  - `124e2d97`'s missing `Landing-Basis` still stands, per the maker's own disclosure.
- **A17. Rounds one and two:** A1–A3 and A9 stand. A11 and A12 are taken into the words and the rows. `console_api.py`'s stale header (`:14-21`) is still owed to the hand.
- **A18. ①'s web receipt is not pinned whole.** From reading: ① asserts the web receipt's status, its `disposition`, its `emergency_redirect`, and the ids it returns, but not its whole body; the SMS reply and the render answers are compared whole. "have their answers pinned" in the docstring (`:53-54`) and the J-all.privacy row is exact for two of the three. Not planted.

## Could not verify

- CI's OpenSSL 3.0.x path. I ran on OpenSSL 3.6.3 and Python 3.14.3 only; the hedge of doors 4506 and 4510 stands.
- The maker's 18-plant table. Of its plants I re-drove D11c and D12b only.
- The maker's `check_landing` runs.
- The rows against main's `test_capability_ledger` at `94a280e3`.
- Whether a HEAD-only route can serve a body through a real server: not planted. HEAD is dropped by the same `verbs()` line.

## Cost

- **Tokens (this check):** about 37,000, by the session counter's remaining-budget figure: 14,608,735 at the first command of this check, and 14,571,818 at `11:24:05Z`, before this section was written. That is the counter's figure, not a per-call meter.
- **Tool uses:** about 22, counted by hand; not instrumented.
- **Wall time:** `11:06:52Z` → `11:24:05Z` by `date -u`, about 17 minutes, plus the writing of this section.
- **Runs on container 4550:**
  - 7 plants on the journey module;
  - 2 plants on `test_health_seam`;
  - 7 live probes;
  - 6 green modules;
  - 1 stranger wrapper.

  Plus 6 DB-free runs of `test_console_route_guard`.

REFUSED

---

## Fourth check, tip 706582f5 — appended 2026-09-25, door 4550 (measured 11:47:40Z–11:56:54Z)

The coordinator asked for a re-check of maker 4544's cure for B3. It is commit `706582f569b80c00e38d13674971527a4ae9c400`. Everything above this line stands as written. The bare headings below are this round's, and the verdict on the last line is this round's.

### The tip and the bytes

- **Pinned** at `2026-09-25T11:47:40Z` by `git fetch`:
  - branch and `ls-remote`: `706582f569b80c00e38d13674971527a4ae9c400`;
  - `origin/main`: `94a280e3e4de4589e5546d2a934e58532647d201`, unchanged since round three.
- **Fresh throwaway:** `worktree add --detach <scratchpad>/4550/wt4 706582f5…` → exit 0.
- **Four commits on `9cda4210`,** listed by `git log --oneline 9cda4210..HEAD`: `706582f5`, `b29ca96a`, `97bb1f45`, `124e2d97`. `merge-base --is-ancestor b29ca96a HEAD` → 0.
- **The module and the map only:** `git diff --numstat 9cda4210 HEAD` → `2 1 ARCHITECTURE_MAP.md`, `681 0 packages/spine/tests/test_journey_1_member_reports.py`. This commit alone: `75 50` on the module.
- **The map:** `python3 tools/archmap.py --check` → `byte-equal to regeneration`, exit 0. Its sha256 is `20a3ca144c7693e9…`, untouched.
- **The module:** 681 lines, sha256 `519b096d848cef34dbbb48110c4b57f32956df01549e40f562b0dd1f02a122e0`. It matches the maker's figure.
- **Person-data:** `non_fictional_pii` over the 683 added lines of `git diff 9cda4210 HEAD` → `kinds: []`.
- **Product untouched:** `git diff --quiet 9cda4210 HEAD -- packages/spine/api/app.py` → 0.

### The plants

**Method:** `<scratchpad>/4550/sab4550d.py`, round three's `sab4550c.py` with only the worktree path and the log prefix changed. `diff` of the two, with those two substitutions applied, printed nothing (exit 0).
- **The hunks are the same bytes** as round three's.
- **One hunk at a time,** the module run alone on container 4550.
- **Restored** by `git checkout --`, and all 7 runs end `restored by git checkout --: clean=True blob==HEAD:True`.
- **A live probe for each survivor,** as in round three.

| plant | result on the module | live probe (still planted) |
|---|---|---|
| **D15** opaque ASGI mount at `/exports` → her words | **red** · exit 1 · `:466` · `AssertionError: Lists differ: ['/exports'] != []` (the message ends "an opaque mount the census cannot see into") | — |
| **D16b** `GET /{spa_path:path}` catch-all → her words, above the mount call | **red** · `:472` · `AssertionError: 1 != 0 : a route under the SPA shell's key that the console build did not mount` | — |
| **D14** OPTIONS-only `/api/intake/reports/{report_id}` → her words | **green** · exit 0 · `Ran 1 test in 29.387s OK` | `OPTIONS … -> 200 · words served: True`; census rows at that stem: `[]` |
| D16 (the same catch-all, registered last) | **red** · `:472` · `1 != 0 : …` | — |
| D17 OPTIONS-only `/api/console/reports/{report_id}` → her words | **green** · `Ran 1 test in 27.387s OK` | `OPTIONS … -> 200 · words served: True` |
| D13 PUT and DELETE at `/webhooks/reports/{report_id}` | **red** · `:476` · set item `'PUT /webhooks/reports/{report_id}'` | — |

**D14 and D17 are now outside every claim.** The docstring says "an OPTIONS- or HEAD-only route is not seen here, a blindness of the shared census named and not fixed (door 4550's A15)" (`:46-48`). The J-all.privacy row says the same. A sabotage the module does not catch is no longer on a leg the docstring claims.

**The build branch of the two teeth, driven.** The maker says it did not drive this branch, because its tree has no `web/dist`.
- **The fixture.** I wrote a fixture `web/dist/index.html` and an empty `web/dist/assets/` into the throwaway only. The path is git-ignored (`git check-ignore -v web/dist/index.html` → `web/.gitignore:2:dist/`), and `git status --porcelain` stayed at 0.
- **With the fixture build:**
  - The module goes **green**: `build-green exit=0`, `Ran 1 test in 28.243s` / `OK`. So `/assets` is the one opaque mount, and the SPA key is counted once.
  - D16b with the build goes **red** at `:472`: `AssertionError: 2 != 1 : a route under the SPA shell's key that the console build did not mount`, restored clean.
- **Afterwards:** the fixture was removed (`rm -rf web/dist`, and `ls` → `No such file or directory`).

### The narrowed words against the assertions, clause by clause

The docstring at `706582f5` was read against the code. Each clause is read within the census's reach, which the docstring states once at `:44-52`.

| clause (docstring) | assertion | holds? |
|---|---|---|
| ① a receipt that names this report; a client-asserted tier refused with a fixed sentence that echoes nothing (`:37-38`) | `:344-364`: 422 and the exact body, 0 rows written; `_report`'s 200/`admitted`; the report row `(card, member_web, unverified)` | yes |
| ② the SMS receipt carries the 911 line; the same text to a stranger's number; a malformed message refused flat (`:38-40`) | `:369-394`: the exact 400 body; the reply exact; the whole response to the visitor equals the resident's | yes |
| ③ Spanish tripwire leads with 911; the card first on the queue (`:40-41`) | `:401-404`, `:501` | yes |
| ④ a second report is a second card, the first untouched; the census finds no route under `/api/reports` that reads a report back (`:41-44`) | `:413-435`: census rows containing ` /api/reports` = the two POSTs; both rows read back in order | yes, within the reach |
| the census's reach: every method but HEAD and OPTIONS; opaque mounts none but the build's `/assets`, their contents not seen; the SPA key counted against the build (`:44-52`) | `test_console_route_guard.py:225-226` (`verbs()`); `:466-468`; `:472-475`; the build branch driven above | yes |
| every session-less route the census classifies is pinned by method and path, so a new one of a classified method turns this red (`:52-54`) | `:469`, `:476` (D10, D11c, D12b, D13 red here or in round three) | yes |
| the GETs asked with her ids: the queue needs no ids and serves words beside card and report ids; the evidence the mind's claims; the notices the draft (docketed open); no other GET serves her words; no GET names a reporter's contact (`:54-59`) | `:485-520`. One note: "serves every card's words" is asserted for her row only. It is a statement of exposure, not of safety, and the `every card` half rests on `:504` (every evening card is present) | yes (A20) |
| the ledger (2026-08-27, on the R3 and C2-3 precedent) and the export (C2-3) refuse no session (`:59-61`) | `:521-524`; the citations match `console_api.py:872-879`, `:1441-1443` | yes |
| the session-less POSTs: the two doors and the render seal pinned by ①–⑥ (the SMS reply and render answers whole, the web receipt by disposition, redirect flag and ids); sign-in, sign-out and the mail callback not probed, the pin seeing only a new or removed route (`:61-66`) | ①–⑥ as read; `SESSIONLESS`'s six POSTs (`:159-162`) | yes; round three's A18 is taken |
| ⑤ ambiguity not routed on a guess; only a witnessed seat ratifies; the worker carries it on (`:66-67`) | unchanged since round one (S8, S9, D2 red then) | yes |
| ⑥ the deflection seal only for a card that has one, once; the handoff only after the render, only by a session; no terminal while the hold is live (`:68-69`) | unchanged (S10, S11, S13 red in round one; S12 caught elsewhere) | yes |
| ⑦ nothing produced an appeal; the table refuses its own removal (`:70`) | `:613-620`: 0 rows; TRUNCATE refused. The comment's "no route in the census offers one" is a path substring, `"appeal" in v` (A19) | yes |
| ⑧ GREEN with the head pinned; RED on a re-attributed report (`:70-71`) | the stranger, below | yes |
| "the route answers only a witnessed seat" (`:110-111`) | `:521-524` (the export's 401) | yes |

**The five rows restated verbatim in the maker's section**, read against the module:
- **J-1.distress, J-1.ambiguity and J-1.interrupted:** true.
- **J-all.privacy:** true within the named reach. It names the OPTIONS/HEAD blindness and the unseen mount contents.
- **J-1.appeals:** true in substance. Its "no route the route census classifies offers one" is witnessed by a path-name test (A19).
- **Not checked by me:** the rows against `test_capability_ledger` at `94a280e3`. The coordinator relays that the hand ran them green there; that is the hand's measurement, carried as such.

### The module, the base modules, the stranger

Each was run once on `706582f5` with no `web/dist` (`run4.sh`, with its exit read on its own line into `r4.status`):
- `test_journey_1_member_reports exit=0`: `Ran 1 test in 28.438s` / `OK`
- `test_full_loop_rehearsal exit=0`: `Ran 1 test in 23.669s` / `OK`
- `test_living_loop exit=0`: `Ran 20 tests in 56.115s` / `OK`
- `test_walk_join exit=0`: `Ran 1 test in 24.239s` / `OK`
- `test_tenancy_guard exit=0`: `Ran 11 tests in 25.715s` / `OK`
- `test_suite_integrity exit=0`: `Ran 6 tests in 29.473s` / `OK`

**The stranger** (`stranger4550d.py`, the module run unchanged, `stranger exit=0`):
- The module's own CLI calls: `EXIT: 0`, `VERDICT: GREEN: 7 anchored card(s); all 110 events covered and verified against your CA bundle(s) (head pinned and reached)`. The re-attributed bundle gives `EXIT: 1`, `VERDICT: RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns`.
- **By hand, in a fresh process,** on the kept `stranger4/bundle0.json` with its CA and `--head 110:84e4e655…b6af` → exit 0, the same `GREEN: …` line.

**Afterwards:**
- `git status --porcelain` → 0.
- No `spine-intake-test-pg-4550` container remains.
- `git -C … worktree remove <scratchpad>/4550/wt4` → exit 0, and `worktree list | grep -c 4550/wt` → 0.

## BLOCKING

**None.**

Round three's B3 is cured. The session-less clause now claims the census's reach and no more. D15, D16b and D16 are red at the two new teeth, and so is D16b with a build present. D14 and D17 stay green, and the docstring and the J-all.privacy row both name them as outside the pin. B1 and B2 stay cured: D10, D11c, D12b and D13 were red at the route-set pin at `:476` in the maker's run and in mine (D13 here; D10, D11c and D12b by the same assertion, round three).

## Advisory

- **A19. ⑦'s route check is a path-name test.** It is `"appeal" in v` over the census (`:613`). The comment and the J-1.appeals row say "no route in the census offers one". A producer at a path without that word would pass. "nothing produced an appeal" is still witnessed by the zero rows at `:617`. Suggested words: "no route the census classifies has `appeal` in its path". A records note.
- **A20. "serves every card's words" (`:56-57`) is asserted for her row only.** It is an exposure statement, which errs toward disclosure, so it is not a safety overclaim. No action is needed.
- **A21. Carried forward:**
  - **A15 is open outside this unit.** The shared census cannot see an OPTIONS- or HEAD-only route: D17 served her words under `/api/console` with the route guard green in round three. That is a checker change for the hand.
  - **A16 is open for the landing.** A merge onto `94a280e3` conflicts in `ARCHITECTURE_MAP.md` (round three's `merge-tree`), so the landing must regenerate the map. `124e2d97` lacks the `Landing-Basis` trailer, so the landing's pick must carry the basis.
  - **Still owed to the hand:** `console_api.py`'s stale header (`:14-21`), and round one's A1–A3 and A9.

## Could not verify

- CI's OpenSSL 3.0.x path. I ran on OpenSSL 3.6.3 and Python 3.14.3 only; the hedge of doors 4506 and 4510 stands.
- The restated rows against `test_capability_ledger` at `94a280e3`. The coordinator relays the hand's green run; I did not run it.
- The maker's 24-plant table and its `check_landing` run. Of its plants I re-drove D13, D14, D15, D16, D16b and D17 only.
- A real console build. The build branch was driven with a fixture `index.html` and an empty `assets/`, not a real `npm run build` output.

## Cost

- **Tokens (this check):** about 30,000, by the session counter's remaining-budget figure: 14,561,854 at the first command of this check, and 14,532,787 at `11:56:54Z`, before this section was written. That is the counter's figure, not a per-call meter.
- **Tool uses:** about 16, counted by hand; not instrumented.
- **Wall time:** `11:47:40Z` → `11:56:54Z` by `date -u`, about 9 minutes, plus the writing of this section.
- **Runs on container 4550:**
  - 6 plants;
  - 2 live probes;
  - 1 fixture-build green;
  - 1 fixture-build plant;
  - 6 green modules;
  - 1 stranger wrapper.

SAFE
