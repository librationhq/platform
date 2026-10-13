*Saved verbatim by the orchestrating hand from maker 4976's round-15 SubagentHandback message (the appeals' landing package, the cure of banner door 5123's refusal: B1 the coverage sentence from each door's headings and the contract's per-round diffs, B2 the README sentence; A1 the round-13 report a fixed row, A2 the register's two shapes admitted and pinned by rule — proven on SB2, a stand-in built by running maker 5092's re-made MB-1 window for real — A3, A4, A6, A7, A8 taken, A5 left; the carry 45; the window 7ee6cd2b…, the resolver r15; the pinned window's full dry runs deferred while PR #330 is open, proof copies with a #330 set-aside used instead; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:26 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Door 5123's round 2 reads next; the pinned window's dry runs on SB and SB2 are re-run after #330 merges.*

MAKER 4976, round 15: the cure of banner door 5123's refusal, plus the heavy-ok addendum

Banner door 5123's refusal is cured: B1 and B2, and its advisories A1–A4 and A6–A8. A5 stays left, as you decided. The package is under `<S>/4976/land/`, and round 14's files are kept as `*.r14.*`. No branch commit; the tip stays `9d049f2f6`.

**Heavy ok arrived at 03:10, mid-round, so no run is held.**
- `test_capability_ledger` ran inside the window on SB and SB2 (green on both merged trees) and in the real-run copy, and inside MB-1's window while building SB2.
- `uptime` was read before each run; the 1-minute load was 4.13–5.27 throughout.

**R-1's PR #330 was open for the whole proof** (opened 03:10 IST, still open at 03:24).
- The pinned window refuses on it: control c0 reads "REFUSE: a PR is open".
- So (a), (b), (b with the switch), SB, SB2, the real-run copy and the carry controls ran through copies that differ from the pinned window in one line (`window-to-pr330.diff`, 2 changed lines): the open-PR count is read with `select(.number != 330)`.
- Every refusal that fires before that read ran on the pinned window itself.
- **The pinned window's full dry runs on SB and SB2 have not run.** That is a one-command re-run once #330 closes.

