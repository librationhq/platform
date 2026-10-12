*Saved verbatim by the orchestrating hand from worker 5025's round-2 SubagentHandback message (M-AC5 round 2 on claude/ac5-model-down-5025, c5df50611..ffa1b9009; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:28 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5025, AC-5 round 2. Branch `claude/ac5-model-down-5025`, local only: nothing pushed, nothing fetched, no `gh`.

**All nine items are done, one commit each.** The tip is `ffa1b90097d3272600ae0f631805789bd84b6565`, the porcelain is empty and no container named 5025 is left. The re-binding entry is provisional: doors 5089 and 5090 still owe their re-reads under ruling 123, and the hand fills the entry's number, the landed shas and the digest. I did not re-run the campaign.

## State at start
- `date`: Mon Oct 12 07:05:33 IST 2026.
- HEAD: `c5df50611e06d1b8bb98e49401436f86166a7d56`, as you expected.
- `git status --porcelain | wc -l`: `0`. Containers named 5025: `0`.
- I read both door reports whole and §1 of investigator 5091's report before editing.

## The items

### 1. B1, the re-binding — commit `1b809a5d3`
Done in ruling 123's order:
- **(a) The refusal, recorded first, at `c5df50611`.**
  - Mon Oct 12 07:08:12 IST 2026: `check_source()` → `REFUSED: source differs from reviewed contract: packages/spine/tests/db_util.py`.
  - 07:08:29 IST: the gate's own test, `test_stranger.StrangerInstrument.test_source_contract_matches_actual_capture_bindings` → `Ran 1 test in 0.002s` / `FAILED (errors=1)`.
- **(b) The re-binding.** One digest in `tools/stranger_sources.json` moved, `1fdd84c38d3f…` → `925cdee7d794d1c89eeab73b367e924c4db883bebf0a8ac8a53dbe9004379ba8`, which is `shasum -a 256` of `db_util.py` at this branch.
  - 07:08:38 IST: `PASS: 14 files bound; check_source() returned the contract`.
  - `test_stranger` → `Ran 34 tests in 5.652s` / `OK`.
- **(c) A provisional entry appended to `exchange/CHECKER_CHANGES.md`**, in door 5090 §2's shape:
  - what changed (i) and (ii);
  - ruling 123's five conditions — conditions 1 and 2 are marked OWED;
  - the joint revert path (`db_util.py` and the digest together, newest first);
  - "his digest at landing".

### 2. 5090 A5, the record's location — commit `dce261969`
- `git mv evidence/ac5 evidence/floors/ac5`. Every reference followed: the runner's default `--out`, the instrument's docstring, the README's title and the smoke's docstring.
- `git grep evidence/ac5` now finds nothing.
- The record bytes are unchanged: the JSON is still `b11f034cc55f6467…` and the raw rows `870e32f782c89082…`. The smoke never reads the committed record.

### 3. 5090 A1, the detectors' teeth — commit `209a05086`
- DROPPED, REORDERED and LATE now each assert two more things:
  - that their count moved past the clean grade's;
  - that `grade_mode`'s own reason string, with that count, is in `reasons`.
- **Red first**, with door 5090's sabotage (the three `reasons.append` lines removed, the lists kept): `Ran 12 tests in 145.302s` / `FAILED (failures=3)`:
  - `'1 receipt(s) never actionable (loss)' not found in []`
  - `'5 over 5.0 s' not found in []`
  - `'5 priority card(s) behind an earlier ordinary one' not found in []`
- **Green**, restored: `Ran 12 tests in 142.446s` / `OK`.

