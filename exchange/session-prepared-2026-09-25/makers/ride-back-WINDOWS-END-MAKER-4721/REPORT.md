*Saved by the orchestrator from maker 4721 (U-CU, the window's end)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Summary

I built U-CU, the ride-back's window's end, as three local commits on `claude/gh-ride-back-windows-end-4721`. The base is U-RP's tip `f35b8ad47d541e9af983e3e6db7871808f86b292`. The local tip is **`6d4a02602ae22eab89decebf29dc8a3e8dd9a2f2`**, tree `0a3a8134beecc643b75ede5c59cf99e57c2eb2b9`. Nothing was pushed and no pull request was opened.

- **Commit 1, `2dedd20d` "test: the window's end, red".** It appends class `RideBackWindowsEnd` (C1–C4) after `RideBack` in `test_verification.py`. At the base, C1 and C4 FAIL at their named tuples, C2 and C3 pass, and nothing ERRORs.
- **Commit 2, `f6d8f6b5` "feat: a lapsed ask closes unverified".** It adds `ride_back.closable` and the close move in `worker.py::_terminal`. It also corrects the stale route count in `console_api.py`'s docstring, words only (PR-169 item 5).
- **Commit 3, `6d4a0260` "chore: ARCHITECTURE_MAP.md regenerated".** `archmap --check` demanded it: 494 → 495 public symbols.

**Results at the tip:**
- C1–C4 are green.
- `RideBack`'s 23 are still green: `test_verification` whole reports "Ran 47 tests in 176.978s · OK".
- Every σ reddens its witness at the assertion the plan names. The other three C witnesses and all of `RideBack` stay green under each σ.
- The six modules U-RP's builder did not run are all green.
- `test_assignment_words` is red on its canon leg only, as expected.
- The bound files, the sealed set, `RideBack`'s bytes and every exact `terminal` dict are unchanged.

## Basis

- **Base:** `f35b8ad47d541e9af983e3e6db7871808f86b292`, tree `997991dfe68bc2d2c123ad857fa8a3740d098450`, equal to `claude/gh-ride-back-build-4718`. `git -C W2 cat-file -e f35b8ad4…^{commit}` → `exit=0`.
- **Worktree (WT):** `/Users/deepankerseth/Work/.libration-platform-worktrees/gh-ride-back-windows-end-4721`, created with the brief's own `git -C W2 worktree add -b …` command.
- **Worker and container:** worker 4721, container `spine-intake-test-pg-4721`, port 10222. One container, runs sequential.
- **Web modules:** `web/node_modules` was copied from the 4718 worktree after the lock digests matched (both `b30a76703eeea7bf…`). Nothing was downloaded.
- **Records checkout C:** pinned at `2cabf7ab6b4d828619ea12707656f0e0595a444b`. I read these at the pin:
  - `REPORT.md` and `REPORT-r2.md` of maker 4718;
  - PR-169 and PR-159;
  - maker 4696's `REPORT-r3.md` §"THE INTERFACE AS WITNESSED".
- **Plan:** `S/4685/PLAN-V3.md` §1.8, §5 (U-CU rows), §8 and §9, and `PLAN-V3-ERRATA-1-REV-2.md` §1.8 and part 4. Where they differ, the errata governs, and I followed it (C3's σ, C4).
- **Effort:** I ran at extra-high effort, as my definition pins. The brief notes the founder asked for high.

**Brief facts I found wrong or loose against the bytes:**
1. **The seal's two fields.** The brief says the seal carries `checkpoint_id` and `export_sha256` "as the existing `close_unverified` move does". No `close_unverified` move existed in `worker.py` at the base. `_terminal`'s commit loop adds `checkpoint_id` and `export_sha256` to every move's payload, so the new move carries them the same way `seal_proof` does.
2. **The anchors.** At the base they are:
   - early return `worker.py:1540`
   - export card choice `:1549`
   - `moves` `:1556`
   - the `_seal` condition `:1613`
3. **What `closable` returns.** The brief says "returns the card ids". I return `{card_id: lapsed ask_id}`, because the move's payload needs the ask's id. This is shaped like `_corrected`'s dict.
4. **Where the approve-on-lapsed leg lives.** The brief allowed "C4 (or C1)". It lives in C1: on C4's reopened card, `askable(at="approve")` refuses at `protect_incomplete` before `approve`'s lapsed clause is reached. PR-159 confirms door 4714's A7 names it: "C4's lapsed leg is the window's-end unit's".
5. **One plan prediction resolved.** The errata's could-not-verify was whether C4's fixture slot passes 0126 and whether its discharge passes `discharge_audience`'s guards. Measured: both pass, and the discharge completes the track (the tuple goes `guiding` → `protect_complete`).

## The files changed

**Commit 1 — `2dedd20dabb1fba7f376475684790069d3792a47`**

| added / removed | file |
|---|---|
| 348 / 0 | `packages/spine/tests/test_verification.py` |

`git diff -U0 f35b8ad4 HEAD -- test_verification.py` gives one hunk, `@@ -3665,0 +3666,348 @@`: zero lines removed, so `RideBack`'s bytes are untouched.

**Commit 2 — `f6d8f6b5b9ca89b700a2d7fa16874d3f9fcad367`**

| added / removed | file |
|---|---|
| 17 / 8 | `packages/spine/api/console_api.py` (module docstring, words only) |
| 28 / 0 | `packages/spine/ride_back.py` |
| 31 / 5 | `packages/spine/worker.py` |

**Commit 3 — `6d4a02602ae22eab89decebf29dc8a3e8dd9a2f2`**

| added / removed | file |
|---|---|
| 2 / 1 | `ARCHITECTURE_MAP.md` |

**Every file at the tip:**

| file | lines | sha256 (16) |
|---|---|---|
| `packages/spine/tests/test_verification.py` | 4015 | `396854e3d8c861f7` |
| `packages/spine/ride_back.py` | 917 | `b4923fd81b8aa189` |
| `packages/spine/worker.py` | 2467 | `8402f79f3c37fbe1` |
| `packages/spine/api/console_api.py` | 3643 | `d0831a09e0beb214` |
| `ARCHITECTURE_MAP.md` | 1617 | `3518dd80f7cd4f2b` |

**Commit hygiene:**
- Each commit's `Work manifest:` was checked against `git show --numstat` with `diff`: `manifest-diff=0` for all three.
- Each commit ends in one contiguous trailer paragraph: Landing-Basis `founder 2026-09-30 · PR169 …`, Claude-Session, and both Co-Authored-By lines.

**Path checks, base to tip:**
- `git diff --numstat f35b8ad4 HEAD` names only the five permitted paths above.
- `git diff --quiet f35b8ad4 HEAD -- <the 14 files from tools/stranger_sources.json> tools/stranger_sources.json` → `bound-exit=0`.
- The same check over the sealed set, the brief's fifteen plus `tools/session.py` → `sealed-exit=0`.
- The same check over `exchange/` and `ARCHITECTURE.md` → `exit=0`.
- Removed lines carrying ⌁ or ⚑: `0`.
- `test_terminal_organ.py`, `test_worker_seams.py` and `test_living_loop.py` are unchanged (`exit=0`).

**What the product does:**
- **`ride_back.closable`** runs one SELECT. It joins `spine.cards` to a LATERAL newest-ask subquery built on `_NEWEST_ASK`, with a tenant join-leg, and filters on:
  - `c.tenant_id = %s`
  - `('active','work_done')`
  - `protect_complete`
  - newest state `lapsed`

  There is no new SQL object and no migration. The function carries a `ponytail:` mark: the read happens before the engine's lock. That is sound because `approve` refuses on a lapsed newest ask. The upgrade is to re-read under the card lock if a writer ever inserts an ask on such a card.
- **`_terminal` changes:**
  - it reads `closing` inside its asserted cursor;
  - the closing cards join the early return and the export's card choice;
  - they join `moves` as `(card_id, "close_unverified", lambda _card, ask=ask: {"ask_id": ask}, {"expect_base": "active", "expect_resolve": "work_done"})`;
  - `done["close_unverified"]` feeds `closed`, which rides out only when non-zero;
  - `_seal` now also runs when `closed` is non-zero, so the `verification.unobtainable` seal is folded and anchored in the same beat. C1's published-verifier chain needs this.

## The witnesses

**The red run at commit 1** (the base plus the test file only), via `S/4721/run.sh`:
```
**C1 — silence past the window ends the card, honestly: closed ... FAIL
**C2 — GREEN AT BIRTH: a reporter's No is never read as silence ... ok
**C3 — GREEN AT BIRTH: the reporter's window is never cut short.** ... ok
**C4 — a lapsed ask on a card whose protect track still owes ... FAIL
  File ".../gh-ride-back-windows-end-4721/packages/spine/tests/test_verification.py", line 3803, in test_C1_…
AssertionError: Tuples differ: ('active', 'work_done', 'protect_complete') != ('closed_unverified', 'closed_unverified', 'protect_complete')
  File ".../gh-ride-back-windows-end-4721/packages/spine/tests/test_verification.py", line 4007, in test_C4_…
AssertionError: Tuples differ: ('active', 'work_done', 'protect_complete') != ('closed_unverified', 'closed_unverified', 'protect_complete')
Ran 4 tests in 19.298s
FAILED (failures=2)
```

**Green at the tip:** `RideBackWindowsEnd` "Ran 4 tests in 19.656s / OK". `test_verification` whole: "Ran 47 tests in 176.978s · OK".

**The σ runs.** Each σ is one hunk, applied only on a scratch worktree `S/4721/sigma-tree` created at `6d4a0260`. Each run covers `RideBackWindowsEnd` plus `RideBack`, 27 tests. After each σ I restored with `git checkout` → `restore=0`, and `git status --porcelain | wc -l` printed `0`. The tree was removed at the end (`remove=0`, absent from `git worktree list`). The diffs and logs are in `S/4721/runs/sigma/`.

| witness | red at the base | green at the tip | σ (one hunk) | red line under σ | the rest under σ |
|---|---|---|---|---|---|
| C1 | `:3803`, the tuple | ok | the `close_unverified` entries removed from `_terminal`'s `moves` | C1 `:3803` "Tuples differ: ('active', 'work_done', 'protect_complete') != ('closed_unverified', …)"; C4 `:4007` the same | C2, C3 and all 23 `RideBack` ok ("Ran 27 tests in 161.323s", FAILED failures=2) |
| C2 (mandatory σ) | green at birth | ok | `closable` also names a newest `answered`/`no` | C2 `:3878` "Tuples differ: ('closed_unverified', 'closed_unverified', 'protect_complete') != ('active', 'work_done', 'protect_complete')" | C1, C3, C4 and all 23 `RideBack` ok (failures=1) |
| C3 | green at birth | ok | `closable`'s state set is `IN ('lapsed','sent')` (the errata's A8 form) | C3 `:3920`, the same shape: closed ≠ active | others ok (failures=1) |
| C4 | `:4007`, the second tuple | ok | `closable` drops `c.protect = 'protect_complete'` | C4 `:3984` "Lists differ: [{'card_id': '937af3d0-…', 'layer': 'guard', 'detail': 'close_unverified'}] != []" — red at "`held` names nothing", exactly the errata's prediction | others ok (failures=1) |
| extra: C1's approve leg | — | ok | U-RP's lapsed refusal removed from `approve` | C1 `:3794` "200 != 409" | others ok (failures=1) |

`RideBack` stayed green under every σ. So within these two classes, each C witness is the only one that refuses its sabotage. I did not run E\* under any σ (see below).

**W-TOK, U-RP's witness.** I changed nothing in `RideBack`.
- **Its σ as its docstring words it:** the window clause dropped from `_LIVE_TOKEN`, the answer's live-ask filter. Result on `RideBack`: "Ran 23 tests in 141.541s / OK". It does not bite, which confirms the builder's finding: `receivable` re-checks the window under the locks.
- **With the second site also dropped** (`receivable`'s `a.window_ends_at > now()`), on W-TOK alone: FAIL at `:3300` via `_dead` `:1694`. The expired token's GET renders a 200 page ("(200, b"<!doctype html>…") where the 404 bytes are owed.
- So W-TOK carries signal only against both sites together. Its wording is the door's matter.

## Module summaries

All at the tip `6d4a0260`, from WT's root through `S/4721/run.sh` (it proves the root with `git rev-parse --show-toplevel` before exec), `SPINE_TEST_WORKER=4721`, sequential.

**The six modules U-RP's builder did not run come first. All are green, and none was moved by U-RP or U-CU:**
- test_console_holds: Ran 25 tests in 20.458s · OK · exit 0 · wall 21.1 s
- test_stale_clock: Ran 21 tests in 16.273s · OK · exit 0 · wall 16.5 s
- test_paging: Ran 12 tests in 15.897s · OK · exit 0 · wall 16.4 s
- test_confession: Ran 53 tests in 21.102s · OK · exit 0 · wall 21.6 s
- test_console_dispatch: Ran 23 tests in 17.415s · OK · exit 0 · wall 17.7 s
- test_overlay_release: Ran 11 tests in 33.635s · OK · exit 0 · wall 34.3 s

**The rest:**
- test_verification: Ran 47 tests in 176.978s · OK · exit 0 · wall 177.6 s
- test_terminal_organ: Ran 28 tests in 22.771s · OK · exit 0 · wall 23.3 s
- test_worker_seams: Ran 19 tests in 104.517s · OK · exit 0 · wall 105.1 s
- test_living_loop: Ran 20 tests in 32.660s · OK · exit 0 · wall 33.1 s
- test_journey_1_member_reports: Ran 1 test in 19.428s · OK · exit 0 · wall 20.1 s
- test_journey_2_operator_accepts: Ran 1 test in 18.654s · OK · exit 0 · wall 19.3 s
- test_journey_3_recipient_guided: Ran 1 test in 28.325s · OK · exit 0 · wall 28.9 s
- test_journey_4_maintainer_recovers: Ran 1 test in 25.146s · OK · exit 0 · wall 25.7 s
- test_journey_5_verifier_establishes: Ran 1 test in 18.637s · OK · exit 0 · wall 19.1 s
- test_statespec: Ran 34 tests in 3.229s · OK · exit 0 · wall 3.3 s
- test_human_act_actor: Ran 10 tests in 16.665s · OK · exit 0 · wall 17.2 s
- test_assignment_words: Ran 5 tests in 15.437s · FAILED (failures=1) · exit 1 · wall 15.6 s. This is the canon leg only, as expected:
  `test_canons_authoritative_table_carries_every_sealed_literal` `:115`: "'verification.negative' : canon/store drift — only in DB: ['verification.negative']; only in canon's table: []"
- test_suite_integrity: Ran 6 tests in 34.819s · OK · exit 0 · wall 35.0 s
- test_archmap: Ran 13 tests in 5.426s · OK · exit 0 · wall 5.5 s
- test_tenancy_guard (owed for the SQL change): Ran 11 tests in 16.916s · OK · exit 0 · wall 17.1 s
- test_fictional_register (added by me: new fictional numbers): Ran 13 tests in 10.222s · OK · exit 0 · wall 10.3 s
- test_console_route_guard (added by me: the docstring edit): Ran 9 tests in 0.025s · OK · exit 0 · wall 0.6 s

**Other commands:**
- `python3 -B tools/archmap.py --check` → "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", exit 0, real 1.12. At commit 2 it had reported "differs … at line 15 … 494 … 495", exit 1, which is why commit 3 exists.
- `npm --prefix web test` → "Test Files 11 passed (11)", "Tests 370 passed (370)", exit 0, real 31.29.

## Runtime and shard

- **This class alone:** "Ran 4 tests in 19.656s", wall 20.26 s.
- **`test_verification` green at the tip, both classes:** wall 177.6 s. U-RP's tip was 160.0 s by maker 4718's report, so U-CU adds about +17.6 s.
- **Shard:** `evals/statespec_shards.py` imported read-only (`discover()`, `partition(…, 6)`) → "modules 153 problems []", "test_verification shard 3 of 6; 26 modules". No module was added, so the partition is unmoved.
- **Projection (derived, not measured):** shard 3 ≈ 673.8 s + (177.6 − 18.8) ≈ **833 s** against the 1,800 s cap.
  - The 673.8 s is the plan's figure (PR-132 at 276fde73), not re-measured by me.
  - The 18.8 s is the plan's pre-witness `test_verification` figure.
  - The projection does not count other shard-3 modules' drift.

## What I did not do, and where I departed

- **A slip against the brief's "no `cd` in chains".** My first red run was `cd "$WT" && SPINE_TEST_WORKER=4721 /usr/bin/time -p python3 -B -m unittest …`. It did run in WT: the traceback paths name WT. Result: "Ran 4 tests in 19.333s, FAILED (failures=2)".
  - I then found that a standalone `cd` does not persist between my shell calls.
  - Every later run went through `S/4721/run.sh`, which `cd`s under `set -eu` and refuses unless `git rev-parse --show-toplevel` equals the intended root.
  - The red run pasted above is the runner's re-run.
- **Departure: `closable`'s return shape.** It returns `{card_id: ask_id}`, not bare card ids (Basis 3).
- **Departure: how inherited tests are silenced.** `RideBackWindowsEnd` inherits `RideBack` and binds each inherited `test_*` name to `None` with a class-body `locals().update(...)`. That is a runtime binding which `test_suite_integrity`'s AST scan cannot see. It removes, never adds, and the suite-integrity guard is green.
- **The class's own database.** Its database comes from the inherited `setUpClass` → `start_db()`. The class body never calls `start_db` itself, so the AST database guard neither flags it nor positively sees it. Each run showed a fresh container being built.
- **Words not corrected, outside my paths:**
  - `test_console_holds.py`'s header still says `close_unverified` has no production caller. It now has one; this sentence was already stale for `seal_proof`.
  - `console/holds.py`'s docstring census is in the same state.
  - `ride_back.py`'s module header ("does not … close a card") remains true: the module names, the worker closes.
- **The `console_api.py` count, words only.** I changed ~~TWENTY-FIVE~~ to TWENTY-NINE, counted by the docstring's own anchored `^@router.post(` method → 29. I added the four unnamed routes (the governed handoff's three, U-RP's ride-back) and dated the miss. Each of the four is behind `Depends(require_operator)`, verified by reading. A grep of the tests, evals and tools found no pin on the count.
- **Not run or not done:**
  - E\* under any σ (the doctrine's S2 half);
  - `evals/check_landing.py` over the commit messages;
  - the full oracle, `land.sh` or `boot.sh` (forbidden).
- **Never done:** no push, no `gh`, no pull request, no `git stash`, no network, and nothing written under `exchange/`. I did not edit W2, C, the builder's worktree or any other tree, spawned no agent, and did not touch class `RideBack`.
- **The harness refused no command.**

## What I could not verify

- **RideBack's own lapsed cards.** Whether `RideBack`'s later proof beats now close the lapsed cards some `RideBack` witnesses leave on the shared campus (W-AT's second card, W-LAPSE's, W-TOK's `late`). I predict so from reading; it is not measured. `RideBack` is green either way.
- **Signal against E\*.** Whether any E\* test refuses these σ was not run.
- **Python 3.12.** The class-scope `locals().update` masking was run on Python 3.14.3 only (CI uses 3.12).
- **Shard 3's real wall.** Not measured; the figure above is a projection.

## Revert

The branch is local only, so not landing it reverts nothing. Wherever it is carried, newest first:
`git -C <tree> revert --no-edit 6d4a02602ae22eab89decebf29dc8a3e8dd9a2f2 f6d8f6b5b9ca89b700a2d7fa16874d3f9fcad367 2dedd20dabb1fba7f376475684790069d3792a47`

## Closure

- **Container:** `docker ps -a --filter name=spine-intake-test-pg-4721` → none.
- **Other containers:** I touched none. `spine-intake-test-pg-4720` (door 4720) was running and was only listed.
- **Volumes:** compared with `S/4721/volumes-before.txt`. All six earlier volumes are present. The one new volume is held by `spine-intake-test-pg-4720`, not mine. An intermediate dangling id seen at 11:42 had vanished by the re-list, consistent with 4720 re-creating its container. I have no dangling volume.
- **Processes:** none of mine alive.
- **Scratch tree:** `S/4721/sigma-tree` removed (`remove=0`) and absent from `git worktree list`.
- **WT:** clean (`git status --porcelain | wc -l` → 0) at `6d4a02602ae22eab89decebf29dc8a3e8dd9a2f2` on `claude/gh-ride-back-windows-end-4721`.
- **Branch sha pushed:** none. The local tip is `6d4a02602ae22eab89decebf29dc8a3e8dd9a2f2`.
- **Scratch evidence** is under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4721/`: `run.sh`, `mods.py`, `sigma.py`, `msg-c1.txt` to `msg-c3.txt`, `runs/` (the red run, `tip/` with `summary.txt`, and `sigma/*.diff` and `*.log`), and the volume lists.
- **Cost:** one maker (me), no sub-agents. Tokens were not measured here.
- **Time:** read from `date`, 11:44:10 IST at closure.
