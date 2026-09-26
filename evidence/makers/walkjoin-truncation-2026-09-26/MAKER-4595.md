*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4595: test_walk_join stops its container, and the verifiers' head words say what was compared

- **Worker:** 4595 (Opus 5.5, xhigh). I spawned no agents.
- **Branch:** `claude/walkjoin-truncation-4595`. **Worktree:** `~/Work/.libration-platform-worktrees/walkjoin-truncation-4595`. **Container:** `spine-intake-test-pg-4595`.
- **Base (the tip I built on):** `23cf69b7aca77b11f783708acc23478ac482644e`, which was `origin/main` at my fetch (2026-09-26T00:01Z).
- **Pushed:** `b9c6381a2bf04e3bf4c46e67990fe56b18e37d44`. One commit on the base. `git ls-remote origin refs/heads/claude/walkjoin-truncation-4595` returns that sha.
- **Main at the end:** `origin/main` is now `df55890c`, three commits later (`bd2a1ddb`, `25126e6d`, `df55890c`). `git diff --stat 23cf69b7 origin/main` over my four paths and `ARCHITECTURE_MAP.md` printed nothing. `git merge-tree --write-tree origin/main HEAD` exited 0.
- **Revert:** `git revert --no-edit b9c6381a2bf04e3bf4c46e67990fe56b18e37d44`. The branch is not landed.

## Files changed (`git diff --numstat 23cf69b7 HEAD`; line counts and sha256 taken at HEAD)

| path | +/− | lines | sha256 (16 hex) |
|---|---|---|---|
| `packages/spine/proof/verify.py` | +19 / −6 | 454 | `25cdce430989880d` |
| `packages/spine/tests/test_third_party_verifier.py` | +73 / −1 | 877 | `38982181e41414d6` |
| `packages/spine/tests/test_walk_join.py` | +1 / −0 | 364 | `6f29cebe57893a98` |
| `verifier/verify_libration_export.py` | +20 / −6 | 553 | `5e45600e03e9c1a4` |

- No sealed file was touched, and no ledger, docket or record file.
- The test module's −1 line is its import line. `from packages.spine.proof.verify import verify_export` became `from packages.spine.proof.verify import (_canonical, verify_export)`.
- `ARCHITECTURE_MAP.md` did not change: archmap reports it byte-equal to regeneration.

## 1 · test_walk_join's container

**The diff.** `JoinSeam.tearDownClass` now calls `db_util.stop_db()` right after `cls.conn.close()`. This is the form `test_assignment`, `test_confession`, `test_console` and `test_console_approve` use (`conn.close()` then `db_util.stop_db()`). `stop_db` is `docker rm -f -v` on the worker's container (`db_util.py:81-82`).

- I checked that no other module relies on this container. None imports `test_walk_join`. Every module that uses `db_util` calls `start_db()`, whose first act is `docker rm -f -v`. So nothing loses a database it depended on.

**Measured:** the module run alone with `SPINE_TEST_WORKER=4595`, then `docker ps -a --format '{{.Names}}' | grep -c 4595`.

| when | run | count | name left behind |
|---|---|---|---|
| before (the base, unchanged) | exit=0, `Ran 1 test in 15.906s`, `OK` | **1** | `spine-intake-test-pg-4595` (`Up 18 seconds`) |
| after (the one-line change) | exit=0, `Ran 1 test in 16.827s`, `OK` | **0** | — |
| after, at the final tree | exit=0, `Ran 1 test in 16.516s`, `OK` | **0** | — |

- Between the before-run and the after-run I removed my own container: `docker rm -f -v spine-intake-test-pg-4595` returned `rm-exit=0`, and the count was then 0.

## 2 · The head check's words

**What the check compares, in both verifiers.** Events are sorted by seq. The check takes the bundle's **last** event and compares its `seq` and its `row_hash` with the pinned `SEQ:ROWHASH_HEX`. The refusal was, and still is: refused if `seq != pinned seq` or `row_hash != pinned row_hash`.

**What was said before (both verifiers, every miss).** The CLI printed `RED [truncation]: ` and the in-tree `detail` printed the same sentence without it:

`the chain head is seq {S}, not the pinned head seq {P} — a trailing card may have been deleted after export`

**What is said now, per case.** These are verbatim from the witness's expectations. The green run asserts the CLI prints them and the in-tree verifier returns them. The seq values are the test bundle's: head seq 3.

| case | fields compared (which missed) | before (CLI, verbatim from the red run on the base) | after (CLI; the in-tree `detail` is the text after `RED [truncation]: `) |
|---|---|---|---|
| a rewritten head: pin `3:<other row_hash>` | seq equal, **row_hash** differs | `RED [truncation]: the chain head is seq 3, not the pinned head seq 3 — a trailing card may have been deleted after export` | `RED [truncation]: the chain head is seq 3, the pinned seq, but its row_hash is not the pinned row_hash — the chain at seq 3 is not the pinned chain (a rewritten head)` |
| a dropped tail: pin `4:<row_hash>` | **seq** below the pin | `RED [truncation]: the chain head is seq 3, not the pinned head seq 4 — a trailing card may have been deleted after export` | `RED [truncation]: the chain head is seq 3, short of the pinned head seq 4 — the events after seq 3 are missing (a dropped tail)` |
| a chain past the pin: pin `2:<row_hash>` | **seq** above the pin | `RED [truncation]: the chain head is seq 3, not the pinned head seq 2 — a trailing card may have been deleted after export` | `RED [truncation]: the chain head is seq 3, past the pinned head seq 2 — the bundle runs beyond the pinned head` |
| a seq that is not an integer: every event's seq is the string `"000003"`, and the canonical bytes and chain are re-derived over it so layers 1 and 2 pass; pin `3:<true row_hash>` | **seq** not an integer (never ordered) | `RED [truncation]: the chain head is seq 000003, not the pinned head seq 3 — a trailing card may have been deleted after export` | `RED [truncation]: the chain head is seq '000003', not the pinned head seq 3 (not an integer)` |

- **What is refused is unchanged.** The new condition is `(seq == pin and row_hash != pin's)` or `seq != pin`, which is the old condition split in two. The `[truncation]` class and `failed_layer == "truncation"` are unchanged. Exit codes are unchanged: all four cases exit 1 at the base and at HEAD, and the base run shows that too.
- **The two cases the brief named are the first two.** The check can also see two more. A chain that runs **past** the pin is refused. With only two branches, it would have been said as either "short of" or "rewritten", both false. A bundle whose seq is **not an integer** also reaches this check with its canonical and chain layers intact. An unguarded `<` raised `TypeError` there, where the base printed one RED line (see slips). I worded both, and the witness covers both.
- **The route's (in-tree) verifier.** `packages/spine/proof/verify.py:341-347` at the base carried the same sentence, byte for byte apart from the `RED [truncation]: ` prefix. So it carried the same falsehood, and I changed it to the same words. The in-tree verifier is the one the console route's docstring names (`api/console_api.py:1433-1434`) and the one `worker.py:1401` calls. The worker calls it without `expected_head` (the call reads `verify_export(read_export(path), trusted_ca_pem=trusted_ca_pem)`), so the worker never reaches this check.
- **Ceiling, marked in both files with `ponytail:`.** Past the pin, only the last event is compared. The words cannot say whether this bundle's row at the pinned seq is the pinned one. The upgrade is to look that row up by seq when a stranger needs the difference.

**Red first, then green.** All runs used `SPINE_TEST_WORKER=4595`, with the witness `test_third_party_verifier.TheStandaloneVerifier.test_a_MISSED_head_is_SAID_as_what_was_COMPARED_in_both_verifiers`:

| step | tree | result |
|---|---|---|
| red, first draft (3 cases) | base verifiers | exit=1, `Ran 1 test in 15.989s`, `FAILED (failures=3)`. The CLI assertion failed in each subtest (lines above). |
| red, in-tree half | CLI changed, in-tree at base | exit=1, `Ran 1 test in 16.585s`, `FAILED (failures=3)`. Each failure was `Tuples differ` on element 2, the in-tree `detail`. So the CLI half passed and the in-tree half bit. |
| red, the final test (4 cases) | both verifiers restored to the base (`git show HEAD:<path>`), then restored to the new bytes (`cmp` equal) | exit=1, `Ran 1 test in 16.836s`, `FAILED (failures=4)`. The failing subtests were `[a rewritten head]`, `[a dropped tail]`, `[a chain past the pin]` and `[a seq that is not an integer]`. |
| σ: the integer guard removed from the CLI (`if type(seq) is not int else` → `if False else`, one hunk) | new tree plus σ | exit=1, `Ran 1 test in 16.480s`, `FAILED (failures=1)`. Only `[a seq that is not an integer]` failed: `AssertionError: Tuples differ: (1, []) != (1, ["RED [truncation]: …"])`, and the CLI's stderr ends `TypeError: '<' not supported between instances of 'str' and 'int'`. I restored σ (`cmp` equal to the saved new bytes). |
| green | final tree | exit=0, `Ran 1 test in 16.643s`, `OK` |

## 3 · The module runs

- **`test_walk_join`, alone, at the final tree:** `SPINE_TEST_WORKER=4595 python3 -m unittest packages.spine.tests.test_walk_join` gave exit=0, `Ran 1 test in 16.516s`, `OK`. The container count afterwards was `0`.
- **One process:** `SPINE_TEST_WORKER=4595 python3 -m unittest packages.spine.tests.test_third_party_verifier packages.spine.tests.test_proof_verify packages.spine.tests.test_journey_5_verifier_establishes` gave exit=0, `Ran 37 tests in 67.562s`, `OK`.
  - The loader counts 22 + 14 + 1 = 37 (`loadTestsFromName(...).countTestCases()`).
  - `test_third_party_verifier` has 22 `def test_` at HEAD and 21 at the base (`grep -c '^    def test_'`). The one added is the witness.
  - `test_proof_verify` drives the in-tree truncation refusal. `test_journey_5_verifier_establishes` drives the CLI's truncation words on a real rewritten tail event. It asserts `startswith("RED [truncation]: ")`, which the new words keep.
- **Not run:** `test_suite_integrity` and `test_tenancy_guard`. No SQL was added or edited, and the brief did not name either. The added test is collected: the loader count went from 21 to 22, and `Ran 37` includes it.

## 4 · archmap and check_landing

- `python3 tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap-exit=0`.
- `python3 evals/check_landing.py --base 23cf69b7aca77b11f783708acc23478ac482644e --head HEAD` returned `check-exit=0`. I read that exit status, and only then ran `git push` as its own command (`push-exit=0`). Its output, verbatim:
  ```
  check_landing: base 23cf69b7aca7  head HEAD  1 commit(s)  4 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
    · fix_plan.md untouched
    · session/HANDOFF_LOG.md untouched
  • trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
    · b9c6381 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 23c
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 113 added line(s) in 4 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```
- `git status --porcelain | wc -l` returned `0`.

## 5 · R-S8.truncation: a proposed delta, not a replacement

- The row (`exchange/CAPABILITY_LEDGER.md:295`) says: "A pinned head that is not reached is refused as truncation, in both verifiers." That still holds; both verifiers refuse exactly as before.
- **Proposed witness append:** `; tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_MISSED_head_is_SAID_as_what_was_COMPARED_in_both_verifiers`. This test asserts both verifiers in each case: the CLI in its own process, and the in-tree `verify_export` over the same file.
- **Proposed sentence, if the row should carry the words:** "A pinned head that is not reached is refused as truncation, in both verifiers, in the same words, which name the field that missed: a dropped tail (seq short of the pin), a chain past the pin, a rewritten head (the pinned seq, another row_hash), or a seq that is not an integer."
- The row's OpenSSL hedge applies to the new witness unchanged, because it drives the CLI through OpenSSL.

## What the brief asked that I did not do, or did differently, and why

