*Saved verbatim by the orchestrating hand from worker 5013's structured hand-back through the Workflow runner (DOOR-APPEALS-c, ruling 123's second door; run wf_8c666110-782, agent a19d89238cf90e265; the harness refuses sub-agent report writes); extracted from the run's journal by scratchpad/wfreport.py at 16:45 IST, 2026-10-11. Disclosure: the text below is the agent's own 'report' field; nothing added or removed. Served model per its transcript: claude-opus-5-5. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 1 time, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

# DOOR 5013 — ruling 123's second door over the re-binding in `758fafd42` (branch `claude/appeals-4976`)

Worker 5013, report-only. Started 16:33:36 IST and finished 16:42:40 IST, Sun Oct 11 2026 (both from `date`). I built none of this.

**Measured opening.**
- **Subject.** Worktree `<HOME>/Work/.libration-platform-worktrees/appeals-4976`.
  - HEAD before and after: `758fafd42c06f07db4e6181b4b9064e9a455e859` (`git -C … rev-parse HEAD`). Unchanged.
  - Porcelain line count: 0 before and 0 after (`git -C … status --porcelain | wc -l`).
  - Commits over main `a2eed0dfb`: `d79169e68` then `758fafd42` (`git log --oneline -3`).
- **Containers.** Containers whose name carries 5013 (`docker ps -a --filter name=5013 -q | wc -l`):
  - 0 at 16:39:42 IST, before the run;
  - 0 at 16:42:35 IST, at the end.
  - The one module I ran, test_stranger, started no container.
- **Scratch** at `/private/tmp/claude-501/5013/` held:
  - an archive export of the tip's `tools packages verifier` only (no walled path lies under those three);
  - a sparse clone limited to `/tools/ /packages/ /verifier/ /exchange/CHECKER_CHANGES.md /ARCHITECTURE_MAP.md`. It was a local clone of the subject worktree's repository; nothing was fetched from any remote;
  - three driver scripts.
  - All of it was deleted at 16:42:40 IST: `rm -rf` rc=0, then `ls` answered "No such file or directory".
- **Scope.** Ruling 123 charges this door "only with 'does this bind unreviewed bytes or weaken the instrument?'" (RULINGS_2026-09-30.md:17).
  - My SAFE is the verdict on that question, about the re-binding. It does not sign the appeal organ's behaviour, which is door 5011's.
  - Door 5011's report was not in `exchange/session-2026-10-11-claude/appeals/` at 16:41:52 IST (`ls -la` showed only `M-APPEALS-report.md`). So there is no other door's refusal to quote.

## The second door's answer

NO

Verdict: SAFE.
- The re-binding binds exactly the two journey files' committed bytes at the tip: `1b5b2d8d…` and `01591afc…`. Each equals its blob's sha256.
- Nothing else in the contract moves.
- The instrument's code is byte-identical to main.
- This NO is given for those exact bytes. Ruling 123's first condition, an ordinary door's signature on them, is still owed (see Could not verify).

## Mandate, item by item

**(1) Every changed line of both journey files, main → tip, read whole.**

Journey 1 (`git diff a2eed0dfb 758fafd42 -- packages/spine/tests/test_journey_1_member_reports.py`, numstat `127 15`):
- I read the whole diff, and the surrounding legs ④, ⑥, ⑥b, ⑦ and ⑧ at the tip (:470–560 and :600–935).
- The 15 removed lines (`git diff -U0 … | grep '^-'`), each accounted for:
  - **5 docstring lines.** Each is struck and corrected, or qualified in place.
  - **1 import line**, widened to `appeal, worker`.
  - **4 lines of the old ⑦ comment.** They are struck verbatim at :763–765. Its last sentence, "The container is real — it refuses its own removal (0112).", is kept before the TRUNCATE probe.
  - **5 code lines:**
    - `[v for v in served if "appeal" in v] == []` became exact equality to the seat's two routes, plus a new assertion that both are gated (:774–779).
    - `cur.fetchone()[0] == 0` is the same count with a message added, now taken right after the stranger's refused appeal (:790–794).
    - The verified-chain lower bound grows from `{wren, fire}` to `{wren, fire, bare}` (:863).
    - Fire's ordered story gains three literals.
    - Fire's act list gains three acts.
- No assertion is dropped or loosened.
- `SESSIONLESS` (:200, the exact census of routes that need no session) is untouched. So that pin also requires the two new console routes to be gated.
- ⑥b still asserts that `SEAT` is absent from her read before any appeal (:741).
- The capture calls are identical: the sha256 of the lines containing `capture.` is `a43a2248…` at both refs.
- The required test method keeps its name, `test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG` (main :382, tip :405).
- Assert calls: 96 at main, 112 at the tip.
  - Definition: AST `Call` nodes whose callee attribute starts with `assert`, counted statically with `ast.walk` over `git show <ref>:<file>`.
  - By kind: assertEqual 78→91, assertNotIn 2→4, assertTrue 4→5.
  - Unchanged kinds: assertFalse 1, assertIn 6, assertLessEqual 2, assertNotEqual 2, assertRaises 1.

