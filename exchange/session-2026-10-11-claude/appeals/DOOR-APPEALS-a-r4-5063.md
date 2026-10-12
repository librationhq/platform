*Saved verbatim by the orchestrating hand from door 5063's round-4 SubagentHandback message (DOOR-APPEALS-a round 4: the ordinary door over the appeals' re-cut onto MB-1, `db89321a7..3a45ca946` on `claude/appeals-recut-4976`, signing journeys 1 and 5; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:51 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5063, round 4: ordinary door over the appeals' re-cut onto MB-1 (`db89321a7..3a45ca946`, branch `claude/appeals-recut-4976`)

Worker 5063, report-only. I built none of this. I edited, committed, pushed and fetched nothing, ran no `gh` and no gate, and touched neither H nor another worker's container. All writes went under `<scratchpad>/5063/r4/`. Times are IST from `date`: I started at 13:18:38 and closed at 13:48:25 on Mon Oct 12 2026.

**Verdict: SAFE. No blocking finding.**
- The re-cut is mechanically what the maker says it is.
- Every point of my round-3 item 7 is answered against the bytes. Six sabotages of the new behaviour each turn red.
- I sign both re-bound files (item 3).
- The member-facing narrowing is lawful as the provisional reading, but it is not neutral (item 4, A1).

## Measured opening and close

- **W:** HEAD `3a45ca946df4d8a251a0fc5c7f22ca3f5be668c1` on `claude/appeals-recut-4976` at 13:18:38 and at 13:48:25. `status --porcelain --ignored` printed 0 lines at both times.
- **The base:** `db89321a7` is an ancestor. `rev-list --count db89321a7..3a45ca946` gives 46. `diff --shortstat` gives `26 files changed, 3048 insertions(+), 94 deletions(-)`. Walled paths in the file list: 0.
- **Containers named 5063:** 0 at the start and 0 at the close. Journey 4 and the other runs left one, which I removed with `docker rm -f -v`.
- **The export:**
  - `git archive 3a45ca946` excluding `sheets`, both lanes, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`: 0 walled names, 1,780 files.
  - The sha256 manifest at the close shows 0 non-OK files. Every sabotage was restored from `git show 3a45ca946:<path>`, and `cmp` gave rc=0 each time.
  - Journey 4's subprocess wrote 69 `.pyc` files into the export (13:47:15–16, inside that run), and they went with it.
  - The three ls-files modules ran on an indexed copy (`git init` plus `add -A`, 1,780 entries) without the walled paths.
- **Close:** the export, the indexed copy and the tar are deleted. The logs and scripts stay in `s/`.
- **Disclosures:**
  - `npm ci` downloaded the locked packages from the registry.
  - No search printed a walled line, and no credential was printed.

## Mandate, item by item

**1. The re-cut, mechanically.**
- **The `-x` lines:** for all 37 picks they name the originals in order (`rev-list a2eed0dfb..f18b868ee` against the parsed lines of `db89321a7..4fcc2dec9`: 37 match, 0 mismatched).
- **`git range-diff a2eed0dfb..f18b868ee db89321a7..4fcc2dec9`** marks all 37 pairs `!`, because every message gained its `-x` line. Classified section by section:
  - **29** differ by the `-x` line only.
  - **5 differ in their diff, and they are exactly the five named resolutions:**
    - `728997bf7`: app.py 65 lines, journey 1 34, map 8;
    - `4ecae6f17`: register 8, contract 5;
    - `df96856de`: contract 10, register 1;
    - `af527f432`: map 4;
    - `f27ba4ae4`: its whole `app.py` hunk dropped, 23 lines, which was the deleted read's docstring.
  - **3 more differ only in the surrounding context lines, not in any line they add or remove:** `af0e3dca2` (MB-1's `create_report` minting tail), `afe4e0e9c` and `27ad4c019` (MB-1's `receipt` field in `ReportPage.tsx`).
- **MB-1's deletions stay deleted:**
  - At the tip, `app.py` has no `ReportReadOut` and no `GET /api/reports/{report_id}`. `GET /r/{receipt}` is at `:564`.
  - `REENTERED_TRIAGE` is where MB-1 moved it (`receipt_door.py:94`).
  - `test_capability_ledger`'s only refusal is that the deleted route is absent.
- **`intake.py`:** `git diff --quiet db89321a7 3a45ca946 -- packages/spine/intake/intake.py` gives rc=0, byte for byte MB-1's.
- **MB-1's other files that moved:** `app.py`, `receipt_door.py`, `test_member_door.py`, `test_disposition_preflight.py` and `ReportPage.tsx`. Each change comes either from a pick whose diff equals its original, or from a 5b commit that says so (`a896d82fd`, `b0d89b152`, `81dc11280`, `ba866e60d`, `973302ce1`). No migration from 0001 to 0128 moved; the only migration is the added 0129.

**2. My item 7, against the bytes.** Driven through `TestClient(app)` on a fresh 5063 database (`drive.py`, `drive2.py`), with fictional data only.
- **Every refusal is the receipt door's own 404,** with the same bytes and the same full header set as `GET /r/<43 A's>`, and the deltas (appeals, staging, cards, overflow) are `(0, 0, 0, 0)`. The cases:
  - her report id given as the receipt;
  - an unsigned 43-character string;
  - another campus's key over her report;
  - this key over no report;
  - this key over her report under `APPEAL_DOMAIN`;
  - an insider-computed receipt over a report on a campus that is not fictional;
  - on a full window, three anchored **alarms** (her id, over no report, unsigned): each the same 404, delta `(0, 0)`, nothing queued.
