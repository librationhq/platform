*Saved verbatim by the orchestrating hand from worker 4912's third SubagentHandback message (cure 7c; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:26 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

M-FD1-7c, round 3. Maker 4912.

**Where the work is.** Worktree W = /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure7, branch `claude/fd1-web-4912`.
- Built on `cd3921f6d1e4b29cd31bd8ce722a5a12b82a40d4`.
- Clock from `date`: 07:14:33 to 07:25:37 IST.
- Nothing was pushed or fetched. I did not run `session.py`, the oracle or `npm install`, and opened no walled path.

## The three commits
1. **`d840e84f030ef7bde112972f97d57574724d161b`**, "the mode rule reads every script file under web/". numstat `39 24`.
2. **`b97e7e0f20a34c4cfc533e90defa76e58df0046e`**, "the floor's teeth hold the page's shape, by bytes only". numstat `28 12`.
3. **`8f45b830628d2745efa539b6de89121b6a0ecc11`** (the tip), "the floor's limits section says what the gate does not read". numstat `32 23`.

- From `cd3921f6d` to the tip: `89 49`. From `0bd5164df`: `118 173`, all on the checker.
- At the tip the file is 564 lines, sha256 `a1c42862dcaeb114`.
- Each commit carries the `Claude-Session` and `Co-Authored-By` trailers.

**Assertion count (AST): 26 → 26 → 31 → 31.** Test methods: 4.
- Commit 3's AST equals commit 2's; it changes comments only.
- That is one assertion more than your list. I added `root = raw.find(b'<div id="root"')` with `assertNotEqual(root, -1)`. Without it, a page with no root raises ValueError at `raw.index`. With it, 4904's Z11 (root renamed) now fails by name.

## How the door probes were copied (all unedited)
- **4918:** `probe4918.py` was copied (`cmp` rc=0). It runs as-is against a `tip` export.
- **4917:** `web4917.py` and its 28 `drv/*.py` were copied into a sandbox (`d4917/`; `cmp` rc=0, 0 mismatches). T1, T2, Zc6 and Zc7 were dumped from it by import, in a separate process (`dump4917.py`).

**Witnesses.** 26 in all, each run on `cd3921f6d`'s export and then on the new tree. All three interpreters (3.14.3, 3.12.14, 3.9.6) agree on every line.
- 9 from `sab4912b`.
- 12 from 4918: A1–A7, B1–B3, C1, C2.
- 4 from 4917: T1, T2, Zc6, Zc7.
- **S2d, new and mine:** the whole header placed inside a `<meta>` attribute value, with the real header stripped of its id and its `tel:911`, then re-pinned.

## 1. The mode rule (d840e84f0)
The rule now runs its own `os.walk` over `web/`. It prunes only `web/node_modules`, `web/dist` and `web/.cache`. It reads every file with suffix `.ts .tsx .js .jsx .mts .cts .mjs .cjs`, raw, with no test exemption. It adds `import os`.

The census loop for the claims and the named set is byte-identical to `3869bdd17`'s.

**Red first:**

| witness | at `cd3921f6d` | at d840e84f0 |
|---|---|---|
| Zc6 | `rc=0 \| Ran 4 tests \| OK` | `rc=1 \| FAILED (failures=2)`, `AssertionError: Lists differ: ['src/boot.test.tsx'] != []` |
| Zc7 | rc=0 OK | rc=1, `Lists differ: ['src/boot.mjs'] != []` |
| C2 | rc=0 OK | rc=1, `Lists differ: ['src/boot.mjs'] != []` |

None of the other 23 witnesses moved.

The limits section now says exactly what is read. It names the ceilings: another spelling (`import.meta['env']`, `globalThis`, a vite `define`, a config file), and a file outside `web/` reached by an alias.

## 2. The teeth (b97e7e0f2)
In order, after the existing id count:
1. `raw.count(b'<header id="standing-safety">') == 1`;
2. the root tooth above;
3. `assertNotIn(b'<!--', raw[:root], "a comment opens before the root")`;
4. `j = raw.find(b'</header>', i)`, then `assertNotEqual(j, -1, "the standing header is not closed")`;
5. `assertLess(j, root, "the standing header does not close before the root")`;
6. the `tel:911` tooth over `raw[i:j]`.

**Red first, each page re-pinned:**

