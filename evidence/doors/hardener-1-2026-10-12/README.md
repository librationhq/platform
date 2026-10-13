# `evidence/doors/hardener-1-2026-10-12/`: the doors on HARDENER-1, carried under rule 38

*Written by maker 5092 on 2026-10-12, in a fresh clone of `main` at `a2eed0dfb`, as part of HARDENER-1's landing package. The landing carries the reports its words cite.*

**What these files are.** Two door reports on HARDENER-1, the cure of `spine.harden_graph_ri()`, which read four catalog names unqualified with no `search_path` pin (migration 0047). Maker 5081 built the cure on branch `claude/hardener1-5081` at `0a8bbce92`: five commits over `a2eed0dfb`, carrying migration `0129_the_hardener_names_its_catalogs.sql`, the witness `test_hardener_names_its_catalogs.py`, the migration lint's `"0129"` key and its ALWAYS anchor 106 → 107, the regenerated map and register entry 32 (provisional). Each report is a **check**, made by an agent that built none of what it judged.
- Each file is byte-equal (`cmp` exit 0) to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/` in its session checkout (branch `claude/libration-phase-1-784211`, at `a2eed0dfb`). That directory was untracked there when the copy was made.
- Nothing in them is changed. Each file's own first line says how it was saved.

| file here | door | what it judged | last line | sha256 (16 hex) |
|---|---|---|---|---|
| `DOOR-HARDENER-1-a-5085.md` | ordinary door 5085 | `claude/hardener1-5081` at `0a8bbce92` | SAFE | `0c71ea324521d2b2` |
| `DOOR-HARDENER-1-b-5086.md` | ruling-64(b) door 5086, charged with the bypass question | `claude/hardener1-5081` at `0a8bbce92` | SAFE | `802f29d7c83cdd7e` |

**Door 5086 answered the bypass question NO.** In its own words: "**The bypass question: NO.** The unit weakens no existing checker, skips none and gives none a bypass." Both reports record blocking findings as "**None.**"

**What a reader may conclude, and what not.**
- **These are checks on the maker's branch tip `0a8bbce92`, not on the landing commit.** The landing carries four of the five product files with the same git blob as that tip: the migration, the witness, `test_migrations.py` and `ARCHITECTURE_MAP.md`. The fifth, `exchange/CHECKER_CHANGES.md`, gains dated lines appended inside entry 32 at integration: the doors' names, the carried paths, and the revert in entry 1's shape. Neither door read those lines.
- **Each door lists what it could not verify, and that stands as written.** Door 5085 did not drive the untrusted `spine_app` role's paths under the new body. Door 5086 did not run the apply harness: "The maker reports `db-apply: GREEN` over 129 files; I did not observe it." Door 5085 did run it, and reports `db-apply: GREEN`.
- **Advisories, none blocking:** door 5085's A1–A4 and door 5086's A1–A3. Door 5086's A3 lists what entry 32 needs at integration.
- **The reports cite the investigator's and the maker's reports at `exchange/session-2026-10-11-claude/`.** Those two reports are carried beside this directory, under `evidence/makers/hardener-1-2026-10-12/`.
- A door's verdict covers what it read. It is never a verdict on the landing commit. The gate and CI judge that.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`, `main`'s `pii.py`) returned `[]` for both files before they were copied. That is with or without the `_COMMIT_TRAILER` exemption.
