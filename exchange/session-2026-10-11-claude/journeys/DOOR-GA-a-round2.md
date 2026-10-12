*Saved verbatim by the orchestrating hand from worker 4990's round-2 SubagentHandback message (DOOR-GA-a re-check over 5b292902; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:40 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4990, round 2 — Gate A for the fake, `claude/gate-a-fake-4957` at `5b292902` (five commits over `44060bf5`). Report-only; I edited nothing. `git status --porcelain --ignored | wc -l` gave 0 before and 0 after. There are 0 containers for 4990 at the end, and the scratch directory is deleted.

**1. My four advisories, checked against the bytes.**
- **A1 (the sheet did not warn about the intake worker): answered, and the new clause is true.**
  - `intake/worker.py:265-266` reads `SPINE_DATABASE_URL`.
  - I re-measured at the tip: `spine_app` has DELETE on no relation in schema `spine`. Its only DELETE rights are on `intake_meta.content_keys` and `intake_meta.report_meta`, both from 0116.
  - The damper's drain is a DELETE (`damper.py:980`, `:1103`).
  - "Does not drain" rests on that refused DELETE (INV-L's probe), not on a run of the intake worker.
  - The line is now marked "(DRAFT, awaiting his word)".
- **A2 (the grant inherited): answered.** The grant now reads `GRANT spine_console_reader TO spine_app WITH INHERIT FALSE, SET TRUE;`.
- **A3 (the `queue.py` wording): answered, and I re-drove the new claim under the narrowed grant.**
  - A login that is a member of `spine_app`, connected plainly (`current_user = session_user = door_probe_login`): `read_queue` OK, `read_evidence` OK.
  - The same login with the startup option `role=spine_app` (`spine_app` / `door_probe_login`): both reads OK.
  - A login that is not a member gets the new refusal text verbatim.
- **A4 (the 0129 count): answered.** I re-ran the maker's `for-each-ref` loop and got the same seven names with the same per-ref counts (3/9/1/2/2/2/1), now over 726 refs (the maker counted 721; refs have moved since).

**2. The narrowed grant, on a fresh database (PostgreSQL 18.6).**
- `pg_auth_members` (role, member, admin, inherit, set):
  - `('spine_console_reader','postgres',False,True,True)`
  - `('spine_console_reader','spine_app',False,False,True)`
- `pg_has_role` for `spine_app` on the reader:

| spelling | MEMBER | USAGE | SET |
|---|---|---|---|
| tip (INHERIT FALSE, SET TRUE) | True | False | True |
| round-1 spelling | True | True | True |

- `spine_app`'s 595 table-privilege cells are identical under no grant, the tip's grant and the round-1 grant (all three hash to `fc1a384b2fce`).
- The 121 function rights, 10 schema rights, 63 policies and 77 row-security rows are also identical across all three.
- So INHERIT FALSE changes no cell, and `test_access_matrix` is green.

**3. The witness's new step 0.**
- The witness is green at the tip.
- **The maker's sabotage:**
  - The brief's "line 97" (`44060bf5` numbering) is line 98 at the tip, because `f8625b7c` added a docstring line. I deleted it by its content, in a scratch export.
  - I also removed the grant from the migration.
  - Result: red at step 0, `AssertionError: Tuples differ: ('postgres', 'postgres') != ('spine_app', 'spine_app')`, naming `packages.spine.api.app`. `Ran 1 test in 22.012s`, `FAILED (failures=1)`.
- **The same sabotage over the round-1 witness:** `Ran 1 test in 24.600s`, `OK`. So the new step catches something no other step did.

**4. Entry 32's round-2 note, line by line.**
- These parts are true:
  - the #5–#9 commit mapping;
  - the 4991 A1 sabotage and its red;
  - "the other seven steps are unchanged";
  - the membership pin is unchanged;
  - the A3 measurement;
  - the A1 clause;
  - the A4 command and counts;
  - the revert line.
- The ceiling quotes match 4991's report (`DOOR-GA-b-64b.md:67`, `:68`).
- The doors line's quote of my round-1 report is verbatim against `DOOR-GA-a-ordinary.md:50`. BLOCKING "None." (`:68`), `SAFE` (`:86`) and A1–A4 are all correct.
- 4991's quoted line matches `DOOR-GA-b-64b.md:16` (the trailing colon is dropped).
- The exceptions are A1–A3 below.

**5. The modules, all OK at the tip:**
- the witness: 1 test, 23.680s
- `test_console`: 54 tests, 19.328s
- `test_migrations`: 10 tests, 0.428s
- `test_schema_immutability`: 5 tests, 23.298s
- `test_access_matrix`: 6 tests, 26.171s
- `test_suite_integrity`: 6 tests, 43.748s
- `archmap --check`: `byte-equal to regeneration`

## BLOCKING
**None.**

## Advisory
- **A1. The note credits door 4990 with a measurement it did not make.** It says "Door 4990's probe of `pg_auth_members` on a fresh database at #6". Door 4990 measured nothing at #6; the maker's own report (§2) shows the maker ran that probe.
  - I have now reproduced the same rows at #9, where the grant line is byte-identical (#9 changed only comment lines in the migration).
  - Suggested wording: "maker 4957's probe at #6; door 4990 reproduced it at #9".
  - This is row E-5's class, and a records door may weigh it more heavily than I do.
- **A2. "Ruling 240's spelling for a role granted to the app role" claims more than ruling 240 says.** The phrase appears in the migration header, the allowlist reason and the note.
  - Ruling 240 (`RULINGS_2026-10-11.md:25`) rules only on FD1c's cleanup role ("NOINHERIT when granted to spine_app at Gate A"), and it names no SET option.
  - Better: "the spelling ruling 240 chose for FD1c's cleanup role, applied here by analogy".
- **A3. Two places still quote the old grant, and one sentence contradicts itself.**
  - The sheet line still quotes the grant as `GRANT spine_console_reader TO spine_app`, and the entry's "Why" bullet as `GRANT spine_console_reader TO spine_app;`. The migration now reads `… WITH INHERIT FALSE, SET TRUE;`.
  - The "Why" bullet is fine under append-only, because the note records the change. The sheet, which the founder acts from, should match the statement.
  - "Nothing earlier is rewritten; entry 32's intro and doors line are corrected in #9" contradicts itself. The intended meaning is "no commit is rewritten".
- **A4. `test_access_matrix` leaves its database container behind.** Its `tearDownClass` (`test_access_matrix.py:127-128`) never calls `stop_db`.
  - My run left `spine-intake-test-pg-4990` behind, and I removed it.
  - This is older than the branch: the module is unchanged since `a2eed0dfb`.

## Could not verify
- CI's Python 3.12 (I ran 3.14.3); not the same oracle.
- The maker's timings.
- `db/apply_harness.py` (not named in the brief).
- The intake worker run end to end on the login.
- Whether the founder accepts the DRAFT sheet line and its hand-back phrase (his word).

SAFE
