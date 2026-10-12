# M-LED2 — maker 4861: the LED-1 guard's witness, its source-contract binding, the stale comments

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

All three units are built and committed on `claude/led2-guard-witness-4861`. **Nothing is pushed** (the brief says do not push). Tip: `5394d7f0e3022df85c1394bbf85b1697bac66e2c`.

**The report file was not saved.** The harness tells sub-agents not to write report .md files, and that instruction outranks the brief's "also try to save". This text is the report. Please save it verbatim at `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/led/M-LED2-report.md`.

## Base
- **Tip built on:** `73280ee01b5bd9be2d0af9a5387afb13b1c7ef6e`. `git rev-parse` printed that sha for both `73280ee0…` and `claude/led-integration-4842`. `log` shows its sole parent is `a2eed0dfb42a3416b5ef437168285d245d555c81`.
- **Worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/led2-guard-witness-4861`. The add printed `HEAD is now at 73280ee01 LED: install the reviewed completion checker, its disposition API and the register binding (Q93 clause 1, mechanical composition)`.
- **Scratch:** `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4861/`. It holds every run log (`run0`…`run14`), the edit scripts, and two copies of the tree (`gut/`, `cure/`). Walled paths were excluded from the copies, and `gut/` has its own `git init` index.

## Commits (in order on the branch)
1. **Unit 1:** `3ce4f232a6eede1f7d4c35cc36aa31aeaf6b8230` "LED-2: the LED-1 guard's own witness in the checker's self-check (rule 25)". numstat: `85 0 packages/spine/tests/test_capability_ledger.py`.
2. **Unit 3:** `30436a3b5ad02057425808b56e622d3c6bc52ffd` "LED-2: the stale comments beside the id pin and the approved inputs say what the bytes do". numstat:
   - `4 3 packages/spine/tests/test_capability_ledger.py`
   - `5 3 tools/ledger_disposition.py`
3. **Unit 2:** `5394d7f0e3022df85c1394bbf85b1697bac66e2c` "LED-2: bind the LED-1 guard into the source contract; prepare, not apply, the register". numstat:
   - `5 1 tools/stranger.py`
   - `144 0 exchange/led2-guard-binding-2026-10-11/HANDOFF.md`
   - `28 0 …/REGISTER-POSTIMAGE.json`
   - `21 0 …/REGISTER.forward.diff`
   - `21 0 …/REGISTER.inverse.diff`

Whole range: `7 files changed, 313 insertions(+), 7 deletions(-)`. Each commit ends with the paragraph `Claude-Session: libration-phase-1-784211` / `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Unit 3 is committed before Unit 2 on purpose: Unit 3 changes the checker's and the guard's digests, and committing it first means the postimage's digests are the tip's.

## Files at the tip (lines, bytes, sha256 first 16 hex)
- `packages/spine/tests/test_capability_ledger.py`: 1376 lines, 76403 bytes, `66defa4a48d8d23f`
- `tools/ledger_disposition.py`: 841 lines, 53564 bytes, `b990539eb0d25c26`
- `tools/stranger.py`: 317 lines, 13965 bytes, `400c897000ede200`
- `exchange/led2-guard-binding-2026-10-11/HANDOFF.md`: 144 lines, 8350 bytes, `8b8df07ea07409f8`
- `…/REGISTER-POSTIMAGE.json`: 28 lines, 2706 bytes, `6802d3fdd25b3b10`
- `…/REGISTER.forward.diff`: 21 lines, 1869 bytes, `6a0a0099dbe3ec12`
- `…/REGISTER.inverse.diff`: 21 lines, 1869 bytes, `447718b9fb7a4f09`

## Unit 1: the witness
- **The failure mode, written down.** Rule 25 is added to the checker's header. It says a disabled LED-1 guard leaves the truth test green: a gutted validator, a skipped loader byte pin, or `_refusals` no longer calling the guard.
- **The test.** One new test, `test_the_SELF_CHECK_every_planted_LED1_lie_is_refused_by_code`. It plants each lie in memory against the real approved inputs and runs it through `self._refusals`, which is the truth test's own path. For each lie it asserts that the LED-1 refusals equal exactly the expected one:

| Planted lie | Expected refusal |
|---|---|
| control: the planted reader lies about nothing | `[]` |
| a capability changed by one word (first row) | `LED1 ROW_CLAIM_MISMATCH [L-S1]` |
| first RED row moved RED→GREEN | `LED1 STATE_MISMATCH [AC-9]` |
| the ledger's first two rows swapped | `LED1 IDS_MISMATCH` (the validator gives no id; read from `validate_disposition`) |
| the id file's first two lines swapped | `LED1 IDS_MISMATCH` |
| one byte changed in each of the 3 artifacts, length kept (via `_read_fixed`) | `LED1 BASELINE_MISMATCH [baseline]` / `[map]` / `[view]` |
| the first approved source, sorted, removed (`FileNotFoundError`) | `LED1 SOURCE_MISSING [4834]` |

