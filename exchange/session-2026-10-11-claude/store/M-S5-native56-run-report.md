## Worker 4866: native56 by-hand run on the composed tree, 0129 present

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

All times are IST, read from `date`.

**The run could not be made.** I invoked the controller once, by hand, in schema-1 (non-normal) mode on the composed tree, the way the accepted run was invoked. It refused before case 1. The cached runtime it pins (the Stage-A acquisition: receipt, intent, seven wheels, installed site) has been pruned from this machine.
- 0 of 56 cases ran.
- No container was created.
- No duration on the composed tree was measured.
- The validator's verdict is **DISPATCH**.
- The candidate record is committed on my branch and **not pushed**.

**Where things are:**
- **Tip built on:** `d1f0cba2d340eb9baf35cf8e18823f66ba49009e` (`claude/store-composition-4859`), tree `80fc25885333cfd80139e50c879d5cbbf421cbf5`.
- **Worktree W:** `/Users/deepankerseth/Work/.libration-platform-worktrees/store-native56-4866`, branch `claude/store-native56-4866`, local tip `2ec3ed5fa1789ae34a1f557f080a0153b9cefd10`.
- **Files changed (1):** `exchange/store-native56-2026-10-11/RUN-4866.md`, 150 lines, 10216 bytes, sha256 `89ae3118f7f3e375`. It contains no account path or temp coordinate (grep exit 1).

### 1. The invocation I rebuilt, and where each part comes from
```
umask 077
set -C
/usr/bin/env -i PATH=/usr/bin:/bin LC_ALL=C LANG=C TZ=UTC PIP_CONFIG_FILE=/dev/null \
  /opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -S -B \
  W/exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/native/operate.py \
  --dispatch ACT1-STORE-INSTALLED-56-R1 --binding <scratch>/4866/run/BINDING.json \
  </dev/null ><scratch>/4866/run/stdout.bin 2><scratch>/4866/run/stderr.bin
```

