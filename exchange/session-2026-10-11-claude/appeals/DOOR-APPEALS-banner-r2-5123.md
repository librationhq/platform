*Saved verbatim by the orchestrating hand from door 5123's round-2 SubagentHandback message (the banner door on the appeals' landing package after maker round 15: SAFE, no blocking item; this is the report the window carries as BANNER_DOOR; five advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:36 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: A1 (a named diff file missing from the package) is recorded, the claim verified by the door's own diff; A2 (the banner's and entry's bare 'batch item 9') left — the message disambiguates; A3 a note; A4 the pinned window's full dry runs are re-run by the hand before the window opens; A5 stands as fail-closed.*

# DOOR 5123, round 2: the banner door on the appeals' landing package (maker 4976, round 15), the report the window carries

## What I read, round by round, and what each round decided

This opening names what I read. I am Claude Opus 5.5 (`claude-opus-5-5`, as my harness states it), worker 5123, and I built none of what I judged.

Both rounds were report-only:
- nothing was written in the hand's checkout (`<H>`) or in the unit's worktree (`<W>`, branch `claude/appeals-recut-4976`, at `9d049f2f6b686cd5b13730629a3b6f7eb94cc283` at the open and close of both rounds, with `status --porcelain --ignored` printing 0);
- there was no fetch, pull or push and no `gh` write;
- I used no container and ran no platform module and no window.

Clocks are IST, read with `date`. Abbreviations:
- `<S>` is the session scratchpad, and `<L>` = `<S>/4976/land`;
- `<A>` = `<H>/exchange/session-2026-10-11-claude/appeals`.

**Round 1** ran 02:41:34–03:01:41 on 2026-10-14, on maker 4976's round-14 package.
- **What I read:**
  - the window (`de30da73…`, 439 lines) and the resolver `resolve_4976_r13.py` (`11cf170e…`), whole;
  - the message, banner, entry and both READMEs, filled with my own values;
  - the 40 fixed carried records (sha, last line, the person-data guard), and the round-13 and round-14 maker reports;
  - door 5063's rounds 9 and 10 and door 5064's round 9;
  - every door quote, the 22 rulings cites on main at `89416c7b7`, and the figures against `git rev-list` and `git diff --numstat`;
  - the dry-run outputs and controls against the code.
- **The verdict:** REFUSED on two sentences. The report is carried here as history, `DOOR-APPEALS-banner-5123.md`, sha16 `61c623d6b30b6728`.
  - **B1:** "The texts say a ruling-123 door read every round, and that a bypass door read every round. Neither is the record." Door 5064's own headings name ruling 64(b) only for rounds 3, 4 and 5a, and door 5063 alone read round 13's note.
  - **B2:** the message said each README lists every file with its last line, and the makers README has no last-line column.
  - Its eight advisories included A1 (pin the round-13 report) and A2: the window's exactly-three-conflicts rule would refuse if MB-1's landing appended nothing after its 203 register lines.

