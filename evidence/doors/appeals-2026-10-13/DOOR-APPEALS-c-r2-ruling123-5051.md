*Saved verbatim by the orchestrating hand from worker 5051's SubagentHandback message (DOOR-APPEALS-c round 2, ruling 123's second door over the journey-1 re-binding; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:54 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 1 time, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

# DOOR 5051: ruling 123's second door over the round-2 re-binding in `8a8d15817` (branch `claude/appeals-4976`)

Worker 5051, report-only. I built none of this. Started Sun Oct 11 19:45:46 IST 2026 and finished 19:51:40 IST (both from `date`).

**The second door's answer: NO.** The re-binding does not bind unreviewed bytes and does not weaken the instrument. Round 2 moves one digest, journey 1's, to the sha256 of exactly the bytes at `f28cbea00`, which are the bytes at the tip. Every round-2 hunk in that file is quoted in entry 33 with its reason. No assertion is loosened. `tools/stranger.py` is byte-identical to main. This NO covers these exact bytes. Ruling 123's first condition (an ordinary door's signature on them) is still owed; see Could not verify.

## Measured opening
- **Subject.** `W=<HOME>/Work/.libration-platform-worktrees/appeals-4976`.
  - At the start: `git -C W log --oneline -1` gave `8a8d15817 records: re-bind journey 1 for round 2; register entry 33`, and `git -C W status --short` printed nothing.
  - At the end: `rev-parse HEAD` gave `8a8d15817fa7097dc44b6273b21ddbf5d9c959b2`, and `status --porcelain | wc -l` gave `0`.
  - `git -C H rev-parse --short main` gave `a2eed0dfb`.
- **The unit's commits** (`git log --oneline a2eed0dfb..8a8d15817`): `d79169e68`, `758fafd42` (round 1, with the round-1 re-binding), then `856e29043`, `c87351785`, `45379e52d`, `091192cd9`, `f28cbea00` and `8a8d15817` (round 2).
- **Containers.** `docker ps -a --format '{{.Names}}' | grep -c 5051` gave `0` before the runs and `0` after them. `docker info` answered `29.8.2`.
- **Scratch.** I used `/private/tmp/claude-501/5051/`, the path the brief names, rather than the session scratchpad. It held an archive export, two driver scripts and two run logs. All of it was deleted at 19:51:40 IST: `rm -rf` gave rc=0, then `ls` answered "No such file or directory".
- **Writes.** Nothing was written in W, in H or in any repository. Nothing was fetched or pushed, and no gate was run.
- **Read first.** THE_HANDOFF §2, §3 and §8. Ruling 123 (RULINGS_2026-09-30.md:15–19). Rulings 64 (RULINGS_2026-09-24.md:78) and 89 (:989). Ruling 235 (RULINGS_2026-10-11.md:5–7). Then, as claims: the maker's round-2 report (:62–66), door 5013's report, and entries 32 and 33 (W/exchange/CHECKER_CHANGES.md:727–806).

## 1. Which digests moved
- **Across the unit.** `git -C W diff a2eed0dfb..8a8d15817 -- tools/stranger_sources.json` shows exactly two moved digests:
  - journey 1: `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d` → `7da094818e21e8c00c91fb6e74c47f5770deaa1e48e76eb2210ea1f0ceaa25f0`;
  - journey 5: `f81a6049022ac2bb856fdc4463b5b7fabb2b137530fbce0ec67f9f977a96057c` → `01591afc7dd4af6929c1535fca92eef0781a8c496b18ec9b4c17df0dd4ed9abb`.
- **Commit by commit** (`git log -p a2eed0dfb..8a8d15817 -- tools/stranger_sources.json`):
  - Round 1, `758fafd42`, moved both: journey 1 `65c7ab56…` → `1b5b2d8d008164e8ac53e7ee55008b9ea42b6ec8c6dddbcf3b7fd2885e443f43`, and journey 5 to `01591afc…`. That is door 5013's subject.
  - Round 2, `8a8d15817`, moved one line: journey 1 `1b5b2d8d…` → `7da094818e21e8c00c91fb6e74c47f5770deaa1e48e76eb2210ea1f0ceaa25f0`. This matches the maker's claim.