Nothing pushed, no fetch, no `gh` writes (reads only), nothing in H, no `cd` in a chain, no shell variable named `path`. `<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

## State
- **Opened** 03:06:21 IST. W at `9d049f2f6`, porcelain 0, 0 containers named 4976.
- **Closed** 03:24:16. W unchanged at `9d049f2f6b686cd5b13730629a3b6f7eb94cc283`, porcelain 0 with `--ignored`. 0 containers. No `dry.*`, `ledger.*` or `lt.*` directories left. The throwaway and the control clone removed. SB and SB2 porcelain 0.
- **One file in 5092's directory is not mine:** `mb1-land/round9/merge-output-mb1.txt`, mtime 03:13. My copies of 5092's window write their merge output and their ledger temp directory under `<S>/4976/land/sb2-build/`. My runs were at 03:09 (that path), and at 03:16 twice: the first refused at the PR read before any write, the second wrote to my path.

## The changed sentences, before → after

**The message** (`land-msg-appeals.pre15.txt` → `land-msg-appeals.txt`).
1. **A3 (line 5).** Inserted after "…(77 and 8).": "MB-1's 30 files and the appeals' 27 over db89321a7 share nine: the register, the map, the contract, app.py, receipt_door.py, test_disposition_preflight.py, journey 1, test_member_door.py and ReportPage.tsx; so 30 + 27 − 9 = 48." I measured the nine with `comm`; the union is 48.
2. **Line 7, the stand-ins.** "on a stand-in of this base, eight files conflict" → "on each of two stand-ins of this base, eight files conflict". The plain merge gives 8 on SB2 as well as on SB.
3. **A2 (line 7).**
   - Before: "Three files changed on both sides conflict, and one rule resolves them, each hunk's drop asserted. In the register, exchange/CHECKER_CHANGES.md, main's whole comes first, then the appeals' addition over db89321a7 whole (813 lines: …entry 36); nothing is dropped, and MB-1's entries stand once."
   - After: "Three files changed on both sides after db89321a7 are resolved by one rule, each hunk's drop asserted. The map and the contract conflict. The register, exchange/CHECKER_CHANGES.md, conflicts when main's register holds lines after MB-1's 203, and merges clean when it holds none, as MB-1's re-made package lands it (banner door 5123's A2; each shape is proven on a stand-in). Either way it must equal main's register whole, then the appeals' addition over db89321a7 whole (813 lines: …entry 36), with nothing dropped and MB-1's 203 lines and five headings once each."
4. **A7 and A6 (line 21).**
   - Before: "(the round-13 note: HARDENER-1 holds 32, AC-10 33 and STAGING-1 34 on main, and MB-1's entries 32a to 32e are read as 35a to 35e)".
   - After: "(in the hand's numbering HARDENER-1 holds 32; the round-13 note reads AC-10 as 33, STAGING-1 as 34 and MB-1's entries 32a to 32e as 35a to 35e; the number is the hand's reading by landing order, put to the founder as batch item 9 at exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1729, a line main's copy of that file predates)".
   - Verified: main's copy (`89416c7b7`) has 427 lines and 0 matches for item 9.
5. **A7 (line 27).** "and 0132's one statement is CREATE INDEX." → "and 0132's two statements are one CREATE INDEX and its own schema_migrations row, neither an enumerated weakening spelling."
6. **B1 (line 39).**
   - Before: "An ordinary door and a bypass and ruling-123 door read every round:".
   - After: "An ordinary door and a bypass door read rounds 1 to 12, and a ruling-123 door read every round that moved the stranger-source contract (rounds 1 and 2, doors 5013 and 5051; rounds 5b to 7, door 5064, which read with ruling 123 in its charge from round 5b on); door 5063 alone read round 13's note:".
   - How each clause was verified:
     - `git diff --stat -- tools/stranger_sources.json` per round: 1 (2+/2−), 2 (1/1), 3, 4 and 5a (no change), 5b (2/2 over `db89321a7`), 6 (1/1), 7 (1/1), 8–13 (no change);
     - the doors' headings: 5013 and 5051 are "ruling 123's second door", 5064's rounds 1–3 are "ruling-64(b)", and its round 4 on is "ruling-64(b) and ruling-123";
     - no door-5064 report on round 13 exists.
7. **A8 (line 49).**
   - Before: "The banner door that built none of this read these texts before the window; its report is carried as __BANNER_DOOR__."
   - After: "The banner door read these texts before the window. Its first read, "DOOR 5123: the banner door on the appeals' landing package (maker 4976, round 14)" (DOOR-APPEALS-banner-5123.md), ends REFUSED, its B1 "The texts say a ruling-123 door read every round, and that a bypass door read every round. Neither is the record. In three of the texts this contradicts the package's own corrected round-3 line." and its B2 "Message line 54 says "Each README lists every file with its round, its last line and its sha256." The makers README lists no last line."; maker 4976's round 15 cured both, and the banner door's report on the cured package is carried as __BANNER_DOOR__."
8. **Lines 52–54: A1, A8 and B2.** I took B2's first form, the wording; the makers README gets no new column.
   - Doors item: "…28 files, the eight that end REFUSED (banner door 5123's first read among them) and the two restorations among them, then the banner door's report named above, and README.md (30 files);"
   - Makers item: "…maker 4976's reports of every round, 1 to 13 with 5a and 5b (14 files, M-APPEALS-report.md to M-APPEALS-4976-round13-report.md), and README.md (15 files)."
   - Closing lines: "That is 45 files: 43 reports and two READMEs. The doors README lists each file with its round, its last line and the first 16 hex of its sha256; the makers README with its round, its tip and the same. … The commit carries the appeals' 27 paths, these 45 records, fix_plan.md and session/HANDOFF_LOG.md."
   - `__MAKER_R13__` is gone, so the message has two placeholders.
9. **Advisories, added:** "- banner door 5123's A1 (pin the round-13 report), A2 (the register may merge clean on MB-1's re-made landing), A3 (name the nine shared files), A4 (the account-name class, which each README discloses, counted and never printed), A6 (the entry number is the hand's reading), A7 (four wordings) and A8 (carry its own refusal) are taken in round 15; its A5 is left by the hand's decision: this package's last maker report rides the records landing, as AC-10's did;"

**The banner** (`banner-appeals.pre15.txt` → `banner-appeals.txt`).
1. **The numbers clause.**
   - Before: "…and the register entry is 36, the branch's entries 32 and 33 read together, because HARDENER-1, AC-10 and STAGING-1 hold 0129 to 0131 and 32 to 34, and MB-1's entries are read as 35a to 35e;"
   - After: "…because HARDENER-1, AC-10 and STAGING-1 hold 0129 to 0131, and the register entry reads as 36, the branch's entries 32 and 33 read together, in the hand's numbering by landing order (HARDENER-1 32, AC-10 33, STAGING-1 34, MB-1 35a to 35e), which is put to the founder as batch item 9;"
2. **A3.** "The unit is 48 files over `a2eed0dfb`; MB-1's 30 land…" → "The unit is 48 files over `a2eed0dfb`: MB-1's 30 and the appeals' 27, which share nine (the register, the map, the contract, `app.py`, `receipt_door.py`, `test_disposition_preflight.py`, journey 1, `test_member_door.py` and `ReportPage.tsx`); MB-1's 30 land…"
3. **A2.** "the register, the map and the stranger-source contract are resolved by one rule, each hunk's drop asserted, and the map is regenerated." → "the map and the stranger-source contract are resolved by one rule, each hunk's drop asserted, the map regenerated, and the register, whether git merges it clean or not, must equal main's register whole, then the appeals' addition."
4. **B1.**
   - Before: "THE DOORS. An ordinary door and a bypass and ruling-123 door read every round. Door 5011 refused round one,"
   - After: "THE DOORS. An ordinary door and a bypass door read rounds one to twelve; a ruling-123 door read every round that moved the stranger-source contract, which is rounds one and two and the re-cut's rounds five-b to seven; and the ordinary door alone read round thirteen's note. The first ordinary door, door 5011, refused round one,"
   - The banner says "the ordinary door" and "five-b" where the message has "door 5063" and "5b", because the wrap refuses any line that opens with a digit.
5. **B1, continued.** "doors 5063 and 5064 read every round from round three," → "…from three to twelve,".
6. **Round 13.** "…which door 5063 read SAFE in its round 10)" → "…which the ordinary door read SAFE in its round ten)". This also avoids a digit-led line.
7. **A8.** "Under rule 38 every door report on this unit, twenty-seven with the refusals and the two restored first reads of round three, is carried … with the banner door's report, `__BANNER_DOOR__`;" → "The banner door refused this package as round fourteen left it and read the cure. Under rule 38 every door report on this unit, twenty-eight with the refusals, the banner door's refused first read and the two restored first reads of round three, is carried … with the banner door's signing report, `__BANNER_DOOR__`;"

**The entry** (`log-entry-landing-appeals.pre15.txt` → `log-entry-landing-appeals.txt`).
1. **A2.** "the register (main's whole, then the appeals' 813 lines), …" → "the register (main's whole, then the appeals' 813 lines, whether git merges it clean or not), …".
2. **A6.** "The register entry is 36 (…35a to 35e)," → "The register entry reads as 36 (…35a to 35e), the hand's numbering by landing order, put to the founder as batch item 9;".
3. **B1.**
   - Before: "ordinary door 5063 and bypass and ruling-123 door 5064 read every round from round 3, refused rounds 3 and 7, and signed the rest, the last at `edc2b102a` and on the merged probe; the tip adds after it only the register's note reading the entry as 36, which door 5063 read SAFE in its round 10."
   - After: "an ordinary door and a bypass door read rounds 1 to 12, and a ruling-123 door every round that moved the stranger-source contract (rounds 1 and 2, doors 5013 and 5051; rounds 5b to 7, door 5064, ruling 123 in its charge from round 5b on); ordinary door 5063 and bypass door 5064 read every round from 3 to 12, refused rounds 3 and 7, and signed the rest, the last at `edc2b102a` and on the merged probe; door 5063 alone read the tip's one added note, the register's reading of the entry as 36, SAFE in its round 10. Banner door 5123 refused this package as round 14 left it, and read the cure."
4. **A8.** "(27, the refusals and the two restored first reads of round 3 among them) and the banner door's report" → "(28, the refusals, the banner door's refused first read and the two restored first reads of round 3 among them) and the banner door's signing report".
- Still 6 lines and no "@".

**The READMEs, rewritten** (`README-*.r14.md` → current).
- **Doors README** (29 table rows):
  - B1: line 11 now reads "An ordinary door and a bypass door read rounds 1 to 12. A ruling-123 door read every round that moved the stranger-source contract: rounds 1 and 2 (doors 5013 and 5051), and rounds 5b to 7 (door 5064, which read with ruling 123 in its charge from round 5b on). Door 5063 alone read round 13's note."
  - A8: banner door 5123's row (ends REFUSED, `61c623d6b30b6728`); "The refusals, as history" now lists eight with door 5123 last; the counts read twenty-eight fixed and twenty-nine reports.
  - The register's two shapes are named in "What the landing carries".
  - A4 paragraph (doors 5013 and 5051 carry the account-name class once each).
  - A7: the last paragraph now says where the refusal falls ("after the carry is staged … the clone then holds the merge and the carry … and is discarded").
- **Makers README** (14 rows):
  - A1: round 13's row is filled (`5af3231f58d8484e`), so no `__R13_*__` placeholder remains.
  - A7: rows 4 and 8–10 name the doors by their own round and the unit's round ("doors 5063's and 5064's round-8 A1s, of round 9: …").
  - A "Not carried: rounds 14 and 15" line.
  - A4 paragraph: all fourteen carry the class, nineteen occurrences in all.
- **Both A4 paragraphs:** "counted and never printed", "the person-data guard returns `[]`", "287 files under `evidence/` at `89416c7b7` carry it" (I counted with `git grep -l | wc -l`), and "whether it stays is the founder's, batch item 11".

**Counts:**
- 45 = 28 fixed door reports + 14 fixed maker reports + the signing banner door's report + 2 READMEs.
- 30 files under the doors directory and 15 under the makers directory.
- `CARRY_FIXED` holds 42 rows.

## The window (`free-tree-window-appeals.sh`, sha256 `7ee6cd2b71b25557857a643b1f2d1febcfe68e250c3d45e8911cd8e31469ceaf`)
The diff from round 14 is +51 −46, saved at `r15/window-r14-to-r15.diff`.
- **A1 (`MAKER_R13`):** the input, its regex, its existence check, its collision check, its copy, its `cmp`, its README fills and its message fill are removed. The round-13 report is now a fixed row.
- **The message check** maps two fills: "beyond its two fills".
- **The carry:** `CARRY_FIXED` holds 42 rows, adding `DOOR-APPEALS-banner-5123.md` (REFUSED) and `M-APPEALS-4976-round13-report.md` (last line pinned). The row-count guard is 42, `FIXED_NAMES` holds 42 + README, `N_CARRIED=45`, and the doors directory must hold 30.
- **A2, the merge:** `TWO=$'ARCHITECTURE_MAP.md\ntools/stranger_sources.json'`. The conflicted set must be THREE or TWO, otherwise "REFUSE: the conflicted set is neither the three files nor the map and the contract". The merge-tree exit must still be 1.
- **A2, the resolver** is the new `resolve_4976_r15.py` (`d843ed4f1028971e`); the round-13 file is unchanged. Its register rule:
  - **Conflicted:** one hunk, kept whole on both sides.
  - **Clean:** no marker anywhere, and the file must equal HEAD's register + the tip's addition byte for byte. Otherwise "REFUSE (resolver): the register merged clean, but not to HEAD's register whole then the tip's addition byte for byte".
  - **Both shapes:** MB-1's 203 lines once and its five `## 32a…e` headings once each.
