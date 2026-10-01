*Saved by the orchestrator from door 4803's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4803 — RE-CHECK of FD-1's PLAN-ERRATA-1 (investigator 4790)

## Basis
- **Who I am.** DOOR 4803, the plan door that signed FD-1's plan SAFE for building with eighteen advisories. I wrote no part of the plan, the errata, any witness or build, or any neighbour's branch.
- **Effort.** I ran as Claude Opus 5.5 at the effort my definition pins. The coordinator says that is extra-high; the founder asked for high. Nothing I can run reads the setting.
- **Clock** (`date`, local IST): 07:35:45 to 07:45:59 IST, Thursday 1 October 2026 (02:05:45–02:15:59 UTC).
- **What was judged.** C `exchange/session-prepared-2026-09-25/investigations/fd1-front-door-PLAN-ERRATA-1.md`:
  - 460 lines by `wc -l` (the coordinator said 458), 44,875 bytes, sha256 `ac769cdb524a51c5…`;
  - **untracked** in C at `41d84ca7` (`git status` prints `??`), so this verdict covers those bytes only.
- **What it was judged against.**
  - My first report.
  - `main` `e1273607`, which W2's `origin/main` still names. FD-1's paths are byte-identical to `85434a0e`: `git diff --stat` printed nothing over the intake package, `test_damper.py`, `test_tenancy_guard.py`, `db_util.py`, `web/index.html`, `SafetyLine.tsx`, `ReportPage.tsx` and `tools/archmap.py`.
- **What I ran** (worker 4803; container `spine-intake-test-pg-4803`, one container, used sequentially):
  - a probe tree built by `git archive` of `e1273607` (`packages db tools evals`, 128 migrations), carrying my first run's probe damper (the plan's rule; `PROBE_RULE`; the σ (3, 2, 3));
  - my own E-13 drive, my own E-14 EXPLAIN script, E-15's edit applied in the probe copy, and `test_tenancy_guard`.
- **No new worktree this time.** I read bytes with `git show` and `git grep` in W2.

## (1) A1–A18 against the errata

