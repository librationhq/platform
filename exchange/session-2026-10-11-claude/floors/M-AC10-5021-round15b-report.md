*Saved verbatim by the orchestrating hand from maker 5021's round-15b SubagentHandback message (AC-10's ninth cut completed: §4.8b's sentence naming records door 5127's and the CI door's lesser findings as taken or left, each left one by its own line verbatim, in the banner, the message and the doors README; three pin lines moved; the wrap holds at 114 lines; the dry run exit 0; the two pin-off controls refuse; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 08:33 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand verified the eight package shas against this report before door 5128 was briefed.*

MAKER 5021 — AC-10 round 15b: the texts now say which of PR #331's advisories were taken and which were left

Done, and every check passed:
- **The additions.** One sentence in the banner, thirteen bullets in the message's advisories list, and one sentence in the doors README's #331 bullet. Each finding left is named by its own line verbatim with nothing beside it. Each taken one is named with its cure in the texts' own words.
- **The window.** Only three pin lines moved (banner, message, doors README).
- **The wrap.** It holds at 114 lines, longest 78, `bad 0`, for both the door 5128 fill and the stand-in fill.
- **The dry run** exits 0 with the real `gh`.
- **The two pin-off controls** refuse.
- **The other checks.** `check_landing.py` exits 0. `interpret-trailers --parse` finds the three trailers. The guard returns net `[]` on all five texts. All 8 new quoted spans are verbatim.

Nothing was pushed or fetched, there were no `gh` writes, nothing was written in H, and the branch did not move.

Clock: 08:27:42 to 08:31:27 IST, 2026-10-14, by `date`.
Abbreviations: `<L>` = `<S>/5021/land`, `<F>` = `<H>/exchange/session-2026-10-11-claude/floors`.

## Kept
`<L>/round15/` holds round 15's five texts, the window, SUMS, `filled/` and `dryrun15/`.

## Source lines, pasted (`sed -n`)
Both reports were re-measured at this round: `DOOR-AC10-records-5127.md` sha16 `e31d3179458092b0` and `DOOR-CI-331-libration-door.md` sha16 `ab86a93160f1088f`, both unchanged from their pins.

**`<F>/DOOR-AC10-records-5127.md`**
```
329:- **A1. Some counts sit beside doors' names, but they count records, not a refusal's grounds.**
335:- **A2. The entry number is the hand's reading, and two of the three texts state it bare.**
340:- **A3. The dates are the package's, not the landing's.**
344:- **A4. The banner and the entry say "Every door report of rounds one to eight is carried".**
347:- **A5. The makers README's "Not carried" line is incomplete.**
351:- **A6. The CI door's other findings, checked against the bytes.**
356:- **A7. Small notes on the record.**
```

