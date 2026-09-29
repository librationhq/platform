*Landed copy: 5 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4676 — the cure of door 4672's B1 on the C-W unit: C-W16a expects `reconcile`, not `claimed`; plus A1's pause assertions (PR-124)

You are MAKER 4676 for the Libration AI Platform (Claude Opus 5.5; your definition pins xhigh effort — the founder asked for high; run as defined and note it). You spawn no agents. Read this whole brief, then door 4672's B1 and A1, before any command.

## Tier, cliff, role
T2 witness correction inside maker 4663's unit (tests only); no product, migration or fixture change; no cliff; fictional data only. Sub-agent of the accountable hand: one commit on a branch off maker 4663's tip, reported. **No push, no pull request.** You change exactly what the door's B1 and A1 name and nothing else; every other line of the two modules stays byte-identical.

## Basis — pin the tip, refuse if it moved
The unit under cure is branch `claude/gh-cut-c-witnesses-4663`, tip `3d821f5254df2c6c38a6552b59c11e370010a165`, in the worktree `~/Work/.libration-platform-worktrees/gh-cut-c-witnesses-4663` — you never edit it. First command: `git -C "~/Work/.libration-platform-worktrees/gh-cut-c-witnesses-4663" rev-parse HEAD` must print `3d821f52…`; otherwise STOP and write the refusal. Create your worktree from that tip and work ONLY there:
`git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" worktree add "~/Work/.libration-platform-worktrees/gh-cut-c-witnesses-cure-4676" -b claude/gh-cut-c-witnesses-cure-4676 3d821f5254df2c6c38a6552b59c11e370010a165`
Call it WT. Every git command names it; every test runs from WT's root (`env -C "<WT>" …`; no `cd` in chains; no `&` chains). Worker id 4676 (container `spine-intake-test-pg-4676`, port 5501+4676 — compute it). Scratch only under `…/scratchpad/4676/`.

## Read first
- Door 4672's report `…/scratchpad/4672/REPORT.md` — B1 (the whole paragraph) and A1; its item 4 table for the first-assertion lines you must not move.
- The witness you cure: `packages/spine/tests/test_governed_handoff_races.py` `GovernedHandoffCutCAuthorityChange.test_C_W16a_invalid_authority_between_intent_and_fence_calls_nothing_then_cancels` (:925–980 at the tip) and its docstring; the two you harden: `GovernedHandoffCutCConcurrency.test_C_W10_…` (:771–790) and `test_C_W11_…` (:814–833), whose `paused` events are set at :775 and :818.
- The SQL that makes B1 true: maker 4664's `7c622f8c` — read `eh_episode_mirrors`'s `ELSIF box.state='claimed' THEN UPDATE … SET state='reconcile'` and the `manual_required` branch's `NEW.recovery_pending := EXISTS(claimed/reconcile row)` in `~/Work/.libration-platform-worktrees/gh-0127-amendments-4664/db/migrations/0127_governed_emergency_handoff.sql` (read-only; W2 does not yet carry it at the moment you start — it is being integrated). PR-117 (4) and PR-123 in C's `exchange/PRESUMED_RULINGS.md`; contract §4's `cancelled` row ("if an earlier possible entry exists it must be reconcile instead") and TRANSITION-CORRECTION U6/S4c.
- `exchange/TESTING_DOCTRINE.md`, `exchange/THE_HANDOFF.md` §3.14–§3.18, §8, §8.8 in WT.

