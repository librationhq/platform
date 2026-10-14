*Saved verbatim by the orchestrating hand from door 5130's SubagentHandback message (the records door on PR #332, AC-10's ninth cut at 4ea609857: SAFE, BLOCKING none, ten advisories; the commit's 54 paths, the doored bytes, the three texts, the copied refusals, the trailers, rule 38, one PR open, the eleven check runs with the CI door's could-not-judge copied verbatim, the guard over 8,489 added lines, the clone as found; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 10:18 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Its A1 names the hand's own save headers on carried refusal reports as summaries in the hand's words; the hand's answer is recorded in the state file beside this landing.*

# DOOR 5130: records door on PR #332 (AC-10, ninth cut), head `4ea6098572df88a8af41c246e23436e4ea65f761`

Path shorthand: `<H>` is the hand's worktree, `<S>` is the session scratchpad, `<L>` is `<S>/5021/land`, `<C>` is `<L>/clone2`, `<F>` is `<H>/exchange/session-2026-10-11-claude/floors`.

## STATE

- **Clock** (`TZ=Asia/Kolkata date`): opened Wed Oct 14 09:48:31 IST 2026; closed Wed Oct 14 10:16:01 IST 2026.
- **`<C>`:**
  - `git log --format='%H %P %s' -3` shows HEAD `4ea6098572df88a8af41c246e23436e4ea65f761`, whose parent is `89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee` (#329, RULINGS-1).
  - `status --porcelain=v1 --untracked-files=all | wc -l` gave 0 at open and 0 at close.
  - With `--ignored` it lists 6725 lines. Those are the gate's own ignored files (node_modules and builds). The one cache file my reads touched, `packages/spine/tests/__pycache__/sqltext.cpython-314.pyc`, is dated 09:22:17, which is the window's run, so I did not rewrite it.
- **`<H>`:** porcelain 0 at open and at close. HEAD moved `0830547cd` → `fcb9cb681` through the hand's own commits only.
- **What I ran:** no fetch, no `gh` write, no module or test run, no container. My writes went only to `<S>/5130/`, which I deleted at close (`test -e` exit 1).
- **One slip to disclose:** one read-only command chain began with `cd /tmp &&`. That breaks the brief's rule against `cd` in a chain. It wrote nothing.

## Item 1: the commit's content. Holds.

- **`git show --stat=200 HEAD`:** `54 files changed, 8489 insertions(+), 43 deletions(-)`.
- **`diff --name-status 89416c7b7 HEAD | awk '{print $1}' | sort | uniq -c`:** `35 A`, `19 M`.
  - The 35 added paths are the 33 carried records, migration 0130 and `test_ac10_crash_replay.py`.
  - The 19 modified paths are 17 branch-side files, `fix_plan.md` and `session/HANDOFF_LOG.md`.
- **The split:**
  - 19 branch-side paths.
  - 25 paths under `evidence/doors/ac10-2026-10-13/`: 8 from door 5074 (rounds 1–8), 8 from door 5075 (rounds 1–7 and 8b), 4 from door 5120, 2 from door 5128, `DOOR-AC10-records-5127.md`, `DOOR-CI-331-libration-door.md` and the README.
  - 8 paths under `evidence/makers/ac10-2026-10-13/`: maker rounds 3–9 and the README.
  - The two record files.
  - Total: 54.
- **The window's real run** (`<L>/realrun15/window-real-89416c7b7.txt`): "staged: 52 paths = 19 branch-side + 33 carried records (25 under …: 23 fixed reports, the banner door's and the README; 8 under …: 7 reports and the README)", then "residue: 54 lines", then "window exit 0".
- **Walled paths, and anything under `evidence/captures/`:** a grep for `sheets/`, `founder-lane/`, `sealed-lane/`, `evidence/captures/`, DOSSIER, `crucible/ANSWERS` and `.env` over the diff's names counts 0.
- **The sealed set:** no path of `tools/session.py`'s `SEALED` list (`<C>:108-121`) is touched.
- **`fix_plan.md`:**
  - numstat `127 0`.
  - Of the added lines, 126 are `> ` lines, 1 is blank and 0 are anything else.
  - The hunk is `@@ -17,4 +17,131 @@`: the block sits under the `## Now` anchor (line 17) and its blank (line 18), and above RULINGS-1's banner.
