*Saved verbatim by the orchestrating hand from maker 5105's round-4 SubagentHandback message (LOGIN-LOG-1: stand-in 2 rebuilt as the real thing by REG-1's pinned round-4 window run for real on the J6-landed stand-in, its tree equal to REG-1's own throwaway landing but for the banner input's three files; every left advisory in heading-only form in the message and the doors README; the window re-pinned at b0beb910a92fc310; fourteen pre-merge controls refusing on the new stand-in; the load-hold harness run reaching the merge; the full dry run, the real run, the modules and the run paragraph held; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 08:54 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5105 — LOGIN-LOG-1, round 4

Stand-in 2 is now the real thing: REG-1 landed by its own pinned round-4 window, run for real. Its tree equals REG-1's own throwaway landing `4bb4fff91` except for the files the banner-door input touches. The left advisories are named by heading only, in both texts. The window is re-pinned at `b0beb910a92fc310`, and every pre-merge control was re-run on the new stand-in and refused as built.

Still held until "modules ok":
- the pinned window's full dry run, which reaches `check_pins.py`;
- the real run into a throwaway;
- the modules;
- the message's run paragraph and the final re-pin after it.

Clock 08:45:07 → 08:52:29 IST, 2026-10-14. 1-minute load 4.4–5.4 before every window run (≤8). Nothing pushed, no fetch, no `gh` call, nothing in H or W (both porcelain 0), 0 containers named 5105, no `dry.*` left, no `rm -rf` on a variable.

## 1. Stand-in 2, rebuilt from REG-1's pinned window
**REG-1's package snapshot (`reg1-snap/`).** 16 files copied from `<S>/5103/land/`, each checked against `SUMS-reg1.txt`: 0 differences. Among them are window `81e91bf8dcf5a47c`, resolver `0c603a8b249294de`, `fill_5103.py` `5eb6ac1be897e128` and message `0812af50a7ebbe88`.

**The stand-in.**
- `s6-remote.git` = `git clone --bare --no-hardlinks <S>/5103/land/sr2-remote.git`, whose main is `025aa6b5c` (J6 landed by its round-13 window). `s6` is a `--no-hardlinks` clone of it.
- Its alternates are the main repository's store and 5103's `sr2` objects, both read-only. `025aa6b5c`, `74ecb4351`, `3fe1f0ee3` and `e397136c5` all resolve.
- The origin is GitHub's https URL with an insteadOf to `s6-remote.git`. The push URL was GitHub's SSH form for the run only, and was unset after.

**The window copy I ran.** `reg1run/free-tree-window-reg1.standin-5105.sh` (`8fd220a3cc0dd59d`) differs from the pinned window in three lines (`reg1run/window-reg1-to-standin.diff`):
- `:35`: `L` points at `reg1-snap`;
- `:121`: the insteadOf refusal echoes instead;
- `:134`: the `gh` read goes to my stand-in `gh` by path.

**Its inputs.**
- `EXPECT_BASE=025aa6b5c`.
- `LANDMSG`: filled by `fill_5103.py 025aa6b5c DOOR-EM1-banner-r2-5122.md …` (`835bca4da48eccea`).
- `BANNER_DOOR=exchange/session-2026-10-11-claude/journeys/DOOR-EM1-banner-r2-5122.md`. It ends SAFE, and neither REG-1's banner nor its window names it (`grep -c` gives 0 in each).

**The real run, exit 0** (`runs/reg1-window-real-into-s6.txt`):
```
  J6 on the base: its 25 register headings once each; none of REG-1's 2 register headings; no entry 39
  rule 36: 13 cited lines open as cited, on main at this base
  merge: git merge --no-ff --no-commit 74ecb4351 (merge base e397136c5), conflicted: ARCHITECTURE_MAP.md db/apply_harness.py exchange/CHECKER_CHANGES.md packages/spine/tests/test_migrations.py
  exchange/CHECKER_CHANGES.md: 1 hunk; kept HEAD's side whole (2173 lines) and the tip's whole (34 lines); dropped 0 lines; the result is HEAD's 2899 lines + the tip's 35 over e397136c5
  db/migrations/0133_the_campus_seats_its_roles.sql: the resolver's bytes are the pinned c359a8b0c88f47d4
  migrations: 133, 0001-0133 contiguous; test_migrations asserts the merged corpus's ALWAYS 113 and RLS 65
  check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c
  staged: 21 paths = 10 branch-side + 11 carried records; no sealed path; the working tree equals the index
banner inserted directly under the Now anchor (44 lines, longest 78); the entry appended to the log
  fix_plan: +45 -0   log: +6 -0   (removed must be 0)
  residue: 23 lines (the staged branch-side files and carried records + fix_plan + log), as expected
READY — gate: …
```
- **Cosmetic:** the copy also prints the window's own "DRY RUN: origin … rewritten" line, which sits just after the changed line.
- The real run writes its merge output to `$L`, which here is my `reg1-snap/merge-output-reg1.txt`.

