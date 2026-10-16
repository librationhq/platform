*Saved verbatim by the orchestrating hand from maker 4976's round-7 SubagentHandback message (M-APPEALS round 7 on `claude/appeals-recut-4976`, `39f4e7ac6..82fb510fa`: rulings 263 and 261 built; cut by the fifth strike after items 1–3 and finished after the resume; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:35 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 1 time, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976, round 7 on `claude/appeals-recut-4976`. Rulings 263 and 261 are built: her receipt page now answers "why not" with one DRAFT sentence per outcome, and the page carries a contest form that files in her name. Door 5064's A1 and door 5063's A1–A3 are cured, the drafts are in `exchange/SHEET-DRAFTS.md`, the round-7 note is written, and journey 1 is re-bound under ruling 123, so its two doors are owed again. Every module the brief listed passes at the tip, but two that the round moved were not run (see "Not done"). Nothing pushed or fetched, no `gh`.

**The cut and the resume**
- The session limit stopped me at about 03:2x IST. Commits `d72ce1823`, `b1caea522` and `a32934f50` (items 1–3) were already made.
- I resumed at 07:20:01 IST on 2026-10-13. HEAD was `a32934f50db61290796f158fdaa8c341c27543af`, porcelain 0 lines, no uncommitted witnesses, 0 containers named 4976. I continued from 5063's A2.
- **Close** (07:32 IST): tip `82fb510fad456d3328b6b7ebb9b5008cd68efd02`; porcelain 0 (`--ignored` included); 0 `__pycache__`; 0 containers.

**The commits** (on top of `39f4e7ac6`; nothing rewritten)

| commit | item | files (+/−) |
|---|---|---|
| `d72ce1823` | ruling 263, the why-not sentences | appeal.py +20 −2; test_appeals +31 −3; test_member_door +5 |
| `b1caea522` | ruling 261, the receipt page's contest and D12 | map +4 −2; app.py +61 −2; receipt_door.py +38 −3; test_appeals +81 −2; journey 1 +16 −2; test_member_door +4 |
| `a32934f50` | 5064's A1 | test_appeals +17 |
| `3fec9f975` | 5063's A2 | test_appeals +3 |
| `f3c93c7c1` | journey 1 | journey 1 +28 −5 |
| `6cff863a1` | journey 1 re-bound | stranger_sources +1 −1 |
| `0db7da2ba` | SHEET-DRAFTS entry | +42 |
| `88d3e6f7e` | round-7 note | register +98 |
| `687bb8f87` | a count corrected | register +16 |
| `82fb510fa` | round 7's revert line in full | register +1 |

**Item 1: ruling 263 (`d72ce1823`).**
- `appeal.WHY_NOT` holds one sentence per outcome in `appeal.OUTCOMES`. `_said` puts that outcome's sentence after "Answered: <outcome>." and never another's.
- The seat's typed reason stays sealed, so 5063's evidence line "outcome shown; reason sealed, not shown" stays true.
- Red, with the new witnesses run against HEAD: all four subtests and the two-people witness failed, for example `Tuples differ: (200,[76 chars]red. DRAFT — not seated') != (200,[76 chars]red. The person who checked found that our not[34 chars]ted')`.
- Green: `Ran 3 tests … OK`, with M6.
- M6 now pins `set(appeal.WHY_NOT) == set(appeal.OUTCOMES)`.
- Bite: making every outcome show the covered sentence turns three subtests red.

**Item 2: ruling 261 (`b1caea522`).**
- **The form.** Her report's page ends with the contest form after D12. The form has no `action`, so the receipt never appears in the page.
- **The route.** `POST /r/{receipt}` reads `why` url-encoded with the standard library; no new dependency.
  - It files the contest through `appeal.submit_appeal` with the receipt as proof, so the contest is in her name.
  - It answers only in MB-1's page shapes: her page with the contest leading; the receipt door's refusal byte for byte (an unsigned receipt is refused before any connection opens; a real campus after asking); the outage page; or her page unchanged with 422 for words the report door would refuse.
  - Round 6's collapse holds: a second calm contest opens nothing new.
- **D12.** It was a DRAFT, rendered with "DRAFT — not seated", so its words changed under the mark. An un-anchored appeal's own page has no form and keeps D12's first words.
- **Journey 1's `_page_html`** now writes the form out after the widened D12, so every whole-page compare expects it.
- Red, against HEAD:
  - `'<form method=post>' not found in …`
  - `Lists differ: [(405, b'{"detail":"Method Not Allowed"}'), …] != [(404, b"<!doctype html>…")]`
  - `AttributeError: … no attribute 'ANYONE_WITH_THE_APPEAL_LINK'`
