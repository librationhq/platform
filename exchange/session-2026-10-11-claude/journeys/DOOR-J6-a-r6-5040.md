*Saved verbatim by the orchestrating hand from door 5040's round-6 SubagentHandback message (DOOR-J6-a round 6 under §4.8b, the ordinary door over J6's round 6, `a07e56a0b..76468cbbe`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:55 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5040, round 6 (§4.8b): the ordinary door's re-read of J6 round 6 (`claude/j6-recut-4956`, `a07e56a0b..76468cbbe`)

Worker 5040, report-only. I built none of J6. I made no edit, commit, push or fetch in W or any other repository, and ran no `gh`. Clock (`date`, IST): started Tue Oct 13 17:29:47, finished 17:54:22.

**Verdict: SAFE, no blocking finding.**
- **The refusal fix changes words only.** `release.py` changes only its fifth sentence, and the syntax tree with strings blanked is identical. The new sentence is true on every rendered card the refusal can reach.
- **Every red the brief names reproduced:** the kicker drift, J6-H10's own bite, σD on J6-H11, and σR2 on W-J6-17.
- **The changed witnesses are green** on the real code.
- **Every named module is green.** `test_governed_handoff` ran once, starting at a 1-minute load of 6.97.
- **No advisory.**
- **A miss of my own** is disclosed below.

## Opening (measured)

**W at 17:29:47 and at 17:54:20.**
- HEAD: `76468cbbe2e185a98998e4fb5e5ae5aeea48f511` both times.
- `git status --porcelain | wc -l`: `0` both times.
- `--ignored`: `!! web/node_modules/` only.

**The delta.**
- `git log a07e56a0b..76468cbbe` lists 4 commits: `03bd5512f`, `653872a97`, `a301cbc0b` and `76468cbbe`.
- The numstat matches the brief: CHECKER_CHANGES 44/0, test_overlay_release 98/3, release.py 9/3, Holds.test.tsx 7/1.

**Containers.**
- `docker ps -a … | grep -c 5040` read `0` at the start and at the close.
- `test_stale_clock` leaked my own `spine-intake-test-pg-5040`. I removed it by name with `docker rm -f -v` (exit 0); the count was back to `0`.

**Exports, under `<scratchpad>/5040/r6/`.**
- `git archive 76468cbbe` with `:!sheets :!exchange/founder-lane :!exchange/sealed-lane :!*DOSSIER* :!crucible/ANSWERS* :!*.env :!.env`. Its listing holds 0 walled names.
- Three copies: pristine, working, and an indexed copy (`git init` and `git add -A` in scratch, never committed). The indexed copy holds 1768 tracked files, the same as the archive, and 0 walled paths.
- After each sabotage I restored the file and checked it with `cmp` (exit 0). At the end, `diff -r -q -x node_modules` of the working copy against the pristine copy exited 0.
- All of `r6/` is deleted, `node_modules` included (`ls` → "No such file or directory").

**Walls.** I opened no walled path.

**Load (`uptime`).**
- 7.87 at the start.
- `test_governed_handoff` started at 6.97 (≤ 10, so it ran once) and ended at 10.44.
- 12.21 when the five witnesses ran; nothing went red.

**Disclosures.**
1. **A miss of my own.** In rounds 2 to 5 I read the "neither" refusal and drove it on the pre-M5a, report-less and other-channel cards. I never checked its last clause against the late-render card W-J6-5 drives. On that card the claim the clause made was false: in its round-2 and round-3 form ("…the member surface's rendered deflection, not a recorded one"), its round-4 form, and its round-5 form ("that showing is the contact attempt"). Door 5042 caught it in round 5. I did not catch it in any round.
2. **The brief's label for my A1.** It describes my round-5 A1 as "J6-H9's absence-only assertion". My A1 was in fact that J6-H10's recorded red did not show J6-H10's own bite. The J6-H9 point was door 5042's A3. Commit `653872a97` answers both.
3. **One extra run.** The brief's module list leaves out `test_overlay_release`, where the changed witnesses live. I ran those five witnesses green as named tests, not the whole module.

## 1. My A1 and the J6-H9 pin (`653872a97`)