- **The window's verification** adds the five-heading check to the register check.
- **Comments:** the two register shapes, 45 files, and "rounds 13 to 15".
- Unchanged: the `SKIP_LEDGER` semantics. With heavy ok there was no need to make it skip the run.
- The resolver diff from round 13 is +35 −18 (`r15/resolver-r13-to-r15.diff`).

## SB2's construction
1. `git clone -q --no-hardlinks <S>/mb1-land/round9/stand <L>/sb2`, `checkout -B main bea2abefc`. The tip was absent, so I gave SB2 an alternates line naming `/Users/deepankerseth/Work/Libration AI Platform/.git/objects`.
2. A bare `sb2-pre.git`; `origin` set to the GitHub URL; `url.<sb2-pre.git>.insteadOf`.
3. **The copy of 5092's window** (pinned `9dbcbfef03d70050`, read-only) is `sb2-build/free-tree-window-mb1.for-sb2.sh`, with 4 lines changed (`sb2-build/window-mb1-to-sb2-copy.diff`, 8 changed lines):
   - (i) the fetch-URL refusal (`:119`) becomes an echo that admits the stand-in. This is the one change you named.
   - (ii) the real-run `MERGE_OUT` path, `$L/merge-output-mb1.txt` → `<S>/4976/land/sb2-build/…`;
   - (iii) the ledger temp directory, `mktemp -d "$L/ledger.XXXXXX"` → `<S>/4976/land/sb2-build/…`.
   - Changes (ii) and (iii) keep its real run from writing into 5092's directory, as 5092 itself did with STAGING-1's window.
   - (iv) the open-PR read sets aside #330, which was open.
   - **A first build at 03:09 used a third change that held the ledger test.** It was discarded after heavy ok and rebuilt. Its files are kept as `*.held-ledger.*`.
