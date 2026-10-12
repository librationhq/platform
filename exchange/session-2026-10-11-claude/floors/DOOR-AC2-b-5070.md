*Saved verbatim by the orchestrating hand from worker 5070's SubagentHandback message (DOOR-AC2-b, the fresh ruling-64(b) door over AC-2 at 64f38b349; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:50 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5070: ruling-64(b) bypass door over AC-2 (`claude/ac2-matrix-5005`, tip `64f38b349`; whole unit `a2eed0dfb..64f38b349`). Report only. I wrote nothing in W or H. Times are IST, read from `date`.

## Opening, measured
- **Clock at start:** `Mon Oct 12 01:24:38 IST 2026`.
- **W:** HEAD `64f38b349f3947a15c7d44f5daf38d98b7f34d66`, branch `claude/ac2-matrix-5005`, porcelain `0`.
- **H:** porcelain is exactly the hand's five entries (`M session/HANDOFF_LOG.md`, `?? exchange/FLOOR-ENUMERATIONS.md`, `?? exchange/RULINGS_2026-10-11.md`, `?? exchange/digests/cost-ledger-2026-10-11.md`, `?? exchange/session-2026-10-11-claude/`).
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5070` → `0`. `docker info` returned `29.8.2`.
- **Export:** I ran `git -C W archive -o <scratch>/5070/tip.tar 64f38b349 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` and unpacked it into `<scratch>/5070/tip`. A grep of `tar -tf` for walled names (`sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`, `crucible/ANSWERS`, `.env`) → `0`.
- **Commits:** `git log --oneline a2eed0dfb..64f38b349 | wc -l` → `17`. For `34374d566..64f38b349` → `7`.
- **Reports read first, whole:** the round-1 report, the round-2 and round-3 reports, and `DOOR-AC2-a-r2-5058.md`. The brief names the round-1 file `M-AC2-5005-report.md`, but no file has that name. The round-1 report is `M-AC2-matrix-report.md` in the same directory, and that is the one I read.

## Item 1 — every existing checker the unit touches
`git diff --name-status a2eed0dfb..64f38b349 -- packages/spine/tests evals tools scripts .github db` →
```
A	packages/spine/tests/test_ac2_three_lock_matrix.py
M	packages/spine/tests/test_notify_compose.py
```
- **Nothing else changed** under evals/, tools/, scripts/, .github/ or db/. The whole numstat lists 8 files: ARCHITECTURE_MAP.md 4/2, exchange/CHECKER_CHANGES.md 16/0, compose.py 16/3, dispatch.py 54/2, send.py 84/44, token.py 19/0, test_ac2_three_lock_matrix.py 1270/0, test_notify_compose.py 3/0.
- **No sealed file was touched.** None of the 8 paths is in `tools/session.py:108-121` `SEALED`.
- **No hash-bound registry names them.** `tools/stranger_sources.json` names none of the changed paths (count 0) and its diff is empty. No file under evals/, tools/, scripts/ or .github/ reads `CHECKER_CHANGES`.

**AST multiset, base vs tip.** My script walked every `def test*` and counted `assert*`/`fail*` calls and bare `assert` statements, using their `ast.unparse` text. It counted calls to functions defined in the module separately as helpers. Markers were skip/expectedFailure decorators at method or class level, plus `skipTest` calls and `SkipTest` raises anywhere in the module.

| module | tests | assert/fail calls | helper calls | markers | base-only → tip-only |
|---|---|---|---|---|---|
| test_notify_compose.py | 21 → 21 | 78 → 78 | 30 → 30 | 0 → 0 | 0 → 0 |
| test_ac2_three_lock_matrix.py (new) | 0 → 7 | 0 → 17 | 0 → 24 | 0 → 0 | 0 → 17 |

- **test_notify_compose.** The assertion multiset is identical. The only change is one new entry in the dict literal that the unchanged `assertNotEqual` loops over: 6 subtests become 7 (`git diff`: +3 −0 at :849–851). An AST call multiset cannot see a data entry, so I proved the added tooth by the red run in item 2.
- **The AC-2 module's 17 assertions by test:** a 5, b 2, c 2, d 1, e 4, f 1, g 2.
- **Result: nothing was removed or loosened** in any existing checker.

## Item 2 — register entry 32
**Heading, verbatim** (`exchange/CHECKER_CHANGES.md:727` on the tip): `## 32 (provisional; the hand numbers it at landing) · 2026-10-12 — `test_notify_compose`'s content-field list gains `recipient_digest` (AC-2 round 3; door 5058's A2; ruling 235; rulings 64 and 89)`
- **Append-only:** the register diff has 0 removed lines; one hunk is appended at the end.
- **Before/after against the bytes:**
  - At `a2eed0dfb`, `test_EVERY_content_field_moves_the_hash` (:834) lists 6 fields: template_release, template_id, template_slots, instruction, rendered_body, link_rule. The dict ends `"link_rule": "{base}/x/{page_token}",` / `        }`.
  - At the tip, the same position adds the two-line comment and `"recipient_digest": "0" * 64,` before `}`.
  - The entry's before and after quotes match the diff exactly. Its "seven fields instead of six" is correct.
