*Saved verbatim by the orchestrating hand from maker 5117's SubagentHandback message (M-EM1-LAND: EM-1's landing package texts and a staged clone, ahead of its turn; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:36 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5117: EM-1's landing package (texts and a staged clone), report

I am worker 5117, running on Claude Opus 5.5 (`claude-opus-5-5`). I made no commit in the package clone, pushed nothing, ran no gate and made no `gh` write. The only `gh` calls were the `gh pr list` reads inside the window's dry runs. I wrote nothing in H and spawned no agents. Everything I wrote is under `<S>/em1-land/` (one slip, below). Clock (`date`, IST): started Tue Oct 13 18:04:16, closed 18:34:26.

**Built on:** `claude/em1-recut-5072` at tip `a947eb41512b0e1892e9c627da6f20132fcda539` (equal to `origin/claude/em1-recut-5072` in the clone), staged onto main at `659efeedd75dd62cc3b7788e26a494ca2550ed14`. **Branch pushed: none.**

## What needs your decision before anything else

1. **I added 11 files to the 27 the brief named, so the package stages 38 paths.** The 11 are the nine reports the landing rests on, copied byte for byte (`cmp` 0 against H's copies): doors 5079, 5077 and 5078, rounds 1 and 2; maker 5072's two reports; investigator 5067's report. They go under `evidence/doors/em-1-2026-10-12/` and `evidence/makers/em-1-2026-10-12/`, with one README of mine in each.
   - **Why:** rule 38 (`exchange/STANDING_AUTHORITY.md:158`) says a landing "may not rest on a report that is not retrievable at that commit". The brief's own basis text says the two signing doors are "carried under evidence/doors/…". But the branch only carries doors 4741, 4801 and 4802. In H, the r1/r2 reports exist only in local commit `35ffbfaad`, which no remote-tracking ref contains. HARDENER-1 (on main) and MB-1 carried their doors the same way.
   - **To drop them:** `git -C <S>/em1-land/clone rm -r --cached evidence/doors/em-1-2026-10-12 evidence/makers/em-1-2026-10-12`. The texts, EXPECT and SUMS would then have to be re-made.
2. **Ruling 267 may collide with landing the DRAFT marks.** Ruling 267 (H's `exchange/RULINGS_2026-10-13.md:27`) locks W-1 to W-8. As recorded, its selected option text ties taking the mark off to the sentences' landings. The bytes at `a947eb415` still show "DRAFT, not locked" once (`Holds.tsx:435`) and carry "DRAFT — not seated" in three comments (`:390`, `:442`, `:458`).
   - Your state note of 18:04 reads the unmark round as "not a precondition of its landing". The texts take neither side: they name the marks under ruling 147, cite 267 by reference, and say only "this landing does not take their marks off".
   - If 267's words are read as binding at this landing, this is a fork for him, not something I can fix.
3. **The rulings file moved under me, so the brief's byte pin was stale.** H's `exchange/RULINGS_2026-10-13.md` was `b3483eb5…` (59 lines) at 18:05. At 18:27 it was `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b` (61 lines), committed at `eb596eb42` (18:11:23, "door 5115 refuses RULINGS-1…").
   - A guard pinned to `b3483eb5` would refuse forever, so the window drops that pin. It keeps R-1's structure: the file is added at `RULINGS_SHA` (absent at its parent) and unchanged from there to HEAD. It then checks each cited line's opening, at the line the texts cite: 265 at `:21`, 267 at `:27`, 276 at `:51`.
   - The window carries a `ponytail:` comment naming this ceiling (it checks a line's opening, not its words) and the upgrade (pin the landed bytes at the re-make).

## The 27 paths

Branch facts: `git diff --shortstat a2eed0dfb a947eb415` gives `27 files changed, 4243 insertions(+), 39 deletions(-)`; `rev-list --count` gives 19 commits.

On main, `git diff --stat a2eed0dfb 659efeedd -- <27>` gives only `ARCHITECTURE_MAP.md | 6 ++++--` and `exchange/CHECKER_CHANGES.md | 35 +++`. Journey 1 and `tools/stranger_sources.json` did not move on main. 25 paths are staged with the tip's git blob id (`rev-parse` equal).

| A/M | numstat | sha256/16 at tip | as staged | on main | path |
|---|---|---|---|---|---|
| M | +6 −2 | 0024ebdafece98c8 | **55e494cd94eb2dff** | 1918f4060a20e41e | ARCHITECTURE_MAP.md |
| M | +138 −0 | a2b9be5d125ad2ab | **0199189ae1cf397f** | 28d5bdc4e940cc83 | exchange/CHECKER_CHANGES.md |
| M | +96 −10 | eb3724346062f0d1 | same | d0831a09e0beb214 | packages/spine/api/console_api.py |
| M | +12 −1 | 73f1e8d11161e44f | same | db0571f46fd9b59c | packages/spine/console/holds.py |
| M | +23 −0 | d6e0b2a906d52bcc | same | 0635ebc5e4d29334 | packages/spine/store/fold.py |
| M | +24 −1 | 93683e992cbb7083 | same | 01bb3c03546cd665 | packages/spine/tests/test_human_act_actor.py |
| M | +21 −10 | c3284e34e4405d06 | same | 65c7ab56d8c6ad36 | packages/spine/tests/test_journey_1_member_reports.py |
| M | +569 −8 | e468dcd4ec84de10 | same | 11ee9d7ab9b76e98 | packages/spine/tests/test_overlay_release.py |
| M | +20 −0 | f5805c52eb81947b | same | 892399c1790a16d1 | packages/spine/triage/handoff.py |
| M | +106 −4 | 5f1341e2fb212703 | same | 56bc74e3fd2b54e7 | packages/spine/triage/release.py |
| M | +1 −1 | 49524e014ffa59ba | same | 5ad0f49208a54015 | tools/stranger_sources.json |
| M | +7 −0 | c0c381eb42d66f49 | same | c8affda1884036b8 | verifier/EXPORT_FORMAT.md |
| M | +75 −0 | ac9f75e60420c223 | same | d3bb313c259a314e | web/src/console/Holds.test.tsx |
| M | +78 −2 | 33ee7dba9cbe3a80 | same | 1c45f2b2aef2801f | web/src/console/Holds.tsx |
| A | +199 | 15bb3d01c5f81a34 | same | absent | evidence/doors/em1-texted-end-2026-10-01/BYPASS-4802.md |
| A | +332 | c7bfa0465486c4fa | same | absent | …/DOOR-4801.md |
| A | +89 | e1144fc866e50753 | same | absent | …/PLAN-DOOR-4741-errata-1-recheck.md |
| A | +137 | d88800f347c13738 | same | absent | …/PLAN-DOOR-4741-v2-recheck.md |
| A | +220 | 6084beb43449d2e4 | same | absent | …/PLAN-DOOR-4741.md |
| A | +23 | 7a92dd948d5e70a3 | same | absent | …/README.md |
| A | +61 | 968523f761797783 | same | absent | evidence/makers/em1-texted-end-2026-10-01/MAKER-4765-commit-B.md |
| A | +217 | a7bd464a88b04086 | same | absent | …/MAKER-4765.md |
| A | +286 | dbe4bb6abb859e5a | same | absent | …/MAKER-4788.md |
| A | +198 | 14854011f5858d83 | same | absent | …/PLAN-INV-4728-v2-errata-1.md |
| A | +538 | a260d3c7ab39fc94 | same | absent | …/PLAN-INV-4728-v2.md |
| A | +746 | a6a2ae8a9752940c | same | absent | …/PLAN-INV-4728.md |
| A | +21 | 4c6dc8bb5a4d712f | same | absent | …/README.md |

**The two paths re-made on main (both disclosed in the message with their tip, main and staged digests):**
- **`ARCHITECTURE_MAP.md`:** regenerated with `PYTHONDONTWRITEBYTECODE=1 python3 -P clone/tools/archmap.py > …` (`archmap exit=0`). Its `^[<>]` diff lines against main `cmp` equal to the branch's against `a2eed0dfb` (`map-change-lines-equal=0`).
- **`exchange/CHECKER_CHANGES.md`:** main's 760 lines, then the tip's lines 726–863, 898 lines in all (`main760=0`, `tip138=0`).

**The 11 added files:**

| path | lines | sha256/16 |
|---|---|---|
| evidence/doors/em-1-2026-10-12/DOOR-EM1-a-5079.md | +224 | 2f05e6dc8b0760eb |
| …/DOOR-EM1-a-r2-5079.md | +151 | a81f5811f9e5d28b |
| …/DOOR-EM1-b-5077.md | +189 | bda666d97f1e2b26 |
| …/DOOR-EM1-b-r2-5077.md | +154 | a249dff3e6254533 |
| …/DOOR-EM1-design-5078.md | +194 | e8095e7912d900d9 |
| …/DOOR-EM1-design-r2-5078.md | +168 | c9f4e24fad4abd63 |
| …/README.md (mine) | +31 | 6446a00aa7cb09ed |
| evidence/makers/em-1-2026-10-12/INV-EM1-STATUS-5067.md | +197 | 5e4511063169446c |
| …/M-EM1-RECUT-5072-report.md | +167 | d864577f5bcf6664 |
| …/M-EM1-RECUT-5072-round2-report.md | +91 | 488e656bb3c7fcc0 |
| …/README.md (mine) | +22 | 1318ae7f075319a9 |

**Totals.** Porcelain 38 lines: 24 `A`, 14 `M` (first column of `status --porcelain`). `git diff --cached --shortstat` gives `38 files changed, 5831 insertions(+), 39 deletions(-)`, which splits into:
- the 14 modified paths: +1176 −39;
- the branch's 13 records: +3067;
- my 11 files: +1588.

Other checks on the staging:
- Sealed paths: `SEALED` (12) ∩ staged = `[]`. `NEVER_OPEN` and `NEVER_OPEN_SUBSTR` hits: `[]`.
- Founder marks: no `-` line carries ⌁ or ⚑ (`minus-marks 0`). 23 `+` lines carry one, all inside the branch's doored evidence.

## The texts, all in `<S>/em1-land/`

| file | lines | bytes | sha256 |
|---|---|---|---|
| `banner-em1.txt` (one line; `__BANNER_DOOR__` once) | 1 | 5025 | `c47a9cbc6d1e1abecb2308258c936149d95fbaef274513cf0e187e8249bd69f9` |
| `land-msg-em1.txt` (`__BASE_SHA__` once in the body; `__RULINGS_SHA__` once in the trailer) | 31 | 11516 | `1cf54617a4771cf52057861369364b6ef2aee2bf0abf703548dae8fcfccf56ef` |
| `log-entry-landing-em1.txt` (6 newlines; no placeholder) | 6 | 1793 | `9b1ae48e573e64d33bb4df2627d7c360642dd0b2e2537ed6d1bcf0376796ac0f` |
| `free-tree-window-em1.sh` | 191 | 15998 | **`d2d88c0a2345478006ad6a36a9e7272a63661da1b41072bc1414ee5e249957b9`** |
| `SENTENCE-RECORD-TABLE-em1.tsv` (74 rows: banner B1–B28, message M1–M38, log L1–L8; each with its source path:line or command) | 76 | 27823 | `fc6fb3178122d614c303217930d86a807d1a9b62cd53670af70d0b02cdf9ec41` |

**Banner.** Sections in the brief's order: heading, WHAT IT DOES, WHAT CHANGED, WHAT DOES NOT CHANGE, THE DOORS.
- It quotes the route's and act's docstrings and `EXPORT_FORMAT.md`.
- Every count carries its definition in the table.
- It names the DRAFT marks under ruling 147, says "has since given his weekly lock" for 267, and carries the banner-door placeholder.
- It claims nothing about a gate or landing that has not run.

**Title:** `land: a texted emergency ends by a named human's own recorded attempt, then the confirmation — EM-1 (rulings 64 89 123 126 147 235 265; ruling 13)`.

**Basis**, as the window fills it:
`Landing-Basis: founder 2026-09-30 · rulings 126 and 147 (exchange/RULINGS_2026-09-30.md:37 and :174) · landed unattended under his delegation of 2026-10-13 — ruling 265 (exchange/RULINGS_2026-10-13.md:21, on main since RULINGS-1 at __RULINGS_SHA__; its reach his ruling 276 at :51) — on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture, two checkers that built none of it signed (doors 5077 and 5079 at a947eb415, carried under evidence/doors/em-1-2026-10-12/), and the basis declared here`

**Every cited line exists and says what the citation needs:**
- On main at 659efeedd: ruling 126 heading at `RULINGS_2026-09-30.md:37`, 147 at `:174`, 123 at `:15`; ruling 13 at `RULINGS_2026-09-12.md:262`; 64 at `RULINGS_2026-09-24.md:78`, 89 at `:989`; 235 at `RULINGS_2026-10-11.md:5`; rule 36 at `STANDING_AUTHORITY.md:143-146`, rule 38 at `:158`.
- In H's rulings file (not yet on main): 265 at `:21`, 267 at `:27`, 276 at `:51`. Ruling 276 selected option (2), a general delegation, which covers landings that widen what a person is shown under a prior ruling.
- None of his words is quoted (ruling 241).

**The message carries everything the register's round-2 note (`REG:893`) leaves to it:**
- door 5077 r1 A1, verbatim;
- 12 of 19 commits have no `Landing-Basis` (measured with `git interpret-trailers --parse`: 1 for the 7 cherry-picks, 0 for the 12 others);
- the partition (EM-1 adds no test module);
- ruling 123's condition 1, now signed by door 5079 r2 at `:103`;
- the numbering: `REG:762` says the hand numbers the entries at landing; main already holds a provisional "32", so the next free number is 33 on this staging, to be fixed at the re-make.

## Checks, verbatim

**Module runs**, one per call, in the clone, through `work/run.py` (it sets the working directory without `cd`; `SPINE_TEST_WORKER=5117`, `PYTHONDONTWRITEBYTECODE=1`, `python3 -P`):
- `test_fictional_register`: `Ran 13 tests in 12.353s` / `OK` / `exit 0 wall 12.5s`
- `test_stranger`: `Ran 34 tests in 4.441s` / `OK` / `exit 0 wall 4.5s`
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` / `exit 0`
- `tools.stranger.check_source()` (module path printed as the clone's): `PASS: 14 files, required_ids 6 reviewed_base ac26388c` / `exit 0`

**Static checks:**
- Person-data rule (`packages.spine.pii.non_fictional_pii`, main's) over every staged added line: `files 38 added lines 5831 line hits 0 [] joined hits []`.
- The same rule over the texts: the banner `[]`; the log `[]`; the message `['email']` on line 31 only, the attribution address.
- `check_landing.py --message` on a copy filled with `659efeedd` and stand-in `0123456ab`: `check_landing exit=0 output-lines=1` (its one line not printed).
- Trailers: `Landing-Basis Claude-Session Co-Authored-By`; `last blank line 28 of 31`.
- Placeholders: banner `[__BANNER_DOOR__ ]`; message `[__BASE_SHA__ __RULINGS_SHA__ ]`; log `[]`.

**Dry runs** (`DRY_RUN=1`; the BANNER_DOOR stand-in is `exchange/session-2026-10-11-claude/DOOR-STAGING1-a-5101.md`, a SAFE report that is not EM-1's):
- Clone, `EXPECT_BASE=659efeedd RULINGS_SHA=659efeedd` (18:33:29): `window exit=1` / `REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 659efeedd, unchanged since at HEAD)`. This is the refusal the brief predicted.
- Clone, `RULINGS_SHA=a947eb415`: `REFUSE: RULINGS_SHA a947eb415 is not an ancestor of HEAD`.
- **The probe** (`<S>/em1-land/probe`):
  - Built as a local clone of the package clone (no remote act), plus one stand-in commit `6768067aa` carrying H's current rulings file, authored `maker5117@example.edu`, never pushed. The same 38 paths were applied with `git apply --index` (`probe-porcelain-equals-expect=0`).
  - `EXPECT_BASE=RULINGS_SHA=6768067aa` (18:33:31): `window exit=0`:
    ```
    DRY RUN — nothing written. Would insert 70 banner lines + 1 blank (+71 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI; longest line 78 chars; the fill exchange/session-2026-10-11-claude/DOOR-STAGING1-a-5101.md
      first: > **⟢ 2026-10-13 · A TEXTED EMERGENCY ENDS BY A NAMED HUMAN'S OWN RECORDED
      last:  > main. A records door reads the landing at its pull request.
    Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-13 — code landing: a texted emergency ends by a named human's own recorded atte
    Would write …/em1-land/land-msg-em1.filled.txt: 31 lines, sha256 e4a99ca98e266b66, base 6768067aa and rulings commit 6768067aa filled
    DRY RUN — every refusal passed; the window was not opened
    ```
- **Three controls on the probe:**
  1. Wrong base: `REFUSE: HEAD 6768067aa != 659efeedd`, exit 1.
  2. A staged README tampered in index and disk: `REFUSE: the staged evidence/makers/em-1-2026-10-12/README.md is not the packaged file (1318ae7f075319a9)`, exit 1. Restored afterwards (`probe-restored=0`).
  3. A banner door report that ends REFUSED: `REFUSE: the banner door's report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-MB1-banner-5113.md`, exit 1.
- **The clone afterwards:** HEAD `659efeedd…`, on `main`; porcelain equal to EXPECT; 0 ignored entries; `fix_plan.md` and the log untouched; no filled message written. Containers named 5117: 0.

## What the window does
- **Inputs:** `EXPECT_BASE`, `RULINGS_SHA` and `BANNER_DOOR`, each format-checked. The banner door report must exist in H and end SAFE.
- **Checks, in order:**
  - HEAD is main at `EXPECT_BASE`;
  - EXPECT: the 38 porcelain lines;
  - SUMS: 38 sha256/16 values, each checked in the index and on disk;
  - the register is additions-only;
  - the rulings guard (above), plus 11 cited-line openings;
  - `gh pr list` returns 0;
  - the three texts match their full sha256 pins;
  - placeholder sets are exact;
  - after the fill, base and `RULINGS_SHA` each appear exactly once.
- **Writes:**
  - the banner, wrapped to 78 columns, directly under the Now anchor, above whatever banner sits there (asserting `> **⟢ ` follows);
  - the 6-line entry, appended to the log;
  - insertion and append only, both asserted;
  - the filled message to `<S>/em1-land/land-msg-em1.filled.txt`;
  - a read-back of 40 lines of residue, then the printed gate command.
- **Departures from R-1's window:**
  - no `git ls-remote` (the brief allowed one remote act, the clone);
  - the window fills the message itself, so the hand passes no `LANDMSG`.

## What waits on the real base
The SUMS refuse on any base but `659efeedd` by design; a ponytail in the window names this. Re-make the package on the real base, then re-pin:
- the map (regenerate) and the register (the join, and the entries' number);
- journey 1 and `tools/stranger_sources.json`: `origin/claude/mb1-recut-5080` and `appeals-recut-4976` both change them (`git diff --name-only` from merge-base `a2eed0dfb`), so ruling 123's conditions are owed again on the resolved bytes;
- other EM-1 paths that queued branches also touch:
  - `console_api.py`, `fold.py`, `handoff.py` and `test_human_act_actor.py`, touched by the appeals branch;
  - `test_human_act_actor.py`, touched by STAGING-1;
  - the map, the register and the contract, touched by AC-10;
- doors on any resolved bytes;
- the texts' figures, the banner date (2026-10-13 today) and the window's pins;
- a byte pin for the rulings file once RULINGS-1 has landed it.

## Not done, and slips
- **Departures from the brief:**
  - The title: I did not use the example's "the texted end of a harm correction". "Harm correction" appears in EM-1's diff only inside door 5078's quote of TERM-1. The title uses the register note's own phrase (`REG:762`).
  - The basis cites rulings 126 **and** 147. Ruling 126 is the unit's own ruling, which every EM-1 commit declares; 147 alone does not authorise the feature.
- **Not run:** `test_tenancy_guard` (EM-1 adds SQL; the maker and door 5079 ran it), and any web, gate or CI run. Every figure is local, from Python 3.14.
- **Slips:**
  1. My clone command was piped to `tail`, which hid its exit status. I verified HEAD separately afterwards.
  2. One grep chain began with `cd /dev/null`, a `cd` in a chain. It failed harmlessly and every path was absolute.
  3. `paths-27.txt` was first written at the scratchpad root, then moved into `em1-land/`.
  4. I typed two invented README digests into a draft of the message. I replaced them with the measured ones before any check ran.
  5. A bash parse error came from an apostrophe inside `${VAR:?…}`. Fixed; `bash -n` exits 0.

## Revert
Nothing to revert in any repository: no commit, no push. `rm -rf <S>/em1-land` removes the package, the clone and the probe (whose stand-in commit is local only).

