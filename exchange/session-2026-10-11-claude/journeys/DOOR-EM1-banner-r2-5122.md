*Saved verbatim by the orchestrating hand from door 5122's round-2 SubagentHandback message (the banner door on EM-1's landing package after maker round 8: SAFE, no blocking item; this is the report the window carries as BANNER_DOOR; four advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:07 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: A1 (a disposition reason broader than door 5077's text) left as named under the precedent the door cites; A2 (a STATE-file guard for the six 'predates the item' sentences) left — the session's records landing is last in the queue and the hand confirms main's copy at the window, as it will for STAGING-1's guard; A3 precision left; A4 as named.*

# DOOR 5122, round 2: the banner door on EM-1's landing package (maker 5072's round 8), the report the window carries

## What I read, round by round, and what each round decided

This opening names what I read. I am Claude Opus 5.5 (`claude-opus-5-5`, as my harness states it), worker 5122, and I built none of what I judged. Both rounds were report-only:
- nothing was written in the hand's checkout (`<H>`) or in EM-1's worktree (`<W>`, branch `claude/em1-recut-5072`, frozen at `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2` at the open and close of both rounds);
- there was no fetch, pull or push and no `gh` write;
- I used no container and ran no platform module or window.

Clocks are IST, read with `date`. `<S>` is the session scratchpad, `<L>` = `<S>/5072/land`, and `<J>` = `<H>/exchange/session-2026-10-11-claude/journeys`.

**Round 1** ran 02:22:21–02:38:47 on 2026-10-14, on maker 5072's round-7 package.
- **What I read:** the window (`5935e2f1…`, 339 lines) and the resolver whole; the message, banner, entry, both READMEs and the register note; the maker's round-6 and round-7 reports; doors 5079 and 5077 round 5; the twelve round 1–4 door reports by their verdict, blocking and advisory lines; the code at `dc0adf8ee`; and the 14 cites on main at `89416c7b7`.
- **The verdict:** REFUSED on two sentences. The report is carried here as history, `DOOR-EM1-banner-5122.md`, sha16 `2477389fb3f458eb`.
  - **B1:** the second correction's push time, "21:44 IST", in the banner, message line 42 and the note's line 14. The remote-tracking reflog gives `21:45:11 +0530`, GitHub's activity record gives `16:15:10Z`, and door 5079's carried round-5 A2 says the same.
  - **B2:** message line 50's "No module was run on the merged state before the gate.". The two carried round-5 door reports record runs on the stand-in's merged state.
  - **Advisories:** A1 to A12.

**Round 2** ran 02:59:24–03:05:06 on maker 5072's round-8 package. I read:
- the round-8 report whole (`<J>/M-EM1-5072-round8-report.md`) and the maker's saved diff;
- the window whole (`f67670523c823cba`, 335 lines);
- word diffs of round 7 against round 8 (`<L>/round7/`) for the message, banner, entry, note and READMEs;
- the round-6 note the round-5 doors read (`<S>/5072/land-r6/`, `e9028dbb…`) against the note that lands;
- `<L>/dryrun/` (dry run (b), the real run into a throwaway, dry run (a) and the controls);
- `SUMS-em1.txt`;
- door 5121's STAGING-1 round-2 A1, for a precedent.

My writes were only under `<S>/5122/r2/`.

**Slip, disclosed:** one shell call began `cd /tmp` before a Python read of the six texts with absolute paths. It wrote nothing and changed nothing, but it breaks the no-`cd`-in-a-chain rule.

## The charge, item by item

**(1) B1, cured.**
- "21:45 IST" now stands at all three places: the banner (my wrap's line 64), message line 42 and the note's line 14. No package text still gives 21:44, except the doors README's account of the refusal (`:39`, "21:44 IST, where the remote-tracking reflog and GitHub's record give 21:45"), which is true.
- The maker's pasted reflog line is the line I read in round 1 (`dc0adf8ee`, `21:45:11 +0530`, update by push). GitHub's activity record gives the same minute.
- **The makers README's new sentence (`:38`)** says the round-5 report's first line, the hand's saving note, gives the push of `fcbbc7b9f` at 19:27, and the reflog records it at 19:28:11 IST.
  - It is true: the carried `M-EM1-5072-round5-report.md:1` says "at 19:27"; the reflog says `fcbbc7b9f … 19:28:11 +0530`; and GitHub's activity record gives `13:58:11Z`, which is 19:28:11 IST.
  - It is sufficient. A script scan of the seven maker reports and the five round-4/5 door reports for 19:2x and 21:4x near "push" or "remote" finds no other push time, apart from door 5079's round-5 quote of the 21:44 it corrected.

**(2) B2, cured.** Message line 53 now reads that in round 5 doors 5079 and 5077 ran journey 1, `test_human_act_actor`, `test_stranger`, `test_console_route_guard`, `test_console_panel_sentences`, `archmap --check` and the web suite (382) on the stand-in's merged state, all green, and that nothing has run on this landing's own base before the gate. Name by name:
- `DOOR-EM1-a-r5-5079.md:69`–`:83` records journey 1, `test_human_act_actor`, `test_stranger`, `test_console_route_guard`, `test_console_panel_sentences` and `Tests 382 passed (382)`.
- `DOOR-EM1-b-r5-5077.md:77`–`:90` records `test_console_panel_sentences`, `test_stranger`, journey 1 and `archmap --check`.
- Every name the sentence lists is in at least one report, and every report run is "OK" or exit 0. Both ran on exports of the stand-in `e7cbf35a3` merged with `dc0adf8ee`. The window runs no suite (`:292`), so the second clause is true.

**(3) A1, taken.**
- **The four new rows match `<H>`:**
  - `DOOR-EM1-a-r5-5079.md` `9029326d13bf2d55`, last line `SAFE`;
  - `DOOR-EM1-b-r5-5077.md` `1a42f5c560351ee0`, `SAFE`;
  - `DOOR-EM1-banner-5122.md` `2477389fb3f458eb`, `REFUSED`;
  - `M-EM1-5072-round7-report.md` `d113fbf4e9ef01e1`, `-`.
  - These are `CARRY_FIXED` rows `:66`–`:68` and `:75`, and all four names are in `FIXED_NAMES` (`:76`).
  - The body of my saved round-1 report (from line 3) is byte-equal to the text I handed back (`diff` exit 0).
- **The inputs are gone.** `:82` requires only `BANNER_DOOR`, and the round-7 input checks and copies are removed (the maker's diff, which I reproduced).
- **The message replay maps back only `__BASE_SHA__`** (`:125`–`:133`). The template's only placeholder is `__BASE_SHA__` (once). My copy, filled with `89416c7b7`, equals the package's `filled/land-msg-em1.main-89416c7b7.txt`, names the base sentence once, leaves no placeholder, and maps back to `PIN_MSG` `83120fab…`.
- **The per-row last-line pin** (`:112`–`:115`) replaces the blanket check. The Python loop now prints `ends …` and no longer refuses on it (`:288`–`:290`). The run-time report is held to `SAFE` at `:106` and to `cmp` at `:230`, so nothing is left unchecked.
- **Controls:** `control-refused-pinned-safe.txt` reads `REFUSE: exchange/session-2026-10-11-claude/journeys/DOOR-EM1-banner-5122.md does not end SAFE`, which is `:114`'s string. `control-refusal-as-input.txt` reads `:106`'s string for the carried refusal given as the input.

**(4) A12, taken.**
- **Message line 35** quotes "DOOR 5122: the banner door on EM-1's landing package (maker 5072, round 7)". `sed -n 3p` of my saved report gives the same heading after its `# `.
  - It says the report ends REFUSED on two sentences (the push's time and the runs before the gate), which is true.
  - It says it is carried as history.
  - It says maker 5072's round 8 cured both, which this report confirms in (1) and (2).
- **The doors README** gains "**The refusals, as history.**" (`:33`–`:39`). Its row is `DOOR-EM1-banner-5122.md` | banner door 5122, round 1 | the landing texts of maker 5072's round 7 | REFUSED | `2477389fb3f458eb`, all true. Its paragraph names both sentences correctly.
- **The banner** (my wrap's lines 55–59) names the first report as refused and carried as history, and names this report as the one that signed.
- **The entry's** "the banner door's, its refusal among them, are carried" is true.
- **Message line 40 and makers README `:14`** say the round-8 report is not carried and where it is. `<J>/M-EM1-5072-round8-report.md` exists.

**(5) The other advisories, taken.**
- **A2.** The doors README's new bullet (`:46`) says the round-5 doors read `e9028dbb…` and that `8fd3cbfe…` lands. My word diff of the two notes shows exactly the README's list: "EM-1's", "32a–32c", 36→37, rounds named, 35)→36), 21:44→21:45, and the two "main's copy … predates the item" clauses. It is words only, outside the three pinned files.
- **A3.** Message lines 48–50 add three bullets.
  - Door 5079's round-5 A1–A4 and door 5077's round-5 A1–A2 match those reports' advisory lists (`DOOR-EM1-a-r5-5079.md:121`–`:138`, `DOOR-EM1-b-r5-5077.md:121`–`:123`).
  - My A1–A12 are all accounted for: A1, A2, A3, A4, A6, A8, A11 and A12 are taken, which (1)–(5) confirm; A5, A7, A9 and A10 are left as named. A7 is the founder's batch item 11, at `STATE-2026-10-11.md:1802` in `<H>`.
  - The 5077 A1 bullet's reason has one claim the door's text denies (A1 below).
- **A4.** Every bare "32a, 32b and 32c" now reads "EM-1's entries 32a–32c (provisional)" or similar: message `:13`, the note's heading, banner, entry and makers README `:6`. The remaining "(32a)", "(32b)" and "(32c)" (message `:14`–`:16`) are sub-bullets under that line, and the note's "EM-1 (32b)" is named. The window's register check (`:271`) still requires the branch's addition byte for byte, so the branch's headings are untouched.
- **A6.** The parenthetical is gone from message line 37 and doors README `:12`; both now name `exchange/session-2026-10-11-claude/journeys/`.
- **A8.** "main's copy of that file predates the item" stands at message `:7` and `:42`, banner (my wrap's lines 25–26 and 66), and note `:14` and `:15`.
  - It is true today: main's `STATE-2026-10-11.md` at `89416c7b7` is 427 lines with 0 matches for PANEL-SITTING-1, and the ruling-241 item is `<H>`'s `:1715`.
  - Main's tip read through `gh api …/commits/main` at 03:0x IST is still `89416c7b7`, and `gh pr list` is empty. See A2 below.
- **A11.** The banner now reads "ordinary door 5079, door 5077 (rulings 64(b), 89, 235 and 123) and design door 5078 (ruling 147)". I wrapped it by the window's rule (`:298`, `:309`) with my fill `evidence/doors/em1-2026-10-13/DOOR-EM1-banner-r2-5122.md`:
  - 68 lines, the longest 78, `bad []`, no at-sign, guard `[]`, 4,929 bytes with the closing blank line;
  - byte-equal to the package's `filled/banner-em1.wrapped.banner-door.md`. With each line `+`-prefixed it hashes `33eeb630b2a2e71d`, dry run (b)'s inserted-bytes figure;
  - no line opens with a digit, a list marker, `#` or `>`. The other openers are `**`, `— ` and backticks.

**(6) The re-pins, the runs, the controls.**
- **The shas.** `SUMS-em1.txt` has 44 sha rows (50 lines with the 6 headings). I recomputed 41 from the files, and all 41 match: 11 package files, the 22 fixed records, the rulings file and the 7 `filled/` copies. The other 3 are the resolver's stand-in outputs, unchanged since round 6.
- **The window.** `PIN_*` lines `:38`–`:49` equal SUMS, and the window differs from the template only in its ten pin lines.
- **The maker's saved diff** lacks one hunk I reproduce: the template's `PIN_MSG` comment, "with its one placeholder, __BASE_SHA__". The maker discloses it in its report's §2 as a later correction. Every other hunk is equal.
- **Dry run (b)** (`dryrun-b.txt`) prints the code's lines in order:
  - the three pinned outputs unchanged;
  - 25 `carried:` lines, with `DOOR-EM1-banner-5122.md  2477389fb3f458eb  pii []  ends REFUSED`;
  - `staged: 53 paths = 28 branch-side + 25 carried records` (`:291`);
  - `fix_plan: +69 -0   log: +6 -0`;
  - `residue: 55 lines` (`:328`);
  - the entry's inserted bytes `ff7242a997f84513`, which equal my `+`-prefixed hash of the pinned entry.
- **The real run into a throwaway** of main `89416c7b7` prints only `:157`'s refusal (MB-1's `## 32a (provisional, MB-1 (i))`). A real run echoes nothing before `:157` (`:91`, `:98` and `:141` print only under `DRY_RUN`), so every check before it passed under `set -e`, in code order: `:79`–`:82`, `:86`–`:101`, `:103`–`:115`, `:117`–`:134`, `:136`–`:138`, `:143`, `:146`–`:152`.
- **The seven controls**, each verbatim to its line:
  - pin-off message, `:133` "…beyond its one fill";
  - tampered row, `:113`;
  - REFUSED row pinned SAFE, `:114`;
  - refusal as the input, `:106`;
  - not-SAFE input, `:106`;
  - wrong sha, `:87`;
  - dry run (a), `:157`.
- **The mirror controls** are round 7's files; `:88`–`:101` are unchanged.
- **The message.** `check_landing.py --message` on my filled copy exits `0`; `<H>`'s `check_landing.py`, `pii.py` and `test_fictional_register.py` equal main's. `git interpret-trailers --parse` gives `Landing-Basis`, `Claude-Session` and `Co-Authored-By`; the message has 59 lines and its last blank line is 56. The guard gives `['email']` from the trailer alone and `[]` net.
- **The other texts.** The guard gives `[]` for the banner, the entry, the note, the filled doors README and the makers README. Neither README has a placeholder left (the doors README's two `__BANNER_*__` occur once each). The entry has 6 newlines, opens `\n## `, and has no at-sign.
- **The four new rows** give raw `[]` and net `[]`, with 0 digest-shaped lines.

**(7) Unchanged.** Word diffs of every text against round 7 show only the changes the round-8 report lists. Every unchanged sentence keeps my round-1 reading, which I give once here. The 14 `CITES` are unchanged in the window. Main is still `89416c7b7`, where I read each cite's opening in round 1, so rule 36 holds.

**(8) The maker's disclosure 2** (message `:48`, 'these texts name EM-1's "EM-1's entries 32a–32c (provisional)"'). It is true but awkward. It is not an advisory: re-wording it moves `PIN_MSG` and needs another door read for no gain in truth.

## BLOCKING

**None.**

## Advisory

- **A1. Message line 49's reason for leaving door 5077's round-5 A1 says "the note gives the why and the revert". The door's own text says the note does not carry the why.**
  - `DOOR-EM1-b-r5-5077.md:103`–`:107` lists under "What 32b carried that the note does not" the "why" (`check_source` refuses any replay over a bound file whose bytes differ) and a stepwise revert.
  - The revert half is consistent with the door's "What it has: … the revert" (`:98`). The why half is the hand's reading: the note's item 4 shows the REFUSED line, which the door read and still counted the why as missing.
  - Precedent grades a disposition word broader than the door's text as advisory: door 5120's AC-10 round-1 A6.
  - A cure, if taken: "is left: the note gives the refusal line and the revert, and the window refuses any other bytes of journey 1". It moves `PIN_MSG` and needs a re-read.
- **A2. Six sentences say "main's copy of that file predates the item", and nothing in the window keeps that true at EM-1's base.**
  - If any landing before EM-1 carries `<H>`'s `STATE-2026-10-11.md` to main, they become false in the commit.
  - Door 5121's STAGING-1 round-2 A1 named the same class and gave a two-line guard, which the hand took for STAGING-1. Here that would be reading `git show HEAD:exchange/session-2026-10-11-claude/STATE-2026-10-11.md` whole and refusing if it holds `PANEL-SITTING-1`.
  - Otherwise the hand confirms it at the window. The queue puts the session's records landing last (`STATE-2026-10-11.md:1754`).
- **A3. "refused these texts" (banner) and "Its first reading refused them" (message `:35`) mean the round-7 cut of these texts.** The doors README says so exactly ("its refusal of round 7's texts"). It is a matter of precision only.
- **A4. Round 1's A5, A7, A9 and A10 stay left, as named in message `:50`.**
  - A7: the carried maker reports, rounds 1–7, still hold the machine account's name in a path. The guard gives `[]` for it, and it is the founder's batch item 11.
  - A10: the 37 reading's order is held transitively by the appeals' window, not by this one.

## Could not verify

- **The real base.** Main after the appeals does not exist yet. The five-file conflict, its hunk shape, the nine both-sided files and the three pinned outputs there are reasoned from the stand-in, as in round 1. MB-1's re-made package (maker 5092 round 14) and the appeals' round-14 package are not final, and either could change the register, the map or the contract. The window refuses in that case.
- **Runs.** I ran no module, window or dry run. The dry runs, the throwaway real run and the controls are the maker's outputs, read against the code.
- **The founder's word on the numbering** (batch item 9) and on item 11.
- **This report as the hand saves it**, and its sha16 for the doors README's `__BANNER_SHA16__`. Before handing it back I checked the text with main's guard (`[]`), for at-signs (0), for digest-shaped lines (0), for home-directory paths (0) and for the account name (0). It ends with the one word below.

SAFE
