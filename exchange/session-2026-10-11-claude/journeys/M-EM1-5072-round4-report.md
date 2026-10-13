*Saved verbatim by the orchestrating hand from maker 5072's round-4 SubagentHandback message (EM-1's re-cut: the `Holds.tsx` exemption's reason dated, `4464fef93..fcbbc7b9f`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:08 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5072, round 4: the Holds.tsx exemption's stale reason on `claude/em1-recut-5072`

The stale reason now carries one dated sentence about ruling 267, and nothing structural changed. The new tip is `fcbbc7b9f7a024148be0b2a526238a2f104f1a4e`, two commits on top of `4464fef93`. Nothing pushed, no fetch, no `gh`, nothing written in H, worker 5072.
- **Clock** (`date`, IST): started Tue Oct 13 19:06:21, closed 19:07:34.
- **Start:** HEAD `4464fef935dcaf92911649ddc06a6152adb7739d`, porcelain 0.
- **Close:** HEAD `fcbbc7b9f7a024148be0b2a526238a2f104f1a4e`, porcelain 0, no containers named 5072. Only `test_console_panel_sentences` and `py_compile` ran, as asked; no container was started.

## Commits
1. **`3cfcd001e`** — test: the Holds.tsx exemption's reason names the eight sentences ruling 267 seated, and that PANEL-SITTING-1 is his (round 4). `packages/spine/tests/test_console_panel_sentences.py` +11 −1.
2. **`fcbbc7b9f`** — register: round-4 note under entries 32a, 32b and 32c (+13 −0, append-only). It carries the string before → after, why it is words only, both runs, the docket name PANEL-SITTING-1, the doors owed and the revert order for rounds 3 and 4.

## The diff in `UNRULED_SURFACES["Holds.tsx"]`
No word is removed. The old last literal only loses its trailing comma so the concatenation continues.
```
-        "existed",
+        "existed"
+        ". (2026-10-13: the founder's ruling 267, "
+        "exchange/RULINGS_2026-10-13.md:27, seated eight of this "
+        "surface's sentences, W-1 to W-8 — the texted branch of "
+        "`OverlayRow`: its two `escmeta` sentences, the attempt act's "
+        "`well`, `label`, `small`, `lead` and `meta`, and its `Unsigned` "
+        "act. That is a ruling, not a §11 sitting with a register row; "
+        "whether such a lock moves this surface into `TABLE` is "
+        "PANEL-SITTING-1, a question for him. Until his word the surface "
+        "stays here, and the eight seated sentences are named and "
+        "unchecked by the teeth: an exemption is not a cite.)",
```
- The dict keeps its six keys (`Dispatch.tsx`, `Entry.tsx`, `Holds.tsx`, `LateDisposition.tsx`, `Ledger.tsx`, `Storm.tsx`) and its shape.
- No `TABLE` row and no `SITTINGS` entry was added, and nothing else in the file changed.
- Only the dict's keys are read by code (`ruled_surfaces` at `:318`, the accounting at `:1288` and `:1300`).
- The founder is cited by ruling number and path only, not quoted.

## Runs (at `3cfcd001e`; the register commit does not touch what they read)
- `python3 -P -m py_compile packages/spine/tests/test_console_panel_sentences.py`: exit 0. It wrote a `.pyc` into `packages/spine/tests/__pycache__/`, which I removed along with the empty directory.
- `test_console_panel_sentences`: `Ran 16 tests in 0.099s` / `OK`, exit 0. The module was imported from my worktree, and the new reason string reads back whole.
- Person-data guard over the 24 round-4 added lines: `[]`.

## The delta `a947eb415..fcbbc7b9f`, for the round-3 doors (4 files, +94 −14)

| + | − | sha256/16 | file |
|---|---|---|---|
| 52 | 0 | 8908bf3affd0cb46 | exchange/CHECKER_CHANGES.md |
| 11 | 1 | 7ed4f3c8f464861c | packages/spine/tests/test_console_panel_sentences.py |
| 10 | 2 | 0216f08f3f046e98 | web/src/console/Holds.test.tsx |
| 21 | 11 | fc8c5354178a5d81 | web/src/console/Holds.tsx |

## Doors owed, none run
Doors 5079 (ordinary), 5077 (ruling 64(b)/123) and 5078 (ruling 147 design), round 3, over `a947eb415..fcbbc7b9f` as one delta.

## Revert, rounds 3 and 4, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/em1-recut-5072 revert fcbbc7b9f 3cfcd001e 4464fef93 21754d229`

## Trailers
Both commits carry `Claude-Session: libration-phase-1-784211` and `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, the same as rounds 1–3. They carry no `Landing-Basis`, so the landing must supply it.

