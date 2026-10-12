*Saved verbatim by the orchestrating hand from worker 5064's round-3 SubagentHandback message (DOOR-APPEALS-b round 3, the ruling-64(b) door over the appeals' round 5a, 127cf5edf..f18b868ee; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:16 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5064, round 3: ruling-64(b) bypass check of appeals round 5a, `127cf5edf..f18b868ee` (`claude/appeals-4976`)

I am worker 5064. I built none of this and only reported. I wrote nothing in W or in any repository, fetched nothing, pushed nothing and ran no gate. Times are IST, read from `date`: I started at 07:07:23 and finished at 07:15:32 on Mon Oct 12 2026.

**Verdict: SAFE.** Round 5a changes no behaviour, removes no check, and both new witnesses turn red under the sabotages they answer. I also correct my own round-1 attribution of B1's regression below.

## Measured state, first
- **W:** HEAD is `f18b868ee4e967118ba8455dd352a064e2c164a5` at the start and at the end, as you expected. `status --porcelain | wc -l` printed 0 both times.
- **The round:** `git log --oneline 127cf5edf..f18b868ee` lists six commits: `5d3c89f8b`, `ce59cbac0`, `0e46f7632`, `c2f5cff5b`, `1bf83259b` and `f18b868ee`.
- **Leftovers:** 0 containers named 5064 at the start and at the end, and no export of mine left over.
- **Exports:** fresh `git archive` exports of `f18b868ee` and `127cf5edf` under `/private/tmp/claude-501/5064/`, excluding `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!**/.env'`.
  - `ls …/sheets` answered "No such file" for both, and the `ls-tree` grep for DOSSIER, ANSWERS or `.env` matched nothing (rc=1).
  - For item 4 only, I also exported `packages db` at `a4e61bb6f` and at `fcc922db1`.
  - Every export was deleted at the end; `ls` answers "No such file or directory".
- **The maker's report:** I read `M-APPEALS-4976-round5a-report.md` whole.
- **Command forms:** the same as before. Every test was `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5064 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<module>`, one per call, with absolute paths and no `cd`.
- **The size of the round:** `git diff --numstat 127cf5edf..f18b868ee`:

| file | added | removed |
|---|---|---|
| `CHECKER_CHANGES.md` | 57 | 0 |
| `appeal.py` | 14 | 0 |
| `damper.py` | 5 | 2 |
| `test_appeals.py` | 48 | 0 |
| `ReportPage.tsx` | 9 | 0 |
| **total** | **133** | **2** |

- **No behaviour changed.** I parsed `appeal.py` and `damper.py` at both tips and compared them with their docstrings stripped: `code identical without docstrings: True` for both. All 9 added `ReportPage.tsx` lines are `//` comments (0 non-comment added lines). `damper.py`'s 2 removed lines are docstring words, struck and kept.

## Correction to my earlier reports (appended; my earlier reports stand as written)
- **What I got wrong.** My round-1 report named `3c0e5dcb1` as the commit that removed the anchored content leg, in B1 and in A10. My round-2 report repeated that name in part 5. Both are wrong. The regression is `fcc922db1`'s.
- **How I got it wrong.** I picked `3c0e5dcb1` from a `git log -S'card_id is None and _same_words'` string search. That shows where the text first appeared, not where the behaviour changed. I never bisected the behaviour.
- **Re-measured now** with my own `drive_same.py`: 30 identical, then 30 varied, emergency contests from one receipt on a fresh database. `fcc922db1`'s parent is `a4e61bb6f`.

| commit | 30 identical | then 30 varied |
|---|---|---|
| `a4e61bb6f` | `{(200, 'appealed'): 30}`, **1** row | 31 rows |
| `fcc922db1` | `{(200, 'appealed'): 30}`, **30** rows | 60 rows |

- **This agrees with door 5063 and with the maker's re-measurement.** My measured round-2-versus-round-3 finding in B1 (1 row against 30) stands; only the commit I named was wrong.

## 1. Assertion multisets, `127cf5edf` against `f18b868ee`
- **Method:** the same as before, an `ast` walk counting calls named `assert*`, `fail*`, `skipTest` and `subTest`, bare `assert`, `raise AssertionError`, and skip or expectedFailure decorators.
- **test_appeals.py:** 121 sites go to 127. **None removed. No marker.** Tests go from 28 to 30. The six added sites, every one quoted verbatim in the round-5a note's "Changed assertions" list:
  - `test_a_DIRECT_appeal_SEALS_where_it_was_RECEIVED`:
    - `assertEqual(out['disposition'], 'appealed')`
    - `assertEqual((said.get('source'), said.get('chain')), ('member_web', 'direct'), 'a direct appeal sealed no provenance')`
    - `assertLessEqual(datetime.fromisoformat(said['time']), now)`
  - `test_a_receipt_s_REPEATED_alarm_never_lands_on_ANOTHER_s_appeal`:
    - `assertEqual({(x['disposition'], x['emergency_redirect']) for x in (a, d1, d2)}, {('appealed', True)})`
    - `assertEqual((d1['card_id'], a['card_id']), (dana['card_id'], ana['card_id']))`
    - `assertEqual((d2['appeal_id'], d2['card_id']), (d1['appeal_id'], dana['card_id']), "Dana's repeated alarm was answered with another receipt's appeal")`