- **Her page:**
  - The first line after the title is `You said this was wrong. A named human holds that. DRAFT — not seated`.
  - It comes ahead of every row: I rendered all 9 status keys plus `returned`, and the contest is at index 2 each time, with `REENTERED_TRIAGE` at 3.
  - No seat handle appears. There is 1 `DRAFT, not locked` and 4 `NOT_SEATED`. The headers are `cache-control, content-length, content-type, referrer-policy, x-content-type-options`.
- **The four answers:** each page reads `…Answered: <outcome>.`. Record-expired cites `retention/v0:notice-delivery (fictional)`, and no page carries an ISO date. The reason is absent from the page and sealed on `appeal.answered`, 4 of 4.
- **The queued alarm:** `queued`, redirect True, no receipt in the reply. The one queued row carries her report id and 0 copies of her receipt.
- **Un-anchored:**
  - Ana opened and was handed a receipt.
  - Ben, with identical words, got his own appeal on the same card and a distinct receipt.
  - Ana's later claim collapsed, and the collapse was handed no receipt.
  - After ana's answer, ben's page still reads contested.
  - Cross-domain receipts are refused in both directions.
  - A queued un-anchored appeal got no receipt and no id.
  - The UNHELD sentence holds (`test_NOBODY…` passes).
- **`test_a_report_given_NO_RECEIPT…`'s new meaning is true.** The only minting sites are `app.py:712` (an admitted report) and `:769` (an opened un-anchored appeal); no other product file calls `receipt_door.token`.
  - The SMS reply is witnessed (`assertNotIn("receipt", texted.json())`).
  - The drained leg's assertion is weak: `intake_report` never minted in any version.
- **`report_door` and the console sentence:** true of the API. See A3 for the surface.
- **Sabotages,** each restored with `cmp` 0, and 0 receipt-shaped strings in any of their logs:

