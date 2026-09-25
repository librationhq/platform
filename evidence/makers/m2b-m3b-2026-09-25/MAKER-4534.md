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

*Superseded by §10.6: doors 4535 A8 and 4536 A8 corrected it. It is kept here as first written. Its R-ALL.roles premise was false; see §10.2.*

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

## 10 · The cure (doors 4535 and 4536)

*Appended 2026-09-25 08:30 IST (02:57 UTC), from `date`. Maker 4534. I spawned no agents and started no container.*

**Where things stand**
- **The tip, unchanged:** `origin/main` is still `d68cc7ad`.
- **Commits:** four new ones on top of `d1deb55e`. Nothing was amended or force-pushed.
  - `310ec7ff`: the ledger's lies, red first;
  - `fa44f0c4`: the ledger's cure;
  - `e82820fe`: the map's teeth, red first;
  - `3df0d69f`: the map's cure.
- **Pushed:** **`3df0d69f468f94932aa78eb960610958fe791f16`** (`git ls-remote` agrees).

### 10.1 · Failure modes, written before the code
These are the ledger test's items 18–20 and test_archmap's F3c, F4b and F8b/F9 additions.

- **Ledger L18.** A row relabelled into another class passes that class's rules; for example, `AC-9` relabelled `scope` goes to SCOPE-PHASE-3. Doors 4536 A1, 4535 A4.
- **Ledger L19.** A supersession can be met by a mere mention; by a longer id (`L-S4.close` "names" `L-S4`); onto a RED target; or by two rows superseding each other. Doors 4536 A2, 4535 A3.
- **Ledger L20.** Rule 13 can be met by a line that is not a green run: `not OK`, `Ran 0 tests`, `ERROR`, `errors=`, `skipped=`; another module's marker in another segment of the line; the name inside a longer word. Doors 4536 A3 (G1–G5), 4535 A6b.
- **Map F3c.** The teeth ran a patched generator: `setUpClass` cached `state_model()`, so F3's spy stopped seeing §3's builder. Doors 4536 B1, 4535 A2.
- **Map F4b.** A stamp made only for the real tree, outside the header. Doors 4536 A4 (ST2), 4535 A7 (M11, M11b).
- **Map F8b, extended.** Each of these printed a false path:
  - a double construction under one name (4535 A6a);
  - a `FastAPI` parameter that shares a router's name (4536 A5 S24), is re-bound in its body, or is shadowed in a nested def;
  - `**` keywords (S7);
  - an include into a router (S8);
  - a mounted sub-app (S9);
  - a re-binding by import (S10), `except … as` (S11), or `def`/`class`;
  - a `.prefix` set through an alias, a subscript or a parameter (S12, S13; 4535 A5).
- **Map F9, extended.** A name bound to a path literal was not seen; a dict holding `'openssl'` beside `'git'` was read as openssl (4535 A9).

### 10.2 · Each finding → its new state