| witness | at d840e84f0 | at b97e7e0f2 |
|---|---|---|
| T1 | rc=0 OK | rc=1, `AssertionError: b'<!--' unexpectedly found in b'<!doctype html>…` |
| T2 | rc=0 OK | rc=1, `0 != 1 : the standing id is not on the header's own start tag` |
| A6 (comment decoy) | rc=0 OK | rc=1, same message as T2 |
| A7 (deleted-header decoy) | rc=0 OK | rc=1, same message as T2 |
| B2 (`</HEADER>`, header's 911 dropped) | rc=0 OK | rc=1, `1671 not less than 764 : the standing header does not close before the root` |
| B1 (`</HEADER>` alone) | `FAILED (errors=2)` | `FAILED (failures=2)`, `-1 == -1 : the standing header is not closed` |
| S2c | rc=0 OK | rc=1, `1658 not less than 743 : the standing header does not close before the root` |

- None of these fails by ValueError.
- **S0 and S5** (unchanged page; lawful edit, re-pinned) stay `rc=0 OK`.
- **S1–S4** are red with the same first failures as before: S1 on the index pin, S2 and S2b on the 911 tooth, S3 `2 != 1` and S4 `0 != 1` on the id tooth.
- **S2d passes the teeth** on all three interpreters. The web suite refuses it: `Tests  3 failed | 405 passed (408)` (FD-PF, FD-PE, FD-PM).

**The `ponytail:` comment** says a decoy inside an attribute value still passes. It names the next line from the doors' tables and my run:
- FD-PF, FD-PE and FD-PM refuse S2d, S2c and T2.
- FD-PE and FD-PM refuse T1, the deleted-header decoy and the `</HEADER>` page that lost its 911.

**A6 and B1 are now false reds.** The suite passes both (408).

## 3. The limits section (8f45b8306, comments only)
It now says:
- Nothing in the gate reads `dist/index.html`, runs the page's own scripts, loads a linked stylesheet or measures layout.
- The suite reaches the app through `import('./main')`, and the head's inline cascade, in jsdom.
- Vite's build replaces the body script with a hashed module script and a stylesheet link in `<head>`. I measured this by diffing `web/index.html` against `dist/index.html`. The `dist` door 4919 read at 06:53 was written by my own round-2 build run. That script still runs after parsing because it is a module.
- The two pins are newline-sensitive: a CRLF checkout reads a false red, never a pass.

**Three deviations from your brief, all disclosed in the commit:**
- **`web/vite.config.ts`.** The text says it is "not pinned, and only the mode rule below reads it". Your "neither pinned nor read" became false at d840e84f0, which reads it.
- **The stale teeth sentence.** It still said "two checks" after b97e7e0f2 and is corrected in this commit.
- **The pruned paths** are now named exactly.

## Re-drive (258 cases, `cd3921f6d` export against the tip export, three interpreters, 0 BADCASE)
- **red→green: `[]`.** Red stays 240 → 240. **No verdict moved among the 258.** The 44 other-file cases are unchanged, and the interpreters disagree on no case.
- **53 red→red cases now fail first on a named tooth instead of the pin**, the same on all three interpreters:
  - "the standing id is not on the header's own start tag": attribute edits on the header (H07, H13–H16, H21, H23, C1, C1b, C1c, K2, K3, Qs1, Qs1b, Qs2, Qs3, Z01, Z03, Z07a–c, Zb12b);
  - "does not close before the root": S-F, Z12, 4906's Z0–Z9, Z15a–c, Z16, Z16b, Z17, Z17b;
  - "a comment opens before the root": H01, H02, D24, D26;
  - "not closed": Y7a, Y7b;
  - "no `<div id="root">`": Z11.
  - F1, Zc1 and Zc2 now print `src/`-relative paths.
- **Witnesses** (26), `cd3921f6d` to the tip:
  - 9 green→red: Zc6, Zc7, C2, T1, T2, A6, A7, B2, S2c.
  - B1 went from an error to a named failure.
  - Still green (4): S0 and S5 (controls), C1 (spelling ceiling), S2d (attribute ceiling).
- **Cure 7 as a whole** (`0bd5164df` to the tip): red 183/184/178 → 240 on 3.14/3.12/3.9. red→green `[]`. Interpreter disagreements go from 1 (3.12) and 13 (3.9) to 0.

## Runs in W at the tip
For these runs `web/node_modules` was a real directory of 113 per-entry links, removed afterwards.

| run | exit | result |
|---|---|---|
| checker, 3.14.3 | 0 | `Ran 4 tests in 0.023s` / `OK` |
| checker, 3.12.14 | 0 | `Ran 4 tests in 0.041s` / `OK` |
| `test_suite_integrity` | 0 | `Ran 6 tests in 38.699s` / `OK` |
| `npm --prefix web test` | 0 | `Test Files  16 passed (16)` / `Tests  408 passed (408)` |
| `npm --prefix web run build` | 0 | `✓ built in 117ms` |

- Blobs are unchanged against `0bd5164df`: `web/index.html` `2bfb69ff`, `web/src/main.tsx` `77970fb9`, `web/src/FrontDoor.fallback.test.tsx` `517865f4`.
- Final `git status --porcelain --ignored` shows only `web/.cache/`, `web/dist/` and `web/tsconfig.tsbuildinfo`, with 0 tracked changes.

## Not done
- No real browser and no CI Linux 3.12.
- No `Landing-Basis` line in any commit, as door 4917's A3 notes.

## Revert
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure7 revert --no-edit 8f45b830628d2745efa539b6de89121b6a0ecc11 b97e7e0f20a34c4cfc533e90defa76e58df0046e d840e84f030ef7bde112972f97d57574724d161b`

**Branch sha pushed: none.** The local head is `8f45b830628d2745efa539b6de89121b6a0ecc11`. Logs are in `scratchpad/4912/` (`r3-*`, `r3v-*`, `run-*-c7e.log`, `cmp-c7d-c7e.txt`, `w3-*`).
