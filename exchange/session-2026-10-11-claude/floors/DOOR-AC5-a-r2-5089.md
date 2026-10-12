*Saved verbatim by the orchestrating hand from worker 5089's round-2 SubagentHandback message (DOOR-AC5-a round 2, the ordinary door over AC-5's round 2 and ruling 123's condition 1 on db_util.py, c5df50611..ffa1b9009; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:54 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5089, round 2: the ordinary door over AC-5's round-2 delta `c5df50611..ffa1b9009` on `claude/ac5-model-down-5025`. Report only: I built, edited, committed, pushed and fetched nothing, and ran no `gh`. The campaign was not re-run, by instruction.

## Opening, measured
- **Clock:** `date` read `Mon Oct 12 07:28:20 IST 2026` at the start. The session limit cut me at about 07:38. I resumed at `Mon Oct 12 11:41:35 IST 2026` and closed at `Mon Oct 12 11:52:06 IST 2026`.
- **W, at the start and on resume:** HEAD `ffa1b90097d3272600ae0f631805789bd84b6565`, porcelain `0`, branch `claude/ac5-model-down-5025`. Containers named 5089: `0`.
- **The export, on resume:** it survived. A fresh `git archive` of `ffa1b9009` (walled paths excluded), extracted beside it, gave `diff -rq` exit `0`. No sabotage was applied when the cut fell.
- **The export itself:** 1760 files. `find` for walled names gave `0`.
- **Read whole:** the maker's round-2 report and door 5090's refusal.
- **Done before the cut:** item 1, nearly all of item 2's reading, item 3, and the reading for item 5.
- **Done after resuming:** the rest of item 2 (`BEAT_SECONDS`), item 5's checks, item 4, item 6 and item 7. I redid no finished item.
- **The round-2 commits** (`git log --reverse c5df50611..ffa1b9009`): `1b809a5d3`, `dce261969`, `209a05086`, `ef2013b37`, `5bdbe5ba4`, `3e5e51897`, `7a3e7a0c0`, `ffa1b9009`. Eight commits.
- **The numstat (`-M`):**
  - `evals/ac5_campaign.py` 32/7;
  - `evidence/ac5/README.md` 0/23 and `evidence/floors/ac5/README.md` 68/0;
  - the record JSON and the raw rows renamed R100, 0/0;
  - `exchange/CHECKER_CHANGES.md` 35/0;
  - `packages/spine/tests/test_ac5_model_down.py` 50/6;
  - `tools/stranger_sources.json` 1/1.

## Corrections to my round-1 report (`DOOR-AC5-a-5089.md`)
Both are mine, made by me, and stated here rather than rewritten there.
- **Item 9 was false in its last clause.** I wrote "so no other witness's outcome moves". That is wrong.
  - `packages/spine/tests/db_util.py` is a file the stranger source contract binds: `tools/stranger_sources.json` pinned it at `1fdd84c3…`, and `tools/stranger.py::check_source` lists it among its required files.
  - So at `c5df50611`, `test_stranger`'s contract test was red.
  - I never checked whether the file I was reading was a bound file. Door 5090's B1 caught it.
  - My round-1 SAFE did not cover that ground, and should not be read as if it had.
