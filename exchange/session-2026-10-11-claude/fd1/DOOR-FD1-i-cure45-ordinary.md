# DOOR-FD1-i: the ordinary door over FD-1 cures 4 and 5 (worker 4891)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Report file: NOT SAVED.** My harness instructions forbid a sub-agent writing report `.md` files, so I did not try to write `…/exchange/session-2026-10-11-claude/fd1/DOOR-FD1-i-cure45-ordinary.md`. This text is the whole report.

**Subject.** Branch `claude/fd1-web-4848`, W = `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848`.
- HEAD was `6d3df41b9ad0e8e331bd6af9e33fd3a6de6b9864` at the start and at the end.
- `git status --porcelain` printed 0 lines at the start and at the end.
- Clock (`date`): 05:17:01 to 05:33:05 IST, 2026-10-11.
- I read THE_HANDOFF §8 and its index, doors h, f and g, and the maker's cure-4 and cure-5 reports, in that order.

**How I ran things.**
- Every case ran on a fresh `git archive` export in `scratchpad/4891/` of four revisions: r30 = 30fc3379e, r376 = 37608dc4d, r8ce = 8ce9e4ce5, r6d3 = 6d3df41b9.
- Checker sha256 by export: r30 `150cf603…`, r376 `ff645292…`, r8ce `f53fb090…`, r6d3 `b4bec1b1…` (627 lines).
- The drivers are copies of maker 4864's `drive.py`, `cases.py`, `cases4.py`, `dcases.py`, `web.py` and door 4877's two case files. `cmp` shows them identical to the doors' originals.
- My own drivers: `all116.py`, `mine.py`, `fdpf.py` and `cmp116.py`.
- Web runs used a scratch `node_modules` of per-entry links, exactly as earlier doors did.

## Mandate, item by item

**1. The delta.**
- `git diff --numstat 37608dc4d 6d3df41b9` gives `59 16 packages/spine/tests/test_member_surface_floor.py` and `35 0 web/src/FrontDoor.fallback.test.tsx`. `--name-only` gives exactly those two paths.
- Per commit: 8ce9e4ce `49 13`, f8f1b887 `4 2`, ab2e179d `6 1` (all three on the checker), 6d3df41b `35 0` (the new FD-PF file).
- Branch against main: `git diff --numstat a2eed0dfb 6d3df41b9 | awk` gives `+1405/-155, 16 paths`. The merge-base is `a2eed0dfb`.
- Sealed set: main's `SEALED` (`tools/session.py`:108–121) holds 12 paths, and neither delta path is among them. Neither path is canon.
- These files have the same blob at 37608dc4d and 6d3df41b9:

| File | Blob |
|---|---|
| `index.html` | 2bfb69ff |
| `main.tsx` | 77970fb9 |
| `SafetyLine.tsx` | 165b5eaf |
| `router.tsx` | 255fa4f7 |
| `ReportPage.tsx` | 3d9d63b3 |
| `FrontDoor.fixture.tsx` | 8a509ecf |
| FD-PM | 9c1e5ecd |

So no product React file, no bound file and no `index.html` changed.

**2. Door 4879's B1 is cured on its named inputs.** Python 3.14.3, first assertion verbatim:

| case | r376 | r6d3 |
|---|---|---|
| C1 | `rc=0 \| Ran 4 tests in 0.010s \| OK` | `rc=1 \| FAILED (failures=2)`, "True is not false : <header> hides the standing header or a line in it" |
| C1b | `rc=0 … OK` | `rc=1 … FAILED (failures=2)`, same message |
| C2 | `rc=0 … OK` | `rc=1 … FAILED (failures=2)`, "Lists differ: ['span'] != []" |
| C2b | `rc=0 … OK` | `rc=1 … FAILED (failures=2)`, "Lists differ: ['p'] != []" |
| K1 | `rc=0 … OK` | `rc=1 … FAILED (failures=2)`, "Lists differ: ['html', 'body', 'span', 'div'] != ['html', 'body']" |
| C1c | `rc=0 … OK` | `rc=1 …`, "<header> hides…" |
| K1b | `rc=0 … OK` | `rc=1 …`, "['html', 'body', 'p', 'div'] != …" |
| K1c | `rc=0 … OK` | `rc=1 …`, "['html', 'body', 'b', 'div'] != …" |
| K2 (`opacity:0`) | `rc=0 … OK` | `rc=0 \| Ran 4 tests in 0.010s \| OK` (a named ceiling) |
| C3 | `rc=1 …`, "'tel:911' not found in {…'#'} : the standing header no longer links tel:911" | `rc=1 …`, same message |

