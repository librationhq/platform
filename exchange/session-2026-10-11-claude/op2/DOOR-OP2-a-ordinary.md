*Saved verbatim by the orchestrating hand from worker 4996's structured hand-back through the Workflow runner (DOOR-OP2-a, the ordinary door; run wf_0970af78-53a, agent a701bd4c1000ba8c9; the harness refuses sub-agent report writes); extracted from the run's journal by scratchpad/wfreport.py at 16:45 IST, 2026-10-11. Disclosure: the text below is the agent's own 'report' field; nothing added or removed. Served model per its transcript: claude-opus-5-5.*

# DOOR 4996 — ordinary door over OP-2 road A (ruling 248), branch `claude/op2-bind-4977` at `cd6d23a80`

Door 4996 (worker id 4996, Opus 5.5). I built none of this. Report-only: I edited nothing in the subject worktree, made no commit, pushed nothing, fetched nothing, and opened no pull request. Started at 16:14:32 IST and finished at 16:44:03 IST on 2026-10-11 (both read with `date`).

## What I read, what I ran, and the state before and after

**State before and after (each count names its command):**
- Subject porcelain lines (`git -C …/op2-bind-4977 status --porcelain | wc -l`): **0 before** (16:14) and **0 after** (16:43). Mid-run, `status --porcelain --ignored` also printed nothing.
- HEAD before: `cd6d23a80 op2: re-bind journey 2 in the named replay; register entry 32`, with parent `131a56ae7`, then `a2eed0dfb`. HEAD after (`rev-parse HEAD`): `cd6d23a80893178667acbf33be5b69757ef103f4`. Unchanged.
- Containers whose name carries 4996 (`docker ps -a --filter name=4996 --format '{{.Names}}' | wc -l`): **0 before, 0 after.** None leaked: the governed-handoff class's `addClassCleanup(db_util.stop_db)` removed `spine-intake-test-pg-4996` at the end. I touched no other worker's container.
- Docker (`docker info`): server 29.8.2, MemTotal 16482107392 bytes (about 15.35 GiB as the VM reports it), 10 CPUs.
- Scratch was `/private/tmp/claude-501/4996/`, the location the brief names. It held a `git archive` export of `cd6d23a80` that excluded the walled paths by pathspec (`':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env' ':!.env'`). A name-only `find` for walled paths in the export counted **0**. The scratch directory was deleted at 16:44, and `ls` confirms it is gone.

**What I read:**
- the maker's report (a claim);
- ruling 248 (`exchange/RULINGS_2026-10-11.md:57`);
- the plan, `INV-E-op2-plan.md` §B–§F;
- ruling 147 (`exchange/RULINGS_2026-09-30.md:174`), ruling 123 (:15), and rulings 201 (:470) and 235 (`RULINGS_2026-10-11.md:5`);
- the whole diff, `a2eed0dfb..cd6d23a80`: 11 files, 212 insertions and 41 deletions by `git diff --stat`;
- `exchange/THE_HANDOFF.md` §8.

**Mandate (1): the diff, whole.** It matches the maker's file table:
- **Line counts:** `git diff --numstat` gives the same added/removed counts as the maker's table for all 11 files.
- **Hashes:** `shasum -a 256` of all 11 files at the tip matches all 11 of the maker's 16-hex prefixes.
- **No migration:** no `db/migrations` path is in the diff.
- **Product code:**
  - `console_api.py:2905-2917` reads `contact_ref`. A missing page is still the flat 404. If `row[0] != operator.handle` (:2911), the route raises 403 before `acknowledge_page` is called. The store call still passes `actor_ref=operator.handle`.
  - `paging.py:331`: the UPDATE gains `AND contact_ref = %s` (the parameter is `actor_ref`). :337-339 is the new store sentence.
  - `paging.py:164-174`: the sweep looks up `spine.operators … AND handle = %s AND active` and sets `out["unconfigured"] = "oncall_contact_seat"`. It does not return, so the arms still send.
