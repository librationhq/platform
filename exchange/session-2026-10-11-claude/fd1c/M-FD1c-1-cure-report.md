# M-FD1c-1 cure round: the two defects I reported (maker 4855)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

Both defects are fixed, each in its own commit with a red run first. All seven modules pass on the final tree, and the two new witnesses bite under sabotage. The branch is not pushed. Main has not moved: it is still `a2eed0dfb42a3416b5ef437168285d245d555c81`. Clock: 03:45 to 04:06 IST, 2026-10-11 (read with `date`).

**Three places where what I built differs from your brief:**
- **Abandoned attempts are deleted, not CLOSED.** The migration's state check (0129) only allows CLOSED on a row that already has an outcome, and an issued-but-unsent attempt never has one. The cleanup role already has DELETE, and the profile's deletion rule is already "physical-delete".
- **The window is a new profile field, `issued_seconds`.** The profile had no duration field. The clock it carries belongs to the policy (30 days in the fictional binding), not to one attempt.
- **I added a third case you did not ask for.** After a restart (new generation and key), a queued web report left from before the restart made every drain fail. That includes the drain inside ordinary submissions, so all intake would stop. Same root as defect 2, so I cured it in the same commit.

**Where I worked:**
- Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-4855`
- Branch: `claude/fd1c-python-4855`, built on `68c3b0ca8`
- New local tip: `3cc18d0e4c5aec67a3a9468c0d0cc8b5f32b3bcd`, no upstream, worktree clean.

## Commits, with numstat (added, deleted)

**`c20a48f25` — the cap counts one issued window; the cleanup owner deletes older attempts on every issuance**

| added | deleted | path |
|---|---|---|
| 19 | 4 | `packages/spine/api/app.py` |
| 22 | 2 | `packages/spine/intake/web_attempts.py` |
| 84 | 0 | `packages/spine/tests/test_fd1c_native_gate.py` |

**`3cc18d0e4` — legacy intake no longer depends on the web authority**

| added | deleted | path |
|---|---|---|
| 23 | 11 | `packages/spine/intake/web_attempts.py` |
| 91 | 0 | `packages/spine/tests/test_fd1c_native_gate.py` |

Both commit bodies carry their red, green and sabotage result lines. Each ends with `Claude-Session: libration-phase-1-784211` then `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Touched files at the final tree

| sha256 (first 16) | lines | path |
|---|---|---|
| `6aee145cb8ba1cfe` | 1800 | `packages/spine/api/app.py` |
| `0f15cd9929b895ec` | 802 | `packages/spine/intake/web_attempts.py` |
| `c070a1d9b50221e4` | 635 | `packages/spine/tests/test_fd1c_native_gate.py` |

Every other file has the same hash I gave in M-FD1c-1. Total change from main to the final tree: +2318 / −14 across 10 files.

## Defect 1: anyone could close reporting for a campus

**What changed:**
- `PolicyProfile.issued_seconds` (an int, at least 1) sets how long an issued attempt counts against the cap.
- `issue()` counts only issued attempts whose issue time falls inside that window. Before counting, it runs `Authority.cleanup`, which had no caller until now.
- `Authority.cleanup` now also deletes the campus's issued attempts that are older than the window.
- A refused cleanup refuses issuance. The migration's header asks for exactly that: cleanup is bound before issuance is enabled.
- The fictional cleanup owner used to return True and do nothing. It now runs the deletes as the migration's cleanup role (`SET LOCAL ROLE spine_member_web_cleanup`), which cannot bypass row-level security. So the deletes are held to this campus, and the migration's cleanup grants get exercised.
- `ponytail:` in `api/app.py`: the window is 3600 seconds, a fictional provisional number.

**Witness:** `test_reporting_cannot_be_closed_by_abandoned_attempts`. It crawls with plain `GET /report`, keeping no cookie. It never sleeps: it pins `web_attempts.datetime` to move the clock.

**Measured red** (tree `68c3b0ca8` plus the witness, `SPINE_TEST_WORKER=4855`):
- "Ran 1 test in 29.052s / FAILED (failures=1)"
- "AssertionError: 503 != 303 : abandoned attempts closed reporting for good"
- The measuring half passed before that line. Issuance closed exactly when held + crawled = cap = 1000; nothing was held in that single-test run, so the 1001st GET was the first refused. The next person got the 503 page "Reporting or receipt access is unavailable.", and a day later still got 503.