**Round 2** ran 03:26:49–03:34:44 on 2026-10-14, on maker 4976's round-15 package, the cure (`<A>/M-APPEALS-4976-round15-report.md`, read whole). Its verdict is SAFE, with no blocking item, below.
- **Load:** 4.49 (1-minute) at open and 6.21 at close.
- **GitHub reads:**
  - main is `89416c7b7` (#329);
  - `gh pr view 330` reads `CLOSED`;
  - `gh pr list --state open` printed nothing at close.

## The bytes this report judges

I recomputed every row of `<L>/SUMS-appeals.txt` (its own sha256 `69f01df5a2a138df…`), and all 24 are OK (`bad: 0`):

| file | sha256/16 | lines |
|---|---|---|
| `free-tree-window-appeals.sh` (full `7ee6cd2b71b25557857a643b1f2d1febcfe68e250c3d45e8911cd8e31469ceaf`) | `7ee6cd2b71b25557` | 444 |
| `resolve_4976_r15.py` | `d843ed4f1028971e` | 179 |
| `land-msg-appeals.txt` | `70e719f4a5e2252b` | 75 |
| `banner-appeals.txt` | `a5e80dd8dbfab600` | 1 |
| `log-entry-landing-appeals.txt` | `e7d7b8cc1927a585` | 6 |
| `README-doors-appeals.md` | `ca1cda9a0dd73196` | 73 |
| `README-makers-appeals.md` | `c8797c96c68cf0e5` | 42 |
| `carry_4976.py` | `d1d483b816734d88` | 69 |
| `harness/free-tree-window-appeals.pr330.sh` | `80992f2ff1beac7b` | 444 |
| `sb2-build/free-tree-window-mb1.for-sb2.sh` | `3d5d6d977a7f71b3` | 340 |

- The window's `PIN_*` lines (`:49–:54`) equal these shas.
- The round-14 copies kept as `*.r14.*` hash to the bytes I read in round 1: `887490c9…`, `77743215…`, `f28ba09b…`, `8d1ac0d4…` and `fa09522e…`.
- **My fills:**
  - `__BASE_SHA__` takes the stand-in `89416c7b7`.
  - `__BANNER_DOOR__` takes `evidence/doors/appeals-2026-10-13/DOOR-APPEALS-banner-r2-5123.md`.
  - `<S>/5123/r2/fill2.py` printed `message placeholders: {'__BASE_SHA__': 1, '__BANNER_DOOR__': 1, '__MAKER_R13__': 0}`, `fills once: [1, 1]` and `mapped back == PIN_MSG 70e719f4…: True`. That replays the window's check at `:140–:144`.

## The charge, item by item

**1. B1, clause by clause: cured in all four places.**
- **The contract's numstat per unit round** (`<S>/5123/r2/contract_rounds.py`, `git diff --numstat <a> <b> -- tools/stranger_sources.json`):
  - round 1 `2/2`; round 2 `1/1`;
  - rounds 3, 4 and 5a no change;
  - round 5b (`db89321a7..3a45ca946`) `2/2`; round 6 `1/1`; round 7 `1/1`;
  - rounds 8, 9, 10–12 and 13 no change.
- **The doors' own headings (line 3):**
  - **Ruling 123 in rounds 1 and 2:** 5013 is "ruling 123's second door over the re-binding in `758fafd42`" and 5051 is "ruling 123's second door over the round-2 re-binding in `8a8d15817`".
  - **Door 5064's rounds 1–3 (unit 3, 4, 5a):** "ruling-64(b) bypass check". Its rounds 4–9 (5b to 12) are "ruling-64(b) and ruling-123" (round 9: "rulings 64(b)/89/235 and 123"). `grep -c 'RULING 123'` gives 0 in its rounds 2 and 3, and 2 in its round 4.
  - **A bypass door in rounds 1 and 2:** door 5050, ruling 64(b), read `a2eed0dfb..8a8d15817` "(both rounds)", so round 1 had a bypass reading despite 5012's undelivered judgment.
  - **An ordinary door in every round from 1 to 12:** 5011, 5049, then 5063's rounds 1–9.
  - **Round 13:** only `DOOR-APPEALS-a-r10-5063.md`. `<A>` holds no door-5064 round 10.
- **Each of the four places is true clause by clause:**
  - message `:39`, "An ordinary door and a bypass door read rounds 1 to 12, and a ruling-123 door read every round that moved the stranger-source contract (rounds 1 and 2, doors 5013 and 5051; rounds 5b to 7, door 5064, which read with ruling 123 in its charge from round 5b on); door 5063 alone read round 13's note:";
  - the banner's two sentences, "…read rounds one to twelve; a ruling-123 door read every round that moved the stranger-source contract, which is rounds one and two and the re-cut's rounds five-b to seven; and the ordinary door alone read round thirteen's note";
  - the entry's line 6, including "ordinary door 5063 and bypass door 5064 read every round from 3 to 12" and "door 5063 alone read the tip's one added note";
  - the doors README's `:11`.
- **The texts now agree with each other and with the READMEs' rows:**
  - 5064 is "ruling 64(b)" for its rounds 1–3 and "rulings 64(b) and 123" from 5b;
  - the message's round-3 item is "door 5064, ruling 64(b)";
  - "RULING 123: NO" first appears from round 5b.

**2. B2: cured.**
- Message `:54` reads "The doors README lists each file with its round, its last line and the first 16 hex of its sha256; the makers README with its round, its tip and the same."
- That matches the actual headers: the doors README's `:15`, "| file here | door | its round | the unit's round | what it read | last line | sha256 (16 hex) |", and the makers README's `:14`, "| file here | who wrote it | round | its tip | what it concerns | sha256 (16 hex) |".

**3. A1: taken.**
- **The round-13 report is now a fixed row** (`:105`). Its sha256 is `5af3231f58d8484e…` and its pinned last line is "- **Origin backup:** remains `edc2b102a` (W's local remote-tracking ref).".
- `<S>/5123/carry_check.py` over all 42 rows printed `rows 42` … `bad 0 doors 28 makers 14`. Every row's sha and last line hold. My refusal's row is `61c623d6b30b6728`, last line `REFUSED`.
- `FIXED_NAMES` gives `rows 42 names 43 equal sets: True dups: 0`.
- **The input is gone.** `grep -c -E 'MAKER_R13|R13'` in the window prints `0`.
- **The message's two fills:** see "The bytes" above.
- **The makers README's round-13 row is filled** (`5af3231f58d8484e`), and no `__R13_*__` placeholder is left.

**4. A2: taken, and both register shapes are pinned.**
- **The window.**
  - `TWO=$'ARCHITECTURE_MAP.md\ntools/stranger_sources.json'` (`:259`). The conflicted set must equal THREE or TWO, or it refuses "…neither the three files nor the map and the contract" (`:264`). `merge-tree` must still exit 1 (`:261`).
  - The verification block now also requires MB-1's five headings once each (`:346–:348`).
- **The resolver r15** (`:75–:113`, read whole; the diff from r13 is the register section and docstring only).
  - **Conflicted:** one hunk, `pre + o == rh`, and the tip's side equal to the tip's addition up to its joining blank, as in r13.
  - **Clean:** no marker anywhere, or it refuses "…a conflict marker outside any well-formed hunk". The file must equal `rh + x` byte for byte, or it refuses "…merged clean, but not to HEAD's register whole then the tip's addition byte for byte".
  - **Both shapes:** `res = rh + x`, MB-1's 203 lines once, and its five `## 32` headings once each.
  - Nothing else in the resolver moved.
- **SB2's construction** (`<L>/sb2`):
  - 5092's `stand` at `bea2abefc` (STAGING-1's pinned window, round 8, run for real on 5092's chain `659efeedd` → AC-10 probe `d7e6c0bd2` → rulings file `1b983a141`);
  - plus a real run of `sb2-build/free-tree-window-mb1.for-sb2.sh`.
  - That copy differs from 5092's pinned window (`9dbcbfef03d70050`, equal to 5092's own SUMS row) in exactly four lines: the fetch-URL refusal becomes an echo; the open-PR read sets #330 aside; and `MERGE_OUT` and the ledger temp directory are redirected to `<L>/sb2-build/`. None changes what lands.
  - The run's output: "the result is HEAD's 1146 lines + the tip's 203 over a2eed0dfb", "J-1.outsider's route:GET /api/reports/{report_id} gone", "staged: 42 paths = 30 branch-side + the ledger + 11 carried", "test_capability_ledger … Ran 3 tests in 0.572s OK", "residue: 44 lines".
  - The run was committed as one commit, `2cf4f9ee7` (parent `bea2abefc`), with "44 files changed, 7519 insertions(+), 148 deletions(-)" (`git diff --shortstat`).
  - Of MB-1's 30 files, 27 sit at `db89321a7`'s blob. The other three are the map, the register and the contract.
  - SB2's alternates line points at the main checkout's object store. That is read-only use.
