# DOOR 4460: N1b, the local TSA seam polish (door 4454 A1–A5)

- **Reviewed tip:** `claude/n1b-signer-polish-4458` @ `b1df72fa1823dff433c1d45b469ab408f199da20`, one commit over `34e859fe` (N1).
  - In `/Users/deepankerseth/Work/.libration-platform-worktrees/n1b-4458`, HEAD was the same at the start and the end, and `git status --porcelain` was empty both times.
  - The ignored set was byte-identical before and after.
  - `find <worktree> -newer MARKER` returned **0** files, so I wrote nothing there.
- **Checker:** worker 4460, Claude Opus 5.5. I built none of this and spawned no agents. Ruling 89 applies: only a BEHAVIOUR or SECURITY finding blocks.
- **Scope:** `git diff --numstat 34e859fe b1df72fa` gives exactly the maker's counts:

  | File | Change |
  |---|---|
  | `worker.py` | `36 18` |
  | `store/anchor.py` | `4 0` |
  | `tests/test_worker_seams.py` | `49 7` |
  | `tests/test_living_loop.py` | `4 1` |

- **Evidence:** everything is in `…/scratchpad/doors/n1b-4460-evidence/`.
  - Baseline runs `T_*.txt` and `B0_seams_verbose.txt`.
  - Sabotages `S1`–`S5` and controls `C3_root`, `C5_bad_ambient`.
  - Process and expiry checks: `proc_check.py` → `proc_check.out`.
  - Database-backed checks: `db_check.py` → `db_check.out`.
  - Cherry-pick runs `CP_*`.
- **Where each thing ran:**
  - Baseline tests ran in the maker's worktree with `PYTHONDONTWRITEBYTECODE=1`.
  - Sabotages and process runs used a scratch worktree I created detached at the same tip. Its four blobs were identical to the maker's: `418e9386…`, `5145636c…`, `4ee92576…`, `da643a1b…`.
  - The landing check used a second scratch worktree of `origin/main`.
  - Both scratch worktrees are removed.

---

## 1. Behaviour

**The trial sign is sound** (`worker.py:1633-1645`).

- **Fixed digest:** `hashlib.sha256(b"boot").digest()` (`:1634`).
- **One signature:** a single `sign(make_query(digest))` call.
- **Verified against the directory's own CA:** `verify_token(token, digest, os.path.join(tsa_dir, "ca.crt"))` (`:1636-1637`). `verify_token` needs rc 0 and `Verification: OK` (`anchor.py:79-93`), and it checks the message imprint against the digest.
- **`ca_path` matches the fixture's layout.** `_generate_local_tsa` writes `-out ca.crt` with `cwd=d`, which is `<d>/ca.crt` (`test_proof_export.py:48-53`). `tsa.cnf` names `certs=./ca.crt` (`:62-63`).
- **The trial token is never kept.** It is not stored, printed or returned. The query and token only pass through `TemporaryDirectory` files and local `openssl ts -query/-reply/-verify`.

**Every failure path exits non-zero before any `_connect` and before `run_forever`.**

- `main()`'s order is:
  1. `_install_signal_handlers()` `:1751`
  2. env reads `:1752-1753`
  3. **`assemble_signer()` `:1760`**
  4. first `_connect` `:1776`
  5. second `_connect` `:1791`
  6. `run_forever` `:1796`
- The tripwire test is green at the tip and red under S4 (§3).
- I also ran the real entry point, `python3 -m packages.spine.worker --once`, as a subprocess (`proc_check.out`). The DSN was a unix socket that does not exist (`host=/nonexistent-4460`), so any connect attempt would show as a psycopg error, and no network was used.

