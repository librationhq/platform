*Saved verbatim by the orchestrating hand from maker 5103's round-3 SubagentHandback message (REG-1's landing package built under the scratchpad and proven on a stand-in of the main of its turn: the dry run exit 0, the real run into a throwaway exit 0, fourteen controls refusing as built; two decisions put to the hand — the resolver writes the re-key 0129→0133 and the ALWAYS anchor 113 at landing, bytes no door has read, and entry 39 is cited from the state file's :1836 rather than the :1729 the hand's brief named; the module runs held; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:04 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: (1) the resolver's written lines stand and doors 5107 and 5108 read them on the stand-in before the banner door, as J6's handoff.py resolution was read; (2) the :1836 cite is right — the hand's brief named :1729, where item 9 lists REG-1 as 40, and the re-ordering to 39 is at :1836; both are cited. The maker discloses one slip (three reads of the frozen worktree with `git -C` before switching to the shared store; nothing written).*

MAKER 5103, round 3: REG-1's landing package (entry 39) is built under `<S>/5103/land/` and proven on a stand-in of the main of its turn. The window's dry run on that stand-in exits 0. Its real run into a throwaway exits 0. All twelve window controls refuse as built (plus a variant of c5 and two resolver controls).

`<S>` is the session scratchpad your brief names. I am Claude Opus 5.5. Clock 04:29–05:02 IST, 2026-10-14, from `date`. Nothing pushed, nothing fetched, no `gh` write (one real `gh pr list` read: 0 open at 05:01:47), nothing written in H, no container named 5103.

**Slip:** the frozen W was read three times with `git -C W` (`rev-parse --verify` and `log`) before I switched every read to the shared object store (`git --git-dir=<main repo>/.git`). Nothing was written there.

**The load hold is obeyed:** no test module, no db-apply, no web suite and no npm has run since your message. The held runs are listed in §8.

**Two decisions are yours before a banner door reads (§2):**
- **The landing writes bytes no door has read.** REG-1's migration is re-keyed 0129 → 0133, and its ALWAYS anchor becomes 113.
- **Entry 39 comes from a different state-file line than the one you named.** Your 39 comes from line 1836, not line 1729.

## 1. The base, measured
- `git merge-base a2eed0dfb 74ecb4351` gives `a2eed0dfb`.
  - That is not REG-1's base: the branch's first commit's parent is `e397136c5`, and so is `git merge-base 89416c7b7 74ecb4351`.
  - `e397136c5` is an ancestor of main `89416c7b7`.
- None of the six landing tips is an ancestor of REG-1 (`dd03c699c`, `fcffe8192`, `db89321a7`, `9d049f2f6`, `dc0adf8ee`, `07cbe0da2`).
- So the merge is **a plain `git merge --no-ff --no-commit`**, AC-10's form, with merge base `e397136c5`.
- REG-1 is 15 commits over `e397136c5`, 0 merges. `diff --numstat --no-renames`: 10 files, +713 −12, 4 A and 6 M.
- **Files changed on both sides since `e397136c5`** (`comm`):

| side | shared with REG-1 |
|---|---|
| main `89416c7b7` | map, register, `test_migrations.py` |
| AC-10, STAGING-1 | those three + `db/apply_harness.py` |
| MB-1, the appeals, EM-1, J6 | map, register |

  The union is 4 files. On the stand-in exactly those 4 conflict.
- **Migration number.** Main's last migration is 0129 (HARDENER-1). AC-10's tip carries 0130, STAGING-1's 0131 and the appeals' 0132; each was re-keyed on its own branch, in doored commits (`40447c6ec`, `35b4a07cf`, `8d9a76ba6`). MB-1, EM-1 and J6 add none. **REG-1's number is 0133.**
- REG-1 changes neither the contract, the ledger nor `PROVISIONAL_SETTINGS.md`.
- The tip's register heading cites ruling 259 class 5. The ruling opens on main (`RULINGS_2026-10-13.md:7`): `**259 — The ten standing authorities, granted.**`.

