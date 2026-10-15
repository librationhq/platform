*Saved verbatim by the orchestrating hand from maker 5092's round-23 SubagentHandback message (MB-1 LAND round 11: records door 5136's B1–B3 and A1, A3–A5, A8 cured; the diff-cap finding; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:02 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. Not carried.*

MAKER 5092, round 23 (MB-1 LAND round 11): COMPLETE. The package is cured and re-pinned. One finding binds the landing: **the diff cap.**

**THE FINDING (for the hand first).** I measured from #335's 761,123 bytes, with git itself:
- The landing diff is expected at **783,072 bytes plus the fresh banner door's report**.
- That leaves **16,928 diff bytes** under the CI door's 800,000 cap. A report of N bytes over L lines adds about N + L + 140.
- The window now measures the diff as `tools/door.py` measures it and refuses one over that file's own cap.
- On stand10, the 19,542-byte stand-in report gives **801,934 bytes, so the window REFUSES**. The first dry run shows this, and so does control 21.
- With a 14,375-byte stand-in the dry run passes at 796,747 bytes, exit 0.
- So the fresh door's report must stay under about 16.6 KB, or something must leave the carry. Door 5126's round 4 alone adds 17,389.
- For scale: door 5126's round 5 is 14,358 bytes, round 4 is 16,978, and door 5136's report is 27,273.

That choice is the hand's. Details are at the end.

**STATE**
- **Clock** (`date`):
  - opened 17:38:07 IST;
  - closed 17:59:09 IST, 2026-10-15.
- **Load** (1-minute):
  - 4.86 at open;
  - 3.81 before the controls;
  - 4.77 before dry run 1;
  - 4.39 before dry run 2.
- **H:**
  - at open: `7843b1d0b`, porcelain 0;
  - at close: `4fa17511e` ("records: the engine's round 2 saved; …"), porcelain 0. That is your commit, not mine.
  - `725b7de09` is an ancestor of H.
- **W:** `db89321a7`, porcelain 0.
- **What I did not touch or run:**
  - nothing written in H or W;
  - no fetch and no gh CLI. `$R9/bin/gh` is round 9's stand-in script, which answers only the open-PR count, with 0;
  - no container; clone4 not touched;
  - the only module run was `test_capability_ledger`, inside the window's two dry runs: "Ran 3 tests in 0.582s OK" and "Ran 3 tests in 0.571s OK".
- **Round 10's files** are kept with `cp -p` in `<S>/mb1-land/round9/r10/` (28 files). Round 10's SUMS verified 22 of 22 before the copy.
- **Door 5136's report:**
  - `exchange/session-2026-10-11-claude/DOOR-MB1-records-5136.md`: sha16 `b52662ca736554a8`, 237 lines, 27,273 bytes, ends REFUSED.
  - Its findings are at :171 (B1), :173 (B2), :175 (B3), :179 (A1), :187 (A3), :190 (A4), :195 (A5) and :211 (A8).
- **Your re-cuts, as measured:**

| File | sha16 | Lines | Bytes | Last line |
|---|---|---|---|---|
| `DOOR-MB1-banner-5113.md` | `2865219446f6b719` | 190 | 23,889 | REFUSED |
| `DOOR-MB1-banner-5126.md` | `c7022154a0b5d028` | 229 | 37,765 | REFUSED |
| `DOOR-MB1-banner-r5-5126.md` | `64120b3c55ee056f` | 116 | 14,358 | SAFE |
| `DOOR-MB1-banner-r4-5126.md` | `2e6ee4e83d235de3` | 140 | 16,978 | SAFE |

  - #335's versions are in H's history: `deb29b6d9` (`38d7cabb…`), `71309104c` (`94c8b05d…`) and `53fb793e2` (`3aace2cf…`). Each re-cut changes line 1 only (numstat 1/1).

