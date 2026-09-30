*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own report file, and the maker did not route around that. The scratch files beside this file are the maker's own.*

# MAKER 4673: canon lag cured under §3.15 (door 4665's A3, A5, A6)

**Where the report is.** I did not write `…/scratchpad/4673/REPORT.md`. The harness's standing instruction to sub-agents forbids report `.md` files. I treated that as the refusal the brief anticipates, as door 4665 and maker 4662 did, and did not route around it. The whole report is in this message.

**Effort.** My definition pins xhigh effort; the founder asked for high. I ran as defined.

## Basis
- Tip: `git -C W2 rev-parse HEAD` returned `f58b62969011eef1908d822668b1064a4ded390d` before any other command.
- WT: `~/Work/.libration-platform-worktrees/gh-canon-lag-4673`
  - Branch `claude/gh-canon-lag-4673`, created with the brief's exact `worktree add` command, which printed "HEAD is now at f58b6296".
- Commit (local only): `43d6463866c9e9a20a35b9332f7f55f3b0f9d872`
  - Tree: `a9ad90446406c928b857bd8a70fd76a42f8a04ff`
  - `git log --oneline f58b6296..HEAD` shows this one commit.
  - `@{u}` returns "fatal: no upstream configured".
- Branch sha pushed: **none**. The brief says no push and no pull request.
- W2 moved during my run, and not by me. At the end `rev-parse` printed `e547c83a63109f4faf221214153d2063cb6890f2`, and `status --porcelain` printed 0 lines.
  - f58b6296 is an ancestor of it (`merge-base --is-ancestor` → exit 0). The one commit in between is `e547c83a fix: the governed console routes read the request as req…`.
  - That commit does not touch my two files: `diff --stat f58b6296 e547c83a -- ARCHITECTURE.md packages/spine/tests/test_access_matrix.py` was empty.
  - My branch stays on the pinned f58b6296.

## Files
`git diff --numstat f58b6296 HEAD`:
```
42	1	ARCHITECTURE.md
6	2	packages/spine/tests/test_access_matrix.py
```
- The message's `Work manifest:` block matches this numstat byte for byte, tabs included (`cmp` → exit 0).

| file | sha256 before (16 hex) | sha256 after (16 hex) | lines before → after |
|---|---|---|---|
| ARCHITECTURE.md | `445266459e35197a` | `64da2743e645e21a` | 2040 → 2081 |
| packages/spine/tests/test_access_matrix.py | `e3adf2cf17f87cc9` | `a273c052f11c90a2` | 482 → 486 |

## Pre-state (containers and volumes)
- `docker ps -a --filter name=spine-intake-test-pg-4673` printed nothing (exit 0).
- There were 8 volumes before, each listed with its owner:
  - `7e6cf19d…`, `9cd26430…`, `b68ff35d…`, `d79c49f5…`: no owner.
  - `892c55f8…`: owned by pg-1019.
  - `20683192…`: owned by pg-4670.
  - `d8b0b02e…`: owned by pg-732.
  - `effb6673…`: owned by pg-4672.
- My port: 5501 + 4673 = 10174. The container ran on `0.0.0.0:10174->5432`.

## Read-back (§3.15), line numbers at f58b6296
Command: `grep -n` over ARCHITECTURE.md for `degrade.\*`, `card_id = NULL`, `card_id IS NULL`, `report.\* ·`, `system-scoped`, `card-free`, `CARD-FREE` and `nullable`, then a second sweep for the `page.*`, `emergency_handoff`, `access.*`, `appeal.*`, `anchor.*`, `restore.*` and `quarantine.*` wildcards.

**Sites that moved:**
- **:943–944.** "`card_id` is nullable only for the enumerated system-scoped namespaces (§5.9)." One dated sentence was added after it, pointing to §5.9.
- **:948–966, the prose shorthand list** (it contains :964 `degrade.*`). `emergency_handoff.*` and `page.*` were added, each as a new line of its own.
- **:966–970, the omission-class parenthesis.** A dated parenthesis was added directly after it.
- **:992–998, the `redirect.handoff_progress` citation.** Reworded, which is A3.
- **:1543–1546, §5.9 "System-scoped events".** The sentence is kept. A dated paragraph after it enumerates every card-free arm.

**Sites shown not to need moving:**
- **:1002**, the artifact citation ("CARD-FREE and TENANT-SCOPED, payload `scope` tenant"). It is already true (0127:1613, :1849–1850).
- **:1035–1036** ("never `restore.*` which is retention's and system-scoped"). True, and it does not enumerate the card-free set.
- **:1050**, the page citation ("system-scoped — payload `scope` — for a fold-quarantine page"). True; `paging.py:145/283/332` sets `scope` to `system` when there is no card.
- **:258, :1057, :1104.** These name the `appeal.*` and `access.*` families. None enumerates card-free namespaces or the namespace list.
- **:598.** The word "nullable" there is about a different column (the AS BUILT approval_id note).