## 2. Decisions and findings
1. **The re-key and the anchor are written at landing (your decision).** AC-10, STAGING-1 and the appeals re-keyed and re-counted their anchors on their branches, doored. REG-1's branch is frozen at 0129 with ALWAYS 107. So the resolver:
   - renames the file to 0133;
   - moves its name line and its `schema_migrations` row;
   - inserts a 7-line dated note (bytes depend only on the tip; pinned `c359a8b0c88f47d4`);
   - sets `test_migrations.py`'s ALWAYS assertion to main's value + REG-1's own +1 (112 → 113 on the stand-in), counted and asserted over the corpus;
   - writes three dated passages there (4, 6 and 3 lines).

   The texts say: "No door has read the lines the resolver writes".

   REG-1's own doored header already says "Whichever lands later re-keys to the next free number" and "The later landing re-measures them".
   - **Recommendation:** keep this, and have doors 5107 and 5108 read the resolver's written lines on the stand-in before the banner door. That is what you decided for J6's handoff resolution.
   - **Alternative:** a branch round 4, re-keyed and re-measured, then doored and re-pinned.
2. **Entry 39.** `STATE-2026-10-11.md:1729` (item 9) lists "REG-1 40". The 39 is your re-ordering at line 1836. The texts cite both lines; main's copy (427 lines) predates both.
3. **No report on REG-1 ends REFUSED:** all four door reports end SAFE. So there is no refusal heading to copy.
4. **`db/apply_harness.py`.** STAGING-1's `probe_0131_staged_event_is_kept` and REG-1's `probe_0129_operator_roles` conflict at one place. Both are kept, main's first. The window proves the union carries both sides' patches line for line.

## 3. The texts (sha256/16 · lines · bytes)

| file | sha16 | lines | bytes | placeholders |
|---|---|---|---|---|
| `land-msg-reg1.txt` | `29eccb35187d4441` | 59 | 13077 | `__BASE_SHA__`, `__BANNER_DOOR__` |
| `banner-reg1.txt` | `c1674d4b030c3971` | 1 | 2687 | `__BANNER_DOOR__` |
| `log-entry-landing-reg1.txt` | `e44e644a84a49cea` | 6 | 2707 | none |
| `README-doors-reg1.md` | `fd492be4c40f8d6d` | 36 | 5459 | `__BANNER_NAME__`, `__BANNER_SHA16__` |
| `README-makers-reg1.md` | `23a0c8c3c2178665` | 25 | 3093 | none |

- The message is generated from `land-msg-reg1.src.txt` by `pin_5103.py`, which fills the migration pin and the runs section.
- **Banner:** wrapped to 39 lines, longest 78, `bad []` for 7 name lengths, no "@".
- **Doors README:** 5 rows, with columns door, its round, the unit's round, what it read, last line, sha16. Each column is described, including door 5108 round 1's opening-lines exception.
- **Makers README:** 2 rows; it states it lists no last line.
- **Account-name class (counted, never printed):**
  - doors: 3 files, 8 occurrences (5107 r1: 3, r2: 4; 5108 r1: 1);
  - makers: 2 files, 3 occurrences;
  - all inside paths;
  - main holds the class in 287 files under `evidence/` at `89416c7b7` (`git grep -l | wc -l`).
- **`check_landing.py --message`** (main's copy = the stand-in's) on the filled copy: `check_landing_exit=0`, first output line "founder 2026-10-13 · ruling 259 (exchange/RULINGS_2026-10-13.md:7 — …".
- **`interpret-trailers --parse`:** `Landing-Basis Claude-Session Co-Authored-By`. The last blank line is 56 of 59.
- **Person-data guard:**
  - message `['email']` raw (the trailer), `[]` without it; its "@" are on line 5 (the reflog quote) and line 59;
  - banner, entry and both READMEs (filled): `[]`.
