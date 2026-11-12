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
  - The counts block is regenerated by the ledger's own test at the landing (204 rows at the landing's base; the figures stand in the file, never in this entry).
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

- **The landing:** the maker's nine commits re-cut on main `fc6859d8` (branch `claude/m2b-m3b-instrument-followups-4534-r2`, tip `574820f9`) after the first attempt (#231) carried one of them; the three instrument files are byte-identical to the doored tip `3df0d69f`; the hand's two ledger rows of #230 are re-stated in the landing under rules 17 and 19 (the instrument refusing the hand's rows): `L-S4.machine-done` RED; `G-J1-b` RED carrying the owed work of ruling 116, its hand-over onto `G-J1-b2` admitted by rule 21's pinned pair (door 4535 refused a deletion of `G-J1-b2` under the ledger's law :84, B2, and measured that the module could not see a deletion — cured by rule 22's ids sidecar `exchange/CAPABILITY_LEDGER_IDS.txt` with a pinned prefix hash; the tenth commit `9eebc2f6`).
- **Ceilings of rules 21 and 22, as bypass door 4536 measured them at `9eebc2f6` (NO bypass):** A20 rule 22 pins ids, not what a row promises — a rewritten row's text is what a door reads in every ledger diff; A21 a row line without its leading `|` is neither counted nor refused; A22 the pin protects today's 204 ids only — a row added after it can later leave together with its id line, so the pin is advanced at each landing that adds rows (the maker's named upgrade path); A23 the earlier residuals stand unchanged.
- **The eleventh commit `3c0f0cc9`** (only `test_capability_ledger.py`, +25 −4): rule 22's self-check gains the lie "the right length, two lines swapped (A19)" so removing the hash comparison is caught; rule 23 in `parse` refuses by name a non-blank line directly after the table that does not begin with `|` ("a Markdown reader shows it as a row (the outer bars are optional), this parser would not count it; refused, never guessed") — door 4536's K12, at the end or mid-table; the sidecar's order named as the table's. Today's ledger parses the same: the counts before and after `cmp` equal, 204 rows.
- **Correction on the eleventh commit:** bypass door 4536 answered YES on `3c0f0cc9` — rule 23 as written has a data-only bypass (R12: a line holding only U+00A0, U+2003 or U+000C directly after the table, read as blank by `strip()`, then a bar-less RED row that GitHub renders inside the table while the counts omit it; R11b: a bar-less second table after a blank line and a heading, which passes every checker including main's). "A21 closed" is therefore not claimed for `3c0f0cc9`; a twelfth commit closes both shapes and is doored again.
- **The twelfth commit `15576513`** (only `test_capability_ledger.py`, +55 −3): lines and blanks read as CommonMark does (a line of U+00A0, U+2003, U+3000 or a form feed is not blank; refused by name); rule 24 refuses any GFM delimiter row outside the one table and outside a fenced block ("a GFM table exists only with a delimiter row" — the narrowest rule that refuses R11b), with a control that a delimiter row inside a real fence passes; door 4536's A24 fixed (`_counts_in` normalises CRLF and CR). No honest line caught at `3c0f0cc9` or at main `d107ad49`; the counts unchanged; five fixture lies (R12, R12b, R12c, R11b, R11d) red first.
- **Correction on the twelfth commit:** bypass door 4536 answered YES on `15576513` — B3, a regression: a bar-less second table whose delimiter row is spaced with U+000B or U+000C was refused at `3c0f0cc9` and at main and passes now (the line split treated those as line breaks); B4, three data-only bypasses that pass everywhere (a ``` inside an HTML block or comment opening the fence tracker for good; a raw HTML `<table>`; a third). Door 4535 SAFE on the same commit (A21, A24 cured; the edge table). A thirteenth commit replaces the blacklist with a whitelist: lines split on `\n`, `\r\n`, `\r` only; exactly one fenced block lawful (the counts block), any other fence line refused; outside the one table and that fence, any line containing `|` or `<table` refused by name.
- **The thirteenth commit `925ee452`** (only `test_capability_ledger.py`, +64 −27): rule 24 becomes a whitelist — lines split on `\n`, `\r\n`, `\r` only (B3's cause gone); exactly one lawful fenced block, the counts block, any other fence line refused by name; outside the one table and that block any line holding `|` refused by name; anywhere, `<table`, `<tr`, `<td`, `<th` in any case refused by name; the delimiter regex and the fence tracker removed. The ceiling stated in the module: "a claim a reader could still see and the counts omit is one not written as a table — prose, a list item, an image, or HTML that is not a table tag". Today's ledger: 0 `|` lines outside the table, 0 table tags at `15576513` and at main `8ca02dcf`; 204 rows; the counts equal.
- **The fourteenth commit `b812c1cb`** (only `test_capability_ledger.py`, +63 −10): bypass door 4536's B5 — "a GFM table always needs a `|` in its delimiter row. That is false": outside the one table and the counts block a dash run with a colon is refused by name (a plain `---` stays lawful); its A29 — outside the counts block, cells included, `$$` or `\begin{` refused by name; door 4535's A23 — the table-tag check on every line before any skip, witnessed by two lies; item 24 restates the ceiling: the counts see every row of the one table; what a reader could still be shown is content GitHub does not draw as a table (prose, a list item, an image, a `<div>`, `<pre>`, `<dl>`) and any grid-drawing shape the whitelist does not name; a door reads every landing's diff of the ledger and its ids file, the ledger's last guard; beside it, 4536's A30 readings (a supersession onto a SCOPE-PHASE-n, WAITS-FOUNDER or `unsettled:` row meets rule 19 as written — a door's reading; the green marker is lexical). Today's ledgers unchanged, 204 rows.
- **The fifteenth commit `4740085c`** (only `test_capability_ledger.py`, +30 −7): bypass door 4536's B6 — a blockquoted single-column table — cured by a BLOCKQUOTE strip (`^(?:[ \t]{0,3}>[ \t]?)+`) before the math, fence, `|` and colon-delimiter checks outside the counts block (the table-tag check reads the raw line); its A31 — item 24's ceiling pinned: the counts see every row of the one table; what a reader could still be shown is content GitHub does not draw as a table (prose or a heading, a list item, a footnote, an image, a `<div>`, `<pre>`, `<dl>` or a `<caption>` with no cells) and a grid that is not a table, drawn by the math renderer; every GitHub table outside the one table is refused; a door reads every landing's diff of the ledger and its ids file, the ledger's last guard. Today's ledgers: one blockquote line each (the design §0 quote), not caught; 204 rows, counts equal.
- **The sixteenth commit `50c55a62`** (only `test_capability_ledger.py`, +45 −27): bypass door 4536's B7 and A32 taken as a class — `CONTAINER` strips any run of container prefixes (spaces and tabs of any count, `>`, bullet and ordered-list markers, footnote labels) before every whitelist check outside the counts block; an indented code block holding a fence line is refused too, fail-closed. Item 24 states what is measured (after the strip: `|`, a colon-bearing dash run or a fence marker outside the one table and the counts block; `$$` or `\begin{` outside the counts block; an HTML table tag anywhere — each refused by name) and what a reader could still be shown (content GitHub does not draw as a table; a non-table grid from the math renderer), without the absolute clause door 4535 read as contradicted. Today's ledgers: 60 prefixed lines, none caught; 204 rows; counts equal.
- **Bypass door 4536 on the final bytes `50c55a62`: NO** — "No shape I could build draws a GitHub table outside the one table while the module at 50c55a62 passes"; B1–B7 "each cured on the bytes that land"; A34: item 24's ceiling "is now stated as what is measured, with no absolute about GitHub. That wording matches the evidence of nine checks"; its residual ceilings, a door's reading: content GitHub draws no table from; the module's own ceilings (a), (b), (f), (g); the map's teeth needing a generator edit (A12–A15/S6); renderers other than GitHub's. Its nine checks cost 675,572 tokens in all (the register).
- **Door 4535 on the final bytes `50c55a62`: SAFE** — "Is item 24 now honest? Yes: it now says exactly what the code refuses, and its ceiling claims nothing beyond that"; "No honest ledger is refused, and the counts are unchanged" at ten tips; the strip "passes every honest prefix I tried, 60 of them in today's ledgers included". Its ten checks cost 640,615 tokens in all (the register). The unit lands with sixteen commits; ruling 64's two doors on the final bytes: 4535 SAFE, 4536 NO.

## 5 · 2026-09-26 — the OpenSSL hedge lifted on door 4579's record: `HEDGED` emptied, rule 14's self-check planted, the ids pin advanced (rulings 64, 89, 99)

- **What changed:** `packages/spine/tests/test_capability_ledger.py` — `HEDGED` is empty (its mechanism, `_hedge` and rule 14, kept; a new hedge is one entry), its comment naming door 4579's record and, as a `ponytail:` ceiling, its residue; ceiling (e) carries a dated clause ("2026-09-26: `HEDGED` is empty since door 4579's record; the mechanism stays for the next hedge class"); `_OPENSSL` removed (nothing else read it); rule 14's self-check plants the lifted hedge's two shapes (one test by name, one module-wide key) in memory with `mock.patch.dict` on the one self-check method, so its two lies are still refused; `IDS_PINNED` advances from (204, `091c08d2…`) to (212, `d32f7bb4…`), the id file unchanged since `7bd83e50`. `exchange/CAPABILITY_LEDGER.md` — sixteen rows that named the hedge: five AMBER → GREEN (L-S1, L-S3, L-S4, I-5, R-S8.egress); ten keep AMBER for their own reasons (L-S8, I-11, J-1, J-2, J-3, J-4, J-5, G-J4-d, R-S8.tamper, R-S8.truncation), I-11 and L-S8 saying "AMBER because"; L-S5 stays GREEN; in fifteen rows the hedge words become "The published verifier's OpenSSL path was witnessed at OpenSSL 3.0.13-0ubuntu3.15 — the runner image readme's package; no CI process prints it — on ubuntu 24.04 by door 4579's recorded run, under amd64 emulation on an arm64 host (a native run needs the sealed workflow to print the version)" (J-3 and J-4: "Its witnesses drive the published verifier's OpenSSL path; that path was witnessed at …"), and G-J4-d says its three tests were not in that run; door 4579's report added to each row's evidence; the witnesses that run did not include named; a dated correction under the header's hedge paragraph, carrying the hand's reconciling clause under SR-7 (reversible by the founder; recorded at 05:41 IST and corrected at 05:55 IST in the day's docket); the counts regenerated (GREEN 54 → 59, AMBER 60 → 55).
- **Why:** door 4579's record (`evidence/doors/hedged-linux-run-2026-09-26/DOOR-4579.md`, landed in records part 9) — the five `HEDGED` witnesses green at OpenSSL 3.0.13 (`3.0.13-0ubuntu3.15`) on ubuntu 24.04 with Python 3.12.14 (in its words "CI's own interpreter build"; its byte-equality with CI's tool-cache copy is in its could-not-verify) at its tree `e04556f5`, each alone and together (`Ran 58 tests in 285.381s`, `OK`), and the published CLI by hand GREEN: the record the header said the hedge waited for.
- **Red first (the makers' reports, 4585 and 4602):** main's instrument on the new ledger refuses L-S1, L-S3, L-S4, I-5 and R-S8.egress by rule 14; `HEDGED` emptied without the plant leaves rule 14's two self-check lies unrefused; σ1 (rule 14 off) and σ2 (a module-wide key no longer covering its tests) each red the self-check; a moved row back to AMBER is green; a moved row's witness deleted is red.
- **Commits:** landed by this pull request's three cherry-picks, in order (their shas on main are assigned by the rebase merge, so they are not written here; each is found in main's history by its `cherry picked from commit` line), the sources being `be539caf`, `d146bf07` and `410055cf` (maker 4602, Opus 5.5; branch `claude/hedge-lift-4602-r2`, on main `ce2ecb52`) — the re-carry of `62749fcc`, `97bd7622` and `0f9182a5` (branch `claude/hedge-lift-4602`, on `df55890c`), the bytes the doors judged: the first carries `491ae2d9` (maker 4585; branch `claude/hedge-lift-4585`) with the G-J4-d conflict resolved and doors 4589's A3, A4, A6 and 4590's A1, A2, A3, A6 applied; the second, four text points; the third, the re-checks' A8, A9, A10. The instrument file at `410055cf` is byte-identical to `0f9182a5`'s, and the ledger diff against main equals the doored diff apart from the regenerated counts block (the hand's gate, from git). The register entry itself rides in the landing commit that follows the picks.
- **The doors:** door 4589 (ordinary): SAFE on `491ae2d9`; SAFE on its re-check of `97bd7622` ("A3 is cured", "A4 is cured in the rows", "A6 is cured"); on its confirmation of `0f9182a5`: "A8, A9 and A10 are cured as above" — `evidence/doors/hedge-lift-2026-09-26/DOOR-4589.md`. Bypass door 4590, charged only with "does this change let the capability ledger's test accept a lie it refused before?": on `491ae2d9`, in its own words, "No lie that the brief's list names (item 1) is accepted at the tip where main refused it. The one class main refused and the tip accepts is rule 14's, the class the brief says is gone by design"; on its re-check of `97bd7622`: "The answer is NO again, but the rule-14 class is now nine rows, not eight: G-J4-d has joined it", its table "Refused on main and accepted at the tip: X1, X2 and X3, all in rule 14's class"; on its confirmation of `0f9182a5`: "The instrument file is byte-identical to `97bd7622`'s, so the answer on the lies stands" — `evidence/doors/hedge-lift-2026-09-26/BYPASS-4590.md`.
- **Disclosed ceilings:**
  - the run was the amd64 userland under emulation on an arm64 host (door 4579's A2: "I did not measure it"), and no CI log prints CI's own OpenSSL; a native x64 run needs the sealed workflow to print `openssl version` (the founder's act) — the module's `ponytail:` line names it.
  - `HEDGED` stays hand-kept (ceiling (e)): a witness on the same path that no door ran at CI's OpenSSL is not refused by rule 14 (the journey rehearsals never were in it; the rows say which witnesses that run did not include).
  - Rule 13 does not read DOOR-4579 as a green run of any module; the five GREEN rows meet rule 13 through their earlier doors (4470, 4522, 4454, 4510).
  - (4590 A4; 4589 A9; 4590 re-check A8) Nine rows rule 14 alone guarded at `df55890c` — G-J4-d, I-1, I-3, I-6, I-11, L-S2, L-S6, L-S7, L-S8: their GREEN flip was refused by rule 14 alone; from this landing only a door's reading guards them. G-J4-d joins the first check's eight because main's `evidence/doors/worker-stop-2026-09-26/DOOR-4588.md` meets rule 13 for `test_worker_seams`.
  - (4589 A2; 4590 re-check A9) A GREEN resting only on `test_worker_seams`'s non-E\* tests, G-J4-d's three `StandingWorkerReconnects` tests among them, is no longer machine-refused; no GREEN row at the tip rests on that path alone. That those three tests do not take the OpenSSL path is read, not driven (their worker starts with `PATH`, `SPINE_DATABASE_URL` and `SPINE_TENANT_ID` only; the third calls `worker.beat` in process), and door 4579's run did not include them.
- **Disposition:** the HEDGED-pin unit (docket 2026-09-25 16:57 IST item 1; brief 4560) is withdrawn, superseded by this landing (4590 A5, 4589 A7): journey 5 was never run at CI's OpenSSL by any door, and its rows say so.
- **Revert:** `git revert` of the landed commits, newest first (restores `HEDGED`, the rows' AMBER and the hedge sentence).
- **Digest:** the next digest after the landing (the 2026-09-26 docket carries the dispatches, the verdicts and the hand's reconciling clause).
- **Cost (the 2026-09-26 register, harness figures):** maker 4585 291,657 tokens; maker 4602 255,352 cumulative over three resumes; door 4589 320,567 cumulative over two resumes; bypass door 4590 338,423 cumulative over two resumes — 1,205,999 tokens in all, summed from the register's rows at the cut.

## 6 · 2026-09-26 — the route census keeps a route whose only methods are HEAD and/or OPTIONS (door 4550's A15; rulings 64 and 89)

- **What changed:** `packages/spine/tests/test_console_route_guard.py` — `_resolved()`'s `verbs()` drops HEAD and OPTIONS only beside another method (a Starlette `Route` adds HEAD beside GET; FastAPI's four schema pages are such routes, an `APIRoute` adds none) and keeps them where they are all a route has: `sorted(methods - {"HEAD", "OPTIONS"} or methods)`. One function, read by all three consumers (the route guard, `test_journey_1_member_reports`, `test_capability_ledger`'s `Tree.routes`). A new witness, `test_a_route_made_ONLY_of_HEAD_or_OPTIONS_is_IN_the_census`, builds three ungated probe routes under the console prefix in memory (OPTIONS, HEAD, both) and requires every verb in the census as ungated; the module goes from 7 tests to 8. Journey 1's three sentences stating the old rule are corrected. No tooth removed; no assertion weakened; the census at the base (`23cf69b7`) is unchanged: 53 rows, 42 console routes, the same eight ungated.
- **Why:** door 4550's A15 (`evidence/doors/m4-j1-2026-09-25/DOOR-4550.md`, A15 and A21): an OPTIONS-only `/api/console/reports/{report_id}` (plant D17) served a card's words with no session, live-probed `-> 200 · words served: True`, while `test_console_route_guard` ran `Ran 7 tests … OK`.
- **The control that shows it can fail** (maker 4594's report; driver `plants4594.py`, D14/D15/D17 byte-identical to door 4550's): D17 → the route guard red at the totality tooth naming `OPTIONS /api/console/reports/{report_id}`, journey 1 red naming it; the same for a HEAD-only (D17h) and a HEAD+OPTIONS (D17ho, route guard) plant; the pre-cure `verbs()` line with D17 planted → the new witness red (four subTests) and the totality tooth green over D17, the finding reproduced; the subtraction removed entirely → journey 1 red naming the four `HEAD` schema-page rows (the route guard green: no console route has HEAD beside GET). Plants removed: green.
- **Disclosed ceiling:** a HEAD or OPTIONS beside another method folds into that method's row (measured: `POST`+`OPTIONS` gives `POST …` alone). The route's dependant is one, so the gated verdict is whole; journey 1's method-and-path pin does not see an OPTIONS added to an existing session-less route. The code's `ponytail:` comment names the upgrade (drop only the HEAD beside GET, keep OPTIONS always). Opaque mounts are unchanged: the route guard keeps only those that could reach the console by design; journey 1 refuses any but the build's `/assets` (D15 red there at `:471`); what a mount serves is seen by no census.
- **Commit (the maker's branch `claude/census-head-options-4594`, maker 4594, Opus 5.5):** `561332f2` on `23cf69b7`. Landed by this pull request's cherry-pick of `561332f2` (its sha on main is assigned by the rebase merge, so it is not written here; found in main's history by its `cherry picked from commit` line) and the landing commit that carries this entry.
- **The doors:** ordinary door 4605 (Opus 5.5): SAFE on `561332f2` (no blocking; A1–A6 advisory: the brief's figures, the `:246` mapping, the ledger rows moved in this landing, the landing's shape, the consumers' pre-existing divergences, a ragged comment) — `evidence/doors/census-head-options-2026-09-26/DOOR-4605.md`. Bypass door 4606 (Opus 5.5), charged only with "does the guard or any consumer of its census accept a lie it refused before?": SAFE on `561332f2` — every lie main's guard refuses, the tip's refuses; the new keeps' teeth driven; A1–A4 advisory (a pre-existing shadowed-duplicate blindness, unchanged; the root catch-all outside the guard's reach by design; the fold ceiling; the brief's figures) — `evidence/doors/census-head-options-2026-09-26/BYPASS-4606.md`.
- **Revert:** `git revert` of the landed commits, newest first — the landing commit restores the ledger rows and this entry; the cherry-pick of `561332f2` restores the subtraction on every route and removes the witness and the journey-1 wording, and touches no other file.
- **Digest:** the next digest after the landing (the 2026-09-26 docket carries the dispatch and the verdicts).
- **Cost (the 2026-09-26 register, harness figures):** maker 4594 232,633 tokens; door 4605 201,348; bypass door 4606 227,838 — 661,819 tokens in all, summed from the register's rows at the cut.

## 7 · 2026-09-26 — the route guard refuses a shadowed duplicate console route (bypass door 4606's A1; rulings 64 and 89)

- **What changed:** `packages/spine/tests/test_console_route_guard.py` — `console_routes()` returns every console row, in walk order, as `(VERB path, gated)` where it returned a dict keyed on "VERB path" (the last row with a key won). A new `shadowed_console_routes()` names every console key served more than once, each row with its gating in walk order (the first is the row Starlette serves). The totality tooth counts every row. A new witness, `test_a_SHADOWED_DUPLICATE_route_is_REFUSED`, builds an ungated route and a gated twin under the console prefix in memory and requires them named, then requires no duplicate key in the app; the module goes from 8 tests to 9. The four lookups keep their meaning (`dict(console_routes())` for the inverse trap, the HEAD/OPTIONS witness and the walk controls; the key set for the exemption-outlives test). `_resolved()` is unchanged, so journey 1 and the capability ledger, which read it directly, are unchanged. No tooth removed; no assertion weakened; no product byte moved.
- **Why:** bypass door 4606's A1 (`evidence/doors/census-head-options-2026-09-26/BYPASS-4606.md`, A1): an ungated `GET /api/console/dup-words` followed by a gated twin was served live to a caller with no session (`-> 200 · words in body: True`) while the route guard ran green, reading the twin that never runs. The hand's call: the guard refuses a duplicate key itself.
- **The control that shows it can fail** (maker 4618's report; driver `drive.py`, plants `plants.py`, sabotages `sab.py`): on the base `53eee491`, main's guard is green over Y1 (door 4606's plant re-made), over Y2 (two gated twins) and over Y3 (an ungated second handler above the console include at the declared-open `GET /api/console/send-posture`, live-served in place of the real read: `-> 200 · body: '{}'`); on the tip the new witness is red naming each (`… — served: UNGATED; shadowed behind it, never served: gated` for Y1), and the tooth is red on Y1 and Y3. Journey 1 refuses Y1 and is green on Y2 and Y3. The tooth still refuses L2 and door 4550's D17. The witness's own control is red when the detector names nothing (sD1) and when the census collapses to one row per key (sD2); under sD2 with Y1 planted the tooth is green again — the finding reproduced — and only the control is red. Plants and sabotages removed: green.
- **Disclosed ceilings:** walk order stands for serving order; a low-priority `frontend()` route (none in the app) is served after every other route, so its label could be wrong while the refusal stands. Only exact key identity is named: a `{a}`/`{b}` twin or a catch-all is another key, still counted by the tooth (so neither hides an ungated row) but not named. A `dict()` lookup keeps the last row, lossless while the witness is green. The code's `ponytail:` comments name the upgrades. S2 was measured against journey 1 only.
- **Commit (the maker's branch `claude/route-guard-duplicates-4618`, maker 4618, Opus 5.5):** `1111bdc1` on `53eee491`. Landed by this pull request's cherry-pick of `1111bdc1` (its sha on main is assigned at the merge, so it is not written here) and the landing commit that carries this entry.
- **The doors:** ordinary door 4619 (Opus 5.5): SAFE ("BLOCKING: None."; the plants Y1, Y2, Y3, L2 and D17 red on the tip, Y1 green on main; journey 1 green and still refusing Y1; the ledger green on the landing's shape; A1: on one shape the totality tooth's own verdict moves from red to green while the module stays red through the new witness) — `evidence/doors/route-guard-duplicates-2026-09-26/DOOR-4619.md`. Bypass door 4620 (Opus 5.5), charged only with "does the guard or any consumer of its census accept a lie it refused before?": NO ("BLOCKING … None."; every refusal of the eight old tests re-driven by a one-hunk sabotage and red before and after; the four keep-last lookups read the row the old dict read; the one shape whose refusal moved is refused after by the new witness by name; the witness's own three sabotages red; the ledger green before and after; the module set and partition equal; A1: the witness is the only refusal in the module for four duplicate shapes, hence its place in R-OP.census's witness union) — `evidence/doors/route-guard-duplicates-2026-09-26/BYPASS-4620.md`.
- **Revert:** `git revert` of the landed commits, newest first — the landing commit removes this entry (and any ledger row delta it carries); the cherry-pick of `1111bdc1` restores the dict and removes `shadowed_console_routes()` and the witness, and touches no other file.
- **Digest:** the next digest after the landing (the 2026-09-26 docket carries the unit's dispatch, its doors and its cut).
- **Cost (the 2026-09-26 register, harness figures):** 4618 228,957; 4619 147,901; 4620 200,175 — 577,033 tokens in all over 3 agents, summed by script at the cut..

## 8 · 2026-09-26 — the deletion batch: four shares of the testing catalogue as one landing (rulings 99 and 110; ruling 64: one ordinary door per share, one bypass door over the whole, this entry, a revert path; doctrine §3, §6, §8.2, §8.6, §8.9)

- **What changed (`packages/spine/tests/` and one vitest file only; no product file, no sealed path):** four shares of the deletion catalogue, each cut by its maker, refused or passed by its door, cured where refused, and re-checked — by the makers' own counts 56 tests removed or folded (front 7, engine 20, notify 7, console 22) and 54 restored byte-equal to `96a6c051` after the doors (front 31, engine 9, notify 9, console 5) — landed together because the log line and the doctrine's E* count admit one landing at a time.
  - **Front (G1; investigator 4540; maker 4555, cured after door 4566 by maker 4575, probed to completion by maker 4591, cured after door 4586 by maker 4615):** in maker 4615's own words, "**7 tests removed** (not 38): 2 with E named: `test_fold_seals_the_chain` → the full loop; `test_a_CLEAN_run_does_not_land_the_card_in_triage` → the living loop. 1 folded into `test_full_loop_rehearsal::…ONE_INCIDENT…` step ②: `test_the_ROUTING_SEAL_names_the_REAL_AI_RUN_that_chose_the_LEAF`. The other five folds' assertions stay in step ② too, beside their restored tests (door 4566 B1 ×2, door 4586 B1 ×3). 4 'nothing caught' rows that stay deleted: 3 because σ reddens a named E\* test (S02–S04); 1, S08, because no one-hunk σ of its own law reddens it. The admission-path σ S02 and S03 do redden it, and both are refused by named E\*, so it is REDUNDANT with E\*. … **31 restored**, byte-equal to `96a6c051`" — among them "door 4586 B1 ×4, restored by maker 4615: three folds and one with E named, each carrying a return-value assertion that no E\* test makes". Arithmetic: 38 = 31 + 7. Two disclosures the door asked for, in its words: S18 — named E\* red 0, and `test_living_loop…ASSEMBLED_MIND…` red at `:2110` `'?' != 'alias'`, "a test in an E\* module that is not named and not among §8.9's five, with the row kept under the docket's 01:30 IST reading" (door 4586 A2); and door 4566's eight σ (B1's P1 and P2, B2's N1–N4, C1 and C2) ran E\* as "the 25 modules (`Ran 499 tests`) on `2b96f669`, without `test_terminal_organ`, so 187 of the 195" — "All eight are restores, where E\* green gives KEEP … every act stands" (door 4586 A6).
  - **Engine (G2a G2b G7 G6a G5 G3a; maker 4557, refused by door 4569, cured twice by maker 4574, re-checked SAFE by door 4582, probed after bypass door 4571's A5 by maker 4622):**
    - The share now removes **20 tests in 13 modules: 13 deleted and 7 folded**. It restores **9** byte-equal to `96a6c051`: maker 4574's 7, and rows 7 and 8 of A5.
    - The two are `test_tranche_stop_law…BY_PATH_LOAD…` and `…REFERENCES_class_set…` (with its helper `_reference_sites`).
      - Each is red alone at the base under one σ in `packages/spine/tests/corpus_harness.py`: the harness gaining an import of the tests package; `disagreements()` losing its `degraded` class.
      - Each has a 34-module reach set green under it (`Ran 865`).
      - That file is test-support tooling that `evals/tranche/run_tranche.py` loads by path, not product. The two are restored in the safe direction, and whether a tooling σ confers signal is the hand's reading. Door 4582's A10 and its reading C4(a), taken: the ground is a measurement, not a precaution — each restored test is the only red under its σ across the module, `test_corpus`, `test_damper` and `test_session_tool` (its C2); "That is signal under §8.1's G7 ruling (C4(a)), not a precaution."
    - A5's rows 5, 6, 9 and 12 were each probed and stay deleted:
      - 5 and 12 stay green alone under their σ;
      - 9 stays green under each of two σ, one per CHECK. That is door 4571's A4 two-layer reading, measured;
      - 6 goes red alone under a tree σ (the adapter directory renamed aside), and its reach set is red on two kept tests of its own module. Door 4582's A8, taken as the disposition's form: row 6 is "nothing caught (no one-hunk σ; a tree σ is refused by two kept siblings)", not redundant with its kept siblings.
    - The entry's "1 test strengthened" is maker 4574's count and is untouched here (not re-derived).
    - Rows restored unprobed: none.
    - Arithmetic: 29 = 20 + 9.
  - **Notify (G3b; maker 4554, refused by door 4565, cured by maker 4573, re-checked SAFE by door 4576, restored again after bypass door 4571 by maker 4622, the restores re-checked SAFE by door 4576 on `c02f1bad`):**
    - The share now removes **7 tests in 4 modules: 5 folded and 2 deleted naming E**. It restores **9** byte-equal to `96a6c051`:
      - maker 4573's 4 after door 4565;
      - the 4 that door 4571's B1 found refused before the batch only by the folded test and after it by nothing. These are #2 `UNCLASSIFIED` (O1), #4 `OUTSIDE_the_window_by_MINUTES` (O2), #13 `DUPLICATE_BOUNCE` (O3) and #15 `REPEATED_delivery_event` (O4);
      - A5's #1 `ROUTINE_by_day` (σ A5-N1b, the stagger leg's reason set to None). It is red alone at the base, and its 48-module reach set is green (`Ran 745`).
    - A5's #29 `WIRE_REFUSES` was probed (σ A5-N29) and stays folded: the living loop's two E\* tests go red under it.
    - The fold comments that conceded a property "not carried" now name the restored test that carries it.
    - Rows restored unprobed: none.
    - Arithmetic: 16 = 7 + 9.
  - **Console (G4a G4b G8 G3a; maker 4556, door 4570 SAFE, restored after bypass door 4571 by maker 4622):**
    - The share now removes **22 tests (21 Python in 11 modules, and 1 vitest): 10 folded, 7 deleted naming E, and 5 "nothing caught"**. It restores **5** byte-equal to `96a6c051`.
    - **The 7 deleted naming E:**
      - maker 4556's 5;
      - `test_the_queue_is_NOT_EMPTY…`, naming journey 1 under doctrine §8.9, on door 4570's `LIMIT 0` σ;
      - #45 `IN_FLIGHT`, naming journey 2, on door 4571's O10, re-driven by maker 4622 at the share tip (journey 2 red at `:583`).
    - **The 5 "nothing caught":** V044, P22, P24, P50 and P58. Each was probed by one σ of its assertion class and stays green alone under it. P22, P24, P50 and P58 read no product byte. V044's selector is met by the refusal act's hold.
    - **Door 4570's A1, copied:** "'Nothing caught' is not true of the six `ConsoleReadPathTest` deletions (#10-#15) under the doctrine's own definition", and "The register entry must not record these six as 'nothing caught' measured without this qualification."
    - **Beside it, door 4571's O5–O9.** The five queue σ break:
      - the terminal list (`merged`);
      - the representative's tiebreak;
      - the card's longest wait;
      - an empty report read as shredded;
      - the law's secondary sort.

      Before the batch, each was refused only by one of those deleted tests. At the tip, each was refused by nothing in the 14 modules that name the queue, journey 1 among them (`Ran 281 … OK`, door 4571's §3a). Those five tests are restored; each is red alone on maker 4622's bytes under its σ.
    - Rows restored unprobed: none.
    - Arithmetic: 27 = 22 + 5.
  - **In all** (my arithmetic, over the makers' counts as they stand):
    - 56 tests removed or folded: front 7 + engine 20 + notify 7 + console 22;
    - 54 restored byte-equal: 31 + 9 + 9 + 5.
    - Check: 68 − 12 = 56.
  - **In all:** 56 tests removed or folded across the four shares (7 + 20 + 7 + 22, the makers' own counts after maker 4622's restores), 54 restored byte-equal to `96a6c051` after the doors (31 + 9 + 9 + 5), the signal of every deletion measured or named before the test was touched (ruling 99).
- **Why:** ruling 99 (the testing doctrine: deletions are checker changes; signal defined before any test is touched) and ruling 110 (E* as written; a "nothing caught" row whose one-hunk σ no named E* test reddens is KEEP, one a named E* test reddens is DELETE naming it); investigator 4540's catalogue.
- **The controls that show it can fail:** each deletion's σ on a report line — the named E* test red under it (the doors re-drove them: 4582's, 4576's, 4570's, 4586's tables); each restore red first under its σ and green without.
- **Disclosed ceilings:** E* was measured at `96a6c051`'s product bytes, not at the landing's (maker 4591 §8); journey 4's rehearsal, landed after `96a6c051`, was not in the probes' tree — whether it refuses any σ is read, not measured; S18's σ reddens a test in an E* module outside the named 195 (restored by the recorded rule; a doctrine sentence on non-named tests in E* modules is owed); the front share's rows were probed against E* = 195 named + 4 journeys = 199, not 200 (doctrine §8.9: 200 at the landing; journey 4 not measured under any σ). The doctrine question door 4586 raised and did not take — whether a one-hunk σ whose only effect is a return value no production code reads confers signal — is a fork for the founder; the four tests are kept under the recorded rule until he rules. Door 4576's A5: four notify fold blocks now list only restored tests and fold nothing; they are comments, true when read to the end, and are left for a later maker (the hand edits no test file). Bypass door 4571's A10: engine rows 9 and 12 are two-layer guards no one-hunk σ reaches — "no signal" under the doctrine's letter, so they stay deleted under the rule as written; "Whether the only witness of a two-guard law may leave is still a doctrine question for the hand, not a bypass." — a fork for the founder. Its A11: engine rows 6, 7 and 8 rest on non-product σ (a tree σ; σ in test-support tooling the oracle runs); "Restoring 7 and 8 is the conservative direction under both the §1 letter and §8.1's G7 extension."; "A dated doctrine sentence on tooling and tree σ would stop the next maker taking the rule from a brief." — a fork for the founder, the sentence his; door 4582's C4(a) reads the same way ("A σ in `packages/spine/tests/corpus_harness.py` confers signal, and rows 7 and 8 are rightly restored, not merely \"in the safe direction\"."). Door 4582's A9: the engine folds' σ (rows 15–17) and the G5 fold's known answers were measured at `96a6c051`'s product bytes; at the cut tip the bypass door ran the 38 touched modules green in one process and re-drove four teeth σ, but the engine fold σ were not re-driven on main's bytes — "Whether each fold's σ still applies and still bites on main's bytes is not established."; CI runs the whole suite on the pull request.
- **Commits:** landed by this pull request's cherry-picks, in order (their shas on main are assigned by the rebase merge, so they are not written here; each is found in main's history by its `cherry picked from commit` line), the sources being `2b96f669`, `199c7e03`, `353394b0`, `d24cbdb7` (front), `beadafd0`, `2e411352`, `b7bc2e7f`, `c5d3222f` (engine), `135e65bc`, `c2ed568c`, `c02f1bad` (notify), `e163e359`, `a462969e`, `d713d39e` (console), all on `96a6c051`. The register entry itself rides in the landing commit that follows the picks.
- **The doors:** front — door 4566 REFUSED the share (B1, B2, A2, A4); door 4586 REFUSED the share as it stood after two cures (`353394b0`), on B1 — four of the eleven deletions carried "an assertion that is the only witness of a one-hunk sabotage", the returned claims count, the returned degraded flag and the walk's returned issue_class, which no E* test reads — with A1–A5 advisory; maker 4615 restored the four byte-equal (`d24cbdb7`); door 4586 on the third cure, SAFE — copied: "None. B1 is cured. The four tests are restored byte-equal, each red under its σ and green without it on the cure's bytes, and no other byte of the share moved." — with A6 (the 187-of-195 exception above) and A7 ("Main keeps moving under the batch … The combined cut's door should repeat the target check against the landing's own main"); engine — door 4569 REFUSED, door 4582 SAFE on the cured tip (its report: "SAFE"); on the restore commit `c5d3222f`: SAFE — copied: BLOCKING "**None.**"; "ALL THREE EQUAL" (rows 7 and 8 and the helper byte-equal to `96a6c051` by its own AST proof); each restored test red first under the maker's σ and green without, with `test_corpus`, `test_damper` and `test_session_tool` green beside; "None of the four is a failure the suite refused before and refuses by nothing after, by my runs (and by reading for row 5)."; 19 engine modules in one process ("All 19 OK, `TOTAL-BAD 0`") — with A8 (row 6's wording, taken above), A9 (the re-cut's runs on main's bytes, disclosed below), A10 (rows 7 and 8's ground, taken above); notify — door 4565 REFUSED, door 4576 SAFE on the cured tip and SAFE again on the restore commit `c02f1bad` — copied: "BLOCKING on `c02f1bad`: None." — with A5 (four fold blocks now list only restored tests; comments, "true once read to the end"), A6 (the share's revert line, taken in the Revert bullet) and A7 (the runs belong on the actual cut, which the bypass door's re-check covers); console — door 4570 SAFE; on the restore commit `a462969e`, door 4627 (a fresh door; door 4570 could not be resumed): SAFE — copied: "**None.** The commit adds 220 lines to one test file and removes nothing, so it can only add refusals." — the five restorations byte-equal by its own AST proof and red alone under door 4571's O5–O9 on the tip's product bytes, five of the six kept rows re-driven (#45 refused by journey 2 under O10; P22, P24, P50 and P58 with no product byte in their reach), `test_console` and journeys 1 and 2 green; with A1 (a docstring sentence on row #45 in test_verification.py now false — cured by the fourteenth pick), A2 (doctrine §8.9's console bullet one-sixth true — the dated append in the fourteenth pick), A3 (the cut names `a462969e` by sha), A4 (door 4570's A1, A9 and A10 answered, its A2–A8 stand), A5 (the maker's 30-module reach for #45 not re-run); could not verify V044 (read, not run) and "O6 is probabilistic". Bypass door 4571, charged only with "does the catalogue lose a signal the deleted tests carried?": YES on the first unpushed tip `e4b8af5e` — its B1, copied: "Nine one-hunk product sabotages that the suite refused before the batch are refused by nothing after it" (four notify folds, five console deletions), and its A5 naming fourteen "nothing caught" rows never probed at the assertion class — cured by maker 4622 (the nine restored byte-equal; the fourteen probed, three restored, eleven kept); on the second unpushed tip after the restores (`3addb883`, thirteen picks on `47c82414`): NO — copied: "**None.** B1 is cured:" "All nine of O1–O9 are refused at `3addb883`, each by its restored test, byte-equal to `96a6c051` (R2)." "Of the eleven rows kept deleted or folded, none is a sabotage refused before and by nothing after, on the maker's σ as read and on the five I re-drove across the three shares that keep rows (R3)." — with A8 (its report rides this landing), A9 (the picks are "identical in every added and removed line", one differing in patch-id by context only), A10 and A11 (the two doctrine questions below), A12 (131 modules, six shards, identical at base and tip). The fourteenth pick, made after that re-check: `d713d39e` on `a462969e` (maker 4622; `8 3 packages/spine/tests/test_verification.py`, docstring lines only — the header sentence on row #45 now says the deletion stands under door 4571's O10 with journey 2 refusing it, DELETE naming journey 2); door 4627 confirmed it — copied: "Blocking on `d713d39e` and on the bullet's text: **None.** The commit moves docstring lines only, and every claim in it is measured. The bullet edits no line, and none of its sentences contradicts the bytes or the reports." — "**Cured: this report's A1.**" With it, by the hand's step in this landing's records commit, one dated correction bullet is appended to exchange/TESTING_DOCTRINE.md §8.9 after its last line (maker 4622's text, prepared against main's bytes because the share's base doctrine ends at §8.7; door 4627: "**Cured as text: this report's A2**"; its A6 phrase tightened in the door's own words by the hand; sha256/16 336344f94bc937af): five of the six `ConsoleReadPathTest` deletions restored, one stays DELETE naming journey 1; door 4627's A7 satisfied by the append riding the same landing as `a462969e` and `d713d39e`.
- **Disposition:** the HEDGED-pin unit named in the batch's earlier plan is withdrawn (the hedge lifted in entry 5).
- **Revert:** `git revert` of the landed commits, newest first (restores every deleted test and removes every fold; no product file moves). The notify share's sources, newest first, are `c02f1bad`, `c2ed568c`, `135e65bc`; `c02f1bad` restores the `DAY` constant with the tests (door 4576 A6).
- **Digest:** the next digest after the landing (the 2026-09-25 and 2026-09-26 dockets carry the shares' dispatches, refusals, cures and verdicts).
- **Cost (the 2026-09-25 and 2026-09-26 registers, harness figures; a cumulative or resumed-agent row supersedes an agent's earlier rows, the harness's figure for a resumed agent not being additive):** 4540 68,181; 4554 561,484; 4555 507,062; 4556 577,377; 4557 586,585; 4565 480,637; 4566 478,592; 4569 594,830; 4570 523,888; 4571 676,677; 4573 256,717; 4574 460,573; 4575 388,296; 4576 351,811; 4582 571,340; 4586 456,369; 4591 242,070; 4615 203,425; 4622 448,684; 4627 253,872 — 8,688,470 tokens in all over 20 agents, summed by script at the cut.

## 9 · 2026-09-30 — the member readability allowance retired: `DOCKETED_UNDER_FLOOR` emptied once the member surface meets its floor (L1 #23; rulings 64 and 89; PR-33)

- **What changed:** `packages/spine/tests/test_readability_floor.py` — `DOCKETED_UNDER_FLOOR = {"member": 2}` becomes `DOCKETED_UNDER_FLOOR = {}`, under a dated four-line comment (+5 −1 by numstat). `SHORT_SENTENCE_PCT = 95.0`, the extractor, every assertion and every product word are unchanged by this commit.
- **Why:** the outage_surface unit (L1 #13–#15) added one member heading, which the unchanged extractor counts as one sentence; by the figures in its comment the member surface goes from 39 to 40 extracted sentences and from 94.8718% to 95% short, and "The same two long sentences remain." The allowance is then stale, and the module refuses a stale allowance: door 4650 "independently reproduced the stale-allowance failure", and bypass door 4644: "Reintroducing the obsolete allowance fails today".
- **Commits:** the root hand (Codex) made `5a89646f` on `6fffab7b` (backup ref `codex/readability-allowance-retirement`, pushed at this landing). It is carried as L1 #23 (stack `19840c1e`); its sha on `main` is assigned by the rebase merge and is found by its `cherry picked from commit 19840c1e…` line.
- **The doors:** ordinary door 4650: "SAFE within the exact one-constant source scope reviewed below." — `evidence/doors/readability_allowance-2026-09-30/DOOR-4650.md`. Bypass door 4644: "SAFE for the exact diff at 5a89646ff84b87e5ad5d6ceeb3e0c9065e4d9fe0 against 6fffab7bac34c1d6e6ca00048e830e6dafb66699", and "It neither changes the ratified thresholds nor bypasses the implemented assertion." — `evidence/doors/readability_allowance-2026-09-30/BYPASS-4644.md`. The maker's account: `evidence/makers/readability_allowance-2026-09-30/MAKER-HAND.md`.
- **Revert:** `git revert` of the landed #23 together with the landed outage_surface commits #13–#15 (the added corpus unit), newest first. #23 alone is not a green revert: door 4650, "Restoring the allowance alone against the current corpus must reproduce the demonstrated stale-allowance failure"; bypass door 4644, "Restoring the allowance alone is therefore not a green rollback".
- **Digest:** the next digest after the landing.

## 10 · 2026-09-30 — the pending preflight wording bounded in the console panel scan's explicit pending docket (L1 #29; rulings 64 and 89; PR-35)

- **What changed:** `packages/spine/tests/test_console_panel_sentences.py` — +115 −0 by numstat; the module holds 15 tests on `main` and 16 at this landing's product head (`def test_` counted in each). In ordinary door 4651's words, the change "uses the existing explicit pending-surface queue, labels the wording prepared/unlanded/not ratified, and adds an exact ordered scanner-output bound", and it does not "reduce any old assertion/count or create an unbounded exemption within the existing scanner's domain". No line of the module is removed.
- **Why:** the late_disposition_preflight unit (L1 #24–#28) adds a console panel whose words are prepared and not ratified. The maker's account records the unchanged module red before the edit, 15 tests with 2 failures naming the new undocketed surface and its first unratified phrase (`evidence/makers/pending_preflight_word_docket-2026-09-30/MAKER-HAND.md`). PR-35 is the presumed ruling the doors read.
- **Commits:** the root hand (Codex) made `43456879` on `ae19132e` (backup ref `codex/preflight-pending-word-docket-r2`, pushed at this landing). It is carried as L1 #29 (stack `7874319c`); its sha on `main` is found by its `cherry picked from commit 7874319c…` line.
- **The doors:** ordinary door 4651: "SAFE for the bounded PR-35 guard-only delta at 4345687966cc149979484ee284f62b080d3c0cf8, based on ae19132e9342c684167a677b56b9b5387204d11e." — `evidence/doors/pending_preflight_word_docket-2026-09-30/DOOR-4651.md`. Bypass door 4645: "SAFE for the bounded instrument delta at `4345687966cc149979484ee284f62b080d3c0cf8`", and "Nothing is skipped or expected-failed." — `evidence/doors/pending_preflight_word_docket-2026-09-30/BYPASS-4645.md`.
- **Revert:** not #29 alone. Door 4651: "Reverting this guard commit alone while preflight remains restores the meaningful undocketed RED. Coordinated reviewed removal of the preflight surface and matching docket may restore an earlier state." The coordinated revert reverses, after review, the landed #40 and #39 first, then #29, #28, #27, #26, #25 and #24, and regenerates the map (`python3 tools/archmap.py > ARCHITECTURE_MAP.md`) rather than reverting its hunk. Applied as reverse patches to this landing's product tree on a throwaway index, the map excluded, that order applies cleanly; without #40 and #39 first it stops at #28 on `web/src/console/ConsoleShell.tsx` (maker 4715's measurement, reproducing landing door 4716's A5). #50–#51 need not be reverted; if they are, #53 must be reverted before them (#50's reverse patch stops on `packages/spine/tests/test_store_terminal_holds.py`, which #53 amended). The revert itself has not been run.
- **Digest:** the next digest after the landing.

## 11 · 2026-09-30 — a new instrument: the fictional stopped-beat observer (L1 #30–#37; rulings 64 and 89)

- **What changed:** new files, and the regenerated map. The observer `packages/spine/operations/beat_watch.py`, its port `packages/spine/operations/alert_port.py` and `packages/spine/operations/__init__.py`; the fictional receiver `packages/spine/tests/beat_watch_receiver.py`; the contract `infra/BEAT_WATCH.md`; and the witness module `packages/spine/tests/test_beat_watch.py` (17 tests at this landing's product head), which the oracle's `spine-statespec` shards sweep by their `test*.py` glob. The only existing file #30–#37 change is `ARCHITECTURE_MAP.md` (at #34), regenerated.
- **Why:** the capability the unit's five carried reports name, G-J4-c (an independent observer of a stopped beat); each of the five says "G-J4-c remains RED". The bypass door's scope: "This source is one fictional local mechanism, not production paging or whole-platform health."
- **Commits:** maker 4650 (Codex); eight picks, `ff86d8ef` to `1296b7a7`, on backup refs `codex/stopped-beat-watch` (the refused `e956e6be`) and `codex/stopped-beat-watch-cure-4650` (`1296b7a7`), both pushed at this landing. They are carried as L1 #30–#37 (stack `bac3623b` to `23617d7d`), each found on `main` by its `cherry picked from commit` line.
- **The doors:** ordinary door 4651: "REFUSED at exact source e956e6bea110c7aca1cac93701923a1b8abb0d2f." (a P1: "C2 startup accounting spends pre-expectation time when a NULL observation interval straddles `expected_since`"; and the five source commits carried no `Landing-Basis` trailer) — `evidence/doors/fictional_stopped_beat_observer-2026-09-30/DOOR-4651.md`; its re-check: "SAFE under bounded fictional local source terms at 1296b7a713ce12330c27061ddc690c1bc7cdef22." — `…/DOOR-4651-recheck.md`. Bypass door 4645: "SAFE for the bounded fictional local source at `1296b7a713ce12330c27061ddc690c1bc7cdef22`.", and "I found no weakened, skipped or newly bypassed existing check in this source change" — `…/BYPASS-4645.md`. The maker's accounts: `evidence/makers/fictional_stopped_beat_observer-2026-09-30/MAKER-4650.md` and `MAKER-4650-cure.md`.
- **Disclosed ceilings (the bypass door's list, not re-derived here):** no deployed scheduler, supervisor or check-in deadline; no persistent-volume ownership; no production least-privilege role; no real receiver, subscriber, operator, device or human receipt; no host or region independence; no real clock or storage-loss guarantee; no large-journal capacity.
- **Revert:** `git revert` of the landed #30–#37, newest first; if the map then differs from regeneration (later landed commits also touch it), `python3 tools/archmap.py > ARCHITECTURE_MAP.md` in the same revert. The maker's revert path keeps historical observer journals and receiver receipts; a revert never deletes them.
- **Digest:** the next digest after the landing.

## 12 · 2026-09-30 — a new instrument: the bounded stranger replay, stage 1, and its reviewed source binding (L1 #45–#49; rulings 64 and 89)

*Carried from the prepared draft `exchange/session-prepared-2026-09-25/stranger-stage1-register-entry-prepared.md` (records branch `claude/checkpoint-continuation-20260923`, commit `c7aad0fc`), corrected to the landed bytes; its quoted words are its own.*

- **What changes:** `tools/stranger.py`, a six-test ordinary unittest driver (the five journeys and the capability-ledger test; `check_source()` reads six required ids); explicit capture plumbing, inactive by default, in six test files (the five journeys, +8 −1 each, the removed line in each becoming a captured response, and `test_living_loop.py`, +6); the capture and validation module `packages/spine/tests/stranger_capture.py`; a fourteen-file source contract, `tools/stranger_sources.json` (`check_source()` passes at this landing's product head, 14 files bound); the account `tools/STRANGER_STAGE1.md`; and thirty synthetic instrument tests in `packages/spine/tests/test_stranger.py` (30 `def test_` at the head). Over #45–#49 as carried: 12 paths, +1634 −6 by numstat, the regenerated map included (11 paths, +1631 −5 without it). No product file, published verifier, sealed file or ledger is touched by #45–#49.
- **Why (the draft's words):** "no existing tool retained the named outcomes, ten original served responses and fourteen original CLI invocations with their head/publicCA/mode provenance as a revalidated replay artifact. Aggregate oracle GREEN alone does not supply those named records."
- **Failure controls (the draft's words, not re-derived here):** "original3a accepted invalid chronological streams. Root ordinary phased ten-case red had one lawfulaccept/eightinvalidaccept/onerefusal; unchanged finalcc50 and binding543f probes gave onelawfulaccept/nineinvalidrefusals." and "PR45's old14file contract actually refused the R6 combination; only journey3 and LivingLoop digests changed after exact reviewed source conservation."
- **Commits:** maker 4651. Original source → R7 pick → L1 position: `3b7b6c8e` → `9a5d1042` → #45; `3a1c4021` → `8455ba3e` → #46; `0f714acf` → `1d953b1d` → #47; `cc50e961` → `2fe210b0` → #48; `543f302c` → `3003d9b1` → #49. The originals are on backup refs `codex/stranger-replay-stage1` (to `cc50e961`) and `codex/stranger-reviewed-r6-binding` (`543f302c`), pushed at this landing. The picked identities are evidence only; each landed sha is found on `main` by its `cherry picked from commit` line. The original refusal history stays.
- **The doors:** ordinary door 4645: "REFUSED for the original frozen candidate `3a1c4021734d4eb02f7c47e78657bf5be7237631`." — `evidence/doors/bounded_stranger_stage1-2026-09-30/DOOR-4645.md`; its re-check: "SAFE, limited to the reviewed Stage1 source and synthetic behavior at `cc50e961636cac641338655e141c9eab8302ec02`." — `…/DOOR-4645-recheck.md`. The root's bypass: "REFUSED, P1" on `3a1c4021`, then "bounded SAFE for the PR43 lifecycle/phase/summary correction under this distinct bypass" — `…/BYPASS-HAND.md`. On the binding, ordinary door 4650: "SAFE only for the new M5 delta's conservation on R6 and the two source hash updates", at `543f302c`, its own older writer unit excluded — `…/DOOR-4650-r6-binding.md`; the root's bypass: "bounded SAFE" at `543f302c` — `…/BYPASS-HAND-r6-binding.md`. The R7 composition door 4645, which the draft records as pending, has since signed "SAFE for the unpublished source-composition boundary at `dedb9b2348e1ca6d21e257206b641fc69df990c0`" — `evidence/doors/r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md`. The maker's accounts: `evidence/makers/bounded_stranger_stage1-2026-09-30/MAKER-4651.md` and `MAKER-4651-r6-binding.md`.
- **Ceilings (the draft's words):** "Stage1 has no fresh acquisition/private installation/build/fulloracle/212rowceremony implementation. Its `ceremony_complete=false` and `resource_cleanup=unmeasured` stay explicit" and "Local hashes bind selected files and are not signatures against replacement of the entire instrument/contract. No real-use or adversarial-readiness claim." Both bypasses are by the integrating root hand, which built none of this unit.
- **Revert (the draft's path):** "a single reviewed additive reversal of all five M5 changes, newest first, together with their matching contract and fixture plumbing; regenerate only the derived architecture map" — `git revert` of the landed #49, #48, #47, #46, #45, in that order, then `python3 tools/archmap.py > ARCHITECTURE_MAP.md` if the map differs. Reverting only the two hashes (#49) leaves the contract refusing, deliberately (the root's bypass: "reversingonlythetwohashesrestoresintentionalcontractrefusal"). No reversal has been run.
- **Digest:** the next digest after the landing.

## 13 · 2026-09-30 — the oracle's db-apply gate seeds its second tenant's card in that tenant's context, and the migration corpus's ALWAYS anchor moves 62 → 67 (L1 #53; door 4708's B2; rulings 64 and 89)

- **What changed:**
  - `db/apply_harness.py`, the oracle's `db-apply` gate, one line: the existing positive seed `INSERT INTO spine.cards (tenant_id) VALUES ('{T2}') RETURNING card_id;` now runs with `tenant=T2`. The cross-tenant audience insert after it is unchanged and still `expect_fail=True`.
  - `packages/spine/tests/test_migrations.py` (+16 −4): the `ENABLE ALWAYS TRIGGER` anchor's expected count 62 → 67, the `_WEAKENING` note re-measured, and a dated "RE-MEASURED 2026-09-28 (PR48)" paragraph added to the docstring, the earlier dated measurements kept.
  - `packages/spine/tests/test_damper.py` (+9 −1): `setUp` deletes `spine.cards` one tenant at a time under that tenant's `app.tenant_id`, restoring `T` in a `finally`, where it deleted every card at once.
  - The same commit amends the new migration 0126 in place (+20 −24) and adds two methods to `test_store_terminal_holds.py` (+93); those are product and added coverage, not checker changes.
- **Why:** R7 (`dedb9b23`) was RED on the full oracle, stored-hold validation requiring the current tenant context (investigator 4705's plan, §C) and `db-apply` failing. #53 is the cure, and the recorded oracle at `0ae84714` is GREEN (`exchange/session-prepared-2026-09-25/reviewed-local-integration-r8-oracle.log`: "== RESULT: GREEN ✅ ==").
- **Commits:** maker 4650 made `0ae84714` on `dedb9b23`; the stack commit is the same sha, carried as L1 #53, found on `main` by its `cherry picked from commit 0ae84714…` line. The maker's first making, `65ca7236`, carried an inherited machine-account attribution and is not the release (the maker's attribution correction, in its register draft, named under Revert).
- **The doors:** ordinary door 4645: "SAFE for the bounded R7 integration cure at `0ae8471493caf1601b450aa4cb9a6fc67549a374`" — `evidence/doors/stored_hold_integration_compatibility-2026-09-30/DOOR-4645.md`. The root's bypass, "**Bounded SAFE** as the distinct bypass for this candidate and its narrow instrument changes", which measured: "dbapply executable AST differs only tenant=T2 on the existing positive seed; migration guard executable AST differs only expected62→67 after stripping docstrings. All scanner patterns, allowlist and existing negative FK assertions are preserved." Three altered scratch copies of 0126 each tripped exactly one guard — `…/BYPASS-HAND.md`. That bypass also says "Ordinary non-builder judgment, prepared register/revert entry and fresh unchanged full integration oracle remain required."; this is the register entry. The maker's account: `evidence/makers/stored_hold_integration_compatibility-2026-09-30/MAKER-4650.md`.
- **Revert:** `git revert` of the landed #53. The maker's register draft (`exchange/session-prepared-2026-09-25/makers/store-r7-integration-CURE-4650-artifacts/instrument-register-revert-draft.md` on the records branch `claude/checkpoint-continuation-20260923` at commit `c7aad0fc922752e78d5b1639df7fa1e2fe44ebb9`; not carried): it "restores the exact prior five paths without rewriting history. That reintroduces known scanner/count/fixture/FK-name defects; it is not a claim that R7 becomes green." The root's bypass: "Revert or omission restores explicitly RED R7". No live rollback SQL is authorized; whether any database outside the tests has applied 0126 is not established from the bytes (investigator 4705's plan, §F).
- **Digest:** the next digest after the landing.

*Note, same landing: the stored terminal holds unit (L1 #50–#51; ordinary door 4645 SAFE at `95f65585`, the root's bypass SAFE) changes two existing test modules as fixture accommodations and is NOT entered as a checker change. `packages/spine/tests/test_lifecycle.py` (+17 −12) keeps its rail-guard assertion, now inside a rollback-only transaction. `packages/spine/tests/test_terminal_organ.py` (+27 −6) builds two cards with the overlay engaged, and asserts the guard's own reading in a rollback-only block. Its bypass names no instrument or guard change: "Bounded SAFE as the distinct bypass of this stored-hold fence and its corrected refusal contract." If the landing door reads it otherwise, it says so.*

## 14 · 2026-09-30 — the named replay reads the published verifier's one anchored conclusion, wherever its explanation puts it, and re-binds its own capture file (L2 #54; rulings 64, 89 and 123)

- **What changed:** three paths (+126 −9 by numstat).
  - `packages/spine/tests/stranger_capture.py` (+27 −8): a `verifier_verdict(stdout, returncode, expected)` helper (lines 49–66 at this landing's head, 18 lines by `ast`) replaces the four `stdout.startswith(…)` checks in the capture's completion, retained-export validation and additional-verification paths.
  - `packages/spine/tests/test_stranger.py` (+98 −0): the module holds 30 tests on `main` and 34 at this landing's product head (`def test_` counted in each); ordinary door 4645: "Removing the single additive block restores the entire old file byte-for-byte." and "No old test was weakened or replaced."
  - `tools/stranger_sources.json` (+1 −1): in door 4645's words, "only the capture-file digest changes, from `110d6ddd7b510bce9d4134955b7a4a6dea3334f8a31a928b8a72feff9dafcbe1` to `d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14`"; `check_source()` passes at this landing's product head with that digest, which is the file's own sha256 there.
  - What is refused now that was not, and accepted now that was refused — door 4645: "Missing, duplicate, contradictory, malformed or invented-layer conclusions fail."; "Additional-original verification also uses it and requires `head pinned and reached` on the returned GREEN conclusion itself; a diagnostic elsewhere cannot supply the pin assertion."; and a lawful conclusion preceded by the verifier's `--explain` diagnostics, which the old prefix check refused, is accepted. The root's bypass measured it on 24 synthetic observations: "On0ae, eight of24 desired outcomes hold." and "On774, all24 desired outcomes hold: all eight lawful observations accepted, all16 malformed/conflicting observations refused."
- **Why:** the named replay's first actual run failed on a false refusal; the runtime-evidence door 4645 records it as "evidence_complete=false with `Refused: original CLI outcome does not match control`", and door 4645 gives the cause: "Checking whether the entire stdout begins with GREEN/RED contradicts that real CLI behavior." The replay run at the cut after this repair is recorded by the same runtime-evidence door: "Stage1 tests_complete/evidence_complete are true; ceremony_complete is false and resource_cleanup remains unmeasured in the original instrument."
- **Commit:** maker 4651 made `77475881` on `0ae84714` (`evidence/makers/stranger-explain-verdict-2026-09-30/MAKER-4651.md`); the stack commit is the same sha, carried as L2's #54 and found on `main` by its `cherry picked from commit 77475881…` line.
- **Ruling 123 — this is a re-binding of a bound file (`packages/spine/tests/stranger_capture.py` is one of the fourteen files `tools/stranger_sources.json` binds), so its five conditions, each with its evidence:**
  1. **The changed file signed by an ordinary door:** door 4645, "Bounded SAFE at `77475881def7f3594806c7e94623d0ab50b100c8`." — `evidence/doors/stranger-explain-verdict-2026-09-30/DOOR-4645.md`.
  2. **One digest per changed bound file:** one. Of #54's three paths only `stranger_capture.py` is bound; bypass door 4704 compared `0ae84714`'s contract with `77475881`'s field by field: "top-level keys, `reviewed_base` (`ac26388c`), the 6 `required_ids` and the 14 names (in order) are all equal" and "exactly one digest differs: `stranger_capture.py` `110d6ddd7b51…` → `d1fc9c4d31d0…`".
  3. **The refusal recorded first:** the root's own run at 09:46:01 IST, recorded in `exchange/DOCKET-2026-09-26.md` on the records branch `claude/checkpoint-continuation-20260923` (the entry stamped 2026-09-30T04:16:26Z, read at `47cb3ba1`): at L2's product head with `main`'s contract (blob `39f736c64884`) written over the head's, "`tools/stranger.py`'s `check_source()` raised `Refused: source differs from reviewed contract: packages/spine/tests/stranger_capture.py`"; with the head's own contract, "it PASSES". Bypass door 4704 reproduced the refusal and the pass four ways (the carried head and `77475881`, each with its own contract and with `main`'s): "This reproduces the refusal and the pass the docket records." The refusal (04:16:26Z) precedes door 4704's NO (docket, 04:25:08Z).
  4. **A second door, charged only with "does this bind unreviewed bytes or weaken the instrument?", answering NO in writing:** bypass door 4704 ("I built none of #54"), `exchange/session-prepared-2026-09-25/doors/stranger-explain-verdict-BYPASS-DOOR-4704/REPORT.md` on the records branch at `47cb3ba1`, carried as `evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md`. Its answer: "NO". "It binds no unreviewed bytes." "The one moved digest, `d1fc9c4d…`, is the sha256 of `stranger_capture.py` at `77475881`, the exact commit ordinary door 4645 signed." "It does not weaken the instrument." Its blocking findings: "**None.**"
  5. **A register entry, a revert path and the digest:** this entry; the revert and the digest below.
- **The other doors:** the root's bypass: "Bounded SAFE for the three-path explanation-verdict repair at 77475881def7f3594806c7e94623d0ab50b100c8, parent 0ae8471493caf1601b450aa4cb9a6fc67549a374." and "Root did not build the candidate." — `evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-HAND.md`. Door 4645 besides its verdict: "independent checker, not this unit's maker", "This is a source/synthetic instrument signature only."
- **Disclosed ceiling (door 4645's words):** "The declared boundary is conclusion framing and expected exit status, not a new cryptographic verifier or a complete English-message grammar."
- **Revert:** `git revert` of the landed #54. The maker: "An additive revert of `77475881def7f3594806c7e94623d0ab50b100c8` restores the known prefix false refusal; none was executed."; door 4645: "The proposed additive revert restores the known false refusal; it is not a recommended safe operational state or authorization to rewrite history." and "Restoring that one digest restores the complete old JSON contract." The revert has not been run.
- **Digest:** the next digest after the landing.

## 15 · 2026-09-30 — a new instrument: the finite synthetic stranger ceremony, simulated Stage2 bookkeeping that refuses every real run (L3 #56–#58; rulings 64 and 89)

- **What changed:** new files, and the regenerated map. The instrument `tools/stranger_ceremony.py` (333 lines at this landing's product head), its account `tools/STRANGER_STAGE2.md` (140 lines) and the witness module `packages/spine/tests/test_stranger_ceremony.py` (338 lines; 14 `def test_` at the head), which the oracle's `spine-statespec` shards sweep by their `test*.py` glob. The only existing file #56–#58 change is `ARCHITECTURE_MAP.md` (+1, at #56), regenerated. Over #56–#58 as carried: 4 paths, +812 −0 by numstat; #57 removes one trailing blank line of #56's test module. None of the fourteen files `tools/stranger_sources.json` binds, and not that file, is changed, so ruling 123 does not apply.
- **What it does (the maker's words):** "Production `run --output <new-file>` creates an exclusive incomplete report and returns2 with **unsupported resource backend** and zero attempted stages." and "`model_valid` means only consistent simulated bookkeeping."
- **Why (#56's commit message):** "Add a non-executable finite Stage2 plan and digest-bound simulated bookkeeping validation for ordered stages, canonical ledger dispositions, fictional resource observations and frozen payload/separate copy receipts."
- **Commits:** maker 4650 (Codex); three picks: `73717c11` → #56, `b0208d8b` → #57 (the refused first form's tip), `b9a4a9ef` → #58 (the cure). Backup refs `codex/stranger-stage2-synthetic-4650` (`b0208d8b`) and `codex/stranger-stage2-cure-4650` (`b9a4a9ef`), both pushed at this landing. Each landed commit is found on `main` by its `cherry picked from commit` lines, which name the original and the stack commit.
- **The doors:** ordinary door 4645 on the first form: "REFUSED for the bounded simulated-bookkeeping contract at b0208d8bd7ca400d7a0b82512598effb931a0d4f." — "The exact-index and Stage1-false checks accept wrong JSON types." and "the advertised symlink restriction does not include the caller-supplied payload-root anchor, and the operational redaction label is not a verified transform." — `evidence/doors/stranger-stage2-2026-09-30/DOOR-4645-refused.md`; on the cure: "SAFE for the bounded finite synthetic bookkeeping cure at b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d only." and "Original b020 remains historically REFUSED, never retroactively SAFE." — `…/DOOR-4645.md`, which says of itself "I am the same independent nonbuilder ordinary checker". The root's bypass on the first form: "REFUSED for the advertised exact simulated model predicate. This root reviewer built no candidate source" — `…/BYPASS-HAND-refused.md`; on the cure: "SAFE for the corrected finite synthetic predicate at b9a4a9ef339b8dca8b0e3811060ab90e276b5d8d, subject to the explicit limits below and separate ordinary review/admission." and "Root built none of this candidate and made no source correction." — `…/BYPASS-HAND.md`. The maker's accounts: `evidence/makers/stranger-stage2-2026-09-30/MAKER-4650.md` and `MAKER-4650-cure.md`.
- **Disclosed ceilings (the doors' words, not re-derived here):** door 4645: "This signature does not qualify a resource backend, actual redaction/privacy, retained original evidence, Stage2 ceremony, all capabilities, readiness, an integration gate or a landing." and "All five real measurement/absence/closure/ceremony/readiness outputs remain false; production run still refuses unsupported backend before acquisition." The root's bypass: "No real backend, runtime measurement, resource closure, redaction authenticity, M5 completion or readiness is signed."
- **Revert:** `git revert` of the landed #58, #57, #56, newest first; then `python3 tools/archmap.py > ARCHITECTURE_MAP.md` if the map differs from regeneration. Door 4645 on the first form's draft: "Its bounded source undo—additively removing the three new files and regenerating the map with the unchanged generator while preserving evidence/history—is coherent." Reverting #58 alone restores the refused form; the cure's maker: "Reversing this cure restores the documented refused predicate and must not be labelled safe." No reversal has been run.
- **Digest:** the next digest after the landing.

## 16 · 2026-09-30 — a new instrument: the bounded PID-namespace toy supervisor and record validator, source only (L3 #59–#61; rulings 64 and 89)

- **What changed:** new files, and the regenerated map. The instrument `tools/stranger_namespace.py` (457 lines at this landing's product head; its sha256 there begins `8f7bc96c1b09`, the digest the doors below pin for it), its account `tools/STRANGER_NAMESPACE.md` (223 lines) and the witness module `packages/spine/tests/test_stranger_namespace.py` (293 lines; 14 `def test_` at the head), which the `spine-statespec` shards sweep. The only existing file #59–#61 change is `ARCHITECTURE_MAP.md` (+2 −1, at #59), regenerated. Over #59–#61 as carried: 4 paths, +975 −1 by numstat. No bound file changes, so ruling 123 does not apply.
- **What it does (the maker's words):** "The tool is a finite stdlib toy supervisor plus strict public record validator, not a generic executor or Docker adapter." and "`validate-records` returns only bounded_record_consistent:true, runtime_qualified:false, ceremony_complete:false."
- **Why (#59's commit message):** "Add a stdlib Linux PID1 toy supervisor, strict record-consistency validator, new pure semantic controls and a bounded future qualification plan."
- **Commits:** maker 4651 (Codex); three picks: `24438a0f` → #59 (the refused first form), `3c87ab30` → #60 (the cure's first commit; its maker: "The intermediate commit was explicitly reported as not final after the helper gap was found."), `452bc9c7` → #61 (the cure's final commit). Backup refs `codex/stranger-namespace-4651` (`24438a0f`) and `codex/stranger-namespace-cure-4651` (`452bc9c7`, which contains `3c87ab30`), both pushed at this landing.
- **The doors on the landed bytes:** ordinary door 4645 on the first form: "REFUSED as an exact finite record validator at frozen 24438a0fbbb0a73fbee6b84e607e085f858b1b65." — "A start event accepts boolean or floating-point supervisor identity fields through value equality, despite the outer binding's strict integer validation." — `evidence/doors/stranger-namespace-2026-09-30/DOOR-4645-refused.md`; on the cure: "Bounded SAFE at frozen 452bc9c79443b44a71e70373ec014683884e6b08 for the strict start-identity cure, finite held-record protocol and reviewed source design." and "This is the same ordinary nonbuilder's additive recheck, not a replacement signature on the original candidate." — `…/DOOR-4645.md`. The root's bypass on the first form: "REFUSED for exact process-identity typing at source24438a0fbbb0a73fbee6b84e607e085f858b1b65" and "No candidate source was made or corrected by this reviewer." — `…/BYPASS-HAND-refused.md`; on the cure: "SAFE only for this bounded source/pure predicate review" and "I built none of the candidate tool, its tests or documentation." — `…/BYPASS-HAND.md`. The maker's accounts: `evidence/makers/stranger-namespace-2026-09-30/MAKER-4651.md` and `MAKER-4651-cure.md`.
- **Carried, not landed — the qualification controller, its launcher and their one run.** Each report below names the landed supervisor `452bc9c7` as its target; the controller and the launcher themselves are scratch files that are not in this landing (the controller's cure maker: "No git commit was made: this is scratch-only source, with no tracked source permission implied."). Door 4645: "REFUSED for runtime release as written." — `…/DOOR-4645-controller-refused.md`; then "PR60 r2: SAFE for the four source predicate corrections and their integration in the finite proposed controller." and "PR61 fixed launcher: SAFE for the separately requested ordinary source-only outer-custody check." — `…/DOOR-4645-controller.md`. The root: "REFUSED for a bounded source/evidence correction before any runtime release." — `…/BYPASS-HAND-controller-refused.md`; then "Bounded SAFE for the four source predicate corrections only" — `…/BYPASS-HAND-controller.md`. Bypass 4651, on the root-authored launcher: "Bounded source SAFE for this fixed outer recorder; no runtime release or qualification." — `…/BYPASS-4651-launch-custody.md`; it says of the controller "I authored controller46ae and therefore do not provide an ordinary/bypass signature on that controller here." Door 4645 on the run's retained evidence: "SAFE as evidence of the six concrete PR61 normal/loss experiments and their recorded owned-container closure, within the exact reviewed toy profile." — `…/DOOR-4645-runtime-evidence.md`. The controller's cure maker account: `evidence/makers/stranger-namespace-2026-09-30/MAKER-4651-controller-cure.md`.
- **Disclosed ceilings (the doors' words, not re-derived here):** door 4645 on the cure: "No actual namespace/runtime qualification, Stage2 backend, full M5 completion or admission follows." and "The standalone ready helper validates shape and correlation, not the prefix's event semantics or leader chronology." The root on the cure: "Runtime qualification and ceremony completion remain false." The runtime-evidence door: "`runtime_qualified` and `ceremony_complete` remain false. These results do not complete a backend, Stage2, M5, a real workload or hostile-history authentication."
- **Revert:** `git revert` of the landed #61, #60, #59, newest first; then `python3 tools/archmap.py > ARCHITECTURE_MAP.md` if the map differs from regeneration. The cure's maker: "Reverting returns to a known refused base, never a qualified backend. No runtime cleanup can be inferred from source reversal." No reversal has been run.
- **Digest:** the next digest after the landing.

*Note, same landing: the delivery-receipt recovery unit (L3 #62–#64; ordinary door 4645: "SAFE for the bounded PR59 local candidate at `2e140b58cd1e5432bf1260c780740799262f2356`; no blocking source finding in the reviewed scope.") changes `packages/spine/notify/send.py` (+19 −2) and adds a witness module (`packages/spine/tests/test_delivery_receipt_matrix.py`, 13 `def test_`) and its model (`packages/spine/tests/delivery_receipt_model.py`), and is NOT entered as a checker change. No bypass report exists for it; door 4645: "All 164 existing spine test paths, all 126 migrations, and all 14 Stage1 source bindings remain byte-identical." Its maker: "Existing enforcing instruments were not altered."; the maker's register text for the new witness is a "Draft for parent's instrument register, not enacted", and it is not enacted here. If the landing door reads it otherwise, it says so.*

*Note, 2026-09-30 (L7): the web-deflection callback unit (#87–#88; ordinary door 4645: "SAFE within the exact bounded ordinary implementation/copy/adequacy scope at `76ba356a48290a665aaa9a988f574b219e00e9ba`, tree `d33a53ad962cb03299bde25bab90d390abecf195`.") changes `packages/spine/api/app.py` (+10 −3) and adds the witness module `packages/spine/tests/test_deflection_channel.py` (12 `def test_`), and is NOT entered as a checker change. By its bytes the module is a behaviour witness of `app.py`'s render callback: it drives the real web and SMS intake routes and the callback over HTTP against its own `db_util` fixture and reads the committed rows; it parses, scans or counts no other code, and no gate, guard or census reads it except as one more `test*.py` module the `spine-statespec` shards sweep. That is the class the note after entry 16 left unentered (the delivery-receipt witness). The design door named it an instrument in the testing doctrine's sense ("The new test is an instrument."), and the maker's proposal calls itself "a proposed append for a later authorized CHECKER_CHANGES landing, not an entry in that register, E* admission, SIGNAL/S2 classification, capability/status promotion or permission to retry rejected walked-reach metadata."; this landing carries the proposal as evidence (`evidence/makers/deflection-channel-2026-09-30/INSTRUMENT-DISPOSITION-PROPOSAL.md`) and does not enact it. What the proposal names as owed is carried beside it: the ordinary door above; the distinct bypass door 4651, whose signature is its supplement, "SAFE within the bounded independent product/instrument bypass scope at exact76ba356a." (`evidence/doors/deflection-channel-2026-09-30/BYPASS-4651-c1-r2-supplement.md`); and the proposal's revert path, "an ordinary reviewed additive revert of the landed product commit, then witness/map commit newest first". If the landing door reads the module as an instrument under ruling 64, it says so, and the entry is written from the proposal.*

## 17 · 2026-09-30 — the oracle's db-apply gate exempts 0127's one-row settings table and probes 0127's two weakenings by named opposites; the migration corpus declares them (L8 #97; rulings 64 and 89; door 4708's B3)

- **What changed:** one commit, #97 `7568bc4f`, made on the candidate by the Codex root (+1,093 −2 over three paths, as bypass door 4645 measured it).
  - `db/apply_harness.py`, the oracle's `db-apply` gate, +101 −2 in four hunks, in bypass door 4725's account: `GLOBALS` gains `"spine.emergency_handoff_settings"`; an additive `probe_0127_governed_handoff()` runs lawful positives (two real card-free artifact seals, rolled back; one `emergency_handoff` page; the three incumbent page subjects) and named negatives (`card_scope`, `eh_artifact_event_shape`, `pages_subject_kind_check`, `eh_immutable`, `eh_settings_shape`) through the unchanged `psql`, whose `named` guard raises `EMPTY WITNESS` on a refusal for another reason; the 0121 `print` is reworded, text only; the call sits after every incumbent probe and before `db-apply: GREEN`.
  - `packages/spine/tests/test_migrations.py`, +11 −0: `GLOBAL_TABLES` gains `spine.emergency_handoff_settings`; `ALLOWED_WEAKENINGS["0127"]` is new, `["DROP CONSTRAINT", "DROP CONSTRAINT"]`; `KNOWN_WIDENINGS` gains `("0127", "spine.pages.subject_kind", "0121", ("emergency_handoff",))`.
  - The same commit adds witnesses to the new module `packages/spine/tests/test_governed_handoff.py` (+981); that is added coverage, not a checker change.
- **What it admits, measured:** the exemption covers a table that can hold exactly one row, fixed by CHECK (bypass door 4725: `version integer PRIMARY KEY CHECK (version = 1)`, `CHECK (provisional)` and a fixed 14-key settings CHECK; "Nothing: no tenant or person row is representable"). The two `DROP CONSTRAINT` tokens are 0127's re-definitions of `spine.events.card_scope` and of `pages_subject_kind_check`. **The byte proof for `card_scope`** (door 4725's A2; the two identical tokens cannot say which constraints drop): 0127's `ADD CONSTRAINT card_scope` statement, with its one new arm removed, is byte-for-byte 0120's, the last migration to define it before 0127 (0003, 0120 and 0127 are the only three that do). Door 4725: "removing the one new arm gives 0120's statement byte-for-byte". Reproduced at this landing's product head by maker 4715's `l8-cardscope.py`: "0120 statement 641 bytes; 0127 statement 788 bytes; 0127 minus its one new arm equals 0120: True". The arm admits a card-free row only for `emergency_handoff.artifact_ratified` and `emergency_handoff.artifact_revoked` with `payload ? 'scope'`, and 0127's new `eh_artifact_event_shape` CHECK refuses either on a card. The page constraint keeps 0121's three words and adds `'emergency_handoff'`, the one `KNOWN_WIDENINGS` tuple.
- **Why:** 0127 (#104) creates a settings table with no `tenant_id` and re-defines two constraints; the gate and the corpus lint refuse both unless each is declared and re-witnessed. Door 4725's cross-run of `main`'s `test_migrations` over the tip's corpus is red four ways, two of them these declarations: "Lists differ: ['DROP CONSTRAINT', 'DROP CONSTRAINT'] != []" and "0127_governed_emergency_handoff.sql: L1 — spine.emergency_handoff_settings lacks tenant_id and is not an enumerated global".
- **Commit:** `7568bc4f`, carried as L8's #97, found on `main` by its `cherry picked from commit 7568bc4f…` line.
- **The doors on the landed bytes** (the harness and test bytes of #97 are unchanged to this landing's head; blob `cb7d250c922d` for the harness at `d60e87e8` and at the head):
  - *Ordinary:* door 4651 on the later witnesses and the two instrument patches: "**Disposition: bounded SOURCE-WITNESS SAFE at the frozen identities below.** No additional concrete source blocker was found in the later32 methods and two instrument patches." and "it is not a distinct instrument bypass" — `evidence/doors/governed-handoff-cut-b-2026-09-30/DOOR-4651-later-witness.md`; its CB-BF1 correction check: "**Disposition: CB-BF1 CLOSED at source level on d60e87e88f2f414c485edeb9d541c4aba7f7c896.**" — `…/DOOR-4651-CB-BF1.md`.
  - *Bypass (source):* door 4645 at `7568bc4f`: "**CONDITIONAL: one precise witness correction is necessary before signing its outer-COMMIT timing claim.**" and "I found no additional concrete source blocker in the narrow instrument declarations and paired harness probes."; of the declarations, "exactly `spine.emergency_handoff_settings` is added once to `GLOBAL_TABLES` and once to harness `GLOBALS`; no other addition/removal, wildcard, table-prefix exception or policy/parser change."; and its limit, "I did not execute these guards." — `…/BYPASS-4645-instrument-source.md`. Its cure: "**Bounded SOURCE-CURE SAFE: CB-BF1 is closed at `d60e87e88f2f414c485edeb9d541c4aba7f7c896`.**" — `…/BYPASS-4645-CB-BF1-cure.md`. Both 4645 reports are source-only.
  - *Bypass (the final bytes):* door 4725 ("I built none of what I judge."), on `76ba356a..5d5a58eb`: "NO"; "The two weakenings 0127 carries (the `card_scope` arm and the page word) are each re-witnessed by a named negative beside a lawful positive, and the exemption covers a table whose content is fixed by CHECK."; its sabotage (b), a third `DROP CONSTRAINT` added to the allowance, is refused; blocking findings "**None.**" — `evidence/doors/r16-part8-2026-09-30/BYPASS-4725.md`.
- **Disclosed ceilings:** door 4725 did not run `db/apply_harness.py` at the tip ("The probe's live behaviour at the tip's 0127 is established only by reading and by the `8e9a12da` record."); the full oracle at the candidate tip `5d5a58eb` ran it, `db-apply` "✓ pass" (`evidence/makers/r16-part8-2026-09-30/oracle-5d5a58eb/capture.txt`). The allowance is an ordered token list and cannot name its constraints; the byte proof above is what names them.
- **Revert:** with 0127, never alone. Reverting the landed #97 while 0127 stays reddens `test_migrations` and the `db-apply` gate on the settings table and the two drops (the cross-run above); the whole L8 product range reverts newest first, then `python3 tools/archmap.py > ARCHITECTURE_MAP.md` if the map differs. No reversal has been run.
- **Digest:** the next digest after the landing.

## 18 · 2026-09-30 — the migration corpus's ALWAYS anchor moves 67 → 103 → 104 and its RLS anchor 56 → 63, to 0127's own triggers and tables (L8 #110, #111, #116; rulings 64 and 89)

- **What changed:** `packages/spine/tests/test_migrations.py` only.
  - #110 `fa196756` (+26 −2): the `ENABLE ALWAYS TRIGGER` anchor 67 → 103 and the `ENABLE ROW LEVEL SECURITY` anchor 56 → 63, with dated prose.
  - #111 `f1ad1d30` (the cancel-mirror unit, +4 −1 here): the ALWAYS anchor 103 → 104, for 0127's 37th trigger `zz_eh_episode_mirrors`, added by the same commit.
  - #116 `60cf49f2` (+8 −0 here): comments and a docstring only, the prose door 4655 found still saying 103 (its A2). Door 4661: "**`test_migrations.py` is prose only.**"
- **The rule, and what moved it (door 4725's table):** the test counts `ENABLE\s+ALWAYS\s+TRIGGER` and `ENABLE\s+ROW\s+LEVEL\s+SECURITY` over every migration, comments stripped. Measured at both ends: ALWAYS 67 at `76ba356a`, 103 at `fa196756` (0127: 36), 104 at the tip (0127: 37); RLS 56 → 63 (0127's seven tenant-scoped tables; the settings table has none). Migrations 0001–0126 are byte-unchanged over the range. "Every trigger they name is created in 0127 itself"; 0127 has no bare `ENABLE TRIGGER`, no `session_replication_role`, no `SECURITY DEFINER`. "Admits beyond the range?" — "Nothing".
- **Commits:** `fa196756` (the census unit, made on the candidate; maker 4651's account `evidence/makers/governed-handoff-census-2026-09-30/MAKER-4651.md`), `f1ad1d30` (maker 4653's `750a522e`, equal by `git patch-id --stable`) and `60cf49f2` (maker 4660's `745217ce`, equal), carried as L8's #110, #111 and #116, each found on `main` by its `cherry picked from commit` line.
- **The doors on the landed bytes:**
  - *#110 has the Codex root's review only.* Its assigned checker hit its usage limit; `exchange/PRESUMED_RULINGS.md` on `main`, PR-107: "Root, who did not author the candidate, independently reviews its exact source and scanner counts, integrates only the two measured anchors plus additive annotations, and runs the existing migration-lint module."; PR-108: "Explicit nonmaker root review closes only the completed census proposal." Its values have two later readings: door 4655 re-derived 103 at `fa196756` ("fa196756 → `files 127 ALWAYS 103 0127-only 36`"), and door 4725: "Its values are right (re-derived by 4655 and by me)." Named for the landing door (door 4725's A3).
  - *#111:* door 4655 ("Built none of this."), on maker 4653's `750a522e` and `3789d035`: "The assertion's `104` equals the measurement"; blocking findings "**None.**"; SAFE — `evidence/doors/governed-cancel-mirror-2026-09-30/DOOR-4655.md`.
  - *#116:* door 4661 ("I built none of this."), on maker 4660's `745217ce` and `526a6e04`; blocking findings "**None.**"; SAFE — `evidence/doors/governed-replay-format-2026-09-30/DOOR-4661.md`.
  - *Bypass:* door 4725: "NO". Its sabotage (a), `f1ad1d30` reverted alone on the tip: "`AssertionError: 104 != 103 : the ENABLE ALWAYS TRIGGER anchor moved…`" — "**The pin refuses the tip's count.**"; its sabotage (b), the ALWAYS anchor set to 105: `104 != 105` — "**Neither pin nor allowance can be widened silently.**"
- **Disclosed ceilings:** an anchor is a count; it refuses a changed count, not a changed trigger of the same count. #110's review is the integrating hand's, not an ordinary door's.
- **Revert:** with 0127, never alone. Door 4725's A2: "Each anchor revert goes with 0127, never alone: my (a) shows a lone revert is red." No reversal has been run.
- **Digest:** the next digest after the landing.

## 19 · 2026-09-30 — the tenant-coherence census moves to 0127's catalogue: governed foreign keys 35 → 50, internal RI triggers 348 → 440 (L8 #114; rulings 64 and 89)

- **What changed:** `packages/spine/tests/test_tenant_coherence.py` (+32 −4): the two census pins, `35,` → `50,` and `348,` → `440,`, with dated messages.
- **The rule, and what moved it (door 4725's table):** the foreign keys whose referenced table carries a live `tenant_id`, "AND NOT (fn.nspname = 'spine' AND f.relname = 'tenants')": 35 at the base, 50 at the tip, 15 added, all on 0127's tables, none removed; the internal RI triggers on tenant-carrying tables: 348 → 440, 92 added (22 × 4 + 2 × 2), none removed, soft 0 at both ends. "Admits beyond the range?" — "Nothing".
- **Commit:** maker 4657's `15f810a4` (`evidence/makers/governed-tenant-census-2026-09-30/MAKER-4657.md`), carried as L8's #114 `1eb8a901` (equal by `git patch-id --stable`), found on `main` by its `cherry picked from commit 1eb8a901…` line.
- **The doors on the landed bytes** (the test's blob `3a206eb6d3bb` at `15f810a4` and at this landing's head):
  - *Ordinary:* door 4658 ("I built none of this."), on `15f810a4`: "`35,`→`50,` and `348,`→`440,` are the two pins."; blocking findings "**None.**"; SAFE — `evidence/doors/governed-tenant-census-2026-09-30/DOOR-4658.md`.
  - *Bypass:* door 4725: "NO". Its cross-runs: `main`'s test over the tip "`50 != 35` and `440 != 348`"; the tip's test over the base "`35 != 50` and `348 != 440`"; `1eb8a901` reverted alone equals the base's file byte for byte, so it is red.
- **Disclosed ceilings:** door 4725 ran the RI test only in red configurations ("Its RI test's live leg sets `session_replication_role`, so I ran it only in red configurations"); the green figures come from the test's own SQL, and the full oracle at `5d5a58eb` ran the module green.
- **Revert:** with 0127, never alone (door 4725's A2, above). No reversal has been run.
- **Digest:** the next digest after the landing.

## 20 · 2026-09-30 — the access matrix counts 0127's eight tables (76 → 84) and canon's literal table carries 0127's three words (89 → 92 parsed) (L8 #118, #126; rulings 64, 89 and 100)

- **What changed:**
  - #118 `f5c4a84d`: `packages/spine/tests/test_access_matrix.py` (+16 −2), `len(self.surfaces), 76,` → `84,` with a dated message; and canon, `ARCHITECTURE.md` (+16 −1), §5.7's literal table gains the three literals 0127 inserts (`emergency_handoff.artifact_ratified`, `emergency_handoff.artifact_revoked`, `redirect.handoff_progress`), which the unchanged `test_assignment_words` holds equal to the store "both ways".
  - #126 `215793c8`: `test_access_matrix.py` (+6 −2), message text only ("The integer 84 is unchanged."); `ARCHITECTURE.md` (+42 −1), §5.7 and §5.9 prose and one citation, which move 0 parsed literals. The canon edits rest on ruling 100 and the founder's live continuation of 2026-09-29 (PR-116, PR-122).
- **The rule, and what moved it (door 4725's table):** `_surfaces` counts relations of kind `r`, `v`, `m`, `p` outside the system schemas; 0127 adds 8 `CREATE TABLE`, no view, no `GRANT`, no `CREATE ROLE`. The canon table parses 89 → 92, "Exactly the three literals 0127 inserts." "Admits beyond the range?" — "Nothing". Door 4725 on which follows which: "neither pin is bent to canon, and canon is not bent to a pin."
- **Commits:** maker 4662's `577b9b5b` → #118 `f5c4a84d`, maker 4673's `43d64638` → #126 `215793c8` (each equal by `git patch-id --stable`), found on `main` by their `cherry picked from commit` lines.
- **The doors on the landed bytes** (both files' blobs at `43d64638` equal this landing's head):
  - *Ordinary:* door 4665 on `577b9b5b` (its report states no independence sentence of its own; its title names maker 4662's unit): "The module's own query (`test_access_matrix.py:162–167`), run against my store after the HEAD green run, returned **`84`**."; blocking findings "**None.**"; SAFE — `evidence/doors/governed-instruments-2026-09-30/DOOR-4665.md`. Door 4675 on `43d64638` (no independence sentence either; its title names maker 4673's unit): "`len(self.surfaces), 84,` is unchanged at :254."; blocking findings "**None.**"; SAFE — `evidence/doors/governed-canon-lag-2026-09-30/DOOR-4675.md`.
  - *Bypass:* door 4725: "NO". Cross-runs: `main`'s test and canon over the tip, `84 != 76` and a "canon/store drift"; the tip's test over the base, `76 != 84`.
- **Disclosed ceilings:** door 4725 names one sha of door 4665's it could not find, `a18365b0` ("is not in this object store") (maker 4715 found the same: `rev-parse --verify` prints nothing for it).
- **Revert:** with 0127, never alone. No reversal has been run.
- **Digest:** the next digest after the landing.

## 21 · 2026-09-30 — the human-act census drives 0127's two card-free artifact literals and registers their producer (L8 #125; rulings 64 and 89)

- **What changed:** `packages/spine/tests/test_human_act_actor.py` (+180 −3): `HUMAN_ACTOR_SITES` gains `"triage/handoff.py": (2, …)`, the two literals `emergency_handoff.artifact_ratified` and `emergency_handoff.artifact_revoked`; tooth one drives both literals through `ratify_artifact` and `revoke_artifact`, with and without the human (door 4725: "It is an arm that drives the literals, not a skip."); `setUp`'s DELETE is narrowed to leave those two literals, which 0127's `eh_proof_immutable` refuses to delete.
- **Why:** #104 adds both literals to `fold.HUMAN_ACT_LITERALS` (a strengthening) and the organ's two reader mentions of `"human"`; the census must count and drive them.
- **Commit:** maker 4668's `2373b9a6` (`evidence/makers/governed-human-act-census-2026-09-30/MAKER-4668.md`), carried as L8's #125 `86a30ffa` (equal by `git patch-id --stable`), found on `main` by its `cherry picked from commit 86a30ffa…` line.
- **The doors on the landed bytes** (blob `fe0cf24e0eaf` at `2373b9a6` and at this landing's head):
  - *Ordinary:* door 4674 ("I built none of this and spawned no agents."), on `2373b9a6`; blocking findings "**None.**"; SAFE — `evidence/doors/governed-human-act-census-2026-09-30/DOOR-4674.md`.
  - *Bypass:* door 4725: "NO". "**Does the new tooth still refuse an unregistered human act? Yes, measured.**" — a planted third `"human"` in `triage/handoff.py` turns tooth two red (count 3 against the pinned 2).
- **Disclosed ceilings (the module's own `ponytail:` lines, door 4725's A7):**
  - "# ponytail: copied from 0127's SQL, not read from the database; derive it" / "# from `pg_get_constraintdef` of `card_scope` if a later migration adds a" / "# third card-free human act." (`_CARD_FREE_HUMAN_ACTS`, line 149 at the head);
  - "# ponytail: SQL producers are hand-listed; a later migration staging a" / "# human act from SQL is invisible here until a sweep of `db/migrations`" / "# for `INSERT INTO spine.event_staging` literals joins this one." (`HUMAN_ACTOR_SITES`, line 341);
  - "# ponytail: two producers, two branches; a third card-free" / "# literal gets its own branch here, not this one." (line 569).
  - Door 4725, by reading: a third card-free literal "would need a `_HUMAN_ACT_PAYLOADS` entry or raise `KeyError`".
- **Revert:** with 0127, never alone: `main`'s test over the tip fails ("`KeyError: 'emergency_handoff.artifact_ratified'` (ERROR), and tooth two FAIL on the unlisted `triage/handoff.py`"). No reversal has been run.
- **Digest:** the next digest after the landing.

## 22 · 2026-09-30 — the living loop's stopped-before list names the emergency-handoff organ (L8 #141; rulings 64, 89 and 124; PR-115)

- **What changed:** one line of one test. `packages/spine/tests/test_living_loop.py`, in the living loop's stop-law test, hunk `@@ -1284,7 +1284,7 @@`: the expected `stopped_before` list gains `"emergency_handoff"` as its FIRST element; the ten earlier names and their order are unchanged. Bypass door 4679: "It is an exact, ordered list equality: a stopping worker starts none of the named organs, and every organ routed through `organ()` must appear, in beat order."
- **Why:** Cut C puts the governed emergency handoff's performer in the worker's beat as its first organ, ungated (contract 4650 §6, `exchange/GOVERNED_HANDOFF_CONTRACT_4650.md`). The element is what makes the stop law cover the new organ. Door 4679: "**Strengthening.** The instrument now refuses more than before, and none of its earlier teeth move."
- **Commit:** `419912b4`, by maker 4677, its own commit on the candidate (now pushed as `origin/codex/governed-handoff-root-r3`), carried as L8's #141, found on `main` by its `cherry picked from commit 419912b4…` line. It stands on the performer (#138 `56e24dfe`, #139 `95cbe78f`, the map #140 `56bd1484`) and under its cure (#142 `d683da3f`, #143 `2360c011`, the map #144 `276fde73`, maker 4680). The draft this entry is written from is carried as `evidence/makers/governed-cut-c-performer-2026-09-30/REGISTER-ENTRY-prepared.md`; its "NOT admitted" and its "It has not been made" are no longer true (its own dated line), and its local shas are the ones above.
- **The doors on the landed bytes** (the file's blob `4d208c1f75c0` at `419912b4`, at `276fde73` and at this landing's head):
  - *Ordinary:* door 4678 REFUSED the performer at `419912b4` on its B1, the restoration arm, not the element; its section 7: "It is exactly one element, first in the list, in its own commit". Its re-check at `276fde73` ("I refused the unit this cure is for, and I built none of the cure."): the living loop `Ran 20 tests in 35.161s | OK`; blocking findings "**None.**"; SAFE — `evidence/doors/governed-cut-c-performer-2026-09-30/DOOR-4678.md` and `DOOR-4678-recheck.md`.
  - *Bypass:* door 4679 ("I built none of this unit.") sabotaged the element both ways: the element reverted with the performer present, RED; the element kept with the organ bypassed, RED — "Neither sabotage stays green, so this checker change has no walk-around." It REFUSED the performer at `419912b4` on its own B1 (pass 5 outside the fictional enclosure) and signed the cure at `276fde73` ("I built none of this unit and spawned no agents."): SAFE — `…/BYPASS-4679.md` and `BYPASS-4679-recheck.md`. Door 4725 re-ran the cross-check both ways ("Both `FAILED (failures=1)`").
- **Disclosed ceilings (door 4679's A2 and A3; both predate the unit and apply to every organ):** "The stopped-before list sees only calls routed through `organ()`." and "A stop requested mid-sweep does not interrupt the sweep." The element changes a file the named replay binds; its re-binding is entry 23.
- **Revert:** WITH or AFTER the performer, never alone — door 4679's A1: "The register's revert line should revert the element with, or after, the performer". A lone revert of the landed #141 restores the tree its sabotage showed RED, and it also re-reddens the named replay unless entry 23 is reverted with it. No reversal has been run.
- **Digest:** the next digest after the landing.

## 23 · 2026-09-30 — the named replay's source contract binds the living loop's bytes as its doors judged them (L8 #148; rulings 64, 89, 123 and 142)

- **What changed:** one line of `tools/stranger_sources.json`: the digest bound for `packages/spine/tests/test_living_loop.py` moves from `04402b919bd61dd5366ad8851dae90f681f1f6e592a8d7820e5176baa0578ecf` to `2ad86c75ef65a5f532ffae6f2048d94db50995065f0487724a2ab7e0c541c8d6`, the file's sha256 at this landing's head (maker 4715: `shasum -a 256`). Nothing else in the contract moves: diffed field by field against `main`'s, `reviewed_base` and `required_ids` are unchanged, the fourteen names under `files` are the same, and the other thirteen digests are equal. `check_source()` passes at this landing's product head with 14 files bound.
- **Why:** `tools/stranger.py::check_source` refuses a replay over any bound file whose bytes differ from the contract; entry 22's element changed one bound file, and from `419912b4` on the instrument refused every tip.
- **Commit:** `99b3b45b`, made by the root hand (Claude Fable 5.1) on the candidate, carried as L8's #148 and found on `main` by its `cherry picked from commit 99b3b45b…` line. The stack commit carries no `Landing-Basis`; this landing's copy of it carries three trailers added by maker 4715 (PR-149 (7), in `exchange/PRESUMED_RULINGS.md` on `main`), its patch-id equal to the stack commit's. The draft this entry is written from is carried as `evidence/makers/stranger-binding-2026-09-30/REGISTER-ENTRY-prepared.md`.
- **Ruling 123 — its five conditions, each with its evidence:**
  1. **The changed file signed by an ordinary door:** doors 4678 and 4679, re-checks SAFE at `276fde73` (entry 22); the bound blob `4d208c1f` is unchanged from `419912b4` to this landing's head.
  2. **A second door, charged only with "does this bind unreviewed bytes or weaken the instrument?", answering NO in writing:** bypass door 4704 ("I built none of what I judge, spawned no agents and pushed nothing."), at exactly `99b3b45b`: "NO"; blocking findings "**None.**"; SAFE — `evidence/doors/stranger-binding-2026-09-30/BYPASS-4704.md`. Its controls: with the commit's contract `check_source` passes; with the parent's, `Refused: source differs from reviewed contract: packages/spine/tests/test_living_loop.py` and `test_stranger` `FAILED (errors=44)`; six one-hunk sabotages, each refused.
  3. **One digest per changed file:** one. Of the fourteen bound files only `test_living_loop.py` changes over the range (door 4725: "Of the 14 bound files only `test_living_loop.py` changes over the range").
  4. **The refusal recorded first:** the full oracle at `276fde73`, RED on this one cause — `exchange/session-prepared-2026-09-25/oracle-276fde73-20260930/capture.txt` on the records branch `claude/checkpoint-continuation-20260923` (read at `70a15a61`): "packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_living_loop.py", "FAILED (errors=44)", "== RESULT: RED ❌ ==", completed `2026-09-29T20:32:12Z`; and `check_source: REFUSED` at `0425c9f9` before the commit (the draft). Both precede door 4704's report (door 4725). Reproduced at this landing's head by maker 4715 on a planted root outside the worktree: `main`'s contract over the head's files, "REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_living_loop.py"; the head's contract over the same files, "PASS, 14 files bound".
  5. **A register entry, a revert path and the digest:** this entry; the revert and the digest below.
- **Disclosed ceilings (door 4704's A1 and A3):** `reviewed_base` is read by no code by key, but the whole contract is carried into every replay's provenance and `source_id`; after this re-binding it names the base of the contract's original review while one bound file was judged later. And the contract's only guard is review: no seal, pin or gate names the contract file, so ruling 123's two doors are the whole defence until the guard of residual E-29 is built.
- **Revert:** `git revert` of the landed #148 restores the old digest and the refusal; it is reverted WITH or AFTER entry 22's element, never before it. No reversal has been run.
- **Digest:** the next digest after the landing.

## 24 · 2026-09-30 — the witness of the restoration's fail-closed restriction is replaced by the witness of its lift; the pinned binding and the refused-current arm gain witnesses (L8 #153–#154; E-19, E-17; PR-125 (3), PR-138, PR-142, PR-158; rulings 64 and 89; TESTING_DOCTRINE §6)

*From maker 4706's drafted entry, with door 4711's finding 7 (items 1–5 and its item 6) and door 4712's A1–A3 applied (PR-158 (3); PR-155 onward are in `exchange/PRESUMED_RULINGS.md` on the records branch `claude/checkpoint-continuation-20260923` at `70a15a61`, not yet on `main`); the draft is carried as `evidence/makers/governed-0127-amendment-2-2026-09-30/MAKER-4706.md`, section "The register entry, drafted".*

- **What changed:** `packages/spine/tests/test_governed_handoff_races.py` (+261 −33 over the two commits).
  - `GovernedHandoffCutCPerformerCure.test_E_W6_a_refused_contact_then_a_seamless_advance_stays_manual` is deleted.
    - It asserted that after a refused contact 0, an advance and a no-seam manualization at index 1, the returning seam restores nothing: `restored [0, 0, 0]`, no `seam_restored`, store `{'refused': 1}`, one page, and, after each seam beat, the state `('manual_required', 'adapter_missing', 1)` (door 4711's item 6; door 4712's A3).
  - It is replaced, on the same construction with the seam returning on a second store, by `test_AM2_W1_a_refused_contact_then_a_seamless_advance_resumes_at_the_current_contact_on_a_new_store`, which asserts `restored 1`; `seam_restored {adapter_missing, queued, no_intent}` with a null attempt; contact 1 entered on the second store; stores `{'refused': 1}` and `{'accepted': 1}`; still one page; and, last, a probe: the store refuses `awaiting_human` at an index with no attempt.
  - **What is kept:** E-W6's two pre-return assertions, verbatim; its one-page assertion, now made before the seam returns as well as after; a parking at `awaiting_human`, refused end to end and by the probe.
  - Three witnesses are added: AM2-W2 (a pinned episode stays bound when its head is replaced), AM2-W3 (a pinned episode binds to its own head once it seals) and AM2-W4 (a known-refused current attempt is restored to `awaiting_human` on its pinned cadence).
  - One apparatus method (`_probe`) and dated docstring and comment sentences are added, and **one whitespace-only hunk** (door 4711's A1, door 4712's A1; PR-158 (2)): commit `77e8455a` rewrites `CUTC_NOT_FICTIONAL = '…'` as `CUTC_NOT_FICTIONAL ='…'` (races `@@ -1591 +1606 @@`), a value the syntax tree shows unchanged (door 4712: "`MODULE_ASSIGN_DIFFERS []`"). No other check is touched. The module goes from 47 tests to 50.
  - The product change it witnesses: `db/migrations/0127_governed_emergency_handoff.sql` (+2 −1; door 4711: "The migration's whole base→tip diff is exactly two lines") and `packages/spine/triage/handoff.py` (+14 −21).
- **Why:** E-19. 0127's `seam_restored` branch now reads the attempt at the episode's own index (TC S2, "current intent"), and R5's restriction, which E-W6 witnessed, is lifted in the same reviewed unit (PR-125 (3)). E-17's two clauses are witnessed by AM2-W2 and AM2-W3.
- **The control that shows it can fail** (maker 4706's logs; each sabotage one hunk on the fix commit's tree, except "both together", which is two hunks in two files):
  - AM2-W1: σ1, σ2 and σ3 each red at "restored 1"; σ4 (mandatory) red only at the probe.
  - E-W6b's re-measured σ (`_restore` returns None after `_rows`) red at "restored 1"; it also turns AM2-W1 and AM2-W4 red.
  - AM2-W2's store-clause σ (mandatory) red only at the probe; its organ-clause σ red at `manual_required/artifact_revoked`; both together (two hunks, two files) red at "artifact_id is A".
  - AM2-W3's σ-S and σ-O each red at "one authority_bound".
  - AM2-W4's σ red at the first assertion after the lease (`:2162`); the assertions before it pass under the σ.
  - The unparenthesized organ clause turns AM2-W2 and AM2-W3 red at the first beat's `failures`.
  - The sabotage dropping each clause's null-artifact half (the store clause without its first conjunct, `_BINDABLE`'s clause without its first disjunct) turns C-W4 red at `:3551`; the store one is also an ERROR in `test_awaiting_fold_then_actual_source_and_ambiguous_wrong_link_refusals`.
  - Door 4711 re-applied seven sabotages byte for byte; bypass door 4712 ran three of its own besides the maker's: "**Every sabotage I applied reddens a kept witness as a FAIL. No sabotage survived.**"
- **Disclosed ceilings:**
  - Each probe's outcome at the base is never shown by a red run: the probe is asserted last, and the base's red stops at (a).
  - D-1's precondition: 0127 is amended in place, and whether any non-test database has applied it is not established.
  - E-17's windows are not measured, neither the single-worker nor the two-worker.
  - After this unit, E-W6b's σ is also refused by AM2-W1 and AM2-W4. E-W6b keeps signal by the doctrine's letter (door 4711's finding 5); what is open is whether the governed-handoff end-to-end witnesses join E\*, a doctrine question for the hand (door 4711's A3; PR-158 (4)).
  - The `:2450` refusal of the store σ is an ERROR, not a FAIL.
  - The store clause's replacement leg has one witness, AM2-W2's probe (g); a later hand that trims the probe as apparatus removes the only witness of `M:884` (door 4712's A2).
  - **The machine now resumes in more cases before the founder's page rule is built** (door 4711's A4; PR-158 (5)): ruling 129 ("A PAGE PER TRANSFER OF RESPONSIBILITY") is not yet built; until that unit lands, an episode resumed at index >0 keeps its outage page unacknowledged, and it seals stale after 30 minutes. This was already true at index 0.
  - Runtimes are single runs on a shared machine.
- **Commits:** maker 4706 (Opus 5.5) made `77e8455a` (witnesses) and `ca85a7df` (fix) on `8e9a12da`; integrated into the candidate by fast-forward (PR-158 (1)), so the stack commits are the same shas; carried as L8's #153 and #154, found on `main` by their `cherry picked from commit` lines.
- **The doors on the landed bytes** (`git blame` at this landing's head still attributes 2 lines of 0127 to #154; #156, E-27, changes other lines of 0127 and of `handoff.py`, and #155 and #157 add seven witnesses to the races module and change words only — the note after this entry):
  - *Ordinary:* door 4711 ("I made none of this unit. I spawned no agent, pushed nothing and used no `gh` or network."), on `77e8455a` and `ca85a7df`: blocking findings "**None.**"; SAFE — `evidence/doors/governed-0127-amendment-2-2026-09-30/DOOR-4711.md`.
  - *Bypass:* door 4712 ("I made no byte of this unit. I built nothing, cured nothing and spawned no agent."), charged with "enumerate every check before and after; does any weaken, skip or acquire a bypass?": "NO"; blocking findings "**None.**"; SAFE — `…/BYPASS-4712.md`.
- **Revert:** `git revert` of the landed #154, then #153, newest first (after the E-27 commits #157, #156, #155, which stand on them). This restores `_CURRENT`, the latest-attempt read, the S5a comment and E-W6 together, and also removes E-17's two clauses, the four new witnesses and P-W3's note (door 4711's item 6). A lone revert of either commit leaves a red witness: E-W6 against the lifted organ (door 4711 measured it: "`AssertionError: Tuples differ: ('awaiting_human', None, 1) != ('manual_required', 'adapter_missing', 1)`"), or AM2-W1 and AM2-W2 against the base (door 4712 measured it). No reversal has been run.
- **Cost:** maker 4706, doors 4711 and 4712 — the harness figures, which this landing does not have.
- **Digest:** the next digest after the landing.

*Note, 2026-09-30 (L8): what else in L8's range is NOT entered as a checker change, and why.*
- *The E-27 cure (#155 `2f44eb37` witnesses, #156 `d1af7320` fix, #157 `e07a3e9b` words; maker 4717): additions and words. Ordinary door 4719 ("I made none of this unit and spawned no agent."), on `d1af7320`: blocking findings "**None.**", SAFE — `evidence/doors/governed-E27-cure-2026-09-30/DOOR-4719.md`. Bypass door 4725, by syntax tree: "28 names are added (7 tests and 21 helpers); the list of differing bodies is empty. **This confirms door 4719: no incumbent check changed.**" `e07a3e9b` has no door on record (door 4725's A4); door 4725's reading of it: "Only E27-W3's body differs. With assertion messages neutralised it is AST-identical (`True`): a message and two docstrings." — named for the landing door. PR-164 (on the records branch, as above) decided that "words in a test's docstring and an assertion message are not a checker change".*
- *#119 `f58b6296` (maker 4666; door 4669 SAFE on `7b3456e4`): the console lexicon gains three words mapped to `null` and `design/console/DESIGN.md`'s §11 register rows A20 and A35 are re-counted; door 4708 read it as a change to "the product lexicon and the design file, not a guard" (its report, `exchange/session-prepared-2026-09-25/doors/landing-plan-DOOR-4708/REPORT.md` on the records branch at `70a15a61`). The unchanged `test_console_lexicon` reads both (door 4669: "No sentence is minted in the founder's voice.").*
- *#117 `d5ddb3f4` (maker 4660; door 4661 SAFE): the replay witness's bound `range(60)` → `range(100)`, in `test_governed_handoff.py`, a module new to `main` in this landing. Door 4725: "a correction of a statistical tail, not a weakening." and "It refuses exactly what it refused before." Its false-red tail: about 0.0018 at 60 and 2.7e-5 at 100. The brief for this landing listed it among the re-pins; door 4725's register table lists it under "Not entries", and this note follows the door.*
- *#120 `e547c83a` (maker 4667; door 4671 SAFE on `00bbd5a1`): the product's governed console routes read the request as `req`, conforming to the unchanged template-store reader scan; no instrument changes.*
- *The new witness modules (`test_governed_handoff.py`, `test_governed_handoff_races.py`, the SMS distress additions to `test_overlay_release.py`): behaviour witnesses the `spine-statespec` shards sweep, the class the notes after entry 16 and in L7 left unentered. Two `acceptance_…` methods in `test_governed_handoff.py` sit outside default discovery by design (PR-97, PR-110), so the 30-minute stale seal is not in the gate (door 4725's A6).*
- *The SMS distress unit (#149–#152; door 4695 SAFE at `249bbac2`), the path witnesses (#145; door 4690 SAFE at `1be34465`), the witness words (#146–#147; door 4700 SAFE at `0425c9f9`), the Cut C witnesses (#127–#137; door 4672 REFUSED at `3d821f52`, then SAFE on `203309dc`), the performer (#138–#144, less the element of entry 22), the durable fake (#90–#94) and the Cut A and Cut B units: product and added witnesses; none parses, scans or counts other code, and door 4725's AST comparison of every incumbent instrument file finds no other changed item. If the landing door reads any of them otherwise, it says so.*

*Note, 2026-09-30 (records part 15, re-cut A): three statements in entries 17, 23 and 24 are corrected here in landing door 4716's own words, advisories A1, A2 and A7 of its report on L8 (pull request 315), on the records branch as `exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/L8-REPORT.md` (its object at the records commit `83721028` is listed in `exchange/RETRIEVABLE-2026-09-30.md`; this landing does not carry the report). Nothing in the entries is edited; each item points back to its entry. Under each quotation, what the hand measured on `main` at `aec4670b` before writing this note.*

- *Entry 17, its item "What it admits, measured", the parenthetical "(0003, 0120 and 0127 are the only three that do)":*

> - **A1. Register entry 17's parenthetical "(0003, 0120 and 0127 are the only three that do)" omits 0002.** `db/migrations/0002_sealed_store.sql:125` defines `CONSTRAINT card_scope CHECK (` inside `CREATE TABLE`.
>   - The parenthetical is true only if "define" means an `ADD CONSTRAINT` statement.
>   - The proof is unaffected: 0120 is the last definer before 0127, and 0127 minus its arm equals 0120 (finding 5).
>   - A later dated note can correct it; nothing is edited.

  *Measured: `db/migrations/0002_sealed_store.sql:125` reads `CONSTRAINT card_scope CHECK (`; the `ADD CONSTRAINT card_scope` statements are at `0003_cards_and_tuple.sql:29`, `0120_the_page_lane.sql:69` and `0127_governed_emergency_handoff.sql:1878`.*

- *Entry 23, condition 1 ("The changed file signed by an ordinary door: doors 4678 and 4679"):*

> - **A2. "the ordinary doors 4678 and 4679" is a mislabel.** The phrase is in the message's ruling-123 (i), #148's added trailer and entry 23's condition 1. Door 4679 is the unit's bypass door (`BYPASS-4679*.md`, "I built none of this unit."). Condition (i) is met by 4678 alone.

  *Measured: entry 23's condition 1 reads, bold marks aside, "The changed file signed by an ordinary door: doors 4678 and 4679"; the door's quoted phrase itself stands in L8's landing message (`aec4670b`, twice) and in #148's added trailer (`47f862a4`, once), which are commits and are not edited. `evidence/doors/governed-cut-c-performer-2026-09-30/BYPASS-4679.md` is headed "DOOR 4679 — BYPASS door on maker 4677's Cut C performer"; `DOOR-4678.md` beside it is headed "DOOR 4678 — ordinary door on maker 4677's unit C-P".*

- *Entry 24, the bypass door's line (door 4712):*

> - **A7. Entry 24 quotes a charge not found in 4712's report.** The charge is "enumerate every check before and after; does any weaken, skip or acquire a bypass?". It is in maker 4706's draft, not in `BYPASS-4712.md`, which answers "The bypass question" in its own words. The message's sentence "0127 takes eleven table locks … none is ACCESS EXCLUSIVE or EXCLUSIVE" counts only the explicit `LOCK TABLE` statements. The migration's own DDL takes its ordinary implicit locks at apply, as every migration's does.

  *Measured: the quoted charge occurs 0 times in `evidence/doors/governed-0127-amendment-2-2026-09-30/BYPASS-4712.md`, whose section is headed "The bypass question, answered", and once in `evidence/makers/governed-0127-amendment-2-2026-09-30/MAKER-4706.md`.*

*Note, 2026-09-30 (records part 15, re-cut A): the other advisories of landing door 4716 that the record owes as dated notes — on L8, A3, A4 and A6 (PR-179 (4)); on L7, A1, A2 and A3 (§3 item 2 of `exchange/HANDOFF-2026-09-30-landing-day-close.md`); on its re-check of L1, A1 and A2 (PR-166) — each quoted from the door's report on the records branch (`exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/L8-REPORT.md`, `exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/L7-REPORT.md` and `exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/RECHECK-REPORT.md`; their objects at the records commit `83721028` are listed in `exchange/RETRIEVABLE-2026-09-30.md`). L8's A5 is not here: PR-179 (3) sent it to the founder, and it is item 3 of the evening digest of 2026-09-30. Nothing landed is edited. Under each quotation, what the hand measured on `main` at `aec4670b` before writing this note, and what stays owed.*

- *L8, A3 (0127's first line):*

> - **A3. 0127's first line is stale.** It still reads `-- PR89 corrected source draft, NOT APPLIED: emergency-handoff/v1 fictional Cut B.`, on a migration the apply harness applies on `main`. It is a comment only, and no door in the chain named it.

  *Measured: line 1 of `db/migrations/0127_governed_emergency_handoff.sql` reads as the door quotes it. Stays owed: the line belongs to an applied migration and changes only in a product landing; this records landing changes no product path.*

- *L8, A4 (the log line of L8's first cut):*

> - **A4. The log line's "closed before any door" is loose.** `libration-door` posted a could-not-judge COMMENT on #314 at 10:05:36Z, before the 10:16:54Z close. The message's own "which no door judged" is the exact form.

  *Measured: the loose phrase is on line 1538 of `session/HANDOFF_LOG.md`; the GitHub API gives the CI door's review on pull request 314 as `COMMENTED` at 10:05:36Z and the pull request as closed, unmerged, at 10:16:54Z. The log is append-only; this note is the correction.*

- *L8, A6 (the performer on a non-synthetic tenant):*

> - **A6. The performer refuses non-synthetic tenants loudly on every beat.** It runs first and has no seam gate, so every beat on a `synthetic=false` tenant (the column's default, 0001:37) carries an `emergency_handoff` error. This is by design and in `sweep`'s docstring (PR-125 R1). The same is true of the SMS dispatch organ getting no adapter whenever the governed fake rides the seam (worker.py). No tenant in today's fictional tree is affected; name it for the first real campus.

  *Measured: line 37 of `db/migrations/0001_tenants_and_rls.sql` declares the `synthetic` column `boolean NOT NULL DEFAULT false`. A fact for the first real campus's plan; no byte of `main` is owed a change for it.*

- *L7, A1 (who reads the deflection witness):*

> - **A1. The register note overstates who reads the module.** The note says "no gate, guard or census reads it except as one more `test*.py` module the `spine-statespec` shards sweep". Two more things read it:
>   - the generated census lists it by name (`ARCHITECTURE_MAP.md:986`; the count moves from 159 to 160);
>   - `packages/spine/tests/test_suite_integrity.py` parses every `test*.py` (lines 62, 153, 191, 263, 321–322).
>
>   Both read it as a test module, not as a check of other code, so the decision in finding 4 stands. The universal should have named them. I agree with the CI door's advisory. A later dated note can correct it; this one is never edited.

  *Measured: the sentence the door quotes stands in the note of 2026-09-30 (L7), line 308 of this register; on `main` the census lists `test_deflection_channel.py` at line 1021 of `ARCHITECTURE_MAP.md` (line 986 at L7's head `fba1b162`, where the door read it). This note is the correction.*

- *L7, A2 (the journey-1 docstring):*

> - **A2. A test docstring still describes the shortcut L7 closes.** `packages/spine/tests/test_journey_1_member_reports.py:96–99` still says, in the present tense, that the render route "is session-less and keyed by `report_id` alone, which the open queue serves, so anyone could advance an SMS card by it and seal a false `surface: member_web` deflection". After L7, an SMS report's id gets the fixed 409 (`app.py:443–446`; witnessed at `test_deflection_channel.py:170–174`).
>   - The maker disclosed this in `MAKER-HAND.md` ("The old Journey1 header describes the pre-cure SMS-ID shortcut. It is retained as historical text"), but the landing message does not.
>   - The sentence errs by claiming less than exists, not more.
>   - The ledger row `exchange/CAPABILITY_LEDGER.md:227` states the same point as what door 4550 "read, and did not drive", which remains true as an attribution.
>   - A later landing can add a dated correction beside the docstring.

  *Measured: lines 96–99 of `packages/spine/tests/test_journey_1_member_reports.py` read as the door quotes them, and the file is one of the files `tools/stranger_sources.json` binds, so a words-only change to it is a landing under ruling 123's conditions. Stays owed: that change, in a product landing; this records landing changes no product path.*

- *L7, A3 (a rounded time):*

> - **A3. One reflog time is rounded.** The message says the branch was "carried at 14:13:54 IST". The reflog shows the first pick at 14:13:54 and the second at 14:13:55. This is immaterial and noted only for exactness.

  *Measured: L7's message (`fba1b162`) carries the rounded time; the reflog the door read is its own reading and was not re-read by the hand.*

- *L1's re-check, A1 (ruling 28 without its proviso):*

> - **A1. The A9 sentence paraphrases ruling 28 without its proviso.**
>   - The message says "ruling 28, under which a could-not-judge is recorded and does not block".
>   - `exchange/STANDING_AUTHORITY.md` (rule 28) reads "does not block, provided the oracle is green and at least two checkers that built none of it signed".
>   - The merge condition stands on ruling 89 ("the CI door is advisory") either way, so nothing false is relied on.
>   - My own round-1 A9 and item 3 compressed ruling 28 the same way; that error is mine.
>   - Correct it in the next records part.

  *Measured: L1's message (`afa45e80`) carries the compressed clause, and rule 28 of `exchange/STANDING_AUTHORITY.md` (lines 69–71) carries the proviso. This note is the correction.*

- *L1's re-check, A2 ("pushed at this landing"):*

> - **A2. "pushed at this landing" in register entries 9–12 means L1, not this cut.**
>   - The phrase occurs 4 times.
>   - It is true of L1 as one landing: the refs were pushed for it at 07:16–07:33.
>   - It is not true of #305's cut; the message's A2 sentence gives the exact times. Wording only.

  *Measured: the phrase occurs 6 times in this register: 4 in entries 9–12 (lines 211, 220, 229 and 242), the four the door counted, and 2 in entries 15 and 16 (lines 288 and 299), which L3 landed and of which it is true. This note is the correction for entries 9–12.*

*Note, 2026-09-30 (records part 15, re-cut A): the records copy tool's phone marking, the refusal of it, and its cure. The tool is `exchange/session-prepared-2026-09-25/scripts/copy-report.py` on the records branch, with its witness `exchange/session-prepared-2026-09-25/scripts/test_copy_report.py` beside it; neither is on `main`, and this register records them because every records landing's copies pass through the tool. Their objects at the records commit `83721028`, and the reports named below, are listed in `exchange/RETRIEVABLE-2026-09-30.md`.*

- *What the first cut of part 15 did.* Pull request 316, closed unmerged, was copied by the tool at sha256 `c145ee4a3d03e5fbb40fdd72f1f1ad568f35712ee5d88826ac464b978bed5989`. That version marked every phone-shaped run the person-data guard refuses, with a middle dot after its fifth digit and every digit kept, and wrote a disclosure asserting a machine origin it never checked. It marked two runs in that cut, each a GitHub review id, and records door 4710 verified both against the API. No copy made by that version is on `main`.
- *The finding.* Records door 4710, in its report on part 15 (`exchange/session-prepared-2026-09-25/doors/records-part-15-DOOR-4710/REPORT.md`), finding 3 and:

> - **A1. The phone marking is a person-data guard bypass by construction; cure it before the script is used again.**

  Second records door 4745 concurred (its A1, `exchange/session-prepared-2026-09-25/doors/records-part-15-SECOND-DOOR-4745/REPORT.md`).
- *The cure, in the eight parts door 4710's re-check (`exchange/session-prepared-2026-09-25/doors/records-part-15-DOOR-4710/REPORT-COPY-REPORT-CURE-RECHECK.md`, its verdict item 7) asks this note to hold:*
  1. *What changed.* `copy-report.py` sha256 `c145ee4a3d03e5fbb40fdd72f1f1ad568f35712ee5d88826ac464b978bed5989` → `41203bad03da2d8494d44d18b9cc9c3f9ec9177351a68932f2ab80d46fd63517`; `test_copy_report.py` `4e823876d9347d7b0b2e92b35e69644779e96888dacc4b009810dd52d5637c27` → `7071d1554a3dc37ade3d8d9a76b58d6a05237b4a27e76ea3849246ff329d63f0`. The arguments: three positional and an optional `--machine-numbers <file>`; any other extra argument exits with its usage line (before, extra arguments were ignored). The phone runs: a gate over exactly the bytes the copy writes; each guard-refused run must match a row of the list on source path (by realpath), source line and the sha256 of the run, or the tool exits 2, writes nothing and prints only the source path and line numbers; a listed run is marked as before, and the disclosure names each as its source line and kind. The writing: the directory is made only after the gate passes.
  2. *What the list admits, and what it cannot.* It admits exactly the runs a row names: that file, that line, that exact run. It cannot admit an unlisted run, a listed run on another line, another file, a run differing in any byte, or a second refused run on a line unless that run is listed too. The tool checks only the match; a careless list can land any number, dotted, under any kind word.
  3. *The hand's rule for the list.* It is a working file in the landing's scratch and is never committed to any branch that reaches the remote. Each row is a run verified at its origin by a read-only request, compared in memory and never printed. Its kind word names the origin. The landing's message names each marked run by landed path, landed line, kind and origin.
  4. *The records door's added duty.* It re-verifies every marked run in the landing's added bytes at its origin, dot removed, compared in memory, by read-only requests only, and refuses any it cannot verify.
  5. *Ceilings* (door 4710's re-check, its findings 1, 2 and 6): the guard's own blindness (a compact E.164 number, a compact `tel:` link and a number split across a line break pass the guard, this tool and `check_landing` alike); the dotted form, which `check_landing` does not see; the kind word, written unfiltered into `main`'s disclosure; the disclosure naming the source line, not the landed line; the build account's name in every list's path column; two properties no witness pins (a line with two refused runs, one listed; no directory made on a refusal); a malformed list row, which stops with a traceback and exit 1; the sha256 of a ten-digit run, which is reversible by enumeration; realpath matching. **Owed a follow-up (PR-188 (2)):** the two unwitnessed properties, the unconstrained kind word and the source-line-only disclosure.
  6. *The copies.* None of pull request 316's copies reached `main`. This landing's copies were made by the cured tool. The cure's `align()` reads a mark `main` already carries: with `origin/main` set to 316's head in a scratch clone, the cured tool over both marked sources, with no list, appended 0 bytes (measured by the maker and again by door 4710's re-check, its finding 4).
  7. *The witnesses.* Against the previous script: 7 tests, 12 failures. Against the cure: 7 tests, all passing. Nine sabotages of the cure: the maker's five each fail the witness (never refusing: 8 failures; no digest match, no line match, no path match: 1 each; the kinds dropped from the disclosure: 4); door 4710's four: the refusal printing the source, 5 failures; extensions numbered from line 1, 2 failures; the gate reading only the first refused run on a line, and the directory made before the gate, both passing: the two unwitnessed properties of item 5. Door 4710's re-check made none of the cure and answers the bypass question; its verdict is SAFE.
  8. *Revert.* Restore the two previous blobs on the records branch. That re-opens the bypass, so no phone-marked copy may land under a revert until the tool is cured again.
- *In this landing.* The cured tool marked two runs, both in `exchange/DOCKET-2026-09-26.md`, both on the landing's list: landed line 1020 (source line 1014), a GitHub review id on pull request 313, verified against that pull request's reviews; landed line 1035 (source line 1029), the decimal value of the bit mask `0xffffffff`, verified by computing it. The list is not committed.

## 25 · 2026-10-01 — the migration corpus's ALWAYS anchor moves 104 → 106 and its RLS anchor 63 → 64, the tenant-coherence census's governed foreign keys 50 → 53 and internal RI triggers 440 → 456, and the access matrix 84 → 85, to migration 0128's one table and its two triggers (the ride-back pair's #5; rulings 64 and 89)

*In entries 25–30, #n is a commit's position in `git rev-list --reverse aec4670b..d3c31be4`, the sixteen commits of `claude/r17-integration` that the ride-back pair's landing carries; each landed commit is found on `main` by its last `cherry picked from commit` line, which names its r17 sha, and each r17 commit's own line before it names its source on the pair's branches (the hand's #14–#16 were made on r17 and carry none). The makers' reports these entries quote reach `main` with the next records part; until then they are on the records branch `claude/checkpoint-continuation-20260923` under `exchange/session-prepared-2026-09-25/makers/`, read at `be172a47`.*

- **What changed:** #5 `1984d284` (maker 4718's `4cf8e55d`, "db: the ask row and the word") adds `db/migrations/0128_the_reporter_is_asked.sql` (+182) and moves three pins in three test modules, each with dated prose: `packages/spine/tests/test_migrations.py` (+17 −2), `ENABLE ALWAYS TRIGGER` 104 → 106 and `ENABLE ROW LEVEL SECURITY` 63 → 64; `packages/spine/tests/test_tenant_coherence.py` (+16 −4), governed foreign keys 50 → 53 and internal RI triggers 440 → 456; `packages/spine/tests/test_access_matrix.py` (+7 −2), surfaces 84 → 85.
- **The rule, and what moved it:** bypass door 4722 re-measured each "by its own rule at the base, at the tip and crosswise": ALWAYS, "127 files give 104; 128 files give 106; 0128 alone gives 2. Cross: `106 != 104`."; RLS, "Same method; 0128 alone gives 1."; the governed foreign keys, "0128 declares three composite FKs (to cards, reports, approvals); tenant_id→tenants is not counted."; the RI triggers, "0128's four FKs × 4 = 16."; the surfaces, "One table." Its answer on each row to "Does the move admit anything beyond the pair?" is "No."; on the ALWAYS row, "No. The only migration in the diff is 0128." Re-counted at this landing's product head with `test_migrations`' own `strip_comments` and regexes: 128 migrations, ALWAYS 106 and RLS 64; 0128 alone, 2 and 1.
- **Commit:** #5, carried as above.
- **The doors on the landed bytes** (the three modules' blobs at `f35b8ad4` equal this landing's head; the manifest is in the landing message):
  - *Ordinary:* door 4720 (U-RP, on maker 4718's `f35b8ad4`): "The builder's before-logs read `106 != 104`, `53 != 50`, `456 != 440` and `85 != 84`. RLS 64 is counted by the same method." and "Every anchor test is green at the tip."; blocking findings "**None.**"; SAFE — `evidence/doors/rideback-pair-2026-09-30/DOOR-4720.md`. Its report states no independence sentence of its own; its title names maker 4718's unit.
  - *Bypass:* door 4722 (on `6d4a0260`, the pair's two units), its section "The bypass question, answered": "NO"; "Each move equals what 0128 or `ride_back.py` adds, and nothing more."; blocking findings "**None.**"; SAFE — `…/BYPASS-4722.md`.
- **Disclosed ceilings:** an anchor is a count; it refuses a changed count, not a changed trigger of the same count. Door 4722's A5, concurring with door 4720's A5: "The ALWAYS anchor counts the two `ENABLE ALWAYS` statements, never the function body, and `test_schema_immutability` does not read this function (plan v3 §4)." and "A later edit that weakens the body, for example widening the empty-TRUNCATE admission, passes every check."
- **Revert:** with 0128, never alone: the pair's whole range, newest first. Door 4722 reverted `4cf8e55d` alone: "The anchor modules go back to green. Measured red: `test_assignment_words` mirror leg; RideBackWindowsEnd 4 ERROR."; and "So the working revert path is the pair's whole range, newest first, which is what both makers' revert lines give." No reversal has been run here.
- **Digest:** the next digest after the landing.

## 26 · 2026-10-01 — the human-act census registers `ride_back.py` and drives the reporter's No: `HUMAN_ACTOR_SITES` 17 → 18 entries, `_HUMAN_ACT_PAYLOADS` 23 → 24, the by-name test's words 2 → 3 (the ride-back pair's #6 and #7; rulings 64 and 89)

- **What changed:** `packages/spine/tests/test_human_act_actor.py`, +26 −2 over two commits. #6 `2aa9c930` (maker 4718's `dacd962f`, "feat: the NO edge"), +17 −2: `_HUMAN_ACT_PAYLOADS` gains `verification.negative`, and `test_the_VERIFICATION_words_are_REFUSED_without_their_human_BY_NAME` names it beside `verification.class_selected` and `verification.confirmed`. #7 `00be8f89` (maker 4718's `4ca3790f`, "feat: the ask"), +9 −0: `HUMAN_ACTOR_SITES` gains `ride_back.py`, one mention and three literals (`verification.class_selected`, `verification.confirmed`, `verification.negative`). Counted here by syntax tree on `main` and at this landing's product head: `HUMAN_ACTOR_SITES` 17 → 18 keys, `_HUMAN_ACT_PAYLOADS` 23 → 24 keys, and `packages/spine/store/fold.py`'s `HUMAN_ACT_LITERALS` 23 → 24 (#6, product).
- **Why:** #6 adds the word to the fold's set of acts refused without their human, and the census's tooth one drives every member of that set; #7 adds the module that stages it. Door 4722's cross-run of `main`'s test over the tip: "tooth two FAILs (`ride_back.py` is unclassified), and tooth one ERRORs with `KeyError: 'verification.negative'`. So both entries are forced."
- **Commits:** #6 and #7, carried as in entry 25's note.
- **The doors on the landed bytes** (blob `c12853b57c7d` at `f35b8ad4` and at this landing's head):
  - *Ordinary:* door 4720 (U-RP): "the negative's payload is added; the by-name test names the third word."; blocking findings "**None.**"; SAFE — `evidence/doors/rideback-pair-2026-09-30/DOOR-4720.md`.
  - *Bypass:* door 4722: "No. `fold.HUMAN_ACT_LITERALS` goes 23 → 24, which is a strengthening."; "NO"; SAFE — `…/BYPASS-4722.md`.
- **Disclosed ceiling (door 4722's A6):** "A fourth human-actor seal routed through `_human` would leave the pinned count at 1." and "`verification.py` already has the same shape: 1 constant, 2 literals."
- **Revert:** with the pair, never alone: `main`'s test over the tip is red both ways (the cross-run above); the pair's whole range reverts newest first (door 4722). No reversal has been run.
- **Digest:** the next digest after the landing.

## 27 · 2026-10-01 — journey 1's session-less census admits the reporter's answer route, and the named replay re-binds the file (the ride-back pair's #9; rulings 64, 89 and 123)

*From maker 4718's drafted entry (`exchange/session-prepared-2026-09-25/makers/ride-back-BUILD-MAKER-4718/REPORT-r2.md`, section "The register entry, drafted", on the records branch at `be172a47`), corrected to the landed bytes and to the doors.*

- **What changed:** #9 `d302104c` (maker 4718's `f35b8ad4`). `packages/spine/tests/test_journey_1_member_reports.py` (+7 −0): `SESSIONLESS` gains one entry, `POST /n/{token}/{word}`, beside `GET /n/{token}`, with a dated `#:` note (22 → 23 entries, counted here by syntax tree); no assertion changes. `tools/stranger_sources.json` (+1 −1): the one digest for that file, `ee9e7606f33f947bbddfd7fb3f449553671c526c502436868bcde0fa94910847` → `ce73feed64633e2e8b9115df6b29b0b7917a70efd4af02f7c06720c14d1a9fc2`; the other thirteen digests, `reviewed_base` and the six required ids untouched. Entry 28 moves this digest again in the same landing; at this landing's head the contract binds entry 28's.
- **Why (the maker's words):** "a new session-less route; journey 1 pins the session-less set exactly. Plan v3 §4 said no re-binding was owed; that was wrong (maker 4718's finding)."
- **Ruling 123 — its five conditions, each with its evidence:**
  1. **The changed file signed by an ordinary door:** door 4720 (U-RP, on `f35b8ad4`), its section 7 on the re-binding: "True in substance, with two imprecisions (A4)."; SAFE — `evidence/doors/rideback-pair-2026-09-30/DOOR-4720.md`. Bypass door 4722: "is 4720: REPORT §7 reviewed the re-binding, and the verdict is SAFE."
  2. **A second door, charged only with 'does this bind unreviewed bytes or weaken the instrument?', answering NO in writing:** bypass door 4722 (on `6d4a0260`), its section "Ruling 123, answered": "NO"; "The one moved digest equals the file."; "Neither the replay nor journey 1 is weakened."; blocking findings "**None.**"; SAFE — `…/BYPASS-4722.md`.
  3. **One digest per changed bound file:** one. Door 4722: "The other 13 digests, `reviewed_base` (`ac26388c`), the 6 required ids, the key order and the file order are unchanged."
  4. **The refusal recorded first:** door 4722: "The maker's log `S/4718/runs/tip/test_journey_1_member_reports.log` (mtime 08:38 IST) holds the `:512` refusal on `'POST /n/{token}/{word}'`. Commit 5 is 10:48:57 IST." Its reproduction over roots built from git objects: "`origin/main`'s contract over the tip's files → `REFUSED — source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`".
  5. **A register entry, a revert path and the digest:** this entry; the revert and the digest below.
- **Disclosed:** door 4720's A4 and door 4722's A4 found this note imprecise (a token that is not UUID-shaped is refused 422, not with the unknown token's 404 bytes; the success page also carries the seated safety line and the mark) and the module's two prose lists of session-less POSTs silent on the route. Entry 28 is their cure.
- **Revert:** with the pair, newest first, entry 28's commit before this one. Door 4722: "Reverting commit 5 alone reds it at the census on `'POST /n/{token}/{word}'`." No reversal has been run.
- **Digest:** the next digest after the landing.

## 28 · 2026-10-01 — journey 1's words for the answer route are corrected, and the named replay re-binds the file again (the ride-back pair's #13; rulings 64, 89 and 123; PR-174 (2))

*From maker 4721's account (`exchange/session-prepared-2026-09-25/makers/ride-back-WINDOWS-END-MAKER-4721/REPORT-r2-words.md`, on the records branch at `be172a47`), corrected to the doors.*

- **What changed:** #13 `8255e63d` (maker 4721's `5e1e4c4f`), words only, five paths. `packages/spine/tests/test_journey_1_member_reports.py` (+18 −7): the route's `#:` note keeps its two old sentences struck beside their corrections, and the module docstring's and the `SESSIONLESS` comment's lists of session-less POSTs name the route; `SESSIONLESS` is unchanged (23 entries). `tools/stranger_sources.json` (+1 −1): journey 1's digest `ce73feed64633e2e8b9115df6b29b0b7917a70efd4af02f7c06720c14d1a9fc2` → `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d`, the file's sha256 at this landing's head (measured here); nothing else in the contract moves. Also words only: `packages/spine/tests/test_verification.py` (+11 −3: W-TOK's sabotage sentence restated beside its struck old form, and a three-line comment on `RideBackWindowsEnd`'s `locals().update` line), `packages/spine/tests/test_console_holds.py` (+13 −1) and `packages/spine/console/holds.py` (+8 −1, its module docstring): the stale sentences on which acts have a production caller are corrected beside the old words.
- **Why:** door 4720's A4 and door 4722's A4 on entry 27's note. PR-174 (2) made the cure one words-only commit by maker 4721, journey 1's part being a second re-binding under ruling 123 with "door 4722 re-asked its question on re-check". PR-187 (1) has since made it the rule: "a unit that makes a sentence in a bound file false carries that file's words-only, dated correction in the SAME landing".
- **Ruling 123 — its five conditions, each with its evidence:**
  1. **The changed file signed by an ordinary door: not met by any ordinary door on record.** No ordinary door's report names `5e1e4c4f` or `8255e63d` for journey 1's bytes: door 4720 signed `f35b8ad4` and `6d4a0260`, and design door 4723, on r17 at `8255e63d`, judged `web/` and `design/` only ("The rest of the 27-file diff is backend and tests, which I did not judge."). The commit was judged by bypass door 4722's re-check alone, as PR-174 (2) directed. Named for the landing door.
  2. **A second door answering NO in writing:** bypass door 4722's re-check at exactly `5e1e4c4f`, its section "Ruling 123, answered": "NO"; "The one moved digest equals the file."; "The file's diff is words only."; "The corrected note is true of the route's bytes."; "My earlier A4 is cured."; SAFE — `evidence/doors/rideback-pair-2026-09-30/BYPASS-4722-recheck.md`. Of the witness file: "RideBack is equal (266 assert calls, 59 methods)".
  3. **One digest per changed bound file:** one. Door 4722: "the only moved digest is journey 1's."
  4. **The refusal recorded first:** door 4722: "The maker's `S/4721/runs/cs-refused.log` carries that REFUSED line, with mtime 12:48:40 IST. That precedes `cs-pass.log` (12:48:49) and the commit (12:54:36 IST)."
  5. **A register entry, a revert path and the digest:** this entry; the revert and the digest below.
- **Disclosed (door 4722's re-check):** "It names one blind guard. Door 4720's U-CU A1 also names the database guard; the comment omits that one."; and the same stale caller sentence "remains at `test_console_holds.py:1107` and `test_lifecycle.py:983`; those are words owed later."
- **Revert:** `git revert` of the landed #13. The maker: "Nothing goes red, since the changes are words, and the contract then binds the old bytes again (`ce73feed…` is their sha256). The revert was not run."
- **Digest:** the next digest after the landing.

## 29 · 2026-10-01 — the witness of a reporter's No held by the machine is replaced by the witness of its seal and the reopened work (the ride-back pair's #2; rulings 134 and 135; rulings 64 and 89; TESTING_DOCTRINE §6)

*From maker 4696's drafted entry (`exchange/session-prepared-2026-09-25/makers/ride-back-WITNESS-MAKER-4696/REPORT-r3.md`, section "The register entry, drafted", on the records branch at `be172a47`), which carries door 4714's A5.*

- **Withdrawn:** `packages.spine.tests.test_verification.RideBack.test_W_NO_a_reporters_NO_is_RECORDED_HELD_and_NEVER_closed`, added by #1 `c1867c01` (maker 4696's `2d168052`, the cherry-pick of `f7b82e81`) at `test_verification.py:2201–2267` (its syntax tree's span) and removed by #2 `8c47f460` (maker 4696's `0f2f4948`). Both commits land on `main` in this landing; the test never ran in `main`'s gate before it.
- **Its assertions, verbatim** (the maker's list; door 4714: "Items 1–15 match f7b82e81's `:2230–2261` word for word, apart from line joins."; each re-found here in `f7b82e81`'s lines 2201–2267, whitespace aside):
  1. `self.assertEqual(r.status_code, 200, r.text)` (approve)
  2. `self.assertEqual(ask["state"], "sent")`
  3. `self.assertEqual(r.status_code, 200, r.text)` (the POST of `no`)
  4. `self.assertIn(self._flat(self._seated()["thanks"]), self._page(r.text).flat)`
  5. `self.assertEqual((ask["state"], ask["answer"]), ("answered", "no"))`
  6. `self.assertIsNotNone(ask["answered_at"])`
  7. `self.assertEqual(self._staged(card), staged, "a reporter's NO staged or sealed something")`
  8. `self.assertEqual(self._tuple(card), ("active", "work_done", "protect_complete"))`
  9. `self.assertEqual([(h["ask_id"], h["state"], h["answer"]) for h in self._holds(card)["ride_back"]], [(ask["ask_id"], "answered", "no")])`
  10. `self._refused(card, "'answered'", "'no'")`
  11. `self._dead(ask["page_token"], word, ref, get=False)` for `yes`, `no` and `unsure`
  12. `self.assertEqual(self._asks(card), [ask], "a spent link moved the ask")`
  13. `self.assertEqual(out["lifecycle"].get("ride_back", {}).get("held_by_no"), self._held_by_no())`
  14. `self.assertEqual(out["errors"], {}, out)`
  15. `self.assertNotIn("unconfigured", out["terminal"])`
  16. `self.assertEqual(self._tuple(card), ("active", "work_done", "protect_complete"), "the machine closed a card over a person's NO")`
  17. `self.assertEqual([lit for lit, _p in self._staged(card) if lit == "verification.unobtainable"], [])`
- **Retired by the founder's rulings 134 and 135:** 7, 8, 10, 13 and 16. **Surviving into the replacement:** 1–6, 9, 11, 12, 14, 15 and 17.
- **Replacement:** N1, `packages.spine.tests.test_verification.RideBack.test_W_NO_a_reporters_NO_is_SEALED_and_REOPENS_the_work`. Its failure mode, in the draft: a person's not-fixed is not sealed, not visible, or does not reopen the work; its first red, the approval (`404 != 200` as run at `923b9b40`); its sabotage, the No sealing without the edge. Door 4720 re-applied it: "N1 `:2424` tuple `work_done != in_progress`".
- **The same commit's other expectation changes, disclosed** (the draft's list): W-AT's `answered/no` row, W-WITHDRAW's cause and its sent-ask leg, E1's key, W-TOK's two legs. Door 4714: "The disclosed changes to other expectations cover every weakening in `0f2f4948`. I read its removed lines; W-PRIV, W-WHO and W-WORDS only gain assertions."
- **The doors:**
  - *Ordinary:* door 4714, on maker 4696's round-2 tip `327fb6f0`, which contains `0f2f4948`: "The retired set (7, 8, 10, 13, 16) and the surviving set (1–6, 9, 11, 12, 14, 15, 17) together cover all 17. Every surviving line is in N1."; blocking findings "**None.**"; SAFE — `evidence/doors/rideback-pair-2026-09-30/DOOR-4714.md`. Its report states no independence sentence of its own; its title names maker 4696's branch.
  - *Bypass:* **no bypass door's written answer names this replacement.** PR-175 (8) presumed "its bypass answer is door 4722's, which judged the pair that carries the replacement's product"; door 4722's own A8: "slot is outside my charge: the replacement is `0f2f4948`, below `923b9b40`. The orchestrator names who answers it." Named for the landing door.
- **Revert path (the draft's words):** "the PAIR (U-RP with U-CU), never this commit alone". No reversal has been run.
- **Digest line (the draft's words):** "A reporter's No, once held by the machine, now reopens the work (rulings 134, 135): the witness that asserted the hold is replaced by one that asserts the seal and the reopening."

## 30 · 2026-10-01 — canon's closed literal table carries migration 0128's word, in the text the founder ratified: 92 → 93 literals parsed by `test_assignment_words`' canon leg (the ride-back pair's #15; rulings 95, 135 and 150; rulings 64 and 89)

- **What changed:** #15 `fc7782e3`, `ARCHITECTURE.md` (+13 −3): three lines replaced by the three texts the founder ratified by digest (ruling 150) — the closed table's cell (`938582d2d8d96051af4eea76f8f1bc4c84a90945133e587574e998318171181c`), §5.9's resolve-track sentence (`d55cece161d6810e6cf8331e0a2ca3d6e433eb5a9a8db42f2d6b89f52e446fe0`) and the taxonomy's shorthand (`4d08a920f33091e3ab10098a4f798888e4a13f303d3aed652f4c95086bf3d6c7`) — by the script `exchange/session-prepared-2026-09-25/scripts/enact-ride-back-canon.py` on the records branch at `be172a47`. The table parsed by `test_assignment_words`' own rule, measured here: 92 literals on `main`, 93 at this landing's head; added `verification.negative`, removed none. The unchanged canon leg holds the table set-equal to the sealed store in both directions.
- **Why:** #5 mints `verification.negative` into the store, and the canon leg was red on the pair's own branches until the enactment; door 4720: "It is expected until the founder ratifies the cell and the hand enacts it." Ruling 150's reading: "the hand enacts them under ruling 95 on the integration branch by the prepared script and changes no other byte of canon."
- **Commit:** #15, made by the accountable hand on r17; its own trailer: "enacted by the accountable hand; the landing door of the ride-back pair reads it".
- **The doors: none before this landing.** Ruling 95's grant enacts a ratified text "with one independent door". This landing's door is the first; named for it. Reproduced here, which is no door: the script re-run over a scratch copy of `ARCHITECTURE.md` at #14 printed "three lines asserted; three texts asserted by digest" and wrote bytes whose sha256, `d98e75456dc76f82…`, is that of `ARCHITECTURE.md` at this landing's head; no other commit of the carry changes canon; `test_assignment_words` at this landing's product head: "Ran 5 tests in 16.251s", OK.
- **Revert:** with the pair, newest first. A lone `git revert` of the landed #15 restores the three lines while 0128 keeps the word in the store, so the canon leg is red on `verification.negative` again (door 4720's measured failure). No reversal has been run.
- **Digest:** the next digest after the landing.

*Note, 2026-10-01 (the ride-back pair's landing): what else in the carry is NOT entered as a checker change, and why.*
- *The new witnesses — `RideBack` and `RideBackWindowsEnd` in `packages/spine/tests/test_verification.py` (#1–#4, #10), N4 in `packages/spine/tests/test_statespec.py` (#3) and one case in `web/src/console/Holds.test.tsx` (#1): added coverage. Door 4722's list of what "Precedent does not require entries for" names "N4 and C1–C4 (added coverage)". `RideBackWindowsEnd`'s `locals().update` binding masks only names that run under `RideBack` (door 4722: "The masking hides nothing that should run."); door 4720's U-CU A1: "Its collection guard compares test names, not class-qualified names." PR-174 (6) records teaching `test_suite_integrity`'s database guard to follow bases as a checker change owed to a later unit.*
- *The model's new edge `resolve_reopen`, its generated table and 0128's two `ENABLE ALWAYS` triggers themselves: product and generated (door 4722: "the model edge and its generated table (product and generated)").*
- *`design/console/DESIGN.md` §11 and `web/src/console/lexicon.ts` (#7): PR-118's precedent (door 4722: "DESIGN §11 and the lexicon (PR-118's precedent)"). #14 `9133c95e` removes from §11-A35's heading the parenthetical design door 4723's A3 found new to the register's form (PR-181 (4)); no door judged #14; named for the landing door.*
- *#16 `d3c31be4`: one phrase of a comment in `web/src/console/Holds.test.tsx`, reworded so that the unchanged console design guard's colour-literal scan (`test_console_design`) no longer reads a colour word in it; the guard is not changed; no door judged #16; named for the landing door.*

*Note, 2026-10-01 (the PII-1 landing): what entries 28 and 29 were owed, recorded after the ride-back pair merged (pull request 318, `e1273607`), in the words of that pair's landing door 4793. Its report is carried by this landing as `evidence/doors/rideback-pair-2026-09-30/LANDING-DOOR-4793.md`, byte-equal to the file the orchestrator saved in the records checkout as `exchange/session-prepared-2026-09-25/doors/rideback-pair-LANDING-DOOR-4793/REPORT.md` (sha256 `da838f3ab412fc63…`; not committed there when this landing read it, 2026-10-01 03:56 IST); its A2: "Each note points back to its entry and quotes this report." Nothing in entries 28 and 29 is edited.*

- *Entry 28, ruling 123's condition 1, which reads "The changed file signed by an ordinary door: not met by any ordinary door on record." It is met from door 4793's report on. The door, in its item 2: "I am the ordinary door on `5e1e4c4f`'s bytes of `packages/spine/tests/test_journey_1_member_reports.py` (sha256 `65c7ab56…`, the head's blob)." Its reading of those bytes: "Words only." and "Every changed sentence is true of the bytes:"; its run, "Green at the head:" `Ran 1 test in 21.151s` / `OK`; and its condition 1 for both re-bindings: "#9 was signed by door 4720's §7; #13 is signed by this report."*
- *Entry 29, the bypass line, which reads "no bypass door's written answer names this replacement." Door 4793 gives that answer in its item 3, "My answer, from the bytes. I read #2's diff whole and N1 at the head.": "NO." It counts "Twelve of W-NO's 17 assertions are in N1:" (1–6, 9, 11, 12, 14, 15 and 17) and "Each sits verbatim in N1 at the head; 17 sits after the proof beat." Its A3 stays a disclosed ceiling on the replacement: "N1 does not re-assert W-NO's assertion 16 after the proof beat." (the property, in its words, "is guarded by the model's `close_unverified` guard (`WORK_DONE`), by `commit_action`, and by `expect_resolve`. So this is not a bypass today.").*

## 31 · 2026-10-01 — the person-data guard sees a number written in E.164, and admits a telephone number only when the whole hit is the fiction; the verbatim-record table pins the three landed records the widened scan newly sees (PII-1; rulings 64 and 89)

*In this entry, #n is a commit's position in `git rev-list --reverse aec4670b..954e5804`, the five commits of `claude/pii1-e164-build-4768` (pushed) that this landing carries: #1 `db5ab0c2`, #2 `18d95c42` and #3 `e05e66e5` by witness maker 4758 (also on `claude/pii1-e164-witness-4758`), #4 `985042b8` and #5 `954e5804` by builder 4768. Each landed commit is found on `main` by its last `cherry picked from commit` line. From the builder's drafted entry (its report, carried as `evidence/makers/pii1-e164-2026-10-01/MAKER-4768.md`, section "Draft register entry (the hand enters it; I did not edit the register):"), corrected to the landed bytes and to door 4782's A2 and door 4783's A3.*

- **What changed:** `packages/spine/pii.py` (+59 −6, #4): `PHONE` gains one alternative, appended last, `\+\d{8,15}(?!\d)` — a `+`, then 8–15 unseparated digits, no hex lookaround — and `ALLOWED_PHONE` goes from the unanchored `555[ .-]?01\d\d` to `\A(?:\+1[ .-]?)?(?:1[ .-])?(?:\(?\d{3}\)?[ .-]?)?555[ .-]?01\d\d\Z`, so a hit is admitted only when the whole of it is a NANP fiction number; the CHECKED and NOT CHECKED prose and three `ponytail:` ceilings (below). `packages/spine/tests/test_fictional_register.py` (+89 −8): #1 adds six fiction E.164 forms to `test_the_TELEPHONE_pattern_is_not_vacuous` (W2) and seven quiet forms to `test_the_TELEPHONE_pattern_does_not_cry_wolf` (W3), with both docstrings; #4 mirrors `pii.py`'s CHECKED and NOT CHECKED lists into the header; #5 moves `_VERBATIM_RECORD` from 1 row to 4 and its pin on the pins, `test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS`, from 1 digest to 4, in the same commit, with each new row's reason dated in the comment above the table. `packages/spine/tests/test_pii.py` (+80 −0, #1): W4 and W5, four detector tests. `packages/spine/tests/test_your_number_never_reaches_the_mind.py` (new, 174 lines, #1 and #3): W1, one database class and two end-to-end tests. `packages/spine/tests/test_lifecycle.py` (+9 −9) and `packages/spine/tests/test_send_worker.py` (+4 −4), #4: fixture values the widened scan refuses moved into unused `+1` 555-01xx fiction. `ARCHITECTURE_MAP.md` (+2 −1, #2): the new test module's line and the count 153 → 154 of `test*.py` files; on this landing's base git applied #2 cleanly at lines shifted by the ride-back pair, and `tools/archmap.py --check` is byte-equal at the head.
- **The three pins** (`research/FORK_SWEEP_RAW.md` line 447, `8a59780b…`; `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md` line 98, `7a8e1bad…`; `fix_plan.md` line 17788, `905a4377…`): each value occurs once in its file, each starts `+1555` with the next two digits not `01`, and main's `PHONE` finds none of the three as a hit (door 4782's §4; door 4783's §3). The `fix_plan.md` value is a byte-prefix of the `FORK_SWEEP_RAW.md` example (door 4783's §3). The records are not edited: `fix_plan.md` is append-only (THE_HANDOFF §2.3), and the founder refused redacting landed transcripts (ruling 6 of 2026-09-05). The three rows are the hand's, under rulings 64 and 89 on the bypass door's NO; the pin on the pins' own rule, as door 4783 quotes it: "a row is a ruling, and a ruling shows in the diff". Door 4783's A3(d): "that the three rows are the hand's under 64 and 89 on this NO, since the test says"; and "The digest line should name them so he can strike them (door 4751's A9)."
- **Why:** investigator 4744's G-1, re-measured by investigator 4748's plan and plan door 4751 (the plan, `exchange/session-prepared-2026-09-25/investigations/pii1-phone-guard-E164-PLAN-INV-4748/PLAN.md`, and door 4751's report, `exchange/session-prepared-2026-09-25/doors/pii1-phone-guard-PLAN-DOOR-4751/REPORT.md`, both on the records branch `claude/checkpoint-continuation-20260923` at `6cf04028`; not carried, below). The builder's account of what the unit now does: "The guard sees `+` followed by 8–15 unseparated digits, in every reader of `pii.py`." and "A telephone hit is admitted only when the whole hit is a NANP fiction number."
- **The control that shows it can fail — the refusal recorded first** (door 4783's A3(a): "the control at `985042b8` as the refusal recorded first"): the pii-lint row at #4, the cure without the pins, by the row's own command. Door 4782: "exit 1 · `Ran 31 tests in 31.364s` · `FAILED (failures=1)`. Only `test_every_telephone_number_is_in_the_fictional_register` fails." and "It names exactly `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md`, `fix_plan.md` and `research/FORK_SWEEP_RAW.md`, and no walled path." Door 4783 ran it too: "At `985042b8`, the pins reverted alone: `exit=1` · `Ran 31 tests in 31.054s` · `FAILED (failures=1)`". The builder's report carries it as its control (`exit=1 wall=28.5s`, `Ran 31 tests in 28.145s`).
- **Checks before and after:** door 4783's table of every consumer of the pattern and the rule, at `aec4670b` and at the tip, and its measurement: "What the tip admits and the base refused: none." — "0 of 1,500,000 and 0 of 3,240,000", over a seeded fuzz and an exhaustive grammar enumeration. Check 5 of `evals/check_landing.py` applies no `_VERBATIM_RECORD` pin (door 4783's A3(c): "that check 5 reads only `_COMMIT_TRAILER`, so the (path, digest) ceiling"), so the table's (path, digest) form, which is not line-bound, is closed at landing: "Check 5 applies no pin, so re-adding any of them anywhere, even on another line of the same file, is refused at landing." The template, console, prompt, corpus and pause guards apply no pin either (door 4751's §5; door 4783's §1 table). What the rule newly refuses at run time that `main` admitted is disclosed below as ceilings.
- **The doors on the landed bytes** (every product blob at #5 `954e5804` equals this landing's head except `ARCHITECTURE_MAP.md`, regenerated on the new base; the manifest is in the landing message):
  - *Plan:* door 4751 ("I made none of what I judge: not the plan, not its probes, not the finding it cures, not any witness. I spawned no agent."), on the plan against `aec4670b`: "Bypass answer: NO."; blocking findings "**None.**"; SAFE — on the records branch, as above.
  - *Ordinary:* door 4782 ("I made none of what I judge: not the plan (investigator 4748), not its door (4751), not the witnesses (maker 4758), not the build (maker 4768)."), on `954e5804`. Red first at #3 `e05e66e5`, W1 "exit 1 · `Ran 2 tests in 17.130s` · `FAILED (failures=2)`" and the pii-lint row "exit 1 · `Ran 31 tests in 28.940s` · `FAILED (failures=21)`"; at the tip W1 "exit 0 · `Ran 2 tests in 18.761s` · `OK`" and the row "exit 0 · `Ran 31 tests in 31.172s` · `OK`"; the witness maker's 21 sabotages re-applied: "Every row reddens the witness the maker named, and the builder's table is reproduced."; over `main` at `85434a0e`: "So the cure refuses nothing in part 15's twelve files."; blocking findings "**None.**"; SAFE — `evidence/doors/pii1-e164-2026-10-01/DOOR-4782.md`.
  - *Bypass:* door 4783 ("I made none of what I judge: not the plan, the witnesses, the build or the pins. I spawned no agent. I did not read door 4782's verdict."), on `954e5804`: "The bypass question, one line: NO." — "Nothing the guard checks is weakened or skipped, and nothing gains a bypass. The three pins exempt nothing a person could be harmed by."; blocking findings "**None.**"; SAFE — `evidence/doors/pii1-e164-2026-10-01/BYPASS-4783.md`.
- **Disclosed ceilings:**
  - *Still-blind spellings reach the model, at `main` as at the tip* (door 4782's A3, driven): "So a real number written in any still-blind spelling reaches the model through the intake and the SMS inbound. That is true at the tip and at main alike, since the detector table is identical." Among them the `00` international prefix, `+33 6 …` and an eleven-digit run starting 1. "Cure: F-2 (the `00` and eleven-digit band) is the founder's; normalising non-ASCII separators, `+ ` and `%2B` before the scan would be a later unit."
  - *The hex look-behind is witnessed at pattern level only* (the `ponytail:` in `pii.py`; door 4782's A6; door 4783's A2, "The disclosed look-behind ceiling (`pii.py:97-102`) has a cheap cure.").
  - *A one-digit country code has no witness* (door 4782's A1, "The `+1` in the admission rule has no witness against a one-digit country code."; door 4783's A1, "One widening of the admission rule has no runnable witness."). Owed: one later witness unit, one assembled subtest on W5's refused side.
  - *Over-refusals, fail-safe:* the new branch's non-numbers (a base64 digest, semver build metadata, `x+NNNNNNNN`, signed quantities, form bodies) and two spellings of fiction, classes (iv) and (v), each named by a `ponytail:` in `pii.py` with its upgrade.
  - *Migration 0111's POSIX copy is now narrower than `pii.py`* (door 4783's A5): its header, "The regexes are `packages/spine/pii.py`'s, translated to POSIX", stands in an immutable migration, and "It lacks the E.164 alternative."
  - *The records copy tool refuses more* (door 4783's A4): "C's `copy-report.py` will refuse more than before." — "That fails safe, not by leaking; the records hand should expect it." Measured at this landing: at this head the tool refused three of this unit's own sources (the plan, door 4751's report and maker 4758's report), each for masked or fiction phone shapes the tip's guard refuses; they are not carried (the landing message names them).
  - *Not established:* the comment above `_VERBATIM_RECORD` says "so none is an assignable number"; door 4783: "NANPA's assignment status of area code 555 and of 555 line numbers (no network)." and "What is established: none of the three is in the fiction register, and each is refused by every runtime guard and by check 5." Door 4782 likewise ("I verified the `+1555` prefix only").
- **Revert:** the unit whole, newest first: `git revert` of the landed #5, #4, #3, #2, #1. Reverting the pins alone (#5) re-reddens the tree scan on the three records — the control above. Reverting the cure alone (#4) is not a path: door 4782 reverse-applied it at the tip, "So reverting the cure alone turns its own witnesses red.", and its A2: "so the unit reverts whole, newest first". Door 4783's order, "The revert order is the pins with or after the cure, never alone." No migration and no data. No reversal has been run.
- **Digest:** the next digest after the landing; it names the three `_VERBATIM_RECORD` rows so that he can strike any (door 4751's A9; door 4783's A3(d)).

*Unnumbered preparation note, 2026-10-03 — DL1 integration, not landed.* The exact carried delivery receipt model and matrix witnesses differ from f05, with their existing maker/review history retained. No existing landing checker, gate implementation, instrument-binding source or registered authority was moved. This is no new numbered register entry and no status/E* promotion. The six qualified report copies and source carry remain subject to D/root checking, actual permitted runtime and candidate CI. G-A3 remains RED/UNMEASURED with its twelve authoritative conditions absent.


## DL1 observed local evidence — 2026-10-02T23:32:33.266312+00:00 — ordinary no-instrument note

B is the integration maker; D/root independently reviewed source/copies and observed results. Requested GPT-6.1 Sol High; served telemetry unavailable. T0 ordinary records, off cliff, under the bounded Q37/R237 delivery-receipt release. Earlier no-current-runtime statements remain historical and are superseded only at the following observed scope.

The unchanged source candidate is 9f281a1aa1f772477c9db5a9b3917b7c89bd40c3, tree fcaedfeccfedf8272918861331b9e869dc361dcd, based on f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. delivery_receipt_model.py remains 5923 bytes / e9a046e450cc174262b6880b1d840929b84a67c4652f43c5aaa4e720e4149bff; test_delivery_receipt_matrix.py remains 51143 / 9894057e978d4623f34337d9b4cc93af08bc364fddd97d6d53c53a95675ecd52. All six approved historical report copies remain byte-identical to the prior INTEGRATION identities.

Observed once at the reviewed local Python 3.14 scope: whole matrix 16 tests, tenancy 11, suite-integrity 6, capability-ledger 3 and archmap 13, each native 0 / OK: 49 tests total. archmap --check and stranger.check_source separately exited 0. CI still uses Python 3.12 and was not run on this candidate. The suite-integrity selection imported/collected 154 modules; their other test bodies did not run. Capability-ledger success does not re-accept historical GREEN rows. One Starlette deprecation warning was observed; no installation or dependency change occurred.

The two owned DB child runs ended and exact container 4805 was absent after each. No final port, volume or all-descendant closure is established. Tenancy exercised an existing temporary non-superuser fixture; matrix used the fixture owner. These facts establish neither production RLS/authentication nor a real provider.

Evidence on record branch claude/checkpoint-continuation-20260923, beneath exchange/session-prepared-2026-09-25/:

- makers/CODEX-DL1-MATRIX-TENANCY-RUNTIME-2026-10-03.md: 13672 / 3adcc7d0bdb103812f4980a172f8dae1e91d33225f9d5daa5824d08c7c9a36a2.
- makers/CODEX-DL1-FIVE-NONDB-CHECKS-2026-10-03.md: 10082 / b1aaf0e61a551becc08316d409e446aee6a9219791e269be293c77d337d705cb.
- makers/CODEX-DL1-THREE-REQUALIFIED-CHECKS-2026-10-03.md: 13111 / 65cdf8be04f66a2f27743d146e2aaae0f66714d81020f9c0677a91c452712745.
- doors/CODEX-DL1-OBSERVED-RUNTIME-DOOR-2026-10-03.md: 21142 / 0e0c137951487aa5ff85ca59b3725d39c6f7914b34be86fca1272dd88533162d, PASS only for its captured selections.
- Raw capture homes captures/dl1-nondb-2026-10-03/, captures/dl1-db-2026-10-03/ and captures/dl1-requalified-2026-10-03/ preserve their original bytes. Their PRESERVATION manifest SHA256s respectively are 02b81e62d85d35cbc8e2e97d306488feb050ad44540349758c101859df19130f, 371c4d79dc8c457fc393b6e7277d87ed9a15726b48dee9ecfbdf7b634e827127 and 2e11462272f407690ebb902a9e54d11e010456c5c7ebee825151e74a24738949. Raw captures and account locators are not copied here.

NAMED_CONDITIONS=() and G-A3 RED/UNMEASURED remain. No authoritative conditions, E* list, floor, proof/register/ledger/binding or Phase 1 acceptance is invented. Q39/R239 is saved/asked and unanswered: 44 specially held public inputs still need founder release for the unchanged combined fictional-register/PII reader and normal public CI. No narrower substitute, exception or CI trigger is selected. Final landing gate, PR, merge and candidate CI remain open; no full DL1/G-A3/floor/GREEN/landing verdict follows. This exact nine-file ordinary-record checkpoint completes custody only, with its eventual commit identity reported separately in the maker handback.

No checker, gate, workflow, bound file, numbered register entry or instrument moved in this record append. The carried delivery-receipt test/model changes remain explicitly disclosed by the source-candidate identities above.

## 32 (provisional) · 2026-10-12 — the migration lint admits 0129's reviewed replacement of `spine.harden_graph_ri()`, and its ALWAYS anchor moves 106 → 107 (HARDENER-1; ruling 235; rulings 64 and 89)

*Written by maker 5081 inside its branch `claude/hardener1-5081` under ruling 235 ("The maker writes them inside the landing branch"). The number 32 is provisional: the hand assigns it at integration, as it does migration 0129's. The commits are this branch's, off `main` at `a2eed0dfb`: `79341b132` (the witness, red), `8dc005ba9` (migration 0129), `f79eb9f79` (this checker change), `ea8c6695a` (the map regenerated), and the commit that appends this entry.*

- **What changed:** `packages/spine/tests/test_migrations.py` (+32 −1, `f79eb9f79`), two things and nothing else.
  - `ALLOWED_WEAKENINGS` gains one key. Before, the dict closed on `"0109": ["CREATE OR REPLACE FUNCTION"],` with no `"0129"` key. After, it closes on `"0129": ["CREATE OR REPLACE FUNCTION"],`, in 0009's shape, under a comment naming HARDENER-1, investigator 5076's report, the suite witness that re-witnesses the replacement, and the collision below.
  - The `ENABLE ALWAYS TRIGGER` anchor in `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING` moves `106` → `107`, dated in the three places its own message names (the assertion's comment, the docstring, `_WEAKENING`'s note). Re-counted with the test's own `strip_comments` and regex: 129 migrations give 107 and the 128 without 0129 give 106; 0129 alone gives 1, the fifth dynamic `format('ALTER TABLE %I.%I ENABLE ALWAYS TRIGGER %I', …)` loop spelling (after 0034, 0035, 0046, 0047). `ENABLE ROW LEVEL SECURITY` stays 64 (0129 alone: 0).
- **Why:** HARDENER-1 (P2). Investigator 5076 (`exchange/session-2026-10-11-claude/INV-HARDENER-1-5076.md`, item 4) reproduced against a control that a stale temp `pg_trigger` in an owner's session left a new foreign key's two RI triggers at `O`, because the body 0047 left is SECURITY INVOKER with no pinned search_path and names its catalogs unqualified, and 0035's event trigger runs it as the DDL's own role. Migration 0129 is the cure in 0009's shape ("THE CURE IS IN THE BODY, NOT IN A GUARD"): 0047's loop row for row, every catalog and `format` `pg_catalog.`-qualified, `SET search_path = pg_catalog, pg_temp`, still SECURITY INVOKER. Its `CREATE OR REPLACE FUNCTION` is an enumerated L6 shape, so it cannot land without this key; it strengthens and weakens nothing.
- **The refusal, recorded first:** at `8dc005ba9` (the migration, without this change) `python3 -P -m unittest packages.spine.tests.test_migrations` exited 1, `Ran 10 tests in 0.598s`, `FAILED (failures=2)`: L6, "AssertionError: Lists differ: ['CREATE OR REPLACE FUNCTION'] != []" ("0129_the_hardener_names_its_catalogs.sql: L6 — weakening shape(s) not enumerated in ALLOWED_WEAKENINGS: ['CREATE OR REPLACE FUNCTION'] vs []"), and the anchor, "AssertionError: 107 != 106 : the ENABLE ALWAYS TRIGGER anchor moved." At `f79eb9f79`: exit 0, `Ran 10 tests in 0.507s`, `OK`.
- **The re-witness:** by behaviour, in the suite, not by a `db/apply_harness.py` `named=` probe. `packages/spine/tests/test_hardener_names_its_catalogs.py` (F1 a stale `pg_trigger` shadow beside a clean control, F2 a one-column `pg_class`, F3 a `public.<>` on `"char"` ahead of pg_catalog) was red on 0047's body (`FAILED (failures=3)`: F1 and F3 `['O', 'O'] != ['A', 'A']`, F2 `UndefinedColumn: column c.oid does not exist`) and green on 0129's (`Ran 3 tests in 31.791s`, `OK`). L6's own message asks for a harness probe; none is added by this unit, and that is a door's to ask for.
- **Collision:** the AC-10 unit (`claude/ac10-crash-5021`) adds its own `"0129"` key to the same dict, for its different 0129 (`0129_an_ambiguous_send_reconciles_or_resends.sql`). Whichever lands second re-keys its number, its key and its anchor re-count.
- **Disclosed ceilings:** qualification and the pin both cover the relation names, and while the pin holds no behaviour shows a missing qualifier: unqualifying the four catalogs with the pin kept left the witness green (`Ran 3 tests in 35.813s`, `OK`), a `ponytail:` in the witness's header. Dropping the pin with the qualifiers kept turned F3 red (`FAILED (failures=1)`) and F1 and F2 stayed green. An anchor is a count: it refuses a changed count, not a changed loop of the same count.
- **Revert:** with 0129, never alone — the unit whole, newest first: `git revert` of this entry's commit, `ea8c6695a`, `f79eb9f79`, `8dc005ba9`, `79341b132`. Reverting `f79eb9f79` alone while 0129 stands re-reddens `test_migrations` (the refusal above). No data moves: 0129 changes one function body and its comment. No reversal has been run.
- **Doors owed:** fresh, on this branch's tip: one ordinary door, and one 64(b) door charged only with the bypass question (does the key or the anchor move admit anything beyond 0129's replacement?). Neither has run.
- **Digest:** the next digest after the landing.

*Added 2026-10-12 at integration by maker 5092, in HARDENER-1's landing package, prepared in a fresh clone of `main` at `a2eed0dfb` for the hand to land. These are door 5086's A3 items. The lines above are unchanged.*

- **The doors (2026-10-12), on the branch tip `0a8bbce92`, answering "Doors owed" above:**
  - *Ordinary:* door 5085. Blocking findings "**None.**"; SAFE. Carried as `evidence/doors/hardener-1-2026-10-12/DOOR-HARDENER-1-a-5085.md`.
  - *Bypass (ruling 64(b)):* door 5086: "**The bypass question: NO.** The unit weakens no existing checker, skips none and gives none a bypass." Blocking findings "**None.**"; SAFE. Carried as `evidence/doors/hardener-1-2026-10-12/DOOR-HARDENER-1-b-5086.md`.
  - Neither door read the lines added here. The landing's other four files carry the tip's blobs unchanged.
- **The records, carried (2026-10-12):**
  - Investigator 5076's report is cited above at `exchange/session-2026-10-11-claude/INV-HARDENER-1-5076.md`. It lands as `evidence/makers/hardener-1-2026-10-12/INV-HARDENER-1-5076.md`.
  - Maker 5081's report lands as `evidence/makers/hardener-1-2026-10-12/M-HARDENER-1-5081-report.md`.
  - Each copy is byte-equal to the file the hand saved at that session path. The same session path is cited, unchanged, in 0129's header, in the witness's header and in the lint key's comment, which are the doored blobs. The carried copy is where a reader retrieves the report (rule 38).
- **The numbers (2026-10-12):**
  - 32 is the next free entry number on `main` at `a2eed0dfb`, whose last numbered entry is 31.
  - 0129 stays the migration number. `main`'s latest migration is `0128_the_reporter_is_asked.sql`, and HARDENER-1 is the first 0129 claimant to land. So the key `"0129"` and the anchor 107 stand as written.
  - The AC-10 unit, landing after, re-keys. Door 5086's A1: it renumbers to 0130, adds key `"0130"` and moves the anchor to 108.
- **Revert, in the landing's shape (2026-10-12):**
  - On `main` this unit is one commit. `scripts/land.sh` makes it from the porcelain, carrying the five files above and the four records. `git revert` of that one commit reverts the unit whole, as the revert line above requires: with 0129, never alone.
  - A landing's sha does not exist before its merge, so the maker-branch shas above are the ones this entry can name. The landed sha is the commit on `main` that adds `db/migrations/0129_the_hardener_names_its_catalogs.sql`: `git log --diff-filter=A --format=%H main -- db/migrations/0129_the_hardener_names_its_catalogs.sql`. It is recorded in the next digest after the landing and in the next entry that cites it.
  - No reversal has been run.

## 32 (provisional) · 2026-10-11 — AC-10's reconcile moves four checkers with migration 0129: the weakening allowlist declares 0129, the delivery-receipt matrix reads 0129's law and its model gains the three edges, journey 3's ⑤ is re-bound to the new law, and journey 3's stranger-source digest is re-bound (maker 5021, branch `claude/ac10-crash-5021`; rulings 64, 89, 123 and 235)

*Written by the maker inside its branch under ruling 235. The number is provisional; the hand renumbers at landing. Nothing here has been doored.*

*Numbered **33** at landing (2026-10-13, the hand's assignment; round 7): HARDENER-1 is entry 32 on `main`. This entry was written as 32 in rounds 1–6. From this line on, its eight `### 32 · round N` sub-headings and its two in-text mentions ("Appended to entry 32" in round 2, "entry 32's round-2 `Digest:`" in round 3) are read as 33. Those lines are unchanged.*

- **What changed, and why.** Migration 0129 replaces `spine.delivery_moves_are_lawful()` with 0089's body plus three edges out of `outcome_ambiguous` (`→ gateway_accepted`, `→ dispatched`, `→ queued`): the reconcile and the resend of ARCHITECTURE.md §5.6/B-14, run by `notify/send.py::reconcile_ambiguous` in the beat's dispatch organ (`worker.py::_dispatch`). Four checkers pinned 0089's edge set exactly, and each would refuse the cure:
  1. `packages/spine/tests/test_migrations.py` — `ALLOWED_WEAKENINGS` gains one key and its authorization comment (+23 lines: twenty-two of comment, one the key). Before: no `"0129"` key. After: `"0129": ["CREATE OR REPLACE FUNCTION"],`. **The refusal recorded first** (the module run before the key, 2026-10-11, worker 5021): `AssertionError: Lists differ: ['CREATE OR REPLACE FUNCTION'] != []` … `0129_an_ambiguous_send_reconciles_or_resends.sql: L6 — weakening shape(s) not enumerated in ALLOWED_WEAKENINGS: ['CREATE OR REPLACE FUNCTION'] vs [].` — `Ran 10 tests in 0.454s` / `FAILED (failures=1)`. After the key: `Ran 10 tests in 0.453s` / `OK`. The comment cites no `named=` probe: none exists for 0129 in `db/apply_harness.py`, and that live re-witness is OWED (the maker's brief did not admit running db-apply).
  2. `packages/spine/tests/test_delivery_receipt_matrix.py` — the law the pair walk compares against the live store. Before: `LAW = db_util.REPO / "db" / "migrations" / "0089_the_accept_moment_stops_moving.sql"`. After: `LAW = db_util.REPO / "db" / "migrations" / "0129_an_ambiguous_send_reconciles_or_resends.sql"`, with four comment lines above it. The assertion it feeds is unchanged byte for byte: `self.assertEqual(live.strip(), body.strip(), "the store runs a move law that is not 0089's text")`.
  3. `packages/spine/tests/delivery_receipt_model.py` — `STORE_EDGES` gains `("outcome_ambiguous", "gateway_accepted")`, `("outcome_ambiguous", "dispatched")` and `("outcome_ambiguous", "queued")`; its comment line `#: Every (from, to) a delivery row may walk, as 0089's trigger lists them.` becomes `#: Every (from, to) a delivery row may walk, as the trigger lists them:` followed by four lines that name the two migrations and keep the identity-clause sentence. Nothing else in the model moves: `expected()` still refuses every receipt word on an `outcome_ambiguous` row, and `upward()` and `RUNG` are untouched, so no edge into a rung from ambiguity is a coercion the walk would count (the store and the model now agree on it).
  4. `packages/spine/tests/test_journey_3_recipient_guided.py` — ⑤. Before, verbatim:
     `cur.execute("UPDATE spine.delivery_projections SET state = 'queued' " "WHERE tenant_id = %s AND notice_id = %s " "AND recipient_ref = %s", (T1, notice, TAM))` under `assertRaises(psycopg.errors.RaiseException)`, then `self.assertIn("may not move outcome_ambiguous → queued", str(edge.exception))`.
     After, verbatim: `self.assertEqual(self._rows(notice)[TAM], ("outcome_ambiguous", "the transport died after the bytes left"), "Tam's ambiguous row moved inside the window")`; a count of `delivery.resent_on_ambiguity` staged for the card asserted `0` ("Tam was resent inside the window"); and `cur.execute("UPDATE spine.delivery_projections SET state = " "'carrier_delivered' WHERE tenant_id = %s AND " "notice_id = %s AND recipient_ref = %s AND " "channel = 'sms'", (T1, notice, TAM))` under `assertRaises(psycopg.errors.RaiseException)`, then `self.assertIn("may not move outcome_ambiguous → carrier_delivered", str(edge.exception))`. Prose moved with it: ⑤'s table row; a dated CORRECTION paragraph appended after THE DISCLOSURE PIN (whose own sentence, "The day a cure lands, ④ must move with it.", is kept: ④ does not move, because Tam is still inside the window); a dated correction appended to the "reconcile of an ambiguous send" bullet; and the sabotage list's ⑤ line keeps its record and says the re-bound assertions are not yet re-sabotaged.
  5. `tools/stranger_sources.json` — journey 3's digest. Before: `6a16e7bf691cbac6b291f421f005abd085a5b1a404a487c6865d25d49f2285e5`. After: `7c60ec2639b57bd38edc1e76f89b40e3d3e62712ceeeb59c5bd1a5eec5ae40b5`, the edited file's own sha256. **The guard's refusal recorded first (ruling 123):** at 2026-10-11T13:47:28Z, with the edited journey and the old digest, `tools/stranger.py`'s `check_source()` raised `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_3_recipient_guided.py` (exit 1); after the re-binding it printed `PASS` (exit 0). `reviewed_base` is not changed.
- **What the maker did NOT run, and why.** The brief's module list did not include `test_delivery_receipt_matrix` or `test_journey_3_recipient_guided`, so items 2, 3 and 4 are UNRUN by the maker; their runs are owed before any door can judge them. `db/apply_harness.py` carries no 0129 probe (owed, above).
- **The control that shows the cure can fail:** six sabotages, each run against the witness it names and restored byte for byte, are in the maker's report (the window, the resend bound, the per-channel rung, the resend seal, the ended-notice guard, the resend edge in 0129), beside the red-first runs made before the reconcile existed (the beat witness red on its assertion; kill points 2–4 of the harness red on dropped rows).
- **Revert:** `git revert` of the commit carrying this entry reverts 0129, the reconcile, the beat's wiring, its witnesses and all five checker moves together; reverting the checker moves alone re-reddens `test_migrations` on 0129 (the refusal above) and refuses `check_source()`. No data is migrated; 0129 replaces one function and adds no column.
- **Doors owed:** an ordinary door and a bypass door (ruling 64's question — is any check weakened, skipped or given a bypass) on the branch tip, each by an agent that made none of it.
- **And one comment-only move, in the branch's third commit:** `packages/spine/tests/test_workorder.py`'s `test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row` gains nineteen comment lines carrying the race leg's whole sentence from the founder lane (via `exchange/FLOOR-ENUMERATIONS.md` §AC-10) and the reading investigator 4963 named: the port contract has no search, the lease is the pre-write search taken before any port is called, so a second race through `StubbedVendor` would add no signal. No assertion, statement or name in the test changes; its docstring is untouched.

### 32 · round 2 (2026-10-12, maker 5021) — the doors' findings answered, and every further checker move

*Appended to entry 32 (provisional; unlanded). The round's brief came from the hand after two doors read tip `09c46cbf5`. Door 5074 (ordinary), saved by the hand at `exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-5074.md` in its own worktree (not on this branch): "**Verdict: REFUSED, on one blocking finding.**" (B1: two overlapping reconcilers resend a row twice). Door 5075 (rulings 64(b) and 123), saved beside it as `DOOR-AC10-b-5075.md`: "NO" and "SAFE", "BLOCKING — **None.**", with advisories A1–A10 the hand took as design decisions.*

- **The count, defined (door 5075's A2).** Round 1 touched **six files, five of them checkers**: `test_migrations.py`, `test_delivery_receipt_matrix.py`, `delivery_receipt_model.py` (the data the matrix asserts with), `test_journey_3_recipient_guided.py` and `test_workorder.py` (comment only), and one binding, `tools/stranger_sources.json`. The heading's "four checkers pinned 0089's edge set" names moves 1–4 above, the four whose pins the cure moved; move 5 is the binding. Round 2 touches **ten existing files a checker is or reads**: seven checkers — `test_migrations.py`, `delivery_receipt_model.py`, `test_delivery_receipt_matrix.py` (comment only), `test_journey_3_recipient_guided.py`, `test_journey_4_maintainer_recovers.py` (docstring only), `test_send_worker.py` (docstring only) and the gate's `db/apply_harness.py` (probes added) — and three files a checker reads: `tools/stranger_sources.json` (two re-bindings), `web/src/console/lexicon.ts` and `design/console/DESIGN.md` (the lexicon guard's map and register). New in both rounds: `test_ac10_crash_replay.py`.
- **What the schema holds and what the code holds, said at the level of the guarantees (door 5075's A1, answered by the hand's decision that the wall stays in the schema; round 2 item 2).** HELD BY 0129, for the owner and `spine_app` alike: at most one resend per row, ever (its trigger reads `spine.event_staging` and `spine.events` for a seal naming the row); a resend only while its notice is `dispatching` or `notice_active` (read FOR SHARE); every resend carries its `delivery.resent_on_ambiguity` (the trigger stages it — a seal the writer stages after its move is invisible to that move's BEFORE trigger, and a writer may stage none); a reconcile only onto the row's own channel's accept rung. HELD BY THE CODE ALONE (`notify/send.py::reconcile_ambiguous`): the 15-minute window (it reads `updated_at`, which any writer may move); that a reconcile has provider evidence; and the compare-and-swap on the attempt and the clock read (B1's cure). CEILINGS: `attempt_count` stays resettable by any writer (the bound does not read it; a reset makes the seal's `attempt` number wrong, never the bound); the owner can delete an unfolded staged seal, which re-opens one resend until the next fold.
- **CORRECTION 2026-10-12 (round 3; door 5075's round-2 B1; door 5074's round-2 A7), to the HELD and CEILINGS sentences just above:** as first built they overstated. `spine_app` holds UPDATE on `spine.event_staging` (0116) and the owner also DELETE, and nothing guarded this literal there (0127's `eh_staging_guard` covers only its own), so a writer could rewrite the staged seal's `literal` or `delivery_id`, or the owner delete it — folded or not, so "unfolded" was too narrow — between two resends, and the second was admitted unsealed. Since round 3, 0129's `resend_seal_immutable` and `resend_seal_no_truncate` keep a staged `delivery.resent_on_ambiguity`: the `folded` false → true flip is the ONE write admitted; every other UPDATE, a DELETE and a TRUNCATE while one is staged are refused by name. The ceilings that remain: `attempt_count` resettable (round 3 item 2 keeps the loop and the task honest about it); a forged seal INSERTed by a writer, which can only block a lawful resend, never admit a second; and a superuser.
- **CORRECTION 2026-10-12 (round 4; door 5075's round-3 A1), to 0129's "A folded seal is also in `spine.events`":** true for the fold's own flip, false for a writer's — `spine_app` can flip `folded` to true before the fold, the fold (`AND folded = false`) then skips the seal and it never reaches `spine.events`, while the once-bound still holds (door 5075 measured the second resend still REFUSED). The general gap, the staging area writable by the app role until the fold (older than this unit; 0127 admits the same flip), is docketed STAGING-1, outside AC-10.
- **CORRECTION 2026-10-12 (round 4; door 5075's round-3 A2), to the CEILINGS' "and a superuser":** read "the table owner or a superuser" — any table owner may `ALTER TABLE … DISABLE TRIGGER`, and the TRUNCATE guard reads the table under the invoker's FORCE RLS (0002:166-167), so a non-superuser owner with another tenant set could TRUNCATE while a seal is staged (door 5075 measured it ADMITTED). In this tree the owner is the superuser: measured, `spine.event_staging` owned by `postgres`, `rolsuper` true.
- **CORRECTION 2026-10-12 (round 4; door 5075's round-3 A4, door 5074's round-3 A-new-1), to "every other UPDATE, a DELETE and a TRUNCATE … refused by name" and to the allowlist comment's "LIVE in db/apply_harness.py as spine_app and as the owner":** witnessed where — the two rewrites refused by name LIVE in the harness as both roles; the owner's DELETE refused by name LIVE; the TRUNCATE witnessed in `test_ac10_crash_replay`'s `test_the_SCHEMA…` for the owner (the harness cannot: 0127's truncate guard fires first under its own name); `spine_app`'s DELETE refused by 0116's missing grant (42501), not by the guard.
- **Every changed assertion, round 2, verbatim before and after:**
  1. `test_migrations.py` — the ALWAYS anchor: before `for s in stripped), 106,`, after `for s in stripped), 107,`, with dated re-measure notes in the docstring and above the assertion (refusal recorded first: `AssertionError: 107 != 106 : the ENABLE ALWAYS TRIGGER anchor moved.` — `Ran 10 tests in 0.470s` / `FAILED (failures=2)`, the second failure being the counting tripwire on a plpgsql `SELECT … INTO`, cured in the migration by a row variable, not in the checker). `ALLOWED_WEAKENINGS["0129"]`: before `["CREATE OR REPLACE FUNCTION"]`, after `["CREATE OR REPLACE FUNCTION", "DROP CONSTRAINT"]`, its authorization comment re-written to the round-2 shape and citing the live probes. `KNOWN_WIDENINGS` gains `("0129", "spine.restore_reach_tasks.reason", "0094", ("outcome_unknown",))` (refusal recorded first: `Lists differ: ['CREATE OR REPLACE FUNCTION', 'DROP CONSTRAINT'] != ['CREATE OR REPLACE FUNCTION']` and "the widening SET moved" — `Ran 10 tests in 0.563s` / `FAILED (failures=2)`; after: `Ran 10 tests in 0.434s` / `OK`).
  2. `delivery_receipt_model.py` — `store_move` gains, after the edge check, `if CHANNEL_EDGES.get((frm, to), channel) != channel: return "edge"`, and `CHANNEL_EDGES = {("outcome_ambiguous", "gateway_accepted"): "sms", ("outcome_ambiguous", "dispatched"): "email"}` (refusal recorded first: the pair walk refused `(channel='sms', pair=('outcome_ambiguous', 'dispatched'))` and `(channel='email', pair=('outcome_ambiguous', 'gateway_accepted'))` — `Ran 16 tests in 56.141s` / `FAILED (failures=2)`; after: `Ran 16 tests in 67.883s` / `OK`). `test_delivery_receipt_matrix.py`: two comment lines above `LAW`; no assertion moves.
  3. `test_journey_3_recipient_guided.py` — ⑤ gains, after the seal count: `self.assertEqual(cur.fetchone()[0], 1, "Tam was sent again inside the window")` over `SELECT attempt_count … AND channel = 'sms'`; nothing removed. Its bite, measured (round 2 item 7): the window removed → red at ④ (`3 != 2`, an `outcome_unknown` task opens); with the exhausted predicate also off → red at ⑤'s seal count (`1 != 0 : Tam was resent inside the window`); the seal removed alone → green (nothing is resent inside the window); both → red at ④, and with the predicate off at ⑤'s new pin (`2 != 1 : Tam was sent again inside the window`).
  4. `test_journey_4_maintainer_recovers.py` and `test_send_worker.py` — dated docstring corrections only; no assertion moves.
  5. `db/apply_harness.py` — new probes only (round 2 item 8), every one `named=`: `no such edge` ×3, `may still be served`, `already resent on ambiguity once`; the run: `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
  6. `tools/stranger_sources.json` — two re-bindings under ruling 123, each with the guard's refusal recorded first: journey 4 at 2026-10-12T00:46:06Z, `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_4_maintainer_recovers.py`, digest `0856af7b…6618` → `32dd9a5c…25fe`; journey 3 at 2026-10-12T00:51:23Z, `Refused: … test_journey_3_recipient_guided.py`, digest `7c60ec26…40b5` → `b1687606…4adb`; `PASS` after each. `reviewed_base` unmoved (door 5075 found no instrument reads it and three precedents left it).
  7. The lexicon guard (`test_console_lexicon.py`, unchanged): its refusal recorded first (`Lists differ: [] != ['reason:outcome_unknown']`; A20 "Missing anchor: 'TOTAL over 119 words'" — `Ran 17 tests in 0.539s` / `FAILED (failures=2)`), met by `lexicon.ts` (`'reason:outcome_unknown': null`, the hand's DRAFT sentence in its note) and DESIGN.md §11-A35's list and §11-A20's derived counts (118 → 119, reason 3 → 4, 123 → 124 in all, 92 → 93 still wait); after: `Ran 17 tests in 0.503s` / `OK`. The console renders the word raw until he seats a sentence (SR-5; ruling 147).
- **The reds of round 2's product work** are in each commit's message (items 1–5, 7), with the sabotages that show each new guard can fail.
- **Revert:** this branch is unlanded; at landing, the landed sha whole. On the branch, newest first, the harness commit included: `git revert 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea` (and the commit carrying this section, first). Reverting any one checker move alone re-reddens the guard whose refusal is recorded above. No data migrates: 0129 replaces a function, adds one function and trigger, and re-states one CHECK.
- **Digest:** the next digest after the landing names, so that he can strike any: the two schema-held guarantees and the one code-held window (above); PS-104 (`SEND_UNKNOWN_SECONDS = 60`) and PS-105 (`RESENDS_ON_AMBIGUITY = 1`), both PROVISIONAL; the word `outcome_unknown` and its DRAFT sentence, for SR-5 seating; the journey 3 and journey 4 re-bindings (ruling 123); the ALWAYS anchor 106 → 107.
- **Digest, CORRECTION 2026-10-12 (round 3):** "the two schema-held guarantees" above did not hold against a writer who tampered with the staged seal; the digest must say so, and say that since round 3 the staged seal is kept by `resend_seal_immutable` (the `folded` flip its one admitted write), and add the ALWAYS anchor's second move, 107 → 109.
- **Doors owed:** an ordinary door and a bypass door (rulings 64(b) and 123) on round 2's tip, each by an agent that made none of it — the re-bindings of journeys 3 and 4 included.
- **Revert, corrected (2026-10-12, after the section above was committed):** two commits followed it — `c090188ef` (the harness's follow-up: the window passes for every row; a failed trial reads FAILED) and the commit carrying this line. The revert is every commit in `a2eed0dfb..` the branch tip, newest first, the harness commit `1e2ff22ea` last; the maker's report carries the full line.

### 32 · round 3 (2026-10-12, maker 5021) — part 1: the record corrected

- **The count, corrected (door 5074's round-2 A1).** Under the definition "existing files a checker is or reads", `ARCHITECTURE_MAP.md` belongs in both counts: `packages/spine/tests/test_archmap.py` reads it (`MAP = REPO / "ARCHITECTURE_MAP.md"`) and both rounds regenerated it. So round 1 touched **seven** such files (six checkers and bound files as listed, plus the map) and round 2 **eleven** (the ten listed, plus the map). The map is generated (`tools/archmap.py`), never hand-edited, and each change to it is the regeneration `archmap --check` demands.
- **Which red shape belongs to which commit (door 5074's round-2 A8).** The two code-guard witnesses of round 2's item 1 went red, at `f7b23a085` — before 0129's resend trigger existed — on their counts: `Tuples differ: (2, 0) != (0, 2)` (two reconcilers) and `2 != 0 : {… 'resent': 2 …}` (the ended notice). From `60f34bc55` onward the trigger refuses the same bad resend, so the same sabotages redden those witnesses on the schema's refusal escaping the reconcile loop (door 5074 measured `RaiseException(… already resent on ambiguity once …)` and `RaiseException(… its notice is expired …)`), and since round 3's item 2 (`62a2cfdf9`) the loop counts that refusal `refused` instead of escaping, so the restored exact assertions of round 3's item 3 redden on the counts again (`… 'refused': 2} != {… 'ended': 2 …}`). All three shapes are reds of the same guards; the commit names which.
- **0129's rename list (door 5075's round-2 A1):** a dated correction in 0129's header adds journey 4 (a renumber forces two ruling-123 re-bindings) and the other files that name the number.

### 32 · round 3 (2026-10-12, maker 5021) — part 2: the round-3 note (ruling 235; rulings 64 and 89)

*The round's brief came from the hand after both round-2 doors read tip `e4717859e`. Door 5075 (rulings 64(b) and 123), saved by the hand at `exchange/session-2026-10-11-claude/floors/DOOR-AC10-b-r2-5075.md` in its own worktree: "Journey 4 re-binding … **NO**", "Journey 3 re-binding … **NO**", and "**B1. The resend guarantees 0129 claims for `spine_app` have an undisclosed bypass through `spine.event_staging`.**", ending "REFUSED". Door 5074 (ordinary), saved as `DOOR-AC10-a-r2-5074.md`: "**Verdict: SAFE.**", "BLOCKING — **None.**", eight advisories.*

- **Every changed assertion of an existing checker, round 3, verbatim before and after, each refusal recorded first:**
  1. `packages/spine/tests/test_migrations.py` — the ALWAYS anchor: before `for s in stripped), 107,`, after `for s in stripped), 109,`, with dated re-measure notes in the `_WEAKENING` note, the test's docstring and above the assertion (0129's `resend_seal_immutable` and `resend_seal_no_truncate`). The refusal, recorded first: `AssertionError: 109 != 107 : the ENABLE ALWAYS TRIGGER anchor moved.` — `Ran 10 tests in 0.447s` / `FAILED (failures=1)`; after: `Ran 10 tests in 0.434s` / `OK`. The 0129 allowlist comment gains a dated correction citing named="resend_seal_immutable"; `ALLOWED_WEAKENINGS["0129"]` and `KNOWN_WIDENINGS` are unchanged (a new function and triggers add no L6 shape).
  2. `db/apply_harness.py` — probes added, none removed: the staged seal's `literal` and `delivery_id` rewritten, each refused `named="resend_seal_immutable"` as `spine_app` and as the owner; the owner's DELETE refused by the same name; the fold's `folded` false → true flip admitted (`RETURNING folded` = `t`). One reorder: the lawful resend under a live notice now runs before the refusal under the `approved` notice, as the comment says.
     *(recorded 2026-10-12, round 4; door 5075's round-3 A3 — the red these probes lacked)* `b53f41209`'s `db/apply_harness.py` over the `e4717859e` schema (`python3 -I -B`, container `spine-scratch-pg-5021`): exit 1 after 39 s, its first line `✗ expected refusal but succeeded (as spine_app):`, the statement beginning `BEGIN; UPDATE spine.notices SET state = 'dispatching'` — the first tamper probe, admitted with no guard to refuse it.
  3. No other existing checker moved in round 3.
  4. *(CORRECTION 2026-10-12, round 4; door 5075's round-3 A6)* — under the register's own definition ("existing files a checker is or reads", which round 3's part 1 applied to rounds 1 and 2), round 3 touched **three** existing such files: `packages/spine/tests/test_migrations.py` (+26/−1), `db/apply_harness.py` (+49/−10) and `ARCHITECTURE_MAP.md` (+2/−2, the regeneration `tools/archmap.py` demands, read by `test_archmap.py`). "No other existing checker moved" above counted the first two and left out the map.
- **The new module's own changes, for the doors (it is new on `main`, so ruling 64's register does not strictly cover it — door 5075's A3):** `test_the_SCHEMA_holds_the_once_the_live_notice_and_the_rung` gains the tampering chain (`_tamper`): for the owner and `spine_app`, the seal's literal rewritten and its `delivery_id` rewritten, and for the owner the seal deleted and the table truncated — each must be refused by `resend_seal_immutable`, and the second resend after it still refused "already resent on ambiguity once". New witness `test_a_REFUSED_row_neither_stops_the_loop_nor_loses_its_human`. The two round-2 loosenings restored to exact counts against a residue baseline: the ended witness, before `assertEqual(out["resent"], 0, out)`, after `assertEqual({k: out[k] - base[k] for k in out}, {**dict.fromkeys(out, 0), "ended": 2}, (base, out))`; the bound, before `assertEqual(again["resent"], 0, again)` and `assertGreaterEqual(again["exhausted"], 2, again)`, after the same exact form with `"exhausted": 2`. `UNKNOWN` reads `send_mod.SEND_UNKNOWN_SECONDS`.
- **Every red of round 3** (each in its commit's message too):
  - item 1 (`d8b770aaf`), on `e4717859e`: `Ran 1 test in 18.630s` / `FAILED (failures=5)` — each tamper `ADMITTED (rowcount 1)`; sabotage, the guard's row refusal off → the tampers admitted again.
  - *(recorded 2026-10-12, round 4; door 5075's round-3 A3)* the red above predates the TRUNCATE leg. Reproduced with round 3's final witness (`b53f41209`'s `test_ac10_crash_replay.py`) over the `e4717859e` tree (worker 5021, an export with the walls excluded): `Ran 1 test in 17.119s` / `FAILED (failures=6)` — the five above, each `ADMITTED (rowcount 1)`, and the sixth `AssertionError: -1 is not an instance of <class 'str'> : owner: the staging table truncated ADMITTED (rowcount -1)`.
  - item 2 (`62a2cfdf9`), on `d8b770aaf`: `psycopg.errors.RaiseException: delivery …: it was already resent on ambiguity once …` — `Ran 1 test in 16.994s` / `FAILED (errors=1)`; sabotages: the per-row catch removed → the same; the seal leg of `_EXHAUSTED` removed → `Lists differ: [] != [('outcome_unknown', True)]`.
  - item 3 (`0ba336ede`), the restored assertions' bite: the in-transaction ended check removed → `… 'ended': 0, 'refused': 2} != {… 'ended': 2, 'refused': 0}`; the bound removed → `… 'exhausted': 0, … 'refused': 2} != {… 'exhausted': 2, … 'refused': 0}`.
- **The `Digest:` correction** is the dated line after entry 32's round-2 `Digest:` (round 3, item 1): the two schema-held guarantees did not hold against a tamperer until `resend_seal_immutable`; the ALWAYS anchor's second move, 107 → 109.
- **Revert (door 5075's A5, door 5074's A2), literal, newest first, the harness commit last** — the commit carrying this note first, then: `git revert 25056ee78 a87ec0add 0ba336ede 62a2cfdf9 d8b770aaf e4717859e c090188ef 8384c370b 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea`. (A commit cannot carry its own hash; the maker's report gives the line with this note's commit at its head.)
- **Doors owed:** door 5075's vantage first (rulings 64(b) and 123: the staged-seal guard and the tamper chain, the allowlist comment's correction, the anchor 107 → 109; no bound file moved in round 3), then door 5074's (ordinary), each by an agent that made none of it.

### 32 · round 4 (2026-10-12, maker 5021) — part 1: the code and checker moves

- **Item 6 (door 5074's round-3 A-new-2), `notify/send.py::reconcile_ambiguous`'s per-row catch.** Before: `except RaiseException:` → `counts["refused"] += 1` (any trigger refusal on the reconcile path counted, nothing said). After: `except RaiseException as exc:` → `said = exc.diag.message_primary or ""`; `if not any(word in said for word in _RESEND_REFUSALS): raise`; `_LOG.warning("reconcile: the schema refused the resend of delivery %s: %s", delivery_id, said)`; `counts["refused"] += 1` — `_RESEND_REFUSALS` being 0129's two sentences ("already resent on ambiguity once", "may still be served"), matched by phrase because a plpgsql RAISE carries no constraint name. New witness `test_a_REFUSAL_is_logged_by_its_row_and_a_FOREIGN_one_is_not_swallowed`, red first: `AssertionError: no logs of level WARNING or higher triggered on packages.spine.notify.send` (`Ran 1 test in 18.093s` / `FAILED (failures=1)`); green with the class (`Ran 11 tests in 19.021s` / `OK`). Sabotages: the log line removed → the same red; the narrowing removed → `AssertionError: RaiseException not raised` (0089's "fills once" swallowed).
  - CORRECTION 2026-10-12 (round 5; door 5075's round-4 A1), to "matched by phrase because a plpgsql RAISE carries no constraint name": true of 0129's two RAISEs as they were written (plain `RAISE EXCEPTION 'delivery %: …'`, sqlstate P0001, `diag.constraint_name` None), never of plpgsql — `RAISE … USING ERRCODE = '23514', CONSTRAINT = …` sets the name, as 0129's own seal guard `resend_seal_immutable` already did. And the phrase match was the wrong discriminator: door 5075 measured a foreign trigger whose sentence merely contained either phrase counted `refused` and logged as a resend refusal. Since round 5 the two RAISEs carry `delivery_resend_is_live` and `delivery_resend_is_once` and the catch matches the name (round 5, part 1 below).
- **Item 7 (door 5074's round-3 A-new-3 = door 5075's round-3 A5), `test_a_REFUSED_row_neither_stops_the_loop_nor_loses_its_human`.** Before: `self.assertGreaterEqual(out.get("refused", 0), 2, out)`. After: a residue baseline at the same clock before the witness's notices exist (`base = send_mod.reconcile_ambiguous(…, now=at)`; the final reconcile also `now=at`), and `self.assertEqual({k: out[k] - base[k] for k in out}, {**dict.fromkeys(out, 0), "refused": 2, "resent": 2}, (base, out))`. The red first is the hole the loose form left: with the refused count doubled (`counts["refused"] += 2`), the old assertion passed (`Ran 1 test in 17.632s` / `OK`); the exact form fails (`AssertionError: {… 'ended': 0, 'refused': 4} != {… 'ended': 0, 'refused': 2}` — `Ran 1 test in 17.680s` / `FAILED (failures=1)`). Green with the class: `Ran 11 tests in 19.175s` / `OK`.

### 32 · round 4 (2026-10-12, maker 5021) — part 2: the round-4 note (ruling 235; rulings 64 and 89)

*Both round-3 doors read tip `b53f41209`. Door 5075 (rulings 64(b)/89 and 123), saved by the hand at `exchange/session-2026-10-11-claude/floors/DOOR-AC10-b-r3-5075.md` in its own worktree: "**Verdict: SAFE.**", "RULING 123: not engaged (measured)", BLOCKING "**None.**", advisories A1–A6. Door 5074 (ordinary), saved as `DOOR-AC10-a-r3-5074.md`: "**Verdict: SAFE.**", BLOCKING "**None.**", advisories A-new-1 to A-new-3 (and its round-2 A5, unchanged, the founder's).*

- **What round 4 changed.** Items 1–5 are dated corrections, each appended directly after the sentence it corrects, with no line removed from this register or from 0129's header: the folded seal's place in `spine.events` (`45357fc1b`); "the table owner or a superuser" (`42ccc270f`, with this tree's owner measured `('postgres', True, True)` for owner, `rolsuper`, `rolbypassrls`); the two reds round 3 lacked, recorded beside their claims (`e2e4acb2d`); what is witnessed where (`fb29b002e`); round 3's own count, three existing files (`4bccfe221`). Item 6 is the product move (`3b84cbc87`), item 7 the one checker tightening (`acd983eb5`), both with before/after in part 1 above.
- **Every changed assertion of an existing checker in round 4:** none moves. `test_migrations.py` gains comment lines only (item 4's correction inside the 0129 authorization block); `db/apply_harness.py` does not move. The new module's changes are item 6's new witness and item 7's tightening, quoted before and after in part 1. Round 4's count under the register's definition: **one** existing file a checker is (`test_migrations.py`, comment only); `ARCHITECTURE_MAP.md` is unchanged in round 4.
- **Every red of round 4:**
  - item 3, reproduced: round 3's final witness over `e4717859e` — `Ran 1 test in 17.119s` / `FAILED (failures=6)`, the sixth `owner: the staging table truncated ADMITTED (rowcount -1)`; round 3's harness over the `e4717859e` schema — exit 1, `✗ expected refusal but succeeded (as spine_app):`.
  - item 6: `AssertionError: no logs of level WARNING or higher triggered on packages.spine.notify.send` (`Ran 1 test in 18.093s` / `FAILED (failures=1)`); sabotages, the log line removed → the same; the narrowing removed → `AssertionError: RaiseException not raised`.
  - item 7: the hole, `Ran 1 test in 17.632s` / `OK` under the old form with the count doubled; the exact form, `… 'refused': 4} != {… 'refused': 2}` / `FAILED (failures=1)`.
- **Revert, literal, newest first, the harness commit last** — the commit carrying this note first, then: `git revert acd983eb5 3b84cbc87 4bccfe221 fb29b002e e2e4acb2d 42ccc270f 45357fc1b b53f41209 25056ee78 a87ec0add 0ba336ede 62a2cfdf9 d8b770aaf e4717859e c090188ef 8384c370b 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea`. (A commit cannot carry its own hash; the maker's report gives the line with this note's commit at its head.)
- **Doors owed:** door 5075's vantage first, then door 5074's — record and delta only (`b53f41209..` the tip): the dated corrections against the sentences they correct, the two reds, the narrowed catch and its log line, and the exact count. No file bound in `tools/stranger_sources.json` moved; STAGING-1 is docketed outside AC-10.

### 32 · round 5 (2026-10-12, maker 5021) — part 1: the code and checker moves

- **Item 1 (door 5075's round-4 A1), 0129's two resend refusals carry names, and the catch matches the name** (`b55087eff`).
  - Checked first: the delivery-receipt matrix's `_law()` (`test_delivery_receipt_matrix.py:134`) reads only the first `AS $$ … $$;` body in 0129, which is `delivery_moves_are_lawful`; `git grep an_ambiguous_send_is_resent_once` finds the name only in 0129 and in `notify/send.py`, and in no checker. 0129 is not on `a2eed0dfb` (`git ls-tree --name-only a2eed0dfb db/migrations/ | grep -c 0129` gave `0`).
  - 0129: the two RAISEs in `spine.an_ambiguous_send_is_resent_once()` gain `USING ERRCODE = '23514', CONSTRAINT = 'delivery_resend_is_live'` (the notice that may no longer be served) and `… CONSTRAINT = 'delivery_resend_is_once'` (the second resend). The names are the resend trigger's own name, `delivery_resend_is_once_and_live`, split in two. Both sentences are unchanged. The header gains a dated (d) under the trigger's description.
  - `notify/send.py`, the refusal: the catch before was `except RaiseException as exc:` → `said = exc.diag.message_primary or ""` → `if not any(word in said for word in _RESEND_REFUSALS): raise`. It is now `except (CheckViolation, RaiseException) as exc:` → `if exc.diag.constraint_name in _RESEND_GUARDS:` → the round-4 WARNING and `counts["refused"] += 1`. `_RESEND_GUARDS = ("delivery_resend_is_live", "delivery_resend_is_once")` replaces `_RESEND_REFUSALS`, and its comment carries the dated correction.
  - New witness `test_a_FOREIGN_refusal_is_known_by_its_NAME_never_by_its_WORDS`: the door's own sabotage, kept. A temporary foreign BEFORE UPDATE trigger on `spine.delivery_projections`, inside a rolled-back transaction, raises a sentence holding either phrase, plainly or with 23514 and a foreign name (`ac10_foreign_guard`), four cases. Each case must be counted `refused_other` (exact, against a residue baseline), said at ERROR with each row's delivery id and the sentence, and leave both rows `("outcome_ambiguous", 1)`.
- **Item 2 (door 5074's round-4 A-r4-1), a foreign refusal is counted on its row and the loop goes on** (`b55087eff`).
  - `notify/send.py`, the refusal: before, any refusal not 0129's propagated out of the loop. Now it reaches the `else:` of the same catch: `_LOG.error("reconcile: a trigger not 0129's refused delivery %s, and the loop went on: %s", delivery_id, said)` and `counts["refused_other"] += 1`. The count key is new. The beat line carries it with no change to `worker.py`, because `_dispatch` reports the whole count dict under `reconcile` whenever any count is non-zero. A `ponytail:` comment names the ceiling (below, "what a human sees").
  - **The changed assertion of the existing witness, refusal first.** `test_a_REFUSAL_is_logged_by_its_row_and_a_FOREIGN_one_is_not_swallowed`, part (2).
    - The red, on `f2ae64dbd`'s code with the new form: `AssertionError: {'email': 'outcome_ambiguous', 'sms': 'outcome_ambiguous'} != {'sms': 'queued', 'email': 'queued'} : the person after the foreign refusal was never reached: RaiseException('delivery …: the provider receipt is what a carrier answer is matched against — it fills once and never moves …')`.
    - Before (round 4): `with self.assertRaises(RaiseException) as foreign: send_mod.reconcile_ambiguous(self.conn, tenant_id=T1, adapter=sms, email_adapter=email)` and then `self.assertIn("fills once", str(foreign.exception))`.
    - After: the setup is a residue baseline at `at` (the round-4 technique); the forged-receipt notice aged `WINDOW + 10 min`; and a later ambiguous person, aged `WINDOW + 1 min`. The reconcile runs at `at` inside `assertLogs(…, level="ERROR")`; a `psycopg.Error` it raises is kept as `out`. The assertions:
      - `{ch: state} == {"sms": "queued", "email": "queued"}` for the later person;
      - `{k: out[k] - base[k] for k in out} == {**dict.fromkeys(out, 0), "reconciled": 1, "refused_other": 1, "resent": 2}`;
      - an ERROR line carrying the forged row's delivery id and "fills once";
      - the forged row left `("outcome_ambiguous", "SM-forged-<its id>")`.
    - The docstring gains a dated correction paragraph. Part (1) is unchanged.
  - **The schema witness's two helpers** (`_as`, `_tamper`'s second-resend catch): `except psycopg.errors.RaiseException as exc:` → `except (CheckViolation, RaiseException) as exc:`. This is because 0129's two refusals are now sqlstate 23514. Every assertion on their sentences is unchanged.
- **Item 3 (door 5074's round-4 A-r4-2), `db/apply_harness.py`** (`9da80df3b`).
  - One new probe beside the owner's DELETE: `psql(resent + "DELETE FROM " + seal + "; ROLLBACK;", tenant=TENANT, user="spine_app", expect_fail=True, named="permission denied")`. The section's print line names it.
  - `test_migrations.py` gains comment lines only: a dated correction in the 0129 authorization block, saying the refusal is now LIVE in the harness.
  - Said plainly: `named="permission denied"` was already a live probe name in the harness, in three other probes. So `test_every_CITED_probe_name_is_a_LIVE_probe_name` would not, by itself, notice this probe's removal. The probe's own `named=` is what refuses a wrong refusal (the red below).

### 32 · round 5 (2026-10-12, maker 5021) — part 2: the round-5 note (ruling 235; rulings 64 and 89)

*Both round-4 doors read tip `f2ae64dbd`. The hand saved them in its own worktree.*
- *Door 5075 (rulings 64(b)/89 and 123), at `exchange/session-2026-10-11-claude/floors/DOOR-AC10-b-r4-5075.md`: "**Verdict: SAFE.**" (:5), BLOCKING "**None.**" (:105), "RULING 123: not engaged (measured)" (:122), advisory A1.*
- *Door 5074 (ordinary), at `DOOR-AC10-a-r4-5074.md`: "**Verdict: SAFE.**" (:5), BLOCKING "**None.**" (:127), advisories A-r4-1 and A-r4-2 (and its round-2 A5, unchanged, the founder's).*

- **What round 5 changed.**
  - Items 1 and 2 are one product move with its witnesses (`b55087eff`). They share the catch.
  - Item 3 is one harness probe and one comment correction (`9da80df3b`).
  - This note, the dated correction under round 4's item 6 above, and part 1 are the record.
- **Removed lines over the round, measured with `git diff --numstat f2ae64dbd..` the tip.**
  - This register: **0** removed.
  - 0129: **2** removed. The brief asked for 0, and it could not be kept with the brief's own cure. The two removed lines are the closing lines of the two RAISEs: `coalesce(notice.state, 'not visible to this writer');` and `'record', NEW.delivery_id;`. Each `;` had to move below its new `USING` clause, so each line is re-written without it. No header line is removed, and every other line of 0129 is unchanged.
- **Every changed assertion of an existing checker in round 5:**
  - The new module's part (2) and its two helper catches, quoted before and after in part 1 with the refusal first.
  - `test_migrations.py`: comment only.
  - `db/apply_harness.py`: one probe added, one print string widened, nothing removed from a probe.
  - No file bound in `tools/stranger_sources.json` moved.
  - Round 5's count under the register's definition: **two** existing checker files (`test_migrations.py` comment only, `db/apply_harness.py`), besides the new module.
- **Every red of round 5, verbatim.**
  - Items 1 and 2: the round-5 test module over `f2ae64dbd`'s code, the two witnesses only, gave `Ran 2 tests in 17.975s` / `FAILED (failures=3, errors=2)`.
    - The plain foreign trigger, each phrase: `AssertionError: {'rec[50 chars]': 0, 'raced': 0, 'ended': 0, 'refused': 2} != {'rec[50 chars]': 0, 'raced': 0, 'ended': 0, 'refused': 0, 'refused_other': 2}`. That is counted, not raised: the door's measurement.
    - The foreign trigger with 23514 and a name of its own, each phrase: `psycopg.errors.CheckViolation: a foreign guard: this write is refused, although the row may still be served by another wire` (and the same for the other phrase), which escaped the loop.
    - The "fills once" shape: the reach red quoted in part 1.
    - Green, the class: `Ran 12 tests in 19.371s` / `OK`.
  - Sabotages, each restored byte for byte:
    - (i) The phrase match restored in place of the name: `Ran 1 test in 19.499s` / `FAILED (failures=4)` — `{… 'refused': 2, 'refused_other': 0} != {… 'refused': 0, 'refused_other': 2}`.
    - (ii) 0129's `CONSTRAINT = 'delivery_resend_is_once'` removed: `test_a_REFUSED_row_neither_stops_the_loop_nor_loses_its_human` — `{… 'refused': 0, 'refused_other': 2} != {… 'refused': 2, 'refused_other': 0}`, `Ran 1 test in 19.541s` / `FAILED (failures=1)`.
    - (iii) The per-row catch for a foreign refusal removed (`raise` in the `else:`): `{'email': 'outcome_ambiguous', 'sms': 'outcome_ambiguous'} != {'sms': 'queued', 'email': 'queued'}`, `Ran 1 test in 19.344s` / `FAILED (failures=1)`. The later person is unreached again.
    - (iv) The ERROR line removed: `AssertionError: no logs of level ERROR or higher triggered on packages.spine.notify.send`, `Ran 1 test in 18.622s` / `FAILED (failures=1)`.
  - Item 3: the harness over a schema that grants `spine_app` DELETE on `spine.event_staging` (one GRANT appended to 0129 for the run, restored byte for byte) exited 1 with `✗ EMPTY WITNESS: refusal came from something other than 'permission denied' (as spine_app):` / `psql:<stdin>:2: ERROR:  resend_seal_immutable: a delivery.resent_on_ambiguity seal is what the once-bound reads — it is never deleted, and only its folded flag may move, false to true`. Green on the real schema: exit 0, `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
- **What a human sees for the foreign-refused row (the brief's question), measured.**
  - The measurement: the witness's own shape, with one probe line injected into a sabotage copy and restored, gave `PROBE ([], {'email': ('dispatched', True, 1), 'sms': ('outcome_ambiguous', True, 1)})`. That is no restore-reach task for that person. Their email row was reconciled onto its rung. Their sms row is still ambiguous, carrying the forged receipt, attempt 1.
  - `restore_reach._EXHAUSTED` does not depend on that row. It keys on `attempt_count > 1` or a resend seal, and the row has neither. It never reaches the resend: its lookup answers on every beat, so it takes the reconcile path and is refused there.
  - What a human sees is the ERROR line on every beat ("reconcile: a trigger not 0129's refused delivery <id>, and the loop went on: <the trigger's sentence>") and `refused_other` in the beat line's `reconcile`. No task opens from it.
  - If the person's other channel closed too, the refused row would still not count as closed, and no task would open: the tamper class (no product path writes a receipt onto an ambiguous row). It is named in a `ponytail:` comment at the catch, with its upgrade: the refused row counts as a closed channel. Not cured here.
- **Revert, literal, newest first, the harness commit last.** The commit carrying this note comes first, then: `git revert 9da80df3b b55087eff f2ae64dbd acd983eb5 3b84cbc87 4bccfe221 fb29b002e e2e4acb2d 42ccc270f 45357fc1b b53f41209 25056ee78 a87ec0add 0ba336ede 62a2cfdf9 d8b770aaf e4717859e c090188ef 8384c370b 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea`. A commit cannot carry its own hash; the maker's report gives the line with this note's commit at its head.
- **Doors owed:** door 5075's vantage first, then door 5074's — record and delta only (`f2ae64dbd..` the tip).
  - The name match and 0129's two names (and the two removed closing lines).
  - The foreign refusal counted at ERROR and the loop's reach.
  - The changed part (2) and the helper catches.
  - The harness probe and its red.
  - This note.

### 32 · round 6 (2026-10-13, maker 5021) — the re-key 0129 → 0130 (ruling 235; rulings 64, 89 and 123)

*Both round-5 doors read tip `b999170f4`. The hand saved them at `exchange/session-2026-10-11-claude/floors/`.*
- *Door 5075 (rulings 64(b)/89 and 123), `DOOR-AC10-b-r5-5075.md`: "**Verdict: SAFE.**" (:5), BLOCKING "**None.**" (:122), "RULING 123: not engaged (measured)" (:140), advisories A1–A3.*
- *Door 5074 (ordinary), `DOOR-AC10-a-r5-5074.md`: "**Verdict: SAFE.**" (:5), BLOCKING "**None.**" (:146), advisory A-r5-1 (and its round-2 A5, unchanged, the founder's).*

- **The number moved, and why (2026-10-13).** On 2026-10-12 `main` (`659efeedd`, #327, HARDENER-1) took migration 0129 (`0129_the_hardener_names_its_catalogs.sql`), its `ALLOWED_WEAKENINGS["0129"]`, the ALWAYS anchor 106 → 107, and register entry number 32.
  - AC-10's migration is re-keyed to **0130** by `40447c6ec`. Every "0129" in this entry's lines above that names AC-10's migration means 0130 in the tree from that commit on. Those lines are unchanged.
  - **The entry number:** 32 is HARDENER-1's on `main`, so the hand assigns this entry's number at landing, as its heading says ("provisional").
  - **A correction to main's HARDENER-1 entry:** it says AC-10 "renumbers to 0130, adds key "0130" and moves the anchor to 108" (door 5086's A1). Measured, the anchor is **110**: this unit adds three ALWAYS statements, not one.
- **Every byte the re-key moved, before → after** (`40447c6ec`, 16 files, +101/−70):
  1. **The file.** `git mv db/migrations/0129_an_ambiguous_send_reconciles_or_resends.sql db/migrations/0130_an_ambiguous_send_reconciles_or_resends.sql`. Inside it:
     - line 1: `-- 0129 — AN AMBIGUOUS SEND RECONCILES OR RESENDS ONCE …` → `-- 0130 — …`;
     - the self-record: `VALUES ('0129', '(computed by the apply harness at apply time)')` → `VALUES ('0130', …)`;
     - the `COMMENT ON COLUMN spine.restore_reach_tasks.reason` text: `(outcome_unknown — ruling 131 of 2026-09-30, 0129)` → `… 0130)`. This is catalog text, so it changes at runtime;
     - the two comments inside `delivery_moves_are_lawful`'s body: `-- 0129 (AC-10; §5.6/B-14): the resend; …` and `-- 0129: the reconcile, …` → `0130`. The matrix's `_law()` reads this body, but it parses only the RAISE sentences, and none of them moved;
     - a dated RE-KEYED paragraph added to the header (9 lines). The header paragraphs above it keep `0129` on lines 5, 7, 14, 22 and 23. Those lines describe the number as it then stood, and name the hardener's own 0129.
  2. **`packages/spine/tests/test_migrations.py`** (+38/−16), 15 occurrences re-keyed:
     - the key `"0129": ["CREATE OR REPLACE FUNCTION", "DROP CONSTRAINT"]` → `"0130": […]`;
     - every 0129 in the key's comment block;
     - the KNOWN_WIDENINGS row `("0129", "spine.restore_reach_tasks.reason", "0094", ("outcome_unknown",))` → `("0130", …)`;
     - the round-2 and round-3 re-measure notes in `_WEAKENING`'s note, in the docstring and at the assertion.
     - Added: a dated RE-KEYED comment in the key's block; a round-6 line in `_WEAKENING`'s note; a round-6 paragraph in the docstring; a round-6 comment at the assertion. The anchor moves **`109` → `110`**. These are comments and one number; no assertion is added, removed or loosened.
  3. **`packages/spine/tests/test_delivery_receipt_matrix.py`** (functional): `LAW = … "0129_an_ambiguous_send_reconciles_or_resends.sql"` → `"0130_…"`. Four comment mentions moved with it.
  4. **`ARCHITECTURE_MAP.md`**, regenerated: the row `` | `0129_an_ambiguous_send_reconciles_or_resends.sql` | 0 | 3 | 1 | 0 | 0 | `` → `` `0130_…` ``. The branch's own `**129 migrations**` does not move: the branch holds 129 files, 0001–0128 and 0130.
  5. **Prose that named the number**, "0129" → "0130", counted by occurrence:
     - `db/apply_harness.py`, 7. Four are printed or written by the harness: "• the exhausted send's word (0130, ruling 131)…", "• the ambiguous send leaves (0130)…", "• the resend's seal is kept (0130 round 3)…", and the probe's `resolved_reason` literal "reached by hand (harness 0130 probe)".
     - `notify/send.py`, 12. One is a runtime string: the ERROR line now reads "a trigger not 0130's refused delivery …". No witness asserts that phrase.
     - `notify/restore_reach.py` 5, `tests/delivery_receipt_model.py` 2, `tests/test_ac10_crash_replay.py` 5, `tests/test_send_worker.py` 1, `tests/test_journey_3_recipient_guided.py` 6, `tests/test_journey_4_maintainer_recovers.py` 1, `web/src/console/lexicon.ts` 1 (a comment), `design/console/DESIGN.md` 2, `exchange/PROVISIONAL_SETTINGS.md` 2 (PS-105's row).
  6. **`tools/stranger_sources.json`** (ruling 123), with both refusals recorded first:
     - journey 3: `b16876069b4119d79917c90cee153d2e0a190d27ff29ba9fb41bb306fbdb4adb` → `0d02dd2609c9acc9185d8ba4a409ddfad44846664c9211720cb0ed474924f1ef`;
     - journey 4: `32dd9a5c376c0f2428b89f910a2443a2468dff091ba8c5e45f54d1f7c25425fe` → `58cf8c9fb3ed6ea293161a7bf85cb199cf452416bb2bd23a03fc26172c6f95d4`;
     - **the refusals, in order:**
       - with both journeys re-keyed and nothing re-bound, `test_stranger` gave `Ran 34 tests in 1.650s` / `FAILED (errors=44)`, each `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_3_recipient_guided.py`;
       - with journey 3 re-bound, `Ran 34 tests in 1.469s` / `FAILED (errors=44)`, each naming `packages/spine/tests/test_journey_4_maintainer_recovers.py`.
     - Each journey's change is its "0129" → "0130" alone (6 and 1 occurrences), and no other byte of either file moved.
- **The anchor, defined and counted.**
  - The definition is `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`'s own. Over every `db/migrations/[0-9]*.sql`, take each file's text through `packages/spine/tests/sqltext.strip_comments`. That is a scanner: it removes every line comment and every (nested) block comment, and it keeps quoted strings and dollar-quoted bodies whole, comments inside those bodies included. The ALWAYS anchor is the sum of `len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE))`. ENABLE RLS is the same sum with `ENABLE\s+ROW\s+LEVEL\s+SECURITY`.
  - Measured with the test's own `strip_comments` (a scratch script reading `git show`):

    | Corpus | Migrations | ALWAYS | ENABLE RLS |
    |---|---:|---:|---:|
    | `main` at `659efeedd` | 129 | 107 | 64 |
    | 0130 alone | 1 | 3 | 0 |
    | merged | 130 | **110** | 64 |

  - The merged probe's `test_migrations` is green on 110.
  - On this branch alone the count is 109, and `test_migrations_exist_and_gapless` refuses the missing 0129. The branch is shaped for the merge, not to stand alone.
  - No other count the branch's tests pin moves: the gapless test and the release test compute theirs.
- **The scratch merge: what conflicted, and how it is resolved.** A local `git clone` of this worktree, then `checkout -b probe-merge 659efeedd` and `merge --no-ff` of this branch's tip.
  - **Three files conflicted, six hunks:** `exchange/CHECKER_CHANGES.md` (1), `ARCHITECTURE_MAP.md` (1) and `packages/spine/tests/test_migrations.py` (4). The third file was not foreseen. Every other file merged clean.
  - **One rule:** both sides kept whole, main's first and this unit's after. Two lines can each hold only one value, and they are stated below.
  - **The register.** Main's HARDENER-1 entry whole, one blank line, then this entry whole.
  - **The map.**
    - Main's `0129_the_hardener…` row, then this unit's `0130_…` row.
    - The **Total** row is this unit's (`65 | 95 | 234 | 64 | 52`), because main's row adds zeros. Regeneration agrees with it.
    - `archmap --check` then refuses two count lines. Both are merge artifacts: each side made the same change from the base, so the merge kept one. They are `**164 files** … 155 match` → `**165 files** … 156 match`, and `**129 migrations**` → `**130 migrations**`.
    - The landing regenerates the map (`python3 tools/archmap.py > ARCHITECTURE_MAP.md`). The regenerated diff is exactly those two lines.
  - **`test_migrations.py`.**
    - Hunk 1: main's `"0129"` block, then this unit's `"0130"` block, at the end of `ALLOWED_WEAKENINGS`.
    - Hunk 2: main's `_WEAKENING` re-measure line (107), then this unit's three.
    - Hunk 3: main's docstring paragraph, one blank line, then this unit's three paragraphs.
    - Hunk 4: main's anchor comments, then this unit's, over **one** assertion: this unit's `110`. Main's `107` assertion is dropped, because two assertions on one count cannot both hold.
- **Doors owed:** door 5074 and door 5075, round 6, on the re-key delta (`b999170f4..` the tip) and on the probe merge.
  - Door 5075 also carries the two ruling-123 re-bindings.
  - Not in this round: door 5075's round-5 A1–A3 and door 5074's A-r5-1. They are advisories, and the round-6 brief is the re-key alone.
- **Revert, literal, newest first, the harness commit last.** The commit carrying this note comes first, then: `git revert 40447c6ec b999170f4 9da80df3b b55087eff f2ae64dbd acd983eb5 3b84cbc87 4bccfe221 fb29b002e e2e4acb2d 42ccc270f 45357fc1b b53f41209 25056ee78 a87ec0add 0ba336ede 62a2cfdf9 d8b770aaf e4717859e c090188ef 8384c370b 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea`. Reverting the re-key alone (`40447c6ec`) restores the 0129 collision with `main`.

### 32 · round 7 (2026-10-13, maker 5021) — the entry is numbered 33 at landing (comment only; ruling 235)

*Both round-6 doors read tip `77b93485c` and the probe merge `d7e6c0bd2`. The hand saved them at `exchange/session-2026-10-11-claude/floors/`.*
- *Door 5074 (ordinary), `DOOR-AC10-a-r6-5074.md`: "**Verdict: SAFE.**" (:5), BLOCKING "**None.**" (:128), advisories A-r6-1 to A-r6-4.*
- *Door 5075 (rulings 64(b)/89/235 and 123), `DOOR-AC10-b-r6-5075.md`: "**Verdict: SAFE.**" (:5), BLOCKING "**None.**" (:114). On ruling 123 it signed both re-bindings (:130): journey 3 "— NO", journey 4 "— NO". Advisory A1: "The landing is a merged state, not this tip."*

- **What round 7 changed: door 5074's A-r6-1, comment only.** Main's HARDENER-1 holds entry 32, and the hand numbers this entry **33** at landing (2026-10-13).
  - **The register.** A dated italic line directly under this entry's opening note says the entry was written as 32 in rounds 1–6 and is numbered 33 at landing. It also says the eight `### 32 · round N` sub-headings and the two in-text "entry 32" mentions are read as 33 from that line on. Diff +2/−0: the line and its blank line. No heading or earlier line moved.
  - **0130's header,** in place in the draft, because the header is a draft until it lands. Before: `-- register's entry 32; and the 0129 the hardener branch carries` / `-- (`0129_the_hardener_names_its_catalogs.sql`) is the known sibling.` After: `-- register's entry 32 (numbered 33 at landing, the hand's assignment of` / `-- 2026-10-13: HARDENER-1 is entry 32 on main); and the 0129 the hardener` / `-- branch carries (`0129_the_hardener_names_its_catalogs.sql`) is the` / `-- known sibling.` That is +4/−2.
  - **The SQL does not change.** From the `BEGIN;` line (line 172 before, 174 after: the edit adds two lines above it) to the end, 12,246 bytes, `cmp`-equal before and after, sha256/16 `8403fc2938137160`. The file's own sha256 moves, because its header does.
- **Not cured this round, and why.**
  - Door 5074's A-r6-2 (the migration number in `send.py`'s ERROR string): the hand carries it as an advisory.
  - A-r6-3 and A-r6-4 are not this unit's.
  - Door 5075's A1 is answered by the landing package: the landing merges and resolves, and never lands this tip alone.
- **Checkers:** none moves. Round 7 touches two files, this register (+N/−0) and 0130's header comment.
- **Doors owed:** 5074 and 5075, round 7, on the delta (`77b93485c..` the tip) and on the landing package.
- **Revert, literal, newest first, the harness commit last.** The commit carrying this note comes first, then: `git revert 77b93485c 40447c6ec b999170f4 9da80df3b b55087eff f2ae64dbd acd983eb5 3b84cbc87 4bccfe221 fb29b002e e2e4acb2d 42ccc270f 45357fc1b b53f41209 25056ee78 a87ec0add 0ba336ede 62a2cfdf9 d8b770aaf e4717859e c090188ef 8384c370b 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea`.
- *Dated 2026-10-13 (round 9; door 5074's round-7 A-r7-1), to the round-7 note's "this register (+N/−0)":* the count is **+20/−0**, measured with `git diff --numstat 77b93485c 436acf0de -- exchange/CHECKER_CHANGES.md`.
- *Dated 2026-10-13 (round 9; door 5074's round-7 A-r7-2):* the floor words quoted in `packages/spine/tests/test_ac10_crash_replay.py:4` and `packages/spine/tests/test_workorder.py:245` cite `exchange/FLOOR-ENUMERATIONS.md`, which is not on main. It is the hand's file, and its landing is the founder's; the hand has docketed it for his next batch. What a reader can check on main is the ratified row, `exchange/MERGED_FLOORS_PROPOSAL.md:62`, which carries "1,000 = 5 kill points × 2 channels × 100", "100 concurrent CMMS search/create races on one correlation key", "15-minute ambiguity reconciliation window" and "the 5 founder kill points are a subset of the 12". The kill points' five names and the required results that the witness quotes are not in that row, and neither are the race leg's closing words, "at most one canonical foreign projection may result". Until the file lands, those words can be checked only against it.

## 32 (provisional) · 2026-10-12 — every staged event is kept: migration 0131 (provisional) and the checkers it moves — the ALWAYS anchor 106 → 108 and 0131's allowance, the apply harness's 0131 probes, the immutability census's kept-staging class, a new witness module, and seven test cleanups that deleted staged rows (STAGING-1; ruling 235; rulings 64, 64(b) and 89)

*Written by maker 5100 (Claude Opus 5.5) inside its branch `claude/staging1-5100` under ruling 235 ("The maker writes them inside the landing branch"). The number 32 is provisional: HARDENER-1 and AC-10 each hold a provisional 32 on their branches, and the hand assigns it at integration, as it does migration 0131's. The commits are this branch's, off `main` at `a2eed0dfb`: `2f90f0999` (the witness, red), `a6ca72fe4` (migration 0131), `8313f1f98` (the anchor and the allowance), `a407bf57e` (the harness probes), `eaf45f0a0` (the immutability class), `5bbe1a0b8` (the seven cleanups), `3ba5bdb15` (the map regenerated), and the commit that appends this entry.*

- **What changed — the schema:** `db/migrations/0131_a_staged_event_is_kept.sql` (new). One function, `spine.a_staged_event_is_kept()`, and two `ENABLE ALWAYS` triggers on `spine.event_staging`: `staging_rows_are_kept` (BEFORE UPDATE OR DELETE, per row) admits only `folded` false → true with every other column equal as the text of `to_jsonb(row) - 'folded'`, and refuses every other UPDATE (a no-op included) and every DELETE; `staging_never_truncated` (BEFORE TRUNCATE, per statement) refuses unconditionally. ERRCODE 23514, CONSTRAINT = the refusing trigger's name. Both sort after 0127's `eh_staging_guard` / `eh_staging_no_truncate` and AC-10's `resend_seal_immutable` / `resend_seal_no_truncate`, so those refusals keep their names when they fire first.
- **What changed — the checkers (each red first; before and after below):**
  - `packages/spine/tests/test_migrations.py` (`8313f1f98`, `a407bf57e`): the `ENABLE ALWAYS TRIGGER` anchor 106 → 108, dated in the three places its message names; `ALLOWED_WEAKENINGS` gains `"0131": []` under an authorization comment in 0034's shape, citing the live probe names. Before, the dict closed on `"0109": ["CREATE OR REPLACE FUNCTION"],`; after, on `"0131": [],`. Re-counted with the test's own `strip_comments` and regex: 129 migrations give 108, the 128 without 0131 give 106, 0131 alone 2; ENABLE RLS 64 / 64 / 0; `_WEAKENING.findall` over 0131's stripped text is `[]`.
  - `db/apply_harness.py` (`a407bf57e`): `probe_0131_staged_event_is_kept()`, called before `probe_0127_governed_handoff()` (after 0127's probe stages its facts, 0127's TRUNCATE guard answers first). As `spine_app` and as the owner: seven rewrites, a folded row's rewrite and the un-flip refused `named="staging_rows_are_kept"`; the fold's flip returns `t`. As the owner: DELETE `named="staging_rows_are_kept"`, TRUNCATE `named="staging_never_truncated"`.
  - `packages/spine/tests/test_schema_immutability.py` (`eaf45f0a0`): a third class tuple, `_KEPT_STAGED_FNS = ("a_staged_event_is_kept",)`, derived from `pg_trigger` like the other two (neither of which grows), and one test pinning the class to `["spine.event_staging"]` and driving UPDATE, DELETE and TRUNCATE refused by name as the owner, ordinary and under `session_replication_role = replica`, after proving the fold's flip admitted on the fixture row.
  - `packages/spine/tests/test_staging_kept.py` (`2f90f0999`, new, 6 tests): both roles, every column, unfolded and folded, the flip and the un-flip, a respelled number beside the flip, DELETE and TRUNCATE (rows staged and none), 0127's names kept, a lawful INSERT and both of the fold's flips (`fold_staging` returns `{'sealed': 1, 'quarantined': 1}`).
  - Seven owner-run cleanups in six modules (`5bbe1a0b8`), each of which deleted staged rows: `test_console.py` (the banner test's degraded card moves to a campus the test owns, with a tripwire card ahead for the paging leg); `test_console_quarantine.py` `setUp` and `_the_window_rolls` (the staging DELETE dropped); `test_damper.py` `setUp` (dropped; its one staging read takes a `staging_seq` mark before its drain); `test_human_act_actor.py` `setUp` (leftovers folded by `fold_staging` instead of deleted, then the quarantine cleared); `test_drain_worker.py` and `test_api.py` `setUp` (`event_staging` dropped from the cleanup tuple). No `DISABLE TRIGGER` anywhere. Assertions counted by syntax tree (calls to `assert*`/`fail`) at `a2eed0dfb` and at `5bbe1a0b8`, identical per module and per kind: 171, 119, 162, 44, 30 and 86; tests 54, 25, 57, 10, 14 and 23. Two queries' subjects move, and the doors should read them: `test_damper`'s provenance read is narrowed to rows staged after its mark (the clean slate `setUp` gave it), and `test_console`'s banner legs read the owned campus instead of the shared T1.
- **Why:** STAGING-1 (P2). Investigator 5099 (`exchange/session-2026-10-11-claude/INV-STAGING-1-5099.md`, item 1) measured on `main` at `a2eed0dfb` that `spine_app` could rewrite every column of an ordinary staged event but `tenant_id` and that the fold sealed the rewrite (rows 1-9, 33-37), that the staged copy stayed writable after the fold while it is the product's read model (F2), and that the owner could DELETE and TRUNCATE (rows 22, 23). The hand's batch item 52 (`exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md`) records shape (a) and this record as the hand's ordinary engineering.
- **The refusals, recorded first:**
  - The witness on `main`'s schema (`2f90f0999`): exit 1, `Ran 6 tests in 17.522s`, `FAILED (failures=34)`, every one `Error not raised : ADMITTED: …` (28 rewrites, the un-flip for both roles, the owner's DELETE unfolded and folded, the owner's TRUNCATE with none and one staged). Its first red run also showed one fixture defect of mine, now cured in the same commit: 5099's `staging_seq = 1` was a no-op on the first row a fresh database stages, which 0127 admits, so the rewrites now always change the value. With 0131 (`a6ca72fe4`): exit 0, `Ran 6 tests in 17.407s`, `OK`.
  - `test_migrations` with 0131 and the anchor unmoved: exit 1, `Ran 10 tests in 0.448s`, `FAILED (failures=2)` — "AssertionError: 108 != 106 : the ENABLE ALWAYS TRIGGER anchor moved." and L3. After: `FAILED (failures=1)`, L3 only (below).
  - The tip's harness over `main`'s schema (a `db/` export without 0131, container `spine-scratch-pg-5100`): exit 1, "✗ expected refusal but succeeded (as spine_app):" at the first new probe. At the tip: exit 0, 129 applied, "db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL".
  - `test_schema_immutability` over the tree without 0131: exit 1, `Ran 6 tests in 18.115s`, `FAILED (failures=1)`, "AssertionError: Lists differ: [] != ['spine.event_staging']". At the tip: `Ran 6 tests in 18.005s`, `OK`.
  - The six cleanup modules under 0131 before their re-shape, each "psycopg.errors.CheckViolation: staging_rows_are_kept: a staged event is kept as it was staged — never rewritten, deleted or truncated; the one write it admits is the fold's flip of folded from false to true": `test_console` errors=1 of 54, `test_console_quarantine` 25 of 25, `test_damper` 54 of 57, `test_human_act_actor` 9 of 10, `test_drain_worker` 13 of 14, `test_api` 19 of 23. After: all OK.
- **Signal (TESTING_DOCTRINE; six sabotages of 0131 on scratch exports, each run against the module named):** S1 the comparison by jsonb `=` instead of text — `test_staging_kept` `FAILED (failures=2)` (the respelling beside the flip, both roles); S2 the row trigger renamed to fire before 0127's — `FAILED (failures=47)`, among them every 0127 rewrite refused by the wrong name; S3 TRUNCATE refused only while rows are staged — `FAILED (failures=1)` (`staged=0`); S4 any change of `folded` admitted — `FAILED (failures=2)` (the un-flip); S5 `ENABLE` instead of `ENABLE ALWAYS` — `test_schema_immutability` `FAILED (failures=2)` (the ALWAYS census and the replica leg); S6 folded rows left writable — `FAILED (failures=16)`.
- **The record (5099's shape (d)).** Permanence began at the fold: the doubt-margin pass's F3 of 2026-08-21 (`packages/spine/tests/test_criteria_expand.py:505-523`; `fix_plan.md:6423-6425`) measured that `spine.event_staging` carried no keeper and ruled "Permanence begins at the FOLD, not at the staging INSERT." That stood for the chain, which `spine.events`' insert-only trigger keeps (0002, ENABLE ALWAYS). From 0131 the staged copy — the fold's input and, after the fold, the product's read model — is kept too, from its INSERT, for `spine_app` and the owner alike, and the one move it admits is the fold's flip. What stays open, by name: the hide (a writer's own `folded` flip before the fold is the fold's write; closing it needs an `events.staging_id` link, a later unit); a forged or backdated INSERT; `spine_app`'s direct INSERT into `spine.events` and UPDATE of `chain_state` (5099's row 47; shape (b wide), the founder's, item 52 decision 2); the table owner's `ALTER TABLE … DISABLE TRIGGER` and a superuser (item 52 decision 3; Q-7's posture); and `staging_quarantine`'s rewritable copy (5099's F5, not this unit). Whether E5.4's "proof-bearing" reaches a staged row stays the founder's (item 52 decision 1). Each of these is a `ponytail:` line in 0131's header.
- **Dated corrections, 2026-10-12, to headers broader than the bytes (5099's F6; migrations are immutable, so they live here):**
  - `db/migrations/0116_the_role_that_rls_binds.sql:29-31`, "NO DELETE: the stores are INSERT-only by trigger": true of `spine.events` (0002); not of `spine.event_staging`, which carried no trigger until 0131 and is still not INSERT-only — it admits one UPDATE, the fold's flip of `folded` false → true, and since 0131 refuses every other UPDATE, every DELETE and every TRUNCATE by trigger.
  - `db/migrations/0013_triage_floor.sql:31-33` ("it NEVER DELETES") and `:70-72` ("nothing is ever deleted from this table"): false when written — the owner's DELETE was admitted (5099's row 22) and six test modules deleted staged rows (`test_criteria_expand.py:505-523` counted them). True from 0131 for every writer short of the owner's `DISABLE TRIGGER` and a superuser.
  - `packages/spine/tests/test_criteria_expand.py:505-523`'s message ("carries NO insert-only trigger … six test modules DELETE from it") describes the tree before 0131; it is an assertion message, left unchanged here, and read as dated 2026-08-21.
  - **For the hand (root canon; LAW 3 — not this maker's to edit):** `ARCHITECTURE.md` §5.7 "Store physics", "on the sealed store: INSERT-only by privilege + trigger guard", says nothing of the staging row it names three lines below ("its proof-event staging row"); a dated sentence there would say the staging row is kept by 0131's trigger from its INSERT, its one admitted move the fold's flip.
- **L3 and the collision:** with the provisional number, `test_migrations`' `test_migrations_exist_and_gapless` is RED on this branch by construction ("Lists differ: [… 128, 131] != [… 128, 129]"), and goes green when HARDENER-1's and AC-10's 0129s land (one renumbered 0130) or when this file is renumbered. A renumber carries every file this unit changes, because each names 0131 (`git grep -c 0131` at the tip: the migration's own `INSERT INTO spine.schema_migrations` and file name, `test_migrations`' allowance key and dated comments, the harness probe's name and print, the docstrings and comments of `test_staging_kept`, `test_schema_immutability` and the six cleanup modules, the map, and this entry); nothing in `tools/stranger_sources.json`'s fourteen bound files names it (ruling 123: `git diff --name-only a2eed0dfb..HEAD` ∩ the bound set is empty, and `stranger.check_source()` returns at the tip).
- **Disclosed ceilings of the checkers:** an anchor is a count, and refuses a changed count, not a changed trigger of the same count — `test_staging_kept` and `test_schema_immutability`'s new leg read the function's behaviour, and the six sabotages above are what they catch. The harness cannot run the fold (Python), so its probe drives the fold's one statement and leaves the fold to the suite. `spine_app`'s DELETE and TRUNCATE die by privilege (42501) before any trigger, so this unit's names are witnessed for the owner only on those two, as the witness asserts.
- **Revert:** with 0131, never alone — the unit whole, newest first: `git revert` of this entry's commit, `3ba5bdb15`, `5bbe1a0b8`, `eaf45f0a0`, `a407bf57e`, `8313f1f98`, `a6ca72fe4`, `2f90f0999`. Reverting 0131 alone re-reddens the witness (34 failures), the immutability leg and the anchor; reverting a cleanup alone while 0131 stands re-reddens its module (the errors above). No data moves: 0131 adds a function and two triggers. No reversal has been run.
- **Doors owed:** fresh, on this branch's tip: one ordinary door, and one 64(b) door charged only with the bypass question (does any of these checker moves — the anchor, the allowance, the harness probes, the new class, the seven cleanups, the two moved query subjects — weaken, skip or acquire a bypass?). Neither has run.
- **Digest:** the next digest after the landing.
- **CORRECTION 2026-10-12 (maker 5100, same branch, before any door), to "L3 and the collision" above:** L3 is not the only check the provisional number reddens. `infra/migrate.py`'s `capture` also refuses a gapped corpus — "ValueError: migration versions must be contiguous from 0001" — so at the tip journey 4 (`test_journey_4_maintainer_recovers`, one of the fourteen bound files, unchanged) errors (`Ran 1 test in 27.630s`, `FAILED (errors=1)`) and `test_migration_release` fails (`Ran 18 tests in 35.555s`, `FAILED (failures=1)`, "AssertionError: 1 != 0 : migrate: REFUSED: migration versions must be contiguous from 0001"). My first search for gap checks looked for "gapless" and "gaps" and missed the word "contiguous". On a scratch copy of the tip with this file renumbered 0129 (file name and version), all three are green: `test_migrations` `Ran 10 tests in 0.434s` `OK`, journey 4 `Ran 1 test in 29.222s` `OK`, `test_migration_release` `Ran 18 tests in 44.883s` `OK`. 0131's header is corrected to name the three. The landing must therefore renumber this file to the next free number on `main`, or land after both siblings. The revert line above then begins with every commit after `ac65f5420` on this branch (`git log --reverse ac65f5420..` names them), newest first.
- **RENUMBERED 2026-10-13 (maker 5100, round 2, before any door): the migration is 0129 (provisional), not 0131.** The reason is the hand's brief error, which the hand's round-2 message names as such: the brief named 0131, and the corpus must be contiguous from 0001, so the gap reddened `test_migrations`' L3 ("Lists differ: [… 128, 131] != [… 128, 129]"), journey 4 ("ValueError: migration versions must be contiguous from 0001", `infra/migrate.py:144`) and `test_migration_release` ("migrate: REFUSED: migration versions must be contiguous from 0001") — the reds recorded in the correction above. `c9e6976f5`: `git mv` to `db/migrations/0129_a_staged_event_is_kept.sql`; its record line `VALUES ('0129', …)`; its header's number paragraph names the two sibling 0129s (HARDENER-1, AC-10) and the landing re-key — whichever of the three lands second and third becomes 0130 and 0131, and the ALWAYS anchor is re-measured then; the allowance key `"0131": []` → `"0129": []`, its block still directly above the key (`_authorization_comments()['0129']`, 26 lines, citing both `named=` probes), with the warning that two `"0129"` keys in one dict literal would silently keep only the last; `probe_0129_staged_event_is_kept`; the test comments; the map's row. The function's and triggers' SQL is unchanged. Green at `c9e6976f5` (worker 5100): `test_migrations` `Ran 10 tests in 0.563s` `OK`; `test_migration_release` `Ran 18 tests in 48.759s` `OK`; journey 4 `Ran 1 test in 33.386s` `OK`; `test_staging_kept` `Ran 6 tests in 22.337s` `OK`; `test_schema_immutability` `Ran 6 tests in 22.209s` `OK`; `test_suite_integrity` `Ran 6 tests in 43.311s` `OK`; `test_stranger` `Ran 34 tests in 5.174s` `OK`; the apply harness exit 0, 129 applied, "• applied 0129_a_staged_event_is_kept.sql · sha reconciled 4a0ac2953f4f…", "db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL"; `tools/archmap.py --check` "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration". The earlier commit messages that name 0131 — `a6ca72fe4`, `8313f1f98`, `a407bf57e`, `eaf45f0a0`, `5bbe1a0b8`, `3ba5bdb15`, `ac65f5420`, `38953d2e0` — stand as written, and so do this entry's earlier bullets; from this line on, read their 0131 as this migration's first number, now 0129.
- **ROUND 3, 2026-10-13 (maker 5100, on `b394962ed`; the session limit cut the round at about 03:2x IST and it resumed at 07:20 IST, the local clock).**
  - **The doors' verdicts.** Door 5102, the 64(b) door, saved at `exchange/session-2026-10-11-claude/DOOR-STAGING1-b-5102.md`: "REFUSED", on B1, whose first sentence is "The witness for the one admitted write does not measure its claim: a sabotage that narrows the whole-row comparison stays green in every witness." Door 5101, the ordinary door, saved at `exchange/session-2026-10-11-claude/DOOR-STAGING1-a-5101.md`: under BLOCKING "**None.**", with five advisories, and "SAFE".
  - **B1, cured in the witness (`73fca73fd`); the product SQL did not move.** `test_staging_kept`'s flip test now drives `folded = true, <clause>` for every `REWRITES` clause, each on a fresh unfolded row, for spine_app and the owner (subTest `flip_with`), and adds the re-flip (true → true) and a no-op (`folded = folded`). `REWRITES` gains `tenant_id` (7 → 8 entries). Before → after: `self._refused(` call sites 11 → 14; `assert*` calls 15 → 15 (the refusals run through the helper); refusals driven per role in the flip test 2 → 12; in the rewrite test 28 → 32; in the 0127 test 14 → 16. `db/apply_harness.py` gains one probe per role, the flip carrying `literal = 'notice.approved'`, refused `named="staging_rows_are_kept"`; the 0129 authorization block in `test_migrations.py` cites it (no new name). The reds, on scratch copies of 0129 (the worktree's 0129 `cmp` 0 against HEAD afterwards): door 5102's D1 (`(to_jsonb(OLD) - 'folded' - 'literal')::text = (to_jsonb(NEW) - 'folded' - 'literal')::text`) under the OLD witness, `Ran 6 tests in 38.397s` `OK` (B1 reproduced); under the cured witness, `Ran 6 tests in 41.312s` `FAILED (failures=2)`, `(role='owner', flip_with='literal')` and `(role='spine_app', flip_with='literal')`, "ADMITTED: UPDATE spine.event_staging SET folded = true, literal = 'notice.approved' …"; D1 for every other column, cured witness: `payload` `FAILED (failures=6)`, `card_id` `FAILED (failures=2)`, `created_at` `FAILED (failures=2)`, `staging_seq` `FAILED (failures=2)`, `staging_id` `FAILED (failures=2)`, `tenant_id` `FAILED (failures=2)` (there refused by row security and the foreign key instead of by name); D7 (the re-flip admitted) `FAILED (failures=2)`; D8 (a no-op admitted) `FAILED (failures=2)`, reddened at the re-flip, itself a no-op. The harness with the new probe over the D1 copy (container `spine-scratch-pg-5100`): exit 1, "✗ expected refusal but succeeded (as spine_app):", 129 applied; door 5102 measured the harness without it GREEN under the same D1.
  - **5101's A1 (`1dee061cd`).** "none filtering on `folded`" in 0129's header and `test_staging_kept`'s docstring now reads "most not filtering on `folded`", naming the two reads that do filter: `packages/spine/worker.py:924-926` (`AND NOT s.folded`, the re-entry probe) and `packages/spine/notify/correction.py:383-385` (`AND NOT folded`, the pending-correction read). Both were read here before the edit. The conclusion, a read model after the fold, stands.
  - **5101's A2 (`baae1065f`). Dated line, 2026-10-13, to this entry's record bullet ("Whether E5.4's 'proof-bearing' reaches a staged row stays the founder's (item 52 decision 1)") and to its ceilings ("the founder's, item 52 decision 2"; "item 52 decision 3"): superseded by ruling 262** (`exchange/RULINGS_2026-10-13.md`, recorded 02:07 IST 2026-10-13). He selected "Confirm, land the guard, commit shape b wide (Recommended)" — "The record's reading stands; STAGING-1 lands; the fold's own role, the chain closed to the app role, and the owner's DISABLE TRIGGER refused become a committed hardening before the first real campus, built when your deployment hand is available." So decision 1 is ruled, and decisions 2 and 3 are ruled work that the hand's docket carries after this lands. 0129's header says the same.
  - **5101's A3 and A4 (`d8d36fda4`).** The hide ceiling names the mid-fold race and its mechanism: a writer's flip committing between `fold_staging`'s SELECT and its seal makes `store/fold.py:480`'s UPDATE a re-flip, refused by `staging_rows_are_kept`; `:506` is refused likewise; the tenant's batch rolls back; `worker.beat` records a named error (`worker.py:1741-1742`); the batch re-folds next beat without the raced row. Door 5101's measurement is quoted. **No race witness was added:** the outcome is decided by the re-flip refusal, which the witness now drives directly (D7 above turns it red), and a race witness would patch fold's private `_canonical` to pin a ceiling's mechanism rather than a law. The order paragraph names A4: a no-op rewrite of a 0127 row is refused under 0129's name, because 0127 admits a no-op.
  - **5102's A3 (`863156d65`).** A dated comment beside `packages/spine/tests/test_criteria_expand.py`'s 2026-08-21 assertion message. Prose only: no line removed; assertions 96 → 96 by syntax tree, identical per kind; the assertion and its message are unchanged.
  - **The combined tree (5102's A4, 5101's A5) is not built here. The later lander owes:**
    - runs of the apply harness, `test_staging_kept`, `test_schema_immutability` and AC-10's `test_ac10_crash_replay` on the combined tree;
    - the trigger-order hazard: `staging_never_truncated` sorts after AC-10's `resend_seal_no_truncate`, whose EXISTS read runs under RLS. If AC-10's harness probes commit a resend seal before `probe_0129_staged_event_is_kept` runs, this unit's TRUNCATE probe sees AC-10's name — an EMPTY-WITNESS red, which is loud. AC-10's TRUNCATE tamper names a refuser that depends on the order, on the rows staged and on the tenant set: with another tenant or none set, 5101's A5 states that AC-10's EXISTS read is blinded by RLS and 0129 refuses under its own name, which AC-10's witness does not probe;
    - the re-keys: the three `"0129"` keys in `ALLOWED_WEAKENINGS`, and AC-10's `KNOWN_WIDENINGS` `"0129"` tuple, each re-keyed together with its comment block;
    - the ALWAYS anchor re-measured: door 5102's figures are 106 + 1 + 2 + 3 = 112 with all three;
    - this register's number 32, which all three units hold.
  - **Green at `863156d65` (worker 5100).**
    - `test_staging_kept`: `Ran 6 tests in 23.693s` `OK`
    - `test_schema_immutability`: `Ran 6 tests in 24.587s` `OK`
    - `test_migrations`: `Ran 10 tests in 0.456s` `OK`
    - `test_migration_release`: `Ran 18 tests in 45.805s` `OK`
    - `test_criteria_expand`: `Ran 27 tests in 40.369s` `OK`
    - `test_rls_probe`: `Ran 5 tests in 21.198s` `OK`
    - `test_suite_integrity`: `Ran 6 tests in 42.387s` `OK`
    - `test_stranger`: `Ran 34 tests in 5.185s` `OK`
    - the apply harness: exit 0, 129 applied, "• applied 0129_a_staged_event_is_kept.sql · sha reconciled 0064027da8f7…", "db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL"
    - `tools/archmap.py --check`: "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration"
  - **Doors owed, both fresh to this delta:**
    - door 5102 first, under §4.8b: its refusal's ground, B1, is the witness, so it re-reads the cure;
    - then door 5101 on the delta `b394962ed..HEAD`.
  - **The revert line, literal (5102's A2), newest first:** the commit that appends this note, then `863156d65 d8d36fda4 baae1065f 1dee061cd 73fca73fd b394962ed c9e6976f5 f4d04d383 38953d2e0 ac65f5420 3ba5bdb15 5bbe1a0b8 eaf45f0a0 a407bf57e 8313f1f98 a6ca72fe4 2f90f0999`. With 0129, never alone. No reversal has been run.
- **ROUND 4, 2026-10-13 (maker 5100, on `63f3b176b`; this branch is still based on `a2eed0dfb`, while `main` has since taken #326 `e397136c5` and #327 `659efeedd`, HARDENER-1 at 12:20:50 IST with one more ALWAYS — the landing re-keys this unit to the next free number and re-measures the anchor then).**
  - **The doors' verdicts.**
    - Door 5102, round 2 under §4.8b, saved at `exchange/session-2026-10-11-claude/DOOR-STAGING1-b-r2-5102.md`: "**Verdict: SAFE.** B1 is cured. Nothing is blocking." Under BLOCKING, "**None.**"; its last line, "SAFE".
    - Door 5101, round 2, saved at `exchange/session-2026-10-11-claude/DOOR-STAGING1-a-r2-5101.md`: under BLOCKING, "**None.**"; its last line, "SAFE".
  - **Dated line, 2026-10-13, to the round-3 note's "naming the two reads that do filter" (5101's round-2 A1, `3211a5fdc`).** A third reader filters: `packages/spine/triage/ratify.py:280-282` (`AND folded = false`). And `packages/spine/triage/handoff.py:374` and `:681` select `folded` and branch on it (`:393`). All three were read here before the edit. 0129's header and `test_staging_kept`'s docstring now name all of them. The door's round-1 figure came from a grep cut at `| head -20`, and the door says so. "Most not filtering" stays true: 14 of 17 do not filter in a WHERE.
  - **5101's round-2 A2 (`1a7b60b26`).** 0129's two ruled ceilings now name the docket item, **FOLD-ROLE-1**: ruling 262's hardening before any real campus — the fold under its own role, the chain closed to `spine_app`, DISABLE TRIGGER refused to non-superusers, and the `spine.tenants.synthetic` flip guard (REG-1's doors measured the app role can flip that flag). The item's existence is the coordinator's word; I did not see the state notes that open it.
  - **5102's round-2 A1 (`7fc76897c`).** Beside the flip, on a fresh row, `payload = jsonb_set(payload, '{notice_id}', '"N-KEPT"')` (staged as `"n-kept"`) is refused, for both roles. Under jsonb's own `=` a case-only string change is a true change.
    - Changed counts: `self._refused(` call sites 14 → 15; `assert*` calls unchanged.
    - The red, on scratch copies of 0129 (the worktree's 0129 `cmp` 0 against HEAD afterwards), with D11 = `lower((to_jsonb(OLD) - 'folded')::text) = lower((to_jsonb(NEW) - 'folded')::text)`:
      - the witness without the line: `Ran 6 tests in 19.195s` `OK`;
      - with it: `Ran 6 tests in 19.881s` `FAILED (failures=2)`, `(role='owner')` and `(role='spine_app')`, "ADMITTED: UPDATE spine.event_staging SET folded = true, payload = jsonb_set(payload, '{notice_id}', …".
    - The harness is unchanged.
  - **Green at `7fc76897c` (worker 5100).**
    - `test_staging_kept`: `Ran 6 tests in 19.059s` `OK`
    - `test_schema_immutability`: `Ran 6 tests in 19.235s` `OK`
    - `test_migrations`: `Ran 10 tests in 0.447s` `OK`
    - `test_suite_integrity`: `Ran 6 tests in 41.928s` `OK`
  - **Doors owed:**
    - door 5101 on the delta `63f3b176b..HEAD`;
    - door 5102 on the witness line, which was added.
  - **The revert line, literal, newest first:** the commit that appends this note, then `7fc76897c 1a7b60b26 3211a5fdc 63f3b176b 863156d65 d8d36fda4 baae1065f 1dee061cd 73fca73fd b394962ed c9e6976f5 f4d04d383 38953d2e0 ac65f5420 3ba5bdb15 5bbe1a0b8 eaf45f0a0 a407bf57e 8313f1f98 a6ca72fe4 2f90f0999`. With 0129, never alone. No reversal has been run.
- **ROUND 5, 2026-10-13 (maker 5100, on `bbdc90fe2`): the re-key to 0131 for the landing order.**
  - **Where it lands.** `main` is `659efeedd`, where HARDENER-1 took 0129 (#327). AC-10 is re-keyed to 0130 on its branch (`77b93485c`) and lands first. So STAGING-1 takes 0131.
  - **This entry's number.** The hand assigns it at landing: main's HARDENER-1 entry is 32, AC-10 takes 33, and STAGING-1 takes 34. This entry's heading is not edited; "32 (provisional)" is read as 34 from this line on.
  - **The round-3 verdicts:**
    - Door 5101, `exchange/session-2026-10-11-claude/DOOR-STAGING1-a-r3-5101.md`: under BLOCKING "**None.**"; last line "SAFE".
    - Door 5102, `exchange/session-2026-10-11-claude/DOOR-STAGING1-b-r3-5102.md`: "**Verdict: SAFE.** The new line catches my D11, a case-only change is a true change on the gate's PostgreSQL, the SQL is unchanged, and nothing is blocking."; under BLOCKING "**None.**"; last line "SAFE".
  - **Every byte the re-key moved, before → after (`35b4a07cf`).**
    - The file: `db/migrations/0129_a_staged_event_is_kept.sql` → `db/migrations/0131_a_staged_event_is_kept.sql`.
    - Inside it:
      - line 1, `-- 0129_a_staged_event_is_kept.sql` → `-- 0131_…`;
      - the self-record, `VALUES ('0129', …)` → `VALUES ('0131', …)`;
      - the number paragraph, "THE NUMBER IS PROVISIONAL: 0129 …" → "THE NUMBER IS 0131, KEYED FOR THE LANDING ORDER …", which names main's 0129 (HARDENER-1 at `659efeedd`), AC-10's 0130 and the history 0131 → 0129 → 0131;
      - the record paragraph, "(0129, provisional)" → "(0131, provisional)";
      - the mid-fold clause, "Before 0129" → "Before 0131".
    - No `COMMENT ON` names the number, and the SQL is unchanged.
    - `test_migrations.py`:
      - the key `"0129": []` → `"0131": []`;
      - its comment block, 0129 → 0131 on three lines, the probe name included;
      - a dated RE-KEYED note, +4 lines, with the block still directly above the key (`_authorization_comments()['0131']`: 31 lines, both `named=` probes cited);
      - the round-2 anchor notes, 0129 → 0131 in three places.
      - No `"0129"` key of this unit remains. This unit has no `KNOWN_WIDENINGS` row.
    - `db/apply_harness.py`, 7 occurrences: `probe_0129_staged_event_is_kept` → `probe_0131_…` (definition and call), its docstring, the marker `n-harness-0129` → `n-harness-0131` (×2), the assertion message and the print line.
    - Test comments and docstrings, 0129 → 0131: `test_staging_kept` 6, `test_schema_immutability` 3, `test_console_quarantine` 2, `test_damper` 2, `test_api` 1, `test_console` 1, `test_drain_worker` 1, `test_human_act_actor` 1, `test_criteria_expand` 1.
    - `ARCHITECTURE_MAP.md`, regenerated on the branch: the row `0129_a_staged_event_is_kept.sql` → `0131_…`. The count stays 129 on this branch.
    - No PS line: `exchange/PROVISIONAL_SETTINGS.md` is untouched by this unit.
  - **Door 5101's round-3 A1 and A2 (`c20efe0d4`).** Comments and docstring only.
    - The reader sentence cites each branch site: "(:374, branching at :393-394; :681, branching at :655-657 in `_source_stage`)". It adds that, outside its population, 0127's SQL functions also branch on `s.folded` (`0127:308-309`, `:349-350`).
    - FOLD-ROLE-1 is cited with its file, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md`, as "ruling 262's three closures … — plus, added by the hand, the `spine.tenants.synthetic` flip guard".
  - **The ALWAYS anchor (`434261a55`): 108 → 112.**
    - Definition, the test's own: over every `db/migrations/[0-9]*.sql`, `sqltext.strip_comments`, then the sum of `re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE)`; RLS the same with `ENABLE\s+ROW\s+LEVEL\s+SECURITY`.
    - Measured with that stripper (`scratchpad/5100/anchor_5100.py`) over AC-10's probe at `d7e6c0bd2` plus 0131: "probe corpus: 130 migrations (0001..0130), ALWAYS 110, RLS 64", "0131 alone: ALWAYS 2, RLS 0", "merged: 131 migrations, ALWAYS 112, RLS 64".
    - Dated in the assertion's three places. RLS stays 64.
    - On this branch alone, by construction, as on AC-10's: `Ran 10 tests in 0.466s`, `FAILED (failures=2)`, "AssertionError: 108 != 112 : the ENABLE ALWAYS TRIGGER anchor moved." and L3, "Lists differ: [… 128, 131] != [… 128, 129]".
    - No other count the branch's tests pin moves: 0131 adds no table, foreign key or policy.
  - **The scratch merge, its conflicts and their resolution.** Merging this tip into AC-10's probe (`d7e6c0bd2`, which is main `659efeedd` merged with AC-10's `77b93485c`) with `git merge --no-ff --no-edit` conflicts in exactly three files; everything else merges clean:
    - `exchange/CHECKER_CHANGES.md` (1 hunk): kept whole, the probe's side first (main's HARDENER-1 entry and AC-10's entry), one blank line, then this entry.
    - `packages/spine/tests/test_migrations.py` (4 hunks), each with the probe's side first:
      1. the `"0129"` and `"0130"` blocks, then this unit's `"0131"` block, at the end of `ALLOWED_WEAKENINGS`;
      2. `_WEAKENING`'s notes;
      3. the docstring paragraphs, separated by a blank line;
      4. the probe's anchor comments, then this unit's, over ONE assertion: this unit's `112`. The probe's `110` is dropped, because two assertions on one count cannot both hold.
      - Afterwards there is one key per number, each with its own block: `"0129"` 17 lines, `"0130"` 78, `"0131"` 31.
    - `ARCHITECTURE_MAP.md` (3 hunks: the file count, the migration count, and the rows with their Total): this is a generated file, so it is regenerated in the probe. It then differs from the probe's own map only by this unit's additions:
      - `**165 files**` (156) → `**166 files**` (157);
      - `- test_staging_kept.py` added;
      - `**130 migrations**` → `**131 migrations**`;
      - the `0131_a_staged_event_is_kept.sql` row added;
      - Total ALWAYS 95 → 97.
    - The resolution is scripted in `scratchpad/5100/resolve_5100.py`, which reuses maker 5021's rule.
  - **Doors owed:** door 5101 and door 5102, round 4, on `bbdc90fe2..HEAD` and on the scratch merge.
  - **The revert line, literal, newest first:** the commit that appends this note, then `434261a55 c20efe0d4 35b4a07cf bbdc90fe2 7fc76897c 1a7b60b26 3211a5fdc 63f3b176b 863156d65 d8d36fda4 baae1065f 1dee061cd 73fca73fd b394962ed c9e6976f5 f4d04d383 38953d2e0 ac65f5420 3ba5bdb15 5bbe1a0b8 eaf45f0a0 a407bf57e 8313f1f98 a6ca72fe4 2f90f0999`. With 0131, never alone. No reversal has been run.
- **ROUND 6, 2026-10-13 (maker 5100, on `593176d83`): door 5101's round-4 A1 and A2 cured in comments only (`b170850df`).**
  - **The round-4 verdicts:**
    - Door 5101, `exchange/session-2026-10-11-claude/DOOR-STAGING1-a-r4-5101.md`: under BLOCKING "**None.**"; last line "SAFE".
    - Door 5102, `exchange/session-2026-10-11-claude/DOOR-STAGING1-b-r4-5102.md`: "**Verdict: SAFE.**"; "RULING 123: `[]`"; last line "SAFE".
  - **The SQL did not move.** 0131's text from `BEGIN;` is byte-equal to `593176d83`'s (1226 = 1226 bytes), and its comment-stripped SQL is equal.
  - **The file's digest moves, because the header moved:** sha256/16 `d64c8817dbabeaa4` → `c429cad1bbebb4e9`. The apply harness reconciles the new digest into `spine.schema_migrations.file_sha256` at apply time.
  - **A1: every line citation into a `.py` file is now a symbol.** AC-10's 0130 adds 97 lines to `worker.py` above the cited spots, so two of them were already wrong in the tree this lands into. Before → after:
    - 0131:40 and `test_staging_kept.py`:6, "`worker.py`'s re-entry probe (:924-926)" → "`worker.py`'s `_LIVE_RATIFICATION` (its closing `NOT s.folded` clause)";
    - "`notify/correction.py`'s pending-correction read (:383-385)" → "`notify/correction.py`'s `correction_holds` (`AND NOT folded`)";
    - "`triage/ratify.py`'s staged-ratification count (:280-282)" → "`triage/ratify.py`'s `ratify` (its staged count, `AND folded = false`)";
    - "`triage/handoff.py` … (:374, branching at :393-394; :681, branching at :655-657 in `_source_stage`)" → "(`_proof_status`; `_source_read`, whose rows `_source_stage` branches on)";
    - 0131:111-113, "its UPDATE (`store/fold.py` :480) … the poison path's flip (`:506`)" → "`store/fold.py`'s `fold_staging` seal flip (the `UPDATE … SET folded = true` after its `spine.events` INSERT) … its poison path's flip (the same UPDATE after the `staging_quarantine` INSERT)";
    - 0131:115, "`worker.beat` records it as a named error (`worker.py`:1741-1742)" → "`worker.py`'s `beat` records it as a named error in its per-organ `except Exception as exc:  # noqa: BLE001 — one organ, never the beat`".
    - Kept: the citations into a landed migration (`0127`:308-309, :349-350).
    - Each symbol was grepped at the same name on the branch and on the merged probe tree (`23b1b72d9`):
      - `_LIVE_RATIFICATION` at :919 → :1014;
      - its `NOT s.folded` line at :926 → :1021;
      - the `noqa` line at :1741 → :1836;
      - `correction_holds` :234, `ratify` :72, `_proof_status` :363, `_source_stage` :625, `_source_read` :674 and `fold_staging` :208, each the same on both trees.
  - **A2.**
    - 0131:90-91, "From this migration (0131, provisional)" → "(0131, keyed for the landing order)".
    - `test_migrations.py`: a dated line inserted above the 0131 block's "the number is provisional and moves at landing", nothing removed: "(DATED 2026-10-13, round 6: the number below was provisional in rounds 1-4; it is keyed 0131 since round 5, for the landing order.)".
    - The block is still directly above its key (`_authorization_comments()['0131']`: 33 lines, both `named=` probes cited).
  - **Checks:**
    - with docstrings stripped, the ASTs of `test_staging_kept.py` and `test_migrations.py` are identical to `593176d83`'s;
    - both files compile;
    - `archmap --check` is byte-equal.
  - **Doors owed:** doors 5101 and 5102, round 5, on `593176d83..HEAD` and on the probe rebuilt at this tip.
  - **The revert line, literal, newest first:** the commit that appends this note, then `b170850df 593176d83 434261a55 c20efe0d4 35b4a07cf bbdc90fe2 7fc76897c 1a7b60b26 3211a5fdc 63f3b176b 863156d65 d8d36fda4 baae1065f 1dee061cd 73fca73fd b394962ed c9e6976f5 f4d04d383 38953d2e0 ac65f5420 3ba5bdb15 5bbe1a0b8 eaf45f0a0 a407bf57e 8313f1f98 a6ca72fe4 2f90f0999`. With 0131, never alone. No reversal has been run.

*Note, 2026-10-12, before entries 32a–32e (provisional, MB-1). Maker 5080 wrote these in its own branch `claude/mb1-recut-5080`, under the founder's ruling 235 (`exchange/RULINGS_2026-10-11.md`, in the orchestrating hand's checkout, not yet on `main`): the maker writes the register entries inside the landing branch.*
- **The numbers are provisional.** `main` (`a2eed0dfb`) ends at entry 31 and its DL1 note. The EM-1 re-cut carries its own 32a–32c and J6 its own 32, and the hand numbers all of them at landing.
- **The unit.** MB-1, the receipt's door (the founder's ruling 144, `exchange/RULINGS_2026-09-30.md:154`). It was built on 2026-10-01 over r17 `d3c31be4c` and is re-cut here onto `main` by `git cherry-pick -x` of its ten own commits. Each re-cut commit names its old sha in its last line.
- **The commit map, old → new:**
  - witness maker 4766: `858887d9b` → `aa3d4f281` (journey 1), `8dfae0daf` → `5e7839e2e` (`test_member_door`), `37c76b59c` → `c7464ab08` (the deflection tooth), `151d4c83f` → `a6cd038ac` (the preflight REPLACE), `5364070bd` → `9eff425d9` (W1/W1b), `604cfc7d1` → `33082948d` (map);
  - builder 4795: `ee9df716f` → `38db00f19` (the door), `99de2f643` → `62e7d7e31` (the web link), `c9d9b1cc2` → `e176afe09` (map);
  - maker 5080: `1eb503ebb`, the map regenerated on `main`'s count;
  - the Codex lane's cure: `ed1a78abb` → `474625022`, its content and authorship kept and its message re-cut so that its basis parses;
  - maker 5080: `68e10fd35` (the cure's manifest moved to evidence), `284e8cb7a` (the re-binding), `398223c8d` (the rule-38 carry).
- **The ten non-map files are byte-equal at the old tip `ed1a78abb` and at `474625022`** (`git diff --quiet` exit 0). Every door quoted below read the OLD bytes on the old base. Their reports are carried at `evidence/doors/mb1-receipt-door-2026-10-01/`.
- **No door has read this re-cut, and no campaign door has read the cure's bytes.** Owed over the re-cut head, none run: an ordinary door, and a ruling-64(b)/123 door.

## 32a (provisional, MB-1 (i)) · 2026-10-12 — the named replay re-binds journey 1 to MB-1's bytes, and journey 1's ④, ⑥ and ⑥b assertions are replaced, enumerated (rulings 64, 89, 123 and 235; door 4819's A6 and A8; door 4818's A10)

- **What changed:** `packages/spine/tests/test_journey_1_member_reports.py` (+164 −47 from `main`) in three commits: `aa3d4f281` (4766), `474625022` (the Codex cure) and the re-binding `284e8cb7a`. The last moves `tools/stranger_sources.json` +1 −1, journey 1's digest only.
- **Old → new digest:** `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d` (the file on `main`) → `d7fee6f1287b7f35099d4587810821da53035a49f93a6f90fe7969f3efa5fe83` (the file at the re-cut head, `shasum -a 256`). The new digest equals the Codex independent verdict's expected identity. Field by field, old contract against new: the keys, `reviewed_base`, the six `required_ids` and the fourteen names in order are all equal. The only digest that differs is journey 1's.
- **This is not a words-only change** (door 4819's A6). The "(corrected …, words only, …)" tags in the file are true of their own words, but the file's assertions changed. Counted by syntax tree (an `ast.Call` whose function, a `Name` or an `Attribute`, is named `assert…` or `fail…`): 96 on `main` (= r17), 97 at `c9d9b1cc`, 98 at this head; the module still has one test.
- **Every replaced assertion, before (`main`) and after (head):**
  1. ④'s member-surface list, `main:460-461` → head `:556`, the same call with a new expected list. Before: `self.assertEqual([v for v in served if " /api/reports" in v],` / `["GET /api/reports/{report_id}",` / `"POST /api/reports", "POST /api/reports/"` / `"{report_id}/deflection-rendered"], …)`. After: `["POST /api/reports", "POST /api/reports/"` / `"{report_id}/deflection-rendered"]`. It now refuses the retired read coming back.
  2. ④'s nowhere probe, `main:467` → head `:562`. Before: `nowhere = self.client.get(f"/api/reports/{uuid.uuid4()}")`. After: `nowhere = self.client.get("/r/" + "A" * 43)`. The `assertEqual(nowhere.status_code, 404, nowhere.text)` beside it is unchanged.
  3. ④'s "her id reads as nothing", `main:469-472`, struck. Before: `self.assertEqual(` / `self.client.get(f"/api/reports/{receipt['report_id']}").json(),` / `nowhere.json(), "the member surface's read told her report apart from one that does not exist")`. After, three assertions at head `:567-579`:
     - `self.assertEqual((opened.status_code, _page_texts(opened.text)), (200, received), …)`, her receipt opened on a second client;
     - `for kept in (OKAFOR, SEAT, HALL, "outlet", first, receipt["report_id"], receipt["receipt"]): self.assertNotIn(kept, opened.text, "her receipt page discloses fixture data")`;
     - `self.assertEqual((by_id.status_code, by_id.text), (nowhere.status_code, nowhere.text), …)`, her report id at `/r/`, compared as raw text where the old one compared `.json()`.
  4. ①, added at head `:470`: `self.assertIsNotNone(receipt.get("receipt"), …)`.
  5. The census sweep's ids, `main` `ids = {…, "token": receipt["report_id"]}` → head `:644` `…, "receipt": receipt["receipt"]}`. The sweep now asks `GET /r/{receipt}` with her real receipt and raw-checks that page, where at r17 it asked a flat 404.
  6. ⑥/⑥b's `untold`, `main:621-627`, called four times (`:678`, `:694`, `:702`, `:738`), struck. Before: `self.assertEqual((r.status_code, r.json()), (404, nowhere.json()), f"her read {when} is not the answer an id that names no report gets")`. After: `shown`, head `:728-740`, called five times (`:790`, `:810`, `:820`, `:833`, `:852`):
     - `self.assertEqual((r.status_code, _page_texts(r.text)), (200, texts), …)`;
     - `for kept in (OKAFOR, SEAT, "boiler", "smoke", fire, HALL, smoke["report_id"], smoke["receipt"]): self.assertNotIn(kept, r.text, f"her status page {when} discloses fixture data")`.
  7. ⑥b's `told`, `main:714-720`, struck. Before: `self.assertEqual((told.status_code, told.json()), (200, {"state": "reentered_triage", "words": self.api.REENTERED_TRIAGE}))` and `for kept in (OKAFOR, SEAT, "boiler", "smoke", fire): self.assertNotIn(kept, told.text, …)`. After: `shown("once her card is back in triage", page(door.REENTERED_TRIAGE, private))` at head `:833`. Its raw loop is a superset of the struck one (it adds `HALL`, the report id and the receipt).
- **What the struck assertions refused, and what refuses it now.** `untold`'s whole-answer equality refused any disclosure at four steps. At `c9d9b1cc`, `shown` compared only `<p>`/`<h1>` text, and door 4819's σ3 and σ3b (a card id in a `<span>` on the reopened or the not_campus page) passed every test (its B1). The Codex cure moved the raw loop into `shown` at all five calls. On this branch, in a scratch copy, by maker 5080:
  - σ3 is red in journey 1 at `:820` via `:738` ("her status page before her card is back in triage discloses fixture data") and in `test_member_door` M5 at `:499`.
  - σ3b is red in journey 1 at `:810` via `:738` and in M5 at `:489`.
  - A report id in a hidden `<span>` on every status page is red in journey 1 at ④ (`:573`) and in M1 (`:248`) and M5 (`:463`).
  - Keyed to the not_campus, reopened and returned pages only, the same leak is red in journey 1 at `:810` via `:738`.
  - Each was restored, and `cmp` against the head's blobs exited 0.
  - **The ceiling stays:** the loop excludes known fixture values. It does not prove that the page shows nothing else (the Codex verdict's own words: "Known-fixture raw exclusions do not prove universal HTML noninterference").
- **Ruling 123 (`exchange/RULINGS_2026-09-30.md:15`), its five conditions as entry 28 lists them, each with its evidence:**
  1. **An ordinary door signed the changed file: not met.** Door 4818 signed `ed6c17f0…` at `c9d9b1cc` only, and wrote: "B1's cure must not touch this file; if it does, this signature lapses." (`DOOR-4818.md:185`). The cure touches it. Owed: an ordinary door on `d7fee6f1…` (or on the bytes resolved with EM-1, below).
  2. **A second door answered NO: not met.** Door 4819 answered "**Answer to ruling 123's question: YES.**" (`BYPASS-4819.md:138`), on B1. Its cure (`:215-218`): `shown` asserts raw non-disclosure at every step, then the digest is re-cut with an ordinary door on the new bytes, "and this question answered again". The first part is in `474625022`. The rest is owed.
  3. **One digest per changed bound file:** one, journey 1's (the field check above).
  4. **The refusal recorded first:** `tools/stranger.py::check_source` at `68e10fd35`, 05:40:25 IST: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`. After the edit, 05:40:35 IST: `PASS: 14 files, required_ids 6 reviewed_base ac26388c`. Both are in `284e8cb7a`'s body.
  5. **A register entry, a revert path and the digest:** this entry, and the revert and the digest below.
- **Disclosed:**
  - **The digest is valid on this base only.** The EM-1 re-cut (`claude/em1-recut-5072`) also rewrites journey 1's module docstring, in a block that conflicts with MB-1's (one `git merge-file` conflict; door 4819's A1). Whichever lands second hand-resolves the docstring and owes a fresh re-binding on the resolved bytes, with an ordinary door on them.
  - **Door 4704's ceilings, as entry 23 carries them** (door 4819's A9). `reviewed_base` `ac26388c` names the original review's base. The contract's only guard is review.
  - **Not run here:** `packages.spine.tests.test_stranger`. It was not on maker 5080's list.
- **Revert:** `284e8cb7a` reverts WITH or AFTER `474625022` and `aa3d4f281`, never before them, newest first: `git revert 284e8cb7a 474625022 … aa3d4f281`, with the rest of the unit. `284e8cb7a` alone leaves `check_source` refusing journey 1. Journey 1 reverted alone leaves the contract binding bytes that are no longer there. No reversal has been run.
- **Digest:** the next digest after the landing.

## 32b (provisional, MB-1 (ii)) · 2026-10-12 — the route census inside journey 1: the session-less pin swaps the member's read for the receipt's door, 23 → 23 (rulings 64, 89 and 235; PLAN-V2 D-10 (2); door 4818's A10)

- **This is the route census.** The brief that ordered these entries calls it "the human-act census". MB-1 touches no human-act census: `test_human_act_actor.py` is not in its diff. The census that moves is the session-less route pin.
- **What changed:** in `aa3d4f281` (4766), journey 1's `SESSIONLESS`. Before, `main:183`: `"GET /api/reports/{report_id}",`. After, head `:217`: `"GET /r/{receipt}",`, under a dated `#:` comment. Read by syntax tree, the set is 23 → 23: the only removal is `GET /api/reports/{report_id}`, and the only addition is `GET /r/{receipt}`. ④'s exact member-surface list moves with it (32a, item 1).
- **Why:** ruling 144. The read keyed by a report id the open queue serves to anyone is replaced, one for one, by the capability only her receipt carries. The product commit `38db00f19` deletes the old route and serves the new one under the same name, `report_read`.
- **The doors, on the old bytes:**
  - *Bypass:* door 4819: "By AST, 23 → 23: removed only the old read, added only `GET /r/{receipt}`." It cross-ran the test's own rule both ways and found "The move equals the product's one-for-one route replacement. It is necessary and minimal." (`BYPASS-4819.md:42-47`). Of ④'s list: "It refuses strictly more than before: it now refuses the retired read's return." (`:48-49`).
  - *Ordinary:* door 4818 judged the change as behaviour and named it D-10 (2), owed in the landing with the bypass door's NO (`DOOR-4818.md:186-187`, A10 at `:278`).
  - *On this re-cut:* none.
- **Revert:** with MB-1's route, never alone. Reverting `aa3d4f281` without `38db00f19` leaves the pin naming a route the app no longer serves.
- **Digest:** the next digest after the landing.

## 32c (provisional, MB-1 (iii)) · 2026-10-12 — `test_disposition_preflight`: the reporter's read becomes her receipt's status, REPLACE (rulings 64, 89 and 235; PLAN-V2 D-10 (3); door 4818's A10)

- **What changed:** `packages/spine/tests/test_disposition_preflight.py` (+28 −11), commit `a6cd038ac` (4766). `test_reporter_read_keeps_its_existing_triage_only_scope` is replaced by `test_the_reporters_status_opens_only_through_her_receipt`. The intake and the interleaved console reads (`self.read(card)`) are kept. The module still has 6 tests. Its assertion calls go 47 → 50, and this method's go 4 → 7 (counted as in 32a).
- **Struck, verbatim** (`main`):
  1. `:157` `self.assertEqual(self.client.get(f'/api/reports/{report}').status_code,200)`, after the verdict-error return;
  2. `:159`, the same, after a console read;
  3. `:164`, in a loop over `('active','closed_not_campus')`: `self.assertEqual(self.client.get(f'/api/reports/{report}').status_code,404)`, executed twice.
- **Added, verbatim** (head):
  1. `:155` `self.assertIsNotNone(receipt,"the web receipt carries no key to her report's status")`;
  2. `:170` and `:172` `self.assertEqual(status(),(200,page(door.REENTERED_TRIAGE,private)))`, which replace struck 1 and 2;
  3. `:176` `self.assertEqual(status(),(200,page(drafted(door.DRAFTS['routed']),drafted(door.NO_NEED_TO_REPORT_AGAIN),private)))`, where struck 3 asserted a 404 at `active`; the fixture now also sets `resolve='owner_assigned'`;
  4. `:180` `self.assertEqual(status(),(200,page(door.SEATED['not_campus'],drafted(door.DRAFTS['not_campus']),private)))`, where struck 3 asserted a 404 at `closed_not_campus`;
  5. `:181` `self.assertEqual(status(f'/r/{report}'),(404,page(door.REFUSED)))`, her report id at the door.
  The unchanged line is `:153` `self.assertEqual(r.status_code,200,r.text)`.
- **Why:** ruling 144. The two 404s asserted the old read's triage-only scope, which the receipt's door replaces with a status at every state.
- **Strength.** Each struck status code is now a whole-paragraph comparison at the same step. **Disclosed ceiling, measured by maker 5080:** `status()` compares `_page_texts` only, with no raw exclusion. With a report id leaked in a hidden `<span>` on the not_campus, reopened and returned pages, this module stayed `Ran 6 tests` / `OK`. Journey 1's `shown` and `test_member_door`'s `_says` refuse that leak (32a).
- **The doors:** **no door has judged this replacement as a checker change.** Door 4819: "**Register (iii)/(iv), the deflection and preflight rewrites.** Not judged. They were only run as readers under σ3/σ3b." (`BYPASS-4819.md:262`). Door 4818 used the tooth as a reader of its sabotages (`DOOR-4818.md:35-36`, `:88-101`) and named the entry owed (A10, `:278`). Owed: an ordinary door and the ruling-64(b) door.
- **Revert:** with MB-1's route. Against `main`'s app, the new method is red at its `assertIsNotNone`, and the old one is red against MB-1's app.
- **Digest:** the next digest after the landing.

## 32d (provisional, MB-1 (iv)) · 2026-10-12 — `test_deflection_channel`: the channel-neutral read-back reads her receipt's page (rulings 64, 89 and 235; PLAN-V2 D-10 (4); door 4818's A10)

- **What changed:** `packages/spine/tests/test_deflection_channel.py` (+30 −8), commit `c7464ab08` (4766), inside `test_nonweb_successful_reentry_readback_remains_channel_neutral`, which keeps its name. The module still has 12 tests and 43 assertion calls. The method has 5 before and 5 after (counted as in 32a).
- **Struck, verbatim** (`main`):
  1. `:258` `self.assertEqual(self.client.get(f"/api/reports/{report}").status_code, 404)`, an SMS report before its return;
  2. `:267` `self.assertEqual(response.status_code, 200, response.text)`;
  3. `:268-269` `self.assertEqual(response.json(), {"state": "reentered_triage",` / `"words": self.api.REENTERED_TRIAGE})`;
  4. `:270` `self.assertEqual(self._snapshot(report), before)`;
  5. `:271` `self.assertEqual(self.client.get(f"/api/reports/{uuid4()}").status_code, 404)`.
- **Added, verbatim** (head):
  1. `:262` `self.assertIn(ride_back.SAFETY, self.client.get("/r/x").text, "there is no receipt's door to read a status at")`;
  2. `:275` `self.assertEqual(self._snapshot(report), before)`, now inside `read()`, so it runs around both reads where it ran around one (it replaces 4);
  3. `:280-282` `self.assertEqual(read(report), (200, page(drafted(door.DRAFTS["received"]), drafted(door.NO_NEED_TO_REPORT_AGAIN), private)))`, which replaces 1: the received page where a 404 was;
  4. `:289-290` `self.assertEqual(read(report), (200, page(door.REENTERED_TRIAGE, private)))`, which replaces 2 and 3;
  5. `:292-293` `self.assertEqual((nowhere.status_code, _page_texts(nowhere.text)), (404, page(door.REFUSED)))`, a signed link over no report, which replaces 5.
- **Why:** ruling 144. The read-back opens by receipt (`door.token(self.tenant, report)`), whatever channel the report came by.
- **Strength, and the one narrowing, disclosed.** Struck 3 was whole-answer equality on a JSON body, so any extra field was refused. Added 4 compares `<p>`/`<h1>` text only. **Measured by maker 5080:** with a report id leaked in a hidden `<span>` on the returned page (and the not_campus and reopened pages), this module stayed `Ran 12 tests` / `OK`. Journey 1's `shown` at `:833` refuses a returned-page leak, and so does `test_member_door`'s `_says` for the states M5 reads. Witness maker 4766 claims the method's unique σ, the read restricted to `member_web`, is refused by it alone (`evidence/makers/mb1-receipt-door-2026-10-01/WITNESS-MAKER-4766.md`). That claim is not re-driven here.
- **The doors:** **none has judged it as a checker change.** The judgment is door 4819's `:262`, quoted in 32c. Door 4818 used it as a reader (`DOOR-4818.md:35`, `:90`, `:100`). Owed: an ordinary door and the ruling-64(b) door.
- **Revert:** with MB-1's route. The new method is red against `main`'s app at its first `assertIn`.
- **Digest:** the next digest after the landing.

## 32e (provisional, MB-1 (v)) · 2026-10-12 — the Codex lane's strengthening: journey 1's `shown` asserts raw non-disclosure at all five calls, and `test_member_door` requires a per-receipt raw-exclusion fixture (`_page_absent`) (door 4819's B1 cure; THIRD STOP §C.5 (b)–(c); rulings 64, 89 and 235)

- **What changed:** commit `474625022`, the Codex checkpoint `ed1a78abb` (author Codex, 2026-10-02) re-cut. It touches three files: `receipt_door.py` +8 −6 (comments and docstring only; its executable syntax tree is unchanged, by the Codex lane's static check and investigator 5073's), journey 1 +18 −13 and `test_member_door.py` +23 −9. The sha256 values are in the commit body. This entry covers the two test files.
- **Journey 1, `c9d9b1cc` → head:**
  - `shown`, before: the `(200, _page_texts(r.text))` comparison alone, with the message "…does not say where her report is, in its words and no others". After: the same comparison, its message "…in its paragraph/heading words", plus the raw loop of 32a item 6 at all five calls. Door 4819 called the two old phrases false (`BYPASS-4819.md:213`). They are gone.
  - `told`'s separate loop, before: `told = shown(…)` then `for kept in (OKAFOR, SEAT, "boiler", "smoke", fire): self.assertNotIn(kept, told.text, "her read says more than that her report is back")`. After: removed, because `shown`'s loop is its superset at that step.
  - ④, added: the seven-value raw loop on the page opened on another client (32a item 3).
  - `_page_texts`'s docstring now names its ceiling ("It cannot establish raw HTML non-disclosure"; door 4819's A5).
  - Assertion calls: 97 → 98.
- **`test_member_door`, `c9d9b1cc` → head:**
  - `setUp` gains `self._page_absent = {}`.
  - `_file` registers, for every receipt it mints, `(receipt, card_id, report_id, reporter, words, T1, living.SEAT, living.DESK, living.HALL)`.
  - `_says`, before: `for word in absent: self.assertNotIn(word, r.text, …)`. After: `self.assertIn(receipt, self._page_absent, "the page has no raw non-disclosure fixture")`, then `for word in (*self._page_absent[receipt], *absent): …`.
  - M5's markup case gains `absent=("space-loop-wing",)`.
  - M5's hand-made second-campus receipt is registered explicitly: `(second_receipt, str(t2_card), t2_report, t2, "A fictional second campus report.")`.
  - Assertion calls: 51 → 52. The module still has 6 tests. No positive comparison changed (the Codex static check; the `assertEqual` lines are unchanged in the diff).
- **Why:** door 4819's B1 cure (1), and THIRD STOP §C.5 (b) and (c) (`HANDOFF-2026-10-01-usage-limit-stop.md:164`, in the records checkout).
- **The reds this strengthening exists for, run for the first time** (maker 5080, a scratch copy of this head, each restored and `cmp`-equal to the head's blobs):
  - σ3, σ3b and the report-id leaks, as in 32a;
  - **the missing-registration control:** with the second campus's registration removed, M5 is red at `:562` via `_says` `:187`, with the message "the page has no raw non-disclosure fixture".
  - Unsabotaged, at this head: `test_member_door` `Ran 6 tests` / `OK`, journey 1 `Ran 1 test` / `OK`.
- **The doors:** **no campaign door has read these bytes.** The Codex lane's independent reviewer passed the *proposal* "for ordinary three-file authoring and a local maker checkpoint", and it "grants no runtime, binding, product acceptance or landing authority" (`evidence/makers/mb1-receipt-door-2026-10-01/CODEX-MB1-FINITE-CURE-INDEPENDENT-VERDICT-2026-10-02.md:3`). A maker's red is not a door's. Owed: the ordinary door and the ruling-64(b)/123 door, which re-ask door 4819's B1 on these bytes.
- **Revert:** `474625022` reverts only with or after `284e8cb7a`, newest first. Alone it restores journey 1's `ed6c17f0…` bytes, which the contract at `284e8cb7a` refuses. It also restores 4818's B1 sentence in `receipt_door.py`. No reversal has been run.
- **Digest:** the next digest after the landing.

*Correction, 2026-10-12, round 2 (maker 5080), pointing back to 32a and 32e (provisional, MB-1). Two lines above say more than the record holds. Under the append-only rule they stand as written, and these lines correct them.*
- **32a's "Not run here: `packages.spine.tests.test_stranger`. It was not on maker 5080's list." is stale** (door 5088's A2, `exchange/session-2026-10-11-claude/journeys/DOOR-MB1-b-5088.md` in the orchestrating hand's checkout). Maker 5080 ran it at `98d3f142b`, with the round-1 re-binding in place: `Ran 34 tests in 6.794s` / `OK`. Doors 5088 and 5087 each ran it there too: `Ran 34 tests in 5.043s` / `OK` and `Ran 34 tests in 4.819s` / `OK`.
- **The Codex pick `474625022`: its message says more than its evidence in two places** (door 5088's A3). This is a record of the message, which history keeps unchanged; the hand's landing message carries the exact words.
  - Its body says "Nothing had ever run on these bytes before this branch." That sentence's source, investigator 5073, said "in any record I found" (`exchange/session-2026-10-11-claude/journeys/INV-MB1-STATUS-5073.md`, in the orchestrating hand's checkout). The true claim is narrower: no run on these bytes is in any record either hand found.
  - Its last line, `(cherry picked from commit ed1a78abb92bc3299539648a7369d1f5227869e2)`, was written by maker 5080, not by git. The pick was made with `git cherry-pick --no-commit`, which writes no such line, and then committed with the author and date kept. The message does not say so; maker 5080's round-1 report does.

*Round 2, 2026-10-12 (maker 5080), under entries 32a–32e (provisional, MB-1; ruling 235). This note changes no line above. It answers two fresh doors over `98d3f142b`. Both reports are in the orchestrating hand's checkout, untracked there and not carried here: `exchange/session-2026-10-11-claude/journeys/DOOR-MB1-a-5087.md` and `…/DOOR-MB1-b-5088.md`. Line numbers in 32a–32e refer to `98d3f142b`; the ones below refer to this branch's round-2 head.*

- **The verdicts, verbatim.**
  - *Ordinary door 5087:* "**Verdict: SAFE.** I found no blocking finding." BLOCKING "**None.**" Last line `SAFE`.
  - *Ruling-123 and ruling-64(b) door 5088:* "## RULING 123 ANSWER" / "YES". Last line `REFUSED`, with two blocking findings:
    - "**B1. Ruling 123 / register 32a: journey 1's `shown` admits a spec-forbidden disclosure that main's `untold`/`told` refused, and no module at the tip refuses it.**"
    - "**B2. Ruling 64(b) / register 32d: `test_deflection_channel`'s narrowing weakens a checker.**"
  - Door 5087's A2 found two more surviving shapes: the report id spelled as `uuid.hex`, and the card id in a response header.
- **What changed, by commit:**
  - `cc0f717eb`: journey 1 and `test_member_door`, B1 and 5087's A2;
  - `07ca60559`: deflection and preflight, B2 and 5088's A4;
  - `8df989ea3`: M5's returned case, 5087's A3;
  - `3738c2061`: words in `receipt_door.py`, 5087's A4 and 4818's A5;
  - `b1dea6292`: one docstring sentence, 5087's A8;
  - `324283015`: the re-binding;
  - `a8fb39ad1`: the dated corrections above, 5088's A2 and A3.
- **Every changed assertion, before and after.** Round 2 removes no assertion. The only removed lines are three import lines widened to import more names, one docstring line re-wrapped, and the contract's old digest (`git diff 98d3f142b HEAD -- packages tools`). So "before" is the assertions kept unchanged beside each addition.
  - *Assertion calls, counted as in 32a:* journey 1 98 → 102 (still 1 test); `test_member_door` 52 → 54 (6 tests); `test_deflection_channel` 43 → 45 (12); `test_disposition_preflight` 50 → 52 (6).
  - *Journey 1, ④'s opened page.* Before: `self.assertEqual((opened.status_code, _page_texts(opened.text)), (200, received), …)` and the seven-value raw loop, both kept. Added at `:615-619`: `self.assertEqual(opened.text, _page_html(received), "her receipt page carries bytes beyond its words")` and `self.assertEqual(sorted(opened.headers.multi_items()), _page_headers(self.api, _page_html(received)), "her receipt page carries a header beyond its own")`.
  - *Journey 1, `shown`, at all five calls.* Before: the words comparison and the eight-value raw loop, both kept. Added at `:788-794`: `self.assertEqual(r.text, _page_html(texts), f"her status page {when} carries bytes beyond its words")` and `self.assertEqual(sorted(r.headers.multi_items()), _page_headers(self.api, _page_html(texts)), f"her status page {when} carries a header beyond its own")`.
  - *The helpers.* `_page_html` (`:295`) builds the page's exact bytes from the expected sentences through `ride_back._html`'s shell. It does not call `receipt_door.render`, so a change inside the renderer cannot move the expectation with it. Its `ponytail:` names the ceiling: the shell is shared, so a change inside the shell moves both sides. `_page_headers` (`:323`) is the route's three page headers plus content type and length, and nothing else.
  - *`test_member_door`'s `_says`, every M-case.* Before: the words comparison, the `_page_absent` registration assertion and the raw loop, all kept. Added at `:197-202`: the same two assertions as `shown`.
  - *M5's returned case* (`:514-526`, new): a report filed, its card moved to `triaged`, a `card.reterminalized {"verdict_error": true}` staged, then `self._says(receipt, _page(door.REENTERED_TRIAGE, private), "back in triage after a verdict error")`.
  - *Deflection's `read()`.* Before: `self.assertEqual(self._snapshot(report), before)`, kept, and the caller's words comparisons, kept. Added at `:282-287`: `self.assertEqual(response.text, _page_html(_page_texts(response.text)), "her status page carries bytes beyond its words")` and `self.assertEqual(sorted(response.headers.multi_items()), _page_headers(self.api, response.text), "her status page carries a header beyond its own")`. With the caller's words compare, that is the whole page, as main's whole-answer JSON equality (`main:268-269`) was. It is stronger than door 5088's example of equality with a web report's page, because it refuses an addition on either channel.
  - *Preflight's `status()`.* Before: it returned `(status_code, _page_texts(text))` for the caller's comparisons, which are kept. Added at `:170-171`: the same two assertions.
  - *Kept by choice.* The raw fixture loops stay, ahead of the byte compare, for their specific failure message. With the byte compare in place they add no case. The maker's standing law forbids deleting an assertion, so whether to remove them is the hand's call, as a checker change.
- **Every red,** in a scratch copy of the round-2 tree with the route (`app.py`) sabotaged. Each was restored, and `cmp` against the head's `app.py` exited 0.
  - Another report's id in a hidden span on every status page (door 5088's shape):
    - journey 1 `FAILED` at `:615` (④);
    - keyed past `received`, journey 1 `FAILED` at `:865` via `shown` `:788`, "her status page of her closed report carries bytes beyond its words";
    - `test_member_door` `FAILED` (M5 `:475`).
  - Her report id as `uuid.hex` (door 5087's shape):
    - journey 1 `FAILED` at `:615`;
    - `test_member_door` `FAILED (failures=2)` (M1 `:260`, M5 `:475`);
    - preflight `FAILED` at `status` `:170`, called at `:176`.
  - Her card id in an `X-Card` header (door 5087's shape):
    - journey 1 `FAILED` at `:617`, "her receipt page carries a header beyond its own";
    - `test_member_door` `FAILED (failures=2)` (M1 `:260`, M5 `:475`).
  - Her words in a hidden span only when `source_channel <> 'member_web'` (door 5088's B2 sabotage):
    - deflection `FAILED` at `read` `:282`, called at `:292`: `"<!do[631 chars]</p><span hidden>Fictional channel fixture</sp[13 chars]tml>" != "<!do[631 chars]</p></body></html>"`.
  - Her report id on the returned page only (door 5087's A3 shape):
    - before `8df989ea3`, `test_member_door` `Ran 6 tests in 22.996s` / `OK`;
    - after it, `FAILED` at M5 `:525`, "her status page back in triage after a verdict error shows '<report id>'".
  - At `98d3f142b`, the doors measured the first four shapes green in every reader they ran: door 5088 for the other-report and channel shapes, door 5087 for the hex and header shapes.
- **The re-binding.** Journey 1's digest is `d7fee6f1287b7f35099d4587810821da53035a49f93a6f90fe7969f3efa5fe83` → `3daaecf52295e689aec5ecfcd7a806b3c2572c149e5466a7e8a9c6a11e4becc2` (56,994 bytes). `check_source` at `b1dea6292`, 07:23:07 IST: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`. After the edit, 07:23:31 IST: `PASS: 14 files, required_ids 6 reviewed_base ac26388c`. Only journey 1's digest differs; the keys, `reviewed_base`, `required_ids` and order are equal.
- **Ruling 123, re-asked over these bytes:**
  - *Condition 1* (an ordinary door signs the changed file) is asked of door 5087: does it sign `3daaecf5…`, in words?
  - *Condition 2* is re-asked of door 5088, which re-reads first and answers again.
  - *Conditions 3–5:* one digest; the refusal recorded first (above, and in `324283015`'s body); this note, the revert below and the digest.
  - The EM-1 docstring collision is unchanged (same block, one conflict). The resolved file over EM-1's journey 1 (unchanged since `50385f18f`) and this head now hashes to `74bcd2e4f9b8b4c52507e3ba5a1d5d015e156d08493ef50d4e3c24c7707fe697`, and it still owes a door and a re-binding at landing.
- **Runs at the round-2 head,** one module per call (`SPINE_TEST_WORKER=5080`, Python 3.14.3):
  - `test_member_door` `Ran 6 tests in 18.570s` / `OK`;
  - `test_journey_1_member_reports` `Ran 1 test in 20.035s` / `OK`;
  - `test_deflection_channel` `Ran 12 tests in 17.355s` / `OK`;
  - `test_disposition_preflight` `Ran 6 tests in 17.157s` / `OK`;
  - `test_stranger` `Ran 34 tests in 4.684s` / `OK`;
  - `test_suite_integrity` `Ran 6 tests in 35.039s` / `OK`;
  - `npm --prefix web test`: `Tests  375 passed (375)`;
  - `tools/archmap.py --check`: byte-equal.
- **Left to the hand at landing, not built here:**
  - door 5087's A1: the drafted matrix row M and the 3.1.1 correction must ride the landing;
  - A6: J-1.interrupted's evidence cell adds door 5087's report once it is carried;
  - A7: these entries cite ruling 235 in `exchange/RULINGS_2026-10-11.md`, absent at the base, so the records landing lands first;
  - A9: the appeals unit's items (5)–(7);
  - door 5088's A5: the digest is valid on this base only.
  - Of A8, only the docstring sentence (`b1dea6292`) is done here.
- **Revert, newest first:** this note's commit, then `git revert a8fb39ad1 324283015 b1dea6292 3738c2061 8df989ea3 07ca60559 cc0f717eb`, then round 1's list above (`98d3f142b … aa3d4f281`). `324283015` and `cc0f717eb` revert together, never one alone: either alone leaves `check_source` refusing journey 1. No reversal has been run.
- **Digest:** the next digest after the landing.

## 32 · 2026-10-11 — the appeal (ruling 252): journey 1's ⑦ walks it and its census admits the seat's two appeal routes, journey 5's sentence is corrected, the human-act census registers `appeal.py`, and the named replay re-binds journeys 1 and 5 (maker 4976; rulings 64, 89, 123 and 235)

*Written by the maker in its own branch under ruling 235; unlanded. The number is provisional: if another entry lands first, this one is renumbered at landing.*

- **What changed:** in `d79169e68` (maker 4976, "feat: the appeal through the report door (ruling 252)"):
  - `packages/spine/tests/test_journey_1_member_reports.py` (+127 −15). The fixture adds one `spine.oncall_contacts` row (the campus, `dean-rivera`). Base assertions changed, old → new: `self.assertEqual([v for v in served if "appeal" in v], [])` → the same list equal to `["GET /api/console/appeals", "POST /api/console/appeals/{appeal_id}/answer"]`, plus a new assertion that both are gated; `self.assertEqual(cur.fetchone()[0], 0)` (no appeal row at ⑦) → the same count, now taken after a stranger's refused appeal, with the message "a refused appeal was written"; `self.assertLessEqual(set(evening) | {wren, fire}, set(by_card), …)` → `… | {wren, fire, bare}`; the fire card's ordered story gains `"appeal.opened", "appeal.routed", "appeal.answered"` after `"route.resolved"`; the fire card's act list gains `("appeal.opened", "human", OKAFOR)`, `("appeal.routed", "system_job", "appeal.route")` and `("appeal.answered", "human", SEAT)`. New assertions: the stranger's anchor answers `(404, nowhere.json())`; her appeal, its receipt `contested` then `answered`, a 401 without a session and a 422 for a body naming the human; the un-anchored appeal's card and its three seals in order. The TRUNCATE refusal is kept. Four docstring passages are struck and corrected beside the old words.
  - `packages/spine/tests/test_journey_5_verifier_establishes.py` (+5 −2): words only. "nothing produces one…" is struck and corrected beside the old words.
  - `packages/spine/tests/test_human_act_actor.py` (+16 −0): `HUMAN_ACTOR_SITES` 18 → 19 keys (`appeal.py`: two mentions, `appeal.opened` and `appeal.answered`); `_HUMAN_ACT_PAYLOADS` 24 → 26 keys. Product beside it: `packages/spine/store/fold.py`'s `HUMAN_ACT_LITERALS` 24 → 26. All three counted by syntax tree at `a2eed0dfb` and at `d79169e68`.
  - In this entry's commit, `tools/stranger_sources.json` (+2 −2): journey 1's digest `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d` → `1b5b2d8d008164e8ac53e7ee55008b9ea42b6ec8c6dddbcf3b7fd2885e443f43`, and journey 5's `f81a6049022ac2bb856fdc4463b5b7fabb2b137530fbce0ec67f9f977a96057c` → `01591afc7dd4af6929c1535fca92eef0781a8c496b18ec9b4c17df0dd4ed9abb`, each the file's sha256 at `d79169e68`. `reviewed_base` (`ac26388c`), the six required ids and the other twelve digests are unchanged.
- **Why:** ruling 252 builds the appeal, and journey 1 is its end-to-end verdict. Journey 1 pinned its absence: no route naming an appeal, and zero rows. Journey 5's sentence became false in the same landing (PR-187 (1)). The fold refuses each new human act without its human, and tooth two refuses an unclassified module (sabotage S9 below).
- **Ruling 123 — its five conditions:**
  1. **The changed files signed by an ordinary door:** not yet; owed to the landing's ordinary door.
  2. **A second door answering NO in writing:** not yet; owed.
  3. **One digest per changed bound file:** two files, two digests (above).
  4. **The refusal recorded first:** before the re-binding, `check_source()` at `d79169e68` answered `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py` (Sun Oct 11 16:09:18 IST 2026, `date`); after it, `source contract OK`.
  5. **A register entry, a revert path and the digest:** this entry; the revert below; the digest after landing.
- **The guard:** the maker's edit of `tools/stranger_sources.json` was not refused (the `sed` exited 0).
- **Sabotage, each restored byte for byte:** S9 drops `appeal.opened` from `HUMAN_ACT_LITERALS`: `test_human_act_actor` is RED at `test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED` and journey 1 stays green. S1 (the anchor's owner check removed), S4 (the receipt's reason dropped), S10 (the receipt's contest hidden), S11 (no route sealed) and S12 (the un-anchored appeal reuses another card) each turn journey 1 RED.
- **Revert:** both commits, newest first: `git revert <this entry's commit> d79169e68`. Reverting either one alone turns the contract red: one leaves bytes it does not bind, the other binds bytes that do not exist. No revert has been run.
- **Digest:** the next digest after the landing.

## 33 · 2026-10-11 — the appeal's round 2: door 5011's four blocking findings cured, each with that door's own drive as its witness and red first; journey 1 moves again (a receipt token, no handle, the DRAFT mark) and the named replay re-binds it; the human-act census's `appeal.opened` fixture carries its new keys (maker 4976; rulings 64, 89, 123 and 235)

*Written by the maker in its own branch under ruling 235; unlanded. The number is provisional and follows entry 32. Doors on record: door 5011, the ordinary door over `758fafd42`, answered **REFUSED** with four blocking findings (`exchange/session-2026-10-11-claude/appeals/DOOR-APPEALS-a-ordinary.md`). Door 5013, ruling 123's second door over `758fafd42`'s re-binding, answered "NO" and "Verdict: SAFE" (`…/DOOR-APPEALS-c-ruling123.md`). The ruling-64(b) door's report was withheld by a safety classifier and is to be re-dispatched (the coordinator's word).*

- **The cures, each pointing at the door's own heading:**
  - **B1**, "The anchored appeal is a public oracle on who filed a report, and a correct guess opens an appeal in the reporter's name that swallows her own." → `c87351785`. An anchored appeal is proved by an opaque per-report token, minted when the web door admits a report and returned once in that receipt. Only its sha256 is stored, in `spine.reports.receipt_token_sha256` (migration 0129, number provisional). The appeal names nobody and is sealed `reporter-of:<report id>` with `tier` (the report's own) and `via: "receipt_token"`. No token, a wrong token and a report that does not exist give one byte-identical 404, and none writes a row.
    - Witness `test_a_GUESS_at_a_receipt_learns_NOTHING_and_writes_NOTHING`. Red at `856e29043`: `AssertionError: 200 unexpectedly found in [404, 404, 200] : a guessed identity opened an appeal on her report`. Green at `c87351785`.
  - **B2**, "The identity-only collapse swallows a contest of a different report and answers it with the first report's ids." → `856e29043`. The collapse keys on (identity, report).
    - Witness `test_a_contest_of_a_DIFFERENT_report_is_its_OWN_appeal`. Red at `758fafd42`: "a contest of B was swallowed by the contest of A". Green at `856e29043`.
  - **B3**, "The appeal branch skips the report door's damper, and its only throttle keys on a self-asserted identity: identical words from varied refs are written without limit into tables nothing may delete." → `45379e52d`. The throttle's key: inside Registry seed #19's window (24 h), an appeal collapses into the open, unanswered appeal of the SAME anchor (one report, or none) that shares EITHER its identity OR its content key. The content key is `intake/damper.py::content_key` over the words, where and when.
    - Witness `test_THIRTY_identical_appeals_under_thirty_refs_are_ONE`. Red at `c87351785`: `AssertionError: 30 != 1 : identical words under varied refs opened many appeals`. Green at `45379e52d`: one appeal, one card, two seals.
    - The false sentence at `appeal.py:55-57` is struck in place. The leg still open, varied words under varied refs, is named there.
  - **B4**, "An emergency written into an appeal gets the 911 line and nothing else: no engaged overlay, no tripwire priority, and no recorded hit." → `091192cd9`. `appeal.opened` seals `tripwire{version, hit}`. An un-anchored card is born `engaged`. An anchored card engages by `overlay_engage`'s guard, as a compare-and-swap. A hit is never held behind a quieter appeal of the same identity.
    - Witness `test_an_EMERGENCY_in_an_appeal_ENGAGES_its_card_and_SEALS_the_hit`. Red at `45379e52d`: `AssertionError: 'none' != 'engaged'`. Green at `091192cd9`.
  - **Door 5013's A1** (the ruling-215 fork; his batch item 26 pending) → `f28cbea00`. The interim sentence is "You said this was wrong. A named human holds that.". The reply now carries the DRAFT mark (door 5011's A2).
    - Red at `091192cd9`: the read showed "that: ops-lead.", and the reply raised `KeyError: 'mark'`. Green at `f28cbea00`.
- **Changed assertions, verbatim. Journey 1** (bound):
  - `contest = {"reporter_ref": OKAFOR, "content_text": …, "appeal": {"report_id": smoke["report_id"]}}` → `contest = {"content_text": …, "appeal": {"report_id": smoke["report_id"], "token": smoke["receipt_token"]}}`.
  - The one stranger probe `self.client.post("/api/reports", json={**contest, "reporter_ref": WREN})` → two probes, `{"report_id": smoke["report_id"]}` and `{"report_id": smoke["report_id"], "token": receipt["receipt_token"]}`. Each must equal `(404, nowhere.json())`.
  - `held = appeal.HELD.format(who=SEAT)` → `held = appeal.HELD`.
  - The reply's key set `("disposition", "card_id", "report_id", "words")` → `… "words", "mark")`, with `"mark": DRAFT_MARK` expected.
  - `for kept in (OKAFOR, "the first answer was wrong"):` → `for kept in (OKAFOR, SEAT, "the first answer was wrong"):`.
  - `("appeal.opened", "human", OKAFOR)` → `("appeal.opened", "human", f"reporter-of:{smoke['report_id']}")`.
- **Changed assertions, verbatim. `test_human_act_actor.py`:** `_HUMAN_ACT_PAYLOADS["appeal.opened"]` gains `"tier": "unverified", "via": "receipt_token"`. The key count is unchanged at 26.
- **Changed assertions, verbatim. `test_appeals.py`** (unlanded; the maker's own):
  - Door 5011 cited `:139-148`. There, `again = self._appeal(by, "I was never told about the annex either.", where="Loop Annex", when="last Tuesday")` → `again = self._contest(mine, "I was never told the fix had failed.")`. The old line is kept struck in a comment. The assertion it feeds is unchanged in text: `self.assertEqual((again.json()["appeal_id"], again.json()["words"], again.json()["report_id"]), (first.json()["appeal_id"], first.json()["words"], mine["report_id"]), "a second appeal inside the window was not collapsed into the open one")`.
  - `"tenant_id = %s AND opened_by = %s", T1, by)` → `…, T1, f"reporter-of:{mine['report_id']}")`.
  - The message "the collapsed un-anchored appeal birthed a card" → "the collapsed appeal birthed a card".
  - Eight anchored calls `self._appeal(by, <words>, report_id=mine["report_id"])` → `self._contest(mine, <words>)`.
  - `HELD = "You said this was wrong. A named human holds that: {}."` → `HELD = "You said this was wrong. A named human holds that."`. `HELD.format(ONCALL)` → `HELD`.
  - `self.assertEqual(r.json()["words"], HELD.format(SEAT))` → `self.assertEqual((r.json()["words"], r.json()["mark"]), (HELD, MARK), …)`.
  - The foreign campus's words "Not told." → "Nobody told me about Two Hall.", so that the content leg does not join it to the unrouted test's appeal.
  - Added: the four witnesses above.
- **The re-binding, in this entry's commit:** `tools/stranger_sources.json` +1 −1. Journey 1's digest `1b5b2d8d008164e8ac53e7ee55008b9ea42b6ec8c6dddbcf3b7fd2885e443f43` → `7da094818e21e8c00c91fb6e74c47f5770deaa1e48e76eb2210ea1f0ceaa25f0`, the file's sha256 at `f28cbea00`. Journey 5 (`01591afc…`), `reviewed_base` and the other twelve digests are unchanged.
  - **The refusal, recorded first:** over the working tree at `f28cbea00`, `check_source()` answered `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py` (Sun Oct 11 18:59:41 IST 2026, `date`). After the re-binding it answered `source contract OK`.
  - **The guard:** the maker's `sed` edit of `tools/stranger_sources.json` was not refused (exit 0).
- **Ruling 123's five conditions for this re-binding:**
  1. An ordinary door over these bytes: owed (a fresh one).
  2. A second door's NO: owed. Door 5013's NO covers `1b5b2d8d…` only.
  3. One digest for one changed bound file: met.
  4. The refusal recorded first: above.
  5. This entry, the revert and the digest.
- **Corrections to entry 32, kept beside it and never edited in:**
  - Its condition 4 named `d79169e68` for a refusal taken over the working tree that became that commit (door 5013's A2).
  - "Four docstring passages are struck": three are docstring and one is a code comment, and a fifth passage was qualified without a strike (door 5013's A3; door 5011's A9).
  - "the fire card's ordered story" is checked by membership, not order (door 5011's A9).
  - Reverting `758fafd42` alone leaves journeys 1 and 5 unbound. Reverting `d79169e68` alone leaves the index binding bytes no longer in the tree (door 5013's A5).
- **Not done and owed, as the doors named them:**
  - Varied words under varied refs (B3's open leg).
  - The release of a bare engaged card.
  - The two console sentences (door 5011's A3).
  - 0004's comment and 0003's F-4 record for the un-anchored card (A4).
  - An unheld appeal's clock (A5).
  - The person-data choice on `concerns` (A7), which is inside ruling 236's privacy boundary and goes to him.
  - The appeals read under the console reader role (A8).
  - Record-expired accepting a paused clock's policy (A10).
- **Doors owed on the cured tip:** a fresh ordinary door, a fresh ruling-64(b) door, and ruling 123's second door on this re-binding.
- **Revert:** newest first, `git revert <this entry's commit> f28cbea00 091192cd9 45379e52d c87351785 856e29043`, then entry 32's own pair. No revert has been run.
- **Digest:** the next digest after the landing.

### 33 · round-3 note — 2026-10-11 (maker 4976; rulings 64, 89 and 235)

*Appended under entry 33, which it extends and does not edit. Unlanded. The doors over round 2 (`8a8d15817`), saved verbatim in the session record at `exchange/session-2026-10-11-claude/appeals/`:*
- door 5049, the ordinary door: "**None.**" blocking and "SAFE", with nine advisories (`DOOR-APPEALS-a-r2-5049.md`);
- door 5050, the ruling-64(b) vantage over both rounds: one blocking finding and "REFUSED" (`DOOR-APPEALS-b-r2-5050.md`);
- door 5051, ruling 123's second door over journey 1 at `7da09481…`: "NO" and "SAFE" (`DOOR-APPEALS-c-r2-ruling123-5051.md`).

**Re-binding: none owed this round.** No bound file moved from `8a8d15817` to this note's commit (`git diff --stat` over the fourteen bound paths printed nothing). `check_source()` answered `source contract OK`.

- **The cures, red first, each its own commit:**
  - **5050's B1**, "The appeal branch lets something through `POST /api/reports` that the report door's damper holds back: card births past the structural cap, and invisible content that its validation refuses." → `8f3a90bf8`. `appeal.submit_appeal` runs the damper's `_validate` first; an invisible body gets the route's fixed 422. An un-anchored appeal counts against `member_web`'s cap: `damper.window_counts` adds `_APPEAL_COUNT_SQL`, run under the same per-channel lock. Past the cap it is queued in `spine.intake_overflow`, and the drain's `_open_queued_appeal` opens it.
    - Red: `(200, 'appealed') … an appeal was let past the web door's cap`.
    - Green: 40 queued, then 40 appeals after the drain.
  - **5049's A1 / 5050's A1** → `59a97554a`, witness only. Red with the anchor predicate removed: "a contest of B was swallowed by the contest of A".
  - **5050's A2** → `57b80fc3d`, witness only. Red under `coalesce(receipt_token_sha256 = %s, true)`: `(200, …appealed…) != (404, …Nothing to tell on this report.)`.
  - **5050's A3** → `5fb080e8f`, witness only. Red with the terminal guard dropped: `psycopg.errors.CheckViolation … "overlay_blocks_terminals"`.
  - **5050's A4** → `35803ca96`, witness only. Red with the exclusion widened: `[] != [('card_waiting_received',)]`.
  - **5050's A5** → `a4e61bb6f`, witness only. Three reds: an `x-seen` header ("Lists differ"), `token_urlsafe(1)` ("Regex didn't match … 'KA'"), and minutes for seconds ("the collapse outlived its window").
  - **5050's A6 / 5049's A2 and A7** → `fcc922db1`. The hand's interim, pending batch item 39: the collapse stays within one identity. Another identity's identical claim gets her own appeal on the same card. The same person's later, different claim stays collapsed and disclosed.
    - Red: "a second person's claim was folded into the first's"; and `1 != 30`.
  - **5049's A3** → `e1a5db29d`. **The maker built the path rather than stating why `appeal.routed{to}` is the escalation.** The governed handoff's pass 1d (`_APPEAL_ENGAGED`) treats the bare engaged appeal card as a manual obligation, exactly pass 1b's situation, and pass 5 pages the on-call. The 0127 guard needed no change. Its release by a named human stays owed (J-1.distress).
    - Red: `[] != [('manual_required', 'no_compatible_predecessor', 'discovery_only')]`.
  - **5049's A4** → `de8adeb00`. Red: `[False, True] != [True, False]`.
  - **5049's A5** → `3c0e5dcb1`. The digest moved to `intake_meta.content_keys` (namespace `appeal`, 0011's clock), and `concerns` holds the words only.
    - Red: `['content_key', 'uncovered_claim'] != ['uncovered_claim']`.
  - **5049's A6 and A8, 5050's A9** → `90e82925e`, words only, no witness possible.
    - The omissions this note now records: reports given no receipt (texted, queued, drained or re-admitted) can be contested only un-anchored. "Re-opens it" is read as the routed row, with the card's tuple untouched (`appeal.py`). A collapsed hit no longer leaves its tripwire unrecorded, because identical words now join as their own appeal.
  - **5049's A9** → `ec034bf99`. `web/src/ReportPage.tsx` keeps `receipt_token` in its state and offers the contest. Red (vitest): "Unable to find a label with the text of: /what is wrong/i".
  - **5050's A10** → `9c0cf699f`. Red on three checkers before the product moved.
- **Changed assertions, verbatim before → after:**
  - **`test_appeals.py`** (unlanded):
    - `x = self._contest(a, "A was wrong.").json()` / `y = self._contest(b, "B was wrong too.")` → both `"This was wrong."`.
    - `with mock.patch.dict(appeal.APPEAL_BURST, {"window_seconds": 0}):` → `self.assertEqual(appeal.APPEAL_BURST, {"window_seconds": 24 * 60 * 60})`, then `{"window_seconds": 1}` with `time.sleep(1.2)`.
    - `len({r.json()["appeal_id"] for r in flood}), 1` → `…, 30`, plus `len({r.json()["card_id"] …}), 1`.
    - `(1, 1, 2)` → `(30, 1, 60)`.
    - `setUp` gains `self.enterContext(mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 500}))` for every test but the flood, which sets 20 on its own empty campus.
    - Added: the guess test's header and token pins, and eight new witnesses (above).
  - **`test_console_panel_sentences.py`**: in `LATE_DISPOSITION_PENDING`, in both places, `'Reporter return and appeal are not available for this disposition. Proof …'` → `'Reporter return is not available for this disposition. The reporter can appeal it through the report door. Proof …'`.
  - **`test_disposition_preflight.py`**: `self.assertEqual(facts['capabilities']['appeal'],'unavailable')` → `…,'report_door')`.
  - **`LateDisposition.test.tsx`**: the fixture's `appeal: 'unavailable'` → `appeal: 'report_door'`. `toContain('Reporter return and appeal are not available')` → `toContain('Reporter return is not available')` and `toContain('The reporter can appeal it through the report door.')`.
  - **`ReportPage.test.tsx`**: new.
- **Doors owed on this tip:** a fresh ordinary door and a fresh ruling-64(b) door. Ruling 123's second door is owed only if a later round moves a bound file.
- **Revert**, newest first: `git revert <this note's commit> 9c0cf699f ec034bf99 90e82925e 3c0e5dcb1 de8adeb00 e1a5db29d fcc922db1 a4e61bb6f 35803ca96 5fb080e8f 57b80fc3d 59a97554a 8f3a90bf8`, then entry 33's list. No revert has been run.

### 33 · corrections to the round-3 note — 2026-10-12 (maker 4976)

*Appended. The round-3 note above stands as written. Each bullet points back at what it corrects.*

- **The round-3 note never recorded that `3c0e5dcb1` removed the anchored content leg** (doors 5063 and 5064, B1; 5064's A10).
  - Round 2's collapse query kept `concerns->>'content_key' = %s` for every anchor. `3c0e5dcb1` moved the digest to `intake_meta`, and with it confined the content leg to un-anchored appeals (`joined = card_id is None and _same_words(…)`).
  - Since a hit steps the identity leg aside (B4), thirty identical emergency contests from one receipt wrote thirty permanent rows; round 2 wrote one.
  - The cure is `642912203`.
- **The round-3 note records 5049's A3 as cured by `e1a5db29d` (pass 1d). That is true of the bare card only** (5064's A10).
  - The anchored half — a member's contest that engages her live report's card — reaches pass 1 only once its deflection renders. The page dropped the contest's redirect (B2).
  - The cure is `d04e181d1`: the page renders the deflection, and that render's seal is what moves the card to `contact_attempted`.
- **The round-3 note omits a ceiling** (5064's A7): a queued appeal whose row is poisoned is dead-lettered like a report's. A named human's re-admission then files it through `submit_report`, as an ordinary report: no appeal row, no `appeal.opened`, absent from the seat's list (door 5064's drive F).
  - It is named in `damper.py::_open_queued_appeal`.
  - The upgrade is an appeal-aware re-admission.
- **The round-3 note's "every test but the flood" for setUp's cap** is corrected in `2bbbf6787`: every test runs under 500, and each cap witness re-patches 20.
- **The round-3 tip's long sha, as my round-3 report gave it, names no object.** The report (`exchange/session-2026-10-11-claude/appeals/M-APPEALS-4976-round3-report.md` in the session record) gives `d099d4a21dcdbfdd0aeeda8a5f2f16fd2dc42c14` twice.
  - The tip was `d099d4a21b5dea6a82281ebbe9c123c3a1fb31ce` (`git rev-parse HEAD`).
  - I wrote the long form without reading it from the tool. The short prefix was right.

### 33 · round-4 note — 2026-10-12 (maker 4976; rulings 64, 89 and 235)

*Appended under entry 33. Unlanded. The doors over round 3 (`d099d4a21b5dea6a82281ebbe9c123c3a1fb31ce`), saved verbatim in the session record at `exchange/session-2026-10-11-claude/appeals/`:*
- door 5063, the ordinary door: two blocking findings and "REFUSED" (`DOOR-APPEALS-a-r3-5063.md`);
- door 5064, the ruling-64(b) door: two blocking findings and "REFUSED", with nineteen sabotages (`DOOR-APPEALS-b-r3-5064.md`).

**Re-binding: none owed.** No bound file moved from `d099d4a21` to this note's commit.

- **The cures, red first, each its own commit:**
  - **B1 (both doors)**, "One receipt opens any number of emergency-worded appeals" → `642912203`. The content leg now runs on the same anchor (namespace `appeal:<report id>`, never crossing anchors). Every appeal counts against `member_web`'s cap, and an anchored alarm is gated by it: its receipt is proved first, and it queues with the token's hash.
    - Red: 30 identical alarms gave `30 != 1`. 200 varied alarms on a full window gave `(200, 'appealed', True)`, not queued.
    - Red under sabotage: M1 (appeals uncounted, "Lists differ"), M2 (lock removed, "Lists differ"), M3 (anchored unvalidated, `(200, …) != (422, …)`) and S3′ (content leg across anchors, "Tuples differ").
  - **A9 (5064)** → `94e80454c`. Index `appeals_by_clock ON spine.appeals (tenant_id, created_at)`, placed in 0129, which this unit owns.
    - Plan at flood scale (2,000 old appeals): `Index Only Scan using appeals_by_clock on appeals (cost=0.28..6.05)`, against the seq scan's `0.00..67.00`.
    - Red: `'Seq Scan on appeals' unexpectedly found`.
  - **B2 (both doors)**, "The member contest page drops the server's emergency redirect" → `d04e181d1`.
    - Red (vitest): "Unable to find role="heading" and name "If someone may be in danger, call 911 now"".
  - **M7d** → `bd31d3190`. Red with a year-long cookie: "expected 'receipt=…' to be ''".
  - **M11** → `e04f3c546`. Red with the priority forced to `normal`: `('normal', False) != ('tripwire_lexicon', True)`.
  - **A8 (5064)** → `1a981d89d`. Red: `KeyError: 'provenance'`; red again with the drain's provenance dropped.
  - **5063's A4** (the overflow row is not a receipt) → named in code in `1a981d89d`.
  - **Words** → `2bbbf6787` (5063's A6 and A7, 5064's A12).
  - **The round-3 note's corrections** → `d5b947882`.
- **Changed assertions, verbatim before → after.** No pre-existing checker assertion was removed or loosened this round.
  - `test_appeals.py` (unlanded), renamed: `test_THIRTY_identical_appeals_under_thirty_refs_are_ONE` → `test_THIRTY_identical_claims_are_THIRTY_appeals_on_ONE_card`, with the same body.
  - `test_appeals.py` additions:
    - seven witnesses (one receipt's identical alarms; its varied alarms at the cap; appeals alone; forty at once; an anchored blank; never another's card; the queued alarm's drain order);
    - in the last of those, the sealed `provenance` assertions;
    - campuses T4–T7.
  - `test_damper.py` (a checker module), addition: `test_appeal_count_is_indexed_at_flood_scale`.
  - `web/src/ReportPage.test.tsx`, additions: the contest-deflection test, and `expect(document.cookie).toBe('')`.
- **Doors owed on this tip:** a fresh ordinary door and a fresh ruling-64(b) door. Ruling 123's second door is owed only if a later round moves a bound file.
- **Revert**, newest first: `git revert <this note's commit> d5b947882 2bbbf6787 1a981d89d e04f3c546 bd31d3190 d04e181d1 94e80454c 642912203`, then round 3's list (entry 33's round-3 note). No revert has been run.

### 33 · a correction to the round-3 note's corrections — 2026-10-12 (maker 4976; door 5063's A2)

*Appended. The corrections above stand as written; this points back at the first of them.*

- **"The round-3 note never recorded that `3c0e5dcb1` removed the anchored content leg" names the wrong commit for B1's regression.** The commit was `fcc922db1`.
  - `fcc922db1` let a content match collapse only into the same identity's appeal and join only an un-anchored card. A hit steps the identity leg aside (B4), so from that commit an anchored alarm's repeat opened a row of its own. `3c0e5dcb1` carried this forward into `_same_words` (`joined = card_id is None and _same_words(…)`); it did not begin it.
  - Measured by me in scratch exports of `packages` and `db` at each commit: 30 identical alarms from one receipt, through `POST /api/reports` at the real cap, on a fresh database.
    - `a4e61bb6f`: replies `{(200, 'appealed', True): 30}`, 1 distinct appeal id, delta (cards, appeals, staging, overflow) `(0, 1, 1, 0)`.
    - `fcc922db1`: replies `{(200, 'appealed', True): 30}`, 30 distinct appeal ids, delta `(0, 30, 30, 0)`.
  - That agrees with door 5063 (`DOOR-APPEALS-a-r2-5063.md`, A2: "1 row at `a4e61bb6f` and 30 rows at `fcc922db1`"). Door 5064's attribution, which I followed, was wrong. My round-4 report and `642912203`'s commit message repeat it; both are left as they are.
  - The same correction is appended beside the claim in `appeal.py` (the throttle ceiling) and in `test_one_RECEIPT_s_identical_ALARMS_are_ONE_appeal`.

### 33 · two sentences for the record — 2026-10-12 (maker 4976; door 5063's A1, door 5064's A2 and A5)

*Appended. Nothing above is edited; the first bullet points back at the round-3 note's corrections, second bullet.*

- **"That render's seal is what moves the card to `contact_attempted`" holds for an ADMITTED contest only.**
  - A contest queued in a flood has engaged nothing when the page renders, so the render's seal is refused: door 5063 drove `409 "no live deflection on this card — sealing it would be a false event"`. The drain engages the card, and no sweep on main takes it: door 5063 measured episodes `[]` and pages `[]` on two sweeps, and door 5064 measured the same (`drive_r4.py` part 3).
  - A queued emergency report ends the same way through the report path, which is main's code apart from the receipt token and the counting: door 5063 drove it to the same `[]` and `[]`, and door 5064 rests the same parity on that code identity and a drive at the tip, not on a drive of main. So this is parity with ruling 246's lane, not a regression.
  - By my reading of J6's unlanded branch (`claude/j6-held-card-4956` at `ba6d5cdf7`, `_UNRENDERED_ENGAGED`), pass 1c would take it: an `engaged` card holding a `member_web` report, with no `redirect.contact_attempted` and no member-web `redirect.deflection_sealed`, once the card is past `UNRENDERED_MINUTES`. An anchored contest's card always holds a `member_web` report, since only that door mints a receipt token. Not driven.
  - The page passes `queued={false}` for a contest, so a queued contest reads "continues on the normal path" rather than "waiting in line" (door 5063's A1). It is named as a ceiling in `ReportPage.tsx` beside the comment that said otherwise; the upgrade is to keep the reply's disposition and pass it.
- **The flood bound is a rate, not a total** (door 5064's A5).
  - Every queued appeal opens at the drain, at the cap's rate shared with all `member_web` load and, if it trips the wire, ahead of quieter work. One receipt's varied alarms each become a permanent row once drained: door 5063's A3 drained 200 queued alarms into 200 appeals from one identity.
  - Varied emergency reports on main do the same. "Bounded" here never means "collapsed". The sentence is appended in `appeal.py`'s throttle ceiling.

### 33 · round-5a note — 2026-10-12 (maker 4976; rulings 64, 89 and 235)

*Appended under entry 33. Unlanded. Round 5a carries the doors' advisories over round 4 (`127cf5edfa2507702eb727ee0ca843d04b5ed1bd`), saved verbatim in the session record at `exchange/session-2026-10-11-claude/appeals/`:*
- door 5063, the ordinary door: "**Verdict: SAFE. No blocking finding.**", with four advisories (`DOOR-APPEALS-a-r2-5063.md`);
- door 5064, the ruling-64(b) door: "**Verdict: SAFE.** … I found nothing in round 4 that weakens or bypasses an existing check.", with five advisories (`DOOR-APPEALS-b-r2-5064.md`).

**Re-binding: none owed.** None of the fourteen bound files and not `tools/stranger_sources.json` moved from `127cf5edf` to this note's commit (`git diff --stat` over them printed nothing).

- **What changed, and why, each its own commit:**
  - **5063's A2** → `5d3c89f8b`, records only. B1's regression was `fcc922db1`'s, not `3c0e5dcb1`'s. I re-measured it in scratch exports: at `a4e61bb6f`, 30 identical alarms from one receipt gave 1 distinct appeal id and delta (cards, appeals, staging, overflow) `(0, 1, 1, 0)`; at `fcc922db1` they gave 30 and `(0, 30, 30, 0)`. Corrected append-only, in three places: `appeal.py`, the witness's comment, and the correction above.
  - **5063's A4 / 5064's A3** → `ce59cbac0`, a witness. A direct appeal's sealed `provenance` was unasserted; the new witness asserts it. The red ran in a scratch copy of HEAD, with the witness laid over it:
    - the calm anchored call without `provenance=provenance`: `AssertionError: Tuples differ: (None, None) != ('member_web', 'direct')`;
    - the gated call (an un-anchored appeal, or an admitted anchored alarm) without it: the same line.
    - Unsabotaged: `Ran 1 test` / `OK`.
  - **5064's A1** → `0e46f7632`, a witness. S3b (the anchor predicate dropped from `_same_words`'s scan, the per-report namespace kept) passed green; the new witness is the shape the door named. The red ran in a scratch copy under S3b: `AssertionError: Tuples differ` on Dana's second alarm's (appeal id, card id), both unlike Dana's own. Unsabotaged: `OK`.
  - **5064's A4** → `c2f5cff5b`, words only. `_open_queued_appeal`'s docstring said "A queued un-anchored appeal". The old word is struck and kept; the drain opens queued anchored alarms by their token's hash too.
  - **5063's A1 / 5064's A2 and A5** → `1bf83259b`, sentences only (above, "two sentences for the record"). The render seal moves an admitted contest only; a queued one is parity with ruling 246's lane. The flood bound is a rate, not a total. Each sentence is appended beside the code's words that said otherwise. The page's `queued={false}` for a contest is named as a ceiling; no behaviour changed.
- **Changed assertions, verbatim before → after.** No pre-existing assertion was removed, loosened or renamed this round. Two tests were added to `test_appeals.py` (unlanded), each "absent → present":
  - `test_a_DIRECT_appeal_SEALS_where_it_was_RECEIVED`:
    - `self.assertEqual(out["disposition"], "appealed")`;
    - `self.assertEqual((said.get("source"), said.get("chain")), ("member_web", "direct"), "a direct appeal sealed no provenance")`;
    - `self.assertLessEqual(datetime.fromisoformat(said["time"]), now)`;
    - each for a calm anchored contest and an un-anchored appeal.
  - `test_a_receipt_s_REPEATED_alarm_never_lands_on_ANOTHER_s_appeal`:
    - `self.assertEqual({(x["disposition"], x["emergency_redirect"]) for x in (a, d1, d2)}, {("appealed", True)})`;
    - `self.assertEqual((d1["card_id"], a["card_id"]), (dana["card_id"], ana["card_id"]))`;
    - `self.assertEqual((d2["appeal_id"], d2["card_id"]), (d1["appeal_id"], dana["card_id"]), "Dana's repeated alarm was answered with another receipt's appeal")`.
  - `test_one_RECEIPT_s_identical_ALARMS_are_ONE_appeal` gains a three-line comment (the A2 correction). Its assertions are unchanged.
- **Not this round:** round 5b, after MB-1's two doors sign: the contest re-homed onto `GET /r/{receipt}`, the two-capability question, journey 1 ⑦'s legs and the re-binding. Also left as recorded ceilings rather than changed: door 5063's A3 (varied alarms from one receipt become a row each once drained) and the page's `queued={false}`.
- **Doors owed on this tip:** a fresh ordinary door and a fresh ruling-64(b) door. Ruling 123's second door is not owed, since no bound file moved.
- **Revert**, newest first: `git revert <this note's commit> 1bf83259b c2f5cff5b 0e46f7632 ce59cbac0 5d3c89f8b`, then round 4's list (the round-4 note). No revert has been run.

### 33 · round-5b note — 2026-10-12 (maker 4976; rulings 64, 89, 123 and 235)

*Appended under entry 33, on a new branch. Nothing above is edited. Entries 32 and 33 follow MB-1's 32a–32e here, and every number is provisional: the landing renumbers.*

- **The re-cut.** Branch `claude/appeals-recut-4976` starts from MB-1's doored tip `db89321a77e298cbfa467c5c88e9bcd054e9a361`. The appeals' 37 commits `a2eed0dfb..f18b868ee` were re-applied in order with `git cherry-pick -x`, so each new commit carries git's own "(cherry picked from commit …)" line.
  - Counted by whether git stopped on a conflict: 32 applied clean, 5 were resolved. Every collision was resolved in favour of what MB-1 deletes staying deleted:
    - `d79169e68` → `728997bf7`: MB-1's `GET /r/{receipt}` kept, `ReportReadOut` and `REENTERED_TRIAGE` left deleted, the contest hunk of the deleted read dropped (re-homed in `b0d89b152`), the imports merged, journey 1's docstring kept from both sides, the map regenerated;
    - `758fafd42` → `4ecae6f17`: the register appended behind MB-1's entries; journey 5's re-binding applied; journey 1's binding left at MB-1's digest;
    - `8a8d15817` → `df96856de`: the register only; journey 1's binding left at MB-1's digest;
    - `8f3a90bf8` → `af527f432`: the map regenerated;
    - `90e82925e` → `f27ba4ae4`: its only `app.py` hunk extended the deleted read's docstring and is dropped; `appeal.py` applied.
  - Among the clean ones, `c87351785` → `af0e3dca2`: git merged `create_report`'s tail itself, MB-1's receipt beside my token, and `81dc11280` later drops the token.
  - None was re-made in place. No commit only extended what MB-1 deletes: `90e82925e`'s `app.py` hunk did, but beside a change to `appeal.py`. The dropped hunks' re-homed form is `b0d89b152`.
  - So the intermediate commits carry journey 1's binding at MB-1's digest, and the re-cut's intermediate trees are not each green. Only the tip is the claim.
- **The decision this round rests on**, the hand's, recorded for the founder in the session record: `exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md`, "Addendum to item 38 (07:13 IST, 2026-10-12) — how the appeals' contest will be proved after MB-1, and why the hand reads that as settled by your ruling 144 rather than by its own choice".
  - It answers door 5063 r3's warning that the move "may be decided silently" (`appeals/DOOR-APPEALS-a-r3-5063.md` §7).
  - The commits that rest on it are `81dc11280` (the receipt proves the contest; the token is dropped) and the three after it.
  - If the founder answers item 38 the other way, revert newest first back through `81dc11280`. That restores the token's proof, with the contest still read on her receipt page (`b0d89b152`). Journey 1's ⑦ and the un-anchored read then need re-cutting on the token.
- **What 5b changed, each its own commit:**
  - `a896d82fd`: the contest's `Deflection` passes MB-1's required `receipt` (door 5087's (7)). Red: `src/ReportPage.tsx(146,13): error TS2741: Property 'receipt' is missing in type '{ reportId: string; queued: false; }'`.
  - `b0d89b152`: her receipt page leads with her contest, before `returned` too.
    - `receipt_door.status` asks `appeal.receipt`, now keyed on her report.
    - The words are the hand's drafts, marked `NOT_SEATED`: that a named human holds it, never which; then the answer's outcome, a record-expired one citing its policy and no date.
    - The seat's typed reason is no longer shown to her. The page is ruling 144's door, where every word is the hand's (SR-5) and "a reason a human typed" is among what it never shows. `ANSWERED` is `"Answered: {outcome}."`, the old form struck beside it.
  - `81dc11280`: MB-1's receipt proves the anchored contest.
    - `AppealIn.receipt` replaces `report_id` and `token`. `submit_appeal` reads it with `receipt_door.read`, and `_proved` asks for that report on a fictional campus, so the contest is available exactly where the receipt opens.
    - Every refusal is the receipt door's own (`GET /r/{receipt}`'s 404 page, status and every header).
    - The queued anchored alarm carries the report id the door read, never the receipt; the `token_sha256` carry is gone.
    - Dropped: 0129's column, the minting, the pass through the damper and intake (`intake.py` is MB-1's again, byte for byte), `ReportOut.receipt_token`, `NOTHING_TO_TELL`, and the page's `receipt_token`.
    - 0129 keeps its number, renamed `0129_the_appeal_count_has_an_index.sql`, with `appeals_by_clock` intact. Its header says HARDENER-1 lands as 0129 and this unit re-keys then.
  - `ba866e60d`: an un-anchored appeal that opens is handed its own receipt.
    - It is an HMAC over (campus, appeal id) under `APPEAL_DOMAIN`, on a fictional campus only, and it opens at `GET /r/{receipt}`. That is MB-1's route; nothing new is added.
    - A collapse hands out none, so whoever names the same self-asserted ref never holds another's receipt. A queued appeal gets no id and no receipt.
  - `91995da1c`: journey 1's ⑦ rewritten on the receipt route (below).
  - `3bbf547fe`: journey 1 re-bound (below).
- **Changed assertions, verbatim before → after.** Unlanded files first, then MB-1's, then the bound file.
  - **`test_appeals.py`** (unlanded):
    - `_contest`: `appeal = {"report_id": mine["report_id"]}` plus `appeal["token"] = token` → `{"receipt": mine["receipt"]}`.
    - The guess witness:
      - `self._appeal(ref, "A guess.", report_id=dana["report_id"])` → `…, receipt=dana["report_id"])`;
      - `nowhere = self.client.get(f"/api/reports/{uuid.uuid4()}")` → `self.client.get("/r/" + "A" * 43)`;
      - the three token guesses → four receipt guesses (her report id, `"A" * 43`, another campus's `door.token(…)` over her report, `door.token(T1, str(uuid.uuid4()))`), with `* 3` → `* 4` in both comparisons;
      - `self.assertRegex(dana["receipt_token"], r"^[A-Za-z0-9_-]{43}$")` → `self.assertTrue(re.fullmatch(r"[A-Za-z0-9_-]{43}", dana["receipt"]), …)`;
      - `"receipt_token"` → `"receipt"` in the sealed `via`.
    - The no-receipt witness. **Its meaning changes, said in its docstring.** Before, no hash was stored, so no token could ever prove those reports. MB-1's receipt can always be computed, so what bars a texted or drained report now is that neither was handed one.
      - Added: `assertNotIn("receipt", texted.json(), …)` and `assertNotIn("receipt", filed, …)`.
      - `{"report_id": report_id, "receipt_token": "any-token-at-all"}` → `{"receipt": guess}`, for the two report ids and `"B" * 43`.
      - `nowhere` → the receipt door's.
    - Four reads re-pinned from `self.client.get(f"/api/reports/{…}")` to the receipt page:
      - `.json()["state"] == "contested"` → the page's third paragraph equals `self._contested(HELD)`, in both the anchored-card and the different-report witnesses;
      - `{"state": "answered", "words": f"{HELD} Answered: {said}. {reason}", "mark": MARK}` → `self._contested(f"{HELD} Answered: {said}.")`, plus the reason, `SEAT` and `ONCALL` absent from the page;
      - ben's `{"state": "contested", "words": HELD, "mark": MARK}` → his own receipt's page equals `self._page(self._contested(HELD))`, ana's leads with her answer, an appeal id alone opens nothing, and an appeal's receipt contests nothing;
      - the unheld appeal's `{"state": "contested", "words": "You said this was wrong.", "mark": MARK}` → its own receipt's page.
    - Added: `self.assertTrue(later["receipt"] is None, …)` (a collapse hands out no receipt), and two new witnesses, `test_a_receipt_on_a_campus_that_is_NOT_FICTIONAL_contests_NOTHING` and `test_a_QUEUED_anchored_alarm_drains_onto_HER_card_and_never_queues_her_receipt`, with campus T8.
    - Every receipt check is written so that a failure prints no receipt.
  - **`ReportPage.test.tsx`** (unlanded): `TOKEN` → `RECEIPT`; `receipt_token: TOKEN` → `receipt: RECEIPT` (×2); `appeal: { report_id: 'r-1', token: TOKEN }` → `appeal: { receipt: RECEIPT }`; the four storage assertions unchanged, now over `RECEIPT`.
  - **`test_member_door.py`** (MB-1's), added to M6: `said += [appeal.HELD, appeal.UNHELD, *(appeal.ANSWERED.format(outcome=o) for o in appeal.OUTCOME_WORDS.values())]`. The door prints a contest's words now, so they are its constants. Bite: a 23-word HELD passes HEAD's M6 and fails here (`Lists differ: ['A named human holds that, and will look …'] != []`).
  - **`test_journey_1_member_reports.py`** (bound), in ⑦:
    - the contest body `{"report_id": …, "token": smoke["receipt_token"]}` → `{"receipt": smoke["receipt"]}`;
    - the two probes `{"report_id": …}` and `{"report_id": …, "token": receipt["receipt_token"]}` → her report id and another campus's receipt over her report, compared on `(status_code, text, sorted(headers))` against `nowhere`, where `(status_code, json())` was compared before;
    - the reply's compared keys gain `"receipt": None`;
    - `contested.json() == {"state": "contested", …}` → `shown("once she has contested it", page(drafted(held), routed, still, private))`;
    - the answered JSON → `shown("once her contest is answered", page(drafted(held + " Answered: you should have been covered, and a correction follows."), routed, still, private))`, plus the reason absent;
    - the un-anchored read by id → its own receipt's page, byte for byte through `_page_html` and `_page_headers`, with five fixture strings absent.
    - The docstring's ⑦ row, ④ clause and ⑦ leg are corrected with the old words struck. Census, seals and TRUNCATE are unchanged; journey 1 still does not witness the emergency hold (5051's A2).
- **Reds, each before its product change**, each in a scratch copy of the commit before it with only the witness laid over it:
  - The three anchored reads: `Tuples differ: (200, 'We have your report. It is with the campu…') != (200, 'You said this was wrong. A named human ho…')`.
  - The guess witness: `Lists differ: [(422, b'{"detail":"Invalid report input."}'[215 chars]on')] != [(404, b"<!doctype html><html lang=en><meta [2063 chars]-8')]`.
  - The no-receipt witness: `Tuples differ: (422, b'{"detail":"Invalid report input."}') != (404, b"<!doctype html>…")`.
  - The not-fictional witness: `Lists differ: [(422, …)] != [(404, …)]`.
  - The queued-anchored witness: `KeyError: 'disposition'`.
  - The identical-alarms witness: `KeyError: 'emergency_redirect'`.
  - The page test: `Unable to find a label with the text of: /what is wrong/i`.
  - Ben and the unheld appeal: `None unexpectedly found in (None, None)` and `Tuples differ: (404, …) != (200, …)`.
  - Journey 1 as re-cut: `KeyError: 'receipt_token'`.
  - Bite: each sabotage turned its witness red, namely the synthetic join dropped from `_proved`, the receipt written into the queued row, the drain's report id dropped, one prefix for both receipts, and a receipt minted on a collapse.
- **The re-binding** (ruling 123, `exchange/RULINGS_2026-09-30.md:15-19`, in-branch under ruling 235). Journey 1's digest moves `3daaecf52295e689aec5ecfcd7a806b3c2572c149e5466a7e8a9c6a11e4becc2` → `d4d558be6f9c6d4ef462a914adf5758c3c45655c133287dbec181ffc33623c38` (67,843 bytes; its bytes at `91995da1c`).
  - The refusal first, over the tree at `91995da1c` before the edit (the clock read 12:57:06 IST just after): `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
  - After the edit (12:57:30): `source contract OK`.
  - The edit was a script's replacement of one line; nothing refused it.
- **Re-read, unchanged:** `disposition_read`'s `appeal: "report_door"` and the console's "The reporter can appeal it through the report door." still hold. The un-anchored contest is always open at the report door, and an anchored one is open to whoever holds her receipt.
- **Doors owed on this tip:**
  - a fresh ordinary door;
  - a fresh ruling-64(b) door;
  - ruling 123's two for journey 1: an ordinary signature over the bound bytes, and the second door's NO.
- **Not done here:**
  - `test_human_act_actor.py`'s `appeal.opened` fixture still says `"via": "receipt_token"`, where the code now seals `"receipt"`. It is a shape sample that module stages directly, and that module is not on this round's run list.
  - The page's `queued={false}` ceiling and door 5063's A3 stand as recorded above.
- **Revert**, newest first: `git revert <this note's commit> 3bbf547fe 91995da1c ba866e60d 81dc11280 b0d89b152 a896d82fd`. Then the 37 re-applied commits newest first, `4fcc2dec9` back to `728997bf7`. No revert has been run.

### 33 · round-5b, after the note — 2026-10-12 (maker 4976; rulings 64, 89 and 235)

*Appended. The round-5b note above stands as written; this extends it.*

- **A red the round made and its per-file runs missed.** The whole web suite, run at the round-5b note's commit `d1c255671`, failed one test: MB-1's W1 in `a11y.test.tsx`, "the admitted banner links /r/{receipt}, marked, with no id", with `AssertionError: expected 2 to be 1` at `expect(marks()).toBe(1)`.
  - W1 refuses a doubled page mark (ruling 147).
  - Since `81dc11280` the contest's form shows whenever she holds a receipt, and it carried its own "DRAFT, not locked" beside her receipt link's. Once answered, the contest's reply did the same.
  - My earlier runs of `ReportPage.test.tsx` alone could not see it.
- **The cure, `973302ce1`.** MB-1's link carries the page's one mark. The contest's form and reply carry ruling 69's "DRAFT — not seated", as the link's own sentence does. MB-1's witness is unchanged.
- **Changed assertions:** `ReportPage.test.tsx` (unlanded) gains two, "absent → present":
  - `expect((document.body.textContent ?? '').split('DRAFT, not locked').length - 1).toBe(1)`;
  - `expect(screen.getByRole('status').textContent).toContain(`${HELD} DRAFT — not seated`)`.
- **Red, then green.** With the page as committed, both new assertions and W1 failed with `expected 2 to be 1`. After the cure, `ReportPage.test.tsx` and `a11y.test.tsx` gave `Tests 35 passed (35)`.
- **Revert**, newest first: `git revert <this note's commit> 973302ce1`, then the round-5b note's list. No revert has been run.

### 33 · a correction to the round-4 note's citation — 2026-10-12 (maker 4976; doors 5064 A7 and 5063 A6)

*Appended. The round-4 note stands as written; this points back at its second line.*

- **The round-4 note cites `DOOR-APPEALS-a-r3-5063.md` for door 5063's two blocking findings and "REFUSED" over the appeals' round 3.** That path in the session record (`exchange/session-2026-10-11-claude/appeals/`) now holds door 5063's later SAFE report over round 5a, saved at 07:13.
  - The hand overwrote the file and restored the REFUSED report as `appeals/DOOR-APPEALS-a-over-round3-5063-RESTORED.md` (restored 13:18 IST; its last line reads `REFUSED`).
  - Read that citation as the restored file.
- **The round-5b note's citation of the same path is right as written.** It reads `appeals/DOOR-APPEALS-a-r3-5063.md` §7, which is door 5063's read over round 5a.

### 33 · round-6 note — 2026-10-12 (maker 4976; rulings 64, 89, 123 and 235)

*Appended under entry 33, on `claude/appeals-recut-4976` from `3a45ca946`, new commits only. Nothing above is edited.*

**The doors over round 5b**, saved verbatim in the session record at `exchange/session-2026-10-11-claude/appeals/`:
- **Door 5063, the ordinary door** (`DOOR-APPEALS-a-r4-5063.md`): "**Verdict: SAFE. No blocking finding.**" It signed both re-bound files:
  - "**I sign `packages/spine/tests/test_journey_1_member_reports.py`'s bytes at `d4d558be6f9c6d4ef462a914adf5758c3c45655c133287dbec181ffc33623c38` on this base (`db89321a7`, tip `3a45ca946`).**"
  - "**I sign `packages/spine/tests/test_journey_5_verifier_establishes.py`'s bytes at `01591afc7dd4af6929c1535fca92eef0781a8c496b18ec9b4c17df0dd4ed9abb` on this base.**"
- **Door 5064, the ruling-64(b) and ruling-123 second door** (`DOOR-APPEALS-b-r4-5064.md`): "**Verdict: SAFE, and RULING 123: NO.**", for journeys 1 and 5.

**The door's condition, carried into this record.** Door 5063's item 4 and A1 attach a condition, under rulings 101 and 198.
- Until the founder answers item 38, no record (ledger row, landing body, digest) may say her receipt page answers the covenant's whole question, "was I covered, and why not?".
- J-1.appeals' evidence is to read: "outcome shown; reason sealed, not shown". This register says it so.

**What changed, and why, each its own commit:**
- `cf7dc3272` (5064's A1): the four-answers and nobody-holds-it witnesses pin their pages whole, against `_page_html` bytes and the `_page_headers` set, with the receipt checked absent first.
  - At HEAD, its K1 (a hidden card id on a record-expired page), K2 (a dated paragraph there) and K3 (a hidden appeal id on an unheld page) each passed: "Ran 2 tests … OK".
  - With the new witnesses, K1 and K2 turn the record-expired subtest red (`"…</p><span hidden>a17c5435-… != …</p><p>You do not need to report it again…"`, `"…<p>2026-10-12</p>… != …"`), and K3 the unheld page (`"…/h1><span hidden>c555510b-… != …/h1><p>You said this was wrong…"`).
- `7bae2bb16` (5064's A2, its C2): an appeal's receipt opens nothing on a campus that is not fictional, in the shape of MB-1's M4. Red under C2: `Tuples differ: (200, b"<!doctype html>…[531 chars]ml>") != (404, b"<!doctype html>…[451 chars]ml>")`.
- `4bc431cd5` (5064's A3, its C3): a queued anchored alarm drains before quieter reports.
  - Under C3 the committed witness passed. The new one failed: `AssertionError: 'appeal_id' not found in {'priority': 'normal', …`.
- `d91efacdb` (5064's A4, its C1b): an alarm's receipt is proved before it queues. Red under C1b: `Tuples differ: (200, b'{"disposition":"queued","card_id":[131 chars]ll}') != (404, b"<!doctype html><html lang=en><meta[451 chars]ml>")`.
- `071204109` (5063's A2): an un-anchored appeal on a campus that is not fictional is told no draft words.
  - Its reply carries the disposition, `card_id`, `appeal_id` and the 911 flags, and no `words`, `mark` or receipt. This is the hand's reading of SR-5: no drafted member words leave the system for a real campus.
  - Red first, the witness over HEAD: `Tuples differ: ('appealed', 'You said this was wrong. A named human h[28 chars]ked') != ('appealed', None, None)`.
- `ba8bcd52a` (5064's A8, 5063's A4): the `appeal.opened` fixture in `test_human_act_actor.py` carries its producer's keys: `"via": "receipt"`, `tripwire` and `provenance`. Fixture data only: by AST, 44 → 44 assertion sites, none removed or added, and no red is possible.
- `beed4aca6` (5063's A3): `disposition_read.py`'s comment says "her receipt", not "her receipt's token". It is corrected in place, which is lawful for a comment, with the old words named beside the new. It now says no page offers a late contest. That surface is the founder's with item 38, and nothing was built for it.
- `e037cbafd` (5064's A6, 5063's A5): journey 1 prints no receipt on any failure (below).
- `5d8376437`: journey 1 re-bound (below).
- `3fc069e34` (5064's A7, 5063's A6): the round-4 citation now names the restored report.

**Changed assertions, verbatim before → after:**
- **`test_appeals.py`** (unlanded), by AST 143 → 161 sites, none removed. The 18 added:
  - the `_whole` helper's four checks (status, the receipt absent, the bytes, the headers) and the two calls to it;
  - the not-fictional appeal page's four;
  - the no-drafts reply's three;
  - the unproved alarm's three (her receipt handed, the refusal, the overflow count);
  - the drain's priority, and the 20-admitted-3-queued pin.
  - One fixture changes: the T8 witness's `for n in range(20)` → `for n in range(23)`.
  - Two campuses are added, T8's neighbour T9.
- **`test_journey_1_member_reports.py`** (bound), by AST 119 → 123 sites:
  - Before: `self.assertEqual({k: appealed.json()[k] for k in ('disposition', 'card_id', 'report_id', 'words', 'mark', 'receipt')}, {…, 'mark': DRAFT_MARK, 'receipt': None})`. After: the same without `'receipt'`, plus `self.assertTrue(appealed.json()['receipt'] is None, "her contest's reply was handed a receipt")`.
  - Added before the pages' equalities: `self.assertFalse(receipt['receipt'] in opened.text, …)`, `self.assertFalse(smoke['receipt'] in r.text, …)` and `self.assertFalse(uncovered.json()['receipt'] in hers.text, …)`.
  - The ④ loop's and `shown`'s `assertNotIn(kept, …)` are unchanged in source. Their tuples lose `receipt["receipt"]` and `smoke["receipt"]`, now checked by the added `assertFalse` before them.
  - Meaning unchanged: the same membership is refused, and no failure prints a receipt.
  - Bite: with her receipt leaked into her page as a comment, journey 1 fails at `AssertionError: True is not false : her receipt page carries her receipt`. That log holds no receipt-shaped string.
- **`test_human_act_actor.py`** (a checker module): fixture data only, as above.

**The re-binding** (ruling 123, `exchange/RULINGS_2026-09-30.md:15-19`; in-branch under ruling 235):
- Journey 1's digest moves `d4d558be6f9c6d4ef462a914adf5758c3c45655c133287dbec181ffc33623c38` → `8597d395d58490c6be068457269fbfb91e66746c0e3fb2e64edc6385b5c0ed0f` (68,737 bytes, its bytes at `e037cbafd`).
- The refusal first, at 14:08:15 IST with the old digest: `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- After the edit, at 14:08:31: `source contract OK`.
- Journey 5's digest does not move, so 5063's signature and 5064's NO over it stand.

**Doors owed on this tip:**
- a fresh ordinary door and a fresh ruling-64(b) door, each over the record and the delta `3a45ca946..` this note;
- ruling 123's two for journey 1 at `8597d395…`: an ordinary signature and the second door's NO.

**Not done:**
- A late-contest form on `/r/{receipt}` is the founder's with item 38, and was not built.
- 5064's A5 (her receipt is now a write capability carried in a URL, while D12 says only "see") is for the founder with item 38, and is unchanged here.
- The page's `queued={false}` and door 5063's earlier A3 stand as recorded.

**Revert**, newest first: `git revert <this note's commit> 3fc069e34 5d8376437 e037cbafd beed4aca6 ba8bcd52a 071204109 d91efacdb 4bc431cd5 7bae2bb16 cf7dc3272`, then the round-5b lists. No revert has been run.

### 33 · a correction to the round-6 note — 2026-10-13 (maker 4976)

*Appended. The round-6 note stands as written.*

- **It says "Two campuses are added, T8's neighbour T9." That is wrong: round 6 adds one campus, T9.** T8 was added in round 5b.
  - Measured: `git diff 3a45ca946 HEAD -- packages/spine/tests/test_appeals.py` adds one `T9 = …` line and no `T8 = …` line.
- **The rest of the note is final.** The session limit cut this maker at about 14:15 IST on 2026-10-12, after `c53ad7f69` and while the runs were under way. It resumed at 01:46 IST on 2026-10-13 with the tree as it stood (`c53ad7f69`, porcelain 0), and re-ran every module at the tip.

### 33 · round-7 note — 2026-10-13 (maker 4976; rulings 64, 89, 123, 235, 259, 261, 263 and 265; it also extends entry 32, whose census of journey 1 grows 23 → 24)

*Appended on `claude/appeals-recut-4976` from `39f4e7ac6`, new commits only. Nothing above is edited.*

**The doors over round 6**, saved verbatim in the session record at `exchange/session-2026-10-11-claude/appeals/`:
- **Door 5063, the ordinary door** (`DOOR-APPEALS-a-r5-5063.md`): "**Verdict: SAFE. No blocking finding.**" It signed: "**I sign `packages/spine/tests/test_journey_1_member_reports.py`'s bytes at `8597d395d58490c6be068457269fbfb91e66746c0e3fb2e64edc6385b5c0ed0f` on this base (`db89321a7`, tip `39f4e7ac6`).**"
- **Door 5064, the ruling-64(b) and ruling-123 second door** (`DOOR-APPEALS-b-r5-5064.md`): "**Verdict: SAFE, and RULING 123: NO.**"

**The rulings this round answers** (`exchange/RULINGS_2026-10-13.md`):
- **263, as selected:** "Seated sentences per outcome, never free text".
- **261, as selected:** "Yes to both". Its question reads "your receipt proves the contest (one report, one capability) and the link that shows her page may also file a contest in her name, with the member sentence widened to say so"; this round reads it as "the receipt proves the contest; her link may file one".
- **259**, classes 2, 3 and 9: privacy defaults, DRAFT words under the weekly lock, and sheet lines in a drafts file.
- **265:** product design inside the covenant is the hand's.
- **267** queues the per-outcome "why not" sentences for next week's frames.

**Door 5063's round-4 condition, quoted verbatim** (`DOOR-APPEALS-a-r4-5063.md`, its item 4): "until he answers, no record (ledger row, landing body, digest) may say her page answers "why not". J-1.appeals' evidence should read "outcome shown; reason sealed, not shown"."
- **Dated 2026-10-13:** the condition is answered by the per-outcome why-not sentences of ruling 263 once he seats them. Until he locks them at his weekly lock, they show under the mark.
- The evidence line "outcome shown; reason sealed, not shown" stays true: the seat's typed reason is still sealed on `appeal.answered` and never on her page. What her page now adds is the hand's DRAFT sentence for the outcome, not the seat's reason.
- This replaces the round-6 note's wider paraphrase of the condition (door 5064's round-5 A2).

**What changed, and why, each its own commit:**
- **`d72ce1823` (ruling 263):** `appeal.WHY_NOT` holds one sentence per outcome `OUTCOMES` names, and `_said` puts that outcome's own sentence after "Answered: <outcome>.". Item 38's interim (round 5b: the outcome alone) is replaced.
  - Red, the witnesses over HEAD: the four-answers subtests and the two-people witness each failed. For example: `Tuples differ: (200,[76 chars]red. DRAFT — not seated') != (200,[76 chars]red. The person who checked found that our not[34 chars]ted')`.
  - Green: `Ran 3 tests … OK`, with M6.
  - Bite: every outcome showing the covered sentence turns three subtests red.
- **`b1caea522` (ruling 261):** her report's page ends with the contest form, after D12. The form has no action, so the receipt is never written into the page.
  - `POST /r/{receipt}` files the contest with the receipt as proof, so it is in her name. It answers only in MB-1's page shapes: her page with the contest leading, the receipt door's refusal, the outage page, or her page unchanged with 422.
  - **D12 was a DRAFT**, rendered through `_drafted` with "DRAFT — not seated", so its words changed under the mark. An un-anchored appeal's own page keeps D12's first words.
  - Red, the witnesses over HEAD:
    - `'<form method=post>' not found in …`;
    - `Lists differ: [(405, b'{"detail":"Method Not Allowed"}'), …] != [(404, b"<!doctype html>…")]`;
    - `AttributeError: … no attribute 'ANYONE_WITH_THE_APPEAL_LINK'`.
  - Green: `Ran 10 tests … OK`, with the four answers and the whole of test_member_door.
  - Bite: the form on an appeal's page (`'<form' unexpectedly found in …`) and the page's contest filed un-anchored (`Tuples differ: (200, …We have your report… != (200, …You said this was wrong…`) each turn the form witness red.
- **`a32934f50` (door 5064's round-5 A1):** the unheld anchored contest's report page on T2 is compared whole. Under its W1 leak the committed suite passed whole (`Ran 37 tests … OK`); this witness fails: `"<!do[476 chars]</p><span hidden>ebb9bbfc-… != "<!do[476 chars]</p><p>You do not need to report it again…`.
- **`3fec9f975` (door 5063's round-5 A2):** `_shown` checks the receipt absent first. Bite: with her receipt leaked into her page, two `_shown` witnesses fail at `AssertionError: True is not false : a page carries its receipt`, and the log holds no receipt.
- **`f3c93c7c1`:** journey 1 carries the why-not sentences, the form (through `_page_html`) and its census `POST /r/{receipt}` (23 → 24).
  - Red, HEAD's journey: `AssertionError: Items in the first set but not the second: 'POST /r/{receipt}' : a session-less route the census classifies was added or removed …`.
  - Green: `Ran 1 test in 30.267s`, OK.
- **`6cff863a1`:** journey 1 re-bound (below).
- **`0db7da2ba` (class 9):** `exchange/SHEET-DRAFTS.md`, the entry "The appeals' seated why-not sentences, ruling 263".

**The DRAFT sentences, verbatim, with their word counts:**
- `covered`, 11 words: "The person who checked found that our notice did reach you."
- `should_have_been`, 18 words: "The person who checked found that you should have been told, and that we did not tell you."
- `correctly_not_covered`, 18 words: "The person who checked found the problem was not where you were, so no notice went to you."
- `record_expired`, 18 words: "We no longer keep the record that would show what happened, so we cannot say more than this."
- D12 widened, 18 words: "Anyone with this link can see this page and contest in your name, so keep it to yourself."
- D12's first words, kept on an appeal's page, 13 words: "Anyone with this link can see this page, so keep it to yourself."
- The form, 8 and 4 words: "What is wrong with how this was handled?" and "Say this is wrong".

**The outcomes behind them.** They are enumerated from the code (`OUTCOMES`): `covered`, `should_have_been`, `correctly_not_covered`, `record_expired`. Ruling 263's option text lists "(record expired, should have been, held, answered)".
- "Held" (and "unheld") are the contest's states before an answer. They carry no outcome, and their sentences already exist.
- The other two answer outcomes, `covered` and `correctly_not_covered`, each get their own sentence.
- This mapping is the hand's to confirm.

**Changed assertions, verbatim before → after:**
- **`test_appeals.py`** (unlanded), by AST 161 → 176 sites. Three are re-pinned:
  - `self.assertEqual((status, shown[2]), (200, self._contested(f'{HELD} Answered: {said}.')))` → `…self._contested(f'{HELD} Answered: {said}. {why_not[outcome]}')))`, with the four outcome sentences written out in the test;
  - `self.assertEqual(self._whole(mine['receipt'], self._report_page(self._contested(f'{HELD} Answered: {said}.'))), 200)` → the same with `{why_not[outcome]}`;
  - `self.assertEqual(self._shown(ana['receipt'])[1][2], self._contested(f'{HELD} Answered: you were correctly not covered.'), …)` → `… covered. The person who checked found the problem was not where you were, so no notice went to you.'), …)`.
  - Added:
    - "another outcome's sentence absent";
    - the `_shown` absence check;
    - the form witness's eleven: the form present, absent elsewhere ×1 in a loop, her receipt absent, the bytes, the headers, in her name, the seal, the second's status, the collapse count;
    - the refusal witness's two;
    - the unheld page's two.
  - The appeal page's expected D12 is now `door.ANYONE_WITH_THE_APPEAL_LINK`, and the not-fictional drafts list gains it.
- **`test_member_door.py`** (MB-1's), by AST 54 → 55:
  - Added: `self.assertEqual(set(appeal.WHY_NOT), set(appeal.OUTCOMES), 'an outcome has no why-not sentence, or one too many')`.
  - M6's word list gains the four sentences, `ANYONE_WITH_THE_APPEAL_LINK`, `CONTEST_LABEL` and `CONTEST_BUTTON`.
- **`test_journey_1_member_reports.py`** (bound), by AST 123 → 123:
  - No assertion's source changes.
  - `_page_html` writes the form out literally after the widened D12.
  - `SESSIONLESS` gains `"POST /r/{receipt}"`.
  - ⑦'s expected answered pages gain the outcome sentences, and the appeal page's D12 is its first words.

**The re-binding** (ruling 123, `exchange/RULINGS_2026-09-30.md:15-19`; in-branch under ruling 235):
- Journey 1's digest moves `8597d395d58490c6be068457269fbfb91e66746c0e3fb2e64edc6385b5c0ed0f` → `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` (71,060 bytes, its bytes at `f3c93c7c1`).
- The refusal first, at 07:23:23 IST: `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- After the edit, at 07:23:38: `source contract OK`.
- Journey 5 does not move.

**Two dated corrections to the round-6 note** (doors 5063's round-5 A3 and 5064's round-5 A3):
- **Its groupings.** By AST, `_whole` makes 3 checks plus 2 calls to it, where the note said "four checks … and the two calls"; the no-drafts reply makes 4, where it said "three". The total of 18 stands.
- **Its revert line** omits `39f4e7ac6`. The literal list of all twelve round-6 commits, newest first: `39f4e7ac6 c53ad7f69 3fc069e34 5d8376437 e037cbafd beed4aca6 ba8bcd52a 071204109 d91efacdb 4bc431cd5 7bae2bb16 cf7dc3272`.

**Doors owed on this tip.** Each is the delta `39f4e7ac6..` this note, in order:
1. door 5063, the ordinary door, with ruling 123's signature over journey 1 at `75407260…`;
2. door 5064, the ruling-64(b) door, with ruling 123's second-door NO.

**Not done:**
- An emergency-worded contest filed from her receipt page is answered with her page, whose safety line leads with 911; no §5.8 deflection renders or seals there. Its held card waits for pass 1c (J6, unlanded; ruling 246's lane), as a queued contest's does. This is named as a `ponytail:` ceiling in `receipt_door`; a rendered deflection on that route is the upgrade.
- `exchange/SHEET-DRAFTS.md` in this branch carries only the appeals' entry, under the hand's header. It merges under the hand's entries 1 and 2 at landing.
- D12's lock is the founder's at his weekly lock.

**Revert**, newest first, this round: `git revert <this note's commit> 0db7da2ba 6cff863a1 f3c93c7c1 3fec9f975 a32934f50 b1caea522 d72ce1823`, then round 6's twelve above. No revert has been run.

### 33 · a correction to the round-7 note — 2026-10-13 (maker 4976)

*Appended. The round-7 note stands as written.*

- **It counts "the form witness's eleven". By AST the form witness adds 9 assertions:**
  - the form present;
  - absent elsewhere (one site, in a loop);
  - her receipt absent;
  - the bytes;
  - the headers;
  - in her name;
  - the seal;
  - the second contest's status;
  - the collapse count.
- **The totals stand.** test_appeals gains 18 sites and loses 3, 161 → 176: the three re-pinned, "another outcome's sentence", the `_shown` absence check, these 9, the refusal witness's 2 and the unheld page's 2.
- **Revert, newest first, all of round 7.** The round-7 note's own line predates the count correction. In full: `git revert <this line's commit> 687bb8f87 88d3e6f7e 0db7da2ba 6cff863a1 f3c93c7c1 3fec9f975 a32934f50 b1caea522 d72ce1823`, then round 6's twelve (`39f4e7ac6 … cf7dc3272`, in the round-7 note). No revert has been run.

### 33 · round-8 note — 2026-10-13 (maker 4976; rulings 64, 89, 235 and 259)

*Appended on `claude/appeals-recut-4976` from `82fb510fa`, new commits only. Nothing above is edited.*

**The doors over round 7**, saved verbatim in the session record at `exchange/session-2026-10-11-claude/appeals/`:
- **Door 5063, the ordinary door** (`DOOR-APPEALS-a-r6-5063.md`): "**Verdict: REFUSED, on one blocking finding.**" Its signing sentence: "**I sign `packages/spine/tests/test_journey_1_member_reports.py`'s bytes at `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` on this base (`db89321a7`, tip `82fb510fa`).**"
- **Door 5064, the ruling-64(b) and ruling-123 second door** (`DOOR-APPEALS-b-r6-5064.md`): "**Verdict: REFUSED, on one blocking finding (B1); RULING 123: NO.**"

**The cure of B1, the same harm in both reports** (`01e50ae6c`).
- **The harm.** An emergency written into her receipt page's contest form got her status page back: no §5.8 deflection, no seal, and no sweep took the card. On a full window the alarm was queued and her page came back unchanged.
- **Now:**
  - When the contest's words trip the wire, `POST /r/{receipt}` answers with `receipt_door.deflection_page`.
  - When the contest engaged her card, the route seals that render by calling the member page's own callback, `deflection_rendered`: one `redirect.deflection_sealed`, the card to `contact_attempted`, and pass 1 takes it. A 409 from the callback, such as on a closed card, seals nothing.
  - When the alarm is queued, the page's last sentence says it waits in line, and nothing is sealed.
  - The `ponytail:` ceiling that pointed at J6's pass 1c is struck in `receipt_door`.
- **Red first,** the witnesses over HEAD:
  - (h): `Tuples differ: (200,[118 chars]itle>Report status</title><body style='font:16[849 chars]ml>") != (200,[118 chars]itle>If someone may be in danger, call 911 now[546 chars]ml>")`;
  - (i): `Tuples differ: (200,[118 chars]itle>Report status</title><body style='font:16[758 chars]ml>") != (200,[118 chars]itle>If someone may be in danger, call 911 now[564 chars]ml>")`.
- **Green:** `Ran 4 tests … OK`, with the form witness.
- **Bite:**
  - the seal removed: `Lists differ: [(0,)] != [(1,)]`;
  - the queued alarm told it was received: `…p>We received what you said, and the campus wi… != …p>We saved what you said, but it is still wait…`.

**Door 5064's A1 (its F1) and A2: one witness,** `test_the_RECEIPT_PAGE_route_s_own_REFUSALS_store_NOTHING`. It covers:
- words the report door refuses (25,000 characters, blank, a NUL): 422, her page unchanged, nothing stored;
- her report id under another report's MAC: refused byte for byte;
- an appeal's own receipt posted: refused byte for byte;
- a receipt no key signed: refused with `_conn` patched to raise.

Bite:
- F1 (refused words filed): `Tuples differ: (200, b"<!doctype html>…[1032 chars]ml>") != (422, b"<!doctype html>…[930 chars]ml>")`;
- an unsigned receipt opening a connection first: `AssertionError: a connection opened for an unsigned receipt`.

**Door 5063's A1 goes to his weekly lock.** Two of ruling 263's sentences say more than their outcome class guarantees:
- `covered`'s "our notice did reach you";
- `correctly_not_covered`'s "the problem was not where you were".

Under class 3 of ruling 259 a DRAFT sentence does not block. They are not changed here. The door's suggested wording and its reasons are in its report.

**Changed assertions, verbatim before → after:**
- **`test_appeals.py`** (unlanded), by AST 176 → 193, none removed. The 17 added:
  - (h)'s six: the receipt absent, the page, the headers, one seal, `contact_attempted`, the sweep's `('waiting_proof', None, 'callback_stage')`;
  - (i)'s five: the receipt absent, the page, the headers, overflow +1, no seal;
  - the refusals witness's six: 422 with her page ×1 in a loop, rows unchanged ×2, refused ×1 in a loop, the unsigned refusal under the patch, `read` None.
  - Plus the helper `_deflection` and campus T10.
- **`test_member_door.py`** (MB-1's): M6's word list gains the deflection page's five strings. By AST, 55 → 55 assertion sites.
- **Journey 1:** its bytes do not move (`git diff --quiet 82fb510fa HEAD` over it and the contract, rc=0). Door 5063's signature at `75407260…` stands, and no re-binding is owed.

**The DRAFT words, verbatim, with their word counts** (also in `exchange/SHEET-DRAFTS.md`):

| words | text |
|---|---|
| 9 | If someone may be in danger, call 911 now |
| 8 | Your words suggest this could be an emergency. |
| 13 | Call 911, or Campus Safety at 555-0199 (demo) — a person answers, immediately. |
| 12 | We received what you said, and the campus will see it too. |
| 17 | We saved what you said, but it is still waiting in line. Do not wait for it. |

The drafts entry's heading says "drafted 12:37 IST". The clock read 12:36:32 when it was written.

**Doors owed on this tip**, delta `82fb510fa..` this note, under §4.8b:
1. door 5063, the ordinary door, re-reading B1's cure;
2. door 5064, the ruling-64(b) door, re-reading B1's cure.

Journey 1 is unchanged, so no new ruling-123 signature is needed. 5064's NO over `75407260…` stands.

**Revert**, newest first, this round: `git revert <this note's commit> 8e83f662e 01e50ae6c`, then round 7's ten (`82fb510fa 687bb8f87 88d3e6f7e 0db7da2ba 6cff863a1 f3c93c7c1 3fec9f975 a32934f50 b1caea522 d72ce1823`). No revert has been run.

### 33 · round-9 note — 2026-10-13 (maker 4976; rulings 64, 89 and 235)

*Appended on `claude/appeals-recut-4976` from `f96b80351`, new commits only. Nothing above is edited.*

**The doors over round 8**, saved verbatim in the session record at `exchange/session-2026-10-11-claude/appeals/`:
- **Door 5063, the ordinary door, under §4.8b** (`DOOR-APPEALS-a-r7-5063.md`): "**Verdict: SAFE. My round-6 B1 is cured.**"
- **Door 5064, the ruling-64(b) and ruling-123 door, under §4.8b** (`DOOR-APPEALS-b-r7-5064.md`): "**Verdict: SAFE, and RULING 123: NO.**"

**Three cures from their advisories, each its own commit:**
- **`8c54027eb` (door 5063's A1).** A database fault on the seal's own connection answered a bare "500 Internal Server Error", with no 911 on it.
  - The route now catches `(HTTPException, psycopg.Error)` around `deflection_rendered` and still answers the deflection page. The appeal stays filed, nothing is sealed, and the card stays `engaged`, unsealed.
  - That is the state of a member page whose render never confirmed: ruling 246's lane, which J6's unlanded pass 1c closes.
  - The lesser case, a fault during `status` after the contest committed, answers MB-1's outage page, safety line first. It is named in the docstring and left as it is.
  - Red, with the route's second connection failing and the witness over HEAD: `AssertionError: Tuples differ: (500, 'Internal Server Error') != (200, "<!doctype html><html lang=en><meta [673 chars]ml>")`.
  - Green: `Ran 2 tests … OK`.
- **`933187945` (door 5064's A1, its D5).** The emergency witness gains a closed-card case. On a `closed_not_campus` card, an emergency from her receipt page still gets the deflection page, with 0 seals and the card left `closed_not_campus/none`.
  - D5 driven (a seal inserted on the callback's 409): the committed emergency witness passed under it. The only failure among the module's 42 was the seal-fault witness counting D5's extra connection (`3 != 2`).
  - With the new case: `AssertionError: Lists differ: [(1, 'closed_not_campus/none')] != [(0, 'closed_not_campus/none')]`.
  - Green: `Ran 1 test … OK`.
- **`805692e93` (doors 5063 and 5064, A2).** One line beside the route's seal in `receipt_door.py`'s docstring. Words only, and no new DRAFT words.

**The seal on her receipt page's route attests sending, not seeing.** The server seals as it composes the page. The seal records that the deflection was sent, not that she saw it, and no record may read it as "she saw the guidance".

**Changed assertions, verbatim before → after.** `test_appeals.py` (unlanded), by AST 193 → 200, none removed. The 7 added:
- the seal-fault witness's four:
  - `self.assertFalse(mine['receipt'] in alarm.text, …)`;
  - `self.assertEqual((alarm.status_code, alarm.text), (200, _page_html(self._deflection('We received what you said, and the campus will see it too.'))), …)`;
  - `self.assertEqual(len(calls), 2, …)`;
  - the (appeals, seals, overlay) row `[(1, 0, 'engaged')]`;
- the closed-card case's three:
  - the receipt absent;
  - `self.assertEqual((late.status_code, late.text), (200, expected), …)`;
  - the (seals, base/overlay) row `[(0, 'closed_not_campus/none')]`.

**Journey 1 and `tools/stranger_sources.json` are untouched:** `git diff --quiet f96b80351 HEAD` over both gives rc=0. Door 5063's signature at `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` stands, and so does door 5064's NO.

**Doors owed**, each round 8 under §4.8b, on the delta `f96b80351..` this note:
1. door 5063;
2. door 5064.

**Revert**, newest first: `git revert <this note's commit> 805692e93 933187945 8c54027eb`, then round 8's `f96b80351 8e83f662e 01e50ae6c`. No revert has been run.

### 33 · round-10 note — 2026-10-13 (maker 4976; rulings 64, 89 and 235)

*Appended on `claude/appeals-recut-4976` from `3ccfd87c5`, new commits only. Nothing above is edited.*

**The doors over round 9**, saved verbatim in the session record at `exchange/session-2026-10-11-claude/appeals/`:
- **Door 5063, the ordinary door, under §4.8b** (`DOOR-APPEALS-a-r8-5063.md`): "**Verdict: SAFE.**"
- **Door 5064, the ruling-64(b) and ruling-123 door, under §4.8b** (`DOOR-APPEALS-b-r8-5064.md`): "**Verdict: SAFE, and RULING 123: NO.**"

**Two cures from their advisories:**
- **`19a181d1c` (door 5064's A1).** The seal's catch was wide and silent. It now splits:
  - the callback's `HTTPException` (nothing live, e.g. a closed card) stays silent;
  - a `psycopg.Error` logs one warning, "receipt door: the seal failed (<class>) on card <card id>", the way the sibling catch "receipt door: the contest failed" does. It never carries her words or a receipt.
  - Her page is unchanged.
  - Red, the extended witness over HEAD: `AssertionError: no logs of level WARNING or higher triggered on packages.spine.api.app`.
  - Green: `Ran 2 tests … OK`.
- **`6032737f6` (door 5063's A1).** The comment at the seal call in `_contest_from_page` now reads: "the member page's own seal, at this render (§5.8). It records that the deflection was SENT, not that she saw it". This is words only.

**Changed assertions, verbatim before → after.** `test_appeals.py` (unlanded), by AST 200 → 203, none removed.
- Before: `with mock.patch.object(api, "_conn", second_fails):`.
- After: `with mock.patch.object(api, "_conn", second_fails), self.assertLogs("packages.spine.api.app", level="WARNING") as logs:`.
- Added:
  - `self.assertEqual(logs.output, [f"WARNING:packages.spine.api.app:receipt door: the seal failed (OperationalError) on card {mine['card_id']}"], …)`;
  - `self.assertFalse(any(mine["receipt"] in m or "trapped" in m for m in logs.output), …)`.
- The witness's earlier assertions are unchanged. The deflection page is still compared byte for byte, and the (appeals, seals, overlay) row is still `[(1, 0, 'engaged')]`.

**Journey 1 and `tools/stranger_sources.json` are untouched:** `git diff --quiet 3ccfd87c5 HEAD` over both gives rc=0. Door 5063's signature at `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` stands, and so does door 5064's NO.

**Doors owed:** doors 5063 and 5064 read round 10 with the landing's texts.

**Revert**, newest first: `git revert <this note's commit> 6032737f6 19a181d1c`, then round 9's `3ccfd87c5 805692e93 933187945 8c54027eb`. No revert has been run.

### 33 · round-11 note — the migration re-keyed 0129 → 0132 — 2026-10-13 (maker 4976; class 7 of ruling 259; rulings 64, 89 and 235)

*Appended on `claude/appeals-recut-4976` from `1f069b85a`. Nothing above is edited. Every "0129" this entry's earlier notes give for the appeals' migration (`appeals_by_clock`) reads as **0132** from `8d9a76ba6`. The notes stand as the number then stood.*

**Why the number moved.**
- Main (`659efeedd`) took 0129 for HARDENER-1.
- AC-10 re-keyed to 0130 (`claude/ac10-crash-5021` at `77b93485c`).
- STAGING-1 is being re-keyed to 0131.
- The appeals land after both, so their migration takes 0132.

**Every byte moved, before → after (`8d9a76ba6`):**
- `db/migrations/0129_the_appeal_count_has_an_index.sql` → `db/migrations/0132_the_appeal_count_has_an_index.sql` (`git mv`).
- Line 1: `-- 0129 — THE APPEAL COUNT HAS AN INDEX …` → `-- 0132 — …`, with the old line struck beside it and a dated RE-KEYED paragraph (6 lines). The older header paragraphs keep 0129 where they tell the number as it then stood.
- The self-record: `VALUES ('0129', …)` → `VALUES ('0132', …)`.
- The file has no `COMMENT ON` and no body comment naming its number.
- `intake/damper.py`: "served by 0129's `appeals_by_clock`" → "served by 0132's …".
- `test_damper.py`: the plan test's message "0129 built for this predicate" → "0132 built …". The message only; the assertion is unchanged.
- `ARCHITECTURE_MAP.md`, regenerated on the branch: the row `0129_the_appeal_count_has_an_index.sql` → `0132_…`. The branch's count stays 129.
- **Not moved:**
  - `test_migrations.py` has no key for this migration (it adds no weakening, no ALWAYS trigger and no RLS), so it is untouched.
  - No apply-harness probe names the migration.
  - `appeal.py`'s three mentions of 0129 are struck history about the receipt-token column round 5b removed, and they stay.

**The anchors**, by `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`'s own definition: each `db/migrations/[0-9]*.sql` through `test_migrations.strip_comments`, then `ENABLE\s+ALWAYS\s+TRIGGER` and `ENABLE\s+ROW\s+LEVEL\s+SECURITY`, IGNORECASE.
- The appeals' 0132 alone: ALWAYS 0, RLS 0. Its only statement is `CREATE INDEX`.
- Over the probe's merged corpus (main + AC-10 + the appeals; 131 files, 0001–0130 and 0132): ALWAYS 110, RLS 64. That equals the probe's pinned 110 and 64, and the appeals move neither.
- **At landing:** with STAGING-1's two, the anchor is main 107 + AC-10 3 + STAGING-1 2 + the appeals 0 = **112**. The re-measure is STAGING-1's to carry.

**The scratch merge** is at `<scratchpad>/4976/r11/probe`:
- **How it was built:**
  - a local `git clone` of AC-10's probe at `d7e6c0bd2` (main `659efeedd` + AC-10 `77b93485c`);
  - then this branch, brought in from this worktree by a local `git fetch` of the worktree's own path (no remote);
  - then `merge --no-ff --no-edit 8d9a76ba6`, committed in the probe as `f3cd73465`.
- **The base:** AC-10's probe. STAGING-1's probe does not exist yet, and 0131 is reserved for STAGING-1.
- **Three files conflicted.** All are resolved by `<scratchpad>/4976/r11/resolve_4976.py`, both sides kept whole:
  - `exchange/CHECKER_CHANGES.md`, 1 hunk: main's and AC-10's entries, one blank line, then MB-1's and the appeals'. The result is append-only against main (+1105/−0).
  - `ARCHITECTURE_MAP.md`, 3 hunks: both rows kept, then regenerated. Regeneration moved 3 count lines, which were merge artifacts: `**98 modules · 496 public symbols**` → `**100 modules · 516 public symbols**`, `**165 files**` → `**167 files**`, and `**130 migrations**` → `**131 migrations**`.
  - **`tools/stranger_sources.json`, 1 hunk, outside the brief's list.** AC-10 re-bound journeys 3 and 4, and this unit re-bound journey 5, on adjacent lines. Each line is taken from the side that moved it: journeys 3 and 4 from AC-10, journey 5 from the appeals. Journey 1 merged clean to this unit's `75407260…`.
  - `test_migrations.py` did not conflict; this branch does not touch it.
- **The gapless result.** It is red by design, on the reserved 0131:
  - `test_migrations_exist_and_gapless`: `AssertionError: Lists differ: [1, 2[479 chars]… 128, 129, 130, 132] != [1, 2[479 chars]… 128, 129, 130, 131]`.
  - `test_migration_release`'s corpus test refuses the same gap: `AssertionError: 1 != 0 : migrate: REFUSED: migration versions must be contiguous from 0001`.
  - Both turn green once STAGING-1's 0131 lands before this unit. No stand-in was added.
  - The branch alone (0001–0128 and 0132) is refused by the gapless test by construction. It is shaped for the merge.
- **The apply harness** applies `sorted(glob('*.sql'))` with no contiguity check. On the probe it printed `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · …`, then `• applied 0132_the_appeal_count_has_an_index.sql · sha reconciled 8719f14e0c72…`, then `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.

**Doors owed:** 5063 and 5064 read the re-key with the landing.

**Revert**, newest first: `git revert <this note's commit> 8d9a76ba6`, then round 10's `1f069b85a 6032737f6 19a181d1c`. No revert has been run.

### 33 · round-12 note — the landing number and the merged proof — 2026-10-13 (maker 4976; rulings 64, 89, 123 and 235)

*Appended on `claude/appeals-recut-4976` from `051965c62`. Nothing above is edited.*

**The landing order and the number.** The order is main `659efeedd` (HARDENER-1, 0129, entry 32) → AC-10 (0130, entry 33) → STAGING-1 (0131, entry 34) → the appeals (0132). This unit's register entries 32 and 33 (with their notes) are read together as **entry 35** at landing. Their headings are not edited.

**The proof is a scratch merge** onto STAGING-1's final probe, at `<scratchpad>/4976/r12/probe`.
- **How it was built:**
  - a local `git clone` of `<scratchpad>/5100/r6/probe` at `86aa496fb` (main + 0130 + 0131);
  - `objects/info/alternates` names the shared object store, so the appeals' commits are read from disk, not fetched;
  - `git merge --no-ff --no-edit 051965c62`, committed inside the probe only as `d28928c9f03cd4dc69ef4b8903db5a363220d1ad`, with parents `86aa496fb` and `051965c62`.
- **Three files conflicted, and nothing else.** Each was resolved by `<scratchpad>/4976/resolve_4976.py`, which refuses any other conflicting file:
  - **`exchange/CHECKER_CHANGES.md`, 1 hunk:** the probe's side whole (HARDENER-1's 32, AC-10's 33 read as 32, STAGING-1's 34 read as 32), one blank line, then the appeals' whole addition over `a2eed0dfb` (119,097 bytes).
    - The probe's register starts with `86aa496fb`'s and with `659efeedd`'s (True, True) and ends with the appeals' addition (True).
    - Numstat against `86aa496fb`: +931/−0.
  - **`ARCHITECTURE_MAP.md`, 4 hunks:** the probe's side, then regenerated by `tools/archmap.py`. Its diff against the probe's own map is exactly this unit's additions:
    - module and symbol counts 98/496 → 100/516;
    - the appeal and receipt-door symbols and modules;
    - test files 166 → 168 (`test_appeals.py`, `test_member_door.py`);
    - migrations 131 → 132 and the `0132_…` row;
    - routes 63 → 66: `GET`/`POST /r/{receipt}` and the seat's two appeal routes, with MB-1's `GET /api/reports/{report_id}` gone.
  - **`tools/stranger_sources.json`, 1 hunk:** each bound line from the side that moved it. Journeys 3 and 4 come from AC-10 (in the probe) and journey 5 from the appeals. Journey 1 merged clean to the appeals' `754072608…`.
- **`test_migrations.py` did not conflict.** The appeals do not touch it. Under L6, 0132 needs no key: `ALLOWED_WEAKENINGS.get(version, [])` defaults to empty, and 0132's only statement is `CREATE INDEX`, which no enumerated weakening spelling matches. `"0129"`, `"0130"` and `"0131"` keep their own blocks.

**The ALWAYS anchor, by definition and measurement.** The definition is the test's own: each `db/migrations/[0-9]*.sql` through the probe's `test_migrations.strip_comments`, then `ENABLE\s+ALWAYS\s+TRIGGER` and `ENABLE\s+ROW\s+LEVEL\s+SECURITY`, IGNORECASE.

| corpus | files | ALWAYS | RLS |
|---|---|---|---|
| main 0001..0129 | 129 | 107 | 64 |
| 0130 | 1 | 3 | 0 |
| 0131 | 1 | 2 | 0 |
| 0132 | 1 | **0** | 0 |
| merged | 132 | **112** | 64 |

The one assertion stays `…stripped), 112,`. The appeals add none.

**Runs on the probe**, once each, one per call, `SPINE_TEST_WORKER=4976`:

| run | load (1-min) before | result |
|---|---|---|
| test_migrations | 4.52 | `Ran 10 tests in 0.422s` / OK; `test_migrations_exist_and_gapless … ok`, `L6: … ok` |
| test_migration_release | 3.96 | `migration-release: current corpus 132 hashes and repeat verified` / `Ran 18 tests in 39.085s` / OK |
| test_schema_immutability | 7.04 | `Ran 6 tests in 17.334s` / OK |
| apply harness (`CONTAINER='spine-scratch-pg-4976'`) | 6.94 | exit 0 (lines below) |
| test_appeals | 9.50 | `Ran 42 tests in 36.916s` / OK |
| test_member_door | 8.75 | `Ran 6 tests in 19.456s` / OK |
| test_journey_1_member_reports | 8.27 | `Ran 1 test in 20.885s` / OK |
| test_journey_5_verifier_establishes | 8.24 | `Ran 1 test in 21.257s` / OK |
| test_damper (both sides changed it) | 9.46 | `Ran 58 tests in 22.995s` / OK |
| test_human_act_actor (both sides changed it) | **11.83** | `Ran 10 tests in 18.113s` / OK |
| test_suite_integrity | **11.26** | `Ran 6 tests in 39.984s` / OK |
| test_fictional_register | 9.63 | `Ran 13 tests in 12.768s` / OK |
| test_stranger | — | `Ran 34 tests in 4.852s` / OK |
| `tools/archmap.py --check` on the probe | — | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

The apply harness printed:
- `• applied 0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`
- `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 14a7347293bb…`
- `• applied 0131_a_staged_event_is_kept.sql · sha reconciled c429cad1bbeb…`
- `• applied 0132_the_appeal_count_has_an_index.sql · sha reconciled 8719f14e0c72…`
- `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`

**A slip, disclosed:** the 1-minute load read 11.83 before `test_human_act_actor` and 11.26 before `test_suite_integrity`. Those two runs went ahead without the bounded minute's wait; both passed.

**Ruling 123 and the sealed set:**
- `git diff --name-only a2eed0dfb..051965c62` (48 files) ∩ the 14 bound files = journeys 1 and 5. Both were re-bound in-branch and signed by door 5063: journey 1 at `754072608…`, journey 5 at `01591afc…`.
- `check_source` on the probe: `source contract OK`.
- SEALED (12 entries) ∩ the diff = `[]`.

**The person-data guard** over `a2eed0dfb..051965c62`: 48 paths, 9,859 added lines, `line hits 0 [], joined []`.

**The branch alone is red by construction.** It holds 0001–0128 and 0132; 0129–0131 are absent, so the gapless law and the release tool refuse it. It lands only as the merged state proven above.

**Doors owed:** doors 5063 and 5064, round 9, over `3ccfd87c5..` this note (rounds 10–12) and over the probe at `d28928c9f`.

**Revert**, newest first: `git revert <this note's commit> 051965c62 8d9a76ba6`, then round 10's `1f069b85a 6032737f6 19a181d1c`, then round 9's `3ccfd87c5 805692e93 933187945 8c54027eb`. No revert has been run.

### 33 · round-13 note — the landing number read as 36 — 2026-10-13 (maker 4976; rulings 64, 89 and 235)

*Appended on `claude/appeals-recut-4976` from `edc2b102a`. Nothing above is edited.*

**A correction to the round-12 note.** That note's landing order left MB-1 out. The hand's corrected order (from door 5120's finding on AC-10) is RULINGS-1 → R-1 → AC-10 (0130, entry 33) → STAGING-1 (0131, entry 34) → MB-1 (its entries 32a to 32e, read as 35a to 35e) → the appeals (0132) → EM-1 (37). So this unit's entries 32 and 33, with their notes, are read together as **entry 36** at landing, not 35. The migration stays 0132, since MB-1 adds none. No heading is edited.

**How the landing merges onto MB-1.** MB-1 lands as one commit that applies its doored tip `db89321a7`, an ancestor of this branch since the round-5b re-cut. On a stand-in of that base, a plain merge from `a2eed0dfb` conflicts in eight files. The landing's window therefore merges with `db89321a7` as the merge base. Main's side of each file that only MB-1 changed is then MB-1's tip itself, so where this unit changed MB-1's files further, the merged file is this unit's, with no conflict. The register, the map and the stranger-source contract are resolved by round 12's rule.

### 33 · round-18 note — ruling 261 cited by its line, and journey 1 re-bound — 2026-10-15 (maker 4976; rulings 64, 89, 123 and 235)

*Appended on `claude/appeals-recut-4976` from `c51a506d1`. Nothing above is edited.*

**The cure (records door 5137's A3, on #338).** Five comments and docstrings put the hand's reading of ruling 261 in quotation marks as his selection: `report_contest` in `api/app.py`, the module docstring of `api/receipt_door.py`, `test_her_RECEIPT_page_files_a_CONTEST_in_her_NAME` in `test_appeals.py`, and two comments in journey 1 (the `SESSIONLESS` entry for `POST /r/{receipt}`, and `_page_html`'s form). His selected option is "Yes to both" (`exchange/RULINGS_2026-10-13.md:11`). Each site now cites the ruling with that line, quotes only that label, and states the reading without quotation marks. No code, assertion or test moves. The map's `report_contest` line is regenerated.

**The re-binding** (ruling 123, `exchange/RULINGS_2026-09-30.md:15-19`; in-branch under ruling 235):
- Journey 1's digest moves `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` → `8af2dbf8a955eff0e6183926aad4319d85435b482d261e38715ca9397924364f` (71,173 bytes). Its only change is the two comments above (+6 −4).
- The refusal first, at 23:53:59 IST: `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- After the edit, at 23:54:05: `source contract OK`.
- Journey 5 does not move.

**Doors owed on this re-binding:** ruling 123's two, an ordinary door's signature over journey 1's bytes at `8af2dbf8…` and a second door's written NO. Door 5063's signature at `75407260…` covers the bytes before this note, not these.

**Revert:** `git revert <this note's commit>`. No revert has been run.

## 38 (provisional; the landing note numbers it) · 2026-10-25 — the landing engine: one tool, `tools/landing`, and a manifest per unit replace the bespoke landing windows (ruling 278, `exchange/RULINGS_2026-10-14.md:7`)

*Appended on `claude/landing-engine-cure-6328` by maker 6336, as `exchange/CHECKER_CHANGES.md:3` asks of a `tools/` instrument before it merges. Nothing above is edited.*

**What it replaces.** Its package docstring says it performs "each check of the eight bespoke landing windows except those its catalogue map marks" generated away or dropped (`tools/landing/__init__.py:2`). The windows were one script per unit; the engine is one tool, driven by a TOML manifest per unit under `tools/landing/manifests/`.

**What it checks.** Its five commands are `check`, `dry`, `run`, `gate` and `records` (`tools/landing/__main__.py:226`), and each refusal the engine makes is one line opening `REFUSE: `, while argparse refuses a command line it cannot parse with its own usage message, on stderr, with exit 2. `tools/landing/CATALOGUE_MAP.md` traces each check of the windows' catalogue to where the engine does it: for a check the engine performs, it names the test that tampers a fixture so that the check must refuse where one exists, and says why where none does; for a check generated away or dropped, it gives the reason. Among them: the inputs and their pins; the base and the origin; the merge, one declared strategy per file both sides changed; this register appended only, a register row admitting no strategy but `register-append`; the merged tree's own checks; the guard on person data over every carried record; the generated texts; and the write of the banner and the log entry. `records` admits a manifest only when its digest, its signing door aside, equals the one the code lane's README carries on main. `check`, `dry` and `run` admit a `--manifest` only when its digest, its signing door aside, equals that of the committed manifest of its file name under `tools/landing/manifests/` (in the tip's tree for a `tip = "self"` manifest, else in main's), and a bespoke row's pinned file only when it is the committed one beside it (`checks.bound`). `manifest.load` refuses a typed title holding a control character, which could otherwise forge the README's digest line. A founder basis names its ruling by number and file:line with a statement in the engine's own words, which the field rule reads like every typed field, and a typed quotation of the ruling is refused at load (`manifest.load`); the opening of a cite is its line's heading marker and nothing more, and a decision that rests on a ruling may name that ruling's line, which must be a ruling's heading on main (`checks.cites`); the Landing-Basis of the code lane and of each records part names its ruling by number and line and quotes none of it (`texts.basis_value`). A records-lane row's last line is compared only when the manifest pins one, and its sha256 binds every byte (`checks.inputs`). A generated README row names the carried file, its bytes and its digests, and gives a verdict word only where the report's last line is exactly `SAFE` or `REFUSED`; any other last line reads "in the report", so no README copies a report's words (`carry.table`). A carried report that ends `REFUSED` and holds no bold B heading is retold by its heading and last line, with the words that it holds none, and never refused (`texts.door_line`, `texts.refusal_sentence`). When the manifest holds reports back, the landing message and the banner each count the door reports carried against those the manifest carries or holds, the signing door's among them, and name each held report that ends `REFUSED` as not quoted, and the log entry names every held report; one function measures these for the three texts (`texts.record_facts`). A decision whose door's report is held prints that door, its round, the advisory ids and the hand's disposition, with the engine's own words that the report is held from the record, and no heading, last line or other word of that report; a decision whose report is neither carried nor named as held refuses, and so does a file only the hand's checkout holds (`texts.advisories`). The gate holds on two things: another gate's oracle, seen as a line of `ps -axo args=` naming `evals/run_evals.py` and whose executable, its first word or a longer leading run of its words that is an existing file, has a basename beginning `python` or `pypy` in any case (`gate.interpreter`), and Docker down; it has no load ceiling, because the windows' load hold rested on ruling 284, which rules session pacing and names no load ceiling (`exchange/RULINGS_2026-10-14.md:23`).

**What it does not do.** Its own code runs no `git commit`, no `git push` and no pull-request merge: for a `merge` unit it runs `git merge --no-ff --no-commit` in its temporary clones and in `<clone>` (`tools/landing/merge.py:255`), then quits the merge so no merge state is left (`tools/landing/merge.py:286`); for a `merge-tree` unit it runs `git merge-tree --write-tree` (`tools/landing/merge.py:246`) and `git read-tree -m -u` (`tools/landing/merge.py:264`), neither of which commits. Its gate runs the merged tree's own `scripts/land.sh`, which, as main holds it, commits on a branch, pushes that branch and opens the pull request, and merges nothing; the hand merges.

**Its witnesses.** One hermetic test module, `packages/spine/tests/test_landing_engine.py`.

**Doors.** This branch was rebuilt on origin's head `4ef7625d4` with every tree identical, so where this paragraph names a commit that a door judged before the rebuild, it names the rebuilt commit that carries its tree, but for maker 6470's ten commits, whose changes maker 6481 rebuilt in new words and whose trees no rebuilt commit carries. Doors 6332 (ordinary) and 6333 (bypass) judged the pre-rebuild commit whose tree `6afcdf417` carries, and each report ends `REFUSED`; doors 6342 (ordinary) and 6343 (bypass) judged the pre-rebuild commit whose tree `61ab48594` carries, and each report ends `REFUSED`; the commits after `6afcdf417` up to `61ab48594` are maker 6336's answer to the first pair's blocking findings, and the commits after `61ab48594` up to `91f146943` are maker 6346's answer to the second pair's. Doors 6404 (ordinary) and 6405 (bypass) judged the pre-rebuild commit whose tree `91f146943` carries: 6404's report ends `SAFE`; 6405's ends `REFUSED`, and it is held from the record beside two prechecks' reports held for person data, while the founder weighs all three. Precheck 6419, neither an ordinary nor a bypass door, judged the pre-rebuild commit whose tree `ecd8f42d8` carries, and its report ends `REFUSED`; it is held from the record because its bytes fail the guard on person data. The commits after `91f146943` up to `42edb4237` are makers 6418's and 6439's. Precheck 6450, neither an ordinary nor a bypass door, judged the pre-rebuild commit whose tree `42edb4237` carries, and its report ends `SAFE`; door 6455 (ordinary) judged the same commit, and its report ends `REFUSED`; door 6456 (bypass) judged the same commit, and its report ends `SAFE`. Maker 6470 then answered door 6455's report and three findings of investigator 6459's report in ten commits over that commit. Precheck 6476, neither an ordinary nor a bypass door, judged those ten commits, and its report ends `REFUSED`. The commits after `42edb4237` up to `c716335d2` are maker 6481's answer to precheck 6476's report: the first eight rebuild maker 6470's changes in new words, and the commits after those eight answer the rest of that report and name the reports of maker 6470 and precheck 6476 in the manifest. The commits after `c716335d2` up to `8a5fae334` are maker 6504's: the manifests and the generated texts cite each ruling of their law lists by number and line, J6's manifest pair leaves the unit, a lane row's last line becomes optional, and every span the screen classes NEW is re-worded. The commits after `8a5fae334` up to `29381d487` are maker 6511's: a README row no longer copies a report's heading or last line, the manifest holds back each report other than the code lane's two whose bytes the screen does not clear and names maker 6511's round-8 report as the final maker, and this entry and the catalogue map say so. The commits after `29381d487` up to `66c817ae4` are maker 6516's: a decision whose door's report is held prints no word of that report and one whose report is neither carried nor held refuses, the records lane takes maker 6511's round-8 report, the manifest names maker 6516's round-9 report as the final maker, and this entry and the catalogue map say so. The commits after `66c817ae4` up to `26d0dc4bf` are maker 6519's: the reason given for holding one bypass door's report is re-worded, the first decision's disposition now names a report held back from the record as an exception that waits on the founder, the records lane takes maker 6516's round-9 report, the manifest names maker 6519's round-10 report as the final maker, and this entry says so. Precheck 6524, neither an ordinary nor a bypass door, judged `26d0dc4bf`, and its report ends `SAFE`; door 6531 (ordinary) judged the same commit, and its report ends `SAFE`; door 6532 (bypass) judged the same commit, and its report ends `SAFE`; banner door 6534 judged the dry run's package at the same commit, and its report ends `REFUSED`; disclosure door 6533 judged the push of the commits after `4ef7625d4` up to `26d0dc4bf`, and its report ends `SAFE`. The commits after `26d0dc4bf` up to `e00b5d7ec` are maker 6539's answer to 6534's B1: the manifest's sentence on the catalogue map and this entry's are re-worded, the records lane takes the reports of makers 6519, 6537 and 6538 and those of the round-10 ordinary and bypass doors and the banner door, precheck 6524's report is named not carried, the manifest names maker 6539's round-13 report as the final maker, and the Reversal cite follows the line it names. Disclosure door 6544 judged the push of `e00b5d7ec`, and its report ends `SAFE`; banner door 6546 judged the dry run's package at `e00b5d7ec`, and its report ends `REFUSED`. The commits after `e00b5d7ec` up to `ee8940cd3` are maker 6551's answer to 6546's B1: the catalogue map's rows H2 and H9 say why no test makes their check refuse, so the manifest's sentence on the map and this entry's hold for every row, and the map's count line follows; the records lane takes maker 6539's round-13 report and banner door 6546's, the two disclosure doors' reports are named not carried, the manifest names maker 6551's round-14 report as the final maker, and the Reversal cite follows the line it names. Disclosure door 6556 judged the push of the commits after `e00b5d7ec` up to `ee8940cd3`, and its report ends `SAFE`; banner door 6557 judged the dry run's package at `ee8940cd3`, and its report ends `SAFE`. CI's records door then judged pull request #343, the landing commit the gate built from `ee8940cd3`, and refused it, and the pull request was closed unmerged. The commits after `ee8940cd3` up to `c03dbb02a` are maker 6566's answer to that review's blocking finding and its advisories: this entry, the catalogue map's load-hold row, the gate's hold comment and its test's comment give the reason for having no load ceiling from ruling 284; the package docstring, the manifest's sentence quoting it and this entry say the engine performs each check the catalogue map does not mark generated away or dropped, and that argparse's own refusal of a command line is the one refusal not opening `REFUSE: `; the manifest's list of rulings now names nine, adding 282, 241, 123 and 13, each cited by its line; what does not change names the test module the suite gains; this paragraph gives the verdict of each held door report it names by number, and why it is held, and none of its grounds, and the manifest's reason for holding one bypass door's report likewise gives why it is held and none of its grounds; the records lane takes maker 6551's round-14 report and banner door 6557's, the manifest names maker 6566's round-15 report as the final maker, and the Reversal cite follows the line it names. Disclosure door 6569 judged the push of the commits after `ee8940cd3` up to `c03dbb02a`, and its report ends `SAFE`; banner door 6571 judged the dry run's package at `c03dbb02a`, and its report ends `SAFE`. CI's records door then judged pull request #344, the landing commit the gate built from `c03dbb02a`, and refused it, and the pull request was closed unmerged. The commits after `c03dbb02a` up to `92355cdb2` are maker 6574's answer to that review's blocking finding and to two of its advisories: the reports on this unit written before `92355cdb2` that the record lacked are now saved in it, CI's two reviews, the reports of disclosure doors 6556 and 6569 and those of investigators 6321, 6407, 6459 and 6508, and the manifest names each, with maker 6566's report and banner door 6571's, in the records lane or as not carried; the first decision's disposition now limits its rule to the reports written before the code pull request opens and says that the CI door's review of a pull request stays on it; the package docstring now opens with the words the manifest quotes, and this entry's cite of them and its Reversal cite follow their lines; the manifest names maker 6574's round-16 report as the final maker. Banner door 6578 judged the dry run's package at `92355cdb2`, and its report ends `REFUSED`. The commits after `92355cdb2` up to `90e171066` are maker 6582's answer to 6578's B1: the sentence on the reports written after its commit, and the manifest's comment on them, say what neither text can do with each report they list; the records lane takes maker 6574's round-16 report and banner door 6578's, the manifest names maker 6582's round-17 report as the final maker, and the Reversal cite follows the line it names. Banner door 6585 judged the dry run's package at `90e171066`, and its report ends `REFUSED`. The commits after `90e171066` are maker 6586's answer to 6585's B1: the sentence below on the reports written after this commit, and the manifest's comment on them, name those reports by kind and give no count of them; the first decision's disposition now holds of any further report on the unit written before the code pull request opens; the other sentences of this entry and of the manifest that maker 6586's report lists as holding of only part of what they spoke of are re-worded; the records lane takes maker 6582's round-17 report and banner door 6585's, the manifest names maker 6586's round-18 report as the final maker, and the Reversal cite follows the line it names. From `26d0dc4bf`, the commit the last full-scope code doors 6531 and 6532 judged, to `c03dbb02a`, no `.py` file changed except in its comments and docstrings: the commits up to `ee8940cd3` changed only this register, the catalogue map and the manifest, and each line the commits after it changed in a `.py` file is a comment or a docstring line; maker 6574's commit moves the package docstring's title line below its opening paragraph and changes no `.py` file otherwise, and the commits of makers 6582 and 6586 change none. Reports on this unit are also written after this commit, and neither this paragraph nor the manifest this commit holds can give their verdicts or pin their bytes. Among them are maker 6586's report on it, which the manifest names by its path as the final maker's and whose digest the dry run fixes; the report of the banner door that reads the package built from it, which is named before `run` and which the code pull request holds as the signing door's; and each review the CI door writes of the code pull request or of a records part, which judges that pull request and whose file no text can name. The counts of reports above leave all of them out; the landing texts name the first two, count both among the files this commit carries and count the signing door's among the door reports on this unit, and no count the texts give takes in a review the CI door writes after this commit. Of the saved door reports this paragraph names, the records lane holds those of doors 6531, 6532, 6534, 6546, 6557, 6569, 6571, 6578 and 6585 and CI's two reviews; every other is held from the record, and the landing message's list of reports not carried names each with its reason, which for those not given above is a private working path, words the ruling-text screen classes as new, or both.

**Reversal.** A reviewed reversal PR removes together what the manifest's `revert` names (`tools/landing/manifests/landing-engine.toml:236`): the engine's package, its test module, its manifests, its catalogue map and the regenerated map's rows, the units landed through it staying; and it appends a dated entry here pointing back to this one; this entry stays.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "38 (provisional; the landing note numbers it) · 2026-10-25" to this note, lands as entry 37.*

## 34 (provisional, living-loop-clock) · 2026-10-26 — the named replay's contract moves with the living loop, whose quiet-hours leg now holds at every campus minute (rulings 64, 123, 235 and 286)

*Entered by the maker on this unit's own branch, as rulings 123 (`exchange/RULINGS_2026-09-30.md:15-19`) and 235 (`exchange/RULINGS_2026-10-11.md:5`) provide. The heading's number is provisional: the landing generates the landed number, under ruling 286 (`exchange/RULINGS_2026-10-14.md:31`).*

- **What moved:** the contract file `tools/stranger_sources.json` changes in one value only, the digest it keeps for `packages/spine/tests/test_living_loop.py`. Main holds `2ad86c75ef65a5f532ffae6f2048d94db50995065f0487724a2ab7e0c541c8d6`; this unit holds `8c7f38e6f43d5f871a072d03e4fce41f7de7a0626c70a299b4d32755629f8f77`, the file's sha256 as this unit carries it, computed twice with equal results (`shasum` and `stranger_capture.digest`). Every other field of the contract matches main's when the two are compared field by field: the top-level keys, `reviewed_base`, the six `required_ids` in their order, the fourteen names under `files`, and the thirteen digests besides this one.
- **Why:** this unit edits that file. The quiet-hours leg of `LivingLoop.test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it` now takes its window from the present campus moment, through `_quiet_window_covering`, where it used to write a fixed window whose end, being exclusive, left campus minute 23:59 unheld. A new database-free witness, `QuietWindowHoldsAtEveryCampusMinute`, checks that this window holds a routine notice at a campus 23:59. The edit changes the file's bytes, and `check_source` in `tools/stranger.py` compares each bound file byte for byte, so the contract has to move as well. A change of this kind falls under ruling 64 (`exchange/RULINGS_2026-09-24.md:78`), and ruling 123 (`exchange/RULINGS_2026-09-30.md:15-19`) brings this file under it.
- **Refused before the move:** the branch commit that carries the file's new bytes beside the old digest (a commit on the unit's branch, never on main) was checked with a clean tree. There, at 2026-10-26T22:01:19Z (`date -u`), `check_source(root=…)` raised its `Refused` error, naming `packages/spine/tests/test_living_loop.py` as differing from the contract; and at 22:01:31Z `test_stranger` gave `Ran 34 tests in 1.455s` and failed with 44 errors, each of them that same refusal. After the move, on planted roots outside the worktree, each with all fourteen files the contract names plus one contract (22:04:25Z to 22:04:26Z): main's contract over this unit's files gives that same refusal; this unit's contract over them gives `PASS, bound files 14`; with one byte of the file changed, this unit's contract gives that same refusal; and with main's copy of the file put back, this unit's contract gives that same refusal too, so it accepts the new bytes and not the old ones.
- **What ruling 123 requires, item by item:**
  1. Requirement: a signature by an ordinary door over the file's whole sha256, `8c7f38e6f43d5f871a072d03e4fce41f7de7a0626c70a299b4d32755629f8f77`. Its evidence: that signature, in the report of this unit's ordinary door.
  2. Requirement: a written NO from a second door, answering its one question. Its evidence: that door's report on this unit.
  3. A digest for each changed bound file: one, given above.
  4. The refusal comes before the move: given above.
  5. This entry, with the revert and the digest line below.
- **Revert:** `git revert` of this unit's landing commit, which takes back the file's new bytes, its digest and this entry in one step.
- **Left for the landing:** this entry's number alone, which the landing generates (ruling 286); no landing step writes a sha, a verdict or a digest here.
- **Ceiling:** PG-1 edits the same file and moves the same digest. Whichever of the two lands second derives the merged file again, with its digest and its refusal before the move, under a fresh second door.
- **Digest:** the next digest after the landing.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "34 (provisional, living-loop-clock) · 2026-10-26" to this note, lands as entry 38.*

## 39 (provisional; the landing note numbers it) · 2026-10-29 — the migration lint admits migration 0133's reviewed re-statement of `spine.card_triage_signals` (K1-NATIVE-REFUSAL; stream L)

*Carried by stream L at landing; written by maker 6433. The entry number 39 and its date were filled in by the hand when it wrote the entry into the branch, the number provisional until the landing note numbers it; migration 0133's key is the hand's to assign at integration. Where a commit is meant below, it is the squash commit that lands this unit.*

- **What changed:** `packages/spine/tests/test_migrations.py`, one key and nothing else. Before, the `ALLOWED_WEAKENINGS` dict closed on `"0131": [],` with no `"0133"` key. After, it closes on `"0133": ["CREATE OR REPLACE VIEW"],`, in the shape of the 0113 entry, under a comment naming what is re-stated (0113's view whole, plus one OR arm on `refused`), what is unchanged (the column list, the owner, the grants, report presence, the outage floor) and the two re-witnesses below. Of those unchanged properties, the live probe below re-witnesses the column names, the grant set, report presence and the refused console reader; the owner rests on 0133's own text, its `OWNER TO spine_console_owner` line, and no probe reads it.
- **Why:** a committed native model refusal (Anthropic `stop_reason: "refusal"`, an empty content array) must reach triage priority before its pass ends. Migration 0133 re-states `spine.card_triage_signals` so that `refused` also reads a trusted step-level refusal: a staged `understand.abstained` whose `cause` is `refusal`, whose `_actor` is the `ai_run` its `ai_run_id` names, on a step u1 to u8. Its `CREATE OR REPLACE VIEW` is an enumerated L6 shape, so the migration cannot land without this key. The SQL was not respelled to slip past the lint.
- **The refusal, recorded first:** with migration 0133 in the tree and this key removed, `test_migrations` fails L6: `0133_native_refusal_reaches_triage.sql: L6 — weakening shape(s) not enumerated in ALLOWED_WEAKENINGS: ['CREATE OR REPLACE VIEW'] vs []` · `Ran 10 tests in 0.406s` · `FAILED (failures=1)`. With the key, at the landing head: `Ran 10 tests in 0.401s` · `OK`.
- **The re-witness:**
  - Live, in db/apply_harness.py: `probe_0133_native_refusal_reaches_triage()`, called once beside the 0113 block. Each case uses its own card: the trusted refusal reads `refused = true`; five untrusted shapes read `false` (actor type, actor reference, missing run id, step outside u1 to u8, another cause); a card without a report stays absent; the column list and the grant set equal those measured on main's schema at 0132, and the console reader role is refused a read. The 0113 asserts keep running against the replaced view. At the landing head: the probe prints `• 0133: a trusted native refusal reads refused (true), five untrusted shapes read false, a reportless card stays absent, columns and grants are main's` and the run ends `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
  - In the suite: `packages/spine/tests/test_native_refusal_reaches_triage.py`, end to end. The production Anthropic factory talks to a loopback fake that sends the documented native refusal; `run_pipeline` runs on a real database; the reads are taken from a second connection while a sibling step is held on the wire, with every budget that could resolve that sibling set beyond the reads.
  - With the new arm removed from 0133 (sabotage S3): the witness fails, the card engaged in triage but not read as refused, `AssertionError: False is not True : card_triage_signals must read the refusal: {'base': 'triage_review', 'overlay': 'engaged', 'refused': False, 'rank': 3, …}`; db-apply fails on case (i), `AssertionError: 0133's refusal arm reads 'false' for {"step": "u2", …, "cause": "refusal", …}, expected 'true'`.
- **Collision:** if another unit's migration takes 0133 first, a maker re-keys this unit on its branch before it lands, moving every place the key is written: the file name `db/migrations/0133_native_refusal_reaches_triage.sql`; its header line 1; the INSERT version `VALUES ('0133', …)`; the `"0133"` key in `ALLOWED_WEAKENINGS` and the two mentions in its comment; in db/apply_harness.py, the probe's name, its docstring, its five messages and its one call; and the regenerated ARCHITECTURE_MAP.md row, which follows the file name. The key is moved, not copied: after a re-key no `"0133"` key may remain in `ALLOWED_WEAKENINGS`. The probe's fixture card ids that contain the digits 0133 are ids, not keys, and may stay.
- **No data moves:** 0133 replaces one view and its comment; no row is written, moved or deleted.
- **Revert:** this unit is unlanded; at landing, the landed squash commit whole (`git revert` of that one commit). Never the test_migrations hunk alone while 0133 stands, because that re-reddens L6 (the refusal above).
- **Doors:** as a rule, two fresh doors read the landing head, each kept apart from the making of it: one ordinary door, and one bypass door under ruling 64(b) that asks whether the new key admits anything beyond 0133's re-statement. Their verdicts travel with the landing.
- **Digest:** the next digest after the landing.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "39 (provisional; the landing note numbers it) · 2026-10-29" to this note, lands as entry 39.*

## 39 (provisional, engine-followup) · 2026-10-29 — the landing engine's generated texts are in its own words, their counts name what they count, every carried refusal is retold or quoted, and every message passes the person-data guard (rulings 241, 278, 279 and 286)

*Entered by the maker on this unit's own branch. The heading's number is provisional: the landing generates it (ruling 286).*

- **What moved:** `tools/landing/texts.py` and `tools/landing/carry.py` change the fixed words of the texts the engine generates. The records message's opening sentence and correction paragraph, the code message's reversal paragraph, the code basis statement, the gloss of ruling 287, the redaction sentence, the carried-file header, the verdict cell's fallback phrase and the README lines are re-worded, so that in the fixture's renders no run of 24 characters of the engine's own words is also in one of the tree's rulings files, a run that is wholly a citation, a path, a hex id, a session URL, a code identifier or table syntax, or a trailer prefix a checker parses, aside (`exchange/RULINGS_2026-10-11.md:29`, ruling 241). The records lane's basis statement keeps main's words: it states what ruling 279 decides, and the records paragraph and the Not carried list say what a landing carried.
- **The log entry's sentence:** it says the law list carries the rulings the message's own words cite, and that one named only inside a quotation or a pasted heading is not listed; when no carried report ends REFUSED, it says so; otherwise it names every carried report that ends REFUSED, of any kind, as quoted in its writer's own words where it holds a B heading and as retold by its heading and last line where it holds none, and each not-carried report that ends REFUSED as not quoted.
- **Carried refusals:** every carried report that ends REFUSED is retold or quoted where the texts say so. A door's stands in the message's doors list; one that is not a door's (an independent review's, an investigator's or a maker's) has its own line after that list, naming its writer's kind, by its opening heading and its last line with its B headings quoted; the banner retells each one. `texts.record_facts` measures each population once for the message, the banner and the log entry: the doors count's clause on a refusal with no B heading names carried door reports only, which the doors list and the banner retell.
- **The counts:** the doors count, the records lane's count, the banner's lane sentence, the not-carried sentence and the code lane's README count against the reports the hand saved and the manifest names as of the landing commit; the doors count says that a report written after the commit, such as the CI door's review of this pull request, is not counted, that its verdicts count the carried door reports, and, where a door report is held, that a held door report's ending is given only where it is REFUSED. The records lane's count names an independent review after the makers.
- **Decisions:** a decision's id must be an advisory id, a capital A or R and a number from 1 to 99 with no leading zero (`texts.ADVISORY_ID`), the shape of every decision id in `tools/landing/manifests/`. Any other id refuses before the decision's route reads its report, on the held routes, main's copy and the carried route alike, so an id cannot print a held report's words and a B id cannot render under the head that calls each row an advisory.
- **B headings:** `carry.report` also quotes a bold run that opens `**B<n> — <words>.`, as the CI door heads its ground, its words before their full stop across one line break at most and never across a blank line; each sentence of the texts and of the catalogue map that names the heading's shape names both forms.
- **The person-data guard:** `one_pass` runs `carry.guard` over the code message, and `records` over each records message, the attribution address set aside, before either is written, so a shape that joining a wrapped heading makes is read; a hit refuses with a kind, never a value.
- **The size line:** one records file over the hand's threshold is let through; within the CI door's cap it is not called ruling 290's remainder, and over the cap the remainder clause stays.
- **Labels and the README:** the message's label for what a unit does not do, the log entry's label for the checker moves, and the banner's labels for what the unit is, what it does not do, its checker moves, its merge note and what does not change say that the hand's words follow, the last adding the engine's measured sentence where one follows; the doors label says that a heading is cut at 240 characters and that a home path is written `<HOME>`; the code lane's README says that a `<HOME>` the engine did not write is the report's own text.
- **The gate:** `gate.interpreter` takes a basename that contains `python` or begins `pypy`, so an oracle run by `ipython3`, `bpython`, `micropython` or `cpython3` holds the gate.
- **Comments and docstrings:** the package's and `carry.py`'s docstrings and the reserve's comment say that `carry.size_line` lets one file over the threshold through, ruling 290's remainder only over the CI door's cap; the package docstring says what the catalogue map gives for each disposition; the comments in `checks.py`, `manifest.py` and `texts.py` that cited a rule main does not hold cite ruling 241 by its line.
- **Witnesses added:** `test_every_generated_text_copies_no_ruling_in_its_own_words`, `test_the_citation_class_passes_a_cited_ruling_and_no_sentence_around_one`, `test_a_ruling_named_only_in_a_quoted_heading_is_not_claimed_as_listed`, `test_with_no_carried_refusal_the_entry_says_so_plainly`, `test_the_counts_name_what_they_count_with_nothing_held`, `test_a_decision_id_that_is_not_an_advisory_id_refuses_on_every_route`, `test_a_B_heading_in_the_CI_doors_form_is_quoted_with_its_ground`, `test_the_hands_fields_are_labelled_as_the_hands_words_in_the_message_and_the_entry`, `test_a_held_safe_report_and_a_writers_home_token_are_said_plainly`, `test_every_carried_refusal_the_texts_name_is_retold_or_quoted_where_they_say_so`, `test_the_records_basis_states_what_ruling_279_decides_in_mains_words`, `test_the_code_message_passes_the_trees_person_data_guard_before_it_is_written`, `test_a_CI_form_B_heading_whose_words_wrap_before_its_full_stop_is_quoted_joined`, `test_every_ruling_a_code_landings_own_words_cite_has_its_law_list_row`, `test_each_banner_label_that_opens_the_hands_words_says_so`, and the tamper witnesses `test_a_merge_tree_that_prints_no_tree_refuses`, `test_a_re_keyed_migration_left_staged_refuses`, `test_a_stray_staged_path_refuses_at_the_staged_set_compare`, `test_the_merged_state_compares_each_refuse_a_tamper_just_before_them`, `test_the_migration_anchors_each_refuse_a_tamper_just_before_them`, `test_a_register_heading_the_tip_adds_twice_refuses`, `test_the_basis_reading_refuses_a_message_tampered_just_before_it`, `test_the_write_checks_each_refuse_a_tamper_of_the_clone_just_before_the_write`. `tools/landing/CATALOGUE_MAP.md` names the tamper witnesses in rows H2, H9, H10, H11, H18, H21, H24, H27, I10, I12, T14, T15, W2, W3, W5, W6 and W7, and its count line is recounted by a script over its rows.
- **Witnesses strengthened:** `test_every_network_read_the_engine_makes_is_named_in_its_manifest` also fails on a `run` call whose argv is not a list literal, or whose program is not a string literal, unless a named entry admits it with its reason; `test_another_gates_oracle_is_seen_by_its_python_executable` holds the four interpreter names above; `test_an_oversized_records_lane_splits_under_the_threshold_and_a_failed_split_refuses` asserts the size line on both sides of the CI door's cap; `test_dry_then_run_then_records_lands_the_fixture_staged_and_every_text_generated` asserts the records basis in main's words and that the guard reads the records message before it is written. The corpus witness renders, through the engine's own measure, carried refusals of every kind, a lane with no refusal and the carried-file header, and passes a ruling cited by its number and its .md path and line as a whole span; `test_the_citation_class_passes_a_cited_ruling_and_no_sentence_around_one` also passes a path, a hex id, a session URL and a code identifier as one token and screens a hyphen-joined run of words as words.
- **The checker moves:** only the engine's own test module moves, `packages/spine/tests/test_landing_engine.py`: the assertions on the re-worded sentences assert the new words, element for element; tests are added, and none is removed or skipped.
- **What it does not do:** it changes no landed manifest, no landed record and no checker outside the engine's own module. Texts generated on the earlier engine differ from what this one generates, so a package dried before this lands is dried again.
- **Revert:** a reviewed reversal PR that restores the engine's files under `tools/landing/`, the catalogue map and the test module together, keeping this entry and its landing note.
- **Left for the landing:** this entry's number alone, which the landing generates (ruling 286).

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "39 (provisional, engine-followup) · 2026-10-29" to this note, lands as entry 40.*

*Note, 2026-10-12, before entries 32a, 32b and 32c (provisional): written by maker 5072 in its own branch `claude/em1-recut-5072` under the founder's ruling 235 ("The maker writes them inside the landing branch"). The numbers are provisional: `main` (`a2eed0dfb`) ends at entry 31 and its DL1 note, J6's branch carries its own provisional entry 32, and the hand numbers all of them at landing. The unit is EM-1 (a texted emergency ends by a named human's own recorded attempt, then the confirmation; the founder's ruling 126, `exchange/RULINGS_2026-09-30.md:37`), built on 2026-10-01 over r17 `d3c31be4c` and re-cut here onto `main` by `git cherry-pick -x` of its seven own commits; each re-cut commit names its old sha in its last line. On this branch: A `34d02bc51` (old `b86fa69cc`), `a2e69f464` (old `d91918ece`), B `cd6212c58` (old `bb9a99dfe`), C `9f2c936d0` (old `cbc4e6f4d`), E `7948eeae4` (old `727674bb8`), D `8f286dad4` (old `78bda7d2d`), F `e0dd37b80` (old `df4ffa791`), then the re-binding `cb3d32905` and the evidence carry `5b50b66f7`. Eleven of EM-1's twelve files are byte-equal at the old tip `df4ffa791` and at `e0dd37b80` (`git diff --quiet` exit 0); `ARCHITECTURE_MAP.md` differs because `main`'s map differs, and `tools/archmap.py --check` is byte-equal at the head. Every door quoted below read the OLD bytes on the old base; their reports are carried in this branch at `evidence/doors/em1-texted-end-2026-10-01/`. **No door has read this re-cut.** Owed over the re-cut head, none run: an ordinary door; a ruling-64(b)/123 door; and the ruling-147 design door over `web/src/console/Holds.tsx`'s texted branch (W-1 to W-8), which no door has ever read (door 4801: "No design door has judged `Holds.tsx`'s texted branch.", `DOOR-4801.md:138`). The entries' truth is the doors'.*

## 32a (provisional) · 2026-10-12 — the human-act census answers EM-1's seating: `triage/release.py` seals two human acts, `_HUMAN_ACT_PAYLOADS` 24 → 25 (EM-1's commit C; rulings 64, 89 and 235; the founder's ruling 126)

- **What changed:** `packages/spine/tests/test_human_act_actor.py` (+24 −1), one commit, C `9f2c936d0` (old `cbc4e6f4d`, builder 4788). Blob `c12853b57c7d` on `main` → `a87c8105cf14` at this head, the same blob as at the old tip `df4ffa791`.
  - The count, before (`main`): `"triage/release.py": (1, ("redirect.handoff_confirmed",)),`
  - The count, after: `"triage/release.py": (2, ("redirect.handoff_confirmed",` / `"redirect.contact_attempted")),`, with the old line kept struck in a dated comment above it.
  - `_HUMAN_ACT_PAYLOADS` gains one key, `"redirect.contact_attempted": {"variant": "human_recorded", "by": "dean-rivera", "reason": "Fictional call-back to the texter; no answer."}`.
  - A dated `#:` note sits above `MIXED_ACTOR_LITERALS`; the set itself is unchanged.
- **Old → new, counted by syntax tree here** (maker 5072's `census_ast.py`, over git objects at `a2eed0dfb`, at B `cd6212c58`, at C `9f2c936d0` and at this head):
  - `HUMAN_ACTOR_SITES`: 18 → 18 keys; its `triage/release.py` value `(1, ('redirect.handoff_confirmed',))` → `(2, ('redirect.handoff_confirmed', 'redirect.contact_attempted'))`.
  - `_HUMAN_ACT_PAYLOADS`: 24 → 25 keys.
  - `MIXED_ACTOR_LITERALS`: unchanged, 5 members, `delivery.endpoint_suppressed`, `notice.expired`, `route.resolved`, `workorder.closed`, `workorder.linked`, on `main` and at this head.
  - Test methods (a `def` whose name begins `test`, anywhere in the module): 10 → 10. Assertion calls (an `ast.Call` whose function, a `Name` or an `Attribute`, is named `assert…` or `fail…`, found by `ast.walk` over the module): 44 → 44. Door 4802 counted "43 `assert*` calls at both ends" by its own definition, which its report does not spell out.
  - The product set this forces, `packages/spine/store/fold.py`'s `HUMAN_ACT_LITERALS`: 24 → 25 members, at B (`cd6212c58`, product), the one added `redirect.contact_attempted`.
- **Why:** B seats `redirect.contact_attempted` in `fold.HUMAN_ACT_LITERALS`, a strengthening (an actor-less or nameless attempt now quarantines), and gives `triage/release.py` its second human-act writer, `record_contact_attempt`. Tooth one drives every member of that set, so it needs the payload; tooth two pins each module's count of `"human"` mentions exactly, so it needs the 2.
- **Basis:** the founder's ruling 126, with rulings 144 and 147, as every EM-1 commit's own `Landing-Basis` trailer declares it; rulings 64 and 89 for an instrument change; ruling 235 for this entry's author.
- **The doors, on the old bytes** (the same blob, `a87c8105cf14`, at `df4ffa79`):
  - *Bypass:* door 4802 ("I did not make any part of this branch, and I spawned no agents."), on `df4ffa79` over `d91918ec`: "**The answer to ruling 64's question for C: NO.**" (`BYPASS-4802.md:77`); "No check is removed, skipped or loosened. No exclusion, `continue` or excusal is added." (`:53`); "**The MIXED set is unchanged.**" (`:37`); blocking findings "**None.**" (`:161-162`); last lines "SAFE" / "NO" — `evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md`.
  - *Ordinary:* door 4801, on the same tip: "The census (C). I ran it (10 OK) and read its diff; it is the bypass door's under ruling 64." (`DOOR-4801.md:228`); blocking findings "**None.**" (`:262-263`); SAFE — `evidence/doors/em1-texted-end-2026-10-01/DOOR-4801.md`.
  - *On this re-cut:* none. Owed: an ordinary door and a ruling-64(b) door over this head (the note above).
- **Both revert directions, as door 4802 drove them on the old base** (not re-driven here):
  - C reverted alone (the old census over the built product): "`Ran 10 tests in 17.762s` / `FAILED (failures=1, errors=1)`. Both teeth are red." (`BYPASS-4802.md:56`).
  - B reverted alone (this census over the product without the seating): "`Ran 10 tests in 19.929s` / `FAILED (failures=1)`. The count fires first." (`:57`).
  - Both together, the built product with this census: "`Ran 10 tests in 19.056s` / `OK`" (`:58`). At this head: see the module run in maker 5072's report.
- **Disclosed ceilings** (door 4802's A1, "None was introduced by C.", `BYPASS-4802.md:165-168`):
  - "The seating's only census tooth is the hand-listed tuple entry. With it removed and the literal unseated, the census stays `OK` (σ a3 + iv)."
  - "No end-to-end test can refuse an unseating, because every writer declares its actor. I established this by reading, not by a run."
  - "A second literal sealed from an existing "human" mention is invisible to tooth two, at the tip and at the base (σ e, e-base: `OK` both)." and that pinning each module's staged literals from source would need an instrument unit of its own.
  - Builder 4788's draft: "the sweep's own ceilings are unchanged. SQL producers are hand-listed, and the census reads string constants only." (`evidence/makers/em1-texted-end-2026-10-01/MAKER-4788.md:225`).
- **Revert:** with B, never alone, newest first: `git revert 9f2c936d0 cd6212c58` (with the rest of the unit above them first). Either one reverted alone reds the census (the two directions above). No reversal has been run.
- **Digest:** the next digest after the landing.

## 32b (provisional) · 2026-10-12 — the named replay re-binds journey 1 to EM-1's corrected words, on `main`'s bytes (EM-1's commit E and its re-binding; rulings 64, 89, 123 and 235)

- **What changed:** two commits.
  - E `7948eeae4` (old `727674bb8`, builder 4788): `packages/spine/tests/test_journey_1_member_reports.py` (+21 −10), words only — the module docstring's "J-1.distress, the missing half" bullet, its false clauses struck in the file's `~~…~~` idiom and dated 2026-10-01 beside their corrections. Blob `5c3353cafba5` on `main` → `b80b8cd57a1b` here, the same blob as at `df4ffa791`. `git diff a2eed0dfb HEAD -- <journey 1>` equals `git diff d3c31be4c df4ffa791 -- <journey 1>` apart from the `index` line (`diff` exit 0): on this base E's hunk is exactly the hunk its doors read.
  - The re-binding `cb3d32905` (maker 5072): `tools/stranger_sources.json` (+1 −1), journey 1's digest only.
- **Old → new:** `"packages/spine/tests/test_journey_1_member_reports.py": "65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d"` → `"packages/spine/tests/test_journey_1_member_reports.py": "c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105"`. `65c7ab56…` is the file's sha256 on `main`; `c3284e34…` is its sha256 at this head (`shasum -a 256`), equal to the value builder 4788 claimed and doors 4801 and 4802 measured at `727674bb` and at `df4ffa79`.
- **Checked, field by field, old contract against new** (maker 5072): top-level keys equal; `reviewed_base` (`ac26388c…`) equal; the six `required_ids` equal; the fourteen names under `files`, in order, equal; the only differing digest is journey 1's. Over `a2eed0dfb..HEAD` the only files changed among the contract and its fourteen bound files are the contract and journey 1 (`git diff --stat`). `main`'s contract and all fourteen bound files are byte-equal to the old base `d3c31be4c`'s (`git diff --quiet d3c31be4c a2eed0dfb -- <contract> <14 files>` exit 0), so this re-binding starts from the very contract door 4802 tested its planted re-binding against.
- **Why:** E corrects a sentence of a bound file that EM-1 makes false (the "SMS: dead end" clause: an attempt that a named person logs now moves a texted card past `engaged`), and `tools/stranger.py::check_source` refuses any replay over a bound file whose bytes differ from the contract.
- **The refusal and the hold, verbatim** (`tools/stranger.py::check_source`, this worktree's module, maker 5072):
  - before the edit, at `e0dd37b80`, 2026-10-12 01:28:30 IST: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`
  - after it, 01:28:48 IST: `PASS: 14 files, required_ids 6 reviewed_base ac26388c`
- **Ruling 123 — its five conditions, each with its evidence:**
  1. **The changed file signed by an ordinary door: met on the old base for these exact bytes; owed on this one.** Door 4801: "**I sign the bytes of `packages/spine/tests/test_journey_1_member_reports.py` at `727674bb` by sha256: `c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105`.**" (`DOOR-4801.md:152`), and "My signature covers `c3284e34…` only." (`:161`). This head's file has that sha256, and its diff from `main` is E's hunk exactly (above). Door 4802's A2 names the cure: "an ordinary door signs the re-cut file's sha256 at the landing head (or shows `git diff <landing base> <landing head> -- journey1` equals E's hunk)" (`BYPASS-4802.md:171`). Maker 5072 has shown the second; a maker's showing is not a door's. Owed: an ordinary door over this head.
  2. **A second door, charged only with "does this bind unreviewed bytes or weaken the instrument?", answering NO in writing: met on the old base, on a planted root; owed on this commit.** Door 4802: "**Ruling 123's question, in one line:** NO. E binds nothing (the contract is untouched). A one-digest re-binding to `c3284e34…` on this base binds exactly the bytes compared above, and the instrument stays as strict. **This answer covers those bytes only.**" (`BYPASS-4802.md:137`), and of its planted root: "A contract with only journey 1's digest moved to `c3284e34…`, over the tip's files: `PASS: 14 files, required_ids 6`." (`:133`). Its Could-not-verify: "The hand's re-binding commit does not exist." (`:179`). `cb3d32905` is that commit. Owed: a ruling-123 door answering on `cb3d32905` at this head.
  3. **One digest per changed bound file:** one, journey 1's (the field-by-field check above).
  4. **The refusal recorded first:** the REFUSED line above, at 01:28:30, before the edit; the PASS at 01:28:48, after it; both in `cb3d32905`'s own body. On the old base the same refusal is in E's body and in doors 4801 (`DOOR-4801.md:156`) and 4802 (`BYPASS-4802.md:132`). A door re-running the refusal at this head is owed with condition 2.
  5. **A register entry, a revert path and the digest:** this entry; the revert and the digest below.
- **Disclosed:**
  - **The digest is valid on this base only.** Door 4802 measured E's hunk laid over EM-2's build tip at sha256 `d36c4f9a02e9f5ad…`, "not `c3284e34…`" (`BYPASS-4802.md:137`). A unit that changes journey 1 before or after this one (EM-2's, QG-1r's, the appeals unit's) moves the file again and owes its own re-binding under ruling 123.
  - **E's last sentence, "Re-bound under ruling 123.", is true only with `cb3d32905` beside it** (door 4802's A3, `:172-175`; door 4801's A5, `DOOR-4801.md:281-283`). E must never land without it.
  - **Door 4704's standing ceilings, as entry 23 carries them:** `reviewed_base` is read by no code by key, yet the whole contract is carried into every replay's provenance and `source_id`, so after this re-binding it names the base of the contract's original review while journey 1 was judged later; and review alone protects the contract — its file appears in no seal, no pin and no gate — so ruling 123's two doors are the whole defence.
  - **Not run here:** `packages.spine.tests.test_stranger`, the module that replays over the contract; maker 5072's brief did not list it. On the old base, without the re-binding, it read `Ran 34 tests` / `FAILED (errors=44)`, all 44 this refusal (door 4802, `:135`).
- **Revert:** `cb3d32905` reverts WITH or AFTER E, never before it: `git revert cb3d32905 7948eeae4` (newest first, after every later commit of the unit is reverted). `cb3d32905` reverted alone leaves `check_source` refusing journey 1 at the head; E reverted alone leaves the contract binding bytes that are no longer there. No reversal has been run.
- **Digest:** the next digest after the landing.

## 32c (provisional) · 2026-10-12 — the SMS distress witness's leg 12 trades its no-send assertion for a positive control on the same campus (EM-1's commit A; door 4695's A4; rulings 64, 89 and 235; TESTING_DOCTRINE §6; on the precedent of entries 24, 29 and 32)

- **What changed:** `packages/spine/tests/test_overlay_release.py`, inside `SmsDistressCardIsSeenByTheHumanOnCall.test_A_PERSON_WHO_TEXTS_A_DANGER_WORD_is_PAGED_and_OWNED_and_the_RECORD_says_she_CANNOT_yet_be_CLOSED`, leg 12 ("a second campus: authority ratified, the fake in the seam — no send"). Commit A `34d02bc51` (old `b86fa69cc`, witness maker 4765), which also adds W-E1, W-I1 and W-E28 and changes words; the assertion change is leg 12 only.
- **Struck, verbatim** (`main`'s `test_overlay_release.py:459`; one assertion):
  1. `self.assertEqual(gh.cutc_store(path, other), ([], {}))`

  It is kept in place as a comment at this head's `:476`: `# ~~self.assertEqual(gh.cutc_store(path, other), ([], {}))~~ (A4)`.
- **Added in its place, verbatim** (this head's `:474-475`, `:478-479`, `:480`; three assertions):
  1. `self.assertEqual([(a["status"], a["outcome"]) for a in control],` / `[("observed", "accepted")], "the positive control did not send")`
  2. `self.assertEqual([r["request"]["attempt_id"] for r in receipts],` / `[a["attempt_id"] for a in control])`
  3. `self.assertEqual(calls, {"accepted": 1})`

  With them, three fixture lines: `_, web_there = gh.cutc_card(self)` (before the text, a web card rendered on that same campus), `control = gh.cutc_attempts(self, web_there)` and `receipts, calls = gh.cutc_store(path, other)`. Kept unchanged beside them: `self.assertEqual(gh.cutc_attempts(self, other_sms), [])`, the text's own no-attempt assertion.
- **Counted by syntax tree** (maker 5072's `overlay_ast.py`, `main` against this head; a test method is a `def` directly in a module-level class or the module whose name begins `test`, a helper any other such `def`; assertion calls as in 32a, inside test methods only): 11 → 14 test methods, 10 → 13 helpers, 69 → 137 assertion calls. Of `main`'s methods, exactly two differ: this one (1 assertion removed, 3 added) and `test_ONLY_an_engaged_card_whose_EVERY_report_is_SMS_is_TAKEN` (W2: its docstring only, 0 assertions removed or added). No `main` method is removed. Every other removed line in the file is a comment or docstring line (`git diff a2eed0dfb HEAD`: 8 removed lines, 7 of them words).
- **Why:** door 4695's A4, "**A4. W1 leg 12's no-send has no positive control on its own campus.**" (`main:evidence/doors/sms-distress-2026-09-30/DOOR-4695.md:290`) — the old assertion "runs on a campus with no eligible card, so by itself it cannot tell "SMS never sends" from "nothing sends"" (`:291`); "If the hand wants the witness to carry that proof, one rendered web card on leg 12's campus would do it." (`:293`). EM-1's plan proposed it (`evidence/makers/em1-texted-end-2026-10-01/PLAN-INV-4728.md:579`, `PLAN-INV-4728-v2.md:355`); maker 4765: "The struck `([], {})` also asserted that there were no calls, and this keeps that strength." (`MAKER-4765.md:189`).
- **Strength, as the doors read it:** the old assertion said the store holds no receipt and no call; the new ones say it holds exactly the control's one receipt and exactly one accepted call. A send for the text would add a second receipt and make the calls `{"accepted": 2}`.
- **The doors** (on the old bytes; the file's blob `64c133b2a529` at `df4ffa79` and at this head):
  - *Ordinary:* **no ordinary door's report addresses it.** Door 4801's report names neither leg 12 nor `cutc_store` (`grep -n -i -E 'leg 12|cutc'` over `DOOR-4801.md`: no hit; its one "positive control" is its own probe, `:276`).
  - *Bypass:* door 4802, outside its charge: "**A4. Outside my charge, read in passing.** The witness commit's replacement of `test_overlay_release`'s `assertEqual(gh.cutc_store(path, other), ([], {}))` is not a weakening. The new assertions are exact: receipts equal the web control's attempt ids, and `calls == {"accepted": 1}`. Any send for the texted card still reds. The ordinary door owns it." (`BYPASS-4802.md:176`).
  - *From J6's vantage, not EM-1's:* door 5041 (ruling-64(b) door on J6 round 2, `df4ffa791`-based): "**My judgment on that replacement: not loosened.**" and "A send of the SMS card would make two receipts, or `{'accepted': 2}`, and red. `gh.cutc_attempts(self, other_sms) == []` is kept." — in the orchestrating hand's checkout at `exchange/session-2026-10-11-claude/journeys/DOOR-J6-b-r2-5041.md:46-48`, untracked there, not carried here.
  - *Owed over this head:* an ordinary door, which owns this replacement, and the ruling-64(b) door.
- **Revert:** with the unit, newest first. The leg-12 change is one hunk of commit A, so `git revert 34d02bc51` restores the struck assertion and removes the web control together, and also removes W-E1, W-I1 and W-E28, leaving EM-1's product without its witnesses: never alone. The other direction — `main`'s assertion restored while the web control stays — is not measured by any hand on record. No reversal has been run.
- **Digest:** the next digest after the landing.

*Round 2 note to entries 32a, 32b and 32c (provisional), 2026-10-12 — written by maker 5072 in its branch `claude/em1-recut-5072` under ruling 235, after three doors each signed SAFE on `50385f18f` with advisories the hand adopted. Nothing above is edited. The entries' truth is the doors'. The three reports are saved verbatim in the orchestrating hand's checkout under `exchange/session-2026-10-11-claude/journeys/`, untracked there and not carried here:*
- *`DOOR-EM1-b-5077.md`, the ruling-64(b)/123 door: blocking findings "**None.**" (`:159`), last lines "NO" / "SAFE" (`:188-189`);*
- *`DOOR-EM1-design-5078.md`, the ruling-147 design door over `Holds.tsx`'s texted branch: "**No EM-1 sentence is unmarked.**" (`:40`), blocking findings "**None.**" (`:142`), "SAFE" (`:194`);*
- *`DOOR-EM1-a-5079.md`, the ordinary door: blocking findings "**None.**" (`:188`), "SAFE" (`:224`).*

- **32b, ruling 123 on this base.**
  - *Condition 2* is answered by door 5077: "**I am that second door on this re-cut.** I was charged with "does this bind unreviewed bytes or weaken the instrument?", and I answer NO below." (`DOOR-EM1-b-5077.md:96`).
  - *Condition 4* is re-run at this head by door 5077: "On a planted root of the tip's 14 bound files with **main's** contract: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`, rc=1." (`:82`).
  - *Condition 1* is not signed in those words by any door on this base. Door 5077 says it "is the ordinary door's to give" (`:95`). Ordinary door 5079 records "Its A5 is cured on this tip. The contract holds `c3284e34…`, the export's `shasum -a 256` of journey 1 prints the same, and `test_stranger` is 34 OK." (`DOOR-EM1-a-5079.md:148`) and runs journey 1 green, but it does not write that it signs the file's bytes. This is named for the hand. Round 2 does not change journey 1 or the contract.
- **32c, appended: the reverse direction is now measured, by door 5079, on `50385f18f`** (`DOOR-EM1-a-5079.md:128-129`). This supersedes 32c's "is not measured by any hand on record" from this note on; that line is not edited.
  - "**Main's assertion restored beside the web control** (inserted after the struck comment at `:476`, with the replacements left in place): **FAIL**. `test_overlay_release.py", line 477` / `AssertionError: Tuples differ: ([{'accepted_at_fake': …}], {…: 1}) != ([], {})`, `Ran 1 test in 22.153s` `FAILED (failures=1)`."
  - "**Main's own shape on the re-cut's product** (`_, web_there = gh.cutc_card(self)` removed, and the three replacements swapped back for main's one assertion): **PASS**, `Ran 1 test in 20.153s` / `OK`."
  - Its reading: "**The replacement is the precise form, not a weakening.**" (`:131`). That is the ordinary door's judgment 32c said was owed.
- **32c's ceiling, in door 5077's words, and its cure.** "A defect that sends a texted card only when no other eligible card shares its beat would pass the new leg 12." (`DOOR-EM1-b-5077.md:167`).
  - Round 2 (`4c9edc7c9`) runs the text ALONE first — one beat on the ratified campus with the fake in the seam — and asserts the fake's store empty before the web control is added.
  - Measured by maker 5072 with scratch edits of `triage/handoff.py`'s pass 1b, each restored:
    - a texted card that always sends reds the new leg at `line 474`: `Tuples differ: ([], {'accepted': 1}) != ([], {})`;
    - a texted card that sends only when no card on the campus is at `contact_attempted` (the ceiling's defect) reds the new leg at the same line, while the pre-round-2 leg stays GREEN under it (`Ran 1 test in 22.182s` / `OK`).
  - The lone beat closes the ceiling.
- **Every assertion round 2 changed or added in a checker file, verbatim.** "Before" is `50385f18f`. No assertion was changed or removed: every item below is an addition.
  - `web/src/console/Holds.test.tsx`, H-1 (`e125285c3`), added:
    1. `expect([...container.querySelectorAll('.escmeta')].map((el) => el.textContent)).toContain('This person reported by text. This panel shows no number for them, and nothing on this console can call or text them. If you try to reach them by your campus\'s own means, record here what you tried and what happened. Then the handoff can be confirmed.')`
    2. `expect([...container.querySelectorAll('.wmeta')].map((el) => el.textContent)).toContain('your record of what was tried — never a claim that anyone was reached. The emergency hold stays until a named human confirms the handoff')`

    Each string is quoted here joined; the file writes it as a `+` concatenation of literals.
  - `web/src/console/Holds.test.tsx`, H-2 (`cd233dfbb`), added:
    1. `expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)`
    2. `expect(container.textContent).toContain('A named human recorded an attempt to reach this person.')`

    The one changed line, `const { container } =` → `const { container, queryAllByText } =`, is not an assertion.
  - `packages/spine/tests/test_overlay_release.py`, W1 leg 12 (`4c9edc7c9`), added before the web control:
    1. `self.assertEqual((gh.cutc_episode(self, other_sms) or {}).get("phase"), "manual_required", "FIXTURE: the lone beat did not take the text")`
    2. `self.assertEqual(gh.cutc_store(path, other), ([], {}), "the text sent when it was alone on the campus")`

    `_, web_there = gh.cutc_card(self)` moves after them, and a second `gh.cutc_beat(self, fake, "fictional-sms-w1")` follows it. The text's episode, `cutc_attempts(self, other_sms) == []` and the control's three assertions are unchanged.
  - W-I1 (`00164e167`), added after I4 while the hold is live: `refuses("I4b-live", "".join(("+1", "212", "555", "4242")))` — `refuses`' own three assertions (422; the number not in the response text; (a)'s staged count unchanged). The after-I7 I4b is kept.
  - Two new methods, added coverage: W-L1, the card lock (`12aa1bebd`), and W-B1, the act's own belts (`a435fa7a9`).
  - **Counted** by 32c's definition, at `50385f18f` against this head: test methods 14 → 16, helpers 13 → 13, assertion calls in test methods 137 → 151. `refuses` is a nested helper, so I4b-live adds no direct call. Of the round-1 methods two differ: W1 (0 removed, 2 added) and W-I1 (0 removed, 0 direct added). None is removed.
  - In `Holds.test.tsx`, counting lines matching `^\s*it\(` and occurrences of `expect(`: `it` 27 → 27, `expect(` 80 → 84.
- **Words changed in product files, not checkers:**
  - W-1's third sentence and W-7 in `web/src/console/Holds.tsx` (`e125285c3`; door 5078's A1, A3);
  - the attempt route's ceiling sentence on names in `packages/spine/api/console_api.py` (`2abc977d1`; door 5078's A6);
  - `Holds.tsx`'s header comment (`4af6affa8`; door 4801's A4, door 5078's A7).
- **The partition, re-derived at this head** with `evals/statespec_shards.py`'s own `discover`, `partition(mods, 6)` and `check_complete`:
  - 154 modules, widths `[26, 26, 26, 26, 25, 25]`, `check_complete` `[]`;
  - `test_journey_1_member_reports` in shard 1, `test_human_act_actor` and `test_console` in 4, `test_overlay_release` in 5.
  - The same over `main`'s `packages/spine/tests` exported from `a2eed0dfb`: 154, the same widths, `[]`, and the six shard lists equal (`diff` exit 0).
  - EM-1 adds no test module (`git diff --diff-filter=A --name-only a2eed0dfb..HEAD -- packages/spine/tests`: 0 lines).
- **Advisories not taken in round 2, and whose they are:**
  - door 5077's A1 and A3 and door 5079's A1: the landing message's, which the hand writes;
  - door 5078's A4: the DRAFT mark's face, TERM-1's door's question;
  - door 5078's A7: screenshots for the weekly lock, the hand's;
  - door 5078's A8: one report per card, a note;
  - door 4801's A3, A6 and A7, which door 5079's A5 found standing: the attempt before any beat is still unwitnessed; `sms_only`'s twin is still unpinned and its ponytail names no upgrade path; W-9 still names no case.
- **Revert, round 2 only, newest first:** `git revert` of this note's commit, `a435fa7a9`, `12aa1bebd`, `00164e167`, `4c9edc7c9`, `4af6affa8`, `2abc977d1`, `cd233dfbb`, `e125285c3`. Each is independent of the others except that `e125285c3`'s strings and H-1's two assertions revert together. No reversal has been run.

*Round 3 note to entries 32a, 32b and 32c (provisional), 2026-10-13 — written by maker 5072 in its branch `claude/em1-recut-5072` under ruling 235, on `a947eb415`, after the three doors' round-2 reports, each SAFE: `DOOR-EM1-a-r2-5079.md` ("SAFE", `:151`), `DOOR-EM1-b-r2-5077.md` ("RULING 123 … **NO.**", `:124-125`; "SAFE", `:154`) and `DOOR-EM1-design-r2-5078.md` ("SAFE", `:168`). All three sit in the orchestrating hand's checkout under `exchange/session-2026-10-11-claude/journeys/`. Nothing above is edited. The entries' truth is the doors'.*

- **The basis: the founder's ruling 267** (`exchange/RULINGS_2026-10-13.md:27`, in the hand's checkout and not yet on `main`). Ruling 147 gives him a lock each week, and this is one. Its operative clause is the basis of this landing; that clause, like the rest of the option he selected, is cited by reference to that line under ruling 241 and not quoted. That file counts the eleven as W-1 to W-8 of EM-1 (as rendered, in the renders-5096 folder) plus three lines of TERM-1. *(Re-worded in place in round 5, 2026-10-13, under ruling 241: see the round-5 note.)*
- **Every mark removed, before → after** (`21754d229`, `web/src/console/Holds.tsx`):
  - the rendered mark `{smsOnly && (<p className="exportnote">DRAFT, not locked</p>)}` → removed, kept struck in a dated comment where it stood, with its old ponytail ("it goes when he locks or strikes the row") struck beside it. At this tip the texted row adds only W-1 to W-8, so no state of it still carries an unlocked sentence, and the mark is not kept conditionally;
  - the three comments `DRAFT — not seated (SR-5; ruling 126)` for W-2/W-1, W-3 to W-7 and W-8 → struck, and now read "seated by his ruling 267 (2026-10-13), the mark off at this landing";
  - the header's "Each is marked 'DRAFT — not seated'" and "shows the mark 'DRAFT, not locked' once" → kept, with a dated correction line striking them.
- **The rest of the grep.** Over `packages`, `web`, `verifier`, `tools` and `evals` at `a947eb415`, no other `DRAFT`, "not seated" or "not locked" names W-1 to W-8:
  - the `DRAFT_MARK` constants of `ride_back.py` and `test_verification.py` belong to the ride-back page;
  - `Ledger.tsx`'s mark belongs to the cutoff form;
  - `holds.py`'s "a notice is a DRAFT" is the notice state.
  - Each is untouched.
  - In this register, 32c's round-2 note quotes the old H-2 assertion. That stays, as the record of round 2.
- **Every assertion this round changed, verbatim** (`web/src/console/Holds.test.tsx`). There were 2 presence pins on the texted row and there are 0 now; each old line is kept struck in place:
  - H-1, before: `expect(container.textContent!.split('DRAFT, not locked').length - 1).toBe(1)`. After: the same expression `.toBe(0)`.
  - H-2, before: `expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)`. After: `expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)` and, added, `expect(container.textContent).not.toContain('DRAFT, not locked')`.
  - No Python witness pins this row's mark: the DRAFT_MARK constant that test_verification.py defines belongs to the page for ride-backs.
- **The red, first**, with the test change alone over the marked row:
  - `× … H-1 at ENGAGED …` / `AssertionError: expected 1 to be +0 // Object.is equality` at `Holds.test.tsx:556:8`;
  - `× … H-2 at CONTACT_ATTEMPTED …` / `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1` at `:597:49`;
  - `Tests  2 failed | 31 passed (33)`.
  - Green after the change: `Tests  33 passed (33)`. `tsc --noEmit -p web`: exit 0, no output.
- **Ruling 147's frames: the same words, minus the mark.**
  - Maker 5096's own capture script (`em1.capture.tsx`, in the hand's scratchpad) was appended to a temporary copy of this branch's `Holds.test.tsx`, removed afterwards, and rendered the three EM-1 states.
  - Each `section.holds` outerHTML equals 5096's capture at `a947eb415` with `<p class="exportnote">DRAFT, not locked</p>` deleted, byte for byte: engaged-with-seat, engaged-no-seat and contact-attempted-with-seat, all `True`; the props are equal.
  - So nothing else a person reads changes. Each sentence is listed with its first line in `Holds.tsx` and `wc -w` of the rendered string:
    - W-1 `:410`, 47;
    - W-2 `:407`, 25;
    - W-3 `:452`, 18;
    - W-4 `:454`, 5;
    - W-5 `:455`, 9 as rendered with the fixture's seat;
    - W-6 `:456`, 7;
    - W-7 `:460`, 25;
    - W-8 `:469`, 14 as rendered.
- **Ruling 123:** journey 1 and `tools/stranger_sources.json` are untouched this round. Condition 1 of 32b is now met on this base: "**I sign journey 1's bytes at `c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105` on this base**" (`DOOR-EM1-a-r2-5079.md:103`).
- **Named for the hand, not changed.** `test_console_panel_sentences.py`'s `UNRULED_SURFACES["Holds.tsx"]` reason reads "No sentence sitting has happened since it existed". His weekly lock has since seated eight of the file's sentences. The rest are unruled, so the file stays in that dict; the reason's words are the hand's to date.
- **Doors owed over this round, none run:** ordinary door 5079 (round 3), the ruling-64(b)/123 door 5077 (round 3) and the ruling-147 design door 5078 (round 3).
- **Revert, round 3 only, newest first:** `git revert` of this note's commit, then `21754d229`. Reverting `21754d229` puts the mark and both presence pins back together. No reversal has been run.

*Round 4 note to entries 32a, 32b and 32c (provisional), 2026-10-13 — written by maker 5072 in its branch `claude/em1-recut-5072` under ruling 235, on `4464fef93`. Nothing above is edited. The entries' truth is the doors'.*

- **What changed** (`3cfcd001e`, `packages/spine/tests/test_console_panel_sentences.py`, +11 −1). `UNRULED_SURFACES["Holds.tsx"]`, the reason string of the one exemption that names this surface, gains one dated sentence. No word is removed: the old last literal `"existed",` only loses its comma so that the concatenation continues.
  - **Before:** "THE LAST MILE arc 1, ruled in council 2026-08-29 and landed 2026-08-30 — today. No sentence sitting has happened since it existed"
  - **After:** the same words, then ". (2026-10-13: the founder's ruling 267, exchange/RULINGS_2026-10-13.md:27, seated eight of this surface's sentences, W-1 to W-8 — the texted branch of `OverlayRow`: its two `escmeta` sentences, the attempt act's `well`, `label`, `small`, `lead` and `meta`, and its `Unsigned` act. That is a ruling, not a §11 sitting with a register row; whether such a lock moves this surface into `TABLE` is PANEL-SITTING-1, a question for him. Until his word the surface stays here, and the eight seated sentences are named and unchecked by the teeth: an exemption is not a cite.)"
- **Why:** the round-3 note named the old sentence as stale. The dict's preface says an exemption that "reaches a sentence sitting" leaves the dict for `TABLE`. Whether his ruling 267 is a sitting in that sense is the founder's question, docketed by the hand as **PANEL-SITTING-1**. This round is words only and changes nothing structural:
  - the dict keeps its six keys and its shape;
  - no `TABLE` row and no `SITTINGS` entry is added;
  - only the dict's keys are read by code (`ruled_surfaces`, and the accounting at `:1288` and `:1300`).
- **Runs at `3cfcd001e`:** `python3 -P -m py_compile` exit 0, its `.pyc` removed afterwards. `packages.spine.tests.test_console_panel_sentences`: `Ran 16 tests in 0.099s` / `OK`. Nothing heavier ran this round.
- **Doors owed, none run:** ordinary door 5079, the ruling-64(b)/123 door 5077 and the ruling-147 design door 5078, each round 3, over `a947eb415..` this note's commit as one delta.
- **Revert, rounds 3 and 4, newest first:** `git revert` of this note's commit, `3cfcd001e`, `4464fef93`, `21754d229`. No reversal has been run.

*Round 5 note to entries 32a, 32b and 32c (provisional), 2026-10-13 — written by maker 5072 in its branch `claude/em1-recut-5072` under ruling 235, on `fcbbc7b9f`, after the three doors' round-3 reports over `a947eb415..fcbbc7b9f`, each SAFE: `DOOR-EM1-a-r3-5079.md` (`:151`), `DOOR-EM1-b-r3-5077.md` (`:120`; its ruling-123 answer "**NO.**" at `:94`) and `DOOR-EM1-c-r3-5078.md` (`:166`). All three sit in the orchestrating hand's checkout under `exchange/session-2026-10-11-claude/journeys/`. Their advisories are this round's charge. One line above is re-worded in place, item 1, and is disclosed here; nothing else above is edited. The entries' truth is the doors'.*

1. **Ruling 241: the round-3 note's quote of ruling 267** (door 5079's A2, door 5077's A3; `3ebaf99fc`).
   - **Before:** line 867, the round-3 note's basis line, carried the selected option whole — its label with the hand's "(Recommended)" tag, and all three clauses of its text, the third about sentences for a later week.
   - **After:** the line kept, in quote marks, only the clause on which this landing rests; this line does not repeat it (ruling 241). It cites the rest by reference to `exchange/RULINGS_2026-10-13.md:27`, carries no tag, takes the hand's annotation about the renders-5096 folder out of quote marks, and points here.
   - **The disclosure:** this is an in-place edit of a register line (−1 +1), not an append. The earlier form stays in the branch's history at `4464fef93`, and that commit is on the remote branch: the local ref `origin/claude/em1-recut-5072` read `fcbbc7b9f` at the start of this round, and the hand's state notes record that push. So the earlier form is not only local, as the round-5 brief supposed.
   - The commit messages of `21754d229` and `4464fef93` also quote the option's label with the tag, and `21754d229` quotes the operative clause. History is not rewritten.
   - `3ebaf99fc`'s own message names ruling 235 among what directs the edit. Only ruling 241 and the hand's round-5 word do.
   - **The rest of the grep:** every quoted span of 12 or more characters in this register from the first EM-1 note on, in `Holds.tsx` and in the exemption's reason string was matched against every rulings file in the branch and in the hand's checkout. Three spans of his words remain, each the operative clause of the ruling it cites:
     - ruling 235's selected label, "The maker writes them inside the landing branch", which is the authority for these entries;
     - ruling 123's second-door charge, "does this bind unreviewed bytes or weaken the instrument?", in 32b, which is the condition the re-binding rests on, as entries 27 and 28 quote it;
     - the mark's own words, "DRAFT, not locked" and "DRAFT — not seated", in `Holds.tsx`'s comments.
   - Two other matches are not his: "nothing sends" is door 4695's, and "the same day" is the file's own.
2. **PANEL-SITTING-1 by reference** (door 5079's A1; `fb897e66d`, `packages/spine/tests/test_console_panel_sentences.py` +4 −1).
   - **Before:** "…is PANEL-SITTING-1, a question for him. Until his word the surface…".
   - **After:** "…is PANEL-SITTING-1, a question for him (the docket is recorded in the hand's state notes, exchange/session-2026-10-11-claude/STATE-2026-10-11.md, which land with the session's records). Until his word the surface…".
   - No word is removed and the dict keeps its six keys. The id stands at that file's line 1591 in the hand's checkout.
3. **Two superseded comments struck in place** (door 5079's A3; `781d63be7`):
   - `Holds.test.tsx`, in H-2: "2026-10-12 (door 5078's A5): at `contact_attempted` … once — a mark gated to `engaged` alone would leave W-2 and both acts unmarked." → wrapped in `~~…~~`, plus "(struck 2026-10-13, door 5079's A3: superseded by the lines below.)";
   - `Holds.tsx`, above the removed mark: "RULING 147 — a changed operator screen carries his phrase "DRAFT, not locked" once, as text an assistive technology reads." → wrapped in `~~…~~`, plus "(struck 2026-10-13, door 5079's A3: this row no longer carries the mark; the dated lines below say why.)".
   - Comments only; no line carrying ⚑ or ⌁ moved.
4. **The eight seated sentences pinned whole as rendered** (doors 5077's and 5078's A1; `58f6ba137`, `web/src/console/Holds.test.tsx` +55 −0).
   - A block-level `SEATED` table holds W-1 to W-8 exactly as door 5078's round-3 captures render them (`scratchpad/5078/r3/sentences/W-1.txt` … `W-8.txt`): equal byte for byte, `True` ×8.
   - Three new cases each hold one exact assertion per sentence. H-1 and H-2 are unchanged. Every assertion is an addition, verbatim:
     - **S-1**, engaged with a seat:
       - `expect(container.querySelector('.esc .escmeta')!.textContent).toBe(SEATED.W1)`
       - ``expect(container.querySelector(`label[for="hold-attempt-${CARD}"]`)!.textContent).toBe(SEATED.W3)``
       - `expect(btn.childNodes[0].textContent).toBe(SEATED.W4)`
       - `expect(btn.querySelector('small')!.textContent).toBe(SEATED.W5)`
       - `expect(weight.querySelector('b')!.textContent).toBe(SEATED.W6)`
       - `expect(weight.querySelector('.wmeta')!.textContent).toBe(SEATED.W7)`
     - **S-2**, contact_attempted: `expect(container.querySelector('.esc .escmeta')!.textContent).toBe(SEATED.W2)`
     - **S-3**, engaged with no seat: `expect([...container.querySelectorAll('p.unsigned')].map((el) => el.textContent)).toEqual([SEATED.W8])`
   - **The red, first:** one word of W-6 drifted in `Holds.tsx` (`lead="Your attempt is sealed in your name."` → `"…is kept in…"`, uncommitted, restored): `× … S-1 at ENGAGED with a seat: W-1 and W-3 to W-7, each whole as rendered` / `AssertionError: expected 'Your attempt is kept in your name.' to be 'Your attempt is sealed in your name.' // Object.is equality` / `❯ src/console/Holds.test.tsx:640:52` (that line is `:641` after `781d63be7` added one line above it) / `Tests  1 failed | 35 passed (36)`. H-1, H-2, S-2 and S-3 stayed ✓ under it.
   - **The green:** `Tests  36 passed (36)`.
5. **Ruling 123:** none of the round's files is bound. Journey 1 and `tools/stranger_sources.json` are untouched, and the re-binding is byte-identical to `cb3d32905`'s. The runs are in maker 5072's round-5 report.
- **Doors owed, none run:** ordinary door 5079, the ruling-64(b)/123 door 5077 and the ruling-147 design door 5078, each round 4, over `fcbbc7b9f..` this note's commit.
- **Revert, rounds 3 to 5, newest first:** `git revert` of this note's commit, `3ebaf99fc`, `fb897e66d`, `781d63be7`, `58f6ba137`, `fcbbc7b9f`, `3cfcd001e`, `4464fef93`, `21754d229`. Reverting `3ebaf99fc` restores the earlier wording of line 867. No reversal has been run.

*Note, 2026-10-25, after entries 32a, 32b and 32c (provisional): the re-cut onto `main` `7d9185ace` by maker 6340, branch `claude/em1-recut-6340`, commit `feeac099a62959167d4271366108b8df5b38619a`. It carries the net change of `claude/em1-recut-5072` at `dc0adf8ee` over `a2eed0dfb` as one squashed commit, so the commit names in 32a–32c (`9f2c936d0`, `7948eeae4`, `cb3d32905`, `34d02bc51`, `3ebaf99fc` and the rest) are commits of that branch, not of this one; on this branch the revert of the whole unit is `git revert` of this note's commit, then of `feeac099a`. Entry 32b says its digest "is valid on this base only": on this base journey 1 is `main`'s file with EM-1's J-1.distress bullet, and `tools/stranger_sources.json` binds it at `242f9825a3b384fc6f00c293b9fd6394153fab41b4d550e2638077dd2b512947`, not at `c3284e34…`. No door has signed these bytes: 32b's conditions 1 and 2 (ruling 123) are owed on this commit. `packages/spine/api/console_api.py` measures THIRTY-ONE `^@router.post(` lines here, `main`'s appeal-answer and EM-1's contact-attempted. This note moves no checker, gate, workflow or instrument; the re-binding it records is in `feeac099a`.*

*Note, 2026-10-25, after the re-cut note above: written by maker 6400 in its branch `claude/em1-recut-6400` under ruling 235 (`exchange/RULINGS_2026-10-11.md:5-7`), on `e965c3fc1`. It edits no line above. Each bullet corrects or completes a line above as far as it is true of base `7d9185ace`. The door reports it names sit in the orchestrating hand's checkout under `exchange/session-2026-10-11-claude/journeys/`.*
- **The re-cut note's clause "No door has signed these bytes" (`:2431`) is not true as written.** Two doors judged these same journey 1 bytes, on another base:
  - Door 5192, round 1, signs journey 1 at `242f9825a3b384fc6f00c293b9fd6394153fab41b4d550e2638077dd2b512947` for condition 1 of ruling 123 (`exchange/RULINGS_2026-09-30.md:15-17`), solely on base `f97e1c88b`, frozen tip `dc0adf8ee` and that frozen composition (`DOOR-EM1-ordinary-5192.md:54`). Its round 2 gives that scope, with the frozen composition's tree id, at `DOOR-EM1-ordinary-r2-5192.md:7`, affirms the signature at `:81`, and ends `SAFE`.
  - Door 5193, round 2, gives a written NO to ruling 123's second-door question (`DOOR-EM1-bypass-r2-5193.md:10`) and to rulings 64(b) and 89 (`:9`), on the same composition on base `f97e1c88b` (`:25-27`), and ends `SAFE`.
  - They are the bytes this branch carries: the sha256 of `git show HEAD:packages/spine/tests/test_journey_1_member_reports.py` is `242f9825…2947`, and `tools/stranger_sources.json:17` binds the same digest.
  - Neither door's scope extends to `7d9185ace`: door 5192 signs solely on base `f97e1c88b`, and door 5193 answers for the composition on that base. Ruling 123's condition-1 signature and condition-2 written NO on this base are owed at the signing door. This note does not decide whether the two doors' judgments carry over to this base.
- **Door 5079's round-4 A1, first correction, to the round-5 note's `:2398`** (`DOOR-EM1-a-r4-5079.md:108-111`): of the two commit messages that line names, only `21754d229`'s carries ruling 267's option label (`exchange/RULINGS_2026-10-13.md:27`) with its tag; `4464fef93`'s carries neither the label nor the tag. Both are commits of `claude/em1-recut-5072`, not of this branch: `git merge-base --is-ancestor` exits 1 for each against this branch's head, and 0 for each against `dc0adf8ee`.
- **Door 5079's round-4 A1, second correction, to the round-5 note's `:2397`, as true of this base** (`DOOR-EM1-a-r4-5079.md:110`):
  - On this branch the round-3 note's basis line, now `:2342`, exists only in its corrected form. Its earlier form is in no commit of this branch: EM-1's history here is one squashed commit, `feeac099a`, and `4464fef93` is not an ancestor of this head.
  - The earlier form stays in `claude/em1-recut-5072`'s history at `4464fef93`. It was also line 867 of that branch's remote tip `fcbbc7b9f` (door 5079 round 4, `:110`) until `dc0adf8ee` became that tip at 21:45 IST on 2026-10-13 (the remote-tracking reflog line carried at `M-EM1-5072-round8-report.md:18`, in the same folder).
  - Ruling 292 (`exchange/RULINGS_2026-10-14.md:47`) disposes of what `4464fef93` exposes under ruling 241 on that branch's pushed ref. This note does not say the ref has been deleted.
- **PANEL-SITTING-1's citation** (doors 5078's and 5079's round-4 A2: `DOOR-EM1-c-r4-5078.md:108`, `DOOR-EM1-a-r4-5079.md:112`): the exemption's dated reason at `packages/spine/tests/test_console_panel_sentences.py:211-213` cites `exchange/session-2026-10-11-claude/STATE-2026-10-11.md` as the docket's home. This branch carries `main`'s copy of that file unchanged, 427 lines at `7d9185ace`, and that copy does not name PANEL-SITTING-1. The hand's checkout names it at that file's `:1591` and `:1632`.
- **Revert, now:** the re-cut note's revert sentence (`:2431`) names two commits; with this note's commit on the branch, the whole unit reverts by `git revert` of this note's commit, then of `e965c3fc1`, then of `feeac099a`. This note's commit alone reverts with one `git revert`. It moves no checker, gate, workflow or instrument.

## 32 (provisional) · 2026-10-11 — the console holds witness re-pins the `engaged` overlay sentence, false once the seated operator's own attempt can move a web card with no render confirmation from its page (J6; the founder's ruling 246; rulings 64, 89 and 235)

*Written by maker 4956 in its own branch `claude/j6-held-card-4956` under ruling 235 ("The maker writes them inside the landing branch"). The number is provisional: this register ends at entry 24 at the unit's base `df4ffa79` (EM-1's tip), and `main` carries entries to 31; the hand numbers it on integration. The entry's truth is the doors'.*

- **What changed:** `web/src/console/Holds.test.tsx`, two base assertions, each kept struck in a dated comment beside its replacement (commit `421f0e0d`):
  - in "an ENGAGED overlay says why there is no act, and offers none": `.toContain('has not been rendered to the person yet')` → `.toContain('The page has not confirmed the guidance')`; the case's second assertion (`.signhold` absent) is unchanged.
  - in "an ENGAGED overlay says the row will OFFER ITS ACT — never that it clears": `.toContain('this row will offer its act once the member surface ' + 'records the attempt')` → `.toContain('after 2 minutes a named human may record their own ' + 'attempt here')`; `.not.toContain('this row clears when')` is unchanged.
- **Why:** the sentence each assertion pinned is the overlay row's `engaged` sentence for a card that is not wholly texted, and ruling 246 makes it false: once older than the PROVISIONAL minutes (PS-104, `triage/release.py::UNRENDERED_MINUTES`) a named human's own recorded attempt moves such a card, so "this row will offer its act once the member surface records the attempt" no longer describes the only way forward. `web/src/console/Holds.tsx` at the same commit carries the minimum true sentence, marked DRAFT for the design round (ruling 147); both replacement strings are copied from those bytes.
- **Not a change (added coverage):** J6-H1 and J6-H2 in `Holds.test.tsx`; W-J6-1, W-J6-2 and W-J6-3 in `packages/spine/tests/test_overlay_release.py` (commit `a13e487f`; `d06b3191` corrected its docstring). No Python base assertion moved: an AST compare of `test_overlay_release.py` at `df4ffa79` and at the branch reads 27 base methods, 0 changed, 0 removed. `tools/stranger_sources.json` and `test_journey_1_member_reports.py` are not touched.
- **Not run:** the vitest file. The brief allowed no web test run and the maker's worktree has no `node_modules`; the two re-pins and the two new cases are unmeasured until the gate or a web-test run reads them.
- **The doors:** none yet. The ordinary door and the door charged only with the bypass question (rulings 64 and 89) are the orchestrator's to dispatch; the maker judges none of this.
- **Revert:** `git revert 421f0e0d` restores both assertions and the incumbent sentence together (with the unit, newest first); reverting the test file alone would leave the vitest red on the new sentence.
- **Digest:** the next digest after the landing.

*Round 2 addendum to entry 32 (provisional), 2026-10-11T13:35:54Z — written by maker 4956 in its branch under ruling 235, after both doors signed round 1 at `4d211a9f` with advisories; nothing above is edited. The entry's truth is the doors'.*

- **The doors on round 1 (`df4ffa79..4d211a9f`), each SAFE, saved verbatim by the orchestrating hand at `exchange/session-2026-10-11-claude/journeys/` in its own checkout (not carried here):**
  - Ordinary door 4992 (`DOOR-J6-a-ordinary.md`): "## BLOCKING" / "**None.**"; on the one red module: "**The maker's claim holds:** the failure is present on the base bytes and comes from EM-1 depending on PII-1, not from J6."; last line "SAFE".
  - Ruling 64(b) door 4993 (`DOOR-J6-b-64b.md`): "**Removed:** none." / "**Weakened by bytes:** none." / "**Silently changed in meaning: yes.** The bytes did not move, but four base legs now pass only because their cards are younger than `UNRENDERED_MINUTES`; set the clock to 0 and they redden (drive (a)). Entry 32 says "No Python base assertion moved", which is true of the bytes and silent on this."; last line "SAFE".
- **Correction of "27 base methods, 0 changed, 0 removed" above (door 4992's A6, door 4993's A3):** at `df4ffa79`, `test_overlay_release.py` holds **14 test methods and 13 helpers**. Definition: a `def` directly in the module or directly in a module-level class; a name beginning `test` is a test method, any other a helper; nested defs (W-I1's `refuses`) are not counted. By the same definition: 17 and 19 at `4d211a9f`, **24 and 22 at this addendum's head**. Assertion calls inside test methods (an `ast.Call` whose function, a `Name` or an `Attribute`, is named `assert…` or `fail…`, found by `ast.walk`): 137 at the base, 178 at round 1, 241 at the head. TSX (`Holds.test.tsx`), by door 4993's definition (a non-comment line containing `expect(`, joined with following lines while its parentheses are unbalanced or the next begins with `.` or `+`, whitespace-collapsed): 80 statements at the base, 97 at the head; `it(` lines (`^\s*it\(`): 27 and 32.
- **Four base legs changed meaning without changing bytes, and round 1 did not record it.** Door 4993's A2: "Four base legs changed meaning without any change to their bytes, and entry 32 does not record it. Each now passes only because its card is younger than `UNRENDERED_MINUTES`; set the clock to 0 and they redden." The legs: W1 (its web card), W2 (`b_mixed`), W-I1's I2 `b mixed` and `d web`. Round 2 (`99c29e0a`) makes the meaning explicit: each leg asserts its card young by name (`_young`, by the database's clock) before the leg, and W-I1 asserts that `b` and `d` take the young-card refusal; under `UNRENDERED_MINUTES = 0` each reds at that named assertion (the commit message pastes the three reds). Assertions added; none changed or removed.
- **Ruling 189's reading (door 4993's A6), recorded, no code change:** "2 min per contact, 3 attempts" is read **per episode, across every named human's recorded attempts**: any human's attempt after the newest claim resets the two minutes and counts toward the three, not the claimed owner's alone. Door 4993's drive (f) measured it ("The second seat's attempt reset the claimed owner's clock.").
- **Not built here: a trigger refusing a change to `spine.cards.created_at` (door 4992's A8).** It is a separate schema act with its own unit and its own door: `test_paging` and `test_stale_clock` backdate `created_at`, as J6's witnesses do, so such a trigger needs its own way for witnesses to age a card.
- **Every assertion this unit changed or added, verbatim.** Python by `ast.unparse`, per (class, def): "−" is before, "+" after; a def marked ADDED is new.
  - *Round 1, `df4ffa79` → `4d211a9f`:*
```
## ADDED NeverRenderedWebCardIsOwnedAndEnds.setUpClass (0 calls)

## ADDED NeverRenderedWebCardIsOwnedAndEnds._web (3 calls)
  + self.assertEqual(response.status_code, 200, response.text)
  + self.assertIs(data['emergency_redirect'], True, 'FIXTURE: no danger word read')
  + self.assertEqual(self._overlay_of(data['card_id']), 'engaged', 'FIXTURE: the wire did not trip')

## ADDED NeverRenderedWebCardIsOwnedAndEnds._age (0 calls)

## ADDED NeverRenderedWebCardIsOwnedAndEnds._staged (0 calls)

## ADDED NeverRenderedWebCardIsOwnedAndEnds._clock_tasks (0 calls)

## ADDED NeverRenderedWebCardIsOwnedAndEnds._claim (2 calls)
  + self.assertEqual(claim.status_code, 200, claim.text)
  + self.assertEqual((claim.json()['owner_handle'], claim.json()['owner_status']), ('dean-rivera', 'active'))

## ADDED NeverRenderedWebCardIsOwnedAndEnds, W-J6-1's end-to-end method (22 calls)
  + self.assertEqual(first['errors'], {}, first['errors'])
  + self.assertEqual(listed.status_code, 200, listed.text)
  + self.assertEqual([i['card_id'] for i in items], [old], "the web report whose page never confirmed is on no human's list")
  + self.assertEqual((item['phase'], item['manual_reason'], item['origin_basis'], item['first_due_at'], item['predecessor'], item['artifact_id'], item['owner_status'], item['attempts'], item['page_status']), ('manual_required', 'no_compatible_predecessor', 'discovery_only', None, None, None, 'unassigned', [], 'recorded_seam'))
  + self.assertIsNone(gh.cutc_episode(self, young), 'a card whose page may still render was taken')
  + self.assertEqual([(p['subject_id'], p['card_id']) for p in pages], [(episode, old)])
  + self.assertEqual(early.status_code, 409, early.text)
  + self.assertIn(opens + ' UTC', early.json()['detail'])
  + self.assertEqual(self._staged(young, 'redirect.contact_attempted'), 0)
  + self.assertEqual(self._overlay_of(young), 'engaged')
  + self.assertEqual(attempted.status_code, 200, attempted.text)
  + self.assertEqual(self._overlay_of(old), 'contact_attempted')
  + self.assertEqual(confirmed.status_code, 200, confirmed.text)
  + self.assertEqual(self._overlay_of(old), 'handoff_confirmed')
  + self.assertEqual(second['errors'], {}, second['errors'])
  + self.assertEqual((gh.cutc_episode(self, old) or {}).get('phase'), 'human_confirmed')
  + self.assertEqual(gh.cutc_operations(self, old), ['discovered', 'owner_claimed', 'human_confirmed'])
  + self.assertEqual(self._clock_tasks(old), [], "the claimed owner's clock fired early")
  + self.assertEqual([e['literal'] for e in chain], _WEB_END)
  + self.assertEqual([(e['actor_type'], e['actor_ref'], e['payload']) for e in chain if e['literal'] == 'redirect.contact_attempted'], [('human', 'dean-rivera', {'variant': 'human_recorded', 'by': 'dean-rivera', 'reason': _R1})])
  + self.assertEqual(holds.status_code, 200, holds.text)
  + self.assertEqual((holds.json().get('attempt_open'), holds.json().get('sms_only')), (open_, False), card)

## ADDED NeverRenderedWebCardIsOwnedAndEnds.test_a_LATE_render_after_the_MANUAL_episode_still_ends_by_the_HUMANS_confirmation (10 calls)
  + self.assertEqual((found.get('phase'), found.get('manual_reason')), ('manual_required', 'no_compatible_predecessor'))
  + self.assertEqual(late.status_code, 200, late.text)
  + self.assertEqual(late.json(), {'sealed': True, 'already_sealed': False})
  + self.assertEqual(self._overlay_of(card), 'contact_attempted')
  + self.assertEqual((kept.get('phase'), kept.get('manual_reason')), ('manual_required', 'no_compatible_predecessor'))
  + self.assertEqual(refused.status_code, 409, refused.text)
  + self.assertEqual(self.conn.execute("SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s AND literal = 'redirect.contact_attempted' AND payload->>'variant' = 'human_recorded'", (db_util.TENANT, card)).fetchone()[0], 0)
  + self.assertEqual(confirmed.status_code, 200, confirmed.text)
  + self.assertEqual((gh.cutc_episode(self, card) or {}).get('phase'), 'human_confirmed')
  + self.assertEqual(gh.cutc_operations(self, card), ['discovered', 'human_confirmed'])

## ADDED NeverRenderedWebCardIsOwnedAndEnds.test_a_CLAIMED_owners_silence_ESCALATES_on_the_CADENCE (9 calls)
  + self.assertEqual(found.get('phase'), 'manual_required')
  + self.assertEqual(self._clock_tasks(card), [])
  + self.assertEqual(self._attempt(card, _R4).status_code, 200)
  + self.assertEqual(self._clock_tasks(card), ['handoff_unconfirmed'])  ×2
  + self.assertEqual([(s['kind'], s['episode_id']) for s in seals], [('handoff_unconfirmed', found['episode_id'])])
  + self.assertIs(self.conn.execute('SELECT stale_pending FROM spine.cards WHERE tenant_id = %s AND card_id = %s', (db_util.TENANT, card)).fetchone()[0], True)
  + self.assertEqual(self._staged(card, 'report.stale_escalated'), 1)
  + self.assertEqual(self._attempt(card, reason).status_code, 200, reason)
```
  - *Round 2, `4d211a9f` → head:*
```
## ADDED ._young (0 calls)

## CHANGED SmsDistressCardIsSeenByTheHumanOnCall.test_A_PERSON_WHO_TEXTS_A_DANGER_WORD_is_PAGED_and_OWNED_and_the_RECORD_says_she_CANNOT_yet_be_CLOSED
  + self.assertTrue(_young(self, web_card), 'the web control is past UNRENDERED_MINUTES: pass 1c may take it')

## CHANGED SmsDistressCardIsSeenByTheHumanOnCall.test_ONLY_an_engaged_card_whose_EVERY_report_is_SMS_is_TAKEN
  + self.assertTrue(_young(self, b), 'b_mixed is past UNRENDERED_MINUTES: pass 1c may take it')

## CHANGED TextedEmergencyEndsByANamedHumansOwnAttempt.test_ONLY_a_TEXTED_card_whose_hold_is_LIVE_and_in_THIS_campus_takes_a_HUMANS_ATTEMPT
  + self.assertTrue(_young(self, card), name + ' is past UNRENDERED_MINUTES')
  + self.assertEqual(self._attempts_staged(card), 0, name)
  + self.assertIn('may still do so', self._attempt(card).json()['detail'], name)

## CHANGED NeverRenderedWebCardIsOwnedAndEnds, W-J6-1's end-to-end method
  + self.assertIs(holds.json().get('unrendered_web'), True, card)
  + self.assertEqual(holds.json().get('unrendered_minutes'), UNRENDERED_MINUTES, card)

## CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_a_CLAIMED_owners_silence_ESCALATES_on_the_CADENCE
  + self.assertEqual(quiet['errors'], {}, quiet['errors'])
  + self.assertEqual(self._staged(card, 'report.stale_escalated'), 1)
  + self.assertEqual(answered.status_code, 200, answered.text)
  + self.assertEqual(after['errors'], {}, after['errors'])
  + self.assertEqual(self._clock_tasks(card), ['handoff_unconfirmed'], "a named human's answer was undone by the next sweep")
  + self.assertEqual(self._attempt(card, _R5).status_code, 200)
  + self.assertEqual(rearmed['errors'], {}, rearmed['errors'])
  + self.assertEqual(self._clock_tasks(card), ['handoff_unconfirmed', 'handoff_unconfirmed'])
  + self.assertEqual(self._staged(card, 'report.stale_escalated'), 2)

## ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_4_a_YOUNG_web_card_with_NO_live_hold_is_refused_for_its_STATE_never_promised_a_TIME (6 calls)
  + self.assertEqual(response.status_code, 200, response.text)
  + self.assertEqual(self._overlay_of(card), 'none', 'FIXTURE: the text tripped the wire')
  + self.assertEqual(refused.status_code, 409, refused.text)
  + self.assertIn("'none'", refused.json()['detail'])
  + self.assertNotIn(' UTC', refused.json()['detail'])
  + self.assertEqual(self._staged(card, 'redirect.contact_attempted'), 0)

## ADDED NeverRenderedWebCardIsOwnedAndEnds._holds (1 calls)
  + self.assertEqual(holds.status_code, 200, holds.text)

## ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_5_a_render_AFTER_the_humans_attempt_closes_the_attempt_and_the_row_SAYS_so (12 calls)
  + self.assertEqual((gh.cutc_episode(self, card) or {}).get('phase'), 'manual_required')
  + self.assertEqual(self._attempt(card).status_code, 200)
  + self.assertEqual(self._overlay_of(card), 'contact_attempted')  ×2
  + self.assertEqual(late.status_code, 200, late.text)
  + self.assertEqual(late.json(), {'sealed': True, 'already_sealed': False})
  + self.assertEqual((holds.get('attempt_open'), holds.get('rendered_after_attempt')), (False, True))
  + self.assertEqual(again.status_code, 409, again.text)
  + self.assertIn('rendered deflection', again.json()['detail'])
  + self.assertEqual(self._staged(card, 'redirect.contact_attempted'), 1)
  + self.assertEqual(confirmed.status_code, 200, confirmed.text)
  + self.assertEqual((gh.cutc_episode(self, card) or {}).get('phase'), 'human_confirmed')

## ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_6_a_card_SEALED_before_M5a_is_NOT_treated_as_never_rendered (7 calls)
  + self.assertEqual(self._overlay_of(card), 'engaged', 'FIXTURE: the seal moved the card')
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertIsNone(gh.cutc_episode(self, card), 'a sealed card was paged as never rendered')
  + self.assertEqual(refused.status_code, 409, refused.text)
  + self.assertIn('rendered deflection', refused.json()['detail'])
  + self.assertEqual(self._staged(card, 'redirect.contact_attempted'), 0)
  + self.assertEqual((holds.get('attempt_open'), holds.get('rendered_after_attempt')), (False, False))

## ADDED NeverRenderedWebCardIsOwnedAndEnds._taken (0 calls)

## ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_7_the_TWENTY_FIRST_never_rendered_web_card_is_TAKEN_on_the_NEXT_beat (5 calls)
  + self.assertEqual(SETTINGS['batch_limit'], 20, 'FIXTURE: the batch moved')
  + self.assertEqual(first['errors'], {}, first['errors'])
  + self.assertEqual(self._taken(), set(cards[:20]))
  + self.assertEqual(second['errors'], {}, second['errors'])
  + self.assertEqual(self._taken(), set(cards), 'the twenty-first was never taken')

## ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_8_an_attempt_AFTER_the_claim_restarts_the_owners_two_minutes (5 calls)
  + self.assertEqual(found.get('phase'), 'manual_required')
  + self.assertEqual(self._attempt(card).status_code, 200)
  + self.assertTrue(self.conn.execute("SELECT clock_timestamp() < max(created_at) + interval '2 minutes' FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s AND literal = 'redirect.contact_attempted'", (db_util.TENANT, card)).fetchone()[0], 'FIXTURE: the attempt is already two minutes old')
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertEqual(self._clock_tasks(card), [], 'an acting owner was escalated')

## ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_9_a_card_with_NO_web_report_is_neither_TAKEN_nor_ATTEMPTED_at_any_age (7 calls)
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertEqual(self._taken() & set(cards.values()), set(), 'a card with no web report was paged as never rendered')
  + self.assertEqual(refused.status_code, 409, name + ': ' + refused.text)
  + self.assertNotIn(' UTC', refused.json()['detail'], name)
  + self.assertEqual(self._staged(card, 'redirect.contact_attempted'), 0, name)
  + self.assertIs(self._holds(card).get('attempt_open'), False, name)
  + self.assertIs(self._holds(card).get('unrendered_web'), False, name)

## ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_10_CEILING_an_attempt_before_ANY_beat_is_taken_by_pass_1_as_a_manual_obligation (5 calls)
  + self.assertEqual(self._attempt(card).status_code, 200)
  + self.assertEqual(self._overlay_of(card), 'contact_attempted')
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertEqual((found.get('phase'), found.get('manual_reason'), found.get('origin_basis'), found.get('predecessor')), ('manual_required', 'no_compatible_predecessor', 'discovery_only', None))
  + self.assertEqual(gh.cutc_operations(self, card), ['discovered'])
```
  - *TSX, `df4ffa79` → head, by the statement definition above:*
```
  - expect(container.textContent) .toContain('has not been rendered to the person yet')
  - expect(container.textContent) .toContain('this row will offer its act once the member surface ' + 'records the attempt')
  + expect(container.textContent) .toContain('The page has not confirmed the guidance')  ×2
  + expect(container.querySelector('.signhold')).toBeNull()
  + expect(container.textContent) .toContain('after 2 minutes a named human may record their own ' + 'attempt here')
  + expect(c).toBeTruthy()
  + expect(acts.some((t) => t.includes('confirm the handoff'))).toBe(false)
  + expect(container.textContent!.split('DRAFT, not locked').length - 1) .toBe(1)  ×3
  + expect(post.url).toBe(`/api/console/cards/${CARD}/contact-attempted`)
  + expect(container.textContent).not.toContain('the deflection was rendered')
  + expect(container.textContent).not.toContain('reported by text')
  + expect(container.textContent) .toContain('A named human recorded an attempt to reach this person')
  + expect(container.textContent) .toContain(<the round-2 page-confirmation sentence, split over two literals>)
  + expect(acts.some((t) => t.includes('record your attempt'))).toBe(false)
  + expect(container.textContent) .toContain('No attempt can be recorded here for this channel.')
  + expect(container.textContent) .not.toContain('may record their own attempt here')
  + expect(container.textContent) .toContain('after 7 minutes a named human may record their own ' + 'attempt here')
  + expect(container.textContent).not.toContain('after 2 minutes')
```
  - *TSX fixtures changed in base cases (expectations unchanged):* in "an ENGAGED overlay says why there is no act, and offers none" and in "an ENGAGED overlay says the row will OFFER ITS ACT — never that it clears", `holds({ ...CLEAR, overlay: 'engaged' })` → `{ ...holds({ ...CLEAR, overlay: 'engaged' }), unrendered_web: true, unrendered_minutes: 2 }` (the row's promise is now for a web report alone, and the minutes are the read's). The round-1 helper `UNRENDERED` gains `unrendered_web: true, unrendered_minutes: 2`.
- **Not run:** the vitest file, J6-H1 to J6-H5 and the fixture changes included. The brief allows no web run and the maker's worktree has no `node_modules`; all unmeasured until a web run or the gate reads them.
- **Round 2's commits (product and witnesses):** `fcf24f82` (the live-hold check before the age check, door 4992 A2), `1dc1f35f` (both predicates read the seal; `rendered_after_attempt`; doors 4992 A1, 4993 A4), `52d6000f` (three bypass witnesses, door 4993 A1), `99c29e0a` (the four legs, door 4993 A2), `281ee11f` (an answered task is not re-opened, door 4993 A5), `f21bc703` (the channel sentence, doors 4992 A3, 4993 A7), `cc9616ce` (the minutes from the read, door 4992 A5), `7ae38f5c` (the before-any-beat ceiling, door 4992 A7).
- **The doors owed:** on round 2, one ordinary door plus one 64(b) door (`4d211a9f..` this head); and the design door ruling 147 asks for, kept apart from whoever built the words (door 4992's A4), for the operator sentences this unit adds — the engaged web sentence, "No attempt can be recorded here for this channel.", the round-2 sentence on the page's confirmation after the attempt, W-2's reuse, and the act's two 409 sentences.
- **Revert:** round 2, newest first: `git revert` of this records commit, then `7ae38f5c cc9616ce f21bc703 281ee11f 99c29e0a 52d6000f 1dc1f35f fcf24f82`; the whole unit continues with round 1's `4d211a9f c45e7c60 d06b3191 421f0e0d 955afe89 a13e487f`.

*Round 3 addendum to entry 32 (provisional), 2026-10-12 — written by maker 4956 in its branch under ruling 235, after the three round-2 doors signed `685fe4f5` SAFE with advisories; nothing above is edited. The entry's truth is the doors'.*

- **The pre-M5a consequence, named (door 5042's A2).** A card sealed before M5a — its `redirect.deflection_sealed{surface: member_web}` staged while its overlay still reads `engaged` (`api/app.py`'s deploy-boundary case, "no backfill") — is outside J6 since round 2 (`1dc1f35f`): pass 1c skips it, pass 1 takes only `contact_attempted`, pass 1b only SMS cards, the act refuses it with its 409, and the confirmation needs `contact_attempted`. It gets **no episode, no page, no claimed-owner clock and no recorded attempt**, and stays `engaged` until its page re-confirms (the render route then moves it to `contact_attempted`). That is EM-1's base behaviour for the shape; on `main` nothing changes. No product path produces the shape since M5a (door 5042: the only writers of the seal advance the overlay in the same transaction), so it exists only on a database sealed by a pre-M5a server, and in test fixtures (W-J6-6; `test_deflection_channel`'s `_old_seal`). PS-104 carries the matching scope correction.
- **S2's reason on that unreachable shape (door 5042's table, S2; door 5040's A2).** On such a card the console row reads "No attempt can be recorded here for this channel." The fact is true (no attempt can be recorded) and the reason is not: its channel is web, and the true reason is that its page confirmed the guidance. The sentence is DRAFT for the design round (ruling 147); the shape is unreachable on any campus served since M5a, and the wording is left for that round.
- **The constant's comment (door 5040's A1; door 5042's A2):** `triage/release.py`'s comment above `UNRENDERED_MINUTES` named `web/src/console/Holds.tsx` as a reader "as words"; a dated correction beneath it now names `console/holds.py`, which serves the value as `unrendered_minutes`.
- **The round-2 addendum's heading-shaped lines (door 5040's A4).** Its three fenced blocks carry 24 lines that begin `## ` — its `## ADDED` and `## CHANGED` markers, register lines 486 to 637 at this commit. They are code inside fences, not headings, and they stay unedited (the register is append-only). At this commit the register holds 25 headings outside fences and 49 lines matching `^## `; whoever numbers entry 32 at integration counts headings outside fences, never `^## ` lines. New text from here on marks its lists with `·`, never `## `.
- **Round 3's changed or added assertions, verbatim** (Python by `ast.unparse` per (class, def), "−" before and "+" after, `·` marking each def; TSX by door 4993's statement definition). Counts by the definitions in the round-2 addendum: 27 test methods and 23 helpers in `test_overlay_release.py` at this commit, 255 assertion calls inside test methods; 101 TSX statements, 34 `it(` lines.
```
· CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_a_CLAIMED_owners_silence_ESCALATES_on_the_CADENCE
  + self.assertEqual((seals[0].get('cadence_from'), 'owner_last_acted_at' in seals[0]), (third.isoformat(), False))

· CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_9_a_card_with_NO_web_report_is_neither_TAKEN_nor_ATTEMPTED_at_any_age
  + self.assertIn('holds no report' if name == 'report-less' else 'another channel', refused.json()['detail'], name)

· ADDED NeverRenderedWebCardIsOwnedAndEnds._claimed_episode (2 calls)
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertEqual(found.get('phase'), 'manual_required')

· ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_11_two_attempts_and_NO_render_never_read_as_the_page_confirming (3 calls)
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertEqual((holds.get('attempt_open'), holds.get('rendered_after_attempt')), (True, False), 'two attempts and no render read as the page confirming')
  + self.assertEqual(self._attempt(card, reason).status_code, 200, reason)

· ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_12_neither_a_RENDER_nor_another_clocks_TASK_mutes_the_claimed_owners_clock (4 calls)
  + self.assertEqual(late.status_code, 200, late.text)
  + self.assertTrue(self.conn.execute("SELECT clock_timestamp() < max(created_at) + interval '2 minutes' FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s AND literal = 'redirect.deflection_sealed'", (db_util.TENANT, card)).fetchone()[0], 'FIXTURE: the render is already two minutes old')
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertEqual(self._clock_tasks(card), ['card_waiting_owner_assigned', 'handoff_unconfirmed'], "the claimed owner's clock was muted by something no human recorded")

· ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_13_an_owner_acting_on_the_SECOND_attempt_is_not_escalated (5 calls)
  + self.assertEqual(self._attempt(card, _R1).status_code, 200)
  + self.assertEqual(self._attempt(card, _R2).status_code, 200)
  + self.assertTrue(self.conn.execute(attempts.format('>'), (db_util.TENANT, card)).fetchone()[1], 'FIXTURE: the second attempt is already two minutes old')
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertEqual(self._clock_tasks(card), [], 'an owner acting on attempt 2 was escalated')
```
```
  - expect(container.textContent) .toContain('after 2 minutes a named human may record their own ' + 'attempt here')
  - expect(container.textContent) .toContain('after 7 minutes a named human may record their own ' + 'attempt here')
  - expect(container.textContent).not.toContain('after 2 minutes')
  + expect(container.textContent) .toContain('From 2 minutes after the report arrived, a named human ' + 'may record their own attempt here.')
  + expect(container.textContent).not.toContain('reported by text')
  + expect(container.textContent) .toContain('From 7 minutes after the report arrived, a named human ' + 'may record their own attempt here.')
  + expect(container.textContent).not.toContain('From 2 minutes')
  + expect(container.textContent) .toContain('This person reported on the web. This panel shows no way ' + 'to reach them, and nothing on this console can call, text or ' + 'write to them.')
  + expect(container.textContent).not.toContain('undefined')
  + expect(container.textContent) .toContain('The page has not confirmed the guidance.')
```
- **The hand's three readings, cited as the hand's.** The round-2 addendum recorded ruling 189's reading in the maker's voice ("recorded, no code change"); door 5042's A5 asked the hand to own it, and the hand did. Its record is `exchange/session-2026-10-11-claude/STATE-2026-10-11.md` in the hand's own checkout (not carried here):
  - section "19:53 IST — J6's design door SAFE; two readings the hand owns on the record": "**Ruling 189 is read per episode.**" — "any named human's attempt resets the clock and counts — because the promise is to the person in harm's way, not to a seat, and a second seat's attempt is still a human reaching for them."
  - the same section: "**A pre-M5a card (a render seal staged while the overlay still reads `engaged`) is outside J6.**"
  - section "20:27 IST — J6's ordinary door SAFE; a third reading the hand owns; J6's round 3 shaped": "**The hand owns it:** an answered task is a named human's custody of the episode — the answer is their sealed reason, the hold stays live and listed on the console, and the person is not left without a named owner; re-arming the clock on their silence after an answer is a second clock on a human, which ruling 189 does not state".
  Each is the hand's under ruling 236 (reversible by a revert; no boundary touched), recorded for the founder's batch.
- **The three round-2 doors on `685fe4f5`, each SAFE**, saved verbatim by the hand under `exchange/session-2026-10-11-claude/journeys/` in its checkout (not carried here):
  - ordinary door 5040, `DOOR-J6-a-r2-5040.md`: "## BLOCKING" / "**None.**"; its web run, "`Tests  378 passed (378)`"; last line "SAFE".
  - ruling 64(b) door 5041, `DOOR-J6-b-r2-5041.md`: "**Nothing of main's, EM-1's or round 1's is removed or loosened by round 2.**"; last line "SAFE".
  - design door 5042 (ruling 147), `DOOR-J6-c-design-5042.md`: "**Does J6 narrow a covenant promise?** No."; last line "SAFE".
- **EM-1 beneath this branch (door 5041's A2).** `claude/j6-held-card-4956` is stacked on EM-1's tip `df4ffa791` (`claude/em1-texted-end-build-4788`, the founder's ruling 126), which is not on `main`: measured here, `git merge-base --is-ancestor df4ffa791 a2eed0dfb` exits 1. **J6 lands only after EM-1.** EM-1's own landing carries its replacement of main's `self.assertEqual(gh.cutc_store(path, other), ([], {}))` by a three-assertion positive control (`b86fa69c`; judged not loosened by door 5041), which no register entry records; the hand reads EM-1's status separately (its STATE file, "21:05 IST", EM-1-STATUS). And, door 5042's boundary reading: J6 widens a free-text sealed act to web cards and leans on PII-1's person-data guard, absent beneath it (`git merge-base --is-ancestor f05c1bc6b df4ffa791` exits 1; W-I1's I4b reds there), so J6 lands only on a base that carries PII-1, as `main` does — EM-1's own recorded ceiling.
- **Revert of round 3, newest first:** `git revert` of this records commit, then `23d679a9 6a9fdac3 88abd6d0 d7be4187 5bb80cad ff9799ca 1ac17421 d2a2d8a3`; round 2 and round 1 then revert as their addenda say.

*Round 4 note to entry 32 (provisional), 2026-10-12 — written by maker 4956 under ruling 235 on `claude/j6-recut-4956`, J6 re-cut onto EM-1's doored re-cut `a947eb415` (`claude/em1-recut-5072`); nothing above is edited.*

- **"No page" made exact (door 5040's round-3 A1), pointing back to the round-3 addendum's pre-M5a bullet and PS-104's correction, both unedited:** where they say such a card gets "no episode, no page, no claimed-owner clock and no recorded attempt", read **no handoff page**. A pre-M5a card gets no handoff episode, so no pass-5 page and no claimed-owner clock; but the incumbent clocks ignore the overlay — floor 4's waiting-card arm opens `card_waiting_<base>` for any card at a pre-track base past its minutes, and the page lane's arm 1 pages every open task after hours — so such a card can still be paged, exactly as on `main` (door 5040, by reading; not driven here).
- **Two quotations marked where they were cut (door 5040's round-3 A2),** pointing back to the round-3 addendum's citation of the hand's readings, unedited: the 19:53 section is "19:53 IST — J6's design door SAFE; two readings the hand owns on the record; …" (its tail, "the mind's round-3 doors out", was cut), and the 20:27 sentence ends "… re-arming the clock on their silence after an answer is a second clock on a human, which ruling 189 does not state …" (it continues "and which the page lane's after-hours arm already approaches."). Each quoted part was verbatim; the ellipses now show the cuts.
- **Which re-pin is entry 32's base case (door 5040's round-3 A4),** pointing back to the round-3 lists, unedited. Of round 3's three removed TSX statements, `expect(container.textContent) .toContain('after 2 minutes a named human may record their own ' + 'attempt here')` is the base case "an ENGAGED overlay says the row will OFFER ITS ACT — never that it clears" — its **second re-pin**; the other two are J6-H5's own. The two base cases' pins, in order:
  - "an ENGAGED overlay says why there is no act, and offers none": base `'has not been rendered to the person yet'` → re-pin 1 (round 1, `421f0e0d`) `'The page has not confirmed the guidance'` → re-pin 2 (round 4, this note's A3 commit) `'The page has not confirmed it showed a better door.'`.
  - "an ENGAGED overlay says the row will OFFER ITS ACT — never that it clears": base `'this row will offer its act once the member surface ' + 'records the attempt'` → re-pin 1 (round 1) `'after 2 minutes a named human may record their own ' + 'attempt here'` → re-pin 2 (round 3, `d7be4187`) `'From 2 minutes after the report arrived, a named human ' + 'may record their own attempt here.'` → re-pin 3 (round 4, this note's A5 commit) `'From 2 minutes after this case opened, a named human ' + 'may record their own attempt here.'`. (The A3 and A5 commit messages call these "its third pin", counting strings; by this list they are re-pin 2 and re-pin 3.) Each `.not.toContain(…)` and `.signhold` assertion of both cases is byte-unchanged.
- **How to count this register's entries (door 5041's round-3 A4),** re-based on the re-cut and pointing back to the round-3 addendum's counts (measured on the old base, unedited): count `^## [0-9]` lines **outside code fences**, never `^## `. Measured on this branch when this line was written: 60 lines match `^## `; 24 of them sit inside the round-2 addendum's fences (now register lines 891 to 1042); 36 are headings outside fences, one of which is `main`'s non-entry note "## DL1 observed local evidence…"; **35 are numbered entries** — 1 to 31, EM-1's 32a, 32b and 32c, and J6's "32 (provisional)", which the integrator numbers (it collides with no letter of EM-1's, but "32" alone reads as their parent).
- **The re-cut (the hand's round-4 brief).** `claude/j6-recut-4956` starts at EM-1's doored re-cut `a947eb415` (on `main` `a2eed0dfb`, with PII-1 `f05c1bc6b` beneath: `git merge-base --is-ancestor f05c1bc6b a947eb415` exits 0). J6's 24 commits `df4ffa791..ba6d5cdf7` were cherry-picked one at a time with `-x`, oldest first; each new commit carries "(cherry picked from commit <old>)": `08cfd440f` ← `a13e487fd`, `96955d38b` ← `955afe89b`, `71c7ce6ee` ← `421f0e0d7`, `2debba0ac` ← `d06b31910`, `6e0807010` ← `c45e7c600`, `5c3c09ba6` ← `4d211a9fa`, `4091af9c2` ← `fcf24f829`, `b8cf01dbc` ← `1dc1f35f7`, `4b2ae175f` ← `52d6000f7`, `3860bd42b` ← `99c29e0ab`, `57384e033` ← `281ee11f7`, `e1a3d561b` ← `f21bc7030`, `2a3fbfeb0` ← `cc9616ce6`, `630b7a16c` ← `7ae38f5c7`, `641f50f4d` ← `685fe4f51`, `ffd56a878` ← `d2a2d8a3b`, `59daf950c` ← `1ac174212`, `44e399683` ← `ff9799cad`, `2b0926472` ← `5bb80cadc`, `6373811f5` ← `d7be41877`, `70e636598` ← `88abd6d0b`, `ebde66c73` ← `6a9fdac39`, `46d0523de` ← `23d679a97`, `dee1fc7f0` ← `ba6d5cdf7`. Two picks conflicted, each resolved on EM-1's bytes: `96955d38b` (`api/console_api.py`'s attempt-route docstring: EM-1's round-2 paragraph on the name the guard cannot see kept whole, J6's dated ruling-246 paragraph after it; docstring only) and `5c3c09ba6` (`exchange/CHECKER_CHANGES.md`: J6's entry appended after EM-1's 32a–32c and their round-2 note; `exchange/PROVISIONAL_SETTINGS.md`, add/add: the base already holds `main`'s 193 lines, byte-equal to the prefix J6 had carried (sha256 `04714312aae1a99a…` both), so only the PS-104 section is added). `ARCHITECTURE_MAP.md` picked cleanly and `tools/archmap.py --check` read byte-equal after the pick. `git diff --numstat a947eb415..dee1fc7f0` equals J6's own `df4ffa791..ba6d5cdf7` file by file except `exchange/PROVISIONAL_SETTINGS.md`, 12/0 against 205/0: the 193 lines of `main` J6 carried on the old base are already at this base. At `dee1fc7f0`, `test_overlay_release` whole: `Ran 29 tests in 562.652s` / `OK` (EM-1's 16 and J6's 13; W-I1's I4b, red on the old base for want of PII-1, is green), and `npm --prefix web test`: 11 passed (11) / 380 passed (380).
- **EM-1 beneath, re-based**, pointing back to the round-3 addendum's "stacked on EM-1's tip `df4ffa791`", unedited: J6 is now stacked on `a947eb415`; it still lands only after EM-1, and rebases onto EM-1's squash when EM-1 lands. The PII-1 condition is met by this base.
- **The three round-3 doors on `ba6d5cdf7`, each SAFE**, saved by the hand under `exchange/session-2026-10-11-claude/journeys/` in its checkout (not carried here): ordinary door 5040, `DOOR-J6-a-r3-5040.md`: "**Verdict: SAFE.** There are no blocking findings."; ruling 64(b) door 5041, `DOOR-J6-b-r3-5041.md`: "**None.** Round 3 removes no def and no assertion call."; design door 5042 (ruling 147), `DOOR-J6-c-r3-5042.md`, SAFE, eight advisories, nothing blocking. EM-1's design door 5078, `DOOR-EM1-design-r2-5078.md`, A2: "When J6 re-cuts onto EM-1, align it".
- **Round 4's work, each its own commit, red first:** `84ba657bf` (door 5041's round-3 A1: W-J6-14 under σK `Lists differ: [] != ['handoff_unconfirmed']`; W-J6-2's holds read under σA2 `True is not False : a render with no recorded attempt read as following one`; W-J6-15 under σS `Lists differ: ['handoff_unconfirmed'] != []`); `c07c7cf09` (5042 A1, `WEB_REACH`'s third sentence: J6-H6 `… to contain 'If you try to reach them by your camp…'`); `299e680b7` (5042 A2: J6-H2's mark, red under the mark sabotage `expected [] to have a length of 1 but got +0`, with EM-1's H-2); `61730e79e` (5042 A3, "Shown a better door": four pins red); `2cb2a5e7c` (5042 A4, the 62-word refusal split: `62 not less than or equal to 20 : report-less`); `2ff3cdd56` (5042 A5, "after this case opened": W-J6-1 `'minutes after this case opened' not found in …` and two TSX pins); `86ad98b71` (5042 A8, the handoff task's kicker: J6-H8 `expected [ …(2) ] to include 'escalation · the handoff is unconfirm…'`); `7eb8e2191`, `5c7dc650e`, `12a58b391` (door 5040's A1, A2, A4, records); `d5a3042f1` (door 5041's A4, records). Each commit message carries its red and green verbatim. **Not changed:** 5042's A6 (J6 already wears `div.escmeta` and `p.exportnote`; door 5078 found TERM-1 aligned); 5042's A7 is the hand's (web reporters joined to errata E4 item 2, item 48).
- **Round 4's changed and added assertions, verbatim** (definitions as in the round-2 addendum; `·` marks a def; "−" before, "+" after). At this note: 31 test methods and 24 helpers in `test_overlay_release.py`, 283 assertion calls inside test methods; 110 TSX statements, 35 `it(` lines.
```
· ADDED NeverRenderedWebCardIsOwnedAndEnds._longest_sentence (0 calls)

· CHANGED NeverRenderedWebCardIsOwnedAndEnds, W-J6-1's end-to-end method
  + self.assertIn('minutes after this case opened', early.json()['detail'])
  + self.assertLessEqual(self._longest_sentence(early.json()['detail']), 20)

· CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_a_LATE_render_after_the_MANUAL_episode_still_ends_by_the_HUMANS_confirmation
  + self.assertIs(self._holds(card).get('rendered_after_attempt'), False, 'a render with no recorded attempt read as following one')

· CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_9_a_card_with_NO_web_report_is_neither_TAKEN_nor_ATTEMPTED_at_any_age
  + self.assertLessEqual(self._longest_sentence(refused.json()['detail']), 20, name)

· ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_14_a_claimed_owner_SILENT_on_a_still_ENGAGED_card_is_escalated (3 calls)
  + self.assertEqual(self._overlay_of(card), 'engaged', 'FIXTURE: something moved the card')
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertEqual(self._clock_tasks(card), ['handoff_unconfirmed'], 'a silent owner on a still-engaged card was not escalated')

· ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_15_a_SECOND_seats_attempt_resets_the_claimed_owners_clock (7 calls)
  + self.assertEqual(self._attempt(card, _R1).status_code, 200)
  + self.assertEqual(second.status_code, 200, second.text)
  + self.assertEqual(self._attempt(card, _R2).status_code, 200)
  + self.assertTrue(self.conn.execute(attempts, (db_util.TENANT, card)).fetchone()[1], 'FIXTURE: the second attempt is already two minutes old')
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertEqual(self._clock_tasks(card), [], "a second seat's attempt did not reset the clock")
  + self.assertEqual([r[0] for r in self.conn.execute("SELECT payload->>'by' FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s AND literal = 'redirect.contact_attempted' ORDER BY staging_seq", (db_util.TENANT, card)).fetchall()], ['dean-rivera', 'fictional-second-seat'])
```
```
  - expect(container.textContent) .toContain('The page has not confirmed the guidance')  ×2
  - expect(container.textContent) .toContain('From 2 minutes after the report arrived, a named human ' + 'may record their own attempt here.')
  - expect(container.textContent) .toContain(<the round-2 page-confirmation sentence, split over two literals>)
  - expect(container.textContent) .toContain('From 7 minutes after the report arrived, a named human ' + 'may record their own attempt here.')
  - expect(container.textContent) .toContain('The page has not confirmed the guidance.')
  + expect(container.textContent) .toContain('The page has not confirmed it showed a better door.')  ×3
  + expect(container.textContent) .toContain('From 2 minutes after this case opened, a named human ' + 'may record their own attempt here.')
  + expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)  ×2
  + expect(container.textContent) .toContain('The page showed a better door after the attempt was ' + 'recorded.')
  + expect(container.textContent) .toContain('From 7 minutes after this case opened, a named human ' + 'may record their own attempt here.')
  + expect(container.textContent) .toContain('If you try to reach them by your campus\'s own means, ' + 'record here what you tried and what happened.')
  + expect(kicks).toContain('escalation · the handoff is unconfirmed past ' + 'its clock')
  + expect(kicks).toContain('escalation · the clock noticed silence')
```
- **Revert, newest first:** `git revert` of this note's commit, then `d5a3042f1 12a58b391 5c7dc650e 7eb8e2191 86ad98b71 2ff3cdd56 2cb2a5e7c 61730e79e 299e680b7 c07c7cf09 84ba657bf`, then the re-cut's 24 picks `dee1fc7f0 46d0523de ebde66c73 70e636598 6373811f5 2b0926472 44e399683 59daf950c ffd56a878 641f50f4d 630b7a16c 2a3fbfeb0 e1a3d561b 57384e033 3860bd42b 4b2ae175f b8cf01dbc 4091af9c2 5c3c09ba6 6e0807010 2debba0ac 71c7ce6ee 96955d38b 08cfd440f` (or delete nothing and rebuild from `a947eb415`). Each pick reverts its original's change; none has been run.

*Round 5 note to entry 32 (provisional), 2026-10-13 — written by maker 4956 under ruling 235 on `claude/j6-recut-4956`; nothing above is edited.*

- **A correction to the round-4 note's re-pin bullet (door 5040's round-4 A1), pointing back to it, unedited:** it says both the A3 and the A5 commit messages call their re-pin "its third pin" because they count strings. That is true of `61730e79e` (A3) only, whose new text is base case 1's third string. `2ff3cdd56` (A5) counts re-pins: its new text is base case 2's third re-pin and fourth string, which agrees with the note's own list. The order the note lists is right.
- **The three round-4 doors on `7cd8223d3`**, saved by the hand under `exchange/session-2026-10-11-claude/journeys/` in its checkout (not carried here): ordinary door 5040, `DOOR-J6-a-r4-5040.md`: "**Verdict: SAFE, no blocking finding.**"; ruling 64(b) door 5041, `DOOR-J6-b-r4-5041.md`: "RULING 123: not engaged (measured)", last line "SAFE"; design door 5042 (ruling 147), `DOOR-J6-c-r4-5042.md`: "**Verdict: REFUSED, on one sentence.**" — its B1, the handoff task's present-tense kicker. The refusal's cure goes back to door 5042 first.
- **Round 5's work, each its own commit, red first:**
  - `1b9943e57` (5042 B1): the kicker in the past tense. J6-H9 (overlay `handoff_confirmed`, an open `handoff_unconfirmed` task): `AssertionError: expected 'escalation · the handoff is unconfirm…' not to contain 'is unconfirmed'`; J6-H8 re-pinned: `expected [ …(2) ] to include 'escalation · the handoff went unconfi…'` — `Tests 2 failed | 380 passed (382)`; green 382/382.
  - `dd3638254` (5042 A2): the reason box for this kind. J6-H8: `expected [ …(2) ] to include 'What you did after the handoff went u…'`; green 382/382. The raw kind stays in `.escwho` (every row shows its machine word under its kicker).
  - `7f5a53bdd` (5042 A3): the task row's mark after its lines. J6-H8: `AssertionError: expected 'esckick' to be 'escmeta' // Object.is equality`; green 382/382.
  - `d524cb2f9` (5042 A1): the split refusal opens with its two kinds, in the panel's words. W-J6-9: `AssertionError: 'only for' unexpectedly found in "A contact attempt is recorded here only for a card …"`; W-J6-5 and W-J6-6 re-pinned: `'that showing is the contact attempt' not found in …`; green, each OK.
  - `b21640f79` (5040 A3): the composed panel, one mark per row. J6-H10 green at birth (383/383); red under the task row's mark removed: `expected [ <p class="exportnote"></p> ] to have a length of 2 but got 1`.
  - `869a3d5c2` (5041 A1): W-J6-16 under σM `Lists differ: ['handoff_unconfirmed'] != []`; W-J6-3's F6 under σS2 `Lists differ: ['handoff_unconfirmed', 'handoff_unconfirmed'] != ['handoff_unconfirmed', 'handoff_unconfirmed', 'handoff_unconfirmed']`; J6-H11 under σT `expected 'emergency hold · blocks every termina…' to contain 'the deflection was rendered — a named…'`. Registered here.
  - `0d7ac5c02` (5040 A1): the dated correction above.
- **The DRAFT sentences this round adds or changes, for item 48** (operator-facing only; whitespace tokens, letter-words in brackets where they differ; each carries an in-code DRAFT marker):
  - R5-1, the `handoff_unconfirmed` task kicker: "escalation · the handoff went unconfirmed past its clock" — 9 (8). Renders on any open `handoff_unconfirmed` task, whatever the overlay; the row's mark follows the row's lines.
  - R5-2, that task's reason box: "What you did after the handoff went unconfirmed, in your words" — 11. Other kinds keep "What you did about the silence, in your words".
  - R5-3, the act's refusal for a card that is neither texted nor an open web card: "A contact attempt is recorded here for two kinds of card." (11) / "One is a card whose every report arrived by text." (10) / "The other is a web report whose page never confirmed it showed a better door." (15) / "This card is neither: it holds no report, holds one from another channel, or its page showed a better door." (20) / "When a page showed a better door, that showing is the contact attempt, and no other is recorded." (18). API; in the panel only in a race, inside a marked row.
  - Noted only, the lock's: the 409s are capitalised sentences while the act's other refusals are lowercase fragments (door 5042's round-4 A1).
- **Round 5's changed and added assertions, verbatim** (definitions as in the round-2 addendum; `·` marks a def; "−" before, "+" after). At this note: 32 test methods and 24 helpers in `test_overlay_release.py`, 296 assertion calls inside test methods; 120 TSX statements, 38 `it(` lines.
```
· CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_a_CLAIMED_owners_silence_ESCALATES_on_the_CADENCE
  + self.assertEqual(answered.status_code, 200, answered.text)
  + self.assertEqual(rearmed['errors'], {}, rearmed['errors'])
  + self.assertEqual(second.status_code, 200, second.text)
  + self.assertEqual(self._attempt(card, _R2).status_code, 200)
  + self.assertEqual(self._clock_tasks(card), ['handoff_unconfirmed'] * 3, "a second seat's attempt after an answer did not re-arm the clock")

· CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_5_a_render_AFTER_the_humans_attempt_closes_the_attempt_and_the_row_SAYS_so
  - self.assertIn('rendered deflection', again.json()['detail'])
  + self.assertIn('that showing is the contact attempt', again.json()['detail'])

· CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_6_a_card_SEALED_before_M5a_is_NOT_treated_as_never_rendered
  - self.assertIn('rendered deflection', refused.json()['detail'])
  + self.assertIn('that showing is the contact attempt', refused.json()['detail'])

· CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_9_a_card_with_NO_web_report_is_neither_TAKEN_nor_ATTEMPTED_at_any_age
  + self.assertNotIn('only for', refused.json()['detail'], name)
  + self.assertNotIn('member surface', refused.json()['detail'], name)

· ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_16_a_RE_CLAIM_restarts_the_rung (6 calls)
  + self.assertEqual(second.status_code, 200, second.text)
  + self.assertEqual(reclaim.status_code, 200, reclaim.text)
  + self.assertEqual(reclaim.json()['owner_handle'], 'fictional-second-seat')
  + self.assertTrue(self.conn.execute(claims, (db_util.TENANT, card)).fetchone()[1], 'FIXTURE: the re-claim is already two minutes old')
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertEqual(self._clock_tasks(card), [], "a new owner was escalated on the old owner's clock")
```
```
  - expect(kicks).toContain('escalation · the handoff is unconfirmed past ' + 'its clock')
  + expect(container.querySelector('.esc.high')).toBeNull()
  + expect(kicks).toContain('escalation · the handoff went unconfirmed past ' + 'its clock')
  + expect(wells).toContain('What you did after the handoff went unconfirmed, ' + 'in your words')
  + expect(wells).toContain('What you did about the silence, in your words')
  + expect(mark.previousElementSibling!.className).toBe('escmeta')
  + expect(kick).not.toContain('is unconfirmed')
  + expect(queryAllByText('DRAFT, not locked')).toHaveLength(2)
  + expect(rows.map((r) => r.querySelectorAll('.exportnote').length)) .toEqual([1, 1])
  + expect(kicks).toEqual(['emergency overlay · the hold is live', 'escalation · the handoff went unconfirmed past its clock'])
  + expect(container.textContent) .toContain('the deflection was rendered — a named human confirms the ' + 'person reached the emergency channel')
  + expect(container.textContent) .not.toContain('after the attempt was recorded')
```
- **The session limit** cut this round at about 14:15 IST on 2026-10-12, after `b21640f79`, with `869a3d5c2`'s three witnesses written, green and sabotaged but uncommitted; they were committed unchanged on resume (01:47 IST, 2026-10-13).
- **Revert, newest first:** `git revert` of this note's commit, then `0d7ac5c02 869a3d5c2 b21640f79 d524cb2f9 7f5a53bdd dd3638254 1b9943e57`; round 4 then reverts as its note says. None has been run.

*Round 6 note to entry 32 (provisional), 2026-10-13 — written by maker 4956 under ruling 235 on `claude/j6-recut-4956`; nothing above is edited.*

- **The three round-5 doors on `a07e56a0b`**, saved by the hand under `exchange/session-2026-10-11-claude/journeys/` in its checkout (not carried here): design door 5042 (ruling 147), `DOOR-J6-c-r5-5042.md`: "**Verdict: REFUSED, on one sentence, and a different one from round 4.**" — its B1, the split refusal's fifth sentence; ordinary door 5040, `DOOR-J6-a-r5-5040.md`: "**Verdict: SAFE, no blocking finding.**"; ruling 64(b) door 5041, `DOOR-J6-b-r5-5041.md`: "RULING 123: not engaged (measured)", last line "SAFE".
- **A false claim that stood for four rounds, named.** Door 5042's round-5 report, quoted whole between the curly marks: “**I missed this earlier.** The clause it replaces carried the same false claim in rounds 2, 3 and 4 ("…the member surface's rendered deflection, not a recorded one"), and I did not catch it in any of them.” The maker wrote that clause in round 2 and re-worded it twice without seeing it either: on a web card where a named human recorded an attempt before the page confirmed, the render stages only its seal (`api/app.py`'s compare-and-set fires only from `engaged`), so the human's attempt is the card's one recorded contact.
- **Round 6's work, each its own commit, red first:**
  - `03bd5512f` (5042's round-5 B1): the fifth sentence is now "Once a page has shown a better door, no further attempt is recorded here." (14 words), true on a normal render, a render after a recorded attempt and the pre-M5a seal. W-J6-5 (the late-render order: attempt, render, refusal), re-pinned with "is the contact attempt" absent and the record read beside it: `AssertionError: 'no further attempt is recorded here' not found in 'A contact attempt is recorded here for two kinds of card. …'`; W-J6-6 the same; green, each OK.
  - `653872a97` (5042's round-5 A3; 5040's round-5 A1): J6-H9 pins the whole kicker — red under a drift to "remains unconfirmed": `expected 'escalation · the handoff remains unco…' to be 'escalation · the handoff went unconfi…' // Object.is equality`. **J6-H10's own bite**, the sabotage only a composed panel catches (the task row's mark suppressed whenever an overlay row shows): J6-H10 alone red, `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of 2 but got 1`, `Tests 1 failed | 383 passed (384)`. This replaces, as J6-H10's bite, the round-5 red (the task row's mark removed), which J6-H8 also refuses.
  - `a301cbc0b` (5041's round-5 A1): W-J6-17 under σR2 `Lists differ: ['handoff_unconfirmed'] != []`; W-J6-14 extended under σV `Lists differ: ['handoff_unconfirmed', 'handoff_unconfirmed'] != ['handoff_unconfirmed']`; J6-H11 under σD `expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1`.
- **The DRAFT sentence this round changes, for item 48:** R6-1 replaces R5-3's fifth sentence — "Once a page has shown a better door, no further attempt is recorded here." (14 words). R5-3's first four sentences stand (11 / 10 / 15 / 20). No other words a person reads change.
- **Deferred, said plainly:** door 5042's round-5 A1 — ruling 267 locks EM-1's W-1 to W-8 at their landings, and J6's mark condition `attemptable || renderedLate || !releasable` still marks every texted row; the condition `attemptOpen || renderedLate || (!releasable && !smsOnly)` (plus the task row) waits for J6's re-cut onto the landed EM-1, where J6-H10's `[1, 1]` and EM-1's H-1 and H-2 counts move with it.
- **Round 6's changed and added assertions, verbatim** (definitions as in the round-2 addendum; `·` marks a def; "−" before, "+" after). At this note: 33 test methods and 24 helpers in `test_overlay_release.py`, 309 assertion calls inside test methods; 122 TSX statements, 38 `it(` lines.
```
· CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_5_a_render_AFTER_the_humans_attempt_closes_the_attempt_and_the_row_SAYS_so
  - self.assertIn('that showing is the contact attempt', again.json()['detail'])
  + self.assertIn('no further attempt is recorded here', again.json()['detail'])
  + self.assertNotIn('is the contact attempt', again.json()['detail'])
  + self.assertEqual([r[0] for r in self.conn.execute("SELECT literal || coalesce(':' || (payload->>'variant'), '') FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s AND literal IN ('redirect.contact_attempted', 'redirect.deflection_sealed') ORDER BY staging_seq", (db_util.TENANT, card)).fetchall()], ['redirect.contact_attempted:human_recorded', 'redirect.deflection_sealed'], "the record is not: the human's attempt, then the page's seal")

· CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_6_a_card_SEALED_before_M5a_is_NOT_treated_as_never_rendered
  - self.assertIn('that showing is the contact attempt', refused.json()['detail'])
  + self.assertIn('no further attempt is recorded here', refused.json()['detail'])

· CHANGED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_14_a_claimed_owner_SILENT_on_a_still_ENGAGED_card_is_escalated
  + self.assertEqual(answered.status_code, 200, answered.text)
  + self.assertEqual(late.status_code, 200, late.text)
  + self.assertEqual(after['errors'], {}, after['errors'])
  + self.assertEqual(self._clock_tasks(card), ['handoff_unconfirmed'], 'a late render re-armed a clock a named human answered')

· ADDED NeverRenderedWebCardIsOwnedAndEnds.test_W_J6_17_a_previous_owners_attempts_do_not_spend_the_new_owners_rung (7 calls)
  + self.assertEqual(second.status_code, 200, second.text)
  + self.assertEqual(reclaim.status_code, 200, reclaim.text)
  + self.assertEqual(self._attempt(card, _R4).status_code, 200)
  + self.assertTrue(self.conn.execute("SELECT clock_timestamp() < max(created_at) + interval '2 minutes' FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s AND literal = 'redirect.contact_attempted'", (db_util.TENANT, card)).fetchone()[0], "FIXTURE: the seat's attempt is already two minutes old")
  + self.assertEqual(beat['errors'], {}, beat['errors'])
  + self.assertEqual(self._clock_tasks(card), [], "the old owner's attempts spent the new owner's rung")
  + self.assertEqual(self._attempt(card, reason).status_code, 200, reason)
```
```
  + expect(kick).toBe('escalation · the handoff went unconfirmed past its clock')
  + expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)
```
- **The doors owed:** door 5042 first, on the cure of its refusal (THE_HANDOFF §4.8b), then doors 5040 and 5041 on the delta `a07e56a0b..` this note.
- **Revert, newest first:** `git revert` of this note's commit, then `a301cbc0b 653872a97 03bd5512f`; round 5 then reverts as its note says. None has been run.

*Round 7 note to entry 32 (provisional), 2026-10-13 — written by maker 4956 under ruling 235 on `claude/j6-recut2-4956`; nothing above is edited.*

- **The base moved, `a947eb415` → EM-1's tip `fcbbc7b9f`.** J6's 48 commits `a947eb415..76468cbbe` were replayed in their order with `git cherry-pick -x` as `4855d0d51..c5c602ff5` (48 commits, each naming its source on a `(cherry picked from commit …)` line). `claude/j6-recut-4956` stands at `76468cbbe`, untouched. Eight of the branch's eleven changed files are byte-identical to `76468cbbe`'s (`triage/release.py`, `triage/handoff.py`, `console/holds.py`, `escalation.py`, `api/console_api.py`, `tests/test_overlay_release.py`, `exchange/PROVISIONAL_SETTINGS.md`, `ARCHITECTURE_MAP.md`); `web/src/console/Holds.tsx`, `web/src/console/Holds.test.tsx` and this register differ.
- **Three conflicts, each resolved on EM-1's bytes:** `18697e8f3` (from `71c7ce6ee`, `Holds.tsx`): EM-1's struck comment over the texted row's mark kept whole, J6's block as at that commit after it; `bf44e3208` (from `5c3c09ba6`, this register): EM-1's file whole, J6's 14 lines appended after it; `c38d70064` (from `b8cf01dbc`, `Holds.tsx`): EM-1's comment kept, the pick's condition line taken.
- **What the replay broke, red:** J6's carried condition put "DRAFT, not locked" back on the texted row that EM-1 had unmarked. `npm --prefix web test` on `c5c602ff5`, before any test edit: `Tests  2 failed | 382 passed (384)` — EM-1's H-1 and H-2.
- **The mark condition, before → after** (door 5078's round-3 A2; the founder's ruling 267, `exchange/RULINGS_2026-10-13.md:27`, seats W-1 to W-8, the texted row's only words):
  - before: `{(attemptable || renderedLate || !releasable) && (` with `attemptable = smsOnly || attemptOpen`, true on every texted card because `attempt_open` is true on each;
  - after, in `b323f9adc`: `const showsUnlockedJ6Words = !smsOnly && (attemptOpen || renderedLate || !releasable)`, with a dated comment naming ruling 267 by reference. It is true on exactly the states that show a J6 sentence that ruling left unlocked — S1 with `WEB_REACH`, or "No attempt can be recorded here for this channel.", at `engaged`; S3 after a late render; W-2 reused on a web row at `contact_attempted` with the attempt open — and on no state of a wholly texted card. The attempt act stays gated on `attemptable`. EM-1's struck comment and dated notes are kept.
- **Each term bites**, one sabotage at a time, `Holds.tsx` restored byte for byte after each: `!smsOnly` dropped is the replay's own condition (the red below); `attemptOpen` dropped: J6-H2 alone, `AssertionError: expected [] to have a length of 1 but got +0`, `Tests  1 failed | 384 passed (385)`; `renderedLate` dropped: J6-H3 alone, `AssertionError: expected +0 to be 1 // Object.is equality`, `Tests  1 failed | 384 passed (385)`; `!releasable` dropped: J6-H4 alone, `AssertionError: expected +0 to be 1 // Object.is equality`, `Tests  1 failed | 384 passed (385)`.
- **The pins** (`web/src/console/Holds.test.tsx`, in `b323f9adc`): EM-1's H-1 and H-2 unchanged. J6-H10 re-pinned to the seated texted row, its old counts struck in a dated comment. J6-H12 added: a web card at `engaged` with an open `handoff_unconfirmed` task. Red with the new pins on the old condition: H-1 `AssertionError: expected 1 to be +0 // Object.is equality`; H-2 `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1`; J6-H10 `AssertionError: expected [ <p class="exportnote"></p>, …(1) ] to have a length of 1 but got 2`; `Tests  3 failed | 382 passed (385)`. Green on the new condition: `Test Files  11 passed (11)`, `Tests  385 passed (385)`.
- **J6-H12 was not red first, said plainly:** the old condition marked the web row too, so it passes on both. Its bite, measured on resume after the cut: the task row's mark dropped whenever the overlay row is an unlocked row at `engaged` (one mark per panel). Under that sabotage J6-H12 alone is red, `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of 2 but got 1`, `Tests  1 failed | 384 passed (385)`. That composition was J6-H10's to refuse in round 6; with the texted row unmarked, J6-H10 no longer refuses it.
- **Round 7's changed and added assertions, verbatim** (door 4993's TSX statement definition, as in the round-2 addendum; `·` marks an `it`; "−" before, "+" after). `test_overlay_release.py` is unchanged since round 6. At this note `Holds.test.tsx` holds 126 TSX statements and 39 `it(` lines (EM-1's `fcbbc7b9f`: 85 and 27).
```
· CHANGED J6-H10 — the title "carries one mark in each row, and both kickers" → "marks the task row and leaves the seated texted row unmarked, with both kickers"; the fixture is unchanged
  - expect(queryAllByText('DRAFT, not locked')).toHaveLength(2)
  - expect(rows.map((r) => r.querySelectorAll('.exportnote').length)) .toEqual([1, 1])
  + expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)
  + expect(rows.map((r) => r.querySelectorAll('.exportnote').length)) .toEqual([0, 1])

· ADDED J6-H12 carries one mark in each row, and both kickers (3 statements)
  + expect(queryAllByText('DRAFT, not locked')).toHaveLength(2)
  + expect(rows.map((r) => r.querySelectorAll('.exportnote').length)) .toEqual([1, 1])
  + expect(kicks).toEqual(['emergency overlay · the hold is live', 'escalation · the handoff went unconfirmed past its clock'])
```
- **Runs on `b323f9adc`'s code** (this note's commit changes only this register), `SPINE_TEST_WORKER=4956`, one per shell call, the 1-minute load read before each module over 10 s:
  - `npm --prefix web test`: `Test Files  11 passed (11)`, `Tests  385 passed (385)`;
  - `npx tsc --noEmit -p web`: exit 0, no output;
  - `test_overlay_release`: `Ran 33 tests in 1112.819s`, `OK` (launched at a load of 4.14; it finished at 20:03 IST while the session was cut);
  - `test_governed_handoff`: `Ran 91 tests in 615.029s`, `OK`;
  - `test_console`: `Ran 54 tests in 16.981s`, `OK`;
  - `test_console_lexicon -v`: `Ran 17 tests in 0.411s`, `OK`;
  - `test_console_panel_sentences`: `Ran 16 tests in 0.105s`, `OK`;
  - `test_deflection_channel`: `Ran 12 tests in 19.438s`, `OK`;
  - `test_stale_clock`: `Ran 21 tests in 17.191s`, `OK`; its `spine-intake-test-pg-4956` container was removed after it;
  - `test_human_act_actor`: `Ran 10 tests in 16.693s`, `OK`;
  - `test_journey_1_member_reports`: `Ran 1 test in 20.157s`, `OK`;
  - `test_tenancy_guard`: `Ran 11 tests in 18.676s`, `OK`;
  - `test_suite_integrity`: `Ran 6 tests in 39.060s`, `OK`. **A slip:** it was launched at a 1-minute load of 10.48 without the bounded minute's wait;
  - `test_fictional_register`: `Ran 13 tests in 12.554s`, `OK`;
  - `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`;
  - ruling 123: `check_source` PASS, 14 bound files. The intersection of `fcbbc7b9f..b323f9adc`'s 11 changed files with the 14 bound files is `[]`. J6 carries no re-binding. EM-1's entry-32b re-binding holds byte for byte: `tools/stranger_sources.json` and `packages/spine/tests/test_journey_1_member_reports.py` are identical to `fcbbc7b9f`'s.
  - The person-data guard over `fcbbc7b9f..` this note's commit runs after the commit. Its result is in the maker's round-7 report, because a note cannot carry a scan of itself.
- **The session limit** cut this round at about 19:44 IST. Before the cut: `b323f9adc` with its web run and `tsc`, the three term sabotages, the ruling-123 check, `test_console_lexicon`, `test_console_panel_sentences`, `test_suite_integrity` and `test_governed_handoff`. `test_overlay_release` was launched before the cut and finished during it. On resume, from 20:57 IST: J6-H12's sabotage, the other seven modules, archmap, the ruling-123 check again, and `tsc` again (exit 0; the first run's output was not saved, only quoted in `b323f9adc`'s message).
- **The doors owed:** 5040, 5041 and 5042, round 7, over `fcbbc7b9f..` this note's commit — door 5042 first, on the mark (THE_HANDOFF §4.8b).
- **Revert, newest first:** `git revert` of this note's commit, then `b323f9adc`, then `git revert fcbbc7b9f..c5c602ff5` (the 48 replayed commits; a ranged revert walks newest first). Before landing, `claude/j6-recut-4956` at `76468cbbe` is the round-6 state, whole. None has been run.

*Round 8 note to entry 32 (provisional), 2026-10-13 — written by maker 4956 under ruling 235 on `claude/j6-recut3-4956`; nothing above is edited.*

- **The base moved, `fcbbc7b9f` → EM-1's tip `dc0adf8ee`** (EM-1's round 5, five commits: the `SEATED` pins S-1 to S-3, two comments struck, the exemption's reason extended, this register's line 867 re-worded and EM-1's round-5 note). Round 7's 50 commits `fcbbc7b9f..12496217a` were replayed in their order with `git cherry-pick -x` as `a6632eef3..5b8cf4f01`, each naming its source on a `(cherry picked from commit …)` line. `claude/j6-recut2-4956` stands at `12496217a`, the doored record, untouched.
- **One conflict, resolved on EM-1's bytes:** `bb1adae15` (from `bf44e3208`, this register): EM-1's file whole through its round-5 note, then the 14 lines J6's commit appends. Round 7's two `Holds.tsx` conflicts did not recur; git merged both web files without a conflict. J6's changed lines in `Holds.tsx` and in `Holds.test.tsx` are the same over both bases: `git diff -U0 fcbbc7b9f 12496217a` and `git diff -U0 dc0adf8ee` this note's parent give the same `+`/`−` lines for each file (`diff` exit 0).
- **What stands after the replay:**
  - EM-1's struck comments stay struck;
  - EM-1's `SEATED` table and S-1, S-2, S-3 stand beside J6-H10, J6-H11 and J6-H12;
  - the mark condition `const showsUnlockedJ6Words = !smsOnly && (attemptOpen || renderedLate || !releasable)` and its comment are unchanged from round 7;
  - `Holds.test.tsx` holds 42 `it(` lines: EM-1's 30 and J6's 12.
- **Read beside J6's mark, for door 5042:** EM-1's struck comment over the texted row ends "this row no longer carries the mark; the dated lines below say why." J6's block follows directly below it and marks the same `OverlayRow` on its web states. The brief keeps both as they are, so no word was changed.
- **The Python is round 7's:**
  - `git diff --stat 12496217a` this note's parent `-- packages/ tools/` is NOT empty. It is one file, `packages/spine/tests/test_console_panel_sentences.py`, +4 −1, which is EM-1's `fb897e66d` and byte-identical to `dc0adf8ee`'s.
  - Every file J6 changes is byte-identical to `12496217a`'s except `Holds.tsx`, `Holds.test.tsx` and this register. Those eight files are `triage/release.py`, `triage/handoff.py`, `console/holds.py`, `escalation.py`, `api/console_api.py`, `tests/test_overlay_release.py`, `exchange/PROVISIONAL_SETTINGS.md` and `ARCHITECTURE_MAP.md`.
  - Round 7's Python module runs therefore stand for J6's Python, as the brief rules.
- **Runs on `5b8cf4f01`'s code** (this note's commit changes only this register), `SPINE_TEST_WORKER=4956`, one per shell call:
  - `npm --prefix web test`, after a 1-minute load of 5.11: `Test Files  11 passed (11)`, `Tests  388 passed (388)`. That is EM-1's 376 plus J6's 12 cases;
  - `npx tsc --noEmit -p web`: exit 0, no output. It ran straight after the web suite, without a fresh load reading;
  - `test_console_panel_sentences`: `Ran 16 tests in 0.092s`, `OK`;
  - `test_console_lexicon -v`: `Ran 17 tests in 0.373s`, `OK`, 17 `ok`;
  - `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`;
  - ruling 123: check_source PASS, 14 bound files. The intersection of `dc0adf8ee..5b8cf4f01`'s 11 changed files with the 14 bound files is `[]` (none); `tools/stranger_sources.json`, like `packages/spine/tests/test_journey_1_member_reports.py`, is byte-identical to `dc0adf8ee`'s, which carries EM-1's re-binding.
  - The person-data guard over `dc0adf8ee..` this note's commit runs after the commit. Its result is in the maker's round-8 report.
- **The doors owed:** 5040, 5041 and 5042, round 7, over `dc0adf8ee..` this note's commit — door 5042 first, on the mark (THE_HANDOFF §4.8b).
- **Revert, newest first:** `git revert` of this note's commit, then `5b8cf4f01 c67f1f0d8`, then `git revert dc0adf8ee..030c1dd67` (the 48 earlier replayed commits; a ranged revert walks newest first). Before landing, `claude/j6-recut2-4956` at `12496217a` is the round-7 state, whole. None has been run.

*Round 9 note to entry 32 (provisional), 2026-10-14 — written by maker 4956 under ruling 235 on `claude/j6-recut3-4956`, on `96c551829`, after the three round-7 doors: ordinary door 5040, ruling-64(b)/123 door 5041 and ruling-147 door 5042, each SAFE. Nothing above is edited.*

- **Cure 1, doors 5041's and 5040's round-7 A1: a count-0 pin.**
  - J6-H13 is added at `web/src/console/Holds.test.tsx:941-952`. It renders a texted card at `contact_attempted` with `attempt_open: true`, which is how the read serves every texted card, and makes one assertion: `expect(queryAllByText('DRAFT, not locked')).toHaveLength(0)`.
  - EM-1's `TEXTED` fixture (`:561-562`), H-1 and H-2 are untouched.
  - **Red**, with `!smsOnly && ` dropped from `showsUnlockedJ6Words` (restored byte for byte afterwards): `Tests  3 failed | 386 passed (389)`.
    - H-1: `AssertionError: expected 1 to be +0 // Object.is equality`
    - J6-H10: `AssertionError: expected [ <p class="exportnote"></p>, …(1) ] to have a length of 1 but got 2`
    - J6-H13: `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1`
  - **Green**, restored, with the whole web suite at a 1-minute load of 9.46: `Test Files  11 passed (11)`, `Tests  389 passed (389)`, J6-H13 `✓`.
- **The round-7 note's sentence, corrected.**
  - The round-7 note reads "`!smsOnly` dropped is the replay's own condition (the red below)". The red below is H-1, H-2 and J6-H10, `Tests  3 failed | 382 passed (385)`. The maker's round-7 report said the same.
  - That is not the term's red. Dropping `!smsOnly` from the new condition reds **H-1 and J6-H10 only, 2 of 388** at `96c551829`; doors 5040 and 5041 each measured `2 failed | 386 passed (388)`. H-2 stays green because EM-1's `TEXTED` fixture leaves `attempt_open` unset.
  - The three-failure red belonged to the **old** condition `(attemptable || renderedLate || !releasable)`. There `attemptable` (`smsOnly || attemptOpen`) stood in for `attemptOpen`, so a texted row was marked at `contact_attempted` whatever its `attempt_open`.
  - With J6-H13 the term's red is H-1, J6-H10 and J6-H13, as above.
- **Cure 2, door 5042's round-7 A1 and door 5040's A3: one dated comment line.** Four comment lines are added inside J6's block at `web/src/console/Holds.tsx:544-547`, after its existing lines and before the mark: "(2026-10-14, J6 round 9: the struck lines above speak of the texted row; on a web card this row still adds J6's unlocked words, so the mark returns for those states only — `showsUnlockedJ6Words`, above.)". EM-1's struck block (`:527-537`) and J6's earlier comment lines are unchanged.
- **Door 5040's A2 now resolves on main.**
  - `git show 89416c7b7:exchange/RULINGS_2026-10-13.md | sed -n 27p` opens with ruling 267's entry heading: the bold number 267, then item 48. The file opens every entry as `**NNN — `, so the literal `**Ruling 267` does not appear.
  - The file is on main `89416c7b7` but not in this branch (`96c551829` lacks it). The cite `exchange/RULINGS_2026-10-13.md:27` (`Holds.tsx:431`, `Holds.test.tsx:897`) resolves on main and will resolve here once the branch carries main's file.
- **Nothing else changed.** The commit changes `Holds.tsx` +4 −0, `Holds.test.tsx` +13 −0 and this register, append-only. `git diff --stat 96c551829` this note's commit `-- packages/` is empty.
- **Runs**, one per shell call, waiting while R-1's gate held the host above 10 (it read 22.71 at 02:20 IST and 9.88 at 02:32):
  - the red above, at a load of 9.97;
  - the green above, at 9.46;
  - `npm --prefix web run build` at 8.15: `✓ 117 modules transformed.`, `✓ built in 450ms`, exit 0. Its ignored `web/dist/` and `web/tsconfig.tsbuildinfo` were removed afterwards.
- **The doors owed:** 5040, 5041 and 5042 over `96c551829..` this note's commit — door 5042 first, on the comment (THE_HANDOFF §4.8b).
- **Revert:** `git revert` of this note's commit undoes both cures and this note together. Round 8 then reverts as its note says. None has been run.

*Round 10 note to entry 32 (provisional), 2026-10-14 — written by maker 4956 under ruling 235 on `claude/j6-recut3-4956`, on `0b219cdfe`, after the three round-8 doors: ordinary door 5040, ruling-64(b)/123 door 5041 and ruling-147 door 5042, each SAFE. Nothing above is edited.*

- **A correction, dated 2026-10-14 (doors 5041's and 5040's round-8 A1).**
  - The round-9 note, at line 1474 of this register, says "doors 5040 and 5041 each measured `2 failed | 386 passed (388)`". That credits door 5041 with door 5040's figure.
  - Each door's own figure, from their round-7 reports in the hand's checkout under `exchange/session-2026-10-11-claude/journeys/` (not carried in this branch):
    - **door 5040, over the whole web suite.** `DOOR-J6-a-r7-5040.md:70`, in the table row for `!smsOnly`: "H-1 and J6-H10, **not H-2**" and `2 failed \| 386 passed (388)`. `:127`: "Dropping `!smsOnly` fails H-1 and J6-H10, not H-2 (`2 failed | 386 passed (388)`)."
    - **door 5041, over `Holds.test.tsx` alone.** `DOOR-J6-b-r7-5041.md:59`: "Holds web tests: `Tests  2 failed | 46 passed (48)`. **H-1 and J6-H10** failed; **H-2 stayed green**."
  - The two failures are the same; the counts differ.
  - The error came from the hand's brief to the maker, which relayed one figure as both doors'. The maker copied it without reading door 5041's line. The maker's round-9 report carries the same error.
- **Cure, door 5042's round-8 A1: J6-H13 gains one presence assertion.**
  - At `web/src/console/Holds.test.tsx:950-956`: a four-line dated comment, then `expect(queryAllByText(/^A named human recorded an attempt to reach this person\. /)).toHaveLength(1)`. The absence assertion follows unchanged at `:957`.
  - The asserted text is W-2's first sentence, which the texted branch of `OverlayRow` (`Holds.tsx:445`, `{smsOnly ? (`) renders at `contact_attempted`. The source lines are `Holds.tsx:458-459`, `{releasable` / `? ATTEMPT_RECORDED`, where `releasable` is `overlay === RELEASABLE_OVERLAY`, and `RELEASABLE_OVERLAY = 'contact_attempted'` is at `:211`. `ATTEMPT_RECORDED` is defined at `:403-405`.
  - The commit changes `Holds.test.tsx` +7 −0 and this register. It changes nothing in `Holds.tsx` and nothing under `packages/`.
- **Runs**, one per shell call, with the 1-minute load read before each. All ran after the hand's "heavy ok" except the first:
  - **Before the hold, at a load of 4.35, a red that cannot count.** The panel's overlay card was not rendered at all (`{data && overlayHolds && false && (`). Result: `Tests  24 failed | 365 passed (389)`. J6-H13 failed with `AssertionError: expected null to be truthy`, raised inside `withActs`'s wait for `.esccard`, before any assertion of its own ran. That sabotage therefore cannot show the presence assertion's bite. It does show the absence-only J6-H13 already failed when the whole card was missing.
  - **Red, at a load of 4.04.** `OverlayRow` renders nothing inside its card (`  return (` → `  return null && (`). Result: `Tests  24 failed | 365 passed (389)`. J6-H13 fails at its presence assertion: `AssertionError: expected [] to have a length of 1 but got +0` at `src/console/Holds.test.tsx:956:8`, the `.toHaveLength(1)` of `:954-956`. Its absence assertion is never reached. `Holds.tsx` was restored byte for byte (`git diff --quiet HEAD` exit 0).
  - **Green, at a load of 7.11.** `npm --prefix web test`, whole: `Test Files  11 passed (11)`, `Tests  389 passed (389)`, J6-H13 `✓`.
  - **Build, at a load of 6.30.** `npm --prefix web run build`: `✓ 117 modules transformed.`, `✓ built in 115ms`, exit 0. Its ignored `web/dist/` and `web/tsconfig.tsbuildinfo` were removed afterwards.
- **The doors owed:** 5040, 5041 and 5042 over `0b219cdfe..` this note's commit — door 5042 first, on the pin (THE_HANDOFF §4.8b).
- **Revert:** `git revert` of this note's commit undoes the cure and this note together. Round 9 then reverts as its note says. None has been run.

*Round 12 note to entry 32 (provisional), 2026-10-14 — written by maker 4956 under ruling 235 on `claude/j6-recut3-4956`, on `07cbe0da2`, on the hand's decision after round 11's landing package found two settings with one number. Nothing above is edited.*

- **Why.** J6 registered `UNRENDERED_MINUTES = 2` as PS-104 in `exchange/PROVISIONAL_SETTINGS.md` on 2026-10-11. AC-10's round-2 section registers its own PS-104, `SEND_UNKNOWN_SECONDS = 60`, and PS-105, and AC-10 lands before J6 in the hand's queue, so on `main` one number would name two settings. The hand renumbered J6's setting under its numbering authority (ruling 259, class 7, `exchange/RULINGS_2026-10-13.md:7`). The landing texts cite the new number.
- **The number, measured** over the `| PS-N |` rows of `exchange/PROVISIONAL_SETTINGS.md`:
  - `main` at `89416c7b7` holds PS-1 to PS-103, contiguous;
  - AC-10 at `dd03c699c` adds PS-104 and PS-105;
  - STAGING-1 at `fcffe8192`, MB-1 at `db89321a7`, the appeals at `9d049f2f6` and EM-1 at `dc0adf8ee` add none;
  - J6 at `07cbe0da2` added PS-104.
  - The next free number then went to this setting, which reads PS-108 since its 2026-10-27 renumbering.
- **Every change, before → after** (line numbers at `07cbe0da2`). Only the settings file and comments change; no statement and no assertion moves:
  - `exchange/PROVISIONAL_SETTINGS.md:201`, the row's ID: `| PS-104 |` → the then-next id, read as `| PS-108 |` since 2026-10-27;
  - `:203`, the round-2 correction: "PS-104's row above" and "PS-104 is no longer typed", each moved to the then-next id; since 2026-10-27 they read "PS-108's row above" and "PS-108 is no longer typed";
  - `:205`, the round-3 correction: "PS-104's row" and "outside PS-104's clock", each moved to the then-next id; since 2026-10-27 they read "PS-108's row" and "outside PS-108's clock";
  - after `:207`, one dated line appended saying why, with its blank line (+2);
  - six comments, PS-104 → the then-next id (PS-108 since 2026-10-27): `packages/spine/console/holds.py:289`, `packages/spine/tests/test_overlay_release.py:1347`, `packages/spine/triage/handoff.py:891`, `packages/spine/triage/release.py:140`, and `web/src/console/Holds.tsx:183` and `:497`.
  - The section's heading names no number and is unchanged. This register's earlier lines that name PS-104 for this setting (`:963`, `:1169`, `:1229`, `:1235`) stay as written; they mean the setting now numbered PS-108.
- **No red, said plainly.** No test asserts the number. The one test line that names it, `test_overlay_release.py:1347`, is a comment, so the change reds nothing and no witness is added.
- **Runs**, on the working tree that is this commit's except this note, one per shell call, each after reading the 1-minute load:
  - `npm --prefix web test`, at a load of 4.12: `Test Files  11 passed (11)`, `Tests  389 passed (389)`;
  - `test_overlay_release`, at a load of 6.06: `Ran 33 tests in 1109.076s`, `OK`;
  - `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`; the map names no setting.
- **The doors owed:** doors 5040 and 5041 over `07cbe0da2..` this commit, with the landing package's resolution of `packages/spine/triage/handoff.py` on its stand-in, before any banner door.
- **Revert:** `git revert` of this commit puts PS-104 back at the eleven places and drops this note and the dated line. None has been run.

*Re-cut note, 2026-10-25T23:28:24Z, after entry 32 (provisional, J6): onto EM-1's re-cut, branch claude/j6-recut-6474, by maker 6474 (Claude Opus 5.5, under ruling 235; appended, the lines above stand).*

- **The method:** the net change of `ef62f2a2f` over `dc0adf8ee` (54 commits, no merges, 11 paths) applied three-way onto `2a20100d9` with `dc0adf8ee` as the explicit merge base (`git merge-tree --write-tree --merge-base dc0adf8ee 2a20100d9 ef62f2a2f`: four paths in conflict), as one single-parent commit, `7533defd5`. J6's 54 commits stay on `claude/j6-recut3-4956`. `7533defd5` and `671c451f5` were made by maker 6452 on `claude/j6-recut-6452` and are carried on this branch by sha.
- **The four resolutions, each constructed, none merged by hand:**
  - this register and `exchange/PROVISIONAL_SETTINGS.md`: each is the base's whole text with J6's appended text after it;
  - `ARCHITECTURE_MAP.md`: regenerated by `tools/archmap.py`;
  - `packages/spine/triage/handoff.py`: composed to the bytes doors 5040 and 5041 read in round 10, sha256 `e09b151f7f7db6e0bb9f2d76f2da90705a32c065ea563eea49ca6bfa7055b476` at `7533defd5`; then `671c451f5` makes door 5040's round-10 A1 and A2 corrections, comment and docstring text only.
- **PS-108 (renumbered 2026-10-27; this line first measured the setting under its earlier id):** the settings file then held PS-1 to the setting's id over its `| PS-N` rows, contiguous, with no duplicate, the setting directly after PS-105, so no renumbering was owed then; on the branch as built on 2026-10-27 it holds PS-1 to PS-105 and then PS-108, with no duplicate, and PS-108 is J6's.
- **What the branch carries:** EM-1's re-cut commits `feeac099a`, `e965c3fc1` and `2a20100d9` lie beneath J6's on this branch, over `main` `7d9185ace`, so landing this branch lands both, and J6 cannot land without them. The round-3 line "J6 lands only after EM-1" stands as dated history.
- **Line numbers above:** each file:line in the notes above is of the commit that note names. On this branch the lines of this entry sit 1491 lower than on J6's own branch: this register has 954 lines at `dc0adf8ee` and 2445 at `2a20100d9`.
- **The doors:** door 5040 read J6's range `07cbe0da2..ef62f2a2f` at head `ef62f2a2f` (`DOOR-J6-a-r10-5040.md:3`, `:16`) and the `handoff.py` composition, sha256 `e09b151f7f7db6e0bb9f2d76f2da90705a32c065ea563eea49ca6bfa7055b476`, on a copy of a stand-in main whose head it gives (`:21`, `:72`, `:96`). Door 5041 read the same range at head `ef62f2a2f` and the same composition on that stand-in (`DOOR-J6-b-r10-5041.md:3`, `:10-11`, `:13`, `:72`). Door 5042 read the same range at head `ef62f2a2f`, in its design lane (`DOOR-J6-c-r10-5042.md:3`, `:13`, `:19`). Banner door 5133 read the hand's landing package for J6, with J6's worktree at head `ef62f2a2f` (`DOOR-J6-banner-r4-5133.md:3`, `:12`); this branch does not carry that package. New in this re-cut: `7533defd5`'s three-way application onto `2a20100d9` with its four constructed resolutions, `671c451f5`'s two corrections, and this note.
- **Where the door reports are:** in the hand's record folder, `exchange/session-2026-10-11-claude/journeys/`, not on `main` (no J6 file there at `7d9185ace`). They land through the records lane, not through this branch.
- **The entry number:** this note types none and renumbers no heading (ruling 286, `exchange/RULINGS_2026-10-14.md:31`).
- **The revert:** on this branch, `git revert` of this note's commit, then of `671c451f5`, then of `7533defd5`. EM-1's own revert sentences at the base's `:2431` and `:2445` apply only after those three. A squash landing of this branch reverts as its one landing commit.
- This note moves no checker, gate, workflow or instrument, and no setting.

*Re-cut addendum, 2026-10-26T06:03:23Z, after the re-cut note above: branch claude/j6-recut-6491, by maker 6491 (Claude Opus 5.5, under ruling 235; appended, the lines above stand). This branch carries the note above and its commits by sha.*

- **Re-worded in place, before landing, under ruling 241 at `exchange/RULINGS_2026-10-11.md:29`:** the commit beneath this addendum changes 54 lines of J6's own text, each on its own line, in comments, docstrings and record prose only: this register 7 (lines 2447, 2490, 2551, 2655, 2734, 2948 and 2970), `exchange/PROVISIONAL_SETTINGS.md` 3 (lines 204, 206 and 210), `packages/spine/api/console_api.py` 1, `packages/spine/console/holds.py` 4, `packages/spine/escalation.py` 2, `packages/spine/tests/test_overlay_release.py` 18, `packages/spine/triage/handoff.py` 5, `packages/spine/triage/release.py` 7, `web/src/console/Holds.test.tsx` 1 and `web/src/console/Holds.tsx` 6. Each of those Python files has the same AST, docstrings stripped, as before; each of the two TSX files prints the same through the TypeScript printer with comments removed. That commit changed neither the setting's id (PS-108 since 2026-10-27) nor its value `UNRENDERED_MINUTES = 2` nor where it lives. J6's own branch, `claude/j6-recut3-4956` at `ef62f2a2f`, keeps all 54 lines as first written.
- **The note's resolutions, read against this head:** its first resolution and its `handoff.py` sha256 (`e09b151f7f7db6e0bb9f2d76f2da90705a32c065ea563eea49ca6bfa7055b476`) are statements about `7533defd5`. Here this register and the settings file each still begin with the base's whole text, and J6's text after it differs from `ef62f2a2f`'s at the lines listed above; `handoff.py` has sha256 `1a50b2ea0974b8dd433a0cd02c7f8546cdf7e7b91524d7131f2f37f6fc6bc1e0`, with the same AST, docstrings stripped, as that composition.
- **Two landing-order lines:** lines 2715 and 2727 of this register each state the landing order of J6's own earlier rounds. Both are dated history: this branch lands EM-1's re-cut and J6 together. The note above names line 2715 only.
- **Commit ids:** of the commit ids in this entry, `7d9185ace`, `89416c7b7`, `a2eed0dfb` and `f05c1bc6b` are in `main`'s history. Every other one is outside it, and a squash landing leaves it outside. Five of those, `feeac099a`, `e965c3fc1`, `2a20100d9`, `7533defd5` and `671c451f5`, are on no `origin` branch as last fetched; each of the rest is on at least one.
- **The revert:** on this branch, newest first: this addendum's commit, the commit beneath it, then the order the note gives. On `main` this unit is one landing commit. By these two files' own rule, its reversal keeps the lines this unit appends to them (append-only at line 1 of each, `exchange/CHECKER_CHANGES.md:1` and `exchange/PROVISIONAL_SETTINGS.md:1`) and is recorded as a later dated entry pointing back (`exchange/CHECKER_CHANGES.md:3`).
- **Where the reports are:** the note's bullet on this (line 3036) ends with a destination that no command at this commit can show. At this commit no J6 door report is on `main` or on this branch.
- This addendum moves no checker, gate, workflow or instrument, and no setting's value.

*Cure note, 2026-10-27T19:29:07Z, after the re-cut addendum above: appended by the maker of this cure under ruling 235 (exchange/RULINGS_2026-10-11.md:5); the lines above stand. It types no entry number and renumbers no heading, as ruling 286 (exchange/RULINGS_2026-10-14.md:31) has it. Line numbers below are this register's and the named files' at the tip of the branch this note was written on.*

- **Files left out:** this landing does not include `evidence/doors/em1-texted-end-2026-10-01/` (`BYPASS-4802.md`, `DOOR-4801.md`, `PLAN-DOOR-4741-errata-1-recheck.md`, `PLAN-DOOR-4741-v2-recheck.md`, `PLAN-DOOR-4741.md` and `README.md`) or `evidence/makers/em1-texted-end-2026-10-01/` (`MAKER-4765-commit-B.md`, `MAKER-4765.md`, `MAKER-4788.md`, `PLAN-INV-4728-v2-errata-1.md`, `PLAN-INV-4728-v2.md`, `PLAN-INV-4728.md` and `README.md`), 13 files in all. Eleven of them are door, maker and plan reports: ruling 279 (`exchange/RULINGS_2026-10-14.md:9`) keeps reports apart from a code diff, and ruling 287 (`exchange/RULINGS_2026-10-14.md:33`) allows a report to be edited only where it is homed, so none of the eleven was re-worded. The other two are the folders' `README.md` files; each is the index of the reports beside it, and each leaves whole with the reports it indexes. Under ruling 241 (`exchange/RULINGS_2026-10-11.md:29`) as well, for 10 of the 13: each screened alone, those 10 held 71 rows of text matching the rulings and founder texts.
- **Lines above that cite them:** 2202, 2220, 2221, 2224, 2227, 2231, 2247, 2248, 2250, 2253, 2254, 2274, 2277 and 2278 name these files by path, or by file name and line. Read on `main`, each of those lines names a report that this landing does not include, and line 2202's statement that the reports sit in the branch is not true of this landing.
- **Re-worded in place, line for line, under ruling 241 (cited above):** each line keeps its place, so no file's line count moved. This register: 2230, 2242, 2255, 2257, 2272, 2342, 2348, 2356, 2395, 2396, 2435, 2454, 2455, 2645, 2655, 2728, 2761 and 3043. `packages/spine/api/console_api.py`: 154, 155, 1029, 1030, 1157, 1158 and 1161. `packages/spine/console/holds.py`: 267 and 284. `packages/spine/tests/test_human_act_actor.py`: 167. `packages/spine/tests/test_overlay_release.py`: 242, 615, 650 to 653, 792, 993, 994, 1160, 1161 and 1914. `packages/spine/triage/release.py`: 32, 33, 34, 187 and 269. `web/src/console/Holds.test.tsx`: 564 (the describe title) and 752. `web/src/console/Holds.tsx`: 104, 107, 170, 178, 181, 398, 482 and 483. Line 2435 of this register also no longer types the 40-hex id it gave for the tree of door 5192's frozen composition: when this cure measured it, that id named no object in this repository, and the line now names that tree by the line of door 5192's round-2 report that records it, keeping every other fact and citation. `ARCHITECTURE_MAP.md` line 832 was regenerated by `tools/archmap.py` from the new first docstring line at `release.py:187`.
- **The two proofs:** against the commit beneath this cure's re-wording, each touched Python file has the same AST with docstrings stripped, and `Holds.tsx` prints the same through the TypeScript printer with comments removed; `Holds.test.tsx` differs there by one token, the describe title's string literal on line 564.
- **What the re-wording leaves for a reader:** line 2342 no longer quotes ruling 267's operative clause, so line 2396's account of that line is true of the round it records, not of this tip. Lines 2645 and 2761 now describe the string argument of the assertion they list instead of copying it. The struck quotations at `release.py:269`, `Holds.tsx:482-483`, `Holds.test.tsx:752` and the quoted row sentence at `test_overlay_release.py:1914` are re-worded, so none of them is an earlier text word for word.
- **The setting's number:** J6's setting is PS-108, renumbered from PS-106 in 27 places on 20 lines: this register's 3009, 3011, 3012, 3013, 3015, 3016, 3032 and 3043; `exchange/PROVISIONAL_SETTINGS.md` 210, 212, 214 and 218; `packages/spine/console/holds.py` 289; `packages/spine/triage/handoff.py` 891; `packages/spine/triage/release.py` 140; `packages/spine/tests/test_overlay_release.py` 1161, 1188 and 1347; `web/src/console/Holds.tsx` 183 and 497. That includes the two dated notes above that speak of the setting (lines 3009 to 3016, and the re-cut note's line 3032) and the re-cut addendum's line 3043. What those notes say about the setting was true of their rounds under its earlier number; where a sentence would have misstated the number its round used, it was re-worded to hold. Lines above that name this setting as PS-104 or PS-106 mean the setting now numbered PS-108. Its value, `UNRENDERED_MINUTES = 2`, and where it lives are unchanged.
- **The rebuild:** on the branch this cure was built on, EM-1's third commit and J6's five commits were rebuilt with identical trees, and only EM-1's third message changed, in one line. Where the lines above name one of those six commits (`2a20100d9`, `7533defd5` and `671c451f5`, at lines 3027, 3031, 3033, 3034, 3035, 3038, 3044 and 3046), they name the doored original, which carries the same tree. None of these commits enters `main`'s history, because `main` receives this stack as one commit.
- **Every revert sentence above, read on `main`:** 27 lines of this entry's addition mention a revert. Five of them (2223, 2224, 2225, 2251 and 2710) report or describe a revert and give no order. The other 22 give a revert order over commits of the branches they were written on: 21 of them (2232, 2257, 2281, 2338, 2377, 2390, 2429, 2431, 2445, 2458, 2656, 2716, 2773, 2836, 2880, 2926, 2951, 2978, 2999, 3023 and 3038) as a literal `git revert`, and line 3047 in words, naming each commit by its place on its branch. Those commits are not in `main`'s history, so on `main` none of those orders applies as written. Lines 3038 and 3047 already say that a squash landing reverts as its one landing commit; read on `main`, that covers the whole stack, EM-1 and J6 together, and it is the only revert path there, under the append-only rule that line 3047 cites. Line 3023's order is not expected to apply cleanly on the branch either, an expectation not tested here, because the lines it would restore now read PS-108.
- **Listings marked verbatim:** 13 of the 217 lines marked `+` in this entry's verbatim listings (2585, 2595, 2635, 2637, 2645, 2649, 2650, 2698, 2700, 2704, 2770, 2803 and 2807) do not occur in the tip's test sources; the same 13 did not occur at the commit beneath this cure's re-wording, so this cure added none. Each records its own round's assertion; why each one later left the source was not traced here.
- This note moves no checker, gate, workflow or instrument, and no setting's value.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "32a (provisional) · 2026-10-12" to this note, lands as entry 41.*

## 34 (provisional, web-cure) · 2026-10-25 — the report page's render seal: the doored three-path cure carried byte for byte, its witness and coverage, and a bounded wait on each seal attempt (rulings 64, 89, 72 and 235)

*Written by the maker in its own branch under ruling 235 (`exchange/RULINGS_2026-10-11.md:5`); unlanded when written. The number is provisional: entry numbers are assigned as units land, in the order they land (ruling 286 (`exchange/RULINGS_2026-10-14.md:31`)). On its branch the unit's commits sit on main `7d9185acef112b0da5b3123350f9de6e9428066c`, oldest first: this entry is written in the fourth, and later commits re-word lines of it, add lines at its end, change the test lines those added lines name, or add the landing's manifest. The ids of commits 1, 2 and 3 below, the commit that this unit's row in exchange/PROVISIONAL_SETTINGS.md names (commit 3), and commit 1's after-blobs of `web/src/ReportPage.tsx` and `web/src/ReportPage.test.tsx`, which later commits replace, are that branch's: the landing puts none of the branch's commits into main's history, where the whole unit is the one commit that lands it. The doors that judge the whole unit are named in its landing record.*

- **The original refusal, its heading verbatim** (door 5199): "[P1] The qualified full web run exits 1 with an unhandled rejection. The final package cannot receive my SAFE signature."
- **Commit 1, `1990902932f60bab3115bd344fbc7a4d3870dbc9`: the doored patch, byte for byte.** The three-path patch with sha256 `ad143011050c158d9ed2bbaa8e16ffaab05e1d348762fc147305b6d814502726` (14,867 bytes). After-blobs: `web/src/ReportPage.tsx` `31991be1964725bf119d9500e01b3bbf21dc8590`, `web/src/ReportPage.test.tsx` `2461808ac12f946e409244d118a635b0e00cf98d`, `web/src/a11y.test.tsx` `9c45e705ac5a0e6c9bedec223aacd2d513ba7ae3`.
  - The product catches every seal failure: a rejection, a non-2xx answer, unparseable JSON, and an acknowledgment without `sealed === true` or without a boolean `already_sealed`. The sentence "Redirecting you to people is a step we record, not an exit." waits for a confirmed seal.
  - `a11y.test.tsx`'s `afterEach` runs `cleanup()` before `vi.restoreAllMocks()`, and its admitted W1b case waits for its one seal call.
- **Commit 2, `b038c1abfad85f7f9d2d5e807d125e3cd9c5137b`: the witness and coverage** (`web/src/ReportPage.test.tsx` only). The counts in this bullet are as round 1 of this unit's build measured them, on a commit with this commit's tree.
  - *Door 5199's failure, contained.* Through the production router and the real form, the seal rejects with the native `TypeError` for a relative URL. The test asserts that no unhandled rejection reaches the process (a listener added in the test and removed in `finally`), that the 911 guidance shows, and that no sentence claiming a record shows. Its fetch is a plain function, not a vi spy, because `@vitest/spy` attaches handlers to every promise a spy returns. Red on main's `ReportPage.tsx` in 10 of 10 runs, red under sabotage S1 (the `catch` re-throws), green on the cure in 10 of 10 runs.
  - *Repeated failed retries:* the failure words and an enabled retry return after a failed retry, and the third attempt records. Red under S2 (a failed retry stays `retrying`).
  - *A non-boolean `already_sealed`* is unconfirmed. Red under S3c (that `typeof` check removed). Rows for `null` and a JSON string stayed green under their sabotages (S3a, S3b), because the `in` operator then throws inside the same `try`; they were dropped.
- **Commit 3, `6849e7b7eba3e22cda15b6663a4eaa69b0cf0b26`: the bounded seal wait.** In `web/src/ReportPage.tsx`, `confirmRender` gives each attempt its own `AbortController` and a timer of `SEAL_WAIT_MS` (10,000 ms) armed before the fetch. The signal goes to `fetch`; the timer stays armed through `response.json()`; `finally` clears it on every path. The abort lands in the existing `catch` under its existing guard, so the attempt ends in the existing failed state: the existing failure words, an enabled retry and the DRAFT mark, under the existing receipt condition (R201). The retry button calls the same function. Unmounting aborts nothing. No member-facing sentence is added.
  - Witnesses (`web/src/ReportPage.test.tsx`; only `setTimeout` and `clearTimeout` faked; each hanging stub settles only when its signal aborts, rejecting with the signal's reason). Every count below was measured in single-file vitest processes on Node v26.0.0:
    - *(a) A seal that never answers:* nothing at 9,999 ms; at 10,000 ms the signal is aborted and the failure words, an enabled retry and the DRAFT mark show, with no sentence that claims a record; a retry answered as a repeat seal then records. Red on the previous commit's product in 10 of 10 runs, each at the assertion that the failure words show at 10,000 ms; green at this commit in 10 of 10 runs. Red under S-V (the value 9,999 ms), at the assertion that nothing shows at 9,999 ms.
    - *(b) Headers arrive, the body never does:* the failure words at 10,000 ms. Red under S-B (the timer cleared once headers arrive).
    - *(c) A retry whose own bound elapses:* an enabled retry returns at the retry's 10,000 ms. Red under S-R (the bound armed only on a first attempt).
    - *(d) No live bound after a confirmed or a rejected attempt:* after 10,000 ms more, the attempt's signal is not aborted and the page is unchanged. Red under S-L (the timer not cleared in `finally`).
    - *(e) Unmounting does not abort:* under StrictMode the first attempt is not failed at 9,999 ms, the signal is not aborted at unmount, and the bound still aborts it at 10,000 ms. Red under S-U (an abort added to the effect's cleanup).
    - The whole file passed 10 of 10 runs at this commit. Each sabotage was applied uncommitted and restored, with `git diff --quiet` printing 0 after each.
  - **Changed assertions, verbatim** (`web/src/ReportPage.test.tsx`; commit 3 changes no other pre-existing test line and removes no other `expect` line):
    - the expectation, which fails once the request carries a signal: `expect(admitted.seals()[0][1]).toEqual({ method: 'POST' })` → `expect(admitted.seals()[0][1]).toEqual({ method: 'POST', signal: expect.any(AbortSignal) })`. The old line was measured red against this commit's product and the new one green.
    - the helper's signature: `async function send(seal: () => Promise<Response>, queued = false,` → `async function send(seal: (init?: RequestInit) => Promise<Response>, queued = false,`
    - the helper's fetch stub: `const read = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input) => {` → `const read = vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {`
    - the helper's seal call: `if (input === sealPath) return seal()` → `if (input === sealPath) return seal(init)`
- **What the witnesses do not prove.** Round 1 of this unit's build probed the faithful lifecycle interleaving: its precondition held in 2 of 20 runs on main's product and 1 of 20 on the cure, so it is not committed, and the race stays UNPROVEN as a deterministic event. The bound's witnesses use stubs that follow the Fetch standard's abort steps; no real network has been timed.
- **Doors on the patch, each within its own scope (commit 1's three-path change only):** door 5208, ordinary, report sha256 `cb637dac7f1437e781637c2bc4aafbbfefcb82c26c078f63e9767aa73d80fee6`; door 5209, bypass, report sha256 `4fb794d834893b4ce3ee7d050f924490a142b54fc429a5d9c2e484c98c2e503b`. Both record the precise lifecycle race as UNPROVEN.
- **Incident and withdrawal records, by unit number and sha256; none of their conclusions is adopted here:** 5199 `9b1b297987437b13d540178b2ec36bf17918547ba3e6c4f5a122f78a3bbe5e7d`; 5204 `4c79b0ad6cb42036a5e2217fbbf19c6f61251d0cd6f9514508af1a556e19c362`; 5206 `a16ac871da97bb34a96870c0d8b69805a235f3ed91ebb2cfd0bcc00fa9b48c09`; 5207 `f6a1282017dd0165895c37f2661593df645bb4aa8e4c3cfd6e032cf0f0712c72`.
- **The setting.** `SEAL_WAIT_MS` is provisional, a setting made under ruling 72 (`exchange/RULINGS_2026-09-24.md:425`); the commit that writes this entry appends its row to exchange/PROVISIONAL_SETTINGS.md.
- **Limits.** Receiptless admissions get no recovery words (R201). Leaving the page cannot guarantee the seal. The server's retry cadence and floor-4 clock for `contact_attempted` are owed (`packages/spine/api/app.py:531-538` at main). A confirmed seal neither authenticates its caller nor proves that a human saw the page. Local runs used Node v26.0.0; CI pins Node 22 (`.github/workflows/ai-code-gates.yml:125-129`).
- **Member words** (rulings 147 and 201 (`exchange/RULINGS_2026-09-30.md:174` and `:470`)): commit 1 adds three sentences, each shown with the DRAFT mark and only with a nonempty fictional-campus receipt; commits 2 and 3 add none.
- **Checker change** (rulings 64 and 89 (`exchange/RULINGS_2026-09-24.md:78` and `:989`)): two test files change, `web/src/ReportPage.test.tsx` and `web/src/a11y.test.tsx`; commit 3's changed pre-existing lines are listed above, and commit 1's are the doored patch's; no skip, only, todo, timeout, selection, threshold, configuration, dependency or global error suppression is added.
- **Revert.** One reviewed PR restores the three web paths' product and test behaviour together (`web/src/ReportPage.tsx`, `web/src/ReportPage.test.tsx`, `web/src/a11y.test.tsx`), reconciled against then-current main and disclosing what the restored behaviour loses: failed seals go silent again and a hanging seal waits without end. It preserves every record and appends a dated rollback note. The setting is retired by a new appended row pointing back to its row, never by deletion. No revert has been run.
- **Digest.** The founder's after-the-fact digest naming this unit is owed.
- **A later commit: the report page's witnesses wait for the seal post they count** (`web/src/ReportPage.test.tsx` and this entry only). It changes `web/src/ReportPage.test.tsx:21`, `web/src/ReportPage.test.tsx:201`, `web/src/ReportPage.test.tsx:214`, `web/src/ReportPage.test.tsx:305` and the block `web/src/ReportPage.test.tsx:352-359`; every other line of that file stays byte for byte, and the file keeps its 439 lines. In this entry it re-words one clause of the opening note, so that the note also names a commit of this kind, and adds these lines at the entry's end.
  - **Why.** The page posts its render seal from its render effect, which can run after the 911 heading is on the page, and the test helper returns as soon as it finds that heading. Two rows counted the post right after the helper returned, a moment the product does not promise: the row that ignores an unmounted render confirmation failed at its count on the unchanged product, and the rows that withhold the new unseated words failed at theirs under a correct product that makes its one post a task later (counts below). Each of those counts now waits for the post it counts. Row (a)'s check that its listener caught no unhandled rejection now follows the row's retry instead of preceding it.
  - **Changed lines, verbatim** (before → after):
    - `web/src/ReportPage.test.tsx:201`: `expect(view.seals()).toHaveLength(1)` → `await waitFor(() => expect(view.seals()).toHaveLength(1))`; the `act` flush on the line before it stays.
    - `web/src/ReportPage.test.tsx:214`: `expect(old.seals()).toHaveLength(1)` → `await waitFor(() => expect(old.seals()).toHaveLength(1))`, in both cases of that row.
    - `web/src/ReportPage.test.tsx:352-359`: row (a)'s `expect(rejections).toEqual([])` keeps its text and moves from the first line of this block to its last, after the retry click, the wait for the recorded words and the checks on the second attempt; the seven lines it passes each move up one line, unchanged.
    - `web/src/ReportPage.test.tsx:21`, a comment: `// a dependency. The listener only observes; vitest's own detection stays on.` → `// a dependency. While a test's listener is on, vitest reports no unhandled rejection; the test asserts on what it caught.` The old second sentence was false: the installed vitest 4.1.10 skips its own report of an unhandled rejection while any other listener for that event is installed.
    - `web/src/ReportPage.test.tsx:305`, a comment: `// removed with the fake clock, and every advance here is explicit.` → `// removed with the fake clock; until then, each failed findBy check advances the fake clock 50 ms.` The old clause was false: while the test-local `jest` stand-in exists, the installed `@testing-library/dom` 10.4.1 advances the fake clock by its 50 ms interval after each failed check of a `findBy` query or a `waitFor`.
  - **What the checker-change bullet above leaves unsaid.** Each per-test `unhandledRejection` listener in `web/src/ReportPage.test.tsx` (in the row that contains the native seal failure, and in row (a)) makes vitest's own unhandled-rejection report stand aside while it is installed, so each such row asserts on what its listener captured.
  - **Counts**, each measured in single-file vitest processes on Node v26.0.0, with the product unchanged unless a probe is named:
    - on the previous commit's test file: 1 of 100 whole-file runs red, at `web/src/ReportPage.test.tsx:214`; under a product that makes its one post a task later (each mounted card still posts once, and an unmount cancels a post not yet made), the four rows of the two changed counts red in 20 of 20 runs, at `web/src/ReportPage.test.tsx:214` in all 20 and at `web/src/ReportPage.test.tsx:201` in 7; with an unhandled rejection made in row (a) right after its retry click, 3 of 3 runs green with the row alone and 3 of 3 with the whole file (vitest reported nothing), and with the same rejection made after the row removes its listener, 1 of 1 run red.
    - on this commit's test file: 0 of 100 whole-file runs red; under the same one-task-later product, 0 of 20 runs of the four rows red; under a product whose render effect posts nothing, 5 of 5 runs of the four rows red, at both waits; with the rejection made right after row (a)'s retry click, 10 of 10 runs red with the row alone and 10 of 10 with the whole file, at row (a)'s moved check; with the rejection made after the row removes its listener, 1 of 1 run red.
  - **What it does not add.** No product byte and no member sentence; `web/src/a11y.test.tsx` and exchange/PROVISIONAL_SETTINGS.md are unchanged; no skip, only, todo, selection, threshold, configuration or dependency. The waits use Testing Library's default options, so no timeout value is written.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "34 (provisional, web-cure) · 2026-10-25" to this note, lands as entry 42.*

## 40 (provisional, engine-followup-2) · 2026-11-01 — the landing engine reads, carries and counts a save marking withheld spans and compares its header with its row, guards the records log entry before writing it, and refuses a report named not carried that a carried row would carry (rulings 279, 286, 287 and 320)

*Entered by the maker on this unit's own branch. The heading's number is provisional: the landing generates it (ruling 286). Ruling 320 is cited from main once the record that numbers it has landed, before this unit lands.*

- **The records log entry:** `write.append_entry` runs `carry.guard` over each records entry, the attribution address set aside, before the entry is appended to session/HANDOFF_LOG.md; a hit refuses with a kind, never a value, and the log is left as it was.
- **A save marking withheld spans:** `carry.report` reads a save by its two header lines and an empty line. It reads the header's writer's role, number and unit and compares the role and the number with the row: the role must be the kind the file name gives (door, maker or investigator) and the number the agent the heading or the file name gives, so a save filed under another writer, or under the CI door's row, which names no agent, refuses. It keeps the count of spans withheld and the writer's original report's sha256, and takes the heading from the first non-empty line after the header. A line 1 or line 2 that opens either header form without matching it whole, a count of 0 or one that is not the number of markers below the header, a marker in a file with no such header, and a marker outside its fixed form (its count 0, zero-led or holding any digit other than ASCII 0-9, its noun not agreeing, or any other words in it) each refuse, naming the file only. A marker shape is found after the text's format characters (Unicode category Cf) are removed and NFKC is applied (`carry.marker_shapes`), while the marker itself is read on the raw text, so a look-alike written with a format character (a zero-width space, say) inside its words or with full-width brackets or digits refuses: in a save as not the marker's form, in any other file as an undisclosed substitution. The guard is unchanged: the marker's fixed words hold no shape the guard refuses, its count is read like any other digits, and everything the guard refuses elsewhere it refuses inside a save. A carried save's header cites ruling 320, so `carry.lanes` refuses one on a main whose rulings files head no ruling 320 (rule 36), before any text is generated or any file carried: by its own call, and for a save in a records lane of two reports or more also by the README of the part `carry.lanes` sizes with it.
- **The README rows and the texts:** each README row gives a save's count of spans withheld and its writer's original report's sha256 (16 hex), read from its header. A README whose rows hold a save says in its head that a save's last two cells are read from its header, the count checked to equal the number of markers in the file and the sha256 as the header states it; a README with none keeps the head it had. The column for the hand's file before `<HOME>` keeps its meaning under a name that says so, and the rule paragraph names the two originals apart. The README's ruling-320 sentence describes a file whose first two lines, or whose two lines after ruling 287's header line and an empty line, are a save's header, so a save that is also `<HOME>`-redacted is among the files it describes; it says that the row gives the count and the writer's original report's sha256 as the header states them, restates what the header's first line states, and says that the engine never compares a save with its original. `texts.substitution_sentence` stands beside the redaction sentence at each of its sites, over the same population: the code message's records paragraph and the code entry count both lanes, each records entry and records message its own part. It names ruling 320 with its line only where its population holds a save, and with none it names no ruling; the law list carries ruling 320 exactly when a text names it. Where its population holds a save, the substitution sentence counts the saves and the spans they withhold, says, as each save's header states, that each span was replaced by a marker naming how many characters it replaced, the header giving the count and the writer's original report's sha256, says that the engine never compares a save with its original, and says that a marker in a quoted heading or last line stands where a span was withheld. Three sentences that say what a carried file holds (the lane counts' closing sentence, the first sentence of a records README's opening paragraph, and each README's sentence on where its files were read) end, where their population holds a save, with a clause saying, as the header states, that each span the header counts was replaced by a marker naming how many characters it replaced, and that the engine never compares a save with its original; that clause gives no count and no digest. Where a README's rows hold a save, its rule paragraph's sentence on the report's own words excepts a save's markers. When a heading the banner quotes (a REFUSED report's heading or a B heading), read before the 240-character cut, holds a marker, the banner says once that a marker in a quoted heading stands where a span was withheld, so a cut inside a marker keeps that sentence; with none, the banner adds no sentence on markers.
- **A report named not carried:** `checks.inputs` refuses, before any text is generated and naming the file only, a carried row named twice and a report named not carried that shares a carried row's file name in any directory, since a carried file lands under its file name alone.
- **Witnesses added:** `test_a_disclosed_substitution_save_is_read_by_its_header_and_carried_through_dry_and_records`; `test_a_save_whose_header_its_markers_or_its_bytes_disagree_refuses_naming_the_file_only`, whose cases include a header with no empty line 3, each noun disagreeing with its count, a count holding a non-ASCII digit, and look-alike markers (a zero-width space inside the first word, full-width brackets) in a save and in an ordinary report; `test_a_save_whose_header_names_another_writer_than_its_row_refuses_naming_the_file_only`; `test_a_save_carried_on_a_main_that_heads_no_ruling_320_refuses`, which asserts that no text was generated and no code-lane file carried before the refusal, for a save in the records lane, for a save as the code lane's final maker and for a records lane whose only report is a save, the last two being cases that only `carry.lanes`' own call refuses that early (a save as the signing door's report, read only at `run`, sits in no records part either and is not among its cases); `test_the_saves_and_their_withheld_spans_are_counted_true_at_every_site_over_every_population`, which asserts the attributed words at every site, the README head with a save and without one, and the README's ruling-320 sentence, its clause on the header's first line included, over every population holding a save and over a save that is also `<HOME>`-redacted; `test_the_banner_says_what_a_marker_is_exactly_when_a_quotation_it_carries_holds_one`, a heading whose 240-character cut falls inside a marker among its cases; `test_a_records_entry_the_guard_refuses_is_never_written_to_the_log`, which calls `write.append_entry` directly; and `test_a_report_named_not_carried_and_carried_at_once_refuses_before_any_text`.
- **Witnesses strengthened:** `test_dry_then_run_then_records_lands_the_fixture_staged_and_every_text_generated` refuses a records entry the guard flags and leaves the log unchanged; `test_every_carried_refusal_the_texts_name_is_retold_or_quoted_where_they_say_so` asserts each writer's kind word in the message and the banner; `test_a_CI_form_B_heading_whose_words_wrap_before_its_full_stop_is_quoted_joined` holds words that wrap twice before the full stop, retold with `NO_B`; `test_a_ruling_named_only_in_a_quoted_heading_is_not_claimed_as_listed` holds a carried maker's report whose heading names a ruling no engine word cites; `every_text`, which `test_every_generated_text_copies_no_ruling_in_its_own_words` screens, renders the new sentences over populations with and without saves, a README with a save's row, the README of a part whose save is also `<HOME>`-redacted, the banner quoting a marker in a REFUSED report's heading, in a B heading and in a heading whose 240-character cut falls inside it, and a save's header as carried, with and without ruling 287's line. The fixture's rulings file heads ruling 320.
- **The checker moves:** only the engine's own test module moves, `packages/spine/tests/test_landing_engine.py`; tests are added and strengthened, and none is removed or skipped.
- **What it does not do:** it writes no save: the save tool is outside the repository. It never compares a save with its original. Its look-alike check removes format characters and applies NFKC only: other confusables (letters of other scripts, invisible characters outside that category) stay ordinary text. It changes no landed manifest, no landed record and no checker outside the engine's own module, and it does not change the tree's person-data pattern. Texts generated on the earlier engine differ from what this one generates, so a package dried before this lands is dried again.
- **Revert:** a reviewed reversal PR that restores the engine's files under `tools/landing/`, the catalogue map and the test module together, keeping this entry and its landing note.
- **Left for the landing:** this entry's number alone, which the landing generates (ruling 286).

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "40 (provisional, engine-followup-2) · 2026-11-01" to this note, lands as entry 43.*

## 40 (provisional; the landing note numbers it) · 2026-11-02 — the member-surface floor reads the page vite builds as well as the source page, and two web witnesses: W-TEL (every emergency number on a member surface `web/` serves is a tel: link) and the front door's carried FrontDoor files (FD-1 re-cut, web; rulings 64, 89, 123 and 235)

*Written by maker 7051 on branch `claude/fd1-recut-7048` under ruling 235; unlanded when written. The number is provisional: other unlanded units also hold 40, and the landing renumbers. That branch sits on the web cure's head `9088116b4`. Its commits this entry names (`d5bc39d68`, `fb107ec23`, `4284e02f9`, `8cf9df258` and `06acc92ca`) keep those ids on that branch alone: landing-prep maker 7197 made each of them again over a later main, and the landing puts none of them into main's history. Its first commit, `d5bc39d68` (made by stopped maker 7048), carries the reviewed front-door web change of `92198a659`, including that head's floor checker (blob `4a8b24b0`); that head's own register entry is not carried, so this entry describes the whole change from main's checker (blob `3ac52d9a`) to this branch's (blob `16e03f32`). Every figure below was measured by maker 7051 on 2026-11-02, except the clauses landing-prep makers 7226 and 7235 added on 2026-11-05 to the pins, the checker's limits and the doors, and each such clause says who measured it; "here" means `fb107ec23`, the commit before this one on that branch.*

- **The checker's change:** the file is `packages/spine/tests/test_member_surface_floor.py`; it grew from 306 to 658 lines, sha256 `6b5fbd62dc8c13b4…` → `44b617e5842fc1dd…` (`git diff --numstat 3ac52d9a 16e03f32`: `363 11`). Against the reviewed front-door head's checker (sha256 `4bc06a6c9dddbcb2…`): `87 4`. By AST, against main's checker: no function removed; added `_assert_the_always_line`, `_body`, `_served_blocks` and the test `test_the_BUILT_page_serves_the_reviewed_header_before_the_root`; changed `test_the_ROOT_ROUTE_itself_renders_the_standing_line` and `test_the_router_covers_the_UNMATCHED_and_CRASHED_paths` (each now requires `<SafetyFrame` and calls `_assert_the_always_line`) and the docstring of `_renders_unconditionally` (its code is unchanged). Against the front-door head's checker: added `_served_blocks` and the new test, changed `_assert_the_always_line`, nothing removed. Test methods 4 → 5; assertions (`self.assert*` calls plus bare `assert`, counted over the AST) 14 on main → 31 at the front-door head → 42 here.
- **The two pins, which this landing first binds:** `_INDEX_SHA256 = 945636a10c8c7889…` over `web/index.html` (1,742 bytes, blob `2bfb69ff`) and `_MAIN_SHA256 = 8f20baeda094060f…` over `web/src/main.tsx` (647 bytes, blob `77970fb9`). At this unit's base `8d58c293a` the checker (blob `3ac52d9a`) binds neither page, and each page there differs from these bytes (blobs `fcbec629` and `f63e5ba3`), as door 7217 measured: so against that base these digests are first bindings and replace none. The comparison maker 7051 measured is another one: both files match the reviewed front-door head's bytes, so against that head no re-pin was needed. Door 7217 read door 4919's reports for the review of record of these bytes, which they give as a Codex product door and door 4851 for the lines of `web/index.html` and an earlier front-door door for `web/src/main.tsx`; door 7217 did not open those reports. A later re-pin of either page owes what ruling 123 asks, beyond the ruling 64 review the floor's comment names (`packages/spine/tests/test_member_surface_floor.py:87`): an ordinary door signing the changed file, and a second door charged with that one question, whether the digest binds bytes no door reviewed or weakens the checker, its answer written.
- **The built-page read (new):** the new test builds `web/` with `node web/node_modules/vite/bin/vite.js build web --outDir <fresh temporary directory> --emptyOutDir`, never into `web/dist`, and reads the built `index.html`. It refuses a built page whose standing header is missing, doubled or unclosed, that has no `<div id="root"` block, whose header comes after the root, whose header lacks `href="tel:911"` or `href="tel:555-0199"`, or whose header or root block differs by a byte from the source page's. No `node` on PATH, no `web/node_modules/vite` or a failed build fails the test (each measured here), as does a build over 600 s (the code's timeout, not exercised); it has no skip. Wall time of the module on macOS 3.14, measured while another test run shared the host: 7.29 s with this test, 0.94 s without it. Two concurrent runs both passed and left no change in the tree's status. CI's oracle job installs Node 22 and runs `npm ci` in `web/` before the oracle (ai-code-gates.yml, lines 67 to 74).
- **One source tooth added:** the served header must hold `href="tel:555-0199"`, beside the existing `href="tel:911"` tooth.
- **Why:** the module's own comment named the gap: a `transformIndexHtml` plugin or `build.rollupOptions.input` in `web/vite.config.ts` could change the served page without touching the pinned file (door 4919, A1 and A2), and nothing in the gate read the built page.
- **The refusals, recorded first:** this branch's checker laid over the web cure's tree (overlay sha256 `44b617e5842fc1dd…`) gives `Ran 5 tests` / `FAILED (failures=3)` on macOS 3.14 and on 3.12: the new test with `0 != 1 : the built page has no standing header (or two)`, and the root-route and failure-path tests with `0 != 1 : the served page has no standing header (or two)`. At `fb107ec23` it gives `Ran 5 tests` / `OK` on both. A `transformIndexHtml` plugin in `web/vite.config.ts` that strips the header from the build only is refused by the new test alone: `FAILED (failures=1)`.
- **Maker 7051's own sabotage run, not a door (the door ruling 123 asks of this change is in the Doors line below):** for each refusal of main's checker, one sabotage on the web cure's tree that main's checker refuses was also applied at `fb107ec23`, where this checker refuses it: `SafetyLine.tsx` deleted; `SafetyLine.tsx` without 911; the root route rendering no line; a route parented to another route; the unmatched path and the crashed path each rendering a bare page.
- **The earlier front-door refusal classes, rebuilt at `fb107ec23`:** door 4856's P3 (`hidden` on the header's line), door 4879's C1, C1b, C2 and C2b, door 4893's Y1 and Y1b, door 4906's Z0, Z0s, Z1, Z2, Z3, Z4 and Z5, and door 4917's Zc6 and Zc7: this checker refuses every one: the page pin refuses each page edit (with the built read as well for C1, C1b, Y1, Y1b and the Z cases), and the mode rule refuses Zc6 and Zc7.
- **The web witnesses:** W-TEL (`web/src/a11y.test.tsx`) walks the DOM of the served `index.html`, the member routes (`/`, `/emergency-help`, an unknown path, the router's default error component) and fourteen report-page states, and fails on a 911 or 555-01xx number outside an `a[href="tel:<that number>"]`, on a `tel:` link whose text shows another number, or on a number shown fewer times than its measured count. Red first: laid over the web cure's tree (overlay sha256 `2abd7ccbb377cf0b…`, with the carried `FrontDoor.fixture.tsx`, sha256 `65a31574b4f10c03…`, which another test in the file imports), `Tests  18 failed`, each an assertion failure: seventeen surfaces name their bare (surface, number) rows, and the served page, which the web cure serves with no number, names the three it lacks; at `fb107ec23`, `18 passed`. The FrontDoor files are carried from the front-door head, with three edits here: W-RW done asserts the admitted banner the web cure renders (the doored receipt wording is left out); a test picks the help page's back link by name; the fixture's seal reply has the server's `sealed`/`already_sealed` shape.
- **What the checker still cannot do:** the built-page test reads the floor's own build, by the command above, and production's command is `npm run build`, another command. The built read compares the header and the root block only, so a plugin that changes the built `<head>`, adds a script or adds markup outside those two blocks passes it; hiding by layout or cascade (`opacity:0`, `color:transparent`, an off-screen box) and a mode branch spelled other than `import.meta.env` or `process.env.NODE_ENV` still reach no gate, as the module's comments say. Door 7217, reading `f00b54b4e`, drove three more cases these words had not named, each passing a green floor and a green web suite: M4, a plugin's module `transform` that appends a header removal to the module of `web/src/main.tsx` (the pin on `main.tsx` binds the source, not the bundle); M5, a plugin that strips the header when the output folder ends in `dist`, which tells the floor's output folder from production's; and M6, a build script in `web/package.json` naming a second config that strips it, `web/vite.config.ts` unmoved. Door 7217 read no such change in `web/vite.config.ts` or `web/package.json` at `f00b54b4e`, and the prep commit that writes this sentence leaves both files' blobs (`74fc8729`, `38bc557f`) as they were. The module's own comment names a narrower list and stays as doored. A real-browser run of the built page inside the gate is the upgrade; for M4 and M5 door 7217 also names a read of what production's own command writes, and for M6 one assertion on the build script.
- **Known red at this head, not the checker's:** five web tests that allow one page mark per page (ruling 147's mark) (`ReportPage.test.tsx`'s first test and `a11y.test.tsx`'s MB-1 W1 and W1b) fail, because the front door's standing header carries that mark and MB-1's receipt link carries another. They fail the same way at `d5bc39d68`, before any change of this maker's; this entry leaves them for the hand.
- **Revert:** a reviewed pull request takes back the code, reconciled against then-current main, and discloses what the reversal loses: the header in the first bytes and the tap-to-call links. It restores the floor checker the web cure's tree holds (`packages/spine/tests/test_member_surface_floor.py`) together with every `web/` path the unit changes: the product (`web/index.html`, `web/src/SafetyLine.tsx`, `web/src/main.tsx`, `web/src/router.tsx`, `web/src/EmergencyHelp.tsx` and `web/src/ReportPage.tsx`), its configuration (`web/vitest.config.ts` and `web/.gitignore`) and its witnesses (`web/src/ReportPage.test.tsx`, `web/src/a11y.test.tsx` and the six `web/src/FrontDoor.*` files the unit adds, which that pull request removes). The checker cannot be reverted alone, because that earlier checker is red on this `web/` (measured here: `FAILED (failures=2)`, its root-route and failure-path tests looking for `<SafetyLine`), and `web/` cannot be reverted alone, because this checker is red on the web cure's tree (the refusals above). This entry, its landing note and every append-only line stay, with a later dated entry pointing back to this one.
- **Doors:** on the doored code head `06acc92ca`, precheck 7067 and two fresh full-scope doors, 7073 (ordinary) and 7074 (bypass under ruling 64(b)), each ended SAFE. Door 7217 then read a later head, the landing prep's `f00b54b4e`, under ruling 123's charge for the checker change, and ended SAFE, answering NO on both halves of that charge: its answer rests on the ten blobs its A3 lists, which the prep commit that writes this line holds, and not on a commit id. On `f00b54b4e` signing door 7214 ended REFUSED, on this line's earlier wording, which named that vantage when no door of it had run on this lineage's head; and precheck 7202 ended REFUSED by its red rule on one row, the web suite, as the landing's own texts say in full. On `78fd281ee` signing door 7232 ended REFUSED, on the landing description's clause on where focus lands after a send. The door that signs is named in the landing's own texts, not here.
- **Digest:** the next digest after the landing.

*Round 2 (maker 7056), 2026-11-02 (UTC), appended to entry 40 under ruling 235 on the same branch; unlanded when written. In this paragraph "here" means `8cf9df258`, the commit before the one that adds these lines on that branch, and "round 1's head" means `4284e02f9`. Every figure in the bullets under this note was measured by maker 7056; the dated note after them is another writer's.*

- **The five known reds above are cured here.** MB-1's receipt link (`ReceiptLink` in `web/src/ReportPage.tsx`) no longer draws its own ruling-147 page mark; its sentence, its ruling-69 sentence mark and its link are unchanged. On each of W-TEL's eighteen surfaces in vitest, and in each of seven states driven in a real browser against the built page, the page now shows one page mark, the standing header's. The whole web suite here: `Test Files  17 passed (17)`, `Tests  470 passed (470)`.
- **MB-1's W1 and W1b, re-derived in `web/src/a11y.test.tsx` (old → new):**
  - W1 with a receipt: `expect(marks()).toBe(1)` → the same count of one, plus one mark inside the banner, none inside `<main>` and none inside `#report-status`.
  - W1 with no receipt: `expect(marks()).toBe(0)` → one mark on the page, one inside the banner, none inside `<main>` and none inside `#report-status`; the test's name now says the page keeps its one mark.
  - W1b with a receipt: `expect(marks()).toBe(1)` → the same count of one, plus one inside the banner and none inside `<main>`.
  - W1b, queued with no receipt: `expect(marks()).toBe(0)` → one mark on the page, one inside the banner, none inside `<main>`; the name changed the same way.
  - The two no-receipt counts move from 0 to 1 because the header's mark is now on every page `web/` serves. Each of the four tests still refuses a second mark.
- **`web/src/ReportPage.test.tsx`, the contest test, re-derived:** its check that the status region holds the page mark now checks the banner (`screen.getByRole('banner')`). Its next check, exactly one page mark in the whole body, and its ruling-69 sentence-mark check are unchanged, and its two-line comment now names the standing header.
- **W-MARK (new, `web/src/a11y.test.tsx`):** on each of W-TEL's eighteen surfaces, the text outside script and style holds the page mark exactly once, and that one sits inside a `<header>`. Red first: laid over round 1's head (overlay sha256 `e9b2272b23e20341…`), `Tests  11 failed | 58 passed (69)`. The eleven are W-MARK on the nine surfaces that show her receipt link, each failing with `expected { total: 2, inHeader: 1 } to deeply equal { total: 1, inHeader: 1 }`, and W1 and W1b with a receipt, each failing with `expected 2 to be 1`. Here, all eighteen W-MARK cases pass. Two sabotages here, each in a throwaway tree and each restored as proven by sha256: putting the receipt link's mark back turns W-MARK red on those nine surfaces and W1 and W1b with a receipt red (`Tests  11 failed | 58 passed (69)`); deleting the frame header's mark in `web/src/SafetyLine.tsx` turns W-MARK red on the seventeen surfaces other than the served page, and the four MB-1 tests red (`Tests  21 failed | 48 passed (69)`).
- **W-TEL's comment, corrected:** two of its sentences, written in round 1, were false. The first now says that the doored front-door head (`92198a659`) left eight such rows bare, which a count over that commit's non-test member sources gives. The second now names the fourteen report-page states listed in `SURFACES`, where it had claimed every state the page renders. No W-TEL assertion changed, and its eighteen cases pass here.
- **The posture guard, read:** at here, `web/src/ReportPage.tsx` reads `elevateSafetyLine` only where it decides whether to show the guidance, OR'd with `responseElevated` and `guidanceFocused`. The reply that sets the latch also sets `responseElevated` to true, and no line sets it back. So the guard `&& !responseLatch.current` on the posture read changes nothing shown while the latch holds: removing it alone here leaves `Tests  470 passed (470)`. It is kept as carried. Removing `setResponseElevated(true)` instead turns `FrontDoor.test.tsx`'s FD-C test of a returned true red (`Tests  1 failed | 469 passed (470)`), on its three checks that the completed status shows the guidance and both numbers.
- **Revert of round 2:** the reviewed pull request above takes it back with the rest of the unit; it does not go back alone, since the five tests above were red at round 1's head. The product line and its witnesses revert together: reverting the product line alone leaves W-MARK and W1 red.

*Landing-prep maker 7226, 2026-11-05 (UTC), appended to this entry on branch `claude/fd1-prep-7226`; unlanded when written. Four places outside this entry say something this unit makes untrue. Door 7214 named them reading `f00b54b4e`; maker 7226 re-read each at this unit's base `8d58c293a` and at `f00b54b4e`, and every line number below is of that base unless it says otherwise. This unit edits none of these sentences. A correction of each is owed, and its owner is the hand, the orchestrator of this campaign, which dispatches these units and lands them. If another unit edits those files or corrects those sentences first, the cites below still name the base's bytes, and this note says nothing of what stands after that.*

- **`packages/spine/api/app.py:430-433`:** the comment on `safety_line_elevated` says the web surface does not read that field and that the `Result` type in `web/src/ReportPage.tsx` omits it. This unit's `web/src/ReportPage.tsx` declares the field (line 31 of blob `8da2024c`) and reads it (line 129), setting the latch from it.
- **`web/src/router.tsx`, lines 87 to 92 at the base, 54 to 59 in this unit's blob `255fa4f7`, a doored path whose bytes stay:** the comment calls the root component what renders the standing safety line. In this unit the standing line is the served header in `web/index.html`, and the root component renders `SafetyFrame`, which draws no line while that header is on the page.
- **`web/src/console/ConsoleShell.tsx:743-751` and `design/console/DESIGN.md:631-632`:** each says the root route renders `<SafetyLine />` at `router.tsx:51, 66`, and that this is the safety line. This unit's `web/src/router.tsx` holds no `<SafetyLine` element; the same frame stands there.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "40 (provisional; the landing note numbers it) · 2026-11-02" to this note, lands as entry 44.*

## 42 (provisional, GS-1+EM-2 re-cut) · 2026-11-03 — the named replay re-binds journey 1 to EM-2's words on the SMS reserved words, merged over the words EM-1 landed on the distress half (rulings 64, 123, 127, 194, 235 and 286)

*Written by the maker inside the unit's branch, under ruling 123 (`exchange/RULINGS_2026-09-30.md:15`), ruling 194 (`exchange/RULINGS_2026-09-30.md:444`) and ruling 235 (`exchange/RULINGS_2026-10-11.md:5`). The number in the heading is provisional; the landing note numbers it (ruling 286, `exchange/RULINGS_2026-10-14.md:31`).*

- **What moved:** one digest in `tools/stranger_sources.json`, the one for `packages/spine/tests/test_journey_1_member_reports.py`: `242f9825a3b384fc…` on `main`, `e798f7120fa1ebb2…` here (first 16 characters; the contract's own line holds the whole value, the sha256 of journey 1 as this unit carries it). Compared key by key with `main`'s contract, `reviewed_base`, the six `required_ids` and the other thirteen digests are equal.
- **Why:** this unit holds and pages a text made of reserved words (ruling 127, `exchange/RULINGS_2026-09-30.md:43`). Journey 1's docstring told its reader that such a text got the redirect and no hold. EM-2's correction strikes that clause and says what happens now. EM-1's words on the distress half of the same docstring are already on `main` and stand: git merged the two without a conflict, and against `main` the file differs in one hunk of that one bullet, 7 lines in for 2 out. It is words only: with docstrings blanked its AST equals `main`'s, and both sides hold 123 assert calls. `check_source` in `tools/stranger.py` binds these bytes, so a change of words alone moves the contract; that is a change to a checking instrument (ruling 64, `exchange/RULINGS_2026-09-24.md:78`).
- **The refusal, recorded first,** on a commit of this unit's branch, not of `main`: the one that carries journey 1's new words with `main`'s digest, directly beneath the re-binding. There `check_source(root=…)` raised `Refused` with `source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py` at 2026-11-03T15:02:43Z (`date -u`). `test_stranger`, started at 2026-11-03T15:17:49Z, printed `Ran 34 tests in 2.612s` and `FAILED (errors=44)`, and each of the 44 errors is that same refusal. With the digest moved, over planted roots holding the 14 bound files (2026-11-03T15:22:00Z to 15:22:01Z): `main`'s contract refuses the same way, this unit's contract gives `PASS, bound files 14`, and this unit's contract with one byte of journey 1 changed refuses the same way.
- **Ruling 123's five conditions, each as the requirement it is:**
  1. An ordinary door signs journey 1's bytes by sha256 (`e798f7120fa1ebb2…`). This is owed by this round's ordinary door; this entry does not claim it.
  2. A second door answers its one question with a written NO. This is owed by this round's second door; this entry does not claim it.
  3. One digest per changed bound file: one, above.
  4. The refusal recorded first: above.
  5. A register entry with a revert path: this entry, and the revert below.
- **The witness added:** W-RW-END, one new method on `TextedEmergencyEndsByANamedHumansOwnAttempt` in `packages/spine/tests/test_overlay_release.py`. It posts one reserved word and nothing else to the webhook and follows that card to the end ruling 126 (`exchange/RULINGS_2026-09-30.md:37`) lays down, then has the published verifier read the export. Every test method that stood on `main` keeps its bytes.
- **Revert:** a reviewed reversal pull request restores, against then-current main, the five product files, the four test files, `tools/stranger_sources.json` and the map's lines as this unit's base holds them, so GS-1's two stem lists, the hold and the page for a texted reserved word, the witnesses, journey 1's words and this digest go back together. It preserves this entry and its landing note, every carried report and its README, all `fix_plan.md` banner history and `session/HANDOFF_LOG.md` session-log history, and appends its own dated entry pointing back here.
- **Ceiling:** EM-1 with J6 is on `main`, and this digest is taken over the merge. Any later unit that changes journey 1 moves this digest again and owes its own re-binding. This landing also widens what reaches the ceiling named at `packages/spine/appeal.py:145-151` (lines as this unit's base holds them): for as long as a bare engaged card has no end by a named human's own confirmation, an un-anchored appeal is born as that card, with the 911 reply and a page, when its words hit GS-1's two stem lists, or hit one of main's own multi-word terms only because this landing lets the space inside a term match any run of whitespace; the base gave those words a plain card a seat could close; the subTest group `incumbent_whitespace` of `GS1SelectedPhraseDeltaTest.test_preserved_detection_controls` and the subTest class `v1.6` of `IntakeSliceTest.test_the_GRAVE_PHRASES_reach_the_floor_and_the_GATED_words_do_not`, both in `test_intake.py`, fail by assertion when that whitespace match is withdrawn from main's own terms.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "42 (provisional, GS-1+EM-2 re-cut) · 2026-11-03" to this note, lands as entry 45.*

## 45 (provisional; the landing note numbers it) · 2026-11-09 — the landing engine's ledger form gives its copy a git index of its own, so `test_capability_ledger` reads the copied tree (ledger-form; rulings 64, 278 and 286)

- **What now passes that could not (the disclosure first):** a landing that stages `exchange/CAPABILITY_LEDGER.md`, with `test_capability_ledger` green on its merged tree, now passes the engine's ledger check. Before this change that module ran in a copy with no git index, so its own listing of the tracked files exited with an error there, and its fail-closed rules refused every such landing, even one that changed nothing else. At this unit's base `2f2f1ef9f` (2026-11-05), no manifest under `tools/landing/manifests/` holds the ledger's file name, in any case, and no commit there changes the ledger after the commit that added `tools/landing/merged.py`; so this change alters no verdict the engine gave a landed unit.
- **What changed:** `tools/landing/merged.py`'s `ledger`. The loop that copies the files the clone's index names, less the walled names, into a temporary directory is unchanged; after it, and before the module runs, `git init -q` and `git add -A -f` run in that copy, so the copy's own index lists what was copied. `-f` keeps an ignore rule, the tree's or the host's, from narrowing that list. The lines reading `WALLED` in `ledger` and the wall pattern in `tools/landing/__init__.py` are unchanged.
- **Witnesses:** `test_the_ledger_form_copies_the_tracked_tree_with_an_index_of_its_own_and_writes_nothing_in_the_clone`, in which a stand-in module in a small fictional clone reads its copy's `git ls-files -z` and finds exactly the clone's index less the walled name (the force-added ignored file in, the untracked file out), the clone's index bytes, HEAD and status are unchanged after, and the real module then runs over this checkout; and `test_a_red_or_a_testless_ledger_module_refuses_at_the_form`, in which a failing module and a module with no test each refuse, carrying the run's last line. The first is red over the base's `merged.py`, by that file's own refusal; the second passes there too, and turns red when the form's refusal is removed.
- **The checker moves:** only the engine's test module, `packages/spine/tests/test_landing_engine.py`, which gains the two tests above, their fixture helper and a stand-in module; no test is removed or skipped. The catalogue map's row H32 names both tests, and the map's count line moves its two witness figures by that one row and says so in a sentence at its end.
- **Ceilings, measured and not fixed:**
  - The copy is made by `shutil.copyfile`, so an executable file lands in the copy without its executable bit and the copy's index records it as an ordinary file; the module lists names only.
- **What it does not do:** it changes no rule of `test_capability_ledger`, which reads the copy as before, and no other check of the engine; it runs no git command in the clone that it did not run before, in an environment without `GIT_DIR` or `GIT_INDEX_FILE`; and this unit's own landing does not stage the ledger, so its own dry never runs the form: the two witnesses above, and a dry of a unit that stages the ledger, are what exercise it.
- **Revert:** a reviewed reversal pull request takes back the code: it restores the base's `ledger` in `tools/landing/merged.py`, removes the two witnesses with their helper and stand-in, and restores catalogue row H32 and the count line, all together. This entry, its landing note and every append-only line stay, with a later dated entry pointing back to this one. After it, the ledger check again runs the module in a copy with no git index.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "45 (provisional; the landing note numbers it) · 2026-11-09" to this note, lands as entry 46.*

## 42 (provisional, WP0 re-cut) · 2026-11-03 — the ledger test's rule 25, a row deferred by his word to a named later phase, pinned in `FOUNDER_DEFERRED` (empty) and recorded; the ledger's dated corrections and G-A14-b's split (rulings 283, 199, 64, 123, 235 and 286)

*Entered by the maker on this unit's own branch, as rulings 123 (`exchange/RULINGS_2026-09-30.md:15-19`) and 235 (`exchange/RULINGS_2026-10-11.md:5`) provide. The heading's number is provisional: the landing generates the landed number, under ruling 286 (`exchange/RULINGS_2026-10-14.md:31`).*

- **What changed (the ledger test, `packages/spine/tests/test_capability_ledger.py`):**
  - No assertion, `LIES` entry, `PLANTED` entry or rule is removed or loosened. `WAITS_FOUNDER`, `PHASE_ONE`, `LATER_PHASE_CLASSES`, `UNSETTLED`, `HEDGED`, `SUPERSEDED_ONTO_RED`, `IDS_PINNED` and rule 17's refusal of SCOPE-PHASE-n on `G-` rows are unchanged. `LIES` holds 107 entries before and 118 after; `PLANTED` holds 11 before and after.
  - One line changes, a comment, so that the ponytail list of pinned sets names the new pin. Before:
    - `#: \`HEDGED\`, \`SUPERSEDED_ONTO_RED\` and \`IDS_PINNED\` only shrink or widen by an`

    After:
    - `#: \`HEDGED\`, \`SUPERSEDED_ONTO_RED\`, \`FOUNDER_DEFERRED\` and \`IDS_PINNED\` only`
    - `#: shrink or widen by an`
  - Every other line is added:
    - `DEFERRED = re.compile(r"DEFERRED→([a-z][a-z0-9]*(?:-[a-z0-9]+)*)")`, matched with `fullmatch`;
    - `FOUNDER_DEFERRED: dict[str, tuple[str, str, str]] = {}`, each entry (the named phase, the tracked record of his word, the ruling's number). It is empty;
    - in `_check_row`, a branch before the closed-vocabulary refusal that refuses `DEFERRED→<phase>` on a row the pin does not name ("is not pinned in `FOUNDER_DEFERRED`"), a phase other than the pin's ("the pin defers it to"), and evidence that does not name the pinned record ("does not name the record of his word"). A second branch refuses any other state that says `DEFERRED` ("is not a deferral's one form"), and a third refuses a pinned row that does not read its deferral ("does not read its deferral");
    - in `check`, a pinned id with no row ("pinned in `FOUNDER_DEFERRED` and has no row");
    - in `counts_block`, the fixed line `state DEFERRED: n`, with the phase stripped as SUPERSEDED's target is;
    - rule 25 in the module's leading comment block, in its enumerated "HOW THE LEDGER CAN LIE";
    - the self-check: one honest deferred fixture row, `G-A9-z` (`DEFERRED→phase-2`, its evidence the tracked `exchange/RULINGS_2026-10-14.md`), so every rendered fixture text now carries that row; a pin planted in memory, `_PLANT_DEFER`, under `@mock.patch.dict(FOUNDER_DEFERRED, _PLANT_DEFER)` on both self-check tests (the `HEDGED` idiom); and eleven `LIES` entries, D1 to D5 and D6a to D6f, each refused by rule 25's own fragment. The honest fixture test is the control: with the pin planted, `check(...)` returns `[]`.
  - A pinned row that does not read its deferral is refused, so the pin and the table move together and a stale pin cannot stand unseen.
- **What changed (the ledger, `exchange/CAPABILITY_LEDGER.md`, and its ids file):** the state vocabulary gains a dated `DEFERRED→phase` bullet, and the counts block is regenerated by the test's own `__main__`, gaining `state DEFERRED: 0`. G-A14-b splits: a new row, G-A14-b2, takes its automated half and reads RED, and its id is appended to `exchange/CAPABILITY_LEDGER_IDS.txt`. So the block's rows go from 212 to 213 and its RED from 62 to 63. No existing row's state moves.
- **The dated passages:** AC-1, AC-3, AC-4, AC-6, AC-7, AC-14, AC-15, G-A3, G-A4-b, G-A4-c, G-A6-b, G-A7-c, G-A14-b, G-A14-d and J-1.distress each gain dated passages after main's words in their `capability` cells (ruling 199, `exchange/RULINGS_2026-09-30.md:466`), and no other cell of those rows moves. AC-1's and J-1.distress's newest passages answer what landings since made false; J-1.distress stays AMBER and names what it still lacks.
- **Why:** ruling 283 (`exchange/RULINGS_2026-10-14.md:21`) counts Phase 1 as met only when each row is GREEN or the founder deferred it, and under the option it adopts each such row reaches him with its reason, in one line, and the later phase it would move to. The test as it stood before this landing could not record that: a state outside GREEN, AMBER, RED, WAITS-FOUNDER, SCOPE-PHASE-n and SUPERSEDED→id is refused, WAITS-FOUNDER is pinned to the map's thirteen F-gated gaps, and SCOPE-PHASE-n is refused on every `ac`, `loop`, `journey` and `refusal` row and every map gap (that file's lines 228-237, 638-640 and 656-666). The corrections keep every original word, and a state move is its own landing on landed evidence (ruling 125, `exchange/RULINGS_2026-09-30.md:27`), so none is made here.
- **Disclosed ceilings:**
  - The pin is empty, so this landing defers no row.
  - No row moves to the new state here. G-I-1g, G-I-3g, G-I-6g, G-A7-d and G-A14-b still read WAITS-FOUNDER. Ruling 298 (`exchange/RULINGS_2026-10-16.md:21-23`): a change that depends on a ruling may cite it only once that ruling's record is on main.
  - The pin's record path is not checked for its `exchange/RULINGS_*.md` form, so any tracked file passes as the record, and its third field, the ruling's number, is not read; a door reads the pin's edit.
  - A supersession onto a deferred row meets rule 19 as written (the heir is neither RED nor superseded). Whether the heir really carries the work is a door's reading, as in ceiling (g).
  - A row that reads `DEFERRED→<phase>` is not held to the checks keyed on other state words. Those are the RED and AMBER rules on its mechanism and witness, and four more: the WAITS-FOUNDER pin, rule 17's refusal, `PHASE_ONE` and the SC-P id's phase (`packages/spine/tests/test_capability_ledger.py:693-708`). With a pin planted in memory, AC-9, SC-standing and SC-P1.dependency-register each pass in that state, where WAITS-FOUNDER or SCOPE-PHASE-2 on them is refused. Every route runs through the pin, so a door reading a pin's edit reads the row's phase standing too. Its mechanism must still import, its witness module must still exist, a measured floor still needs its dated record, and every evidence path is still checked (rule 12).
  - `counts_block`'s bucket and its line differ. Taking the `DEFERRED` bucket out of the state count leaves the module green, because no real or fixture text shows the difference: the self-check renders its typed counts with the same function. Taking out the fixed `state DEFERRED` line turns the real-ledger test red, because the ledger types that line. Before the pin holds any row, the bucket needs its own witness.
  - The 2026-10-11 investigator reports these cells cite, and `35ffbfaad` that added them, are held by the remote branch `codex/libration-phase-1-2026-10-16` and are not in main's history, so a reader checks those digests there.
- **The re-binding (ruling 123):** `tools/stranger_sources.json` holds one digest for `packages/spine/tests/test_capability_ledger.py`, and this unit moves it from `ae3e9fed63a07074`, the file before this landing, to `1e1be74f54a73753b2b630ce74ccb6d38983994073520bf794c6901aee0eecea`, the file this landing brings (whole sha256). Every other field of the contract matches when the two are compared field by field: the top-level keys, the fourteen names under `files`, and the thirteen digests besides this one.
  - Refused before the move: the branch commit that carries the file's final bytes beside the digest of its earlier bytes was checked with a clean tree. There, at 2026-11-03T15:39:57Z (`date -u`), `check_source` raised `Refused`, naming this file as differing from the contract, and at 15:40:00Z `test_stranger` gave `Ran 34 tests in 1.944s` and `FAILED (errors=44)`.
  - After the move, at 15:40:41Z, on planted roots outside the worktree, each with the fourteen files and one contract: the contract as it stood before this landing gives that same refusal over this unit's files; this unit's contract returns, with 14 bound files; with one byte of the file changed, this unit's contract gives that same refusal.
  - What ruling 123 requires, item by item:
    1. Requirement: a signature by an ordinary door over the file's whole sha256, given above.
    2. Requirement: a written answer from a second door to ruling 64(b)'s bypass question (`exchange/RULINGS_2026-09-24.md:105-107`), here including whether this rule can admit a deferral he did not give, and to ruling 123's own question, whether the contract binds bytes no reviewer read or weakens the instrument.
    3. A digest for each changed bound file: one, given above.
    4. The refusal comes before the move: given above.
    5. This entry, with the revert and the digest line below.
- **Revert:** a reviewed reversal pull request, reconciled against then-current main, takes back rule 25 in the test file and that file's digest in `tools/stranger_sources.json`, and drops the `DEFERRED→phase` bullet and the `state DEFERRED: 0` line from the ledger. This entry, its landing note, the dated corrections, G-A14-b2's row and its id line stay, and a later dated entry points back here. The restoring is itself a re-binding, so ruling 123 applies to it. `test_capability_ledger` and `check_source` then pass, as measured on a throwaway squash of this unit's head over its base. The landing is not reverted whole: that would delete this entry and a RED row, and neither the older test nor this one sees the row go.
- **Left for the landing:** this entry's number alone, which the landing generates (ruling 286).
- **Digest:** the next digest after the landing.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "42 (provisional, WP0 re-cut) · 2026-11-03" to this note, lands as entry 47.*

## 44 (provisional, bare-appeal-end) · 2026-11-04 — a bare appeal card ends by a named human's attempt, written down, then the confirmation and the seat's own exit; an un-anchored danger word joins no card whose hold had ended when the door read it (ruling 126's act on a third kind of card, on the founder's word of 2026-11-04; rulings 64, 89 and 235)

*Entered by the maker on this unit's own branch. The heading's number is provisional: the landing generates it (ruling 286).*

- **What changed:** `packages/spine/triage/release.py` gains `bare_appeal`, the one-card twin of pass 1d's report and appeal clauses, and `record_contact_attempt` accepts such a card. `packages/spine/console/holds.py` serves it as `attempt_open`, with no new field. `web/src/console/Holds.tsx` gives its row a sentence, marked as a draft. `packages/spine/appeal.py`'s `_same_words` passes an un-anchored hit over a card that holds no live overlay. The rest is words, in strikes of each file's own form, and witnesses: the class the count below names and `Holds.test.tsx`'s new rows. No route, migration, event literal, closure word or statespec edge is added, and no word list is read by the act.
- **Whose decision:** the founder's. Rulings 126 and 246 each name their own card, so a third kind needed his word. On 2026-11-04 he was asked, and he chose the same act for this card. This entry extends ruling 126's act, which ruling 246 extended to a second kind of card, to a third on that word. Under ruling 298 his word's record reaches main by its own landing, so this entry names it by date and gives it no number. Those of this unit's code comments and docstrings that name an earlier basis were written before that word. This bullet is what the act rests on.
- **Base legs whose meaning moved with no byte changed:**
  - `test_ONLY_a_TEXTED_card_whose_hold_is_LIVE_and_in_THIS_campus_takes_a_HUMANS_ATTEMPT`, leg I2 on (c): still 409, nothing staged; the reason is now that no appeal stands behind that card. Dated in its docstring.
  - `test_W_J6_9_a_card_with_NO_web_report_is_neither_TAKEN_nor_ATTEMPTED_at_any_age`, leg C2 on the report-less card: the same, and its "holds no report" now reads against the sentence that says "and no appeal". Dated in its docstring.
  - `test_W_J6_10_CEILING_an_attempt_before_ANY_beat_is_taken_by_pass_1_as_a_manual_obligation`: pass 1 now takes a third kind of card the same way, witnessed by W-BA-5.
  - `test_appeals.py`'s `test_an_EMERGENCY_appeal_card_is_DISCOVERED_and_PAGED_by_machine`: the page it witnesses now has an end behind it.
  - `test_appeals.py`'s `test_THIRTY_identical_claims_are_THIRTY_appeals_on_ONE_card` and `test_TWO_PEOPLE_s_identical_claims_are_TWO_appeals_on_ONE_card`: both run on calm words, which join as before; the join of a hit now holds only while the hold is live (W-BA-6, W-BA-8).
  - `Holds.test.tsx`'s J6-H4, whose fixture has `attempt_open` false: the fallback sentence it pins now means no report and no appeal, or another channel.
- **Counted by syntax tree, entry 32c's definition, over `test_overlay_release.py`, this unit's own additions, the same on any base it lands on:** it adds 10 test methods, 20 helpers and 104 assertion calls inside test methods, with 54 more in the new class's helpers, 41 of them in `_walk`. No method of its base is removed, and none changes its count. This unit leaves `test_appeals.py` unchanged. No assertion is struck.
- **The ceiling, in plain words:** a card that stays the campus's has no terminal. Released, it stays at `received`, with no organ to move it. No route adds a report to such a card, so it stays there until his word gives it another end. The seat's not-campus is the one exit, never automatic, and its name is wrong for such a matter; the witness walks it because it is what a named human has. No screen offers that exit: `test_journey_2_operator_accepts.py`'s `NO_SCREEN` holds not-campus, so a signed-in seat reaches it by the route alone. On screen the card rests at `received`, released, and the holds panel's calm line says nothing holds it open. An open `handoff_unconfirmed` task makes not-campus refuse after the confirmation until the stale route answers it, as on a web report's card. An unreachable person's card stays live: attempts repeat and seal, the hold stays `contact_attempted`, not-campus refuses, no beat moves it, and only a named human's confirmation releases it. The confirmation and the exit never answer her appeal; a witnessed `appeal.answered` does. On this entry's date no screen lists such a card: the queue reads reports, and neither `GET /api/console/appeals` nor `GET /api/console/emergency-handoffs` has a panel. Its page's row prints the card id as text until the page is acknowledged, and the holds row opens at `?card=` for that id. With no on-call contact there is no page and no row. A hit that read the card before a confirmation committed can still join it, as one that joined a moment earlier does, and the same confirmation ends both. The row's sentence is a draft, and the design round locks it (ruling 147).
- **Revert:** a reviewed reversal pull request takes back the act's third kind, `bare_appeal`, the row's branch and sentence, the `_same_words` clause, the dated words, the new class, `Holds.test.tsx`'s new rows, their notes and the map's line. This entry, its landing note and every append-only line stay, and a later dated entry points back here. A bare card with a sealed attempt keeps that record, since the chain is append-only: such a card goes back to refusing the act, while its confirmation and not-campus still answer.
- **Doors owed:** an ordinary door and a bypass door (rulings 64 and 89), since this is a safety path. CI on the landing is the gate of record.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "44 (provisional, bare-appeal-end) · 2026-11-04" to this note, lands as entry 48.*

## 40 (provisional; the landing note numbers it) · 2026-10-31 — check 6: the T3 trail moves into the repository, append-only and chained, and a governed change brings its row (t3-trail-ledger; stream L)

*Carried by stream L at landing; written by maker 7026. The entry number 40 and its date were filled in by the maker when it wrote the entry into the branch, the number provisional until the landing note numbers it. Where a commit is meant below, it is the squash commit that lands this unit.*

- **What changed:** three new files and one new check. `exchange/T3_TRAIL.md` is the trail: a header, then one row per line, each chained to the row before it by SHA-256, with a genesis row and 31 late rows: the 22 clause (d) of the unit's spec lists, two for the governed file `exchange/RULINGS_2026-10-29.md`, which main took in and added to before this check existed, and seven for later founder acts. `evals/t3_trail.py` is its verifier, standard library only. `evals/check_landing.py` gains check 6, which runs after the five checks ruling 16 named and does three things against the base: the trail's bytes at the base must be a byte-exact prefix of its bytes at the head; the trail may not be deleted; and the chain must verify at the head. A range whose diff touches a governed path must also add at least one row. The governed set is `SEALED` as `tools/session.py` executes at the head (the list check 1 enforces), joined with the base's first plain `SEALED = …` assignment read by `ast`, plus the files clause (c) of the unit's spec names, namely each rulings file at exchange's top level whose name starts RULINGS_ and ends .md, then exchange/STANDING_AUTHORITY.md, exchange/PRESUMED_RULINGS.md, 1_Vision.md and 3_Engineering.md. A range that touches tools/session.py also has `SEALED` read by `ast` at both ends (its first plain assignment, as for the base), and if the two readings list different paths, that change alone touches the governed set, so adding a path to that list or removing one needs a row. On every range, whatever its paths, check 6 refuses, before it reads the trail or loads its verifier, a head whose executed `SEALED` and whose own first plain assignment list different paths, so the paths `SEALED` lists change only through that assignment, within the ceilings below. The check's printed line begins `• T3 trail:`. Every `git diff` in the checker, those of checks 2 and 5 and the two in `run()` included, now carries `--ignore-submodules=none`. `run()` also refuses, before any check runs, a range whose tree at either end lists one path twice. The closing line now reads `all six checks clean`, and the could-not-judge text reads `not all six checks ran`. `packages/spine/tests/test_t3_trail.py` is new; `test_check_landing.py` gains the class `TheTrailCheck`. Four existing benches there that move `AGENTS.md`, or pair with one that does, now carry a trail row, five assertions read `six` for `five`, and the three calls one tripwire names as literal text carry the new flag. The comment above the `checker` job in `.github/workflows/door.yml` now counts the trail's verifier among the repository modules the checker executes.
- **Why:** 3_Engineering.md:2244-2250 requires the T3 trail, entered in the same breath as each on-cliff action, and E17.1's last sentence puts changes to the binding text in the trail the witness reviews. The vault copy has had no agent writer since exchange/RULINGS_2026-09-24.md:293-296 (ruling 68) and :785 (ruling 82). Its last row is dated 2026-08-21, before either ruling. The founder's act of 2026-10-31 that chose this home and this design is recorded as row 20 of the trail. Ruling 16 is why check_landing exists as the program every pull request is checked by; ruling 28 decides each refusal's disposition; rulings 64 and 89 require this entry.
- **The refusal, recorded first:** the witnesses of `TheTrailCheck`, run with the base's `evals/check_landing.py` in their benches, fail: the base checker passes a governed change with no row, an edited or dropped past row, a deleted trail and a broken chain. The verifier's witnesses fail at the base, where `evals/t3_trail.py` does not exist, and each of five sabotage copies of the verifier (no predecessor check, no sequence check, no capture-order check, no founder-null check, a lenient decode) turns one named witness red. The verbatim lines are in the maker's report.
- **The re-witness:** at the unit's head, `test_t3_trail` and `test_check_landing` pass. On a scratch commit that adds one line to `1_Vision.md` with no row, check 6 refuses and the program exits 1; the same commit with a valid row passes check 6; and one with a past row edited is refused. A scratch commit that removes a path from `SEALED` with no row is refused by check 6, and the same commit with a row passes it.
- **Who can cause each refusal:** a pull request can cause each of these, so every one exits 1 and none is a could-not-judge: a rewritten or deleted trail, a broken chain, bytes the verifier rejects, a missing `evals/t3_trail.py` or one whose loading raises an `Exception`, an edit of tools/session.py that leaves its `SEALED` something other than a literal list, tuple or set of strings, a head whose executed `SEALED` and first plain assignment list different paths (through tools/session.py or a file it reads; one whose executed list depends on the run's environment is refused on every run where the two differ, and passes that comparison on a run where they agree), an object left in `SEALED` whose iteration raises an `Exception` in check 6, a governed path with no row, a change to which paths `SEALED`'s first plain assignment lists with no row, a head whose tree lists one path twice (`run()` refuses that before any check runs). The ceilings below name the routes measured by which a pull request can end the checker with exit 0 instead, and that is not a closed list. A base whose tree lists a path twice meets the same refusal, by a line naming the base, and that line does not say who wrote that tree: the checker does not judge a range against it, and a human looks. A tree at the base that holds the trail or tools/session.py as a gitlink, or a `SEALED` that cannot be read as a literal, is a literal of another kind or is not defined, is refused as well, over a well-formed head; those lines name a sha, and none says who wrote that tree. Under a UTF-8 locale, bytes that are not UTF-8 are refused before check 6 is reached: the checker's decode of the range's diff raises first, and its catch-all refuses with exit 1. A base with no trail (this unit's own range) has nothing to protect: the head's chain must verify, and a governed path in that range still needs a row.
- **The consequence for every later landing:** from this landing on, every pull request that touches a governed path carries at least one new trail row in its own diff, or check 6 refuses it, within the ceilings below. That includes the rulings records, every re-seal of a sealed path, every change to which paths `SEALED`'s first plain assignment lists, and any edit to `1_Vision.md` or `3_Engineering.md`. Every pull request also keeps the trail's existing bytes as a prefix.
- **Ceilings, disclosed:** check 6 proves that a row was added, not that the row describes the change. The `checker` job executes whichever check_landing.py and t3_trail.py the branch under test carries, so a branch that edits either is judged by its own edit (`.github/workflows/door.yml` names this shape for check_landing.py, and t3_trail.py extends it). One case of it is not a refusal at all: a verifier whose module-level code raises `SystemExit(0)` or calls `os._exit(0)` ends the checker inside `load()` with exit 0 and no check line printed, because `load()` catches `Exception` only, and `load()` runs tools/session.py and packages/spine/pii.py the same way before any check. A second route lies in verifier code that runs later: `raise SystemExit(0)` or `os._exit(0)` as the first statement of the verifier's `verify()` ends the checker when check 6 calls it, again with exit 0 and no check line printed; `SystemExit` passes check 6's `except Exception`, `run()` and `main()`, and `os._exit(0)` ends the process at once without flushing, so with the output on a pipe or in a file not even the range's header line appears, while under `-u` or on a terminal that one line does. A third route lies in what tools/session.py leaves in `SEALED`, whose iteration runs when a check reads it: raising `SystemExit(0)` there, in check 6 as measured, ends the checker the same way, and such an object can also answer each reader differently, so that check 1 sees other paths than check 6's comparison does. Any code a loaded module runs in this process, at load or when a check calls it, can end the checker the same way too, or can raise `CannotRun`, which turns the run into a could-not-judge with exit 0. A head whose objects git cannot read is a could-not-judge with exit 0 as well: a tree deeper than `core.maxTreeDepth`, a corrupt tree, a tree naming a missing blob and a corrupt commit at the head each did that on the local git, run from the base's tree, because `git checkout` of each such head failed first. The last of them reaches `run()`'s first test, whose message says no pull request can cause that, which stands only as far as no such head can arrive. Whether GitHub's receive and actions/checkout let one reach the checker is not measured. Joining the base's first plain assignment to the head's executed `SEALED` means a range cannot shrink the sealed part of the governed set for itself, for a base that itself passed check 6 as a head, where that assignment is the list check 1 enforced on the run that passed it; and since a change to which paths `SEALED`'s first plain assignment lists is itself a governed change, the landing that removes a path from that list carries a row, whether the freed path is then edited in that landing or a later one. A base that did not pass check 6 is read by its first plain assignment alone, so a path it sealed other than through that assignment is not governed by that reading; from this landing on, check 6 refuses any head whose executed `SEALED` differs from its first plain assignment on the run that judges it, so, within the ceilings above, no range check 6 passes carries such a `SEALED` on that run, while a list that differs only in another environment passes where the two agree. The capture date is not compared with any clock. `--ignore-submodules=none` closes this route: without it a gitlink beside a `.gitmodules` that is not valid config made the first `git diff` fail, and so turned the run into a could-not-judge with exit 0, and `ignore = all` in a valid file left a gitlink out of the range's paths. That was measured on the local git, 2.50.1; CI's own run is the leg on CI's git. A tree git's own fsck refuses either fails a local checkout, which on CI would stop the job at its checkout step (by reading door.yml; no run measured it), or checks out. Of those that check out, what the checker enforces is that the tree at neither end of a range lists a path twice, so `<sha>:<path>` and a checkout cannot be handed different entries of one listed name. It enforces no more of readers than that: on the local git a name listed once still read differently where a second name differed only by case, on a case-insensitive checkout, and where an attributes file below the root changed what a fresh checkout wrote. Whether GitHub's receive takes a tree fsck refuses is not measured.
- **No data moves:** no row of any other file is written, moved or deleted.
- **Revert:** before this unit lands there is nothing on main to revert. Once it lands, a reviewed reversal pull request, never a plain `git revert` of the landing commit, takes back together check 6 and this unit's other changes to `evals/check_landing.py`, `evals/t3_trail.py`, `packages/spine/tests/test_t3_trail.py`, this unit's changes to `packages/spine/tests/test_check_landing.py` and the comment in `.github/workflows/door.yml`; `tools/archmap.py` then writes its map, `ARCHITECTURE_MAP.md`, afresh. It keeps every append-only line: the trail's rows, this entry with its landing note, the rest of this register, `fix_plan.md` and the session log. It is recorded as a later dated entry here pointing back (line 3 of this file), which says what of this entry and of the trail's header no longer holds. Never check 6 alone while the trail stands: the verifier's own test would still recompute the chain over the file, but a past row rewritten and chained again passes that test, and it is check 6's prefix test that refuses it. Once check 6 is gone, alone or with the rest, nothing in this repository but the doors keeps a landed row's bytes, and that later entry says so.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "40 (provisional; the landing note numbers it) · 2026-10-31" to this note, lands as entry 49.*

## 42 (provisional; the landing note numbers it) · 2026-11-03 — PG-1 re-cut onto main: the page-delivery word, its two tables and its pins, with journey 2 and the living loop re-bound (rulings 64, 89, 123, 235, 241 and 286; PR-187(1))

*Written by maker 6787 on branch `claude/c-pg1-recut-6787`, off main `9a85cec81`, under ruling 235, and carried by maker 6794 onto `claude/c-pg1-recut-6794` with its first commit's tree unchanged and that commit's message re-worded in one sentence; the freeze cure then went onto `claude/c-pg1-recut-7318`, one commit over that carried state. It takes the place of the PG-1 entry on the earlier branches (numbered 34 there, with its appended 6678 line), which never reached main. The heading's number is provisional: the largest heading number at `9a85cec81` is 39, and the landing generates the landed number under ruling 286. Nothing above this entry is edited.*

- **What changed in the instrument files against `9a85cec81`:**
  - `packages/spine/tests/test_migrations.py` +27 −2: main's `"0133"` key and comment stay as they are; one `ALLOWED_WEAKENINGS` key, `"0134"`, for PG-1's migration, which admits its one DROP CONSTRAINT, with the comment block above it; the ENABLE ALWAYS anchor 112 → 113 and the ENABLE RLS anchor 64 → 66.
  - `db/apply_harness.py` +45 −0: the probe `probe_page_delivery_word()`, added after main's `probe_0133_native_refusal_reaches_triage()`, and called in `main()` after the governed-handoff probe and before the GREEN line.
  - `packages/spine/tests/test_access_matrix.py` +6 −2: the surface total 85 → 87.
  - `packages/spine/tests/test_tenant_coherence.py` +14 −4: the internal RI trigger total 456 → 472, and the governed foreign-key pin 53 → 55.
  - `packages/spine/tests/test_schema_immutability.py` +4 −1: `spine.oncall_roster` joins the census of insert-only tables.
  - `packages/spine/tests/test_living_loop.py` +5 −1: the stop order gains `page_delivery` after `page`.
  - `packages/spine/tests/test_journey_2_operator_accepts.py` +5 −0: the dated bullet on the pager wire, in words alone.
  - `tools/stranger_sources.json` +2 −2: journey 2, `d9a7c75e87c6287c6db87180834c1ffcb448ee3c184b90107fdfe4cc6c1e393f` → `713327076731ff04b1b9273d7f5636d8fb4277e7d0003d66e1a6847bceeffa6b`; the living loop, `8c7f38e6f43d5f871a072d03e4fce41f7de7a0626c70a299b4d32755629f8f77` → `47b70b29aa3ca390ab11b3a7842b9b422bd259dd71f26b532546782940bffef4`. No other key moved; journey 1 keeps main's value.
  - `design/console/DESIGN.md` +2 −2: in §11, the A20 row's derived counts (120 in the map, 94 event literals, 125 words across the six registries, 94 unmapped) and the A35 row's breakdown (85 event literals, FIVE of them reaching a real surface, with PG-1's word named in that clause).
- **Pins, re-measured on this branch's migrations and on main's (the same queries with PG-1's migration left out):** surface total 87 and 85; governed foreign keys 55 and 53; internal RI triggers 472 and 456; ENABLE ALWAYS 113 and 112; ENABLE RLS 66 and 64; insert-only tables 24 and 23.
- **Why:**
  - The card-scope widening: PG-1's migration restates `card_scope` whole from its newest statement (0127) and adds one token, `page.delivery_attempted`, to the card-free list, because a fold-quarantine page has no card and its delivery seal must then carry `scope`. With that token removed, the two blocks compare equal.
  - The word's provenance, as every place in this branch records it. Provenance: the substitute founder settled this under A41, provisionally; the founder may overrule it at any time.
  - The two bound files, under PR-187(1): the living loop's stop-order pin moves because its own failure message asks for it, and journey 2's bullet on the pager wire stops being true at the build, so it is corrected in words alone, in a commit of its own, which is the commit that first wrote this entry.
- **Ruling 123, for journey 2 and the living loop:**
  - 1 and 2: owed afresh by this unit's doors, for both files at the digests above.
  - 3: one digest per changed bound file, from → to, as listed above.
  - 4: the refusals came first. On this re-cut, `check_source()` refused `packages/spine/tests/test_living_loop.py` at 2026-11-03T15:32:36Z and `packages/spine/tests/test_journey_2_operator_accepts.py` at 2026-11-03T15:35:49Z, each on the staged state before its digest moved. The earlier refusals are history: `372352a3eb38d0e0f9aece904628ed19c0b1a50f` for the living loop and `71f43e604618c46a7552f6d5daa77c196b58baac` for journey 2, on the earlier branch.
  - 5: this entry, the revert below and the digest line.
- **The freeze cure:** this organ called the SMS seam under either send-freeze switch. It now reads both, through `send_frozen`, at `_attempt`, the one function that calls the wire, before the intent is written, and once more at the head of each pass, so a hold is named even with nothing due. Under a freeze there is no attempt row, no wire call and no `page.delivery_attempted` seal for the held page, and the pass's result gains `frozen` and `held`. The page row, its `page.sent` seal, its ack clock and its stale seal do not move; a result still settles and a lapsed lease is still declared. A switch thrown once a page has passed its read does not recall that one send; the next page holds. A lift sends nothing itself: the next pass sends what was held, a first try for each page still unanswered and any owed try 2 with try 1's `client_ref`, and that burst is disclosed beside the roster's. The witnesses are W16 to W25 of `packages/spine/tests/test_page_delivery.py`. That a page waits out a freeze was chosen for the founder while he was away, by a stand-in, and his word can undo it. Two questions are left open for him, neither decided here: whether a page should ride a freeze once a real wire exists, and who is woken while sends are stopped, over what channel (`ARCHITECTURE.md` §8.1's kill-switch-state alarm is the designed way).
- **Revert:** a reviewed reversal pull request takes back this unit whole, reconciled against then-current main and saying what the reversal loses: the code (`packages/spine/page_delivery.py`, the roster route, the worker's call), its witnesses, the instrument moves and digests this entry lists, and the map by regeneration, never one of those alone. The schema only goes forward: PG-1's migration stays, and a new migration retires what it added. The setting is retired by a new appended row pointing back to PS-117, never by deletion. This entry, its landing note, every sealed event and every append-only line stay, with a later dated entry pointing back.
- **Digest:** the next digest after the landing.
- **Rulings cited:** 64 at `exchange/RULINGS_2026-09-24.md:78` and 89 at `exchange/RULINGS_2026-09-24.md:989`, on the path an instrument edit takes to main; 123 at `exchange/RULINGS_2026-09-30.md:15`, on re-binding the replay's sources; 235 at `exchange/RULINGS_2026-10-11.md:5`, on who writes this entry; 241 at `exchange/RULINGS_2026-10-11.md:29`, on the re-worded lines carried; 286 at `exchange/RULINGS_2026-10-14.md:31`, on the landed number; PR-187(1) at `exchange/PRESUMED_RULINGS.md:1905-1908`, on the bound-file corrections.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "42 (provisional; the landing note numbers it) · 2026-11-03" to this note, lands as entry 50.*

## 45 (provisional, records-parts) · 2026-11-09 — the landing engine's records form gains a joint part: one records pull request carrying the owed reports of several landed units, under a limit of at most 576,097 bytes, each report at its pin and in its own unit's record (rulings 64, 278, 279, 286 and 290)

*Entered by maker 7255 on this unit's own branch; unlanded when written. The heading's number is provisional: the landing generates it (ruling 286).*

- **What can now reach main that could not:** one records pull request may carry the owed reports of several landed units at once (`python3 -m tools.landing records --joint --manifest A --manifest B …`), so a unit's records may land in a part that no count of its own records-lane parts includes. A joint part's diff is at most `carry.JOINT_LIMIT`, 576,097 bytes, #355's diff, a records part the CI door judged; `--limit` may lower it and never raise it, and it is never above the CI door's cap read from the tree.
- **What holds of a joint part, and what stays as it was:**
  - every carried report is a lane row of a named manifest at its pin's bytes, and each named manifest passes the checks `records` applies to it, by the same code (`__main__.admit`, `__main__.code_landed`): its signing door named, `checks.base_records` with `checks.inputs`, its digest equal to the one its code lane's README carries on main, and its code lane on main at its carried bytes;
  - each report lands at `carry.dest`, in its own unit's evidence directories, beside a README the engine generates there, through `carry.put` and its guards;
  - the part's diff is measured after its last write as `carry.diff_bytes` measures it, and a part over its limit refuses whatever its file count;
  - no carried path falls under the CI door's `MANIFEST_PREFIXES`, read from the tree, and a path that would refuses;
  - a unit named twice, a report whose carried bytes would ride the part twice or already stand anywhere under `evidence/` on main, a report on main at its destination at other bytes, a manifest whose digest or a report whose pin is wrong, a manifest whose code lane did not land, an empty part, another pull request open and a dirty or off-main clone each refuse in the engine's one line;
  - the form prints, for each named unit, its owed reports, which ride the part and which are left, and its READMEs and its message name every report the part carries;
  - one part at a time, on a clean main with no other pull request open;
  - `records --part K` with one `--manifest` refuses, stages and writes as before: the same refusals and the same `admit` checks in the same order.
- **One call that answered before now refuses:** a call of any command naming `--manifest` more than once, which read the last one named before, refuses unless it is `records --joint`, and so does a `--limit` without `--joint`.
- **A dated correction, 2026-11-09:** from this date, a count of a landed unit's records pull requests or records-lane parts, wherever its landed texts give one (its code lane's README, its landing's log entry and banner, a part's README heading), counts the parts of that unit's own records lane only; a joint part carrying that unit's reports says so in a dated sentence of each README it writes for that unit, naming the count its code lane's README gives, and its message repeats it.
- **Witnesses added (class `JointRecordsPart`):** `test_a_joint_part_stages_two_landed_units_owed_reports_at_their_pins_with_readmes_and_texts`; `test_a_manifest_or_report_off_its_landed_digest_or_pin_or_unlanded_refuses`; `test_a_joint_part_over_its_limit_or_a_limit_above_the_constant_or_the_cap_refuses`; `test_a_report_carried_twice_or_an_empty_part_refuses_and_a_landed_report_is_not_owed`; `test_another_pr_open_or_a_dirty_or_off_main_clone_refuses_the_joint_part`; `test_the_joint_form_then_the_one_manifest_form_never_carry_a_report_twice_or_strand_one`; `test_the_one_manifest_form_then_the_joint_form_never_carry_a_report_twice`. Their fixture lands FX-1's and FX-2's code lanes through the engine's own `carry.code_lane`.
- **The checker moves:** of the checkers, only the engine's own test module moves, `packages/spine/tests/test_landing_engine.py`: one class is added at its end, and no existing test is removed, skipped or changed.
- **What it does not witness, and its ceiling:** the CI door's own reading of a joint part, which only CI runs. A joint part's trailers are those of the first unit whose reports it carries (its manifest's session and co-author).
- **Revert:** a reviewed reversal pull request restores `__main__.py`, `carry.py` and `texts.py` under `tools/landing/`, the catalogue map and the engine's test module together; this entry, its landing note, the landed manifest `tools/landing/manifests/records-parts.toml`, every joint part already landed and every append-only line stay, with a later dated entry pointing back to this one.
- **Left for the landing:** this entry's number alone, which the landing generates (ruling 286).

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "45 (provisional, records-parts) · 2026-11-09" to this note, lands as entry 51.*

## 48 (provisional; the landing note numbers it) · 2026-11-10 — the wire gate's done bar lists six items that must hold before real use, the Gate A runway and the activation sheet each point at it, and a witness holds the three (go-live-gate-docs; rulings 64, 235 and 286)

*This unit moves an instrument, so ruling 64 (`exchange/RULINGS_2026-09-24.md:78`) governs it; the entry is written by this unit's maker on its branch, as ruling 235 (`exchange/RULINGS_2026-10-11.md:5`) provides. The heading's number is provisional: the landing generates the landed number, under ruling 286 (`exchange/RULINGS_2026-10-14.md:31`).*

- **What changed:**
  - `packages/spine/tests/test_wire_gate_done_bar.py`, new, stdlib `unittest` with no database and no network. It cuts §4 of `WIRE_GATE_CHECKLIST.md`, from its `## 4 ·` heading to the next `---` line or the end, and asserts four things: that §4 holds items 4a to 4f, each by its label and the words it must carry (`app.py` and `console_api.py`; `dispatch.py` and `lifecycle.py`; `deflection-rendered`; `2b`, `2c`, `confession.py`, `test_confession.py` and `restore_reach.py`; `appeal.py`; `handoff.py`); that the bar's opening sentence names `4a–4f`; that `infra/README.md` and `exchange/ACTIVATION_SHEET.md` each hold exactly one line naming `WIRE_GATE_CHECKLIST.md` and `§4`; and that `infra/README.md` holds exactly one line outside the quoted order naming `WIRE_GATE_CHECKLIST.md` and each of `4a`, `4c` and `4d`.
  - `WIRE_GATE_CHECKLIST.md`, §4 only: the opening sentence's list gains `4a–4f`, and after that paragraph one line names the commit the items' line numbers are of, then the six unchecked items follow. Each item says what must be true before real use, its code path and line at that commit, and the saved report that established it.
  - `infra/README.md`: one line, after the quoted Gate A order and beside its step 7. `exchange/ACTIVATION_SHEET.md`: one line, in its section on what activation is not. Each says that every item of `WIRE_GATE_CHECKLIST.md` §4 must hold before real use, and neither lists the items.
  - `infra/README.md`: one more line, the Gate A line, after the quoted order and beside its step 1, naming items 4a, 4c and 4d of `WIRE_GATE_CHECKLIST.md` as what must be closed before the service answers on a host reachable from outside, unless that host is reachable only from a private network.
  - No test, assertion or check is removed, skipped or loosened.
- **Why:** the done bar is the gate before real use. Its list named §2a–2d, which hold the signature checks as 2b and 2c, and named none of 4a (the console reads), 4b (a notice left `dispatching` past its expiry), 4c (the deflection callback), 4e (the zero-width appeal) or 4f (the emergency handoff on a campus that is not synthetic). 4d (the provider signatures) points at 2b and 2c and adds what a forged STOP, START or inbound text reaches.
- **Disclosed ceilings:**
  - The witness checks that the six items are listed and that the two pointing lines and the Gate A line stand. It does not check that any item is true or met, and it reads no tick: an item passes as `[ ]` or as `[x]`.
  - It reads text, so a reworded item that keeps its label and its words passes, and so does an item whose cited lines no longer say what it says.
  - The items' line numbers are of the commit the bar names, and nothing re-reads them as those files move.
  - A pointing line is any one line naming the file and `§4`, and the Gate A line any one line outside the quote naming the file, `4a`, `4c` and `4d`; the test does not read the rest of either line.
- **Revert:** a reviewed reversal pull request takes back the test module, the six items with the line naming their commit, the `4a–4f` in the opening sentence, the two pointing lines and the Gate A line, all together. This entry, its landing note and every append-only line stay, with a later dated entry pointing back to this one.
- **Left for the landing:** this entry's number alone, which the landing generates (ruling 286).
- **Digest:** the next digest after the landing.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "48 (provisional; the landing note numbers it) · 2026-11-10" to this note, lands as entry 52.*

## 40 (provisional, proof-tenant-checkpoint) · 2026-10-31 — the standalone verifier reads export format version 2: a tenant checkpoint covers a campus's card-free events, and a card-scoped bundle's gaps pass only under audit paths into a verified tenant checkpoint; its contract digest moves (rulings 64, 123, 235 and 286)

*Entered by the maker (7625, stream P) on this unit's own branch and amended in place by the round 2 maker (7627), by the round 4 maker (7643, the revert bullet) and by the round 5 maker (7649: requirement 2 below, the revert bullet's verdict on card-scoped bundles, and this clause) before it ever reached main, as rulings 123 (`exchange/RULINGS_2026-09-30.md:15-19`) and 235 provide. The heading's number is provisional: the landing generates the landed number, under ruling 286 (`exchange/RULINGS_2026-10-14.md:31`).*

- **What moved:** the contract file `tools/stranger_sources.json` changes in one value only, the digest it keeps for `verifier/verify_libration_export.py`. Main (029dfb7f1) holds `8efda8b728381e0602aee9b0dbe945efe72a585383ced30d453ef57af5d5f049`; this unit's head holds `1c8239d1a3b5ae5bd95f131460daf6d62a16d4106d24e81c7c12ee66226cc74f`, the file's sha256 as the head carries it, computed twice with equal results (`shasum -a 256` and `stranger_capture.digest`). The digest moved twice on the branch: to `550243e30883438d993b50468108f3cd1899fb31425279a6ed75131bcfef4671` at `43226cade` (round 1), then to the value above (round 2). Every other field of the contract matches main's when the two are compared field by field: the top-level keys, `reviewed_base`, the six `required_ids` in their order, the fourteen names under `files`, and the thirteen digests besides this one.
- **Why:** this unit edits that file twice. Round 1: the verifier reads a declared `format_version`. None is version 1, judged exactly as before. The integer 2 widens layer 5 (COVERAGE) by one route: a card-free event inside the signed range of a tenant checkpoint whose root the tool recomputes from the bundle's own events (leaf `sha256(0x02 ‖ row_hash)`, node `sha256(0x03 ‖ l ‖ r)`, domain-separated from every card tree) and whose token verifies by the TIMESTAMP layer's path. Any other declared version is UNUSABLE, exit 2. Round 2: version 2 gains one route at layer 2 (CHAIN). An event whose predecessor the bundle omits passes only if it carries a `tenant_path`. Every carried path must reach one root, through the tenant domain bytes, from the event's own `row_hash`. A well-formed row must carry that root over a range holding each such event's seq, and its token must verify by the TIMESTAMP layer's path. Each such event must belong to the bundle's first event's tenant. No leaf index or tree size is read. A bundle that carries a path gets a first line beginning `GREEN (SCOPED)`, naming that tenant checkpoint and saying what it does not prove. Version 1, and a version 2 bundle with its version removed, never get the route. Main's producer writes card-free events (a page over a fold quarantine, among others), and at main every card export of a campus holding one fails COVERAGE in both verifiers: driven on 029dfb7f1 by `test_proof_tenant_checkpoint` W1, and through the worker terminal and the console route by W2 and W10. Each edit changes the file's bytes, and `check_source` in `tools/stranger.py` compares each bound file byte for byte, so the contract has to move as well. A change of this kind falls under ruling 64 (`exchange/RULINGS_2026-09-24.md:78`), and ruling 123 brings this file under it.
- **Refused before each move:** each branch commit that carries the file's new bytes beside the old digest was checked with a clean tree, never on main. At `10c309da2` (round 1), at 2026-10-31T17:40:58Z (`date -u`), `check_source(root=…)` raised its `Refused` error, naming `verifier/verify_libration_export.py`; and right after, `test_stranger` gave `Ran 34 tests in 15.756s` and failed with 44 errors, each of them that same refusal. At `9b4acb727` (round 2), at 2026-10-31T20:01:19Z, `check_source` raised the same `Refused` error naming the same file; at 20:01:26Z-20:01:31Z, `test_stranger` gave `Ran 34 tests in 5.101s` and failed with 44 errors, each of them that refusal.
- **What ruling 123 requires, item by item:**
  1. Requirement: a signature by an ordinary door over the contract file's whole sha256, as this unit's head carries it. Its evidence: that signature, in the report of this unit's ordinary door.
  2. Requirement: a written NO from a second door to ruling 123's one question (`exchange/RULINGS_2026-09-30.md:17`), whether moving this digest points the contract at bytes no door has read or leaves the tool less able to refuse. Beside it stands ruling 64(b)'s charge to a door of another vantage (`exchange/RULINGS_2026-09-24.md:105-107`), answered in one word: whether any check, set out before and after this change, is weakened or gains a way round. This unit's spec (its `doors` field) gives that door one further charge, the unit's own and not either ruling's: can a card-free event be forged or dropped, or another tenant's event pass, and still verify, card-scoped bundles included? Its evidence: that door's report on this unit, with the NO, the one word and the answer to the added charge.
  3. A digest for each changed bound file: one file, given above. No other bound file changes.
  4. Each refusal comes before its move: given above.
  5. This entry, with the revert and the digest line below.
- **Revert:** a reviewed reversal pull request takes back the code. It restores together `ARCHITECTURE_MAP.md`, `packages/spine/proof/export.py`, `packages/spine/proof/verify.py`, `packages/spine/store/anchor.py`, `packages/spine/worker.py`, `verifier/EXPORT_FORMAT.md`, `verifier/README.md`, `verifier/verify_libration_export.py`, `tools/stranger_sources.json`, `packages/spine/tests/test_console_ledger.py`, `packages/spine/tests/test_governed_handoff.py`, `packages/spine/tests/test_terminal_organ.py` and `packages/spine/tests/test_worker_seams.py`, and removes what this unit added, `packages/spine/tests/test_proof_tenant_checkpoint.py`, `packages/spine/tests/golden/proof_export_v1.json` and `packages/spine/tests/golden/proof_export_v1_ca.pem`; it is reconciled with main as it stands when it is opened, any unit stacked on this one by then included. `verifier/verify_libration_export.py` and the digest `tools/stranger_sources.json` keeps for it go back together, in that one pull request, as one pair; in that file it moves that digest alone, and every other digest stays as main then holds it. Because that moves a bound file's digest, the reversal is itself a change under rulings 64 and 123 and carries what they require, the refusal before the move included. What it loses: a campus holding a card-free event fails its card exports again in both verifiers, and the card-scoped export goes. Bundles already written as version 2 read under the reversed verifiers, neither of which reads the version key, in these verdicts: a full bundle holding a card-free event fails COVERAGE; a card-scoped bundle that omits an event before or between its carried events fails CHAIN at that gap; a full bundle of a campus holding no card-free event stays GREEN; and a card-scoped bundle whose carried events run unbroken from the chain's first, with every omitted event after them, reads GREEN as an ordinary proof: it loses the scoped verdict's words on what it omits, says of its omissions only that the head is not pinned and a deleted trailing card is undetectable, and fails at TRUNCATION when the standalone verifier is given the real head. Tenant checkpoint rows already written stay, because `spine.checkpoints` is INSERT-only: the reversed verifiers take such a row as one more exported row and verify its token only when its root equals a card's root (a full bundle holding one stays GREEN, as above), and by the code as read, not driven, the reversed export selects every row of the tenant and the reversed seal finds a row by a card's root. This entry, its landing note and every append-only line stay, and a later dated entry records the reversal and points back to this one. No reversal has been run on main.
- **Left for the landing:** this entry's number alone, which the landing generates (ruling 286); no landing step writes a sha, a verdict or a digest here.
- **Ceiling:** access-logging round 2 (stream C) stacks on this unit; any unit that edits a file the contract binds moves its digest too. Whichever lands second derives the merged file again, with its digest and its refusal before the move, under a fresh second door.
- **Digest:** the next digest after the landing.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "40 (provisional, proof-tenant-checkpoint) · 2026-10-31" to this note, lands as entry 53.*

## 48 (provisional; the landing note numbers it) · 2026-11-10 — the landing engine's gate verb leaves the spine-statespec row of the oracle to CI's shard jobs by a switch it sets for land.sh, requires every check run of main's workflow names on the commit land.sh made to succeed, and scans the push set with main's own rules before land.sh runs (gate-to-ci-1; rulings 64, 278 and 286)

- **What now passes that could not (the disclosure first):** a landing whose local statespec leg would reach the oracle's 1800 s timeout can now reach its pull request through the gate verb. When the landing moves no path under `.github/` and none of `evals/run_evals.py`, `evals/statespec_shards.py` and `tools/landing/delegate.py`, the gate sets `LANDING_STATESPEC_TO_CI` to the stamped tree in land.sh's environment, and land.sh, seeing it equal to the index tree it verifies, runs `tools/landing/delegate.py`, which runs the tree's own oracle with that one leg printed as delegated. Statespec then runs before the merge only in CI's shard jobs, on CI's Python 3.12, and not on the local interpreter. A landing that moves one of those paths runs the leg locally as before.
- **What now refuses that did not:** a switch already set in the gate's own environment; a delegated capture without the delegation line exactly once, with a statespec command line, or without every other leg of main's oracle passing or waived as main's `evals/run_evals.py` declares it; the delegation line in a capture the gate did not delegate; a pull request whose head is not the commit land.sh made; a second check run of a name that did not succeed beside one that did; a disclosure-scan hit without `--accept-scan` set to that scan's id; a walled path, a path holding a control character, or an entry that resolves to no blob (a missing object or a gitlink), named by any commit of the push set or by its net change, always; and a main that holds no `tools/landing/scan.py`.
- **What changed:** `tools/landing/gate.py` (`gate`, `check_run_names`, `check_runs`, and the new `oracle_legs`, `delegated_capture`, `ci_defined_moves` and `disclosure`); `tools/landing/__main__.py` (`--accept-scan`); `tools/landing/texts.py` (the generated message's sentence on the oracle's verdict, which now says only that the verdict is not the message's); two new modules, `tools/landing/delegate.py` and `tools/landing/scan.py`; and in `scripts/land.sh` section 4 only, an `if` around the oracle line, whose `else` is that line unchanged. The check-run names are read from main's workflow files at main's commit, never from the landing's tree. The scan runs on an unreferenced `git commit-tree` probe of the stamped tree on main with the message, from an archive of main's `tools/landing`, with `python3 -I`. It reads every path that a commit of the push set names, and the net change, NUL-separated, against the wall and every path rule, and the content of each new blob once; its report, kinds, object ids, paths that match no rule and line numbers only, goes to the out folder; the gate reads the verdict from the scan's exit status and the report's lines at fixed positions; and its id binds the tree, the message's sha256 and the report. `evals/run_evals.py`, `evals/statespec_shards.py` and every file under `.github/` are unchanged.
- **Witnesses:** in `packages/spine/tests/test_landing_engine.py`, `test_the_gate_delegates_statespec_scans_and_polls_on_the_real_land_sh` (the gate verb over main's real `scripts/land.sh`, a stand-in oracle of the real one's row shape, a stand-in remote and a stub `gh`), `test_a_check_run_that_is_not_success_refuses_however_it_falls_short`, `test_a_moved_pull_request_head_or_an_inherited_switch_refuses`, `test_a_delegated_capture_short_of_any_condition_refuses`, `test_a_landing_that_moves_what_defines_cis_shard_jobs_runs_the_leg_here_and_the_scan_binds_its_hits`, `test_the_disclosure_scan_reads_mains_rules_binds_its_id_and_prints_no_span`, `test_the_check_run_names_are_mains_whatever_the_clone_stages`, `test_land_sh_leaves_statespec_to_ci_only_for_the_tree_it_verifies`, `test_the_delegated_oracle_refuses_its_row_absent_changed_or_twice_and_is_seen_as_an_oracle`, `test_the_real_oracle_runs_every_leg_but_statespec_under_delegation_and_every_leg_without`, `test_the_scan_reads_every_path_every_commit_of_the_range_names`, `test_the_gates_scan_refuses_every_path_rule_on_a_probe_commit`, `test_the_gate_reads_the_scans_verdict_by_its_exit_status_and_fixed_lines`, `test_a_landing_that_edits_the_delegated_module_runs_the_whole_oracle_here` and `test_the_generated_message_states_no_oracle_verdict_of_its_own`.
- **The checker moves:** only the engine's test module, which gains the tests above, their helpers and stand-ins, and a copy of the checkout's `tools/landing` modules in its fixture's main, which the gate's scan reads; no test is removed or skipped, and the existing gate tests are unchanged. The catalogue map gains a row for each new check, and two of its rows name new witnesses.
- **Ceilings, measured and not fixed:**
  - The capture is written by the merged tree's own `scripts/land.sh`, as the gate's capture already was, so a tree that edits it can print the lines the gate reads; under delegation the check runs on the head, read by the names main's workflows give, are what the statespec leg rests on.
  - The scan's home-path and account-name rules read the account the gate runs as, by `carry.home` and by the password database.
- **What it does not do:** it changes no file under `.github/`, no oracle file and no check of `evals/check_landing.py`; it merges nothing, and land.sh's commit, push and pull request are unchanged; it changes no poll interval or timeout.
- **Revert:** a reviewed reversal pull request takes back the code: it restores the base's `tools/landing/gate.py`, `tools/landing/__main__.py`, `tools/landing/texts.py` and section 4 of `scripts/land.sh`, removes `tools/landing/delegate.py`, `tools/landing/scan.py` and the witnesses above with their helpers, stand-ins and fixture copy, and restores the catalogue map's rows, all together. This entry, its landing note and every append-only line stay, with a later dated entry pointing back to this one. After it, the gate verb runs the whole oracle locally again and runs no scan.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "48 (provisional; the landing note numbers it) · 2026-11-10" to this note, lands as entry 54.*

## 42 (provisional; the landing note numbers it) · 2026-11-03 — `start_db()` builds the migrated test database once per process and clones it per class (suite-speed; stream L; rulings 64, 89 and 123)

*Carried by stream L at landing. The entry number is provisional until the landing note numbers it. Where a commit is meant below, it is the squash commit that lands this unit. What this entry says has or has not run, or is or is not landed, it says as of this entry's writing.*

- **What changed:**
  - `packages/spine/tests/db_util.py`. Before: `start_db()` removed the worker's container, ran a new one. After: a process's first `start_db()` builds by that old protocol (`_fresh_container`), then freezes the database as a template (`_freeze`). A later `start_db()` of the same process reuses the container when the name's running container is the id this process recorded, the template's digest of the migration files' names and bytes is the current one, and the cluster fingerprint is unchanged. `stop_db()` leaves the container and template standing for the process's next class. `CONTAINER`, `PORT`, `DSN`, `TENANT`, `IMAGE`, `MIGRATIONS`, `_run` and `_RM` keep their bytes. No setting or option is added.
  - `packages/spine/tests/test_migration_release.py`: its setup calls `remove_container()` where it called `stop_db()`.
  - `packages/spine/tests/test_process_export.py`: its setup calls `remove_container()` before `start_db()`, and its cleanup calls `remove_container()` where it called `stop_db()`. Its assertions are unchanged.
  - `packages/spine/tests/test_suite_integrity.py`: a dated note in the docstring of the guard. No code changes; the guard's check is byte-identical.
  - `packages/spine/tests/test_db_template.py`: a new module, sixteen witnesses.
  - `tools/stranger_sources.json`: one digest, `db_util.py`'s (`1fdd84c3…` → the landing head's).
  - `ARCHITECTURE_MAP.md`: regenerated; the new test module and the count.
- **Why:** `start_db()` cost a container and 133 migrations, once per class; this change builds them once per process, unless a rebuild fires.
- **No check is removed.** No sealed file moves. A class must still call `start_db()`.
- **What the clone keeps, and what stands against it:** see the block in `db_util.py` above `_CLUSTER`. The fingerprint covers roles, memberships, role settings, live settings, `pg_file_settings`, tablespaces, databases other than `postgres`, replication slots and origins, prepared transactions, shared comments and labels, seven counts of `template1`'s user objects, and the file names at the top of the data directory and in `/tmp`.
- **Disclosed ceilings:**
  - The container's filesystem beyond those two listings survives between classes of one process. Measured at fe53f429b by grep: no test module writes or reads the server's filesystem, except `test_migration_release`, on its own container.
  - `template1`'s built-in objects are not fingerprinted.
  - `pg_parameter_acl` is in no term of the fingerprint, and its `template1` term is seven counts and compares none of what they count.
  - A clone does not carry a database's own ACL, role settings, connection limit or owner and no migration sets any, by a grep. `_clone` carries the comment back.
  - The cluster's statistics counters and its transaction-id and OID counters survive within a process. A grep at fe53f429b finds no reader of `pg_stat_*` beyond `pg_stat_activity`, and the three uses of `pg_current_xact_id()` in the test modules compare values relative to each other; migration 0127 holds more.
  - A template ages, for one process at most. Its seeded rows carry the build's time and the seeded operators the build's random ids and salted `password_hash` (`spine.schema_migrations`, `spine.send_policy`, `spine.tenants`, `spine.operators`). No read of those stamps on those rows was found by grep; that is not a proof, and no cap exists inside a process.
  - A class's own leaked thread or child that reconnects can reach the next class's database. **Not new** of an unbounded retry: the old fixture had this too, once the next container answered. The window is shorter to reach now, and a bounded retry that gave up loudly at the base can land.
  - The rebuild fires at the NEXT `start_db()`, so a class that changes cluster state runs on that state itself, as it did before.
  - A first `pg_reload_conf()` sets `pending_restart` on the command-line `max_connections`.
  - The fingerprint does not see the template's own contents. A grep at the head finds no test module that names the template or alters a database's connection setting on the shared container.
  - Two processes on one worker id: the second's first `start_db()` removes the first's container, as the old fixture's did. **Not new.**
- **Behaviour an operator will notice:** Failure and cleanup behaviour is not described, and doors 7227, 7228, 7261, 7277 and 7293 measured cases where it differs.
- **Sentences this change makes stale, left in place:** `evals/statespec_shards.py:50`'s "`start_db()` opens with an unconditional `docker rm -f`" with `:335`'s "`start_db()` opens with `docker rm -f`", and their copies at `3_Engineering.md:1565` and `:1850`, read true again for a process's first `start_db()`, which is the case they warn about (two runs on one name). Both are sealed, the founder's to change. Also sealed: `evals/statespec_shards.py`'s estimate of about 20 s per module build and its "64 `start_db()` call sites". Outside the sealed set, left as they stand, in the test directory: `test_gate_shards.py:29` and `:739` (same reading as above), `test_console_escalations.py:89-91` (a second `start_db()` would `docker rm -f` this one), `test_tenancy_guard.py:493`, `test_verification.py:3699`, `test_damper.py:1266` (each says a fresh container per class). `exchange/THE_HANDOFF.md:560`'s sentence that `start_db()` opens with `docker rm -f -v` and two agents on one worker id destroy each other's database holds for a process's first `start_db()`, and so holds for the second process it warns about.
- **Revert:** this unit is unlanded. After landing, one reviewed reversal pull request, reconciled against then-current main, takes back the code: `packages/spine/tests/db_util.py` and the digest that binds it, `tools/stranger_sources.json`, return as one, so the contract and the file stay joined; the test modules' calls, `test_suite_integrity.py`'s dated note, `test_db_template.py` and `ARCHITECTURE_MAP.md` return with them. It keeps this entry, its landing note and every append-only line, and a later dated entry points back here. No revert has been run.
- **Digest:** the next digest after the landing.

*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "42 (provisional; the landing note numbers it) · 2026-11-03" to this note, lands as entry 55.*

## 55 (provisional; the landing note numbers it) · 2026-11-12 — REG-1 seats the fictional campus's operator roles in a tenant-scoped table

- **What changed:** `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md` names the fictional seats and grants. Migration `0135_the_campus_seats_its_roles.sql` seeds its first section into `spine.operator_roles`, constrains the four roles and shield seats, forces tenant row security, and refuses a shield grant while the campus reads non-synthetic. `packages/spine/roles.py` answers which active seat holds a role for a literal zone, rejecting an unknown role or a mismatched tenant session. The db-apply probe and `test_operator_roles.py` exercise the seed, reader and refusals. The migration, tenant-coherence and access-matrix pins move by the new table, edge and trigger counts; `ARCHITECTURE_MAP.md` is generated.
- **Why:** Later approval and shield flows need a named, tenant-bounded answer to who holds a role. This cut supplies that answer for the fictional campus without wiring a consumer.
- **Limits:** The application role can flip a tenant's synthetic flag before seating a shield role and flip it back; the trigger does not close that route. FOLD-ROLE-1 remains necessary before a real campus or AC-16's consumer. A zoned grant answers only for that exact node, not descendants. No real person is seated and no member-facing sentence changes. Migration 0135 and this heading are provisional on main `a7da1b34`; re-key and re-measure if another unit lands first.
- **Landing basis and doors, pending:** the landing basis is `unattended` under the repository's ruling 13: a green oracle, a named independent checker who built none of this cut, and a basis declared in the landing commit. The external 2026-11-11 build directive authorizes this work but is not a numbered founder ruling in this tree. The current-main ordinary security report is to be saved in the hand record clone at `exchange/session-2026-11-11-codex/DOOR-F-3-security-9018.md`; the independent bypass report at `exchange/session-2026-11-11-codex/DOOR-F-3-bypass-9011.md` answers ruling 64's before/after bypass question under ruling 89. The earlier source reports by doors 9016 and 9017 remain preserved under their original identities and paths; they are not attributed to the current readers. These paths name required records, not issued verdicts: neither SAFE nor a green gate is claimed here. The generated evidence README at carry will identify the reports it actually carries.
- **Revert path:** a reviewed reversal pull request removes `packages/spine/roles.py`, `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md` and `packages/spine/tests/test_operator_roles.py`, removes the REG-1 probe from `db/apply_harness.py`, re-measures the pins in `test_access_matrix.py`, `test_migrations.py` and `test_tenant_coherence.py` against the then-current schema, and regenerates `ARCHITECTURE_MAP.md` together. Once migration 0135 has landed, its SQL history is not deleted or edited: a new forward migration retires the table, seed and trigger. This entry, its landing note, evidence records and append-only histories remain, with a later dated correction pointing here. The reversal gets its own checks and independent review.

## 56 (provisional; the landing note numbers it) · 2026-11-12 — FOLD-ROLE-1 separates app production from sealing and audits the retained handoff lock

*Candidate entry by the accountable Codex owner. No independent SAFE, completed
gate, or landing is asserted. Migration 0136 and this number remain provisional
until integration after REG-1 on actual main.*

- **What changed:** the access matrix and runtime admission require the narrowed
  app and fold grants. Staging and sealed-store probes distinguish an app's
  permission refusal from a keeper trigger's named refusal under a disclosed
  privileged fixture, and exercise the fold's permitted write separately.
  Existing API and worker fixtures use explicit fictional app/fold connections;
  production has no owner fallback. New boundary, connection and handoff-lock
  modules cover authenticated identities, effective privileges, wrong-database
  pairing, connection failure/recovery, tenant classification and protected-owner
  DDL. The migration lint enrolls the exact new DDL forms and source counts;
  its strict SELECT-INTO scanner remains unchanged. The architecture map is
  regenerated from the resulting tree.
- **The definer exception:** `db/apply_harness.py` now admits only the exact,
  source-attested `spine_guard.lock_handoff_tenants(uuid)` helper, after checking
  the trusted catalog assertion's body, owner and configuration. Every other
  non-system definer remains refused; a rollback-only unrelated public function
  must still be enumerated. The helper reasserts the caller's tenant and takes
  the existing fixed tenants SHARE lock. App receives EXECUTE, not MAINTAIN or
  broader tenant writes. [FOLD_ROLE_HARDENING.md](FOLD_ROLE_HARDENING.md) is the
  ARCHITECTURE section 7.2 audit and the additive correction to contract 4650's
  returned privilege-failure scope. Historical migrations and that contract
  remain unchanged.
- **Before and after evidence, still bounded:** the old-base regression exposed
  app tenant construction/classification, a false-tenant shield grant, prefolded
  staging, direct event insertion and ordinary-owner trigger disabling. The
  current focused helper and 37-method runtime selections passed on Python
  3.12. The first complete boundary/static/staging selection passed 30 of 33
  methods with three fixture errors; the ten static and seven staging methods
  passed. Full-apply attempts and restore exposed further fixture/rearm failures
  and remain separately recorded. These observations do not establish the
  complete module matrix, Python 3.14, full apply, restore or unit acceptance.
  Exact inputs, original failures and subsequent dispositions must accompany
  the carried evidence; no pending result is a signature.
- **Preserved questions:** named immutability guards still receive executable
  privileged counterexamples rather than becoming accidental early-permission
  successes. Actual ordinary table-owner disabling and binding attacks remain
  distinct from administrator sabotage. The scoped definer control does not
  exempt an entire namespace or owner. No test is skipped or substituted by an
  owner-backed production connection.
- **Limits:** the event-trigger administrator can remove the guard. Role and
  membership DDL is outside that trigger's coverage; explicit catalog checks and
  socket admission/reconnect detect drift, not each operation on an existing
  socket. Same-cluster restore preserves global roles. Local PostgreSQL proves
  neither managed RDS provisioning nor real pooler behavior. The fold's four
  whole-table proof INSERT grants also cover future columns and require review
  when those schemas change. Real credentials, activation and member words are
  unchanged.
- **Independent disposition and landing:** makers 9023 and 9026 implemented the
  database and runtime changes; root authored the audit and evidence wrappers.
  Maker-distinct final ordinary and bypass readings remain required. The basis
  for an eventual landing is unattended under ruling 13, with the actual Codex
  session declared truthfully, a green oracle and independent signature. Main's
  engine must admit that identity before any landing step. A generated carry
  index will identify only the reports actually carried.
- **Revert:** a reviewed reversal reconciles runtime connection assembly,
  infrastructure references, affected fixtures and harness checks together, and
  regenerates the map. Once landed, migration 0136 is not edited or deleted;
  any schema/role reversal uses a new forward migration with its own security
  review and explicit acceptance of the privileges it changes. This entry,
  original evidence and subsequent corrections remain. No reversal has run.

*Dated verification correction, 2026-11-12: the corrected complete boundary/static/staging selection passed all 34 methods on Python 3.12. Its exact raw log and 145-input manifest remain in the unit evidence; the earlier 33-method failure is retained. Full apply, restore, the broader two-version run and final independent readings are still pending.*


*Candidate correction before the first source push, 2026-11-12:* the final
candidate also projects only four artifact and six revocation proof columns
through an additive invoker-function replacement. Snapshot reads remain denied;
function/CHECK, column grants and tenant policies are attested. The protected
ACL census rejects third-party writers and grant delegation while preserving
migration0018's four console-owner read columns. The terminal retains its
trailing seal counts under `terminal.sealing`, on success and partial failure,
without changing the earlier chain organ's report. Separate ordinary9031 and
bypass9030 source readings found the reported routes cured; neither is SAFE.
The earlier37 and34 GREEN results and restoreR2 precede these final corrections.
FullapplyR5 applied136 migrations and then refused a stale harness function
hash; that independent pin is now reconciled with the reviewed source. The next
restore attempt was refused by the active shared-gate preflight before any DB
work. Current fullapply, restore and the83-module affected selection on both
Python versions remain owed. This push preserves a reviewable candidate, not
READY or integration. Role-administrator powers, including unenumerated inbound
membership delegation, remain above this unit's stated threat boundary.

*Verification correction, 2026-11-12:* full apply R6 passed all136 migrations
and the harness's behavioral probes. RestoreR5 passed the protected-catalog
reconstruction and negative controls in the same local cluster, with global
roles retained. Root verified137 and138 respective post-run source hashes and
owned-resource cleanup. The focused Python3.12 run completed79 tests with one
failure: the forbidden tenant-column grant was correctly refused by the new
exact ACL guard, while its assertion expected the later helper guard's older
message. Only that expected message is corrected; SQLSTATE42501, guard identity,
the attempted grant and pre/post catalog census remain. The original RED stays
in the evidence. Both83-module affected runs and final independent SAFE readings
remain pending; this correction claims neither READY nor a landing.

*Fixture correction, 2026-11-12:* role cleanup now restores the captured LOGIN
and password through the surviving template1 admin connection after class DB
teardown. AC10 still executes the staging tamper and checks the second-resend
refusal and rolled-back state; the owner must meet the named guard, while the
app must meet SQLSTATE42501 from its narrower ACL. An independent source reader
found no weakened witness. The same two previously failing methods passed on
Python3.14. The wrapper exited1 because it failed to recognize Docker's lowercase
absence response; independent resource checks confirmed cleanup. The original
Python3.14 broad run is incomplete and Python3.12 remains running. Neither this
two-method result nor the source reading establishes full-unit SAFE or READY.


*Console-reader correction, 2026-11-12:* the complete two-module diagnostic
reproduced the real app's inability to assume the queue reader and the entrance
fixture's forbidden broad grant. Migration 0136 now grants the app only
SET membership in the existing console reader, without ADMIN or INHERIT.
Socket admission and an independent restore census pin the reader's role
posture, exactly three whole console views, no other relation/column rights,
no sequence rights and no privileged delegation. Actual app sockets witness
the transaction-scoped downshift and tenant isolation. The fictional story
reader uses narrow ordinary columns and separate admitted proof reads; its
closed AST and named grant refusals remain. Independent reader 9056 identified
column-write and sequence-SELECT omissions in that story's assertions; both
are corrected. A first focused run stopped red at a sequence privilege query
evaluation defect. The exact CASE correction preserves all privilege tests.
The subsequent complete 20-method Python 3.14 focus passed, including the
entrance story, all nine console-ledger methods, actual app role boundaries
and planted catalog drift controls. Root independently checked full output,
2,195 source pins and owned cleanup. Both earlier broad runs remain incomplete
and their raw evidence stands. Because the migration changed, the earlier
full-apply and restore results are historical; fresh apply, restore, the full
affected selection on both interpreters and final independent SAFE readings
are still owed. This checkpoint is not READY or a landing.
