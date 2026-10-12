*Saved verbatim by the orchestrating hand from worker 5067's SubagentHandback message (INV-EM1-STATUS, the report-only investigation of EM-1's status before it joins the landing queue; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:10 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# INVESTIGATOR 5067: the status of EM-1 before it joins the landing queue ahead of J6

Worker 5067. Report-only. I edited nothing and committed nothing in H, C or any other checkout. No fetch, no push, no `gh`, no container. I spawned no agents.

## Opening (measured)
- **Clock** (`date`, IST): started Mon Oct 12 00:52:52; finished about 01:08 (last reading 01:07:31).
- **H** = the hand's worktree. `git -C H log --oneline -1` printed `a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)`, and `rev-parse main` printed the same commit.
- **C** = `~/Work/.libration-platform-worktrees/claude-continuation-20260923`, tip `e884b36e9`.
- **Branch tips, read at 01:04:17** (`git rev-parse --short`, one call per branch):
  - EM-1 `claude/em1-texted-end-build-4788`: `df4ffa791`
  - J6 `claude/j6-held-card-4956`: `5bb80cadc`. It moved during this run: it read `d2a2d8a3b` at 00:5x, because maker 4956's round 3 is live.
  - appeals `claude/appeals-4976`: `d099d4a21`
  - wire `claude/wire-twilio-4979`: `c942de956`
  - main: `a2eed0dfb`
- **EM-1 is pushed.** `origin/claude/em1-texted-end-build-4788` reads `df4ffa791`. The local reflog of that ref has one entry: `update by push`, 2026-10-01 12:03:14 +0530. Who pushed is not established. Maker 4788's report says it was not pushed at 03:29.

## 1. EM-1's commits, files, register entry, reports and doors

**The commits.**
- `git -C H log --oneline a2eed0dfb..df4ffa791 | wc -l` gives **23**.
- The merge-base with main is `aec4670ba` ("land: r16 part 8 …", on main).
- `git -C H cherry -v a2eed0dfb df4ffa791` splits the 23 into **16 `-` + 7 `+`**:
  - **The 16 `-` commits** (`c1867c019` … `d3c31be4c`) are the ride-back pair's pre-rebase copies. They are patch-equivalent to main's `86b09e261..5beccf8f6`. Their tip `d3c31be4c` equals `claude/r17-integration`'s tip. On the product paths (`packages web db tools evals verifier design ARCHITECTURE*.md`) it is byte-equal to main's `5beccf8f6`: `git diff --quiet d3c31be4c 5beccf8f6 -- …` exits 0.
  - **The 7 `+` commits are EM-1's own:**
    - `b86fa69cc`: witnesses, maker 4765
    - `d91918ece`: I4b moved last, maker 4765
    - `bb9a99dfe` (B), `cbc4e6f4d` (C, the census), `727674bb8` (E, journey 1), `78bda7d2d` (D, the map) and `df4ffa791` (F, words): maker 4788
- **EM-1's real base is `d3c31be4c`**, not main.

**The files.** `git diff --numstat d3c31be4c df4ffa791` lists 12 files. `--shortstat` gives `12 files changed, 818 insertions(+), 38 deletions(-)`.

| file | + | − |
|---|---|---|
| `ARCHITECTURE_MAP.md` | 6 | 2 |
| `console_api.py` | 92 | 10 |
| `console/holds.py` | 12 | 1 |
| `store/fold.py` | 23 | 0 |
| `test_human_act_actor.py` | 24 | 1 |
| `test_journey_1_member_reports.py` | 21 | 10 |
| `test_overlay_release.py` | 388 | 8 |
| `triage/handoff.py` | 20 | 0 |
| `triage/release.py` | 106 | 4 |
| `verifier/EXPORT_FORMAT.md` | 7 | 0 |
| `Holds.test.tsx` | 54 | 0 |
| `Holds.tsx` | 65 | 2 |