- **Quotes:** `quotes_5103.py`: 30 quotations checked verbatim against their source lines, `failures []`. The other quoted spans are README column labels.
- **Coverage sentence,** from each report's heading line:
  - round 1 at `e3fc04f14`: door 5107 "the ordinary door over REG-1"; door 5108 "the ruling 64(b) bypass door over REG-1";
  - round 2 `e3fc04f14..74ecb4351`: door 5107 "the ordinary door over REG-1 round 2"; door 5108 "the ruling 64(b) bypass door over REG-1's delta".
- **Push time,** from the reflog only: "74ecb4351 refs/remotes/origin/claude/reg1-5103@{2026-10-13 12:59:18 +0530}: update by push".
- **Left advisories** are quoted by heading with file:line: 5107 r2 A1 (:81), A2 (:85); 5108 r2 A2 (:93), A3 (:98), A4 (:102). The texts say the superuser DISABLE TRIGGER path is not named in REG-1's bytes; I grepped the added lines and confirmed it.
- **Basis:** `Landing-Basis: founder 2026-10-13 · ruling 259 (exchange/RULINGS_2026-10-13.md:7 — "Grant all ten (Recommended)": class 5, …) · landed under his general delegation of 2026-10-13, rulings 265 and 276 (…:21 and :51, …) · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): …`.
- **Trailers:** the session URL you named and Fable 5.1, contiguous.

## 4. The window (`free-tree-window-reg1.sh`, `0a60744e9345bcfd75755b1d52582803998d5fa0841e46e62c6f7e27bb253cec`, 361 lines)
Built by `pin_5103.py` from the template (`fc054dea44dcafbe`). Inputs: `EXPECT_BASE`, `LANDMSG` (two fills, via `fill_5103.py`), `BANNER_DOOR`; `DRY_RUN`; `H_DRY` (dry runs only).

**Refusals, in order:**
1. `H_DRY` without `DRY_RUN`.
2. The base's shape; the message file exists.
3. The banner door: path regex (top level, journeys/, floors/ or appeals/), exists, ends SAFE, no name collision.
4. `CARRY_FIXED` is 6 rows; each exists, matches its sha256 and has its pinned last line.
5. The five texts, the resolver and its headings file each match their pins.
6. No placeholder in the entry or the message.
7. The base sentence and the banner fill each appear once; the message equals its pin modulo the two fills.
8. On main; HEAD = `EXPECT_BASE`.
9. Origin: one anchored GitHub URL; an insteadOf rewrite refuses unless `DRY_RUN`; every push URL anchored (pushurl and pushInsteadOf), refusing unless `DRY_RUN`.
10. The remote's main = base; tree clean; no `MERGE_HEAD`; no open PR.
11. Tip and `e397136c5` present; branch refs agree; base an ancestor of main and of the tip; merge base = `e397136c5`; tip not on main.
12. Last migration 0132; no 0133 on main.
13. J6's 25 register headings (read from `07cbe0da2` into `headings-5103.json`) once each; none of REG-1's 2; no `## 39`.
14. No `evidence/*/reg-1-*`.
15. The tip changes neither the contract, the ledger nor the settings.
16. The rulings file at `475970897b525c61…`; 13 rule-36 cites open as cited.
17. `fix_plan.md` and the log untouched.
18. The merge exits 1, and the conflicted set is the four or the three without the register.
19. Resolver, archmap regenerate, the 0129 path removed, add, `archmap --check`, `merge --quit`, no `MERGE_HEAD`, 0129 gone from disk, `PIN_MIG`.
20. The carry, the README fills, `cmp` of each copy.
21. Verification:
    - both-sides set = the four;
    - branch side 10 files with the migration;
    - 5 at the tip's blob, 0129 out of the index;
    - the harness carries both patches;
    - contract, ledger and settings are main's blobs;
    - 9 carried, 6 under doors;
    - staged set exact, working tree = index;
    - no marker; no sealed path;
    - the register rule;
    - migrations 0001–0133 contiguous, and `test_migrations` asserts the merged corpus's counts;
    - `check_source`;
    - the guard (net `[]`, READMEs raw `[]`), 43-character runs, digest-claim lines.
22. Banner and entry: head, not already present, wrap rule, insertion-only, six lines, no "@", guard, append-only.
23. Real-run read-back: 0 removed lines; exact residue.

