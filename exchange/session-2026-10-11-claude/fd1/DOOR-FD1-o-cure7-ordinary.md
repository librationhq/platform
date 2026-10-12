*Saved verbatim by the orchestrating hand from worker 4917's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:13 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4917, the ordinary door over FD-1 cure 7. Lane: behaviour and honesty.

**Subject.** Branch `claude/fd1-web-4912`, tip `cd3921f6d1e4b29cd31bd8ce722a5a12b82a40d4`, compared against cure 6 `0bd5164df`.
- `git diff --numstat` gives `81 176 packages/spine/tests/test_member_surface_floor.py`.
- The file is 524 lines, sha256 `4dba4a27a168339f…`.
- `git diff --quiet 0bd5164df cd3921f6d -- web/` gives rc=0. The blobs are index.html `2bfb69ff`, main.tsx `77970fb9` and FD-PF `517865f4`, the same at both shas.
- **Clock** (`date`, IST, 2026-10-11): exports at 06:57:34, final check at 07:11:31.

**How I worked.**
- I made fresh `git archive` exports of both shas under `scratchpad/4917/` (`c6`, `c7`; walled paths `rm -rf`'d unopened), plus minimal exports made with the maker's `drive.export`.
- I copied the maker's 28 `.py` drivers to `4917/drv/`. `diff -q` against `4912/*.py` printed nothing.
- I wrote nothing in W. W's `git status --porcelain` shows 0 lines and HEAD is unchanged. No `__pycache__` exists anywhere I ran.

## Mandate

**1. The pins and the teeth, driven** (`sab4912b.py` on the tip export; 3.14.3, 3.12.14 and 3.9.6 agree):
- S0: `rc=0 | Ran 4 tests | OK`.
- S1, one byte changed: `rc=1 | FAILED (failures=2)`, `AssertionError: '3b5bef7f…16f8' != '945636a10c8c…e4fc'`. That is the index pin at :373–375.
- S2b, only the header's `tel:911` dropped and re-pinned: `rc=1`, `b'href="tel:911"' not found in b'id="standing-safety">…`. That is :294.
- S3, the id doubled and re-pinned: `rc=1`, `2 != 1 : the served page has no standing header (or two)`. S4, the id removed: `0 != 1 : …`. Both at :290–292.
- Zc1: `Lists differ: ['SafetyLine.tsx'] != []`. Zc2: `['router.tsx']`. Zc5: `['boot.test.ts']`. All rc=1, at :370.
- S2c and S5 are rc=0, as the maker reports.
- **Pins re-derived** with `shasum -a 256` on the export: index.html `945636a1…e4fc` (1742 bytes) and main.tsx `8f20baed…4c14`. Both equal :244 and :249.

**2. Nothing red→green.** 258 cases × 2 trees × 3 interpreters; 0 BADCASE; my `cmp4917.py`:

| interpreter | red at c6 → tip | green→red | red→green |
|---|---|---|---|
| 3.14 | 183 → 240 | 57 | `[]` |
| 3.12 | 184 → 240 | 56 | `[]` |
| 3.9 | 178 → 240 | 62 | `[]` |

- **Interpreter disagreements:** 13 cases at c6 (union across the three interpreters), 0 at the tip.
- **Still green at the tip: 18**, the same on all three:
  - Lawful controls (4): N0, D06, D07, Y6.
  - Held by the suite (13): G06, G08, D09, D37, D15, D16, D17, D18, G11, F2, D40, D41, Zc4.
  - Named ceiling (1): F3, off-screen.
- **I re-ran the web suite myself on the tip export** (checker rc=0 on each):
  - G06: `Tests 15 failed | 393 passed (408)`.
  - D15: `14 failed | 394`.
  - G11: `12 failed | 396`.
  - D40: `24 failed | 384`.
  - All four match the counts the maker carried. The other nine held cases rest on door 4904's counts and the maker's Zc4.
- **S2c:** checker `rc=0 OK`; suite `3 failed | 405 passed (408)`. The failures are FD-PF, FD-PE and FD-PM, as the maker says.
- **Control S0:** `16 passed (16)`, `408 passed (408)`.

**3. Deleted assertions.**
- My AST walk (`ast4917.py`) gives 36 → 26: 22 kept byte-identical, 4 added (:290, :294, :370, :373).
- **14 deleted**, at c6 :336, 343, 347, 349, 350, 354, 358, 362, 367, 388, 397, 403, 408, 409. This matches the maker's list and be16fd47a's message.
- **Each read only index.html.** Each derives from `raw = INDEX.read_text()` or `_Served(raw)` (c6 :331–332). No other deleted line is an assertion. The census change, `text = f.read_text(); src = _strip_comments(text)`, is equivalent to the old code.
- **Any unreviewed edit is caught by the pin** (S1).
- **On a reviewed re-pin**, only the two teeth remain, plus the web suite and the ruling-64 review. The file says this as a single ceiling, not one per assertion (:82–87, :96–99). That fits the hand's design.

**4. Limits section and docstring.**
- **True to the bytes:**
  - The header (index.html:9–17) holds `tel:911`, `tel:555-0199` and `/emergency-help`.
  - Campus Facilities 555-0100 is in `#root`'s fallback (:32–33), not in the header.
  - The one script is last in `<body>` (:38), with none in `<head>`.
  - FD-PF, FD-PE and FD-PM run `await import('./main')` (fallback.test.tsx:24, production-error:21, production-mount:37), and `FrontDoor.fixture.tsx`:127 removes `script[type="module"]`. So the claim at :94–95 holds.
- **Overclaims:** B1 and A1 below.

**5. The price of a lawful change.** To change index.html or main.tsx lawfully, a maintainer must:
1. Edit the file. The pin goes red (:373 or :376).
2. Re-pin `_INDEX_SHA256` (:244) or `_MAIN_SHA256` (:249).
3. Keep the teeth (:290–295), the census `{"SafetyLine.tsx": 1, "main.tsx": 1}` (:357) and the mode rule (:370) green.
4. Keep the web suite green (FD-PM pins the header text and three links, production-mount.test.tsx:30–31).
5. Land it as a ruling-64 instrument change: a third door, a register entry, a revert path and the digest (RULINGS_2026-09-24.md:78–92).

The file says so at :86–87, :242–243, :375 and :378–379. It cites ruling 64 without listing its four parts, which is adequate. Because the failure message prints the new digest (S1), the re-pin is mechanical; ruling 64's review is the only judgment in it.

**6. Runs** (tip export):
- Checker via `run_mod.py`, no `cd`: 3.14.3 rc=0, `Ran 4 tests in 0.014s / OK`; 3.12.14 rc=0, `Ran 4 tests in 0.013s / OK`.
- `test_suite_integrity`: rc=0, `Ran 6 tests in 36.939s / OK`.
- `npm test` (S0): `Test Files 16 passed (16)`, `Tests 408 passed (408)`.
- Build: rc=0, `✓ built in 107ms`.
- **Disclosure scan:** `non_fictional_pii` over the 81 added lines, whole and line by line, returns `[]`. pii.py:170–182 detects only email and phone. It has no long-hex class, so the sha constants are not flagged at all.

## BLOCKING

**B1. The limits section claims the new mode rule reaches "every shipped source", and the bytes show it does not. A mode branch in a shipped file outside the census passes every gate and reaches the production bundle.**
- **The sentence.** :100–102 says "the floor reads … every shipped source for the census, which carries one more rule: no source may name `import.meta.env` or `process.env.NODE_ENV`". The stated ceiling (:105–107 and the `ponytail:` at :344–346) is spellings only.
- **What the code reads.** :333–334 reads only `.ts/.tsx/.js/.jsx` under `web/src`, and exempts every `*.test.tsx`.
- **The witnesses**, on the tip export:
  - **Zc7:** `router.tsx` adds `import './boot.mjs'`, and `boot.mjs` holds door 4892's F1 patch behind `import.meta.env.MODE !== 'test'`. Checker `rc=0 | OK`; `npm test` `16 passed (16) | 408 passed (408)`; build rc=0, `✓ built in 112ms`.
  - **Zc6:** the same patch in `boot.test.tsx`, imported by `router.tsx`. Checker rc=0; `npm test` `17 passed (17) | 418 passed (418)`; build rc=0.
  - **Both bundles are active.** `dist/assets/index-*.js` contains `{let e=document.getElementById.bind(document);document.getElementById=t=>e(t)??(t===\`standing-safety\`?document.body:null)}`. Vite folded the guard away, so the override is on in production.
- **Same class as Zc1/Zc2.** This is the class the tooth was written to refuse: the patch moved out of a file the floor reads. The maker's own argument against exempting `*.test.*` ("reopens door 4858's G05") applies to its `*.test.tsx` exemption.
- **Context.** Not a red→green: both cases were green at c6. The census's pre-existing "EVERY FILE THAT CAN SHIP" (:321; c6 :435) carries the same overclaim. But :100–107 is new in cd3921f6d, and it states the new tooth's reach falsely.
- **Cure, one of two:**
  - **(a), stronger.** Apply the mode regex, with no test exemption, to every file under `web/` except `node_modules`, `dist` and `.cache`, with suffix in `.ts .tsx .js .jsx .mts .cts .mjs .cjs`. `git grep -e 'import\.meta\.env' -e 'process\.env\.NODE_ENV' cd3921f6d -- web/` prints nothing (rc=1), so there is no false red today. Add Zc6 and Zc7 as red-first witnesses.
  - **(b), minimum.** Narrow :100–102 to "the `.ts/.tsx/.js/.jsx` files under `web/src` other than `*.test.tsx`". Add to :105–107 and :344–346: "the same spelling in a file the census does not read (`.mjs`, `.mts`, `.cjs`, a file outside `web/src`, or a `*.test.tsx` a shipped module imports) passes (door 4917, Zc6, Zc7)."

## Advisory

- **A1. :108–111 assigns "the build output (`dist/index.html` is vite's…)" to the web suite ("Those are the web suite's"), but no web test reads `dist`.**
  - `grep -rln "dist/\|dist'" web/src` gives rc=1.
  - The suite also runs none of the page's scripts. The fixture strips module scripts (:127), and W-SH parses with scripting disabled.
  - Cure 6's precise text (c6 :100–101: "runs no script, follows no refresh, loads no linked stylesheet") was dropped.
  - Cure: "Outside both pins. The web suite reaches the mounted app (via `import('./main')`) and the head's inline cascade in jsdom; nothing in the gate reads `dist/index.html`, runs the page's own scripts, loads a linked stylesheet, or measures layout."
- **A2. The teeth's ceiling `ponytail:` (:284–288) names S2c only; byte-satisfying re-pins pass the teeth in other ways too.**
  - **T1:** the header's tel:911 link kept only inside an HTML comment, re-pinned. Checker rc=0; suite `2 failed | 406` (FD-PE, FD-PM).
  - **T2:** `<!-- id="standing-safety" --><header>`, re-pinned. Checker rc=0; suite `3 failed | 405` (FD-PF, FD-PE, FD-PM).
  - The named upgrade ("require the id before `<div id="root">`") would not catch T2. :98–99 ("say nothing more of a page that passes them") covers the class, so this is advisory.
  - Cure: "a re-pin can satisfy these byte searches with bytes a browser does not render as the header: S2c, or an id or link inside a comment (door 4917, T1, T2); the web suite refuses all three."
- **A3. `Landing-Basis` count is 0 across the four commit messages** (`git log --format=%B 0bd5164df..cd3921f6d | grep -c Landing-Basis`). The landing commit needs one (carried from door 4904's A5).

## Could not verify

- **Real-browser behaviour.** I did not run a browser on the Zc6 or Zc7 bundles; I read the minified output. I also cannot say whether a ruling-64 review would catch T1 or T2.
- **CI's Linux Python 3.12.** I used local 3.12.14.
- **Untested variants.** I did not measure the `.mts`, `.cjs` or outside-`web/src` variants of B1; they are reasoned from :122 and :333.
- **Held-by-suite counts.** Nine of the thirteen rest on door 4904's and the maker's figures; I re-ran four.

REFUSED
