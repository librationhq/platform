*Saved verbatim by the orchestrating hand from worker 4988's SubagentHandback message (DOOR-FD1-records-b, the ruling-64(b) vantage; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:34 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4988, the ruling-64(b) vantage, over FD-1's register entry 32 (`92198a659`, which sits over the doored tip `683fe6269`). Clock 15:17–15:24 IST. I wrote nothing in the worktree. It had 0 porcelain lines before and after, HEAD is `92198a659`, and my scratch is deleted.

## 64(b)

**Scope.** `git diff --name-only a2eed0dfb 683fe6269 -- packages/spine/tests evals tools` lists one file: `test_member_surface_floor.py`. The entry commit adds only `exchange/CHECKER_CHANGES.md` (+58). `web/` and `packages/` are identical between `683fe6269` and `92198a659` (`git diff --quiet` rc=0).

**Enumeration.** What I counted: every `self.assert*`/`fail*` call plus every bare `assert`, compared as a multiset of `ast.unparse` texts, split by the function that encloses it.
- `a2eed0dfb`: **14** = 12 in the four `test*` methods + 2 bare asserts in `_root_component`.
- `683fe6269`: **31** = 12 in the tests + 17 in the helper `_assert_the_always_line` + the same 2.
- 10 base statements are unchanged. 4 changed, and none disappeared without a replacement: `assertIn('<SafetyLine', comp)`, `assertTrue(_renders_unconditionally(comp, '<SafetyLine'))`, and the same two over `body` (Stranded). Each now names `<SafetyFrame`; the root check's message changed too. 17 statements are new.
- The intermediate shas measure 29, 33, 35, 36, 26 and 31 (8f45b8306). This matches the bypass doors (e:32, e:72, g:13, j:25, m:13, p:14, p2:14) and the entry's chain exactly.
- The four test names are identical. There are 0 `Try` nodes and 0 decorators. The helpers (`_renders_unconditionally`, `_strip_comments`, `_group`, `_value`, `_root_component`) have identical code below their docstrings.

**Pins.** At `683fe6269`, `shasum -a 256` gives `945636a10c8c…e4fc` for index.html (1742 bytes, blob `2bfb69ff`) and `8f20baeda094…4c14` for main.tsx (647 bytes, blob `77970fb9`). Both equal the constants at :262 and :267. Driven on a `git archive` export, python3 3.14.3 and 3.12.14 agreeing on every case:
- One byte of index.html: `FAILED (failures=2)`, `'f94f88ed…' != '945636a1…'`. One byte of main.tsx: red, by the same pin message.
- `process.env.NODE_ENV` branch in `web/src/router.tsx`: `Lists differ: ['src/router.tsx'] != []`. In `web/node_modules/x/index.js`: `OK`. That is the exemption working.
- `.mjs`: `['src/boot.mjs']`. A nested `web/src/node_modules/y.mjs` is red. `web/dist/z.mjs` is `OK` (pruned; named in the module).

**The five refusals, driven at the tip, unedited checker.**
- c B1, P3 (`hidden` on the header's line div): red, index pin.
- h B1: C1 and C1b red, `0 != 1 : the standing id is not on the header's own start tag`. C2 and C2b red, index pin.
- k B1, Y1 and Y1b: red, `b'href="tel:911"' not found`.
- n B1, Z0, Z2 and Z4 (the id moved after `#root`): red, `does not close before the root`.
- o B1, Zc6 and Zc7: red, mode rule.

Compensation for the 4 changed statements: a root of `<Outlet />` alone, `createContext(true)`, a guard that says more than `!present`, a deleted header, a new provider file, and door 4858's S03 are each red.

**Entry lines.** I measured these and each matches:
- numstat `280 11` and the seven per-round numstats; 306→575 lines; sha prefixes `6b5fbd62…`→`4bc06a6c…`;
- `ast.dump` of `8f45b8306` equals that of `683fe6269` (`True`), with `17 6`;
- the seven teeth (:317–332); `git grep` of the mode tokens over `web/` exits 1;
- the revert ranges: 8 commits from `0bd5164df..`, and 7 from `be16fd47a..` starting at `3869bdd17`;
- a11y `23 18`; `ae66b7516` `18 1`;
- all 20 door verdict line citations.

**Runs.**
- The brief's unittest command: `Ran 4 tests in 0.020s` / `OK`, rc=0.
- `npm --prefix web test`: skipped, because the worktree has no `web/node_modules`.

## BLOCKING

**None.**

## Advisory

- **A1. Once the page is re-pinned, the teeth no longer read hiding attributes.** P3, C2 and C2b are `OK` with `_INDEX_SHA256` re-pinned. So door c's own case is then left to the web suite: `lineContract`'s hiding walk (fixture :107–120, read, not run). The entry's sentence "only the teeth, the web suite and the ruling-64 review judge" is true. Its list of what passes the teeth names S2d, T1b and T2b; it should also name P3, C2 and C2b.
- **A2. An inherited hole, not caused by FD-1.** `return false && (<SafetyFrame>…)` in Stranded, and `() => false && <SafetyFrame>…` at the root, pass the checker. The depth scan starts at the first JSX tag. Main's checker passes the same form in Stranded (`OK`). The served header still covers production.
- **A3. Wording.** "31 assertions in 4 test methods": 12 sit in the test methods, 17 in the helper (called by 2 of them, so each runs twice), and 2 are bare asserts in `_root_component`.
- **A4. Stale tip.** J2's branch is now at `f3700df05`, not `3762bdd41`. The web delta is unchanged, and the pinned-files diff is still rc=0.

## Could not verify

- The web suite on any case, including A1's re-pinned pages and A2, because `node_modules` is absent.
- CI's Linux Python 3.12.
- A real browser.
- Every `:line` citation in the entry other than those named above.

SAFE
