*Saved verbatim by the orchestrating hand from worker 5015's round-2 SubagentHandback message (DOOR-STORE56-r2-a over the round-3 delta; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:24 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5015, round 2: ordinary door over `claude/store-native56-4965` `ec14db437..63d70ce4b`

**Checker:** worker 5015 (Claude Opus 5.5). I built none of this, and I edited, committed, pushed and fetched nothing. **Subject worktree (W):** `/Users/deepankerseth/Work/.libration-platform-worktrees/store-native56-4965`. **Clock (`date`, IST):** started Sun Oct 11 17:15:47 2026, ended Sun Oct 11 17:22:29 2026.

## Measured opening

| check | before (17:15:47) | after (17:22:29) |
|---|---|---|
| `git -C W rev-parse HEAD` | `63d70ce4be2a4f7ee57976145d2c670a8639ce1f` | `63d70ce4be2a4f7ee57976145d2c670a8639ce1f` |
| `git -C W status --porcelain \| wc -l` | `0`; with `--ignored` also `0` | `0`; with `--ignored` also `0` |
| `docker ps -a --filter name=5015 --format '{{.Names}}' \| wc -l` | `0` | `0` |
| scratch `/private/tmp/claude-501/5015` | absent, then created | deleted: `ls: /private/tmp/claude-501/5015: No such file or directory` |

**What I read:**
- the maker's round-3 report, which I treat as a claim;
- the hand's saves `DOOR-STORE56-r2-a-ordinary.md` (mine) and `DOOR-STORE56-r2-b-64b.md` (door 5016);
- the delta in full;
- the witness at the tip;
- `evals/statespec_shards.py:354` and `:515-537`;
- `tools/session.py`'s `SEALED` list.

**Walls:**
- The export is `git archive 63d70ce4b` with walled pathspecs excluded at archive time. The tree has 1899 tracked files; the archive holds 1856.
- A `grep -c` over the archive listing for walled names gives `0`.
- No search printed a line from a walled path, and I opened no vault path.

**Disclosures:**
- **One file outside my scratch directory.** For a few seconds one scratch file sat at `/private/tmp/claude-501/5015-cc-old`, beside my scratch directory rather than inside it. I moved it into `/private/tmp/claude-501/5015/` at once, and that directory is now deleted.
- **Verdicts not read through pipes.** Planted runs wrote to a file and I read the exit status directly. No verdict came from a pipe's exit status.

## (1) The delta, whole

- **Commits** (`git log ec14db437..63d70ce4b`, with parents):
  - `2d24a5e14`, parent `ec14db437`;
  - `abb5f719c`, parent `2d24a5e14`;
  - `63d70ce4b`, parent `abb5f719c`.
- **Numstat:**
  - `2d24a5e14`: `35 1` in the witness module;
  - `abb5f719c`: `3 2` in the witness module;
  - `63d70ce4b`: `32 0` in `exchange/CHECKER_CHANGES.md`.
  - `git diff --name-only` names exactly those 2 files.
- **Untouched files** (`git diff --quiet ec14db437 63d70ce4b -- <path>`):
  - the pinned record `exchange/AUTHORITY-2026-10-11-STORE-NATIVE56.md`: `rc=0`, and `rc=0` against `1c3493671` too;
  - the entry `test_notification_activation_store.py`: `rc=0`. Against `1c3493671` it gives `rc=1`, which is round 2's comment-only change.
  - the pinned support module `notification_activation_store_support.py`: `rc=0`, and `rc=0` against `1c3493671`.
- **Every earlier commit is unchanged.** `git rev-list --first-parent 830c3c157..63d70ce4b` lists the three new commits over:
  - `ec14db437a58…`, `f152a086fc42…`, `04a3ad30d307…`;
  - `1c34936715d2…`, `db5adbcdac90…`, `f3d60c8328d3…`, `ad1460fbfbd2…`, `df23c2d5cea7…`.
  - `git merge-base --is-ancestor ec14db437 63d70ce4b` → `rc=0`.
