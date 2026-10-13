*Saved verbatim by the orchestrating hand from door 5120's round-4 SubagentHandback message (the banner door on AC-10's eighth cut, maker 5021's rounds 14 and 14b: SAFE, BLOCKING none, two advisories standing on the hand's word; this file is the report the window takes as its banner-door input; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:17 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5120, round 4: the banner door on AC-10's landing package (eighth cut, maker 5021 rounds 14 and 14b)

**This door's earlier rounds, each a file not on main, saved under `exchange/session-2026-10-11-claude/floors/`:**
- **Round 1** (`DOOR-AC10-banner-5120.md`) read the fifth cut and ended `REFUSED`. Its own heading (`:165`): "**B1. As cut, the package cannot land in the order the brief and the hand's record name, after MB-1. On that base three of its facts are false, and the window refuses there only by accident, after it has merged, resolved, carried and staged in the real landing clone.**"
- **Round 2** (`DOOR-AC10-banner-r2-5120.md`) read the sixth cut and ended `SAFE`.
- **Round 3** (`DOOR-AC10-banner-r3-5120.md`) read the seventh cut and ended `REFUSED`. Its own headings: "**B1. The order sentence asserts a landing that has not happened, and it counts R-1's landing short.**" (`:126`) and "**B2. Makers README line 30 retells door 5074's round-7 refusal in the maker's words beside the heading it copies, against the hand's rule of 04:13 and §4.7(3).**" (`:136`).
- This round reads the eighth cut. It is the report the window will take as `BANNER_DOOR`, `floors/DOOR-AC10-banner-r4-5120.md`.

**Run details:**
- **Model:** Opus 5.5 (`claude-opus-5-5`), as my harness states. I cannot see the run's effort level.
- **Clock** (`TZ=Asia/Kolkata date`): opened 05:10:48 IST, closed 05:15:02 IST, 2026-10-14.
- **Abbreviations:** `<H>` is the hand's worktree, `<W>` is AC-10's worktree, `<S>` is the session scratchpad, `<L>` = `<S>/5021/land`, `<F>` = `<H>/exchange/session-2026-10-11-claude/floors`.
- **Read-only.** I wrote nothing in `<H>`, `<W>`, `<L>` or `<L>/clone`. My scratch was `<S>/5120/r4/`, deleted at close (`rm -rf`, exit 0).
- **Nothing run that writes or reaches out:** no window run, no module, no web suite, no fetch. `gh` was used for two reads. I ran one `bash -n`. Every clone was read with `--no-optional-locks`, and no chain had a `cd`.
- **State at open and close:** `<W>` HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, `status --porcelain --ignored` 0. `<H>` porcelain 0. `<L>/clone` porcelain `--ignored` 0.
- **GitHub:** `gh api …/commits/main` gives `89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`, and `gh pr list --state open` gives length `0`.

## The bytes this report judges

Each sha256 was measured at 05:11 and again at 05:15. Each equals the coordinator's list and its row in `<L>/SUMS-ac10.txt` (`2b093274eaa287da…`, 54 lines). Each `filled/` copy equals its template.

| file | sha256 |
|---|---|
| `banner-ac10.txt` | `c2446d69949f1187ae92e02ccec94a676f5f52923d860a35ef49269ddd58cc9b` |
| `land-msg-ac10.txt` | `bddb4bf9fab67217f4eb12a4197a28a61eda2ef999eab14569a5ef34ddce8638` (74 lines) |
| `log-entry-landing-ac10.txt` | `5f61cd93547261f095bb0dc54b3cadfeeb11f68ea469c97f8d48cf55c10bc5c7` |
| `README-doors-ac10.md` | `697da6ff944808d580aab6af72a995343ceb1a09f95ef79396909a7be0d667b5` |
| `README-makers-ac10.md` | `643a3f84e2000da3b43ac2f98dab7598d94550b673e0744dcf9d5ebb32384f44` |
| `free-tree-window-ac10.sh` | `e3131b0762cc71bb0248233c91b6bef0419b492356561f959f0069ad4887fc0e` (311 lines) |
| `dryrun14/land-msg-ac10.filled-89416c7b7.txt` | `e7bc29436ce60c8bab1bff0593db7c10c949d81bd30549b7d4b5cd19123eb1b7` |
| resolver `r6/resolve_5021.py` | `84eeedcfaabfd557…` (unchanged) |