- **C3 is red at all three revisions.** It is also red at r30 and r8ce with the same message, which is what `_CLOSES_IN_SCOPE` exists to keep.
- **At r30:** C1, C1b, C2 and C2b are red; K1, K1b, K1c and C1c are `OK`. That matches door 4879.

**The cure-4 rules, read whole** (checker at r6d3):
- **Style.**
  - `:384` strips whitespace, and `:389` refuses any `/*`.
  - It would refuse any inline style containing `/*` on the header, its ancestors or its descendants: a commented declaration, or `url(/*…)`.
  - None exists today: `index.html` holds 0 `style=` attributes (`grep -c`), and N0 is `OK`.
- **Self-closed non-void elements.**
  - `:283–296` marks them, and `:354–357` refuses them.
  - The only self-closed tags in `index.html` are the void metas at :4 and :5.
  - Controls at r6d3: D19 (svg `<path …/>` in the header) `OK`; D21 (`<br/>`) `OK`.
- **End tags.** `_SPECIAL` and `_CLOSES_IN_SCOPE` are at `:243–246` and `handle_endtag` at `:298–306`. The model is honest about its own limits (`:240–242`, `:90–93`), but it opens one new red→green; see A1.

**3. Cure 5.**
- **D38.** r376 `rc=0 | Ran 4 tests in 0.011s | OK`. r6d3 `rc=1 … FAILED (failures=2)`, "{'SafetyLine.tsx': 1, 'main.tsx': 2} != {'SafetyLine.tsx': 1, 'main.tsx': 1}". It is also `OK` at r8ce and red at r30.
  - The regex `(?:\.Provider)*\b(?!\.)` (`:449–451`) still leaves `.Consumer` uncounted, by reading: after backtracking, `(?!\.)` fails.
- **S-A.**
  - At r376 and r8ce: "'<!--' unexpectedly found in '<!doctype html>…".
  - At r6d3: "[] is not true : the served page has no standing header: before any script runs there is no 911 line at all" (`:343–345`, asserted before the slice at `:346–349`).
  - S01, H01, H02 and H04 move to the same message. No return code changed.

**FD-PF, read whole (35 lines). It is honest.**
- What it does:
  - `:22` removes `#standing-safety`, and `:23` asserts it is gone.
  - `:24` runs the real `import('./main')`. There is no `vi.mock`.
  - `:25` waits for `#root main`.
  - `:27` requires `banners()` to have exactly length 1.
  - `:28` requires that banner to have `closest('#root')`.
  - `:29` runs a hard `lineContract` on its `.safety-line`. That checks the text, role, label and three hrefs, and that the line is shown (fixture `:99–110`).
- The setup matches FD-PM's: `staticDocument`, `closedFetch`, `errorLedger()` and `observeRoot` (`:17–20`, against FD-PM `:8–11`). The `finally` blocks are identical in shape (`:30–34`, against FD-PM `:183–190`).
  - The only difference: FD-PM passes `{ console: true }` because it navigates to `/console`. FD-PF's allowlist is narrower, admitting only `GET /api/intake/safety-posture`.
  - The BASE request ledger shows two safety-posture GETs and nothing else.

Full suite at r6d3, each a fresh web copy:
- BASE: `Test Files  16 passed (16)` / `Tests  408 passed (408)`.
- S-D, G03, X05 and D30, each: `Test Files  1 failed | 15 passed (16)` / `Tests  1 failed | 407 passed (408)`. The only FAIL is `src/FrontDoor.fallback.test.tsx > FD-PF…`, with "→ exactly one standing banner, the frame's own, inside #root: expected [] to have a length of 1 but got +0".
- At r376, BASE and the same four sabotages each give `Test Files  15 passed (15)` / `Tests  407 passed (407)`.

**Can FD-PF pass vacuously? No.** FD-PF file only, at r6d3:
- BASE: `Tests  1 passed (1)`.
- **M0, main.tsx renders `null`:** `Tests  1 failed (1)`, "→ expected null not to be null". `waitFor` timed out (tests 2.05s), so the wait goes red.
- **M1, main.tsx never mounts:** red, "exactly one standing banner … expected [] … +0".
- **M2, an added `console.error`:** red, "unclassified console errors: expected [ 'fictional door probe' ] to deeply equal []".
- **M3, an added fetch with a swallowed error:** red, "unexpected requests remain visible even if caught by product: expected [ '1: GET /api/fictional-door-probe' ] …".

