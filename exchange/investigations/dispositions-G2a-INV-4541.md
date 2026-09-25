*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# DISPOSITIONS — G2a (route · walk · window · work order), ruling 99's fan-out, wave 2 (INV-4541)

*Investigator 4541 (report-only; Claude Opus 5.5). I made nothing that lands, committed nothing, pushed nothing, and spawned no agents. Every sabotage σ was applied in my own detached worktree `~/Work/.libration-platform-worktrees/inv-4541`, one at a time, by `scratchpad/4541/sab.py`. The driver refuses to start a σ unless `git status --porcelain` is empty. It asserts that the σ is exactly one hunk and that its file is outside `tools/session.py`'s `SEALED` list (`tools/session.py:108`). It reverts with `git checkout -- <file>` and asserts that the tree is clean again. The harness cut my session three times (usage limits, HTTP 429). Twice I stopped the driver myself mid-σ (§1). Each restart reverted the one interrupted file first (`RECOVERED` lines at `scratchpad/4541/all.log:116` and `:244`). `git status --porcelain` was empty after the last σ, after the completion pass and at this writing.*

*How this file was written: I wrote the prose and the summary figures with the Write tool, copying each figure from a tool output named beside it. Seven blocks are mechanical renderings of the run records (`scratchpad/4541/gen.py`, and the E\*-red table from `ledger.json`): the per-module verdict table, the E\*-red table, the per-test entries, the σ ledger, the uncaught-σ list, the other-groups' reds and the table for 4542's tests. They were spliced into this file verbatim by one substitution command. No figure in them was retyped. Evidence lives under `…/scratchpad/4541/`: `sigmas.py` (the catalogue: old/new text of every hunk), `sigma/<σ>.diff`, `runs/<σ>/{A,B,C,C2}_<module>.json` (per-test status, where the failure surfaced, its first line, fixture errors), `runs/<σ>/done.json`, `runs/_baseline{,_after}/`, `trace/<module>.json`, `revmap.json`, `ledger.json`, `carve_decisions.json`, `manual.json`, `estar_check.json`. The scratchpad is volatile (a reboot cleared it once on 2026-09-25), so a door should copy what it needs first.*

## 0. The tree and the group

- **Tree:** `origin/main` = **`d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8`**. I read it with `git -C "…/Libration AI Platform" fetch -q origin` then `git rev-parse origin/main` at 2026-09-25T02:48:40Z. The worktree is detached there. I used `SPINE_TEST_WORKER=4541` and container `spine-intake-test-pg-4541` for every run; the driver removes the container before and after each module.
- **Since the inventory's `cc207fd5`:** `git log --oneline cc207fd5..HEAD | wc -l` → 46 commits. `git diff --shortstat cc207fd5..HEAD -- packages/spine/route packages/spine/walk.py packages/spine/window.py packages/spine/workorder` → 1 file, +275/−122: `route/apply.py`, by R-1 `1ff71846` ("the engine reads the real card"). Among G2's test files, only `test_route.py` (+43) and `test_statespec.py` (+27/−9) changed.
- **Owned (G2a):** `packages/spine/route/{resolve,apply}.py`, `walk.py`, `window.py` and `workorder/{contract,store,stub}.py`. By AST these hold **54 defs** (`scratchpad/4541/revmap.py`; nested defs count, class bodies do not), and **52 of them are run by some test** at this tree. **50 carry at least one σ.** The 4 without a σ: `WorkOrderPort.create` and `WorkOrderPort.poll` are a `Protocol`'s `...` bodies that nothing runs (`workorder/contract.py:301-303`). `OwnStore.__init__` and `StubbedVendor.__init__` are two attribute stores; a σ there only breaks arrangement. The inventory's 130 owned functions (§6a) count all of G2, including 4542's `criteria/` and `statespec/`.
- **Trace:** the inventory's `per_test.py`, extracted byte-for-byte from its appendix (sha256 `d46c488b568620d0c2075fb6f6697e19ff35be0a1d00704bfba40b70b0cd96e1`, identical to `scratchpad/4518/per_test.py`), run over all **125 modules** of the runner's `discover()` at this tree, one module per process, with the inventory's `usercustomize.py` shim on `PYTHONPATH`. **2,527 tests, all OK**, summed module wall 2,631 s (`scratchpad/4541/trace/summary.txt`, ended `TREE CLEAN`).
- **G2's twelve modules at this tree: 334 tests** (from the trace's per-module `Ran`): route 30, route_properties 26, criteria_declared 26, criteria_dedupe 16, criteria_expand 28, criteria_people 25, criteria_seal 36, campus_window 6, statespec 33, assignment 28, assignment_words 5, workorder 75. The brief's 333 is the inventory's figure.
- **My disposal set, 174 tests:**
  - all **137** tests of the four modules whose subject is G2a's code (`test_route`, `test_route_properties`, `test_campus_window`, `test_workorder`);
  - plus the **37** tests of 4542's modules whose own trace runs a G2a def: `test_criteria_seal` 34 and `test_criteria_expand` 2 (both via `workorder/contract.py::is_name_shaped`, called by `criteria/people.py:45`), and `test_assignment` 1 (via the engine `route/apply.py::commit_action`).
  - The other **160** G2 tests run no G2a def: they touch only the import-time class bodies of G2a modules. No G2a σ applies to them, so they are 4542's (§4.5).
