*Saved verbatim by the orchestrating hand from door 5128's round-2 SubagentHandback message (the fresh banner door on AC-10's ninth cut after maker 5021's round 15c: its round-1 advisories taken as the texts say, its round 1 carried and named truly, the counts 33 = 25 + 8 everywhere, the 25 new spans verbatim, the window changed only in its header, pins, one row, the count check and the staged line; SAFE, BLOCKING none, four advisories; this file is the report the window takes as its banner-door input and carries at run time; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:22 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5128, round 2: the banner door on AC-10's landing package (ninth cut, maker 5021 round 15c)

**Verdict: SAFE.** Round 15c takes my round-1 A1 to A6 and A8 as the texts say, and names A7 as left. My round 1 is carried as the thirtieth fixed row and named truly. The counts are 33 = 25 + 8 everywhere they appear, and each of the 25 new quoted spans is verbatim from its source line. The window changed only in its header comments, its five text pins, one carried row, its count check and its staged line. Nothing I checked in round 1 is disturbed. I found nothing blocking and record four advisories.

**This door's round 1** (`DOOR-AC10-banner-5128.md`) read the ninth cut as maker 5021's rounds 15 and 15b cut it, and ended `SAFE`. It is now carried as a fixed row.

**Path shorthand:**
- `<H>`: the hand's worktree.
- `<W>`: AC-10's worktree.
- `<S>`: the session scratchpad.
- `<L>`: `<S>/5021/land`.
- `<F>`: `<H>/exchange/session-2026-10-11-claude/floors`.

## State

- **Clock** (`TZ=Asia/Kolkata date`): opened Wed Oct 14 09:13:03 IST 2026; closed Wed Oct 14 09:20:47 IST 2026.
- **Model:** Opus 5.5, as my harness states. I cannot see the run's effort level.
- **`<H>`:** HEAD `340afe6e1` at open and `4b60f8bb1` at close, porcelain 0 both times.
  - It moved only by the hand's records commits: the cost ledger, one other unit's maker report, and the state file.
  - No AC-10 file in `<F>` changed. At close all 30 carried sources still match their pins.
- **`<W>`, at open and close:** HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, porcelain (`--ignored`) 0.
- **`<L>/clone2`, at open and close:** HEAD = `main` = `89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`, porcelain (`--ignored`) 0. That includes after `check_landing.py`.
- **GitHub, read with `gh`:** remote main is `89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`, and there are 0 open PRs.
- **What I ran:** no window run, no module, no fetch, no `ls-remote`, no `gh` write, no `cd` in a chain.
- **My scratch** was `<S>/5128/r2/`, deleted at close (`rm -rf`, exit 0, confirmed gone).

## The bytes this report judges

Each file's sha256 equals the coordinator's figure and its window pin, at open and close:
- window `fe8fc111395bebe7` (352 lines);
- banner `edc11266eaa2731f` = `PIN_BANNER`;
- message `d4032b7e1a50515d` (97 lines) = `PIN_MSG`;
- entry `03f78a5f19e41799` = `PIN_LOGENTRY`;
- doors README `3e61a717f24c2580` (63 lines) = `PIN_README_DOORS`;
- makers README `b8492eee4af0d720` = `PIN_README_MAKERS`;
- SUMS `6288ac3602523e86`;
- the hand's `LANDMSG`, `dryrun15c/land-msg-ac10.filled-89416c7b7.txt`, `b47ee0a4f52f752c`.

`<L>/round15b/` holds exactly the round-1 bytes I read: `414a54c4…`, `5b8f34c4…`, `1755034f…`, `7cb0d226…`, `d61c1905…`, `93080d5c…` and `d214b4e6…`.

## (1) My round-1 advisories, as taken

- **A1.**
  - The CI door's A3 and A6 are now quoted as whole lines in the banner, the message and the doors README.
  - My span script maps each to `DOOR-CI-331-libration-door.md:96` and `:105`, and each equals the line after its `- **A<n>.** ` label.
  - The two first-sentence spans are gone from all three texts.