4. **The real run** (03:16:55; load 4.83 at 03:16), with 5092's fills from its §Runs: `EXPECT_BASE=bea2abefc`, `LANDMSG=<S>/mb1-land/round9/filled/land-msg-mb1.stand-bea2abefc.txt`, `BANNER_DOOR=exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md`. Exit 0.
   - "exchange/CHECKER_CHANGES.md: 1 hunk; kept HEAD's side whole (420 lines) and the tip's whole (202 lines, plus its own joining blank line); dropped 0 lines…"
   - "register: … the tail is the branch's addition byte for byte (203 lines, 32865 bytes), once"
   - "ledger: lines 113, 114, 222, 230 and 238 only; … J-1.outsider's route:GET /api/reports/{report_id} gone"
   - "staged: 42 paths = 30 branch-side + the ledger + 11 carried (32 added, 10 modified)"
   - "test_capability_ledger on the merged tree: Ran 3 tests in 0.572s OK"
   - "fix_plan: +72 -0   log: +6 -0"; "residue: 44 lines …, as expected"
5. **The commit:** everything committed as one commit, **`2cf4f9ee7`** (parent `bea2abefc`, "probe 4976", example.edu, scratch only), "44 files changed, 7519 insertions(+), 148 deletions(-)". A bare `sb2-remote.git` stands at it, behind `insteadOf`.
6. **The appeals' merge on SB2.**
   - `merge-tree --merge-base=db89321a7 HEAD 9d049f2f6…` gives tree `23cb20e761f3…` and conflicted: `ARCHITECTURE_MAP.md`, `tools/stranger_sources.json` (rc 1). The register is clean.
   - Merged register == HEAD + the tip's addition: True. HEAD is 1349 lines, the addition 813, and MB-1's 203 lines and five headings stand once each.
   - The plain merge on SB2 (base `a2eed0dfb`) still conflicts in the same 8.

