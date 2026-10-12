# `evidence/makers/mb1-receipt-door-2026-10-01/`: the makers' records of MB-1, carried under rule 38

*Written by maker 5080 on 2026-10-12, in branch `claude/mb1-recut-5080` (MB-1 re-cut onto `main` at `a2eed0dfb`).*

**What these files are.** The plan, the makers' reports and the Codex lane's records for MB-1, the receipt's door (the founder's ruling 144, `exchange/RULINGS_2026-09-30.md:154`).
- **A maker's report is a claim, not a check.** It says what the agent that did the work says it did and measured. The checks are under `evidence/doors/mb1-receipt-door-2026-10-01/`.
- Each file is byte-equal (`cmp` exit 0) to the file in the records checkout, branch `claude/checkpoint-continuation-20260923` at `e884b36e9`, under `exchange/session-prepared-2026-09-25/`. Each source equalled its committed blob there before the copy. Nothing in them is changed.

| file here | source under `exchange/session-prepared-2026-09-25/` | who wrote it | sha256 (16 hex) |
|---|---|---|---|
| `PLAN-INV-4732.md` | `investigations/member-receipt-door-PLAN-INV-4732/PLAN.md` | investigator 4732, the plan (v1) | `9fde9eb2c5984b19` |
| `PLAN-INV-4732-v2.md` | `…/PLAN-V2.md` | investigator 4732, the plan (v2) | `c201f71130bacd82` |
| `WITNESS-MAKER-4766.md` | `makers/mb1-receipt-door-WITNESS-MAKER-4766/REPORT.md` | witness maker 4766: the witnesses, red first | `fc83a2cd0b90b640` |
| `BUILDER-4795.md` | `makers/mb1-receipt-door-BUILDER-4795/REPORT.md` | builder 4795: the door and the web link | `3b5cb01e144ada18` |
| `CODEX-MB1-EXISTING-CURE-PREPARATION-2026-10-02.md` | `briefs/…` | the Codex lane's brief to its read-only investigator | `c33d063b18d586e1` |
| `CODEX-MB1-FINITE-CURE-PROPOSAL-2026-10-02.md` | `investigations/…` | that investigator's three-file proposal | `3760084adc84e912` |
| `CODEX-MB1-FINITE-CURE-INDEPENDENT-REVIEW-2026-10-02.md` | `briefs/…` | the Codex lane's brief to its independent reviewer | `e5e2dec93ddf4f20` |
| `CODEX-MB1-FINITE-CURE-INDEPENDENT-VERDICT-2026-10-02.md` | `doors/…` | that reviewer's verdict on the proposal (PASS for authoring only) | `5eee1f2f2f080f5d` |
| `CODEX-MB1-EXACT-THREE-FILE-MAKER-CHECKPOINT-2026-10-02.md` | `briefs/…` | the Codex lane's brief to its maker | `b9367d3a00fecde4` |
| `CODEX-MB1-EXACT-THREE-FILE-MAKER-HANDBACK-2026-10-02.md` | `investigations/…` | the Codex maker's hand-back (commit `ed1a78abb`) | `189c1b28485c8b63` |
| `codex-finite-cure/MANIFEST.md`, `codex-finite-cure/STATIC.json` | moved here from `exchange/mb1-finite-cure-2026-10-02/` in this branch | the Codex maker's static evidence, committed in `ed1a78abb` | — |

**The independent verdict is filed here, among the Codex lane's records, as the hand's brief directed.** It is a check of a proposal, not of committed or running bytes. In its own words, it "grants no runtime, binding, product acceptance or landing authority".

**What a reader may conclude, and what not.**
- **Every claim in these files was made on the old base**, the r17 line `d3c31be4c` and MB-1's commits over it. None was made on `main`.
- **`ed1a78abb`'s content was never run before this branch.** The Codex records say so of themselves ("runtime": "NOT_RUN"). The first runs on these bytes are maker 5080's, on this re-cut, and they are reported in that maker's hand-back, not here.
- Builder 4795's report repeats the false "any campus" claim that door 4818's B1 refused (door 4818's A11). The cure corrected the product text. This copy is not corrected, because it is a record.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`, `main`'s PII-1 `pii.py`) returned `[]` for all ten files before they were copied.
