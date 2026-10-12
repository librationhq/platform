*Saved verbatim by the orchestrating hand from worker 4912's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:43 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

M-FD1-7, the cure-7 report. Maker 4912.

Worktree W = /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure7, branch `claude/fd1-web-4912`.
- Built on tip `0bd5164df217ca3a2ca481a0e92c8ba5cbf311fd`, which is cure 6.
- Clock from `date`: 06:17:46 to 06:39:43 IST, 2026-10-11.
- Nothing was pushed or fetched. `@{u}` reports "no upstream configured". I never ran `session.py` or the full oracle.
- No report file was written; this text is the whole report.

## Commits
1. `be16fd47ae235e16624314a8fb8a04c098fc0b34`, "FD-1 web: the floor pins the served page whole by its bytes and keeps no HTML model (ruling 64)". numstat `47 174`.
2. `3869bdd17d0405ae7be89cfbe8701fb494fc4a76` (the tip), "FD-1 web: the floor's 911 tooth says what it holds, no more (ruling 64)". numstat `10 5`. It changes comments only. It corrects an overclaim in commit 1 that my own sabotage S2b found (below). I did not amend commit 1.
- From 0bd5164df to the tip: `52 174 packages/spine/tests/test_member_surface_floor.py`. That is the only path changed.
- The file went from 619 lines to 497.
- sha256 of the file: `28314c26753bebdb` before, `0058e2053ca84422` at commit 1, `60924bc2b97a26e6` at the tip.
- Branch against `a2eed0dfb`: `+1275/-155, 16 paths`.
- Both commits end with the trailers `Claude-Session: libration-phase-1-784211` and `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Neither has a `Landing-Basis` line.

## Pin values measured
- `shasum -a 256 web/index.html` gives `945636a10c8c7889d7dae1734f5142a3c51edf0a97b224e31864583be180e4fc`. `wc -c` gives `1742`. The blob is `2bfb69ff5303564ef3adeb67c0bfe967730085de`. This matches your figure.
- `_MAIN_SHA256` is unchanged at `8f20baed…c14`, and equals the main.tsx bytes on the export.

## What changed
- **Added `_INDEX_SHA256`.** It is asserted at :346, beside the main.tsx pin at :349, with the message "the served page changed; review it under ruling 64". A `ponytail:` comment names the ceiling: every lawful edit of the page needs a re-pin. It names the upgrade as a real-browser run of the served page inside the gate.
- **Added two teeth on the raw bytes, with no parsing:**
  - :279, `assertIn(b'href="tel:911"', raw)`;
  - :282, `raw.count(b'id="standing-safety"') == 1`.
- **Deleted the model:** `_VOID` (old :234–235), `_SKELETON` (:237–246), `_Served` (:262–310), and the import `from html.parser import HTMLParser` (:116), which had no other use. No other helper is left without a caller. `_body`, `_group`, `_value`, `_strip_comments`, `_renders_unconditionally`, `_root_component`, `CAMPUS_SAFETY` and `_STATEMENT_ENDS` are all still used. FD-PF is untouched.
- **Rewrote the limits section, old :78–108.** That is the whole section, not only :90–106, because its first lines described `_Served`. Old :109–111 are kept. The new text says:
  - the pins establish that the served source is the reviewed source, and no more;
  - what the reviewed bytes carry;
  - that FD-PF, FD-PM and FD-PE run `import('./main')` and the fixture removes `script[type="module"]` (`FrontDoor.fixture.tsx`:127), so the `<script src>` is held by the byte pin alone (Zc3);
  - what the teeth can and cannot say;
  - that browser rendering, CSS, scripts at run time, the build output (`dist/index.html` is vite's) and the mounted app belong to the web suite, which renders in jsdom, so layout-only hiding is reached by no gate.
- **Wording deviation from the brief.** The brief puts "facilities" in the header. The bytes put Campus Facilities 555-0100 in `#root`'s served fallback. The header holds `tel:911`, `tel:555-0199` and `/emergency-help`. The comment states the bytes.
- **Test methods: 4 before, 4 after.**

