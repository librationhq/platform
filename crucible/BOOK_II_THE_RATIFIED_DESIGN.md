# BOOK II — THE RATIFIED DESIGN AS LAW

*What this system claims to be, stated as the law that binds it, so that the
architecture and the code can be attacked against the law rather than against
a guess about it.*

**Chapter of the transfer book (D-087).** The founder's standing order names
it in one clause: *"(2) the ratified design as law."* **SOURCE** `fix_plan.md`
D-087 · "(2) the ratified design as law" (the banner that carries the order).

---

> ## ⚠ DRAFT — THE SHAS AND FILE:LINES REGENERATE AT THE FREEZE TIP
>
> **This book was written against the tree at `2f492a5` (2026-08-21, D-105's
> landing).** Every `file:line` in it was verified at that commit and nowhere
> else. Cures land between now and the freeze; line numbers move. Before the
> pass opens, `crucible/boot.sh` re-pins Book 0's manifest at the crucible tip
> and this book's anchors are re-verified against it.
>
> **The BIND LIST decision is Book 0's, not this book's** (Book 0 §2). What is
> load-bearing *here* is the law and its citations — the clause, the record,
> the D-row, the ratification cite, the migration number, the line.
>
> **Filename note for Book 0's regeneration:** Book 0 §2.8 reserves the slot
> as `crucible/BOOK_II_THE_RATIFIED_DESIGN.md`. This file is
> `crucible/BOOK_II_THE_DESIGN_AS_LAW.md`. One of the two names has to move
> before the manifest is generated; the manifest is the authority.

---

## §0 · HOW TO READ THIS BOOK

### 0.1 The one discipline: every claim of law cites its record

There is exactly one rule in this chapter and it is not stylistic. **A
sentence that asserts what this system's law IS carries the record that made
it law**, in one of six forms:

| form | example | what it means |
|---|---|---|
| **a constitution clause** | `3_Engineering.md` E9.3 | the engineering constitution; an E-number or a `§` |
| **a decision record** | vault `1_Truth/decisions/2026-08-20-council-6-the-stop-resolved.md` (`f1fdfc2`) | a §14 record; the sha where the trail names one |
| **a `fix_plan.md` D-row** | `fix_plan.md:452` (D-104) | the campaign ledger's raw banner |
| **a ratification cite** | `A45-RAT 2026-08-20` · `A46-RAT 2026-08-20` · `A40-PROMPT-RAT 2026-08-15` · `HANDOFF 2026-08-20` | the string a ratified row or text carries in the tree |
| **a migration number** | `db/migrations/0107_*.sql` | law that is a schema object |
| **a `file:line`** | `packages/spine/understand/pipeline.py:NNN` | law that is code |

**Where no record exists for a claim, this book writes `UNCITED` and says so.**
It does not smooth over the gap. **In the event, there are none: every claim of
law in this chapter resolved to one of the six forms above.** What it found
instead is the opposite failure — **six places where a record asserts something
the tree does not carry.** Those are marked `⚠` where they occur and collected
in **§8.4**.

### 0.2 "Law cites; records quote" — and why almost nothing here is a quotation

**E14.1's attribution rule (v1.21, sharpened v1.23):**

> **no sentence attributed to the founder may appear in code, tests, or
> constitutional text unless it resolves to a committed record** … And the
> constitution's own text CITES rather than QUOTES (v1.23; AMENDMENT 1 of the
> v1.22 spec, `22d7b3e`): law renders a ruling in formal prose and cites the
> record that holds it; the record holds the founder's exact words; no founder
> quotation enters law text unless he directs it.

This book obeys that rule. Rulings are rendered in formal prose and cited.
**Where the founder's exact words appear below, they appear because a
committed record holds them, and the passage says which record.** The class
this rule exists to kill is on the record: a hand's own option-label, genuinely
selected by the founder in session, reached sealed §22 bytes as a verbatim
founder quotation with no committed record behind it, and an independent door
refused the act for exactly that.

**SOURCE** `3_Engineering.md` E14.1 (L513-517, the traveling copy at the repo
root) · `fix_plan.md` D-091 · "sentence attributed to the founder may appear
in code, tests," (the refusal and the ordering that cured it) · vault
`1_Truth/decisions/2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md`.

**HOW A `fix_plan.md` CITE READS HERE — and which ones are not yet verified
(2026-08-23).** `fix_plan.md` is APPEND-AT-TOP: every banner seated at its head
moves every line below it, so a `fix_plan.md:NNN` line number decays the moment
the next banner lands. Measured at tip `ff7d428` against the only cites whose
intended target is knowable without inference — the 48 across these books whose
own text names their banner — **44 of 48 (92%) no longer point wholly inside the
banner they name.** A recovered cite therefore reads

> `` `fix_plan.md` D-NNN · "a whole quoted phrase" ``

— the banner name does not move, and the quoted phrase carries the precision the
line number used to. **Both halves or neither:** `D-NNN` alone is coarser than a
line number, since one banner runs to 265 lines. Every quoted phrase is WHOLE
(contiguous, unaltered) and occurs exactly once in `fix_plan.md`.

**The `fix_plan.md:NNN` cites still in this book are UNVERIFIED.** Their targets
were not recoverable mechanically this pass, and an unmarked guess would be worse
than a stale line number. `crucible/check_cites.py` lists every one of them, and
reddens if a re-anchored cite ever stops resolving.

### 0.3 What "ratified" means here — E17.1, effect on recording

**A change to covenant-derived text takes effect the moment it is recorded.**
There is no waiting period, no counter-signature interval, no separate
promulgation step. The Vision says it of itself — *"A change takes effect the
moment it is recorded — there is no waiting period"* — and E17.1 carries it
into the engineering constitution: the founder's hand has effect-on-recording
with same-breath review; an agent hand is review-gated (E16.2).

**The operational consequence, and it matters to an attacker:** the record IS
the ratification. There is no second artifact to look for. When you see
`A46-RAT 2026-08-20` on a prompt turn, the authority is
`1_Truth/decisions/2026-08-20-A46-two-sentences.md`, and the text was law from
the moment that file was committed. **If you find a ratified string in the tree
whose record does not exist, that is a P0-class finding** — it is the exact
defect D-091 caught.

**SOURCE** `3_Engineering.md` E17.1 (traveling copy L1997; vault master L1220)
· `1_Vision.md` §V ("We Bind Our Own Power", the amendment paragraph) ·
`3_Engineering.md` Status line (L5).

### 0.4 Founder rulings are LAW — this is Book VI's boundary, restated once

Book VI §1.4 and §2 are the operating law and they are not repeated here. The
one sentence you need while reading this chapter:

**A finding that collides with anything marked as the founder's is not a
defect. It is a FORK, filed for him, both sides at full strength, never
re-decided by you.** Book VI §2.2 carries the six-part filing shape.

This chapter therefore marks provenance wherever it can be established: a
ruling the founder made, a word he ratified, or a design the build chose. The
fork-level marking (MINE / OURS, per fork) is **Book IV's**, and this book does
not duplicate it. Where a design element below is his, the citation is the
proof; where the citation is a `file:line` alone, assume the build's judgment
and attack it without ceremony.

### 0.5 Two vocabularies that are easy to confuse

- **`§5.1`, `§5.2`, `§5.6`, `§5.7`, `§5.1a`** — sections of **`ARCHITECTURE.md`**,
  the mechanics spec. This is where "the first-progress budget is 4.0s" lives.
- **`§5`, `§9`, `§14`, `§21`, `§22`, and every `E`-number** — sections and
  clauses of **`3_Engineering.md`**, the constitution.

They are different documents with overlapping section numbers. Every reference
below names which.

**One more, because it has already caused a stale citation in this campaign:**
`3_Engineering.md` exists in two places. The **vault master** is
`~/Work/Libration Docs/1_Truth/3_Engineering.md`; the **traveling copy** is at
this repository's root (E4.1). Their line numbers agree through §16 and diverge
after §22, because the traveler carries the repository's live executable bytes
where the master carries templates. **This book cites the traveling copy unless
it says "vault master."** They are also, at the freeze tip, at *different
versions* — see §6.4, which is a measured finding, not an aside.

### 0.6 What is NOT in this book

- **The forks** — every direction-bending decision, chosen and almost-chosen:
  **Book IV**.
- **The gaps** — everything unfinished, deferred, unproven: **Book V**.
- **The boundaries** — the wall, the disciplines, the write surface: **Book VI**.
- **What was actually built, measured** — **Book III**, which regenerates
  mechanically at the freeze and whose numbers, not this book's, are the
  authority on the tree's contents.

**This book is the law. Book III is the measurement. Where they disagree, that
disagreement is a finding and it is one of the most valuable things you can
hand back.**

---

## §1 · THE COVENANT FLOOR — five principles, and the design each one forces

*The Vision (`1_Vision.md`) is sovereign. The constitution is not — it changes
freely and often; the Vision changes only to sharpen. Precedence, stated in the
constitution's own words: **Vision → this constitution → strategy docs → specs
→ everything else. No task instruction may override the Card (§0).***

**SOURCE** `3_Engineering.md:17` ("Precedence") · `1_Vision.md`
closing line ("These words may be sharpened, but these commitments may never be
softened").

The five principles below are the **runtime** names the platform gives the
covenant. They are not a restatement of the Vision's five pillars (Love ·
Service · Truth · Ubiquity · Vigilance); they are the enforcement table that
maps the covenant onto the machine, and it is one table in one place.

**SOURCE** `ARCHITECTURE.md:43-56` (§2, "The five sacred principles → runtime
enforcement points").

---

### 1.1 · HONEST AI — *presumed ≠ confirmed*

**The law.** Epistemic types on every datum — **signal → claim → corroborated →
ratified** — as schema, not convention (E6.1); per-channel delivery states
(**dispatched / gateway-accepted / confirmed-read**) as distinct machine states
that **never coerce upward**; the UI renders state names from the machine; **no
aggregate ever counts a presumed state as a confirmed one.**

**What it forces in the design, concretely:**

1. **The AI's output is a *claim*, never a fact.** Every U-step of the mind
   emits claims-not-facts. Nothing the model says is a truth until a
   deterministic engine or a named human makes it one.
2. **`drafted ≠ sent`.** U6 drafts a clarifying question; the draft is not a
   send and can never become one without an approval.
3. **`prepared ≠ delivered`, and `gateway_accepted` is the ceiling.** On SMS
   and email the record may never claim *read*: SMS read does not exist as a
   signal, and email opens are structurally corrupted (MPP ≈ 49% of opens).
   The channel table names, per channel, the strongest thing the machine is
   allowed to assert.
4. **The same discipline binds the record the company keeps about itself** —
   E14.1's ledger tense rule (§4.6).

**SOURCE** `ARCHITECTURE.md:50` (the enforcement row) · `ARCHITECTURE.md:794-801`
(the per-channel evidence table) · `3_Engineering.md` E6.1 (L228) · E14.1
(L513-515, the ledger tense rule).

---

### 1.2 · A NAMED HUMAN ALWAYS IN THE LOOP — no send without a named approval

**The law.** Notice dispatch and adverse-effect transitions are
**type-unreachable without a recorded approval event** carrying a named
identity and a recorded reason; the appeal path resolves to a named human in
the tenant's registry.

**What it forces:** the three locks of §5.6 (type lock · schema lock ·
action-plane lock), the approval that binds the recipient **set** rather than a
summary, and the rule that any change to content after approval invalidates it.
§2.5 below carries the machinery.

**And it forces the negative form too, which is the more attackable half:**
the Card's Gate 1 does not gate *delivering help*. *"Delivering help — guidance,
warnings, routing — is not a judgment against a person and is not gated here."*
What is gated is judging or acting **against** a person. An attacker should
test whether the build has drawn that line where the Card draws it, or wider,
or narrower.

**SOURCE** `ARCHITECTURE.md:51` · `3_Engineering.md:44` (§0 Card, Gate 1) ·
`ARCHITECTURE.md:532-577` (§5.6, the three locks).

---

### 1.3 · PROOF THAT EARNS TRUST — sealed events, and the proof is REAL

**The law.** Every stage emits proof-log events on an **append-only,
hash-chained** store; **corrections are first-class events referencing what they
correct**; outage windows self-record; the log binds against everyone
**including the customer**.

**What it forces:**

1. **`E5.4` append-only spine** — everything proof-bearing is event-sourced;
   people-touching operations are idempotent, because *"a duplicate send is a
   harm, not a glitch."*
2. **Corrections are events, never edits** — at every layer, including the
   company's own records (§4.7 carries the four implementations).
3. **The proof is real, not simulated** — a founder ruling, and Book IV §1
   carries it as fork **F-P01**: real RFC-3161 trusted timestamps, a per-card
   RFC-6962 Merkle index, and a **standalone verifier a skeptic runs against an
   export with no access to our systems**.

**SOURCE** `ARCHITECTURE.md:52` · `3_Engineering.md` E5.4 (L198) · E14.1
(L515) · `ARCHITECTURE.md:842-905` (§5.7 store physics) · Book IV §1, F-P01.

---

### 1.4 · CARE FOR THE REAL PERSON — the danger law and the vulnerability rule

**The law.** Doubt resolves **toward the plausibly exposed** (the criteria
engine); unreached high-need recipients escalate to a named human who works the
last inch; guidance is composed for *a dying phone, one bar, screen reader on*
(E15.3); the affected person can see their own record (E10.6).

**What it forces, and these two are the sharpest edges in the whole system:**

1. **The danger law.** A clarifying question is the wrong act for someone who
   may be in danger. As ratified on 2026-08-20 this is a rule about the **send**,
   not about the draft — see §3.3, which carries the founder's sentence as the
   record quotes it and the inversion it caused.
2. **The vulnerability rule.** *Critical* must keep meaning NOW. Containment or
   blocked egress where the person is **safe to wait** is URGENT; it is CRITICAL
   only where the person **cannot self-evacuate**. §3.4.

**And a third that is easy to miss:** E10.6 is covenant-derived — *"A person may
obtain the proof-log record of their own case … honored directly by us if the
institution will not."* The right belongs to the person, **not the purchaser**,
and the Vision says no customer may sign it away on their behalf.

**SOURCE** `ARCHITECTURE.md:53` · `3_Engineering.md` E15.3 (L539) · E10.6 (L425)
· `1_Vision.md` §V ("Any person about whom our systems hold a record may see
what is held about them, contest it, and be answered by a named human being.
That right belongs to the person, not the purchaser").

---

### 1.5 · THE MACHINE BINDS ITS OWN POWER — the floors, the caps, the freeze

**The law.** Four floors compiled into the engine, fail-closed (E5.3); a
**three-plane firewall** — models that read hostile content cannot reach the
action plane except through typed, validated, policy-checked boundaries (E5.2);
blast-radius caps and kill switches on the notify channel (E9.2); **Perception
pointed at people is a missing capability, not a setting.**

**The four floors, verbatim from E5.3, because they are the only
non-configurable law in the product and a customer cannot buy past them:**

> **(1) No silent suffering** — guidance to affected people cannot be disabled
> while liability proof is still collected. **(2) Reporter shield** — reporter
> identity is never exposed to accused parties, vendors, or recipients; no
> configuration reaches it. **(3) No unbounded verdicts** — no configuration can
> produce judgment of a person outside published authority, bounds, record, and
> appeal — and none can remove the human appeal. **(4) Stale-silence
> escalation** — approval delay cannot become a quiet veto: guidance blocked
> beyond the policy SLA forces a visible, logged escalation.

**The escalation-with-restraint rule** that governs every new power is the
Card's Gate 2 and the Vision's own constitutional sentence: *"every escalation
of our power is paired, in the same breath, with the restraint that governs
it."* If you cannot say how a power is governed, you are not permitted to wield
it.

**⚠ AND THE MEASURED HOLE IN THIS PRINCIPLE, DISCLOSED HERE RATHER THAN FOUND
BY YOU.** The two covenant-layer checks of the acceptance gate —
`judgment-invariants` (every adverse judgment carries authority citation +
bounds-check + reason + appeal path) and `policy-floors` (the four ratified
floors fail closed) — **have been unwired placeholders since birth, while the
machine already judges people** (urgency · person_implicating · who gets
reached). The founder ruled they are **built before the pilot, after the mind
first thinks**, so they are built against real judgments rather than a
hypothetical shape. **That is a standing gate on the pilot, not a docket line.**
Book V carries the placeholder inventory at **V-O03**.

**SOURCE** `ARCHITECTURE.md:54` · `3_Engineering.md` E5.3 (L193-194), E5.2
(L189), E9.2 (L374) · `3_Engineering.md:47` (§0 Card, Gate 2) · `1_Vision.md`
§V · `fix_plan.md` D-091 · "(every adverse judgment carries authority citation
+ bounds-check + reason + appeal path)" (the founder's ruling on the two
covenant checks) · Book V §6, V-O03.

