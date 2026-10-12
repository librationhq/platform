*Saved verbatim by the orchestrating hand from worker 4995's structured hand-back through the Workflow runner (DOOR-STORE56-b, the ruling-64(b) vantage; run wf_0970af78-53a, agent a128c95aa4b6d021a; the harness refuses sub-agent report writes); extracted from the run's journal by scratchpad/wfreport.py at 16:31 IST, 2026-10-11. Disclosure: the text below is the agent's own 'report' field; nothing added or removed. Served model per its transcript: claude-opus-5-5.*

# DOOR 4995 — ruling 64(b) third vantage over the STORE's evidence-run unit (`claude/store-native56-4965`, 830c3c157 → 1c3493671)

*Door 4995 (Claude Opus 5.5), report-only. I built none of this unit. I opened 16:14:30 IST and closed 16:27:31 IST on 2026-10-11, both times read from `date`.*

## What I read, what I ran, and the state before and after

**Read.** `exchange/THE_HANDOFF.md` §8 and its curated index (E-1 to E-12). The maker's report `exchange/session-2026-10-11-claude/store/M-STORE-56-report.md`, which I treat as a claim. Ruling 239 at `exchange/RULINGS_2026-10-11.md:21`. In the subject worktree:
- the full diff 830c3c157 → 1c3493671 of the two store test modules, the support module and `exchange/CHECKER_CHANGES.md` (register entry 32);
- the controller and case-caller constants, parsed with `ast.literal_eval` at both revisions;
- the authority record, `RUN-4965.json` and `STAGE-A-INTENT.json`;
- `cached-local-profile.json` at both revisions, compared field by field;
- `approved_selectors`, `run_installed56` / `_execute_normal_native56` and `materialize()` in `operate.py`;
- `evals/statespec_shards.py`, for any exclusion.

I opened no walled path. My export contained 591 entries and none of them matched a walled name. I read no vault path.

**One disclosed read outside the subject tree.** To check the record's `result_private` identity against the run's own primary output, I measured the size and sha256 of the maker's `…/scratchpad/4965/run/attempt/RESULT.private.json` and loaded it. I printed only its key names, `overall`, `unrun`, `scope`, the per-case disposition and return-code counts, and the controller and basis identities. I printed no body field. No key, credential or person-data was printed.