**The commit and the stand-in's main.**
- Committed as one single-parent commit with a fictional identity (`rev-list --parents` gives 2 words).
- **Main before → after: `025aa6b5c` → `d56d84227`.** The remote's main was moved by alternates plus `update-ref` (`ls-remote`: `d56d8422788a7e47c1b3901f4458db14fadc449c`), and `s6`'s porcelain is 0.

**Identical to REG-1's own landing, apart from the banner input.**
- `diff` of `ls-tree -r` between REG-1's throwaway commit `4bb4fff91` (in `tw2`) and `d56d84227` shows exactly three differing entries:
  - the carried banner report (theirs `DOOR-AC10-banner-r2-5120.md`, mine `DOOR-EM1-banner-r2-5122.md`);
  - REG-1's doors `README.md`, whose fill names that report;
  - `fix_plan.md`, whose banner names it.
- Every other blob is equal. That includes the migration, `test_migrations.py`, `db/apply_harness.py`, the register and the map.

**Checks on the new main.**
- Last migration: `db/migrations/0133_the_campus_seats_its_roles.sql`, after `0132_the_appeal_count_has_an_index.sql`.
- REG-1's heading (the literal from `git show 74ecb4351:exchange/CHECKER_CHANGES.md` line 727): **1 time**.
- LOGIN-LOG-1's lines: 0. `## 40` entries: 0.

