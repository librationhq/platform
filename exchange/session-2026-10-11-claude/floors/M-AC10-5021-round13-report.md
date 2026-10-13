*Saved verbatim by the orchestrating hand from maker 5021's round-13 SubagentHandback message (AC-10's package, the seventh cut: the order fact — AC-10 after RULINGS-1 and before MB-1; R-1 held for the founder's word, item 13 — in the four texts and the window's header; the four pins moved, window 8793310f…; the dry run on a clone of the hand's landing clone at 89416c7b7 with the real gh; four controls incl. a base before RULINGS-1 refused by the rule-36 pin; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 04:37 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions on its 'Not done': no guard against a base that already carries R-1 — the hand's EXPECT_BASE binds and the records door reads the order; the entry's scope phrase beside door 5074's name is replaced by its heading in a round 13b under the hand's rule of 04:13; the doors README's cure-and-sign sentence stays (verified by door 5120 r2).*

MAKER 5021 — AC-10 round 13: the order sentence now says AC-10 lands after RULINGS-1 and that R-1 is held for the founder's word

The four texts and the window header carry the new order fact. The four pins and SUMS are updated. The dry run on 89416c7b7 exits 0 with the real `gh`, so no stand-in was needed. All four controls refuse. Nothing was pushed or fetched, there were no `gh` writes, nothing was written in H, and the branch is unchanged. I made no module runs and spawned no agents.

Clock: opened 04:24:59 IST and closed after 04:34:17 IST, 2026-10-14, by `date` on this machine.
Abbreviations: `<S>` is the session scratchpad, `<L>` = `<S>/5021/land`, `<H>` is the hand's worktree (read only), `<W>` = `/Users/deepankerseth/Work/.libration-platform-worktrees/ac10-crash-5021`.

## Tip and state
- **The branch.** `<W>` HEAD is `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, with `status --porcelain --ignored` at 0 and `refs/remotes/origin/claude/ac10-crash-5021` at the same sha. There was no branch commit this round and none was expected.
- **The hand's landing clone `<L>/clone`.** It was read only, with `--no-optional-locks` on every status read. HEAD is `89416c7b7`, on `main`, origin is `https://github.com/librationhq/platform.git`, and `cat-file -t dd03c699c` is `commit`. Porcelain is 0 before and after (`--ignored` 0 after).
- **Door 5120 round 2** (`<H>/exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md`) is 160 lines and its last line is `SAFE`.

## The fact, checked against the bytes before I wrote it
- **`<H>/exchange/session-2026-10-11-claude/STATE-2026-10-11.md`** has 1834 lines.
  - `:1826` is the 04:01 entry: "Added to his next batch — item 13, R-1's third refusal by the fresh door…".
  - `:1830` is the 04:13 amendment, which carries the hand's rule and the hold.
- **Main's copy predates both.** `git show 89416c7b7:exchange/session-2026-10-11-claude/STATE-2026-10-11.md | wc -l` gives `427`.
- **R-1's eleven files.** In R-1's staged clone (`<S>/r1-5/clone6`, HEAD `89416c7b7`), `git --no-optional-locks diff --cached --name-status` lists 11 paths, all `A`.
  - 0 paths fall outside `exchange/`.
  - 0 match a code, register, map, contract, ledger, `fix_plan`, `HANDOFF_LOG` or `evidence/` pattern.
  - 10 sit directly under `exchange/` and 1 under `exchange/session-2026-10-11-claude/`.
  - 6 are `exchange/CODEX-*`, and `exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md` is among them (count 1).
- **The base guards hold on `89416c7b7`.** I read them at that sha in `<L>/clone`:
  - the last migration is `0129`;
  - `^## 33[ (]` occurs 0 times and `^## 32a` 0 times;
  - the newest register heading is `727:## 32 (provisional) · 2026-10-12 — …`;
  - `evidence/doors/mb-1-2026-10-12` has 0 entries, and the ED and EM directories have 0;
  - `RULINGS_2026-10-13.md` hashes to `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`, which is `PIN_RULINGS13`;
  - R-1's closeout file has 0 entries on the base;
  - the log line is `89416c7b land: the rulings of 2026-10-13 join main — RULINGS-1 (rule 36; ruling 13) (#329)`.
