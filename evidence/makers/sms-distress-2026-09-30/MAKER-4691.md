*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4691's own hand-back call in its transcript, byte for byte (the harness refuses a sub-agent's report file, and the agent did not route around that). Nothing is changed. This is hand-back 1 of 3 in that transcript.*

# MAKER 4691: the SMS distress card is built, three witnesses were red first, and nothing was pushed

The unit is built on branch `claude/gh-sms-distress-4691`, in two local commits. The three witnesses were committed red on the pinned base and are green at the tip. Each of the five sabotages turns its named witness red, and the E\* subset stays green under every one. All 15 module runs and the map check exit 0. Nothing was pushed, no pull request was opened, and nothing was run in or written to W2.

## Basis
- **Worker:** Maker 4691, Claude Opus 5.5. I ran at the effort my definition sets and cannot observe it; the founder asked for high. I spawned no agents.
- **Pinned base:** `276fde735d2e0a0aef960a2f956c703a3ca380c2`. `git -C <W2> merge-base --is-ancestor 276fde73… HEAD` gave `exit=0`.
- **W2 HEAD when I began:** `276fde735d2e0a0aef960a2f956c703a3ca380c2`.
- **W2 HEAD at the end:** `1be34465a26686865a02027b66069b2bfc4de706`. The pinned base is its ancestor (exit 0). The one commit between them is test-only: `301 0 packages/spine/tests/test_governed_handoff_races.py`. It touches none of my paths, and I did not rebase.
- **WT:** `~/Work/.libration-platform-worktrees/gh-sms-distress-4691`, branch `claude/gh-sms-distress-4691`.
  - Created with the brief's exact `worktree add` command, which reported `HEAD is now at 276fde73`.
- **Final tip:** `be93f90d9cdf6dc25d37a8450db4ecdc56d53004`.
- **Environment:** Python 3.14.3, Docker 29.8.1, container `spine-intake-test-pg-4691` on port 10192 (5501 + 4691).
- **Import check:** `env -C WT python3 -B -c "import packages.spine.triage.handoff"` resolved to WT's `handoff.py`. PYTHONPATH was unset.
- **Anchors, re-grepped before use at the base, all matching the brief:**
  - `_UNDISCOVERED` :837, `_discover` :985, `_state` :997, `_drift` :1019, `_recover` :1067, `_restore` :1111, `_isolated` :1377, `_nominate` :1403, `sweep` :1410.
  - In `sweep`: the pass list :1423, `discovered` :1442, `recovered` :1457, `held` :1465, the pass-1 loop :1493.
  - Tip anchors are given where used below.

## Files changed
Numstat is against the base; line counts and sha256 (first 16 hex) are at the tip.

| file | numstat | lines at tip | sha256 |
|---|---|---|---|
| `packages/spine/triage/handoff.py` | 45 / 11 | 1555 | `ce4e543de645700b` |
| `packages/spine/tests/test_overlay_release.py` | 332 / 0 | 560 | `d8aa08dbe33eeca6` |
| `packages/spine/tests/test_governed_handoff.py` | 5 / 3 | 3898 | `df73eb1fb13faf82` |

## The witnesses: red on the base, then ok
All three are in one new class, `SmsDistressCardIsSeenByTheHumanOnCall`, appended after line 228 of `test_overlay_release.py`.
- The class calls `db_util.start_db()` in its own `setUpClass`, with `addClassCleanup(stop_db)`, and sets `cls.api`.
- It imports `test_governed_handoff as gh` and `test_living_loop as living`, and borrows `_sign_in`, `_authority`, `_skeptic` and `_second_tenant`.
- Numbers used: `+15550147` to `+15550150`. No skip; no duplicate method name.

**Red run.** `SPINE_TEST_WORKER=4691 python3 -B -m unittest -v packages.spine.tests.test_overlay_release.SmsDistressCardIsSeenByTheHumanOnCall`, on the untouched product before commit A: `Ran 3 tests in 16.665s` / `FAILED (failures=3)`, exit 1. Three FAILs, no ERROR.
- **W1** `test_A_PERSON_WHO_TEXTS_A_DANGER_WORD_is_PAGED_and_OWNED_and_the_RECORD_says_she_CANNOT_yet_be_CLOSED` failed at line 380, leg 5, the named first assertion: `AssertionError: Lists differ: [] != ['5478a99a-50ca-4f29-87e6-ad529fcf4eaa']`. Legs 1–4 held on the base.
- **W2** `test_ONLY_an_engaged_card_whose_EVERY_report_is_SMS_is_TAKEN` failed at line 526, the WITNESS assertion: `AssertionError: Items in the second set but not the first: '137aabbc-…' : WITNESS: the taken set is []`. That is `set() != {a}`.
  - Card (d)'s fixture assertion (overlay `none` before the beat) held.
