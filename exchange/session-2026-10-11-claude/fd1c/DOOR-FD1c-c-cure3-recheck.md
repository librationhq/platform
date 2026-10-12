*Saved verbatim by the orchestrating hand from worker 4915's second SubagentHandback message (the re-check at 410cb41a0; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:30 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4915 re-check: FD1c cure round 3, tip `410cb41a0ea2aaf1a13679e42723b6dd20a88388` (delta over `138247d9d` only)

The four cures hold, I found nothing blocking, and the verdict is SAFE.

**How I ran it.** All drives and module runs used a fresh `git archive` export at `scratchpad/4915/tip3`, with the walled paths deleted unopened (3 of 3 absent). Settings: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4915`, one module per shell call. At the end:
- W is clean: `status --porcelain --ignored` gives 0 lines, HEAD unchanged.
- My container count is 0.
- My scratch holds no `__pycache__`.

Clock: 07:27 IST by `date`. Python here is 3.14; CI runs 3.12, so this is not the same oracle.

## Items

**1 · A1, owner failure.** `_ROW_LINEAGE_FAULTS` (`damper.py:936`) quarantines only `FD1C_LINEAGE_CONFLICT` and `FD1C_LINEAGE_STATE`. Any other non-WORLD failure in the lineage phase logs and hits the `break` at `:1023-1035`.

I drove it with `drivers/drv3.py` `test_owner3`, where the owner returns `None` only on the drain's call. Two queued rows were set up: q4 at the head, one row behind it.
- **Arrival 1:** `POST 303 True | delta 1 | q4 (quarantine, queued) (0, 1) | behind (0, 1)`.
- **Arrival 2:** identical.
- **Worker:** `A1 worker raised: FD1C_LINEAGE_POLICY`.
- **q4's receipt:** still "The report is currently queued."
- **Owner restored:** after the next arrival, `q4 (0, 0)` is linked and `behind (0, 0)`.
- **A contradicted row is still quarantined:** `POST 303 | delta 1 | q5 (quarantine, queued) (1, 0)`.

**Nothing stays claimed or locked.** I probed from a second connection inside the arriving submission's transaction, right after the `break`. `FOR UPDATE SKIP LOCKED` could claim both q4's overflow row and its attempt row: probe `(drained 0, 1, 1)`. The row's savepoint has already rolled back before the handler runs.

**Starvation is the designed trade, as driven.** While the owner fault lasts, every arrival stops its opportunistic drain at that head row. Rows behind it wait, and the worker raises on the same row. By reading the claim order, a higher-priority row could still drain ahead of it; I did not drive that. The arriving reports always land.

Sabotage, the break branch disabled: `test_an_owner_failure_leaves_the_queued_report_queued` went red, rc=1, `Ran 1 test in 17.216s` / `FAILED (failures=1)`, `1 != 0 : a report the owner could not associate was quarantined`.

**2 · A2, the log line.** The quarantine line now reads `quarantining a queued report on a receipt-lineage row fault (commits with the arriving submission): tenant=… channel=member_web overflow=… refusal=RuntimeError` (driven). The contradicted-row witness asserts the exact `logged.output` (`test_fd1c_native_gate.py:786-793`). The owner line is asserted exactly too (`:840-845`). Both carry only the tenant, the channel, the overflow id and the class.

**3 · A4, class cleanups.** Three cleanups are registered:
- `_restore` at `:117`;
- `db_util.stop_db` at `:121`, before `start_db`;
- `cls.conn.close` at `:131`, after the connect.

`tearDownClass` is gone. Cleanups run last-in first-out: connection, then container, then environment.

**The maker's deviation:** `stop_db` is registered before `start_db`, so a start that fails half-way is removed too. It is harmless when no container exists, and I accept it.

I ran the maker's driver copy once: `Ran 0 tests in 17.191s` / `FAILED (errors=1)` (the injected fault), `origin leaked: False | binding leaked: False`, `container after: none`, `connection closed: True`.

**4 · A5, the clock witness.** Its row now carries the binding's running metadata clock, with the expired clock as `issued_clock_id` only. I removed the `OR (a.state='ISSUED' AND c.clock_id=a.issued_clock_id)` clause on `sab3_clause`, and the witness went red: rc=1, `Ran 1 test in 18.904s` / `FAILED (failures=1)`, `1 != 0 : an attempt outlived its expired issued clock`. Its `finally` deletes both the row and the clock.

**Runs on the export:**

| module | rc | result |
|---|---|---|
| `test_fd1c_native_gate` | 0 | `Ran 16 tests in 50.179s` / `OK` |
| `test_damper` | 0 | `Ran 57 tests in 20.348s` / `OK` |
| `test_health_seam` | 0 | `Ran 31 tests in 17.044s` / `OK` |

**Disclosure.**
- `non_fictional_pii` over the 119 added lines found `[]`.
- Over the messages it found `['email']`: exactly 6 `<local>@anthropic.com`, the 6 `Co-Authored-By` trailers.
- Zero hits in the added lines for account paths, hostnames, URLs or credential shapes.

## BLOCKING

**None.**

## Advisory

- **A1. Each arrival during an owner fault re-runs the head row.** It runs `intake_report` on that row inside a savepoint that rolls back, then writes one ERROR line, every time. The cost is bounded by arrivals, and the log stays honest. Activation should name it with the owner outage alert. Optional cure: count repeats, or sample the log.
- **A2. Unchanged from my first report:** the overflow id still appears in both lines (my A3, accepted by the hand). Separately, `FD1C_LINEAGE_COUNT` now leaves the row queued rather than quarantining it. That is the conservative side, and I think it is correct.

## Could not verify

- CI's Python 3.12, the full oracle, and a real source owner (A1 was driven with a test patch only).
- A higher-priority row draining past a starved head (by reading only).
- The `test_access_matrix` record text, which is door 4916's lane.
- The gate stays red by design until founder item 13 and the ruling-194 re-binding.

SAFE
