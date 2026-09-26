# DOOR 4610: ruling 115 witnessed (maker 4598; row L-S4.machine-done)

Door 4610 (Opus 5.5, xhigh). I made none of this unit. I spawned no agents, wrote nothing in any worktree, touched neither main nor the branch, and used fake wires only (the local test TSA, a throwaway PostgreSQL). My captures are in `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4610/` (`drive.py`, `drive.out`, `red-main.out`, `red-sigma1.out`, `red-sigma3.out`, `sigma1.diff`, `sigma3.diff`, `runs.out`, `check_landing.out`, `archmap.out`, `status.out`).

## The tip and the bytes
- `git fetch origin claude/machine-done-witness-4598 main`, then `git rev-parse` gave `origin/claude/machine-done-witness-4598` = `360d67a96104163124a9c7a9bf75a66905439187` and `origin/main` = `df55890c781f5954432f26716b53dc9af962d1c4`. `git ls-remote origin refs/heads/claude/machine-done-witness-4598` gave the same tip.
- The throwaway worktree was `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4610`, detached at `360d67a9` (`git log --oneline -3` gave `360d67a9 feat: ruling 115 witnessed …`, then `df55890c`, then `25126e6d`). It was created at 2026-09-26T00:45:06Z and removed at the end (`git worktree remove` EXIT=0).
- `git diff --numstat df55890c HEAD`:
  - `7 1 packages/spine/tests/test_console_dispatch.py`
  - `123 0 packages/spine/tests/test_workorder.py`
  - `17 5 packages/spine/workorder/store.py`
- The same three files are measured at the tip (`grep -c ''` and `shasum -a 256 | cut -c1-16`), and they match the maker's table:
  - store: 871 lines, `3e5311257727f964`; full digest `3e5311257727f96434cb153a71f6285eaa64a33afb0f653f04adbea8085c2073`
  - test_workorder: 2832 lines, `6abfed03f60b49f7`
  - test_console_dispatch: 1176 lines, `3c8ddbe50c511d3e`

## The diff, line by line (item 1)
- **The machine branch** is `packages/spine/workorder/store.py:763-765` at the tip: `who = ({**_actor("workorder.close"), "human_asserted": False} if actor_ref is None else {"_actor": {"type": "human", "ref": actor_ref}})`.
  - `_actor` is `{"_actor": {"type": "system_job", "ref": ref}}` (`packages/spine/route/apply.py:422-423`). So `human_asserted` is a **sibling** of `_actor` at the payload's top level. It is not inside `_actor`.
  - That placement matters. The fold's shape guard `set(actor) != {"type", "ref"}` (`store/fold.py:440-443`) still passes. The fold also strips only `_actor` (`sealed = {k: v … if k != "_actor"}`, `fold.py:444-445`), so the key survives into `payload` and into the envelope that `_canonical` hashes (`fold.py:447-454`).
- **The human branch carries no key, on the committed bytes.** `git grep -n human_asserted 360d67a9… -- packages/spine/workorder/store.py` returns exactly two lines: `:738` (the docstring) and `:763` (the machine branch). `git show 360d67a9:…store.py | sed -n 763,765p` prints the human branch as `else {"_actor": {"type": "human", "ref": actor_ref}})`.
  - The automated security review's flagged shape, the key on the human branch, is **not in the committed blob**. The maker says it was its σ3 plant on disk, and the committed bytes agree with that account.
  - That shape is also refused. My own σ3 plant of it turns the console witness red (see *Red first*).
- **Nothing else in the store's sealing moved.** The hunks are three:
  - the docstring: one sentence struck, and ruling 115 appended;
  - the rename `actor` → `who` with the ponytail comment (`:760-762`);
  - `**actor` → `**who` in the `_move(... literal="workorder.closed", payload={...})` call (`:780-783`).
  - `_move`, `_seal`, the CAS states `("linked", "status_synced")`, the lock, `_walk_to_work_done` and every other `_actor(...)` site (`:208, 249, 262, 278, 443, 532, 602, 667`) are untouched.