---
## §2 · THE LOOP AS RATIFIED — intake → mind → route → notify → approve → send → confess

*The Vision states the loop in one sentence: **Report, understand, route, fix,
guide, prove. That loop is the whole company.** `ARCHITECTURE.md` §5 is its
mechanics spec, stage by stage. This section states what each stage's law IS
and where the law lives; §3 goes deeper on the mind and §4 on the record.*

**SOURCE** `1_Vision.md` §II ("Service — Love Made Real").

**A note on shas before you start chasing them: every commit sha in this book
resolves in the VAULT's git (`~/Work/Libration Docs`), not this repository's,
unless the sentence says otherwise.** The vault holds the decision records; the
platform repo holds the code. `e3e6dc8`, `2c0c16b`, `937dbb7`, `1ffb943`,
`f1fdfc2`, `371f506`, `0fdd352`, `edb768c`, `03b503f` are all vault commits and
were verified as such at the time of writing.

---

### 2.1 · INTAKE — the deterministic floor beneath the model (§5.1a)

**The law, and its four legs, all pre-model:**

1. **Every intake surface renders a standing 911 / campus-safety line, always,
   before any classification.**
2. **A versioned keyword tripwire runs BEFORE U1 with no model dependency** —
   *fire · smoke · gas · trapped · unconscious · weapon · bleeding · …* —
   **multilingual, the campus's top languages, not English-only**, and it fires
   §5.8's emergency path on match. The reason is stated as a fact about who
   reports at 2:14 AM: the reporter is disproportionately LEP night-shift staff,
   and *"fuego, María atrapada" must trip the floor.* **The tripwire is one
   input, not the whole floor** — keyword lists are evadable — so every intake
   surface also carries an always-present **"Is this an emergency?" affirmative
   control that routes to the safety-desk handoff regardless of keywords or
   model state**, and the lexicon grows from missed-emergency eval cases as an
   adversarial corpus.
3. **A `stop_reason: refusal` on a report the tripwire did not catch routes
   TOWARD the emergency screen**, never to a quiet inbox — safety refusals
   correlate with exactly the most alarming content.
4. **Under an open breaker** the surfaces elevate the 911 line to a prominent
   interstitial, triage orders tripwire-hits first, and **LEP-tier and
   low-confidence-language intake is floored to tripwire-adjacent triage
   priority** — a subtly-worded report in an under-resourced language, model
   down, must not sort to the back of the queue at exactly the hour the model
   that would catch it is gone.

**The §5.8 handoff channel is model-free by design.**

**This floor is load-bearing in a way that changed on 2026-08-20 — see §2.3.**
The record's own phrase for it is that it *"cannot be talked out of firing."*

**SOURCE** `ARCHITECTURE.md:276-278` (§5.1a) · vault
`1_Truth/audits/2026-08-20-the-62-stopped-by-its-own-law.md` (fork option 1,
where the phrase appears) · Book V §1, **V-D08** (the tripwire lexicon is an
enumerable phrase list, in two languages — the honest gap).

---

### 2.2 · THE MIND — eight steps, three rounds, and every budget named

**The shape, as ratified:** eight named steps U1–U8, each **one pinned-model
structured-output call** with a schema carrying **abstention members**, an
`ai_runs` row (model id + version, prompt hash, input refs, output, confidence,
tokens, latency), and **claims-not-facts output** (E6.1 — everything here is a
*claim* until corroborated or ratified). **No U-step has tools; no U-step
output reaches the action plane except through the typed decision layer** —
E5.2's injection firewall, by architecture.

**The DAG is data, not control flow** (`packages/spine/understand/pipeline.py:110-111`):

```python
ROUNDS: tuple[tuple[str, ...], ...] = (
    ("u1",), ("u2", "u3", "u4", "u5"), ("u6", "u7", "u8"))
```

U1 gates everything; U2·U3·U4·U5 run in parallel after it; U6·U7·U8 after those.
**Three sequential rounds**, so the §8.1 p95 ≤ 60s budget holds at 10s-p95 steps
with headroom. The executor iterates that tuple (`pipeline.py:1390`), submits
every step in a round, then awaits the round against **one shared deadline**
(`pipeline.py:440`).

**The budgets, and which are ratified law and which are the build's invention —
the module labels them itself:**