- **`session/HANDOFF_LOG.md`:** numstat `6 0`, hunk `@@ -1627 +1627,7 @@`, appended at the end of the file.

## Item 2: the doored files are the doored bytes. Holds.

- **The 16 tip-blob files:** `git diff --stat dd03c699c HEAD -- <the 16 paths>` prints nothing (exit 0).
- **The register:** a script over `git show` gives:
  - main's register is a prefix of the landed one: True;
  - the branch's register is its base plus its entry: True;
  - the landed tail equals the branch's entry: True;
  - entry lines: 246.
- **`test_migrations.py`:**
  - The ALWAYS anchor literal at HEAD is `['110']`. It was `107` at `89416c7b7` and `110` at `dd03c699c`.
  - Measured over 130 migrations (0001–0130) with the tree's own `sqltext.strip_comments`: 110.
  - The only line of main's removed from the file is `for s in stripped), 107,`.
  - Main's corpus measures 107. The branch alone has 129 migrations, not contiguous, measuring 109 against its own literal 110. So "fails by construction" is true.
- **The map:** the diff against main changes only the symbol, file and migration count lines and the migration table rows. `test_archmap.py` exists in the tree and is swept by `spine-statespec`, which passed in the gate. The window printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration".
- **The 33 carried records:**
  - All 30 `CARRY_FIXED` rows are byte-equal to `<F>` and to their pinned sha256 (29 checked by script, plus `DOOR-AC10-a-5074.md` by `cmp` exit 0 and sha `d9b0f5e3…`).
  - The run-time `DOOR-AC10-banner-r2-5128.md` equals `<F>`'s copy, sha16 `199b3142372c7082`, last line `SAFE`.
  - The doors README maps back to the package file and to `PIN_README_DOORS` (`3e61a717…`) once the basename and sha16 are put back, each found once.
  - The makers README equals the package file.
- **The package pins:** banner `edc11266…`, entry `03f78a5f…`, message `d4032b7e…`, READMEs `3e61a717…`/`b8492eee…`, resolver `84eeedcf…`, filled message `b47ee0a4f52f752c…`. Each equals its pin.
- **SUMS:** all 61 rows match (19 at the tip, 30 sources in `<F>`, 12 package files).
- **The banner:** re-wrapped as the window wraps it (`textwrap.fill`, width 78, `> ` prefixes) with `__BANNER_DOOR__` filled, it equals the inserted block exactly (True). Unwrapped, it equals the filled banner text (True). 126 lines.
- **The entry:** the 6 appended lines `cmp` equal to `log-entry-landing-ac10.txt` (exit 0).
- **The message:**
  - `git log -1 --format=%B` is 20,932 bytes and the filled file is 20,931; the extra byte is the trailing newline `%B` adds. The raw body (`git cat-file commit HEAD | sed '1,/^$/d'`) is `cmp`-equal to the filled file (exit 0).
  - "This landing's base is main at 89416c7b7." occurs once. With `__BASE_SHA__` restored the sha256 is `d4032b7e1a50515d…` = `PIN_MSG`.

## Item 3: the banner, the message and the entry against the bytes. Holds.

- **The unit in its own words:**
  - The witness opens `"""AC-10 — a worker killed at each of the five kill points, on both governed / wires, and the recovery that must follow.`
  - 0130's line 1 is `-- 0130 — AN AMBIGUOUS SEND RECONCILES OR RESENDS ONCE (AC-10; §5.6/B-14).`
  - "SEALED — PENDING" is at the witness's `:13`, and the notice-level rail exclusion at `:101-109`.
  - The symbols exist: `SEND_UNKNOWN_SECONDS = 60` (`send.py:1819`), `RESENDS_ON_AMBIGUITY = 1` (`:1841`), `RECONCILIATION_WINDOW = timedelta(minutes=15)`, `mark_ambiguous`, `reconcile_ambiguous`, `worker._dispatch` (`worker.py:858`) and `FOR SHARE` (`send.py:2023`).
  - The two refusal counters: `except (CheckViolation, RaiseException)`, with `_RESEND_GUARDS = ("delivery_resend_is_live", "delivery_resend_is_once")` counted `refused` at warning and anything else counted `refused_other` at error.
  - The "no cap and no timeout" and "accepted_at at the reconcile" ponytails are at `send.py:1888-1896`. `SEED = 20261011`. 17 `def test_` methods.
  - The CMMS witness is at `test_workorder.py:229`, and the branch adds 0 non-comment lines to that file.
  - PS-104 and PS-105 are new, with no duplicate PS number.