**Outside my two-path wall (reported only, not touched):**
- These sites describe the arms as "0002's four system-scoped namespaces", which is historically true of 0002:
  - `db/migrations/0002_sealed_store.sql:123`, which is also an applied migration;
  - `db/migrations/0095…:26`;
  - `db/apply_harness.py:1446`;
  - `packages/spine/intake/damper.py:1347`;
  - `packages/spine/tests/test_console_quarantine.py:957`;
  - `packages/spine/tests/test_restore_reach.py:588`.

## The hunks (verbatim, `git diff f58b6296 HEAD`)
```
@@ -942,12 +942,18 @@
 enumerated system-scoped namespaces (§5.9).
+*(Added 2026-09-29: the schema's card_scope CHECK admits card-free rows
+beyond those namespaces — named members of `access.*`, `appeal.*` and
+`page.*`, and since 0127 the two TENANT-scoped `emergency_handoff.*`
+artifact literals; §5.9's dated paragraph enumerates every arm with its
+migration.)*
 
 #### The closed taxonomy (one table)
@@
 (`obligation_discharged` — the discharge law's seal, D-059) · delivery.* ·
+emergency_handoff.* ·
 redirect.* · correction.* · claim.* *(admitted to this prose list per
@@ -963,11 +969,18 @@
 quarantine.* · anchor.* ·
+page.* ·
 access.*`. *(This prose list is shorthand — the authoritative table below is
@@
 table with no prose sibling.)*
+*(Added 2026-09-29 under `exchange/THE_HANDOFF.md` §3.15, which moves a
+sentence's second site with it: `page.*` and `emergency_handoff.*` sat
+absent from this list in that same omission class — `page.*` since 0120
+(2026-08-28), `emergency_handoff.*` since 0127 — and are seated in it
+today, `emergency_handoff.*` beside `redirect.*` and `page.*` beside
+`access.*`; the authoritative table below is unchanged.)*
@@ -992,7 +1005,10 @@
 state and recovery, never a human acknowledgment; CARD-SCOPED, the
-episode's own card, bound by 0127's eh_event_shape_guard; actor the
+episode's own card, set at staging by 0127's eh_stage_capture from the
+episode row, checked there by eh_staging_guard against that episode's
+card, and bound at the seal by eh_event_shape_guard to that staging
+row's card and staged actor; actor the
 system_job emergency_handoff_worker, a named human only for the claim-
@@ -1545,6 +1561,31 @@
 system-scoped namespaces, enumerated in schema.
 
