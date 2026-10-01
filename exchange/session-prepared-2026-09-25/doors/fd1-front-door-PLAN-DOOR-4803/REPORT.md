*Saved by the orchestrator from door 4803's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4803: the plan door on FD-1, the front door (investigator 4790's plan; ruling 3 of 2026-09-02; ruling 186)

## Basis
- **Who I am.** DOOR 4803, charged as a PLAN door. My worker id is 4803 and my container was `spine-intake-test-pg-4803` on port 10304. I ran as Claude Opus 5.5 at the effort my definition pins. The brief says that is extra-high; the founder asked for high. Nothing I can run reads the setting.
- **Independence.** I wrote no part of the plan, its brief, any witness or build, or any neighbour's branch. I have not judged my own work.
- **The plan judged.** C `exchange/session-prepared-2026-09-25/investigations/fd1-front-door-PLAN-INV-4790/PLAN.md`: 435 lines, 43,857 bytes, sha256 `feecb9ccceb103b5…`, last committed in C at `7f34d82b`. The unit brief says "433 lines with the hand's header"; it is 433 lines plus the 2-line header.
- **Tips.**
  - I judged against `main` `85434a0e` in my own detached worktree.
  - While I ran, W2's `origin/main` moved to `e1273607` ("land: the reporter ride-back pair … migration 0128", committed 03:52:54 +0530). I checked that FD-1's paths did not change between the two (below).
  - C was at `7ade9f17` when I started and at `6b00f4e6` when I finished.
  - Neighbours read with `git show`/`git diff` in W2:
    - OV-1 builder `claude/ov1-never-deleted-build-4787`, now at `985fec62` (the plan read `8bf8c4cf`);
    - MB-1 builder `c9d9b1cc` and witnesses `604cfc7d`;
    - EM-2 builder `3d383b9d`;
    - PII-1 builder `954e5804`.
- **What I read whole:**
  - the standing door brief r17, my unit brief, the investigator's brief and the plan;
  - `exchange/TESTING_DOCTRINE.md`;
  - `exchange/THE_HANDOFF.md` §8 including the 8.8 index;
  - rulings 3 of 09-02 with the program's scrub notes, 186 and batches 17–18, 72, 132, 147, and 69 (SR-5);
  - PR-180 and `QUESTIONS-RESERVED-2026-10-01.md` Batch B;
  - every product and test span the plan cites.
- **What I read in part only:** STANDING_AUTHORITY (rules 20, 28, 36–38), CHECKER_CHANGES (header and entries 1–3), MB-1 PLAN-V2 (the cited lines), and the adapters' plans (the cited steps). I did not read THE_HANDOFF §2, §3 or §4.7 whole.
- **What I ran**, all under `<S>/4803/`, outside every worktree:
  - a web probe copy (`git archive` of `web/`, with `node_modules` copied after both `package-lock.json` sha256 matched `b30a7670…`);
  - a python probe tree (`git archive` of `packages db tools evals`) carrying the plan's rule and variants;
  - my own flood drive, EXPLAIN scripts and vitest probes;
  - incumbent tests and the partition.
- **Clock** (`date`, local IST): 03:41:13 to 04:26:08 IST, Thursday 1 October 2026 (22:11:13–22:56:08 UTC, 30 September).
- **Two slips of mine, disclosed:**
  - One command ran `cd <probe>/web && npx vitest …`, a `cd` in a chain. It ran in my probe copy and I did not repeat it.
  - One `python3 -c` imported the primary worktree's package, because the cwd sat on `sys.path`. It built my container from that checkout's 125 migrations. I rebuilt at once with `-P` from my tree's 127. `-B` was set; `git status --porcelain` of that worktree afterwards printed 0 lines.

## Charge 1: D-03 against the bytes and the browser
- **The bytes.**
  - `web/index.html:8-11` is an empty `#root` plus one module script.
  - `SafetyLine.tsx:8-17` matches the plan's quote.
  - The React source lines (`react-dom-client.development.js:12456-12463`, `:13898-13914`) set flag 1024 and `root.textContent = ""`, as the plan read.