- **The net diff:** `diff --numstat a2eed0dfb dd03c699c` gives `19 files +2819 -43`. Every per-file pair in the message matches. `rev-list --count` gives 37.
- **The floor table:** 400/301/151/148 sum to 1,000. It appears at `DOOR-AC10-a-r6-5074.md:109`, `DOOR-AC10-b-r6-5075.md:90` and both round-5 reports (`a-r5:133`, `b-r5:106`).
- **The ALWAYS count:** 110 = main's 107 + 0130's 3. The map row for 0130 reads `| 0 | 3 | 1 | 0 | 0 |`. Main's HARDENER-1 entry "had expected 108" is at main's register `:756` ("moves the anchor to 108").
- **The map:** "moves its two count lines" is true. The files line (164 → 165) and the migrations line (129 → 130) are equal on both sides and move only on regeneration. The symbols line takes the branch's 496.
- **Round 7's delta:** `77b93485c..436acf0de` is 0130 `+4 −2` and the register `+20`, and from `BEGIN;` to the end 0130 is byte-equal. Round 9's delta is the register `+2 −0`.
- **Entry 33:**
  - `<H>` STATE `:1729` opens "Added to his next batch — item 9, the register's numbering", the landing number "assigned by the hand in landing order".
  - Main's copy of the STATE file is 427 lines.
  - The landed register keeps `## 32 (provisional)` at `:762`, with the dated line at `:766`: "Numbered **33** at landing … the hand's assignment".
  - All three texts call the number the hand's.
- **The order sentence:**
  - STATE `:1826` opens "- *(04:01 IST) **Added to his next batch — item 13".
  - `:1834` opens "- *(04:25 IST) **R-1 IS HELD for the founder".
  - No later line moves the hold. The only later R-1 lines are `:1838`, `:1840`, `:1842` and `:1856`, and `:1856` reads "R-1 stays HELD for the founder (item 13".
  - `git -C <S>/r1-5/clone6 diff --cached --name-status` lists 11 `A` paths, all under `exchange/`, with no code, register, map or contract path among them.
  - At HEAD, `ls-tree HEAD -- exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md evidence/doors/mb-1-2026-10-12 | wc -l` gives 0, and `grep -c '^## 32a'` gives 0.
- **The window's controls:**
  - `dryrun14/control-r1-held.txt` ends "REFUSE: main already holds R-1's records (exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md): the texts say R-1 is held".
  - `dryrun14b/control-banner-input-r2.txt` reads "REFUSE: the banner already names exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md".
  - Both strings are byte-unchanged in the window (`:160`, `:95`).
- **Batch item 50:** `<H>` FOUNDER-BATCH `:355` is `### 50 — AC-10 round 2: …`. Main's copy is 200 lines and holds no item 50.
- **The basis and rule 36:**
  - All 17 cited lines open as cited on main at `89416c7b7` (`RULINGS_2026-10-11.md:33` "**Ruling 242 — …", `RULINGS_2026-10-13.md:21` "**265 — …", `:51` "**276 — …", `RULINGS_2026-09-12.md:262` "## 13. …", and the 13 others).
  - The 10-13 file's sha256 on main is `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`.
  - No ruling numbered 259 or higher is the basis except 265 and 276 as the delegation. Ruling 259 is cited only for the migration number, and it is on main.
  - AC-10 is the tenth of the sixteen `| **AC-n** |` rows (`MERGED_FLOORS_PROPOSAL.md:53-68`, AC-10 at `:62`), and the two quoted phrases are in that row.
- **Ruling 241:** no words of his appear in quotation marks anywhere in the three texts. The basis line paraphrases ruling 242's operative clause. On one descriptor, see A10.

## Item 4: accounts of refusals are copied. Holds.

