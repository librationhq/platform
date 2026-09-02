# THE BLIND INVESTIGATION — cold-boot record (2026-09-01)

> **WHAT THIS IS.** A Fable-5 blind investigation of the full Libration loop,
> its independent doors, a third-hand adjudication of every place two lineages
> disagreed, and the founder's rulings on what it surfaced. It is written to the
> **COLD BOOT** standard: a fresh context with no memory of the conversation must
> be able to reconstruct from this file alone what is decided, what is open, what
> is on the founder's desk and why, and what we got wrong. It supersedes nothing
> and erases nothing; where it corrects the prior (Opus-lineage) record it says so.
>
> **Terrain pin:** all drives ran against `HEAD = 82c10592404b1cf8d7e1e476015d7f2f26ceb6e2`,
> working tree clean. The investigation was READ-ONLY; the only mutation this phase
> is the anchor-preservation tag in §7 and this document set.

---

## §0 · COLD BOOT (sixty seconds)

- **DECIDED (founder rulings, 2026-09-01):** ① Build the **back half of the human
  loop** next — this is the vision work, and it fixes the confirmed fact that the
  loop has no ending. ② **Correct Book V §7, then freeze** (do not stamp
  `CRUCIBLE_TIP` over a ranked list whose #1 row is false). ③ **Preserve the proof
  anchor** — done (§7 tag). His pick of ① also settles the deploy horizon: **Gate A
  is not imminent**, so build toward completeness, not toward the wire.
- **THE ONE COUPLING THAT OUTRANKS EVERYTHING AT THE WIRE:** tenant isolation (RLS)
  binds only when the shipped DB connection is swapped from `postgres`-superuser to
  `spine_app`; that same swap **breaks the intake drain** (F-01). *You cannot buy
  isolation without bricking intake* unless a new migration grants `DELETE` to
  `spine_app` and the access-matrix rule is corrected. Both latent today, both arm
  on the same Gate-A act. Belongs in the Gate-A bundle. **Finding with a clear cure;
  not a fork.**
- **OPEN / ON HIS DESK:** §5 below — carried forks Q9–Q14, Sitting ③, the RIDER's
  two facts, the D-078 row, the vault amendment, the master-mirror re-mirror, the
  sentences sheet, Book IV's ⌁ marks, and whether HELP records a card. None built on.
- **WHAT WE GOT WRONG:** §6 — the cumulative error-class ledger, this session's
  workflow-on-Fable misstep and its crash-recovery, and the blind lineage's *own*
  three errors that the third hand caught (the checker works both ways).
- **THE FILES:** this doc + its two companions (`blind-investigation-2026-09-01/`)
  are the durable record; the raw scratchpad files do **not** survive a session roll
  (their shas are in §8 so a survivor can be verified, a loss proven by size).

---

## §1 · METHOD — why this record can be trusted

The founder moved to Fable 5 (max effort), stopped Ultracode, and ordered an
investigation that was **blind**: fresh agents carrying the vision question and the
laws, but **no sight** of the prior campaign's findings, the pending forks, or the
orchestrator's judgments. "An investigation that knows what it is supposed to find
is an echo, and its agreement is worth nothing."

- **Phase 1 — the blind fleet.** Eleven investigators, one per territory of the loop
  (front door · understand/triage · route/console · notify/outbound · back half ·
  data spine · canon-vs-code · instruments · record/ledger · member surface ·
  wire/deploy), each followed by an **independent door** that re-drove its findings
  (maker ≠ checker), then a **blind synthesis** compiling THE FABLE RECORD. Every
  item marked **TREE_DRIVEN** (own drive of code/behaviour) or **RECORD_DERIVED**
  (rests on the campaign's own prior text) so record-mediated agreement cannot
  masquerade as free agreement.
- **Phase 2 — the comparison.** The Fable record laid beside the Opus record item by
  item; no averaging, no favourite; **silence counted as divergence** (a finding one
  lineage surfaced and the other never saw is a disagreement, not a bonus).
- **Phase 3 — adjudication.** Three fresh adjudicators, each seeing both records for
  the first time, settled every divergence **by driving the underlying claims against
  live code and a stood-up database** — never by comparing prose — and named, for
  each, what is true, why the losing side missed it, and the **class of error** that
  produced the miss. Load-bearing claims of the *confirmed* docket were re-driven too
  (agreement is a lead, not a verdict).

**Fills (gaps in the instructions, filled toward the laws, as the founder asked):**
H-1 "fresh agent" → fresh fleet (maker ≠ checker cannot hold inside one agent).
H-2 blindness = brief-blindness, not terrain-blindness; provenance marking added.
H-3 the Opus record compiled as the Phase-2 diff target, sha-pinned, kept out of the
tree so the blind agents' clean-tree invariant held. H-4 method laws added to the
brief (neighbour-adjudication ≠ closing the mechanism; proximity ≠ scope; literal-fact
≠ as-stated; a red-line test is a disclosure). H-5 worker ids 200–247 (clear of the
gate's 1–6). H-6 AskUserQuestion caps at 4. **H-7 the standing rule: Workflow is for
Opus-class models only; on Fable, a handful of deliberate subagents, never a full
workflow** (set by the founder after Phase 1's 23-agent workflow burned 4.73M tokens
and hit the session cap mid-flight; the crash was recovered — §6). H-8 silence-
divergences below the desk threshold entered the record door-upheld without a third
drive (token discipline; the third hand was spent on the desk-bound and load-bearing).

**Scale:** 11 investigators + 11 doors + 1 synthesis (Phase 1) + 3 adjudicators
(Phase 3). Phase 1 produced 79 door-upheld items, 4 refuted. Every count in this doc
was re-derived from the artifacts, not relayed.

---

## §2 · THE CONFIRMED DOCKET — adjudicated, ranked by cost to the loop at the wire

Reach is uniformly zero pre-wire and cannot rank; these are ranked by what they cost
the day the loop is live (life-safety above operator comfort; record integrity above
both where corruption would be silent). Each carries its driven proof and its Phase-3
verdict. `[both]` = both lineages found it independently and free.

### SEAM 1 — the life-safety front door has gaps inside its own declared floor

- **D-01 (F-01) · THE LOST REPORT — CONFIRMED, graver than first written. P0 at Gate A.**
  At role `spine_app` (`rolsuper=f, rolbypassrls=f`) `DELETE` is granted only on
  `intake_meta` (0116), not on `intake_overflow`/`reports`/`staging_quarantine`. The
  opportunistic drain inside `submit_report` runs **before** an arrival persists;
  its `DELETE FROM spine.intake_overflow` raises `InsufficientPrivilege 42501`, which
  is outside `damper.WORLD` so it is not re-raised into the dead-letter path, whose
  second `DELETE` dies again and rolls back the whole transaction. **Driven:** a
  post-flood submit as `spine_app` → deltas `reports 0 / overflow 0 / quarantine 0`
  — the report is *wholly lost*. Wider: `drain_tick` and `sweep_unchanneled` raise
  the same 42501, and `worker.run_forever` (catches only `WORLD`) **ends** — so *the
  instant the overflow queue is non-empty, that channel's intake is bricked, the
  worker dead, the queue frozen.* **The silence is instrumented:** `test_access_matrix`
  asserts `DELETE=False` for every `spine.*` table incl. `intake_overflow` and passes
  green — the instrument certifies the defect. **Latent today** (ships as superuser);
  arms on the `spine_app` swap. **Error class:** test-role ≠ production-role oracle
  divergence + an instrument that blesses the hole as law. **Cure (Gate-A bundle):**
  new migration granting `DELETE` on the three tables to `spine_app`; correct the
  access-matrix rule.
- **D-02 (F-04) · THE TRIPWIRE IS BENEATH ITS JOB — CONFIRMED. [both]** `tripwire_hit`
  is **False** for `911 / SOS / EMERGENCY / URGENT / HELP` (v1.5) and True only for
  lexicon stems (`gas`, `active shooter`, `fire`). **No self-harm and no
  sexual-violence category exists anywhere accessible** — the taxonomy (0005) is 36
  facilities leaves + `unknown`; the tripwire's medical stems are bystander terms, not
  intent categories. (Sealed corpus not opened; absence driven over the accessible
  corpus + canon.) A campus-safety intake that cannot name the two gravest personal
  emergencies.
- **D-03 (F-03/F-08) · THE SAFETY SURFACE IS JS-ONLY — CONFIRMED.** All five `911`
  strings live only inside the 337,376-byte JS bundle; **zero `noscript`, zero
  authored `tel:`** in `web/`; `web/dist/index.html` is a bare `<div id=root>`. JS off
  or slow → blank page, no line, no tappable number. And the spine ships
  `safety_line_elevated` (the §5.1a(iii) elevation) in `ReportOut`, but the web
  `Result` type **omits** it and the string is absent from the built bundle — the
  elevation is computed server-side and never rendered to the web member even with JS.
- **D-04 (SF-2) · TRIPWIRE-SEEDED STARVATION — CONFIRMED at HEAD (Opus door, re-driven).**
  Through the shipped `drain_tick`, controlled: a sustained tripwire-seeded flood
  starved a genuine `normal` report **0 of 12 windows**; an identical-volume
  normal-worded flood drained it at window 0. Cause: `_CLAIM_SQL` orders by
  `array_position([tripwire,lep,normal])` then `enqueued_at` — priority dominates age,
  so a re-seeded tripwire lane holds the front forever. SEC-5 leg-5 concentration is
  real; the queue growth is the un-alarmed door-R3 condition (Q-6 parked).
- **D-05 (X-2) · THE WEB EMERGENCY EXPERIENCE — adjudicated BOTH-PARTLY-RIGHT.** The
  sealed **record** is medium-identical for "911" (Opus right: same card, same
  `priority='normal'`, `forced_redirect` never reaches `submit_report`); the
  member-facing **reply** and the reserved-word leg differ (Fable right: web `911` →
  `emergency_redirect=False`, SMS `911` → redirect in reply only). **D4 (2026-08-08) is
  SMS-scoped** — using it to dismiss a web finding over-extends an SMS ruling (Opus's
  error class: jurisdiction over-extension). But the web is **not** missing its
  §5.1a(ii) control — `SafetyLine.tsx`'s always-present "Is this an emergency?" link
  to the model-free `/emergency-help` is the web's control (Fable's error class: named
  the absence, under-named the present control). The real defect is D-03: all of it is
  JS-only.
- **D-06 (F-13) · THE QUEUED REPORTER GETS NO REFERENCE — CONFIRMED.** A queued web
  submit returns `card_id=null, report_id=null` while `submit_report` returned an
  `overflow_id` one frame up that `create_report` discards. Error class: the value
  existed; the response DTO dropped it at the boundary.
- **Also door-upheld (Seam 1):** D-07 (F-07) consent/emergency vocabulary is
  exact-match English (`STOP.` `PARAR` `ALTO` all become safety reports); D-08 (F-63)
  no connection pooling (3 conns/submit); D-09 (F-64) no SMS inbound idempotency (a
  double-delivered message mints two reports); D-10 (F-65) no contract pins the phone-
  endpoint format across three string-equality consults; D-11 (F-78) `occurred_at`
  accepts a naive datetime and stores it UTC-verbatim.

### SEAM 2 — the back half is designed to an extraordinary standard and built to ~⅓ (THE FOUNDER'S CHOSEN BUILD)

- **D-12 (F-09 / CD-1) · THE LOOP HAS NO ENDING — CONFIRMED, agreement upgraded to a
  driven verdict. [both]** From ACTIVE the shortest lawful road to RESOLVED is 8
  statespec actions; **none of the ~15 forward actions has a production caller**
  (`resolve_pending_proof`/`seal_proof`/`close_unverified`/`resolve_verified` = 0
  callers in api/worker/route/triage; no production code writes any toward-resolved
  base). A card that reaches ACTIVE cannot be carried to any terminal by any running
  process. Error class: capability-present ≠ capability-wired — "anatomy with no
  heartbeat."
- **D-13 (F-10) · VERIFICATION IS 0% BUILT — CONFIRMED. [both]** "Handled is measured
  on the person served" is fully ratified; the five `verification.*` literals have
  **zero** producers in runtime code and zero references in tests.
- **D-14 (F-11) · THE REPORTER NEVER HEARS BACK — CONFIRMED. [both]** Canon promises
  the reporter is told the disposition, can be asked to clarify, is asked whether the
  fix held, and can appeal. At HEAD the reporter's entire lifetime return is the
  receipt. The appeal canon guarantees on every rejection cannot be filed (no route).
- **D-15 (F-05 / CD-4) · outcome_ambiguous IS A TERMINAL BLACK HOLE — CONFIRMED.
  [both]** A transport death drops a person with no task, no page, no clock;
  `mark_ambiguous` has no heartbeat caller (`worker.py` says so); the schema has edges
  into `outcome_ambiguous` and none out (`restore_reach.py`: "dropped PERMANENTLY").
- **Also door-upheld (Seam 2):** D-16 (F-06) no reaper/dead-letter — a crash-orphaned
  claim is irrecoverable, §5.7 unkept; D-17 (F-12) the drafted clarify question travels
  nowhere (U6 vocabulary, no performer); D-18 (F-20) a routed-but-unassigned card is
  watched by no clock (`active` absent from `_CARD_WAITING_BASES`); D-19 (F-21)
  routing's §5.2 answers reach no human (no console read renders them); D-20 (F-29) the
  resolve/protect axes are frozen decoration (real acts land in side tables, bypass the
  tuple); D-21 (F-36) every campus as migrated has `timezone NULL` → `assemble_window`
  returns None → organ 6 routes nothing; D-22 (F-25) seven SMS bodies send a frightened
  person to a link whose page publishes no words; D-23 (F-27) the page lane's outbound
  half is a row + a seal on `channel='seam'`, no channel behind it; D-24 (F-22) a STOP
  recorded during a hold is driven through at release (mint-time consent read is the
  only one); D-25 (F-24) no storm damper (one task/page per waiting card, no
  cluster-collapse); D-26 (F-28) the coherence table has no writer; D-27 (F-53) the
  merge act is unreachable (no caller, no route); D-28 (F-49/50/51) the console is
  urgency-blind, card-surfaces disconnected from the queue, and never refreshes
  (fetch-once-on-mount); D-29 (F-52) `governed_by` arbitration silently picks the
  alphabetically-first policy; D-30 (F-67) the ack-arm hand-copies a terminal set its
  sibling derives; D-31 (F-69) the rota-gap sealed path omits the chain the walk examined.

### SEAM 3 — several instruments cannot tell their silence from success, and the record they adjudicate through is unguarded (THE INTERLOCK)

- **D-32 (F-14 + F-23) · THE FORGEABLE LAW — CONFIRMED, two independent surfaces,
  reconciled.** ADJ-1 drove the DB: the shipped connection is `postgres` **superuser**
  (Opus right on the role; `spine_app` is created NOLOGIN by 0116 and connects nowhere
  until a manual Gate-A `ALTER ROLE` absent from every migration — Fable's error class:
  provisioned role read as the shipped one). FORCE-RLS therefore binds on nothing that
  ships today. **Two real, independent, role-independent forgery surfaces:** (a) an
  INSERT of a future-dated global freeze episode that `posture.read_send_posture`
  permanently attributes as the current thrower and that UPDATE/DELETE/TRUNCATE can
  never remove (Opus's surface; driven — a year-3026 `FORGED` row outranked a genuine
  2026 throw); (b) an unattributed UPDATE of the E9.2 blast-radius cap / campus window /
  AI spend ceiling, because 0083's attribution triggers are scoped `WHEN
  policy_key='global_send_freeze'` (Fable's F-14+F-23; driven — cap UPDATE succeeded,
  0 episodes written, while a `global_send_freeze` UPDATE in the same session was
  refused). Both survive the `spine_app` swap; the swap fixes only tenant isolation.
- **D-33 (F-16) · THE UNREACHABLE ANCHOR — CONFIRMED. PRESERVED 2026-09-01 (§7).** Two
  timestamp tokens (DigiCert + Sectigo, stamped 2026-08-25 18:35 GMT) bind sha256
  `d8dcadd7…`, the byte-state of a `fix_plan.md` that survived only as one unreachable
  998,782-byte git blob (`fbb894ac…`); 0 of 431 reachable `fix_plan.md` blobs hash to
  it. A `git gc --prune=now` would have erased it immediately (default prune would have
  spared it until ~2026-09-09). **Now tagged `anchor/fix_plan-d8dcadd7` → reachable.**
  The deeper question — whether the external-anchor chain is worth maintaining given
  D-34/D-35 — remains the founder's.
- **D-34 (F-17) · FABRICATED BANNER QUOTES — CONFIRMED.** `fix_plan.md:17397-17399`
  quotes two spans as "the ledger claim" and grades their exact wording; both strings
  exist in only 3 blobs, all post-banner. Span 1 paraphrases two **door records** (not
  the ledger); span 2 (21 chars) was **never said anywhere** and is refuted by those
  same records. Error class: quotation-mark laundering — a paraphrase promoted to
  verbatim so its words could be adjudicated.
- **D-35 (F-18) · THE QUOTES INSTRUMENT IS SELF-BLIND — CONFIRMED.**
  `check_record.py::quotes` excludes `fix_plan.md` from its own corpus by design; a
  fabricated ledger quotation lands in `NO_SOURCE`, a bucket its own footer disclaims
  as non-probative, and short fabrications fall under the 25-char floor unseen. Its
  silence on a forgery is byte-identical to its honesty about a spoken ruling.
- **D-36 (F-15) · APPEND-ONLY IS UNGUARDED — CONFIRMED.** No git hook, no gate, no
  script diffs `fix_plan.md` against its parent; `check_pins` only asks it *exists*;
  `check_cites` *depends* on append-at-top as an assumption it never checks. An
  in-place rewrite of any sealed banner passes every machine gate. **THE INTERLOCK:**
  D-33 + D-34 + D-35 + D-36 lock together — the ledger's only external anchor is
  prune-fragile, the ledger has begun quoting sources that don't exist, the one
  instrument for that class excludes the ledger, and nothing enforces the append
  discipline all of them assume. Directly relevant to this very covenant (§4).
- **D-37 (F-41 / RM-1) · CI/PRODUCTION ORACLE SPLIT, with a driven safety consequence —
  CONFIRMED.** CI pins Python 3.12 (`ai-code-gates.yml`), the image ships 3.14
  (`Dockerfile`). Driven on both interpreters: `tripwire_hit(chr(0x1C89)+'gas')` =
  **True on 3.12 / False on 3.14** — same code, opposite verdict, and **production is
  the side that misses the emergency term.** This is the substance of the founder's
  open Q9. (Local interpreters, matching unicodedata tables; not the literal
  image/runner.)
- **D-38 (F-60 / X-4) · THE CENSUS'S OWN NUMBERS ARE STALE — CONFIRMED, blind lineage
  right.** By `check_census.py`'s *own two published rules* at HEAD: 190 executed
  assertions (0 FAIL) and 126 `say` sites, while its headline still reads 187/123 —
  and it was **born stale** (125 say-sites already at its introducing commit #74). The
  landed gate's "190/0" was true of the *run*; the self-description never was. Error
  class: the remembered number — execution verified, the file's own rules never re-run
  against its own sentence.
- **D-39 (V-O01 + dead-cite class) · BOOK V §7 IS DECAYED — CONFIRMED (→ founder ruling
  ②).** `run_evals.py::run_command_list` sets `ok=False` and prints "a missing gate is
  a FAILURE, not a skip" on a missing gate (driven `(False,0)`) — so §7's #1-ranked
  row, "CI fails open on a missing gate," is **false at HEAD** (amended 2026-08-19).
  `check_cites.py` grades cite *resolution* and disclaims *support* in its own footer,
  so a cite that resolves while pointing at moved code is invisible; 3 of 3 self-chosen
  §7 cites were dead at their lines. The book has two sections both numbered §7 and a
  placeholder `CRUCIBLE_TIP` (freeze not yet taken).
- **Also door-upheld (Seam 3 / instruments):** D-40 (F-45) the record-instruments gate
  nothing (GATES = canon-pins/spine-statespec/db-apply; their verdicts run only when a
  hand remembers — refinement: `test_check_record.py` witnesses their *mechanics* every
  CI run, never their *judgments* over the live record); D-41 (F-47) CI's pip pins are
  an unwitnessed mirror of `pyproject.toml` (the Dockerfile leg *is* witnessed by
  `test_health_seam.py`; the workflow leg is not); D-42 (F-48) the "AI code review
  (advisory)" job is an unconditional echo stub; D-43 (F-46) `check_record.py`'s
  `--strict` exit-code contract is implemented nowhere; D-44 (F-43) `loop.sh`'s
  `SUCCESS_CMD` and `statespec_shards`' `SPINE_TESTS_ROOT` silently re-point the oracle;
  D-45 (F-44) AC-8's acceptance floor has two members with zero genuine presence; D-46
  (F-19) manual route's `override()` seals a phantom owner_ref (visible-chars-only
  check); D-47 (F-31) the only live export seals no `access.export_generated` event;
  D-48 (F-33) a named human's ratified claims are sealed unvalidated where the model's
  identical claims are checked; D-49 (F-56) U8's recipient-group wall admits phone
  shapes `pii.addresses_a_person` flags; D-50 (F-66) 0113's `card_deadline` floor
  outlived its mechanism; D-51 (F-32) an operator acting on a landed card mid-pass
  destroys the pass's conclusion seal.

### DEPLOY (Gate-A bundle — deploy is not imminent, but these gate it when it comes)

D-52 (F-34) the ONE image is single-arch but the Fargate task is ARM64-pinned and App
Runner x86; D-53 (F-35) the deploy workflow cannot complete a deploy even fully wired
(the CI→RDS migrate step is a hard refusal); D-54 (F-40) the monitoring floor pages
nobody (SNS topic with no subscriber; one metric alarm); D-55 (F-37) the gate's recorded
refusal matrix is unrederivable (recorded without a tofu binary) and partly false, and
`-target` is a real deterministic gate-bypass (driven, reaches the provider); D-56 (F-38)
`WIRE_GATE_CHECKLIST.md` is a dead instrument (untouched since 2026-08-11; top items
silently already-done); D-57 (F-39) a malformed notice token answers a frightened person
with raw pydantic JSON; D-58 (F-76) an infra `fmt` witness the README predicts green is
RED; D-59 (F-77) the runway docket points at a repo-root file that lives under `sheets/`;
D-60 (F-61) the runbook's "53 tables" doesn't re-derive (65 tables, 51 FORCE-RLS); D-61
(F-42) nothing guards image buildability between arcs.

### GENUINELY EXCELLENT (named honestly, per the vision's both-directions cut)

The doors' own testimony: the parse→seal→budget→breaker→refuse front of understanding;
the §5.7 outbound fence (a real lock, not a check); the sealed store's teeth; the
per-tenant FORCE-RLS law (correct the day it binds); the statespec that regenerates
byte-identical; a deploy artifact that builds clean and fails toward open; and — by
several doors — a disclosure culture in the code's own comments that is the best they
had audited. The loop's *front half* is near the vision and driven, not claimed.

---

## §3 · THE FOUNDER'S RULINGS (2026-09-01)

1. **Build the back half of the human loop next.** (Priority fork; his pick also fixed
   the deploy horizon as *not imminent*.) → the re-armed loop's first work is
   performers for Seam-2's ratified-but-dead actions, acknowledgment through the
   reporter's return.
2. **Correct Book V §7, then freeze.** → re-rank §7 against what the eleven drives
   found and repair the dead cites (D-39), *then* the crucible may stamp `CRUCIBLE_TIP`.
   Do not freeze a ranked attack list whose #1 row is false.
3. **Preserve the proof anchor now.** → DONE (§7): tag `anchor/fix_plan-d8dcadd7`.

---

## §4 · WHY THIS COVENANT MATTERS TO ITSELF

The founder's Phase-5 order — "the files are our memory, and they are never stale" —
lands on a record the investigation just found **unguarded** (D-36) and beginning to
**quote things that never existed** (D-34), checked by an instrument that **cannot see
its own corpus** (D-35), anchored by a proof that was one command from **erasure**
(D-33). The covenant is therefore not cleanup; it is the first repair of Seam 3. This
document, its companions, and the `fix_plan.md` banner are written append-only and
supersede-not-erase, in that spirit.

---

## §5 · OPEN, AND ON THE FOUNDER'S DESK (his; nothing built on any)

Carried from the prior record, **not re-adjudicated** (they are rulings/values, not
findings): **Q9** the Python floor — *now sharper: D-37 is its live substance, a driven
safety inversion*; **Q10** what-is-a-secret (option (g) already landed as the ceiling of
a name rule); **Q12** the reason gate (a real parse closes the class, cannot run in this
CI); **Q13** what makes a past number checkable (commit the artifact vs name its hash —
*D-33's anchor is the live instance*); **Q14** the `degraded` widening (a grading-policy
change). **Sitting ③** (due 2026-09-02). The **RIDER**'s two facts (tenant_id + on-call
name). The **D-078 row** (two acts behind — re-derive its sha, never copy). The **vault
amendment** (Law 1's "ever"). The **master-mirror** one-re-seal re-mirror. His ~25 minutes
on the **sentences sheet**. **Book IV**'s two-gate reading still marked `⌁ UNSURE` in two
places + four more passages, though he ruled it 2026-08-20 (council 5, ruling 3, vault
`937dbb7`, cross-repo in `~/Work/Libration Docs`) — *his marks; named, never moved*.
**HELP-records-a-card** (the one carrier keyword that is also a plain-English distress
word — value call, nothing blocks). `exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md`
stops at Q14 and is clean.

---

## §6 · WHAT WE GOT WRONG

**This session (Fable):** launched a **Workflow on Fable** (23 agents) against what is
now the standing rule (H-7) — it burned 4.73M subagent tokens and hit the session cap
mid-flight, killing 6 doors + the synthesis. **Recovered** without a re-run: the 16
finished agents were salvaged to disk, and the remainder completed as four deliberate
subagents. Rule saved to memory as `workflow-reserved-for-opus`.

**The blind lineage's own errors, caught by the third hand (the checker works both
ways — this is the method's proof, not a footnote):** Fable read a *provisioned* role
as the *shipped* one (D-32); Fable *under-named* the web's present affirmative control
(D-05); Fable trusted a sealed book's rank-1 row as a description of HEAD (D-39). None
survived adjudication as stated; all three were corrected by driving. And one *Opus*
"vulnerability," F-30, was **downgraded to disclosure** — it stopped at an app guard's
documented vacuity and never drove to the DB CHECK that backstops it.

**Cumulative error-class ledger (carried, for the classes to die with their instances):**
sent a finding before its door returned (cost 7 of 8 refuted on the desk); over-corrected
that into a brief that made drivers over-close; relayed without re-deriving ("struck with
a date" that wasn't; "eight rows" for a twelve-row table); counted without a definition
(a cite census wrong three times — package-relative paths, comment prefixes, narrow
extraction; elision-as-wildcard and Python string-continuation as named hazards; the LIVE
column less reliable than the DEAD); proved absence badly (a baseline "lost" while on disk
in 14 copies); stated an estimate without its hedge (~30 vs 50); read a stale local tree
as ground truth. **The through-line:** the failures alternate direction — too eager to
report, then too eager to close, then confident in a number four times. More verification
did not fix it; **an independent hand did.** That is why this campaign is now maker ≠
checker to the bone.

**Refuted in Phase 1 (kept as corpses so silence-vs-divergence stays honest):** 4 items
the doors killed outright + F-30 downgraded. (Detail in the companion record.)

---

## §7 · WHAT CHANGED ON DISK THIS PHASE

- **Git tag** `anchor/fix_plan-d8dcadd7` (annotated) → blob `fbb894ac…`, preserving the
  proof-anchor state. Working tree untouched; HEAD unmoved; reversible with `git tag -d`.
- **This document** + companions under `exchange/blind-investigation-2026-09-01/`.
- **`fix_plan.md`** — an append-at-top banner recording rulings ①②③ and pointing here.

---

## §8 · PROVENANCE & ARTIFACTS (so a survivor can be verified and a loss proven by size)

The raw investigation lived in a session scratchpad that **does not survive a session
roll**; this file set is the durable copy. Scratchpad shas at authoring (sha256):
- Opus record (Phase-2 diff target): `b3b767f3470f0bdea8f4a8b0982776cfe5de5a8a635cdd0c477b803e78c1d810`
- Phase-2 comparison: `21fdf104c30c3ee02d8d0139efb360fe99c1e03d4eedc80e31a691c58b983b55`
- THE FABLE RECORD (json): `64ec81d49acd9f04…` (full in companion)
- Phase-3 verdicts + the full Fable record are copied verbatim into
  `exchange/blind-investigation-2026-09-01/` as this doc's companions.

Adjudication workers: ADJ-1 (role/law) 245, ADJ-2 (front door/member) 246, ADJ-3
(record/instruments/Book V) 247 — each stood up its own DB, ran serially, cleaned up its
container, never touched `spine-the62`.

## §9 · ADDENDUM 2026-09-02 — THE FOUNDER'S TWENTY-TWO RULINGS (his; recorded the day they were made)

Asked in six rounds — the sixth after a records door found three residues unasked, two of which he then ruled, the third (Q14's widening once the pin is re-authored) not asked and his — and he took the first recommendation on every one; twenty-two counts as six on the forks with F-010's residue, two on the lane and the wire, seven on Q9 to Q14 with Q10's sharper fork, six on D-02 through the seating act, and one on the timing of his own facts. Where each stands: **the forks** — F-007 (A), F-008 (A), F-009 (A), F-010 (A) with its backfill residue ruled (neither a backfill nor a human door now; the routing seal carries the run's reference; the refusal names the gap), F-011 (A) — ruling paragraphs beneath each in `FORKS.md`, open forks none; **the lane** — the front door next, in the order D-03, D-06, D-09, D-04; **the wire** — rehearsed pre-provider against the fake adapter until the Gate-A bundle, his two numbers (D-15's `older_than_seconds`; D-16's ceiling and page target) set once a provider's timeouts are known; **Q9–Q14** — ruling paragraphs beneath each in `exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md` (Q9 align CI to 3.14 by his hand; Q10 redact at print AND, on its amendment's sharper fork, derive everything a hand would otherwise write about a secret; Q11 loosen the anchor; Q12 node in the shard and a guard that cannot run fails closed; Q13 commit the artifact behind every number; Q14 no widening until the pin is re-authored, the `u7` comparator fixed regardless, and whether to widen after that DEFERRED, not decided and not asked, back to him with the count of what would red when the re-authored pin lands) — every one of the six lanes had declined to recommend, and the recommendations he took were the loop's; **D-02** — self-harm and sexual-violence enter the taxonomy as tripwire categories in a new release, stems drafted for his ratification; **E10.6** — the declaration and revocation writers a future door until the wire; **the console lane** — after the front door and 4b, the two verification words' console sentences (`verification.class_selected`, `verification.confirmed`) drafted now; **HELP-records-a-card** — reply and file a HELP-marked card; **ruling ②'s freeze** — `CRUCIBLE_TIP` stamped in the landing after the §7 correction once its records door says SAFE; **the seating act** — the loop drafts the per-leaf ride-back questions, the sample question, and the reporter's disposition and appeal sentences into `exchange/` for his ratification. **his own facts** — later; he will supply them: the RIDER's tenant id and on-call name, Sitting ③'s date, the vault amendment, the master-mirror re-mirror and Book IV's ⌁ marks, kept on the desk, nothing built on any (the twenty-second). **Still his, not questions:** the D-078 row (two acts behind; the loop re-derives its sha on his word, never copies); his minutes on the sentences sheet (now the ratification of the drafts); Q14's widening once the pin is re-authored. Two records doors refused earlier drafts of this addendum's banner — a headline beyond its evidence, then a count reproducible from nowhere — §6's own classes, cured before it stood. The full program in his order stands in the ⟢ banner of that date at the top of `fix_plan.md`.
