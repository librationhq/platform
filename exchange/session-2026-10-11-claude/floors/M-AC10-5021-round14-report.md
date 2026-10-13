*Saved verbatim by the orchestrating hand from maker 5021's round-14 SubagentHandback message (AC-10's eighth cut: door 5120's round-3 B1, B2, A1 and A2 applied; the dry run on a fresh shared clone of the landing clone exit 0 with a stand-in SAFE report as the banner input, five controls refusing; two matters for the hand's word; one finding left unacted under "add nothing else"; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:06 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's word: the finding is taken — round 14b adds the one early refusal the maker drafted (a banner-door input the banner already names refuses before any write) with one control; the doors README keeps no banner-door row, because AC-10's README lists the carried reports and the banner door's report is read as the window's input and named in the banner as a file not on main, the shape door 5120's round 2 signed.*

MAKER 5021 — AC-10 round 14: door 5120 round 3's B1, B2, A1 and A2 applied as the eighth cut

The eighth cut is built and every check you asked for passes. The dry run on a fresh `--shared` clone of `<L>/clone` (`EXPECT_BASE=89416c7b7`, the real `gh`) exits 0 and all five controls refuse.

Two things need your decision before the hand runs the window:
- **The round-2 report can no longer be the dry run's banner input.** The banner now names it, so the window refuses it, but only late: after the merge, the carry and the staging. In a real run those steps write in `<clone>`. The input must be round 4's report or a fresh door's. My dry run used a stand-in SAFE report.
- **The doors README has no banner-door row.** I added none.

Nothing was pushed or fetched, there were no `gh` writes, nothing was written in H, and the branch did not move.

Clock: 04:56 to 05:04:02 IST, 2026-10-14, by `date`.
Abbreviations: `<S>` is the scratchpad, `<L>` = `<S>/5021/land`, `<H>` is the hand's worktree (read only), `<F>` = `<H>/exchange/session-2026-10-11-claude/floors`.

## Tip and state
- **The branch.** `<W>` HEAD is `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, porcelain (`--ignored`) is 0, and the origin ref is the same sha. There was no commit.
- **The hand's clone `<L>/clone`.** It was read only. HEAD is `89416c7b7`, and porcelain (`--ignored`) is 0 before and after.
- **Rounds 13 and 13b are kept** as `<L>/round13b/`: the five texts, the window, SUMS and `filled/`. Round 13 alone is in `<L>/round13/`.
- **Door 5120 round 3** (`<F>/DOOR-AC10-banner-r3-5120.md`, 163 lines, last line `REFUSED`) was read whole.

## The source lines, pasted
- `sed -n '1834p' <H>/exchange/session-2026-10-11-claude/STATE-2026-10-11.md`:
  `- *(04:25 IST) **R-1 IS HELD for the founder — item 13, amended a second time.** Door 5026's round 8 refused cure8 on two stale ordinals …`
  The edit script asserts this opening and asserts that `:1826` carries "item 13". The file is 1840 lines now. Main's copy has 427 lines (measured in round 13), so it predates both lines.
- `grep -n '^\*\*B1\.' <F>/DOOR-AC10-banner-5120.md`:
  `165:**B1. As cut, the package cannot land in the order the brief and the hand's record name, after MB-1. On that base three of its facts are false, and the window refuses there only by accident, after it has merged, resolved, carried and staged in the real landing clone.**`
  Its last line is `REFUSED`.
- `grep -n '^\*\*B[12]\.' <F>/DOOR-AC10-banner-r3-5120.md`:
  `126:**B1. The order sentence asserts a landing that has not happened, and it counts R-1's landing short.**`
  `136:**B2. Makers README line 30 retells door 5074's round-7 refusal in the maker's words beside the heading it copies, against the hand's rule of 04:13 and §4.7(3).**`
- `<F>/DOOR-AC10-banner-r2-5120.md`: `130:## BLOCKING`, `132:**None.**`, last line `SAFE`.
- `<F>/DOOR-AC10-a-r7-5074.md`: `171:**B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.**`
- **R-1's payload, re-measured.** `git --no-optional-locks -C <S>/r1-5/clone6 diff --cached --name-status` (HEAD `89416c7b7`) gives 11 lines, 11 `A`, and 0 outside `exchange/`. In round 13, 0 of them matched a code, register (`CHECKER_CHANGES`), map, contract or ledger pattern.