**`<F>/DOOR-CI-331-libration-door.md`**
```
89:- **A1.** Banner and log: "Every door report of rounds one to eight is carried."
93:- **A2.** Door 5120's refusal headings and its round-4 signature: **could not judge.**
96:- **A3.** Banner, message and log: "a row still ambiguous after its one resend opens a last-inch task under the reason `outcome_unknown`." This is stated unconditionally, but the code is narrower:
99:- **A4.** Banner: "in the maker's runs and in each door's runs of rounds five and six".
102:- **A5.** `CHECKER_CHANGES.md`, the dated line "its eight `### 32 · round N` sub-headings".
105:- **A6.** The banner, the log and the evidence directories are dated 2026-10-13. The commit date was not supplied, and today is 2026-10-14. Could not judge.
```

**How each was quoted.**
- Door 5127's left findings (A1, A3, A6) are quoted as their bold headings, without the `**`.
- The CI door's A2 is quoted as you directed: “**could not judge.**”.
- For A3 and A6, the line runs past its first sentence. Each quote is that sentence whole, ending at its full stop. A3's quote keeps the inner closing quote after the full stop, so the inner quotes stay balanced.
- A4 and A5 are each one sentence, quoted whole.
- The CI door's A5 is said only to be left.

The edit is `<L>/edit_r15b.py` (48 lines, sha16 `f6bbb541f3a5066d`). It reads every quoted line from its file at runtime.

## Each addition
**Banner**
- Inserted after the #331 sentence, which ends "…carries the reports its words cite."”, and before "A MERGED STATE.". Rounds are written as words, the banner's register:
- "Of their advisories, records door 5127's A2, A4 and A5 and its A7's SUMS note are taken: the banner and the entry cite batch item 9's line, they name door 5075's round eight as its re-issue 8b, the makers README's not-carried line names rounds one, two and ten to fifteen, and the package's SUMS file lists the filled message; its “A1. Some counts sit beside doors' names, but they count records, not a refusal's grounds.”, “A3. The dates are the package's, not the landing's.” and “A6. The CI door's other findings, checked against the bytes.” are left; the CI door's A1 is taken by the same re-issue 8b; its A2 reads “**could not judge.**”, and door 5120's four reports are carried; and its A3, “Banner, message and log: "a row still ambiguous after its one resend opens a last-inch task under the reason `outcome_unknown`."”, its A4, “Banner: "in the maker's runs and in each door's runs of rounds five and six".”, its A5, “`CHECKER_CHANGES.md`, the dated line "its eight `### 32 · round N` sub-headings".”, and its A6, “The banner, the log and the evidence directories are dated 2026-10-13.”, are left."