- **W3** `test_the_TWENTY_FIRST_sms_distress_card_is_TAKEN_on_the_NEXT_beat` failed at line 556: `AssertionError: 0 != 20`.

**Green run.** The same command at commit B: `W1 … ok`, `W2 … ok`, `W3 … ok`, then `Ran 3 tests in 17.551s` / `OK`, exit 0.

**How the legs follow the brief:**
- W1's legs follow the brief in order.
  - Leg 11 counts rows in `spine.emergency_handoff_permits` and `spine.delivery_projections` for the whole seed tenant.
  - Leg 14 asserts the SMS card's verified chain is exactly `report.received`, `redirect.handoff_progress`, `page.sent`, `page.acknowledged`, `redirect.handoff_progress`. The first progress fact must read `discovered`, `manual_required`, `no_compatible_predecessor`, predecessor None. The second must read `owner_claimed`, human, `dean-rivera`.
- **My choice in W3:** it also asserts `SETTINGS['batch_limit'] == 20` as a fixture assertion, so a moved batch limit fails as a fixture and not as the witness.

## The build (commit B, `handoff.py` only)
**P1, the arm (tip :857).** `_SMS_ONLY_ENGAGED` is the plan's §1.2 SQL, byte for byte, at `sweep`'s four-space string indentation:
- `c.overlay='engaged'`;
- `EXISTS(… r.source_channel='member_sms')`;
- `NOT EXISTS(… r.source_channel<>'member_sms')`;
- `NOT EXISTS(… spine.emergency_handoffs …)`;
- `ORDER BY c.created_at,c.card_id LIMIT %s`.

**P2, the loop (tip :1527–1528).** Directly after pass 1:
```
    for (card,) in _nominate(conn, t, _SMS_ONLY_ENGAGED, (t, n)):
        _isolated(conn, t, card, out, lambda: _discover(conn, t, card, out), label="card_id", classify=False)
```

**P3, the comments.**
- The comment above `_UNDISCOVERED` (tip :835–839) says:
  - a WEB `engaged` card stays out because its deflection may still render, and if discovered first it would be absorbed as `no_compatible_predecessor` for good;
  - pass 1b takes the SMS-only ones as manual obligations, quoting Contract §3: "a manual discovery record with nullable predecessor".
- **My choice:** I cite §3 (line 43 sits under its heading) rather than a line number, because line numbers rot.
- A doc comment on the arm, then two `ponytail:` comments:
  - Why not re-reading the predicate under the card lock is safe, as the brief states it, and when to revisit it: when a merge performer lands (ledger row G-A15-a, which I confirmed at `exchange/CAPABILITY_LEDGER.md:197`: "A merge performer (`card.merged`) with hold transfer").
  - The scan's ceiling: a tenant scan by overlay, as pass 1; an index on `(tenant_id, overlay)` if a campus ever carries many.

**P4, `sweep`'s docstring, words only; its first line is unchanged.**
- The pass list now reads "1. discovery (A), then 1b. SMS-only `engaged` cards as manual obligations (PR-126 (4)); …".
- `discovered` reads "pass-1 and pass-1b episodes …".
- `recovered` and `held.drift` are the brief's sentences (next section).
- **My choice, beyond the brief's list:** `failures` now says "card_id in passes 1 and 1b". Without it, that line would have implied pass 1b reports `episode_id`. It is the second site of the same change (§3.15), inside the permitted file.
- I restructured `held` as "{drift, cap}; neither is retried in the beat.", then the `drift` sentence, then "`cap` counts rows refused `eh_budget`."
- I kept `recovered`'s existing list of seam answers.

