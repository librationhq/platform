*Saved verbatim by the orchestrating hand from maker 5021's round-8 SubagentHandback message (AC-10's landing package, second cut, under `<S>/5021/land/`: the basis on ruling 242 under rulings 265/276, the rule-38 carry in #327's shape, the origin refusal; the branch unchanged at `436acf0de`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:06 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. This file is the one the window's `MAKER_R8` input names.*

MAKER 5021: AC-10 round 8, the landing package's second cut, at `<S>/5021/land/`.

Round 8 is finished as the hand's message of 19:41 asked. The basis line is in the given shape, the carried records follow #327's shape, and the window has the GitHub-origin refusal. Dry run (b), the real run into a throwaway copy and all three controls behave as intended. One thing needs your decision before the window is used: R-1's origin check is unanchored, and the stand-in passes it only because of that (details under the window section).

`<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

**State**
- The branch stays at `436acf0de088b2cdb89fe19282585a3f3b969813`, with `status --porcelain --ignored` 0. No commit this round: no text the branch carries had to change.
- 0 containers named 5021.
- Nothing pushed, no fetch, no `gh` write, nothing written in H, no module runs.
- Closing clock 21:03:39 IST.

## What I found after the restart (measured 20:57 against my round-7 copies in `land/round7/`)
- Only `land-msg-ac10.txt` had moved: `64c9a8d1…` → `17e70615…`, at 19:44.
- `edit_msg_r8.py` had run to completion before the cut-off. Its diff against the round-7 copy is exactly my intended edits: the subject's rulings, the floor sentence, the ruling 259 sentence, a new "law" list, the doors' record paths, a new records paragraph, the revert line and the basis line.
- I kept all of it. The banner, the entry, the window and the SUMS were still at their round-7 shas, and I edited each in this round.

## 1. The basis line, as written

```
Landing-Basis: founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — the sixteen floors' lists stand as ratified; AC-10 is the tenth, exchange/MERGED_FLOORS_PROPOSAL.md:62) · landed under his general delegation of 2026-10-13, rulings 265 and 276 (exchange/RULINGS_2026-10-13.md:21 and :51, on main at sha256 475970897b525c61…) · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture and in CI, two checkers that built none of it signed (doors 5074 and 5075 at 436acf0de, carried under evidence/doors/ac10-2026-10-13/), and the basis declared here
```

The `Claude-Session:` and `Co-Authored-By: Claude Fable 5.1 …` lines follow it with no blank line between.

**Each cited line's opening, read at the stand-in base (`659efeedd` plus the rulings file):**
- `RULINGS_2026-10-11.md:33` → `**Ruling 242 — Act 3's floors' lists: as the ratified floors stand, all sixteen (item 5).**`
- `MERGED_FLOORS_PROPOSAL.md:62` → `| **AC-10** | 3,000 iterations = 12 durable boundaries × 250, …`. It is the tenth `| **AC-n** |` row, after AC-1 to AC-9 at :53–61.
- `RULINGS_2026-10-13.md:21` → `**265 — Item 42, and the delegation it settles.**`
- `RULINGS_2026-10-13.md:51` → `**276 — Ruling 265's reach.**`
- `RULINGS_2026-09-12.md:262` → `## 13. THE AUTHORITY THAT REPLACES IT — RULED: A DECLARED BASIS PLUS A CHECKER`

**Ruling 259 class 7** is now cited in the body, where the number is explained: `exchange/RULINGS_2026-10-13.md:7`.

**The body's rulings, kept as the unit's law, each with its line:**

| Ruling | File:line |
|---|---|
| 200 | `RULINGS_2026-09-30.md:468` |
| 71 | `RULINGS_2026-09-24.md:390` |
| 131 | `RULINGS_2026-09-30.md:69` |
| 147 | `RULINGS_2026-09-30.md:174` |
| 72 | `RULINGS_2026-09-24.md:425` |
| 64 | `RULINGS_2026-09-24.md:78` |
| 89 | `RULINGS_2026-09-24.md:989` |
| 123 | `RULINGS_2026-09-30.md:15` |
| 235 | `RULINGS_2026-10-11.md:5` |
| rule 36 | `STANDING_AUTHORITY.md:143` |
| rule 38 | `STANDING_AUTHORITY.md:158` |