| id | sabotage | witness | result |
|---|---|---|---|
| T1 | `_proved`'s `AND t.synthetic` dropped | NOT_FICTIONAL | RED `[(200, …appealed…)] != [(404, <!doctype…>)]` |
| T2 | contest printed last (`said.append`) | test_appeals | RED, 6 failures (FOUR answers ×4, DIFFERENT report, never ANOTHER's card) |
| T3 | a receipt minted on a collapse | TWO_PEOPLE | RED "a collapse handed out the open appeal's receipt" |
| T4 | one prefix for both receipt kinds | TWO_PEOPLE | RED `(404, …) != (200, …)` |
| T5 | the seat's reason appended to her page | FOUR answers; journey 1 | RED ×4; journey 1 RED |
| T6 | the anchored refusal without `_PAGE_HEADERS` | GUESS; journey 1 | RED (headers differ), both |

**3. Ruling 123, condition 1.**
- **Journey 1:**
  - sha256 `d4d558be6f9c6d4ef462a914adf5758c3c45655c133287dbec181ffc33623c38`, 67,843 bytes. At `db89321a7` it is `3daaecf5…`, which door 5087 signed.
  - I read the whole delta (+174 −15, from `728997bf7`, `af0e3dca2`, `f1af8d9e4` and `91995da1c`) and ⑦ and ⑧ whole.
  - Assertion sites go 102 → 119. 3 are removed, all quoted in entry 32: the served-routes list, `{wren, fire}` → `{…, bare}`, and the count with a message. 20 are added.
  - The two stranger probes compare `(status, text, sorted headers)` with `nowhere = GET /r/<43 A's>`.
  - Each page is checked through `shown` (bytes and headers) or `_page_html` / `_page_headers`.
  - The census of the two gated routes, the three seals on `fire`, `bare`'s exact three, and the TRUNCATE refusal are all carried.
  - The emergency hold is still unwitnessed (5051's A2). The contest's "smoke" trips the wire on a `handoff_confirmed` card, and nothing asserts its overlay.
  - The module passes. T5 and T6 turn it red.
- **The contract:**
  - Only journeys 1 and 5 move against MB-1's.
  - All 14 bound files hash to their entries at the tip.
  - `check_source` over the indexed tip: PASS. With MB-1's contract laid over the tip's bytes: `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`. Restored (`cmp` 0): PASS.
- **Journey 5** (your addition): I read it whole at the tip. Against MB-1's base its change is docstring only: code with docstrings stripped is equal (True), and assertion sites go 36 → 36. sha256 `01591afc7dd4af6929c1535fca92eef0781a8c496b18ec9b4c17df0dd4ed9abb`. Its new sentence ("journey 1's ⑦ walks it into the chain its stranger verifies; this journey walks none") is true of the tip. The module passes.

**I sign `packages/spine/tests/test_journey_1_member_reports.py`'s bytes at `d4d558be6f9c6d4ef462a914adf5758c3c45655c133287dbec181ffc33623c38` on this base (`db89321a7`, tip `3a45ca946`).**

**I sign `packages/spine/tests/test_journey_5_verifier_establishes.py`'s bytes at `01591afc7dd4af6929c1535fca92eef0781a8c496b18ec9b4c17df0dd4ed9abb` on this base.**

Both signatures hold on this base only. Whichever of this unit and EM-1 lands second owes a door on the resolved bytes.

**4. The member-facing narrowing: lawful as the provisional reading, advisory, not blocking.**
- **What she is owed.** The covenant gives her a question: *"was I covered, and why not?"*, and says "none of our verdicts stands secret or unanswerable" (`1_Vision.md:80`).
- **What her page now says.** It answers the first half in the hand's words. It carries a "why" only where the outcome is one: record-expired's policy, and should-have-been's "a correction follows". I drove all four outcomes: the reason is off her page and sealed on `appeal.answered` each time, and the seat's read keeps it. Nothing is secret in the record, but on the one surface she has, "why not" goes unanswered.
- **Why I do not block:**
  - A seat's free-typed text on a member page would be words neither drafted by the hand nor seated by him (ruling 69: "The words themselves remain his and only his"; ruling 144 as the hand reads it).
  - Such text can carry a third person's data that no guard reads (5087's A1: the register checks only email addresses and telephone numbers).
  - Main shows her no contest at all, so relative to main nothing is taken away.
  - He has been asked (item 38's addendum of 13:14), and either answer is a words-only round.
- **The condition I attach** (rulings 101 and 198: a narrowing of what a person is shown waits for his word): until he answers, no record (ledger row, landing body, digest) may say her page answers "why not". J-1.appeals' evidence should read "outcome shown; reason sealed, not shown".

**5. The doubled mark (`973302ce1`).**
- `a11y.test.tsx` is unchanged from MB-1 (`diff --quiet` rc=0). W1's three cases pass ("…marked, with no id", "…no link and no mark", W1b).
- Both `ReportPage.test.tsx` tests pass. One asserts exactly one `DRAFT, not locked` in the page body.
- The receipt page carries `DRAFT_MARK` once (2b).
- The reply's `mark` field still says `DRAFT, not locked`. The page now shows a fixed `DRAFT — not seated` instead (`contest.mark` is unused).

**6. Modules,** one per call, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5063 PYTHONPATH=<export> python3 -P -m unittest …`:

| module | result | wall (IST) |
|---|---|---|
| test_governed_handoff | Ran 91, OK (640.6 s) | 13:24:22–13:35:04 |
| test_fictional_register (indexed) | Ran 13, OK | 13:28:50–13:29:03 |
| test_stranger (indexed) | Ran 34, OK | 13:29:09–13:29:14 |
| test_capability_ledger (indexed) | Ran 3, FAILED (failures=1): only "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes" | 13:29:20–13:29:23 |
| test_readability_floor | Ran 4, OK | 13:29:34 |
| test_migrations | Ran 10, OK | 13:29:40 |
| test_appeals | Ran 32, OK | 13:39:53–13:40:35 |
| test_member_door | Ran 6, OK | 13:40:41–13:41:01 |
| test_journey_1_member_reports | Ran 1, OK | 13:41:06–13:41:32 |
| test_deflection_channel | Ran 12, OK | 13:41:37–13:41:57 |
| test_disposition_preflight | Ran 6, OK | 13:42:02–13:42:23 |
| test_console | Ran 54, OK | 13:42:29–13:42:49 |
| test_api | Ran 23, OK | 13:42:55–13:43:37 |
| test_suite_integrity | Ran 6, OK | 13:43:43–13:44:23 |
| test_tenancy_guard | Ran 11, OK | 13:44:28–13:44:47 |
| test_pii | Ran 18, OK | 13:44:52–13:45:10 |
| test_human_act_actor | Ran 10, OK | 13:45:15–13:45:33 |
| test_intake_interstitial | Ran 4, OK | 13:45:38–13:45:56 |
| test_damper (whole) | Ran 58, OK | 13:46:03–13:46:26 |
| test_journey_5_verifier_establishes | Ran 1, OK | 13:46:32–13:46:53 |
| test_journey_4_maintainer_recovers | Ran 1, OK | 13:46:58–13:47:25 |

- **Totals:** 21 modules and 398 tests. 20 modules OK, plus the ledger's one by-design refusal.
- **Web, in the export:** `npm ci` rc=0 ("added 167 packages"). `npm test` rc=0: **12 files, 377 passed**. `npm run build` rc=0, "built in 410ms".
- **The map:** `archmap --check` printed "byte-equal to regeneration".
- **Person-data:** one `git diff --no-renames --text -U0` per path gives 26 paths and **3,048 added lines**, with 0 line hits and `joined []`.
- **Receipts printed:** 0 receipt-shaped strings in any of my logs (A5).

**7. The register.**
- **Append-only:** `exchange/CHECKER_CHANGES.md` is +340/−0, and the tip's first 928 lines `cmp` equal to MB-1's file.
- **The addendum:** the 5b note cites item 38's addendum of 07:13 by its full heading, which matches the batch verbatim.
- **Every changed assertion is quoted:** test_appeals' 9 removed sites (5a → tip, by AST) each appear before → after. So do journey 1's ⑦ replacements, M6's addition and the page test's. The after-note gives the two new page assertions.
- **Every red is listed.**
- **The re-binding:** the refusal first, then `source contract OK`. I reproduced the mechanism (item 3). I did not see the 12:57:06 clock.
- **The revert list:** its 46 shas equal `rev-list db89321a7..3a45ca946` newest first.

## BLOCKING

**None.**

## Advisory

- **A1. Her page answers "was I covered" and not yet "why not"** (item 4).
  - The narrowing is lawful as the hand's provisional reading and has been put to him.
  - Until he answers, no record may say the receipt answers the covenant's whole question.
- **A2. An un-anchored appeal on a campus that is not fictional still gets the hand's drafts in its JSON reply.**
  - Driven: 200 `appealed`, `words: "You said this was wrong."`, `mark: "DRAFT, not locked"`, receipt None.
  - MB-1's M4 (`test_a_REAL_campus_gets_NO_draft_words`) holds the page to SR-5, but this reply is outside it.
  - It reaches the API only: the page offers only the anchored contest, which is refused there. This has existed since round 1.
- **A3. There is no member surface for a late contest.**
  - `/r/{receipt}` carries no form. The contest form lives only on the report page, right after filing.
  - "The reporter can appeal it through the report door." is true of `POST /api/reports` with the receipt she keeps, not of any page she can reach later.
  - `disposition_read.py:71`'s comment still says "by her receipt's token".
- **A4. `test_human_act_actor`'s `appeal.opened` fixture is stale, not wrong in effect.**
  - It has `"via": "receipt_token"`, where the code seals `"receipt"`. It lacks the `tripwire` key (sealed since round 2) and the `provenance` key (round 4), against its own comment "carrying the keys its real producer carries".
  - The module passes 10 of 10, because what it asserts is the fold's answer on the actor.
- **A5. A receipt could still be printed on a failure.**
  - The unit's new assertions avoid printing receipts, except journey 1's reply-dict equality (`:996`). That prints one only if an anchored reply ever carried a receipt.
  - MB-1's own `shown` and ④ loops print `smoke["receipt"]` / `receipt["receipt"]` through `assertNotIn` on failure.
  - All of these are fictional test receipts under the test secret. None was printed in my runs, sabotage runs included.
- **A6. A stale citation in the register.** Entry 33's round-4 note cites `appeals/DOOR-APPEALS-a-r3-5063.md` for my REFUSED report over round 3. That path now holds my round-3 SAFE, and the REFUSED report is restored as `…-over-round3-5063-RESTORED.md`. It needs the dated correction you named.

## Could not verify

- **CI's oracle:** I ran Python 3.14.3 only, never CI's 3.12, and neither the full oracle nor the shards (the never-line).
- **A real browser:** jsdom only.
- **The intermediate commits:** the maker claims only the tip is green, and I did not run them.
- **The maker's reds and its 12:57:06 reading:** not re-run. The refusal mechanism I reproduced myself.
- **The ls-files modules:** they saw a reduced tree, with the walled paths excluded and not counted by me.
- **Door 5064's round-4 report:** I know it only through your message. I have not read it.
- **The anchored emergency hold in journey 1:** still unwitnessed. I did not drive it this round.

SAFE
