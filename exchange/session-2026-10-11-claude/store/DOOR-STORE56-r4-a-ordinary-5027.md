*Saved verbatim by the orchestrating hand from worker 5027's SubagentHandback message (DOOR-STORE56-r4-a, the ordinary door over STORE round 4; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:35 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5027 — ordinary door over STORE round 4, `claude/store-native56-4965` delta `63d70ce4b..b12c7bc71`

**Checker:** worker 5027 (Claude Opus 5.5). I built none of this. Report-only: I edited, committed, pushed and fetched nothing in W or any repo; no gate was run. Every plant and sabotage ran in a `git archive` export of `b12c7bc71` under `/private/tmp/claude-501/5027/`, walled pathspecs excluded, each file restored and `cmp`-equal after each drive. Interpreter: local macOS **CPython 3.14.3** (`python3 -V`) only.

## Measured opening

| check | start (Sun Oct 11 19:17:31 IST) | end (Sun Oct 11 19:31:25 IST) |
|---|---|---|
| `git -C W rev-parse HEAD` | `b12c7bc71eeb3a3b235a8f64ec3a50fd3a1ee43c` | `b12c7bc71eeb3a3b235a8f64ec3a50fd3a1ee43c` |
| `git -C W branch --show-current` | `claude/store-native56-4965` | `claude/store-native56-4965` |
| `git -C W status --porcelain` | empty (clean) | empty (clean) |
| `docker ps -a … \| grep -c 5027` | 0 (6 unrelated test containers present, none mine) | **0** |
| scratch `/private/tmp/claude-501/5027` | created | deleted (`No such file or directory`) |

Walls honoured: the export was built with `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!**/.env' ':!.env'`; the three walled dirs were absent, a `find` for the other walled names counted 0, and no search printed a walled line. I opened no vault path, no `sheets/`, no sealed lane. I read H/exchange/THE_HANDOFF.md §2, §3, §8 first; the maker's and both cited doors' reports as claims only.

---

## Item 1 — the five commits, whole

`git -C W log --oneline 63d70ce4b..b12c7bc71` is exactly **five**, in order `755795dca → 10176e3da → db694f95e → 2099c2816 → b12c7bc71`, and `git merge-base --is-ancestor 63d70ce4b b12c7bc71` → rc=0 (so every earlier commit is unchanged).

Per-commit numstat matches the report exactly:
- `755795dca` +24/−7, `10176e3da` +10/−7, `db694f95e` +2/−1, `2099c2816` +2/−1 — all in `packages/spine/tests/test_notification_activation_store_support.py` (witness); `b12c7bc71` +39/−0 in `exchange/CHECKER_CHANGES.md`. Whole delta: witness 38/16 (24+10+2+2=38, 7+7+1+1=16), CHECKER_CHANGES 39/0. `git diff --name-only` names **only** those two files. Nothing else moves.

