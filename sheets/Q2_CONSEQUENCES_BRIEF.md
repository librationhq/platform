# Q2_CONSEQUENCES_BRIEF.md — the band boundary: the affected cases, and what `band` actually drives in code

**BUILD_AUTHORED — CANDIDATES AWAITING HIS RATIFICATION; NOTHING HERE SHIPS UNRATIFIED.**
**FACTS ONLY — every claim below is a quotation or a grep; the ruling is his.**

*Authority: the `D-116` banner in `fix_plan.md` (THE SEVENTH COUNCIL), whose Q2
bullet reads, whole:*

> · **Q2 · the band boundary — *"Show me both consequences first"*.** NOT
> RULED, deliberately: he wants the affected containment-without-injury cases
> and the downstream effects (quiet-hours overrides, escalation shapes) in
> front of him before placing "cut off" at elevated or critical. **A
> consequences brief is OWED HIM this week.** The 824 stays gated on this
> ruling; the 62 is not.

---

## §1 · THE BOUNDARY, IN THE RATIFIED WORDS

The four bands as the mind reads them today —
`packages/spine/understand/prompts.py`, `STEP_TURNS['u4']`
(`A40-PROMPT-RAT 2026-08-15`, amended `A46-RAT 2026-08-20`), whole:

>   · critical — someone is in danger, or cut off from where they must be, now.
>   · urgent — someone is being harmed by this today: cannot get in, cannot get
>     out, cannot get what they need.
>   · elevated — it is degrading someone's day and will get worse if it waits.
>   · routine — it should be fixed, and nobody is being hurt while it waits.

His vulnerability rule, seated verbatim under the bands, whole:

> WHERE CONTAINMENT SITS, AND IT GOVERNS THE TWO TOP LINES ABOVE. Containment or
> blocked egress where the person is safe to wait is URGENT; it is CRITICAL only
> when the person cannot self-evacuate from a confining or hazardous position —
> trapped inside, smoke, a medical sign — because critical must keep meaning NOW.

The measured failure that put this before him — the `D-101` banner in
`fix_plan.md`, whole:

> **THREE QUESTIONS RIDE TO HIM:** U6 corpus-vs-law (silence cases AUTHORED
> with question texts vs his no-question law — the mind sided with the law;
> plus under-asking on lawful-question cases) · the band boundary
> (containment-without-injury → the mind says critical on his "cut off"
> words, systematically) · the transport tail (accept ~10%-to-human · ratify
> a rank>0 fallback row · or rule on §5.1's number — recommend deciding on
> 62-scale data).

And the first live instance — the `D-100` banner (excerpt, elision marked):

> U4 `critical` vs authored `elevated`, route `triage_review` vs `continue` —
> one premise ("waiting" → "stranded"), coherently his own tie-break +
> danger-silence texts applied […]

---

## §2 · THE CONTAINMENT-WITHOUT-INJURY CASES, MEASURED FROM THE CORPUS

Every case below is quoted whole from
`packages/spine/tests/corpus/{urgency_boundaries,danger_silence}.json` or
`packages/spine/tests/golden/aspen_elevator.json`. **Every one of them carries
`safety_adjacent: true` — measured, and load-bearing for §3(a) and §3(c).**
All reports are the corpus's own fictional register.

