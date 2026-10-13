*Saved verbatim by the orchestrating hand from maker 5021's round-13b SubagentHandback message (AC-10's seventh cut, part two: four scope phrases beside a door's name replaced by the doors' own headings in the entry, the message and the makers README; three pins moved, window 24cb1302…; the dry run on a shared clone of the landing clone exit 0 with four lines differing from round 13's; two pin-off controls; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 04:44 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's answer to the maker's question: counts of reports that refused, each enumerated by name, are counts of refusals and stay; the rule reaches counts, scope and summaries of a refusal's findings. Door 5120's round 3 reads next.*

MAKER 5021 — AC-10 round 13b: four scope phrases beside a door's name replaced by the doors' own headings

Done. The entry's phrase is replaced as you specified. My search of the other four texts found three more scope phrases beside a door's name: one in the message and two in the makers README. Each is now replaced by the door's heading, read from its file at runtime. The message's existing copied headings stay. The banner and the doors README did not change.

The entry, message and makers README are re-pinned and SUMS is regenerated. The dry run on a fresh `--shared` clone of `<L>/clone` exits 0 with the real `gh`, so no stand-in was used. Both pin-off controls refuse. `check_landing`, `interpret-trailers`, the person-data guard and the wrap check all pass.

Nothing was pushed or fetched, there were no `gh` writes, nothing was written in H, and the branch did not move. I spawned no agents.

Clock: 04:38:04 to 04:43:00 IST, 2026-10-14, by `date`.
Abbreviations: `<S>` is the scratchpad, `<L>` = `<S>/5021/land`, `<H>` is the hand's worktree (read only), `<F>` = `<H>/exchange/session-2026-10-11-claude/floors`.

## Tip and state
- **The branch.** `<W>` HEAD is `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, porcelain (`--ignored`) is 0, and the origin ref is the same sha. There was no commit.
- **The hand's clone `<L>/clone`.** It was read only. HEAD is `89416c7b7`, and porcelain (`--ignored`) is 0 before and after.
- **Round 13's texts are kept** in `<L>/round13/`: the message, banner, entry, both READMEs, the window, SUMS and `filled/`.

## The headings, pasted from their files
- `grep -n '^\*\*B1\.' <F>/DOOR-AC10-a-r7-5074.md` gives:
  `171:**B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.**`
  The apostrophes are straight (checked with `od -c`). The file's sha16 is `d066b7315084c08c`, which equals its carried pin, so the carried copy has the same line 171.
- `grep -n '^\*\*B1' <F>/DOOR-AC10-b-r2-5075.md` gives:
  `134:**B1. The resend guarantees 0129 claims for `spine_app` have an undisclosed bypass through `spine.event_staging`. Measured: `spine_app` can resend a row twice, the first time unsealed.** The claims, in three places plus the founder's digest:`
- **How the edit takes them.** `<L>/edit_r13b.py` (25 lines, sha16 `365ca9b827668 6b3`) takes the first bold span of each line, asserts the round-7 heading's exact text, and asserts each replacement occurs exactly once.

## Each change, before → after
1. **Entry `log-entry-landing-ac10.txt`, line 6** (your item).
   - Before: "door 5074 refused round 7 on the landing window's origin check;"
   - After: "door 5074 refused round 7, in its own heading: “B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.” (`DOOR-AC10-a-r7-5074.md:171`);"
   - The entry cites no carried basename elsewhere, so it cites the basename alone, in the entry's backtick style.
2. **Message `land-msg-ac10.txt`, line 44, the round-8 bullet.** The parenthetical sat directly after "B1" and read as a gloss of the refusal in the hand's words.
   - Before: "- round 8, on dd03c699c and the package's third cut, which cures door 5074's round-7 B1 (the window's origin check anchored on a real run): door 5074 (…"
   - After: "- round 8, on dd03c699c and the package's third cut, which cures door 5074's round-7 B1, "The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote." (DOOR-AC10-a-r7-5074.md:171): door 5074 (…"
   - This follows the message's own form: straight quotes, "B1" outside the quote as in its round-7 bullet, and a basename with its line as in its "DOOR-AC10-a-r6-5074.md:109".