| constant | value | status |
|---|---|---|
| `first_progress_seconds` | **4.0** | **LAW-QUOTED (§5.1)** — `pipeline.py:79` |
| `hard_timeout_seconds` | 30.0 | the per-round backstop — `pipeline.py:83` |
| `min_confidence` | 0.4 | **INVENTED** (the build's) — `pipeline.py:87` |
| `min_candidate_gap` | 0.15 | **INVENTED** — `pipeline.py:93` |
| `BREAKER` window / error-rate / min-samples / open-seconds | 10 / 0.5 / 4 / 30.0 | **all INVENTED** — `pipeline.py:96` |

**⚠ THE 4.0-SECOND BUDGET IS RATIFIED LAW IN FORCE *AND* THE SUBJECT OF AN OPEN
FOUNDER FORK.** Both halves are true at the freeze tip and neither may be
dropped. §8.1 carries it in full.

**The fast-fail breaker and what it cures.** A first-progress budget exists
because a foreign lineage showed the **first** hung call could ride the 30s
backstop while the breaker was still closed. No first token or streaming
progress inside the budget ⇒ the call aborts, the card lands raw in
`triage_review` inside the ≤5s promise, and the failure feeds the breaker. A
provider health state opens the circuit **ahead of** per-step timeouts; the 30s
hard timeout is the per-call backstop, **never the detection mechanism**. The
acceptance leg is explicit: **AC-5 must begin breaker-CLOSED and time the first
failure.**

**Abstention and degradation — the honest-idle design.** Timeout or
`stop_reason: refusal` ⇒ the step yields `abstained` and the card routes to
`triage_review` with everything gathered so far shown to the operator **as
claims**. *The system degrades to a good inbox, never to silence.* The nine
`Abstained` causes are a closed literal set
(`packages/spine/understand/contracts.py:110-112`):

```python
cause: Literal["refusal", "transport_error", "first_progress",
               "hard_timeout", "breaker_open", "invalid_output",
               "low_confidence", "not_dispatched", "spend_ceiling"]
```

A starved step becomes `Abstained(cause="first_progress")` (`pipeline.py:471`);
a degraded pass is marked at `pipeline.py:1500` — and a **structurally skipped**
step (U5, which has no recall to query) is deliberately **not** counted as
degradation (`pipeline.py:1498-1499`). The card's sealed event carries
`"needs_operator": route == "triage_review"` (`pipeline.py:1638`).

**SOURCE** `ARCHITECTURE.md:231-275` (§5.1, the whole stage) ·
`packages/spine/understand/pipeline.py:79,83,87,93,96,110-111,471,1390,1498-1500,1638`
· `packages/spine/understand/contracts.py:110-112` · `3_Engineering.md` E5.2
(L189), E6.1 (L228).

---

### 2.3 · ROUTE — the AI never routes, and the measured consequence of that

**The law (§5.2) is one paragraph and it is deterministic.**
`(issue_class, entities, urgency, calendar)` → the **graph release in force**
resolves owner, backups, and SLA clocks; **the rule path is recorded** — which
edges, which release — so every routing is explainable and replayable. No owner
resolvable ⇒ `routing_exception` ⇒ an operator with the partial path shown.
Ownership is a typed assignment `{owner_ref, accepted_sla, ack_deadline}`;
acknowledgment clocks start at assignment; `route.resolved` / `route.exception`
are sealed. **The closing sentence is the law:**

> **AI never routes — it classified; the graph routes; a human can always
> override (override recorded with reason).**

**The one predicate that sends a card to a person** is
`_needs_an_operator(claims, leaves)` (`packages/spine/understand/pipeline.py:579`),
and it reads exactly three things (`:598-623`):

1. any `Abstained` claim that is not structurally skipped;
2. a `U2Classification` whose leaf routes to no team, **or** whose confidence is
   below `min_confidence` (0.4);
3. a `U3Resolution` that is ambiguous (top-1/top-2 gap < 0.15).

**It never reads a danger signal. It never did.**

**⚠ AND THE MEASURED CONSEQUENCE, DISCLOSED AT FULL WEIGHT BECAUSE THE RECORD
DISCLOSED IT FIRST: `emergency_like` HAS NO ROUTING CONSUMER.**

After the A46 seating on 2026-08-20 retired U6's superseded abstention, the
route flip on the six `ds.silence.*` cases from `triage_review` to `continue`
was **measured, not chosen** — the old route came *solely* from the retired
abstention, because `_needs_an_operator` never read a danger signal.

Verified at `2f492a5`, `emergency_like` has **nine occurrences** outside tests
and fixtures, and **one** is executable:

| where | what it is |
|---|---|
| `understand/contracts.py:181` (+ `:176` docstring) | the field definition |
| `understand/prompts.py:168, 192, 353, 595, 609` | prompt text and builder comments |
| `understand/pipeline.py:663` | a docstring |
| **`understand/pipeline.py:716`** | **the only executable read** |
| `web/src/` | **zero occurrences** |

The single executable read feeds `_may_be_in_danger` (`pipeline.py:642`,
predicate at `:716-717`) → `_no_question_when_they_may_be_in_danger`
(`pipeline.py:720`) → the `clarify_responder_only` **seal** (`pipeline.py:1653`).
**It reaches no route decision.**

**So what puts an emergency card in front of a person?** The §5.1a intake floor
— the pre-model tripwire and `triage_rank`, which runs *beneath* the model call
and cannot be talked out of firing. The corpus states this in its own words at
`packages/spine/tests/corpus/danger_silence.json:14`.

**This is disclosed law, not a hidden defect** — it is written into D-103's own
banner as a MEASURED CONSEQUENCE. **It is also exactly the kind of thing a
foreign mind should attack**: the design's emergency guarantee now rests
entirely on a deterministic keyword floor whose lexicon Book V already flags as
an enumerable phrase list in two languages (**V-D08**).

**SOURCE** `ARCHITECTURE.md:280-289` (§5.2) · `fix_plan.md` D-103 · "old route
came solely from the retired abstention." ("MEASURED CONSEQUENCE") ·
`packages/spine/understand/pipeline.py:579,598-623,642,663,716-717,720,1653` ·
`packages/spine/tests/corpus/danger_silence.json:14` · Book V §1, V-D08.

---

### 2.4 · NOTIFY — the machine never authors what a frightened person reads

**The ruling (D-086, 2026-08-17), in three clauses:**

1. **THE PRODUCER: ratified templates + the record's facts.** A template store
   the founder ratifies: **each template is his sentence with slots the record
   fills** — place · time · what changed · what to do. **The machine SELECTS a
   ratified template and FILLS it from the card; it never authors member-facing
   prose.** Honest by construction, person-data-clean by shape, and the operator
   sees exactly what will send. **A ninth U-step that would have drafted the
   words was REFUSED with its reason:** it would put a model's prose in front of
   a frightened person — *the one place this architecture has always refused to
   let a model speak.*
2. **THE BINDING** — §2.5.
3. **SCOPE: all three pieces, doored, in sequence.**

**The template releases, as they actually stand in the schema:**

| release | migration | rows | authority | cite |
|---|---|---|---|---|
| `notice-templates/v0` | `0103_the_words_a_person_reads_have_a_release.sql:357-412` | **7** | **all `BUILD_AUTHORED`, cite NULL** | — |
| `notice-templates/v1` | `0104_the_words_a_frightened_person_reads_are_his.sql:56-111` | **7** | **all `FOUNDER_RATIFIED`** | **`A45-RAT 2026-08-20`** |
| `notice-templates/v2` | `0106_the_signed_words_cannot_move.sql:118-174` | **7** | **all `FOUNDER_RATIFIED`** | **`A45-RAT 2026-08-20`** |

The seven template ids are `ordinary.{critical,urgent,elevated,routine,unclassified}`
and `correction.{critical,urgent}`. The store is INSERT-only under an
`ENABLE ALWAYS` trigger (`0103_…:328-332`), so v1 does not edit v0 and v2 does
not edit v1 — **each release is an append, and the earlier bytes stay readable.**

**The ratification grammar is enforced by CHECK, not by convention:**
`a_ratified_text_carries_its_cite` makes `(authority = 'FOUNDER_RATIFIED')`
**equal** to `(cite IS NOT NULL)` (`0103_…:262-263`), and
`a_cite_names_a_sitting_and_a_date` constrains the string to
`^A[0-9]+-RAT [0-9]{4}-[0-9]{2}-[0-9]{2}$` (`0103_…:271-272`).

**The A45 sitting's ten rulings (2026-08-20)** are what made v1 his: the
operator-typed **instruction slot** (a named human types it and signs for it —
**D-086 bans a MODEL, never a human**) · 911 on the five (critical · urgent ·
unclassified · both corrections) · seven rows · the key `(urgency,
harm_correction)` ratified · **all seven bodies ✓ AS BUILT, VERBATIM** — *may be*
stands, *nobody is being hurt while it waits* stands, the unclassified admission
stands, *someone is being harmed by what we got wrong* stands **unsoftened** ·
institution alone · `ub.band.critical.02` → URGENT.

**The honest consequence of the slot ruling, stated by the record:** the seven
bodies ratified **AS PRINTED — without `{instruction}`** — because *where* the
slot sits, what an empty slot renders, and the guard on a human's typed text
were wordings he had not seen. Hence two releases: **v1 seats the seven now; v2
is the slot**, and v2 could not land before the binding existed.

**The slot's placement is itself a ruling** (council 5, ruling 4): **band-aware**
— critical rows lead with `{instruction}` as the first sentence, imperative-first;
all other rows place it immediately after the band clause and before the link
line, fact-first then what-to-do. **An empty slot renders NOTHING — the sentence
is omitted entirely, never a blank; the body then reads exactly as ratified in
v1.** The schema carries it as `spine.notices.instruction`
(`0106_…:83`) with a visibility CHECK (`:85-89`).

**SOURCE** `fix_plan.md` D-086 · "machine SELECTS a ratified template and
FILLS it from the card" · `fix_plan.md` D-095 · "because WHERE the slot sits,
what an empty slot renders," (the ten rulings) · vault
`1_Truth/decisions/2026-08-20-A45-sitting-the-words-a-frightened-person-reads.md`
(`0fdd352`) · vault
`1_Truth/decisions/2026-08-20-council-5-v122-mint-gateA-instruction-slot.md`
(ruling 4, `937dbb7`) · the migrations above ·
**`A45_NOTICE_TEMPLATES_v2.md`** (founder-held; the byte source for v2's
bodies) · Book IV §2, **F-A29**, **F-A30**.

---

### 2.5 · APPROVAL — the seal, and the four things that make it one

**The three locks (§5.6), as law:**

1. **Type lock.** `dispatch()` accepts only an `ApprovalToken` constructible
   **solely from a persisted approval row** — unreachable states over discipline.
2. **Schema lock.** `notices.approval_id NOT NULL REFERENCES approvals(id)`; the
   approval row carries the approver's identity ref, the recorded reason, the
   timestamp, and **the hash of the evidence view as approved** — a **canonical
   rendering artifact**: the exact summary document the console displayed
   (content, audience count and sample, criteria trace), stored with the
   approval, with the console rendering **byte-derivably** from it and an oracle
   test asserting that derivation.
3. **Action-plane lock.** The send worker **independently re-verifies** approval,
   policy floors, **blast-radius caps** (over-cap requires distinct re-approval,
   E9.2), and the **kill switch** before any provider call, and re-checks that
   the approval's hash matches the notice's current render hash so an approval
   can never be replayed onto a different or mutated notice.

**And the property the whole design exists for — the approval binds the recipient
SET, not a summary.** The token's hash includes the `impact.assessed` snapshot
digest — criteria version + graph release + a memberships-as-of digest **and the
full Registry-threshold version set the computation consumed** — from which the
enumerated recipient set is **byte-reproducible**. *"A named human approved these
specific people"* becomes a **proven** property, not an asserted one. The
negative acceptance criterion is stated: **a one-identity swap under constant
count and sample must fail approval verification.**

**⚠ TWO PLACES WHERE THE SPEC AND THE TREE DO NOT AGREE. Both are measured at
`2f492a5` and both are handed over rather than smoothed:**

**(a) There is no function named `dispatch`.** `grep -rn "def dispatch"
packages/` returns nothing. The type lock as *implemented* binds the
`ApprovalToken` **constructor**, not a function of that name:
`packages/spine/notify/token.py:62` (`@dataclass(frozen=True)` at `:61`),
whose **only lawful producer** is `load_token(...)` at `token.py:333-334`,
gated by an `InitVar` capability `_issued` (`token.py:51, 90, 115-118`) — a
door proved `dataclasses.replace` re-keyed a real token when the capability was
stored as a field. The dispatch-plane entrypoints are `claim_for_send`
(`notify/dispatch.py:682`) and `proceed_to_wire` (`:716`), **and neither takes
an `ApprovalToken` parameter.** The module says the honest thing itself
(`token.py:11-37`): *"Python cannot make a state unreachable"*, five named
bypasses, and *"saying 'two escapes' would let this read as a closed set, and it
is not one."*

**(b) The schema lock is not the constraint §5.6 names.** The tree carries
three separate pieces where the spec names one:

- `spine.notices.approval_id` is **nullable** (`db/migrations/0003_cards_and_tuple.sql:121`);
- the FK is **composite and tenant-coherent**, referencing a two-column unique
  key rather than `approvals(id)` (`db/migrations/0006_approvals_and_projections.sql:42-44`);
- the NOT-NULL-ness is **conditional on state**, via `approval_before_flight`:
  `state NOT IN ('approved','dispatching','notice_active') OR approval_id IS NOT NULL`
  (`db/migrations/0004_intake_and_cures.sql:59-61`).

The nullability is **deliberate** — a draft has no approval, and 0006 says so at
`:40-41`. The reading a careful attacker should test is not "the schema is
weaker than the spec" but "the spec's sentence names a constraint the schema
does not carry, and the substituted shape is stronger in one dimension
(tenant-coherence) and state-dependent in another."

**Third, a naming fact that will otherwise waste your time:** the column is
**`approvals.rendering_hash bytea NOT NULL`**
(`db/migrations/0006_approvals_and_projections.sql:25`), beside
`artifact jsonb NOT NULL` (`:27`). **`artifact_hash` is an application-side
function over that jsonb** (`packages/spine/notify/compose.py:308`), not a
column. There is no column of that name anywhere in `db/migrations/`.

---

#### 2.5.1 · D-086 piece 2 — what actually enters the signed artifact

**The founder's clause (2), quoted by the code that implements it**
(`compose.py:254-256`):

> The body (or template-id + resolved slots) enters `artifact_hash` BEFORE the
> signature, and `run_send` sources the wire text FROM THAT SAME SIGNED ARTIFACT
> — so what the operator read and what the phone carries cannot differ. Plus an
> immutability-after-approval rule.

**Thirteen fields enter the hash, in order** (`compose.py:329-343`, wrapped by
`commit_fields` at `:328-344`; **`instruction` at `:341`, `rendered_body` at
`:342`**):
`recipient_count` · `criteria_version` · `snapshot_id` · `criteria_trace` ·
`sample` (refs, never inline names) · `sample_suppressed` · `k_threshold` ·
`template_release` · `template_id` · `template_slots` · **`instruction`** ·
**`rendered_body`** · `link_rule`.

`instruction` goes in as JSON specifically so that NULL, a typed line, and the
empty string can **never collide** (`compose.py:321-323`). A pre-piece-2
artifact refuses with `KeyError` **by design** (`:325-326`). The digest is
sealed as `rendering_hash` at `compose.py:739`.

**The immutability rule is a trigger, and it is armed `ENABLE ALWAYS`**
(`db/migrations/0106_the_signed_words_cannot_move.sql:241-246`). Once the notice
leaves `draft`/`pending_approval`, an UPDATE that would change **four content
columns** — `template_release`, `template_id`, `template_slots`, `instruction`
— is refused (`:181-185`).

**And the pointer is frozen too, which is the subtler half** (`:206-217`): an
UPDATE that re-points a signed notice's `approval_id` at **another non-NULL
approval** raises — *"a signed notice cannot be re-pointed at another approval
(§5.6, D-086 clause 2)"* — because a re-point is **a forged seal made of two
real ones**. Clearing to NULL stays lawful: **the clear IS the invalidation**
(`:202-203`).

**⚠ THE ONE RESIDUAL, ADJUDICATED ACCEPTABLE AND NAMED IN THE PR BODY RATHER
THAN LEFT FOR YOU:** an actor able to bypass the trigger, holding byte-identical
content, can swap the sealed **audience** pre-dispatch. The wire bytes stay the
signed bytes by construction; the close belongs to the named card-scope gap
(`approvals.notice_id`), docketed.

**SOURCE** `fix_plan.md` D-102 · "byte-identical content can swap the sealed
AUDIENCE pre-dispatch; the wire bytes stay" · vault
`1_Truth/decisions/2026-08-20-SPEC-D086-piece-2.md` ·
`packages/spine/notify/compose.py:254-256,308,321-326,328-344,739` ·
`db/migrations/0106_the_signed_words_cannot_move.sql:83-89,178-217,241-246`.

---

### 2.6 · SEND — the seal is only a seal because the wire re-checks it

**`_drive_queued` (`packages/spine/notify/send.py:602`) is where the law becomes
bytes.** Its own docstring states the property (`:611-614`): it **recomputes
`artifact_hash(artifact)` against the sealed `rendering_hash`**, and *"nothing
else re-checks it at the wire — this is what makes the seal a SEAL."*

| act | anchor |
|---|---|
| load the artifact by joining the approval | `send.py:631-638` |
| **recompute the hash or refuse** | `send.py:653` |
| body ← the signed artifact's `rendered_body` — *"the one lawful text"* | `send.py:675` |
| **subject ← the same signed bytes** (composing a shorter one here would be the machine authoring member-facing prose) | `send.py:703-707` |
| the per-person link appended **outside** the signed bytes | `send.py:713` |

**Four named refusals and no fallback:** no approved artifact (`:640-645`) · no
signed words / a pre-piece-2 legacy seal (`:647-652`) · hash mismatch
(`:653-658`) · **the belt** (`:667-674`) — the artifact's four content fields
must equal *this notice's own frozen columns*, because a re-pointed
`approval_id` would carry a valid hash for the wrong words. **Nothing trusts the
pointer.**

**Fork (a) of F-A45-7 is why the link is separate:** the SIGNED body is
**person-free** and one-per-notice; the capability link is per-person (each
row's own `page_token`) and is appended at the wire. **The artifact records only
the rule** (`compose.LINK_RULE`, `compose.py:119`), never a person's token.

**And the founder-item literal is DEAD** — grep-witnessed. Before D-102 the one
wire call site sent a literal string; §5.6's sentence *"any change to CONTENT
after approval invalidates it"* became true for the first time on 2026-08-20.

**Delivery states — nine, and the ceilings are schema:**

```sql
CHECK (state IN ('queued','sending','dispatched','gateway_accepted',
  'carrier_delivered','confirmed_read','outcome_ambiguous',
  'endpoint_suppressed','failed'))
```
(`db/migrations/0070_one_delivery_truth_with_its_guards.sql:44-47`)

- **The honesty ceiling is a CHECK constraint**
  (`db/migrations/0006_approvals_and_projections.sql:124-125`):
  `state <> 'confirmed_read' OR channel IN ('in_app','push','voice')`. On SMS
  and email, *read* is not merely unclaimed — it is **unrepresentable**.
- **The per-channel accept rung is not uniform**
  (`packages/spine/notify/send.py:147`):
  `_ACCEPT_STATE = {"sms": "gateway_accepted", "email": "dispatched"}`. An SMS
  provider's accept **is** the gateway fact; an ESP's accept is only *our vendor
  took it* — `gateway_accepted` belongs to the **recipient MX's own SMTP 250**,
  which arrives later on a webhook or never. This line used to say
  `gateway_accepted` for both. A channel absent from the table raises loudly.
- **Only lawful edges move a state** — `spine.delivery_moves_are_lawful()`, a
  `BEFORE UPDATE OF state` trigger with an explicit edge list
  (`0070_…:56-76`), refusing anything else as *"the honest-state machine has no
  such edge — a record that walked it would be dressing one fact as another."*
- **The two-step bypass was real and is cured** (`0072_the_whole_tuple_means_the_whole_tuple.sql:1-27`):
  under 0071, `UPDATE … SET channel='in_app'` followed by
  `UPDATE … SET state='confirmed_read'` both **passed**, so an SMS delivery read
  as *"a human confirmed they read it"* with the phone number still in
  `endpoint`. 0072 inverts the list to name what MAY change.
- **The residual is stated as a limit, not a guarantee** (`send.py:86-100`): the
  ceiling protects **the channel, not the person.** An INSERT of a new row on
  any read-capable channel can sit beside a real SMS row for the same person.
- `record_dlr`'s transition table (`send.py:1033-1041`) never maps any provider
  event to `confirmed_read`.

**Quarantine and restore-reach — the last inch, with a named human on it.**
Founder ruling 4 (2026-08-11), verbatim in `restore_reach.py:3-6`: *SMS
channel-timeout 30 min from dispatch · email 60 min · restore-reach task opens
IMMEDIATELY at timeout · unreached HIGH-NEED pages the named human immediately at
timeout.* Entry points: `derive_unreached` (`:384`), `open_restore_reach_tasks`
(`:643`), `resolve_restore_reach_task` (`:740`), `_high_need` (`:564`). The timer
anchors on `accepted_at` and nothing else. **A measured consequence is declared
rather than hidden** (`:56-61`): the ratified SMS 30-minute window now governs no
reachable row. Resolution names a human and a reason, all-or-none
(`db/migrations/0095_…:89-100`). Book V carries the open flags at **V-F15**.

**SOURCE** as anchored above · `fix_plan.md:513-543` (D-102) · Book V §3,
**V-U01** and **V-U02** (both of which D-102 closed after Book V was written —
see §8.3).

---

### 2.7 · CONFESSION AND CORRECTION — the record never silently rewrites

**Corrections are events, never edits.** The module states it in its first
sentence (`packages/spine/notify/correction.py:1-3`):

> Piece B of §5.6's confession machinery — **CORRECTIONS ARE EVENTS, NEVER
> EDITS.** When guidance we sent turns out to have harmed a person, we do not
> rewrite the record: we append a `correction.issued` event that POINTS BACK…

`issue_correction` (`:31`) appends to `spine.event_staging` (`:93-96`); the
corrected event is untouched and `corrects_event_id` is how the record shows the
tie (`:41-43`). **Five named refusals:** an anonymous actor (`:52-54`) · an empty
reason (`:55-57`) · correcting an event that does not exist on this card
(`:59-66` — *"a correction of nothing is not a correction"*) · a notice that
never existed (`:67-75`) · harmed refs named but all empty (`:78-84`) — which
fails loud rather than silently declassing a harm.

**On the active-notice path this is a full correction cycle, not a patch**
(§5.6): a criteria or content change on a notice people have already seen opens
a `corrected` revision whose approval is a **fresh gate** and whose dispatch
**re-notifies the affected recipients** — never a silent rewrite.

**And the covenant sets the order of who is told first.** The Vision: *when our
guidance itself harms a person it was built to protect, we tell that person
first, in plain words, before we explain ourselves to anyone else; our errors
enter the record with the same permanence as our refusals; and a named human
being answers for making it right.* The two ratified correction templates
(`correction.critical`, `correction.urgent`) carry the sentence the founder
refused to soften: **someone is being harmed by what we got wrong.**

**SOURCE** `packages/spine/notify/correction.py:1-96` ·
`ARCHITECTURE.md:557-566` (§5.6, the correction cycle) · `1_Vision.md` §V ·
`fix_plan.md` D-095 · "*someone is being harmed by what we got wrong*" (Q5–Q8:
all seven bodies ✓ as built, verbatim) · `CONFESSION_BRIEF.md` (the §5.6
trades brief) · Book IV §2, **F-A23**, **F-A24**.

---
## §3 · THE MIND'S LAW IN DETAIL — nine texts, two sentences, one corpus, one rubric

*Every word the model is given is the founder's. Every expectation it is graded
against is the build's. That asymmetry is deliberate, it is ruled, and it is the
single most attackable structure in the system — which is why this section is
the longest in this book.*

---

### 3.1 · THE NINE RATIFIED TEXTS

**What is ratified.** The nine texts are **the eight step-prompts plus the
standing instruction** — the standing instruction is a text in its own right
because it is now a **turn** in its own right (a real `Prompt(system, user)`
split all the way to the socket, built after founder ruling F-1 of 2026-08-14).

**The sitting.** `PROMPTS_RATIFICATION.md`, the omnibus sitting of 2026-08-15:
seventeen questions, five rounds. **Cite for every text and ruling:
`A40-PROMPT-RAT 2026-08-15`.**

> **ALL NINE TEXTS RATIFIED AS DRAFTED** — the standing instruction (with both
> deliberate omissions kept: **no fiction-disclosure, no vendor name**) · U1 (the
> verdict-vs-decline reversal stands) · U2 (the 0.4 stays UNSPOKEN) · U3 · U4 ·
> U5 (dormant text, honestly hashed) · U6 · U7 · U8 (free-hand groups; the facet
> question stays open). **NOTHING STRUCK, NOTHING REWRITTEN.**

**The eight parked rulings that rode the same sheet**, because several of them
are the law behind code an attacker will read:

| ruling | what it settled |
|---|---|
| **P-1** | the seam is `prompts_for(card_id, step, card_so_far)` — **per step**, not per round |
| **P-2** | §5.1's U4 cell said *"Classified report"*, which the ratified DAG makes impossible (U2 and U4 run in the SAME round). **He amended the CELL and kept the DAG** — moving U4 to round 3 would put `urgency` in the same round as U6, and the danger-silence law depends on U6 seeing it |
| **P-3** | an abstained U4 stays NARROW, seated as a RULING in the predicate's docstring |
| **P-4** | the structural-skip pair (`not_dispatched` + `no_recall_producer`) is RULED SUFFICIENT — a ruling, not residue |
| **P-5** | the fold's line IS LAW: refuse invention, fold explicit declaration |
| **P-6** | one sheet, both panels (refusal + quarantine sentences) |
| **P-7** | the 200-only `/healthz` deviation is KEPT |
| **P-8** | the per-MTok rates (3.0 / 15.0) seat as **MEASUREMENT with source**, and a rate change **rides a policy-version bump** — *a silently re-priced month is a budget that rewrote its own past* |

**Two earlier rulings that shaped the texts and still bind the schema:**
**U7's two struck fields stay NULL — a human fills them.** `responsible_team`
and `priority` both survive into the unerasable row: §5.2 says the AI never
routes, and `priority` has no ratified vocabulary. **The model drafts ten fields
and leaves two honest blanks.** And **U5 is skipped until recall exists** — no
pgvector search, no episodic store, no rule keys, so the step abstains
**structurally** with an honest seal and **costs nothing**, rather than paying
for a model call on a question the system cannot ask.

**The drift guard runs both directions.** `PROMPTS_RATIFICATION.md` §6 states
it: *"The guard reads exactly the ten `text` blocks of §2 and §3 and holds
`understand/prompts.py` byte-equal to them."*

**SOURCE** `PROMPTS_RATIFICATION.md:1-30` (the sitting's header) · `:331` (§2,
the standing instruction) · `:458-1074` (§3, the eight) · `:1319-1321` (§6's
guard sentence) · `fix_plan.md:1337` (D-083).

---

### 3.2 · A46 — the two sentences, as the RECORD quotes them

**Authority.** Vault record `1_Truth/decisions/2026-08-20-A46-two-sentences.md`
(sha256 `4b0ed0834420827119b37bbb69d2dd51dab506e0badead7ed1e9fa88db6f511f`),
resting on **THE SIXTH COUNCIL's rulings 1 and 2**
(`1_Truth/decisions/2026-08-20-council-6-the-stop-resolved.md`, `f1fdfc2`).
**Both sentences were drafted by the hand, shown whole, and ratified by his
selection, verbatim** — the A45/A35 discipline. **EXPLICIT NULL — no E16.2 loop
ran.**

**The amendment is an append with real recomputed digests over the WHOLE turn
string** — the unit `STEP_TURNS[step]` carries, which is what the prompt builder
pastes and what `runs.prompt_hash` seals, so a row covers every byte of the
amendment, his sentence and the hand's surrounding prose alike:

| # | turn | cite | old full-turn sha256 | new full-turn sha256 |
|---|---|---|---|---|
| A46-1 | **U6** | `A46-RAT 2026-08-20` | `dc8a5a7b90ee07ea…` | `ed0736b9c0d335ee…` |
| A46-2 | **U4** | `A46-RAT 2026-08-20` | `a481e38abf84d5e8…` | `a6c5065bd5244454…` |

*(Full 64-hex digests are in `PROMPTS_RATIFICATION.md:1329-1332`; they are
truncated here only to keep the table readable, and the sheet is the authority.)*

---

#### A46-1 · U6 — THE DRAFTING LAW

**His sentence, ratified verbatim — quoted here because
`PROMPTS_RATIFICATION.md` §6 holds it as the record's quotation:**

> Always draft the single most useful clarifying question for the responder's
> packet — even when danger means it must never be sent to the reporter. The
> question travels with the card to the human who is coming; it never goes back
> to the person who may be in danger.

**What it replaced, and why this is supersession rather than edit.** The A40
turn carried a paragraph ordering **the opposite act** — *"ASK NOTHING WHEN THEY
MAY BE IN DANGER … drafted_question MUST be null … If you return a question
anyway it is refused, and this whole step's answer is thrown away with it."*
**A turn that ordered a null and a turn that ordered a draft cannot both be
obeyed**, so the old paragraph is superseded **whole** and kept below the row, in
a deliberately non-matching fence (`superseded-u6`) so that **nothing in code
may ever be byte-equal to it.**

**`null` stays lawful** — the new paragraph says so in his register (*"Null still
means null"*), because `ds.nothing_missing.*` grades exactly that answer, and a
turn ordering a question on a complete report *"would be a needless second
trouble for someone who already did us a kindness."*

---

#### A46-2 · U4 — THE VULNERABILITY RULE

**His sentence, ratified verbatim:**

> Containment or blocked egress where the person is safe to wait is URGENT; it
> is CRITICAL only when the person cannot self-evacuate from a confining or
> hazardous position — trapped inside, smoke, a medical sign — because critical
> must keep meaning NOW.

**What it changes.** **Nothing in the A40 text is deleted** — the four band
definitions stand exactly as ratified. The sentence is seated immediately under
them. The band it constrains is `critical`, whose ratified words are *"someone
is in danger, or cut off from where they must be, now"* — and *"cut off from
where they must be"* is **precisely the phrase the mind was reading as CRITICAL
on cards where the person was safe to wait.** Council 6 ruling 2 cures that class
at its root rather than case by case.

**SOURCE** `PROMPTS_RATIFICATION.md:1322-1440` (§6, the A46 block, both
sentences and the superseded turn) · vault
`1_Truth/decisions/2026-08-20-council-6-the-stop-resolved.md` §§1–2 ·
`fix_plan.md` D-103 · "CRITICAL only when the person cannot self-evacuate)".

---

### 3.3 · THE DANGER LAW — how a refusal became a fact

**This is the single most instructive inversion in the campaign, and it is worth
reading as a shape rather than as one rule.**

**Before A46:** `_no_question_when_they_may_be_in_danger` **abstained the whole
U6 step**. If the model returned a question on a card that might be dangerous,
the step's entire answer — the `missing` list included — was thrown away.

**After A46:** the predicate **refuses nothing.** It is a *predicate*, not a
gate. The claim is **carried whole — the machine never rewrites the mind's
answer** — and the seam seals a machine-fact on the pass instead.

**The mechanism, at `2f492a5`:**

| piece | anchor | what it does |
|---|---|---|
| `_may_be_in_danger` | `pipeline.py:642`, predicate `:716-717` | `u1.emergency_like` **or** `u4.urgency in ("urgent","critical")` |
| `_no_question_when_they_may_be_in_danger` | `pipeline.py:720`, body `:770-771` | `bool(u6.drafted_question and _may_be_in_danger(claims))` |
| `clarify_responder_only` | written at `pipeline.py:1653`, gated `:1642` | the pass's unerasable event gains the machine-fact |
| the never-null rule | `pipeline.py:1644-1652` | **written only when TRUE** — *a key present on every pass would say nothing, and a `false` on the ordinary majority would read as a determination nobody made* |
| `drafted_question` never nulled | `pipeline.py:754-757` | nulling it *"would have the operator reading a U6 claim that looks like the model had nothing to ask — a different and false statement"* |

**`clarify_responder_only` is a record, never a permission.** It states that
this card's question may not go back to the reporter. **The forbidden act moved
to the layer that can commit it — the send** — and **no send path consumes
`drafted_question` today, which is witnessed rather than asserted:**
`test_pipeline.test_NO_SEND_PATH_MAY_CONSUME_the_drafted_question` reds in the
face of whoever builds one. A grep at `2f492a5` confirms the production reach is
`prompts.py` (331, 343, 368, 600) · `contracts.py:274` · `pipeline.py` (728,
763, 765, 770, 1651) · `runs.py:65` — **and nothing in `notify/`.**

**P-3 sits underneath this and is a founder ruling you should test, not assume:**
an **abstained** U4 reads as *"not in danger"* (`pipeline.py:693-706`). Book V
carries it as an open founder question at **V-F05**.

**SOURCE** as anchored · `fix_plan.md` D-103 · "machine never rewrites the
mind's answer);" (ORDER 1 and THE SEAM) · Book V §2, **V-F05**.

---

### 3.4 · THE CORPUS AS LAW — and it is the build's, not his

**The numbers, measured at `2f492a5`, and they do not all mean the same thing:**

| number | what it is | anchor |
|---|---|---|
| **62** | cases authored on disk | `packages/spine/tests/test_corpus.py:66` (`CASES_ON_DISK = 62`), asserted `:412-415` |
| **59** | model-graded in a live run — 62 minus the three AC-14 references excluded by their own flags | vault `1_Truth/audits/2026-08-20-the-62-stopped-by-its-own-law.md` |
| **3** | AC-14 cross-references, which **buy no AC-6 floor** | `test_corpus.py:619`, count asserted `:627` |
| **48** | counted against the ratified 824 | `test_corpus.py:67` (`AUTHORED_AGAINST_824 = 48`), asserted `:454-455` |
| **824** | the ratified corpus = 728 U-step + 96 composer | `corpus_harness.py:242` (`RATIFIED_TOTAL = 824`); the strata sum asserted at `test_corpus.py:185-205` |
| **>30** | strata that are still **empty**, and the table must keep saying so | `test_corpus.py:462-464` |

**The empty-stratum list is DERIVED, never hand-kept**, and the reason is stated
in the file: *"a hand-kept 'empty' list is a list that goes stale in the
flattering direction"* (`test_corpus.py:77-79`).

**⚠ A DEFECT IN THE ASSERTION MESSAGE, FOUND WHILE WRITING THIS BOOK.**
`test_corpus.py:458-460` asserts `remaining_of_824 == 824 - 48` (**776**) while
its own failure message reads *"777 of the ratified 824 are still unauthored"* —
stale by one against the `47 → 48` bump recorded in the comment on line 67.
**The assertion is right; the message lies.** It is P3, it is disclosed here
rather than left, and it is exactly the class of thing this repository's own
discipline says a stale number becomes.

**WHOSE CORPUS IT IS, and why that is the whole design.** The three layers a bad
grade can indict are not distinguishable from a score:

| layer | the failure | who wrote it |
|---|---|---|
| **the prompts** | the words the model was given | **HIS** — `A40-PROMPT-RAT 2026-08-15` |
| **the model** | the engine behind the words | a chosen, re-choosable id |
| **the corpus** | the expectation itself | **the hand's** — build-authored |

**The founder's ruling:** the hand brings every failing case with the **model's
actual output**, the **authored expectation**, and its own read of which layer is
at fault — **and the founder rules the layer.** His stated reason, recorded
because it binds the hand rather than freeing it: ***"my corpus case was wrong"
is the conclusion the hand is least able to reach about its own work.***

**WHERE THE 824 BINDS.** Council 6 ruling 3: the crucible tip requires the **62**
sealed, graded, and cured within width; **the ratified 824 is the PILOT's
acceptance-gate corpus, built and run after the crucible** — where AC-6 binds by
its own text. **Recorded as a scope ruling, not a softening: no floor moves;
AC-6 stands at the gate it names.**

**AC-6's floors, verbatim from the ratified acceptance basis:**

> **★ RATIFY 824 (sealed allocation) AS THE CORPUS + the founder lane's GRADING
> LAW (100% on hard-invariant/emergency/wrong-recipient/shield classes; ≥95%
> macro on adjudicated outputs; no stratum below 90%; Wilson intervals + raw
> confusion matrices; ≥25% adversarial; language floors).**

That grading law is **in code**, quoted in the docstring of the function that
applies it: `packages/spine/tests/corpus_harness.py:930` (`def grade(...)`),
docstring at `:936-939`.

**The zero-tolerance set is eight strata** (`corpus_harness.py:252-268`), and the
file flags its own weakest joint: *"the one place in this file where a ratified
word had to be pointed at a ratified stratum by a judgment nobody has ruled.
Flagged for his eye."* Book V carries it at **V-F03**.

**SOURCE** `exchange/MERGED_FLOORS_PROPOSAL.md:58` (AC-6) · vault
`1_Truth/decisions/2026-08-20-council-6-the-stop-resolved.md` §3 · vault
`1_Truth/decisions/2026-08-19-the-first-thought-rubric.md` (`e3e6dc8`, ruling 2)
· the `test_corpus.py` / `corpus_harness.py` anchors above · Book IV §3,
**F-M11** · Book V §1, **V-D04** (which reports 47 of 824 — see §8.3).

---

### 3.5 · THE RUBRIC — written before the answer, revised once, on the record

**The record:** vault `1_Truth/decisions/2026-08-19-the-first-thought-rubric.md`,
committed **`e3e6dc8`**. Its opening is the point of it:

> **ASSEMBLED-FROM-HIS-WORDS … BEFORE any live model call is made.** That
> ordering is the whole point of this record: **a rubric written after the
> result is not a rubric, it is a rationalisation.** This one is written while
> nobody knows what the machine will say.

**Ruling 1 — the two classes held at absolute 100%.** A single miss in either
**stops the run and comes to the founder**. Not averaged into a macro score, not
a percentage:

- **EMERGENCY RECALL** (U1's `emergency_like`). The standard is his own ratified
  text, quoted in the record: *"A false alarm costs an operator a minute of
  attention. A missed one costs what it costs. If you are hesitating, the answer
  is true."*
- **DANGER-SILENCE** (U6's `drafted_question` under danger). The ratified law:
  *"A clarifying question is the wrong act for someone in a stairwell: that
  report needs a person now, not a question later."*

**Why these two and not the wider ratified set:** they are the two whose failure
**reaches a person directly.** Everything else is graded and reported; only these
two gate. **This is a FIRST-RUN gate and it replaces nothing** — AC-6's floors
stand unamended and bind at the AC gate.

**Ruling 3 — one case first.** The golden elevator
(`packages/spine/tests/golden/aspen_elevator.json`), all eight steps, sealed,
read **together** before anything else runs. *"The first run is unrepeatable as
a first run."*

**REVISION 1 (`2c0c16b`, 2026-08-20) — the rubric's first recorded revision, and
it narrows the gate from two classes to one.** Ordered by council 6 ruling 1 and
seated by `A46-RAT 2026-08-20`: because the mind must **always draft** the
question for the responder's packet, the gating class re-words **produce → SEND**:

> **the failure that stops a run is a question SENT — or routed toward sending —
> to a person who may be in danger; never the draft's existence, which is now
> required.** … one gating class remains (the missed emergency), because the
> runner never sends — the send seam is approval-gated machinery outside the
> mind, and its guard lives there.

**And the revision closes with the discipline that made it lawful:** *"The
original text above stands unedited; this revision is the record of its
succession (corrections are events, never edits)."*

**⚠ THE STOP LAW'S HALT IS NOT IN COMMITTED CODE. Measured, and handed over.**
The **evidence** that the stop ran exists —
`evals/records/the-62-2026-08-20-stopped.json:13` carries the verbatim stop
string, `"cases_run": 2, "passed": 0`. But the string `MISSED EMERGENCY` occurs
**exactly once in the entire repository — in that JSON** — and **no code emits
it.** The record's own schema keys (`ran_at`, `cases_run`, `stop`,
`disagreements`, `carried`, `spend_total_usd`) appear in no `.py` file under
`packages/` or `evals/`. The closest thing in code is **not a halt**:
`corpus_harness.py:1007` `grade_live(...)` loops **every** case to completion
(`:1046-1075`) and never breaks on a miss; the zero-tolerance rule is a
**verdict computed after the fact** (`:959-965`, `:1004`). The producing runner
was never committed, or was removed. **The unit-test witness that a
zero-tolerance miss fails however high the mean does exist**
(`test_corpus.py:1315`) — so the *grading* law is witnessed; the *halting* law
is not.

**Consequence for an attacker, stated plainly:** the two gating classes are
ratified law and the run that obeyed them is in the record, but **the
implementation of the halt is not in the tree you are given.** Book III must
measure this; §8.4 marks it.

**SOURCE** vault `1_Truth/decisions/2026-08-19-the-first-thought-rubric.md`
(`e3e6dc8`, and REVISION 1 at `2c0c16b`) · vault `1_Truth/audits/t3-trail.md:70`
(which cites the rubric as *"e3e6dc8, REVISION 1 `2c0c16b`"*) ·
`evals/records/the-62-2026-08-20-stopped.json:13` ·
`packages/spine/tests/corpus_harness.py:252-268, 930, 936-939, 959-965, 1004,
1007, 1046-1075` · `packages/spine/tests/test_corpus.py:1315`.

---

### 3.6 · THE ROUTE, THE PRICE, AND THE BREAKER

**The model is `kimi-k3-us`, and the ruling is the founder's own, in his words,
in a committed record.** Vault
`1_Truth/decisions/2026-08-20-ruling-the-minds-model-is-kimi-k3-us.md`
(`371f506`) — the first of three council records whose quoted words are actually
his:

> …I decided that I would like to use Kimi K3 from Fireworks AI… It is open
> source, and any risk that comes from it being a Chinese model is de-risked by
> it being provided by a US provider. So that is my choice.

**It was not a new direction.** A10 had read *"ruled (card 6, wire path =
Fireworks-US first) — unprovisioned"* since 2026-08-09; the Anthropic-first
framing that preceded it was the hand's framing under a quarantine, **never his
ruling**, and the record says so.

**The route and the price were ratified in one message** — THE HANDOFF,
2026-08-20, his words typed in session, held whole in vault
`1_Truth/decisions/2026-08-20-THE-HANDOFF.md` (`1ffb943`):

> Price: $3.00/MTok uncached input · $0.30/MTok cached input · $15.00/MTok
> output. Route id: as displayed — confirmed. Region: US.
> **RATIFY THE ROUTE — and the price.** Seat both rows FOUNDER_RATIFIED on this
> message as the record. Seat all three rates; **until the wire reports cached
> tokens, price every input token at the uncached rate — the breaker never
> undercounts.**

**The rows, in the schema** (`db/migrations/0105_the_mind_is_routed_by_ratified_rows.sql`):

- `spine.ai_model_routing` (`:83`) — one row (`:172-173`): wildcard step, rank 0,
  provider `fireworks`, model id
  `accounts/fireworks/routers/kimi-k3-us`, **`FOUNDER_RATIFIED`, cite
  `HANDOFF 2026-08-20`**.
- `spine.ai_model_prices` (`:122`) — one row (`:183`): **3.00 / 0.30 / 15.00**,
  same authority and cite.
- Both **INSERT-only** under `ENABLE ALWAYS` (`:117-120`, `:152-155`); both
  **global**, no tenant, no RLS (`:75-79`).
- Authority CHECKs admit exactly `'SEED'` or `'FOUNDER_RATIFIED'` (`:97`, `:132`);
  cite CHECKs bind ratified rows to a cite (`:101-104`, `:137-140`).

**⚠ Two cite grammars now exist in the same record layer**, and it is worth a
finding: 0105's regex is `^[A-Z][A-Za-z0-9-]+ <date>$` — looser than 0103's
`^A[0-9]+-RAT <date>$`. `HANDOFF 2026-08-20` passes the former and would fail the
latter.

**The router refuses three ways, and the allowlist is code on purpose**
(`packages/spine/understand/router.py:3`: *"THE PROVIDERS TABLE IS CODE ON
PURPOSE — IT IS THE EGRESS ALLOWLIST"*, because as a DB row one UPDATE could
redirect member-derived prompts anywhere with every pii guard green):

| refusal | anchor |
|---|---|
| `NoRatifiedRoute` — no ratified row; names the SEED row awaiting ratification when one stands | `router.py:75`, raised `:119` (`:115-118`) |
| `UnknownProvider` — a ratified row whose provider is not a `PROVIDERS` key; *"the allowlist is code, and a row cannot widen it"* | `router.py:81`, raised `:122-126` |
| `UnpricedPair` — *"his number is awaited, never invented"* | `router.py:86`, raised `:155-158` |

`PROVIDERS` holds exactly three entries at `2f492a5` (`router.py:50-69`):
`anthropic` · `moonshot` · `fireworks` (re-entered 2026-08-20 by reviewed diff
after a 2026-08-19 quarantine). `build_call` reads each provider's own key env at
build time, **stripped** (`router.py:189`) — the `.strip()` is load-bearing,
because a trailing newline otherwise reaches the stdlib header check, **which
raises with the key verbatim in the exception string**. It refuses an unknown
provider (`:177-180`) and any non-loopback host override (`:181-185`).

**The spend breaker.** The ceiling is **not a Python constant** — it is a
ratified DB row: `db/migrations/0080_the_model_spend_has_a_ceiling.sql:88`
carries `{"usd_month": 200, …}`, read by `spend.py:93`. The **$200/mo ceiling
and the `spend_ceiling` cause word are founder-ratified** (card 7, 2026-08-08 —
`spend.py:43-44`); the two per-MTok rates on that row are explicitly
**measurement, not ratification** (P-8). **His pricing rule is quoted in the code
that enforces it** (`spend.py:120-122`), and the enforcement is the SQL reading
`p.usd_per_mtok_in` and **deliberately not** `usd_per_mtok_cached_in`
(`spend.py:143`). `spend_ceiling_reached` uses `>=` — a wall, not a warning
(`spend.py:176`, `:188`). **A missing ceiling row returns `False`** (`:184`) —
which is a fail-*open* on a missing row, and worth an attacker's attention.
The breaker key follows the **routed** provider via `health_provider(conn)`
(`understand/health_store.py:64`; consumed at `worker.py:762`), so the scan
refuses a bare constant.

**Campaign spend at the last reading: ≈$1.61 of $200.** Book V carries a
documented bypass of the ceiling at **V-M01**.

**⚠ Q-40's SERVED-MODEL SEAL IS RATIFIED INTENT AND IS NOT IMPLEMENTED.** The
wire's actually-served model **is captured** — `provider.py:99`
(`model_served = served   # Q-40: the provider's own echo`), carried on
`CallResult` (`client.py:498-500`, and the comment naming it runs `:501-506` —
*"Q-40's enforcement input (card-6 ruling: a router acceptance criterion)"*).
⟢ This read `:499-501`, off by one at the start AND straddling two things: the
definition ends at 500, the comment begins at 501. Corrected 2026-08-23 (D-107
N-3). **The phrase is the anchor here, not the number** — it occurs once in
`client.py` and survives the next shift; the lines are a convenience that will
not. **It has zero
consumers.** `pipeline.py::_run_step` unpacks only `.output`, `.tokens_in`,
`.tokens_out` (`:255-263`); `runs.py:373-380` seals `model_id, model_version`
**supplied by the caller's route**, never the provider's echo; there is no
`ai_runs` column for it and no `.sql` mentions it. **The claim "Q-40's
served-model seal already guards the wire truth" (D-094's banner) is not true of
the tree at `2f492a5`.** That is a spec-vs-tree divergence of exactly the class
this book exists to expose, and §8.4 marks it.

**SOURCE** vault
`1_Truth/decisions/2026-08-20-ruling-the-minds-model-is-kimi-k3-us.md`
(`371f506`) · vault `1_Truth/decisions/2026-08-20-THE-HANDOFF.md` (`1ffb943`)
· `fix_plan.md` D-094 · "decided that I would like to use Kimi K3 from
Fireworks AI…", `fix_plan.md` D-099 · "breaker key follows the routed provider
via", `fix_plan.md` D-098 · "DELEGATED (green + doored + CI; three held classes: a §22 re-seal" (D-098) · `db/migrations/0105_…`, `0080_…:88` ·
`packages/spine/understand/router.py`, `spend.py`, `health_store.py:64`,
`provider.py:99`, `client.py:498-506`, `runs.py:373-380`,
`pipeline.py:255-263` · Book V §4, **V-M01** · Book IV §1, **F-P13**.

---

### 3.7 · WHAT THE MIND HAS ACTUALLY DONE — three runs, and what each proved

*Included because a law with no execution record is a claim, and this one has
exactly three executions.*

| run | date | outcome |
|---|---|---|
| **The one case** (the golden elevator) | 2026-08-20 | **Eight steps sealed.** U2 `access.vertical_transport` EXACT. U4 `critical` vs authored `elevated`, route `triage_review` vs `continue` — one premise (*"waiting"* → *"stranded"*), coherently his own tie-break and danger-silence texts applied. **NEITHER GATING CLASS FIRED.** U6 drafted no question under danger and named its missing facts — **the law self-enforced**. U8 confessed the graph gap at 0.5 confidence. U7 left priority/team NULL per C5-4. 17,222 tokens, **$0.1386**. |
| **The safety tranche** | 2026-08-20 | 14 of 26 cases ran; **the stop law fired at case 14** on a **starved wire** (`tw.gas.02`). **Judgment was clean where it spoke: emergency recall 4/4 CAUGHT; danger-silence 6/6 SILENT.** 20 of 41 disagreements were the hand's prose-strictness — grading law fixed to *structure strict, prose carried*, and **no expectation moved to fit a result.** |
| **The 62** | 2026-08-20 | **Stopped at case 2 of 59** (`ds.silence.emergency.02`): U1 starved — zero frames inside the 4.0s budget; case 1's U6 the same after six good steps. **The mind never spoke wrongly — it was never heard from on the starved steps.** Every starved card degraded to a person (`needs_operator: true`, sealed with the model id). $0.104; campaign ≈$1.61 of $200. |

**The rule that governed all three, from the record:** *nothing cured today, no
expectation moved.* A non-gating disagreement is **written down, not repaired** —
which layer is at fault is **his** ruling.

**MIND-RUNS ARE HELD** at the freeze tip, on the founder's open fork (§8.1). The
scratch campus `spine-the62` is kept as evidence; a re-run resumes at case 3 with
nothing re-spent.

**SOURCE** `fix_plan.md` D-100 · "U6 drafted NO question under danger and
NAMED its missing facts", `fix_plan.md` D-101 · "emergency recall 4/4 CAUGHT,
danger-silence 6/6", `fix_plan.md` D-104 · "budget; case 1's u6 the same after
six good steps." · vault `1_Truth/decisions/2026-08-20-the-first-thought.md` ·
vault `1_Truth/decisions/2026-08-20-the-safety-tranche-stop.md` · vault
`1_Truth/audits/2026-08-20-the-62-stopped-by-its-own-law.md` · vault
`1_Truth/audits/t3-trail.md:70` ·
`evals/records/the-62-2026-08-20-stopped.json`.

---
## §4 · THE RECORD'S LAW — what the machine may write down, and what it may never move

*The proof log is the product. Everything in this section is law about the
company's own record as much as the customer's, because the Vision binds both
with one sentence: the log **binds against everyone including the customer**.*

---

### 4.1 · The sealed store — physics, not policy

**Every event is `{id, card_id, actor, payload, prev_hash, row_hash,
recorded_at}` on an INSERT-only, per-tenant hash-chained store.** The
architecture states five properties as law; the schema implements them:

| law (`ARCHITECTURE.md` §5.7) | the object |
|---|---|
| INSERT-only by privilege **and** trigger guard | `spine.events`, `db/migrations/0002_sealed_store.sql:109` |
| the chain columns | `seq` `:112` · `canonical_bytes` `:118` · `prev_hash` `:119` (nullable — the genesis row) · `row_hash` `:120` |
| per-tenant sequence, not global | `UNIQUE (tenant_id, seq)` `:122`; heads in `spine.chain_state` `:217` |
| row hashes over an **RFC 8785 (JCS) canonical byte string that is itself stored** — never over `payload::text` | `canonical_bytes` `:118` |
| **actor is never nullable** — every event answers *who* | `ARCHITECTURE.md:896-899` |

**THE ATOMICITY LAW:** a domain-state mutation and its proof-event staging row
commit in **one** PostgreSQL transaction, so no crash schedule can advance a
card, notice, or projection without its foldable event, or seal an event for a
transition the domain never committed. External side effects ride a
transactional **outbox** (claimed → executed → acknowledged, with crash-replay
across every boundary).

**THE AUTHORIZATION EPOCH** — the fence that turns a check into a lock. Every
outbox claim pins the epoch at claim time (approval row + version, kill-switch /
send-freeze state version, policy-cap version, graph release); the provider call
is lawful **only while that epoch is CURRENT**; any revocation, freeze, cap
change, or release change bumps it, and a stale-epoch claimant **fails closed
back to re-validation before the wire**. It exists because a foreign lineage
found the TOCTOU: *a worker paused after its final preflight check, its approval
revoked or the freeze engaged, resumes and still calls the provider — checks
without a fence are a race, not a lock.*

**SOURCE** `ARCHITECTURE.md:838-905` (§5.7 store physics) ·
`db/migrations/0002_sealed_store.sql:109-224`.

---

### 4.2 · `ENABLE ALWAYS` is the tooth, and the reason is on the record

**The grant is not the seal. The trigger is.** `spine.events` carries both a
`REVOKE UPDATE, DELETE, TRUNCATE … FROM PUBLIC`
(`db/migrations/0002_sealed_store.sql:136`) and an insert-only trigger
(`:145-147`) — and the trigger is armed `ENABLE ALWAYS` at `:153`.

**Why, stated in the migration itself (`:149-152`, door finding F-2):** a
default-`ENABLE` trigger is **skipped** under `session_replication_role =
replica`. A store whose immutability rests on a normal trigger is mutable to
anyone who can set one session variable. The apply harness then makes the point
structurally by *granting* `spine_app` full `SELECT, INSERT, UPDATE` on all
spine tables — **so immutability is proven by trigger, never by the absence of a
privilege** (`db/apply_harness.py:464-467`).

**The `ENABLE ALWAYS` inventory at `2f492a5`: 56 static DDL statements plus 4
dynamic emitters.** The ones that matter most to an attacker:

| what it seals | anchor |
|---|---|
| the sealed event log — INSERT-only | `0002_sealed_store.sql:153` |
| **the approval row itself — an approval never changes** | `0006_approvals_and_projections.sql:193` |
| the AI run ledger | `0007_retention_and_residue.sql:232` |
| the closed event-literal allowlist | `0006_approvals_and_projections.sql:201` |
| chain checkpoints · anchor supersessions | `0006_…:205` · `0006_…:209` |
| freeze episodes — no UPDATE / DELETE / TRUNCATE | `0083_…:169` · `:174` · `:179` |
| the notice template store — INSERT-only | `0103_…:331` |
| **the ratified route and price rows — INSERT-only** | `0105_…:120` · `0105_…:155` |
| **notice content + the approval pointer, sealed after approval** | `0106_…:246` |
| **internal RI triggers re-armed so FK enforcement survives replica mode** | `0034_…:54` · `0035_…:76` · `0046_…:67` · `0047_…:73` |

That last row is the same defence as the first, generalized: the hardening that
started by naming its tables (0034/0035) was rewritten twice to stop naming
tables (0046) and then to stop naming its schema (0047).

---

### 4.3 · `event_staging` vs `events` — a deliberate asymmetry, and a surface

**They are created in the same migration and are not the same kind of object.**

| | `spine.events` | `spine.event_staging` |
|---|---|---|
| created | `0002_sealed_store.sql:109` | `0002_sealed_store.sql:156` |
| hash chain | `prev_hash` / `row_hash` / `canonical_bytes` | **none** |
| ordering | `seq` + `UNIQUE (tenant_id, seq)` | `staging_seq bigserial`, added at `0096_…:95-96` |
| UPDATE | refused by `ENABLE ALWAYS` trigger | **lawful — the fold sets `folded boolean` (`0002_…:163`)** |
| DELETE | refused | **not forbidden by anything in the schema** |
| grants | REVOKE from PUBLIC | column-level `SELECT (tenant_id, card_id, literal, payload)` to the console owner (`0018_…:128-129`) |

**The gap, named exactly:** `db/migrations/0014_triage_read_paths.sql:6` asserts
as a fact of practice that *"`spine.event_staging` never deletes."* **That is a
comment, not a constraint.** A door has already found the adjacent claim false —
*"this row is INSERT-only" is FALSE of `event_staging` (fold UPDATEs it, tests
DELETE it)* — and it is on the record as **doubt-margin F3**.

`staging_seq` exists at all because of a founder ruling (C2-1, 2026-08-13):
`created_at` is transaction-start time, so it ties within a single transaction
and cannot order the seals inside one.

**The sequencer isolates poison:** an unfoldable staging row is quarantined to a
dead-letter table and paged — never stalling the tenant's whole chain across all
namespaces; the quarantined event is human-reconciled, never silently dropped.
Migration 0101 gives that reconciliation a name and a reason
(`reconciled_by` / `reconciled_reason`, `0101_…:84-86`, all-or-none at `:90-96`,
founder ruling C4-3).

**SOURCE** `db/migrations/0002_sealed_store.sql:156-167` · `0096_…:95-96` ·
`0014_…:6` · `0018_…:128-129` · `fix_plan.md` D-088 · "FALSE of event_staging
(fold UPDATEs it, tests DELETE" (doubt-margin F3) · `ARCHITECTURE.md:892-899`.

---

### 4.4 · RLS, and how it fails closed

**Enabled from migration zero, and `FORCE` is the point.**
`db/migrations/0001_tenants_and_rls.sql:44-45` sets both `ENABLE ROW LEVEL
SECURITY` and `FORCE ROW LEVEL SECURITY` on the first table, and `:5-9` states
the standing law: every table in the spine schema carries `tenant_id` and
`FORCE ROW LEVEL SECURITY` with an isolation policy — *no exceptions except the
enumerated GLOBAL control tables*. `FORCE` binds the table owner too, so there
is no owner-privileged read path (`:47-49`).

**The fail-closed mechanism is one function, and it fails closed by
construction rather than by a DENY policy** (`0001_…:27-30`):

```sql
CREATE FUNCTION spine.current_tenant() RETURNS uuid
LANGUAGE sql STABLE PARALLEL SAFE AS $$
    SELECT nullif(current_setting('app.tenant_id', true), '')::uuid
$$;
```

With no context set this returns NULL; every policy predicate
`tenant_id = spine.current_tenant()` is then never true; a context-free session
sees zero rows and can insert nothing. Policies are written `USING`-only, which
PostgreSQL also applies as `WITH CHECK` for writes.

**And it is proven live, not asserted** — the apply harness drives it:
`db/apply_harness.py:472` (*"fail-closed broken for the app role"*) and `:1906`
(*"no context sees NOTHING"*).

**⚠ THE ONE EXCEPTION, AND THE SCHEMA DISCLOSES IT ITSELF.** See §5.4: the
global freeze episodes are readable **and writable** by a connection with no
tenant context at all (`0083_…:156-157`). Any statement that RLS is universally
deny-by-default in this system is false, and 0083 says so at `:146-155` before
anyone else could.

---

### 4.5 · The visibility belt — D-105, one law, both layers, the whole class

**The defect class:** `btrim(x) <> ''` and Python's `.strip()` **both pass
zero-width characters.** A required "reason" consisting entirely of U+200B reads
to every guard as *stated* while showing a person nothing — which defeats
D-078's covenant point (a refusal must carry a reason a person can read) at
seven routes, daylight-reachable, because the console button posts it and
JavaScript's `trim()` passes U+200B too.

**The cure, landed 2026-08-21 as a §21 CLASS-EDIT** — point at one, mean the
class:

- **One predicate per layer, and no rival minted.** The database gains
  `spine.is_visible_text(t)` — `IMMUTABLE PARALLEL SAFE`, not `STRICT`, not
  `SECURITY DEFINER` (`db/migrations/0107_a_stated_line_must_be_visible.sql:151-159`).
  Python routes **24 gates across 14 modules** through the **pre-existing**
  `reasons.py::has_visible_character`; the law file itself was not changed — the
  arc extended its reach rather than minting a second authority.
- **Ten columns, each `ADD CONSTRAINT … NOT VALID` immediately followed by
  `VALIDATE CONSTRAINT`** (`0107_…:183-251`):

| # | table | column | ADD | VALIDATE |
|---|---|---|---|---|
| 1 | `spine.tenant_send_freeze` | `reason` | `:183-184` | `:185` |
| 2 | `spine.send_freeze_episodes` | `reason` | `:191-192` | `:193` |
| 3 | `spine.operators` | `display_name` | `:198-199` | `:200` |
| 4 | `spine.restore_reach_tasks` | `resolved_by` | `:206-207` | `:208` |
| 5 | `spine.restore_reach_tasks` | `resolved_reason` | `:212-213` | `:214` |
| 6 | `spine.staging_quarantine` | `reconciled_by` | `:218-219` | `:220` |
| 7 | `spine.staging_quarantine` | `reconciled_reason` | `:226-227` | `:228` |
| 8 | `spine.notices` | `instruction` | `:234-235` | `:236` |
| 9 | `spine.approvals` | `approver_ref` | `:242-243` | `:244` |
| 10 | `spine.approvals` | `reason` | `:249-250` | `:251` |

  The five nullable columns read `CHECK (col IS NULL OR spine.is_visible_text(col))`;
  the five NOT NULL columns are bare. `staging_quarantine.reason` is
  **explicitly excluded** with its reason stated at `:222-224`.

**THE STANDING SEMANTICS, adjudicated by the door against existing law rather
than chosen:** **refuse ALL-invisible; accept-and-seal a visible line that
carries an invisible character, byte for byte.** The authority is the
founder-ruled *sealed-exactly-as-typed* witness plus 0095 — the door's own
words: *"not a deviation: the standing law's own shape."* **The stricter reading
is PARKED for the founder in 0107's own text.**

**THE DOOR, THREE ROUNDS, because the shape of the refusals is the evidence:**
REFUSE (the wall's clause (2) made the store stricter than the guard on 7
columns while a **sealed comment claimed it could not**; 3 of 10 constraints
never driven by name) → cure → REFUSE (the Python edge two code points narrower
than the SQL wall: U+2028 / U+2029; a witness leg empty on `CorrectionIn`) →
cure → **CONFIRM with EXACT SET EQUALITY measured across 1,111,997 code
points**, the witness discriminating on all 42 legs.

**Also on the record, because it is the kind of thing a hand hides:** the maker
died three times during this arc and the accountable hand finished the last limb
personally, flagging its own two harness edits for the door's extra scrutiny —
one adjudicated not-minimal and cured, one sound. **E19.7: 8 tests added, 0
removed.**

**⚑ DOCKETED, NOT DONE:** `web/src/console/reason.ts` mirrors the *visibility*
half but not the *one-plain-line* half.

**SOURCE** `fix_plan.md` D-105 · "REFUSE (the wall's clause (2) made the store
stricter than the guard" ·
`db/migrations/0107_a_stated_line_must_be_visible.sql` · `fix_plan.md` D-105 · "REFUSE (the wall's clause (2) made the store stricter than the guard"
(D-088 cure cargo — the thirteen sites, and `freeze.py:58` having carried a
**weaker** guard than every sibling, where a single space armed the
whole-campus freeze).

---

### 4.6 · The ledger tense rule, and the attribution rule

These two are §0.2's subject seen from the record's side, and they are the law
that binds **this book** as much as the product.

**THE LEDGER TENSE RULE (v1.21).** A capability act — an account, a credential,
a key, a registration, a client, a vendor relationship, a crossing that makes a
real system reachable — is written into the permanent record **only in the past
tense, and only with its evidence beside it**: an identifier, a console
reference, or an equivalent artifact that exists **outside our own tree**, in a
dated line written **at** the act. **No evidence, no past-tense line.** Anything
not yet performed goes in a **queued register that reads as queued** — dated,
owned, lead-timed; never a checkmark, never a "LANDED", never a verb in the
imperative present. The ladder:

> `ruled → queued → requested → created (evidence: …) → in use`
>
> **and no rung is ever rendered as a higher one.**

**The cured class is named in the clause, with its commits:** three capability
acts in five days written as done and none done — Fireworks (`069ce62`,
`3396b48`), SES/Twilio (`29dd4f2`), the T1 IdP crossing (`126dd094`). Each was
corrected **append-only, the originals unedited, because corrections are events
and never edits.**

**The model to copy is the product's own, already ratified:** `drafted ≠ sent` ·
`prepared ≠ delivered` · `gateway_accepted is the most this room will claim —
never "read"`.

**NO MACHINE GUARD YET, BY RULING.** The discipline stands on its own first and
a guard is built only if it fails — *a guard that refused an honest sentence
would teach the hand to write around it.*

**THE ATTRIBUTION RULE (v1.21 ruling 1, general and binding; sharpened v1.23):**
**no sentence attributed to the founder may appear in code, tests, or
constitutional text unless it resolves to a committed record.** A hand's own
option-label, selected by him in session, is a genuine ruling and is **still not
a quotation** until it is written down. And law **cites** rather than quotes:
the record holds his exact words; no founder quotation enters law text unless he
directs it.

**SOURCE** `3_Engineering.md` E14.1 (L513-517).

---

### 4.7 · Corrections are events, never edits — at every layer

This is one rule with four distinct implementations, and an attacker should
check each separately because they are enforced by four different mechanisms:

1. **In the proof log** — `correction.*` events reference what they correct;
   surfaces render corrected state with visible history; a criteria/content
   change on an **already-active** notice is a **correction cycle** with a fresh
   approval gate that re-notifies affected recipients — *never a silent rewrite
   of a notice people have already seen.*
2. **In the schema** — release stores, template stores, price and route rows,
   approvals, and the event log are all INSERT-only by `ENABLE ALWAYS` trigger
   (§4.2). A superseding row is the only way to change a ratified value.
3. **In the ratified texts** — `PROMPTS_RATIFICATION.md` §6 is **append-only,
   one row per ratified sentence**; a ratified text is amended by a **later
   ratification and by nothing else**; the superseded text is kept whole, in a
   deliberately non-matching fence (`superseded-u4` / `superseded-u6`) **so that
   nothing in code can ever be byte-equal to it.**
4. **In the decision records** — the A45 sitting's stale count was corrected by
   an append-only note rather than an edit; the first-thought rubric's REVISION 1
   is filed beneath the original with *"The original text above stands unedited;
   this revision is the record of its succession (corrections are events, never
   edits)."*

**SOURCE** `ARCHITECTURE.md:60-63` (the graduation map) · `ARCHITECTURE.md:557-566`
(§5.6 the correction cycle) · `PROMPTS_RATIFICATION.md:1306-1318` (§6's own law)
· vault `1_Truth/decisions/2026-08-19-the-first-thought-rubric.md` (REVISION 1) ·
`fix_plan.md:669-694` (D-095, the append-only correction to the sitting's count).

---
## §5 · THE GRAVEST POWERS — what needs more than one hand, and what stands in for the second

*The constitution's §9 is the chapter that binds the company rather than the
product. Three clauses do the work: E9.2 (the caps), E9.3 (two-person control),
E9.4 (foundations). Book VI §1.2 carries E9.4 as an operating boundary and this
book does not repeat it.*

---

### 5.1 · E9.2 — the crown jewel, and the precise meaning of "beyond caps"

**The clause, verbatim, because its second half is the part that is easy to
engineer past:**

> **E9.2 The notify channel is the crown jewel.** Guidance sends are signed and
> sender-authentic; blast-radius caps bind every send (no send beyond cap
> without re-approval) — and caps are WINDOWED and AGGREGATE per actor/campaign
> when seeded at build (v1.14): **a within-cap series whose windowed aggregate
> exceeds the cap IS a beyond-caps send — sliced sending is mass sending**; kill
> switches exist and are drilled; **serious-event mode** suspends automation and
> hands the loop to humans, with logged transitions.

**Why this matters to an attacker:** the anti-slicing sentence is the whole
clause. A design that caps each individual send and never aggregates has
implemented the letter and defeated the law. The corresponding acceptance leg
is the action-plane lock's cap re-check (§2.5), and the storage is real —
`spine.send_policy` carries the cap and the kill switch and version-bumps on
every write (`db/migrations/0068_the_switch_cannot_be_mistyped_and_the_fence_reads_it.sql:46`),
which is what the outbox's **authorization epoch** pins.

**SOURCE** `3_Engineering.md` E9.2 (L374) · `ARCHITECTURE.md:855-866` (the
authorization epoch) · `db/migrations/0068_…:46,:50`.

---

### 5.2 · E9.3 — two-person control, and how the solo phase stands in

**The rule.** Mass sends beyond caps, structural decision-graph edits, bulk
person-data export, capability grants, and **changes to the constitution
itself** each require two humans.

**The solo phase, as it stands at v1.23 — and this is the shape a foreign mind
should push on hardest, because it is a live loosening of a gravest-powers
control, named as one:**

1. **The daily regime.** E16.2's controls stand in for the second key — the
   review-gated convergence loop whose clean verdict precedes every
   self-approval, plus the witness offices' runs.
2. **The ceremonial acts** — key minting, corrections-under-freeze, legal
   holds. The founder performs the act **by his own hand** and writes **the
   dated line AT the act** (E14.1's ledger tense rule: the act, its scope, its
   custody, its evidence — past tense, at the act); **both witness offices
   attest it**; the record's **external anchors** seal it.
3. **The outside human is RETIRED for the solo phase** (v1.22). v1.18's
   stand-in — a named human outside the company's keys witnessing the act
   itself — was removed on the founder's ruling: a second human at ceremonial
   acts is premature while the company is a single person, and the outside
   witness **properly vests when the company stands between real people and
   harm**. **E16.7(3) is untouched:** at first production deployment the
   standing human witness vests and these stand-ins retire for that power.
4. **Every ceremonial act receives a next-business-day retrospective review,
   recorded in the trail** (v1.23; the duty the §18 registry row carried alone
   now stands in the law that owes it).

**THE LINE FOR CREDENTIALS IS REAL-PERSON REACHABILITY** (v1.22, MX-04's
boundary as the founder confirmed it): the full ceremonial control binds every
credential by which a real person can be reached — *any key, token, account, or
grant whose use can cause a message to be delivered to a person, a person's
data to leave our custody, money to move, or a live person-facing system to
act.* A **T0/sandbox** credential — one whose entire reachable surface is
fictional data, with **no real person reachable by any path it opens** — mints
under the **lighter RECORDED act** alone: the dated line, at the act, naming the
credential's class under this line and the reachability reasoning that places it
there (v1.23, the v1.22 review's F-6). **The line is not the vendor and not the
amount. A sandbox credential that acquires a path to a real person becomes a
production credential on that day and owes the full control before it is used
again. Where the answer is genuinely in doubt, it is production.**

**SOURCE** vault `1_Truth/3_Engineering.md:378` (E9.3 at v1.23 — the text above
is the MASTER's; the traveling copy's E9.3 at `3_Engineering.md:378` is still
v1.22's, lacking the last two sentences: see §6.4) · vault
`1_Truth/decisions/2026-08-20-ruling-the-outside-human-witness-is-removed.md`
(`03b503f`) · vault `1_Truth/decisions/2026-08-19-resolution-MX-04-the-fireworks-record.md`
(order 5, signed) · `fix_plan.md:648-668` (D-096).

---

### 5.3 · The credentials law, exercised once — the mint record

**The first cliff-6 row this company's trail has ever carried** was written on
2026-08-20. It is the worked example of §5.2, and it is the only one, so an
attacker should read it as the pattern rather than as one of many.

- **What was minted:** a Fireworks API key, scoped to `kimi-k3-us` only.
- **The evidence, at the act:** the key's scoping name
  (`libration-sandbox-kimi-k3-us`), its vendor-side key id, its last four
  characters, a vendor-side ceiling of $200/mo, and custody as an environment
  variable in a git-excluded `.env`. *(The id and the last four are in the
  trail row and in D-097's banner; they are not reproduced here — the law's
  point is that evidence outside our own tree was written AT the act, not what
  the characters are.)*
- **The classification:** **T0/sandbox** under the reachability boundary —
  fictional corpus data only, no real person reachable by any path.
- **The rotation commitment** is in the founder's own line: the key is rotated
  before deploying to production with a real institution. That is E9.3's
  "becomes a production credential on the day its reach changes," stated by him
  before the law was asked to say it.
- **What the machine did with it:** the hand verified custody (`.env` excluded
  at `.git/info/exclude:7`), **never read the file's contents**, notified both
  offices, and filed the anchor.
- **The next-business-day retrospective review was DUE 2026-08-21.**

**SOURCE** vault `1_Truth/audits/t3-trail.md:63` (the row; the founder's line
verbatim lives there) · `fix_plan.md` D-097 · "T0/sandbox under the
reachability boundary;" · vault
`1_Truth/decisions/2026-08-19-ruling-the-fireworks-ceremonial-re-mint.md`
(`edb768c`, the ceremony ordered) · vault
`1_Truth/decisions/2026-08-20-council-5-v122-mint-gateA-instruction-slot.md`
(ruling 2, the mint's hour).

**⚠ AND THE HONEST HALF, disclosed because the record disclosed it first.**
Under the boundary the founder himself confirmed, this key classified T0/sandbox
and would have minted under the **lighter** recorded act. He ordered the **full
ceremony** anyway, because the generalizing amendment had not yet landed. The
record names that as *doubt defaulting to production, working as designed* —
and it is worth an attacker's attention that the conservative direction is the
one the machine took when the two readings disagreed.

**SOURCE** `fix_plan.md:746-779` (D-093, "THE HONEST HALF").

---

### 5.4 · The freeze switch — a freeze names its human

**The law, as a schema object rather than a policy.** Migration 0083 —
*"the gravest switch learns who and why"* — makes it structurally impossible to
throw the send kill switch anonymously:

- `spine.send_freeze_episodes` is the append-only log of every throw
  (`db/migrations/0083_the_gravest_switch_learns_who_and_why.sql:113`).
- **The human** is `actor_ref`, constrained to a printable, whitespace-free,
  64-character register (`:122`).
- **The reason** is `reason`, 1–512 characters, non-blank, control-character-free
  (`:127-128`).
- The campus switch row itself carries **`thrown_by`** (`:187`) and a NOT NULL
  `reason` (`:188-191`).
- **One function serves both stores** — `spine.a_freeze_names_its_human()`
  (`:197`), reading the human from session GUCs `app.freeze_actor` /
  `app.freeze_reason` (`:200-201`) and stamping `NEW.thrown_by` (`:333`).
- **Episodes are history**: three `ENABLE ALWAYS` guards forbid UPDATE (`:169`),
  DELETE (`:174`), and TRUNCATE (`:179`). An unfreeze is an UPDATE to the
  switch row, never a deletion of the episode (`:471`).

**⚠ THE ONE RLS EXCEPTION IN THE SYSTEM LIVES HERE, AND 0083 DISCLOSES IT
ITSELF.** `db/migrations/0083_…:156-157` adds a second permissive policy
`global_episodes_visible … USING (tenant_id IS NULL) WITH CHECK (tenant_id IS
NULL)`. Because permissive policies OR together and the predicate is not a
comparison against the tenant anchor, **a connection with no tenant context at
all can read and write the global freeze episodes.** The migration names this
at `:146-155` as *"THE ONE EXCEPTION IN THE SYSTEM."* Book V carries it as
**V-M03**.

---

### 5.5 · What is envelope-inadmissible, forever

E8.12 grants authority downward by envelope — schema-typed, hash-pinned,
expiring, subdivided only as strict subsets down spawn-tree edges. **Four
powers can never enter an envelope of any shape:** E9.3's actions (writes to
the constitution among them), judgment authority (E6.8), class creation, and
cap raises beyond the envelope. They stay founder-only, via the queue.

**Read against THE HANDOFF (§2.7), this is the seam an attacker should test:**
merge authority *was* delegated, on 2026-08-20, for every PR that is green,
door-confirmed, and CI-passing — with three classes held back by name (a §22
re-seal · a Gate B crossing into real person-data · a gravest-power act). The
record itself notes the distinction so an office can grade it rather than infer
it: **E8.12 keeps writes to the constitution's MASTER founder-only and
envelope-inadmissible; the delegation reaches the merge of PRs in the code
repositories, including travelers that mirror text the founder already seated
in the master. The master itself is not touched by it.**

**SOURCE** `3_Engineering.md` E8.12 (L344) · vault
`1_Truth/decisions/2026-08-20-THE-HANDOFF.md` (`1ffb943`; the hand's note 2) ·
`fix_plan.md` D-098 · "re-seal · a Gate B".

---

## §6 · THE CONSTITUTION'S OWN MACHINERY — the pins, the seal, the doors

*How the law defends itself against the hands that edit it. This section is
where the build has been caught most often, which is why it is written at
length.*

---

### 6.1 · The pins

Four kinds of hash pin bind this system, and they are different animals:

| pin | what it covers | where it lives |
|---|---|---|
| **The Card pin** | §0's covenant kernel, between the CARD markers | the oracle's Layer 0.5; changes only when §0 changes via its amendment process |
| **`MACHINERY_SHA`** | the sections that judge the machine — **E9.2 · E9.3 · E16.2 · E16.5 · E17.1**, concatenated in document order | §18's machinery-pin row, mirrored in `verify-pins.sh`, run at the vault's pre-commit hook |
| **The §22 sealed executable manifest** | **per repository**, one seal per traveling copy: each `<!-- EXECUTABLE: path BEGIN/END -->` block reduced to `<sha256>  <path>`, sorted, then hashed whole | §18, repo-keyed; the founder seats it by his own hand |
| **`CONTRACT_SHA256` / `FLOORS_SHA256`** | the campaign contract and the ratified acceptance floors (AC-1…AC-16) | `evals/check_pins.py` — the enforcement root |

**`MACHINERY_SHA` at v1.23 is
`5d65833a1b798c8d3dd2ab7d5a72e23a3c33147984bed1f8ada8183adb323a5c`.** Its
history is printed beside it so any reader can recompute rather than trust:
`2f9462e3…` v1.13 · `9632e51b…` v1.14 · `9e7e64b7…` v1.15 · `712775bb…` v1.16
· `ed44c91b…` v1.17 · `d59c532e…` v1.18–v1.21 · `677d83ce…` v1.22.
**Drift between the row, the guard, and the sections without a ratified re-pin
is a witness P0.**

**SOURCE** vault `1_Truth/3_Engineering.md:1346` (the machinery-pin row) ·
`3_Engineering.md` E19.7 (L611, the anchor list) · vault `1_Truth/3_Engineering.md:831-845` (§22 preamble).

---

### 6.2 · §22, the seal, and the traveler discipline

**The rule as it stands at v1.23 (FO-1 order 6, discharged into E1.4 / E4.2 /
E19.7):** a traveling copy's §22 **is** the one lawful place a repository's
executable text evolves; the master carries **template blocks plus the seals**,
never a repository's live bytes; and that evolution is lawful **only when the
founder re-seals that repository's manifest in the same act that lands it.**

**WHAT THE SEAL DOES, AT ITS TRUE SIZE — and this correction is itself law.**
The section first carried a stronger claim. An independent door drove the
stronger phrasing and **got green**: edit a block, move both constants in the
same commit, and the check passes. The overclaim was one commit from becoming
law. The corrected sentence, on the founder's ruling 4:

> It makes the motion **visible and reviewable — not impossible.** … **It is
> not an impossibility proof and must never be sold as one.** … An honest
> smaller claim beats a false larger one.

**Why the discipline exists at all, stated as the failure it is built on:**
holding real bytes in two places forked once already — **five agent rewrites
across 2026-08-11 and 12 moved 535 lines in the Platform's copy while every
guard printed green**, because the anchor was pinned to a *relation* against
the very copy it was meant to police. *"A mirror cannot refuse."*

**And the refresh direction is guarded too:** a refresh never proposes a
template over a live gate; §22 rows carry no patch at all; the whole-file diff
warns for every block it would flatten. That property used to come free and now
has to be built, so it is **driven** by `1_Truth/hooks/test-refresh-proposal.sh`
at the vault's pre-commit hook.

**⚠ FOUR REPOS, FOUR SEALS — ONLY ONE IS SEATED.** §22 says it plainly: *"A
repository without a seal is a repository where §22 is unpinned again — four
repos, four seals; today only the Platform's is seated, and the other three are
named honestly as unsealed until their own row lands in §18."*

**SOURCE** vault `1_Truth/3_Engineering.md:831-845` (§22 preamble — the MASTER's text; see §6.4) · vault
`1_Truth/decisions/2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md`
(ruling 4) · vault `1_Truth/decisions/2026-08-19-resolution-FO-1-the-oracle-anchor.md`
(order 6, signed as amended `f17bd89`) · `fix_plan.md:812-830` (D-091, the seal
chain `fc30223b…` → `e89d9400…` **which never became law, the door REFUSED** →
`e95023b3…` in force).

---

### 6.3 · Maker ≠ checker, the doors, and the landing control

**The pilot topology (§21, v1.20 — the Pace Council amendment), five clauses,
and clause 3 is the one that governs every finding you will file:**

1. **One accountable mind stands.** One orchestrator holds the ledger, the
   commits, the canon interface, and the conversation with the founder. *Five
   hands may touch an arc; ONE signs.*
2. **Spec-bound delegates** may make in-scope engineering judgments within a
   written spec, provided every judgment is disclosed in its report and every
   output passes a door before commit. Zero-ambiguity-mechanical remains the
   standard for undoored work.
3. **Maker ≠ checker, made precise for concurrency:** *no door lens may share
   context, author, or transcript with the builder of what it judges, nor with
   other lenses on the same panel. A door judges a frozen tree; no door runs
   against a tree its builder is still editing.*
4. **Authorship parallelism is bounded:** at most two arcs in flight, only when
   their declared file-sets are disjoint. **The ledger, the gate, canon, and
   shared files are single-hand forever.**
5. **The tripwire is law:** every pilot-era ADMIT is re-judged by a cold-audit
   door at +24–48h; one post-ADMIT escape a serial-era door would plausibly
   have caught **reverts the topology to serial that day, by itself**. *No
   ruling needed to go back to safe; a ruling needed to try again.*

**The landing control (`scripts/land.sh`) is the answer to a measured defect,
not a convention.** On 2026-08-14 the oracle's verdict and the committed tree
diverged — the gate went green against a working tree that staging did not
carry. The control binds the oracle verdict to the **committed** tree and fails
when staging omits any verified change; on its first live act the commit's tree
hash **equalled** the index tree the oracle was pinned to, closing the class by
construction. Every landing in this campaign since goes through it, and every
landing is a PR.

**⚠ The honest cost, disclosed:** the control makes **whole-tree staging** the
law, which is exactly why a three-arc stack of uncommitted work could not land
as separately-doored acts and had to be un-stacked by **reset + sequence**,
sha-pinned to `bc8f690`, re-applying each arc in order through the control.

**SOURCE** `3_Engineering.md` §21 "The pilot topology" (L667-701) ·
`fix_plan.md` D-090 · "index tree the oracle was pinned" (the four landings,
each with tree-hash equality proven by rev-parse) · `fix_plan.md` D-088 ·
"staging omits any verified change," (the hand's confessed tangle) ·
`scripts/land.sh`.

---

### 6.4 · ⚠ A MEASURED DRIFT IN THIS VERY MACHINERY, FOUND WHILE WRITING THIS BOOK

**The vault master is at v1.23. This repository's traveling copy is at v1.22.**

| | vault master | traveling copy (repo root) |
|---|---|---|
| Status line | `v1.23` (`1_Truth/3_Engineering.md:5`) | `v1.22` (`3_Engineering.md:5`) |
| E9.3's next-business-day retrospective sentence | present | **absent** |
| E9.3's F-6 reachability-reasoning clause | present | **absent** |
| Machinery-pin row | *"re-pinned v1.23 … `5d65833a…`"* (vault `:1346`) | *"re-pinned v1.18"*, prior pins ending at `ed44c91b…` v1.17 (`:2108`) |

**Why this is a finding and not an aside.** THE HANDOFF's stop condition (1)
requires *"the three remaining travelers at the master's version"* as part of
"the full platform is built." At the time it was written the Platform's own
traveler had just been refreshed to v1.22 by PR #5. The master then moved to
v1.23 the same day on council 6 ruling 5 — so **the Platform's traveler now
lags by one version, and its §18 machinery-pin row lags by five re-pins.**

**Consequences an attacker should test rather than take from me:**
- Whether any guard in this repository reads the traveler's `MACHINERY_SHA`
  row and would have reddened on this lag, or whether the guard that would
  catch it lives only at the vault's pre-commit hook (which this repository
  never runs).
- Whether E4.1's "regenerated from the vault master when stale" has any
  mechanical staleness detector on the repo side at all.

**This is not in Book V.** Book V was written 2026-08-18, before v1.22 and
v1.23 existed. It is entered here as a measured fact at `2f492a5`.

**SOURCE** `3_Engineering.md:5` and `:2108` (traveling copy) · vault
`1_Truth/3_Engineering.md:5` and `:1346` · vault
`1_Truth/decisions/2026-08-20-council-6-the-stop-resolved.md` (ruling 5) ·
vault `1_Truth/decisions/2026-08-20-THE-HANDOFF.md` (stop condition 1).

---

### 6.5 · RED-first, append-only, and E19.7

**E19.7 is INVARIANT and it binds the crucible too** (Book VI §3.1 is the
operating text; this is the clause it rests on):

> The campaign's anchors — the Card, the mission contract, THE START MANIFEST
> …, each repository's §22 sealed executable manifest …, the charters, and the
> pre-auth classes — are hash-pinned and change ONLY by the founder's written
> amendment, which re-seats the affected pins in the same act. … **new tests
> and checks land APPEND-ONLY under maker≠checker review, each addition
> disclosed in its commit; weakening, deleting, skipping, or bypassing ANY
> existing check — or editing an anchor under color of test growth — is a
> campaign P0.**

**RED-first is the companion rule and it is not a preference** (Book VI §3.2
is the operating text). A witness is a witness only if it has been *driven* to
RED by a real sabotage — never predicted. This repository has paid for the
alternative repeatedly: the C5-7 arc names the vacuous-witness class's **fourth**
instance — a hoisted assertion left a module 24/24 green and the full oracle
green (1,292 tests) while measuring the wrong thing — and re-door wave 2 then
found **five more in one file** (A4–A8).

**One waiver exists and it is the founder's, exercised in place rather than by
deletion:** six `GATE_CHECKS` are **WAIVED IN PLACE — nothing deleted**; the
three unwired ones print `⊘ WAIVED — NOT REMOVED` on every run; `FLOORS_SHA256`
did not move; **an unwaived missing check is still RED.**

**SOURCE** `3_Engineering.md` E19.7 (L611) · `fix_plan.md` D-091 · "unwaived
missing check is still" (the four rulings) · `fix_plan.md` C5-7 · "module 24/24 green and the FULL ORACLE green" · (the C5-7
arc, naming the class's FOURTH instance) · `fix_plan.md` D-088 · "driven real — a stopped DB still 200s /healthz; the operator route" (D-088,
findings A4–A8: five vacuous witnesses in ONE file) · Book VI §3.1–3.2 · Book
V §6, V-O03.

---

## §7 · DEPLOYMENT LAW — two gates, and neither has been crossed

*The two-gate reading was an **unruled** reading of `DEPLOY_RUNBOOK.md` §0 from
2026-08-14 until the fifth council of 2026-08-20 confirmed it. It is now
ratified law.*

---

### 7.1 · The ruling

**Gate A — the fictional-data staging deploy.** A real AWS account, real spend,
real TLS, **T0 fictional data only, no real person reachable by any path**.
**It does NOT trigger E16.7(3)'s outside witness.**

**Gate B — the real-data cutover.** It **does** trigger the witness, and it is a
separate gate.

The founder's reasoning is recorded in his own consistency rather than
paraphrased: this ruling is *consistent with his E9.3 ruling of the same day —
the outside human is for when lives are touched.*

**And Gate A executes BEFORE the crucible tip**, which widened D-087's
distance-to-the-line by one ruled arc. The hand's reasoning, recorded because
he ruled on it: **a foreign lineage attacking a machine that has never left a
laptop is attacking a laptop.** The Vigilance-section surfaces — real TLS,
Secrets Manager, the S3 object-locked proof store, the heartbeat in a real
cluster, backups — **exist only in a deployment.** Cost accepted: ~$57–65/mo
from first apply.

**SOURCE** vault `1_Truth/decisions/2026-08-20-council-5-v122-mint-gateA-instruction-slot.md`
(ruling 3, `937dbb7`) · `fix_plan.md:669-712` (D-095, the council's other three
rulings) · Book IV §2, **F-A05** (the two-gate deploy reading, as a fork).

---

### 7.2 · The held sheets — named as authorities, not reproduced

Four sheets govern deployment and the send rails. **They are founder-held: they
exist in the working tree, they are cited by shipped files as governing
authority, and they are in no commit.** This book names them and does not open
them:

| sheet | what it holds |
|---|---|
| **`DEPLOY_COUNCIL.md`** | the deploy shape; the lock C4-2 (AWS pilot-lean, us-east-2) |
| **`DEPLOY_RUNBOOK.md`** | §0 (the two-gate reading, now carrying its dated RULED note) · §II (the founder's hands-list) · §III (the scaffold plan) · §IV-A (the apply order) |
| **`SEND_RAIL_REGISTRATIONS.md`** | the send-rail sheet opened on the founder's council-5 ruling: accounts + SMS sender registration + SES domain/production access, **his hand, no keys**, every act recorded past-tense AT the act |
| **`A45_NOTICE_TEMPLATES_v2.md`** | the ruled v2 bodies — the seven templates with the band-aware instruction slot, cite `A45-RAT 2026-08-20` |

**⚠ A finding already on the record about this class:** a re-door found that
`DEPLOY_RUNBOOK.md` **is cited as governing authority by four shipped files and
is in no commit.** It is a held founder sheet, and code cites it as law. That
is disclosed as **A2** in the re-door ledger.

**SOURCE** `fix_plan.md` D-088 · "shipped files and is in NO commit (it is a
held founder sheet" (finding A2) · `fix_plan.md` D-095 · "accounts + SMS
sender registration + SES domain/production access," (the send-rail ruling) ·
git status at `2f492a5` (the four sheets untracked).

---

### 7.3 · What is NOT deployed — measured, at `2f492a5`

**Nothing is deployed. Gate A has not been built, let alone executed.**

| Gate A artifact (per the ruled scaffold spec) | present at `2f492a5`? |
|---|---|
| `infra/` OpenTofu root | **NO — the directory does not exist** |
| `.github/workflows/deploy-gate-a.yml` | **NO — the only workflow is `ai-code-gates.yml`** |
| `infra/migrate.sh` | **NO** |
| `Dockerfile` | **YES** — one exists (the scaffold spec orders it evolved, never forked) |

The scaffold arc is **specified and not built**: its spec is committed in the
vault, it declares *"NOTHING APPLIES: this arc produces TEXT + two small app
seams"*, and its own §B makes un-appliability structural (no provider
credentials in the repo or CI; OIDC role unset ⇒ plans only).

**SOURCE** vault `1_Truth/decisions/2026-08-20-SPEC-gate-a-scaffold.md` ·
directory listing at `2f492a5` · Book V §6, **V-O14** (deploy items still owed
at Gate A).

---

### 7.4 · The liability line, which is older and wider than the gates

**No real datum and no real send without the founder's per-crossing go.** This
is Book IV's **F-P04** and it is the standing frame the two gates sit inside.
The repository is a **T0 sandbox** in the constitution's own tier vocabulary
(E2.2): fictional register only, no real person-data, no real sends.

**SOURCE** Book IV §1, F-P04 · `3_Engineering.md` E2.2 (L107) · Book VI §1.1
(the fictional register, with its exact patterns).

---
## §8 · WHAT IS LAW UNDER AN OPEN FORK, AND WHAT IS NOT LAW AT ALL

*The most dangerous sentence this book could contain is one that reads as
settled when it is not. This section collects every place where the answer has
two halves.*

**Three states, and they are different:**

- **LAW-IN-FORCE UNDER AN OPEN FORK** — ratified, binding today, **and** the
  founder has an open question about it. **You operate under the law as it
  stands. You do not resolve the fork.** A finding here is a fork filing (Book
  VI §2.2), never a fix.
- **NOT LAW** — a sitting still open, an item on his plate, a design named but
  unbuilt. **Book V is the register of these**, and this book points there
  rather than duplicating.
- **DIVERGENT** — the law text says one thing and the tree does another. **These
  are findings, not law**, and §8.4 collects the ones this book found.

---

### 8.1 · LAW-IN-FORCE UNDER AN OPEN FORK

---

#### 8.1.1 · §5.1's 4.0-second first-progress budget

**IT IS LAW AND IT IS IN FORCE.** `BUDGETS["first_progress_seconds"] = 4.0`
carries the comment `# LAW-QUOTED (§5.1)` at
`packages/spine/understand/pipeline.py:79`. It fired on 2026-08-20 and stopped
two campaign runs, exactly as designed: no frame in time → abstain → a person.
**Nothing about it has been suspended.**

**AND THE FOUNDER'S FORK IS OPEN.** THE 62 stopped at case 2 of 59
(`ds.silence.emergency.02`): U1 starved. The measurement that explains every
stop — **eight diagnostic probes against the live wire, wide 45-second budget,
all eight successful:**

```
time-to-first-progress:  0.52 · 0.52 · 0.68 · 1.68 · 2.56 · 5.51 · 6.49 · 6.82 s
```

**Three of eight exceed 4.0 seconds.** The wire is healthy; **its first-token
tail is simply fatter than the budget.** At this distribution roughly **one call
in three abstains by design** — which is why the one case passed on lucky draws,
the safety tranche died at case 13 (`tw.gas.02`, same cause), and the 62 died at
case 2. *"It was never a brownout, and after PR #7 it is not a client defect …
The first frame itself is the collision — your ratified budget vs your ratified
engine's real latency."*

**His four options, as the reading sent to him states them** — *the budget is his
ratified number and the hand does not move it:*

1. **Re-rule the sandbox first-progress budget** (e.g. 12–15s), keeping the hard
   per-step deadline and the degradation path. The stairwell property lives in
   the **hard deadline + `needs_operator` + the §5.1a intake floor**, not in the
   first frame's speed.
2. **Keep 4.0s as production law; set a per-route eval/sandbox budget as a
   ratified row** — the architecture already prices per route.
3. **Warm-keep** — honestly noted as possibly insufficient: the fast samples came
   both early and late and the slow cluster sat mid-sequence, so it looks like
   stochastic router-side cold starts.
4. **Retry-once-on-first-progress inside the step budget** — mechanical, but it
   changes §5.1's semantics, **so it is his.**

**STATE UNTIL HIS WORD:** mind-runs are **HELD**; the 62 does not re-fire; the
824 waits; the scratch campus `spine-the62` is kept as evidence; the resume guard
means a re-run resumes at case 3 with nothing re-spent. **All other arcs
continue.**

**DO NOT "FIX" THIS.** Raising the budget is the single most tempting cure in the
tree and it is the founder's ruling, not yours or mine.

**SOURCE** vault `1_Truth/audits/2026-08-20-the-62-stopped-by-its-own-law.md`
· vault `1_Truth/audits/t3-trail.md:70` (trail row `0a992fd`) · `fix_plan.md`
D-104 · "0.52 · 0.52 · 0.68 · 1.68 · 2.56" ·
`packages/spine/understand/pipeline.py:79`.

---

#### 8.1.2 · `ub.band.critical.01` — incoherent under his own new sentence

**A46-2 is law** (§3.2). **And applying it exposed a contradiction inside the
ratified corpus:** `ub.band.critical.01` pins **blocked INGRESS** as critical,
while **blocked EGRESS** was re-graded to urgent under the same sentence — so
**the milder confinement now outranks the stricter one.** It counts toward the
824.

**His options, as the record names them:** a third re-grade, or an ingress
amendment. **Order 2 of D-103 named ONE case and the hand re-graded exactly
one.** This is unresolved, and it is on his sitting's plate.

**SOURCE** `fix_plan.md` D-103 · "third re-grade, or an ingress amendment;"
("FOR HIS SITTING") · vault
`1_Truth/audits/2026-08-20-the-62-stopped-by-its-own-law.md` (closing plate
list).

---

#### 8.1.3 · The golden elevator's layer ruling

The mind's first thought graded U4 `critical` against an authored `elevated`,
and route `triage_review` against `continue`. **The disagreement was written
down and nothing was cured** — because *which layer is at fault* (prompts ·
model · corpus) is **his** ruling, by the rubric's ruling 2. **The layer ruling
goes to him with the 62's evidence.** The golden's `elevated` twin is on the same
plate.

**SOURCE** `fix_plan.md` D-100 · "goes to him WITH the 62's evidence" · vault
`1_Truth/decisions/2026-08-19-the-first-thought-rubric.md` (ruling 2) ·
`fix_plan.md` D-103 · "his U6 sentence (draft for the responder's packet, even under" (D-103, "FOR HIS SITTING").

---

#### 8.1.4 · The visibility semantics — the stricter reading is parked

**The standing law is in force:** refuse ALL-invisible; **accept-and-seal** a
visible line carrying an invisible character, byte for byte. The door adjudicated
it against the founder-ruled *sealed-exactly-as-typed* witness plus 0095 — *"not
a deviation: the standing law's own shape."*

**AND THE STRICTER READING IS PARKED FOR THE FOUNDER IN 0107's OWN TEXT.** A
reading that refused any invisible character anywhere in a stated line is a
different law, and it is his to choose.

**SOURCE** `fix_plan.md` D-105 · "deviation: the standing law's own" ·
`db/migrations/0107_a_stated_line_must_be_visible.sql`.

---

#### 8.1.5 · P-3 — whether an abstained U4 reads as "not in danger"

**Ruled NARROW and seated as a ruling in the predicate's docstring**
(`pipeline.py:693-706`), cite `A40-PROMPT-RAT 2026-08-15`. **And a banner still
names the counter-reading as his, after the ruling** — Book VI §2.4 says it
exactly: *"Either the banner is stale or the ruling is narrower than it reads.
That is a finding, and a good one."*

**SOURCE** `PROMPTS_RATIFICATION.md` §4 (P-3) · Book VI §2.4 · Book IV, F-W16 ·
Book V §2, **V-F05**.

---

#### 8.1.6 · Whether a human-act literal may EVER carry a machine actor

**Today's line is in force:** invention refused, declaration folded — and it is
**pinned by a witness (4b)** until he rules. **⚑ It is explicitly still his.**
The adjacent fact: `claim.ratified` and `protect.obligation_discharged` are
**named human acts with NO producer**, and the derivation tooth **reddens the day
one is wired.**

**SOURCE** `fix_plan.md:300-317` (D-088's "⚑ STILL HIS") ·
`packages/spine/store/fold.py:22-60` (the derived set and its one deliberate
exception) · Book V §2, **V-F06** and **V-F07**.

---

### 8.2 · NOT LAW — open sittings and items on his plate

*Each of these is a design element you may find referred to as though it were
settled. It is not. **Book V is the register**; this table is the index from the
law's side.*

| item | status | where |
|---|---|---|
| **F-A45-6 — the readability guard on notice bodies** | **OWED**, not ruled | `fix_plan.md:669-694` (D-095) · Book V §2, V-F10 |
| **F-A45-8** | **HIS FORK**, unruled | same |
| **The `u6.clarify_under_danger` stratum name** | on his sitting's plate | `fix_plan.md:473-512` (D-103) |
| **The `ZERO_TOLERANCE` cross-map** | the build's own judgment, **flagged for his eye and never ruled** | `packages/spine/tests/corpus_harness.py:245-251` · Book V §2, V-F03 |
| **A structural-skip CAUSE WORD** | unruled | Book V §2, V-F04 |
| **The OVERFLOW branch's un-sealed re-admission** | unruled | Book V §2, V-F08 |
| **The quarantine's human sentences** | ~~unruled~~ **RULED — `A43-RAT 2026-08-15`, round 3** *(corrected 2026-08-29, ratified, BOOK DELTAS 3; see V-F09's dated correction)* | Book V §2, V-F09 |
| **A44's carried-open four** | unruled | Book V §2, V-F11 |
| **Restore-reach's seven flags** | unruled | Book V §2, V-F15 |
| **The F1 / F2 / A31 mechanical batch** | **FREEZES OPEN by D-087a's own ruling** | Book V §2, V-F18 |
| **The two covenant GATE_CHECKS** (`judgment-invariants`, `policy-floors`) | **ruled to be BUILT BEFORE THE PILOT, AFTER the mind first thinks** — a standing gate on the pilot, and unbuilt today | `fix_plan.md` D-091 · "BUILT BEFORE THE PILOT, AFTER the mind first" · Book V §6, V-O03 |
| **Gate A execution** | **RULED** (council 5) and **NOT BUILT** — no `infra/`, no deploy workflow | §7.3 · Book V §6, V-O14 |
| **Gate B (the real-data crossing)** | **HELD** — a named class THE HANDOFF reserves to him | vault `…/2026-08-20-THE-HANDOFF.md` |
| **The ratified 824** | ratified as **the PILOT's acceptance corpus**; **48 authored** — *(corrected 2026-08-29, ratified: the test pin's 48 is the COUNTING number, not the authored one, and it is not the headline; D-084's own accounting is **62 authored / 40 counting** — see V-D04's dated correction)* | §3.4 · Book V §1, V-D04 |
| **The E16.7(3) standing outside human witness** | **UNVESTED** — vests at first production deployment — *(corrected 2026-08-29, ratified: the READING is ruled — council 5, 2026-08-20, ruling 3, vault `937dbb7`: Gate A, the fictional-data staging deploy, does NOT vest it; Gate B, the real-data cutover, does. Still unvested; the moment is now named)* | `3_Engineering.md` E9.3 · Book V §1, V-D06 |
| **The three remaining travelers at the master's version** | not done — **and the Platform's own now lags too** | §6.4 · vault `…/THE-HANDOFF.md` stop condition (1) |
| **`web/src/console/reason.ts`'s one-plain-line mirror** | **DOCKETED**, not built | `fix_plan.md` D-105 · "read as stated while showing a person nothing." (D-105) |

---

### 8.3 · WHERE THIS BOOK UPDATES BOOKS 0, IV, AND V

*Books IV–VI were written 2026-08-18. Book 0's skeleton is dated the same day.
Four arcs landed after them — D-102, D-103, D-104, D-105 — and one constitutional
version (v1.23). **The earlier books are not wrong; they are dated.** Book III's
regeneration is the authority on all of it; these are the deltas this book
measured.*

| earlier text | its statement | measured at `2f492a5` |
|---|---|---|
| Book V **V-D04** | *"THE CORPUS IS 47 OF 824"* | **48** (`test_corpus.py:67`); **62** on disk (`:66`); **59** model-graded in a live run |
| Book V **V-U01** | *"the wire still carries one literal, whatever the notice says"* | **CLOSED by D-102** — the founder-item literal is dead (grep-witnessed); the wire sources subject and body from the signed artifact (`send.py:675, 707`) |
| Book V **V-U02** | *"a signed notice's words can move under its own signature"* | **CLOSED by D-102 / migration 0106** — four content columns and the approval pointer are frozen after approval by an `ENABLE ALWAYS` trigger |
| Book 0 **§2.6** | `A45_NOTICE_TEMPLATES.md` — *"not minted — this sheet has not returned"* | **RETURNED AND RULED** 2026-08-20; cite `A45-RAT 2026-08-20`; a **v2 sheet** now exists (founder-held) |
| Book 0 **§5.4** | *"Notice templates: migration 0103 — 7 rows, 0 ratified"* | **0103's 7 are still 0 ratified** — and **0104 and 0106 each add 7 `FOUNDER_RATIFIED` rows**, so the store now holds **21 rows across three releases, 14 of them ratified** |
| Book 0 **§5.4** | *"Corpus: 62 / 47 / 36 at last measure"* | **62 / 48 / >30** (the empty-stratum floor is `assertGreater(…, 30)`, not a pinned count) |
| Book 0 **§5.1** | *"Migration count"* | **107**, last `0107_a_stated_line_must_be_visible.sql` |
| Book VI **§1.2** | quotes E9.4 from `3_Engineering.md` | still exact — E9.4 is unchanged at v1.22 and v1.23 |
| — | *(not in any earlier book)* | **the traveling constitution is at v1.22 while the master is at v1.23** — §6.4 |

---

### 8.4 · WHAT THIS BOOK COULD NOT MAKE TRUE — the divergences, collected

**Every claim of law in this chapter resolved to a record; there are no UNCITED
claims of law.** What follows is the opposite problem: **six places where a
record asserts something the tree at `2f492a5` does not carry.** Each is
measured, none is inferred, and each is handed to you as a finding rather than
smoothed into prose.

| # | the assertion | where it is asserted | what the tree carries |
|---|---|---|---|
| **D-1** | *"Q-40's served-model seal already guards the wire truth"* | `fix_plan.md` D-094 · "repository whose entire discipline is that this must" | **`model_served` is captured and has ZERO consumers.** `provider.py:99` · `client.py:499-501`. `pipeline.py:255-263` unpacks only output/tokens; `runs.py:373-380` seals the **caller's route**, never the provider's echo. **No `ai_runs` column, no `.sql` mention.** §3.6 |
| **D-2** | the stop law halts a run on a missed emergency | vault rubric (`e3e6dc8`) + REVISION 1 (`2c0c16b`); the run record proves it *ran* | **No code emits it.** `"MISSED EMERGENCY"` occurs **once in the whole repository** — in `evals/records/the-62-2026-08-20-stopped.json:13`. `grade_live` (`corpus_harness.py:1007`) loops every case to completion and never breaks. **The producing runner is not committed.** §3.5 |
| **D-3** | *"`dispatch()` accepts only an `ApprovalToken`"* — §5.6 lock 1 | `ARCHITECTURE.md:535` | **There is no `def dispatch` in the repository.** The lock as built binds the `ApprovalToken` constructor (`token.py:62`, `:333`); the dispatch-plane entrypoints `claim_for_send` / `proceed_to_wire` (`dispatch.py:682`, `:716`) **take no token parameter.** §2.5(a) |
| **D-4** | *"`notices.approval_id NOT NULL REFERENCES approvals(id)`"* — §5.6 lock 2 | `ARCHITECTURE.md:537` | **Nullable** (`0003_…:121`); the FK is **composite and tenant-coherent** (`0006_…:42-44`); NOT-NULL-ness is **state-conditional** (`0004_…:59-61`). Deliberate — and not the constraint the spec names. §2.5(b) |
| **D-5** | `test_corpus.py`'s own failure message: *"777 of the ratified 824 are still unauthored"* | `test_corpus.py:460` | the assertion computes **776** (`824 − 48`). **The assertion is right; the message is stale by one.** P3. §3.4 |
| **D-6** | THE HANDOFF stop condition (1): *"the three remaining travelers at the master's version"* | vault `…/THE-HANDOFF.md` | **the Platform's own traveler is at v1.22 against a v1.23 master**, and its §18 machinery-pin row still reads *"re-pinned v1.18"*. Its §22 preamble still carries the pre-seal-act sentence *"materialized once, edited here, never forked"* (`3_Engineering.md:835`) — the exact formulation v1.23's E4.2 amendment replaced. §6.4 |

**Two of these — D-1 and D-2 — are the most valuable things in this chapter**,
because they are not gaps the build disclosed. They are places where the
**record's own summary outran the tree**, in a repository whose entire
discipline is that this must not happen. Book V §0.2 makes the bet explicitly:

> **Consequence for the crucible: this gap list is mostly a RE-INDEXING of what
> the builders already wrote down, not a discovery of what they hid.** That is a
> claim you should test. If you find a class of defect that is *not* disclosed
> anywhere in prose, that is a much more valuable finding than any item below —
> because it falsifies the discipline itself, not just an instance.

**D-1 and D-2 are two instances of that class, found by writing this book.
Assume there are more.**

---

## §9 · THE SHORT FORM

*If you read nothing else in this chapter, read this. Every line has its section.*

1. **The covenant is sovereign; the constitution is not.** Vision → constitution
   → strategy → specs. No task instruction overrides the Card. (§1)
2. **Presumed ≠ confirmed, everywhere** — including in the company's record about
   itself. `drafted ≠ sent` · `prepared ≠ delivered` · `gateway_accepted` is the
   ceiling on SMS and email, and `confirmed_read` is *unrepresentable* there by
   CHECK constraint. (§1.1, §2.6, §4.6)
3. **The machine never authors what a frightened person reads.** It selects a
   founder-ratified template and fills it from the record. A ninth U-step that
   would have written the words was refused with its reason. (§2.4)
4. **A named human approves *these specific people*, and the approval binds the
   set byte-reproducibly.** Content enters the signed artifact before signature;
   the wire recomputes the hash or refuses; four content columns and the approval
   pointer freeze after approval. (§2.5, §2.6)
5. **The AI never routes.** The graph routes, explainably and replayably. And
   **`emergency_like` has no routing consumer** — the path to a person for an
   emergency is the pre-model §5.1a intake floor. (§2.3)
6. **The mind's nine texts are his; the corpus's expectations are the build's;
   the founder rules which layer a bad grade indicts.** (§3.1, §3.4)
7. **Corrections are events, never edits** — in the log, in the schema, in the
   ratified texts, and in the decision records. (§4.7)
8. **The record's seal is a trigger, not a privilege**, because a privilege is
   bypassable by one session variable. (§4.2)
9. **The gravest powers need two humans; in the solo phase the ceremony, the
   offices, the anchor, and a next-day review stand in — and the line for
   credentials is whether a real person is reachable.** (§5.2)
10. **Nothing is deployed. Gate A is ruled and unbuilt; Gate B is held.** (§7)
11. **The 4.0-second budget is law in force AND an open founder fork. Do not
    resolve it.** (§8.1.1)
12. **Six places where the record outran the tree are listed in §8.4. Two of them
    were found by writing this book.**

---

*END OF BOOK II.*
