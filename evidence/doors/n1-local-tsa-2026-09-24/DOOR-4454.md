# DOOR 4454: N1, the local test-TSA seam (D-8)

- **Reviewed tip:** `claude/n1-local-tsa-4451` @ `34e859fe3b157c44d25cd77fbf844ee0544838ce`, one commit over `e42126ca`. `git status --porcelain` in `/Users/deepankerseth/Work/.libration-platform-worktrees/n1-4451` was empty at the start and at the end, and HEAD was the same both times.
- **Checker:** worker 4454, Claude Opus 5.5. I built none of this and spawned no agents. Ruling 89 applies: only a BEHAVIOUR or SECURITY finding blocks.
- **Scope:** `packages/spine/worker.py` (+48/−2) and `packages/spine/tests/test_worker_seams.py` (+164). `git show --stat` agrees with those counts. The unit is D-8 at `exchange/DECISION-BRIEF-2026-09-24.md:129`: "anchoring in the process entry: a local test-TSA when configured, `unconfigured` when not; the production authority stays your config choice".
- **Where the evidence lives:** `…/scratchpad/doors/n1-4454-evidence/`. It holds the test outputs `01`–`06`, the sabotage runs `S1`–`S5`/`S3b`, the control `C1`, the cherry-pick runs `CP_*`, and the process script `proc_check.py` with its output `proc_check.out`.
- **Where I ran what:** Tests ran in the maker's worktree with `PYTHONDONTWRITEBYTECODE=1`, so nothing was written there. Sabotages and process runs used a scratch worktree I created, detached at the same tip with identical bytes. I removed it afterwards.

---

## 1. Behaviour

The seam's contract holds in every branch. I checked each branch by running the real entry point, `python3 -m packages.spine.worker --once`, as a separate process against the worker-4454 database. The env was minimal, the tenant was fictional (`…4454`, "Door Check College"), and the script is `proc_check.py`.

| Branch | Code | What happened (verbatim, from `proc_check.out`) |
|---|---|---|
| **Unset** (`U1`) or **empty** (`U2`) | `worker.py:1620-1624` returns `(None, reason)`. `main()` prints the reason at `:1776-1777`. | `rc=0`. The line `worker: anchoring unconfigured — no SPINE_LOCAL_TSA_DIR (…)` appears **exactly once**. The beat shows `chain={'sealed': 1, 'quarantined': 0, 'anchored': 0, 'anchoring': 'unconfigured'} errors={}`. The fold ran and no checkpoint was written. |
| **Configured**, spelled as a relative path from a shallow cwd (`R`) | `:1625` applies abspath, then `:1633` calls `local_tsa_signer`; `:1780` passes `sign=sign`. | `rc=0`, with no unconfigured line. The beat shows `chain={'sealed': 0, 'quarantined': 0, 'anchored': 3, 'anchoring': 'on'} errors={}`, so every card with no leaf got anchored, including cards folded on earlier unset or broken beats (`_unanchored_cards`/`_seal`, `worker.py:1088-1121`). Each of the 3 stored `tsa1_ref` tokens gives `verifies=True` against the local CA over its own `checkpoint_digest(root, seq_from, seq_to)`, and `wrong-digest-verifies=False`. |
| **Misconfigured**: a directory without `tsa.cnf` (`M1`), a nonexistent path (`M2`), a relative directory without `tsa.cnf` (`M3`) | `:1626-1629` raises `SystemExit`. | `rc=1`, 0 beat reports. The DB state is identical to the seed: `{'events': 0, 'staging': 1, 'merkle_leaves': 0, 'checkpoints': 0, 'last_beat_at_set': False}`. The exit happens before `run_forever` (`:1775` comes before `:1778`), no organ runs, and nothing is written. The boot's own read-only calendar and understanding lookups and its diagnostic lines do come first (see A4). |

- **The `SystemExit` message** is, verbatim: `worker: SPINE_LOCAL_TSA_DIR names '/var/folders/…/empty', which holds no tsa.cnf — a worker told to anchor refuses to run unanchored`. It carries only the variable name and the path. In M3 the path shown is the resolved absolute one. It holds no key material: the directory is never read when `tsa.cnf` is absent.
- **The `abspath` cure is right and necessary.** In `store/anchor.py:103` and `:113-116`, `cnf = os.path.join(tsa_dir, "tsa.cnf")` is passed to openssl, which runs with `cwd=tsa_dir`. A relative `cnf` is then resolved a second time against the TSA directory. Two measurements:
  - **S3b:** I removed abspath and ran from cwd `/Users/deepankerseth/Work`. The result was `subprocess.CalledProcessError: Command '['openssl', 'ts', '-reply', '-config', '../../../var/folders/…/tsa.cnf', …]' returned non-zero exit status 1.`
  - **R:** the same relative spelling, through the real entry point with abspath in place, anchored 3 cards.
  - Caveat: the test's witness for this cure depends on the cwd (see A2).
