*Saved verbatim by the orchestrating hand from door 5064's round-4 SubagentHandback message (DOOR-APPEALS-b round 4: the ruling-64(b) and ruling-123 second door over the appeals' re-cut onto MB-1, `db89321a7..3a45ca946` on `claude/appeals-recut-4976`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:45 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5064, round 4: ruling-64(b) and ruling-123 second door over the appeals re-cut onto MB-1, `db89321a7..3a45ca946` (`claude/appeals-recut-4976`)

I am worker 5064, report-only. I built none of this and edited, committed, pushed and fetched nothing in W or any repository. Every write went under `<scratchpad>/5064/r4/` or my exports. Clock (`date`, IST): started Mon Oct 12 13:18:36, closed 13:43:18.

**Verdict: SAFE, and RULING 123: NO.** No blocking finding. Everything MB-1's round-2 doors refused is still refused at every page ⑦ reads, and journey 1 is re-bound only to bytes I read whole. Nine advisories follow. The weightiest is A5: her receipt link, which sits in a URL, can now file a contest in her name. That is a question for the founder with item 38.

## Opening (measured)
- **W at start and close:** HEAD `3a45ca946df4d8a251a0fc5c7f22ca3f5be668c1`, porcelain 0 lines.
  - `db89321a7` is an ancestor (`merge-base --is-ancestor` rc=0). There are 46 commits, and the diffstat reads `26 files changed, 3048 insertions(+), 94 deletions(-)`.
  - 0 changed paths are walled. The tip's tree holds 43 walled names (as main does), and I opened none.
