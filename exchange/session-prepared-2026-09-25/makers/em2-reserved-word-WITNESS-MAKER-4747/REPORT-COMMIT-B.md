*Saved by the orchestrator from maker 4747 (EM-2 witness W6, commit B)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# MAKER 4747 — the second commit: W6, a web report carrying a reserved word is not held

## Summary
- **Commit B:** `8bcfe9b7644103852eea2792081127213b83a57e` — `test: EM-2's W6 — a web report carrying a reserved word is not held (ruling 127 names texts)`. Its tree is `cc1fd344ad9bfb96b4adf1664660c3e01dd69b5b` and its parent is commit A, `82506f44766f3e6f57ff7f12a1582e47978366c8`, on `claude/em2-reserved-word-witness-4747`.
- **Not pushed.** The remote copy of the branch that you pushed stops at A; B is local only.
- **What the unit now does:** `test_sms_inbound.py` has 20 tests.
  - The six witnesses of commit A are still red at their named assertions.
  - W6 is green at the base, by design.
  - The incumbent 13 pass.
  - No product byte changed.
- **Revert B:** `git -C "$HOME/Work/.libration-platform-worktrees/em2-reserved-word-witness-4747" revert 8bcfe9b7644103852eea2792081127213b83a57e`.

## Basis
- **The stop condition does not apply.** No web text here fires the danger tripwire today. I measured `tripwire_hit` (v1.6) on `"SOS"`, `"911"`, `"EMERGENCY"`, `"URGENT"` and `"The fictional printer in room 911 is out of toner"`: all False, lane `normal`, under python 3.14.3. The same held under 3.12.14 for the two texts W6 files (`[False, False]`). There is no finding about the design's table.
- **The web route.** I read `create_report` (`app.py:622-659`). It files through `submit_report` as `member_web` and answers `emergency_redirect` from the stored overlay (`overlay == "engaged"`).
- **What the design seals for a web report** (plan §1.2 and §1.3.1, D-5):
  - `payload["reserved_word"]` is added only when `source_channel == RESERVED_WORD_CHANNEL` (`member_sms`).
  - So a web `report.received` carries **no** `reserved_word` key, beside `tripwire {version, hit: False}`.
  - W6 pins exactly that: `("reserved_word" in staged, staged["tripwire"]["hit"]) == (False, False)`.
  - Under §1.2 the web answer is `engages(x, "member_web")`, which is `tripwire_hit(x)`. The FIXTURE lines prove that answer is False for both texts before anything is filed.

## What was built
**`packages/spine/tests/test_sms_inbound.py`** — the only file (+71 / −2 against A). It went from 919 to 988 lines. sha256 at A `9942b179c6e7b9aa`, at B `9f649857f1e1f421`.
- **W6**, `ReservedWordTextIsHeldAndPaged.test_a_WEB_report_carrying_a_RESERVED_WORD_is_NOT_HELD_the_ruling_names_texts` (line 918):
  - a fresh isolated campus with one on-call row;
  - FIXTURE: `tripwire.tripwire_hit(text) is False` for `"SOS"` and for `"The fictional printer in room 911 is out of toner"` (line 957);
  - both texts filed through `POST /api/reports`, with a FIXTURE that each was admitted;
  - then it asserts, in order:
    1. the overlays are `["none", "none"]` (line 968);
    2. `emergency_redirect` is `[False, False]`;
    3. the lanes are `["normal", "normal"]`;
    4. each staged payload has no `reserved_word` key and `tripwire.hit` False;
    5. after one beat, no episode for either card and `gh.cutc_pages(self) == []`.
  - The docstring says plainly that W6 is green at the base and names the sabotage.
- **The class docstring:** its sentence that lists the isolated-campus witnesses now includes W6, and a new sentence says W6 alone is green before the build (§3.15: the announcing sentence moves with the population). That is the two changed lines.