- **No reader of the payload is disturbed.** The product readers of `workorder.closed` payloads read only named fields:
  - `assign/store.py:476-496` reads `_actor.ref`, `cause` and `_actor.type`;
  - `workorder/store.py:498-514` reads `wo_id`, `their_status` and `their_assignee`;
  - `console/ledger.py:251` lists `payload_keys` by name only.
- **Where the key travels, and whether the format admits it.**
  - `proof/export.py::export_card` (`:90-106`) exports each event's `payload` column as it is. It also exports `canonical_bytes`, the stored bytes that the fold hashed.
  - The published verifier's layer 1 rebuilds the envelope from the event's own fields, `"payload": e["payload"]` included, and refuses on any difference: `RED [canonical]` at `verifier/verify_libration_export.py:365-372`. Its header says so: "`payload` is OPAQUE here. Layer 1 BINDS it — change one byte inside it and CANONICAL fails" (`:56-58`).
  - `verifier/EXPORT_FORMAT.md:71` types `payload` as "JSON value" and calls it "the event's data, as recorded (opaque to the verifier; see *Reading a supersession*)". The CANONICAL rule (`:79-84`) puts `payload` inside the hashed envelope.
  - So the format's fields admit the key with no change. The key rides inside `canonical_bytes` → `row_hash` → the Merkle leaf → the TSA-signed checkpoint.
  - No verifier file changed (`git diff --numstat` lists three files, none under `verifier/`).

## The proof, driven by me (item 2)
`SPINE_TEST_WORKER=4610 PYTHONDONTWRITEBYTECODE=1 python3 …/4610/drive.py`, run 2026-09-26T00:48:37Z→00:48:53Z, `EXIT=0`, Python 3.14.3.

The drive does this:
- It uses one fictional campus (tenant `…000000004610`, 'Door Drive College') with one seat (`seat-door-4610-day`) and two cards.
- For each card it runs the real own-store draft, `assign_card`, then `acknowledge`.
- Card 1 gets the machine's `close_work_order(cause="done")` with no `actor_ref`. Card 2 gets `close_work_order(cause="done", actor_ref=SEAT)`.
- Then `fold_staging`; the head is read from `spine.chain_state`; a local TSA checkpoints both cards; `export_card` and `write_export` write the bundle.
- The published CLI then runs in its own process with `--ca` and `--head` pinned, and the bundle is read back.

The verbatim lines (the card and checkpoint ids are random uuid4 test ids, printed as captured):
```
fold: {'sealed': 12, 'quarantined': 0}
machine card tuple: ('active', 'work_done')
machine SEALED row: actor=(system_job, workorder.close) payload keys=['cause', 'human_asserted', 'reason', 'wo_id'] human_asserted=False
human card tuple: ('active', 'work_done')
human SEALED row: actor=(human, seat-door-4610-day) payload keys=['cause', 'reason', 'wo_id'] human_asserted='<absent>'
CLI exit status: 0
CLI stdout:
GREEN: 2 anchored card(s); all 12 events covered and verified against your CA bundle(s) (head pinned and reached)
anchored: card 8f840efd-bcfb-49b5-955e-bde2423c8d91 at 2026-09-26T00:48:53Z (checkpoint b8e95d2a-3a7a-4431-9ea5-1a940962d36d)
anchored: card 4cd1e297-1b21-4c3d-b6f7-b08aa68aa832 at 2026-09-26T00:48:53Z (checkpoint a14a70f3-9134-42ec-ab09-c5a2143b7d14)
bundle events: 12 checkpoints: 2
machine BUNDLE close seq 6: actor_type=system_job actor_ref=workorder.close cause=done human_asserted=False payload keys=['cause', 'human_asserted', 'reason', 'wo_id']
machine canonical_bytes: 'human_asserted' in canonical=True; '"human_asserted":false' in canonical=True; actor segment="actor":{"ref":"workorder.close","type":"system_job"}
human BUNDLE close seq 12: actor_type=human actor_ref=seat-door-4610-day cause=done human_asserted='<absent>' payload keys=['cause', 'reason', 'wo_id']
human canonical_bytes: 'human_asserted' in canonical=False; '"human_asserted":false' in canonical=False; actor segment="actor":{"ref":"seat-door-4610-day","type":"human"}
stop_db called; container: spine-intake-test-pg-4610
```
- The machine close's actor is `system_job` / `workorder.close`, and `"human_asserted":false` is inside the decoded `canonical_bytes` that the verifier re-derived GREEN. Both of ruling 115's clauses are carried under the proof.
- The human close names the human, and its payload and canonical bytes carry no key.
- The human close here went through the store's human branch, which is the branch the console route calls (`console_api.py:3371-3373`, `actor_ref=operator.handle`). The route itself is exercised by `test_console_dispatch` in the runs below.