**The register entry: none is EM-1's.**
- `git show df4ffa791:exchange/CHECKER_CHANGES.md | grep -n '^## '` lists entries 1–24, the last at `:413`. Every one is dated on or before 2026-09-30, and none names EM-1.
- `git log --oneline aec4670ba..df4ffa791 -- exchange/CHECKER_CHANGES.md` prints nothing: EM-1 never touches the register.
- Main's register (`a2eed0dfb`) holds entries 1–31 plus a DL1 note at `:705`. `grep -n -E 'EM-1|cutc_store|b86fa69cc|test_overlay_release'` hits only `:457`, the SMS-distress note, which is not EM-1.
- `git log --all -S cutc_store -- exchange/CHECKER_CHANGES.md` prints nothing.
- `git log --all -G 'EM-1' -- exchange/CHECKER_CHANGES.md` finds only J6's `4d211a9fa` and `685fe4f51`. J6's provisional entry 32 (`685fe4f51:exchange/CHECKER_CHANGES.md:460`) treats `df4ffa79` as its base and does not enter EM-1's change.
- C's own `exchange/CHECKER_CHANGES.md` has 0 hits.
- **The drafts that do exist:**
  - Maker 4788 drafted two entries in its report, not in the branch: the census and the re-binding (`C/…/makers/em1-texted-end-BUILDER-4788/REPORT.md:220-234`).
  - Bypass door 4802 lists what those drafts lack: doors by id and path, the basis, old → new values, the second revert direction and the ceilings (`…/doors/em1-texted-end-BYPASS-DOOR-4802/REPORT.md:139-153`).
  - Maker 4765 drafted none: "None moved … so no register entry is drafted" (`…/makers/em1-texted-emergency-end-WITNESS-MAKER-4765/REPORT.md:178`).

**The reports**, all under `C/exchange/session-prepared-2026-09-25/` and all tracked on C's branch. Found with `grep -rl -E 'EM-1\b' …` (walls and `*ANSWERS*` excluded) and a `find` by name.

| who | path | last line |
|---|---|---|
| plan investigator 4728 | `investigations/em1-texted-emergency-end-PLAN-INV-4728/PLAN.md`, `PLAN-V2.md`, `PLAN-V2-ERRATA-1.md` | — |
| plan door 4741 | `doors/em1-texted-emergency-end-PLAN-DOOR-4741/REPORT.md` (B1 at `:143`, the bound journey contradicted) | `:220` **REFUSED** |
| | `…/V2-RECHECK-REPORT.md` (B1 at `:95`, the person-data belt) | `:137` **REFUSED** |
| | `…/ERRATA-1-RECHECK-REPORT.md` (`:21` "(1) B1 — cured."; BLOCKING "None." `:61-62`) | `:89` **SAFE** |
| witness maker 4765 | `makers/em1-texted-emergency-end-WITNESS-MAKER-4765/REPORT.md` and `REPORT-COMMIT-B.md` | (revert line / clock line; makers give no verdict) |
| builder 4788 | `makers/em1-texted-end-BUILDER-4788/REPORT.md` | (revert line) |
| ordinary door 4801, on tip `df4ffa79` over the witness base `d91918ec` (`:8-10`) | `doors/em1-texted-end-ORDINARY-DOOR-4801/REPORT.md`; BLOCKING "**None.**" `:262-263` | `:332` **SAFE** |
| bypass door 4802, on the same tip | `doors/em1-texted-end-BYPASS-DOOR-4802/REPORT.md`: ruling 64's answer for C is NO (`:77-81`); ruling 123's answer for E is NO, "covers those bytes only" (`:137`); BLOCKING "**None.**" `:161-162` | `:198` **SAFE**, `:199` **NO** |

- **Uncured refusals: none found.** The plan's two refusals end in the Errata re-check's SAFE. Door 4695 is the earlier SMS-distress door, not EM-1's. Its A2 is cured by commit F, and its A4 is the source of the leg-12 change (`main:evidence/doors/sms-distress-2026-09-30/DOOR-4695.md:290`).
- **No EM-1 report is on main.** `git ls-tree -r --name-only a2eed0dfb -- evidence/ exchange/` grepped for `em1|4788|4801|4802|4741|4728|4765` gives 4 hits, and all 4 are `item1` paths (the pattern `em1` matches inside "item1"). So 0 EM-1 reports.

## 2. The basis: ruling 126
- `grep -n "^## 126"` finds `H/exchange/RULINGS_2026-09-30.md:37`. C carries the same file at the same line; `cmp` shows the first difference at line 297, past this section.
- The file was added by `6192c2f38`, which every EM-1 trailer cites as "on main since 6192c2f3".
- **Where each part is:**
  - his selection: `:39`, not quoted here;
  - the operative clause, the hand's reading: `:41` (FF-8 answered; a human-act route and its store admission; no deflection seal; no widened eligibility; the operator's word drafted under SR-5).
