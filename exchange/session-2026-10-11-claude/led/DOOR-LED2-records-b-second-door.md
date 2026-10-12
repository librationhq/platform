*Saved verbatim by the orchestrating hand from worker 4972's SubagentHandback message (; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:10 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 4972: second door under ruling 123 over the re-binding `679c23255` (branch `claude/led2-guard-witness-4861` @ `a484ed2c8`)

I built none of this. W = `/Users/deepankerseth/Work/.libration-platform-worktrees/led2-guard-witness-4861`. `status --porcelain` printed 0 lines before and after, and HEAD stayed at `a484ed2c8`. Scratch was `/private/tmp/claude-501/4972/`, deleted at 15:06:59 IST (`date`). I opened no walled path.

**Per-file comparison (mandate 1, 3).**
- **Which commits touch what.** `git diff --name-status 5394d7f0e 679c23255` printed only `M tools/stranger_sources.json`. `679c23255..a484ed2c8` printed only `exchange/CHECKER_CHANGES.md`. That file is numstat `47 0`, a pure append (the old file is a byte prefix of the new one, `cmp` rc 0), and it is unbound (0 hits in the index).
- **The index changes.** Two digests change: the checker `dc209f8b…`→`66defa4a…` and `tools/stranger.py` `e5bb2bbf…`→`400c8970…`. One is added: `tools/ledger_disposition.py` `b990539e…`. None is removed, the other 12 are unchanged, and `reviewed_base`/`required_ids` are equal. That is 14→15.
- **Bound files unchanged since the reviewed tip.** `git diff --quiet 5394d7f0e 679c23255 -- <f>` gave rc 0 for each of the three files, and so did `5394d7f0e a484ed2c8`.
- **Every digest matches the reviewed bytes.** My script recomputed all 15 digests against the blobs at `5394d7f0e`, `679c23255` and `a484ed2c8`. Mismatches: `[]`.
- **It is the postimage the doors reviewed.** The index blob at `679c23255` is `0d1d95c7…`, the same git blob as `5394d7f0e:exchange/led2-guard-binding-2026-10-11/REGISTER-POSTIMAGE.json`. Its sha256 is `6802d3fdd25b3b10`.
- **One digest per file.** Keys parsed with a duplicate-key refusal: none found. All values are 64-hex strings.

**Enumeration before and after (mandate 2).** I compared sha256 `dc209f8b…` (git blob `99908734`, at `73280ee01`) with sha256 `66defa4a…` (git blob `aca03e41`, at `30436a3b5`/`5394d7f0e`). I built an `ast.unparse` multiset of `assert*`/`fail*`/`assert`/`raise` per enclosing def.
- **Before:** 13 (12 assert, 1 raise).
- **Lost:** 0.
- **Gained:** the witness's one `assertEqual(got, ['LED1 ' + code] if code else [], …)` and the `gone` plant's `raise FileNotFoundError`. That raise is counted twice because its def is nested.
- **Net:** 13→14 real checks, which matches door b's T1–T13 unchanged plus T14.
- **AST check.** The before AST equals the after AST with the new test and its five nested helpers removed: `True`.
- **The other two bound files.** `check_source` only gains the set element (`tools/stranger.py:146`) and a `ponytail:` comment. The guard's diff is its module docstring and a comment.

**Revert drive (mandate 4).** I made a `--shared --no-checkout` clone, sparse to the unit's paths, detached at `a484ed2c8`. Then `git revert --no-edit 679c23255 5394d7f0e 30436a3b5 3ce4f232a` gave rc 0 with no conflicts. Afterwards:
- The index, checker, `stranger.py` and guard are exactly `73280ee01`'s blobs (`e6913864`, `99908734`, `99e3cb4d`, `13451245`). The index sha256 is `288e0021…`.
- The index pins its own 14 files (mismatches `[]`).
- The only tree difference from `73280ee01` is the retained append-only entry (+47).

## The second door's answer

The re-binding binds only bytes that doors 4867, 4868 and 4869 reviewed on `5394d7f0e`. That holds digest for digest, and the index blob is the reviewed postimage itself. The bound checker keeps every check it had and adds one, and `check_source` only gets stricter. **NO**

## Advisory
- **A1. The joint revert lands on the LED-1 base `73280ee01`, not on main.** Main's blobs differ: the index is `df37ab70` and the checker `09e3baac`, and `tools/ledger_disposition.py` does not exist on main. `73280ee01` is not an ancestor of main (`merge-base --is-ancestor` rc 1). Entry 32 states this correctly, as "register `288e0021…`, checker `dc209f8b`". The brief's "return to main's blobs" does not.
- **A2. The brief says "three digests move".** The precise split is two changed and one added. The brief's `dc209f8b…`/`66defa4a…` are sha256 values, not git blob ids.
- **A3.** The message of `679c23255` gives an incomplete revert. The maker disclosed this and entry 32 corrects it; the history was not rewritten.

## Could not verify
- I ran no test module, oracle, CI, Python 3.12 or Docker. The brief limits me to the named checks.
- I did not re-judge the guard's or the witness's behaviour. That rests on doors a, b and c.
- Ruling 123's remaining conditions (the ordinary door's reading of `679c23255` and entry 32, and the founder's digest) are outside this door's question.

SAFE
