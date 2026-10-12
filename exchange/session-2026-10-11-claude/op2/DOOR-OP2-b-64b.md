*Saved verbatim by the orchestrating hand from worker 4997's structured hand-back through the Workflow runner (DOOR-OP2-b, the ruling-64(b) vantage; run wf_0970af78-53a, agent a4fd2a76d5012b5ac; the harness refuses sub-agent report writes); extracted from the run's journal by scratchpad/wfreport.py at 16:41 IST, 2026-10-11. Disclosure: the text below is the agent's own 'report' field; nothing added or removed. Served model per its transcript: claude-opus-5-5.*

# DOOR 4997: ruling 64(b), third vantage over OP-2 road A (`claude/op2-bind-4977` at `cd6d23a80` over `main` `a2eed0dfb`)

*Door 4997 (Opus 5.5), report-only. I built none of this. Clock: `date`, IST. Work ran from 16:14:31 to 16:33:26 on 2026-10-11.*

**What I was asked.** Does the unit remove, weaken or silently change any existing check? Can the seat binding be bypassed?

**What I read.**
- The maker's report (a claim): `exchange/session-2026-10-11-claude/op2/M-OP2-road-a-report.md`.
- `exchange/THE_HANDOFF.md` §8 and §8.8.
- The full diff `a2eed0dfb..cd6d23a80`: 11 files, +212 −41, two commits (`131a56ae7` and `cd6d23a80`).
- Line by line: `console_api.py` (the route and `AckIn`), `paging.py` (`sweep_pages`, `_page`, `acknowledge_page`), `api/session.py` (`WitnessedOperator`, `_SEAT_SELECT`, `_resolve_operator`, `require_operator`, `mint_token`), migrations 0092, 0099 and 0120, the `oncall_contacts`/`acked_by` sites in 0127, `worker.py` (`organ`, the page organ, `_log_beat`), `triage/handoff.py`'s page pass, `tools/stranger.py::check_source`, `stranger_capture.digest`, the J-2.unavailable row of the capability ledger, and ruling 248 (`exchange/RULINGS_2026-10-11.md:57`).
- I did **not** read `DOOR-OP2-c-ruling123.md`, another door's report that appeared beside the maker's at 16:31. That keeps this vantage independent.

**What I ran.**
- Four modules on the subject worktree's own bytes, one per shell call, as worker 4997.
- An AST enumeration and a text enumeration, both main → tip.
- Two sabotages and eight bypass drives, in a scratch `git archive` export of `cd6d23a80`. The walled directories were removed from the export unopened; a `find` for them afterwards counted **0**.
- Nothing was written in the subject worktree. Nothing was fetched, committed or pushed.

**Before and after.**

| | before (16:14:31) | after (16:32:36 / 16:33:26) |
|---|---|---|
| subject `git status --porcelain \| wc -l` | `0` | `0` |
| subject HEAD | `cd6d23a80893178667acbf33be5b69757ef103f4` | `cd6d23a80893178667acbf33be5b69757ef103f4` (branch `claude/op2-bind-4977`) |
| containers whose name carries 4997 (`docker ps -a --format '{{.Names}}' \| grep -c 4997`) | `0` | `0` (I removed `spine-intake-test-pg-4997` with `docker rm -f -v`; `rm exit=0`) |
| scratch `/private/tmp/claude-501/4997/` | created | deleted (`ls: … No such file or directory`) |

Docker daemon: `29.8.2 mem=16482107392`, which agrees with the 15.8 GiB you set.

**My own slips, disclosed.**
- Twice I put a `cd` inside a command chain: once in scratch, when exporting `Dispatch.test.tsx`, and once in the subject worktree, for my first `test_paging` run.
- That second run was piped into `tail`, which hid its exit status (the E-2 class).
- I re-ran `test_paging` through a runner that does `os.chdir` with no shell `cd`, and printed the status: `Ran 14 tests` `OK` `exit=0`. Every later run used that runner.
- One `git grep | head` also masked grep's status. I re-ran it bare: `git grep exit=1`, meaning no matches.

**Interpreter.** The warnings show the user site path `.../Library/Python/3.14/...`; I did not print `python3 --version`. CI installs 3.12, so this is not the same oracle.

