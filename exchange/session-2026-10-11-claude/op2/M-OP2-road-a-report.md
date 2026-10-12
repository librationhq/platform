*Saved verbatim by the orchestrating hand from worker 4977's SubagentHandback message (M-OP2, road A: the page answer bound to the addressed seat, ruling 248; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:00 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4977 report: OP-2 road A, the page answer bound to the addressed seat (ruling 248)

I built OP-2 road A on two local commits, and every module the brief named is green on the final bytes. Built on `a2eed0dfb`, branch `claude/op2-bind-4977`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/op2-bind-4977`. Local only, not pushed. Two ordinary doors are still owed, and one sentence in the capability ledger is now false (both below).

**Commits:** `131a56ae7` (the code and its witnesses), then `cd6d23a80` (the re-binding and register entry 32).

**Files changed** (added/removed lines, sha256 first 16):
- `exchange/CHECKER_CHANGES.md` 17/0 `c47e700efc90e6ea`
- `packages/spine/api/console_api.py` 27/10 `d5a34d0160ff9df0`
- `packages/spine/paging.py` 21/5 `2d9a710b15671aea`
- `packages/spine/tests/test_console_dispatch.py` 10/7 `0a4b44d40b644e5a`
- `packages/spine/tests/test_governed_handoff.py` 7/4 `aa8ffef3e462f14e`
- `packages/spine/tests/test_journey_2_operator_accepts.py` 41/9 `a7db1e33b72fbe55`
- `packages/spine/tests/test_overlay_release.py` 3/2 `00be9357d7af34a6`
- `packages/spine/tests/test_paging.py` 58/0 `088135f77167ff38`
- `tools/stranger_sources.json` 1/1 `a1fd1d11748545e4`
- `web/src/console/Dispatch.test.tsx` 19/2 `4bf668a3a242bb6d`
- `web/src/console/Dispatch.tsx` 8/1 `ef506bc592f61fda`

**The 403 sentence, verbatim:** "this page is addressed to another seat; only the seat it names can answer it. Nothing was written"

The store's refusal now reads "…it may be already acknowledged, addressed to another seat, or not exist. Nothing was written".

**What was built:**
- **Route:** a page this campus cannot see is still the flat 404. Another seat now gets 403 before the store is called. An answered page still gets the store's 409.
- **Store:** the UPDATE now requires `contact_ref = actor_ref`.
- **Sweep:** if the on-call contact is not an active operator, the sweep reports `unconfigured: oncall_contact_seat` and still sends the page.
- **No migration.**

**Red first, verbatim:**
- journey 2: `AssertionError: 200 != 403`
- test_paging: `AssertionError: ValueError not raised`
- test_paging: `AssertionError: None != 'oncall_contact_seat'`
- Dispatch.test.tsx: `expected [ …(1) ] to have a length of +0 but got 1`

**Sabotages:**
- Route check dropped: journey 2 goes `AssertionError: 409 != 403`.
- Store backstop dropped: test_paging goes `AssertionError: ValueError not raised`, while journey 2 stays `OK`. So that witness is the only test that refuses this sabotage.

**Green on the final bytes:**
- test_paging `Ran 14 tests` OK
- test_console_dispatch `Ran 23 tests` OK
- test_overlay_release `Ran 11 tests` OK
- journey 2 `Ran 1 test` OK
- test_tenancy_guard `Ran 11 tests` OK
- test_suite_integrity `Ran 6 tests` OK
- test_console_panel_sentences `Ran 16 tests` OK
- test_governed_handoff `Ran 91 tests in 624.958s` OK
- `npm --prefix web test`: `Tests  372 passed (372)`
- `tools/archmap.py --check`: "ARCHITECTURE_MAP.md is byte-equal to regeneration"

My container count is 0 and the tree is clean.

**The screen:** I changed it. `AckPageAct` now offers the page hold only when `p.contact_ref === seat.handle`; any other seat gets nothing, and the row still shows who was paged. No sentence was added, and the panel-sentences guard passed. `Dispatch.tsx` had no DRAFT mark to keep (searching `web/src` for "not locked" finds only `Ledger.tsx`). I did not add one, because that would be a new rendered string. That is the hand's call.

**Base assertions changed** (syntax-tree count over all five touched Python test modules):
- journey 2: `answered.json()`'s `"acknowledged_by": DISPATCHER` became `ONCALL`.
- journey 2: in the sealed-act list, `("A", "page.acknowledged", *seat)` became `("A", "page.acknowledged", "human", ONCALL)`.
- test_governed_handoff: one argument inside an assertion in the opt-in 30-minute acceptance. `contact_ref='fictional-clock-oncall'` became `'dean-rivera'`, so its exact sweep-output equality still holds.
- test_paging, test_console_dispatch and test_overlay_release: 0 changed.

**Re-binding:** the guard did not refuse my edit of `tools/stranger_sources.json`. Journey 2's digest moved `d9a7c75e…` → `a7db1e33…`.
- Before the edit: `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_2_operator_accepts.py`
- After the edit: `PASS`

**Register entry heading:** "## 32 · 2026-10-11 — OP-2: a page's answer is bound to the addressed seat; journey 2's page leg and sealed-act list move with it, and the named replay re-binds the file (ruling 248; rulings 64, 89, 123 and 235)"

**Still owed, and where I stepped outside the brief:**
- **Doors:** the ordinary door and the "does this bind unreviewed bytes?" door have not read anything.
- **30-minute acceptance:** owed again because `paging.py` changed; I did not run it.
- **Ledger:** row J-2.unavailable in `exchange/CAPABILITY_LEDGER.md` still says any seat may answer a page ("no seat binding"). That is now false; I did not edit it.
- **Handoff page pass:** `triage/handoff.py`'s own page pass does not report a contact that is not a seat.
- **Extra runs:**
  - one single-file web run, to get the red first (the brief said the web suite once);
  - a `check_source()` call each side of the re-binding;
  - one earlier handoff run that came out green;
  - journey 2 under the store sabotage.
- **Borrowed `node_modules`:** the web runs used a symlink to the main checkout's `node_modules`; the lockfile is identical (`b30a76703eeea7bf`). I removed the symlink afterwards.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/op2-bind-4977 revert --no-edit cd6d23a80 131a56ae7`

cd6d23a80893178667acbf33be5b69757ef103f4