**Ran.**
- AST enumerations, the record-consistency checks and the bypass drives. All ran in a scratch export (`git archive 1c3493671` of `packages db exchange/AUTHORITY-… exchange/store-native56-2026-10-11 exchange/session-prepared-…/act1-store-integration-2026-10-06`, extracted with the walled patterns excluded) under `/private/tmp/claude-501/4995/`.
- The three mandated modules in the subject worktree, one per shell call, as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4995 PYTHONPATH="<worktree>" python3 -P -c "import os, unittest; os.chdir('<worktree>'); unittest.main(module=None, argv=['unittest', 'packages.spine.tests.<module>'])"`. That form runs from the worktree without a `cd` in a chain. The first entry run used the literal `-m unittest` form from another cwd and gave the same result.
- Local interpreter: `/opt/homebrew/bin/python3`, Python 3.14.3.
- A few content-only commands used a pipe (`| wc -l`, `| shasum`, `| grep | sort | uniq -c`). No pass or fail verdict was read from a pipe's exit status.

**State.**

| | before (16:14:30) | after (16:27:05–16:27:12) |
|---|---|---|
| `git status --porcelain \| wc -l` in the subject worktree | `0` | `0` |
| HEAD | `1c34936715d22d018d9937da0cbc490209aa2df0` | `1c34936715d22d018d9937da0cbc490209aa2df0` (branch `claude/store-native56-4965`) |
| `docker ps -a --filter name=4995 --format '{{.Names}}' \| wc -l` | `0` (16:22:28) | `0` (16:27:05) |
| `/private/tmp/claude-501/4995` | created | deleted; `ls -d` → `No such file or directory` (16:27:12) |

The local `main` ref is `a2eed0dfb`, which is the merge-base and an ancestor of 830c3c157 (`rev-list --count main..830c3c157` = 19; the reverse = 0). I fetched nothing.

### (1) My own enumeration of every assert*/fail* call

**Definition.** I counted every `ast.Call` whose callee name (attribute or bare name) begins with `assert` or `fail`, found by `ast.walk` inside each function. A function whose name begins with `test` is a test; any other function, at any class nesting, is a helper. Each call is keyed by `ast.unparse`, and the multisets are compared between `git show 830c3c157:<path>` and `git show 1c3493671:<path>`.

| module | test defs | calls inside tests | helper defs | calls inside helpers |
|---|---|---|---|---|
| `test_notification_activation_store.py` | 1 → 1 | 1 → 1 | 0 → 3 (`_pin`, `_read`, `native56_drift`) | 0 → 0 |
| `test_notification_activation_store_support.py` | 44 → 46 | 193 → 197 | 27 → 28 (+`_drift_root`) | 0 → 0 |

The witness module's arithmetic: 193 − 10 removed + 14 added = 197. One further call changed in place. Every other test def (41) has an identical multiset.

- **Entry module.** Removed: `test_installed_native56` with `self.assertEqual(validate_native56_result(result)['internal_cases'], 56)`. Added: `test_native56_evidence_binds` with `self.assertEqual(native56_drift(), [], 'notification activation store: the native56 authority record no longer binds; run the 56 by hand and record anew')`.
- **The two removed wrapper witnesses:**
  - `test_one_normal_case_dispatches_and_validates_once` (4 calls): `self.assertEqual(suite.countTestCases(), 1)`; `self.assertTrue(result.wasSuccessful(), 'normal wrapper failed its finite dispatch control')`; `dispatch.assert_called_once_with()`; `validation.assert_called_once_with(sentinel)`.
  - `test_normal_rendering_does_not_leak_original_exception` (6 calls): `self.assertFalse(result.wasSuccessful())`; `self.assertEqual(len(result.failures), 1)`; `self.assertEqual(result.errors, [])`; `self.assertIn('notification activation store: APPARATUS', output.getvalue())`; `self.assertNotIn(marker, output.getvalue())`; `self.assertNotIn('RuntimeError:', output.getvalue())`.
- **The four added drift witnesses:**
  - `test_one_normal_case_checks_the_record_and_launches_nothing` (4 calls): `countTestCases()==1`; `assertTrue(result.wasSuccessful(), 'the accepted native56 record does not bind this tree')`; `check.assert_called_once_with()`; `launch.assert_not_called()`.
  - `test_a_drifted_or_missing_pinned_input_is_refused_by_name` (5 calls): 2× `native56_drift(root) == []`, 2× `== [name]`, and 1× `set(normal.NAMED) <= set(bound['pins'])`. At run time it has 11 subtests, each appending a byte to one pinned file and then deleting it.
  - `test_a_changed_or_missing_record_is_refused` (2 calls): 2× `== [normal.RECORD]`.
  - `test_a_repinned_record_still_needs_56_passes_and_the_three_named_inputs` (3 calls): at run time 1 + 3 + 3 subtests.
- **Changed in place:** in `test_actual_dispatcher_retains_live_original_streams_until_terminal`, `_model_pin(profile_bytes)` goes from `(175945, 'dfdcb97c…')` to `(176054, '88759cb8…')`.

**Does the removed checks' substance survive?**
- The first wrapper proved four things: the entry is exactly one test; it calls `run_installed56()` exactly once with no arguments; it passes that result to `validate_native56_result` exactly once; and it goes green when validation reports 56 internal cases. Put simply, a green entry meant the 56 had just executed and been validated in this gate run, on this tree.
  - Survives: the one-test count, the called-once-with-no-arguments shape (now `native56_drift`, which also means the default root, record and pin are used), and success, now on the real tree rather than a mock.
  - Does not survive, by design under ruling 239: "green ⇒ the 56 ran here". In its place, green means the eleven pinned files equal a record of one by-hand run. `validate_native56_result`, the normal-mode validator, is no longer on the gate path. The run was schema 1, so that validator was never applied to this run's result. The controller's own output (`all_56_pass`) is what the record carries.
- The second wrapper proved the entry's failure rendering: an arbitrary exception from the run became exactly one failure and zero errors, rendered as the fixed category `APPARATUS`, and leaked neither the exception text nor its type. None of the four new witnesses checks rendering. The subject of that property — an exception carrying private binding or SQL detail from a live run — no longer exists in the entry's path, because the entry reads only tracked files and names only tracked paths. The maker discloses this drop as ceiling (ii).

**Red first, verified by my own drive.** In the export, an unsabotaged run of the witness module gives `Ran 46 tests` / `FAILED (errors=3)`. The three errors are `test_cooperative_origin_keeps_original_finish_after_delayed_start`, `test_future_origin_start_cannot_grant_a_fresh_deadline` and `test_origin_source_subject_and_tree_must_match_normal_binding`, each with `FileNotFoundError: … export/evals/run_evals.py` because my path-limited export lacks `evals/`. Those same three appear in every row below and are not caused by any sabotage.

| sabotage of the entry module | entry | witness module (beyond the 3 environmental errors) |
|---|---|---|
| `native56_drift` stubbed to `return []` | `Ran 1 test` / `OK` | `failures=18`, all in the three drift witnesses; launch-nothing green |
| record-pin check replaced by an emptiness check | `OK` | `failures=1` — `test_a_changed_or_missing_record_is_refused` |
| named-input check removed | `OK` | `failures=3` — the re-pinned-record witness |
| verdict check removed | `OK` | `failures=3` — the re-pinned-record witness |
| pins loop removed | `OK` | `failures=11` — the drift witness |
| entry launches `subprocess.Popen(["/usr/bin/true"])` | `OK` | `failures=1` — launch-nothing |

Every one of these matches the maker's claims and entry 32's counts.

### (2) The profile pin's move (dfdcb97c… → 88759cb8…)

**What the pin guards.** It guards the byte identity of `notification_activation_store_data/cached-local-profile.json`, the public profile of the cached local runtime. Three places check it:
- `DATA_PINS` feeds `_public_data`, which refuses with `witness public source binding changed`. The structural witnesses take `installed_site_identity` (the psycopg, pydantic and pydantic_core `__init__.py` rows) and `image` through it.
- The dispatcher witness asserts the pin directly, then models `native_roles` from the profile.
- The support module's `_execute_normal_native56` raises `RUNTIME` on a mismatch (the production normal path, which has no gate caller).

**Does the moved pin guard the same thing?** It guards the same property — byte identity of the reviewed profile — against a new artifact whose content differs only in identities that depend on where it was installed. Field by field, 830c3c157 against 1c3493671:
- Unchanged: `image`, `installed_file_count`, `limitations`, `native_roles`, `profile_id` (`local-cpython3143-macosarm64`), `python_version`, `schema_version`, `site_relative`, `state`, and `wheels` (the same seven pinned wheels).
- Changed: `receipt_pin`, `intent_pin`, `producer.operate` (`01aca2bd…` → `a4abc7cf…`), `source` (text), and `installed_site_identity`. In that last field, 416 of 1153 rows changed — 401 `.pyc`, 8 `RECORD`, 7 `direct_url.json` — and the other 721 rows are unchanged, sources and the rows the witnesses read included.

This matches `STAGE-A-INTENT.json`'s `repins[0].fields` and its `by_kind` count. The witness module's own content checks read only unchanged rows, so what they observe is the same as before.

### (3) `native56_drift()` as the gate's only witness of the 56 — bypass drives in the scratch export

Each scenario ran on a fresh copy of the export. Each was probed by calling `native56_drift()` and by running `python3 -P -m unittest packages.spine.tests.test_notification_activation_store` with `PYTHONPATH=<copy>`. "Pin moved" means I also rewrote `RECORD_PIN` in that copy's entry module, which simulates a checker change.

| drive | `native56_drift()` | entry |
|---|---|---|
| baseline | `[]` | `OK` |
| (a) one verdict `pass`→`semantic_failure`, `overall` left `all_56_pass` | `['exchange/AUTHORITY-2026-10-11-STORE-NATIVE56.md']` | `FAILED (failures=1)` |
| (a′) the same, with the pin moved | `['verdicts']` | `FAILED (failures=1)` |
| (b) record prose edited (`all 56 passed`→`all 55 passed`) | `['exchange/AUTHORITY-…']` | `FAILED (failures=1)` |
| (b′) an unchecked JSON field (`duration_seconds`→1), with the pin moved | `[]` | `OK` |
| (c) record absent | `['exchange/AUTHORITY-…']` | `FAILED (failures=1)` |
| (c′) record replaced by a directory | `['exchange/AUTHORITY-…']` | `FAILED (failures=1)` |
| (c″) record absent, with the pin moved to the empty pin | raised `IndexError list index out of range` | `FAILED (errors=1)` |
| (d) record verdicts cut to 55, with the pin moved | `['verdicts']` | `FAILED (failures=1)` |
| (d′) `native-source.json` selectors cut to 55 | raised `StoreNormalFailure notification activation store: SOURCE` | `FAILED (failures=1)` |
| (d″) `native-source.json` cut to 55 **and** the support module's pin and length check moved to 55 | `['packages/spine/tests/notification_activation_store_support.py', 'verdicts']` | `FAILED (failures=1)` |
| (d‴) one record selector renamed, with the pin moved | `['verdicts']` | `FAILED (failures=1)` |
| (e) `RUN-4965.json`: one case `"child": "pass"`→`semantic_failure` | `['exchange/store-native56-2026-10-11/RUN-4965.json']` | `FAILED (failures=1)` |
| (e′) `RUN-4965.json` absent | `['exchange/store-native56-2026-10-11/RUN-4965.json']` | `FAILED (failures=1)` |
| pinned profile edited (one byte) | `['packages/spine/tests/notification_activation_store_data/cached-local-profile.json']` | `FAILED (failures=1)` |
| unpinned controller row `packages/spine/tenancy.py` (+1 byte) | `[]` | `OK` (controller MANIFEST rows mismatching: 1) |
| unpinned controller row `db/migrations/0001_tenants_and_rls.sql` | `[]` | `OK` (mismatching: 1) |
| unpinned controller row `packages/spine/notify/send.py` | `[]` | `OK` (mismatching: 1) |
| new `db/migrations/0130_example_drift.sql` | `[]` | `OK` (mismatching: 0 — the controller applies only its manifest) |

**Answers.**
- (a) Yes, the entry notices. The record's own pin catches the edit first, and with the pin moved the verdict check catches it.
- (b) Yes, the record's pin catches any byte change. Once a checker edit moves `RECORD_PIN`, only `pins`, the named inputs, `overall` and `verdicts` are checked semantically.
- (c) An absent record gives `[record]`, which is red.
- (d) Red on every route. `approved_selectors()` pins `native-source.json` itself and requires 56 unique `test_` names, and the support module that carries that check is among the record's pins.
- (e) Red: `RUN-4965.json` is one of the record's eleven pins.

No pinned input, and no part of the record, could be changed without the entry going red, short of editing the entry module's `RECORD_PIN`, which is itself a visible checker change. No pinned path's accepted pin is the empty-file pin (all eleven sizes are greater than 0), so deleting a pinned file cannot pass. No `.gitattributes` exists at the tip and `git check-attr -a` reports nothing for the record, the run record or 0129, so checkout cannot alter the pinned bytes. `evals/statespec_shards.py` collects `test*.py` with no exclusion, so both modules run in every shard sweep.

**Outside the pinned set the entry is green.** That covers drift in the 158 controller-manifest rows it does not pin, and any new migration (see A1).

**The record's load-bearing lines, checked against the bytes:**
- `RECORD_PIN` = 9331 B `68086eb593f4b53d…`.
- All eleven pins match the tip. The ten that existed at the basis commit `ad1460fbf` also match there; `RUN-4965.json` postdates it.
- `basis_tree` `8676a2cc…` equals `ad1460fbf^{tree}`.
- The 56 verdict names equal, as sets, the selectors of `native-source.json`, the 56 cases in `RUN-4965.json` and the controller's `SELECTORS`; the run's order also equals the controller's order.
- Every run case has child `pass`, effective `pass` and `retired: true`, with ordinals 1..56.
- Per-case seconds recompute to min 17.7, median 20.4, max 27.9, sum 1154.9, and the clock difference recomputes to 1160 s. Both equal the record and the run record.
- The private result measures 22646503 B `b806848a0558c937…`, equal to `result_private`. In it: `overall` `all_56_pass`, `unrun` `[]`, 56 cases all `(pass, pass)`, child return code 0 ×56, 0 non-empty `cleanup_errors`, controller `276b288a…` / `f4ee8dd6…`, basis `ad1460fbf…`, 161 incumbent rows.

### (4) Is the gate's green now a function of a by-hand run nobody can re-run from the branch?

Yes.
- **What green means now.** The entry's green is a function of tracked bytes only: the eleven pinned files equal the pins in a record that attests one by-hand run. The gate no longer launches the 56-case controller.
- **What a stranger's clone can and cannot verify.**
  - Can verify: that the record binds the tree.
  - Cannot verify: that the 56 passed. The primary result (22.6 MB) is not in the tree; today it exists only in a session scratchpad that the maker says has been pruned once.
  - Cannot re-run, for three reasons:
    1. The profile pins `native_roles` for `python`, `framework`, `pip` and `docker` — the host's Homebrew CPython 3.14.3 framework and Docker CLI binaries, by size and digest — and the image id `sha256:d3e1620b…`, which is used with `--pull never`.
    2. The Stage-A producer is `f23254d03`'s `operate.py` plus the two-line delta recorded in `STAGE-A-INTENT.json`. `f23254d03` is not an ancestor of the branch; it is reachable on 6 remote-tracking refs (local refs, not fetched).
    3. A fresh acquisition writes install-location-dependent `.pyc`, `RECORD` and `direct_url.json` bytes, so its receipt differs. The controller's `A_RECEIPT_PIN` then refuses unless re-pinned, and that re-pin moves `operate.py`, which is one of the record's pins.

  So any re-run by anyone yields a new record and a new `RECORD_PIN`. The current record can never be reproduced byte for byte. This is the evidence-run road ruling 239 chose ("run once by hand on this machine and are recorded as an authority record"). It does not meet the testing doctrine's "verifiable, repeatable artifact" for the 56 themselves.

### (5) Entry 32's counts, by my definitions

| entry 32's claim | my measure (definition, command) | holds? |
|---|---|---|
| entry 1 test → 1 test | test defs in `test_notification_activation_store.py`: 1 → 1 (AST, above); `Ran 1 test` | yes |
| 44 → 46 tests | test defs in the witness module: 44 → 46 (AST); `Ran 46 tests` | yes |
| two wrapper witnesses replaced by four drift witnesses | 2 test defs removed, 4 added (AST) | yes |
| the witness's two pins on the profile | 2 occurrences changed (`DATA_PINS` entry and the dispatcher assertion; `git diff`) | yes |
| the record's eleven pinned files | `len(bound["pins"])` = 11 | yes |
| the three inputs ruling 239 names | `len(NAMED)` = 3; ruling 239 names 0129, the support module and the controller | yes |
| `RECORD_PIN` 9331 B `68086eb5…` | `git show 1c3493671:exchange/AUTHORITY-…` measured 9331 B `68086eb593f4b53d…` | yes |
| red first `FAILED (failures=18)` in three of the four new witnesses | my stub drive: `failures=18` in those three; launch-nothing green | yes |
| sabotage failure counts 1 / 3 / 3 / 11 / 1 | my drives: 1 / 3 / 3 / 11 / 1, same witnesses | yes |
| "the controller's 159 incumbent manifest rows … not by the entry" | MANIFEST rows = 161 (`ast.literal_eval` of `operate.py`); MANIFEST rows among the record's pins = 3 (0129, `activation/__init__.py`, `activation/authority.py`); MANIFEST rows **not** re-checked by the entry = **158**. MANIFEST rows tracked on local `main` = 158 (all three of those paths are absent from `main`) | **no — 158 by both definitions** (A2) |
| commit numstat of `1c3493671`: 12/0, 52/12, 67/22; lines and digests 737 `beb6c9f8…`, 58 `b943efb4…`, 1199 `d1814338…` | `git show --numstat`; `wc -l`; `shasum -a 256` | yes |

### (6) Modules, in the subject worktree, once each

- `packages.spine.tests.test_notification_activation_store`: `Ran 1 test in 0.007s` / `OK`
- `packages.spine.tests.test_notification_activation_store_support` (16:22:56): `Ran 46 tests in 1.235s` / `OK`
- `packages.spine.tests.test_suite_integrity` (16:23:02): `Ran 6 tests in 42.297s` / `OK`. The only other output was a `StarletteDeprecationWarning` from the user site's fastapi.

### Does the unit remove, weaken or silently change any existing check?

**Changed checks.**
- **The gate entry's meaning changed**, from run-and-validate to record-binds. At 830c3c157, by my reading of `_execute_normal_native56`, the old entry raised `PRECONDITION` whenever `SPINE_STORE_NORMAL_BINDING` was unset, so it was red in any gate without a private binding. I read this; I did not drive it.
- **Two witnesses were removed** and four added, as enumerated above.
- **Pins moved:** the profile pin in the witness module (2 places) and in the support module (1 place), and the controller's pins (receipt, intent, producer, caller, normal support, and authority.py's MANIFEST and INPUTS rows).

**How each is disclosed.** All of these are in commit messages and the maker's report. Entry 32 names everything except the controller's authority.py re-pin (A4).

**What did not change.** Nothing outside these files changed: `git diff --stat` lists 10 files, none under `evals/`, `tools/`, `scripts/` or `.github/`, and none in the sealed set. The register change is an append (`+12/−0`).

**Answer.** No check was removed or changed silently. The one substantive narrowing — the gate no longer executes the 56 — is what ruling 239 ordered.

## BLOCKING

**None.**

## Advisory

- **A1. Outside the eleven pins, drift passes the gate. This is the ruled ceiling, and I drove it.** Ruling 64(b) asks: does the replacement let a STORE whose native evidence no longer holds pass the gate?
  - The answer is yes for drift in any of the 158 controller-manifest rows the record does not pin (drives: `tenancy.py`, `0001_tenants_and_rls.sql`, `notify/send.py` — entry `OK`, while the controller's own manifest check would refuse a re-run), and for any new migration (drive: `0130` — entry `OK`; the controller applies only its manifest, so even a re-run would not see it).
  - I do not block. Ruling 239 (`exchange/RULINGS_2026-10-11.md:21`) names the record's pins as "0129's sha, the support module's sha and the controller's sha"; the entry pins those three and eight more. The gap is disclosed in the record's second paragraph, in entry 32's ceiling (i) and in the entry's `ponytail:` comment.
  - Whether ruling 239's "refuses when any pinned input drifts" reaches the controller's transitive 161-row manifest is a reading of his ruling, so it is a fork for the founder, not a door's fix.
  - First recommendation: land as ruled, with entry 32 stating this reading explicitly.
  - Second recommendation: adopt the ponytail's upgrade (add the 158 rows to the record's pins). The cost is that any edit to migrations 0001–0128 or to the 30 product modules forces a new by-hand run on this one machine.
  - I did not establish whether other gate checks refuse edits to those 158 rows.
- **A2. "159 incumbent manifest rows" should read 158 by every definition I could construct.**
  - MANIFEST rows not among the record's pins = 158. MANIFEST rows tracked on local `main` = 158. `packages/spine/activation/__init__.py` is both pinned by the record and absent from `main`.
  - The figure appears in the record (pinned evidence: correct it by a later note that points back, never by an edit), in entry 32's ceiling (i), in the entry's `ponytail:` comment and in the maker's report.
  - This is wording; it changes no behaviour.
- **A3. The launch-nothing witness patches only `subprocess.Popen`.**
  - An entry that launched through `os.system`, `os.posix_spawn` or `os.fork` would not turn it red.
  - The entry's code is eleven lines and reads only files, so this weakens a witness, not the gate.
- **A4. Entry 32 does not name the controller's authority.py re-pin.**
  - Commit `ad1460fbf` moves `operate.py`'s and `case_caller.py`'s MANIFEST and INPUTS authority rows from 16942 `150ba9b0…` to 17671 `c2edd67d…`.
  - It is disclosed in that commit's message and in the maker's report, and its result is bound through the record's `operate.py` pin.
  - The controller is not a gate check. Still, the ordinary door would read the change more easily if entry 32's "What changed" carried one line for it.
- **A5. The new entry can go red as an ERROR rather than a FAILURE.**
  - Drive (c″) gave `IndexError`. Drive (d′) gave `StoreNormalFailure`, which rendered as a failure.
  - It is red either way, and nothing private is on that path; this only records that the removed rendering witness's "exactly one failure, zero errors" property has no successor.
- **A6. The 56's primary result is volatile and cannot be re-made.**
  - Today the private result matches the record (22646503 B `b806848a…`, 56 × pass/pass, child exit 0 ×56).
  - It lives only in a session scratchpad, and by (4) no one can reproduce it.
  - If the hand wants the claim "56 of 56 pass" to stay checkable after that scratchpad is pruned, a custody decision for that file is the hand's to make (it stays out of the public tree under the record's custody line).

## Could not verify

- **CI's Linux and Python 3.12.** I ran only local macOS Python 3.14.3. The maker's "local 3.12.14" green is a claim I did not reproduce, and the entry on CI's Linux 3.12 is unobserved.
- **The 56 cases themselves.** I did not re-run them and could not: see (4). "56 of 56 pass" is established only as far as the maker's run record, the pinned authority record and the private result's fields agree, which they do. I did not observe the run.
- **The old entry at 830c3c157.** That it refused `PRECONDITION` without a binding is established by reading `_execute_normal_native56`, not by a drive; the drive writes a capture directory under `/private/tmp` outside my scratch.
- **Stage A.** The acquisition, its seven fetches and the receipt `ad71b7bf…` are unobserved by me. I verified only that the profile's and the controller's pins name those identities, and that the profile's wheels and native roles are unchanged.
- **Cure F3's authority.py.** Whether the change to `packages/spine/activation/authority.py` (16942 → 17671 B) is itself reviewed and correct is outside this mandate, and I did not judge it.
- **The 158 unpinned rows.** Whether other gate checks (migration ledgers, module witnesses) would refuse edits to them is not established (A1).
- **What I left unread:** the contrasts controller and caller, and `native-source.json`'s pre-F3 authority bytes. The maker says neither is read by the entry or the run; I confirmed only that the entry does not read them.

SAFE