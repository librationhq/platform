*Saved verbatim by the orchestrating hand from worker 5077's round-2 SubagentHandback message (DOOR-EM1-b round 2, the ruling-64(b) and ruling-123 door over EM-1's round-2 delta 50385f18f..a947eb415; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:07 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5077, round 2: the ruling-64(b) and ruling-123 door over EM-1's round-2 delta `50385f18f..a947eb415` on `claude/em1-recut-5072`

## Opening (measured)
- **Who and what:** door 5077, Claude Opus 5.5, worker id 5077, report-only. I built none of round 2, I spawned no agents, and I wrote nothing in W, H or C.
- **Clock** (`date`, IST): started Mon Oct 12 06:53:46 2026, before the brief's "past 07:00"; this is the reading the clock gave. Closed Mon Oct 12 07:03:15 2026.
- **W at start:** HEAD `a947eb41512b0e1892e9c627da6f20132fcda539`, as the brief expects. `status --porcelain --ignored` gave one line, `!! web/node_modules/`. Containers named 5077: 0.
- **My leftovers at start:** round-1 scripts, logs and diffs under `<S>/5077/`. No export, no tar, no container.
- **The delta:**
  - `git log 50385f18f..a947eb415` lists nine commits: e125285c3, cd233dfbb, 2abc977d1, 4af6affa8, 4c9edc7c9, 00164e167, 12aa1bebd, a435fa7a9, a947eb415.
  - `git diff --stat` gives `5 files changed, 285 insertions(+), 10 deletions(-)`, all five `M`: the register +56, console_api.py 6 lines, test_overlay_release.py 183 lines, Holds.test.tsx 23 lines, Holds.tsx 27 lines.
- **The exports:**
  - `git -C W archive … ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` of `a947eb415` and of `50385f18f`. Walled names in each `tar -tf`: `0` and `0`. Each holds 1768 files.
  - An indexed copy of the tip (`git init`; `add -A` with `core.hooksPath=/dev/null`; nothing committed) also lists 1768 files.
- **I read the maker's round-2 report whole.**