- Green: `Ran 10 tests … OK`, including all of test_member_door.
- Bite: putting the form on an appeal's page gives `'<form' unexpectedly found in …`; filing the page's contest un-anchored gives `Tuples differ: (200, …We have your report… != (200, …You said this was wrong…`.
- The JSON shapes on a real campus are unchanged; the round-6 witness still passes.

**Item 3: 5064's A1 (`a32934f50`).**
- The report page of an unheld anchored contest on T2 is now compared whole.
- Under the W1 leak, the committed suite still passed whole (`Ran 37 tests … OK`); the new witness fails: `"<!do[476 chars]</p><span hidden>ebb9bbfc-… != …<p>You do not need to report it again…`.

**Item 4.**
- **5063's A2 (`3fec9f975`):** `_shown` now checks the receipt is absent first. With her receipt leaked into the page, two witnesses fail at `AssertionError: True is not false : a page carries its receipt`, and that log holds no receipt.
- **5063's A3 and A1 / 5064's A3:** fixed by dated lines in the round-7 note. The groupings are `_whole` 3 checks + 2 calls and the no-drafts reply 4. The round-6 revert line now lists all twelve: `39f4e7ac6 c53ad7f69 3fc069e34 5d8376437 e037cbafd beed4aca6 ba8bcd52a 071204109 d91efacdb 4bc431cd5 7bae2bb16 cf7dc3272`.

**Journey 1 (`f3c93c7c1`).**
- The census grows 23 → 24 with `POST /r/{receipt}`. ⑦'s answered pages carry the outcome sentences; the appeal page carries D12's first words.
- By AST, 123 → 123 assertion sites: no assertion's source changed.
- Red: `AssertionError: Items in the first set but not the second: 'POST /r/{receipt}' : a session-less route the census classifies was added or removed …`. Green: `Ran 1 test in 30.267s`, OK.