The window's rule-36 check now covers all 17 cited lines, the basis's five first, by file and opening line. Dry run (b) printed `rule 36: 17 cited lines open as cited, on main at this base`. It also checks that `RULINGS_2026-10-13.md` is on main at its pinned sha.

## 2. Every changed sentence, before → after (the diffs are in `land/dryrun8/*-r7-to-r8.diff`)

**Message**
- **Subject:** `… — AC-10 (rulings 242 131 259; 64 89 123 235)` → `… — AC-10 (rulings 242 265 276; 64 89 123 235)`
- **Floor sentence:**
  - Before: "This unit builds the five kill points × two channels × 100 seeded trials, as the witness quotes them from the published floor list (exchange/FLOOR-ENUMERATIONS.md §AC-10, a file not on main), and the reconcile-or-resend inside the window."
  - After: "This unit builds the row's "1,000 = 5 kill points × 2 channels × 100", seeded, and its "15-minute ambiguity reconciliation window" (the same row)."
- **Number sentence:**
  - Before: "Migration 0130's number is the hand's under his ruling 259 class 7, after HARDENER-1 took 0129 on main (#327)."
  - After: "… under his ruling 259, class 7 (exchange/RULINGS_2026-10-13.md:7: migration numbers and provisional settings are the hand's, with the contiguity rule and a dated reason), after HARDENER-1 took 0129 on main (#327); PS-104 and PS-105 are provisional under the same class and ruling 72 (exchange/RULINGS_2026-09-24.md:425)."
- **New:** a "The law the unit is built to …" list, every body ruling with its line, as in the table above.
- **Doors opening:**
  - Before: "Every report is at exchange/session-2026-10-11-claude/floors/, a file not on main."
  - After: "The reports of rounds 1 to 5 are at exchange/session-2026-10-11-claude/floors/ in the hand's checkout, files not on main; the reports of rounds 6 and 7 are carried under evidence/doors/ac10-2026-10-13/."
- **Round 6:** `(DOOR-AC10-a-r6-5074.md)` and `(DOOR-AC10-b-r6-5075.md)` → `(evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r6-5074.md)` and `(…/DOOR-AC10-b-r6-5075.md)`.
- **Banner door:** "…and the banner names its report." → "…and the banner names its report, a file not on main."
- **New records paragraph:**
  - "The records, carried byte for byte under rule 38 (exchange/STANDING_AUTHORITY.md:158), each copy cmp-equal to the file of the same name the hand saved at …/floors/, with a README in each directory";
  - the two directories' contents, with the round-8 report as `__MAKER_R8__`;
  - "A maker's report is a claim, not a check. The commit carries the 19 branch-side paths, these nine, fix_plan.md and session/HANDOFF_LOG.md."
- **Revert:** "…the migration with the code that drives it and the checker moves with their register entry." → "…the migration with the code that drives it, the checker moves with their register entry, and the carried records."
- **Basis:** as in section 1. The old line opened "founder 2026-10-13 · his ruling 259 of 2026-10-13 …".

**Banner** (one sentence)
- Before: "round six `exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-r6-5074.md` SAFE and `…/DOOR-AC10-b-r6-5075.md` SAFE, the latter signing both journey re-bindings under ruling 123; round seven `__DOOR_R7_A__` and `__DOOR_R7_B__`; the banner door's report is `__BANNER_DOOR__`. Each report is a file not on main."
- After: "round six `evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r6-5074.md` SAFE and `evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r6-5075.md` SAFE, the latter signing both journey re-bindings under ruling 123; round seven `__DOOR_R7_A__` and `__DOOR_R7_B__`. Those four reports are carried with this landing under rule 38, beside maker 5021's reports of rounds six to eight under `evidence/makers/ac10-2026-10-13/`; the banner door's report is `__BANNER_DOOR__`, a file not on main."
- The window fills `__DOOR_R7_A__` and `__DOOR_R7_B__` with the carried paths `evidence/doors/ac10-2026-10-13/<basename>`.

