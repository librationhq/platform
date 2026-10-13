*Saved verbatim by the orchestrating hand from door 5064's round-6 SubagentHandback message (DOOR-APPEALS-b round 6: the ruling-64(b)/123 door over the appeals' round 7); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:20 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5064, round 6: ruling-64(b) and ruling-123 second door over the appeals' round 7, `39f4e7ac6..82fb510fa` (`claude/appeals-recut-4976`)

I am worker 5064, report-only. I built none of this and edited, committed, pushed and fetched nothing in W or any repository. Writes went only to my exports and `<scratchpad>/5064/r6/`. Clock (`date`, IST): started Tue Oct 13 07:40:09, closed 08:02:47.

**Verdict: REFUSED, on one blocking finding (B1); RULING 123: NO.**
- **The refusal.** The new receipt-page form lets an emergency contest through without the 911 deflection and its seal, so no sweep takes the card and no human is paged. In a flood it files a queued contest and answers with her page unchanged, as if nothing was sent. The other contest path refuses both. This is my round-1 B2, reopened on a new surface.
- **The re-binding.** Journey 1's re-binding is sound: it binds only bytes I read, and journey 1's instrument is not weakened. The refusal rests on product code, not on journey 1.

## Opening (measured)
- **W at start and close:** HEAD `82fb510fad456d3328b6b7ebb9b5008cd68efd02`, porcelain 0 lines.
- **The round:** 10 commits and 10 files; numstat totals +466 −22. 0 changed paths are walled.
- **Containers named 5064:** 0 at start and 0 at close.
- **Exports**, each `git archive … -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!**/.env'`:
  - `82fb510fa` (the tip) and `39f4e7ac6` (round 6). `ls …/sheets` answered "No such file" for both.
  - An indexed copy of the tip: 1,781 files, which is 1,824 tracked minus 43 walled, and 0 walled names.
- **Close:** all of it is deleted (`ls` answers "No such file or directory").
- **Read whole:** the maker's round-7 report, my round 5, rulings 259, 261 and 263, every round-7 diff, the register's 115 added lines, and the new `exchange/SHEET-DRAFTS.md`.
- **No receipt printed:** across my 24 logs this round, the count of 43-character receipt-shaped runs is **0**.

## 1. Ruling 123: the re-binding of journey 1
- **Refusal first.** I put `39f4e7ac6`'s `tools/stranger_sources.json` over the tip's bytes and ran `tools/stranger.py::check_source` at 07:40:43: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- **Then pass.** I restored the tip's contract (`cmp` 0) and ran it at 07:40:43: `PASS: 14 files, required_ids 6 reviewed_base ac26388c`.
- **The contract** moves one line: journey 1, `8597d395…` → `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d`.
  - My `shasum` agrees, at 71,060 bytes.
  - The Python bytes are unchanged since `f3c93c7c1` (`diff --quiet` rc=0).
  - Journey 5 does not move.
- **Journey 1's delta, read whole (+44 −7):**
  - docstring words, with the old count struck;
  - `POST /r/{receipt}` added to `SESSIONLESS` (23 → 24);
  - `_page_html` writes the form out literally, never taken from the renderer, right after a sentence equal to D12 plus its mark;
  - the answered page's expected words gain the should-have-been sentence;
  - the appeal page's expected words take the outcome sentence and `door.ANYONE_WITH_THE_APPEAL_LINK`.
- **Assertion count, by my own AST walk:** 123 → 123, with **no assertion's source changed** (removed: none; added: none). That confirms the maker's claim.
- **Leak shapes at the new pages** (journey 1, each restored, `cmp` 0):

| shape | result |
|---|---|
| L1, the card id hidden on contested pages | **RED** at `:1045` via `shown` `:842` |
| L2, the hex id | **RED** at `:847`: `"…</p><i hidden>b21b1787… != …</p><p>You do not need…"` |
| L3, an `X-Appeal` header on the appeal page | **RED** at `:1111` (header lists differ) |
| L4, a hidden appeal id on the appeal page | **RED** at `:1108` |
| W7, her receipt leaked into contested pages | **RED** at `shown` `:834`: `True is not false : her status page once she has contested it carries her receipt` |
| F3, a hidden form field carrying her receipt | **RED** at `:657`: `True is not false : her receipt page carries her receipt` |
| F3b, a hidden form field carrying her report id | **RED** at `:665` (her report id found in the page) |
| F4, the form on an appeal's own page | **RED** at `:1108`: `"…</p><form method=post><label for=why>…" != "…</p><p><small>DRAFT, not locked</small></p></body></html>"` |

**Is the instrument weakened? NO.** The census grows by exactly the new route, the form's expected bytes are written in the test, and no assertion changed. Every shape MB-1's doors refused, and both new form shapes, turn journey 1 red.