The edit is `<L>/edit_r14.py` (69 lines, sha16 `dafa145570af88b9`). It reads every heading from its file at runtime (the first bold span of the line) and asserts each replacement occurs exactly once.

## Each change, before → after
**(1) B1: the order sentence, in the door's form.** Present tense, no future clause, the payload counted as records.
- **Message, line 5 (plain paths).**
  - Before: "AC-10 lands after RULINGS-1 and before MB-1; R-1, a records landing of eleven files under exchange/ and no code, register, map, contract or ledger path, is held for the founder's word (the hand's batch item 13, exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826, a line main's copy of that file predates) and lands when he gives it."
  - After: "AC-10 lands after RULINGS-1 and before MB-1; R-1, whose payload is eleven records under exchange/ and no code, register, map or contract path, is held for the founder's word (the hand's batch item 13, exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826, the hold at :1834, lines main's copy of that file predates)."
- **Banner, entry line 4 and doors README line 48.** The same before → after, with `exchange/`, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826` and `:1834` in backticks.
- **The sentences that follow are unchanged:** "The window refuses a base that carries MB-1's register entries or its evidence directory." (message), "This landing is main at its base merged with …" (banner), "AC-10 lands as a merged state: …" (entry), "The window refuses a base that carries MB-1." (doors README).
- **The window's header comment.** See the diff below.
- **Phrase counts** across the five texts and the window:
  - "lands when he gives it", "eleven files", "ledger path", "after R-1" and "records landing of" each occur 0 times.
  - "whose payload is eleven records", "the hold at" and "lines main's copy of that file predates" each occur once in the message, banner, entry, doors README and window.

**(2) B2: makers README line 30, in the bare form.**
- Before: "The round-8 report's account of the origin check is what door 5074's round 7 refused, in its own heading: “B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.” (`DOOR-AC10-a-r7-5074.md:171`)."
- After: "Door 5074's round 7 (`DOOR-AC10-a-r7-5074.md:171`) refused, in its own heading: “B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.”"
- **The re-read found no further clause** in the five texts that states a refusal's object or scope in other words beside a door's name. The rest are the ones door 5120 round 3 judged compliant (its item 2): the counts of refusing reports by name, the doors README's `:14`, `:39` and `:40`, the banner's "The window was cured in this package's third cut", makers README `:12`, and the copied verdict lines.

**(3) A1: one refusal in the window**, directly after the `## 32a` guard. It is not conditional on `DRY_RUN`, and its `[ -z "$(…)" ] || { …; exit 1; }` form is exempt from `set -e`, so it is reached the same way in dry and real runs.
```
# THE HOLD (round 14, banner door 5120's round-3 A1): the texts say R-1 is held, so main holds none of its records
[ -z "$(git ls-tree HEAD -- exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md)" ] || { echo "REFUSE: main already holds R-1's records (exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md): the texts say R-1 is held"; exit 1; }
```
- I checked the `ls-tree HEAD -- <path>` form on `<L>/clone`. For the absent closeout file it prints nothing (exit 0). For `exchange/RULINGS_2026-10-13.md` it prints that file's blob line (`100644 blob 70b0bb6f4a3e660949…`).

**(4) A2: the banner door named**, with headings verbatim and no count or summary beside them. I wrote "in its own headings" without "two", per the rule.
- **Banner**, after "the banner door's report is `__BANNER_DOOR__`, a file not on main." (rounds in words):
  "The banner door, door 5120, refused in its round one (`exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-5120.md`, a file not on main), in its own heading: "B1. As cut, the package cannot land in the order the brief and the hand's record name, after MB-1. On that base three of its facts are false, and the window refuses there only by accident, after it has merged, resolved, carried and staged in the real landing clone." Its round two (`exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md`, a file not on main) was SAFE on the sixth cut. Its round three (`exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r3-5120.md`, a file not on main) refused on the seventh cut, in its own headings: "B1. The order sentence asserts a landing that has not happened, and it counts R-1's landing short." and "B2. Makers README line 30 retells door 5074's round-7 refusal in the maker's words beside the heading it copies, against the hand's rule of 04:13 and §4.7(3)." Of its advisories, round two's A2 is taken by naming that round-one refusal here; round two's A3 and round three's A4, the package's date, are left by precedent; and round three's A3 is left, the copied verdict lines being the doors' own words."
