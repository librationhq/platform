*Saved by the orchestrator from door 4701 (the as-of plan v5, round 5)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 5 of 5 in that transcript.*

## Basis

- **Tip judged.** `claude/r17-integration` at `fc7782e36257ec80994bf163e0258a5015ae37c5` (`git rev-parse`), read through my own detached worktree `…/scratchpad/4701/wt-fc7782e3`.
  - `git worktree add --detach` exited 0; I removed it at the end (`git worktree remove` exit 0, `git worktree list | grep -c wt-fc7782e3` → 0).
  - `git status --short --ignored` in it printed nothing before removal. Nothing was run from W2.
- **What moved.** `git diff --stat 8255e63d fc7782e3` shows two files: `ARCHITECTURE.md` (+14/−4) and `design/console/DESIGN.md` (1 line).
  - The plan does name `ARCHITECTURE.md`. Its `:484–489` is unchanged. Its `:1802` (§6.6's `recorded_at`) is now `:1812`: §6.6 opens at `:1809`, and the retention line has moved to `:1827` (`git grep` at `fc7782e3`) (A7).
- **Read whole:** PR-183 and PLAN-V5 (693 lines). The records checkout C is at `61a18f7f`.
- **Effort:** extra-high as my definition pins; the founder asked for high. I ran as defined.
- **My container.** `spine-intake-test-pg-4701`, port 6202, suite image, `-c max_connections=150`.
  - The corpus at `fc7782e3` came from my worktree: "applied 128 migrations … in 21.5s" (`r5_setup.out`).
  - v5's §1 text was extracted verbatim (lines 115–189, `01NN` → 0129) and applied, rc 0 (`u1_v5_draft.sql`, `r5_u1_apply.out`).
  - Removed with its volume (`r5_rm.out`, exit 0). `docker ps -a --filter name=spine-intake-test-pg-4701` prints nothing. I touched no other container.
- **Slip, disclosed.** My first drive failed on a place-name collision of my own making, before any measurement (`r5_drive_run1_failed.out`). The rerun is `r5_drive.out`.
- **Walls held.** No `cd`, no network, no `gh`, no walled path, nothing edited in any tree.

## 1. B1 is closed: by the design, and by my own drive

**Method.** Each shape took its snapshot (`SELECT 1`), a writer then committed a belief, and the read was asked at K, a clock taken after the commit. The read was v5 §3 guard 3, then statements 0–3. The reader was `spine_app`. Output is in `r5_drive.out`.

**Shapes that must be refused are refused:**

| Shape | psycopg attribute | Guarded read | Unguarded read | Answer would change without the guard |
|---|---|---|---|---|
| `living_candidate.py:467–468` (SQL `BEGIN`, `SET TRANSACTION … REPEATABLE READ, READ ONLY`) | `None` | `REFUSED 'READ COMMITTED'` | without the row | True |
| SERIALIZABLE through psycopg | — | refused | without the row | True |
| `SET LOCAL TRANSACTION ISOLATION LEVEL REPEATABLE READ` (`console/queue.py:350–351`) | `None` | refused | without the row | True |
| Autocommit with `default_transaction_isolation = 'repeatable read'` | — | refused | with the row | False |

- A client-side check such as `triage/handoff.py:1509` would admit the living-candidate shape; asking the server is the right choice.
- The autocommit-default case is wider than needed, exactly as v5 names it.

**READ COMMITTED answers, and the answer is final:**
- autocommit → answered with the row;
- psycopg's default transaction → answered with the row;
- a fresh re-ask equals both.

**No path under READ COMMITTED brings a snapshot older than the question to statement 3** (`CHANGED: False` in every case):
- a transaction that had already run statements;
- a read inside a `SAVEPOINT`;
- statement 3 on a server-side cursor;
- statement 3 on a `WITH HOLD` cursor.

**One construction does break finality: folding the read's statements into one database function marked STABLE.**
- Measured: a STABLE plpgsql function wrapping statements 0–3, with a writer committing during its run, answered `ANSWER 0`. The same call again answered `ANSWER 1`: CHANGED.
- A STABLE function reads under the calling query's snapshot. The same body marked VOLATILE answered `1` then `1`.
- v5's read issues its statements from Python, so it is not affected. `earliest_belief_in_flight` is itself STABLE but reads `pg_locks`, which is not under a snapshot.
- The rule belongs in the code (A2).

## 2. W8(c) and W8(d) as witnesses

**W8(c).**
- **First red:** `_fn()`'s FAIL, since W8 calls it first.
- **σ (delete the guard):** the snapshot reader answers without the row (measured, first three shapes), so `assertRaises(… "READ COMMITTED")` FAILs.
- **Why it cannot pass for the wrong reason:**
  - the writer has committed, so no lock is in flight and "not yet final" cannot fire;
  - K was read before statement 0, so "database clock" cannot fire;
  - the fixture sets the campus minimum, so "campus-wide" cannot fire.
  - Only the isolation refusal carries the checked words.
- **Positive control:** after `ROLLBACK`, a READ COMMITTED reader answers with the row (measured).

**W8(d).** The construction follows v5: K = clock + 1.5 s, and the proxy interposes after the first statement naming `clock_timestamp()` or `earliest_belief_in_flight`, then waits until the clock passes K + 0.1 s.
- It is deterministic. Plan order, 3/3: `REFUSED 'database clock'`, a PASS. Statements 0 and 1 swapped, 3/3: `ANSWER ()`, then the re-ask has the row, CHANGED, a FAIL. The interposed stamp was ≤ K in all six runs.
- It is honest about what it proves. v5's reason for differing from my C9 is right: a caller cannot pass statement 0's own clock as K.
- **The plan-order leg always passes through the "database clock" refusal, by construction.** Statement 0's clock precedes the interposed writer, and K lies ahead of it.
  - So W8(d) witnesses the order and nothing else. An answered K staying final is W8(a)'s job, and deleting the database-clock check is W2's.
  - That is correct, but W8(d)'s text should say so, so that nobody reads it as a finality witness (A3).
- **The proxy's clock poll must use its own connection.** My drive did. Polling on the proxied cursor would overwrite statement 0's or 1's pending result. v5 does not say which connection (A3).

**The unbuilt run.** v5 asks for "every W8 subtest as a FAIL", but `_fn()` runs first, so W8 FAILs once before any subtest. Either call `_fn()` inside each subtest or reword the done-condition (A4).

## 3. What v5 added beyond my report

- **`greatest(0, …)` in `belief_second` only widens.** Measured:
  - `1999-12-31 23:59:59Z` → 0 and `2000-01-01 00:00:00Z` → 0. Second 0 reads back as f = `2000-01-01`, so a pre-2000-clock writer refuses every K instead of vanishing.
  - `2068-01-19 03:14:07Z` → 2147483647 and `…:08Z` → `22003`. The overflow stays loud.
- **The guard placed before the session and card guards:** sound. It reads one setting and no row. W4(b)'s reasoning is untouched, because a READ COMMITTED reader passes the guard.
- **The two digest lines (§10) are true in substance, but each says one thing more than I measured** (A5).
  - "Our database is set so this cannot happen today." I measured `max_prepared_transactions = 0` on the tests' image only. The deployed database is unmeasured.
  - "Only refused for a moment." The refusal lasts as long as the other campus's writer stays open, and nothing bounds that today (E-26).
  - Both say "questions about 'now'". The refusal covers every moment since that writer's start second.

## 4. A1–A10: all applied as I stated them

| Item | Applied as | Note |
|---|---|---|
| A1 | Re-anchored at `8255e63d`: `test_migrations.py:1731`/`:1737`, 106/64; `fold.py:243`/`:249–250`; `worker.py:665`/`:1087`; journey 1 `:298–305`, `:494` | `ARCHITECTURE.md:1802` has moved to `:1812` at `fc7782e3` |
| A2 | Bypass door, drafted register entry and revert path in U1-B's done | |
| A3 | W8(d) | |
| A4 | Measured costs in §1, §4, §9 | |
| A5 | Collision behaviour in the code comment, including `pg_locks.database` | |
| A6 | `NotYetFinal(ValueError)` for the first caller; the as-recorded route's 500 path shown | |
| A7 | The prepared-transaction line | Wording caveat in §3 above |
| A8 | The grain and the pre-2000 clock | |
| A9 | The own-writer refusal in the docstring | |
| A10 | Scope lines | Wording caveat in §3 above |

**Scanner check.** In memory, over the `fc7782e3` corpus plus v5's text, with no file added to any tree (`r5_scanners.out`): `test_migrations`' corpus class reports `ran 10, failures 1`. The one failure is the ALWAYS anchor, `107 != 106`. `_WEAKENING` finds nothing. The declared-ALWAYS parser reads the new pair.

## 5. What v5 carries that fails a law instrument — also in v4, and missed by my round 4

- The tree's person-data scanner (`packages/spine/pii.py:55–67`) counts a bare ten-digit run starting 2–9 as a telephone number, under the founder's Q-39 ruling ("a bare run starting 2-9 that is not a phone still over-refuses, fail-safe, as ruled").
- `test_fictional_register.py:883–895`'s `test_every_telephone_number_is_in_the_fictional_register` applies it to every tracked file, and so does the `pii-lint` row.
- v5's migration text carries `4294967295` twice — in `earliest_belief_in_flight`'s `& 4294967295` and in the grain comment.
  - Measured with the tree's own patterns (`r5_pii.out`): `PHONE hits: [b'4294967295', b'4294967295'] | not allowed: [both]`.
  - `git grep 4294967295` at `fc7782e3` (walls excluded) finds no precedent or recorded exemption.
- W6's poll in §5 writes the same literal. So U1-W's test file would trip the scanner too, and U1-W's module-scoped done-condition would not show it.
- This is a gate collision, caught loudly by the full oracle; it is neither a behaviour nor a security finding. v4 carried `& 4294967295` too, and my round-4 report did not catch it (A1).

## BLOCKING

**None.**

## Advisory

- **A1. Remove the phone-shaped literal from both makers' texts before U1-W is written.**
  - Write the mask without a decimal run: `x'ffffffff'::bigint`, or `((1::bigint << 32) - 1)`. Do this in `earliest_belief_in_flight`, W6's poll and W8(a)'s poll.
  - Drop the number from the grain comment; "about year 2136" is enough.
  - Name `test_fictional_register` and the `pii-lint` row among the instruments. Add `test_fictional_register` to U1-W's and U1-B's green runs.
- **A2. Say in the code and the docstring that the read's statements must stay separate top-level statements, never folded into one STABLE or IMMUTABLE database function.**
  - Measured: folded into a STABLE function under READ COMMITTED, the read answered 0 and then 1. VOLATILE did not change.
  - The isolation guard cannot see this case.
- **A3. W8(d): two precisions.**
  - Its plan-order leg passes by the database-clock refusal, by construction, so it witnesses the order and nothing more.
  - The proxy's clock poll runs on its own connection, never on the proxied cursor.
- **A4. W8's unbuilt run.** `_fn()` FAILs once before any subtest. Either call `_fn()` inside each subtest or change the done-condition from "every W8 subtest as a FAIL".
- **A5. The two digest lines, as measured.**
  - Line 1: "…the database our tests run on is set so this cannot happen; the deployed one is checked at Gate A."
  - Line 2: replace "only refused for a moment" with "refused while that change is still being written, which nothing yet limits in time."
  - Both: "questions about any moment since that change began", not "about 'now'".
- **A6. The autocommit `default_transaction_isolation = 'repeatable read'` refusal.** v5 names it as wider than needed; my drive confirms the unguarded answer there would have been final. Keep it named as a deliberate over-refusal.
- **A7. Re-read `ARCHITECTURE.md:1802` as `:1812` at `fc7782e3`.** The line is §6.6's `recorded_at`.

## On the orchestrator's decisions

- **PR-183 (the door's cure exactly; A1–A10 adopted; E-30 out): agree.**
  - The cure is measured to refuse every non-READ-COMMITTED shape the tree uses, and to have been load-bearing: without it the answer changes.
  - E-30 remains outside: v5 never reads `spine.events`.
- **The guard's placement (v5's first recommendation, as specified): agree.**
- **"Anchors stated as +1 over the value at integration": agree.** Only the ALWAYS anchor moves (measured).

## Could not verify

- Nothing of the unit itself was run; every witness's first red is still a prediction.
- Commit visibility before lock release is still measured sequentially only.
- The deployed database's `max_prepared_transactions`, RDS, and CI apply times.
- The collision and prepared-transaction measurements were not repeated this round; they are round 4's.

## Closure

- B1 is closed by one server-side isolation guard. It refuses the living-candidate, SERIALIZABLE, `SET LOCAL TRANSACTION` and autocommit-default shapes, and it lets READ COMMITTED answer finally — including after earlier statements, inside a SAVEPOINT, and on server-side and WITH HOLD cursors.
- W8(c) bites under its sabotage, and W8(d) is deterministic in both directions.
- `greatest(0, …)` only widens.
- No behaviour or security finding remains.
- One gate collision must be fixed before the witness maker writes: the phone-shaped mask literal, carried since v4 (A1). Six further advisories follow.

SAFE