- **Running it** (jsdom under vitest, the production router, the plan's block placed inside `#root`):
  - Before the mount: 2 children.
  - **After React's first commit (`flushSync`): 0 headers and an empty `#root`.**
  - Settled: "headers 1 notes 1 draft false".
  - The σ with the block outside `#root`: "P5 headers 2".
  - So "never a second line" is measured TRUE. But the first commit renders *nothing*; the router's header arrives on a later commit. The plan's "clears `#root` and renders its own `<header>`" is not what the first commit does (A10).
- **`?raw` is settled.** `import html from '../index.html?raw'` loads under vitest ("P1 raw length 326"). A test file carrying it typechecks under `tsc -b` (exit 0) with `/// <reference types="vite/client" />`.
- **W1's comparison.** Whitespace-normalised text is equal ("Emergency? Call 911 now, or Campus Safety at 555-0199 (demo). This page never waits on AI for an emergency. Is this an emergency?").
  - The href lists differ at main (static `["tel:911","tel:555-0199","/emergency-help"]` against scripted `["/emergency-help"]`).
  - They are equal under my simulation of the planned `SafetyLine`.
  - The comparison is sound for words and link targets and blind to role and aria-label drift (A11).
- **Person-data guards.** Over the simulated `SafetyLine.tsx` and `index.html`: `PHONE` 0 hits, `EMAIL` 0, `non_fictional_pii` `[]`.
  - `DIALLING_URI` (`pii.py:75`, which the plan did not mention) matches 2 in each file. It is used only by `addresses_a_person`, not by the tree scan or `check_landing`.
  - PII-1's added branch is `\+\d{8,15}(?!\d)`, so it needs a `+`. The plan's conclusion holds.
- **Accessibility.**
  - axe over the plan's static body reports **one violation, `region`**, on `<p><small>DRAFT, not locked</small></p>`. The same mark inside the `<header>`, or in a `<footer>`, gives `[]` (A2).
  - A person who focused the static 911 link loses focus to BODY at the swap (A10).
  - The screen-reader announcement at the swap is a human run, as the plan says.
- **The elevation at submit.** W3 is red at main, as the plan predicts ("Unable to find an accessible element with the role "region" and name "If someone may be in danger""). W3b is **green** at main (A4).
  - Under my simulated build, all 11 product vitest files pass (370 tests; `a11y.test.tsx` 29), `tsc -b` exits 0, `vite build` exits 0, and `grep -c 'href="tel:911"' dist/index.html` gives 1.
  - W3b's σ reddens W3b, and also the incumbent "allows a report to finish while posture remains pending".
- **What a person without scripts gets.** The built page links the stylesheet: `<link rel="stylesheet" crossorigin href="/assets/index-Ddrg0xJx.css">`. The plan's "unstyled" is false for the page `mount_console` serves (A10).
- **The named gap and the optional sentence.** The plan names the gap (no form without scripts). The optional sentence is a new composed sentence, so under SR-5 (ruling 69) it goes to him as words. It is not rendered, which is right.

## Charge 2: D-04 against the law and the data
- **The rule and the statement.**
  - `_CLAIM_SQL` sits at `damper.py:518-525` and stays byte-identical.
  - Under the plan's rule, `test_damper`, `test_drain_worker`, `test_console_quarantine` and `test_sms_help` (with D5's edit applied): "Ran 100 tests in 110.535s OK".
  - This includes `test_claim_order_matches_the_law` and `test_drain_claim_is_indexed_at_flood_scale`. Neither covers `_CLAIM_OVERDUE_SQL`'s three literals; W6 must (A1, A3).
- **The EXPLAIN re-driven on `main`'s schema** (20,000 overdue SMS rows and one overdue web row, ANALYZE, web channel):
  - three "Index Scan using intake_overflow_claim_by_channel", each with four Index Conds;
  - Merge Append, no Seq Scan, no Sort node;
  - top "Buffers: shared hit=14", "Execution Time: 0.064 ms".
  - **The plan's W6 regex `(?m)^\s*(->\s+)?Sort\s` matches `Sort Key: intake_overflow_1.enqueued_at`** (A1). It does so in all 4 web-channel cases of W6's own construction (2,000 and 20,000 rows, both priority mixes).
