# DOOR 4576 — re-check of the notify share's cure (maker 4573's `c2ed568c` on maker 4554's `135e65bc`)

*Door 4576 (Claude Opus 5.5, report-only; written 2026-09-26 at about 03:12 IST, the label read from `date`). I made none of this unit. Door 4565 refused the share and cannot be resumed, so this re-check is mine. Every σ ran in my own detached throwaway worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4576-batch-notify`, made at `c2ed568c`. Each σ was applied, run and restored with `git checkout --`, the file's sha256 compared before and after. That worktree is now removed (`git worktree remove`, rc 0), and `git status --porcelain` read 0 lines just before. I ran as worker `4576` with container `spine-intake-test-pg-4576`, and I removed that container at the end. I spawned no agents. My records are in my session scratch, `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4576/`:*
- *the driver `sab.py`;*
- *every run's `runs/<tag>.{log,json}` and my σ diffs `own/<tag>.diff`;*
- *`byteeq.py`, `removed.py`, `delcheck.py` and `permod.py`;*
- *`cl_main.out`, `cl_base.out` and `mergetree.out`.*

*That scratch is volatile, so this report quotes every line it relies on. UUIDs are shown as `<uuid>` and the one database timestamp as `<ts>`.*

## 0. The tip and the bytes

- **Pinned.**
  - `git fetch origin` at 02:39 IST gave `origin/claude/batch-notify-4573` = `c2ed568cb7d92122e8c2731bd77a4eaf073b63b5` and `origin/main` = `e04556f53c33540b384a729d2c4e7f25e55865e0`.
  - I fetched again after the suite, at about 03:09 IST. The branch was unchanged; `origin/main` had moved to `12c32372f789ede7bfac8d35fc22a2e88f0478b7`.
  - `git log --oneline -3` at the tip reads:
    - `c2ed568c tests: the notify share restores four tests that carried signal (door 4565 B1–B3, A4, A5)`
    - `135e65bc tests: the deletion batch, G3b's share — 14 folded, 2 deleted naming E, 45 left`
    - `96a6c051 …`
  - So there are two commits on `96a6c051`, as the brief says.
- **No product byte moves.** `git diff --stat 96a6c051 c2ed568c -- ':!packages/spine/tests'` prints nothing.
- **What moves, main → tip.** `git diff --numstat 96a6c051 c2ed568c`, verbatim:

  | file | + | − |
  |---|---:|---:|
  | `test_cascade.py` | 0 | 53 |
  | `test_cascade_cancel.py` | 29 | 85 |
  | `test_cascade_wire.py` | 0 | 19 |
  | `test_full_loop_rehearsal.py` | 9 | 0 |
  | `test_living_loop.py` | 34 | 0 |
  | `test_notice_page.py` | 24 | 0 |
  | `test_send_deferral.py` | 0 | 52 |

  - The cure alone, `135e65bc → c2ed568c`: `11 0 test_cascade.py` · `33 3 test_cascade_cancel.py` · `75 0 test_cascade_wire.py` · `11 5 test_living_loop.py` · `6 3 test_notice_page.py`.
  - The line counts and sha256 prefixes of all seven files at `96a6c051`, `135e65bc` and `c2ed568c` equal maker 4573's §1 table and maker 4554's §4.4 table, cell for cell. For example `test_cascade_cancel.py` is 934/`7e54c2aa7cd6a1ba` → 848/`591846e4cf847c91` → 878/`411e6b03d49b8a09`.
- **What the two commits remove and add, by `ast` (`removed.py`).**
  - 12 test methods are removed, 4 are restored and none is added. The per-module counts are:
    - `test_cascade` 14 · 9 · 10
    - `test_cascade_wire` 12 · 9 · 11
    - `test_cascade_cancel` 22 · 17 · 18
    - `test_send_deferral` 9 · 6 · 6
    - `test_full_loop_rehearsal` 1 · 1 · 1
    - `test_living_loop` 20 · 20 · 20
    - `test_notice_page` 18 · 18 · 18
  - One top-level name is removed: `DAY`, in `test_cascade.py`.
  - `delcheck.py` maps every deleted line of `git diff -U0 96a6c051 c2ed568c` onto the base's `ast` ranges. It printed `deleted non-blank lines outside removed tests/DAY: 0`.
  - The only non-comment lines added anywhere are two:
    - WH's new assertion (`test_cascade_cancel.py:687–689`);
    - NP's read and `dispatched` check (`test_notice_page.py:723–728`).
  - So no kept assertion was edited.
- **Main has moved since the base.** `96a6c051..12c32372` holds seven commits.
  - Of the share's seven files, only `test_living_loop.py` differs on main. That change is `9d8b22ca`'s `FakeProvider.close` hunk (`@@ -294,8 +294,28 @@`). It is the only commit in that range to touch the file (`git log 96a6c051..12c32372 -- test_living_loop.py`).
  - Nothing under `packages/spine/notify/` changed on main.
  - Main also gained two test modules the tip does not have: `test_journey_4_maintainer_recovers.py` and `test_rls_probe.py`.

## 1. B1–B3 driven, by me

**Method.** My own driver (`sab.py`) builds each σ from door 4565's report text (§4, B1–B3):
- It replaces an exact string, asserted to occur once in the file.
- It asserts `git diff` shows one hunk.
- It runs with `SPINE_TEST_WORKER=4576`, restores the file with `git checkout --`, compares sha256, and asserts `git status --porcelain` is empty before and after.

**My σ against door 4565's.** Checked after mine were written:
- My four diffs' hunk ranges and `-`/`+` lines equal door 4565's surviving diffs (`383a960a-…/scratchpad/4565/own/D4565-{B,C,F,G}-*.diff`). The only difference is the function-context suffix git prints after `@@ … @@`.
- The σ'd file's sha256 while each σ is applied equals the middle sha door 4565 and maker 4573 recorded:
  - D4565-B `64d0aedb03654d17`
  - D4565-C `fd1578e477a33a64`
  - D4565-F `950f6f72928d6acf`
  - D4565-G `0f2f41fa9007753d`

**Every one of my 14 σ runs** recorded `hunks 1`, `restored True` and `clean_after True`:
- `cascade.py` `67d2ee066a6818b1 → σ → 67d2ee066a6818b1`
- `send.py` `10034e354ba8202a → σ → 10034e354ba8202a`

The module sets are door 4565's own (its `tip_wide_spec.json`, `tip_rest_spec.json` and `tip_f_spec.json`), run at `c2ed568c`.