## Runs (proof copy = the pinned window minus the PR read; load before each run with a ledger test)
- **(a)** `659efeedd`: exit 1, "REFUSE: main's last migration is 0129, not 0131, so 0132 is not this landing's number". The pinned window refuses earlier on this base: "REFUSE: a PR is open".
- **(b)** SA `6ce902a62`: exit 1, "REFUSE: MB-1's ledger rows are not on this base (MB-1's register lines 0 times in main's register; ledger rows moved: 0)".
- **(b) with `SKIP_LEDGER`** (load 4.14): exit 0.
  - "conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md tools/stranger_sources.json"
  - "register: … (1016 lines, 126478 bytes); MB-1's 203 lines once, its five headings once each"
  - "staged: 93 paths = 48 branch-side + 45 carried records"
  - "DRY RUN, SKIP_LEDGER: test_capability_ledger is RED on the merged tree, and a real run REFUSES here: Ran 3 tests in 0.579s FAILED (failures=1)"
- **SB** `8dbdf4ca3`, register conflicted (load 5.27): exit 0.
  - "tree 2385f9be9471, conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md tools/stranger_sources.json"
  - "exchange/CHECKER_CHANGES.md: 1 hunk; kept HEAD's side whole (18 lines) and the tip's whole (812 lines, …); dropped 0 lines"
  - "register: … (813 lines, 93613 bytes); MB-1's 203 lines once, its five headings once each"
  - "staged: 72 paths = 27 branch-side + 45 carried records"
  - "test_capability_ledger on the merged tree: Ran 3 tests in 0.570s OK"