- **The flooded channel itself** (Book V's shape: 20,000 tripwire rows and one normal row). After ANALYZE: the claim index for lanes 2 and 3 and the age index for the tripwire lane; 71 buffers, 0.148 ms. There is no row-removal blow-up.
- **After OV-1.** With 0129 as it stands on `985fec62` applied, the statement is served by the partial claim index three times in all 8 cases (both channels, both sizes, both mixes), 47–53 buffers after ANALYZE. This is measured with active rows only.
- **One claimer.** `_drain_locked` (`:929-1021`) serves `drain_overflow`, the arrival drain (`:801-807`), the beat (`worker.py:171-173`) and `readmit_quarantined` (through `submit_report`).
  - The only other claimer is `sweep_unchanneled` (`:1086-1088`). It claims `source_channel IS NULL` rows only, a set disjoint from `_CLAIM_SQL`'s.
  - Drainers of one channel serialise on the same advisory key (`:783-785` wait; `worker.py:164-168` try). The SKIP LOCKED race the plan names therefore cannot happen between the product's own drainers.
  - A starved row is guaranteed a claim at the next claim unless it is locked by a non-drainer; none exists.
- **The `not_before` arm and the clock.** The `not_before` arm is a Filter in each head; it is correct because the bound (600 s) exceeds the burst window (60 s). The clock is the database's `now()` on both sides (ruling 132).
- **F2 (c), the stateless form — measured.** The beat drains with `limit=1`, so every beat claim is loop index 0.

  | Rule driven | Tripwire flood: first window N (normal) is claimed | Normal flood: window G (tripwire) is claimed |
  |---|---|---|
  | main | none of 12 | 5 |
  | the plan's rule (b) | 3 | 9 |
  | 09-02 scrub, (a) | none of 12 | not driven |
  | loop index as the brief words it (even = the law) | none of 12 | not driven |
  | loop index reversed (even = overdue) | 3 | 9 |
  | per-process toggle (my probe, not a design) | 3 | 5 |

  - **The loop-index form is not sound.** It is today's order or (b), depending on parity.
  - **A per-process toggle** (a module-level flag flipped on every claim, which persists across calls) gave both 3 and 5 in one process (A6).

## Charge 3: Book V's drive as W4
- **My own drive** (`<S>/4803/drive4803.py`). Window patched to 2 s, bound 4 s, real `sleep(2.4)`, the real `submit_report` and `worker.drain_tick`.
  - main: "first_claimed=None", queue 21→241 over 12 windows, 31.9 s in the loop.
  - The plan's rule: window 3, 7.8 s.
  - Both reproduce the plan's figures.
- **`create=True` checked on main's module.** Without it, `AttributeError`. With it, the value is 4 inside the patch and absent after exit.
- **`assertLessEqual(first_claimed, 4)` derived.** The 40 older rows drain at 20 per window, so N is claimed in window 3; this is sound as a ceiling. It sets no floor, and my σ passes it (A3).
- **The partition** (imported, `main()` not run). At both `85434a0e` and `e1273607`:
  - `test_front_door` → shard 4, sizes [26, 26, 26, 26, 25, 25], `check_complete` `[]`, 96 of 153 modules move;
  - `test_sms_replay` alone → shard 6, 28 move;
  - both together → `test_front_door` 4 and `test_sms_replay` **1**.
- **The two incumbent σ claims, run:**
  - Bound 0: `test_overflow_orders_tripwire_and_lep_first` FAILs "Lists differ: ['normal', 'lep_low_confidence', 'tripwire_lexicon'] != ['tripwire_lexicon', 'lep_low_confidence', 'normal']". The plan's claim is true.
  - The plan's rule with `'1 hour'` and the σ (`enqueued_at` dropped from `_CLAIM_SQL`): OK, so the σ survives.
  - With `'1 minute'`: OK without the σ, and FAIL with it ("'EARLIER' not found in 'The LATER queued report.'"). D5's reasoning is true (A9).

## Charge 4: D-09 (FD-2) design
- **The table.** Its shape follows 0011's `content_keys` (`0011:78-99`). `spine_app` reaches it through `0116:77-78`.
  - `test_rls_probe`'s `FILL` covers uuid, text and timestamptz, so the probe is generic as claimed.
  - `test_tenant_coherence`'s FK pins are untouched because the table has no FK.
  - The anchors are 84 at `test_access_matrix` and 63 at `test_migrations` on `main`; the plan rightly says N is taken at the base.
- **Lock order.** Waits on the receipt key happen only at the INSERT, before `submit_report`'s advisory lock (`:783-785`).
  - No holder of that advisory lock waits on a receipt row. The sweep deletes only expired rows. I found no cycle.
  - psycopg nests `submit_report`'s `conn.transaction()` as a savepoint without any code change.
- **Consumers the plan misses (A13):**
  - `_sms_consent` is not "one caller": it has 11 direct test calls in three modules;
  - "the same `SmsInboundOut`" contradicts "elevation read live";
  - U5's plan (v2 §1.3 step 5) builds `SmsInboundIn(from_number=From, body=Body)` with no `MessageSid`, so FD-2's dedupe is inert on the real route until U5 is amended;
  - an expired but not yet swept receipt still answers "replay";
  - the shard depends on the base.
- **What stays as today, and the residual.** Both are named correctly. The residual is `PLAN-V2.md:356`.

## Charge 5: D-06 (FD-3) and OV-4
- **Deferring D-06 is sound.**
  - `PLAN-V2.md:62` (today's "you can ask about this report with that reference; no route accepts that") and `:522` (MB-1's W1 asserts "no 'you can ask about this report'");
  - `:247` "The queued banner is unchanged: a queued report has no report and no receipt.";
  - `:365`;
  - W1b is in `604cfc7d` ("W1b: a queued deflection has no receipt, so no link and no mark").
  - On `main` the drain DELETEs the row (`:979-982`) and nothing sets `drained_at`.
- **A gap for FD-3's plan.** A re-admitted dead letter re-enters as a *new* queue row (A16).
- **OV-4.**
  - `0127:1899` is still the latest `subject_kind` CHECK at `e1273607` (0128 does not touch it), and `paging.py:86` is `sweep_pages`.
  - The "no sustain" reasoning is sound as a reading of canon's "sustained age past the seed" (`ARCHITECTURE.md` §5.0(4)). Flapping belongs to the episode rule, which the plan names.

## Charge 6: the collision with ruling 186 (F1). Judged, not resolved.
- **(1) D-09 needs a migration: true in substance.** No column stores an *inbound* carrier id. 0069's `provider_ref` is the outbound DLR reference, so "no column anywhere" is slightly too broad. `extra="forbid"` is the DTO's first red, not the reason a migration is needed.
- **(2) D-06 waits on two unlanded units: true.** `main` ends at 0127 (and at `e1273607`, 0128). `packages` has no `receipt_door` and no `/r/{` route.
- **(3) #318 was cut before the plan: true.** C `DOCKET-2026-09-26.md:1111` puts the cut at 21:33:21Z; the plan came in at 22:03:16Z (:1122). **Since then the pair has LANDED** (`origin/main` `e1273607`), so "landed before the pair" is out of reach for every option (A8).
- **SR-13's shape.**
  - The plan's (C) states no cost; the hand's B-1 text supplies one.
  - (B) is named as the ambitious road, in both texts.
  - (A)'s "a texter gains nothing from D-09 before U5" is true: only the unauthenticated JSON sandbox route exists today.

## Charge 7: witnesses, instruments, forks, makers
- **Every cited helper and line exists:**
  - `console/Ledger.test.tsx:15-21`, `a11y.test.tsx:48-55`, `test_drain_worker.py:79-90` and `:193-201`;
  - `test_damper.py` at :132, :156, :196-197, :1113-1119, :1186, :1288, :1678;
  - `test_sms_inbound.py` at :54 and :156;
  - migrations 0004:129-137, 0010:77-83, 0008:84-85, 0012:56, 0120:141-145;
  - `app.py` at :76-79, :272-292, :283, :369-374, :704, :918, :1420-1431, :1527-1595.
  - At `e1273607` the `app.py` anchors moved by 1–3 lines.
- **The instruments table is wrong about the map.** A new test module moves it: "162 files → 163 … 153 → 154" plus the line "`- test_front_door.py`" (A5).
- **Other instruments.** `test_member_surface_floor` reads `SafetyLine.tsx` and is missing from the plan: "Ran 4 tests … OK" under my simulated change (A12). The design door owed under ruling 147 is correctly named. The PS rows and the ledger ids are left to their units (A15).
- **Shared files.**
  - MB-1's builder adds `receipt` beside FD-1's field in `Result`: an adjacent-line conflict, as the plan says.
  - EM-2's `_drain_locked` hunk is separate from FD-1's claim hunk.
  - OV-1 changes `_CLAIM_SQL` and hunks next to it, so whichever lands second rebases.
- **Can the makers build asking nothing?** Not as written: W6's regex, W1's axe assertion, the §8 W3b line and the map path would each stop a maker. With A1–A5 applied, yes.

## What a person sees
- **A reporter whose scripts are off, blocked or failed** gets a **styled** band (the built page links the stylesheet). It holds the sentence and three links ("911", "555-0199 (demo)", "Is this an emergency?"), and the mark once it sits inside a landmark.
  - "Is this an emergency?" serves the same shell again.
- **Slow scripts:** the static line shows until React's first commit.
  - A person who had focused a static number loses focus to the page body, measured in jsdom.
  - There may be a brief moment with no line between the first commit and the router's render. I did not measure this in a browser.
- **With scripts:** the same line with tappable numbers, in the console's inherited strip as well.
  - A breaker that opens after load brings "If someone may be in danger" back above the form. Nothing announces it; focus goes to the status region.
- **A normal report queued in a tripwire flood:** today it is never claimed; under (b) it is claimed once older rows drain (window 3, scaled).
- **An emergency queued in a normal flood that has lasted past the bound:**
  - The person still gets the deflection or redirect at submit.
  - Under (b) their card reaches the desk later: 4 windows later, scaled. At real constants that is at least 10 minutes, and longer the longer the flood lasts.
  - Under the per-process toggle it was not later.
- **A texter:** nothing changes until FD-2, and on the real route until U5 is amended.

## BLOCKING
**None.**

## Advisory
- **A1. W6's "no Sort node" regex turns W6 red on a correct build.**
  - `(?m)^\s*(->\s+)?Sort\s` matches Merge Append's `Sort Key:` line in every web-channel case I ran, on `main`'s schema and on OV-1's.
  - Cure: `(?m)^\s*(->\s+)?Sort\s+\(` (a Sort *node* line carries its cost parenthesis). It measured no match on the planned statement. Fix this before the witness maker writes W6.
- **A2. W1's axe assertion fails on the plan's own block.**
  - `region` flags the mark outside every landmark. Inside the `<header>`, or in a `<footer>`, there are 0 violations (measured).
  - Cure: the block places the mark inside a landmark (the design door chooses where), and W1 runs axe on `document.body`. On the whole jsdom document it adds `document-title` and `html-has-lang` artefacts.
- **A3. W4 and W6 let a σ through that starves the emergency lane past the bound.**
  - My σ uses overdue heads k = (3, 2, 3): three probes, and the tripwire lane is never claimed as overdue.
  - The W4-shaped drive claims N in window 2, which passes ≤ 4. W6-shaped EXPLAIN shows 3 claim-index uses and no age index.
  - In the normal-flood drive, the genuine tripwire text is claimed in 0 of 12 windows (37.5 s).
  - Cure, part 1: W4 asserts FIFO, not only a ceiling — no row enqueued before N is still queued when N lands. An exact window is timing-fragile.
  - Cure, part 2: a second drive (a normal-worded flood, then one genuine tripwire text past the bound) asserts that text is claimed. F2 needs this witness whichever rule he picks.
  - Name the failure mode in §1.2.
- **A4. §8 step 1 says W3b fails at main; it passes by construction.** W3b guards a regression the build could introduce. Its signal is its σ at the tip. Also say that the same σ reddens the incumbent pending-posture test, because a missing field reads as false.
- **A5. FD-1's path list leaves false text in the landing and the map unregenerated.**
  - `app.py`: `_safety_line_elevated`'s docstring ("It does not consume the report response's `safety_line_elevated` field") and `ReportOut`'s comment ("The web surface does not read it: … `Result` type omits the field") both become false.
  - `damper.py:88-93`'s "three places that must agree" gains a fourth.
  - `drain_overflow`'s first docstring line ("in the law's own order") is the map's line for it.
  - `ARCHITECTURE_MAP.md` must be regenerated whenever a test module is added (measured). That applies at the witness tip and at the builder tip, and `test_archmap` is on §8's list.
  - Cure: add these paths to FD-1.
- **A6. F2 (c): the hand's question, answered by measurement.**
  - Alternating by `_drain_locked`'s loop index is **not** sound. The beat drains with `limit=1` (`worker.py:171-173`), and under a sliding window arrival batches shrink to 1. Measured: the brief's parity gives none of 12, the same as main; the reverse parity is (b) exactly (3 and 9).
  - A per-process toggle measured 3 **and** 5 in one process.
  - Its cost: in-memory state per process that is not durable; each API worker and the beat alternate separately; tests must reset it; it must be read against the damper's "NO NEW STATE" law.
  - It is not designed and not doored.
  - By Batch B's own rule ("(c) first if the door finds the stateless form sound, else (b)"), the stateless form fails. Whether a per-process toggle counts is the hand's to put to him, with those costs.
- **A7. B-2 understates (b)'s cost (SR-13).**
  - Scaled drive: the tripwire text is claimed in window 9 against window 5 at main.
  - At real constants it waits at least the bound (600 s) whenever overdue rows exist at every claim. That wait grows with the backlog while arrivals exceed the cap.
  - The LEP lane (W5-P2's own, `ARCHITECTURE.md` §5.0(4)) shares the cost. A re-admitted row restarts its wait.
- **A8. F1: the pair has landed, and landings must wait for his answers.**
  - `e1273607` is on `origin/main`, so "before the pair" is out of reach; B-1 should say so.
  - Landing FD-1 as a two-arc unit before he answers B-1 forecloses his (C). Landing (b) before B-2 rules his fork. Ruling 20 says the hand never "rules a fork, or acts where a finding collides with a ruling".
  - So my SAFE covers **building** FD-1. It does not cover landing it before B-1 and B-2 are answered.
- **A9. D5's `'1 minute'` holds only while `CLAIM_AGE_BOUND_SECONDS > 60`.** Derive the interval from the constant, or assert the relation, so that a later ratified bound of 60 s or less cannot quietly blind the witness again.
- **A10. Correct §0, §1.1 and §3 on what a person sees.**
  - The page without scripts is styled (the stylesheet is linked in the built head).
  - React's first commit renders nothing; the header comes on a later commit.
  - A person who focused a static link loses focus at the swap. That is AC-7's named "drops focus" class, for slow scripts; take it to the design door and the human AT run.
  - Without scripts, the `/emergency-help` link loops back to the same line.
- **A11. W1 should also compare `role` and `aria-label`.** Drift there passes both the text-and-href comparison and axe.
- **A12. Name the instruments FD-1 meets and the plan omits.**
  - `test_member_surface_floor` (green under the change): add it to the table and to §8.
  - For FD-2, `test_tenancy_guard`: every statement touching `intake_meta` or `spine` needs a tenant predicate, and the planned statements carry one.
- **A13. FD-2 corrections.**
  - `_sms_consent` has 11 direct test calls with its present signature: `test_channel_suppressions` 4, `test_revoked_during_hold` 1, `test_stop_during_hold` 6. Keep the signature and route both through an inner function, or list the three modules as instrument changes.
  - A replay returns "the same disposition, with the reply recomputed under today's elevation".
  - U5's plan must be amended to pass `MessageSid`. The owner and the order go in B-1.
  - Retention is the clock plus the sweep's lag.
  - The shard depends on the base: 6 alone, 1 once FD-1's module exists.
- **A14. §9's "no matrix document exists" is false.** `design/ACCESSIBILITY_MATRIX.md` is on `main` (109 lines, "All 50 criteria are NOT VERIFIED here"). Rows I and E, and 2.4.1 and 3.2.3, name the shared safety banner. Name the rows FD-1 touches; nothing is promoted.
- **A15. F3's PS rows need the register's full columns:** "set by · date", "brought?", "ratified?", and where each value is read.
- **A16. Notes for the later plans.**
  - FD-3 must follow a dead letter's re-admission, which gets a new `overflow_id`; otherwise its receipt reads "dead letter" forever.
  - OV-4's plan should quote canon's "sustained" and state its reading.
- **A17. Cite by name, not by line.** At `e1273607` the `app.py` anchors shifted by 1–3 lines.
- **A18. For the design door.**
  - `a { color: var(--lb-accent) }` puts an accent underline under `.safety-line strong` danger text. That shows on member pages and on the console's inherited strip (`DESIGN.md` §6, §11-A16/A17/A19).
  - Does the changed scripted `SafetyLine` owe the mark? If yes, W1's "no DRAFT after the mount" becomes "exactly one".
  - The elevation at submit is not announced.

## Could not verify
- Whether a real browser paints a blank frame between React's first commit and the router's render. I measured jsdom only.
- What a screen reader announces at the swap. That is a human AT run.
- The per-process toggle with several processes running concurrently. I measured one process only.
- The lane-heads statement with finished (drained) rows present under OV-1. I measured with active rows only.
- CI's current wall time for shard 4, and Twilio's retry behaviour. I had no network.
- FD-2's design as driven code: I judged it by reading only.
- The design door's questions. I am not a design door.
- EM-2's latest tip beyond the hunk headers I read.

## Closure
- Container `spine-intake-test-pg-4803` removed with its volume by `db_util.stop_db()`: `docker ps -a --filter name=4803` → 0.
- My scratch worktree `<S>/4803/wt` was clean (0 porcelain lines) and is removed (`worktree remove` exit 0; `worktree list | grep -c /4803/` → 0).
- The primary worktree's `git status --porcelain` → 0 lines.
- No process of mine is running. The harness refused nothing.
- Everything I wrote is under `<S>/4803/`: the drive, the EXPLAIN scripts, the probe outputs, and the web and python probe copies.

SAFE
