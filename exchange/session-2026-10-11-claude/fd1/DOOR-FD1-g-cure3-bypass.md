# DOOR-FD1-g: third-vantage bypass door, ruling 64(b), over FD-1 cure 3 (worker 4878)

*Report returned as hand-back text per harness rule; this file is a courtesy copy.*

**Subject.** `claude/fd1-web-4848`. BEFORE `30fc3379ee` (cure 2), AFTER `37608dc4d8` (cure 3, 5 commits). Diff touches two files: `packages/spine/tests/test_member_surface_floor.py` (+140/−20) and `web/src/FrontDoor.fixture.tsx` (+18/−1) — `git -C W diff --numstat 30fc3379..37608dc4`. W clean, HEAD `37608dc4d8`, node_modules gained no files outside `.vite` (`git status --short` empty; `find node_modules -mmin -10` empty).

**Charge** (R24:106): "enumerate every check before and after; does any weaken or gain a bypass?"

**Method.** Fresh `git archive` exports of both shas into my scratch `…/scratchpad/4878/`. Drivers copied from maker 4864 and doors 4858/4856, never written. BEFORE module sha `150cf6038325f442` == door 4858's subject `5e11b6a6` == `150cf6038325f442`, so its T1–T4/N1–N14 numbering applies verbatim; AFTER `ff64529224b50e35` == W worktree. All 65 cases driven BEFORE and AFTER under `python3` 3.14.3, `/opt/homebrew/bin/python3.12` 3.12.14, `/usr/bin/python3` 3.9.6; logs `run65.log`, `probes.py`, `web_probes.py`.

## 1. Assertion inventory, BEFORE → AFTER

Statement openers: **29 → 33** (`grep -cE 'self\.assert|^\s+assert '`), self.assert 27 → 31. Diff adds **4 openers, removes 0** (`git diff … | grep '^[+-].*self\.assert'`). Four `def test_` names unchanged; `_assert_the_always_line` (underscore) runs twice (T2 :470, T4 :553), not collected — every run reports "Ran 4 tests".