- **The only writer:** `paging.py:329` is the only non-test writer of `acked_at`/`acked_by` (`git grep 'acked_by\s*=\|SET acked_at\|acked_at = now'` over packages and db, tests excluded, prints that one line). The store predicate therefore covers every product path.
- **No reader breaks:** no product code reads an organ's `unconfigured` key. `worker._log_beat` (`worker.py:2287-2289`) keeps a page dict that has counts in it, so the new key is logged every beat, as the code comment says.

**Mandate (2): driven against a real database.** I wrote a scratch driver that borrows the subject's own fixtures (`test_console_dispatch.Dispatch`, `test_paging.PageLane`) and ran it against the export, worker 4996. Verbatim output:
- `DRIVE-1 other seat -> 403 {'detail': 'this page is addressed to another seat; only the seat it names can answer it. Nothing was written'}`
- `DRIVE-1 snapshot equal before/after (row, staged, events, pages): True (0, 0, (2, 0)) (0, 0, (2, 0))`. The snapshot is the page's whole row as `to_jsonb`, plus the campus's event_staging count, its events count, and its pages count with the acked count. No row changed.
- `DRIVE-2 addressed seat -> 200 {… 'acknowledged_by': 'dean-rivera'} row: dean-rivera staged actor: [{'ref': 'dean-rivera', 'type': 'human'}]`
- `DRIVE-3 answered page, addressed seat -> 409 {'detail': "no UNACKED page '…' in this campus — it may be already acknowledged, addressed to another seat, or not exist. Nothing was written"} unchanged: True`
- `DRIVE-3b answered page, another seat -> 403 {…same 403 sentence…}`. This is an ordering observation (A5).
- `DRIVE-3c the seat p_other names -> 200 {… 'acknowledged_by': 'facilities-day'}`. Positive control: a seat other than the session's usual handle answers its own page.
- `DRIVE-3d store under another name -> ValueError: no UNACKED page … addressed to another seat, or not exist. Nothing was written` and `DRIVE-3d unchanged: True`
- `DRIVE-4 contact rows moved to a non-operator: 1`, `DRIVE-4 operators rows for that contact: 0`
- `DRIVE-4 sweep (after hours) -> {'stale_pages': 0, 'pages_sent': 1, 'quarantine_pages': 0, 'high_need_pages': 0, 'unconfigured': 'oncall_contact_seat'}`
- `DRIVE-4 page rows for the task (contact_ref, acked_by): [('ghost-oncall-4996', None)]`. The page was still sent.
- `DRIVE-4 next sweep (business hours) -> {…, 'unconfigured': 'oncall_contact_seat', 'reason': 'window_open'}`. The report also appears in a beat that sends nothing.

**Sabotages.** Each was one hunk in the export, compared with `diff` against a pristine copy and restored before the next one.

| sabotage | journey 2 | test_paging | test_console_dispatch | test_overlay_release |
|---|---|---|---|---|
| S1: route seat check removed (`if row[0] != operator.handle:` → `if False:`) | **RED** `AssertionError: 409 != 403` (test line 502) | OK, 14 | OK, 23 | not run |
| S5: store backstop removed (`AND contact_ref = %s` → `AND %s::text IS NOT NULL`) | OK, 1 | **RED** `test_m_a_page_answered_under_another_name_writes_nothing`, `AssertionError: ValueError not raised` (line 390) | OK, 23 | OK, 11 |

**On the brief's sentence in (2): refuted as worded, and the maker's actual claim is confirmed.** With the route check removed, journey 2 goes red and test_paging stays green, which is the reverse of the brief's wording. The maker's "exactly one witness" claim is about the store backstop (S5). Within the four modules above, only `test_paging.test_m_…` refuses S5. It is also unreachable by construction from any end-to-end test, because the route refuses another seat with 403 before the store runs. See A1 and A8.

