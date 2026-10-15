*Saved verbatim by the orchestrating hand from door 5158's SubagentHandback message (the narrow check that version 4 of the Codex handoff prompt cures door 5157's findings: SAFE, BLOCKING none, five advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback2.py at 02:36 IST, 2026-10-16. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR-HANDOFF-TEST-5158.md: door 5158 checks whether version 4 of the Codex handoff prompt cures door 5157's findings

## STATE

- **Clock (IST, read with `date`):** opened 02:28:47 and closed 02:35:35 on Fri 2026-10-16.
- **The file under test:** `exchange/session-2026-10-11-claude/HANDOFF-TO-CODEX-2026-10-16.md` in H.
  - 94 lines, 45,449 bytes, sha256 `92ef1f009325f09d00e745a01982299e1524d825bbf6c1629f0dd6d0f3384cb2`.
  - The file was last changed at `c30febed8`.
  - During my read, H's tip moved to `d2a5320c6`, my ledger row. `git diff --stat c30febed8 d2a5320c6` shows that commit adds one line to the cost ledger and nothing else. The prompt's sha16 is the same at close.
  - H's porcelain was 0 at open and at close.
- **The diff:** I ran `diff <S>/engine/HANDOFF-v3.md` against v4. It changed 13 hunks: lines 3, 11, 15, 25, 35, 37, 43, 47, 54, 56, 68, 81, 83, 86, 92 and 94.
- **What I read beside it:**
  - `DOOR-HANDOFF-TEST-5157.md` whole.
  - The round-18 report at :18–28 and :105–125.
  - Chapter-close §9, §9a, §8a and §3a, read with `git show` on the branch.
  - STATE on the branch, which has 2,018 lines.
  - FOUNDER-BATCH:418 and :431.
  - The headers of door 5064's round-9 report and of the engine doors' reports.
- **My clone:** a fresh clone of GitHub main under `<S>/5158/`, tip `fafca3cf`. I fetched `claude/appeals-recut-4976` into it, which gave `dcfb9c51b059…`. I fetched nothing into H. I ran no test module. My only Python run was the guard, loaded by file path with `python3 -I`.
- **Cleanup:** I deleted `<S>/5158/` at close. `ls` answers "No such file or directory".
- **My slips:**
  - `git show --stat dcfb9c51b` printed that commit's session-URL trailer in my tool output. It is not reproduced here.
  - My tool outputs showed scratch paths that hold the account name.
  - One zsh `====` echo failed harmlessly.
  - Two ugrep context greps hit its complexity limit, and I re-ran them in Python.

## THE FINDINGS

- **5157-B1: CURED, at :47, :83, :86 and :92.**
  - :47 now says the branch "has moved only as §10 says (step 4 gives the command)".
  - :83 runs `git log --name-only --format='%h %s' <pinned tip>..claude/libration-phase-1-784211`.
  - :86 cuts "FROM the tip … (the last commit §10 names, never the pinned parent itself, and never main)", and only "once step 4's check holds".
  - I simulated it in a scratch repo: a parent commit, then a pins commit touching the four named files, then a his-word commit touching STATE. Step 4's command printed exactly those two commits and their files, newest first, with exit 0. A successor cut from the tip includes both, so its RESUME appends after them and there is no fork. If the check fails, :88's "stop that step" holds the cut. The only residues are the advisory items in my A2.
- **5157-B2: CURED, at :54 (d).** Clause by clause:
  - (d) charges the signing door with "every clause the final texts attribute to 'the banner door's report that signs this landing'". It names the read of the sixteen substituted copies, which matches round 18's :28 (decision 6) and :120.
  - It moves the OnlyReader runs and the appeals' module runs to "banner door 5123's carried fourth read", which matches round 18's :105, :110 and :125.
  - It restores the brief's shape pointer. STATE's 22:30 entry (STATE:1996) is that dispatch.
  - Its figures match STATE:2005 for this edit: 21 occurrences, `<HOME>`, the first-line disclosure and `r18-pre287/`.
- **5157-A1: PARTLY, at :92.** v4 defines the doored bytes as the pinned parent's version of the file and requires that `git diff <pinned tip> <pins commit> -- <file>` touch only §10. That proves the pasted bytes are the parent's bytes plus §10. It does not prove that the parent's bytes are the bytes a door signed: §10 pins no doored sha256 and names no signing report (my A3).
- **5157-A2: PARTLY.**
  - Taken: :83 says to read STATE and chapter-close "from the committed branch (`git show`), never from the previous hand's worktree".
  - Not taken: :32 still offers "or from the worktree", which contradicts :83.
  - Not taken: §10's note does not list the values that :5, :32, :37 and :47 say it carries.
  - Not taken: main's sha, the 5155 report and the packages' SUMS are named nowhere for §10.
- **5157-A3: CURED, at :37.** It reads "the largest at the handoff is in §10".
- **5157-A4: CURED, at :56.** It names a FRESH code door and a FRESH package door with new ids, which read 5146's and 5147's three rounds.
- **5157-A5: CURED, at :3.** :3 says this prompt governs and its §6 supersedes the record's §3. Chapter-close §3a exists on the branch and points back to §3 and §2a.
- **5157-A6: CURED in count and file, with a new misattribution.** :25 says "exactly TWO doors", and :54 names `tools/stranger_sources.json`. But the question :25 quotes is ruling 123's, not ruling 64(b)'s (my A1).
- **5157-A7: CURED, at :86 and :54 (c).**
  - :86 saves reports under `exchange/session-2026-10-11-claude/`, with `appeals/` for the appeals and `journeys/` for EM-1 and J6. I confirmed that 83 EM-1 and J6 files sit in `journeys/` on the branch.
  - :54 (c) re-points the window's `H=` to the successor's checkout. I could not verify this.
