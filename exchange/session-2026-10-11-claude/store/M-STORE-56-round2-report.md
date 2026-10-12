*Saved verbatim by the orchestrating hand from worker 4965's round-2 SubagentHandback message (M-STORE-56 corrections on doors 4994/4995; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:57 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4965, round 2: all nine items are done in three new commits on `claude/store-native56-4965`. The pinned record and every round-1 commit are untouched. Nothing pushed, nothing fetched, tree clean, 0 containers.

**Commits (numstat; lines and sha256 at the tip)**
1. `04a3ad30d` "the launch witness patches every way to start a process": `test_notification_activation_store_support.py` +6/−3 (1202 lines, `67325f6a8416ef1f`)
2. `f152a086f` "the entry's ceiling says 158 and names the reading": `test_notification_activation_store.py` +7/−4 (61 lines, `df3782d53542a5e9`). Comment only; `native56_drift` is unchanged.
3. `ec14db437` "register entry 32's round-2 note answers both doors": `exchange/CHECKER_CHANGES.md` +42/−0 (779 lines, `cab9f04e782538f4`). An appended dated note under entry 32; entry 32's own lines are not edited.

**Red and green for the widened launch witness (item 3)**
- With `os.system("/usr/bin/true")` planted in the entry, the old witness gave `Ran 1 test` / `OK`, so it missed the launch.
- The widened witness, run against the same plant, gave `AssertionError: Lists differ: ['os.system'] != []` and `FAILED (failures=1)`.
- `subprocess.Popen`, `os.posix_spawn`, `os.posix_spawnp` and `os.fork`, each planted alone, failed the same way and were named: for example `['os.posix_spawnp'] != []` and `['os.fork'] != []`.
- With the plant removed: `Ran 1 test` / `OK`. I restored the entry from a saved copy; `cmp` exited 0.

**Each item, and where it now stands**
1. **159 → 158.** `native56_drift`'s pin covers the whole record, so I did not touch the record; the correction is in the register note.
   - The note corrects ceiling (i), the pinned record's line 5 and my round-1 report's figure.
   - The `ponytail:` comment in the entry now says 158 (128 migrations and 30 package files).
2. **The reading of ruling 239.** Stated in the note, and pointed to in the `ponytail:` comment.
   - The record's eleven pins are what the ruling's "pinned input" names.
   - The 158 unpinned manifest rows are a named ceiling: drift there keeps the entry green, while the controller's own manifest check would refuse a re-run.
   - The founder's word is pending as batch item 24, and `native56_drift` is not widened.
   - The note gives the five-line widening as the cure. Measured against this tree it sees 161 rows, 158 unpinned, and drift `[]`.
3. **The launch witness** now patches all five launchers. The note quotes its before and after verbatim, with the red and green above.
4. **Verdict order.** `db5adbcda`'s message says "approved order"; the record's verdicts are actually sorted, because its JSON is canonical. `RUN-4965.json` keeps the approved order, and the message stands as history.
5. **Citations.** `RULINGS_2026-10-11.md` and `INV-H-deadline-producer.md` are not on main yet. The note says they land with R-2 and R-3, as you told me.
6. **Old digests.** `150ba9b0…` stays as history in 13 source-package records and the three `authority/*.json`.
   - I traced it with `grep -c` of each file name in the controller, the case caller, the entry and the support module.
   - The controller's only hits are on its `AUTHORITY_REFS` line (`:101`), which names the six original handbacks the binding supplies.
   - The support module reads `authority-index.json`, and through it the `authority/*.json`, only in schema-2 normal mode (`operate.py:148`). Normal mode has no gate caller.
   - The entry reads `native-source.json` for its selectors only.
   - The intent record's "after" values for the case caller, `operate.py` and the support witness are `df23c2d5c`'s; nothing reads them.
7. **Custody and image.** I wrote the custody line as the location class only and marked it hand-reported; I did not verify it.
   - The image I measured myself: `No such image: sha256:d3e1620b…` at 2026-10-11T16:51:03+0530, with Docker at `29.8.2 29.8.2`. I had measured `29.8.1` before the run.
   - A re-run therefore needs a Docker Hub pull, which waits on the founder (batch item 25).
8. **The brief's pointers.** Recorded as the hand's; nothing in the unit changed.
9. **The doors line** gives each door's verdict, a quoted line and its path, and says that one ordinary door and one 64(b) door are owed on the round-2 delta.

**Also in the note** (door 4995's further advisories): the authority.py re-pin, which entry 32 did not name (4995 A4); and that a refusal can show up as an ERROR rather than a FAILURE (4995 A5), which is disclosed, not cured.

**Runs** (`SPINE_TEST_WORKER=4965`, local Python 3.14.3, once each)
- `test_notification_activation_store`: `Ran 1 test in 0.004s` / `OK`
- `test_notification_activation_store_support`: `Ran 46 tests in 1.494s` / `OK`
- `test_suite_integrity`: `Ran 6 tests in 49.945s` / `OK`
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0
- Person-data scan of the added lines in `git diff --text -U0 1c3493671` (CHECKER_CHANGES 42 lines, entry 7, witness 6): `[]` for each file, and 0 account-path hits.

**Revert, newest first:**
- `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-native56-4965" revert --no-edit ec14db437 f152a086f 04a3ad30d`
- Each of the three also reverts alone, in that order.
- The round-1 revert line still applies after these three.

Branch sha (local, not pushed): ec14db437a58dd98a3955be79516e13b640fa83c
