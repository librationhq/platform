*Saved verbatim by the orchestrating hand from door 5144's round-1 SubagentHandback message (the fresh banner door on MB-1's round-12/12b package: REFUSED; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:36 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: a text-only refusal under ruling 280 (two tokens); the cure is maker 5092's round 13, read by this door's round 2; this report is carried as history if the cap allows, else named as not carried.*

# DOOR 5144: fresh banner door on MB-1's landing package (maker 5092's round 12, re-pinned as 12b), read whole

I built none of MB-1, its package or any round of its cure, and I had read none of it before this run. I worked report-only. I wrote only under `<S>/5144/` and deleted it at close (`test -e` exit 1). I ran no fetch, made no gh write and ran no window on the package's stand-ins. I made one dry run, of a copy of the window, on my own copy of stand10. I opened no walled path.

## STATE
- **Clock** (`date`, IST, 2026-10-15): opened 18:15:28; dry run 18:21:20–18:21:30; closed 18:35 (H at close: `d0673da15`, porcelain 0).
- **Load** (`sysctl -n vm.loadavg`, 1-minute): 4.35 before the setup, 3.86 before the dry run, 3.51 before `check_landing`.
- **H at open:** `81b79ec96`, branch `claude/libration-phase-1-784211`. Porcelain 3, none mine: the cost ledger (M), `DOOR-ENGINE-package-5147.md` (??) and `M-MB1-5092-round25-report.md` (??).
- **H at 18:32:** `d0673da15`, porcelain 0. `git diff --name-only 81b79ec96 HEAD` lists five paths, all records: the cost ledger, STATE, 5147's and 5149's reports, and round 25's report.
  - My carry check re-run at that HEAD: 14 of 14 pins hold (9 rows and 5 originals).