- **"After RULINGS-1" is already enforced; I changed no guard.** The rule-36 pin refuses any base without RULINGS-1's rulings file (control 4 below), and `EXPECT_BASE=89416c7b7` names the exact base.

## The sixth cut kept
- `<L>/round12/` holds the banner, message, entry, both READMEs, the window, SUMS and `filled/`.
- `<L>/*.r12.*` holds `banner-ac10.r12.txt`, `land-msg-ac10.r12.txt`, `log-entry-landing-ac10.r12.txt`, `README-doors-ac10.r12.md`, `free-tree-window-ac10.r12.sh` and `SUMS-ac10.r12.txt`.

## Each change, before → after
The edit is `<L>/edit_r13.py`, 37 lines, sha16 `d7e9c1a51388c662`. Each replacement is asserted to occur exactly once. The fact's words are the brief's, with paths in backticks in the three Markdown texts and plain in the message. No door, refusal or heading is named in the new sentence.

1. **Message `land-msg-ac10.txt`, line 5.**
   - Before: "This landing's base is main at __BASE_SHA__. AC-10 lands after R-1 and before MB-1: R-1 stages only records under exchange/, and the window refuses a base that carries MB-1's register entries or its evidence directory."
   - After: "This landing's base is main at __BASE_SHA__. AC-10 lands after RULINGS-1 and before MB-1; R-1, a records landing of eleven files under exchange/ and no code, register, map, contract or ledger path, is held for the founder's word (the hand's batch item 13, exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826, a line main's copy of that file predates) and lands when he gives it. The window refuses a base that carries MB-1's register entries or its evidence directory."
2. **Banner `banner-ac10.txt`.**
   - Before: "A MERGED STATE. AC-10 lands after R-1 and before MB-1, and this landing is main at its base merged with `claude/ac10-crash-5021` at `dd03c699c`: …"
   - After: "A MERGED STATE. AC-10 lands after RULINGS-1 and before MB-1; R-1, a records landing of eleven files under `exchange/` and no code, register, map, contract or ledger path, is held for the founder's word (the hand's batch item 13, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826`, a line main's copy of that file predates) and lands when he gives it. This landing is main at its base merged with `claude/ac10-crash-5021` at `dd03c699c`: …"
3. **Entry `log-entry-landing-ac10.txt`, line 4.**
   - Before: "AC-10 lands after R-1 and before MB-1, as a merged state: main at this landing's base merged with …"
   - After: "AC-10 lands after RULINGS-1 and before MB-1; R-1, a records landing of eleven files under `exchange/` and no code, register, map, contract or ledger path, is held for the founder's word (the hand's batch item 13, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826`, a line main's copy of that file predates) and lands when he gives it. AC-10 lands as a merged state: main at this landing's base merged with …"
4. **Doors README `README-doors-ac10.md`, line 48.**
   - Before: "… Round 6 judged that resolution on the probe. AC-10 lands after R-1 and before MB-1, and the window refuses a base that carries MB-1."
   - After: "… Round 6 judged that resolution on the probe. AC-10 lands after RULINGS-1 and before MB-1; R-1, a records landing of eleven files under `exchange/` and no code, register, map, contract or ledger path, is held for the founder's word (the hand's batch item 13, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826`, a line main's copy of that file predates) and lands when he gives it. The window refuses a base that carries MB-1."
5. **Makers README.** It has no order sentence and is unchanged at `8f8c9af25afe2d91`.

## The window diff, whole (round12 → round13; the file goes from 303 to 306 lines)
```
@@ -4,9 +4,12 @@
 # resolve_5021.py), the map regenerated, every other branch-side file at the tip's blob — plus the records the landing
 # rests on, carried byte for byte under rule 38 (every door report of rounds 1 to 8 and the maker's reports of rounds
 # 3 to 9, each directory with its README) — then the banner directly under the Now anchor and the entry at the log's end.
-# AC-10 lands after R-1 and BEFORE MB-1 (the hand's order, round 12, on banner door 5120's B1): the window refuses a base
-# that carries MB-1's register entries (a `## 32a` heading) or its evidence directory.
-# Made by maker 5021 (rounds 7 to 12) from RULINGS-1's window (its refusals, its placeholder fill, its SUMS pattern),
+# AC-10 lands after RULINGS-1 and BEFORE MB-1 (the hand's order, round 12, on banner door 5120's B1; round 13: R-1, a
+# records landing of eleven files under exchange/ and no code, register, map, contract or ledger path, is held for the
+# founder's word, the hand's batch item 13, exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826, a line main's
+# copy of that file predates, and lands when he gives it): the window refuses a base that carries MB-1's register entries
+# (a `## 32a` heading) or its evidence directory.
+# Made by maker 5021 (rounds 7 to 13) from RULINGS-1's window (its refusals, its placeholder fill, its SUMS pattern),
 # R-1's fifth cut (EXPECT_BASE, a message with __BASE_SHA__ filled by the hand) and HARDENER-1's records (#327).