3. **Makers README `README-makers-ac10.md`, line 6.**
   - Before: "- **round 3:** door 5075's round-2 B1 cured (the staged-seal bypass), with the loop and the exact witnesses;"
   - After: "- **round 3:** door 5075's round-2 B1 cured, in its own heading: “B1. The resend guarantees 0129 claims for `spine_app` have an undisclosed bypass through `spine.event_staging`. Measured: `spine_app` can resend a row twice, the first time unsealed.” (`DOOR-AC10-b-r2-5075.md:134`), with the loop and the exact witnesses;"
4. **Makers README, line 30.**
   - Before: "The round-8 report's account of the origin check (the unanchored form, and its stand-ins passing it by suffix) is the defect door 5074's round 7 refused."
   - After: "The round-8 report's account of the origin check is what door 5074's round 7 refused, in its own heading: “B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.” (`DOOR-AC10-a-r7-5074.md:171`)."

## Found in the search and left, for the hand or door 5120 round 3
None of these is a scope phrase glossing a refusal, or a heading could not replace it:
- **Counts of reports that refused, each enumerated by name.**
  - Message `:50`: "Three reports refused and are carried as history: door 5074's rounds 1 and 7, and door 5075's round 2."
  - Doors README `:14`: "**Three reports refused, and they are carried as history:** …", followed by "Each refusal was cured in the next round, and the same door signed the cure."
  - Banner and entry: "the three refusals as history", beside the directory path rather than a report's path.
  - The 04:13 rule says "no count". If it is meant to reach a count of reports, these need your word. I did not change them because a heading cannot replace a count.
- **Doors README `:39`:** "(0129 is the number 0130 then bore.)". These are the hand's words beside door 5075's copied heading, about a number in that heading.
- **Doors README `:40`:** "The window was cured in the package's third cut: on a real run the origin must match `^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$`. Door 5074's round 8 signed that cure." The cure is named with the window's own literal.
- **Banner:** "The window was cured in this package's third cut". This names the cure with no scope.
- **Copied verdicts:** "**Verdict: REFUSED, on one blocking finding.**" and its round-7 form, in the message and the doors README. These are the doors' own words and stay, per your instruction.
- **Not about doors:** the makers README's "the refusals known by constraint name" and "the window's GitHub-origin refusal" are product refusals. "refused round 1" and "refused round 2" in the entry carry no scope.

## The window diff (round 13 → 13b; pins only)
```
@@ -34,10 +34,10 @@
 PIN_BANNER=5558913b7429dbfaff0f45419eda6f37eb1ffc94e76bcaa84168a900d964467e
-PIN_LOGENTRY=5da97a11c229591978fe751a7da39ca1edf2e1f1034f41f0b837e07ac7886a63
-PIN_MSG=20d835c94bdc8aec469afdc283666edfc186e33f7d3542ed494c14db82b6d0a2   # the message with __BASE_SHA__ unfilled
+PIN_LOGENTRY=90d09661f47121d2bfca0b5e4c7e9d9be910cf96b10adbfeac754d5650f7cd64
+PIN_MSG=524518256efb6368471d8e612e2ed1f7343081eb97f76f1a269c168328a7a88f   # the message with __BASE_SHA__ unfilled
 PIN_README_DOORS=acc4270b0f0ce77cbd810fff101474f2c145ea5afbe696c947a9f6ce72d60a77
-PIN_README_MAKERS=8f8c9af25afe2d91e5e663655fd2b7217c4966a74a66431a3a8c7f8f721388f6
+PIN_README_MAKERS=4736fe31a917afafb3aad70c12ecf0e038c9db6a16ad317542382c7cb7b9d884
```
- `bash -n` gives exit 0.
- The window is otherwise byte-equal to round 13: the R-1 header from round 13 stays, and no guard changed.
- All 13→13b diffs are in `<L>/dryrun13b/*.r13-to-r13b.diff`. The banner and doors README diffs are empty (exit 0).

