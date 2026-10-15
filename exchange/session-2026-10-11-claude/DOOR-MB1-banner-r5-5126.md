*Saved verbatim by the orchestrating hand from door 5126's round-5 SubagentHandback message (MB-1's banner door under §4.8b on maker 5092's round-10 delta, the window's two STAGING-1 banner-head literals: SAFE, BLOCKING none, four advisories; this file was the report MB-1's window took as its banner-door input for the round-10 cut, which landed as PR #335 and was refused by records door 5136 on three landing texts; from maker 5092's round 11 it is a fixed carried row and a fresh banner door's report is the input; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:15 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. This header was re-cut at 17:37 IST, 2026-10-15, on records door 5136's refusal of #335: the clause above had said this file is the run-time input; the earlier header is in the session branch's history, commit 53fb793e2.*

# DOOR 5126, round 5: the banner door on MB-1's package after maker 5092's MB-1 LAND round 10 (the window's STAGING-1 banner-head literals only; §4.8b)

## STATE
- **Who and when.** Worker 5126, Opus 5.5 (`claude-opus-5-5`), report-only. I built none of MB-1 and none of its package, and I wrote no round of its cure. Clock (`TZ=Asia/Kolkata date`): opened Thu Oct 15 16:08:12 IST 2026, closed 16:12:42 IST.
- **H at open:** `5260eb5b8`, with porcelain of 2 lines, both the hand's: ` M exchange/digests/cost-ledger-2026-10-11.md` and `?? …/M-MB1-5092-round22-report.md`.
- **H at close:** `9f9144c16`, porcelain 0. That commit is the hand's records-only commit: `git diff --name-only 5260eb5b8 9f9144c16` gives the cost ledger, the round-22 report and `STATE-2026-10-11.md`.
- **What I wrote, and where:** only scratch files under `<S>/5126/r5/` (two `fix_plan.md` extracts, a merge-tree capture and this draft). That directory is deleted at close.
- **What I did not do:** nothing in H, W, the package or its stand-ins (reads only); no fetch, no `gh`, no module, no window run, no container (0 named 5126), no walled path.
- **One extra read.** I read STAGING-1's landing clone `<S>/5100/land/clone3` with `git show` and the write-free three-argument `git merge-tree`. Both are reads; the clone is not a stand-in of this package. Load at open: 3.91.

**What rounds 1 to 4 read, and what each decided.** All four are in H under `exchange/session-2026-10-11-claude/`.
- **Round 1** (`DOOR-MB1-banner-5126.md`, sha256 `94c8b05d…f801ea7a`, ends REFUSED; carried as a fixed row) refused MB-1 LAND round 5 under "**B1. The log entry commits a sentence about the message that the message does not make true.**" and "**B2. Two texts say the banner door reads, before the window, the merge on this landing's base, which cannot exist before the window.**"
- **Round 2** (`DOOR-MB1-banner-r2-5126.md`, sha16 `8290b8459a06ff59`, ends SAFE) signed MB-1 LAND round 6.
- **Round 3** (`DOOR-MB1-banner-r3-5126.md`, sha16 `6c5d77102b04ee0c`, ends REFUSED) refused MB-1 LAND round 7 under "**B1. The doors README's table names the run-time report's author as "a fresh banner door", while the same README and the banner say it is door 5126's.**"
- **Round 4** (`DOOR-MB1-banner-r4-5126.md`, sha16 `2e6ee4e83d235de3`, ends SAFE) signed MB-1 LAND round 9: window `38841ff63f968374`, SUMS `e4afeaa8257d8ef9`.