- **The new digest matches the file.** `shasum -a 256 W/packages/spine/tests/test_journey_1_member_reports.py` gave `7da094818e21e8c00c91fb6e74c47f5770deaa1e48e76eb2210ea1f0ceaa25f0`. Journey 5 gave `01591afc7dd4…abb`, its round-1 value, which round 2 did not touch.
- **Unchanged** (the tip's JSON, read whole):
  - `reviewed_base` is `ac26388c7d8173a6d0942dbbfb351a58ace913b3`;
  - the six `required_ids` and the other twelve digests appear in no hunk;
  - `git diff --stat a2eed0dfb..8a8d15817 -- tools/` shows only `tools/stranger_sources.json | 4 ++--`;
  - `git diff --quiet a2eed0dfb 8a8d15817 -- tools/stranger.py` gave rc=0.
- **Other bound files.** `git diff --name-only 758fafd42 8a8d15817` shows journey 1 as the only one of the 14 bound files that changed in round 2. `test_appeals.py` and `test_human_act_actor.py` also changed but are not bound.

## 2. The reviewed change
- **Sizes.** Numstat for journey 1: `139 15` from main to the tip, and `26 14` for round 2 (`758fafd42..8a8d15817`).
- **Which bytes are bound.** Journey 1's blob sha256 at each commit: `758fafd42` → `1b5b2d8d…`, `c87351785` → `e73b7787…` (an intermediate, bound by nothing), `f28cbea00` → `7da094818e21…`, which equals the tip. `git diff --name-only f28cbea00 8a8d15817` shows only `exchange/CHECKER_CHANGES.md` and `tools/stranger_sources.json`. Entry 33's "the file's sha256 at `f28cbea00`" holds.
- **The round-2 hunks.** I read all three; the docstring and the `capture.` lines are untouched. Each change maps to entry 33's verbatim quotes:
  1. `contest` drops `"reporter_ref": OKAFOR` and gains `"token": smoke["receipt_token"]`. Quoted at :765; the reason is door 5011's B1, the receipt's token.
  2. The one stranger probe `{**contest, "reporter_ref": WREN}` becomes a loop over two bodies: `{"report_id": …}` with no token, and the same id with `receipt["receipt_token"]`. Each still asserts exactly `(404, nowhere.json())` with the same message. Quoted at :766.
  3. `held = appeal.HELD.format(who=SEAT)` becomes `held = appeal.HELD`. Quoted at :767; the reason is the member's sentence (door 5013's A1, interim pending batch item 26). `appeal.py:138` reads `HELD = "You said this was wrong. A named human holds that."`.
  4. The reply's key set gains `"mark"`, and `DRAFT_MARK` is expected. Quoted at :768. This tightens the test.
  5. `for kept in (OKAFOR, "the first answer was wrong")` gains `SEAT`. Quoted at :769. This tightens the test.
  6. `("appeal.opened", "human", OKAFOR)` becomes `("appeal.opened", "human", f"reporter-of:{smoke['report_id']}")`. Quoted at :770. It is still an exact tuple checked with `assertIn`.
  - The only other bytes are two comment blocks that strike the old lines (4 and 3 lines). They contain no code; see A3.
  - The line arithmetic closes: 14 removed lines = 3 + 6 + 1 + 2 + 1 + 1, and 26 added lines = 4 + 3 + 3 + 2 + 4 + 4 + 3 + 1 + 2.
- **No assertion loosened.** I counted assert call sites (AST `Call` nodes whose attribute starts with `assert`, from `git show <ref>:<file>`):
  - `a2eed0dfb`: 96. `758fafd42`: 112. `8a8d15817`: 112, with the same count for every kind (assertEqual 91, assertNotIn 4, assertTrue 5, assertIn 6, assertLessEqual 2, assertNotEqual 2, assertFalse 1, assertRaises 1).
  - Round 2 adds no call site and removes none. The stranger assertion now runs twice.
  - The named-identity body left journey 1 because the product now refuses it by body shape before any read. `W/packages/spine/api/app.py:263–276`: `if self.reporter_ref is not None: raise ValueError("an anchored appeal names nobody")`. See A1.
- **The "smoke" contest.** No journey-1 byte moved for B4. The contest's words contain "smoke" (`intake/tripwire.py:51`). The fire card is pinned at `("active", "handoff_confirmed")` at journey :752. `appeal.py:100–103` does not engage a card whose hold already ran. See A2.
- **Round 1's hunks.** I read them all from main to the tip. They match door 5013's account and entry 32's quotes (:732–733), which are door 5013's signed scope.

