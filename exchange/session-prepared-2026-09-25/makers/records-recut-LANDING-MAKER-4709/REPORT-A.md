*Saved by the orchestrator from maker 4709 (records re-cut, landing A)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 4 of 4 in that transcript.*

## Summary
- **Landing A is cut, pushed and open as pull request #317:** https://github.com/librationhq/platform/pull/317
  - Head `b8b5cf609df2ced1d69cdab84c46aed161eb8af2`, tree `0c4a9dcfcda128c2067d527849401394b723c06f`, on branch `claude/land-records-15A-2026-09-30`. The remote ref reads the same sha.
  - It was cut from `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, the brief's sha; unmoved.
  - It is one records commit that carries no product commit.
- **C's pin:** `83721028b57bf9a589b85c0cbd189ab0d04e76b9`, equal to `refs/heads/claude/checkpoint-continuation-20260923` on the remote at 21:25 IST. Your `83721028b` is confirmed.
- **Diff size:** `git diff --stat origin/main..HEAD | tail -1` gives " 12 files changed, 1082 insertions(+)". `git diff origin/main..HEAD | wc -c` gives **321086** bytes, under the 700,000-byte margin.
- **Not done, by instruction:** I did not merge, wait or poll. Landings B and C are staged by measurement only; nothing of them is cut.
- **Model:** I am Claude Opus 5.5, run at my definition's pinned effort (the brief says the founder asked for high); I cannot observe which setting served.
- **Clock:** `date` read 21:41:56 IST at the close. Every time below was read from `TZ=Asia/Kolkata date`.

## Basis
**Verified.**
- `git fetch origin` then `rev-parse origin/main` gave `aec4670b…`, read at 21:25 IST and again at 21:39 IST.
- `gh pr list --state open` printed `[]` both times.
- `main`'s push CI: `success-condition (the oracle)` is `completed|success` on `aec4670b`. #316 reads CLOSED, `mergedAt` null.
- C's committed tool is `copy-report.py` `41203bad03da2d8494d44d18b9cc9c3f9ec9177351a68932f2ab80d46fd63517`, with witness `7071d155…`. It is byte-equal to my cure (`cmp` exit 0).
- The nine sources, each blob-checked against the pin (`git hash-object` = `rev-parse <pin>:<path>`):
  - rulings 150–160 (11 headings, in BATCH 8, 9 and 10);
  - PR-155 to PR-188 (34 entries);
  - the correction sections appended at 21:14:52 IST in both notes;
  - the new usage-limit note;
  - the three digests' send lines in the docket.
- I read the three door reports the brief names, and PR-188.

**Where the brief is wrong by the bytes, or needed a call.**
1. **The source of the L7 promise.** The brief says "the docket's 14:39 IST line" promises door 4716's L7 A1–A3. That line (2026-09-30T09:09:19Z) records the guard refusal and lists no owed notes. The owed list is in §3 item 2 of `HANDOFF-2026-09-30-landing-day-close.md` ("door 4716's L7 A1–A3 and L8 A1–A7"). Note (ii) cites that note; door 4745's A3 made the same attribution.
2. **Door 4710's item 7 says "the ten sabotages".** Its own finding 3 lists nine: my five and its four. Note (iii) says nine and names each.
3. **Door 4710's item 6 assumes part 15's copies landed with the old disclosure words.** #316 closed unmerged, so none did. Note (iii) item 6 says that, and restates the measured `align()` fact (0 bytes appended with `origin/main` at 316's head).
4. **The subject:** "two handoff notes" became "two **new** handoff notes". Three handoff files are touched: two new, and the Cut C note extended.
5. **One run could not be verified by a GET.** Docket source line 1029 carries a ten-digit run: by its own line, "the mask literal … must be written `x'ffffffff'::bigint`". Its origin is arithmetic, not a web resource. I verified it in memory as equal to the decimal of `0xffffffff` (2³²−1) and listed it under the kind `bitmask-0xffffffff`.
   - Note (iii) item 3 states the rule as "verified at its origin by a read-only request", and its last bullet says this run was "verified by computing it". A door may call that a tension; it is disclosed, not hidden. If you want this run refused instead, the landing stops and must be re-cut.
6. **Basis line:** I used the brief's line verbatim. 316's accepted line ended "(records only)"; the brief's does not. `check_landing` accepts it.
7. **Trailer order:** Landing-Basis, `Claude-Session:` (URL), Co-Authored-By Fable, Co-Authored-By Opus. There is ONE session line, per the standing brief. My harness asks commits to end with the Opus line followed by its session line; the standing brief says that is this same line, and I added no second.

## Landing A: what it carries
12 paths, 1082 lines added, 0 deleted. Byte-prefix checks by Python `startswith` are all True: RULINGS 38479 of 57391; DOCKET 752012 of 835473; PRESUMED 427673 of 533149; Cut C note 38561 of 51432; CHECKER_CHANGES 132984 of 149274; RETRIEVABLE 13033 of 20934; HANDOFF_LOG 127789 of 128310.

| path | kind | added | sha256 (16) at HEAD | guard / marks |
|---|---|---|---|---|
| exchange/RULINGS_2026-09-30.md | extended | +18912 B, 82 lines | 89b225a1b8840788 | 0 |
| exchange/DOCKET-2026-09-26.md | extended (C's lines 961–1045) | +83461 B, 87 lines | d167833ef08f3b7e | 2 runs marked (landed 1020, 1035); 1 disclosure paragraph (landed 965) |
| exchange/PRESUMED_RULINGS.md | extended (PR-155–188) | +105476 B, 276 lines | b357b7f2246492cc | 0 |
| exchange/HANDOFF-2026-09-29-cut-c-performer.md | extended | +12871 B, 69 lines | 69c03e3132b3daa4 | 0 |
| exchange/HANDOFF-2026-09-30-landing-day-close.md | new | 23255 B, 118 lines | 87ae7bb6db85d217 | 0 |
| exchange/HANDOFF-2026-09-30-usage-limit-stop.md | new | 10089 B, 53 lines | 626c442885612bd3 | 0 |
| exchange/digests/2026-09-28-0900.md | new | 4870 B | 5c0ffeb623401d95 | 0 |
| exchange/digests/2026-09-30-0900.md | new | 16234 B | 84e23e2707eeb982 | 0 |
| exchange/digests/2026-09-30-evening.md | new | 10398 B | 83ca5d3ea0d47aee | 0 |
| exchange/CHECKER_CHANGES.md | 3 notes | +108 lines (16290 B) | — | 0 |
| exchange/RETRIEVABLE-2026-09-30.md | section | +56 lines | — | 0 |
| session/HANDOFF_LOG.md | 1 entry | +2 lines | — | 0 |

**Read-back.** Every copy differs from its source only at the docket's source lines 1014 and 1029, plus the one disclosure paragraph. The tool reported, and my read-back found, 0 account names, 0 co-founder names and 0 address tokens in the nine sources' added bytes.

**Machine-numbers rows.** The list lives only in `S/4709/p15A/`, is never committed and was never printed; the path column is the absolute scratch path of the source.

| file | source line | kind | verified how |
|---|---|---|---|
| docket | 1014 | `github-review-id-pr-313` | read-only GET of #313's reviews: 1 match; `libration-door[bot]` APPROVED on `d5a06693` |
| docket | 1029 | `bitmask-0xffffffff` | computed in memory; see Basis item 5 |

**Walled-path mentions.** The docket and presumed additions mention `.env` (PR text, line 1908), and the close note's line 95 is the "never open" list. These are path citations only, with no hold-close content.

**The pin section.**
- It lists 44 distinct paths, in both spellings (full prefix and `P/`), with objects read by `ls-tree` at 83721028.
- It scans 11 files: this landing's files other than RETRIEVABLE itself. 9 of them cite at least one path.
- One citation is unresolved: `P/oracle-5d5a58eb-20260930/`, which the pin does not hold (it was one of the saves the guard refused at 14:39).

**The log line** (clock 21:36 IST): `## 2026-09-30 21:36 IST — records part 15 of 2026-09-30, re-cut (A): the founder's rulings 150–160, the docket to the records commit 83721028, the presumed rulings PR-155 to PR-188, the Cut C performer note's CHECKPOINTs 5–7 and its correction, the close-of-day and usage-limit handoff notes, three sent digests, three register notes (door 4716's advisories; the records copy tool's cure), the pin's section for this landing; records door 4710; no ledger row moves; ruling 89's one line — cut from main aec4670b`

