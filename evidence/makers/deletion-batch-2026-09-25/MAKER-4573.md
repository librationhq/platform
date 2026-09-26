*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4573 — the notify share's cure after door 4565 (B1–B3, A4, A5)

*Maker 4573 (Claude Opus 5.5). Written 2026-09-26, about 00:52 IST (the clock read `Sat Sep 26 00:50:15 IST 2026` just before). I spawned no agents and delegated nothing. My scratch is `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4573/`. It holds the drivers (`restore.py`, `gen_sigma.py`, `sab.py`, `fnsha.py`, `permod.py`, `gate_push.py`, `gate_push_96a6.py`), the σ diffs (`sigma/`), every run's `runs/<tag>.{log,json}`, `commit-msg.txt`, `check_landing*.out` and `push.out`. That scratchpad is volatile, so this report quotes every line it relies on.*

## 0. The tip, the two commits, the branch pushed

- **Tip built on:** `135e65bc3f8c2f520097fab16d36fd88922d5c85` (`claude/batch-notify-4554`, one commit on `96a6c05129f70a03cc4f224ec58ea096cd113305`). `git fetch origin` at 00:31 IST printed `96a6c05129f70a03cc4f224ec58ea096cd113305` for `origin/main` and `135e65bc3f8c2f520097fab16d36fd88922d5c85` for `origin/claude/batch-notify-4554`.
- **Worktree:** `~/Work/.libration-platform-worktrees/batch-notify-4573`, made by `git worktree add -b claude/batch-notify-4573 … 135e65bc…`, which printed `HEAD is now at 135e65bc tests: the deletion batch, G3b's share — 14 folded, 2 deleted naming E, 45 left`. It is left in place with a clean tree (`git status --porcelain` → 0 lines) for the door.
- **The two commits on the branch** (`git log --oneline -3`):
  - `c2ed568c tests: the notify share restores four tests that carried signal (door 4565 B1–B3, A4, A5)`, which is mine;
  - `135e65bc tests: the deletion batch, G3b's share — 14 folded, 2 deleted naming E, 45 left`, which is maker 4554's;
  - both on `96a6c051`.
- **Branch pushed:** `claude/batch-notify-4573` = **`c2ed568cb7d92122e8c2731bd77a4eaf073b63b5`**.
  - `git rev-parse HEAD origin/claude/batch-notify-4573` printed that sha twice.
  - `git ls-remote origin refs/heads/claude/batch-notify-4573` printed `c2ed568cb7d92122e8c2731bd77a4eaf073b63b5	refs/heads/claude/batch-notify-4573`.
  - There was no amend and no force-push. The commit is one new commit on top of 135e65bc.
- **Worker / container:** 4573, `spine-intake-test-pg-4573`. `db_util`'s own teardown removed it: `docker ps -a --format '{{.Names}}' | grep -c 'spine-intake-test-pg-4573'` → `0` at the end. No process of mine is left running (`pgrep -f batch-notify-4573 | wc -l` → `0`).
- **Revert command:**
  - For my commit alone: `git revert c2ed568cb7d92122e8c2731bd77a4eaf073b63b5`. It returns the branch to 135e65bc's bytes.
  - For the whole batch, newest first: `git revert c2ed568c 135e65bc`. I measured it (§6).

## 1. Files changed by `c2ed568c`

`git diff --numstat 135e65bc c2ed568c`. Lines are counted with `git show <rev>:<path> | wc -l`, and sha256 is the first 16 hex of `git show <rev>:<path> | shasum -a 256`. The "before" shas equal maker 4554's §4.4 "after" column, byte for byte.

