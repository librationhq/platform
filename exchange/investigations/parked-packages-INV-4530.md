*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

*Restored on 2026-09-25 from the investigator's transcript after the session scratchpad was lost in a reboot: a replay of its Write and Edit calls, 0 misses; nothing was re-emitted.*

# The parked packages, read against the current tree — investigator 4530 (report-only)

Written 2026-09-25 02:1x IST (clock: `date` read at 02:09:33 IST / 20:39:33 UTC). For the founder's 09:00 IST digest under ruling 104.

**Pins.**
- `origin/main` = `2a52b6a9ca79782c3c930cbc2278f7b4e81d6197` ("L6: R-1 — the engine unit", #223). Fetched with `git -C …/claude-continuation-20260923 fetch -q origin` (exit 0). The brief expected `2a52b6a9`, and that is what I found. It was unmoved at 02:09 IST.
- Ruling 104 is not on `main`. It is at `origin/claude/checkpoint-continuation-20260923:exchange/RULINGS_2026-09-25.md:17-18`. I first read it at `40ab54c6`. The branch then moved to `0af3d258` during the investigation, and lines 17-18 are unchanged there.
- The package bytes are outside the repository, in the campaign workspace `~/Work/libration-campaign/build/`. The rulings point there. Nothing was checked out, switched, removed or written anywhere except this file. No walled path was opened. Every `git grep` carried the exclusions.

**One correction to the brief.** The park sentence it quotes is not in "## WHAT BATCH 1 DOES NOT CHANGE" (`RULINGS_2026-09-24.md:170-181`). It is in "## HIS RULINGS OF 2026-09-24 GIVEN IN THE CAMPAIGN SESSION — RELAYED AND VERIFIED" at `exchange/RULINGS_2026-09-24.md:1235-1241` on `main`. That section was landed by #182 (`c96283f3`).

---

## Summary table

"The parked packages" are the five named by his own enacting commit. The READ-WITH notes of #205 (`bd1f50a9`) say: "The ceremony amendment (his 04:09 selection) and the stamp, the evidence landing, the thirteen-file cure and the handoff note (his 03:40 selection) are parked; their status is his." The same sentence is at `CAMPAIGN_CONTRACT.md:221-225` and `exchange/STANDING_AUTHORITY.md:248-252`, both on `main`.

| # | Package | Promised by | Where its bytes are | Verdict (ruling 104's words) | One line why |
|---|---|---|---|---|---|
| 1 | The ceremony amendment | Rulings 50, 51 and 52 of 2026-09-15. Its merge was delegated by 54, and it carries 57's `--rebase`. | `~/Work/libration-campaign/build/amendment/pkg/`, 7 files, R17f signed. Manifest `package-manifest.txt` sha256 `40c87abcfc044a3b…`; `shasum -a 256 -c` gives 7/7 OK. | **KEEP PARKED as a package. Its R17e hunk: LAND UNDER 89** as a new instrument landing. | Ruling 89 put 50/51/52 to sleep for the build phase: no banner door, short texts, CI door advisory. They are not repealed, so SUPERSEDED would overclaim. The one live defect it cures, main's checker going blind after a lone CR, is still on `main` (`evals/check_landing.py:346`, `text=True`). The record already routes that fix to a 64/89 instrument landing (`DOCKET-2026-09-24.md:3`). |
| 2 | The stamp (the stamp *landing*: ruling 45's two edits) | Ruling 45 of 2026-09-15. Its merge was delegated by 54, and 54's own note says "the stamp" means this landing. | `build/stamp/pkg/`, 4 files, R13. Manifest sha256 `3fd16759cfec34a9…`; 4/4 OK. The R14 stage is gone (`ls build/stamp/stage-r14` returns "No such file"). | **KEEP PARKED** | His by his own words. Ruling 104 says "The stamp and the freeze stay yours regardless", and ruling 99's laws say "the freeze and the stamp wait for me". The landing also does nothing useful without his re-freeze: 303 bound paths have moved since the crucible tip. |
| 3 | The evidence landing ("evidence archive") | Ruling 56 of 2026-09-23 ("All 117, abbreviated"), on PR-6 and ruling 18. Made standing by SR-6 of ruling 88 (2026-09-24). | Never built as a package. Its inputs survive in the workspace: restraint's and doctrine-min's door reports under `build/restraint/`, `build/doctrine-min/`, and the two captures `captures/protection-{before,after}-2026-09-12.json`. None of this is on `main`. | **First reading: LAND UNDER 89** as a new records landing, cut to SR-6's shape. **Second reading: KEEP PARKED.** | Nothing sealed, and no stamp or freeze, is involved. SR-6 (ruled after the 03:40 park) says "No per-landing ask". But his own enacting commit (#205, later still) calls it parked and "their status is his". Only his word settles which of those two governs. |
| 4 | The thirteen-file cure | Ruling 60 of 2026-09-23 ("Cure all 13"), ending ruling 43's "for now". | Never built. The only bytes are the retired doctrine package's off-tree generator, `build/doctrine/make-doctrine-pkg-as-doored.py` (its `SITES` list). | **First reading: LAND UNDER 89** as new records work, doored afresh. **Second reading: KEEP PARKED** until the evidence landing moves. | 12 live instruction files on `main` still teach the retired door-approval rule, including `exchange/THE_HANDOFF.md:55,79`, the file hands boot from. None is sealed. One site, a comment at `tools/session.py:1740`, sits under `tools/`, which takes 89's instrument path. Ruling 60's own words put it "after the evidence landing". |
| 5 | The handoff note ("the final handoff note") | His 03:40 selection. It is the campaign's own done-list item 11 ("final artifact"). No numbered ruling promised it. | Never built. No bytes found in the workspace or on any branch. | **SUPERSEDED** by #182 (`c96283f3`) and #205 (`bd1f50a9`), then retired in form by ruling 106. | #182 landed the 05:50 relay entry, recording the campaign session's hand-over and what it parks, plus `exchange/DOCKET-2026-09-24.md` with the items it relayed. #205's READ-WITH notes state each package's status. Ruling 106 makes `session/HANDOFF_LOG.md` the one live tail and retires the resume notes. |

Adjacent parks, **not** among the five but named by the brief's pointers:
- **"The four parked packages"** of the 2026-09-14 addenda (P0, item 1, restraint, doctrine). All four are **SUPERSEDED**, by #177 `555d21e4`, #183 `d6693095`, #174 `187deac9` and #176 `50e5fd61` respectively. The record says so itself at `CAMPAIGN_CONTRACT.md:221-223`.
- **The Codex lineage's own checkpoint**, `origin/codex/checkpoint-platform-20260923` `c484288d`. It holds `exchange/checkpoint-2026-09-23/`, `exchange/founder-rulings-followthrough-2026-09-15/` and a longer copy of `exchange/buildout-sequence-preparation-2026-09-14/`. **KEEP PARKED if ruling 104 reaches it.** It was parked at his request of 2026-09-23 and its own `HANDOFF.md:3,5` says "Resume only on the founder's continuation instruction". Its 2026-09-14 records reached `main` (#179, #182) and were enacted by #205.

---

## 1 · The list, enumerated from the record

### The record that parks them
- **03:40 IST selection.** "Land #175, doctrine-min and the amendment, then P0 and item 1. Park the stamp, evidence archive, 13-file cleanup and handoff note. …"
  - On `main` at `exchange/RULINGS_2026-09-24.md:1213-1217`.
  - Verbatim in the campaign record `~/Work/libration-campaign/RESUME-2026-09-23.md:255`, outside the repo. That line also adds "and the docket" to the hand's own PARKED list; that addition is not in his option text.
- **04:09 IST selection.** Q1 "Park it (Recommended)", meaning the ceremony amendment. At `RULINGS_2026-09-24.md:1222-1224` and `RESUME-2026-09-23.md:261`.
- **What these park.** "Rulings 50–52 of 2026-09-15 and 56 and 60 of 2026-09-23 promised landings — the ceremony amendment carrying 51/52's enforcement, the evidence landing, and the thirteen-file cure — that his selections of 03:40 and 04:09 today PARK … the amendment's R17e and R17f hunks may be cut into an instrument landing under 64/89 only as new work, doored afresh." At `RULINGS_2026-09-24.md:1235-1241`, landed by #182 `c96283f3`.
- **His own enacting commit** (#205 `bd1f50a9`) names five: `CAMPAIGN_CONTRACT.md:221-225` and `exchange/STANDING_AUTHORITY.md:248-252`.
- **FOUNDER-LIST §4** puts "un-parking or retiring the parked landings (03:40/04:09)" on his list: `exchange/FOUNDER-LIST-2026-09-24.md:57`.

### The five, with bytes and scope

**P1 · The ceremony amendment.**
- Promised by 50, 51 and 52 (`RULINGS_2026-09-15.md:212` "the amendment landing carries the text"; `:233` "lands in the amendment landing"; `:248-257`). 54 delegated its merge (`RULINGS_2026-09-23.md:43-71`).
- Bytes: `build/amendment/pkg/`. Manifest sha256 `40c87abcfc044a3b207d50a8a9164f0f274f74b23f495af107fbac765e7beca1`, found with `shasum -a 256 build/amendment/package-manifest.txt`. `cd pkg && shasum -a 256 -c ../package-manifest.txt` gives 7 OK, rc 0.
- It promised to change these 7 files:

  | File | sha256 prefix |
  |---|---|
  | `.github/workflows/door.yml` | `d7b7b70c` |
  | `evals/check_landing.py` | `3d3f0028` |
  | `exchange/THE_HANDOFF.md` | `9519600f` |
  | `tools/landing_texts.py` (new) | `783111af` |
  | `packages/spine/tests/test_check_landing.py` | `11e4a371` |
  | `packages/spine/tests/test_landing_texts.py` (new) | `70628eb2` |
  | `packages/spine/tests/test_amendment_scope.py` (new) | `3230290d` |

- What those changes do, per its banner `build/amendment/banner-amendment.md`:
  - §4.8b carries ruling 50.
  - §4.7 carries 51 (canon clause) and 52 (fact 3).
  - §4.6 uses `--rebase`.
  - Checker check 6 CANON SHAPE and check 7 BANNER NUMERALS are added, and check 4 becomes two rules.
  - `git()` decodes without newline translation. This is the R17e hunk.
  - The generator `tools/landing_texts.py` is added.
  - `door.yml` gets `persist-credentials: false`, plus a comment that the checker runs `boot.sh --verify` for a canon-shaped stamp commit.
- The rounds: R17e is "every added character read" (`MAKER-REPORT.md:7281`, §25; §25.1 "F1 — the decoding, cured at its root"). R17f is "words only, no behaviour change" (`MAKER-REPORT.md:7547`, §26).

**P2 · The stamp landing.**
- Promised by ruling 45 (`RULINGS_2026-09-15.md:121-135`, "Both edits"). 54 delegated its merge, and 54's own note says "The stamp here is the stamp landing, the one that makes ruling 45 of 2026-09-15's two edits — not the freeze" (`RULINGS_2026-09-23.md:64-67`).
- Bytes: `build/stamp/pkg/`. Manifest sha256 `3fd16759cfec34a9a0925491c133f1cac45905f78bda097d41262b806e15d125`; `shasum -c` gives 4/4 OK. R14's stage is absent, deleted in the 05:17 clean-up per `RESUME-2026-09-23.md:269`.
- It promised to change these 4 files:

  | File | sha256 prefix | Change |
  |---|---|---|
  | `crucible/boot.sh` | `02fb989a` | adds `CAMPAIGN_RECORD`, which excludes `fix_plan.md`, `session/HANDOFF_LOG.md` and `session/STATE.toml` from act 1(b) and 1(f) |
  | `crucible/BOOK_0_MANIFEST.md` | `31cf68dd` | §2.7 retitled; §3 gains the class |
  | `exchange/THE_HANDOFF.md` | `489d0464` | the §4.2 stamp clause, built on the amendment's `THE_HANDOFF.md` (R13 = "THE REBASE, ONCE, ONTO THE AMENDMENT'S BYTES", `build/stamp/MAKER-REPORT.md:2259`) |
  | `packages/spine/tests/test_crucible_boot.py` | `a9d25729` | |

**P3 · The evidence landing.**
- Promised by ruling 56: "Carry every report. In the 51, each refused digest is cut to its first 16 hex characters, under a header stating the change" (`RULINGS_2026-09-23.md:105-127`). Its premise is PR-6 (`PRESUMED_RULINGS.md:194-222`). SR-6 of ruling 88 made it standing (`RULINGS_2026-09-24.md:975-976`; full text in `DECISION-BRIEF-2026-09-24.md:441`).
- Bytes: no package was ever built. The campaign's board says "two protection captures found off-tree … after item 1" (`RESUME-2026-09-23.md:38`). The 117 = restraint's 81 + doctrine-min's 36, per the measurement at `RESUME-2026-09-23.md:138`.
- The inputs survive:
  - `build/restraint/`: 99 `.md` files, 3,170,835 bytes (`find build/restraint -type f -name '*.md' | wc -l`, and `-exec cat {} + | wc -c`).
  - `build/doctrine-min/`: 41 `.md` files, 878,595 bytes. These counts include maker reports; I did not re-derive the 81/36 split.
  - `captures/protection-before-2026-09-12.json` and `captures/protection-after-2026-09-12.json` (`ls captures`).
- It promised to add, under `evidence/`, those reports (51 of them abbreviated) and the two captures.

**P4 · The thirteen-file cure.**
- Promised by ruling 60: "One small landing after the evidence landing, the same size as doctrine-min. No checker change" (`RULINGS_2026-09-23.md:183-197`).
- Bytes: never built. The only instrument is the retired doctrine generator, whose `SITES` list names 14 files including the pair (`grep -n 'SITES.append' build/doctrine/make-doctrine-pkg-as-doored.py`):
  - `session/harness/{aider,claude-code,codex,cursor,generic,windsurf}.md`
  - `session/harness/bare-terminal.md`
  - `session/harness/copilot.md`
  - `.cursor/rules/libration-campaign.mdc`
  - `exchange/THE_HANDOFF.md`
  - `session/STATE.toml`
  - `tools/session.py`
  - `CLAUDE.md` and `AGENTS.md` (cured by #176)
- It promised to replace the retired "approving review of the door identity" rule in those files.

**P5 · The handoff note.**
- Promised by his 03:40 option text only. It is the campaign's done-list line 11: "final artifact: what the next hand does first; accounting of asked / done / deviated" (`RESUME-2026-09-23.md:51`).
- Bytes: none found (`find ~/Work/libration-campaign -iname '*NOTE*' -o -iname '*FINAL*' -o -iname '*ARTIFACT*'` shows no such artifact).

---

## 2 · Each package read against `origin/main` `2a52b6a9`

Merged PRs came from `gh pr list --repo librationhq/platform --state merged --limit 80 --json number,mergedAt,title,mergeCommit`: 80 rows, from #89 to #223. File histories came from `git log origin/main -- <path>`.

### P1 · The ceremony amendment

**Nothing of it is on `main`.**
- For every package path I compared the sha256 of `git show origin/main:<path>` with the package file. All 7 differ, and 3 are absent from `main` (`tools/landing_texts.py`, `test_landing_texts.py`, `test_amendment_scope.py`).
- `git log origin/main -- evals/check_landing.py .github/workflows/door.yml packages/spine/tests/test_check_landing.py`: the last change to all three is `187deac9` (#174, restraint). No later landing touched them.

| Part of the amendment | State on `main` |
|---|---|
| R17e (git() decoding) | **Absent.** `evals/check_landing.py:320` `def git`; `:346` `subprocess.run([...], capture_output=True, text=True)`. The package's version is at `pkg/evals/check_landing.py:652-694` (bytes decoded without newline translation). |
| R17e-N2 (check 3 splits a trailer line on U+2028/CR) | Docketed (`DOCKET-2026-09-24.md` item ii), not cured on `main`. Per `exchange/CHECKER_CHANGES.md`'s 2 entries, no instrument landing has touched `check_landing.py`. |
| §4.8b (ruling 50) | Absent. `exchange/THE_HANDOFF.md:1220` still reads "Two refusals of the same banner is a HOLD. Stop, and page the founder". The founder's READ-WITH (#205) says "ruling 89's process has no banner door, so no HOLD can arise" (`CAMPAIGN_CONTRACT.md:216-220`). |
| §4.6 `--rebase` (ruling 57) | Absent. `exchange/THE_HANDOFF.md:1129` and `scripts/land.sh:612` still say `--squash`. Docketed "fix when next touched" (`DOCKET-2026-09-24.md`). |
| Check 6 / canon clause (51) | Absent. In practice ruling 66 (his selection plus the hand's commit enacts) and ruling 89 (CI door advisory) cover what 51 was for. His canon commit #205 merged without it. |
| Check 7 / generator (52) | Absent. `git grep landing_texts origin/main` finds only the two maps under `evidence/maps/`. Ruling 89's "short commit body and a one-line log entry" removed the three long texts 52 was built to keep in agreement. |

**Would the remainder touch the sealed set?**
- No. None of the 7 paths is in `tools/session.py:108-121` `SEALED` or in the brief's list.
- It is an instrument change: a checker, a workflow and `tools/`. So it takes 89's instrument path: one review, one more door charged only with the bypass question, a register entry in `exchange/CHECKER_CHANGES.md`, a revert path, and his digest.
- The `door.yml` hunk exists to let the checker run `crucible/boot.sh --verify` on a canon stamp commit. That ties it to the stamp (P2) and is a reason to leave it parked with P2.

**Verdict.**
- **First reading: KEEP PARKED** (the package), with **R17e LAND UNDER 89**.
  - Re-cut as new work on `main`'s restraint checker: the `git()` byte decode (R17e's F1). Optionally include R17e-N2's check 3 fix and `scripts/land.sh:612`'s `--rebase`, as the docket already groups them.
  - It touches `evals/check_landing.py` and `packages/spine/tests/test_check_landing.py` (the witness, red first), and optionally `scripts/land.sh`.
  - R17f is "words only". Its words describe the amendment's own check 4, so nothing of it carries over unless check 4 is carried.
  - Keep the rest parked: 50/51/52 are asleep under 89 "for the build phase" (`RULINGS_2026-09-24.md:1011`), not repealed.
- **Second reading: SUPERSEDED** (all but R17e) by 89 (#179 `b3c9bc5a`, where d4a9d8da carried the ruling) and 66. That holds if he means 89's lighter process to outlive the build phase.
- **The fact that settles it:** whether 89's "for the build phase" is a sunset he intends to use. Only he can say.
- **Risk to name for the re-cut:** `main`'s check 4 and check 5 were never driven with a lone CR left inside a line. The amendment changed check 4 at the same time as `git()` ("rule 1 also reads the pieces it separates", `MAKER-REPORT.md:7310ff`). Whether R17e alone gives a false refusal or a false pass on `main`'s check 4 is not established. The re-cut's maker must write down how it can fail first.

### P2 · The stamp landing

**Nothing of it is on `main`.**
- `crucible/boot.sh` last changed at `5cfa88f8` (#163), and `grep CAMPAIGN_RECORD` finds nothing in `main`'s `boot.sh`.
- `BOOK_0_MANIFEST.md` and `test_crucible_boot.py` last changed at `5cfa88f8` and `19903652` (#163 and #159).
- The package's `THE_HANDOFF.md` sits on the amendment's `THE_HANDOFF.md`, which is not on `main` either.

**What the tree now says about the need.**
- `CRUCIBLE_TIP="08dd6252…"` (`crucible/boot.sh:61`).
- Act 1(b) refuses if any path other than the two stamp files moved since the tip (`crucible/boot.sh:216-226`).
- `git diff --name-only 08dd6252 origin/main -- .` with the two stamp files, the three campaign-record files and every walled path excluded gives **303** paths.
- So even with the stamp landing, `--verify` would still refuse on `main` until he re-freezes. I read this from the code; I did not run it (the never-line forbids running `crucible/boot.sh`).
- The cure's premise has partly changed: since #177, `fix_plan.md` has not moved (`git log -1 origin/main -- fix_plan.md` gives `555d21e4`), while `session/HANDOFF_LOG.md` moved in 15 commits after `5cfa88f8` (`git rev-list --count 5cfa88f8..origin/main -- session/HANDOFF_LOG.md`).

**Sealed?**
- Not in `SEALED`.
- But the stamp is his: ruling 20's clause (`RULINGS_2026-09-24.md:175`), ruling 62, ruling 99's laws ("the freeze and the stamp wait for me", `RULINGS_2026-09-24.md:1475`), and ruling 104's own text.
- `BOOK_0_MANIFEST.md`'s §4 is the block the freeze rewrites (`RULINGS_2026-09-15.md:130-133`).

**Verdict.**
- **First reading: KEEP PARKED.** It is his by his own word. Per ruling 54's own note, "the stamp" in 104 is the stamp landing.
- **Second reading: LAND UNDER 89** as an instrument change: `boot.sh` plus its witness, re-cut on `main`'s `THE_HANDOFF.md` without the amendment's hunks. Only the act of `--freeze` would then stay his.
- **The fact that settles it:** whether his "the stamp … stay[s] yours" means the landing (54's definition) or only the act. His word decides.

### P3 · The evidence landing

**Not on `main`.**
- `git ls-tree -r --name-only origin/main evidence/ | grep -i -e restraint -e doctrine` gives none. The only P0 reports are `evidence/doors/{banner,code,records}-door-p0-0124.md`.
- The 2026-09-12 protection captures are not on `main`. `evidence/identity/` holds only the `20260910T…` captures.
- No remote branch or tag holds them. The branch list from `git branch -r` has no evidence branch, and `git ls-remote --tags origin | grep -i evid` finds none.
- The two P0 prose-round reports carried only by closed #169/#170 (`evidence/doors/banner-door-p0-prose.md`, `code-door-p0-prose.md`) are also absent from `main` (`git cat-file -e`).

**What later work did instead.** Today's landings carry their own door reports: 41 directories `evidence/doors/<unit>-2026-09-24/`, from `git ls-tree -d origin/main evidence/doors/`. That is the SR-6/PR-6 practice going forward. It does not carry the historical 117.

**Sealed?**
- No. It adds files under `evidence/`, and no test pins `evidence/doors/README.md` (`git grep 'doors/README' origin/main -- packages/spine/tests tools evals scripts` finds nothing).
- No stamp or freeze.
- The rewrite of evidence (cutting digests to 16 hex) is already authorised by 56 and made standing by SR-6. No new ask is needed.

**Verdict.**
- **First reading: LAND UNDER 89** as a new records landing re-cut to SR-6's shape.
  - Carry the reports that refuse, disclose a defect, or settle a question.
  - Cut refused digests to 16 hex under a header saying so.
  - Pin everything else on an evidence branch by digest (SR-2(iii)).
  - Include the two 2026-09-12 captures.
- **Second reading: KEEP PARKED.** His own #205 READ-WITH note, written after SR-6, still calls it parked and says "their status is his".
- **The fact that settles it:** whether his later word in #205 was meant to hold these 117 back despite SR-6's "No per-landing ask". His word decides.

### P4 · The thirteen-file cure

**Not done on `main`.** I searched with `git grep -n -e 'accountable hand only when its landing carries' -e 'only when its landing carries' -e 'approving review of the door' origin/main -- . <walls> ':!evidence' ':!exchange/RULINGS_*'`.

Live instruction files still teaching the retired rule (**12**):

| File | Hits / location |
|---|---|
| `session/harness/aider.md` | 2 |
| `session/harness/claude-code.md` | 2 |
| `session/harness/codex.md` | 2 (`:98-99`) |
| `session/harness/cursor.md` | 2 |
| `session/harness/generic.md` | 2 |
| `session/harness/windsurf.md` | 2 |
| `session/harness/bare-terminal.md` | 4 |
| `session/harness/copilot.md` | 2 |
| `.cursor/rules/libration-campaign.mdc` | `:55` |
| `exchange/THE_HANDOFF.md` | `:55`, `:79` |
| `session/STATE.toml` | `:70-71`, `:79` |
| `tools/session.py` | `:1740`, a comment |

- Plus 2 **append-only history** hits (`fix_plan.md:2038`, `session/HANDOFF_LOG.md:276`), which must not be edited.
- `START_HERE.md:118-121` already says the mechanism is retired.
- Most of those files were last touched on 2026-09-10 to 09-12 (`git log -1`: `2961a1fc` / `0358020e`). `tools/session.py` was last touched by #205 `bd1f50a9`, which left `:1740` as it was.

**Sealed?**
- None of the 12. `CLAUDE.md` and `AGENTS.md` were cured by #176.
- `tools/session.py` is under `tools/`, so it is an "instrument" by ruling 64's definition. Leave that comment out, or take it through the bypass door.

**Verdict.**
- **First reading: LAND UNDER 89** as new records work, doored afresh with one review.
  - The replacement sentence must come from today's law: doctrine-min's pair as landed, ruling 67's "ruling 13's rule", and 89's one review. It must not come from the retired generator's `CANON`, which predates 67 and 89.
  - It could carry the docketed `THE_HANDOFF.md:1129` `--squash`→`--rebase` fix in the same touch.
- **Second reading: KEEP PARKED** while P3 stays parked, reading 60's "after the evidence landing" as a binding order.
- **The fact that settles it:** his word on whether 60's order outlives P3's park. Under 100's promise line this is engineering, so the hand could presume it.

### P5 · The handoff note

- **Nothing to land.** The hand-over it would have written is on `main` by other landings:
  - #182 `c96283f3` added the 05:50 relay entry (`RULINGS_2026-09-24.md:1204-1245`), `exchange/DOCKET-2026-09-24.md` and `exchange/FOUNDER-LIST-2026-09-24.md` (`git log --diff-filter=A`).
  - #205 `bd1f50a9` added the READ-WITH status lines.
  - Ruling 106 (`RULINGS_2026-09-25.md` on the checkpoint branch) makes `session/HANDOFF_LOG.md` the one live tail and retires the resume notes.
- **Sealed?** No.
- **Verdict. First reading: SUPERSEDED** by #182 and #205, in the form ruling 106 set.
- **Second reading: KEEP PARKED.** That holds if he wants the campaign lineage's own "accounting of asked / done / deviated". No landing on `main` holds that as one document; it exists only in `RESUME-2026-09-23.md`, outside the repo, which 106 retired.
- **The fact that settles it:** whether he still wants that accounting. His word.

### The presumed rulings that concern parks
- **PR-5** (`PRESUMED_RULINGS.md:158-192`, "a park that would seal a landing does not apply") is spent. The rulings landing it protected merged (#171), and under 89 no banner refusal can arise.
- **PR-9** (`:284-304`, doctrine-min holds behind restraint) is spent: #174 merged, then #176.
- **PR-6** (`:194-222`) is the evidence landing's premise. Ruling 56 narrowed it; SR-6 restates it.
- **Ruling 59** ("after the amendment, a third refusal parks behind nothing") never came into force, because the amendment never landed. Ruling 50's "park behind the ceremony amendment" now names a parked package. That is moot while 89 has no banner door.

---

## 3 · One-line verdicts for the digest

1. **Ceremony amendment: KEEP PARKED** (50/51/52 asleep for the build phase under 89, not repealed). Its **R17e `git()` byte-decode: LAND UNDER 89** as a new instrument landing on `evals/check_landing.py` plus its witness. That closes main's lone-CR blind spot (`check_landing.py:346`). Second reading: SUPERSEDED, if 89 outlives the build phase.
2. **Stamp landing: KEEP PARKED.** His by ruling 104's own words and ruling 99's laws. It needs his re-freeze anyway: 303 bound paths have moved since tip `08dd6252`. Second reading: LAND UNDER 89 as an instrument change, if "the stamp" means only the act.
3. **Evidence landing: LAND UNDER 89**, re-cut to SR-6: the reports that refuse, disclose or settle, digests cut to 16 hex, the rest on an evidence branch pinned by digest, plus the two 2026-09-12 captures. Nothing sealed. Second reading: KEEP PARKED, per his #205 note.
4. **Thirteen-file cure: LAND UNDER 89** as new records work on the 12 live files still teaching the retired rule, from today's law. `tools/session.py:1740` goes by the instrument door or is left out. Second reading: KEEP PARKED behind item 3, if 60's order binds.
5. **Handoff note: SUPERSEDED** by #182 (the relay entry and the docket) and #205 (the READ-WITH status), in the one-live-tail form of ruling 106.

---

## 4 · Housekeeping (classified, not acted on)

### (a) Closed, unmerged pull requests
Metadata came from `gh pr view <N> --repo librationhq/platform --json number,title,headRefName,closedAt,body,state,mergedAt,headRefOid`. I compared each PR's paths with the superseding PR's using `gh pr view <N> --json files`, and read the last comment with `--json comments`.

| PR | Head / closed | Superseded by | Evidence |
|---|---|---|---|
| #165 | `d66bc3cc` / 2026-09-13 | **#174 `187deac9`** (restraint) | Same title; all 12 of its paths are in #174 (15). Closing comment: "Superseded. …" |
| #168 | `74f42b4d` rulings/2026-09-15 / 2026-09-15 | **#171 `92c19335`** | Its 1 path is in #171 (4). Closed "under ruling 51's own text for a refused canon commit". |
| #169 | `5f914cab` / 2026-09-15 | **#177 `555d21e4`** (P0) | Shares 13 of 15 paths. Its 2 door reports `evidence/doors/{banner,code}-door-p0-prose.md` are **not on main**. Closed on the trailer form. |
| #170 | `07f34939` / 2026-09-15 | **#177 `555d21e4`** | Same as #169. The records door refused it (R-2, R-3). |
| #172 | `295423f4` / 2026-09-19 | **#176 `50e5fd61`** (doctrine-min) | All 4 paths identical. The records door refused it (3-A/3-B). |
| #173 | `fb28ec36` / 2026-09-23 | **#174 `187deac9`** | All 14 of its paths are in #174 (15). Closed on shard 5 red and a door ground. |
| #178 | `404a750f` claude/records-2026-09-24 / 2026-09-23T23:14Z | **#179 `b3c9bc5a`** | All 67 paths in #179 (68). "Superseded by the rebased branch." |
| #181 | `4602c0a0` claude/records-2-2026-09-24 / 2026-09-24T03:40Z | **#182 `c96283f3`** | Same 44 paths. "Superseded by the re-cut." |

Every one of the eight has a superseding merge. The only bytes not carried are #169/#170's two P0 prose-round door reports, which belong in P3's scope.

### (b) The named worktrees under `~/Work/.libration-platform-worktrees/`
For each: `git -C <p> log -1 --format='%h %ad %s' --date=short`; `git -C <p> merge-base --is-ancestor HEAD origin/main; echo $?`; `git -C <p> status --porcelain | wc -l`.

I added one more check: for each uncommitted path, is its current blob anywhere in `origin/main`'s history? That is `git hash-object --path=<f>` followed by `git log origin/main -1 --find-object=<blob>`. It proves the bytes existed in a main commit, not that they are at the tip. My script is at `scratchpad/inv4530/dirtycheck.sh`. It read worktree files only to hash them, and only these worktrees; no walled name appeared (the filter counted 0 for each).

| Worktree | HEAD (date, subject) | Ancestor of main (exit) | Porcelain lines | Uncommitted bytes absent from main history | Class |
|---|---|---|---|---|---|
| `approve-hold-to-sign` | `1b340850` 2026-08-12 THE LAST INCH BECOMES VISIBLE… | 0 | 10 | none | Dirty, so not REMOVABLE by the rule. Every dirty byte is in main history. |
| `auth-foundation` | `b0e6dc34` 2026-08-12 docs(fix_plan): the autonomous frontier… | 0 | 7 | none | Same as above |
| `console-conditions` | `6f428d4c` 2026-08-11 PILOT ARC A · PHASE 1… | 0 | 5 | `design/console/DESIGN.md` | Dirty, **with unique bytes** |
| `console-phase2` | `01794733` 2026-08-12 docs(fix_plan): phase 1b ADMITTED… | 0 | 10 | `packages/spine/api/console_api.py`, `packages/spine/console/ledger.py` | Dirty, **with unique bytes** |
| `console-phase2b` | `be0032f6` 2026-08-12 PHASE-2 DOOR: ADMIT… | 0 | 10 | none | Dirty; every dirty byte in main history |
| `console-shell` | `73d0c608` 2026-08-12 docs(fix_plan): console conditions ADMITTED… | 0 | 5 | `design/console/DESIGN.md` | Dirty, **with unique bytes** |
| `escalation-surface` | `ae3d125f` 2026-08-12 THE IDENTITY SURFACE REFUSES… | 0 | 9 | none | Dirty; every dirty byte in main history |
| `pilot-arc-a-console` | `0833812d` 2026-08-11 docs(fix_plan): email pieces 1-4 CLOSE… | 0 | 7 | none | Dirty; every dirty byte in main history |
| `sharded-gate` | `f97b54bc` 2026-08-11 v1.20 LANDS — the gate is GREEN… | 0 | 5 | `3_Engineering.md` (**a sealed file**, uncommitted edit) | Dirty, **with unique bytes in a sealed file** |
| `withdraw-from-approved` | `d0f20895` 2026-08-12 THE SEAT GETS A WITNESSED NAME… | 0 | 6 | none | Dirty; every dirty byte in main history |
| `item1-4427` | `87488c8b` 2026-09-24 verification: item 1's door advisories cured… | **1** | 2 | `exchange/item1-on-main-2026-09-24/MAKER-REPORT-4427.md` (+7 lines), `MAKER-REPORT-4434.md` (+8 lines) | See note |

**Note on `item1-4427`.** It is **not detached**: it is on branch `claude/item1-on-main-4427`, which is equal to `origin/claude/item1-on-main-4427`. Its two commits `ec9fb011` and `87488c8b` are patch-equivalent to commits on `main` (`git cherry -v origin/main 87488c8b` prints "-" for both; item 1 landed as #183). The only thing left is 15 appended lines to two maker reports.

**REMOVABLE by the brief's definition (ancestor of main AND clean): none.** All ten detached worktrees are ancestors, but every one carries uncommitted changes.

- **Candidates for the hand's decision:** the six whose uncommitted bytes all appear in main's history. On a byte check, removing them loses nothing that is not already in main's history. They still hold 2026-08 work-in-progress, so the hand decides; I do not.
- **Need a look before removal:** `console-conditions`, `console-phase2`, `console-shell`, `sharded-gate` (whose unique bytes include an uncommitted edit to `3_Engineering.md`, sealed), and `item1-4427` (two report appendices never landed).

---

## Could not verify
- **That he gave any selection quoted here.** The repository records them; as the record itself says, it does not establish them.
- **The exact membership of "the thirteen files".** No record lists thirteen. The doctrine generator names 12 non-pair files, and my grep finds 12 live files on `main`. Which file was the thirteenth in the 2026-09-23 count is not established.
- **The 117 reports (restraint 81 + doctrine-min 36) as a file list.** I counted `.md` files in the two build directories (99 and 41, including maker reports). I did not re-derive which 117 were meant or which 51 carry refused digests.
- **That `crucible/boot.sh --verify` refuses on `main` today.** I inferred it from the code (`boot.sh:216-226`) and the count of 303 moved paths. I did not run it, because the never-line forbids running `crucible/boot.sh`.
- **The claim that `main` says the 2026-09-12 protection captures exist**, from ruling 56's option D. I searched `main` for the capture names and for "protection capture" and found no such claim. Where that claim lived is not established.
- **Whether cutting R17e alone onto `main`'s restraint checker gives a false refusal or false pass in check 4 or 5.** It has not been driven.
- **Whether ruling 104's "the parked packages" includes the Codex lineage's checkpoint park** (`codex/checkpoint-platform-20260923`). The Q5 question text is not reproduced in `RULINGS_2026-09-25.md`, which records only the selection.
- **Whether ignored files (e.g. `node_modules`) in the worktrees hold anything unique.** `status --porcelain` does not list ignored files, and I did not enumerate them.