- **A2, §4.8b's sentence:**
  - The CI door's A2 is now "its A2, “**could not judge.**”, is left". Those are its own words, and the could-not-judge stays one.
  - 5127's A7 is named by its heading, “A7. Small notes on the record.” (`:356`), as "taken in its SUMS note and otherwise left".
  - Door 5120's round-4 A1 (`DOOR-AC10-banner-r4-5120.md:153`) is quoted by its bold heading and left. Its A2 is quoted by its bold span, “A2. The doors README has no banner-door row.” (`:157`), and "answered by the doors README's banner-door row". That row exists (table `:44`, plus the new `DOOR-AC10-banner-5128.md` row).
  - My own A1 to A8 are each quoted by heading in the message (`DOOR-AC10-banner-5128.md:253`, `:258`, `:263`, `:266`, `:269`, `:273`, `:279`, and A7 at `:276`). The banner and the doors README name A7 by heading as left and A1 to A6 and A8 as taken.
- **A3.**
  - Makers README `:32` now reads "rounds 10 to 15, 13b, 14b, 15b and 15c among them".
  - `<F>` holds 19 `M-AC10-*` files: 7 carried, and 12 uncarried (round 1 as `M-AC10-5021-report.md`, 2, 10, 11, 12, 13, 13b, 14, 14b, 15, 15b and 15c). The line names every one.
- **A4:**
  - **Message `:86`:** "batch item 50 (exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md:355, a line main's copy of that file predates — main's copy is 200 lines and holds no item 50)".
    - `sed -n 355p` in `<H>` gives `### 50 — AC-10 round 2: … (06:53 IST, 2026-10-12)`.
    - Main's copy has `wc -l` 200 and `grep -c '^### '` 0.
    - It is not a byte-prefix of `<H>`'s file. Its own closing note says it is "the copy frozen for R-2's third landing at 15:14:20 IST" on 2026-10-11, with three replacements under ruling 241.
    - So "predates" is true: that frozen copy is earlier than item 50's 2026-10-12 heading.
  - **Doors README `:3`** adds "the founder-batch line the message cites, and the package's SUMS file, a scratch file not on main". True: SUMS lives only in `<L>`.
  - **The `:1729` note.**
    - The banner reads "(batch item 9, a line main's copy of that file predates, `…STATE-2026-10-11.md:1729`)". The entry reads "`…:1729`, a line main's copy of that file predates;".
    - Main's copy of the state file is 427 lines, so both are true.
    - In the banner, "that file" refers forward to the path that follows. The order makes no sentence false (see A4 below).
- **A5.**
  - Both READMEs now say the window "stages every carried file and then asks the same guard of each … it refuses before READY".
  - The window: `git -C "$WORK" add -- "$ED" "$EM"` at `:242`, the guard loop at `:303-306` (`if net: refuse`; READMEs refused on raw), and `echo "READY …` at `:352`. True.
- **A6.**
  - The table cell now reads "PR #331: the eighth cut's gate commit `9e5482f05`, closed unmerged", and `:56` reads "read the eighth cut's gate commit, `9e5482f05`, closed unmerged".
  - PR #331 is `CLOSED`, with `mergedAt` null and head `9e5482f05…`. `merge-base --is-ancestor 9e5482f05 main` exits 1 (round 1). The capture names that commit's PR. True.
- **A8.**
  - `dryrun15c/control-a8-sha16-twice.txt` is one line: `REFUSE: the doors README's placeholders are not __BANNER_NAME__ and __BANNER_SHA16__, once each`. That is the window's own string at `:112`.
  - The fill-and-map refusals are still unwitnessed (see A2 below).

## (2) My round 1, carried and named

- **The carried file.** `<F>/DOOR-AC10-banner-5128.md` has sha256 `cdc0d8863cbdcb7ea5b0ecbbd2510f2f0f5e747cf36b04e02294f2153ced11e3`, 297 lines and last line `SAFE`.
  - The guard gives raw `[]` and net `[]`. The account-name count is 0, and so is the at-sign count.
  - Its headings at `:253`, `:276` and `:279` are mine.
  - The window's new row (`:73`) is `cdc0d886… $F/DOOR-AC10-banner-5128.md $ED SAFE`.