### 4. The words — commit `ef2013b37`
Each is a dated correction (old text struck) or an exact new sentence. No measuring line changed.
- **5090 A2:** the smoke's docstring now says in full what it asserts of the product: `lost == []`, `disposition == "admitted"` and `unadmitted == []`, and `realized == REALIZES[shape]`. "ENUMERATED BEFORE THE CODE" is replaced by the order my §5 disclosed.
- **5090 A4:** the HostConfig sentences, in the instrument and the README, now say `database_host_config`: a per-run, six-field, unit-converted subset, not `HostConfig` verbatim.
- **5089 A3:** the quoted inversion sentence is now called the instrument's reading of the merged row's "zero ordering inversion of tripwire/LEP priority", with no quotation marks.
- **5089 A4:** the narrowing is named. Only ordinary cards created earlier count. The `WHEN refused THEN 1` floor is unreachable here, because this campaign's refusal shape is a transport refusal.
- **5089 A5:** in the docstring and the README, mechanism 1's RED is tied to the 3.2 s pace being faster than one pass of about 6.3 s. It quotes investigator 5091 §1: "So latency(k) ≈ latency(1) + (k−1)·(G − 3.2), where G is the service time per card."
- **5089 A2:** the README now says the instrument cites `exchange/FLOOR-ENUMERATIONS.md`, which lands only on the founder's keep, so this unit lands after it.
  - I attributed the quoted words to the hand's reading of ruling 257 (`exchange/RULINGS_2026-10-11.md`), "the file is marked the hand's until he keeps or strikes it".
  - The words your brief attributed to the ruling itself are the enumerations file's own status line, not ruling 257's.

### 5. 5090 A3 / 5089 A7, the law-two witness — commit `5bdbe5ba4`
- With no code SHA, the test now calls `self.fail("law two needs a git checkout: …")` before the regex check. No skip, no marker.
- The docstring carries two dated notes: this one, and that the smoke begins asserting the maximum once AC5-FLOOR-1 lands (no code change for that now).
- **Run in a `git archive` export of `5bdbe5ba4`, which has no `.git`:** `Ran 1 test in 140.022s` / `FAILED (failures=1)`, `AssertionError: law two needs a git checkout: the record's code SHA is read with `git rev-parse HEAD`, and this tree has no HEAD (a `git archive` export, for instance)`.

### 6. 5089 A1, the record does not stand alone — commit `3e5e51897`
- A README paragraph names the five departures:
  - the breaker cleared before each mode-A episode;
  - the one-bar profile applied at the application boundary;
  - the API, worker and generator unpinned;
  - the shipped 30 s beat not measured;
  - the real wire client not exercised.
- It also says, in words, that the host was shared: five other containers in every run, and load rising to 27–32 by the last run's end.
- The committed record JSON is not edited.

### 7. 5090 A7 / 5089 A6, the register note — commit `7a3e7a0c0`
- An unnumbered "NOT entered" note in the practice of `CHECKER_CHANGES.md` :306 and :308, for `evals/ac5_campaign.py` and `test_ac5_model_down.py`, with the reasons.
- It records the shard reshuffle, measured with the runner's own functions:
  - `discover` returns 155 modules and `check_complete` returns `[]`;
  - the new module lands in shard 6, which has 25 modules and none of them HEAVY;
  - 149 of the 154 existing modules change shard.

### 8. The round-2 note (ruling 235) — commit `ffa1b9009`
Appended to the register. It holds:
- both verdicts, quoted, with their paths: 5090 "**Verdict: REFUSED.** …" and 5089 "## BLOCKING **None.**" / "SAFE";
- every changed assertion, before and after (four tests; none removed or weakened);
- every red, with its result line;
- the module results;
- the revert order;
- the doors owed.

### 9. Modules — after the last code commit `7a3e7a0c0`, one module per call, worker 5025

