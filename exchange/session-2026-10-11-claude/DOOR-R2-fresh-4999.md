*Saved verbatim by the orchestrating hand from worker 4999's SubagentHandback message (DOOR-R2-fresh, the ruling-237 fresh door over R-2's third freeze; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:42 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 4999: fresh re-freeze read of records landing R-2, third freeze (ruling 237)

**Who and when.** Worker 4999 is a read-only door. I built nothing in R-2 and had not reviewed it before. I started at 16:18:47 IST and finished at 16:39:44 IST, both times from `date`. My system context names the model as Opus 5.5 (`claude-opus-5-5`). I cannot read back the effort setting.

**What I read.**
- The six frozen copies.
- The three texts: banner, landing message and landing log entry.
- The resume entry, `S/r1/log-entry-resume.txt`.
- The window, whole, and its diff against `S/r2/free-tree-window-r2.sh`.
- `S/r2/scan-r2-3.sh`, door 4960's copies in `S/4960/payload/` and its redacted copies in `S/4960/redacted/`.
- The maker's `CHANGED-SINCE-4960.txt`, `SENTENCE-RECORD-TABLE.tsv` and `M-R2-third-freeze-report.md`.
- These door reports:
  - `DOOR-R2b-banner.md`, door 4923's rounds 1–3;
  - `DOOR-R2-disclosure-3.md`, door 4960's report. I read it whole and quote none of the spans it withholds;
  - `DOOR-R2-records-pr324.md`, door 4925's report;
  - door 4920's labelled copy, and its local original through scan 5;
  - `S/r2/libration-door-review-324.md`, the repository door's review.
- In H: `THE_HANDOFF.md` §3.17, §3.18, §4.7–§4.9 and §8; the frozen and live rulings files; main's `pii.py`, `fix_plan.md`, `HANDOFF_LOG.md` tail and `tools/session.py` SEALED list, all read by `git show main:`; and commit ancestry by `git log` and `merge-base`.

**What I did not do.** I edited nothing, ran no window or gate, and made no git write, fetch or push.

## 1. The payload

**Hashes and sizes.**
- I recomputed `shasum -a 256` and `wc -c` for all six files and diffed the result against `PAYLOAD-SHAS.txt`: `diff exit 0`.
- `find payload -type f | wc -l` gives 6.
- All six values equal the message table at message:7–12.
- `cmp` against door 4960's copies: the rulings file exits 0 and the labelled door copy exits 0.

**Lines changed since door 4960's copies.** I diffed with `difflib.SequenceMatcher` over physical lines, comparing door 4960's copies with the frozen copies.
- STATE: line 49 replaced, lines 426–427 added.
- BATCH: lines 52, 70 and 92 replaced, lines 197–200 added.
- REFUSALS: line 60 replaced, lines 61–62 added.
- Register: lines 206–208, 211–212, 218, 220 and 223 replaced; lines 226–253 added.
- The script printed `changed/added lines: 49 deleted: 0`.

My classification matches the maker's:

| group | what it is | lines |
|---|---|---|
| A | the session's later writing | 36: BATCH:197–198, plus the register's 8 rows completed in place and 26 rows added (226–251) |
| B | redacted lines | 5: STATE:49, BATCH:52/70/92, REFUSALS:60 |
| C | notes with their blank separators | 8: STATE:426–427, BATCH:199–200, REFUSALS:61–62, register 252–253 |

36 + 5 + 8 = 49. The message's "49 lines differ and none is deleted" is **confirmed**.

**The redactions.**
- All seven are within their lines. Every replacement is 1:1 on its line.
- For register rows 237 and 241, only the task cell's middle span changed (cell index 2 of 9).
- The five that door 4960 listed are byte-identical to its own redacted copies: the frozen copies' first 425, 196 and 60 lines equal `S/4960/redacted`.
- Each of the four files ends with a dated note giving a sha256 and a count. I rebuilt each original (the frozen copy with the redacted lines restored and the note removed) and its sha256 and byte count equal the note's:

| file | rebuilt original | count in note |
|---|---|---|
| STATE | 111173 bytes, `0d240bca…` | 1 |
| REFUSALS | 9211 bytes, `7e51007f…` | 1 |
| BATCH | 38716 bytes, `db269fd3…` | 3 |
| register | 286258 bytes, `c0cf87e9…` | 2 |

**Door 4960's scan, re-run.** `sh S/r2/scan-r2-3.sh S/r2-3/payload H` printed:
```
hits 53; unlisted 0
exit 0
```

**Main's person-data patterns.** I ran `non_fictional_pii` from main's `pii.py` per line and per whole file over the six copies: 0 hits. The banner, the landing log entry and the resume entry also give `[]`. The message gives `['email']`, which is only the attribution trailer. A commit message is not a tree file.

**Group A read under ruling 241.**
- None of the 36 lines quotes the founder.
- Their quotations are of doors' and makers' texts and of tool answers.
- No line carries a path, id, port, credential or hold-close content.
- No group-A line is barred from landing under main's patterns or under ruling 241's quotation rule.
- Two rows overlap selected option texts in the way the hand's own redaction rule names (A1).

## 2. Banner, message and log entry against the frozen bytes

**Bracketed citations in the message table.**
- I checked every bracketed number against the frozen register, by eye and by a script. The script tested that each cell's worker ids and shas appear in the rows it cites.
- Every citation holds.
- Two citations resolve one row up or by the parent commit:
  - [49], "over the same tip", is 758fb6b9 by row 47.
  - [83]: `git log` shows 8e4aaed7c's parent is cbf3fcd89.

**The in-flight count.** I counted rows whose outcome cell reads exactly "in flight": 26 in all.
- 19 are dispatches.
- 7 are continued rounds, at register lines 224 and 242–246, 248.
- 16 are named in the table's last column and 10 in message:44.

**Door 4923's round-3 cures.**
- **B1 applied.** The bytes that land are door 4960's review, verdict given. Door 4920 has its reading and five scans, matching register rows 122, 124, 126, 128 and 140.
- **B2 applied.** See the quotations below.
- **B3 applied.** The log's state sentence is stamped with the freeze clock and lists every post-stop event 4923 named.
- **B4 applied.** The growth sentence is restated; see A2.
- **A1–A4 applied or made moot:**
  - "thirteen open decisions" is gone, because items 1–16 are closed (BATCH:194);
  - ACT-0's hold is named;
  - the batch's 10:23 correction carries the land.sh/CI point;
  - the window diffs itself against its base and refuses an existing capture name.
- A5 was the door's own slip, so nothing applies.

**Quotations, checked byte for byte (§4.7(3)).**
- The repository door's two headings at message:20 equal its `### Ground 3-A …` and `### Ground 3-B …` headings in `libration-door-review-324.md`. The "(BLOCKING)" suffix is rendered as "each marked BLOCKING". The meta line matches at :7.
- Door 4923's B1–B4 headings equal `**B1. …**` through `**B4. …**` in round 3.
- Door 4960's condition and its span-list clause occur verbatim in its report, at :182 and :210.

**Hedges carried as could-not-verify (§3.17).**
- Door 4960: all four items are carried. Its BATCH:46 phrase is cited by line, which ruling 241 requires.
- Door 4920:
  - the reading's six items;
  - the re-check's two;
  - the labelled-copy re-scan's one;
  - scan 5's two, with "the door's" glossed as "the repository door's".
- Door 4923: its four items, at message:20.
- None of them is promoted.

**Clocks.** Each one traces to a record.