**RULING 123: NO.** Journey 1's re-binding to `75407260…` binds only bytes I read whole, and it weakens no check. Condition 1, the ordinary signature, is door 5063's.

## 2. The form route's bypasses (`drive_form.py`, at the tip; it printed no receipt)

| case | result |
|---|---|
| (a) an unsigned receipt, with `_conn` patched to raise | refused byte for byte (True): no connection opened. Her own receipt under the same patch: status 500, which is my patch's `RuntimeError`, proving the order. |
| (b) her report id under another report's MAC half | refused (True), rows unchanged (True) |
| a receipt on a real campus | refused and nothing written (witnessed: `test_a_RECEIPT_PAGE_contest_is_REFUSED…`; **C1**, `_proved` ignoring the flag, turns it red on rows, `[(43,)] != [(42,)]`) |
| (d) refused words: empty, blank, 25,000 characters, a NUL | each 422, her page unchanged (True), rows unchanged (True), no description stored. **No witness pins any of this** (A1). |
| a second calm contest | collapses (witnessed) |
| (f) an emergency contest on a `closed` card | 200, card stays `('closed_not_campus', 'none')` |
| a stale link | receipts never expire (MB-1's F-6). A contest after a record-expired answer opens a new appeal, as the JSON door does. By reading. |
| (g) a POST to an appeal's own receipt | refused byte for byte (True), rows unchanged. A 404, not a 405. |
| (j) what a calm contest writes | appeals +1, staging +2, cards 0, reports 0, overflow 0; rows holding her receipt (appeals, staging, content keys): `(0, 0, 0)`. The receipt is never persisted. |
| (h) an emergency contest from her page, open window | status 200, the standing 911 line first (True), **no §5.8 heading**, card overlay `engaged`, **deflection seals 0**. After one sweep the form's card is **not taken** (False); the page path's card (JSON contest plus render seal) **is** taken (True). See B1. |
| (i) an emergency contest from her page, full window | status 200, **page says nothing of a queue** (False), overflow +1. The JSON door answers `queued True` for the same contest. See B1. |

## 3. Ruling 263's sentences, as a bypass question

| id | sabotage | witness run | result |
|---|---|---|---|
| S263a | a fifth outcome added to `OUTCOMES` with no sentence | test_member_door | **RED**: M6, "Items in the second set but not the first" |
| S263b | the seat's typed reason put into `_said` | test_appeals | **RED**: all four subtests and the two-people witness, e.g. `(200,[118 chars] The notice missed the second floor. DRAFT — not seated') != (200,[118 chars] The person who checked found…` |
| S263c | every outcome shows the covered sentence | test_appeals | **RED**: three subtests (should_have_been, correctly_not_covered, record_expired) and the two-people witness. The maker's three-subtest bite is reproduced. |

## 4. Rulings 64(b)/89

| module | my count | maker's count | removed | added |
|---|---|---|---|---|
| test_appeals | 163 → 178 | 161 → 176 | 3, re-pinned | 18 |
| test_member_door | 55 → 56 | 54 → 55 | none | 1: M6's `set(WHY_NOT) == set(OUTCOMES)` |
| journey 1 | 123 → 123 | 123 → 123 | none | none |

- My walk counts a few more site kinds than the maker's, which explains the constant offset; both counts agree on every removal and addition.
- **test_appeals' three re-pins:**
  - the four-answers `(status, shown[2])`;
  - the four-answers `_whole`;
  - the two-people witness's line for ana.
  - All three gain the outcome's why-not sentence. It is the same promise made stricter, and it sits beside a new "no other outcome's sentence" check.
- **Registered.** All three re-pins are in the round-7 note with before → after. The count slip ("eleven" → 9) is corrected by an appended line.
- **The register.**
  - Append-only: numstat `115 0`, no commit removes a line.
  - MB-1's register (221,639 bytes) and round 6's (279,282 bytes) are byte prefixes of the tip's (`cmp` 0, 0).
  - 5063's round-4 condition is quoted **verbatim** (`grep -c -F` of the whole sentence = 1), with its answer dated: ruling 263's sentences, under the mark until the founder locks them.
  - The emergency ceiling is named in the note.
- **The revert order.** The 10-commit list equals `rev-list 39f4e7ac6..82fb510fa` newest first (diff rc=0), and round 6's twelve are now in full.

## 5. Modules (`SPINE_TEST_WORKER=5064`, one per call)

| module | result |
|---|---|
| test_appeals | `Ran 38 tests in 64.094s` / OK |
| test_member_door | `Ran 6 tests in 25.811s` / OK |
| test_journey_1_member_reports | `Ran 1 test in 36.441s` / OK |
| test_journey_5_verifier_establishes | `Ran 1 test in 24.577s` / OK |
| test_deflection_channel (the maker did not run it) | `Ran 12 tests in 22.354s` / OK |
| test_suite_integrity | `Ran 6 tests in 43.554s` / OK |
| test_fictional_register (indexed copy) | `Ran 13 tests in 12.734s` / OK |
| test_stranger (indexed copy) | `Ran 34 tests in 5.350s` / OK |
| test_capability_ledger (indexed copy) | `FAILED (failures=1)`; its one distinct refusal is `J-1.outsider: route GET /api/reports/{report_id} is not in the app's served routes` (MB-1's by-design red) |