## Files (in `<L>`): sha256, lines and bytes
| file | sha256 | lines | bytes | round 13 |
|---|---|---|---|---|
| `land-msg-ac10.txt` = `filled/land-msg-ac10.filled.txt` | `524518256efb6368471d8e612e2ed1f7343081eb97f76f1a269c168328a7a88f` | 73 | 15206 | `20d835c94bdc8aec` |
| `log-entry-landing-ac10.txt` | `90d09661f47121d2bfca0b5e4c7e9d9be910cf96b10adbfeac754d5650f7cd64` | 6 | 3120 | `5da97a11c2295919` |
| `README-makers-ac10.md` = `filled/README-makers-ac10.filled.md` | `4736fe31a917afafb3aad70c12ecf0e038c9db6a16ad317542382c7cb7b9d884` | 37 | 4937 | `8f8c9af25afe2d91` |
| `free-tree-window-ac10.sh` | `24cb13022ceca13d38b9ab60ad1c31251e3c897af071d4587b78756ba5abe843` | 306 | 28493 | `8793310f36e5d8da` |
| `SUMS-ac10.txt` | `f0901bd297cce0aa9866f57c37bbb216c6de11ef97f0574187ebe986c3fb7c8a` | 54 | 8449 | `1077c927b1574c2e` |
| `banner-ac10.txt` = `filled/banner-ac10.filled.txt` (unchanged) | `5558913b7429dbfaff0f45419eda6f37eb1ffc94e76bcaa84168a900d964467e` | 1 | 4977 | same |
| `README-doors-ac10.md` = `filled/README-doors-ac10.filled.md` (unchanged) | `acc4270b0f0ce77cbd810fff101474f2c145ea5afbe696c947a9f6ce72d60a77` | 54 | 7710 | same |
| `dryrun13b/land-msg-ac10.filled-89416c7b7.txt` (the message filled for the hand) | `c947294ca0f275aea442247f065438f8657b0043b252bd8813dd1574ce400e8b` | 73 | 15203 | — |

- The resolver is unchanged at `84eeedcfaabfd557`.
- **SUMS.** The header now reads "seventh cut (maker 5021, rounds 13 and 13b, 2026-10-14)". All 54 rows were recomputed: 19 branch rows from `git show dd03c699c:<path>`, 23 carried rows from `<F>`, and 11 package rows. Only six package rows moved: the message, entry, makers README, window, and the filled message and makers README.

## The dry run
- **Setup.** A fresh `git clone -q --shared <L>/clone <L>/dry13b`: HEAD `89416c7b7`, on `main`, tip `commit`, porcelain 0.
- **Command:** `DRY_RUN=1 EXPECT_BASE=89416c7b7 LANDMSG=<L>/dryrun13b/land-msg-ac10.filled-89416c7b7.txt BANNER_DOOR=exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md bash <L>/free-tree-window-ac10.sh <L>/dry13b`. It gives `window exit 0` and 151 lines (`<L>/dryrun13b/dry-run-89416c7b7.txt`).
- **The `:169` read used the real `gh`** and passed silently, which means 0 open PRs.
- **Against round 13's output (`diff`), exactly four lines differ:**
```
56c56
<   carried: evidence/makers/ac10-2026-10-13/README.md  8f8c9af25afe2d91  pii []
>   carried: evidence/makers/ac10-2026-10-13/README.md  4736fe31a917afaf  pii []
63c63
<   inserted bytes: fix_plan.md block sha256 419344654a680f70, log entry sha256 8eea741d03dceefa
>   inserted bytes: fix_plan.md block sha256 419344654a680f70, log entry sha256 0df54e9669a369ff
141c141
< index 68f2c2be..9e5c5860 100644
> index 68f2c2be..8607bcf0 100644
150c150   (the entry's Basis paragraph, now carrying the heading)
```
- **Every other line is round 13's, verbatim**, with `<S>` for the scratchpad prefix:
  - `  origin: <S>/5021/land/clone — a real run would REFUSE it (anchored: …); a dry run goes on`
  - `  push: … a dry run goes on`
  - `  rule 36: 17 cited lines open as cited, on main at this base`
  - the resolver's hunk lines 1/1/4, with `anchor: main's assertion dropped: … 107,`
  - `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`
  - 16 `= tip's blob` lines
  - `register: HEAD's 196398 bytes are a byte-prefix; the tail is the branch's entry byte for byte (246 lines, 58751 bytes)`
  - `test_migrations.py: one ALWAYS assertion, stripped), 110, — the measured count over 130 migrations (0001–0130) is 110`
  - `ALLOWED_WEAKENINGS: 65 keys, no duplicate, 0129 and 0130 each once`
  - 25 `carried:` lines (door 5075 r7 and maker r7 `pii ['email'] (the trailer address only)`, the rest `pii []`)
  - `staged: 44 paths = 19 branch-side + 25 carried records; the working tree equals the index`
  - `banner inserted directly under the Now anchor at fix_plan.md line 19 (70 lines + 1 blank, longest 78; …)`
  - `the entry appended to session/HANDOFF_LOG.md after its line 1627: …`
  - `fix_plan: +71 -0   log: +6 -0   (removed must be 0)`
  - `residue: 46 lines (…), as expected`
  - the `-U0` diff, then `DRY RUN — every refusal passed (the origin as printed above); the merge, the carry, the banner and the entry were made and read back in a temporary clone (deleted); <clone> was not written`