| clock | where it comes from |
|---|---|
| 15:14:20 | `FREEZE-TIME.txt` and the three notes |
| 15:03 | DOOR-R2-disclosure-3:5 |
| 08:14:38 | the labelled copy:1 |
| 10:15:38 | `S/r2/SNAPSHOT-TIME-2.txt`, and one frozen register row |
| 08:11:12 | `S/r2/SNAPSHOT-TIME.txt` and STATE:246 |
| 08:09 | STATE:238 |
| 04:22 UTC and 10:14 | REFUSALS:29, :31 |
| 14:45 | RULINGS:3 |
| 14:46 | BATCH:194 and STATE:419 |
| 14:57 / 14:57:07 | REFUSALS:58 and STATE:425 |
| 15:01 | STATE:423 |

**R-1 and ACT-0.** The frozen register has no fresh-door row for either. The only banner doors are 4844 (row 14, three refusals) and 4924 (rows 129–130). The sentence "which neither had at the freeze" is **true**.

## 3. Trailers

- `python3 H/evals/check_landing.py --message S/r2-3/land-msg-r2-3.txt` printed the founder 2026-10-11 basis and exited 0.
- `git interpret-trailers --parse` returned exactly Landing-Basis, Claude-Session and Co-Authored-By, from lines 48–50. Line 47 is the only blank line above them, so they are contiguous.
- The frozen rulings file holds 22 headings, 235 through 256 (`grep -c '^\*\*Ruling '` gives 22).
- The live file adds 257–258 under "BATCH 7", recorded at 15:42:21 IST, which is after the freeze. The frozen copy is a byte prefix of the live file (`cmp` exits 0).
- The basis names 235–256 and the message says the carried file holds 235–256, so the two are **consistent**. See A3 for the phrasing.

## 4. The window

**The diff against its base.**
- The base sha256 `85611860…` and the scan script's `21ad0d29…` match.
- My `diff` of the base against the new window gives exactly the hunk list the script's `EXPECT` string names (12 hunks).
- My diff is byte-identical to the maker's `window-diff-vs-r2.txt`.

**Refusals, by reading.** Each of these refuses before any write to the clone:

| condition | line |
|---|---|
| not on main | 9 |
| HEAD is not a2eed0dfb | 10 |
| origin is not GitHub | 11 |
| the remote's main is not a2eed0dfb | 12 |
| dirty tree | 13 |
| an open pull request | 14 |
| a missing input | 15 |
| a placeholder | 16 |
| the capture file exists | 17 |
| the scan script or base window moved | 20–21 |
| the window differs from its base beyond the named hunks | 24 |
| a payload sha, a payload size, or a sha missing from the message | 27–29 |
| a payload count other than six | 31 |
| an unlisted scan hit | 32 |

**Refusals after the copy.**
- Line 47: a re-hash in the clone.
- Line 48: a re-scan in the clone.
- Line 65: any removed line.

**Failures close it.** A failed `ls-remote`, `gh` or `shasum` gives an empty string, so the comparison refuses.

**bash, not zsh.**
- The loops are at lines 26, 46 and 47: `while read -r sha size path`.
- Under zsh, `path` is tied to PATH, so the maker's warning is right.
- The shebang is `#!/usr/bin/env bash` and the usage line says `bash`.
- Under zsh, `set -u` would in any case abort at line 22's `${BASH_SOURCE[0]}`, before the first loop.

**What it writes, against what the message describes.**
- The writes:
  - the six files;
  - a `\n` and then the two log entries; main's log ends in a newline;
  - the banner under the Now anchor. Main has the anchor exactly once, with the 2026-10-04 banner within 400 characters.
- The message describes exactly these, at message:14 and :46.
- Outside the clone it writes only `S/r2-3/window-diff-vs-r2.txt` and the scan's own temporary directory.
- No landing path is in main's SEALED list, and the four payload paths I checked are new on main.

## 5. Ruling 241 across the texts and copies

**In the three texts**, the founder's words are quoted only in the trailer, at message:48. The brief expected a quoted body sentence; there is none. Message:22 says "only in the trailer", which is true. Its "section 8's clause on backing up records" is a reference, not a quotation. The banner and log entry quote nothing of his. My word-run scan against every selected option text finds no run of 4 or more words except the trailer.