- **Message, line 45**, after "That report and door 5075's original round 8 stay in the hand's records, files not on main.":
  "The banner door, door 5120, refused in its round 1 (exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-5120.md, a file not on main), in its own heading: "B1. As cut, … in the real landing clone." (:165). Its round 2 (exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md, a file not on main) was SAFE on the sixth cut. Its round 3 (exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r3-5120.md, a file not on main) refused on the seventh cut, in its own headings: "B1. The order sentence … short." (:126) and "B2. Makers README line 30 … §4.7(3)." (:136)."
  The headings appear in full in the file; they are shortened here only.
- **Message, advisories list**, as a new bullet before the last:
  "- the banner door's round-2 A2 is taken by naming its round-1 refusal above; its round-2 A3 and round-3 A4 (the package's date) are left by precedent; its round-3 A3 (the copied verdict lines) is left, those lines being the doors' own words;"
  The message goes from 73 to 74 lines.
- **Not done: "the doors README's row for the banner door".** AC-10's doors README has no such row: `grep -c -i banner` on it gives 0, and its table holds only the sixteen carried reports. The window does not carry the banner door's report either. It reads it as the `BANNER_DOOR` input, refuses unless it ends `SAFE`, and the banner names it as a file not on main. Adding a row would add a claim beyond "add nothing else", so I left it for your word.

## The window diff (round 13b → 14; the file goes from 306 to 308 lines)
```
@@ -4,12 +4,12 @@
-# AC-10 lands after RULINGS-1 and BEFORE MB-1 (the hand's order, round 12, on banner door 5120's B1; round 13: R-1, a
-# records landing of eleven files under exchange/ and no code, register, map, contract or ledger path, is held for the
-# founder's word, the hand's batch item 13, exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826, a line main's
-# copy of that file predates, and lands when he gives it): the window refuses a base that carries MB-1's register entries
-# (a `## 32a` heading) or its evidence directory.
-# Made by maker 5021 (rounds 7 to 13) from RULINGS-1's window (its refusals, its placeholder fill, its SUMS pattern),
+# AC-10 lands after RULINGS-1 and BEFORE MB-1 (the hand's order, round 12, on banner door 5120's B1; round 14, on its
+# round-3 B1: R-1, whose payload is eleven records under exchange/ and no code, register, map or contract path, is held
+# for the founder's word, the hand's batch item 13, exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826, the
+# hold at :1834, lines main's copy of that file predates): the window refuses a base that carries MB-1's register
+# entries (a `## 32a` heading) or its evidence directory, and (its round-3 A1) a base that holds R-1's records.
+# Made by maker 5021 (rounds 7 to 14) from RULINGS-1's window (its refusals, its placeholder fill, its SUMS pattern),
@@ -33,11 +33,11 @@
-PIN_BANNER=5558913b7429dbfaff0f45419eda6f37eb1ffc94e76bcaa84168a900d964467e
-PIN_LOGENTRY=90d09661f47121d2bfca0b5e4c7e9d9be910cf96b10adbfeac754d5650f7cd64
-PIN_MSG=524518256efb6368471d8e612e2ed1f7343081eb97f76f1a269c168328a7a88f   # the message with __BASE_SHA__ unfilled
-PIN_README_DOORS=acc4270b0f0ce77cbd810fff101474f2c145ea5afbe696c947a9f6ce72d60a77
-PIN_README_MAKERS=4736fe31a917afafb3aad70c12ecf0e038c9db6a16ad317542382c7cb7b9d884
+PIN_BANNER=c2446d69949f1187ae92e02ccec94a676f5f52923d860a35ef49269ddd58cc9b
+PIN_LOGENTRY=5f61cd93547261f095bb0dc54b3cadfeeb11f68ea469c97f8d48cf55c10bc5c7
+PIN_MSG=bddb4bf9fab67217f4eb12a4197a28a61eda2ef999eab14569a5ef34ddce8638   # the message with __BASE_SHA__ unfilled
+PIN_README_DOORS=697da6ff944808d580aab6af72a995343ceb1a09f95ef79396909a7be0d667b5
+PIN_README_MAKERS=643a3f84e2000da3b43ac2f98dab7598d94550b673e0744dcf9d5ebb32384f44
@@ -135,6 +135,8 @@
 ! grep -q '^## 32a' <<< "$REG_HEAD" || { echo "REFUSE: main already holds MB-1's register entries (## 32a): AC-10 lands before MB-1"; exit 1; }
