*Saved verbatim by the orchestrating hand from worker 4918's second SubagentHandback message (the re-check at 8f45b8306; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:31 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4918, re-check of cure 7c (ruling 64(b)): tip `8f45b830628d2745efa539b6de89121b6a0ecc11` against `cd3921f6d`

The delta is safe. No check got weaker, all 258 cases keep their verdicts on three interpreters, and every probe the maker expected to go red is red by name. Two gaps remain, both outside what the file names as its limits: a source under `web/dist` and a symlinked folder (A1).

**Subject.**
- One checker file changed: 89 lines added, 49 removed. The file is 564 lines, sha256 `a1c42862…82d7ed`.
- I exported the tip with `git archive`, with the checker and all of `web/` (the walled-path `rm` was a no-op).
- `web/src` is identical to cd3921f6d's.
- `git grep` for `import.meta.env` or `process.env.NODE_ENV` in the tip's `web/` exits rc=1, so no current file trips the mode rule.
- The maker's worktree is at the tip with 0 uncommitted changes.

**Assertions, by AST.** There are 26 before and 31 after: 24 unchanged, 2 modified and 5 new.

New assertions:
- **:312** `raw.count(b'<header id="standing-safety">') == 1`. It refuses the id on any element other than the header's own start tag (my comment and deleted-header decoys, 4917's T2).
- **:316** `root = raw.find(b'<div id="root"')` must not be -1. It refuses a page with no root (Z11), where the old code raised ValueError.
- **:317** no `<!--` in `raw[:root]`. It refuses a comment before the root (T1, H01, H02).
- **:320** the header has a closing `</header>`. It refuses an unclosed header by name (my `</HEADER>`-only page, Y7a, Y7b).
- **:321** that `</header>` comes before the root. It refuses a late close or a moved header (my `</HEADER>` page that lost its 911, S2c).

Modified assertions, neither weaker:
- **:323, the 911 tooth.** The slice now starts at `<header ` instead of at the id. That adds 8 bytes, which cannot hold `href="tel:911"`, and the end `j` is the same byte, so the check is equivalent.
- **:410, the mode rule.** It now reads a superset of files: an `os.walk` of `web/` instead of an rglob of `web/src`. It reads 8 suffixes, has no test exemption, and still reads raw text with the same regex.

`hashlib` is used only at :414 and :417. There are still 4 test methods and no `try` block, `skip` or decorator. The only new import is `os`.

**Probes on the tip, re-pinned.** The three interpreters agree on every line.

| probe | verdict, first failing check |
|---|---|
| A1–A5 (`ID=`, single quotes, spaces, unquoted, entity) | red :309, `0 != 1` (false reds; the web suite passes all five) |
| A6, comment decoy | red :312 |
| A7, deleted-header decoy | red :312 |
| B1, `</HEADER>` alone | red :320, `-1 == -1 … not closed` (a named failure, no error) |
| B2, `</HEADER>` and the header's 911 dropped | red :321, `1671 not less than 764` |
| B3, nested header | red :323 |
| C1, `import.meta['env']` | **green**: a named ceiling |
| C2, `.mjs` file | red :410, `['src/boot.mjs'] != []` |
| S2c (sab4912b) | red :321 |
| S2d (my own build of it) | **green** at both shas: a named ceiling (the ponytail at :303–307) |
| S0 and S5 | **green** |
| S1–S4, Zc5 | red |

**Full set: 258 cases × 3 interpreters, cd3921f6d export against the tip export.**
- 0 BADCASE.
- Red cases: 240 before and 240 after.
- red→green: `[]`. green→red: 0.
- 214 cases edit `index.html` or `main.tsx`; all are red after.
- 44 cases edit other files; none changed verdict.
- 0 interpreter disagreements.
- 0 `ValueError` and 0 `errors=` lines in any tip log.

**Order and failure mode.**
- The order is: teeth (:309–323), frame, census (:396–397), mode walk (:400–412), index pin (:413), main.tsx pin (:416).
- Every check is unconditional, so each tooth is reachable on re-pinned pages and on unpinned ones.
- The one `raw.index` (:318) follows the count check at :312, so it cannot raise.
- Every other lookup uses `find` and is asserted. No path errors where it should refuse. An unreadable or non-UTF-8 script file errors, which is still red.

**The mode walk (:401–404).**
- It prunes only at the top level of `web/`, and exactly `node_modules`, `dist` and `.cache`. Nested folders with those names are still read.
- Suffixes: `.ts .tsx .js .jsx .mts .cts .mjs .cjs`. It reads raw text.
- It reads `vite.config.ts` and `vitest.config.ts`.

## BLOCKING
**None.**

## Advisory
- **A1. Two kinds of file that can ship are still unread by the mode rule, and the file does not name either as a ceiling.**
  - **The pruned folders.** Probe ND: `router.tsx` imports `../dist/boot.mjs`, which holds the F1 patch. The checker is green on all three interpreters at both shas. If the oracle job does not run a build first, a tracked file there survives into the run. The text at :113–114 says these folders are not read, but not that a source there, reached by a relative import, passes.
  - **Symlinked folders.** Probe SL: a symlinked folder under `web/src` holding a mode branch is green at both shas, because neither `os.walk` nor the old rglob follows the link. So this is not a regression.
  - **Wording.** :116 says "reached by an alias"; a plain relative import from outside `web/` reaches such a file too.
  - Cure: name all three at :114–116 and :396–399. Or, more strongly, prune `dist` and `.cache` only when `git ls-files` reports nothing tracked under them, and pass `followlinks=True` with a check for loops.

## Could not verify
- I ran no web suite for the new red verdicts, which are checker-side only. I relied on my earlier runs (A6 and B1 pass 408; the deleted-header decoy, the `</HEADER>` page and S2c are refused), and on the maker's report for S2d.
- Whether CI's oracle job builds before the floor runs, which decides whether the `web/dist` gap is reachable.
- CI's Linux 3.12, the full oracle and `test_suite_integrity` were not run.

Everything is in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4918/`: `probe4918.py`, `probe4918c.py`, `cmp-tip-t8f.txt` and `run-*-t8f.log`. No `__pycache__` was left.

SAFE
