# `evidence/makers/hardener-1-2026-10-12/`: the investigation and the maker's record of HARDENER-1, carried under rule 38

*Written by maker 5092 on 2026-10-12, in a fresh clone of `main` at `a2eed0dfb`, as part of HARDENER-1's landing package.*

**What these files are.** The report-only investigation that established HARDENER-1, and the report of the maker who cured it. The defect: `spine.harden_graph_ri()` (migration 0047) read `pg_trigger`, `pg_class`, `pg_namespace` and `pg_attribute` unqualified, with no `search_path` pin. It ran as the DDL-executing role, fired by 0035's event trigger on every DDL.
- **An investigator's or a maker's report is a claim, not a check.** It says what the agent that did the work says it did and measured. The checks are under `evidence/doors/hardener-1-2026-10-12/`: ordinary door 5085 signed SAFE, and ruling-64(b) door 5086 signed SAFE and answered the bypass question NO.
- Each file is byte-equal (`cmp` exit 0) to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/` in its session checkout (branch `claude/libration-phase-1-784211`, at `a2eed0dfb`). That directory was untracked there when the copy was made.
- Nothing in them is changed.

| file here | who wrote it | what it concerns | sha256 (16 hex) |
|---|---|---|---|
| `INV-HARDENER-1-5076.md` | investigator 5076, report-only | `main` at `a2eed0dfb`. Its item 4 reproduces the defect in an owner session against a control, and its item 6 gives the cure's shape. | `833afe67645c4574` |
| `M-HARDENER-1-5081-report.md` | maker 5081 | the cure on `claude/hardener1-5081`: five commits over `a2eed0dfb`, tip `0a8bbce92` | `0667ad764c9e4386` |

**What a reader may conclude, and what not.**
- **Both are claims about `a2eed0dfb` and the branch over it.** None is a claim about the landing commit. The landing carries four of the branch's five product files with the same git blob. The fifth is `exchange/CHECKER_CHANGES.md`, whose entry 32 gains dated lines at integration.
- **The maker's report predates the push.** It says the branch "is committed locally and **not pushed**", because its brief forbade a push. A clone of the remote carries `origin/claude/hardener1-5081` at `0a8bbce92105ce536fa55d992aeefb5c50e8eede`. The clone's `.git/packed-refs` was born at 06:38:57 IST on 2026-10-12, by the local clock. So the branch reached the remote after that report, at the same sha.
- **The investigator counts 128 migrations on `a2eed0dfb`** (versions 0001–0128), where its brief said 129. It discloses the difference itself.
- **Door 5085's A1 is not corrected here, because this copy is a record.** It says one sentence in 0129's header, that the file "does not re-run the function", says less than the migration does: 0035's event trigger runs the new body on 0129's own DDL.
- The maker's report quotes its commits' attribution trailer. That address is admitted only under `evidence/`, by the single `_COMMIT_TRAILER` row.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`, `main`'s `pii.py`) returned `[]` for both files before they were copied, with the `_COMMIT_TRAILER` exemption applied as `evals/check_landing.py`'s check 5 applies it. Without that exemption, the maker's report returns `['email']`, from the attribution address alone.
