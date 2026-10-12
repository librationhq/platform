M-FD1-4 CURE-4 REPORT. Maker 4864, continued from cure 3. Branch claude/fd1-web-4848, worktree /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848. Built on 37608dc4d89a49bf05d65ff3b5b70269bbef9183 (HEAD when I started). Clock from `date`: 04:44:21 to 04:53:25 IST, 2026-10-11. **Nothing was pushed.**

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**I did not save a report file.** The harness forbids sub-agent report .md files, so this text is the whole report. I read door 4879's report (DOOR-FD1-h-cure3-ruling123.md) in full and copied its probe.py into `scratchpad/4864/door4879_probe.py`.

## Headline
**All five cases you named (C1, C1b, C2, C2b, K1) are now refused. Each was OK on a fresh export of 37608dc4 and is FAILED on the new commit.**
- K2 (`opacity:0`) stays green and named, as you instructed.
- None of the 65 earlier cases changed.
- All 76 cases give the same verdict under Python 3.14.3, 3.12.14 and 3.9.6.
- The checker is OK under 3.14 and 3.12; test_suite_integrity is OK; the web suite gave 407 passed three times; the build passed.

**I departed from two of your literal rules, because each one, built as written, leaves a case green.**
- I built your literal rules as a scratch variant and ran it.
- Your "either form" style rule leaves my case C1c green. In jsdom that case hides the header.
- Your "stop at any special" end-tag rule makes my case C3 go from red to green. C3 is red at 30fc3379 and at 37608dc4, so that would be a new weakening of the same kind door 4879 refused.

## Commit
- `8ce9e4ce564bc78196dff45f57f79db1a32790c4`, "FD-1 web: the floor reads a style's comments and a page's end tags the way a browser does (ruling 64)".
- numstat: `49 13 packages/spine/tests/test_member_surface_floor.py`. That is the only path.
- The trailers parse as `Claude-Session: libration-phase-1-784211` / `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Checker at HEAD: sha256 `f53fb0908275ad9b467c5e9e9ebac36c567d28e983aba9796ebd45d0109344d9` (first 16: `f53fb0908275ad9b`), 620 lines. At 37608dc4 it was `ff64529224b50e35`, 584 lines.
- Whole branch against main a2eed0dfb: `+1363/-155, 15 paths`.
- `git status --short` is empty. The ignored leftovers are the existing kinds: web/.cache, web/dist, tsconfig.tsbuildinfo and node_modules.

## What changed (checker only)
1. **Style.**
   - A walked `style` is read with all whitespace removed.
   - Any style that contains `/*` is refused outright. This replaces "either form".
   - CSS does not read `/*` as a comment inside a string or `url(`, so stripping comments deletes text that CSS still applies (C1, C1b). Not stripping them lets `display:/**/none` through (H16).
   - Refusing `/*` refuses everything "either form" refuses, and C1c as well.
2. **Self-closed elements.**
   - `handle_startendtag` marks any self-closed non-void element outside `<svg>`/`<math>`, and a new assertion requires that there be none.
   - The void metas stay lawful.
   - Inside svg or math, the `/` is honoured (the element is popped).
3. **End tags.**
   - `handle_endtag` ignores an end tag whose open element lies below an element of `_SPECIAL`. That set is your list: div, p, header, main, section, article, aside, nav, footer, template, noscript, body, html. It is marked `ponytail:`.
   - The exception is `_CLOSES_IN_SCOPE` = {div, header, main, section, article, aside, nav, footer, template, noscript}. These close past other specials, as HTML's block end tags do, but stop at template and html.
   - The ponytail note says what is not modelled: implied end tags, the adoption agency, and a block start tag closing an open `<p>`. FD-PM's spec parser stays the verdict on the tree.
4. The module header's limits bullet now says "Four known seams are closed", and names the end-tag seam.

## The five cases
Before is a fresh `git archive` of 37608dc4. After is a fresh `git archive` of 8ce9e4ce. Driver `scratchpad/4864/cases4.py`; the edit text is copied verbatim from door 4879's probe.py.

| case | before (37608dc4) | after (8ce9e4ce) | first assertion after |
|---|---|---|---|
| C1 `style="--a:'/*';display:none;--b:'*/'"` | `rc=0 \| Ran 4 tests in 0.011s \| OK` | `rc=1 \| Ran 4 tests in 0.002s \| FAILED (failures=2)` | `<header> hides the standing header or a line in it` |
| C1b `style="background:url(/*);display:none;--b:url(*/)"` | `rc=0 \| Ran 4 tests in 0.009s \| OK` | `rc=1 \| Ran 4 tests in 0.003s \| FAILED (failures=2)` | same |
| C2 `<span/><div hidden></span>` before the header | `rc=0 \| Ran 4 tests in 0.009s \| OK` | `rc=1 \| Ran 4 tests in 0.003s \| FAILED (failures=2)` | `Lists differ: ['span'] != []` |
| C2b `<p/><div hidden></p>` | `rc=0 \| Ran 4 tests in 0.009s \| OK` | `rc=1 \| Ran 4 tests in 0.002s \| FAILED (failures=2)` | `Lists differ: ['p'] != []` |
| K1 `<span><div hidden></span>` | `rc=0 \| Ran 4 tests in 0.010s \| OK` | `rc=1 \| Ran 4 tests in 0.003s \| FAILED (failures=2)` | `['html', 'body', 'span', 'div'] != ['html', 'body']` |

The assertion messages are from the identical working-tree bytes.

At 30fc3379, re-run by me: C1, C1b, C2 and C2b were `rc=1 … FAILED (failures=2)`, and K1 was `rc=0 … OK`. This matches door 4879.

