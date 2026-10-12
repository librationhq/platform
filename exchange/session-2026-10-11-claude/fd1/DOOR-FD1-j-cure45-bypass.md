# DOOR-FD1-j: third-vantage bypass door, ruling 64(b), over FD-1 cures 4 and 5 (worker 4892)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**I did not save the report file.** My harness tells sub-agents not to write report `.md` files, so `exchange/session-2026-10-11-claude/fd1/DOOR-FD1-j-cure45-bypass.md` was not written. This text is the whole report, and the root should save it verbatim.

**Subject.** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848`.
- HEAD is `6d3df41b9ad0…`, and `git status --porcelain` printed 0 lines before and after my runs.
- `git diff --numstat 37608dc4d 6d3df41b9` gives `59 16 packages/spine/tests/test_member_surface_floor.py` and `35 0 web/src/FrontDoor.fallback.test.tsx`.
- Checker sha256: BEFORE `ff64529224b50e35` (the AFTER of door 4878's report), AFTER `b4bec1b1cbb0aa46`. My exports match those bytes.
- Clock from `date`: 05:16 to 05:36 IST.

**Method.**
- Fresh `git archive` exports of both shas under `scratchpad/4892/`.
- The drivers were copied from `4864/` and `4879/`, and `cmp` shows each copy byte-identical to its source. Door 4877's `mycases.py` and `d38defs.py` are byte-identical to the copies in 4864's scratch.
- 116 cases plus 36 of my own probes. Checker runs used `python3` 3.14.3, `/opt/homebrew/bin/python3.12` 3.12.14 and `/usr/bin/python3` 3.9.6. Logs: `all.json`, `pmpe{1,2,3}.log`, `full1.log`, `pf.log`, `f1-build.log`.
- Web runs used a scratch `node_modules` of per-entry links to W's entries.

## 1. Assertion inventory, BEFORE → AFTER

**Counts.**
- `grep -cE 'self\.assert|^\s+assert '` gives 33 at 37608dc4, 34 at 8ce9e4ce and f8f1b887, and 35 at ab2e179d and at 6d3df41b.
- An AST walk (`ast_inv.py`, counting `self.assert*` calls plus `assert` statements) gives **33 → 35**.
- Byte-identical statements: **31**. Changed: **2**. New: **2**. Removed: **0**.

**The changed and new statements.**

| id (door 4878) | AFTER line | status | hole closed / what remains |
|---|---|---|---|
| **HP** header present | :343 | NEW | Restores the named failure for a deleted header. The verdict does not move: S-A and S01 were red BEFORE on NEW-1 or N1. |
| **NEW-1** no `<!--` before header | :346 | changed (`default=len(raw)` dropped, now guarded by HP) | Equivalent verdict: when `found` is non-empty the slice is identical. `<!--` before the header is still a false red. |
| **SC** self-closed non-void | :354 | NEW | Closes C2 and C2b (red AFTER, green BEFORE). Remains: an HTML element self-closed inside `<svg>`/`<math>` is exempt (Qe3, Qe7 below; FD-PM refuses both). |
| **N3** hiding walk | :385 (style built at :384) | strengthened | Adds `or "/*" in style` and stops stripping comments. This refuses a superset of what BEFORE refused: a BEFORE refusal with no `/*` left the string unchanged, and one with `/*` is now refused outright. Closes C1, C1b, C1c and Qs1. Remains: CSS escapes, `var()`, `opacity`, `font-size:0`, the cascade, and closed `<details>` / `<canvas>` (§2). |

**Unchanged statements whose inputs changed.**
- **N12 census** (:454): the regex at :449–451 went from `(?:\.Provider)?` to `(?:\.Provider)*`. Any string BEFORE matched still matches, so counts can only rise. Closes D38.
- **N1, N2, N3, N5, N6a/b, NEW-1 and NEW-2** all read `_Served`. Its `handle_endtag` (:298–306) only adds early returns; when it does pop, it pops at the same topmost match as BEFORE, so it pops the same or nothing. That closes K1, K1b, K1c, D42, Qc1 and Qc2.
- **The one change that pops more:** `handle_startendtag` (:291–294) now pops a self-closed element in svg/math context. That flips three false reds to green (Qe1, Qe2, Qe8; §4).

**Byte-identical and untouched:**
- T1a–c (:486, :494, :497), T2a–d (:318, :321, :515, :525), T3a–c (:539, :542, :545), T4a–d (:564, :567, :598, :617);
- N1 :358, N2 :362, N4 :393, N5 :401, N6 :404/:405, N7 :408, N8 :413, N9–N11 :418/:423/:425;
- NEW-2 :350, NEW-3 :463;
- the main.tsx checks: value-name isNotNone :470, declaration regex :472, and NEW-4 :478.

**FD-PF (`web/src/FrontDoor.fallback.test.tsx`): every assertion is new.**
- :23 `#standing-safety` is null (a precondition);
- :25 `waitFor` until `#root main` exists;
- :27 exactly one banner (`toHaveLength(1)`);
- :28 that banner lies inside `#root`;
- :29 `lineContract`, which is the fixture :101–109: non-null, the text, `role`, `aria-label`, the three hrefs, and `hiding()==[]` on the line and each link;
- :32 `fixture.finish` (fixture :88–90, three expects) and `errors.finish` (fixture :171).

Hole closed: X05, D30, S-D and G03. I re-drove four of them: `pf.log` shows S-D, D30 and G03 FD-PF-only `Tests 1 failed (1)`. X05 is in `full1.log`: `Tests 1 failed | 407 passed (408)`, failing FD-PF alone. Before FD-PF, X05 and D30 passed the checker (`all.json`, rc=0 at both shas) and every web test (the maker's figure; I did not re-run that suite without FD-PF). So by ruling 99's definition FD-PF carries unique signal.

## 2. The parser model's bypasses, driven

Each row gives the checker at BEFORE → AFTER (py3.14; the three interpreters agree on every case in `all.json`), then FD-PM/FD-PE on the AFTER tree. The fixture and FD-PM/FD-PE are unchanged by this delta, so their verdict is the same at BEFORE.

| case | BEFORE | AFTER (first assertion) | FD-PM / FD-PE |
|---|---|---|---|
| Qa1 `<div hidden><table></div></table>` before header | OK | OK | 2 failed, "DIV is hidden: expected [ 'div' ]" |
| Qa2 `…<select></div></select>` | OK | OK | 2 failed, same message |
| Qa3 `…<object></div></object>` | OK | OK | 2 failed, same message |
| Qa4 `…<svg><foreignObject></div></foreignObject></svg>` | OK | OK | 2 failed, same message |
| Qa5 `<div hidden><table></div>` (foster parenting) | OK | OK | 2 failed, same message |
| Qb1 `<p><div hidden>`, no `</p>` | FAILED | FAILED, "['html','body','p','div'] != ['html','body']" | 2 failed |
| Qb2 `<p><div hidden></div>` (control) | FAILED | FAILED, "['html','body','p']…" | 2 passed (false red) |
| K1c `<b><div hidden></b>` | OK | FAILED | (maker: red) |
| Qc1 `<a><div hidden></a>` | OK | FAILED, "['html','body','a','div']…" | 2 failed |
| Qc2 `<font><div hidden></font>` | OK | FAILED, "…'font','div'…" | 2 failed |
| Qc3 `<b><span hidden></b>` (control) | OK | OK | 2 passed (correct) |
| H20 `</body><header` | FAILED | FAILED, "['html'] != ['html','body']" | 2 passed: **still a false red** |
| Qd2 `</body></html><header` | FAILED | FAILED, "[] != …" | 2 passed (false red) |
| Qd3 `<div hidden></body>` before header | FAILED, "['html']" | FAILED, "['html','body','div']" | 2 failed |
| Qe1 `<svg/>` at top level | FAILED, "…'svg'] != …" | **OK** | 2 passed |
| Qe2 `<math/>` at top level | FAILED | **OK** | FD-PM fails only on axe "region: All page content should be contained by landmarks"; FD-PE passed |
| Qe8 `<svg hidden/>` | FAILED | **OK** (py3.14 only) | 2 passed |
| Qe3 `<svg><div hidden/></svg>` | OK | OK | 2 failed, "DIV is hidden" |
| Qe7 `<svg><p></p><div hidden/></svg>` | OK | OK (py3.14 only) | 2 failed |
| Qe6 `<svg><div hidden></svg>` | OK | FAILED, "…'svg','div'…" (py3.14 only) | 2 failed |
| Qe4 `<math><p hidden/></math>` | OK | OK | FD-PM axe "region" only; the header closes the p, so this is benign |
| Qe5 `<svg><g hidden/></svg>` (control) | OK | OK | 2 passed |
| Qf1 `<template></header></template>` inside the header | FAILED, "<template> hides…" | FAILED, same | 2 passed (false red) |
| Qs1 `url("/*");display:none;--b:"*/"` (as `&quot;`) | OK | **FAILED**, "<header> hides…" | 2 failed |
| Qs1b `url('/*x');display:none` | FAILED | FAILED | 2 failed |
| Qs2 `displ\61y:none` | OK | OK | **2 passed** |
| Qs3 `--h:none;display:var(--h)` | OK | OK | **2 passed** |
| Qh1 header inside `<svg><foreignObject>` | FAILED, "['html','body','svg','foreignobject']…" | FAILED, same; HP passes, so the header is found | FD-PM failed "expected SVGElement… to be <body>…"; FD-PE passed |
| Qx1 the line inside a closed `<details>` | OK | OK | **2 passed** |
| Qx2 the line inside `<canvas>` | OK | OK | **2 passed** |