| run | result |
|---|---|
| test_ac5_model_down | `Ran 12 tests in 146.070s` / `OK` (smoke, not asserted: `RED · mode_a max 15.976s … ['4 over 5.0 s'] · mode_b max 4.600s`) |
| test_stranger | `Ran 34 tests in 4.269s` / `OK` |
| test_migrations | `Ran 10 tests in 0.433s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 37.739s` / `OK` |
| test_capability_ledger | `Ran 3 tests in 0.679s` / `OK` |
| tools/archmap.py --check | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0; the move changes nothing it maps) |
| test_fictional_register, at `ffa1b9009` | `Ran 13 tests in 12.318s` / `OK` |
| person-data guard (`pii.non_fictional_pii`) | every added line of `a2eed0dfb..ffa1b9009`: 9 files, 4,669 lines, `hits {}` |

- **Round-2 commit messages:** the guard finds only `email` in each — the `noreply@anthropic.com` co-author trailer — and no phone.

## State at close
- `date`: Mon Oct 12 07:26:03 IST 2026.
- HEAD: `ffa1b90097d3272600ae0f631805789bd84b6565`.
- Porcelain: `0`. Containers named 5025: `0`.

## Files

**Round 2 alone** (`c5df50611..ffa1b9009`, numstat):

| file | +/- |
|---|---|
| `evals/ac5_campaign.py` | +32 −7 |
| `packages/spine/tests/test_ac5_model_down.py` | +50 −6 |
| `exchange/CHECKER_CHANGES.md` | +35 −0 |
| `tools/stranger_sources.json` | +1 −1 |
| `evidence/ac5/README.md` → `evidence/floors/ac5/README.md` | −23, +68 |
| the record JSON and the raw rows | renamed, 0 −0 |

**The whole branch at the tip** (`a2eed0dfb..ffa1b9009`):

| file | +/- | lines | sha256 (16 hex) |
|---|---|---|---|
| `evals/ac5_campaign.py` | +1215 −0 | 1215 | `160d70d0122b477d` |
| `packages/spine/tests/test_ac5_model_down.py` | +340 −0 | 340 | `c56b6ca89dd0a365` |
| `packages/spine/tests/db_util.py` | +7 −1 | 88 | `925cdee7d794d1c8` |
| `tools/stranger_sources.json` | +1 −1 | 27 | `7a8a7a3c96eec560` |
| `exchange/CHECKER_CHANGES.md` | +35 −0 | 760 | `b222e9cca0a3e22c` |
| `ARCHITECTURE_MAP.md` | +2 −1 | 1619 | `8255e9b6ec11d8d0` |
| `evidence/floors/ac5/README.md` | +68 −0 | 68 | `b65877ca4e82e39b` |
| `evidence/floors/ac5/ac5-full-20261011T191605.json` | +2401 −0 | 2401 | `b11f034cc55f6467` |
| `evidence/floors/ac5/ac5-full-20261011T191605.submissions.jsonl` | +600 −0 | 600 | `870e32f782c89082` |

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac5-model-down-5025 revert --no-edit ffa1b9009 7a3e7a0c0 3e5e51897 5bdbe5ba4 ef2013b37 209a05086 dce261969 1b809a5d3 c5df50611 1ba162fed fb8772785 f3006617f 8a24b0a3a 12ba93369`

Revert `1b809a5d3` (the digest) and `12ba93369` (which carries the `db_util.py` change) together. Reverting either one alone leaves the contract refusing. No reversal has been run.

## Not done, and why
- **The campaign was not re-run**, as the brief says. The record is the round-1 measurement at `fb8772785`.
- **The provisional entry is unfinished by design.** Its number, the landed shas, the two doors' re-read verdicts (ruling 123 conditions 1 and 2) and his digest are left to the hand and the doors. The entry claims no signature nobody has given.
- **`f3006617f`'s commit message still carries the phone-shaped load-average float** (door 5090 A6, door 5089 A9). History is append-only, so I did not amend it. Merge or squash is the hand's landing call.
- **One scratch command piped `git archive` into `tar`**, so the archive's exit status was not checked on its own. It only built the export for the law-two run, and the export was listed (no `.git`) before use and then deleted.
- **The round-2 note quotes its one failure message with the inner backticks doubled**, so the markdown renders. I said so in the note.
