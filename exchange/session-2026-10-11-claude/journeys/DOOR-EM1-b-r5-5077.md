*Saved verbatim by the orchestrating hand from door 5077's round-5 SubagentHandback message (DOOR-EM1-b round 5: ruling 123's second condition on EM-1's landing re-binding of the merged journey 1, on the stand-in; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:18 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. This file is EM-1's window's `DOOR_5077_R5` input and is carried.*

# DOOR 5077, round 5: ruling 123's second condition on EM-1's landing (the merged journey 1 and its re-binding)

## Opening (measured)
- **Who I am:** door 5077, Claude Opus 5.5, worker id 5077, report-only. I built none of the landing package, spawned no agents, and wrote nothing in H, W or the maker's package. Writes went only under `<S>/5077/r5/`, where `<S>` is the session scratchpad.
- **Clock** (`date`, IST): started Tue Oct 13 22:11:14 2026, closed 22:16:40.
- **W:** EM-1's worktree, frozen. HEAD `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2`; porcelain shows only `!! web/node_modules/`. Containers named 5077: 0.
- **Read whole:** the maker's round-6 report, the resolver `resolve_5072.py` and the landing note `register-note-em1-landing.md`. I also read the window's merge, resolver and pin lines (`free-tree-window-em1.sh:186-200`).
- **Pins:** `shasum -a 256` of the resolver is `044edc4f490addcd76735f51182d03520b90a2830692df3e667215654a7288b1`, which equals the window's `PIN_RESOLVER`. The note is `e9028dbbcb52fff5…`, which equals `PIN_NOTE`.

## How I reproduced the merge, independently
I ran nothing inside the maker's clones or work trees. Instead:
1. I cloned the stand-in's bare repository (`stand-b.git`, read only) into `<S>/5077/r5/m`. I used `--no-checkout --no-hardlinks` and a sparse checkout that excludes `sheets/`, `exchange/founder-lane/` and `exchange/sealed-lane/`. None of the three exists on disk.
2. HEAD is `e7cbf35a3`, the stand-in main. `merge-base HEAD dc0adf8ee` is `a2eed0dfb42a…`, which equals the window's `BASE0`.
3. I ran `-c merge.conflictStyle=merge merge --no-ff --no-commit dc0adf8ee`, as the window does (`:186`). It exited 1. The conflicted set is the five files, with hunks register 1, map 2, `console_api.py` 3, journey 1 1 and contract 1. This is the shape the window demands.
4. I ran a byte-equal copy of the resolver (sha above) in my clone, with the window's arguments. It exited 0 and printed, among other lines, `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py` and then `PASS: 14 files, required_ids 6`.
5. **My three resolved files hash to the window's pins exactly:**
   - `console_api.py` `bf35755626c1f0e13c271298bd4cbe84229ea538d0c5d2805bbce51ca696e64b`;
   - journey 1 `02df1781d732a02254e0384c3419658a7d731f45affdeb556b1857858f7368d9`;
   - the contract `18f1d559c6954987d292933b9fdfdc4e74bd894b3781c7c64203215729426ad3`.

   So the bytes I judge below are the bytes the window will accept, and no others.

## 1. The merged journey 1
- **The three sides' sha256:**
  - main's side (HEAD of the stand-in): `754072608c3c362d…`;
  - EM-1's side (`dc0adf8ee`): `c3284e34e4405d06…`;
  - the merge base: `65c7ab56d8c6ad36…`;
  - the merge: `02df1781d732a022…`.
- **Against main's side:** `diff` shows exactly one change, lines 126–135 → 126–146: main's J-1.distress bullet replaced by EM-1's corrected bullet. Nothing else differs.
- **Bullet by bullet** (my `bullets.py`, docstrings parsed by AST):
  - J-1.appeals: main moved it, EM-1 did not, so the merge takes main's;
  - J-1.distress: EM-1 moved it, main did not, so the merge takes EM-1's;
  - J-1.interrupted: main moved it, EM-1 did not, so the merge takes main's.

  Each bullet comes from the side that moved it, and no bullet was moved on both sides.