**Entry** (line 6 only)
- Before: "Basis: founder 2026-10-13 — his ruling 259 class 7 … their reports and the banner door's are named in the banner, files not on main. …"
- After: "Basis: founder 2026-10-11 — ruling 242 (`exchange/RULINGS_2026-10-11.md:33`; AC-10 is the tenth of the sixteen floors, `exchange/MERGED_FLOORS_PROPOSAL.md:62`), landed under his general delegation of 2026-10-13 (rulings 265 and 276, `…:21` and `:51`), on ruling 13's three conditions (`…:262`); the number 0130 is the hand's under ruling 259, class 7, and the instrument changes stand under rulings 64, 89, 123 and 235. …Under rule 38 the reports of rounds 6 and 7 are carried under `evidence/doors/ac10-2026-10-13/`, and maker 5021's reports of rounds 6 to 8 under `evidence/makers/ac10-2026-10-13/`; the banner door's report is named in the banner, a file not on main. …"
- Still six lines, with no "@".

**Floor-enumerations file**
- No sentence of the five package texts rests on `exchange/FLOOR-ENUMERATIONS.md` now (grep count 0 in each).
- Three branch files the landing carries as tip blobs do cite it. The hand decides:
  - `packages/spine/tests/test_ac10_crash_replay.py:4`: "**THE FLOOR, IN THE LANE'S OWN WORDS** (`exchange/FLOOR-ENUMERATIONS.md` §AC-10, copied there from the founder lane `:74`; the ratified row is `exchange/MERGED_FLOORS_PROPOSAL.md:62`): the five kill points …";
  - `packages/spine/tests/test_workorder.py:245`: "copied from the founder lane `:74` into `exchange/FLOOR-ENUMERATIONS.md` §AC-10";
  - `exchange/CHECKER_CHANGES.md:745`: "…carrying the race leg's whole sentence from the founder lane (via `exchange/FLOOR-ENUMERATIONS.…".

## 3. The evidence tree as staged (real run into the throwaway copy)

Round-7 and round-8 slots used stand-ins, since those reports don't exist yet. The window filled the READMEs' placeholders.

| sha256/16 | bytes | path |
|---|---|---|
| `0fac70782bcb7d4d` | 15153 | `evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r5-5074.md` (stand-in for round 7 a) |
| `e03722c6b1e70824` | 13329 | `evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r6-5074.md` |
| `4e9b9148385fdec3` | 14511 | `evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r5-5075.md` (stand-in for round 7 b) |
| `efd9a258b901d098` | 11633 | `evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r6-5075.md` |
| `df838e258b628f7a` | 3829 | `evidence/doors/ac10-2026-10-13/README.md` (filled with the stand-ins) |
| `3632c7204fc35ca6` | 10816 | `evidence/makers/ac10-2026-10-13/M-AC10-5021-round5-report.md` (stand-in for round 8) |
| `d20dec9e05588f01` | 13904 | `evidence/makers/ac10-2026-10-13/M-AC10-5021-round6-report.md` |
| `a59862d2b5842e07` | 19120 | `evidence/makers/ac10-2026-10-13/M-AC10-5021-round7-report.md` |
| `2f57b20465d776ab` | 2903 | `evidence/makers/ac10-2026-10-13/README.md` (filled with the stand-in) |

- Every copy `cmp`-equals the hand's file; the window checks this before staging.
- Person-data:
  - every file returns `[]`, except `M-AC10-5021-round7-report.md`, which returns `['email']` from the one trailer address and `[]` once it is set aside;
  - the window refuses on anything else;
  - each README must return a bare `[]`.
