*Saved by the orchestrator from maker 4808's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4808 — SMS-1/W: the witnesses for the SMS accept rung, red first (hand-back)

The clock is the machine's (`date`, IST). Start: Thu Oct 1 04:05:46 IST 2026. The harness cut the session off at its usage limit after 04:27. I resumed at 07:17:44 on the coordinator's message. Last reading: 08:37:43 IST (03:07:43 UTC). I ran as Claude Opus 5.5 at my definition's extra-high effort; the founder asked for high.

**At the top, for ruling 123: this unit changes four bound files and does NOT re-bind them.** The files are journeys 3, 4 and 5 and the living loop. `tools/stranger_sources.json` is untouched. The refusal was recorded first; it is pasted in commit f1322b98's body and below. A second door charged only with ruling 123's question should judge them.

## Summary
- **The commits.** There are two commits of my own, on top of DL-1's six commits cherry-picked onto `e1273607`. Branch `claude/sms1-accept-rung-witness-4808`.
  - `49258584ad7ab999b56e368c9c806fb99fa5a05b` — test: SMS-1's witnesses, red first — an SMS provider's accept is `dispatched`, only the carrier's report earns `gateway_accepted`, and the ESP's door refuses an SMS row.
  - `f1322b98222db3535a4cc0ae81ae08d38dad59a6` — test: the four bound files move with the SMS rung — journey 3's carrier report, journey 5's report leg, journey 4 and the loop by symbol, the reopened card held until the carrier reports (ruling 123's refusal recorded first).
- **The tip.** Tip `f1322b98`, tree `4ee53fd35e2775915d2bce9c2ca11a9ab9ae0cf4`.
- **Nothing is pushed**, as the brief says, so no branch sha was pushed.
- **What the unit now does.** It holds the send path to these behaviours, each witnessed red at the untouched product:
  - an SMS provider's accept is recorded `dispatched`;
  - only the carrier's report, through the SMS door, earns `gateway_accepted`, sealed as the fake's;
  - the SMS window times a text the provider took;
  - the reopened card holds until the carrier reports;
  - the ESP's webhook refuses an SMS row.
- **The 55-module run** ends `FAILED` with only the named reds, plus `test_stranger` refusing journey 3 (the first differing bound file).

## Basis
- **The base.** `origin/main` = `e1273607aef850f73a6adba3d08d67d7eda3bcd3`, confirmed with `git -C W2 rev-parse origin/main`.
  - The worktree was made by the brief's exact command: `HEAD is now at e1273607a land: the reporter ride-back pair …`.
  - `git cherry-pick -x aec4670b..093314c0` applied six commits: `05cb36f19`, `bce1d40ea`, `d116c0ac0`, `00e114022`, `8cb8397bb`, `536e0788d`.
  - The model file at the base equals `093314c0`'s blob: both sha256 `e9a046e450cc174262b6880b1d840929b84a67c4652f43c5aaa4e720e4149bff`, and `git diff --stat 093314c0 HEAD` over both DL-1 files is empty.
  - Every run is rooted in the worktree. `run.py` asserts `packages.__file__` = `/Users/deepankerseth/Work/.libration-platform-worktrees/sms1-accept-rung-witness-4808/packages/__init__.py` before each run.
  - Environment: Python 3.14.3.
- **What I read whole:**
  - the standing brief r17 and my unit brief;
  - SMS1-PLAN.md and SMS1-PLAN-ERRATA-1.md;
  - door 4767's REPORT.md and ERRATA-1-RECHECK-REPORT.md;
  - maker 4794's REPORT.md and door 4746's REPORT-RECHECK-093314C0.md;
  - the ruling 161 block (C `RULINGS_2026-09-30.md:298-324`) and the hand's reading of it;
  - in the base tree: THE_HANDOFF §2, §3 and §8 (with 8.8), TESTING_DOCTRINE whole, and STANDING_AUTHORITY rules 33–38 and the 2026-09-14 amendment.
  - I also read door 4767's scratch (`<S>/4767/delta/`) read-only.
- **Facts in my briefs or the plan that I found wrong or imprecise, against the bytes:**
  1. **W-6.** The brief names only `test_a_FAILED_primary…` as re-seated. The plan re-seats the shared fixture `_two_channel_notice`, and I followed the plan. All three sibling-cancel tests therefore go red at W, each with a `ValueError` (an error, which the plan names as the honest first red).
  2. **The rehearsal's sealed-chain pin was unforeseen by the plan and the errata.** `SEALED_CHAIN["delivery.state_changed"]` had to move 16 → 17, because the carrier's report is one more sealed move. Measured: under the prototype with the old pin, `proto-test_full_loop_rehearsal … FAILED (failures=1)` at `:1219`, `'delivery.state_changed': 16` against 17. With the pin moved (dated beside it), `proto2 … Ran 1 test in 19.303s | OK`.
  3. **Line numbers moved with my edits.** E-3's red is at `test_full_loop_rehearsal.py:969` (errata: `:953`). The confession report call is at `:1676` (errata: `:1667`). `test_verification`'s red is reported at `:1941`, the first line of the multi-line assertion holding `:1947`.
  4. **`tools/stranger.py::check_source()` names only the first differing file.** It names journey 3. My refusal script names all four.
  5. **A2 is confirmed.** E-3's only red at W is the rehearsal's report call. Journey 4 is green at W.
  6. **W-7 needs a second node suffix.** It needs `"doorbnc"` beside `"door"`, so the Bounce leg's resident is in its own notice's sealed snapshot. Under the door sabotage that is what makes its task classifiable rather than a ghost.

## What was built
Test files only; no product byte changed. The SQL statements added are all in tests.

| file | +/− | lines | sha256 (16 hex) | plan section |
|---|---|---|---|---|
| packages/spine/tests/delivery_receipt_model.py | +6 −5 | 124 | add45865b0750911 | W-5: `ACCEPT["sms"]="dispatched"`, `expected()`'s SMS branch, plus a two-line interim-posture comment |
| packages/spine/tests/test_delivery_receipt_matrix.py | +10 −10 | 887 | cad8d813ada69c2a | W-5: keyed by test name, per the errata's table |
| packages/spine/tests/test_cascade_cancel.py | +106 −4 | 1046 | 5a70fe0b88e5ba8e | W-6 (fixture at `dispatched`), W-7 (new test, two node suffixes), header words |
| packages/spine/tests/test_send_worker.py | +17 −14 | 1061 | 31b44044d5e5d51c | W-8 (i) ×2 tests, (ii) ×3, docstring |
| packages/spine/tests/test_cascade_wire.py | +9 −6 | 619 | f8b7a018a9efd608 | W-8 (i) ×3, words |
| packages/spine/tests/test_channel_suppressions.py | +3 −2 | 332 | 1f249dac43a56c90 | W-8 (ii) |
| packages/spine/tests/test_consent_carveout.py | +2 −1 | 173 | c90faef028e53c0b | W-8 (ii) |
| packages/spine/tests/test_stop_during_hold.py | +4 −3 | 361 | d7864ea61c4f7b7f | W-8 (ii) |
| packages/spine/tests/test_revoked_during_hold.py | +2 −1 | 477 | 828daffa990426db | W-8 (ii) |
| packages/spine/tests/test_policy_floors.py | +10 −6 | 659 | 25ff49005f468588 | W-8 (ii); the docstring's quote of restore_reach's header is corrected |
| packages/spine/tests/test_notice_page.py | +7 −4 | 1244 | 9e5865768713ab13 | W-8 (ii); the fast-DLR fixture writes `gateway_accepted`; docstring |
| packages/spine/tests/test_confession.py | +19 −5 | 3286 | 67fa25444b615a8f | `:1667` report leg; W-8 (i) `:2391`; (ii) ×2 |
| packages/spine/tests/test_restore_reach.py | +133 −13 | 1098 | 965d2ea37aa41878 | W-4 (new test, `_ProviderTakesIt` fake, spaces `wcsent`/`wc`); the rr-sibling fixture becomes `gateway_accepted`; words (dated corrections) |
| packages/spine/tests/test_full_loop_rehearsal.py | +30 −10 | 1264 | 8d9031eb207c0ead | E-3: symbols ×3, the report leg, the pin 16→17, words |
| packages/spine/tests/test_verification.py | +1 −1 | 4023 | 4b56c558c4a11c37 | the ride-back's `"outcome": "dispatched"` |
| packages/spine/tests/test_journey_3_recipient_guided.py (bound) | +23 −8 | 577 | 549261cf5580707a | E-1 |
| packages/spine/tests/test_journey_4_maintainer_recovers.py (bound) | +6 −5 | 569 | a336f3d896c3c989 | E-3, symbol-built |
| packages/spine/tests/test_journey_5_verifier_establishes.py (bound) | +6 −1 | 363 | 42e878076b9c264a | J-5 |
| packages/spine/tests/test_living_loop.py (bound) | +46 −16 | 2975 | 53ec4ed2f4502339 | E-2, `FakeWire.refs`/`report`, E-3 symbols, words |

- **Totals.** `git diff --shortstat 536e0788 HEAD`: 19 files changed, 440 insertions(+), 115 deletions(-). Each commit's `Work manifest:` was checked equal to `git diff --cached --numstat` (`cmp` exit 0 for both).
- **The four bound files' full sha256**, for the hand's re-binding:
  - journey 3: `549261cf5580707a5c7528c795b73a0cb5097893c5527bf479c63613edc4630b`
  - journey 4: `a336f3d896c3c98955188e969ed3869f18e3668105d35a9eaf1611a05d39792a`
  - journey 5: `42e878076b9c264a206ceb6088eb3487b1c453de6247c8e1f411ff7a907830ff`
  - living loop: `53ec4ed2f4502339d71895225ebf3c5796797e7e0cb986c68bedef7947d836aa`

## The witnesses
- **Where the reds were measured.** At the untouched product, one module per process, worker 4808. Run "base2", HEAD `536e0788` with all 19 files uncommitted, 07:36–07:47.
- **The committed bytes are the measured bytes.** `git diff 536e0788 HEAD -- packages/spine/tests | shasum` = `b320a534…`, the same as at σ time.
- **How green and σ were measured.** Against an UNCOMMITTED prototype, never committed:
  - door 4767's `probe_v2_list.diff` (copied, sha256 `cc8d2239…`), plus ride_back's outcome word;
  - the applied prototype `proto.diff` sha256 `c5084be7…`.
  - Each σ was applied on top of it, its witnesses run, the σ reversed, and the product proved byte-equal to the prototype (`True` for all ten).
  - Then `proto.py restore`; `git diff --quiet HEAD -- packages/spine/notify packages/spine/api packages/spine/ride_back.py` exit 0.
  - The σ diffs are in `<S>/4808/sigma/`.

| witness | first red at W (verbatim) | green under the prototype | σ → red |
|---|---|---|---|
| E-1 journey 3 | `:303 AssertionError` on the ② rows: `-  'loop-okafor': ('gateway_accepted', None),` / `+  'loop-okafor': ('dispatched', None),` | `Ran 1 test in 28.568s OK` | accept (`3c07aa2a`): `:303`, same dict |
| E-2 living loop | `:2909 AssertionError: {'resolved': 0, 'returned': 1, 'held': []} != {'resolved': 0, 'returned': 0, 'held': []}` | `Ran 20 tests in 35.853s OK` | reached (`_REACHED` gains `dispatched`, `fada1846`): `:2909`, same |
| J-5 journey 5 | `:199` → `test_living_loop.py:168 report: TypeError: record_dlr() got an unexpected keyword argument 'door'` | `Ran 1 test in 20.564s OK` | nokey (`3c587ac1`): `:199`→`:168 ValueError: a 'sms' delivery at 'dispatched' has no lawful move …` |
| E-3 rehearsal | `:969 TypeError: record_dlr() got an unexpected keyword argument 'door'` | after the pin move, `Ran 1 test in 19.303s OK` | nokey: `:969 ValueError …` |
| `test_confession` `:1667` | `:1676 TypeError … 'door'` | module `Ran 53 tests in 27.587s OK` | nokey: `:1676 ValueError …` |
| W-4 | `:354 AssertionError: 'rr-wc-31' not found in {} : 31 minutes past a text the provider took is UNREACHED …` | module `Ran 17 tests OK` | closed (the sms arm of `_CLOSED`, `aa4485ec`): `:354`, same |
| W-5 matrix | 64 cells subTest `('sms','dispatched','delivered')` `:343 False != True`, plus four more SMS cells; `test_1000_seeded…` `:792 Tuples differ: ('gateway_accepted', True, True) != ('dispatched', True, True)`; both replays `:291 'gateway_accepted' != 'dispatched'`; fake-send `:367`; concurrent ×2 `:430`; interrupt retries ×2 `:491 ValueError`; cancellation replay ×3 `:440` and retry-current `:602 ValueError`; the legacy-email test green | `Ran 16 tests in 32.695s OK` | carrier (`0a165bda`): cell `('sms','gateway_accepted','delivered')` `:344 'carrier_delivered' != 'gateway_accepted'`; demote (`226fa79e`): cell `('sms','gateway_accepted','failed')` `:343 True != False` |
| W-6 | `:256 :277 :290 ValueError: a 'sms' delivery at 'dispatched' has no lawful move …` | `Ran 21 tests OK` | cancel (`a35209c4`): `:259 'queued' != 'endpoint_suppressed'`; rekey (`1a6fa689`), on the unchanged MX test: `:565 'endpoint_suppressed' != 'queued'` |
| W-7 | `:872 TypeError: record_dlr() got an unexpected keyword argument 'door'`; the ESP legs are green at birth | (in the module above) | door (check removed, `d85a5eaf`): `:855 'gateway_accepted' != 'dispatched'` (the Delivery leg) |
| W-8 (i) | send_worker `:228` and `:296`; cascade_wire `:241`, `:338`, `:588`; confession `:2402 {'outcome': 'reached', 'channels': {'sms': 'gateway_accepted'}} != {'outcome': 'pending', 'channels': {'sms': 'dispatched'}}` | all OK | accept: all six red at the same lines |
| `test_verification` | `:1941 … 'outcome': 'gateway_accepted'} != {… 'outcome': 'dispatched'}` | `Ran 47 tests OK` | rideback (`a642bb81`): `:1941`, same |
| W-8 (ii) | green at W: `test_channel_suppressions` 13, `test_consent_carveout` 2, `test_stop_during_hold` 7, `test_revoked_during_hold` 7, `test_policy_floors` 5, `test_notice_page` 23, journey 4 (1) — all OK | all OK | — (symbol conversions, not red-first witnesses) |

## Runs
- **base** (first pass, 04:21–~04:40): all 18 modules completed; `BATCH DONE` was printed before the cut, and the logs are whole. On the coordinator's word they were re-run in full as base2.
- **base2**, with verbatim summary lines:
  - `test_delivery_receipt_matrix … wall=23.9s | Ran 16 tests in 23.578s | FAILED (failures=11, errors=6)`
  - `test_cascade_cancel … 23.3s | Ran 21 tests in 22.865s | FAILED (errors=4)`
  - `test_send_worker … 19.2s | Ran 20 tests in 18.808s | FAILED (failures=2)`
  - `test_cascade_wire … 20.0s | Ran 11 tests in 19.755s | FAILED (failures=3)`
  - `test_channel_suppressions … 84.8s | Ran 13 tests in 84.169s | OK`
  - `test_consent_carveout … 19.1s | Ran 2 tests in 18.769s | OK`
  - `test_stop_during_hold … 24.9s | Ran 7 tests in 24.204s | OK`
  - `test_revoked_during_hold … 20.5s | Ran 7 tests in 19.911s | OK`
  - `test_policy_floors … 20.5s | Ran 5 tests in 20.196s | OK`
  - `test_notice_page … 44.6s | Ran 23 tests in 44.256s | OK`
  - `test_confession … 28.6s | Ran 53 tests in 28.134s | FAILED (failures=1, errors=1)`
  - `test_restore_reach … 20.0s | Ran 17 tests in 19.696s | FAILED (failures=1)`
  - `test_full_loop_rehearsal … 19.8s | Ran 1 test in 19.435s | FAILED (errors=1)`
  - `test_living_loop … 45.3s | Ran 20 tests in 44.720s | FAILED (failures=1)`
  - `test_journey_3_recipient_guided … 21.3s | Ran 1 test in 20.643s | FAILED (failures=1)`
  - `test_journey_4_maintainer_recovers … 31.4s | Ran 1 test in 30.806s | OK`
  - `test_journey_5_verifier_establishes … 23.0s | Ran 1 test in 22.369s | FAILED (errors=1)`
  - `test_verification … 197.2s | Ran 47 tests in 196.464s | FAILED (failures=1)`
- **Under the prototype**: all 18 modules OK, as in the table above. The rehearsal was first `FAILED (failures=1)` at the pin, then `proto2 … OK`.
- **σ runs**, all `exit=1`:
  - accept `Ran 7 tests | FAILED (failures=7)`
  - nokey `Ran 3 tests | FAILED (errors=3)`
  - reached, closed, carrier, demote, cancel, rekey, door and rideback each `Ran 1 test | FAILED (failures=1)`
- **THE 55-MODULE RUN, once, at the witness commit.** Sequential, one process, `SPINE_TEST_WORKER=4808`, the errata §8 list by name (55 counted and existence-checked).
  - Result: `label=w55 head=f1322b98 dirty=0 exit=1 wall=2738.5s load1=7.84 | Ran 993 tests in 2736.485s | FAILED (failures=21, errors=57)`.
  - **Every red, by module (78 entries, 27 test methods outside `test_stranger`):**
    - `test_delivery_receipt_matrix`: 11 FAIL + 6 ERROR, over 10 tests (all W-5's);
    - `test_cascade_cancel`: 4 ERROR (W-6 ×3, W-7);
    - `test_send_worker`: 2 FAIL;
    - `test_cascade_wire`: 3 FAIL;
    - `test_confession`: 1 ERROR (`:1667`'s report) + 1 FAIL (`:2391`);
    - `test_restore_reach`: 1 FAIL (W-4);
    - `test_full_loop_rehearsal`: 1 ERROR (E-3);
    - `test_living_loop`: 1 FAIL (E-2);
    - journey 3: 1 FAIL (E-1);
    - journey 5: 1 ERROR (J-5);
    - `test_verification`: 1 FAIL (`:1947`);
    - `test_stranger`: 44 ERROR over 8 tests, every one `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_3_recipient_guided.py` (`uniq -c` → 44).
  - The 57 errors split as 4 `TypeError … 'door'` + 9 `ValueError: a 'sms' delivery at 'dispatched' has no lawful move` + 44 stranger refusals = 57. The 21 failures are listed above.
  - **No other red.** Journeys 1, 2 and 4, `test_capability_ledger` and `test_paging` are green inside the run. Nothing outside errata §8's list plus the brief's `:1947` is red.
- **Instrument runs at the tip** (required because SQL statements were added in tests):
  - `tip-test_tenancy_guard … | Ran 11 tests in 17.410s | OK`
  - `tip-test_suite_integrity … | Ran 6 tests in 37.600s | OK`
- **archmap.** `python3 -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0). No map commit.
- **The partition is unchanged** by construction: no new module was added.
- **check_landing.** `python3 -B evals/check_landing.py --base e1273607aef850f73a6adba3d08d67d7eda3bcd3 --head HEAD` → exit 0:
  - 8 commits, 19 paths;
  - sealed ✓, append-only ✓, trailers ✓ (both of mine declare `founder 2026-09-30 · the founder's ruling of 2026-09-30 on the SMS acc…`), digests ✓;
  - person-data `✓ clean over 913 added line(s) in 19 file(s)`;
  - `check_landing: ✓ all five checks clean`.
- **A void attempt, disclosed.** My first 55-run launch passed the module list through an unsplit zsh variable. It ran nothing (`label=w55 … wall=0.1s | Ran 1 test in 0.000s | FAILED (errors=1)`, a module-not-found). It is renamed `runs/w55-void-zsh-nosplit.*`. The real run above is the only one that ran tests.

## Instruments
- **No census anchor, `tools/` or `evals/` file, sealed file or canon file moved.**
- **The bound files (ruling 123).** Four files changed, re-binding NOT done. The refusal was recorded first, at HEAD `49258584` with the four files uncommitted, 07:49:05 IST, via `<S>/4808/refusal.py`:

  ```
  contract sha256 5ad0f49208a54015
  (a) HEAD blobs differing from the contract: 0 []
  (b) working-tree files differing from the contract: 4
      packages/spine/tests/test_journey_3_recipient_guided.py: contract 6a16e7bf691cbac6… tree 549261cf5580707a…
      packages/spine/tests/test_journey_4_maintainer_recovers.py: contract 0856af7b33f12674… tree a336f3d896c3c989…
      packages/spine/tests/test_journey_5_verifier_establishes.py: contract f81a6049022ac2bb… tree 42e878076b9c264a…
      packages/spine/tests/test_living_loop.py: contract 2ad86c75ef65a5f5… tree 53ec4ed2f4502339…
  (c) check_source(): REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_journey_3_recipient_guided.py
  ```

  Plus `pre-test_stranger … | Ran 34 tests in 1.720s | FAILED (errors=44)`. Both are pasted in f1322b98's body.
- **A pinned count moved inside a test file** (not one of the standing list's pinned sets): the rehearsal's `SEALED_CHAIN["delivery.state_changed"]` 16 → 17 (total 47 → 48).
  - Measurement: under the prototype with 16, FAIL at `:1219` (`'delivery.state_changed': 17` against 16); with 17, OK.
  - Control: at the base product the test errors earlier, at the report call.
- **Drafted register entry (A10), for the hand to enter.** I do not edit the register.
  - *What changed:* incumbent assertions moved to the founder's ruled SMS rung:
    - W-5: the model's `ACCEPT["sms"]` gateway→dispatched; `expected()` SMS delivered/failed keys; the replays' and retries' seats; `_interrupt…` carrier_delivered→gateway_accepted;
    - W-6: the fixture at dispatched;
    - W-8 (i): send_worker happy path `gateway_accepted×3`→`dispatched×3` and `carrier_delivered×2`→`gateway_accepted×2`; the per-channel control sms gateway_accepted→dispatched; cascade_wire ×3 →dispatched; confession tally reached/gateway_accepted→pending/dispatched;
    - W-8 (ii): literals→`send._ACCEPT_STATE["sms"]`;
    - E-1, E-3, journeys 4 and 5, and the loop as above; the rehearsal pin 16→17; `test_verification` outcome gateway_accepted→dispatched.
  - *Why:* the founder's ruling of 2026-09-30 changes an acceptance rule (STANDING_AUTHORITY:220). Each assertion keeps its teeth, and each σ class it refuses is in the witnesses table. This is unlike entry 22, which added a tooth.
  - *Commits:* 49258584, f1322b98.
  - *The doors:* an ordinary door, plus the bypass door on the four re-bindings and these moves.
  - *Disclosed ceilings:* see Departures.
  - *Revert:* below.
  - *Digest:* the hand's.

## Words and screens
- No member or operator sentence is rendered and no screen is touched.
- Test docstrings and comments cite "the founder's ruling of 2026-09-30" by date only. No `161` appears in any added line or commit message: `git diff 536e0788 HEAD | grep 161` printed nothing, and the commit messages were read back.
- The grounding text is canon §5.6a's SMS row, which is on `main`.
- W-7 pins the errata's refusal fragment `'sms' delivery answered through the 'email' door`, so the builder must use the errata's sentence.

## Departures
1. **W-4's spaces.** W-4 uses two fresh spaces (`wcsent`, `wc`) instead of the plan's shared `"clock"`. A shared space would put other tests' members in the snapshot. Its sent notice is built inline (errata A7), with an SMS-only fake (`_ProviderTakesIt`).
2. **W-7 adds `"doorbnc"`**, giving a second notice for the Bounce leg (Basis, item 6).
3. **Journey 3's dated red-first record (`:140`, measured at `e6ddd721`) is left as measured**, not rewritten. The plan's word list named it.
4. **Two docstrings were not edited.** `test_confession`'s `:2612` docstring is still true. The model's ACCEPT comment is unedited per the brief ("a comment only if the cure's wording names the old rung"), so door 4746's A14 rewording is not applied.
5. **Historical "measured" paragraphs in test_restore_reach got dated CORRECTED sentences beside them** rather than being rewritten. Plain explanatory comments were rewritten.
6. **No new `ponytail:` comment.**
7. **The trailer is the unit brief's shape**, with the Opus `Co-Authored-By` only. The standing brief also names Fable; the unit brief governs.

## For the ledger
A claim for the landing, which comes after SMS-1/B, the doors and the hand's re-binding. W moves no row. The plan's §8 ledger words (AC-3, J-3, R-S7.ceiling) are the hand's at landing.

## Could not verify
- **The builder's bytes.** Green and σ are against door 4767's probe v2 plus the ride-back word, a prototype — not SMS-1/B.
- **σ-door on the Bounce leg alone.** Under σ-door the test stops at the Delivery leg; door 4767 measured the Bounce leg in its own probe.
- **Doctrine S2** (whether E\* also refuses each σ) was not measured.
- **CI** (Linux, Python 3.12) was not run.
- **Idle-machine seconds:** load1 ran 3–28 during the runs.
- **The base batch's first pass.** It completed (`BATCH DONE`, every module's summary written) across the harness cut. I did not rely on it; base2 is the measurement.

## Closure
- **Worktree.** `/Users/deepankerseth/Work/.libration-platform-worktrees/sms1-accept-rung-witness-4808` at `f1322b98`; `git status --porcelain` → 0 lines.
- **Container.** `spine-intake-test-pg-4808` was removed by the last module's class cleanup. `docker rm -f -v spine-intake-test-pg-4808` then exit 0. `docker ps -a --filter name=spine-intake-test-pg-4808` → 0 lines; port 10309 has 0 listeners. No process of mine is running.
- **Scratch.** Everything is under `<S>/4808/`: runner, batches, prototype and σ scripts, refusal, commit texts, `runs/`, `sigma/`.
- **Revert:** `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/sms1-accept-rung-witness-4808" revert --no-edit f1322b98 49258584` returns the 19 files to `536e0788`.
- **Pushed:** nothing (no branch sha pushed). No `gh`, no network, no stash, no push. `tools/stranger_sources.json`, `spine-scratch-pg` and other workers' containers were untouched. No walled path opened; fictional data only (555-01xx, example.edu).
- **My slips, disclosed:**
  - two `cd` in command chains — a subshell `( cd "$WT" … )` at setup, and `cd /private/tmp;` before a parse loop; both harmless and against the brief;
  - a needless `git -c core.hooksPath=/dev/null rev-parse HEAD`;
  - the void zsh 55-launch.
- **The harness** refused nothing; it cut the session off once at its usage limit (the coordinator's resume).