`<L>/round13b/` holds exactly the seventh-cut bytes I read in round 3 (`5558913b…`, `52451825…`, `90d09661…`, `acc4270b…`, `4736fe31…`, window `24cb1302…`).

## The charge, item by item

**(1) My round-3 B1 and B2, as cured.**
- **The word diff from 13b to 14** shows only what the round-14 report lists.
- **The order sentence** now reads the same in all four texts (paths in backticks in the three Markdown texts): "AC-10 lands after RULINGS-1 and before MB-1; R-1, whose payload is eleven records under exchange/ and no code, register, map or contract path, is held for the founder's word (the hand's batch item 13, exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1826, the hold at :1834, lines main's copy of that file predates)."
  - It is in the present tense and has no future clause.
  - The window header (`:7–11`) says the same.
  - Phrase counts across the five texts and the window: "lands when he gives it", "eleven files", "ledger path", "after R-1" and "records landing of" each occur 0 times. "whose payload is eleven records" occurs once in each of the four texts and in the window.
- **Each part of the sentence against the bytes:**
  - **The state file.** `<H>`'s state file has 1848 lines. `:1826` opens "- *(04:01 IST) **Added to his next batch — item 13, R-1's third refusal by the fresh door, a page under ruling 237.**". `:1834` opens "- *(04:25 IST) **R-1 IS HELD for the founder — item 13, amended a second time.**".
  - **No later line moves the hold.** `:1835–1848` mention R-1 only as "AC-10 (being re-cut for the R-1 hold)" and in the 04:46 and 04:56 entries about this door.
  - **Main's copy predates both lines.** `git show 89416c7b7:exchange/session-2026-10-11-claude/STATE-2026-10-11.md | wc -l` gives 427.
  - **The payload.** `git --no-optional-locks -C <S>/r1-5/clone6 diff --cached --name-status` (HEAD `89416c7b7`) gives `11 A`. None of the eleven is outside `exchange/`, and none matches code, `CHECKER_CHANGES`, `ARCHITECTURE_MAP`, `stranger_sources` or contract patterns.
- **The makers README line 30** now reads: "Door 5074's round 7 (`DOOR-AC10-a-r7-5074.md:171`) refused, in its own heading: “B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.”" That is the door, its path and its heading, and nothing else. "is what door" and "account of the origin check" each occur 0 times.
- **The hand's rule of 04:13 and §4.7(3), across all five texts.** The only words about a refusal beside a door's name are now:
  - headings, verbatim;
  - counts of refusing reports by name;
  - "Each refusal was cured in the next round, and the same door signed the cure";
  - cures named in the texts' own words (the banner's and the doors README's "cured in … third cut", the makers README `:12`);
  - the doors' own copied verdict lines;
  - round descriptors in the texts' own naming ("on the sixth cut", "on the seventh cut", which match each report's own first line).
- **Nothing left states a refusal's object or scope in other words.** Round 3 judged each of these compliant. The new banner-door sentences add only heads of this kind.

**(2) My round-3 A1, and the round-14b early refusal.**
- **The R-1 refusal** is at window `:141–142`, directly after the `## 32a` guard (`:140`): `[ -z "$(git ls-tree HEAD -- exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md)" ] || { echo "REFUSE: main already holds R-1's records (exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md): the texts say R-1 is held"; exit 1; }`.
  - Its form is exempt from `set -e`.
  - It is not conditional on `DRY_RUN`.
  - It runs before any write: the merge begins at `:184`.
  - At `89416c7b7` it passes. `git --no-optional-locks -C <L>/clone ls-tree --name-only HEAD exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md …` prints 0 lines.
  - Its control is `dryrun14/control-r1-held.txt`, 3 lines: the origin line, the push line, then that `REFUSE` string verbatim.
- **The 14b refusal** is at window `:79–81`: `! grep -qF -- "$BANNER_DOOR" "$BANNER" || { echo "REFUSE: the banner already names $BANNER_DOOR"; exit 1; }`.
  - It uses the `!` form, exempt from `set -e`. `-F` and `--` treat the path as fixed text.
  - It sits after the input's shape, existence and SAFE checks (`:76–78`), and before the pin checks, `cd "$D"` (`:104`) and any write.
  - `$BANNER` is set at `:34`. If the banner were missing, grep would exit 2, this line would pass, and the `test -f` loop at `:85` would refuse.
  - Its control is `dryrun14b/control-banner-input-r2.txt`, the whole output (1 line): `REFUSE: the banner already names exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md`. No origin line was printed, so it refused before `:104`.
  - Round 14's late refusal of the same input (`dryrun14/dry-run-89416c7b7-r2fill-refused.txt`) ended "AssertionError: one __BANNER_DOOR__, and its fill not already in the text", after "staged: 44 paths". The 14b line moves that refusal ahead of every write.