## 5. The resolver (`resolve_5103.py`, `dbb6b7c556bbab8c`, 246 lines)
- **Register:**
  - the tip must be the base plus a suffix;
  - hunk shape: exactly 1 hunk, and each side with its context must equal HEAD's or the tip's file;
  - clean shape: the bytes must equal HEAD + the addition;
  - writes HEAD + REG-1's 35 lines;
  - J6's 25 headings once each, REG-1's 2 once each.
- **Harness:** 1 hunk. The tip side must be REG-1's whole `probe_0129_operator_roles`, a contiguous run in the tip. The HEAD side must be a probe main added after the base. Writes HEAD's side + 2 blank lines + the tip's. Each function defined once and called once in `main()`.
- **`test_migrations.py`:** exactly 3 hunks, identified by REG-1's opening line (the `_WEAKENING` note, the docstring, the anchor).
  - Each side is a contiguous run of its own file, comments or prose only.
  - The anchor hunk must end in the ALWAYS assertion with main's value on HEAD's side and the tip's on its side.
  - Every asserted anchor (base, main, tip) must equal its own corpus count, using the test's `strip_comments`.
  - REG-1's delta must be (1, 1).
  - Writes each HEAD side + tip side + dated lines, and the assertion at main + 1.
- **Map:** HEAD's side; the window regenerates it.
- **Migration:** main's last + 1 must be 0133; main must hold the four files the note names; the source must be the tip's blob in the expected shape. Writes 0133 and deletes 0129.
- **No marker left** anywhere.

## 6. The carry (rule 38): 9 files
Counted as 6 fixed reports + the signing banner door's report + 2 READMEs. 6 go under `evidence/doors/reg-1-2026-10-14/` (4 + banner + README) and 3 under `evidence/makers/reg-1-2026-10-14/` (2 + README).

| file | sha16 | last line |
|---|---|---|
| DOOR-REG1-a-5107.md | 8a43fcbc6c52567a | SAFE |
| DOOR-REG1-a-r2-5107.md | 523d1b8f1d513f94 | SAFE |
| DOOR-REG1-b-5108.md | 8ee76ff7ebd303fd | SAFE |
| DOOR-REG1-b-r2-5108.md | 97c7545282be2089 | SAFE |
| M-REG1-5103-report.md | 861055a864432dfd | "The scratch captures of every red, green and sabotage run are in …" |
| M-REG1-5103-round2-report.md | 44a96614640cbebb | "The run captures are in …" |

