# RAW FORK SWEEP (agent output, verbatim; 2026-08-08)

> **CORRECTION (2026-08-09, the vocabulary re-door's P1-1):** the Q-20 and
> C12 lines below repeat the docket's claim that the six were "not
> enumerated anywhere" — FALSE (sealed-lane DIRECTED_FLOORS.md:31; the
> nine mutations at founder-lane :26). The agent's record stays verbatim;
> read those lines through this correction.

Both sweeps returned and I've cross-verified the claims. Here is the complete raw inventory.

---

# THE COMPLETE FORK INVENTORY — raw sweep

**Scope swept:** `fix_plan.md` (all 9,713 lines: Now / Cost / Queue Q-1→Q-40 / Flags / Failures / Notes) · `WIRE_GATE_CHECKLIST.md` · `CONSOLE_VISION.md` + `design/console/BRIEF.md` · `research/router/{SYNTHESIS,R1,R2,R3}.md` · `FORKS.md` (F-001–F-006) · `GROUNDWORK.md` §7b lock agenda + §7d Registry seed table + §7e · `GROUNDWORK_VERIFICATION.md` · `DECISIONS.md` (D-034, D-046, D-048, D-058, D-061, D-076, D-082) · `CAMPAIGN_CONTRACT.md` · `ARCHITECTURE.md` · canon `3_Engineering.md` + `CONTINUITY_CHARTER.md` + `audits/flags.md` + `audits/2026-08-03_monthly.md` · all 81 migrations · `packages/` · `web/` · `evals/` · `.github/` · `loop.sh`.

**Three structural findings that shape everything below:**

1. **`WIRE_GATE_CHECKLIST.md` is stale in the founder's disfavour.** It asks him to rule **Q-37**, which is already `✅ DONE + DOOR-CONFIRMED` (`fix_plan.md:750`, migration `0081`, wired into `send.py` + `app.py`). Its §4 "done bar" still gates a real send on it. The Queue at `fix_plan.md:8324` also still carries Q-37 with no `✅` prefix, unlike Q-30/Q-33 which follow the convention.
2. **A ratified Registry value was silently superseded.** `GROUNDWORK.md:790` §7d row 13 — quiet hours `22:00–07:00` — was **ratified wholesale by the founder 2026-07-28 (D-048)**. Slate H ratified `21:00–08:00` on 2026-08-07 (`0075:157`, `0076:48`). Nothing in `0076`'s header, the WIRE_GATE, or the fix_plan notices the collision. He ratified a value twice, differently, and only the second one is in the database.
3. **The router research has zero code footprint.** No Fireworks/Moonshot/Kimi/OpenRouter/Together/Groq string exists anywhere in `db/`, `packages/`, `web/`, `evals/`, `.github/`. `HEALTH_PROVIDER = "anthropic"` (`health_store.py:48`) is a vendor lock encoded as a shared symbol.

---

## (A) GENUINELY HIS — AND BLOCKING

**A1 · Q-24 / WIRE_GATE item 1 — the 1800s gate-runner cap**
· *what:* the oracle wraps each gate step in `timeout=900`; the suite measured **1068s** at D5 piece 2 — structurally over.
· *where:* `WIRE_GATE_CHECKLIST.md:19-37` · `fix_plan.md:8739-8770` · exact edit: `~/Work/Libration Docs/1_Truth/3_Engineering.md` **line 1044** · materializes to `evals/run_evals.py:144`
· *status:* **ruled-but-unimplemented** (ruled 2026-08-07, his hand has not landed it)
· *class:* canon-edit (authority, not judgment — the drift check refuses any hand but his)
· *evidence-check:* **the number is already settled by measurement** (845s → 1068s, cap hit 6+ times on 2026-08-08). Genuinely his only because `evals/run_evals.py` is materialized from his embedded block and is founder-amendment-only.
· *blocks:* every slice's verification; **named HARD PREREQUISITE of the router build** (`SYNTHESIS.md:135`); the console build arc behind it
· *reversibility:* cheap (one character cluster) · *late-cost:* a TIMEOUT is indistinguishable from a failure — and **provably masks real ones**: the capped gate hid the pii-register duplication that the uncapped run surfaced (`fix_plan.md:632-649`)

**A2 · slate I — the $200/mo ceiling, the two token→USD rates, the `spend_ceiling` word**
· *what:* three separate calls bundled as one slate: (a) the monthly model-spend ceiling, (b) `usd_per_mtok_in 3.0` / `usd_per_mtok_out 15.0`, (c) a new closed-vocabulary abstain cause word
· *where:* `db/migrations/0080_the_model_spend_has_a_ceiling.sql:87-95` · `packages/spine/understand/contracts.py:112` · `WIRE_GATE_CHECKLIST.md:81-93` · `fix_plan.md:540-618`
· *status:* **seed-running** — `ratified_by = 'SEED AWAITING RATIFICATION (slate I)…'`, guarded by a RED-first harness assertion that the row must NOT answer the founder audit (`apply_harness.py:1070-1075`)
· *class:* money (a,b) + canon-edit (c)
· *evidence-check:* **(b) is a FAKE FORK** — the rates' entire stated basis is the parenthetical *"(order-of-magnitude for a mid Claude model, per MTok)"*; **settling measurement: the vendor's published price list**, and the router research already supplies a cross-check (K3 lists $3.00/$15.00 — numerically identical). **(a) is genuinely his** — a spend appetite is a statement about the company's risk, not a fact. **(c) is genuinely his** — the closed vocabulary is the statespec.
· *blocks:* honest spend accounting the moment a key lands; the router's per-(provider,model) price rows generalize from these
· *reversibility:* cheap for (a)/(b) (a versioned policy row); (c) is **one-way** — a word in an immutable `Literal` seals into `ai_runs` forever
· *late-cost:* every `ai_runs` row priced before ratification carries an unratified rate into an immutable ledger