- **My round-1 A2 misattributed a quotation.** I wrote "ruling 257's 'the hand's until the founder keeps or strikes it'".
  - Those words are the enumerations file's own status line: `exchange/FLOOR-ENUMERATIONS.md:3`, "Status: **THE HAND'S until the founder keeps or strikes it** (ruling 199's pattern)".
  - They are not ruling 257's. The maker's correction is right (item 2).

## 1. Ruling 123, condition 1: `db_util.py`
- **The diff:** `git diff --stat c5df50611..ffa1b9009 -- packages/spine/tests/db_util.py` printed nothing, so the file did not change in round 2. Against main, `git diff a2eed0dfb..ffa1b9009 -- packages/spine/tests/db_util.py` is the same +7 −1 I read in round 1:
  - `PINNED_BOX = ("--cpus", "2", "--memory", "8g")` (`:54`);
  - `def start_db(limits: bool = False) -> None:` (`:57`);
  - `*(PINNED_BOX if limits else ()),` spliced after `--name CONTAINER` and before `-e`/`-p`/`IMAGE` (`:66`).
- **I re-read the whole file at the tip (88 lines).** Nothing else differs from main's bound bytes. With `limits=False`, `*()` splices nothing, so the `docker run` argument list is main's, argument for argument.
- **Digests:** the tip's copy is `shasum -a 256` → `925cdee7d794d1c89eeab73b367e924c4db883bebf0a8ac8a53dbe9004379ba8`. Main's (`git show a2eed0dfb:… | shasum -a 256`) is `1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673`.
- **The contract:** `git diff a2eed0dfb..ffa1b9009 -- tools/stranger_sources.json` moves that one line, `1fdd84c3…` → `925cdee7…`. The other 13 digests, `reviewed_base` and the six required ids are untouched.
- **Callers at the tip:** `grep -rn "start_db(" --include='*.py'`, excluding the definition and the bare spelling, finds `evals/ac5_campaign.py:113` (docstring), `:569` (`db_util.start_db(limits=True)`), `test_ac5_model_down.py:102` (`start_db(**kw)` under a mocked `_run`) and `db_util.py:53` (comment). There are 177 bare `start_db()` calls.
- **The stranger capture is unaffected:** the tests it captures use the bare spelling, so its database starts are unchanged.
- **The two pin witnesses, from the export:**
  - `Ran 2 tests in 0.000s` / `OK`.
  - I ran them a second time, as the class under `-v`, only to print both result lines: `test_limits_pass_two_cpus_and_eight_gib … ok` and `test_the_default_start_carries_no_pin … ok`. That makes two runs where the brief asked for one; I say so.
- **I judge the bytes reviewed:** the whole file was read, the delta from the bound base was read and witnessed, and the default path is unchanged.

**I sign `packages/spine/tests/db_util.py`'s bytes at `925cdee7d794d1c89eeab73b367e924c4db883bebf0a8ac8a53dbe9004379ba8` on this base.**

The base is `a2eed0dfb`, whose bound bytes are `1fdd84c3…`.

## 2. My advisories as built
**Round-1 A1, the departures (`3e5e51897`, `evidence/floors/ac5/README.md:44–68`).** The five departures, each against its `ponytail:` mark:
- the breaker is cleared, healed by two submissions and measured healthy, with natural recovery of about 180 s not used: matches `:55` (and `warm_per_episode 2` in the record);
- application-boundary emulation, with the API's and queue read's sockets unshaped: matches `:88`;
- the API, worker and generator unpinned, only the database pinned: matches `:105`;
- `--interval 0`, not the shipped 30 s (`worker.BEAT_SECONDS`): matches `:95`, and `worker.py:344` reads `BEAT_SECONDS = 30`;
- the wire client not exercised: matches `:80`.

The shared host: "five other containers … at each run's start and end" is true of all three runs, as measured in round 1. "27–32 by the last run's end (`[27.013672, 32.144531, 31.291992]`)" equals run 2's `host_at_end.loadavg`. "5 of 36 … 7 of 60" equals my round-1 recount. The record JSON is not edited (R100). True as built.

**Round-1 A2, the enumerations citation (`ef2013b37`, README `:37–42`).**
- The README says the instrument quotes the founder lane through `exchange/FLOOR-ENUMERATIONS.md`, which "lands only when the founder keeps it", so "this unit lands after it".
- It attributes the words "the file is marked the hand's until he keeps or strikes it" to "the hand's reading of ruling 257, `exchange/RULINGS_2026-10-11.md`".
- **Confirmed in H:**
  - those exact words stand in the hand's reading under ruling 257 (`RULINGS_2026-10-11.md:97`; the ruling's heading is `:95`);
  - the enumerations file's header (`FLOOR-ENUMERATIONS.md:3`) carries the different status-line words "THE HAND'S until the founder keeps or strikes it (ruling 199's pattern)", which I misattributed in round 1.
- The maker's attribution is correct.

**Round-1 A3, the unquoted sentence (`ef2013b37`, instrument `:135–140`).** The old quotation is struck (`~~…~~`), dated, and called "this instrument's reading of the merged row's 'zero ordering inversion of tripwire/LEP priority' … they stood in quotation marks and quote no source". True as built.

**Round-1 A4, the narrowing (`ef2013b37`, `:143–148`).** "only ordinary cards created EARLIER count … `WHEN refused THEN 1` floor is the path that could produce one; it is unreachable here … realized as `transport_error`". True to `0018:119–126` and to the record (refusal → `transport_error` 60/60).

**Round-1 A5, the pace (`ef2013b37`; docstring `:103–110`, README `:30–35`).**
- The sentence ties the RED to 3.2 s arrivals against a pass of about 6.3 s.
- The quote "So latency(k) ≈ latency(1) + (k−1)·(G − 3.2), where G is the service time per card." is verbatim from investigator 5091's report, line 27, inside its "## 1." section (lines 17–72).
- The docstring adds "it measures the median gap between landings at 6.31 s (n=144)", which is 5091's line 60. See A2 below on the median convention.

**Round-1 A7, the law-two witness (`5bdbe5ba4`; test `:314–320` and docstring `:53–58`).**
- With no code SHA it calls `self.fail("law two needs a git checkout: …")` before the regex. That is a plain failure, not a skip.
- The docstring's dated note says the smoke "then begins asserting" the maximum when AC5-FLOOR-1 lands, with "No code changes for that now."
- Observed in my run, verbatim: `AssertionError: law two needs a git checkout: the record's code SHA is read with `git rev-parse HEAD`, and this tree has no HEAD (a `git archive` export, for instance)`.

## 3. The move (`dce261969`)
- `git diff --name-status -M` shows `R100` for both data files.
- At the new path: `ac5-full-20261011T191605.json` sha256 `b11f034cc55f6467…`, `.submissions.jsonl` `870e32f782c89082…`. Both are byte-identical to round 1.
- `git ls-tree -r --name-only ffa1b9009 -- evidence/ac5 evidence/floors/ac5` lists only the three `evidence/floors/ac5/` files.
- `git grep -c "evidence/ac5" ffa1b9009 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` exited `1`: no reference remains.
- The new path is referenced at instrument `:7`, the runner's `--out` default (`REPO / "evidence" / "floors" / "ac5"`, `:1191`), README `:1` and the smoke docstring `:49`.
- Every reference was followed.

## 4. The detectors (`209a05086`)
- **What each now asserts:**
  - DROPPED: `len(lost) == clean + 1` and `"{n} receipt(s) never actionable (loss)" in reasons`.
  - REORDERED: `len(inverted) > clean` and `"{n} priority card(s) behind an earlier ordinary one" in reasons`.
  - LATE: `len(over_floor) == clean + 1` and `"{n} over 5.0 s" in reasons`.

  Each reason string is `grade_mode`'s own f-string, character for character.
- **Green at the tip (export, the item-6 run):** all three `… ok`.
- **One red, re-driven:** I replaced `reasons.append(f"{len(lost)} receipt(s) never actionable (loss)")` with `pass`, keeping the list.
  - Result: `FAIL: test_a_DROPPED_receipt_reds_the_campaign` / `AssertionError: '1 receipt(s) never actionable (loss)' not found in ['4 over 5.0 s']` / `Ran 12 tests in 142.731s` / `FAILED (failures=2)`. The second failure is the law-two message, caused by the export having no git checkout.
  - The reasons list still held `'4 over 5.0 s'`, so the verdict stayed RED, and only the new tooth caught the sabotage. That is door 5090's A1, cured.
  - Restored: `cmp=0` against the backup and `cmp-commit=0` against `git show ffa1b9009:evals/ac5_campaign.py`.

## 5. The register (`exchange/CHECKER_CHANGES.md`)
- **Append-only:** numstat 35/0, one hunk at the file's end (`@@ -723,3 +723,38 @@`), and `grep -c "^-[^-]"` gives 0.
- **The provisional entry (`1b809a5d3`):**
  - (i) and (ii) state the change and the one digest exactly as I measured it.
  - The refusal is recorded first, with times.
  - Ruling 123's five conditions: 1 and 2 are marked **OWED**; 3 says "one"; 4 is the recorded refusal; 5 points to this entry.
  - The revert names the joint path and warns both ways ("Reverting the digest alone leaves the contract refusing … reverting `db_util.py` alone leaves the contract refusing main's").
  - "his digest at the landing" is left to the hand.
- **The "NOT entered" note (`7a3e7a0c0`):** gives the reasons for the campaign and its witness. It records the reshuffle (155 modules discovered, `check_complete []`, shard 6 with 25 modules and none HEAVY, 149 of 154 moved). That agrees with my round-1 finding that every shard keeps only its heavy member: 154 − 5 = 149.
- **The round-2 note (`ffa1b9009`):**
  - Both verdicts are quoted, with paths. 5090's `**Verdict: REFUSED.** … goes red at the tip.` is verbatim from `DOOR-AC5-b-5090.md:5`. Mine, "## BLOCKING **None.**" and "SAFE", is verbatim from `DOOR-AC5-a-5089.md:234–235` and its last line.
  - All four changed assertions are listed before and after, none removed or weakened, which agrees with the test diff.
  - Every red has its result line.
  - The revert order runs newest first, with the joint-revert warning.
  - Conditions 1 and 2 are listed as the doors owed. Condition 1 is given above.

## 6. Modules, once each, one per call (`SPINE_TEST_WORKER=5089`)
| Run | Where | Verbatim result |
|---|---|---|
| test_ac5_model_down | export | `Ran 12 tests in 141.767s` / `FAILED (failures=1)`: 11 `ok`, the one failure being law two's plain no-checkout message (item 2). Smoke: `RED · mode_a max 15.970s … ['4 over 5.0 s'] · mode_b max 4.578s …` |
| test_pipeline | export | `Ran 82 tests in 73.233s` / `OK` |
| test_suite_integrity | export | `Ran 6 tests in 38.700s` / `OK` |
| test_stranger | indexed copy (`git init` + `git add -A`, 1760 files, no commit) | `Ran 34 tests in 4.991s` / `OK` (B1's contract test is green at the tip) |
| test_fictional_register | indexed copy | `Ran 13 tests in 13.001s` / `OK` |
| test_capability_ledger | indexed copy | `Ran 3 tests in 0.643s` / `OK` |
| tools/archmap.py --check | export | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit=0 |
| person-data guard | round-2 added lines | 186 lines (32 instrument, 68 README, 35 register, 50 witness, 1 contract), `hits []`. The eight commit messages show `email` only, every one `@anthropic.com` (the attribution trailer); no phone. |

## 7. Close
- **W:** HEAD `ffa1b90097d3272600ae0f631805789bd84b6565`, porcelain `0`. Unchanged.
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5089` gives `0`.
- **Deleted:** the export, the indexed copy, both tars, the backup, the diff and the log. `recount.py` and `sab.py` remain in `<scratch>/5089/`.
- **H's porcelain:** 5 entries, unchanged.
- One read in the investigation slipped once: zsh ate a `"$c:evals/…"` path through its `:e` modifier. I re-ran it as `"${c}:…"`; it was read-only and nothing was written.

## BLOCKING
**None.**

## Advisory
- **A1. The corrected witness docstring's commit history is inexact.**
  - It says the engine's first draft "arrived in one commit with these witnesses (`12ba93369`)".
  - The rounding witness (`TheRecordReadsAsNoPersonData`), `test_the_smoke_record_renders_without_a_phone_shape` and `render` arrived in `f3006617f`. At `12ba93369` each counts `0`; at `f3006617f`, `1`.
  - Wording only; no assertion is affected.
- **A2. The relayed "median gap between landings at 6.31 s (n=144)" depends on the median convention.**
  - The figure is investigator 5091's, attributed as such.
  - From the committed raw rows, the landing gaps have the conventional median 6.3035 s (the mean of the two middle values) and the upper median 6.3098 s. The 6.31 is the upper median. The gaps between observed moments give 6.3118 s.
  - No conclusion moves ("about 6.3 s" holds). If kept, the convention could be named.
- **A3. The unit now cites three hand files that are not in the tree.**
  - `exchange/FLOOR-ENUMERATIONS.md` and `exchange/RULINGS_2026-10-11.md`, both untracked in H; the README gives no line, and the quoted words are at `:97`.
  - `exchange/session-2026-10-11-claude/floors/INV-AC5-FLOOR-1-5091.md`, which the docstring says is "not in this tree".
  - The README already sets the landing after the enumerations file. The other two need to land too, or reach the record, or their citations dangle.
- **A4. Carried from round 1:** `f3006617f`'s commit message still holds the phone-shaped load-average float the maker disclosed. Merge or squash is the hand's call.

## Could not verify
- **The campaign:** not re-run. The record is round 1's measurement at `fb8772785`, unchanged by the move.
- **The law-two witness in a git checkout.** Green there is the maker's claim: `Ran 12 tests in 146.070s` / `OK` at `7a3e7a0c0`. My export has no `.git` and shows the designed plain failure. I made no commit to reproduce it.
- **Red-first for the pin and rounding witnesses.** The corrected docstring says they "were written and run red before their code". That rests on the maker's round-1 §5; history cannot show it, because witness and code arrive in the same commits.
- **Door 5090's three-reason sabotage.** I re-drove only the loss reason; the over-floor and inversion reasons rest on the maker's run.
- **Condition 2 of ruling 123:** door 5090's question, not mine.
- **CI:** Python 3.12, the `ubuntu-latest` runner, the smoke's `--cpus 2 --memory 8g` there, and every shard's wall. Not reachable without `gh`.

SAFE