**Verdict: SAFE. My sign stands, and it now carries this report's name.** The only package change since round 4 is the window's two banner-head literals, each moved from 2026-10-13 to 2026-10-14 and nothing else. The new literal is the first wrapped line of STAGING-1's final banner, and it stands directly under the Now anchor in STAGING-1's own landing commit (`c0029f0de`, PR #334's head). Every other package file is byte-identical to what round 4 signed.

**One measurement beyond the brief.** On that landing commit's tree, the real base of MB-1's turn short of #334's squash, every one of MB-1's base guards holds as read. The merge with `db89321a7` has exactly the shape the window requires.

## The charge, item by item

### 1. The window
- `shasum -a 256 free-tree-window-mb1.sh` gives `5d491e494599c8db…`, 348 lines. Round 9's kept copy `r9/free-tree-window-mb1.sh` gives `38841ff63f968374`, the window round 4 signed.
- `diff r9/free-tree-window-mb1.sh free-tree-window-mb1.sh` gives `166c166` and `314c314`, 4 body lines.
- Each new line equals its old line with `2026-10-13` replaced by `2026-10-14`, compared in Python: True and True, one date each.
- Both lines carry the same literal, `> **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER`, 78 characters.
- **STAGING-1's final banner.** `<S>/5100/land/banner-staging1.txt` has sha16 `81ffdcb5b09a49e0` (1 line, 4,715 bytes). I wrapped it with STAGING-1's own rule, `free-tree-window-staging1.sh:295`: `textwrap.fill(t, width=78, initial_indent="> ", subsequent_indent="> ", break_long_words=False, break_on_hyphens=False)`. The first line equals the literal: True, 78 characters. The fill sits far from the head, so the first line does not depend on it.
- **STAGING-1's landing commit.** In `clone3`, the commit `c0029f0de` is the one its gate capture `land-capture-staging1-r10.txt` names: "RESULT: GREEN", "BINDING HOLDS", "commit c0029f0de", "pr …/pull/334". Its `fix_plan.md` holds the Now anchor once, and the block under it starts with the literal: True.
- `bash -n` exits 0.
- **The pins.** Lines 40–48 are unchanged, since the diff touches only 166 and 314, and the files they pin are unchanged (item 2). I did not run `pin_5092.py`, which is a writer. The maker's "typed shas re-checked: 7" is its claim, and the unchanged pin lines make it moot.
- **The fixed records.** Every `CARRY_FIXED` row and every `ORIG_FIXED` original in H still hashes to its pin, with its pinned last line: 9 rows and 3 originals, all OK.

### 2. Every other package file
- `SUMS-mb1.txt` gives `744eb76f9658a484`, 22 entries. Each entry verifies (sha256, lines, bytes).
- Of the 22: 17 are `cmp`-equal to round 9's kept copy under `r9/`; 1 changed, the window; and 4 are new helpers that are not carried (`controls_r10.sh`, `build_r10.py`, `stand10_swap.py` and the stand10 fill).
- The 17 include the five texts (banner `174cc31d…`, message `f47a29f5…`, entry `c5aba717…`, READMEs `1c392820…` and `4c66908c…`), the resolver `8c58b927…`, the ledger `4029e04e…` and the three labelled copies.
- `r9/SUMS-mb1.txt` gives `e4afeaa8257d8ef9`, the SUMS round 4 signed.

### 3. The controls
- **The capture.** `controls-run-r10.txt` holds "exit 1" 19 times and "CONTROL DID NOT REFUSE" 0 times. Its last lines read "stand-in porcelain after the controls: stand10 0, HEAD 3e19db3f4; stand 0, HEAD bea2abefc" and "ctl deleted".
- **Controls 1–17** are character for character round 8's strings, with shas and the stand-in's remote name masked. Control 1 now reads "REFUSE: HEAD 3e19db3f4 != 1b983a141". Controls 14 (the raw person-data guard) and 15 ("the carried files are 13, not 12 …") refuse at their own checks, both of which lie beyond :166.
- **stand10.** Its commit `3e19db3f4`, parent `bea2abefc`, author "probe 5092" (address not printed), has numstat `39 25 fix_plan.md` and nothing else. The block under its Now anchor is 67 lines, starts with the new literal and names `DOOR-STAGING1-banner-5140.md`. It is byte-equal to the block in #334's commit `c0029f0de` (Python equality: True). stand10's porcelain is 0.
- **c-date :166.** On round 9's stand-in, which holds the 2026-10-13 head, the control gives "REFUSE: STAGING-1's banner is not directly under the Now anchor: MB-1 lands directly after STAGING-1". That is the window's string at :167.
- **c-date :314.** `controls_r10.sh:88` puts back only :166's literal with `sed '166s/…2026-10-14…/…2026-10-13…/'`, and the capture prints "1 line put back, at line 166c166". The control gives "AssertionError: STAGING-1's banner must sit directly below the anchor", the window's string at :314.
- Every string is the window's own.

### 4. The dry run on stand10
- `dry-run-stand-r10.txt` ends with the window's line "DRY RUN — every refusal passed …".
- **Its diff against `r9/dry-run-stand-r9.txt`** has 4 body lines:
  - line 2: equal after `stand-main.git` → `stand10-main.git` (True);
  - line 28 (the banner step's "above:"): equal after the date (True).
- It prints the stand-in banner report admitted under `DRY_RUN` only; "order: AC-10's and STAGING-1's entries once each, STAGING-1's banner directly under the Now anchor …"; 12 `carried:` lines; "staged: 43 paths …"; "residue: 45 lines"; and the inserted bytes `4198b8a883b7d5f9` (fix_plan) and `c5aba717adc23c80` (log). Both are round 9's values.
- **Its message fill** equals round 9's with "main at bea2abefc." → "main at 3e19db3f4." (True).
- **Control 16** shows a real run refuses that stand-in report.

### 5. The maker's note 3: the log
- Window :327–333 read `session/HANDOFF_LOG.md` whole into `L` for two tests only:
  - `L.endswith("\n")`;
  - MB-1's own header line, `e.split("\n")[1]`, is not already a line of `L`.
  - Then `nl = L + e`, asserted append-only, is written.
- No line of STAGING-1's entry is tested, so the stand-in's round-8 entry cannot change the outcome. The real entry's length can change only the printed "after its line N".
- The maker's "reads no line of STAGING-1's entry" is loose but right in effect, and no landing text carries it.

### 6. The maker's note 4: the name my sign carries
- **Admitted.** `exchange/session-2026-10-11-claude/DOOR-MB1-banner-r5-5126.md` passes the path rule (:75) and the round-name rule (:82, `^DOOR-MB1-banner-r[4-9]-5126\.md$`). It is not in the collision list (:79) or the round-2 refusal (:80); all three were tested with bash's own `[[ =~ ]]` and `case`.
- **This report is the signing report.** It reads the window that will run, while round 4 read round 9's window. The landed bytes are the same under either.
- **The wrap.** The fill `evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r5-5126.md` has the same length as r4's, so the banner wraps to the 86 lines round 4 measured (the banner is unchanged). `PIN_MSG` maps back for any fill.

### 7. The sweep
- **The 2026-10-13 hits** are all the rulings' date or file: message lines 18, 21 and 33; the banner's one; entry line 6.
- **The 2026-10-14 hits** are the copies' date (message line 11) and each README's "Written by maker 5092 on 2026-10-14" (line 3).
- **The lines naming STAGING-1** (message 2, banner 1, entry 1, READMEs 1 each) carry no 2026-10-13 or 2026-10-14 date within 40 characters.
- **No text names STAGING-1's date. No text changed.**

### 8. The guard and the account-name class
- **The guard.** No carried file changed. The window is not carried; its raw kinds are `['email']` from the one trailer-address literal in its A5 check, net `[]`, the same as round 9's.
- **The round-22 report.** `M-MB1-5092-round22-report.md` holds 2 lines with the account's home prefix (counted, not printed). It is named in no package file (`grep -c` 0 in the window and the five texts), and its header says "Not carried". It is now tracked on H's local session branch under `exchange/` (`9f9144c16`); see A3.

### Beyond the brief: MB-1's base guards and merge on STAGING-1's landing commit
`c0029f0de`'s parent is `4de20a160`, AC-10's landing (#332), whose parent is `89416c7b7`. Read from its tree:
- **The order and base guards, each as the window states it, all hold:**
  - the last migration is 0131;
  - there is no `evidence/*/mb-1-2026-10-12`;
  - AC-10's and STAGING-1's heading literals each appear once;
  - MB-1's 203 lines appear 0 times, as do `## 32a` and `## 35`;
  - the ledger is `e8deb960…`;
  - the rulings file is `475970897b525c61`;
  - the 12 cites open as cited (0 failing), and ruling 144's option carries its sentence once;
  - the contract was moved by the base for journeys 3 and 4, and by the tip for journey 1.
- **The merge.** `git -C clone3 merge-tree a2eed0dfb c0029f0de db89321a7`, the three-argument form, which writes nothing, gives:
  - "changed in both" for exactly `ARCHITECTURE_MAP.md` (2 conflict hunks), `exchange/CHECKER_CHANGES.md` (1) and `tools/stranger_sources.json` (0, a clean merge);
  - 6 "merged" (the tip's other modified paths);
  - 21 "added in remote".
  - That is the 2/1 shape and the clean contract the window and resolver require.

## BLOCKING
**None.**

## Advisory
- **A1. The name rule admits both of my signing reports.** Rounds 4 and 5 both pass `r[4-9]`.
  - The bytes that land are identical under either. Round 5 is the one that read the window that will run, so it should be the input.
  - The guard does not force that, and narrowing it would move the window again. The choice rests on the hand's input.
- **A2. The window still types its predecessor's banner head** (investigator 5141's finding 5). It now matches #334's commit. Any later change to STAGING-1's head before MB-1's window runs would refuse again, which fails closed.
- **A3. The round-22 report's account-name lines** are now committed on H's local session branch under `exchange/`. MB-1 does not carry them. They will meet the class (the founder's batch item 11) at the session's records landing. No guard reads `.md` files for it.
- **A4. Round 4's advisories stand as written there.** They cover the README's judged-cell wording, round 3's refusal not named in the texts, the 04:13 rule's edges, round 9's pin-off controls with no capture, and the carried-forward items.

## Could not verify
- **#334's merge onto main and main itself.** No `gh`, no fetch and no `ls-remote` were used this round. The base guards and the merge shape above are read on `c0029f0de`, the gate's commit in STAGING-1's landing clone, not on main. They equal main after STAGING-1 only if #334 squash-merges onto the `4de20a160` it was gated on.
- **The control runs.** I read their captures and did not re-run them (the brief allows no window run). The c-date :314 control's traceback is captured only to its last line.
- **This report as saved.** I checked my text before hand-back: person-data `[]` raw and net, no at-sign, no account name, no home path, last line alone. The saved bytes, and the window's name, raw-guard and last-line checks on them, are the hand's to run.
- **The gate, CI and the records door.** These are out of my lane.

SAFE
