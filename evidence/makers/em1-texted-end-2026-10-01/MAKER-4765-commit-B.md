*Saved by the orchestrator from maker 4765 (EM-1 witnesses, commit B: I4b last)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# MAKER 4765 — follow-up: I4b now runs last in W-I1 (commit B)

I moved leg I4b to the end of W-I1, after I7, in a second commit on `claude/em1-texted-end-witness-4765`, on top of `b86fa69c`. Commit A is untouched and nothing was pushed. Both witnesses are still red at the same first lines, and the four checks you named are green.

## The commit
- **B:** `d91918ece92f649cde6374d6b7d645d36ad67408`, "test: EM-1's W-I1 runs its I4b probe last, so the builder can see I5-I7 before PII-1 lands"
  - parent `b86fa69cc6d79a733b0a42a3d4f7216f21dfe0a3`
  - tree `8d20720933ff3113a60dd2604781a1fa201ba034`
- **Numstat** (the same as the commit's work manifest): `14	3	packages/spine/tests/test_overlay_release.py`
- **The file at B:** 940 lines, sha256 (16 hex) `65ad95a7ee0d9a22`.
- **Trailer:** the same paragraph as commit A, contiguous: Landing-Basis, one `Claude-Session:` line (counted: 1), then `Co-Authored-By: Claude Opus 5.5`. `git log --format='%(trailers)'` reads all three.

## What changed
- The loop over I4 and I4b is now a small local helper, `refuses(leg, number)`. Its three assertion lines are byte-identical to the old loop body; git's diff shows them unchanged.
- I4 stays where it was: `refuses("I4", "".join(("212", "-", "555", "-", "4242")))`. It has a one-line pointer to the note at the foot.
- I4b now comes after I7: `refuses("I4b", "".join(("+1", "212", "555", "4242")))`. The probe is still built at run time, with no literal, and every message names the leg, never the value.
- The dated comment above I4b says why it is last:
  - on a base without PII-1, the person-data guard does not see `+1` and ten digits written together, so once the act is built I4b is red there by Errata 1 E1's ceiling, not by a build defect;
  - run last, it lets the builder watch I5–I7 on r17 before PII-1 lands.
- Nothing else changed.

## Run lines (at B, dirty 0, no console build mounted)
| run | result | exit | wall |
|---|---|---|---|
| the new class | `Ran 2 tests in 22.862s` / `FAILED (failures=2)` | 1 | 23.6 s |
| soft legs run | `Ran 2 tests in 20.501s` | 0 | 21.2 s |
| `test_suite_integrity` | `Ran 6 tests in 40.673s` / `OK` | 0 | 40.9 s |
| `test_pii` | `Ran 14 tests in 19.041s` / `OK` | 0 | 19.4 s |
| `test_fictional_register` | `Ran 13 tests in 12.899s` / `OK` | 0 | 13.0 s |
| `archmap --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | 0 | 1.2 s |

**The new class.** Both failures are at the same lines as at commit A:
- W-I1 fails first at I1, `AssertionError: 404 != 200 : {"detail":"Not Found"}`, at `test_overlay_release.py:886`.
- W-E1 fails at L3, the same `404 != 200`, at :756.

**The soft legs run.** Each assertion is recorded instead of raised, one record per assertion call reached from the two methods.
- At B: 94 PASS, 27 ASSERTION, 0 ERROR — the same counts as at A.
- `compare_legs.py`, which compares method, assertion kind, verdict and message and ignores line numbers, printed:
  - `records A 121 B 121`
  - `B equals A with I4b's three records moved after I7: True`
  - `B labels of the last three W-I1 records: ['I4b', 'I4b', 'I4b']`
- W-I1's last records at B: I7 `409 != 200`, `404 != 409`, `'handoff_confirmed'` not found, unchanged count PASS; then I4b `404 != 422 : I4b`, echo check PASS, unchanged count PASS.
- To label I4b correctly I widened the leg-comment pattern in my scratch `legs.py` from `I\d+` to `I\d+b?`. No repository file was involved.

## What the builder should expect from I4b now
On a base without PII-1, once the act is built, I4b should now read `409 != 422`, not the "200, and it seals" that the Errata describes. After I7 the hold on card (a) is no longer live, so the act refuses the reason with a 409 and stages nothing. I worked this out from the plan's design and have not measured it. It is still red by the ceiling. On the PII-1 base, the route's person-data check refuses first and I4b should be green (422). The dated comment says only "red there by that ceiling", which stays true either way.

## Something to disclose in commit A
W-I1's I3 line (:898) holds a literal U+200B character, not the six-character escape `​` I meant to type: the edit tool decoded it. It behaves identically, and `Holds.test.tsx:396` already uses a literal U+200B. I left it alone because the instruction was that nothing else changes; my report on commit A did not mention it.

## Closure
- The worktree is clean at B: `git status --porcelain` shows 0 lines.
- Container `spine-intake-test-pg-4765` is gone: `docker ps -a --filter name=spine-intake-test-pg-4765 -q` counts 0.
- I removed my own ignored `web/dist` before the runs, so the reds read 404.
- New scratch files, all under `<S>/4765/`: `msg-B.txt`, `compare_legs.py`, and the logs `B-class`, `B-legs`, `B-test_suite_integrity`, `B-test_pii`, `B-test_fictional_register`, `B-archmap`.
- The harness refused nothing.
- To revert B alone: `git -C "$HOME/Work/.libration-platform-worktrees/em1-texted-end-witness-4765" revert d91918ece92f649cde6374d6b7d645d36ad67408`.

Clock (`date`): follow-up started Wed Sep 30 23:37:52 IST 2026; closed Wed Sep 30 23:41:12 IST 2026.
