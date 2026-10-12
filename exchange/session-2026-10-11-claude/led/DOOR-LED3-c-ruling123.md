# DOOR-LED3-c: second door under ruling 123 over `claude/led3-shadow-refusal-4873` (worker 4886)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Subject.** Tip `b51c980b42ba5fc1ce6d0d0cdfbce445c9e74a90`: two commits (`fe04c1db7`, `b51c980b4`) on LED-2's tip `5394d7f0e`. Worktree W = `/Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873`. I built none of it.
**Clock.** `date` printed `Sun Oct 11 04:46:26 IST 2026` at the start and `04:55:53 IST` at the last check.
**What I wrote.** Nothing in W. `git -C W status --porcelain --ignored` printed nothing before my runs and nothing after them, and `find … -name __pycache__` found nothing. Scratch is `…/scratchpad/4886/`. I made `git archive` copies of `b51c980b4` and `5394d7f0e`; a `tar -tf … | grep -c` over the walled patterns printed `0` for both. I opened no walled path.

## Answer: YES

**Binding: no unreviewed bytes.** That half is clean.

**Weakening: yes.** `check_source` gets stronger. But the oracle loses its only witness of the digest refusal (B1, below).

### Bind unreviewed bytes: none found
**(a) Pins** (script `pins.py`; `patch -p1` rc 0):
- **`tools/stranger.py`:** 5394d7f0's blob `400c8970…` plus the branch diff gives `15656906308e3c534d535de5ecd49f1a892cc7b3d9c4d9e16152f84b763cfc92`. It equals the postimage (`True`), the HEAD blob (`True`) and the W file (`True`).
- **The checker `66defa4a…` and the guard `b990539e…`:** each equals LED-2's postimage, the HEAD blob, the 5394d7f0 blob and W (`True` ×4 for each).
- **Against the current register `288e0021…`:**
  - `top keys equal True`, `reviewed_base equal True` (`ac26388c…`), `required_ids equal (order) True 6`;
  - `added ['tools/ledger_disposition.py'] removed [] unchanged 12`;
  - `postimage digests != TIP files []` (15 files).
- **Plain `diff`:**
  - LED-2's postimage (`6802d3fd…`, unchanged base→tip) against LED-3's (`abda5c06…`) differs only at `25c25`, the `tools/stranger.py` value.
  - The register against LED-3's postimage differs only at `16c16` and `24c24,25`.
- **Forward and inverse diffs** on a scratch copy of the register:
  - `apply --check` rc 0, `apply` rc 0;
  - `cmp` against the postimage rc 0;
  - the inverse diff rc 0, and the result hashes back to `288e00212f35…`.

**(b) The new test binds nothing.**
- It reads the bound names from the register at run time (`packages/spine/tests/test_stranger.py:356`).
- It plants files only in `self.root/tree`. That is a `TemporaryDirectory` with cleanup (`:18–21`).
- It pins no digest and no fixture.
- The extension suffix is computed at run time (`importlib.machinery.EXTENSION_SUFFIXES[0]`, `:370`).
- Its literals are refusal strings and plant names (`:369–381`).

**(c) Files touched** (`sealed.py`):
- The changed files are the 4 under `exchange/led3-shadow-refusal-2026-10-11/`, plus `test_stranger.py` and `tools/stranger.py`.
- `changed ∩ SEALED []` (the 12-entry list at `tools/session.py:108`).
- `changed ∩ postimage bound ['tools/stranger.py']`. `test_stranger.py` is not bound.

### Weaken the instrument
**`check_source` on its own: strengthened.** Script `astcmp.py`:
- `tools/stranger.py`: `removed [] added [import importlib.util] changed ['check_source']`.
- Inside `check_source`: `BEFORE[:-1] == AFTER[:k] True` and `BEFORE[-1] == AFTER[-1] (return) True`.
- It inserts 3 statements (`:160`, `:161`, `:163`). They contain no return, pass, continue, break or try.
- Their only effects are two `raise capture.Refused(...)`.

**The verifier exemption (`:163`) weakens nothing.**
- The coverage clause still requires the verifier in the register (`:145`, `:150`).
- The digest loop `:152–154` iterates every entry of `sources`, the verifier included. Its digest check is untouched.
- The new origin loop never covered the verifier before, so exempting it there removes nothing.
- Every loader of the verifier I found loads it by path. A `git grep` for `import verifier`/`from verifier` printed nothing.

**`test_stranger`:**
- `removed []`, and only the one test was added.
- Assertion calls went from 99 to 103. `methods with changed counts {}`.

**Runs** (Python 3.14.3, `PYTHONDONTWRITEBYTECODE=1`, cwd set by `runin.py`):
- In the scratch copy at the tip with LED-3's forward diff applied (`cmp` rc 0):
  - `test_stranger`: `Ran 35 tests in 5.495s` / `OK`;
  - the new test alone, verbose: `Ran 1 test` / `OK` (not skipped);
  - the frozen caller (`POSITIVE-CHECK-SOURCE-CALLER.md:8`, run verbatim): `check_source OK; files bound: 15`, rc 0.
