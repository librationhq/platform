# `evidence/doors/em1-texted-end-2026-10-01/` — the doors on EM-1, carried under rule 38

*Written by maker 5072 on 2026-10-12, in branch `claude/em1-recut-5072` (EM-1 re-cut onto `main` `a2eed0dfb`). Door 4801's A8 asked for this carry: the landing carries the reports its words cite.*

**What these files are.** Five door reports on EM-1 (a texted emergency ends by a named human's own recorded attempt, then the confirmation; the founder's ruling 126). Each is a **check** made by an agent that built none of what it judged. Each file is byte-equal (`cmp` exit 0) to the file the orchestrator saved in the records checkout, branch `claude/checkpoint-continuation-20260923` at `e884b36e9`, under `exchange/session-prepared-2026-09-25/`. Nothing in them is changed. Each file's own first line says how it was saved: from the door's hand-back, by the orchestrator, because the harness refuses report files from sub-agents.

| file here | source under `exchange/session-prepared-2026-09-25/` | door | what it judged | last line | sha256 (16 hex) |
|---|---|---|---|---|---|
| `PLAN-DOOR-4741.md` | `doors/em1-texted-emergency-end-PLAN-DOOR-4741/REPORT.md` | plan door 4741 | plan v1 against r17 `fc7782e3` | REFUSED | `6084beb43449d2e4` |
| `PLAN-DOOR-4741-v2-recheck.md` | `…/V2-RECHECK-REPORT.md` | plan door 4741 | plan v2 at r17 `d3c31be4` | REFUSED | `d88800f347c13738` |
| `PLAN-DOOR-4741-errata-1-recheck.md` | `…/ERRATA-1-RECHECK-REPORT.md` | plan door 4741 | plan v2's Errata 1 at r17 `d3c31be4` | SAFE | `e1144fc866e50753` |
| `DOOR-4801.md` | `doors/em1-texted-end-ORDINARY-DOOR-4801/REPORT.md` | ordinary door 4801 | the build `df4ffa79` over the witnesses `d91918ec` | SAFE | `c7bfa0465486c4fa` |
| `BYPASS-4802.md` | `doors/em1-texted-end-BYPASS-DOOR-4802/REPORT.md` | bypass door 4802 (rulings 64, 89, 123) | the census (commit C) and journey 1 (commit E) at `df4ffa79` | SAFE, then NO | `15bb3d01c5f81a34` |

**What a reader may conclude, and what not.**
- These are checks of **the old base**. Every one was made on the r17 integration line (`fc7782e3` or `d3c31be4c`) or on EM-1's commits built over `d3c31be4c`. `d3c31be4c` is not an ancestor of `main` (`merge-base --is-ancestor` exit 1). None was made on `main` or on this re-cut.
- Eleven of EM-1's twelve files are byte-equal between the old tip `df4ffa79` and this re-cut (`git diff --quiet df4ffa791 <re-cut head> -- <the eleven>` exit 0). `ARCHITECTURE_MAP.md` is the one that differs, and it differs because `main`'s map differs; `tools/archmap.py --check` is byte-equal at the re-cut. Byte-equal files are not the same as a door on the new base. `main` carries PII-1 and DL1, which these doors never saw.
- Door 4802's NO on commit E covers journey 1 at sha256 `c3284e34…` only, in its own words. The re-cut's journey 1 has that same digest, measured by maker 5072. No door has yet signed it on this base.
- A door's SAFE is its verdict on what it read. It is never a verdict on this re-cut.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`, `main`'s PII-1 `pii.py`) returned `[]` for all five files before they were copied.

**Owed and not here:** the doors over the re-cut head (an ordinary door, a ruling-64(b)/123 door, and the ruling-147 design door over `web/src/console/Holds.tsx`'s texted branch, W-1 to W-8). None has run.