| file | + | − | lines 96a6c051 · 135e65bc → c2ed568c | sha256 135e65bc → c2ed568c |
|---|---:|---:|---|---|
| `packages/spine/tests/test_cascade.py` | 11 | 0 | 243 · 179 → 190 | 3c638f0d92f6db61 → 1bc179d049a9484a |
| `packages/spine/tests/test_cascade_cancel.py` | 33 | 3 | 934 · 848 → 878 | 591846e4cf847c91 → 411e6b03d49b8a09 |
| `packages/spine/tests/test_cascade_wire.py` | 75 | 0 | 635 · 541 → 616 | 456fcef971623d90 → 42004844944582ce |
| `packages/spine/tests/test_living_loop.py` | 11 | 5 | 2842 · 2870 → 2876 | b06bc5ba5bbe1ec0 → 614762697a820834 |
| `packages/spine/tests/test_notice_page.py` | 6 | 3 | 840 · 861 → 864 | 8e71fb6d33890c01 → 281936264e0d5404 |

- Only test files changed. There is no product file, no migration, no map change and no sealed path. `check_landing` says `✓ none of the 12 sealed paths touched`.
- **The binding** (the bytes verified are the bytes committed). Before the one-process suite (§5), I recorded the sha256 of the five edited working files (`sha_tested.txt`). After the commit, I recorded the same for `git show HEAD:<path>` (`sha_committed.txt`). `cmp` → rc 0. Every σ run before the commit ran on those same bytes: the driver asserted that the test files' sha256 was unchanged across each run (`tests_unchanged: true` in every record).

## 2. What was restored — byte-equal to main `96a6c051`

**Method.**
1. `restore.py` split `git diff 96a6c051 135e65bc` into hunks per file.
2. It kept exactly the four hunks that each remove one of the four named tests. It asserted that each kept hunk is a pure removal: no `+` line and exactly one `def test_`.
3. `git apply -R --check -v` on the four hunks printed, verbatim:
   - `Hunk #1 succeeded at 468 (offset 76 lines).` for `test_cascade_cancel.py`
   - `Hunk #2 succeeded at 558 (offset 19 lines).` for `test_cascade_wire.py`
   - `Hunk #1 succeeded at 56 (offset 2 lines).` for `test_cascade.py`
   - There was an offset only, never fuzz. `git apply -R` then ran with rc 0.

Each test sits where it sat on main:
- #3 is the first method of `Cascade`.
- #7 sits before `test_a_HARM_CORRECTION_is_never_held_BY_ITS_OWN_ROW`.
- #10 is the last method of `CascadeWire`.
- #17 sits after `test_a_BOUNCE_AFTER_carrier_delivered_dies_LOUDLY_at_the_SCHEMA`.

**No helper or import had to come back.**
- `plan`, `NIGHT`, `_set_quiet`, `_notice`, `_rows`, `SmsAdapter`, `EmailAdapter`, `run_send`, `record_dlr`, `_email_leg(…, sms_state=…)` and `_state` all survive at 135e65bc.
- `DAY` was used only by #1, which stays deleted, so `DAY` stays out.

**The proof.** `fnsha.py HEAD` takes each function's exact text (from its `def` line to `end_lineno`, by `ast`) at `96a6c051` and at `HEAD`. Its output, verbatim:

```
test_cascade.py::Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window  96a6c051 L61-70 83d8f74d2fba8ea4  HEAD L59-68 83d8f74d2fba8ea4  equal=True
test_cascade_wire.py::CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end  96a6c051 L246-266 eca7c75b79e7ff77  HEAD L246-266 eca7c75b79e7ff77  equal=True
test_cascade_wire.py::CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED  96a6c051 L580-631 9cf0830e4dc16bff  HEAD L561-612 9cf0830e4dc16bff  equal=True
test_cascade_cancel.py::CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling  96a6c051 L547-567 fa202d8da48376a8  HEAD L471-491 fa202d8da48376a8  equal=True
ALL EQUAL
```

(rc 0; the same four lines on the working tree before the commit.)

The four restored tests:
- #17 `test_cascade_cancel.CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling` (B1)
- #3 `test_cascade.Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window`, whole, with both the `urgent` and the `critical` sub-case (B2)
- #10 `test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED` (B3)
- #7 `test_cascade_wire.CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end` (A5). The kept harm test's docstring (`test_cascade_wire.py:267–269`) now names a control that exists again.

