# DOOR-LED2-c: the second door under ruling 123 over `claude/led2-guard-witness-4861` (worker 4869)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Subject.** Tip `5394d7f0e3022df85c1394bbf85b1697bac66e2c`. It has three commits (`3ce4f232a` witness, `30436a3b5` comments, `5394d7f0e` binding) on the LED-1 composition `73280ee01b5bd9be2d0af9a5387afb13b1c7ef6e`. Worktree W = `/Users/deepankerseth/Work/.libration-platform-worktrees/led2-guard-witness-4861`. I built none of it.
**Clock.** `date` printed `Sun Oct 11 04:05:24 IST 2026` at the start and `04:10:46 IST` at the last check.
**What I wrote.** Nothing in W. `git -C W status --short` printed nothing at the end, `--ignored` on `packages tools verifier` printed nothing, and `find … -name __pycache__` found nothing. Scratch is `…/scratchpad/4869/`: scripts `pins.py`, `astcmp.py`, `cs_ast.py`, `runin.py`, `drive_witness.py`, `codes.py`, and a `cure/` copy made with `git archive` of the tip. That archive left out `sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`; a `tar -tf … | grep -c` over those patterns printed `0`. I opened no walled path, and none of my `git grep` runs printed a walled line.

## Answer: NO. The change binds no unreviewed bytes and weakens nothing in the instrument.

### (a) Every byte the postimage would pin

Script `pins.py`. For each file I took the 73280ee0 blob, applied `git diff 73280ee0 5394d7f0e` to it with `patch -p1` (rc 0), and hashed the result:

| Pinned file | 73280ee0 sha (who reviewed it) | base + branch diff | = postimage | = tip blob | = W file |
|---|---|---|---|---|---|
| `packages/spine/tests/test_capability_ledger.py` | `dc209f8b`: LED-1 doors (DOOR-LED-b §A.1) | `66defa4a48d8d23fc601e9a13f521bb594e99bd91d7992b2ac23083b801d32d6` | True | True | True |
| `tools/ledger_disposition.py` | `3e62511b`: LED-1 doors (DOOR-LED-b §A.2) | `b990539eb0d25c2663c0a5a054c054fdb30073edd678146a8120bde93a424d58` | True | True | True |
| `tools/stranger.py` | `e5bb2bbf`, the same as main `a2eed0dfb`, so landed bytes | `400c897000ede2003f7282e730aa48dc83ef8c7c8c4d84e6a7a7bc6c2a688e8b` | True | True | True |

**Each pinned file is LED-1 or main bytes plus only this branch's three disclosed commits.** No fourth source of bytes exists.

**The postimage against the current register** (`pins.py`):
- `top keys equal: True`, `reviewed_base equal: True`, `required_ids equal (order too): True 6`.
- `added keys: ['tools/ledger_disposition.py'] removed keys: []`.
- `unchanged entries: 12`, `changed: ['…test_capability_ledger.py', 'tools/stranger.py']`.
- `12 unchanged entry lines byte-equal: True`.
- `postimage digests != TIP files: []`, which means all 15 of its digests equal the tip's files.

**Plain `diff` of the register and the postimage** differs only at `16c16` (the checker) and `24c24,25` (stranger.py, plus the added guard line). Every other line is byte-identical, commas included.

**The forward and inverse diffs, in scratch:**
- register + `REGISTER.forward.diff` → `cmp` against `REGISTER-POSTIMAGE.json` rc 0;
- then + `REGISTER.inverse.diff` → `cmp` against the current register rc 0.
- The postimage's sha256 is `6802d3fdd25b3b10…`.
- The register is unchanged by the branch: its tip blob equals the 73280ee0 blob, `288e0021`.

### (b) The witness commit binds no new artifact
- `git diff --name-only 73280ee0 3ce4f232a` printed only `packages/spine/tests/test_capability_ledger.py`.
- `astcmp.py` on that commit: `removed [] added ['CapabilityLedger.test_the_SELF_CHECK_every_planted_LED1_lie_is_refused_by_code'] changed []`, with 93 units before and 94 after.
- The new test (`test_capability_ledger.py:1265–1335`) reads only data that already exists and was reviewed: `LEDGER`, `IDS` and `disposition.APPROVED_INPUTS`. It adds no pin, fixture, data file or id list.
- `git diff --name-only 73280ee0 5394d7f0e -- tools/stranger_sources.json exchange/CAPABILITY_LEDGER.md exchange/CAPABILITY_LEDGER_IDS.txt exchange/CHECKER_CHANGES.md packages/spine/tests/stranger_capture.py` printed nothing, rc 0.
- The four new files under `exchange/led2-guard-binding-2026-10-11/` are not in the register and are pinned by nothing.

### (c) The comment commit changes comments and docstrings only
- `astcmp.py` on `3ce4f232a..30436a3b5`:
  - checker: `AST equal incl docstrings True`;
  - guard: `AST equal incl docstrings False; equal with docstrings stripped True`. The one difference is the module docstring (`tools/ledger_disposition.py:1–2`). The comment at `:20–22` is not in the AST.
- Nothing reads that docstring at run time:
  - the checker's docstring reader `_symbol` (`test_capability_ledger.py:502–509`) reads a module's `__doc__` only for modules the ledger names;
  - `grep -c ledger_disposition exchange/CAPABILITY_LEDGER.md` printed `0`.