So a network attempt or a console error fails FD-PF, as it does FD-PM (A4 has one note on the wait).

**4. The 116 cases on r376 and r6d3, under both interpreters.**
- The set: the maker's 65, door 4877's 40, and 11 C/K cases. `assert len == 116` with unique names.
- 0 BADCASE.
- Red count: 73 at r376, 83 at r6d3.
- **red→green: `[]`** under 3.14.3 and under 3.12.14.
- **green→red, 10 cases:** C1, C1b, C1c, C2, C2b, D38, D42, K1, K1b, K1c.
- 33 cases are green at both.
- The two interpreters disagree on 0 of 232 (case, revision) pairs.

**5. Runs in W at 6d3df41b.**
- Checker:
  - `python3` (3.14.3): exit 0, `Ran 4 tests in 0.014s` / `OK`.
  - `/opt/homebrew/bin/python3.12` (3.12.14): exit 0, `Ran 4 tests in 0.011s` / `OK`.
  - Both through `run_mod.py`, with no `cd`.
- `test_suite_integrity`: exit 0, `Ran 6 tests in 40.446s` / `OK`.
- `npm --prefix W/web test`, three runs. Each was exit 0 with `Test Files  16 passed (16)` / `Tests  408 passed (408)`, in 30.33s, 30.31s and 29.92s.
- `npm --prefix W/web run build` (`tsc -b && vite build`): exit 0, `✓ built in 101ms`. Outputs: `dist/index.html 1.84 kB`, `index-Ddrg0xJx.css 16.46 kB`, `index-BjptqEdK.js 354.51 kB`.

**6. Disclosure.**
- My `scan.py` (door 4877's, retargeted) ran main's `pii.non_fictional_pii` plus regexes for account paths, URLs, hostnames, IPv4, credential shapes and email.
  - It covered the **94 added lines** of the four commits (49+4+6+35) and found **0 hits**.
  - Positive controls are asserted in the script.
- Commit messages: the only hits are each commit's `Co-Authored-By:` trailer, CLASS email and hostname (the tool's no-reply address; value not printed). They are at 8ce9e4ce line 61, f8f1b887 line 23, ab2e179d line 24 and 6d3df41b line 32.
- Trailers on all four: `Claude-Session: libration-phase-1-784211` and `Co-Authored-By`.
- `Landing-Basis` occurrences across the four messages: **0**.

**7. Facts the landing message may claim, re-derived above:**
- the four commits and their numstats; the delta's two paths; branch against main `+1405/-155, 16 paths`;
- the product, bound and fixture blobs are unchanged;
- C1, C1b, C2, C2b, K1, C1c, K1b and K1c were `OK` at 37608dc4 and are FAILED at 6d3df41b; K2 is `OK` at both (named); C3 is red at 30fc3379, 37608dc4 and 6d3df41b;
- D38 went from OK to FAILED; S-A's first message names the missing header;
- FD-PF: the four sabotages went from `407 passed (407)` to `1 failed | 407 passed (408)`, FD-PF alone; the unsabotaged tree gives `408 passed (408)` three times out of three;
- checker `OK` under 3.14.3 and 3.12.14; integrity `OK`; build exit 0;
- across the 116 cases, none turned red→green, under both interpreters.

**What it may NOT claim:**
- "every spelling", or that the floor reads end tags "the way a browser does" (A1, A2);
- "nothing red turns green" as a general property, beyond the 116 named cases (R1, A1);
- that CI or Linux 3.12 passed;
- 3.9.6 agreement (I did not run it);
- anything about a real browser.

## BLOCKING

**None.**

## Advisory

