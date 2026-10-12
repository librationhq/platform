*Saved verbatim by the orchestrating hand from worker 4982's SubagentHandback message (; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:19 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4982: ruling 123's second door over the re-binding `9a16394b5` (its parent is `9279bf362`), branch `claude/led3-shadow-refusal-4873` at `f8ff567d8`. I built none of it. W's `status --porcelain --ignored` gave 0 lines before and after, and HEAD did not move. The clock read 15:17 IST (`date`).

**1. Each file.** `git diff --stat 9279bf362 9a16394b5` touches only `tools/stranger_sources.json` (+3 −2). `9a16394b5..f8ff567d8` touches only `exchange/CHECKER_CHANGES.md` (+46). Neither touches a SEALED file (`tools/session.py:108`). For each moved file, both diffs are empty and the sha256 is the same at all three commits:
- `tools/stranger.py` `616ab946…` is what doors 4909, 4910 and 4911 judged at `9279bf362`; all three signed SAFE.
- `test_capability_ledger.py` `66defa4a…` and `tools/ledger_disposition.py` `b990539e…` are LED-2's bytes, unchanged since `5394d7f0e`. Doors 4867, 4868 and 4869 signed SAFE there; 4869 answered NO and lists both values at `DOOR-LED2-c-ruling123.md:19–20`.

**2. Checks lost and gained.** My AST walk counts, per def, the `assert*`/`fail*` calls, `assert` statements and `raise` statements (`ast.unparse`). "Previous" means the blobs that `9279bf362`'s index `288e0021…` binds, which are `73280ee01`'s. The guard was not bound before.
- `stranger.py`: 18 → 21, **0 lost**. Gained: three raises in `check_source`. The one deleted line is the set's closing brace; the guard was added to `required_files`.
- The checker: 13 → 15, **0 lost**. Gained: rule 25's `assertEqual` and its `raise`. The three deleted lines are all `#:` comments.
- The guard: 21 → 21. Its diff changes only the docstring and two comments.
- `test_stranger.py` (not bound): the `assert*` calls run 99/103/106/114 over tests 34/35/35/38, the same figures as doors 4886, 4889 and 4890 and the maker. 0 lost.

This agrees with door 4889 (S1–S4 unchanged) and door 4910 ("No check was removed"). Door 4910's hard-link widening (its A1) is measured against `a0b48b8a8`. The previously bound `e5bb2bbf` had no shadow clause at all, so against it nothing is lost.

**3. The register.** 15 keys, no duplicate keys, 15 distinct values. All 15 equal their blobs at `9a16394b5` and at `f8ff567d8`. One key added (the guard), none removed, two changed. `reviewed_base` and `required_ids` are unchanged. `cmp` against the postimage gives 0; the file is 2706 bytes, `e888bba8…`.

**4. The revert, driven** in a sparse local clone with the walled paths absent (since deleted):
- `revert f8ff567d8 9a16394b5`: rc 0. The index is `288e0021…` and the tree equals `9279bf362`, so `stranger.py` stays at `616ab946`.
- The entry's whole unit, #9 back to #1: rc 0. The index is `288e0021…`; `stranger.py` is `400c8970`, the checker `66defa4a`, the guard `b990539e`. The tree equals `5394d7f0e` (diff 0).
- `REGISTER.inverse.diff` at the tip: check 0, apply 0. The result is `288e0021…`, and `cmp` against `9279bf362`'s register gives 0.

## The second door's answer
It binds no unreviewed bytes: each moved value is a reviewed blob, byte-identical from `9279bf362` to the tip. It does not weaken the instrument: no check is lost, coverage gains one file and drops none, and the reverts are exact.
NO

## BLOCKING
**None.**

## Advisory
- **A1. `9a16394b5`'s commit message credits `stranger.py`'s move from `e5bb2bbf` to `616ab946` to "LED-3 and LED-4".**
  - The step from `e5bb2bbf` to `400c8970` is LED-2's (`DOOR-LED2-c-ruling123.md:21`). The entry itself has this right.
- **A2. The brief's "two commits" is the maker's report (`M-LED34…:55`), not the entry.**
  - The entry reverts nine commits. Only that revert returns the files to LED-2's blobs. The two-commit revert gives back `9279bf362`, which is the refused state.

## Could not verify
- I ran no tests; none were named. The after-state "OK" is the maker's and door 4911's.
- I did not run Linux, Python 3.12, CI or anything remote.

SAFE