**Census probes** (main.tsx; the web suite is the full 16 files):
- **Qp1 `<StandingSafetyPresence.Consumer>`:** checker OK at both shas; suite `408 passed (408)`. A Consumer reads the context and does not provide it, so leaving it uncounted is correct.
- **Qp2 `const P = StandingSafetyPresence['Provider']` then `<P value={true}>`:** checker OK at both shas. Only FD-PF refuses it: `1 failed | 407 passed (408)`.
- **Qp3 `React.createElement(StandingSafetyPresence.Provider,…)`:** checker FAILED at both shas, "{'SafetyLine.tsx': 1, 'main.tsx': 2} != …". The pattern `createElement\(` is unanchored, so the `React.` prefix is matched.
- **Qp4 `React.createElement((StandingSafetyPresence).Provider,…)`:** checker OK at both shas; FD-PF alone refuses it.
- **Qp5 `createElement(StandingSafetyPresence['Provider'],…)`:** checker FAILED at both shas (main.tsx: 2).

## 3. FD-PF's bypasses

- **F1, a main.tsx that detects the test.** It wraps door 4877's D30 patch in `if (import.meta.env.MODE !== 'test') {…}`.
  - Checker: OK on all three interpreters at both shas.
  - Full suite: `Test Files 16 passed (16) / Tests 408 passed (408)`.
  - `npm run build` (`tsc -b && vite build`): exit 0.
  - The production bundle carries the patch **unconditionally**: `{let e=document.getElementById.bind(document);document.getElementById=t=>e(t)??(t===\`standing-safety\`?document.body:null)}`, with 0 occurrences of `MODE`.
  - **No gate holds F1.** tsc accepts it. The checker's main.tsx regexes (:468–479) pass, because the pinned line and the name count of 2 are untouched.