## Mandate (1): every check, main → tip

**Definition.** A "check" is every `ast.Call` whose callee name (attribute or bare name) starts with `assert` or `fail`, found anywhere inside a `def` whose name starts with `test`. Every other `def` counts as a helper and is tallied separately. Each function is keyed by `Class.function`. Calls are compared as a multiset of `ast.unparse` strings, `git show a2eed0dfb:` against `git show cd6d23a80:`. The script ran with `python3 -I`.

| module | `def test*` main→tip | calls main→tip | calls removed | calls added | helpers (fns/calls) main→tip | helper calls changed |
|---|---|---|---|---|---|---|
| test_console_dispatch | 23→23 | 169→169 | 0 | 0 | 15/4 → 15/4 | 0 |
| test_governed_handoff | 91→91 | 719→719 | 0 | 0 | 92/79 → 92/79 | 1 replaced |
| test_journey_2_operator_accepts | 1→1 | 95→98 | 2 | 5 (2 replacements + 3 new) | 7/1 → 7/1 | 0 |
| test_overlay_release | 11→11 | 69→69 | 0 | 0 | 10/2 → 10/2 | 0 |
| test_paging | 12→14 | 53→60 | 0 | 7 (3 in `test_m_…`, 4 in `test_n_…`) | 7/0 → 7/0 | 0 |

No test function was removed in any of the five modules (`tests removed: []` in each).

**The three changed base assertions the maker names.** Each holds the same or a stronger meaning.

1. **Journey 2: `answered.json()` equality.**
   - Main: `self.assertEqual(answered.json(), {'page_id': page['page_id'], 'acknowledged_by': DISPATCHER})`.
   - Tip: the same call with `ONCALL`.
   - Still an exact dict equality, so the strength is the same. What the answer means is inverted on purpose: the ruled seat now answers.
   - The leg is stronger overall. Before it, the dispatcher's own POST must be `403`, the row must read `(None, None)`, and the staged `page.acknowledged` count for that page must be `0`. Those are the three new calls: `self.assertEqual(not_mine.status_code, 403, not_mine.text)`, `self.assertEqual(cur.fetchone(), (None, None), 'a seat the page does not name answered it')` and `self.assertEqual(cur.fetchone()[0], 0, 'a refused answer staged a seal')`.
   - The second-answer `409` is unchanged. It is now made by the seat that answered, as it was on main by the dispatcher who answered there.
2. **Journey 2: the sealed-act list.**
   - `('A', 'page.acknowledged', *seat)` becomes `('A', 'page.acknowledged', 'human', ONCALL)`, where `seat = ("human", DISPATCHER)` (journey 2, tip line 800).
   - The tuple keeps the same shape, and the list is still compared by exact equality of `sorted([...])`. Exactly-once and the actor's name are both still held. Same strength.
3. **test_governed_handoff: the opt-in acceptance.**
   - In `GovernedHandoffCutBFinalCases.acceptance_real_thirty_minute_page_deadline_seals_stale_exactly_once` (a non-`test*` name, so my enumeration lists it as a helper), `contact_ref='fictional-clock-oncall'` becomes `'dean-rivera'` inside `self.assertEqual(_page(...), 1)`.
   - The on-call row in the same function moves to `'dean-rivera'` too, so the acceptance's exact sweep-output equality is not quietly given a new `unconfigured` key. Same assertion, same strength.
   - I did not run it (see Could not verify).

**The other governed_handoff edits** are two call sites outside any assertion, at tip lines 1447 and 2424. `acknowledge_page(..., actor_ref='dean-rivera')` becomes `actor_ref=current` (the contact the page was sent to) and `actor_ref=page['contact_ref']`. No assertion moved there.

**`web/src/console/Dispatch.test.tsx`, by text.** Definition: lines containing `expect(`, trimmed, compared as a multiset.
- Main 93 lines, tip 96. **Removed 0. Added 3**, verbatim:
  - `expect(holds).toHaveLength(0)`
  - `expect(container.textContent).toContain('oncall-night')`
  - `expect(container.textContent).toContain('escalation_task')`