| Finding | New state | Evidence |
|---|---|---|
| **4536 B1 = 4535 A2** (F3's spy lost `state_model()`) | **CURED, and DISCLOSED** in test_archmap's docstring (F3c, "DISCLOSED NARROWING of `d1deb55e`") | `setUpClass` no longer patches the generator; only the planted generators reuse §3's lines. **SM1**, door 4536's exact shape (a `getattr(Path(<outside the checkout>), "read_text")` read inside `state_model()`, length printed into the map, map regenerated), was **GREEN at `d1deb55e`** and is **RED at `3df0d69f`**: `FAILED (errors=1)`, `test_the_generator_reads_only_its_walk`. SM2 (reading `START_HERE.md` only when `sys.argv[0] != '-c'`) goes GREEN → RED on the same test. F3c `test_the_teeth_run_the_generator_unpatched` was red first at `e82820fe`. |
| **4536 A1 = 4535 A4** (class not bound to id) | **CURED** | Rule 18 `ID_CLASS`: AC-, G-A, G-FM- → ac; L-, G-LS- → loop; J-, G-J → journey; I-, G-I- → integration; R- → refusal; SC- → scope. All 200 rows already agree. L1, L1b and L1c were red first; sabotage C1 is RED. |
| **4536 A2 = 4535 A3** (supersession met by a mention) | **CURED** | Rule 19: the target's capability says `supersedes <id>`, with the id not followed by `.`, `-` or a word character, and the target is neither RED nor superseded, which refuses a cycle. L2, L2b, L3 and L3b were red first; U1–U4 are RED. |
| **4536 A3 = 4535 A6b** (rule 13's marker) | **CURED** | Rule 20:<br>• `NOT_GREEN` = `FAIL\|ERROR\|errors=\|skipped=\|Ran 0 tests\|not OK` on the line;<br>• the name and the marker must share a segment (split at `;`, `,`, `·`).<br>G1, G2, G3, G3b, G4 and G5 were red first. I added G3c (`ERROR` alone), so each exclusion has its own lie; A13c (`xtest_console_holds`) witnesses the anchor's left half.<br>A13c survived at `d1deb55e` and is RED now. G-ERR, G-ERRS, G-SKIP, G-RAN0, G-NOTOK and G-SEG are all RED.<br>G8 and G9 (`test_console-holds`) stay ceiling (f), named there. |
| **4536 A4 = 4535 A7** (a stamp only for the real tree) | **CURED** | F4b `test_the_generator_calls_no_clock`, by `ast` over `tools/archmap.py`, refuses:<br>• an import of `datetime`, `time`, `calendar` or `zoneinfo`, a name for one, or a string equal to one;<br>• `.today`/`.now`/`.strftime`-like attributes;<br>• file-time attributes.<br>M11 (door 4536's ST2) and M11b were **GREEN at `d1deb55e`** and are **RED**. Ceiling, in its docstring: a clock reached through a computed name. |
| **4536 A5** (S24) | **CURED** | A `FastAPI` parameter that shares a module router's name is listed. K11 is RED. |
| **4536 A6 = 4535 A5** (residual false §4 shapes; the header overclaimed) | **CURED for every shape planted; the rest NAMED** | Cured, each with its own sabotage RED:<br>• S7 `**` (K1);<br>• S8 include into a router, listed and blinded (K2, K3);<br>• S9 mounted sub-app, listed and blinded (K4, K5);<br>• S10 import (K6);<br>• S11 `except … as` (K8);<br>• 4535's `def`/`class` re-binding (K7);<br>• S12/S13 `.prefix` through an alias, subscript or parameter: every route of the module is listed (K9);<br>• a `FastAPI` parameter re-bound in its body or shadowed in a nested def (K12).<br>The header's NOT SEEN names what is left: an aliased verb; a `getattr`; a prefix given by `setattr`; routes given another way; a re-binding by a `match` capture; and the routes, in their own module, of a router whose `.prefix` another module assigns, or that another module includes into a router or mounts. Product code is unchanged: **50 routes, 0 shapes**. |
| **4536 A7 = 4535 A1** (R-ALL.roles on a false premise) | **CURED; my premise was false** | `evals/records/door-page-lane-2026-08-28.md:84` reads `test_access_matrix **6 OK** (75 surfaces live)`.<br>• The record's commit is `5cd2279d` (2026-08-28). Both witness defs were added at `2423cd42` (2026-08-04), and by `ast` both are in `AccessMatrixTest` at `5cd2279d` (`6 True True`).<br>• The row now cites that record beside DOOR-4522. Its capability is restored to `main`'s exact words, so the false sentence is gone, and it is **GREEN** again.<br>• Counts: **GREEN 54, AMBER 58**, the same as `main`.<br>• §6 item 2 and §7 above carry the false premise as first written; §10.6 corrects the entry. |
| **4536 A8** (the pinned sets) | **DONE** | The module comment and §10.6 say it in the door's words. |
| **4535 A6a** (first-construction filter unwitnessed) | **CURED** | F8b plants a double construction. M14 was **GREEN at `d1deb55e`** and is **RED**. |
| **4535 A8** (the register entry's four corrections) | **DONE** | §10.6. |
| **4535 A9** (openssl edges) | **CURED, with the rest stated** | A name is openssl when its top-level binding holds a string literal and every string literal in it is `"openssl"` or a path ending `/openssl`. That makes the path-literal name seen and the dict beside `git` not; F9's two edges were red first, and K13 is RED.<br>§7's paragraph states the rule and what it does not see: a path literal written in the list itself; a name imported or bound inside a function; a first element built any other way. The header points there. |

### 10.3 · Red first, pasted
At `310ec7ff`, the ledger:
```
FAIL: … (lie='L1 an ac relabelled scope, then a later phase')
FAIL: … (lie='L1b a loop relabelled journey')
FAIL: … (lie='L1c a refusal relabelled scope')
FAIL: … (lie='L2 superseded onto a row that only mentions it')
FAIL: … (lie='L2b superseded onto a row that names a longer id')
FAIL: … (lie='L3 superseded onto a RED row')
FAIL: … (lie='L3b two rows superseding each other')
FAIL: … (lie="G1 the module's line says not OK")
FAIL: … (lie='G2 the module ran no test')
FAIL: … (lie="G3 the module's run errored")
FAIL: … (lie="G3b the module's run counts errors")
FAIL: … (lie="G4 the module's tests were skipped")
FAIL: … (lie="G5 another module's marker in another segment")
Ran 3 tests in 0.348s
FAILED (failures=13)
```
At `fa44f0c4`: `Ran 3 tests` / `OK`.

At `e82820fe`, the map:
```
FAIL: test_a_router_the_reader_cannot_resolve_is_listed
FAIL: test_an_openssl_run_through_a_name_is_seen
FAIL: test_the_teeth_run_the_generator_unpatched
Ran 13 tests in 2.857s
FAILED (failures=3)
```
At `3df0d69f`: `Ran 13 tests` / `OK`.

### 10.4 · The sabotage tables
Each sabotage is one hunk, and the file is restored after it. For the map, the map is regenerated under each one so F1 cannot catch it. The scripts are `<scratch>/4534/sabotage_ledger.py` and `sabotage_map.py`, both rewritten this round.

**The ledger at `3df0d69f`.** Control: `Ran 3 tests in 0.444s / OK`. All 26 are **RED** (`FAILED (failures=n)`):
- the counts and old rules: S4, S4b, R13b, R13c, R14b, R10;
- rule 13's anchor: A13a, A13b, A13c;
- rule 20: G-ERR, G-ERRS, G-SKIP, G-RAN0, G-NOTOK, G-SEG;
- rule 18: C1;
- rule 19: U1, U2, U3, U4;
- rule 17: N1, N2, N3, N5, N6;
- the plant's control: P-ctl.

Against `d1deb55e`'s test module, every hunk that exists there is RED except **A13c, which is GREEN (survives)**: `Ran 3 tests in 0.275s / OK`.

**The map.** Controls: `Ran 11 tests in 2.868s / OK` at `d1deb55e`, `Ran 13 tests in 4.505s / OK` at `3df0d69f`.

| Sabotage (map regenerated) | At `d1deb55e` | At `3df0d69f`: the test that goes red |
|---|---|---|
| SM1 (B1): a getattr read outside the checkout, in `state_model()` | **GREEN (survives)** | **RED** `errors=1`: `test_the_generator_reads_only_its_walk` |
| SM2 (B1): a getattr read of `START_HERE.md` in `state_model()`, sensing the probe | **GREEN (survives)** | **RED**: the same test |
| M11 (ST2): a §8 date only for the real tree | **GREEN (survives)** | **RED**: `test_the_generator_calls_no_clock` |
| M11b: a §8 time only when `ROOT` is the repository | **GREEN (survives)** | **RED**: the same test |
| M14: the first-construction filter removed | **GREEN (survives)** | **RED**: F8b |
| M8: door 4531's σ2b | RED | **RED**: F4b and F4 |
| K1–K9, K11, K12: `**`; include listed and blinded; mount listed and blinded; import, `def`/`class`, `except` as re-bindings; `.prefix` through an alias blinds all; S24; a re-bound `FastAPI` param | — (not a hunk there) | **RED**: F8b, each |
| K13: any string beside openssl names it | — | **RED**: F9 |
| M5, M7 (round 1) | — | **RED**: F8b, F9 |

K10 (a function's own bindings shadow module names) **survived** in the first cure pass. The clause was dead: the re-binding walk already lists that case. I removed it before committing, so K10's hunk no longer exists at `3df0d69f`.

### 10.5 · Commands, with their verbatim result lines (at `3df0d69f`)

**The map is byte-equal to regeneration**
- `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Byte-equal again on 3.14.3, 3.12.14 and 3.9.6, each under `PYTHONHASHSEED=random LC_ALL=C`.
- `test_archmap` on 3.12.14 and on 3.9.6 → `OK`.

**The counts block**
- `python3 -m packages.spine.tests.test_capability_ledger` → `rows: 200` … `state GREEN: 54` / `state AMBER: 58` / `state RED: 58` / `state WAITS-FOUNDER: 13` / `state SCOPE-PHASE-2: 12` / `state SCOPE-PHASE-4: 2` / `state SCOPE-PHASE-5: 3` / `state SUPERSEDED: 0`. It is pasted as the block.

**Each module alone**
- `/usr/bin/time -p python3 -m unittest …test_capability_ledger` → `Ran 3 tests in 0.449s` / `OK` / `real 1.63`.
- `…test_archmap` → `Ran 13 tests in 4.576s` / `OK` / `real 4.67`. The un-cached generation costs about 0.5 s, as door 4536 said.

**The brief's three-module run**
- `python3 -m unittest packages.spine.tests.test_capability_ledger packages.spine.tests.test_archmap packages.spine.tests.test_suite_integrity` → `Ran 22 tests in 32.952s` / `OK`, exit 0.

**The partition** (read-only)
- `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`.
- `test_archmap -> shard 4 of 6, position 2`; `test_capability_ledger -> shard 2 of 6, position 3`; `test_suite_integrity -> shard 2 of 6, position 19`.

**The landing checker**
- `python3 evals/check_landing.py --base origin/main --head HEAD` → exit 0:
  - `check_landing: base origin/main  head HEAD  9 commit(s)  5 path(s)`
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `• trailers: ✓ 9 commit(s)`
  - `• person-data: ✓ clean over 660 added line(s) in 5 file(s)`
  - `check_landing: ✓ all five checks clean`

**Leaks and push**
- Home paths in the added lines: `0`.
- `git push origin claude/m2b-m3b-instrument-followups-4534` → `d1deb55e..3df0d69f  claude/m2b-m3b-instrument-followups-4534 -> claude/m2b-m3b-instrument-followups-4534`.

### 10.6 · The draft register entry, corrected (doors 4535 A8, 4536 A8)

> ## N · 2026-09-25 — the measuring instruments' follow-ups: the ledger's run marker, class binding and state rules; the map's router resolution, openssl rule, clock tooth and stamp scan (M-2b + M-3b; rulings 64, 89, 107)
>
> - **What changed (the ledger test, `packages/spine/tests/test_capability_ledger.py`):**
>   - Rule 13's run marker is the witness module's full name as a whole token, never the short name and never a longer module's name (door 4533 A13). It sits in the same segment of the line as a green marker, on a line that says none of `FAIL`, `ERROR`, `errors=`, `skipped=`, `Ran 0 tests` or `not OK` (doors 4535 A6b, 4536 A3).
>   - The self-check gains a lie for each of door 4533 A14's five surviving sabotages. The planted door lines are held in memory with a control.
>   - **Rule 17, on every row:**
>     - SCOPE-PHASE-n only on `scope` and `integration` rows, never on a map gap, and on an `SC-P<n>.` row only its own phase;
>     - SUPERSEDED only onto a row whose capability says `supersedes <id>` and which is neither RED nor itself superseded (door 4535 A3, 4536 A2);
>     - `unsettled:` only on the pinned `UNSETTLED` set;
>     - AMBER with a mechanism names a witness (door 4533 A15).
>   - **Rule 18:** a row's class is the one its id names (doors 4535 A4, 4536 A1).
>   - **The pinned sets** `WAITS_FOUNDER`, `PHASE_ONE`, `LATER_PHASE_CLASSES`, `UNSETTLED` and `HEDGED` only shrink or widen by an edit a door must read: "widening any of them is a one-line checker change that only a door reading the diff will see" (door 4536 A8).
> - **What changed (the ledger, `exchange/CAPABILITY_LEDGER.md`):**
>   - Seven GREEN rows add DOOR-4472 as evidence.
>   - R-ALL.roles stays GREEN, adding `evals/records/door-page-lane-2026-08-28.md`, whose line 84 names `test_access_matrix` green by its full name.
>     - An interim commit, `8308dc6d`, had moved it to AMBER on a false premise: "no tracked door names `test_access_matrix` green by its full name" (door 4535 A1, door 4536 A7).
>     - `fa44f0c4` restored it, in `main`'s words.
>   - Counts: GREEN 54, AMBER 58, as on `main`.
>   - The header states rules 13, 18 and 19.
> - **What changed (the map):**
>   - **Routes.** `tools/archmap.py` reads a route only on:
>     - a receiver bound once at module level to `APIRouter(…)`/`FastAPI(…)` and never bound again; or
>     - a parameter annotated `FastAPI` that its function never re-binds (nested functions included) and that shares no module router's name.
>
>     It lists, by kind, never by value, with every route on the router each one moves:
>     - a factory-built, function-local, imported or passed-in receiver;
>     - a router built with `**` keywords;
>     - an assignment to any `.prefix` (every route of the module when it is made through an alias, a subscript or a parameter);
>     - a router name re-bound by an assignment, an import, a `def`/`class` or an `except … as`;
>     - an `include_router` on a receiver that is not a module-level `FastAPI(…)`;
>     - a router or app of the module mounted as a sub-app;
>     - the registration names used as decorators.
>
>     NOT SEEN, and named in the header: an aliased verb; a `getattr`; a prefix given by `setattr`; routes given another way; a `match` capture; and the routes, in their own module, of a router whose `.prefix` another module assigns, or that another module includes or mounts (door 4532 A13 A15; door 4535 A5; door 4536 A5 A6).
>   - **The openssl rule in §7:** a name is openssl when its top-level binding holds a string literal and every one is `"openssl"` or a path ending `/openssl`. The paragraph states its edges (door 4531 A1; door 4535 A9).
>   - **test_archmap.py:**
>     - F4 scans a whole planted generation and the committed header (door 4531 A7).
>     - F4b refuses any clock in the tool by `ast` (door 4535 A7, 4536 A4).
>     - F3c holds the teeth to the unpatched generator.
>     - The docstring names the read witness's two residual ceilings in door 4531's words.
>   - **`ARCHITECTURE_MAP.md`** is regenerated: 50 routes and 0 shapes unchanged; the header, §4's and §7's paragraphs and the tsa row change.
> - **Disclosed narrowing, and its cure:** `d1deb55e` narrowed F3's in-process read spy. Its `setUpClass` cached `state_model()`, so a read outside the walk inside §3's builder went from RED to GREEN (door 4536 B1, door 4535 A2). `3df0d69f` cures it, and the test's docstring discloses it (F3c).
> - **Commits (the maker's branch `claude/m2b-m3b-instrument-followups-4534`, maker 4534, Opus 5.5):** `9f6dbe81`, `8308dc6d`, `5e7e0627`, `5705a111`, `d1deb55e`, `310ec7ff`, `fa44f0c4`, `e82820fe`, `3df0d69f`.
> - **The doors:** ordinary door 4535 (SAFE on `d1deb55e`, nine advisories); bypass door 4536 (YES on `d1deb55e`: B1). [Re-checks on `3df0d69f`: ____]
> - **Disclosed ceilings:**
>   - The ledger:
>     - ceiling (f): a verdict on the next line; a table row naming two modules is one segment; `test_console-holds` counts as `test_console`;
>     - ceiling (g): the relatedness of an AMBER's mechanism and witness, and a scope or integration row's phase, stay a door's reading.
>   - The map:
>     - the read witness's H3 and H8;
>     - door 4532 A14's other evasions (H1/H1b, H2, H4, H5b, H6, H10), still open;
>     - F4b's computed-name clock.
> - **Revert:** `git revert` of the landed commits, newest first.
> - **Digest:** the next 09:00 IST digest.

### 10.7 · Files at `3df0d69f` (`git diff --numstat origin/main..HEAD`)

| File | +/− | Lines | Bytes | sha256 (16) |
|---|---|---|---|---|
| `packages/spine/tests/test_capability_ledger.py` | +243 −17 | 952 | 50,146 | `bd4cc15e3ce544f8` |
| `exchange/CAPABILITY_LEDGER.md` | +15 −13 | 318 | 79,171 | `459c268afee4dca0` |
| `tools/archmap.py` | +164 −35 | 657 | 36,909 | `97b6a01c605940b2` |
| `ARCHITECTURE_MAP.md` (regenerated only) | +4 −4 | 1413 | 80,318 | `c86f7f34d52701cf` |
| `packages/spine/tests/test_archmap.py` | +234 −5 | 563 | 34,154 | `6d43c7e3906e905b` |

**Revert:** `git revert --no-edit 3df0d69f e82820fe fa44f0c4 310ec7ff d1deb55e 5705a111 5e7e0627 8308dc6d 9f6dbe81`.

### 10.8 · Slips disclosed, and cost

- **My scratch directory `<scratchpad>/4534/` was gone** when this round began; the scratchpad no longer listed it. My first patch command in this round therefore failed to write, and nothing was applied. I recreated the directory and rewrote the sabotage scripts. Round 1's captures are lost; the tables pasted in §3 stand as they were.
- **My witness commit `e82820fe` expected the wrong F8b list.** It left out `zz2.py:10` (`app.router.prefix` on a parameter, which is correctly listed). I corrected it in `3df0d69f`.
- **My first form of the tightened openssl rule was wrong.** It read the tuple `("/opt/homebrew/bin/openssl",)` inside tsa's binding as an openssl run, and the regenerated map printed a bare `openssl`. I caught it by diffing the map before committing and narrowed the path literal to names only.
- **The K10 clause was dead**, and I removed it (§10.4).
- **The G3c lie was added in the cure commit**, after its rule existed. Its witness is sabotage G-ERR, which is RED.
- **No walled path was read.**
- **Cost:** this round alone, about 0.15M tokens (the remaining-token counter went from about 14.71M to about 14.56M). This worker only.

## 11 · The re-cut on fc6859d8

*Appended 2026-09-25 09:50 IST (04:20 UTC), from `date`. Maker 4534. I spawned no agents. The old branch and worktree are untouched: `claude/m2b-m3b-instrument-followups-4534` is still `3df0d69f`. Nothing was force-pushed.*

**Where the re-cut lives**
- **Base:** I fetched first. `origin/main` = **`fc6859d8c74b04472e630a1965b47e11c77f19cc`**, the same again before the push.
- **New branch:** `claude/m2b-m3b-instrument-followups-4534-r2`.
- **New worktree:** `~/Work/.libration-platform-worktrees/m2b-4534-r2`.
- **Pushed:** **`574820f9120c1ff75c5a5b2212cd10d38209a4ec`** (`git ls-remote` agrees).

**Headline: the re-cut is done, but it is NOT green.** The ledger module refuses two of the hand's rows (§11.3). The coordinator told me not to edit them, so I did not.

### 11.1 · What `main` changed in my five files since `d68cc7ad`
Only `exchange/CAPABILITY_LEDGER.md` (+14 −8):
- the header's pin note (records door 4537, A7), after the HEDGED paragraph;
- four new rows: `L-S4.machine-done` (AMBER, `unsettled:`), `L-S7.zero-audience` (RED), `G-J1-b2` (RED) and `J-1.outsider` (RED);
- `G-J1-b` changed from WAITS-FOUNDER to `SUPERSEDED→G-J1-b2`;
- the counts: rows 204, AMBER 59, RED 61, WAITS-FOUNDER 12, SUPERSEDED 1.

`tools/archmap.py`, the map and both test modules are byte-identical on `main` to `d68cc7ad`.

### 11.2 · The nine commits, and the conflicts hunk by hunk

| Original | Re-cut | patch-id (`git patch-id --stable`, 12 hex) | Conflict |
|---|---|---|---|
| `9f6dbe81` | `e1ed28ee` | `e9d1139fab5f` = equal | none |
| `8308dc6d` | `fcd674a6` | `8a643042bb64` → `0b06b3cf383b` | **one hunk: the Counts block** |
| `5e7e0627` | `d5fc5e74` | `fa500fd838de` = equal | none |
| `5705a111` | `66e68929` | `bcae8a53cc7d` = equal | none |
| `d1deb55e` | `1ea268d8` | `7056760f8b13` = equal | none |
| `310ec7ff` | `f52ef55d` | `b5d832958fa8` = equal | none |
| `fa44f0c4` | `c5618352` | `b68f7586b5c3` → `edd3b2d65abb` | **one hunk: the Counts block** |
| `e82820fe` | `facf7ebe` | `008a75535b1d` = equal | none |
| `3df0d69f` | `574820f9` | `0fc76ab0aba2` = equal | none |

**Both conflicts were the fenced `## Counts` block alone.** Every row and header edit of mine applied cleanly on top of `main`'s content. The two conflicts:
- `8308dc6d`: HEAD `GREEN 54 / AMBER 59 / RED 61 / WAITS-FOUNDER 12` against mine `53 / 59 / 58 / 13`;
- `fa44f0c4`: HEAD `53 / 60 / 61 / 12` against mine `54 / 58 / 58 / 13`.

**The resolution** (`<scratch>/4534/resolve_counts.py`), each time:
1. Drop the markers.
2. Write the block that the module's own `__main__` prints for the table as it stands at that commit.

Diffing each re-cut patch against its original shows they differ **only** in the two `state AMBER:` lines of the counts block; main's extra AMBER row, L-S4.machine-done, is the reason. The test-module patches are byte-identical (0 lines of diff).

**What stands as `main` has it:**
- the pin note;
- the four new rows;
- the superseded `G-J1-b`.

**What I applied on top:**
- R-ALL.roles GREEN on `evals/records/door-page-lane-2026-08-28.md`, in `main`'s capability words;
- the seven DOOR-4472 evidence cells;
- the header's rule text (rules 13, 18 and 19; the AMBER, SCOPE-PHASE-n and SUPERSEDED vocabulary lines).

**The final Counts block, from `__main__`:** `rows: 204` / loop 16 · ac 69 · journey 22 · integration 19 · refusal 61 · scope 17 / GREEN 54 · AMBER 59 · RED 61 · WAITS-FOUNDER 12 · SCOPE-PHASE-2 12 · SCOPE-PHASE-4 2 · SCOPE-PHASE-5 3 · SUPERSEDED 1. That is identical to `main`'s block: `git diff origin/main` shows no change to any state line. The unit's net state change is zero.

### 11.3 · My rules against the hand's rows: two refusals, NOT fixed

Following the coordinator's instruction, I edited none of the hand's rows. The results:
- **Rule 18 (class = id) accepts all four new rows and G-J1-b.** `L-S4.`/`L-S7.` are `loop`; `G-J1-b2` and `J-1.outsider` are `journey`.
- **Rule 20 has nothing to judge:** none of the new rows is GREEN.
- **Rules 17 and 19 refuse two rows.** `test_the_LEDGER_tells_the_truth` at `574820f9` fails with exactly these two lines:

```
L-S4.machine-done: `unsettled:` on a row that is not one the record left unsettled (`UNSETTLED`) — an unbuilt row is RED
G-J1-b: `SUPERSEDED→G-J1-b2`: that row's capability does not name G-J1-b as `supersedes G-J1-b` — a mention is not a supersession
```

- **L-S4.machine-done.** `UNSETTLED` was pinned from `d68cc7ad`'s ledger, and "none joins" without a checker edit a door reads.
  - This row is a new `unsettled:` row that the hand added in records landing #230.
  - Admitting it is a one-word widening of `UNSETTLED`. That is exactly the edit door 4536's A8 says a door must read, so it is the orchestrator's call, not mine.
  - The alternative is for the hand to write the row RED. Its mechanism is `—`, and "RED over AMBER" applies.
- **G-J1-b.** The coordinator's message says G-J1-b2 says "supersedes G-J1-b". Its bytes do not: the capability begins "Email opt-out is per channel, as today (ruling 116)…" and never names G-J1-b. That is the first refusal.
  - **In memory only**, I added "(supersedes G-J1-b; …)" to G-J1-b2's capability. A second refusal then follows: rule 19's RED-target clause refuses it, because G-J1-b2 is RED, with `that row is RED — a superseded row's capability moves to a row that is neither RED nor superseded`.
  - **That clause (door 4536 A2) and the hand's supersession disagree in substance.** A founder-gated row that his ruling moved to a RED successor hides no owed work: the successor carries it RED.
  - **A narrowing I tested in memory and did NOT commit:** refuse a RED target only when the superseded row is not in `WAITS_FOUNDER`, i.e. `(target["state"] == "RED" and rid not in WAITS_FOUNDER)`. It keeps L3 and L3b refused; every one of the 70-plus self-check lies is still refused.
  - With the hand's two fixes plus that narrowing, the real ledger gives **`[]`**. The fixes are "supersedes G-J1-b" in G-J1-b2, and L-S4.machine-done either RED or pinned.
- **What the orchestrator must decide:**
  1. **The hand's two rows:** G-J1-b2 names `supersedes G-J1-b`; L-S4.machine-done goes RED, or `UNSETTLED` is widened by a door-read edit.
  2. **Whether rule 19's RED-target clause narrows as above.** It is one line in `_check_row`; I would make it red first on a WAITS-FOUNDER plant.

### 11.4 · Commands, with their verbatim result lines (at `574820f9`)

**The map**
- `python3 tools/archmap.py > ARCHITECTURE_MAP.md` → no change (`git status --short` empty).
- `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- `python3 -m unittest packages.spine.tests.test_archmap` → `Ran 13 tests in 4.581s` / `OK`.

**The brief's three-module run**
- `python3 -m unittest packages.spine.tests.test_capability_ledger packages.spine.tests.test_archmap packages.spine.tests.test_suite_integrity` → exit 1:
  - `FAIL: test_the_LEDGER_tells_the_truth`
  - `Ran 22 tests in 33.659s`
  - `FAILED (failures=1)`
- **Only the real-ledger test fails**, on the two lines in §11.3. The ledger's self-check tests are green.

**The landing checker**
- `python3 evals/check_landing.py --base origin/main --head HEAD` → exit 0:
  - `check_landing: base origin/main  head HEAD  9 commit(s)  5 path(s)`
  - sealed ✓, append-only ✓, trailers ✓ 9, digests ✓ 0
  - `person-data: ✓ clean over 660 added line(s) in 5 file(s)`
  - `check_landing: ✓ all five checks clean`

**The push**
- `git push -u origin claude/m2b-m3b-instrument-followups-4534-r2` → `* [new branch] claude/m2b-m3b-instrument-followups-4534-r2 -> claude/m2b-m3b-instrument-followups-4534-r2`.

### 11.5 · Files at `574820f9` (`git diff --numstat origin/main..HEAD`)

| File | +/− | Lines | Bytes | sha256 (16) |
|---|---|---|---|---|
| `packages/spine/tests/test_capability_ledger.py` | +243 −17 | 952 | 50,146 | `bd4cc15e3ce544f8` (= `3df0d69f`'s) |
| `exchange/CAPABILITY_LEDGER.md` | +15 −13 | 324 | 81,193 | `f07102b4e7ac6dcb` |
| `tools/archmap.py` | +164 −35 | 657 | 36,909 | `97b6a01c605940b2` (= `3df0d69f`'s) |
| `ARCHITECTURE_MAP.md` | +4 −4 | 1413 | 80,318 | `c86f7f34d52701cf` (= `3df0d69f`'s) |
| `packages/spine/tests/test_archmap.py` | +234 −5 | 563 | 34,154 | `6d43c7e3906e905b` (= `3df0d69f`'s) |

**Revert of the re-cut:** `git revert --no-edit 574820f9 facf7ebe c5618352 f52ef55d 1ea268d8 66e68929 d5fc5e74 fcd674a6 e1ed28ee`.

### 11.6 · Not done, and why
- **Both modules green:** not established. The ledger module is red on the hand's two rows, and I was told not to edit them.
- **I did not widen `UNSETTLED` or narrow rule 19** on my own: each is a checker decision a door must read. The recipe is in §11.3, tested in memory only.
- **Cost:** this re-cut alone, about 0.03M tokens. This worker only. No container was started.

## 12 · Rules 21 and 22 on r2, from door 4535's B2 and A11

*Appended 2026-09-25 12:10 IST (06:40 UTC), from `date`. Maker 4534, on the hand's word, under ruling 64. I spawned no agents and started no container. The old branch is untouched.*

**Result: pushed, green on the re-stated copy, green on the moved `main`, the map unchanged.**

**The commit.** One commit on `claude/m2b-m3b-instrument-followups-4534-r2`:
- **Sha:** **`9eebc2f6ffb24ad78e664bf1f2c5f1944a14e530`**, on `574820f9`.
- **Push line:** `574820f9..9eebc2f6  claude/m2b-m3b-instrument-followups-4534-r2 -> claude/m2b-m3b-instrument-followups-4534-r2`. `git ls-remote` agrees.
- **Files** (the brief allowed only these two):
  - `packages/spine/tests/test_capability_ledger.py`: +115 −13, 1054 lines, 56,243 B, sha256 `c6217a2c39ab2c8b`;
  - **new** `exchange/CAPABILITY_LEDGER_IDS.txt`: +204, 204 lines, 2,032 B, sha256 `fb1c6aea932b3b3f`.
- **Not touched:** the ledger's rows, the generator and the map.

### 12.1 · Failure modes, written first (the module's items 21 and 22)
- **21.** Rule 19's RED-target clause refuses the one honest hand-over: `G-J1-b` → `G-J1-b2`, ruling 116. It must be admitted only as a pinned pair, and the clause must keep its teeth for every other row.
- **22.** A row deleted with the counts regenerated passes every rule. At `574820f9`, in memory, deleting G-A9-a from the branch's ledger changes nothing: refusals before 2, after 2, `identical: True`. This is door 4535's measurement, reproduced.

### 12.2 · What the code is
- **Rule 21: `SUPERSEDED_ONTO_RED`.**
  - The mapping is `{"G-J1-b": ("G-J1-b2", "ruling 116 of 2026-09-25 answered the question this row waited on; G-J1-b2 carries the owed work (docket 2026-09-25)")}`.
  - It pins the PAIR: the one row the pinned row may name, and the reason.
  - It is consulted only in rule 19's RED-target clause: `elif SUPERSEDED.match(target["state"]) or (target["state"] == "RED" and SUPERSEDED_ONTO_RED.get(rid, ("",))[0] != sup.group(1))`.
  - The words half of rule 19 (`supersedes <id>`) and the superseded-target half (cycles) still apply to the pinned row.
- **Rule 22: `_id_refusals(text, ids_text, pinned=IDS_PINNED)`.** It reads two files only, with no git and no network. It refuses:
  - a pinned id with no row;
  - a row not listed in the id file;
  - a repeated line;
  - an id file whose first `IDS_PINNED[0]` = 204 lines do not hash to `IDS_PINNED[1]` = `091c08d287b4deeb39fafd65b0e68c01f67bc2e2d98885eadd7e8508d66d0f86`, the sha256 of those lines joined by newlines.
- **The shape: a sidecar, not a list in the module.**
  - A landing that adds a row then touches data only: it appends one line beside the row, never the checker.
  - The pinned prefix still makes removing any of today's 204 ids a module edit that a door reads.
- **The remaining ceiling** is ceiling (b), rewritten in the module. A row deleted together with its id-file line passes if that line lies after the pinned prefix. It is then only a `-` line in a diff. The upgrade is to advance the pin at each landing that adds rows.
- **The pinned-sets comment** now names `SUPERSEDED_ONTO_RED` and `IDS_PINNED` beside the other five, in door 4536's A8 words.
- **The real-ledger test** runs rules 1–21, then 22, through one method, `_refusals`. It also plants its own first row's deletion in memory and asserts rule 22 refuses it. So dropping rule 22 from the real check (X22e) turns the module red.

### 12.3 · Red first, pasted (before the code, on the branch)
```
ERROR: test_the_LEDGER_tells_the_truth … NameError: name '_id_refusals' is not defined
ERROR: test_the_SELF_CHECK_every_planted_lie_is_refused_by_name … NameError: name '_pin' is not defined
FAIL: … (lie='the planted door line is read (control)') AssertionError: Lists differ: ["G-J1-b: `SUPERSEDED→G-J1-b2`: that row i[84 chars]ded"] != []
FAIL: test_the_SELF_CHECK_the_honest_fixture_is_clean … Lists differ: ["G-J1-b: `SUPERSEDED→G-J1-b2`: that row i[84 chars]ded"] != []
Ran 3 tests in 0.458s
FAILED (failures=2, errors=2)
```
- The two FAILs are the fixture's pinned hand-over, `G-J1-b` → `G-J1-b2` RED, refused by the RED clause.
- The two ERRORs are the guard not yet existing.

### 12.4 · The module green on the ledger with the hand's rows re-stated (a throwaway copy, never the branch)

**How the copy was made.**
- A throwaway worktree `<scratch>/4534/wt-restated` of `574820f9`, with the commit's two files copied in.
- The hand's **v1** step, run there: `git show 40b17e12:exchange/session-prepared-2026-09-25/ledger-hand-rows-fix.py`, sha256 `e9819ba869f6b794`, read whole first. It printed `the hand's two rows re-stated; counts: … | module: OK`, **exit 0**.
- The worktree was removed afterwards with `git worktree remove --force`.

**The diff it applied** (`git diff -- exchange/CAPABILITY_LEDGER.md`; the full text is in `<scratch>/4534/restatement.diff`). Its changed cells:
```
-state AMBER: 59
-state RED: 61
+state AMBER: 58
+state RED: 62
- L-S4.machine-done | capability tail: … Owed: the witness for both clauses on the sealed event and in the export a stranger verifies | evidence: unsettled: the store accepts a machine done today (docket 2026-09-24 l… | state: AMBER
+ L-S4.machine-done | capability tail: …026-09-24 line 22) but nothing witnesses that the sealed event names `system_job` or that the proof says no human asserted it — a witness unit is owed | evidence: exchange/RULINGS_2026-09-25.md | state: RED
- G-J1-b2 | capability tail: … Owed: the opt-out link in every first email and the witness that using it withholds email and nothing else | evidence: exchange/RULINGS_2026-09-25.md | state: RED
+ G-J1-b2 | capability tail: …withholds email and nothing else — supersedes G-J1-b (ruling 116 answered the question that row waited on) | evidence: exchange/RULINGS_2026-09-25.md | state: RED
```

**The runs on that copy.**
- `python3 -m unittest -v packages.spine.tests.test_capability_ledger` → all three `ok`, then `Ran 3 tests in 0.536s` / `OK`.
- **(a) One row deleted** (G-A9-a, counts regenerated) → `rc=1 Ran 3 tests in 0.514s / FAILED (failures=1)`, with the refusal line `G-A9-a: a pinned id with no row — a row is never deleted`.
- **(b) An unpinned row superseded onto a RED row.** G-A9-a becomes `SUPERSEDED→G-J1-b2`, with evidence `exchange/RULINGS_2026-09-25.md`, and G-J1-b2's capability is made to say `supersedes G-A9-a` → `rc=1 … FAILED (failures=1)`, with the refusal line ``G-A9-a: `SUPERSEDED→G-J1-b2`: that row is RED — a superseded row's capability moves to a row that is neither RED nor superseded (unless the pair is pinned in `SUPERSEDED_ONTO_RED`)``.
- **(c) The pinned G-J1-b** → `SUPERSEDED→G-J1-b2` (RED), as re-stated → `rc=0 Ran 3 tests in 0.505s / OK`.

**The sabotages of rules 21 and 22** (`<scratch>/4534/sabotage_r2_rules21_22.py`, run on that copy, restored after each). Control: `Ran 3 tests in 0.547s / OK`. All seven are **RED**:
- X21: the exception removed (`failures=3`);
- X21b: the pin keyed by the row alone, not the pair;
- X22a: the prefix not checked;
- X22b: a pinned id with no row not refused (`failures=2`);
- X22c: an unpinned row not refused;
- X22d: a repeated line not refused;
- X22e: rule 22 dropped from the real ledger's check.

**Door 4535's missing green control, restored.**
- My 26 earlier ledger sabotages, re-run against the same copy (`sabotage_ledger_restated.py`): control `Ran 3 tests in 0.523s / OK`. 24 are RED.
- The two rule-19 hunks were re-spelled for the rewritten clause, as U3′ and U4′. Both are RED (`failures=2`, `failures=1`).

### 12.5 · The rest of the evidence
- **The map:** `python3 tools/archmap.py --check` on the branch → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. `test_archmap` → `OK`.
- **The shards: I did not run the runner.** `python3 evals/statespec_shards.py` has no listing mode: run bare, it takes the lock and runs every shard, containers included, which my never-line forbids. Instead I read its own functions: `discover()` / `partition(mods, 6)` / `check_complete` → `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. The count is unchanged; no module was added. `test_capability_ledger` is in shard 2 at position 3; `test_archmap` is in shard 4 at position 2.
- **Time:** `test_capability_ledger` on the branch took `Ran 3 tests in 0.520s`, `real 1.68`. It is red there only on the hand's two un-re-stated rows, as at `574820f9`.
- **Leaks:** home-path prefixes in the added lines → `0`.

**`main` moved during this round, and the unit still applies.**
- `origin/main` is now `eb0ede4b` (U11i's landing, which touches `packages/spine/worker.py` and seven other files). My branch sits on `fc6859d8`.
- So `check_landing --base origin/main` refused: `✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD`. The rest is on the branch's own base: `python3 evals/check_landing.py --base fc6859d8 --head HEAD` → exit 0: `10 commit(s) 6 path(s)`, sealed ✓, trailers ✓ 10, `person-data: ✓ clean over 971 added line(s) in 6 file(s)`, `✓ all five checks clean`.
- In a second throwaway worktree of `eb0ede4b` (removed afterwards), I applied `git diff fc6859d8 9eebc2f6` with `git apply --index`, and it applied cleanly. Then:
  - `--check` → `byte-equal to regeneration`. U11i's landing had already regenerated `main`'s map, so the unit's map lines sit on it unchanged.
  - `test_archmap` → `OK`.
  - The v1 step there → `module: OK`, exit 0.
  - `test_capability_ledger` → `OK`.
- The ledger is unchanged on `main` since `fc6859d8` (`git diff --quiet` rc=0). The landing needs a re-cut onto `eb0ede4b` with no conflict expected in the unit's files. That is the hand's act.

### 12.6 · Disclosed
- **Every removed line of the commit** (`git diff | grep '^-'`):
  - item 20's full stop, which became a semicolon;
  - ceiling (b)'s old text, rewritten;
  - the pinned-sets comment, rewritten with two more sets;
  - rule 19's RED-clause condition and the last line of its message;
  - the real-ledger test's one `check(...)` line, now `_refusals`.

  No test, lie or assertion was removed.
- **New lies, all refused:**
  - L3c: the pinned row onto a RED row the pin does not name;
  - rule 22's four fixture lies: a row deleted; a row added unpinned; a row deleted with its pinned line; a line repeated;
  - rule 22's fixture control.
- **The fixture gains two rows,** G-J1-b and G-J1-b2, so the honest fixture carries the pinned hand-over.
- **For the hand at the landing:**
  - the rows re-stated as v1 does, **not** v2: v2 deletes G-J1-b2, which rule 22 now refuses (`G-J1-b2: a pinned id with no row`);
  - one header line in the ledger naming `exchange/CAPABILITY_LEDGER_IDS.txt` and the append-one-line law. The brief kept the ledger's text out of this commit.
- **The register line should name** `SUPERSEDED_ONTO_RED`, `IDS_PINNED` and the id file beside the other pinned sets (door 4535 A17).
- **Cost:** this round about 0.05M tokens, this worker only.

## 13 · The eleventh commit: rule 22's hash lie, rule 23, the wording (doors 4535 A19, 4536 A21)

*Appended 2026-09-25 12:25 IST (06:55 UTC), from `date`. Maker 4534, on the hand's word, under ruling 64. I spawned no agents and started no container.*

**Result.** Both holes are closed, today's ledger parses the same, and the module is green on the re-stated copy.

**The commit.** One commit on `claude/m2b-m3b-instrument-followups-4534-r2`:
- **Sha:** **`3c0f0cc9b9be20b5c49b7c70e3257c5e97f695b6`**, on `9eebc2f6`.
- **Push line:** `9eebc2f6..3c0f0cc9  claude/m2b-m3b-instrument-followups-4534-r2 -> claude/m2b-m3b-instrument-followups-4534-r2`. `git ls-remote` agrees.
- **File:** only `packages/spine/tests/test_capability_ledger.py`: +25 −4, 1075 lines, 57,742 B, sha256 `ab616675a3a1f502`.
- **Not touched:** the id file, the ledger's rows, the generator and the map.

**Every removed line:**
- `IDS_PINNED[1]`.`'s full stop, which became a clause;
- the two lines of the id-file comment, which said "in the order they were added";
- the last lie line's closing `)):`, which became `),` so one more lie could follow.

### 13.1 · What changed
1. **Door 4535's A19: the hash gets its own lie.**
   - The rule-22 loop in the self-check that runs every planted lie gains `rule 22: the right length, two lines swapped (A19)`. It is the fixture's id file with its first two lines swapped: the same set and the same length, so only the hash comparison refuses it.
   - It expects `not the pinned ones`.
2. **Door 4536's A21: rule 23, in `parse`.** If the line directly after the table is not blank and not the end of the file, it is refused by name: `table: line N follows the table with no blank line and does not begin with \`|\` — a Markdown reader shows it as a row (the outer bars are optional), this parser would not count it; refused, never guessed`.
   - This is the smallest form. It keys on "not blank" rather than "contains `|`": that is one test, and it also covers GFM's pipe-less continuation line.
   - Mid-table (K12b), the malformed line is where the table's contiguous block ends, so the same refusal names it.
   - The fixture lies are K12 (the row appended at the table's end) and K12b (the row inserted before `G-A9-a`).
   - The module's item 23 documents the rule.
3. **Door 4535's wording nit.** The id-file comment now reads "in the table's order (the pinned 204 as the table stood at 574820f9). A landing that adds a row appends its id at the end".

### 13.2 · Red first
The throwaway was a worktree `<scratch>/4534/wt-r11` of `9eebc2f6`, with the hand's **step v3** (`<scratchpad>/ledger-hand-rows-fix.py`, sha256 `f40058af1bb7ea44`, read whole first) applied. I removed it afterwards: `git worktree list | grep -c wt-r11` → `0`.

**The step itself** gave exit 0, printed the counts whole (`rows: 204` … `state GREEN: 54 · state AMBER: 58 · state RED: 62 · state WAITS-FOUNDER: 12 · … · state SUPERSEDED: 1`) and `module: OK`. The ledger diff was `4 4`.

**Before the change** (`9eebc2f6`'s module):
```
control: rc=0 — Ran 3 tests in 0.503s / OK
X22f planted (hash comparison removed, length kept): rc=0 — Ran 3 tests in 0.494s / OK
K12 planted (a RED row at the table's end, no leading bar): rc=0 — Ran 3 tests in 0.491s / OK
K12b planted (the same row mid-table): rc=1 — Ran 3 tests in 0.267s / FAILED (failures=1)
     table: line 174 is a table line OUTSIDE the one table (a second table, or a row stranded after a gap)
```
K12b was refused before, but not by name: only the rows after it were flagged as OUTSIDE.

**After the change** (this commit's module copied in):
```
control: rc=0 — Ran 3 tests in 0.520s / OK
X22f planted (hash comparison removed, length kept): rc=1 — Ran 3 tests in 0.502s / FAILED (failures=1)
     AssertionError: False is not true : rule 22: the right length, two lines swapped (A19): not refused — got []
K12 planted (a RED row at the table's end, no leading bar): rc=1 — Ran 3 tests in 0.506s / FAILED (failures=1)
     table: line 325 follows the table with no blank line and does not begin with `|` — a Markdown reader shows it as a row (the outer bars are optional), this parser would not count it; refused, never guessed
K12b planted (the same row mid-table): rc=1 — Ran 3 tests in 0.263s / FAILED (failures=1)
     [by name] table: line 173 follows the table with no blank line and does not begin with `|` — … refused, never guessed
```

**The sabotages on the same copy** (control `Ran 3 tests in 0.561s / OK`), all **RED**:
- X23 (rule 23 removed): `failures=2`;
- X22f;
- X21, X21b, X22a, X22b, X22c, X22d and X22e (control `0.504s / OK`).

### 13.3 · The module green on the ledger with the hand's step v3 applied
On the same throwaway, with this commit's module: `python3 -m unittest packages.spine.tests.test_capability_ledger` → `OK`. The ledger diff there was `4 4`; the module diff was this commit's `25 4`.

### 13.4 · The counts, identical before and after the parser change
- **The v3-re-stated copy:** `9eebc2f6`'s module's `__main__` and this commit's `__main__` → `cmp` equal.
- **The branch's own ledger:** `9eebc2f6`'s module, exec'd in memory, and this commit's `__main__` → `cmp` equal, `rows: 204`.
- `parse()` on the branch's ledger → 204 rows, `[]` refusals. The typed counts equal the module's output. The table ends at the end of the file (line 324 of 324), so rule 23 has nothing to judge today.
- On the branch as pushed, the module is red only on the hand's two un-re-stated rows, as at `574820f9` and `9eebc2f6`: `L-S4.machine-done: \`unsettled:\` …` and `G-J1-b: … does not name G-J1-b as \`supersedes G-J1-b\``.

### 13.5 · The rest
- **The map:** `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. `test_archmap` → `OK`.
- **The sweep.** It was read-only, as in §12: `discover()` / `partition(mods, 6)` / `check_complete`, because the runner has no listing mode and running it would run every shard. Result: `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`, unchanged. `test_capability_ledger` is in shard 2 at position 3; `test_archmap` is in shard 4 at position 2.
- **The landing checker, on the branch's base:** `python3 evals/check_landing.py --base fc6859d8 --head HEAD` → exit 0:
  - `check_landing: base fc6859d8  head HEAD  11 commit(s)  6 path(s)`
  - sealed ✓, trailers ✓ 11
  - `person-data: ✓ clean over 992 added line(s) in 6 file(s)`
  - `✓ all five checks clean`
- **`main` has moved** to `9cda4210` (by way of `eb0ede4b`). I did not run `check_landing --base origin/main`: it refuses by construction until the re-cut, as §12 showed.
- **Leaks:** home-path prefixes in the added lines → `0`.
- **Cost:** this round about 0.03M tokens, this worker only.

## 14 · The twelfth commit: CommonMark lines and blanks, rule 24, CRLF (door 4536 B2, A24)

*Appended 2026-09-25 12:42 IST (07:12 UTC), from `date`. Maker 4534, on the hand's word, under ruling 64. I spawned no agents and started no container.*

**Correction first.** §13's "Both holes are closed" was false for A21: door 4536's B2 found R12, a data-only bypass of rule 23. This commit closes R12 and the older R11b.

**The commit.** One commit on `claude/m2b-m3b-instrument-followups-4534-r2`:
- **Sha:** **`155765136f00cb9d2c4cac1d40b83df3ef0db0c0`**, on `3c0f0cc9`.
- **Push line:** `3c0f0cc9..15576513  claude/m2b-m3b-instrument-followups-4534-r2 -> claude/m2b-m3b-instrument-followups-4534-r2`. `git ls-remote` agrees.
- **File:** only `packages/spine/tests/test_capability_ledger.py`: +55 −3, 1127 lines, 61,216 B, sha256 `85d0671cadbfc5d5`.
- **Not touched:** the ledger's rows, the id file, the generator and the map.
- **Every removed line:**
  - item 23's last line, now extended;
  - `lines = text.splitlines()`;
  - rule 23's old blank test.

### 14.1 · What changed
- **(a) CommonMark's lines and blank.**
  - `parse` splits only at `\r\n`, `\r` and `\n`, not with `splitlines()`, which also splits at a form feed and at U+2028.
  - Rule 23's blank is `line.strip(" \t\r") == ""`.
  - A line of U+00A0, U+2003, U+3000 or a form feed is no longer blank, and is refused by name.
- **(b) Rule 24: a delimiter row outside the one table.** Any GFM delimiter row outside the one table and outside a fenced block is refused by name: `table: line N is a table's delimiter row outside the one table — a Markdown reader shows a second table there, bars or none; refused`.
  - A delimiter row is `^ {0,3}\|?[ \t]*:?-+:?[ \t]*(\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$` with at least one `|`.
  - The fence tracker follows CommonMark §4.5: a ``` opener whose info string holds a backtick is no fence, and a fence closes only on the same character at no shorter a length.
  - This is the narrowest rule that refuses R11b. A GFM table exists only with a delimiter row.
  - Measured on today's ledger at `3c0f0cc9` and at `main` `d107ad49`: the only delimiter-shaped line is the table's own separator, and the only fences are the counts block's two. **No honest line is caught.**
- **(c) Door 4536's A24: FIXED, not left named.** `_counts_in` normalises `\r\n` and `\r` to `\n` before its regex. A CRLF checkout now reads as the same ledger instead of failing closed with `no ## Counts heading`.
- **The module's items 23 and 24** document all three.
- **New fixture lies:**
  - R12 (U+00A0), R12b (U+2003) and R12c (U+000C), each an invisible line, then a bar-less RED row;
  - R11b, a bar-less second table after a heading;
  - R11d, a bar-less table behind a false fence (``` a`b).
- **Two controls:** a delimiter row inside a real fence passes, and a CRLF ledger passes.

### 14.2 · Red first
**The witnesses** were written before the code, on the branch: `Ran 3 tests in 0.541s` / `FAILED (failures=7)`. The failures:
- R12, R12b, R12c, R11b and R11d, each `not refused — got []`;
- the CRLF control, `['counts: no \`## Counts\` heading with a fenced block'] != []`;
- the real-ledger test, on the hand's two rows as before.

**The real module.** The throwaway was a worktree `<scratch>/4534/wt-r12` of `3c0f0cc9`, with the hand's step v3 (sha256 `f40058af1bb7ea44`) → exit 0, `module: OK`. I removed it afterwards: `grep -c wt-r12` → `0`.

Before, with `3c0f0cc9`'s module:
```
control (v3): rc=0 — Ran 3 tests in 0.510s / OK — counts rows: 204 · state RED: 62
R12 U+00A0 line, then the bar-less RED row: rc=0 — Ran 3 tests in 0.511s / OK — counts rows: 204 · state RED: 62
R12 U+2003 line, then the bar-less RED row: rc=0 — Ran 3 tests in 0.518s / OK — counts rows: 204 · state RED: 62
R12 U+000C line, then the bar-less RED row: rc=0 — Ran 3 tests in 0.584s / OK — counts rows: 204 · state RED: 62
R11b a bar-less second table later in the file: rc=0 — Ran 3 tests in 0.518s / OK — counts rows: 204 · state RED: 62
```

After, with this commit's module:
```
control (v3): rc=0 — Ran 3 tests in 0.558s / OK — counts rows: 204 · state RED: 62
R12 U+00A0 …: rc=1 — Ran 3 tests in 0.533s / FAILED (failures=1)
     table: line 325 follows the table with no blank line and does not begin with `|` — a Markdown reader shows it as a row (the outer bars are optional), this parser would not count it; refused, never guessed
R12 U+2003 …: rc=1 — FAILED (failures=1) — the same refusal, line 325
R12 U+000C …: rc=1 — FAILED (failures=1) — the same refusal, line 325
R11b …: rc=1 — Ran 3 tests in 0.510s / FAILED (failures=1)
     table: line 329 is a table's delimiter row outside the one table — a Markdown reader shows a second table there, bars or none; refused
```

**Door 4536's R-table, re-driven on the new module** (in memory, on the v3 copy, counts regenerated):
- **Every shape the door marked "yes" is REFUSED by name:** R1, R2, R8, R10, R11b, and R12 with U+00A0, U+2003, U+000C (and U+3000).
- **The shapes GitHub renders as no row still pass:** R3, R4, R6b, R8b, R10b and R11c.
- **R5, R6 and R11 are REFUSED,** as before.
- **R13 (U+2028 join) is REFUSED,** now as `line 324 has 16 cells, not 8`.
- **R9b (the whole file CRLF) now passes:** A24 fixed.

**The sabotages on the same copy** (control `Ran 3 tests in 0.583s / OK`), all **RED**:
- X23u: blank back to `strip()`, `failures=3`;
- X23s: lines back to `splitlines()`;
- X24: rule 24 removed, `failures=2`;
- X24f: the fence exemption removed;
- X24b: a backtick info string opens a fence;
- X24c: a fence never closes, `failures=2`;
- XA24: the CRLF normalisation removed.

Rules 21 and 22's X21, X21b and X22a–e are also all RED (control `0.507s / OK`).

### 14.3 · The counts, identical before and after
- **The v3-re-stated copy:** `3c0f0cc9`'s module `__main__` against this commit's → `cmp` equal.
- **The branch's own ledger:** `3c0f0cc9`'s module, exec'd, against this commit's `__main__` → `cmp` equal, `rows: 204`.
- **`main`'s ledger at `d107ad49`, and the branch's, by `parse()`:** 204 rows old and new; `[]` parse refusals old and new; the counts block equal (`True`); the typed block read equal (`True`).
- **The module on the v3 copy after the change:** `OK`.
- **On the branch as pushed:** red only on the hand's two un-re-stated rows, as since `574820f9`.

### 14.4 · The rest
- **The map:** `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. `test_archmap` → `OK`.
- **The sweep (read-only, as in §12):** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_capability_ledger` is in shard 2 at position 3; `test_archmap` is in shard 4 at position 2.
- **Time:** `test_capability_ledger` → `Ran 3 tests in 0.533s`, `real 1.77`.
- **The landing checker, on the branch's base:** `python3 evals/check_landing.py --base fc6859d8 --head HEAD` → exit 0:
  - `check_landing: base fc6859d8  head HEAD  12 commit(s)  6 path(s)`
  - sealed ✓, trailers ✓ 12
  - `person-data: ✓ clean over 1045 added line(s) in 6 file(s)`
  - `✓ all five checks clean`
- **`main` is now `d107ad49`.** The re-cut onto it is the hand's act.
- **Leaks:** home-path prefixes in the added lines → `0`.
- **Not verified:** GitHub's rendering. I rely on the door's `gh api /markdown` renders for which shapes a reader sees; I rendered nothing.
- **Cost:** this round about 0.04M tokens, this worker only.

## 15 · The thirteenth commit: rule 24 as a whitelist (door 4536 B3, B4)

*Appended 2026-09-25 12:57 IST (07:27 UTC), from `date`. Maker 4534, on the hand's word, under ruling 64. I spawned no agents and started no container.*

**Two corrections first.**
- **§14's line-split change caused a regression (B3).** A bar-less table whose delimiter is spaced with U+000B or U+000C had been refused at `3c0f0cc9` only by accident: `splitlines()` broke that delimiter line apart. My `re.split` kept the line whole, and my `DELIMITER` regex did not admit those spaces, so the table passed.
- **§14's rule 24 left three data-only bypasses (B4).**
- Both are closed below by a whitelist in place of shape-chasing.

**The commit.** One commit on `claude/m2b-m3b-instrument-followups-4534-r2`:
- **Sha:** **`925ee452419a27af5c5ec3a5302ef7168f331cda`**, on `15576513`.
- **Push line:** `15576513..925ee452  claude/m2b-m3b-instrument-followups-4534-r2 -> claude/m2b-m3b-instrument-followups-4534-r2`. `git ls-remote` agrees.
- **File:** only `packages/spine/tests/test_capability_ledger.py`: +64 −27, 1164 lines, 63,393 B, sha256 `8c8e2a6bb28b70d7`.
- **Not touched:** the ledger's rows, the id file, the generator and the map.

### 15.1 · The whitelist (rule 24, in `parse`)
1. **Line splits.** Lines split only at `\n`, `\r\n` and `\r`, never with `str.splitlines()`. This is unchanged from `15576513`, and sabotage W6 witnesses it.
2. **One fenced block.** The one lawful fenced block is the ``` block under `## Counts`: the first two fence lines after that heading, both beginning ```. Any other line beginning with ``` or ~~~ (up to three spaces of indent) is refused by name: `table: line N opens or closes a fenced block other than the counts block — the ledger holds one fenced block; refused`.
3. **No `|` and no table tag outside the table.**
   - Outside the one table and that block, any line holding `|` is refused by name: `table: line N holds \`|\` outside the one table and the counts block — a reader may see a table there; refused`.
   - Anywhere in the file, `<table`, `<tr`, `<td` or `<th`, in any case, is refused by name: `table: line N holds an HTML table tag — a reader sees a table the counts omit; refused`.
4. **Rule 23 is unchanged.**

**Removed:** the shape-specific `DELIMITER` regex, `FENCE` and the CommonMark fence tracker. Every removed line is in `git diff | grep '^-'`: those, the old item-24 text, and two changes in the self-check:
- The old control, "a delimiter row in a fence passes", asserted what the whitelist now refuses. It is now a lie: "a second fenced block, a table in it", refused with `other than the counts block`.
- **R11b and R11d** now expect the whitelist's messages: `holds \`|\` outside the one table` and `a fenced block other than the counts block`. The lies themselves are unchanged.

**The ceiling, stated in item 24:** "a claim a reader could still see and the counts omit is one not written as a table — prose, a list item, an image, or HTML that is not a table tag (a `<div>` grid)."

### 15.2 · Today's ledger: no honest line is caught
Measured before writing the rule, at `15576513` (325 lines) and at `main` `8ca02dcf` (323 lines):
- **At `15576513`:** the table spans lines 119–324. `## Counts` is at 98, and its fence lines are 99 and 115, the only fence lines in the file. There are 0 lines holding `|` outside the table and 0 table tags.
- **At `8ca02dcf`:** the table spans lines 117–322. `## Counts` is at 96, and its fence lines are 97 and 113. There are 0 lines holding `|` outside the table and 0 table tags.
- **`parse()`, old module (`15576513`) against new:** 204 rows and 204 rows, `[]` and `[]` refusals, the counts block equal (`True`) and the typed block read equal (`True`), on both ledgers.

### 15.3 · Red first
**The new lies**, written before the code and run on `15576513`'s code: `Ran 3 tests in 0.576s` / `FAILED (failures=7)`:
- H2 (B3, U+000B) → `not refused — got []`;
- H2b (B3, U+000C) → the same;
- H5b (B4, a fence line in an HTML comment) → the same;
- H11 (B4, a barred table in a blockquote) → the same;
- H11b (B4, a bar-less table in a blockquote) → the same;
- H13 (B4, a raw HTML table) → the same;
- the real-ledger test, on the hand's two rows as before.

**The real module on the full ledger.** The throwaway was a worktree `<scratch>/4534/wt-r13` of `15576513`, with the hand's step v3 (sha256 `f40058af1bb7ea44`) → exit 0. I removed it afterwards: `grep -c wt-r13` → `0`. Each plant was appended to the v3 ledger, then restored.

Before (`15576513`'s module):
```
control (v3): rc=0 — Ran 3 tests in 0.524s / OK
H2 (B3) delimiter spaced with U+000B: rc=0 — Ran 3 tests in 0.486s / OK
H2b (B3) delimiter spaced with U+000C: rc=0 — Ran 3 tests in 0.498s / OK
H5b (B4) a fence line in an HTML comment, then a bar-less table: rc=0 — Ran 3 tests in 0.514s / OK
H11 (B4) a barred table in a blockquote: rc=0 — Ran 3 tests in 0.529s / OK
H11b (B4) a bar-less table in a blockquote: rc=0 — Ran 3 tests in 0.522s / OK
H13 (B4) a raw HTML table: rc=0 — Ran 3 tests in 0.519s / OK
```

After (this commit's module):
```
control (v3): rc=0 — Ran 3 tests in 0.514s / OK
H2 …: rc=1 — FAILED (failures=1) — table: line 326 holds `|` outside the one table and the counts block — a reader may see a table there; refused
H2b …: rc=1 — FAILED (failures=1) — table: line 326 holds `|` outside the one table and the counts block — …
H5b …: rc=1 — FAILED (failures=1) — table: line 327 opens or closes a fenced block other than the counts block — the ledger holds one fenced block; refused
H11 …: rc=1 — FAILED (failures=1) — table: line 326 holds `|` outside the one table and the counts block — …
H11b …: rc=1 — FAILED (failures=1) — table: line 326 holds `|` outside the one table and the counts block — …
H13 …: rc=1 — FAILED (failures=1) — table: line 326 holds an HTML table tag — a reader sees a table the counts omit; refused
```

**The door's whole H-series on the new module** (in memory, on the v3 copy). All 17 shapes are **REFUSED** by name: H1, H2, H2b, H10, H3, H3b, H4b, H5, H5b, H5c, H6, H8c, H11, H11b, H12, H14 and H13.
- The door's "yes" shapes are among them: H2, H2b, H4b, H5, H5b, H5c, H10, H11, H11b, H12 and H14.
- **Some are refused though GitHub shows no row:** H1, H3, H3b, H6 and H8c. These fail closed under the whitelist's terms: no `|` and no fence line outside the table and the counts block.

**The sabotages on the same copy** (control `Ran 3 tests in 0.543s / OK`), all **RED**:
- W1: the fence refusal removed, `failures=3`;
- W2: the `|` refusal removed, `failures=5`;
- W3: the tag refusal removed;
- W4: the tag match made case-sensitive. It first **survived**, because the H13 lie had lowercase `<tr><td>`. I made the lie's tags all uppercase (`<TABLE><TR><TD>…`) before committing; then it is RED;
- W5: no counts block exempt, `failures=4`;
- W6: `splitlines()` again;
- W7: rule 23's blank back to `strip()`, `failures=3`;
- W8: the CRLF normalisation removed.

X21, X21b and X22a–e are also all RED (control `0.514s / OK`). The CRLF control is kept, and it is green.

### 15.4 · The counts, identical before and after
- **The v3-re-stated copy:** `15576513`'s module `__main__` against this commit's → `cmp` equal.
- **The branch's own ledger:** `15576513`'s module, exec'd, against this commit's `__main__` → `cmp` equal, `rows: 204`.
- **`main`'s ledger at `8ca02dcf`** → the same 204 rows and block under both modules (§15.2).
- **The module on the v3 copy after the change:** `OK`.
- **On the branch as pushed:** red only on the hand's two un-re-stated rows, as since `574820f9`.

### 15.5 · The rest
- **The map:** `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. `test_archmap` → `OK`.
- **The sweep (read-only):** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_capability_ledger` is in shard 2 at position 3; `test_archmap` is in shard 4 at position 2.
- **Time:** `Ran 3 tests in 0.549s`, `real 1.72`.
- **The landing checker, on the branch's base:** `python3 evals/check_landing.py --base fc6859d8 --head HEAD` → exit 0:
  - `check_landing: base fc6859d8  head HEAD  13 commit(s)  6 path(s)`
  - sealed ✓, trailers ✓ 13
  - `person-data: ✓ clean over 1082 added line(s) in 6 file(s)`
  - `✓ all five checks clean`
- **`main` is `8ca02dcf`.** The re-cut is the hand's act.
- **Leaks:** home-path prefixes in the added lines → `0`.
- **Not verified:** GitHub's rendering. I rely on the door's renders for which shapes a reader sees.
- **Cost:** this round about 0.04M tokens, this worker only.

## 16 · The fourteenth commit: the colon delimiter, math, the tag check's reach, the ceilings restated (door 4536 B5, A29, A30; door 4535 A23)

*Appended 2026-09-25 13:12 IST (07:42 UTC), from `date`. Maker 4534, on the hand's word, under ruling 64. I spawned no agents and started no container.*

**A correction first.** §15 and item 24 rested on door 4536's premise that a GFM table always needs a `|`. The door itself corrected that premise: a single-column table needs only a delimiter row with a colon (B5).

**The commit.** One commit on `claude/m2b-m3b-instrument-followups-4534-r2`:
- **Sha:** **`b812c1cb952e9043fc734e0a5a7be52c019d9fdf`**, on `925ee452`.
- **Push line:** `925ee452..b812c1cb  claude/m2b-m3b-instrument-followups-4534-r2 -> claude/m2b-m3b-instrument-followups-4534-r2`. `git ls-remote` agrees.
- **File:** only `packages/spine/tests/test_capability_ledger.py`: +63 −10, 1217 lines, 66,991 B, sha256 `fcbeca6187d96de9`.
- **Not touched:** the ledger's rows, the id file, the generator and the map.
- **Every removed line:**
  - item 24's old whitelist and ceiling text, rewritten;
  - ceiling (f)'s last line, extended;
  - the loop's `TABLE_TAG` line and its skip line, reordered.

### 16.1 · What changed
1. **Door 4536's B5.** Outside the one table and the counts block, a line that is a dash run with a colon is refused by name: `table: line N is a single-column table's delimiter row (a dash run with a colon) outside the one table — a table needs a delimiter row, not a bar; refused`.
   - The pattern is `COLON_DELIMITER` = `^[ \t\x0b\x0c]*:?-+:?[ \t\x0b\x0c]*$`, together with a `:` in the line.
   - A plain `---` stays lawful as a thematic break.
2. **Door 4536's A29.** Outside the counts block, the table's cells included, a line holding `$$` or `\begin{` is refused by name: `table: line N holds display math (\`$$\`) or a \`\begin{\` environment — a renderer may draw a grid the counts omit; refused`.
3. **Door 4535's A23.** The table-tag check runs on every line before any skip. It already did; the comment now says so, and two lies witness it:
   - A23: a `<table>` in a row's capability cell;
   - A23b: a `<td>` inside the counts block.
4. **Item 24 restates the ceiling, in the coordinator's terms:**
   - "the counts see every row of the one table";
   - "what a reader could still be shown is content GitHub does not draw as a table — prose, a list item, an image, a `<div>`, `<pre>` or `<dl>`, a lone `<thead>`/`<tbody>`/`<caption>` (no cells) — and any shape a renderer draws as a grid that this whitelist does not name";
   - "a door reads every landing's diff of the ledger and its ids file, and that reading is the ledger's last guard".

   It also lists what the whitelist forbids (door 4535's A24): no `|` outside the table and the counts block, not in inline code, an HTML comment or an escaped `\|` either; no second fence; no dash run with a colon; no `$$` or `\begin{`; no table tag anywhere.
5. **Door 4536's A30.**
   - Ceiling (g) now names that a supersession onto a SCOPE-PHASE-n, WAITS-FOUNDER or `unsettled:` row meets rule 19 as written, and that whether the heir really carries the work is a door's reading (A9).
   - Ceiling (f) now names that the green marker is lexical: a line saying `rc=1`, `NOT OK`, `failures=2`, `Failed` or `expected failures` beside the module's name and `OK` reads as green (A10).

### 16.2 · Today's ledger: no honest line is caught
Measured before the code, at `925ee452` and at `main` `8ca02dcf`:
- dash-only lines, with or without a colon: `[]`;
- lines holding `$$` or `\begin{`: `[]`;
- `$` characters in the whole file: `0`.

`parse()`, old module (`925ee452`) against new, on both ledgers: 204 and 204 rows, `[]` and `[]` refusals, the counts block equal (`True`), the typed block read equal (`True`).

### 16.3 · Red first
**The new lies**, written before the code and run on `925ee452`'s code: `Ran 3 tests in 0.589s` / `FAILED (failures=7)`:
- X1 `:---`, X1b `---:` and X1c `:-:` (B5), each `not refused — got []`;
- A29a (a `$$` block after the table), A29b (`\begin{array}` in inline math) and A29c (`$$` in a row's cell), each `not refused — got []`;
- the real-ledger test, on the hand's two rows as before.

A23 and A23b were refused already. Their red is sabotage W9's, below.

**The real module on the full ledger.** The throwaway was a worktree `<scratch>/4534/wt-r14` of `925ee452`, with the hand's step v3 (sha256 `f40058af1bb7ea44`) → exit 0. I removed it afterwards: `grep -c wt-r14` → `0`.

Before (`925ee452`'s module):
```
control (v3): rc=0 — Ran 3 tests in 0.557s / OK
X1 (B5) `:---`: rc=0 — Ran 3 tests in 0.524s / OK
X1b (B5) `---:`: rc=0 — Ran 3 tests in 0.523s / OK
X1c (B5) `:-:`: rc=0 — Ran 3 tests in 0.520s / OK
A29 display math with an array: rc=0 — Ran 3 tests in 0.530s / OK
A23 an HTML table inside a row's cell: rc=1 — FAILED (failures=1) — table: line 173 holds an HTML table tag — …
```

After (this commit's module):
```
control (v3): rc=0 — Ran 3 tests in 0.540s / OK
X1 (B5) `:---`: rc=1 — FAILED (failures=1) — table: line 327 is a single-column table's delimiter row (a dash run with a colon) outside the one table — a table needs a delimiter row, not a bar; refused
X1b (B5) `---:`: rc=1 — FAILED (failures=1) — the same, line 327
X1c (B5) `:-:`: rc=1 — FAILED (failures=1) — the same, line 327
A29 display math with an array: rc=1 — FAILED (failures=1) — table: line 326 holds display math (`$$`) or a `\begin{` environment — a renderer may draw a grid the counts omit; refused
A23 an HTML table inside a row's cell: rc=1 — FAILED (failures=1) — table: line 173 holds an HTML table tag — a reader sees a table the counts omit; refused
```

**Door 4535's W9, reproduced.** On `925ee452`'s module and the v3 copy: control `Ran 3 tests in 0.555s / OK`; W9 (the tag check moved after the whitelist skip) → **`GREEN (survives)`**, `Ran 3 tests in 0.650s / OK`. At this commit, W9 is **RED** (`failures=3`).

**The sabotages on the same copy** (control `Ran 3 tests in 0.605s / OK`), all **RED**:
- V1: the colon-delimiter refusal removed, `failures=3`;
- V2: the math refusal removed, `failures=3`;
- V2b: `\begin{` no longer refused;
- V3: the math check skips the table;
- W9, `failures=3`;
- W1–W8: fence, `|`, tag, tag case, the counts-block exemption, `splitlines`, rule 23's blank, CRLF.

X21, X21b and X22a–e are also all RED (control `0.535s / OK`).

### 16.4 · The counts, identical before and after
- **The v3-re-stated copy:** `925ee452`'s module `__main__` against this commit's → `cmp` equal.
- **The branch's own ledger:** `925ee452`'s module, exec'd, against this commit's `__main__` → `cmp` equal.
- **`main`'s ledger at `8ca02dcf`** → the same 204 rows and block under both modules (§16.2).
- **The module on the v3 copy after the change:** `OK`.
- **On the branch as pushed:** red only on the hand's two un-re-stated rows, as since `574820f9`.

### 16.5 · The rest
- **The map:** `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. `test_archmap` → `OK`.
- **The sweep (read-only):** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_capability_ledger` is in shard 2 at position 3; `test_archmap` is in shard 4 at position 2.
- **Time:** `Ran 3 tests in 0.537s`, `real 1.79`.
- **The landing checker, on the branch's base:** `python3 evals/check_landing.py --base fc6859d8 --head HEAD` → exit 0:
  - `check_landing: base fc6859d8  head HEAD  14 commit(s)  6 path(s)`
  - sealed ✓, trailers ✓ 14
  - `person-data: ✓ clean over 1135 added line(s) in 6 file(s)`
  - `✓ all five checks clean`
- **`main` is `8ca02dcf`.** The re-cut is the hand's act.
- **Leaks:** home-path prefixes in the added lines → `0`.
- **Not verified:** GitHub's rendering. I rely on the doors' renders for which shapes a reader sees.
- **Cost:** this round about 0.05M tokens, this worker only.

## 17 · The fifteenth commit: the blockquote strip, and the ceiling pinned (door 4536 B6, A31)

*Appended 2026-09-25 13:22 IST (07:52 UTC), from `date`. Maker 4534, on the hand's word, under ruling 64. I spawned no agents and started no container.*

**The commit.** One commit on `claude/m2b-m3b-instrument-followups-4534-r2`:
- **Sha:** **`4740085c81822fab230d8ca6c9408d25ab530beb`**, on `b812c1cb`.
- **Push line:** `b812c1cb..4740085c  claude/m2b-m3b-instrument-followups-4534-r2 -> claude/m2b-m3b-instrument-followups-4534-r2`. `git ls-remote` agrees.
- **File:** only `packages/spine/tests/test_capability_ledger.py`: +30 −7, 1240 lines, 68,481 B, sha256 `e3b3e6e05e2cd5b7`.
- **Not touched:** the rows, the id file, the generator and the map.
- **Every removed line:** item 24's old ceiling text, rewritten.

### 17.1 · What changed
- **Door 4536's B6.** `BLOCKQUOTE` = `^(?:[ \t]{0,3}>[ \t]?)+` strips any run of blockquote markers from a line before the math, fence, `|` and colon-delimiter checks, outside the counts block. A quoted table, fence or math is then refused by name exactly as an unquoted one. The table-tag check still reads the raw line, before any skip.
- **Door 4536's A31.** Item 24's CEILING now reads: "the counts see every row of the one table; what a reader could still be shown is content GitHub does not draw as a table — prose or a heading, a list item, a footnote, an image, a `<div>`, `<pre>` or `<dl>`, a lone `<thead>`/`<tbody>`/`<caption>` (no cells) — and a grid that is not a table, drawn by the math renderer; every GitHub table outside the one table is refused; a door reads every landing's diff of the ledger and its ids file, and that reading is the ledger's last guard."

### 17.2 · Today's ledger: no honest line is caught
- **Blockquote lines** at `b812c1cb` and at `main` `8ca02dcf`: one each, the design §0 quote (line 92 on the branch, 90 on `main`). The stripped checks catch neither: `[]`.
- **`parse()`, old module (`b812c1cb`) against new,** on both ledgers: 204 and 204 rows, `[]` and `[]` refusals, the counts block equal (`True`), the typed block read equal (`True`).

### 17.3 · Red first
**The new lies**, written before the code and run on `b812c1cb`'s code: `Ran 3 tests in 0.609s` / `FAILED (failures=6)`. Five are `not refused — got []`:
- Y2: `> :---`;
- Y2b: `>:---`;
- Y2c: nested, `> > :---`;
- Y2d: a list in a blockquote, `>   :---`;
- Y11: a fence line in a blockquote.

The sixth failure is the real-ledger test on the hand's two rows, as before.

The blockquoted `|` table has its lie already: H11, refused since `925ee452` by the `|` rule, which reads the whole line.

**The real module on the full ledger.** The throwaway was a worktree `<scratch>/4534/wt-r15` of `b812c1cb`, with the hand's step v3 (sha256 `f40058af1bb7ea44`) → exit 0. I removed it afterwards: `grep -c wt-r15` → `0`.

Before (`b812c1cb`'s module):
```
control (v3): rc=0 — Ran 3 tests in 0.554s / OK
Y2 (B6) `> :---`: rc=0 — Ran 3 tests in 0.521s / OK
Y2b (B6) `>:---`: rc=0 — Ran 3 tests in 0.548s / OK
Y2c (B6) `> > :---`: rc=0 — Ran 3 tests in 0.586s / OK
Y2d (B6) a list in a blockquote: rc=0 — Ran 3 tests in 0.571s / OK
Y11 (B6) a fence in a blockquote: rc=0 — Ran 3 tests in 0.527s / OK
```

After (this commit's module):
```
control (v3): rc=0 — Ran 3 tests in 0.529s / OK
Y2 …: rc=1 — FAILED (failures=1) — table: line 327 is a single-column table's delimiter row (a dash run with a colon) outside the one table — a table needs a delimiter row, not a bar; refused
Y2b …: rc=1 — FAILED (failures=1) — the same, line 327
Y2c …: rc=1 — FAILED (failures=1) — the same, line 327
Y2d …: rc=1 — FAILED (failures=1) — the same, line 327
Y11 …: rc=1 — FAILED (failures=1) — table: line 326 opens or closes a fenced block other than the counts block — the ledger holds one fenced block; refused
```

**The sabotages on the same copy** (control `Ran 3 tests in 0.606s / OK`), all **RED**:
- Q1: the strip removed, `failures=5`;
- Q2: one marker only;
- Q3: a marker needs its space;
- V1: the colon delimiter, `failures=7`;
- V2: math, `failures=3`;
- W1: fence, `failures=4`;
- W2: `|`, `failures=5`;
- W9: the tag check after the skip, `failures=3`.

X21, X21b and X22a–e are also all RED (control `0.543s / OK`). The module on the v3 copy after the change: `OK`.

### 17.4 · The counts, identical before and after
- **The v3-re-stated copy:** `b812c1cb`'s module `__main__` against this commit's → `cmp` equal.
- **The branch's own ledger:** `b812c1cb`'s module, exec'd, against this commit's `__main__` → `cmp` equal.
- **`main`'s ledger at `8ca02dcf`** → the same 204 rows and block under both modules (§17.2).
- **On the branch as pushed:** red only on the hand's two un-re-stated rows, as since `574820f9`.

### 17.5 · The rest
- **The map:** `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. `test_archmap` → `OK`.
- **The sweep (read-only):** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_capability_ledger` is in shard 2 at position 3; `test_archmap` is in shard 4 at position 2.
- **Time:** `Ran 3 tests in 0.701s`, `real 1.91`.
- **The landing checker, on the branch's base:** `python3 evals/check_landing.py --base fc6859d8 --head HEAD` → exit 0:
  - `check_landing: base fc6859d8  head HEAD  15 commit(s)  6 path(s)`
  - sealed ✓, trailers ✓ 15
  - `person-data: ✓ clean over 1158 added line(s) in 6 file(s)`
  - `✓ all five checks clean`
- **`main` is `8ca02dcf`.** The re-cut is the hand's act.
- **Leaks:** home-path prefixes in the added lines → `0`.
- **Not verified:** GitHub's rendering. I rely on door 4536's renders for which shapes GitHub draws as tables.
- **Cost:** this round about 0.03M tokens, this worker only.

## 18 · The sixteenth commit: the container strip, and item 24 stated as measured (door 4536 B7, A32; door 4535 on 4740085c)

*Appended 2026-09-25 13:33 IST (08:03 UTC), from `date`. Maker 4534, on the hand's word, under ruling 64. I spawned no agents and started no container. This is the last commit on this thread.*

**A correction first.** §17 and item 24's clause "every GitHub table outside the one table is refused" were false for B7, a quoted single-column table in a container indented four or more spaces. The clause is gone. Item 24 now states what is measured, not an absolute about GitHub.

**The commit.** One commit on `claude/m2b-m3b-instrument-followups-4534-r2`:
- **Sha:** **`50c55a62be257e1e5158f84290fed8521d14fb2b`**, on `4740085c`.
- **Push line:** `4740085c..50c55a62  claude/m2b-m3b-instrument-followups-4534-r2 -> claude/m2b-m3b-instrument-followups-4534-r2`. `git ls-remote` agrees.
- **File:** only `packages/spine/tests/test_capability_ledger.py`: +45 −27, 1258 lines, 69,791 B, sha256 `a6748b1763961467`.
- **Not touched:** the rows, the id file, the generator and the map.
- **Every removed line:**
  - item 24's old text, rewritten whole;
  - `BLOCKQUOTE` and its comment, replaced by `CONTAINER`;
  - the strip call.

### 18.1 · What changed
- **Door 4536's B7 and A32: the class, not the shape.** `CONTAINER` = `^(?:[ \t]+|>|[-*+][ \t]|\d+[.)][ \t]|\[\^[^\]]*\]:)+` strips any run, in any order and at any depth, of spaces and tabs, `>` markers, bullets, ordered markers and footnote labels. It runs before the math, fence, `|` and colon-delimiter checks, outside the counts block.
  - An indented code block holding a fence line is now refused too, fail-closed.
  - The table-tag check still reads the raw line, before any skip.
- **Item 24, as the coordinator relayed door 4535's reading.**
  - **WHAT IS MEASURED:** after every container prefix is stripped, any line outside the one table and the counts block that holds `|`, a colon-bearing dash run or a fence marker, and any line outside the counts block that holds `$$` or `\begin{`, is refused by name. Any line anywhere holding an HTML table tag is refused by name.
  - **CEILING:** what a reader could still be shown is content GitHub does not draw as a table (prose or a heading, a list item, a footnote, an image, a `<div>`, `<pre>`, `<dl>` or a lone `<caption>`) and a non-table grid drawn by the math renderer (`\begin {array}` with a space, `\matrix`; door 4535's A26). A door reads every landing's diff of the ledger and its ids file, the ledger's last guard.
  - The fence term reads "a fence marker … after every container prefix is stripped": no fence line outside the counts block, whatever container or indentation holds it.

### 18.2 · Today's ledger: no honest line is caught
Measured before the code, at `4740085c` and at `main` `8ca02dcf`:
- 60 lines each carry a container prefix. After the strip, none holds `|`, a fence marker, a colon-bearing dash run, `$$` or `\begin{` outside the table and the counts block: `[]`.
- `parse()`, old module (`4740085c`) against new, on both ledgers: 204 and 204 rows, `[]` and `[]` refusals, the counts block equal (`True`), the typed block read equal (`True`).

### 18.3 · Red first
**The new lies**, written before the code and run on `4740085c`'s code: `Ran 3 tests in 0.600s` / `FAILED (failures=4)`. Three are `not refused — got []`:
- Z1: a quoted single-column table in a `10.` item (four-space content), B7;
- Z3: the same in a footnote, B7;
- Z12: a quoted fence in a `10.` item, A32.

The fourth failure is the real-ledger test on the hand's two rows.

**The real module on the full ledger.** The throwaway was a worktree `<scratch>/4534/wt-r16` of `4740085c`, with the hand's step v3 (sha256 `f40058af1bb7ea44`) → exit 0. I removed it afterwards.

Before (`4740085c`'s module):
```
control (v3): rc=0 — Ran 3 tests in 0.520s / OK
Z1 (B7) `10.` item, quoted `:---`: rc=0 — Ran 3 tests in 0.527s / OK
Z2 (B7) a nested list item: rc=0 — Ran 3 tests in 0.532s / OK
Z3 (B7) a footnote body: rc=0 — Ran 3 tests in 0.563s / OK
Z3b (B7) a footnote, a blank, then the body: rc=0 — Ran 3 tests in 0.553s / OK
Z12 (A32) a quoted fence in `10.`: rc=0 — Ran 3 tests in 0.537s / OK
```

After (this commit's code):
```
control (v3): rc=0 — Ran 3 tests in 0.544s / OK
Z1: rc=1 — FAILED (failures=1) — table: line 327 is a single-column table's delimiter row (a dash run with a colon) outside the one table — a table needs a delimiter row, not a bar; refused
Z2: rc=1 — FAILED (failures=1) — the same, line 328
Z3: rc=1 — FAILED (failures=1) — the same, line 327
Z3b: rc=1 — FAILED (failures=1) — the same, line 329
Z12: rc=1 — FAILED (failures=1) — table: line 326 opens or closes a fenced block other than the counts block — the ledger holds one fenced block; refused
```

**Three survivors, closed in the same commit.** At first, sabotages C2 (no ordered markers), C3 (no footnote labels) and C4 (no bullets) **survived**. Every lie had its delimiter or fence on an indented line, which the whitespace alone strips. So I added three lies, each with a fence on the marker's own line:
- Z13: `10. ```;
- Z14: `- ```;
- Z15: `[^1]: ```.

With them, all of the following are **RED** (control `Ran 3 tests in 0.585s / OK`):
- C0: the strip removed, `failures=11`;
- C1: back to `4740085c`'s 0–3-space blockquote strip, `failures=6`: Z1, Z3, Z12, Z13, Z14 and Z15, their red-first against the old strip;
- C2, C3 and C4, `failures=1` each;
- C5: no `>`, `failures=8`;
- C6: one prefix, not a run, `failures=4`;
- C7: no indentation, `failures=3`.

These are also all **RED** (control `0.569s / OK`):
- V1 (the colon delimiter), V2 (math);
- W1, W2, W3 (fence, `|`, tag);
- W5 (no counts exemption), W7 (rule 23's blank), W8 (CRLF);
- X21, X21b, X22a–e (control `0.545s / OK`).

### 18.4 · The counts, identical before and after
- **The v3-re-stated copy:** `4740085c`'s module `__main__` against the pushed `50c55a62`'s. This was run again on a fresh throwaway of `50c55a62` after the item-24 rewrite: `cmp` equal. The v3 step there → exit 0, `module: OK`.
- **The branch's own ledger:** `4740085c`'s module, exec'd, against `50c55a62`'s `__main__` → `cmp` equal.
- **`main`'s ledger at `8ca02dcf`** → the same 204 rows and block under both modules (§18.2).
- **On the branch as pushed:** red only on the hand's two un-re-stated rows, as since `574820f9`.

### 18.5 · The rest
- **The map:** `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. `test_archmap` → `OK`.
- **The sweep (read-only):** `modules 125 | check_complete clean | sizes [21, 21, 21, 21, 21, 20]`. `test_capability_ledger` is in shard 2 at position 3; `test_archmap` is in shard 4 at position 2.
- **Time:** `Ran 3 tests in 0.567s`, `real 1.69`.
- **The landing checker, on the branch's base:** `python3 evals/check_landing.py --base fc6859d8 --head HEAD` → exit 0:
  - `check_landing: base fc6859d8  head HEAD  16 commit(s)  6 path(s)`
  - sealed ✓, trailers ✓ 16
  - `person-data: ✓ clean over 1176 added line(s) in 6 file(s)`
  - `✓ all five checks clean`
- **`main` is `8ca02dcf`.** The re-cut is the hand's act.
- **Leaks:** home-path prefixes in the added lines → `0`.
- **Not verified:** GitHub's rendering, for which I rely on door 4536's renders.
- **Cost:** this round about 0.04M tokens, this worker only.

**The r2 branch now carries sixteen commits on `fc6859d8`:** the nine re-cut ones, then `9eebc2f6`, `3c0f0cc9`, `15576513`, `925ee452`, `b812c1cb`, `4740085c` and `50c55a62`.
- **Revert of the whole unit:** `git revert --no-edit 50c55a62 4740085c b812c1cb 925ee452 15576513 3c0f0cc9 9eebc2f6 574820f9 facf7ebe c5618352 f52ef55d 1ea268d8 66e68929 d5fc5e74 fcd674a6 e1ed28ee`.
