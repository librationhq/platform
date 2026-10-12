*Saved verbatim by the orchestrating hand from worker 4910's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:14 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4910: ruling 64(b), third vantage, over LED-4's change to `tools/stranger.py`

**Subject.** Branch `claude/led3-shadow-refusal-4873`, W = `/Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873`. HEAD is `9279bf3629089b90815330e01347cfee24c6604e` (measured).
- BEFORE is `a0b48b8a8:tools/stranger.py`, sha256 `e8e8c995ede142ce…`.
- AFTER is `445101d7c` and the tip, both `616ab94653dbba71…` (measured).
- I diffed lines 1–154 and 172–335 (BEFORE) against 1–154 and 173–336 (AFTER): no difference, exit 0. The only changes are the comment at 158–161, line 168 and line 171.

**Method.** I made `git archive` copies of both shas under `<scratchpad>/4910/` and deleted the walled paths straight away, without listing them. Each copy got its own `REGISTER.forward.diff`: apply rc 0, and `cmp` against the postimage 0. Every case ran in a fresh `cp -Rc` clone with `python3 -I -B` and the clone's root as cwd. Python 3.14.3, APFS, 2026-10-11 06:12 IST by `date`.
- Before and after quoted from the bytes. BEFORE:167 `if root.resolve() == ROOT:` and :170 `Path(spec.origin).resolve() != (root / name).resolve()):`. AFTER:168 `if root.samefile(ROOT):` and :171 `not Path(spec.origin).samefile(root / name)):`.

## 1. The enumeration
Line numbers are AFTER's. BEFORE has the same numbers up to :154 and is one lower from :162 on.

| # | Line | What is compared, and to what | What refuses | Status |
|---|---|---|---|---|
| 1 | :134 | the register is read and parsed | OSError or JSONDecodeError (not `Refused`) | unchanged |
| 2 | :135-136 | `required_ids` against `capture.REQUIRED` | `source contract has another selection` | unchanged |
| 3 | :137-151 | the `files` keys against `required_files` | `source contract coverage changed` | unchanged |
| 4 | :152-154 | the digest of `root/name` against the register's | `source differs from reviewed contract: <name>` | unchanged |
| 5 | :162-164 | `root/tools/__init__*` must be empty | `source is shadowed: tools/<file>` | unchanged |
| 6 | :165-167 | `root/name[:-3]` must not be a directory (the verifier is exempt) | `source is shadowed: <name>` | unchanged |
| 7 | :168 | the gate: `resolve()==ROOT` became `samefile(ROOT)` | selects the branch only; AFTER raises OSError if either side has vanished | **strengthened** (a superset of BEFORE, §2) |
| 8 | :170 | `spec is None` or `origin is None` | `source is shadowed: <name>` | unchanged |
| 9 | :171 | the origin against `root/name`: resolved path equality became inode equality | the same message; AFTER raises FileNotFoundError when the origin is not a file | **changed**: strengthened for case and firmlink spellings, widened to a hard link at another path (§3, A1) |
| 10 | :188 `child` | the first check | any exception is caught at :208, and :214 returns 1 | unchanged |
| 11 | :204-205 | the re-check against the first contract | `source changed during replay` | unchanged |
| 12 | :256 `validate_child` | the check | the exception reaches `supervise`'s `except BaseException` at :286 | unchanged |
| 13 | :257-260 | the provenance verifier sha against the register | `child verifier is not the bound published source` | unchanged |
| 14 | :261 | `capture.audit_exports` | its own refusals | unchanged |
| 15 | `tools/stranger_ceremony.py:91` | `check_source(ROOT)` | OSError is caught at :326 and returns 1 | unchanged |

`git grep` over `*.py`, `*.sh` and `*.yml`, walled paths excluded, finds no other caller. `evals/` and `scripts/` contain no stranger caller.

## 2. `samefile` on the root
The probe called the checker as `check_source(root)`; the output is in `drv.out`. Each cell gives the honest tree first, then the tree with the `.so` plant beside the guard.

