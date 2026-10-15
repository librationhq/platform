*Saved verbatim by the orchestrating hand from door 5126's round-4 SubagentHandback message (the banner door on MB-1's landing package after MB-1 LAND rounds 8 and 9: SAFE, no blocking item; this was the report MB-1's window took as its banner-door input for the round-9 cut, and from maker 5092's round 11 it is a fixed carried row; five advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 04:33 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. This header was re-cut at 18:02 IST, 2026-10-15, on records door 5136's refusal of #335: the clause above had said this file is the run-time input, and the hand's decisions on this round's advisories, which are routing and not classification, are removed; the earlier header is in the session branch's history, commit 78f443d05.*

# DOOR 5126, round 4: the banner door on MB-1's landing package after maker 5092's MB-1 LAND rounds 8 and 9 (`<S>/mb1-land/round9/`)

**Who and when.** Worker 5126, Opus 5.5 (`claude-opus-5-5`), report-only. I built none of MB-1 and none of its package, and I wrote no round of its cure. Clock (`TZ=Asia/Kolkata date`): opened Wed Oct 14 04:26:49 IST 2026, closed 04:31:58 IST.

**What rounds 1 to 3 read, and what each decided.** All three are in the hand's checkout under `exchange/session-2026-10-11-claude/`.
- **Round 1** (`DOOR-MB1-banner-5126.md`, sha256 `94c8b05d064a0c2f374aa5c3644a553b3a03a2b292006877977f771df801ea7a`, ends REFUSED; carried by this landing as a fixed row).
  - **What it read:** MB-1 LAND round 5 (SUMS `985f5caee8aa675b…`).
  - **What it refused**, under its own headings:
    - "**B1. The log entry commits a sentence about the message that the message does not make true.**"
    - "**B2. Two texts say the banner door reads, before the window, the merge on this landing's base, which cannot exist before the window.**"
- **Round 2** (`DOOR-MB1-banner-r2-5126.md`, sha16 `8290b8459a06ff59`, ends SAFE; not carried).
  - **What it read:** MB-1 LAND round 6 (SUMS `fac1c5c85493d8c6…`).
  - **What it signed:** both refusals cured and true. It ran `test_capability_ledger` green on that round's merged index.
- **Round 3** (`DOOR-MB1-banner-r3-5126.md`, sha256 `6c5d77102b04ee0cf87b61aed87fd4eef50a4aaffab816a37f4c859f1ec9b6d6`, ends REFUSED; in H at `cc4594ae2`, not carried).
  - **What it read:** MB-1 LAND round 7 (SUMS `c6bb8aac6f433c08…`).
  - **What it refused**, under its own heading: "**B1. The doors README's table names the run-time report's author as "a fresh banner door", while the same README and the banner say it is door 5126's.**"
  - Its other findings held. It gave four advisories.

**What I touched this round.** Nothing in H (porcelain 0 lines), nothing in W, nothing in the package or the stand-in (I only read them). I ran no fetch, pull or push and made no `gh` write. Reads only: `git ls-remote origin refs/heads/main` (`89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`) and `gh pr list --state open` (0). No module ran, and no walled path was read or written. Containers named 5126: 0. My writes went only under `<S>/5126/r4/`.

**Verdict: SAFE.** Round 3's refusal is cured, and "fresh" is gone from all five texts. Round 3's A1 and A2 are applied and witnessed. The hand's count rule is applied by removal, with the door's own quoted words kept. Every pin, fill, run capture and control string I read holds against the bytes. No sentence in the five texts is false against the bytes I read. The advisories below are wording and record-keeping.

## The charge, item by item

### (5) The bytes first: 21 SUMS entries, five re-pins, the fills
- `shasum -a 256 SUMS-mb1.txt` gives `e4afeaa8257d8ef9…`. I recomputed every entry (sha256, `wc -l`, `wc -c`), and all 21 match:
  - window `38841ff63f968374` (348 lines), message `f47a29f59bb15928` (35), banner `174cc31d4842e907` (1), entry `c5aba717adc23c80` (6);
  - doors README `1c392820ffffafc2` (30), makers README `4c66908cd4581de3` (23);
  - resolver `8c58b927…`, ledger `4029e04e…` and the three copies unchanged.
  - The helper files changed (`controls_r8.sh`, `build_r9.py`); none is carried.