| σ (one hunk) | the restored test, RED at `c2ed568c` (failing line) | GREEN, σ removed | the modules that reach the function: door 4565 at `135e65bc` → me at `c2ed568c` |
|---|---|---|---|
| **D4565-B**, `cascade.py:78` `@@ -75,7 +75,7 @@`, `PARALLEL = frozenset({"urgent", "critical"})` → `frozenset({"urgent"})` | #3 `test_cascade.Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window` (urgency='critical') FAIL `test_cascade.py:65` `AssertionError: datetime.datetime(2026, 8, 7, 9, 29, tzinfo=datetime.timezone.utc) is not None : email was held for an critical notice at 2:14 AM` (`r-B`) | `g-B`: `Ran 1 test in 0.000s` · `OK` | 15 modules: `Ran 161 tests … OK` → `Ran 164 tests in 320.978s` · `FAILED (failures=1)`; the one failure is #3's critical subTest (`w-B-wide`). 13 modules: `Ran 191 tests … OK` → `Ran 191 tests in 287.396s` · `OK` (`w-B-rest`) |
| **D4565-C**, `send.py:1556` `@@ -1553,7 +1553,7 @@`, `if to == "carrier_delivered":` → `if status == "delivered":` | #17 `test_cascade_cancel.CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling` FAIL `test_cascade_cancel.py:488` `AssertionError: 'endpoint_suppressed' != 'queued'`; WH beside it `… ok` (`r-C`) | `g-C`: `Ran 2 tests in 17.340s` · `OK` | 7 modules: `Ran 86 tests … OK` → `Ran 89 tests in 149.745s` · `FAILED (failures=1)`; the one failure is #17 (`w-C-wide`) |
| **D4565-F**, `send.py:215–216` `@@ -212,8 +212,8 @@`, `COALESCE(accepted_at, CASE … END)` → `COALESCE(CASE … END, accepted_at)` | #10 `test_cascade_wire.CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED` ERROR `test_cascade_wire.py:594` `psycopg.errors.RaiseException: delivery <uuid>: the accept moment was <ts> — it is the anchor a suppression window measures from and it fills once, because a later provider event is not a second accept` (`r-F`) | `g-F`: `Ran 1 test in 16.070s` · `OK` | `Ran 28 … OK` → `Ran 31 tests in 69.998s` · `FAILED (errors=1)`, #10 only (`w-F-wide`). `test_notice_page` `Ran 18 … OK` → `Ran 18 tests in 19.709s` · `OK` (`w-F-np`). `test_send_worker` plus four journeys plus FL: `Ran 25 … OK` → `Ran 25 tests in 119.595s` · `OK` (`w-F-rest`) |
| **D4565-G**, `send.py:1346` `@@ -1343,7 +1343,7 @@`, `("email", "delivered", "dispatched"): "gateway_accepted"` → `"dispatched"` | #10 FAIL `test_cascade_wire.py:601`; #17 FAIL `test_cascade_cancel.py:486`; WH FAIL `test_cascade_cancel.py:687`; each `AssertionError: 'dispatched' != 'gateway_accepted'` (`r-G`) | `g-G`: `Ran 3 tests in 33.788s` · `OK` | `Ran 67 … FAILED (failures=2)` (`:552`, `:492`) → `Ran 70 tests in 120.926s` · `FAILED (failures=5)` (`w-G-wide`). The five are: the same two carved tests at their shifted lines (`test_CONCURRENT_ESP_retries_all_get_200_and_ONE_seal` `:574`, `test_the_WEBHOOK_IS_NOT_AN_ENUMERATION_ORACLE` `:514`), plus #10, #17 and WH |

**What this shows.**
- Each restored test goes red on its σ and green without it.
- In every module set door 4565 ran, the tip's reds are exactly the restored tests, plus WH's new assertion and the two carved tests door 4565 already saw on σ G. Every other test stays as door 4565 measured it.
- The counts grow by exactly the tests restored into those modules: +3 where `test_cascade_wire` and the cancel or cascade module are both in the set, and +0 in the sets holding none of them.
- So on B, C and F the restored tests are again the witnesses the tip keeps, and nothing else in the reaching modules sees those σ. B1, B2 and B3 are cured.

## 2. Byte-equal to main, by my own extraction

`byteeq.py` takes each function's exact text by `ast`, from its first decorator or `def` line to `end_lineno`, from `git show <rev>:<path>` at three revisions. It hashes the text with sha256. Its output, verbatim:

```
test_cascade.py::Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window  96a6c051 L61-70 83d8f74d2fba8ea4  135e65bc ABSENT  c2ed568c L59-68 83d8f74d2fba8ea4  equal_main_tip=True
test_cascade_wire.py::CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end  96a6c051 L246-266 eca7c75b79e7ff77  135e65bc ABSENT  c2ed568c L246-266 eca7c75b79e7ff77  equal_main_tip=True
test_cascade_wire.py::CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED  96a6c051 L580-631 9cf0830e4dc16bff  135e65bc ABSENT  c2ed568c L561-612 9cf0830e4dc16bff  equal_main_tip=True
test_cascade_cancel.py::CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling  96a6c051 L547-567 fa202d8da48376a8  135e65bc ABSENT  c2ed568c L471-491 fa202d8da48376a8  equal_main_tip=True
ALL True
```

- The comparison is on the full text, not only the hash (`got["96a6c051"] == got["c2ed568c"]`). Each name occurs exactly once per class, asserted.
- The figures equal maker 4573's `fnsha.py` lines. They were derived independently of its script.
- Each test also sits where it sat on main:
  - #3 is `Cascade`'s first method.
  - #7 comes before `test_a_HARM_CORRECTION_is_never_held_BY_ITS_OWN_ROW` (`:268`).
  - #10 is `CascadeWire`'s last method.
  - #17 comes directly after `test_a_BOUNCE_AFTER_carrier_delivered_dies_LOUDLY_at_the_SCHEMA` (tip `:443`, `:471`).

## 3. Door 4565's A4 and A5

- **Door 4565's A4 (WH's assertion).**
  - The assertion is at `test_cascade_cancel.py:687–689` of the tip: `self.assertEqual(self._state(notice, ref, "email"), "gateway_accepted", …)`. It sits directly after the first `Delivery` (`:686`).
  - Under D4565-G, an MX accept that never lands, WH fails at `:687`, the added line itself: `AssertionError: 'dispatched' != 'gateway_accepted'` (`r-G`, and again in `w-G-wide`). It is green without the σ (`g-G`).
  - Door 4565's record for the same σ at `135e65bc` (`tip-own-G-wide`) lists WH `ok` and only `:552` and `:492` red. So the new line is what bites.
  - The fold comment's "lands ONE rung up" (`:669–670`) is now asserted.
  - One consequence, measured for WH: WH is E\*. The inventory's §3 row for `test_cascade_cancel` names it (`exchange/investigations/testing-inventory-INV-4507.md:380` at main). The folds of #18 and #19 therefore no longer leave their named E green on D4565-G.
  - The rest of E\* on σ G is not re-run beyond door 4565's module set (see Could not verify).
