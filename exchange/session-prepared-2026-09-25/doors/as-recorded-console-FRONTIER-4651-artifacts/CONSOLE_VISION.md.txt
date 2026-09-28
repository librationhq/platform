# THE OPERATOR CONSOLE — vision brief for the design loop

*Ruling 9 (card 4, 2026-08-08): the console is where a named human meets
the machine, and its design is yours — visions until "Locked — build it,"
then I build. This brief is the opening hand: the human's jobs, each mapped
to the API half that already exists, and the honesty the surface must
carry. It contains **no code and no visual design** — it is the truth a
professional designer designs against.*

**The bar (your standing law):** *a professional designer intentionally
made this.* And the covenant the pixels must not betray: honest AI · a
named human always in the loop · proof that earns trust · care for the
real person · the machine binds its own power.

---

## THE ONE IDEA

The console is not a dashboard. It is **the place a named human takes
responsibility** — for what gets sent to hundreds of people, for what an
incident's record says forever, for stopping everything when something is
wrong. Every screen should make the human feel the weight they are
holding, and make the right action the easy one. The gravest button and
the gentlest should never wear the same clothes.

---

## THE HUMAN'S JOBS (each maps to a BUILT API half)

### 1 · SEE THE QUEUE — what needs me, and how badly
- *The human does:* scans incoming reports and cards by urgency, sees what
  is waiting for a decision, and picks the next thing to work.
- *Built half:* `GET /api/console/queue` (`console/queue.py::read_queue`)
  — already existence-scoped so an implicated seat is SILENT on rows it
  must not see (a person cannot triage their own accusation).
- *Honesty the design must carry:* the queue shows **presumed** urgency,
  never confirmed truth; a tripwire hit and a model guess look different
  on the card. The standing 911 line is always present, elevated under an
  open breaker.

### 2 · READ THE EVIDENCE — the whole case, minimized
- *The human does:* opens a card and sees everything the machine knows —
  the report, the resolved location, the proof trail — before deciding.
- *Built half:* `GET /api/console/cards/{card_id}/evidence`
  (`read_evidence`) — column-shielded so the reporter's identity never
  reaches a recipient-facing seat.
- *Honesty:* every claim carries its **provenance and its tier** — a
  tier is provenance, never a verdict. An unverified SMS report is shown
  as a low-reliability signal, not hidden and not promoted.

### 3 · DRAFT & APPROVE A NOTICE — put my name on the reach
- *The human does:* reviews the drafted notice + its computed audience,
  edits (edits recorded), and **signs** — their name, their reason, on a
  sealed snapshot of exactly who it reaches.
- *Built half:* `assess_and_draft` → `record_approval` (the §5.6 triad:
  owner · approval · expiry; the signed audience is immutable; the
  blast-radius cap of 150 refuses an over-cap send until a second named
  human — slate F).
- *Honesty:* the human signs a **specific set of people**, shown as a
  count with its basis — never "everyone," never a number the join might
  quietly change. Prepared guidance is never shown as delivered.

### 4 · END A NOTICE — turn it off, honestly
- *The human does:* resolves ("the incident is over"), withdraws a draft,
  rejects a bad one, and lets the clock expire — each with a reason.
- *Built half:* the D6 acts (`notify/lifecycle.py`:
  `resolve_notice` / `withdraw_notice` / `reject_notice`; the sweeper
  `expire_due_notices` enforces the human-set clock). A resolved notice's
  still-held rows end **with** it — never stranded, never sent late.
- *Honesty:* the page a resident sees updates the moment the human acts
  ("This notice has been resolved") — the record never claims a closed
  notice is live.

### 5 · THROW THE KILL SWITCH — stop everything
- *The human does:* freezes all sends (global or per-tenant) when
  something is wrong, and lifts it when it is fixed.
- *Built half:* `spine.send_policy.global_send_freeze` +
  `tenant_send_freeze`, read by the epoch fence on **every** wire move —
  a freeze thrown mid-campaign stops the next person's send, and it
  **outlives a hold** (a freeze at 3 AM still bites the 8 AM release).
- *Honesty / open call:* the switch records *what* and *when* but **not
  who** (Q-25) — the gravest control should carry a named human and a
  reason, which the design should make unmissable. This is the one screen
  where the weight must be most felt.

### 6 · SEE WHAT DIDN'T GO, AND WHY — the refusals
- *The human does:* sees held sends, suppressed rows, and **release
  refusals** (a cap lowered or an approval revoked while a batch waited)
  — so "why didn't the morning batch go out?" always has an answer.
- *Built half:* `delivery.release_refused` (sealed), `endpoint_suppressed`
  rows carry their reason, the epoch check records per-notice refusals.
- *Honesty:* a hold is a fact with a release moment, never a silent drop;
  a suppression names its reason (opted-out, no-endpoint, sibling-
  delivered, notice-resolved). An "unreached" person is a task for a
  named human, never a dashboard number nobody works.

---

## THE THREE VOICES (from the daylight design language)

The demo's PULSE surface established three voices the console should
inherit — the calm institutional voice, the urgent-but-never-panicked
safety voice, and the honest-machine voice that says "presumed," "queued,
not yet processed," "we cannot confirm." The console's hardest design
problem is letting these three coexist on one screen without the safety
voice drowning the calm one or the machine voice reading as evasion.

---

## WHAT THE DESIGN LOOP DECIDES (yours)

- The information architecture: one queue-to-card-to-act flow, or
  separate surfaces for triage / approval / lifecycle?
- How the weight of an over-cap send, a freeze, and a resolve are made to
  *feel* different in the hand.
- How presumed-vs-confirmed is shown so it is never mistaken for a verdict.
- Whether the epoch-refusal / unreached surface is its own screen or a
  rail on every card.
- The console's relationship to the PULSE member app (shared design
  language, distinct audiences).

*When a vision locks, I build it against these exact API halves — every
one already exists and is door-confirmed. No new backend is needed to make
the console real; it is a surface over a spine that is already load-bearing.*