- Staged: 28 paths, 19 branch-side plus 9 carried. The residue is 30 lines, those 28 plus `fix_plan.md` and `session/HANDOFF_LOG.md`.
- The READMEs follow #327's shape: what the files are, a table (file, door or author, what it judged or concerns, last line, sha256/16), what a reader may conclude and what not, and the person-data line.
  - The round-7 rows say only "its own first lines name what it read", because those doors have not run yet.

## 4. The window diff (round 7 → round 8; 195 changed lines, in `land/dryrun8/window-r7-to-r8.diff`)

- **New input** `MAKER_R8`, a path under `…/floors/M-AC10-5021-roundN-report.md` that must exist in H.
  - The round-7 door reports and the round-8 report are copied under their own basenames.
  - The window refuses a basename that would overwrite a fixed record.
- **Four fixed records** pinned by full sha256 in the hand's checkout: the round-6 door reports and maker reports 6 and 7.
- **New pins:** the two README templates. The message now carries four placeholders, `__BASE_SHA__`, `__DOOR_R7_A__`, `__DOOR_R7_B__` and `__MAKER_R8__`, mapped back before its pin is checked.
- **R-1's origin refusal**, the same regex `github\.com[:/]librationhq/platform(\.git)?$`. The URL is read into a variable first, so a pipe into `grep -q` cannot fail by SIGPIPE under `pipefail`.
- **New refusals:**
  - main must not already hold `evidence/doors/ac10-2026-10-13/` or `evidence/makers/ac10-2026-10-13/`;
  - the rule-36 check moved into Python, now 17 cites.
- **After the merge** is resolved and quit, a carry step:
  1. `cp` each record;
  2. fill the READMEs (names and sha16 of the run-time reports);
  3. `cmp` every copy;
  4. `git add` both directories.
- **The verification** now requires the staged set to equal the branch-side files plus exactly 9 records, and runs the tree's own person-data guard over each record.
- **The banner/entry step** also asks the person-data guard of the filled banner and the entry, and refuses unless both return `[]`.
- `git merge --quit` is kept, so the gate makes one non-merge commit.

**For your decision — the origin check is unanchored.** The stand-ins pass it only because their bare origins live at paths ending in `…/stand/github.com/librationhq/platform.git` (dry run b, the throwaway) and `…/stand-a/github.com/librationhq/platform.git` (dry run a). R-1's regex is unanchored, so any local path with that suffix passes. A fully anchored form, `^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$`, would close that. It would also make any stand-in dry run impossible without the network. R-1's own window carries the same regex.

The stand-in commit `0c39ea2ea` is kept for dry run (b). It is `659efeedd` plus `exchange/RULINGS_2026-10-13.md`, simulating #328, made with plumbing in the scratch bare repo and never pushed.

## 5. The dry runs and the controls, pasted

**(a)** `<S>/5021/land/probe`, main `659efeedd`, origin main `659efeedd`. Exit 1:
```
REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)
```

