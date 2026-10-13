*Saved verbatim by the orchestrating hand from door 5126's round-2 SubagentHandback message (the banner door on MB-1's landing package after MB-1 LAND round 6: SAFE, no blocking item; B1 and B2 cured and true; A1–A5, A8 of round 1 taken and verified; the ledger test green on round 6's merged index built with no work tree; five advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 04:04 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decisions: A1 taken — one sentence naming this door's round-1 refusal and the lesser findings left, and its round-1 report carried as a fixed row, in a maker round 7 (then this door's round 3); A3 taken in the same cut; A2 ('put to the founder' → 'awaiting the founder') left as named for consistency with the other units' signed texts — the batch is his, in the state notes; A4 the hand's; A5 noted.*

# DOOR 5126, round 2: the banner door on MB-1's landing package after its cure (maker 5092's MB-1 LAND round 6, `<S>/mb1-land/round9/`)

**Who and when.** Worker 5126, Opus 5.5 (`claude-opus-5-5`), report-only. I built none of MB-1 and none of its package, and I wrote neither round's cure. Clock (`TZ=Asia/Kolkata date`): opened Wed Oct 14 03:53:53 IST 2026, closed 04:02:58 IST.

**What round 1 read, and what it refused.** My round-1 report is `exchange/session-2026-10-11-claude/DOOR-MB1-banner-5126.md` in the hand's checkout (sha16 `94c8b05d064a0c2f`, ends REFUSED). It read the package as MB-1 LAND round 5 left it:
- SUMS `985f5caee8aa675b…`;
- the window `9dbcbfef…`, the message `e7aecd62…`, the banner `070bace0…`, the entry `43c3e239…`, the READMEs `8159a79f…` and `5bfc2378…`;
- the ledger `4029e04e…`, the resolver `8c58b927…` and the three labelled copies;
- the five fixed records and the three originals in H;
- my own `merge-tree` and scratch merge on a copy of the stand-in (main after STAGING-1, modelled at `bea2abefc`).

It ran `test_capability_ledger` on a merged index: green with the packaged ledger, red with main's. It refused on two findings, headed in its own words:
- "**B1. The log entry commits a sentence about the message that the message does not make true.**" The entry said the message carries every ruling it cites with its line, but rulings 64, 89, 123 and 235 had none.
- "**B2. Two texts say the banner door reads, before the window, the merge on this landing's base, which cannot exist before the window.**" These were message line 24 and the doors README's line 23.

It also gave ten advisories, A1–A10. Everything else it measured held.

**What I touched this round.** Nothing in H (porcelain 0 lines at close), nothing in W, nothing in the package (I read only) and nothing in the stand-in (porcelain 0 lines at close). I ran no fetch, pull or push and made no `gh` write. Reads only: one `git ls-remote origin refs/heads/main` (`89416c7b76aaa5b87ef0dcd0c530a72fb64d5cee`), `gh pr list --state open` (none open) and `gh pr view 330` (state `CLOSED`, `mergedAt` null). No module ran except `test_capability_ledger`. No walled path was written: my merged index was built in a bare mirror and copied out with a filtered `checkout-index`. Containers named 5126: 0. My writes went only under `<S>/5126/r2/`.

**Verdict: SAFE.** Both blocking findings are cured in the texts, and the cures are true. The advisories the cure took (A1, A2, A3, A4, A5 and A8) hold against the bytes. The window's three code changes are present, reachable and witnessed. `test_capability_ledger` is green on round 6's merged index.

## The charge, item by item

### (5) The bytes first: 22 SUMS entries, five re-pins, the fills
- `shasum -a 256 SUMS-mb1.txt` gives `fac1c5c85493d8c6…`. I recomputed every entry (sha256, `wc -l`, `wc -c`), and all 22 match.
  - The new or changed files: the window `8cbe0646468ceaf6…` (341 lines), the message `7145e92518694090…` (32), the banner `b4b6e433d82ce029…` (1), the entry `50da256912d5349f…` (6), the READMEs `22a82dfef6503379…` (29) and `4c66908cd4581de3…` (23), and the table `e013ee96855a146d…` (39 lines: 38 rows; 12 lines differ from round 5's, the header and 11 rows).
  - Unchanged: the resolver `8c58b927…`, the ledger `4029e04e…`, and the copies `0bd08f85…`, `cddda622…` and `0301ad64…`.
- **The `*.r5.*` files are the bytes round 1 read.** They hash to `9dbcbfef03d70050`, `e7aecd62fb5e3ffe`, `070bace04e05c4b2`, `43c3e2395d186b81`, `8159a79fd5cd93af` and `5bfc23789bf3796c`.
- **The window diff.** My own `diff free-tree-window-mb1.r5.sh free-tree-window-mb1.sh` has four hunks, the same content as `WINDOW-DIFF-r6-vs-r5.txt` (that file is in unified format):
  - `40,44c40,44`: the five pins, each equal to its SUMS line;
  - `194c194,195`: the A8 comment and trap;
  - `203c204`: `MERGED=1; ` before the merge;
  - `282c283`: the A5 raw check.
  - `bash -n` exits 0. Nothing else moved, including the `CITES` list, the order guards and every other refusal.
- **The fills.** I filled the message with `__BASE_SHA__`=`bea2abefc` (a stand-in) and `__BANNER_DOOR__`=`evidence/doors/mb-1-2026-10-12/DOOR-MB1-banner-r2-5126.md`, then replayed the window's lines 97–106. Each fill occurs once, and the copy maps back to `PIN_MSG`: True. No `__X__` placeholder is left.

### (1) B1: the rulings now carry their lines
- **The new cites, opened at `89416c7b7` with `git -C H show "89416c7b7:<file>" | sed -n <n>p`:**
  - `exchange/RULINGS_2026-09-24.md:78` → "## 64 · INSTRUMENT CHANGES LAND BY THE HAND UNDER A THIRD DOOR, …";
  - `:989` → "## 89 · THE LIGHTER PROCESS FOR EVERY LANDING; …";
  - `exchange/RULINGS_2026-09-30.md:15` → "## 123 · A RE-BINDING OF THE NAMED REPLAY'S SOURCE CONTRACT …";
  - `exchange/RULINGS_2026-10-11.md:5` → "**Ruling 235 — who writes the checker-change register entries …".
- **Where the message now carries them:** msg:22 opens "Ruling 123 (exchange/RULINGS_2026-09-30.md:15), for the one bound file MB-1 moves". msg:26 opens "The instrument (rulings 64 and 89, exchange/RULINGS_2026-09-24.md:78 and :989; 123, exchange/RULINGS_2026-09-30.md:15; and 235, exchange/RULINGS_2026-10-11.md:5)".
- **The count.** I stripped every quoted span, then listed every ruling or rule the message names outside quoted words:
  - 144 (lines 3 and 30, `:154`);
  - 125 (line 9, `:27`);
  - rule 38 (line 11, `:158`);
  - 123 (lines 15 and 17 in the doors' labels, and lines 22 and 26, `:15`);
  - 64 and 64(b) (the labels on lines 15 and 17, and line 26, `:78`);
  - 89 (line 26, `:989`);
  - 235 (line 24 by file, and line 26, `:5`);
  - 265 and 276 (lines 20 and 30, `:21` and `:51`);
  - 13 (line 30, `:262`).
  - The subject's tag "(rulings 64 89 123 144 235)" carries no lines, as a subject does, and each of those five has its line in the body.
  - Rule 36 appears only inside door 5113's quoted words on line 18.
- **So entry line 6, "The landing message carries every ruling it cites with its line.", is now true. B1 is cured.**

### (2) B2: msg:24 and the doors README's :23, in my wording
- **The sentences.**
  - msg:24 now reads "…the banner door read the resolver, and the join, the map's hunks and the contract's merge as made on a stand-in of this base, and read the ledger change, the READMEs and the labelled copies' first lines as they land; the window asserts the join, the map, the contract and the ledger on this base at run time."
  - README:23 says the same, ending "…on this base when it runs."
- **True of round 1.** I read the resolver's code. I read the join, the map's two conflict hunks and the contract's clean merge on a copy of the stand-in. That covers my `merge-tree` there, the resolver's rule applied by my own code to its conflicted register, and the maker's dry-run and rehearsal captures of the resolver's output. I read the ledger change, both READMEs and the three first lines in the bytes that land.
- **True of round 2.** On a fresh bare mirror of the stand-in (`git clone --mirror --no-hardlinks`, so no work tree was written), `git merge-tree --write-tree bea2abefc db89321a7` exits 1 with the same result tree as round 1, `a97c8485d2573b5b8217353c8c5579d1bbe77862`.
  - It conflicts on exactly `ARCHITECTURE_MAP.md` (2 hunks) and `exchange/CHECKER_CHANGES.md` (1 hunk), and `tools/stranger_sources.json` auto-merges.
  - The ledger file and the copies are byte-unchanged, and I read the two changed READMEs whole.
- **What I did not read, either round.** I read no join, map or contract on the real base, main after STAGING-1, which does not exist yet. I regenerated no map: `archmap` is not in my brief, and its byte-equal line is the maker's capture. I did not run the resolver itself; I read its code and the maker's captures of its output.
- **The two sentences now claim no more than that. B2 is cured.**

### (3) A1: the banner's wrap
- **The window's own call** (`textwrap.fill(width=78, "> ")`, line 303), with my round-2 path as the fill: 75 lines plus a blank, longest 78. No line opens with a digit, a list marker, a heading, a quote mark (straight or curly), a fence, a table bar or a setext rule. No at-sign, person-data `[]`, the fill once.
- **Every basename from 5 to 42 characters, 10 and 38 included:** no bad opening and none over 78 (checked one by one).
  - At 43 characters or more, the unbreakable fill overflows (79 at 43), and the window's own assertion would refuse. That fails closed, and my basename is 26 characters.
- **The fill sentence is now the banner's last:** "… THE BANNER DOOR. A fresh banner door read this package before the window; its report is `__BANNER_DOOR__`." Its head and its one placeholder pass the window's asserts.
- **The other A1 edits are true.** "and its B2" now precedes the second 5088 heading, and "investigator 5073's report and maker 5080's two" are the carried reports.

### (4) A2, A3, A4, A5, A8 against the bytes
- **A2.** msg:5 reads "19 files the branch carries under …". `grep -c '19 records'` gives 0 in the message, banner and entry. Line 11's "nine records and two READMEs" stands, so the message now uses one meaning of "record". Taken.
- **A3.** The makers README's line 19 now reads "The landing message cites two of these reports." It cites 5073 (quoted) and 5080 r2 (its times, stated as its claim). True. Taken.
- **A4.** "batch item 9" occurs once each in the message (line 7), the banner and the entry (line 4), each with `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1729` and "a line main's copy of that file predates".
  - In H, line 1729 opens "- *(22:14 IST) **Added to his next batch — item 9, the register's numbering:** entries keep the headings their branches carry …", and the file is tracked and clean.
  - Main's copy (`89416c7b7`) is 427 lines and ends with its frozen-copy note of 2026-10-11 15:15 IST. It holds neither "the register's numbering" nor the 22:14 line (0 and 0). "Predates" is true.
  - Taken; see the advisory on the wording "put to".
- **A5.**
  - Window line 283 refuses on the raw kinds for a README or for `{ED}/{BD}`: "the person-data guard returns {raw} for {p} on its raw text (a README and the banner door's report must be clean with or without the trailer exemption)".
  - Control 14's string in `controls-run-r6.txt` is that refusal, prefixed "REFUSE: ", on door 5075's round-7 report (raw `['email']`, net `[]`, ends SAFE), exit 1.
  - The doors README's line 29 now says that the window checks the raw text for that README and for the banner door's report, and the net text for the rest. That matches line 283.
  - Taken.
- **A8.**
  - Window line 195: `CLEANUP=""; MERGED=""; trap 'rc=$?; …; if [ "$rc" != 0 ] && [ -n "$MERGED" ] && [ -z "$DRY_RUN" ]; then echo "  the clone $D now holds the merge or the staged carry: discard it and make a fresh clone of main before any re-run"; fi' EXIT`. Line 204 sets `MERGED=1; ` before the merge.
  - The throwaway's capture `a8check/real-run-a8.txt` ends with the A5 refusal and then "  the clone <R>/a8check/throw now holds the merge or the staged carry: discard it and make a fresh clone of main before any re-run".
  - Its window `a8check/window-rehearsal.sh` differs from the pinned window on line 114 only (it admits the stand-in's fetch URL).
  - The capture holds no exit-status line. I probed the trap's form in a scratch `bash -c` (a refusal by `exit 1` under `set -euo pipefail`): it printed the trap's line with `rc=1`, and the shell exited 1. The EXIT trap does not change a refusal's status.
  - Taken, as a message rather than a guard: the window still cannot stop a hand from re-running in a used clone.

### (5, continued) The dry run, the ledger and the 14 controls
- **The dry run.** `dry-run-stand-r6.txt` matches round 5's `dry-run-stand-1.txt` line for line, with sixteen-hex digests masked, except the banner line ("75 lines + 1 blank, longest 78; …") and `fix_plan: +76 -0`. It shows 11 `carried:` lines, each `pii []`, the two READMEs at `22a82dfef6503379` and `4c66908cd4581de3`, residue 44, and the log entry at `50da256912d5349f`.
  - Its `BANNER_DOOR` stand-in, door 5120's round-2 report, passed the new raw check (`pii []`).
- **Is a ledger run owed before the window? No.**
  - Round 5's green ran inside the window's real path, on the same base, tip, resolver and ledger.
  - Round 6 changes, in the merged tree, only the two READMEs' bytes and the banner door's report. The ledger names neither of them; its one `mb-1-2026-10-12` path is `DOOR-MB1-a-r2-5087.md`, unchanged.
  - The real run runs the test anyway and refuses a red. `SKIP_LEDGER` is refused without `DRY_RUN` (line 68; control 8).
  - I ran it myself on round 6's merged index all the same: green (below).
- **The 14 controls.** Every string in `controls-run-r6.txt` is the window's own refusal text, character for character, and each exited 1:
  - 1–13 as in round 5, with fresh probe commits `9cdf76ffb` (the `## 32a` base) and `e29effa38` (the moved ledger);
  - 14 is the A5 control above.
  - The stand-in's porcelain was 0 after.

### (6) What did not change
- **The unchanged sentences.** The changed lines are exactly:
  - message 5, 7, 22, 24 and 26;
  - entry 4;
  - doors README 23 and 29;
  - makers README 19;
  - in the banner: the item-9 clause, "its B2", the carry sentence's two edits, and the fill sentence moved to the end.
  - Every other line is byte-identical to round 5's, and my round-1 reading of each stands as written there (item by item in that report). I do not repeat it.
- **The 12 cites.** Main is still `89416c7b7` (`ls-remote`). The window's `CITES` list is unchanged, so the 12 lines open as round 1 measured. The rulings file is `475970897b525c61…`.
- **Ruling 241.** The new sentences quote nothing; the only words of his remain ruling 144's operative clause.
- **The guard over the changed texts** (main's `pii.py`; raw, net, trailer count):
  - the message filled `['email'] [] 1`, the trailer only;
  - the banner wrapped, the entry, and both READMEs `[] [] 0`;
  - 0 at-signs in the banner, the entry and both READMEs.
- **Trailers and `check_landing`.** `git interpret-trailers --parse` gives `Landing-Basis`, `Claude-Session` and `Co-Authored-By`; the last blank line is 29 of 32. Main's `evals/check_landing.py --message`, on the filled copy, exits 0 with 0 bytes on stderr and the basis line on stdout.
- **The entry.** Six lines (`grep -c ''` 6), opening `\n## `.

### The hand's question: must the texts name round 1, and is a fixed row owed?
- **Rule 38 does not require either.** The texts rest on this report, the window's `BANNER_DOOR`, and not on round 1's. This report opens with round 1's reading and both of its blocking headings, copied from that report. So the refusal's account is retrievable from the tree once this file is carried.
- **No fixed row is owed.** If the hand chooses to carry round 1, it is guard-clean as saved (raw `[] [] 0`, 0 at-signs, 0 account-name strings), so the doors README's "three carried files" count would still hold.
- **§4.8b's lesser-findings line is not met.** It reads "say in the banner which lesser findings you did not apply and why", and the texts name neither round 1's refusal nor the four advisories left. The precedents differ:
  - EM-1's texts carry door 5122's round-1 refusal as a fixed row and name it in the banner;
  - the appeals' banner says "The banner door refused this package as round fourteen left it and read the cure";
  - STAGING-1's message names door 5121's advisories taken and left;
  - AC-10 left its round-1 refusal unnamed for the records landing (door 5120 round 2's A2).
- **I do not block on it**, because nothing the texts say is false for its absence. It is A1 below, the hand's to decide. Any added sentence re-pins and returns here.

## BLOCKING
**None.**

## Advisory
- **A1. The texts do not name this door's round-1 refusal, nor which of its lesser findings were left** (round 1's A6, A7, A9 and A10).
  - §4.8b asks the banner to say which lesser findings were not applied and why. EM-1's and the appeals' banners name their banner door's earlier refusal, and AC-10's did not (door 5120 round 2's A2).
  - One sentence would close it, for example: "The banner door refused round five's texts on two sentences (the entry's claim about the message's ruling lines; the attribution of what it read) and read the cure; its advisories on door 5113's carried citations, two maker figures, the appeals' register conflict and the stand-in's checkout are left to the hand."
  - Carrying `DOOR-MB1-banner-5126.md` as a fixed row (sha256 to be read at the time; sha16 `94c8b05d064a0c2f` as saved) would match EM-1's form. It is not owed under rule 38, since this report carries round 1's account.
  - Either change re-pins and needs a re-read.
- **A2. "put to the founder as batch item 9" runs slightly ahead of its source.**
  - `STATE-2026-10-11.md:1729` says the item was "Added to his next batch", and the 22:19 handoff lists the batch as open.
  - I cannot establish that the batch has been put to him. "awaiting the founder as batch item 9" would match the source.
  - The cited line is also retrievable only from the hand's local session branch until the records landing; the texts disclose that main's copy predates it. STAGING-1's signed texts used the same form (door 5121's rounds 2 and 3).
- **A3. The banner reads "refused round 1 under the headings "Ruling 123 / …" and its B2 "Ruling 64(b) / …"".** The first heading is unlabelled and the second is labelled "its B2". This is wording only, and both spans are verbatim.
- **A4. Round 1's A6, A7, A9 and A10 stand as written there.**
  - A6: door 5113's carried report cites two uncarried maker reports and quotes rule 36's text, which is already on main.
  - A7: two maker figures not in the texts.
  - A9: the appeals' register conflict.
  - A10: the stand-in `round9/stand` is a checked-out clone holding the 43 walled files on disk.
- **A5. Landing order.** R-1's PR #330 is `CLOSED` without merging (`mergedAt` null), and the hand's state at 03:47 records R-1's cure6 in its door's round 6. No MB-1 text names R-1, and no MB-1 guard depends on it: R-1 touches none of MB-1's paths, the ledger, the register, the map, the contract, the migrations or the cited files. One guard binds the order: STAGING-1's banner must sit directly under the Now anchor, so the window refuses if R-1, or any landing with a banner, lands between STAGING-1 and MB-1.

## Could not verify
- **The real base of MB-1's turn.** It does not exist until AC-10 and STAGING-1 land. The merge's shape and the order guards on it remain my reasoning from the stand-in, as in round 1.
- **`archmap --check`, the other modules and `check_source`.** They are outside my brief and were not re-run. The maker's round-5 captures stand.
- **The A8 rehearsal's exit status.** It is the maker's claim, since the capture holds no status line. My probe shows the trap keeps a refusal's exit 1.
- **This report as the hand saves it.** I checked my text before hand-back: person-data `[]` raw and net, no at-sign, no account name, no home path, last line alone. The saved bytes and their sha are the hand's to read, and the window re-checks the last line and the raw guard.
- **The founder's word beyond the dated rulings on main**, as in round 1.
- **The gate, CI, the records door and the real window run.** These are out of my lane.

## Runs, pasted
`test_capability_ledger` on round 6's merged index, built with no work tree:
- `git clone --mirror --no-hardlinks` of the stand-in, then `merge-tree` and `read-tree` into a private index.
- In my own code: the register as HEAD's plus the addition, and the map as HEAD's hunk side. Then the packaged ledger, the eight fixed carried files and both round-6 READMEs, with my round-1 report standing in for the banner door's file, each written with `hash-object -w` and `update-index --cacheinfo`.
- `diff-index --cached` against `bea2abefc` gives 42 paths, 32 A and 10 M. 27 of the branch's 30 paths sit at the tip's blob.
- A filtered `checkout-index` to a copy: 1817 files, 0 walled (43 walled names in the index, excluded, none written anywhere).
- `git init` and `add -A -f`; `SPINE_TEST_WORKER=5126`, `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=<copy>`, `python3 -P`, Python 3.14.3.
- `uptime` before: `load averages: 4.36 4.68 4.70`. Result: exit 0, `Ran 3 tests in 0.637s`, `OK`. Load after: `3.85 4.56 4.66`.
- No `__pycache__` in the copy (0). The mirror, the index and the copy are deleted.

## Disclosures
- No slip this round. No walled path was written: round 1's disclosed checkout slip was not repeated.
- I spawned no agent and touched no container.

SAFE