- **The wires line is byte-identical.** `e42126ca:worker.py:1725-1726` matches `HEAD:worker.py:1764-1765` apart from line numbers, and no diff hunk touches it. `test_living_loop` pins it at `test_living_loop.py:1650`, and that module passes (§3).
- **`main()` still passes no wire adapter.** `worker.py:1778-1780` passes only `interval`, `once`, `understanding`, `window_at` and `sign`. `beat`, `_seal`, `run_forever` and the wires print have no hunks in the diff.

## 2. Security

No security issue found.

- **No network.**
  - The signer is `openssl ts -reply`, run locally with an argv list and no shell (`anchor.py:113-116`).
  - `grep -rln 'proof\.tsa|…' packages/ --include='*.py'` finds only `packages/spine/tests/test_tsa_charter.py`. Neither the diff nor its import chain (`worker.py`, `anchor.py`, `test_proof_export.py` and what it imports) imports `proof/tsa.py`'s `stamp` or `urllib`.
  - In my process runs, every organ that could reach the network was unconfigured, because the env was minimal (no provider key, no calendar).
- **The env value is used as a path only.** It flows through `abspath`, then `isfile`, then into argv as `-config <abs>/tsa.cnf` and into `cwd`. Because abspath always produces a leading `/`, the value can never be read as an openssl option.
- **No key bytes in output.** I scanned stdout and stderr from all 9 process runs, including the broken-key ones, for `PRIVATE KEY` and `-----BEGIN`: `key material in output: False` every time. The `CalledProcessError` text carries argv paths only, never openssl's captured stderr.
- **The generated TSA is cleaned up.** It lives in `tempfile.mkdtemp` with `addClassCleanup(shutil.rmtree)` (`test_worker_seams.py:42-46`), and test (c)'s directory uses `addCleanup` (`:79-80`). After 8 module runs, including the failing sabotage runs, `ls $TMPDIR/libration-seams-*` found 0. My own TSA root reported `removed: True`.
- **Fixtures carry no person data.** Grepping the test for `@|555|+1|.edu|.com|http` matched only the `@classmethod` lines. The tenant is `'Worker Seams College'` with `synthetic=true`. The CA subjects come from the imported helper and are `/CN=Export TSA CA` and `/CN=Export TSA`.
- **Every SQL statement in the test carries its own tenant.** All five do: `:95-98` (the tenant insert), `:99` (the GUC), `:101-102` and `:104-109` (inserts whose `tenant_id` column comes from `%s`), and `:152-153` (`WHERE tenant_id = %s`). The product side passes `test_tenancy_guard`, which scans non-test code.

## 3. Tests (`SPINE_TEST_WORKER=4454`, container `spine-intake-test-pg-4454`, port 9955)

**Baseline.** Maker's worktree, one module per process, in the mandated order:

| Module | Result (verbatim) |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 16.252s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 24.051s` / `OK` |
| `test_worker_seams` | `Ran 4 tests in 16.082s` / `OK` |
| `test_proof_export` | `Ran 1 test in 15.660s` / `OK` |
| `test_send_worker` | `Ran 17 tests in 16.572s` / `OK` |
| `test_living_loop` | `Ran 18 tests in 24.939s` / `OK` |

**Sabotages.** Run in the scratch worktree at the same tip. After each one I ran `git checkout -- packages/spine/worker.py`, and `git status --porcelain` came back empty.

| Sabotage | Result (verbatim) |
|---|---|
| S1: drop the env read (`tsa_dir = None`) | `Ran 4 tests in 15.707s` / `FAILED (failures=3)`. (b) `… is not None`; (c) `SystemExit not raised`; (d) `'anchoring unconfigured' unexpectedly found` |
| S2: `main()` no longer passes `sign` | `Ran 4 tests in 15.851s` / `FAILED (failures=1)`. (d) `AssertionError: 'unconfigured' != 'on'` |
| S3: drop `os.path.abspath`, cwd 8 levels deep | `Ran 4 tests in 15.938s` / `OK`. **The sabotage survived.** |
| S3b: same sabotage, cwd `/Users/deepankerseth/Work` (3 levels) | `Ran 3 tests in 0.138s` / `FAILED (errors=1)`. (b) `CalledProcessError` |
| C1: control, restored code, same shallow cwd | `Ran 3 tests in 0.115s` / `OK` |
| S4: `SystemExit` becomes `return None, (…)` | `Ran 3 tests in 0.139s` / `FAILED (failures=1)`. (c) `SystemExit not raised` |
| S5: drop the unconfigured print | `Ran 4 tests in 15.925s` / `FAILED (failures=1)`. (d) `'worker: anchoring unconfigured — no SPINE_LOCAL_TSA_DIR' not found` |

**Test (d)'s spy is real, not a shortcut.** `real = worker.run_forever` is captured before the patch (`:116`). The spy passes `*a, **kw` through unchanged and only keeps the return value (`:118-120`). `main()` finds `run_forever` as a module global at call time, so the call really runs `_connect` and every organ of `beat` against the real database. The beat log in `03_worker_seams.txt` shows two real beats: first `"sealed": 1 … "anchored": 0, "anchoring": "unconfigured"`, then `"sealed": 0 … "anchored": 1, "anchoring": "on"`. S2 shows the test does catch a `main()` that stops passing `sign`. The test also ties the report to the record (`len(rows) == anchored`) and verifies the stored token over the checkpoint's own digest.

**Container.** `docker ps -a --filter name=spine-intake-test-pg-4454` showed `spine-intake-test-pg-4454 Up 32 seconds`. `docker rm -f -v spine-intake-test-pg-4454` returned rc 0. A re-listing found 0.

## 4. What the maker flagged

- **(a) A TSA that is present but broken is honest enough for the fictional campus.** Advisory (A1). The case never reports `anchoring: on` while hiding a failed anchoring. `_seal` (`worker.py:1113-1121`) folds, and then `checkpoint_card` raises, so `_seal` never returns. `organ()` (`:1181-1184`) records only `errors["chain"]`, and `out["chain"]` is never set. Measured with `tsa.key` removed:
  - **B1:** `chain=<ABSENT>` and `errors={'chain': "CalledProcessError: Command '['openssl', 'ts', '-reply', '-config', '/var/folders/…/broken/tsa.cnf', …]' returned non-zero exit status 1."}`. Events went from 2 to 3, so the fold advanced, and checkpoints stayed at 0.
  - **B2:** the same error again. The card is retried every beat because `_unanchored_cards` derives the backlog from the record.
  - **R:** a working signer later anchored the whole backlog (3). Nothing is lost silently.
  - **The ceiling:** on a failing beat, that beat's fold counts are missing from the report (it under-reports). With nothing to anchor, a broken signer shows `chain={'sealed': 0, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'} errors={}` (B0). Here "on" means configured, not proven able to sign. No card goes unanchored silently, so this is not the blocking condition.
  - A trial signature at boot is **not owed for D-8**. It is the ~3-line upgrade (A1) before any non-fictional deployment. D-7's terminal organ would also hold visibly on an unanchored card.
- **(b) Curing at the seam is fine today.** Advisory (A3). `worker.assemble_signer` is the only product caller of `local_tsa_signer`. The other 8 callers are all tests passing absolute `mkdtemp` paths, and `REHEARSAL.md:616` passes the absolute `/tmp/rehearsal-tsa`. The root cause lives at `anchor.py:103` and `:116`, so a one-line abspath inside `local_tsa_signer` would protect every future caller.
- **(c) Confirmed identical.** `beat(..., sign=None, ...)` at `worker.py:1151` and `run_forever(**seams)` → `beat(conn, tenant_id=…, **seams)` at `:1672` mean an explicit `sign=None` is the same as the default. U1's beat report has the pre-change shape (`'anchoring': 'unconfigured'`), and `test_living_loop`'s process-entry test, which runs `main()` with the variable unset, is green.

## 5. Claims beyond evidence

- **"Six modules OK": held.** All six pass (§3).
- **"Four sabotages red": partly held.** I cannot see which four the maker drove, so I re-drove five:
  - Four went red as expected: S1, S2, S4, S5.
  - The abspath sabotage goes red only from a cwd shallower than the TSA directory's real depth: red at 3 levels (S3b), green at 8 (S3). The maker's worktree is 5 levels deep, so their "(measured)" is true where they measured it but not in general (A2). The product cure itself is right (§1).
- **"Clean cherry-pick onto `5ff4d941`": held.** In a scratch worktree I created and then removed, `git cherry-pick --no-commit 34e859fe` onto `5ff4d941` gave `rc=0`, no unmerged paths, `A packages/spine/tests/test_worker_seams.py` and `M packages/spine/worker.py`. Both resulting blobs match the tip: `e254f46f…` and `0465d826…`.
  - **Note: `origin/main` moved during this review, to `3beaedce`.** Four commits landed: `5189453d` U2 migration runner, `d5adbb4c` U2b `api/app.py`, `2b67437d` U2c OIDC expiry, and `3beaedce` door evidence. None of them touches `worker.py`, `anchor.py`, `db/`, `db_util.py`, `test_proof_export.py` or `test_living_loop.py`.
  - The pick onto `3beaedce` is also clean with identical blobs. On that picked tree, `test_suite_integrity` gave `Ran 6 tests in 24.394s` / `OK` and `test_worker_seams` gave `Ran 4 tests in 15.960s` / `OK`.
  - `e42126ca` is not an ancestor of main (N2 landed as `dc4e613b`), so the pick is the landing path, as the maker said.
- **Also held:**
  - `beat`, `_seal` and `run_forever` are untouched.
  - The wires line is byte-identical.
  - The CA helper is imported from `test_proof_export`, not copied (`test_worker_seams.py:35-36`).
  - "Named but holding no tsa.cnf → SystemExit" (M1–M3).
  - The new module-docstring lines at `worker.py:120-122`.

---

## BLOCKING findings

None.

## Advisory (nothing here blocks)

- **A1. A present-but-broken TSA is not checked at boot.**
  - The bold docstring heading "NAMED BUT BROKEN REFUSES THE BOOT" (`worker.py:1612`) reads wider than what the code does. Only a missing `tsa.cnf` refuses the boot, and the `ponytail:` comment at `:1630-1632` says so.
  - On a failing beat, the fold counts are missing from the report (B1). With nothing to anchor, a broken signer reports `anchoring: 'on'` (B0).
  - Fix when wanted (~3 lines): a trial sign inside `assemble_signer`, e.g. `sign(make_query(hashlib.sha256(b"boot").digest()))`, raising `SystemExit` on `CalledProcessError`/`OSError`. That also covers a missing `openssl`. It should come before any non-fictional deployment.
- **A2. Test (b)'s witness for the abspath cure depends on the runner's cwd.** From a deep cwd, `os.path.relpath` climbs to `/` and the doubled path collapses back to the real one, so the sabotage survives (S3). Fix: `self.addCleanup(os.chdir, os.getcwd()); os.chdir(os.path.dirname(self.tsa_dir))` and pass `os.path.basename(self.tsa_dir)`. That goes red without abspath from any cwd.
- **A3. The relative-path fix sits in the seam, not at the root cause.** The root cause is `anchor.py:103` and `:116`. Putting `tsa_dir = os.path.abspath(tsa_dir)` at the top of `local_tsa_signer` would protect every future caller and let the seam drop its own copy.
- **A4. A misconfigured TSA is refused late in the boot.** The refusal comes after two read-only boot connections and after the calendar, wires and understanding lines are printed. Nothing is written and no beat runs (M1–M3). Moving `assemble_signer()` above the first `_connect` in `main()` would refuse with no DB contact. Cosmetic.
- **A5. `test_living_loop`'s process-entry test reads the ambient environment.** It runs `main()` without clearing `SPINE_LOCAL_TSA_DIR`. A developer shell exporting a bad value now makes it fail loudly with `SystemExit`; a good value makes it anchor and it stays green. `test_worker_seams` already pops the variable (`:126`), and the living-loop test could do the same.

## Could not verify

- Which four sabotages the maker drove. I only had the hand-back's summary.
- Any real, non-local TSA. That is walled (no network) and out of D-8's scope.
- On the picked `3beaedce` tree I re-ran only `test_suite_integrity` and `test_worker_seams`. The other four modules' dependencies are byte-identical on the N1 side, and main's own new `api/`/`infra/` changes belong to door 4447.
- I did not run the full oracle, `land.sh`, `crucible/boot.sh` or `test_fictional_register.py`, as the walls require.

## Walls and cost

- I opened no walled path and no `.env`, and printed no key and no person data.
- I touched no network and no TSA, and no container other than `-4454`, which is now removed.
- I used no `pkill` and no `&` chains, and left no tracked file changed.
- Both scratch worktrees (`wt-sab-4454` and `wt-cp-4454`) are removed, and `git worktree list` shows no `4454` entry.
- Cost: 0 agents spawned, about 120k context tokens, and about 11 test-module processes plus 9 worker processes.

SAFE