- **clone4:** `81c81be3d` (#335's commit) on its land branch. I read it only with `--git-dir … --no-optional-locks`.
- **What I wrote, all under `<S>/5144/`, all deleted:**
  - a read-only git wrapper for clone4;
  - three check scripts (the carry, the quotes, the guard);
  - `cp -Rp` copies: stand10; a stand-in H (H's four rows, the five originals, and `DOOR-STAGING1-records-5142.md` saved as `DOOR-MB1-banner-5144.md`); and the package inputs (the resolver, the texts, the ledger, `carry/`);
  - a window copy, differing on lines 32–33 (L, H) only;
  - two filled messages;
  - a scratch git repo for diff sizes;
  - the captures.

## The package as measured
- **Pins** (`shasum -a 256`, `wc -l`; all as the brief gives them):
  - window `e735d3d00409df52` (362 lines);
  - message `d3aa590e47b0f876` (39);
  - banner `d583e8b4a3725683` (1 line, 6,152 bytes);
  - entry `3f7ad8c6d6e75a16` (6);
  - doors README `32a4fe40345c4cc8` (30);
  - makers README `3bfecec9004a802d` (22);
  - resolver `8c58b927a848b40b`;
  - ledger `4029e04ebed11732`;
  - descriptors `b7dcb92be6a3dfa5`;
  - SUMS `50b4c7819d613d35`.
- **SUMS:** all 35 entries recomputed (sha256, lines, bytes): 35 OK.
- **The window against round 12:** `diff r12/free-tree-window-mb1.sh free-tree-window-mb1.sh` gives lines 43–44 (PIN_MSG, PIN_README_DOORS) only, `cmp` 0 against `WINDOW-DIFF-r12b-vs-r12.txt`.

## 1. Records door 5136's B1–B3
- **B1, cured.** README :3 names as not carried door 5113's report, door 5126's rounds 1, 2 and 3, and records door 5136's report. Each is in H and none is in the carry.
  - Every door number in the five texts is either carried or named as not carried: 5073, 5080, 5087, 5088, 5092, 5113, 5126 and 5136.
- **B2, cured.** Each heading below is pasted verbatim:
  - 5113's B1 (:122, its label outside the quote) in the entry and the message;
  - 5113's verdict line :13 (its first sentence) in the message and the banner;
  - 5126 round 1's B1 and B2 (:183/:185) in the banner, the entry and the message;
  - 5088's (copy :153/:155), whole, in the banner and the message;
  - 5126 round 3's B1, whole in the message; it is at round 5 :16;
  - 5136's three bold headings (:171/:173/:175), once each in the message and the doors README.
- **B3, cured.** README :18 reads "the fresh banner door (ruling 237, …:13)" and "this package as maker 5092's round 12 left it" (see A3).
- **Descriptors:** `python3 -I -B descriptors_5092.py <L>` gives `4 descriptor(s), 0 failing; package round 12`, exit 0.
- **The sweep:**
  - 0 hits each: "the other three", "four of its", "read the cure in its round", "rule-36 finding" and "three hundred";
  - "5144": 0 in the texts and 0 in the window;
  - "first finding under": 2 (A1).

## 2. The carry
I measured with `carry_check.py`, which parses CARRY_FIXED and ORIG_FIXED from the window and prints no value.
- **The nine fixed rows** are at their pins with their pinned last lines:
  - a-5087 copy SAFE, a-r2 SAFE, b-5088 copy REFUSED, b-r2 SAFE;
  - r4 SAFE (140 lines), r5 SAFE (116 lines);
  - the three maker and investigator copies, with no last line pinned (`-`).
- **The five originals** are each at the sha256 its copy's line 1 names (True ×5).
- **Each copy** is line 1, a blank line, and the original with exactly these spans replaced (a line-level diff, one span per changed line):
  - a-5087: 1 home path → `<HOME>`;
  - b-5088: 1 email-shaped span → `[address redacted]`;
  - 5073: 1 email-shaped span → `[address redacted]`;
  - 5080 round 1: 1 email-shaped span; 1 ten-digit number (it holds 55501; its country code is not 1) → `[number redacted]`; 1 home path and 1 encoded home path → `<HOME>`;
  - 5080 round 2: 1 home path → `<HOME>`.
- **The account name** (`basename "$HOME"`, counted, never printed):
  - 0 in each of the nine rows, both READMEs and the five texts;
  - the originals hold it 1, 0, 0, 2 and 1 times.
- **H's committed blobs** equal the four H rows and the five originals (`git diff --quiet HEAD`). `35ffbfaad` is an ancestor of the branch H is on, so 5136's A7 now holds.
- **Counts:**
  - 12 carried: 8 under doors (with the README and the fresh report), 4 under makers;
  - staged 43 = 30 + the ledger + 12, that is 33 added and 10 modified;
  - 5 byte-equal (a-r2, b-r2, r4, r5, the fresh report) and 5 labelled copies.
  - The message (:7, :11), the banner, the entry and both READMEs give these counts, and each holds.

## 3. The window as code
- **Syntax:** `bash -n` exit 0.
- **The base** (:122–149, :206): on main; HEAD and the remote's main both equal EXPECT_BASE; a clean tree; no MERGE_HEAD; the tip present and equal to any ref of the branch; BASE0 an ancestor; the tip not on main; no PR open.
- **The remote:**
  - the configured URL is exactly one and anchored (:125);
  - the fetch URL, expanded, is anchored outside DRY_RUN (:126–133);
  - every pushurl is anchored (:136);
  - no pushInsteadOf rule (:137);
  - push = fetch (:139).
  - Controls 5, 6, 10 and 12 refuse.
- **The order guard** (:172, :323): the literal equals both the first wrapped line of `<S>/5100/land/banner-staging1.txt` (my `textwrap.fill` at 78) and `35ce008d8:fix_plan.md:19`, which sits under the anchor at :17.
- **On 35ce008d8:**
  - AC-10's and STAGING-1's register headings appear once each;
  - MB-1's addition (203 lines, 32,865 bytes) appears 0 times;
  - no `## 32a` and no `## 35`;
  - the last migration is 0131;
  - no MB-1 evidence;
  - the ledger is `e8deb960…` = PIN_LEDGER_MAIN;
  - RULINGS_2026-10-13 is `47597089…` = PIN_RULINGS13.
- **Rule 36:** all 13 CITES lines open as cited at 35ce008d8 (`git show 35ce008d8:<f> | sed -n <n>p`), including `RULINGS_2026-10-11.md:13` "**Ruling 237 — ".
- **The resolver,** read whole:
  - the register: HEAD's register is a prefix, then the addition once, with its five headings once each;
  - the map: drops only count and Total lines, keeps every migration row, and is regenerated;
  - the contract: moved keys are taken per side;
  - any other shape refuses.
- **The ledger:** five lines, three rows and the counts are asserted (:280–290). Then `test_capability_ledger` runs on a copy of the index with the walled paths excluded (:309).
- **The carry:** each file is copied and `cmp`-checked; the account name refuses (:299); a README or the banner door's report must be raw-clean (:298).
- **The by-name guard:**
  - the regex admits `DOOR-MB1-banner-5144.md`;
  - every CARRY_FIXED basename (:82–84), `README.md` (:85) and rounds 2 and 3 of 5126 (:86) refuse;
  - 5113's report and 5126's round 1 refuse on their last line (:80).
- **The cap:**
  - `MAX_DIFF_BYTES = 800_000` is at `tools/door.py:167` (one match; the blob `5cabdec6e25d` is the same on main, at the tip and in stand10);
  - the window measures `git diff HEAD -- . ':(exclude)evidence/captures/'`, as door.py's :366–368 do, and refuses a diff over the cap (control 21).
- **The banner and the entry:**
  - the banner: one fill, wrapped at 78 with `> `; list, heading, quote, fence and table openings refused; no at-sign; inserted under the anchor and nowhere else;
  - the entry: 6 lines, append-only;
  - the residue: the staged set plus 2.
- **Refusals before the first write:** every refusal of inputs, base, origin, order, ledger, rule 36 and PR comes before the first write (the merge at :218; under DRY_RUN, the mktemp at :211). Checks that need the merged state come after it. In a real run, a failure there prints the trap's discard line (:209), as message :35 says of the cap.

## 4. The texts against the bytes
- **Net diff:** `git diff --shortstat a2eed0dfb db89321a7` gives `30 files changed, 5629 insertions(+), 143 deletions(-)`, with 21 A and 9 M.
  - Every per-file figure in message :5 matches `--numstat`.
  - The 19 evidence files are +3990 −0 (6 doors, 13 makers).
- **Commits:** `rev-list --count` gives 23. Authors: 22 under the hand's git identity and 1 Codex (`474625022`).
  - That pick's last line is the `(cherry picked from commit ed1a78abb…)` the message gives.
  - `origin/claude/mb1-recut-5080` is `db89321a7` in clone4.
- **The code at the tip:**
  - `receipt_door.py` is 306 lines. Its docstring gives:
    - the HMAC over (campus, report), 43 characters of base64url;
    - one `refused_page()` and an `unavailable_page()`;
    - "Nothing here writes";
    - what the page never shows, and the two filled slots, each through the register and escaped;
    - the session-secret key and F-6.
  - `app.py`:
    - `@app.get("/r/{receipt}")` is served by `report_read` (:505–540);
    - `create_report` mints a receipt only `if synthetic` (:637–639);
    - main's `@app.get("/api/reports/{report_id}"` (:522) is gone.
  - `test_member_door.py` is 658 lines with 6 tests.
  - `ReportPage.tsx:197` links `/r/${receipt}`.
  - `ride_back.py:120` reads `DRAFT_MARK = "DRAFT, not locked"`.
  - On main, `design/ACCESSIBILITY_MATRIX.md:29` names the GET `/api/reports/{report_id}`.
- **The ledger rows (ruling 125):** my dry run asserts "lines 113, 114, 222, 230 and 238 only; … AMBER 60 → 61, RED 63 → 62".
  - `4c1673778ab28a3f` appears in both round-2 reports.
  - The banner's MB-2 clause is row J-1.interrupted's own.
- **Entry numbering:** H's STATE:1729 is batch item 9, and main's copy is 427 lines. `4de20a160` says "numbers 33 at landing" and `35ce008d8` says "numbers 34 at landing".
- **The basis:** 144 (`RULINGS_2026-09-30.md:154`), 265 and 276 (`RULINGS_2026-10-13.md:21`/`:51`) and 13 (`RULINGS_2026-09-12.md:262`), all on main.
  - Rulings 280, 286, 287 and 290, and the 2026-10-14 file: 0 hits in the texts.
  - `#326` is `e397136c5`: it adds `RULINGS_2026-10-11.md` and is an ancestor of main.
  - `#329` is `89416c7b7`: its six paths are the rulings file, its records, fix_plan and the log.
- **Ruling 241:** the only founder words quoted are 144's option sentence (my quote lookup; the window asserts it once in :154–157).
- **Rule 38:**
  - every evidence path the texts name is carried, but one (B1);
  - every uncarried door report is named;
  - maker 5092's list misses two reports (A2).
- **#335:** `gh pr view 335 --json state,createdAt,closedAt,mergedAt,headRefOid` gives CLOSED, created 11:36:09Z, closed 12:03:56Z (17:33:56 IST), mergedAt null, head `81c81be3d`. `land-capture-mb1-r10.txt:645` reads `== RESULT: GREEN ✅ ==`.
- **Quotes:** my own `quotes_5144.py` found every quoted span (NOT FOUND 0). Each attributed span sits in the report it is attributed to. Its sources:
  - the carried rows and copies;
  - the five uncarried reports;
  - main's rulings and matrix at 35ce008d8;
  - the tip's code and register;
  - the pick's body.

## 5. The controls, the dry runs and the expected diff
- **Controls** (`controls-run-r12.txt`): the 23 controls and the c-date pair each end `exit 1`. I grepped 22 refusal fragments in this window and 0 are missing. They ran on round 12's window, which differs from this one on lines 43–44 only.
- **The maker's dry run** (`34fe6909f567e65a`): exit 0, 746,353 bytes. `diff` of round 11's second run against it reproduces `DRYRUN-DIFF-r12-vs-r11.txt` (`cmp` 0).
- **My dry run,** on the 12b bytes:
  - **Setup:** stand10's copy at `3e19db3f4`; the stand-in report is 25,433 bytes over 240 lines and named `DOOR-MB1-banner-5144.md`, so the name rule ran without the DRY_RUN admission.
  - **Result:** exit 0, with "Ran 3 tests … OK".
  - **Against the maker's run,** five lines differ:
    - the report's name;
    - the doors README, `32a4fe40345c4cc8`;
    - the test time;
    - `diff: 746489 bytes`;
    - the fix_plan block's sha.
  - **The difference,** +136 bytes, is +148 for the README and −12 for the name, which is 3 bytes shorter in each of four places.
- **The expected real diff:**
  - **The carry:** the 11 fixed carried files and two READMEs measure 191,972 diff bytes in a scratch repo (core.abbrev 7). That is the maker's 191,824 plus 148.
  - **The arithmetic:** 761,123 − 231,847 + 191,972 − 66 + 490 = 721,672.
  - **A report's share:** a report of N bytes over L lines at the fresh door's path adds N + L + 262 (25,935 measured for the stand-in).
  - **Cross-check:** 746,489 − 25,935 + 1,115 = 721,669. The 1,115 is the maker's stand10 offset.

## 6. The guard, the trailers, check_landing and the wrap
- **The guard:** `scan_5144.py` ran `pii.py` (blob `f1fca34ef766`, the same on main and at the tip).
  - The filled message is raw `['email']`, net `[]`.
  - The banner, the entry, both READMEs, the five copies and the four H rows are each raw `[]` and net `[]`.
  - SSH spellings 0 and account 0 in every file.
- **Trailers:** `git interpret-trailers --parse` on my fill gives exactly Landing-Basis, Claude-Session and Co-Authored-By, contiguous at :37–39 after the blank :36.
- **check_landing:** `PYTHONDONTWRITEBYTECODE=1 python3 -P <stand10 copy>/evals/check_landing.py --message <fill>` exits 0 and prints the basis. The fill has base `35ce008d8` and `…/DOOR-MB1-banner-5144.md`. The checker's blob `4f6e7c3047bc` is main's.
- **The wrap with the 5144 fill:** 85 lines + 1 blank, longest 78, bad `[]`, no at-sign, pii `[]`.

## BLOCKING

**B1. The message cites door 5087's round-1 report at a path the landing does not create.**
- **The sentence.** `land-msg-mb1.txt:14` reads "Ordinary door 5087, round 1 on 98d3f142b (evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-5087.md): …".
- **Where the report actually lands.** Since round 11 that report is carried only as the labelled copy `evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-5087.redacted.md` (CARRY_FIXED :55; message :11; doors README :7 and :12).
- **Not in the commit.** `DOOR-MB1-a-5087.md` is not among the 12 `carried:` lines of my dry run, and it is not one of the 30 branch-side paths.
- **Counts** (`grep -o`):
  - the plain path appears once in the message and 0 times in every other text;
  - in `r10/` it appeared twice, which was true then, when the file was carried byte for byte;
  - `r11/` and `r12/` each keep one stale copy.
- **What a reader meets.** A stranger who follows it in the commit finds nothing. The parenthetical says a byte-equal file is carried where a labelled copy is.
- **The cure.** The quoted words are in the copy, so the cure is one token, `.md` → `.redacted.md`, with PIN_MSG, the fills and SUMS re-pinned. The commit message is not in the diff, so the cap does not move.

**B2. The entry's last sentence is false: "The landing message carries every ruling it cites with its line." (`log-entry-landing-mb1.txt`, line 6).**
- **The exception.** Message :27 cites ruling 241 ("the hand reads as outside ruling 241's withholding") and gives no line for it anywhere. Every other ruling the message names outside a quotation has its line: 13, 64, 89, 123, 125, 144, 235, 237, 265 and 276 (my scan of the message with quotations masked).
- **Rule 36 holds.** Ruling 241 is on main at `exchange/RULINGS_2026-10-11.md:29`. Only the sentence is false, and the window's CITES does not check 241.
- **Precedent.** Door 5147 refused the same sentence in the engine's texts on the same reading (`DOOR-ENGINE-package-5147.md:136`).
- **The other reading.** If "it" is read as the entry, the sentence is true, but its grammar names the message.
- **The cure.** Give ruling 241 its line in message :27 and a CITES row (`"**Ruling 241 — "` at :29), or make the entry say "every ruling this entry cites".

## Advisory

- **A1. "first finding under" counts 2, not the 0 the brief expects.** Both hits are inside 5136's B2 heading, quoted whole at message :22 and doors README :25. No sentence of the hand's uses it.
- **A2. Maker 5092's list of uncarried reports is stale.**
  - Message :11 and makers README :19 name 13 reports and "this round's report once the hand saves it".
  - H holds `M-MB1-5092-round24-report.md` (round 12) and `-round25-report.md` (round 12b), and the list names neither.
  - No text rests on them; this is 5136's A3 class.
- **A3. "Round 12" is named for bytes cut in round 12b.**
  - Message :23 and doors README :18 say this door read the package "as round 12 left it".
  - Round 12 left the message at `6d201639…` and the README at `41e9f93d…`. What I read, and what lands, is round 12b's: `d3aa590e…` and `32a4fe40…`.
  - Name the cure's round exactly and bump PACKAGE_ROUND with it.
- **A4. A window check would have caught B1:** refuse any `evidence/(doors|makers)/mb-1-2026-10-12/<name>` in the filled texts that is not a carried file. My scan of the five texts and the ledger finds B1's path only.
- **A5. The maker's "N + L + 140" undercounts git's added-file header.** At this path the header is 262 bytes at abbrev 7 (measured). The maker's measured totals are right, and the gap is immaterial to the room.
- **A6. The run site.**
  - clone4 sits on #335's branch at `81c81be3d`, so the real run needs a fresh clone of main.
  - If RULINGS-2 lands first, the base moves and the window's own measure binds.
  - The CI door could not judge #335 at 761,123 bytes; this landing is about 742,000 with this report (19,799 bytes, 239 lines: about 20,300 diff bytes; 78,000 under the cap).
- **A7. For the hand.**
  - Ruling 237's option text (`RULINGS_2026-10-11.md:13`, on main) says what follows a refusal after the fresh door. Read this refusal against it and against ruling 280 (not on main); I do not judge that.
  - Both grounds are text-only; the window, the carry and the guards hold.
- **A8. My own slips.**
  - One `cd` inside a read-only chain (the SUMS check). It failed on the SUMS format, and I re-checked by script.
  - Two zsh errors on reads that I re-ran: an `echo =====`, and a `"$B:exchange"` modifier.
  - One `git --git-dir=<L>/stand10/.git --no-optional-locks status`. Without a work tree it compared stand10's index with H's files and printed 276 lines. Nothing was written.
  - One `git grep -c` of the account name over main's whole `evidence/` at the tip. It printed per-file counts and basenames, no value, before I narrowed it to the branch's added lines.

## Could not verify
- **The real run on the real base.** Only #335's commit (door 5136) and the stand10 dry runs witness the merge, the resolver and the cap there. The 1,115-byte stand10 offset and #335's components (231,847; 6,514; 3,019; 6,448) are the maker's measures.
- **Controls 1–23:** I did not re-run them. I checked only that their strings are the window's own.
- **Three message claims:** "made by maker 5080" for the 22 commits; "A9 … handled by the appeals' round 15"; and who closed #335 (gh gives the time, not the actor).
- **The code's behaviour** beyond its own account and the route lines. The only test I ran was the ledger test inside my dry run.

REFUSED
