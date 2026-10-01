# SCOPE — investigators 4825, 4826, 4827: the audit's "yes" and "partly" rows, each one's status TODAY

Read `COMMON.md` (beside this file) whole first; it binds you.

## What you hold
The audit of 2026-10-01 (`C/exchange/AUDIT-OF-FORKS-2026-10-01.md`) classified 663 forks in seven tables under `P/investigations/audit-of-forks-2026-10-01/`. It FOUND the compromises; it did not SETTLE them row by row. Your job: for **every row whose last column classes it "yes" or "partly"** in your tables, say what has happened to it since, so that the orchestrator can settle each one.

- **4825:** `AUDIT-4775-early-rulings-decisions-and-forks.md` and `AUDIT-4776-rulings-19-to-118.md` (the orchestrator's rough grep counts: about 15 yes + 37 partly, and 18 yes + 31 partly — count them yourself by the tables' last column and state your counts).
- **4826:** `AUDIT-4777-rulings-119-to-175-and-handoffs.md`, `AUDIT-4778-presumed-rulings-1-to-95.md`, `AUDIT-4779-presumed-rulings-96-to-190.md` (about 6 + 30, 0 + 13, 2 + 44).
- **4827:** `AUDIT-4780-plans-decisions-and-witness-admissions.md` and `AUDIT-4781-canon-vs-build-provisional-deferrals.md` (about 12 + 48, 13 + 27).

## For each such row, establish (from the bytes, not from the audit's own cell)
1. **Status today**, one of: `SETTLED-BY ruling N` (rulings 176–197 in `C/exchange/RULINGS_2026-09-30.md` BATCHES 16–20; quote the ruling's operative clause) · `SETTLED-BY landing` (name the commit on `origin/main`) · `OWNED-BY unit X` (the unit in `PROGRAM-PHASE-1.md` or the THIRD STOP's §C/§D that will deliver the larger road; give its state: planned / plan doored / witnesses / built / doored / landed) · `RESERVED` (a question in `C/exchange/QUESTIONS-RESERVED-2026-10-01.md` — name the batch item) · `OPEN — NO OWNER` (nothing rules it, no unit owns it, no question reserves it).
2. **Whether the owner delivers the WHOLE larger road or a narrowed one** (if a unit owns only part, say which part is still unowned).
3. The common table's columns (what stands today; the complete version; who took the smaller road; decider; reversibility).

Use as row id the audit's own id (`T-4775#12`, `T-4781 A20`, `T-4781 B6`, …).

## Then, two short lists
- **The rows still `OPEN — NO OWNER`,** grouped by what would settle several at once (one decision or one unit).
- **The rows where the audit's class should change** on today's bytes (a "partly" that is now fully settled; a "no" you happened to see that is a compromise) — only where you actually met evidence; do not re-audit the "no" rows.

Depth guide: 90–100 rows each; a status check per row is a few greps (the ruling numbers, the unit name, the program's row id). Do not re-derive the audit's classification unless the bytes contradict it.
