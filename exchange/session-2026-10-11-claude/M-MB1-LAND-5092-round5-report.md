*Saved verbatim by the orchestrating hand from maker 5092's round-14 SubagentHandback message (MB-1 LAND round 5: the package re-made on AC-10's merged-state model for the base after STAGING-1 under <S>/mb1-land/round9/ — the merge with two conflicts resolved by resolve_5092.py and the contract key by key, the ledger's five lines guarded, entries read as 35a–35e, the carry 11, the window's 23 refusal classes, 13 controls; proven by a dry run on a stand-in built from STAGING-1's package; five module runs and the real path held under the hand's load hold; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:56 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: the held runs go on 'heavy ok' after R-1's gate; the banner door (fresh) reads after they are green; the three labelled copies are for the banner door to judge against the originals' guard results; the ledger's stale prose in three rows is docketed, not changed.*

# MB-1's landing package, round 9 (MB-1 LAND round 5): built and proven on a stand-in, with five module runs held

**Maker 5092. Clock read from `date` (IST): 02:29:52 to 02:54:36, 2026-10-14.**

The package is under `<S>/mb1-land/round9/` and is modelled on AC-10's window. Its dry run passed on a stand-in of main after STAGING-1, and all 13 controls refused with exit 1. Nothing was pushed or fetched, there were no `gh` writes, nothing was written in H, clone2 is untouched, and there was no `cd` in any chain.

**Held under your load hold:** `test_capability_ledger` (which the window itself runs), `test_journey_1_member_reports`, `test_stranger`, `test_migrations`, `test_fictional_register`, `check_source`, and the window's real path rehearsed in a throwaway. All of them are scripted in `held_runs_5092.sh` and need only your "heavy ok". Until they run, it is not established that the ledger test is green on the merged tree.

