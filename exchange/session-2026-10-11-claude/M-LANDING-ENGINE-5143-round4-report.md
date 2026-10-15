*Saved verbatim by the orchestrating hand from maker 5143's round-4 SubagentHandback message (the landing engine on claude/landing-engine-5143: the cure of door 5146's round-2 B1 and advisories and door 5147's round-2 B1–B3 and advisories, at 2d0a7f023; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:08 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed.*

# M-LANDING-ENGINE-5143-round4-report.md — maker 5143, round 4: the cure of door 5146's round-2 B1 and its adopted advisories, and door 5147's round-2 B1–B3 and advisories

Every finding below is cured on branch `claude/landing-engine-5143`, built on round 3's `05815c47a`.
- **Tests:** green under Python 3.14 and 3.12, 68 tests each.
- **Sabotage sweep:** all 76 rows turned their named control red, after one fix to a witness, disclosed below.
- **Sample dry runs:** both re-ran on their stand-ins into `out4`.
- **Pushed:** one new commit, `2d0a7f023`.
- **Open:** I did not re-run the shard runner. The load-rule slips are listed at the end.

## STATE
**Built on:** `05815c47a` (round 3), with no rebase and no force-push.
- `origin/main` moved during the round to `fafca3cf0`: MB-1 #336 and RULINGS-2 #337 landed.
- Per the brief, the branch stays on its base `35ce008d8`.

**New commits (`git log --oneline 05815c47a..HEAD`):**
- `2d0a7f023 tools/landing: round 4 — door 5146's round-2 B1 and advisories, door 5147's round-2 B1–B3 and advisories`