**In the six copies:**
- The section-8 clause appears at BATCH:163, the item-14 addendum. Ruling 241 allows the operative basis clause, and door 4960 kept it.
- RULINGS:29 is in the sanctioned form.
- Already adjudicated by door 4960, cited and not re-quoted:
  - STATE:274 and :328, the stop hook's wording, already on main;
  - STATE:330, already on main;
  - BATCH:46 and RULINGS:69, its could-not-verify items and its A4;
  - BATCH:80, its A2, not applied;
  - BATCH:21 and :93, text the hand drafted.
- Group A quotes nothing of his.

## 6. What a records door cannot get from the repository

**The attestation sentence.** Message:22 says: "That command exists only in the session; a records door cannot retrieve it from the repository, and the hand attests it here." It is present and honest.
- The rulings half of the basis can be retrieved from the carried rulings file. Ruling 237 at :13 says today's holds are cleared this way without his word per landing.
- Ruling 241's selected option text at :29 carries the clause's opening words.
- The rest of the clause lands only in BATCH:163, which is the hand's own record.

**What stays local.** As the message itself says, these also stay local:
- door 4960's report;
- door 4920's later scans;
- door 4923's report;
- this report.

A records door working from the repository alone would record these as NOT ESTABLISHED. One dispatched with the session folder can read them.

## BLOCKING

**None.**

## Advisory

- **A1. Register rows 238 and 240 meet the rule the hand used to redact rows 237 and 241.**
  - The register note says those two rows "repeated phrases of the option text the founder selected".
  - I measured each row's longest word run against that ruling's selected option text:

    | row | longest run | state |
    |---|---|---|
    | original 237, against ruling 253 | 10 words | redacted |
    | original 241, against ruling 254 | 5 words | redacted |
    | 238, against ruling 252 | 5 words | not redacted |
    | 240, against ruling 247 | 4 words | not redacted |

  - I judge this not blocking, for three reasons:
    - the full option texts land in the same commit in the sanctioned rulings-file form;
    - the batch that door 4960 passed carries runs up to 22 words, because the options were composed from it (RULINGS:3);
    - neither row quotes or attributes words to him.
  - Make the next freeze consistent: either apply the rule to every row, or append a dated note that fragments of options carried whole in the rulings file are not withheld.
- **A2. Message:3 says "the second freeze's bytes are a prefix of each".**
  - That is true of the originals: `S/r2/payload` is a prefix of door 4960's copies for STATE, BATCH and REFUSALS.
  - It is false of the STATE and BATCH copies that land, because their in-line redactions at 49 and 52/70/92 fall inside the second freeze's span. REFUSALS still holds.
  - The redactions are disclosed two sentences later, so this is not misleading.
  - Suggested wording: "a prefix of each original; the copies differ from it only within the redacted lines".
- **A3. Two phrases read as stale once rulings 257–258 land.**
  - The banner says "the founder's twenty-two rulings of this date", and message:22 says he "answered twenty-two questions in six rounds in this session".
  - Both are true within the texts' explicit freeze stamp (15:14:20).
  - Rulings 257–258 (batch 7, recorded 15:42:21) were recorded before these texts were written (16:04 mtime). When they land in the same file, the banner will read as wrong.
  - If touched, add "by the freeze". Any edit goes back to a door.
- **A4. The trailer says "the disclosure review is door 4960's".**
  - Door 4960's reading excludes the 36 later lines, which is its own hedge "Bytes after 15:03 IST".
  - This door reads those lines, and message:16 says so.
  - It is incomplete but not false. Do not edit it after this read without a re-check.