**Green:**
- "Ran 1 test in 49.045s / OK", then the whole module "Ran 9 tests in 47.888s / OK".
- I then made the witness also bite the window filter. Re-run: "Ran 1 test in 49.830s / OK".
- The extended witness checks four things:
  - A day later a person gets the form, even with cleanup switched off.
  - The cleanup that runs on issuance leaves 2 issued attempts, and committed attempts are unchanged.
  - A burst inside the window is refused at cap − 2, and still refused at window − 1 second.
  - At window + 1 second the person gets the form.
- `test_tenancy_guard`: "Ran 11 tests in 16.671s / OK".
- `tools/archmap.py --check`: byte-equal.

**Sabotage, each restored afterwards (`cmp` exit 0):**
- Window filter removed from the count: "Ran 1 test in 31.134s / FAILED (failures=1)", "503 != 303 : abandoned attempts closed reporting for good".
- Cleanup call removed from `issue()`: "Ran 1 test in 29.801s / FAILED (failures=1)", "Tuples differ: (1002, 0) != (2, 0)".

## Defect 2: legacy intake depended on the web authority

**What changed** (all in `web_attempts.py`):
- When the drain entry finds the web authority closed, it now records "not taking part" instead of raising. The ordinary report commits.
- `_retain_drain_lease` used to raise; it is now `_holds_drain_lease`, which answers yes or no.
- `link_ordinary_receipt` returns a new `UNLINKED` result in two cases: the transaction does not hold the current web owner through its exit, or that owner cannot certify the attempt (an earlier generation, a retired key).
- In both cases the drained report lands and the attempt is linked to nothing. Nothing is written to the attempt ledger while the owner is closed, which is what the restore boundary protects.
- Genuine lineage contradictions (`FD1C_LINEAGE_STATE`, `CONFLICT`, `POLICY`, `COUNT`) still raise, as FD1c designed.

**Witnesses:**
- `test_web_authority_stopped_legacy_reports_still_land`: after `stop_and_wait()`, `POST /api/reports` returns 200 "admitted", the SMS webhook (fictional number +15550142) returns 200 "admitted", and two reports land.
- `test_web_authority_stopped_a_queued_web_report_still_lands`:
  - Two native reports are queued, with the damper's cap patched to 0.
  - While serving, the worker's `drain_overflow` lands the first and links it. Its receipt says "initially queued" and "A current admitted report is confirmed".
  - After stopping, the second still lands. Its attempt is unlinked and its queue row is gone.
- `test_web_authority_restarted_an_earlier_queued_web_report_still_lands`: a report queued under one binding and drained under the next lands, unlinked.

**Red** (tree `c20a48f25` plus the final witnesses):
- "Ran 3 tests in 16.288s / FAILED (errors=3)", each "packages.spine.intake.web_attempts.Unavailable".
- The first two raised from `drain_operation` (`web_attempts.py:326` on that tree).
- The third raised from `link_ordinary_receipt` → `eligible` → `read_scope`.
- An earlier red run, before I keyed the assertions on each test's own queue row: "Ran 3 tests in 16.569s / FAILED (errors=3)", same three Unavailable errors.

**Green:** "Ran 3 tests in 16.829s / OK", then with the final assertions "Ran 3 tests in 17.503s / OK".

**Sabotage, each restored afterwards (`cmp` exit 0):**
- The re-raise you asked for (the drain entry raises instead of recording "not taking part"): "Ran 3 tests in 16.053s / FAILED (errors=2)". Both stopped-authority witnesses fail with "web_attempts.Unavailable"; the restart witness correctly stays green.
- Second sabotage (the "cannot certify" case re-raises): "Ran 3 tests in 16.450s / FAILED (errors=1)", the restart witness.
- An earlier run of the first sabotage, before the assertions were keyed, gave "FAILED (failures=1, errors=2)". The extra failure was a knock-on ("2 != 1") from the previous test's leftover queue row, which is why I keyed the assertions.

