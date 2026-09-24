# THE CHECKER-CHANGE REGISTER — append-only (rulings 64 and 89 of 2026-09-24)

*Every change to a checker, gate, guard, workflow or `tools/` instrument that lands by the hand is entered here before it merges: what changed, why, the doors (one ordinary review; one door charged only with the bypass question), the revert command, the digest that told the founder. Ruling 64's condition (c). Nothing is ever deleted; a wrong entry is corrected by a later dated entry pointing back. The sealed set (the five §22 blocks and their seal, `evals/check_pins.py`, the sealed pair, the prompts) never appears here: those change by the founder's hand only (ruling 20).*

## 1 · 2026-09-24 — the person-data register's subject is the tracked tree (ruling 88, SR-2(ii); ruling 63 for the machine exception)

- **What changed:** `packages/spine/tests/test_fictional_register.py` — the subject walk reads `git ls-files -z` (the index) instead of every top-level directory on disk; the witness walk reads its own `git ls-files` under its own names; the pre-cure name-closure rule kept unchanged; the two walks run with the operator's environment untouched (the index `scripts/land.sh` binds); the test's own git on throwaway repositories runs fully scrubbed; a sixth leg proves subject, witness and `git write-tree` agree under an exported `GIT_INDEX_FILE`. Methods 12 → 13; `_CLOSES` rows 15 → 17; no tooth removed; every changed assertion diffed by the doors.
- **Why:** ruling 88 (SR-2(ii)). The disk walk red another hand's gate on this hand's worktree (2026-09-24 01:15 IST) and read `.claude/` and untracked scratch; the subject of the scan is now the tree a commit carries.
- **Commits (the maker's branch `claude/instruments-2026-09-24`):** `3d713137` (the cure; maker 4424, Claude Fable 5.1, dispatched before the standing principle), `ebfd2216` (B1, A1, A3, A5, A6 cured; maker 4438, Opus 5.5), `66b55da6` (the walks keep the operator's environment; maker 4438). Cherry-picked onto the landing branch.
- **The doors:** ordinary door 4430 (Opus 5.5): REFUSED on `3d713137` (B1: the planted fixture on an added line refused by the deterministic checker's check 5; A1 the closure weakened; A3 the test could write outside `tempfile` under exported git variables), SAFE on `ebfd2216`, SAFE on `66b55da6` — `evidence/doors/scanner-cure-2026-09-24/DOOR-4430.md`. Bypass door 4431 (Opus 5.5), charged only with "enumerate every check before and after; does any weaken, skip or acquire a bypass?": YES on `3d713137` (the closure), YES on `ebfd2216` (the walks stripped `GIT_*` and read a different index from the one `land.sh` binds), **NO on `66b55da6`** — `evidence/doors/scanner-cure-2026-09-24/BYPASS-4431.md`.
- **Disclosed narrowing:** untracked and ignored files are out of scope by the ruling's definition; the deterministic checker's check 5 (every added line of a pull request) is the second net; the required CI check on a fresh checkout is the third.
- **Revert:** `git revert` of the landed commits, newest first; restores the disk walk. A landing's shas do not exist before its rebase merge, so the maker-branch shas above are the ones this entry can name; the landed shas are recorded in the 2026-09-25 digest and in the next entry that cites them.
- **Digest:** 2026-09-25 09:00 IST.

## 2 · 2026-09-24 — the founder's enacting commit moved three instruments (recorded here for completeness; his act, not a hand landing — door 4492 A12, door 4502 A12)

- **What changed (his act 10, ruling 93, in his enacting commit `bd1f50a9` on `main`, merged 11:53:24Z from pull request 205 under ruling 98):** `.github/workflows/ai-code-gates.yml` — the six oracle shards gain the locked Node 22 / `npm ci` toolchain (`actions/setup-node@v4`, `npm ci` in `web/`) that the web-tests job already used, for the D10 copy guard's TypeScript extractor; `evals/check_pins.py` — `CANON_SECTION22_SHA256` `631793ab…` → `ae2e290f…` (the workflow block `8212386c…` → `694d3454…`; the other four blocks and the Card unchanged), and the three pin constants re-seated (`VISION_SHA256` `512407f8…`, `CONTRACT_SHA256` `58bcff0f…`, `FLOORS_SHA256` `a8212374…`); `tools/session.py` — `VISION_SHA_PREFIX` `512407f882187748`.
- **Why:** rulings 70, 92 and 93 (the §22 workflow re-seal prepared 2026-09-14 and read by two doors); rulings 66, 87 and 96 (the amended covenant, contract and floors re-pinned in the same act).
- **The doors:** door 4492 (Opus 5.5) on the first making `263fca86` and door 4502 (Opus 5.5) on the re-made `03c90be2`, each under the E17.1 charter, each answering the bypass question (rulings 64 and 89) **NO** — `evidence/doors/founder-enactment-2026-09-24/DOOR-4492.md`, `DOOR-4502.md`; the CI records door APPROVED ("RECORDS SAFE") on pull request 205.
- **Disclosed widening (door 4492 A9 / door 4502 A10):** every oracle shard now runs `npm ci` for `web/`; at these bytes no lifecycle script runs on Linux; `npm ci --ignore-scripts` and SHA-pinned actions are recommended for his next §22 act.
- **Revert:** his act — `git revert bd1f50a9` reverts sealed files (ruling 20), so the hand does not run it.
- **Digest:** 2026-09-25 09:00 IST.

*Note, same day: unit T-1 (`51ebe7dd`, door 4500 SAFE) changes a test fixture (`packages/spine/tests/test_session_tool.py`'s template repository gains `maintenance.auto false` and `gc.auto 0` before its commit) and is NOT entered as a checker change: no check's teeth move, the fixture's git configuration reaches only the throwaway template, and door 4500 drove the root cause. If the CI door reads it otherwise, it says so on its landing.*

## 3 · 2026-09-25 — the architecture map generated from the tree, and its drift guard (THE_MEASURING_SYSTEM §2.5; rulings 64, 89 and 107–109 of 2026-09-25)

- **What changed:** a new instrument, `tools/archmap.py` (stdlib only; `ast`, never an import of product modules), prints `ARCHITECTURE_MAP.md` — the as-built companion of `ARCHITECTURE.md`, never its replacement — from `packages/spine/` and `db/migrations/`, with the state model's counts and closed literals from the explorer, the routes by decorator, the organs in `beat()` order, the seams quoted from their own declarations, the proof chain by names, and the two docstrings `START_HERE.md` points at; every read goes through one resolving door (`_read`) that refuses any path outside the walk before opening, and a shape the generator cannot read is listed under a generated "Could not read" section, never dropped. A new test module `packages/spine/tests/test_archmap.py` (9 tests; ~4 s; no database) rides the `spine-statespec` shards: it regenerates in memory and refuses when the committed map differs, naming the first differing line; its other teeth: the walk (every read inside the walk; a `..`, a symlink or a read primitive outside `_read` refused — an AST tooth over the generator itself, and an audit hook in a fresh interpreter that refuses any read outside the walk by any primitive, and any subprocess or socket), no leak (no absolute path, timestamp, email or phone shape in the map), a refusal is this module's own failure and never a `SystemExit` that kills the shard child, an unread shape is listed never dropped. The map records no commit and no date. **No existing check is touched** (the diff against `main` adds three files and changes none).
- **Why:** THE_MEASURING_SYSTEM §2.5 (need 4: an architecture map that cannot go stale), adopted by the founder 2026-09-25 (rulings 100–113). **Consequence for every later landing:** a change to a public symbol or a docstring's first line under `packages/spine/`, a migration, a route, an organ call, a closed literal or a test file's name must regenerate the map in the same landing (`python3 tools/archmap.py > ARCHITECTURE_MAP.md`); the drift test's failure message says so.
- **Commits (the maker's branch `claude/m3-archmap-4529`, maker 4529, Opus 5.5):** `ca81aaf6` (generator and guard, red by design: no map), `02e5664c` (the generated map, green), `eb58d6f3` (a leak's message names the class, never the text), `1cadb439` (the cure round's witnesses, red first), `450eb1a8` (one resolving door for reads, a named refusal, nothing dropped silently), `df2dab34` (the second round's witnesses, red first: the call-form shapes, occurrence counts, an audit hook against every read primitive, subprocess and socket), `042718c9` (the second cure). Cherry-picked onto the landing branch; the landed shas are in the landing's pull request and the 2026-09-26 digest.
- **The doors:** ordinary door 4531 (Opus 5.5): SAFE on `eb58d6f3` with eight advisories, SAFE on `450eb1a8` (A2–A5 cured, A2 narrowed not closed, A1 open), SAFE on `042718c9` (two residual ceilings of the read witness disclosed: a read outside the repository; a symlink judged by `normpath`) on `450eb1a8` — `evidence/doors/m3-archmap-2026-09-25/DOOR-4531.md`. Bypass door 4532 (Opus 5.5), charged only with "enumerate every check before and after; does any weaken, skip or acquire a bypass?": **NO** on `eb58d6f3`, **YES** on `450eb1a8` (B1: call-form route registrations dropped without trace — cured by `042718c9`), **NO** on `042718c9` (its second re-check: no check weakens, skips or acquires a bypass) — `evidence/doors/m3-archmap-2026-09-25/BYPASS-4532.md`.
- **Disclosed ceilings (from the maker's report §6 and the doors):** routes are read by decorator, so the count (50) differs from the design's "49 today" and from an import-time count; migration laws are counted over code with comments and literals removed (regexes in the map's header); a seam whose first line does not say seam/adapter/stub is listed only through the worker's own quoted section; the map is generated from the working tree, so an untracked `.py` under `packages/spine/` reds the drift test until removed; the partition of the `spine-statespec` shards re-deals when a module is added (the runner's own round-robin, not this unit's); Linux byte-equality is established by CI's shard job at the landing, not on the build machine. **Owed as a follow-up under this same rule (bypass door 4532's second re-check, advisory):** A13 — the map header's "factory" example is false: a router built by a factory or given a prefix after construction prints its routes under a prefix-less path with nothing listed; A14 — eight further ways past the run-time read hook exist, each needing an edit to the generator itself (the witness's ceiling, disclosed); A15 — a decorator whose name is only in the call list is dropped by the decorator set (no real FastAPI route registers that way). Unit M-3b cures the header sentence and the prefix listing, doored afresh.
- **Revert:** `git revert` of the landed commits, newest first; removes the generator, the test and the map and touches no other file.
- **Digest:** 2026-09-25 09:00 IST (this landing) and 2026-09-26 09:00 IST (the landed shas).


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