## 1. Multisets, base `50385f18f` against tip `a947eb415`
I used my round-1 scripts unchanged (`astcmp.py` for the multiset by `ast.walk`, `direct.py` for counts by 32c's definition).

| | test_overlay_release.py | Holds.test.tsx (text) |
|---|---|---|
| tests | 14→16 (direct and by walk) | `^\s*it\(` 27→27; `it.each` 2→2 |
| helpers | 13→13 direct; 14→24 by walk (the new ones are W-L1's nested `_Paused`/`_Seam` methods, `connect` and `run`) | — |
| assertion calls in test methods | **137→151** | `expect(` **80→84** |
| helper calls | 5→5 | — |
| markers | 0→0 | `.skip/.only/.todo/xit/xdescribe`: 0→0 |
| base-only calls | **0** | base-only `expect(` lines: **0** |
| tip-only calls | 14 (below) | 4 (below) |

- **The maker's figures reproduce:** 14→16, 13→13 and 137→151; `it` 27→27 and `expect(` 80→84.
- **The one removed line in test_overlay_release** is `_, web_there = gh.cutc_card(self)`, which moves below the lone beat. It is not an assertion.
- **The one removed line in Holds.test.tsx** is `const { container } =` → `const { container, queryAllByText } =`. It is not an assertion.
- **No older text assertion was dropped.** The two H-1 whole-text pins are pure additions: `comm -23` of the sorted `expect(` lines, base against tip, prints nothing.
- **The 14 added Python calls:**
  - leg 12: `…get("phase"), "manual_required", "FIXTURE: the lone beat did not take the text")` and `self.assertEqual(gh.cutc_store(path, other), ([], {}), "the text sent when it was alone on the campus")`;
  - W-B1: 6 calls, among them two `assertRaises(ValueError)`;
  - W-L1: 6 calls.
- **I4b-live adds no direct call.** It calls the nested `refuses`, whose three assertions are unchanged.
- **Every added site is quoted verbatim in the note** at CHECKER_CHANGES `:829-847`. I checked the four `expect` texts and the two leg-12 assertions against the diff, and they match. W-L1 and W-B1 are named there as "two new methods, added coverage" rather than quoted call by call. Their calls are all additions.

## 2. Ruling 123
- **Nothing bound moved.** `git diff --quiet 50385f18f a947eb415 -- tools/stranger_sources.json packages/spine/tests/test_journey_1_member_reports.py tools/stranger.py packages/spine/tests/stranger_capture.py` gives rc=0. None of the five round-2 files is among the contract's 14 bound files (listed from the tip's contract).
- **The digest still matches.** `shasum -a 256` of journey 1 at the tip gives `c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105`, which equals the contract's bound value. `check_source` over the tip export gives `PASS: 14 files, required_ids 6 reviewed_base ac26388c`, rc=0. `test_stranger` gives 34 OK (item 7).
- **The note's claims about me are true to my round-1 report** (saved at `H/…/journeys/DOOR-EM1-b-5077.md`, read at the cited lines):
  - condition 2 is quoted from `:96`, verbatim;
  - condition 4 is quoted from `:82`, verbatim (the REFUSED line with main's contract on a planted root, rc=1).
  - "Re-run at this head" is accurate. The *first* recording of the refusal was the maker's, at 01:28:30, and I re-ran it.
  - The note's other citations of my report check out: `:95`, `:159` "**None.**", `:167` (my A2's ceiling sentence) and `:188-189` "NO"/"SAFE".
- **Condition 1, only what I can see:** door 5079's line at `DOOR-EM1-a-5079.md:148` reads as the note quotes it. I did not read 5079's report whole, so I do not establish what it does or does not sign.

## 3. W-L1 (`12aa1bebd`): the seam is entirely in the test
- **The seam is test-side.** `_Paused` wraps a cursor, and `_Seam` wraps a connection whose `cursor()` returns `_Paused`. Both are classes nested inside `test_W_L1_…`. `_Paused.execute` sets `read` and waits on `go` after the first statement starting `SELECT overlay FROM spine.cards`.
- **It uses an existing parameter.** The seam reaches the product only by being passed as `record_contact_attempt`'s existing `conn` parameter; round 1 already gave that function that signature. Connection B runs the unchanged `confirm_handoff`. The observer polls `pg_stat_activity` on the test's own connection.
- **No product hook was added.**
  - `git diff --quiet 50385f18f a947eb415 -- packages ':!packages/spine/tests' ':!packages/spine/api/console_api.py'` gives rc=0. Over the product, only `console_api.py` changes.
  - Its diff is one docstring hunk (`2abc977d1`, +5 −1, the name-ceiling sentence). `astneutral.py` confirms: "AST-equal with docstrings neutralised: True".
  - `record_contact_attempt`'s bytes are unchanged (`triage/` rc=0).
- **No product seam to name.** The one coupling is that the pause keys on the product's SQL text prefix (A3).

## 4. My A2's ceiling (`4c9edc7c9`), re-driven once
- **The sabotage**, in a copy of the tip export (`r2sab/`), never in W:
  - In `triage/handoff.py`'s beat, right after the pass-1b `_isolated(…_discover…)` call, if `fake is not None` and no card on the campus is at `contact_attempted`, the code writes an `'accepted'` call row for the texted card into the fake's store.
  - My `sabotage_lone.py` applied it, asserting that its anchor occurs exactly once. This matches the maker's class of sabotage, written independently.
- **New leg 12, under the sabotage:** `line 474` / `AssertionError: Tuples differ: ([], {'accepted': 1}) != ([], {})`, `Ran 1 test in 20.093s` / `FAILED (failures=1)`. **RED.**
- **Pre-round-2 leg 12** (`50385f18f`'s test file laid in, `cmp` rc=0), under the same sabotage: `Ran 1 test in 20.042s` / `OK`. **GREEN**, so the ceiling was real.
- **The unsabotaged tip is green:** the whole module in item 7 gives 16 OK.
- **Answer: the ceiling is closed as I wrote it, and narrowed as a class.**
  - The lone beat refuses "sends only when no other eligible card shares its beat".
  - The second beat's `calls == {"accepted": 1}` refuses a send for the text when the web card is present.
  - Leg 12 still drives only those two campus compositions (text alone; text plus one web card) with a live fake. A defect keyed on any other composition is not driven there (A1).

## 5. My A4 (`00164e167`): I4b-live
- **The third assertion can now fail; after I7 it could not.**
  - `staged` is read after I1, while card (a) is `contact_attempted` and live.
  - A refused attempt that was nonetheless sealed would raise the count. After I7, nothing could be staged on a dead hold, so the assertion there was vacuous.
- **It is not independently load-bearing against the obvious sabotage.**
  - The third assertion is reached only when the 422 passes.
  - A sabotage that answers 422 and still stages (the person-data belt moved after the act) is refused first by I4's own third assertion. I4 runs the same `refuses` on the same live hold before I4b-live.
  - So I4b-live's third assertion catches distinctly only an E.164-specific post-seal check.
- **I4b-live's own biting assertion is the 422.** The maker measured it red with the E.164 branch removed (`200 != 422 : I4b-live`). I did not re-drive that.

## 6. The register note (`a947eb415`)
- **Append-only:**
  - one hunk, `@@ -807,0 +808,56 @@`;
  - the base's 807 lines are byte-equal to the tip's first 807 (`cmp` rc=0);
  - the file is 863 lines at the tip.
- **The 32c append** (`:818-821`) quotes door 5079's reverse-direction measurement with its path, `DOOR-EM1-a-5079.md:128-129`, and its reading at `:131`. I checked those lines in H's file:
  - `:128` is the FAIL at `line 477`;
  - `:129` is the PASS of main's shape;
  - `:131` is "The replacement is the precise form, not a weakening."
  - The design-door citations also check: `DOOR-EM1-design-5078.md` `:40`, `:142`, `:194`, and 5079's `:188`, `:224`.
- **The counts** are as in item 1.
- **The partition**, through my `shards.py`, which imports `evals/statespec_shards.py` from the export and calls `discover`, `partition(mods, 6)` and `check_complete`, never `main()`:
  - tip: `154 [26, 26, 26, 26, 25, 25] []`;
  - main's `packages/spine/tests` from `a2eed0dfb` (via `SPINE_TESTS_ROOT`): `154 [26, 26, 26, 26, 25, 25] []`;
  - the two shard lists are `cmp`-equal (rc=0);
  - `git diff --diff-filter=A --name-only a2eed0dfb..a947eb415 -- packages/spine/tests` lists 0 files.
- **The advisories not taken are named** at `:857-862`: my A1 and A3, 5079's A1, 5078's A4, A7 and A8, and 4801's A3, A6 and A7.

## 7. Modules, one per call, each rc=0
Each run used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5077 PYTHONPATH=<copy> python3 -P -m unittest …`.

| module | copy | result |
|---|---|---|
| test_overlay_release (`-v`) | export | `Ran 16 tests in 61.016s` / `OK`; W-I1, W-B1, W-L1, W-E1 and W1 each `… ok` |
| test_human_act_actor | export | `Ran 10 tests in 20.044s` / `OK` |
| test_console_route_guard | export | `Ran 9 tests in 0.029s` / `OK` |
| test_suite_integrity | export | `Ran 6 tests in 37.356s` / `OK` |
| test_stranger | export | `Ran 34 tests in 5.222s` / `OK` |
| test_fictional_register | indexed copy | `Ran 13 tests in 12.036s` / `OK` |

**The person-data guard** (`packages.spine.pii.non_fictional_pii` from the export) over the 285 added lines gives `[]`. Per file it also gives `[]`: register 56, console_api 5, overlay test 182, Holds.test 22, Holds.tsx 20. I4b-live's probe is written as fragments assembled at run time.

## 8. Close
- **W:** HEAD `a947eb41512b0e1892e9c627da6f20132fcda539`; porcelain `!! web/node_modules/` only, unchanged.
- **Docker:** containers named 5077 `0`; volumes `0`.
- **Deleted with `rm -rf`:** `r2tip/`, `r2base/`, `r2idx/`, `r2sab/` (the sabotage copy), `mainroot/` and both tars.
- **Remaining under `<S>/5077/`:** scripts, logs, the shard JSONs and the added-line files.

## Correction to my round-1 report (append-only)
My round-1 table labelled Holds.test.tsx's tests "`it(` 27→29" (main → `50385f18f`). That regex counted `it(`, `it.each(` and `test(` lines together. By `^\s*it\(` alone the figure is 25→27, with `it.each` 2→2. No conclusion changes.

## RULING 123
**NO.** Round 2 moves no bound file and no part of the instrument: the contract, journey 1, `tools/stranger.py` and `stranger_capture.py` are unchanged (rc=0). Journey 1 still hashes to the bound `c3284e34…`, `check_source` passes, and `test_stranger` gives 34 OK. My round-1 NO stands on the same bytes.

## BLOCKING
**None.**

## Advisory
- **A1. Leg 12's composition ceiling is narrowed, not gone.**
  - Measured: the lone beat closes "sends only when no other eligible card shares its beat". The old leg is green under that sabotage and the new leg is red at `:474`.
  - Still undriven with a live fake: a defect keyed on another *texted* card sharing the beat, or on more than one eligible card. W2 and W-E28 hold many texted cards but run with no seam.
  - Name this in 32c's append, or leave it as disclosed here.
- **A2. I4b-live's third assertion is non-vacuous but redundant with I4's against a belt-after-act sabotage.**
  - Its distinct bite is the 422.
  - The note's phrase "`refuses`' own three assertions" is true, but it should not be read as three independent teeth for the E.164 form.
- **A3. W-L1's seam keys on the product's SQL text,** `sql.startswith("SELECT overlay FROM spine.cards")`.
  - If the act's lock read is reworded, the seam never pauses. The test then fails safe at `read.wait(30)` ("FIXTURE: the attempt never reached its card read") rather than going silently green.
  - Its docstring could say so, for the next hand that edits `record_contact_attempt`.
- **A4. Still standing from round 1:**
  - None of the nine round-2 commits carries a `Landing-Basis` trailer (the maker says so). The landing must supply it.
  - 32b's condition 1 remains with the ordinary door, as the note itself names.

## Could not verify
- **5079's report:** I did not read it whole, so I do not establish whether it signs journey 1's bytes. I read only its cited lines.
- **Not driven by me:** W-L1's σ (dropping `FOR UPDATE`), W-B1's two σs and I4b-live's E.164 σ. These are the maker's measurements.
- **Not run by me:** vitest and `npm run build`. The two H-1 pins and the H-2 additions are read, not run.
- **Not judged:** the Holds.tsx and console_api word changes are the design door's and the ordinary door's. I confirmed only that they are words (AST-equal with docstrings neutralised, for console_api).
- **Scope of the indexed run:** `test_fictional_register` ran in the indexed copy, which excludes the three walled directories.
- **The sabotage:** it wrote a call row into the fake's store. It was not a real `accept` path, which no texted card can reach without an attempt and a permit.
- **Environment:** CI (Python 3.12) was not run. Every figure here is local, Python 3.14.3.

SAFE