- **Red, reproduced.** I removed the line `        str(artifact.get("recipient_digest")).encode(),` from `artifact_hash` in the export (exact-match helper, 1 occurrence). Then the whole module: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5070 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.test_notify_compose` →
  `FAIL: test_EVERY_content_field_moves_the_hash (...) (field='recipient_digest')` / `AssertionError: b'\xa3o…' == b'\xa3o…' : artifact_hash is blind to 'recipien…` / `Ran 21 tests in 71.461s` / `FAILED (failures=1)`. Only that subtest failed.
- **Restore:** the file was copied back; `cmp` against `git show 64f38b349:packages/spine/notify/compose.py` → exit `0`.
- **Green:** the item-6 module run, `Ran 21 tests in 55.356s` / `OK`.
- **Against the preamble's requirements (`:3`):**
  - What changed: present, quoted verbatim.
  - Why: present (cure 4 and 5058's A2).
  - Doors: present.
  - Revert: `git revert 81b64c90e`, no migration and no data.
  - Digest: "the next digest after the landing".
  - It also records the refusal first (red-first) and states "one tooth added, none removed or weakened". I confirm that last statement independently (item 1).
- **Doors it marks owed:** "one ordinary door and one bypass door (rulings 64 and 89). Not yet run." It names no door id, which is correct at the time it was written. The bypass door owed is this one. Ruling 235 (`H/exchange/RULINGS_2026-10-11.md:5`) puts the entry in the maker's branch for the ordinary door and the 64(b) door to read, which is what happened here.

## Item 3 — the round-3 witnesses bite (each red, restore + `cmp`, then green)
- **(a) Digest removed from `artifact_hash`** (the same sabotage as item 2). `-k test_e_the_DIGEST` on the AC-2 module →
  - `FAIL: … (channel='sms')` `AssertionError: '+15550103' unexpectedly found in ['+15550101', '+15550103'] : the outsider nobody signed for was reached: the seal does not cover the recipient digest`
  - `FAIL: … (channel='email')` `'ac2-m2-out@example.edu' unexpectedly found in [...]`
  - `Ran 1 test in 33.031s` / `FAILED (failures=2)`
  - Restored, `cmp` exit `0`. Green: `Ran 1 test in 32.829s` / `OK`.
- **(b) `if any_revoked:` in `current_epoch` only.**
  - The plain line occurs twice; the second is in `verify_hold_epoch` at :612. My helper refused the bare match ("REFUSED: 2 occurrences"), so I anchored it on current_epoch's own raise text.
  - `-k test_f_a_REISSUED -k test_g_a_revoked` → `ERROR: test_f_a_REISSUED_case_token_reads_LIVE_at_the_claim` / `EpochStale: notice '…': the approval that authorized this send has been REVOKED …` / `Ran 2 tests in 30.040s` / `FAILED (errors=1)`. test_g stayed green, as the maker reports.
  - Restored, `cmp` exit `0`.
- **(c) `kind = 'case'` dropped from current_epoch's live-token EXISTS** (dispatch.py:380, occurrence 0 of 2; verify_hold_epoch's copy at :608 untouched; `diff` against the tip blob showed exactly that one line).
  - → `FAIL: test_g_a_revoked_CASE_token_refuses_beside_a_live_POLICY_token` / `AssertionError: EpochStale not raised : a live POLICY token kept a revoked CASE approval sendable` / `Ran 2 tests in 30.545s` / `FAILED (failures=1)`. test_f stayed green.
  - Restored, `cmp` exit `0`. Green for f and g: `Ran 2 tests in 22.160s` / `OK`.
