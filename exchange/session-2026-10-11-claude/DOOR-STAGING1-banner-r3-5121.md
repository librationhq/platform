*Saved verbatim by the orchestrating hand from door 5121's round-3 SubagentHandback message (the banner door on STAGING-1's landing package after maker round 9: SAFE, no blocking item; this was the report the window carried as BANNER_DOOR for the round-9 cut, and from maker 5100's round 10 it is a fixed carried row; two advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:50 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: A1 is left as named — the hand passes the round-7 report's path as MAKER_R7 at the window and reads the fill before the run; A2 is a note under the append-only law. This header was re-cut at 11:22 IST, 2026-10-14, on records door 5135's A8 and on the closing of PR #333: the clause that said what the records door reads was a direction to a checker inside a carried record and is removed; the file is a fixed row from round 10 and the signing door's report is taken at run time; the earlier header is in the session branch's history, commit fd8354fbf.*

# DOOR 5121, round 3 — the banner door on STAGING-1's landing package (maker 5100's package round 9), the report the window carries

## What I read, round by round, and what each round refused or signed

This opening names what I read, because the doors README's row for this report says its first lines do. I am Claude Opus 5.5, worker 5121, and I built none of what I judged. Every round was report-only:
- nothing written in the hand's checkout (H) or the unit's worktree (W);
- no fetch, pull or push, and no `gh` write;
- no container and no module run.

Every clock below is the local machine clock, IST, read with `date`. `<S>` is the session scratchpad.

**Round 1** (Tue 2026-10-13, 21:55:57 to 22:13:28), on the package as maker 5100's round 7 built it.

What I read:
- the message, banner, entry, both READMEs, window, resolver, `SUMS-staging1.txt` and every dry-run capture;
- maker 5100's reports of rounds 5, 6 and 7, and the sabotage tables of rounds 1, 3 and 4;
- doors 5101 and 5102 in rounds 1 to 5: round 5 whole, the rest by verdict lines and quoted headings;
- `exchange/THE_HANDOFF.md` §4.4–§4.9 and §8, and `exchange/STANDING_AUTHORITY.md` rules 36 and 38;
- at `fcffe8192`: the 0131 migration, the witness `test_staging_kept.py` and the register entry;
- at main `659efeedd`: the cited lines, `pii.py`, `sqltext.py`, `check_landing.py`, SEALED and the stranger sources.

The verdict was **REFUSED**, on two blocking findings:
- **Round-1 B1.** The message called `STATE-2026-10-11.md` "a file not on main". It was on main (427 lines); what main lacked was its line 1332.
- **Round-1 B2.** The log entry said ruling 262 commits the closure of all four open ceilings. Its three closures reach two of them.