**The drift, re-driven.** I changed the kicker to "escalation · the handoff remains unconfirmed past its clock" in the export.
- The whole vitest suite gave `Tests  3 failed | 381 passed (384)`. The three are J6-H8, J6-H9 and J6-H10.
- J6-H9 failed with `AssertionError: expected 'escalation · the handoff remains unco…' to be 'escalation · the handoff went unconfi…' // Object.is equality`.
- J6-H9's other check, `not.toContain('is unconfirmed')`, would still pass under this drift; the new `toBe` is what catches it.

**J6-H10's own bite, re-driven.** I suppressed the task row's mark whenever an overlay row shows ("one mark per panel").
- Only J6-H10 failed: `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of 2 but got 1`, `Tests  1 failed | 383 passed (384)`.
- The round-6 note now carries this as J6-H10's bite, replacing the round-5 red that J6-H8 also catches. **My round-5 A1 is cured.**

I restored the file after each drive (`cmp` exit 0).

## 2. B1's cure, read as the ordinary door

**What moved in `release.py` (+9 −3).**
- Only the fifth sentence: "When a page showed a better door, that showing is the contact attempt, and no other is recorded." became R6-1, "Once a page has shown a better door, no further attempt is recorded here."
- A dated comment was added.
- With every string literal and f-string blanked, the syntax tree at `a07e56a0b` and at the tip is identical (`True`), and so are the f-string expressions. So no condition, order or status moves.

**Is R6-1 true?** The branch is raised when a card is not wholly texted and `web_unrendered` returns `None`. That covers three shapes: no report; a report from another channel; a web card with the member surface's seal or contact staged.
- For a rendered card, the act refuses every further attempt, so "no further attempt is recorded here" holds. That covers a normal render, a render after a recorded attempt, and the pre-M5a seal.
- For the other two shapes, the sentence is a conditional ("Once a page has shown…") and asserts nothing false about them.
- The first four sentences stand.

**The witnesses.**
- W-J6-5 now pins "no further attempt is recorded here" and checks that "is the contact attempt" is absent.
- It reads the record beside the sentence, ordered by staging: `['redirect.contact_attempted:human_recorded', 'redirect.deflection_sealed']`. That is the true record of the late-render card: the human's attempt, then the page's seal.
- W-J6-6 is re-pinned to the same phrase.

**Red-first and green.**
- The maker records the red as `'no further attempt is recorded here' not found in 'A contact attempt is recorded here for two kinds of card. …'`.
- On the real code, W-J6-5, W-J6-6, W-J6-9, W-J6-14 and W-J6-17 together gave `Ran 5 tests in 343.155s` / `OK`.

## 3. Door 5041's A1, witnessed (`a301cbc0b`)

**Read.**
- **W-J6-17:**
  - dean-rivera claims and records three attempts, and is deactivated at +60 s (a direct fixture).
  - The second fictional seat re-claims, then records one attempt at the re-claim's +60 s.
  - A fixture check holds that attempt under two minutes old.
  - The beat at the re-claim's +125 s, with no organ error, must open no task.
- **W-J6-14, extended:** the task is answered, the page renders late (machine render, `200`), one beat runs, and there must still be one task. A render is not a human-recorded attempt, so it does not re-arm the clock.
- **J6-H11:** asserts `queryAllByText('DRAFT, not locked')` has length 0 on the incumbent rendered row.