- **All three match the maker's round-3 report** in shape: which test fails, and error vs failure.

## Item 4 — `test_suite_integrity` and the nine reds
- **The integrity module:** `Ran 6 tests in 48.599s` / `OK`.
- **How the guard works** (:218–279): `test_NO_test_is_SKIPPED_or_EXPECTED_to_FAIL` asks each collected object for `__unittest_skip__` / `__unittest_expecting_failure__`, over `TESTS.glob(_SUITE_GLOB)`. The new module is in that sweep, and the guard passed.
- **No marker in the unit's two modules:** the AST markers are 0 in both. A text grep for `skip|expectedFailure` hits only docstring lines 133–134 of the AC-2 module (the quotation of the guard).
- **The nine failures** are all `FAIL:` (assertion failures); none is `ERROR:`.
  - Eight are subtests of test_b: wrong approver authority × schema/worker × sms/email; expired/revoked approval × schema × sms/email; policy/graph epoch changed × schema × sms/email.
  - One is test_c (`send_class='reporter ride-back', lock='worker'`).
  - Each is printed as its own row in the module's tables. Examples: `wrong approver authority  worker  sms  NOT REFUSED (sent: 2 provider calls, 5 dispatch records) […· outbox executed]`, and `reporter ride-back  worker  NOT BUILT  [NOT BUILT here: `_send_one` asks askable() …]`. The 54-table has 54 rows.
- **Batch items in the docstring:**
  - Fork 6 is named as batch item 29 (:109–113).
  - Fork 7 is named as item 29 (:114–116); it is NOT-EXPRESSIBLE, so it is green and not among the nine.
  - The approver-authority fork is named as item 34 (:117–124, appended 2026-10-12).
  - The NOT BUILT cell is named as a build gap with no batch item (:154–158 and `NOT_BUILT` at :666–670).
- **Tallies, verbatim:** `tally: {'NOT-EXPRESSIBLE': 22, 'REFUSED': 24, 'NOT REFUSED': 8}` · `tally: {'NOT-EXPRESSIBLE': 12, 'REFUSED': 5, 'NOT BUILT': 1} · by reference to the 54: 5` · `AC-2 — worker races: 400 trials (200 per channel × 2), seed 20261011, sms 9.2 s, email 8.1 s` · `failed trials: 0 — by (channel, landing, invalidation): {}`.

## Item 5 — the product hunks, read for a bypass
- **dispatch.py (+54 −2):**
  - (i) `current_epoch` gains one refusal (:375–389): a revoked `case` token exists and no live one does. It is a pure addition after the existing state/approval check, with no `except` and no early return.
  - (ii) The fence's notice EXISTS gains `AND (n.expiry IS NULL OR n.expiry > now())`, another narrowing predicate.
  - (iii) Docstring only. The −2 are the two original docstring lines, re-wrapped in `~~…~~` (A5).
  - Nothing widens.