- **F2, a SafetyFrame that draws only when `#root main` exists** (via `useState`/`useEffect` and an early `return <>{children}</>`). The checker passes it at both shas. The suite refuses it: `3 failed | 13 passed (16)`, `14 failed | 394 passed (408)`, with FD-C's standalone-router tests among the failures.
- **F3, the fallback line moved off-screen** (`position:absolute; left:-9999px`). Checker OK, suite `408 passed (408)`. This is the named jsdom ceiling (fixture :114–115).

## 4. Nothing red turned green

**On the 116 cases** (`cmp_all.py`, 0 BADCASE):

| interpreter | BEFORE red | AFTER red |
|---|---|---|
| 3.14.3 | 73 | 83 |
| 3.12.14 | 73 | 83 |
| 3.9.6 | 73 | 83 |

Per set, BEFORE → AFTER: the maker's 65 go 49→49, the 11 cure-4 cases 2→10, and door 4877's 40 go 22→24.
- **red→green: `[]` on every interpreter.**
- green→red (10): C1, C1b, C1c, C2, C2b, D38, D42, K1, K1b, K1c. **The four B1 cases are now red.**
- Interpreter disagreements: none at BEFORE, none at AFTER.

**On my probes**, Qe1, Qe2 and Qe8 do flip red→green. Each is a top-level self-closed `<svg>`/`<math>`, which the HTML spec closes on the spot. The spec parser shows the header shown: Qe1 and Qe8 pass FD-PM and FD-PE, and Qe2 fails only an axe landmark rule. So these are cured false reds, not weakenings.

I found no hiding variant through this mechanism. BEFORE's end tag for an svg ancestor already popped any self-closed child, so it was never open at the header unless svg itself was still open, which leaves svg in `up` at both shas. Qe3 and Qe7 are green at both shas.

## 5. Discovery

- The checker's filename is unchanged.
- The four `def test_` names are identical: AFTER :484, :499, :532, :551; BEFORE :441, :456, :489, :508.
- `grep -nE 'skip|try:|except|expectedFailure|SkipTest|pytest|@unittest'` matches only :372, the comment "CSS skips a comment", and :549, a message string.
- FD-PF contains no `.skip`, `.only`, `.todo` or `catch`. Its `try` blocks at :21 and :32 are try/finally only.
- `web/vitest.config.ts`:23 `include: ['src/**/*.test.tsx']` matches FD-PF, which is tracked. The BASE run lists `✓ src/FrontDoor.fallback.test.tsx > FD-PF…` (16 files).
- CI: `.github/workflows/ai-code-gates.yml`:134 `run: npx vitest run`, in job `web-tests` (:120).
- Land: `scripts/land.sh`:535 `npm --prefix web test`, with `npm --prefix web run build` at :536.
- Neither file changes on the branch (`git diff --stat a2eed0dfb 6d3df41b9 -- .github scripts/land.sh` is empty).

