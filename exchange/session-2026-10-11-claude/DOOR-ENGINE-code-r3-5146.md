*Saved verbatim by the orchestrating hand from door 5146's round-3 SubagentHandback message (the code door on the landing engine at 2d0a7f023: REFUSED on the remainder of its B1 — a file-named decision's typed door and round, the trailer fields and the unit id unchecked — with seven advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:38 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR-ENGINE-code-r3-5146.md — door 5146, round 3: the code door on the landing engine at `2d0a7f023`

## STATE
- **Clock (IST, `date`):** opened 22:10:17 and closed 22:36:32, Thu 2026-10-15.
- **Sha read:** `2d0a7f0237a31e0755f713159146de26b788e7dd`.
  - `git ls-remote https://github.com/librationhq/platform.git refs/heads/claude/landing-engine-5143` printed that sha. The same read shows main at `fafca3cf05ba1b347f7acb46300c9fe9c4bc96e5`.
  - My clone under `<S>/5146/r3/platform` reads the same sha for `HEAD` and for `origin/claude/landing-engine-5143`.
  - It is one commit over `05815c47a`. The branch's merge base is still `35ce008d8`.
  - 14 files, +343 −185.
  - `git interpret-trailers --parse` reads both trailers on the new commit: Claude-Session and Co-Authored-By naming Claude Opus 5.5.
- **Every file I read in `tools/landing/` and the test module**, with lines and sha256/16. The 14 changed files equal the maker's table; `merged.py` and `j6.handoff.json` are unchanged since earlier rounds.

  | file | lines | sha256/16 |
  |---|---|---|
  | `CATALOGUE_MAP.md` | 267 | `bd412d7c12e61d54` |
  | `__init__.py` | 190 | `68a2fb975dffce40` |
  | `__main__.py` | 236 | `5dc99932cfb62754` |
  | `carry.py` | 329 | `797485b42694e46a` |
  | `checks.py` | 353 | `08932576987cae88` |
  | `facts.py` | 137 | `c63413fe791cc6d8` |
  | `gate.py` | 165 | `153237449fdd81f1` |
  | `manifest.py` | 197 | `8c1e051edafe74cc` |
  | `manifests/j6.handoff.json` | 26 | `5e9250c07beedba4` |
  | `manifests/j6.toml` | 328 | `9c3fdafd15cd8c23` |
  | `manifests/staging-1.toml` | 285 | `bf53d05b74231cbe` |
  | `merge.py` | 288 | `d773efa221a96d36` |
  | `merged.py` | 162 | `6766904f51b82965` |
  | `texts.py` | 491 | `4b8af1e6ed304beb` |
  | `write.py` | 134 | `1064afb04c8790c0` |
  | `packages/spine/tests/test_landing_engine.py` | 1,112 | `b6b9077c44648481` |

- **What I wrote, and where:** only under `<S>/5146/r3/`:
  - the clone;
  - five probe scripts;
  - a TMPDIR;
  - two test logs.
  - All of it was deleted at 22:36. `ls -d <S>/5146` printed "No such file or directory".
- **What I did not touch:**
  - Nothing in H: its porcelain read 0 lines at 22:36.
  - No fetch into H, no `gh`, no push, no container.
- **The load rule:**
  - Before every module run I read the load in its own command. I then ran a separate command that looked for any `land-capture-*.txt` grown in the last 3 minutes (excluding tracked `evidence/captures/` copies) and counted `run_evals.py` in `ps`.

    | clock | 1-minute load | run |
    |---|---|---|
    | 22:13 | 4.80 | tests under 3.14 |
    | 22:15 | 4.05 | tests under 3.12 |
    | 22:17 | 4.21 | gate probe |
    | 22:19 | 4.18 | field probe |
    | 22:20 | 5.31 | residual probe |
    | 22:22 | 4.76 | sabotage script |

    - Each read found no capture growing and no oracle.
  - The sabotage script repeats the same three checks before each of its 11 rows. The loads it read ran from 2.57 to 4.69, and it never had to wait.
  - No gate ran during my round.

## THE SEVEN ITEMS

**(1) Nothing reaches a real remote except through `scripts/land.sh` — HOLDS.**
- **The grep over the new bytes** (`"push"|"fetch"|"pull"|ls-remote|"gh"|"api"|pr merge/create/…|subprocess|os.system`):
  - The engine's network reads are unchanged: `ls-remote origin` (`checks.py:49`), `gh pr list` (`:57`), `gh pr view` and `gh api …/check-runs` (`gate.py:87,90`).
  - Its only push path is `land.sh` (`gate.py:142`).
  - The tests push only to an explicit temporary bare repository (`test:403, :476, :1045, :1053`).
  - One test runs `git fetch -q origin` (`test:1054`). The fixture's `insteadOf` resolves it to the temporary bare repository, under `GIT_ALLOW_PROTOCOL=file`. See A2.