Journey 5 (numstat `5 2`):
- With the module docstring removed, the module's AST is equal main → tip (`ast.dump` compare: True; docstring equal: False).
- So the change is words only, as entry 32 says.

**(2) The index.**
- Parsed at both refs with `json.loads(..., object_pairs_hook=…)`, which refuses a repeated key at any level. No key is duplicated.
- Shape, the same at `a2eed0dfb` and `758fafd42`: top-level keys `reviewed_base, required_ids, files`; `files` has 14 entries; `required_ids` has 6.
- Digests: every one equals the sha256 of its blob in its own ref's tree. Mismatches: 0 of 14 at main, 0 of 14 at the tip.
- Unchanged: `reviewed_base` (`ac26388c7d8173a6d0942dbbfb351a58ace913b3`), `required_ids`, and the set of file keys.
- Moved digests: exactly two, `packages/spine/tests/test_journey_1_member_reports.py` and `packages/spine/tests/test_journey_5_verifier_establishes.py`.
- The tip's bound bytes are `d79169e68`'s (`d79169e68 == tip bytes: True` for both files). So the commit message's "each the file's sha256 at d79169e68" holds.
- Index blob sha256: main `5ad0f492…`, tip `75af1300f5827ad6…`. The tip's value is the maker's figure.

**(3) The caller: `tools/stranger.py` `check_source` (:132–150), driven in a scratch export.**
- The driver loads the export's own `tools/stranger.py`. Its `ROOT` and its `capture` both resolve inside the export.
- Tip tree with main's index: `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`, rc=1.
- Tip tree with the tip's index: `source contract OK`, rc=0.
- Control: the tip's index with only journey 5's digest put back to main's value gives `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_5_verifier_establishes.py`, rc=1.
- So each of the two moved digests is load-bearing.

**(4) The reverts, driven in the sparse scratch clone.**

The entry's own revert line:
- The entry gives `git revert <this entry's commit> d79169e68`; the maker's report gives `revert --no-edit 758fafd42 d79169e68`.
- Run from a detached `758fafd42`: rc=0, two revert commits.
- `git diff --quiet a2eed0dfb HEAD` gives rc=0: the tree equals main.
- `check_source` gives `source contract OK`, rc=0.
- Porcelain: 0.

A lone `git revert --no-edit 758fafd42`, from a fresh detached `758fafd42`, rc=0:
- What it leaves (`diff --stat a2eed0dfb HEAD`):
  - the index and `CHECKER_CHANGES.md` are back at main;
  - `appeal.py` and both journey files stay at the tip (appeal.py +281, journey 1 142, journey 5 7).
- `check_source` gives `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`, rc=1.
- Entry 32 is gone from the register (`git grep -c '^## 32 '` rc=1).
- The entry does describe this: "Reverting either one alone turns the contract red: one leaves bytes it does not bind, the other binds bytes that do not exist."
  - The first clause is the state I drove.
  - The second clause I did not drive (see Could not verify).

**(5) `test_stranger`, once.**
- Run with the brief's command, worker 5013, from 16:39:56 to 16:40:03 IST.
- Result: `Ran 34 tests in 6.772s` / `OK`, rc=0.
- Its `test_source_contract_matches_actual_capture_bindings` (:343) calls `check_source()` on the subject worktree itself.

**(6) The instrument's code, main → tip.**
- `git diff --quiet a2eed0dfb 758fafd42 -- tools/stranger.py packages/spine/tests/stranger_capture.py packages/spine/tests/test_stranger.py` gives rc=0.
- The other ten bound files are also unchanged, rc=0: `__init__.py`, `db_util.py`, `local_tsa.py`, `test_capability_ledger.py`, journeys 2–4, `test_living_loop.py`, `test_third_party_verifier.py` and `verifier/verify_libration_export.py`.

**(7) The guard, and how the entry records the admission.**
- Entry 32 says: "The guard: the maker's edit of `tools/stranger_sources.json` was not refused (the `sed` exited 0)."
- Ruling 235 makes the re-binding the maker's own bytes in its branch: "no hand write of either file is needed".
- No refusal occurred, so none had to be recorded first or routed around.
- Entry 32's condition 4, "the refusal recorded first", takes the refusal to mean the instrument's refusal:
  - This is the same reading as entries 27 and 28, whose evidence is door 4722's logged `check_source` refusal preceding the commit (CHECKER_CHANGES.md).
  - It gives that refusal with a `date` time of 16:09:18 IST, before the re-binding commit (16:22:14 +0530).
- It keeps the guard's non-refusal separate, and does not dress it up as either a refusal or an authorization.
- On the bytes, the admission is recorded honestly. The guard's own behaviour cannot be observed from the repository (see Could not verify). One imprecision is A2.

## BLOCKING

**None.**

## Advisory

