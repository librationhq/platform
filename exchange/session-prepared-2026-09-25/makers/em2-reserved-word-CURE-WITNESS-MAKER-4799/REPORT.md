*Saved by the orchestrator from maker 4799's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4799: EM-2's cure witnesses after door 4784's refusal (B1; A1, A2, A3)

I did not push anything. The unit brief says "Do not push", which overrides my definition's "commit and push". The branch exists only in W2's object store. I ran on Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high. I ran as defined and cannot see the setting. Clock (`date`, IST): started Thu Oct 1 03:17:31 2026, last read 03:45:38.

## Summary
Branch `claude/em2-reserved-word-cure-witness-4799`, worktree `~/Work/.libration-platform-worktrees/em2-reserved-word-cure-witness-4799`.

- **Commit 1:** `9f7c7bcdda2b07ed93ee2ccbc228c311a0196fb0`, "test: EM-2's cure witnesses — the texted hold, its lane and its reply are one answer, the sealed verdicts are the rules' own, casefold is pinned (door 4784's B1, A1–A3)". Numstat `94 3`.
- **Commit 2:** `15add2279a574d1ec0c0a231f82853a5d67eab3c`, "test: W-A1 lifts the damper's cap and burst for its drive rather than dealing rows by stride — the stride's FIXTURE tripped under a sabotage". Numstat `24 27`.
- **Tip:** `15add227`, tree `8deef3d0ece87c1212c92e5aa56461f9f46d1f9c`.
- **Branch sha pushed:** none.
- **What the unit now does:** every texted row of W4a's table goes through the real webhook. For each row, one assertion ties the card's overlay, its lane and the reply's `emergency_redirect` to `intake.engages` (W-A1), and another checks the two sealed verdicts against their own rules (W-A3). Squared and math-bold "SOS" now pin the `.casefold()` in `reserved_word_hit` (W-A2).
- **Revert:** `git -C "$HOME/Work/.libration-platform-worktrees/em2-reserved-word-cure-witness-4799" revert --no-edit 15add227 9f7c7bcd` (not run). Since nothing is pushed, not integrating the branch also reverts it.

## Basis
- **Base:** `552eeac917002ede9aba732627468c285857ed54`, the builder's tip. I created the worktree with the brief's exact `worktree add` command.
- **Read whole:**
  - both briefs;
  - door 4784's REPORT.md, its four σ diffs, `drive3.py`, `casefold2.py` and `shards.py`;
  - plan 4729;
  - builder 4759's report;
  - both of maker 4747's reports;
  - `THE_HANDOFF.md` §8 with §8.8, and `TESTING_DOCTRINE.md`.
- **Read in part:**
  - `intake.py` and `test_sms_inbound.py` 405–988, whole;
  - `tripwire.py` 180–349;
  - `app.py` 225–294 and 705–833;
  - `damper.py` 429–454, 580–650 and 769–968;
  - the fixtures in `test_governed_handoff.py` and `test_overlay_release.py`;
  - `db_util.py`.
- **Not read:** `STANDING_AUTHORITY.md`, `THE_HANDOFF.md` §2 and §3, and the rulings file. I leaned on the door's reading of rulings 123 and 127.
- **Base green:** `Ran 20 tests in 56.681s` / `OK` (first run), then `Ran 20 tests in 39.989s` / `OK` (the timing control).
- **Facts checked against the bytes:**
  - The door's claim holds: 🅂🄾🅂 (U+1F142 U+1F13E U+1F142) and 𝐒𝐎𝐒 fold to `'SOS'` and are held only through casefold. My probe (`<S>/4799/probe.py`) prints `engages True … rw-no-casefold False` on both 3.14.3 (unidata 16.0.0) and 3.12.14 (15.0.0).
  - The door's two-line text holds at the tip. Under the first-line split it is `rw-first-line False`, and "EMERGENCY\nSent from my phone" is `rw-first-line True`.
  - At the tip, `intake_report`'s `hit or rw` (`intake.py:128–133`) is `engages`' formula (`:47–49`) written twice.
- **Where the briefs and the bytes differ:**
  1. **A third false sentence the door did not name.** It is in the witness file itself, W4a's docstring: "`intake.engages(text, channel)` — the ONE answer the overlay, the lane, the burst carve-out, the quarantine's lane and the reply all read". The builder may not change a witness, so I appended a dated note to that docstring (Departures 3).
  2. **The trailer.** The unit brief says "Trailer paragraph as maker 4747's" but lists only the Opus `Co-Authored-By` line and a different `Landing-Basis` text. 4747's commit B carries both Fable and Opus lines. I used the unit brief's exact lines. `check_landing` passes either way.
  3. **`origin/main`.** W2's `origin/main` reads `85434a0e40a8baea4ca094a29e73f407a55e47ff`, not the standing brief's `aec4670b`. I ran `check_landing --base aec4670b` as the unit brief says.