- Every EM-1 commit's `Landing-Basis` trailer parses (`git interpret-trailers --parse`) as `founder 2026-09-30 · ruling 126 (…), rulings 144 147 · the hand's plan EM-1 and its door`. The two witness commits omit "rulings 144 147".
- **Rulings that bear on the landing:**
  - Ruling 235: maker-written register entries and re-bindings, in the landing branch. `H/exchange/RULINGS_2026-10-11.md:5`, reading at `:7`.
  - Ruling 220: C's `RULINGS_2026-09-30.md:522`, reading at `:532`. Whether it still governs work order is not established by me.

## 3. The replaced assertion
- **Before:** `git show a2eed0dfb:packages/spine/tests/test_overlay_release.py | grep -n cutc_store` gives one hit, `:459`: `self.assertEqual(gh.cutc_store(path, other), ([], {}))`. It sits in `SmsDistressCardIsSeenByTheHumanOnCall.test_A_PERSON_WHO_TEXTS_A_DANGER_WORD_is_PAGED_and_OWNED_and_the_RECORD_says_she_CANNOT_yet_be_CLOSED` (class `:261`, def `:319`), as leg 12.
- **After, at `b86fa69cc`** (unchanged at `df4ffa791`):
  - `:476` keeps the original struck in place: `# ~~self.assertEqual(gh.cutc_store(path, other), ([], {}))~~ (A4)`.
  - A new fixture card, `_, web_there = gh.cutc_card(self)`, plus three assertions:
    1. `self.assertEqual([(a["status"], a["outcome"]) for a in control], [("observed", "accepted")], "the positive control did not send")`
    2. `self.assertEqual([r["request"]["attempt_id"] for r in receipts], [a["attempt_id"] for a in control])`
    3. `self.assertEqual(calls, {"accepted": 1})`
  - `self.assertEqual(gh.cutc_attempts(self, other_sms), [])` is kept.
  - No commit on main has touched the file since `aec4670ba`: `git diff --stat aec4670ba a2eed0dfb -- …` is empty.
- **Where the change is recorded:**
  - b86fa69cc's own message, lines 38–43, abbreviated as `cutc_store(...) == ([], {})`;
  - plan v1 `PLAN.md:579` and plan v2 `PLAN-V2.md:355`, which proposed it;
  - maker 4765, `REPORT.md:62-64` and departure 1 at `:189`;
  - door 4802's A4 (`:176`): "not a weakening … The ordinary door owns it." It was read in passing, outside 4802's charge;
  - door 5041 (`H/…/journeys/DOOR-J6-b-r2-5041.md:40-49`, A2 at `:156-160`): "not loosened".
- **Ordinary door 4801 never addresses it.** `grep -n -i -E 'leg 12|positive control|cutc'` over its report hits only `:276`, its own probe, and `:289`, an unrelated W1–W6.
- **No register entry on any branch, in main, in C or in H quotes it.** I found no written rule text requiring "a changed assertion is quoted before and after":
  - the register preamble (`main:exchange/CHECKER_CHANGES.md:3`) names what changed, why, doors, revert and digest;
  - TESTING_DOCTRINE §6 (`:55-60`) concerns deletions.
- The practice exists by precedent:
  - entry 24 (`main:…:413`);
  - entry 29 (`main:…:626`), a replaced witness with its assertions listed verbatim;
  - J6's entry 32, "Every assertion this unit changed or added, verbatim".

## 4. What EM-1 needs before it can land
- **A window or cut: none exists.** No landing brief, cut or window names EM-1 in C (`find … -iname '*land*' | xargs grep -l 'EM-1|em1-texted|df4ffa79'` printed nothing) or in H's 10-11 records. The Codex closeout at `820f50b88` (`CODEX-CLAUDE-CLOSEOUT-2026-10-11.md` and the cleanup review) does not mention EM-1: `git grep -i 'em1|em-1'` exits 1.
- **Doors by commit:**
  - 4741 read the plan (the Errata at r17 `d3c31be4`);
  - 4801 and 4802 read `df4ffa79` over `d91918ec`, on r17, without PII-1;
  - no door has read EM-1 on any base that carries PII-1 or main;
  - J6's doors 4992 and 4993 (on `4d211a9fa`), 5040 and 5041 (on `685fe4f51`) and design door 5042 (on `df4ffa791..685fe4f51`) judge J6's delta over `df4ffa791`, not EM-1.
  - **No ruling-147 design door over EM-1's texted Holds branch (W-1 to W-8) is on record.** Door 4801 says it is owed (A1 `:266-270`, `:138`), and no EM-1 design-door report exists under C's `doors/`.
