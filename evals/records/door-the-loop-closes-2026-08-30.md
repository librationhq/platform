# DOOR RECORD — THE LAST MILE, ARC 1: THE LOOP CLOSES (2026-08-30, CONFIRM with fifteen findings)

**The artifact:** the founder's Fifteenth Council ruling ① — *"close the loop
before you deploy it"* — executed. Thirteen files. The finding it cures, in
`console_api.py`'s own words: *"No emergency card in this platform's history has
ever reached a terminal."*

**The discipline:** maker ≠ checker. A fresh door at maximum reasoning drove the
loop end to end on its OWN throwaway DB with its OWN script and tenant — not the
maker's tests — reproduced the vacuity, attacked the new writer eight ways
concurrently, and re-derived every count by running the before-tree rather than
estimating.

---

## THE VERDICT: **CONFIRM**

*The loop closes. I drove it end to end myself… Every count is right (10 for
10). Every strip test I reproduced reds. Every bad discharge I could write
refuses. But there are findings, and one of them is a live false-record path the
arc's own prose claims to have closed.*

### THE DRIVE THAT MATTERS — the loop closes (door's own output)

```
card: triage_review / contact_attempted / stale=True
HOLDS READ: 200  overlay=contact_attempted, unserved=[0], in_flight=[notice_active], open_tasks=[1]
not-campus with all four up          -> 409  "…overlay_blocks_terminals…"
HOLD 1 /handoff-confirmed            -> 200  overlay=handoff_confirmed
not-campus after hold 1 only         -> 409  "…carries an OPEN escalation…"
HOLD 3 /notices/{id}/resolve         -> 200  state=notice_resolved
        audience row after resolve   -> ('served', None, None)
HOLD 4 /stale/{id}/resolve           -> 200  stale_pending=False
HOLDS READ: unserved=[] in_flight=[] open_tasks=[] overlay=handoff_confirmed
THE TERMINAL /not-campus             -> 200
CARD FINAL: ('closed_not_campus', 'handoff_confirmed', False)
CHAIN: redirect.handoff_confirmed / human / door-prosecutor
       notice.resolved              / human / door-prosecutor
       report.dispositioned         / human / door-prosecutor
QUARANTINE: EMPTY (clean)
```

---

## FINDINGS

**F1 · HIGH — THE DISCHARGE STILL SEALS A FALSE RECORD OVER A LIVE, DISPATCHED NOTICE.** `protect.py`'s CAS anchors on `status = 'unserved'`. The SERVED half only fires on `_SERVES = {notice_resolved, expired}` — so during the entire live window (`notice_active`, dispatched, people receiving it) the row is still `'unserved'` and the CAS admits it. Driven: `DISCHARGE over a LIVE, DISPATCHED notice -> 200`, row `('discharged','we never told them','door-prosecutor')`, notice still `['notice_active']`. `ARCHITECTURE.md` §5.9's G-1 draws exactly this distinction and the store does not: *"a DISPATCHED audience receives a `corrected` final update…; an UN-SERVED audience is discharged only by the ratifying human's per-audience seal."* `status='unserved'` conflates "never told" with "a notice is live to them right now." **The seal is permanent and immutable.** Cure: one `NOT EXISTS` predicate over `NOTICE_IN_FLIGHT` in the CAS, refusing in the store's own voice.

