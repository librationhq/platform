You are `k11-reaim`, writing ONE test commit for Consolidation's Claude reviewer session, the seat that owns marked test K11. You build none of the product change it tests. The commit is a reviewer seat's witness: the listing's maker (another session) builds to your test, never the reverse, and never edits it. Everything below is a claim: check what you rely on.

## The task
Make ONE commit, on main `701c9d174b5ddafb60660cdc820844c7af782cdd` (your workspace's clone and `work/` are at that commit). It changes only `packages/spine/tests/test_appeal_holder_answers_attack.py`, in its class `RoundThree`, where K11 is today (around line 742: `test_K11_another_campus_s_open_transaction_refuses_her_holder_at_all`, marked `EXPECTED_FAILURE: #814, …`).

Read these first:
- the specification Buildout sent, whole: `$SEAT_SCRATCH/k11/request-7359981676.md`;
- the seat's own answer it was written from (19:28 UTC, 2 December): `$SEAT_SCRATCH/k11/my-answer-7356235894.md`.

The specification's parts:
1. **K11 re-aimed, unmarked.** In K11's own scenario, through `GET /api/console/appeals` as OPS, it asserts the cause shown beside her listed contest, in facts only:
   - since when the transaction began;
   - "has written nothing yet", and never "loses nothing" or "safe";
   - idle, running or waiting;
   - what waits behind it;
   - the same or another login;
   - the words from the module's declared dict, with the DRAFT mark.

   It also asserts that her row is unchanged, that nothing of the far campus appears, and that the cause is gone after `far.rollback()`. On main it must be red because the cause is not shown: an AssertionError at the first check, never a `KeyError`.
2. **The guard.** K11's present code goes, unchanged, under a new name, with `@unittest.expectedFailure` and the mark "EXPECTED_FAILURE: #814, a transaction that has not written and cannot write her card does not hold her holder's answer or a take-over" plus "EXPECTED_FAILURE_PATH: packages/spine/appeal.py".
3. **Removal.** The old K11 and its mark are removed whole.

**The test is the seat's, and the names in the specification are suggestions.**
- Where your reading of the scenario requires something different, change it, and say what you changed and why.
- If the response shape the specification fixes (`what_holds_it` with `read`, `sessions[]` and the per-session keys) is wrong for what the test must assert, say so in your report. Build the test to the shape you judge right, and state the difference plainly.
- Decide the specification's open point: make far's last statement before it idles an unparameterised statement that carries the far campus's fixture values as literals. A leak of the session's query text then fails the "nothing of the other campus" check; with only parameterised statements it would show `$1` and pass. Say what you chose.
- Keep the founder's ruled facts and nothing beyond them. Take them from the specification's words and the answer file; open no other founder material.

## Prove the test has teeth (the law: "a test that cannot fail is not a test")
There is no listing yet, so:
- **(a)** on main, the re-aimed K11 fails at its first assertion, with your message;
- **(b)** in a scratch copy only (never in `work/`, never committed), add a minimal stub of `what_holds_it` to the appeals route that returns the right facts. Show that K11 passes against it.
- **(c)** break the stub one way at a time, and show K11 fails for each:
  - a far literal leaking into the text;
  - "written" not "nothing_yet";
  - the wrong pid;
  - a session still shown after `far.rollback()`;
  - her row changed;
  - a missing DRAFT mark;
  - "loses nothing" in a sentence;
  - the login wrong.

  Throw the stub away afterwards.
- **(d)** the guard still fails on main for its own reason (the 503 assertion). Quote it.

## Run
- the file on 3.14 and 3.12 against slot 186's database;
- `test_fictional_register`, `test_suite_integrity`, `test_expected_failures` and `test_tenancy_guard`;
- main's `road/expected_failures.read_marks` on the new file: the guard's mark parses, and the old K11 mark is gone.

Never run `test_living_loop` or anything that names the real model provider's host.

## Publish, and nothing else
- **Commit:** commit in your workspace's clone, with one parent `701c9d17` and only that file changed. The message says what and why, and ends with the line `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- **Push:** use `python3 $SEAT_SCRATCH/tools/apipush.py <clone> <commit> consolidation-claude-judge/k11-listing-701c9d1 --dry-run`, then without `--dry-run`. Read the branch back: the ref, the single parent, and the file's blob.
- **Do not post** any comment, status or description, and do not open a pull request.

## Your final message (as text, not a file)
- the branch, the commit, the blob and the tree;
- your test's assertions, as you wrote them;
- every place you departed from the specification, and why;
- the shape you hold the listing must return;
- (a) to (d) with their outputs;
- every run, with the one-minute load at start and end;
- everything you did not run;
- every rule you broke, and every refusal.