T1a–c (SafetyLine exists/911/555-0199), T2a–b (createRootRoute/component), T2c–d (`<SafetyFrame` present + depth-0 in root), T3a–c (routes/parents), T4a–b (4 hooks name Stranded), T4c–d (`<SafetyFrame` in Stranded body + depth-0), N1 (one #standing-safety), N2 (ancestors == html,body), N5 (anchor hrefs), N6 (911/555-0199 text), N7 (createContext(false)), N9–N11 (`{!present && (` guard shape + depth scan): **all unchanged**.

Strengthened in place (opener kept, body tightened — no weakening, driven):
- **N3** hiding `assertFalse` (:345): now walks `inside` (all header descendants, not header+ancestors only); adds `template/noscript`, `popover`, aria-hidden `.strip().lower()=="true"`, strips `/* */` from style before match. Closes P3, X06, H10/a/b/c, H14, H17 (all red AFTER, green BEFORE).
- **N4** blocking-script (:352): `defer` now also needs `src`. Closes H19, P4.
- **N8** useContext regex (:372): `(?m)` + `_STATEMENT_ENDS`. Closes G02, P1, X03.
- **N12** census (:411): `.ts/.tsx/.js/.jsx`, whole-path key, `createElement(` form, `(?:\.Provider)?\b(?!\.)`. Closes G01, G05, G07, G10.
- **N13** main value regex (:429): `(?m)` + `_STATEMENT_ENDS`. Closes G03, X04.

Four NEW statements:
- **NEW-1** `assertNotIn("<!--", raw[:header_offset])` (:312). Hole closed: the interpreter-dependent comment differential — door 4858's A3/H03, red on 3.14/3.12 but **green on 3.9** BEFORE. Remains: any `<!--` before the header is now a false-red (safe direction).
- **NEW-2** `assertEqual([tags with repeats], [])` (:316). Closes H13 (duplicate attribute: browser keeps first, `dict` keeps last). Remains: refuses any repeated attribute page-wide (broad, safe).
- **NEW-3** `assertEqual(named, {"SafetyLine.tsx","main.tsx"})` (:420). Closes G04 (aliased provider `const Claim = …Provider`). Remains: a *renamed re-export* escapes (§4 CS-reexport), and it guards only the fallback frame, never the served header.
- **NEW-4** `assertEqual(count of value-name, 2)` (:435). Closes G09 (default-parameter/shadow). Guards only main.tsx fallback wiring.

No before-check removed; every modified check is strictly stronger (every such case flips green→red, none red→green).

## 2. `lineContract` and its callers

BEFORE `lineContract` (fixture :99) checked: non-null, normalized text == SAFETY, role=note, aria-label, and the three anchor hrefs. AFTER adds (`+18/−1`): bind `anchors`, then for the line and each anchor `check(hiding(el)).toEqual([])`, where new `hiding(el)` walks `el`→`<html>` and flags any `[hidden],[aria-hidden="true" i],[inert],[popover],template,noscript` or computed `display:none`/`visibility:hidden` on the element **or any ancestor** (display is not inherited, so ancestor walk is required; X06 confirms element-only would miss `display:none` on `<strong>`).

Five call sites, each driven (W1/W2/X06/H10 via FD-PM/FD-PE scratch export):
- **FD-PM** (production-mount :29, soft): served `#standing-safety .safety-line`.
- **FD-PE** (production-error :19, soft): same served header before a root-render crash.
- **FD-C ×2** (FrontDoor.test :13 standalone router across `/`, `/emergency-help`, `/no-such`; :28 standalone default error): React-rendered `SafetyFrame` banner.
- **FD-I** (a11y :367 soft not-found, :373 hard standalone error): React banner.

The stronger helper adds only `toEqual([])` on a hide-list that is empty for a correctly-shown line, so it cannot produce a false red for a line that renders visibly, nor a false green (an empty array is the pass). BASE FD-PM+FD-PE green (`Tests 2 passed`); W1 (`display:none` on line div) and W2 (`visibility:hidden` on `<strong>`) and X06 are red AFTER, green BEFORE — the helper bites its own property. No caller is made red for a reason other than hiding: the text/role/href checks are unchanged.

## 3. Re-drive of the 65 cases (fresh exports, three interpreters)

65 cases = door 4858's 48 + door 4856's S-A–S-I/P1–P4 + maker's X01–X08 (sources `{4858:41, 4856:13, maker:11}`; 0 BADCASE; transcription vs originals: **none differ**).

| interp | BEFORE red | AFTER red |
|---|---|---|
| 3.14.3 | 23 | 49 |
| 3.12.14 | 23 | 49 |
| 3.9.6 | 21 | 49 |

- **red→green: none** on any interpreter (CONFIRMED — mandate 6 clear).
- green→red: 26 (3.14/3.12), 28 (3.9). 23 BEFORE-red + 26 = 49.
- **Interpreters agree on every case AFTER** (0 disagreements). BEFORE disagreed on H02, H03 (green on 3.9 only); NEW-1 cured that. "Now agree" CONFIRMED.
- AFTER greens (16): N0, H06, H07 (correct), H08, H09, H11, H18 (named ceilings: cascade/script/base-refresh), G06, G08, G11 (import-origin & string-literal holes inherited from main — O03/O04 — suite-held), P2, X01, X02 (opacity ceiling), X05, X07, X08 (lawful control). Matches maker's "stayed green" row exactly.

## 4. New bypasses, driven

**Style spellings (checker AFTER):** `display :none`, `display:none !important`, `display:\n none`, and the entity `display:&#110;one` are all **refused** (whitespace stripped; html.parser decodes charrefs in attribute values). **Not refused:** `visibility:collapse`, `clip-path:inset(100%)`, `font-size:0`, `color:transparent`, `position:absolute;left:-9999px`, `width:0;overflow:hidden`, `transform:scale(0)`. Of these, `visibility:collapse` does not actually hide a `<header>` in a browser (collapse hides only table rows/cols) — not a real attack. The rest genuinely hide the served header/line. FD-PM+FD-PE driven on clip-path, color:transparent, off-screen, font-size:0, visibility:collapse: **all `Tests 2 passed`** — jsdom has no layout, so the suite misses them too. These are not NEW: the hiding check existed in cure-2 (BEFORE) with the identical `display:none`/`visibility:hidden` list, so all passed BEFORE as well; AFTER only *added* coverage (descendants, popover, template). The ceiling is declared in the bytes (ponytail comment :335–338; WHAT A SCAN CANNOT SEE :77–107) and FD-PM is named as its verdict. Door 4858's A1 already judged this family SAFE.

**Census defeats (checker AFTER):** `import { StandingSafetyPresence as P }`, `createElement` via a variable, and dynamic `import()` are all **refused** by the new `named`-set (any file naming the context outside SafetyLine/main.tsx fails NEW-3). A **renamed re-export** — `export { StandingSafetyPresence as Foo }` in SafetyLine.tsx, then `<Foo.Provider value={true}>` in another file — **passes** checker and FD-PM/FD-PE. It only installs a provider in the React tree; the served header in index.html is untouched, so it does not affect the served line (same class as X05/G01–G10; door 4858 A2, maker Open Concern 1).

**`_STATEMENT_ENDS` defeats:** a comment before `||` is **refused** (`_strip_comments` runs first, leaving `… || true`); `?.` optional-chain on the main.tsx expression is **refused** (breaks the pinned regex). A template literal added as a separate statement is not an attack and stays green.

**`<!--` rule:** `<!--` inside a `<script>` string before the header is **refused** (NEW-1 is a raw substring scan of `raw[:header_offset]`) — a false-red in the safe direction.

## 5. Discovery

Filename matches `GLOB = "test*.py"` (statespec_shards.py:140). 4 `def test_` names identical BEFORE/AFTER. No `skip`, `try:`, `except`, `expectedFailure`, `SkipTest`, `pytest`, `@unittest` (the one grep hit at :506 is prose in an error string). Imports: `pathlib`, `re`, `unittest`, `from html.parser import HTMLParser` — unchanged. No subpackage change (diff touches no `tests/__init__.py`).

## 6. Nothing red→green

Confirmed across all three interpreters and all 65 cases plus 20 extra probes: no case red at BEFORE is green at AFTER.

## BLOCKING

**None.** No before-check is removed or weakened (0 assertions removed; every modified check flips cases green→red, none red→green, on three interpreters). No check acquired a bypass it lacked before: the one hole that reaches the served line — CSS hides the inline-style match misses (clip-path, font-size:0, color:transparent, off-screen) — existed identically in cure-2's hiding check, is explicitly declared as a ponytail ceiling with FD-PM named as its verdict, and was already judged SAFE by door 4858 (A1). The new census hole (renamed re-export) reaches only the fallback frame, not the served line.

## Advisory

- **A1. The hiding check still cannot see layout/paint CSS, so clip-path, font-size:0, color:transparent and off-screen positioning on the served header pass both the gated checker AND the gated FD-PM/FD-PE suite (driven, all green).** This is the pre-existing enumerated-spellings ceiling (doctrine §IX.11; door 4858 A1), unchanged in kind by cure 3, declared in the bytes. Not a weakening. The maker's named upgrade (refuse any `style` on the header) or a real-browser run of the served page closes it; dispatch is the orchestrator's.
- **A2. NEW-3's "nothing else may name the context" is bypassed by a renamed re-export** (`export { StandingSafetyPresence as Foo }` used as `<Foo.Provider>` elsewhere) — driven, passes checker and suite. It silences only the React fallback frame; the served header is untouched, so production keeps its line. Same family as door 4858 A2 / maker Open Concern 1 (X05, uncured). The cheap cure is to pin per-file total mention counts rather than a name-set.
- **A3. `visibility:collapse` passes the checker but is not a real hide on a `<header>`** (collapse affects only table rows/columns); harmless, noted so a future table-based surface is not surprised.

## Could not verify

- A real browser's treatment of clip-path/off-screen/font-size:0/color:transparent and `visibility:collapse`: inferred from CSS semantics and jsdom's no-layout behaviour; no browser run (brief scope).
- The exact CI Python 3.12 patch; I ran 3.12.14 locally. All three local interpreters agree AFTER.
- Whether the full web suite (beyond FD-PM/FD-PE) or a11y refuses the renamed re-export; I ran only the two files the brief named.
- TypeScript compilation of the census/re-export probes (`tsc -b noUnusedLocals`); not compiled — irrelevant to the checker's Python verdict, relevant only to whether such a sabotage would clear the build gate.
- SR-1's other landing conditions (green oracle, checker-change register, the other doors) — outside this door's charge.

SAFE
