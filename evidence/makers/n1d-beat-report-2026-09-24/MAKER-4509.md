*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# MAKER 4509: N1d — a refused beat keeps its counts, and a mid-loop refusal hides no earlier card's anchor

*(Section 1 was written before any product byte was touched; later sections were appended after the work.)*

## 1. Failure modes, enumerated before the code

The subject is every way a beat's report can lie or go silent when the chain organ's anchoring is refused. Base: `origin/main` @ `bd48f85cfc74c738025ea034ce17c809b64822db`.

- **F1. A card's seal is refused and the fold's counts are lost.** `fold_staging` commits, and then `sign` raises inside `checkpoint_card`. `_seal` raises, `organ()` records only the error, and `out["chain"]` is absent. The events the fold committed are never counted in any beat line. This is door 4465 A1, measured there as events going 0→1.
- **F2. The refusal is missing from `errors`.** A cure that catches inside `_seal` and returns the counts, but never surfaces the refusal sentence, would give `errors == {}` while a card stays unanchored. The beat would look clean.
- **F3. Card 1 is anchored and card 2 is refused, so card 1's anchor goes unreported.** Card 1's leaves and checkpoint committed in their own transaction, but the raise throws away `anchored: 1`.
- **F4. `organ()` records a report OR an error, never both.** Any organ that moves some rows and is then refused lies by omission, whichever side it keeps.
- **F5. An exception in `_seal` after a partial write.**
  - `_unanchored_cards`, or a driver error in card N's transaction, can fail after the fold and cards 1..N−1 have committed. Only card N's own transaction rolls back. This is the same loss as F1 and F3.
  - Examined and rejected as a cure target: `fold_staging` raising. It runs in one transaction that rolls back whole, so nothing moved, and an error with no counts is true.