- `it(` blocks go from 24 to 25. The one new block is `'a seat the page does NOT name is offered no page hold — the row '`.
- **The meaning of existing lines did change, through the fixture.** The default body of `withActs` now addresses its page to `SEAT.handle`. There are six pre-existing page-hold lookups (tip lines 259, 271, 446, 457, 475, 493; 6 on main by the same grep). On main their page was addressed to `oncall-night` and held by `dean-rivera`, so they witnessed "any seat may answer". Now they witness "the addressed seat may answer". The new block pins the negation for another seat. This follows ruling 248, and the "any seat" property is replaced by its refusal rather than silently lost.
- The `detail` constant in the 409 test follows the store's new sentence. It is not an `expect(` line.

## Mandate (2): the store backstop's only witness

**The witness:** `packages/spine/tests/test_paging.py::PageLane::test_m_a_page_answered_under_another_name_writes_nothing`.

**The sabotage, in the export.** In `paging.py` I removed `AND contact_ref = %s` from the ack UPDATE (tip line 331) and its fourth parameter (line 333). `diff` showed exactly those two lines.

| module under the store sabotage | verbatim result | exit |
|---|---|---|
| test_paging | `FAIL: test_m_a_page_answered_under_another_name_writes_nothing` · `AssertionError: ValueError not raised` · `Ran 14 tests in 20.291s` · `FAILED (failures=1)` | 1 |
| test_journey_2_operator_accepts | `Ran 1 test in 24.948s` · `OK` | 0 |
| test_console_dispatch | `Ran 23 tests in 21.048s` · `OK` | 0 |

So, of the modules I ran, `test_m_…` is the only refusal of this sabotage. That agrees with the maker's line "while journey 2 stays `OK`".

By grep, only `console_api.py:2919` calls `acknowledge_page` in production. Only `paging.py` writes `acked_at`/`acked_by` (`git grep` over packages and migrations). The route's own 403 sits in front of the store, so no end-to-end path can reach the backstop. That is why only an isolated witness can see it, and it is the doctrine's condition for that witness to have signal.

**The route sabotage, in the export.** I replaced `if row[0] != operator.handle:` (tip line 2911) with `if False:`.
- Journey 2: `AssertionError: 409 != 403 : {"detail":"no UNACKED page '…' in this campus — it may be already acknowledged, addressed to another seat, or not exist. Nothing was written"}`, exit 1. This matches the maker's claim.
- The other seat still gets 409, not 200. The binding holds on the backstop alone.

Both files were restored afterwards and compared byte-equal to `cd6d23a80` (`paging cmp=0`, `console_api cmp=0`).

## Mandate (3): bypass drives, in the scratch export with a database

The drives lived in a scratch module, `door4997_drive.py`, in the export only. It borrowed `test_console_dispatch`'s and `test_paging`'s fixtures. Run 16:25:28–16:26:11: `Ran 8 tests in 42.899s` `OK` `exit=0`. Verbatim prints:

- **The race, two seats at once.** Two threads behind a barrier, each with its own TestClient and cookie: the addressed seat `dean-rivera` and another seat, `facilities-day`.
  `[drive-1] rounds=12 (owner,other) status tally: {(200, 403): 12}`
  Every round: `acked_by` = `dean-rivera`, exactly one `page.acknowledged` staged, actor `{"type":"human","ref":"dean-rivera"}`.
- **The race, the addressed seat twice.**
  `[drive-2] rounds=12 sorted status tally: {(200, 409): 12}`, one seal each round.
- **The race at the store.** Two connections calling `acknowledge_page` at once, as `dean-rivera` and as `facilities-day`.
  `[drive-3] rounds=12 (HANDLE,OTHER) store tally: {('ok', 'ValueError'): 12}`
- **The body, the query and the headers.**
  `[drive-4] (probe, status): [('acknowledged_by', 422), ('actor_ref', 422), ('handle', 422), ('by', 422), ('operator', 422), ('query', 403), ('header', 403), ('owner+query', 200)]`
  - After every refused probe the row stayed `(None, None)` with zero seals.
  - The addressed seat posting `?actor_ref=facilities-day` got `acknowledged_by` = `dean-rivera`, the row says `dean-rivera`, and the seal's actor is `dean-rivera`.