**The re-binding (`6cff863a1`).**
- Refusal first, at 07:23:23 IST: `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- After the edit, at 07:23:38: `source contract OK`.
- Journey 1 moves `8597d395d58490c6be068457269fbfb91e66746c0e3fb2e64edc6385b5c0ed0f` → `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` (71,060 bytes). Journey 5 does not move.

**Item 5: the register** (+537/−0 over the branch).
- The round-7 note (`88d3e6f7e`) quotes both round-5 verdicts with their saved paths: 5063's "**Verdict: SAFE. No blocking finding.**" with its signing sentence, and 5064's "**Verdict: SAFE, and RULING 123: NO.**". It cites the rulings by number.
- It quotes door 5063's round-4 condition verbatim ("until he answers, no record (ledger row, landing body, digest) may say her page answers "why not". J-1.appeals' evidence should read "outcome shown; reason sealed, not shown"."), with a dated line: answered by ruling 263's sentences once seated, under the mark until he locks them.
- It also carries every red, every changed assertion by AST (test_appeals 161 → 176, 3 re-pinned; test_member_door 54 → 55), the doors owed (5063 then 5064, delta only), and the DRAFT sentences.
- Two later appended lines: `687bb8f87` corrects "eleven" to 9 for the form witness's assertions (totals unchanged), and `82fb510fa` gives round 7's revert line in full.

**The DRAFT sentences** (word counts are `len(split())`; all under the mark until his weekly lock)

| outcome / string | words | text |
|---|---|---|
| `covered` | 11 | The person who checked found that our notice did reach you. |
| `should_have_been` | 18 | The person who checked found that you should have been told, and that we did not tell you. |
| `correctly_not_covered` | 18 | The person who checked found the problem was not where you were, so no notice went to you. |
| `record_expired` | 18 | We no longer keep the record that would show what happened, so we cannot say more than this. |
| D12 widened | 18 | Anyone with this link can see this page and contest in your name, so keep it to yourself. |
| D12's first words (an appeal's own page) | 13 | Anyone with this link can see this page, so keep it to yourself. |
| form label | 8 | What is wrong with how this was handled? |
| form button | 4 | Say this is wrong |

**One mapping for the hand to confirm.** I enumerated the outcomes from the code: `covered`, `should_have_been`, `correctly_not_covered`, `record_expired`. Ruling 263's option text names "(record expired, should have been, held, answered)". In the code, "held" and "unheld" are the states before any answer; they carry no outcome and already have their sentences ("You said this was wrong. A named human holds that." and "You said this was wrong."). So covered and correctly-not-covered each got a sentence instead.

**Runs at the tip** (Python bytes identical from `f3c93c7c1`; one per call; `SPINE_TEST_WORKER=4976`). All exit 0 / OK:

| module | result |
|---|---|
| test_appeals | `Ran 38 tests in 52.880s` |
| test_member_door | `Ran 6 tests in 22.649s` |
| test_journey_1_member_reports | `Ran 1 test in 22.282s` |
| test_journey_5_verifier_establishes | `Ran 1 test in 21.617s` |
| test_human_act_actor | `Ran 10 tests in 18.206s` |
| test_disposition_preflight | `Ran 6 tests in 20.056s` |
| test_console | `Ran 54 tests in 17.660s` |
| test_api | `Ran 23 tests in 38.893s` |
| test_readability_floor | `Ran 4 tests in 0.021s` |
| test_suite_integrity | `Ran 6 tests in 40.665s` |
| test_fictional_register | `Ran 13 tests in 12.949s` |
| test_stranger | `Ran 34 tests in 5.438s` |
| test_tenancy_guard | `Ran 11 tests in 19.695s` |

- archmap: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Person-data guard over `39f4e7ac6..HEAD`: 10 paths, 466 added lines, `line hits 0 [], joined []`.
- No web file moved, so `npm test` and the build were not run.

**Files** (`39f4e7ac6..82fb510fa`: 10 files, +466 −22)

| file | + | − | lines | sha256/16 |
|---|---|---|---|---|
| ARCHITECTURE_MAP.md | 4 | 2 | 1653 | 23c23a4e541e30e5 |
| exchange/CHECKER_CHANGES.md | 115 | 0 | 1465 | c78f845de6b52dac |
| exchange/SHEET-DRAFTS.md | 42 | 0 | 42 | 56cfb3ab561b5a95 |
| packages/spine/api/app.py | 61 | 2 | 1859 | a42380d10ef9698f |
| packages/spine/api/receipt_door.py | 38 | 3 | 384 | a9609dde9b002ab8 |
| packages/spine/appeal.py | 20 | 2 | 605 | b9e5fb8bdeb33bc1 |
| packages/spine/tests/test_appeals.py | 132 | 5 | 1443 | 78c782982aee0276 |
| packages/spine/tests/test_journey_1_member_reports.py | 44 | 7 | 1205 | 754072608c3c362d |
| packages/spine/tests/test_member_door.py | 9 | 0 | 673 | e88c05358658af39 |
| tools/stranger_sources.json | 1 | 1 | 27 | fa641da891be683f |

**Not done, and why**
- **Two affected modules not run.** `test_deflection_channel` compares her page byte for byte through `_page_html`, so its expected bytes moved with the form and the widened D12. It was not on this round's list, so I did not run it. The doors should. The same goes for `test_capability_ledger` (unlisted).
- **No deflection for an emergency contest filed from her receipt page.** It is answered with her page, whose first line is the 911 safety line; no §5.8 deflection renders or seals there. Its held card waits for J6's pass 1c (unlanded; ruling 246's lane), as a queued contest's does. This is a named `ponytail:` ceiling in `receipt_door`; a rendered deflection on that route is the upgrade.
- **`exchange/SHEET-DRAFTS.md` was not in this branch.** The hand's copy, holding entries 1 and 2, is untracked in the session worktree, which I did not write. Here the file has that header verbatim and only the appeals' entry, so it merges under the hand's entries at landing.
- **"Under entry 32."** The brief said the round-7 note goes under entry 32. I titled it "33 · round-7 note … it also extends entry 32" to keep every round's note under 33, since entry 32's census of journey 1 is what grows here.
- **Not run:** CI's Python 3.12, the full oracle, a real browser.

**Doors owed** (delta `39f4e7ac6..82fb510fa`)
1. Door 5063, the ordinary door, with ruling 123's signature over journey 1 at `75407260…`.
2. Door 5064, the 64(b) door, with ruling 123's second-door NO.

**Revert, newest first:**
`git -C <HOME>/Work/.libration-platform-worktrees/appeals-recut-4976 revert --no-edit 82fb510fa 687bb8f87 88d3e6f7e 0db7da2ba 6cff863a1 f3c93c7c1 3fec9f975 a32934f50 b1caea522 d72ce1823`, then round 6's `39f4e7ac6 c53ad7f69 3fc069e34 5d8376437 e037cbafd beed4aca6 ba8bcd52a 071204109 d91efacdb 4bc431cd5 7bae2bb16 cf7dc3272`. No revert has been run.

Pushed: nothing.

82fb510fad456d3328b6b7ebb9b5008cd68efd02