**A3 · Q-1 — the token budget (the contract's ONE open field)**
· *what:* no ruled number exists anywhere in the record; E19.1's open contract field
· *where:* `fix_plan.md:9471-9480` · `CAMPAIGN_CONTRACT.md:53-56` (*"⚠ OPEN … the contract's one open field, named so it cannot hide"*) · `CONTINUITY_CHARTER.md:238-241`
· *status:* **open — OVERDUE.** Sharpened to P1 by witness CX-03; written response due **≤2026-08-07**
· *class:* money
· *evidence-check:* genuinely his — an envelope is an appetite. Measurement supplies inputs only: the campaign's own Cost section reports **~3.35M subagent output tokens** as a labelled floor (`fix_plan.md:8284-8288`)
· *blocks:* nothing mechanically — de-facto posture is his own rec-2 (no numeric cap, health as governor) · *reversibility:* cheap
· *late-cost:* the restart-gate leg the witness office named; spend accrues against no wall

**A4 · Q-2 — the required status check on `main`**
· *what:* classic branch protection exists, but `required_status_checks` is **ABSENT** and the effective-rules read returned `[]` — the mutable test can bless itself and land before the external runner speaks
· *where:* `fix_plan.md:9481-9494`
· *status:* **open — OVERDUE** (CX-04, due ≤2026-08-07)
· *class:* risk + money (the possible ~$4/mo GitHub Team fork for a private repo)
· *evidence-check:* **partly a FAKE FORK** — whether GitHub requires the Team plan for required checks on a private repo is a **fact checkable in ~1 minute in Settings**. Only the $4/mo spend and the fallback (defer to first-agent-PR flow) are his
· *blocks:* the honest claim that the oracle gates merges · *reversibility:* cheap
· *late-cost:* the flags record already documents a full session of "ORACLE GREEN" commit messages written against a gate that was red for 40 runs (`fix_plan.md:9497-9523`)

**A5 · Q-18 — the assignment vocabulary (`assign.assigned` / `assign.acknowledged`)**
· *what:* §5.4 says every resolve-track transition is *"clocked and sealed"*; `0002`'s closed table of **75** literals has exactly one `assign.*` and it means *escalated*. Three ratified things collide.
· *where:* `fix_plan.md:9068-9146`
· *status:* **open — explicitly BLOCKING** G-18's constitutional half
· *class:* canon-edit
· *evidence-check:* genuinely his — the closed vocabulary is a ratification surface. The door independently read all 75 literals and could construct no honest substitute. He must also rule ① whether *proposing* into `PROPOSED_LITERALS` is the hand's to do, and ② which action carries the already-ratified `assign.stale_escalated`
· *blocks:* the escalation itself. Canon's promise here is *"delay never becomes a quiet veto"* — **until this is ruled, delay IS a quiet veto**
· *reversibility:* one-way (a ratified literal is permanent) · *late-cost:* an assignment sub-machine that clocks and never seals

**A6 · Q-20 — name the six governed send classes**
· *what:* AC-2's ratified floor names a *"6-send-class × 3-lock matrix"*; measured across every canon doc, **the list does not exist**. Canon names three.
· *where:* `fix_plan.md:8895-8917`
· *status:* open · *class:* values
· *evidence-check:* genuinely his — *"a send CLASS is a category of message the institution sends to a person under its own lock."* Measurement already ran and returned absence
· *blocks:* AC-2's honest close; **the floor cannot be met as written by anyone until the six are named**
· *reversibility:* costly (it re-shapes a ratified AC floor) · *late-cost:* the shortfall stays tripwired; whoever builds delivery hits the same wall

**A7 · Q-25 — the kill switch keeps no named human**
· *what:* the global + per-tenant send-freeze rows record *what* and *when*, not **who** threw the gravest switch in the system; `reason` is nullable and a throw overwrites
· *where:* `fix_plan.md:8725-8737` · `WIRE_GATE_CHECKLIST.md:158-163` · `CONSOLE_VISION.md:74-84`
· *status:* open · *class:* **covenant** — "a named human always in the loop" applies most to the switch that stops everyone
· *evidence-check:* genuinely his — the **policy** (who may throw it, when, on what recorded reason) is a governance call. The **mechanism** (`thrown_by NOT NULL` + episode log + "unfreeze is UPDATE false, never DELETE") is buildable on a yes
· *blocks:* named in WIRE_GATE §4's done-bar for a real send; and it is the console's single hardest screen
· *reversibility:* cheap · *late-cost:* every freeze thrown before it lands is an unattributable act in an append-only system

**A8 · slate F — the E9.2 second-approval ceremony**
· *what:* a send over the 150 cap requires a *distinct second* named human. The cap and fence exist and refuse today; **the ceremony is unbuilt** (who the second approver is, how summoned, the UI)
· *where:* `WIRE_GATE_CHECKLIST.md:71-80` · `fix_plan.md:859-861` · `3_Engineering.md:374` (E9.2 is inside the machinery pin — drift without a ratified re-pin = witness P0)
· *status:* open · *class:* covenant + taste (the UI shape)
· *evidence-check:* genuinely his — the ceremony's shape is a governance design, not a measurement
· *blocks:* **the two source documents disagree.** `fix_plan.md:859` lists it under *"GATES BEFORE ANY REAL WIRE (his)"*; `WIRE_GATE_CHECKLIST.md:179` omits it from the done-bar. **This conflict is itself an item.**
· *reversibility:* cheap · *late-cost:* over-cap sends simply refuse — honest, but a pilot campus with 400 residents hits the wall on night one

**A9 · slate J / §2a–2d — the real wire credentials**
· *what:* Twilio account + toll-free number + 10DLC/TF verification · Twilio request-signature validation · SES domain + campus-subdomain sending identity · the AWS runway
· *where:* `WIRE_GATE_CHECKLIST.md:100-133` · `packages/spine/notify/sms.py:1-8` (*"NOTHING in this repo can reach a phone"*) · `packages/spine/notify/email.py:1-7` · `api/app.py:180-185` (the inbound webhook is **unauthenticated and says so** — anything reaching the port can claim any `From`)
· *status:* open · *class:* **credential**
· *evidence-check:* genuinely his — nobody else can hold an account
· *blocks:* every real send; 2b gates **Q-36** (a `phone_matched` tier is only honest once a match is signature-verified)
· *reversibility:* costly (TF verification takes days; a domain reputation is earned once) · *late-cost:* the longest-lead item on the board — verification days cannot be compressed after the build is ready

**A10 · Fireworks + Moonshot key provisioning**
· *what:* a Fireworks account + `FIREWORKS_API_KEY` (the campus-signable route); `MOONSHOT_API_KEY` for T0-fictional probes + registry fallback
· *where:* `SYNTHESIS.md:131-137` · `fix_plan.md:98-105`
· *status:* **ruled** (card 6, wire path = Fireworks-US first) **— unprovisioned**
· *class:* credential
· *evidence-check:* genuinely his · *blocks:* the router build's live legs and the K3-vs-k2.7 A/B
· *reversibility:* cheap · *late-cost:* the router arrives buildable-but-unmeasurable; the A/B that picks the default route cannot run

**A11 · The console variant choice (the design lock)**
· *what:* four theses locked (`V1 THE DESK · V2 THE RAIL · V3 THE LEDGER · V4 THE FLOOR`); **nothing builds until his "Locked — build it"**
· *where:* `design/console/BRIEF.md` · `CONSOLE_VISION.md:110-124` (five open design calls: IA · weight-feel · presumed-vs-confirmed rendering · refusals surface · PULSE relationship)
· *status:* open — **`design/console/variants/` does not exist yet**; only the brief is written
· *class:* taste
· *evidence-check:* genuinely his — his standing law is *"a professional designer intentionally made this"*, iterate visions until "Locked — build it," THEN code
· *blocks:* the **currently-active major arc** (card-5 ruling ①). Six door-confirmed API halves have no surface
· *reversibility:* costly once built · *late-cost:* the named human has no room; every operator job runs through curl

**A12 · D-034 — the audience-of-record reach-ref retention clock**
· *what:* how long reach-handles survive, which bounds how late a guidance-harm confession can still reach the harmed person
· *where:* `ARCHITECTURE.md:1048-1054` — **the only text in either canon doc carrying the literal phrase** *"a values trade the machine may not decide"* · `DECISIONS.md:1437-1447` (W6-1) · `fix_plan.md:851-855`
· *status:* open, on the lock agenda. F-006 ruled the **shape** 2026-07-20 (option (c): guidance-bearing cards keep reach-refs at **card-lifetime**) — but "card lifetime" resolves to no duration anywhere; `spine.retention_clocks` (0007:176) holds no seeded row
· *class:* **values** (canon's own word)
· *evidence-check:* **genuinely his and irreducibly so** — the trade is reach-for-the-vow vs minimization. Research can supply retention-norm context (the confession brief is scoped to do exactly this); it cannot choose
· *blocks:* harm_correction piece (C) — *"the gravest unbuilt law"*
· *reversibility:* **one-way in the harmful direction** — data destroyed on a short clock cannot be un-destroyed; a long clock enlarges the E10.4 subpoena surface F-006 already named as an accepted cost
· *late-cost:* every card that dispatches guidance before the clock is set accrues refs under no rule

**A13 · D-031 — the confession-ordering third bound (the release timer)**
· *what:* whether a bounded timer may force the harm-confession block to a named-human decision — **creating a lawful path where Libration's outward explanation releases before the harmed person is reached**
· *where:* `ARCHITECTURE.md:1095-1101` — *"founder-flagged (D-031) … a contested application of the Vision's absolute ordering, and it rides the lock agenda rather than passing silently"* · `FORKS.md:221-225` (F-006 face 1)
· *status:* open. **A seed value exists and is ratified**: `GROUNDWORK.md:793` §7d row 16 — *"Held-harm-correction escalation timer | 15 min to named human; his ruling clocked"* (D-048 wholesale). The **contested-application flag is separately open**
· *class:* **covenant**
· *evidence-check:* genuinely his — it is a reading of Vision §V's absolute ordering against itself
· *blocks:* harm_correction piece (C); routes through the confession brief he ruled "brief first" (2026-08-08)
· *reversibility:* costly (a Vision-adjacent reading) · *late-cost:* piece (C) is the largest unbuilt arc; bounds 1 and 2 are already settled in canon and waiting on this one

---

## (B) GENUINELY HIS — NON-BLOCKING

**B1 · §5.1a(iii) — the N-provider interstitial semantic** (un-numbered, no Q-id)
· *what:* with N providers + fallback, does "provider down" mean *any* provider open or **all** providers in U1's chain open?
· *where:* `research/router/R2-libration-fit.md:160-163` — *"**FOUNDER RULING** … Fires LESS often — **a covenant-visible change to the gravest reporter surface**"* · `SYNTHESIS.md:140`
· *status:* open, **unqueued** · *class:* **covenant**
· *evidence-check:* genuinely his — it decides when a frightened person sees the elevated 911 interstitial. The direction of the change (fires less often) is measurable; the acceptability is not
· *blocks:* the router's health generalization · *reversibility:* cheap · *late-cost:* it ships as whichever the router author picks

**B2 · The `model_substituted` cause word** (un-numbered)
· *where:* `R2-libration-fit.md:122-124` — *"whether substitution deserves its OWN cause word is a FOUNDER call (slate, beside spend_ceiling)"*
· *status:* open, unqueued · *class:* canon-edit
· *evidence-check:* genuinely his (closed vocabulary) · *reversibility:* **one-way** · *late-cost:* substitution folds into `transport_error` and stops being visible

**B3 · The band-aware fence design** (un-numbered)
· *what:* which authorization-epoch changes bind which urgency bands across the multi-hour hold
· *where:* `WIRE_GATE_CHECKLIST.md:167-172` · `fix_plan.md:899` — *"lands with G-21, **FOUNDER'S EYES FIRST**"* · `fix_plan.md:859`
· *status:* open, flagged by him for the wire gate · *class:* risk + values
· *evidence-check:* genuinely his — it decides whether a stale authorization may still reach an urgent band · *blocks:* nothing until a real send runs

**B4 · Q-11 — is 4.0s still the right first-progress budget?**
· *where:* `fix_plan.md:8968-8981` · `client.py:312` (*"THE NUMBER IS NOW A SEPARATE QUESTION AND IT IS THE FOUNDER'S"*) · the value is labelled `# LAW-QUOTED (§5.1)` at `pipeline.py:77` — **so the code's own honesty label is now contested by its own client**
· *status:* open, not blocking (liveness reading holds, witnessed) · *class:* taste + canon-edit
· *evidence-check:* **half FAKE.** *Settling measurement:* real first-token distributions under adaptive-thinking-on. **What that cannot settle:** whether a *second, longer* first-token clock should exist at all

**B5 · K3 latency vs §5.1's 4s/30s — the canon escape**
· *where:* `SYNTHESIS.md:123-128` — *"if it does not fit, that is a canon conversation with him, not a code change"*
· *status:* conditional, unqueued · *class:* canon-edit
· *evidence-check:* **FAKE until measured.** *Settling measurement:* per-U-step TTFT + total against 4s/30s **before ratifying the route**. It becomes his only if the numbers don't fit

**B6 · Q-9 — the model pins may be stale**
· *what:* §5.1/D-015 pin `claude-opus-4-8` (2026-07-18) and name workhorses only by family. Opus 5 postdates the pin; D-015's *"≈$0.50 with Opus escalation"* ceiling is computed against the pinned tier
· *where:* `fix_plan.md:8995-9007` · *class:* money + canon-edit
· *evidence-check:* **mostly FAKE.** *Settling measurements:* (i) current published list prices recompute the ≈$0.50 ceiling exactly; (ii) capability is A/B-able on the same 8-step fictional corpus the router A/B uses. Genuinely his: the append-only re-pin act itself
· *reversibility:* the decision is append-only by law (a new record pointing back, never an edit)

**B7 · Q-8 — does CI call a live model?**
· *where:* `fix_plan.md:9010-9042` · *class:* money + risk
· *evidence-check:* **largely FAKE.** *Settling measurements:* per-PR cost of live calls (arithmetic once rates are real); the drift-catch rate of a nightly live run vs recorded replay. Genuinely his: (a) the API credential, (b) whether an external dependency belongs inside the merge gate. Note AC-8 forbids the tempting resolution (a quiet skip) by name

**B8 · Q-7 — the migration role posture**
· *what:* do we defend against a hostile migration author, or say plainly that we do not? Proven live twice with the gate GREEN: a superuser `CREATE OR REPLACE`s a `pg_catalog` builtin in place (OID survives, every pin stays byte-identical); a superuser-owned `SECURITY DEFINER` function is RLS-exempt by construction
· *where:* `fix_plan.md:9347-9386` · `db/apply_harness.py:31-54`
· *status:* open; interim honest label is in the harness header · *class:* risk
· *evidence-check:* genuinely his — a threat model is a posture. *"THE REAL HARM IS NOT THE HOLE, IT IS THE LABEL"*
· *late-cost:* every door pays to rediscover that the guards are bypassable

**B9 · Q-12 — the application's runtime role**
· *what:* the app connects as `postgres` (`rolbypassrls=t`), so **RLS is bypassed on the write path**. Not Q-7 — this needs no hostility
· *where:* `fix_plan.md:9310-9345` · `0011:37-40` (*"the product has no application role yet"*) · `0080:34-37`
· *status:* open; the console read path is isolated, the writes are not · *class:* risk + credential

**B10 · Q-13 — the first read path is unauthenticated**
· *where:* `fix_plan.md:9285-9308` — `GET /api/console/queue` has no `Depends`, no middleware, no auth module anywhere in `packages/spine/`
· *status:* open, not blocking at T0 (fictional data) · *class:* risk · *blocks:* **any T1 exposure**
· *evidence-check:* genuinely his — §6's non-goals declare Phase-1-local auth deliberately; bringing it forward is a scope call

**B11 · Q-14 — where breaker state lives** → **RULED 2026-08-06 (durable DB table) and BUILT.** Listed for completeness; queue entry superseded by the 08-06 rulings block

**B12 · Q-15 — the member web surface is outside every gate**
· *where:* `fix_plan.md:9215-9252` · `web/src/a11y.test.tsx:25-29` — deleting `SafetyLine.tsx` keeps all three gates green
· *status:* open; a suite-side deletion guard landed · *class:* risk + canon-edit (both routes are anchor-branch)
· *late-cost:* **AC-7 is unclaimable regardless** — it says "on BOTH surfaces" and there is no operator screen

**B13 · Q-16 — the documented "safe, idempotent" traveling-pair refresh would silently un-wire all three live gates**
· *where:* `fix_plan.md:9148-9189` · vault audit `2026-08-03_monthly.md` Finding C, P1
· *status:* open; **standing caution in force: do not run `install-libration-initiation.sh` against `Libration AI Platform`**
· *class:* risk + canon-edit · *evidence-check:* genuinely his — both fixes are anchor-branch; which side is authoritative for the `EXECUTABLE` block is a judgment about the canon
· *late-cost:* the hazard class **has already fired once** (a 2026-07-23 refresh wiped the Demo's two founder-commanded records)

**B14 · Q-10 — the six unwired GATE_CHECKS**
· *where:* `evals/run_evals.py:63-70` — six placeholder strings that warn and never pass, including **`policy-floors` ("the 4 ratified floors fail closed")** and **`action-plane-typed`** (the covenant check the typed-contracts slice exists to satisfy)
· *plus:* `CASES: list = []` with `PASS_THRESHOLD = 1.0` — an empty case list passes (`run_evals.py:74-81, 161`)
· *status:* open, anchor-branch · *class:* covenant + canon-edit

**B15 · Q-17 ② — should `spine.releases.ratified_at` widen to a timestamp?**
· *where:* `fix_plan.md:9060-9064` · `0039:12-25` — same-day ratifications still tiebreak on a **string sort**, the exact class of bug `0039` cured at v10
· *status:* open (① "in force = most recently ratified" also awaits confirm/overturn) · *class:* canon-edit (a registry change, deliberately not smuggled into `0039`)

**B16 · Q-23 — the membership-freshness threshold**
· *where:* `fix_plan.md:8798-8811` · `draft.py:48-53` (`FRESHNESS_THRESHOLD = timedelta(days=2)`, supplied visibly)
· *status:* seed-running · *class:* values
· *evidence-check:* **FAKE once a real SIS feed exists** — *settling measurement:* the actual mirror refresh cadence. Not settleable today (no feed). It only stamps an audience-quality flag, never who is included

**B17 · Q-36 — should a `phone_matched` verification tier exist?**
· *where:* `fix_plan.md:8360-8374` · `api/app.py:411-416` — the ratified ladder has no such rung; inbound SMS enters `unverified` with the match recorded as **provenance**
· *status:* open; explicitly **not** selected in the 2026-08-08 card ("Q-36 was NOT selected and stays OPEN")
· *class:* values · *evidence-check:* genuinely his — *"a tier is provenance, never a verdict"* is a covenant reading · *gated on:* §2b Twilio signature validation

**B18 · Q-5 — ratify the campaign's terminal condition**
· *where:* `fix_plan.md:9427-9442` · `CONTINUITY_CHARTER.md:206-232` — the pinned contract **defines no DONE**; legs 1–3 are mechanically checkable, **leg 4 is his alone** ("he closes it in his own words")
· *class:* covenant

**B19 · Q-6 — the queue-age alarm seed** → see **C1**, it is largely already ruled

**B20 · Q-21 — the CI-only connection-refusal failure** → **RULED 2026-08-06** ("fix the fixture"), **BUILT** (`_a_port_that_refuses`). Queue entry is stale

**B21 · Q-22 — the blast-radius cap** → **RULED 2026-08-06 = 150**, seated in `0067:32` with `ratified_by = 'founder (E9.2 second-approval threshold, ratified 2026-08-06)'`, pinned by the harness. Queue entry is stale; **the open residue is slate F (A8)**

**B22 · The witness candidate's NAME**
· *where:* `GROUNDWORK.md:611` — *"the one open field is the witness candidate's NAME, a person not a number"* · `DECISIONS.md:3207` · `briefs/WITNESS_SEAT_BRIEF.md` is ready
· *status:* open · *class:* covenant + credential
· *evidence-check:* genuinely his — it is a person. F-003 ruled shadow = the trigger, so the seat vests at Phase 3

**B23 · Counsel engagement + the counsel list (items 1–15)**
· *where:* `GROUNDWORK.md:551, 563` · `briefs/COUNSEL_BRIEF.md` ready · **F-005 is RULED-PROVISIONAL pending counsel** (`FORKS.md:210` — if the §99.10 own-record theory holds, the vow snaps back); **F-006's four faces are counsel-paced** (items 14/15)
· *status:* open, running in parallel, non-blocking for build · *class:* money + covenant
· *late-cost:* the provisional covenant amendment stays provisional; item 12 (CSAM duties) must close before real user media arrives at T3

**B24 · The D-030 readiness workstream** — insurance · provider DPA · HECVAT-AI · IR/breach · vendor BC · adoption model · minors/cross-border · contractor clocks · cost curve · BS-15 signing-entity timing
· *where:* `GROUNDWORK.md` §7b item 10 · *status:* open pre-pilot · *class:* money + covenant

**B25 · The §18 open stubs (owner: founder)**
· *where:* `3_Engineering.md:1254-1268` — **Eval acceptance thresholds (E7.1): "⚠ set when the first golden set exists; owner: founder"** · E6.6 judgment thresholds/decay/effect-levels · Watch confirmation window (E20.4) · SLO values (E13.1) · dependency register (E5.7) · corrections-distillation activation (E1.3)
· *plus:* `3_Engineering.md:1319` — **the Judge-Agent charter, "⚠ to be written before the first product feature that can judge a person"**
· *class:* values (E6.6, E7.1) / taste (rest) / covenant (Judge-Agent)

**B26 · The notice's CONTENT — the SMS body and the email subject**
· *where:* `send.py:532` (`f"Campus notice from your institution: {base}/n/{page_token}"`), `send.py:526` (subject), `send.py:516-520` — *"The CONTENT of the notice itself remains a named founder item"*
· *status:* silently-carried, honestly labelled · *class:* covenant + taste
· *late-cost:* these are the literal words a campus sends to hundreds of people

**B27 · The branded short domain**
· *where:* `send.py:521` — `os.environ.get("SPINE_PAGE_BASE_URL", "https://notice.example.edu")`; canon §5.6a requires a branded short domain
· *class:* credential + taste · *late-cost:* an unset env var silently ships a **fictional domain in a production message body**

**B28 · The tripwire lexicon**
· *where:* `intake/tripwire.py:35, 45-76` — `TRIPWIRE_VERSION = "v1.5"`, English + Spanish only, self-declared incomplete (*"this list is never 'done'"*)
· *against:* `GROUNDWORK.md:802` §7d row 25 — **"founder-ratified list; campus top-3 languages minimum"** (ratified D-048)
· *status:* **silently-carried below a ratified floor** · *class:* covenant + risk
· *evidence-check:* the *language set* is a FAKE fork once a pilot campus exists (*settling measurement:* that campus's top-3 languages). The *list contents* are his by D-048's own wording

**B29 · The vault-audit residuals owed to him**
· *where:* `audits/2026-08-03_monthly.md:180` — Finding A (the constitution's status line is one version behind its body: says v1.19, body is v1.20) · Duty 2's mechanical cliff-trail rule **and its cross-repo half** (option (a) vs (b), *"both the founder's to rule on"*, `:63-68`)
· *class:* canon-edit

**B30 · FX-7 / D-082 — the onset-latency arithmetic**
· *what:* AC-5's degraded-path floor is **falsified by measurement**. AC-5's literal scenario measures **9.097s against a 5s promise**; the floor breaks at any healthy-U1 latency above ~0.9s. Mechanism ② cured; **arithmetic ① is not**
· *where:* `DECISIONS.md:4572-4640` — FX-7 moved from ALREADY CURED to **OPEN**
· *class:* risk + canon-edit · *evidence-check:* **FAKE.** *Settling measurement:* run both candidate cures (an onset-sensitive consecutive-failure trigger vs a per-card deadline) against AC-5's literal scenario. Three rounds at 4s is 12s against a 5s promise — arithmetic decides

---

## (C) EVIDENCE-SETTLEABLE — FAKE FORKS (with the settling measurement)

**C1 · Q-6 — the queue-age alarm seed IS ALREADY RATIFIED**
· *the fork as posed:* `fix_plan.md:9388-9424` asks him for the seed and recommends three lanes (60s / 5min / 15min) + a 60s sustain
· *the settling measurement:* **read `GROUNDWORK.md:791` §7d row 14 — "Intake overflow queue-age alarm | 10 min | §5.0/W14-2", ratified wholesale by the founder in D-048 (2026-07-28).** Q-6 does not cite it anywhere. `damper.py:44-50` and `worker.py:70-76` both say the number is "PARKED as Q-6"
· *the genuine residue:* only (i) the **sustain window D** (Q-6's own finding (ii): *"Naming only T leaves D to be invented"*) and (ii) whether the emergency lane gets its own tighter floor
· *precedent:* this is exactly the class `0060_the_ratified_thresholds_are_named_not_denied.sql` exists to prevent — *"`0059` SEALED A FALSE STATEMENT AS PERMANENT GUIDANCE"* — and `fix_plan.md:4454` states the rule: **"a number is LAW-QUOTED or INVENTED, and calling a quoted one ABSENT is flattery in the other direction"**

**C2 · The two token→USD rates** — see A2(b). *Settling measurement:* the vendor's published price list; cross-checked by K3's own $3.00/$15.00 listing

**C3 · K3 vs `kimi-k2.7-code` as the default route**
· *settling measurement, already specified:* `SYNTHESIS.md:117-121` — run the **8-step fictional corpus** through both, measure **schema-validity · abstention-honesty · latency · cost**. The evidence already on the table: K3's independent hallucination rate is **51%** (up from K2.6's 39%; bluffs rather than abstains — the wrong failure mode for extraction), and Moonshot's own docs rank `kimi-k2.7-code` **above** K3 for JSON-schema adherence at ~¼ the output price
· *his ratification is still required either way* — but the numbers pick

**C4 · The three router build-time verifies**
· *settling measurements, already named* (`SYNTHESIS.md:110-113, 126-128`): (i) Fireworks strict-`json_schema` support for K3 — unverified today; (ii) `reasoning_effort` levels — **two agents read `low|high|max`, one read only-`max`**; (iii) live mid-stream error-shape probes per provider before its route is ratified

**C5 · Q-2's GitHub Team-plan question** — see A4. A settings-page read

**C6 · Q-21** — already settled by evidence and ruled. The instrumented run returned `ConnectionRefusedError(111)`, proving attempt 1's connection was **accepted** (a `_Server.close()`/`accept()` race), not that `stream_call` misclassifies

**C7 · Q-11's first half** — see B4. Real first-token distributions under adaptive thinking

**C8 · Q-9's cost half** — see B6. Current list prices recompute D-015's ≈$0.50 ceiling exactly

**C9 · Q-8's cost/drift halves** — see B7

**C10 · FX-7 / D-082 arithmetic ①** — see B30

**C11 · Q-23** — see B16 (settleable only once a real SIS feed exists)

**C12 · Q-20's absence claim** — the measurement already ran and confirmed the six are not enumerated anywhere. Only the *naming* remains his (A6)

---

## (D) SILENTLY-CARRIED DEFAULTS — needing ratification or explicit adoption

### D-a · Values a founder ratified TWICE, differently

**D1 · Quiet hours: `22:00–07:00` (D-048 §7d row 13) vs `21:00–08:00` (slate H, 2026-08-07)**
· *where:* `GROUNDWORK.md:790` vs `0075:157` + `0076:48` + `WIRE_GATE_CHECKLIST.md:70`
· *status:* **silently-carried** — the database runs the second; nothing anywhere reconciles them
· *class:* values · *evidence-check:* **not settleable — he ratified both.** One must be withdrawn
· *reversibility:* cheap (a versioned policy row) · *late-cost:* the §7d table is cited as ratified law by five other places in the repo; a stale row 13 poisons the table's authority
· *aggravating detail:* `0063:44` already knows row 13's en-dash is unrepresentable in the alphabet CHECK — the row is known-awkward and still unreconciled

**D2 · Assignment SLA fallbacks vs §7d row 12**
· *where:* `route/resolve.py:378-383` — `_UNGOVERNED_ACK = 5min`, `_UNGOVERNED_SLA = 30min`, with **direction justified and magnitude not** · vs `GROUNDWORK.md:789` row 12 (ratified): *"campus SLA; default 30 min urgent / 4 h routine"*
· *also:* `0032:95-100` seeds the synthetic campus's ack/sla minutes (`emergency 5/30, urgent 15/240, normal 120/1440`) at values matching neither
· *class:* covenant — these are the response-time promises a campus makes

### D-b · Numbers labelled INVENTED in their own code

**D3 · `pipeline.py` BUDGETS — the two INVENTED rows**
· `min_confidence: 0.4` (`pipeline.py:86`) — *"#: INVENTED. §5.1's table says 'unknown or LOW CONFIDENCE → triage_review' and names no number"*
· `min_candidate_gap: 0.15` (`pipeline.py:91`) — *"#: INVENTED. §5.1's U3 gate is 'ambiguity above threshold → operator disambiguation; never a guessed entity'"*
· *the two LAW-QUOTED rows, for contrast:* `first_progress_seconds: 4.0` (`:77`) and `hard_timeout_seconds: 30.0` (`:81`) — both `# LAW-QUOTED (§5.1)`
· *class:* risk + values · *late-cost:* these decide when a human is pulled onto a card

**D4 · `pipeline.py` BREAKER — all four INVENTED**
· header `pipeline.py:94-95`: *"#: All four INVENTED — §5.1 mandates a 'rolling error + latency window' and names no numbers for it."*
· `window: 10` (`:97`) · `error_rate_to_open: 0.5` (`:98`) · `min_samples: 4` (`:103`) · `open_seconds: 30.0` (`:104`) — **three of the four carry no per-row comment at all**
· *class:* risk · *aggravating:* **these exact four values are what falsifies AC-5** — D-082 measured that `window=10` with `error_rate_to_open=0.5` lets a third round run and pay a second full 4s budget (9.097s vs a 5s promise)

**D5 · `0063`'s 32 / 4000 / 16000 caps**
· *where:* `fix_plan.md:4808-4812` — labelling them **INVENTED** in the permanent comment was **DEFERRED to the approval-token slice**; the code says so, `0063` does not, *"and it sits beside three verbatim GROUNDWORK citations"*
· *class:* canon-edit · *reversibility:* the comment sits in an applied migration

### D-c · The 7-day expiry and the endings

**D6 · The 7-day notice expiry seed**
· *where:* `send.py:349-357` — `COALESCE(expiry, now() + interval '7 days')`, *"a seed awaiting ratification (the value slate's pattern)"*
· *what it cost, in the repo's own words* (`lifecycle.py:1-8`): *"ops could clear a water outage in four hours and the institution's own page said 'in effect' for six more days — the 7-day seed clock was the only ending, and the D3 third door named it the gravest honesty gap any door had found"*
· *status:* seed-running (D6/Q-35 built the acts, so it is no longer the *only* ending — but it is still the default clock every notice inherits)
· *class:* covenant + values · *late-cost:* it is the number that decides how long an institution's page claims a notice is live

### D-d · Money paths

**D7 · No platform-wide spend ceiling**
· *where:* `0080:38-41` — *"a platform-wide ceiling across many tenants would need a privileged cross-tenant read and is a distinct question if the platform ever runs more than one paying campus (docketed, not built)"*
· *class:* money · *late-cost:* N campuses × $200 with no aggregate wall

**D8 · Missing ceiling row = NO ceiling (fail-open on money)**
· *where:* `spend.py:17-20, 112-113` — *"A missing row means 'no one has set a budget'"*. Defensible and stated; still a fail-open direction on a money path chosen by the author
· *class:* money + risk

**D9 · Billing month = UTC, not tenant-local**
· *where:* `spend.py:22-24` — author's reasoning, no ruling · *class:* money

**D10 · The cache-rate ledger docket**
· *where:* `R2-libration-fit.md:148-151` — *"CACHE RATES docketed not built: K3 cache-hit $0.30; Anthropic separate cache token fields; `ai_runs` has no cache columns; **if caching is enabled the ledger under-counts until columns + rates exist**. Will matter (8 steps over one report)"* · `R3:103` — cached tokens are 10× cheaper
· *class:* money · *late-cost:* the immutable spend ledger silently over-charges (or the breaker trips early) the moment caching is on

**D11 · `max_tokens` has no value anywhere**
· *where:* `provider.py:82, 109` — required kwarg, no default, **no caller** · *class:* money — the one per-call cost lever is unset

**D12 · `loop.sh` — the wall-clock cap is OFF by default**
· *where:* `loop.sh:22-32` — `MAX_WALL_SECS="${MAX_WALL_SECS:-0}"` (**0 = no cap**); `MAX_ITERS=25`; `SUBAGENT_MAX_TOTAL=100`; and `loop.sh:24-25` states plainly *"Token budgets cannot be metered tool-agnostically from bash"*
· *also* `loop.sh:68-69` auto-commits the whole working tree every iteration with no review
· *class:* money + risk · *ties to:* Q-1

### D-e · Covenant surfaces carrying unratified shapes

**D13 · `_witnessed_tier()` returns a constant**
· *where:* `api/app.py:55-66` — a branchless `return "unverified"`, called from both the web and SMS intake paths (`:338`, `:467`). **Four of the five ratified tiers (`0004:72-74`) have zero producers anywhere in the repo**
· *class:* risk + covenant · *ties to:* Q-13, Q-36

**D14 · `spine.channel_suppressions.channel` admits only `('sms','email')`**
· *where:* `0081:31-141` — **no comment explains the two-value list**, while `send.py:71-77` names `in_app`, `push`, `voice` as read-capable channels. **A STOP on those channels has nowhere to go** — the same class of hole Q-37 was built to close, one channel over
· *class:* covenant

**D15 · An unclassified notice is NOT held at 2 AM**
· *where:* `0075:16-32`, enforced at `cascade.py:82-87, 143-147` — `_UNPLACED = {None: "urgency unclassified: sent rather than held"}`. Justified by **inference** from canon's harm-correction clause, not by a ruling
· *class:* risk · *late-cost:* everyone's phone can light up at 2 AM for any notice nobody classified

**D16 · The quiet-window boundary convention**
· *where:* `cascade.py:112-117` — `at >= start or at < end`; *"21:00 exactly is held, 08:00 exactly is not"*. An unruled interpretive choice, stated · *class:* taste

**D17 · `k = 5` is ratified; its *semantics* are not**
· *where:* `compose.py:73-80` — *"§5.6 says 'a k-thresholded sample' without saying whether k is the sample's SIZE or a floor beneath which it is withheld. This implements both … **If the founder reads k as size-only, this is the line to change** — it is not a law I am claiming, it is a reading I am declaring"*
· *class:* covenant + taste

**D18 · `ratified_by` is unconstrained free text; the audit is a `LIKE`**
· *where:* `0067:26-27` (`ratified_by text NOT NULL`, no format constraint) · `apply_harness.py:990` (`LIKE 'founder%'`) — **anything starting with "founder" passes the ratification audit**
· *aggravating instance:* `0032:34-36` seeds `ratified_by = 'founder (G-16)'` on a **machine-generated synthetic fixture** with no D-number and no ruling citation — **precisely what `0080`'s door refused** (*"the machine must not record a human's endorsement he has not given"*)
· *class:* covenant · *late-cost:* the ratification record is unforgeable only by convention

**D19 · `HEALTH_PROVIDER = "anthropic"`**
· *where:* `health_store.py:48` — one vendor architecturally assumed as a shared symbol; the router's ruled generalization to `health_for(provider)` has no code yet
· *class:* values + risk

**D20 · `CRITERIA_VERSION = "criteria/v1"`**
· *where:* `draft.py:45-46` — a bare string with no release row and no ratification, **sealed into an INSERT-only table** · *class:* canon-edit

**D21 · Intake throttle constants**
· `ADMISSION = {"unverified_per_window": 20, "window_seconds": 60}` (`damper.py:81-84`) — *"Registry seeds — founder-ratifiable values, named here so his number replaces a constant"* · **UNRATIFIED**; this is the DoS-on-the-safety-desk limiter (SEC-5)
· `BURST = {"identical_tolerance": 2, "window_seconds": 60}` (`damper.py:97-106`) — same label, **UNRATIFIED**
· `_DRAIN_BATCH = 3` (`damper.py:121`) — **the one intake number NOT named as a Registry seed**, and `0012:12-20` proves this exact number is what once made the throttle shed *one report ever*
· `limit: int = 20` twice (`damper.py:630, 766`) — **no comment**; silently equals `ADMISSION`'s window by coincidence, not by reference
· *class:* risk

**D22 · Standing-worker constants** — `TICK_SECONDS = 5`, `BACKOFF_SECONDS = 30`, `MAX_ROWS_PER_CHANNEL = 50` (`worker.py:89, 94, 99`); each justified in direction, none in magnitude · *class:* values

**D23 · Transport and subprocess bounds**
· `MAX_FRAME_BYTES = 4MB` / `MAX_STREAM_BYTES = 8MB` (`client.py:117, 119`) — magnitudes chosen after measurement (*"a provider sending only LEGAL 65,088-byte frames reached +417.9 MB in 2.01s, about 6.2 GB at the 30s backstop, per concurrent call"*), never ratified
· socket `max(0.05, …)` floor and `+ 5.0` read grace (`client.py:123, 436`) — bare
· `_TIMEOUT = 30` duplicated in `store/anchor.py:39` (commented) and `proof/verify.py:64` (**bare copy, no comment**)
· `lease_seconds=60` (`send.py:188`) — **no comment**; `dispatch.py:568` takes it as a required kwarg with no default
· `mark_ambiguous`'s `older_than_seconds` (`send.py:796-803`) — *"MUST exceed the adapter's slowest possible call"*, a documented precondition **nothing enforces**
· console `limit: int = 200` (`console/queue.py:267`), triage `limit: int = 100` (`triage/order.py:93`) — **no comment on either**
· *class:* values + risk

**D24 · The web surface's hardcoded identities**
· `555-0199 (demo)` — the campus **safety** number, hardcoded in **three files** (`SafetyLine.tsx:12`, `EmergencyHelp.tsx:11`, `a11y.test.tsx:37`) with no single source of truth
· `555-0100 (demo)` — the facilities number, hardcoded **three times** in `ReportPage.tsx:104, 111, 132`, **no comment on any**
· `DEV_MEMBER = 'member-demo@example.edu'` (`ReportPage.tsx:11-15`) — the identity every web report is filed under
· `tokens.css:1-18` — the entire visual identity, *"a minimal seed CITING its source, not a copy"*, hand-transcribed from the Design System with nothing verifying against it
· *class:* covenant (the safety number) + taste (the palette)

**D25 · Q-37's inherited endpoint-format normalization docket**
· *where:* `fix_plan.md:801-804` — *"Q-37 inherits `member_contacts`' pre-existing endpoint-FORMAT assumption (the STOP's `from_number` must match the mirrored endpoint string) — a normalization concern shared with the existing opt-out"*
· *class:* risk · *late-cost:* `+15551234567` vs `(555) 123-4567` silently defeats an opt-out

**D26 · Known holes held open, each named in code**
· `send.py:64-77` — *"THE CEILING PROTECTS THE CHANNEL, NOT THE PERSON … INSERT-at-terminal is deliberately ungated"* — a fabricated read-capable row can sit beside a real SMS row for the same person, **held open to keep an older ratified witness green**
· `send.py:56-62` — *"NO OPERATOR EVER LEARNS OF A SUPPRESSION OR A STRANDING FROM THIS MODULE … the record is honest; the human is not yet told, and that is a gap, not a design"*
· `send.py:79-83` — `delivery.resent_on_ambiguity` is a **ratified literal the schema forbids from ever firing** (`0070` makes `outcome_ambiguous` terminal)
· `api/app.py:688-695` — a permanent failure in the fetch-recording path is **invisible; nothing alerts on it**
· `pipeline.py:735-743` — an unratified taxonomy release **strands the card in `understanding`**: off `received`, absent from the §5.1a floor queue, no event, no signal. *"Measured by a door, and still open"*
· `pipeline.py:132-135` — a hung provider call **leaks its daemon thread for the life of the process**
· `criteria/people.py:770-784` — the three ratified §7d thresholds (rows 6, 9, 10) are all recorded as **declared absences**; the machinery that would consume them is unbuilt. **The ratified floors enforce nothing**
· `notify/reassess.py:31-39` — the reassessment delta is **count-based**, so 3-for-3 churn records "+0 within band" while three removals really happened; *"any future band-aware fence MUST NOT trust these rows without the set-diff upgrade; that trust would be a P0"*
· `fix_plan.md:8437-8456` — the four D3-docketed residuals: Q-28's anchor narrows on a fast DLR · a CAS/Epoch loss aborts a whole sweep pass · email's `gateway_accepted` sits one rung above §5.6a's table · **the cascade is a STAGGER, not a fallback-cancel** (a reached person still gets the second channel)
· `fix_plan.md:8260-8272` — the quarantine keeps what a shred destroys (`staging_quarantine` receives `content_text` AND `reporter_ref`; **no crypto-shred touches it**) · `fix_plan.md:9548-9568` — the D9 anti-locating CHECK-violation leak assembles the person↔place pair §5.5 forbids in both the client error and the PostgreSQL server log
· `fix_plan.md:8273-8280` — two long-parked items: §8c item 8 (cure-attribution normalization) and §8c item 9 (kill the hardcoded-extent class)

**D27 · A self-contradicting comment shipped in working code**
· *where:* `send.py:703` still reads *"The sealed word for this fact awaits ratification (Q-34)"* while `send.py:711` and migration `0079` implement the word **as ratified 2026-08-08**
· *class:* canon-edit (record hygiene)

---

## (E) ALREADY RULED — NOT YET IMPLEMENTED (verified against code)

**E1 · Q-24 → the 1800s cap.** Ruled 2026-08-07. **His hand has not landed it.** (= A1)

**E2 · Q-29 → the leaked-token supersede + re-mint act.** Ruled 2026-08-07: *"operator-triggered, named human, recorded reason; old token 404s; **build before the wire gate**."*
· *verified NOT BUILT:* `grep page_token_superseded` returns nothing; `api/app.py:608-614` still says *"**IT DOES NOT EXPIRE, AND IT CANNOT BE ROTATED** — a leaked token has no cure today short of a migration (Q-29)"*
· *late-cost:* a pilot campus **will** forward these links

**E3 · Q-40 → served-model echo.** Ruled 2026-08-08 as a router acceptance criterion. Unbuilt (no router exists)

**E4 · Production TSA.** Ruled 2026-08-06: *"a FREE PUBLIC TSA for the pilot (freeTSA/Sectigo) … Wire at delivery."* Still a **local test CA** (`fix_plan.md:1412-1413, 1425-1427`). The companion "which CA a skeptic pins" follows from it

**E5 · The confession brief.** Ruled 2026-08-08: *"CONFESSION: BRIEF FIRST"* — the dedicated brief covering both trades (ordering machinery + D-034 clock, with researched retention-norm context, options, recommendations). **Not written**

**E6 · The console shotgun.** Ruled card 5 ①. `design/console/BRIEF.md` exists; **`design/console/variants/` does not exist** — zero variants generated

**E7 · WIRE_GATE item 2 → wire the `pii-lint` GATE_CHECK.** Ruled as owed to his hand. The guard is built (`packages/spine/pii.py::assert_no_person_data`, witnessed); the oracle's own row is still `<placeholder>` and runs as "command not found — NOT counted as a pass"

**E8 · Q-19's band-aware fence leg.** The Q-19 machinery is built and door-confirmed; the fence leg (signed→newest through the unratified delta row) was deferred with *"lands with G-21, FOUNDER'S EYES FIRST"* (`fix_plan.md:899`)

**E9 · Q-25's docket rider.** *"fold the Q-19 re-door's re-approve→wire-reopens assertion into `test_reassess` at the next reassess-touching commit"* (`fix_plan.md:8734-8737`) — not done

**E10 · D-046's cross-model-family outside check** of D-004/D-015, ordered *"before Build Phase 1"* (`GROUNDWORK.md:479-480`). No completion record found in this sweep

**E11 · FORK_INVENTORY.md** — the active deliverable (`fix_plan.md:19-32`). Does not exist

### E-inverse · Claimed OPEN but actually CLOSED (stale records that will waste his sitting)

**E12 · Q-37 — BUILT and DOOR-CONFIRMED, still listed as blocking.**
· *proof:* `fix_plan.md:750` *"── HONESTY BACKLOG · Q-37 · `spine.channel_suppressions` — ✅ DONE + [DOOR-CONFIRMED]"*; migration `0081` exists with all five mirrored immutability laws; wired into `send.py` (mint consultation) and `api/app.py` (`_sms_consent` writes on every STOP/START, matched or not)
· *stale in:* `WIRE_GATE_CHECKLIST.md:143-151` (unchecked, *"I can build it on your 'yes'"*) · `WIRE_GATE_CHECKLIST.md:179` (still in the done-bar) · `fix_plan.md:8324` (Queue entry, no `✅` prefix)

**E13 · Q-22 (cap = 150)** — ruled 2026-08-06, seated in `0067:32`, harness-pinned. Queue entry at `fix_plan.md:8813` still reads as open

**E14 · Q-21** — ruled 2026-08-06, built. Queue entry at `fix_plan.md:8841` still reads as open

**E15 · Q-14** — ruled 2026-08-06, built (`0066` + `DbProviderHealth`), door-confirmed. Queue entry at `fix_plan.md:9254` still reads as open

**E16 · TCR-1 (shield-elevation predicate)** — RATIFIED narrowed at D-046 (`GROUNDWORK.md:492`), but `ARCHITECTURE.md:121-125` still says it *"rides the lock agenda (§7b item 16) for ratification"*

**E17 · The SLO/Registry seeds** — RATIFIED WHOLESALE D-048, but `ARCHITECTURE.md:1844-1852` still calls them *"proposed values for the founder to ratify into §18"*

**E18 · The §8b lock** — ruled 2026-07-31 (D-076, *"locked — build it"*), but `ARCHITECTURE.md:3` still reads *"Status: CONVERGED — awaiting the founder's §8b lock word"*

**E19 · The constitution's status line** says v1.19; the body is v1.20 (vault audit Finding A)

### Ruled AND implemented — verified clean (no action)
Q-3 · Q-4 · Q-19 · Q-26 · Q-27 (`0076` + `page_fetched`) · Q-28 (`page_fetch_suppression` = 10s) · Q-30 (`lifecycle.py`) · Q-31 (`0075` nullable timezone + `0076` activation-constraint comment) · Q-32 (`OVERRIDES_QUIET` includes `elevated`) · Q-33 (`verify_hold_epoch`) · Q-34 (`0079` + `release_refused` sealed) · Q-35 (`expire_due_notices`) · Q-38 (confirmed as built) · Q-39 (NANP tighten live in `pii.py:60-66`) · slates G + H (`0076:44-51`, `ratified_by` updated to founder) · F-001…F-006 (all six ruled 2026-07-20; F-005 provisional pending counsel) · the 15-EX exchange items (D-058) · §7e human-capacity model (D-061, all seven values his)

---

**Counts:** 13 blocking-and-his · 30 non-blocking-and-his · 12 evidence-settleable (of which **C1 is already ratified law nobody looked up**) · 27 silently-carried default clusters · 11 ruled-but-unimplemented + 8 stale-record items pointing the wrong way.

I have made no recommendations and composed no ordering — that is the accountable mind's.