- **This round's input passes it.** The banner names `DOOR-AC10-banner-r4-5120.md` 0 times. It names the r1, r2 and r3 basenames once each.

**(3) My A2: the banner door named.**
- **The banner** (after "the banner door's report is `__BANNER_DOOR__`, a file not on main.") and **message line 45** (with `(:165)`, `(:126)` and `(:136)`) now name:
  - round one, by path, "a file not on main", refused "in its own heading";
  - round two, by path, "was SAFE on the sixth cut";
  - round three, by path, refused "on the seventh cut, in its own headings".
- **The advisories left are named:** "round two's A2 is taken by naming that round-one refusal here; round two's A3 and round three's A4, the package's date, are left by precedent; and round three's A3 is left, the copied verdict lines being the doors' own words".
- **A new bullet in the message's advisories list** says the same.
- **This matches my reports.**
  - Round 2's A2 asked for the round-1 refusal to be named, and its A3 was the date.
  - Round 3's A1 is the guard, taken in the window. Its A2 is this sentence. Its A3 is the verdict lines and its A4 the date.
  - Round 2's A1 is moot, its words being gone.
  - No unapplied finding goes unnamed (§4.8b).
- **Every quoted span against its source line.** My script read the bold span of each source line in `<F>`: banner r1 `:165`, banner r3 `:126` and `:136`, `DOOR-AC10-a-r7-5074.md:171` and `:5`, `DOOR-AC10-b-r2-5075.md:134`, `DOOR-AC10-a-5074.md:5` and `:137`. Every heading or verdict span in the five texts equals one of them, with or without its `B1.` label. There are 0 unmatched refusal-like spans.
  - Message: 28 spans, 9 matched.
  - Banner: 6 spans, 4 matched.
  - Entry: 1 span, 1 matched.
  - Doors README: 8 spans, 4 matched.
  - Makers README: 2 spans, 2 matched.
  - The other spans are the ones I verified in round 1.
- **The cited reports are not on main.** `git ls-tree -r --name-only 89416c7b7 -- exchange/session-2026-10-11-claude/floors/` prints 0 lines, and a grep for `DOOR-AC10-banner` over main's tree finds 0. So "a file not on main" is true of each.

**(4) Everything else.**
- **Pins.**
  - `PIN_BANNER` `c2446d69…`, `PIN_LOGENTRY` `5f61cd93…`, `PIN_MSG` `bddb4bf9…`, `PIN_README_DOORS` `697da6ff…` and `PIN_README_MAKERS` `643a3f84…` each equal their file. `PIN_RESOLVER` and `PIN_RULINGS13` are unchanged.
  - `diff round13b/free-tree-window-ac10.sh free-tree-window-ac10.sh` shows three changes: the header (`7,12c7,12`), the five pin lines (`36,40c36,40`), and the two added blocks (`78a79,81`, `137a141,142`). `CARRY_FIXED`, the `CITES` list and every other refusal string are byte-identical.
  - `bash -n` gives exit 0.
- **The message mapping.** The hand's filled copy names "This landing's base is main at 89416c7b7." once and holds 0 `__`. It maps back to `bddb4bf9fab67217…`, which is `PIN_MSG`.
- **The dry runs.**
  - `cmp round14/dryrun14/dry-run-89416c7b7.txt dryrun14b/dry-run-89416c7b7.txt` gives exit 0, at 168 lines.
  - Against round 13b's output, with the `+> ` banner lines left out, only these differ:
    - the two README `carried:` lines (`697da6ff944808d5`, `643a3f84e2000da3`);
    - the banner count ("87 lines + 1 blank");
    - "fix_plan: +88 -0", the inserted-bytes line and the two index lines;
    - the hunk header `@@ -18,0 +19,88 @@`;
    - the entry's line with the new order sentence.
  - Every other line is unchanged: origin and push, "17 cited lines", the 1/1/4 resolver lines and anchor 107, archmap, 16 "= tip's blob", 196,398 bytes, 110 over 130, 65 keys, 25 carried, "staged: 44 paths = 19 branch-side + 25", "after its line 1627", "residue: 46 lines" and the DRY RUN line.
  - The `:174` open-PR read passed with the real `gh`.
  - The dry run's banner input was a disclosed stand-in (`DOOR-AC10-a-r8-5074.md`, ends SAFE, named 0 times in the banner), which the window does not carry.