**Pushed:** `git ls-remote` gave `2d0a7f0237a31e0755f713159146de26b788e7dd refs/heads/claude/landing-engine-5143`.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/landing-engine-5143 revert --no-edit 2d0a7f023`

**Files changed** (05815c47a..2d0a7f023: 14 files, +343 −185; lines | sha256/16 | +/−):

| file | lines | sha256/16 | +/− |
|---|---|---|---|
| `packages/spine/tests/test_landing_engine.py` | 1,112 | `b6b9077c44648481` | +124 −41 |
| `tools/landing/CATALOGUE_MAP.md` | 267 | `bd412d7c12e61d54` | +15 −15 |
| `tools/landing/__init__.py` | 190 | `68a2fb975dffce40` | +29 −6 |
| `tools/landing/__main__.py` | 236 | `5dc99932cfb62754` | +3 −2 |
| `tools/landing/carry.py` | 329 | `797485b42694e46a` | +31 −41 |
| `tools/landing/checks.py` | 353 | `08932576987cae88` | +30 −15 |
| `tools/landing/facts.py` | 137 | `c63413fe791cc6d8` | +15 −8 |
| `tools/landing/gate.py` | 165 | `153237449fdd81f1` | +3 −1 |
| `tools/landing/manifest.py` | 197 | `8c1e051edafe74cc` | +41 −13 |
| `tools/landing/manifests/j6.toml` | 328 | `9c3fdafd15cd8c23` | +5 −5 |
| `tools/landing/manifests/staging-1.toml` | 285 | `bf53d05b74231cbe` | +10 −9 |
| `tools/landing/merge.py` | 288 | `d773efa221a96d36` | +6 −2 |
| `tools/landing/texts.py` | 491 | `4b8af1e6ed304beb` | +24 −25 |
| `tools/landing/write.py` | 134 | `1064afb04c8790c0` | +7 −2 |

## Door 5146's round-2 findings: before → after, with the cure's file:line
**B1 — the field rule reads every typed word.**
- Before: `manifest.fields` left out `[unit].rulings`, `[unit].ruling_tag` and `[basis].under`. `[basis].date` and `[basis].under_cites` were never tied to main.
- After:
  - `manifest.fields` (manifest.py:138) now lists the title, the rulings, the ruling tag, the gloss, the delegation (`under`), the cites' words, the substance, the reasons and the dispositions. Each field carries what rule 36 reads in it.
  - In `check_fields`, the numbers of `[unit].rulings` must be on main (:163). In the tag, the delegation and the rulings, the ruling numbers are masked only after rule 36 has read them (:182). Every other word goes through the rule.
  - `checks.cites` refuses a `[basis].date` that differs from the date in the cited `RULINGS_<date>.md` name (checks.py:223).
  - Each `under_cites` line must head a ruling that `under` names, and each ruling `under` names must be so headed (checks.py:228–238).
  - The docstring (manifest.py:138) and map rows G9 and "every word the hand types" are now true.
- Both manifests' `under` now reads "his general delegation, rulings 265 and 276".
- The old text refuses in two places:
  - the test's subtest "under, a date";
  - `check` on a STAGING-1 manifest carrying it, which gave "REFUSE: [basis].under states a number of two or more digits outside a quotation or a path:line cite: 'is general delegation of 2026-10-13, '; …".
- Witnesses:
  - `test_the_field_rule_refuses_each_typed_channel` (20 rows), including "ruling_tag round", "ruling_tag bare number", "under, a date", "rulings, words" and "rulings, off main", plus a passing case using the new forms;
  - `test_rule_36_on_every_ruling_the_texts_carry`: "[basis].date", "under_cites, another ruling", "under_cites, none".

**A1 (adopted, the door's reading).**
- `facts.register_number` counts one landing per single-parent commit on main's first-parent chain, however many headings it adds. It refuses a merge commit on that chain that adds headings (facts.py:39).
- `merge.register_append` refuses a unit whose register addition heads two numbers (merge.py:70). The landing note now reads "the unit's entry, from the heading … to this note".
- No admission field was added.
- Witness: `test_one_landing_per_main_commit_and_one_entry_per_unit`, in three steps:
  - a squash commit adding "## 32 ·" and "## 33 ·" counts once ("register entry 6 is next"); this is the appeals' shape;
  - a `--no-ff` merge on main refuses;
  - a tip with entries 32 and 33 refuses.

**A2:** `SHA_SHAPE` (manifest.py:26, applied at :178) refuses 7–40 hex characters containing a digit, outside a double-quoted span.
- The two STAGING-1 dispositions now quote their shas in double quotes.
- The map's ceiling row says what still passes: a single digit, a spelled number, a hex run under 7, and words the rule does not list.

**A3:** `run` stamps `landing_tree` (__init__.py:113; __main__.py:161), and `gate` compares it before `checks.origin` (gate.py:130), refusing "the staged tree changed since the run".
- I stamp the tree `land.sh` will commit, not the index alone: the index plus every dirty path, built in a temporary index. `land.sh` stages every dirty path, so an index-only tree would miss your probe's unstaged line.
- Witness: E2E's gate leg appends a line to `packages/spine/unit.py` after `run`.

**A4:** the shared dry run is made lazily (`LandingEngine.dried`), so a sabotage that breaks it fails each dependent test by its own assertion.
- The renamed test, `test_the_code_lane_carries_the_signing_door_and_the_final_maker_only`, asserts what it now means (see door 5147's A1).
- Shown: the sabotage that adds a lane row to the code lane turned that test RED, and E2E RED, each by its own assertion.

**A5:** `last` and `as` join `ID_WORDS`. A zero-led number, and a number a parenthesis follows, are ids (write.py:16, :70).
- Witness: `test_ids_are_glued_never_spelled` has one phrase per rule: "so 0132 stays", "the base's last, 130 rows", "as 32 and 33", "then 33 (AC-10) lands".

**A6:** `HEADING` reads `**N. ` (manifest.py:31). The fixture gains "**265. …" and the rule-36 test cites it.

**A7:** the fixture carries `scripts/land.sh`, a stub that echoes "the fixture's stub land.sh was reached; it pushes nothing" and exits 3.
- E2E drives the gate past every check and asserts the capture holds that line.
- The gate then refuses "the gate's capture is not one healthy run".

**A8:**
- Row A11 now says: "the banner names a carried file only as a REFUSED report's basename …, and a basename longer than the wrap admits refuses there". The code comment says the same (checks.py:100).
- The unused `words` parameter is removed (texts.py:48).

**A9:** left, per the brief.

## Door 5147's round-2 findings
**B1 — the re-cut column.**
- Before: the substring "re-cut" anywhere on line 1 marked a header re-cut.
- After: `RECUT = \bthis header was re-cut\b` (carry.py:50).
- Round 4's READMEs mark exactly the five true headers:
  - DOOR-J6-banner-5129.md
  - DOOR-J6-banner-r2-5129.md
  - DOOR-J6-banner-r2-5133.md
  - DOOR-STAGING1-banner-5121.md
  - DOOR-STAGING1-banner-r3-5121.md
- Witness: the fixture's `M-FX1-5002-report.md` header mentions "the fixture's re-cut branch", and E2E asserts its row reads "—".

**B2 — the TypeScript count.**
- `facts.witnesses` counts `.each(` tables apart (facts.py:119). The sentence names its unit (texts.py:275).
- J6 now reads: "13 `it(` or `test(` calls in `web/src/console/Holds.test.tsx` (of the module's 43 calls and 2 `.each` tables)".
- Witness: the fixture's `web/src/fixture.test.tsx` holds one `it(` and one `it.each(`, and E2E asserts the sentence.

**B3 — one substitution (ruling 287 as written).**
- `GIT_REMOTE` and the `<git-remote>` token are removed. `redact` (carry.py:32) replaces the home path only.
- `M-J6-4956-round11-report.md` and `M-STAGING-1-5100-round10-report.md` are back in `not_carried`, with the reason "its text holds a form the person-data guard refuses, and it waits on his word on a second substitution".
- READMEs cite "ruling 287, its one substitution" (carry.py:204). The texts' redaction sentence names one substitution (texts.py:164).
- Witness: `test_a_git_remote_form_is_never_rewritten_and_the_guard_refuses_its_carry` (renamed from round 3's redaction test, whose assertion the hand's ruling reverses):
  - `redact` leaves the form and replaces only the home path;
  - `carry.guard` refuses the text.

**A1 (ruling 279's letter).**
- `carry.lanes` (carry.py:97) builds the code lane from exactly the signing door (a placeholder at dry) and the final maker. Every lane row goes to the records lane.
- `[basis].signers` is retired and refuses at load (manifest.py:82).
- The basis reads "a checker that built none of it signed: door N's report, `NAME`, SAFE, in this commit" (texts.py:205). The records sentence names "ruling 279's two reports" (texts.py:155).
- E2E asserts the staged evidence is exactly the two reports and two READMEs, with the round doors in the records part.

**A2:** cured together with door 5146's A5 (above).

**A3 — the J6 stand-in is re-made** (`<S>/5143/j6r4`, `mkstand4.py`).
- Real main is linear, but the round-3 stand-in still had three merge commits on its chain: probes `d7e6c0bd2` (AC-10), `86aa496fb` (STAGING-1) and `d28928c9f`. A1 refuses those.
- Each is re-made as one single-parent commit labelled for what it holds:
  - AC-10;
  - STAGING-1;
  - PROBE-A: "the probe d28928c9f's tree, MB-1's and the appeals' code and records with the re-keyed 0132, the register holding MB-1's entries only";
  - PROBE-B: "the appeals' two numbered register entries, as their branch heads them".
- Then EM-1 and the rulings file, re-parented.
- Its main `4561420f1` has a tree byte-equal to round 2's `e25b4a136`: `git diff --stat` printed nothing. `rev-list --first-parent --min-parents=2` over the re-made range printed 0.

**A4:** STAGING-1's manifest header now names the three relayed claims it drops as unmeasured here: message #29 (the sabotage narrative), banner #7 and entry #4's "82 refusals". In round 3 I wrongly said "every S and M unit".

**A5:** ruling 13 is now named by reference only: "- ruling 13, its three conditions for a landing (exchange/RULINGS_2026-09-12.md:262);" (texts.py:181). E2E asserts the row.

**A6:**
- J6's message now reads "The merge, in the hand's words:" with the note on its own lines (texts.py:336).
- The makers README says what is true of itself: "the final maker's report, the claim the signing door read; the signing door's report, which the basis rests on, is in its doors directory" (carry.py:185).

**A7:** noted.

## The manifests' `[basis]` tables, before → after
Both units:
- `under`: "his general delegation of 2026-10-13, rulings 265 and 276" → "his general delegation, rulings 265 and 276".
- The `signers` line is removed:
  - STAGING-1: DOOR-STAGING1-a-r5-5101.md and DOOR-STAGING1-b-r5-5102.md;
  - J6: DOOR-J6-a-r10-5040.md and DOOR-J6-b-r10-5041.md.
- `[records].not_carried`: [] → one row each (B3 above).

All other `[basis]` fields are unchanged (`git diff` of the tables).

## Tests (N = 68 under both interpreters)
- **3.14** (load 6.55 at 22:02:42, its own command): "Ran 68 tests in 55.174s" / "OK".
- **3.12.14** (load 5.49 at 22:03:53): "Ran 68 tests in 53.178s" / "OK".
- **Split:**
  - 65 tests keep their names.
  - 3 are reshaped and renamed to what they assert: `test_a_signer_outside_the_code_lane_refuses` → `test_the_code_lane_carries_the_signing_door_and_the_final_maker_only`; `test_two_entries_in_one_landing_commit_refuse_the_register_number` → `test_one_landing_per_main_commit_and_one_entry_per_unit`; `test_a_git_remote_is_redacted_at_carry_and_disclosed` → `test_a_git_remote_form_is_never_rewritten_and_the_guard_refuses_its_carry`.
  - No test method was added or deleted.
- **Subtests and assertions added:**
  - field rule: 8 rows, now 20;
  - rule 36: 3 rows and the `**265. ` pass;
  - E2E: the gate's tree tamper and its stub, the re-cut "—", the TypeScript count, the one-checker basis, the law row 13, the exact code-lane set, and the round doors now in records;
  - ids: 4 phrases.
- Two speed fixes keep the module under 60 s:
  - `checks.base` makes one `merge-base` call on the passing path (checks.py:139);
  - `deps` reads its blobs in one `cat-file --batch` (`show_pairs`, checks.py:257).
- `archmap --check`: "ARCHITECTURE_MAP.md is byte-equal to regeneration" (load 4.79 at 22:05:05).

## The sabotage sweep (`<S>/5143/sabotage4.py`, 76 rows; output `sabotage-run-4a/4b/4c.txt`)
The harness reads the load before every row and waits while the 1-minute load is 8 or more, while a python `run_evals.py` runs, or while a capture grew in the last 3 minutes. It waited twice (load 8.08 at about 21:35).
- **Run a:** rows 1–26, 26 RED.
- **Run b:** rows 27–76 gave "47 of 76 sabotages turned their control red". Its counter counted only the resumed rows, so this is 47 of 50. The 3 green rows were the new id rules: "last"/"as", zero-led and "(".
  - Cause: each phrase of their witness was reached by two rules, so knocking out one rule left the phrase covered.
  - I gave the witness one phrase per rule and re-ran.
- **Run c:** "5 of 5 sabotages turned their control red".
- **Total:** 76 of 76 red, across 44 distinct controls.
- The round-4 rows and their controls, all RED:
  - the field rule's three new channels, the rule-36 read, the mask and the sha shape → field-rule test;
  - `**N. ` HEADING, date, under_cites line, under coverage → rule-36 test;
  - merge-commit refusal, one-landing count, one-entry unit → `test_one_landing…`;
  - code-lane extra row → `test_the_code_lane…` and E2E;
  - a records row dropped, a missing report (an error RED), `signers` retired → `test_the_code_lane…`;
  - a second substitution → `test_a_git_remote_form…`;
  - re-cut substring, `.each` count, the gate's tree compare, the basis sentence → E2E;
  - `last`/`as`, zero-led, "(" → `test_ids_are_glued_never_spelled`.

## The sample dry runs (round 3's outputs kept as `stg/out3` and `j6r3/out3`)
**STAGING-1** (stand-in `stg/clone`, main `391225148`), into `<S>/5143/stg/out4`:
- "PACKAGE 1cbac296b4bf4b2f"
- "The code PR: its diff, measured as the CI door measures it, is 132,496 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 28 reports in 2 part(s)."
- Texts' sha256/16:

| text | sha256/16 |
|---|---|
| banner-wrapped.txt | `dfdc2573cc382a92` |
| banner.txt | `6dabae47a3d598d5` |
| land-msg.txt | `f1066fcd4fd28363` |
| log-entry.txt | `3c3d8daea59c4ad3` |
| README-doors.md | `f5866e18bddb6c06` |
| README-makers.md | `e37d6f2ee920ff8f` |
| README-records-1-doors.md | `7275ac8619503168` |
| README-records-1-makers.md | `f67f2919e6b8985d` |
| README-records-2-makers.md | `6ffc3bc5a38c94f2` |

**J6** (stand-in `j6r4/clone`, main `4561420f1`), into `<S>/5143/j6r4/out4`:
- "PACKAGE ed179f1f812f7696"
- "…is 253,041 bytes, against the hand's 400,000-byte threshold under ruling 290 … The records lane: 55 reports in 2 part(s)."
- Register entry 38 on this stand-in.
- Texts' sha256/16:

| text | sha256/16 |
|---|---|
| banner-wrapped.txt | `e62738143c266878` |
| banner.txt | `9fccad11f1ea8b6b` |
| land-msg.txt | `a685d3e6abe2599f` |
| log-entry.txt | `7f42b73084ea4daf` |
| README-doors.md | `80fc5cba09ced15f` |
| README-makers.md | `9248c7edd98259d4` |
| README-records-1-doors.md | `8eba27e68e18be0a` |
| README-records-2-doors.md | `a1286f5e822e0cfb` |
| README-records-2-makers.md | `0b36a576182259be` |

**Greps over every generated text:**
- "<git-remote>": 0 in both units;
- "signers": 0 in both;
- "In the hand's words: In": 0.

**Fact diffs against the hand's texts:** "TOTAL 337 … 4 absent" (STAGING-1) and "TOTAL 554 … 26 absent" (J6). The absent lists are identical to round 3's.

**Records-lane parts after the two reports left**, measured with the engine's own `carry.part_bytes`. This is the pre-write estimate: the parts' new-file diffs and READMEs by the door's rule, plus the fixed 8,000-byte reserve for the log entry. `records` re-measures after its write and refuses over the cap.

| unit | part | files | bytes (with reserve) | bytes (without) |
|---|---|---|---|---|
| STAGING-1 | 1 | 18 | 382,422 | 374,422 |
| STAGING-1 | 2 | 10 | 154,182 | 146,182 |
| J6 | 1 | 25 | 391,946 | 383,946 |
| J6 | 2 | 30 | 382,301 | 374,301 |

All four are under 400,000.

## CATALOGUE_MAP.md, recounted by its own script (`<S>/5143/mapcount3.py`)
- "{'implemented': 116, 'generated away': 31, 'dropped': 1} rows 148" and "implemented with a tampered-fixture witness: 76 ; without: 40 ; of those, naming E2E only: 7".
- **Rows rewritten:** A11, F2 (date, under_cites, the `**N. ` shape), G3, G9, the field-rule row, the ceiling, the code lane, register landings, the gate (tree and stub), id glue, the one substitution, re-cut, the witness count. The heading now covers rounds 3 and 4.
- The counts paragraph states round 4's sweep.

## What I did not do, and why
- **Shard runner:** not re-run this round; it is not in round 4's done list.
- **Real units:** no `run`, `gate` or `records` on a real unit (the bounds).
- **Real main's next register number** (main is now at `fafca3cf0`): not read, so not established.
- **A9:** left, per the brief.
- **Split of `texts.py` (491 lines):** not done. Splitting buys nothing here.

## Load reads, and the slips
Each load read below was its own command, followed by a separate capture-and-oracle check:
- 20:38 (4.03), 20:41 (3.63), 20:43 (3.84), 20:44 (4.33), 20:46 (3.20), 20:48 (3.90), 20:50 (4.58);
- 20:54 (17.35): a gate was running, and I waited until 21:21:50;
- 22:02 (6.55), 22:03 (5.49), 22:05 (4.79).

Between those, and at 21:22–22:00, every run had its own read; the sweep read before each row.

**Slips:**
1. Two runs had no load read of their own:
   - the whole-module git-call profile (`gitall4.py`) at about 20:51, which rested on the 20:50 read;
   - the records-parts estimate (`parts4.py`, engine reads only, no tests) at about 20:47.
   - The 20:54 read then found a gate starting. Whether the profile overlapped its first seconds is not established.
2. My first two sweep attempts searched the whole scratchpad for captures, which took about 70 s per row. I stopped both with TaskStop, on my own task only. The first also counted other agents' shell lines that mention run_evals as an oracle, which only made it wait.
   - From 21:33 the capture search runs `find -maxdepth 5`, and the oracle check counts only a python process running `run_evals.py`. A capture deeper than 5 levels would be missed.
   - Until 21:33 my manual checks counted any command line containing "run_evals", which is conservative.
3. The two refusal lines quoted from the old-manifest `check` runs were read through `| tail -1`. The lines themselves are the evidence.