- **5157-A8: CURED, at :54 (e).**
  - The 800,000-byte cap agrees with STATE:2000 (`MAX_DIFF_BYTES`).
  - FOUNDER-BATCH:418 is the digest written at 15:27 on 2026-10-15, and :431 is the transition rule, "rulings 278, 282".
  - Ruling 279's selected option carries "always under the CI door's cap" (`RULINGS_2026-10-14.md:9`). v4 names the over-cap landing as a reading against it.
- **5157-A9: CURED.**
  - The Spotlight warning is at :68.
  - `--part K, default 1` is at :43.
  - `handback2.py` is at :35.
  - Step 2 now uses `git -C`, with no `cd` chain (:81).
  - :11 says "nowhere else in the repository".
  - :15's unquoted sentence is now framed "in substance".

## NEW IN V4

- **The checks I ran on the bytes:**
  - Journey 1 at `dcfb9c51b` hashes to `8af2dbf8a955eff0…`.
  - `tools/stranger_sources.json` moves `754072608c3c…` → `8af2dbf8a955…`, and `git show --stat dcfb9c51b` lists 7 files, +33 −12.
  - The register heading `### 33 · round-18 note` is at :1743 on the appeals branch.
  - Chapter-close §3a and the cost-ledger path named in §10 both exist on the branch.
  - The guard, `non_fictional_pii` from main's `packages/spine/pii.py`, returns 0 hits over v4.
  - Fixed-string greps each give 0: the account name (from `id -un`, never printed), the given name, `/Users/`, `/private/`, `/home/`, `claude-501`.
  - Regex greps each give 0: email shape; the `ghp_|gho_|github_pat_|sk-…|xox[bp]-|AKIA…|PRIVATE KEY` set; `session_` followed by four or more alphanumerics; phone shape; mail-provider names.
- **Ruling 123 against v4:** v4's count of two doors matches ruling 123's offered text at `RULINGS_2026-09-30.md:17`: "an ordinary door AND a second door, charged only with 'does this bind unreviewed bytes or weaken the instrument?', answers NO in writing".
- **Ruling 64 against v4:** ruling 64(b)'s own words are at `RULINGS_2026-09-24.md:105–106`: "a third door of a different vantage … 'enumerate every check before and after; does any weaken or gain a bypass?'". v4's description does not match that text (my A1).
- **Introduced without a record:** :68's "between 17 and 42 for hours". STATE:2015 records only "load of 42 at 02:00".

## BLOCKING

**None.**

## Advisory

- **A1. :25 attributes ruling 123's words to ruling 64(b) and drops "third door".**
  - v4 says "a second door carrying ruling 64(b)'s question — 'does this bind unreviewed bytes or weaken the instrument?'". Those are ruling 123's words (`RULINGS_2026-09-30.md:17`). 64(b)'s question is "enumerate every check before and after; does any weaken or gain a bypass?" (`RULINGS_2026-09-24.md:105–106`).
  - Door 5064's round-9 precedent carries both charges. Its title reads "rulings 64(b)/89/235 and 123", and its report gives "Nothing weakened" and "RULING 123: NO".
  - The ruling-64 paraphrase now reads "under doors". Ruling 64's heading reads "UNDER A THIRD DOOR", and `STANDING_AUTHORITY.md:235–236` reads "one more door charged only with the bypass question".
  - Cure: quote each ruling's own words, and say the second door answers both, as 5064 did.
  - The engine's road (:56) names a code door and a package door. That matches ruling 278's "doored by two doors" (`RULINGS_2026-10-14.md:7`). Neither engine door's report shows the bypass charge. Whether `tools/landing/` also owes 64(b)'s question is not said; I could not establish it.
- **A2. Step 4's comparison is literal, and three details can raise a false alarm.** None of them forks the record: a false alarm means "read STATE first".
  - Every one of the branch's last 30 subjects ends "(local save, not pushed)" (`git log --format=%s -30 | grep -c` gives 30). The pins commit must carry exactly `records: the handoff's pins`, or §10 must name the suffix.
  - `git log` prints newest first, while §10 says "in order".
  - §10 says his word is "in STATE and in the chapter-close record §8b", but commit (2) touches only STATE.
- **A3. Pin the doored digest.** §10 should name the signing door's report and its sha256 for this file. Step 4 should then compare that digest with `git show <pinned tip>:<file> | shasum -a 256`.
- **A4. Align :32 with :83.** :32 still offers "or from the worktree". Also list in §10's note every value promised elsewhere: the copy's size and count (:5), the commit count (:32), the largest worker id (:37), the twelve unit heads (:47), main's sha, the 5155 report and `<S>`'s SUMS.
- **A5. :68's "17" and "for hours" have no record that I found.** STATE:2015 gives 42 at 02:00. Either record the figures or cut them.

## Could not verify

- **Everything under `<S>`, by my brief's wall:**
  - the window's `H=` line at `free-tree-window-appeals.sh:40`, and whether re-pointing it changes anything besides where reports are read;
  - the window's line 121;
  - `wrapcheck_4976.py`;
  - `r18-pre287/`;
  - the five texts' current wording.

  B2's cure rests on the round-18 report and STATE:2005.
- **§10's values, chapter-close §8b and his word on the paste.** All three are placeholders by design.
- **Whether the engine owes ruling 64(b)'s bypass door** (A1). I did not fetch the engine branch.
- **Whether his quoted words are verbatim.**

SAFE