- **archmap:** "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" (exit 0).
- **The person-data guard** (`pii.non_fictional_pii`, path by path, no exemption) over `39f4e7ac6..82fb510fa`: 10 paths, **466 added lines**, findings `[]`.

## BLOCKING
**B1. The receipt page's contest route (`b1caea522`, `api/app.py::report_contest` / `_contest_from_page`) answers an emergency contest without the §5.8 deflection and its seal, and answers a queued one as if nothing were filed. The other contest path enforces both, so this is a check the new path skips.**

- **(h), measured at the tip, open window.**
  - `POST /r/{receipt}` with "Someone is trapped in the fictional form hall lift." gives 200 with her page. Its first line is the standing 911 safety line, but it has no "If someone may be in danger, call 911 now" deflection.
  - Her card goes to `engaged` with **0** `redirect.deflection_sealed` events.
  - After a sweep, the card is **not taken**: no episode and no page.
  - The same contest through the JSON door, followed by the page's render seal (the path my round-1 B2 cure made), **is** taken.
- **(i), full window.** The same route files the alarm (overflow +1) and answers 200 with her page, which says nothing of a queue. The JSON door answers `queued`, with `emergency_redirect: True`, for the same contest.
- **What it breaks.**
  - Without (i), the queued answer contradicts the damper's own law that a queued submission is owed an honest "received, not yet processed", which "the surface must say".
  - Without (h), this is the shape I blocked in round 1 (B2): an emergency written into a contest reaches neither the deflection nor, by machine, any human.
  - Ruling 261's link is likely the main way she contests after a disposition, so this surface is not marginal.
- **What this does not establish.**
  - The maker names (h) as a `ponytail:` ceiling (`receipt_door.py` docstring; the round-7 note's "Not done"). The maker places it in ruling 246's lane until J6's pass 1c lands, which I have not driven. Ruling 246's lane covers a render that failed (a closed tab, a crash), not one the route never makes.
  - (i)'s silence is not named.
  - A real browser was not used.
- **Why it blocks.** The charge is "does this let something through that the old instrument refused?" Through the SPA contest, an emergency is deflected, sealed and discovered by the sweep; through the new form it is none of those. Naming a ceiling does not close a reopened blocking class (door 5050's B1 and my round-1 B1 were refused with their legs named).
- **The cure is the hand's to choose.** One option: when the tripwire fires, answer with the §5.8 deflection, sealing at that render as the SPA's callback does, and answer a queued contest with the queued page. This door commissions nothing.

## Advisory
- **A1. F1 passes green: the form route's own validation (`ReportIn`: length ≤ 20,000 characters, storable text) and its 422 answer have no witness.**
  - Under F1 (the route files `why` even when `ReportIn` refuses it), a 25,000-character contest is **stored permanently** (0112), with longest description 25000, while her page answers 422. test_appeals: `Ran 38 … OK`.
  - The damper's `_validate` still stops blank text.
- **A2. Properties I established by driving the route, with no witness behind them** (rows a, b and g of item 2):
  - an unsigned receipt refused before any connection;
  - a mixed-MAC receipt refused;
  - a POST to an appeal's receipt refused byte for byte and writing nothing.
- **A3. The modules the maker did not run pass.** test_deflection_channel `Ran 12 … OK`; test_capability_ledger shows only its one by-design red.
- **A4. A mapping for the hand to confirm.** Ruling 263's option text ("record expired, should have been, held, answered") is mapped onto the four code outcomes, with held and unheld kept as the pre-answer states. The maker flagged this, and it belongs to the founder's weekly lock.

## Could not verify
- **Ruling 123's condition 1:** door 5063's signature over `75407260…`, and the founder's digest.
- **J6's pass 1c:** whether it would take the form's engaged card. It is unlanded and was not driven.
- **Other oracles:** CI's Python 3.12 (everything here ran on 3.14.3), the full oracle, a real `tools/stranger.py` replay, and a real browser. No web file moved this round, so I did not run vitest.

REFUSED