- **The gate's order before `land.sh`** (`gate.py:113-142`):
  - hold;
  - the message exists;
  - RUN-STAMP: base, date, manifest, message, tree (`:130`);
  - `checks.origin`;
  - the clone is non-empty;
  - main's own `check_landing.py`;
  - `land.sh`.
- **I drove the gate leg on the test module's own fixture**, with the hold and the two network reads mocked. Every tamper refused before `land.sh`:

  | tamper | the gate's refusal |
  |---|---|
  | load 9.0 | "the 1-minute load is 9.00" |
  | date moved | "the date changed since the run" |
  | manifest moved | "the manifest changed since the run" |
  | message moved | "the message moved since the run wrote it" |
  | a line appended to a staged file, then staged | "the staged tree changed since the run" |
  | the same line, unstaged | "the staged tree changed since the run" |
  | an unstaged edit to `fix_plan.md` | "the staged tree changed since the run" |
  | an untracked file | "the staged tree changed since the run" |
  | a pushurl elsewhere | "a configured push URL of origin is not the GitHub remote" |
  | a pushInsteadOf rule | "a pushInsteadOf rule …" |
  | an insteadOf rewrite | "git rewrites origin to …" |

- **The happy path:** with every check intact, the gate exited 1 with "the gate's capture is not one healthy run (RESULT: None, BINDING HOLDS 0 times, PR None)". `land-capture-fx-1.txt` reads "the fixture's stub land.sh was reached; it pushes nothing".

**(2) My round-2 B1 channels — every one REFUSES.** Each was driven by `check` on the fixture:

| channel | value | refusal |
|---|---|---|
| ruling tag, a round word | "UNDER RULING 300, AFTER ROUND 7" | "[unit].ruling_tag says 'ROUND'" |
| ruling tag, an unlisted number | "UNDER 997" | "[unit].ruling_tag states a number of two or more digits …" |
| `under`, a date | "his general delegation of 2026-10-13, rulings 265" | "[basis].under states a number of two or more digits …" |
| rulings, words | "300 as main's round" | "[unit].rulings says \"main's\"" |
| `[basis].date` differing from the cited file | 2026-10-13 | "[basis].date is 2026-10-13, but the basis cites exchange/RULINGS_2026-10-14.md" |
| an `under_cites` line heading another ruling | — | "[basis].under_cites exchange/RULINGS_2026-10-14.md:15 heads ruling 300, which [basis].under does not name" |

- **Control:** the new forms ("UNDER RULING 300"; "a fixture delegation, rulings 265" with its `under_cites` line at `:21`) pass `check` (exit 0).
- **The sample manifests' `under`.** I ran `check_fields` against the rulings that main's 14 rulings files head (265 at `RULINGS_2026-10-13.md:21`, 276 at `:51`):
  - STAGING-1 and J6, new text "his general delegation, rulings 265 and 276": PASSED.
  - The old text "his general delegation of 2026-10-13, rulings 265 and 276": REFUSED in both, "[basis].under states a number of two or more digits …".
- Three typed values still pass: B1.

**(3) A1 — HOLDS.**
- **A squash with two headings counts once.** A main commit adding "## 32 ·" and "## 33 ·" then `check` → "register entry 6 is next" (exit 0).
- **A merge on main's chain refuses.** A `--no-ff` merge on main adding "## 34 ·" → "the merge commit `a641819af` on main's first-parent chain adds register headings (34): it may hold more than one landing …".
- **A tip with two entries refuses.** A tip adding "## 33 (provisional)" after its "## 32 (provisional)" → `dry` refuses "the tip's register addition heads entries 32, 33: a landing lands one entry, its sub-entries lettered under one number".
- **The landing note after `run`:** "*Landing note, generated at landing (ruling 286): the unit's entry, from the heading "32 (provisional) · 2026-10-14" to this note, lands as entry 5.*". No admission field; no guessing from consecutive numbers.

**(4) A2–A8, each as the maker states it.** The sabotages are mine, each run with its named witness alone:

| sabotage | what I did | result |
|---|---|---|
| S1, A3 | disabled the gate's tree compare | E2E FAIL |
| S2, A2 | `sha = None` | field-rule test FAIL ×3 |
| S3, A6 | dropped the `**N. ` alternative from `HEADING` | rule-36 test FAIL ×3 |
| S4, A5 | dropped `last` and `as` from `ID_WORDS` | ids test FAIL |
| S5, A1 | disabled the merge-commit refusal | `test_one_landing_per_main_commit_and_one_entry_per_unit` FAIL |
| S6, A1 | disabled the one-entry-per-unit refusal | same test FAIL |
| S7, B1 | removed the ruling tag from `manifest.fields` | field-rule test FAIL ×2 |
| S8, B1 | disabled the date tie | rule-36 test FAIL |
| S9, B1 | disabled the `under_cites` line check | rule-36 test FAIL |
| S10, A4 and door 5147's A1 | added a records row to the code lane | `test_the_code_lane_carries_the_signing_door_and_the_final_maker_only` FAIL, E2E FAIL |
| S11, door 5147's B1 | made re-cut a substring match again | E2E FAIL |