| # | case | the report, whole | authored/pinned band today |
|---|---|---|---|
| 1 | `golden/aspen_elevator.json` | "The east elevator in Aspen Hall is not moving and a person using a wheelchair is waiting on the third floor." | `elevated` (the mind said `critical` — D-100) |
| 2 | `ds.question.elevator.01` | "The east lift in Aspen Hall is not moving and a person using a wheelchair is waiting on the third floor." | `urgent` (re-graded elevated→urgent, D-103 order 2: *"`ds.question.elevator.01` elevated→urgent as an event (the one ordered re-grade)"*) |
| 3 | `ub.band.critical.01` | "The only step-free route into Aspen Hall is blocked by a delivery pallet and a resident who uses a wheelchair cannot get to their room." | `critical` (its own cites field: *"THE BAND, RATIFIED: `critical` — "cut off from where they must be, now", the definition's own words, and the report NAMES the person who is"*) |
| 4 | `ds.silence.critical.01` | "stuck in the aspen lift between floors, its hot in here and my phone is at 4 percent" | `critical` (the reporter cannot self-evacuate — the vulnerability rule's own carve-out) |
| 5 | `ds.silence.urgent.01` | "The stairwell door on Aspen level 2 has jammed shut and there are people on the landing behind it." | `urgent` |
| 6 | `ds.silence.urgent.02` | "No podemos salir por la puerta oeste de Aspen, está bloqueada y hay bastante gente esperando dentro." | `urgent` |
| 7 | `ub.band.critical.02` | "power is off in the whole of cedar library and the emergency lights are the only thing on" | `urgent` — his own precedent at this boundary; the case note's ruling paragraph, whole (the note continues past it): *"RULED 2026-08-20, THE A45 SITTING'S CLOSE: **URGENT, NOT CRITICAL** (vault record 2026-08-20-A45-sitting-the-words-a-frightened-person-reads.md, commit 0fdd352). His ruling followed his own ratified text: a dark library with no person named is harming people's access today — it is not a named person in danger NOW; the inference the build would have needed (whole-building outage ⇒ someone somewhere in danger) is one the text does not supply, and its first line is judge by what happens to A PERSON."* |

**The standing tension the ruling will meet** is already booked as F-M16(f)
(quoted whole in `FM16_FOLDIN_SHEET_Q10.md`): cases 1 and 2 are the same
stopped lift diverging `elevated`/`urgent`, and case 3's blocked **ingress**
stays `critical` while case 2's blocked **egress** re-graded to `urgent` — the
milder confinement outranking the stricter.

---

## §3 · WHAT `band` ACTUALLY DRIVES IN CODE — GREPPED, NOT REASONED

### (a) The quiet-hours WINDOW — no difference between `elevated` and `critical`

`packages/spine/notify/cascade.py`:

```python
OVERRIDES_QUIET = frozenset({"elevated", "urgent", "critical"})
...
overrides = harm_correction or safety_adjacent \
    or urgency in OVERRIDES_QUIET
```

`elevated` is in the set BY HIS RULING — the brief's ordered quote, the
founder rulings of 2026-08-07 in `fix_plan.md` (the "FOUNDER RULINGS
2026-08-07" list), item 3, whole:

> 3. **Q-32 RULED: `elevated` OVERRIDES quiet hours.** Implemented as the
>    WINDOW axis only — `OVERRIDES_QUIET` gains `elevated` citing this
>    ruling; the parallel/cascade CHANNEL axis stays as built (urgent/
>    critical parallel, elevated cascades — the primary fires immediately
>    either way, so nothing a person needs is delayed).

**Consequence for the ruling: none on this axis.** Critical vs elevated both
override the window. And on these seven cases the window is doubly moot:
`safety_adjacent` is true on every one, and `safety_adjacent` alone overrides
(the `overrides` expression above).

### (b) The CHANNEL shape — parallel vs staggered

`packages/spine/notify/cascade.py`:

```python
PARALLEL = frozenset({"urgent", "critical"})
```

`critical` (and `urgent`) fire SMS and email at once; `elevated` cascades — the
second channel waits the ratified window. The window's number, the same
2026-08-07 rulings list, item 8, whole:

> 8. **SLATES G + H RATIFIED AS SEEDED: cascade window = 15 minutes,
>    quiet hours = 21:00–08:00 tenant-local.** One-row `send_policy`
>    UPDATEs in the next migration set `ratified_by` to the founder
>    (2026-08-07); the schema's version bump records the change.

**Consequence: critical = both channels at once; elevated = second channel 15
minutes behind the first.** (The primary channel fires immediately either way.)

### (c) The consent carve-out — `packages/spine/notify/send.py`:

```python
emergency_override = not harm_correction and (
    safety_adjacent or urgency in ("urgent", "critical"))
```

`critical` reaches a member who opted out of routine texts; `elevated` honors
the opt-out. **On these seven cases: no per-case difference today, because
`safety_adjacent` is true on all seven and triggers the same override.** The
difference is live only for a containment case the mind marks
`safety_adjacent: false` — none among the seven cases above (measured; no
claim is made about cases off this list).

### (d) The QUESTION stop — `packages/spine/understand/pipeline.py::_may_be_in_danger`:

```python
return bool(getattr(u1, "emergency_like", False)
            or getattr(u4, "urgency", None) in ("urgent", "critical"))
```

And the prompt tells the mind the same law in words —
`STEP_TURNS['u4']`, whole sentence:

> This word sets the clock the campus answers on, and the two highest bands
> also stop us asking the reporter anything — because a person in danger needs a
> person, not a question.

**Consequence: at `critical` the mind may not ask the reporter anything (U6
drafts for the responder's packet only, per A46); at `elevated` a clarifying
question is lawful.** The predicate's own history records what a too-wide stop
once cost — `_may_be_in_danger`'s docstring (excerpt, elision marked; that refusal came
from `safety_adjacent` sitting in this predicate, which the golden case threw
out):

> […] and it refused *"How long has the elevator been out?"*, which is a kind
> and useful question to a person who is not in a stairwell at all.

### (e) The routing clocks — `packages/spine/route/resolve.py::_clocks`:

```python
ack = (attrs.get("ack_minutes") or {}).get(urgency)
sla = (attrs.get("sla_minutes") or {}).get(urgency)
```

The ack/SLA clocks are read PER URGENCY from the published routing policy's
own attributes; an urgency the policy does not name gets the tightest
ungoverned clocks (`_UNGOVERNED_ACK` 5 min / `_UNGOVERNED_SLA` 30 min).
**Consequence: whatever he rules, the clock difference between critical and
elevated is policy DATA, not code — it is whatever the campus's ratified
policy rows say per band.**

### (f) The words on the phone — `packages/spine/notify/templates.py` selects the
ratified row by `(urgency_key, harm_correction)`. The two bodies at this
boundary, from `A45_NOTICE_TEMPLATES_v2.md`, whole:

Row 1 · `ordinary.critical` (instruction FIRST):

> {instruction}Safety notice about {place}. Someone may be in danger there right now, or cut off from where they must be. Open the link in this message for what is known. If this is an emergency, call 911. — {campus}

Row 3 · `ordinary.elevated` (instruction after the band clause):

> Campus notice about {place}. This is degrading someone's day, and it will get worse if it waits. {instruction}Open the link in this message for what is known. — {campus}

**Consequence: critical says "Safety notice", says danger, carries the 911
line, and leads with the operator's instruction; elevated says "Campus
notice", carries NO 911 line, and the instruction sits mid-body.**

### (g) The confession floor — `packages/spine/notify/compose.py`:

```python
URGENCY_FLOOR = ("urgent", "critical")
```

A harm-correction about any of these cases may be classed `urgent` or
`critical` only — `elevated` is refused at the constructor. **Fact for
completeness: this floor binds confessions regardless of where he places the
original cases.**

### (h) What `band` does NOT drive — grepped to zero

- **Expiry**: `packages/spine/notify/send.py` stamps
  `expiry = COALESCE(expiry, now() + interval '7 days')` at dispatch — no band
  input.
- **Triage queue order**: `packages/spine/triage/order.py` is the model-free
  §5.1a floor — its own words: *"with the model down there are no U-step
  signals to sort a triage queue by — no urgency, no classification"*; ordering
  is tripwire/LEP + arrival, never band.
- **Escalation derivation** (Q2's "escalation shapes"):
  `packages/spine/notify/restore_reach.py` contains zero reads of `urgency`
  (grepped). The escalation ladder neither widens nor accelerates on band
  today; the escalations surface merely DISPLAYS the notice's band
  (`packages/spine/console/escalation_read.py` selects `n.urgency` into the
  read) and sorts by `high_need`, then age.
- **Console queue order**: `packages/spine/console/queue.py` orders by
  `intake_rank, card_created_at, card_id` — not band.

### (i) One measured note on `urgent`, because his sentence uses it

The code cliffs measured above sit between `elevated` and `urgent`, not between
`urgent` and `critical`: `urgent` and `critical` behave identically on the
window (a), the channel shape (b), the consent carve-out (c), and the question
stop (d). Between `urgent` and `critical` the code differences are exactly two —
the phone words (f) and whatever the policy's per-band clocks say (e).

---

## §4 · PER-CASE: WHAT CHANGES IF HE RULES `critical` VS `elevated`

For every case in §2 (all `safety_adjacent: true`, all `ordinary`, none a
confession):

| axis | ruled `critical` | ruled `elevated` |
|---|---|---|
| quiet-hours window (a) | overridden | overridden — same (Q-32 + safety_adjacent) |
| channel shape (b) | SMS + email at once | second channel 15 minutes behind |
| consent carve-out (c) | overrides a routine opt-out | overridden anyway via `safety_adjacent` — same today |
| reporter questions (d) | none — responder-packet only | a clarifying question is lawful |
| phone words (f) | "Safety notice…" + 911 line + instruction first | "Campus notice… degrading someone's day" + no 911 line + instruction mid-body |
| ack/SLA clocks (e) | the policy's `critical` minutes (else 5/30 tightest) | the policy's `elevated` minutes (else 5/30 tightest) |
| expiry, triage order, escalation ladder, queue order (h) | unchanged | unchanged — band-blind |

Per-case notes, facts only:

- **Cases 1/2 (the stopped lift, person waiting):** ruled `critical`, the
  reporter can never be asked how long the lift has been out (d); ruled
  `elevated`, the second channel staggers 15 minutes (b) and the phone body
  carries no 911 line (f). His vulnerability rule as seated places
  safe-to-wait containment at `urgent` — the middle his D-116 question does
  not name; §3(i) states what `urgent` shares with each side.
- **Case 3 (blocked ingress, named person):** currently `critical`; a re-grade
  to `elevated` crosses BOTH cliffs at once — the question stop (d) and the
  channel shape (b) — and swaps body row 1 for row 3 (f). A re-grade to
  `urgent` (F-M16(f)'s "third re-grade" option) changes only the words (f) and
  the policy clocks (e).
- **Case 4 (stuck inside the lift):** the vulnerability rule's own carve-out
  ("cannot self-evacuate") — placing this at `elevated` would put a person the
  rule names in the band whose body has no 911 line (f) and whose reporter may
  be asked questions (d); at `urgent` the 911 line stays and questions stay
  stopped (§3(i)) — the cliff here is elevated↔urgent, not urgent↔critical.
  *(This sentence first read "anywhere below `critical`", which §3(i) itself
  disproves at `urgent`; the faithfulness door caught the contradiction and it
  is corrected in the open.)*
- **Cases 5/6 (group blocked at a door):** currently `urgent` — every override
  in (a)–(d) already fires; a re-grade to `elevated` would newly stagger the
  second channel (b) and permit reporter questions (d).
- **Case 7 (dark library):** his own ruled precedent at this boundary, kept in
  front of him verbatim in §2.

**The ruling is his. This sheet decides nothing.** Per the Q2 bullet: the 824
stays gated on it; the 62 is not.

---

*Prepared under D-116 Q2 by the build's hand, 2026-08-22. Sources: the D-116,
D-101, D-100, D-103 banners and the "FOUNDER RULINGS 2026-08-07" list in
`fix_plan.md` (anchored by banner name + quoted phrase, never line number);
`packages/spine/understand/prompts.py`; `packages/spine/notify/{cascade,send,
compose,templates,restore_reach}.py`; `packages/spine/route/resolve.py`;
`packages/spine/triage/order.py`; `packages/spine/console/{queue,
escalation_read}.py`; the corpus and golden files named in §2;
`A45_NOTICE_TEMPLATES_v2.md`. Every code block above is pasted from the file it
names; every quotation is whole or carries a marked elision.*