## The two docstring sentences: confirmed TRUE by reading before writing
**`recovered`.** "the lookups appended by pass 3's first two arms (expired claims and reconcile rows), whatever the seam said … The restoration arm's own lookup is appended and counted in no key; a restoration it permits is counted in `restored`."
- `_recover` is called only from pass 3's arms 1 and 2 (tip :1534, :1537).
- It counts `out["recovered"] += 1` (:1131) after `_observe` appends the lookup (:1119), whatever `seen.status` was.
- It counts nothing when no lookup is possible (`fake is None` or the store differs, :1110) or on a regression.
- `_restore` appends a lookup (:1167) and counts no key for it. It counts `restored` (:1172) only when it writes the restoration, which after a lookup requires `not_seen`.

**`held.drift`** (the door's sentence, PR-131). "`drift` counts a row refused `eh_entry_authority` or `eh_entry_claim`, or whose authority moved, only when the re-read under the locks finds no guard reason. With a reason, a row still live or seam-manual is manualized and counted in `manual`; a re-read that finds it confirmed or already manual writes nothing and counts it in no key."
- `_isolated` sends exactly those refusals to `_drift` (:1421).
- `_drift` counts drift if and only if `_state` returns None (:1052–1053).
- `_state` manualizes only when the reason is not None, is not `human_confirmed`, and the row is live or seam-manual (:1036). Otherwise it writes nothing.
- `eh_invalid_reason` (0127:1179–1183) returns `human_confirmed` for a card at `handoff_confirmed`, and returns the stored reason for an episode already manual for a non-recoverable reason.

**The reading I relied on:**
- I read "confirmed" as either the guard's reason `human_confirmed` or the phase `human_confirmed`.
- `_state`'s bind branch (:1032) is unreachable in a drift re-read. The drift-class refusals come only from `eh_current_epoch` (0127:937, :1050, :1265, :1330, :1357), `eh_validate_entry`, or `load_authority`. Those run only on queued, awaiting_human or seam-manual rows, and no row returns to `waiting_proof`.
- This was established by reading only; I did not drive a drift re-read.

## The five sabotages
Each was one hunk, applied on a detached scratch worktree at the tip (`…/scratchpad/4691/wt`) by `sigma.py`, which refuses unless its text occurs exactly once. After each, `git checkout` restored the tree and it printed `scratch tree CLEAN at be93f90d`.

| σ | the hunk | numstat | witness result | E\* subset, each `OK`, exit 0 |
|---|---|---|---|---|
| W1's σ | delete the pass-1b loop | 0/2 | W1 FAIL at :380, `Lists differ: [] != ['909a5eb2-…']`. W2 and W3 also red (`Items in the second set…`, `0 != 20`), as expected: the arm is gone | journey 1: 1 test in 24.650s · terminal organ: 28 in 31.697s · living loop: 20 in 44.803s |
| σ1 | drop `NOT EXISTS(… <>'member_sms')` | 0/2 | W2 FAIL at :526: `… : WITNESS: the taken set is ['a_danger_sms', 'b_mixed']`. W1 and W3 ok | journey 1: 1 in 27.290s · terminal organ: 28 in 33.705s · living loop: 20 in 48.384s |
| σ2 | drop `EXISTS(… ='member_sms')` | 0/2 | W2 FAIL at :526: `… : WITNESS: the taken set is ['a_danger_sms', 'c_reportless']`. W1 and W3 ok | journey 1: 1 in 29.047s · terminal organ: 28 in 31.621s · living loop: 20 in 48.152s |
| σ3 | drop the arm's `NOT EXISTS emergency_handoffs` | 0/2 | W3 FAIL at :558, after beat 2: `Items in the second set but not the first: '76f73ae4-…'` (20 of 21 taken). W1 and W2 ok | journey 1: 1 in 28.424s · terminal organ: 28 in 32.363s · living loop: 20 in 43.840s |
| σ4 | drop `AND c.overlay='engaged'` | 1/1 | W2 FAIL at :526: `… : WITNESS: the taken set is ['a_danger_sms', 'd_ordinary_sms']`. W1 and W3 ok | journey 1: 1 in 26.966s · terminal organ: 28 in 29.068s · living loop: 20 in 39.229s |

- Under σ1, σ2 and σ4, the W2 logs contain no line with `FIXTURE` (0 each).
- The E\* column covers these three modules only; it is not the whole E\* set.
- The scratch worktree was removed: `worktree remove` exit 0, and `worktree list` shows 0 entries for `4691/wt`.

## Whole-module runs
Run from WT's root, sequentially, one container, as `SPINE_TEST_WORKER=4691 /usr/bin/time -p python3 -B -m unittest -v packages.spine.tests.<module>`. Every module exited 0 on its first run; nothing was re-run and nothing failed under load.

| module | result | real (s) |
|---|---|---|
| test_overlay_release | `Ran 11 tests in 35.647s` / OK | 36.32 |
| test_governed_handoff | `Ran 91 tests in 617.826s` / OK | 618.38 |
| test_governed_handoff_races | `Ran 42 tests in 327.797s` / OK | 328.41 |
| test_journey_1_member_reports | `Ran 1 test in 19.894s` / OK | 20.60 |
| test_living_loop | `Ran 20 tests in 33.121s` / OK | 33.72 |
| test_terminal_organ | `Ran 28 tests in 22.570s` / OK | 23.16 |
| test_triage_exits | `Ran 36 tests in 16.909s` / OK | 17.47 |
| test_deflection_channel | `Ran 12 tests in 17.038s` / OK | 17.47 |
| test_sms_help | `Ran 4 tests in 17.166s` / OK | 17.81 |
| test_sms_inbound | `Ran 13 tests in 16.888s` / OK | 17.13 |
| test_notice_templates | `Ran 47 tests in 98.697s` / OK | 99.06 |
| test_suite_integrity | `Ran 6 tests in 34.349s` / OK | 34.51 |
| test_fictional_register | `Ran 13 tests in 9.737s` / OK | 9.84 |
| test_archmap | `Ran 13 tests in 4.959s` / OK | 5.04 |
| test_tenancy_guard | `Ran 11 tests in 17.239s` / OK | 17.40 |

- `test_tenancy_guard` is beyond the brief's list. I ran it under my definition's wall for any change that adds SQL; it is read-only.
- `python3 -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. The map was not regenerated.

## The diff-shape check
`git -C WT diff --numstat 276fde73… HEAD` names only the three files in the table above.
- **`test_overlay_release.py`:** additions only, all after the base's last line: `@@ -228,0 +229,332 @@`.
- **`test_governed_handoff.py`:** C-W3's docstring only, `@@ -3485 +3485,3 @@` and `@@ -3489,2 +3491,2 @@`. The hunk:
  ```
  -        `engaged`-only card discovered. With adapter=None and window_at=None:
  +        `engaged`-only WEB card discovered — its deflection may still render
  +        (an SMS-only `engaged` card is pass 1b's manual obligation, PR-126 (4),
  +        witnessed in test_overlay_release). With adapter=None and window_at=None:
  -        (d) an engaged-only card → no episode; (e) a second beat → no second
  -        episode and no second `discovered` fact.
  +        (d) an engaged-only WEB card, never rendered → no episode; (e) a second
  +        beat → no second episode and no second `discovered` fact.
  ```
- **`handoff.py`:** `grep -c '^-[^-]'` → `11`. Every removed line is a comment or docstring line:
  1. `#: Pass 1 (A): contact_attempted cards with no episode yet; \`engaged\`-only`
  2. `#: cards are Contract §1's visible exclusions.`
  3. `      1. discovery (A); 2a. state the guard can move now — bind or`
  4. `      discovered — pass-1 episodes this sweep's INSERT created (a concurrent`
  5. `        same-card discovery creates none).`
  6. `      recovered — pass-3 lookups appended, whatever the seam said`
  7. `        (not_seen, accepted, refused, unavailable or conflict).`
  8. `      held — {drift: rows refused \`eh_entry_authority\`/\`eh_entry_claim\` or`
  9. `        a moved authority whose re-read found no guard reason; cap: rows`
  10. `        refused \`eh_budget\`}; neither is retried in the beat.`
  11. `        refusal (card_id in pass 1, page_id for a stale seal), and one per`
- `_discover`, `_isolated`, pass 5, `paging.py`, `release.py`, `app.py`, `worker.py`, every migration and `ARCHITECTURE_MAP.md` are untouched: they are absent from the numstat.

## Runtime and shard
- **`test_overlay_release`, base:** `Ran 8 tests in 16.376s`, real 16.58.
- **At the tip:** `Ran 11 tests in 35.647s`, real 36.32. That is about +19.7 s, measured locally with other agents' databases running.
- **Shard:** I imported `evals/statespec_shards.py`'s `discover()` and `partition(…, 6)` read-only, at the tip and at the base (an archive of the base's tests, pointed at by rebinding `TESTS` in my process only). The script printed:
  - `modules tip 153 base 153`
  - `test_overlay_release tip shard [5] base shard [5]`
  - `test_governed_handoff tip shard [6] base shard [6]`
  - `test_governed_handoff_races tip shard [1] base shard [1]`
  - `shard sizes tip [26, 26, 26, 25, 25, 25] base [26, 26, 26, 25, 25, 25]`
  - `identical partition: True`