- **A1. Ruling 215 against ruling 252: the member read now shows the seat's internal handle. This is outside this door's charge, and I raise it for door 5011 and the hand as a probable fork.**
  - What the bound journey 1 pins: `held = appeal.HELD.format(who=SEAT)` (:797) as the words of the POST response (:802) and of the `GET /api/reports/{id}` read, which needs no session (:805).
    - `SEAT = "dean-rivera"` (test_living_loop.py:109).
    - `HELD = "You said this was wrong. A named human holds that: {who}."` (appeal.py:84).
  - The hand's reading of ruling 215 (RULINGS_2026-09-30.md:506) says a member-facing surface shows the seat's published name "and never the internal handle".
  - The exposure is new:
    - The open queue's row carries no seat or owner field (console/queue.py:121–151).
    - Whoever holds the report ids that queue serves now learns the handle. app.py's own docstring says so (:603–606).
  - Ruling 252 asks that "the receipt shows the contest and who holds it". No published-name field exists in code at the tip: `git grep -i 'published_name\|published name'` outside `exchange/` finds one unrelated comment.
  - The maker disclosed the choice in its report: "The seat id is shown because ruling 215's published name does not exist on main." Entry 32 is silent on it.
  - By START_HERE's third law, a collision with a founder ruling is a fork for him.
  - It does not bear on the re-binding question. It neither weakens the replay nor binds unreviewed bytes. A later cure would re-bind journey 1 again under ruling 123.
- **A2. Entry 32's condition 4 names a commit that did not yet exist.**
  - It says: "before the re-binding, `check_source()` at `d79169e68` answered … (Sun Oct 11 16:09:18 IST 2026, `date`)".
  - But `d79169e68` was committed at 16:21:02 +0530 (`git log --format='%cd' --date=iso`). So the 16:09:18 refusal was over a working tree, not that commit.
  - The substance holds over git objects:
    - the tip's journey bytes equal `d79169e68`'s;
    - `d79169e68`'s index equals main's (`git diff --quiet a2eed0dfb d79169e68 -- tools/stranger_sources.json` rc=0);
    - (3) reproduces the refusal.
  - Wording fix: "over the working tree that became `d79169e68`", or cite this door's reproduction.
- **A3. Entry 32 says "Four docstring passages are struck and corrected beside the old words."**
  - Three struck passages are in the module docstring: :36, :87 and :99–100.
  - The fourth is a code comment in ⑦ (:763–765), not docstring.
  - A fifth docstring passage (:47–49) is qualified by an insertion, without a strike.
  - Wording only.
- **A4. ⑦'s member acts run on a client that holds a seat's session.**
  - `_sign_in()` at :659, in ⑥, is not undone before ⑦. The cookie is cleared only at :814.
  - So these requests all carry the seat's cookie: the stranger's appeal (:784), her appeal (:795) and the `contested` read (:803).
  - Nothing is wrong today:
    - `create_report`/`_appeal` and `report_read` take no session (app.py diff);
    - the unchanged `SESSIONLESS` pin keeps both routes session-less by dependency.
  - But a later handler that read the cookie inside the body path would not be caught by ⑦. ⑥b's read (:737) already had the same pattern.
  - This neither weakens the instrument nor counts against the re-binding.
- **A5. A lone revert of `758fafd42` also removes entry 32 itself.**
  - The red state it leaves (journey 1 unbound, driven in (4)) is then explained by no register entry.
  - The entry's sentence does not say which commit leaves which state.
  - Wording only. Suggested: "reverting `758fafd42` alone leaves journeys 1 and 5 unbound; reverting `d79169e68` alone leaves the index binding bytes no longer in the tree".

## Could not verify

- **Ruling 123's first condition.** I have not established that an ordinary door signed these exact bytes (journey 1 `1b5b2d8d…`, journey 5 `01591afc…`). Door 5011's report was not present at 16:41:52 IST. My NO covers the bytes, not that signature.
- **The guard's behaviour.** "The guard did not refuse my edit of `stranger_sources.json` (sed exited 0)" is the maker's claim.
  - The harness's guard events are not in the repository.
  - Whether any Edit or Write attempt came before the `sed` is not recorded.
- **The time of the maker's refusal (16:09:18 IST).** I read no log of it. The refusal itself is reproduced in (3) over git objects.
- **Journeys 1 and 5 green at the tip.** I did not run them: the brief names only test_stranger, and door 5011 runs the journeys. The maker's claim stands as a claim: "Final runs at `758fafd42`, each a separate process, each `OK`: … test_journey_1 1 …".
- **The maker's sabotages S1–S12 and its red runs.** Not driven by me. Its own hedges, verbatim:
  - "A corrected run against main was not captured."
  - "Journey 1's red was not captured before the build; it would have been an ImportError on the new module."
- **A lone revert of `d79169e68`.** Not driven, since the brief did not name it. The entry's "the other binds bytes that do not exist" is unverified.
- **Entry 32's census counts.** `HUMAN_ACTOR_SITES` 18 → 19, `_HUMAN_ACT_PAYLOADS` 24 → 26 and `HUMAN_ACT_LITERALS` 24 → 26 are outside this mandate and were not counted.

SAFE