- **F6. A refusal sentence carries a value it should not** (rulings 87 and 88: name the class and the cure, never the value).
  - `CalledProcessError`'s text is openssl's argv, which carries the authority directory (the operator's configured value) and temp paths (door 4465 A3).
  - A driver error's text can carry row values (DETAIL).
  - A `ValueError` subclass such as `UnicodeDecodeError` carries bytes.
  - Only two sentences on this path are worded by this repo: `sign`'s own fixed refusal, and `checkpoint_card`'s own, which names a record id.
- **F7. The beat line's counts disagree with the store after a refusal.**
  - `_log_beat` prints only what `out` carries. With no `out["chain"]`, the line omits the fold that the store holds.
  - Counts that include the refused card would claim a checkpoint the store does not have.
- **F8. The terminal organ also calls `_seal`, after a seal.**
  - Today, a refusal there drops the terminal's `resolved` count even though the cards were resolved. This is F1's shape in organ 10.
  - The cure itself creates two new ways to fail:
    - (i) If `_seal` returned the refusal instead of raising, the terminal would swallow it silently, because it ignores `_seal`'s return. An anchor would be refused and the beat would look clean.
    - (ii) If `_seal` raised a carrier the terminal did not catch, `organ("terminal")` would record the chain's counts under `terminal`.
- **F9. A retry beat (nothing new folded) is refused at its first card.** The report must still carry the refusal, and every count may be zero. No count may claim an anchor.
- **F10. Stop at the first refusal, versus continue.** Later cards are not attempted. They stay unanchored, and `_unanchored_cards` picks them up on a later beat. This is honest only if `anchored` equals exactly the cards that committed and the refusal is named.
- **F11. The terminal's own post-seal fold and anchor are never counted in any beat line, even on success.** This is outside the unit and existed before it. It is named here so the enumeration is complete; see §9.

## 2. Where it stands

- **Base:** `origin/main` @ `bd48f85cfc74c738025ea034ce17c809b64822db`, fetched at 2026-09-24 13:56 UTC. It carries #211 (U11h, U11e, U11e-b `c90e464b`, U11e-c) and T-1.
- **Commit:** `9968470eeeba913e8b256500f32f7a276d3bc5e2` on `claude/n1d-beat-report-4509`, one commit over the base. Pushed. `git ls-remote origin refs/heads/claude/n1d-beat-report-4509` → `9968470eeeba913e8b256500f32f7a276d3bc5e2`. No pull request was opened.
- **`origin/main` moved while I worked**, to `6a4ff229` (U2i, U11f-b, U11j and their evidence). None of those commits touches my three files.
  - I did not rebase or rewrite the branch. Instead, I cherry-picked it onto `6a4ff229` in a scratch worktree (§6).
  - Result: `rc=0 unmerged=0`, all three blobs identical, the five modules green, and `check_landing` clean on all five checks. The scratch worktree was then removed.
- **Worktree:** `~/Work/.libration-platform-worktrees/n1d-4509`. `git status --porcelain` → 0 lines.

## 3. A2: measured, already cured on the base, not touched

Driven by `scratchpad/4509/a2_measure.py`, run from the worktree root on the base bytes.

- The script boots `assemble_signer` over a copy of authority A, then copies `tsa.crt`, `tsa.key` and `ca.crt` from authority B over it. Output `a2_measure.out`, verbatim:
```
boot: ok
sign after whole swap: refused (ValueError: the pinned authority refused the token)
raw reply vs directory's NEW ca.crt: True
raw reply vs the boot's pin (good/ca.crt): False
sign.pin == good/ca.crt bytes: True
temp removed: True
```
- The swap is real: the new authority's reply verifies against the directory's new `ca.crt`. The `sign` built at boot still refuses it, against the pin read at boot.
- U11e-b (`c90e464b`, "the authority is pinned at boot and every token is checked against the pin") cured this. Its witness `test_a_WHOLE_other_authority_after_boot_stores_NOTHING_until_restored` is on the base. **Disposition: cured already; not touched.** The docstring sentence the door asked to tighten was also rewritten by U11e-b ("THE PIN IS READ ONCE, HERE, AT BOOT … door 4465 A2").

## 4. Files (`git diff --numstat bd48f85c..HEAD`; sha256 of the committed file, first 16 hex)

| File | + | − | lines | sha256 |
|---|---|---|---|---|
| `packages/spine/worker.py` | 49 | 10 | 2145 | `a76a23bc52fa958e` |
| `packages/spine/tests/test_worker_seams.py` | 85 | 18 | 497 | `c97867688d9f4637` |
| `packages/spine/tests/test_terminal_organ.py` | 44 | 1 | 608 | `086d46eb2319d240` |

- `git diff --stat origin/main...HEAD` (merge-base = the base) → `3 files changed, 178 insertions(+), 29 deletions(-)`.
- Of the test deletions, 15 are the re-indent of `_campus`'s body into its new `for` loop. The statements are unchanged apart from the indent.
- No deleted line carries ⌁ or ⚑ (`git diff | grep '^-' | grep -c '⌁\|⚑'` → 0).
- The added lines carry no `@`, `555`, `http`, `.edu` or `.com`, apart from one `@staticmethod`.

## 5. The cure (`worker.py`)

```python
class _Partial(Exception):          # moved SOME rows, then refused
    def __init__(self, report: dict, sentence: str):
        super().__init__(sentence); self.report = report

def _seal(conn, *, tenant_id, sign):
    report = {**fold_staging(...), "anchored": 0, "anchoring": "on"|"unconfigured"}
    if sign is None: return report
    # ponytail: stops at the first refusal (the authority's; every later card would meet it) …
    try:
        for card_id in _unanchored_cards(...):
            checkpoint_card(...); report["anchored"] += 1
    except Exception as exc:
        raise _Partial(report, f"ValueError: {exc}" if type(exc) is ValueError
                       else type(exc).__name__) from exc
    return report

# organ():   except _Partial as exc: out[name] = exc.report; out["errors"][name] = str(exc)
# _terminal: `out` is built first, then the post-seal `_seal`; on any exception
#            → raise _Partial(out, str(exc) if isinstance(exc, _Partial) else type(exc).__name__)
```

How each failure mode is handled:

- **F1, F3, F5 and F9: counts are kept.** `_Partial` carries what committed, and `organ()` records it.
- **F2 and F4: both are recorded.** `organ()` records the report and the error.
- **F6: no value in the sentence.** `sign`'s own fixed sentence is kept only for a plain `ValueError`. Every other refusal is named by its class alone, which is the boot's posture (`assemble_signer`: "the class only, never openssl's bytes"). As a side effect, this closes door 4465 A3 (openssl's argv in the beat log) on the beat path.
- **F8: the terminal.** Its own report and `resolved` count are kept, and the refusal lands in `errors["terminal"]`. It is never swallowed, and the chain's counts are never filed under `terminal`.
- **F10: stop at the first refusal.** This is a deliberate ceiling, marked with a `ponytail:` comment.
- **F7: the beat line.** It needed no product change: once `out` carries both, `_log_beat` prints both.
- **Docstrings.** `_seal` gains "A REFUSAL KEEPS WHAT MOVED". `beat` gains one sentence on `_Partial`.

## 6. Witnesses: red first, then green (`SPINE_TEST_WORKER=4509`, one module per process, `PYTHONDONTWRITEBYTECODE=1`)

The witnesses were written first and run on the base product bytes. At that point `git diff --quiet HEAD -- packages/spine/worker.py` → `worker.py = base`, so the cure was absent.

- **(a) One card's seal refused** (F1, F2, F7, F9). This is `_swapped_after_boot`, used by both `test_ANOTHER_signer_after_boot…` and `test_a_WHOLE_other_authority_after_boot…`.
  - The old `assertNotIn("chain", out)` is struck through in its comment, in the repo's `~~ ~~` style, and replaced by stronger checks:
    - `out["chain"] == {"sealed": 1, "quarantined": 0, "anchored": 0, "anchoring": "on"}`;
    - the logged beat line (`_log_beat`, read back as JSON through `assertLogs`) equals `out["chain"]` and `out["errors"]`;
    - `spine.events` count == the line's `sealed`.
  - It still asserts `anchored: 0`, so the old intent ("no count claims an anchor") is kept.
- **(b) Card 1 anchored, card 2 refused** (F3, F5, F10): new test `test_card_1_ANCHORED_card_2_REFUSED_card_1_STAYS_COUNTED`.
  - Setup: two cards, and a real refusal. The booted `sign` signs card 1, then the other authority's `tsa.crt` and `tsa.key` are swapped in, so card 2 is refused by the pin.
  - Asserts:
    - `errors == {"chain": "ValueError: the pinned authority refused the token"}`;
    - `chain == {sealed 2, anchored 1, …}`;
    - the one stored token verifies against the pin;
    - line == out == store;
    - once restored, the next beat reports `{sealed 0, anchored 1}` and the store holds 2 checkpoints.
- **(c) The terminal** (F6, F8): new test `test_the_ANCHOR_REFUSED_after_the_SEAL_keeps_RESOLVED_and_NAMES_it`.
  - Setup: a good boot over a copy of the authority, then `tsa.key` removed, which gives a real `CalledProcessError` in the post-seal anchor.
  - Asserts:
    - `errors == {"terminal": "CalledProcessError"}` and `terminal == {"resolved": 1, "held": []}`;
    - the card is `resolved` and no checkpoint was added;
    - once restored, the next beat's chain reports `{sealed 0, anchored 1}`.
- **The A2 measurement** is §3. It was cured already, so there is nothing to turn red.

**RED on the base bytes, verbatim:**
- `test_worker_seams`: `Ran 13 tests in 16.764s` / `FAILED (errors=3)`. All three are `KeyError: 'chain'`: the two swap tests and the mid-loop test. The mid-loop test first passed its `errors == {"chain": "ValueError: the pinned authority refused the token"}` assertion, so card 2 really was refused, and then card 1's anchor was not in the report.
- `test_terminal_organ`: `Ran 10 tests in 18.009s` / `FAILED (failures=1)`, with `AssertionError: {'terminal': "CalledProcessError: Command '['openssl',[344 chars] 1."} != {'terminal': 'CalledProcessError'}`. On the base the error carried openssl's argv (the temp authority's path), and the terminal's report was absent.

**GREEN on the commit, verbatim** (all in the worktree, in this order):

| Module | Result |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 15.644s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 25.536s` / `OK` |
| `test_worker_seams` | `Ran 13 tests in 16.605s` / `OK` (12 on the base, plus 1) |
| `test_terminal_organ` | `Ran 10 tests in 17.560s` / `OK` (9 on the base, plus 1) |
| `test_walk_join` | `Ran 1 test in 15.628s` / `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 16.402s` / `OK` |
| `test_living_loop` | `Ran 19 tests in 26.698s` / `OK` |

**On the moved main** (scratch cherry-pick onto `6a4ff229`, `rc=0 unmerged=0`, blobs identical):

| Module | Result |
|---|---|
| `test_worker_seams` | `Ran 13 tests in 17.032s` / `OK` |
| `test_terminal_organ` | `Ran 10 tests in 17.481s` / `OK` |
| `test_walk_join` | `Ran 1 test in 15.418s` / `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 16.617s` / `OK` |
| `test_living_loop` | `Ran 19 tests in 25.917s` / `OK` |

**`check_landing`:**
- Against the pinned base, `--base bd48f85c… --head HEAD`: `sealed set ✓ · append-only ✓ · trailers ✓ (9968470 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3) · digests ✓ · person-data ✓ clean over 178 added line(s) in 3 file(s)` → `check_landing: ✓ all five checks clean`.
- The literal command `--base origin/main --head HEAD`, in the worktree after `main` moved: `check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD.` This is ancestry only: the branch is on the base the brief pinned.
- The same literal command on the scratch cherry-pick over `6a4ff229` (throwaway local commit `ed77014c`, never pushed, removed with the worktree): `check_landing: ✓ all five checks clean`, with identical per-check lines.

## 7. Sabotages (each applied to the cured `worker.py`, run, then restored by copy; sha256 before and after `a76a23bc52fa958e…`)

| # | Sabotage | `test_worker_seams` | `test_terminal_organ` |
|---|---|---|---|
| S1 | **The swallow restored:** `organ` keeps `exc.report` and drops the error | `Ran 13 tests in 16.553s` / `FAILED (failures=3)`, 3× `AssertionError: {} != {'chain': 'ValueError: the pinned authority refused the token'}` | `Ran 10 tests in 20.038s` / `FAILED (failures=1)`, `AssertionError: {} != {'terminal': 'CalledProcessError'}` |
| S2 | **The counts dropped:** `organ` records the error only (the old either/or) | `Ran 13 tests in 16.998s` / `FAILED (errors=3)`, 3× `KeyError: 'chain'` | `Ran 10 tests in 17.465s` / `FAILED (errors=1)`, `KeyError: 'terminal'` |
| S3 | The terminal swallows its post-seal refusal (`pass`) | `Ran 13 tests in 16.620s` / `OK` | `Ran 10 tests in 17.587s` / `FAILED (failures=1)`, `AssertionError: {} != {'terminal': 'CalledProcessError'}` |
| S4 | The value back in the sentence (`f"{type}: {exc}"` for every class) | `Ran 13 tests in 17.244s` / `OK` | `Ran 10 tests in 17.955s` / `FAILED (failures=1)`, `AssertionError: {'terminal': "CalledProcessError: Command '['openssl',[344 chars] 1."} != {'terminal': 'CalledProcessError'}` |
| S5 | The mid-loop anchor forgotten (`{**report, "anchored": 0}`) | `Ran 13 tests in 17.039s` / `FAILED (failures=1)`, `AssertionError: {'sealed': 2, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'} != {'sealed': 2, 'quarantined': 0, 'anchored': 1, 'anchoring': 'on'}` | `Ran 10 tests in 18.215s` / `OK` |

Every cure has a sabotage that turns its witness red. The diffs are in `scratchpad/4509/S*.diff.full` and the runs in `scratchpad/4509/S*_test_*.txt`. After the last restore, `git status --porcelain` → 0 lines, and the commit was made from the restored bytes.

## 8. Beyond the brief

- **F8, the terminal organ.** The brief named only `_seal`. The terminal also calls `_seal`, so a cure confined to `_seal` would have created two ways to fail: a swallowed refusal, or the chain's counts filed under `terminal`. On the base, the terminal already dropped `resolved` for cards that were resolved. It is cured and witnessed (c), and S3 turns it red.
- **Door 4465 A3 on the beat path.** openssl's argv no longer reaches `errors["chain"]` or `errors["terminal"]`; only the class is named. This follows from the brief's "no refusal sentence carries a caller's value".
- **The literal `check_landing`** was re-run on a cherry-pick onto the moved `main`, together with the modules.

## 9. Not done, and why; problems outside the unit

- **Not done: stop at the first refusal, versus skip and continue (F10).** I kept stop-at-first as a marked ceiling: every refusal measured comes from the authority, and continuing would cost one openssl run per remaining card. A card-shaped refusal is not reachable today, because `checkpoint_card`'s own `ValueError` needs a card with no folded events, and `_unanchored_cards` excludes those.
- **Not done: the doctrine §1 (S2) end-to-end sweep of each sabotage.** It is not asked of a maker, and I did not run it.
- **Outside the unit: the terminal's post-seal fold and anchor are never counted, even on success (F11).** It existed before this unit. Each resolved card adds events and a checkpoint to the store that no beat line counts. Fixing it changes the terminal report's shape, which 5 tests pin as exact dicts (`{"resolved": 1, "held": []}`). I recommend a separate unit.
- **Outside the unit: organ exceptions other than `_Partial` still carry `str(exc)`.** `organ()`'s generic branch still records `f"{type}: {exc}"` for every other organ. This unit does not change that.
- **Not established: a real `TimeoutExpired` from a hung openssl.** Code reading says its class is recorded the same way.
- **Not run:** the full oracle, `land.sh`, `crucible/boot.sh` and `test_fictional_register.py`. They are outside the brief.

## 10. Walls and housekeeping

- **Walled paths:** I opened no walled path, `.env` or vault path. My greps were confined to `packages` with the walled paths excluded.
- **Network:** git only (fetch and push).
- **Scratch files:** all under `scratchpad/4509/`.
- **Container:** `spine-intake-test-pg-4509` is absent at the end. `docker ps -a --filter name=spine-intake-test-pg-4509` → 0, and `docker rm -f -v` was issued.
- **Temp directories:** `libration-terminal-keyloss-*`, `libration-seams-*` and `libration-4509-*` → 0 remain.
- **Scratch worktree:** `scratchpad/4509/onmain` was removed (`git worktree list | grep -c 4509/onmain` → 0).
- **Other walls:** no `pkill`, no `&`, and no agents spawned.
- **Revert:** `git revert 9968470eeeba913e8b256500f32f7a276d3bc5e2`. This restores all three files; A2 is untouched either way.

Cost: this worker only, about 170k tokens (0 agents; 36 test-module processes: 2 red, 7 green, 10 sabotage, 5 on the moved main, plus 12 pre-cure and landing checks folded into those counts; 1 scratch measurement script).