## Red first (item 3)
Every plant was made in a `git archive` copy of the tip under my scratch directory, never in a worktree. Each run used `PYTHONPATH=<copy> python3 -P -m unittest …` with `SPINE_TEST_WORKER=4610`, and every traceback path names the copy.

| run | bytes | verbatim result |
|---|---|---|
| the machine-done witness, **main's store** | tip tree + `git show df55890c:packages/spine/workorder/store.py` (blob `3577086e…`, the diff's own base index) | `AssertionError: Lists differ: [('system_job', 'workorder.close', 'done', 'absent')] != [('system_job', 'workorder.close', 'done', False)]` · `: F2: the verified proof does not record that no human asserted the completion (ruling 115, clause two)` · `Ran 1 test in 16.078s` · `FAILED (failures=1)` · EXIT=1 (00:49:47Z→00:50:03Z) |
| the same witness, **σ1 (mine)**: the machine branch's actor typed `human` (`sigma1.diff`, one hunk at `:763`) | tip + σ1 | `AssertionError: Lists differ: [('human', 'workorder.close', 'done')] != [('system_job', 'workorder.close', 'done')]` · `Ran 1 test in 15.784s` · `FAILED (failures=1)` · EXIT=1, at `test_workorder.py:2281` (F1) |
| the console close witness, **σ3 (mine)**: `"human_asserted": False` added to the human branch, the security review's shape (`sigma3.diff`, one hunk at `:765`) | tip + σ3 | `AssertionError: 'human_asserted' unexpectedly found in {'cause': 'done', 'wo_id': '<a random test uuid>', 'reason': 'the opener cycles on power and by hand', 'human_asserted': False} : the proof says no human asserted a close the session's named human made` · `Ran 1 test in 15.785s` · `FAILED (failures=1)` · EXIT=1, at `test_console_dispatch.py:1156` (the new line) |
| **GREEN on the tip**: both witnesses, inside the module run below | tip | `Ran 169 tests in 106.622s` · `OK` |

- On main, F4 and F1 passed before F2 failed (F2's assertion is the last, at `:2312`). That agrees with the maker's claim that clause one already held on main.
- Under σ3, the console test's older actor assertion (`("human", HANDLE)`) passed. Only the added line bit, so that line is what catches σ3.
- I did not re-run the maker's σ1b or σ4 (see *Could not verify*).

## The runs (item 4)
`SPINE_TEST_WORKER=4610 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.test_workorder packages.spine.tests.test_console_dispatch packages.spine.tests.test_third_party_verifier packages.spine.tests.test_proof_export packages.spine.tests.test_proof_verify packages.spine.tests.test_statespec`, one process, started 2026-09-26T00:50:54Z:
```
EXIT=0 WALL=107s
Ran 169 tests in 106.622s