- **A5. Nothing pins the texts the window copies to the bytes I read.**
  - The window pins the payload, scan script and base, but not the banner, the landing log entry, the resume entry or itself.
  - Here are the sha256 values I read:

    | file | sha256 |
    |---|---|
    | `free-tree-window-r2-3-clone.sh` | `321ff27b3c01b5229eb1847e73052b381a05e85bebf69cc1cf28b07a495625ce` |
    | `land-msg-r2-3.txt` | `41a194f5b49f16d088285105d36e7a1873f5474b6a1d82b8dd20f6fe3eff167a` |
    | `banner-r2-3.txt` | `22dc0a57c7edd9b40679bc72f6d6b11fb5aee61a062afc50730dbfabc77ef24c` |
    | `log-entry-landing-r2-3.txt` | `b341564f9daf8c9375a38ad9b1a7aefba643906f6b9a56b4c62eca6bf76fe427` |
    | `r1/log-entry-resume.txt` | `b8c3d8df09b005f47da3383c31b84c83ca3fa4f19a0a485a21647c3045807deb` |

  - Check these by command before the window runs, as required by §3.2.
- **A6. The window's origin check at line 11 is not anchored at the start.**
  - It refuses ordinary non-GitHub origins.
  - A deliberately crafted URL or path ending in `github.com/librationhq/platform` would pass.
  - A later window should anchor it: `^(https://|git@)github\.com[:/]…`.
- **A7. The base window pinned at `85611860…` is not byte-for-byte what door 4923 read.**
  - It carries the capture-file rename made after round 3 (maker 4983's could-not-establish).
  - The new window replaces those lines (hunk 52,53c65,68), and I read the new window whole.
  - So "doored" describes the base's lineage, not its exact bytes.
- **A8. Smaller precision points.**
  - Table row QG-1r says "on 1a1cbd007" for door 4914, but row 100 says door 4914 read c69bedcaa.
    - `git merge-base --is-ancestor` shows c69bedcaa is an ancestor of 1a1cbd007.
    - The guard file it read does not change between the two (`git diff --stat` touches only the two ConsoleShell files).
    - The table header's "or one beneath the tip" covers it.
  - The banner's "repeat option texts he selected" is stronger than the note's "repeated phrases of".
- **A9. My slips, on the record.**
  - **A `cd` in a command chain.** One command began `cd <tmp>/4999; …` (the §8 E-3 class). It moved only into my own scratch, and every path in it was absolute.
  - **A traversal of other workers' scratch.** A `find` over the scratchpad, looking for a kept 286258-byte original, pruned `r2/clone` and `r2-3/clone` but walked other workers' scratch clones. Those clones may contain tracked walled directories. The search read directory entries only.
    - A second find that printed only a count found 0 walled-path files in the size window, so `wc` read no walled bytes.
    - No walled path was printed.
  - **Harmless errors.** One zsh `=` expansion error and one ugrep complexity error.

## Could not verify

- **The founder's continuation command and its section 8.** They exist only in the session. I verified only the rulings-file corroboration described in item 6.
- **The window's network checks.** I did not run the window: the remote's main, open pull requests and the clone's origin are unchecked.
- **Gate and CI outcome.** Whether the gate and CI go green with the banner and log entries in place, for example main's corpus and door-file tests over `fix_plan.md`.
- **The hand's own scan re-run after the register's two redactions.** No capture exists; `scan-output.txt` is dated 15:15. My own run on the current bytes gives the same `hits 53; unlisted 0`.
- **Whether an automatic push reviewer accepts the payload.**
- **The remote.** Whether #324 and its commits are still readable there. I read the repository door's review from the scratchpad copy, not from GitHub.
- **The live originals.** I verified the second-freeze prefix and the note shas against door 4960's copies and rebuilt originals. The live files have grown since; the live register is 341293 bytes.
- **This door's own effort setting** and the served models of doors 4920, 4923 and 4960. None carries a served-model line.

Scratch at `<tmp>/4999/` was deleted at 16:39:50 IST. Nothing was written in any worktree.

SAFE
