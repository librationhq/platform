*Labelled copy made by maker 5092 at 02:38:30 IST, 2026-10-14, for MB-1's landing: the original is `exchange/session-2026-10-11-claude/journeys/DOOR-MB1-b-5088.md` in the orchestrating hand's checkout, committed on its local session branch at `35ffbfaad` (2026-10-13 03:14:58 IST; not pushed), sha256 9da9f3d5fbbd6068be041f25c110bc4a1cb318b8d7dcbbf588f358d8387af873. The person-data guard (`packages/spine/pii.py`, which check 5 of `evals/check_landing.py` applies to every added line) refuses the original, so this copy replaces exactly 1 occurrence of the Codex lane's commit-author address (an email address the person-data register does not admit) by `[address redacted]`; nothing else differs.*

*Saved verbatim by the orchestrating hand from worker 5088's SubagentHandback message (DOOR-MB1-b, the ruling-123 and ruling-64(b) door over MB-1's re-cut, claude/mb1-recut-5080 at 98d3f142b; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:58 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5088: MB-1 re-cut `claude/mb1-recut-5080` @ `98d3f142b` (ruling 123 and ruling 64(b))

I am worker 5088 and this door is report-only. I built none of MB-1. I edited, committed, pushed and fetched nothing, ran no `gh` and spawned no agent. Every write went under `<scratchpad>/5088/`.

## Opening (measured)
- **Clock** (`date`, IST): started Mon Oct 12 06:19:16. Closed 06:54:08.
- **W's HEAD** is `98d3f142b09674b487f5176daaf3cfbb2903492c` on branch `claude/mb1-recut-5080`, and W's porcelain was empty at both start and close.
- **Base:** `rev-parse main` = `a2eed0dfb42a…`. `merge-base --is-ancestor a2eed0dfb 98d3f142b` exits 0. The range has 15 commits and no merges.
- **H's porcelain** shows the hand's five entries, unchanged at close.
- **Export:**
  - Made with `git archive 98d3f142b -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`.
  - A grep of the tar listing for walled or hold-close names (sheets/, founder-lane/, sealed-lane/, DOSSIER, crucible/ANSWERS, .env) gave `0`.
  - I also exported main's `packages tools evals verifier db` for the base-side runs.
- **Brief correction:** ruling 125 is not in `RULINGS_2026-10-11.md` (`grep -n 125` finds nothing there). It is at `exchange/RULINGS_2026-09-30.md:27-31`.

## Item 1: the bound file
- **The diff:** `git diff a2eed0dfb..98d3f142b -- tools/stranger_sources.json` changes one line, journey 1's digest, `65c7ab56…713c51d` → `d7fee6f1…fa5fe83`.
- **Fields, compared by a JSON script:**
  - top keys in order are equal: `['reviewed_base','required_ids','files']`;
  - `reviewed_base` is equal;
  - `required_ids` is equal;
  - the 14 file names are in the same order;
  - only journey 1's digest differs.
