# `evidence/makers/mb-1-2026-10-12/`: the maker's and the investigator's record of MB-1, carried under rule 38

*Written by maker 5092 on 2026-10-14, for MB-1's landing package, beside a stand-in of main after STAGING-1. The landing carries the reports its texts quote or whose claims they state (rule 38, `exchange/STANDING_AUTHORITY.md:158`).*

**What these files are.** The report of investigator 5073, who measured MB-1's state before it re-entered the queue, and the reports of maker 5080, who re-cut MB-1 onto main as `claude/mb1-recut-5080` (round 1 at `98d3f142b`, round 2 at `db89321a7`). **A maker's or an investigator's report is a claim, not a check.**
- `M-MB1-RECUT-5080-round2-report.md` is byte-equal (`cmp` exit 0, checked by the window as it copies) to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/journeys/` in its session checkout (branch `claude/libration-phase-1-784211`).
- The other two are labelled copies. Each first line names the original and its sha256, and says what it replaces: the spans in the original that the person-data guard refuses, an email address the guard's register does not admit in each, and in maker 5080's round-1 report one fiction-digit telephone number written in E.164 form, which the guard refuses by its shape. Nothing else differs.

| file here | author | what it is | sha256 (16 hex) |
|---|---|---|---|
| `INV-MB1-STATUS-5073.redacted.md` | investigator 5073 (labelled copy) | MB-1's state before its re-cut | `cddda622b9ee8aa0` |
| `M-MB1-RECUT-5080-report.redacted.md` | maker 5080, round 1 (labelled copy) | the re-cut onto main, `98d3f142b` | `0301ad641e1ccae3` |
| `M-MB1-RECUT-5080-round2-report.md` | maker 5080, round 2 | the cure of door 5088's refusal, `98d3f142b..db89321a7` | `25c184570cf69e73` |

The window refuses unless each file here is at the sha256 above.

**What a reader may conclude, and what not.**
- **Each report is a claim about the branch as that round left it.** The checks are the door reports beside this directory, under `evidence/doors/mb-1-2026-10-12/`.
- **The landing message cites two of these reports.** Investigator 5073's "in any record I found" is the source the Codex pick `474625022` overstated. Maker 5080's round-2 report gives the contract's refusal first and then its pass, at 07:23:07 and 07:23:31; door 5088 lists those times under what it could not verify and reproduced both outcomes itself.
- **Maker 5092's package reports of rounds 1 to 4 are not carried.** They describe earlier packages, and the landing texts rest on none of them.
- **The two maker reports name this machine's account in a path:** the round-1 copy twice and the round-2 report once. The class is already on main under `evidence/`.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`, `main`'s `pii.py`) returned `[]` for each file here and for this README, with or without the `_COMMIT_TRAILER` exemption, and the window runs it again over each file as it copies, the trailer address aside.
