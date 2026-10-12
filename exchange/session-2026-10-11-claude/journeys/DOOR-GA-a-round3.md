*Saved verbatim by the orchestrating hand from worker 4990's round-3 SubagentHandback message (DOOR-GA-a over 1868dfc0; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:57 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4990, round 3 — Gate A for the fake, `claude/gate-a-fake-4957` at `1868dfc0` (two commits over `5b292902`: `eab37a8c` changes `test_console.py` +20 −0; `1868dfc0` changes the migration +4 −3, the sheet +1 −1, `CHECKER_CHANGES.md` +19 −3 and `test_migrations.py` +2 −1). Report-only; I edited nothing. `git status --porcelain --ignored | wc -l` gave 0 before and 0 after. There are 0 containers for 4990 at the end: I did not run `test_access_matrix` this round, since it is not on the module list. The scratch directory is deleted.

**1. My four round-2 advisories, checked against the bytes. All four are answered as I asked, and each new sentence is true.**
- **A1 (credit for the probe):** the round-2 note now reads "Maker 4957's probe of `pg_auth_members` on a fresh database at #6 (door 4990 reproduced it at #9; …". The round-3 note adds "Door 4990 measured nothing at #6." Both are true.
- **A2 (ruling 240):** all three places now read "the spelling ruling 240 chose for FD1c's cleanup role, applied here by analogy". The three places are the migration header, the allowlist reason (`test_migrations.py:616-617`) and the round-2 note.
  - `git grep -F "ruling 240's spelling"` at the tip finds only the round-3 note, where it quotes the old words.
  - The message of `2892fdb4` keeps the old words (its line 5), as the note discloses. History is unchanged.
- **A3 (the old grant quoted):**
  - The sheet line now quotes `GRANT spine_console_reader TO spine_app WITH INHERIT FALSE, SET TRUE;`, which is the migration's statement exactly.
  - The "Why" bullet is kept as written at #2 (append-only), and the note says so.
  - The self-contradicting sentence now reads "No commit is rewritten; entry 32's intro and doors line are edited in place in #9".
- **A4 (`test_access_matrix` leaves its container):** recorded as a ceiling, with `test_access_matrix.py:127-128`, and described as older than the branch. True: the module is unchanged since `a2eed0dfb`.

**2. The added assertion (`eab37a8c`).**
- It reads `pg_auth_members` (member, admin, inherit, set) for `spine_console_reader` and asserts equality with `sorted([(applier, False, True, True), ("spine_app", False, False, True)])`.
- The existing membership assertion is byte-identical. The test from its `def` through the end of the old assertion (34 lines) hashes to `86810850559d8a66` at both `5b292902` and `1868dfc0`, and the diff is +20 −0.
- **Red, reproduced in a scratch export:** with `WITH INHERIT TRUE, SET TRUE` planted, the test failed with `AssertionError: Lists differ: [('postgres', False, True, True), ('spine_app', False, True, True)] != [('postgres', False, True, True), ('spine_app', False, False, True)]`. `Ran 1 test in 43.573s`, `FAILED (failures=1)`.
- **The assertion has signal.** Door 4991 measured that this planted grant passed `test_console`, `test_migrations` and `test_access_matrix`. The witness was also green on the inheriting grant (my round-1 run). So no other check catches this sabotage.
- **The bypass answer:** the assertion admits exactly the two named rows. A third member, a lost member, a second row from another grantor, or any changed option (ADMIN included) turns it red. It weakens nothing.

**3. The entry's round-3 note, line by line.**
- These parts are true:
  - "re-checked `5b292902`; each is SAFE with no blocking finding";
  - the #10/#11 mapping;
  - the list of passages edited in place.
- **The before/after quotation of the checker change matches the bytes:**
  - the existing assertion (quoted in condensed form);
  - the SQL, concatenated exactly as in the code;
  - the added `assertEqual`;
  - "no ADMIN, INHERIT, SET" for 0015's plain grant, which I measured in round 1 as `(False, True, True)`.
- 4991's measurement is quoted verbatim from `DOOR-GA-b-round2.md:32`.
- **The doors line:**
  - My round-2 line, "So the new step catches something no other step did.", is verbatim from `DOOR-GA-a-round2.md:40`. BLOCKING "None." (`:67`), `SAFE` (`:92`) and A1–A4 (`:70`–`:81`) are all correct.
  - 4991's line matches `DOOR-GA-b-round2.md:33` (bold stripped), with "None." (`:51`), `SAFE` (`:68`) and A1–A3.
- **Doors owed:** "one ordinary door and one ruling-64(b) bypass door, neither yet". That was true when #11 was written.
- **The ceilings:**
  - 4991 round-2 A3 is a faithful paraphrase of `DOOR-GA-b-round2.md:59`.
  - My round-2 A4 is stated accurately.
- The revert line is correct.

**4. The modules, once each at the tip, all OK** (times are slower this round because the machine was busier):
- the witness: 1 test, 49.690s
- `test_console`: 54 tests, 48.035s
- `test_migrations`: 10 tests, 0.540s
- `test_suite_integrity`: 6 tests, 47.622s
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`

## BLOCKING
**None.**

## Advisory
**None.**

## Could not verify
- CI's Python 3.12 (I ran 3.14.3); not the same oracle.
- The maker's timings.
- `test_access_matrix` at `1868dfc0` (not on this round's list; its file is unchanged by round 3).
- Whether the founder accepts the DRAFT sheet line and its hand-back phrase (his word).

SAFE