- **The digest:** `shasum -a 256` of the tip's journey 1 gives `d7fee6f1287b7f35099d4587810821da53035a49f93a6f90fe7969f3efa5fe83`, which equals the new value.
- **No other part of the checker moved.** `tools/stranger.py` and `stranger_capture.py` are not in the branch diff.
- **Red first.** I put the old digest back in the export (`cmp` against main's contract exits 0), then ran `check_source` at 06:21:08: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- **Then green.** I restored the file (`git show 98d3f142b:… | cmp -` exits 0) and ran it again at 06:21:26: `PASS: 14 files, required_ids 6 reviewed_base ac26388c`.

## Item 2: are the bound bytes reviewed? (AST, base vs tip)
- **Provenance.** `git show ed1a78abb:<journey 1> | cmp -` against the tip exits 0. The Codex independent verdict names `d7fee6f1…` at `:86` (with receipt_door at `:85` and member_door at `:87`).
  - That verdict, at `:3`, "grants no runtime, binding, product acceptance or landing authority".
  - At `:119` it lists "bypass NO" as owed.
  - `DOOR-4818.md:185` lapses door 4818's signature on `ed6c17f0…`.
  - `BYPASS-4819.md:138` answers YES, and its verdict at `:272-274` is `REFUSED`/`YES`/`NO`.
- **The counts.** Assertion calls in journey 1 go **96 → 98**, still one test, with no skip or expectedFailure marker.
  - Removed from the multiset (5): ④'s old list; ④'s `.json()` comparison of her id against nowhere; `untold`'s body; `told`'s JSON; `told`'s 5-value loop.
  - Added (7): `assertIsNotNone(receipt)`; ④'s new list; `opened` p/h1; the `opened` 7-value loop; `by_id` raw text; `shown` p/h1; the `shown` 8-value loop.
  - All 12 are quoted in 32a.
- **The seven sites 32a quotes, judged:**
  1. ④'s list: at least as strong. I re-added `GET /api/reports/{report_id}` beside the door, and journey 1 went red at `:556` ("Lists differ: ['GET /api/reports/{report_id}', …").
  2. ④'s nowhere probe: equivalent. The `404` assertion is unchanged.
  3. ④'s "her id reads as nothing": stronger. `by_id` is raw-text equality where the old one compared `.json()`.
  4. ①: an addition.
  5. The sweep's `receipt` id: stronger. The sweep now raw-checks a real page.
  6. **`untold` ×4 → `shown`: NOT at least as strong.**
  7. **`told` → `shown` at the returned step: NOT at least as strong.**
- **What sites 6 and 7 admit that the old ones refused** is B1, measured below.

## Item 3: the five checker changes by AST multiset; the narrowing
- **`test_disposition_preflight`:**
  - 47 → 50 calls; the method goes 4 → 7.
  - Removed texts: `get('/api/reports/{report}').status_code,200` ×2 and `…,404` ×1 (it runs twice in a loop).
  - Added: 6 texts, 7 calls.
  - Every one is quoted in 32c. No skip marker.
- **`test_deflection_channel`:**
  - 43 → 43 calls; the method goes 5 → 5.
  - 4 texts removed and 4 added. The snapshot assertion is unchanged text, moved into `read()`.
  - Every one is quoted in 32d. No skip marker.
- **`test_member_door`** (new): 52 calls, 6 tests, no marker. Against `e176afe09` (before the cure) it goes 51 → 52: a message change plus `assertIn(receipt, self._page_absent, …)`, quoted in 32e.
- **Who reads `/r/`.** By grep for `/r/`, `receipt_door`, `report_read` and generic `{param}` substitution, the only Python readers of `/r/` are journey 1, `test_member_door`, deflection and preflight. `test_session_tool`'s `/r/` is an unrelated path string, and `a11y.test.tsx` checks only the link.
- **The maker's state-keyed σ, re-driven** (`<span hidden>{report_id}</span>` on the not_campus, reopened and returned pages, in `app.py`'s route):
  - journey 1 `FAILED (failures=1)` at `:810` via `:738` ("her status page of her closed report discloses fixture data");
  - deflection `Ran 12 … OK`.
  - This matches the maker.