**Runs that are not evidence, disclosed.** My first attempt at both sabotages passed the test names as one zsh string. The result was "Ran 1 test in 0.000s / FAILED (errors=1)", a loader error, twice.

## Full re-run on the final tree `3cc18d0e4`

Command: `SPINE_TEST_WORKER=4855 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.<module>`, with output saved and the exit status printed on its own line.

| module | result |
|---|---|
| `test_fd1c_native_gate` | "Ran 12 tests in 51.134s / OK" |
| same, verbose | "Ran 12 tests in 49.332s / OK" |
| `test_journey_1_member_reports` | "Ran 1 test in 20.554s / OK" |
| `test_tenancy_guard` | "Ran 11 tests in 16.704s / OK" |
| `test_suite_integrity` | "Ran 6 tests in 34.391s / OK" |
| `test_migrations` | "Ran 10 tests in 0.404s / OK" |
| `test_archmap` | "Ran 13 tests in 5.095s / OK" |
| native witnesses then journey 1, one process | "Ran 13 tests in 68.676s / OK" |
| journey 1 then native witnesses, one process | "Ran 13 tests in 67.249s / OK" |

The 12 native witnesses are my original eight, the cap witness, and the three legacy witnesses. No 4855 container is left (`grep` exit 1).

## Not done, and why
- **`rollback_and_wait` has no witness of its own.** It closes the same drain entry that `stop_and_wait` closes, which the witnesses cover. Seeing its short cut directly would need concurrency.
- **Production role membership was not exercised.** The tests run as the database superuser. Under a role that is not a member of `spine_member_web_cleanup` (for example a `spine_app` login), the `SET LOCAL ROLE` refuses, so issuance refuses with a 503 that the route does not log. Granting the cleanup role to the app's login, or running cleanup as a separate scheduler, is a deployment act.
- **I did not run the damper, worker or drain modules, or `test_stranger`.** They are not on the allowed list. `test_stranger` should still fail until the register is re-bound (ruling 194); that conclusion is from reading, not from a run.

## Left as findings, as you asked
- **Demo numbers on an unbound deployment.** The native help and 503 pages show "555-0199 (demo)" and "555-0100 (demo)" whether or not a synthetic campus is bound. Ruling 201's "cannot render on a real campus" is not enforced on these pages, and main's SPA does the same today.
- **`/emergency-help` precedence.** The native route is registered before the SPA catch-all, so a direct load of `/emergency-help` gets the native page. The web unit reconciles this.

## Open concerns
- **A sustained crawler still keeps issuance closed while it runs.** The cap is now a rate limit of 1000 per hour. A burst delays issuance by at most an hour, but anyone issuing 1000 or more per hour keeps it closed for as long as they continue. Per-client limiting upstream is the real cure; it is not this unit.
- **An attempt not sent within the hour is deleted by the next issuance.** Its form then answers 503, and the person's words survive only in their browser.
- **Lineage is lost for reports drained while closed or after a restart.** Those reports land, but the attempt stays unlinked for good, so its receipt says the current resolution cannot be confirmed. A forged or uncertifiable attempt is now quietly left unlinked instead of failing loudly; the protection itself, that no link is written, holds.
- **A genuine lineage contradiction on one queued web report still blocks that campus and channel's queue.** That includes the drain inside ordinary submissions. This is FD1c's design and I did not change it.
- **The native module's runtime grew from about 18 to about 50 seconds.** The cap witness issues roughly 2000 requests.
- **The cap witness depends on how `web_attempts` reads the time.** It pins the clock through the module's `datetime` name. If the window ever moves to the database clock, the witness's pin stops working.
- **There is no index on issue time.** The cleanup and count filter on it after the partial index on (tenant, issued clock) for issued rows.

## Revert
- These two commits: `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-4855 revert --no-edit 68c3b0ca8..3cc18d0e4` (newest first).
- The whole unit: `git revert --no-edit a2eed0dfb..3cc18d0e4`.
- Before any landing, main is untouched.

**Walls held.** I opened no walled path and read no vault. Data is fictional only (example.edu, +15550142, 555-01xx, 911). No sealed file, no push, nothing written in the session checkout. Scratch files are only under `<scratchpad>/4855/`. I did not measure tokens.