- **Command shape.** It is the accepted run's private `COMMAND.txt` (702 B). Its sha256 `9d4bbc518b7f…` equals the `new_private_body_pins` row in P/`INVOCATION-PREPARATION-R3.json` on `claude/checkpoint-continuation-20260923` (C). I changed only the paths, and dropped `exec` so I could read the exit status.
- **Dispatch literal and arguments:** `operate.py:633–638`.
- **Binding** (schema 1, which is non-normal mode; 2246 B, sha256 `bf6226049a39…`):
  - The key set is from `operate.py:105`.
  - repository = W; subject and tree = the tip above.
  - `acquisition` and the four `native_paths` are copied from the accepted private `BINDING.json` (2155 B, `f08d4864…`, equal to R3's pin).
  - `authority_paths` are the six originals in C's working tree, identical to the accepted binding's.
  - port 55486 (checked free).
  - `run_prefix` = `act1-store-i56-4866`, so containers would have been named `act1-store-i56-4866-01…56` (`operate.py:466`). The controller takes this from outside; it was not edited.
  - attempt = an absent directory in my scratch.
- **The three earlier HANDOFF directories the brief named are not in W.** I read them from C's branch with `git show`. The two-case HANDOFF's Stage A paragraph names the acquisition root; I call it `<A-root>` here, and its literal path is in that paragraph. The accepted binding's `acquisition` equals it.
- **Image: the brief and the controller disagree.** `operate.py:29` pins `sha256:d3e1620b…`, which is local and tagged **`postgres:18-alpine`**. The local `pgvector/pgvector:pg18` is `sha256:2ba9ca5f…`. The controller decides which image runs; this point was never reached.

### 2. Shas
| item | bytes | sha256 |
|---|---:|---|
| 0129, whole file | 56040 | `93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330` |
| controller `native/operate.py` | 61484 | `c01cbdfdd9f22442be12547274af2fff4ec27b378c96c1b08d9853c772544927` |
| `case_caller.py` | 46925 | `efa83184549f…` |
| support module | 42683 | `cdac95a1529c91a3…` (= `NORMAL_SUPPORT_PIN`) |
| `native-source.json` | 29548 | `c987d227…` |
| `cached-local-profile.json` | 175945 | `dfdcb97c…` |

**0129: the brief's prefix is a span digest, not the file digest.** The whole file is `93465f24…`. `ef313536…` is the sha256 of one function body, `activation.invalidate_owned_source` at line 501 (5231 B), as pinned at `db/apply_harness.py:252`. W's 0129 carries both. Every pin the run checks requires the whole-file digest: the controller's `INPUTS`, its `MANIFEST` row, and `native-source.json`. I did not treat this as a stop.

**The controller differs from the accepted run's.** The accepted run used subject `4ca108ee`, controller 59758 B `6634671e…`. W carries the normal-entry successor. The caller is identical.

### 3. Preconditions, measured before the run
- W is clean and HEAD = subject (0 porcelain lines).
- All 161 `MANIFEST` rows match `git show d1f0cba2d:<path>` (0 mismatches).
- All `INPUTS` match.
- All six authority originals match their pins.
- All four native operands are present and match their pins.
- The image is local, and Docker 29.8.1 is up.
- **`<A-root>` exists as a directory but has been pruned:**
  - `acquired.json` is absent.
  - `acquisition-intent.json` is absent.
  - `wheels/` is empty (0 of 7).
  - 13 regular files are left, against the profile's `installed_file_count` of 1153.
  - Directory mtimes read 2026-10-09 00:00. The cause is not established.

### 4. The run
**Result lines, verbatim:**
- `start 2026-10-11T04:12:56+0530`
- `controller_exit=2`
- `finish 2026-10-11T04:12:56+0530`

`date` has one-second resolution, so the run took under 1 s. stdout was 5697 B (`7c26c6cc…`) and stderr 6943 B (`e4b43aa2…`). The stdout carried `"overall": "apparatus_error"`, all 56 selectors in `unrun`, and the error `FileNotFoundError: [Errno 2] No such file or directory: '<A-root>/acquired.json'`. It was raised at `operate.py:571` `run` → `:337 acquisition_identity` → `:164 checked`. All six authority inputs had passed first. The attempt directory was never created, because the attempt is created at `:574–575`, after the failure.

**Per-case table:** all 56 selectors, in `native-source.json` order (first `test_positive_chain_and_actual_reader_role`, last `test_stored_foreign_and_self_bundle_predecessors_refuse`): result **unrun**, no start, no finish, 0 s.

**Totals:** run 0, passed 0, failed 0, unrun 56. Wall time under 1 s. The 100-minute cap was not approached.

### 5. The validator's verdict
**How the entry would behave, read from the code:** `test_installed_native56` calls `validate_native56_result(run_installed56())`. With a nonzero controller exit, support `:635–636` raises DISPATCH before the validator is ever reached.

**What I ran:** I fed the observed outcome to the validator as a `Native56Result`: `controller_returncode=2`, payload = the stderr projection, ack = the stdout projection, `expectations={}`, and no result bytes (no `RESULT.private.json` exists). The verdict, verbatim: `REFUSED code=DISPATCH str='notification activation store: DISPATCH'`. Its public projection was `{'schema_version': 1, 'status': 'refused', 'code': 'DISPATCH', 'collected_cases': 1, 'required_internal_cases': 56}`. The first substantive check (`:102`) decided it, so the verdict says nothing about any later field.

### 6. Containers
**I created none and removed none.** `docker ps -a` showed the same two containers before and after: `spine-intake-test-pg-1019` and `spine-intake-test-pg-732` (pgvector, exited 3 weeks ago). Neither is mine.

### 7. Supplementary: how long the accepted run took
These figures come from the creation timestamps (`st_birthtime`) of files the controller wrote in the accepted 2026-10-07 attempt; I read metadata only. They are **not a run on the composed tree, and not a time I clocked.**
- From `operation-intent.json` to `RESULT.private.json`: **1005.3 s**.
- Materialization: 4.5 s.
- Per case: minimum 17.3 s, median 17.7 s, mean 17.9 s, maximum 20.4 s. The 56 cases sum to 1000.5 s.
- Interpreter start and the checks before the attempt are not included.

INV-H §E computed 506.8 s of headroom in shard 6. That is an inference against a derived figure, and normal mode adds more checks.

### 8. Other command result lines, verbatim
- worktree add: `HEAD is now at d1f0cba2d archmap: regenerate ARCHITECTURE_MAP.md for the composed STORE tree`, `exit=0`
- `docker info`: `29.8.1 Docker Desktop containers=2 running=0`
- accepted binding: `binding pin match: True`; `acquisition is the A root named in the two-case HANDOFF: True`
- native operands: `python homebrew present 52448 True` · `framework homebrew present 5438400 True` · `pip homebrew present 1787564 True` · `docker /Applications present 42998560 True`
- `manifest rows: 161 mismatched on d1f0cba2d: 0 []`
- 0129 body: `activation.invalidate_owned_source line 501 5231 ef313536288e4a25`
- commit: `commit_exit=0`, `1 file changed, 150 insertions(+)`
- push check: `fatal: no upstream configured for branch 'claude/store-native56-4866'`
- interpreters: `python3` → `/opt/homebrew/bin/python3`, `Python 3.14.3`; the pinned controller interpreter also reports `Python 3.14.3`.

### 9. What I did not do, and why
- **The 56-case run.** Its precondition is missing. Per the brief I stopped: I fetched nothing and substituted nothing. Re-running Stage A would download from PyPI, which is a network install.
- **A measured 56-case duration on the composed tree.** None is possible without the cache.
- **Normal mode or the gate entry.** They need a schema-2 binding and a deadline record, and are outside this brief.
- **The push.** The brief said not to.
- **Module tests.** None were needed, and no SQL changed.
- **Looking in private homes** for a copy of the cache.
- **Saving the report file.** Not attempted: the harness instruction forbids sub-agent report files. Please save this text verbatim to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/store/M-S5-native56-run-report.md`.

### 10. Open concerns
1. **Re-running Stage A probably cannot restore the pinned cache.** The receipt and intent are pinned by bytes in three places: `operate.py:79–80`, the profile's `receipt_pin` and `intent_pin`, and the profile pin at support `:537`, which the controller's `NORMAL_SUPPORT_PIN` in turn pins. Stage A "records a fresh intent" (two-case HANDOFF). So a new acquisition would likely mean changing the controller, the profile and the support module, each needing a door, rather than simply re-running. This is inferred, not tried. Whether an intact copy exists anywhere else is not established.
2. **The accepted 56 and 15 private evidence may be at risk.** Their attempt directories sit in the same system temp area as the acquisition that was pruned.
3. **The brief named the wrong image.** The controller pins `postgres:18-alpine`, not `pgvector/pgvector:pg18`.

### 11. Disclosures
- **I read another agent's private bodies.** These were the accepted run's `BINDING.json` and `COMMAND.txt` in system temp, read after checking both against the R3 pins. My tool output printed that binding's port (55419) and run prefix. No walled path was opened.
- **I listed directory names under system temp** (`libration-*`) and the accepted proposal directory, and I read file timestamps (metadata only) in the accepted attempt directory.
- **My scratch** (`<scratch>/4866/run/`) holds the binding, `stdout.bin` and `stderr.bin`; no attempt directory was created there.

### 12. Revert
`git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-native56-4866" revert --no-edit 2ec3ed5fa1789ae34a1f557f080a0153b9cefd10`

Nothing was pushed, so there is no remote to revert. Branch sha pushed: **none**.