- **The register change is a pure append.** The new file starts with the old file's bytes: old 202403 B, new 207342 B, `new starts with old: True`, 32 lines appended. The file is now 811 lines; the round-3 note is lines 780–811.

## (2) The allow-list

**`ENTRY_IMPORTS` (`:95-96`) and `ENTRY_CALLS` (`:97-101`) against the entry's source.**
- I wrote my own extractor: every `Import` and `ImportFrom` alias, every `Call`'s `ast.unparse(func)`, and every decorator and class keyword.
- Imports in the entry: `5`; `ENTRY_IMPORTS`: `5`; `equal: True`. In the entry but not listed: `[]`; listed but not in the entry: `[]`.
- Call targets in the entry: `20`; `ENTRY_CALLS`: `20`; `equal: True`. In the entry but not listed: `[]`; listed but not in the entry: `[]`.
- No def or class in the entry has a decorator or keyword.
- The maker's `_entry_imports_and_calls` agrees with mine: `True`.
- So every import and every call target the entry makes is in the sets, and nothing more.

**The `ctypes` plant, in the export.**
- Baseline: `Ran 46 tests in 1.282s` / `OK`, exit=0.
- I planted `import ctypes` and `ctypes.CDLL(None).system(b"/usr/bin/true")` as the first statements of `test_native56_evidence_binds`. The witness module then gave:
```
FAIL: test_one_normal_case_checks_the_record_and_launches_nothing (…)
  File "…/export/packages/spine/tests/test_notification_activation_store_support.py", line 474, …
    self.assertEqual(sorted(imports - ENTRY_IMPORTS), [], "an import outside the entry's allow-list")
AssertionError: Lists differ: ['ctypes'] != []
+ [] : an import outside the entry's allow-list
Ran 46 tests in 1.231s
FAILED (failures=1)      (exit=1)
```
- **Restore.** I restored from saved copies. `cmp` of the entry and of the witness against W both gave `exit=0`.

## (3) The assertion order

**The plant.** As the maker did, I planted a bare `import subprocess` and `subprocess.run(["/usr/bin/true"])` in the entry's test. I also admitted both to the export's allow-lists: `"subprocess"` in `ENTRY_IMPORTS` and `"subprocess.run"` in `ENTRY_CALLS` (a two-line `diff` against W). The witness module gave:
```
  File "…", line 484, in test_one_normal_case_checks_the_record_and_launches_nothing
    self.assertEqual([name for name, launch in zip(launchers, launches) if launch.called], [])
AssertionError: Lists differ: ['subprocess.Popen'] != []
Ran 46 tests in 1.262s
FAILED (failures=1)      (exit=1)
```
- The message names the launcher, not the record.
- **Restore.** I restored both files; both `cmp` against W gave `exit=0`. The re-run gave `Ran 46 tests in 1.252s` / `OK`, exit=0.

## (4) My earlier A1 and A3, answered by the two dated lines

- **A1, at `CHECKER_CHANGES.md:810`. True.**
  - The entry is unchanged since `ec14db437` (see 1), so my earlier measurement still stands: without `ast` the cure raises `NameError`.
  - I ran the maker's own extractor over `import ast` plus the five cure lines:
    - imports outside the list: `['ast']`;
    - calls outside the list: `['ast.literal_eval', 'ast.parse', 'getattr', 'isinstance', 'rows.items']`.
  - These are exactly the names the line gives.
- **A3, at `:811`. True.**
  - **The two history files.** At `63d70ce4b`, `git grep -l 150ba9b0dee1547a` (walled excluded) still lists `19` files, including `exchange/CHECKER_CHANGES.md` and `exchange/store-gate-cures-2026-10-11/AUTHORITY-REPIN.md`.
  - **Line numbers at the tip.**
    - `:176` is `source = _public_data(support, "native-source.json")`; it was `:149` at `ec14db437`.
    - `:185` is the `notify.token` row; it was `:158`.
    - `:178` is `index = _public_data(support, "authority-index.json")`; it was `:151`.
    - `:1074` is `public_index_path = support.DATA / "authority-index.json"`; it was `:1039`.
  - All the new numbers equal the old ones plus the 27 inserted lines, and `:1074` also adds the 8 lines added in the test hunk.
  - See A3 for an imprecision in the span that originates with me.