## 2. The texts: heading-only for every left advisory
**The message's advisory section, before** (saved whole as `runs/msg-advisories-before.txt`): eight bullets under "Advisories, taken or left:". They mixed taken and left items, each with a parenthetical summary. Examples: "door 5110's round-1 A4 (nothing pins a constant-time compare) is named … and its A6 (the workflow's install line is tied …) is left as named"; "… the other round-2 advisories are notes the reports carry, which this message does not summarize."

**After:**
```
Advisories. Taken, each by the cure these texts name:
- door 5109's round-1 A1, A2, A6 and A8 and door 5110's round-1 A1 and A7, in maker round 2: the witness's multibyte seat (F5), its capture of stdout and stderr at the descriptors, every password it drives asserted absent, and login's docstring naming the $2b$ widening and striking the latency figure;
- door 5109's round-1 A3: the dated correction under evals/check_pins.py's history entry and the register's round-2 note;
- door 5109's round-1 A5 and round-2 A3: this landing is one commit and declares the founder's dated word below;
- door 5109's round-1 A7 and door 5110's round-1 A5: the window refuses a real run whose python3 does not import bcrypt 5.0.0, and the register's round-2 note carries the revert note door 5110's A5 asks for;
- door 5109's round-1 A4 and door 5110's round-1 A3: the four door reports, the investigation and door 5029's round-3 report are carried here, and the rulings file is on main at this base;
- door 5110's round-1 A2: ruling 274;
- door 5110's round-1 A4: the witness's NOT WITNESSED block names a compare that is not constant-time;
- door 5109's round-2 A4: this landing's merge, with archmap --check and check_pins.py run in the merged tree.
Left, each by its heading:
- "**A6. Nothing ties the workflow's install line to `pyproject.toml`.**" (DOOR-LOGIN-b-5110.md:161);
- "**A1. The three named ceilings are real, and no cure is demanded.**" (DOOR-LOGIN-a-r2-5109.md:84);
- "**A2. The latency strike is not a byte-for-byte strike, which is cosmetic.**" (DOOR-LOGIN-a-r2-5109.md:87);
- "**A1. The NOT WITNESSED block does not name file-based application logs.**" (DOOR-LOGIN-b-r2-5110.md:120);
- "**A2. The replaced-`sys.stdout` gap is real, named and outside the gate.**" (DOOR-LOGIN-b-r2-5110.md:123);
- "**A3. Round 1's remaining advisories are carried, not cured.**" (DOOR-LOGIN-b-r2-5110.md:124).
```
The old round-1 A4 bullet's clause "and item 51 of the founder batch is not" is gone from the taken line. The message still says so in its "What ruling 270 and item 51 are to this pin" paragraph ("a section main's copy of that file predates").

**The doors README, before:**
`- **Left:** door 5110's round-2 A1, "**A1. The NOT WITNESSED block does not name file-based application logs.**"`

**After:**
`- **Left advisories, each by its heading:** door 5110's round 1, "**A6. Nothing ties the workflow's install line to `pyproject.toml`.**"; door 5109's round 2, "**A1. The three named ceilings are real, and no cure is demanded.**" and "**A2. The latency strike is not a byte-for-byte strike, which is cosmetic.**"; door 5110's round 2, "**A1. The NOT WITNESSED block does not name file-based application logs.**", "**A2. The replaced-`sys.stdout` gap is real, named and outside the gate.**" and "**A3. Round 1's remaining advisories are carried, not cured.**"`

**Checks on the change.**
- Each of the six headings is verbatim at its cited line: 6 OK, 0 bad.
- Each appears once in the README.
- The banner and the entry carry no advisory and are unchanged.

## 3. Pins and checks
| file | sha16 |
|---|---|
| window `free-tree-window-login1.sh` (375 lines; `bash -n` 0) | `b0beb910a92fc310` |
| `land-msg-login1.txt` (70 lines) | `edd6a7006f2a3d39` |
| `README-doors-login1.md` (38 lines) | `5caddee7bca1712c` |
| banner (unchanged) | `02c6ac6fb62542d8` |
| entry (unchanged) | `2780fd18e524aa29` |
| makers README (unchanged) | `8331bfc1b4e07e0d` |
| resolver (unchanged) | `eed1770894286f03` |
| `carry-fixed.txt` (unchanged) | `1b2f9d317e32dca5` |
| template | `1558bfe59fdd5f6b` |

- `check_landing.py --message`, from the stand-in's checker, on the copy filled for `d56d84227`: exit 0, `founder 2026-10-13 · rulings 259 (class 6) and 270 …`.
- `interpret-trailers`: `Landing-Basis Claude-Session Co-Authored-By`.
- `quotes_5105.py`: `failures []`.
- Person-data guard: message raw `['email']` (the trailer), net `[]`; banner, entry and both READMEs `[]`.
- **The copies, re-derived** by `controls/rebuild_5105.py`:
  - realrun copy `1edd73d73ba45166` (1 line differs);
  - `window-s1-mig0132.sh` `5c576569e5fe59db` (1 line);
  - `window-c5-last-line.sh` `7748e081a6b6be10` (1 line);
  - `window-c12-basis.sh` `fbc2beb5b98c15ba` (1 line);
  - `window-s2-skip-pins.sh` `86086503e6e9b573` (the check_pins step replaced by one echo).
- **New control stand-ins, by git only:**
  - `c2n` = the stand-in remote's main reset to `025aa6b5c`;
  - `c3n` `37b1b153d` (main also holds LOGIN-LOG-1's register addition);
  - `c11n` `999b2c031` (main appends one line to `.gitignore`);
  - four throwaways `tw-c6n`, `tw-c7n`, `tw-c8n`, `tw-c13n` from `s6-remote.git`.

**The controls on the new stand-in** (one per call, each exit 1; the real-run controls left porcelain 0):

| control | result |
|---|---|
| c1 | `REFUSE: HEAD d56d84227 != 025aa6b5c` |
| c2a (`025aa6b5c`, no REG-1) | `REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn` |
| c2b (same base, migration number only) | `REFUSE: main holds REG-1's register entry heading 0 times, not once, so this is not LOGIN-LOG-1's turn` |
| c3 | `REFUSE: main already holds 2 of LOGIN-LOG-1's 2 register lines` |
| c4 | `REFUSE: exchange/session-2026-10-11-claude/DOOR-LOGIN-b-r2-5110.md in the hand's checkout is not the pinned bytes` |
| c5 | `REFUSE: exchange/session-2026-10-11-claude/INV-LOGIN-LOG-1-5093.md does not end with its pinned last line` |
| c6 | `REFUSE: a push URL of origin is not the GitHub remote: https://github.com/someone-else/platform.git` |
| c7 | `REFUSE: a push URL of origin is not the GitHub remote: <J>/controls/elsewhere.git` |
| c8 | `REFUSE: git rewrites origin to <J>/s6-remote.git (a url.<base>.insteadOf), which is not the GitHub remote` |
| c9 | `REFUSE: the message differs from the pinned bytes beyond its two fills` |
| c11 | `REFUSE: main moved a sealed path since e397136c595aa51ca14dbf7da33827b55ab3850f, so the unit's seal must be re-derived first: .gitignore` |
| c12 | `REFUSE: the message's basis does not open with the founder's dated word of ruling 274: unattended · rulings 259 (class 6) and 270 …` |
| c14 | `REFUSE: the banner door's basename is 43 characters; the banner's wrap admits at most 38` |
| c13 (beyond the list; it refuses before the merge) | `REFUSE: this python3 does not import bcrypt 5.0.0, so the gate's oracle would fail on import; install bcrypt==5.0.0 in it (ruling 270's pin) and record that before the gate` |

- **c1's first attempt is disclosed.** It paired `EXPECT_BASE=025aa6b5c` with the message filled for `d56d84227`, so it refused one check early: `REFUSE: the message names "This landing's base is main at 025aa6b5c." 0 times, not once`. Re-run with the message filled for `025aa6b5c`, it reached the HEAD check (the line above).

**The merge on the real stand-in, by the load-hold harness** (`harness/window-s2-skip-pins.sh`, which skips only the check_pins step and runs no module). Exit 0 (`runs/dry-s6-skip-pins.txt`):
```
  REG-1 on the base: its register entry heading once; none of LOGIN-LOG-1's 2 register lines; no entry 40
  merge: git merge --no-ff --no-commit 3fe1f0ee3 over the merge base e397136c5, conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md
  exchange/CHECKER_CHANGES.md: 1 hunk; HEAD's side (2208 lines) and the tip's (28 lines) each faithful; kept main's file whole and the unit's addition whole; dropped 0 lines
  exchange/CHECKER_CHANGES.md: main's 545937 bytes are a byte-prefix; the tail is the unit's addition over e397136c5 byte for byte (29 lines, 12816 bytes); its entry heading and round-2 note once each
  ARCHITECTURE_MAP.md: regenerated by the tree's own tools/archmap.py; against main's map 1 line removed (the tests' count, 169 files, 160 test*.py) and 2 added (the count one higher; the unit's row)
  branch side over e397136c5: 12 files: 10 at the tip's blob (the five sealed paths among them), 2 resolved
  migrations: 133, 0001-0133 contiguous; LOGIN-LOG-1 adds none
  check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c
  staged: 23 paths = 12 branch-side + 11 carried records; five sealed, admitted; the working tree equals the index
DRY RUN — … Would insert 36 banner lines + 1 blank (+37 -0) at fix_plan.md line 19 … Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1639
```
I ran this beyond your list. It reaches the merge but no module and no `check_pins.py`. Its closing line still names "the seal check", which the copy skipped.

## SUMS
`SUMS-login1.txt`: 27 rows, sha16 `247bfacbf131b465`. Added this round: `reg1run/free-tree-window-reg1.standin-5105.sh`, `controls/rebuild_5105.py` (`d2c40742aaa737e4`), and the re-derived copies.

## Still held (until "modules ok")
1. The pinned window's full dry run on `s6` (`EXPECT_BASE=d56d84227`, filled message `filled/land-msg-login1.standin2-d56d84227.txt`), reaching `check_pins.py` in the merged tree.
2. A real run into a throwaway from `s6-remote.git`, with the realrun copy and `PYTHONPATH` set to my scratch bcrypt.
3. The modules, in a `checkout-index` copy of that landing (walls excluded, load ≤8, one per call, `SPINE_TEST_WORKER=5105`): the witness, `test_session`, `test_session_oidc`, `test_health_seam`, `test_section22_seal`, `check_pins.py`, `check_source`, `test_suite_integrity`, and `test_fictional_register` on the landing tree.
4. c10, the conflict-marker control.
5. The message's run paragraph filled from those figures, then a re-pin and every control re-run.

Everything is under `<S>/5105/land/`; the stand-in is `s6` / `s6-remote.git`.