- **Where `actor_ref` comes from: the session, never the body.**
  `[drive-5] route params=['page_id', 'body', 'operator'] AckIn fields={} actor_ref kwarg=['operator.handle'] require_operator params=['session']`
  - `AckIn` is `extra="forbid"` (`console_api.py:2844`).
  - The only `actor_ref` passed to `acknowledge_page` is `operator.handle` (`console_api.py:2921`).
  - `operator` comes from `require_operator` (`api/session.py:530`), whose only parameter is the signed cookie. It resolves through `_SEAT_SELECT`, which filters `o.tenant_id = %s AND o.active`, and a `tid` other than `SPINE_TENANT_ID` is refused first.
- **The same handle on a different operator record.**
  `[drive-6] duplicate handle refused by constraint=operators_one_handle_per_tenant; rival same-handle record: rival-tid token=401, rival-id under this tid=401, login with rival pw=401; nothing written`
  - The model does not allow two records with one handle on one campus (`0092_the_seat_gets_a_witnessed_name.sql:58`, `UNIQUE (tenant_id, handle)`).
  - A rival campus may hold a `dean-rivera` record. Its token, its id re-signed under this campus's `tid`, and the login with its password were each refused 401, and nothing was written.
- **A seat that has left.**
  `[drive-7] a left seat's live cookie on its own page: 401; nothing written`
- **The sweep's unconfigured path.** The contact was set to a string no operator holds.
  `[drive-8] 5 after-hours beats: unconfigured=oncall_contact_seat in 5/5; pages for the subject=1; business-hours beat: unconfigured='oncall_contact_seat' reason='window_open'; after deadline, 5 beats: stale seals for the page=1, page.sent for the subject=1, stale_pages per beat=[1, 0, 0, 0, 0]; store answers by seated names: [('night-warden-imani', 'ValueError'), ('day-desk-omar', 'ValueError')]; store answer by the bare contact string: acked_by='door4997-unbound-oncall'; next breach: pages_sent=1 unconfigured='oncall_contact_seat' pages for it=1`
  - **Answer:** the sweep never re-pages a subject. The `page_one_per_subject` unique holds, and the stale arm seals once (`cascade: none_configured`).
  - But it does page **every new subject** to the unbound contact, without end, until the campus fixes it. It says `oncall_contact_seat` in its counts on every beat in which the page organ runs, business hours included, because the check sits above the window gate (`paging.py:164-174`).
  - No seat can answer those pages. Only a direct store call that passes the bare contact string can, and there is no such production caller.

**Do the drives bite?** I re-ran them under the sabotages (export only; both files restored after).
- **Route check dropped:** drive-1 `AssertionError: 409 != 403 : [200, 409]` and drive-4 `AssertionError: 409 != 403 : …`, exit 1. The store still refused.
- **Route check and store backstop both dropped:** exit 1, with:
  - drive-4: `AssertionError: 200 != 403 : {"page_id":"…","acknowledged_by":"facilities-day"}` (the bypass, made visible);
  - drive-3: `AssertionError: Lists differ: ['ValueError', 'ok'] != ['ok', 'ValueError']` (the other name won a store race at least once, which is evidence the threads really interleave);
  - drive-1: `409 != 403 : [200, 409]`;
  - drive-8: ERROR, as expected once the store accepts any name.

**Bypass verdict.** I found no bypass of the binding.
- The identity comes only from the signed session and the live directory row.
- The route compares the page's `contact_ref` exactly. The store repeats the same predicate inside the single UPDATE, so a change between the route's SELECT and the write cannot slip through.
- There is no production writer of `oncall_contacts` (`git grep`: only test fixtures and `db/apply_harness.py`), so a seat cannot address a page to itself.
- Nothing in production deletes or renames an operator (`git grep … 'DELETE FROM spine\.operators|UPDATE spine\.operators'` → `git grep exit=1`).

## Mandate (4): entry 32's counts, by my own definitions

Entry 32 is `exchange/CHECKER_CHANGES.md` at the tip, +17 lines, `## 32 · 2026-10-11 — OP-2: …`.