- **SB2** `2cf4f9ee7`, register clean (load 4.97): exit 0.
  - "tree 23cb20e761f3, conflicted: ARCHITECTURE_MAP.md tools/stranger_sources.json"
  - "exchange/CHECKER_CHANGES.md: merged clean by git (no hunk); its bytes equal the rule's construction; dropped 0 lines; the result is HEAD's 1349 lines + the tip's 813 over db89321a7; MB-1's 203 lines once, its five headings once each"
  - "staged: 72 paths = 27 branch-side + 45 carried records"
  - "test_capability_ledger on the merged tree: Ran 3 tests in 0.586s OK"
  - "Would insert 82 banner lines + 1 blank (+83 -0)"; "longest line 78 chars"
- **The real-run copy into a throwaway of SB2** (`harness/…realrun.sh`: the two origin refusals plus the PR line, 6 changed lines; load 4.27): exit 0.
  - "merged clean by git (no hunk)…"
  - "staged: 72 paths = 27 branch-side + 45 carried records"
  - "test_capability_ledger … Ran 3 tests in 0.589s OK"
  - "fix_plan: +83 -0   log: +6 -0"; "residue: 74 lines …, as expected"
  - "72 files changed, 10604 insertions(+), 102 deletions(-)"; 50 A and 22 M; 30 doors and 15 makers.
  - The throwaway is removed.
- **The texts as written there:**
  - `check_landing.py --message`: exit 0, opening "founder 2026-10-11 · ruling 252".
  - `interpret-trailers --parse`: "Landing-Basis Claude-Session Co-Authored-By", for the template and the filled copy.
  - The message gives `['email']` whole and `[]` without its Co-Authored-By line, with "@" on line 75 only and the account name 0 times.
  - Banner `[]`, 82 lines, longest 78. Entry `[]`, 6 newlines.
  - READMEs `[]`, 0 "@", no placeholders, rows 29 and 14, account name 0.
  - `wrapcheck` rc 0, `bad []` for all 7 name lengths.
- **The guard over the new rows:**
  - `DOOR-APPEALS-banner-5123.md`: raw `[]`, net `[]`, 0 receipt-shaped strings, 0 digest-claim lines, 0 account name, ends REFUSED.
  - `M-APPEALS-4976-round13-report.md`: raw `['email']` (the trailer address), net `[]`, 0, 0, and the account name twice.
- **Quotes:** 29 report quotes in the texts were checked verbatim against their files (`failures: []`). No bare "35" reading remains.

