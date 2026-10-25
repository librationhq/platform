# `evidence/makers/em1-texted-end-2026-10-01/` — the plan and the makers' reports for EM-1, carried under rule 38

*Written by maker 5072 on 2026-10-12, in branch `claude/em1-recut-5072` (EM-1 re-cut onto `main` `a2eed0dfb`). Door 4801's A8 asked for this carry: the landing carries the plan, the Errata and the makers' reports its words cite.*

**What these files are.** EM-1's plan (three files by investigator 4728) and its two makers' reports (witness maker 4765, builder 4788). Each is a **claim** by the agent that did the work, never a check of it; the checks are in `../../doors/em1-texted-end-2026-10-01/`. Each file is byte-equal (`cmp` exit 0) to the file the orchestrator saved in the records checkout, branch `claude/checkpoint-continuation-20260923` at `e884b36e9`, under `exchange/session-prepared-2026-09-25/`. Nothing in them is changed. Each file's own first line says how it was saved: from the agent's hand-back, by the orchestrator, because the harness refuses report files from sub-agents.

| file here | source under `exchange/session-prepared-2026-09-25/` | who | what it is | read or built on | sha256 (16 hex) |
|---|---|---|---|---|---|
| `PLAN-INV-4728.md` | `investigations/em1-texted-emergency-end-PLAN-INV-4728/PLAN.md` | investigator 4728 | plan v1 | r17 `8255e63d` | `a6a2ae8a9752940c` |
| `PLAN-INV-4728-v2.md` | `…/PLAN-V2.md` | investigator 4728 | plan v2 | r17 `d3c31be4` | `a260d3c7ab39fc94` |
| `PLAN-INV-4728-v2-errata-1.md` | `…/PLAN-V2-ERRATA-1.md` | investigator 4728 | Errata 1 to plan v2 | r17 `d3c31be4` | `14854011f5858d83` |
| `MAKER-4765.md` | `makers/em1-texted-emergency-end-WITNESS-MAKER-4765/REPORT.md` | witness maker 4765 | the witnesses, red first (commit A, `b86fa69c`) | r17 `d3c31be4` | `a7bd464a88b04086` |
| `MAKER-4765-commit-B.md` | `…/REPORT-COMMIT-B.md` | witness maker 4765 | I4b moved last (commit `d91918ec`) | `b86fa69c` | `968523f761797783` |
| `MAKER-4788.md` | `makers/em1-texted-end-BUILDER-4788/REPORT.md` | builder 4788 | the build, commits B, C, E, D, F (tip `df4ffa79`) | `d91918ec` | `dbe4bb6abb859e5a` |

**What a reader may conclude, and what not.**
- These are claims about **the old base**. Every file was written on the r17 integration line (`8255e63d` or `d3c31be4c`) or on EM-1's commits built over `d3c31be4c`. `d3c31be4c` is not an ancestor of `main` (`merge-base --is-ancestor` exit 1). Every commit sha and line number in them names those old commits. On this re-cut the same seven commits are cherry-picked with `-x`, so each new commit names its old sha in its last line.
- A maker's measurement is a claim until a door re-runs it. The figures in these reports (test counts, timings, sabotage reds) were taken on the old base. None was re-taken on `main` by these makers.
- Builder 4788 drafted two register entries in its report. The entries in this branch's `exchange/CHECKER_CHANGES.md` (32a, 32b and 32c, provisional) supersede those drafts.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`, `main`'s PII-1 `pii.py`) returned `[]` for all six files before they were copied.