- **How the texts name it:**
  - banner: "that door, door 5128, was SAFE in its round one (`DOOR-AC10-banner-5128.md`, carried under `evidence/doors/ac10-2026-10-13/`) on this cut as maker 5021's rounds fifteen and 15b cut it";
  - message `:45`: the same in its register;
  - message `:48`: in the doors list;
  - doors README: the table row "banner door 5128, round 1 | the ninth cut, as rounds 15 and 15b cut it | SAFE | `cdc0d8863cbdcb7e`".
- **These claims are true.** Round 1 read the `round15b/` bytes listed above, all of the ninth cut, and ended SAFE.
- **"that door, door 5128" holds when the input is this report.** It names the banner door whose report `__BANNER_DOOR__` fills (see A1 below).

## (3) The counts

- **The window.**
  - `CARRY_FIXED` has 30 rows: 23 doors (16 + 4 + 2 + 1) and 7 makers. All sha256 values and last lines recompute: `30 rows; 23 doors; 7 makers; all sha+last ok: True`.
  - Adding the run-time report and the two READMEs gives 25 + 8 = 33. `:264` requires `(33, 25, 8)`.
  - The staged line (`:309`) reads "23 fixed reports, the banner door's and the README".
- **Message:**
  - "twenty-four reports and README.md", with door 5128's round 1 in the list;
  - "seven reports and README.md";
  - "these thirty-three (twenty-four reports and a README in the doors directory, seven reports and a README in the makers directory)".
