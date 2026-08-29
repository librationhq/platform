# BOOK IV — THE FORKS

*Every decision that bent the direction of the build, or bent the direction of
the AI's own decision-making. Chosen and almost-chosen, both at full strength.*

**Chapter of the transfer book (D-087). Written for a mind of a different
lineage that owes this work nothing.** The other books tell you what we
believe (I), what was ratified (II), what exists in the tree (III), what we
know is missing (V), and where the wall is (VI). **This book tells you where
we could have gone and did not** — because a foreign attack that only reads
the road taken is an attack on a strawman, and the founder's standing order is
explicit: *"the forks at full strength."*

---

## §0 · HOW TO READ THIS BOOK

### 0.1 The block

Every fork is one block:

- **WE CHOSE** — what is in the tree, or in the record, today.
- **WE ALMOST CHOSE** — the road not taken, **stated at its own best**. Where
  the alternative had a real argument, that argument is written here in its
  strongest form, not in the form that makes ours look good. Where the
  alternative is still live (an open reading, an unruled option), it is marked
  so.
- **WHY WE TURNED** — the reason, and where possible the *measurement* that
  produced it. Several of these turns were forced by a live database, a driven
  sabotage, or a door's refusal — those say so.
- **MINE / OURS** — see 0.2.
- **⌁** — the founder's review mark. Blank in this file. See 0.3.
- **SOURCE** — a `fix_plan.md` banner line, a `DECISIONS.md` record, a sheet
  line, a `file:line`, or a commit sha. **Every claim in this book cites
  one.** The crucible must be able to verify every sentence without trusting
  the sentence.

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

### 0.2 MINE vs OURS — the one distinction this book exists to make

- **MINE** = **the founder's**. A ruling he made, in a session, in his own
  words, or a ratified word he signed. The build carried it out; it did not
  decide it. **A finding that collides with a MINE mark is not a defect —
  it is a FORK, filed for him, argued on both sides, never re-decided by
  anyone else.** (Book VI, §2 — this is operating law for the crucible.)
- **OURS** = **the build's judgment**. Claude decided it, usually against a
  measurement, usually with a door attacking it. **OURS is fully open
  territory. Attack it without ceremony.**

Where a fork is genuinely mixed (he ruled the direction, the build chose the
shape), the block says both and names which half is which.

Where the record does not settle it, the mark reads **`⌁ UNSURE`** — and that
is not a hedge, it is a request. The founder's review pass exists for exactly
these. They are listed together in §6.2.

### 0.3 The ⌁ column

`⌁` is the founder's mark, and it is blank in every block. His review pass
fills it: **✓** (the mark is right) · **M** (this is MINE, you called it
OURS) · **O** (this is OURS, you called it MINE) · **R** (re-open the fork).
§6 carries the whole sweep as one table so the pass is one sitting, not a
hundred.

### 0.4 What a "fork" is here

Not every decision. **Only the ones that bent a direction.** A fork qualifies
if at least one of these is true:

1. A different answer would have produced a materially different system.
2. A different answer would have produced a materially different *builder* —
   i.e. it changed how the AI decides, verifies, or refuses.
3. The road not taken is still argued by someone competent.

Ordinary correct engineering is not in this book. It is in Book III, measured
from the tree.

### 0.5 A warning about this book's own reliability

Two of the sources this book leans on have been **falsified before**, on the
record, by exactly the kind of mind now reading it:

- `DECISIONS.md` D-043/D-045/D-049 carried terminal conclusions
  ("zero material non-founder defects", "the terminal gate PASSES", "only one
  act remains") that **did not survive a foreign lineage** and stand
  SUPERSEDED (`DECISIONS.md` D-054, "The corrections I own").
- `DECISIONS.md` D-082 records a claim of mine (FX-7 "ALREADY CURED") that a
  **blind arbiter ruled against me on**, after I contested the door that
  raised it.

**So: this book's *citations* are checkable and should be checked. This
book's *characterizations* are mine and are attackable.** Where I say a
turn was "forced by measurement", go read the measurement.

---

## §1 · STRATUM I — PHILOSOPHY FORKS

*Decisions about what the company is, what it owes a person, and what it
refuses. Almost all MINE. This stratum is where the crucible's philosophy
pass (attack depth 1) lands.*

---

### F-P01 · Proof fidelity: REAL, not simulated

**WE CHOSE** real RFC-3161 trusted timestamps and a **standalone verifier a
skeptic runs against an export with no access to our systems**. The proof
spine (hash chain → per-card RFC-6962 Merkle → TSA anchor → verifier →
sealed export) was built to that bar and door-confirmed at every rung.

**WE ALMOST CHOSE** a simulated/attested proof — an internally-signed
receipt, verifiable only by our own code. It is *far* cheaper, it removes an
external dependency (a TSA provider, a CA a skeptic pins), and at pilot scale
nobody would have caught the difference. The honest argument for it: **a
verifier nobody runs is theater too**, and a real TSA introduces a live
third-party failure mode into the proof path.

**WHY WE TURNED** — his ruling, verbatim in the record: *"A simulated proof is
not a proof; this is the differentiator that convinces a skeptical
GC/CISO/procurement."* The build then discovered the road-not-taken's real
cost anyway: the first verifier **trusted the export's own `ca_cert_pem`**, so
a forger's own-CA bundle verified `ok=True`. The trust anchor is now
CALLER-PINNED and never read from the export — *a bundle cannot authenticate
itself*.

**MINE** — founder ruling, 2026-08-05. **⌁** ______

**SOURCE** `fix_plan.md:3785-3789` (the ruling) · `fix_plan.md:3881-3920`
(step 4, the P0 and its cure) · `DECISIONS.md` D-006.

---

### F-P02 · The proof log's independence: anchored outside our trust domain

**WE CHOSE** append-only Postgres event tables (INSERT-only by privilege +
guard triggers, canonical serialization, `prev_hash`/`row_hash`), anchored on
two independent legs — RFC-3161 TSA + WORM object storage — with an open
verifier shipped as a feature.

**WE ALMOST CHOSE** (a) **AWS QLDB** — a managed ledger database; (b) **Azure
Confidential Ledger** — real, CCF-based, third-party-verifiable receipts;
(c) **immudb**. The strongest argument for (b): it gives *stronger*
independence than we built, out of the box, with attested enclaves.

**WHY WE TURNED** QLDB was already dead (EOS 2025-07-31, and migration off it
*loses verifiability* — the cautionary tale about renting the spine's
integrity from one vendor). Azure CL roots the whole record in one cloud's
enclave stack; it is kept as the **named stronger-independence upgrade path,
additive not a rebuild**. immudb is BUSL-1.1.

**OURS** — build judgment on evidence (RESEARCH §S6). **⌁** ______

**SOURCE** `DECISIONS.md` D-006.

---

### F-P03 · The north star: a real first-campus pilot

**WE CHOSE** *"a real campus actually using the loop — real human, real
inputs, real messages"* as the destination, with everything sequenced as the
disciplined path there.

**WE ALMOST CHOSE** shipping the sandbox to completeness first and finding a
campus later; or a self-serve product shape with no pilot at all.

**WHY WE TURNED** his ruling at the strategic council. The consequence he
also ruled: **he opens the first-campus conversation himself** (D-077,
sixth council) — *"the longest external lead, his voice, substitutable by
nothing I build."*

**MINE** — THE STRATEGIC COUNCIL, 2026-08-12. **⌁** ______

**SOURCE** `fix_plan.md` D-077 · "longest external lead, his voice, substitutable by nothing I build);" · `fix_plan.md` D-077 · "longest external
lead, his voice, substitutable by nothing I build);".

---

### F-P04 · The liability line: no real datum, no real send, without his per-crossing go

**WE CHOSE** a hard T0 line. Every "realness crossing" (real IdP · real
inputs · real outputs) needs **his explicit, per-crossing go**. The sandbox is
perfected first.

**WE ALMOST CHOSE** a graduated posture — cross quietly on low-risk surfaces,
report after. The honest argument: a per-crossing gate on a solo-founder
build is a throughput tax, and the founder himself is the bottleneck the
constitution's E17.1 tries to protect.

**WHY WE TURNED** it is the covenant's own shape (principle five: the machine
binds its own power). It has been exercised: C2-4 pre-ruled IdP as the first
crossing; C3-1c's tick **was** the liability go for that one crossing and no
other.

**MINE** — THE STRATEGIC COUNCIL, 2026-08-12; exercised at C2-4 / C3-1c.
**⌁** ______

**SOURCE** `fix_plan.md:1561-1563` · `fix_plan.md:1314-1317` ·
`fix_plan.md:1218-1222`.

---

### F-P05 · The safety gate as a ruled hard precondition

**WE CHOSE** three items that must close **before a single real message or
real datum**: withdraw-from-approved · the real page path · the
consent-vs-apology class.

**WE ALMOST CHOSE** treating them as ordinary backlog — each is small, none
was blocking anything at the time.

**WHY WE TURNED** each names a way a real person gets hurt: a wrong approval
flying unrecallable; the gravest escalation being a mark nobody receives; a
person who said STOP being messaged.

**MINE** — THE STRATEGIC COUNCIL, ruled as a hard precondition. **⌁** ______

**SOURCE** `fix_plan.md:1564-1567`.

---

### F-P06 · Fork #3 — the apology does not override the NO

**WE CHOSE (R1):** a `harm_correction` **NEVER** transmits through a STOP or a
revoked consent. The suppressed endpoint's obligation opens a restore-reach
task and **a named human carries the apology by hand**.

**WE ALMOST CHOSE** — and this is the strongest road not taken in the whole
book, because it was the *live measured behaviour at the time* — an override
for `harm_correction`, recorded loudly on the delivery row. Its argument:
*telling someone our guidance harmed them is safety, not marketing*; canon
already ranks the confession above quiet hours (*"the confession outranks the
comfort feature, always"*); Q-38's ratified band already lets
safety_adjacent/urgent ride past an opt-out, and a confession carries both
flags **by its nature**. Under that reading, refusing to reach the harmed
person is the machine choosing its own comfort over their right to know.

**WHY WE TURNED** his ruling, and its reason is the one sentence in the record
I would put in front of the crucible first: **"The machine binds its own
power where it feels most righteous."** A person who said STOP said it to the
institution, not to a category. The obligation does not vanish — it becomes a
*human's* job.

**Also note, honestly:** the build recorded the pre-ruling behaviour as
measured fact *both ways* (a confession rode past a live STOP; the same STOP
suppressed an ordinary notice), and stated plainly that **Rec 1 was a CHANGE
to current law and Rec 2 would have RATIFIED it.** He changed the law.

**MINE** — THE FRONTIER COUNCIL, R1, 2026-08-12. **⌁** ______

**SOURCE** `fix_plan.md:1400-1405` · `fix_plan.md:2075-2081` (the measured
truth, both readings) · `fix_plan.md:2175-2184` (the fork as first raised).

---

### F-P07 · Q-38 — where the emergency carve-out's class boundary sits

**WE CHOSE** `safety_adjacent · urgent · critical` **override** a consent
opt-out; `routine · elevated` **honor** it.

**WE ALMOST CHOSE** moving `elevated` across into the override band. Its
argument: U4 raises a report above routine *precisely because something
warranted attention*; a class that exists to say "this is more than ordinary"
reads badly as one that waits.

**WHY WE TURNED** an opt-out is a stronger act than a quiet-hours preference,
and `elevated` is the ambiguous middle. **He ratified the band as built.**

**MINE** — ratified 2026-08-08. Note the deliberate asymmetry with **Q-32**,
where he ruled the *opposite* way on the quiet-hours axis: `elevated`
**overrides** quiet hours. Two different bands on two different axes, both
his, both deliberate.

**⌁** ______

**SOURCE** `fix_plan.md:2658-2660` (Q-38) · `fix_plan.md:11188-11192` (Q-32) ·
`fix_plan.md:11037-11052` (the ask).

---

### F-P08 · Q-26 — a member's withdrawal reaching back through a human's signature

**WE CHOSE** — and this one the build chose *first*, then he confirmed — a
**revoked declaration** does not notify: the person is WITHHELD and RECORDED,
never messaged. A **superseded membership** still resolves.

**WE ALMOST CHOSE** the signed-audience-is-immutable reading whole: the
approver signed a sealed snapshot; the send targets exactly those people; a
mirror update does not reach back. Under it, a withdrawal binds only *future*
assessments.

**WHY WE TURNED** the asymmetry is principled and is stated in code: a
superseded membership is *the institution's belief changing*; a revoked
declaration is **the member's own act under E10.6**, and a revocation binding
only future assessments would be a lie to the person who performed it. The
build went that way because the existing law was written and bold
(`criteria/people.py`) and because the alternative *left the worse behaviour
live*. **He confirmed it** (ruling 11, 2026-08-08).

**MINE (confirmed) / OURS (originated).** **⌁** ______

**SOURCE** `fix_plan.md` Q-38 · "only future assessments would be a lie to the person who performed" (built, and the collision filed as Q-26) ·
`fix_plan.md:11165-11167` (his ruling) · `fix_plan.md:11399-11417` (the ask).

---

### F-P09 · D-086 — the machine never authors what a frightened person reads

**WE CHOSE** a **ratified template store**: each template is HIS sentence with
slots the record fills (place · time · what changed · what to do). The machine
**SELECTS** a ratified template and **FILLS** it from the card. It never
authors member-facing prose.

**WE ALMOST CHOSE — and this is the ninth-U-step, one of the ten roads the
standing order names by hand.** A ninth understanding step: a model drafts the
member-facing body, a named human approves it before it sends. Its argument at
full strength: (i) the human-in-the-loop gate is *already* there — the notice
is signed by a named human before a byte moves, so a model's draft is never
unsupervised; (ii) a template store cannot say what a template's author never
anticipated, and the honest failure mode of templates is a *generic* sentence
in a specific emergency — which is exactly the harm the arc exists to fix;
(iii) the record already carries the facts a good sentence needs; a model
composing them is strictly more informative than a fixed slot-filler; (iv)
every other U-step in this system already produces model output that a human
reads.

**WHY WE TURNED** his ruling, and his reason is the load-bearing one:
**it would put a model's prose in front of a frightened person — the one place
this architecture has always refused to let a model speak.** The template shape
is honest *by construction* and person-data-clean *by shape*, and the operator
sees exactly what will send. The counter-cost is accepted and named in the
sheet: **a shape whose template he has not ruled sends nothing at all** — the
card is refused at the draft rather than getting the generic line it gets
today. That is a deliberate strictness, not an oversight.

**MINE** — D-086, 2026-08-17. **⌁** ______

**SOURCE** `fix_plan.md` D-086 · "template is HIS sentence with slots the
record fills (place · time" (D-086 whole) · `A45_NOTICE_TEMPLATES.md:3-8` (his
words verbatim) · `A45_NOTICE_TEMPLATES.md:37-43` (law 4, the strictness).

---

### F-P10 · D-079 — the pilot's red, deferred until a campus is chosen

**WE CHOSE** to defer the pilot charter until a real counterpart exists.

**WE ALMOST CHOSE** — and this was **my recommendation, which he overruled** —
charter-first: write the pilot's failure conditions before choosing a campus,
because *a pilot that cannot fail proves nothing* (the vacuous-witness class,
at company scale).

**WHY WE TURNED** his call, with the risk **named on the record** and the
resolved-stays-resolved rule attached: **not to be re-raised.**

**MINE — and divergent from the build's recommendation.** This is one of the
places where a foreign attacker will find the build's own argument still
standing in the record. **It is a FORK for him, never a defect.** **⌁** ______

**SOURCE** `fix_plan.md:734-738`.

---

### F-P11 · D-080 — whose legs at 3 a.m.

**WE CHOSE** the pilot campus's existing duty structure (res-life /
facilities on-call) owns the console in their hours; the founder is the
**named escalation**.