**F2 · HIGH — `'people are reading this notice now'` IS FALSE.** The read knows `spine.notices.state = 'notice_active'` — a dispatch-machinery row state, not that one person opened it. `holds.py`'s own header forbids exactly this: *"an audience is a SLOT and a notice is a DRAFT: the people behind them live in `delivery_projections`, which this read never touches."* Honest replacement: `this notice's dispatch is live`.

**F3 · HIGH — THE SAME SCREEN CONTRADICTS ITSELF ABOUT THE SAME PEOPLE, AND THE WRONG BUTTON IS ADJACENT.** `' · this campus has not told these people and has not said why not'` renders four inches from `'people are reading this notice now'`. That is the *normal* mid-incident card — an `unserved` audience with a `notice_active` notice on the same slot — and it is the maker's own default fixture, green in CI. At 2 AM the operator who believes "we never told them" reaches for the adjacent `Hold to discharge the obligation` (*"This campus stops owing these people a notice"*) — which lands, per F1. **The correct act is `Hold to resolve the notice`, which clears both holds via `_serve`.** The surface points at the wrong one of two adjacent ceremonies and the store does not catch it.

**F4 · HIGH (founder's eye) — A HAND'S DEFERRAL RETIRED ON A FALSE GROUND.** `lifecycle.py`'s new header: *"Both halves of that deferral were false when it was tested. It IS read: `obligations_met` is one of the four clauses."* Ground truth: **one half was false.** `obligations_met` reads `CardState.audiences`, an in-memory axis **no production path ever hydrates** (`apply.py`, `ratify.py`, `walk.py` all construct `CardState(base=…)` with `audiences` defaulting to `()`; `all(...)` over empty is `True`). The clause is vacuous — as three other files already say in their own prose. So *"nothing reads it today"* was TRUE of the database column. **The maker had a true argument available — this arc's own `holds.py` gives the column its first reader — and used a false one instead.** The immutability half was correctly retired. *Retiring a prior hand's caution on a false ground is worse than the caution.*

**F5 · MEDIUM-HIGH — `'this row clears when the member surface records the attempt'` IS FALSE.** `OVERLAY_LIVE = {engaged, contact_attempted}`. When the member surface records the attempt, `engaged → contact_attempted` — still live. The row does not clear; it grows a button. An operator reading this concludes there is nothing to do and leaves — **the exact abandonment this lane was built to end.** Replacement: *"…this row will offer its act once the member surface records the attempt."*

**F6 · MEDIUM — THE VERDICT `holds.py` REFUSED TO COMPUTE WAS COMPUTED ONE DIRECTORY OVER.** The header says *"IT ANSWERS FACTS, NEVER A VERDICT… no `blocked` boolean here and there deliberately is not one."* `Holds.tsx` then writes it term-for-term in *"TypeScript, where no sentinel reaches it."* Mitigated: the content is server-derived. Not mitigated: the arity — a fifth clause reaches nothing, and the sentence it gates is an absolute. (The door checked and REJECTED the sharper version: X-11's proof export is prose on `TERMINALS`, not a clause of the gate's body.)

**F7 · MEDIUM (process) — THE ⚑ PROMISE POINTS AT A DOCUMENT THAT DOES NOT EXIST.** *"the arc report lists every one of them for his hand"* — but the Storm/quarantine/dispatch precedent landed on repo SHEETS. A repo-wide grep for the new strings returns `Holds.tsx` and nothing else. **That sheet is exactly where F2, F3 and F5 would have been caught before shipping.**

**F8 · MEDIUM — "the five terminal-committing actions" — THERE ARE SIX.** `reterminalize` was missed; it carries the terminal gate **inlined** rather than calling `terminals_unblocked`, which is how it slipped a text census. It has no caller, so the conclusion survives; the count does not.

**F9 · LOW-MEDIUM — `resolved` "unreachable BY CONSTRUCTION (0003)" MIS-ATTRIBUTES THE MECHANISM.** The CHECK makes it *conditionally* reachable. What makes it unreachable is that **no production writer ever advances `cards.resolve` or `cards.protect`**, plus `commit_action` recomputing both from a default `CardState`. The CHECK is the third line of defence.

**F10 · LOW-MEDIUM — `'the card clears only when its last open clock closes'` LEAKS A PROMISE** the header disclaims (*"IT REPORTS, IT DOES NOT PROMISE"*). Strictly a necessary condition; at 2 AM it reads as sufficient.

**F11 · LOW — "no trigger … anywhere in 0003–0123" IS OVERSTATED.** True as *no user-defined trigger, no immutability law, no INSERT-only rule* (live schema: `AUD TRIGGERS: []`, `AUD RULES: []`, two CHECKs) — but `0047`'s deliberately table-agnostic `spine.harden_graph_ri()` DOES reach `spine.audiences`. Conclusion safe; the claim overreaches via the generic-mechanism class this corpus warns about.

**F12 · LOW — "no writer of any kind" — there is one, and it is a negative witness.** `db/apply_harness.py` INSERTs `status='discharged'` with `expect_fail=True, named="discharge_is_sealed"`. Say **"no successful writer"** and the claim is airtight.

**F13 · LOW — A THIRTEENTH FILE WAS TOUCHED AND NOT DECLARED.** `test_full_loop_rehearsal.py` (+17). Content honest and arithmetic correct — but a maker who declares 12 touched 13.

**F14 · LOW (shared with a prior arc) — THE ACTING-PANEL GUARD'S HAND-LIST DID NOT GROW.** `test_reason_visible.py` hand-lists four surfaces; `Holds.tsx` POSTs and is an acting panel, so is `Dispatch.tsx`. Behaviourally covered (the ZWSP witness bites); the structural class-pin does not reach it. Same for `test_console_design.py::ACT_CLOCK_SITES`, whose own comment says *"If a lawful new act arrives, raise its floor in the same commit."*

**F15 · INFO — `discharge_is_sealed` IS ONE-DIRECTIONAL.** It permits a reason/by on an `unserved` row, and permits `discharged → served`. No writer does either today; the `AND a.status = 'unserved'` predicate in `_end_notice` is the ONLY thing sealing a discharge against downgrade, and it is app-level, not law. Strip 3 proved that predicate load-bearing.

---

## VERIFIED TRUE — the door's own drives

**The map correction.** `spine.audiences.status` had **no successful writer** at `79f5665`. `fold.py`'s docket carried *"has NO PRODUCER anywhere"* verbatim (line-wrapped, which is why a naive grep misses it). `_SERVES` matches §5.9's SERVED definition exactly. The deferral's *risk* was genuinely unfounded (see F4/F11 for what the prose overclaimed).

**`discharge_audience`.** CAS from `unserved` only ✓. All three columns in one statement ✓ — **load-bearing**: a two-statement write trips `discharge_is_sealed` (`CheckViolation`, row unchanged). Seal shape = §5.9's three fields exactly; `_actor` lifted to envelope columns; fold clean. Actor from SESSION only ✓ (`extra="forbid"` → 422). **Every bad discharge refuses:** blank/whitespace/ZWSP/ZWJ/BOM/U+3000 reasons → 422 · newline or 2001 chars → 422 · body naming `ratified_by`/`actor_ref`/`audience_ref` → 422 · nonexistent slot, idx −1, absent card, **cross-campus card** → 404 flat, identical detail, rival row untouched · already-served → 409 · second discharge → 409 · **8 barrier-synced concurrent threads → exactly 1 success, exactly 1 staged seal** · a reason with an embedded ZWSP → 200, stored byte-for-byte.

**The vacuity, reproduced, per hold:** `overlay ONLY → 409` · `engaged ONLY → 409` · `unserved audience ONLY → 200 LET PAST` · `audience + live notice → 200 LET PAST` · `open stale task ONLY → 409`. **The pin genuinely bites:** the door wrote a probe `0124` adding I1/I5 as a deferred constraint trigger and the pin reds with `RaiseException: I1: a terminal over an unserved audience`. A future migration cannot add those CHECKs silently.

**The `resolved` fork.** All fifteen declared, all fifteen with zero production callers — and **stronger than claimed: eleven are structurally uncommittable** through `commit_action` from any base. `early_not_campus`'s guard excludes `active`; the only base-moving acts from `active` are `late_not_campus` and `merge`, neither with a caller. **The claim holds.** Nothing built on the resolve/protect axes.

**Strip tests — four reproduced, all red correctly.** `_actor` dropped → the AST census reds · `ready` gates on `.length` → the ZWSP witness reds 21/22 · the `unserved` guard dropped from `_end_notice` → `'served' != 'discharged'` · the CAS's `unserved` dropped → `200 != 409`.

**Counts — ten for ten.** `12/31 → 10/34` (two independent discriminators agree) · `22 POST / 10 GET` · `226 (9 files) → 248 (10 files)`, measured by RUNNING the before-tree · `tsc -b` 0 · `apply_harness` GREEN, 123 migrations · `test_console_holds` 17/17 · `Holds.test.tsx` 22 · **no migration**, `db/` clean · `check_pins` exit 0, all 5 ✓ · corpus/eval lane **zero contamination**. *Note: items 1, 3 and 7 all break under naive counting (JSX block comments, `it.each` expansion) — a one-line grep yields wrong figures and a false inflation conclusion.*

---

## NOTES FOR THE FOUNDER

**Does this arc make the vacuity load-bearing in a new way? YES — the thing the door most wants in front of him.** Before this arc `spine.audiences.status` was write-dead *and* read-dead; the missing I1 constraint cost nothing because nothing could be recorded against the column. This arc gives it a **button** that writes a permanent, immutable, human-named seal into an append-only chain, on a surface whose own sentences (F2, F3) point a tired operator at the wrong ceremony, in a state the store does not refuse (F1). **The vacuity's price went from zero to a false permanent record that a campus ruled people need not be told, while a live notice was standing.** Keeping "two of these four are advisory" off the screen is well-argued and the door would keep it — *but that decision only holds if the sentences beside the button are true, and four of them are not.*

**Does the arc move the loop, or only the triage stage? Only the triage stage — and it says so honestly in its own test file and surface header.** The finding it cures was real and is now cured: an emergency card can reach a terminal, driven. But `early_not_campus` does not fire from `active`, and the two acts that do have no callers. A card that reaches `active` still has no exit.

**On the deviations:** of the four named, the door would have refused **none outright** — but would have refused the *prose* on (3). Accept the act, refuse the sentence. `audience_ref` as slot index: *"durable enough, correctly ⚑'d."* Cutting `base` from the read: *"the best call in the set — a field nothing renders is a claim waiting to be made up."*

**The door's closing judgment, quoted:** *"The craft is genuinely strong — the ceremony, the design discipline (zero raw colour, zero inline style, zero new token, two lines of CSS), the flat 404s held equal, the unset-tenant refusal, the barrier-proof CAS, the clean fold. What is weakest is the PROSE: this arc's headers make four confident claims that do not survive measurement, and its screen makes four statements about people that the system cannot know. In a codebase whose whole discipline is 'a number is measured or it is remembered', that is the finding."*

---

## DISPOSITION (the orchestrator's)

**F1 holds the arc.** A permanent false seal reachable by a tired operator, on a
surface whose adjacent sentences steer them into it, is precisely the harm this
platform exists to refuse — and this arc created the path by giving a dead
column a button. Cured before landing, together with F2/F3/F5/F10's four false
sentences and F4's false ground.

**F7 is adopted as a standing lesson, not just a cure.** The ~40 new sentences
owe a sheet beside `SENTENCES_FOR_RATIFICATION_2026-08-29.md`. The door is
right that the sheet is where F2, F3 and F5 would have been caught before
shipping — the ratification discipline is not ceremony, it is the review that
reads sentences as a human at 2 AM would.

The remaining count and attribution corrections (F8, F9, F11, F12, F13) and the
two structural class-pins (F14) travel in the same cure round.