+# THE HOLD (round 14, banner door 5120's round-3 A1): the texts say R-1 is held, so main holds none of its records
+[ -z "$(git ls-tree HEAD -- exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md)" ] || { echo "REFUSE: main already holds R-1's records (exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md): the texts say R-1 is held"; exit 1; }
```
- `bash -n` gives exit 0.
- All six diffs are in `<L>/dryrun14/*.r13b-to-r14.diff`.

## Files (in `<L>`): sha256, lines and bytes
| file | sha256 | lines | bytes | 13b |
|---|---|---|---|---|
| `land-msg-ac10.txt` = `filled/` | `bddb4bf9fab67217f4eb12a4197a28a61eda2ef999eab14569a5ef34ddce8638` | 74 | 16432 | `524518256efb6368` |
| `banner-ac10.txt` = `filled/` | `c2446d69949f1187ae92e02ccec94a676f5f52923d860a35ef49269ddd58cc9b` | 1 | 6199 | `5558913b7429dbfa` |
| `log-entry-landing-ac10.txt` | `5f61cd93547261f095bb0dc54b3cadfeeb11f68ea469c97f8d48cf55c10bc5c7` | 6 | 3103 | `90d09661f47121d2` |
| `README-doors-ac10.md` = `filled/` | `697da6ff944808d580aab6af72a995343ceb1a09f95ef79396909a7be0d667b5` | 54 | 7693 | `acc4270b0f0ce77c` |
| `README-makers-ac10.md` = `filled/` | `643a3f84e2000da3b43ac2f98dab7598d94550b673e0744dcf9d5ebb32384f44` | 37 | 4879 | `4736fe31a917afaf` |
| `free-tree-window-ac10.sh` | `eb824d89a1ea59387b598fcfce19fac2dff3850b55e23be5ce18f233a323a05c` | 308 | 28876 | `24cb13022ceca13d` |
| `SUMS-ac10.txt` | `69905a2d5e2f7a27322eb104660660b43395d2542a221b6ee91b3e9a59ee37b5` | 54 | 8439 | `f0901bd297cce0aa` |
| `dryrun14/land-msg-ac10.filled-89416c7b7.txt` (the message filled for the hand) | `e7bc29436ce60c8bab1bff0593db7c10c949d81bd30549b7d4b5cd19123eb1b7` | 74 | 16429 | — |

- `cmp` of each `filled/` copy against its template gives 0 for all four.
- The resolver is unchanged at `84eeedcfaabfd557`.
- **SUMS.** The header now reads "eighth cut (maker 5021, round 14, 2026-10-14)". All 54 rows were recomputed: 19 branch rows from `git show dd03c699c:<path>`, 23 carried rows from `<F>`, and 11 package rows. Ten package rows moved: the five texts, the window, and the four filled copies. Every branch row and every carried row came out unchanged.

## The dry run
- **Setup.** A fresh `git clone -q --shared <L>/clone <L>/dry14`: HEAD `89416c7b7`, on `main`, tip `commit`, porcelain 0.
- **First attempt, with `BANNER_DOOR` = round 2's report** (`dryrun14/dry-run-89416c7b7-r2fill-refused.txt`): exit 1. Its last lines are:
```
  staged: 44 paths = 19 branch-side + 25 carried records; the working tree equals the index
Traceback (most recent call last):
  File "<stdin>", line 9, in <module>
AssertionError: one __BANNER_DOOR__, and its fill not already in the text
```
  The banner now names `…DOOR-AC10-banner-r2-5120.md`, so the window's existing assertion refuses that path as the fill. That is correct, but late (see the finding below).
- **The run, with a stand-in SAFE report as the input:** `DRY_RUN=1 EXPECT_BASE=89416c7b7 LANDMSG=<L>/dryrun14/land-msg-ac10.filled-89416c7b7.txt BANNER_DOOR=exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-r8-5074.md bash <L>/free-tree-window-ac10.sh <L>/dry14`.
  - The stand-in is door 5074's round 8, which ends `SAFE`, and its full `floors/` path is not in the banner (count 0).
  - Result: `window exit 0`, 168 lines (`dryrun14/dry-run-89416c7b7.txt`).
  - The new R-1 guard and the `:169` open-PR read with the real `gh` both passed silently, which means 0 open PRs.
- **Against round 13b's output, with the banner's own `+> ` lines left out of the diff:**
```
48c48  carried: evidence/doors/ac10-2026-10-13/README.md  acc4270b0f0ce77c → 697da6ff944808d5  pii []
56c56  carried: evidence/makers/ac10-2026-10-13/README.md  4736fe31a917afaf → 643a3f84e2000da3  pii []
58c58  banner inserted directly under the Now anchor at fix_plan.md line 19 (70 lines + 1 blank → 87 lines + 1 blank, longest 78; no line opens with a number, a list marker, a heading or a quote; person-data [] for the banner and the entry) …
61c61    fix_plan: +71 -0 → +88 -0   log: +6 -0   (removed must be 0)
63c63    inserted bytes: fix_plan.md block sha256 419344654a680f70 → 563f0609b017d742, log entry sha256 0df54e9669a369ff → 0c664edad6bfa0f5
65c65, 141c158  (the two index lines)
68c68  @@ -18,0 +19,71 @@ → @@ -18,0 +19,88 @@
165    +AC-10 lands after RULINGS-1 and before MB-1; R-1, whose payload is eleven records under `exchange/` and no code, register, map or contract path, is held for the founder's word (the hand's batch item 13, `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826`, the hold at `:1834`, lines main's copy of that file predates). AC-10 lands as a merged state: …
```
- **Every other line is round 13b's, verbatim**, with `<S>` for the scratchpad prefix:
  - origin and push "a real run would REFUSE it"; "rule 36: 17 cited lines open as cited, on main at this base";
  - the resolver's 1/1/4 hunks with `anchor: … 107,`; "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration";
  - 16 "= tip's blob" lines;
  - "register: HEAD's 196398 bytes are a byte-prefix; the tail is the branch's entry byte for byte (246 lines, 58751 bytes)";
  - "test_migrations.py: one ALWAYS assertion, stripped), 110, — the measured count over 130 migrations (0001–0130) is 110";
  - "ALLOWED_WEAKENINGS: 65 keys, no duplicate, 0129 and 0130 each once";
  - 25 carried lines; "staged: 44 paths = 19 branch-side + 25 carried records; the working tree equals the index";
  - "the entry appended to session/HANDOFF_LOG.md after its line 1627"; "residue: 46 lines …, as expected";
  - "DRY RUN — every refusal passed (the origin as printed above); the merge, the carry, the banner and the entry were made and read back in a temporary clone (deleted); <clone> was not written".

## Controls (`<L>/dryrun14/`; each base control uses the same stand-in input)
1. **Pin-off: round 13b's window against the new texts:** exit 1, `REFUSE: the banner is not the pinned bytes`.
2. **Round 13b's filled message against the new window:** exit 1, `REFUSE: the message differs from the pinned bytes beyond its base sha`.
3. **A `## 32a` base** (a `--shared` clone plus one commit by `control@example.edu`, giving `7e5b813a9`): exit 1. It prints the origin and push lines, then `REFUSE: main already holds MB-1's register entries (## 32a): AC-10 lands before MB-1`.
4. **A base before RULINGS-1** (a `--shared` clone of `<L>/stand-a/…/platform.git`, main `659efeedd`): exit 1. It prints the origin and push lines, then `REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)`. The new R-1 guard passed there, since that base has no closeout file.
5. **The new R-1 control.**
   - Setup: a `--shared` clone of `<L>/clone` got `exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md` committed, with the one-line fictional content "# control stand-in for R-1 closeout record (fictional; example.edu)", giving `0f9a70d16`. `ls-tree` there prints 1 line.
   - Result: exit 1. It prints the origin and push lines, then `REFUSE: main already holds R-1's records (exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md): the texts say R-1 is held`.
- **Cleanup.** All six throwaways (`dry14`, `c14-32a`, `c14-32a-run`, `c14-r1`, `c14-r1-run`, `c14-pre329`) showed porcelain (`--ignored`) 0 and were deleted with `rm -rf`, exit 0. No `dry.*` directory is left.

## Checks
- **`check_landing.py`.** `PYTHONDONTWRITEBYTECODE=1 python3 -P <dry14>/evals/check_landing.py --message <filled 89416c7b7>` uses main's bytes. It gives exit 0 and prints "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — the sixteen floors' lists stand as ratified; AC-10 is the tenth, exchange/MERGED_FLOORS_PRO…".
- **`git interpret-trailers --parse`**, run unpiped, gives exit 0 and three keys: `Landing-Basis`, `Claude-Session` and `Co-Authored-By`. The message is 74 lines and its last blank line is 71.
- **The person-data guard** (main's `pii.py`, run with `-I -B`, so no bytecode was written):
  - banner with the r3 fill and with the r4 fill: `[]`, 0 "@";
  - message: `['email']` (one "@", the trailer's), and `[]` with that address set aside;
  - entry `[]`, doors README `[]` (its "@" is in the regex), makers README `[]`.
- **Wrap at 78** (digit, list marker, heading, quote and fence refused at a line start): the r2, r3, r4 and r4b fills each give "87 lines, longest 78, bad 0".
- **Every new quoted span is verbatim.**
  - Message: 25 → 28 spans. Banner: 3 → 6.
  - In each of those two texts the three new spans are exactly the whole bold spans of `DOOR-AC10-banner-5120.md:165`, `DOOR-AC10-banner-r3-5120.md:126` and `:136`.
  - Entry 1 → 1, doors README 8 → 8, makers README 2 → 2 (the `:30` span is the same text, now in the bare form). No span was removed.

## Finding, not acted on ("add nothing else")
- **The banner-door input is now refused only after the clone is written.**
  - The banner names rounds 2 and 3. Round 3 ends `REFUSED`, so the window's early SAFE check refuses it at once.
  - Round 2 ends `SAFE`, so it passes every early check and is refused only at the banner step, after the merge, resolve, carry and staging. In a real run those steps are in `<clone>`. This is the class round 1's B1 named.
  - The hand must pass round 4's report, or a fresh door's under ruling 237.
  - One early line beside the input checks would bind it: `grep -qF "$BANNER_DOOR" "$BANNER" && { echo "REFUSE: the banner already names $BANNER_DOOR"; exit 1; }`. I did not add it.

## Disclosed
- The dry run's `BANNER_DOOR` was a stand-in (door 5074's round 8, SAFE), because round 2 is now named in the banner and round 4 does not exist yet.
- There was no `cd` in any chain, no shell variable named `path`, no fetch and no `gh` write.

## Revert
- Back to round 13b: `cp -p <L>/round13b/{banner-ac10.txt,land-msg-ac10.txt,log-entry-landing-ac10.txt,README-doors-ac10.md,README-makers-ac10.md,free-tree-window-ac10.sh,SUMS-ac10.txt} <L>/` and `cp -p <L>/round13b/filled/* <L>/filled/`.
- The branch has nothing to revert.

## Branch sha
Unchanged and not pushed: `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, equal to origin's ref.

dd03c699c6cd655817424d6db86c9a7ef0fd74cb
