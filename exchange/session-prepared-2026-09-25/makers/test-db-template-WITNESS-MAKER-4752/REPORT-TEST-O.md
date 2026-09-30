*Saved by the orchestrator from maker 4752 (template-DB witnesses, addendum test_o)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# MAKER 4752, addendum: the settings-file witness (test_o), as the coordinator asked

## Summary

- **New commit:** `91dbcdbfe76759b676ab5ffca2fa967e2a4a7f58` — "test: a system setting written without a reload forces the loud rebuild and does not reach the next class (the settings-file witness, test_o)".
- **Branch and tip:** `claude/test-db-template-witness-4752`, now at `91dbcdbf`, tree `7f7626eb80b3e520ebeb230021f41f36ef7cbc7d`, on top of `04080016`. **Not pushed.**
- **Branch range from `aec4670b`:** `4c2db1fa`, `f4424ff8`, `04080016` (the map), `91dbcdbf`.
- **The new test**, `TheTemplateClone.test_o_a_SYSTEM_SETTING_written_without_a_RELOAD_is_REBUILT_away`:
  - It runs `ALTER SYSTEM SET work_mem = '7MB'` through the class's own DSN, with no reload.
  - It then starts the next class.
  - It asserts that `SELECT count(*) FROM pg_file_settings WHERE name = 'work_mem'` reads `[(0,)]` in the next class's cluster.
  - It then asserts the rebuild line: the plan's §1.2 prefix and "moved since the seal".
  - It uses the same `assertLeftoverGone` helper as the other leftover legs.
- **Untouched:** `db_util.py` (sha256/16 `1fdd84c38d3f3dd0`).

## The witness