**WE ALMOST CHOSE** founder-as-operator for the pilot — simplest, fastest,
and honest about a one-person company.

**WHY WE TURNED** it tests the real operating model, the one that scales past
pilot one, rather than a crutch that has to be dismantled later.

**MINE** — 2026-08-14. **⌁** ______

**SOURCE** `fix_plan.md:739-743`.

---

### F-P12 · The channel pivot: SMS-first, both directions

**WE CHOSE** SMS/MMS as the primary channel **both ways** — members report by
texting the campus number, and receive notices the same way. Email is the
fallback. In-app is demand-driven. The tokenized notice landing page ships as
*delivery infrastructure*, because carrier DLRs prove hand-off, not eyes.

**WE ALMOST CHOSE** the original ratified doctrine (D-011): **the in-app inbox
is the confirmed-read anchor**, SMS/email/push are reach layers bound to their
honest evidence ceilings. Its argument is strong and is still true: in-app is
the only channel where "a human confirmed they read it" is an honest claim;
SMS **may never** claim read (§5.6a's ratified ceiling); building SMS-first
means building the reach layer before the evidence layer.

**WHY WE TURNED** his words: *"use Messages for reporting incidents and for
receiving incidents, with fallback to emails."* Zero-install, works on every
phone — the access statement. The evidence cost was met head-on rather than
hidden: the page-open became **our own witnessed event**, the proof-of-read
for every external channel, folding into the chain — and even then only after
he ratified a word for it (`delivery.page_fetched`, Q-27) that says *literally
all we know* and nothing more. **`fetch_count` is still not reach** until the
bot-filter's N lands (Q-28, open).

**MINE** — 2026-08-07, supersedes the G-21 channel fork. **⌁** ______

**SOURCE** `fix_plan.md:2706-2726` · `DECISIONS.md` D-011 ·
`fix_plan.md:11197-11204` (Q-27/Q-28 rulings) ·
`fix_plan.md:11343-11365` (Q-28 still open).

---

### F-P13 · Model-agnostic infrastructure, and the in-house router

**WE CHOSE** an **in-house router** on our own door-confirmed transport: ONE
`OPENAI_COMPAT` adapter, **registry-as-CODE as the egress allowlist**,
founder-ratified `ai_model_routing` + `ai_model_prices` rows, Q-40's
served-model echo asserted at the seal. Governed by a written rule: **no
library on any §5.1-budgeted / ledger-feeding / member-content call.**
Pydantic-AI is the named fallback; **LiteLLM never**.

**WE ALMOST CHOSE** a routing library (LiteLLM is the obvious one) — it is the
industry default, it is maintained, and writing an egress allowlist by hand is
work nobody thanks you for.

**WHY WE TURNED** his words opened it (*"a model agnostic infrastructure with
model router/switcher so I can use different model from different providers as
they become available. I want to start with using Kimi K3"*), and the shape was
research-gated: three deep-research agents, then options, then his lock-in
card. The written rule exists because a library in the budgeted call path
means a third party decides what our ledger records.

**MINE (the mandate + the lock-in) / OURS (the four seams).** **⌁** ______

**SOURCE** `fix_plan.md:2633-2652` (his words + the research gate) ·
`fix_plan.md:2677-2704` (the ruled lock-in, all four).

---

### F-P14 · Q-1 — health as the governor; no numeric token cap

**WE CHOSE** no numeric token cap on the campaign. Gates, doors, and his live
review are the governor.

**WE ALMOST CHOSE** a hard token budget — E19.1 demands budgets (time · tokens
· spend), and time and spend *are* ruled.

**WHY WE TURNED** his ruling. The honest consequence is stated in the cost
ledger: until he rules a number, **renewal rides E19.3 health alone**, with
approximate spend accounting in every digest. The measured campaign cost is a
**floor**, not a total — main-loop spend is not visible to the recording hand
and is excluded, labelled.

**MINE** — 2026-08-08, batch-1 ruling 4. **⌁** ______

**SOURCE** `fix_plan.md:2601-2604` · `fix_plan.md:10876-10914` ·
`DECISIONS.md` D-077 ("The one open contract field").

---

### F-P15 · THE EXCHANGE — a foreign lineage before the build, not after

**WE CHOSE** to hand the entire groundwork to a mind of a different lineage
(GPT-5.6-sol, max reasoning) **before Build Phase 1 opened**, with a dual
mandate: independent total re-examination + directed work (the AC floors and
the build-start drafts) + a horizon lens no wave had run.

**WE ALMOST CHOSE** trusting fifteen internal adversarial waves. They were
real, and their cures were real.

**WHY WE TURNED** *"everything here came from one lineage whose folds it
cannot see itself."* The exchange returned **REJECT FOUNDATION-CLOSED; ACCEPT
THE CORE FOR REPAIR** — 7 P0 + 10 P1 + 4 P2 — **and a fifteen-item WITHSTOOD
list that independently re-derived the core.** The accountable hand contested
**nothing**; concession rate 100%. Three of my own terminal conclusions were
struck by that record.

**MINE.** D-087's foreign crucible is this decision, made again at the next
altitude. **⌁** ______

**SOURCE** `DECISIONS.md` D-050 (the charter) · D-054 (the verdicts and the
corrections I own) · D-055–D-060 (the cure round and convergence).

---

### F-P16 · D-053 — maximal knowledge; reading maximal, writing walled

**WE CHOSE** the entire vault readable for the foreign session. Two walls
stand: **vault writes never**, and **the reproduction wall** (hold-close is
never quoted, paraphrased, or reproduced into this repo or any report —
path-and-section citations only).

**WE ALMOST CHOSE** the D-052 allowlist (five files), and before that D-050's
rail (no vault at all).

**WHY WE TURNED** his ruling, with a plain statement of the enforcement truth:
*"a local agent cannot actually be stopped from reading files; the restriction
was instruction-level only."* So the wall moved to the place it can actually
be enforced — the **write** side, which `git status` proves mechanically.
**The sealed-package lane stayed vault-free by construction**, so the exchange
still ended with one lane that saw everything and one that saw only what the
world sees.

**MINE.** This is Book VI's wall, and its reasoning. **⌁** ______

**SOURCE** `DECISIONS.md` D-050 (the rail) · D-052 (the amendment) · D-053
(the removal) · `AGENTS.md:56-87` (THE LAWS as they stand).

---

### F-P17 · GOV-1 — a different model family blind-re-derives the two gravest decisions

**WE CHOSE** a cross-model blind check on D-004 and D-015: stage 1 derives
from question + constraints only; stage 2 reveals the committed verdict and
demands concur/diverge + strongest objection.

**WE ALMOST CHOSE** — and this was **the build's first recommendation** — a
human architect.

**WHY WE TURNED** his pick, recorded faithfully as a divergence. The result:
**D-004 CONCUR** (the blind stage independently derived SDK-thin + Postgres
card-machine before seeing the verdict), **D-015 DIVERGE** — the blind stage
picked default-redact-with-carve-outs, the exact argument F-004's option (b′)
carried when he ruled with it in view. Disposition: **no re-decision**; the
divergence is preserved verbatim and *strengthens* the Phase-2 redaction eval's
standing as a live gate.

**MINE — and divergent from the build's recommendation.** **⌁** ______

**SOURCE** `DECISIONS.md` D-046.3 · D-048 ("THE GOV-1 OUTSIDE CHECK —
DISCHARGED").

---

### F-P18 · F-005 — the covenant amendment, provisional

**WE CHOSE** direct-honor **conditioned on the lawful channel**, effective
immediately: own-record via §99.10 honored directly; refused third-party
appeals routed to a named human + the regulator. **Marked PROVISIONAL**, with
counsel items 14/15 open as verification.

**WE ALMOST CHOSE** the unconditioned vow (the first recommendation).

**WHY WE TURNED** his pick of the second recommendation, with a named path
home in both directions: if the §99.10 theory holds at full strength the vow
**snaps back** to unconditioned; if counsel confirms the exposure, the
amendment finalizes and rides the Vision's amendment discipline.

**MINE — divergent from the first recommendation, and still provisional.**
**⌁** ______

**SOURCE** `DECISIONS.md` D-046.6 · D-054 (X-7's classification split, still
FOUNDER UNTOUCHED).

---

### F-P19 · The console bar: all four variants refused

**WE CHOSE** to throw away four full design variants and run one deep
iteration pass, then a commanded re-iteration, then the lock.

**WE ALMOST CHOSE** shipping the best of the four and iterating in code.

**WHY WE TURNED** his words: V4 *"just straight bad"*; V1/V2/V3 *"very average
looking"*; and the standard — *"the most consequential decision we will make in
Libration's history … has to be out of the box … not just a dashboard [but]
something people can rely upon."*

**MINE** — 2026-08-09, card 8. **⌁** ______

**SOURCE** `fix_plan.md` Q-25 · "most consequential decision we will make in Libration's history … has to" · `fix_plan.md` Q-25 · "most consequential decision we will make in Libration's history … has to" (the process he
commanded) · `fix_plan.md` Q-25 · "most consequential decision we will make in Libration's history … has to" (the re-iteration + the lock candidate).

---

### F-P20 · Quiet hours 22:00–07:00, against the build's recommendation

**WE CHOSE** the D-048 §7d row-13 original: **22:00–07:00**.

**WE ALMOST CHOSE** 21:00–08:00 (slate H, the build's recommendation).

**WHY WE TURNED** his call, explicitly against the rec. Slate H received a
**recorded withdrawal** rather than a silent drop.

**MINE — divergent.** **⌁** ______

**SOURCE** `fix_plan.md:2588-2593`.

---

### F-P21 · E16.7's witness class, and when it vests

**WE CHOSE** a **senior technical peer under NDA**, seated **before** the
Phase-1 signing-key ceremony (D-048.4) — because the item-3 second-control
need arrives with the ceremony, not with shadow.

**WE ALMOST CHOSE** vesting at shadow (F-003's original trigger), or at first
production deployment as E16.7(3) literally says.

**WHY WE TURNED** the ceremony is where the second control is *actually*
needed. **But the reading is now live and unruled again** — see F-A05
(the two-gate deploy reading) and Book V.

**MINE (the class + the timing) / the current reading is OURS and UNRULED.**
**⌁** ______

**SOURCE** `DECISIONS.md` D-048.4 · `DEPLOY_RUNBOOK.md:20-50`.

---

### F-P22 · D-087 — the foreign crucible itself

**WE CHOSE** that when the line is reached (gate green, every ruled arc
landed, only keys + facts + his go absent), **development STOPS** and a
different lineage attacks the whole thing under a transfer book that inherits
our doubts along with our claims. Nothing merges past the crucible tip until
it closes.

**WE ALMOST CHOSE** continuous adversarial review during the build (which we
also did, ~3.35M subagent output tokens of it) with no stop.

**WHY WE TURNED** his standing order, and its reason: *"built end to end by one
family of minds; before any real person depends on it, a different lineage
attacks it with everything it has — for the person in the stairwell, not
against the builder."*

**MINE** — D-087, 2026-08-18. **This book is that order being carried out.**
**⌁** ______

**SOURCE** `fix_plan.md` D-087 · "built end to end by one family of minds;
before any real person" · `fix_plan.md` D-087a · "mechanically at the freeze tip) · the SITTINGS DRAIN before the freeze" (D-087a's four lock-ins).

---

## §2 · STRATUM II — ARCHITECTURE FORKS

*Decisions about the shape of the machine. Mostly OURS, several
cross-lineage-confirmed, several forced by a live database.*

---

### F-A01 · The memory layer is built on Postgres — no memory product in the spine

**WE CHOSE** all five memory stores (decision graph, world-model, episodic,
learned normals, semantic recall) as typed, versioned, bitemporal relational
schema on Postgres. Graphiti's four-timestamp edge model adopted as a
*reference design*, not a dependency.

**WE ALMOST CHOSE** (1) a memory product as the spine (Zep/Graphiti, Cognee);
(2) XTDB v2 for bitemporality; (3) Neo4j or Apache AGE for the graph. The
strongest of these is (3): campus graphs *are* graphs, and openCypher is
better at graph queries than recursive CTEs.

**WHY WE TURNED** every surveyed memory graph is **LLM-extracted-and-accreted
— the inverse of the Goal's compiled-and-ratified**; tenancy is uniformly
application-level namespacing; no product documents ratification workflows,
per-class retention clocks, or any FERPA posture. On the graph: campus graphs
are thousands of nodes with bounded traversals — recursive-CTE territory — and
**AGE remains available on the same Postgres** if traversal complexity ever
demands it. A cheap future door, not a present need.

**Standing re-survey trigger, recorded:** a product shipping ratification
workflows + hard tenant isolation + education-records posture re-opens the
question **for non-spine slices only**.

**OURS** — evidence-led, RESEARCH §S3. **⌁** ______

**SOURCE** `DECISIONS.md` D-002.

---

### F-A02 · The AI runtime is SDK-thin — the card state machine IS the orchestrator

**WE CHOSE** plain Anthropic SDK calls inside our own durable Postgres state
machine. Retries/timers/crash-recovery via a boring maintained Postgres queue
library. Escalation path named: DBOS first, Temporal second.

**WE ALMOST CHOSE** (a) a full agent framework (LangGraph / OpenAI Agents /
Mastra / AI SDK); (b) the Claude Agent SDK as the *product* runtime;
(c) Temporal; (d) DBOS. The strongest: **Temporal** — deepest replay, real
durability, a decade of operational maturity.

**WHY WE TURNED** every framework persists framework-shaped state parallel to
the policy DB — **a second source of truth to reconcile under audit**. The
Agent SDK is the Claude Code harness (0.x, near-daily releases, commercial
ToS): right for the *development factory*, wrong imposition for product
stages. Temporal's history is a bounded operational record (Cloud ≤90 days)
and **our proof log is the record of record anyway**. DBOS is the closest
structural fit and is named as the first escalation.

**Cross-lineage confirmation:** the GPT-family blind stage independently
derived this before seeing the verdict — **CONCUR** — with two practitioner
cautions **recorded as build law**: (i) *"Postgres-as-orchestrator can quietly
become a homemade workflow engine"* — leases, retries, deadlines, dead-letter,
crash recovery must be built deliberately; (ii) pinned model ids do not
guarantee serving-behaviour stability.

**OURS — and independently re-derived by the other lineage.** **⌁** ______

**SOURCE** `DECISIONS.md` D-004 · D-048 (the outside check).

---

### F-A03 · Python spine, TypeScript surfaces

**WE CHOSE** Python for the proof-bearing spine, TypeScript for the surfaces,
with **one source of truth at the seam**: JSON Schemas emitted from the
spine's Pydantic models; TS types generated, never hand-mirrored.

**WE ALMOST CHOSE** TS-everywhere (one toolchain, shared zod schemas, TS 7.0's
Go-native speed) or a Rust spine.

**WHY WE TURNED** the AI/eval ecosystem seat is Python-first (Inspect is
Python; reference code lands Python-first); pydantic gives
runtime-validation-by-default *as culture*, which is what audit obligations
actually consume. Rust was rejected on evidence — no official Anthropic SDK,
campus-scale load is a correctness problem not a throughput one.

**Named revisit trigger, recorded:** at the Phase-1 retro, if
current-generation evidence shows agent-written TS decisively more reliable
for our repo shape, or the seam cost proves heavy, **this record reopens.**

**OURS** — moderate-high confidence, counter-case recorded. **⌁** ______

**SOURCE** `DECISIONS.md` D-003.

---

### F-A04 · The floor is AWS

**WE CHOSE** AWS, one US region, RDS for PostgreSQL 18 (**not Aurora**),
S3 Object Lock as D-006's WORM leg, OpenTofu (**not Terraform**) as IaC.

**WE ALMOST CHOSE** GCP (PG18 default; FERPA page is Workspace-centric),
Azure (strong FERPA DPA; viable second), or an indie PG host
(Neon/Crunchy/Tiger — attractive economics, **no FERPA artifacts**, so the
paperwork cost lands on us at every procurement).

**WHY WE TURNED** AWS carries a dedicated FERPA whitepaper, S3 Object Lock was
already the WORM anchor leg, and it has the broadest campus-IT familiarity in
HECVAT reviews. Aurora would need its own temporal-constraint verification.
**Gate-4 counterweight recorded:** plain PG + OpenTofu + open schemas keep the
exit real — a migration is `pg_dump` + `tofu apply` elsewhere.

**OURS** — later re-affirmed as the pilot shape by C4-2 (AWS pilot-lean,
~$57–65/mo, us-east-2), which is **MINE**. **⌁** ______

**SOURCE** `DECISIONS.md` D-007 · `fix_plan.md:1017-1025` (C4-2) ·
`DEPLOY_COUNCIL.md:3` (the lock).

---

### F-A05 · The two-gate deploy reading

**WE CHOSE** — as a **reading the runbook surfaces and explicitly does not
decide** — that E16.7(3)'s witness clause defines "first production
deployment" as *"the first time Libration stands between a real person and
harm."* So the runbook has TWO gates: **Gate A** (fictional-data staging
deploy, production-grade infra, real spend, real TLS) **likely needs no
witness**; **Gate B** (the first real member datum) **requires the named
external human witness seated first**.

**WE ALMOST CHOSE** the stricter reading: the witness vests at the first
production *infrastructure*, fictional or not. Its argument: a deploy is a
deploy; the clause says "first production deployment" before it explains
itself; and the second control exists precisely because a solo founder's
first live system is when a mistake is cheapest to make and hardest to see.

**WHY WE TURNED** we did not. **This is open and it is his.** The runbook
states it that way and names the consequence: if he rules the stricter
reading, **the witness seat becomes item 0 of the hands-list and everything
below waits on it.** Until he rules, the conservative posture is: prepare the
witness seat in parallel; never let Gate B arrive with the seat empty.

**⌁ UNSURE — this is the mark I most want checked.** The *reading* is OURS;
the *ruling* is MINE and has not been made. It is listed in Book V as an open
gap and here as a fork. **⌁** ______

**SOURCE** `DEPLOY_RUNBOOK.md:20-55` · `fix_plan.md` C4-2 · "clocks already live there, T1 = a dial). Nothing deploys or spends" (C4-2's
surfacing) · `fix_plan.md` D-080 · "a canon reading, flagged not ruled" (the sixth council's note, *"a canon
reading, flagged not ruled"*).

---

### F-A06 · H-5's tool: a stdlib explicit-state model, not TLA+

**WE CHOSE** a pure-stdlib explicit-state model in
`packages/spine/statespec/`: the §5.9 tuple as a frozen dataclass, every row
as a guarded action, a **bespoke bounded BFS explorer** asserting invariants
over every reachable state, commutation obligations checked exhaustively, the
authoritative transition enumeration **GENERATED from the model**, and the
refinement map first-class.

**WE ALMOST CHOSE** TLA+/TLC (the canonical checker, strongest formal
pedigree) or Quint/Apalache (modern TLA-family, better DX). Their argument:
the pedigree is not decorative — TLC has decades of adversarial use and
liveness/temporal properties a bespoke BFS cannot express.

**WHY WE TURNED** the seam names a **CLASS** (machine-checkable, exhaustive,
invariant-proving), not a vendor. Explicit-state exhaustive search **is TLC's
own method**; at this model's finite bounds it is the same class of proof.
Zero dependencies; the spec IS spine code the orchestrator imports; CI runs it
with no toolchain change.

**TRIPWIRE, recorded:** if the state space outgrows explicit search, or AC-15's
co-gate needs liveness/temporal properties the bespoke checker cannot close,
**adopt Quint (first) or TLA+ (second) at that gate** — the model is already
explicit transitions, so the port is mechanical.

**OURS.** **⌁** ______

**SOURCE** `DECISIONS.md` D-079.

---

### F-A07 · procrastinate over pgqueuer

**WE CHOSE** procrastinate 3.9.x. **Both candidates ran LIVE** on real
PostgreSQL 18.4 against five criteria, in a one-day spike D-004 had named in
advance.

**WE ALMOST CHOSE** pgqueuer 1.3.2 — and it is honestly recorded as capable:
**its C1 also proved atomic** (enqueue → ROLLBACK → count 0). Its argument:
younger but active, moving fast, and a clean asyncio worker model.

**WHY WE TURNED**, in order: (1) **C1 as a versioned SQL CONTRACT** —
procrastinate defers through a stable in-database SQL function, so the enqueue
rides *our* psycopg transaction **with no library import in the write path at
all**. That is exactly "orchestration truth lives in Postgres". pgqueuer is
atomic too, but the write path must hold its driver object. (2) "Boring
maintained": leaner deps, ~7-year track record, sync+async both first-class,
against a fast-moving 1.x. (3) The heartbeat/stalled-sweep recovery story is
**structural, not convention**.

**Not chosen on youth, asyncio-only posture, and a heavier opinionated stack.**

**OURS — both candidates run, not read about.** **⌁** ______

**SOURCE** `DECISIONS.md` D-080.

---

### F-A08 · FastAPI; psycopg-raw with no ORM; deps enter CI by declared install

**WE CHOSE** FastAPI (pydantic-native; request/response models **are** the
D-003 models; OpenAPI emission feeds the TS-types seam; serves the SPA from the
same runtime). psycopg 3 with **raw SQL, no ORM**. Runtime deps declared in
`packages/spine/pyproject.toml`; CI installs them; **tests that need deps or
Docker FAIL when absent — never skip.**

**WE ALMOST CHOSE** Django (batteries — but its ORM is a parallel model layer
beside our SQL-first store: the D-004 second-source-of-truth class), Litestar
(credible, younger, smaller bus factor — **named FIRST ALTERNATE** if
FastAPI's pydantic coupling breaks at a major), or stdlib http (no schema
emission — the seam law loses its source).

**WHY WE TURNED** migration zero's DDL is the schema of record (law in
CHECKs/FKs/RLS); an ORM would re-describe it and drift. **A green that skipped
the store is a lie.**

**OURS.** **⌁** ______

**SOURCE** `DECISIONS.md` D-081.

---

### F-A09 · The console's build home: the platform repo's `web/`

**WE CHOSE** a real React+Vite app in the platform repo, over the
door-confirmed API, inheriting the demo's token architecture (scoped tokens ·
brand-check gate · the two-font brand). **The demo stays the demo, untouched.**

**WE ALMOST CHOSE** growing the demo into the product, or a separate console
repo.

**WHY WE TURNED** his ruling. The demo remains the **behavioral reference,
never an alibi** — a discipline the charter states in those words and the
practice notes carry with per-adoption justification.

**MINE.** **⌁** ______

**SOURCE** `fix_plan.md:2389-2393` · `DECISIONS.md` D-077 §III ·
`fix_plan.md:12361-12421` (the practice notes, incl. "divergences to
respect").

---

### F-A10 · The per-step prompt seam (P-1)

**WE CHOSE** `prompts_for(card_id, step, card_so_far)` — **per step**.

**WE ALMOST CHOSE** the per-round form `prompts_for(card_id, card_so_far)`.
Its argument: fewer calls into the builder, one assembly per round, and the
DAG runs rounds not steps anyway.

**WHY WE TURNED** his ruling (P-1), after the build named the seam as
deliberately **un-wired** so naming it was a one-line change rather than a
committed shape. The per-step form is what makes §5.1's card-so-far column
true at the grain the contract describes.

**MINE** — the omnibus sitting, `A40-PROMPT-RAT 2026-08-15`. **⌁** ______

**SOURCE** `fix_plan.md:61-70` (the seam held un-wired, three rulings owed) ·
`PROMPTS_RATIFICATION.md:11-21` (P-1 ruled) · `:1064-1082` (the rejected
form) · `fix_plan.md:585-608` (the wire, built to the ruling).

---

### F-A11 · The sign-predicate mirror that would have narrowed the statespec

**WE CHOSE** to mirror `notice_withdraw_`'s `_has` shape when widening the
refusal edge — making the reject guard **byte-identical to withdraw's**.

**WE ALMOST CHOSE** — and **this was the orchestrator's own written brief** —
mirroring the **SIGN** predicate.

**WHY WE TURNED** the builder measured that sign uses `_prog` (the
**progression** guard), so mirroring it would have **REMOVED an existing edge**
(a resting draft undisposable once protect completed) — a **NARROWING of the
sealed structure**, the exact opposite of the ruling it was carrying out.
`lifecycle.py`'s own docstring names withdraw as reject's twin (*"a DRAFT-side
terminal; same law"*), and §5.9 B-4 already calls both DRAFT-side terminals —
so this is **canon reading, not canon change**: no ARCHITECTURE edit. Model
result: 7144 states unchanged, **+332 transitions**, `notice_reject_0`
332→664 = exactly withdraw's count, explorer green. `TRANSITIONS.generated.md`
regenerated by its own command, never hand-edited.

**OURS — and it is here because a delegate corrected the accountable hand's
brief and was right.** That is a fact about how this build makes decisions,
not just about this edge. **⌁** ______

**SOURCE** `fix_plan.md:162-176`.

---

### F-A12 · The class-guard scan: measured, and honestly NOT built

**WE CHOSE** **not to build** the static class-guard scan for phantom entity
refs. **The seam IS the class guard.**

**WE ALMOST CHOSE** the scan — and the docket asked for it by name.

**WHY WE TURNED** it was measured before it was written: **4 flags, 0 true
positives, structurally blind to 5 refs.** And the deeper reason: *"every
future refusal witness must contain a phantom BY CONSTRUCTION, and an
allow-list is exactly the mechanism by which the original claim went unchecked
for weeks."* The runtime seam reads the live view, sees through constants and
loop variables — proof: **it found all 17 with no scanner.**

**The residual is disclosed, not claimed closed:** a phantom fixture whose
test asserts only refusal-shaped outcomes stays green-for-the-wrong-reason;
the scan would not close that either.

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md` D-086 · "fixture whose test asserts only refusal-shaped outcomes stays green-for-the-wrong-reason; the scan would" · `fix_plan.md` D-086 · "fixture whose test asserts only refusal-shaped outcomes stays green-for-the-wrong-reason; the scan would" (the arm, and *"the
docket said three phantoms; there were five"*).

---

### F-A13 · The fold's invention-vs-declaration line

**WE CHOSE**: **the fold refuses its own INVENTION, never a producer's
explicit declaration.** A `HUMAN_ACT_LITERALS` member staged with no `_actor`
— or claiming `human` while naming nobody — is **quarantined** under a reason
naming the defect, never sealed misattributed. But a machine-actored
correction folds, so §5.6's boundary can refuse it downstream.

**WE ALMOST CHOSE** refusing *every* machine actor on a human-act literal.
Its argument is clean and symmetric: a human act with a machine actor is a
false record either way.

**WHY WE TURNED** the confession machinery's own witness depends on a
machine-actored correction **folding** so it can be refused at the right
layer. The set was **DERIVED, not freehanded**: all 18 production staging
sites swept, the door re-derived independently (18=18), 8 human-act, 4 mixed
excluded with every machine leg cited.

**P-5 then ruled this line IS LAW.** The residual stays his: whether a
human-act literal may **ever** carry a machine actor — today's line is pinned
by witness 4b until he rules.

**OURS (originated) → MINE (ruled as law, P-5).** **⌁** ______

**SOURCE** `fix_plan.md:268-314` · `PROMPTS_RATIFICATION.md:11-21` (P-5) ·
`:1161-1184`.

---

### F-A14 · `/healthz` is 200-only

**WE CHOSE** a public `/healthz` that answers **only** "this process is up",
**200-only**, with its docstring naming everything it does not measure
(a green `/healthz` is fully compatible with a dead database and a week-dead
worker — *said in code*, so nobody reads it as a NOC).

**WE ALMOST CHOSE** the literal 200/503 shape everyone expects.

**WHY WE TURNED**, argued: the honest 503 for a dead process is **no answer**
(the socket), and an in-process 503 would mean probing the DB from the public
route — so **a DB blip would pull EVERY process from rotation at once**,
killing `/n/{token}` and the webhooks exactly when the DB returns. The
deviation was **flagged as his to keep or reverse, one line either way**.

He kept it: **P-7, the omnibus sitting.**

**OURS (argued) → MINE (kept).** **⌁** ______

**SOURCE** `fix_plan.md:222-238` · `PROMPTS_RATIFICATION.md:11-21` (P-7) ·
`:1208-1224` (the literal form rejected).

---

### F-A15 · An unmakeable claim refused: `db_reachable: false`

**WE CHOSE** to name, in the model's own docstring, that
`db_reachable: false` **can never arrive over HTTP** — the operator gate
itself needs the DB, so a fully dead DB is a **loud 500 before the handler
runs**. The field's real branch (DB dies between gate and read) is driven
directly. **The blunt monitoring signal is THE ROUTE FAILING**, and the
runbook says so.

**WE ALMOST CHOSE** shipping the field as if it worked.

**WHY WE TURNED** a field that cannot report the state it names is a lie in a
health endpoint, which is the worst possible place for one.

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md:233-238` · `DEPLOY_RUNBOOK.md:68`.

---

### F-A16 · The T1 IdP crossing: the IdP replaces only the password check

**WE CHOSE** OIDC authorization-code on `session.py`'s seam. The IdP replaces
**only** the password check; `mint_token`/`require_operator`/the cookie
contract are **AST-byte-identical** (door-verified). The session carries the
SPINE's `operator_id`, never the IdP subject — so the directory is re-read
every request and a seat disabled mid-shift stops acting. **THE DIRECTORY
REMAINS THE AUTHORITY:** an IdP subject with no `spine.operators` row gets a
flat 401. **No auto-provisioning anywhere** — a seat is an institutional act,
not a login side effect.

**WE ALMOST CHOSE** IdP-as-directory with JIT provisioning — the standard SSO
shape, and the one every campus IT department expects.

**WHY WE TURNED** the whole witnessed-seat architecture rests on the seat
being an institutional act. **The shape was disclosed as mine to redirect and
he did not redirect it.**

Two sub-forks inside it, both OURS, both cured after a panel refused:
- **`SPINE_OIDC_REQUIRED` fails CLOSED** (default off; his act declares the
  crossing). Before the cure, a crossed campus losing one secret **silently
  un-retired the password** and the published sandbox seats signed back in.
- **Hand-written RS256** (construct-and-compare EMSA blocks, 2048-bit floor,
  alg pinned) because the repo has no JOSE dependency — D-081.4 flagged. An
  11-case forgery battery **with a positive control** could not forge a token,
  a session, or a seat.

**OURS (shape, disclosed) / MINE (the crossing's go, C3-1c).** **⌁** ______

**SOURCE** `fix_plan.md` C3-1c · "THE DIRECTORY REMAINS THE AUTHORITY" · `fix_plan.md` C3-1c · "THE DIRECTORY REMAINS THE AUTHORITY" · (C3-1c).

---

### F-A17 · Anchoring is per-card; the checkpoint links by ROOT

**WE CHOSE** a checkpoint created **with its token in ONE immutable INSERT**
(born-anchored), pure RFC-6962 Merkle with domain separation, and — crucially
— the verifier **recomputes from `card_merkle`'s per-card leaves and links
checkpoint→card by ROOT, never by the seq span.**

**WE ALMOST CHOSE** compute-then-anchor-later (the obvious shape), and
linking by the checkpoint's `seq_from/to` span.

**WHY WE TURNED** both were refused by the schema and by a measurement:
`checkpoints` and `card_merkle` are **INSERT-only** — there is no "anchor it
later" to UPDATE. And `checkpoints` has **no `card_id`** and stores a
TENANT-WIDE span, so in a multi-card tenant a card's seqs are non-contiguous
and **the span is NOT the leaf set.**

**OURS — forced by the ratified schema.** **⌁** ______

**SOURCE** `fix_plan.md:3974-4004`.

---

### F-A18 · The export carries the whole tenant chain

**WE CHOSE** to export the **whole tenant chain**, and to **name the cost**
rather than fix it: genesis-rooting is proven, so a mid-chain window cannot
prove its prefix.

**WE ALMOST CHOSE** a per-card export that does not leak the whole chain.

**WHY WE TURNED** it needs a **Merkle consistency proof that does not exist
yet**. Named, not built. This is a live gap and appears in Book V.

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md:3861-3866`.

---

### F-A19 · `spine.deliveries` withdrawn; the incumbent extended instead

**WE CHOSE** to **drop a table I had shipped one commit earlier** and extend
the incumbent `spine.delivery_projections` (from migration 0006), which
already carried the **ratified §5.6a honesty ceiling** (confirmed_read only on
in_app/push/voice; SMS may never claim read).

**WE ALMOST CHOSE** keeping both — my new table for the pre-wire states, the
incumbent for the ceiling.

**WHY WE TURNED** a door found the incumbent I never had. Two tables answering
"what happened to this delivery" is a parallel truth, not a consolidation.
**The same class recurred at `spine.assignment_states`** (F-A20).

**OURS — forced by a door, twice.** **⌁** ______

**SOURCE** `fix_plan.md:2818-2834` (F5) · `fix_plan.md:4310-4326` (D3, the
assignment rival).

---

### F-A20 · `assignee_ref` withheld from the OWNER itself

**WE CHOSE** — after three existing laws refused the first design — that the
**OWNER holds the restrained columns**, a definer view projects the rest, the
reader reads only the view, and **`assignee_ref` is withheld from the OWNER
ITSELF**, so it is unreachable *through* a definer view rather than merely
unselected *by* one.

**WE ALMOST CHOSE** granting the console reader a base table (the first
`0048`), then a definer view that simply doesn't select the column.

**WHY WE TURNED** `test_console`'s class guard, the definer's owner-reach map,
and the view-ownership list each refused in turn. **The design they forced is
strictly stronger than mine**, and the lesson is stated plainly:
*"I reached for a mechanism the repo already had and used it at the wrong
level, and only a guard I did not write caught it."*

**And then the door found the sibling I had left open:** I restrained
`assignee_ref` — "the duty seat, never a person" — and left `assigned_by`,
which my own comment calls "a named human", tenant-wide through a console
view **my own scope declaration had forbidden**. Cured by **withdrawal**, not
by card-scoping.

**OURS — the repo's own laws forced it; a door found the half I missed.**
**⌁** ______

**SOURCE** `fix_plan.md:4237-4265` · `fix_plan.md:4291-4308` (D1) ·
`fix_plan.md:4369-4409` (the cure by withdrawal + the structural fix).

---

### F-A21 · Two live tables answering "who owes this card" — the rival withdrawn

**WE CHOSE** to withdraw `0048`'s new table and cure onto the incumbent
`spine.assignment_states` (which had existed since `0007`).

**WE ALMOST CHOSE** keeping the rival. It was better-shaped in one respect
(`0007` admits a row saying `unassigned`; `0048` calls such a row a defect).

**WHY WE TURNED** two live tables answering the same question, neither
referencing the other, contradicting each other on law. **And this ledger
carried an OPEN DOCKET for the incumbent's missing constraints — this was that
slice, and it built a rival instead of the ALTER.**
`unassigned` stays legal on the incumbent, against `0048`'s reasoning:
on a row-based start state it is the **default**, and changing that is a
design change, not a cure.

**OURS — a door refused it.** **⌁** ______

**SOURCE** `fix_plan.md:4310-4326` (D3) · `fix_plan.md:4369-4391`.

---

### F-A22 · THERE IS NO `0064` — a correction chain stopped by its own measurement

**WE CHOSE** to **stop correcting**. The fifth door measured the chain:
findings across five passes went **9 → 3 → 2 → 4 → 3**, *"and their centre of
gravity moved from code to prose to qualifiers within prose. The correction
chain is now `0059 → 0060 → 0061 → 0062 → 0063`, five migrations whose subject
is the accuracy of the one before, and **three of the four corrections
introduced a fresh error of their own. The chain has become a larger risk
surface than the artifact it corrects** — each correction is new permanent
text with its own defect rate, and that rate is not converging to zero."*

**WE ALMOST CHOSE** a sixth migration correcting the fifth.

**WHY WE TURNED** instead, **two of the three residuals were closed in CODE**,
which made `0063` **BECOME TRUE** rather than needing a sixth correction:
*"MAKING THE CODE MATCH THE CLAIM BEATS WRITING A COMMENT ABOUT A COMMENT."*

**OURS — and this is the single sharpest fork in the AI's own
decision-making. A foreign attacker should test whether the stopping rule was
right, and whether it generalizes.** **⌁** ______

**SOURCE** `fix_plan.md` G-17 · "MAKING THE CODE MATCH THE CLAIM BEATS WRITING A COMMENT ABOUT A COMMENT.".

---

### F-A23 · The confession's architecture: a full notice-mint, forced by the schema

**WE CHOSE** `harm_correction` as a **full notice mint**: an audience of
exactly the harmed + a snapshot whose traces resolve to them + a notice
classed `safety_adjacent` + an approval **whose signature IS the
correction.issued human** (not a second sign-off) + the never-held send.

**WE ALMOST CHOSE** a direct-reach architecture: read the sealed correction,
resolve harmed → contacts, deliver.

**WHY WE TURNED** the schema disproved the shortcut, live:
`delivery_projections.notice_id` is NOT NULL with a hard FK to
`spine.notices`, and `send.py` refuses a notice with no approved signed
snapshot. **A confession's delivery record CANNOT exist without a real
notice** — the direct-reach architecture is schema-blocked.

**And the approval sub-fork:** a *second* snapshot approval would be signing
the same fact twice. The named human who minted `correction.issued`, naming
the harmed, **IS the signature.**

**OURS — forced by measurement, twice.** **⌁** ______

**SOURCE** `fix_plan.md:2232-2260`.

---

### F-A24 · The identity fence: a confession anchors by identity, not recency

**WE CHOSE** all three dispatch reads anchor a `harm_correction` notice to the
snapshot **ITS approval bound** — identity, not recency. Sibling confession
acts are **independent human acts, never epochs of one another**. Ordinary
lineage byte-untouched. **Machine-supersede REFUSED** (named-human law).

**WE ALMOST CHOSE** the existing newest-snapshot rule everywhere (which is
what shipped, and it **EpochStaled an approved sibling FOREVER** — the
docstring's own retry recipe bricked it).

**WHY WE TURNED** a door drove it.

**OURS — cured after a door refused.** **⌁** ______

**SOURCE** `fix_plan.md:2135-2145`.

---

### F-A25 · C2 (confession ordering) docketed, not built

**WE CHOSE** **not** to build the ordering guard that blocks Libration's own
outward explanation until the harmed are reached.

**WE ALMOST CHOSE** building it — it is a ratified obligation (D-031's floored
release, the named-human terminal, D-034's 7-year reach-ref clock).

**WHY WE TURNED** *"NO such surface exists in the code — there is no status
page, no operator-broadcast machinery to guard. Building a guard for a
non-existent surface is premature (a guard with nothing to guard is theater,
not safety)."* The ruling is recorded and waits for its subject.

**OURS — and it is honest scoping, not a dodge; the delivery half (C1) is the
half that actually protects the harmed person.** **⌁** ______

**SOURCE** `fix_plan.md` C2 · "page, no operator-broadcast machinery to guard. Building a guard for a non-existent".

---

### F-A26 · The doubt margin includes, and records why

**WE CHOSE (C5-9):** a lawful `adjacent_to` edge naming no relation is
**FOLLOWED**, and the assessment seals `included_without_named_relation`.
§5.5 verbatim: *"inclusion is the default at the margin"* and *"narrowing
without an operator act is forbidden here in every form."*

**WE ALMOST CHOSE** the obvious home for the fact — the per-person
`inclusion_traces` flags.

**WHY WE TURNED** the record shape was **measured, not chosen**: each of those
per-person flags carries a **RULED per-axis aggregation** (`under_doubt` ANDs,
`high_need` ORs) that nobody has ruled for this fact. It extends the
node-scoped `unfollowed` vocabulary instead, inverted — **so no new ratified
word was needed.** The witness ends at a PERSON in an immutable row, not a
node id.

**MINE (the ruling, C5-9) / OURS (the record shape).** **⌁** ______

**SOURCE** `fix_plan.md` C5-9 · "node-scoped `unfollowed` vocabulary instead, inverted — **so no new ratified word was" · `fix_plan.md` C5-9 · "node-scoped `unfollowed` vocabulary instead, inverted — **so no new ratified word was" (the ruling) ·
`fix_plan.md` C5-9 · "node-scoped `unfollowed` vocabulary instead, inverted — **so no new ratified word was" (the ruling owed, as raised).

---

### F-A27 · The worker restraint engineered at the schema, not in a comment

**WE CHOSE** cross-card per-worker aggregation as a **missing capability, not
a setting**: proven structurally via column-level GRANTs and a `pg_depend`
transitive-closure witness, with the restraint **stated over a SET** and every
witness iterating the set, plus a witness that asks the **catalog** which
columns exist.

**WE ALMOST CHOSE** a comment saying "we don't build that view".

**WHY WE TURNED** *"A GRANT is a mechanism; a comment saying 'we don't build
that view' is not, and reaching for the comment is the failure I predicted for
myself before starting."* And the anti-locating sibling proved the point three
ways: a door built §5.5's forbidden map with **two sibling views joined on the
row id I handed out**, a view built on those two (my `pg_depend` asked only for
DIRECT dependents), and a `SECURITY INVOKER` function. Cured **at the shape**:
no relation anywhere may depend on the table at all, at any depth, on any
column.

**Residual disclosed and still open:** an invoker FUNCTION is
indistinguishable in the catalog from the engine's own typed joins.

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md` G-17 · "an invoker FUNCTION is indistinguishable in the catalog from the engine's own" · `fix_plan.md` G-17 · "an invoker FUNCTION is indistinguishable in the catalog from the engine's own".

---

### F-A28 · The four absent registries: named, not invented

**WE CHOSE**, four separate times, to **name an absent registry and refuse to
invent one**: the doubt-rule registry (issue-class → relations) · the
freshness threshold · the `criteria_version` scheme · the magnitude seeds.
Each is supplied visibly by the caller and validated by the engine, and the
absence is **sealed as a self-describing declaration** (`not_consumed()`).

**WE ALMOST CHOSE** picking values. It would have shipped four slices faster.

**WHY WE TURNED** *"inventing a doubt-rule registry here would be the
fabrication this campaign keeps paying for."*

**AND ONE OF THE FOUR WAS FALSE, AND THE RECORD SAYS SO.** `NO_MAGNITUDE_SEEDS`
claimed *"no magnitude-seed registry exists in this repo"* — **measured:
GROUNDWORK §7d IS the Registry seed table, ratified wholesale by the founder in
D-048**, with rows 6, 9, 10 carrying exactly those values. The operative half
was true and the **justification was false — and the justification is the half
a reader inherits.** Absences now **CITE** the ratified value they are not
consuming.

**OURS — and the fourth instance is a recorded self-falsification. The
crucible should assume more of these exist.** **⌁** ______

**SOURCE** `fix_plan.md:6954-6960` · `fix_plan.md:7032-7049`.

---

### F-A29 · Notice content enters the signed artifact (D-086 piece 2)

**WE CHOSE** the body (or template-id + resolved slots) enters `artifact_hash`
**BEFORE** the signature, and `run_send` sources the wire text **FROM THAT SAME
SIGNED ARTIFACT** — so what the operator read and what the phone carries cannot
differ. Plus an immutability-after-approval rule, since `spine.notices` is
UPDATE-able.

**WE ALMOST CHOSE** a body column outside `artifact_hash` — signable, then
silently editable.

**WHY WE TURNED** this makes §5.6's *"any change to CONTENT after approval
invalidates it"* **true for the first time**. Today it cannot break
`rendering_hash` because content is not in it.

**MINE** — D-086 piece 2. **Not built** (piece 1 landed; 2 and 3 are open).
**⌁** ______

**SOURCE** `fix_plan.md:372-378` · `fix_plan.md:412-422` ·
`A45_NOTICE_TEMPLATES.md:562-566`.

---

### F-A30 · Fork (a) vs fork (b): whether a notice body may name its recipient

**WE CHOSE** — as a **measurement forward, not a decision** — that his drawn
sample body is place + time + institution signature with **no person
reference**, so template-bound bodies of that shape are **person-data-clean by
construction** (fork (a)).

**WE ALMOST CHOSE** nothing yet. A body interpolating the recipient is **fork
(b)** and needs a projection.

**WHY WE TURNED** we did not. **The record states plainly: "That choice does
not exist yet and should be made deliberately the day he orders a body."**

**⌁ UNSURE — no fork has been ruled here. It is named so it cannot be made by
accident.** **⌁** ______

**SOURCE** `fix_plan.md` D-086 · "That choice does not exist yet and should be made deliberately the day he orders a body.".

---

## §3 · STRATUM III — MACHINERY FORKS

*Decisions about how the machine builds, verifies, and refuses itself. This is
the stratum where the AI's own decision-making was bent. Almost all OURS —
which means almost all open territory.*

---

### F-M01 · The commit is structurally unreachable on RED

**WE CHOSE** the oracle and the commit ride **ONE `&&` chain in one background
task**.

**WE ALMOST CHOSE** — and had, for a while — running the oracle, reading the
log, then committing.

**WHY WE TURNED** the machine existed all along (`run_evals` exits 1 on RED,
its own line 202); **my chains discarded the exit code via `nohup` and read
logs through a broken pipe.** Then a worse instance: the verification chain
was `grep RESULT log | tail -1 && commit` — **the PIPE's last command (`tail`,
exit 0 on empty input) gated the chain, not `grep`** — so an empty log passed,
and a commit shipped claiming "GATE: RESULT: GREEN" **while the oracle was
still running**. It then finished RED.

**Standing correction, recorded as law:** gate verification reads the RESULT
**text**, never a pipe's exit code. *"'nothing is done until the gate is
green' is a sentence about READING the gate, not about having launched it."*

**OURS — and it is the eleventh cure-recreates-defect episode, in the commit
discipline itself.** **⌁** ______

**SOURCE** `fix_plan.md:1709-1720` · `fix_plan.md:1722-1738`.

---

### F-M02 · A local suite is not the gate

**WE CHOSE**, after measuring, to say **"local suite green (3.14)"** and check
`gh run list` before claiming the gate.

**WE ALMOST CHOSE** continuing to report the local number, which had been
written into **every commit message for a whole session while the merge gate
had been RED for 40 runs.**

**WHY WE TURNED** two causes: `dataclasses.replace` raises `ValueError` on
3.12 and `TypeError` on 3.13+; CI pins 3.12, the build machine runs 3.14 — **so
on the only interpreter that counts, the witness for the most important
property in the token module DID NOT RUN.**

*"NEVER RECORD A PROOF YOU DID NOT RUN — has a second half I had not been
honouring: run it where it counts."*

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md` G-17 · "RECORD A PROOF YOU DID NOT RUN — has a second half".

---

### F-M03 · A sabotage is only a proof if a fixture exists that could show the defect

**WE CHOSE** that every sabotage reports its **failure KIND** (`ERROR` vs
`FAIL` mean different things), and that a survived sabotage is **first evidence
about the WITNESS, not the code** — *"the fastest way to find out is to ask
what value would actually differ."*

**WE ALMOST CHOSE** reading exit codes.

**WHY WE TURNED** I put a false proof in a permanent record: I claimed a
sweep's tenant filter was sabotage-proven; **the door neutered it and the suite
stayed green, because no T2 assignment row was ever created in that file.** My
own mutant had ERRORED on a psycopg type-inference failure and I read the
non-zero exit as a catch.

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md:4475-4494` · `fix_plan.md:6345-6361`.

---

### F-M04 · The harness purges bytecode

**WE CHOSE** running mutants with `-B` and `__pycache__` purged.

**WE ALMOST CHOSE** in-place rewrites, which is what we had.

**WHY WE TURNED** **CPython validates a `.pyc` on (mtime-SECONDS, size)** — so
a harness rewriting a file in place inside the same second imports a **STALE
module** and reports a FALSE "caught". Three of seven sabotage results *were
not measurements*. *"A TOOL THAT CANNOT SEE ITS OWN EDIT REPORTS THE ANSWER IT
ALREADY HAD."*

The same class recurred at a *door*: its first sheet-mutation drive read GREEN
because of its own `.pyc` (same-byte-length mutation). It caught it, purged,
re-drove. **Predicting is not measuring, even for doors.**

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md:6596-6606` · `fix_plan.md:609-612`.

---

### F-M05 · The vacuous-witness hunt: delete the line the guard's own name claims to hold

**WE CHOSE** turning the doors' sabotage discipline **inward**: for each named
guard, delete the exact production line its own name claims to hold —
**GREEN means the guard is a lie.** 78 hunts against 62 named guards → 14
findings; eight were claims the code made with **no witness at all**, five of
those **security** claims.

**WE ALMOST CHOSE** trusting a green suite.

**WHY WE TURNED** the class had been caught **three times by accident in three
days**, and *"this repo's own scar is a FALSE PROOF."*

**The honest boundary is stated:** 71 of 74 hunts came back RED — the suite is
genuinely strong — and **~5% of tests were mutated, chosen by covenant weight;
the untouched 95% is SILENCE, NOT A PASS**, with the untouched families named.

**OURS. The crucible should read that boundary as an invitation.**
**⌁** ______

**SOURCE** `fix_plan.md` C4-4 · "of 74 hunts came back RED — the suite is genuinely strong".

---

### F-M06 · Orchestration law, fixed twice, because I got it wrong twice

**WE CHOSE**, finally: **arcs verify their own modules only; the accountable
hand runs the sharded oracle ONCE at landing, where the chain halts on red.**

**WE ALMOST CHOSE** — and shipped, and it failed — "file-disjoint arcs may run
concurrently."

**WHY WE TURNED**, in two steps: (1) *"File-disjointness is NOT enough when an
arc's METHOD is to break production source"* — a mutating arc owns the whole
tree until its **process is dead**; "the agent reported" is not "the agent is
terminated". (2) Then the deeper one: **the contended resource was never the
FILES, it was the FULL SUITE.** Two arcs with disjoint files hit a RED whose
traceback carets landed inside a docstring — the signature of a file changing
mid-import. *"FILE-DISJOINTNESS IS NOT ENOUGH WHEN EITHER ARC VERIFIES AGAINST
THE WHOLE SUITE. Serialize verification."*

**OURS — my error, three times, now stated as law.** **⌁** ______

**SOURCE** `fix_plan.md` C5-1 · "FILE-DISJOINTNESS IS NOT ENOUGH WHEN EITHER ARC VERIFIES AGAINST THE WHOLE SUITE. Serialize verification." · `fix_plan.md` C5-1 · "FILE-DISJOINTNESS IS NOT ENOUGH WHEN EITHER ARC VERIFIES AGAINST THE WHOLE SUITE. Serialize verification." ·
`fix_plan.md` C5-1 · "FILE-DISJOINTNESS IS NOT ENOUGH WHEN EITHER ARC VERIFIES AGAINST THE WHOLE SUITE. Serialize verification.".

---

### F-M07 · The blind arbiter — and it ruled against me

**WE CHOSE**, when a door raised FX-7 and I contested it, to send the dispute
to a **blind arbiter** (both briefs, authorship withheld) rather than judge my
own defence.

**WE ALMOST CHOSE** ruling on it myself. I had a real argument: a card is
visible in the operator queue ~0.06s after intake with no pipeline at all —
true, and independently reproduced.

**WHY WE TURNED — and this is the finding: IT RULED AGAINST ME ON THE CENTRAL
QUESTION.** AC-5's terminus is **raw triage**, not row visibility — four
anchors say so, and **`console/queue.py` is where I wrote the distinction down
myself** (`understood` / `raw_degraded` / `not_run`, with a comment that
collapsing them "is presumed shown as confirmed"). **A `not_run` card is not a
raw report.** My reading also voided five of AC-5's six clauses, and I quoted
*"visible AND actionable"* while testing only the first conjunct.

FX-7 moved from ALREADY CURED to **OPEN**. Mechanism ② is cured; **arithmetic
① is not** — three rounds at 4s is 12s against a 5s promise. Docketed, not
silently deferred.

**OURS.** **This is the strongest single piece of evidence in the record about
how this build handles being wrong. It is also a live open defect. Both facts
matter.** **⌁** ______

**SOURCE** `DECISIONS.md` D-082 (whole).

---

### F-M08 · Pilot topology Model A: panels, pipelining, ≤2 disjoint arcs, auto-revert

**WE CHOSE** door panels + door-gate pipelining + ≤2 file-disjoint arcs, with
a **catch-rate tripwire: one post-ADMIT escape → auto-revert to serial that
day, reported.**

**WE ALMOST CHOSE** Model A-minus (verification parallelism only).

**WHY WE TURNED** his ruling, sequenced: the non-agent levers land FIRST (his
30-second cap edit · the sharding arc · pipelining), *then* the pilot.
Measured basis: **87.2% of the C1 arc was the refuse→cure loop; the cap tax
was 7.25h / 47.8% of gate time; cadence 38.4 → 13.6 commits/day.** Result:
**~3× throughput at held catch-rate, no tripwire escape.**

**MINE (the ruling) / OURS (the measurement + the shape).** **⌁** ______

**SOURCE** `fix_plan.md:1930-1955` · `fix_plan.md:1957-1969` ·
`fix_plan.md:1607-1619`.

---

### F-M09 · E19.7 — the START MANIFEST and the one lawful test-growth door

**WE CHOSE** splitting the immutable acceptance root from governed test
growth: a founder-written-amendment-only START MANIFEST + one lawful growth
door (append-only, maker≠checker, every addition disclosed). **Weaken/delete/
skip/bypass any existing check, or edit an anchor under colour of growth =
campaign P0.**

**WE ALMOST CHOSE** — nothing coherent. The seam was that **E19.7's
frozen-tests law and the charter's test-first law could not both be obeyed
over a months-long build** without this split.

**WHY WE TURNED** an inaugural foreign exam returned **P0 CX-02**: the
campaign hand's first commit edited an oracle test the contract had declared
agent-unwritable. His written resolution, verbatim: **"Q-3: rec 1. Q-4: rec 1.
Go."** The G-1 addition was then **ratified retroactively** as the first
governed growth.

**MINE (the resolution) / OURS (the seam's diagnosis).** **⌁** ______

**SOURCE** `DECISIONS.md` D-078 · `fix_plan.md:12237-12245`.

---

### F-M10 · No test in this repo can bill

**WE CHOSE** a **socket-level tripwire in `tests/__init__`** — the chokepoint
every TCP client must cross (loopback + AF_UNIX allowed) — so it covers paths
nobody has written yet. The full oracle **is** its evidence: zero egress with
the guard armed.

**WE ALMOST CHOSE** a per-module fake, or trusting that nobody would wire a
live key into a test.

**WHY WE TURNED** the key lands in the environment on a day nobody plans for.
Driven: with a real key in the environment, the wired path was **driven to the
socket, refused at the wire, and scored NOTHING** — and the tripwire refused a
real assembled call **by name**: *"THE TEST SUITE MAY NOT LEAVE THIS
MACHINE."*

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md` D-086 · "THE TEST SUITE MAY NOT LEAVE THIS MACHINE." · `fix_plan.md` D-086 · "THE TEST SUITE MAY NOT LEAVE THIS MACHINE.".

---

### F-M11 · The corpus campaign: the hand authors, he reviews, professionals certify

**WE CHOSE** D-061's hybrid grading law and D-084's ruled batches, starting
with the safety-critical classes (tripwire lanes · urgency boundaries ·
danger-silence · the wheelchair-elevator class).

**WE ALMOST CHOSE** nothing — and that is the point. **AC-6's ratified floor is
824 cases and ZERO existed; the golden set was ONE case; and everyone
including me had stopped saying the word while the machine grew around the
hole** for two councils.

**WHY WE TURNED** his council ruling opened it. **The confession is part of
the fork.**

**MINE (the campaign) / OURS (the silence that made it necessary).**
**⌁** ______

**SOURCE** `fix_plan.md:678-696`.

---

### F-M12 · The harness tells the truth about itself: structural mode is a tautology, pinned

**WE CHOSE** to **pin the corpus harness's structural mode as tautological by
construction, with a test that REDS ON GOOD NEWS.** A deliberately wrong U2
leaf passed clean. Real grading begins with the live key.

**WE ALMOST CHOSE** reporting the structural pass rate as a score.

**WHY WE TURNED** a harness that cannot catch a wrong judgment and reports a
percentage is the decoration alarm firing in the direction nobody watches.

**And the second self-indictment in the same arc:** the maker's guards had a
blind spot **shaped like their author** — they read only `corpus/`, so the
golden case everything is authored against sat outside them.

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md:634-643`.

---

### F-M13 · `ub.band.critical.02` refused conversion — the refusal is the measurement

**WE CHOSE**, after the U4 bands were ratified, to convert **ten** marked
corpus cases and **REFUSE the eleventh**: a dark library with no person named
does not reach *"someone in danger, or cut off from where they must be, NOW"*
— reaching critical needs an inference his text does not supply, and its first
line is *judge by what happens to A PERSON*.

**WE ALMOST CHOSE** converting all eleven. The bands *were* ratified; the case
*was* pre-shaped for it.

**WHY WE TURNED** *"the refusal is what makes the ten a measurement."*
Critical stands at **ONE counted case**; one ruling of his closes it, **no
re-authoring**. The mark's reason was rewritten (bands ARE ratified; the case
still does not follow) and a stale-reason guard refuses any live mark still
claiming "not ratified".

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md:497-513`.

---

### F-M14 · The agent tier policy

**WE CHOSE** (traveling law, §21 v1.19): reasoning, judgment and synthesis stay
**strongest-class**; lower tiers take **zero-ambiguity mechanical briefs
only**; **every delegation disclosed in the turn it happens**. The doctrine
restricts **tiers, never count** — *"spawn as many strongest-class minds as
the work deserves."*

**WE ALMOST CHOSE** cheaper tiers for volume work.

**WHY WE TURNED** the charter is explicit and the reason is the accountability
chain: there is **one** accountable mind, and a judgment made by a cheaper
model is a judgment nobody signed.

**MINE** — the standing charter. **⌁** ______

**SOURCE** `DECISIONS.md` D-077 §C II.

---

### F-M15 · Codex monthly as a standing witness office

**WE CHOSE** a recurring third-Monday foreign governance exam (D-085), and it
has bitten: the inaugural run returned **FAILS AT THE CAMPAIGN BOUNDARY**
(2 P0 / 2 P1 / 4 P2 / 1 P3), paged the founder, **paused the build**, and
produced D-078.

**WE ALMOST CHOSE** one-off reviews.

**WHY WE TURNED** a standing office finds what a one-off cannot: the cage's own
violations.

**MINE.** **⌁** ______

**SOURCE** `fix_plan.md:686-689` · `fix_plan.md:12237-12245`.

---

### F-M16 · THE OPEN FORKS OF 2026-08-21 — six the build refused to decide

*Added 2026-08-21, at the close of the thirteen-commit re-door docket and the
D-104 mind stop. Every entry here is a fork the arcs REACHED, MEASURED, and
did not take, because taking it is his. They are listed with the measurement
in hand so the crucible can attack the measurement, not the intention — and
so a foreign lineage can see exactly where this build stopped itself.*

**(a) THE §5.1 FIRST-PROGRESS BUDGET.** §5.1's ratified budget is 4.0s. Eight
live probes against the ratified engine (`kimi-k3-us` via Fireworks), all
successful: 0.52 · 0.52 · 0.68 · 1.68 · 2.56 · **5.51 · 6.49 · 6.82** s —
three of eight over. At that distribution roughly one call in three abstains
by design, which is why the one case passed, the safety tranche stopped at
case 13, and THE 62 stopped at case 2. **The mind was never heard from on the
starved steps; it never spoke wrongly.** His four options, recorded: re-rule
the sandbox budget · a per-route budget as a ratified row · warm-keep (named
honestly as possibly insufficient — the tail looks stochastic) · retry-once
inside the step budget (a §5.1 semantics change). **MIND-RUNS ARE HELD** until
he picks. *(D-104; vault `audits/2026-08-20-the-62-stopped-by-its-own-law.md`.)*

**(b) GATING THE LEDGER AND THE QUEUE.** The record claimed *"a person's ref
is served to a witnessed seat or to nobody"* as **an absolute across the
router**. Measured cookieless, twice, by two independent doors: `GET
/api/console/queue` → 200 (hands out card ids) → `GET /api/console/cards/{id}/
ledger` → 200 carrying the reporter's own contact as `actor_ref`. The open
reads are the **declared T0 posture** and the record now says so; the
**absolute** was the false part and is scoped to the export. **Whether the two
routes get the C2-3 treatment is his** — a declared posture is not the hand's
to change. A witness now pins the posture AS IT IS, so his ruling lands as an
event, not a drift. *(49fc603 re-door F-01; cured in the record at D-110.)*

**(c) VITEST INSIDE THE ORACLE'S GATES.** The success condition runs
`canon-pins`, `spine-statespec`, `db-apply` and three wired gate-checks; the
shard runner globs `packages/spine/tests/test*.py`. **No frontend witness runs
in the gate that decides "done"** — including the ones that hold the console's
voice law and the signed-out export button. Adding it edits §22's sealed
GATES text, which is a founder act. *(49fc603 re-door F-06.)*

**(d) A SURFACE FOR REFUSED PERSONS.** `_high_need`'s per-notice refusal
(cured 49fc603) means an unclassifiable person no longer denies a campus
sweep — and gets **no row anywhere**: no worker calls `derive_unreached`,
`/escalations` reads only `restore_reach_tasks`, and the documented reader
prints a refused person's ref with a blank reason and no mark. The loud raise
became a log line nothing reads. Whether they get a surface, and what it says,
is a design decision. **The assessment this arc owed was lost when its maker
died mid-work and is still owed.** *(49fc603 re-door F-05.)*

**(e) THE SERVED-MODEL MISMATCH RULE.** Q-40's seal is now real: the wire's own
echo is sealed beside the requested id, and a mismatch is written as a FACT
(`model_served_mismatch`) — deliberately **not** a refusal and **not** a
degradation. Whether a served model that differs from the requested one must
degrade the card is his; the router already refuses an unruled pair at build
time. *(D-107.)*

**(f) THE A46 BAND TENSIONS.** His vulnerability rule re-graded blocked
**egress** (a wheelchair user stranded above a stopped lift) down to `urgent`,
while `ub.band.critical.01` — blocked **ingress**, the same person unable to
reach their room — stays pinned `critical`. The milder confinement now
outranks the stricter one. His options: a third re-grade, or an ingress
amendment. The golden case's `elevated` twin diverges the same way. Both count
toward the ratified 824. *(D-103; the A46 seating door's adjudication.)*

**MINE** — all six are his to rule; the build measured and stopped. **⌁** ______

**SOURCE** `fix_plan.md` D-103 · D-104 · D-107 · D-109 · D-110 ·
`evals/records/redoor-wave{1,2,3,4}-2026-08-21.md`.

---

## §4 · STRATUM IV — WORD FORKS

*Decisions about what a sentence says to a person, and who is allowed to say
it. Almost all MINE, by construction — this is the stratum where the build has
the least authority and the most measurement.*

**The one structural fact the crucible must know before reading any sheet:**
in all four returned sheets, **the body text is the pre-sitting draft and was
never updated after the ruling.** His rulings exist **only** in the header
block. Every `⌁` in every body table still reads an unfilled `S / R / ✓`, and
every sheet's closing line still says nothing was decided. **The header is the
ruling; the body is the ask.** Any claim sourced from a body row must be
checked against the header before being called ratified.

---

### F-W01 · `urgency:*` ruled RAW as an axis

**WE CHOSE** rendering `routine` / `elevated` raw, as an axis, cited as a
ruling beside the three deliberately-raw words.

**WE ALMOST CHOSE** the build's drafted sentences (*no clock on it* /
*above routine, under urgent*).

**WHY WE TURNED** his reason, verbatim: **"the two you never drew match the two
you did."**

**MINE** — `A35-RAT 2026-08-14`. **⌁** ______

**And a sub-fork that is OURS:** the seater **MEASURED** that `urgency:elevated`
appears **nowhere** in the locked candidate and `routine` only as ordinary
English — so joining the existing `DELIBERATELY_RAW` set would have cost
either **a CITE THAT IS FALSE** or a guard branched to skip two members. It
built **`RULED_RAW` with its own pin** instead, for a stated reason: *"a
ruling-based exclusion is easier to widen quietly than a drawing-based one."*

**SOURCE** `A35_RATIFICATION.md:7-9` · `fix_plan.md:29-35`.

---

### F-W02 · `notice.approved` → **Notice signed**; `impact.assessed` → **Audience assessed**

**WE CHOSE** the drawing's word over the column's, both times.

**WE ALMOST CHOSE** *approved* (the column's wire word) and *Impact assessed*
("closer to the wire and further from the drawing").

**WHY WE TURNED** his rulings, both taken as drafted.

**MINE** — `A35-RAT 2026-08-14`. **⌁** ______

**SOURCE** `A35_RATIFICATION.md:10-12`, `:277-289`.

---

### F-W03 · Row 17 keeps its over-length: *A human says they reached them*

**WE CHOSE** the long sentence.

**WE ALMOST CHOSE** the build's two-word fallback *Claimed reached*.

**WHY WE TURNED** his reason: **the resolve act records a CLAIM and no wire
proves a knock on a door.**

**MINE.** **⌁** ______

**SOURCE** `A35_RATIFICATION.md:12-14`, `:258-262`.

---

### F-W04 · A43 row 1 — the accountability grammar

**WE CHOSE** his two drawn `signs {name}` forms **untouched**, and the three
acts he never drew unified on `<past-participle> by {name}`
(*closed by · refused by · re-admitted by*). The rule: drawn present-tense
where he drew it, participle-by everywhere he did not.

**WE ALMOST CHOSE** (b) ratifying the shipping mixture (*signs / closes as /
refuses as / re-admitted by*), or (c) ruling only the two panels P-6 named and
forking the grammar.

**WHY WE TURNED** his ruling, as a **class** — all five ceremonies, 21 live
strings (F1's scope settled his way, matching the build's recommendation).

**MINE.** **⌁** ______

**And the sub-fork that is OURS, and worth the crucible's attention:** the
build **struck its own first draft** — one shape for all five — *while
checking its own cite*: *"A 'unify everything' candidate quietly moves two of
your sentences to tidy three of mine."*

**SOURCE** `A43_PANEL_SENTENCES.md:15-19`, `:296-302`, `:479`.

---

### F-W05 · A43 row 6 — the terms clause cut

**WE CHOSE** *"A refusal ends this notice. It can never be signed or sent
afterwards."*

**WE ALMOST CHOSE** ratifying the repetition (*"Nobody is reached"* said
twice, 50px apart) — the build offered it.

**WHY WE TURNED** his reason: **terms carries permanence, the weight-note keeps
the consequence.**

**MINE — the only rewrite in A43.** **⌁** ______

**SOURCE** `A43_PANEL_SENTENCES.md:22-24`, `:342-344`.

---

### F-W06 · A43 F3 — the mono voice speaks the machine's classification

**WE CHOSE** (a): the mono voice speaks **THE MACHINE'S CLASSIFICATION,
whoever worded it.**

**WE ALMOST CHOSE** (b): §3.1 read literally — those four slots owe either the
machine's own token or a Switzer face.

**WHY WE TURNED** his ruling; the practice since R4a, now law. It reaches
forward: A44 rows 1, 2, 12, 14 are **cited under it, not re-asked.**

**MINE.** **⌁** ______

**SOURCE** `A43_PANEL_SENTENCES.md:26-28`, `:457-461` ·
`A44_PANEL_SENTENCES_2.md:45-48`.

---

### F-W07 · A44 row 1 — the Recipient noun stands; the drawn clause stays out

**WE CHOSE** the **live** sentence, and §5.6's register table brought level
carrying **both** sentences.

**WE ALMOST CHOSE** (b) the dropped drawn clause *· the sealed record binds
for everyone* comes back; (c) the drawn noun goes in as-is.

**WHY WE TURNED** his ruling — *"the noun is RIGHT; the register was behind"*
— which the build had **measured and argued for**: the build's sentence is
factually right about what that read withholds, and **the drawn sentence would
be factually WRONG in that slot.**

**MINE (the ruling) / OURS (the measurement that produced it).** **⌁** ______

**SOURCE** `A44_PANEL_SENTENCES_2.md:5-7`, `:344-369`, `:386-397`.

---

### F-W08 · A44 row 2 — ONE HOME, and a rendered word moves

**WE CHOSE** the act card's state leg **asks the lexicon**. Declared
consequence: on a `draft` notice the act-kicker changes
**AWAITING SIGNATURE → DRAFTED, UNSIGNED.**

**WE ALMOST CHOSE** (b) ratifying the hard-coded form plus the rule *"the card
reports the state, the act names the act."*

**WHY WE TURNED** his ruling. **This is the ONE live behaviour change any of
the four sheets authorises** — every other row is behaviour-neutral. A new
test asserts the two kickers EQUAL.

**MINE.** **⌁** ______

**SOURCE** `A44_PANEL_SENTENCES_2.md:7-9`, `:33-34`, `:437-449` ·
`fix_plan.md:436-439`.

---

### F-W09 · A44 row 12 — *Delivery honesty* restored, against the build's own doubt

**WE CHOSE** the drawn word returns: **Delivery honesty.**

**WE ALMOST CHOSE** the short form *Delivery* — and the build gave the honest
counter-argument itself: **"a panel that announces its own honesty is a panel
making a claim about itself."**

**WHY WE TURNED** his ruling; §5.6 leans on that name three times.

**MINE — over the build's own stated doubt.** **⌁** ______

**SOURCE** `A44_PANEL_SENTENCES_2.md:13`, `:493-498` · `fix_plan.md:440-441`.

---

### F-W10 · A44 rows 4+6 — *people in the bound audience*, not *residents*

**WE CHOSE** as built.

**WE ALMOST CHOSE** the drawn word ***residents*** (L393).

**WHY WE TURNED** the build measured it: *"It would then be wrong on any notice
whose audience is staff."* The missing legs are **ADMITTED**; **§11-A28 stays
his.**

**MINE (the ruling) / OURS (the measurement).** **⌁** ______

**SOURCE** `A44_PANEL_SENTENCES_2.md:10-11`, `:474-476`.

---

### F-W11 · The standing instruction: no fiction disclosure, no vendor name

**WE CHOSE** to tell the model **nothing** about the campus being fictional,
and to **name no vendor, model, or version**.

**WE ALMOST CHOSE** disclosing the test campus (the obvious safety move) or
addressing the model by name (the obvious prompt-engineering move).

**WHY WE TURNED**, both stated by the build and ratified by him:
- Fiction disclosure: *"every eval we ever record against these texts would be
  an eval of the wrong behaviour."*
- Vendor name: F-13 is open; a text addressing one vendor **would have to be
  re-ratified** when the routing rows land.

**MINE — ratified as drafted.** **⌁** ______

**SOURCE** `PROMPTS_RATIFICATION.md:6-7`, `:420-430`.

---

### F-W12 · U2's `0.4` stays unspoken

**WE CHOSE** withholding the confidence threshold from the model. The
direction is kept; the number is not.

**WE ALMOST CHOSE** restoring the sentence — the build offered it **verbatim**:
*"If you want the number spoken, say so and I restore the sentence
verbatim."*

**WHY WE TURNED** the old text *"calibrated a model against a line nobody
ratified, and worse, **named the exact threshold at which a model can place
itself to control its own routing.**"*

**MINE.** **⌁** ______

**SOURCE** `PROMPTS_RATIFICATION.md:8`, `:588-594`.

---

### F-W13 · U1 — verdict and decline are different answers

**WE CHOSE** the reversal: `campus_relevant: false` is a **verdict**, not the
"don't know" exit.

**WE ALMOST CHOSE** the 2026-08-14 text: *"If you cannot tell … answer
`campus_relevant: false`."*

**WHY WE TURNED** his ruling — the reversal stands. This is the same principle
as C5-3/F-3: **the model must have a schema-lawful way to say "I don't know"
that is not a false verdict.**

**MINE.** **⌁** ______

**SOURCE** `PROMPTS_RATIFICATION.md:8`, `:520-530` · `fix_plan.md:49-60`.

---

### F-W14 · U5 — a dormant text, honestly hashed

**WE CHOSE** ratifying a full prompt text for a step that is **structurally
skipped** and never called.

**WE ALMOST CHOSE** striking it.

**WHY WE TURNED** striking *"leaves a hash of nothing where the record expects
a prompt."*

**MINE.** **⌁** ______

**SOURCE** `PROMPTS_RATIFICATION.md:9`, `:755-764`.

---

### F-W15 · U8 — free-hand groups, not the ratified facet vocabulary

**WE CHOSE** free-hand `suggested_recipient_groups`.

**WE ALMOST CHOSE** drawing from `spine.taxonomy_vocab`'s ratified 12-value
**facet** vocabulary — which would have made the field machine-checkable.

**WHY WE TURNED** the build refused to draft it that way, with its reason:
*"reading a ratified vocabulary into a field it was not ratified for is exactly
the invention this sheet exists to refuse."* **The facet question stays
open.**

**MINE (ratified as drafted) / the open question is HIS.** **⌁** ______

**SOURCE** `PROMPTS_RATIFICATION.md:9-10`, `:1040-1048`.

---

### F-W16 · P-3 — the abstained-U4 stays NARROW

**WE CHOSE** the narrow reading, seated as a **RULING in the predicate's own
docstring**.

**WE ALMOST CHOSE — and this is one of the ten roads the standing order names
by hand — the WIDE reading: an abstained U4 silences U6.** Its argument at
full strength: if the machine could not classify urgency, it does not know
whether the person is in danger; U6 drafts a clarifying question; and
**C5-6's own ruled law is that a clarifying question is the wrong act for
someone who may be in a stairwell.** Under the wide reading, an unknown
urgency is treated as *possible danger*, which is the direction every other
doubt rule in this system points (`None` means ASK A HUMAN, never *no*).

**WHY WE TURNED** the wide reading *"refuses a drafted question on **every
degraded pass**"* — every provider outage, every budget abstain, every
truncation would silence the one step that talks to the reporter.

**AND THE HOUSE PRECEDENT STILL POINTS THE OTHER WAY, ON THE RECORD, AND IS
STILL HIS:** *"whether an ABSTAINED U4 should read as 'not in danger' (today it
does; the house precedent — `None` means ASK A HUMAN, never *no* — points the
other way)."*

**MINE (P-3) — and the counter-argument is still standing in the ledger,
unretired. Treat this as a live fork, not a closed one.** **⌁** ______

**SOURCE** `PROMPTS_RATIFICATION.md:11-21` (P-3), `:1109-1127` ·
`fix_plan.md` C5-4 · "does; the house precedent — `None` means ASK A HUMAN, never *no*" (STILL HIS) · `fix_plan.md` C5-6 · "clarifying question is the wrong act for someone" · (C5-6's own
golden-case correction).

---

### F-W17 · P-4 — no tenth cause literal minted

**WE CHOSE** the structural-skip pair (`not_dispatched` + `no_recall_producer`)
**RULED SUFFICIENT**, pinned as a ruling rather than as residue.

**WE ALMOST CHOSE** minting a tenth `cause` literal.

**WHY WE TURNED** his ruling — **and this is the one row on the whole prompts
sheet where the build declined to recommend**: *"A WORD ONLY YOU CAN MINT — I
have not drafted one, and this is the one row on this sheet where I am not
recommending, only framing."*

**MINE.** **The structural-skip CAUSE WORD remains named as still-his in the
ledger** (all nine existing causes mean *failed* or *blocked*;
`not_dispatched`+`failure_kind` is the nearest honest pair, not the right
word). **⌁** ______

**SOURCE** `PROMPTS_RATIFICATION.md:11-21` (P-4), `:1133-1153`,
`:1139-1140` · `fix_plan.md:206-208`.

---

### F-W18 · `low_confidence` — no word was minted; a member became reachable

**WE CHOSE** letting the model's parse reach `Abstained.cause =
low_confidence` — a value that **already existed** and that **nothing in the
repo had ever produced**. `contracts.py`'s own law already called `Abstained`
*"a first-class member of every step's output union"* — it was a member only
the RUNNER could reach.

**WE ALMOST CHOSE** minting a new word.

**WHY WE TURNED** the word was already ratified. The unerasable row now says
**"the model declined, with its reason"** where it said *"the model answered
badly."*

**Deliberately ONE word wide, and the exclusion is the interesting half:**
`refusal` is **EXCLUDED** because §5.1a(iii) floors it into the protected
triage lane — **a self-reported refusal would let a report SORT ITSELF AHEAD
OF A GAS LEAK.**

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md:49-60`.

---

### F-W19 · `quarantine.readmitted` minted, into four homes

**WE CHOSE** minting the word into all **three** homes the drift guards hold
set-equal (migration · statespec mirror · ARCHITECTURE §5.7) **and a fourth
nobody had when 0101 was written**: R8's lexicon map is machine-held TOTAL, so
minting **FORCES** an entry — as `null`, since only he may sentence it.

**WE ALMOST CHOSE** leaving the human's re-admission recorded only on the row
(the machine's `report.received` seal names the REPORTER as actor, so
**nothing said an operator chose to put it back**).

**WHY WE TURNED** his ruling (C5-7): *a named human's reversal of the machine's
destruction belongs in the sealed chain, not only on the row.*

**MINE.** **⌁** ______

**SOURCE** `fix_plan.md` C5-7 · "reversal of the machine's destruction belongs in the sealed chain, not only" · `fix_plan.md` C5-7 · "reversal of the machine's destruction belongs in the sealed chain, not only".

---

### F-W20 · Q-27 / Q-34 — two words ratified with honesty bands attached

**WE CHOSE** `delivery.page_fetched` — *"because that is literally all we
know"*: **not `opened`** (a handset or carrier PREFETCH fetches links with no
human present), **not `read`, and never anything with "engagement" in it**.
Payload carries delivery_id, count, first-fetch time — **no user-agent, no IP,
no geo**. And `delivery.release_refused` for a held send whose authorization
moved.

**WE ALMOST CHOSE** riding an existing literal. All eighteen were measured:
`delivery.state_changed` is a lie (nothing moves, and §5.6a's SMS rule forbids
it); the `access.*` family was checked and **REFUSED**, because
`access.member_view` asserts WHO looked and an unauthenticated capability page
**cannot witness an identity**.

**WHY WE TURNED** *"I did not invent one — a fabricated literal is a word the
chain would then vouch for forever."*

**MINE (both ratified) / OURS (the measurement + the refusal).** **⌁** ______

**SOURCE** `fix_plan.md` G-17 · "— a fabricated literal is a word the chain would then vouch" (Q-27) · `fix_plan.md` G-17 · "— a fabricated literal is a word the chain would then vouch"
(Q-34) · `fix_plan.md` G-17 · "a fabricated literal is a word the chain would then vouch for", `fix_plan.md` G-17 · "a fabricated literal is a word the chain would then vouch for" (the rulings).

---

### F-W21 · Q-18 — the resolve track's quiet veto ends

**WE CHOSE** `assign.assigned` + `assign.acknowledged` entering the closed
vocabulary as his literals.

**WE ALMOST CHOSE** riding an existing literal, or pre-committing an answer
into `PROPOSED_LITERALS`.

**WHY WE TURNED** the build **did none of those** and held the gap open with a
witness named
`test_NOTHING_IN_THIS_MODULE_SEALS_ANYTHING_AND_THAT_IS_THE_GAP` — because
until it was ruled, **delay IS a quiet veto, which is the exact thing §5.4 says
it must never become.** He ruled it.

**MINE.** **⌁** ______

**EXECUTED AT M2 (2026-08-27); RECORDED AND RATIFIED 2026-08-28 (Thirteenth Council ruling ②).**
`assign_stale` now carries `assign.stale_escalated` (one literal per
action preserved), and the sentinel this fork left behind FIRED at the M2
landing gate exactly as designed — then was rewritten to DEMAND the
ruling, both directions. **Still open, held loudly by the rewritten
sentinel:** the write-path seal (`assign.assigned` / `assign.acknowledged`
staging) and the ack-clock sweep arm.

**AND BOTH LANDED — R-2 (2026-08-28), riding the M-arc's escalation organ
(correction ratified 2026-08-29, BOOK DELTAS 2).** The write-path seal: both
acts clock AND seal in the same transaction as their CAS — `assign.assigned`
by the dispatcher's name, `assign.acknowledged` as the assignee's own
statement — through the fold. The ack-clock arm: the escalation organ's third
arm, escalating by the row's own `ack_deadline`
(`evals/records/door-r2-the-assignment-lane-2026-08-28.md`: *"F-W21's
write-path half is CLOSED"*). ~~What the rewritten sentinel still holds
armed: the assignment-axis statespec fork — a founder-lane decision, in
research by his order, 2026-08-29~~ — **RULED B the same night (~05:00):
the two literals STAY SUB-MACHINE EVENTS** (fix_plan ⟢THE AXIS RULED —
no ratified guard reads assignment; the one constitutional coupling,
staleness, already blocks every terminal through `stale_pending`; the
sealed chain backfills, so deferral cost nothing). The sentinel stands
as written — the mapping-gap witness, RED in both directions, exactly
the shape the ruling keeps.

**SOURCE** `fix_plan.md:2409-2412` · `fix_plan.md:4417-4429`.

---

### F-W22 · Q-20 — ruled on a false premise, then RE-RULED orthogonal

**WE CHOSE**, finally: the six send classes are the **TOPIC axis, orthogonal**
to the lifecycle six; **both stand**; AC-2 closes against its own lifecycle
six.

**WE ALMOST CHOSE** — and he *did* choose, once, before the correction —
seeding six new classes as the answer to "the six are never enumerated
anywhere."

**WHY WE TURNED — and this is the fork the crucible should study.** The
vocabulary door caught a **P0 in the build's own briefing to the founder**:
the Q-20 docket's own `exchange/*.md` glob never descended into the lane
subdirectories, so I told him AC-2's six were *"never enumerated anywhere"* —
**FALSE.** Both lists existed
(`exchange/sealed-lane/DIRECTED_FLOORS.md:31` and
`exchange/founder-lane/DIRECTED_FLOORS.md:26`). **He ruled on my false
premise; the door refused; I disclosed; he RE-RULED.**

**MINE (both times) — and the record of the false premise is preserved inline,
marked, never edited out.** **⌁** ______

**SOURCE** `fix_plan.md:2354-2375` · `fix_plan.md:5577-5590`.

---

### F-W23 · `spend_ceiling` — a new word, deliberately not a reused one

**WE CHOSE** minting `spend_ceiling` as a **new closed-vocab word**, distinct
from `breaker_open` and `not_dispatched` **BY DESIGN**.

**WE ALMOST CHOSE** reusing one of the two.

**WHY WE TURNED** *"reusing one would be the exact conflation two prior doors
forbade."*

**And the honesty defect inside the same slice, cured:** the seed row's
`ratified_by` claimed *'founder RULED the ceiling $200/mo'* **while the
checklist still asked him to confirm it** — the machine recorded an
endorsement he never gave, and the repo's own `LIKE 'founder%'` audit would
have reported it as real. Cured, and a **RED-first harness assertion now guards
the honesty forever**: the row must read as a SEED and must **NOT** answer the
founder audit. He ratified it later (slate I, 2026-08-08), and the assertion
**inverted** at that landing.

**OURS (the word) → MINE (ratified).** **⌁** ______

**SOURCE** `fix_plan.md:3164-3191` · `fix_plan.md:2594-2597`.

---

### F-W24 · A34 — no word minted for a campus being silenced

**WE CHOSE** to mint **no event word** for the freeze switch. The
`send_freeze_episodes` row is the record.

**WE ALMOST CHOSE** a `freeze.*` literal.

**WHY WE TURNED** the episode row is the record — and the consequence is
**said out loud** rather than hidden: *"a campus being silenced is not in the
chain."*

**OURS (the reading) / MINE (A34 recorded for his hand).** **⌁** ______

**SOURCE** `fix_plan.md:1363-1365`.

---

### F-W25 · Markers, not events: `coverage_gap` and `truncated_at_depth`

**WE CHOSE** carrying them in the `impact.assessed` payload as **markers**.

**WE ALMOST CHOSE** minting literals (the same shape as Q-18's blocker).

**WHY WE TURNED** measured: **no such literals exist in `0002`**, but §5.5
calls them **MARKERS, not events** — *"hitting the depth bound seals a
`truncated_at_depth` marker"* — and a marker in a payload needs no new literal.
**The same blocker twice is one blocker; do not raise a Q-19 for it.**

**OURS.** **⌁** ______

**SOURCE** `fix_plan.md` G-17 · "blocker twice is one blocker; do not raise a Q-19 for it.**".

---

### F-W26 · A45 — the seven candidates, all unratified, and the lock that proves it

**WE CHOSE** shipping the template **machinery** with seven BUILD_AUTHORED
candidates that **cannot become bytes**: `render_body` REFUSES a
BUILD_AUTHORED row — *not warns, refuses* — and `authority` can never be
flipped, because `spine.notice_templates` carries `forbid_release_mutation`
with `ENABLE ALWAYS`. Both refusals **driven**; removing either was applied and
read back RED.

**WE ALMOST CHOSE** shipping the candidates live "until he rules" — which is
what the *console chrome* does under A43/A44's law.

**WHY WE TURNED** A45's law 4 is **stricter than A44's**, deliberately:
**AN UNTOUCHED ROW SENDS NOTHING.** Console chrome keeps rendering while it
waits for him; a member-facing body does not. A shape he has not ruled has
**no lawful sentence**, and a card of that shape is **REFUSED at the draft** —
it gets no notice at all rather than the generic line it gets today.
**So a strike is never free here.**

**OURS (the machinery + the lock) / the words are HIS and are NOT YET RULED.**
**⌁** ______

**SOURCE** `A45_NOTICE_TEMPLATES.md:15-21`, `:37-43`, `:540-560`.

---

### F-W27 · A45's selection key, and the two vocabularies deliberately excluded

**WE CHOSE** `(urgency, harm_correction)` as the selection key — *"It was not
chosen; it was derived"* — giving seven reachable rows.

**WE ALMOST CHOSE** including `safety_adjacent` or `issue_class`.

**WHY WE TURNED**, each with a distinct reason:
- **`safety_adjacent` — excluded as a DELIVERY fact, not a content fact.**
  Q-38's ratified carve-out uses it to decide *"may we reach them"*, never
  *"what do they need to be told"*. The danger axis is already carried by
  `urgency`, whose four bands are **his own ratified words**. Including it
  doubles the sitting 7 → 14 rows with no drawn distinction to justify one
  differing sentence.
- **`issue_class` — excluded as a LIMIT, not a design.** It is not at the
  drafting seam: `walk.py` returns it, `worker.py` drops it,
  `assess_and_draft` never takes it, and **no column or table anywhere in
  0001–0102 carries a card's resolved leaf** (measured). Threading it is
  production surface in four files **plus a leaf→member-facing-noun map, which
  is 37 more of his sentences.** *"This is F-B, and it is the largest single
  thing these candidates cannot say."*

**OURS — and the second exclusion is the biggest named limitation in the
member-facing surface.** **⌁** ______

**SOURCE** `A45_NOTICE_TEMPLATES.md:140-192`, `:163-179`, `:401-410`.

---

## §5 · THE ROADS NOT TAKEN — the standing order's named ten, indexed

D-087 names ten roads by hand. Each is argued at full strength in its own
block; this is the index, so the crucible can go straight to them.

| # | The road not taken | Block | Mark |
|---|---|---|---|
| 1 | The ninth U-step refused (a model's prose before a frightened person) | **F-P09** | MINE |
| 2 | The wide abstained-U4 | **F-W16** | MINE — counter-argument still standing |
| 3 | The sign-predicate mirror that would have narrowed the statespec | **F-A11** | OURS |
| 4 | The class-guard scan, measured and not built | **F-A12** | OURS |
| 5 | The SMS-first channel pivot | **F-P12** | MINE |
| 6 | procrastinate over pgqueuer | **F-A07** | OURS |
| 7 | The per-step seam | **F-A10** | MINE |
| 8 | The template-store ruling | **F-P09** / **F-A29** | MINE |
| 9 | The fold's invention-vs-declaration line | **F-A13** | OURS → MINE (P-5) |
| 10 | 200-only `/healthz` | **F-A14** | OURS → MINE (P-7) |
| 11 | The two-gate deploy reading | **F-A05** | **⌁ UNSURE — unruled** |

---

## §6 · THE ⌁ REVIEW SHEET

### 6.1 Every mark, for one sitting

Marks: **✓** the mark is right · **M** this is MINE · **O** this is OURS ·
**R** re-open the fork.

| ID | Fork, in four words | Claimed | ⌁ |
|---|---|---|---|
| F-P01 | Proof real, not simulated | MINE | |
| F-P02 | Proof log anchored externally | OURS | |
| F-P03 | North star: real campus | MINE | |
| F-P04 | Liability line: per-crossing go | MINE | |
| F-P05 | Safety gate a precondition | MINE | |
| F-P06 | Apology does not override NO | MINE | |
| F-P07 | Q-38's carve-out band | MINE | |
| F-P08 | Q-26 member's withdrawal wins | MINE/OURS | |
| F-P09 | Templates, not a ninth U-step | MINE | |
| F-P10 | Pilot red deferred (vs my rec) | MINE | |
| F-P11 | Campus operates, founder escalates | MINE | |
| F-P12 | SMS-first both directions | MINE | |
| F-P13 | In-house router, no library | MINE/OURS | |
| F-P14 | No token cap; health governs | MINE | |
| F-P15 | The exchange before the build | MINE | |
| F-P16 | Maximal reading, walled writing | MINE | |
| F-P17 | GOV-1 cross-model check (vs my rec) | MINE | |
| F-P18 | F-005 provisional (vs my rec) | MINE | |
| F-P19 | Four console variants refused | MINE | |
| F-P20 | Quiet hours 22:00 (vs my rec) | MINE | |
| F-P21 | Witness = peer under NDA | MINE/OURS | |
| F-P22 | The foreign crucible | MINE | |
| F-A01 | Memory on Postgres | OURS | |
| F-A02 | SDK-thin orchestrator | OURS | |
| F-A03 | Python spine, TS surfaces | OURS | |
| F-A04 | AWS, RDS PG18, OpenTofu | OURS/MINE | |
| F-A05 | **Two-gate deploy reading** | **⌁ UNSURE** | |
| F-A06 | Stdlib state model, not TLA+ | OURS | |
| F-A07 | procrastinate over pgqueuer | OURS | |
| F-A08 | FastAPI, raw psycopg, no ORM | OURS | |
| F-A09 | Console lives in platform web/ | MINE | |
| F-A10 | Per-step prompt seam | MINE | |
| F-A11 | Withdraw's shape, not sign's | OURS | |
| F-A12 | Class-guard scan not built | OURS | |
| F-A13 | Fold: invention vs declaration | OURS→MINE | |
| F-A14 | 200-only /healthz | OURS→MINE | |
| F-A15 | db_reachable:false unmakeable | OURS | |
| F-A16 | IdP replaces only the password | OURS/MINE | |
| F-A17 | Per-card anchor, linked by root | OURS | |
| F-A18 | Whole-tenant chain export | OURS | |
| F-A19 | Incumbent extended, rival dropped | OURS | |
| F-A20 | assignee_ref withheld from owner | OURS | |
| F-A21 | assignment_states rival withdrawn | OURS | |
| F-A22 | **There is no 0064** | OURS | |
| F-A23 | Confession as a full notice-mint | OURS | |
| F-A24 | Fence anchors by identity | OURS | |
| F-A25 | C2 ordering docketed, not built | OURS | |
| F-A26 | Doubt margin includes, records why | MINE/OURS | |
| F-A27 | Restraint at the schema | OURS | |
| F-A28 | Four registries named, not invented | OURS | |
| F-A29 | Content into the signed artifact | MINE | |
| F-A30 | **Body naming a recipient: unruled** | **⌁ UNSURE** | |
| F-M01 | Commit unreachable on RED | OURS | |
| F-M02 | A local suite is not the gate | OURS | |
| F-M03 | Sabotage needs a capable fixture | OURS | |
| F-M04 | Purge bytecode before believing | OURS | |
| F-M05 | The vacuous-witness hunt | OURS | |
| F-M06 | Serialize verification, not files | OURS | |
| F-M07 | **The blind arbiter ruled against me** | OURS | |
| F-M08 | Pilot topology Model A | MINE/OURS | |
| F-M09 | START MANIFEST + growth door | MINE/OURS | |
| F-M10 | No test can bill | OURS | |
| F-M11 | The corpus campaign | MINE/OURS | |
| F-M12 | Structural mode pinned tautological | OURS | |
| F-M13 | The eleventh case refused | OURS | |
| F-M14 | Strongest-class judgment only | MINE | |
| F-M15 | Codex monthly witness office | MINE | |
| F-W01 | urgency:* ruled raw as an axis | MINE | |
| F-W02 | Notice signed / Audience assessed | MINE | |
| F-W03 | Row 17 keeps its length | MINE | |
| F-W04 | The accountability grammar | MINE | |
| F-W05 | A43 row 6, the terms clause cut | MINE | |
| F-W06 | Mono voice = machine's classification | MINE | |
| F-W07 | The Recipient noun stands | MINE/OURS | |
| F-W08 | ONE HOME; a rendered word moves | MINE | |
| F-W09 | Delivery honesty restored | MINE | |
| F-W10 | *bound audience*, not *residents* | MINE/OURS | |
| F-W11 | No fiction disclosure, no vendor | MINE | |
| F-W12 | The 0.4 stays unspoken | MINE | |
| F-W13 | Verdict ≠ decline | MINE | |
| F-W14 | U5 dormant, honestly hashed | MINE | |
| F-W15 | U8 free-hand groups | MINE | |
| F-W16 | **Abstained-U4 stays narrow** | MINE — live | |
| F-W17 | No tenth cause literal | MINE | |
| F-W18 | low_confidence reachable; refusal excluded | OURS | |
| F-W19 | quarantine.readmitted minted | MINE | |
| F-W20 | page_fetched / release_refused | MINE/OURS | |
| F-W21 | Q-18 ends the quiet veto | MINE | |
| F-W22 | Q-20 re-ruled on a corrected premise | MINE | |
| F-W23 | spend_ceiling, a new word | OURS→MINE | |
| F-W24 | No word for a silenced campus | OURS/MINE | |
| F-W25 | Markers, not events | OURS | |
| F-W26 | A45's seven cannot become bytes | OURS | |
| F-W27 | A45's key; two vocabularies excluded | OURS | |

### 6.2 The `⌁ UNSURE` marks — the ones the review pass exists for

Three, and each is a genuine question the record does not settle:

1. **F-A05 · the two-gate deploy reading.** The *reading* is the build's. The
   *ruling* is his and **has not been made**. The runbook says so in those
   words and names the consequence of the stricter reading. **This is the one
   I most want marked.**
2. **F-A30 · whether a notice body may interpolate the recipient** (fork (a)
   vs fork (b)). Not a fork anyone has taken. Named so it is not taken by
   accident on the day he orders a body.
3. **F-P21 · when E16.7's witness vests.** The *class* (senior technical peer
   under NDA) is his, D-048.4. The *trigger* has been read three different
   ways across the record — shadow (F-003), the signing-key ceremony
   (D-048.4), and "the first real member datum" (the two-gate reading). They
   are not the same moment.

Additionally flagged, **not** as UNSURE but as marks the crucible will find
contested in the record itself:

- **F-P10, F-P17, F-P18, F-P20** — four founder rulings **against the build's
  own recommendation**, where the build's argument is still standing in the
  ledger, unretired. Under Book VI §2 these are FORKS, not defects. A finding
  that re-argues them is filed for him, never re-decided.
- **F-W16** — the abstained-U4 counter-argument is *still recorded as
  still-his* in the fix_plan banner (`:206-210`) **after** P-3 ruled. Either
  the banner is stale or the ruling is narrower than it reads. **Worth a
  finding.**

---

## §7 · COUNTS

| Stratum | Forks | MINE | OURS | Mixed | ⌁ UNSURE |
|---|---|---|---|---|---|
| I · Philosophy | 22 | 18 | 1 | 3 | 0 |
| II · Architecture | 30 | 3 | 20 | 5 | 2 |
| III · Machinery | 16 | 3 | 10 | 3 | 0 |
| IV · Word | 27 | 18 | 4 | 5 | 0 |
| **Total** | **95** | **42** | **35** | **16** | **2** |

*(Counted from §6.1's table, block by block, not from recollection —
42 + 35 + 16 + 2 = 95. F-M16 added 2026-08-21: six open forks in one block,
counted as one entry and MINE, because all six are his to rule.)*

*(F-P21 is counted **Mixed** here and additionally listed in §6.2 as an UNSURE
trigger-reading, so §6.2's UNSURE list has three entries against two
UNSURE-marked blocks. That is deliberate and is not an arithmetic error: the
*class* is his and settled; the *trigger* is not.)*

**Four founder rulings against the build's recommendation:** F-P10, F-P17,
F-P18, F-P20.

**Three forks where a delegate or a door corrected the accountable hand and
was right:** F-A11 (the sign-predicate mirror), F-M07 (the blind arbiter),
F-W22 (Q-20's false premise).

**Four forks the build resolved by REFUSING to build something it could
have:** F-A12 (the class-guard scan), F-A25 (the confession ordering),
F-A28 (the four registries), F-W25 (markers, not events). A fifth if you
count F-A22 (there is no 0064), which refused to *correct* something.