## Deleted assertions
An assertion here is one `self.assert*` call or one bare `assert`, counted by an AST walk (`4912/ast4912.py`, `astcmp4912.py`). There were **36 before and 25 after**: 22 kept with byte-identical source, 14 deleted, 3 added.

Deleted, by line at 0bd5164df. Every one read only `index.html`.
- :336, `assertTrue(found)`: some element carries the id.
- :343, the `_SKELETON` compare.
- :347, `assertNotIn("<!--")` before `#root`.
- :349, doctype count is 1.
- :350, exactly one html, one head and one body start tag.
- :354, no element repeats an attribute.
- :358, no self-closed non-void element.
- :362, `len(found)` is 1.
- :367, (tag, ancestors) is `("header", [html, body])`.
- :388, the hiding walk (hidden, inert, popover, aria-hidden, and style `/*`, `display:none`, `visibility:hidden`).
- :397, no blocking script before the header.
- :403, the header's three hrefs, in order.
- :408, `"911"` in the header text.
- :409, `CAMPUS_SAFETY` in the header text.

Both commit messages carry this list.

## Kept and added assertions, by line at the tip
- Kept (22): 257, 260 (`_root_component`); 287, 292, 297, 302, 304 (the frame); 333 (census); 342 (named set); 349 (main.tsx pin); 356, 364, 367; 385, 395; 409, 412, 415; 434, 437, 468, 487.
- Added (3): 279, 282, 346.
- Commit 1's message cites the three added lines as :274, :277 and :341. Those are be16fd47a's numbers; commit 2's comment lines shifted them by 5.

