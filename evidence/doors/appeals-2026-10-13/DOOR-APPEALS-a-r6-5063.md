*Saved verbatim by the orchestrating hand from door 5063's round-6 SubagentHandback message (DOOR-APPEALS-a round 6: the ordinary door over the appeals' round 7); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:20 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5063, round 6: ordinary door over the appeals' round 7 (`39f4e7ac6..82fb510fa`, branch `claude/appeals-recut-4976`)

Worker 5063, report-only. I built none of this. I edited, committed, pushed and fetched nothing, ran no `gh` and no gate, and touched neither H nor another worker's container. All writes went under `<scratchpad>/5063/r6/`. Times are IST from `date`: I started at 07:40:22 and closed at 08:02:16 on Tue Oct 13 2026.

**Verdict: REFUSED, on one blocking finding.** An emergency written into the new contest form on her receipt page is never deflected, sealed or paged (B1). This is the same harm I refused in round 3 (B2 there), now on a new surface.
- Ruling 263's sentences are built as described: exactly one per answer outcome. Two of them say more than their outcome class guarantees. Under ruling 259 class 3, a DRAFT sentence does not block a landing, so I route those to his weekly lock (A1).
- I sign journey 1's re-bound bytes (item 3). The signature holds only if the cure for B1 leaves journey 1's bytes unchanged.

## Measured opening and close

- **W:** HEAD `82fb510fad456d3328b6b7ebb9b5008cd68efd02` at 07:40:22 and at 08:02:16. `status --porcelain --ignored` printed 0 lines at both times.
- **The delta:**
  - `39f4e7ac6` is an ancestor, and `rev-list --count` gives 10.
  - `10 files changed, 466 insertions(+), 22 deletions(-)`, with the per-file numstat equal to your list.
  - Each commit's numstat equals the maker's table row for row.
  - Walled paths: 0.