- In W:
  - `test_stranger_namespace`: `Ran 14 tests in 0.014s` / `OK`;
  - `test_stranger_ceremony`: `Ran 14 tests in 65.207s` / `OK`;
  - `test_suite_integrity`: `Ran 6 tests in 43.380s` / `OK`;
  - `test_capability_ledger`: `Ran 4 tests in 6.270s` / `OK`.

## BLOCKING

**B1. LED-3 masks the oracle's only witness of the digest refusal.** The witness is `test_source_drift_and_loader_error_refuse_before_execution` (`test_stranger.py:419–429`). It copies the bound files into a clone root and writes a drift into `test_journey_1_member_reports.py`. Then it asserts only `assertRaises(capture.Refused)` with no message (`:428–429`).

The new origin clause (`tools/stranger.py:163–167`) compares `find_spec`'s origin, which is the import root, with `root/name`. A clone root therefore always refuses as "shadowed", whatever its digests say. So the assertion now passes whether or not the digest clause (`:154`) exists.

I sabotaged both trees the same way (`sabotage.py`: `:154`'s `raise` replaced by `pass`):
- **LED-2 base**, `5394d7f0e` with LED-2's register applied (`cmp` rc 0): `test_stranger` gives `Ran 34 tests` / `FAILED (failures=1)`. The failure is `test_source_drift…`, with `AssertionError: Refused not raised`.
- **LED-3 tip**, `b51c980b4` with LED-3's register applied: `test_stranger` gives `Ran 35 tests in 4.994s` / `OK`, and `test_stranger_ceremony` gives `Ran 14 tests in 60.020s` / `OK`.

**Mechanism** (`probe.py`, which reproduces the test's clone):
- tip, sabotaged: `Refused: source is shadowed: packages/spine/tests/__init__.py`;
- tip, intact: `Refused: source differs from reviewed contract: …test_journey_1_member_reports.py`;
- base, sabotaged: `NO REFUSAL`.

**No other witness exists.** `git grep` shows `check_source` called only from `test_stranger.py` and `tools/stranger_ceremony.py:91`. No test asserts the message `source differs`, and no `evals/` row references `tools/stranger.py`.

**Consequence:** after LED-3, a later edit that disables the digest binding, the clause that makes a binding mean "reviewed bytes", goes green on every suite I ran. That is a weakening of the instrument.

**Cure** (for the orchestrator to dispatch; I commission nothing). Either:
1. assert the message at `:428`: `source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`; or
2. run the clone check in a child that imports from the clone, as the new test's caller does (`:365–366`).

Either cure touches only `test_stranger.py`, which is unbound, so no pin moves and the postimage `abda5c06` stays valid. Its witness is this same sabotage turning red at the tip.

## Advisory
- **A1. The binding half of this answer covers exactly tip `b51c980b4` and postimage `abda5c06…`.** Any change to `tools/stranger.py` moves its pin and makes the postimage stale.
- **A2. "Current register" means LED-1's, not main's.**
  - Main `a2eed0dfb`'s register is `5ad0f492…`. It differs at `test_capability_ledger.py` (`ae3e9fed…` against `dc209f8b…`), which was re-bound by `73280ee01`.
  - LED-3's forward diff applies to `288e0021…` only, so the stack order matters (maker's concern 3).
- **A3. The witness hard-codes `tools/ledger_disposition.py` as its plant target** (`test_stranger.py:370–374`).
  - It pins no digest.
  - If the guard were ever unbound, those subtests would fail closed.
- **A4. Routes the maker names remain open:** `__pycache__` poisoning, a `tools/<stdlib>.py` shadow, the unbound `packages/__init__.py` and `packages/spine/__init__.py`, and `sys.modules`/`.pth` injection. The `.resolve()` sub-clause has no witness (M-LED3-report:85). LED-3 narrows these gaps and widens none.
  - `find_spec` executes no new code. It runs after the digest loop, and its parents are already imported at `tools/stranger.py:26–28`.
- **A5. The root-semantics change (maker's concern 1) is the mechanism behind B1.** It fails closed for production, but it can stand in for any refusal a test expects from `check_source(other_root)`.
- **A6. Disclosure.** The sabotage and probe runs go beyond the brief's list of checks. I ran them in scratch only, to establish B1 rather than assert it.

## Could not verify
- The full oracle, CI, Python 3.12, Linux and Docker were not run (forbidden or not provided).
- I did not run `test_suite_integrity` or `test_capability_ledger` on the sabotaged tree. `git grep` shows neither calls `check_source`.
- I did not re-run W's unapplied state, which is red by construction (that rests on the maker's report).
- Ruling 194's status, and the conclusions of the other LED-3 doors.
- Anything on a remote (no fetch).
- **The report file was not saved.** The harness tells sub-agents not to write report `.md` files, and that outranks the brief's "also try". Please save this text verbatim to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/led/DOOR-LED3-c-ruling123.md`.

REFUSED