| Case | Verbatim result |
|---|---|
| P1 empty dir | `rc=1 psycopg_touched=False` · `worker: SPINE_LOCAL_TSA_DIR names '<root>/empty', which holds no tsa.cnf — a worker told to anchor refuses to run unanchored` |
| P2 no `tsa.key` | `rc=1 psycopg_touched=False` · `… names '<root>/keyless', whose trial sign failed (CalledProcessError) — a worker told to anchor refuses to run on a broken authority` |
| P3 foreign `ca.crt` | `rc=1 psycopg_touched=False` · `… '<root>/foreign', whose trial sign failed (its ca.crt refused the token) — …` |
| P4 no `openssl` on PATH | `rc=1 psycopg_touched=False` · `… '<root>/good', whose trial sign failed (FileNotFoundError) — …` |
| P5 good (control) | `rc=1 psycopg_touched=True`. The good authority passes, and the socket is the next thing touched. |
| P6 good, **relative** spelling from a 12-deep cwd | `rc=1 psycopg_touched=True`. The trial sign passed, then the socket was touched. |

**The unconfigured path is unchanged.**

- `(None, reason)` is at `:1624-1627`, and its literal is byte-identical to N1's `:1622-1624`.
- P7 ran the real entry point against worker 4460's database with the variable unset (`db_check.out`). Result: `rc=0 'anchoring unconfigured' count stdout=1 stderr=0`, then `chain={'sealed': 1, 'quarantined': 0, 'anchored': 0, 'anchoring': 'unconfigured'} errors={}` and `checkpoints after P7: 0`.
- P8 (set to a good authority) gave `chain={… 'anchored': 1, 'anchoring': 'on'} errors={}`, and the new checkpoint `verifies vs good/ca.crt: [True]`.

**Every pinned literal is byte-identical.** Only line numbers moved:

| Literal | N1 | N1b |
|---|---|---|
| `anchoring unconfigured — {sign_reason}` | `:1777` | `:1762` |
| `wires unconfigured — sms (no provider), ` / `email (no provider)` (pinned at `test_living_loop.py:1653`) | `:1764-1765` | `:1789-1790` |
| The `tsa.cnf` refusal | `:1628-1629` | `:1631-1632` |

- The one visible change is the boot-line **order**. P7's lines are `['worker: anchoring unconfigured', 'worker: calendar unconfigured', 'worker: wires unconfigured']`.
- Nothing pins that order. Tests use `assertIn` only, and grepping `scripts infra crucible tools verifier Dockerfile REHEARSAL.md` (with `ANSWERS*` excluded) for these literals and `SPINE_LOCAL_TSA_DIR` returned nothing (rc=1).

**Dropping the seam's `abspath` leaves no caller on a relative path.**

- The cure now sits at the root, `anchor.py:106`, so every caller is covered:
  - The only product caller is `worker.py:1633`.
  - Eight test modules pass `tempfile.mkdtemp` absolute paths: `test_proof_merkle:116`, `test_console_ledger:156`, `test_proof_export:101`, `test_proof_verify:101`, `test_full_loop_rehearsal:439`, `test_walk_join:162`, `test_third_party_verifier:78`, and `test_worker_seams` via `_local_tsa`.
  - `REHEARSAL.md:616` passes the absolute `/tmp/rehearsal-tsa`.
- `assemble_signer`'s own `isfile` check and its `ca.crt` path resolve against the same cwd at the same moment. P6 proves a relative spelling works through the real entry point.

**No `SystemExit` message carries openssl's output or key material.**

- There are two f-strings (`:1631`, `:1643`). They interpolate only `{tsa_dir!r}` and `({failure})`. `failure` is either `"its ca.crt refused the token"` or `type(exc).__name__`, never `str(exc)`.
- The `raise` sits after the `try/except` (`:1641-1645`), not inside it, so no openssl exception is chained. `S3_deep.txt` and `S5.txt` contain 0 `During handling` lines.
- All evidence logs contain 0 `PRIVATE KEY` or `-----BEGIN` hits.

## 2. Security

No security issue found.

- **No network.**
  - The diff's added lines mention `proof/TSA_CHARTER.md` once, in a docstring. There is no `stamp`, `urllib`, socket or URL.
  - I imported the worker and drove a trial sign, then read `sys.modules`: `packages.spine.proof.tsa not loaded`, `urllib.request not loaded`.
  - `http.client` is loaded, but through `understand.client`, which main's worker already imports. It predates N1b and does not send anything on this path.
  - The tripwire DSN `postgresql://fictional.invalid/none` is never dialled, because `_connect` is patched.
