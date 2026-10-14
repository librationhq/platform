*Saved verbatim by the orchestrating hand from door 5120's round-2 SubagentHandback message (the banner door on AC-10's landing package, sixth cut: SAFE, no blocking item, three advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:19 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: A1 (an 'after R-1' guard) is taken as a one-line window addition only if the maker can add it without moving the doored texts, else left and the records door reads the order; A2 is left (the round-1 refusal is named in the hand's records and its report lands with the records landing); A3 is left (precedent).*

# DOOR 5120, round 2: the banner door on AC-10's landing package (sixth cut)

- **Model:** Opus 5.5 (`claude-opus-5-5`), as my harness states. I cannot see the run's effort level.
- **Clock** (`TZ=Asia/Kolkata date`): opened 02:09:43 IST, closed 02:16:36 IST, 2026-10-14.
- **Abbreviations:** `<H>` is the hand's worktree, `<W>` is AC-10's worktree, `<S>` is the session scratchpad, `<L>` = `<S>/5021/land`, `<F>` = `<H>/exchange/session-2026-10-11-claude/floors`.
- **What I wrote:** report-only, and only scratch files under `<S>/5120/r2/` (`window-numbered.txt`, `branch19.txt`, `carrycheck.py`, `wallscan.py`, `textcheck.py`, `msg-89416.txt`, `check_landing.out`, `banner-wrapped-r2.txt`). I did not run the window. There was no fetch, pull or push. I used `gh` for reads only: `api …/commits/main` and `pr list`. No containers, and no `cd` in any chain.
- **State at open and close:** `<W>` HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, `status --porcelain --ignored` 0. `<H>` porcelain 0.
- **Checks run from `<H>`:** `check_landing.py` and the person-data guard. Their files equal main's: `git -C <H> diff --stat 89416c7b7 -- evals/check_landing.py packages/spine/pii.py packages/spine/tests/test_fictional_register.py` printed nothing.
- **GitHub at 02:1x IST:** main is `89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee` (#329, RULINGS-1). `pr list --state open` gives length `0`.
- **Walls:** I opened no walled path. My one scan of the carried records printed only walled *names*, the exclusion pathspecs and disclosures inside the reports themselves.

## The bytes this report judges (sha256, measured at 02:10 and again at 02:16; each equals the coordinator's table)

| file | sha256 |
|---|---|
| message (`land-msg-ac10.txt` = `filled/land-msg-ac10.filled.txt`) | `32d66b276d81938887f6329883a430dfb3a0dc0c9ed958b9ca806f672889c006` |
| banner (`banner-ac10.txt` = `filled/banner-ac10.filled.txt`) | `e4d2bf9a18709323a9a9868107dcd28dff8b6c4d68165cfc9b9809e879ab18c7` |
| entry `log-entry-landing-ac10.txt` | `a6539d479b3e8154e90daa388cceef2d77c58f878582c2be030498add48eccaa` |
| doors README (template = filled) | `8a6ffb2f934ec5c3fd93d28c25fb3ce3ef5cad280ac7ccf966d94db5cad5381b` |
| makers README (template = filled) | `8f8c9af25afe2d91e5e663655fd2b7217c4966a74a66431a3a8c7f8f721388f6` |
| window `free-tree-window-ac10.sh` | `39f21759ad99debecfe1a704ec725db2134d8f4724d08a7f8544c184bca77dc0` |
| resolver `r6/resolve_5021.py` | `84eeedcfaabfd557ed1170f553b5b9fcd20414d02c8772c00bc37b62ede0ba47` (unchanged) |

The templates and `land/filled/` are byte-equal: the shas pair up. `__BASE_SHA__` (message) and `__BANNER_DOOR__` (banner) are the only placeholders left.

## The charge, item by item

**(1) My B1, as cured.**
- **The order.**
  - The hand's queue is "#329 merge → R-1 → AC-10 (33) → STAGING-1 (34) → MB-1 (35a–e) → …" (`<H>/exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1754`). Its 22:13 section starts at `:1723`, and item 9 is at `:1729`: branch headings stay as written, and the landing number is a reading in the texts.
  - MB-1's branch keeps `## 32a (provisional, MB-1 (i))`, so the guard's literal is the one MB-1 will land.
- **R-1 adds nothing AC-10 touches.**
  - `git -C <S>/r1-5/clone diff --cached --name-only` (clone HEAD `89416c7b7`, on `main`) lists eleven paths, every one under `exchange/`. The list is six `exchange/CODEX-*` records, four Q92/Q93/Q94 and founder-release JSON files, and `exchange/session-2026-10-11-claude/DOOR-R1-closeout-records-disclosure.redacted.md`.
  - Its porcelain is exactly those eleven `A` lines: no `M` of `fix_plan.md` or the log.
  - None is a code, register, map, contract or `evidence/` path.
- **The facts on main now.**
  - `git -C <H> diff --name-status 659efeedd 89416c7b7` lists the RULINGS-1 evidence directory (3 files), `exchange/RULINGS_2026-10-13.md`, `fix_plan.md` and `session/HANDOFF_LOG.md`.
  - `git diff --quiet 659efeedd 89416c7b7 -- exchange/CHECKER_CHANGES.md ARCHITECTURE_MAP.md packages/spine/tests/test_migrations.py tools/stranger_sources.json` exits 0.
  - Main's changes since `a2eed0dfb`, intersected with AC-10's 19 paths, are exactly `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md` and `packages/spine/tests/test_migrations.py`.
  - At `89416c7b7`, the last migration is `0129_the_hardener_names_its_catalogs.sql`. The newest register heading is `## 32 (provisional)` at `:727`, with no `## 33` and no `## 32a`. Neither `evidence/doors/mb-1-*` nor `ac10-*` exists.
  - So "three files changed on both sides", "every other branch-side file carries the tip's blob", "the register entry is 33, because HARDENER-1 holds 0129 and 32 on main" and the 1/1/4 merge shape all hold on main, and on main after R-1.
  - The stand-in dry run (`0c39ea2ea` = `659efeedd` + the rulings file) has the same three shared files, so its merge is this merge.
- **The guard.**
  - `:134` refuses a register holding `^## 32a`, with "AC-10 lands before MB-1". `:135` refuses `evidence/doors/mb-1-2026-10-12`.
  - Both read HEAD after `:132`'s whole-read of the register. The same `! grep … || {…}` and `[ -z … ] || {…}` forms are exempt from `set -e`.
  - The open-PR read moved to `:166`. It now sits after every base check (`:100–165`) and before the first write (`:168`).
  - Behind both guards, a MB-1-first base would still be refused at `:208`, because MB-1 moves journey 1's digest in `tools/stranger_sources.json`. The order is held twice.
- **"after MB-1" is gone.** `grep -c -i 'after MB-1'` gives 0 in all six package files. "before MB-1" appears once in each of the message, banner, entry and doors README, and 4 times in the window's comments and refusals.

**(2) My round-1 advisories, against the bytes and `<H>`.**
- **A1, the session trailer.** Message line 72 is `Claude-Session: https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3`. That equals my own attribution instruction (`grep -c` = 1 on the filled copy).
- **A4, every record pinned, inputs gone.**
  - `CARRY_FIXED` (`:44–66`) holds 23 rows. My script recomputed each sha256 from `<F>`: all 23 `sha_ok=True`, and all 23 last lines as pinned. The three `REFUSED` are 5074 r1, 5075 r2 and 5074 r7; the other door reports end `SAFE`; the maker rows are `-`.
  - The inputs are `EXPECT_BASE`, `LANDMSG` and `BANNER_DOOR` only (`:68–75`).
  - The message pin maps back only the base (`:89–97`). The banner fills only `__BANNER_DOOR__` (`:273–275`).
  - The READMEs are copied as pinned and `cmp`'d (`:191`, `:193`).
  - My replay: the message filled with `89416c7b7` maps back to `32d66b276d81…` (= `PIN_MSG`), with the base sentence once.
- **A3, the carried set.**
  - 16 door reports (rounds 1–8, both doors, 8b) + README, and maker rounds 3–9 + README, make 25. `:215` refuses any other count; the staged set is 19 + 25 (`:216–218`).
  - **Person-data on all 23:** `raw=[]` except `DOOR-AC10-b-r7-5075.md` and `M-AC10-5021-round7-report.md` (`['email']`, the one trailer address, count 1 each). `net=[]` for all 23. Both READMEs give `[]` raw. The doors README's one "@" is inside the escaped origin regex.
  - **Walled names:** my scan finds only the doors' own exclusion pathspecs (`':!sheets' …`), walled-name counts of 0, door 5075 round 7's slip disclosure (names only, `:8`, `:10`) and the founder-lane *provenance* lines (5075 r1 `:202`, `:214`; 5074 r7 `:196`; M8 `:91–93`).
  - The one floor phrase 5075 r1 quotes ("100 concurrent CMMS search/create races…") is on main in `MERGED_FLOORS_PROPOSAL.md:62`.
  - Vault hold-close names (`2_Internal`, `5_Axis`, `2_Business`, `3_Data_Governance`, `Libration Docs`, `vault`): 0 in all 23.
  - No continuation-command or quoted founder words ("his words", "his command" and similar): 0. The one hit, 5075 r1 `:121` "His digest: owed after landing", is not a quotation.
  - **The READMEs, row by row.**
    - The doors README's 16 rows match `<F>` in sha16 and last line.
    - The deltas match each report's opening: 5074 r1 tip `09c46cbf5` and `a2eed0dfb..09c46cbf5`; r2–r5 `09c46cbf5..e4717859e`, `e4717859e..b53f41209`, `b53f41209..f2ae64dbd`, `f2ae64dbd..b999170f4`.
    - Door 5075's rulings per round match its own line 3: r1 "bypass and ruling-123", r2 "(ruling 64(b)) and the ruling-123", r3 "64(b)/89 and 123", r4–r8 "64(b)/89/235 and 123".
    - "Each refusal was cured in the next round, and the same door signed the cure" holds: 5074 r2 `:5` "My round-1 blocking finding (B1, the double resend) is cured…"; 5075 r3 `:5` "Last round's blocking finding (B1) is cured…"; 5074 r8 `:5`. The three quoted refusals are verbatim, at 5074 r1 `:5`/`:137`, 5075 r2 `:134` and 5074 r7 `:171`.
    - The makers README's rows match `<F>`: M3 `d783737dfc0edbe7` ends `b53f41209…`; M4 `50574a1aae5b0424` ends `f2ae64dbd…`; M5 `3632c7204fc35ca6` ends `b999170f4…`; M6–M9 are as in round 1.
    - Rounds 1–2 and 10–12 are named as not carried, and those files exist in `<F>`.
- **A5, the account-name paragraph.**
  - Counted by script, never printed: M3 2, M4 2, M5 1, M6 2, M7 2, M8 1, M9 1, which is 11. Door 5074 r1 has 1 (`:130`, the scratchpad's encoded path). Every other door report has 0.
  - The occurrences are home-directory paths to `<W>` (e.g. `M3:3`, `:117`) or the encoded scratchpad path. So "eleven in all", "one or two occurrences in each" and "Door 5074's round-1 report … carries it once, in a path" are true.
  - "288 files under `evidence/` at `659efeedd`" is my round-1 count.
  - "RULINGS-1's README did not say so" is true: at `89416c7b7`, that README has 0 matches for account, home-directory or home directory, while its carried r4 holds the class once.
- **A6.** The message's line 55 now reads "its A-r6-3 (dated sentences re-keyed in place in some of this unit's files and kept in others, which the door calls legal and uneven) is left as named, and its A-r6-4 is HARDENER-1's". That matches `DOOR-AC10-a-r6-5074.md:137–142`.
- **A2.**
  - Message line 65 now credits the split to "both doors' round-6 reports …, DOOR-AC10-a-r6-5074.md:109 and DOOR-AC10-b-r6-5075.md:90". Both lines carry 400/301/151/148.
  - The banner's "in the maker's runs and in each door's runs of rounds five and six" now rests on carried files only: M3:83, M4:61 and M7:77; 5074 r5 `:133`, 5075 r5 `:106`; 5074 r6 `:109`, 5075 r6 `:90`.

**(3) The rest of round 1, re-run where the bytes moved.**
- **What moved.** A word diff of `<L>/round11/*` (the exact bytes I read in round 1: `b2006431…`, `37dca1b5…`, `828c1562…`) against round 12 shows only the changes the round-12 report lists, and every changed sentence is checked above.
  - **The message:** the order sentence, "Every report of rounds 1 to 8 is carried … as its re-issue 8b", the banner-door sentence ("That report and door 5075's original round 8 stay in the hand's records, files not on main", both true), the records list ("all sixteen …", "maker 5021's reports of rounds 3 to 9", "Three reports refused …: door 5074's rounds 1 and 7, and door 5075's round 2", "these twenty-five"), A6, A2 and the trailer.
  - **The banner:** "Every door report of rounds one to eight is carried …, the three refusals as history, beside maker 5021's reports of rounds three to nine", and "AC-10 lands after R-1 and before MB-1, and this landing is main at …".
  - **The entry:** the same three changes.
  - Every unchanged sentence keeps my round-1 reading.
- **The message.**
  - `PYTHONDONTWRITEBYTECODE=1 python3 -P <H>/evals/check_landing.py --message <S>/5120/r2/msg-89416.txt` exits `0`. It prints "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — …".
  - `git interpret-trailers --parse` gives `Landing-Basis`, `Claude-Session` and `Co-Authored-By`. The last blank line is 70 of 73.
  - Person-data gives `['email']` (one "@", the trailer's) and `[]` with it set aside.
  - "The commit carries the 19 branch-side paths, these twenty-five, fix_plan.md and session/HANDOFF_LOG.md" matches `:216–218` and `:294–295` (staged 44, residue 46).
- **The banner, wrapped by the window's rule (`:267`, `:277`)** with my round-2 path `exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md` as the fill.
  - 65 lines, the longest 78, `bad []`, 0 "@", person-data `[]`.
  - 4,859 bytes with the blank line, sha256 `8910b2a8c2f60842b7f84bbd51949e4011c32479146b48f2474e8011e5f3b6a9`. The fill appears once.
  - An `-r2b-` fill also gives 65 lines, longest 78, 0 bad.
- **The entry.** 6 newlines, 0 "@", person-data `[]`, no placeholder. It contains "both signed round 8 at `dd03c699c`".
- **The window, whole** (303 lines; the r11-to-r12 diff with the pin rows excluded is exactly the report's list).
  - The removed input checks went with their inputs. The new refusals are `:134`, `:135` and `:215` (25). The PR read moved to `:166`. The `:88` placeholder grep now covers both READMEs.
  - The rest is unchanged from my round-1 reading: anchored fetch and push checks `:102–117`, rulings pin `:138`, 17 cites `:139–164`, merge `:176–181` with 1/1/4, resolver `:182`, archmap `:183–185`, `merge --quit` `:186–187`, verification `:195–260`, insertion-only and append-only `:264–290`, read-back `:291–296`, dry-run exit `:297–301`.
  - `DRY_RUN=1` still writes only in the temporary clone (`:168–170`, `:175`).
  - The window resolves `gh` from PATH and names no stand-in. My grep for "standin" matched only "standing authorities" at `:147`.
- **The `## 32a` control** (`<L>/dryrun12/control-32a.txt`) prints the origin and push lines, then `REFUSE: main already holds MB-1's register entries (## 32a): AC-10 lands before MB-1`, which is `:134`'s string, reached before `:166`.
- **The other controls:** the banner door not SAFE refuses at `:75`; the push URL to a mirror and `pushInsteadOf` refuse at `:116`; the wrong SHA refuses at `:101`. Each is verbatim.
- **The dry runs (`<L>/dryrun12/`).**
  - `dry-run-b-0c39ea2ea.txt`, with the real `gh` at #329's hour, prints `:105`, `:114`, `:163`, then `REFUSE: a PR is open` (`:166`).
  - `dry-run-b-0c39ea2ea-gh-standin.txt` prints, in code order:
    - the origin, push and rule-36 lines;
    - the resolver's hunk lines, with `anchor: … 107,` and hunk 4 at 5/12→14;
    - archmap, then 16 "= tip's blob" lines (`:210`);
    - `:229` (196,398-byte prefix, 246 lines, 58,751 bytes), `:241` (110 over 130), `:250`;
    - 25 `carried:` lines whose sha16 equal my recomputation and both READMEs' pins (`8a6ffb2f934ec5c3`, `8f8c9af25afe2d91`), each door report's `ends` matching its pin;
    - `:260` "44 paths = 19 + 25", `:288–289`, `:292` "+66 -0 / +6 -0", `:296` "46 lines", `:298`, the `-U0` diff and `:300`.
  - The open-PR read was answered by the maker's disclosed stand-in. With no PR open now, the real `gh` would give the same `0`.

**(4) The 17 cites, read at `89416c7b7`** (`git -C <H> show "89416c7b7:<file>" | sed -n "<n>p"`).
- The rulings file there hashes to `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`, the pin.
- Each cited line opens as the window's `CITES` says:
  - `10-11:33` "**Ruling 242 — …"; `MERGED_FLOORS_PROPOSAL.md:62` "| **AC-10** | …";
  - `10-13:21` "**265 — …"; `10-13:51` "**276 — …"; `09-12:262` "## 13. …";
  - `10-13:7` "**259 — The ten standing authorities, granted.**"; `09-30:468` "**Ruling 200 — …";
  - `09-24:390` "## 71 · …"; `09-30:69` "## 131 · …"; `09-30:174` "## 147 · …"; `09-24:425` "## 72 · …";
  - `09-24:78` "## 64 · …"; `09-24:989` "## 89 · …"; `09-30:15` "## 123 · …"; `10-11:5` "**Ruling 235 — …";
  - `STANDING_AUTHORITY.md:143` "**36 · …" and `:158` "**38 · …".
- All 17 are on main, so the message's "every one on main at this landing's base" and the basis's "on main at sha256 475970897b525c61…" are now true. Rule 36 holds.
- Ruling 241: the double-quoted spans of the five texts are the ones I listed in round 1, plus none new. The new sentences quote nothing.

## BLOCKING

**None.**

## Advisory

- **A1. The "after R-1" half of the order sentence has no refusal in the window.**
  - The banner, message, entry and doors README all say "AC-10 lands after R-1 and before MB-1". `:134–135` guard only "before MB-1".
  - A base without R-1 passes every refusal, and the sentence would then land false. Today that requires the hand to leave its own queue.
  - The records door's §4.7(3) read at the PR is the second check.
  - A one-line guard would bind it: refuse unless one of R-1's eleven paths (e.g. `exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md`) is in `git ls-tree HEAD`.
  - On the MB-1 side, `:135`'s directory name is the one MB-1's round-4 package used. If MB-1's re-staging renames it, `:134` (the heading the hand's item 9 keeps) and `:208` (journey 1's digest) still refuse.
- **A2. The texts do not record that this banner door refused the fifth cut.**
  - The round-1 report is at `<F>/DOOR-AC10-banner-5120.md`. It is not carried and not named.
  - The order sentence exists because of its B1. One clause naming it, as a file not on main, would make the record whole.
  - None of my round-1 advisories was left unapplied, so §4.8b's "say which you did not apply" has nothing to say.
- **A3. The dates in the banner head ("⟢ 2026-10-13") and the entry heading ("## 2026-10-13 — product landing") are the package's date.**
  - The landing cannot now happen on 2026-10-13 IST.
  - Precedent accepts this. `e397136c5` (committed 2026-10-13 02:22 IST) landed a log entry headed `## 2026-10-11 — records landing, third freeze…` (log `:1615`). #327 landed on 2026-10-13 with a banner dated 2026-10-12, and its records door did not object.
  - Changing the dates would move `PIN_BANNER`, `PIN_LOGENTRY` and the `:271` banner-head literal, and it would need this door again.

## Could not verify

- **The real run.** It needs R-1's merge sha as `EXPECT_BASE` and a clone whose fetch and push URLs are GitHub's. The merge on that base is reasoned: R-1 adds none of AC-10's paths, and the three shared files are unchanged since `659efeedd`. I did not run it.
- **The window's `:166` with the real `gh` and an empty PR list.** The maker's dry run past that line used a stand-in `gh`. My own read gives length `0` now.
- **Whether R-1 lands before AC-10, and whether MB-1's re-staged package keeps its `## 32a` headings and its directory name.** These are the hand's future acts.
- **Hold-close paraphrase in the 23 carried records.** I scanned for walled and vault names and quoted founder words, not for paraphrase of hold-close content. That is a disclosure door's reading.
- **The gate, CI, the records door and the merge.** These are out of my lane.
- **This report as the hand saves it.** I checked my text before handing it back: no email-shaped string, no home-directory path, no account name.

SAFE
