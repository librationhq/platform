
## 4 · 2026-09-25 — the measuring instruments' follow-ups: the ledger's run marker, class binding and state rules; the map's router resolution, openssl rule, clock tooth and stamp scan (M-2b + M-3b; rulings 64, 89, 107)

- **What changed (the ledger test, `packages/spine/tests/test_capability_ledger.py`):**
  - Rule 13's run marker is the witness module's full name as a whole token, never the short name and never a longer module's name (door 4533 A13). It sits in the same segment of the line as a green marker, on a line that says none of `FAIL`, `ERROR`, `errors=`, `skipped=`, `Ran 0 tests` or `not OK` (doors 4535 A6b, 4536 A3).
  - The self-check gains a lie for each of door 4533 A14's five surviving sabotages. The planted door lines are held in memory with a control.
  - **Rule 17, on every row:**
    - SCOPE-PHASE-n only on `scope` and `integration` rows, never on a map gap, and on an `SC-P<n>.` row only its own phase;
    - SUPERSEDED only onto a row whose capability says `supersedes <id>` and which is neither RED nor itself superseded (door 4535 A3, 4536 A2);
    - `unsettled:` only on the pinned `UNSETTLED` set;
    - AMBER with a mechanism names a witness (door 4533 A15).
  - **Rule 18:** a row's class is the one its id names (doors 4535 A4, 4536 A1).
  - **The pinned sets** `WAITS_FOUNDER`, `PHASE_ONE`, `LATER_PHASE_CLASSES`, `UNSETTLED` and `HEDGED` only shrink or widen by an edit a door must read: "widening any of them is a one-line checker change that only a door reading the diff will see" (door 4536 A8).
- **What changed (the ledger, `exchange/CAPABILITY_LEDGER.md`):**
  - Seven GREEN rows add DOOR-4472 as evidence.
  - R-ALL.roles stays GREEN, adding `evals/records/door-page-lane-2026-08-28.md`, whose line 84 names `test_access_matrix` green by its full name.
    - An interim commit, `8308dc6d`, had moved it to AMBER on a false premise: "no tracked door names `test_access_matrix` green by its full name" (door 4535 A1, door 4536 A7).
    - `fa44f0c4` restored it, in `main`'s words.
  - Counts: GREEN 54, AMBER 58, as on `main`.
  - The header states rules 13, 18 and 19.
- **What changed (the map):**
  - **Routes.** `tools/archmap.py` reads a route only on:
    - a receiver bound once at module level to `APIRouter(…)`/`FastAPI(…)` and never bound again; or
    - a parameter annotated `FastAPI` that its function never re-binds (nested functions included) and that shares no module router's name.

    It lists, by kind, never by value, with every route on the router each one moves:
    - a factory-built, function-local, imported or passed-in receiver;
    - a router built with `**` keywords;
    - an assignment to any `.prefix` (every route of the module when it is made through an alias, a subscript or a parameter);
    - a router name re-bound by an assignment, an import, a `def`/`class` or an `except … as`;
    - an `include_router` on a receiver that is not a module-level `FastAPI(…)`;
    - a router or app of the module mounted as a sub-app;
    - the registration names used as decorators.

    NOT SEEN, and named in the header: an aliased verb; a `getattr`; a prefix given by `setattr`; routes given another way; a `match` capture; and the routes, in their own module, of a router whose `.prefix` another module assigns, or that another module includes or mounts (door 4532 A13 A15; door 4535 A5; door 4536 A5 A6).
  - **The openssl rule in §7:** a name is openssl when its top-level binding holds a string literal and every one is `"openssl"` or a path ending `/openssl`. The paragraph states its edges (door 4531 A1; door 4535 A9).
  - **test_archmap.py:**
    - F4 scans a whole planted generation and the committed header (door 4531 A7).
    - F4b refuses any clock in the tool by `ast` (door 4535 A7, 4536 A4).
    - F3c holds the teeth to the unpatched generator.
    - The docstring names the read witness's two residual ceilings in door 4531's words.
  - **`ARCHITECTURE_MAP.md`** is regenerated: 50 routes and 0 shapes unchanged; the header, §4's and §7's paragraphs and the tsa row change.
- **Disclosed narrowing, and its cure:** `d1deb55e` narrowed F3's in-process read spy. Its `setUpClass` cached `state_model()`, so a read outside the walk inside §3's builder went from RED to GREEN (door 4536 B1, door 4535 A2). `3df0d69f` cures it, and the test's docstring discloses it (F3c).
- **Commits (the maker's branch `claude/m2b-m3b-instrument-followups-4534`, maker 4534, Opus 5.5):** `9f6dbe81`, `8308dc6d`, `5e7e0627`, `5705a111`, `d1deb55e`, `310ec7ff`, `fa44f0c4`, `e82820fe`, `3df0d69f`.
- **The doors:** ordinary door 4535 (Opus 5.5): SAFE on `d1deb55e` (nine advisories) and SAFE on `3df0d69f` after the cure (A1–A9 cured; A5 with three narrow residuals named) — `evidence/doors/m2b-m3b-2026-09-25/DOOR-4535.md`. Bypass door 4536 (Opus 5.5), charged only with "enumerate every check before and after; does any weaken, skip or acquire a bypass?": **YES** on `d1deb55e` (B1: the map's read witness had lost `state_model()` from its subject — cured by `3df0d69f`, disclosed in the test's docstring) and **NO** on `3df0d69f` — `evidence/doors/m2b-m3b-2026-09-25/BYPASS-4536.md`.
- **Ceilings the doors named at `3df0d69f`, kept as ceilings (advisory):** bypass door 4536's A9 (rule 19 accepts a supersession onto a SCOPE-PHASE-n, WAITS-FOUNDER or AMBER-unsettled row), A10 (rule 20's NOT_GREEN misses spellings), A11 (rule 18 binds the class to the id, but the id itself can change), A12 (the spy watches the module object's second generation; F3c sees plain functions only), A13 (F4b is evaded by a clock it does not name), A14 (§7's openssl rule does not see a name bound to an environment override with a default), A15 (residual false §4 rows, identical at every revision); door 4535's A5 residuals. Each is a one-line widening a door must read (the checker's pinned sets shrink or widen only by an edit a door reads — both doors' A8).
- **Disclosed ceilings:**
  - The ledger:
    - ceiling (f): a verdict on the next line; a table row naming two modules is one segment; `test_console-holds` counts as `test_console`;
    - ceiling (g): the relatedness of an AMBER's mechanism and witness, and a scope or integration row's phase, stay a door's reading.
  - The map:
    - the read witness's H3 and H8;
    - door 4532 A14's other evasions (H1/H1b, H2, H4, H5b, H6, H10), still open;
    - F4b's computed-name clock.
- **Revert:** `git revert` of the landed commits, newest first.
- **Digest:** 2026-09-26 09:00 IST (the landed shas), and the 2026-09-25 digest's §0 names the unit.