| entry 32 says | my measure (definition / command) | holds? |
|---|---|---|
| journey 2: "two base assertions change" | 2 calls removed, each replaced (the AST multiset above) | yes |
| journey 2: "three assertions added" | 98 − 95 = 3 net; 3 added calls with no counterpart on main | yes |
| test_paging: "two witnesses added", "no base assertion changed" | `def test*` 12→14 (`test_m_…`, `test_n_…`); 0 calls removed; +7 | yes |
| Dispatch.test.tsx: "one witness added" | `it(` 24→25 | yes |
| test_console_dispatch, test_overlay_release, governed_handoff: "no assertion changed by the syntax-tree count", with one argument changed in the opt-in acceptance | 0 / 0 / 0 changed in `def test*`; 1 replaced call in the acceptance function (helper-classified) | yes |
| "the three answering witnesses pass `HANDLE`" | three `_page(..., contact=HANDLE)` call sites, in **two** test functions (two in `test_the_PAGE_ack_…`, one in `test_a_SECOND_page_ack_…`) | the number of calls is right; "witnesses" is wrong (A2) |
| `tools/stranger_sources.json` +1 −1; journey 2 `d9a7c75e…` → `a7db1e33…`, "the file's sha256 at `131a56ae7`" | `git diff --numstat`: `1/1`. `shasum -a 256` of journey 2: `a2eed0dfb` `d9a7c75e87c6…`, `131a56ae7` `a7db1e33b72f…`, `cd6d23a80` `a7db1e33b72f…` (the second commit touches only `CHECKER_CHANGES.md` and the JSON) | yes |
| "the other thirteen digests, `reviewed_base` and the six required ids untouched" | JSON compared main → tip: only the journey 2 entry changed; `files` = 14 entries; `required_ids` length 6, unchanged; `reviewed_base` unchanged (`ac26388c7…`). All 14 digests recomputed with sha256 (the function `stranger_capture.digest` uses) against tip bytes: 14 match, 0 mismatch. Bound files changed by the unit: only journey 2 | yes |
| ruling 123's "five conditions" | five numbered items | yes |
| the maker's per-file table (11 rows, line counts and sha256 prefixes) | recomputed with `git diff --numstat` and `git show … \| shasum -a 256`: all 11 rows equal | yes |

**The sealed set is untouched.** The 12 `SEALED` paths in `tools/session.py` at the tip, intersected with the 11 changed paths, give the empty set.

## Mandate (5): the named modules, on the subject worktree's bytes

