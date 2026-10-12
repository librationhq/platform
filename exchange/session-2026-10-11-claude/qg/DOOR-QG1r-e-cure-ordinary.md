*Saved verbatim by the orchestrating hand from worker 4913's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:29 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# ORDINARY DOOR 4913: the QG-1r design cure (`claude/qg1r-code-4883` at `1a1cbd007d46921bbd051863eebf3e9e1e7ab497`)

**Method.** I ran everything on a `git archive` export of the tip at `scratchpad/4913/tip/`. Before anything ran, I deleted `sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, every `*DOSSIER*`, `crucible/ANSWERS*` and `.env` from the export without opening them. `web/node_modules` is made of per-entry symlinks to `fd1-web-4848`. Python ran as `PYTHONDONTWRITEBYTECODE=1 python3 -B`. Afterwards the subject worktree reads HEAD `1a1cbd007…` with `status --porcelain --ignored` = 0 lines, and there is no `__pycache__` anywhere. I wrote nothing in any worktree. Finished 06:28 IST by `date`.

## Mandate answers

**1. The mark.**
- **Where it renders:** `web/src/console/ConsoleShell.tsx:199`, `<p className="exportnote">DRAFT, not locked</p>`, inside `SignIn`'s `<section className="card signin" aria-label="Operator sign-in">` (`:188`).
- **When:** `SignIn` mounts only at `:934`, `{seat.at === 'out' && <SignIn onSignedIn={refresh} />}`. It has no other caller and is not exported. The only exports are `:77`, `:318` and `:744`.
- **The old mark is gone:** the top-of-shell `<div className="quiet" role="note">` is deleted. Of the diff's ten removed lines, it is the only one not carried forward.
- **The class:** `.exportnote` is the Ledger's class: `Ledger.tsx:363` (`<p className="exportnote">DRAFT, not locked</p>`) and `:480`. Its rule is in **`console-shell.css:251–255`** (`--fs-fine`, `--ink-muted`, max-width 320px), not in `console-tokens.css`, which holds only `.console .quiet` (`:380`). `SignIn` renders under `<main className="console">` (`:748`), so the rule applies.
- **The tip's own tests** (3 witnesses): green.
- **My probe** (`Probe4913.test.tsx`, scratch only, production router): `Tests  4 passed (4)`.
  - Signed out with `?card=`: exactly 1 mark, inside the sign-in region, `P.exportnote`, and no `.ledger-cutoff`.
  - whoami 500 (error): 0 marks, masthead reads "the seat could not be read".
  - whoami pending (loading): 0 marks.
  - Signed out, then login, then signed in: the region goes away and so does the mark (0).

**2. The three witnesses** (`ConsoleShell.test.tsx:1373–1414`).
- They pin the mark the way `Ledger.test.tsx:902–909` pins the Ledger's: `queryAllByText` length 1, `region.contains`, and `closest('[aria-hidden="true"], [hidden]')` null.
- Signed in: length 0. Signed in with a card: length 1, inside the Ledger's form.
- **Sabotages** (applied to the export by `sab.py`, each run with `-t 'ruling 147'`; the file was restored and `cmp`-equal to HEAD afterwards):
  - **mark moved out of the card** into the room: exit 1, `Tests  1 failed | 2 passed | 76 skipped (79)`, "AssertionError: expected false to be true".
  - **mark also rendered when signed in:** exit 1, `2 failed | 1 passed`:
    - "expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1"
    - "expected [ <p class="exportnote"></p>, …(1) ] to have a length of 1 but got 2"
  - **`aria-hidden="true"`:** exit 1, `1 failed | 2 passed`, "expected <p class="exportnote" …(1)></p> to be null".
  - **mark removed:** exit 1, `1 failed`, "expected [] to have a length of 1 but got +0".
- **Signal (doctrine).** I ran the sentence guard on each sabotage:
  - `aria_hidden`: `OK`. Only witness 1 refuses it.
  - `removed`: `FAILED (failures=1)` `111 != 110`.
  - My `out_of_card` and `signed_in` variants: `FAILED (failures=1)`. That is a string count (`111 != 112` for the first), not a check of position.
  - The guard is a source scan, not an end-to-end test, so all three witnesses carry signal.

**3. Prose.** There are 12 dated `2026-10-11, QG-1r:` lines: 11 in `cb69393f7` plus 1 in `1a1cbd007`.
- **Append-only:** `keep.py` over `diff -U0` found every removed comment line still present among the added lines once its ` */}` is stripped (8 of 8; the other two removed lines are the mark's `<div>` and a blank line).
- **Each correction against the tip's code:**
  1. `:797–798` (rail): true. `:1000–1002` `<SessionRead session={seat}><ThisSeat …/>`, and `:80` `if (session.at !== 'in') return null`.
  2. `:824–827`: true.
     - In the room only `SignIn` (`:934`) and `{card && <LateDisposition …/>}` (`:987`) are unwrapped.
     - `LateDisposition.tsx:83–85` renders "Late disposition facts could not be read — Sign in to read this card." when `session.at === 'out'`.
     - The server half holds by the route census: `test_console_route_guard.py:148` has `DOCKETED_OPEN = {}`, and `RATIFIED_PUBLIC` (`:92ff`) holds only the login, logout, OIDC start and callback. That run is green (below).
  3. `:847–849` (Escalations): true at `:850–852`. The prop is `seat.who` whenever it is mounted.
  4. `:868–870` (Quarantine): true at `:877–879`.
  5. `:907–909` (Storm): true at `:910–912`, with the queue covered by the census.
  6. `:922–923` (Dispatch): true at `:931–933`.
  7. `:953–954` (Ledger): true at `:988–990`. It agrees with the note at `:957–958`.
  8. `:960–961`: true for queue, notices and send-posture (the census). "every console read is gated" is wider than the code; see A1.
  9. `:981–982` (Holds): true at `:984–986`.
  10. `:997–998` (ThisSeat): true at `:1000–1002`.
  11. `ConsoleShell.test.tsx:825–828`: true. The test asserts the sign-in region (`:830`), no `.rail`, `.freezebox` or `.unsigned` (`:831–833`), `protectedCalls` / `throws` / `automaticActs` empty (`:834–836`), and no `.freezecover` or `.signhold`.
- **Guard exposure:** none.
  - `human_strings` strips `_COMMENTS` (`test_console_panel_sentences.py:902`) before it scans.
  - Over the shell at `5ef842a64`, `b9eb95475`, `cb69393f7` and `1a1cbd007`: `strings 32 markers 4` at every commit, added `[]` and removed `[]` at each step.
  - No added comment matches `_MARK` (`:650`). "A43 sitting" has no `key:` colon.
  - The guard is green on the export (below).

**4. The FreezeSwitch comment** (`:420–425`) is accurate.
- `<FreezeSwitch` occurs once, at `:708`, inside `ThisSeat` (`:539`).
- `FreezeSwitch` (`:347`) is not exported, and `git grep` finds no other reference in `web/src`.
- `ThisSeat` is mounted only at `:1001`, inside `SessionRead`, with `seat={seat.at === 'in' ? seat.who : null}`. So `seat` is non-null whenever it is mounted.
- "since QG-1": QG-1's commit `9af00f684` is **not** on main (`merge-base --is-ancestor` exit 1). It is replayed on this branch as `3953e142c`, whose diff moves `<ThisSeat` under `SessionRead`. So the phrase is true in the file's own dated vocabulary (`:73`, `:799`).

**5. Runs on the export.** Every exit status was captured, never through a pipe.

| check | result |
|---|---|
| test_console_panel_sentences | exit 0, `Ran 16 tests in 0.101s` `OK` |
| test_console_design | exit 0, `Ran 20 tests in 0.143s` `OK` |
| test_console_route_guard | exit 0, `Ran 21 tests in 0.098s` `OK` |
| test_suite_integrity | exit 0, `Ran 6 tests in 38.722s` `OK` |
| vitest ConsoleShell + Dispatch + Ledger | exit 0, `Test Files  3 passed (3)` `Tests  148 passed (148)` = 79 + 26 + 43 by ✓ count |
| whole web suite | exit 0, `Test Files  11 passed (11)` `Tests  385 passed (385)` |

These confirm the maker's 385 across 11 files and the 79 / 26 / 43 split. The maker's three sha256 digests and its per-commit numstats also match the tip exactly.

**6. Postimage.**
- `exchange/qg1r-binding-2026-10-11/REGISTER-POSTIMAGE.json`: `14 of 14 equal at 1a1cbd007`, using sha256 of `git show tip:path`. None of the three changed files is in it (grep count 0).
- `tools/stranger_sources.json` at the tip: `ConsoleShell` 0 and `test_console_panel_sentences` 0.

**7. Disclosure.** `packages/spine/pii.py` `non_fictional_pii`:
- Over the 111 added diff lines: `[]`, 0 lines hit.
- Over the four commit messages: `['email']` on 4 lines, each one a `Co-Authored-By` trailer (the attribution class). No value was printed.

## BLOCKING

**None.**

## Advisory

- **A1. One correction says more than the code does.**
  - `ConsoleShell.tsx:961` says "every console read is gated".
  - `RATIFIED_PUBLIC` (`test_console_route_guard.py:92ff`) keeps two ungated GETs, `/api/console/session/oidc/start` and `/oidc/callback`. The witness the code names is `test_every_data_read_requires_a_live_local_witnessed_session` (`test_session.py:509`).
  - Cure: one word, "every console **data** read is gated". It is a comment, so it is not a guard change; re-run `test_console_panel_sentences` after editing.
- **A2. The brief points at the wrong stylesheet.** It names `console-tokens.css` for `.exportnote`; the rule lives in `console-shell.css:251`. The maker's comment at `:196` names no file, so nothing needs a cure. This is noted only so the record cites the right file.

## Could not verify

- **The server half of corrections 2, 5, 8 and 10** ("refuses without a witnessed session"). I established it from the route census alone, which is green with `DOCKETED_OPEN = {}`. I did not run `test_session.py`, which needs PostgreSQL over Docker, and the brief names no such run.
- **The date "since 2026-08-27"** (`:953`). I checked it only against the file's own note at `:958`, not against git history.
- **How the mark looks.** jsdom does no layout, so its visual weight inside `.signin` comes from reading the CSS: `.signin` has no generic `p` rule (`console-shell.css:516–559`).
- **Door 4907's A3 and A5** were not done, as the maker reports. They are outside this mandate.
- **`c69bedcaa` as a checker change** is door 4914's to judge. I read it only for context.
- **A slip I am disclosing:** my first sabotage-under-guard loop ran `python3 -m unittest` from the session worktree's cwd. The guard locates `REPO` by `__file__` (`:131`), so that run read the session worktree's own guard and sources, not the export. It was read-only under `-B`, it wrote no `__pycache__` (checked), and I discarded its results. The results reported above come from the re-run with `unittest discover -s <export>/packages/spine/tests -t <export>`.

SAFE