- **The entry's Basis line as inserted** (line 150): "… door 5075 signed round 7; door 5074 refused round 7, in its own heading: “B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.” (`DOOR-AC10-a-r7-5074.md:171`); both signed round 8 at `dd03c699c`. Under rule 38 …"

## Controls (`<L>/dryrun13b/`)
1. **Pin-off: round 13's window, with its pins, against the 13b texts** (`bash <L>/round13/free-tree-window-ac10.sh <L>/dry13b`): exit 1, `REFUSE: the log entry is not the pinned bytes`.
2. **The 13b window against round 13's filled message:** exit 1, `REFUSE: the message differs from the pinned bytes beyond its base sha`.

## Checks
- **`check_landing.py`.** `PYTHONDONTWRITEBYTECODE=1 python3 -P <dry13b>/evals/check_landing.py --message <filled 89416c7b7>` uses main's bytes. It gives exit 0 and prints "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — the sixteen floors' lists stand as ratified; AC-10 is the tenth, exchange/MERGED_FLOORS_PRO…".
- **`git interpret-trailers --parse`**, run unpiped, gives exit 0 and three keys: `Landing-Basis`, `Claude-Session` and `Co-Authored-By`. The message is 73 lines and its last blank line is 70.
- **The person-data guard** (main's `pii.py`):
  - message: `['email']` (one "@", the trailer's), and `[]` with that address set aside;
  - banner (wrapped): `[]`;
  - entry: `[]`, 0 "@";
  - doors README: `[]`;
  - makers README: `[]`, 0 "@".
- **Wrap at 78** (digit, list marker, heading, quote and fence refused at a line start): the banner gives "70 lines, longest 78, bad 0" with both the r2 and r3 fills. The banner is unchanged since round 13.
- **Quoted spans.** None was removed.
  - Message: 24 → 25. The one new span is in `DOOR-AC10-a-r7-5074.md:171`.
  - Entry: 0 → 1, in `:171`.
  - Makers README: 0 → 2, one in `DOOR-AC10-b-r2-5075.md:134` and one in `DOOR-AC10-a-r7-5074.md:171`.
  - Banner 3 → 3 and doors README 8 → 8.
  - Each new span's inner text was checked as a substring of its source line.
  - The curly marks are the three new “…” spans (entry 1, makers README 2), as your form gave them.

## Disclosed
- My guard-check script ran under `python3 -I`, which ignores `PYTHONDONTWRITEBYTECODE`. It left `packages/spine/__pycache__/` in the throwaway `dry13b`. Git ignores it (`!!`) and it was deleted with the throwaway. The hand's clone was not touched.
- The throwaway `dry13b` was deleted (`rm -rf`, exit 0; `test -e` exit 1), and no `dry.*` directory is left.
- There was no `cd` in any chain, no shell variable named `path`, no fetch and no `gh` write.

## Revert
- Back to round 13: `cp -p <L>/round13/{land-msg-ac10.txt,log-entry-landing-ac10.txt,README-makers-ac10.md,free-tree-window-ac10.sh,SUMS-ac10.txt} <L>/` and `cp -p <L>/round13/filled/* <L>/filled/`.
- Back to round 12: the same from `<L>/round12/`.
- The branch has nothing to revert.

## Branch sha
Unchanged and not pushed: `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, equal to origin's ref.

dd03c699c6cd655817424d6db86c9a7ef0fd74cb