- **The kept files.** The `*.r7.*` files are the bytes round 3 read (`abda52f6…`, `1280632c…`, `643595ed…`, `db5ad9e1…`, `cdd3f8a2…`, SUMS `c6bb8aac…`). The `*.r8.*` files are round 8's (window `5d0abc04…`, banner `174cc31d…`, doors README `6fe84711…`; message and entry equal to round 7's).
- **The window diffs, my own.**
  - Round 7 → 8: `40c40` (`PIN_BANNER`), `43c43` (`PIN_README_DOORS`), `79a80,85` (the two name checks, below).
  - Round 8 → 9: `41,43c41,43`, the three re-pins `PIN_LOGENTRY`, `PIN_MSG` and `PIN_README_DOORS`.
  - The five live pins (lines 40–44) equal the five files' sha256: `174cc31d…`, `c5aba717…`, `f47a29f5…`, `1c392820…`, `4c66908c…`. `bash -n` exits 0.
  - Since round 5's window (`9dbcbfef…`), every hunk is one I have read: the header, the pins, the carry row, the collision and name checks, the A8 trap, `MERGED=1`, the three counts, the A5 raw check, and the staged and residue prints. The origin code is byte-identical to round 5's (`grep` of every `ORIGIN`, `FETCH_URL`, `PUSH_`, `pushinsteadof` and `ls-remote` line, compared).
- **The fills.** I filled the message with `__BASE_SHA__`=`bea2abefc` (a stand-in) and `__BANNER_DOOR__`=`evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r4-5126.md`. Each fill occurs once, the copy maps back to `PIN_MSG` (True), and no placeholder is left.

### (1) Round 3's B1
- **The cure.** Doors README line 18 now reads "| the banner door's report, named in the banner | banner door 5126, the round the banner names | this package as the round the banner names left it | SAFE | measured by the window when it copies it |".
  - Its door cell agrees with line 5 ("two reports of this package's banner door, door 5126: its round-1 refusal and the report the window copies at run time") and with the banner's "Its report on the bytes that land is `…/DOOR-MB1-banner-r4-5126.md`".
- **"fresh" elsewhere.** `grep -c -i fresh` gives 0 in the message, the banner, the entry and both READMEs.
- **B1 is cured.** The judged cell's wording is A1.

### (2) Round 3's A1: the window's new refusals
- **Line 80** refuses `DOOR-MB1-banner-r2-5126.md` by name, in dry and real runs alike: "REFUSE: $BD is door 5126's round 2, a SAFE report on round 6's bytes, not on these".
- **Lines 82–85**, when the name is not `^DOOR-MB1-banner-r[4-9]-5126\.md$`:
  - a real run refuses ("REFUSE: the banner door's report is not one of door 5126's rounds 4 to 9 (DOOR-MB1-banner-r[4-9]-5126.md): $BD");
  - a dry run prints that the name is "a stand-in, admitted under DRY_RUN only; a real run REFUSES it".
