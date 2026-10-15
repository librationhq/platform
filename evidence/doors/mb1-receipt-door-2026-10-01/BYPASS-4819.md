*Saved by the orchestrator from bypass door 4819's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# BYPASS DOOR 4819: MB-1's bound file (journey 1, ruling 123) and the ledger rows (ruling 64)

## Basis
- **Who I am.** I am bypass door 4819 (Claude Opus 5.5). My definition pins extra-high effort. The founder asked for high, and I ran as defined. I made none of what I judge: not the plan, not the witnesses (maker 4766), not the build (maker 4795), not the drafted rows. I spawned no agent. I pushed nothing and used no `gh` and no network. I did not read the verdicts of doors 4818 or 4820.
- **Clock** (`date`, IST): began Thu Oct 1 07:29:58 IST 2026; closed 07:57:33 IST.
- **Tips** (verified in W2's object store):
  - Tip `c9d9b1cc26536a7b36501d8d67e0cf443e8c2131`, tree `cdf1b668ee63a17534119ca6044ffb145a5d2a1e`.
  - Witness tip `604cfc7d1cfa08911b16f6aebc1dafbfa29f94de`.
  - r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd`.
  - `git log d3c31be4..c9d9b1cc` lists 9 commits.
- **Worktree.** My own detached worktree at `<S>/4819/wt`, made from W2. I never touched the maker's worktree.
- **Read whole:**
  - both briefs;
  - journey 1 at the tip (all 935 lines);
  - `packages/spine/api/receipt_door.py`, and the `app.py` diff from r17;
  - `exchange/TESTING_DOCTRINE.md`;
  - `exchange/THE_HANDOFF.md` §2, §3, §4.7 and §8 (with §8.8);
  - `STANDING_AUTHORITY.md` rules 28, 36 and 38;
  - rulings 64, 89, 123, 125, 142 and 144;
  - the ledger's header and law;
  - `test_capability_ledger.py` lines 1–720 and its truth test.
- **Read in part:**
  - `CHECKER_CHANGES.md`: all headings, and entries 12, 14, 23 and 24 whole;
  - PLAN-V2: change table, incumbent witnesses, J1, M1/M2, §6 D-1…D-16, and line 158;
  - door 4740's REPORT A7–A10 and V2-RECHECK A3–A9;
  - maker 4766's REPORT lines 1–259;
  - maker 4795's REPORT, located by grep: refusal, ledger and register lines;
  - `test_member_door.py` lines 1–325 and 405–558.
- **Not read:** the makers' briefs.

## Part A — ruling 123 on journey 1: "does this bind unreviewed bytes or weaken the instrument?"

### Part A · 1 — the bytes
- **Witness tip and tip are identical.** Blob `15508a5e904f…` at both. `git diff --quiet 604cfc7d c9d9b1cc -- <file>` exits 0. sha256 is `ed6c17f0460381d31afd36a3d05f4f4e4752f0cd0f474e8b0e14060e5b86aa16` (git show and `shasum`), which equals the builder's claim.
- **At r17:** blob `5c3353caf`, sha256 `65c7ab56d8c6…713c51d`.
- **One commit touches it** over `d3c31be4..c9d9b1cc`: `858887d9b` (maker 4766), numstat +156 −44. The builder touched no byte of it.
- **Nothing else bound moved.** Each of the other 13 bound files, and `tools/stranger_sources.json`, gives `git diff --quiet d3c31be4 c9d9b1cc` exit 0.

### Part A · 2 — the hunks against r17, each judged
1. **`SESSIONLESS` (:208–242).** `"GET /api/reports/{report_id}"` → `"GET /r/{receipt}"`, plus a dated comment.
   - By AST, 23 → 23: removed only the old read, added only `GET /r/{receipt}`.
   - Cross-run of the test's own rule (`_resolved()` + `_is_gated`, SPA key set aside):
     - on the tip tree, the tip pin is equal and the r17 pin is not (missing `GET /api/reports/{report_id}`, extra `GET /r/{receipt}`);
     - on the r17 tree, the reverse.
   - The move equals the product's one-for-one route replacement. It is necessary and minimal.
2. **④'s list (:556).** `["GET /api/reports/{report_id}", "POST /api/reports", "POST …/deflection-rendered"]` → the two POSTs.
   - Necessary: the route is gone. It refuses strictly more than before: it now refuses the retired read's return.
3. **④'s probes (:562–575).**
   - `nowhere` moves from `GET /api/reports/{uuid4}` to `GET /r/` + 43×"A".
   - "Her report id equals nowhere" was a `.json()` comparison on the old read. It is now `(status, raw text)` equality on `/r/{report_id}`: the same property ("her id opens nothing"), compared more strictly.
   - Added: her receipt opens on a second `TestClient` (200, exact received texts).
   - Necessary, plus one positive addition.
4. **① (:470).** `assertIsNotNone(receipt.get("receipt"))`. An addition.
5. **The sweep's `ids` gains `"receipt"` (:640).** Necessary: the sweep substitutes `{receipt}`.
   - It now asks `GET /r/{receipt}` with her real receipt and raw-checks a real page: no contact, no words, no id.
   - That page is the first card's routed state; σ3c below goes red at :654.
   - At r17 the same sweep asked a flat 404. This is stronger.
6. **⑥/⑥b: `untold` → `shown`, and `told` changed (:722–850).**
   - r17's `untold` asserted `(status, json) == (404, nowhere.json())` at four steps: triaged, not_campus, reopened, routed. That is whole-answer equality.
   - `told` asserted the exact JSON `{"state","words"}`.
   - The tip's `shown` asserts `(200, _page_texts(r.text)) == (200, texts)` at five steps. `_page_texts` reads only `<p>`/`<h1>` text.
   - The kept-words raw loop (`OKAFOR, SEAT, "boiler", "smoke", fire`) is unchanged, and still only at the returned step.
   - Changing these was necessary: the door now lawfully answers 200 with a status. The replacement is narrower than necessary. It is **B1**.
7. **`_PageTexts` / `_page_texts` (:257–291).** New, 35 lines, imported by `test_member_door` (plan A5).
8. **Imports.** Added `html.parser` and `ride_back`; removed `uuid`, which is now unused.
9. **Docstring and comment spans.** Words, each marked "(corrected 2026-09-30, words only, by maker 4766 …)". I read every one against the tip's bytes and found them true of the product. The exception is the `shown` comment: "whole, and nothing else", and its message "in its words and no others" (B1).

**Assertion count** (AST, `assert*` calls):
- r17: 96. Tip: 97. Per type, `assertIsNotNone` +1; every other type is equal.
- Sources removed (4): ④'s old list, the old read equals nowhere, `untold`'s body, `told`'s JSON.
- Sources added (5): ④'s new list, `by_id` raw equality, `opened` on another client, `shown`'s body, `assertIsNotNone`.
- Executions per run on the ⑥/⑥b steps: 4 `untold` + 1 `told` at r17; 5 `shown` at the tip.
- **No assertion is deleted without a successor.** One family is loosened: B1.

### Part A · 3 — sabotages
Each sabotage was applied uncommitted in my worktree and restored with `git checkout`. `status --porcelain` was empty after each. Container `spine-intake-test-pg-4819`.

| σ | change | result |
|---|---|---|
| unsabotaged tip | — | journey 1 `Ran 1 test in 25.179s` · `OK`; `test_member_door` `Ran 6 tests in 22.963s` · `OK` |
| σ1 (revert the swap alone) | the retired `GET /api/reports/{report_id}` re-added beside the door | journey 1 red at :556 (④'s list); `Ran 1 test in 19.244s` · `FAILED (failures=1)` |
| σ2 | `read()` accepts a 36-character report id | journey 1 red at :572; `FAILED (failures=1)` |
| σ4 (widen the pin by one) | a second session-less route `GET /r/{receipt}/raw` | journey 1 red at :633: "'GET /r/{receipt}/raw' : a session-less route the census classifies was added or removed" |
| σ5 (remove a guard the unit adds) | the MAC's `compare_digest` removed | journey 1 `OK`; `test_member_door` red (M2, `FAILED (failures=1)`) |
| σ3 (mine) | reopened page only: `<span>{card_id}</span>` outside `<p>` | journey 1 `OK` (26.122s); `test_member_door` `Ran 6` `OK`; `test_deflection_channel` `Ran 12` `OK`; `test_disposition_preflight` `Ran 6` `OK` |
| σ3b (mine) | the same on the not_campus page | the same four modules all `OK` (23.651s / 21.609s / 23.621s / 24.757s) |
| σ3c (mine) | the same on the routed page | journey 1 red at :654 (the sweep's `with_ids`); M1 red at :182 |
| σ_r17 (mine, on r17) | r17's old read leaks the card id at `closed_not_campus` and `reopened_for_correction` | r17's journey 1 red at :694 via `untold` :625; `Ran 1 test in 30.440s` · `FAILED (failures=1)` |

- σ5: the replay does not witness the capability's MAC; M2 does. At r17 there was no capability, so this is not a loss.
- σ3 and σ3b are live. A direct probe of `render()` under each σ finds the id in the raw page (`True`) and absent from `_page_texts` (`False`).
- By `git grep` of the tests and `web/src`, those four modules are every Python reader of `/r/`. The web W1 test reads only the link.

### Part A · 4 — what the stranger's replay proves at r17 and at the tip
**At r17**, journey 1 proved:
- the member's one read, keyed by the report id the open queue serves, gives anyone holding her ids exactly the flat 404 of an id that names no report;
- this holds at ④ and at four ⑥/⑥b steps, by whole-answer equality;
- at the returned step it gives one exact JSON, with none of the contact, the seat, her words or the card id.

**At the tip**, journey 1 proves:
- the web receipt carries a key;
- her receipt opens her report's status on a second client (exact received texts);
- her report id at the door gets byte-for-byte the refusal of a link that opens nothing;
- the member surface `/api/reports` has no read, and the session-less set is pinned;
- the routed page of her first card names no contact, words or id anywhere in the body (the sweep);
- the fire card's page at five steps says exactly the expected `<p>`/`<h1>` words, with the returned step also raw-checked for five kept items;
- ⑦ and ⑧ are unchanged: the export is still verified GREEN by the published CLI in its own process, and refused RED when re-attributed.

So a stranger now sees her status page open, on a fictional campus. **It proves more about the door, and less on one property.** At the received (triaged), not_campus and reopened steps, the replay no longer proves the page shows nothing beyond its words. At the not_campus and reopened steps, no test in the suite proves it (σ3, σ3b).

### Part A · 5 — planted roots (built from git objects in `<S>/4819/rootA|B|C`)
Each root runs `tools/stranger.check_source(root=…)` imported from the tip.
- **rootA** (r17's contract over the tip's 14 files): `REFUSED — source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`. A per-file digest scan finds only journey 1 differing.
- **rootB** (the same contract with journey 1's digest moved to `ed6c17f0…`): `PASS, 14 files bound`. The diff against r17's contract is exactly one line; `reviewed_base`, `required_ids` and the other 13 digests are unchanged.
- **rootC** (control: r17's contract, r17's journey 1, the tip's other 13 files): `PASS, 14 files bound`.
- **`test_stranger` at the tip:** `Ran 34 tests in 1.669s` · `FAILED (errors=44)`. All 44 are journey 1's refusal.
- **With rootB's contract applied uncommitted:** `Ran 34 tests in 5.784s` · `OK`; then restored.
- **The refusal recorded first:** the builder's `<S>/4795/logs/tip-check-source.log` (mtime Oct 1 03:27) reads "check_source: REFUSED — source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py", contract `65c7ab56…` → tip `ed6c17f0…`. No re-binding exists yet, so the refusal precedes it.

### Part A · 6 — EM-1 and EM-2 overlap; what the landing order owes
- **MB-1's hunks against r17** (old side): 35, 46–47, 80–84, **102–103**, 120–122, 137–147, 176–183, 222, 396, 451–472, 537, 619–628, 678–702, 714–717, 738.
- **EM-1** (`claude/em1-texted-end-build-4788`, on r17): one hunk, old 92–101 → new 92–112 (the J-1.distress bullet).
- **EM-2** (`claude/em2-reserved-word-build-4759`): **not on r17**. Its merge-base is `aec4670b`, and r17 adds two journey-1 commits after that (`d302104c9`, `8255e63d9`). Its one hunk is `aec4670b`'s 107–108 → 107–113, the same text as r17's 109–110.
- **No line ranges overlap, but MB-1's 102–103 abuts EM-1's 92–101.** `git merge-file` over scratch copies gives:
  - MB-1 + EM-1 over r17: exit 1, one conflict spanning both bullets;
  - MB-1 + EM-2 over `aec4670b`: exit 0;
  - EM-1 + EM-2 over `aec4670b`: exit 0.
- **What the landing order owes:**
  - Every landing after the first changes journey 1's bytes, so it owes its own ruling-123 cycle: refusal recorded first, an ordinary door on the new bytes, a bypass NO, one digest.
  - For whichever of MB-1 and EM-1 lands second, that is not a mechanical digest re-cut: the merged docstring is hand-resolved bytes no door has read.

### Part A · 7 — answer
- **Unreviewed bytes:** NO, if door 4818 signs exactly `ed6c17f0…` (could not verify).
- **The contract mechanism:** not weakened.
- **Journey 1:** one assertion family is loosened (B1).
- **Answer to ruling 123's question: YES.**

## Part B — ruling 64 on the ledger instrument and the drafted rows

### Part B · 1 — the claim matches its bytes
- `drafted.diff` sha256 begins `fb6e48bf4476c085`, and `CAPABILITY_LEDGER.drafted.md` begins `08eedb5fa8edb34f`. Both match the builder's report.
- The diff's base index `d83491258` is the tip's ledger blob `d834912582443cf3…`.
- `patch` of the tip's ledger with the diff gives a file that `cmp`s equal to the drafted file (exit 0).
- It changes 5 lines (+5 −5): two count lines and the rows J-1, J-1.interrupted and J-1.outsider. The ledger and its test are unchanged r17 → tip.

### Part B · 2 — runs
- **Tip as is:** `Ran 3 tests in 0.720s` · `FAILED (failures=1)`. One refusal: "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes".
- **Drafted rows applied uncommitted:** `Ran 3 tests in 0.704s` · `OK`. Restored with `git checkout`; clean.
- **Counts:** the test's own `counts_block` over the drafted table gives GREEN 59, AMBER 60, RED 63, WAITS-FOUNDER 12, SCOPE-PHASE-2 12, SCOPE-PHASE-4 2, SCOPE-PHASE-5 3, SUPERSEDED 1. That sums to 212, equal to `rows: 212`.
- **Cross-run on the r17 tree:** r17's ledger `OK`. The drafted ledger is refused four times:
  - J-1's route;
  - J-1's witness module `tests/test_member_door.py` does not exist;
  - J-1.interrupted's route;
  - J-1.outsider's route.
- **Route table via `_resolved()` at the tip:** `GET /r/{receipt}` served `True`; `GET /api/reports/{report_id}` served `False`.
- **Seven planted lies,** each run through the test's own `_refusals`:
  - the drafted rows as is: 0 refusals;
  - L1, counts left 59/64: refused ("counts … differs");
  - L2, J-1.interrupted reverted alone to RED: refused ("RED names a mechanism the tree has");
  - L3, AMBER with no witness: refused;
  - L4, AMBER with no mechanism: refused;
  - L5, a witness test that does not exist: refused;
  - L6, J-1.outsider back on the retired route: refused;
  - L7, J-1.interrupted claimed GREEN: refused twice.

### Part B · 3 — each moved cell against the ledger's rules
**J-1**
- Capability: the retired-read sentence is replaced by the receipt-link sentence. "a texter is given no link yet (MB-1s)" is true: ②'s SMS reply assertion is unchanged.
- Mechanism: gains `route:GET /r/{receipt}`, which is served.
- Witness: gains M1 `test_member_door.py::MemberDoor::test_a_MEMBER_holds_her_RECEIPT_from_REPORT_to_CLOSE`. It exists. It is not E\*, and the row claims no GREEN.
- Evidence and state (AMBER): unchanged.

**J-1.interrupted**
- Mechanism `—` → `route:GET /r/{receipt}`.
- Witness: empty → journey 1. Journey 1 runs green at the tip (`Ran 1 test in 25.179s` · `OK`).
- Evidence: empty. The header allows that ("It may be empty").
- RED → AMBER is earned under the header's AMBER rule: mechanism and witness are named, and the capability says only part is built.

**D-14's sentence** (PLAN-V2.md:591) is reproduced: "returning with the link, on any device or day, reads her status; a link lost before keeping it still leaves only a new report", with the parenthesis widened to "(MB-2's code door is the later cure)". It is true of the bytes:
- The token is the report's 16 bytes plus a 16-byte HMAC over domain, tenant and report, with no time field (`receipt_door.py:151-164`).
- The route takes no session.
- ④ opens her receipt on a second client, and refuses her report id (σ2 red).
- No other member read exists (σ1 and σ4 red).
- It holds on a fictional campus and while the session secret is unrotated (A3).

**J-1.outsider**
- Mechanism: route swapped.
- Witnesses: unchanged.
- D-1 is quoted verbatim. It equals, whitespace-normalised, PLAN-V2.md:158 and the module docstring (`receipt_door.py:36-39`): "one key, no keyring", matching the code's `ponytail:` at `:152`.
- Its other claims are true of the bytes: keyed by the capability and never by the report id (σ2); back in triage it says so; seated where slots fill, drafts marked.

### Part B · 4 — answer
No drafted word moves a row on a missing witness, names an absent mechanism, cites an untracked path, or leaves counts that do not sum. The test itself is untouched and refuses each planted lie. **Answer: NO.**

## What a person sees
Read through the product's own render, at the tip, as `_page_texts` gives them:
- **Received:** "If this is an emergency, call 911 or campus safety now." · "Report status" · "We have your report. It is with the campus. This page will say what happens next. DRAFT — not seated" · "You do not need to report it again. DRAFT — not seated" · "Anyone with this link can see this page, so keep it to yourself. DRAFT — not seated" · "DRAFT, not locked".
- **Not_campus:** his seated "Your report is not something the campus can act on.", then the drafted "If you think that is wrong, report it again and say why."
- **Reopened:** "Your report was opened again. We do not know yet what happens next."
- **Returned:** the hand's REENTERED_TRIAGE.
- **Refusal page:** "This link does not open a report here. Check that the whole link was copied. To tell the campus about a problem, make a new report."

Whoever holds her link sees the same page. Her report id alone gets only the refusal page. Today nothing else is rendered: B1 concerns the witness, not the product. Derivation and placement are door 4820's.

## BLOCKING
**B1. Journey 1's privacy assertions at three of its ⑥/⑥b steps are loosened, two of them past every test in the suite, so the re-binding weakens the instrument.**
- **The old check.** At r17, `untold` asserted `(r.status_code, r.json()) == (404, nowhere.json())` at the triaged, not_campus, reopened and routed steps. That is whole-answer equality, so any disclosure on the member's read at those steps was refused. Measured: σ_r17, a card id leaked at the not_campus and reopened steps only, turns r17's journey 1 red at :694 via :625.
- **The new check.** At the tip, `shown` (:724–732) compares only `_page_texts`, the `<p>`/`<h1>` text. Raw-body non-disclosure is kept only at the returned step (the unchanged kept-words loop) and, via the BEAT-1 sweep, at the first card's routed page (σ3c red at :654).
- **What now passes.** σ3 and σ3b each put the card id in a `<span>` outside `<p>`, keyed to the reopened or the not_campus state. Both are green in journey 1, `test_member_door`, `test_deflection_channel` and `test_disposition_preflight`, which by `git grep` are every reader of `/r/`. Liveness was proven: the id is in the raw page and not in `_page_texts`.
- **Why it is a weakening, not a necessity.** The card id, her words and her report id stay forbidden on this page (receipt_door's "WHAT THE PAGE NEVER SHOWS"; PLAN-V2 §2). r17's journey refused their appearance at those steps; the tip's refuses it only inside `<p>`/`<h1>`. The product change did not require that narrowing. The same file uses raw-text equality at :572, and the kept-words loop shows the form.
- **A false sentence lands with it.** `shown`'s comment says "whole, and nothing else", and its message says "in its words and no others". Neither is what the assertion establishes.
- **The scope.** The product is correct today: `render()` emits only escaped `<p>`/`<h1>` and the shell. The re-binding binds the right bytes and the contract is not weakened. The finding is the bound journey's witness strength. Plan door 4740's A8(ii) offered "its extracted sentences exactly" as refusing at least what the old check refused, and σ3/σ3b refute that for these steps.
- **Cure.**
  1. A maker, not the builder, makes `shown` also assert raw non-disclosure at every step: the kept loop moved into it and extended with the fire card's report id. Alternatively, `shown` compares `r.text` byte for byte with the expected page.
  2. Re-cut journey 1's digest under ruling 123, with an ordinary door on the new bytes and this question answered again.
  3. The landing re-cut already owed for EM-1/EM-2 can carry this change.

## Advisory
- **A1. MB-1 and EM-1 conflict in journey 1's docstring.**
  - Their hunks abut (EM-1 r17:92–101; MB-1 r17:102–103), and `git merge-file` reports one conflict.
  - EM-2 sits on `aec4670b`, not r17, and must be rebased; it merges cleanly with both.
  - Cure: the second of MB-1 and EM-1 to land resolves the docstring by hand, and its ordinary door reads the resolved bytes before the digest moves.
- **A2. J-1.interrupted's evidence cell is empty.**
  - At the tip, only 1 of 59 AMBER rows has empty evidence (`G-A6-a`).
  - The ledger's law reads "A state changes only by a landing whose door cites the witness".
  - Cure: at landing, name door 4818's report once it is carried under `evidence/doors/`, as J-1.outsider names DOOR-4611.
- **A3. J-1.interrupted says "on any device or day" without its two conditions.**
  - The door opens only on a fictional campus, and only while `SPINE_SESSION_SECRET` is unrotated (D-1).
  - J-1 and J-1.outsider each carry one of these; J-1.interrupted carries neither.
  - Cure: a pointer in the row.
- **A4. J-1.outsider says "at every other state it says that state".**
  - For merged and unmapped tuples the page says it cannot say where the report is (`DRAFTS["unknown"]`).
  - Cure: "…or says it cannot say".
- **A5. `_page_texts` is described as "What a person reads on a server-rendered page".**
  - It reads only `<p>`/`<h1>`: not other visible text, `<title>`, attributes or comments.
  - `test_member_door` imports it, so the ceiling is shared.
  - M5's `_says` at not_campus, reopened, unrouted, closed_unverified and unknown carries no raw `absent` of ids or words: the suite-wide gap σ3/σ3b expose.
  - Cure: name the ceiling in the docstring, and give M5 a default `absent` (an unbound file, cheap).
- **A6. The "words only" tags sit inside a behavioural change.**
  - The "(corrected …, words only, …)" spans are accurate for their own words, but the commit is behavioural.
  - The register entry must not inherit PR-164's words-only class.
  - Cure: by entry 24's precedent ("What is kept"), drafted entry (i)/(ii) should enumerate each replaced assertion and what it now refuses (④'s read and list; `untold`×4; `told`).
- **A7. The ledger rows must move in the same landing as the route swap.**
  - Otherwise the replay's sixth required test, `test_the_LEDGER_tells_the_truth`, is red on `main`. It is red at the tip by one refusal.
- **A8. Register entries owed, by precedent** (entries 14, 23, 24; PLAN-V2 D-10 (1)–(4)):
  - (i) the re-binding, with ruling 123's five conditions;
  - (ii) the census moves;
  - (iii) the preflight REPLACE;
  - (iv) the deflection rewrite.
  - The ledger moves are digest lines, not entries (ruling 125). I did not judge (iii) or (iv).
- **A9. Carry entry 23's disclosed ceiling.**
  - `reviewed_base` `ac26388c` names the original review's base, while journey 1 is judged at `c9d9b1cc`.
  - The contract's only guard is review (door 4704's A1/A3).

## Could not verify
- **Door 4818's signature on `ed6c17f0…`.** I do not read its verdict. "Binds no unreviewed bytes" holds only if it signs exactly those bytes.
- **CI's Python 3.12.** Every run was Python 3.14.3 on this machine. `web/dist` was absent, so the SPA-key branch was not exercised. Seconds are single runs on a shared machine.
- **That M1 catches a received-keyed out-of-`<p>` leak.** By reading only, not measured.
- **The full oracle and an actual `tools/stranger.py` replay.** Not run (never-line). I ran `check_source` on planted roots and `test_stranger`'s synthetic suite.
- **Register (iii)/(iv), the deflection and preflight rewrites.** Not judged. They were only run as readers under σ3/σ3b.
- **The comparison with r17.** σ_r17 is my construction; r17's coverage of other out-of-band analogues follows from its whole-answer equality, by reading.

## Closure
- **Container:** `spine-intake-test-pg-4819` (port 10320) was created and removed with `docker rm -f -v` by each run's tearDown. `docker ps -a --filter name=spine-intake-test-pg-4819` is empty. I touched no other container, including `spine-scratch-pg`.
- **Processes:** none of mine left running.
- **Scratch worktree:** removed with `git -C W2 worktree remove` (exit 0). No `4819` entry remains in `worktree list`. It was clean before removal (`status --porcelain --ignored` empty; `-B` everywhere).
- **Scratch files:** only under `<S>/4819/` (planted roots, logs, σ scripts).
- **Harness:** refused nothing.

REFUSED
YES
NO