Every quoted heading and verdict was found verbatim by script in the carried bytes:
- `a-5074:5` "**Verdict: REFUSED, on one blocking finding.**" and its B1 at `:137`;
- `b-r2-5075:134`;
- `a-r7-5074:5` and `:171`;
- `b-r8b-5075:7`;
- `banner-5120:165`;
- `banner-r3-5120:126` and `:136`;
- `CI-331:72`;
- `records-5127:325`.

For the CI door's claim line, see A5.

**§4.8b, against the advisory labels in each report:**
- `records-5127`: A1–A7. A2, A4 and A5 are taken. A7 is taken in part and otherwise left. A1 (`:329`), A3 (`:340`) and A6 (`:351`) are left, each quoted verbatim.
- `CI-331`: A1–A6. A1 is taken. A2 (`:93`, a fragment of the line), A3 (`:96`), A4 (`:99`), A5 (`:102`) and A6 (`:105`) are left, and A3–A6 are quoted as whole lines.
- `banner-r4-5120`: A1 (`:153`) is left and A2 (`:157`) is answered.
- `banner-5128`: A1–A6 and A8 (`:253`–`:279`) are taken, and A7 (`:276`) is left, quoted verbatim.

**The texts' own claims about the refusals:**
- "each cured in the next round, the same door signing" holds: `a-r2-5074:5`, `b-r3-5075:5` and `a-r8-5074:5`.
- "Door 5075's round 7 signed with four advisories" holds: A1–A4 at `b-r7:101-108`.
- The ruling-123 "— NO" count is 2 in `b-r6`, 1 in `b-r7` and 1 in `b-r8b`.
- Every round tip named in the message is an ancestor of `dd03c699c`, and each is named in its round's reports.

**The hand's rule of `STATE:1830`:** no count, scope or summary of a refusal sits beside a door's name in the banner, the message or the entry. What is there:
- bare "refused round one/two";
- headings copied verbatim;
- counts of carried records ("the three refusals as history"), which 5127 left as its A1.

## Item 5: the trailers. Hold.