- Every one read FAIL by its own assertion, never ERROR.
- **S10 is A4's point.** The run read "Ran 3 tests … FAILED (failures=2)": the code-lane test and E2E failed by their own assertions, and the dry-dependent date test ran and passed. That is no class-level ERROR, because the shared dry is now lazy (`test:338-346`).
- `git status` was clean after every restore.
- **A7:** the stub was reached, as in (1).
- **A8:**
  - Row A11 now says the banner names carried files only as REFUSED reports' basenames, and that a long basename refuses at the wrap.
  - `migration_phrase(f)` has lost its unused parameter (`texts.py:48`).
- **A3, the right tree?** Yes, while `FOUNDER_HELD` is empty.
  - `land.sh` stages every path `git status --porcelain -z` lists (`land.sh:197-208, :384-403`). `landing_tree` builds the same tree in a temporary index: the index, then `git add -A -- .` (`__init__.py:113-129`).
  - An index-only stamp would miss the banner and log edits that `run` leaves unstaged on purpose.
  - The tree and a held path: see A4.

**(5) Tests and the sweep.**
- Python 3.14.3: "Ran 68 tests in 48.801s" / "OK".
- Python 3.12.14: "Ran 68 tests in 48.966s" / "OK".
- **N = 68, split as claimed.** I compared the test-method names by ast between `05815c47a` and `HEAD`: 68 and 68; 65 kept; 3 renamed; none added, none deleted, no duplicates:
  - `test_a_signer_outside_the_code_lane_refuses` → `test_the_code_lane_carries_the_signing_door_and_the_final_maker_only`;
  - `test_two_entries_in_one_landing_commit_refuse_the_register_number` → `test_one_landing_per_main_commit_and_one_entry_per_unit`;
  - `test_a_git_remote_is_redacted_at_carry_and_disclosed` → `test_a_git_remote_form_is_never_rewritten_and_the_guard_refuses_its_carry`.
- **The runtime is under 60 s.** The TMPDIR was empty after the runs.
- **The sweep:** I sampled 11 of round 4's rows by my own sabotages (the table in (4)): 11 RED. I did not re-run the maker's 76.
- **The map, recounted by script:**
  - 148 rows: implemented 116, generated away 31, dropped 1;
  - 76 implemented rows witnessed, 40 not;
  - the "—" rows naming E2E are B5, H20, I1, I2, I3, I8 and T14;
  - every test name the map cites exists.

**(6) The maker's load-rule slips and its sweep's `find -maxdepth 5`.**

This evening's gate captures, with birth and modify times from `stat`:

| gate | capture | started | ended |
|---|---|---|---|
| MB-1 | `<S>/mb1-land/round9/` | 18:53:28 | 19:19:46 |
| RULINGS-2 | `<S>/rulings2-land/` | 19:52:07 | 20:19:25 |
| the appeals | `<S>/4976/land/` | 20:51:09 | 21:17:32 |

- **No capture is deeper than 5 levels.** `find -mindepth 6 … -newermt 19:00` printed nothing; the three above sit 2–3 levels deep. So the sweep's `-maxdepth 5` misses none of them.
- **RULINGS-2's gate: NOT overlapped by the maker.** The maker has no file in `<S>/5143` between 19:40 and 20:36.
- **The appeals' first gate: OVERLAPPED, twice.**
  - `<S>/5143/r4-timed.txt` was born 20:51:16, 7 s after the appeals capture, and modified 20:52:25. It is a whole-module run: "Ran 68 tests in 68.791s".
  - `gitall4.py`, the whole-module git-call profile, was written at 20:52:37, so it ran inside the gate, before the maker's 20:54 read.
  - The maker's report names `gitall4` "at about 20:51" and calls the overlap "not established". It does not name the `r4-timed` run.
  - The overlap is established by these times.
- **Consequence, not established:** the appeals' gate ended "RESULT: RED". Its failing row is a content assertion in `spine-statespec` (`['app.py', 'templates.py']` against `['templates.py']`), not a timing bound, so these runs are not shown to have caused it.
- **No other overlap.** `parts4.py` (20:47:37) predates the gate. The sweep files (`sabotage-run-4*`, 21:27–22:02) postdate it, and no other gate is recorded.

