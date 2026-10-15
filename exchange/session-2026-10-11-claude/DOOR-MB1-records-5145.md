*Saved verbatim by the orchestrating hand from records door 5145's SubagentHandback message (the records door on PR #336, MB-1's second pull request, head 3ac619b57 on base 35ce008d8: SAFE, BLOCKING none, eleven advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:41 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5145: records door on PR #336 (MB-1, head 3ac619b57, base main 35ce008d8)

I built none of this. I worked report-only. I wrote only under `<S>/5145/`, and deleted it at close (`test -e` exit 1). I ran no fetch, made no gh write, ran no container and opened no walled path. In this report, H, S, L (`<S>/mb1-land/round9`) and C (`<L>/clone5`) are symbols. No account-name path appears below.

## STATE
- **Clock** (`TZ=Asia/Kolkata date`): opened Thu Oct 15 19:20:46 IST. Last check-run read 19:39:59 IST.
- **Load** (1-minute): 5.16 at open, 5.67 before `check_landing`, 4.92 before the person-data scan, 4.31 at close. All under 8, so the modules ran.
- **C:** HEAD `3ac619b577358f5426d193f6951fcae86b6b9982` on `land-the-receipt-s-door-opens-one-report-s-status-and-nothin`. Parent `35ce008d87b5…`, tree `d408c8d39964…`. Porcelain (`--untracked-files=all`) 0 at open and at close. `find -newer` my first scratch file shows nothing written in C.
- **H:** `1417bc2db` on branch `claude/libration-phase-1-784211`, porcelain 0 at close. The hand committed between the session snapshot (`2ac59bdc4`) and my run; none of it was mine.
- **Package pins** (sha256, first 16), each equal to the brief:
  - window `9271368bcd937dcf` (370 lines);
  - message `5f7c73f3bde9238d` (39 lines);
  - banner `193094b2b4e13f30`;
  - entry `369bd9066e7c9296`;
  - doors README `e35d665cd08e2334` (31);
  - makers README `6babf10993aaf83d` (22);
  - SUMS `d6a4ed4e24ead0d3` (36). I recomputed all 36 entries (sha, lines, bytes): 36 ok, 0 bad.
- **Gate capture** `land-capture-mb1-r13.txt`: one run.
  - `== RESULT: GREEN ✅ ==` at :646; `BINDING HOLDS` at :53 and :647.
  - Index tree `d408c8d3…` at :57, equal to `HEAD^{tree}`.
  - PR 336 at :693; Python 3.14.3 at :696 (CI pins 3.12).
- **Window runs.** The real run equals the dry run except for:
  - the ledger test's time;
  - the diff measure, 754,142 (dry) against 754,234 (real). That is 92 bytes, which is 46 files × 2 index-abbrev characters (C has `core.abbrev` 9).

## The ten items

