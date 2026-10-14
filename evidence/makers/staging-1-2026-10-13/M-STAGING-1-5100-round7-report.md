*Saved verbatim by the orchestrating hand from maker 5100's round-7 SubagentHandback message (STAGING-1's landing package under `<S>/5100/land/` on AC-10's model; the branch unchanged at `fcffe8192`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:32 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. This file is the one the window's `MAKER_R7` input names.*

MAKER 5100 — STAGING-1 round 7: the landing package is built under `<S>/5100/land/`. Report only; the harness refuses report files, so this text is the report.

`<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

Every dry run, the real run into a throwaway copy, and all six controls behave as intended. Two things need your attention before the window is used:
- the trailer lines I chose for the landing message (section 1);
- one wrap limit on the banner door's report name (section 2).

I am Claude Opus 5.5. Clock: the local machine clock (IST), read with `date`. Opened 21:17:49, closed 21:30:16.

## State

- **The branch:** unchanged at `fcffe81928e499c6b5470d91c9d5baca1af05ab2`. No commit this round.
- **W:** `status --porcelain --ignored` is 0 at close. During the round it showed 13 ignored `__pycache__` directories, written in my worktree by an earlier run of mine; I removed them.
- **Containers:** 0 named 5100.
- Nothing pushed, no fetch, no `gh` write, nothing written in H, no module run.
- **Read whole before writing:**
  - door 5101's and door 5102's round-5 reports (both SAFE, with **None.** under BLOCKING);
  - maker 5021's round-8 report;
  - AC-10's window, resolver and READMEs;
  - door 5075's round-7 report.
- **One read-only `gh pr list`** before designing the window: no PR open.
- **Local refs, read-only:** `refs/remotes/origin/main` is `659efeedd`. The real base (main plus the rulings file, R-1, MB-1 and AC-10) does not exist yet, so the stand-ins model it.

## 1. The basis, and every cited line's opening

```
Landing-Basis: founder 2026-10-13 · ruling 262 (exchange/RULINGS_2026-10-13.md:13 — the record's reading stands; STAGING-1 lands) · landed under his general delegation of 2026-10-13, rulings 265 and 276 (exchange/RULINGS_2026-10-13.md:21 and :51, on main at sha256 475970897b525c61…) · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture and in CI, two checkers that built none of it signed (doors 5101 and 5102 at fcffe8192, carried under evidence/doors/staging-1-2026-10-13/), and the basis declared here
Claude-Session: https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
```

- **The dated word is ruling 262.** It mandates STAGING-1, and its selected option's text reads "The record's reading stands; STAGING-1 lands; …".
- **The trailers are the hand's, as on AC-10's message**, with the session line taken from the current harness attribution, `01YU286HZGotaSPXtW4kmAR3`. If yours differs, change it and re-pin `PIN_MSG` (one constant).

**Every cited line's opening**, read at stand-in (b)'s main `1b983a141` (the rulings file's sha256 is `475970897b525c61…` there):

| cite | opening |
|---|---|
| `RULINGS_2026-10-13.md:13` | `**262 — Item 52, the staging area.** Question: "Item 52, the staging area: confirm that permanence begins at t…` |
| `RULINGS_2026-10-13.md:7` | `**259 — The ten standing authorities, granted.**` |
| `RULINGS_2026-10-13.md:21` | `**265 — Item 42, and the delegation it settles.**` |
| `RULINGS_2026-10-13.md:51` | `**276 — Ruling 265's reach.**` |
| `RULINGS_2026-09-12.md:262` | `## 13. THE AUTHORITY THAT REPLACES IT — RULED: A DECLARED BASIS PLUS A CHECKER` |
| `RULINGS_2026-09-24.md:78` | `## 64 · INSTRUMENT CHANGES LAND BY THE HAND UNDER A THIRD DOOR, …` |
| `RULINGS_2026-09-24.md:989` | `## 89 · THE LIGHTER PROCESS FOR EVERY LANDING; …` |
| `RULINGS_2026-09-30.md:15` | `## 123 · A RE-BINDING OF THE NAMED REPLAY'S SOURCE CONTRACT IS AN INSTRUMENT CHANGE …` |
| `RULINGS_2026-10-11.md:5` | `**Ruling 235 — who writes the checker-change register entries …` |
| `STANDING_AUTHORITY.md:143` | `**36 · A RULING IS CITABLE ONLY FROM AN ARTIFACT THAT PREDATES THE LANDING CITING IT —` |
| `STANDING_AUTHORITY.md:158` | `**38 · EVIDENCE A LANDING RESTS ON MUST BE RETRIEVABLE — HAND.**` |

**FOLD-ROLE-1 is not on main.** Main's `STATE-2026-10-11.md` (at `659efeedd`) predates it. It is at `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1332` in the hand's checkout, whose HEAD is `e041bb1c7`: "the hand opens docket item **FOLD-ROLE-1** (ruling 262's hardening: the fold under its own role; the chain closed to `spine_app`; DISABLE TRIGGER refused to non-superusers; plus the `synthetic` flip guard from REG-1's doors)".
- The message cites it as "in the hand's checkout, a file not on main".
- The window checks that line in H, by a fixed-string match.

**Item 52's batch file is not on main either.** The texts cite ruling 262's own line for it.

**The window's rule-36 check covers every cite.**
- It covers the 11 lines on main, the basis's four first, and also requires ruling 262's line to carry "The record's reading stands; STAGING-1 lands". Dry run (b) printed `rule 36: 11 cited lines open as cited, on main at this base; ruling 262 carries the basis's words`.
- It also checks the rulings file at its pinned sha and FOLD-ROLE-1's line in H.
- **A script compared the message's `file:line` cites with the window's checks:** 12 cited, 12 checked, `cited but unchecked: []`, `checked but uncited: []`.

## 2. The texts

All five are in `<S>/5100/land/`:
- **The message** (`land-msg-staging1.txt`). Its placeholders are `__BASE_SHA__`, `__BANNER_DOOR__` (the carried path) and `__MAKER_R7__` (a basename). It gives, in order:
  - the unit in its own words, from the witness's opening and the migration's header;
  - the net diff, 14 files, +948 −22, 28 commits;
  - the merged state and its resolution rule;
  - the schema, the ceilings and FOLD-ROLE-1;
  - the witness's 82 refusals, as door 5102 counted them;
  - the sabotages by round;
  - the checker moves and register entry 34;
  - the number 0131 under ruling 259, class 7;
  - the law list, with each line;
  - the doors round by round, each quote copied from its report;
  - the records carried;
  - the advisories taken or left;
  - the runs on the merged probe;
  - the revert line, and the basis.
- **The banner** (`banner-staging1.txt`). One paragraph, which the window wraps: 46 lines, longest 78. No line opens with a number, a list marker, a heading or a quote, and it has no at-sign.
  - **The one limit:** the banner door's report name must be 38 characters or fewer. A longer name makes its carried path one unbreakable line over 78, and the window refuses it. I checked every name length from 15 to 70; 15–38 pass.
- **The entry** (`log-entry-landing-staging1.txt`). Six lines, no at-sign, numbered 34 in its body, with the basis line.
- **The two READMEs**, in #327's and AC-10's shape: what the files are, a table (file, door or author, what it judged, last line, sha256/16), what a reader may conclude and what not, and the person-data line.
- **Person-data guard:** banner `[]`, entry `[]`, each README `[]`. The message's `['email']` is the trailer address alone; with it set aside the result is `[]`.

## 3. The window (`free-tree-window-staging1.sh`)

It is built on AC-10's window. Door 5075's round-7 A1 to A3 are taken.

**Inputs:** `EXPECT_BASE`, `LANDMSG`, `BANNER_DOOR`, `MAKER_R7`. There is no `ANCHOR` input, and if one is set the window refuses.

**Refusals:**
- HEAD, and the remote's main by `ls-remote`, must equal `EXPECT_BASE`.
- Porcelain must be empty, no merge in progress, no PR open.
- The tip must resolve, and so must any ref for the branch.
- `a2eed0dfb` must be an ancestor of main, and the tip must not already be on main.
- **Main's last migration must be 0130.**
- **No register entry `## 34`**, and no `evidence/…/staging-1-2026-10-13/` already on main.
- The rulings file must be at its sha, and each of the 11 cites must open as cited.
- FOLD-ROLE-1 must be at its line in H.
- The six fixed records must be at their pinned sha256 in H.
- `BANNER_DOOR` must end SAFE, and neither run-time report may overwrite a carried name.
- The message must equal its pin once its three fills are mapped back.

**The origin, anchored:** `^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$`.
- It is read from `git config --get remote.origin.url`, never insteadOf-expanded, and refused on a mismatch in every run, dry or real.
- **Stand-ins use `url.<local bare>.insteadOf=https://github.com/librationhq/platform.git`.** The window prints the rewritten fetch URL it reads main from, so the window itself stays strict.
- I chose insteadOf over a "printed, not refused" check under `DRY_RUN`. It keeps the refusal identical in dry and real runs, and still lets the real run go into a throwaway copy.

**The merge:**
1. `git merge --no-ff --no-commit fcffe8192` must exit 1, and the conflicted set must be exactly the register, `test_migrations.py` and the map.
2. Hunk counts are required to be 1 (register) and 4 (`test_migrations.py`). The map's count is printed, not pinned: the map is generated, so it is regenerated whole rather than hand-merged.
3. The resolver runs, the map is regenerated, `archmap --check` must be byte-equal, and the merge is quit with `merge --quit`.

**The resolver** (`<S>/5100/land/resolve_5100.py`, pinned): round 5's rule.
- Register: main's side, a blank line, then the unit's side.
- `test_migrations.py`: hunks 1–3 keep both sides; hunk 4 keeps main's comments over the unit's one assertion.
- **Added for 5075's A1:** a refusal unless the dropped text fully matches exactly one ENABLE ALWAYS `self.assertEqual(` head, and the unit's side carries exactly one.

**The verification:**
- Every branch-side file main did not change is at the tip's blob, on disk and in the index.
- **New against AC-10:** a file main changed too that merged clean must carry exactly the branch's change, line for line (`-U0` ± lines). That file is `db/apply_harness.py`, which AC-10 touches.
- The staged set must be the 14 branch-side files plus the 10 records, and the working tree must equal the index.
- No conflict marker is left.
- Main's register is a byte-prefix of the merged one, and its tail is the branch's entry, byte for byte.
- **One ALWAYS assertion whose literal equals the count measured with the tree's own `sqltext.strip_comments`.** There is no input; any difference refuses.
- Migrations are contiguous 0001–0131, the last being `0131_a_staged_event_is_kept.sql`.
- `ALLOWED_WEAKENINGS` has no duplicate key, and 0129, 0130 and 0131 each appear once.
- The person-data guard runs over each record.

**The carry step (rule 38):** six fixed records, plus the banner door's report and `MAKER_R7` copied under their own names, plus two filled READMEs. That is 10 files. Each copy is `cmp`-checked, then `git add`.
- `evidence/doors/staging-1-2026-10-13/`: door 5101 and 5102, rounds 4 and 5, the banner door's report, and the README.
- `evidence/makers/staging-1-2026-10-13/`: my rounds 5, 6 and 7, and the README.

**The banner** is insertion-only, directly under the Now anchor. **The entry** is append-only and six lines. `DRY_RUN=1` uses a temporary clone, which it deletes.

## 4. The dry runs and the controls, pasted

**The stand-ins** are built in scratch only, never pushed:
- `stand-a.git`: main `659efeedd`.
- `stand-b.git`: main `1b983a141` = AC-10's probe `d7e6c0bd2` plus `exchange/RULINGS_2026-10-13.md` at sha256 `475970897b525c61…`. Made with plumbing; its diff against `d7e6c0bd2` is that one file.
- Both read the shared object store through alternates.
- The landing clones `probe-a` and `probe-b` are `--shared` clones whose origin is the GitHub URL, rewritten by insteadOf. Both are kept, porcelain 0.

**(a)** `probe-a` at `659efeedd`. Exit 1:
```
  origin: https://github.com/librationhq/platform.git, rewritten by url.insteadOf to …/5100/land/stand-a.git for this read (a stand-in)
REFUSE: main's last migration is not 0130, so 0131 is not this landing's number
```

**(b)** `probe-b` at `1b983a141`. Exit 0:
```
  rule 36: 11 cited lines open as cited, on main at this base; ruling 262 carries the basis's words
  ARCHITECTURE_MAP.md: 3 conflict hunks (a generated file: regenerated whole, never hand-merged)
exchange/CHECKER_CHANGES.md hunk 1: ours 258 lines, theirs 161 lines -> 420 lines
packages/spine/tests/test_migrations.py hunk 1: ours 97 lines, theirs 34 lines -> 131 lines
packages/spine/tests/test_migrations.py hunk 2: ours 16 lines, theirs 10 lines -> 26 lines
packages/spine/tests/test_migrations.py hunk 3: ours 29 lines, theirs 17 lines -> 47 lines
  anchor: main's assertion dropped (exactly the one ALWAYS head):       for s in stripped), 110,
packages/spine/tests/test_migrations.py hunk 4: ours 14 lines, theirs 8 lines -> 19 lines
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  = the branch's change over main's version (main changed it too; 72 lines, line for line): db/apply_harness.py
  = tip's blob: [the other ten branch-side files, each listed]
  register: HEAD's 250650 bytes are a byte-prefix; the tail is the branch's entry byte for byte (162 lines, 38050 bytes)
  test_migrations.py: one ALWAYS assertion, stripped), 112, — measured 112 over 131 migrations (0001–0131)
  ALLOWED_WEAKENINGS: 66 keys, no duplicate, 0129, 0130 and 0131 each once
  carried: [10 lines, each with sha256/16 and pii []]
  staged: 24 paths = 14 branch-side + 10 carried records; the working tree equals the index
DRY RUN — nothing written. Would insert 46 banner lines + 1 blank (+47 -0) at fix_plan.md line 19, directly under the Now anchor …
  longest line 78 chars; no line opens with a number, a list marker, a heading or a quote; no at-sign; person-data [] for the banner and the entry
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-13 — product landing: every staged event is kept by the schema, for every write…
DRY RUN — every refusal passed and the merge, the carry and their checks held in a temporary clone (deleted); <clone> was not written
```
- The stand-in reports in (b): `BANNER_DOOR = …/DOOR-STAGING1-a-r3-5101.md` (it ends SAFE) and `MAKER_R7 = …/M-STAGING-1-5100-round4-report.md`.

**The real run** into `throw-b`, a `--shared` copy of `probe-b` configured the same way. Exit 0, the same lines as (b), then:
```
banner inserted directly under the Now anchor (46 lines, longest 78); the entry appended to the log
=== read-back ===
  fix_plan: +47 -0   log: +6 -0   (removed must be 0)
  residue: 26 lines (the staged branch-side files and carried records + fix_plan + log), as expected
READY — gate: …
```
- Staged numstat: 24 paths, +2193 −22.
- Kept in `land/dryrun/`: `staged-numstat.txt`, `residue.txt`, `inserted.diff`, `evidence-staged.txt`, `merge-output-real-throw.txt`.
- `throw-b` is deleted.

**Controls** (each a dry run, each refused before any merge):

| control | exit | output |
|---|---|---|
| wrong SHA (`EXPECT_BASE=659efeedd`, on `probe-b`) | 1 | `REFUSE: HEAD 1b983a141 != 659efeedd` |
| a report not ending SAFE (`DOOR-STAGING1-b-5102.md`) | 1 | `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-STAGING1-b-5102.md` |
| wrong remote URL (origin a local path) | 1 | `REFUSE: origin is not the GitHub remote: …/5100/land/probe-b` |
| a local path ending `github.com/librationhq/platform.git`, which AC-10's unanchored check admitted | 1 | `REFUSE: origin is not the GitHub remote: …` |
| the message pin off ("Never revert any part of it.") | 1 | `REFUSE: the message differs from the pinned bytes beyond its three fills` |
| an `ANCHOR` input | 1 | `REFUSE: this window takes no ANCHOR input; the assertion's literal must equal the measured count` |

**Other checks**
- `evals/check_landing.py --message` on the filled message: exit 0. It printed `founder 2026-10-13 · ruling 262 (exchange/RULINGS_2026-10-13.md:13 — the record's reading stands; STAGING-1 lands) · …`.
- `git interpret-trailers --parse`: exactly three trailers, `Landing-Basis:`, `Claude-Session:` and `Co-Authored-By:`.
- Person-data: banner `[]`, entry `[]`, READMEs `[]`, each of the six fixed records `[]` (with and without the trailer exemption), and the message `[]` once the trailer address is set aside.

## 5. SUMS (`land/SUMS-staging1.txt`, 31 lines)

**The 14 branch-side files at `fcffe8192`**, among them:
- `0131_a_staged_event_is_kept.sql` `c429cad1bbebb4e9c8a5e296d60307b7a4ac3caeca0cc846a2359333fe04527f`
- `exchange/CHECKER_CHANGES.md` `68fb89fb731792ed…`
- `test_migrations.py` `9c01c424603d2647…`
- `test_staging_kept.py` `25e9f1706d7814ba…`

**The six fixed records:**

| record | sha256 |
|---|---|
| `DOOR-STAGING1-a-r4-5101.md` | `7de934a8bea0dc25022e05dffd08750617e2369208e7d8b6f31d06dc0c83c934` |
| `DOOR-STAGING1-b-r4-5102.md` | `73d4bbe4fa85dcebb12301a62abac255367babd6b07b06878ffa5a880370a4e0` |
| `DOOR-STAGING1-a-r5-5101.md` | `861e6b3c995f8e73c2cd11d1346d7cb9c28662b3915d1915b0323bbebf43ba1c` |
| `DOOR-STAGING1-b-r5-5102.md` | `15d43d572264e779626b28bab3d6b1fedfaa27964b556183032f8a0f6e92f08d` |
| `M-STAGING-1-5100-round5-report.md` | `9f8fd36ee23f9b3b8f56297308b1cf131eccd6a8b6c1ad29d2886675cc54e76e` |
| `M-STAGING-1-5100-round6-report.md` | `115e28311bd3d237e19a5873d855c54dd9b3c7755a360380f4357b41a8dc3fb4` |

**The package:**

| file | sha256 |
|---|---|
| `land-msg-staging1.txt` | `ffae5d162b9fd43db621230b2f46be9e60bfa9918e134fa6537dbe479b96549c` |
| `banner-staging1.txt` | `729174cece2cff5a137ce6b478f3565b0991a44bb36be7250ac1087b19194229` |
| `log-entry-landing-staging1.txt` | `23d2a8f5667a8965960b74581708e5114938d57bd735cdb52225a6894d96bc82` |
| `README-doors-staging1.md` | `f08a23aec67314a93faaa283af2c0a6c2b611f32211a394bd8fe6c813a5976f3` |
| `README-makers-staging1.md` | `052f88c120593d7ee5b00617deeb31e593839cd4ebb892ad63fac30bb17a62a9` |
| `free-tree-window-staging1.sh` | `656173dcc500f9a1aa53a904164a9a0e73c5cf22bc7cf7f66baea62f5bac0579` |
| `resolve_5100.py` | `a304b044a5b7cf35a40c90ea0de95b4f5b1f8cb330543f76ad59b9ba498977cf` |

## 6. Not done, or not as the brief expected

- **The map's hunk count is not pinned.** The map is generated, so it is regenerated whole and then checked byte-equal; if R-1 or MB-1 move it, the window still holds. The register's 1 hunk and `test_migrations.py`'s 4 are pinned, and a different shape refuses.
- **Not measured on the real base.** If R-1 or MB-1 add a migration, or touch one of my test files so that it conflicts, the window refuses: fail closed, and a re-cut is needed. Stand-in (b) uses AC-10's probe `d7e6c0bd2` (AC-10 at `77b93485c`), not AC-10's later tip `436acf0de`. That tip changes only 0130's header comments and its register entry.
- **Two of my own slips,** both caught before any use:
  - a zsh word-split error produced two misnamed message fills with an empty base; I deleted them and refilled with explicit arguments;
  - two banner lines opened with a number; I reworded them, and the wrap check now passes for every name of 15–38 characters.
- **The `__MAKER_R7__` and banner-door fills are the hand's,** once this report and the banner door's report are saved.

## Doors owed

- **A fresh banner door before the window,** on the filled texts. Its report is passed as `BANNER_DOOR` and carried.
- **The records door,** at the pull request.

## The tip

`fcffe81928e499c6b5470d91c9d5baca1af05ab2`

The package is in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5100/land/`.
