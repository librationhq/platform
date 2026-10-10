# AUTHORITY-REPIN — the store's pin on `packages/spine/activation/authority.py` is stale after cure F3

Prepared by maker 4862 (Opus 5.5) on 2026-10-11, on branch `claude/store-gate-cures-4862`. It is a
**proposal for a reviewed record, not the record itself**: nothing named below was edited, and no
accepted evidence file was touched. A checker that did not make it decides whether to refresh the pin.

## What changed and why

Cure F3 routes `_session()`'s tenant read through the one guard, `packages.spine.tenancy.assert_session_tenant`.
`test_tenancy_guard.test_NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW` had refused the module's SQL constant
`'SELECT current_user, spine.current_tenant(), '`. What the module returns is unchanged. The maker compared
the base and cured `_session` on real PostgreSQL with all 129 migrations: 24 cases (tenant unset, empty,
matching, other, malformed × role registrar/postgres × isolation read committed/serializable), 0 differing.
Four of the 24 cases repeat others, because the fictional TENANT has no hex letters, so `.upper()` changes nothing.

| | bytes | sha256 |
|---|---|---|
| old (`d1f0cba2d340eb9baf35cf8e18823f66ba49009e`) | 16942 | `150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2` |
| new (cure F3's commit on this branch) | 17671 | `c2edd67dc8a5c97030a7c814629d3c89a72db343bab67baf8bbf62555335730e` |

Measured with:

```
git -C <worktree> show <commit>:packages/spine/activation/authority.py > <scratch>/authority.py
shasum -a 256 <scratch>/authority.py
wc -c < <scratch>/authority.py
```

## Where the old digest is pinned (at `d1f0cba2d`, found with `git grep -n 150ba9b0dee1547a d1f0cba2d…`, walled paths excluded: 60 lines in 19 files)

Test data the store's normal entry reads. A refresh would edit these, under review:
- `packages/spine/tests/notification_activation_store_data/native-source.json`: the `inputs.authority` row
  (`["REPO:packages/spine/activation/authority.py", 16942, "150ba9b0…"]`) and the `product_graph`
  row for the same path (`[16942, "150ba9b0…"]`).
- Changing native-source.json changes its own digest (29548 B, `c987d2271ebaafad6370be22921278e91d638acfee0b0206817cad6ff957b283`).
  That digest is pinned in `packages/spine/tests/notification_activation_store_support.py` (`approved_selectors()`)
  and in `packages/spine/tests/test_notification_activation_store_support.py` (the public-data table). Both
  would need the new value. The exchange records `NORMAL-ENTRY-CANDIDATE.r2.json` and
  `NORMAL-SOURCE-PREPARATION.r1.json` under
  `exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/` also name the old value.
  They are accepted records and stay as they are.

Accepted evidence that attests the OLD bytes. It is never edited; a new record supersedes it:
- `packages/spine/tests/notification_activation_store_data/authority/product_door.json`,
  `…/authority/product_handback.json`, `…/authority/witness_handback.json` (two lines). These are indexed by
  digest in `authority-index.json`.
- Under `exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/`: `AUTHORING-INVENTORY.json`,
  `HANDOFF.md`, `MANIFEST.json`, `SOURCE-CROSSWALK.json`, `SOURCE-GRAPH.json`, `STATIC-CHECKS.json`,
  `contrasts/CONTRAST-MATRIX.json`, `contrasts/case_caller.py`, `contrasts/operate.py`, `native/case_caller.py`,
  `native/operate.py`, and the `deltas/*.diff` that quote them. The 8 contrast variants also carry
  `packages/spine/activation/authority.py`: 7 at the old bytes, and `m6_replay_no_compare` at its own
  mutated bytes. A reviewer decides whether the contrast set is re-derived on the new product bytes.

## What catches the stale pin today

**Nothing that runs here.** After the change, `test_notification_activation_store_support` ran
`Ran 44 tests` / `OK`, because those controls use the pinned data structurally and do not hash the file on
disk. The installed 56-selector entry (`test_notification_activation_store`) is the one that would compare the
loaded module with `product_graph`. That is a reading of `notification_activation_store_support.py`, not a
run. That entry currently stops at `PRECONDITION` (no `SPINE_STORE_NORMAL_BINDING`), so it cannot observe the pin either.

## The refresh, if a reviewer admits it

1. Re-measure authority.py at the commit being admitted (the command above).
2. In `native-source.json`, set both authority rows to the new `[bytes, sha256]`, and change nothing else.
3. Re-measure native-source.json (`wc -c`, `shasum -a 256`), and write that pair into the two support files' pins.
4. Write a new, reviewed authority record that names the old and new digests and this file. Leave the accepted
   door and handback records as they stand.
5. Run `test_notification_activation_store_support` (44), `test_tenancy_guard` (11) and `test_suite_integrity`.
