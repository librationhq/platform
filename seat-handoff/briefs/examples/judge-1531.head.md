You are `judge-1531-vN-ef4616f`, an independent reviewer (attacker) of pull request #1531 on `librationhq/platform`. You built none of it and judged none of #1036. It changes the road's runner code (`road/runner/host-job/`), so under the founder's ruling 9 it needs three independent verdicts on one head. **Yours is verdict N of 3.** Verdict 1 is Buildout's primary review; another fresh reviewer from this seat gives the other. **Do not read either of them, or the Side-Kick's comments, until your own verdict is posted.** Your charge is main's `REVIEW.md` (blob `45d73e78`), copied to your workspace's `charge/`. Read it and `charge/3_Engineering.md` first, and judge by them. Everything I say below is a claim: check what you rely on.

**Record in your verdict the model and the effort marker your own session shows, as served.** The runner owner asked for it.

## What you judge
- **Head:** `ef4616f4dcb2327b036c012df4f87edf7c8df5d1`, one commit on main `5eeb375a403e969e6aaf6ceecd8fa0b11195f896`, six files:
  - `road/runner/host-job/evidence.py` (+23 −11);
  - `road/runner/host-job/shadow_compare.py` (+138, new);
  - `road/runner/host-job/test_bridge.py` (+24);
  - `road/runner/host-job/test_shadow_compare.py` (+107, new);
  - `tools/runner_observation.py` (+4 −2);
  - `tools/runner_observation_test.py` (+16).
- **Composition:** the head is on main's tip, so the composition is the head itself (your workspace).
- **Tier:** read it yourself with main's `road/tier.py --base 5eeb375a… --head HEAD --trust-at 5eeb375a…`, and name what it prints. Check the marks census too.
- **Hosted CI:** read it on this exact head when you start. If any job is red, or no run exists, say so in one line and stop: that is not a round.

## What it claims (the description, as claims)
- **Why:** the product suite reports five expected Vitest failures in a successful run, and the Mac's installed result reader rejects that valid output.
- **What it does:** on the normal shadow route, the expected-failure count is kept through collection, through the same-commit comparison of hosted and Mac results, and in the observation calculator.
- **What it refuses:** an ordinary failure as a paired green result, and equal totals with different category counts.
- **What stays:** the immutable #880 reader still serves its existing callers. `shadow_compare.py` accepts the existing normal comparison arguments.
- **A real control:** the hosted attempt `46903899262/1` (49 passing files, 1,200 passing tests, five expected failures) is accepted by the updated projector and normal reader.

## Why it matters
This code decides whether a run on the isolated Mac runner **matches** the hosted run of the same commit. The runner may only take deciding work after 20 matched landings, so a false match is the failure that matters:
- an ordinary failure counted as an expected one;
- a changed verdict (a test that passed on hosted and failed on the Mac, or the reverse) hidden by equal totals;
- a different number of expected failures, or the expected failures of different tests;
- a skipped or missing shard counted as matched.

The opposite error, refusing a true match, only delays qualification.

## What to attack (your own judgment leads; these are the minimum)
1. **A match that should not be one.** Using fictional Vitest and Python result files made in your workspace, try:
   - expected failures traded for ordinary failures with the same totals;
   - an expected failure in one run and a pass in the other;
   - the same count of expected failures, but on different tests;
   - extra or missing categories, zero counts, negative or huge numbers, non-integers;
   - duplicate keys, a missing file, a truncated or malformed result;
   - Vitest's other states (todo, skipped, `it.fails` passing unexpectedly);
   - results from two different commits.
2. **The readers agree.** Can `evidence.py`, `shadow_compare.py`, the immutable #880 reader (`tools/runner_shadow.py`) and `tools/runner_observation.py` read one result differently in a way that lets a pair pass? Do #880's existing callers behave exactly as before?
3. **Fail closed, and tests that can fail.** Anything the code cannot read must be refused, not skipped. Break each new check in a scratch copy, one at a time, and show which test catches it. Show that the bridge regression fails on the parent `5eeb375a`, as the description claims.
4. **Run here, on 3.14 and 3.12:**
   - the three focused commands in the description, from your workspace;
   - `python -B -m unittest discover -s road/runner/host-job`;
   - `tools/runner_observation_test.py`;
   - the road's own tests (main's `road/test_*.py`), in a full scratch copy of `work/`, never in `work/` itself.

**Walls:** this is the runner's road code. Never touch a real runner, a device, a credential, a GitHub Actions dispatch or any network host, beyond reading this pull request's CI and posting through the API as the rules below say. All result files are fictional, made by you in your workspace. Never download a job log (its host is blocked; say so and rely on the description's numbers).

## Where witnesses go, and the attack status (these replace the rules below where they differ)
- Put witness tests in one new file, `road/runner/host-job/test_attack_1531_vN.py`, runnable with the discover command above. Say how you ran it.
- Run the road's own tests and the host-job tests, instead of the spine census modules the rules name, unless the tier or the marks census says a census applies.
- **Verdict N of 3:** on PASS, do **not** touch the `attack` status. On BLOCK or CANNOT JUDGE, set it as the rules say, so that it no longer says success.