**(b)** `<S>/5021/land/probe-r328`, main `0c39ea2ea`. Exit 0:
```
  rule 36: 17 cited lines open as cited, on main at this base
exchange/CHECKER_CHANGES.md hunk 1: ours 34 lines, theirs 243 lines -> 278 lines
  map Total: main's | **Total** | **65** | **92** | **233** | **64** | **52** | | unit's kept: | **Total** | **65** | **95** | **234** | **64** | **52** |
ARCHITECTURE_MAP.md hunk 1: ours 2 lines, theirs 2 lines -> 3 lines
packages/spine/tests/test_migrations.py hunk 1: ours 18 lines, theirs 79 lines -> 97 lines
packages/spine/tests/test_migrations.py hunk 2: ours 4 lines, theirs 12 lines -> 16 lines
packages/spine/tests/test_migrations.py hunk 3: ours 6 lines, theirs 22 lines -> 29 lines
  anchor: main's assertion dropped:                 for s in stripped), 107,
packages/spine/tests/test_migrations.py hunk 4: ours 5 lines, theirs 12 lines -> 14 lines
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  = tip's blob: db/apply_harness.py
  = tip's blob: db/migrations/0130_an_ambiguous_send_reconciles_or_resends.sql
  = tip's blob: design/console/DESIGN.md
  = tip's blob: exchange/PROVISIONAL_SETTINGS.md
  = tip's blob: packages/spine/notify/restore_reach.py
  = tip's blob: packages/spine/notify/send.py
  = tip's blob: packages/spine/tests/delivery_receipt_model.py
  = tip's blob: packages/spine/tests/test_ac10_crash_replay.py
  = tip's blob: packages/spine/tests/test_delivery_receipt_matrix.py
  = tip's blob: packages/spine/tests/test_journey_3_recipient_guided.py
  = tip's blob: packages/spine/tests/test_journey_4_maintainer_recovers.py
  = tip's blob: packages/spine/tests/test_send_worker.py
  = tip's blob: packages/spine/tests/test_workorder.py
  = tip's blob: packages/spine/worker.py
  = tip's blob: tools/stranger_sources.json
  = tip's blob: web/src/console/lexicon.ts
  register: HEAD's 196398 bytes are a byte-prefix; the tail is the branch's entry byte for byte (244 lines, 57594 bytes)
  test_migrations.py: one ALWAYS assertion, stripped), 110, — measured 110 over 130 migrations (0001–0130)
  ALLOWED_WEAKENINGS: 65 keys, no duplicate, 0129 and 0130 each once
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r5-5074.md  0fac70782bcb7d4d  pii []
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r6-5074.md  e03722c6b1e70824  pii []
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r5-5075.md  4e9b9148385fdec3  pii []
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r6-5075.md  efd9a258b901d098  pii []
  carried: evidence/doors/ac10-2026-10-13/README.md  df838e258b628f7a  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round5-report.md  3632c7204fc35ca6  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round6-report.md  d20dec9e05588f01  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round7-report.md  a59862d2b5842e07  pii ['email'] (the trailer address only)
  carried: evidence/makers/ac10-2026-10-13/README.md  2f57b20465d776ab  pii []
  staged: 28 paths = 19 branch-side + 9 carried records; the working tree equals the index
DRY RUN — nothing written. Would insert 59 banner lines + 1 blank (+60 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI
  first: > **⟢ 2026-10-13 · A KILLED SEND IS RECOVERED BY THE BEAT, AND AN AMBIGUOUS
  last:  > activation, no real wire.
  longest line 78 chars; no line opens with a number, a list marker, a heading or a quote; person-data [] for the banner and the entry
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-13 — product landing: an ambiguous send reconciles or resends once, and a kille
DRY RUN — every refusal passed and the merge, the carry and their checks held in a temporary clone (deleted); <clone> was not written
```

**The real run** into a throwaway `--shared` copy of (b), which was then deleted. Exit 0:
```
banner inserted directly under the Now anchor (59 lines, longest 78); the entry appended to the log
=== read-back ===
  fix_plan: +60 -0   log: +6 -0   (removed must be 0)
  residue: 30 lines (the staged branch-side files and carried records + fix_plan + log), as expected
READY — gate: …
```
The inserted bytes, the staged numstat and the residue list are kept in `land/dryrun8/`.

**Controls** (each a dry run; each refused before any merge):

| Control | Exit | Output |
|---|---|---|
| Wrong SHA (`EXPECT_BASE=659efeedd` on the `0c39ea2ea` stand-in) | 1 | `REFUSE: HEAD 0c39ea2ea != 659efeedd` |
| A report not ending SAFE (`BANNER_DOOR=…/floors/DOOR-AC10-a-5074.md`, which ends REFUSED) | 1 | `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-5074.md` |
| Wrong remote URL (a `--shared` copy whose origin is the local path `…/land/probe-r328`; copy deleted after) | 1 | `REFUSE: origin is not the GitHub remote` |

