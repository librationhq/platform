*Saved verbatim by the orchestrating hand from door 5064's round-5 SubagentHandback message (DOOR-APPEALS-b round 5: the ruling-64(b) and ruling-123 second door over the appeals' round 6, `3a45ca946..39f4e7ac6` on `claude/appeals-recut-4976`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:42 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5064, round 5: ruling-64(b) and ruling-123 second door over the appeals' round 6, `3a45ca946..39f4e7ac6` (`claude/appeals-recut-4976`)

I am worker 5064, report-only. I built none of this and edited, committed, pushed and fetched nothing in W or any repository. Writes went only to my exports and `<scratchpad>/5064/r5/`. Clock (`date`, IST): started Tue Oct 13 02:16:20, closed 02:39:50.

**Verdict: SAFE, and RULING 123: NO.** No blocking finding.
- Every sabotage from my round 4 now turns its witness red.
- Six new sabotages of my own also turn red; a seventh passes green and is A1.
- The re-binding of journey 1 binds only bytes I read, and no check was weakened.

## Opening (measured)
- **W at start and close:** HEAD `39f4e7ac6ecae99ede298b459f1b709c9d3cd8f5`, porcelain 0 lines.
- **The round:** 12 commits. Numstat totals 7 files, +268 −22; 0 changed paths are walled.
- **Containers named 5064:** 0 at start and 0 at close.
- **Exports**, each `git archive … -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!**/.env'`:
  - `39f4e7ac6` (the tip) and `3a45ca946` (5b's tip). `ls …/sheets` answered "No such file" for both.
  - An indexed copy of the tip: `git init` and `add -A` list 1,780 files, which is 1,823 tracked minus 43 walled, and 0 walled names.
- **Close:** all of it is deleted (`ls` answers "No such file or directory").
- **Read whole:** the maker's round-6 report, my round 4, rulings 261, 263 and 265, every round-6 diff, and the register's 82 added lines.

## 1. Ruling 123: the re-binding of journey 1
- **Refusal first.** I put 5b's `tools/stranger_sources.json` over the round-6 bytes and ran `tools/stranger.py::check_source` at 02:17:08: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- **Then pass.** I restored the tip's contract (`cmp` 0) and ran it at 02:17:18: `PASS: 14 files, required_ids 6 reviewed_base ac26388c`.
- **The contract** moves one line: journey 1, `d4d558be…` → `8597d395d58490c6be068457269fbfb91e66746c0e3fb2e64edc6385b5c0ed0f`.
  - My `shasum` agrees, at 68,737 bytes.
  - Journey 1 is unchanged since `e037cbafd` (`diff --quiet` rc=0), the only round-6 commit touching it.
  - Journey 5 does not move.
- **Journey 1's delta, read whole (+19 −5):**
  - The reply's dict equality loses `"receipt"`, and `assertTrue(appealed.json()["receipt"] is None, …)` is added beside it. The same fact is checked; a missing key still raises `KeyError`.
  - Three `assertFalse(<receipt> in <page>, …)` checks are added, each before its page's equalities: at ④ (`opened`), in `shown` (every ⑥, ⑥b and ⑦ status page), and at her appeal's own page (`hers`). That last one is new coverage: `hers` never checked for a receipt before.
  - The `assertNotIn` loops at ④ and in `shown` drop only the receipt, which is now checked just before them at the same page.
- **Assertion count, by my own AST walk:** 119 → 123. Removed: 1 (the dict, replaced by the dict without `receipt` plus `assertTrue`). Added: 5. No marker.
- **Nothing is weaker.** Every receipt absence that was checked is still checked, at the same page, by `in`. That is the same substring test `assertNotIn` makes.
- **My round-4 leak shapes, driven again at ⑦'s pages** (journey 1, each restored, `cmp` 0):

| shape | result |
|---|---|
| L1, the card id hidden on every contested page | **RED** at `:1020` via `shown` `:817` |
| L2, the hex id | **RED** at `:822`: `"…</p><i hidden>b12bbacb… != …</p><p>You do not need…"` |
| L3, an `X-Appeal` header on the appeal page | **RED** at `:1074`: `Lists differ: [… ('x-appeal', …)] != […]` |
| L4, a hidden appeal id on the appeal page | **RED** at `:1071`: `Tuples differ: (200, "…</p><span hidden>a0b4851c-…") != (200, "…</p></body></html>")` |

- **Can a receipt reach a page unnoticed now that the loops drop it?** No. **W7** leaks her receipt into her pages only once she has contested: **RED** at `shown` `:809`: `AssertionError: True is not false : her status page once she has contested it carries her receipt`. The byte compare would refuse it as well.

**RULING 123: NO.** Journey 1's re-binding to `8597d395…` binds only bytes I read whole, and the instrument is not weakened.
- The refusal and the pass reproduce.
- Every receipt check survives at the same page, and one is new at her appeal's page.
- Every page ⑦ reads is still compared whole, with its headers, against bytes built from its words, and every leak shape from MB-1's doors turns it red.
- Condition 1, an ordinary door's signature over `8597d395…`, is door 5063's; I have not seen it.

## 2. My A1–A4 as cured, re-driven as a bypass door (all in test_appeals, each restored, `cmp` 0)

| id | sabotage | result |
|---|---|---|
| K1 | the card id hidden only on a record-expired page | **RED**: four-answers `(outcome='record_expired')`: `"<!do[583 chars]</p><span hidden>9683943c-… != …</p><p>You do not need to report it again…"` |
| K2 | a dated paragraph only on a record-expired page | **RED**: same subtest: `"…<p>The record was made on 2026-10-12. <small… != …<p>You do not need…"` |
| K3 | the appeal id hidden only on an unheld appeal's page | **RED**: nobody-holds-it: `"<!do[498 chars]</p><span hidden>0129fc63-… != …</p></body></html>"` |
| C2 | the appeal receipt's campus gate ignored | **RED**: `test_an_APPEAL_s_receipt_opens_NOTHING_on_a_campus_that_is_NOT_FICTIONAL`: `Tuples differ: (200, b"…[531 chars]ml>") != (404, b"…[451 chars]ml>")` |
| C3 | a queued anchored alarm forced to `normal` | **RED**: `AssertionError: 'appeal_id' not found in {'priority': 'normal', …` |
| C1b | the alarm's receipt not proved before it queues | **RED**: `test_an_ALARM_s_receipt_is_PROVED_before_it_QUEUES`: `Tuples differ: (200, b'{"disposition":"queued",…') != (404, b"<!doctype html>…")` |

**One sabotage of mine per new witness, none of them on the maker's list:**

| id | witness | sabotage | run | result |
|---|---|---|---|---|
| W1 | `_whole` (A1) | the card id hidden only on an **unheld anchored** contest's report page | test_appeals; journey 1 | **GREEN** (35 OK); **GREEN** (1 OK). See A1. |
| W2 | appeal receipt not-fictional (A2) | the refused appeal page answered with status 200 | test_appeals | **RED**: `(200, b"…") != (404, b"…")` |
| W3 | queued anchored alarm priority (A3) | the queued anchored alarm deferred 60 s (`not_before`) | test_appeals | **RED**: `'appeal_id' not found in {'priority': 'normal', …` |
| W4 | proved before it queues (A4) | the pre-queue proof checks that the report exists, not the campus flag | test_appeals | **RED**: `(200, b'{"disposition":"queued",…') != (404, …)` |
| W5 | `071204109`'s no-drafts reply | a real campus's appeal still handed a receipt | test_appeals | **RED**: `False is not true : a campus that is not fictional was handed a receipt` |
| W6 | journey 1's reply check (A6) | her contest's reply handed her report's receipt | journey 1 | **RED**: `False is not true : her contest's reply was handed a receipt` |
| W7 | journey 1's `shown` check (A6) | her receipt leaked into her contested pages only | journey 1 | **RED** (above) |

## 3. Rulings 64(b)/89
- **Assertion multisets, 5b → round 6:**

| module | my count | maker's count | removed | added |
|---|---|---|---|---|
| test_appeals | 145 → 163 | 143 → 161 | none | 18 (`_whole`'s checks and calls, the not-fictional page, the no-drafts reply, the unproved alarm, the drain priority and the 20+3 pin) |
| journey 1 | 119 → 123 | 119 → 123 | 1, replaced (§1) | 5 |
| test_human_act_actor | 49 → 49 | 44 → 44 | none | none (data only) |

  - My walk counts a few more site kinds than the maker's, which explains the constant offset; both counts agree on every removal and addition.
  - Every change is in the round-6 note with before → after (`T8 range(20)` → `range(23)` included).
- **`071204109`, red first.** I ran the new witness against 5b's `app.py` (the only round-6 change to that file): `Tuples differ: ('appealed', 'You said this was wrong. A named human h[28 chars]ked') != ('appealed', None, None)`. After restoring the tip's file: green in the full run.
  - It narrows what a real campus is told: no words, no mark, no receipt. It weakens no check.
- **The fixture's producer keys** (`ba8bcd52a`): `"via": "receipt"`, `tripwire` and `provenance`. I agree it is data only and no red is possible: the module stages these payloads as shape samples and asserts actors, not payload keys.

## 4. My A6–A9
- **A6, cured.**
  - W6 and W7 fail without printing a receipt.
  - Across 28 logs of this round, the count of 43-character receipt-shaped runs is **0**; the same scan over my round-4 logs also gave 0.
  - test_appeals' receipt checks were already silent.
- **A7, cured.** `3fc069e34` appends a dated correction pointing the round-4 citation at `appeals/DOOR-APPEALS-a-over-round3-5063-RESTORED.md`, and says 5b's own citation (`:1180`) was right. No line was removed.
- **A8, cured** (above).
- **A9.** Round 5b moved two digests (journeys 1 and 5). Round 6 moves one, journey 1, and leaves journey 5 at `01591afc…`.

## 5. The record
- **Append-only.**
  - Numstat: round 6 `82 0`; the whole branch since MB-1 `422 0`.
  - MB-1's register (221,639 bytes) and 5b's (270,405 bytes) are both byte prefixes of the tip's (`cmp` 0, 0).
  - No round-6 commit removes a line.
- **Quotations.** The round-6 note quotes 5063's "**Verdict: SAFE. No blocking finding.**" and both of its signing sentences, and my "**Verdict: SAFE, and RULING 123: NO.**". Each is found verbatim in `DOOR-APPEALS-a-r4-5063.md` and `DOOR-APPEALS-b-r4-5064.md` (`grep -c -F` = 1 each).
- **The door's condition** is carried, but in a wider paraphrase (A2).
- **The revert order.** The maker's 12-commit list equals `rev-list 3a45ca946..39f4e7ac6` newest first (diff rc=0). The note's own list ends at `c53ad7f69` (A3).
- **The post-resume correction** (`39f4e7ac6`): "round 6 adds one campus, T9". That is true: `git diff` adds one `T9 =` line, and T8 is from 5b. It records the cut (≈14:15 on Oct 12) and the resume (01:46 on Oct 13).

## 6. Modules and tools (`SPINE_TEST_WORKER=5064`, one per call)

| module | result |
|---|---|
| test_appeals | `Ran 35 tests in 68.305s` / OK |
| test_member_door | `Ran 6 tests in 24.220s` / OK |
| test_journey_1_member_reports | `Ran 1 test in 30.450s` / OK |
| test_journey_5_verifier_establishes | `Ran 1 test in 26.099s` / OK |
| test_suite_integrity | `Ran 6 tests in 65.871s` / OK |
| test_fictional_register (indexed copy) | `Ran 13 tests in 14.314s` / OK |
| test_stranger (indexed copy) | `Ran 34 tests in 6.303s` / OK |
| test_capability_ledger (indexed copy) | `FAILED (failures=1)`; its one distinct refusal is `J-1.outsider: route GET /api/reports/{report_id} is not in the app's served routes` (MB-1's by-design red) |
| test_migrations | `Ran 10 tests in 0.566s` / OK |

- **archmap:** "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" (exit 0).
- **The person-data guard** (`pii.non_fictional_pii`, path by path, no exemption) over `3a45ca946..39f4e7ac6`: 7 paths, **268 added lines**, findings `[]`.

## BLOCKING
**None.**

## Advisory
- **A1. W1 passes green: no byte compare pins the report page of an unheld anchored contest (a campus with no holder).**
  - The cure pins the four answers on a held contest in `received`, and the un-anchored unheld page.
  - A leak keyed to that pairing needs deliberate code; the renderer handles contests uniformly.
  - One more `_whole` case on campus T2 would close it.
- **A2. The register carries 5063's condition in a wider paraphrase.**
  - 5063 wrote: no record "may say her page answers \"why not\"".
  - The note forbids saying it answers "the covenant's whole question, 'was I covered, and why not?'". A record claiming only "why not" could pass the note's wording.
  - Quote the condition verbatim. Ruling 263 now answers item 38's reason (seated per-outcome sentences in round 7), so the condition holds until those sentences land.
- **A3. The register has no single revert list of all 12 round-6 commits.**
  - The round-6 note's list ends at `c53ad7f69`.
  - The post-resume correction `39f4e7ac6` carries no revert line.
  - The maker's report gives the full 12, which match `rev-list`.
- **A4. My round-4 A5 is now ruled design (ruling 261).** It stays open only until D12 is widened at the weekly lock to "see this page and contest in your name".

## Could not verify
- **Ruling 123's condition 1:** door 5063's signature over `8597d395…`, and the founder's digest.
- **Other oracles:** CI's Python 3.12 (everything here ran on 3.14.3), the full oracle, a real `tools/stranger.py` replay, a real browser, and test_governed_handoff.
- **The web suite:** not run this round. No web file changed (`git diff --stat` over `web/` is empty in the 7-file numstat).

SAFE
