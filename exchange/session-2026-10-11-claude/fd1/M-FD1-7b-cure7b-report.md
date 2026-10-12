*Saved verbatim by the orchestrating hand from worker 4912's second SubagentHandback message (cure 7b; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:54 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

M-FD1-7b, round 2. Maker 4912.

**Where the work is.** Worktree W = /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure7, branch `claude/fd1-web-4912`.
- Built on `3869bdd17d0405ae7be89cfbe8701fb494fc4a76`.
- Clock from `date`: 06:43:35 to 06:53:44 IST.
- Nothing pushed or fetched. I did not run `session.py`, the oracle, or any `npm install`, and opened no walled path.

## The two commits
1. **`fb5ef89961b605b83f66f22e6bcd38fa91e3d8d3`**, "the floor's 911 tooth looks inside the standing header". numstat `16 13`.
2. **`cd3921f6d1e4b29cd31bd8ce722a5a12b82a40d4`** (the tip), "the floor refuses a source that branches on the build or test mode". numstat `26 2`.

- From `3869bdd17` to the tip: `42 15`. From `0bd5164df`: `81 176`, all on `packages/spine/tests/test_member_surface_floor.py`.
- At the tip the file is 524 lines, sha256 `4dba4a27a168339f`.
- Both commits carry the `Claude-Session` and `Co-Authored-By` trailers.

## Assertion count is 26, not the 27 you expected
- The whole-page `assertIn` was replaced by the sliced one, not kept beside it. If the slice holds `tel:911`, the page does, so keeping both would add an assertion with no signal.
- AST count: 25 at `3869bdd17`, 25 after commit 1, **26 at the tip**. The old line removed is :279. The lines added are :294 (the sliced tooth) and :370 (the mode tooth).
- Still 4 test methods.

## 1. The sliced 911 tooth
- The id-once tooth now runs first. Then `i = raw.index(b'id="standing-safety"')`, and `assertIn(b'href="tel:911"', raw[i:raw.index(b"</header>", i)], "the standing header carries no tel:911 link")`.
- **Red first.** S2b drops only the header's `tel:911` and re-pins. On `3869bdd17`'s export: `rc=0 | Ran 4 tests in 0.008s | OK`. After: `rc=1 | Ran 4 tests in 0.001s | FAILED (failures=2)`, `AssertionError: b'href="tel:911"' not found in b'id="standing-safety">\n      <div class="safety-line" …`.
- **Unchanged cases.** S0 (no change) and S5 (a lawful edit, re-pinned) are `rc=0 OK` before and after. S1 (one byte), S2 (every `tel:911` dropped, re-pinned), S3 (a second id) and S4 (the id removed) are rc=1 before and after.
- All three interpreters (3.14.3, 3.12.14, 3.9.6) agree on every line.
- **S2c is the new ceiling, and it passes the teeth.** I moved the id to a `<header>` wrapped around `#root`'s fallback `<main>`, stripped the static header of its id and its `tel:911`, and re-pinned. `rc=0 | Ran 4 tests | OK` on all three. The web suite refuses that page: `Tests  3 failed | 405 passed (408)` (FD-PF, FD-PM, FD-PE).
- The `ponytail:` comment now says S2c passes and names the upgrade ("require the id before `<div id="root">`"). I built nothing more.

## 2. The mode tooth
Inside the census loop, any shipped source that names `import.meta.env` or `process.env.NODE_ENV` is collected, and `assertEqual(modes, [], "a source branches on the build or test mode; the gate would then test a different app than the one served")`.

**Two deliberate departures from your brief. The census rule is stricter than your list.**
- **It reads raw text.** `_strip_comments` ends a line at any `//`, including one inside a string, so a stripped read could hide the branch after a `'//'` on the same line.
- **It uses the census's own file set:** `.ts`, `.tsx`, `.js` and `.jsx`, with only `*.test.tsx` exempt. That is the one name vitest collects (`vitest.config.ts`: `include: ['src/**/*.test.tsx']`). Your list exempted `*.test.*` and `*.fixture.*`, which reopens door 4858's G05: a production file named like a test.
  - Witness Zc5 is `router.tsx` importing a new `boot.test.ts` that holds the patch. At `3869bdd17` it is `rc=0 OK`; at the tip it is `rc=1`, `AssertionError: Lists differ: ['boot.test.ts'] != []`.
  - `git grep` finds neither name anywhere under `web/src`, tests and fixture included, so the stricter set has no false positive today.