- **SB2 is a faithful stand-in of main after MB-1 as maker 5092's round-9 package lands it.** MB-1's register lands as HEAD + its 203 lines with 0 bytes after them, and that is the clean shape.
- **What still differs from the real main:**
  - R-1 is absent (#330 was closed unmerged).
  - RULINGS-1 is a file-only commit: `89416c7b7`'s three `evidence/doors/rulings-1-2026-10-13/` files, banner and log entry are absent. The rulings file itself is equal.
  - AC-10 is its round-6 probe (`77b93485c`). The doored tip `dd03c699c` differs from it by 0130's comment lines (+4 −2) and 22 register lines, and AC-10's landing records are absent. 0130's blob differs from `dd03c699c`'s; 0131 equals `fcffe8192`'s.
  - STAGING-1 is its window round 8, and MB-1 is 5092's round 9, which its banner door has not signed.
  - None of these touches the files the appeals' merge resolves, other than HEAD's own part of the register, which the rule keeps whole.
- **The merge-tree, reproduced on my own copies of the stand-ins' `.git` directories** (`<S>/5123/r2/mt2.py`; never in `<W>`; copies deleted at close):
  - **SB** (`8dbdf4ca3`), base `db89321a7`: `rc 1 tree 2385f9be9471 conflicted 3 ['ARCHITECTURE_MAP.md', 'exchange/CHECKER_CHANGES.md', 'tools/stranger_sources.json']`. Plain: `rc 1 … conflicted 8`. HEAD holds 3505 bytes after MB-1's 203 lines.
  - **SB2** (`2cf4f9ee7`), base `db89321a7`: `rc 1 tree 23cb20e761f3 conflicted 2 ['ARCHITECTURE_MAP.md', 'tools/stranger_sources.json']`.
    - The register in the result tree has `marker False; == HEAD + tip's addition: True; HEAD lines 1349, addition 813; MB-1's 203 once: True; five headings once each: [1, 1, 1, 1, 1]`.
    - Plain: `rc 1 … conflicted 8`. HEAD holds 0 bytes after MB-1's 203 lines.
  - **The window's base guards on both HEADs:** last migration 0131, STAGING-1's literal 1, `## 36` 0, no evidence directory, MB-1's 203 lines once with each heading once, and the ledger no longer cites the route.
  - Both tree ids equal the proof runs' (`r15/sb-full.txt`, `r15/sb2-full.txt`). Each stand-in's plain merge gives 8, as the message's "on each of two stand-ins" says.
- **The marker controls in both shapes:**
  - `r15/c19-regmarker-sb.txt`: "REFUSE (resolver): exchange/CHECKER_CHANGES.md has a marker outside a well-formed hunk";
  - `r15/c19-regmarker-sb2.txt`: "REFUSE (resolver): the register holds a conflict marker outside any well-formed hunk".
  - The sabotage copy adds one line between `read-tree` and the resolver (`window-sabotage-regmarker.sh:267`).
- **The resolver controls** (`r15/resolver-controls.txt`):
  - `baseline-sb2-register-clean`, 2 conflicted, exits 0;
  - `c20-sb2-clean-register-drops-a-line` (drops line 1400, inside the tip's addition) gives "the register merged clean, but not to HEAD's register whole then the tip's addition byte for byte";
  - `c19-sb2-register-marker` refuses on the marker;
  - SB's baseline and c12a–c15 refuse with r13's strings.
  - Each string is the resolver's own.

**5. The other advisories, against the bytes.**
- **A3: taken.** MB-1's 30 and the appeals' 27 share exactly the nine named (my round-1 measure), so 30 + 27 − 9 = 48. Message line 5 and the banner name all nine.
- **A4: taken.** Both READMEs now say it plainly, and every count is true (`<S>/5123/r2/acct2.py`, which counts and never prints):
  - door 5013's and door 5051's reports carry the account name once each;
  - all 14 fixed maker reports carry it, 19 occurrences in all, 1 to 3 per file;
  - 287 files under `evidence/` at `89416c7b7` carry it (`git grep -l`, walls excluded);
  - my round-1 report carries it 0 times.
- **A6: taken.** The texts now say "reads as 36", "the hand's numbering by landing order", "put to the founder as batch item 9". `STATE-2026-10-11.md:1729` in `<H>` opens "- *(22:14 IST) **Added to his next batch — item 9, the register's numbering:**". Main's copy is 427 lines long and predates it, as message `:21` says. (A2 below)
- **A7: taken in all four places.**
  - `:21` now credits the round-13 note with AC-10 33, STAGING-1 34 and MB-1 35a–35e, and the hand with HARDENER-1's 32.
  - `:27` now names "one CREATE INDEX and its own schema_migrations row". (A3 below)
  - The makers README's rows 4 and 8–10 name the doors by their own and the unit's round. These match the doors' A1 headings: 5063 r7 `:115` and 5064 r7 `:110` for row 9, and 5063 r8 `:85` and 5064 r8 `:91` for row 10.
  - The doors README's last paragraph now says the window refuses after the carry is staged and the clone is discarded.
- **A8: taken.**
  - My refusal is a fixed row, and the doors README row reads "| `DOOR-APPEALS-banner-5123.md` | 5123, the banner door | first read | … | REFUSED | `61c623d6b30b6728` |".
  - "The refusals, as history" now lists eight, mine last, "on two blocking findings".
  - Message `:49` quotes my heading and my B1 and B2 headings verbatim. `<S>/5123/r2/q49.py` printed `in line 49: True | in my report: [3]`, `[221]` and `[241]`, against `sed`'s `:221` "**B1. The texts say a ruling-123 door read every round, …**" and `:241` "**B2. Message line 54 says …**".
- **A5 (round 1) is left by the hand,** and the makers README says so: "Not carried: maker 4976's reports of rounds 14 and 15 … the texts rest on neither".

**6. The re-pins, the #330 set-aside, the deferred runs, the outputs, the controls.**
- **The re-pins** equal the files (see "The bytes").
- **The proof copy** `harness/free-tree-window-appeals.pr330.sh` differs from the pinned window in one line, `:170`, the open-PR read with `select(.number != 330)`, measured by `diff`.
  - Every derived copy carries that same line plus its own sabotage line: damper, count, tamper, missing, last line and register marker. The real-run harness has the two origin echoes plus the PR line.
  - Every refusal before `:170` lives in identical bytes: inputs, pins, the message, HEAD, origin fetch and push, remote main, porcelain, merge state. The round-15 controls c0, c1, c2, c3, c4, c5a, c5b, c6a, c6b, c7, c8, c9, c10 and c11b print the pinned code's strings verbatim. For example c9 reads "…beyond its two fills" (`:144`) and c2 names `DOOR-APPEALS-banner-5123.md` (`:120`).
- **The deferred full dry runs of the pinned window** can add one thing only: the pass branch of `:170` with no PR open. Every byte after `:170` is identical to the proof copies'. #330 is now `CLOSED`, so they can run.
  - Anything else they show would come from a changed environment (a new main, a new open PR), not from the window.
- **The run outputs against the code's prints:**
  - SB: tree `2385f9be9471`; the resolver's conflicted-shape line "1 hunk; kept HEAD's side whole (18 lines)…"; "staged: 72 paths = 27 branch-side + 45 carried records"; the ledger "Ran 3 tests in 0.570s OK".
  - SB2: tree `23cb20e761f3`; the resolver's clean-shape line, "merged clean by git (no hunk); its bytes equal the rule's construction; dropped 0 lines; the result is HEAD's 1349 lines + the tip's 813 over db89321a7; MB-1's 203 lines once, its five headings once each"; "staged: 72 = 27 + 45"; 45 `carried:` lines; the ledger "0.586s OK"; "Would insert 82 banner lines + 1 blank (+83 -0)".
  - The throwaway real run on SB2: the same merge line, "staged: 72 …", the ledger "0.589s OK", "fix_plan: +83 -0   log: +6 -0", "residue: 74 lines", READY.
  - (a) refuses at `:183` and (b) at `:244`. (b) with the switch prints `:245`, and its "staged: 93 paths = 48 branch-side + 45 carried records" and the RED ledger at `:400`.
  - The carry controls: c17-count gives "…46 files, not 45 (30 under …, 15 under …)" (`:327`); c17-tamper `:287`; c17-missing `:124`; c18 `:126`; c16 the patch-multiset refusal.

**7. The rest.**
- **Unchanged sentences.** Every sentence the round-15 diff does not touch (`<S>/5123/r2/sentdiff.py` over the message, the banner and the entry) keeps my round-1 reading against the same branch bytes; the tip is unchanged at `9d049f2f6`.
- **The cites.** The 22 cites are byte-identical to round 14's (`diff` of the `CITES` block: rc 0), and each opens as cited on main at `89416c7b7` (22 `OK`). The rulings file is `475970897b525c61…`.
- **Rule 36.** The basis paragraph and the trailers are unchanged (`diff` of the last four lines: rc 0).
- **The trailers.** `git interpret-trailers --parse` gives `Landing-Basis Claude-Session Co-Authored-By`; the last blank line is 72 of 75.
- **`check_landing`.** `PYTHONDONTWRITEBYTECODE=1 python3 -P <H>/evals/check_landing.py --message <my filled copy>` gives rc 0 and "founder 2026-10-11 · ruling 252 …".
- **Ruling 241.** The only new double-quoted spans in the message are my own report's heading and B1/B2 headings. The banner, the entry and the READMEs gain none. No new span is the founder's.
- **The guard over the five filled texts:**
  - the message gives `['email']` raw and `[]` without its Co-Authored-By line, with "@" on line 75 only, and no account-name path;
  - the banner gives 82 lines, longest 78, `bad []`, 0 "@" and `[]`;
  - the entry gives 6 newlines and `[]`;
  - the READMEs give `[]`, 0 "@", no placeholder left, rows 29 and 14, and 0 account-name paths.

## BLOCKING

**None.**

## Advisory

- **A1. The round-15 report cites `window-to-pr330.diff` ("2 changed lines"), and no such file exists under `<S>/4976`.**
  - `find … -name '*pr330*'` returns only `harness/free-tree-window-appeals.pr330.sh`.
  - My own `diff` shows the one changed line at `:170`. The claim holds; its named evidence is missing from the package.
- **A2. "Batch item 9" is ambiguous to a reader on main.**
  - Main's copy of `STATE-2026-10-11.md` (`89416c7b7`, 427 lines) holds an earlier "batch item 9", STORE's road (`:54`, `:59–:61`, `:95–:96`).
  - The message disambiguates with `:1729` and "a line main's copy of that file predates". The banner and the entry say only "batch item 9".
  - The round-15 report's "0 matches for item 9" in main's copy is not what I measure: 6 matches, all the earlier item.
  - The citation is honest about not being retrievable on main. It becomes retrievable when the session's records land.
- **A3. "0132's two statements" counts the two non-transaction statements.**
  - The comment-stripped file is `BEGIN;`, the `CREATE INDEX`, the `schema_migrations` row and `COMMIT;`.
  - The sentence's point, "neither an enumerated weakening spelling", holds, and the window measures it (L6 `[]`).
- **A4. Re-run the pinned window's full dry runs before the window opens; #330 is now closed.** Read their "staged: 72", merge and register lines against the proof runs'.
- **A5. MB-1's package is not yet signed by its banner door.**
  - A later MB-1 cut that appends lines after its 203 is covered (the THREE shape).
  - A cut that alters any of the 203 lines or its five headings, or moves one of the appeals' six further-changed files off `db89321a7`'s blob, makes the window refuse. That is fail-closed, as door 5063's round-10 A1 said.

## Could not verify

- **The real base.** R-1, AC-10, STAGING-1 and MB-1 are unlanded. SB2 stands in for main after MB-1, with the differences listed in item 4. Its shape is measured; the real landing is a prediction, and fail-closed.
- **The window's runs.** I ran no window and no module, including `test_capability_ledger`. I reproduced only the `merge-tree` steps on copies of the stand-ins' git directories, and the guards' predicates on their HEADs. The maker's ledger runs (load 4.13–5.27 by its report) are its claims, matched by the printed outputs.
- **That the round-15 pinned-window controls ran on the pinned bytes.** I read their outputs against the pinned code's strings. Which file each was run with is the maker's report.
- **The restored round-3 refusal's fidelity to door 5064's transcript.** As in round 1, no committed original exists.
- **The gate, CI, the records door and the merge.** These are outside my lane.
- **This report as the hand saves it.** I wrote it with no email-shaped string, no home-directory path, no account name, no 43-character receipt-shaped run and no digest-claim line. The window runs the guard over it.

SAFE