Pinned files unchanged across the delta (shas the report names, measured at both ends):
- entry `test_notification_activation_store.py`: blob `c0fc7f18…`, sha256 `df3782d53542a5e9`, `diff --quiet` rc=0.
- pinned support module `notification_activation_store_support.py`: sha256 **`c4d88fabc9ec115c`** (claimed), rc=0.
- pinned record `exchange/AUTHORITY-2026-10-11-STORE-NATIVE56.md`: sha256 **`68086eb593f4b53d`** (= the entry's `RECORD_PIN`), rc=0.
Changed files land on the report's claimed shas: witness `7421a4cc3dd70e23` (1259 lines), CHECKER_CHANGES `7dcb53ed0f619430` (850 lines).

## Item 2 — `ENTRY_NAMES` and `_entry_vocabulary`, driven

The extractor adds every `ast.Name` in Load context and every `ast.Attribute` (full `ast.unparse`), beside imports and call targets. I fed it source snippets in every form the brief names; the launcher-bearing read was seen in **all** of them: f-strings, decorators (bare and call), default args, comprehensions, lambda bodies, `with`/`except` targets, `__class__`, and — for the string-encoded reads — the indirection callee itself (`getattr`, `importlib.import_module`, `__import__`, `globals`, `vars`) is recorded as a call target. (Kwarg *names* `f(system=1)` and `global` names are not captured as reads, correctly — neither is a launcher read.) The three allow-sets match the clean entry **exactly**: IMPORTS 5/5, CALLS 20/20, NAMES 42/42 (= the report's "28 names + 14 chains"), with nothing in-entry-not-allowed and nothing allowed-not-in-entry — so no false red and no slack. Because every indirection function and every launcher-reaching attribute chain is outside the allow-sets, there is no form reachable through the allowed vocabulary alone; the whitelist is tight.

Six plants of my own (not the maker's 8c/8e/rebinding), each `touch`-ing a marker only if a real process ran, driven as the single witness in isolation:

| id | form (module level unless noted) | red line | marker? |
|---|---|---|---|
| MP1 | f-string `f"{__import__('os').system('touch …')}"` | 495 (calls) | none |
| MP2 | value-pass `sorted(['touch …'], key=unittest.loader.os.popen)` — attr-chain, **names-only catch** | **496 (names)** | none |
| MP3 | comprehension `[getattr(__import__('os'),'system')('touch …') for _ in (1,)]` | 495 (calls) | none |
| MP4 | default arg `def _mp4(_a=__import__('os').system('touch …'))` | 495 (calls) | none |
| MP5 | decorator `@__import__('os').system` on a def | 495 (calls) | none |
| MP6 | inside `native56_drift` body (runs at the inner run) | 495 (calls) | none |

Each red by name (`AssertionError: Lists differ: […] != []`), exit 1; **no marker appeared for any** (sweep: NONE), so no process ran — the red came at the source scan (lines 494 imports / 495 calls / 496 names) before `_normal()` imports the entry at 497. MP2 is caught **only** by the new names check at 496 (calls = `{sorted}` passes), which demonstrates the added allow-set is load-bearing. Entry restored, `cmp` rc=0.

## Item 3 — the three allow-set checks run before the entry import

By line order: `:494` imports, `:495` calls, `:496` names, then `:497 normal = _normal()`. Driven both ways with an f-string `__import__` plant that `touch`es a marker: **witness alone** → exit 1, marker absent (red before import, no process); **whole module** → exit 1, **marker present** (a sibling imports the entry first, process runs, red comes after). Files restored, `cmp` rc=0. This is the documented ceiling (see A1), and the gate still reds.

## Item 4 — the wordings at `:92` and the witness comment

`:92–95` names "the entry's imports, call targets, names and attribute chains, by text … any not listed in these three sets … is refused by name" — true (the three sets match the entry exactly). The witness comment `:486–491` — "When this test runs before anything imports the entry, an unlisted import, call or name is refused before it runs; in a whole-module run three sibling tests import the entry first, and in the gate the shard imports it first, so there the red comes after the run" — is true by the order I measured: the witness runs **25th of 46** (recounted via `unittest.TestLoader`), and the three siblings `test_a_changed_or_missing_record_is_refused`, `test_a_drifted_or_missing_pinned_input_is_refused_by_name`, `test_a_repinned_record_still_needs_56_passes_and_the_three_named_inputs` run at positions 1, 2, 3, each importing the entry via `_normal()`. The old overclaim ("a launcher at import time is refused by name before it can run") is gone.

## Item 5 — the deny-list message (`:505`, was `:484`)

Planted a real `subprocess.run(["/usr/bin/true"])` in the entry's inner test and admitted `subprocess`/`subprocess.run` to all three allow-sets so the deny-list is the check reached. Result: red at `:505` naming `['subprocess.Popen']` with the new suffix `+ [] : a launcher on the deny-list was called`, exit 1. Entry and witness restored, both `cmp` rc=0.

## Item 6 — the support module's own guard, two launchers re-driven

`test_support_has_no_module_owned_import_io`'s `effect_names` gained the six launchers. Re-drove `system` and `execvp` with `if False:` plants at the support module's top level (nothing runs):
- name present in `effect_names` (tip): **RED** — `AssertionError: 'system' unexpectedly found in {…}` / `'execvp' unexpectedly found in {…}`, exit 1.
- name removed from `effect_names`: **GREEN**, exit 0 — proving the added name is exactly what bites.
Support module restored to `c4d88fabc9ec115c`, witness restored; both `cmp` rc=0.

## Item 7 — the round-4 note under entry 32

Both doors' verdict sentences occur verbatim in their reports (grep count 1 each), both reports end `SAFE`, and the note cites the hand's own save paths:
- 5015 r2: "The gaps below already existed at `ec14db437`; this delta narrows them and opens none." (`DOOR-STORE56-r3-a-ordinary.md`)
- 5020: "Every one of the brief's twelve forms reds, in every variant the brief names." (`DOOR-STORE56-r3-c-coverage.md`)

Every quoted code block verifies against the two revisions: deny-list "before" (`…if launch.called], [])`) at `63d70ce4b:484`; "after" two-line form at `b12c7bc71:505-506`; `effect_names` 10-name close at `63d70ce4b:430`, 16-name at `b12c7bc71:448`; the names assertion at `b12c7bc71:496` and **absent** at `63d70ce4b` (0 matches). The trace-scope span numbers the note gives at the tip are accurate (`:193` native-source, `:195` authority-index, `product_graph` at `:199/:213/:215/:221`, `:1096`).

**Trailers.** All five round-4 commits carry three contiguous trailers: `Claude-Session: libration-phase-1-784211`, `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, `Claude-Session: https://claude.ai/code/session_0156dvruAeechNVNWiviCYqm` — so each carries **two `Claude-Session` lines** (worktree id + session URL), as the report says (see A2).

## Item 8 — modules, archmap, person-data, containers

Each run once in W (`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5027 PYTHONPATH=W python3 -P -m unittest …`, one per shell call, no `cd` chain):
- `test_notification_activation_store`: `Ran 1 test in 0.004s` / `OK`
- `test_notification_activation_store_support`: `Ran 46 tests in 1.250s` / `OK`
- `test_suite_integrity`: `Ran 6 tests in 41.905s` / `OK` (only extra output a `StarletteDeprecationWarning` from the user site's fastapi)
- `python3 -P W/tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0
- Person-data over the added lines of `git diff -U0 63d70ce4b..b12c7bc71` with `packages.spine.pii.non_fictional_pii` (loaded from `packages/spine/pii.py`): `exchange/CHECKER_CHANGES.md` 39 added, `test_notification_activation_store_support.py` 38 added, total 77 — **no hits** (`[]`).
- `docker ps -a … | grep -c 5027` → **0** at the end.

---

## BLOCKING

**None.** The delta is a strict strengthening: it adds a third allow-set (names + attribute chains), improves two assertion messages and extends the support guard by six launcher names, and removes/weakens no existing check. The new names allow-set matches the entry exactly (no false red) and reds every bypass form the brief names, including the maker's prior 8c/8e/rebinding gaps (MP2 confirms the names check is what closes them). No form reachable through the allowed vocabulary alone invokes a launcher, so the delta acquires no bypass. Entry, pinned record and pinned support module are byte-unchanged; all three modules and archmap are green; person-data is clean; no container is left.

## Advisory

- **A1. The witness's documented ceiling is real and unchanged by this delta: in a whole-module or gate run, a caught import-time launcher executes once before the red.** My whole-module drive (item 3) left a marker — a real process ran — while the module still `FAILED`. This is pre-existing (door 5015 r2 A1, door 5020 A2), now honestly stated in the comment `:486–491` and in the note's ceiling, and the red still refuses the landing, so it blocks nothing. No cure is owed of this round; I note it so the next reader does not read "refused before it runs" as unconditional.
  - An `exec*` at import time would replace the shard process before this witness reports (door 5016 A3, 5020 A2); the shard runner judges by return code and `total_tests > 0` across shards (`evals/statespec_shards.py`, a sealed file) — not re-driven here.
- **A2. Each round-4 commit carries two `Claude-Session:` trailer lines** (`libration-phase-1-784211` and the session URL). The maker disclosed this; `check_landing.py` asks only for one `*-Session` key plus the attribution key, so it accepts both, and `git interpret-trailers --parse` reads all three. Cosmetic for a record; a hand that wants a single session line should collapse them at land.
- **A3. For string-encoded reads the token named in the red is the indirection callee, not the launcher string.** `getattr(x,"system")`, `importlib.import_module("os")`, `__import__("os")`, `globals()[…]`, `vars(…)[…]` all red at the **calls** check (`getattr`/`importlib.import_module`/`__import__`/`globals`/`vars` are not in `ENTRY_CALLS`), because the launcher name inside the string is not an AST node the names check can see. The comment `:92`'s "a launcher among them, is refused by name" holds in effect (the landing reds and names the indirection), but the named token is the indirection function, not the launcher. Wording precision only; no behaviour gap.

## Could not verify

- **Python 3.12.14 and CI Linux.** I ran local macOS CPython 3.14.3 only. The maker's claim of a clean `OK` on 3.12.14 is not reproduced, and whether `ast.unparse` spellings differ on 3.12 (which could false-red the names allow-set on CI) is not established — `ast.unparse` output is stable across 3.9+, but I did not measure it. A gate green there is a separate oracle (§3.13).
- **The maker's exact 8c/8e/rebinding plants** were not re-driven; the brief directed me to my own plants, and I confirmed the mechanism independently (MP2 value-pass caught at names; string-encoded caught at calls).
- **The round-4 note's `ec14db437`-era line numbers and the two history files** carrying the old digest `150ba9b0dee1547a…` (door 5015 r2 A3 territory, wording-only). I verified the tip span numbers; I did not re-derive the before-revision originals.

SAFE