**1. The commit's content.**
- `git show --stat HEAD`: 46 files changed, 7801 insertions(+), 148 deletions(-). `--name-status`: 34 A, 12 M.
- The real run says "staged: 44 paths = 30 branch-side + the ledger + 13 carried (34 added, 10 modified)". Add `fix_plan.md` (+86 −0) and `session/HANDOFF_LOG.md` (+6 −0), both M, for 46.
- `comm` of the commit's paths against `git diff --name-only a2eed0dfb db89321a7` (30 paths): the commit holds all 30. The 16 extra paths are the 13 carried files, the ledger, `fix_plan.md` and the log.
- The totals reconcile:
  - 5629 + 5 + 2075 (the 13 carried files' lines) + 86 + 6 = 7801;
  - 143 + 5 = 148.
- SEALED (from C's `tools/session.py`, 12 paths) ∩ the commit = []. Walled, `evidence/captures/` and `db/migrations/` paths = [].
- `fix_plan.md`: 0 removed lines. The block of 85 lines + 1 blank sits at line 19, directly under `## Now (top unchecked item = next pass's work)`, and STAGING-1's banner follows at :105.

**2. The doored files are the doored bytes.**
- **Branch-side paths.** For 27 of the 30, `rev-parse HEAD:<p>` equals `db89321a7:<p>`. The other three are the resolved ones.
- **Register.** HEAD equals main's 293,199 bytes plus `db89321a7 − a2eed0dfb`'s tail (203 lines, 32,865 bytes) byte for byte, with headings 32a–32e once each.
- **Map.** `python3 -I -B tools/archmap.py --check` on an export of HEAD's tree (walls excluded) printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", exit 0. Its diff against main removes no migration row.
- **Contract.** It differs from main on journey 1's digest only (`65c7ab56…` → `3daaecf5…`). `shasum` of HEAD's journey 1 is `3daaecf52295e689…`. It differs from the tip on journeys 3 and 4 only, which take main's values. That is a clean merge.
- **Ledger.** `4029e04e…`, the packaged pin. Main and `a2eed0dfb` are both `e8deb960…`. The changes are lines 113/114 (AMBER 60→61, RED 63→62), 222, 230 and 238. Maker 5080's drafted file `4c1673778ab28a3f…` differs from the landed ledger only by the appended `; evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md` on line 230.
- **Carried files.** All 13 are `cmp`-equal to their sources. The six byte-equal records match their files in H. The five labelled copies match `<L>/carry/`. The two READMEs match the package.
- **The labelled copies against their originals.** Each original in H, and at `35ffbfaad` (2026-10-13 03:14:58 +0530, no remote ref contains it), has the sha256 its copy's first line names. I diffed each copy against its original with the account name, addresses and numbers masked. Every change is exactly what the first line discloses, plus that first line and one blank:
  - 5087 r1: home path → `<HOME>`, once (orig :11);
  - 5088 r1: Codex author address → `[address redacted]`, once (:101). The B1 and B2 headings survive verbatim at the copy's :153 and :155;
  - INV-5073: the address, once (:58);
  - 5080 r1: the address (:52), one E.164 number → `[number redacted]` (:143), the home path once as a path (:295) and once in encoded form (:315);
  - 5080 r2: the home path, once (:108).
- **Banner.** The inserted block equals `textwrap.fill(banner with its fill, 78, "> ")` + "\n\n". Longest line 78.
- **Entry.** Log at HEAD == log at HEAD^ + the entry file, exactly.
- **Message.** `git log -1 --format=%B` == the filled `filled/land-msg-mb1.r13-35ce008d8.txt` + one trailing "\n" (the `%B` newline). Un-filling its two fills (`35ce008d8` and `evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r2-5144.md`, each once) gives sha `5f7c73f3bde9238d`, equal to `land-msg-mb1.txt`.

**3. The three texts, sentence by sentence.**
- **The unit at the tip.** Each claim matches the code:
  - `receipt_door.py` is 306 lines. `token` = report bytes + `_mac(...)[:16]`, base64url unpadded (43 characters). `_mac` is an HMAC over the domain, the tenant and the report.
  - `app.py:599` `POST /api/reports` mints via `receipt_door.token` only when `synthetic` (:636–639).
  - `app.py:505` `@app.get("/r/{receipt}")` `report_read` returns `refused_page` 404, `unavailable_page` 503 and `render`.
  - The map drops the `GET /api/reports/{report_id}` route row and adds `/r/{receipt}`.
  - `test_member_door.py` is 658 lines with 6 `def test_`.
  - Journey 1, deflection and preflight each use `_page_html` and `_page_headers`.
  - `ride_back.py:120` `DRAFT_MARK = "DRAFT, not locked"`.
  - The docstring carries the never-shows list, the ceilings, PLAN-V2 F-6 and ruling 147.
- **Net diff.** `--shortstat a2eed0dfb db89321a7`: 30 files, +5629 −143; 21 A and 9 M.
  - Every per-file numstat in message :5 matches.
  - The 19 evidence files total +3990 −0.
  - `rev-list --count` gives 23, with 0 merges.
  - `%an`: 22 under the hand's identity and 1 Codex (`474625022`, committer the hand).
  - The tip is at `refs/remotes/origin/claude/mb1-recut-5080` in C's GitHub clone, so it was pushed at clone time.
- **Three paths changed on both sides.** `comm` of `a2eed0dfb..35ce008d8` against the branch gives exactly the map, the register and the contract. Merge base `a2eed0dfb`.
- **Ledger and contract.** Rows J-1, J-1.interrupted and J-1.outsider, the counts, the evidence cell and both digests are as stated. Both round-2 doors name `4c1673778ab28a3f` (5087 r2 :57, 5088 r2 :91). The three notes in the 203 lines are the note before 32a, the correction and the round-2 note.
- **Batch item 9.** `H/…/STATE-2026-10-11.md:1729` is the 22:14 batch-item-9 line. Main's copy is 427 lines, so "a line main's copy predates" holds.
- **Rule 36.** Every `file:line` the texts cite opens on main at `35ce008d8` as expected:
  - `RULINGS_2026-09-30.md` :154 (144), :27 (125), :15 (123);
  - `RULINGS_2026-10-13.md` :21 (265), :51 (276); the file's sha256 is `475970897b525c61…`;
  - `RULINGS_2026-09-12.md:262` (13);
  - `RULINGS_2026-09-24.md` :78 (64), :989 (89);
  - `RULINGS_2026-10-11.md` :5 (235), :13 (237), :29 (241);
  - `STANDING_AUTHORITY.md:158` (38);
  - `design/ACCESSIBILITY_MATRIX.md:29`, which names `GET /api/reports/{report_id}`.
- **Rulings named.** The message names 11 rulings (13, 64, 89, 123, 125, 144, 235, 237, 241, 265, 276), each with a line. So the entry's last sentence is true. The banner adds 147, which is on main at `RULINGS_2026-09-30.md:174`.
- **Basis.** No ruling ≥ 259 is cited except 265 and 276 as the delegation. Ruling 144 is "RULED 2026-09-30 (Q23)" and its option carries the quoted sentence at :156. `RULINGS_2026-10-14.md` is not on main and is not cited.
- **Ruling 241.** The only quoted founder words are ruling 144's operative clause, the basis. I scanned all 13 carried files and the three texts for quoted spans found in any rulings file on main or in H. Besides 144's clause, I found two spans in INV-5073, and both are "The hand's reading" lines (`RULINGS_2026-10-11.md:7`, `:75`), not his words. A grep of the carried files for his-words markers gave 0 hits.
- **"Carried" and "not carried".**
  - These are on neither main nor the commit: 5113's report, 5126 r1/r2/r3 and 5136's report. `ls-tree` of HEAD shows no MB-1 file outside the two evidence directories, and main has 4 files under `exchange/session-2026-10-11-claude/`.
  - Every text that states their verdicts says so, and doors README :3 lists them as exceptions.
  - Round 10's cut did carry 5126 r1 (`land-capture-mb1-r10.txt:12`), so "it was, in the cut that round 5 read" holds.
  - Five branch-side evidence files hold the account name, 1 line each. I counted them and did not print it: `BUILDER-4795.md` and four `CODEX-MB1-*`. The 13 carried files hold it 0 times.
- **Cut descriptors.** No descriptor names an earlier cut as the one that lands. The message says "as round 13 left it", the README row says "round 13", and the history rows name round 12b, 10, 9 and 5 as history.

**4. Refusal accounts are copied from the doors' own text.** Each quoted span (curly or straight) is found verbatim in its source:
- 5088 r1 B1/B2: redacted copy :153/:155, and the register :1309/:1310. Its YES is at :140.
- 5113: verdict :13 and B1 :122 (H).
- 5126 r1 B1/B2: :183/:185 (H), carried in r5 :14 and r4 :11–12.
- 5126 r3 B1: :113 (H), carried in r5 :16.
- 5136 B1/B2/B3: `sed -n` at :171, :173 and :175 print those headings.
- 5144 r1 B1/B2: carried :191/:202.
- The texts say 5126 round 3 is not carried (message :19, banner, entry, README :3).

Beside a door's name, the banner, message and entry use only verdict words and verbatim headings or verdict lines. Message :25 is a borderline reading (A8).

**5. Trailers.**
- `git log -1 --format=%B | git interpret-trailers --parse` gives exactly three keys: `Landing-Basis:`, `Claude-Session: https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3` and `Co-Authored-By: Claude Fable 5.1 <the trailer address>`. They are contiguous at message :37–39 after the blank :36.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <C>/evals/check_landing.py --message <filled>` printed the basis and exited 0.

**6. Rule 38.**
- **Carried:** both rounds of 5087 and 5088 (the round-1s as labelled copies), 5126 r4/r5, 5144 r1/r2, INV-5073, 5080 r1/r2, and the 19 branch evidence files.
- **Neither carried nor on main, and the texts say so:** 5113; 5126 r1/r2/r3 (r1's and r3's headings are retrievable at r5 :14/:16, r2's verdict at r4 :13–15 and r5 :15); 5136 (headings quoted, path given); maker 5092's rounds (the texts say they rest on none); the five unredacted originals (named by sha256 in each first line, local commit `35ffbfaad`, "not pushed"); `STATE:1729` (disclosed as not on main).
- The SUMS file is cited by no text.
- Message :31 says "door 5126 read the resolver, and the join, the map's hunks and the contract's merge as made on a stand-in". That rests on rounds 1 and 2 (uncarried), with a carried trace at r4 :131 and :15.

**7. One PR open; body; state.**
- `gh pr list --state open` lists only #336.
- The PR body equals the message minus its subject, exactly. The title equals the subject.
- `mergeStateStatus` is `BLOCKED`. Reviews: one, by `libration-door[bot]`, `COMMENTED`, 2026-10-15T13:50:20Z, on commit `3ac619b57…`.

**8. Check runs** (raw API, read at 19:34:44, 19:38:07, 19:38:51, 19:39:14, 19:39:46 and 19:39:59 IST). At close there were nine runs:
- console witnesses (vitest) | completed | success
- shard 1 of 6 | in_progress | null
- shard 2 of 6 | in_progress | null
- shards 3, 4, 5 and 6 of 6 | completed | success
- the deterministic checker | completed | success
- the door (libration-door) | completed | failure

`success-condition (the oracle)` and `AI code review (advisory)` were not present. **Shards 1 and 2 were still `in_progress` at my close.** I stopped at the 20-minute limit.

**The CI door's review, verbatim:** "**libration-door — records door, exit 2 → COMMENT**" / "## THE DOOR COULD NOT JUDGE" / "exit 2 — this is not a verdict and the workflow posts it as a COMMENT, never an APPROVE or a REQUEST_CHANGES." / "**Reason:** the harness exited 1: {"duration_api_ms":0,"stop_reason":"stop_sequence",…" (zero tokens, truncated).
- This is a **could-not-judge, not an approval**, and not a refusal on the cap.
- The diff measures 754,234 bytes by `tools/door.py`'s rule: `git diff 35ce008d8...3ac619b57 -- . ':(exclude)evidence/captures/'`, with `MAX_DIFF_BYTES = 800_000`. That is 45,766 under the cap.

**9. Fictional data.** I ran main's `pii.py` (blob `f1fca34e…`, unchanged by the commit) `non_fictional_pii` over every added line of all 46 files, 7,801 lines:
- raw kinds per line `{}`;
- net per line `{}`;
- net per file joined `{}`;
- literal SSH-remote spellings 0.

The commit message gives raw `['email']` (the trailer address only) and net `[]`.

**10. Left as found.**
- C porcelain 0 at close, HEAD `3ac619b57`.
- H porcelain 0 at `1417bc2db`.
- Nothing of the hand's was deleted. Only `<S>/5145/` was removed.

## BLOCKING

**None.**

## Advisory

- **A1. The merge conditions are not met at my close.**
  - Shards 1 and 2 were in progress, and `success-condition (the oracle)` was absent.
  - The CI door could not judge (its harness exit 1, zero tokens). That is recorded as could-not-judge, never as an approval.
  - Ruling 28's proviso needs the CI oracle green, and §4.6(2) needs every run `completed|success`. The hand must re-read the runs before any merge.
- **A2. The banner's "The page never shows … an operator's name" and the entry's "nothing of … an operator's name" stand outside "In the module's own account".**
  - The module states its own ceiling (`receipt_door.py:25–27`, door 5087's A8): a role-typed node labelled with a person's name prints that name.
  - The bytes do not contradict the design claim, but the ceiling is not repeated beside it.
- **A3. The banner's "still passes every test door 5088 ran" (on the shell change).**
  - 5088 r2's A1 measured that change against journey 1 and `test_verification.RideBack` only.
  - Its Could-not-verify says it did not run the other ride-back readers under it.
  - The sentence holds for the tests it ran against the change, not for every module it ran.
- **A4. "It left the carry at this cut under the CI door's size cap"** (message :19, README :26) can be read as cause.
  - By git's added-file shape, 5126 r1 alone adds about 37,765 + 229 + ~270 bytes, about 792,500 in total, which is under 800,000.
  - The five uncarried reports together (≈128 KB) would exceed the cap. This is an estimate; I made no git run.
- **A5. For the founder, carried forward from 5136's A5 and still open.**
  - Ruling 286 (`H/exchange/RULINGS_2026-10-14.md:31`, not on main) says the texts never carry a typed number. These texts type "35a to 35e".
  - Ruling 287 (`:33`) redacts the account name at carry. The five branch-side evidence files keep it, disclosed.
  - The hand's transition rule (`STATE-2026-10-11.md:1933`) lands MB-1 "as cut", and its 17:36 entry reads 287 as applied to the carried copies. Whether 286 and 287 reach an as-cut package is his question, and I did not judge it.
- **A6. Save headers that count or scope a refusal in the hand's words** (provenance notes under the brief, but against the hand's 10:20 rule at `STATE:1912`):
  - `DOOR-MB1-banner-5144.md:1` "a text-only refusal under ruling 280 (two tokens)";
  - `DOOR-MB1-banner-r5-5126.md:1` "refused by records door 5136 on three landing texts".
- **A7. The register's round-2 note (doored, append-only)** says the two round-1 door reports are "untracked there and not carried here".
  - Both are now tracked in H and carried as labelled copies under `.redacted.md` names.
  - Message :11 states the current fact. The register cannot be edited.
- **A8. Message :25 answers 5113's B2–B4 by cure in the hand's words beside the door's name.** The same paragraph stood in #335 at :21, and 5136 did not refuse it. It is a borderline reading of the 1830 rule ("the cure is named by the same texts' own words").
- **A9. The founder's own git name enters the tree once more.** The labelled copy of maker 5080's round 1 adds one line naming him as committer. 13 files on main already carry that name, and the person-data guard does not check names.
- **A10. Errors in my brief and dispatch, corrected by the bytes.**
  - The brief is 15,951 bytes, not 15,838.
  - `<L>/realrun/` does not exist. The run is `realrun5/window-real-35ce008d8.txt`, and the filled message is `filled/land-msg-mb1.r13-35ce008d8.txt`.
  - "filled as … `DOOR-MB1-banner-r4-5126.md`" is wrong: the fill is `…/DOOR-MB1-banner-r2-5144.md`.
  - The re-pin paragraph gives door 5126's round 5 the name `DOOR-MB1-banner-r2-5144.md` and sha16 `3aace2cfbc44c6ef`. The carried file is `DOOR-MB1-banner-r5-5126.md`, sha16 `64120b3c55ee056f`.
  - "ten carried records, seven in H, three labelled copies" is wrong: the commit carries eleven records, six byte-equal and five copies.
  - "redacted under ruling 241" is wrong: the first lines cite the person-data guard and the hand's instruction on the account name.
- **A11. My slips.**
  - One `cd <S>/5145/tree/... && grep -c` chain, read-only in my own scratch, against the no-`cd`-in-chains rule.
  - One harmless zsh `echo ======` error inside a read command.

## Could not verify
- **The CI oracle's verdict.** Shards 1 and 2 were in progress and `success-condition (the oracle)` was absent at 19:39:59 IST. I stopped at 20 minutes.
- **The model that judged in CI.** The review body is truncated mid-JSON and has no served-model line. `gh variable list` is not among my permitted reads.
- **"Made by maker 5080" for the 22 commits under the hand's identity.** The union of the two revert lists in maker 5080's carried reports equals the 23 commits, but that is the maker's claim.
- **Who closed #335.** `gh pr view 335` is not among my permitted reads. I established only that it is not open and that its gate was GREEN (`land-capture-mb1-r10.txt:645`).
- **What door 5126 read in rounds 1–2** beyond their uncarried reports.
- **The resolver's per-hunk drop assertions.** I verified the register join, the map `--check` and the map diff against main (no migration row removed), not each dropped line.
- **Never run (the never-line or out of scope):** the full oracle, `test_capability_ledger` (the window ran it: "Ran 3 tests … OK"), "no activation", and the tip's presence on GitHub now (read from C's clone-time remote refs, no fetch).

SAFE