## (5) The note, line by line (`:780-811`)

- **:781, heading.** Dated, maker 4965 under ruling 235, "after doors 5015 and 5016 signed the round-2 delta … SAFE". Both saves end in `SAFE`. Holds.
- **:783, both doors' quoted lines.**
  - `All nine items the hand listed are answered` occurs once in `DOOR-STORE56-r2-a-ordinary.md`. My text carries a colon after it; the quote stops before the colon.
  - `The delta adds no bypass; it closes four names.` occurs once in `DOOR-STORE56-r2-b-64b.md` (its BLOCKING section).
  - The paths are the hand's saves.
  - **The doors owed** on `ec14db437..` this commit: one ordinary door and one ruling-64(b) door, neither maker 4965. Holds.
- **:784, the wording.**
  - "Door 5016 drove eight real-process bypasses past the five-name list" matches door 5016's report: markers `alias ctypes execv execvp forkpty import_time mp posix_system`, which is 8.
  - The new comment at `:468-471` says "A deny-list of five launchers plus an allow-list". Holds as a description; for the rest of that comment, see A1.
- **:785-802, the before and after quotes.** I stripped the list indent and searched for each block as a contiguous span:
  - "before" in `git show ec14db437:` → `True`;
  - "after-1" (the two allow-list asserts) in `abb5f719c` → `True`;
  - "after-2" (the launcher list, `wasSuccessful` and `check`) in `abb5f719c` → `True`.
  - The witness is byte-identical at `abb5f719c` and at the tip (`True`).
  - The three names in `:791` are new module-level names, per the diff.
- **:803-808, red first.**
  - The `ctypes` red and the order red are reproduced; see (2) and (3).
  - I did not re-drive the other shapes, the `from os import system` plant or 3.12.14; see Could not verify.
  - On `:806`'s "the `__builtins__` route", see A2.
- **:809, the `exec*` ceiling.**
  - `evals/statespec_shards.py:522` reads `ok = proc.returncode == 0`, and `:535` requires `total_tests > 0` across shards.
  - `evals/statespec_shards.py` is in `tools/session.py`'s `SEALED` list (`statespec_shards sealed: True`, of 12 entries).
  - The shard runner invokes `[sys.executable, "-m", "unittest", …modules]` (`:354`).
  - The ceiling is stated, but it is narrower than the bytes; see A1.
- **:810 and :811:** see (4).

## (6) Modules, in W, once each

All runs used `SPINE_TEST_WORKER=5015`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=W` and `python3 -P -m unittest`, on Python 3.14.3.

| run | result |
|---|---|
| `test_notification_activation_store` | `Ran 1 test in 0.004s` / `OK`, exit=0 |
| `test_notification_activation_store_support` | `Ran 46 tests in 1.245s` / `OK`, exit=0 |
| `test_suite_integrity` | `Ran 6 tests in 39.828s` / `OK`, exit=0. The only other output was a `StarletteDeprecationWarning` from the user site's fastapi. |
| `python3 -B W/tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit=0 |

## (7) Person-data over the 70 added lines

I loaded `non_fictional_pii` from W's `packages/spine/pii.py` and ran it per path over the `+` lines of `git diff --text -U0 ec14db437 63d70ce4b`:
- `exchange/CHECKER_CHANGES.md`: added 32, kinds `[]`;
- the witness module: added 38, kinds `[]`;
- total: `70` added lines across `2` files.

## BLOCKING

**None.**

Every check that existed at `ec14db437` is still present:
- the five-name deny-list;
- `wasSuccessful()`, now carrying the errors and failures in its message;
- `check.assert_called_once_with()`.

Two checks are added. The entry, the record and the pinned support module are byte-unchanged. The gaps below already existed at `ec14db437`; this delta narrows them and opens none.