## The register notes, as landed
The quoted blocks were pulled by script from each report's `## Advisory` section, never typed. The full landed text is in the commit, lines 16290 bytes onward past main's 132984; it is also in `S/4709/p15A/notes.md`.

**(i)** This is the 316 note re-used, with every sentence re-checked against main at `aec4670b`. Two edits:
- the location clause now reads "on the records branch as `exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/L8-REPORT.md` (its object at the records commit `83721028` is listed in `exchange/RETRIEVABLE-2026-09-30.md`; this landing does not carry the report)";
- the entry-24 item heading loses its `"charged with …"` fragment, which no source holds verbatim.

A1, A2 and A7 are quoted whole, each with its measurement, as in 316.

**(ii)** This note quotes door 4716's advisories whole, each with "Measured:" and what stays owed:
- **L8 A3** (0127's stale first line): owed to a product landing.
- **L8 A4** (the log line 1538's "closed before any door"): the API gives the CI door's COMMENTED review at 10:05:36Z and the close at 10:16:54Z; the note is the correction.
- **L8 A6** (a design fact for the first real campus): `synthetic` defaults to `false` at 0001:37; no change is owed.
- **L7 A1:** the quoted sentence stands at line 308; the census now lists the module at `ARCHITECTURE_MAP.md:1021` (it was 986 at `fba1b162`). The note is the correction.
- **L7 A2:** the docstring at lines 96–99 stands; the file is bound in `tools/stranger_sources.json`, so its change is owed to a product landing under ruling 123's conditions.
- **L7 A3:** the rounded time; the reflog was not re-read.
- **L1 re-check A1:** `afa45e80`'s compressed clause, against rule 28's proviso at STANDING_AUTHORITY lines 69–71.
- **L1 re-check A2:** "pushed at this landing" appears 6 times: 4 in entries 9–12 (lines 211, 220, 229 and 242) and 2 in entries 15 and 16, of which the phrase is true.
- **L8 A5** went to the founder: PR-179 (3), and item 3 of the evening digest.

**(iii)** The records tool note has four parts:
- what 316's copy did (tool `c145ee4a…`, two review ids marked, none on main);
- door 4710's A1, quoted, with door 4745 concurring;
- items 1–8 of door 4710's re-check verdict item 7:
  1. before and after hashes, and table rows 1, 7 and 9 in words;
  2. what the list admits and cannot;
  3. the hand's rule for the list;
  4. the door's added duty;
  5. the ceilings, with **owed a follow-up (PR-188 (2)): the two unwitnessed properties, the unconstrained kind word and the source-line-only disclosure**;
  6. no 316 copy on main, and `align()`'s 0 bytes appended;
  7. 7 tests with 12 failures before and all passing after; nine sabotages with their counts, the two survivors named;
  8. the revert, which re-opens the bypass;
- this landing's two marks, by landed line, source line, kind and origin.

## The message
The full commit message is `S/4709/p15A/commit-msg.txt`, and the stored commit message equals it (`cmp` exit 0). Its body:
- says #316 was closed unmerged, with door 4745's B1 and B2 quoted verbatim;
- names PR-188 as the adjudication, and PR-188 as what puts the evidence reports in the landings after this one;
- gives each file with its size and range, the two marks by landed line, kind and origin, and the three notes and the pin section;
- lists what is not carried, and why.

It does not contain "the founder has not allowed it", does not count #302 among product landings, carries no figure either door found false, and cites no ruling above 149.

## Checks
- **Quote check** (`S/4709/p15A/quotecheck.py`, over the message and the three notes): "quote check: 41 quoted spans or blockquote lines, 41 found verbatim, 0 not found", exit 0. All 41 matched exactly: no line-wrap or bold-mark allowance was needed. One span, "The changed file signed by an ordinary door: doors 4678 and 4679", is found exact in door 4710's part-15 report (which quotes the 316 note); in the register entry it stands only with bold marks, which the note discloses as "bold marks aside".
- **`check_landing` on the message:** `--message` exit 0.
- **`check_landing` on the committed range** (`--base origin/main --head HEAD`), exit 0:
  - "• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched"
  - "• append-only: ✓ … session/HANDOFF_LOG.md +2 -0"
  - "• trailers: ✓ 1 commit(s) … b8b5cf6 declares: unattended · rulings 89 100 125 · the review: records door 4710 (dispa"
  - "• digests: ✓ 0 claim(s) added"
  - "• person-data: ✓ clean over 1082 added line(s) in 12 file(s)"
  - "check_landing: ✓ all five checks clean"
- **The push** was gated on that exit status: "* [new branch] claude/land-records-15A-2026-09-30".
- **Guard tests:** `PYTHONPATH=WT SPINE_TEST_WORKER=4709 python3 -B -P -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii` gave "Ran 27 tests in 27.510s" / "OK". Container `spine-intake-test-pg-4709` is absent afterwards, and no dangling volume dates from today.
- **Architecture map:** `archmap --check` printed "ARCHITECTURE_MAP.md is byte-equal to regeneration", exit 0.
- **§4.7 (4):**
  - Before creation, a script proved `subject + blank + body + blank + trailers == the commit object's message` and asserted the body holds no `Generated with`, `Co-Authored-By`, `Claude-Session` or `Landing-Basis`.
  - After creation, the API JSON read: "API body == body file: True | API title == subject: True".
- **CI:** `gh pr checks 317`, read once at about 21:40 IST: all nine pending (console witnesses, shards 1–6, the deterministic checker, the door (libration-door)).

## Landings B and C: the staged split
**Sizes.** Each file's diff bytes were measured by a dry run of the cured tool with the B/C list, in my scratch clone at `aec4670b`, as `git diff --cached -- <file> | wc -c`. The clone was reset and cleaned afterwards.
- **B, the doors' reports:** 24 files, **470,034** bytes.
- **C, the makers' and investigation reports:** 17 files, **635,553** bytes.

Each landing also adds its RETRIEVABLE section and a log line, estimated at 10–25 KB. C's margin under 700,000 is therefore about 40–55 KB; I will measure it exactly at the cut.

**B/C machine-numbers list.** It lives only in `S/4709/p15BC/` and was never printed. All three runs were verified by read-only GETs of the pull requests' reviews:

| file | source line | kind | review |
|---|---|---|---|
| part-14 `DOOR-4710.md` | 110 | `github-review-id-pr-302` | COMMENTED on `33f452df` |
| L7 `LANDING-DOOR-4716.md` | 138 | `github-review-id-pr-313` | APPROVED on `d5a06693` |
| part-15 `DOOR-4710.md` | 51 | `github-review-id-pr-302` | COMMENTED on `33f452df` |

**B (doors; destination ← source under P/; diff bytes):**
- `evidence/doors/landing-plan-2026-09-30/DOOR-4708.md` ← `doors/landing-plan-DOOR-4708/REPORT.md`, 33378
- `evidence/doors/r16-part1-2026-09-30/LANDING-DOOR-4716.md` ← `…4716/REPORT.md`, 30014; `-recheck.md` ← `RECHECK-REPORT.md`, 17537
- `evidence/doors/r16-part2-2026-09-30/LANDING-DOOR-4716.md` ← `L2-REPORT.md`, 16696; `-recheck.md` ← `L2-RECHECK-REPORT.md`, 13636; `CI-DOOR-306.md`, 23090; `CI-DOOR-307.md`, 35053
- `evidence/doors/r16-part3-2026-09-30/LANDING-DOOR-4716.md`, 15637; `CI-DOOR-308.md`, 5529
- `evidence/doors/r16-part4-2026-09-30/LANDING-DOOR-4716.md`, 14315; `CI-DOOR-309.md`, 18248
- `evidence/doors/r16-part5-2026-09-30/LANDING-DOOR-4716.md`, 13002; `CI-DOOR-310.md`, 25420
- `evidence/doors/r16-part6-2026-09-30/LANDING-DOOR-4716.md`, 13716; `CI-DOOR-312.md`, 23125
- `evidence/doors/r16-part7-2026-09-30/LANDING-DOOR-4716.md` ← `L7-REPORT.md`, 21735; `CI-DOOR-313.md` ← `ci-door-313-reviews.md`, 20507 (these are the two saves the founder allowed)
- `evidence/doors/r16-part8-2026-09-30/LANDING-DOOR-4716.md`, 26175; `CI-DOOR-315.md`, 990
- `evidence/doors/records-part14-2026-09-30/DOOR-4710.md`, 18919
- `evidence/doors/records-part15-2026-09-30/DOOR-4710.md` ← `records-part-15-DOOR-4710/REPORT.md`, 21176; `DOOR-4710-full-reading.md`, 17072; `DOOR-4710-copy-report-cure-recheck.md`, 19424; `SECOND-DOOR-4745.md`, 25640

**C (makers and the plan):**
- `evidence/investigations/landing-plan-2026-09-30/INV-4705-LANDING-PLAN.md`, 46188
- `evidence/makers/r16-part1-2026-09-30/LANDING-MAKER-4715.md` 85268, `-r2` 67635, `-r3` 43978
- `r16-part2` 36649, `-r2` 29230; `r16-part3` 48016; `r16-part4` 36242; `r16-part5` 28176; `r16-part6` 27740, `-r2` 32470; `r16-part7` 30760; `r16-part8` 37040, `-r2` 10668
- `evidence/makers/records-part14-2026-09-30/MAKER-4709.md`, 28693
- `evidence/makers/records-part15-2026-09-30/MAKER-4709.md`, 29795; `MAKER-4709-copy-report-cure.md`, 17005

## What I did not do, and where I departed from the briefs
- **Not done:** I did not merge, wait or poll, did not cut B or C, did not edit C or W2, did not touch a sealed path, and spawned no agent. The lists are not committed and were never printed.
- **Departures:**
  - the subject word "new";
  - the bitmask run verified by computation, not a GET;
  - note (iii)'s nine sabotages and its item 6 wording, which depart from door 4710's words;
  - note (ii) citing the close note for L7, not the 14:39 docket line;
  - note (i)'s item heading shortened.
- **Not carried:** `agent-ids.md`, which the close note's §3 item 2 lists, because the brief omits it.

## Could not verify
- **CI's outcome:** everything was pending at my one read.
- **Hold-close paraphrase:** that no carried text paraphrases hold-close content is **not established**. I checked walled-path mentions only, and each was a citation or a prohibition.
- **Door 4710's own sabotage results** (first-run-only and mkdir-early passing): taken from its report; I did not re-run its scripts.
- **The reflog times in L7's A3:** not re-read.
- **C's size margin:** only estimated, until cut.
- **The rulings tail:** checked by its headings and the quote check, not re-read sentence by sentence.

## Slips
None known this round. There was no `cd` and no `&` chain, and the one push was gated on `check_landing`'s exit.

## Closure
- **Landing worktree:** `~/Work/.libration-platform-worktrees/land-records-15A-2026-09-30` is left clean (0 status lines) at its pushed head `b8b5cf60…` for records door 4710.
- **Scratch:** only under `S/4709/`: `p15A/` (sources, the list, notes, quote check, message, body) and `p15BC/` (sources, the list, `sizes.tsv`). The scratch clone `S/4709/cure/replay` is reset to `aec4670b` and clean.
- **Container:** `spine-intake-test-pg-4709` is absent.
- **Revert:**
  - Before a merge: `gh pr close 317 --repo librationhq/platform`, the orchestrator's act.
  - After a merge: `git revert --no-edit <the landed commit on main>`.