+**The card-free arms the schema admits today (added 2026-09-29 under
+`exchange/THE_HANDOFF.md` §3.15 — the sentence above names only the
+system-scoped namespaces, while `card_scope`, last restated whole by 0127
+with its incumbent arms byte-identical to 0120's, admits more).** Every
+card-free row must carry a payload `scope`; the CHECK requires the key and
+fixes no value. Its arms, each with the migration that seated it:
+(1) the whole `degrade.*`, `restore.*` and `anchor.*` namespaces, card-free
+always — 0002 admitted them without a card, and 0003 required `scope` and
+barred them from carrying one; (2) six named literals, `access.member_view`,
+`access.door_answered`, `access.holder_registered`, `appeal.opened`,
+`appeal.routed` and `appeal.answered` — 0003, whose F-3 narrowed 0002's
+whole card-free `access` namespace to three literals and whose F-4 seated
+the un-anchored appeal; (3) `page.sent`, `page.acknowledged` and
+`page.stale_escalated` — 0120, for a page with no card, as a
+fold-quarantine page has none, whose seal the page lane gives `scope`
+`system`; (4) an arm of its own for exactly
+`emergency_handoff.artifact_ratified` and
+`emergency_handoff.artifact_revoked` — 0127, card-free always, since
+0127's eh_artifact_event_shape CHECK refuses them a card. Those two are
+not system-scoped: they are TENANT-scoped, a tenant's own standing
+authority for the governed fictional handoff, and the same CHECK pins
+their payload `scope` to `tenant`. The literals of arms (2) and (3) may
+also carry a card under the card-scoped arm; every literal outside the
+four arms must carry its card.
+
--- test_access_matrix.py @@ -259,8 +259,12 @@
-            "tenant_id and no RLS, one provisional version-1 row of timing "
-            "constants that its own trigger keeps immutable — no tenant "
+            "tenant_id and no RLS, one provisional version-1 row of "
+            "fourteen constants, twelve durations and two counts "
+            "(max_starts, batch_limit). Its trigger eh_settings_immutable "
+            "refuses UPDATE, DELETE and TRUNCATE; a second row is refused "
+            "by the version column's PRIMARY KEY and its CHECK (version = "
+            "1), not by the trigger. No tenant "
             "rows, no person data. ALL EIGHT GRANTED TO NO MATRIX ROLE: 0127 "
```
The full diff is at `…/scratchpad/4673/diff.txt`.

**Where each fact comes from (read from the bytes):**
- **The card_scope arms:**
  - 0002:125–128: `card_id IS NOT NULL OR split_part(...) IN ('degrade','restore','anchor','access')`.
  - 0003:28–41, header F-3/F-4 at :16–21.
  - 0120:68–83.
  - 0127:1834–1851; :1833 reads "Incumbent compound card_scope arms remain byte-identical".
  - A `git grep card_scope -- db/` shows that only 0002, 0003, 0120 and 0127 add the constraint.
- **The artifact literals:** `eh_artifact_shape` (0127:1609–1624) refuses `c IS NOT NULL` and requires `scope` = `tenant`. It is wired as the CHECK `eh_artifact_event_shape` (0127:1852–1853).
- **The three guards in the citation:**
  - `eh_stage_capture` (0127:731; its INSERT at :741–744) takes the card from `emergency_handoffs` by episode_id.
  - The `handoff_progress` branch of `eh_staging_guard` (0127:1649–1656) refuses a NULL card or one that differs from the episode's card.
  - `eh_event_shape_guard` (0127:1758–1775) requires a staging row with the same card and literal, the same payload minus `_actor`, and `_actor` equal to the event's actor columns.
- **The settings table:** 0127:80–90.
  - The shape CHECK line lists 14 keys. A `grep -o '"[a-z_]*":' | wc -l` on it gives 14, and the `_seconds`/`_ms` suffixed keys count 12, so the two counts are `max_starts` and `batch_limit`.
  - The trigger (:89) is `BEFORE UPDATE OR DELETE OR TRUNCATE` → `eh_immutable`, which raises unconditionally (:75–78).
  - :81 is `version integer PRIMARY KEY CHECK (version = 1)`.

## Commands and their result lines
All tests ran from WT with `env -C "<WT>"`, `SPINE_TEST_WORKER=4673`. Full output is in `…/scratchpad/4673/green_*.txt`.
- **`test_assignment_words` + `test_access_matrix`:**
  - `python3 -B -m unittest -v packages.spine.tests.test_assignment_words packages.spine.tests.test_access_matrix` → exit 0, `Ran 11 tests in 38.894s`, `OK`.
- **My own parse of the table:** `parse_4673.py`, run against my container on port 10174.
  - It slices the test's parsing body verbatim from `test_assignment_words.py:98–111` at run time and prints what it ran.
  - HEAD: `[HEAD] namespaces: 24 canon: 92 db: 92 latest_migration: 0127`, `only in DB: []`, `only in canon: []`.
  - Base (`git show f58b6296:ARCHITECTURE.md`): `[BASE] namespaces: 24 canon: 92 db: 92`, both differences `[]`.
  - Cells it read: `redirect.handoff_progress`, `redirect.contact_attempted`, `redirect.deflection_sealed`, `redirect.handoff_confirmed`, `emergency_handoff.artifact_ratified`, `emergency_handoff.artifact_revoked`.
- **A check that the parser really reacts.** The copy was a scratch file, never the tree. In it I wrapped `by eh_staging_guard` in parentheses inside the reworded citation.
  - Result: `[SABOTAGE] … canon: 91 db: 92`, `only in DB: ['redirect.handoff_progress']`.
  - So a `)` in that citation would have dropped the cell, and the real wording avoids it.
- **`test_criteria_seal`:** `python3 -B -m unittest -v packages.spine.tests.test_criteria_seal` → exit 0, `Ran 34 tests in 17.664s`, `OK`.
- **`test_suite_integrity`:** `python3 -B -m unittest -v packages.spine.tests.test_suite_integrity` → exit 0, `Ran 6 tests in 34.607s`, `OK`.
- **`archmap`:** `python3 -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Marker check:** `git -C WT diff f58b6296 HEAD -- ARCHITECTURE.md | grep -c '⌁\|⚑'` → `0`.
  - The one marked line in the file is byte-identical: `grep '⌁\|⚑'` at base and at head, then `cmp` → exit 0.