- **E\*:** the named **172**: the inventory's §3b 171 plus doctrine §8.7's one. I read them from `scratchpad/4518/estar.json` (sha256 `96079ae8a5b88e894c54416e5e438829264298e4f4e4261ec710819fd9549665`), after checking that file against the inventory: its per-module counts match all 25 rows of §3b, all 87 names §3b carries are present, and §8.7's admission is present. All 172 appear in this tree's trace.
- **E\*-qualifying tests in G2:** **none.** Across the 334 G2 tests, 0 run a product route handler (the 49 routes of `api/app.py`, `api/console_api.py` and `api/session.py`, enumerated from the app and its two routers), 0 run `worker.py::beat`, and 0 mention `TestClient` or the published verifier (a trace scan plus a text scan). None is named E\*, and none qualifies by §2's letter.
- **A cross-check of the named list** (not a finding): I re-applied the inventory's §3 rule to this tree's traces over the 25 E\* modules (`scratchpad/4541/estar_check.py`). It derives 152 tests, of which 136 agree with the named list; 36 are named but not derived and 16 are derived but not named. The 36 trace to two approximations of mine. My rule reads the OIDC callback, a GET, as read-only (27 `test_session_oidc` tests). My body-text rule does not see the CLI when it is invoked through `self._run` (9 `test_third_party_verifier` tests, `test_third_party_verifier.py:188-190`). The disagreement is therefore not established as an error in the named list. The dispositions below use the named 172.
- **Walls kept:** no walled path was opened. Every search ran over `packages/`, `evals/` or `tools/`, or carried `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. No sealed file was edited, even uncommitted. Fictional data only.

## 1. The baseline, the budget and the run

- **Before the first σ** (03:34:57Z–03:48:29Z): G2's 12 modules plus the 25 modules holding named E\*, i.e. **37 modules, 832 tests, 0 red, 0 fixture errors**. The summed per-module wall is 811.1 s (`python3 sab.py baseline before`; records in `runs/_baseline/`).
- **After the last σ** (ended 10:53:00Z): the same 37 modules, **832 tests, 0 red**, 970.2 s (`python3 sab.py baseline after`; `runs/_baseline_after/`; `after.log` ends `exit=0` with an empty `git status --porcelain`).
- **The run rule, per σ on function f.** The reverse map is this tree's trace; a test covers f if its own trace or its class fixture ran f.
  - **Phase A:** every G2 module whose tests run f.
  - **Phase B:** runs **iff** a G2 test that is outside the carve-out and not yet decided KEEP reddened in A. It runs only the named-E\* tests that run f (by name, module by module, most covering tests per second first) and **stops at the first module in which a named E\* is red**. A σ whose function no named-E\* test runs is recorded "no named E\* test runs it". Inventory §6b step 3 allows this: an E\* test that never executes the sabotaged function cannot change verdict on it. The exceptions are SQL, module-level code and subprocesses: my σ touch no SQL and no subprocess, and my 3 module-level σ (168, 169, 175) have no product reader.
  - **Phase C:** runs **iff** A reddened nothing. It runs every other covering module, cheapest first, and stops at the first red; a covering set of ≤ 180 s runs whole.
  - **Phase C2** (§1, budget): completes C for every σ whose C was capped while still uncaught.
- **Fixture-red** (inventory §6b rule 8): **0**. No σ made any class fixture fail. **Timeouts or hangs: 0.**
- **Budget, measured on the first ten σ** (all `route/resolve.py`, run 03:48:29Z–04:25:38Z with C uncapped): 2,229.2 s in all, mean 222.9 s, median 140.3 s (`go1.log`). At that mean, 176 σ project to ≈ 10.9 h serial, over the brief's ~10 h. I therefore narrowed phase C only:
  - capped at 600 s per σ for σ 011–029, 240 s for σ 030–039 and 120 s from σ 040 on;
  - the remaining σ reordered resolve → work order → engine → window → walk (`walk.py`'s σ reach no G2 test, so they only feed the shared ledger).
  - **Every σ that stayed uncaught under a cap was then completed** (C2: 18 σ, 97 module runs, 3,255.9 s; `c2.log`). So no "uncaught" below rests on a cap.
  - A σ that reddened some test under a cap has other groups' covering modules unrun; that affects only the shared ledger (§2.5), never a G2a disposition, because phase A always ran whole.
- **Totals:**
  - **177 σ**, each one hunk: classes c 84 · b 50 · d 27 · a 9 · f 4 · e 3; files `route/resolve.py` 29 · `route/apply.py` 48 · `walk.py` 8 · `window.py` 9 · `workorder/contract.py` 20 · `workorder/store.py` 59 · `workorder/stub.py` 4.
  - **915 σ×module runs** (A 303 · B 111 · C 404 · C2 97).
  - σ wall 20,350.8 s plus C2 3,255.9 s = **6.56 h** serial.
  - **144 σ reddened at least one test; 33 reddened nothing in every covering module** (§3). 126 reddened a G2 test; 18 were caught only outside G2. **21 σ reddened a named E\*** in some phase (002, 035, 041, 042, 049, 054, 058, 070, 072, 077, 078, 107, 112, 113, 114, 118, 120, 121, 133, 134, 172).
- **Three σ were added after I read results:** 174 and 175 (the static "AI never routes" law: a parameter a model's output could enter by, and a network-client import) and 177. **σ 176 is weak:** its nonce is `id()` of a freed object, which CPython can reuse between two calls. It reddened 6 tests, but not the one whose property it targets. σ 177 (a monotonic nonce) is the σ 176 meant to be. **σ 138 is also weak:** it rewrote the conflict seal's tracker label to "absent", which keeps the one word its witness asserts (`test_workorder.py:1750`). That test is not faulted for it.
- **Two σ are universal:** 002 (no edge type matches the routing mark, so `resolve` refuses every routing) and 107 (`received_at` rendered as text, so every non-elevated packet fails the stamp law at construction). They break every covering test's arrangement. Where they are the only σ that redden a test, the test is read UNDECIDED rather than FOLD (§4.2, G4b's precedent).

## 2. Dispositions

**How each verdict was reached** (doctrine §3; §8.2's FOLD/DELETE rule; §8.5 ruling 110; §8.6 PR-17):
- **C(T)** is the G2a defs the test's own trace ran, plus those its class fixture ran.
- **"T red on σ"** means T was FAIL or ERROR in its module's run with σ applied, not at baseline, with its class fixture standing. The parenthesis says where the failure surfaced: `assert` is T's own assertion; `body:<Exc>` is an exception in T's body; `helper:<fn>:<Exc>` is an exception inside a test-module helper, i.e. T's arrangement.
- **KEEP:** some σ reddens T, and phase B ran whole over that σ's covering named E\* with none red (the "sole σ").
- **FOLD into E:** every σ that reddens T also reddens a named E. T makes an assertion about that σ which E does not (§8.2), so E is named with the assertion that moves.
- **UNDECIDED:** G2a's σ cannot discriminate T's own assertion (only universal σ, or only arrangement), so the owning group's σ decide.
- **Waits:** C(T) runs another group's code, whose σ could still make T KEEP.
- **DELETE — nothing caught:** ruling 110.
- **KEEP (§5):** carved; the reason is given, and the table's own reading is reported beside it.

The carve-out is confirmed by reading for my four modules (§2.1). For 4542's tests I keep the inventory's first-sight rule, and 4542 confirms.

### 2.1 The carve-out, confirmed by reading (my four modules)
- The inventory's §4b rule, re-applied to the test names at this tree (`scratchpad/4541/carve.py`), catches **58** tests in my modules: **43 firm, 15 candidate**.
- **Confirmed: 40.** These are all 26 of `test_route_properties` (module-wide F: the header says it is AC-11's property suite, `test_route_properties.py:1-26`) and 14 by reading.
- **Rejected: 18.** In each the name matched but the subject is not a security refusal or privacy boundary:
  - "TENANTS" in `test_HIS_numbers_on_the_TENANTS_OWN_clock` is a timezone;
  - "FOREIGN" in five `test_workorder` names is the CMMS or a contract version;
  - the rest are state-machine, lease, CHECK-shape or timestamp laws.
- **Added: 12**, not on the inventory's list. On reading, each witnesses a privacy boundary, a person-data refusal or an identity refusal:
  - `test_route`: `…QUARANTINED_seat…NEVER_OWNS` (the class gate), `…resolve_takes_NO_model_output_and_calls_NO_provider` ("AI never routes") and `…ELEVATED_card_is_never_HANDED_to_its_resolved_chain` (W6-3 existence scoping);
  - `test_workorder`: `…ELEVATED_card_composes_the_MINIMAL_form`, `…ELEVATED_packet_says_WHETHER_not_HOW_MANY`, `…PORTS_their_ref_is_CHECKED_like_a_HUMANS`, `…packet_TYPE_has_no_field_a_secret_could_live_in`, `…ENTERED_BY_and_THEIR_REF_are_governed_AT_REST`, `…WIRE_LINKED_row_cannot_be_RELABELLED_as_HUMAN_KEYED`, `…MANUAL_ENTRY_names_its_human_ON_THE_ROW_and_is_ONE_WAY`, `…FAILING_card_is_named_by_ID_and_TYPE_never_its_MESSAGE` and `…HUMAN_seat_named_like_the_POLL_cannot_walk_the_card_with_a_RELEASE`.
  - Each reason is in `carve_decisions.json` and in the test's entry below. **The 12 are my reading and go to the orchestrator (§4.3).**
- **Carved in my modules: 52 (40 + 12).**
- **PR-17 applied once more:** `test_a_DEFAULT_card_on_the_same_graph_still_ROUTES_with_no_scope` is the can-it-fail control of a carved guard and is KEEP (§5) with it, making **53**. Three generator controls of the property suite carry the PR-17 reason besides F (their entries say so).
- **The table alone, for the 52 carved:**
  - 31 have a sole G2a σ, so the table would KEEP them anyway.
  - 5 are reddened only by σ that also redden a named E\*.
  - 13 are reddened only by σ that reddened carved tests alone, so phase B, which carved tests do not trigger, never ran.
  - 3 are reddened by no G2a σ: the gap pin `…depth_is_BELOW_the_ratified_floor_TRIPWIRE`, the generator control `…generator_actually_produces_QUARANTINED_nodes`, and `…packet_TYPE_has_no_field…`, whose σ would add a field rather than change one.

### 2.2 The verdict table (every test G2a's σ reached)
`python3 scratchpad/4541/ledger.py && python3 scratchpad/4541/gen.py` renders it from `ledger.json`:

| module | tests at d68cc7ad | reached by G2a's σ run | KEEP (§5) | KEEP | UNDECIDED | FOLD into E | FOLD/DELETE on G2a's σ, waits on another group | nothing caught by G2a's σ (waits on another group) | DELETE (nothing caught) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `test_assignment` | 28 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| `test_campus_window` | 6 | 6 | 0 | 5 | 0 | 0 | 0 | 0 | 1 |
| `test_criteria_expand` | 28 | 2 | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| `test_criteria_seal` | 36 | 34 | 2 | 1 | 0 | 0 | 0 | 31 | 0 |
| `test_route` | 30 | 30 | 4 | 19 | 2 | 4 | 0 | 1 | 0 |
| `test_route_properties` | 26 | 26 | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| `test_workorder` | 75 | 75 | 23 | 41 | 5 | 2 | 2 | 2 | 0 |
| **total** | — | 174 | **55** | **66** | **7** | **6** | **3** | **36** | **1** |

- **My four modules, 137 tests:** KEEP (§5) 53 · KEEP 65 · UNDECIDED 7 · FOLD into E 6 · FOLD/DELETE waiting on another group 2 · nothing caught by G2a (waits on another group) 3 · **DELETE, nothing caught, 1**.
- **4542's modules, 37 tests:** KEEP (§5, first sight) 2 · KEEP 1 · FOLD/DELETE waiting 1 · nothing caught by G2a (waits on 4542) 33.
- **Ruling 110** changed 1 disposition to DELETE ("nothing caught"): `test_campus_window::…NO_TIMEZONE…`, with a finding (§3).

### 2.3 The σ that reddened a named E\* (phase B; B stops at the first red module)

| σ | named E\* red in phase B (first red module; B stops there) |
|---|---|
| 002 | `test_living_loop`: `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`, `LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it`, `LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT`, `LivingLoop.test_the_RAIL_REFUSES_A_SECOND_ARM_AT_THE_SCHEMA` |
| 035 | `test_console_holds`: `Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM`, `Holds.test_a_REJECTED_draft_leaves_the_obligation_OWED_and_the_axis_GUIDING`, `Holds.test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete`, `Holds.test_the_REOPEN_door_refuses_401_422_404_FLAT_409_writing_nothing` |
| 041 | `test_living_loop`: `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`, `LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` |
| 042 | `test_console_holds`: `Holds.test_THE_LOOP_CLOSES`, `Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM`, `Holds.test_a_card_still_holding_ONE_of_the_four_is_still_REFUSED`, `Holds.test_the_REOPEN_door_refuses_401_422_404_FLAT_409_writing_nothing` |
| 049 | `test_living_loop`: `LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` |
| 054 | `test_console_holds`: `Holds.test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete` |
| 058 | `test_living_loop`: `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`, `LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it`, `LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT`, `LivingLoop.test_the_RAIL_REFUSES_A_SECOND_ARM_AT_THE_SCHEMA` |
| 070 | `test_triage_exits`: `TriageExits.test_manual_route_with_a_BLANK_REASON_is_refused` |
| 107 | `test_living_loop`: `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`, `LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` |
| 112 | `test_living_loop`: `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`, `LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` |
| 113 | `test_console_dispatch`: `Dispatch.test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings` |
| 114 | `test_console_dispatch`: `Dispatch.test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings` |
| 118 | `test_living_loop`: `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` |
| 120 | `test_living_loop`: `LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`, `LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` |
| 121 | `test_console_dispatch`: `Dispatch.test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings` |
| 133 | `test_living_loop`: `LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` |
| 134 | `test_living_loop`: `LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` |
| 172 | `test_console_dispatch`: `Dispatch.test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings` |

### 2.4 Per-test entries (my four modules)
The σ numbers index the ledger in §6. Each entry's **run line** is `runs/<σ>/A_<module>.json`, produced by `SPINE_TEST_WORKER=4541 PYTHONDONTWRITEBYTECODE=1 python3 scratchpad/4541/run_tests.py <out.json> <module>` from the worktree root with σ applied. **E\* run lines** are `runs/<σ>/B_<module>.json`, produced by the same runner given the covering E\* test names. The diff is `sigma/<σ id>.diff`.


### test_campus_window

#### `CampusWindow.test_EVERY_DAY_answers_the_weekend_when_ratified`
- **C(T)** (traced, G2a-owned): `window.py::assemble_window`, `window.py::assemble_window.<locals>.window_at` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 086 (assert) · green although σ's function is in C(T): 083, 084, 085, 087, 088, 089, 090, 091.
- **Named E\* on each σ that reddened T:** 086 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 086 (no named E* red on it).
#### `CampusWindow.test_HIS_numbers_on_the_TENANTS_OWN_clock`
- **C(T)** (traced, G2a-owned): `window.py::assemble_window`, `window.py::assemble_window.<locals>.window_at` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 089 (assert), 091 (assert) · green although σ's function is in C(T): 083, 084, 085, 086, 087, 088, 090.
- **Named E\* on each σ that reddened T:** 089 → none (no named E\* test runs the function); 091 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 089, 091 (no named E* red on it).
#### `CampusWindow.test_NO_TIMEZONE_is_unconfigured_NOT_a_guessed_clock`
- **C(T)** (traced, G2a-owned): `window.py::assemble_window` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** none · green although σ's function is in C(T): 083, 084, 085, 086, 087.
- **Disposition:** **DELETE — nothing caught** (ruling 110), **with a finding**: σ 083 removes exactly the refusal this test names, and T stays green, because `ZoneInfo(None)` then raises `TypeError` (measured: `TypeError expected str, bytes or os.PathLike object, not NoneType`), which `window.py:60` catches and answers "the tenant's timezone None is not an IANA zone…" — also containing "timezone", the one word T asserts (`test_campus_window.py:128`). C(T) is `window.py::assemble_window` alone; a G6 σ of 0075's column can redden only T's INSERT (its arrangement). The alternative to deletion — asserting the no-timezone reason itself, which would make T the witness of σ 083 — is a test change, the orchestrator's call (§4).
#### `CampusWindow.test_a_NAIVE_datetime_is_refused_not_misread`
- **C(T)** (traced, G2a-owned): `window.py::assemble_window`, `window.py::assemble_window.<locals>.window_at` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 088 (assert) · green although σ's function is in C(T): 083, 084, 085, 086, 087, 089, 090, 091.
- **Named E\* on each σ that reddened T:** 088 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 088 (no named E* red on it).
#### `CampusWindow.test_a_NEVER_OPEN_window_is_unconfigured_LOUDLY`
- **C(T)** (traced, G2a-owned): `window.py::assemble_window` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 085 (assert) · green although σ's function is in C(T): 083, 084, 086, 087.
- **Named E\* on each σ that reddened T:** 085 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 085 (no named E* red on it).
#### `CampusWindow.test_the_WEEKEND_is_after_hours`
- **C(T)** (traced, G2a-owned): `window.py::assemble_window`, `window.py::assemble_window.<locals>.window_at` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 090 (assert) · green although σ's function is in C(T): 083, 084, 085, 086, 087, 088, 089, 091.
- **Named E\* on each σ that reddened T:** 090 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 090 (no named E* red on it).

### test_route

#### `RouteCalendarTest.test_AFTER_HOURS_falls_past_a_dark_desk_to_the_on_call_seat`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_resolve:ValueError), 006 (assert), 013 (assert), 017 (assert), 018 (assert) · green although σ's function is in C(T): 23 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 006 → none (B whole: 5 covering E\* tests); 013 → none (B whole: 5 covering E\* tests); 017 → none (B whole: 5 covering E\* tests); 018 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 006, 013, 017 (no named E* red on it).
#### `RouteCalendarTest.test_an_UNSCHEDULED_seat_answers_in_EVERY_window`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_resolve:ValueError), 006 (assert), 017 (assert), 018 (assert) · green although σ's function is in C(T): 24 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 006 → none (B whole: 5 covering E\* tests); 017 → none (B whole: 5 covering E\* tests); 018 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 006, 017 (no named E* red on it).
#### `RouteCalendarTest.test_the_fall_to_an_open_desk_is_RECORDED_in_the_rule_path`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_resolve:ValueError), 016 (assert) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 016 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 016 (no named E* red on it).
#### `RouteResolutionTest.test_a_FIFTH_routing_edge_is_picked_up_with_NO_code_change`
- **C(T)** (traced, G2a-owned): `route/resolve.py::routing_edge_types` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 001 (assert), 002 (assert) · green although σ's function is in C(T): none.
- **Named E\* on each σ that reddened T:** 001 → none (B whole: 5 covering E\* tests); 002 → 4 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP** — the only witness of σ 001 (no named E* red on it).
#### `RouteResolutionTest.test_a_QUARANTINED_seat_behind_an_ASSERTED_edge_NEVER_OWNS`
- **C(T)** (traced, G2a-owned): `route/resolve.py::_first_owner`, `route/resolve.py::_partition_known`, `route/resolve.py::_release_in_force`, `route/resolve.py::resolve`, `route/resolve.py::routing_edge_types` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_resolve:ValueError) · green although σ's function is in C(T): 14 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP (§5)** — ADDED: the class gate (a model's hypothesis-class node never becomes the accountable owner, 0031/0033) — a privilege/security refusal, the same subject the inventory carves module-wide in test_graph_release. The §3 table alone would read: FOLD/DELETE (every σ that reddened it also reddened a named E*).
#### `RouteResolutionTest.test_an_UNOWNED_class_yields_routing_exception_WITH_the_partial_path`
- **C(T)** (traced, G2a-owned): `route/resolve.py::_first_owner`, `route/resolve.py::_partition_known`, `route/resolve.py::_release_in_force`, `route/resolve.py::resolve`, `route/resolve.py::routing_edge_types` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_resolve:ValueError) · green although σ's function is in C(T): 14 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`.
- **Disposition:** **UNDECIDED (only universal σ)** — the only σ that redden T (002) make their function raise on every call, and each also reddens named E* (`test_living_loop`). The table's letter reads FOLD/DELETE naming that E; G2a's σ cannot discriminate T's own assertion (G4b's precedent, §4.2).
#### `RouteResolutionTest.test_an_elevator_report_resolves_to_the_vertical_transport_seat`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_resolve:ValueError), 008 (assert), 013 (assert), 017 (assert), 023 (assert), 024 (assert) · green although σ's function is in C(T): 22 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 008 → none (B whole: 5 covering E\* tests); 013 → none (B whole: 5 covering E\* tests); 017 → none (B whole: 5 covering E\* tests); 023 → B not run; 024 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 008, 013, 017 (no named E* red on it).
#### `RouteResolutionTest.test_an_entity_the_release_does_not_KNOW_is_reported_separately`
- **C(T)** (traced, G2a-owned): `route/resolve.py::_first_owner`, `route/resolve.py::_partition_known`, `route/resolve.py::_release_in_force`, `route/resolve.py::resolve`, `route/resolve.py::routing_edge_types` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_resolve:ValueError), 011 (assert), 012 (assert) · green although σ's function is in C(T): 001, 003, 004, 005, 006, 007, 008, 009, 010, 013, 014, 174.
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 011 → none (B whole: 5 covering E\* tests); 012 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 011 (no named E* red on it).
#### `RouteResolutionTest.test_an_ontology_marking_NO_routing_edge_REFUSES_loudly`
- **C(T)** (traced, G2a-owned): `route/resolve.py::routing_edge_types` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 001 (assert) · green although σ's function is in C(T): 002.
- **Named E\* on each σ that reddened T:** 001 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 001 (no named E* red on it).
#### `RouteResolutionTest.test_an_urgency_the_policy_does_not_name_gets_the_TIGHTEST_clock`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_resolve:ValueError), 008 (assert), 025 (assert), 026 (assert), 173 (assert) · green although σ's function is in C(T): 23 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 008 → none (B whole: 5 covering E\* tests); 025 → B not run; 026 → B not run; 173 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 008 (no named E* red on it).
#### `RouteResolutionTest.test_backups_resolve_along_the_chain`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_resolve:ValueError), 017 (assert) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 017 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 017 (no named E* red on it).
#### `RouteResolutionTest.test_resolve_takes_NO_model_output_and_calls_NO_provider`
- **C(T)** (traced, G2a-owned): — · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 174 (assert), 175 (assert) · green although σ's function is in C(T): none.
- **Named E\* on each σ that reddened T:** 174 → B not run; 175 → none (no named E\* test runs the function).
- **Disposition:** **KEEP (§5)** — ADDED: 'AI never routes' — no model output parameter and no model/network client import in routing (an egress/model-boundary guard). The §3 table alone would read: KEEP (sole σ 175).
#### `RouteResolutionTest.test_the_RULE_PATH_is_recorded_which_edges_and_which_release`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_resolve:ValueError), 014 (assert), 022 (assert), 023 (assert) · green although σ's function is in C(T): 24 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 014 → none (B whole: 5 covering E\* tests); 022 → B not run; 023 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 014 (no named E* red on it).
#### `RouteResolutionTest.test_the_SAME_entity_routes_ELSEWHERE_for_a_different_class`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_resolve:ValueError), 017 (assert) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 017 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 017 (no named E* red on it).
#### `RouteResolutionTest.test_the_cycle_guard_actually_TERMINATES_a_cyclic_chain`
- **C(T)** (traced, G2a-owned): `route/resolve.py::_chain` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 019 (body:RuntimeError) · green although σ's function is in C(T): 020, 021.
- **Named E\* on each σ that reddened T:** 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 019 (no named E* red on it).
#### `RouteSealAndStateTest.test_ALL_THREE_branches_SEAL_the_leaf_and_the_run_OVERRIDE_NEITHER`
- **C(T)** (traced, G2a-owned): 22 G2a defs (route/apply.py, route/resolve.py) · 9 functions of other groups (G2-4542, G3a, G5) · E\*: not E*.
- **T on σ — red:** 002 (body:ValueError), 013 (assert), 041 (body:IndexError), 058 (assert), 059 (assert), 065 (assert), 066 (body:KeyError) · green although σ's function is in C(T): 68 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 013 → none (B whole: 5 covering E\* tests); 041 → 2 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`; 059 → B not run; 065 → B not run; 066 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 013 (no named E* red on it).
#### `RouteSealAndStateTest.test_a_DEFAULT_card_on_the_same_graph_still_ROUTES_with_no_scope`
- **C(T)** (traced, G2a-owned): 21 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (body:ValueError), 058 (assert) · green although σ's function is in C(T): 68 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP (§5, PR-17)** — the can-it-fail control of the carved elevated gate `test_an_ELEVATED_card_is_never_HANDED_to_its_resolved_chain`: its docstring says "A gate that refused every card would pass the witness above" (`test_route.py:513-515`). By PR-17 (doctrine §8.6) a guard's can-it-fail control lives with the guard it certifies. The §3 table alone would read FOLD/DELETE: σ 058 (elevation inverted) reddens it at its assertion and 4 named E\* in `test_living_loop`.
#### `RouteSealAndStateTest.test_a_SUCCESSFUL_route_seals_the_entity_it_COULD_NOT_SEE`
- **C(T)** (traced, G2a-owned): 21 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (body:ValueError), 009 (assert), 011 (assert), 012 (assert), 041 (body:IndexError), 058 (assert), 064 (assert) · green although σ's function is in C(T): 63 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 009 → none (B whole: 5 covering E\* tests); 011 → none (B whole: 5 covering E\* tests); 012 → B not run; 041 → 2 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`; 064 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 009, 011 (no named E* red on it).
#### `RouteSealAndStateTest.test_a_human_OVERRIDE_records_its_reason_and_a_named_actor`
- **C(T)** (traced, G2a-owned): 16 G2a defs (route/apply.py, route/resolve.py) · 9 functions of other groups (G2-4542, G3a, G5) · E\*: not E*.
- **T on σ — red:** 002 (body:ValueError), 041 (body:IndexError), 054 (assert), 073 (assert), 074 (assert) · green although σ's function is in C(T): 55 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 041 → 2 named E\* red in `test_living_loop`; 054 → 1 named E\* red in `test_console_holds`; 073 → none (B whole: 3 covering E\* tests); 074 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 073 (no named E* red on it).
#### `RouteSealAndStateTest.test_a_resolved_route_moves_the_card_AND_seals_its_reason`
- **C(T)** (traced, G2a-owned): 21 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (body:ValueError), 015 (assert), 017 (assert), 041 (assert), 054 (assert), 058 (assert), 063 (assert) · green although σ's function is in C(T): 63 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 015 → none (B whole: 5 covering E\* tests); 017 → none (B whole: 5 covering E\* tests); 041 → 2 named E\* red in `test_living_loop`; 054 → 1 named E\* red in `test_console_holds`; 058 → 4 named E\* red in `test_living_loop`; 063 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 015, 017 (no named E* red on it).
#### `RouteSealAndStateTest.test_an_ELEVATED_card_is_never_HANDED_to_its_resolved_chain`
- **C(T)** (traced, G2a-owned): 21 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (body:ValueError), 015 (assert), 017 (assert), 041 (body:IndexError), 055 (body:TypeError), 058 (assert), 059 (assert), 060 (body:TypeError), 061 (assert), 062 (assert) · green although σ's function is in C(T): 60 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 015 → none (B whole: 5 covering E\* tests); 017 → none (B whole: 5 covering E\* tests); 041 → 2 named E\* red in `test_living_loop`; 055 → B not run; 058 → 4 named E\* red in `test_living_loop`; 059 → B not run; 060 → B not run; 061 → B not run; 062 → B not run.
- **Disposition:** **KEEP (§5)** — ADDED: W6-3 existence-scoping (0038) — an elevated report is never handed to its presumptive implicated chain; a privacy boundary. The §3 table alone would read: KEEP (sole σ 015, 017).
#### `RouteSealAndStateTest.test_an_ELEVATED_card_with_NO_owner_is_a_PLAIN_exception`
- **C(T)** (traced, G2a-owned): 15 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (body:ValueError), 041 (body:IndexError) · green although σ's function is in C(T): 53 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 041 → 2 named E\* red in `test_living_loop`.
- **Disposition:** **UNDECIDED (reading for the orchestrator, §4)** — the only σ that redden it are 002 (universal) and 041 (no event staged at all: `IndexError` at `self._events(card)[0]`, `test_route.py:545`), each also reddening named E\* in `test_living_loop`; no G2a σ reaches its own assertion (no scope is invented when no owner resolved, `test_route.py:544-547`). It is the carved elevated guard's other edge ("the derivation rule's boundary", `:533-536`). First recommendation: KEEP under PR-17 as the guard's boundary control; second: FOLD into the two named E\* red on σ 041.
#### `RouteSealAndStateTest.test_an_override_with_NO_reason_is_REFUSED`
- **C(T)** (traced, G2a-owned): 16 G2a defs (route/apply.py, route/resolve.py) · 9 functions of other groups (G2-4542, G3a, G5) · E\*: not E*.
- **T on σ — red:** 002 (body:ValueError), 070 (assert), 071 (assert) · green although σ's function is in C(T): 57 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 070 → 1 named E\* red in `test_triage_exits`; 071 → none (B whole: 3 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 071 (no named E* red on it).
#### `RouteSealAndStateTest.test_an_unresolvable_route_seals_route_exception_with_its_path`
- **C(T)** (traced, G2a-owned): 15 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (body:ValueError), 041 (body:IndexError) · green although σ's function is in C(T): 53 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 041 → 2 named E\* red in `test_living_loop`.
- **Disposition:** **FOLD into E** — E = the named E\* red on σ 041: `test_living_loop::LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` and `…test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` (σ 002 also reddens both). The assertion that moves: the UNRESOLVED branch moves the card to `routing_exception` and seals `route.exception` carrying `reached` (`test_route.py:603-613`) — E drives only the success branch. Note: despite its name, T never asserts the partial path, and σ 069 (the plain exception's partial path not sealed) is uncaught everywhere (§3).
#### `RouteSealAndStateTest.test_atomicity_holds_in_the_OTHER_statement_order_too`
- **C(T)** (traced, G2a-owned): 20 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (body:ValueError), 041 (assert), 043 (assert) · green although σ's function is in C(T): 66 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 041 → 2 named E\* red in `test_living_loop`; 043 → none (B whole: 26 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 043 (no named E* red on it).
#### `RouteSealAndStateTest.test_the_ENGINE_refuses_WHOLE_an_effect_it_cannot_write`
- **C(T)** (traced, G2a-owned): `route/apply.py::_action`, `route/apply.py::_added_slots`, `route/apply.py::_guard_and_effect`, `route/apply.py::_real_state`, `route/apply.py::commit_action` · 9 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 050 (assert) · green although σ's function is in C(T): 18 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 050 → none (B whole: 11 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 050 (no named E* red on it).
#### `RouteSealAndStateTest.test_the_card_MOVE_and_its_EVENT_are_atomic`
- **C(T)** (traced, G2a-owned): 16 G2a defs (route/apply.py, route/resolve.py) · 2 functions of other groups (G5) · E\*: not E*.
- **T on σ — red:** 042 (assert) · green although σ's function is in C(T): 54 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 042 → 4 named E\* red in `test_console_holds`.
- **Disposition:** **FOLD into E** — the only σ that reddens it is 042 (a refusal swallowed), which also reddens 4 named E\* in `test_console_holds` (`THE_LOOP_CLOSES`, `TWO_OF_THE_FOUR_HOLDS_…`, `a_card_still_holding_ONE_of_the_four_…`, `the_REOPEN_door_refuses_…_writing_nothing`). The assertion that moves: a CAS-refused routing stages no event (`test_route.py:630-633`). As its sibling's docstring says (`:636-644`), this leg is blind to the transaction: σ 043 (the engine's transaction dropped) leaves it green and reddens the sibling instead.
#### `RouteSealAndStateTest.test_the_literal_is_READ_from_the_statespec_not_chosen_here`
- **C(T)** (traced, G2a-owned): `route/apply.py::_literal` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** none · green although σ's function is in C(T): 028.
- **Disposition:** **nothing caught by G2a's σ** — σ 028 (a multi-literal action takes its last word) cannot move a single-literal answer. C(T) is `route/apply.py::_literal` over `statespec/model.py`'s `REFINEMENT` table (4542's): **waits on 4542's σ of `REFINEMENT`**; if none reddens it, ruling 110's DELETE ("nothing caught").
#### `RouteSealAndStateTest.test_the_statespec_REFUSES_routing_from_a_state_it_does_not_rule`
- **C(T)** (traced, G2a-owned): `route/apply.py::ActionRefused.__init__`, `route/apply.py::_action`, `route/apply.py::_guard_and_effect` · 8 functions of other groups (G2-4542) · E\*: not E*.
- **T on σ — red:** 035 (assert) · green although σ's function is in C(T): 027, 029, 036, 037, 038.
- **Named E\* on each σ that reddened T:** 035 → 4 named E\* red in `test_console_holds`.
- **Disposition:** **FOLD into E** — the only σ that reddens it is 035 (the model's guard ignored), which also reddens 4 named E\* in `test_console_holds`. The assertion that moves: `routing_success` from `received` is refused by the model (`test_route.py:689-692`); E asserts refusals of other actions under the same σ. (DELETE instead if the hand reads "a refusal by the same guard" as the same assertion — §8.2's line; I read it conservatively.)
#### `RouteSealAndStateTest.test_the_target_state_comes_FROM_the_statespec_not_from_this_code`
- **C(T)** (traced, G2a-owned): 21 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (body:ValueError), 054 (assert), 058 (assert) · green although σ's function is in C(T): 67 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 054 → 1 named E\* red in `test_console_holds`; 058 → 4 named E\* red in `test_living_loop`.
- **Disposition:** **FOLD into E** — reds: 002 (universal), 054 (the effect's protect not written; E = `test_console_holds::Holds.test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete`), 058 (E = 4 named E\* in `test_living_loop`). The assertion that moves: routing lands the card exactly at the statespec's computed (base, resolve, protect) (`test_route.py:672-687`).

### test_route_properties

#### `RoutePropertyTest.test_p10_every_named_entity_lands_in_EXACTLY_ONE_bucket`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 009 (assert), 011 (assert), 012 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 23 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 009 → none (B whole: 5 covering E\* tests); 011 → none (B whole: 5 covering E\* tests); 012 → B not run; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 009, 011, 019).
#### `RoutePropertyTest.test_p11_an_exception_NEVER_names_an_owner`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p12_the_partial_path_is_a_GENUINE_PREFIX_of_the_walk`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p13_the_ack_deadline_is_always_AFTER_now`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p14_the_sla_is_never_TIGHTER_than_the_ack_window`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 019 (helper:_run:RuntimeError), 024 (assert) · green although σ's function is in C(T): 25 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 019 → none (B whole: 5 covering E\* tests); 024 → B not run.
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p15_urgency_is_MONOTONE_on_the_same_path`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p16_an_UNRECOGNISED_urgency_is_never_LOOSER_than_a_named_one`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p17_the_owner_ANSWERS_in_the_window_or_has_no_rota`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 006 (assert), 017 (assert), 018 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 23 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 006 → none (B whole: 5 covering E\* tests); 017 → none (B whole: 5 covering E\* tests); 018 → B not run; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 006, 017, 019).
#### `RoutePropertyTest.test_p18_the_window_changes_WHO_answers_never_WHAT_the_release_HOLDS`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 009 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 25 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 009 → none (B whole: 5 covering E\* tests); 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 009, 019).
#### `RoutePropertyTest.test_p19_no_node_from_ANOTHER_tenants_release_is_ever_returned`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 003 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 25 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 003 → B not run; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p1_same_inputs_same_release_same_outcome`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p20_every_returned_node_belongs_to_the_reported_release`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 003 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 25 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 003 → B not run; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p21_the_NEWER_release_is_the_one_in_force`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 003 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 25 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 003 → B not run; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p22_an_exceptions_REASON_tells_the_truth_about_its_PATH`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 003 (assert), 006 (assert), 007 (assert), 010 (assert), 014 (assert), 017 (assert), 018 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 19 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 003 → B not run; 006 → none (B whole: 5 covering E\* tests); 007 → B not run; 010 → B not run; 014 → none (B whole: 5 covering E\* tests); 017 → none (B whole: 5 covering E\* tests); 018 → B not run; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 006, 014, 017, 019).
#### `RoutePropertyTest.test_p2_the_rule_path_REPLAYS_to_the_recorded_owner`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 014 (assert), 016 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 24 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 014 → none (B whole: 5 covering E\* tests); 016 → none (B whole: 5 covering E\* tests); 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 014, 016, 019).
#### `RoutePropertyTest.test_p3_only_the_INJECTED_clock_moves_the_deadlines`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p4_every_owner_is_a_node_IN_the_release_in_force`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 003 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 25 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 003 → B not run; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p5_every_rule_path_edge_EXISTS_with_that_type`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 003 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 25 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 003 → B not run; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p5b_the_rule_path_IS_THE_WALK_not_a_bag_of_real_edges`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 014 (helper:_assert_the_path_IS_THE_WALK:AssertionError), 016 (helper:_assert_the_path_IS_THE_WALK:AssertionError), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 24 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 014 → none (B whole: 5 covering E\* tests); 016 → none (B whole: 5 covering E\* tests); 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 014, 016, 019).
#### `RoutePropertyTest.test_p6_only_ROUTING_NEVER_edge_types_appear_in_a_rule_path`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p7_a_QUARANTINED_node_is_never_an_owner_or_on_the_path`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_p8_and_p9_resolution_TERMINATES_with_exactly_one_outcome`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 26 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`). The §3 table alone would read: KEEP (sole σ 019).
#### `RoutePropertyTest.test_the_depth_is_BELOW_the_ratified_floor_TRIPWIRE`
- **C(T)** (traced, G2a-owned): — · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** none · green although σ's function is in C(T): none.
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`) It is also a gap pin (inventory §7c-1): the in-code record that the depth run (24/property) is below the ratified 2,000 (`test_route_properties.py:46-52`); deleting it would erase a recorded debt (§8.6's disclosure-pin reading).. The §3 table alone would read: nothing caught by G2a σ.
#### `RoutePropertyTest.test_the_generator_actually_produces_QUARANTINED_nodes`
- **C(T)** (traced, G2a-owned): — · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** none · green although σ's function is in C(T): none.
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`) It is also the can-it-fail control of p7 (the generator reaches the quarantined case), PR-17.. The §3 table alone would read: nothing caught by G2a σ.
#### `RoutePropertyTest.test_the_generator_produces_BOTH_outcomes`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 017 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 25 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 017 → none (B whole: 5 covering E\* tests); 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`) It is also the can-it-fail control of p11/p12 (the generator reaches the exception branch), PR-17.. The §3 table alone would read: KEEP (sole σ 017, 019).
#### `RoutePropertyTest.test_the_generator_produces_RESOLVED_cases_that_ALSO_name_an_UNKNOWN`
- **C(T)** (traced, G2a-owned): 10 G2a defs (route/resolve.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 002 (helper:_run:ValueError), 003 (assert), 009 (assert), 011 (assert), 019 (helper:_run:RuntimeError) · green although σ's function is in C(T): 23 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 003 → B not run; 009 → none (B whole: 5 covering E\* tests); 011 → none (B whole: 5 covering E\* tests); 019 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — F, module-wide: AC-11's property suite is the only witness of that floor (confirmed by reading `test_route_properties.py:1-26`) It is also the can-it-fail control of p10 (the generator reaches the mixed case), PR-17.. The §3 table alone would read: KEEP (sole σ 009, 011, 019).

### test_workorder

#### `WorkOrderTest.test_BOTH_POLL_PATHS_NAME_THE_SAME_ACTOR_and_the_ABSENT_TRACKER`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (helper:_linked:ValueError), 112 (body:IndexError), 120 (body:ValueError), 128 (assert), 137 (assert) · green although σ's function is in C(T): 118 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 128 → none (B whole: 1 covering E\* tests); 137 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 128, 137 (no named E* red on it).
#### `WorkOrderTest.test_CLOSED_releases_the_lease_and_the_next_draft_is_a_NEW_correlation`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 102 (body:TypeError), 107 (body:ValueError), 112 (assert), 113 (assert), 114 (body:CheckViolation), 120 (body:ValueError), 161 (assert), 172 (body:ValueError), 176 (assert), 177 (assert) · green although σ's function is in C(T): 105 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 102 → none (B whole: 5 covering E\* tests); 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 113 → 1 named E\* red in `test_console_dispatch`; 114 → 1 named E\* red in `test_console_dispatch`; 120 → 2 named E\* red in `test_living_loop`; 161 → none (no named E\* test runs the function); 172 → 1 named E\* red in `test_console_dispatch`; 176 → none (B whole: 5 covering E\* tests); 177 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 102, 161, 176, 177 (no named E* red on it).
#### `WorkOrderTest.test_DIVERGENCE_seals_a_conflict_and_syncs_NOTHING`
- **C(T)** (traced, G2a-owned): 36 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (helper:_linked:ValueError), 112 (body:IndexError), 120 (body:ValueError), 128 (assert), 137 (assert), 165 (body:ValueError), 167 (assert) · green although σ's function is in C(T): 114 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 128 → none (B whole: 1 covering E\* tests); 137 → none (no named E\* test runs the function); 165 → none (B whole: 1 covering E\* tests); 167 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 128, 137, 165 (no named E* red on it).
#### `WorkOrderTest.test_ELEVEN_WITHHELD_cards_never_STARVE_a_younger_PLAIN_one`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 68 functions of other groups (G1, G2-4542, G3a, G3b, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 058 (body:ActionRefused), 059 (body:ActionRefused), 107 (assert), 120 (assert) · green although σ's function is in C(T): 105 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`; 059 → B not run; 107 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP (§5)** — ruling 75's withholding of elevated cards from the wire (asserts none drafted) — privacy boundary. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_ENTERED_BY_and_THEIR_REF_are_governed_AT_REST`
- **C(T)** (traced, G2a-owned): 21 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError) · green although σ's function is in C(T): 69 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP (§5)** — ADDED: prose with a phone number refused at rest (person-data). The §3 table alone would read: FOLD/DELETE (every σ that reddened it also reddened a named E*).
#### `WorkOrderTest.test_EVERY_DIVERGENT_STATUS_is_IN_the_translated_vocabulary`
- **C(T)** (traced, G2a-owned): — · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 165 (assert), 167 (assert) · green although σ's function is in C(T): none.
- **Named E\* on each σ that reddened T:** 165 → none (B whole: 1 covering E\* tests); 167 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 165 (no named E* red on it).
#### `WorkOrderTest.test_EVERY_PRE_CROSSING_STATE_CAN_BE_ABANDONED`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 116 (body:UniqueViolation), 144 (body:ValueError), 145 (body:CheckViolation) · green although σ's function is in C(T): 104 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 116 → none (B whole: 5 covering E\* tests); 144 → none (no named E\* test runs the function); 145 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 116, 144, 145 (no named E* red on it).
#### `WorkOrderTest.test_NO_BRANCH_of_a_poll_touches_the_CARD`
- **C(T)** (traced, G2a-owned): 40 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (helper:_linked:ValueError), 112 (assert), 120 (body:ValueError), 123 (assert), 126 (assert), 129 (assert), 152 (body:ValueError), 161 (assert), 165 (body:ValueError), 166 (body:ValueError), 172 (body:ValueError) · green although σ's function is in C(T): 123 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 123 → none (B whole: 1 covering E\* tests); 126 → B not run; 129 → none (B whole: 1 covering E\* tests); 152 → B not run; 161 → none (no named E\* test runs the function); 165 → none (B whole: 1 covering E\* tests); 166 → B not run; 172 → 1 named E\* red in `test_console_dispatch`.
- **Disposition:** **KEEP** — the only witness of σ 123, 129, 161, 165 (no named E* red on it).
#### `WorkOrderTest.test_ONE_ELEVATED_report_among_SEVERAL_withholds_the_card`
- **C(T)** (traced, G2a-owned): 34 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 8 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 058 (assert) · green although σ's function is in C(T): 103 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP (§5)** — privacy boundary: one elevated report withholds the card from the wire. The §3 table alone would read: FOLD/DELETE (every σ that reddened it also reddened a named E*).
#### `WorkOrderTest.test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row`
- **C(T)** (traced, G2a-owned): 34 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (helper:race:ValueError), 112 (assert), 116 (helper:race:UniqueViolation), 118 (assert) · green although σ's function is in C(T): 100 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 116 → none (B whole: 5 covering E\* tests); 118 → 1 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP (§5)** — F: the only witness of AC-10's founder leg (confirmed: docstring names it, the floor number is run). The §3 table alone would read: KEEP (sole σ 116).
#### `WorkOrderTest.test_OUR_OWN_DONE_close_BEFORE_the_ack_is_WALKED_by_the_ack`
- **C(T)** (traced, G2a-owned): 36 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 14 functions of other groups (G2-4542, G4b, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 049 (helper:_acknowledged:KeyError), 058 (assert), 107 (helper:_linked:ValueError), 112 (assert), 120 (body:ValueError), 122 (body:ActionRefused) · green although σ's function is in C(T): 108 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 049 → 1 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 122 → none (B whole: 2 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 122 (no named E* red on it).
#### `WorkOrderTest.test_OUR_OWN_close_BEFORE_the_ack_walks_NOTHING_the_F008_guard`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 14 functions of other groups (G2-4542, G4b, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 049 (helper:_acknowledged:KeyError), 054 (assert), 058 (assert), 107 (helper:_linked:ValueError), 120 (body:ValueError), 172 (body:ValueError) · green although σ's function is in C(T): 106 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 049 → 1 named E\* red in `test_living_loop`; 054 → 1 named E\* red in `test_console_holds`; 058 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 172 → 1 named E\* red in `test_console_dispatch`.
- **Disposition:** **FOLD-or-DELETE on G2a's σ; waits on G4b** — every σ that reddens it also reddens a named E\* (002, 049, 054, 058, 107, 120 → `test_living_loop`/`test_console_holds`; 172 → `test_console_dispatch::…CLOSE_route…`), and none reaches its subject: that `assign/store.py::acknowledge` (G4b) does not walk a card whose close was OUR released one (`test_workorder.py:2071-2102`). G4b's σ of `acknowledge` decide it.
#### `WorkOrderTest.test_THEIR_close_BEFORE_the_ack_is_WALKED_by_the_ack`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 14 functions of other groups (G2-4542, G4b, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 049 (helper:_acknowledged:KeyError), 054 (assert), 056 (assert), 058 (assert), 107 (helper:_linked:ValueError), 112 (assert), 120 (body:ValueError), 122 (body:ActionRefused), 134 (assert) · green although σ's function is in C(T): 114 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 049 → 1 named E\* red in `test_living_loop`; 054 → 1 named E\* red in `test_console_holds`; 056 → B not run; 058 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 122 → none (B whole: 2 covering E\* tests); 134 → 1 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP** — the only witness of σ 122 (no named E* red on it).
#### `WorkOrderTest.test_TWO_CONCURRENT_POLLS_SEAL_ONE_CHANGE`
- **C(T)** (traced, G2a-owned): 36 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (helper:_linked:ValueError), 112 (assert), 113 (assert), 114 (assert), 120 (assert), 130 (assert) · green although σ's function is in C(T): 115 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 113 → 1 named E\* red in `test_console_dispatch`; 114 → 1 named E\* red in `test_console_dispatch`; 120 → 2 named E\* red in `test_living_loop`; 130 → none (B whole: 1 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 130 (no named E* red on it).
#### `WorkOrderTest.test_a_CLOSED_work_order_cannot_be_RESURRECTED_by_a_poll`
- **C(T)** (traced, G2a-owned): 36 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 102 (body:TypeError), 107 (helper:_linked:ValueError), 120 (body:ValueError), 126 (assert), 172 (body:ValueError), 176 (assert), 177 (assert) · green although σ's function is in C(T): 120 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 102 → none (B whole: 5 covering E\* tests); 107 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 126 → B not run; 172 → 1 named E\* red in `test_console_dispatch`; 176 → none (B whole: 5 covering E\* tests); 177 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 102, 176, 177 (no named E* red on it).
#### `WorkOrderTest.test_a_CONTROL_CHARACTER_cannot_enter_the_REGISTRY_or_the_GRAPH`
- **C(T)** (traced, G2a-owned): — · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** none · green although σ's function is in C(T): none.
- **Disposition:** **nothing caught by G2a's σ** — verdict waits on G6 (SQL: the module builds PostgreSQL) (C(T) runs their code); if none of their σ reddens it, ruling 110's DELETE ("nothing caught") applies.
#### `WorkOrderTest.test_a_FAILING_card_is_named_by_ID_and_TYPE_never_its_MESSAGE`
- **C(T)** (traced, G2a-owned): 34 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 8 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 058 (assert) · green although σ's function is in C(T): 103 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP (§5)** — ADDED: non-disclosure — an exception's sentence (a phone number) never rides the beat's record. The §3 table alone would read: FOLD/DELETE (every σ that reddened it also reddened a named E*).
#### `WorkOrderTest.test_a_FOREIGN_CONTRACT_VERSION_is_REFUSED_by_BOTH_ports`
- **C(T)** (traced, G2a-owned): 9 G2a defs (workorder/contract.py, workorder/store.py, workorder/stub.py) · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 111 (assert), 161 (body:AttributeError), 162 (assert) · green although σ's function is in C(T): 094, 095, 096, 097, 098, 099, 100, 101, 110, 155, 156, 163.
- **Named E\* on each σ that reddened T:** 111 → none (B whole: 5 covering E\* tests); 161 → none (no named E\* test runs the function); 162 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 111, 161, 162 (no named E* red on it).
#### `WorkOrderTest.test_a_FOREIGN_STRING_never_reaches_the_SEALED_RECORD`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (helper:_linked:ValueError), 120 (assert), 124 (assert) · green although σ's function is in C(T): 116 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 124 → B not run.
- **Disposition:** **KEEP (§5)** — person-data: a foreign system's prose (a sentence with a phone number) never sealed into the append-only store. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_a_FOREIGN_closed_FINISHES_the_resolve_track_from_in_progress`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 14 functions of other groups (G2-4542, G4b, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 049 (helper:_acknowledged:KeyError), 054 (assert), 058 (assert), 102 (body:TypeError), 107 (helper:_linked:ValueError), 112 (assert), 120 (body:ValueError), 132 (assert), 133 (assert), 134 (assert), 136 (assert), 166 (body:ValueError), 176 (assert), 177 (assert) · green although σ's function is in C(T): 109 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 049 → 1 named E\* red in `test_living_loop`; 054 → 1 named E\* red in `test_console_holds`; 058 → 4 named E\* red in `test_living_loop`; 102 → none (B whole: 5 covering E\* tests); 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 132 → none (B whole: 1 covering E\* tests); 133 → 1 named E\* red in `test_living_loop`; 134 → 1 named E\* red in `test_living_loop`; 136 → B not run; 166 → B not run; 176 → none (B whole: 5 covering E\* tests); 177 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 102, 132, 176, 177 (no named E* red on it).
#### `WorkOrderTest.test_a_FOREIGN_closed_at_acknowledged_WALKS_THROUGH_in_progress`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 14 functions of other groups (G2-4542, G4b, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 049 (helper:_acknowledged:KeyError), 054 (assert), 058 (assert), 107 (helper:_linked:ValueError), 112 (assert), 120 (body:ValueError), 121 (body:ActionRefused), 133 (assert), 134 (assert) · green although σ's function is in C(T): 114 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 049 → 1 named E\* red in `test_living_loop`; 054 → 1 named E\* red in `test_console_holds`; 058 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 121 → 1 named E\* red in `test_console_dispatch`; 133 → 1 named E\* red in `test_living_loop`; 134 → 1 named E\* red in `test_living_loop`.
- **Disposition:** **FOLD into E** — E = `test_console_dispatch::Dispatch.test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings` (σ 121) and `test_living_loop::…LOOP_ENDS_AT_RESOLVED…` (σ 112, 120, 133, 134). The assertion that moves: THEIR `closed`, recorded for an acknowledged card, walks it through `in_progress` to `work_done` (`test_workorder.py:1972-2000`) — E drives OUR close and the beat's own journey. Final only if G4b's σ of `acknowledge` (in C(T)) add no sole witness.
#### `WorkOrderTest.test_a_FOREIGN_closed_over_an_UNACKNOWLEDGED_card_closes_the_PROJECTION_only`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 058 (assert), 102 (body:TypeError), 107 (helper:_linked:ValueError), 112 (assert), 120 (body:ValueError), 122 (body:ActionRefused), 134 (assert), 176 (assert), 177 (assert) · green although σ's function is in C(T): 114 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`; 102 → none (B whole: 5 covering E\* tests); 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 122 → none (B whole: 2 covering E\* tests); 134 → 1 named E\* red in `test_living_loop`; 176 → none (B whole: 5 covering E\* tests); 177 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 102, 122, 176, 177 (no named E* red on it).
#### `WorkOrderTest.test_a_FOREIGN_in_progress_STARTS_the_resolve_track_in_EITHER_ORDER`
- **C(T)** (traced, G2a-owned): 36 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 14 functions of other groups (G2-4542, G4b, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 049 (helper:_acknowledged:KeyError), 054 (assert), 058 (assert), 107 (helper:_linked:ValueError), 112 (assert), 120 (body:ValueError), 132 (assert) · green although σ's function is in C(T): 114 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 049 → 1 named E\* red in `test_living_loop`; 054 → 1 named E\* red in `test_console_holds`; 058 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 132 → none (B whole: 1 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 132 (no named E* red on it).
#### `WorkOrderTest.test_a_HUMAN_ASSERTION_and_a_WIRE_CONFIRMATION_differ_ON_THE_ROW`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 120 (assert), 141 (body:CheckViolation), 161 (body:ValueError) · green although σ's function is in C(T): 108 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 141 → none (no named E\* test runs the function); 161 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 141, 161 (no named E* red on it).
#### `WorkOrderTest.test_a_HUMAN_seat_named_like_the_POLL_cannot_walk_the_card_with_a_RELEASE`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 16 functions of other groups (G2-4542, G3a, G4b, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 049 (helper:_acknowledged:KeyError), 054 (assert), 058 (assert), 107 (helper:_linked:ValueError), 112 (body:IndexError), 120 (body:ValueError), 153 (assert), 172 (body:ValueError) · green although σ's function is in C(T): 104 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 049 → 1 named E\* red in `test_living_loop`; 054 → 1 named E\* red in `test_console_holds`; 058 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 153 → B not run; 172 → 1 named E\* red in `test_console_dispatch`.
- **Disposition:** **KEEP (§5)** — ADDED: a human handle spelled like a system actor cannot impersonate THEIR close (identity spoofing refusal) — on my reading, §4. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_a_POLL_ANSWERING_FOR_ANOTHER_ID_is_a_CONFLICT`
- **C(T)** (traced, G2a-owned): 36 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (helper:_linked:ValueError), 112 (body:IndexError), 120 (body:ValueError), 127 (assert), 137 (assert) · green although σ's function is in C(T): 116 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 127 → none (B whole: 1 covering E\* tests); 137 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 127, 137 (no named E* red on it).
#### `WorkOrderTest.test_a_POLL_REFUSES_an_UNTRANSLATED_STATUS_and_an_UNCROSSED_ROW`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (helper:_linked:ValueError), 112 (assert), 118 (assert), 123 (assert), 161 (assert) · green although σ's function is in C(T): 117 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 118 → 1 named E\* red in `test_living_loop`; 123 → none (B whole: 1 covering E\* tests); 161 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 123, 161 (no named E* red on it).
#### `WorkOrderTest.test_a_POLL_syncs_the_PROJECTION_not_an_UNACKNOWLEDGED_card`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (helper:_linked:ValueError), 112 (body:IndexError), 120 (body:ValueError), 122 (body:ActionRefused), 134 (assert), 136 (assert), 166 (body:ValueError) · green although σ's function is in C(T): 116 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 122 → none (B whole: 2 covering E\* tests); 134 → 1 named E\* red in `test_living_loop`; 136 → B not run; 166 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 122 (no named E* red on it).
#### `WorkOrderTest.test_a_PORTS_BAD_ANSWER_is_an_OUTCOME_not_a_CRASH`
- **C(T)** (traced, G2a-owned): 31 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 112 (body:IndexError), 117 (body:CheckViolation), 119 (assert) · green although σ's function is in C(T): 97 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 117 → none (B whole: 5 covering E\* tests); 119 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 117, 119 (no named E* red on it).
#### `WorkOrderTest.test_a_PORTS_their_ref_is_CHECKED_like_a_HUMANS`
- **C(T)** (traced, G2a-owned): 31 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 117 (body:CheckViolation) · green although σ's function is in C(T): 99 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 117 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP (§5)** — ADDED: a port's prose/phone their_ref never reaches the store or the record — person-data. The §3 table alone would read: KEEP (sole σ 117).
#### `WorkOrderTest.test_a_PUSH_FAILED_order_can_also_be_ABANDONED`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 102 (body:TypeError), 107 (body:ValueError), 120 (body:CheckViolation), 145 (body:CheckViolation), 146 (assert), 161 (body:ValueError) · green although σ's function is in C(T): 105 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 102 → none (B whole: 5 covering E\* tests); 107 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 145 → none (no named E\* test runs the function); 146 → none (no named E\* test runs the function); 161 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 102, 145, 146, 161 (no named E* red on it).
#### `WorkOrderTest.test_a_PUSH_FAILED_order_can_be_KEYED_IN_and_the_card_recovers`
- **C(T)** (traced, G2a-owned): 36 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 112 (body:IndexError), 116 (body:UniqueViolation), 139 (body:CheckViolation), 141 (body:CheckViolation), 142 (assert), 143 (assert), 161 (assert) · green although σ's function is in C(T): 102 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 116 → none (B whole: 5 covering E\* tests); 139 → none (no named E\* test runs the function); 141 → none (no named E\* test runs the function); 142 → none (no named E\* test runs the function); 143 → none (no named E\* test runs the function); 161 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 116, 139, 141, 142, 143, 161 (no named E* red on it).
#### `WorkOrderTest.test_a_RELEASE_NAMED_WITH_SPACES_cannot_be_RATIFIED`
- **C(T)** (traced, G2a-owned): — · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** none · green although σ's function is in C(T): none.
- **Disposition:** **nothing caught by G2a's σ** — verdict waits on G6 (SQL: the module builds PostgreSQL) (C(T) runs their code); if none of their σ reddens it, ruling 110's DELETE ("nothing caught") applies.
#### `WorkOrderTest.test_a_SECOND_draft_after_push_failed_is_still_refused`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 116 (body:UniqueViolation) · green although σ's function is in C(T): 103 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 116 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 116 (no named E* red on it).
#### `WorkOrderTest.test_a_STRANDED_pre_crossing_row_is_COUNTED_and_never_REDRAFTED`
- **C(T)** (traced, G2a-owned): 34 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 8 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 112 (assert), 118 (assert), 120 (assert) · green although σ's function is in C(T): 100 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 118 → 1 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`.
- **Disposition:** **FOLD-or-DELETE on G2a's σ; waits on G5** — every σ that reddens it (002, 107, 112, 118, 120) also reddens named E\* in `test_living_loop`; its subject is `worker.py::_draft_work_orders`' stranded count (G5). G5's report (INV-4520) lists σ 136/137 on that function and no σ of the count (its per-σ records were lost); the verdict waits on G5.
#### `WorkOrderTest.test_a_SYNCED_work_order_can_still_be_CLOSED`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 102 (body:TypeError), 107 (helper:_linked:ValueError), 120 (body:ValueError), 152 (body:ValueError), 172 (body:ValueError) · green although σ's function is in C(T): 124 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 102 → none (B whole: 5 covering E\* tests); 107 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 152 → B not run; 172 → 1 named E\* red in `test_console_dispatch`.
- **Disposition:** **KEEP** — the only witness of σ 102 (no named E* red on it).
#### `WorkOrderTest.test_a_WIRE_CONFIRMED_row_may_NOT_NAME_a_human`
- **C(T)** (traced, G2a-owned): 21 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError) · green although σ's function is in C(T): 69 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`.
- **Disposition:** **UNDECIDED (only universal σ; its subject is SQL)** — the only σ that redden T (002) make every routing or every packet fail, inside T's arrangement helper; each also reddens named E* in `test_living_loop`. T's own assertion is a database law (`work_orders_manual_entry_…` twin CHECK, `test_workorder.py:691-709`), whose σ are G6's: **G6's ledger decides** (a G6 σ that reddens T with no E* red makes it KEEP).
#### `WorkOrderTest.test_a_WIRE_LINKED_row_cannot_be_RELABELLED_as_HUMAN_KEYED`
- **C(T)** (traced, G2a-owned): 34 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError) · green although σ's function is in C(T): 103 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP (§5)** — ADDED: an at-rest refusal of rewriting a recorded attribution (tamper). The §3 table alone would read: FOLD/DELETE (every σ that reddened it also reddened a named E*).
#### `WorkOrderTest.test_an_ABANDONED_release_BEFORE_the_ack_walks_NOTHING`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 14 functions of other groups (G2-4542, G4b, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 049 (helper:_acknowledged:KeyError), 054 (assert), 058 (assert), 107 (body:ValueError), 145 (body:CheckViolation), 161 (body:ValueError) · green although σ's function is in C(T): 103 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 049 → 1 named E\* red in `test_living_loop`; 054 → 1 named E\* red in `test_console_holds`; 058 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 145 → none (no named E\* test runs the function); 161 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 145, 161 (no named E* red on it).
#### `WorkOrderTest.test_an_ELEVATED_card_composes_the_MINIMAL_form`
- **C(T)** (traced, G2a-owned): 25 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 041 (assert), 058 (assert), 103 (assert) · green although σ's function is in C(T): 82 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 041 → 2 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`; 103 → B not run.
- **Disposition:** **KEEP (§5)** — ADDED: §5.3 W6-2/W7-2 minimal form of an elevated packet (metadata withheld) — privacy boundary. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_an_ELEVATED_packet_says_WHETHER_not_HOW_MANY`
- **C(T)** (traced, G2a-owned): 25 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 058 (assert), 103 (assert), 104 (assert), 106 (assert), 109 (assert) · green although σ's function is in C(T): 80 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`; 103 → B not run; 104 → B not run; 106 → B not run; 109 → B not run.
- **Disposition:** **KEEP (§5)** — ADDED: the elevated count clamp — privacy boundary. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_an_ORPHANED_DRAFT_can_be_ABANDONED_and_the_card_recovers`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 102 (body:TypeError), 107 (body:ValueError), 112 (assert), 116 (body:UniqueViolation), 120 (body:CheckViolation), 145 (body:CheckViolation), 146 (assert), 147 (assert) · green although σ's function is in C(T): 100 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 102 → none (B whole: 5 covering E\* tests); 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 116 → none (B whole: 5 covering E\* tests); 120 → 2 named E\* red in `test_living_loop`; 145 → none (no named E\* test runs the function); 146 → none (no named E\* test runs the function); 147 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 102, 116, 145, 146, 147 (no named E* red on it).
#### `WorkOrderTest.test_an_OWN_close_with_a_DONE_cause_walks_resolve_work_done_and_a_RELEASE_walks_nothing`
- **C(T)** (traced, G2a-owned): 36 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 14 functions of other groups (G2-4542, G4b, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 049 (helper:_acknowledged:KeyError), 056 (assert), 058 (assert), 107 (helper:_linked:ValueError), 112 (assert), 120 (body:ValueError), 121 (body:ActionRefused), 148 (assert), 149 (assert), 150 (assert), 172 (body:ValueError) · green although σ's function is in C(T): 103 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 049 → 1 named E\* red in `test_living_loop`; 056 → B not run; 058 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 121 → 1 named E\* red in `test_console_dispatch`; 148 → none (B whole: 1 covering E\* tests); 149 → B not run; 150 → B not run; 172 → 1 named E\* red in `test_console_dispatch`.
- **Disposition:** **KEEP** — the only witness of σ 148 (no named E* red on it).
#### `WorkOrderTest.test_an_UNCHANGED_ANSWER_seals_NOTHING`
- **C(T)** (traced, G2a-owned): 36 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (helper:_linked:ValueError), 112 (assert), 120 (body:ValueError), 129 (assert), 135 (assert), 136 (assert), 166 (body:ValueError) · green although σ's function is in C(T): 114 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 129 → none (B whole: 1 covering E\* tests); 135 → B not run; 136 → B not run; 166 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 129 (no named E* red on it).
#### `WorkOrderTest.test_an_UNKNOWN_ENTITY_carrying_PROSE_never_reaches_the_wire`
- **C(T)** (traced, G2a-owned): 26 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 058 (assert), 105 (assert), 106 (assert), 107 (body:ValueError), 109 (assert) · green although σ's function is in C(T): 82 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`; 105 → B not run; 106 → B not run; 107 → 2 named E\* red in `test_living_loop`; 109 → B not run.
- **Disposition:** **KEEP (§5)** — privacy boundary: reporter prose in an unknown entity never crosses the wire. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_the_ABANDONMENT_CHECKS_refuse_a_contradictory_row`
- **C(T)** (traced, G2a-owned): 21 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError) · green although σ's function is in C(T): 69 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`.
- **Disposition:** **UNDECIDED (only universal σ; its subject is SQL)** — the only σ that redden T (002) make every routing or every packet fail, inside T's arrangement helper; each also reddens named E* in `test_living_loop`. T's own assertion is a database law (0042's two CHECKs, `test_workorder.py:1060-1091`), whose σ are G6's: **G6's ledger decides** (a G6 σ that reddens T with no E* red makes it KEEP).
#### `WorkOrderTest.test_the_BEAT_WITHHOLDS_an_ELEVATED_card_a_human_placed`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 10 functions of other groups (G2-4542, G3a, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 058 (assert), 059 (assert), 107 (assert) · green although σ's function is in C(T): 106 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`; 059 → B not run; 107 → 2 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP (§5)** — privacy boundary: ruling 75. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_the_FIVE_POLL_LAWS_NOTHING_HELD`
- **C(T)** (traced, G2a-owned): 40 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 102 (body:TypeError), 107 (helper:_linked:ValueError), 112 (body:IndexError), 120 (body:ValueError), 122 (body:ActionRefused), 123 (assert), 125 (assert), 134 (assert), 136 (assert), 158 (assert), 161 (assert) · green although σ's function is in C(T): 117 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 102 → none (B whole: 5 covering E\* tests); 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 122 → none (B whole: 2 covering E\* tests); 123 → none (B whole: 1 covering E\* tests); 125 → B not run; 134 → 1 named E\* red in `test_living_loop`; 136 → B not run; 158 → none (no named E\* test runs the function); 161 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 102, 122, 123, 158, 161 (no named E* red on it).
#### `WorkOrderTest.test_the_ID_a_HUMAN_KEYED_IN_is_NOT_REWRITABLE`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 141 (body:CheckViolation), 161 (body:ValueError) · green although σ's function is in C(T): 107 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 141 → none (no named E\* test runs the function); 161 → none (no named E\* test runs the function).
- **Disposition:** **KEEP (§5)** — an immutable-at-rest refusal of a recorded attribution (the class the inventory carves in test_schema_immutability). The §3 table alone would read: KEEP (sole σ 141, 161).
#### `WorkOrderTest.test_the_KEY_alone_refuses_a_reused_correlation`
- **C(T)** (traced, G2a-owned): 34 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError) · green although σ's function is in C(T): 103 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`.
- **Disposition:** **UNDECIDED (only universal σ; its subject is SQL)** — the only σ that redden T (002, 107) make every routing or every packet fail, inside T's arrangement helper; each also reddens named E* in `test_living_loop`. T's own assertion is a database law (the idempotency key's UNIQUE, `test_workorder.py:1043-1058`), whose σ are G6's: **G6's ledger decides** (a G6 σ that reddens T with no E* red makes it KEEP).
#### `WorkOrderTest.test_the_LEASE_alone_refuses_a_second_live_order`
- **C(T)** (traced, G2a-owned): 34 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError) · green although σ's function is in C(T): 103 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`.
- **Disposition:** **UNDECIDED (only universal σ; its subject is SQL)** — the only σ that redden T (002, 107) make every routing or every packet fail, inside T's arrangement helper; each also reddens named E* in `test_living_loop`. T's own assertion is a database law (0040's partial unique lease index, `test_workorder.py:1025-1041`), whose σ are G6's: **G6's ledger decides** (a G6 σ that reddens T with no E* red makes it KEEP).
#### `WorkOrderTest.test_the_MANUAL_ENTRY_names_its_human_ON_THE_ROW_and_is_ONE_WAY`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 141 (body:CheckViolation), 161 (body:ValueError) · green although σ's function is in C(T): 107 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 141 → none (no named E\* test runs the function); 161 → none (no named E\* test runs the function).
- **Disposition:** **KEEP (§5)** — ADDED: an at-rest refusal of un-recording a recorded attribution (tamper). The §3 table alone would read: KEEP (sole σ 141, 161).
#### `WorkOrderTest.test_the_MANUAL_ENTRY_refuses_PROSE_in_either_reference`
- **C(T)** (traced, G2a-owned): 35 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 139 (body:CheckViolation), 140 (body:CheckViolation), 141 (body:CheckViolation), 161 (body:ValueError) · green although σ's function is in C(T): 105 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 139 → none (no named E\* test runs the function); 140 → none (no named E\* test runs the function); 141 → none (no named E\* test runs the function); 161 → none (no named E\* test runs the function).
- **Disposition:** **KEEP (§5)** — person-data belt: prose in a manual their_ref/actor_ref never sealed. The §3 table alone would read: KEEP (sole σ 139, 140, 141, 161).
#### `WorkOrderTest.test_the_MANUAL_packet_exists_only_for_a_wire_that_did_not_convey`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 041 (assert), 107 (body:ValueError), 159 (assert), 160 (assert), 161 (body:ValueError), 176 (assert), 177 (assert) · green although σ's function is in C(T): 102 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 041 → 2 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 159 → none (no named E\* test runs the function); 160 → none (no named E\* test runs the function); 161 → none (no named E\* test runs the function); 176 → none (B whole: 5 covering E\* tests); 177 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 159, 160, 161, 176, 177 (no named E* red on it).
#### `WorkOrderTest.test_the_OWN_STORE_runs_the_whole_lifecycle_and_SEALS_each_move`
- **C(T)** (traced, G2a-owned): 34 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 112 (assert), 118 (assert), 120 (assert), 176 (assert), 177 (assert) · green although σ's function is in C(T): 98 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 118 → 1 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 176 → none (B whole: 5 covering E\* tests); 177 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 176, 177 (no named E* red on it).
#### `WorkOrderTest.test_the_OWN_STORE_speaks_the_TRANSLATED_vocabulary`
- **C(T)** (traced, G2a-owned): 37 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (helper:_linked:ValueError), 120 (body:ValueError), 157 (assert) · green although σ's function is in C(T): 120 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 120 → 2 named E\* red in `test_living_loop`; 157 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 157 (no named E* red on it).
#### `WorkOrderTest.test_the_POLL_VOCABULARIES_are_PINNED`
- **C(T)** (traced, G2a-owned): — · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 165 (assert), 166 (assert), 168 (assert) · green although σ's function is in C(T): none.
- **Named E\* on each σ that reddened T:** 165 → none (B whole: 1 covering E\* tests); 166 → B not run; 168 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 165, 168 (no named E* red on it).
#### `WorkOrderTest.test_the_PRE_FILTER_not_the_LEASE_keeps_a_LIVE_order_out`
- **C(T)** (traced, G2a-owned): 34 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 8 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 102 (assert), 107 (body:ValueError) · green although σ's function is in C(T): 102 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 102 → none (B whole: 5 covering E\* tests); 107 → 2 named E\* red in `test_living_loop`.
- **Disposition:** **KEEP** — the only witness of σ 102 (no named E* red on it).
#### `WorkOrderTest.test_the_RECEIVED_AT_CLOCK_LAW_is_witnessed`
- **C(T)** (traced, G2a-owned): 21 G2a defs (route/apply.py, route/resolve.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError) · green although σ's function is in C(T): 69 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`.
- **Disposition:** **UNDECIDED (only universal σ; its subject is SQL)** — the only σ that redden T (002) make every routing or every packet fail, inside T's arrangement helper; each also reddens named E* in `test_living_loop`. T's own assertion is a database law (0045's `received_at` range CHECK on `spine.reports`, `test_workorder.py:757-796`), whose σ are G6's: **G6's ledger decides** (a G6 σ that reddens T with no E* red makes it KEEP).
#### `WorkOrderTest.test_the_SHIELD_is_DERIVED_from_the_dataclass_not_ENUMERATED`
- **C(T)** (traced, G2a-owned): `workorder/contract.py::RedactedPacketView.__post_init__`, `workorder/contract.py::_every_string`, `workorder/contract.py::_is_stamp`, `workorder/contract.py::is_name_shaped` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 095 (assert), 096 (assert), 124 (assert) · green although σ's function is in C(T): 092, 093, 094, 097, 098, 099, 100, 101.
- **Named E\* on each σ that reddened T:** 095 → B not run; 096 → B not run; 124 → B not run.
- **Disposition:** **KEEP (§5)** — the reporter shield (privacy boundary). The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_the_SHIELD_walks_EVERY_CONTAINER_not_just_tuples`
- **C(T)** (traced, G2a-owned): `workorder/contract.py::RedactedPacketView.__post_init__`, `workorder/contract.py::_every_string`, `workorder/contract.py::_is_stamp`, `workorder/contract.py::is_name_shaped` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 095 (assert), 096 (assert), 099 (assert) · green although σ's function is in C(T): 092, 093, 094, 097, 098, 100, 101.
- **Named E\* on each σ that reddened T:** 095 → B not run; 096 → B not run; 099 → B not run.
- **Disposition:** **KEEP (§5)** — the reporter shield. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_the_SHIELD_walks_a_MAPPING_and_ANY_iterable`
- **C(T)** (traced, G2a-owned): `workorder/contract.py::RedactedPacketView.__post_init__`, `workorder/contract.py::_every_string`, `workorder/contract.py::_is_stamp`, `workorder/contract.py::is_name_shaped` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 095 (assert), 096 (assert), 097 (assert), 098 (assert), 099 (assert) · green although σ's function is in C(T): 092, 093, 094, 100, 101.
- **Named E\* on each σ that reddened T:** 095 → B not run; 096 → B not run; 097 → B not run; 098 → B not run; 099 → B not run.
- **Disposition:** **KEEP (§5)** — the reporter shield. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_the_STAMP_LAW_refuses_a_LOWERCASE_z`
- **C(T)** (traced, G2a-owned): `workorder/contract.py::RedactedPacketView.__post_init__`, `workorder/contract.py::_every_string`, `workorder/contract.py::_is_stamp`, `workorder/contract.py::is_name_shaped` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 093 (assert), 094 (assert) · green although σ's function is in C(T): 092, 095, 096, 097, 098, 099, 100, 101.
- **Named E\* on each σ that reddened T:** 093 → none (B whole: 4 covering E\* tests); 094 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 093 (no named E* red on it).
#### `WorkOrderTest.test_the_STAMP_LAW_refuses_what_a_NAME_LAW_would_admit`
- **C(T)** (traced, G2a-owned): `workorder/contract.py::RedactedPacketView.__post_init__`, `workorder/contract.py::_every_string`, `workorder/contract.py::_is_stamp`, `workorder/contract.py::is_name_shaped` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 092 (assert), 094 (assert) · green although σ's function is in C(T): 093, 095, 096, 097, 098, 099, 100, 101.
- **Named E\* on each σ that reddened T:** 092 → none (B whole: 4 covering E\* tests); 094 → B not run.
- **Disposition:** **KEEP** — the only witness of σ 092 (no named E* red on it).
#### `WorkOrderTest.test_the_STUB_can_never_return_Created_and_the_OUTAGE_is_SEALED`
- **C(T)** (traced, G2a-owned): 34 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py, workorder/stub.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 107 (body:ValueError), 112 (assert), 118 (assert), 119 (assert), 161 (assert), 163 (assert) · green although σ's function is in C(T): 99 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 112 → 2 named E\* red in `test_living_loop`; 118 → 1 named E\* red in `test_living_loop`; 119 → none (B whole: 5 covering E\* tests); 161 → none (no named E\* test runs the function); 163 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 119, 161, 163 (no named E* red on it).
#### `WorkOrderTest.test_the_TIMESTAMP_survives_any_DateStyle`
- **C(T)** (traced, G2a-owned): 26 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 058 (assert), 107 (body:ValueError) · green although σ's function is in C(T): 85 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 058 → 4 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`.
- **Disposition:** **FOLD into E** — E = the named E\* of `test_living_loop` red on σ 107 (2) and σ 058 (4). The assertion that moves: the packet's `received_at` is the Z-form stamp under EACH of the four DateStyles (`test_workorder.py:1166-1200`) — E runs under the default only. σ 107 is the very defect T names and is universal because the default DateStyle's rendering fails the stamp law too.
#### `WorkOrderTest.test_the_TWO_HALVES_OF_THE_LAW_ADMIT_THE_SAME_CHARACTERS`
- **C(T)** (traced, G2a-owned): `workorder/contract.py::is_name_shaped` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 100 (assert) · green although σ's function is in C(T): 101.
- **Named E\* on each σ that reddened T:** 100 → none (B whole: 54 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 100 (no named E* red on it).
#### `WorkOrderTest.test_the_TWO_HALVES_OF_THE_LAW_AGREE_ON_ITS_LENGTH_BOUND`
- **C(T)** (traced, G2a-owned): `workorder/contract.py::is_name_shaped` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 101 (assert) · green although σ's function is in C(T): 100.
- **Named E\* on each σ that reddened T:** 101 → none (B whole: 54 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 101 (no named E* red on it).
#### `WorkOrderTest.test_the_TYPE_ITSELF_refuses_a_prose_location`
- **C(T)** (traced, G2a-owned): `workorder/contract.py::RedactedPacketView.__post_init__`, `workorder/contract.py::_every_string`, `workorder/contract.py::is_name_shaped` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 095 (assert) · green although σ's function is in C(T): 094, 096, 097, 098, 099, 100, 101.
- **Named E\* on each σ that reddened T:** 095 → B not run.
- **Disposition:** **KEEP (§5)** — the reporter shield at construction. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_the_TYPE_refuses_PROSE_IN_ANY_naming_field`
- **C(T)** (traced, G2a-owned): `workorder/contract.py::RedactedPacketView.__post_init__`, `workorder/contract.py::_every_string`, `workorder/contract.py::_is_stamp`, `workorder/contract.py::is_name_shaped` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 094 (assert), 095 (assert), 096 (assert) · green although σ's function is in C(T): 092, 093, 097, 098, 099, 100, 101.
- **Named E\* on each σ that reddened T:** 094 → B not run; 095 → B not run; 096 → B not run.
- **Disposition:** **KEEP (§5)** — the reporter shield at construction. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_the_conflict_matrix_says_THEIRS_for_WO_fields_and_CARD_for_ours`
- **C(T)** (traced, G2a-owned): — · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 169 (assert) · green although σ's function is in C(T): none.
- **Named E\* on each σ that reddened T:** 169 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 169 (no named E* red on it).
#### `WorkOrderTest.test_the_idempotency_key_is_content_free`
- **C(T)** (traced, G2a-owned): `workorder/contract.py::RedactedPacketView.__post_init__`, `workorder/contract.py::_every_string`, `workorder/contract.py::_is_stamp`, `workorder/contract.py::idempotency_key`, `workorder/contract.py::is_name_shaped`, `workorder/store.py::packet_sha256` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 177 (assert) · green although σ's function is in C(T): 14 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 177 → none (B whole: 5 covering E\* tests).
- **Disposition:** **KEEP** — the only witness of σ 177 (no named E* red on it).
#### `WorkOrderTest.test_the_packet_TYPE_has_no_field_a_secret_could_live_in`
- **C(T)** (traced, G2a-owned): — · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** none · green although σ's function is in C(T): none.
- **Disposition:** **KEEP (§5)** — ADDED: the shield as a type (no reporter/content field). The §3 table alone would read: nothing caught by G2a σ.
#### `WorkOrderTest.test_the_packet_bytes_carry_NEITHER_reporter_NOR_content`
- **C(T)** (traced, G2a-owned): 26 G2a defs (route/apply.py, route/resolve.py, workorder/contract.py, workorder/store.py) · 7 functions of other groups (G2-4542, G5) · E\*: not E*.
- **T on σ — red:** 002 (helper:_routed_card:ValueError), 041 (assert), 107 (body:ValueError), 108 (assert) · green although σ's function is in C(T): 84 σ (listed in `ledger.json`).
- **Named E\* on each σ that reddened T:** 002 → 4 named E\* red in `test_living_loop`; 041 → 2 named E\* red in `test_living_loop`; 107 → 2 named E\* red in `test_living_loop`; 108 → B not run.
- **Disposition:** **KEEP (§5)** — the reporter shield's byte witness. The §3 table alone would read: not determined (B was not run: carved tests do not trigger it).
#### `WorkOrderTest.test_the_stub_has_NOTHING_to_poll`
- **C(T)** (traced, G2a-owned): `workorder/stub.py::StubbedVendor.__init__`, `workorder/stub.py::StubbedVendor.poll` · 0 functions of other groups (none) · E\*: not E*.
- **T on σ — red:** 164 (assert) · green although σ's function is in C(T): none.
- **Named E\* on each σ that reddened T:** 164 → none (no named E\* test runs the function).
- **Disposition:** **KEEP** — the only witness of σ 164 (no named E* red on it).

### 2.5 G2a's σ facts for the tests of 4542's modules (for 4542's ledger; no verdict of mine is final here)
Each of these tests runs a G2a def in its own trace, and the G2a σ of that def were run on it. `test_criteria_seal::SealAssessment.test_EVERY_MISSING_NOT_NULL_REFUSES_RATHER_THAN_GUESSING` is **KEEP whatever 4542's σ show**: σ 101 (the name belt's length bound widened to 128) reddens it at its assertion. Phase B then ran over all 11 modules holding the E\* tests that run `is_name_shaped`, with none red. A KEEP needs only one sole σ.

| test (4542's modules) | G2a defs in C(T) | G2a σ red on it | G2a σ green although in C(T) | reading on G2a's σ |
|---|---|---|---|---|
| `test_assignment.AssignmentSchema.test_the_ACK_ADVANCES_THE_CARDS_RESOLVE_AXIS_clocked_and_sealed` | `_action`, `_added_slots`, `_guard_and_effect`, `_real_state`, `_seal_word`, `_write`, `commit_action` | 049 | 26 σ | FOLD-or-DELETE on G2a's σ; waits on 4542 and G4b |
| `test_criteria_expand.Expansion.test_AN_UNNAMED_ADJACENCY_AT_THE_MARGIN_IS_FOLLOWED_AND_SAYS_SO` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_expand.Expansion.test_THE_BOUND_THE_TRAVERSAL_RAN_WITH_IS_THE_BOUND_SEALED` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_AN_ASSESSMENT_WITHOUT_A_TENANT_IS_REFUSED` | `is_name_shaped` | none | 100, 101 | carved at first sight (4542 confirms); no G2a σ reddens it |
| `test_criteria_seal.SealAssessment.test_AN_EMPTY_THRESHOLD_IS_REFUSED_LIKE_A_MISSING_ONE` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_A_BARE_BOOLEAN_IS_NOT_A_THRESHOLD` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_A_CALLER_DICT_CANNOT_SHADOW_WHAT_THE_STEP_RECORDED` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_A_DECLARED_ABSENCE_MUST_ACTUALLY_DECLARE_SOMETHING` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_A_NAIVE_AS_OF_IS_REFUSED_NOT_LOCALIZED` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_A_ONE_IDENTITY_SWAP_UNDER_CONSTANT_COUNT_BREAKS_THE_DIGEST` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_A_RECIPIENT_WITH_NO_AS_OF_IS_REFUSED_NOT_SUBSTITUTED` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_A_STEP_AND_THE_CALLER_CANNOT_BOTH_SUPPLY_A_THRESHOLD` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_A_THRESHOLD_CANNOT_NEST_WITHOUT_BOUND` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_A_THRESHOLD_SHAPE_THE_ROW_CANNOT_HOLD_IS_A_NAMED_REFUSAL` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_A_THRESHOLD_THE_LAW_NAMES_AND_NOBODY_SUPPLIES_IS_REFUSED` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_EVERY_MISSING_NOT_NULL_REFUSES_RATHER_THAN_GUESSING` | `is_name_shaped` | 101 | 100 | KEEP |
| `test_criteria_seal.SealAssessment.test_EVERY_WAY_THE_ANSWER_IS_SHORT_RIDES_IN_THE_SEAL` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_NO_KEY_ESCAPES_THE_CONTENT_LAW` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_RECIPIENT_COUNT_COUNTS_PEOPLE_NOT_REASONS` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_CONTENT_LAW_HOLDS_ON_BOTH_CHANNELS` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_DIGEST_COMMITS_TO_HOW_THE_PERSON_WAS_REACHED` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_DIGEST_COMMITS_TO_THE_MEMBERSHIP_EVIDENCE` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_DIGEST_IS_THE_SAME_IN_EVERY_SESSION_TIMEZONE` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_DOUBT_CEILING_DISTINGUISHES_EVERY_RELATION_FROM_A_LIST` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_ENGINES_OWN_VALUES_PASS_THE_LAW_IT_IMPOSES` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_PROSE_BOUND_IS_ON_THE_ROW_NOT_ONLY_THE_FIELD` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_RATIFIED_DOUBT_CEILING_IS_DECLARED_ABSENT_NOT_SUBSTITUTED` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_SEALED_CORROBORATION_IS_THE_ANSWER_AND_NOT_THE_KEY` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_SEALED_EVENT_COUNTS_PEOPLE_NOT_ROWS` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_SEALED_ROW_CANNOT_BE_CORRECTED` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_SEALED_THRESHOLDS_DO_NOT_DEPEND_ON_KEY_ORDER` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_SEALED_TRACE_NAMES_THE_EDGES_THAT_REACHED_THE_PERSON` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_SEAL_CARRIES_EVERY_THRESHOLD_SECTION_5_6_NAMES` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_SEAL_REFUSES_WITH_NO_SESSION_TENANT` | `is_name_shaped` | none | 100, 101 | carved at first sight (4542 confirms); no G2a σ reddens it |
| `test_criteria_seal.SealAssessment.test_THE_SNAPSHOT_AND_ITS_SEAL_LAND_TOGETHER` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_SNAPSHOT_DOES_NOT_SURVIVE_A_SEAL_THAT_FAILED` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |
| `test_criteria_seal.SealAssessment.test_THE_TRACE_CARRIES_EVERY_REASON_AND_THE_CORROBORATION` | `is_name_shaped` | none | 100, 101 | nothing caught by G2a's σ |

### 2.6 Other groups' tests my σ reddened (the shared ledger)
This list is **partial by construction**: phase C stops at the first red module unless the covering set is ≤ 180 s, and phase-A-caught σ ran no C. Named-E\* membership is marked.

- `test_console_dispatch.Dispatch.test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings` (named E*): σ 113, 114, 121, 172
- `test_console_holds.Holds.test_THE_LOOP_CLOSES` (named E*): σ 042
- `test_console_holds.Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM` (named E*): σ 035, 042
- `test_console_holds.Holds.test_a_REJECTED_draft_leaves_the_obligation_OWED_and_the_axis_GUIDING` (named E*): σ 035
- `test_console_holds.Holds.test_a_card_still_holding_ONE_of_the_four_is_still_REFUSED` (named E*): σ 042
- `test_console_holds.Holds.test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track`: σ 030
- `test_console_holds.Holds.test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete` (named E*): σ 035, 054
- `test_console_holds.Holds.test_the_REOPEN_door_refuses_401_422_404_FLAT_409_writing_nothing` (named E*): σ 035, 042
- `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` (named E*): σ 077
- `test_lifecycle.Lifecycle.test_NEITHER_path_completes_protect_VACUOUSLY`: σ 036, 038
- `test_lifecycle.Lifecycle.test_a_CONFESSION_OFF_the_live_span_is_REFUSED_and_ROUTED_to_reopen`: σ 029
- `test_lifecycle.Lifecycle.test_a_CONFESSION_REOPENS_a_completed_track_and_the_stored_card_stays_lawful`: σ 027, 048, 051
- `test_lifecycle.Lifecycle.test_a_CONFESSION_on_a_GUIDING_track_appends_its_audience_and_leaves_protect`: σ 051
- `test_lifecycle.Lifecycle.test_a_CONFESSION_on_a_REOPENED_card_rides_the_FROZEN_audience`: σ 029, 053
- `test_lifecycle.Lifecycle.test_a_CONFESSION_on_a_TERMINAL_whose_track_is_OPEN_is_REFUSED`: σ 029
- `test_lifecycle.Lifecycle.test_on_a_REOPENED_card_only_the_CORRECTIONS_notice_is_approved`: σ 029, 053
- `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` (named E*): σ 002, 041, 058, 077, 107, 112, 118, 120
- `test_living_loop.LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it` (named E*): σ 002, 058, 077
- `test_living_loop.LivingLoop.test_the_ASSEMBLED_MIND_drives_a_BEAT_over_a_REAL_WIRE`: σ 077
- `test_living_loop.LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` (named E*): σ 002, 041, 049, 058, 077, 078, 107, 112, 120, 133, 134
- `test_living_loop.LivingLoop.test_the_RAIL_REFUSES_A_SECOND_ARM_AT_THE_SCHEMA` (named E*): σ 002, 058, 077
- `test_living_loop.LivingLoop.test_the_SPEND_CEILING_refuses_BEFORE_anything_reaches_the_wire`: σ 076
- `test_overlay_release.OverlayRelease.test_a_LIVE_overlay_still_blocks_the_terminal_at_the_STORE`: σ 037
- `test_pipeline.PipelineTest.test_a_LANDED_card_whose_mind_says_CONTINUE_is_ENRICHED_not_yanked`: σ 075
- `test_terminal_organ.TheTerminalHolds.test_EVERY_CLAUSE_the_guards_read_OFF_THE_ROWS_holds_its_card`: σ 031, 034
- `test_terminal_organ.TheTerminalHolds.test_a_ROOT_no_checkpoint_over_VERIFIES_HOLDS_at_seal_IN_WORDS`: σ 044
- `test_terminal_organ.TheTerminalHolds.test_the_SEAL_names_only_a_checkpoint_that_VERIFIES_in_either_order`: σ 044
- `test_triage_exits.TriageExits.test_manual_route_with_a_BLANK_OWNER_is_refused` (named E*): σ 072
- `test_triage_exits.TriageExits.test_manual_route_with_a_BLANK_REASON_is_refused` (named E*): σ 070
- `test_verification.Attestation.test_an_ELEVATED_refusal_then_OVERRIDE_attests_on_the_REFUSED_leaf`: σ 057
- `test_walk_front.FrontSeam.test_a_CONFIDENT_report_card_walks_UNDERSTAND_to_ROUTED`: σ 077
- `test_walk_front.FrontSeam.test_a_PHANTOM_top_candidate_never_reaches_ROUTE_CARD`: σ 076
- `test_walk_front.FrontSeam.test_a_TRIAGE_REVIEW_card_is_LEFT_for_a_human`: σ 076
- `test_walk_front.FrontSeam.test_a_provider_OUTAGE_during_walks_FIRES_the_interstitial`: σ 076
- `test_walk_front.FrontSeam.test_the_ROUTING_SEAL_names_the_REAL_AI_RUN_that_chose_the_LEAF`: σ 077, 078
- `test_walk_join.JoinSeam.test_ONE_CARD_walks_INTAKE_to_UNSENT_and_is_PROVABLE`: σ 077

## 3. Unwitnessed functions and uncaught σ

**Definition.** A σ is **uncaught** when, applied alone, it reddened no test in **every** module this tree's trace names as running its function (for capped σ, after C2). **33 of 177 σ are uncaught.** A function is **unwitnessed** when every σ of it is uncaught, and **partly witnessed** when some are.

**Findings, the security-, person- or record-relevant first** (my reading of which matter):
- **σ 045: `route/apply.py::commit_action` no longer calls `assert_session_tenant`** (`route/apply.py:306`). All 21 covering modules stay green. Every driven path runs under a set tenant, so under RLS a wrong tenant reads no card and `_real_state` answers `None`, which is refused as "expected … found None". The engine's own tenancy refusal has no witness.
- **σ 155: the own-store leg of `test_a_FOREIGN_CONTRACT_VERSION_is_REFUSED_by_BOTH_ports` is masked.** Its request carries key `"k"`, for which no draft row exists (`test_workorder.py:1367-1371`). So `OwnStore.create` raises "no drafted work order carries key" (`workorder/store.py:794-803`), also a `ValueError`, whether or not the contract check runs. The stub leg is witnessed (σ 162 caught). **σ 156** (a key the lease never admitted answered as `Created`) has no witness either.
- **σ 083: the named no-timezone refusal is masked** (§2.4, `test_campus_window`). **σ 084** (a campus with no ratified window row) and **σ 087** (a timezone ZoneInfo cannot read, the R-3 door's #7, swallowed as UTC) are driven by no test.
- **σ 079: `walk.py::understand_and_route` returns `safety_adjacent: False` always** (`walk.py:151`). All 5 covering modules stay green. This is the same class as G5's σ 126/135 (the worker drops it): no test asserts that the front walk carries `safety_adjacent`, the flag Q-38's carve-out reads (`walk.py:138-148`).
- **σ 080–082: `walk.py::_advance_to_triaged` is unwitnessed**, by the CAS dropped, the missed-CAS refusal removed, and resolve/protect not moved. It is green in all 5 covering modules (`test_full_loop_rehearsal`, `test_living_loop`, `test_stale_clock`, `test_walk_front`, `test_walk_join`).
- **σ 069: the plain exception's `partial_path` is not sealed.** Green in all 8 covering modules, including `test_route::…unresolvable_route_seals_route_exception_with_its_path`, which asserts `reached` and not the path. **σ 067** (the SLA minutes sealed wrong) and **σ 068** (`routing_success` no longer held to `triaged`) are green too; for 068 the model's own guard refuses the move anyway, so the belt is redundant.
- **σ 020 / σ 021: `resolve.py::_chain` drops its hops from the rule path, or stops after the first hop.** Green in 8 modules. `test_backups_resolve_along_the_chain` asserts membership of one seat reachable in one hop. No property checks backup depth or the backup hops' place in the rule path.
- **σ 131 / σ 154: the card `FOR UPDATE` locks of `record_poll` and `close_work_order` are dropped.** Green. `test_TWO_CONCURRENT_POLLS_SEAL_ONE_CHANGE` is refused by `_move`'s CAS (σ 130 caught), not by the card lock. No concurrent close test exists.
- **σ 151: `close_work_order` accepts a blank human actor.** The console always passes the session's human.
- **σ 032 / 033 (`_real_state` slot order, prior terminal), 039 / 040 (the `expect_base` / `expect_resolve` claims), 046 / 047 (`_seal_word`'s two refusals), 052 (the CAS-miss belt), 028 (`_literal` choosing among multiple words):** each is green in all its 16–40 covering modules after C2. 052 is "unreachable under the lock" by design (`route/apply.py:409-410`). For 039/040 the model guard usually refuses the same move.
- **σ 004 / 005:** the no-release and empty-walkable refusals of `resolve`. Every driven path has a release with routing edges.
- **Equivalent or near-equivalent σ** (the doctrine gives them no special status; named so nobody reads them as gaps):
  - **σ 110:** packet hash over unsorted keys. The only reader recomputes with the same function.
  - **σ 115:** the generation counts every order, not only closed ones. Under the lease a draft happens only when no live order exists, so the two counts are equal.
  - **σ 171:** `CONTRACT_VERSION` bumped. Both halves move together.
  - **σ 170:** `UNCOMPOSABLE_V1` forgets `affected_people`. `test_the_OWN_STORE_runs…` asserts only `issue_description`.
  - **σ 138:** the weak σ of §1.

**The 33 uncaught σ** (rendered; each run on every module the trace names as covering its function):

- σ 004 — `route/resolve.py::_release_in_force` (b): the no-release refusal removed (returns a null release) — 41 covering modules run, all green.
- σ 005 — `route/resolve.py::resolve` (b): the empty-walkable refusal removed — 9 covering modules run, all green.
- σ 020 — `route/resolve.py::_chain` (d): the chain's hops not recorded on the rule path — 8 covering modules run, all green.
- σ 021 — `route/resolve.py::_chain` (c): the chain stops after its first hop — 8 covering modules run, all green.
- σ 028 — `route/apply.py::_literal` (c): a multi-literal action silently takes its LAST word — 40 covering modules run, all green (C capped at the budget, then completed: C2).
- σ 032 — `route/apply.py::_real_state` (c): slots read in reverse order — 21 covering modules run, all green (C capped at the budget, then completed: C2).
- σ 033 — `route/apply.py::_real_state` (c): the prior terminal read as None — 21 covering modules run, all green (C capped at the budget, then completed: C2).
- σ 039 — `route/apply.py::commit_action` (b): the caller's expect_base claim not held to the card — 21 covering modules run, all green (C capped at the budget, then completed: C2).
- σ 040 — `route/apply.py::commit_action` (b): the caller's expect_resolve claim not held to the card — 21 covering modules run, all green (C capped at the budget, then completed: C2).
- σ 045 — `route/apply.py::commit_action` (b): the session-tenant guard call removed — 21 covering modules run, all green (C capped at the budget, then completed: C2).
- σ 046 — `route/apply.py::_seal_word` (b): an INTERNAL action may be handed a word — 16 covering modules run, all green (C capped at the budget, then completed: C2).
- σ 047 — `route/apply.py::_seal_word` (b): a word outside the action's REFINEMENT tuple accepted — 16 covering modules run, all green (C capped at the budget, then completed: C2).
- σ 052 — `route/apply.py::_write` (b): the CAS-miss belt removed (a lost update passes silently) — 16 covering modules run, all green (C capped at the budget, then completed: C2).
- σ 067 — `route/apply.py::route_card` (c): the success seal's SLA minutes wrong (seconds // 30) — 8 covering modules run, all green.
- σ 068 — `route/apply.py::route_card` (b): routing_success no longer held to a triaged card — 8 covering modules run, all green.
- σ 069 — `route/apply.py::route_card` (d): the plain exception's partial path not sealed — 8 covering modules run, all green.
- σ 079 — `walk.py::understand_and_route` (d): safety_adjacent dropped from the return — 5 covering modules run, all green.
- σ 080 — `walk.py::_advance_to_triaged` (b): the CAS on 'understanding' dropped — 5 covering modules run, all green.
- σ 081 — `walk.py::_advance_to_triaged` (b): a missed CAS no longer refused — 5 covering modules run, all green.
- σ 082 — `walk.py::_advance_to_triaged` (c): the card's resolve/protect axes not moved (base only) — 5 covering modules run, all green.
- σ 083 — `window.py::assemble_window` (b): a tenant with no timezone no longer refused by name — 3 covering modules run, all green.
- σ 084 — `window.py::assemble_window` (b): no ratified campus_window row no longer refused — 3 covering modules run, all green.
- σ 087 — `window.py::assemble_window` (e): a timezone ZoneInfo cannot read swallowed as UTC — 3 covering modules run, all green.
- σ 110 — `workorder/store.py::packet_sha256` (c): the packet hash over unsorted keys — 7 covering modules run, all green.
- σ 115 — `workorder/store.py::draft_work_order` (c): the generation counts EVERY work order, not the closed ones — 7 covering modules run, all green.
- σ 131 — `workorder/store.py::record_poll` (f): the card lock (FOR UPDATE) dropped — 3 covering modules run, all green.
- σ 138 — `workorder/store.py::_seal_conflict` (c): the conflict seal names a different tracker label — 1 covering modules run, all green.
- σ 151 — `workorder/store.py::close_work_order` (b): a blank human actor accepted — 2 covering modules run, all green.
- σ 154 — `workorder/store.py::close_work_order` (f): the card lock (FOR UPDATE) dropped — 2 covering modules run, all green.
- σ 155 — `workorder/store.py::OwnStore.create` (b): the own store accepts a foreign contract version — 7 covering modules run, all green.
- σ 156 — `workorder/store.py::OwnStore.create` (b): a key the lease never admitted answered as Created — 7 covering modules run, all green.
- σ 170 — `workorder/contract.py::compose_packet` (c): UNCOMPOSABLE_V1 forgets affected_people (the packet stops stating a gap) — 7 covering modules run, all green.
- σ 171 — `workorder/contract.py::idempotency_key` (c): CONTRACT_VERSION bumped to v2 (both halves move together) — 7 covering modules run, all green.

- **Unwitnessed functions (every σ uncaught): 4.** `route/apply.py::_literal` (028), `walk.py::_advance_to_triaged` (080–082), `workorder/store.py::OwnStore.create` (155, 156) and `workorder/store.py::packet_sha256` (110).
- **Partly witnessed (≥ 1 σ uncaught): 16.** `route/apply.py::_real_state` (032, 033), `::_seal_word` (046, 047), `::_write` (052), `::commit_action` (039, 040, 045), `::route_card` (067, 068, 069); `route/resolve.py::_chain` (020, 021), `::_release_in_force` (004), `::resolve` (005); `walk.py::understand_and_route` (079); `window.py::assemble_window` (083, 084, 087); `workorder/contract.py::idempotency_key` (171); `workorder/store.py::_seal_conflict` (138), `::close_work_order` (151, 154), `::compose_packet` (170), `::draft_work_order` (115) and `::record_poll` (131).
- **Caught only outside G2:** `route/apply.py::ActionRefused.__init__` (029, by `test_lifecycle`), `route/apply.py::_action` (027, `test_lifecycle`) and `walk.py::understand_and_route` (075–078: `test_pipeline`, `test_living_loop`, `test_walk_front`, `test_walk_join`, `test_full_loop_rehearsal`). **No G2 test runs any `walk.py` function.**
- **Owned defs with no σ: 4** (§0).

## 4. UNDECIDED, the readings only the orchestrator can make, and what waits on others

1. **The 7 UNDECIDED.**
   - Five `test_workorder` tests are database laws that G2a's σ reach only by breaking their arrangement (σ 002, 107): `…WIRE_CONFIRMED_row_may_NOT_NAME_a_human`, `…ABANDONMENT_CHECKS…`, `…RECEIVED_AT_CLOCK_LAW…`, `…KEY_alone…` and `…LEASE_alone…`. **G6's ledger decides.**
   - `test_route::RouteResolutionTest.test_an_UNOWNED_class_yields_routing_exception_WITH_the_partial_path` is reddened only by the universal σ 002. Its assertions (`reached`, `release_id`, no unknowns) are also made over generated graphs by the carved p10/p11, which are not E\*. G2a's σ cannot discriminate it.
   - `test_route::…ELEVATED_card_with_NO_owner_is_a_PLAIN_exception`: my first recommendation is KEEP under PR-17 as the carved guard's boundary control, and my second is FOLD (its entry).
2. **G4b's precedent is applied without a ruling.** A test reddened only by σ that break its arrangement (universal σ, or helpers only) is not read FOLD against the E\* those σ also break. The table's letter would FOLD it. The hand should confirm this reading.
3. **The carve-out, my reading:** 12 added and 18 rejected (§2.1). Notable ones:
   - rejected: `test_route::…override_with_NO_reason_is_REFUSED`, an accountability refusal; it is KEEP anyway by σ 071;
   - added: `test_workorder::…HUMAN_seat_named_like_the_POLL_cannot_walk_the_card_with_a_RELEASE`, read as an identity-spoofing refusal;
   - added: `test_workorder::…FAILING_card_is_named_by_ID_and_TYPE_never_its_MESSAGE`, read as non-disclosure.
4. **PR-17, as I applied it:** `test_route::…DEFAULT_card_on_the_same_graph_still_ROUTES_with_no_scope`, whose docstring names the vacuity it controls (`test_route.py:513-515`), and three generator controls in the already-carved AC-11 module.
5. **The gap pin** `test_route_properties::…depth_is_BELOW_the_ratified_floor_TRIPWIRE` pins a constant defined in its own module. That is the shape §8.6 deletes in G8 (P22/P24/P50). It is carved here twice over: by F, the AC-11 module, and as a disclosure pin (inventory §7c-1; §8.6's a11y reading), the only in-code record that 24 examples per property stands against a ratified 2,000. **KEEP (§5)** on that reading; the hand should confirm it.
6. **`test_campus_window::…NO_TIMEZONE…`: DELETE (nothing caught) or strengthen.** By the letter it is DELETE. One word more in its assertion (the no-timezone reason itself) would make it the witness of σ 083, a refusal that is otherwise unwitnessed (§3). A test change is not mine to make, and the choice is the orchestrator's.
7. **FOLD vs DELETE** (§8.2) for the 6 FOLDs: I read each conservatively as FOLD, and each entry names the assertion that moves. For `test_route::…statespec_REFUSES_routing_from_a_state_it_does_not_rule` DELETE is defensible, because the same guard refuses in E, only for a different action.
8. **Verdicts waiting on another group:**
   - **4542 (G2b):** the 33 nothing-caught tests of `test_criteria_seal` / `test_criteria_expand`; `test_route::…literal_is_READ_from_the_statespec…` (`REFINEMENT` is 4542's data); `test_assignment::…ACK_ADVANCES…` (also G4b); and the 160 G2 tests no G2a σ applies to (§0). 4542's report is interim at this writing (`dispositions-G2b-INV-4542.md`, "167 of 260 σ").
   - **G6:** the 5 SQL UNDECIDED, plus `test_workorder::…CONTROL_CHARACTER…` and `…RELEASE_NAMED_WITH_SPACES…` (nothing caught by G2a; their subject is 0045's CHECKs).
   - **G4b:** `test_workorder::…OUR_OWN_close_BEFORE_the_ack…` and `…FOREIGN_closed_at_acknowledged…`, which run `assign/store.py::acknowledge`.
   - **G5:** `test_workorder::…STRANDED_pre_crossing_row…` (`worker.py::_draft_work_orders`' stranded count; G5's report lists σ 136/137 on that function and no σ of the count).

## 5. What a batch would remove (on this ledger as it stands)

- **DELETE, nothing caught (ruling 110) — 1 test:** `test_campus_window::CampusWindow.test_NO_TIMEZONE_is_unconfigured_NOT_a_guessed_clock` (`test_campus_window.py:117-128`). "Nothing caught" is named in place of an E. It is subject to §4.6.
- **FOLD into E — 6 tests** (the assertion that moves is in each entry, §2.4):
  - `test_route::RouteSealAndStateTest.test_an_unresolvable_route_seals_route_exception_with_its_path` → E = `test_living_loop::LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS`, `…test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` (σ 041).
  - `…test_the_card_MOVE_and_its_EVENT_are_atomic` → E = `test_console_holds::Holds.test_THE_LOOP_CLOSES`, `…TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_…`, `…a_card_still_holding_ONE_of_the_four_is_still_REFUSED`, `…the_REOPEN_door_refuses_401_422_404_FLAT_409_writing_nothing` (σ 042).
  - `…test_the_statespec_REFUSES_routing_from_a_state_it_does_not_rule` → E = `test_console_holds::Holds.test_TWO_OF_THE_FOUR_HOLDS_…`, `…a_REJECTED_draft_leaves_the_obligation_OWED_…`, `…the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete`, `…the_REOPEN_door_…` (σ 035).
  - `…test_the_target_state_comes_FROM_the_statespec_not_from_this_code` → E = `test_console_holds::Holds.test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete` (σ 054) and `test_living_loop`'s four named E\* (σ 058).
  - `test_workorder::WorkOrderTest.test_a_FOREIGN_closed_at_acknowledged_WALKS_THROUGH_in_progress` → E = `test_console_dispatch::Dispatch.test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings` (σ 121) and `test_living_loop::…LOOP_ENDS_AT_RESOLVED…` (σ 112, 120, 133, 134). It is final only if G4b's σ add no sole witness (§4.8).
  - `…test_the_TIMESTAMP_survives_any_DateStyle` → E = `test_living_loop::…ONE_INCIDENT…`, `…LOOP_ENDS_AT_RESOLVED…` (σ 107), and the four named E\* of σ 058.
- **Not removable now:** 3 FOLD/DELETE and 36 nothing-caught verdicts wait on another group's ledger (§4.8), and 7 are UNDECIDED (§4.1).
- **No module disappears.** `test_workorder` is one of the five HEAVY modules (`evals/statespec_shards.py:155-156`), and deleting tests inside it needs no sealed edit (inventory §6b rule 7).
- **Runtime removed:** 0.195 s of in-test time for those 7 tests, from the trace's per-test durations (`trace/<module>.json` → `dur`). No container build is saved, because each module keeps its DB-building class.

## 6. Appendix — the σ ledger (rendered; one row per σ; the hunk's exact old/new text is in `sigmas.py`, the diff in `sigma/<σ id>.diff`)

| σ | file · function · class | the sabotage (one hunk) | modules run (phase: count, s) | reds: G2 / other | named E* red | outcome |
|---|---|---|---|---|---|---|
| 001 | `route/resolve.py` · `routing_edge_types` · c | the traversable set hardcoded to today's four names (not derived) | A: 3, 100 · B: 2, 49 | 2 / 0 | none (B whole, 5 E* tests) | caught |
| 002 | `route/resolve.py` · `routing_edge_types` · c | the routing mark read wrong (no edge type matches) | A: 3, 91 · B: 1, 20 | 104 / 4 | 4 in `test_living_loop` (first red module; B stops there) | caught |
| 003 | `route/resolve.py` · `_release_in_force` · c | release in force by string id, not ratification date (the v9/v10 inversion) | A: 3, 98 | 7 / 0 | B not run | caught |
| 004 | `route/resolve.py` · `_release_in_force` · b | the no-release refusal removed (returns a null release) | A: 3, 95 · C: 38, 924 | 0 / 0 | B not run | **uncaught** in the modules run |
| 005 | `route/resolve.py` · `resolve` · b | the empty-walkable refusal removed | A: 3, 94 · C: 6, 130 | 0 / 0 | B not run | **uncaught** in the modules run |
| 006 | `route/resolve.py` · `resolve` · a | the calendar window ignored (owner never checked against the window) | A: 3, 93 · B: 2, 48 | 4 / 0 | none (B whole, 5 E* tests) | caught |
| 007 | `route/resolve.py` · `resolve` · a | the exception reason inverted (rota gap named as missing owner and vice versa) | A: 3, 111 | 1 / 0 | B not run | caught |
| 008 | `route/resolve.py` · `resolve` · c | ack deadline computed from the SLA, not the ack clock | A: 3, 94 · B: 2, 47 | 2 / 0 | none (B whole, 5 E* tests) | caught |
| 009 | `route/resolve.py` · `resolve` · d | the success Assignment drops the unknown entities | A: 3, 92 · B: 2, 48 | 4 / 0 | none (B whole, 5 E* tests) | caught |
| 010 | `route/resolve.py` · `resolve` · d | the exception drops the partial path | A: 3, 93 | 1 / 0 | B not run | caught |
| 011 | `route/resolve.py` · `_partition_known` · c | unknown entities dropped from the partition | A: 3, 96 · B: 2, 49 | 4 / 0 | none (B whole, 5 E* tests) | caught |
| 012 | `route/resolve.py` · `_partition_known` · c | every named entity treated as known | A: 3, 99 | 3 / 0 | B not run | caught |
| 013 | `route/resolve.py` · `_first_owner` · a | the edge's issue class ignored (any class routes) | A: 3, 99 · B: 2, 49 | 3 / 0 | none (B whole, 5 E* tests) | caught |
| 014 | `route/resolve.py` · `_first_owner` · d | the route_to hop not recorded on the rule path | A: 3, 98 · B: 2, 48 | 4 / 0 | none (B whole, 5 E* tests) | caught |
| 015 | `route/resolve.py` · `_answering_in_window` · c | silence preferred over an explicit rota (explicit-first order reversed) | A: 3, 97 · B: 2, 50 | 2 / 0 | none (B whole, 5 E* tests) | caught |
| 016 | `route/resolve.py` · `_answering_in_window` · d | the backup hops to the answering seat not recorded | A: 3, 94 · B: 2, 49 | 3 / 0 | none (B whole, 5 E* tests) | caught |
| 017 | `route/resolve.py` · `_answering_in_window` · a | a seat answering a window it does NOT declare is preferred | A: 3, 91 · B: 2, 46 | 10 / 0 | none (B whole, 5 E* tests) | caught |
| 018 | `route/resolve.py` · `_rota` · c | every seat declares no rota | A: 3, 91 | 4 / 0 | B not run | caught |
| 019 | `route/resolve.py` · `_chain` · b | the visited-set guard removed (the belt must then fire) | A: 3, 90 · B: 2, 47 | 25 / 0 | none (B whole, 5 E* tests) | caught |
| 020 | `route/resolve.py` · `_chain` · d | the chain's hops not recorded on the rule path | A: 3, 91 · C: 5, 104 | 0 / 0 | B not run | **uncaught** in the modules run |
| 021 | `route/resolve.py` · `_chain` · c | the chain stops after its first hop | A: 3, 90 · C: 5, 103 | 0 / 0 | B not run | **uncaught** in the modules run |
| 022 | `route/resolve.py` · `_one_hop` · d | the one-hop edge (governed_by) not recorded on the rule path | A: 3, 91 | 1 / 0 | B not run | caught |
| 023 | `route/resolve.py` · `_one_hop` · c | the policy hop never found (always None) | A: 3, 90 | 2 / 0 | B not run | caught |
| 024 | `route/resolve.py` · `_clocks` · c | ack and SLA swapped | A: 3, 90 | 2 / 0 | B not run | caught |
| 025 | `route/resolve.py` · `_clocks` · c | an urgency the policy does not name gets a GENEROUS clock | A: 3, 90 | 1 / 0 | B not run | caught |
| 026 | `route/resolve.py` · `_clocks` · c | the ungoverned floor loosened (5 -> 15 minutes ack) | A: 3, 91 | 1 / 0 | B not run | caught |
| 027 | `route/apply.py` · `_action` · c | the engine sizes the model's bounds to 1/1, not to the real card | A: 3, 92 · C: 34, 577 | 0 / 1 | B not run | caught |
| 028 | `route/apply.py` · `_literal` · c | a multi-literal action silently takes its LAST word | A: 2, 72 · C: 33, 630 · C2: 5, 262 (C capped, then completed as C2 over its 5 remaining modules) | 0 / 0 | B not run | **uncaught** in the modules run (C capped) |
| 029 | `route/apply.py` · `ActionRefused.__init__` · d | the refusal carries no card state and no holds | A: 1, 56 · C: 10, 207 | 0 / 4 | B not run | caught |
| 030 | `route/apply.py` · `_real_state` · f | the card row lock (FOR NO KEY UPDATE) dropped | A: 3, 100 · C: 14, 301 · C2: 2, 59 (C capped, then completed as C2 over its 4 remaining modules) | 0 / 1 | B not run | caught |
| 031 | `route/apply.py` · `_real_state` · c | the escalation axis reads the column only (the open-task half dropped) | A: 3, 107 · C: 11, 251 · C2: 2, 56 (C capped, then completed as C2 over its 7 remaining modules) | 0 / 1 | B not run | caught |
| 032 | `route/apply.py` · `_real_state` · c | slots read in reverse order | A: 3, 98 · C: 12, 243 · C2: 6, 211 (C capped, then completed as C2 over its 6 remaining modules) | 0 / 0 | B not run | **uncaught** in the modules run (C capped) |
| 033 | `route/apply.py` · `_real_state` · c | the prior terminal read as None | A: 3, 101 · C: 11, 242 · C2: 7, 252 (C capped, then completed as C2 over its 7 remaining modules) | 0 / 0 | B not run | **uncaught** in the modules run (C capped) |
| 034 | `route/apply.py` · `_real_state` · c | notices read as an empty tuple (live notices invisible to the guard) | A: 3, 105 · C: 11, 248 · C2: 2, 61 (C capped, then completed as C2 over its 7 remaining modules) | 0 / 1 | B not run | caught |
| 035 | `route/apply.py` · `_guard_and_effect` · b | the model's guard ignored (any action from any state) | A: 3, 112 · B: 1, 24 | 1 / 4 | 4 in `test_console_holds` (first red module; B stops there) | caught |
| 036 | `route/apply.py` · `_guard_and_effect` · b | the caller's belt ignored | A: 3, 112 · C: 11, 241 · C2: 4, 132 (C capped, then completed as C2 over its 7 remaining modules) | 0 / 1 | B not run | caught |
| 037 | `route/apply.py` · `_guard_and_effect` · c | the refusal names no holds | A: 3, 111 · C: 3, 69 | 0 / 1 | B not run | caught |
| 038 | `route/apply.py` · `_guard_and_effect` · c | the refusal's 'why' inverted (belt vs statespec) | A: 3, 114 · C: 11, 246 · C2: 4, 133 (C capped, then completed as C2 over its 7 remaining modules) | 0 / 1 | B not run | caught |
| 039 | `route/apply.py` · `commit_action` · b | the caller's expect_base claim not held to the card | A: 3, 104 · C: 12, 259 · C2: 6, 206 (C capped, then completed as C2 over its 6 remaining modules) | 0 / 0 | B not run | **uncaught** in the modules run (C capped) |
| 040 | `route/apply.py` · `commit_action` · b | the caller's expect_resolve claim not held to the card | A: 3, 121 · C: 14, 309 · C2: 4, 165 (C capped, then completed as C2 over its 4 remaining modules) | 0 / 0 | B not run | **uncaught** in the modules run (C capped) |
| 041 | `route/apply.py` · `commit_action` · d | the proof event never staged | A: 3, 112 · B: 3, 80 | 11 / 2 | 2 in `test_living_loop` (first red module; B stops there) | caught |
| 042 | `route/apply.py` · `commit_action` · e | a refusal swallowed (returns the unmoved card instead of raising) | A: 3, 109 · B: 1, 22 | 1 / 4 | 4 in `test_console_holds` (first red module; B stops there) | caught |
| 043 | `route/apply.py` · `commit_action` · f | the engine's own transaction dropped (move and seal not atomic) | A: 3, 118 · B: 9, 243 | 1 / 0 | none (B whole, 26 E* tests) | caught |
| 044 | `route/apply.py` · `commit_action` · c | a callable payload never evaluated (the function itself is sealed) | A: 3, 119 · C: 6, 140 · C2: 7, 216 (C capped, then completed as C2 over its 12 remaining modules) | 0 / 2 | B not run | caught |
| 045 | `route/apply.py` · `commit_action` · b | the session-tenant guard call removed | A: 3, 123 · C: 6, 126 · C2: 12, 383 (C capped, then completed as C2 over its 12 remaining modules) | 0 / 0 | B not run | **uncaught** in the modules run (C capped) |
| 046 | `route/apply.py` · `_seal_word` · b | an INTERNAL action may be handed a word | A: 3, 114 · C: 6, 137 · C2: 7, 226 (C capped, then completed as C2 over its 7 remaining modules) | 0 / 0 | B not run | **uncaught** in the modules run (C capped) |
| 047 | `route/apply.py` · `_seal_word` · b | a word outside the action's REFINEMENT tuple accepted | A: 3, 107 · C: 6, 142 · C2: 7, 215 (C capped, then completed as C2 over its 7 remaining modules) | 0 / 0 | B not run | **uncaught** in the modules run (C capped) |
| 048 | `route/apply.py` · `_seal_word` · c | a rides= word staged a second time (one act, two seals) | A: 3, 124 · C: 5, 125 · C2: 6, 180 (C capped, then completed as C2 over its 8 remaining modules) | 0 / 1 | B not run | caught |
| 049 | `route/apply.py` · `_seal_word` · c | an INTERNAL action stages its own literal | A: 3, 113 · B: 1, 33 | 10 / 1 | 1 in `test_living_loop` (first red module; B stops there) | caught |
| 050 | `route/apply.py` · `_added_slots` · b | an effect the engine cannot write is half-applied instead of refused | A: 3, 114 · B: 6, 148 | 1 / 0 | none (B whole, 11 E* tests) | caught |
| 051 | `route/apply.py` · `_added_slots` · d | owed slots the effect appends never counted (never inserted) | A: 3, 105 · C: 6, 123 · C2: 5, 154 (C capped, then completed as C2 over its 7 remaining modules) | 0 / 2 | B not run | caught |
| 052 | `route/apply.py` · `_write` · b | the CAS-miss belt removed (a lost update passes silently) | A: 3, 102 · C: 6, 120 · C2: 7, 220 (C capped, then completed as C2 over its 7 remaining modules) | 0 / 0 | B not run | **uncaught** in the modules run (C capped) |
| 053 | `route/apply.py` · `_write` · c | prior_terminal written as NULL | A: 3, 100 · C: 7, 141 · C2: 4, 118 (C capped, then completed as C2 over its 6 remaining modules) | 0 / 2 | B not run | caught |
| 054 | `route/apply.py` · `_write` · c | the protect axis written back unchanged (effect's protect dropped) | A: 3, 97 · B: 3, 71 | 10 / 1 | 1 in `test_console_holds` (first red module; B stops there) | caught |
| 055 | `route/apply.py` · `_write` · c | implicated_refs never written (the scope is dropped) | A: 3, 97 | 1 / 0 | B not run | caught |
| 056 | `route/apply.py` · `_actor` · c | a system job sealed as a human | A: 2, 78 | 2 / 0 | B not run | caught |
| 057 | `route/apply.py` · `_card_is_elevated` · c | elevation judged by EVERY report (bool_and), not any | A: 2, 80 · C: 6, 120 (C capped; 2 covering modules not run — the σ had already reddened a test) | 0 / 1 | B not run | caught |
| 058 | `route/apply.py` · `_card_is_elevated` · a | elevation inverted | A: 2, 78 · B: 1, 21 | 24 / 4 | 4 in `test_living_loop` (first red module; B stops there) | caught |
| 059 | `route/apply.py` · `route_card` · a | the elevated-card gate skipped (an elevated card handed to its chain) | A: 2, 93 | 4 / 0 | B not run | caught |
| 060 | `route/apply.py` · `route_card` · d | the elevated refusal writes no implicated scope on the card | A: 2, 78 | 1 / 0 | B not run | caught |
| 061 | `route/apply.py` · `route_card` · c | the scope's basis sealed as confirmed | A: 2, 80 | 1 / 0 | B not run | caught |
| 062 | `route/apply.py` · `route_card` · c | the elevated refusal returns the walk hop by hop | A: 2, 80 | 1 / 0 | B not run | caught |
| 063 | `route/apply.py` · `route_card` · d | the rule path not sealed on success | A: 2, 81 | 1 / 0 | B not run | caught |
| 064 | `route/apply.py` · `route_card` · d | the unknown entities not sealed on success | A: 2, 80 | 1 / 0 | B not run | caught |
| 065 | `route/apply.py` · `route_card` · d | the run reference dropped from the success seal | A: 2, 79 | 1 / 0 | B not run | caught |
| 066 | `route/apply.py` · `route_card` · d | the leaf dropped from the plain exception seal | A: 2, 80 | 1 / 0 | B not run | caught |
| 067 | `route/apply.py` · `route_card` · c | the success seal's SLA minutes wrong (seconds // 30) | A: 2, 79 · C: 6, 136 | 0 / 0 | B not run | **uncaught** in the modules run |
| 068 | `route/apply.py` · `route_card` · b | routing_success no longer held to a triaged card | A: 2, 79 · C: 6, 136 | 0 / 0 | B not run | **uncaught** in the modules run |
| 069 | `route/apply.py` · `route_card` · d | the plain exception's partial path not sealed | A: 2, 77 · C: 6, 133 | 0 / 0 | B not run | **uncaught** in the modules run |
| 070 | `route/apply.py` · `override` · b | a blank (whitespace) override reason accepted | A: 2, 76 · B: 1, 19 | 1 / 1 | 1 in `test_triage_exits` (first red module; B stops there) | caught |
| 071 | `route/apply.py` · `override` · b | an override with no named actor accepted | A: 2, 76 · B: 1, 19 | 1 / 0 | none (B whole, 3 E* tests) | caught |
| 072 | `route/apply.py` · `override` · b | an override onto a blank desk accepted | A: 2, 78 · C: 5, 120 | 0 / 1 | B not run | caught |
| 073 | `route/apply.py` · `override` · c | the override sealed as a system job | A: 2, 79 · B: 1, 19 | 1 / 0 | none (B whole, 3 E* tests) | caught |
| 074 | `route/apply.py` · `override` · d | the override reason not sealed | A: 2, 79 | 1 / 0 | B not run | caught |
| 075 | `walk.py` · `understand_and_route` · a | a LANDED confident card is advanced and auto-routed (the sticky landing broken) | C: 5, 166 | 0 / 1 | B not run | caught |
| 076 | `walk.py` · `understand_and_route` · a | a non-confident card is routed anyway | C: 5, 165 | 0 / 4 | B not run | caught |
| 077 | `walk.py` · `understand_and_route` · c | the LOWEST-ranked candidate routed, not the top | C: 5, 153 | 0 / 9 | B not run | caught |
| 078 | `walk.py` · `understand_and_route` · d | the U2 run reference not passed to the routing seal | C: 5, 165 | 0 / 2 | B not run | caught |
| 079 | `walk.py` · `understand_and_route` · d | safety_adjacent dropped from the return | C: 5, 167 | 0 / 0 | B not run | **uncaught** in the modules run |
| 080 | `walk.py` · `_advance_to_triaged` · b | the CAS on 'understanding' dropped | C: 5, 116 | 0 / 0 | B not run | **uncaught** in the modules run |
| 081 | `walk.py` · `_advance_to_triaged` · b | a missed CAS no longer refused | C: 5, 113 | 0 / 0 | B not run | **uncaught** in the modules run |
| 082 | `walk.py` · `_advance_to_triaged` · c | the card's resolve/protect axes not moved (base only) | C: 5, 113 | 0 / 0 | B not run | **uncaught** in the modules run |
| 083 | `window.py` · `assemble_window` · b | a tenant with no timezone no longer refused by name | A: 1, 19 · C: 2, 54 | 0 / 0 | none (no E* test runs it) | **uncaught** in the modules run |
| 084 | `window.py` · `assemble_window` · b | no ratified campus_window row no longer refused | A: 1, 18 · C: 2, 57 | 0 / 0 | none (no E* test runs it) | **uncaught** in the modules run |
| 085 | `window.py` · `assemble_window` · b | a never-open window no longer refused | A: 1, 19 | 1 / 0 | none (no E* test runs it) | caught |
| 086 | `window.py` · `assemble_window` · c | every campus treated as weekdays-only | A: 1, 19 | 1 / 0 | none (no E* test runs it) | caught |
| 087 | `window.py` · `assemble_window` · e | a timezone ZoneInfo cannot read swallowed as UTC | A: 1, 19 · C: 2, 55 | 0 / 0 | none (no E* test runs it) | **uncaught** in the modules run |
| 088 | `window.py` · `window_at` · b | a naive datetime no longer refused | A: 1, 19 | 1 / 0 | none (no E* test runs it) | caught |
| 089 | `window.py` · `window_at` · c | the clock read in UTC, not the tenant's zone | A: 1, 19 | 1 / 0 | none (no E* test runs it) | caught |
| 090 | `window.py` · `window_at` · c | the weekend begins Sunday (Saturday answers) | A: 1, 19 | 1 / 0 | none (no E* test runs it) | caught |
| 091 | `window.py` · `window_at` · c | the window's boundaries flipped (open exclusive, close inclusive) | A: 1, 18 | 1 / 0 | none (no E* test runs it) | caught |
| 092 | `workorder/contract.py` · `_is_stamp` · b | the calendar parse removed (a shaped non-instant accepted) | A: 1, 20 · B: 1, 27 | 1 / 0 | none (B whole, 4 E* tests) | caught |
| 093 | `workorder/contract.py` · `_is_stamp` · b | the length/Z check removed | A: 1, 21 · B: 1, 28 | 1 / 0 | none (B whole, 4 E* tests) | caught |
| 094 | `workorder/contract.py` · `RedactedPacketView.__post_init__` · b | the received_at law skipped | A: 1, 21 | 3 / 0 | B not run | caught |
| 095 | `workorder/contract.py` · `RedactedPacketView.__post_init__` · b | the name-shape belt removed | A: 1, 21 | 5 / 0 | B not run | caught |
| 096 | `workorder/contract.py` · `RedactedPacketView.__post_init__` · c | only `locations` is guarded (the enumeration shape) | A: 1, 20 | 4 / 0 | B not run | caught |
| 097 | `workorder/contract.py` · `_every_string` · b | a Mapping is not walked | A: 1, 19 | 1 / 0 | B not run | caught |
| 098 | `workorder/contract.py` · `_every_string` · c | a Mapping's keys not walked (values only) | A: 1, 21 | 1 / 0 | B not run | caught |
| 099 | `workorder/contract.py` · `_every_string` · c | only tuples walked (the container enumeration) | A: 1, 21 | 2 / 0 | B not run | caught |
| 100 | `workorder/contract.py` · `is_name_shaped` · c | the belt's alphabet widened to \S | A: 3, 73 · B: 11, 210 | 1 / 0 | none (B whole, 54 E* tests) | caught |
| 101 | `workorder/contract.py` · `is_name_shaped` · c | the belt's length bound widened to 128 | A: 3, 72 · B: 11, 210 | 2 / 0 | none (B whole, 54 E* tests) | caught |
| 102 | `workorder/contract.py` · `idempotency_key` · c | the generation dropped from the key | A: 1, 20 · B: 2, 45 | 9 / 0 | none (B whole, 5 E* tests) | caught |
| 103 | `workorder/store.py` · `compose_packet` · c | an elevated card composes the FULL form (clock/count/release carried) | A: 1, 21 | 2 / 0 | B not run | caught |
| 104 | `workorder/store.py` · `compose_packet` · c | the elevated unresolved count not clamped | A: 1, 21 | 1 / 0 | B not run | caught |
| 105 | `workorder/store.py` · `compose_packet` · d | unknown (ref-shaped) entities carried as locations | A: 1, 21 | 1 / 0 | B not run | caught |
| 106 | `workorder/store.py` · `compose_packet` · c | the OLDEST route seal composed, not the newest | A: 1, 21 | 2 / 0 | B not run | caught |
| 107 | `workorder/store.py` · `compose_packet` · c | the received_at clock rendered by the session DateStyle | A: 1, 19 · B: 1, 24 | 49 / 2 | 2 in `test_living_loop` (first red module; B stops there) | caught |
| 108 | `workorder/store.py` · `compose_packet` · c | the priority rank inverted (tripwire read as normal) | A: 1, 21 | 1 / 0 | B not run | caught |
| 109 | `workorder/store.py` · `compose_packet` · c | the unresolved count dropped (always 0) | A: 1, 20 | 2 / 0 | B not run | caught |
| 110 | `workorder/store.py` · `packet_sha256` · c | the packet hash over unsorted keys | A: 1, 20 · C: 6, 123 | 0 / 0 | B not run | **uncaught** in the modules run |
| 111 | `workorder/store.py` · `_refuse_a_foreign_contract` · b | a foreign contract version accepted | A: 1, 20 · B: 2, 45 | 1 / 0 | none (B whole, 5 E* tests) | caught |
| 112 | `workorder/store.py` · `_seal` · d | no workorder.* seal is ever staged | A: 1, 20 · B: 1, 25 | 25 / 2 | 2 in `test_living_loop` (first red module; B stops there) | caught |
| 113 | `workorder/store.py` · `_move` · b | a move that matched no row passes silently | A: 1, 20 · B: 2, 45 | 2 / 1 | 1 in `test_console_dispatch` (first red module; B stops there) | caught |
| 114 | `workorder/store.py` · `_move` · b | the expected-state CAS dropped (move from wherever it is) | A: 1, 21 · B: 2, 46 | 2 / 1 | 1 in `test_console_dispatch` (first red module; B stops there) | caught |
| 115 | `workorder/store.py` · `draft_work_order` · c | the generation counts EVERY work order, not the closed ones | A: 1, 21 · C: 6, 124 | 0 / 0 | B not run | **uncaught** in the modules run |
| 116 | `workorder/store.py` · `draft_work_order` · e | the lease's refusal not caught (a crash, not a typed Refused) | A: 1, 20 · B: 2, 46 | 5 / 0 | none (B whole, 5 E* tests) | caught |
| 117 | `workorder/store.py` · `draft_work_order` · b | a port's non-name their_ref accepted | A: 1, 21 · B: 2, 47 | 2 / 0 | none (B whole, 5 E* tests) | caught |
| 118 | `workorder/store.py` · `draft_work_order` · d | the draft seal skipped | A: 1, 20 · B: 1, 26 | 5 / 1 | 1 in `test_living_loop` (first red module; B stops there) | caught |
| 119 | `workorder/store.py` · `draft_work_order` · c | the outage seal says no manual path | A: 1, 20 · B: 2, 46 | 2 / 0 | none (B whole, 5 E* tests) | caught |
| 120 | `workorder/store.py` · `draft_work_order` · d | a Created answer never LINKED (the row stays pushed) | A: 1, 20 · B: 1, 25 | 28 / 2 | 2 in `test_living_loop` (first red module; B stops there) | caught |
| 121 | `workorder/store.py` · `_walk_to_work_done` · c | a card at acknowledged is NOT walked through in_progress | A: 1, 20 · B: 1, 18 | 2 / 1 | 1 in `test_console_dispatch` (first red module; B stops there) | caught |
| 122 | `workorder/store.py` · `_walk_to_work_done` · a | the tracks guard removed (any card walked) | A: 1, 20 · B: 2, 37 | 5 / 0 | none (B whole, 2 E* tests) | caught |
| 123 | `workorder/store.py` · `record_poll` · b | an untranslated foreign status accepted | A: 1, 20 · B: 1, 19 | 3 / 0 | none (B whole, 1 E* tests) | caught |
| 124 | `workorder/store.py` · `record_poll` · b | a foreign string (their_ref/assignee) that is not a name accepted | A: 1, 21 | 2 / 0 | B not run | caught |
| 125 | `workorder/store.py` · `record_poll` · b | a row that never crossed may be polled | A: 1, 21 | 1 / 0 | B not run | caught |
| 126 | `workorder/store.py` · `record_poll` · b | a closed work order may be polled (resurrection) | A: 1, 20 | 2 / 0 | B not run | caught |
| 127 | `workorder/store.py` · `record_poll` · b | a poll answering for another id is synced, not a conflict | A: 1, 34 · B: 1, 19 | 1 / 0 | none (B whole, 1 E* tests) | caught |
| 128 | `workorder/store.py` · `record_poll` · b | divergence (canceled/merged/reassigned) synced instead of sealed as conflict | A: 1, 20 · B: 1, 19 | 2 / 0 | none (B whole, 1 E* tests) | caught |
| 129 | `workorder/store.py` · `record_poll` · b | an unchanged answer seals a change every cadence | A: 1, 20 · B: 1, 19 | 2 / 0 | none (B whole, 1 E* tests) | caught |
| 130 | `workorder/store.py` · `record_poll` · c | the move departs from any pollable state (the double-seal race) | A: 1, 20 · B: 1, 19 | 1 / 0 | none (B whole, 1 E* tests) | caught |
| 131 | `workorder/store.py` · `record_poll` · f | the card lock (FOR UPDATE) dropped | A: 1, 20 · C: 2, 51 | 0 / 0 | B not run | **uncaught** in the modules run |
| 132 | `workorder/store.py` · `record_poll` · d | a foreign in_progress no longer starts an acknowledged card's resolve track | A: 1, 21 · B: 1, 19 | 2 / 0 | none (B whole, 1 E* tests) | caught |
| 133 | `workorder/store.py` · `record_poll` · d | a foreign close no longer walks the resolve track | A: 1, 21 · B: 1, 19 | 2 / 1 | 1 in `test_living_loop` (first red module; B stops there) | caught |
| 134 | `workorder/store.py` · `record_poll` · c | a foreign close lands status_synced (the projection never closes) | A: 1, 20 · B: 1, 18 | 6 / 1 | 1 in `test_living_loop` (first red module; B stops there) | caught |
| 135 | `workorder/store.py` · `_already_recorded` · c | a change of assignee read as unchanged | A: 1, 21 | 1 / 0 | B not run | caught |
| 136 | `workorder/store.py` · `_already_recorded` · c | every answer after the first read as unchanged (wo/status ignored) | A: 1, 21 | 4 / 0 | B not run | caught |
| 137 | `workorder/store.py` · `_seal_conflict` · d | the conflict seal skipped | A: 1, 21 | 3 / 0 | none (no E* test runs it) | caught |
| 138 | `workorder/store.py` · `_seal_conflict` · c | the conflict seal names a different tracker label | A: 1, 20 | 0 / 0 | none (no E* test runs it) | **uncaught** in the modules run |
| 139 | `workorder/store.py` · `record_manual_entry` · b | a manual their_ref that is not a name accepted | A: 1, 20 | 2 / 0 | none (no E* test runs it) | caught |
| 140 | `workorder/store.py` · `record_manual_entry` · b | a manual actor_ref that is not a name accepted | A: 1, 21 | 1 / 0 | none (no E* test runs it) | caught |
| 141 | `workorder/store.py` · `record_manual_entry` · c | the row not marked manually_entered | A: 1, 20 | 5 / 0 | none (no E* test runs it) | caught |
| 142 | `workorder/store.py` · `record_manual_entry` · b | a manual entry outside push_failed passes silently | A: 1, 21 | 1 / 0 | none (no E* test runs it) | caught |
| 143 | `workorder/store.py` · `record_manual_entry` · c | the manual link seal does not say it was manual | A: 1, 22 | 1 / 0 | none (no E* test runs it) | caught |
| 144 | `workorder/store.py` · `abandon_draft` · c | a pushed row can no longer be abandoned | A: 1, 21 | 1 / 0 | none (no E* test runs it) | caught |
| 145 | `workorder/store.py` · `abandon_draft` · c | an abandonment not marked on the row | A: 1, 22 | 4 / 0 | none (no E* test runs it) | caught |
| 146 | `workorder/store.py` · `abandon_draft` · b | abandoning a crossed row passes silently | A: 1, 21 | 2 / 0 | none (no E* test runs it) | caught |
| 147 | `workorder/store.py` · `abandon_draft` · c | the abandonment seal does not say abandoned | A: 1, 20 | 1 / 0 | none (no E* test runs it) | caught |
| 148 | `workorder/store.py` · `close_work_order` · b | an untyped close cause accepted | A: 1, 21 · B: 1, 18 | 1 / 0 | none (B whole, 1 E* tests) | caught |
| 149 | `workorder/store.py` · `close_work_order` · c | a RELEASE close walks the resolve track too | A: 1, 21 | 1 / 0 | B not run | caught |
| 150 | `workorder/store.py` · `close_work_order` · d | a DONE close no longer walks the resolve track | A: 1, 20 | 1 / 0 | B not run | caught |
| 151 | `workorder/store.py` · `close_work_order` · b | a blank human actor accepted | A: 1, 20 · C: 1, 19 | 0 / 0 | B not run | **uncaught** in the modules run |
| 152 | `workorder/store.py` · `close_work_order` · c | a synced work order can no longer be closed | A: 1, 20 | 2 / 0 | B not run | caught |
| 153 | `workorder/store.py` · `close_work_order` · c | a human close sealed as the store's system job | A: 1, 20 | 1 / 0 | B not run | caught |
| 154 | `workorder/store.py` · `close_work_order` · f | the card lock (FOR UPDATE) dropped | A: 1, 21 · C: 1, 20 | 0 / 0 | B not run | **uncaught** in the modules run |
| 155 | `workorder/store.py` · `OwnStore.create` · b | the own store accepts a foreign contract version | A: 1, 21 · C: 6, 141 | 0 / 0 | B not run | **uncaught** in the modules run |
| 156 | `workorder/store.py` · `OwnStore.create` · b | a key the lease never admitted answered as Created | A: 1, 22 · C: 6, 124 | 0 / 0 | B not run | **uncaught** in the modules run |
| 157 | `workorder/store.py` · `OwnStore.poll` · c | the own store answers in its own row vocabulary (untranslated) | A: 1, 20 | 1 / 0 | none (no E* test runs it) | caught |
| 158 | `workorder/store.py` · `OwnStore.poll` · b | an uncrossed row answered as in_progress | A: 1, 21 | 1 / 0 | none (no E* test runs it) | caught |
| 159 | `workorder/store.py` · `manual_entry_packet` · b | the manual packet offered for a linked work order | A: 1, 20 | 1 / 0 | none (no E* test runs it) | caught |
| 160 | `workorder/store.py` · `manual_entry_packet` · c | the manual packet composed without the shield (raw route payload) | A: 1, 20 | 1 / 0 | none (no E* test runs it) | caught |
| 161 | `workorder/stub.py` · `StubbedVendor.create` · c | the stub fabricates a vendor id (Created) | A: 1, 20 | 14 / 0 | none (no E* test runs it) | caught |
| 162 | `workorder/stub.py` · `StubbedVendor.create` · b | the stub accepts a foreign contract version | A: 1, 20 | 1 / 0 | none (no E* test runs it) | caught |
| 163 | `workorder/stub.py` · `StubbedVendor.create` · d | the refusal no longer records what would have crossed | A: 1, 20 | 1 / 0 | none (no E* test runs it) | caught |
| 164 | `workorder/stub.py` · `StubbedVendor.poll` · b | the stub answers a poll with a fabricated status | A: 1, 20 | 1 / 0 | none (no E* test runs it) | caught |
| 165 | `workorder/contract.py` · `record_poll` · c | FOREIGN_STATUS loses 'merged' (a vendor's merged status becomes unreadable) | A: 1, 20 · B: 1, 19 | 4 / 0 | none (B whole, 1 E* tests) | caught |
| 166 | `workorder/contract.py` · `record_poll` · c | POLLABLE_STATES loses status_synced (a synced order can no longer be polled) | A: 1, 20 | 5 / 0 | B not run | caught |
| 167 | `workorder/contract.py` · `record_poll` · c | DIVERGENT_STATUS loses 'merged' (a merge syncs instead of conflicting) | A: 1, 21 | 2 / 0 | B not run | caught |
| 168 | `workorder/contract.py` · `<const:POLL_OUTCOMES>` · c | POLL_OUTCOMES loses 'unchanged' (a declaration no product code reads) | A: 1, 20 | 1 / 0 | none (no E* test runs it) | caught |
| 169 | `workorder/contract.py` · `<const:CONFLICT_MATRIX>` · c | CONFLICT_MATRIX gives impact to THEIRS (a declaration no product code reads) | A: 1, 20 | 1 / 0 | none (no E* test runs it) | caught |
| 170 | `workorder/contract.py` · `compose_packet` · c | UNCOMPOSABLE_V1 forgets affected_people (the packet stops stating a gap) | A: 1, 20 · C: 6, 127 | 0 / 0 | B not run | **uncaught** in the modules run |
| 171 | `workorder/contract.py` · `idempotency_key` · c | CONTRACT_VERSION bumped to v2 (both halves move together) | A: 1, 21 · C: 6, 127 | 0 / 0 | B not run | **uncaught** in the modules run |
| 172 | `workorder/store.py` · `close_work_order` · c | CLOSE_CAUSES loses 'released' | A: 1, 21 · B: 1, 18 | 7 / 1 | 1 in `test_console_dispatch` (first red module; B stops there) | caught |
| 173 | `route/resolve.py` · `_clocks` · c | the ungoverned SLA floor loosened (30 -> 300 minutes) | A: 3, 90 | 1 / 0 | B not run | caught |
| 174 | `route/resolve.py` · `resolve` · c | resolve() grows a parameter a model's output could enter by | A: 3, 107 | 1 / 0 | B not run | caught |
| 175 | `route/resolve.py` · `<const:resolve-imports>` · c | the routing module imports a network client | A: 1, 59 | 1 / 0 | none (no E* test runs it) | caught |
| 176 | `workorder/contract.py` · `idempotency_key` · c | the key is no longer a pure function of its inputs (a per-call nonce rides it) | A: 1, 24 · B: 2, 51 | 6 / 0 | none (B whole, 5 E* tests) | caught |
| 177 | `workorder/contract.py` · `idempotency_key` · c | the key carries a monotonic per-call nonce (time.monotonic_ns) | A: 1, 28 · B: 2, 59 | 7 / 0 | none (B whole, 5 E* tests) | caught |

## Could not measure

- **Per-σ flakiness:** each σ ran once per module. The baselines were green twice (before and after), but a σ's red was not re-run.
- **Phase B is partial by design.**
  - It runs only the named-E\* tests whose trace runs the sabotaged function (inventory §6b step 3), and it stops at the first red E\* module. So "E\* red on σ" means **at least** those tests.
  - It ran only when a non-carved G2 test reddened. For σ that reddened only carved tests, the carved tests' "table alone" reading is not determined (13 carved tests, §2.1); the carve decides them.
- **Other groups' tests on caught σ:** the covering modules outside G2 ran only in C, and only for σ that reddened no G2 test. The shared ledger (§2.6) is partial.
- **SQL is not traced and I wrote no SQL σ** (G6 owns them). Tests whose subject is a database law are UNDECIDED or waiting (§4).
- **Concurrency:** the dropped locks (σ 030, 131, 154) were run against the existing tests only. σ 030 was caught in C2 by `test_console_holds::Holds.test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track`. No new concurrent probe was written; that would be making, not measuring.
- **"At least one σ per assertion class per test"** (§8.2) was not checked mechanically per test. Tests that no σ reaches are named, with the reason, in §2.1, §3 and §4.
- **Local conditions:** Python 3.14.3 (CI uses 3.12). Other workers' containers ran beside mine; the after-baseline wall (970.2 s) exceeds the before-baseline (811.1 s) for that reason, not because of any failure.
- **The named E\* list** is used as read; my rule cross-check (§0) disagrees on 52 names for reasons I attribute to my own approximations. That attribution is not established further.
- **Tokens:** not measured; no counter I could read reports them.

## Cost

- **Agents:** this worker only; none spawned.
- **Local compute** (serial, one container): trace 2,631 s; baselines 811.1 s + 970.2 s; σ runs 20,350.8 s; C2 3,255.9 s; σ 177 87.0 s. **About 7.8 h in all.**
- **Wall-clock** from 02:48Z to about 11:55Z on 2026-09-25 (`date -u`). That includes two harness usage-limit stops, with the driver running through them, and two stops of my own to lower the C cap.
- **Not delegated:** nothing was delegable (the brief forbids spawning).