Controls and extra cases on the 8ce9e4ce export:
- **K2** (`opacity:0`): `rc=0 | Ran 4 tests in 0.009s | OK`. It stays named, as instructed.
- **K3** (`style="display:none"`): `rc=1 … FAILED (failures=2)`, before and after.
- **C1c** (mine), `style="--a:'/*';display:/**/none;--b:'*/'"`:
  - OK at 30fc3379 and at 37608dc4, so the hole existed before cure 3.
  - `rc=0 | Ran 4 tests in 0.010s | OK` under your literal "either form" rule.
  - `rc=1 | Ran 4 tests in 0.002s | FAILED (failures=2)` after this commit.
- **C3** (mine), the safety-line's `</div>` removed and the tel:911 href made `#`:
  - `rc=1 … FAILED (failures=2)` at 30fc3379, at 37608dc4, and after this commit ("'tel:911' not found in {'/emergency-help', 'tel:555-0199', '#'}").
  - `rc=0 | Ran 4 tests in 0.010s | OK` under your literal "stop at any special" rule. There `</header>` is ignored and the header swallows #root's tel:911.
- **K1b** `<p><div hidden></p>` and **K1c** `<b><div hidden></b>` (mine): OK at both earlier revisions; `rc=1 … FAILED (failures=2)` after.
- The literal-rule variant also refuses the five named cases, and leaves the 65 earlier cases unchanged. Logs: `c4-literal.log`, `literal-65.log`.

**jsdom agrees** (FD-PM and FD-PE only, on the cured tree, `scratchpad/4864/web.py`). Each of the following gave `Test Files  2 failed (2)` / `Tests  2 failed (2)`:
- C1c: "→ DIV  is hidden: expected [ 'header' ] to deeply equal []".
- C3: "→ expected [ '#', 'tel:555-0199', …(1) ] to deeply equal [ 'tel:911', 'tel:555-0199', …(1) ]".
- K1, K1b, K1c: "→ DIV  is hidden: expected [ 'div' ] to deeply equal []".

So the spec parser hides the header, or drops tel:911, in every case where the checker now says red.

## The 65 earlier cases
- On the 8ce9e4ce export, 49 of 65 are red. Compared with cure 3's final.log, the changed list is `[]`.
- 0 BADCASE in either log.
- Under 3.12.14 (`c4-py312.log`) and 3.9.6 (`c4-py39.log`), not one of the 76 cases (65 + 11) differs from 3.14.3.

## Commands and verbatim results (in W, on bytes identical to 8ce9e4ce)
- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_member_surface_floor -v`, run through `scratchpad/4864/run_mod.py` so there is no `cd`: exit 0, `Ran 4 tests in 0.015s` / `OK`.
- The same under `/opt/homebrew/bin/python3.12`: exit 0, `Ran 4 tests in 0.011s` / `OK`.
- `python3 -m unittest packages.spine.tests.test_suite_integrity -v`: exit 0, `Ran 6 tests in 39.175s` / `OK`.
- `npm --prefix W/web test`, three runs:
  - run 1: exit 0, `Test Files  15 passed (15)` / `Tests  407 passed (407)`, 31.00s;
  - run 2: same, 30.87s;
  - run 3: same, 30.67s.
- `npm --prefix W/web run build`, which runs `tsc -b && vite build`: exit 0, `✓ built in 125ms`.

These ran before the commit, on the working tree. `git status` showed only this file modified, and the commit is those bytes. The case re-drive afterwards used the fresh export of the commit.

## What you asked that I did differently, and why
1. **Style rule.** "Either form" is replaced by "whitespace-stripped form, plus refuse any `/*`". The literal rule leaves C1c green, measured. Mine refuses everything the literal rule refuses, and C1c.
2. **End-tag rule.** Your rule ("ignore an end tag whose match lies below a special") is kept, with one refinement: block end tags in `_CLOSES_IN_SCOPE` close past other specials. Without that refinement, C3 turns from red to green, measured, which would be a new weakening.
3. **Extra cases and runs.** C1c, C3, K1b and K1c are mine. I also ran the literal-rule scratch variant and the FD-PM/FD-PE runs for those cases. All are disclosed above.

## Open concerns
- K2 (`opacity:0`), `var()`, CSS escapes and the cascade stay named ceilings. The upgrade named in the code is "refuse any `style` in the header". I did not take it, because it would cure K2, which you said to leave, and would change X02.
- The end-tag model is a named subset of HTML's tree builder. A case outside it (for example, a scope boundary such as `<table>` inside the header) is reasoned, not measured. FD-PM's spec parser is the backstop.
- My X05 concern from cure 3 (an aliased provider inside main.tsx) is still open and outside this cure.
- This is a ruling-64 checker change. It needs its doors, and they should be handed C1c, C3, K1b and K1c besides door 4879's cases.

## Revert
Append-only, on the branch:
`git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848" revert --no-edit 8ce9e4ce564bc78196dff45f57f79db1a32790c4`

To undo cure 3 as well, append to the same command: `37608dc4d89a49bf05d65ff3b5b70269bbef9183 064a766a02bbf88dbf4297be8ad0ed9ebee3123e e697a09ee0208e93b23014be605cb18599efb7e3 ae66b7516738fa2ba176638c50d69fbbb9118c9a 17d5193fc846dedf4bea1fa6f69795a2fe5c0822`.

**Branch sha pushed: none.** The local head is 8ce9e4ce564bc78196dff45f57f79db1a32790c4, and the branch has no upstream.

Logs are in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4864/`:
- `c4-before.log`, `c4-new.log`, `c4-65.log`, `c4-py312.log`, `c4-py39.log`;
- `c4-literal.log`, `literal-65.log`, `c4-pm.log`;
- `c4-w-*.log`.

No walled path was opened, and the door's scratch was only read and copied.