**CHANGES, before → after** (by text; door 5136's line in brackets)

1. **B1 (:171) and A2.** Doors README :3 is now true:
   - The README's line 3 keeps "The landing carries the door reports its texts quote or whose verdicts they state (rule 38, …)" and adds: "except door 5126's rounds 2 and 3: their verdicts are stated, and both are saved in the orchestrating hand's checkout at `exchange/session-2026-10-11-claude/` and not carried; round 3's B1 heading is carried at line 16 of round 5."
   - Door 5126's round 4 is a fixed row, with the README cell "the landing package, as maker 5092's round 9 left it". Round 5 is a fixed row too.
   - **Banner:** "…and read the cure in its round two; four of its round-one advisories … the landing message gives the reasons." becomes "Its round two (SAFE) and round three (REFUSED) are saved in the hand's checkout and are not carried; round three's B1 heading is carried in its round five, which with its round four (each SAFE) is carried. Its advisories are taken, noted or left as the landing message says."
   - **Entry:** the same, in the entry's wording.
   - **Message:**
     - the 5126 bullet now names rounds 2 (signed round 6 SAFE) and 3 (refused round 7 under its B1 heading, quoted verbatim; "which its round 5 carries at its line 16"), "both … not on main and … not carried";
     - new bullets for rounds 4 and 5, with their verdict words;
     - a bullet for the fresh banner door;
     - a lesser-findings account for rounds 3, 4 and 5.
2. **B2 (:173).**
   - **Entry:** "…earlier package, the first finding under rule 36; the rulings…" becomes "…earlier package under its B1 heading “Carrying `exchange/RULINGS_2026-10-13.md` in this landing does not satisfy rule 36, and both texts give rule 36 as the reason for doing exactly that.”; the rulings…" (5113 :122).
   - **A1 (:179), banner:** "The order answers its rule-36 finding: … ; the landing message answers the other three." becomes "The founder's rulings of 2026-10-13 then landed first, alone, in RULINGS-1, and this landing carries no rulings file; the landing message says how this landing answers each finding."
   - I also struck "four of its round-one advisories" (banner) and "four of its round-1 advisories" (entry).
   - **Sweep across all five texts, 0 hits each:** "the other three", "first finding under", "rule-36 finding", "four of its", "read the cure in its round".
3. **B3 (:175).** The signing row reads:
   - before: "| the banner door's report, named in the banner | banner door 5126, the round the banner names | this package as the round the banner names left it |…"
   - after: "| the fresh banner door's report, named in the banner | the fresh banner door (ruling 237, `exchange/RULINGS_2026-10-11.md:13`) | this package as maker 5092's round 11 left it |…"
   - Ruling 237 is now cited in the banner, the entry, the message and the README, and added to the window's rule-36 list as `("exchange/RULINGS_2026-10-11.md", 13, "**Ruling 237 — ")`. The dry run reports "13 cited lines open as cited". `RULINGS_2026-10-14`, 280, 286 and 287: 0 hits each.
   - **descriptors_5092.py** (made from 5100's; PACKAGE_ROUND = 11; door rows 5126 r1 = 5, r4 = 9, r5 = 10):
     - `OK land-msg-mb1.txt:22 round 11 (narration)`
     - `OK README-doors-mb1.md:17 round 5 (door row DOOR-MB1-banner-5126.md)`
     - `OK README-doors-mb1.md:18 round 9 (door row DOOR-MB1-banner-r4-5126.md)`
     - `OK README-doors-mb1.md:19 round 10 (door row DOOR-MB1-banner-r5-5126.md)`
     - `OK README-doors-mb1.md:20 round 11 (narration)`
     - `5 descriptor(s), 0 failing; package round 11`, exit 0.
     - **Disclosure:** its pattern also accepts "left them", because round 5's row reads "…round 10 left them".
     - I also re-worded the message's "on this package as its round 5 left it" to "on this package's round-5 texts", because a narration line with round 5 would fail the rule.
4. **The by-name guard.** The window's name lines (at :79–85 before):
   - The case list of fixed names becomes a loop over CARRY_FIXED, plus README.md.
   - Rounds 2 and 3 are refused by name: "REFUSE: $BD is door 5126's round 2 or 3, saved in the hand's checkout and not carried; it is never the banner door's report".
   - The regex is now `^DOOR-MB1-banner(-r[0-9]+)?-[0-9]{4}\.md$`; a name outside it is admitted only under DRY_RUN.
   - "5144" appears 0 times in all five texts.
5. **A3 (:187).**
   - **Message:** "Maker 5092's package reports of rounds 1 to 4 are not carried: …" becomes a sentence naming each report: `M-MB1-LAND-5092-report.md`, rounds 2, 3, 4, 5, 5b, 6, 7, 8 and 9, `M-MB1-5092-round22-partial-report.md` and `M-MB1-5092-round22-report.md` (round 10), "and this round's report once the hand saves it", all "saved in the hand's checkout at exchange/session-2026-10-11-claude/ and … not carried".
   - **Makers README :20:** the same.
   - **A4 (:190):** your three re-cuts are re-pinned, in the README rows and in the window.
6. **A5 (:195), the hand's instruction on the account name.**
   - **Measured before** (account name counted from the home directory, never printed): `DOOR-MB1-a-5087.md` 1, `M-MB1-RECUT-5080-report` 2 (once as a path, once in a scratchpad's encoded form), round 2 1. All other carried rows 0, including r4 and r5.
   - **`redact11.py`** (clock 17:47:51 IST) makes three labelled copies with the home path replaced by `<HOME>`, by count:
     - `carry/doors/DOOR-MB1-a-5087.redacted.md`: `ab77980ceef047f3`, 248 lines, 25,446 bytes; original `8decc157…`; 1 path.
     - `carry/makers/M-MB1-RECUT-5080-report.redacted.md`: `9fd253805f4d6f59`, 317 lines, 33,722 bytes; original `302a34a7…`; round 9's address and number kept; 1 path and 1 encoded form.
     - `carry/makers/M-MB1-RECUT-5080-round2-report.redacted.md`: `186c87a897b6baf4`, 121 lines, 11,510 bytes; original `25c18457…`; 1 path.
   - Each copy is its first line, a blank line, and the original with the home path tokenized: True for all three. The 5080 round-1 copy differs from round 10's at lines 1, 297 and 317 only.
   - Both originals moved into ORIG_FIXED. The account name is left 0 times in each copy; guard raw `[]`.
   - **New window refusal:** "REFUSE: {p} holds this machine's account name (read from the home directory, never typed): …". The name is passed as `"$(basename "${HOME:?}")"`; a name shorter than 3 characters refuses.
   - Both READMEs and the message say the five branch-side files under `evidence/makers/mb1-receipt-door-2026-10-01/` (BUILDER-4795 and four CODEX-MB1-*, 1 line each, counted with `git grep -c` at `db89321a7`) land as the branch carries them.
7. **A8 (:211).**
   - Banner head: "**⟢ 2026-10-12 · THE RECEIPT'S DOOR…" becomes "**⟢ 2026-10-15 · …".
   - Entry header: "## 2026-10-12 — product landing:" becomes "## 2026-10-15 — …".
   - The window's head assertion moved with them (`assert t.startswith("**⟢ 2026-10-15 · THE RECEIPT'S DOOR …")`).
8. **Beyond the brief, disclosed:**
   - the diff-cap measure and refusal in the window, and its control 21;
   - message line 31 says the window measures the diff;
   - the sentence about what "the banner door read … the READMEs and the labelled copies' first lines as they land" now names door 5126 for what it read and says "what the fresh banner door read is in its report", because the READMEs changed after door 5126 read them. That sentence is in message :27 and doors README :24.

**WINDOW** `free-tree-window-mb1.sh`: **sha16 `b94d38c007234cb5`** (was `5d491e494599c8db`), 364 lines, 36,636 bytes; `bash -n exit 0`.
- `pin_5092.py` fills 19 placeholders and reports "typed shas re-checked: 4".
- The diff against round 10 (115 lines) is saved as `WINDOW-DIFF-r11-vs-r10.txt`, sha16 `2e6da3f0032f4234`. Its hunks:
  - the header lines 2, 7 and 17;
  - the five text pins;
  - CARRY_FIXED rows (a-5087 → copy; 5113, 5126 re-pinned; r4 and r5 added; 5080 copies);
  - ORIG_FIXED (five originals);
  - the name guard (:79–84 → :84–92);
  - CITES +237;
  - the carry block (ACCT argument; 12 → 14; (33, 10, 43) → (35, 10, 45); the account refusal);
  - the banner-head date;
  - the cap block, 4 lines plus 1 echo;
  - residue 43 → 45.

**CONTROLS** (`controls_r11.sh`, on stand10). Command: `PATH="$R9/bin:$PATH" bash "$R9/controls_r11.sh" "$R9" > controls-run-r11.txt`. Result "controls exit 0"; 23 lines read `] exit 1:`; "CONTROL DID NOT REFUSE" appears 0 times.
1. "REFUSE: HEAD 3e19db3f4 != 1b983a141"
2. "REFUSE: main's last migration is not 0131: MB-1 lands after STAGING-1"
3. "REFUSE: main's register already holds MB-1's lines or a `## 32a` heading: MB-1 lands before the appeals and EM-1"
4. "REFUSE: carry/makers/INV-MB1-STATUS-5073.redacted.md is not the pinned bytes"
5. "REFUSE: a configured push URL of origin is not the GitHub remote: <S>/mb1-land/round9/stand10-main.git"
6. "REFUSE: a pushInsteadOf rule would send the gate's push elsewhere"
7. "REFUSE: this window takes no ANCHOR input; MB-1 adds no migration and moves no anchor"
8. "REFUSE: SKIP_LEDGER is admitted only with DRY_RUN"
9. "REFUSE: the banner door's report does not end SAFE: exchange/session-2026-10-11-claude/journeys/DOOR-MB1-b-5088.md"
10. "REFUSE: origin's fetch URL is not the GitHub remote (an insteadOf rewrite): <S>/…/stand10-main.git" (its window copy: "1 line widened")
11. "REFUSE: the message differs from the pinned bytes beyond its two fills"
12. "REFUSE: origin's configured URL is not exactly one GitHub remote: https://example.edu/librationhq/platform.git"
13. "REFUSE: main's capability ledger is not the one MB-1's rows were drafted on"
14. "REFUSE: the person-data guard returns ['email'] for evidence/doors/mb-1-2026-10-12/DOOR-AC10-b-r7-5075.md on its raw text …"
15. "REFUSE: the carried files are 15, not 14 (twelve records and two READMEs): […]"
16. "REFUSE: the banner door's report is not named as an MB-1 banner-door report (DOOR-MB1-banner(-rN)-NNNN.md): DOOR-AC10-banner-r2-5120.md"
17. **r2 as input:** "REFUSE: DOOR-MB1-banner-r2-5126.md is door 5126's round 2 or 3, saved in the hand's checkout and not carried; it is never the banner door's report"
- **c-date, order guard:** "REFUSE: STAGING-1's banner is not directly under the Now anchor: MB-1 lands directly after STAGING-1"
- **c-date, banner step:** "AssertionError: STAGING-1's banner must sit directly below the anchor" ("1 line put back, at line 174c174"; the line is now found by content, not by line number)
18. **r5 as input:** "REFUSE: DOOR-MB1-banner-r5-5126.md would overwrite a carried file (a fixed row)"
19. **r4 as input:** "REFUSE: DOOR-MB1-banner-r4-5126.md would overwrite a carried file (a fixed row)"
20. **Account name** (a copy of door 5088's carried copy with one line added and re-pinned in a window copy; "2 lines changed"): "REFUSE: evidence/doors/mb-1-2026-10-12/DOOR-MB1-b-5088.redacted.md holds this machine's account name (read from the home directory, never typed): the hand's instruction on the account name"
21. **Cap set to 1000 in a copy:** "REFUSE: the landing's diff is 801934 bytes, over the CI door's 1000-byte cap (tools/door.py MAX_DIFF_BYTES): it could not read it whole"
- **Check a:** "DOOR-MB1-banner-5144.md =~ ^DOOR-MB1-banner(-r[0-9]+)?-[0-9]{4}\.md$: True; among the fixed rows' names, README.md or rounds 2 and 3: False"
- **Check b:** "the wrap with the fill evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5144.md: 84 lines + 1 blank, longest 78, bad []; first '> **⟢ 2026-10-15 · THE RECEIPT'S DOOR OPENS ONE REPORT'S STATUS AND NOTHING'"
- **End of run:** "stand-in porcelain after the controls: stand10 0, HEAD 3e19db3f4; stand 0, HEAD bea2abefc"; "ctl deleted".

**DRY RUNS** on stand10 (`3e19db3f4`): DRY_RUN=1 without SKIP_LEDGER, so the ledger test ran.
- **Run 1**, round 10's stand-in `floors/DOOR-AC10-banner-r2-5120.md`: **exit 1**. Every step passed, including "test_capability_ledger on the merged tree: Ran 3 tests in 0.582s OK", the banner and the entry. Then: "REFUSE: the landing's diff is 801934 bytes, over the CI door's 800000-byte cap (tools/door.py MAX_DIFF_BYTES): it could not read it whole". Saved as `dry-run-stand-r11.txt`, `62cd1692e6ed8edb`.
- **Run 2**, a 14,375-byte SAFE stand-in `floors/DOOR-AC10-a-r3-5074.md` (raw pii `[]`, account 0): **exit 0**. Saved as `dry-run-stand-r11-a5074.txt`, `a0ab5072ee36c2a1`.
- **Its diff against round 10's**, whole (`DRYRUN-DIFF-r11-vs-r10.txt`, `b716fffbed5e2046`):
```
1c1
<   banner door: DOOR-AC10-banner-r2-5120.md is not one of door 5126's rounds 4 to 9 (a stand-in, admitted under DRY_RUN only; a real run REFUSES it)
---
>   banner door: DOOR-AC10-a-r3-5074.md is not named as an MB-1 banner-door report (a stand-in, admitted under DRY_RUN only; a real run REFUSES it)
4c4
<   rule 36: 12 cited lines open as cited, on main at this base; ruling 144's option carries the quoted sentence
---
>   rule 36: 13 cited lines open as cited, on main at this base; ruling 144's option carries the quoted sentence
14,15c14,15
<   carried: evidence/doors/mb-1-2026-10-12/DOOR-AC10-banner-r2-5120.md  7faaba59fa534734  pii []  ends SAFE
<   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-5087.md  8decc157c99763fe  pii []  ends SAFE
---
>   carried: evidence/doors/mb-1-2026-10-12/DOOR-AC10-a-r3-5074.md  164c4e490710d5f7  pii []  ends SAFE
>   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-a-5087.redacted.md  ab77980ceef047f3  pii []  ends SAFE
19,21c19,23
<   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5113.md  38d7cabb6f2d258b  pii []  ends REFUSED
<   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5126.md  94c8b05d064a0c2f  pii []  ends REFUSED
<   carried: evidence/doors/mb-1-2026-10-12/README.md  1c392820ffffafc2  pii []
---
>   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5113.md  2865219446f6b719  pii []  ends REFUSED
>   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5126.md  c7022154a0b5d028  pii []  ends REFUSED
>   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r4-5126.md  2e6ee4e83d235de3  pii []  ends SAFE
>   carried: evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r5-5126.md  64120b3c55ee056f  pii []  ends SAFE
>   carried: evidence/doors/mb-1-2026-10-12/README.md  80cfec3c4b543f40  pii []
23,29c25,31
<   carried: evidence/makers/mb-1-2026-10-12/M-MB1-RECUT-5080-report.redacted.md  0301ad641e1ccae3  pii []
<   carried: evidence/makers/mb-1-2026-10-12/M-MB1-RECUT-5080-round2-report.md  25c184570cf69e73  pii []
<   carried: evidence/makers/mb-1-2026-10-12/README.md  4c66908cd4581de3  pii []
<   staged: 43 paths = 30 branch-side + the ledger + 12 carried (33 added, 10 modified); the working tree equals the index; no migration, no sealed path
<   DRY RUN, SKIP_LEDGER: test_capability_ledger NOT run (a load hold); a real run runs it here and refuses a red
< banner inserted directly under the Now anchor at fix_plan.md line 19 (86 lines + 1 blank, longest 78; no line opens a list, a heading, a quote, a fence or a table; no at-sign; person-data [] for the banner and the entry), above: > **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA
< the entry appended to session/HANDOFF_LOG.md after its line 1627: ## 2026-10-12 — product landing: the receipt's door opens one report's status and nothing 
---
>   carried: evidence/makers/mb-1-2026-10-12/M-MB1-RECUT-5080-report.redacted.md  9fd253805f4d6f59  pii []
>   carried: evidence/makers/mb-1-2026-10-12/M-MB1-RECUT-5080-round2-report.redacted.md  186c87a897b6baf4  pii []
>   carried: evidence/makers/mb-1-2026-10-12/README.md  1e9ecad6095c733f  pii []
>   staged: 45 paths = 30 branch-side + the ledger + 14 carried (35 added, 10 modified); the working tree equals the index; no migration, no sealed path; no carried file holds the account name
>   test_capability_ledger on the merged tree: Ran 3 tests in 0.571s OK 
> banner inserted directly under the Now anchor at fix_plan.md line 19 (84 lines + 1 blank, longest 78; no line opens a list, a heading, a quote, a fence or a table; no at-sign; person-data [] for the banner and the entry), above: > **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA
> the entry appended to session/HANDOFF_LOG.md after its line 1627: ## 2026-10-15 — product landing: the receipt's door opens one report's status and nothing 
31,33c33,36
<   fix_plan: +87 -0   log: +6 -0   (removed must be 0)
<   residue: 45 lines (the 43 staged + fix_plan + log), as expected
<   inserted bytes: fix_plan.md block sha256 4198b8a883b7d5f9, log entry sha256 c5aba717adc23c80
---
>   diff: 796747 bytes against HEAD, evidence/captures/ excluded as tools/door.py excludes it; its cap is 800000
>   fix_plan: +85 -0   log: +6 -0   (removed must be 0)
>   residue: 47 lines (the 45 staged + fix_plan + log), as expected
>   inserted bytes: fix_plan.md block sha256 83f171ce16b45d16, log entry sha256 0197328a28ed9537
```
- stand10's porcelain is 0 and its HEAD is `3e19db3f4`. No `dry.*`, `ledger.*` or `ctl` directory is left.

**THE OTHER CHECKS**
- **Quotes** (`quotes_r11.py`, with sources door 5126 rounds 3–5 added): every quoted span is found; "NOT FOUND: 0", exit 0. Saved as `quotes-r11.txt`, `fd3f1b02d0ecc08a`.
- **Guard** (`scan_r11.py`, stand10's `pii.py`), over the five texts and the 11 fixed rows, each verified at its pin:
  - every file: raw `[]`, net `[]`, ssh 0, account 0;
  - except the message: raw `['email']` (the trailer address), net `[]`;
  - "16 files (11 fixed carried rows at their pins); failing 0", exit 0.
- **check_landing:**
  - `PYTHONDONTWRITEBYTECODE=1 python3 -P stand10/evals/check_landing.py --message filled/land-msg-mb1.r11.fresh-5144-stand-3e19db3f4.txt` gives exit 0 and prints the basis line.
  - The stand-in fill also gives exit 0.
- **Trailers** (`git interpret-trailers --parse`): exactly three, in one paragraph — `Landing-Basis: founder 2026-09-30 · ruling 144 …`, `Claude-Session: …`, `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`.

**EXPECTED DIFF SIZE** (`diffsize_r11.py`, `diffsize-r11.txt`, `677866fae582a2bd`). Each carried file was measured as git's own added-file diff, in a scratch repo with core.abbrev=7 (deleted).

| | #335 | round 11 | change |
|---|---|---|---|
| carried evidence (fresh report excluded) | 231,847 | 253,510 | **+21,663** |
| fix_plan block ('+' lines) | 6,514 | 6,371 | **−143** |
| log entry | 3,019 | 3,448 | **+429** |

- What makes up the +21,663:
  - r4 is new: +17,389;
  - r5 moves from run-time input to fixed row: 14,342 → 14,745;
  - the 5113 re-cut is +480 and the 5126 r1 re-cut is −550;
  - the doors README grows 5,157 → 6,627 and the makers README 3,285 → 4,399;
  - copy deltas: a-5087 +546, 5080 r1 +250, 5080 r2 +561.
- **Expected = 761,123 + 21,663 − 143 + 429 = 783,072 bytes, plus the fresh report's diff bytes. Room: 16,928.**
- Cross-check on stand10: 801,934 − 19,976 (the stand-in's diff) = 781,958. 796,747 − 14,789 gives the same. stand10's base comes out 1,114 bytes below the real base's.

**FILES CHANGED** (sha16 / lines, under `<S>/mb1-land/round9/`)

| File | sha16 | Lines |
|---|---|---|
| `banner-mb1.txt` | `e799a4fe68933890` | 1 (6,078 bytes) |
| `land-msg-mb1.txt` | `3ffd97744b11af7b` | 38 |
| `log-entry-landing-mb1.txt` | `0197328a28ed9537` | 6 |
| `README-doors-mb1.md` | `80cfec3c4b543f40` | 32 |
| `README-makers-mb1.md` | `1e9ecad6095c733f` | 22 |
| `free-tree-window-mb1.sh` | `b94d38c007234cb5` | 364 |
| `free-tree-window-mb1.template.sh` | `0a4fea1912dd7856` | 364 |
| `pin_5092.py` | `2696ca789a6cbf75` | 31 |
| new `carry/doors/DOOR-MB1-a-5087.redacted.md` | `ab77980ceef047f3` | 248 |
| `carry/makers/M-MB1-RECUT-5080-report.redacted.md` | `9fd253805f4d6f59` | 317 |
| new `carry/makers/M-MB1-RECUT-5080-round2-report.redacted.md` | `186c87a897b6baf4` | 121 |
| new `redact11.py` | `58961b2b9911d1e8` | 52 |
| new `build_r11.py` | `e3b0baba0ea1d189` | 109 |
| new `build_r11_window.py` | `e2a9ddf7cb5d233d` | 78 |
| new `ctl11_build.py` | `2288c186344bcea8` | 16 |
| new `ctl11_new.txt` | `4004ceceab968458` | 31 |
| new `controls_r11.sh` | `bf8acfe24e88ef1a` | 123 |
| new `quotes_r11.py` | `2d14a27ca2288633` | 24 |
| new `scan_r11.py` | `8f08c129ff6c78c1` | 23 |
| new `descriptors_5092.py` | `cabf8e2c534fc27a` | 35 |
| new `diffsize_r11.py` | `760e80975c36ba77` | 47 |
| new `filled/land-msg-mb1.r11.stand-3e19db3f4.txt` | `1e1e8b5e9971bc08` | 38 |
| new `filled/land-msg-mb1.r11.stand-3e19db3f4.a5074.txt` | `24d40ca4270076f6` | 38 |
| new `filled/land-msg-mb1.r11.fresh-5144-stand-3e19db3f4.txt` | `8c9468bece49f9dc` | 38 |
| `SUMS-mb1.txt` | **`b86a3919d125f019`** | 33 entries |

- **Outputs:**
  - `controls-run-r11.txt` `ace76bca35b8c6ce`
  - `dry-run-stand-r11.txt` `62cd1692e6ed8edb`
  - `dry-run-stand-r11-a5074.txt` `a0ab5072ee36c2a1`
  - `DRYRUN-DIFF-r11-vs-r10.txt` `b716fffbed5e2046`
  - `WINDOW-DIFF-r11-vs-r10.txt` `2e6da3f0032f4234`
  - `diffsize-r11.txt` `677866fae582a2bd`
  - `quotes-r11.txt` `fd3f1b02d0ecc08a`
  - `check-landing-r11.*.txt` `00bd73006138232f`
- **SUMS:**
  - Dropped: `SENTENCE-RECORD-TABLE-mb1.tsv`, which is round 10's and stale against these texts (not re-cut, kept in `r10/`); `quotes_r7.py`, `controls_r10.sh`, `build_r10.py` and round 10's fill.
  - Unchanged and still listed: the resolver, the ledger, the 5088 and 5073 copies, `redact9.py`, `held_runs_5092.sh`, `scan_carry.py`, `wrapcheck_r7.py` and `stand10_swap.py`.

**FOR THE HAND**
1. **The cap.** Above.
   - The fresh door's report must add 16,928 diff bytes or fewer at the real base, or the window refuses.
   - Options are yours: brief the fresh door for brevity; drop door 5126's round 4 from the carry (−17,389, but B1 asked for it); or shorten texts (a few hundred bytes at most).
2. **Door 5136's report is not carried and not named in any text.**
   - Its header says "this report is carried as history".
   - AC-10 and STAGING-1 carried their records door's refusal; under the cap it could not fit (27,273 bytes).
   - The texts say nothing of #335. Your call.
3. **Round 4's line 1** (not re-cut; I carry it byte for byte) still says "this is the report the window carries as BANNER_DOOR, named as its round 4", and lists your A1–A5 decisions. Your re-cut, if you want one.
4. **A7 (:207) not taken:** both READMEs still say "(branch `claude/libration-phase-1-784211`)".
5. **A8.** If the landing slips past midnight, the banner head, the entry header and the window's head assertion need a one-line re-cut.
   - Also: any later unit's window that asserts MB-1's banner head will see 2026-10-15, not 2026-10-12.
6. **The real run's BANNER_DOOR** must be the fresh door's report under `exchange/session-2026-10-11-claude/`, ending SAFE and named `DOOR-MB1-banner-NNNN.md`. The message fill is `evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-5144.md`, which checks a and b cover.

**Revert:** `cp -p` the r10/ copies back over the package files: `R=<S>/mb1-land/round9; cp -p "$R/r10/"{banner-mb1.txt,land-msg-mb1.txt,log-entry-landing-mb1.txt,README-doors-mb1.md,README-makers-mb1.md,free-tree-window-mb1.sh,free-tree-window-mb1.template.sh,pin_5092.py,SUMS-mb1.txt} "$R/"; cp -p "$R/r10/carry/makers/M-MB1-RECUT-5080-report.redacted.md" "$R/carry/makers/"`. Then remove this round's new files listed above.

**Branch sha pushed: none.** `claude/mb1-recut-5080` is at `db89321a77e298cbfa467c5c88e9bcd054e9a361` by H's local ref, by H's `origin/` ref as last fetched (no fetch made) and by W's HEAD.