- **Guard (main's `pii.py`):** raw `[]` and net `[]` for all six; 0 runs of 43 characters; 0 digest-claim lines; **0 literal SSH-remote spellings**.
- **No other REG-1 report exists** under the session directory (`find -iname '*reg1*'`), and there is no investigator's report.
- My round-3 report is not carried.

## 7. Runs and controls (pasted)
- **Dry run on the stand-in** (load 4.21), exit 0:
  - `merge: git merge --no-ff --no-commit 74ecb4351 (merge base e397136c5), conflicted: ARCHITECTURE_MAP.md db/apply_harness.py exchange/CHECKER_CHANGES.md packages/spine/tests/test_migrations.py`
  - `packages/spine/tests/test_migrations.py: 3 hunks … the ALWAYS assertion 112 (main) / 107 (tip) -> 113 = main's 112 + REG-1's own +1; RLS merged clean to 65; dated lines written: 4 + 6 + 3`
  - `db/migrations/0133_the_campus_seats_its_roles.sql: the resolver's bytes are the pinned c359a8b0c88f47d4`
  - `db/apply_harness.py: the resolution carries both sides' patches line for line`
  - `migrations: 133, 0001-0133 contiguous; test_migrations asserts the merged corpus's ALWAYS 113 and RLS 65`
  - `check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c`
  - `staged: 19 paths = 10 branch-side + 9 carried records; no sealed path; the working tree equals the index`
  - `Would insert 39 banner lines + 1 blank (+40 -0)`; `Would append 6 lines (+6 -0)`
- **Real run into the throwaway `tw`,** exit 0. It used the real-run copy `harness/free-tree-window-reg1.realrun.sh`: one line changed (the insteadOf refusal echoes), the push URL set to GitHub's SSH form, and a stand-in `gh` on PATH.
  - `fix_plan: +40 -0   log: +6 -0`; `residue: 21 lines … as expected`; `READY`.
  - Staged `19 files changed, 1768 insertions(+), 12 deletions(-)` (13 A, 6 M). Outside `evidence/`: 10 files +734 −12 (the migration +177, `test_migrations.py` +32 −2). `evidence/`: 9 files +1034.
- **Controls** (all exit 1, verbatim):
  - c1 `REFUSE: HEAD bedaf65cd != 850569f16`
  - c2, base without J6 (`850569f16`): `REFUSE: main does not hold J6's 25 register headings once each (0 of 25), so this is not REG-1's turn`
  - c3, base with REG-1's heading (`698ba2d55`): `REFUSE: main already holds 1 of REG-1's 2 register headings`
  - c4, tampered file via `H_DRY`: `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-b-r2-5108.md in the hand's checkout is not the pinned bytes`
  - c5, a SAFE row pinned REFUSED (REG-1 has no REFUSED row, so this is the mirror of J6's control): `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-b-5108.md does not end with its pinned last line`
  - c5b, banner door ending REFUSED: `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-MB1-banner-5126.md`
  - c6, pushurl mirror (real run): `REFUSE: a push URL of origin is not the GitHub remote: https://github.com/someone-else/platform.git`
  - c7, pushInsteadOf (real run): `REFUSE: a push URL of origin is not the GitHub remote: <S>/5103/land/sr-remote.git`
  - c8, the pinned window's real run behind insteadOf: `REFUSE: git rewrites origin to <S>/5103/land/sr-remote.git (a url.<base>.insteadOf), which is not the GitHub remote`
  - c9, message one word off ("plain" → "simple"): `REFUSE: the message differs from the pinned bytes beyond its two fills`
  - c10, a marker left in the register: `REFUSE: a conflict marker is left in exchange/CHECKER_CHANGES.md`
  - c11, carry count off by one: `REFUSE: the carried records are 9 files, not 10 (6 under …, 3 under …)`
  - c12, REG-1 already landed (`3a61da7d7`): `REFUSE: main's last migration is 0133, not the appeals' 0132, so this is not REG-1's turn and 0133 is not its number`
  - c13, a register line dropped (resolver): `REFUSE (resolver): the register hunk's second side with its context is not the tip's register`
  - c14, main's anchor value altered (resolver): `REFUSE (resolver): packages/spine/tests/test_migrations.py: a hunk side is not a contiguous run of its own file`
- No `dry.*` directory is left. The real `gh` read 0 open PRs at 05:01:47.

## 8. Held under your load hold (not run)
- In `<S>/5103/land/mods/` (the landing tree by `checkout-index`, 1892 of 1935 tracked paths, the 43 walled names excluded unopened), at load ≤ 10:
  - `test_operator_roles`, `test_migrations`, `test_tenant_coherence`, `test_access_matrix`, `test_suite_integrity`;
  - db-apply (the harness re-pointed to `spine-scratch-pg-5103`);
  - my additions: `test_rls_probe`, `test_tenancy_guard`, `test_schema_immutability`, `test_migration_release`, `test_fictional_register`, `test_stranger`.
- The ledger is not touched.
- `check_source` ran inside the window. It imports `tools/stranger.py` and the stdlib-only helper `stranger_capture`, and no test module.
- After "heavy ok": run these, put their results into `runs-section.txt`, re-pin (`pin_5103.py`), re-dry-run.

## 9. The stand-in, and how it differs from the real main
- **`sr-remote.git`:** `git clone --bare --no-hardlinks <S>/4956/land/sj`, then `repack -a -d`. Its alternates are the main repository's store only, plus `sr`'s objects once J6 was committed.
- **`sr`:** a `--no-hardlinks` clone of it. Origin is the GitHub https URL, with `url.<sr-remote.git>.insteadOf`.
- **J6's round-11 window, sha `6057fe13cbb4a45a`, run for real into `sr`.**
  - I first snapshotted J6's package to `<S>/5103/land/j6snap/` at 04:32. 12 files were checked against `SUMS-j6.txt`. J6's template and `pin_4956.py` had already moved at 04:28–04:29 (round 12).
  - The copy (`j6run/free-tree-window-j6.standin-5103.sh`, `b73ec4d163b88d51`; diff `j6run/window-j6-to-standin.diff`) changes three lines:
    - line 34: `L` points at the snapshot. J6's window has no `MERGE_OUT`; `L` is where it reads its pinned package and where it writes its dry-run temporaries.
    - line 147: the fetch-URL insteadOf refusal echoes.
    - line 160: the `gh` read goes to J6's stand-in `gh`.
  - Push URL: GitHub's SSH form for that run only, then unset.
  - Fills as its round-11 report names them: `EXPECT_BASE=850569f16`, its filled message (`122cfe0526e20278`), `BANNER_DOOR=…/journeys/DOOR-EM1-banner-r2-5122.md`.
  - Exit 0: `staged: 52 paths = 11 branch-side + 41 carried records`; `fix_plan: +48 -0 log: +6 -0`; `residue: 54 lines`; `READY`.
  - Committed as one commit, **`bedaf65cd`**; the stand-in remote moved by `update-ref`.
- **What is not on it:** R-1 (held); RULINGS-1's real merge; AC-10, STAGING-1, MB-1 and the appeals as their windows land them (`e7cbf35a3` is the appeals' probe of merged tips plus the rulings file); EM-1 and J6 come from their windows, but on that probe.
- **Re-stand-in owed:** J6's round-12 re-pin moves J6's window and probably its tip. A new J6 tip would change the 25 headings my window reads and the stand-in; that is the short re-stand-in round you expected.

## 10. Not proven, and ruling 241
- **Not established:**
  - the real base;
  - the held module runs;
  - any door read of the resolver's written lines;
  - CI on Python 3.12.
- **How the window treats the real main.** It pins only the re-keyed migration's bytes, which depend on the tip alone. On the real main it checks the register, the harness and `test_migrations.py` by rule. It refuses if the conflicted set or the hunk counts differ.
- **Founder spans in REG-1's doored bytes (not mine to edit):** the registry and the migration's header quote ruling 259's class-5 text and ruling 140's option text. My texts quote only ruling 259's label "Grant all ten (Recommended)", in the basis.

## Files (all under `<S>/5103/land/`)
- **The package:** `free-tree-window-reg1.sh` and `.template.sh`, `resolve_5103.py`, `headings-5103.json`, the five texts, `land-msg-reg1.src.txt`, `runs-section.txt`, `carry-fixed.txt`.
- **Helpers:** `pin_5103.py`, `fill_5103.py`, `carry_5103.py`, `quotes_5103.py`.
- **`SUMS-reg1.txt`:** 17 rows, sha16 `ad3476e35298ab7c`.
- **Run and control directories:** `runs/`, `controls/` (`c1`–`c14` captures, control clones and remotes, `h-dry/`), `harness/`, `j6snap/`, `j6run/`.
- **Stand-in and throwaway:** `sr`, `sr-remote.git` (main `bedaf65cd`), `tw` (the real run, committed as `3a61da7d7` for control c12).
- **`mods/`:** the held runs' copy.

**The hand's command (its real run):** `DRY_RUN=1` first, then `EXPECT_BASE=<9-hex main> LANDMSG=<python3 -I <S>/5103/land/fill_5103.py <base9> <banner basename> <out>> BANNER_DOOR=exchange/session-2026-10-11-claude/<banner report> bash <S>/5103/land/free-tree-window-reg1.sh <clone>`. The clone must hold `74ecb4351` and `e397136c5`.

No branch commit this round; REG-1's tip stays `74ecb435176f8aa53003e145de0ccd39d2defff3`.