- **Its first red at the base (today's fixture), from the whole-module run below:**
  - It FAILs at `assertRebuilt` (helper line 201, called from test_o's line 409), with: `AssertionError: Regex didn't match: 'db_util:\ building\ the\ template\ in\ spine\-intake\-test\-pg\-4752:\ .*moved\ since\ the\ seal' not found in '' : the next class was not given a rebuilt template, or the rebuild was silent`.
  - The rebuild-line half is the red one.
  - The leftover half (line 199, `[(0,)]`) passed first. It is **green by construction at the base**, because the base gives the next class a new container.
- **On the prototype**, which lacks the settings-file term (the sabotage that must redden it once the builder adds the term), it FAILs at the leftover assertion (line 199): `AssertionError: Lists differ: [(1,)] != [(0,)]`.
  - The prototype's fingerprint reads `pg_settings`, which does not move before a reload.
  - So no rebuild fires, and the settings file reaches the next class.
- **What it forces on the builder:** the settings-file view (`pg_file_settings`) in the sealed state, as the hand's A1 adjudication adds it.

## Evidence (each run through `<S>/4752/run.py`, worker 4752, rooted in my worktree, with the interpreter's own exit status)

- **The module at the base fixture** (bytes `789ef6be5b83b19e…`, the same before and after the run, equal to the committed blob):
  - Result: `Ran 15 tests in 421.179s` / `FAILED (failures=12, errors=1)`, wall 421.4 s, load 2.54 → 11.36 (other agents ran concurrently).
  - This matches my table:
    - FAIL: a, b, c, e, f, g, h, i, j, k, m at their named assertions as before, plus o at `assertRebuilt`.
    - ERROR: l, with `TypeError: start_db() got an unexpected keyword argument 'fresh_cluster'`.
    - Passing, green by construction: d and n.
- **The prototype run** at `91dbcdbf`, clean tree: `Ran 15 tests in 221.539s` / `FAILED (failures=5)`, wall 221.7 s.
  - c: `1 != 0 : a row written into the template after its seal reached the next class`
  - i: `[(True,)] != [(False,)]`
  - l: `assertRebuilt` (the prototype gates its line on `_SEALED`)
  - m: container id `!= ''`
  - o: `[(1,)] != [(0,)]`
  - The other ten are green.
- **Incumbents at `91dbcdbf`:**
  - `test_suite_integrity`: `Ran 6 tests in 36.000s` / `OK`, wall 36.2 s.
  - `test_archmap`: `Ran 13 tests in 4.977s` / `OK`, wall 5.1 s.
- **Map:** `python3 -B tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (rc 0). The map lists test files by name only, so it did not move and was not regenerated.
- **`git diff --stat 04080016`:** `packages/spine/tests/test_zero_leak_template.py | 22 ++++++++++++++++++++--` / `1 file changed, 20 insertions(+), 2 deletions(-)`.
  - The work manifest is `20	2	packages/spine/tests/test_zero_leak_template.py`.
  - The file is now 416 lines, sha256/16 `789ef6be5b83b19e`.
- **Against the base `aec4670b`:** 2 files changed, 418 insertions(+), 1 deletion(-).
- **Trailer:** one contiguous paragraph, as before.
  - Landing-Basis as the unit brief gives it.
  - Exactly one `Claude-Session: https://claude.ai/code/session_013AbZj4T1ENzVnQQK4eUre6` (counted by grep: 1).
  - `Co-Authored-By: Claude Fable 5.1` and `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Text updated, and what was not there to update

- **Module header, the list of witnesses:** now ends "…a container left behind by the process that built it; a system setting written without a reload".
- **Module header, the ceilings:** "the container's own filesystem (a superuser's server-side `COPY … TO PROGRAM`), except the settings file, which test_o witnesses through `pg_file_settings`". The settings file never stood in that list by name; it sat inside "the container's own filesystem", which is where `postgresql.auto.conf` lives.
- **The class docstring's count: there is none.** The request is wrong against the bytes here: neither the class docstring nor the header states a test count. I added none rather than invent one. The only counts in the file are in SQL, and one comment relays the plan's "35-plus" classes that never call `stop_db()`.
- **The register-entry draft now reads:**
  - The heading: "…the per-worker template's witnesses: **fifteen** tests that a clone carries nothing from one class to the next…".
  - "What changed": `TheTemplateClone`, **15 tests**, commits `4c2db1fa`, `f4424ff8` and `91dbcdbf`, plus the map `04080016`.
  - "The control": at `aec4670b`'s fixture `Ran 15 tests` `FAILED (failures=12, errors=1)`; on the plan's prototype `FAILED (failures=5)` (c, i, l, m, o).
  - "Disclosed ceilings": the container filesystem **except the settings file**, an advisory lock on another database, and a reconnecting leaked child. The design hunks no witness catches lose `pg_file_settings`; they still include `pg_tablespace`, role object ids, and an exit hook facing a container replaced by another path.
- **Build cost:** test_o adds one build at the build (a rebuild after the setting), which is 15.2–23.18 s at the plan's and door's b values.
  - My module alone is therefore 16 builds at the build (15 in a shard, if its setUpClass clones).
  - That is +8 over the plan's seven. The projection for shard 4 rises by one build.

## Revert

`git revert --no-edit 91dbcdbfe76759b676ab5ffca2fa967e2a4a7f58 0408001683dc4e1f6f2556d3f77c07f481996595 f4424ff8cfa2f99fbf77a17328bc53be294d9d78 4c2db1fafc2fa27eb4dd8424a8af34573fc7460b`, together with U2's revert, never U1 alone before U2 (door 4750's A10).

## Closure

- **Worktree:** clean at `91dbcdbf`; `git status --porcelain` shows 0 lines.
- **Container:** the prototype has no exit hook and left my container up, so I removed it with its volume: `docker rm -f -v spine-intake-test-pg-4752`, rc 0. `docker ps -a --filter name=spine-intake-test-pg-4752 -q | wc -l` now gives 0. I touched no other container.
- **Scratch:** only under `<S>/4752/`: `red-base-o.log`, `proto-full3.log`, `tip2-*.log`, `msg4*.txt`, and `runs.jsonl` appended.
- **Refusals:** the harness refused nothing.
- **Push:** none.
- **Clock:** 22:54:03 IST, from `date`.