- `git interpret-trailers --parse` returns `Landing-Basis`, `Claude-Session` and `Co-Authored-By`, exit 0.
- They form one unbroken final paragraph with a single blank line above it.
- `Claude-Session: https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3` matches exactly (count 1).
- `Co-Authored-By` names Claude Fable 5.1 with the no-reply address.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <C>/evals/check_landing.py --message <L>/dryrun15c/land-msg-ac10.filled-89416c7b7.txt` exits 0 and prints "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — the sixteen floors' lists stand as ratified; …".

## Item 6: rule 38. Holds.

- **Every door report the texts cite by name is carried:** doors 5074, 5075, 5120 and 5128 (rounds 1 and 2), 5127, and the CI door. A grep of all five texts for `DOOR-…md`, "door NNNN" and "#NNN" finds no other door.
- **Cited but not carried, and each said so in the texts:**
  - door 5075's original round 8. Its sha256 is `7df9dcfc3189b435…`, and main's guard returns raw `['email']`, net `['email']`, so it cannot be carried. Its words ride in 8b, and the verdict, the RULING 123 line and the last line are equal in both;
  - maker rounds 1, 2 and 10–15c. `<F>` holds 19 `M-AC10-*` files: the 7 carried and these 12;
  - STATE `:1729`, `:1826` and `:1834`;
  - FOUNDER-BATCH `:355`;
  - SUMS.
- **The texts' runs** rest on carried round-6 reports ("current corpus 130 hashes and repeat verified" is in `a-r6`, `b-r6` and maker r6).
- **The hand's records-door reports of earlier landings** (5119, 5125) are neither carried nor on main. The texts cite none of them and rest on none of them.

## Item 7: one open PR, and PR = commit. Hold.

- `gh pr list --state open --json number,title` gives only #332, with a title equal to the commit subject (`test` exit 0). Re-read at close: `[332]`.
- The PR body equals the message without its subject line, apart from trailing newlines: the body ends `\n\n` and the message `\n`.
- At my first read `mergeStateStatus` was `BLOCKED`; at close it is `UNSTABLE`.
- The one review is by `libration-door`, `COMMENTED`, on `4ea60985…`.
- `gh pr diff --name-only` gives the same 54 paths (`diff` exit 0).

## Item 8: the check runs, by the raw API

At 10:14:58 IST, every run read `completed`. Eleven runs:

| run | status | conclusion |
|---|---|---|
| AI code review (advisory) | completed | success |
| success-condition (the oracle) | completed | success |
| the door (libration-door) | completed | failure |
| the deterministic checker | completed | success |
| shard 1 of 6 | completed | success |
| shard 2 of 6 | completed | success |
| shard 3 of 6 | completed | success |
| shard 4 of 6 | completed | success |
| shard 5 of 6 | completed | success |
| shard 6 of 6 | completed | success |
| console witnesses (vitest) | completed | success |

So 10 succeeded and the door's run failed. At my earlier reads, shards 1 and 2 were `in_progress`, and the oracle and the AI review had not yet appeared.

The door's review, copied verbatim:

> **libration-door — records door, exit 2 → COMMENT**
>
> # Records door — 89416c7..4ea6098
>
> ## THE DOOR COULD NOT JUDGE
>
> exit 2 — this is not a verdict and the workflow posts it as a COMMENT, never an APPROVE or a REQUEST_CHANGES.
>
> **Reason:** the diff is 859,932 bytes, over the 800,000-byte cap this door can read whole; it needs a door with a human hand

It is a could-not-judge, not a refusal, and it has no blocking ground. `gh pr diff 332 | wc -c` gives 859,220 bytes, also over the cap.

**The gate's capture.** It is `<L>/land-capture-ac10-r15.txt`, not the file the brief names (see A3):
- `== RESULT: GREEN ✅ ==` at `:645`;
- `BINDING HOLDS` twice (`:61`, `:646`);
- one landing control and one result;
- index tree `ede11b757db9340b761fa783e472d610089ee52f`, equal to `HEAD^{tree}`;
- `pr/332`;
- "This gate ran Python 3.14.3".

## Item 9: fictional data. Holds.

- I ran main's `pii.py`, copied to my scratch, over every added line: 8,489 lines in 54 files.
  - Raw `['email']`, net `[]`.
  - Only `DOOR-AC10-b-r7-5075.md` and `M-AC10-5021-round7-report.md` return anything, each from 1 occurrence of the trailer address, and each gives `[]` once it is set aside.
  - The message gives raw `['email']` from 1 occurrence, and net `[]`.
- **The account-name class:**
  - It appears in the maker reports 2+2+1+2+2+1+1 = 11 times, and once in `DOOR-AC10-a-5074.md`. I counted with `grep -o` and do not print it.
  - It appears 0 times in the banner, the entry, the READMEs and the message.
  - The makers README's "eleven" and "288 files" are true (`banner-5120:212`).
- No `-` line carries ⌁ or ⚑ (count 0).

## Item 10: left as found. Holds.

- `<C>`: porcelain 0, HEAD `4ea60985…`.
- `<H>`: porcelain 0.
- Nothing of the hand's was deleted. `<S>/5130/` is removed and confirmed gone.

**The heart of this round: doors README `:3` against the commit. True.**
- "copies this file and twenty-four reports" is true: 16 + 4 + 2 + 1 + 1 = 24 reports land, plus the README.
- Every item in its not-carried list is true as said.
- No carried record claims a carry the commit lacks. Every "carried" in the five texts names a file that is in the commit. Every "not carried" names one that is neither in the commit nor on main.

## BLOCKING

**None.**

## Advisory

- **A1. Four carried refusal reports have save headers that summarise the refusal in the hand's words.**
  - The headers:
    - `DOOR-AC10-records-5127.md:1`: "REFUSED on one false sentence in a carried README — its B1; the CI door refused on the same sentence; everything else holds; seven advisories";
    - `DOOR-AC10-a-r7-5074.md:1`: "REFUSED on the window's unanchored origin check";
    - `DOOR-AC10-banner-5120.md:1`: "REFUSED on the landing order: …";
    - `DOOR-AC10-banner-r3-5120.md:1`: B1 and B2 retold.
  - A fifth sentence of the same class is in `DOOR-CI-331-libration-door.md:1`: "its ground is the same sentence records door 5127 refused".
  - Each summary is accurate against its door's text, and each sits above the disclosure that the text below is the agent's own.
  - Why this does not block: the brief scopes the rule of `STATE:1830` to the three texts, earlier records doors (5119 r2, 5132's A7) treated save headers as provenance notes, and this is the first landing to carry refusal reports.
  - Still, the form "on one false sentence" is the one the rule names. The orchestrator should say whether the 04:13 rule reaches save headers before the next landing carries a refusal.
  - The 5127 header also keeps "landed as 9e5482f0", the wording door 5128's A6 cured in the README.
- **A2. The CI door could not judge PR #332, and its check run concluded `failure`; `mergeStateStatus` is `UNSTABLE`.**
  - Under ruling 28 a could-not-judge does not block, provided the oracle is green and two checkers that built none of it signed. Here the oracle is green, and doors 5074 and 5075 signed at `dd03c699c`.
  - §4.6(3)'s text still asks for the door's most recent review to be an `APPROVE`. Reconciling the two is the hand's job, not mine.
- **A3. The brief misnames the capture and misstates its own size.**
  - `<L>/land-capture-ac10.txt` is PR #331's gate (`pr/331`, 05:42). This landing's capture is `land-capture-ac10-r15.txt`.
  - The window's READY line still names the old path.
  - The brief is 12,475 bytes, not 12,384.
- **A4. Doors README `:3`'s not-carried list is not complete for what the texts name.**
  - It lists the SUMS file, a scratch file. It does not list:
    - the window and the resolver, scratch instruments the texts name by role ("The window refuses a base that carries MB-1…", "the resolver now refuses unless hunk 4…");
    - the merge probe `d7e6c0bd2`, on which round 6 ran. `cat-file -t` fails for it in both `<C>` and `<H>`.
  - Not false, in the sense of 5127's A5.
- **A5. Three quoted spans differ in form from their sources.**
  - The CI door's claim line is quoted as “Claim: "…"”. The source (`CI-331:74`) is `- **Claim:** "…"`: same words, emphasis markers dropped, not a byte substring.
  - The CI door's A2 is left but quoted only by its final bold span, “**could not judge.**”, not by its whole line (`:93`).
  - The texts call door 5128's A2 taken, but its fourth sub-point (§4.8b's "and why") is still unapplied for most of the left advisories.
- **A6. Door 5128's round-2 advisories are not named taken or left in the texts.**
  - That report (A1–A4) is the run-time carried banner-door report, and the texts were fixed before it was written. It is carried, and it is SAFE.
- **A7. The dates are the package's.**
  - Both READMEs say "Written by maker 5021 on 2026-10-13". The SUMS header dates the ninth cut "rounds 15, 15b and 15c, 2026-10-14", and the commit is dated `2026-10-14 09:46:54 +0530`.
  - This is the class of 5127's A3 and the CI door's A6, which the texts leave.
- **A8. "37 commits by maker 5021" rests on the branch, not the commit objects.**
  - All 37 carry the session's git identity. 33 have this session's trailer and 4 have another local session's.
  - The texts leave this as 5127's A7.
- **A9. The texts state some product behaviour more broadly than the code.**
  - "a row still ambiguous after its one resend opens a last-inch task under the reason `outcome_unknown`" is stated without condition, though `restore_reach` is narrower. This is the CI door's A3, which the texts leave and quote with "the code is narrower:".
  - The floor table credits "the maker's runs" of rounds 5 and 6, which rests on maker round 7's word. This is the CI door's A4, also left.
- **A10. A ruling-241 reading.**
  - The message's descriptor for ruling 131 ("a person whose outcome is unknown is reached by a human under a true word") follows that ruling's heading on main and echoes the selected option's label.
  - It is not in quotation marks. I read it as a heading descriptor, not a quotation of his words.

## Could not verify

- **The code's behaviour.** I ran no module, and the code doors signed the code.
- **The merge probe `d7e6c0bd2`.** It is absent from `<C>` and `<H>`. I rely on the round-6 reports for it.
- **Whether each door and maker built none of what it judged.** I can read the agent identities only from the reports' own words.
- **The model that served the CI door.** Its could-not-judge review carries no meta line. I read no `gh variable list` and no branch protection, neither being among the brief's reads.
- **Hold-close paraphrase inside the 33 carried records,** beyond name and guard scans.
- **Whether 33 is his numbering.** Batch item 9 still waits on him.
- **The window's real run,** beyond its output file and the commit it produced.

SAFE