@@ -30,10 +33,10 @@
-PIN_BANNER=e4d2bf9a18709323a9a9868107dcd28dff8b6c4d68165cfc9b9809e879ab18c7
-PIN_LOGENTRY=a6539d479b3e8154e90daa388cceef2d77c58f878582c2be030498add48eccaa
-PIN_MSG=32d66b276d81938887f6329883a430dfb3a0dc0c9ed958b9ca806f672889c006   # the message with __BASE_SHA__ unfilled
-PIN_README_DOORS=8a6ffb2f934ec5c3fd93d28c25fb3ce3ef5cad280ac7ccf966d94db5cad5381b
+PIN_BANNER=5558913b7429dbfaff0f45419eda6f37eb1ffc94e76bcaa84168a900d964467e
+PIN_LOGENTRY=5da97a11c229591978fe751a7da39ca1edf2e1f1034f41f0b837e07ac7886a63
+PIN_MSG=20d835c94bdc8aec469afdc283666edfc186e33f7d3542ed494c14db82b6d0a2   # the message with __BASE_SHA__ unfilled
+PIN_README_DOORS=acc4270b0f0ce77cbd810fff101474f2c145ea5afbe696c947a9f6ce72d60a77
```
- **No guard and no refusal message changed.** `grep -n 'R-1'` on the window now gives only `:7` (the order comment) and `:13` ("R-1's fifth cut…", the window's provenance, unchanged). No refusal message ever said "after R-1".
- **One change beyond the fact:** "rounds 7 to 12" became "rounds 7 to 13" in the maker line, so that comment stays true.
- `bash -n <L>/free-tree-window-ac10.sh` gives exit 0.
- The full diffs of all six files are in `<L>/dryrun13/*.r12-to-r13.diff`. The makers README's diff is empty (exit 0).

## Files changed (in `<L>`): line count, bytes and sha256
| file | lines | bytes | sha256 | sixth cut |
|---|---|---|---|---|
| `land-msg-ac10.txt` = `filled/land-msg-ac10.filled.txt` | 73 | 15119 | `20d835c94bdc8aec469afdc283666edfc186e33f7d3542ed494c14db82b6d0a2` | `32d66b276d819388` |
| `banner-ac10.txt` = `filled/banner-ac10.filled.txt` | 1 | 4977 | `5558913b7429dbfaff0f45419eda6f37eb1ffc94e76bcaa84168a900d964467e` | `e4d2bf9a18709323` |
| `log-entry-landing-ac10.txt` | 6 | 2989 | `5da97a11c229591978fe751a7da39ca1edf2e1f1034f41f0b837e07ac7886a63` | `a6539d479b3e8154` |
| `README-doors-ac10.md` = `filled/README-doors-ac10.filled.md` | 54 | 7710 | `acc4270b0f0ce77cbd810fff101474f2c145ea5afbe696c947a9f6ce72d60a77` | `8a6ffb2f934ec5c3` |
| `free-tree-window-ac10.sh` | 306 | 28493 | `8793310f36e5d8dab6a75fa0a8b0be116b50b16cf768355b8abb3732c232baaa` | `39f21759ad99debe` |
| `SUMS-ac10.txt` | 54 | 8440 | `1077c927b1574c2e7d15496b98c5235d0d35b13a138cbd93383142a3953da0e6` | (kept as `.r12`) |
| `filled/README-makers-ac10.filled.md` (unchanged) | 37 | 4621 | `8f8c9af25afe2d91…` | same |
| `wrapcheck_5021.py` (my helper: the fence added to its regex) | 9 | 545 | `2a63488113d2a053` | — |
| `dryrun13/land-msg-ac10.filled-89416c7b7.txt` (the message filled for the hand) | 73 | 15116 | `79fff61bf6970718b9e5347fffc7dd2d9e767fd04535fc06f0fbf24c511d4643` | — |

- The resolver is unchanged at `84eeedcfaabfd557`.
- **SUMS regenerated.**
  - The header now reads "seventh cut (maker 5021, round 13, 2026-10-14)".
  - Every row was recomputed: 19 branch rows from `git show dd03c699c:<path>`, 23 carried rows from `<H>`, and 11 package rows. Only 8 package rows moved: the message, banner, entry, doors README, window, and the filled message, banner and doors README. Every branch row and every carried row came out unchanged.
  - The window's own row is `8793310f36e5d8da…`, and `grep -c` of that row gives 1.

## The dry run
- **Setup.** I made a fresh `git clone -q --shared <L>/clone <L>/dry13`: HEAD `89416c7b7`, on `main`, tip `commit`, porcelain 0.
- **Command:** `DRY_RUN=1 EXPECT_BASE=89416c7b7 LANDMSG=<L>/dryrun13/land-msg-ac10.filled-89416c7b7.txt BANNER_DOOR=exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md bash <L>/free-tree-window-ac10.sh <L>/dry13`. It gives `window exit 0` and 151 lines (`<L>/dryrun13/dry-run-89416c7b7.txt`).
- **The open-PR read used the real `gh`.** The window's `:169` `gh pr list --repo librationhq/platform --state open --json number -q length` passed silently, which means 0 open PRs. The stand-in was not used.
- **The output** is verbatim except the scratchpad prefix, shown as `<S>`. The 70 inserted banner lines are not repeated here; the new sentence's wrapped lines are shown in the next section.
```
  origin: <S>/5021/land/clone — a real run would REFUSE it (anchored: ^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$); a dry run goes on
  push: <S>/5021/land/clone — a real run would REFUSE them; a dry run goes on
  rule 36: 17 cited lines open as cited, on main at this base
exchange/CHECKER_CHANGES.md hunk 1: ours 34 lines, theirs 245 lines -> 280 lines
  map Total: main's | **Total** | **65** | **92** | **233** | **64** | **52** | | unit's kept: | **Total** | **65** | **95** | **234** | **64** | **52** |
ARCHITECTURE_MAP.md hunk 1: ours 2 lines, theirs 2 lines -> 3 lines
packages/spine/tests/test_migrations.py hunk 1: ours 18 lines, theirs 79 lines -> 97 lines
packages/spine/tests/test_migrations.py hunk 2: ours 4 lines, theirs 12 lines -> 16 lines
packages/spine/tests/test_migrations.py hunk 3: ours 6 lines, theirs 22 lines -> 29 lines
  anchor: main's assertion dropped:                 for s in stripped), 107,
packages/spine/tests/test_migrations.py hunk 4: ours 5 lines, theirs 12 lines -> 14 lines
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  = tip's blob: (16 lines: db/apply_harness.py, the 0130 migration, design/console/DESIGN.md, exchange/PROVISIONAL_SETTINGS.md, restore_reach.py, send.py, delivery_receipt_model.py, test_ac10_crash_replay.py, test_delivery_receipt_matrix.py, test_journey_3_recipient_guided.py, test_journey_4_maintainer_recovers.py, test_send_worker.py, test_workorder.py, worker.py, tools/stranger_sources.json, web/src/console/lexicon.ts)
  register: HEAD's 196398 bytes are a byte-prefix; the tail is the branch's entry byte for byte (246 lines, 58751 bytes)
  test_migrations.py: one ALWAYS assertion, stripped), 110, — the measured count over 130 migrations (0001–0130) is 110
  ALLOWED_WEAKENINGS: 65 keys, no duplicate, 0129 and 0130 each once
  carried: (16 door reports, sha16 and ends as round 12's: 5074 r1 d9b0f5e3c04e8cdd REFUSED … 5075 r8b 4f113008e4b714b3 SAFE; 5075 r7 pii ['email'] (the trailer address only), the rest pii [])
  carried: evidence/doors/ac10-2026-10-13/README.md  acc4270b0f0ce77c  pii []
  carried: (7 maker reports, rounds 3 to 9, as round 12's; round 7 pii ['email'] (the trailer address only), the rest pii [])
  carried: evidence/makers/ac10-2026-10-13/README.md  8f8c9af25afe2d91  pii []
  staged: 44 paths = 19 branch-side + 25 carried records; the working tree equals the index
banner inserted directly under the Now anchor at fix_plan.md line 19 (70 lines + 1 blank, longest 78; no line opens with a number, a list marker, a heading or a quote; person-data [] for the banner and the entry), above: > **⟢ 2026-10-13 · THE RULINGS OF 2026-10-13 JOIN MAIN (RULI
the entry appended to session/HANDOFF_LOG.md after its line 1627: ## 2026-10-13 — product landing: an ambiguous send reconciles or resends once, and a kille
=== read-back (DRY RUN: in the temporary clone) ===
  fix_plan: +71 -0   log: +6 -0   (removed must be 0)
  residue: 46 lines (the staged branch-side files and carried records + fix_plan + log), as expected
  inserted bytes: fix_plan.md block sha256 419344654a680f70, log entry sha256 8eea741d03dceefa
[the -U0 diff: the 70 banner lines + blank under fix_plan.md @@ -18,0 +19,71 @@, and the six entry lines under HANDOFF_LOG.md @@ -1627,0 +1628,6 @@]
DRY RUN — every refusal passed (the origin as printed above); the merge, the carry, the banner and the entry were made and read back in a temporary clone (deleted); <clone> was not written
```
- Three lines above are condensed in parentheses: the 16 "= tip's blob" lines and the 23 per-record "carried:" lines. Every one of them is in the saved file.
- **After the run:** `dry13` has HEAD `89416c7b7` and porcelain 0, no `dry.*` temporary directory is left, and the hand's clone has porcelain 0.

**The new sentence, as the window wraps it** (r2 fill):
```
> a file not on main. A MERGED STATE. AC-10 lands after RULINGS-1 and before
> MB-1; R-1, a records landing of eleven files under `exchange/` and no code,
> register, map, contract or ledger path, is held for the founder's word (the
> hand's batch item 13,
> `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826`, a line main's
> copy of that file predates) and lands when he gives it. This landing is main
> at its base merged with `claude/ac10-crash-5021` at `dd03c699c`: the
```
- The wrapped banner with the r2 fill and its blank line is 5172 bytes, 70 lines, sha256 `20e378208f64ca33f4b42ff729a6563a7d13cbbedd1587cb0b57656cc2de9e68`.

## Controls (`<L>/dryrun13/`)
1. **Pin-off: the sixth cut's window, with its old pins, against the new texts.** `DRY_RUN=1 EXPECT_BASE=89416c7b7 … bash <L>/round12/free-tree-window-ac10.sh <L>/dry13` gives exit 1 and `REFUSE: the banner is not the pinned bytes`.
2. **The message with the old order words** ("after RULINGS-1" put back to "after R-1" in a filled copy) gives exit 1 and `REFUSE: the message differs from the pinned bytes beyond its base sha`.
3. **A base carrying `## 32a`.**
   - Setup: a `--shared` clone of `<L>/clone` got one commit appending `## 32a (provisional, MB-1 (i)) · control heading for the order guard` to the register, under a fictional identity (`control@example.edu`), giving `b5176cf51`. A `--shared` clone of that clone was the run.
   - Result: exit 1. It prints the origin and push lines, then `REFUSE: main already holds MB-1's register entries (## 32a): AC-10 lands before MB-1`.
4. **A base before RULINGS-1.**
   - Setup: a `--shared` clone of the round-8 stand-in origin `<L>/stand-a/github.com/librationhq/platform.git`, main `659efeedd`, which holds the tip.
   - Result: exit 1. It prints the origin and push lines, then `REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)`. This is the binding for "after RULINGS-1".
- **Cleanup.** All four throwaways (`dry13`, `control-32a`, `control-32a-run`, `control-pre329`) were deleted with `rm -rf`, exit 0, after each showed porcelain 0. The hand's clone is still HEAD `89416c7b7`, porcelain 0, with 270 refs.

## Checks
- **`check_landing.py`.** `PYTHONDONTWRITEBYTECODE=1 python3 -P <dry13>/evals/check_landing.py --message <filled 89416c7b7>` uses main's own checker bytes. It gives exit 0 and prints "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — the sixteen floors' lists stand as ratified; AC-10 is the tenth, exchange/MERGED_FLOORS_PRO…".
- **`git interpret-trailers --parse`**, run unpiped into `dryrun13/trailers.txt`, gives exit 0 and three keys: `Landing-Basis`, `Claude-Session` and `Co-Authored-By`. The message is 73 lines and its last blank line is 70.
- **The person-data guard** (main's `packages/spine/pii.py`):
  - filled message: `['email']` (one "@", the trailer's), and `[]` with that address set aside;
  - banner (wrapped with the fill): `[]`, 0 "@";
  - entry: `[]`, 0 "@";
  - doors README: `[]` (its one "@" is in the escaped origin regex);
  - makers README: `[]`.
- **Wrap at 78.** `wrapcheck_5021.py` now also refuses a line opening with a fence, alongside a digit, a list marker, a heading or a quote. Four fills (`floors/…-r2-5120.md`, `floors/…-r3-5120.md`, `floors/…-r3b-5120.md`, `…/DOOR-AC10-banner-r3-5120.md`) each give "70 lines, longest 78, bad 0".
- **Quoted spans.** The double-quoted spans are identical to the sixth cut's: message 24, banner 3, entry 0, doors README 8, makers README 0. The texts contain 0 curly quotation marks, so there is no curly span to check. The new sentences quote nothing.
- **Phrase counts.**
  - "after R-1" occurs 0 times in all six files.
  - "after RULINGS-1" occurs once in each of the four texts and once in the window.
  - "before MB-1" occurs once in each text; in the window it occurs 3 times, as "lands before MB-1", in the round-12 guard comment at `:131` and the two refusals.
  - Each of the fact's six pieces occurs exactly once in each text.

## Not done, and why
- **No guard against a base that already carries R-1.**
  - If R-1 landed first and the hand passed that base's sha as `EXPECT_BASE`, every refusal would pass and "is held … and lands when he gives it" would land false.
  - What binds it today is the hand's `EXPECT_BASE=89416c7b7`, which the window holds exactly (`:101`).
  - A one-line refusal would bind it: refuse when `exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md`, one of R-1's eleven paths, is in `git ls-tree HEAD`. I did not add it because the brief says no guard changes.
- **No change to an existing scope phrase that the 04:13 rule may cover.**
  - The entry's Basis paragraph (line 6, unchanged since the sixth cut, which door 5120 signed) reads "door 5074 refused round 7 on the landing window's origin check". That is a scope phrase beside a door's name.
  - The hand's rule at `STATE-2026-10-11.md:1830` ("for every landing text … no count, scope or summary") may reach it. The doors README's "Each refusal was cured in the next round, and the same door signed the cure" is a nearby case.
  - I left both, per "add nothing else". This is the hand's reading to make.
- **The dates.** The banner head and the entry heading still say 2026-10-13. That is door 5120's A3, which the hand left.
- **Not run:** the real window, the gate, the full oracle and any module test. They are out of my lane.

## Slips (disclosed)
- My first re-pin script asserted on `PIN_MSG`, because that line carries a trailing comment. It stopped before writing anything; I re-ran it anchored on the line start.
- `echo ====` failed in zsh (a printing slip only).
- My first `interpret-trailers` run was piped through `cut`, which hid its exit status. I re-ran it unpiped: exit 0.
- There was no `cd` in any chain, no shell variable named `path`, no fetch and no `gh` write. The only `gh` call was the window's own read.

## Revert
- Restore the sixth cut: `cp -p <L>/round12/{banner-ac10.txt,land-msg-ac10.txt,log-entry-landing-ac10.txt,README-doors-ac10.md,README-makers-ac10.md,free-tree-window-ac10.sh,SUMS-ac10.txt} <L>/` and `cp -p <L>/round12/filled/* <L>/filled/`.
- The branch has nothing to revert: no commit this round.

## Branch sha pushed
Unchanged and not pushed this round: `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, equal to origin's ref.

dd03c699c6cd655817424d6db86c9a7ef0fd74cb