- **Door 4565's A5 (#7 and the harm test's docstring).**
  - #7 is restored byte-equal (§2).
  - The docstring of `test_cascade_wire.CascadeWire.test_a_HARM_CORRECTION_is_never_held_BY_ITS_OWN_ROW`, at the tip's `test_cascade_wire.py:289–291`, reads: "The control is `test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end` above: same class, same window, both legs held." #7 is at `:246` and the harm test at `:268`, so the sentence is true again.
  - The control has teeth. G3b's σ 050 (`G3b-050-_drive_queued-c3.diff`, file sha256 `b665a04579879dfb`; `send.py` `10034e354ba8202a → 10b9da5ced777519 → 10034e354ba8202a`) reddens #7 at `test_cascade_wire.py:253` with `AssertionError: Lists differ: ['+15550161'] != []` (`s-050`). It is green without the σ (`g-spot`).

## 4. The rest of the share, spot-checked

- **The twelve removals, from `ast` (§0).**
  - `test_cascade` loses four:
    - `…test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback`
    - `…test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED`
    - `…test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held`
    - `…test_an_URGENT_notice_is_NEVER_blocked_by_the_missing_timezone`
  - `test_cascade_wire` loses one: `…test_URGENT_with_NO_campus_clock_still_SENDS`.
  - `test_cascade_cancel` loses four:
    - `…test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN`
    - `…test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL`
    - `…test_an_MX_ACCEPT_moves_the_email_row_UP_ONE_RUNG_NEVER_TWO`
    - `…test_the_WEBHOOK_carries_an_MX_accept_to_the_record`
  - `test_send_deferral` loses three:
    - `…test_a_row_whose_clock_HAS_passed_is_SENT`
    - `…test_the_WIRE_REFUSES_a_row_whose_clock_has_NOT_PASSED`
    - `…test_the_release_sweep_LEAVES_A_ROW_THAT_IS_NOT_YET_DUE`
  - 4 + 1 + 4 + 3 = 12. In the maker's split that is 9 comment-only FOLD + 1 assertion-added FOLD (#5) + 2 DELETE = 12.