## 3. `check_source` refused first, reproduced
- **Export.** `git -C W archive --format=tar -o /private/tmp/claude-501/5051/tip.tar 8a8d15817 -- tools packages verifier ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env'` gave rc=0. A count of walled names under those three directories at the tip gave 0. The export held journey 1 at `7da094818e21…`.
- **Driver.** It loads the export's own `tools/stranger.py` with `importlib`, run under `python3 -I`, and calls `check_source(root=export)`. It printed `stranger.py ROOT = /private/tmp/claude-501/5051/export | capture = /private/tmp/claude-501/5051/export/packages/spine/tests/stranger_capture.py`.
- **Old digest.** I restored the parent's index (`git show f28cbea00:tools/stranger_sources.json`, whose journey-1 line is `1b5b2d8d…`). At 19:49:37 IST it printed `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`, rc=1.
- **Tip digest.** I put the tip's index back (`git show 8a8d15817:…`, sha256 `8374bb83…`). At 19:49:45 IST it printed `source contract OK`, rc=0.
- **Commit order is consistent.** `f28cbea00` was committed at 18:59:33 +0530 and `8a8d15817` at 19:01:32 +0530, so the maker's 18:59:41 refusal falls between them. I read no log of it.

## 4. Runs (one per shell call, no `cd`, against W)
- `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5051 PYTHONPATH=W python3 -P -m unittest packages.spine.tests.test_stranger` ran from 19:50:04 to 19:50:10 IST: `Ran 34 tests in 6.170s` / `OK`, rc=0.
  - The module resolved to `W/packages/spine/tests/test_stranger.py` (`find_spec`).
  - Its `test_source_contract_matches_actual_capture_bindings` (:343) calls `check_source()` on W's tree.
- `…test_journey_1_member_reports` ran from 19:50:25 to 19:50:49 IST: `Ran 1 test in 23.322s` / `OK`, rc=0. The only other output was a starlette deprecation warning.
- At the end, `docker ps -a --format '{{.Names}}' | grep -c 5051` gave `0`, and W's porcelain count was `0`.

## BLOCKING

**None.**

## Advisory

- **A1. Journey 1 no longer checks a stranger who names someone in an anchored appeal.**
  - The round-1 probe `{**contest, "reporter_ref": WREN}` is gone. That channel is now closed by body shape at app.py:263–276, before any read.
  - It is witnessed only in the unbound `test_appeals.py:163–169`, as "not 200" and "the three answer alike". All three guesses there are on an existing report, so no assertion compares a named-ref body on an existing report against one on a non-existent id.
  - Journey 1's property is not loosened: both new probes assert exact `(404, nowhere.json())`.
  - Wording: entry 33 does not say that the second probe's token is her own ① report's (`receipt`, journey :418). It is a valid token for a different report.
- **A2. Journey 1 does not witness the B4 cure.** Its own contest trips the wire, and the fire card is `handoff_confirmed` at :752.
  - After ⑦, journey 1 asserts neither the card's overlay nor the `tripwire{hit}` sealed on its `appeal.opened`.
  - The maker's report records the observation (round-2 report :100). Entry 33 does not.
  - Nothing was loosened, because nothing pinned it before. It is for the ordinary door, or for a later witness.
- **A3. Entry 33 does not quote the round-2 strike comments.** The two comment blocks that strike the old journey-1 lines (around tip :780–783 and :804–806) are in the bound bytes. They contain no code. Wording only.
- **A4. The bound journey now pins the reverse of round 1 on "who holds it".** `SEAT` is asserted absent from her read. This is the interim for the founder's batch item 26 (ruling 215 against ruling 252's "who holds it"). Any answer from him moves journey 1 again and owes another re-binding under ruling 123.

## Could not verify

- **Ruling 123's first condition.** An ordinary door over these exact bytes (journey 1 at `7da094818e21…`) is not on record. `ls exchange/session-2026-10-11-claude/appeals/` shows door reports only over `758fafd42`: `DOOR-APPEALS-a-ordinary.md` and `DOOR-APPEALS-b-64b.md` both name `758fafd42` only. My NO covers the bytes, not that signature.
- **The guard's non-refusal.** "The maker's `sed` edit … was not refused (exit 0)" is the maker's claim. Harness guard events are not in the repository.
- **The time of the maker's refusal (18:59:41 IST).** I read no log of it. The mechanism is reproduced in item 3, and the time sits between the two commit times.
- **The red-first runs of B1–B4 and item 5, and the other round-2 modules** (test_appeals, test_api and the rest). I did not drive them; the brief names only test_stranger and journey 1. The maker's table at round-2 report :70–89 stands as a claim.
- **The behaviour of the appeal organ** (the token, the throttle, the engage). That is the ordinary door's charge, not this one.

SAFE