- **Doors README:**
  - "twenty-four reports" (`:3`, with the split 16, 4, 2, door 5128's round 1, and the run-time report);
  - "the twenty-three pinned reports" (`:16`);
  - "twenty-two of the twenty-three pinned reports (… and door 5128's round 1)" (`:63`).
  - The guard matches that last count: raw is non-empty among the 23 door rows only for `DOOR-AC10-b-r7-5075.md`.
- **The entry** adds "door 5128's round 1" to its carried list.
- **Nothing anywhere** still says 32, 24, twenty-three reports or twenty-two pinned.

## (4) Pins, dry run, controls, checks

- **The window:**
  - `bash -n` gives exit 0.
  - `diff round15b/… free-tree-window-ac10.sh` shows only the header (`:6-7`, `:19`), the five pins (`:40-44`), the new row (`:73`), `(33, 25, 8)` (`:264`) and the staged line (`:309`).
  - `CITES`, every refusal string, the R-1 refusal and the run-time carry are byte-unchanged.
- **`filled/`.** `cmp` of each of the four copies against its template gives 0.
- **SUMS:**
  - `61 rows {'branch': 19, 'carried': 30, 'abs': 12} mismatches 0`;
  - the header names "rounds 15, 15b and 15c";
  - the window's row and the `LANDMSG` row each appear once.
- **The message mapping.** The filled message names "This landing's base is main at 89416c7b7." once, holds no placeholder, and maps back to `d4032b7e1a50515d`.
- **The dry run,** with banner lines set aside: `diff round15b/dryrun15b dryrun15c` differs only in these lines, the ones the maker lists:
  - origin and push (`clone` → `clone2`);
  - the new carried `DOOR-AC10-banner-5128.md cdc0d8863cbdcb7e pii [] ends SAFE`;
  - the doors README (`c347f976648d08a2`) and makers README (`b8492eee4af0d720`) shas;
  - `staged: 52 paths = 19 branch-side + 33 carried records (25 …: 23 fixed reports …; 8 …)`;
  - the banner count (126 + 1);
  - `fix_plan: +127 -0`, `residue: 54 lines` and the inserted bytes;
  - the two index lines, the hunk header `+19,127`, and the entry's two paragraphs.
  - Nothing else differs.
- **The three controls,** each the window's own string:
  - `control-pin-off-r15b-window.txt`: `REFUSE: the banner is not the pinned bytes`;
  - `control-msg-r15b.txt`: `REFUSE: the message differs from the pinned bytes beyond its base sha`;
  - `control-a8-sha16-twice.txt`: the `:112` string.
- **`check_landing.py`.** `python3 -I -B <L>/clone2/evals/check_landing.py --message <the filled copy>` gives exit 0 and prints `founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — …`.
- **The trailers.** `git interpret-trailers --parse` gives exit 0 and three keys: `Landing-Basis`, `Claude-Session` and `Co-Authored-By`.
- **The guard** (main's `pii.py`):
  - the banner filled with my round-2 evidence path: raw/net `[]`;
  - the message: raw `['email']` and net `[]`;
  - the entry `[]`, with 6 newlines, opening `\n## `;
  - the doors README filled with my round-2 basename: `[]`;
  - the makers README `[]`;
  - the 30 fixed rows: net `[]` for all. Raw is non-empty only for `DOOR-AC10-b-r7-5075.md` and `M-AC10-5021-round7-report.md`.
- **The wrap for my round-2 fill** (`evidence/doors/ac10-2026-10-13/` plus this report's basename): `126 lines, longest 78, bad 0, fill count 1`.
- **This report's basename** occurs 0 times in all five texts and in the filled message.
  - No fixed row holds it: the `:98` collision test is `False`.
  - The doors README does not hold it, so the fill check at `:228` passes.
- **The new quoted spans** (banner 6, message 13, doors README 6 = 25), each mapped by script to its line: 5120 r4 `:153` and `:157`; 5127 `:356`; CI `:96` and `:105` (whole); 5128 `:253`, `:258`, `:263`, `:266`, `:269`, `:273`, `:276` and `:279`.
  - Each is the line's bold span or its whole text after the label.
  - The entry and the makers README gain none.

## (5) What the delta could have disturbed

- **Rule 38:**
  - The new citations are door 5128's round 1, which is carried. The batch line `:355` and the SUMS file are said to be neither carried nor on main. Maker round 15c's report is named not carried.
  - Every round-1 finding stands: door 5075's original round 8, the state lines and `FLOOR-ENUMERATIONS.md` are each said.
- **Rule 36:** the delta cites no ruling. The 17 `CITES` are byte-unchanged and were read open at the base in round 1. The base is unchanged.
- **Ruling 241:** every new span is a door's heading or line. None of his words are added.
- **The hand's rule at `:1830`:** the only new words beside a door's name are a SAFE verdict (door 5128's round 1) and advisory headings. No refusal is retold.
- **The order and the hold:** the order sentence is unchanged, and no state line through `<H>`'s tail moves the R-1 hold.

## BLOCKING

**None.**

## Advisory

- **A1. The texts now say the banner door is door 5128, but the window does not bind `BANNER_DOOR` to door 5128.**
  - The banner and message `:45` read "that door, door 5128". The window accepts any SAFE `DOOR-…md` under the session path that is not already carried.
  - The sentence is true for the input this report becomes.
  - A pattern on the basename (for instance `DOOR-AC10-banner-r[0-9]+-5128\.md`) would make it a refusal rather than a reliance. This extends round 1's A7, which the texts name as left.
- **A2. A8 is taken for the placeholder refusal only.**
  - The python fill's own refusals stay unwitnessed: the basename or sha16 already present, and the map-back, now at `:222-231`.
  - Its "exactly once" refusal is now pre-empted by `:112`.
- **A3. The message's bullet for 5127's A5 still paraphrases the old makers README line.**
  - It reads "names rounds 1, 2 and 10 to 15, 13b and 14b among them". The line now also names 15b and 15c.
  - Not false, since those rounds are named among the others.
- **A4. Two wording notes, each true as written.**
  - The banner's "a line main's copy of that file predates" comes before the path it refers to, for the wrap.
  - The CI door's A2 is "left" in the same clause that states the carry answering its ground. Its could-not-judge is not promoted.

## Could not verify

- **The real window run from `<L>/clone2`, the gate, CI, the records door and the merge.** I read the clone's state and GitHub's main and open PRs with `gh`, not the window's `ls-remote`.
- **The A8 control's package copy.** The maker deleted `<S>/5021/r15c/pkg`, so I read the control's output and the window line, not its inputs.
- **This report as the hand saves it.**
  - I ran main's guard on its text before handing it back: raw `[]`.
  - It contains no email-shaped string, no home-directory or scratchpad path, no account name, and not its own basename.
  - Its last line is `SAFE`.
- **Hold-close paraphrase inside the carried reports,** beyond name scans. My round 1 adds only names.
- **The code's behaviour.** No module was run, and the code doors signed the code.

SAFE
