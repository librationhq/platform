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