- **Two cases asked, four worded.** The reasons are in §2: with the two named branches alone, a chain past the pin would have been said falsely, and the unguarded ordering crashed on a non-integer seq.
- **The class label stays `[truncation]` for a rewritten head, and so does `failed_layer`.** The brief said no change to what is refused. That label is also what the tests, the ledger row and the worker's hold record key on. Renaming it is a separate decision for the orchestrator.
- **Announcing sentences left as they were.** They describe the refusal, which did not change. But "does not reach it" does not quite describe a chain that runs past the pin, which is also refused. The sentences:
  - the CLI header's layer 6 and `verifier/README.md` item 6: "the tool refuses any bundle that does not reach it";
  - `VerifyResult`'s docstring: "`truncation` (the pinned head not reached)".

  None of them quotes the old verdict words. `grep` for "trailing card may" finds no hit in `verifier/*.md`.
- **Other modules that leave a container.** At HEAD, 44 test modules have a different number of `db_util.start_db()` and `db_util.stop_db()` occurrences. The command was: for each file matching `grep -l 'db_util.start_db()'`, compare `grep -c` of each; the list is saved in my scratch as `unequal-head.txt`. At the base the list also held `test_walk_join`.
  - A mismatch in text is not proof of a leak: a class may inherit teardown or use another cleanup. I measured only `test_walk_join`.
  - `evals/statespec_shards.py::sweep` removes the shard runner's own workers' containers after a run (its docstring: "35 classes never stop the container they started"). The brief scoped this unit to `test_walk_join`, so I changed nothing else.

## Could not verify

- I did not establish whether `test_third_party_verifier` run alone leaves its container. I read that its `tearDownClass` has no `stop_db`, but I did not count containers between its solo runs. After the one-process run, whose last module was journey 5, the count was 0.
- CI's interpreter (3.12) and CI's OpenSSL did not run this. Every run here was local `Python 3.14.3`. Local green is a necessary witness, not a sufficient one (§3.13).
- The shard co-residence of the added `stop_db` was not run: one shard's modules share one process and one container name. By reading it is safe, because every DB module's `setUpClass` starts with `start_db()`, whose first act is `docker rm -f -v`.

## Slips, disclosed

1. **My first reword added an ordering comparison (`seq < pin`) with no type guard.** A hostile bundle whose every seq is a string passes layers 1 and 2. At the base it got one RED line; under that draft the CLI would have exited on a `TypeError` traceback, which changes what the CLI returns. I caught this in my own review before committing. The cure is the `type(seq) is not int` branch. Its witness is the fourth subtest, and σ above shows that subtest bites.
2. **My first commit-message draft put hyphens where the quoted words have em-dashes, inside quotation marks.** I restored the em-dashes before committing.
3. **One read command printed `(eval):1: ===== not found`.** zsh read `======` as an `=cmd` expansion. It was a separator in a read-only `sed` chain; nothing was written.
4. **The first red run was on a three-case draft of the test.** The final four-case test was re-run red against the restored base verifiers (§2), so the red evidence covers the test as committed.

## Container

- `docker ps -a --format '{{.Names}}' | grep -c 4595` returned `0` at the end. After the final one-process run and the final `test_walk_join` run, nothing of mine was left to remove.
- I touched no other worker's container.

## Cost

- **Tokens:** about 190,000, by the harness's remaining-token counter (15,000,000 at start; 14,811,316 before this report was written). This is not a billing measurement.
- **Tool uses:** 82, counted by hand from my transcript (80 before this report, plus this Write and the hand-back).
- **Wall time:** 2026-09-26T00:01:37Z to about 00:17Z, about 16 minutes, from `date -u` at the start and at 00:15:30Z.
- **Test compute:** 9 test-process runs, one at a time, container `spine-intake-test-pg-4595`:
  - 3 runs of `test_walk_join` (before; after, at the one-line tree; final);
  - 4 runs of the single witness (red ×3, σ ×1) plus 1 green;
  - 1 run of the three modules together.

---

## Appended 2026-09-26 06:11 IST (00:41Z): a second commit for door 4607's A2, A3 and A5

The coordinator asked for this commit. Door 4607 was SAFE on `b9c6381a` with no blocking finding. I read its A2, A3 and A5 in `doors/walkjoin-truncation-DOOR-4607.md` (lines 174–189).