**Message, advisories list**
Thirteen bullets, inserted before its last bullet ("- door 5074's round-2 A5 …"):
```
- records door 5127's A2 is taken: the banner and the entry cite batch item 9's line, exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1729;
- its A4 is taken: the banner and the entry name door 5075's round 8 as its re-issue 8b;
- its A5 is taken: the makers README's not-carried line names rounds 1, 2 and 10 to 15, 13b and 14b among them;
- its A7's SUMS note is taken: the package's SUMS file lists the filled message;
- its “A1. Some counts sit beside doors' names, but they count records, not a refusal's grounds.” is left;
- its “A3. The dates are the package's, not the landing's.” is left;
- its “A6. The CI door's other findings, checked against the bytes.” is left;
- the CI door's A1 is taken by the same re-issue 8b;
- its A2 reads “**could not judge.**”, and door 5120's four reports are carried;
- its A3, “Banner, message and log: "a row still ambiguous after its one resend opens a last-inch task under the reason `outcome_unknown`."”, is left;
- its A4, “Banner: "in the maker's runs and in each door's runs of rounds five and six".”, is left;
- its A5, “`CHECKER_CHANGES.md`, the dated line "its eight `### 32 · round N` sub-headings".”, is left;
- its A6, “The banner, the log and the evidence directories are dated 2026-10-13.”, is left;
```
The message goes from 74 to 87 lines.

**Doors README, the #331 bullet**
- The banner's sentence is appended at the end of the bullet, after "The banner door's report on this cut, carried at run time, ends SAFE.", with three changes to fit the README:
  - it opens "Of PR #331's advisories";
  - it reads "door 5075's round 8";
  - it reads "names rounds 1, 2 and 10 to 15".

**Unchanged:** the entry and the makers README (`cmp` against `round15/` gives 0 for each).

**One wording choice to flag.** Door 5127's A7 holds several notes, and only the SUMS one is acted on, so the texts say "its A7's SUMS note is taken" rather than "A7 is taken".

## The wrap
`wrapcheck_5021.py` rejects a line longer than 78 characters or one opening with a digit, a list marker, a heading, a quote or a fence:
```
fill evidence/doors/ac10-2026-10-13/DOOR-AC10-banner-5128.md: 114 lines, longest 78, bad 0
fill evidence/doors/ac10-2026-10-13/DOOR-AC2-a-r4-5058.md: 114 lines, longest 78, bad 0
```
- My first insertion wrote the round numbers as digits ("rounds 1, 2 and 10 to 15").
- Before any check, I put them in words in the banner, to match its register.

## The window (round 15 → 15b): the three pin lines only
```
39c39
< PIN_BANNER=412ffc14f61a213e305a1541b89260700c1bbf8f5b1ce5982b244b641ea360f0
> PIN_BANNER=5b8f34c438e0801819e7208bd6852f982d92e384876bb6ad1641cdb0a52bcb70
41,42c41,42
< PIN_MSG=6f4f7c273c97b1851edb2056a0eefd6936b4b150b0060c23d98c407c3ca07038   # the message with __BASE_SHA__ unfilled
< PIN_README_DOORS=600efb145dda931558fbeb243a49ca2428f6e3bf164b68f119704efa69f2ebc0
> PIN_MSG=1755034fcc0654fc0b768b676a3f6df2b88b5c27d643ede7c38b5ac03d36c721   # the message with __BASE_SHA__ unfilled
> PIN_README_DOORS=d61c190536d84141ac6d08128b84859c4a5f4f475c80fbe4ba4019eada037c3c
```
- `PIN_LOGENTRY` (`7cb0d226…`) and `PIN_README_MAKERS` (`93080d5c…`) recomputed to the same values.
- No other byte of the window changed.
- `bash -n` exits 0.

## The dry run (`<L>/dryrun15b/dry-run-89416c7b7.txt`)
- **Setup.** A fresh `git clone -q --shared -b main <L>/clone <L>/dry15b`: HEAD `89416c7b7`, on `main`, tip `commit`, porcelain 0.
- **Inputs.** `EXPECT_BASE=89416c7b7`. `LANDMSG=<L>/dryrun15b/land-msg-ac10.filled-89416c7b7.txt`. `BANNER_DOOR=exchange/session-2026-10-11-claude/floors/DOOR-AC2-a-r4-5058.md` (the stand-in).
- **Result:** `window exit 0`, 204 lines.
- **The `:172` open-PR read** with the real `gh` passed silently, which means 0 open PRs.
- **Diff against round 15's dry run**, with the banner's `+> ` lines left out:
```
57c57
<   carried: evidence/doors/ac10-2026-10-13/README.md  755393b3aa3f7a0c  pii []
>   carried: evidence/doors/ac10-2026-10-13/README.md  c6072581d9cad4c9  pii []
67c67   banner inserted … (99 lines + 1 blank → 114 lines + 1 blank, longest 78; …)
70c70   fix_plan: +100 -0 → +115 -0   log: +6 -0   (removed must be 0)
72c72   inserted bytes: fix_plan.md block sha256 498aff21019a2e85 → 9e2ef85049be90d1, log entry sha256 1ffcfb33231151e6 (unchanged)
74c74   index d3247c90..fd721f4c → d3247c90..08ad476e
77c77   @@ -18,0 +19,100 @@ → @@ -18,0 +19,115 @@
166c166,181   (the banner's lines)
```
- Every other line equals round 15's, including all 31 other carried lines, "staged: 51 paths = 19 branch-side + 32 carried records (24 …; 8 …)", "residue: 53 lines" and the entry.
- The entry's bytes are unchanged.
- **Cleanup.** The clone showed porcelain (`--ignored`) 0 and was deleted with `rm -rf`, exit 0. No `dry.*` or `readme-doors-filled.*` file is left.

## Controls (`<L>/dryrun15b/`)
1. **Round 15's window against the new texts:** exit 1, `REFUSE: the banner is not the pinned bytes`.
2. **Round 15's filled message against the new window:** exit 1, `REFUSE: the message differs from the pinned bytes beyond its base sha`.

## Checks
- **`check_landing.py`.** `PYTHONDONTWRITEBYTECODE=1 python3 -P <dry15b>/evals/check_landing.py --message <filled>` uses main's bytes. It gives exit 0 and prints "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — the sixteen floors' lists stand as ratified; AC-10…".
- **`git interpret-trailers --parse`**, run unpiped, gives exit 0 and three keys: `Landing-Basis`, `Claude-Session` and `Co-Authored-By`. The message is 87 lines and its last blank line is 84.
- **The guard** (main's `pii.py`, `-I -B`):

| text | raw | net (trailer address removed) |
|---|---|---|
| banner, 5128 fill | [] | [] |
| banner, stand-in fill | [] | [] |
| message | `['email']` | [] |
| entry | [] | [] |
| doors README | [] | [] |
| makers README | [] | [] |

- **New quoted spans.** The banner, the message and the doors README each gain 8 curly spans and lose none. Each is matched as a substring of its `sed -n` source line: 5127's `:329`, `:340`, `:351` and the CI door's `:93`, `:96`, `:99`, `:102`, `:105`. The entry and the makers README gain none.

## Files (in `<L>`): sha256, lines and bytes
| file | sha256 | lines | bytes |
|---|---|---|---|
| `land-msg-ac10.txt` = `filled/` | `1755034fcc0654fc0b768b676a3f6df2b88b5c27d643ede7c38b5ac03d36c721` | 87 | 19085 |
| `banner-ac10.txt` = `filled/` | `5b8f34c438e0801819e7208bd6852f982d92e384876bb6ad1641cdb0a52bcb70` | 1 | 8209 |
| `log-entry-landing-ac10.txt` (unchanged) | `7cb0d226bce9a9c0885af949afc55012c93a5e16c8312bd0a104571ef4bbe9d0` | 6 | 3355 |
| `README-doors-ac10.md` = `filled/` | `d61c190536d84141ac6d08128b84859c4a5f4f475c80fbe4ba4019eada037c3c` | 62 | 10750 |
| `README-makers-ac10.md` = `filled/` (unchanged) | `93080d5c750127b2b1d83403bd7bd0c0b59767a1eeb224a753876353db5afbb4` | 37 | 4984 |
| `free-tree-window-ac10.sh` | `414a54c4e0a364e1f51ff85e9d93b34e77650b66bfe5482f6fa1b411fa59774b` | 350 | 32973 |
| `SUMS-ac10.txt` | `d214b4e6255f0e1fd599c196f6c1ee65e6d85b991e381d362142fcde7a2f6cab` | 61 | 9835 |
| `dryrun15b/land-msg-ac10.filled-89416c7b7.txt` (the hand's `LANDMSG`) | `b80162ce4e6fd64936c6ab828ce5309e09c043a7f7c840cc6683aadbfd9ca58e` | 87 | 19082 |

- **Filled copies.** `cmp` of each `filled/` copy against its template gives 0.
- **SUMS.**
  - The header now reads "ninth cut (maker 5021, rounds 15 and 15b, 2026-10-14)".
  - It has 60 rows. The filled-message row now points at `dryrun15b/`.
  - Only package rows moved: the message, the banner, the doors README, the window, three filled copies and the filled `LANDMSG`. No branch row or carried row moved.
  - The window's row (`414a54c4…`) and the `LANDMSG` row each appear once.

## State
- **The branch:** `<W>` HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, porcelain 0.
- **The hand's clone `<L>/clone`:** `main` is `89416c7b7`. Porcelain (`--ignored`) is 25, the same as at round 15's first read.
- There was no `cd` in any chain, no shell variable named `path`, no fetch and no `gh` write.

## Revert
- `cp -p <L>/round15/{banner-ac10.txt,land-msg-ac10.txt,README-doors-ac10.md,free-tree-window-ac10.sh,SUMS-ac10.txt} <L>/`
- `cp -p <L>/round15/filled/* <L>/filled/`
- The branch has nothing to revert.

## Branch sha
Unchanged and not pushed: `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`.

dd03c699c6cd655817424d6db86c9a7ef0fd74cb