## The witnesses
**Whole module:** `Ran 20 tests in 34.731s` / `FAILED (failures=6)`; wall 35.5 s; `grep -c "^ERROR"` gave 0; 14 ok.
- **W6:** `W6 — the web is untouched: ruling 127 is about a TEXTED word. ... ok`.
- **The six from A**, each still failing on its named line (the lines moved by one, because the class docstring grew a line):
  - W4a, line 583: `False is not true : intake.engages does not exist…`
  - W4b, line 614: `'normal' != 'tripwire_lexicon'`
  - W1, line 716 (leg 1's overlay): `'none' != 'engaged'`
  - W2, line 821: `Lists differ: [('admitted', True), ('admitted', True), ('queued', True)] != [('admitted', True), ('admitted', True), ('admitted', True)]`
  - W3, line 866: `Tuples differ: ('normal', None) != ('tripwire_lexicon', None)`
  - W5, line 914: `'normal' != 'tripwire_lexicon'`
- **The incumbent 13:** all `ok` in the same run. That makes 14 ok = 13 + W6.

**W6's σ for the builder** (not run; no product exists):
- **The hunk:** in `intake_report`, the hold computed without its channel condition. Either `held = hit or reserved_word_hit(content_text)`, dropping `source_channel == RESERVED_WORD_CHANNEL`, or `held = engages(content_text, "member_sms")`, with the channel fixed.
- **The expected red:** W6's overlay assertion at line 968, `['engaged', 'engaged'] != ['none', 'none']`.
- **Legs this σ would also redden, if they were reached:** `emergency_redirect` (it is read from the stored overlay), and the lane, through the floor on the hold.
- **Legs no witness here reddens:**
  - The page leg: no pass takes a web card whose deflection never rendered (the SMS distress class's control shows this). The page leg is the downstream promise, not this σ's witness.
  - The payload leg: it reddens only if the builder also writes `reserved_word` for every channel. That is a separate hunk (D-5's channel test on the payload), and W6 is its only witness.

## Runs
Every run went through `<S>/4747/run.py`. Before commit B, HEAD was `82506f44766f` with dirty 1, the staged file whose bytes equal B's blob. After commit B, HEAD was `8bcfe9b76441` with dirty 0.

| run | exit | wall | result line |
|---|---|---|---|
| tipB-module | 1 | 35.5 s | `Ran 20 tests in 34.731s` / `FAILED (failures=6)`; 0 errors; W6 `ok` |
| B-suite-integrity | 0 | 33.6 s | `Ran 6 tests in 33.471s` / `OK` |
| B-fictional-register | 0 | 10.8 s | `Ran 13 tests in 10.719s` / `OK` |
| B-pii | 0 | 16.2 s | `Ran 14 tests in 15.939s` / `OK` |
| B-tenancy-guard (W6 adds SQL) | 0 | 17.3 s | `Ran 11 tests in 17.139s` / `OK` |
| B-archmap-check | 0 | 1.2 s | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| B-check-landing (`--base aec4670b… --head HEAD`, 2 commits) | 0 | 0.5 s | `check_landing: ✓ all five checks clean`; `trailers: ✓ 2 commit(s)`; `person-data: ✓ clean over 578 added line(s)` |

- **Person-data scan of B's added lines:** `added lines 71 kinds [] phone-shaped []`.
- **`git diff --stat 82506f44766f3e6f57ff7f12a1582e47978366c8 HEAD`:** `packages/spine/tests/test_sms_inbound.py | 73 +++++…-`, `1 file changed, 71 insertions(+), 2 deletions(-)`.
- **B's trailer paragraph:** one contiguous paragraph with exactly one `Claude-Session:` line (`grep -c` gave 1).
- **The module's wall time:** 18.829 s at the base → 33.215 s at A → 34.731 s at B.

## Instruments
None moved. The map is byte-equal, no bound file changed (`test_sms_inbound` is not in `tools/stranger_sources.json`), and there is no register entry.

## Words and screens
None. W6 asserts no reply text: only the route's `emergency_redirect` boolean.

## Departures
- **Numbers of texts:** W6 files two texts, "SOS" alone and 911 inside a facilities sentence. The coordinator asked for one of each kind. Neither carries a number or a name, so the number/name privacy scan that W1 runs does not apply.
- **The FIXTURE on disposition `admitted`** is mine. A queued report would have no card, so the witness could not read an overlay.
- **No `ponytail:` comment:** there is no deliberate ceiling in this test code.

## For the ledger
No row moves: witnesses only, nothing built (ruling 125).

## Could not verify
- W6's σ, and every σ of A: no product exists.
- That any pass other than those of `main` today would take a web engaged card that was never rendered. The page leg rests on the incumbent behaviour, which the SMS distress class measures; I did not drive it under the σ.
- CI's 3.12 run of the module (no push, no CI).
- My effort setting: my definition pins extra-high, and I cannot observe it.

## Closure
- **WT clean at `8bcfe9b7`:** `git status --porcelain | wc -l` gave 0.
- **Container:** `docker ps -a --format '{{.Names}}' | grep -c 4747` gave 0. `spine-intake-test-pg-4747` and its volume were removed by `db_util`'s `docker rm -f -v`. I touched no other container.
- **Scratch:** only under `<S>/4747/`: `commit-B.txt`, `added-B.diff`, and `logs/tipB-module.log` and the other `B-*` logs, beside commit A's files.
- **Harness:** it refused nothing. I used no `cd`, no `&` chain, no stash, no network, no `gh`, and did not push.