- No module changed shard.

## Commits (local only)
- **Commit A:** `8f72e59d3e4319e01cc33c17a53c5f5ba290f3c9`, tree `568c6b0f599ae77981b39572f521bf0252a16ea3`.
  - Subject: `test: a person who texts a danger word must be seen by the human on call — red on the integrated tip; C-W3's docstring says web (PR-128; door 4687 B1)`.
  - Manifest: `5 3 packages/spine/tests/test_governed_handoff.py` and `332 0 packages/spine/tests/test_overlay_release.py`.
- **Commit B:** `be93f90d9cdf6dc25d37a8450db4ecdc56d53004`, tree `8c5d152a5ff422caccac855981202d5c2b8e80d1`.
  - Subject: `feat: the emergency handoff discovers an SMS-only engaged card as a manual obligation, and the on-call human is paged (PR-126 (4))`.
  - Manifest: `45 11 packages/spine/triage/handoff.py`.
- Both commits end in one trailer paragraph with no blank line inside:
  - the brief's `Landing-Basis` line,
  - `Claude-Session`,
  - `Co-Authored-By: Claude Fable 5.1`,
  - a disclosed fourth line, `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`.
- **Branch sha:** `be93f90d9cdf6dc25d37a8450db4ecdc56d53004`, not pushed, as the brief orders.