- **Removed lines:** `git -C WT diff f58b6296 HEAD -- ARCHITECTURE.md | grep -c '^-[^-]'` → `1`.
  - That line is the reworded citation line: `-episode's own card, bound by 0127's eh_event_shape_guard; actor the`.
  - Nothing else in ARCHITECTURE.md was removed.
- **The test file:**
  - Two removed lines, both string-literal fragments inside the assertion message.
  - A token comparison that ignores string tokens: `non-string tokens equal: True 959 959`. So `84`, every regex, the query and the exclusions are unchanged.
- **Commit:** `git commit -F commit_msg.txt` → exit 0. The trailers from `interpret-trailers --parse`:
  ```
  Landing-Basis: founder 2026-09-29 · PR122 canon lag under live continuation
  Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
  Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
  Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
  ```
  - `status --porcelain` afterwards: empty.

## What the brief asked that I did not do, and why
1. **Placement in the prose list.** The authoritative table's order is redirect → emergency_handoff and access → page. I placed `emergency_handoff.*` just before `redirect.*` and `page.*` just before `access.*`.
   - Putting them after their table neighbours would have meant splitting existing lines 951 and 966. Step 4 requires that the only removed lines are the reworded citation.
   - I kept step 4 exact and wrote the placement into the dated parenthesis ("beside").
2. **"Extend the parenthesis" and "one dated clause at :943–944"** were done as new lines directly after each site, not by editing the existing lines. The reason is the same: no existing line other than the citation changes.
3. **The brief's wording "system-scoped events carry `scope` for the platform/campus"** is not in canon. I could not establish it:
   - the CHECK requires only that the key exists (`payload ? 'scope'`);
   - the only writers I found are `paging.py` (`"system"`) and 0127 (`"tenant"`);
   - a literal-string grep of `packages/spine` outside the tests finds no writer of degrade, restore or anchor seals, only the statespec mirror at `model.py:743–757`.

   So the paragraph says the value is not fixed by the CHECK. It names `system` for card-free pages and `tenant` for the artifact pair, and gives the distinction in §5.9's own words: "not system-scoped: they are TENANT-scoped".
4. **A fourth trailer** (`Co-Authored-By: Claude Opus 5.5`) is inside the one trailer paragraph. It follows maker 4662's precedent and the harness's attribution rule. Door 4665 read `check_landing.py:190` as refusing only a repeated `Landing-Basis`. I did not run the checker.
5. **Report file:** not written. See the top.
6. **Door 4665's A3 also mentions `card_scope`'s first arm.** The brief's item 3 names only the two guards, so the citation does not add it.

## What I could not verify
- These were not run because the brief forbids or does not name them: the full oracle, `scripts/land.sh`, `evals/check_landing.py`. The trailer's lawfulness is by reading only.
- Whether the founder's live word covers `Landing-Basis: founder 2026-09-29 · PR122 …` is not observable to me.
- **Claims made by reading the CHECK, SQL and Python text, not by a database probe:**
  - that access, appeal and page members are admitted with a card under the card-scoped arm;
  - that the artifact pair is refused a card;
  - that `paging.py` is the only writer of page seals.
- No volume of mine was recorded by id while it lived.
  - My container was already gone when I went to inspect it: `test_criteria_seal` calls `stop_db`, which is `docker rm -f -v`, at `db_util.py:81–82`.
  - What establishes closure is that the post-run volume list has no volume absent from the pre-state list, which I recorded before my first container existed.

## Closure
- `docker ps -a --filter name=spine-intake-test-pg-4673` printed nothing (exit 0). I issued no `docker rm` myself and touched no other container.
- There are 6 volumes after; `comm` shows none new since the pre-state. The six are `7e6cf19d`, `9cd26430`, `892c55f8` (pg-1019), `b68ff35d`, `d8b0b02e` (pg-732) and `d79c49f5`. None is mine.
- Two pre-state volumes are gone, and both belonged to other workers' containers: `20683192` (pg-4670) and `effb6673` (pg-4672).

**Revert command** (append-only): `git -C "~/Work/.libration-platform-worktrees/gh-canon-lag-4673" revert --no-edit 43d6463866c9e9a20a35b9332f7f55f3b0f9d872`

Scratch files: all in `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4673/`
- the parser: `parse_4673.py`, `parse_head.txt`, `parse_base.txt`, `ARCH_base.md`, `ARCH_sabotage_paren.md`
- the test runs: `green_aw_am.txt`, `green_criteria_seal.txt`, `green_suite_integrity.txt`
- the commit: `commit_msg.txt`, `manifest.txt`, `numstat.txt`, `diff.txt`
- the checks: `marks_base.txt`, `marks_head.txt`, `tam_base.py`, `volumes_before.txt`, `volumes_after.txt`