- **The controls**, each the window's own string:
  - round 13b's window: `REFUSE: the banner is not the pinned bytes`;
  - round 13b's message: `REFUSE: the message differs from the pinned bytes beyond its base sha`;
  - the `## 32a` base: `REFUSE: main already holds MB-1's register entries (## 32a): AC-10 lands before MB-1`;
  - the `659efeedd` base: `REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)`;
  - the R-1 control and the 14b input control, as above.
- **check_landing.** `PYTHONDONTWRITEBYTECODE=1 python3 -P <H>/evals/check_landing.py --message <the hand's filled copy>` gives exit `0` and prints "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — …". `<H>`'s checker, `pii.py` and the register test equal `89416c7b7`'s (`git diff --stat` empty).
- **Trailers.** `git interpret-trailers --parse`, unpiped into my scratch, gives exit 0 and three keys: `Landing-Basis`, `Claude-Session`, `Co-Authored-By`. The last blank line is 71 of 74. The session id equals my own attribution instruction (count 1).
- **The guard.**
  - message: `['email']` (one "@", the trailer's), and `[]` with it set aside;
  - banner wrapped with the r4 fill: `[]`, 0 "@";
  - entry: `[]`, 0 "@", 6 newlines, no placeholder;
  - doors README: `[]`, its one "@" being in the escaped regex;
  - makers README: `[]`.
- **The wrap for the r4 fill** (`exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r4-5120.md`):
  - 87 lines, longest 78, 6,428 bytes, sha256 `ea3f4697e898858a…`;
  - the fill appears once;
  - no line opens with a digit, a list marker, a heading, a quote or a fence.
- **The carry.**
  - All 23 `CARRY_FIXED` rows recompute from `<F>` with `sha_ok=True` and `last_ok=True`.
  - The guard is `net=[]` for all 23. Raw it is `['email']` only for door 5075 r7 and maker r7 (the trailer address).
  - The account-name counts are unchanged: 11 across the seven maker reports and 1 in door 5074 r1, as the makers README says.
  - The window still requires 25 carried files (`:223`).
- **The base guards for AC-10's turn**, read in `<L>/clone`:
  - HEAD `89416c7b7` on `main`; both remote URLs `https://github.com/librationhq/platform.git`;
  - `refs/remotes/origin/claude/ac10-crash-5021` = `dd03c699c…`, and the tip is a `commit`;
  - last migration `0129_the_hardener_names_its_catalogs.sql`;
  - 0 `## 33[ (]` or `## 32a` headings;
  - 0 entries for the R-1 closeout file, `evidence/doors/mb-1-2026-10-12`, and AC-10's two evidence directories;
  - the rulings file at `475970897b525c61…`;
  - 0 open PRs.
  - The window's 17 cites are unchanged, read at this commit in round 2.
- **Rules 36 and 241.** The new sentences cite no ruling and quote none of his words; every new span is this door's own heading.

## BLOCKING

**None.**

## Advisory

- **A1. The two choices this door left, now said in the texts, stand on the hand's word.**
  - The dates (`2026-10-13` in the banner head and the entry heading) rest on the precedents of `e397136c5` and #327.
  - The doors' copied verdict lines carry their own count ("on one blocking finding").
  - Both are named in the banner and the message as left. Neither makes the landing false.
- **A2. The doors README has no banner-door row.** That is the hand's decision, and the shape round 2 signed. The banner and the message carry this door's reports by path as files not on main.

## Could not verify

- **The real window run and the gate from `<L>/clone`.** I read the clone's state, remotes and refs, not a run.
- **The `:118` `ls-remote` read against GitHub at run time.** My `gh` read of main gives `89416c7b7` now.
- **Hold-close paraphrase inside the 23 carried records,** beyond my round-2 name scans. That is a disclosure door's reading.
- **CI, the records door and the merge.**
- **This report as the hand saves it.** I checked my text before handing it back: no email-shaped string, no home-directory path, no account name, and `DOOR-AC10-banner-r4-5120.md` is never written in a way that makes the banner name it.

SAFE
