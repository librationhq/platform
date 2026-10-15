*Saved verbatim by the orchestrating hand from maker 4976's round-17b SubagentHandback message (texts only: line 7 re-attributed to the carried signing report and the round-13 stand-in; the tip unchanged at c51a506d1; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:28 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4976, round 17b: line 7 of the message re-attributed

The two clauses on line 7 of `land-msg-appeals.txt` now rest on the signing banner door's carried report (door 5123, round 3) and on the round-13 stand-in, whose report is carried. `diff` against `.r17` shows `7c7` only. `PIN_MSG` is the only pin that moved.

The window's dry run on SB2 passes, with `test_capability_ledger` OK, and the one-word control refuses.

**One thing the grep found that this round's scope kept me from fixing:** the doors README's banner row still says the signing banner door read the package "as maker 4976's round 15 left it". The details are under the grep.

**Housekeeping:**
- No branch commit. The tip stays `c51a506d1f5706796eff6d10c181aad4f39e77d8`, and W's porcelain is 0 with `--ignored`.
- I did not touch `clone5`, any capture, H or the branch on origin. Nothing pushed, no fetch, `gh` reads only. Containers named 4976: 0.
- The round-17 message and window are kept beside as `land-msg-appeals.r17.txt` and `free-tree-window-appeals.r17.sh`.

## Line 7, before → after (only the two clauses change)

**Clause 1**
- Before: "…meets MB-1's changes on both sides: on each of two stand-ins of this base, eight files conflict, five beyond the three below (…)"
- After: "…meets MB-1's changes on both sides: on the real base, main fafca3cf0, as the signing banner door's report, carried, measures it, and on the round-13 stand-in of this base, eight files conflict, five beyond the three below (…)"
- Grounds:
  - Door 5123's round 3, item 2, at `:119`: "the plain merge from `a2eed0dfb` conflicts in 8 files".
  - The round-13 maker report, carried, at `:60`: "On my stand-in of that base it **conflicts in 8 files**: the three, plus `api/app.py`, `api/receipt_door.py`, journey 1, `test_member_door.py` and `web/src/ReportPage.tsx`".

**Clause 2**
- Before: "…as MB-1's re-made package lands it (banner door 5123's A2; each shape is proven on a stand-in)."
- After: "…as MB-1's re-made package lands it (banner door 5123's A2): the conflicting shape on the round-13 stand-in, and the clean shape on the real base, where the signing banner door's report, carried, measures 0 bytes after MB-1's 203 lines."
- Grounds:
  - The round-13 report, carried, at `:151`: "conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md tools/stranger_sources.json" on SB.
  - Door 5123's round 3, at `:118`: "0 bytes after MB-1's 203 lines, so the register merges clean (the TWO shape)".
  - At `:90` it also reports the real-base merge conflicting in `ARCHITECTURE_MAP.md` and `tools/stranger_sources.json` only.

The rest of line 7 is unchanged. That includes "on the stand-in, six files, …, five of which conflict under the plain merge (door 5063's round-10 A2)", which rests on door 5063's round-10 report, carried. `__BANNER_DOOR__` still occurs once in the message.

## Whole diff against `.r17` (`r17/msg-r17-to-r17b.diff`, 4 lines)
```
7c7
< The merge. MB-1's landing applies db89321a7 to main as one change, … on each of two stand-ins of this base, eight files conflict, … (banner door 5123's A2; each shape is proven on a stand-in). …
---
> The merge. MB-1's landing applies db89321a7 to main as one change, … on the real base, main fafca3cf0, as the signing banner door's report, carried, measures it, and on the round-13 stand-in of this base, eight files conflict, … (banner door 5123's A2): the conflicting shape on the round-13 stand-in, and the clean shape on the real base, where the signing banner door's report, carried, measures 0 bytes after MB-1's 203 lines. …
```
Line 7 is a single line, so the diff is one `<` line and one `>` line (`grep -c '^[<>]'` = 2). The elided parts of the two lines are identical; the clauses above are the whole change.

**The window's diff against `.r17`:**
```
51c51
< PIN_MSG=8a1cdafc614aa0eccaee5ecd5cc89b3dfad33d42af3bf38d653c15d1dc1c9b7a   # the message with its two placeholders
---
> PIN_MSG=d483177778fa5b402827153f82c4a6e253ca9126ccdaa4c422ddbe0374f09997   # the message with its two placeholders
```

## New pin and digests
- **`PIN_MSG=d483177778fa5b402827153f82c4a6e253ca9126ccdaa4c422ddbe0374f09997`.** `pin_4976.py` printed the other five unchanged.

| file | sha256/16 |
|---|---|
| `land-msg-appeals.txt` (76 lines, 25194 bytes) | `d483177778fa5b40` |
| `free-tree-window-appeals.sh` (full `a06196bf04e6b63ee6e02323c112b2682e3070efb39d3a39bb7072f5a2b076d4`) | `a06196bf04e6b63e` |
| `banner-appeals.txt` (unchanged) | `15cb454f77a15e5b` |
| `log-entry-landing-appeals.txt` (unchanged) | `3371a0e1501595dd` |
| `README-doors-appeals.md` (unchanged) | `d334378a9a4a353e` |
| `README-makers-appeals.md` (unchanged) | `bba34d2207eeb462` |
| `resolve_4976_r15.py` (unchanged) | `d843ed4f1028971e` |
| **`SUMS-appeals.txt`** (regenerated by `sums_4976.py`) | **`1e7044d7225817dd`** |