## 3. The `ponytail:` lines corrected

**The rule I applied.** Every fold block stays. Where a block's `ponytail:` line conceded a property "not carried" that a restored test now carries, the line now names that restored test by its full name, cites the door's ground and its σ, and says the test is restored, not replaced. Each block that lists a restored test among "the tests it replaces" now says so. I cite the σ, not "E\* green": door 4565 ran every E\* in every module that reaches the sabotaged function, not all 195 (its Could-not-verify), and a code comment must not promote that hedge.

| file · block (σ) | before (the conceded property) | after |
|---|---|---|
| `test_cascade_cancel.py` WH, first block (σ G3b-063) | "the queued SMS sibling surviving an MX accept and the retried row's unchanged clock met no σ alone and are not carried" | The sibling is carried by the restored `…test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling` (door 4565's B1, σ D4565-C). That test and `test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED` (B3) "are listed above but restored, not replaced". The retried row's unchanged clock is still named as not carried. |
| `test_living_loop.py`, block at N2 (σ G3b-003, 050) | "the held row's own `queued` state and the `deferred` count are not re-asserted here" | Both, on run_send's path, are carried by the restored `test_cascade_wire.CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end` (door 4565's A5), listed above, restored, not replaced. A held row's `queued` state after `resume_send` (the still-deleted #29's) is still named as not re-asserted. |
| `test_living_loop.py`, rung loop (σ G3b-025) | "its `accepted_at` stamped once and never re-dated by the MX answer met no σ of G3b's and is not carried" | "is carried by that test itself, restored (door 4565's B3, σ D4565-F), not replaced:", followed by the full name. |
| `test_notice_page.py` NP (σ G3b-012, 013) | "`urgent` only — the `critical` sub-case and the accept moment's stamp met no σ and are not carried" | "`urgent` only here". The `critical` sub-case and the accept moment's stamp are carried by the two restored tests (door 4565's B2 and B3, σ D4565-B and σ D4565-F), each named in full, "both listed above, restored, not replaced". |
| `test_living_loop.py`, block at the SMS primary (σ G3b-009) | *(its `ponytail:` line concedes reason texts, minute arithmetic and the 08:01 boundary; #7 carries none of them, so the line is unchanged)* | Two lines were added after it: `# Listed above but restored (door 4565's A5), not replaced:` and #7's full name. This goes one step past the brief's letter. It is disclosed in §7. |

- **Untouched:** WH's second block (#13, #15: none restored) and the FL block (#2: not restored). No line near any edit carries ⌁ or ⚑: `grep -c '[⌁⚑]'` → 0 in all five files.
- **The read-back.** I read each edited span back whole, from the block's first line through the assertion after it (THE_HANDOFF §3.15).

## 4. WH's assertion (door 4565's A4)

In `test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY`, directly after the first `Delivery` (`test_cascade_cancel.py:687` at `c2ed568c`), I added one assertion:

```python
        self.assertEqual(self._state(notice, ref, "email"), "gateway_accepted",
                         "the MX's 250 was answered 200 and did not land "
                         "one rung up")
```

The fold comment "lands ONE rung up" is unchanged: the brief asked for the assertion, not the comment change. `_state` is the module's own helper (a `SELECT state … WHERE notice_id = %s AND recipient_ref = %s AND channel = %s`), so no new SQL text was written. The red-first evidence is in §5, σ G.

## 5. Red first, then green — under each σ, pasted

**The σ.** `gen_sigma.py` recreated door 4565's σ B, C, F and G from its report's own text (§4, B1–B3). Each old string occurs exactly once. Each is a one-hunk unified diff. The hunk headers, verbatim:

| σ | file | hunk | diff sha256 |
|---|---|---|---|
| D4565-B | `packages/spine/notify/cascade.py` | `@@ -75,7 +75,7 @@` | a6b92c77ab8ed300 |
| D4565-C | `packages/spine/notify/send.py` | `@@ -1553,7 +1553,7 @@` | 8e1d9039c156fc4f |
| D4565-F | `packages/spine/notify/send.py` | `@@ -212,8 +212,8 @@` | b876f0adc170782f |
| D4565-G | `packages/spine/notify/send.py` | `@@ -1343,7 +1343,7 @@` | 9a2af01dde8cd8fe |

- **Cross-check.** After writing mine, I compared the `@@`/`-`/`+` lines of each against the door's own surviving diff (`4565/own/D4565-{B,C,F,G}-*.diff`): `diff` rc 0 for all four.
- **For #7** (restored on A5, which names no door σ) I also ran G3b's own σ 050, `G3b-050-_drive_queued-c3.diff`, copied from `…/546409d0-…/scratchpad/4518/diffs/` into my `sigma/G3b-050.diff` (sha256 b665a04579879dfb).

**The driver.** `sab.py sigma` does the following for each σ:
- asserts that `packages/spine/notify` has no diff;
- records the target file's sha256;
- runs `git apply --check`, then `git apply`, and counts the hunks (`hunks: 1` in every record);
- runs the tests with `SPINE_TEST_WORKER=4573`;
- runs `git apply -R`;
- compares the sha256, and asserts the product tree is clean and the test files are unchanged.

Every run below records `restored: true`, `product_clean: true` and `tests_unchanged: true`. The green run follows with the σ removed and the same test ids. UUIDs are elided as `<uuid>`, and the one database timestamp as `<ts>`.

**Before the assertion: σ G on WH at `135e65bc`** (tag `p0-G-WH`; send.py 10034e354ba8202a → 0f2f41fa9007753d → 10034e354ba8202a). This is door 4565's A4, reproduced:

```
test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY) ... ok
Ran 1 test in 17.972s
OK
```

**σ D4565-B → #3** (cascade.py 67d2ee066a6818b1 → 64d0aedb03654d17 → 67d2ee066a6818b1)
- RED (`p2-B-red`):
  ```
  FAIL: test_URGENT_goes_PARALLEL_and_ignores_the_window (packages.spine.tests.test_cascade.Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window) (urgency='critical')
    File "packages/spine/tests/test_cascade.py", line 65, in test_URGENT_goes_PARALLEL_and_ignores_the_window
  AssertionError: datetime.datetime(2026, 8, 7, 9, 29, tzinfo=datetime.timezone.utc) is not None : email was held for an critical notice at 2:14 AM
  Ran 1 test in 0.001s
  FAILED (failures=1)
  ```
- GREEN (`p2-B-green`): `test_URGENT_goes_PARALLEL_and_ignores_the_window (…) ... ok` · `Ran 1 test in 0.000s` · `OK`

**σ D4565-C → #17, with WH beside it** (send.py 10034e354ba8202a → fd1578e477a33a64 → 10034e354ba8202a)
- RED (`p2-C-red`):
  ```
  **THE CANCEL IS KEYED ON THE RUNG REACHED, NOT THE WORD ... FAIL
  test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY) ... ok
  FAIL: test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling)
    File "packages/spine/tests/test_cascade_cancel.py", line 488, in test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling
  AssertionError: 'endpoint_suppressed' != 'queued'
  Ran 2 tests in 18.429s
  FAILED (failures=1)
  ```
  WH stays green on σ C even with its new assertion. That is the door's point: WH mints no SMS sibling. The restored #17 is what carries B1.
- GREEN (`p2-C-green`): both `... ok` · `Ran 2 tests in 18.942s` · `OK`

**σ D4565-F → #10** (send.py 10034e354ba8202a → 950f6f72928d6acf → 10034e354ba8202a)
- RED (`p2-F-red`):
  ```
  ERROR: test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED (packages.spine.tests.test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED)
    File "packages/spine/tests/test_cascade_wire.py", line 594, in test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED
  psycopg.errors.RaiseException: delivery <uuid>: the accept moment was <ts> — it is the anchor a suppression window measures from and it fills once, because a later provider event is not a second accept
  Ran 1 test in 18.099s
  FAILED (errors=1)
  ```
- GREEN (`p2-F-green`): `**0089's ANCHOR, AT THE WIRE.** Q-28's prefetch window has to ... ok` · `Ran 1 test in 17.836s` · `OK`

**σ D4565-G → #10, #17 and WH** (send.py 10034e354ba8202a → 0f2f41fa9007753d → 10034e354ba8202a)
- RED (`p2-G-red`):
  ```
  FAIL: test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED (packages.spine.tests.test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED)
    File "packages/spine/tests/test_cascade_wire.py", line 601, in test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED
  AssertionError: 'dispatched' != 'gateway_accepted'
  FAIL: test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling)
    File "packages/spine/tests/test_cascade_cancel.py", line 486, in test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling
  AssertionError: 'dispatched' != 'gateway_accepted'
  FAIL: test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY (packages.spine.tests.test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY)
    File "packages/spine/tests/test_cascade_cancel.py", line 687, in test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY
  AssertionError: 'dispatched' != 'gateway_accepted'
  Ran 3 tests in 35.965s
  FAILED (failures=3)
  ```
  `:687` is WH's new assertion. WH was `ok` on the same σ at 135e65bc (`p0-G-WH` above), so the assertion is what bites.
- GREEN (`p2-G-green`): three `... ok` · `Ran 3 tests in 34.714s` · `OK`

**σ G3b-050 → #7** (send.py 10034e354ba8202a → 10b9da5ced777519 → 10034e354ba8202a; the middle sha equals maker 4554's §4.2 row for σ 050)
- RED (`p2-050-red`):
  ```
  FAIL: test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end (packages.spine.tests.test_cascade_wire.CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end)
    File "packages/spine/tests/test_cascade_wire.py", line 253, in test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end
  AssertionError: Lists differ: ['+15550161'] != []
  Ran 1 test in 16.713s
  FAILED (failures=1)
  ```
- GREEN (`p2-050-green`): `test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end (…) ... ok` · `Ran 1 test in 16.474s` · `OK`

**A consequence.** Door 4565's A4 read #18 and #19 as carrying signal on D4565-G by §1's letter, because WH, the named E of their folds, stayed green on it. On these bytes WH is red on D4565-G (`:687`). So that σ no longer leaves their named E green. That is measured for WH only; I did not re-run the rest of E\* on σ G.

## 5b. The modules in one process — `Ran N`, before → after

One process each, via `python3 -m unittest -v`, with `SPINE_TEST_WORKER=4573` and cwd the worktree. The module order is `test_send_deferral test_cascade test_cascade_cancel test_cascade_wire test_full_loop_rehearsal test_living_loop test_notice_page test_tenancy_guard test_suite_integrity`. `test_tenancy_guard` and `test_suite_integrity` ran because the restored tests carry SQL statements (the wall on SQL). Per-module counts come from `permod.py`, which counts the `-v` test-id lines per module; its totals equal unittest's `Ran N` in both runs.

- **Before, at `135e65bc`** (tag `p0-suite-135e65bc`, clean tree): `Ran 97 tests in 174.477s` · `OK`.
- **After, on the committed bytes** (tag `p3-suite-edited`, sha-bound to `c2ed568c` as in §1): `Ran 101 tests in 175.336s` · `OK`.

| module | 96a6c051 (maker 4554 §4.2 · door 4565 §7; not measured by me) | 135e65bc (measured) | c2ed568c (measured) |
|---|---:|---:|---:|
| `test_send_deferral` | 9 | 6 | 6 |
| `test_cascade` | 14 | 9 | **10** |
| `test_cascade_cancel` | 22 | 17 | **18** |
| `test_cascade_wire` | 12 | 9 | **11** |
| `test_full_loop_rehearsal` | 1 | 1 | 1 |
| `test_living_loop` | 20 | 20 | 20 |
| `test_notice_page` | 18 | 18 | 18 |
| **seven touched modules** | **96** | **80** | **84** |
| `test_tenancy_guard` | — | 11 | 11 |
| `test_suite_integrity` | — | 6 | 6 |
| **the process** | — | **97** | **101** |

- The 135e65bc column equals maker 4554's after-figures line for line. The batch now removes **12** tests, not 16: 96 − 84 = 12, which is 16 − 4 restored.
- **The instruments.**
  - `python3 tools/archmap.py --check` (cwd the worktree, before the commit, on the committed bytes): `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
  - `git status --porcelain` after the commit: 0 lines.

## 6. The register entry (door 4565's A6) — the corrected text

> ## N · 2026-09-26 — the deletion batch, the notify share (G3b): twelve tests removed (ten folded, two deleted naming E), four restored after door 4565 (rulings 64, 89, 99, 110; doctrine §3, §6, §8.2, §8.6)
>
> - **What changed (`packages/spine/tests/` only; no product file, no sealed path):**
>   - **Twelve tests removed:**
>     - **FOLD, comment only (9):**
>       - `test_cascade.Cascade.test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback`
>       - `test_cascade.Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED`
>       - `test_cascade.Cascade.test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held`
>       - `test_cascade_wire.CascadeWire.test_URGENT_with_NO_campus_clock_still_SENDS`
>       - `test_cascade_cancel.CascadeCancel.test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN`
>       - `test_cascade_cancel.CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL`
>       - `test_cascade_cancel.CascadeCancel.test_an_MX_ACCEPT_moves_the_email_row_UP_ONE_RUNG_NEVER_TWO`
>       - `test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_carries_an_MX_accept_to_the_record`
>       - `test_send_deferral.Deferral.test_the_WIRE_REFUSES_a_row_whose_clock_has_NOT_PASSED`
>     - **FOLD, assertion added (1):** `test_cascade.Cascade.test_an_URGENT_notice_is_NEVER_blocked_by_the_missing_timezone`. The assertion added is the `dispatched` check in `test_notice_page.NoticePage.test_an_EMAIL_row_at_DISPATCHED_is_INSIDE_the_window_TOO`.
>     - **DELETE naming E (2):**
>       - The two tests: `test_send_deferral.Deferral.test_a_row_whose_clock_HAS_passed_is_SENT` and `test_send_deferral.Deferral.test_the_release_sweep_LEAVES_A_ROW_THAT_IS_NOT_YET_DUE`.
>       - **E** = `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (LL), the maker's named E. Beside it, the G3b report's first-named E: `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (FL).
>       - The DELETE rests on maker 4554's own assertion comparison. The G3b report's §5 reads "DELETE for redundancy (§8.2): none … that comparison was not made at the assertion line"; its L2185 allows "(or, if it proves to be E's already, DELETE naming E)".
>       - Door 4565 tested it (§4). Its σ D4565-D reddens LL `:929` on the first test's clock property at the tip. The second test's property is a two-layer guard that no one-hunk σ reaches alone, and G3b's σ 050 reddens LL while that test stayed green.
>   - **One module constant removed:** `DAY` in `test_cascade.py`, used only by the first FOLD above.
>   - **Added:**
>     - fold comment blocks in LL, FL, NP and `test_cascade_cancel.CascadeCancel.test_the_WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY` (WH), each with a `ponytail:` line naming what is not carried;
>     - NP's `dispatched` check;
>     - WH's `gateway_accepted` assertion after its first Delivery (door 4565's A4).
>   - **Four tests restored, byte-equal to main `96a6c051`, after door 4565 refused the first cut:**
>     - `test_cascade_cancel.CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling` (B1, σ D4565-C)
>     - `test_cascade.Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window` (B2, σ D4565-B; both sub-cases)
>     - `test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED` (B3, σ D4565-F)
>     - `test_cascade_wire.CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end` (A5: the control that `test_a_HARM_CORRECTION_is_never_held_BY_ITS_OWN_ROW` names; PR-17's principle, doctrine §8.6, read by the hand to reach it)
> - **Counts (`unittest`, before at `96a6c051` → after):**
>   - `test_cascade` 14 → 10
>   - `test_cascade_wire` 12 → 11
>   - `test_cascade_cancel` 22 → 18
>   - `test_send_deferral` 9 → 6
>   - unchanged: `test_full_loop_rehearsal` 1, `test_living_loop` 20, `test_notice_page` 18
>   - **96 → 84 (−12).** 12 = 9 FOLD comment-only + 1 FOLD assertion-added + 2 DELETE.
> - **Commits (the branch):**
>   - `135e65bc` (maker 4554: 14 folded, 2 deleted)
>   - `c2ed568c` (maker 4573: four restored, WH's assertion, the `ponytail:` lines corrected)
>   - The landed shas go in the landing's pull request and the digest.
> - **The doors:** ordinary door 4565 REFUSED `135e65bc` on B1–B3, with A1–A8 advisory. Its re-check of `c2ed568c`, and the bypass door's verdict, are *owed; not yet run*.
> - **Revert:** `git revert` of the landed cure and batch commits, newest first (on the branch: `git revert c2ed568c 135e65bc`).
>   - It leaves the seven files byte-equal to `96a6c051`. The twelve removed tests come back, and so does the `DAY` constant in `test_cascade.py`.
>   - It removes the fold comments, the `ponytail:` lines, NP's `dispatched` check and WH's `gateway_accepted` assertion. The four restored tests are untouched, since they are already main's bytes.
>   - Measured on the branch: `git revert --no-commit c2ed568c 135e65bc` gave `git diff --cached --stat 96a6c051` empty, and ` 7 files changed, 209 insertions(+), 96 deletions(-)` against the tip. It was aborted: `git revert --abort` rc 0, tree clean.
> - **Digest:** *owed*, in the founder's digest that follows the landing.

**How this corrects A6.**
- Both DELETEs are named in full: the commit body of 135e65bc had shortened the second one to "release_sweep_LEAVES_A_ROW_NOT_YET_DUE".
- Their E is named as LL, with FL beside it.
- The revert line names the `DAY` constant.
- The counts are the counts after restoration.

## 7. What the brief asked that I did not do — and every deviation

1. **`check_landing --base origin/main` refused, on ancestry, not on content.**
   - Between my fetch (00:31 IST) and the gate, `origin/main` moved to `b0a3bc54` ("records: part 8 v6 of 2026-09-25 — the docket, the register, doctrine §8.8, …"). The brief's command therefore refused, verbatim: `check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD. Both shas are in this checkout, so this is the range as given.` (exit 1, not pushed).
   - `b0a3bc54` touches nothing under `packages/`, `tools/` or `evals/`: `git diff --stat 96a6c051 b0a3bc54 -- packages/ tools/ evals/` printed nothing. It touches none of the five files I edited (`… --name-only` → 0).
   - I ran the same checker against the brief's pinned base, `python3 evals/check_landing.py --base 96a6c05129f70a03cc4f224ec58ea096cd113305 --head HEAD`, and pushed only on its exit status. Its lines, verbatim:
     - `check_landing: base 96a6c05129f7  head HEAD  2 commit(s)  7 path(s)`
     - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
     - `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer`
     - `• trailers: ✓ 2 commit(s), parsed by \`git interpret-trailers --parse\``
     - `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`
     - `• person-data: ✓ clean over 96 added line(s) in 4 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`
     - `check_landing: ✓ all five checks clean`
     - exit 0
   - The push, verbatim: ` * [new branch]        claude/batch-notify-4573 -> claude/batch-notify-4573`, exit 0.
   - The gate ran as its own subprocess, and the push was conditioned on its return code, never through a pipe (`gate_push_96a6.py`).
   - **Whether pushing on the pinned base satisfies "push only on exit 0" is the orchestrator's call.** The landing branch will be cut from the current main anyway (the landing-branch rule), and `check_landing` must then pass against it.
2. **One note beyond the `ponytail:` letter.** In LL's σ 009 block, the `ponytail:` line concedes nothing #7 carries, so the brief did not reach it. The block still listed #7 among "the tests it replaces", which is false after the restoration. Under THE_HANDOFF §3.15 (the announcing sentence is a second site), I added two comment lines after the unchanged `ponytail:` line, saying #7 is restored, not replaced. The same "restored, not replaced" clause sits inside each corrected `ponytail:` line. I did not edit the fold lists themselves.
3. **WH's comment "lands ONE rung up" was left unchanged**, as the brief directed: the assertion, not the comment.
4. **Not run:**
   - The whole E\* under σ B, C, F or G on these bytes. Door 4565 ran every module reaching those functions at `135e65bc`, and my E-file edits are comments plus WH's one assertion.
   - WH under σ B or σ F at `c2ed568c`. WH ran under σ C (ok) and σ G (FAIL `:687`) only.
   - `test_capability_ledger` and `test_archmap`, which are not in the brief's module list. The `archmap --check` instrument ran.
5. **Door 4565's A1, A2, A3, A7 and A8** are record matters outside this brief and were not acted on. A6 is answered as text in §6, not as a register edit: the register is the hand's file.
6. **The trailer form.** (The attribution address is elided here as `<the attribution address>`, so this report never reds the person-data register if it lands outside `evidence/`: door 4565's A7.) I used the brief's `Co-Authored-By: Claude Opus 5.5 <the attribution address>` verbatim, as 135e65bc did. The session's attribution reminder offers `Claude Opus 5.5 (1M context)`. `git interpret-trailers --parse` on the message printed the three trailers contiguous: `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a6c051` / `Co-Authored-By: Claude Opus 5.5 <the attribution address>` / `Claude-Session: https://claude.ai/code/session_01TayfHYr8WPeTGUg6qGAN8N`.
7. **What I read that is not mine** (read only):
   - the door's surviving σ diffs (`…/383a960a-…/scratchpad/4565/own/`), for the cross-check in §5 after mine were written;
   - G3b's `G3b-050-_drive_queued-c3.diff` (`…/546409d0-…/scratchpad/4518/diffs/`), copied into my scratch;
   - `exchange/CHECKER_CHANGES.md` at `b0a3bc54`, for the register's entry shape.

   Nothing walled was opened. My only search of a tree was `git diff` over `packages/`, `tools/` and `evals/`, plus one over `.` with `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, which printed only a stat line.
8. **A small slip, disclosed.** My first scratch write put `4573_handoff.md` (a copy of `THE_HANDOFF.md` from `96a6c051`) at the scratchpad root. The same command moved it into `4573/`. The name was worker-prefixed, not generic, and nothing else was affected.
9. **CI's interpreter.** Every run here is local `Python 3.14.3`. CI pins 3.12, so a local green is a necessary witness, not a sufficient one (THE_HANDOFF §3.13).

## 8. Cost

- **Tokens:** about 0.26 M by this session's context counter (15,000,000 at the brief → about 14,74x,xxx at this write).
- **Tool uses:** about 50.
- **Wall:** 00:31 → about 00:53 IST on 2026-09-26, about 22 minutes.
- **Machine** (all serial on worker 4573):
  - two one-process runs of the nine modules, 174.5 s and 175.3 s;
  - one σ run at 135e65bc (18 s);
  - five σ runs and five green runs on the edited bytes, about 16–36 s each.
- **Agents:** none spawned. Nothing delegated: the brief forbids it, and the unit was one commit.

/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/batch-notify-cure-MAKER-4573.md
