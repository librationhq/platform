*Saved verbatim by the orchestrating hand from worker 5090's round-2 SubagentHandback message (DOOR-AC5-b round 2, the ruling-64(b) door's re-read of its own refusal's cure and the ruling-123 answer on the db_util.py re-binding, c5df50611..ffa1b9009; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:53 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5090, round 2 (bypass vantage, ruling 64(b) and ruling 123 condition 2) on AC-5, `claude/ac5-model-down-5025` at `ffa1b90097d3272600ae0f631805789bd84b6565`, delta `c5df50611..ffa1b9009`. I only reported; I wrote nothing in any worktree.

**Verdict: SAFE.** B1 is cured. My ruling-123 answer is **NO**: the re-binding binds only the `db_util.py` bytes I read whole in round 1, and the instrument is not weakened. Condition 1 of ruling 123 (the ordinary door's signature on those bytes) is still 5089's to give.

## State, measured
- **Round-2 start:** `Mon Oct 12 07:28:19 IST 2026`. W HEAD `ffa1b9009…`, porcelain `0`, containers named 5090 `0`. The eight commits are 1b809a5d3, dce261969, 209a05086, ef2013b37, 5bdbe5ba4, 3e5e51897, 7a3e7a0c0, ffa1b9009.
- **Export:** 2,109 tar entries, 0 walled names, 1,760 files (the tip's tree outside the walled paths, counted by filter).
- **The session limit cut me at about 07:38.**
  - Done by then: item 1 except the full `test_stranger` run (refusal reproduced and restored, digest checked, `check_source` PASS, bound-file diff, register entry read); item 2 except the ledger-rule check.
  - Not started: items 3 to 7.
- **Resume:** `Mon Oct 12 11:41:32 IST 2026`. W HEAD unchanged, porcelain `0`, containers `0`. `diff -rq` of my export against a fresh `git archive` extraction of `ffa1b9009` → exit 0, so nothing was left sabotaged and the contract line was already restored. I continued from item 2's last step.

### 1. B1, the re-binding (`1b809a5d3`), in ruling 123's order
- **The refusal first.** I put main's digest back into the export's `tools/stranger_sources.json` (`cmp` against `a2eed0dfb:tools/stranger_sources.json` → 0).
  - `check_source()` → `REFUSED: source differs from reviewed contract: packages/spine/tests/db_util.py`, exit 1 (07:29:38 IST).
  - The gate test `test_stranger.StrangerInstrument.test_source_contract_matches_actual_capture_bindings` → `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/db_util.py` / `Ran 1 test in 0.001s` / `FAILED (errors=1)`.
  - Restored: `cmp` against `ffa1b9009:tools/stranger_sources.json` → 0.
  - The maker's own 07:08:12 and 07:08:29 timestamps are its claim; I reproduced the outcome, not the times.
- **The digest:** `1fdd84c38d3f…` → `925cdee7d794d1c89eeab73b367e924c4db883bebf0a8ac8a53dbe9004379ba8`. `shasum -a 256` of the tip's `db_util.py` gives `925cdee7d794d1c89eeab73b367e924c4db883bebf0a8ac8a53dbe9004379ba8`, equal.
  - The contract's diff is one line. `reviewed_base`, `required_ids` and the other 13 digests are untouched. `tools/stranger.py` itself is unchanged.
  - `git diff --stat a2eed0dfb..ffa1b9009` over all 14 bound files touches only `db_util.py` (7+, 1−).
  - `git diff c5df50611..ffa1b9009 -- db_util.py` is empty, so the bound bytes are exactly round 1's.
- **`check_source` on the tip:** `PASS: 14 files bound`, exit 0. **`test_stranger`** (indexed copy): `Ran 34 tests in 5.223s` / `OK`.
- **The provisional register entry** has the shape my round-1 §2 gave:
  - what changed (i) `db_util.py` +7 −1 and (ii) the one digest;
  - ruling 123's five conditions, with 1 and 2 marked OWED;
  - the joint revert ("Reverting the digest alone leaves the contract refusing … reverting `db_util.py` alone leaves the contract refusing main's");
  - "the next digest after the landing".
  - Its two quotations of my round-1 report match the saved copy verbatim (each `grep -c` → 1).

### 2. A5, the record moved (`dce261969`)
- `git grep -n 'evidence/ac5' ffa1b9009` (walls excluded) → nothing, exit 1.
- Record bytes unchanged at the new path: `b11f034cc55f64675875a44fef6eecef2846afd20148e71bcdfed6d23be2fc6d` (JSON) and `870e32f782c89082b89621488d2b2a5fa314f6a170a75c638761c3680fbfd0a9` (raw rows). Both are `R100` renames.
- **The ledger's record rule can now be met.** I tested an illustrative cell, `AC-5: RED measured 2026-10-11 box=pinned record=evidence/floors/ac5/ac5-full-20261011T191605.json`, against `test_capability_ledger.FLOOR`. Result: `regex match True | under FLOOR_RECORDS True | no .. True | tracked True`. The value is mine for the test; the row's words are the hand's, at landing.
- `CAPABILITY_LEDGER.md` is not in the delta.

### 3. A1, the detectors' teeth (`209a05086`)
- **Sabotage:** in the campaign's `grade_mode`, the three `reasons.append` lines for loss, floor and inversion became `pass`; the lists were kept. Result:
  - The smoke printed `GREEN · mode_a max 15.969s …`.
  - `FAIL: test_a_DROPPED_receipt_reds_the_campaign` · `AssertionError: '1 receipt(s) never actionable (loss)' not found in []`.
  - `FAIL: test_a_LATE_card_reds_the_campaign_whatever_the_p95` · `AssertionError: '5 over 5.0 s' not found in []`.
  - `FAIL: test_a_REORDERED_queue_reds_the_campaign` · `AssertionError: '5 priority card(s) behind an earlier ordinary one' not found in []`.
  - Plus the law-two failure explained in §4. `Ran 12 tests in 141.393s` / `FAILED (failures=4)`.
- Restored: `cmp` → 0. Containers 5090 → 0.

### 4. The words and the law-two witness (`ef2013b37`, `5bdbe5ba4`, `7a3e7a0c0`)
- **Fixed as asked:**
  - The smoke's docstring now states its product assertions in full (`lost == []`, `disposition == "admitted"`, `unadmitted == []`, `realized == REALIZES[shape]` with each shape's cause). The struck heading is replaced by the order the maker disclosed, consistent with its round-1 §5.
  - The HostConfig sentences in the campaign docstring and the README now say exactly what the record holds: per-run `database_host_config`, six named fields, unit-converted, not verbatim.
  - The "NOT entered" note follows the register's practice at :306 and :308 and records the shard reshuffle (155 modules, `check_complete []`, shard 6, 149 moved), matching my round-1 §7.
- **README sentences I checked against the record:** `other_containers_running: 5` at every run's start and end; last-run end load `[27.013672, 32.144531, 31.291992]`; `pace_s 3.2`; `warm_per_episode 2`. The ruling-257 quotation is found in `RULINGS_2026-10-11.md` (`grep -c` → 1).
- **Campaign diff:** docstrings and the `--out` default only. No measuring line changed.
- **Law-two witness:**
  - It has a `self.fail("law two needs a git checkout: …")` when `code_sha` is empty; no skip, no marker.
  - By AST there are no non-`classmethod` decorators. The only "skip" token is the comment "never a skip" (:316).
  - Live in the export: `AssertionError: law two needs a git checkout: the record's code SHA is read with `git rev-parse HEAD`, and this tree has no HEAD (a `git archive` export, for instance)`.

### 5. Multisets, round 1 (`c5df50611`) against the tip
12 tests at both, same names. Removed: 0 in every test. Added:
- **DROPPED:** `assertEqual(len(got['lost']), len(clean['lost']) + 1)`, `assertIn(f"{len(got['lost'])} receipt(s) never actionable (loss)", got['reasons'])`
- **REORDERED:** `assertGreater(len(got['inverted']), len(clean['inverted']))`, `assertIn(f"{len(got['inverted'])} priority card(s) behind an earlier ordinary one", got['reasons'])`
- **LATE:** `assertEqual(len(got['over_floor']), len(clean['over_floor']) + 1)`, `assertIn(f"{len(got['over_floor'])} over {C.FLOOR_S} s", got['reasons'])`
- **law two:** `self.fail("law two needs a git checkout: …")`

These match the round-2 note's before→after list. No markers.

### 6. Modules, one per call
| run | result |
|---|---|
| `test_ac5_model_down` (export) | `Ran 12 tests in 143.536s` / `FAILED (failures=1)`: only law two, with its plain no-checkout message, because the export has no `.git`. Smoke: `RED · mode_a max 15.963s … ['4 over 5.0 s'] · mode_b max 4.587s` |
| `test_stranger` (indexed) | `Ran 34 tests in 5.223s` / `OK` |
| `test_migrations` | `Ran 10 tests in 0.694s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 39.153s` / `OK` |
| `test_fictional_register` (indexed) | `Ran 13 tests in 11.887s` / `OK` |
| `test_capability_ledger` (indexed) | `Ran 3 tests in 0.655s` / `OK` |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| person-data guard, round 2 | 186 added lines (32 campaign, 68 README, 35 register, 50 witness, 1 contract): `lines with kinds: 0`, concatenation `[]` |
| person-data guard, whole branch `a2eed0dfb..ffa1b9009` | 4,669 added lines over 9 files: 0 kinds |

All eight round-2 messages: `email` only, in the `Co-Authored-By` trailer.

### 7. Close
- W HEAD `ffa1b9009…`, porcelain `0`, containers 5090 `0`.
- The export, the indexed copy, the tarball, the backups and the bound-file list are deleted. Run logs and helper scripts remain in `<scratchpad>/5090/`.
- `date`: `Mon Oct 12 11:52:15 IST 2026`.

## RULING 123 ANSWER
NO

Does this re-binding bind unreviewed bytes or weaken the instrument? No, on both counts.
- **The bytes it binds were reviewed.** It binds exactly `db_util.py` at `925cdee7…`. Those bytes are identical to the +7 −1 I quoted whole and read in round 1: `PINNED_BOX`, `start_db(limits: bool = False)`, the default `docker run` arguments argument-for-argument main's, the 183 bare `start_db()` lines, and the pin witness, clean and under its sabotage. No other bound file changed.
- **The instrument is not weakened.** Coverage stays at 14 files; `required_ids` and the other 13 digests are untouched; `tools/stranger.py` is unchanged. It still refuses drift: I reproduced the refusal with main's digest, and `test_stranger`'s drift test is among the 34 OK.
- **What my signature covers.** My round-1 reading is my signature on those bytes for this question, condition 2. It is not the ordinary door's signature (condition 1), which stays 5089's to give in words.

## BLOCKING
**None.**

## Advisory
- **A1. The entry and notes cite reports that are not in the tree.**
  - The provisional entry and its notes cite `exchange/session-2026-10-11-claude/floors/DOOR-AC5-b-5090.md` and `…/DOOR-AC5-a-5089.md`. The campaign docstring and the README quote `INV-AC5-FLOOR-1-5091.md` and disclose it as "not in this tree".
  - All three exist only in the hand's untracked session folder. `git ls-tree` of that folder at `a2eed0dfb` returns 0 entries, and the branch does not add it.
  - Earlier entries cite tracked `evidence/doors/…` paths. At landing, the hand tracks these reports or re-points the citations.
- **A2. The law-two message fires only in a tree with no `.git`.** In a repository with no commit, `git rev-parse HEAD` prints `HEAD` (measured: `HEAD`, exit 128), so the witness fails at `assertRegex` instead. It is still red and never skipped, but the docstring's "in a tree with no HEAD" is broader than the code's `if not env["code_sha"]`.
- **A3. The record no longer hashes the tip's campaign file.** Its `artifact_hashes` names the campaign at `fb8772785` (`8a3bf9fe…`), and the tip's file differs. I read the difference: docstrings and the `--out` default only. The record still describes the committed instrument's measuring code.
- **A4. Carried from round 1, unchanged.** `f3006617f`'s message holds a phone-class token (class only, value withheld). Whether it reaches main depends on the hand's choice of landing method.

## Could not verify
- **Ruling 123 condition 1:** 5089's signature on `db_util.py`'s bytes in words. I have not seen it.
- **`test_ac5_model_down` fully green.** My trees have no git HEAD, so I observed 11 of 12 green, and law two failing plainly by design. Its later assertions were checked on the committed full record in round 1.
- **The campaign** was not re-run. The record is round 1's measurement at `fb8772785`.
- **The maker's 07:08 timestamps** for its refusal. I reproduced the refusal itself, not the times.
- **CI** (Python 3.12, the ubuntu runner) was not run. All my runs were local, Python 3.14.3.

SAFE