## Advisory

- **A1. "Before the entry is imported, so a launcher at import time is refused by name before it can run" does not hold in any module or shard run. The `exec*` ceiling at `:809` is therefore wider than stated.**
  - **Where the claim is.** The witness comment at `:468-471` and the note at `:791` make it; `:809` says the allow-list refuses an `exec*` text "wherever the witness runs first".
  - **Measured order.** With the default loader that the shard runner uses (`statespec_shards.py:354`, `-m unittest`), the entry is not in `sys.modules` after the witness module is imported (`False`). But test #1 of 46, `test_a_changed_or_missing_record_is_refused`, calls `_normal()`, which imports the entry, and the launch witness runs at #25.
  - **Consequences, by reading:**
    - A launcher at import time that is not an `exec*` runs first, at test #1 in the witness's own process and at load in the entry's shard. The allow-list then reds after the fact, so the gate is still red.
    - An `exec*` at import time replaces the witness module's own process at test #1. That happens in the witness's shard as well as the entry's, so no shard that touches the entry reports. The runner reads only the exec'd program's return code (`:522`) and needs only `total_tests > 0` overall (`:535`).
  - **Not driven by me.** Door 5016 drove `exec*` in the test body and saw exit 0 with no `Ran` line. I drove nothing at import time.
  - **Recommendation.** The cure is the hand's to choose: a dated correction of the comment and of `:809`, or running the text check where nothing has imported the entry yet. This weakens a witness, not the gate.
- **A2. The allow-list checks call-target text, and a listed name can be rebound to a launcher without a call.**
  - **The probe.** I evaluated the witness's own `_entry_imports_and_calls` on a text string only: no plant and no process. I appended three lines to the entry's source:
    - `sorted = __builtins__["__import__"]`
    - `len = sorted("posix").system`
    - `len("/usr/bin/true")`
  - It returned imports outside the list `[]` and calls outside the list `[]`.
  - **Why that matters.** `posix.system` is not on the deny-list of five. Door 5016 drove `posix.system(…)` to `OK` under that list. So a witness green while a real process runs follows by reading. I did not drive it end to end.
  - **Where the wording overstates.** The comment at `:92-94`, "Any import or call target not listed here, a launcher among them, is refused by name", is true by text. The note's `:806` "the `__builtins__` route" covers only the call form.
  - **Scale.** This is the same class as my round-2 A2. It weakens a witness, not the gate, and such an entry diff would be visible to a door.
  - **Recommendation.** Either refuse assignments to allowed or builtin names and any `__builtins__`, `__globals__` or `__import__` text, or word the comment as "by call-target text".
- **A3. The span the trace-scope line carries was imprecise in my own round-2 A3.**
  - `:176–185` is my `:149–158` shifted by +27. That span ends at the `notify.token` row; the dict closes at `:186` (tip) and `:159` (`ec14db437`).
  - `product_graph` is also used at tip `:196`, `:198` and `:204` (`ec14db437` `:169`, `:171`, `:177`).
  - The note copies my figure faithfully, so the imprecision is mine. It is wording only.

## Could not verify

- **The maker's other shapes, not re-driven.**
  - The round-2 witness's `OK` under the `ctypes` and `from os import system` plants.
  - The `from os import system` red.
  - Door 5016's other shapes refused by name.
  - The old-order message `False is not true : …` under the order plant. I confirmed only the new order. That the inner test errors under that plant is by reading only: `subprocess.run` unpacks the result of the mocked `Popen`'s `communicate()`.
- **Platforms.** Python 3.12.14 and CI's Linux were not run; local macOS Python 3.14.3 only.
- **The end-to-end consequences of A1 and A2.** The `exec*` at import time and the rebinding launch were not driven. They are established by reading, by the order measurement and by the extractor evaluation only. A drive is for the orchestrator to dispatch.
- **The door reports' fidelity and door 5016's markers.** I read the hand's saves; that they match the doors' hand-backs is the hand's disclosure. Door 5016's eight markers come from its report.

SAFE