- **A1. Cure 4's end-tag model opens one new red→green outside the 116-case set: R1.** R1 inserts `<span><div></span><b hidden></div></span>` before the served header (one edit, `mine.py`).
  - **Checker results:**
    - r30 and r376: `rc=1 … FAILED (failures=2)`, "Lists differ: ['html', 'body', 'b'] != ['html', 'body']";
    - r8ce and r6d3: `rc=0 | Ran 4 tests | OK`;
    - 3.12.14 agrees (r376 rc=1, r6d3 rc=0).
  - **Mechanism.** The new `handle_endtag` (`:298–306`) ignores `</span>` because a div is open. `</div>` then pops `b` and `div`, and `</span>` closes the span, so the header looks like a child of `<body>`.
    - In HTML, `b` stays in the list of active formatting elements and is **reconstructed, with `hidden`, at the first character inside the header**.
    - The old model was red by accident: its stray end tags left `b` on the stack.
  - **jsdom agrees** (FD-PM and FD-PE at r6d3): `Tests  2 failed (2)`, "→ DIV  is hidden: expected [ 'b' ] …" and the same for all three anchors.
    - Only `lineContract`'s hiding check catches it (fixture `:109`, via FD-PM `:29` and FD-PE `:19`). FD-PM's header-parent check does not.
    - So the gate still refuses R1, and by ruling 99's definition the checker had no unique signal on it.
  - **Why I do not block.** It reaches no person, and my blocking charge is behaviour or security.
  - **It is still the species door 4879 refused under B1** (a refusal the parent checker held, now passing). "Weaken the instrument" is ruling 123's second door's charge. **That door, over cures 4–5, should be handed R1** (and A2).
  - **A cure option, for the hand to dispatch:** refuse any end tag before or inside the header that does not close the current node. The served page is well-nested today, so it gives no false red. That one rule refuses R1, K1, K1b, K1c, R0 and T1 without modelling the tree builder.
- **A2. Pre-existing seams I measured open: `rc=0` at all four revisions, and each `Tests  2 failed (2)` in jsdom.**
  - R0 `<div><b hidden></div>`: formatting reconstruction, R1's root.
  - K1u `<span><ul hidden></span>`: `ul` is not in `_SPECIAL`, so K1 is closed only for the listed tags.
  - T1 `<div hidden><table></div>`: the table scope boundary. The maker reasoned about it but did not measure it.
  - F1 `<svg><foreignObject><div hidden/></foreignObject></svg>` and SV1 `<svg><div hidden/></svg>`: `:293` honours `/` for anything under svg, but HTML ignores it inside `foreignObject` and for breakout tags.
  - The module's "others may exist" (`:93`) covers all of these, and FD-PM and FD-PE hold them. None is a regression.
- **A3. The commit text, to be corrected in the landing message and not carried into it:**
  - 8ce9e4ce's subject, "reads … a page's end tags the way a browser does", overclaims (A1, A2).
  - f8f1b887's body says "8ce9e4ce had a red-to-green on D38". D38 was already `OK` at 37608dc4 (my run), so the red→green dates from cure 3 (door f's A3).
- **A4. FD-PF's wait at `:25` is satisfied by the static `<main>` at `index.html`:23 before React commits.**
  - Its verdict rests on `:27–29`. M1 shows those lines bite.
  - A late commit would make it red, which is the safe direction.
  - FD-PM `:38` has the same pattern.
- **A5. No `Landing-Basis:` paragraph yet (count 0).** The landing commit needs one.

## Could not verify

- **Real browsers.** R1 and A2 are reasoned from the HTML tree-construction rules and confirmed in jsdom's spec parser only.
- **CI.** I did not observe CI's Linux Python 3.12; I used local 3.12.14.
- **Python 3.9.6.** Not run. The maker's claim of 116/116 agreement under 3.9.6 is unverified by me.
- **Type-checking.** Not done for my sabotages (M0–M3, R1 and the rest) or for the four FD-PF witnesses.
- **Other oracle modules.** Not run, and the full oracle was not run.
- **Reviews of record for the product files.** Only blob equality with 37608dc4 was checked.
- **Extra runs, disclosed:**
  - 530 checker case runs;
  - 22 vitest runs in scratch: 10 full-suite, 5 FD-PF-only and 7 FD-PM+FD-PE;
  - in W: 2 checker runs, 1 integrity run, 3 suite runs and 1 build.
- **My writes into W's ignored files:**
  - `web/.cache/vitest/…/results.json`;
  - `web/dist/` (05:32:43);
  - `web/tsconfig.tsbuildinfo` (05:32:42);
  - `web/node_modules/.vite-temp` (touched).
- **A write in W that was not mine.** W's `web/dist` and `tsconfig.tsbuildinfo` already carried mtime 05:27:57, before my build. At 05:29 I saw another worker's vitest processes (scratch `4892`). That write was not mine, and I cannot attribute it.
- No walled path was opened, nothing was fetched or pushed, no container was started, and no `cd` was used in any chain.

SAFE
