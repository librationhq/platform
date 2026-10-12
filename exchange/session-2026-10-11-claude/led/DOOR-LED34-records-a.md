*Saved verbatim by the orchestrating hand from worker 4981's SubagentHandback message (DOOR-LED34-records-a, the ordinary door; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:34 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4981: records round on LED-3 and LED-4. Subject: branch `claude/led3-shadow-refusal-4873` at `f8ff567d8`. I built none of it. The worktree printed 0 lines of `status --porcelain --ignored` before and after, and has 0 `__pycache__` directories. I used Python 3.14.3 and ran no Docker container (0 named 4981). Scratch was `/private/tmp/claude-501/4981/`, deleted at 15:24 IST (`date`).

**Digests** (`shasum -a 256` of the git blob and of the worktree file, all 15 at `f8ff567d8`)

| file | index | blob | file | at `9279bf362` |
|---|---|---|---|---|
| test_capability_ledger.py | 66defa4a | EQ | EQ | dc209f8b (moved) |
| tools/ledger_disposition.py | b990539e | EQ | EQ | absent (added) |
| tools/stranger.py | 616ab946 | EQ | EQ | e5bb2bbf (moved) |
| the other 12 | unchanged | EQ ×12 | EQ ×12 | same |

- The register is 2706 bytes with sha256 `e888bba8…dc30`. `cmp` against door 4911's postimage (at `9279bf362`) gives 0.
- Against door 4890's postimage `63d7cf94`, only `25c25` differs (stranger.py).
- `reviewed_base` and `required_ids` are equal. `9279bf362..f8ff567d8` changes exactly two paths, `46 0` and `3 2`.

**Caller (scratch archive)**
- Red, on `9279bf362`'s index `288e0021`: rc 1, `packages.spine.tests.stranger_capture.Refused: source contract coverage changed`.
- Green, on the new index: `check_source OK; files bound: 15`, rc 0.
- Modules, run in the worktree with the brief's command, each rc 0:
  - `test_stranger`: `Ran 38 tests in 5.788s` / `OK`
  - `test_capability_ledger`: `Ran 4 tests` / `OK`
  - `test_suite_integrity`: `Ran 6 tests` / `OK`
  - `archmap --check`: `byte-equal to regeneration`

**Inverse diff (scratch copy of the tip):** `--check` 0, `apply` 0, sha `288e0021…`, `cmp` 0. After it, `test_stranger` gives `FAILED (failures=9, errors=46)`, and all 55 failure blocks name "coverage changed".

**The entry, line by line**
- **Preamble, What changed, Why:** true. The range numstat, the per-commit numstat, the digest chain 400c8970→15656906→e8e8c995→616ab946, the four test names and the HANDOFF citations all match the bytes.
- **The assertion figures:** false as worded (A1).
- **The refusal:** true, but in the maker's words rather than the doors' headings (A2).
- **The controls:** true. Every quoted red matches its cited line.
- **Ruling 123's five conditions:** true. The maker's own refusal-first run is not established, but I reproduced its state.
- **Checks before and after:** true (9, 8 and 15 rows).
- **Doors:** true. The nine verdicts and the line citations hold. The independence sentences stand at lines 7, 7, 7, 7, 5 and 5, and doors 4885, 4889 and 4910 have none.
- **Ceilings:** every one of the 46 advisories appears, but two are sorted wrong (A3, A4).
- **Revert:** true on this branch (A5).
- **Fictional data:** main's `non_fictional_pii` over the 46 added lines gives `[]`. My grep for account paths, emails and walled names finds 0. No founder words appear beyond the basis clause.

## BLOCKING
**None.**

## Advisory
- **A1. The stated definition does not produce the figures.** The four sources and 99/103/106/114 count the whole module, which includes two helper methods.
  - Counting test methods alone gives 97/101/104/112.
  - Corrected line: "Assertions (`assert*`/`fail*` calls plus `assert` statements anywhere in the module, door 4885's definition; one each in the helpers `populated_capture` and `rewrite_synthetic_stream`): 99, 103, 106 and 114 over 34/35/35/38 test methods; in test methods alone, 97/101/104/112."
- **A2. The refusal is described in the maker's words, the §8 relay species.** Corrected line: quote the three headings.
  - 4884: "The root-semantics change disarms the oracle's only witness of the source contract's digest clause."
  - 4885: "The oracle's only witness of the digest comparison is weakened: gutting S3 was red at BEFORE and is green at AFTER."
  - 4886: "LED-3 masks the oracle's only witness of the digest refusal."
- **A3. The CI-silence ceiling drops door 4909's hedge (§3.17).** Corrected line: append "door 4909 only simulated CI's subTest set, on macOS, and ran no CI (`DOOR-LED4-a-ordinary.md:59`, `:135`)".
- **A4. Two advisories are mis-sorted.**
  - Door 4884's A3 is filed under "Fail-closed oddities". Its route rests on `stranger.__file__`, which a shadow module controls; the door reasoned this and did not drive it. It belongs among the open routes.
  - `HANDOFF.md:138` ("No door has read this") and door 4911's A1 (whose HANDOFF cure was not appended) are not named as superseded or standing.
- **A5. Landing mechanics.**
  - LED-2's `679c23255` and `a484ed2c8` sit beside this branch: both append `## 32` at line 746, and both re-bind the same lines of the register. This is the E-7 species: whichever lands second needs a re-cut.
  - On this branch alone, the unit-whole revert lands on the state of `5394d7f0e`, where the caller refuses (`coverage changed`, driven).
  - The revert also includes #9, which would remove this entry from an append-only register.
- **A6. Two citations are untracked at the tip:** `RULINGS_2026-10-11.md:5` and `FOUNDER-BATCH:146`. The entry discloses the untracked state only for `led/`.

## Could not verify
- That the harness admitted the maker's Edit, and the maker's own timed runs.
- Linux, Python 3.12, CI, the full oracle, and the replay child that needs a database.
- My slips:
  - three `cd "<scratch>" &&` chains, which ran only in scratch;
  - one caller run read through `| tail -1`, with its rc not captured;
  - one walled-path count printed a number only.

SAFE