## Controls (all exit 1)
- **On the pinned window:**
  - c0 "REFUSE: a PR is open"; c1 "REFUSE: HEAD 8dbdf4ca3 != 6ce902a62"; c2, with `BANNER_DOOR` = 5123's refusal, "REFUSE: the report does not end SAFE: …DOOR-APPEALS-banner-5123.md".
  - c3 "REFUSE: git rewrites origin to <S>/4976/land/sb-remote.git (a url.<base>.insteadOf), which is not the GitHub remote".
  - c4, c5a and c5b "REFUSE: origin is not the GitHub remote: …"; c6a and c6b "REFUSE: a push URL of origin is not the GitHub remote: …".
  - c7 "REFUSE: SKIP_LEDGER is a dry-run switch only"; c8 "REFUSE: there is no ANCHOR input; …"; c9 "REFUSE: the message differs from the pinned bytes beyond its two fills"; c10 "REFUSE: placeholder left in the entry or the message"; c11b "REFUSE: DOOR-APPEALS-a-r10-5063.md would overwrite a carried file".
- **Derived copies** (each one sabotage line, plus the PR line while #330 is open):
  - c17-count: "REFUSE: the carried records are 46 files, not 45 (30 under evidence/doors/appeals-2026-10-13, 15 under evidence/makers/appeals-2026-10-13)".
  - c17-tamper: "REFUSE: the carried DOOR-APPEALS-a-r6-5063.md is not byte-equal to the hand's".
  - c17-missing: "REFUSE: a carried record is missing …-a-r2-5049-MISSING.md".
  - c18-lastline: "REFUSE: …DOOR-APPEALS-a-ordinary.md does not end with its pinned last line".
  - c16-damper: "REFUSE: packages/spine/tests/test_damper.py: the clean merge does not carry both sides' patches line for line".
- **A marker in the register, both shapes:**
  - SB: "REFUSE (resolver): exchange/CHECKER_CHANGES.md has a marker outside a well-formed hunk".
  - SB2: "REFUSE (resolver): the register holds a conflict marker outside any well-formed hunk".
- **Resolver controls** (`control_resolver.py`, now on r15):
  - SB: baseline (3 conflicted) exits 0; c12a, c12b, c13, c14 and c15 refuse as before.
  - SB2: `baseline-sb2-register-clean` (2 conflicted) exits 0; `c20-sb2-clean-register-drops-a-line` gives "REFUSE (resolver): the register merged clean, but not to HEAD's register whole then the tip's addition byte for byte"; `c19-sb2-register-marker` gives "REFUSE (resolver): the register holds a conflict marker outside any well-formed hunk".

## Shas (sha256/16; `SUMS-appeals.txt` = `69f01df5a2a138df`, 24 rows)
| file | sha256/16 | lines |
|---|---|---|
| window | `7ee6cd2b71b25557` | 444 |
| `resolve_4976_r15.py` | `d843ed4f1028971e` | 179 |
| message | `70e719f4a5e2252b` | 75 |
| banner | `a5e80dd8dbfab600` | 1 |
| entry | `e7d7b8cc1927a585` | 6 |
| `README-doors-appeals.md` | `ca1cda9a0dd73196` | 73 |
| `README-makers-appeals.md` | `c8797c96c68cf0e5` | 42 |
| `carry_4976.py` | `d1d483b816734d88` | — |
| SB2 copy of 5092's window | `3d5d6d977a7f71b3` | — |

- The derived copies are listed in SUMS. They currently carry the #330 set-aside. `python3 -I <L>/derive_4976.py <L>` (no PR argument) re-derives them without it once #330 closes.

## Not done, and why
- **The pinned window's full dry runs on SB and SB2 have not run while #330 is open.** They are one command each.
- **The fixed rows still show door 5123's round-1 refusal and no round-2 report.** Its round 2 will be the run-time `BANNER_DOOR`. My dry runs used `DOOR-RULINGS1-banner-r5-5115.md` (SAFE) as a stand-in.
- **Not established:**
  - MB-1's real landing bytes (SB2 is 5092's stand-in base plus 5092's window run for real);
  - R-1's landing (#330, open);
  - the real AC-10 (5092's stand-in carries it at round 6).

## Revert
No branch change. Round 14's files are kept as `*.r14.*`, and the pre-edit copies as `*.pre15.*`.

## Branch
`claude/appeals-recut-4976` at `9d049f2f6b686cd5b13730629a3b6f7eb94cc283`, as the hand pushed it. Nothing pushed by me.