- **Against EM-1's side:** EM-1 changed only its docstring over the base. In round 1 I showed its hunk equals commit E's. So the merge is main's file plus E's bullet, and nothing else.
- **Assertions** (my `ms.py`; `ast.walk` over each def; `assert*`/`fail*` calls as unparsed text):

  | | tests | assertion calls | markers |
  |---|---|---|---|
  | main's side | 1 | 128 | 0 |
  | EM-1's side | 1 | 97 | 0 |
  | the merge | 1 | 128 | 0 |

  - Calls on main's side missing from the merge: **0**. Calls in the merge that are on neither side: **0**.
  - With docstrings neutralised, the merge's AST equals main's side: `True`.
  - EM-1's side calls missing from the merge: 9. All 9 are also in base − main, so they are the base's assertions that main's side (the appeals unit) changed or removed before this merge. EM-1's side equals the base exactly (97 = 97, the same multiset), and this merge drops none of either side's own changes.

## 2. The contract
- **Unchanged fields:** keys `['reviewed_base', 'required_ids', 'files']`, `reviewed_base`, `required_ids` and the order of the 14 files are equal across the base, main's side, EM-1's side and the merge.
- **The only moved digest is journey 1's.** Merged against main's side, the only differing digest is journey 1's. `diff` shows one line: `754072608c3c…` → `02df1781d732…`.
- **The bound line equals the bytes:** the merged line's digest equals the sha256 of the merged file (`True`).
- **Only journey 1 changes among the bound files.** Of the 28 paths the merge changes against main's side, the only bound file is journey 1, plus the contract. `tools/stranger.py` and the other 13 bound files are main's.
- **`check_source`, reproduced** (my `cs.py`, importing `tools.stranger` from the merged tree):
  - On a planted root of the merged 14 bound files with **main's** contract: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`, rc=1.
  - On the merged tree with the re-bound contract: `PASS: 14 files, required_ids 6 reviewed_base ac26388c`, rc=0.

## 3. `console_api.py`'s merged docstring
- **Only the module docstring differs from a clean merge.**
  - The module docstring is lines 1–194 at the base, 1–198 on each side, and 1–202 in the merge.
  - I replaced it with one placeholder line in all four versions (`neut.py`).
  - `git merge-file -p` of main's side, the base and EM-1's side then exits **0**, so nothing conflicts outside the module docstring.
  - Its output is `cmp`-equal to the merged file with the same placeholder (rc=0). The merged code is exactly a clean merge of both sides' code.
- **What changed in the docstring** against main's side (three spots):
  - the count line now reads `~~THIRTY~~ THIRTY-ONE`;
  - both THIRTY re-measure sentences are kept struck beside "THIRTY-ONE, RE-MEASURED 2026-10-13 (EM-1's landing, maker 5072)";
  - the route list keeps `appeal-answer` and adds `contact-attempted`.
- **The count is right:** `^@router\.post(` gives 31 in the merge (main's side 30, EM-1's side 30, base 29). By AST, 31 `router.post` handlers, all 31 with `Depends(require_operator)` in their parameters.

## 4. SEALED
`tools/session.py`'s `SEALED` (12 paths, read by AST from the merged tree):
- intersected with the five resolved files: `[]`;
- intersected with all 28 paths the merge changes: `[]`.

## 5. Runs on my export of the merged tree, one per call
- **The export:** the merged working tree (walled paths absent; the 43 index-only walled entries were not on disk and were not read) went into `<S>/5077/r5/x`, 1813 files, then `git init` and `add -A` with hooks off (`ls-files` 1813). The three resolved files there hash `bf357556…`, `02df1781…` and `18f1d559…`.
- **Every run:** `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5077 PYTHONPATH=<x> python3 -P -m unittest …`.