It also gave nine advisories:
- **Round-1 A1:** no push-URL check;
- **Round-1 A2–A8:** wording (A6 was the window's change-line count);
- **Round-1 A9:** investigator 5099's report was cited by the migration's header but neither carried nor on main.

**Round 2** (Wed 2026-10-14, 02:24:25 to 02:32:43), on maker round 8, the cure.

I read every changed sentence of the five texts and the window against `round7/`, plus main `89416c7b7`, R-1's staged file list and my own push-block replay.

The verdict was **SAFE**, with BLOCKING **None.** and five advisories:
- **Round-2 A1:** a window guard to keep B1's sentence true at the base;
- **Round-2 A2:** the batch file's item 52 for the next records landing;
- **Round-2 A3:** the makers README's "last three maker rounds";
- **Round-2 A4:** say in the message which advisories were left;
- **Round-2 A5:** account-name paths in evidence, the hand's policy question.

**Round 3** (Wed 2026-10-14, 02:42:10 to 02:46:31), on maker round 9. I read:
- maker 5100's round-9 report, whole;
- the package now, against `land/round8/`, whose seven files hash to what I judged in round 2: `04b029f8`, `abe88889`, `da5eecee`, `b28ef226`, `36745fab`, `364217c4` and `9bfff67e`;
- every round-9 capture in `dryrun/`;
- main `89416c7b7`;
- my own replays, under `<S>/5121/r3/`.

The verdict is at the end.

## The charge, item by item

### 0. The bytes
`shasum -a 256` equals the round-9 SUMS (`cb57453eb210c17b…`) for every package file:

| file | sha256 (16 hex) | status |
|---|---|---|
| message | `55dfeac33709485f` | changed in round 9 |
| makers README | `d7db33212555db77` | changed in round 9 |
| window | `6f609f8b33b35db5` | changed in round 9 |
| banner | `04b029f8aff82656` | unchanged since round 8 |
| entry | `b28ef22625df2403` | unchanged since round 8 |
| doors README | `36745fab572ffa98` | unchanged since round 8 |
| resolver | `a304b044a5b7cf35` | unchanged since round 7 |

SUMS against round 8 differs in four lines only: its header, and the message, makers README and window rows.

The seven fixed records in H are unchanged:
- `7de934a8bea0dc25`, `73d4bbe4fa85dceb`, `861e6b3c995f8e73`, `15d43d572264e779`;
- `9f8fd36ee23f9b3b`, `115e28311bd3d237`;
- `9ecbe0f0514b1501` (investigator 5099's).

The round-7 report is still `bf61286957b85bcf`.

My `sums14.py` against the round-9 SUMS printed `branch-side: ok=14 bad=0`. W and the branch ref are both `fcffe8192`.

Main is `89416c7b7`, by the local `refs/remotes/origin/main` and by `gh api repos/librationhq/platform/commits/main --jq .sha` → `89416c7b76aa…`.

### 1. A1 (round 2): the STATE guard
My own `git diff --no-index` against `round8/` (`r3/window-diff-mine.txt`) shows three hunks:
- one header comment line;
- the two re-pins;
- a two-line comment (:103-104) and my two lines at :105-106, byte for byte as I wrote them:
  - `STATE_HEAD="$(git show "HEAD:$X/STATE-2026-10-11.md" 2>/dev/null || true)"`;
  - `! grep -q -F 'FOLD-ROLE-1' <<< "$STATE_HEAD" || { echo "REFUSE: main's STATE-2026-10-11.md now carries FOLD-ROLE-1; the message's 'predates the line' would be false"; exit 1; }`.

**The placement is right, and better than mine.** I had said "beside the window's FOLD-ROLE-1 check". That check (:80) runs before `cd "$D"` (:99), when the shell sits wherever the hand launched the window. A `git show HEAD:` there could read H itself, and H's HEAD copy of the file carries FOLD-ROLE-1 nine times (`git -C H grep -c -F "FOLD-ROLE-1" HEAD -- …` → `:9`). A window launched from H would therefore refuse every run. At :105, after `cd "$D"` and after :102 has proven HEAD equals `EXPECT_BASE`, `HEAD:` is the landing clone's base.

**`$X`** is the window's :52, `X=exchange/session-2026-10-11-claude`.

**Under `set -euo pipefail`:**
- the assignment's substitution ends in `|| true`, so it cannot abort;
- `! grep …` is a negated pipeline, which errexit ignores, so the `||` branch runs only when the string is found;
- the here-string is the same pattern :131-132 already uses for the register.

**The same refusal in dry and real runs.** The lines sit before the `DRY_RUN` branch at :161.

**The maker's STATE control.** `dryrun/ctl-state.txt` (DRY_RUN) and `ctl-state-real.txt` each hold exactly my string: `REFUSE: main's STATE-2026-10-11.md now carries FOLD-ROLE-1; the message's 'predates the line' would be false`.

**My own replay.** I ran the window's own :52 and :105-106 (`r3/winstate.sh`, plus a PASS echo) under `GIT_DIR=` three scratch repositories, with exit statuses read directly:
- a file carrying a fictional FOLD-ROLE-1 line → `exit=1` and the refusal;
- the file without it → `exit=0`;
- no such file → `exit=0` (see A2).

**Main today.** `git -C H grep -c -F "FOLD-ROLE-1" 89416c7b7 -- …STATE-2026-10-11.md` exits 1, so the guard passes on `89416c7b7`. Dry run (b) prints nothing between the origin line and `rule 36`, so the stand-in's 427-line copy passes too.

### 2. A3 (round 2): the makers README's :5 and its one condition
:5 now reads: "…the reports of maker 5100, who built STAGING-1 on `claude/staging1-5100`, for maker rounds 5 to 7 (maker rounds 8 and 9 changed only these texts and the window, and the banner door's carried report reads them):".

**"Changed only these texts and the window" is true.** W and the branch are at `fcffe8192` through both rounds. Round 8's carry of 5099's report was made by the window and named in the texts.

**The one condition, that the carried report reads rounds 8 and 9, is met by this report:**

*Round 8, change by change, against the bytes as they are now.* `r3/r8present.py` checked every round-8 "after" text for presence in the current files and printed `total 74 missing 0`:
- **message, 23 of 23:**
  - B1's "main's copy of that file predates the line";
  - round-1 A5's privilege parenthesis;
  - round-1 A4's "maker round" and "door round" labels, wherever round 8 put them;
  - round-1 A9's 5099 clause and "these eleven";
  - "door-round-7" for door 5075;
  - round-1 A3's three advisory bullets.
- **entry, 4 of 4:** A5's parenthesis, B2's "closure of the last two … later work, as the migration's header names it", "door round" and "maker rounds 5 to 7 and investigator 5099's report".
- **banner, 8 of 8:**
  - round-1 A5;
  - "door-round-one";
  - round-1 A8's sentence naming the chain write and the owner's DISABLE TRIGGER, "a superuser stays outside any schema guard";
  - round-1 A7's "entry 34 (headed 32 (provisional))";
  - the door rounds;
  - the 5099 clause.
- **doors README, 14 of 14:** A2's :3, the door-round labels, :28's door-round-2 verdict and register clause, and :30's "taken, which left and which answered".
- **makers README, 13 of 13:** the title, "four reports", the investigator bullet and row (`9ecbe0f0514b1501`), the claim sentence and the maker-round labels.
- **window, 12 of 12:**
  - round-1 A1's `ORIGIN_RE` and push block;
  - round-1 A6's `("+", "-")`;
  - round-1 A9's carry line, overwrite case and `!= 11`;
  - B1's comment.

The banner, entry and doors README are byte-identical to round 8. The message and makers README differ from round 8 only in round 9's two word-diff hunks (item 3). So my round-2 judgments of round 8 hold on these bytes:
- B1 is true at `89416c7b7`: main's copy is 427 lines, written at `e397136c5` (2026-10-13 02:22:32 +0530), before the line entered H at `36d6b11c8` (12:28:45).
- B2 matches `RULINGS_2026-10-13.md:13` and the 0131 header :106-111 and :125-128.
- round-1 A8's "a superuser stays outside any schema guard" is the header's own sentence (:146-147). It splits the fourth ceiling as ruling 262 does.
- The push block (:107-117, before `ls-remote` at :118) refuses a foreign `remote.origin.pushurl` and any `pushInsteadOf`, and requires the push URLs to equal the fetch URL. Round 2's replay on four scratch repositories gave PASS/REFUSE/REFUSE/PASS, with real exit statuses.
- 5099's report: guard `[] / []`, 6 `example.edu` at-signs, no words of the founder.
- round-1 A2–A7 hold against the door reports, `b170850df` and the register lines :760, :789, :790, :812 and :813.

*Round 9:* items 1, 2 and 3 of this report.

### 3. A4 (round 2): the message's new line 52
A word-diff against `round8/` shows two changes:
- line 51 ends ";" instead of ".";
- line 52 is added: "- banner door 5121's door-round-1 A1 to A9 were taken in maker round 8, and its two notes left: the header's cite of item 52 (the batch file goes to the next records landing) and the maker-round-7 report's :58 (append-only); its door-round-2 A1, A3 and A4 are taken in maker round 9, its A2 is taken by the hand for the next records landing, and its A5 is the hand's."

Each clause against the facts:
- **Round-1 A1–A9 were taken in maker round 8.** Item 2's presence check covers each of them. A9 was taken by carrying 5099's report.
- **The two notes left** are round-1 A9's notes. My round-2 report judged both non-blocking: the header's item-52 cite (main's batch file lacks item 52; the hand's committed copy has it) and the round-7 report's :58.
- **Round-2 A1, A3 and A4 were taken in maker round 9.** These are items 1, 2 and this item.
- **Round-2 A2 "is taken by the hand for the next records landing"** is the hand's commitment. It is recorded in the round-9 report's closing note ("the hand's, as its decision note says"). A future landing cannot be verified now (see Could not verify).
- **Round-2 A5 "is the hand's"** is true as framed: a policy question.

### 4. The re-pins and the runs
- **`r3/pins.py`:**
  - PIN_BANNER, PIN_LOGENTRY, PIN_MSG, PIN_README_DOORS, PIN_README_MAKERS and PIN_RESOLVER are each `True` against their files;
  - PIN_RULINGS13 is `True` against H's rulings file, which is main's (`475970897b525c61…` at `89416c7b7`);
  - all seven `CARRY_FIXED` shas are `True` against H;
  - SUMS's seven package rows are `True`;
  - the window has 316 lines.
- **The message pin.** I filled a copy with `89416c7b7`, `evidence/doors/staging-1-2026-10-13/DOOR-STAGING1-banner-r3-5121.md` and `M-STAGING-1-5100-round7-report.md` (each placeholder once), then replayed the window's pin check verbatim: `pin holds: True`.
- **The landing checker and the trailers.**
  - Main's `check_landing.py --message` on that copy gives `exit=0` and prints `founder 2026-10-13 · ruling 262 (exchange/RULINGS_2026-10-13.md:13 — the record's reading stands; STAGING-1 lands) · …`.
  - `git interpret-trailers --parse` to a file gives `exit=0` and three keys: `Landing-Basis`, `Claude-Session` and `Co-Authored-By`.
- **Dry run (b), `dryrun/dry-b.txt`.** Every line is a print of the window or the resolver, in code order:
  - the STATE and push checks print nothing;
  - "rule 36: 11 cited lines …";
  - the four hunk lines and the anchor drop;
  - "71 lines, line for line";
  - eleven `carried:` lines;
  - "staged: 25 paths = 14 branch-side + 11 carried records";
  - "Would insert 54 banner lines + 1 blank (+55 -0)";
  - "Would append 6 lines".
- **The real-run throwaway, `real-throw.txt`.** It prints "banner inserted … (54 lines, longest 78)", "fix_plan: +55 -0   log: +6 -0" and "residue: 27 lines". The captures hold residue 27, staged-numstat 25 and evidence-staged 11, and `inserted.diff` removes 0 lines.
- **The pin-off control.** `ctl-pin-off.txt` holds `REFUSE: the message differs from the pinned bytes beyond its three fills`, the window's string verbatim.
- **This report's name.**
  - `r3-name-check.sh` carries the window's regex and overwrite `case` lines verbatim (both lines are found in the window). Run, it gives `exit=0 PASS: regex and overwrite list admit DOOR-STAGING1-banner-r3-5121.md (31 chars)`.
  - The wrap with this report's carried path gives `lines 54 longest 78 bad [] at-signs 0 placeholders []`.
- **The guard over the changed texts.** The message gives `['email'] / []` (the trailer only), the makers README `[] / []`, and the filled copy `['email'] / []`.

### 5. Every unchanged sentence
Every sentence round 9 did not change keeps my round-2 reading, which kept my round-1 reading where round 8 did not change it. Those readings are summarised here so that this carried report stands alone:
- **The tip.** Its 14 files equal SUMS. The net diff is `a2eed0dfb..fcffe8192`: 28 commits, 14 files, +948 −22, each file's figure as the message says.
- **The unit's quotations** of the witness's docstring and of 0131's lines 1–4 are verbatim.
- **The schema clauses** are at 0131 :151-176.
- **The witness's 82 refusals** in six tests match door 5102's count and my own recount from `REWRITES`' 8 keys.
- **The sabotages** of maker rounds 1, 3 and 4 match the maker's tables, and the landed register entry records them.
- **The digest** begins `c429cad1bbebb4e9`.
- **The ALWAYS anchor, 112,** is measured with main's `strip_comments`: 107 + 3 + 2.
- **Entry 34** is read from the register's :810 note.
- **Every door account** is copied from the door's own lines.
- **SEALED and the 14 bound sources** each intersect the landing in nothing (`[]`).
- **The window's refusals** are each reachable under `set -euo pipefail`.

### 6. The cites on main at `89416c7b7`
`r2/cites2.py`, re-run on the round-9 message and entry, finds the same 12 distinct `file:line` cites as in round 2.

The 11 rulings and authority lines open as cited:
- `RULINGS_2026-09-12.md:262` (`## 13. …`);
- `RULINGS_2026-09-24.md:78` and `:989` (`## 64 · …`, `## 89 · …`);
- `RULINGS_2026-09-30.md:15` (`## 123 · …`);
- `RULINGS_2026-10-11.md:5` (`**Ruling 235 — …`);
- `RULINGS_2026-10-13.md:7`, `:13`, `:21` and `:51` (`**259 — …`, `**262 — Item 52, the staging area.**`, `**265 — …`, `**276 — …`);
- `STANDING_AUTHORITY.md:143` and `:158` (`**36 · …`, `**38 · …`).

The twelfth, `STATE-2026-10-11.md:1332`, is absent on main, as the message says.

Line 13 carries "The record's reading stands; STAGING-1 lands".

**Rule 36.** The rulings file is on main before the landing. The `Landing-Basis` rests on 262, 265, 276 and 13 only.

**Ruling 241.** Round 9 adds no quotation of his words.

## BLOCKING

**None.**

## Advisory

- **A1. The window does not pin `MAKER_R7` to the report the texts name, and the maker's own dry run shows a wrong fill passing.**
  - The message says "maker 5100's reports of maker rounds 5, 6 and 7 — …round5…, …round6… and `__MAKER_R7__`". The makers README says "for maker rounds 5 to 7".
  - The window's :71 regex admits any `M-STAGING-1-5100-round<n>-report.md`, and its pin check (:89-98) only maps the fill back.
  - Round 9's dry run (b) filled `MAKER_R7` with `M-STAGING-1-5100-round8-report.md`, as a stand-in. Its `dryrun/msg-b.txt` reads "maker rounds 5, 6 and 7 — M-STAGING-1-5100-round5-report.md, M-STAGING-1-5100-round6-report.md and M-STAGING-1-5100-round8-report.md" (`grep -o` → 1). The run ended `exit 0`, carrying round 8's report as the third maker report.
  - The real fill must be `M-STAGING-1-5100-round7-report.md` (`bf61286957b85bcf…`).
  - Cure, if the hand wants it mechanical, beside :71: `[ "$MAKER_R7" = "$X/M-STAGING-1-5100-round7-report.md" ] || { echo "REFUSE: MAKER_R7 must be the maker-round-7 report the texts name"; exit 1; }`, and its sha256 `bf61286957b85bcf24decd8504025183fd76045080b02c44da3e4175770c69d5` added to the `CARRY_FIXED` checks. Otherwise the hand reads the fill at the window.
- **A2. The STATE guard passes when the file is absent at the base, where the message's sentence would also be false.**
  - My replay of :105-106 on a repository without the file gave `exit=0`, because of `2>/dev/null || true`.
  - Under the append-only law a deletion of that file from main is not expected, so this is a note.
  - The cure, if wanted: drop `2>/dev/null || true`, so that a missing file aborts loudly under `set -e`.

## Could not verify

- **The real base.** Main after R-1, MB-1 and AC-10 does not exist. The window fails closed on a changed merge shape, and on a STATE copy that carries FOLD-ROLE-1.
- **The maker's control runs.** The STATE controls and the pin-off control are the maker's runs; their exit statuses are from its report. I reproduced the STATE guard's behaviour, with real exit statuses, on my own scratch repositories, and replayed the pin check myself.
- **Round-2 A2 "taken by the hand for the next records landing".** This is a future act, recorded in the hand's note. Until it happens, the 0131 header's item-52 cite points into a main copy that lacks item 52, while ruling 262's line on main carries item 52's question and selected option.
- **His word.** Rulings 262, 265 and 276 exist in the hand's rulings file, now on main at `89416c7b7`. I read no GitHub artifact of his account, so under §4.7(8) his word is NOT ESTABLISHED beyond that record.

**Disclosures.**
- No walled path was opened.
- One `git rev-parse --short=9` with two revisions failed ("Needed a single revision"). I re-ran each revision alone.
- I ran the maker's `r3-name-check.sh`. It contains only string tests: two of the window's lines, verbatim, and an echo.
- The scratch repositories under `<S>/5121/r3/statetest/` used a fictional `example.edu` committer.
- Scratch is under `<S>/5121/r3/`: `window-diff-mine.txt`, `statetest/`, `winstate.sh`, `winstate-*.out`, `pins.py`, `r8present.py`, `msg-filled.txt`, `check_landing.out`, `trailers.txt`, `name-check.out` and `draft.txt` (this report, as checked by main's guard: pii `[]`, 0 at-signs, no account-name path).

SAFE