- **send.py (+84 −44):**
  - The 42-line seal block moved, unchanged, into `_signed_seal`. `_drive_queued` still calls it (:954), so `resume_send` and `release_deferred` keep it.
  - `run_send` now also calls it before the dispatch transaction (:613), and adds a recipient-digest comparison (:589–594). A missing digest (`None`) is unequal to the computed one, so it refuses.
  - The only removed non-moved lines are the row-unpack and SELECT-column lines, re-written with more columns.
  - No `try`/`except` was added and no check was removed or re-ordered past its old position.
- **compose.py (+16 −3):** `rendering_artifact` stores `recipient_digest`, and `artifact_hash` appends `str(artifact.get("recipient_digest"))`. The hash covers more; nothing it covered before is dropped.
- **token.py (+19):** one pure function, `recipient_digest`, plus docstring.
- **No hunk widens an authorization, skips a lock, or adds a send path.** The provider call sites are unchanged; test_c's code fact still holds them to `send.py::_drive_queued` and `ride_back.py::_send_one`.
- **Existing witnesses not shadowed** (checked by reading):
  - test_send_worker's seal witnesses (:775–870) call `_drive_queued` directly, so the new earlier checks in `run_send` cannot satisfy them.
  - `release_deferred` and `resume_send` reach `verify_hold_epoch`, not `current_epoch`: the only production callers of `current_epoch(` are dispatch.py:745 and :828. So cure 1 does not shadow test_q34_q35 or test_epoch_hold.
  - One overlap is noted in A3.
- **The window after the fence's UPDATE and before `adapter.send`: I agree with the maker, by reading only.** What acts there:
  - Content checks, which are not authorization legs: the digest compare, the count belt, `_signed_seal` (twice).
  - Quiet-hours/timezone planning and the per-person consent re-reads.
  - The dispatch transaction's `state = 'approved'` CAS, which catches a withdrawal or un-approval up to that commit.
  - From then on, per row, only `_move`'s `queued → sending` CAS with the global and tenant freeze legs.
  - Nothing re-reads the tokens or the expiry. The cap and the newer-assessment / graph-release legs are not re-read either, which the docstring does not say (A4).

## Item 6 — modules once each from the export (`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5070 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<module>`, one per call)
| module | result |
|---|---|
| test_ac2_three_lock_matrix | `Ran 7 tests in 46.656s` / `FAILED (failures=9)`, exactly the nine named in item 4 |
| test_notify_compose | `Ran 21 tests in 55.356s` / `OK` |
| test_notify_dispatch | `Ran 17 tests in 27.536s` / `OK` |
| test_send_worker | `Ran 20 tests in 25.541s` / `OK` |
| test_console_approve | `Ran 11 tests in 36.478s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 48.599s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 36.066s` / `OK` |

- **Architecture map:** `python3 -P <export>/tools/archmap.py --check` (it resolves its root from `__file__`) → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. The map's diff is the count 495 → 496, the new `recipient_digest` line, and the test-file count 163 → 164 with the new module listed.
- **Person-data guard:** `packages.spine.pii.non_fictional_pii` over every added line of `git diff -U0 a2eed0dfb..64f38b349` gave kinds `[]` for each of the 8 files: `files 8 added lines 1466`. A positive control built from computed strings, never printed, returned `['email', 'phone']`. The module's generated phones are `+155501` + two digits, which stays inside 555-01xx.

## Item 7 — close
- **Clock:** `Mon Oct 12 01:48:00 IST 2026`.
- **W:** HEAD `64f38b349f3947a15c7d44f5daf38d98b7f34d66`, porcelain `0`, both unchanged.
- **H:** porcelain is the same five entries.
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5070` → `0`.
- **Export deleted:** `tip/`, `tip.tar` and my file backups were removed; `ls <scratch>/5070/` shows no `tip`.
- **What remains in my scratch:** run logs, the base copy of test_notify_compose, the sabotage inputs and scripts, all under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5070/`.

## BLOCKING
**None.**