- **Tip before this commit:** `b9c6381a2bf04e3bf4c46e67990fe56b18e37d44`, still the remote branch head at the start (00:36Z).
- **Pushed:** `b66c96e7ddf11fd00faf23a9b84f0250f041642a`, fast-forward (`b9c6381a..b66c96e7`). `ls-remote` returns that sha.
- **Base unchanged:** `23cf69b7`. `origin/main` is still `df55890c`, and `git merge-tree --write-tree origin/main HEAD` exits 0.
- **Revert of this commit alone:** `git revert --no-edit b66c96e7ddf11fd00faf23a9b84f0250f041642a`. For the whole unit, revert `b66c96e7` then `b9c6381a`.

### Files, this commit (`git diff --numstat b9c6381a HEAD`) and the unit at HEAD (`git diff --numstat 23cf69b7 HEAD`)

| path | this commit +/− | unit +/− | lines | sha256 (16 hex) at HEAD |
|---|---|---|---|---|
| `packages/spine/proof/verify.py` | +6 / −5 | +20 / −6 | 455 | `8e9bcd765505be5e` |
| `packages/spine/tests/test_third_party_verifier.py` | +17 / −6 | +84 / −1 | 888 | `7b6dae9a8dbbaf8f` |
| `packages/spine/tests/test_walk_join.py` | — | +1 / −0 | 364 | `6f29cebe57893a98` (unchanged) |
| `verifier/verify_libration_export.py` | +3 / −2 | +21 / −6 | 554 | `3f2ad9eb5fdb7f31` |

### A2: the same-seq words say what the row_hash measures, in both verifiers

- **Before (`b9c6381a`), CLI:** `RED [truncation]: the chain head is seq 3, the pinned seq, but its row_hash is not the pinned row_hash — the chain at seq 3 is not the pinned chain (a rewritten head)`
- **After, CLI:** `RED [truncation]: the chain head is seq 3, the pinned seq, but its row_hash is not the pinned row_hash — the head, or an earlier event with the chain re-derived after it, was rewritten`
- **In-tree `detail`:** the same text without `RED [truncation]: `.
- **Why this is what the check measures.** The row_hash at the pinned seq differs. That row_hash carries every row before it, so a rewrite of the head, or of any earlier event with the chain re-derived, gives the same result.
- **"(a dropped tail)" and the other cases are unchanged.**
- **The witness still pins this case by row_hash alone.** I did not add door 4607's earlier-event probe as a case. The words now cover it, and the check sees both the same way.
- The witness's docstring now says "a rewrite at or before the head … (journey 5's ④b rewrites the head itself; door 4607's A2 an earlier event, the chain re-derived)".

### A3: the in-tree pin guard

- **The one guard.** In `packages/spine/proof/verify.py`, the words' fallback condition `type(seq) is not int` became `type(seq) is not int or type(pin) is not int`. The fallback now prints the pin as `{pin!r}`.
- **The result.** A pin such as `{"seq": "3", …}` is refused again as `failed_layer == "truncation"`, the class main gave. It is said as `the chain head is seq 3, not the pinned head seq '3' (not an integer)`.
- **CLI parity.** For an integer pin, `{pin!r}` prints exactly as `{pin}`. The CLI casts its pin with `int()`, so a non-integer pin never reaches it, and the CLI is unchanged here. The fourth subtest (a string seq in the bundle) still asserts that both verifiers say the same words.
- **The one assertion,** after the subtest loop in the witness: `verify_export(read_export(self.bundle), trusted_ca_pem=ca, expected_head={"seq": str(seq), "row_hash": …})` must equal `(False, "truncation", "the chain head is seq 3, not the pinned head seq '3' (not an integer)")`.
- **What is refused is unchanged.** The refusal is still `(seq == pin and row_hash != pin's)` or `seq != pin`; only the choice of words moved.

### A5: test_third_party_verifier's container

- **The diff.** `TheStandaloneVerifier.tearDownClass` calls `db_util.stop_db()` right after `cls.conn.close()`, the same form as `test_walk_join`'s.
- **Nothing inherits that teardown.** `git grep` shows the journeys import only `VERIFIER` or the module as `tpv`. Journey 5 borrows `TheStandaloneVerifier._ess_openssl` as a plain function, and `test_capability_ledger` names the class in a string.

**Measured:** the module run alone with `SPINE_TEST_WORKER=4595`, then `docker ps -a --format '{{.Names}}' | grep -c 4595`.

