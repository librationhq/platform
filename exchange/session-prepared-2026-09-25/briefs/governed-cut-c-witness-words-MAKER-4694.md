# MAKER 4694 — four witnesses say exactly what they prove, and one fails where it used to error (doors 4678 and 4690; PR-127, PR-133)

You are MAKER 4694 for the Libration AI Platform (Claude Opus 5.5; your definition pins xhigh effort — the founder asked for high; run as defined and note it). You spawn no agents. Read this whole brief before any command. **This unit is small on purpose: words in four docstrings and one assertion split in two. Do not grow it.**

## Why this unit exists
A witness is an instrument, and an instrument that overstates what it proves, or that breaks instead of failing, misleads the next hand. Two doors judged the governed emergency handoff's witnesses SAFE and recorded five places where a witness's words or form are not yet exact. None changes what any test checks; one changes HOW a test goes red.

## Tier, cliff, role
T1 test-only engineering inside the fictional enclosure. No product file changes. No real-use cliff. Sub-agent of the accountable hand: commits on your own branch, reported. **No push, no pull request.**

## Basis — pin the tip
The base is the integrated product candidate, the checkout `/Users/deepankerseth/.codex/worktrees/platform-landing/Libration AI Platform` (W2), at `1be34465a26686865a02027b66069b2bfc4de706`. **You never edit W2 and never run anything from it.** First command: `git -C "<W2>" merge-base --is-ancestor 1be34465a26686865a02027b66069b2bfc4de706 HEAD` must exit 0, otherwise STOP. Create your worktree from the pinned sha and work ONLY there:
`git -C "<W2>" worktree add "/Users/deepankerseth/Work/.libration-platform-worktrees/gh-witness-words-4694" -b claude/gh-witness-words-4694 1be34465a26686865a02027b66069b2bfc4de706`
Call it WT. Every git command names it; every test runs from WT's root (`env -C "<WT>" …`; no `cd` in chains; no `&` chains). Worker id 4694 (container `spine-intake-test-pg-4694`, port 5501+4694). Scratch only under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4694/` (call the parent of that directory S).

## Read first
1. Door 4690's report: `S/4690/REPORT.md` — its §4, §6 and advisories A1, A3, A4, A5.
2. Door 4678's re-judgment: `S/4678/recheck/REPORT.md` — what it says of E-W7 and E-W7b (search for `E-W7`): its item "Is the withheld COMMIT real?" and its advisory A3 ("E-W7 and E-W7b certify a guard against a constructed state").
3. The rulings: `/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/PRESUMED_RULINGS.md` — PR-127 and PR-133.
4. In WT: `packages/spine/tests/test_governed_handoff_races.py` — `test_E_W7…` (:1953), `test_E_W7b…` (:1993), `test_P_W1…`, `test_P_W3…` (:2197), `test_P_W4…` (:2243), and the two apparatus classes `CutCUnsentCommit` and `CutCLiveAckLoss`; `packages/spine/triage/handoff.py` `_recover`, `_enter`, `_unless_idle` (READ ONLY); `exchange/TESTING_DOCTRINE.md` whole.
**Anchors drift: re-grep every line number before you use it, and say that you did.**