**Mandate (3): the screen.**
- `web/src/console/Dispatch.tsx:272` is `if (p.contact_ref !== seat.handle) return null`, inside `AckPageAct`. It comes after the `!seat` branch, which still returns `Unsigned`.
- `AckPageAct` has one render site (:675).
- The row still shows who was paged: `<span className="mono">{p.contact_ref}</span>` at :669.
- The diff's added lines in `Dispatch.tsx` are comments plus that one `return null`. No new string literal is rendered.
- `test_console_panel_sentences`: `Ran 16 tests … OK`.
- One rendered wording does move: the store's changed 409 sentence is shown whole by the quiet refusal at :294 (A3).

**Mandate (4): ruling 147.** Its words are about screens: *"Operator screens are derived from your locked law, checked by a design door that did not build them, land marked 'DRAFT, not locked', and you lock or strike them weekly from screenshots."* The question it answered was *"How are new screens designed and locked?"*, and the hand's reading is *"a derived operator screen invents no visual language and carries the mark 'DRAFT, not locked' until he locks it."* By those words, 147's DRAFT rule does **not** reach the two API refusal texts, the 403 detail and the store's `ValueError` sentence. Neither is a screen or a visual language.
- **The 403 sentence** is rendered by no screen at the tip, because the hold is withheld from every other seat.
- **The store's sentence** does reach an operator's eyes, through `Dispatch.tsx:294`. A sentence a person reads is ruling 201's subject (*"Until you seat a sentence it renders only on a fictional campus under a DRAFT mark"*), not 147's.
- **No words file on main:** `git ls-tree -r --name-only a2eed0dfb -- exchange/ | grep -i words` printed nothing, so 201's words file is not on main. This is a wording matter (A3), not a block.

**Mandate (5): entry 32, line by line against the bytes.**
- **Heading and authorship:** ruling 235 exists (`RULINGS_2026-10-11.md:5`, makers write the entry in the branch).
- **"What changed":**
  - The commit `131a56ae7` file list (`git show --stat`) is exactly the 9 product and test files named.
  - Journey 2: one operator row for ONCALL (diff +313-317). The 403, the `(None, None)` row and the 0 staged seal all appear in the diff.
  - The two before→after assertions are verbatim. My syntax-tree count over the five touched Python test modules gives: journey 2 removed-or-changed 2, added 5 (the 2 replacements plus 3 new); `test_governed_handoff` 1 changed (the `_page(… contact_ref='fictional-clock-oncall' …)` → `'dean-rivera'` argument inside `assertEqual(…, 1)`); `test_paging` 0 changed, 7 added; `test_console_dispatch` and `test_overlay_release` 0 and 0.
  - The opt-in function `acceptance_real_thirty_minute_page_deadline_seals_stale_exactly_once` exists (`test_governed_handoff.py:3143`).
  - "three answering witnesses pass HANDLE": 3 `contact=HANDLE` call sites in the diff.
  - Overlay: the on-call row is `dean-rivera`, and leg 7 asserts `acknowledged_by == "dean-rivera"` (`test_overlay_release.py:406-409`).
  - `Dispatch.test.tsx`: one `it(` added.
- **The digest:**
  - `stranger_sources.json` changes one line, the journey-2 digest `d9a7c75e87c6…` → `a7db1e33b72f…`.
  - `shasum` of journey 2 is `d9a7c75e…` on `a2eed0dfb` and `a7db1e33…` at the tip. Journey 2 is unchanged between `131a56ae7` and `cd6d23a80` (`git diff --stat 131a56ae7 cd6d23a80` shows only the register and the JSON).
  - The contract holds 14 files and 6 required ids, and `reviewed_base` is `ac26388c…`, unmoved.
  - `tools.stranger.check_source()` over the export prints `PASS 14`. With main's contract substituted (and restored, `restored: True`), it prints `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_2_operator_accepts.py`, the entry's refusal text verbatim.