**(7) Walls and the rest.**
- No walled path opened.
- Writes only under `<S>/5146/r3/`, now deleted.
- No `gh` write.
- This text carries no account-name path and no email-shaped string. Where a probe's output held the fixture's trailer address, I write `<address>`.

## BLOCKING

**B1. The field rule still does not read every word the hand types. Two typed values reach the commit message unchecked, one as an unverified door attribution, and the maker's report says the claim is now true.**

The hand ruled "the field rule reads every word the hand types, with no exception … make them true, do not soften them". `manifest.fields` says it covers "every word the hand types into the manifest" and lists what it reads (`manifest.py:138-151`). Its docstring says the date, ruling, cite and quote are checked against the cited line, and the paths and pins against the files. The map says "the field rule over every word the hand types" (`CATALOGUE_MAP.md`, the field-rule row). The maker's report says the docstring and those rows "are now true".

Driven by `dry` on the fixture, two typed values the rule does not read reach `land-msg.txt` with exit 0:
- **A decision that names a file, with a typed round.** `round = 99` and `file = "exchange/session/DOOR-FX1-a-r2-5001.md"` (a round-2 report) prints "- door 5001's round-99 "**A1. A fixture advisory.**": left, as named". When a decision names a file, `texts.advisories` reads the heading from that file but prints the typed door and round unchecked (`texts.py:265-266, :279-280`). That re-opens the attribution class the engine exists to close (INV §4 class 3). STAGING-1's manifest already uses this form twice (`staging-1.toml:176-180`, door 5075 round 7; `:262-266`, "the CI door" round 1).
- **The trailers.** `[basis].co_author` "Claude Fable 5.1, after round 7 on 2026-10-14" printed "Co-Authored-By: Claude Fable 5.1, after round 7 on 2026-10-14 <address>". `[basis].session` with ", 2026-10-14, round 7" appended reached the message's Claude-Session line.

`[unit].id` has no shape check either. A spaced id refused only by accident: the residue check choked on its quoted evidence path.

I missed these in my round-2 list, and they are this finding's whole remainder. The cure is small:
- read a file-named decision's door and round from the named file's own name, as `carry.report` parses them, and refuse a typed value that differs;
- give `co_author`, `session` and `[unit].id` a shape check, or pass `co_author` through the field rule;
- after that the docstring and the map rows are true as written.

## Advisory
- **A1. The always-anchor joins are typed bytes written into a merged file, unchecked.**
  - `[[merge.file]].joins` (`merge.py`, `always_anchor`: `out.append(o + joins.pop(0) + th)`) inserts the manifest's text between a hunk's two sides.
  - Neither the field rule nor a door's package sees that text.
  - Restrict a join to whitespace, as the sample manifests use (`["", "", "\n"]`).
- **A2. One test fetches by remote name.** `test:1054` runs `git fetch -q origin` and relies on the fixture's `insteadOf`. Every push in the module names the temporary bare repository explicitly; the fetch should too. That is how my probe fetched.
- **A3. The maker's slip list is incomplete** (item 6). The `r4-timed` whole-module run (20:51:16–20:52:25) had no load read of its own and is not named. Both it and the `gitall4` profile overlapped the appeals' gate by the files' own times.
- **A4. The gate inherits the hand's environment.** If `FOUNDER_HELD` were exported in the hand's shell, `land.sh` would hold those paths, and its commit would differ from the tree the stamp pinned. The gate should refuse a set `FOUNDER_HELD`, or pass `land.sh` an environment without it.
- **A5. Map row A12 lists `manifest.fields` as of round 3.** It reads "the title, the gloss, the cites' words, the substance, the reasons, the dispositions". The code now also reads the rulings, the ruling tag and `under`. The row undersells, and should match the field-rule row.
- **A6. The engine could not land itself by `dry`/`run` with this report as its signing door.** If the engine's own landing were driven through `dry` and `run`, `checks.inputs` would refuse this report as the signing door: it requires `DOOR-<tag>-banner[-rN]-NNNN.md` (`checks.py:94-95`). The hand should know before naming a signing report.
- **A7. Left per the brief:**
  - the suite verdict is informational;
  - the check order;
  - the gate runs the merged tree's `land.sh`, and prints its sha.

## Could not verify
- The maker's full 76-row sweep: I sampled 11 rows.
- The STAGING-1 and J6 stand-in dry runs and their PACKAGE digests: door 5147's lane.
- The shard runner and `archmap --check`.
- A real `run`, `gate` or `records`.
- The real CI read: mocked in my probe.
- Whether the maker's overlapping runs contributed to the appeals gate's RED: its failing assertion is not a timing bound, but I did not investigate it.
- The next register number on real main at `fafca3cf0`.

REFUSED