**Checks on the message:**
- `check_landing.py --message` on the filled SB2 copy: exit 0.
- `interpret-trailers --parse`: `Landing-Basis Claude-Session Co-Authored-By`.
- The guard on the filled message: raw `['email']` (line 76, the trailer only), net `[]`, account name 0.

## The grep across the five texts
Pattern: `round[ -]16|round-16|rounds 14 to 16|stand-in of that merge|M-APPEALS-4976-round16|maker 4976, round 16|round 15|round-15|stand-in`.

**`land-msg-appeals.txt`: 9 hits**
1. `:7` "on the round-13 stand-in of this base, eight files conflict": **evidence**, resting on the round-13 report, carried, and on the signing banner door's report, carried.
2. `:7` "on the stand-in, six files, … (door 5063's round-10 A2)": **evidence**, resting on door 5063's round-10 report, carried (its `:78` and A2 at `:118`).
3. `:7` "the conflicting shape on the round-13 stand-in": **evidence**, resting on the round-13 report, carried.
4. `:49` "maker 4976's round 15 cured both": **history**, attested by the carried signing report. Its "Round 2 … on maker 4976's round-15 cure … Both sentences were cured clause by clause against the doors' headings" is at `:22–:24` of door 5123's round 3. It does not rest on the round-15 report.
5. `:59` "… taken in round 15; its A5 is left by the hand's decision": **history** of which advisories were taken. The cured texts themselves are the evidence, and door 5123's round 3 attests the round-15 cure. It does not rest on the round-15 report.
6. and 7. `:68` "by door 5063, round 10, on copies of the maker's stand-ins … on the stand-in with MB-1 landed, 8 conflicted files …": **evidence**, resting on door 5063's round-10 report, carried.
8. and 9. `:69` "maker 4976's round-16 runs are the same results on a stand-in of this base, and its report is not carried": **disclosure**.

**`banner-appeals.txt`: 1 hit**
- `:1` "six files on a stand-in, the appeals' side lands": **evidence**, resting on door 5063's round-10 A2, carried.

**`log-entry-landing-appeals.txt`: 0 hits.**

**`README-makers-appeals.md`: 1 hit**
- `:38` "Not carried: … rounds 14 to 16 … the texts rest on none of them": **disclosure**.
- With items 4 and 5 above attested by the carried signing report, no text rests on the round-14, 15 or 16 reports.

**`README-doors-appeals.md`: 1 hit, a finding I did not fix**
- `:45`, the run-time banner row: "| `__BANNER_NAME__` | the banner door | after the cure | the landing package, as maker 4976's round 15 left it | …".
- That is a statement of what the carried signing report read, and it is now **stale**. The report that will fill that row, door 5123's round 3, says at `:25` that it "ran … on maker 4976's round 16".
- Leaving it is the same class as #335's B1, a README sentence the commit's bytes contradict.
- **Suggested fix:** "the landing package, as maker 4976's round 16 left it" (a README re-pin). The brief allowed only line 7 to move, so the decision is yours.

## The load, the dry run and the control
- `uptime`, in its own command, at 22:26: **`load averages: 3.25 3.93 4.30`**.
- Capture files written in the last 3 minutes: 0, of which untracked: 0. `run_evals.py` in `ps`: 0. Open PRs: none.

**The dry run** of the re-pinned window on SB2 (`sb2-remote.git`, main `2cf4f9ee7`), `DRY_RUN=1`, at 22:26:59. Exit 0.
```
  merge: git merge-tree --merge-base=db89321a7 HEAD c51a506d1 -> tree 1875fcdcee52, conflicted: ARCHITECTURE_MAP.md tools/stranger_sources.json
  exchange/CHECKER_CHANGES.md: merged clean by git (no hunk); its bytes equal the rule's construction; dropped 0 lines; the result is HEAD's 1349 lines + the tip's 813 ov…
  staged: 72 paths = 27 branch-side + 45 carried records; no sealed path; the working tree equals the index
  test_capability_ledger on the merged tree: Ran 3 tests in 0.607s OK
DRY RUN — nothing written. Would insert 84 banner lines + 1 blank (+85 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RECEIPT'S DOOR OPENS ONE REPORT'S STA…
  first: > **⟢ 2026-10-13 · A PERSON TOLD A DISPOSITION SAYS IT IS WRONG THROUGH THE
  last:  > no ledger row, no activation, no real wire.
  longest line 78 chars; no line opens with a number, a list marker, a heading or a quote; no @; person-data [] for the banner and the entry
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1633: ## 2026-10-13 — product landing: the appeal — a person told a disposition says it is wrong
DRY RUN — every refusal passed and the merge, the carry, the ledger run and their checks held in a temporary clone (deleted); <clone> was not written
```

**The one-word control** on SB2 (the filled message with "a merged state." → "one merged state."): exit 1, "REFUSE: the message differs from the pinned bytes beyond its two fills".

In both runs `BANNER_DOOR` was filled by the SAFE stand-in report `DOOR-RULINGS1-banner-r5-5115.md`, as in round 17.