## Advisory
- **A1. Entry 32's revert names a maker-branch sha that will not exist on `main`.**
  - 5058's A6 says the branch must be re-cut to carry `Landing-Basis`. So `git revert 81b64c90e` will name a commit that is not on `main`.
  - Entry 1's own precedent covers this: maker-branch shas, with the landed ones recorded later.
  - The hand should re-point the revert, and fill in the door ids (5058 ordinary, 5070 bypass), when it numbers the entry.
- **A2. The race leg does not assert its own count.**
  - `RACE_TRIALS_PER_CHANNEL = int(os.environ.get("AC2_RACE_TRIALS_PER_CHANNEL", "200"))` (test module :234). Set to `0`, the plan is empty, `failures == []`, and test_d goes green on zero trials. Only the printed line would show it.
  - The variable is set nowhere: grep over .github/, evals/, scripts/, tools/ and Dockerfile → exit 1. So it is no bypass today.
  - An assertion that `len(plan) == 2 * 200` outside smoke runs would close it. Cheapest before landing, because after landing any edit to this module is a checker change.
- **A3. Cure 1 now answers one existing witness first; it is not a weakening.**
  - `test_notify_dispatch`'s `test_A_REVOKED_AUTHORIZATION_BETWEEN_CLAIM_AND_WIRE_FAILS_CLOSED` revokes after the claim and before `proceed_to_wire`. It is now refused by cure 1 inside `current_epoch`, before the canonical compare and the fence. Its `assertIn("approval", …)` holds on cure 1's message.
  - By reading, no guard loses its last witness. The fence's token leg is still witnessed by `test_THE_COMPARE_IS_INSIDE_THE_CLAIM_NOT_BEFORE_IT` (revocation after the recompute) and by the AC-2 races' `at_the_seam × revoke_token` cells (the maker's round-1 sabotage (a): 28 red).
  - I did not run a sabotage to prove this.
- **A4. The new docstring's account of the post-fence window is true but incomplete.**
  - `proceed_to_wire`'s 2026-10-12 correction says nothing re-reads "the tokens or the expiry".
  - The blast-radius cap and the newer-assessment / graph-release legs are not re-read after the UPDATE either.
  - After the dispatch transaction commits, only `_move`'s freeze legs and the row CAS act, per row. This is by reading, not measured.
- **A5. The 2026-10-11 docstring correction edits two original lines.**
  - It wraps the original two sentences in `~~…~~`, so the diff shows those two lines removed and re-added. That sits beside the paragraph's own "appended rather than rewritten".
  - This is a product docstring, not a record, and the original words survive inside the strike markers. P3.
- **A6. The module is red at landing, and from this vantage nothing routes around that.**
  - No skip, marker, allowlist or shard exclusion was added. `evals/statespec_shards.py` is unchanged and `GLOB = "test*.py"` sweeps the module.
  - Landing it as is turns the oracle red (5058's A5).
  - Any route to green other than rulings on items 29 and 34 is itself a checker change. It would need its own register entry and both doors.

## Could not verify
- CI runs Python 3.12; I ran Python 3.14.3.
- I did not run the full oracle, and I ran only the named modules. Other consumers of the changed code did not run under me: test_epoch_hold, test_governed_handoff_races, test_notice_templates, test_console_instruction, test_verification, test_cascade_wire, test_delivery_receipt_matrix and others.
- The window after the fence's UPDATE and before `adapter.send` was not measured by me or the maker. Item 5 and A4 are by reading.
- A3's "no guard loses its last witness" is by reading. I did not sabotage the canonical compare or the fence token leg to prove it.
- The three-way owner rewrite (snapshot, digest and `rendering_hash` together), which test_e's docstring names as its ceiling, was not driven.
- The ratified six send classes are SEALED — PENDING, so I cannot say whether the 18 matches the ratified 18.
- I did not run `evals/check_landing.py`; trailers and `Landing-Basis` are 5058's A6, not re-measured here.
- My wall times differ from the maker's, so its timings are not reproduced.

SAFE