## The two changes — exactly these
1. **B1 — C-W16a's post-beat expectation.** After the first beat, for each of the four campuses, the claimed row under a newly absorbing manualization is `reconcile` with `recovery_pending` true — never `claimed`. Change `self.assertEqual(self._states(x.card), [('claimed', 1)], out)` to expect `[('reconcile', 1)]`, and add, beside the phase/reason assertion, an assertion that the episode's `recovery_pending` is true (read what `gh.cutc_episode` returns; if it does not carry `recovery_pending`, read it with the module's own SQL helper the way the incumbent witnesses do — no new fixture). Rewrite the docstring sentence "the claimed row left for D (`zz_eh_episode_mirrors` cancels pending rows only)" to state the decided behaviour (PR-117 (4); contract §4: an earlier possible entry becomes `reconcile` with the recovery owed; TC U6/S4c proof order) and keep "First RED on B" naming the same line — the RED on B stays `[] != [('reconcile', 1)]` at the same assertion. The post-lease expectation `[('cancelled', 1)]` with `failures == []` stays as it is: D's lookup `not_seen` on the reconcile row settles it `cancelled` (the guard admits `cancelled` when `eh_invalid_reason` is non-null) and the proof order is `manual_required` then `recovery_completed`.
2. **A1 — the pause assertions in C-W10 and C-W11.** After the joins in each, add `self.assertTrue(paused.is_set(), '<the race did not happen: the loser never paused, so the two beats ran one after the other and this witness proved nothing>')`, placed AFTER the named first assertion so the REDs on B do not move.
Nothing else: no other witness, no product file, no fixture, no docstring beyond C-W16a's, `test_governed_handoff.py` byte-identical.

## Method — the REDs must stay where they were
1. Pre-state: your container filter prints nothing; per-volume owners recorded by id.
2. Before editing, run the three witnesses at the tip with your worker id: `env -C "<WT>" SPINE_TEST_WORKER=4676 python3 -B -m unittest -v packages.spine.tests.test_governed_handoff_races.GovernedHandoffCutCAuthorityChange.test_C_W16a_invalid_authority_between_intent_and_fence_calls_nothing_then_cancels packages.spine.tests.test_governed_handoff_races.GovernedHandoffCutCConcurrency.test_C_W10_two_workers_discover_one_card_once packages.spine.tests.test_governed_handoff_races.GovernedHandoffCutCConcurrency.test_C_W11_two_workers_dispatch_one_episode_once` → paste the three FAIL lines and assertions (`[] != [('claimed', 1)]` at :967; `0 != 1` at :790; `0 != 1` at :829).
3. Edit. Paste the exact hunks (`git -C "<WT>" diff`).
4. After: the same three → still FAIL at the same assertions, C-W16a's now `[] != [('reconcile', 1)]` (paste); then the WHOLE races module under default discovery → `Ran 32 tests / FAILED (failures=20)`, 12 ok (the 11 receipt tests and C-W23c), 0 ERROR — paste the summary and every FAIL line's first assertion; `git -C "<WT>" diff --quiet 3d821f52 HEAD -- packages/spine/tests/test_governed_handoff.py db/ packages/spine/triage packages/spine/worker.py packages/spine/paging.py` → 0; `python3 -B -m unittest packages.spine.tests.test_suite_integrity` → OK; `python3 -B tools/archmap.py --check` → 0.
5. Closure: container absent; children reaped (`ps` filtered by `cutc_child_main|SPINE_TEST_WORKER=4676`); per-volume listing by id shows none of yours.
6. Commit locally, no push. Subject `test: C-W16a expects the claimed row to owe reconcile under an absorbing manualization (door 4672 B1); C-W10/C-W11 assert their pause fired (A1)`; body: B1 quoted, the SQL and rulings the new expectation rests on, the RED-on-B lines before and after, A1's two assertions, yourself (maker 4676, Claude Opus 5.5); `Work manifest:` numstat; ONE final trailer paragraph, no blank line inside:
```
Landing-Basis: founder 2026-09-29 · PR124 C-W cure under live continuation
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```

## Walls (narrowed, never widened)
The sealed set; never open `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, or `~/Work/Libration Docs`; no `pkill`; no clock override; no `git stash`; never edit maker 4663's or 4664's worktree; container `spine-intake-test-pg-4676` only; fictional data only.

## Report
`…/scratchpad/4676/REPORT.md`: tip; WT/branch/commit/tree; numstat; sha256 (16 hex) before/after of the races module; the three REDs before and after; the hunks; the whole-module summary with every FAIL line; what you did not do; what you could not verify; the revert command; closure. If the harness refuses the report file, return the whole report as your final message text — never route around the refusal. Otherwise return ONLY the path.
