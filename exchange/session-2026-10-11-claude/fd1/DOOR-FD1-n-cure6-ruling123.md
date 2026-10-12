*Saved verbatim by the orchestrating hand from worker 4906's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:04 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR-FD1-n: the second door under ruling 123 over FD-1 cure 6 (worker 4906)

**Report file: NOT SAVED.** My harness forbids a sub-agent writing report `.md` files, and doors 4879 and 4893 made the same call. The root should save this text verbatim to `exchange/session-2026-10-11-claude/fd1/DOOR-FD1-n-cure6-ruling123.md`.

**Subject.** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-4848`, HEAD `0bd5164df217ca3a2ca481a0e92c8ba5cbf311fd`. The delta is `git diff --stat 6d3df41b9 0bd5164df`: one path, `packages/spine/tests/test_member_surface_floor.py`, 75+/83−.

**Clock:** 05:50–06:00 IST, 2026-10-11, from `date`.

**Footprint:**
- `git -C W status --porcelain --ignored` printed the same 4 ignored entries before and after my runs (`web/.cache/`, `web/dist/`, `web/node_modules/`, `web/tsconfig.tsbuildinfo`). There was no tracked change.
- Every experiment ran on `git archive` exports under `scratchpad/4906/` (`old` = 6d3df41b9, `new` = 0bd5164df).
- The case files are copies:
  - from `4864/` (`drive.py`, `cases.py`, `cases4.py`, `dcases.py`, `door4877_*`, `qcases.py`, `ycases.py`, `cmp6.py`, `run_mod.py`);
  - from `4893/` (`mine.py`, `dom.cjs`, `web_probe.py`).
- `door4893_mine.py` is byte-identical to 4893's `mine.py` (`diff` rc=0). `door4892_probes.py` differs from 4892's `probes.py` only in the import line (`diff`: line 58).
- Nothing was fetched or pushed, and no walled path was opened.

## THE ANSWER: YES. It binds no unreviewed bytes, but it weakens the instrument

### Bind unreviewed bytes: NO

**(a) The skeleton pin.** `_SKELETON` is at checker :242–246. I parsed it from the source with `ast`. An independent `HTMLParser` (`4906/skel.py`) derived the tokens of the branch's `index.html` through `id="root"`:
- `python3` prints `3.14.3 len 30 equal True`.
- `/opt/homebrew/bin/python3.12` prints `3.12.14 len 30 equal True`.
- The list is `['!doctype html', 'html', 'head', 'meta', 'meta', 'title', '/title', '/head', 'body', 'header', 'div', 'strong', '/strong', 'strong', 'a', '/a', '/strong', 'strong', 'a', '/a', '/strong', 'a', '/a', '/div', 'small', '/small', 'span', '/span', '/header', 'div']`.
- `git rev-parse <rev>:web/index.html` gives `2bfb69ff5303…` at 30fc3379e, 6d3df41b9 and 0bd5164df.
- `git diff --quiet 30fc3379e 0bd5164df -- web/index.html web/src/main.tsx` gives rc=0.
- `_SKELETON` is used once, at :345, against `page.tokens` from `INDEX` alone.

**(b) The main.tsx pin.**
- `_MAIN_SHA256` (:251) equals `shasum -a 256` of the exported main.tsx, `8f20baed…c14`.
- It also equals door D's line (`DOOR-FD1-d-ruling123.md:45`).
- The blob is `77970fb9265…` at all three revisions.
- `_MAIN_SHA256` is used once, at :471–474, against `(WEB / "main.tsx").read_bytes()`.

**What the checker imports and reads:**
- Imports are only `hashlib`, `pathlib`, `re`, `unittest` and `html.parser` (:112–116).
- Its roots are `WEB` and `INDEX` (:118–119).
- Its reads are at :331, :411, :450 (`WEB.rglob`), :472, :485, :506, :529 and :551.
- `git grep -nE 'os\.environ|getenv|subprocess|open\('` gives rc=1. There is no snapshot.

**(c) Sealed, canon and product files.**
- `git diff --name-only 6d3df41b9 0bd5164df` names only the checker. It is not in `SEALED` (`tools/session.py:108–121`).
- `git diff --quiet 6d3df41b9 0bd5164df -- web/` gives rc=0, so FD-PF and every product file are unchanged.

### Weaken the instrument: YES

**(a) Door 4893's probes, driven with its own text** (`ycases.py` → `door4893_mine.py`):
- Y1 at old: `rc=0 | Ran 4 tests in 0.010s | OK`. At new: `rc=1 | Ran 4 tests in 0.003s | FAILED (failures=2)`, "Lists differ: ['!do[87 chars]r', 'html', 'div', …".
- Y1b gives the same pair.
- Y3, Y3b, Y4, Y5 and Y7a go from rc=0 OK to rc=1 FAILED, each on the skeleton list.
- Y2 and Y7b become red by the pin. Those are false reds in the safe direction.
- Y6 stays green at new (`rc=0 | Ran 4 tests in 0.029s | OK`), which is right by the census.
- The verdicts under 3.12.14 are identical.

**(b) The union re-drive: 166 cases, 0 BADCASE.**
- Under 3.14.3, `cmp6.py l314 old new` prints `cases: 166 166`, `red->green: []`, `green->red (42)` and `red before: 98 red after: 140`.
- Under 3.12.14 it prints the same.
- Each revision's verdicts agree across the two interpreters on every case: no `DIFF` line from the per-file compare.
- **main.tsx's three regexes:** red→green is impossible by construction. They read only main.tsx. The unchanged main.tsx passed them, and any changed main.tsx now fails the sha256.

**Outside the union, a measured red→green on nine inputs (B1).**

## BLOCKING

**B1. The standing header's id can move to a second `<header>` placed after `#root`, outside the pinned skeleton. There, three of the removed checks no longer bite, and the checker passes a header whose links are inert or hidden.**