### Weakening: none found
- **Whole branch, docstrings stripped** (`astcmp.py`):
  - checker: one unit added, none removed or changed;
  - guard: `removed [] added [] changed []`;
  - `tools/stranger.py`: `changed ['check_source']` only.
- **`check_source` gains exactly one element and nothing else.** `cs_ast.py` printed `elements removed from TIP sets: 1` and `check_source(TIP minus that element) AST == check_source(BASE): True`. The element is `tools/stranger.py:146`.
  - Coverage is still compared by equality (`:149`) and every file by digest (`:152`), so the function now binds 15 files instead of 14 and compares everything it compared before.
- **The witness cannot pass without exercising `_refusals`.**
  - Each of its 9 sub-tests calls `self._refusals(ledger, id_text)` (`:1329`) inside `subTest` with `_read_fixed` patched (`:1327`).
  - Each asserts exact equality with the expected list (`:1331`). Only the control expects `[]`.
  - If `APPROVED_INPUTS` is absent the test errors at `inputs["sources"]`; it does not pass.
  - **Driven in scratch** (`drive_witness.py`): the incumbent `check` was silenced and the guard was real.
    - control: `ok=True`, with `guard loader calls during control: 9`;
    - validator gutted: `failures=5`;
    - `_refusals` not calling the guard: `failures=8`;
    - `format_refusal` emitting nothing LED1-shaped: `failures=8`.
- **Runs in W**, with cwd set by `runin.py` and `PYTHONDONTWRITEBYTECODE=1`, on Python 3.14.3:
  - `test_capability_ledger -v`: `Ran 4 tests in 4.787s` / `OK`.
  - `test_suite_integrity`: `Ran 6 tests in 37.178s` / `OK`.
  - `test_stranger` at HEAD: `Ran 34 tests in 1.510s` / `FAILED (errors=44)`. My tally parsed every error block: `block kinds: {'ERROR': 44}`, and all 44 end in `packages.spine.tests.stranger_capture.Refused: source contract coverage changed`.
  - The frozen positive caller in W exits 1 with that same line.
  - **So the coverage change is the only cause of the red.**
- **The cure, in scratch `cure/` with the forward diff applied:**
  - the frozen caller (`POSITIVE-CHECK-SOURCE-CALLER.md:8`, run verbatim) printed `check_source OK; files bound: 15`, rc 0;
  - `test_stranger`: `Ran 34 tests in 4.331s` / `OK`.

## BLOCKING
**None.**

## Advisory
- **A1. This NO covers exactly tip `5394d7f0e` and the postimage `6802d3fd`.**
  - The postimage pins the witness's own bytes (`66defa4a`). Doors 4867 and 4868 are reviewing those deltas in parallel.
  - If either door's cure changes the checker, the guard or `tools/stranger.py`, all three pins move, the postimage goes stale, and this answer does not carry over.
- **A2. The branch cannot land without the register application.**
  - At HEAD, `test_stranger` (44 errors) and the frozen caller are red by construction. They fail closed, so this is not a weakening.
  - The application is a separate act. The maker ties it to ruling 194 (M-LED2-report:87, :114). I did not verify that ruling's status.
- **A3. The witness plants 5 of the guard's 26 codes.**
  - `codes.py` printed `frozenset 26`. Rule 25's `ponytail:` line says so (`test_capability_ledger.py:128–142`).
  - The rows it picks are dynamic: row 0, the first RED row, the first source in sorted order. A ledger with no RED row makes `next()` raise, so the test errors and does not pass.
- **A4. `reviewed_base` stays the historical label `ac26388c`.**
  - This follows prior practice (`evidence/doors/stranger-binding-2026-09-30/BYPASS-4704.md:98–100`).
  - The whole contract, including that field, flows into replay provenance.
- **A5. The coverage list is still hand-kept.** The `ponytail:` comment at `tools/stranger.py:147–148` says so, and other unbound imports remain. This change narrows that gap and widens nothing.
- **A6. Two slips of mine, disclosed. Neither changed any content.**
  - My first run of `test_capability_ledger` ran in the orchestrator's worktree, not W, because the Bash cwd reset. It printed `Ran 3 tests … OK` on main's bytes and is not counted. That worktree's `git status --short` was unchanged afterwards. Every later run set cwd explicitly.
  - In `cure/`, which has no `.git`, `test_capability_ledger` gave `FAILED (failures=4)`. The incumbent's rule 12 refuses evidence that `git ls-files` cannot list. That is an artifact of the scratch copy; the witness test passed there. The ledger checker's verdict is the W run above.

## Could not verify
- The full oracle, CI, Python 3.12 and Docker were not run (forbidden or not provided). Every run here was on Python 3.14.3 only.
- What doors 4867 and 4868 conclude. I did not re-check that the LED-1 base's reviewers are distinct agents; I relied on DOOR-LED-b's re-hashed records for the `dc209f8b` and `3e62511b` reviews.
- Ruling 194 and the permission state for applying the register.
- Whether anything is on a remote (no fetch).

**Report file:** not saved. The harness instructs sub-agents not to write report `.md` files, and that outranks the brief's "also try". This text is the report; please save it verbatim to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/led/DOOR-LED2-c-ruling123.md`.

SAFE