| when | run | count | name left behind |
|---|---|---|---|
| before (at `b9c6381a`) | exit=0, `Ran 22 tests in 28.377s`, `OK` | **1** | `spine-intake-test-pg-4595` (`Up 28 seconds`) |
| after | exit=0, `Ran 22 tests in 27.252s`, `OK` | **0** | — |

- Between those two runs I removed my own container (`rm-exit=0`, count 0).
- This settles my first "could not verify" above. Door 4607's A5 had measured the same thing.

### Red first, then green

| step | tree | result |
|---|---|---|
| red | the edited witness on `b9c6381a`'s verifiers | exit=1, `Ran 1 test in 18.140s`, `FAILED (failures=1, errors=1)`. The ERROR is the A3 assertion: `packages/spine/proof/verify.py`, line 358 raised `TypeError: '<' not supported between instances of 'int' and 'str'`. The FAIL is subtest `[a rewritten head]`: `- … the chain at seq 3 is not the pinned chain (a rewritten head)` against `+ … the head, or an earlier event with the chain re-derived after it, was rewritten`. |
| green | this commit | exit=0, `Ran 1 test in 16.828s`, `OK` |

### The runs

- **The four modules in one process:** `SPINE_TEST_WORKER=4595 python3 -m unittest packages.spine.tests.test_walk_join packages.spine.tests.test_third_party_verifier packages.spine.tests.test_proof_verify packages.spine.tests.test_journey_5_verifier_establishes` gave exit=0, `Ran 38 tests in 83.170s`, `OK`. The container count afterwards was `0`.
- **The added assertion is inside the existing witness,** so the test count is unchanged (1 + 22 + 14 + 1 = 38).
- **Lines over 79 characters** (Python `len`, by line): the base and HEAD have the same number in both verifier files, 10 in the CLI and 2 in-tree.

### archmap and check_landing

- `python3 tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap-exit=0`.
- `python3 evals/check_landing.py --base 23cf69b7aca77b11f783708acc23478ac482644e --head HEAD` returned `check-exit=0`. I read that exit status, and only then ran `git push` as its own command (`push-exit=0`). The output, verbatim:
  ```
  check_landing: base 23cf69b7aca7  head HEAD  2 commit(s)  4 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
    · fix_plan.md untouched
    · session/HANDOFF_LOG.md untouched
  • trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
    · b66c96e declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 23c
    · b9c6381 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 23c
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 126 added line(s) in 4 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```
- `git status --porcelain | wc -l` returned `0`.
- The trailers are as before. The subject is `fix: door 4607's A2, A3, A5 — the same-seq words say what the row_hash measures; the in-tree pin guard; test_third_party_verifier stops its container`.

### R-S8.truncation proposal, updated (still a delta)

In §5's proposed sentence, "a rewritten head (the pinned seq, another row_hash)" becomes "a rewrite at or before the pinned seq (the pinned seq, another row_hash)". The proposed witness append is unchanged.

### Not done in this commit, and why

- **Door 4607's A4** (a newline in a hostile seq, in the `RED [canonical]`, `[chain]` and `[coverage]` lines), **A6** (the "not reached" sentences), **A7** (door 4551's A12, not cited) and **A8** (the public mirror's drift) were not asked for, and I left them alone.
- On A4: the door measured that this unit's `{seq!r}` keeps the head verdict to one line. No test pins that.

### Slips

None new. I read every figure above from its own command's output in this session.

### Container

`docker ps -a --format '{{.Names}}' | grep -c 4595` returned `0` at 00:41:12Z. Nothing was left to remove.

### Cost of this round

- **Tokens:** about 18,000, by the harness's remaining-token counter (14,797,238 at the first command of this round; about 14,779,000 before this append). This is not a billing measurement.
- **Tool uses:** 23 in this round, counted by hand, including this append and the hand-back.
- **Wall time:** 00:36:22Z to about 00:42Z, about 6 minutes, by `date -u`.
- **Test compute:** 5 test-process runs, one at a time, container `spine-intake-test-pg-4595`:
  - `test_third_party_verifier` alone twice (before and after);
  - the witness twice (red and green);
  - the four modules once.