- **PII-1:**
  - `git merge-base --is-ancestor f05c1bc6b df4ffa791` exits **1** (PII-1 is not in EM-1). `… f05c1bc6b a2eed0dfb` exits **0** (it is on main).
  - Main's `pii.py` equals PII-1's build `954e5804` (`diff --quiet` exit 0). That is the overlay door 4801 measured: W-I1 `OK`, 121/121 legs (`:50-53`).
  - The branch's own rule is at `df4ffa791:packages/spine/api/console_api.py:1166-1175`, with "EM-1 lands only after PII-1" at `:1171`.
  - I4b must be re-measured green on the re-cut base.
- **J1:** not established; I found no record tying EM-1 to J1.
- **EM-2 and MB-1, as the records state them:**
  - Door 4801 A1: "EM-1 lands only on a `main` that carries PII-1 and EM-2".
  - C's `HANDOFF-2026-10-01-usage-limit-stop.md:175` and `SETTLEMENT-2026-10-01.md:167` both put EM-1 after EM-2 and MB-1. The reason is journey 1's abutting docstring hunks and the re-binding order.
  - `merge-base --is-ancestor` exits 1 for both `claude/em2-reserved-word-build-4759` (`3d383b9d4`) and `claude/mb1-receipt-door-build-4795` (`ed1a78abb`): neither is on main.