**Re-driven (two of the three).** Each was restored afterwards (`cmp` exit 0).
- **σR2** (the attempt read loses `AND s.created_at >= k.at`) → W-J6-17 fails at `test_overlay_release.py:2236` with `AssertionError: Lists differ: ['handoff_unconfirmed'] != []`, `Ran 1 test in 205.090s` / `FAILED (failures=1)`. This matches the maker.
- **σD** (the overlay row's mark condition set to `true`) → J6-H11 fails with `AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1`, `Tests  1 failed | 43 passed (44)`. This matches the maker.
- **σV** on W-J6-14 was not re-driven by me. That red, `['handoff_unconfirmed', 'handoff_unconfirmed'] != ['handoff_unconfirmed']`, is the maker's.

**Green on the real code:** W-J6-14 and W-J6-17 passed in the five-test run above, and J6-H11 in vitest.

## 4. The multisets and the note

**My own AST walk** (same definitions as before):
- Test methods and helpers: 32/24 → **33/24**.
- Assertion calls in test methods: 296 → **309**.
- TSX statements: 120 → **122**; `it(` lines stay at **38**.

**Nothing is removed or narrowed.**
- No def is removed.
- The only Python calls lost are the two `'that showing is the contact attempt'` pins, in W-J6-5 and W-J6-6. Each is replaced by `'no further attempt is recorded here'`, which pins the new sentence. W-J6-5 also gains an absence check and the record read, and so is stronger.
- W-J6-14 gains 4 calls and W-J6-17 adds 7.
- The TSX side loses 0 statements and adds 2: J6-H9's `toBe` and J6-H11's zero-mark count.
- My lists equal the note's Python and TSX blocks line for line.

**The note (`76468cbbe`).**
- It is append-only: CHECKER_CHANGES is 44/0, and nothing above it is edited.
- The quotations each find a match (`grep -c -F`; the last line of each report checked as well):
  - 5042's "**Verdict: REFUSED, on one sentence, and a different one from round 4.**" → 1;
  - 5042's "**I missed this earlier.** … and I did not catch it in any of them." → 1;
  - mine, "**Verdict: SAFE, no blocking finding.**" → 2 (the phrase occurs twice in my report), last line `SAFE`;
  - 5041's "RULING 123: not engaged (measured)" → 2, last line `SAFE`.
- Every red is present: `03bd5512f`'s, J6-H9's drift, J6-H10's own bite, σR2, σV and σD.
- R6-1 is verbatim (14 words).
- The revert order (`76468cbbe` then `a301cbc0b 653872a97 03bd5512f`) equals `git log` newest first.
- No line carrying ⚑ or ⌁ is added or removed (`grep -c` → 0).

## 5. Modules and checks

Every module ran once, one per shell call, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5040`, from the pristine export unless marked "indexed copy".

| Check | Result |
|---|---|
| `test_governed_handoff` | `Ran 91 tests in 650.190s` / `OK` (1-min load 6.97 at start, 10.44 at end) |
| `test_deflection_channel` | `Ran 12 tests in 17.609s` / `OK` |
| `test_stale_clock` | `Ran 21 tests in 17.356s` / `OK`; leaked container removed by name |
| `test_human_act_actor` | `Ran 10 tests in 17.746s` / `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 23.710s` / `OK` |
| `test_console` | `Ran 54 tests in 17.731s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 38.498s` / `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 17.517s` / `OK` |
| `test_stranger` (indexed copy) | `Ran 34 tests in 4.742s` / `OK` |
| the five changed or new witnesses (named tests) | `Ran 5 tests in 343.155s` / `OK` |
| `npm ci`, then `npm test`, in the export's `web/` | exit 0; `Test Files  11 passed (11)`, `Tests  384 passed (384)`; J6-H9, H10 and H11 ✓ |
| `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| the person-data guard (`non_fictional_pii`), one `git diff --no-renames --text -U0 a07e56a0b..76468cbbe -- <path>` per path | 4 paths, **158** added lines (CHECKER_CHANGES 44, test_overlay_release 98, release.py 9, Holds.test.tsx 7); per line `[]` and per file `[]` on every path |

The guard I used is `a2eed0dfb`'s `pii.py`. It is byte-equal to the tip's and to main `659efeedd`'s; I read the latter from the local object store, with no fetch.

## BLOCKING

**None.**

## Advisory

**None.**

## Could not verify

- **CI's interpreter.** CI pins Python 3.12; I ran 3.14.3 locally.
- **vitest in W.** I ran it in my export of the tip, not in W.
- **σV** on W-J6-14 was not re-driven by me. The red is the maker's.
- **`test_overlay_release` whole** was not run by me this round (it is not in the brief's list). I ran only its five changed or new witnesses.
- **Wording.** Whether R6-1 and the mark condition deferred to the EM-1 re-cut suit the locked sentences is door 5042's judgment under ruling 147.
- **Rendering.** Nothing was rendered in a browser.

SAFE