- **Three FOLDs, their named E red under the group's own σ at `c2ed568c`.** G3b's diffs were applied with `git apply`, and each run is one hunk, restored and clean. Each middle sha equals maker 4554's §4.2 row for that σ.

  | FOLD | σ (diff file sha256/16; σ'd file sha) | named E at `c2ed568c`, failing line |
  |---|---|---|
  | #5 `test_cascade…test_an_URGENT_notice_is_NEVER_blocked_by_the_missing_timezone` (assertion added) | G3b-012 `PARALLEL` (`bd14cb1b76c54754`; `cascade.py` → `99a9c6ed41e8b29a`) | NP FAIL `test_notice_page.py:726` `AssertionError: 'queued' != 'dispatched'`, the moved check (`s-012`) |
  | #13 `…DUPLICATE_BOUNCE…` and #15 `…REPEATED_delivery_event…` (comment only) | G3b-065 `record_dlr` (`491585e25e3adf1a`; `send.py` → `5000d0fd056719cb`) | WH FAIL `test_cascade_cancel.py:701` `AssertionError: 4 != 1 : the ESP's retries grew the chain` (`s-065`) |
  | #29 `…WIRE_REFUSES_a_row_whose_clock_has_NOT_PASSED` (comment only) | G3b-050 `_drive_queued` (`b665a04579879dfb`; `send.py` → `10b9da5ced777519`) | LL FAIL `test_living_loop.py:925` `AssertionError: Lists differ: [<three fictional example.edu addresses>] != []` (`s-050`) |

  With every σ removed: `g-spot` `Ran 4 tests in 83.377s` · `OK`. These agree with door 4565's §3 and maker 4554's §4.2, at the tip's shifted lines.
- **The `ponytail:` lines, read whole at the tip.**
  - **WH, first block (`test_cascade_cancel.py:667–685`).** Names #17 as carrying the queued SMS sibling (door 4565's B1, σ D4565-C) and #10 by B3, "restored, not replaced". True: both exist and both redden on their σ (§1). It still concedes the retried row's unchanged clock.
  - **WH, second block (`:694–700`).** Unchanged. #13 and #15 stay deleted. True.
  - **LL, σ 009 block (`test_living_loop.py:889–901`).** The `ponytail:` line is unchanged. Two lines added below it name #7 as "restored … not replaced". True.
  - **LL, N2 block (`:912–924`).** Says "the held rows' `queued` state and the `deferred` count on run_send's path are carried by the restored" #7. #7 asserts both: `test_cascade_wire.py:258–260`, "queued-with-a-clock", and `:266`, `out["deferred"] == 2`. So the sentence is true of what #7 asserts. I did not aim a σ at either assertion alone (Could not verify).
  - **LL, rung loop (`:941–948`).** Names #10 as carrying the accept-moment stamp. True: σ D4565-F reddens #10 (§1).
  - **NP (`test_notice_page.py:703–720`).** Names #3 (the `critical` sub-case) and #10 (the stamp) as carrying what NP does not. True: σ D4565-B reddens #3's critical subTest and σ D4565-F reddens #10.
  - **FL (`test_full_loop_rehearsal.py:676–684`).** Untouched. #2 stays deleted. True.
  - No `⌁` or `⚑` in any of the seven files: `grep -c` gives 0 for each.

## 5. The suite

- **Order.** I imported `evals/statespec_shards.py` over a `git archive` of `c2ed568c` and did not run its `main`. It gave `modules 129 shards [22, 22, 22, 21, 21, 21] problems []`.
  - The touched modules fall at (shard, 1-based position): `test_send_deferral` (1, 18), `test_cascade` (3, 3), `test_cascade_cancel` (4, 3), `test_cascade_wire` (5, 3), `test_full_loop_rehearsal` (5, 9), `test_living_loop` (6, 11), `test_notice_page` (6, 12).
  - That is the order door 4565 ran. Its positions read one lower throughout.
- **One process, in that order, `SPINE_TEST_WORKER=4576`, no σ** (`suite-tip`): `Ran 84 tests in 139.595s` · `OK`. `permod.py` counts the `-v` test ids per module:

  | module | maker 4573 at `c2ed568c` | door 4576 at `c2ed568c` |
  |---|---:|---:|
  | `test_send_deferral` | 6 | 6 |
  | `test_cascade` | 10 | 10 |
  | `test_cascade_cancel` | 18 | 18 |
  | `test_cascade_wire` | 11 | 11 |
  | `test_full_loop_rehearsal` | 1 | 1 |
  | `test_living_loop` | 20 | 20 |
  | `test_notice_page` | 18 | 18 |
  | **total** | **84** | **84** |

  Every figure equals the maker's. Against main's 96, the batch removes 12.
- **`python3 tools/archmap.py --check`** on the clean worktree: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc 0.
- **`check_landing` against current main.** `python3 evals/check_landing.py --base 12c32372f789ede7bfac8d35fc22a2e88f0478b7 --head HEAD` ran as its own command and returned rc 1. Verbatim: `check_landing: ✗ REFUSED — git did not confirm base 12c32372f789 as an ancestor of head HEAD. Both shas are in this checkout, so this is the range as given.` It is refused on ancestry: the branch sits on `96a6c051`. See A2.
- **`check_landing` against the branch's own base, for the content.** `python3 evals/check_landing.py --base 96a6c05129f70a03cc4f224ec58ea096cd113305 --head HEAD` returned rc 0. Verbatim:
  - `check_landing: base 96a6c05129f7  head HEAD  2 commit(s)  7 path(s)`
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer`
  - `• trailers: ✓ 2 commit(s), parsed by \`git interpret-trailers --parse\``
  - `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`
  - `• person-data: ✓ clean over 96 added line(s) in 4 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`
  - `check_landing: ✓ all five checks clean`
- **The cut onto current main, trialled without a worktree.**
  - `git merge-tree --write-tree --merge-base 96a6c051 12c32372 c2ed568c` returned rc 0 and printed one tree, `b08f4d850d45b9d556bedc31ed759677cdd3e98c`, with no conflict.
  - Against `12c32372`, that tree's numstat is the branch's exactly.
  - Its `+`/`−` lines are `cmp`-equal to `git diff 96a6c051 c2ed568c`'s (rc 0).
- **Clean, and nothing of mine left running.**
  - `git status --porcelain` read 0 lines after every run and before the worktree was removed.
  - `db_util` left my container `Up` after the last module. `docker rm -f -v spine-intake-test-pg-4576` returned rc 0, and `docker ps -a … | grep -c 'spine-intake-test-pg-4576'` now gives `0`.
  - `pgrep -f door-4576` gives 0.

## 6. The register entry (maker 4573's §6), against the bytes

**True to the bytes:**
- The heading's twelve removed, ten folded, two deleted naming E, and four restored (§0, §4).
- All nine comment-only FOLD names, the one assertion-added FOLD, and both DELETEs' full names: `test_send_deferral.Deferral.test_a_row_whose_clock_HAS_passed_is_SENT` and `test_send_deferral.Deferral.test_the_release_sweep_LEAVES_A_ROW_THAT_IS_NOT_YET_DUE`. Each matches `removed.py` character for character.
- The DELETEs' E is given as LL (`test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`), with FL beside it, and the G3b report's own words are quoted as the ground.
- `DAY` is named, "used only by the first FOLD above". At `96a6c051` its only use is `test_cascade.py:99`, inside `test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback`.
- The four restored tests, with their grounds.
- The counts: 14 → 10, 12 → 11, 22 → 18, 9 → 6, three modules unchanged, and 96 → 84 (−12).
- The commits.
- **The revert, measured by me.** In the throwaway worktree at `c2ed568c`, `git revert --no-commit c2ed568c 135e65bc` returned rc 0. `git diff --cached --stat 96a6c051` then printed 0 lines, and `git diff --cached --shortstat HEAD` printed ` 7 files changed, 209 insertions(+), 96 deletions(-)`. `git revert --abort` returned rc 0, and the tree was clean at `c2ed568c` afterwards. The revert line names `DAY`.

**Not quite true:** three phrases, all records (A1).

## 7. The walls

- **Fictional data only.**
  - `check_landing`'s person-data check is clean over the 96 added lines (§5).
  - The four restored tests are main's bytes. Their literal values are 555-01xx numbers and `example.edu` addresses.
  - I quote no key and no person-data. I did not print the commit author's address.
- **No sealed path.**
  - `git diff --name-only 96a6c051 c2ed568c` lists seven paths, all under `packages/spine/tests/`.
  - `tools/session.py`'s `SEALED` list at the tip (`:108–121`, twelve paths) contains none of them.
  - Nothing lies under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*` or `.env`.
- **My own conduct.**
  - I opened nothing walled and never touched the vault.
  - My one tree search was `git grep -n 'WEBHOOK_is_IDEMPOTENT_on_the_ESPs_RETRY' e04556f5 -- exchange/investigations/testing-inventory-INV-4507.md ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. It printed one line of that inventory file.
  - There was no `cd` in any chain and no `&`.
- **My slips, disclosed.**
  1. `git archive c2ed568c | tar -x` into my scratch, done to import the shard partitioner, extracted every tracked directory, walled ones included. I opened none. A top-level `ls` printed their names, and I deleted the extract (`rm -rf`, rc 0).
  2. My first copy of `THE_HANDOFF.md` was written at the scratchpad root as `4576_prep_handoff.md` and moved into `4576/` by the same command. The name was worker-prefixed.
  3. My first `git fetch` was piped to `tail`, which hid its exit status. It gated nothing. The second fetch recorded `fetch_rc=0`.

## BLOCKING

**None.**

## Advisory

- **A1. The register entry (maker 4573's §6) is true to the bytes except for three phrases.**
  - "Its σ D4565-D reddens LL `:929` … at the tip." `:929` is door 4565's line at `135e65bc`. The cure added five comment lines above it, so at `c2ed568c` the same assertion, `self.assertEqual(sorted(mail.sent), …)`, is at `test_living_loop.py:934`. I established this by reading; I did not re-run σ D4565-D. The fix is to say "at `135e65bc`" or to cite `:934`.
  - "fold comment blocks … each with a `ponytail:` line naming what is not carried." NP's line (`test_notice_page.py:715–720`) now names nothing as not carried: it names the two restored tests that carry the `critical` sub-case and the stamp.
  - "Its re-check of `c2ed568c` … owed." The re-check is this door's, door 4576's, because door 4565 could not be resumed. The doors line should name door 4576 and carry this verdict. The bypass door's verdict is still owed.
- **A2. `check_landing` against current main refuses on ancestry, so the landing must be cut from current main and re-gated.**
  - The refusal is quoted in §5: the branch is on `96a6c051`, and main is `12c32372`.
  - The maker pushed on the same checker run against the pinned base and left that call to the orchestrator (its §7 item 1). My run on the pinned base is clean in all five checks.
  - The `merge-tree` trial onto `12c32372` is conflict-free and carries the branch's lines exactly (§5).
  - Main's `test_living_loop.py` now differs from the base in `FakeProvider.close`, a fake defined in the same module. So the one-process run of the seven modules, and `check_landing --base <then-current main>`, belong on the actual cut, per the landing-branch rule. I did not run them there.
- **A3. Each fold block's announcing sentence still lists a restored test among "the tests it replaces", and the line below corrects it.**
  - This happens five times: WH `:672`, LL `:892`, `:915` and `:943`, and NP `:710`.
  - Each block's own `ponytail:` or added line says "restored, not replaced", so no reader is misled for more than a few lines.
  - It is the §3.15 shape (the sentence that announces), in comments. The maker disclosed it (its §7 item 2: "I did not edit the fold lists themselves"). Cure it optionally at the landing, e.g. "the tests it replaces, or names beside a restored one".
- **A4. Door 4565's A1, A2, A3, A7 and A8 were not acted on by the cure, which is right: they are records matters outside it.**
  - I carry them forward unjudged.
  - Door 4565's A7 is about the maker 4554 report's copy on the evidence branch, if it ever lands outside `evidence/`.
  - Door 4565's A8 is about the ceilings no catalogue σ probed. See Could not verify.

## Could not verify

- **The rest of E\* under σ B, C, F and G.** I ran the module sets door 4565 ran. Those are every module its trace and its `git grep` at `135e65bc` found reaching the sabotaged function. I did not run all 195 E\* and did not re-trace at `c2ed568c`. The cure adds only test code, so reach should be unchanged, but a path neither the trace nor the grep sees would escape me as it would have escaped door 4565.
- **Modules on main that the tip lacks.** `test_journey_4_maintainer_recovers` (`bc351064`) and `test_rls_probe` (`6d638edd`, `10f6921d`, `12c32372`) ran under no σ here.
- **The landing cut.** The seven modules were not run on current main plus the two commits (A2).
- **The ceilings door 4565 did not probe, and I did not either.** Whether each had signal is not established:
  - the reason texts ("staggered", the immediate leg's `None`, FL's "unclassified");
  - the window's minute arithmetic and the 08:01 boundary (#4);
  - a held row's `queued` state after `resume_send` (#29);
  - the retried row's unchanged clock (#15);
  - a duplicate bounce's log silence (#13);
  - also #7's `queued`-with-a-clock and `deferred` assertions under a σ aimed at them alone.
- **σ D4565-D at `c2ed568c`.** The register's `:929` is mapped to `:934` by reading, not by a run.
- **G4a, G4b and G5's lost per-test ledgers.** The "met" readings for the remaining rows rest on the hand's reading for those groups, as door 4565 said. That is outside this re-check.
- **CI's interpreter.** Every run here is local `Python 3.14.3`, and CI pins 3.12. A local green is a necessary witness, not a sufficient one.

## Cost

- **Tokens:** about 0.24 M by this session's context counter: 15,000,000 at the brief, about 14,760,000 at this write.
- **Tool uses:** about 75.
- **Wall:** 02:39 → about 03:13 IST on 2026-09-26, about 34 minutes.
- **Machine:**
  - 20 runs, all serial on worker 4576, totalling 1,537.4 s of test wall-clock by the run records' `wall` fields;
  - 14 of them with a σ applied, each one hunk, restored sha-equal, tree clean;
  - 5 green runs with the σ removed;
  - 1 one-process suite.
- **Agents:** none spawned. Nothing delegated.

SAFE

---

## Appended 2026-09-26, about 14:45 IST: the re-check of maker 4622's `c02f1bad` (the `SAFE` above was for `c2ed568c`; the verdict at the end of this file is for `c02f1bad`)

*Door 4576 (Claude Opus 5.5, report-only). The coordinator asked me to confirm the notify share once more, on maker 4622's restore commit. I made none of this commit.*

*Method:*
- *I read maker 4622's report (§2, §3, §4's notify rows, §6's notify paragraph) and door 4571's report (§3a, FINDINGS 1–4, A5) as claims.*
- *Every σ ran in my own detached throwaway worktree, `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4576-batch-notify-c02f`, made at `c02f1bad`. That worktree is now removed (`git worktree remove`, rc 0, `git status --porcelain` 0 lines just before).*
- *I ran as worker `4576` with container `spine-intake-test-pg-4576`. `db_util` left it `Up`, and `docker rm -f -v` removed it (rc 0). `docker ps -a … | grep -c pg-4576` now gives `0`.*
- *I spawned no agents.*

*Records are in `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4576/r2/`: `sab2.py`, `byteeq2.py`, `shape2.py`, `delcheck2.py`, `sigma/` (the six σ diffs, copied read-only from `4571/sigma/` and `4622/sigma/`), `runs/<tag>.{log,json}`, `cl_base.out`, `cl_main.out` and `mergetree.out`. That scratch is volatile, so every line relied on is quoted here.*

### R0. The tip and the bytes

- **Pinned.** At 14:33 IST, `git fetch origin` (rc 0) gave `origin/claude/batch-notify-4573` = `c02f1bad656e7ad3d616627c1e1ae0ad8fa33396` and `origin/main` = `47c82414f79afe2a290f63de1f1d05cc80a4c60f`. `git log --oneline -4` reads `c02f1bad` → `c2ed568c` → `135e65bc` → `96a6c051`, so there is one new commit on the tip I passed.
- **The new commit's numstat.** `git diff --numstat c2ed568c c02f1bad`: `test_cascade.py` 43/0 · `test_cascade_cancel.py` 71/5 · `test_full_loop_rehearsal.py` 4/2 · `test_living_loop.py` 18/4. This equals maker 4622's §1 row.
- **No product byte.** `git diff --stat 96a6c051 c02f1bad -- ':!packages/spine/tests'` prints 0 lines. So the σ below ran on `96a6c051`'s product bytes, which are `c02f1bad`'s.
- **Every changed line classified (`shape2.py` over `git diff -U0 c2ed568c c02f1bad`).**
  - 98 added lines lie inside the five restored functions or `DAY`.
  - 5 added lines are blank, 33 are added comment lines, and 11 are removed comment lines.
  - `violations 0`: no non-comment line is added or removed anywhere else.
- **Main → tip.** `delcheck2.py` printed `deleted non-blank lines outside removed tests/DAY: 0`. The only non-comment additions from main to the tip are still WH's `gateway_accepted` assertion and NP's read and `dispatched` check, as in §0 above.

### R1. Byte-equal to `96a6c051`, by my own extraction

`byteeq2.py` takes each function's exact text by `ast` (first decorator or `def` line to `end_lineno`), and `DAY`'s assignment with its comment line, from `git show <rev>:<path>`. It compares the full texts and hashes them with sha256. Its output, verbatim:

```
[new] test_cascade.py::Cascade.test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback  96a6c051 L98-115 8a3fe9c34063399d  c2ed568c ABSENT  c02f1bad L98-115 8a3fe9c34063399d  equal_main_tip=True
[new] test_cascade.py::Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED  96a6c051 L141-153 5da20b6d002132ea  c2ed568c ABSENT  c02f1bad L131-143 5da20b6d002132ea  equal_main_tip=True
[new] test_cascade.py::Cascade.test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held  96a6c051 L224-230 9598dec589475676  c2ed568c ABSENT  c02f1bad L214-220 9598dec589475676  equal_main_tip=True
[new] test_cascade_cancel.py::CascadeCancel.test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN  96a6c051 L459-485 84f96d9ac817694d  c2ed568c ABSENT  c02f1bad L443-469 84f96d9ac817694d  equal_main_tip=True
[new] test_cascade_cancel.py::CascadeCancel.test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL  96a6c051 L487-517 be7873ada36b34b0  c2ed568c ABSENT  c02f1bad L471-501 be7873ada36b34b0  equal_main_tip=True
[4573] test_cascade.py::Cascade.test_URGENT_goes_PARALLEL_and_ignores_the_window  96a6c051 L61-70 83d8f74d2fba8ea4  c2ed568c L59-68 83d8f74d2fba8ea4  c02f1bad L61-70 83d8f74d2fba8ea4  equal_main_tip=True
[4573] test_cascade_wire.py::CascadeWire.test_ROUTINE_in_the_window_holds_BOTH_legs_to_the_windows_end  96a6c051 L246-266 eca7c75b79e7ff77  c2ed568c L246-266 eca7c75b79e7ff77  c02f1bad L246-266 eca7c75b79e7ff77  equal_main_tip=True
[4573] test_cascade_wire.py::CascadeWire.test_the_ACCEPT_MOMENT_is_stamped_ONCE_and_NEVER_RE_DATED  96a6c051 L580-631 9cf0830e4dc16bff  c2ed568c L561-612 9cf0830e4dc16bff  c02f1bad L561-612 9cf0830e4dc16bff  equal_main_tip=True
[4573] test_cascade_cancel.py::CascadeCancel.test_an_EMAIL_MX_ACCEPT_does_NOT_cancel_a_queued_SMS_sibling  96a6c051 L547-567 fa202d8da48376a8  c2ed568c L471-491 fa202d8da48376a8  c02f1bad L531-551 fa202d8da48376a8  equal_main_tip=True
DAY (+its comment line)  96a6c051 L48-49 9f4c7a7565dfde97  c2ed568c ABSENT  c02f1bad L48-49 9f4c7a7565dfde97  equal_main_tip=True
ALL True
```

- The five new hashes equal maker 4622's `fnsha.py` lines. The four earlier ones are unchanged since §2 above.
- **No helper had to come back.** `shape2.py` finds no top-level name removed or added, main against tip, in any of the seven modules. Every restored test runs green in the one-process suite (R4), so every helper it calls exists.

### R2. Red first, by my hand, each restored test alone

**How each run was done.** Each σ was:
- copied from door 4571's `sigma/` (O1–O4) or maker 4622's `sigma/` (A5-N1b and A5-N29);
- checked as one hunk and applied by `git apply`;
- run with `SPINE_TEST_WORKER=4576`;
- restored by `git checkout --`, with the sha256 compared and `git status --porcelain` asserted empty before and after.

All six σ runs recorded `hunks 1`, `restored True` and `clean_after True`. Each diff's sha256/16 equals the one door 4571 and maker 4622 print. Each middle sha below equals theirs, except N29's, which maker 4622 did not print.

| σ (diff sha16; file before → σ → after) | restored test, RED on `c02f1bad` (failing line, verbatim) | GREEN, σ removed |
|---|---|---|
| **O1** `ab4537398ecedbce`; `cascade.py` `67d2ee066a6818b1 → f3565b5cd16274cb → 67d2ee066a6818b1` | #2 `test_cascade.Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED`: `Ran 1 test in 0.000s` `FAILED (failures=1)`, `test_cascade.py:140` `AssertionError: unexpectedly None : an unclassified notice skipped quiet hours silently` | `Ran 1 test in 0.000s` `OK` |
| **O2** `cc47cdb45a30ca16`; `cascade.py` `67d2… → 617414f0d1a9d1dc → 67d2…` | #4 `…test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held`: `Ran 1 test in 0.001s` `FAILED (failures=1)`, `:219` `AssertionError: datetime.datetime(2026, 8, 8, 15, 0, tzinfo=datetime.timezone.utc) is not None : 08:01 local was treated as quiet hours` | `Ran 1 test in 0.000s` `OK` |
| **O3** `571faa315673ec0d`; `send.py` `10034e354ba8202a → 1e81edb14b4d47f7 → 10034e354ba8202a` | #13 `test_cascade_cancel.CascadeCancel.test_a_DUPLICATE_BOUNCE_takes_the_SILENT_IDENTITY_RETURN`: `Ran 1 test in 16.088s` `FAILED (failures=1)`, `test_cascade_cancel.py:463` `AssertionError: Unexpected logs found: ["WARNING:packages.spine.api.app:email webhook: failed event refused — a 'email' delivery at 'failed' has no lawful move for a provider 'failed' — §5.6a licenses no such rung, and a late cont…` (cut by my driver at 260 characters) | `Ran 1 test in 16.163s` `OK` |
| **O4** `133f63cb150ebb1c`; `send.py` `1003… → 181fc5421183eb32 → 1003…` | #15 `…test_a_REPEATED_delivery_event_CHANGES_NOTHING_AT_ALL`: `Ran 1 test in 16.464s` `FAILED (failures=1)`, `:500` `AssertionError: datet[20 chars], 26, 9, 7, 6, 684962, … != datet[20 chars], 26, 9, 7, 6, 681807, … : the retry rewrote the row's clock` | `Ran 1 test in 16.405s` `OK` |
| **A5-N1b** `8a0fd482d8d989ed`; `cascade.py` `67d2… → 7af80ad98d4974ca → 67d2…` | #1 `test_cascade.Cascade.test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback`: `Ran 1 test in 0.002s` `FAILED (failures=1)`, `:113` `AssertionError: 'staggered' not found in '' : the stagger leg's clock is unexplained — an operator sees a wait and a blank` | `Ran 1 test in 0.000s` `OK` |

- The failing lines sit inside each restored function's range (R1). #2's `:140` differs from maker 4622's `:119` only because #1 and `DAY` were restored above it after its run, as its §3 says.
- **O2 does not depend on the wall clock for #4.** The test passes its own 08:01-local moment, so it fails at any hour.
- **What I did not re-run.** "Nothing in E\*" under O1–O4 is door 4571's measurement at `e4b8af5e` (W-O1…W-O4: 48 and 34 modules, `OK`). "Its 48-module reach set green" under N1b is maker 4622's, at `c2ed568c`. Both are Could not verify below.

### R3. The seven remaining removals, and #29

- **Still removed (`shape2.py`, main against tip):**
  - #5 `test_cascade.Cascade.test_an_URGENT_notice_is_NEVER_blocked_by_the_missing_timezone`;
  - #8 `test_cascade_wire.CascadeWire.test_URGENT_with_NO_campus_clock_still_SENDS`;
  - #18 `test_cascade_cancel.CascadeCancel.test_an_MX_ACCEPT_moves_the_email_row_UP_ONE_RUNG_NEVER_TWO`;
  - #19 `…test_the_WEBHOOK_carries_an_MX_accept_to_the_record`;
  - #25 `test_send_deferral.Deferral.test_a_row_whose_clock_HAS_passed_is_SENT`;
  - #29 `…test_the_WIRE_REFUSES_a_row_whose_clock_has_NOT_PASSED`;
  - #30 `…test_the_release_sweep_LEAVES_A_ROW_THAT_IS_NOT_YET_DUE`.
  - That is 1 + 1 + 2 + 3 = 7: 5 folded (#5, #8, #18, #19, #29) + 2 deleted naming E (#25, #30). Nothing else moved (R0).
- **#29 under A5-N29, driven by me.** The σ is `0f048cdff173a76a`; `send.py` goes `10034e354ba8202a → 22a98daea9510a8e → 10034e354ba8202a`, restored and clean. It ran over the two loop E\* tests and the whole of `test_send_deferral`: `Ran 8 tests in 37.934s`, `FAILED (failures=3)`.
  - `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` fails at `test_living_loop.py:939` with `Lists differ: [<three fictional example.edu addresses>] != []`. That is the `mail.sent == []` line, the first code line below the fold note that cites this σ.
  - `…test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it` fails at `:1413` with `Lists differ: [<three 555-01xx numbers>] != []`.
  - The kept `test_send_deferral.Deferral.test_A_HELD_ROW_IS_RELEASED_and_is_NOT_STRANDED_FOREVER` fails at `:178`.
  - With the σ removed: `Ran 8 tests in 38.896s` `OK`.
  - So maker 4622's "the living loop's two E\* tests go red under it" holds on these bytes.
- **Is keeping #29 folded right? Yes, on the evidence and by my own reading.**
  - #29 (at `96a6c051`, `test_send_deferral.py:146–160`) asserts two things after `resume_send` on a row held six hours: nothing was sent (`:154`), and the row still reads `queued` (`:160`).
  - At the tip, `resume_send` (`send.py:1058–1104`) selects no rows of its own. It calls `_drive_queued` and then `_activate`, and `_activate` (`:1037–1055`) updates `spine.notices` only.
  - `release_deferred`'s scan (`:1158–1168`) also hands every due notice to `_drive_queued`.
  - In `_drive_queued`, the only SELECT that picks rows to move is `:919–925`, gated on `deferred_until <= now()`. Every later write (`_move` to `sending`, and the consent withhold at `:985–989`) touches selected rows only.
  - `git grep 'UPDATE spine.delivery_projections' c02f1bad -- db/migrations` finds 0 lines.
  - **So** a one-hunk σ that moves #29's held row must go through that shared SELECT. Once selected, the fixture's SMS row has a seam and no STOP, so it is sent: #29's `:154` goes red with it. The same SELECT drives the living loop's beats. Both σ known to redden #29, G3b-050 and A5-N29, redden LL (door 4565's §3; R3 above).
  - **The limit of that.** A σ that released rows held for hours but not rows held for minutes would reach #29 without the loop. It needs a contrived constant or condition, not one of the doctrine's ordinary classes, and I cut none. The fold is established for the σ that have been cut, not for every σ.
- **The comment lines, read whole at `c02f1bad`.** Each is true where it names a restored test:
  - **FL `:676–686`.** #2 is "restored beside this fold, not replaced" and carries the "unclassified" reason: O1 reddens #2.
  - **LL `:889–907`.** "Every test listed above is restored": #1, #2, #4 and #7 all exist at the tip (R1). O1 reddens #2, O2 reddens #4 and N1b reddens #1.
  - **LL `:925–938`.** The N29 note (the next code line, `:939`, is where LL goes red), and #1 "restored too".
  - **WH `:738–748`.** #15 carries the retried row's clock: O4 reddens it.
  - **WH `:757–766`.** "The second" listed test (#13) carries the log silence (O3), and "the first" (#15) the clock (O4).
  - Every "nothing in E\*" is attributed to door 4571's runs, which is where it was measured.
  - The one concession left in the seven files is `test_living_loop.py:928–930`: "A held row's `queued` state after `resume_send` is not re-asserted here". It is true, and the note beneath it now gives the probe.
  - `git grep -c '[⌁⚑]'` over the four changed files prints nothing.

### R4. The suite, the instruments, the cut

- **Order.** `evals/statespec_shards.py`, imported from the worktree (its `main` not run), gave `modules 129 shards [22, 22, 22, 21, 21, 21] problems []`. The touched modules sit at the same positions as in §5 above.
- **One process, in that order, `SPINE_TEST_WORKER=4576`, no σ.** `Ran 89 tests in 123.813s` · `OK`. `permod.py` counts per module:
  - `test_send_deferral` 6
  - `test_cascade` 13
  - `test_cascade_cancel` 20
  - `test_cascade_wire` 11
  - `test_full_loop_rehearsal` 1
  - `test_living_loop` 20
  - `test_notice_page` 18
  - Total 89 = main's 96 − 7.
- **`python3 tools/archmap.py --check`:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc 0.
- **`check_landing` against the branch's base.** `python3 evals/check_landing.py --base 96a6c05129f70a03cc4f224ec58ea096cd113305 --head HEAD` ran as its own command, rc 0:
  - `check_landing: base 96a6c05129f7  head HEAD  3 commit(s)  7 path(s)`
  - sealed set `✓ none of the 12 sealed paths touched, no never-open lane touched`
  - append-only `✓`
  - trailers `✓ 3 commit(s)`; `c02f1ba`, `c2ed568` and `135e65b` each declare `unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 96a`
  - digests `✓`
  - `• person-data: ✓ clean over 118 added line(s) in 4 file(s)`
  - `check_landing: ✓ all five checks clean`
- **`check_landing` against current main.** `--base 47c82414f79afe2a290f63de1f1d05cc80a4c60f` returned rc 1: `check_landing: ✗ REFUSED — git did not confirm base 47c82414f79a as an ancestor of head HEAD.` It is refused on ancestry, as before.
- **The cut, trialled without a worktree.**
  - `git merge-tree --write-tree --merge-base 96a6c051 47c82414 c02f1bad` returned rc 0 with tree `bf892164e65cf9246b0a3c2d0c15b687ad6d0a2d` and no conflict.
  - Its `+`/`−` lines against `47c82414` are `cmp`-equal to `git diff 96a6c051 c02f1bad`'s (rc 0).
- **What main changed since the base.** `git diff --stat 96a6c051 47c82414 -- packages/spine/notify/ …` shows:
  - `notify/send.py` +128 lines (`7871beea`, `e25ac26b`: every email carries an opt-out link, ruling 116);
  - `compose.py`, `correction.py`, `dispatch.py` and `lifecycle.py` also changed;
  - `test_notice_page.py` +379 lines, and `test_living_loop.py` (`9d8b22ca`);
  - `cascade.py` is unchanged.
  - Each σ target string I used in `send.py` still occurs once at `47c82414` (`grep -cF` → 1 for `if to == "carrier_delivered":`, `("email", "delivered", "dispatched"): "gateway_accepted",`, `("email", "failed", "failed"): "failed",` and `(deferred_until IS NULL OR deferred_until <= now())`). Nothing was run on the cut.

### R5. The walls

- **Fictional data only.** Person-data is clean over 118 added lines (R4). The restored bytes are main's own. I elided the fixture addresses and numbers above, quote no key and no person-data, and did not print the author's address.
- **No sealed path.** `git diff --name-only 96a6c051 c02f1bad` lists the same seven paths under `packages/spine/tests/`, none on `SEALED`.
- **Nothing walled opened.** This round I extracted no archive (the shard partitioner was imported from the worktree). There was no `cd` in a chain and no `&`, and the fetch wrote to a file with no pipe.
- **One slip.** One `git show 47c82414:packages/spine/notify/send.py packages/spine/notify/cascade.py` returned exit 1: the second path is not a revision. It read nothing walled. The `send.py` counts in R4 came from its first half. That `cascade.py` is unchanged on main comes from the `--stat`, not from that command.

### R6. On `c02f1bad`: BLOCKING, advisory, could not verify

**BLOCKING on `c02f1bad`: None.**
- Door 4571's FINDINGS 1–4 (O1–O4) are cured in the notify share: each restored test is byte-equal to main and red alone under its σ on these bytes.
- Row #1 of door 4571's A5 is restored red-first under N1b.
- #29's fold is borne out under N29 by two E\* tests.
- Every changed line is a restored function, `DAY`, a blank or a comment.

**My earlier advisories, against this commit:**
- My earlier **A1** is superseded in part. Maker 4622's §6 notify paragraph ("re-checked SAFE by door 4576") answers A1's third phrase. Its first two phrases apply only if maker 4573's §6 text is still used (see A6).
- My earlier **A2** stands and widens (A7).
- My earlier **A3** stands and widens (A5).
- My earlier **A4** stands unchanged.

- **A5. Four of the seven fold blocks now fold nothing: every test they list is restored.**
  - The four are LL's σ 009 block (`:889–907`: #1, #2, #4, #7), LL's rung-loop block (#10), FL's block (`:676–686`: #2) and WH's second block (`:757–766`: #13, #15).
  - Each still opens "as it reddened the tests it replaces" before saying "restored, not replaced". They are comments only, and true once read to the end.
  - The landing could shorten them to what the E line witnesses. The blocks that still fold something are LL N2 (#29), NP (#5, #8) and WH's first (#18, #19).
- **A6. Maker 4622's §6 notify paragraph is true to the bytes as far as I measured.**
  - It says "removes 7 tests in 4 modules: 5 folded and 2 deleted naming E; restores 9 byte-equal", with 16 = 7 + 9. R1 and R3 bear this out.
  - It has no revert line. The share's revert is now `git revert c02f1bad c2ed568c 135e65bc`, newest first. By construction it returns the seven files to `96a6c051`, `DAY` included, but I did not measure it this round.
  - The register should carry that line in place of maker 4573's two-commit one, and should name `DAY` as restored by `c02f1bad`, not only by the revert.
- **A7. The cut onto current main moves the notify product under these tests.**
  - `47c82414` changes `notify/send.py` (+128), four other notify modules and `test_notice_page.py` (+379). The merge is clean and the branch's lines carry over exactly (R4).
  - The seven modules in one process, and `check_landing --base <then-current main>`, belong on the actual cut. The O1–O4 and N1b red-first runs are worth repeating there on the new `send.py`.

**Could not verify on `c02f1bad`:**
- **The reach sets under O1–O4 and N1b.** "Nothing in E\*" is door 4571's (at `e4b8af5e`) and maker 4622's (at `c2ed568c`). I re-drove each restored test red alone, as asked, not the sweeps.
- **#29 alone at `96a6c051` under N29.** That is maker 4622's run (`:154`). My reading in R3 covers the σ classes I could name, not every σ.
- **The batch on current main's product bytes** (`47c82414`), as A7 says.
- **The console and engine commits of maker 4622.** They are outside this re-check.
- **CI's interpreter.** Every run was local `Python 3.14.3`; CI pins 3.12.

### R7. Cost (this re-check)

- **Tokens:** about 0.09 M by the context counter: about 14,753,000 at the coordinator's message, about 14,660,000 at this write.
- **Tool uses:** about 25.
- **Wall:** 14:33 → about 14:46 IST.
- **Machine:** 13 runs, serial on worker 4576, totalling 268.8 s by their `wall` fields: 6 with a σ (each one hunk, restored sha-equal, tree clean), 6 green without it, and 1 one-process suite.
- **Agents:** none spawned. Nothing delegated.

SAFE