## What you change — ONE file, `packages/spine/tests/test_governed_handoff_races.py`, exactly this
- **W1 — P-W1 fails where it errored (door 4690 A1).** Today the assertion after the beat builds its left-hand tuple with `datetime.fromisoformat(after['first_due_at'])`; when the row was counted but not corrected, `first_due_at` is null and the test raises `TypeError` inside its own arguments — red as an ERROR. Make the named failure a FAIL: assert on the raw row first (its `origin_basis`, and that `origin_at` and `first_due_at` are present), then parse and compare as today. Keep every comparison the test makes now; add none beyond the presence check. **Prove it:** on a detached scratch worktree of your own under `S/4694/`, apply door 4690's sabotage d1x to `handoff.py` (S1's UPDATE replaced by `pass`, the count kept — its diff is `S/4690/sigma/sigma_d1x.diff`, its definition the entry `d1x` of `S/4690/sigma.py`; read both and apply the same one hunk yourself), run P-W1, and paste the summary: it must read `FAILED (failures=1)` with no `errors`, red at your new assertion. Then apply the first maker's own σ (`S/4690/sigma/sigma_m1.diff`) and show P-W1 still goes red at the assertion it named before. Restore; prove the scratch tree clean.
- **W2 — P-W3's docstring names the basis of "one commit" (door 4690 A3, A4).** Say, in the docstring only: that the two facts landing in ONE commit is enforced by the store's deferred check (migration 0127's `eh_validate_capture`, the `eh_recovery_consistency` refusal — read it and cite it by its name, not by a line number), that no sabotage of the organ alone can redden the timestamp assertion, and that the equal timestamps corroborate by timing. Where the docstring's σ line says "`_recover`'s S5a branch", say "`_recover`'s close (TC's S3 pair)". No assertion changes.
- **W3 — P-W4's docstring says its state is constructed (door 4690 A5).** One sentence: the state "COMMIT read, then an error with no sqlstate on a connection that is open and IDLE" is the ruled case (PR-119 A5) built by the apparatus; a real lost acknowledgment reaches the client as a closed connection, which is E-W7's and the world path's case. No assertion changes.
- **W4 — E-W7's and E-W7b's docstrings say their guarded state is an apparatus construction (PR-127).** One sentence each, of the same kind: what `CutCUnsentCommit` constructs, and that it is the branch's ruled input, not a state this campaign has observed a real driver produce. Read door 4678's words on it and do not claim more than they do. No assertion changes.
**If, reading the code, you find that any sentence this brief asks for is NOT TRUE, STOP on that sentence and say what is true.**

## Method
1. Pre-state: `docker ps -a --filter name=spine-intake-test-pg-4694` empty; `docker volume ls -q` saved (closure is by volume id, never by count).
2. Make W1–W4. Run from WT's root, sequentially, one container: `SPINE_TEST_WORKER=4694 python3 -B -m unittest -v packages.spine.tests.test_governed_handoff_races` (whole module), then `packages.spine.tests.test_suite_integrity` and `packages.spine.tests.test_archmap`, then `python3 -B tools/archmap.py --check` (exit 0, map unchanged). Paste every summary line with wall time and exit code.
3. The two sabotage runs of W1, as above.
4. **The check that cannot be vacuous:** `git -C "<WT>" diff --numstat 1be34465a26686865a02027b66069b2bfc4de706 HEAD` names ONLY `packages/spine/tests/test_governed_handoff_races.py`; paste the whole diff (`-U0`); every changed line is inside the five named tests' docstrings or P-W1's assertion block. The count of test methods in the module is unchanged (paste `grep -c "    def test_"` at base and tip).
5. Closure: your container absent; no child of yours alive; volumes by id; your scratch worktree removed; WT clean.

## Commit (local, no push) — ONE commit
`test: four handoff witnesses say what they prove, and P-W1 fails where it errored (door 4690 A1, A3, A4, A5; PR-127)`. The body names the rulings, each change and why, and yourself (maker 4694, Claude Opus 5.5); a `Work manifest:` block equal to the commit's numstat; ONE final trailer paragraph, no blank line inside:
```
Landing-Basis: founder 2026-09-30 · PR133 witness words under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```
(A fourth `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` line naming yourself is lawful and disclosed.)

## Walls (narrowed, never widened)
The sealed set (`.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`, `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`, `CLAUDE.md`, `Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`); the fourteen files bound by `tools/stranger_sources.json` (PR-132) — you change none, and no file named `tools/stranger_sources.json`; never open `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, or `~/Work/Libration Docs`; write nothing under `exchange/`; no `pkill`; no clock override; no trigger disablement; no `git stash`; never edit another worktree; container `spine-intake-test-pg-4694` only; never run an `acceptance_` method; fictional data only. **Path you may change:** `packages/spine/tests/test_governed_handoff_races.py`. Nothing else. If a requirement cannot be met inside it, STOP and say so.

## Hand-back
The harness refuses a sub-agent's report file: return the WHOLE report as your final message text — never route around the refusal. Fixed content: the base you pinned and W2's HEAD when you began; WT, branch, your tip, its tree; each of W1–W4 as made, with its hunk; the sentences you wrote and the code or report lines that make each true; the two sabotage runs' summary lines; every module summary with wall time and exit code; the numstat and the whole diff; what you did not do; what you could not verify; the revert command; closure. Other agents and a six-shard run are using databases on this machine: run sequentially, and if an incumbent timing-sensitive test fails once under load and passes alone, report BOTH runs. If the network fails under you, say so and say which runs you re-ran. If you cannot finish, say so plainly — never stretch a claim.