- **Conflicts with main.** I computed the merge two ways:
  - **A direct merge of `df4ffa791`:**
    - Command: `git merge-tree aec4670ba a2eed0dfb df4ffa791`, the three-argument form, which writes nothing. It reports 8 "changed in both" files.
    - `git merge-file -p` on scratch copies (conflicts = exit status) gives **10 blocks in 5 files**: `ARCHITECTURE_MAP.md` 2, `console_api.py` 3, `console/holds.py` 3, `Holds.test.tsx` 1, `Holds.tsx` 1. `fold.py`, `test_human_act_actor.py` and journey 1 have 0.
    - These conflicts come from the ride-back pair existing on both sides under different commit ids.
  - **Rebase-style** (EM-1's own diff, base `d3c31be4c`, onto main): **0 conflicts in all 12 files**. Main equals `d3c31be4c` in 11 of the 12 (`cmp`); only the map differs. Main's product moves beyond EM-1's base are PII-1 and DL1 (`pii.py`, `test_pii.py`, `test_your_number_never_reaches_the_mind.py`, the delivery-receipt modules, `test_fictional_register.py`, `test_lifecycle.py`, `test_send_worker.py`) and the map.
  - So the partition must be re-derived (door 4801 §1 `:60-64`).
- **Units in flight that touch the same files** (merge-base with main is `a2eed0dfb` for each; overlap by file, then merge-file against EM-1 rebased onto main):
  - **J6:**
    - `merge-base --is-ancestor df4ffa791 J6` exits 0. J6 carries 19 commits above `df4ffa791`, 4 of them since door 5041's `685fe4f51`.
    - It overlaps EM-1 in 8 files: the map, `console_api.py`, `holds.py`, `test_overlay_release.py`, `handoff.py`, `release.py`, `Holds.test.tsx`, `Holds.tsx`.
    - J6 also carries the 16 stale r17 commits, so it must be re-cut onto the re-cut EM-1. Its doors' delta verdicts were measured over `df4ffa791`.
  - **Appeals** (`d099d4a21`, 22 commits):
    - overlaps 6 files: the map (+23 −4, 2 conflicts), `console_api.py` (+80 −5, **3 conflicts**), journey 1 (+139 −15, **1 conflict**), and `fold.py`, `test_human_act_actor.py` and `handoff.py` with 0 conflicts each.
    - **Real collisions:**
      - Both re-measure the router docstring's POST count as "THIRTY", for `appeal-answer` and for `contact-attempted`. Whichever lands second owes 31.
      - The two units edit adjacent bullets in journey 1, the bound file.
      - Both re-bind its digest (appeals changes `tools/stranger_sources.json` +2 −2).
  - **The wire** (`c942de956`, 23 commits):
    - overlaps 2 files: the map (1 conflict) and `console_api.py` (0 conflicts).
    - The wire's `app.py` (+99 −15) is **not** among EM-1's files, so there is no overlap by file. The appeals' `app.py` (+142 −8) is not either.
- **Owed, from the doors' advisories:**
  - the journey-1 re-cut, with an ordinary door signing the re-cut file's sha256, the re-binding under ruling 123's five conditions, and a ruling-123 door re-answering (4802 A2 `:169-171`, A3 `:172-175`; 4801 A1 and A5);
  - register entries for C and for the re-binding (4802 Charge 4);
  - the map regenerated;
  - rule 38: the plan, the Errata, 4741's reports and both makers' and doors' reports carried into `evidence/` (4801 A8 `:290-292`);
  - open advisories: 4801 A2 (the `FOR UPDATE` lock witnessed by nothing, `:271-274`), A3, A4, A6, A7; 4802 A1 (the census ceilings).

## 5. Its place in the landing queue, per the records
- **C's records:**
  - `fix_plan.md` has 0 EM-1 mentions (`grep -c 'EM-1'`, exit 1). Its tail is the 2026-09-23 park banner.
  - `session/HANDOFF_LOG.md` has 0. Its newest entry is the 2026-10-10 cleanup.
  - `HANDOFF-2026-10-01-usage-limit-stop.md:175` (item 16: "waits"; after EM-2 and MB-1, ruling 194's rule, a design door, 4802's A2/A3 and A8) and `:181` (roadmap: … EM-2's re-cut → MB-1 → "EM-1 (design door first)" → …).
  - `SETTLEMENT-2026-10-01.md:167` (§V.2 lane M: QG-1 → held verifier fix → EM-2 → GS-1 → FD-1 → MB-1's cure → **EM-1** → SMS-1 → …). This is the hand's document, and its line 3 says it supersedes the handoff's §D.
- **H's records:**
  - `STATE-2026-10-11.md:37`, the adopted order QG-1 → EM-2 → FD-1 web → STORE → FD1c, does not name EM-1. `grep -c 'MB-1'` over the state note gives 0.
  - `:429` reports that ruling 194's road is not needed under ruling 235.
  - `:640` puts EM-1 ahead of J6.
  - `:662` records this dispatch.

## NOT ESTABLISHED
- Who pushed EM-1's branch on 2026-10-01 at 12:03.
- Whether EM-2 and MB-1 must still precede EM-1 under the 10-11 queue. This is the hand's sequencing call; the records above state the order of 2026-10-01.
- Whether the leg-12 replacement is a checker change owing an entry. I found the precedent, not a rule.
- Any run. I ran no test. Every green or red above is a door's or maker's measurement.
- Whether the rebase-style clean merge holds semantically: route counts, census counts and the journey-1 digest each need re-measuring.
- Any dependency on J1.
- Whether ruling 220 still governs.

## Disclosures
- **The two-argument `git merge-tree` from the brief:** git 2.50 runs that form in `--write-tree` mode, which writes objects into the shared store. I used the three-argument trivial form plus `git merge-file` on scratch copies instead.
- **One `echo exit=$?` followed a pipe** and reported `cut`'s status (§3.19). I re-ran it unpiped (`grep exit=1`), and the figure above is the unpiped one.
- **I read** `C/exchange/RULINGS_2026-09-30.md:524-534`, which contains a selection's text. It is not reproduced here.
- **Scratch only** under my scratchpad: `mf/`, `mf2/`, `mf3/` and lists.

## Answer
**EM-1 cannot land as it stands.**
- **Why:** `df4ffa791` sits on `d3c31be4c` (r17), not on main. Merging it directly hits 10 conflict blocks in 5 files.
- **The re-cut:** a new landing branch carrying only EM-1's 7 own commits on main. It applies textually clean, needs the map regenerated and the partition re-derived, and needs W-I1's I4b measured green on main's PII-1 `pii.py`.
- **Owed first, inside that branch** (ruling 235):
  1. the journey-1 correction re-cut on the landing base's bytes, with its `tools/stranger_sources.json` re-binding under ruling 123's five conditions;
  2. register entries for the census (C), for the re-binding, and — on the precedent of entries 24, 29 and 32 — for `b86fa69cc`'s leg-12 replacement, quoting `self.assertEqual(gh.cutc_store(path, other), ([], {}))` before and the three assertions after. No door on EM-1's own ordinary/64(b) pair was charged with it: 4801 is silent, 4802 read it in passing, and 5041 judged it from J6;
  3. doors over the re-cut head: an ordinary door, a 64(b)/123 door, and the ruling-147 design door owed over `Holds.tsx`'s texted branch, which none has read;
  4. the rule-38 evidence carry: EM-1's plan, Errata, door and maker reports into `evidence/`.
- **Ordering to settle before it opens:** the 2026-10-01 records put EM-2 (and MB-1) ahead of it for journey 1, and neither is on main. The appeals unit collides with it on `console_api.py`'s POST count (the second to land owes "31") and on journey 1's adjacent bullets and digest. J6, which carries EM-1 and the 16 stale r17 commits, must be re-cut onto whatever EM-1 lands as.
- **Doors:** no refusal stands uncured on EM-1. Its two doors' SAFEs (4801; 4802 SAFE/NO) cover the `df4ffa79` bytes on r17 only.