| spelling | resolve== / samefile | BEFORE | AFTER |
|---|---|---|---|
| R0 default | True / True | ADMITTED / Refused | ADMITTED / Refused |
| R1 symlink to the tree | True / True | ADMITTED / Refused | ADMITTED / Refused |
| R2 case variant `TREE` | False / True | ADMITTED / **ADMITTED** | ADMITTED / Refused |
| R3 `tree/tools/..` | True / True | ADMITTED / Refused | ADMITTED / Refused |
| R4 firmlink `/System/Volumes/Data/private/tmp/…` (`/private` is listed in `/usr/share/firmlinks`) | False / True | ADMITTED / **ADMITTED** | ADMITTED / Refused |
| R5 a different tree (a clone) | False / False | ADMITTED / ADMITTED | ADMITTED / ADMITTED (the documented ponytail at :158-161) |

- **Why no other tree can pass as ROOT.**
  - `samefile` is true only when the directory has ROOT's (st_dev, st_ino), so it is ROOT's own directory.
  - Lines :168-172 hold only `find_spec` and a `raise`. Entering the branch can add a refusal and never skips one.
  - The gate is monotone: whenever `resolve()==ROOT` is true, both sides follow symlinks to the same directory, so `samefile` is true too. R0, R1 and R3 show this.
- **R4 is a second spelling of door 4889's A1, and nobody had named it.** BEFORE fails open there and this change closes it.
- **Bind mounts and directory hard links** were reasoned, not driven:
  - A bind mount reports the same inode and has the same contents.
  - An overlay reports its own st_dev, so it lands in the clone branch exactly as it did BEFORE.
  - APFS refuses directory hard links.

## 3. `samefile` on the origin
For these rows a directory OTHER stands ahead of the tree on `sys.path`.

| OTHER/tools/ledger_disposition.py | BEFORE | AFTER |
|---|---|---|
| a hard link to the reviewed file | Refused | **ADMITTED** |
| a symlink to it | **ADMITTED** | ADMITTED |
| a copy (same bytes, another inode) | Refused | Refused |
| different bytes | Refused | Refused |

- **The real child's import order.** ROOT is first on `sys.path` and a regular package `tools/__init__.py` sits on a later entry, together with links to the bound `tools/*` files (`regpkg4910.py`). The regular package displaces ROOT's namespace `tools`.
  - Hard links: BEFORE Refused, AFTER ADMITTED.
  - Symlinks: ADMITTED at both.
- **The order of operations.**
  - The digest at :152-154 reads `root/name`. The origin itself is never digested.
  - `samefile` at :171 ties the import path to the digested inode at that moment.
  - The real import happens later, in the loader at :196.
- **A swap after the check** (`race4910.py`): the link is replaced with poison after the first check, the module is imported, and the link is put back.
  - The poison is imported in all three runs.
  - Re-checking while swapped is Refused, because `find_spec` returns the cached spec and stats it.
  - After the swap back, the re-check equals the first. This holds for BEFORE with a symlink and for AFTER with a hard link or a symlink. The window is the same at both and existed before LED-4.
- **What a hard link admits.** It admits the same bytes, at the same `sys.path` position, that a symlink already got admitted at BEFORE. Making a hard link takes strictly more access than making a symlink. No other bytes are admitted.

## 4. Exceptions
- **Driven at AFTER:** a `sys.modules` entry whose origin does not exist raises `FileNotFoundError`, and so does origin `'built-in'`. BEFORE gave `Refused` for both.
- **`child()`** returns `rc 1`, `evidence_complete False`, and records the error `FileNotFoundError…gone.py`.
- **`validate_child`** was driven on a completed synthetic child through `test_stranger`'s `completed_child`. The control returns `True`. With the injection it raises `FileNotFoundError`, and `supervise` records `child_exit 0 | evidence_complete False | FileNotFoundError…`. `main` returns 1 at :332 because `evidence_complete` is set only after `validate_child` returns (:284-285).
- **The ceremony** `verify` prints a refusal JSON and returns `rc 1`.
- **No path swallows an OSError into an admission.** `test_stranger` has no expectation involving OSError (grep).
- **The root gate** can raise only if ROOT or the root vanishes after line :134 has read the register. That fails closed.