- **ReportPage.test.tsx is unchanged:** `git diff --stat 127cf5edf..f18b868ee -- web/src/ReportPage.test.tsx` printed nothing.
- **The register is append-only:** one hunk, `@@ -901,3 +901,60 @@`, with 0 removed lines.

## 2. My A1 as built (`0e46f7632`), with S3b re-driven
- **S3b** (the query's anchor predicate dropped, the per-report namespace kept) turns the new witness **RED**.
  - `FAIL: test_a_receipt_s_REPEATED_alarm_never_lands_on_ANOTHER_s_appeal`
  - `AssertionError: Tuples differ: ('8cf73ea4-…', 'd88e5bae-…') != ('0c6a6dc9-…', '0b5c6f0e-…')`, first differing element 0.
  - The tip's bytes were restored afterwards; `cmp` printed 0.
- **The assertion is on Dana's own ids:** `(d2.appeal_id, d2.card_id) == (d1.appeal_id, dana.card_id)`, her first appeal's id and her own card. It is not "some id".
- **What this run does not show:** that the ids under S3b are Ana's. That rests on my round-2 drive (`drive_s3b.py`: Ana's appeal id True, Ana's card id True).

## 3. My A3 as built (`ce59cbac0`)
- The new witness asserts `source == 'member_web'`, `chain == 'direct'`, and a parseable `time` no later than now, for a calm anchored contest and for an un-anchored appeal.
- **Re-driven both ways:**
  - `provenance=provenance` dropped from the calm anchored call: **RED**, `AssertionError: Tuples differ: (None, None) != ('member_web', 'direct')`.
  - Dropped from the gated call (an un-anchored appeal, or an admitted alarm): **RED**, the same line.
  - Each was restored afterwards; `cmp` printed 0.

## 4. The attribution correction (`5d3c89f8b`)
- **Three places, all appended:**
  - a dated sentence after `appeal.py`'s throttle ceiling;
  - a three-line comment in `test_one_RECEIPT_s_identical_ALARMS_are_ONE_appeal`;
  - the register section "a correction to the round-3 note's corrections", pointing back at the first correction.
- **No line was removed in any of them** (numstat shows 0 deletions for `appeal.py`, `test_appeals.py` and the register).
- **Its measurement matches mine:** 1 row at `a4e61bb6f`, 30 at `fcc922db1`. My own correction is the section above.

## 5. My A4 and A5 as built
- **A4** (`c2f5cff5b`): `_open_queued_appeal`'s docstring now reads "A queued ~~un-anchored~~ appeal — … un-anchored, or an anchored alarm opened by its receipt token's hash …".
- **A5** (`1bf83259b`): "The bound is a RATE, not a total … Bounded is not collapsed." It is appended in `appeal.py`'s throttle ceiling and in the register.
- **The page's ceiling:** `queued={false}` for a contest is named in a `ponytail:` comment in `ReportPage.tsx`, beside a correction that the render seal moves an admitted contest only.
- **Behaviour is unchanged**, by the code comparison above.

## 6. No bound file moved
- `git diff --stat 127cf5edf..f18b868ee` over `tools/stranger_sources.json` and the 14 files that index binds printed nothing (rc=0).
  - `packages/spine/tests/__init__.py`, `db_util.py`, `local_tsa.py`, `stranger_capture.py`, `test_capability_ledger.py`, journeys 1–5, `test_living_loop.py`, `test_third_party_verifier.py`, `tools/stranger.py` and `verifier/verify_libration_export.py`.
- `test_stranger`: `Ran 34 tests in 5.117s` / `OK` / exit 0.

## 7. Module and tool runs at `f18b868ee`, once each
- **Python modules**, all exit 0 and OK:

| module | result |
|---|---|
| test_appeals | `Ran 30 tests in 39.986s` |
| test_damper | `Ran 58 tests in 23.339s` |
| test_overlay_release | `Ran 11 tests in 39.466s` |
| test_suite_integrity | `Ran 6 tests in 39.831s` |
| test_stranger | `Ran 34 tests in 5.117s` |

- **archmap:** `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" (exit 0).
- **The person-data guard.** I ran the repository's own `packages/spine/pii.py::non_fictional_pii` over git's added lines, path by path, with the walled paths excluded and no exemption applied:
  - `127cf5edf..f18b868ee`: 5 paths, **133** added lines, findings `[]`.
  - `a2eed0dfb..f18b868ee`: 25 paths, 2653 added lines, findings `[]`.

## 8. Close
W is unchanged at `f18b868ee` with porcelain 0, there are 0 containers named 5064, and every export is deleted.

## BLOCKING
**None.**

## Advisory
- **A1. Two recorded ceilings carry forward unchanged, named in code and in the register. Neither weakens a check.**
  - The page's `queued={false}` words for a queued contest.
  - Door 5063's A3: once drained, one receipt's varied alarms become one row each, at the cap's rate.

## Could not verify
- **S3b's victim:** that the ids under S3b belong to Ana rests on my round-2 drive, not on this round's witness output.
- **J6's pass 1c:** the maker's reading that it would take a queued contest's card was not driven by me.
- **Other oracles:** I never ran CI's Python 3.12 (only 3.14.3 locally), the full oracle, test_governed_handoff, test_journey_1 or vitest. The page test file is unchanged, and the page's added lines are comments only.
- **Door 5063:** I have not seen its round-5a report.

SAFE