Two things combine:
- The pin fixes tag names through `<div id="root">`, but not attributes.
- The identity check at :366–370 compares only `(tag, ancestors)` to `("header", ["html", "body"])`. Its own comment says "The id sits on the pinned header", and its message says "`standing-safety` is not on the pinned header". Neither holds: nothing ties the found element to the skeleton's `header` token.

So a page can keep the skeleton's `<header>` without the id and add `<header id="standing-safety">` after `#root`'s `</div>`. The probes are `scratchpad/4906/zcases.py`, and every anchor matches once.

At 6d3df41b each of these was red:
- by the comment slice, which reached `#root`'s own comment (old :346–349);
- and, with that slice disabled in a scratch copy (`oldnc`), still red by the removed checks named below.

| Case | Edit | old (6d3df41b) | oldnc (slice off) | new (0bd5164d) | jsdom (`dom.cjs`) |
|---|---|---|---|---|---|
| Z0, Z0s, Z1, Z8 | id moved after `#root` (Z0s and Z8 also strip the skeleton header's numbers; Z1 adds `<!-- note -->` before it) | rc=1, "'<!--' unexpectedly found" | rc=0 | `rc=0 \| Ran 4 tests in 0.009s \| OK` | Z0s: parent BODY, three hrefs |
| Z2 | as Z0s, line inside `<template>` | rc=1 | rc=1, "<template> hides the standing header or a line in it" (old :386) | rc=0 OK | `"hrefs":[],"has911text":false` |
| Z3, Z9 | line inside `<noscript>` (Z9 copies the verbatim header block) | rc=1 | rc=1, "<noscript> hides…" (old :386) | rc=0 OK | vitest-jsdom: FD-PE "expected [] to deeply equal [ 'tel:911', …]" |
| Z4 | `<span><div hidden></span>` before it | rc=1 | rc=1, "['html', 'body', 'span', 'div'] != ['html', 'body']" (specials model, old :304–305) | rc=0 OK | `"parent":"DIV","hiddenAncestor":"DIV"` |
| Z5 | `<span><section hidden></span>` before it | rc=1 | rc=1, same with `section` | rc=0 OK | `"hiddenAncestor":"SECTION"` |
| Z1h, Z6, Z7 controls | comment wrap; header in template; header in noscript | rc=1 | rc=1 | rc=1 | — |

- **Interpreters.** All 20 old/new verdict lines are identical under 3.12.14 (`diff` rc=0 for Z0–Z7). For Z8 and Z9, 3.12.14 printed the same four verdicts.
- **What a member would see.** main.tsx:8 sets `standingSafetyPresent` to `getElementById('standing-safety') !== null`. That is true for the moved header, so after mount the frame stays silent. In Z2, Z4 and Z5, jsdom's spec parser shows the header present by id but with no links (template) or under a hidden ancestor.
- **Why this is YES.** These are the species door 4893's B1 refused. Checks the instrument held — the `template`/`noscript` term, the special-element end-tag model and the comment slice — lose their force from an undisclosed gap between what :366 claims and what it checks. Nothing in the checker compensates.

**Cure options for the hand to dispatch (I made nothing):**
- Require the found header to be the skeleton's: for example `header["tok"] == _SKELETON.index("header") + 1`, or that its token lies inside the pinned prefix. Then the header and its whole inside are pinned, and the removed checks are implied again.
- Then re-drive the 166 cases plus Z0–Z9. All nine Z inputs above must turn red, and nothing may go from red to green.

## Advisory

- **A1. The gate still refuses every Z input I tried, so as far as I measured nothing reaches a person. What is lost is the checker's redundancy, which is a question of severity.**
  - I ran `4906/zweb.py` (a copy of 4893's `web_probe.py`) on a 0bd5164df export with FD-PM, FD-PE and FD-PF:
    - N0 passes, `Tests 3 passed (3)`;
    - Z0s fails 3 of 3, partly on FD-PF's "exactly one standing banner… got 2";
    - Z2 fails 3 of 3;
    - Z4 fails 3 of 3, including "DIV is hidden";
    - Z8 fails 1 and passes 2;
    - Z9 fails 2 and passes 1.
  - Under ruling 28 there is no override below the founder.
- **A2. The maker's report understates what was deleted, and its comment and message overclaim.**
  - The "Deleted" list in `M-FD1-6-cure6-report.md` (lines 25–30) omits the hide walk's `el["tag"] in ("template", "noscript")` term (old :386). It lists "Kept: The hiding attributes".
  - The comment at :366 and the message at :370 claim a binding the code does not make.
- **A3. The maker's split is mis-counted, though its total is right.**
  - The list headed "Holes closed (21)" holds 26 names.
  - The "Count note" says the groups sum to 41; 26 + 16 = 42.
  - That matches my `cmp6.py` count of 42 on both interpreters.
- **A4. Y2, Y6 and Y7b.** Y2 and Y7b are now red by the pin, which are false reds in the safe direction. Y6 stays green, measured. Y6 was a correction at f8f1b887, per door 4893's A3.
- **A5. "red→green: []" is a property of the 166 cases, not of the change.** Z0–Z9 show the difference. The register should not state the empty list generally. A third door should be handed Z0–Z9.

**Further checks I ran, all as required:**
- The four `def test_` names are identical (`diff` of `grep -oE 'def test_\w+'`, old :484/:499/:532/:551 against new :476/:491/:524/:543).
- The skip grep matches only comment or message text: :376 ("CSS skips a") and :541 ("has no exception for a route").
- An `ast` walk finds `Try nodes: 0` and no decorators on the tests.
- The checker in W, through `run_mod.py` with no `cd`:
  - `python3`: rc=0, `Ran 4 tests in 0.012s` / `OK`;
  - `/opt/homebrew/bin/python3.12`: rc=0, `Ran 4 tests in 0.010s` / `OK`.
- `test_suite_integrity`: rc=0, `Ran 6 tests in 38.683s` / `OK`.
- `npm --prefix W/web test`, run once: rc=0, `Test Files  16 passed (16)` / `Tests  408 passed (408)`.

## Could not verify

- **Real-browser behaviour.** For `<noscript>` with scripting on (Z3, Z9) I relied on vitest's jsdom and the HTML spec. I used no browser.
- **CI's Linux Python 3.12.** I used local 3.12.14.
- **Whether a relocation variant also evades FD-PM, FD-PE, FD-PF and the other 405 web tests.** I tried five variants against three files only and did not search further.
- **The reviews of record for index.html and main.tsx.** I matched blob ids and door D's hash and did not re-trace the reviews.
- **Runs, disclosed:**
  - 664 union case runs (166 × 2 revisions × 2 interpreters);
  - 98 Z case runs, including 10 on `oldnc`;
  - 2 skeleton derivations;
  - 1 jsdom parse of 6 pages;
  - 6 vitest runs on scratch exports, each with a scratch `node_modules` of per-entry links to W's targets.
- **What the runs in W wrote.** They wrote only into the already-ignored `web/.cache`, `web/dist` and `web/tsconfig.tsbuildinfo`.

REFUSED