## 5. Door 4885's A2 routes
- **`sys.modules` injection:** still open. Driven: origin forged to the real path gives ADMITTED at BEFORE and at AFTER.
- **pyc poisoning:** still open. The origin is still the `.py` path. Unchanged lines; not re-driven.
- **A stdlib shadow in `tools/`:** still open. It runs before the check. Not re-driven.
- **A guarded `packages/__init__.py`:** still open. Not re-driven.

## 6. Shape
- No check was removed and none was reordered.
- All six `check_source` messages are byte-identical.
- The only new behaviour is OSError at :168 and :171.
- **A premise of the brief does not hold:** `validate_child` matches no `check_source` string. Its own strings sit in the unchanged range. Only `test_stranger` matches these strings (`git grep`).

## BLOCKING

**None.**

## Advisory

- **A1. The origin clause now admits a hard link at another path, but the class of route is not new.** A symlink in the same position was admitted at BEFORE (all rows driven, §3).
  - The gap underneath existed before LED-4. Any linked copy at an earlier or regular-package position moves the bound `tools/*` modules, the `tools` package and every unbound `tools` submodule out of the reviewed tree. Clause 5 reads `root/tools` only.
  - In the real child, the attacker needs write access to a later `sys.path` entry (user site-packages). That access already allows `.pth` execution, which door 4885 left open.
  - Cure (not driven; it is a change to the bound checker and needs its own doors): at :171, use `not (Path(spec.origin).samefile(root / name) and Path(spec.origin).parent.samefile((root / name).parent))`. That closes both the symlink and the hard-link displacement and keeps the A1 cure, because case and firmlink spellings share the directory's inode.
- **A2. `samefile` raises OSError rather than `Refused` at :168 and :171.** It fails closed on every path (§4).
  - Already true before LED-4: the ceremony catches OSError at :326 but not `capture.Refused` (a plain `Exception`, `stranger_capture.py:45`). A `Refused` there exits by traceback, still non-zero.
  - Cure, only if one exception type is wanted: `try: same = Path(spec.origin).samefile(root / name)` / `except OSError: same = False`.
- **A3. `samefile` trusts (st_dev, st_ino).** On filesystems that report unreliable or zero inode numbers (some FUSE and SMB mounts), two different files can compare equal, and a path compare would not. I infer this does not apply on APFS or ext4 hosts; it was not measured on CI.
  - Cure: in the origin clause, also refuse when `capture.digest(Path(spec.origin).read_bytes()) != expected`.
- **A4. Disclosures.**
  - The brief's path `…/led/DOOR-LED3-e-delta-bypass.md` does not exist. Door 4889's report is `DOOR-LED3-e-cure-bypass.md` (its line 1 names worker 4889).
  - Two slips of my own:
    - One drive ran as `( cd <clone> && … )`. That is the §8 `cd`-in-a-chain species; it ran in scratch and changed nothing.
    - A `find` over W used `-not -path` instead of `-prune`, so it walked the directory names under any walled path. It printed nothing and opened no file.
  - W is untouched: `status --porcelain --ignored` gives 0 lines, there are 0 `__pycache__` directories, and HEAD is unchanged.

## Could not verify
- Bind mounts, overlay mounts, HFS+ directory hard links, and FUSE or SMB inode behaviour: reasoned only.
- Linux, Python 3.12 and CI: not run. A case-folding volume is not available on CI.
- `test_stranger` and the other modules: not run. The witnesses are door 4909's lane and the postimage is door 4911's.
- Of door 4885's A2 routes, only `sys.modules` was re-driven. The other three are judged by the diff's locality.
- The real replay, which needs a database worker: not run.
- My probes are kept at `<scratchpad>/4910/scripts/` and the clones at `<scratchpad>/4910/runs/`.

SAFE