**Other checks**
- `check_landing.py --message` on the filled message: exit 0. It printed the basis, opening `founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — …`.
- `git interpret-trailers --parse`: exactly three trailers, `Landing-Basis:`, `Claude-Session:` and `Co-Authored-By:`.
- Person-data: banner `[]`, entry `[]`, each README `[]`.
- Wrap hazards: none. 59 lines, longest 78, no line opening with a number, list marker, heading or quote, under both the stand-in fills and the conventional round-7 paths.

## 6. SUMS (`land/SUMS-ac10.txt`, rewritten)

- **The 19 branch-side files at `436acf0de`:** unchanged from round 7's SUMS (e.g. 0130 `35f62af027ed6fb3…`, register `f82b1073f54881f3…`, `test_migrations.py` `29932b26e402c53a…`).
- **The four fixed records:**
  - `DOOR-AC10-a-r6-5074.md` `e03722c6b1e70824863352ec742ee5cc5fea1ace7677ce4122a9cfbd822f12b2`
  - `DOOR-AC10-b-r6-5075.md` `efd9a258b901d0980812a858d3c5ee4ddc958228ba5621dc35bb5391252f05c7`
  - `M-AC10-5021-round6-report.md` `d20dec9e05588f010fd3f31340b862c5fdafcb343bca1e9243d27a8f670d3101`
  - `M-AC10-5021-round7-report.md` `a59862d2b5842e07df392bc78f334b554d31339947129ef402cae8bdcef93a05`
- **The package:**
  - `land-msg-ac10.txt` `17e7061525e56958965b72c42d1c50007a26a5b99fce02d770e7d82ad9eed6ae`
  - `banner-ac10.txt` `48a4941b69cbbd35c098e67d2774ad5fcbced84396099edda1a009d14f1e76d0`
  - `log-entry-landing-ac10.txt` `4ecdf2f715f5d49d02279fe4e37ed257a0a1141b692b1ae5bcbd7463c64c4462`
  - `README-doors-ac10.md` `1854b10703c1d3a6f579b167cdf219adb743c161cf6929b8a316867e1f42dbf9`
  - `README-makers-ac10.md` `06956a4844da1db65b5d6ba55d2894c2c4924779c3f0155b4cd4961aa050f8d5`
  - `free-tree-window-ac10.sh` `969672a681c1bf820e4ffd1187ed15b964e46163cf5e0e77828ee0b1816213af`
  - `r6/resolve_5021.py` `c724820323e21b4fbd0402a377111f13ae09b96a43e3375411d498e37f326ae1` (unchanged)

The round-7 texts are kept in `land/round7/` for comparison. I deleted the stale round-7 `merge-output.txt`; the window now writes `merge-output-ac10.txt`. `edit_msg_r8.py` and `wrapcheck_5021.py` are scratch helpers.

## What remains for round 9
- Once door 5074's and door 5075's round-7 reports exist and end SAFE, the hand passes `DOOR_R7_A` and `DOOR_R7_B` (paths in H). It fills the message's `__DOOR_R7_A__` and `__DOOR_R7_B__` with `evidence/doors/ac10-2026-10-13/<basename>`.
- Once this report is saved, at `exchange/session-2026-10-11-claude/floors/M-AC10-5021-round8-report.md` presumably, the hand passes it as `MAKER_R8` and fills the message's `__MAKER_R8__` with its basename.
- The hand also fills `__BASE_SHA__` with the landing base and passes `BANNER_DOOR` once the banner door has signed. The banner door and records door then read the filled texts.
- Your call on anchoring the origin regex (section 4).
- Whether the three branch sentences that cite `FLOOR-ENUMERATIONS.md` (section 2) need anything before landing.

**Doors owed:** the banner door, before the window, on the filled texts; then the records door at the pull request.

436acf0de088b2cdb89fe19282585a3f3b969813