## Revert
- Additive: `git -C ~/Work/.libration-platform-worktrees/gh-sms-distress-4691 revert --no-edit be93f90d9cdf6dc25d37a8450db4ecdc56d53004 8f72e59d3e4319e01cc33c17a53c5f5ba290f3c9` (newest first). This restores 276fde73's tree.
- The branch was never pushed, so dropping it also undoes everything.

## What I did not do, and why
- No push, no pull request, no landing, no full oracle: the brief and the never-line forbid them.
- W2 was never edited or run.
- **I did not rebase onto W2's new HEAD `1be34465`.** The brief pins the base; that commit is test-only and touches none of my paths.
- **Script-mode runs miss the new class.** Because the brief requires every addition after line 228, the new class and its imports sit after the module's `if __name__ == "__main__": unittest.main()` block. So `python3 test_overlay_release.py` run as a script runs only `OverlayRelease`. The suite and the shard runner import the module, which collects the class; `test_suite_integrity`'s collection check is green.
- **Two docstring edits beyond P4's four items, both in `sweep`'s docstring and words only:** the `failures` line, and `held`'s restructure into "{drift, cap}" (said above).

## What I could not verify
- The `held.drift` and `recovered` edge cases were established by reading, not driven: a drift re-read that finds a confirmed or already-manual row, and `recovered` under a refused commit.
- CI runtimes: the timings above are local only.
- σ against the whole E\* set: only the three modules the brief names.
- My own effort setting.
- Whether the oracle now running on W2 passes.

## Closure
- `docker ps -a --filter name=spine-intake-test-pg-4691 -q` → 0 containers.
- Volumes, closed by id: no volume id appears that was not in the saved pre-state list. The machine's count fell from 8 to 6 through other agents; none of the removed volumes is mine.
- No process of mine is alive (a `ps` search for `4691` found 0). My background monitor was stopped, and both wait loops exited 0.
- The scratch worktree was removed. `git -C WT status --porcelain` prints nothing.
- Logs, diffs and scripts are kept under `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4691/`:
  - the base and red runs: `red-base.log`, `green-tip.log`, `base-overlay_release.log`;
  - the sabotage runs: `sigma-*.diff`, `sigma-*-*.log`;
  - the module runs: `mod-*.log`, `modules-summary.txt`;
  - the scripts: `sigma.py`, `run_sigma.sh`, `run_modules.sh`, `shards.py`;
  - the commit messages: `commit-A.txt`, `commit-B.txt`.