Each ran from the worktree through the no-`cd` runner, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4997 PYTHONPATH=<worktree> python3 -P`.

| module | result | exit | when |
|---|---|---|---|
| test_paging | `Ran 14 tests in 19.852s` `OK` | 0 | 16:17:52–16:18:12 |
| test_console_dispatch | `Ran 23 tests in 24.224s` `OK` | 0 | 16:18:19–16:18:44 |
| test_journey_2_operator_accepts | `Ran 1 test in 24.999s` `OK` | 0 | 16:18:49–16:19:15 |
| test_suite_integrity | `Ran 6 tests in 40.648s` `OK` | 0 | 16:19:19–16:20:00 |

## BLOCKING

**None.**

## Advisory

- **A1. A docstring promises a 409 that another seat no longer gets.** `test_console_dispatch.py:344` (the docstring of `test_a_SECOND_page_ack_refuses_409_with_the_STORES_own_sentence`) still says "The second operator learns a colleague (or their own earlier hand) already answered — the store's own sentence".
  - Since OP-2, a colleague (another seat) gets the route's 403, "this page is addressed to another seat…", before the store is reached. Only the addressed seat's own second try gets the 409.
  - The test body is correct (one seat, twice). Only the sentence is wrong.
- **A2. Entry 32 says "the three answering witnesses pass `HANDLE`".** Measured: three `_page(..., contact=HANDLE)` call sites in two test functions. The count is right; the noun is not.
- **A3. The maker's report says searching `web/src` for "not locked" "finds only `Ledger.tsx`".** `grep -rl 'not locked'` over the export's `web/src` printed `Ledger.test.tsx` and `Ledger.tsx`.
- **A4. A capability ledger row is now false (the maker disclosed it).** `exchange/CAPABILITY_LEDGER.md:232` (row J-2.unavailable) still says "any witnessed seat may answer a page addressed to the on-call contact (no seat binding)". The correction is owed to the records unit.
- **A5. The sweep's docstring is now stale.** `paging.py:88-89` says the return carries "a `reason`/`unconfigured` key where an arm did not run". `unconfigured: oncall_contact_seat` now appears on beats where every arm ran and pages were sent (drive-8: `pages_sent=1 unconfigured='oncall_contact_seat'`).
- **A6. One path pages an unseated contact without reporting it, and it is wider than disclosed.** `triage/handoff.py:1545` reads the same contact and pages emergency handoffs with no seat check; the maker disclosed that pass.
  - The case not disclosed: with no calendar-window seam, `worker.py:1836` skips the page organ whole (`organ()` returns `{"unconfigured": seam_name}` at `worker.py:1733-1735`).
  - The handoff organ still pages the unseated contact, and then no part of the beat says `oncall_contact_seat`.
  - Under ruling 248 this is a residual, not a defect of the binding. Ruling 248 assigns the backup re-page to EM-3.
- **A7. Pages addressed to a seat that leaves, or sent before a contact change, cannot be answered by anyone.**
  - The sweep's seat check reads only the *current* contact (`paging.py:164-174`), not the `contact_ref` on open pages. Such a page waits until its single stale seal (`cascade: none_configured`, drive-8).
  - This is road A as ruled ("A now, with C built inside EM-3"). It is named here so EM-3's brief carries it.
- **A8. The binding is a string match in the application, not a database rule.**
  - `pages.contact_ref` and `oncall_contacts.contact_ref` are free text with no foreign key to `operators(tenant_id, handle)` (0120). No trigger stops an `operators` row being deleted or its handle renamed (`git grep` over migrations found only 0092's tenant policy on `spine.operators`), and 0127's page trigger checks only that `acked_by` is visible text.
  - Today only institutional database acts could exploit this; no production code path does. The maker disclosed "No migration".
- **A9. Another seat sees no act and no sentence.** For a seat the page does not name, the screen renders nothing in the act slot (`Dispatch.tsx`, `if (p.contact_ref !== seat.handle) return null`). The row still names the paged contact (`Dispatch.tsx:669`). Whether to add a sentence is the hand's call, as the maker says, because it would be a new rendered string under the panel-sentences guard.

## Could not verify

- **The web suite.** I did not run `npm --prefix web test`; it is not among the modules named for me. The maker's `Tests  372 passed (372)` and its red-first line for `Dispatch.test.tsx` are unreproduced. The screen change is verified by reading only.
- **Modules the maker reports green that I did not run:** `test_governed_handoff` (maker: `Ran 91 tests in 624.958s` OK), `test_overlay_release`, `test_tenancy_guard`, `test_console_panel_sentences`, and `tools/archmap.py --check`.
- **The opt-in 30-minute acceptance.** Not run. The maker says it is owed again because `paging.py` changed, and I agree it is owed.
- **The store sabotage in two more modules.** I ran it only on test_paging, journey 2 and test_console_dispatch. For `test_governed_handoff` and `test_overlay_release` my claim that neither can refuse it rests on reading: every direct store call there passes the page's own contact (tip lines 1447 and 2424), and overlay release answers as the addressed seat at leg 7. That is not a run.
- **The maker's red-first lines** (`200 != 403`, `ValueError not raised`, `None != 'oncall_contact_seat'`) belong to the state before its code. I reproduced the sabotage reds instead, not the pre-code reds.
- **The maker's `check_source()` calls** (the refusal at 15:22:56 and the `PASS` at 15:39:46) are not reproduced as calls. I reproduced their substance instead: all 14 digests recomputed against tip bytes, plus the unchanged `required_ids` list.
- **Interleaving in the route-level race (drive-1).** Real interleaving is shown only at the store (drive-3 under both sabotages: the other name won at least once). Under both sabotages drive-1 failed in a round the owner won, so interleaving there is not separately established. With the binding in place the order cannot change the result, because both the route and the store refuse the other seat.
- **Python version.** I did not print the interpreter version (the warnings show a 3.14 user site path). CI runs 3.12, so this is not the same oracle.

SAFE