OK
```
- The loader's counts sum to 169: `test_workorder 76`, `test_console_dispatch 23`, `test_third_party_verifier 21`, `test_proof_export 2`, `test_proof_verify 14`, `test_statespec 33`. The new test loads by its full dotted name (`machine-done loadable 1`).
- **Container.** After the run, `spine-intake-test-pg-4610` was still standing. It was created at 00:52:18Z, inside my run, by one of the modules that call `start_db()` and never `stop_db()`: each of `test_third_party_verifier`, `test_proof_export`, `test_proof_verify` and `test_console_dispatch` has one `start_db()` and zero `stop_db()`. It was mine, and I removed it with `docker rm -f -v spine-intake-test-pg-4610` (EXIT=0). A later `docker ps -a --filter name=spine-intake-test-pg-4610` listed 0.

## The walls (item 5)
- `python3 evals/check_landing.py --base df55890c --head HEAD` → **EXIT=0**. Its status was read on its own, with no pipe. The checker resolves its repository from its own path (`REPO = os.path.dirname(...__file__)`, `:134`; `git -C REPO`). Verbatim:
  ```
  check_landing: base df55890c  head HEAD  1 commit(s)  3 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
    · fix_plan.md untouched
    · session/HANDOFF_LOG.md untouched
  • trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
    · 360d67a declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df5
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 147 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```
- `python3 tools/archmap.py --check` → **EXIT=0**, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- `git status --porcelain` in the worktree printed 0 lines, measured after all runs and before removal.
- **No migration and no schema change.** `git diff --name-only df55890c HEAD -- db/` printed 0 paths. The key is a JSON field inside an existing `payload`. The `actor_type` CHECK (`db/migrations/0002_sealed_store.sql:115`, `('human','ai_run','system_job')`) is untouched and admits `system_job`.
- **The walls.** The unit's three paths are none of the sealed twelve and none of the never-open lanes (check_landing's first check). The new fixture values are fictional: tenant `…0000000000b5` ('Machine Done College'; `git grep -c 0000000000b5 df55890c -- packages db` found 0 files at the base), seat `seat-locksmith-day`, `dispatch.rivera`. Person-data is clean by check_landing's fifth check. I opened no walled path, and none of my searches printed a line from one.
- `test_human_act_actor` pins `workorder/store.py`'s count of `ast.Constant == "human"` at 2 (`test_human_act_actor.py:286`). Measured by `ast` on both blobs: `df55890c 2`, `360d67a9 2`.

## The ledger delta (item 6)
The base row today is `exchange/CAPABILITY_LEDGER.md:153`, `L-S4.machine-done … | — |  | n/a | exchange/RULINGS_2026-09-25.md | RED`. The maker proposes AMBER.
- **Mechanism** `packages.spine.workorder.store::close_work_order`: true, and in the ledger's syntax (compare `L-S4.close`, `:127`).
- **Witnesses** by full dotted name, both true of the bytes:
  - `packages.spine.tests.test_workorder.WorkOrderTest.test_a_MACHINE_DONE_seals_system_job_and_the_VERIFIED_PROOF_says_NO_HUMAN_asserted_it` loads, fails on main at F2, and passes on the tip;
  - `packages.spine.tests.test_console_dispatch.Dispatch.test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings` exists, and its new line bites σ3.
  - In the ledger's column syntax (`tests/<module>.py::<Class>::<test>`) they are as the maker wrote them.
- **The capability text's sentences** are each true of the bytes and my captures:
  - clause one held on main and is now read from the sealed row;
  - the key is inside the canonical bytes, and the CLI verifies GREEN;
  - the console's close seals the human with no key;
  - there is no production caller of a machine done (`console_api.py:3371-3373` always passes `operator.handle`, and it is the only production import of `close_work_order`, `console_api.py:238`);
  - THEIR close states nothing;
  - the witness drives the published verifier's OpenSSL path.
- **The state: AMBER is right.** The ledger test's two rules read as follows:
  - Rule 13 (`test_capability_ledger.py:47-48`) wants a green-run line of a witness's module in the evidence.
  - Rule 14 (`:49-50`) refuses a GREEN only when **every** witness is in `HEDGED`, and `HEDGED` (`:274-281`) holds neither `tests/test_workorder.py` nor `tests/test_console_dispatch.py`.
  - So **mechanically `test_workorder` could carry a GREEN through rules 13 and 14**. The refusal is a door's reading (the test's own ceiling (a), `:132-140`).
- **That reading: the machine-done test is not in E\*.**
  - No dated append in `exchange/TESTING_DOCTRINE.md` §8 admits it.
  - Its entry is a library call (`close_work_order`) and not a public entry of §2 (there is none: no production caller).
  - It is not carved out: not a law guard, not a security refusal or privacy boundary, and not the only witness of a ratified floor (the AC-10 carve-out in `test_workorder` is a different test, inventory `:506`).
- **The console close test does not change that.** It *is* named E\* by the investigators (A1). But it witnesses only F3, not the two clauses the row claims. The capability's only witness is outside E\* and the carve-out list, so the row is AMBER.
- **Ceilings.** All three are true of the bytes: no production caller of a machine done; THEIR close carries no key (`record_poll`, `store.py:443`); the export in the witness is written by `export_card` + `write_export`, not fetched through the console's export route.
- **What is not true of the bytes** (records, advisory): the "Why AMBER" paragraph's (a) and (b). See A1 and A2.

## Figures in the maker's report against my captures (item 7)
- These match:
  - the numstat and the +147/−6 total;
  - the three line counts and sha256 prefixes, and the store's full digest;
  - the main red line, verbatim;
  - the σ1a line, verbatim (mine is σ1 on the tip's bytes, with the same assertion text);
  - the σ3 assertion text, verbatim;
  - `human_asserted` only at `store.py:738` and `:763`;
  - the check_landing output (identical apart from the base's printed width);
  - archmap;
  - the tenant `…b5` unclaimed at the base;
  - the AST count 2/2;
  - the 0002 CHECK words.
- **Not comparable:** the maker's module set (149 tests with `test_tenancy_guard` and `test_suite_integrity`) is not the brief's set. Mine is 169 tests. The run times differ, as runs do.
- **Two wordings that are not the bytes' own:** see A3 and A5.

## BLOCKING
**None.**

## Advisory
- **A1. The ledger delta's ground (a) says "Neither witness is established as E\* or carve-out". That is contradicted for the console close test by two landed investigator reports.**
  - `exchange/investigations/dispositions-G2a-INV-4541.md:862` lists it as "(named E*)".
  - `exchange/investigations/dispositions-G4b-INV-4519.md:438-442` gives "**KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); … also §5 AUTHN: 401/422/404 flat/409 and the seal's human".
  - The inventory's own §3b row prints only 4 of `test_console_dispatch`'s 18 E\* names ("+14 n.r.", `testing-inventory-INV-4507.md:382`). The membership therefore rests on those investigators' readings, which is ceiling (a) of the ledger test.
  - The AMBER stands regardless. That witness guards F3 only, and the row's two clauses rest on the `test_workorder` witness, which is outside E\*/carve-out.
  - Suggested wording for the landing: "the console close test is named E\* (G2a, G4b) and guards F3; the capability's two clauses rest on a store-entry witness outside E\* and the carve-out list".
- **A2. Ground (b)'s "The row fails GREEN on either ground alone" is not true of the bytes for (b).**
  - The ledger header's rule is "A row is not GREEN when **every** witness it names drives that path". The console close witness does not drive the verifier.
  - Rule 14 keys on `HEDGED`, and `test_workorder` is not a key there (`test_capability_ledger.py:274-281`). Nothing mechanical enforces (b).
  - (b) is a true description of a hedge on the clause-two witness, whose CLI run rests on this machine's OpenSSL 3.6.3. It is not a sufficient ground on its own under the ledger's letter.
  - If the hand wants it enforced, the witness enters `HEDGED` by a door-read edit.
- **A3. The key's meaning is written nowhere a stranger reads, and its absence has two meanings the reader must separate by `actor_type`.**
  - `false` appears on our machine close.
  - The key is absent on a human's close (actor `human`), and it is also absent on THEIR close. THEIR close is a `system_job` (`workorder.record_poll`) that also walks the card to `work_done` (`assign/store.py:493-496`).
  - The maker disclosed the first half (EXPORT_FORMAT not edited) and the second as a ponytail ceiling (`store.py:760-762`).
  - Ruling 115's question was the store's close with no `actor_ref` (`exchange/RULINGS_2026-09-25.md:55`). Reading the ruling as not reaching a relayed foreign close is the conservative reading, and it says nothing false.
  - Whether "the proof records" is meant for a stranger, which needs the EXPORT_FORMAT section the maker left as a follow-up, is the hand's call. The ruling's reach over `record_poll` is a reading the hand may want to confirm with him.
- **A4. A quotation in the maker's report is compressed.** It quotes EXPORT_FORMAT as "the event's data, as recorded (opaque to the verifier)". `verifier/EXPORT_FORMAT.md:71` reads "the event's data, as recorded (opaque to the verifier; see *Reading a supersession*)". The meaning is the same; the quotation marks are not.
- **A5. Two precision slips in the maker's report.** Neither changes behaviour.
  - "The human branch is byte-identical to main" is true of what it seals (the drive: keys `cause, reason, wo_id`, canonical without the key). The source line itself was re-indented under the `actor` → `who` rename (13 → 11 leading spaces).
  - "`_actor("workorder.close")` … is `{"type": "system_job", "ref": "workorder.close"}`" drops the wrapper. `_actor` returns `{"_actor": {...}}` (`route/apply.py:422-423`), and the wrapper is why the new key lands beside `_actor` and passes the fold's `{type, ref}` shape guard.
  - If the maker report travels as evidence, these two sentences are its to correct.

## Could not verify
- The CLI's OpenSSL path on CI's OpenSSL 3.0.x. This machine runs `OpenSSL 3.6.3 9 Jun 2026` (`/opt/homebrew/bin/openssl`). I did not run a Linux 3.0.x binary. This is the same hedge the ledger's header carries.
- F4's bite. I did not re-run the maker's σ4 (a `done` close walking nothing) or its σ1b (no `_actor`). F4's red rests on the maker's run alone. F1's red was re-derived by my own σ1, F2's red by main's store bytes, and F3's red by my σ3.
- (S2) for σ3 and for main's F2: whether any E\* test refuses them. The brief did not ask, and I ran no E\* set on the plants.
- The proposed ledger row was not applied and run through `test_capability_ledger`, because I wrote nothing in the tree. Rules 13, 14 and 17 are read, not run.
- The E\* membership of the console close test is read from two investigator reports, not from a list any machine checks.
- `test_human_act_actor`, `test_journey_2_operator_accepts`, `test_living_loop` and `test_verification` were not run (outside the brief's set). The first's pin is measured by `ast` (2 at both blobs). The rest are the oracle's.
- That the console's export route serves byte-for-byte what `write_export` writes: not measured. This is also the maker's could-not-verify.

## Cost
- **Tokens:** about 175,000, by the harness's remaining-token counter (15,000,000 at start, 14,833,521 at the last reading before this report, plus this report). This is my count, not a measurement.
- **Tool uses:** about 50.
- **Wall time:** 2026-09-26T00:45:06Z (worktree created) to about 00:58Z. The test and drive wall inside that is 16 + 16 + 16 + 16 + 107 s ≈ 2.9 minutes.
- **Not delegated:** everything. No agents were spawned.
- **Cleaned up:** the worktree was removed, container 4610 was removed, and my scratch tree copies were deleted. The captures listed at the top are kept.

SAFE

## Confirmation at 35c02b9f (appended 2026-09-26, 01:11Z–01:16Z UTC; the verdict above stands as written for 360d67a9)

The coordinator relayed maker 4598's second commit, which answers A3, and asked for a short confirmation. I made nothing, spawned no agents and wrote nothing in any worktree. The throwaway worktree was `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4610b`, detached at the tip, and it has been removed (`git worktree remove` EXIT=0). My captures are in the same scratch directory: `drive2.py`, `drive2.out`, `runs2.out`, `check_landing2.out`, `archmap2.out`.

### The tip and the diff
- `git fetch` gave `origin/claude/machine-done-witness-4598` = `35c02b9f010b4a0ff8aec4c73e193034857ce976`, the same as `git ls-remote`. `git log --oneline df55890c..` lists `35c02b9f` over `360d67a9`: two commits on `df55890c`.
  - `origin/main` has since moved to `ce2ecb52` (one records commit). `git diff --name-only df55890c ce2ecb52` over the unit's four paths is empty.
- `git diff --numstat 360d67a9 HEAD` gives exactly three files, as relayed:
  - `79 23 packages/spine/tests/test_workorder.py`
  - `6 1 packages/spine/workorder/store.py`
  - `52 5 verifier/EXPORT_FORMAT.md`
- Against the base (`df55890c HEAD`) there are four files: `7/1` console_dispatch, `179/0` test_workorder, `22/5` store, `52/5` EXPORT_FORMAT.
- **Neither verifier moved.** `git diff --name-only df55890c HEAD -- verifier/verify_libration_export.py packages/spine/proof/` printed 0 paths. No refusal condition or exit code of the published CLI or of `proof/verify.py` changed.
- No `db/` path changed (0).
- The store's hunk is docstring only (`store.py:740-745`), one sentence on the key's two absences. `who` and the sealing are byte-for-byte as I judged them at `360d67a9`.

### The section's three readings, driven (the relayed close through `record_poll` myself)
`SPINE_TEST_WORKER=4610 PYTHONDONTWRITEBYTECODE=1 python3 …/4610/drive2.py`, 01:13:22Z→01:13:38Z, EXIT=0. The drive is my drive of item 2 with a third card, and that card's work order is closed by `record_poll(…, result=PollResult(their_ref=<the own store's ref>, status="closed"))`. Verbatim; the `wo_id`/`their_ref` values are elided to `<uuid>` in the payload lines:
```
record_poll -> closed
fold: {'sealed': 18, 'quarantined': 0}
machine card tuple: ('active', 'work_done')
machine SEALED payload (values of wo_id/their_ref elided): {'cause': 'done', 'wo_id': '<uuid>', 'reason': None, 'human_asserted': False}
human card tuple: ('active', 'work_done')
human SEALED payload (values of wo_id/their_ref elided): {'cause': 'done', 'wo_id': '<uuid>', 'reason': None}
relayed card tuple: ('active', 'work_done')
relayed SEALED payload (values of wo_id/their_ref elided): {'wo_id': '<uuid>', 'reason': "their record reports 'closed'; the projection follows their work-order fields (§5.3)", 'tracker': 'absent — the caller supplied this result', 'their_ref': '<uuid>', 'their_status': 'closed', 'their_assignee': None}
relayed SEALED row: actor=(system_job, workorder.record_poll) payload keys=['reason', 'their_assignee', 'their_ref', 'their_status', 'tracker', 'wo_id'] human_asserted='<absent>'
CLI exit status: 0
GREEN: 3 anchored card(s); all 18 events covered and verified against your CA bundle(s) (head pinned and reached)
machine BUNDLE close seq 6: actor_type=system_job actor_ref=workorder.close cause=done human_asserted=False …
human BUNDLE close seq 12: actor_type=human actor_ref=seat-door-4610-day cause=done human_asserted='<absent>' …
relayed BUNDLE close seq 18: actor_type=system_job actor_ref=workorder.record_poll cause=None human_asserted='<absent>' …
relayed canonical_bytes: 'human_asserted' in canonical=False; '"human_asserted":false' in canonical=False; actor segment="actor":{"ref":"workorder.record_poll","type":"system_job"}
```
- **The three rows of the table** (`EXPORT_FORMAT.md` at the tip, the section at `:446`) are true of the bytes:
  - `system_job` / `workorder.close` / `false`;
  - `human` / the handle / absent;
  - `system_job` / `workorder.record_poll` / absent.
  - The published CLI is GREEN on the export, with the CA and the head pinned.
- **The section's other claims, read against the code:**
  - The close is "the only word that sends a card's resolve track to `work_done`", and "no event of its own records the move". The only callers of `resolve_work_done` are `workorder/store.py:297` (`_walk_to_work_done`, ridden by both closes) and `assign/store.py:503` (the acknowledgment reading the close's seal). `resolve_start` and `resolve_work_done` are in `INTERNAL_ACTIONS` (`statespec/model.py:778`), which stage nothing (`route/apply.py`, `commit_action`'s docstring: "INTERNAL actions stage NOTHING").
  - A completion is `cause: "done"` or a relayed close: `assign/store.py:493-496`, and `record_poll` walks on `to == "closed"`.
  - A close's completion can be moved inside a later `assign.acknowledged`: `assign/store.py:474-505`.
  - `released`, `cancelled` and `abandoned: true` record no completion: the walk is under `if cause == "done":`, and the abandon seal is `workorder.abandon` with no cause, which fails the finished rule.

### The struck and narrowed positional sentences
All four are true as the maker states them.
- **"The first section dated 2026-09-24 already marked the array order as 'the producer's promise, not a rule the verifier checks'".** It is true on main: `git show df55890c:verifier/EXPORT_FORMAT.md` has the sentence at `:301-302`, inside the section headed `:283` `## Added 2026-09-24 — the order of the arrays…`, the first of the two dated sections. The phrase wraps across the two lines and was matched joined. So "exactly one exception" was already false on main, and it is struck with its old words kept.
- **"The penultimate section" was false on main.**
  - Main's headings run `:206` Reading a supersession, `:272` What the producer refuses to mint, `:283` and `:364`, the two 2026-09-24 sections.
  - At `439629ed^`, the parent of the commit that first added the 2026-09-24 section (`git log -S`), the last three headings were `:182` The head, `:193` Reading a supersession and `:259` What the producer refuses to mint. So the sentence was true until the two sections were appended, as the note says.
- **"The last section, *Reading a completion*".** It is true at the tip: `:446` is the file's last `## `.
- **The supersession section's "the spec's one unenforced part"** is narrowed to "an unenforced part", with its old words kept. The new section says the same of itself in its own first paragraph.

### The runs, one process
`SPINE_TEST_WORKER=4610 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.test_workorder packages.spine.tests.test_console_dispatch packages.spine.tests.test_third_party_verifier packages.spine.tests.test_proof_verify`, started 01:13:54Z:
```
EXIT=0 WALL=84s
Ran 134 tests in 82.736s

OK
```
The loader counts 76 + 23 + 21 + 14 = 134. The container that was left standing was mine: `docker rm -f -v spine-intake-test-pg-4610` gave EXIT=0, and `docker ps -a --filter …` then listed 0.

### check_landing and archmap
- `python3 evals/check_landing.py --base df55890c --head HEAD` → **EXIT=0**, its status read on its own. Verbatim:
  ```
  check_landing: base df55890c  head HEAD  2 commit(s)  4 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
    · fix_plan.md untouched
    · session/HANDOFF_LOG.md untouched
  • trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
    · 35c02b9 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df5
    · 360d67a declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at df5
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 260 added line(s) in 4 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```
  The 260 added lines are 7 + 179 + 22 + 52 from the numstat.
- `python3 tools/archmap.py --check` → **EXIT=0**, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- `git status --porcelain` printed 0 lines.

### What this confirmation changes, and what it does not
- **A3 is answered** for the two meanings of the key's absence: the spec a stranger reads now carries them, and the witness reads each row against a verified bundle.
- **Not addressed, and not the commit's to address:** A1 and A2 (the ledger delta's grounds) and A4 and A5 (two wordings in the maker's report). A second maker report was not given to me and I did not read one.
- **Could not verify at this tip:**
  - I did not re-run the maker's three F5 plants (the section removed; the key on the relayed close; the key on the human's close). F5's red rests on the maker's runs. What I did read: the witness parses the table's three data rows by the `| \`` prefix after the header (`test_workorder.py:2344-2371`), and my drive shows the bytes each row must match.
  - CI's OpenSSL 3.0.x, as before.

### Advisory at 35c02b9f
- **A6. The table's first row reads "Libration's own machine asserted the completion", but the key rides every machine close, not only a `done`.**
  - `who` is computed with no condition on `cause` (`store.py:763-765`), so a machine close with `released` or `cancelled` also seals `human_asserted: false`.
  - Such a close records no completion, and the section's third "cannot tell you" bullet says so. The table read alone over-reads that row, and the reader must pair it with `cause`.
  - A few words in the row ("… when `cause` is `done`") would close it. This does not block: it is a records point about an unenforced section, and the bytes behave as the code says.

## BLOCKING at 35c02b9f
**None.**

SAFE
