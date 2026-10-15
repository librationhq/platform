# `evidence/makers/mb-1-2026-10-12/`: the maker's and the investigator's record of MB-1, carried under rule 38

*Written by maker 5092 on 2026-10-14 and re-cut on 2026-10-15, for MB-1's landing package, beside a stand-in of main after STAGING-1. The landing carries the reports its texts quote or whose claims they state (rule 38, `exchange/STANDING_AUTHORITY.md:158`).*

**What these files are.** The report of investigator 5073, who measured MB-1's state before it re-entered the queue, and the reports of maker 5080, who re-cut MB-1 onto main as `claude/mb1-recut-5080` (round 1 at `98d3f142b`, round 2 at `db89321a7`). **A maker's or an investigator's report is a claim, not a check.**
- All three are labelled copies of files the orchestrating hand saved at `exchange/session-2026-10-11-claude/journeys/` in its session checkout (branch `claude/libration-phase-1-784211`). Each first line names the original and its sha256, and says what it replaces: in investigator 5073's report and maker 5080's round-1 report, the spans the person-data guard refuses, an email address the guard's register does not admit in each and, in the round-1 report, one fiction-digit telephone number written in E.164 form, which the guard refuses by its shape; and, on the hand's instruction on the account name, this machine's home path in maker 5080's two reports, by the token `<HOME>` (in the round-1 report once as a path and once in the encoded form a scratchpad path gives it). Nothing else differs.

| file here | author | what it is | sha256 (16 hex) |
|---|---|---|---|
| `INV-MB1-STATUS-5073.redacted.md` | investigator 5073 (labelled copy) | MB-1's state before its re-cut | `cddda622b9ee8aa0` |
| `M-MB1-RECUT-5080-report.redacted.md` | maker 5080, round 1 (labelled copy) | the re-cut onto main, `98d3f142b` | `9fd253805f4d6f59` |
| `M-MB1-RECUT-5080-round2-report.redacted.md` | maker 5080, round 2 (labelled copy) | the cure of door 5088's refusal, `98d3f142b..db89321a7` | `186c87a897b6baf4` |

The window refuses unless each file here is at the sha256 above.

**What a reader may conclude, and what not.**
- **Each report is a claim about the branch as that round left it.** The checks are the door reports beside this directory, under `evidence/doors/mb-1-2026-10-12/`.
- **The landing message cites two of these reports.** Investigator 5073's "in any record I found" is the source the Codex pick `474625022` overstated. Maker 5080's round-2 report gives the contract's refusal first and then its pass, at 07:23:07 and 07:23:31; door 5088 lists those times under what it could not verify and reproduced both outcomes itself.
- **Maker 5092's package reports are not carried.** They are saved in the orchestrating hand's checkout at `exchange/session-2026-10-11-claude/`: `M-MB1-LAND-5092-report.md`, `M-MB1-LAND-5092-round2-report.md`, `M-MB1-LAND-5092-round3-report.md`, `M-MB1-LAND-5092-round4-report.md`, `M-MB1-LAND-5092-round5-report.md`, `M-MB1-LAND-5092-round5b-report.md`, `M-MB1-LAND-5092-round6-report.md`, `M-MB1-LAND-5092-round7-report.md`, `M-MB1-LAND-5092-round8-report.md`, `M-MB1-LAND-5092-round9-report.md`, `M-MB1-5092-round22-partial-report.md` and `M-MB1-5092-round22-report.md` (round 10), `M-MB1-5092-round23-report.md` (round 11), `M-MB1-5092-round24-report.md` (round 12), `M-MB1-5092-round25-report.md` (round 12b), and this round's report once the hand saves it. They describe the package's cuts, and the landing texts rest on none of them.
- **No file here names this machine's account.** On the hand's instruction on the account name, maker 5080's two reports are carried as labelled copies with this machine's home path replaced by the token `<HOME>`, and the window refuses any carried file that holds the account name, read at run time from the home directory. Five of the branch's own evidence files, under `evidence/makers/mb1-receipt-door-2026-10-01/`, still hold it, one line each; they land as the branch carries them, since a change to the branch is not this landing's.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`, `main`'s `pii.py`) returned `[]` for each file here and for this README, with or without the `_COMMIT_TRAILER` exemption, and the window runs it again over each file as it copies, the trailer address aside.
