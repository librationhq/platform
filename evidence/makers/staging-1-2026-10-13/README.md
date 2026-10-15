# `evidence/makers/staging-1-2026-10-13/`: maker 5100's and investigator 5099's record of STAGING-1, carried under rule 38

*Written by maker 5100 on 2026-10-13 and last re-cut on 2026-10-14, in maker round 10, as part of STAGING-1's landing package. The landing's window copies this file and the four reports into the landing clone.*

**What these files are.** The report of investigator 5099, who measured the staging area before the unit was built, and the reports of maker 5100, who built STAGING-1 on `claude/staging1-5100`, for maker rounds 5 to 7 (maker rounds 8, 9 and 10 changed only these texts and the window, and the carried banner-door reports read them: banner door 5121's door rounds 2 and 3 read rounds 8 and 9, and the fresh banner door read round 10):
- **investigator 5099:** how writable `spine.event_staging` was before and after the fold on main at `a2eed0dfb`, every write rolled back, what rests on it, the witnesses, the reach and the cure shapes. The migration's header and the witness's docstring cite its items, rows and findings for what was open;
- **maker round 5:** the migration re-keyed from 0129 to 0131 after HARDENER-1 took 0129 on main and AC-10 took 0130, the ENABLE ALWAYS anchor measured over the merged corpus, and the scratch merge onto AC-10's probe that proved it;
- **maker round 6:** the header and the witness's docstring citing production code by symbol, never by line;
- **maker round 7:** the round-7 cut — the landing package's basis, its carried records and its window as round 7 cut them.

**A maker's or an investigator's report is a claim, not a check.** It says what the agent that did the work says it did and measured. The checks are under `evidence/doors/staging-1-2026-10-13/`.
- Each file is byte-equal (`cmp` exit 0) to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/` in its session checkout. The window checks that before it stages the file.
- Nothing in them is changed. Each file's own first line says how it was saved.

| file here | who wrote it | what it concerns | sha256 (16 hex) |
|---|---|---|---|
| `INV-STAGING-1-5099.md` | investigator 5099 | the staging area's writability and the cure shapes, measured on main at `a2eed0dfb` before the unit | `9ecbe0f0514b1501` |
| `M-STAGING-1-5100-round5-report.md` | maker 5100 | the re-key `bbdc90fe2..593176d83`, and the merge probe `23b1b72d9` | `9f8fd36ee23f9b3b` |
| `M-STAGING-1-5100-round6-report.md` | maker 5100 | `593176d83..fcffe8192` (4 files, +59 −22: SQL comments in 0131's header, a Python comment, the witness's docstring and 29 appended register lines; door 5102's words, "Round 6 changes words only"), and the merge probe `86aa496fb` | `115e28311bd3d237` |
| `M-STAGING-1-5100-round7-report.md` | maker 5100 | the round-7 cut | `bf61286957b85bcf` |

**What a reader may conclude, and what not.**
- **Each maker report is a claim about the branch and the package as that maker round left them; the investigator's is a claim about main at `a2eed0dfb`.** None is a claim about the landing commit.
- **The maker-round-5 and maker-round-6 runs were on probe merges with AC-10's probe `d7e6c0bd2`** (main `659efeedd` merged with AC-10's `77b93485c`). The landing's base is later; the window makes the merge again there and checks it.
- **The reports of maker rounds 1 to 4 are not carried.** They are at `exchange/session-2026-10-11-claude/` in the hand's checkout.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`) returned `[]` for investigator 5099's report and the maker-round-5 and maker-round-6 reports, with or without the `_COMMIT_TRAILER` exemption. The window asks the same guard of the maker-round-7 report. It refuses to stage it if the guard returns anything once that exemption's single address is set aside.