`<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

## What it was built on
- **Main:** `89416c7b7` (RULINGS-1, #329).
- **MB-1's tip:** `db89321a7`, read from H's object store and from W's history. W was not opened.
- **AC-10:** `dd03c699c`.
- **STAGING-1:** `fcffe8192`, with STAGING-1's window round 8 (`abe88889…`).
- **H:** `597cdffb9`, porcelain 0 at the start and at the end.

## The stand-in, which is not main
1. I cloned maker 5100's `probe-b` with `--no-hardlinks` into `round9/stand`. `probe-b` is main after AC-10 at its round-6 tip `77b93485c`, plus a stand-in commit adding the rulings file at `475970897b525c61…`.
2. I made the clone self-contained:
   - local refs for `db89321a7`, `fcffe8192`, `dd03c699c` and `89416c7b7`;
   - `repack -a -d`, then the alternates file renamed away;
   - `fsck --connectivity-only` exit 0, and all six commits are present.
3. I made a bare `stand-pre.git`, set origin to the GitHub URL, and added `url.<stand-pre.git>.insteadOf`.
4. I ran STAGING-1's pinned window for real into `stand`, with the fills its round-8 report names (`BANNER_DOOR=…/DOOR-STAGING1-a-r3-5101.md`, `MAKER_R7=…round7-report.md`, `LANDMSG=5100/land/dryrun/msg-b.txt`, `EXPECT_BASE=1b983a141`). I ran it from a copy with one line changed: the real-run merge-output path, so it wrote nothing into 5100's directory.
   - Result: "window exit 0", "staged: 25 paths = 14 branch-side + 11 carried records", "residue: 27 lines".
5. I committed that as one commit, `bea2abefc`, author "probe 5092" (example.edu).
6. I made a bare `stand-main.git` at `bea2abefc` and pointed `insteadOf` at it.

**How the stand-in differs from the real main of MB-1's turn:**
- AC-10 is at round 6, not `dd03c699c`. The difference is migration 0130's header (+4 −2) and 22 register lines; AC-10's heading line is identical.
- R-1's eleven records are absent. Door 5120 r2 measured that R-1 touches no code, register, map, contract or ledger path.
- The rulings file arrives by a stand-in commit, not by `89416c7b7`.

## Design decisions
1. **The merge.** `git -c merge.conflictStyle=merge merge --no-ff --no-commit db89321a7`, then the resolver, then `merge --quit`, so the gate makes one commit on main. On the stand-in:
   - the merge base is `a2eed0dfb`;
   - git exits 1 with exactly two conflicts, the map (2 hunks) and the register (1);
   - `tools/stranger_sources.json` merges clean. The resolver then checks it key by key: journey 1 from the tip, journeys 3 and 4 from HEAD, nothing moved by both sides, every other field HEAD's.
   - Three paths changed on both sides since `a2eed0dfb` (`comm` against `89416c7b7`, `dd03c699c` and `fcffe8192`).
2. **No register integration block.** Round 8 appended 19 lines after the branch's 203. Per the brief, the register is now HEAD's whole plus the 203 lines, byte for byte. The landing number lives in the texts: "five register entries, read as 35a to 35e (headed 32a to 32e)".
3. **The ledger is applied as round 8 applied it, but guarded.**
   - The packaged file is round 8's `exchange/CAPABILITY_LEDGER.md` (`4029e04e…`): maker 5080's drafted rows plus door 5087's round-2 report in J-1.interrupted's evidence cell.
   - The window refuses unless main's ledger is `e8deb960…`. I measured `e8deb960…` at `a2eed0dfb`, `db89321a7`, `89416c7b7`, `dd03c699c` and `fcffe8192`.
   - It then requires the diff to be exactly lines 113, 114, 222, 230 and 238:
     - J-1: stays AMBER, text changed;
     - J-1.interrupted: RED → AMBER, evidence cell gains `evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-r2-5087.md`;
     - J-1.outsider: stays AMBER, and its `route:GET /api/reports/{report_id}` is gone. That is the ledger's only `route:` reference, 1 → 0, which is what the appeals' window checks;
     - counts AMBER 60 → 61, RED 63 → 62.
4. **The labelled copies were re-made with a true first line.** "Committed on its local session branch at `35ffbfaad` (2026-10-13 03:14:58 IST; not pushed)" replaces round 1's stale "local, untracked". They come from `redact9.py`, with round 1's assertions kept, and each changes only the named lines (1, 2 and 1). The originals still fail the guard (5088 r1 net `['email']`, 5073 net `['email']`, 5080 r1 net `['email','phone']`). The cause is the Codex lane's commit-author address, not an SSH-remote spelling: that count is 0 in every candidate.
5. **None of my M-MB1-LAND reports 1–4 is carried.** I judged that the texts rest on none of them. They describe earlier packages, and the texts' only statement about that history is door 5113's own report, which is carried. The makers README says so.
6. **The message carries `__BASE_SHA__` and `__BANNER_DOOR__`.**
   - The banner carries `__BANNER_DOOR__`, which the window fills with the carried path `evidence/doors/mb-1-2026-10-12/<basename>`.
   - The basis is in your shape.
   - The session trailer is `session_01YU286HZGotaSPXtW4kmAR3`.
   - The banner and the entry are dated 2026-10-12, the unit's date, following door 5120 r2's A3 precedent.
7. **`SKIP_LEDGER=1` is a new knob, admitted only with `DRY_RUN`.** It exists for your load hold, as the appeals' window has one; control 8 refuses it without `DRY_RUN`. `ANCHOR` is refused (control 7).

## The texts (`<S>/mb1-land/round9/`)
| file | lines | bytes | sha256 |
|---|---|---|---|
| `banner-mb1.txt` (one `__BANNER_DOOR__`, no "@") | 1 | 5156 | `070bace04e05c4b2…` |
| `land-msg-mb1.txt` (`__BASE_SHA__` and `__BANNER_DOOR__` once each) | 32 | 12786 | `e7aecd62fb5e3ffe…` |
| `log-entry-landing-mb1.txt` (six lines, no "@") | 6 | 2418 | `43c3e2395d186b81…` |
| `README-doors-mb1.md` | 29 | 4235 | `8159a79fd5cd93af…` |
| `README-makers-mb1.md` | 23 | 3041 | `5bfc23789bf3796c…` |
| `free-tree-window-mb1.sh` | 340 | 33699 | `9dbcbfef03d70050…` |
| `resolve_5092.py` | 132 | 8200 | `8c58b927a848b40b…` |
| `CAPABILITY_LEDGER.mb1.md` | 337 | 126513 | `4029e04ebed11732…` |
| `carry/doors/DOOR-MB1-b-5088.redacted.md` | 177 | 17790 | `0bd08f852be3d2cd…` |
| `carry/makers/INV-MB1-STATUS-5073.redacted.md` | 257 | 29377 | `cddda622b9ee8aa0…` |
| `carry/makers/M-MB1-RECUT-5080-report.redacted.md` | 317 | 33472 | `0301ad641e1ccae3…` |
| `SENTENCE-RECORD-TABLE-mb1.tsv` (38 rows) | 39 | 7860 | `a742d06edc71b0a1…` |

Full shas are in `SUMS-mb1.txt`. The helpers are `redact9.py`, `pin_5092.py`, `controls_5092.sh`, `held_runs_5092.sh`, `quotes_5092.py` and `scan_carry.py`.

**What the message says:**
- **The order sentence:** "MB-1 lands after STAGING-1 and before the appeals."
- **The base sentence:** "This landing's base is main at __BASE_SHA__."
- **Every count is defined:** 30 branch paths (21 A, 9 M, +5629 −143), the per-file pairs, three notes, 19 branch records (+3990), and 42 staged paths (32 A, 10 M) = 30 + the ledger + 11 carried.
- **Door 5113's refusal is copied, not retold:** its verdict span from `:13` and its B1 heading from `:122`. Each of its four findings is answered: B1 by the order; B2 by no "quoted as offered and selected" text plus 265 cited with 276; B3 by three notes counted; B4 by the Codex pick's two facts.
- **Door 5088's round 1 is copied too:** both blocking headings, from `:151` and `:153`.
- **`quotes_5092.py`:** all 26 quoted spans were found in their named sources, with 0 NOT FOUND.

**The basis line:**
`Landing-Basis: founder 2026-09-30 · ruling 144 (exchange/RULINGS_2026-09-30.md:154 — in Phase 1 a receipt opens one report's status) · landed under his general delegation of 2026-10-13, rulings 265 and 276 (exchange/RULINGS_2026-10-13.md:21 and :51, on main at sha256 475970897b525c61…) · on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the oracle's verdict in the gate's capture and in CI, two checkers that built none of it signed (doors 5087 and 5088 at db89321a7, carried under evidence/doors/mb-1-2026-10-12/), and the basis declared here`

## The window's refusals, in order
1. `ANCHOR` given.
2. `SKIP_LEDGER` without `DRY_RUN`.
3. Missing or malformed `EXPECT_BASE`, `LANDMSG` or `BANNER_DOOR`; the banner door's report is not in H or does not end SAFE; its basename collides with a carried file.
4. A fixed record off its sha or its last line.
5. An original off the sha its labelled copy names.
6. Text, README, resolver or ledger pins.
7. A placeholder left.
8. The message differing from its pin once its two fills are mapped back.
9. Not on main; HEAD ≠ `EXPECT_BASE`.
10. **The origin:**
    - `remote.origin.url` must be configured exactly once and match the anchored GitHub URL;
    - the fetch URL with `insteadOf` expanded must be GitHub, except under `DRY_RUN`, where the rewrite is printed;
    - each `pushurl` must match the anchor;
    - no `pushInsteadOf` rule;
    - the push URL(s) must equal the fetch URL.
11. `ls-remote` main ≠ `EXPECT_BASE`; a dirty tree; a merge already in progress.
12. The tip absent or a ref disagreeing; `a2eed0dfb` not an ancestor of HEAD; the tip already on main.
13. **The order, from the base's bytes:**
    - the last migration must be 0131;
    - no MB-1 evidence directories;
    - AC-10's and STAGING-1's full heading lines must each stand exactly once (the literals are in the window, read from `dd03c699c:727` and `fcffe8192:727`);
    - none of MB-1's 203 lines, no `## 32a`, no `## 35`;
    - STAGING-1's banner directly under the Now anchor.
14. Main's ledger is not `e8deb960…`.
15. The rulings file off its pin; 12 rule-36 cites (144, 265, 276, 13, 125, 147, 64, 89, 123, 235, rules 36 and 38), plus ruling 144's quoted sentence on its option line.
16. `fix_plan` or the log touched; an open PR.
17. Merge exit ≠ 1; the conflicted set is not {map, register}; hunks are not 2 and 1.
18. The resolver's own refusals; `archmap --check`; the merge did not quit.
19. A copy that is not `cmp`-equal.
20. **The verification refuses on any of these:**
    - the branch paths are not 30;
    - one of the 27 is not at the tip's blob (index and disk);
    - the carried files are not 11, or the staged set is not exactly 30 + ledger + 11, or the split is not 32 A / 10 M;
    - the working tree differs from the index;
    - a migration or a SEALED path is staged;
    - a conflict marker is left;
    - the register is not HEAD's plus the 203 lines once;
    - the ledger's five lines, three rows and counts are not as stated;
    - the person-data guard finds a kind (net of the trailer address; READMEs raw).
21. `test_capability_ledger` red, in a checkout-index copy with the walls excluded.
22. The banner is not insertion-only, not directly above STAGING-1's banner, breaks the wrap rule (no line opens a list, heading, quote, fence or table), carries an "@" or a person-data kind; the entry is not six lines appended.
23. Read-back: a line removed, or a residue other than the staged set plus two `M`.

## The resolver's rules (`resolve_5092.py`)
- The conflicted set must be exactly {map, register}, with no marker anywhere else.
- **Register:**
  - one hunk;
  - the HEAD side plus the prefix must equal HEAD's register;
  - the tip side must be the tip's addition over the merge base, up to its joining blank line;
  - result = HEAD's register + the addition, with the addition and its five headings (32a–32e, in order) once each;
  - 0 lines dropped.
- **Map:** HEAD's side, then regenerated with `archmap -I -B`. Every dropped line must be a count or Total line, and every migration row is kept.
- **Contract:** no markers; moved keys exactly {journey 1} from the tip and {journeys 3, 4} from HEAD; none moved by both; result per key; other fields HEAD's.

## The carry: 11 files = 9 records + 2 READMEs
(A record is a carried report; a README is not a record.)

| carried path | source | last line |
|---|---|---|
| `doors/…/DOOR-MB1-a-5087.md` | H, byte-equal, `8decc157…` | SAFE |
| `doors/…/DOOR-MB1-a-r2-5087.md` | H, byte-equal, `cd1bc5fa…` | SAFE |
| `doors/…/DOOR-MB1-b-5088.redacted.md` | labelled copy, `0bd08f85…` | REFUSED, as history |
| `doors/…/DOOR-MB1-b-r2-5088.md` | H, byte-equal, `ff86250b…` | SAFE |
| `doors/…/DOOR-MB1-banner-5113.md` | H, byte-equal, `38d7cabb…` | REFUSED, as history |
| `doors/…/<BANNER_DOOR basename>` | H at run time | must end SAFE |
| `doors/…/README.md` | pinned | — |
| `makers/…/INV-MB1-STATUS-5073.redacted.md` | labelled copy | — |
| `makers/…/M-MB1-RECUT-5080-report.redacted.md` | labelled copy | — |
| `makers/…/M-MB1-RECUT-5080-round2-report.md` | H, byte-equal, `25c18457…` | — |
| `makers/…/README.md` | pinned | — |

Six records are byte-equal and three are labelled copies. Every file gives person-data `[]`, raw and net. The account name appears in a path in 5087 r1 (once), the 5080 r1 copy (twice) and 5080 r2 (once). The READMEs disclose this; they do not print it.

## Runs, pasted
**Dry run on the stand-in** (02:49:46, `DRY_RUN=1 SKIP_LEDGER=1 EXPECT_BASE=bea2abefc`, `BANNER_DOOR=…/floors/DOOR-AC10-banner-r2-5120.md` as the stand-in fill, real `gh` reading 0 open PRs): window exit 0. Its lines include:
```
  origin: https://github.com/librationhq/platform.git, rewritten by url.insteadOf to …/round9/stand-main.git … (a stand-in, admitted under DRY_RUN only; a real run REFUSES it)
  order: AC-10's and STAGING-1's entries once each, STAGING-1's banner directly under the Now anchor; none of MB-1's 203 lines, no `## 32a`, no entry 35
  rule 36: 12 cited lines open as cited, on main at this base; ruling 144's option carries the quoted sentence
  exchange/CHECKER_CHANGES.md: 1 hunk; kept HEAD's side whole (420 lines) and the tip's whole (202 lines, plus its own joining blank line); dropped 0 lines; the result is HEAD's 1146 lines + the tip's 203 over a2eed0dfb, its five headings (32a-32e) once each
  ARCHITECTURE_MAP.md hunk 1/2: HEAD 1 lines, tip 1 lines; dropped 2, each a count or Total line; migration rows kept
  tools/stranger_sources.json: merged clean; from the tip ['test_journey_1_member_reports.py'], from HEAD ['test_journey_3_recipient_guided.py', 'test_journey_4_maintainer_recovers.py'], the other 11 digests and every other field HEAD's
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  = tip's blob: the branch's 27 paths other than the register, the map and the contract
  register: HEAD's 288700 bytes are a byte-prefix; the tail is the branch's addition byte for byte (203 lines, 32865 bytes), once
  ledger: lines 113, 114, 222, 230 and 238 only; J-1, J-1.interrupted (RED → AMBER) and J-1.outsider; AMBER 60 → 61, RED 63 → 62; J-1.outsider's route:GET /api/reports/{report_id} gone
  (11 "carried:" lines, each pii [], doors ending SAFE/REFUSED as pinned)
  staged: 42 paths = 30 branch-side + the ledger + 11 carried (32 added, 10 modified); the working tree equals the index; no migration, no sealed path
  DRY RUN, SKIP_LEDGER: test_capability_ledger NOT run (a load hold); a real run runs it here and refuses a red
banner inserted directly under the Now anchor at fix_plan.md line 19 (71 lines + 1 blank, longest 78; …; no at-sign; person-data [] …), above: > **⟢ 2026-10-13 · EVERY STAGED
the entry appended to session/HANDOFF_LOG.md after its line 1627: ## 2026-10-12 — product landing: …
  fix_plan: +72 -0   log: +6 -0   (removed must be 0)
  residue: 44 lines (the 42 staged + fix_plan + log), as expected
  inserted bytes: fix_plan.md block sha256 aa53b08ecae480c0, log entry sha256 43c3e2395d186b81
DRY RUN — every refusal passed …; <clone> was not written
```
The stand-in's porcelain was 0 before and after, and no `dry.*` directory was left.

**Controls** (02:51, `controls_5092.sh`; each a throwaway `--shared` clone except where nothing can be written; all deleted afterwards). Every one exited 1:
1. Wrong sha → `REFUSE: HEAD bea2abefc != 1b983a141`
2. A base without STAGING-1 (`1b983a141`) → `REFUSE: main's last migration is not 0131: MB-1 lands after STAGING-1`
3. A base with a `## 32a` heading (`c169d7337`) → `REFUSE: main's register already holds MB-1's lines or a `## 32a` heading: MB-1 lands before the appeals and EM-1`
4. A tampered carried file (one byte of the 5073 copy, in a copy of the package) → `REFUSE: carry/makers/INV-MB1-STATUS-5073.redacted.md is not the pinned bytes`
5. A `pushurl` mirror → `REFUSE: a configured push URL of origin is not the GitHub remote: …/stand-main.git`
6. A `pushInsteadOf` rule → `REFUSE: a pushInsteadOf rule would send the gate's push elsewhere`
7. `ANCHOR=110` → `REFUSE: this window takes no ANCHOR input; MB-1 adds no migration and moves no anchor`
8. `SKIP_LEDGER` without `DRY_RUN` → `REFUSE: SKIP_LEDGER is admitted only with DRY_RUN`
9. A banner door report ending REFUSED → `REFUSE: the banner door's report does not end SAFE: …/journeys/DOOR-MB1-b-5088.md`
10. A real run with an `insteadOf` origin → `REFUSE: origin's fetch URL is not the GitHub remote (an insteadOf rewrite): …`
11. A message one word off its pin → `REFUSE: the message differs from the pinned bytes beyond its two fills`
12. An `example.edu` origin → `REFUSE: origin's configured URL is not exactly one GitHub remote: …`
13. A base whose ledger moved (`cca98cfec`) → `REFUSE: main's capability ledger is not the one MB-1's rows were drafted on`

Afterwards the stand-in's porcelain was 0, HEAD `bea2abefc`, and `ctl` was deleted.

**Message checks:**
- `check_landing.py --message`, on the filled stand-in copy, run from the stand-in's `evals/`: exit 0.
- `interpret-trailers --parse`: exit 0. It gives `Landing-Basis`, `Claude-Session` and `Co-Authored-By`; the last blank line is 29 of 32, so they are contiguous.
- Person-data on the message: raw `['email']`, from the trailer only; net `[]`.
- Banner, entry and both READMEs: `[]`.
- No line of the message, entry or READMEs opens with a digit.

## Held, to run on your "heavy ok"
`bash <S>/mb1-land/round9/held_runs_5092.sh <S>/mb1-land/round9` will run, in order:
1. The window's real path, including `test_capability_ledger`, in a throwaway `--shared` clone of the stand-in. It uses a copy of the window with one line changed, the fetch-URL test, so it admits the stand-in remote; that diff is saved alongside.
2. Five modules in a `checkout-index` copy of the merged index, with the walls excluded, `SPINE_TEST_WORKER=5092` and a chdir wrapper instead of `cd`: `test_capability_ledger`, `test_journey_1_member_reports`, `test_stranger`, `test_migrations` and `test_fictional_register`.
3. `check_source`.

Its captures go to `round9/held/`. When I ran out of building work (02:54) the load average was 15.

## What I could not prove
- **On the stand-in:** the ledger test, the five modules, and the real path's writes, until you send heavy ok.
- **On the real main of MB-1's turn:** that the merge has the same 2/1 hunk shape and the same contract keys moved. I reasoned this: the real AC-10 differs from the stand-in's only in migration 0130 and 22 register lines, and R-1 is records only. I did not run it.
- **The gate, CI, the records door and the real window run:** these are the hand's.
- **Whether the banner door's report will be guard-clean:** the window checks it at run time.

## For you
- **The ledger still names the removed route in prose in three rows:** AC-4, J-1.distress and R-S1.deflection. They mention `api/reports/{report_id}` but are not `route:` references. They are outside maker 5080's drafted rows, and the ledger test does not read them. This sits beside matrix row M as stale text; the landing texts say nothing about it.
- **One stray file, disclosed:** at 02:31 I wrote `<S>/mb1-land/round9-tmp-ledger-a2eed.md` outside `round9/`, before that directory existed. It was deleted at 02:54.
- **Pipes:** none hid an exit status that a claim rests on. Every result line above comes from a file capture or from a command run alone.

**Revert:** `rm -rf <S>/mb1-land/round9`. Nothing else was written. clone2 and round 8's files are untouched.

**Branch pushed:** none.