- **The `DRY_RUN` admission is sound.** A dry run makes its merge, carry, banner and entry in a temporary clone it deletes, and writes nothing in the landing clone. Only a real run can lead to a commit, and a real run requires the round-suffix name. Round 3's report also fails line 77 (it ends REFUSED), and round 1's fails both line 77 and the collision list.
- **Control 10's copy.** `controls_r8.sh:53` widens only the regex line, by `sed` admitting `DOOR-AC10-banner-r2-5120` beside the round-suffix names. The capture prints "(control 10 window: 1 line widened …)". The origin code that control 10 reaches is byte-identical to the pinned window's (above).
- **Control 16** (a real run naming the stand-in report) gives "REFUSE: the banner door's report is not one of door 5126's rounds 4 to 9 (DOOR-MB1-banner-r[4-9]-5126.md): DOOR-AC10-banner-r2-5120.md", exit 1.
- **Control 17** (round 2's report, under `DRY_RUN`) gives "REFUSE: DOOR-MB1-banner-r2-5126.md is door 5126's round 2, a SAFE report on round 6's bytes, not on these", exit 1.
- Both strings are the window's own.

### (3) Round 3's A2: the banner names round 2's left advisories
- **The sentence.** The banner's THE BANNER DOOR sentence now reads "… four of its round-one advisories, on door 5113's carried citations, two maker figures, the appeals' register case and the stand-in's checkout, are left to the hand, and of its round-two advisories, A2 ("put to the founder" read as ahead of its source) is left as named, for consistency with the other units' signed texts, A4 restates round one's, and A5 (the landing order) is noted, since STAGING-1's banner must sit directly under the Now anchor; the landing message gives the reasons. Its report on the bytes that land is `__BANNER_DOOR__`."
  - These are the message's line-23 words, with "A4 restates round 1's A6, A7, A9 and A10" shortened to "A4 restates round one's".
  - Each disposition matches my round-2 Advisory section and the hand's decision line on that report.
- **The wrap** (the window's `textwrap.fill(width=78, "> ")`):
  - every basename from 5 to 42 characters gives 86 lines, none over 78, and none opening with a digit, a list marker, a heading, a quote mark, a fence, a table bar or a setext rule; no at-sign;
  - my fill gives 86 lines, longest 78, the fill once.
  - The head, the one placeholder and the fill sentence's place at the end pass the window's asserts.

### (4) The hand's rule of 04:13 (`STATE-2026-10-11.md:1830`)
- **The five removals, by word diff against `*.r8.*`:**
  - message line 21: "Door 5113's four findings" → "Door 5113's findings" (deleted: "four");
  - doors README line 25: "on two findings" deleted after "Door 5088 refused round 1"; "on four findings" deleted after "Door 5113 refused the earlier landing package"; "on two sentences" deleted after "Door 5126 refused this package's round-5 texts";
  - the entry, line 6: "refused this landing's earlier package on four findings, the first under rule 36" → "refused this landing's earlier package, the first finding under rule 36". This one is a rewording, not a pure removal: "on four findings" goes and "finding" moves after "first". The round-9 report calls it the hand's own first form. It adds no claim, since door 5113's verdict names rule 36 as its first ground.
- **The banner's count** ("on two sentences") was struck in round 8 (word diff `*.r7.*` → `*.r8.*`), and the banner did not change in round 9.
- **Nothing else changed in round 9:** the makers README and the banner `cmp` equal to `*.r8.*`, and each other text differs from `*.r8.*` only on the lines above.
- **The two counts inside door 5113's quoted verdict stay,** both quoted ("REFUSED, on four blocking findings: …"): message line 18 and the banner.
- **No other count of a refusal's findings** stands beside a door's name in the five texts. I searched every number word or digit before finding, advisory, sentence, ground, item, refusal, blocking, note or count. The other hits:
  - counts of refusals: "Three refusals are carried as history" and "two reports of this package's banner door";
  - counts of register notes: "three notes", "B3, for three notes are counted above" and "with their three notes";
  - "one refusal page" in the product description;
  - advisory counts beside door 5126's name: "four of its round-one advisories" (banner, its four named) and "four of its round-1 advisories" (entry). See A3.

### (5, continued) Runs and controls
- **The dry run.** `dry-run-stand-r9.txt` matches round 7's `dry-run-stand-r7.txt` line for line (sixteen-hex digests masked) except in these lines:
  - the new first line "  banner door: DOOR-AC10-banner-r2-5120.md is not one of door 5126's rounds 4 to 9 (a stand-in, admitted under DRY_RUN only; a real run REFUSES it)";
  - the banner at "86 lines + 1 blank, longest 78";
  - "fix_plan: +87 -0".
  - It shows 12 `carried:` lines, "staged: 43 paths … 12 carried (33 added, 10 modified)" and residue 45. The log entry's inserted bytes are `c5aba717adc23c80`, equal to `PIN_LOGENTRY`. Every line is a print statement of the window or the resolver.
- **Round 8's 17 controls** (`controls-run-r8.txt`). Each is exit 1, and each string is the window's own refusal text:
  - 1–9 and 11–15 are character for character those of round 7 (probe shas masked);
  - 10 runs on the widened copy;
  - 16 and 17 are as above.
  - The stand-in's porcelain was 0 after.
- **Round 9's four pin-off controls** (P1–P4). Their strings ("the message differs from the pinned bytes beyond its two fills" twice, "the log entry is not the pinned bytes", "the doors README is not the pinned bytes") are the window's own, at lines 112, 98 and 99. Their runs left no capture in the package, so the runs are the maker's claim (A4).
- **`check_landing.py`** (main's) `--message` on the filled copy exits 0 with 0 bytes on stderr.
- **`git interpret-trailers --parse`** gives `Landing-Basis`, `Claude-Session` and `Co-Authored-By`; the last blank line is 32 of 35.
- **The guard over the changed texts** (main's `pii.py`; raw, net, trailer count):
  - the message filled `['email'] [] 1`, the trailer only;
  - the banner, the entry and the doors README `[] [] 0`;
  - 0 at-signs in those three.
- **Line openings.** No line of the message, entry or doors README opens with a digit. The entry is six lines.
- **No ledger run is owed.** Rounds 8 and 9 changed texts, one README and the window's input checks. In the merged tree only the doors README's bytes and the run-time report differ from the tree my round-2 run tested green, and the ledger names neither. The real window runs the test itself and refuses a red.

### (6) What did not change
- **The unchanged sentences.** These are the changes since round 7:
  - the banner's THE BANNER DOOR sentence;
  - doors README lines 18 and 25;
  - message line 21;
  - entry line 6.
  - Every other line is byte-identical to round 7's, and my round-3 reading of it stands.
- **The 12 cites.** Main is still `89416c7b7`, and the window's `CITES` list is unchanged since round 5, so they open as round 1 measured. 0 PRs are open.
- **Ruling 241.** The new words quote only the texts' own phrase "put to the founder" and, as before, door headings. None is his.

## BLOCKING
**None.**

## Advisory
- **A1. The README's judged cell for the run-time report reads "this package as the round the banner names left it".**
  - Row 17's parallel cell reads "this package as its round 5 left it", a package round. The only package round the banner names is "round-five", the texts round 1 refused.
  - The intended referent can be recovered from the row's first cell ("named in the banner") and the banner's "on the bytes that land": the bytes as the run-time round read them.
  - "the bytes that land" in that cell would leave no second reading. Wording only.
- **A2. The texts do not name round 3's refusal.**
  - They name round 1's by its headings and round 2 as SAFE, then point to the run-time report. Round 3 refused MB-1 LAND round 7 under the heading quoted at the top of this report, and its A3 and A4 (lesser findings, not applied) are not named in the banner.
  - This report carries that account, so rule 38 is met without a fixed row. Naming it, or carrying `DOOR-MB1-banner-r3-5126.md` (sha16 `6c5d77102b04ee0c`; guard raw `[]`), would match how round 1 is treated. The hand's choice.
- **A3. The rule of 04:13, read to its edges.**
  - Two advisory counts stand beside door 5126's name: "four of its round-one advisories" (banner, its four named) and "four of its round-1 advisories" (entry, enumerated only in the message).
  - Two summaries stand beside door 5113's name without a count: the entry's "the first finding under rule 36" (the hand's chosen form) and the banner's "The order answers its rule-36 finding".
  - All four are true. Whether "findings" in the rule includes advisories, and whether "rule 36" counts as the door's own words, are the hand's readings of its own rule. I do not judge them.
- **A4. Round 9's pin-off controls left no capture.** Their strings are the window's own, and the pin logic they exercise is plain on reading. The runs themselves rest on the maker's table.
- **A5. Carried forward:** round 2's A2 ("put to the founder"; left by the hand) and A5 (R-1's #330 closed unmerged; the guard on STAGING-1's banner binds the order). Round 3's A3 (door 5113's report cites two uncarried maker reports) stands as noted.

## Could not verify
- **The real base of MB-1's turn** (after AC-10 and STAGING-1). The merge's shape and the order guards on it remain reasoning from the stand-in, as in rounds 1 to 3.
- **Round 9's pin-off control runs** (A4). I verified only their strings against the code.
- **`archmap --check`, the module runs and `check_source`.** None was re-run (none is in this brief). The earlier rounds' runs stand.
- **This report as saved.** I checked my text before hand-back: person-data `[]` raw and net, no at-sign, no account name, no home path, last line alone. Its saved bytes, and the window's name, raw-guard and last-line checks on them, are the hand's run.
- **The founder's word beyond the dated rulings on main; the gate, CI, the records door and the real run.**

## Disclosures
- No slip this round. I spawned no agent and touched no container.

SAFE
