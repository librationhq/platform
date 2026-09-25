# M-2b + M-3b — the instrument follow-ups the doors named · MAKER 4534 (Opus 5.5)

*Written 2026-09-25 04:45 IST (2026-09-24 23:15 UTC, from `date`). Maker 4534. I spawned no agents. I started no container: both modules are DB-free, and the brief named none.*

- **Tip I built on:** `origin/main` = `d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8`. I fetched at the start and again before pushing; it had not moved.
- **Branch:** `claude/m2b-m3b-instrument-followups-4534`.
- **Worktree:** `~/Work/.libration-platform-worktrees/m2b-4534`.
- **Pushed:** **`d1deb55e5a2e596753105b9d65e03024fda65eae`** (`git ls-remote` agrees). Five commits on main. Nothing landed, and no pull request was opened.
- **Where the scratch lives:** only under `<scratchpad>/4534/`: the patch scripts, `sabotage_ledger.py`, `sabotage_map.py` and the run captures.

## 1 · Failure modes, written before the code

The same lists are in the modules: the ledger test's items 15–17, and test_archmap's F4, F8b and F9.

**The ledger (M-2b)**
- **L15 (door 4533 A13).** Rule 13's run marker was met by a name that is not the witness module's.
  - One was its SHORT name. `DOOR-4494.md:114` has "`spine-intake-test-pg-4494` … rc=0", and that line passed for `test_intake`.
  - One was a LONGER module's name. It was a substring test, so `test_console` matched inside `test_console_holds`.
- **L16 (door 4533 A14).** Some lies got past a sabotage of the checker that survived:
  - counts that are right on `rows:` but wrong on one `state` line (S4, S4b);
  - the door line `test_console_holds rc=1 Ran 27 tests FAILED` (R13b);
  - a line naming the module with no marker (R13c);
  - a GREEN row whose only witness is a third party's, with a module-wide `HEDGED` key (R14b).
- **L17 (door 4533 A15).** A row could leave RED with nothing in its columns to justify it, on any row, not only a pinned one:
  - SCOPE-PHASE-n on an `ac`, `loop`, `journey` or `refusal` row, on a map gap, or on an `SC-P1.` item;
  - SUPERSEDED onto a row that does not name it;
  - `unsettled: x` on an unbuilt gap;
  - AMBER naming an unrelated mechanism with no witness.
- **L10 (confirm).** Rule 10 must fail closed when the floors file yields no AC.