- **Additions only:** 85 lines inserted, 0 deleted. The three existing tests are byte-identical. The module grows from 3 tests to 4.
- **Red, in the scratch copy `gut/`.**
  - Control on the unsabotaged copy first, to show the copy is faithful: `Ran 4 tests in 4.715s` / `OK`.
  - `validate_disposition = lambda **kw: []` appended (door 4847's gut): exit 1, `Ran 4 tests in 1.837s` / `FAILED (failures=5)`. The truth test stays `ok`. The five assertions:
    - `AssertionError: Lists differ: [] != ['LED1 ROW_CLAIM_MISMATCH [L-S1]']`
    - `… [] != ['LED1 STATE_MISMATCH [AC-9]']`
    - `… [] != ['LED1 IDS_MISMATCH']`, twice
    - `… [] != ['LED1 SOURCE_MISSING [4834]']`
    - The three artifact plants stay green under this sabotage; they are the loader's.
  - The loader byte pin replaced with `if False:`: `Ran 4 tests in 5.064s` / `FAILED (failures=3)`. The assertions:
    - `['LED1 SCHEMA [baseline]'] != ['LED1 BASELINE_MISMATCH [baseline]']`
    - `['LED1 SCHEMA [map]'] != […[map]]`
    - `['LED1 RENDER_MISMATCH'] != […[view]]`
  - `_refusals` returning before it calls the guard: `Ran 4 tests in 1.412s` / `FAILED (failures=8)`.
  - In all three sabotages the truth test passed, so the new test has signal in the doctrine's sense against each one.
  - Both copied files were restored and `cmp` exited 0 each time.
- **Green, on the worktree:** `env -C W PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_capability_ledger -v` gives `Ran 4 tests in 4.914s` / `OK`. The baseline at the tip before any edit was `Ran 3 tests in 1.478s` / `OK`.

## Unit 3: the comments
- **Checker, comment above IDS/IDS_PINNED.** It now says the pin covered 212 (the whole file at 7bd83e50) until the LED-1 integration advanced it to 320, and that it freezes the first `IDS_PINNED[0]` ids. Measured: 7bd83e50's id file has 212 lines and equals the first 212 lines here (`prefix equal True`). Their sha256 is `d32f7bb4…`, main's old pin. All 320 lines hash to `0aebd073…`.
- **Guard, comment above `APPROVED_INPUTS`.** It now describes the bound manifest: pinned by path, byte count and sha256; `ref` compared as a string and never resolved; `None` refused.
- **Guard, docstring.** It now says the guard is called by `CapabilityLedger._refusals`.
- **Comments only.** The check printed `api AST equal outside docstring: True` and `checker AST equal: True`. Module run: `Ran 4 tests in 4.610s` / `OK`.

## Unit 2: the binding
- **The code change.** `tools/ledger_disposition.py` is added to `check_source`'s fixed coverage list in `tools/stranger.py`, so coverage goes from 14 files to 15. It carries a `ponytail:` comment: the list is hand-kept rather than the bound tests' import closure.
- **The register change is prepared, not applied.** It is under `exchange/led2-guard-binding-2026-10-11/`. The postimage has 15 files:
  - 12 unchanged;
  - checker `66defa4a48d8d23fc601e9a13f521bb594e99bd91d7992b2ac23083b801d32d6` (was `dc209f8b…`);
  - new `tools/ledger_disposition.py` `b990539eb0d25c2663c0a5a054c054fdb30073edd678146a8120bde93a424d58`;
  - `tools/stranger.py` `400c897000ede2003f7282e730aa48dc83ef8c7c8c4d84e6a7a7bc6c2a688e8b` (was `e5bb2bbf…`);
  - `reviewed_base` and `required_ids` unchanged.
  - The serializer reproduces the current register byte for byte.
- **Checked against the tip:** every postimage digest equals the HEAD blob (`postimage files 15 mismatches vs HEAD blobs 0`).
- **HANDOFF.md** names every digest and the generating code. It says the register's application is the hand's act under ruling 194 once the founder's permission rule exists, citing `exchange/HANDOFF-2026-10-01-usage-limit-stop.md` ("his act, not yet made").
- **The expected refusal**, from one run of the frozen caller `python3 -B -c "from tools import stranger; stranger.check_source()"` from W's root on Python 3.14.3: exit 1, `packages.spine.tests.stranger_capture.Refused: source contract coverage changed`.
- **test_stranger on the branch** (at HEAD): exit 1, `Ran 34 tests in 1.363s` / `FAILED (errors=44)`.
  - All 44 errors end in that same Refused line.
  - They fall in 8 of 34 methods: 4 whole methods, among them `test_source_contract_matches_actual_capture_bindings`, plus 40 sub-tests of 4 others.
  - Nothing was weakened.
- **The cure, in the scratch copy `cure/` only:**
  - `git apply --check` and `git apply` of the forward diff both exited 0, and `cmp` against the postimage exited 0.
  - The positive caller printed `check_source OK; files bound: 15`.
  - test_stranger: `Ran 34 tests in 4.306s` / `OK`.
  - The inverse diff gave back sha256 `288e00212f35…`, the current register.
- **test_suite_integrity at HEAD:** `Ran 6 tests in 36.797s` / `OK`.
- **test_capability_ledger at HEAD:** `Ran 4 tests in 4.889s` / `OK`.
- **Other checks:**
  - Tree clean, with no `__pycache__`.
  - A scan of the added lines for absolute paths, emails, phone shapes, ⌁ and ⚑ found nothing (grep exit 1).
  - `git rev-parse …@{upstream}` printed `fatal: no upstream configured for branch 'claude/led2-guard-witness-4861'`.
  - No SQL was touched, so the tenancy guard was not owed.

## Not done, and why
- **Not pushed:** the brief says so.
- **`tools/stranger_sources.json` not edited:** the brief forbids it; only its postimage is prepared.
- **No `exchange/CHECKER_CHANGES.md` entry:** ruling 64(c)'s entry, naming the landing, its basis, the three doors by report path and the revert path, belongs to the landing hand.
- **Report file not saved:** the harness instruction above.
- **No full oracle, CI, Docker or Python 3.12:** forbidden or not provided. The runs above were on Python 3.14.3 only.

## Open concerns (for the orchestrator)
1. **This branch cannot land alone.** test_stranger and the frozen caller are red until the register is applied, so the register application has to be in the same landing, and that waits on ruling 194.
2. **The binding adds coupling.** Doors 4845 A2 and 4847 A4 showed that routine edits to the 25 pinned sources force an `APPROVED_INPUTS` re-pin; `PRESUMED_RULINGS.md` and `ARCHITECTURE.md` move often. Once the guard is bound, every such re-pin also changes a bound file, so it needs a register re-binding and the ruling-194 permission each time.
3. **The postimage goes stale** if the checker, the guard or `tools/stranger.py` changes before application, including any amendment to the LED composition underneath this branch. HANDOFF.md says to regenerate it if that happens.
4. **How the witness picks its rows.** It chooses its rows and source dynamically: row 0, the first RED row, and the first source in sorted order. If the ledger ever has no RED row, `next()` raises and the test ERRORs. It fails closed; it never passes.
5. **The witness covers 5 of the guard's 26 codes** (the count is from `CODES`). This ceiling is marked `ponytail:` in rule 25.
6. **Runtime.** The module's runtime rose from about 1.5 s to about 4.9 s.
7. **Left as they are:** the `_refusals` docstring still says "externally pinned", which door 4847 A2 calls an overstatement. It was outside Unit 3's list. Other unbound imports also remain (door 4847 A3).

## My slips, none of which changed any content
- The first baseline run used a pipe. I read its status from `pipestatus`, and later runs used no pipe.
- The first probe failed with `ModuleNotFoundError` from sys.path and was re-run with `PYTHONPATH`.
- One grep hit ugrep's complexity limit.
- `git add -N` touched the worktree index before the commit.
- A `find` for `__pycache__` listed directory names across the worktree, walled directories included. It read no file content and printed nothing.
- The scratch copies are left in place for any re-check.

## Revert
- **Append-only, on the branch:** `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/led2-guard-witness-4861" revert --no-edit 5394d7f0e3022df85c1394bbf85b1697bac66e2c 30436a3b5ad02057425808b56e622d3c6bc52ffd 3ce4f232a6eede1f7d4c35cc36aa31aeaf6b8230`.
- Nothing is pushed or merged, so simply not landing the branch also reverts it.
- **Branch sha pushed:** none. The local tip is `5394d7f0e3022df85c1394bbf85b1697bac66e2c`.

Files: `/Users/deepankerseth/Work/.libration-platform-worktrees/led2-guard-witness-4861/packages/spine/tests/test_capability_ledger.py`, `…/tools/stranger.py`, `…/tools/ledger_disposition.py`, `…/exchange/led2-guard-binding-2026-10-11/HANDOFF.md`
