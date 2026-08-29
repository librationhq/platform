# THE DISPATCHER LANE — built under your ruling, flagged for your read

**The ruling (2026-08-29 council, your REC 1):** *"one lane, both organs
— open escalations' pages and assignments in the Escalations grammar,
the seat's name on every act (acknowledge page · assign · acknowledge
assignment); locked in the same breath."*

What this ends: `paging.acknowledge_page` (the page lane's answering
hand) and `assign/store.py`'s `assign_card`/`acknowledge` (§5.4's
dispatcher and the assignee's own statement) had ZERO production
callers, and the pages ledger rendered nowhere — the machine could page
a human who had no door to answer through, and the canon's dispatcher
had no seat to assign from.

What landed: `packages/spine/console/dispatch_read.py` (the read: every
unacked page STALE FIRST then longest-waiting, every `assigned`
assignment soonest-owed first; `assert_session_tenant` before any row;
NO member data — 0120's content-minimal law holds on the wire),
`packages/spine/api/console_api.py` (the gated `GET /dispatch` + three
acting routes on the R4a mold: `require_operator`, forbidden-extras
bodies, the store's own sentence on every refusal, the flat-miss family
extended by the page's and the assignment's own sentences),
`web/src/console/Dispatch.tsx` (the surface, in the Escalations grammar
— `.card.esccard` ground, the 900ms hold ceremony on all three acts,
amber admission never the calm, loading is nothing, the calm only on a
wholly-successful empty read), mounted fourth in `ConsoleShell.tsx`;
witnesses: `Dispatch.test.tsx` ~~(22)~~ and `test_console_dispatch.py`
~~(13)~~ (the door cycle grew them: the withheld-atom, the 403 guard, and
the ratified-default witnesses) — **24 web · 20 py since the assign-forks
arc (your 4AM council rulings, 2026-08-29, executed the same night; the
withheld-atom witness became the on-behalf-ceremony witness).**

## ⚑ The machine's chrome words, staged for your hand

Every human-readable sentence and label on this screen is
build-authored (the §11-A42 pattern — flagged, never smuggled; the lane
is outside the four ruled panel surfaces, so tooth 4 does not sweep it
and this list is its whole register). Wire words — `subject_kind`,
channel, refs, ids — render raw in the mono machine voice and are not
listed; `pages.subject_kind` is in none of the lexicon's swept
registries (checked against `test_console_lexicon.py`'s REGISTRIES), so
no map entry is owed.

- the section's screen-reader name: **"Dispatch — pages and
  assignments"**
- (door-1 cure batch, 2026-08-29) the withheld-ack atom: **"An
  acknowledgment is the assignee's own act. This assignment belongs to
  {assignee}."** · its self-ack wmeta: **"your own statement, sealed in
  your name - the guard admits only the assignee's seat"** · the API's
  403 sentence: **"an acknowledgment is the assignee's own act — this
  assignment belongs to another seat"**
- the calm (both lists empty, successful read only): **"Nothing waits
  on this lane — every page answered, every assignment acknowledged."**
- the amber LEAD: **"the dispatch lane could not be read"**
- the 401 sentence: **"no operator is signed in — pages and assignments
  answer only to a witnessed seat"**
- the wrong-shape/falsy-200 admission: **"the read answered with no
  record"** · the read-fail fallback: **"the read failed (N)"**
- group headers (counts carry their basis, DON'T 5): **"N page(s)
  unanswered · a named answer is owed"** · **"N assigned · awaiting
  acknowledgment"** · **"assign a case"**
- page kickers: **"unanswered"** · **"stale — its ack clock ran out ·
  unanswered"** (loud is gated on the sweep's own `stale_sealed_at`
  mark, never a client clock)
- assignment kicker: **"assigned · unacknowledged"**
- meta words: **"card"** · **"sent"** · **"assigned"** · **"ack due"** ·
  **"ack overdue"** (the deadline's state as a word, never a wall clock)
- the unsigned atoms (the A43 noseat class shape — your drawn lead
  clause, then one imperative): **"Sign in to acknowledge this page."**
  · **"Sign in to acknowledge this assignment."** · **"Sign in to
  assign a case."**
- hold labels: **"Hold to acknowledge the page"** · **"Hold to
  acknowledge the assignment"** · **"Hold to assign the case"**
- accountability smalls (Round 1's `<past-participle> by {name}` class):
  **"acknowledged by {name} · sealed"** (×2) · **"assigned by {name} ·
  sealed"**
- weight-notes + wmetas: **"The page stops waiting."** / *"an answer by
  name — never the breach beneath it closed"* · **"The work clock
  starts."** / ~~*"sealed as the assignee's own statement — the row's
  seat, the store's law"*~~ (superseded by the guard's wmeta in the
  door-1 cure batch, listed above) · **"One card lands on a named seat."** / *"an
  assignment recorded — never the work begun"* (each pairs with the
  drawn **"The hold is the weight."**)
- form labels: **"The card to assign, by its id"** · **"The seat that
  takes it"** · **"Minutes allowed to acknowledge"**
- act-refusal fallbacks (reached only when a response carries no
  `detail`): **"the acknowledgment was refused (N)"** (×2) · **"the
  assignment was refused (N)"**
- API-side sentences of mine (the server's own voice, beside the
  stores'): the two new flat misses — **"no page is readable for that
  id from this seat …"** · **"no assignment is readable for that id
  from this seat …"** (the family's exact shape) — and the malformed
  assignee-ref 422 (**"an assignee ref is a machine-facing seat name —
  printable ASCII, no spaces, at most 64 characters …"**).

### The assign-forks additions (2026-08-29, the 4AM-council arc — new chrome, same flagged register)

- the on-behalf lead clause (the retired withheld atom's surviving
  sentence): **"An acknowledgment is the assignee's own act — and
  {assignee} is not at this seat."**
- the on-behalf reason well: **"Why you are closing this for
  {assignee}, in your words"** · hold: **"Hold to close on their
  behalf"** · small: **"closed on behalf by {name} · reason required ·
  sealed"** · weight-note: **"The ack closes on their behalf."** /
  wmeta: *"your own act, sealed in your name, for the absent assignee —
  never dressed as their statement"* · fallback: **"the close was
  refused (N)"**
- the reassign wells: **"The seat that takes it now"** · **"Minutes
  allowed to acknowledge"** (the assign form's own label, reused) ·
  **"Why this passes to another seat, in your words"** · hold: **"Hold
  to reassign"** · small: **"reassigned by {name} · reason required ·
  sealed"** · weight-note: **"The assignment passes to a new seat."** /
  wmeta: *"the old assignment closes in your name, with your reason —
  the new seat's clock starts fresh"* · fallback: **"the reassignment
  was refused (N)"**
- API-side sentences of mine, this arc: the two invisible-reason 422s
  (**"a reassignment carries its typed reason …"** · **"closing an ack
  on a colleague's behalf carries its reason …"**). The 409 refusals on
  these routes are the STORE's own sentences (the locked-room pair, the
  acknowledged-refusal, the missing-ack pair), surfaced whole.
- unsigned atoms: unchanged at three — a signed-out browser sees the
  ack's atom per row and NO reassign block at all (the gate's truth
  said once per row, never a teased second act).

## The disclosures

- **⚑ ANSWERED IN PART at the 4AM council: the SELF-ack ceremonies
  carry no reason well (the stores' law, unchanged) — but the council's
  TWO NEW ACTS (reassign · acknowledge-on-behalf) DO carry typed
  reasons, registered above.** The original flag, kept:
  **The ack ceremonies carry NO reason well — the stores' own law,
  not an omission.** `acknowledge_page` takes no reason (an ack is an
  answer, not an account) and `assign/store.py::acknowledge` takes
  neither a reason nor a `by`. The hold is the deliberation; the body
  posts empty and the server forbids more. If you want a reasoned ack,
  it is a store change first — say the word.
- **⚑ Whose name the assignment ack seals — GUARDED, and the guard is
  why every sentence is now true** (door 1's finding 3, cured before
  landing). The store's law stands: the seal's statement-maker is the
  ASSIGNEE on the row (no `acknowledged_by` column — "a second
  person-column would have to enter the restraint's set"). The first
  cut let ANY witnessed seat drive it — which would mint a human's own
  statement from someone else's cookie, a fabricated actor in the
  sealed chain — so the route now REFUSES (403, the law named) unless
  the session's handle IS the row's assignee, and the surface withholds
  the ceremony from every other seat rather than teasing it. With the
  guard, the seal's name, "acknowledged by {seat}", and your lock's
  "the seat's name on every act" are one true name. THE RECORDED FORK
  (Q-18-class, yours): on-behalf acknowledgment — a dispatcher closing
  an ack for an absent assignee — would need your word AND a schema act
  (the by-column entering the restraint's set); until then self-ack is
  the only lawful path, said everywhere it shows.
  **⚑→ RULED-EXECUTED (the 4AM council, 2026-08-29 — the whose-name
  fork and its on-behalf fork, both).** Your word came and the schema
  act is 0122: `acknowledged_by` entered the restraint's set exactly as
  the store's sentence anticipated (it joins `RESTRAINED` in
  test_assignment.py; the plain self-ack now records the assignee as
  its own closer, seal unchanged), and the ON-BEHALF CLOSE is built as
  its own act — `POST …/acknowledge-on-behalf`, store
  `acknowledge_on_behalf`, the ratified word
  **assign.acknowledged_on_behalf** sealing the DISPATCHER's own act
  {for: the absent assignee, by: the dispatcher, reason: typed} — never
  dressed as the assignee's statement. The plain-ack 403 guard STAYS;
  the other seat now has a lawful door instead of a wall. The surface's
  withheld atom retired into the on-behalf ceremony (its load-bearing
  sentence kept as the lead clause).
- **⚑ One disclosed corner of the on-behalf act (door 1's note):**
  the route does not forbid the assignee's OWN seat driving it — a
  self-drive seals truthfully (you, for you, in your name, with your
  reason) and no unruled guard was invented; if you want on-behalf
  reserved to OTHER seats only, it is one clause on your word.
- **⚑ A MISTYPED assignee ref is a locked room (door 2's note, yours
  at the sweep):** `assignee_ref` is free text — shape-checked, never
  checked against the operators table — the ack guard compares exactly,
  and §5.4 has no reassignment edge. So a typo'd seat ref yields an
  assignment NO seat can ever acknowledge: 403 for everyone, nagged
  forever by the escalation arm, no lawful exit short of the on-behalf
  fork's schema act. The cures on offer when you rule: validate the ref
  against the operators table at assign time, or open the reassignment
  edge — both yours.
  **⚑→ RULED-EXECUTED (the 4AM council, 2026-08-29 — "ALL THREE": you
  took BOTH cures).** VALIDATE-AT-ASSIGN: the store refuses any
  assignee (assign AND reassign target) that is not a real
  `spine.operators` row — absent refuses with the locked-room sentence,
  a DEPARTED seat (0092: disabled, never deleted) refuses with its own,
  because a seat that cannot sign in is the same room. AND THE
  REASSIGNMENT EDGE: `reassign` closes the old row (`'reassigned'`,
  0122's terminal; **assign.reassigned** {from, to, by, reason} sealed
  in the redirecting human's name) and mints the new assignment with
  its own `assign.assigned`, one transaction; an ACKNOWLEDGED
  assignment refuses (someone is working — taking work off them is a
  different decision, unruled, said in the refusal itself). One-per-card
  became ONE OPEN PER CARD (0115's open-unique pattern).
- **⚑ Assign v1 takes a PASTED card id** — the ids come from Storm's
  rows and the case-room, which render them; a picker is a future
  slice.
- **⚑ The assign form seals no reason** — §5.4's record is the
  assignment's own facts (who, by whom, until when); a reasoned
  assignment is a vocabulary/store question, yours.
- **⚑ The ack clock's DEFAULT is your ratified number** (door 1's
  finding 1 — the first cut mis-said this). Seed #12 — "assignment ack
  deadline: 30 min urgent / 4 h routine" — is YOUR ratified pair for
  exactly this act (D-048, 2026-07-28; 0115 names it verbatim when its
  clocks borrow it). The form now DEFAULTS to 30 and stays editable as
  the campus-SLA override (bounded 1 minute–1 year; the schema's
  real-world-clock CHECK the outer wall). AND THE DEEPER FORK, said
  whole: the store's standing sentence expected `ack_deadline` to carry
  the value `route.resolved` SEALED — this lane types a clock at the
  edge instead, so the routed seal and the assignment deadline are two
  numbers for this caller. Sealed-vs-typed is yours at the sweep; the
  store's docstring now names both callers truthfully.
- **⚑ Where the lane stands in the shell:** FOURTH, below Storm — the
  two person/record cards outrank everything, the storm is what the
  seat does next, and this lane is how the seat answers and hands out
  that work. An ordering question, flagged like Storm's own, not ruled.
- **The GET is gated with no member data on it** — a deliberate step
  past R3's letter (which gated the person-naming read): this lane's
  read exists to put three gated acts under a hand, and a signed-out
  browser offered a queue of buttons it cannot press is DON'T 11 one
  layer up. The route's docstring carries the argument; unwinding it is
  one `Depends` if you rule the read open.
- **The api module's route count was ONE BEHIND when this lane
  re-measured it** — `handoff-confirmed` had landed unlisted;
  corrected in the same docstring, dated, beside the new three
  (fourteen → eighteen, measured). (Re-measured again by the
  assign-forks arc: eighteen → TWENTY, the two new acts listed.)
- **⚑ NEW — an assignment on a terminal'd card has no honest end until
  the VOID half of the exit fork.** Measured this arc: assign a live
  card, then terminal it (e.g. not-campus) — the row is stuck
  `assigned` forever: the ack refuses (the store's terminal guard), the
  escalation arm never sweeps it (its WHERE excludes terminal bases),
  and the reassign edge this arc built refuses it too (the same guard —
  the transfer half cannot hand a closed card's work to anyone). CURED
  for the lane: `dispatch_read` now JOINs cards and excludes the arm's
  exact terminal list, so the orphan stops rendering as answerable work
  — but the ROW still stands in the table with no lawful end. The
  transfer half of the exit fork is built (`reassign`); **VOID is your
  next vocabulary word** — an `assign.voided`-class closure for work a
  card's own closing orphaned. Yours.
