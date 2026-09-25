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