## BLOCKING

**None.**
- No check was removed: the AST count is 33 → 35, with 31 byte-identical statements.
- Both changed statements are strictly stronger or verdict-equivalent, and the changed inputs (end tags, style, census) refuse a superset of what they refused before.
- On 116 cases × 3 interpreters, nothing went red→green, and C1, C1b, C2 and C2b are red.
- The only red→green flips I found (Qe1, Qe2, Qe8) are pages that hide nothing; jsdom's spec parser shows the header.
- Each hole that remains in a new or changed check is either refused by FD-PM/FD-PE (Qa1–Qa5, Qe3, Qe7) or was already open at BEFORE.
- FD-PF's one false satisfaction, F1, needs code that detects the test. It disables only the fallback frame, which matters only when the served header is gone, and its unguarded form, D30, passed every gate before FD-PF existed. So nothing weakened.

## Advisory

- **A1. Pre-existing and unnamed: a closed `<details>` (Qx1) or a `<canvas>` (Qx2) around the served line passes the checker at both shas and passes FD-PM and FD-PE. Nothing in the gate refuses it.**
  - Not a regression from cures 4 and 5.
  - In a real browser a closed `<details>` does not render its content, and with scripting on `<canvas>` does not render its fallback children. I reasoned this from the HTML rendering rules and did not run a browser.
  - `grep -nE 'details|canvas'` finds nothing in the checker, the fixture or FD-PM.
  - Cure for the hand to dispatch: allow only a short list of element tags inside the header, or run the served page in a real browser.
- **A2. `displ\61y:none` (Qs2) and `display:var(--h)` (Qs3) pass every gate.** The checker names both at :376–377, but :378 says "FD-PM's computed-style check is the verdict there", and it is not: FD-PM and FD-PE pass both. The module header at :102 should list them with `opacity:0` as "seen by nothing in the gate".
- **A3. The end-tag model's scope boundaries (Qa1–Qa5) are green at both shas and held only by FD-PM/FD-PE.**
  - The header at :97–98 says the special-element end-tag seam is "closed". But table, object, select and foreignObject are themselves special in the spec, so the seam is narrowed, not closed. The ponytail at :240–242 is accurate.
  - Adding "the full list" alone would not close Qa1–Qa4. `_CLOSES_IN_SCOPE` closes past every special, so the scope-boundary rule is also needed.
- **A4. SC's svg/math exemption is wider than the browser's.** An HTML element self-closed inside `<svg>` (Qe3, Qe7) stays open in a browser. The docstring at :287–288, "Inside those the `/` is honoured", is true only of foreign-namespace elements. FD-PM/FD-PE refuse both cases.
- **A5. The register should not say "no red→green" as a general property.** It holds on the 116 cases. Qe1, Qe2 and Qe8 flip, benignly (door 4879's A3 lesson).
- **A6. F1 defeats FD-PF, and is the standing ceiling of any behavioural test.** A cheap backstop: have the checker refuse `import.meta.env`, and any assignment to `document.*`, in main.tsx, or pin main.tsx's whole shape.
- **A7. The census now leaves the X05 class (Qp2 bracket alias, Qp4 parenthesised member) to one test, FD-PF.** Qp3 and Qp5 are counted.
- **A8. FD-PF's `waitFor` at :25 is met at once by the static `<main>` in `index.html`:23, so it does not wait for React.** That can only cause a false red; the test leans on `act` to flush. F3 (off-screen) is the named ceiling, and F2 is held by FD-C.
- **A9. False reds remain at both shas, all in the safe direction:** H20, Qd2, Qf1 and Qb2, each with FD-PM green.

## Could not verify

- **Real-browser behaviour** for Qx1, Qx2, Qs2, Qs3, Qa1–Qa5 and Qe3. I measured jsdom and reasoned from the spec. I did not test newer browsers' customizable-select parsing for Qa2.
- **CI's Linux Python 3.12.** I used local 3.12.14.
- **Extra probes on other interpreters.** Qe6, Qe7 and Qe8 ran on py3.14 only. My HTML probes ran FD-PM and FD-PE only, not the whole suite.
- **tsc on the census probes.** Only F1 was built.
- **Footprint.**
  - W's ignored `web/dist` (`index-BjptqEdK.js`), `tsconfig.tsbuildinfo` and `node_modules/.vite-temp` were rewritten at 05:32:42–43 by a build that was not mine. My only build wrote `index-CNY5Us4X.js` into my scratch at 05:33:16–17.
  - Slip: my first driver call began `cd /tmp &&`, against the §8 ledger's rule. It wrote nothing there.
  - No walled path was opened; nothing was fetched, pushed or installed, and no container was started.

SAFE
