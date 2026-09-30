*Saved by the orchestrator from bypass door 4722 (re-check: the second journey-1 re-binding)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# BYPASS DOOR 4722: the second re-binding of journey 1 (ruling 123), words-only commit `5e1e4c4f`

## Basis
- **What I judged.** `5e1e4c4fba7aca116259e7f2c5417853cdde903e` (tree `aecf8e88…`), whose parent is `6d4a0260`. It is the tip of `claude/gh-ride-back-windows-end-4721`, verified with `rev-parse`.
- **The commit touches five paths** (numstat, measured):
  - `console/holds.py` 8/1
  - `test_console_holds.py` 13/1
  - `test_journey_1_member_reports.py` 18/7
  - `test_verification.py` 11/3
  - `tools/stranger_sources.json` 1/1
- **Where I ran.** My own detached worktree `S/4722/wt`, made from W2's store at `5e1e4c4f`, now removed. No container was used. S = the session scratchpad.
- **Scripts.** My own, in `S/4722/`:
  - `bound2.py`: my earlier `bound.py` with the two revisions changed;
  - `c123b.py`: my earlier `c123.py` with the cases changed; it builds its roots from git objects and edits no tree;
  - `astcmp2.py`: new.
- **What I read.** Maker 4721's `REPORT-r2-words.md` in C, and its logs under `S/4721/runs/`.
- **Clock.** 12:56–12:58 IST by `date`.

## Ruling 123, answered
NO

- **The one moved digest equals the file.** The journey-1 digest `ce73feed…` → `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d`, which is `shasum -a 256` of `test_journey_1_member_reports.py` at `5e1e4c4f`.
- **Nothing else in the contract moved** (`bound2.py`, `6d4a0260` → `5e1e4c4f`):
  - the other 13 files: `git diff --quiet` exit 0, and each equals its digest;
  - `reviewed_base`, the 6 `required_ids`, and the key and file order are unchanged;
  - the only moved digest is journey 1's.
- **The instrument itself is unchanged.** `tools/stranger.py` and `stranger_capture.py` both give `git diff --quiet` exit 0.
- **`check_source()`, reproduced (`c123b.py`):**
  - `5e1e4c4f` contract over `5e1e4c4f` files → `PASS — 14 files, required_ids 6`;
  - `6d4a0260` contract over `5e1e4c4f` files → `REFUSED — source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`;
  - `5e1e4c4f` contract with `6d4a0260`'s journey-1 file → REFUSED, the same line, so the new digest binds only the new bytes;
  - control, `6d4a0260` contract over `6d4a0260` files → PASS.
- **The refusal was recorded first.** The maker's `S/4721/runs/cs-refused.log` carries that REFUSED line, with mtime 12:48:40 IST. That precedes `cs-pass.log` (12:48:49) and the commit (12:54:36 IST).
- **The file's diff is words only.**
  - The AST is equal with docstrings neutralized; comments are never in an AST.
  - Assert calls 96 → 96.
  - `SESSIONLESS` is equal as a set (23 entries); no entry moves.
  - The changed lines are the module docstring's POST list ("~~four~~ five", with the new route named), the `#:` comment above `SESSIONLESS` (both of its lists gain the route), and the route's own `#:` note. The note keeps its two old sentences struck (`~~every refusal is the unknown token's 404 bytes~~`, `~~returns only the seated thank-you~~`) beside their corrections.
- **The corrected note is true of the route's bytes.**
  - A UUID-shaped refusal is the 404 bytes; my probe at `6d4a0260` got the 404 for an unknown UUID, and W-TOK drives the other kinds.
  - A non-UUID token is 422 before any read; my probe at `6d4a0260` got 422 `uuid_parsing`, and `app.py` is unchanged here.
  - The success page is `thanks()`: the safety line, the thank-you and the mark.
- **My earlier A4 is cured.**

## The witness file's words
- **Assertions and apparatus unchanged.** By AST with docstrings neutralized, `test_verification.py` is equal: RideBack is equal (266 assert calls, 59 methods), RideBackWindowsEnd is equal (42, 6), Attestation is equal, and the module has 413 → 413 assert calls.
- **Can-it-fail control.** The same script over `923b9b40` → `6d4a0260` reports inequality for journey 1, `holds.py` and `test_verification`, and assert calls 371 → 413. It then stops with a traceback, because RideBackWindowsEnd does not exist at `923b9b40`.
- **The diff is two hunks.**
  - W-TOK's σ sentence in its method docstring: the old wording is struck and kept, and the restatement ("both places … either alone stays green") is backed by makers' logs. 4718's both-sites run was red at `:1694`. 4721's `receivable`-alone run, `S/4721/runs/sigma/TOK2-alone.log`, ended `OK` (its diff drops only `receivable`'s window clause). I did not re-run either.
  - A three-line comment above the `locals().update` line.
- **What the comment says is true.**
  - It silences RideBack's inherited `test_*`, so only C1–C4 run in the subclass.
  - The name-comparing collection guard cannot see it; I measured this earlier, since RideBack's names stay collected under RideBack.
  - A `test_*` defined above that line with a RideBack name is silently dropped. That follows from the class-body binding; I reproduced the binding on 3.12 and 3.14 earlier.
  - It names one blind guard. Door 4720's U-CU A1 also names the database guard; the comment omits that one. This is a small omission, not a false statement.
- **The other two changed files** (`console/holds.py`, `test_console_holds.py`) are also AST-equal (docstring-only; assert calls 0 → 0 and 135 → 135).

## Anything new
- `archmap --check` gives exit 0: "byte-equal to regeneration".
- The walls give `git diff --quiet` exit 0 over `api/`, `ride_back.py`, `worker.py`, `exchange/`, `ARCHITECTURE.md`, `.github`, `evals`, `tools/session.py` and the sealed files.
- No new finding. As the maker discloses, the same stale "no production caller" claim remains at `test_console_holds.py:1107` and `test_lifecycle.py:983`; those are words owed later.

## Closure
- Worktree removed (`remove=0`), absent from `worktree list`, and clean before removal.
- No container, and volumes are equal to my pre-state.
- W2's HEAD `e07a3e9b` and the branch tip `5e1e4c4f` are unchanged.
- I pushed nothing and wrote nothing under `exchange/`.
- No harness refusal and no slip this round.
- Cost: one door, about 2 minutes of wall clock; tokens not measured.

SAFE
