# `evidence/doors/mb1-receipt-door-2026-10-01/`: the doors on MB-1, carried under rule 38

*Written by maker 5080 on 2026-10-12, in branch `claude/mb1-recut-5080` (MB-1 re-cut onto `main` at `a2eed0dfb`). The landing carries the reports its words cite.*

**What these files are.** Five door reports on MB-1, the receipt's door. A web reporter on a fictional campus gets a 43-character receipt, and `GET /r/{receipt}` opens that one report's status (the founder's ruling 144, `exchange/RULINGS_2026-09-30.md:154`). Each report is a **check**, made by an agent that built none of what it judged.
- Each file is byte-equal (`cmp` exit 0) to the file the orchestrator saved in the records checkout, branch `claude/checkpoint-continuation-20260923` at `e884b36e9`, under `exchange/session-prepared-2026-09-25/`.
- Each source equalled its committed blob there before the copy.
- Nothing in them is changed. Each file's own first line says how it was saved.

| file here | source under `exchange/session-prepared-2026-09-25/` | door | what it judged | last line | sha256 (16 hex) |
|---|---|---|---|---|---|
| `PLAN-DOOR-4740.md` | `doors/member-receipt-door-PLAN-DOOR-4740/REPORT.md` | plan door 4740 | investigator 4732's PLAN | REFUSED | `13aabe8591372e31` |
| `PLAN-DOOR-4740-v2-recheck.md` | `…/V2-RECHECK-REPORT.md` | plan door 4740 | PLAN-V2 | SAFE | `5427d1adbb8bd416` |
| `DOOR-4818.md` | `doors/mb1-receipt-door-ORDINARY-DOOR-4818/REPORT.md` | ordinary door 4818 | the build `c9d9b1cc` over the witnesses `604cfc7d` | REFUSED (B1) | `7dc609ec749c30ac` |
| `BYPASS-4819.md` | `doors/mb1-receipt-door-BYPASS-DOOR-4819/REPORT.md` | bypass door 4819 (rulings 64, 123) | journey 1's re-binding and the drafted ledger rows, at `c9d9b1cc` | REFUSED / YES / NO (B1) | `e17c01213bbfe16d` |
| `DESIGN-4820.md` | `doors/mb1-receipt-door-DESIGN-DOOR-4820/REPORT.md` | design door 4820 (ruling 147) | `web/` and the server page, at `c9d9b1cc` | SAFE | `2b4ed1def5c1770e` |

**What a reader may conclude, and what not.**
- **These are checks on the old base.** Every one was made on the r17 integration line (`d3c31be4c`) or on MB-1's commits built over it. `d3c31be4c` is not an ancestor of `main`. None was made on `main` or on this re-cut.
- **4818 and 4819 refused.**
  - 4818 B1: a false "any campus" sentence about `REENTERED_TRIAGE` in `receipt_door.py`.
  - 4819 B1: journey 1's `shown` compared only `<p>`/`<h1>` text, so a card id outside those tags passed.
  - The Codex lane's three-file cure (re-cut here as `474625022`, old `ed1a78abb`) answers both headings by reading. No campaign door has read the cure's bytes.
- **4818's signature on journey 1 covers sha256 `ed6c17f0…` only, and it has lapsed.** That door said its signature lapses if the cure touches the file, and the cure does: the re-cut's journey 1 is `d7fee6f1…`.
- **4820's SAFE covers `web/` bytes this re-cut did not change.** `web/src/ReportPage.tsx` and `web/src/a11y.test.tsx` are byte-equal at `c9d9b1cc` and at the re-cut head. `main`'s `web/` and `design/` equal r17's.
- A door's verdict is its verdict on what it read. It is never a verdict on this re-cut.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`, `main`'s PII-1 `pii.py`) returned `[]` for all five files before they were copied.

**Owed and not here:** a fresh ordinary door and a fresh ruling-64(b)/123 door over the re-cut head. Neither has run.