- **Containers named 5063:** 0 at the start and 0 at the close. I removed my own after the runs.
- **The export:**
  - `git archive 82fb510fa` excluding `sheets`, both lanes, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`: 0 walled names, 1,781 files, plus an indexed copy (1,781 entries).
  - The manifest at the close shows 0 non-OK files and 0 `__pycache__` directories.
  - Every sabotage was restored from `git show 82fb510fa:<path>`, and `cmp` gave rc=0 each time.
  - Both copies and the tar are deleted. The logs stay in `s/`.
- **Disclosures:**
  - No web file moved this round, so I ran no web suite.
  - I read `main` and `origin/main` in H's local refs (no fetch) only to check whether J6's pass 1c had landed. It has not.
  - No walled path was opened, and no credential or receipt was printed.

## Mandate, item by item

**1. Ruling 263 as built.**
- **The structure:**
  - `appeal.WHY_NOT` has exactly the four keys of `appeal.OUTCOMES` (True). M6 pins this.
  - `_said` appends that outcome's sentence once, after "Answered: <outcome>." (`appeal.py`).
  - The pre-answer states keep their sentences: HELD and UNHELD.
  - So every state her page can show carries exactly one sentence.
  - Ruling 263's option names four classes: "(record expired, should have been, held, answered)". The hand reads "answered" as covering the two remaining outcomes, `covered` and `correctly_not_covered`. That reading is consistent with the code.
- **Sabotage:** every outcome showing the covered sentence turns 3 subtests red.
- **The words** (counts by `split()`: 11, 18, 18, 18; D12 18; D12's first words 13; label 8; button 4).
- **Is each true of the outcome it names?**
  - **`should_have_been` and `record_expired`: true of their classes.** The second matches canon's "honest fourth answer" (`ARCHITECTURE.md:1104-1110`). Under ruling 263's no-free-text rule, "we cannot say more than this" is true of the page.
  - **`covered` ("our notice did reach you") and `correctly_not_covered` ("the problem was not where you were")** each assert more than their class guarantees (A1).
- **My round-4 condition** is quoted verbatim in the register (`grep -F`: 1 match in `DOOR-APPEALS-a-r4-5063.md`). Its dated reading is right: ruling 263 answers it, under the mark until his lock.
  - "outcome shown; reason sealed, not shown" stays true. Driven in rounds 4 and 5, and pinned by the four-answers witness: the reason is absent from the page and sealed.
  - J-1.appeals' evidence can now say "outcome and its DRAFT why-not sentence shown; reason sealed, not shown".

**2. Ruling 261 as built.** Driven through `TestClient(app)` on a fresh 5063 database (`drive.py`):
- **Her page:** the form is present, has no `action`, and her receipt is not in the page. D12 now reads "Anyone with this link can see this page and contest in your name, so keep it to yourself. DRAFT — not seated".
- **A calm contest from her page:** 200. Her page comes back with "You said this was wrong. A named human holds that. DRAFT — not seated" leading, and the receipt is absent from it.
- **A second calm contest:** 200, and still 1 appeal on her report (the collapse holds).
- **A blank `why`:** 422, page unchanged byte for byte, nothing written.
- **An appeal's own receipt posted:** 404, byte-equal to the refusal. The appeal's page keeps D12's first words.
- **A real campus** (insider-computed receipt): 404, byte- and header-equal to that campus's refusal. 0 appeals written, and no receipt was handed at report time. The JSON un-anchored reply there carries only `appeal_id`, `card_id`, `disposition`.
- **Database unreachable:** 503 outage page, with the safety line first and MB-1's header set.
- **The JSON contest is unchanged** in shape: `emergency_redirect: true` with words, mark and ids.
- **An emergency contest from her page:** see B1.

**3. Ruling 123, condition 1.**
- **What I read:** journey 1's delta whole (+44 −7, from `b1caea522` and `f3c93c7c1`):
  - `_page_html` writes the form literally after the widened D12;
  - `SESSIONLESS` gains `"POST /r/{receipt}"` (23 → 24);
  - ⑦'s answered pages carry the outcome sentences;
  - the appeal page uses D12's first words.
- **Assertion sites, by my own AST walk:** 123 → 123, with 0 removed and 0 added. No assertion's source changed.
- **The file:** sha256 `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d`, 71,060 bytes. Only journey 1 moves in the contract, and all 14 bound files match their entries.
- **`check_source`** on the indexed tip: PASS. With round 6's contract: `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`. Restored (`cmp` 0): PASS.
- **The module:** journey 1 passes. Changing the button's words turns it red (the bytes differ at the form).
- **Journey 5:** unchanged (`diff --quiet` rc=0), and it passes. My round-4 signature over it stands.

**I sign `packages/spine/tests/test_journey_1_member_reports.py`'s bytes at `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` on this base (`db89321a7`, tip `82fb510fa`).**

This signs the bound bytes, not the landing. B1's cure needs this door again, and it needs a new signature if it moves journey 1's bytes.

**4. 5064's A1 and my A1 to A3, as cured.**
- **T2's unheld anchored contest is compared whole.** My W1-shaped leak (a hidden card id only on an unheld contest's page): test_appeals is RED with 1 failure out of 38, and that failure is the new witness alone.
- **`_shown` checks the receipt is absent first.** With her receipt leaked into her page: 7 failures. The log has 14 lines reading "a page carries its receipt", 0 runs of 43 receipt characters and 0 `<!--`.
- **The groupings** (3 checks + 2 calls; 4 checks) are corrected by dated lines.
- **The revert lines:** the round-6 line now lists all twelve, and round 7's own correction lists all ten. Both equal `rev-list` newest first.

**5. The two modules the maker did not run.**
- `test_deflection_channel`: Ran 12, OK. Her page is compared through `_page_html`, form included.
- `test_capability_ledger` (indexed): FAILED (failures=1). The one extra element is "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes", MB-1's by-design red, and nothing else.

**6. The record.**
- **Append-only:** +115/−0, and the tip's first 1,350 lines `cmp` equal to the previous file.
- **The title** ("33 · round-7 note … it also extends entry 32"): acceptable. It is appended, it names 32's census growth, and the numbering is provisional.
- **Quotes:** both round-5 verdicts and my signing sentence are quoted verbatim with their paths (`grep -F` matches each).
- **Counts:** the reds and the multisets match my walk (test_appeals 161 → 176 with 3 re-pinned and 18 added; test_member_door 54 → 55; journey 1 123 → 123). The DRAFT sentences and word counts are verbatim.
- **The sheet entry:** in `exchange/SHEET-DRAFTS.md`, with the hand's header kept verbatim.

**7. Modules,** one per call, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5063 PYTHONPATH=<export or indexed copy> python3 -P -m unittest …`:

| module | result | wall (IST) |
|---|---|---|
| test_appeals | Ran 38, OK | 07:52:29–07:53:52 |
| test_member_door | Ran 6, OK | 07:54:01–07:54:29 |
| test_journey_1_member_reports | Ran 1, OK | 07:54:38–07:55:03 |
| test_journey_5_verifier_establishes | Ran 1, OK | 07:55:11–07:55:38 |
| test_deflection_channel | Ran 12, OK | 07:55:47–07:56:14 |
| test_disposition_preflight | Ran 6, OK | 07:56:22–07:56:50 |
| test_human_act_actor | Ran 10, OK | 07:56:58–07:57:28 |
| test_console | Ran 54, OK | 07:57:37–07:58:03 |
| test_api | Ran 23, OK | 07:58:16–07:59:07 |
| test_readability_floor | Ran 4, OK | 07:59:20 |
| test_suite_integrity | Ran 6, OK | 07:59:29–08:00:14 |
| test_fictional_register (indexed) | Ran 13, OK | 08:00:22–08:00:37 |
| test_stranger (indexed) | Ran 34, OK | 08:00:46–08:00:52 |
| test_capability_ledger (indexed) | Ran 3, FAILED (failures=1), by design only | 08:01:00–08:01:03 |
| test_tenancy_guard | Ran 11, OK | 08:01:11–08:01:31 |

- **Totals:** 15 modules and 222 tests. 14 modules OK, plus the ledger's one by-design refusal.
- **The map:** `archmap --check` printed "byte-equal to regeneration".
- **Person-data:** one `git diff --no-renames --text -U0` per path gives 10 paths and **466 added lines** (4 / 115 / 42 / 61 / 38 / 20 / 132 / 44 / 9 / 1), with 0 line hits and `joined []`.
- **Receipts printed:** 0 receipt-shaped strings across my 21 logs.

## BLOCKING

**B1. An emergency written into her receipt page's new contest form gets no §5.8 deflection, no render seal, and nobody paged. On a full window she gets no sign the contest was received.**
- **What I drove.** A live web report, then `POST /r/{receipt}` with `why=There is smoke and someone is trapped in the Door Six corridor now.`:
  - The answer is 200. The page leads with the standing safety line, then "You said this was wrong. A named human holds that.", and there is no deflection heading.
  - Her card's overlay goes `none` → `engaged`. 0 `redirect.deflection_sealed`. `appeal.routed` goes to `ops-lead`.
  - Two governed-handoff sweeps (`fake=None`) give episodes `[]` and pages `[]`.
- **On a full window,** the same contest answers 200 with her page byte-identical to before. There is no contest line and no word that it was received, and one row is queued. When it drains, the card engages with no render, which is round 4's A1 shape.
- **The same emergency through the report door's JSON contest** answers `emergency_redirect: true`, and the member page's round-4 cure renders the Deflection and seals it. This route discards that verdict.
- **Why it blocks:** this is the harm I refused in round 3 (B2 there), on a new surface that takes free text from a person after she has left the report page. "Redirect is a state, not an exit" (`ARCHITECTURE.md:258`).
- **The maker's ceiling does not cover it:**
  - The `ponytail:` comment points at J6's pass 1c, which is on neither `main` nor `origin/main` in H's local refs (`grep -c _UNRENDERED_ENGAGED` gives 0 on both).
  - SMS-only engaged cards are at least found by pass 1b and paged. This route's cards are found by nothing.
  - No witness covers an emergency contest from this route.
- **The cure is the hand's.** Examples: answer an emergency-worded contest on this route with a server-rendered §5.8 deflection that seals its render, as `deflection_rendered` does, moving the card to `contact_attempted` and into pass 1; answer a queued contest with an honest "received, waiting in line" page; or land pass 1c first. This door commissions nothing.

## Advisory

- **A1. Two of ruling 263's DRAFT sentences say more than their outcome class guarantees. This is for his weekly lock; ruling 259 class 3 says a DRAFT does not block a landing.**
  - **`covered`:** "our notice did reach you" asserts delivery. It is true where the seat found the notice reached her. A seat that records `covered` from a dispatch without delivery would make the page say more than the record shows.
  - **`correctly_not_covered`:** "the problem was not where you were" gives one reason for every case. Canon has correctly-not-covered come "(with the reason)" (`ARCHITECTURE.md:1104-1105`), and the reasons vary: time, population, or no notice to anyone (a card never routed). In those cases the page attributes to the person who checked a finding they did not make.
  - A sentence true of the whole class, for example "found that the notice was not meant for you, so it did not go to you", would avoid this. The words are his.
- **A2. The round-7 note's own revert line predates its two later commits.** The appended correction gives the full ten, which equal `rev-list`. Nothing is owed. Noted only because the note's line alone would be incomplete.

## Could not verify

- **CI's oracle:** I ran Python 3.14 only, never CI's 3.12, and neither the full oracle nor the shards.
- **A real browser.** The page form was driven only through `TestClient` posts. I did not run the web suite, because no web file moved.
- **The maker's 07:23 clock readings:** not seen. The refusal and pass mechanism I reproduced myself.
- **Whether J6's pass 1c will land before this unit:** that is the hand's sequencing. It is not on main today.
- **Door 5064's read:** not observed. W's bytes did not change.

REFUSED