**Red first (all three interpreters agree):**

| case | at `3869bdd17` | at the tip |
|---|---|---|
| Zc1 | `rc=0 OK` | `rc=1`, `AssertionError: Lists differ: ['SafetyLine.tsx'] != []` |
| Zc2 | `rc=0 OK` | `rc=1`, `AssertionError: Lists differ: ['router.tsx'] != []` |

**The limits section** now says that past the two pinned files the floor reads `SafetyLine.tsx` and `router.tsx` for the frame and the routes, and every shipped source for the census, which carries this one rule. It names the ceiling: a branch spelled another way (`import.meta['env']`, `globalThis`, a vite `define`, a config file) is not caught. The same ceiling is in a `ponytail:` comment.
- **Wording deviation:** your "the one thing the floor reads outside" would be false, because the route tests also read `router.tsx`.

## Re-drive
The 258 cases include Zc1 and Zc2. Runs were on fresh `git archive` exports under 3.14.3, 3.12.14 and 3.9.6, with 0 BADCASE.
- The working-tree runs and the tip export's runs agree on 258 of 258 cases and 9 of 9 sabotages, on every interpreter.

**Round 2 alone (`3869bdd17` to the tip), identical on all three:**
- Red goes 238 to 240.
- **red→green: `[]`.**
- green→red is exactly Zc1 and Zc2.
- Of the 44 cases that edit only other files, nothing else moved. The 214 cases that edit `index.html` or `main.tsx` all stay red.
- The interpreters disagree on no case, before or after.

**All of cure 7 (`0bd5164df` to the tip):**

| interpreter | red, before → tip | green→red | red→green |
|---|---|---|---|
| 3.14 | 183 → 240 | 57 | `[]` |
| 3.12 | 184 → 240 | 56 | `[]` |
| 3.9 | 178 → 240 | 62 | `[]` |

- 18 cases stay green: the earlier 20, minus Zc1 and Zc2.
- The interpreters disagreed on 1 case (3.12) and 13 cases (3.9) at cure 6; they now disagree on none.

## Runs in W at the tip
For these runs `web/node_modules` was a real directory of 113 per-entry links, removed afterwards.

| run | exit | result |
|---|---|---|
| checker, 3.14.3 | 0 | `Ran 4 tests in 0.015s` / `OK` |
| checker, 3.12.14 | 0 | `Ran 4 tests in 0.014s` / `OK` |
| `test_suite_integrity` | 0 | `Ran 6 tests in 38.683s` / `OK` |
| `npm --prefix web test` | 0 | `Test Files  16 passed (16)` / `Tests  408 passed (408)` |
| `npm --prefix web run build` | 0 | `✓ built in 122ms` |

- Blobs are unchanged against `0bd5164df`: `web/index.html` `2bfb69ff`, `web/src/main.tsx` `77970fb9`, `web/src/FrontDoor.fallback.test.tsx` `517865f4`. `git diff --quiet … -- web/` gives rc=0.
- The final `git status --porcelain --ignored` shows only `web/.cache/`, `web/dist/` and `web/tsconfig.tsbuildinfo`, with 0 tracked changes.

## Disclosures
- **A log collision in round 1.** `sab-c7b-python3.log` holds only the 3.9.6 run, because `python3` and `/usr/bin/python3` produced the same file name. The round-1 verdicts I reported were read from each run's printed output, not from that file. In round 2 every log is labelled by interpreter version.
- **Extra runs:** one full-suite run on the S2c page.

## Revert
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure7 revert --no-edit cd3921f6d1e4b29cd31bd8ce722a5a12b82a40d4 fb5ef89961b605b83f66f22e6bcd38fa91e3d8d3`

Or leave the branch at `3869bdd17`, or do not fast-forward to it.

**Branch sha pushed: none.** The local head is `cd3921f6d1e4b29cd31bd8ce722a5a12b82a40d4`. Logs are in `scratchpad/4912/`.