**The map (M-3b)**
- **F8b (door 4532 A13, A15).** A route could be printed without a prefix it may carry. The receivers affected were a router built by a factory, bound inside a function, imported or passed in, or re-bound, or one whose `.prefix` is set after construction. Separately, a registration used as a decorator was dropped silently: `@x.add_api_route`, `@x.mount`, `@x.include_router`.
- **F9 (door 4531 A1).** An openssl run made through a name was not seen: `proof/tsa.py`'s `[OPENSSL, "ts", …]`.
- **F4 (door 4531 A7).** A stamp anywhere but the header went unseen on the day it was generated (door 4531's σ2b).
- **The read witness's two residual ceilings** (a read outside the repository; a symlink judged by `normpath`) stay ceilings and are named.

## 2 · Each door finding → its new state

| Finding | New state | Evidence |
|---|---|---|
| **4533 A13** (the short name) | **CURED** | Rule 13 now reads the module's full name as a whole token (`(?<!\w)test_x(?!\w)`), never the short name and never a substring. The DOOR-4494 plant and the `test_console`-in-`test_console_holds` plant were red first, now refused. Sabotages A13a and A13b are RED. **Consequence for the ledger** (section 5, first item): 7 rows cite DOOR-4472; R-ALL.roles goes GREEN → AMBER. |
| **4533 A14** (five survivors) | **CURED** | S4, S4b, R13b, R13c and R14b were **GREEN at `d68cc7ad`** and are **RED at `d1deb55e`** (section 3). |
| **4533 A15** (A1's class beyond the pins) | **CURED for NEW-1..NEW-6, plus two more shapes; NARROWED overall** | Refused, each red first:<br>• NEW-1: G-A9-a → SCOPE-PHASE-2<br>• NEW-2: an `ac` → SCOPE-PHASE-3<br>• NEW-3: G-LS-1 → SCOPE-PHASE-2<br>• NEW-3b: an integration gap → SCOPE-PHASE-2<br>• NEW-3c: an `SC-P1.` item → SCOPE-PHASE-2<br>• NEW-4: SUPERSEDED onto a row that does not name it<br>• NEW-5: `unsettled: x` on an unbuilt gap<br>• NEW-6: AMBER with an unrelated mechanism and no witness<br>Remaining, now ceiling (g): an AMBER naming a real mechanism and a real but unrelated witness still passes, and so does a `scope` or `integration` row moved to a later phase. Both stay a door's reading. |
| **4533 A16** (§8.7's I-5 sentence) | **Already corrected on `main`** | Not my work: `exchange/TESTING_DOCTRINE.md` §8.7 carries the hand's 03:31 IST correction at `d68cc7ad`. |
| **4533, rule 10 fails closed** | **CONFIRMED** | Sabotage R10 is RED at `d68cc7ad` and RED at `d1deb55e`. |
| **4532 A13** (the "factory" example is false; prefix-less rows) | **CURED** | The header's false example is gone, and the header now names exactly what is read, listed and not seen. Listed by kind, never by value:<br>• a factory-built, function-local, imported or passed-in receiver;<br>• an assignment to any `.prefix`;<br>• a router name bound again;<br>• every route on such a router.<br>A parameter annotated `FastAPI` is read; that is the SPA catch-all's `target`, so the map keeps 50 routes and 0 shapes. M1–M4 are RED. |
| **4532 A14** (H1–H10 past the run-time hook) | **UNCHANGED, except two named** | The brief did not ask for these cures. H8 (a read outside the repository) and H3 (a symlink judged by `normpath`) are named as ceilings in the test module's docstring. H1/H1b, H2, H4, H5b, H6 and H10 stay open and advisory. The door's cures are small: assert the probe's `main()` returns 0; run the probe with `-I`; use `realpath`; refuse a relative `open`; add `os.fork` to `BAD`. |
| **4532 A15** (a decorator named in the call list is dropped) | **CURED** | `@x.add_api_route`, and the other `_UNREAD_CALLS` names used as decorators, are listed as "a route registered by `…`". `@x.mount` and `@x.include_router` are listed as "`… used as a decorator`". M5 and M6 are RED. |
| **4531 A1** (tsa's openssl `—`) | **CURED** | The rule, stated in §7's prose and applied to every module: an argument list whose first element is the literal `"openssl"`, or a name the module binds at its top level to an expression in which that literal appears. The tsa row now reads `openssl cms -verify`, `openssl ts -query`, `openssl ts -reply`, `openssl ts -verify`. M7 is RED. |
| **4531 A7** (the stamp tooth scans only the header) | **CURED** | F4 scans the whole of a generation from a planted tree that carries no date, time or sha, and it still scans the committed header. σ2b (M8) was GREEN at `d68cc7ad` and is now RED. M9 (a clock time) and M10 (a header stamp only for the real tree) are RED. |
| **4531, the read witness's residual ceilings** | **CEILINGS NAMED, verbatim** | In test_archmap's module docstring, in door 4531's words:<br>• "The hook does not judge an `open` outside the checkout, so a bypass read of an out-of-repo path, such as a vault path, would pass."<br>• "The hook judges `os.path.normpath(...)`, not `os.path.realpath(...)`, so a symlink inside the walk hides its target from it." |

## 3 · The sabotage table

`<scratch>/4534/sabotage_ledger.py` and `sabotage_map.py` apply one hunk each, run the module, and restore the file. For the map, the map is also **regenerated** under each sabotage, so F1 cannot catch it; that is the adversarial case. A trailing `--base` runs the same hunk on `origin/main`'s files.

**Ledger.** Base = `d68cc7ad`, cured = `d1deb55e`. Controls: `Ran 3 tests in 0.368s / OK` at base, `Ran 3 tests in 0.365s / OK` at the cure.

| Sabotage | At `d68cc7ad` | At `d1deb55e` |
|---|---|---|
| S4 counts: compare only the rows line | GREEN (survives): `Ran 3 tests in 0.312s / OK` | **RED**: `FAILED (failures=1)` |
| S4b counts: ignore the state lines | GREEN (survives) | **RED** |
| R13b rule 13: drop the FAIL exclusion | GREEN (survives) | **RED** |
| R13c rule 13: empty `GREEN_RUN` | GREEN (survives) | **RED** |
| R14b rule 14: module-wide `HEDGED` keys stop matching | GREEN (survives) | **RED** |
| R10 the floors check no longer fails closed | RED | **RED** |
| A13a the short name matches again | — (not a hunk at base) | **RED** |
| A13b a substring matches (a longer module) | — | **RED** |
| N1 a later phase on any class | — | **RED** |
| N2 a later phase on a map gap | — | **RED** |
| N3 an `SC-P` id's phase ignored | — | **RED** |
| N4 a supersession need not be named | — | **RED** |
| N5 `unsettled:` on any row | — | **RED** |
| N6 AMBER with a mechanism and no witness | — | **RED** |
| P-ctl the planted door line is never tracked (the control) | — | **RED** |

Every RED line reads `Ran 3 tests in 0.3xs / FAILED (failures=1)`.

**Red first, the witnesses before the cure.** At `9f6dbe81`:

```
FAIL: … (lie="A13 the short name inside a container's name (DOOR-4494:114)")
FAIL: … (lie='NEW-1 a gap of an ac moved to a later phase')
FAIL: … (lie='NEW-2 an ac moved to a later phase')
FAIL: … (lie='NEW-3 a loop gap moved to a later phase')
FAIL: … (lie='NEW-3b an integration gap moved to a later phase')
FAIL: … (lie='NEW-3c a Phase-1 scope item moved to a later phase')
FAIL: … (lie='NEW-4 superseded by a row that does not name it')
FAIL: … (lie='NEW-5 an unbuilt gap made AMBER by an unsettled reason')
FAIL: … (lie='NEW-6 an unbuilt gap made AMBER by an unrelated mechanism')
FAIL: … (lie="A13 a longer module's green run")
Ran 3 tests in 0.334s
FAILED (failures=10)
```

At `8308dc6d`: `Ran 3 tests in 0.378s` / `OK`.

**Map.** Base = `d68cc7ad`, cured = `d1deb55e`. Controls: `Ran 9 tests in 3.733s / OK` at base, `Ran 11 tests in 3.026s / OK` at the cure.

| Sabotage (map regenerated) | At `d68cc7ad` | At `d1deb55e`: the test that goes red |
|---|---|---|
| M1 a `.prefix` set after construction not seen | — | **RED**: F8b `test_a_router_the_reader_cannot_resolve_is_listed` |
| M2 a router's name bound again not seen | — | **RED**: F8b |
| M3 any receiver read, prefix-less when unknown | — | **RED**: F8b. The one-hunk form errored (`errors=1`, a KeyError). The faithful two-hunk form, `prefix.get(recv, "")`, is `FAILED (failures=1)` on F8b. |
| M4 a parameter annotated `FastAPI` no longer read | — | **RED**: F8b |
| M5 a decorator named in the call list dropped | — | **RED**: F8b |
| M6 `mount`/`include_router` decorators dropped | — | **RED**: F8b |
| M7 an openssl run through a name not seen | — | **RED**: F9 `test_an_openssl_run_through_a_name_is_seen` |
| M8 door 4531's σ2b: `*as of <today>*` appended to §8 | **GREEN (survives)**: `Ran 9 tests in 3.728s / OK` | **RED**: F4 |
| M9 a clock time `HH:MM` in §2's prose | — | **RED**: F4 |
| M10 a date in the header only when `api/app.py` exists | — | **RED**: F4's kept header scan. The planted scan alone misses it, which is why the header scan stays. |

**Red first.** At `5e7e0627`:

```
FAIL: test_a_router_the_reader_cannot_resolve_is_listed
FAIL: test_an_openssl_run_through_a_name_is_seen
Ran 11 tests in 2.736s
FAILED (failures=2)
```

At `5705a111`: `Ran 11 tests in 2.944s` / `OK`.

## 4 · Commands, with their verbatim result lines (at `d1deb55e` unless marked)

**Setup**
- `git -C "…/Libration AI Platform" fetch origin` then `rev-parse origin/main` → `d68cc7ad0fe37dcbac4ced9c6538e7af70cb1bc8`.
- `git … worktree add -b claude/m2b-m3b-instrument-followups-4534 …/m2b-4534 origin/main` → `HEAD is now at d68cc7ad evidence, exchange: M-2's door (4533 SAFE), …`.

**The counts block**
- `python3 -m packages.spine.tests.test_capability_ledger` (the `__main__`) printed, exit 0:

```
rows: 200
class loop: 14
class ac: 69
class journey: 20
class integration: 19
class refusal: 61
class scope: 17
state GREEN: 53
state AMBER: 59
state RED: 58
state WAITS-FOUNDER: 13
state SCOPE-PHASE-2: 12
state SCOPE-PHASE-4: 2
state SCOPE-PHASE-5: 3
state SUPERSEDED: 0
```

It is pasted as the ledger's `## Counts` block.

**The map, regenerated and checked**
- `python3 tools/archmap.py > ARCHITECTURE_MAP.md`, then `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- The same check on Python 3.14.3, 3.12.14 and 3.9.6, each under `PYTHONHASHSEED=random LC_ALL=C` and again from `cwd=/`: byte-equal each time.

**Each module alone**
- `/usr/bin/time -p python3 -m unittest packages.spine.tests.test_capability_ledger` → `Ran 3 tests in 0.371s` / `OK` / `real 1.51`.
- `/usr/bin/time -p python3 -m unittest packages.spine.tests.test_archmap` → `Ran 11 tests in 2.974s` / `OK` / `real 3.06`. At base it was `Ran 9 tests in 3.7s`. The explorer now runs once per module run: §3 does not depend on the planted tree.

**The brief's three-module run**
- `python3 -m unittest packages.spine.tests.test_capability_ledger packages.spine.tests.test_archmap packages.spine.tests.test_suite_integrity` → `Ran 20 tests in 30.935s` / `OK`, exit 0.

**The partition** (read-only: `statespec_shards.discover()` / `partition(mods, 6)` / `check_complete`)
- `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`.
- `test_archmap -> shard 4 of 6, position 2`; `test_capability_ledger -> shard 2 of 6, position 3`; `test_suite_integrity -> shard 2 of 6, position 19`.
- No module was added or removed, so the partition is `origin/main`'s.

**The landing checker**
- `python3 evals/check_landing.py --base origin/main --head HEAD` → exit 0:
  - `check_landing: base origin/main  head HEAD  5 commit(s)  5 path(s)`
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `• trailers: ✓ 5 commit(s)` (4 at the first run)
  - `• person-data: ✓ clean over 352 added line(s) in 5 file(s)`
  - `check_landing: ✓ all five checks clean`

**Leaks and push**
- `git diff origin/main..HEAD | grep '^+' | grep -cE '/Users/|/private/|/home/'` → `0`.
- `git push -u origin claude/m2b-m3b-instrument-followups-4534` → `* [new branch] claude/m2b-m3b-instrument-followups-4534 -> claude/m2b-m3b-instrument-followups-4534`.
- `git ls-remote` → `d1deb55e5a2e596753105b9d65e03024fda65eae`.
- `git status --short | wc -l` → `0`.

## 5 · Files changed (at `d1deb55e`; `git diff --numstat origin/main..HEAD`)

| File | +/− | Lines | Bytes | sha256 (16) |
|---|---|---|---|---|
| `packages/spine/tests/test_capability_ledger.py` | +148 −15 | 859 | 44,285 | `3eb908eaa9cfa779` |
| `exchange/CAPABILITY_LEDGER.md` | +15 −15 | 316 | 78,960 | `073aabfb665e7ecb` |
| `tools/archmap.py` | +86 −31 | 583 | 32,290 | `697af6d6a2b60e54` |
| `ARCHITECTURE_MAP.md` (regenerated only) | +4 −4 | 1413 | 79,287 | `1c2b092dce15483c` |
| `packages/spine/tests/test_archmap.py` | +99 −5 | 432 | 24,865 | `ae904297b6a12a6e` |

**The commits, oldest first**
1. `9f6dbe81`: ledger witnesses, red (10).
2. `8308dc6d`: ledger cure and ledger edits, green.
3. `5e7e0627`: map witnesses, red (2).
4. `5705a111`: generator cure and map regeneration, green.
5. `d1deb55e`: F4 keeps the committed header's scan beside the planted scan, green.

**Every removed line in the two test modules** (`git diff … | grep '^-'`):
- **The ledger test**
  - `_ran_green`'s short-name and substring matching (the cure).
  - `_check_row`'s `ids` parameter, which became `by_id`.
  - The fixture's L-1 capability ("intake" → "intake (supersedes R-1)").
  - The fixture's I-1, now witnessed and no longer `unsettled:`.
  - Two lies moved from I-1 to the new unsettled fixture row G-LS-3. The rule and the fragment are the same: "an unsettled row that is not AMBER" and X7.
- **test_archmap.py**
  - The F4 header-only stamp lines, replaced by the planted whole scan plus the same header scan (with the time shape added).
  - One docstring line.
- **Nothing was skipped or weakened.** The kept header scan is what makes F4 a superset of the old tooth (M10).

## 6 · What I read differently from the brief, and what I did not do

1. **The rule 13 anchor.** The brief asks for "a module path or a `::`-qualified name, never a bare short name". A strict path-or-`::` rule would refuse **56 of 58** honest GREEN (row, module) pairs, which I measured, because door reports tabulate by the bare module name (`test_console_holds | Ran 27 tests | OK`). So I anchor on the module's full name as a whole token. Every path spelling carries it (`tests/test_x.py`, `packages.spine.tests.test_x`, `test_x::Class`). The short name without `test_` is never read, and neither is a longer module's name. **This is the orchestrator's to confirm.**
2. **The ledger moved, and this is consequential.** Under the anchor, 8 GREEN (row, module) pairs had only DOOR-4522:138's short-name list: "access_matrix, … api, … cascade_cancel".
   - **7 rows** (R-S1.body/.forged/.oversize/.deflection/.handoff, R-ALL.shield, R-S7.webhook) add `evidence/doors/u2g-console-text-2026-09-24/DOOR-4472.md`.
     - Its run at `2964a05c` lists `test_api Ran 23 tests … OK` (:245) and `test_cascade_cancel Ran 22 tests … OK` (:249).
     - I checked by `ast` at `2964a05c` that every one of these rows' witness defs is in its named class.
     - 4472's tree is already in the ledger header's list.
   - **R-ALL.roles** has no tracked door naming `test_access_matrix` beside a green run.
     - The only other full-name line is `exchange/blind-investigation-2026-09-01/phase3-verdicts.md:125`. That line says the instrument "certifies the defect", so I did not use it.
     - The row goes **GREEN → AMBER**, the hedge direction, and its capability says why.
   - Counts: GREEN 54 → 53, AMBER 58 → 59.
   - The ledger's header sentences on rule 13, AMBER, SCOPE-PHASE-n and SUPERSEDED now state the rules as the test reads them.
3. **`UNSETTLED` is a pinned set that only shrinks** (G-LS-3, G-A2-d, SC-P1.judge-charter). This is my reading of how NEW-5 can be refused mechanically: an `unsettled:` reason's truth cannot be read by a machine. It follows `WAITS_FOUNDER`'s design.
4. **SCOPE-PHASE-n is allowed only on `scope` and `integration` rows, never on a `G-` id.** That is stricter than door 4533's suggestion (ac/loop/journey/G-), because it also refuses `refusal` rows; the list fails closed.
   - I added the `SC-P<n>.` id rule (a scope row's phase is its id's). Before it, SC-P1.dependency-register RED → SCOPE-PHASE-2 would have passed, which is A1's class on an unpinned row.
5. **The header's "NOT SEEN" versus "LISTED".** The brief asks the header to say that a router built by a factory or given a prefix after construction is NOT SEEN, and also asks the generator to LIST it. By the header's own vocabulary, NOT SEEN means absent from the list.
   - I built the listing, which is the stronger of the two.
   - The header says, in those words, that such a router "is NOT SEEN as a router: its routes are listed, never printed without the prefix".
   - It names what stays NOT SEEN at all: an aliased verb, a `getattr`, a prefix given by `setattr`, a router given its routes another way, and the routes, in their own module, of a router whose `.prefix` another module assigns. That last assignment is itself listed.
6. **A parameter annotated `FastAPI` is read** (an app has no prefix). Without that rule, the SPA catch-all (`api/app.py::target` inside `mount_console`) would have gone from READ to listed. The map keeps 50 routes and 0 shapes.
7. **F4's scan.** The committed map's body cannot be scanned bare: its quoted docstrings carry ruling dates, as door 4531's Item 5 found. So the whole-map scan runs on a planted generation, and the committed header is still scanned.
8. **The trailers.** `check_landing` requires a `Landing-Basis:` trailer. The brief named only `Co-Authored-By` and `Claude-Session`. I used the form M-2's maker used: `Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3`.
9. **Not done, because not asked:**
   - door 4532 A14's H1/H1b, H2, H4, H5b, H6 and H10 cures;
   - door 4531 A6 (F1 prints whole lines) and A8's small points;
   - door 4533 A4, A9, A11 and A12, which are unchanged by design or belong to the hand.
10. **Not established:**
    - Linux byte-equality of the map (CI's shard 4 is the witness);
    - the full shards 2 and 4;
    - any DB test, since none was run.

## 7 · Draft register entry for the hand (`exchange/CHECKER_CHANGES.md`)

> ## N · 2026-09-25 — the measuring instruments' follow-ups: the ledger's run marker and state rules, the map's router resolution, openssl rule and stamp tooth (M-2b + M-3b; rulings 64, 89, 107)
>
> - **What changed (the ledger test, `packages/spine/tests/test_capability_ledger.py`):**
>   - Rule 13's run marker is the witness module's full name as a whole token. The short name and a longer module's name are not read (door 4533 A13).
>   - The self-check gains a lie for each of door 4533 A14's five surviving sabotages. The planted door lines are held in memory with a control.
>   - A new rule 17, on every row: SCOPE-PHASE-n only on `scope` and `integration` rows, never on a map gap, and on an `SC-P<n>.` row only its own phase; SUPERSEDED only onto a row that names it; `unsettled:` only on the pinned `UNSETTLED` set, which only shrinks; AMBER with a mechanism names a witness (A15).
> - **What changed (the ledger, `exchange/CAPABILITY_LEDGER.md`):** seven GREEN rows add DOOR-4472 as evidence. R-ALL.roles goes GREEN → AMBER: no tracked door names `test_access_matrix` green by its full name. Counts: GREEN 53, AMBER 59.
> - **What changed (the map):**
>   - `tools/archmap.py` reads a route only on a receiver bound once at module level to `APIRouter(…)`/`FastAPI(…)`, or on a parameter annotated `FastAPI`. A factory-built, function-local, imported or passed-in receiver, a `.prefix` set after construction, and a re-bound router name are listed with their routes (door 4532 A13).
>   - Registration names used as decorators are listed (A15).
>   - One openssl rule in §7: the literal, or a name bound to an expression holding it; `proof/tsa.py`'s four verbs now show (door 4531 A1).
>   - The header's false "factory" example is removed.
>   - In `test_archmap.py`, F4 scans the whole of a planted generation plus the committed header (door 4531 A7), and the docstring names the read witness's two residual ceilings in door 4531's words.
>   - `ARCHITECTURE_MAP.md` is regenerated: +4 −4 lines, 50 routes and 0 shapes unchanged.
> - **Why:** the doors' advisories on M-2 (4533) and M-3 (4531, 4532), under ruling 64.
> - **Commits (the maker's branch `claude/m2b-m3b-instrument-followups-4534`, maker 4534, Opus 5.5):**
>   - `9f6dbe81` (ledger witnesses, red: 10) and `8308dc6d` (ledger cure);
>   - `5e7e0627` (map witnesses, red: 2) and `5705a111` (generator cure and map);
>   - `d1deb55e` (F4 keeps the header scan).
> - **The doors:** [ordinary door ____; bypass door ____ — to be filled].
> - **Disclosed narrowing / ceilings:**
>   - Ledger ceiling (g): relatedness of an AMBER's mechanism and witness, and a scope or integration row's phase, stay a door's reading.
>   - Ceiling (f): a `Ran N tests` whose verdict sits on the next line still counts as green.
>   - The map: the read witness's H3 and H8 ceilings are named; door 4532 A14's other evasions stay open, advisory.
> - **Revert:** `git revert` of the landed commits, newest first. It restores the short-name marker, the pinned-only state rules, the prefix-less reading and the header-only stamp scan, and returns R-ALL.roles to GREEN on DOOR-4522's list.
> - **Digest:** the next 09:00 IST digest.

## 8 · Revert

On the branch: `git revert --no-edit d1deb55e 5705a111 5e7e0627 8308dc6d 9f6dbe81`. After a landing, revert the landed shas, newest first.

## 9 · Slips disclosed, and cost

- **Two of my own sabotage hunks were wrong at first:**
  - M3's one-hunk form raises a KeyError (`errors=1`). The faithful two-hunk form is reported beside it.
  - M10's first spelling concatenated a string with a list, which errored at `setUpClass` (`Ran 0 tests … errors=1`). The corrected spelling is the one reported.
  - Every file was restored after each run: `git status --short` was empty at the end, and `--check` was byte-equal.
- **Searches.** Every `git grep` carried the wall exclusions. None printed a line from a walled path. The hits under `crucible/` were `BOOK_*` files, which are not walled.
- **The design file** was read at the path the brief gave, in the `claude-continuation-20260923` worktree. I did not modify it.
- **Cost:** this worker only, with no sub-agents and no containers. The session's remaining-token counter went from about 14.96M to about 14.73M, so about 0.23M tokens. That is approximate, not metered.