| run | 1-minute load | result |
|---|---|---|
| `test_console_panel_sentences` (`-v`) | under the 10 s rule's reach (0.1 s) | `Ran 16 tests in 0.111s` / `OK`, 16 `ok`, rc=0 |
| `test_stranger` (indexed copy) | under the rule's reach (5 s) | `Ran 34 tests in 5.009s` / `OK`, rc=0 |
| `test_journey_1_member_reports` | 11.32 at 22:14:40, then a bounded 60 s wait, then 10.12 at 22:15:59 and 10.12 at 22:16:03 | `Ran 1 test in 23.566s` / `OK`, rc=0; 9.45 afterwards |
| `tools/archmap.py --check` | — | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc=0 |
| person-data guard over the note, the resolver and the three resolved files | — | `[]` for each |

- **The load rule:** I waited the bounded minute and read the load again before journey 1 (10.12, just above 10), then ran it.
- **Merged register:** it equals main's side, then EM-1's addition over the base, then the landing note (`True`). That is 2077 + 229 + 15 = 2321 lines.

## 6. The landing note: ruling 123's entry in substance, not wholly in 32b's shape
**What it has:**
- old → new digests for both sides and the merged one;
- one digest moved, with every other field main's;
- the REFUSED and PASS lines verbatim, with the refusal first;
- the five conditions answered;
- the revert;
- the digest.

I checked each claim above against my reproduction.

**What 32b carried that the note does not:**
- door 4704's standing ceilings (`reviewed_base` names the original review's base; the contract's only guard is review);
- the explicit statement that the digest is valid on this base only. The window's pins enforce this, but the entry does not say it;
- the "why" (`check_source` refuses any replay over a bound file whose bytes differ);
- a stepwise revert. The note gives "the landing commit's, whole".

**Conditions 1 and 2** are forward references to the round-5 reports (5079 and this one). They become true when both are carried and end SAFE, which the window requires.

## RULING 123
**NO.** The re-binding to the merged journey 1 binds no unreviewed bytes and does not weaken the instrument:
- **The bytes are reviewed bytes.** `02df1781…` is main's journey 1 (`754072608c…`, the side main already binds) with EM-1's J-1.distress bullet in place of main's unmoved one, and nothing else. That bullet is the bullet of the file door 4801 signed at `c3284e34…` and door 5079 r2 signed on `main`'s base. Its AST equals main's side with docstrings neutralised, and no assertion of either side is lost.
- **The contract moves exactly one digest,** to the sha256 of those bytes. `reviewed_base`, `required_ids`, the file order and the other 13 digests are main's, and `tools/stranger.py` is untouched.
- **The instrument is as strict as before:** `check_source` refuses the merged tree under main's contract, naming journey 1, and passes under the re-bound one. `test_stranger` gives 34 OK.
- **This answer covers the pinned bytes only.** The window refuses any others.

## BLOCKING
**None.**

## Advisory
- **A1. The landing note could carry 32b's missing parts.** These are door 4704's two ceilings, "this digest is valid on this merged base only" (with a pointer to the window's `PIN_J1`), the why, and the revert order. That would make it 32b's shape in full. This is words only and not a defect of the re-binding.
- **A2. The stand-in is not the real base.** It holds the appeals at `051965c62`, not `edc2b102a`, and AC-10 at `77b93485c`, not `dd03c699c`, and it lacks R-1. My NO binds the three pinned files as I reproduced them. If the real base yields any other bytes, the window refuses (`:197-199`), and a re-cut owes these two doors again.

## Could not verify
- **The real base:** not available to me. Everything above is on the stand-in `e7cbf35a3`.
- **The 9 assertions main's side removed from journey 1** (the appeals unit's own change): I did not check their register entry or doors. They are main's, not this merge's.
- **The stand-in's internals:** I read no part of the stand-in beyond the cloned objects, and I did not compare my clone with the maker's `standin-work`. The pin equality makes that comparison unnecessary for the three files.
- **Not run on the merge:** `test_human_act_actor`, `test_console_route_guard` and the web suite. The maker suggested them; they were not in my charge.
- **CI:** not run. Every figure here is local.

## Close
- **W:** HEAD `dc0adf8ee…`, porcelain unchanged.
- **Docker:** containers named 5077: `0`; volumes: `0`.
- **Deleted:** my clone, the export and the planted root. Kept under `<S>/5077/r5/`: scripts, logs, the side files and the copies of the resolver and the note.

SAFE