| Finding | Errata | Verdict |
|---|---|---|
| A1 (W6's regex) | E-14, E-23 D3 | **Cured.** On the planned statement the regex finds no Sort node. It does match a real Sort node in plain EXPLAIN. Two σ annotations are wrong (R-A1). |
| A2 (the mark's place, axe) | E-3, E-11 steps 3 and 4–5 | **Cured.** |
| A3 (σ (3, 2, 3) passed the witnesses) | E-5, E-13 | **Cured, measured** (see (3)). |
| A4 (W3b green at main) | E-12, E-21(1) | **Cured.** |
| A5 (paths, false comments, the map) | E-9 | **Cured.** Two dated `app.py` corrections, damper notes (a)–(c), and the map regenerated at both tips. |
| A6 (F2 (c)) | E-19 B-2 | **Partly cured.** The loop-index form is rightly named refuted. The per-process toggle is falsely named refuted (**B1**). |
| A7 ((b)'s cost understated) | E-5, E-8, E-19 B-2 (2) | **Cured.** Re-driven at bound 2 s on `member_web`: window 9 under the rule against window 5 at main. |
| A8 (pair landed; no landing before answers) | E-19 B-1, E-21(4) | **Cured.** |
| A9 (D5's interval) | E-15, E-23 D5 | **Cured, measured** (see (6)). |
| A10 (what a person sees) | E-2, E-8 | **Cured.** |
| A11 (role and aria-label) | E-11 assertion 3 | **Cured.** |
| A12 (omitted instruments) | E-9 table, E-10 | **Cured.** |
| A13 (FD-2) | E-6, E-10, E-16, E-17 | **Cured.** |
| A14 (the accessibility matrix exists) | E-9 table, E-22 | **Cured.** |
| A15 (PS columns) | E-20 | **Cured**; one cell is imprecise (R-A3). |
| A16 (FD-3, OV-4) | E-7 | **Cured.** The citations check out at `e1273607`: `damper.py:1198-1200` "That branch keeps the row's account (0101) and nothing more"; `quarantine.readmitted` seals `report_id` at :1379. |
| A17 (cite by name) | E-9's note | **Cured.** |
| A18 (design-door inputs) | E-18, E-23 D13 | **Cured.** |

Facts newly cited in the errata, each checked at `e1273607`:
- 0128 has `provider_ref` (:64).
- `test_two_drainers_never_double_land_door_f3` exists (`test_damper.py:537`).
- 0010 drops 0008's index (`DROP INDEX spine.intake_overflow_claim`, :99).
- The adapters errata's :73 reads "U5 already lands after the stack".
- `test_member_surface_floor` requires both "911" and "555-0199" (:188, :191).

## (2) The four additions
1. **W6 is read on plain `EXPLAIN` and also forbids `Incremental Sort`: right.**
   - Measured on the one-statement 09-02 form. Plain EXPLAIN prints `->  Sort  (cost=8.32..8.33 rows=1 width=241)`, which the regex matches.
   - With `COSTS OFF` the line is `->  Sort` and the regex is blind (`regex_sort=False`).
   - `Sort\s+\(` cannot see `->  Incremental Sort  (`, so the extra assertion is a strict widening.
   - This sharpens my A1 cure, which assumed the incumbent cost-on `_plan` form. It changes nothing I signed.
2. **W4's FIFO assertion is weak at bound 4 s, so the bound equals the window: right.**
   - At bound 2 s I re-drove the σ: N lands in window 1 with **21** older rows still queued.
   - The 1-row margin at 4 s follows from the arithmetic (20 rows drain per tick).
   - W4b catches the σ outright.
3. **FD-1 also meets `test_tenancy_guard`: right, and an omission of mine.**
   - `intake_overflow` is FORCE-RLS'd (`0004:140`), and `_tenant_tables()` returns True for it.
   - The guard ran green over my probe damper: "Ran 11 tests in 21.328s OK".
4. **W6 must not be asserted on the flooded channel: right.**
   - On `main`'s schema the planner served one head from `intake_overflow_age`; on OV-1's it used the claim index three times.
   - The choice depends on the planner, which is not a defect.

## (3) E-13 re-driven
My own drive `<S>/4803/drive_e13.py`, on `member_web` through `damper.submit_report`, with the window and the bound both patched to 2 s (`create=True`), real `sleep(2.4)` and `worker.drain_tick`:

| Witness | Rule | Window claimed | Older rows left | W4's three assertions | W4b's assertion |
|---|---|---|---|---|---|
| W4 | main | none of 12 | — | assertion 1 FAILs (first red) | — |
| W4 | the plan's rule | 3 | 0 | all green | — |
| W4 | σ (3, 2, 3) | 1 | **21** | FIFO **FAILs** | — |
| W4b | main | 5 | — | — | green |
| W4b | the plan's rule | 9 | — | — | green, 3 windows of margin |
| W4b | σ (3, 2, 3) | **none of 12** | — | — | **FAILs** |

- Elapsed: W4 at main 37.5 s; W4 under the rule 8.3 s; W4b at main 14.3 s; W4b under the rule 25.2 s.
- The case the investigator did not measure (σ on W4b at 2 s) is now measured: the emergency report is never claimed.

## (4) E-14's W6 run as named
Plain `"EXPLAIN " + sql`, the web channel, 2,000 and 20,000 SMS rows at `now() - 2 hours`, all-tripwire and mixed priorities, ANALYZE.
- **The planned statement**, on `main`'s schema and on OV-1's 0129 (`985fec62`, `cmp` equal to my saved copy):
  - 8 of 8 cases: no Seq Scan, no Sort node, no Incremental Sort;
  - `using intake_overflow_claim_by_channel` 3 times, `intake_overflow_age` absent;
  - W6 green.
- **The drifted-literal σ** keeps 3 claim-index uses (a prefix scan with a Sort per head). Only assertion 3 (no Sort node) catches it, not assertion 4 as E-14 says.
- **The age-form σ** (my form) gives 1 claim-index use and a Sort node, not the age index. It is caught by assertions 3 and 4, not by 5.
- So W6 refuses both σ, but by other assertions than E-14 names (R-A1).

## (5) E-19's text for the founder
- **B-1: SR-13 holds.**
  - (A), (B) and (C) each carry a cost; (B) is named the ambitious road; (A) is first and (B) second.
  - "The pair has since landed" is true.
  - "Built now, landed only after B-1 and B-2 are answered" matches ruling 20.
  - (B)'s cost names no person (R-A5).
- **B-2 (1) and (2): costs stated honestly.**
  - (1) is the ambitious road and is recommended first; (2) is second.
  - The figures are right: window 9 against 5; about 30 minutes after a 30-minute flood at twice the cap (the arithmetic holds); LEP; re-admission.
  - The stored per-channel turn is sound under the advisory key that every product drainer holds. Its home in `intake_meta` has a canon question (R-A4).
- **B-2's "Named only, each refuted" is false for the per-process toggle (B1).**
  - The loop-index form is refuted. The toggle is not: I measured it protecting both lanes in one process (window 3 and window 5).
  - E-19 itself uses that same measurement ("Measured with door 4803's in-memory stand-in … window 3 … window 5") as the evidence for (1).
  - The text also omits the toggle's material property for his choice: it needs no migration and could ship with FD-1 in lane M. Under (1), (2)'s cost stands until a lane-S unit lands.

## (6) E-21's cut
- **The witness maker's done-lines are true at `main`:**
  - W1 and W3 red (my first run's P2 and P7);
  - W3b green;
  - W4 red with "0 of 12" (re-driven above);
  - W4b green (window 5);
  - W6 red at the None check.
- **The incumbent edit (E-15), applied in the probe copy:**
  - under the rule: "Ran 1 test … OK";
  - with the σ (`enqueued_at` dropped from `_CLAIM_SQL`): FAIL, "'EARLIER' not found in 'The LATER queued report.'";
  - at bound 1: refused by its own guard, "1 not greater than or equal to 2".
- **The builder's list now includes** `test_member_surface_floor` and `test_tenancy_guard` (both green under my probes) and the map at both tips.
- **"Not landed before B-1 and B-2"** is stated in E-21(4) and in E-19.
- **The witness maker and the builder can build asking nothing,** with R-A1 and R-A2 applied. Neither changes what is built.

## (7) E-20's PS rows
- The header matches the register's columns exactly.
- Each row names where the value is read, who set it and when, and what would change it.
- The `brought?` cell says "Batch B-3, asked when he is back". The register's sense calls for "no — reserved as Batch B-3" (R-A3).
- C's register now ends at PS-15, so these become PS-16 and PS-17 when the records unit numbers them.

## What a person sees
Unchanged from E-8, which I checked against my measurements. Under the build default, the emergency report's card waits under a long normal flood (window 9 against 5, scaled). Under σ (3, 2, 3) it waits forever, and W4b now refuses that.

## BLOCKING
**B1. E-19's B-2 text tells the founder that the per-process toggle is "refuted". It is not, and its no-migration property is left out.**
- **The text.** The "Named only, each refuted" list includes "an in-memory per-process toggle (protects both lanes in one process, but is not durable, separate per process, and reset by every restart; not designed)".
- **What was measured.** My first run measured it protecting both lanes in one process: the starved ordinary report in window 3, the emergency report in window 5, today's timing.
- **The contradiction.** E-19's option (1) cites that very measurement as its evidence.
- **What its limits actually are.**
  - Separate per process: each process still alternates its own claims, so the share holds overall.
  - A restart repeats one turn — the same property E-19 praises in the stored form ("A lost write only repeats a turn").
  - Its real limit is that it degenerates to one arm wherever a process serves a single claim before restarting.
- **What is missing.** The toggle needs no migration and could ship with FD-1 in lane M, whereas (1)'s share waits for a lane-S unit with (2)'s cost in force until then.
- **Why this blocks.** The text goes to the founder, and to his record, to decide his fork (ruling 188, SR-13: every option as offered, with its cost). It turns a door's measured result into a refutation — the class `THE_HANDOFF.md` §8.8 E-5 records as a refused landing.
- **Cure.** Take the toggle out of "each refuted". Either offer it as an option, or state truthfully that the hand sets it aside, why, its measured result, its real limits, and that it needs no migration.
- **Scope.** This finding touches only E-19's B-2 text. Every build-facing erratum (E-1 to E-18 and E-20 to E-23) is sound to brief from, with the advisories below. A re-check of that one line is all I would need.

## Advisory
- **A1. E-14's σ annotations and E-9(b)'s pin are mis-stated.**
  - The drifted-literal σ keeps three claim-index uses. It is caught by assertion 3 (no Sort node), not by 4.
  - My age-form σ is caught by 3 and 4, not by 5.
  - E-9(b)'s "pinned by W6's index count" should read "pinned by W6's no-Sort-node assertion".
  - Cure: correct the two σ lines and E-9(b), so the builder's "each σ red" report names the assertion that actually reddens.
- **A2. W4, W4b and W6 must each start from an empty queue and an empty admission window.**
  - Clear them as `DamperTest.setUp` does, or sleep one window.
  - W4 ends mid-window. W4b's fill (20 admitted) and its window-9 derivation assume a clean start. My drive slept one window before each run.
- **A3. E-20's `brought?` cell should read "no — reserved as Batch B-3".** The records unit numbers the rows after PS-15.
- **A4. B-2 (1)'s "one row per campus channel in `intake_meta`" meets canon §5.0(3).**
  - Canon limits the sequestered intake store to "used for verification and de-dup only". A claim turn is neither.
  - Cure: the share unit's plan weighs `spine` against `intake_meta`. The founder's text need not name a schema.
- **A5. B-1 (B)'s cost names only engineering.** Add the people line: under (B), no texter gains from D-09 before U5 either.
- **A6. Write `_CLAIM_OVERDUE_SQL` as one implicitly concatenated literal,** as `_CLAIM_SQL` is.
  - `test_tenancy_guard` reads each string literal on its own. My probe shows a `+`-assembled piece without its own tenant predicate is flagged.
  - The single literal is also what W6's EXPLAIN of the constant reads.

## Could not verify
- Whether the investigator's own drives (`<S>/4790/drive_err1*.out`) say what E-13 and E-5 quote. I did not read them; I re-drove instead.
- The stored per-channel turn: it is not built and not driven.
- The toggle with several concurrent processes.
- Everything still listed as not established in E-22: a real browser's paint at the swap, the screen reader at the swap, finished rows under OV-1, and Twilio's retries.
- The errata is untracked in C, so a later edit before it is committed would not be covered by this verdict.

## Closure
- The container is gone: `docker ps -a --filter name=spine-intake-test-pg-4803` → 0. Its last user, `test_tenancy_guard`, removed it with its volume.
- No worktree of mine: `git worktree list | grep -c /4803/` → 0.
- The primary worktree is clean (0 porcelain lines).
- No process of mine is running. The harness refused nothing.
- I wrote only under `<S>/4803/`: `tree2/`, `drive_e13.py`, `explain_e14.py`, and the `e13_*.out`, `e14_*.out`, `e15_*.out` and `tenancy_probe.out` outputs.

REFUSED