- **The trial query stays in the process.** It goes only to local `openssl ts` in a temporary directory.
- **Only the directory and a class name are printed.** P1–P4, E3 and every sabotage log confirm this.
- **The unit's temporary directories are removed.**
  - `_local_tsa` uses `mkdtemp` with `addClassCleanup(rmtree)` (`test_worker_seams.py:44-48`). The broken, empty and tripwire directories use `addCleanup(rmtree)` (`:86-87`, `:98-99`, `:116-117`).
  - After 21 module runs, including the red sabotage runs, 0 `libration-seams-*` directories and 0 of my own `libration-door4460-*` directories remain.
  - The 13 `libration-shards-*` directories created at 11:37:59–11:38:02 come from `test_gate_shards.py:173`, which another session ran. I did not run it, and they are not this unit's.
- **Fixtures carry no person data.** Grepping the added lines for `@x|555|+1|.edu|.com|.org` found nothing. The only tenant is `'Worker Seams College'`, with `synthetic=true`.
- **SQL.** The diff adds no SQL statement. The five existing statements in `test_worker_seams.py:137-151,194-195` each carry their tenant through `%s`, as door 4454 found.

## 3. Tests (`SPINE_TEST_WORKER=4460`, `spine-intake-test-pg-4460`, port 9961, `SPINE_LOCAL_TSA_DIR` unset)

**Baseline.** Run from the maker's worktree root, one module per process, in the mandated order:

| Module | Verbatim |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 16.438s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 23.893s` / `OK` |
| `test_worker_seams` | `Ran 6 tests in 16.284s` / `OK` |
| `test_proof_export` | `Ran 1 test in 15.735s` / `OK` |
| `test_proof_merkle` | `Ran 2 tests in 15.914s` / `OK` |
| `test_console_ledger` | `Ran 9 tests in 16.773s` / `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 17.057s` / `OK` |
| `test_send_worker` | `Ran 17 tests in 16.212s` / `OK` |
| `test_living_loop` (last) | `Ran 18 tests in 25.337s` / `OK` |

**Sabotages.** Run in the scratch worktree. After each one I ran `git checkout -- <path>`, and `porcelain lines: 0` followed every restore.

| # | Sabotage | Verbatim |
|---|---|---|
| S1 | Trial sign removed (`return sign, None` straight after `local_tsa_signer`) | `Ran 6 tests in 15.925s` / `FAILED (failures=1)`. `test_a_NAMED_authority_that_CANNOT_SIGN_REFUSES_the_boot ... FAIL`, `AssertionError: SystemExit not raised : …/keyless` |
| S2 | Verification dropped (sign kept, `ok = True`) | `Ran 6 tests in 16.074s` / `FAILED (failures=1)`. The same test fails on `…/foreign` |
| S3 | `abspath` removed from `anchor.py`, cwd **21 levels deep** (`PYTHONPATH` = scratch worktree) | `Ran 6 tests in 15.948s` / `FAILED (errors=1)`. `test_a_LOCAL_TSA_signs_a_token_its_own_CA_verifies ... ERROR`, `SystemExit: worker: SPINE_LOCAL_TSA_DIR names 'libration-seams-tsa-hdziygqm', whose trial sign failed (CalledProcessError) — …` |
| S3′ | Same sabotage, cwd `/` | `Ran 5 tests in 0.395s` / `FAILED (errors=1)`, same test. Control after restore, from `/`: `Ran 5 tests in 0.375s` / `OK` |
| S4 | `assemble_signer()` moved back below the understanding connection | `Ran 6 tests in 16.541s` / `FAILED (failures=1)`. `test_a_BROKEN_authority_refuses_BEFORE_any_connection ... FAIL`, `AssertionError: main() connected before the broken authority refused the boot` |
| C5 | Control: tip bytes, ambient `SPINE_LOCAL_TSA_DIR=/nonexistent-4460-tsa` | `test_living_loop`: `Ran 18 tests in 25.244s` / `OK` |
| S5 | The living-loop pop removed, same bad ambient value | `Ran 18 tests in 24.747s` / `FAILED (errors=1)`. `ERROR: test_the_PROCESS_ENTRY_runs_a_beat_and_says_what_is_UNCONFIGURED`, `SystemExit: … names '/nonexistent-4460-tsa', which holds no tsa.cnf — …` |

- **Door 4454's A2 is closed.** The abspath witness now goes red from both extremes, because test (b) changes into the TSA's parent itself. The boot trial sign also catches the doubled path.

**Container.**

- `docker ps -a --filter name=spine-intake-test-pg-4460` printed nothing, and `docker ps -a | grep -c 4460` gave `0`.
- The last module's teardown had already removed it: `db_util.stop_db` runs `docker rm -f -v` (`db_util.py:81-82`, `_RM` at `:51`). No `docker rm` was needed from me, and nothing was refused.

## 4. What the maker flagged

**(a) The beat stores tokens it never verifies. Confirmed, and advisory.**

The setup: a good boot, then a change made after the trial sign has passed, then one real `worker.beat` over the 4460 database (`db_check.out`).

| Scenario | Beat report (verbatim) | The stored token |
|---|---|---|
| A1: another authority's `tsa.crt`+`tsa.key` copied in after boot | `chain={'sealed': 1, 'quarantined': 0, 'anchored': 1, 'anchoring': 'on'} errors={}` | Against the CA the boot proved: `[False]` |
| A2: only `ca.crt` swapped after boot | The same shape, `on`, `errors={}` | Against the directory's current `ca.crt`: `[False]`. Against the original CA: `[True]`. The token is valid, just under the old CA. |
| A3: the signer's certificates expired mid-run (the closure a pre-expiry boot holds) | The same shape, `on`, `errors={}` | Now: `[False]`. With `-attime` inside the validity window: `[True]` |

- So yes: `_seal` (`worker.py:1112-1124`) can report `anchoring: on` with `anchored: 1` and no error while the token it just stored does not verify. The checkpoint is INSERT-only, and the card's events now carry leaves. `_unanchored_cards` (`:1091-1109`) will therefore not pick that card again until a new event arrives.
- **The smallest cure is a check between `sign()` and the INSERT.** A check in `_seal`, which the `ponytail:` at `:1646-1648` names, can only detect: it runs after `checkpoint_card` has committed the immutable row. Two smallest shapes:
  1. `assemble_signer` returns a wrapper `sign` that verifies each response before returning it. The wrapper sees the query, not the digest, so it would use `openssl ts -verify -queryfile q.tsq -in r.tsr -CAfile <dir>/ca.crt`, which also checks the nonce. `beat`, `_seal` and `checkpoint_card` stay untouched (about 10 lines).
  2. `checkpoint_card` calls `verify_token(token, digest, ca)` right after `anchor.py:163`, before the transaction at `:164`. This needs the CA path threaded through `_seal`, `beat`, `run_forever` and `main`.

  Either way a refused token becomes `errors["chain"]`, nothing is stored, and the card is retried.
- **Not owed before N4.** N4 is the story test (`evidence/maps/acceptance-2026-09-24.md:87`; skeleton map D-7 witness ≈`:955-962`). It mints a fresh authority, runs for seconds, and ends in the standalone verifier as a subprocess over the route export. That end-to-end leg is a stronger witness than a check at beat time, and nothing on its path swaps or ages the authority.
- **It is owed before either of these:**
  1. A standing worker is left on a local authority past the authority's certificate lifetime (see (b)).
  2. Any non-fictional authority is used.
- **Why this is advisory under the brief's test.**
  - The current bytes seal a non-verifying token with `anchoring: on` only in two cases:
    1. Someone changes the authority's files after boot (A1/A2). That is not the normal path.
    2. A **standing** worker outlives a 1-day authority (A3).
  - No path in the repo does the second today:
    - `SPINE_LOCAL_TSA_DIR` is set only by tests, which use fresh authorities and run for seconds.
    - `REHEARSAL.md` calls `checkpoint_card` directly and does not run the worker.
    - No script or doc runs `main()` with the variable set.
  - When it does happen, the failure is loud where proof is judged. `verify_export` fails the `timestamp` layer (`proof/verify.py:137-139`, `:234`), and a restart refuses at the trial sign (E3).
  - The unit narrows this gap and does not widen it: it was pre-existing in `_seal`, and the unit's `ponytail:` names it.

**(b) One-day certificates: a test convenience, and a hazard for a sitting that crosses 24 hours. Advisory.**

The measurements (`proc_check.out`):

| Label | Measurement | Result (verbatim) |
|---|---|---|
| E1 | A fresh token, verified now | `rc=0 verification_ok=True` |
| E1 | The same token at +23h | `rc=0 verification_ok=True` |
| E1 | The same token at +25h | `rc=1 verification_ok=False says_expired=True` |
| E2 | Signing with an **expired** signer certificate | `token produced, 2311 bytes`. openssl signs anyway. |
| E2 | `verify_token(expired-signer token, now)` | `False` |
| E3 | `assemble_signer(expired)` | `SystemExit: … whose trial sign failed (its ca.crt refused the token) — …` |

What that means:

- Both verifiers check at wall-clock time and pass no `-attime`: `proof/verify.py:137-139` and `verifier/verify_libration_export.py:133-134`.
- So a worker running past hour 24 gets the following. It does **not** get a refused token at the next beat.
  - The beat keeps storing post-expiry tokens with `anchoring: on`, `errors={}` (A3).
  - Every token already stored under that CA also stops verifying (E1).
  - Only a restart refuses (E3).
- In the six test helpers (`test_proof_export:53,59`, `test_proof_merkle:67,74`, `test_proof_verify:53,59`, `test_full_loop_rehearsal:254,261`, `test_walk_join:95,101`), `-days 1` is a harmless convenience. They mint per run and verify within seconds.
- In `REHEARSAL.md:593,599` the same flag is a hazard for any sitting, export verification or standing worker that crosses 24 hours: the whole record's anchors fail `verify_export`.
- A check at beat time would make the post-expiry beats loud but cannot rescue earlier tokens. The cure is the recipe's lifetime, for example `-days 30`. Verifying at genTime (LTV) is the production-side question.

**(c) One serial per boot: harmless. Confirmed.**

- `C1 serial before one boot=04 after=05`. Exactly one serial is consumed per `assemble_signer`. That authority's history was P5, P6 and E1, one sign each: 01→04.
- The trial token is discarded, serials only need to be unique, and nothing in the repo reads their continuity.
- One side effect: the authority's directory must be writable at boot. The first anchoring beat already needed that; a read-only directory now refuses at boot instead of failing in `errors["chain"]`.

## 5. Landing order

- **Setup:** a scratch worktree of `origin/main` at `016bff84`, taken from the local ref with no fetch.
- **The picks were clean:**
  - `git cherry-pick --no-commit 34e859fe`: `rc=0 unmerged=0`
  - then `acf9e123`: `rc=0 unmerged=0`
  - then `b1df72fa`: `rc=0 unmerged=0`
- **Resulting blobs:**
  - `worker.py` = `418e9386…`, `anchor.py` = `5145636c…` and `test_worker_seams.py` = `4ee92576…`, all identical to the N1b tip.
  - `test_living_loop.py` differs from the N1b tip by exactly N2b's own lines (`identical-lines rc=0`). N1b's pop sits at `:1667`, after N2b's shift.
- **Main's four commits since `3beaedce`** (`8ebc98c6`, `46f255b0`, `016bff84`, and the door evidence) touch none of the four files.
- **On the combined bytes:**
  - `test_worker_seams`: `Ran 6 tests in 15.967s` / `OK`
  - `test_living_loop`: `Ran 18 tests in 25.499s` / `OK`
  - I also ran `test_suite_integrity`, since the new test file lands here: `Ran 6 tests in 24.014s` / `OK`
- The worktree was removed, and `git worktree list | grep -c 4460` gives `0`.

## 6. Which of the maker's claims held

**Held:**

- **"Nine modules OK."** Held (§3).
- **"Every sabotage red."** I re-drove all five named sabotages, and all five went red, with controls green:
  - Trial sign removed: S1.
  - `abspath` removed from a shallow and a deep cwd: S3′ and S3.
  - Verification dropped: S2.
  - Call moved below the connections: S4.
  - Pop removed with a bad ambient value: S5, with C5 as the control.
- **The line counts.** Exact.
- **"Every pinned literal byte-identical."** Held.
- **"No test pins the order of the boot lines."** Held.
- **"NAMED BUT BROKEN REFUSES THE BOOT … a missing key, a missing openssl and a foreign CA."** Held (P2, P4, P3). It also refuses expired certificates (E3), which the maker did not claim.
- **"No database contact."** Held (P1–P4, the tripwire, S4).
- **"Class only, never openssl's bytes."** Held.
- **The three flags outside the unit.** All confirmed: (a) A1/A3, with A2's nuance; (b) E1–E3/A3; (c) C1.

**Partly held:**

- **The `ponytail:` at `:1646-1648`** is accurate that "a key lost later fails the next card it anchors (`errors["chain"]`)". Door 4454 measured that (B1).
  - An expired or swapped certificate does **not** fail: A1 and A3 show `errors={}`. The comment's own next clause ("the beat does not re-verify its tokens") covers this, so it is honest.
  - Its named upgrade site, `_seal`, sits after the immutable INSERT (see A1 below).

**Not driven:**

- **`TimeoutExpired`.** Code reading only: it is a `SubprocessError` subclass.

---

## BLOCKING findings

None.

## Advisory (nothing here blocks)

- **A1. The beat stores tokens it never verifies (§4a).**
  - Measured: A1 and A3 give `anchoring: on`, `anchored: 1`, `errors={}` over a token that does not verify.
  - The cure belongs between `sign()` and the INSERT: a verifying `sign` wrapper using `-queryfile`, or a `verify_token` call in `checkpoint_card` before `anchor.py:164`. It does not belong in `_seal`, which the `ponytail:` names but which runs after the immutable row is written.
  - Not owed before N4. Owed before a standing worker outlives its local authority, and before any non-fictional authority.
- **A2. `REHEARSAL.md:593,599` issues 1-day certificates (§4b).**
  - After 24 hours every token under that CA fails current-time verification (E1).
  - A standing worker keeps storing post-expiry tokens with `on` (E2/A3).
  - Cure: a longer lifetime in the recipe. In the test helpers, `-days 1` is fine.
- **A3. Divergent CAs.** When D-7 lands the skeptic's pinned CA (`SPINE_TSA_CA` in the skeleton map), the trial sign, and any check at beat time, should verify against **that** pin and not only against `<dir>/ca.crt`. A2 shows the two can diverge.
- **A4. The tripwire test is loose.** It accepts any `SystemExit`. `assertIn("tsa.cnf", str(…))` would pin that the refusal is the authority's; an earlier `SystemExit` such as argparse's would currently pass it without testing anything.
- **A5. Cosmetic wording.**
  - The refusal now names the directory as spelled, so a relative spelling stays relative; door 4454's M3 showed the absolute path. That is what the brief asks for, but an operator might prefer the resolved path.
  - A **missing** `ca.crt` reads "its ca.crt refused the token".

## Could not verify

- A real `TimeoutExpired` from a hung openssl. I have code reading only.
- Whether any future rehearsal will run `main()` as a standing worker with `SPINE_LOCAL_TSA_DIR` set. No doc or script in the repo does so today.
- Any real, non-local TSA. That is walled (no network) and out of scope.
- `ARCHITECTURE.md`'s LTV passage. I know it only through the skeleton map's citation and did not open it.
- Walled runs: the full oracle, `land.sh`, `crucible/boot.sh` and `test_fictional_register.py` were not run.

## Walls and cost

- I opened no walled path and no `.env`, and printed no key and no person data.
- There was no network: the refusal paths used a missing unix socket, and the database was the local 4460 container.
- I touched no container other than `-4460`, which is now absent. I used no `pkill` and no `&` backgrounding.
- I left no tracked file changed, and the maker's worktree has 0 files newer than the marker. Both scratch worktrees and the deep directory are removed.
- Cost:
  - 0 agents spawned.
  - About 200k context tokens.
  - 21 test-module processes: 9 baseline, 1 verbose, 8 sabotage or control, 3 on the combined tree.
  - 8 worker processes: P1–P8.
  - 3 in-process beats: A1–A3.

SAFE