- **"Why":** `db/migrations/0120_the_page_lane.sql:14` reads `page.acknowledged     (a NAMED HUMAN's act — the on-call answered)`. True.
- **Ruling 123's five conditions** match the ruling's own words: an ordinary door; a second door answering NO in writing; one digest per changed file; the refusal recorded first; a register entry, a revert path, and his digest. Conditions 1 and 2 are honestly marked owed.
- **Condition 4's times** (15:22:56 and 15:39:46 IST) fit the commit times (`131a56ae7` 15:39:27, `cd6d23a80` 15:40:26), but the times themselves could not be verified.
- **"Measured by the maker":** the sabotage lines are reproduced above. The red-first lines were not reproduced (see Could not verify).
- **"Disclosed":** the 30-minute acceptance is opt-in (`acceptance_…`, PR-97 at `test_governed_handoff.py:3744`/:3806) and was not run. The ledger clause is false (A4). `triage/handoff.py:1544-1549` reads `oncall_contacts` with no seat check (A6). All three are true as written.
- **Revert:** a logically sound path, not run.

**Mandate (6): modules.** Each was run alone from the subject worktree with `env -C <subject> PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4996 PYTHONPATH=<subject> python3 -P -m unittest packages.spine.tests.<module>`, no pipe:

| module | result |
|---|---|
| test_paging | `Ran 14 tests in 23.048s` OK |
| test_console_dispatch | `Ran 23 tests in 20.942s` OK |
| test_overlay_release | `Ran 11 tests in 43.419s` OK |
| test_journey_2_operator_accepts | `Ran 1 test in 23.659s` OK |
| test_tenancy_guard | `Ran 11 tests in 21.132s` OK |
| test_suite_integrity | `Ran 6 tests in 40.611s` OK |
| test_console_panel_sentences | `Ran 16 tests in 0.105s` OK |
| test_governed_handoff (background, started 16:31:37, exit code 0) | `Ran 91 tests in 718.196s` OK |

`tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. The web suite was not run, because the worktree has no `web/node_modules` (`ls` gives "No such file or directory") and I did not install.

**Mandate (7): the ledger.** `exchange/CAPABILITY_LEDGER.md:232`, row J-2.unavailable, contains *"any witnessed seat may answer a page addressed to the on-call contact (no seat binding)"*. DRIVE-1 shows that is now false. No checker binds that clause (`git grep 'seat binding\|no seat bind'` over packages, evals, tools and web/src prints nothing). This is a ledger correction owed (A4), not a block.

**Mandate (8): `non_fictional_pii`.** I ran `packages.spine.pii.non_fictional_pii` over every added line (`git diff --unified=0 a2eed0dfb cd6d23a80`, lines starting `+` but not `+++`): `added lines: 212 files: 11`, `per-line hits (file, kind): []`, `whole-block kinds: []`.

**Security reading:**
- **Cross-campus:** the 403 check runs only after the tenant-scoped existence read (`WHERE tenant_id = %s AND page_id = %s`), so a rival campus's page is still the flat 404. `test_console_dispatch`'s equality-of-details witness is green.
- **What the 403 discloses:** it names no seat and no contact.
- **Same-campus existence:** within a campus, the 403 tells a seat that a page exists, but every seat on that campus already sees all its pages on the dispatch read.
- **Races:** the store predicate closes the gap between the route's read and its act (S1 shows the backstop answering 409 and writing nothing when the route check is gone).

## BLOCKING

**None.**

## Advisory

- **A1. The brief's mandate (2) mixes up two sabotages.** This is not a finding against the subject.
  - Removing the route check reds journey 2 (`409 != 403`) and leaves test_paging green.
  - It is the store-backstop sabotage that reds `test_paging.test_m_…` while journey 2 stays green. That is the maker's "only witness" claim, and it holds within the four modules I ran (see the table above).
- **A2. The brief cites ruling 147 at `exchange/RULINGS_2026-09-30.md:15`.** Line 15 is ruling 123's heading ("## 123 · A RE-BINDING OF THE NAMED REPLAY'S SOURCE CONTRACT …"). Ruling 147 is at :174. A brief correction.
- **A3. The operator-visible refusal words changed, though no sentence was added to the screen's source.**
  - `Dispatch.tsx:294` renders the server's 409 detail whole. The store sentence gained "addressed to another seat," (`paging.py:338`).
  - Through the console route, that alternative can never be the actual cause, because the route answers another seat 403 first. On the screen it names a possibility that cannot apply.
  - This is wording for the words file under ruling 201 when WS-1 lands, not a behaviour defect.
- **A4. A ledger correction is owed.** `exchange/CAPABILITY_LEDGER.md:232` (J-2.unavailable) still says "any witnessed seat may answer a page addressed to the on-call contact (no seat binding)". DRIVE-1 refutes it at `cd6d23a80`. The maker disclosed this and left it to the records unit.
- **A5. Refusal order on an answered page.** If another seat asks for a page that is already answered, it gets 403, not 409 (DRIVE-3b).
  - This follows the plan's order (404 → 403 → 409).
  - The route docstring's "a page already answered → 409" holds only for the addressed seat. Wording.
- **A6. The disclosed residuals are confirmed.**
  - `triage/handoff.py:1544-1549` reads the on-call contact with no seat check. On a campus whose worker skips the page organ (unconfigured window, `worker.py:1836-1839`), no beat says that an emergency page's contact is unseated, and that page has no answerer.
  - The 30-minute opt-in acceptance is owed again, because `paging.py` changed. Neither the maker nor I ran it.
- **A7. A test comment overstates.** `test_paging.py:37`'s comment calls `OTHER_SEAT = "day-desk-omar"` "A seat on this campus", but no operators row is minted for it. The witness is still valid (the store does not check seat existence); the comment does not match the fixture.
- **A8. How far "the only refusal" is established.** Entry 32's claim that `test_m_…` is "the only refusal" of the store sabotage is established:
  - by measurement, over test_paging, journey 2, test_console_dispatch and test_overlay_release;
  - by construction: the only non-test caller is the route, which answers 403 first; the direct test callers in `test_governed_handoff` (:1447, :2424) pass the page's own contact.

  It was not measured over the whole suite.

## Could not verify

- **The web suite:** the `Dispatch.test.tsx` witness's red and green, its `expected [ …(1) ] to have a length of +0 but got 1` red-first, `Tests 372 passed (372)`, and a type check of `Dispatch.tsx`. There is no `web/node_modules` in the worktree, and the brief forbade installing. The maker's borrowed-`node_modules` run is not reproducible here; the two lockfiles do match by sha256 prefix (`b30a76703eeea7bf`, both files).
- **The maker's red-first lines** on the pre-change code (journey 2 `200 != 403`; test_paging `ValueError not raised` and `None != 'oncall_contact_seat'`) were not reproduced. Only the two sabotages above were driven.
- **The sweep's seat check was not sabotaged**, because the brief does not name it. That `test_n_…` bites on its removal is the maker's claim, not my measurement.
- **The `check_source()` times** 15:22:56 and 15:39:46 IST in entry 32 and the maker's report have no capture artifact. They fit the commit times but are not proven. I reproduced the refusal text and the PASS, not the times.
- **The maker's "the guard did not refuse my edit"** of `tools/stranger_sources.json` is harness-side and not observable by me.
- **The 30-minute opt-in acceptance** was not run by me (or by the maker).
- **The whole oracle and every module outside the brief's list** were not run: the full oracle is on the never-line. A grep found no exact-equality assertion on a page sweep with an unseated contact in the unrun modules that touch `oncall_contacts` or `pages_sent`. That is a reading, not a run.
- **Two procedural disclosures on my side:**
  - My first `test_paging` run (14 OK) went from the session worktree's cwd and was piped into `tail`, which hid its exit status. I re-ran it from the subject with `env -C` and no pipe, and that re-run is the record.
  - The background governed-handoff command was prefixed with `date;`.
- **The scratch location** followed the brief (`/private/tmp/claude-501/4996/`), not my standing instruction (`<session scratchpad>/4996/`). Both are per-worker directories, and it is deleted.

SAFE