## Re-drive
**The drivers.** Everything was copied into `scratchpad/4912/`, never edited, and `diff`ed:
- 4864's `drive.py`, `cases.py`, `cases4.py`, `dcases.py`, `ycases.py`, `qcases.py`, `door4877_*`, `door4892_*`, `door4893_mine.py` and `run_mod.py`: all rc=0 against 4864.
- Against the doors' own originals: `4893/mine.py`, `4877/mycases.py`, `4877/d38defs.py` and `4892/extra_defs.py` are rc=0. `4892/probes.py` differs only at line 58, the import line already disclosed.
- `4904/mine4904.py` rc=0. `4891/mine.py` (door i's seven) rc=0, copied as `door4891_mine.py`. `4906/zcases.py` rc=0, copied as `door4906_zcases.py`. Per your addendum, `4905/zcases.py`, `zcases2.py` and `zcases3.py` rc=0.
- The renames avoid a name clash between modules. My own files are the runner `run4912.py` and the comparison scripts.

**The cases.** 258 in all: the 166-case union, door 4904's Z01–Z20 (20), door 4906's 12, door i's 7, and door 4905's 53 (48 + 3 + 2).

**The runs.** Fresh `git archive` exports of `0bd5164df` and of the tip `3869bdd17`. Only the checker, `web/index.html` and `web/src` were archived, so no walled path existed. Each case ran under 3.14.3, 3.12.14 and 3.9.6. There were 0 BADCASE.
- The working tree was re-driven before commit 1, and commit 1's export after it. Verdicts were identical to the tip's on all 258 × 3.

| set | 3.14 | 3.12 | 3.9 |
|---|---|---|---|
| union 166, red | 140→149 | 140→149 | 140→149 |
| extra 92, red | 43→89 | 44→89 | 38→89 |
| all 258, red | 183→238 | 184→238 | 178→238 |
| **red→green** | **[]** | **[]** | **[]** |
| green→red | 55 | 54 | 60 |

- **The 214 cases that edit `index.html` or `main.tsx`** are all red after, on all three interpreters. **The 44 that edit only other files** keep their verdicts on all three.
- **Interpreter disagreements:** 1 (3.12) and 13 (3.9) before; **0 and 0 after**.
- **First failing assertion for the 238 reds after** (the same on each interpreter): index pin 189, id tooth 7 (H06, S01, H03, H05, S-A, S-H, 4905-Z08), main.tsx pin 14, and frame, census or router 28.

**Green→red, all by the index pin except H06, which fails first on the id tooth** (uppercase `ID`):
- **Union:** H06, H07, X02, X07, K2, D34, Qs2, Qs3, X09.
- **4904:** Z01, Z02, Z03, Z08, Z09, Z15, Z16, Z17–Z20. On 3.9 also Z06 and Z07, but not Z15.
- **4906:** Z0, Z0s, Z1–Z5, Z8, Z9. On 3.9 also Z1h.
- **4905:** Z07a–c, Z09a/b, Z10, Z11, Z12, Z13, Z14, Z15a, Z15b, Zb1–Zb4, Zb6–Zb8, Zb9b, Zb10, Zb10b, Zb10d (3.14 only), Zb13, Zc3 and Z15c. Interpreter differences: on 3.12 Zb10d is not green→red (it was already red). On 3.9, Zb10b, Zb10d, Zb13 and Z15 were already red, while Zb12, Zb12b, Z16, Z16b, Z17 and Z17b are green→red only there.
- **Lawful edits refused now (false reds, by design):** for example 4904-Z08, Z09 and Z10, 4905-Z07a–c, and H07.

**Your named probes, before → after, the same on 3.14 / 3.12 / 3.9 unless noted:**

| probe | verdict |
|---|---|
| Z15a, Z15b, Z15c, Zc3, 4905-Z12, 4905-Z13, Z17–Z20, 4906-Z0…Z9 | 0→1 |
| Zb10d | 0→1 / 1→1 / 1→1 |
| Z06, Z07 | 1→1 / 1→1 / 0→1 |
| door i's R1, R1n, R0, K1u, T1, F1-foreignObject, SV1 | 1→1 |

**Still green at the tip (20), the same on all three; each edits only other files:**
- **Lawful controls (4):** N0, D06, D07, Y6.
- **Held by the suite, using door 4904's counts at cure 6** (I did not re-run them; these cases touch no file my commits change):
  - G06, G08, D09, D37: `15 failed | 393 passed`;
  - D15, D16, D17, D18: `14 failed | 394`;
  - G11: `12 failed | 396`;
  - F2: `14 failed | 394`;
  - D40: `24 failed | 384`;
  - D41: `6 failed | 402`.
- **Held by the suite, which I measured on the tip's web/:** Zc4 gives `Tests  1 failed | 407 passed (408)` (FD-PF).
- **Named ceiling:** F3, which is off-screen; jsdom has no layout.
- **Held by nothing: Zc1 and Zc2.** These are door 4905's F1 patch, guarded by `import.meta.env.MODE !== 'test'`, placed in `SafetyLine.tsx` or `router.tsx` instead of `main.tsx`. Each is checker rc=0 at both shas, and my full-suite run gives `Tests  408 passed (408)` for each. The hole was open at cure 6 too; cure 7 neither opens nor closes it, and it is outside this design. The cure is the hand's to dispatch: options include pinning those two files, or refusing `import.meta.env.MODE` or a `getElementById` assignment anywhere under `src/`.

## Sabotage (`sab4912.py`, on the tip's export, all three interpreters agree)
| case | what it does | result |
|---|---|---|
| S0 | no change | `rc=0 \| Ran 4 tests … \| OK` |
| **S1** | one byte of index.html: `not locked` → `not Locked` | `rc=1 \| FAILED (failures=2)`, `AssertionError: '3b5bef7f…16f8' != '945636a10c8c…e4fc'` |
| S2 | every `href="tel:911"` dropped, then re-pinned | rc=1, `b'href="tel:911"' not found in b'<!doctype html>…` |
| S3 | a second `id="standing-safety"`, re-pinned | rc=1, `2 != 1 : the served page has no standing header (or two)` |
| S4 | the header id removed, re-pinned | rc=1, `0 != 1 : …` |
| S5 | a lawful edit, re-pinned | rc=0 OK |
| **S2b** | only the header's tel:911 dropped, re-pinned | **rc=0 OK** |

- **Why S2b passes:** `#root`'s fallback also carries `href="tel:911"`, so the presence tooth cannot say the link is in the header.
- My web run on that page gives `Tests  2 failed | 406 passed (408)`; FD-PM and FD-PE refuse it.
- Commit 1's code comment, limits text and message said the teeth "keep a re-pin from dropping the line". Commit 2 corrects the comments, adds a `ponytail:` naming the upgrade ("look between the id and the next `</header>`"), and its message corrects the overclaim in commit 1's message.

## Runs in W at the tip
W's `web/node_modules` was a real directory of 113 per-entry links to `fd1-web-4848/web/node_modules/*`, removed afterwards.

| run | exit | result lines |
|---|---|---|
| checker, `python3` 3.14.3 (`run_mod.py`, no `cd`) | 0 | `Ran 4 tests in 0.012s` / `OK` |
| checker, `/opt/homebrew/bin/python3.12` 3.12.14 | 0 | `Ran 4 tests in 0.010s` / `OK` |
| `test_suite_integrity` | 0 | `Ran 6 tests in 36.495s` / `OK` |
| `npm --prefix W/web test` | 0 | `Test Files  16 passed (16)` / `Tests  408 passed (408)`, so **16 files and 408 tests**, as expected |
| `npm --prefix W/web run build` | 0 | `✓ built in 112ms` |

Other checks:
- **Blobs, the same at 0bd5164df and at the tip:** `web/index.html` `2bfb69ff`, `web/src/main.tsx` `77970fb9`, `web/src/FrontDoor.fallback.test.tsx` `517865f4`. `git diff --quiet 0bd5164df HEAD -- web/` rc=0.
- `grep -c` in `tools/stranger_sources.json` gives 0 for each of the three names.
- The checker is not in `tools/session.py` (grep count 0).
- Final `git status --porcelain --ignored` shows `!! web/.cache/`, `!! web/dist/` and `!! web/tsconfig.tsbuildinfo`, and nothing else. `git status --porcelain` has 0 lines.

## What I did not do, or did differently
- **Two commits, not one.** The second corrects my own overclaim; history was not rewritten.
- **The 911 tooth is kept exactly as briefed.** S2b is its stated ceiling. I did not slice it to the header, which is the hand's call.
- **Zc1 and Zc2 are not cured.** They are outside this design.
- **I did not re-run the web suite for the 12 cases held by it;** those counts are door 4904's.
- **Not run:** a real browser, CI's Linux 3.12, the full oracle, any PII scanner.
- **Extra runs, disclosed:** one stray loop re-ran `sab4912.py` three times under `python3`, output discarded. In all: 5 scratch full-suite runs (N0, S2b, Zc1, Zc2, Zc4), and 258 × 3 interpreters × 4 trees (c6, wt, c7, c7b) checker runs.
- I opened no walled path, started no container, ran no `npm install`, and used no `cd` in any chain.

## Revert
Run `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure7 revert --no-edit 3869bdd17d0405ae7be89cfbe8701fb494fc4a76 be16fd47ae235e16624314a8fb8a04c098fc0b34`, or do not fast-forward to `claude/fd1-web-4912`.

Branch sha pushed: none. The local head of `claude/fd1-web-4912` is `3869bdd17d0405ae7be89cfbe8701fb494fc4a76`.

All logs are under `scratchpad/4912/`:
- `run-{314,312,39}-{c6,wt,c7,c7b}.log`
- `cmp-c6-c7b.txt`, `named-c6-c7b.txt`
- `sab-c7*.log`, `web-*.log`
- `w-chk-314.log`, `w-chk-312.log`, `w-integrity.log`, `w-suite.log`, `w-build.log`