- **Containers named 5064:** 0 at start and 0 at close.
- **Exports**, each `git archive … -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!**/.env'`:
  - `3a45ca946` (the tip);
  - `db89321a7` (MB-1's tip);
  - `f18b868ee` (5a), `packages web/src tools` only;
  - an indexed copy of the tip: `git init` and `add -A` list 1,780 files, which is 1,823 tracked minus 43 walled, and 0 walled names.
- **Close:** everything is deleted (`ls` answers "No such file or directory"). The main checkout's `web/node_modules`, cloned with APFS for vitest, is intact at 109 entries.
- **Read whole:** the maker's 5b report, my round 3, door 5088's round 2, ruling 123 (`RULINGS_2026-09-30.md:15-19`), journey 1's whole delta, and the 5b note (`CHECKER_CHANGES.md:1165-1268`).

## 1. Ruling 123: the re-binding of journey 1
- **Refusal first.** I put MB-1's `tools/stranger_sources.json` over the 5b bytes and ran `tools/stranger.py::check_source` at 13:21:42: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- **Then pass.** I restored the tip's contract (`cmp` 0) and ran it at 13:21:49: `PASS: 14 files, required_ids 6 reviewed_base ac26388c`.
- **The contract diff** is +2 −2, and `reviewed_base`, `required_ids` and the 14 names are unchanged.
  - **Journey 1:** `3daaecf5…` → `d4d558be…` (my `shasum` of the tip: `d4d558be6f9c…`, 67,843 bytes). The bytes are unchanged since `91995da1c` (`diff --quiet` rc=0).
  - **Journey 5 also moves:** `f81a6049…` → `01591afc…`. Your state line named journey 1's digest only. Journey 5 at the tip is byte-identical to round 1's `758fafd42` (both `01591afc7dd4af69`), the bytes door 5013's ruling-123 NO covered. Its delta against MB-1 is docstring only (+5 −2, 2 hunks, 36 assertion sites before and after). I answer NO for it too.
- **Journey 1's delta read whole (+174 −15):**
  - the ⑦ row, ④ clause, ⑦ leg and LEGS-NOT-WALKED entry, with the old words struck;
  - an on-call fixture row;
  - the ⑦ rewrite;
  - the census superset `{wren, fire, bare}`;
  - the story literals and actor tuples, and the bare card's three seals in order.
  - The stranger's two probes (her report id where the receipt goes, and `door.token(<other campus>, her report)`) are compared on `(status_code, text, sorted(headers.multi_items()))` against `nowhere`.
  - Her contested and answered pages go through `shown`: words, a byte compare with `_page_html`, and the header set. Her appeal's own page is compared byte for byte with `_page_html(annex)` and `_page_headers`.
- **MB-1's refused leak shapes, driven at ⑦'s pages.** Each sabotage was applied in the tip export and restored (`cmp` 0); every run was journey 1.

| shape | result |
|---|---|
| L1, 5088's B1: the card id in a hidden span on every contested page | **RED** at `:1008` via `shown` `:808` (the fire card id found in the page) |
| L2, the hex id: the card id as `uuid.hex` in a hidden element | **RED** at `:813`: `"…</p><i hidden>fb34570b…" != "…</p><p>You do not need…"` |
| L3, the X-Card shape: the appeal id in an `X-Appeal` header on the appeal page | **RED** at `:1060`: `Lists differ: [… ('x-appeal', …)] != […]` |
| L4: the appeal id in a hidden span on the appeal page | **RED** at `:1057`: `Tuples differ: (200, "…</p><span hidden>4b0572b0-…") != (200, "…</p></body></html>")` |

  Pages that ⑦ never reads are a different matter (A1).

**RULING 123: NO.** The re-binding binds only bytes I reviewed, and the instrument is not weakened.
- The refusal and the pass reproduce.
- Every page ⑦ reads is compared whole, with its headers, against bytes built from the expected words.
- No shape MB-1's round-2 doors refused passes at any of those pages.
- Condition 1, an ordinary door's signature over `d4d558be…`, is door 5063's and I have not seen it.

## 2. Ruling 64(b)/89: the witnesses that changed meaning
**Assertion multisets** (AST; calls named `assert*`, `fail*`, `skipTest` and `subTest`, bare `assert`, `raise AssertionError`, skip or xfail markers):

| module | base → tip | sites | removed | added | markers |
|---|---|---|---|---|---|
| test_appeals | 5a `f18b868ee` → tip | 127 → 145 | 9 | 27 | none |
| test_member_door | MB-1 → tip | 55 → 55 | 0 | 0 | none (M6's data gains the contest's words, which is stricter) |
| test_journey_1 | MB-1 → tip | 102 → 119 | 3 | 20 | none |
| test_journey_5 | MB-1 → tip | 36 → 36 | 0 | 0 | none |
| test_human_act_actor | MB-1 → tip | 49 → 49 | 0 | 0 | none (data only) |
| test_damper | MB-1 → tip | 169 → 171 | 0 | 2 (the plan pin) | none |
| test_disposition_preflight | MB-1 → tip | 52 → 52 | 1 replaced: `'unavailable'` → `'report_door'` | — | none |
| test_console_panel_sentences | MB-1 → tip | 35 → 35 | 0 | 0 | none (the pending tuple, data) |

- **Web tests, by statement:**
  - `ReportPage.test.tsx` (5a → tip): `expect(` 12 → 14. `TOKEN` → `RECEIPT` in the four storage and URL checks, plus the mark count and the `DRAFT — not seated` line.
  - `LateDisposition.test.tsx` (MB-1 → tip): 35 → 36.
- **test_appeals' 9 removed sites:**
  - the guess witness (the 3-way content and header compares, `assertRegex`, `via`);
  - the reads by id in the four-answers, nobody-holds-it, two-people, different-report and anchored witnesses.
- **Journey 1's 3 removed sites:** the empty appeal census, the bare count, and the `{wren, fire}` superset.
- **All 12 are registered** with before → after and a red: the 5b note at `CHECKER_CHANGES.md:1201-1229` and `:1230-1239`, and entry 32 for journey 1's census, count and superset.
- **What the re-pins can and cannot see.** The four-answers re-pin narrows from the whole JSON to the page's third paragraph plus three absences. It is registered (`:1215`), but see A1.
- **"Never handed a receipt" is pinned.** `assertNotIn("receipt", texted.json())` and `assertNotIn("receipt", filed)` stand before the guesses. So a texted or drained report that was handed a receipt turns the witness red rather than passing by accident.
- **Shortcuts against the new contest witnesses**, each restored:

| id | shortcut | witness run | result |
|---|---|---|---|
| C1 | `_proved` ignores the campus flag (synthetic join dropped) | test_appeals | **RED**: `…NOT_FICTIONAL…`, `(200, '{"disposition":"appealed"…') != (404, …)` |
| R1 | the contest's refusal is a 404 by status, not by bytes (`<!-- c -->`) | test_appeals | **RED**: four witnesses, among them GUESS, NO_RECEIPT and NOT_FICTIONAL |
| R2 | the refusal's bytes kept, plus an `X-Refused` header | journey 1 | **RED**: the probes' header lists differ |

- **One sabotage of mine per new capability:**

| id | capability | sabotage | witness run | result |
|---|---|---|---|---|
| C1 | the anchored contest | `_proved` ignores the campus flag | test_appeals | **RED** (above) |
| C2 | the un-anchored appeal's own receipt under `APPEAL_DOMAIN` | `appeal_said` ignores the campus flag | test_appeals; test_member_door | **GREEN** (32 OK); **GREEN** (6 OK) |
| C3 | the queued alarm carrying the report id | a queued **anchored** alarm forced to `normal` priority | test_appeals | **GREEN** (32 OK) |
| C1b | (extra) | the alarm's receipt no longer proved before it queues | test_appeals | **GREEN** (32 OK) |

- **What the greens let through** (`drive_c.py`, at the tip, then under each sabotage):

| id | tip | under the sabotage |
|---|---|---|
| C2 | an appeal receipt answers 200 with the flag on and 404 with it off | 200 with the flag off, her words shown |
| C3 | drain order `[('appeal','tripwire_lexicon'), ('report','normal')]` | `[('report','normal'), ('appeal','normal')]` |
| C1b | a receipt whose campus flag went off, alarm on a full window: 404 page, overflow +0 | `200 queued`, overflow +1 (a row the drain would dead-letter) |

## 3. The capability's properties (`drive_cap.py`, at the tip; it printed no receipt)
- **Guess resistance:** 43 URL-safe characters, the report's or appeal's 16 bytes plus 16 bytes of HMAC-SHA256 over (domain, campus, id), under the session secret. Report and appeal receipts for the same id differ in their MAC half (True).
- **Each refused byte for byte**, status, page and every header, as `/r/AAAA…`:
  - an appeal-domain receipt over her report id;
  - a report-domain receipt over the appeal's id;
  - her appeal's receipt sent as a contest anchor;
  - her receipt with one character changed;
  - another campus's key over her report.
  - Her own report page and her own appeal page each answer 200.
- **Storage:** none, for either kind. 0129's only statement is `CREATE INDEX appeals_by_clock`, and `diff -rq db` against MB-1 shows only that file. `intake.py` is byte-equal to MB-1's (`cmp` 0). Both receipts are recomputed from the HMAC.
- **Who is handed one:**
  - a web report admitted on a fictional campus: True;
  - an un-anchored appeal that opened: True;
  - a collapsed appeal: none;
  - an anchored contest's reply: none;
  - the SMS reply: no `receipt` key;
  - the queued appeal reply carries no receipt by code (and the drain's filing mints none).
- **The page keeps it out of storage and cookies.** `ReportPage.test.tsx:69-74` asserts the receipt is not in any request URL, `location`, `localStorage` or `sessionStorage`, and that `document.cookie` is empty.
  - vitest on ReportPage, LateDisposition and a11y: `Test Files 3 passed (3)`, `Tests 55 passed (55)`.
  - The URL `/r/{receipt}` carries it by MB-1's ruled design.

## 4. The register and the picks
- **Append-only over the branch:** numstat `340 0`. MB-1's register, all 221,639 bytes, is a byte prefix of the tip's (`cmp` 0). No single commit removes a line.
- **The `-x` map:** 37 of 37. The `(cherry picked from commit …)` lines, in order, equal `rev-list --reverse a2eed0dfb..f18b868ee` on the 5a branch, with 0 subject mismatches.
- **The revert order:** the maker's 46-commit list equals `rev-list db89321a7..3a45ca946` newest first (diff rc=0). The 5b note's two lists compose to the same set.
- **The item-38 addendum** is cited by heading and date (`:1179`). The heading exists verbatim at `FOUNDER-BATCH-2026-10-11.md:375`. A second item-38 addendum (13:14) follows it.
- **The overwritten citation.** Entry 33's round-4 note (`:1077`) cites `appeals/DOOR-APPEALS-a-r3-5063.md` for door 5063's REFUSED over round 3. That path now holds a SAFE report, last line `:140`, saved 07:13. The refused report is restored at `appeals/DOOR-APPEALS-a-over-round3-5063-RESTORED.md`, whose verdict line `:171` reads REFUSED. The 5b note's own citation of the same path (`:1180`, "§7") is to 5063's read over 5a and is right. The maker corrects `:1077` next round.

## 5. Modules and tools (from the export, `SPINE_TEST_WORKER=5064`, one per call)

| module | result |
|---|---|
| test_appeals | `Ran 32 tests in 35.274s` / OK |
| test_member_door | `Ran 6 tests in 21.064s` / OK |
| test_journey_1_member_reports | `Ran 1 test in 21.643s` / OK |
| test_journey_5_verifier_establishes | `Ran 1 test in 22.537s` / OK |
| test_suite_integrity | `Ran 6 tests in 40.229s` / OK |
| test_fictional_register (indexed copy) | `Ran 13 tests in 12.457s` / OK |
| test_stranger (indexed copy) | `Ran 34 tests in 5.385s` / OK |
| test_capability_ledger (indexed copy) | `FAILED (failures=1)`, the only refusal being `J-1.outsider: route GET /api/reports/{report_id} is not in the app's served routes` (MB-1's by-design red) |
| test_migrations | `Ran 10 tests in 0.444s` / OK |

- **archmap:** "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" (exit 0).
- **The person-data guard** (`pii.non_fictional_pii`, path by path, no exemption) over `db89321a7..3a45ca946`: 26 paths, **3,048 added lines**, findings `[]`.
- **Receipts in failure messages.** An AST listing of every assertion that touches a receipt in test_appeals and journey 1 shows that test_appeals' receipt checks print none on failure (`assertTrue`/`assertFalse`, `fullmatch`). One new journey 1 line can (A6).

## BLOCKING
**None.**

## Advisory
- **A1. Pages with a contest outside the three that journey 1 visits are pinned by their words only.**
  - The byte compare covers journey 1's contested page, its should-have-been answer, and the appeal page's correctly-not-covered answer.
  - **K1** (the card id hidden only on a record-expired page): journey 1 OK, test_appeals OK.
  - **K2** (a dated paragraph only on a record-expired page): journey 1 OK, test_appeals OK.
  - **K3** (the appeal id hidden only on an unheld appeal's page): journey 1 OK, test_appeals OK.
  - The four-answers witness compares `shown[2]` only. Its "no date" holds for the answer's sentence, not the page.
  - The cure is a `_page_html`-style whole-page compare in the four-answers and nobody-holds-it witnesses.
- **A2. C2 passes green:** an appeal receipt's fictional-campus gate (SR-5) has no witness. MB-1's M4 covers only report receipts.
- **A3. C3 passes green:** a queued anchored alarm's priority has no witness. M11's witness uses an un-anchored alarm, but the member page's real path is anchored.
- **A4. C1b passes green:** the alarm's receipt being proved before it queues has no witness. Under C1b, a full window answers "queued" where the tip answers the door's refusal.
- **A5. Her receipt is now a write capability carried in a URL.** For the founder, with item 38.
  - Under 5a the contest needed a token that was never in a URL.
  - Now `/r/{receipt}`, which lives in links, browser history and (PLAN-V2 §1.8, owed) access logs, also files a contest in her name.
  - D12 still says only "Anyone with this link can **see** this page".
  - The 5b note names "open to whoever holds her receipt" (`:1245`), but neither item-38 addendum names the URL-borne write.
  - Ruled design under the hand's reading, not a bypass.
- **A6. Journey 1 `:996` would print an appeal receipt on failure.** It is an `assertEqual` over a dict that includes `"receipt"`, and it would print one if an anchored contest's reply ever wrongly carried one.
- **A7. The citation at `CHECKER_CHANGES.md:1077` now resolves to the wrong report** (item 4).
- **A8. test_human_act_actor's `appeal.opened` fixture still reads `"via": "receipt_token"`** (the maker named this).
- **A9. Two digests move, not one.** For the hand's record, the contract moves journey 5's digest as well as journey 1's (item 1).

## Could not verify
- **Ruling 123's condition 1:** door 5063's signature over `d4d558be…`, and the founder's digest.
- **Other oracles:** CI's Python 3.12 (everything here ran on 3.14.3), the full oracle, a real `tools/stranger.py` replay, a real browser and test_governed_handoff.
- **The founder's answer to item 38.**

SAFE