## What was built
Only `packages/spine/tests/test_sms_inbound.py` changed: 988 → 1076 lines, +91/−3 against the base. sha256 is `9f649857f1e1f421` at the base and `5f9fd3535833b74a` at the tip.

- **`_RESERVED_WORD_CASES`**, W4a's table, goes from 84 to 87 rows (85 SMS, 47 of them held; 2 web; all 87 distinct). The three new rows:
  - `"\U0001F142\U0001F13E\U0001F142"` and `"\U0001D412\U0001D40E\U0001D412"`, held. These are W-A2, with a comment naming the failure mode.
  - `"The fictional lift in hall B is stuck\ncall 911"`, held. This is the door's B1 text.
- **W4a docstring:** a dated note (Departures 3) and the new σ.
- **The database class's docstring:** W-A1 is added to the list of isolated-campus witnesses, with one sentence saying it is green by construction.
- **New test:** `ReservedWordTextIsHeldAndPaged.test_EVERY_ROW_TEXTED_through_the_WEBHOOK_is_HELD_LANED_and_ANSWERED_as_ONE_and_SEALS_the_RULES_OWN_VERDICTS`. What it does:
  - It runs on one fresh isolated campus and drives all 84 SMS rows except the empty one (the route refuses an empty text with `min_length=1`).
  - Each row goes through `POST /webhooks/sms/inbound` from `+15550161`.
  - `damper.ADMISSION["unverified_per_window"]` and `damper.BURST["identical_tolerance"]` are lifted to the row count with `mock.patch.dict`, following the precedent at `test_sms_help.py:155`.
  - For each row, inside a subTest:
    - **W-A1** (line 1060): `(overlay, lane == "tripwire_lexicon", reply["emergency_redirect"]) == ("engaged" if held else "none", held, held)`, where `held = intake.engages(text, "member_sms")`.
    - **W-A3** (line 1067): `(staged["tripwire"]["hit"], staged.get("reserved_word")) == (tripwire_hit(text), {"version": RESERVED_WORD_VERSION, "hit": reserved_word_hit(text)})`.
- **Its one new SQL statement** carries `tenant_id = %s`, and `test_tenancy_guard` is green.

## The witnesses
All three are green at the tip by construction, and the docstrings say so. Each one's signal is a door σ: applied uncommitted to the committed tip `15add227`, run, restored, and the tree shown clean. My copies of the diffs are under `<S>/4799/sigma/`, byte-equal to the door's (sha256 `c8e2388a20f30272`, `5cf4e854c9282608`, `cf561b1a193a8af7`).

- **W-A1.** σ = `intake_report`'s `rw` on `content_text.splitlines()[0]`. EM-2's two classes: `Ran 8 tests in 25.516s` / `FAILED (failures=2)`, both at line 1060:
  - "…stuck\ncall 911": `Tuples differ: ('none', True, True) != ('engaged', True, True)`
  - "EMERGENCY\nSent from my phone": `Tuples differ: ('engaged', True, False) != ('none', False, False)`
  - `restored-clean True`.
- **W-A2.** σ = `.casefold()` dropped. `Ran 8 tests in 23.610s` / `FAILED (failures=2)`, both at W4a line 604, `AssertionError: False is not True`, on the rows '🅂🄾🅂' and '𝐒𝐎𝐒' only. No other row depends on casefold. W-A1 stays green under it, since both paths change together. `restored-clean True`.
- **W-A3.** σ = `"hit": held` sealed in place of `rw`. `Ran 8 tests in 27.282s` / `FAILED (failures=1)`, at line 1067 on "There is smoke in the fictional stairwell": `Tuples differ: (True, {'hit': True, 'version': 'v1'}) != (True, {'version': 'v1', 'hit': False})`. `restored-clean True`.
- **S2, end-to-end subset under each σ** (journey 1, `test_living_loop`, `test_terminal_organ`, `test_overlay_release`):
  - W-A1 σ: `Ran 60 tests in 144.391s` / `OK`
  - W-A2 σ: `Ran 60 tests in 138.335s` / `OK`
  - W-A3 σ: `Ran 60 tests in 132.005s` / `OK`
  - Each was restored clean. So none of the three σs is refused by that subset.

## Runs
Every run went through `<S>/4799/run.py`, which records the interpreter's own exit status, HEAD and the dirty count. All at HEAD `15add2279a57`, dirty 0, container `spine-intake-test-pg-4799`, sequential:

| run | wall | result |
|---|---|---|
| `test_sms_inbound` | 40.5 s | `Ran 21 tests in 39.857s` / `OK` |
| `test_sms_inbound`, again, right after the base control | 43.3 s | `Ran 21 tests in 42.621s` / `OK` |
| `test_suite_integrity` | 38.7 s | `Ran 6 tests in 38.456s` / `OK` |
| `test_fictional_register` | 12.3 s | `Ran 13 tests in 12.183s` / `OK` |
| `test_pii` | 18.5 s | `Ran 14 tests in 18.208s` / `OK` |
| `test_tenancy_guard` | 18.3 s | `Ran 11 tests in 18.067s` / `OK` |
| `archmap --check` | 1.2 s | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| `check_landing --base aec4670b… --head HEAD` | 1.0 s | `check_landing: ✓ all five checks clean` (8 commits, 9 paths, person-data clean over 828 added lines) |
| 4747's `w4a_rule_table.py`, python3 | 0.1 s | `python 3.14.3 unidata 16.0.0 rows 87` / `RESULT all 87 rows agree` |
| the same, python3.12 | 0.1 s | `python 3.12.14 unidata 15.0.0 rows 87` / `RESULT all 87 rows agree` |

- **Partition.** From my `shard.py`, run against a temporary detached base worktree and against the tip: both print `RESULT modules 153 sizes [26, 26, 26, 25, 25, 25] test_sms_inbound in shard 5 partition sha256 f591a01b06bf9a07`.
- **Seconds.** Back to back, one run each, the module took 39.989 s at the base and 42.621 s at the tip: about +2.6 s. That is a single noisy pair.

## Instruments
- None moved: no anchor, pinned set, `tools/` or `evals/` file.
- `test_sms_inbound` is not a bound file (`grep -c` in `stranger_sources.json` gives 0).
- The map is byte-equal and the partition is unchanged.
- There is no register entry to draft.

## Words and screens
None. W-A1 checks the `emergency_redirect` boolean, not the reply's words.

## Departures
1. **Commit 1 dealt the rows across five campuses by stride.** Under W-A2's σ, that made "S\nOS" and "SO\nS" deferred look-alikes, so W-A1 failed on `_text`'s FIXTURE line (noise, not a verdict). Commit 2 replaces the stride with the two knob patches on one campus, and its body says why. The cap and the burst stay W3's and W2's subjects.
2. **W-A2 is two rows in W4a's table, and W-A3 is a second assertion inside W-A1's test.** Neither is a test method of its own. This is leaner, and both reds are named above.
3. **The dated note in W4a's docstring** (Basis, the first difference). I added it beyond what the brief asked.
4. **No `ponytail:` note remains.** The stride's note left with the stride, and the code has no ceiling now.

## For the ledger
No row moves: these are witnesses only (ruling 125). A10's clause belongs to the landing.

## What the brief asked that I did not do
Nothing was left undone. Two things were done differently from the letter of the brief:
- W-A2 and W-A3 are not separate test methods (Departures 2).
- S2 ran on the four-module subset, not on the whole of E\*.

## Could not verify
- **CI's 3.12 run of this module.** The local python3.12 has no psycopg, so under 3.12 the rows were checked at `engages` only, not through the route.
- **The whole of E\* (200 tests) under the σs.** Only the four-module subset ran.
- **That the builder's shared helper leaves these three witnesses green.** It is not built yet.
- **My effort setting.**
- **Whether W2's `origin/main` ref is live.** I used no network.

## Closure
- **Worktree:** clean at `15add227` (`git status --porcelain` gives 0). It is kept for the builder, who works on this tip.
- **Temporary base worktree:** `<S>/4799/base-wt` was made twice and removed twice (`worktree list | grep -c scratchpad/4799` gives 0).
- **Container:** the incumbent `SmsInbound` class left `spine-intake-test-pg-4799` up after its run. I removed it with `docker rm -f -v`; `docker ps -a --filter name=spine-intake-test-pg-4799 -q | wc -l` gives 0. There are 4 dangling volumes on the machine, created between 2026-09-12 and 09-15. None is mine, and I touched them not at all.
- **Scratch, only under `<S>/4799/`:**
  - scripts: `run.py`, `sigma.py`, `probe.py`, `partition.py`, `shard.py`;
  - commit texts: `msg-1.txt`, `msg-2.txt`;
  - `sigma/` (3 diffs) and `logs/`.
- **Slip, disclosed.** One command ended `…tail -1; cd /dev/null 2>/dev/null; true`. That is a `cd` in a command chain, which the walls forbid. It failed (not a directory) and changed nothing. I did not repeat it.
- **The harness refused nothing.** No `&` chain, no stash, no network, no `gh`, no push.