- **The narrowing question: a leak shape that main refused and NO module at the tip refuses EXISTS.** This is B2.
  - The sabotage: her words in a hidden span, only when `source_channel <> 'member_web'`.
  - A probe copy of the deflection test printed `<span hidden>Fictional channel fixture</span>` on both the received page and the returned page, and the test passed.
  - At the tip: deflection `Ran 12 … OK`, journey 1 `Ran 1 … OK`, `test_member_door` `Ran 6 … OK`, preflight `Ran 6 … OK`.
  - Main's deflection under the same leak (in its `words`): `FAILED (failures=1)` at `:268`, `{'sta[266 chars]…again. Fictional channel fixture'} != {…again.'}`.
  - Journey 1 and `test_member_door` read only web reports, so they cannot see a leak keyed to the channel.
  - **So the narrowing is a weakening, not a move.**

## Item 4: 32b, the route census
- **The set.** By AST over `SESSIONLESS`, base has 23 and tip has 23. Removed: `['GET /api/reports/{report_id}']`. Added: `['GET /r/{receipt}']`.
- **Counted the same at both.** The test's `sessionless == SESSIONLESS` (exact set) is green at the tip, so the app's census has the same 23 routes as the pin.
- **The deleted route is asserted absent, not merely left uncounted.** ④'s exact list and the exact set equality both refuse it. Measured: with it re-added, journey 1 is red at `:556`.

## Item 5: the deleted route's other tests
- **At base**, `git grep -n '/api/reports/\|ReportReadOut' a2eed0dfb -- packages web` finds the GET read asserted only in:
  - journey 1 (`:183`, `:461`, `:467`, `:470`, `:619`);
  - deflection (`:258`, `:266`, `:271`);
  - preflight (`:157`, `:159`, `:164`).
  - Every other hit is the `deflection-rendered` POST, which still exists.
- **Across the whole tree** (walls and `evidence/` excluded) the only other mentions are the map, the ledger and a `worker.py` docstring.
- **At the tip**, no test asserts on the deleted route. Only struck docstrings and the POST list remain.
- **Every site was rewritten, and each rewrite is quoted** in 32a, 32c or 32d. Nothing was deleted or left unquoted.

## Item 6: the ledger red
- **Nothing changed in the ledger or its test.** `git diff --stat a2eed0dfb..98d3f142b -- packages/spine/tests/test_capability_ledger.py exchange/CAPABILITY_LEDGER.md` is empty.
- **The drafted file** is `…/scratchpad/5080/ledger/CAPABILITY_LEDGER.drafted.md`, sha256 `cf5b2beb23bc5629…`, which matches the maker's figure.
- **Run in an indexed scratch copy** (a fresh tip extract, `git init` + `add -A`; 1,776 files, equal to the tip's tracked count outside the walls):
  - the tip ledger gives `["J-1.outsider: route \`GET /api/reports/{report_id}\` is not in the app's served routes"]`;
  - the drafted ledger gives `check()` + `_id_refusals()` = `[]`;
  - it changes 5 lines: AMBER 60→61, RED 63→62, and rows J-1, J-1.interrupted and J-1.outsider.
- **With the drafted file in place**, `test_capability_ledger` gives `Ran 3 tests in 0.684s` / `OK`.
- **It is a ruling-125 deferral, not a weakening.**

## Item 7: the Codex pick's provenance (`474625022`)
- **Author:** `Codex <[address redacted]>`, dated `Fri Oct 2 20:01:33 2026 +0530`, which is identical to `ed1a78abb`.
- **Committer:** the hand's configured git identity (name and email, not reproduced here), 2026-10-12 02:16:08.
- **Content equals the Codex commit.** `git diff --quiet ed1a78abb 474625022 -- <the five paths>` exits 0, and the pick's own diffstat is those five files, 106+/28−.
- **Hashes.** The sha256 of its three files are `6289ae20…`, `d7fee6f1…` and `674e49cb…`, equal to the body's and to the verdict's `:85-87`.
- **The message keeps** "No runtime or binding acceptance".
- **It asserts slightly more than the bytes show in two places** (A3).
  - "Nothing had ever run on these bytes before this branch" is stated as a universal fact; its source, investigator 5073, said "in any record I found".
  - The `(cherry picked from …)` line was written by hand, and the message does not say so (the maker's report does).
  - Neither claims acceptance.

## Item 8: ruling 123's remaining conditions
- **The refusal recorded first:** `284e8cb7a`'s body and 32a item 4 quote the 05:40:25 `REFUSED` before the 05:40:35 `PASS`. I reproduced both myself (item 1).
- **One digest per changed file:** one.
- **A register entry:** 32a.
- **A revert path:** the maker's newest-first list equals `rev-list a2eed0dfb..98d3f142b` exactly, 15 shas in the same order.
- **His digest:** at landing.
- **Condition 1** (an ordinary door on `d7fee6f1…`) is door 5087's and is pending. **Condition 2** is answered YES below.

## Item 9: modules (export, `SPINE_TEST_WORKER=5088`, Python 3.14.3; one per call, through a wrapper that `chdir`s into the export)
| module | result |
|---|---|
| test_stranger | `Ran 34 tests in 5.043s` / `OK` |
| test_member_door | `Ran 6 tests in 23.671s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 25.492s` / `OK` |
| test_deflection_channel | `Ran 12 tests in 23.621s` / `OK` |
| test_disposition_preflight | `Ran 6 tests in 21.105s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 42.014s` / `OK` |
| test_migrations | `Ran 10 tests in 0.486s` / `OK` |

**The person-data guard:** the tip's `pii.non_fictional_pii` over the added lines of the 11 files (git diff per path, `--no-renames --text`) gave kinds `[]` for every file, **1,386 lines in total** (17/53/299/30/28/164/632/23/83/15/42).

## Item 10: close
- W's HEAD is `98d3f142b…` and its porcelain has 0 lines, both unchanged.
- `docker ps -a --format '{{.Names}}' | grep -c 5088` → `0`.
- The export, the base export, the indexed copy, both tars and the single-file copies are deleted. Logs and my scripts stay in `<scratchpad>/5088/`.

## RULING 123 ANSWER
YES

- **The contract mechanism is not weakened.** One digest moved, the refusal and the pass reproduce, and `check_source` is unchanged.
- **Whether the bytes are reviewed is conditional.** `d7fee6f1…` is the Codex cure byte for byte. No campaign ordinary door has signed it; that is 5087's signature, pending.
- **But the bound journey's privacy witness is weaker than main's on a class the page's own specification forbids**, and nothing at the tip refuses that class.
  - `receipt_door.py:18-20` says the page never shows "any other report".
  - Sabotage: the newest other report's id in a hidden span on every status page.
  - At the tip, a probe copy printed that id on ④'s opened page and on all five ⑥/⑥b pages, and journey 1 gave `OK`. `test_member_door`, deflection and preflight were all `OK`.
  - On main, journey 1 is red at `:469`. Keyed past `received`, it is red at `:678` via `untold` `:625`.
- **This is 4819's B1 species.** Door 4819's YES was a spec-forbidden id outside `<p>`/`<h1>` getting past every test. The Codex loop closed it only for the eight values it names. 4819's own alternative, a byte-for-byte page comparison, would close the class.

## BLOCKING

**B1. Ruling 123 / register 32a: journey 1's `shown` admits a spec-forbidden disclosure that main's `untold`/`told` refused, and no module at the tip refuses it.** Main's whole-answer comparisons at the five ⑥/⑥b steps refused any disclosure. The tip compares only `<p>`/`<h1>` text plus eight fixture values: `OKAFOR, SEAT, "boiler", "smoke", fire, HALL, smoke report_id, smoke receipt`. Measured with another report's id in a hidden span on every status page: tip journey 1 is `OK`, and a probe confirmed the id on ④ and on all five ⑥/⑥b pages. `test_member_door` (`Ran 6 … OK`), `test_deflection_channel` (`Ran 12 … OK`) and `test_disposition_preflight` (`Ran 6 … OK`) are also green; they are every Python reader of `/r/`. Main's journey 1 under the equivalent leak is `FAILED` at `:469`, and keyed past `received` it fails at `:678` via `untold` `:625`. The same lists also omit the fixture's own `DESK`, the tenant id and the handoff reason "called her back…", so the ceiling is wider than "known fixture values" suggests. Today report ids are also served by the open queue (Q-13), so this is a weakness in the witness, not a live disclosure. Door 4819 counted the equally queue-served card id. Cure, which is the hand's to dispatch: `shown` should compare the raw page with the expected page, or assert that there is no element or text beyond the expected skeleton. Then my sabotage should be re-driven red, and a ruling-123 door should re-ask.

**B2. Ruling 64(b) / register 32d: `test_deflection_channel`'s narrowing weakens a checker.** The channel-neutral read-back's whole-answer JSON comparison (main `:268-269`) became a `<p>`/`<h1>` comparison. A leak keyed to the channel, her words in a hidden span on a non-web report's page, passes all four readers at the tip, while main's deflection is `FAILED` at `:268`. A probe showed `<span hidden>Fictional channel fixture</span>` live on both reads. 32c/32d's mitigation sentence, that journey 1 and `test_member_door` refuse the leak, holds only for leaks keyed to a state on values those modules list; neither module reads a non-web report. Reach today is latent, because texters get no link yet (MB-1s). Cure: the test should assert the SMS report's page byte for byte, for example as equal to a web report's page at the same state, since neither the received nor the returned page carries anything per-report.

## Advisory
- **A1. The brief cites ruling 125 in `RULINGS_2026-10-11.md`.** It is at `exchange/RULINGS_2026-09-30.md:27-31`.
- **A2. 32a says "Not run here: `packages.spine.tests.test_stranger`".** The maker's report (§7, §12) says it ran and gave 34 OK. I ran it: `Ran 34 … OK`. The register line is stale.
- **A3. `474625022`'s message overstates two things.**
  - "Nothing had ever run on these bytes" is stated as a universal fact, beyond its source's "in any record I found".
  - The `(cherry picked from …)` line was written by hand without the message saying so.
  - Neither asserts acceptance.
- **A4. 32c (preflight) is a move, not a weakening.** Main's method asserted status codes only and refused no body content. It shares B2's ceiling and its cure would fold in cheaply.
- **A5. The digest is valid on this base only.** EM-1's re-cut collides in journey 1's docstring, so whichever lands second owes another re-binding, an ordinary door and this question again (the maker disclosed this).

## Could not verify
- Door 5087's signature on `d7fee6f1…` (ruling 123 condition 1), and the founder's digest.
- The maker's clock readings at 05:40:25 and 05:40:35. I reproduced both outcomes myself at 06:21.
- That the other-report leak is live inside `test_member_door`. I did not probe it; it is live by construction, because M5 files nine reports, so every case after the first has another report.
- CI's Python 3.12: all runs were 3.14.3. The full oracle and a real `tools/stranger.py` replay were not run (never-line).
- **Disclosures:**
  - My `python3 -I` loads of `stranger.py` and `pii.py` wrote `.pyc` files into my scratch export only, which is now deleted.
  - One `ls-tree | grep -v` passed walled names through a filter unprinted.
  - No walled path was opened.

REFUSED
