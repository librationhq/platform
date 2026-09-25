# A45_NOTICE_TEMPLATES.md — the words a frightened person reads, for your hand

*Your ruling **D-086**, 2026-08-17, verbatim: **"Ratified templates + the
record's facts — the machine SELECTS a ratified template and FILLS it from
the card; it never authors member-facing prose."** You refused the
ninth-U-step reading with its reason: it would put a model's prose in front
of a frightened person, the one place this architecture has always refused to
let a model speak.*

*And the note that made this sheet: **"the template TEXTS are HIS (a sitting,
like A35 / the prompts); the machinery is mine. Piece 1 lands the STORE + the
selection with BUILD_AUTHORED candidates for his sheet — the words themselves
never ship unratified, exactly as the mind's did not."***

**The machinery is built and green. The words are not yours yet, so nothing
can send them.** `spine.notice_templates` (migration 0103) carries seven
BUILD_AUTHORED candidates; `notify/templates.py::render_body` REFUSES to turn
a BUILD_AUTHORED row into bytes — not warns, refuses — so no candidate on
this sheet can reach a phone, a console or a signed artifact. That refusal is
driven by a live witness, and the sabotage that removes it was applied and
read back RED.

---

## THE LAW OF THIS SHEET — A43's and A44's, unchanged

1. **Every candidate below is mine, not yours.** They are marked
   `BUILD_AUTHORED` in the database, with a NULL cite, and the schema refuses
   a row that claims otherwise. They stay marked until your hand touches one.
2. **Your word replaces mine wherever you touch it.** Strike (**S**), rewrite
   (**R**), ratify (**✓**) — all three are answers.
3. **A ratified entry gets your cite `A45-RAT <date>`** in the `cite` column
   of a **NEW RELEASE**, `notice-templates/v1`. Not an edit: the store is
   INSERT-only, so your ruling arrives as a release the way the taxonomy's
   did. That is taxonomy law 8 applied to sentences — *"changes are releases
   … never repurposed strings"*.
4. **AN UNTOUCHED ROW SENDS NOTHING.** This is the one place A45's law is
   STRICTER than A44's. Console chrome keeps rendering while it waits for
   you; a member-facing body does not. A shape whose row you do not rule has
   **no lawful sentence**, and a card of that shape is REFUSED at the draft —
   it gets no notice at all, rather than the generic line it gets today.
   **So a strike is never free here, and on all seven rows the answer is R or
   ✓** — an S is a request for a replacement and I will ask for one.
5. **Nothing below invents a fact.** Every clause is either a fact the record
   holds (the place, the institution, the urgency band) or a sentence you
   already ruled. Where his drawing needs a fact the record does not hold,
   the candidate says LESS and the gap is a flag in §4 — never filled in
   silently.
6. **A ruling that is not a wording gets flagged, not guessed** (§4). Eight
   sit there; **two are asked in the sitting** because the words depend on
   them, and six are reported.
7. Fictional register only. No candidate names a real person, place or
   institution.

---

## §0 · THE MEASUREMENT

### 0.1 · What a person is told today, measured end to end against a live database

`spine.notices` has **13 columns and not one is text a person reads.** No
body, no template, no subject, no join to anything holding one. **ONE wire
call site exists** — `notify/send.py::_drive_queued` — and it sends a
literal:

> `Campus notice from your institution: https://notice.example.edu/n/{token}`

`send.py`'s own comment says why: *"The CONTENT of the notice itself remains
a named founder item."* Two consequences follow from one f-string with no
urgency and no card in it:

* **A CRITICAL EVACUATION and a ROUTINE notice are BYTE-IDENTICAL on the
  wire.** Your drawn evacuation copy has no path to a handset.
* **A CONFESSION is BYTE-IDENTICAL to the notice it corrects.**
  `harm_correction` selects the lineage, the cascade and the safety floor —
  it has never touched the words.

The member's page is honest about it in its own voice: *"The notice's own
content is not published here yet."* So today a named human signs, the
machine reaches a real person's phone, and the person is told only THAT they
were told something.

### 0.2 · Your drawn register — the three bodies this sheet is measured against

From `design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html`:

| where | your body | shape |
|---|---|---|
| **L297-299** (urgent) | *"Water service to Cadwell Commons is interrupted while a main is repaired. Kitchens close at 21:00 tonight; breakfast moves to Hargrove Hall. Updates follow here. — Meridian Ridge Facilities"* | **fact first**, then the consequence, then what to do, then the signature |
| **L392-394** (critical) | *"Leave Halvorsen Hall now by the nearest stairwell exit. A gas odor is being investigated. Do not use elevators. Gather at the Quad flagpole. — Meridian Ridge Safety"* | **imperative first**, then the reason, then what NOT to do, then where to go |
| **L458-461** (the ledger's correction) | *"Rooms 300–340 affected. We wrote the wrong range; this corrects the record."* | **the corrected fact**, then the admission |

**Three registers, two axes, and no person-reference anywhere in any of
them.** That is the whole derivation of §1's key, and it is yours, not mine.

### 0.3 · What the record actually holds at draft time — the census that bounds every candidate

| fact | where it lives | usable? |
|---|---|---|
| urgency band | `notices.urgency` (0075) | **YES** — on the row |
| lineage (confession or not) | `notices.harm_correction` (0086) | **YES** — on the row |
| the place | `graph.nodes.label` for the card's resolved entity (0032 — *Aspen Hall*) | **YES** — through the NAMEABLE gate |
| the institution | `spine.tenants.display_name` (0001) | **YES** — NOT NULL, exactly one row |
| safety_adjacent | `notices.safety_adjacent` | on the row, **but see §1.2** |
| the issue class | U2's leaf | **NO** — see F-A45-2 |
| **what changed** ("water service", "a gas odor") | — | **NOWHERE** — see F-A45-2 |
| **what to do** ("leave by the nearest stairwell", "breakfast moves to Hargrove Hall") | — | **NOWHERE** — see **F-A45-1**, the sheet's first question |
| when it ends | `notices.expiry` | NULL at draft; `run_send` stamps it later. Not fillable here |
| a time | the beat's clock | fillable, and deliberately not used — see F-A45-5 |

**Two of the four things your drawn bodies say, the record does not know.**
That is the honest bound on every candidate below, and it is why they say
less than your drawings do.

### 0.4 · The candidates against AC-7's ratified floor — measured, not asserted

Run through `test_readability_floor.py`'s own `_sentences` and `_syllables`
over all seven RENDERED bodies:

| | measured | AC-7's floor |
|---|---|---|
| Flesch-Kincaid grade | **4.87** | ≤ 8 |
| sentences ≤ 20 words | **100%** (37 of 37) | ≥ 95% |
| worst single sentence | **17 words** | — |

Per-row: `ordinary.critical` 4.82 · `ordinary.urgent` 4.43 ·
`ordinary.elevated` 5.97 · `ordinary.routine` 6.24 ·
`ordinary.unclassified` 5.33 · `correction.critical` 3.86 ·
`correction.urgent` 4.34.

**AC-7's third leg, the CDC Clear Communication Index ≥ 90, is NOT
automatable** (a 20-item scored instrument with items no parser discharges —
*"is the main message at the top"*, *"is there a call to action"*). It is
owed to a human pass and is named here rather than quietly dropped. **See
F-A45-6: the automatable two-thirds now has no guard over this corpus either,
and that is a real gap, not a claim of safety.**

---

## §1 · THE SELECTION KEY — THE DERIVATION, SHOWN

**The key is `(urgency, harm_correction)`.** It was not chosen; it was
derived, and here is the derivation in full so you can strike it if the
reasoning is wrong.

### 1.1 · Three independent legs, all pointing at the same two facts

1. **They are the only two content-bearing facts a notice ALREADY carries.**
   `urgency` (0075) and `harm_correction` (0086) are columns on
   `spine.notices`, written at draft — and `notify/compose.py`'s own law says
   why they are written there: *"it is a fact about the notice, decided when
   it is drafted, not re-derived at approval or send time where nobody is
   looking."* A template selection is exactly that kind of fact and rides the
   same law. No new fact had to be invented to key on these two.
2. **They are precisely the two byte-identities F-A45-4 measured** (§0.1).
   Critical-vs-routine is the first; confession-vs-notice is the second. A
   key missing either would leave one of the two findings standing.
3. **YOUR OWN DRAWING DISTINGUISHES THEM AND NOTHING ELSE** (§0.2). Three
   bodies, two axes: the register flips at CRITICAL (imperative-first, Safety
   signature) and again at the CORRECTION (*we wrote the wrong range*). You
   drew no per-issue-class variation and no safety-adjacent variation.

### 1.2 · What is EXCLUDED, and why — because an exclusion shrinks a domain

* **`safety_adjacent` — excluded as a DELIVERY fact, not a content fact.**
  Q-38's ratified carve-out reads it to decide whether a member's routine
  opt-out may be overridden. It answers *"may we reach them"*, never *"what
  do they need to be told"*. The danger axis is already carried by `urgency`,
  whose four bands are your own ratified words. Including it would double the
  sitting from 7 rows to 14 with no drawn distinction to justify a single
  differing sentence.
* **`issue_class` (the taxonomy leaf) — excluded as a LIMIT, not a design.**
  It is not at the drafting seam: `walk.py` returns it, `worker.py` drops it,
  `assess_and_draft` never takes it, and **no column or table anywhere in
  0001–0102 carries a card's resolved leaf or entity** (measured). Threading
  it is production surface in four files AND a leaf→member-facing-noun map,
  which is **37 more of your sentences** — a second sitting, not this one.
  **This is F-A45-2, and it is the largest single thing these candidates cannot
  say.**

### 1.3 · Why SEVEN rows and not ten

Five urgency values (0075's four bands **plus NULL**, which the column's own
comment defines as *"unclassified, which is NOT held at quiet hours"*) times
two lineages is ten. **Three cannot be reached:** `compose_notice` refuses a
`harm_correction` below `URGENCY_FLOOR` — `('urgent','critical')`, canon's
safety floor at ARCHITECTURE.md:636-641 — so routine·correction,
elevated·correction and unclassified·correction raise before any row is
written. Seven templates cover **every notice this system can lawfully
draft**, and the schema holds one row per shape by a UNIQUE, so the selection
is deterministic at the database rather than by an `ORDER BY` somebody has to
remember.

---

## §2 · THE SHEET — 7 rows

`⌁` = your mark. Strike (**S**) · rewrite (**R**) · ratify (**✓**).
**On every row an S owes a replacement** (law 4) — an unruled shape sends
nothing and refuses the draft.

### Group I — THE ORDINARY LINEAGE (five rows)

| # | shape | slots | my candidate, in brief | the clause that is YOURS already | ⌁ |
|---|---|---|---|---|---|
| **1** | `critical` · ordinary | `{place}` `{campus}` | *Safety notice about {place}.* + the danger clause + the link line + the 911 line + signature | **the danger clause is your U4 band definition verbatim in the member's voice** — *"someone is in danger, or cut off from where they must be, now"* (`A40-PROMPT-RAT 2026-08-15`) | S / R / **✓** |
| **2** | `urgent` · ordinary | `{place}` `{campus}` | *Campus notice about {place}.* + the harm clause + the link line + the 911 line + signature | **your U4 band** — *"someone is being harmed by this today: cannot get in, cannot get out, cannot get what they need"* | S / R / **✓** |
| **3** | `elevated` · ordinary | `{place}` `{campus}` | *Campus notice about {place}.* + the degrading clause + the link line + signature | **your U4 band** — *"it is degrading someone's day and will get worse if it waits"* | S / R / **✓** |
| **4** | `routine` · ordinary | `{place}` `{campus}` | *Campus notice about {place}.* + the should-be-fixed clause + the link line + signature | **your U4 band** — *"it should be fixed, and nobody is being hurt while it waits"* | S / R / **✓** |
| **5** | `unclassified` · ordinary | `{place}` `{campus}` | *Campus notice about {place}.* + **an admission that we did not class it** + the link line + the 911 line + signature | **0075's own law** — an unclassified notice is NOT held at quiet hours, *"the confession outranks the comfort feature"*: we send rather than wait, and the body says so | S / R / **✓** |

### Group II — THE CONFESSION LINEAGE (two rows)

| # | shape | slots | my candidate, in brief | the clause that is YOURS already | ⌁ |
|---|---|---|---|---|---|
| **6** | `critical` · correction | `{campus}` | *We told you something wrong, and this corrects it.* + *Read this now.* + the danger clause + the what-changed link + 911 + signature | **your ledger drawing L458-461** — *"We wrote the wrong range; this corrects the record."* | S / R / **✓** |
| **7** | `urgent` · correction | `{campus}` | *We told you something wrong, and this corrects it.* + *Read this today.* + the harm clause + the what-changed link + 911 + signature | same | S / R / **✓** |

**Note on rows 6 and 7: they declare `{campus}` alone and NO `{place}`.**
That is measured, not lazy — see **F-A45-3**.

---

## §3 · THE CANDIDATES IN FULL

*Shown twice: as the template stores it, and as a member would read it with
the slots filled from the Meridian Ridge fixture. The schema holds the two in
step — a body naming a slot its row does not declare is refused at the
CHECK, driven RED.*

### Row 1 · `ordinary.critical` — slots `{campus}` `{place}`

```
Safety notice about {place}. Someone may be in danger there right now, or
cut off from where they must be. Open the link in this message for what is
known. If this is an emergency, call 911. — {campus}
```

> Safety notice about **Aspen Hall**. Someone may be in danger there right
> now, or cut off from where they must be. Open the link in this message for
> what is known. If this is an emergency, call 911. — **Meridian Ridge
> University (synthetic)**

**Rationale.** Your drawn critical body opens with an imperative — *"Leave
Halvorsen Hall now"* — and this one cannot, because **the record holds no
instruction** (F-A45-1). What it can do is carry the WEIGHT of the band without
inventing the act: *"Safety notice"* rather than *"Campus notice"*, the
danger named in your own ratified words, and the 911 line, which is the one
instruction this system is always entitled to give. **`may be` is deliberate
and it is arguable** — the notice reaches the whole audience, most of whom
are not in danger, so the hedge is about the reader, not about our
confidence. If you read it as softening a critical, row 1 is the place to
say so.

### Row 2 · `ordinary.urgent` — slots `{campus}` `{place}`

```
Campus notice about {place}. Someone is being harmed by this today. They
cannot get in, get out, or get what they need. Open the link in this message
for what is known. If this is an emergency, call 911. — {campus}
```

> Campus notice about **Aspen Hall**. Someone is being harmed by this today.
> They cannot get in, get out, or get what they need. Open the link in this
> message for what is known. If this is an emergency, call 911. —
> **Meridian Ridge University (synthetic)**

**Rationale.** Fact-first, matching your L297-299 shape. Your U4 band
definition is one 22-word sentence and AC-7's floor is 20, so it is **split
at the colon** — *"Someone is being harmed by this today. They cannot get
in, get out, or get what they need."* That split is the only change to your
words on this row, and it is the same move the member surface's own AC-7
repair made (*the imperative gets its own sentence*).

### Row 3 · `ordinary.elevated` — slots `{campus}` `{place}`

```
Campus notice about {place}. This is degrading someone's day, and it will
get worse if it waits. Open the link in this message for what is known.
— {campus}
```

> Campus notice about **Aspen Hall**. This is degrading someone's day, and it
> will get worse if it waits. Open the link in this message for what is
> known. — **Meridian Ridge University (synthetic)**

**Rationale.** Your band, verbatim, in third person. **No 911 line** — see
F-A45-5, which is asked in the sitting.

### Row 4 · `ordinary.routine` — slots `{campus}` `{place}`

```
Campus notice about {place}. Something there should be fixed. Nobody is
being hurt while it waits. Open the link in this message for what is known.
— {campus}
```

> Campus notice about **Aspen Hall**. Something there should be fixed. Nobody
> is being hurt while it waits. Open the link in this message for what is
> known. — **Meridian Ridge University (synthetic)**

**Rationale.** Your band, split into two short sentences. *"Nobody is being
hurt while it waits"* is a strong claim to put in front of a member and it is
**your own definition of the band** — a routine notice that could not say it
would be misclassified. If you would rather a member never read that
sentence, this is the row to strike it from; the band still means it.

### Row 5 · `ordinary.unclassified` — slots `{campus}` `{place}`

```
Campus notice about {place}. We have not classed how urgent this is, so we
are telling you now rather than waiting. Open the link in this message for
what is known. If this is an emergency, call 911. — {campus}
```

> Campus notice about **Aspen Hall**. We have not classed how urgent this is,
> so we are telling you now rather than waiting. Open the link in this
> message for what is known. If this is an emergency, call 911. —
> **Meridian Ridge University (synthetic)**

**Rationale.** **This row exists because NULL is a reachable state and it has
a meaning.** 0075's own comment: *"NULL = unclassified, which is NOT held at
quiet hours: the confession outranks the comfort feature."* The machine chose
to send rather than wait, at 2 a.m. if need be, precisely BECAUSE it did not
know — and a person woken by it deserves to know that is why. The
alternative is a body that borrows a band it does not have, which is the one
thing the record must never do.

### Row 6 · `correction.critical` — slots `{campus}`

```
We told you something wrong, and this corrects it. Read this now. Someone
may be in danger, or cut off from where they must be. Open the link in this
message for what changed. If this is an emergency, call 911. — {campus}
```

> We told you something wrong, and this corrects it. Read this now. Someone
> may be in danger, or cut off from where they must be. Open the link in this
> message for what changed. If this is an emergency, call 911. —
> **Meridian Ridge University (synthetic)**

**Rationale.** Your ledger drawing leads with the admission and never
softens it: *"We wrote the wrong range; this corrects the record."* The
candidate keeps that as its first sentence, in plain first person, and adds
the band's urgency as a speed instruction — *Read this now* — because canon
urgency-classes a correction at issuance with a safety floor, and that class
has never reached the reader. **The link line says *what changed*, not *what
is known***, which is the one word that distinguishes rows 6-7 from rows 1-5
at a glance on a handset.

### Row 7 · `correction.urgent` — slots `{campus}`

```
We told you something wrong, and this corrects it. Read this today. Someone
is being harmed by what we got wrong. Open the link in this message for what
changed. If this is an emergency, call 911. — {campus}
```

> We told you something wrong, and this corrects it. Read this today. Someone
> is being harmed by what we got wrong. Open the link in this message for
> what changed. If this is an emergency, call 911. —
> **Meridian Ridge University (synthetic)**

**Rationale.** The twin of row 6, differing only in the speed clause and in
whose harm it names. *"Someone is being harmed by what we got wrong"* is the
gravest sentence on this sheet and it is deliberate: canon defines a
`harm_correction` as *a correction of guidance that harmed a person*. A
confession that would not say so is not one.

---

## §4 · THE FLAGS — rulings, not wordings

**The letters are `F-A45-n`, not `F-A`…`F-H`, and the scheme is collision-
proof on purpose.** The first draft of this sheet used bare letters and its
`F-D` collided head-on with **§11-A44's F-D** — the finding that *the notice
has no words at all*, which is cited by name in `notify/templates.py`,
`db/migrations/0103`, `notify/compose.py` and the witness module. Two live
findings sharing one letter is how a reader follows a citation to the wrong
document.

**Two are asked in the sitting (F-A45-1, F-A45-5) because the words depend on
them. Six are reported.**

### ⚑ F-A45-1 · THE INSTRUCTION HAS NO SOURCE — **asked, Round 1 Q1**

Your drawn critical body says *"Leave Halvorsen Hall now by the nearest
stairwell exit… Do not use elevators. Gather at the Quad flagpole."* Your
drawn urgent body says *"Kitchens close at 21:00 tonight; breakfast moves to
Hargrove Hall."* **The record holds none of it** — no evacuation
instruction, no muster point, no restoration time, no substitute service. A
template that said any of it would be the machine asserting a fact nobody
gave it, which is worse than a template that says less.

Three lawful closes, none of them invented here:

* **(a) An OPERATOR-TYPED instruction into a declared slot**, shown in the
  draft well and reviewed at sign time. **This is what your drawing actually
  depicts** — R. Okafor reads the body and holds to sign — and it does not
  cross D-086 at all: your ruling bans a MODEL from authoring, not a named
  human. It costs: a slot with no record source (so it needs its own
  person-data check and its own immutability rule), a console field, and the
  question of what happens when the operator types nothing.
* **(b) A ratified INSTRUCTION LIBRARY keyed by leaf** — your sentences, 37
  of them or a smaller ruled set. A second sitting, and it inherits F-A45-2.
* **(c) No instruction** — the link carries it, which is what the candidates
  above do. Honest, and thinner than your drawing.

### ⚑ F-A45-2 · WHAT CHANGED HAS NO WORD — reported

*"Water service"*, *"a gas odor"* — the noun that says what broke. It comes
from U2's taxonomy leaf, and **the leaf reaches no table**: `walk.py`
computes it, `worker.py` drops it, and nothing persists it against the card.
Even with it threaded, a leaf is `utility.domestic_water`, not *"Water
service"* — the English is a **member-facing noun per leaf, which is 37 more
of your sentences**. Whether the machine's notices should name what broke at
all, and at what granularity, is your call. Until it is made, every candidate
above names the PLACE and the BAND and leaves the what to the link.

### ⚑ F-A45-3 · THE CORRECTION NAMES NO PLACE — reported

Rows 6 and 7 declare `{campus}` alone. `notify/confession.py` mints a
confession's audience **from a human naming the harmed** — it holds member
refs, never an entity — so there is no resolved place anywhere in that
transaction, and a place slot could only be filled by the machine inventing
one. The correction also reaches *"the same audience through the same
machinery"* (your ledger line), so its readers already have the original.
**If you want the place, the honest source is the harming notice's own frozen
`template_slots`**, which is a read the confession act does not make today —
buildable, small, and it needs your word first.

### ⚑ F-A45-4 · THE SIGNATURE IS THE TENANT'S NAME, NOT A DEPARTMENT — reported

You signed *"— Meridian Ridge Facilities"* and *"— Meridian Ridge Safety"*.
`{campus}` resolves to `spine.tenants.display_name`, which is *"Meridian
Ridge University (synthetic)"* — the only institution name the record holds,
NOT NULL and exactly one per campus. **A department name would have to come
from somewhere**, and the nearest candidate is the routed duty seat
(*"Vertical transport duty desk"*), which is an internal rota name and not a
thing to sign a member's message with. So the candidates sign with the
institution. If the department matters, it is either a second per-campus
column or a per-band constant in the template itself (Safety for critical,
Facilities for the rest) — the second is one word per row and is yours to
add on any row you rewrite.

### ⚑ F-A45-5 · WHICH BANDS CARRY THE 911 LINE — **asked, Round 1 Q2**

Today: rows 1, 2, 5, 6, 7 carry *"If this is an emergency, call 911."*; rows
3 and 4 do not. The split follows your own U4 text — the two highest bands
*"stop us asking the reporter anything, because a person in danger needs a
person"* — plus the unclassified row, which cannot know. The member's landing
page carries the line unconditionally either way. **All seven, the five, or
only the two highest** are all defensible; the one thing I will not do is
guess.

### ⚑ F-A45-6 · THE READABILITY FLOOR NOW HAS A CORPUS WITH NO GUARD — reported

`test_readability_floor.py` said *"none exist yet"* about outbound templates.
That is now false, and the comment has been corrected in place. The
candidates CLEAR the two automatable thirds by a wide margin (§0.4) — but
they clear it by MEASUREMENT, not by a guard, because extending that scan to
the store means either regex-reading `db/migrations/*.sql` or standing a
database up inside a module that is deliberately a pure source scan. **Both
are real choices and neither belonged in the commit that created the
corpus** — the author of the prose should not also write the only check on
it. Owed.

### ⚑ F-A45-7 · THE LINK CANNOT LIVE IN THE SIGNED BODY — reported, piece 2's

Every candidate says *"the link in this message"* and none contains one.
That is forced: the capability URL is **per recipient** (each
`delivery_projections` row carries its own `page_token`), and the signed
artifact is **one per notice**. So piece 2 must decide how the signed body
and the personal link compose — which is exactly the fork (a)/(b) F-A45-4 named:
a person-free body plus an appended per-person link, or a body that
interpolates the recipient and needs a projection. **The candidates are
written for fork (a)** and are person-data-clean by construction.

### ⚑ F-A45-8 · WHERE RATIFICATION LIVES — reported, **and it now has teeth**

0005 calls `spine.releases` *"the build-start contracts as RATIFIED VERSIONED
DATA"*, and 0103 puts an unratified release row in it. `ratified_by` is
honest about it (*"BUILD (unratified — the A45 candidates await the
founder)"*), and `understand/taxonomy.py` already states the reading this
leans on: *"`ratified_by` is a recorded attribution, not a credential this
function can verify."* The machine-checkable fact is `authority` on the ROW,
where the words are.

**⚡ THIS WAS A TIDINESS QUESTION UNTIL A DOOR MADE IT A BUG.** Because the
registry holds both ratified and unratified releases and the ROW carries the
authority, `release_in_force` had no way to tell them apart — it ordered by
date, exactly as the taxonomy's and the graph's readers do, where every
release in the registry is ratified by definition. Driven: seat your ratified
`v1`, then land the NEXT candidate sitting as `v2`, and **`v2` wins** — every
sentence you had ruled, demoted by a sheet nobody had ruled. Cured by
ordering **authority first** (a release holding any FOUNDER_RATIFIED row
outranks every release holding none), which is `taxonomy.load_release`'s own
shape: the READER asks whether a release carries usable content, and here
"usable" means "yours".

**So the question is now a real fork, not housekeeping:**
* **(a) as built** — the registry holds both, the row carries the authority,
  the reader sorts by it. One predicate, no schema change, and the taxonomy's
  and the graph's readers stay untouched.
* **(b) ratification on `spine.releases` itself** — a column or a second
  table, so "is this release his?" is answerable without reading its content.
  Cleaner to state, and it changes what `spine.releases` MEANS for the three
  release kinds that predate this one.

**It is one migration either way and it is yours.** Named here because the
cure I shipped is a reading of 0005's pattern, not a law you gave me.

---

## §5 · THE ROUND PLAN — one sitting, three rounds, nine questions

*Two rounds are wordings; the first is the two rulings the wordings depend
on. Round 3 can ride Round 2 if you want two sittings instead of three.*

**ROUND 1 · THE TWO RULINGS THE WORDS DEPEND ON, AND THE SHAPE OF THE SET**

| Q | Asks | Options I will offer |
|---|---|---|
| **Q1** | **F-A45-1 · who may type the instruction** — the half of your drawn bodies the record cannot supply | (a) an operator-typed slot, shown in the well and signed for · (b) a ratified instruction library keyed by leaf (a second sitting) · (c) no instruction; the link carries it — as the candidates stand · (d) your words |
| **Q2** | **F-A45-5 · which bands carry the 911 line** | all seven · the five as built · the two highest only · your words |
| **Q3** | **Does the SET stay at seven?** Do `elevated` and `routine` need different sentences, or is one *"Campus notice"* body enough for both — and does `unclassified` deserve its own admission at all | seven as built · collapse 3+4 · collapse 3+4+5 · your words |
| **Q4** | **The selection KEY itself** (§1) — is `(urgency, harm_correction)` the right axis pair, before we ratify seven sentences against it | ratify the key · add `safety_adjacent` (14 rows) · your words |

**ROUND 2 · THE FIVE ORDINARY BODIES**

| Q | Asks |
|---|---|
| **Q5** | **Rows 1 + 2** — critical and urgent, the two that carry your U4 bands verbatim. Includes the *may be* hedge on row 1 and the sentence split on row 2 |
| **Q6** | **Rows 3 + 4** — elevated and routine, including whether a member should ever read *"Nobody is being hurt while it waits"* |
| **Q7** | **Row 5** — the unclassified admission, and whether saying *"we have not classed how urgent this is"* to a member costs more trust than it buys |

**ROUND 3 · THE TWO CONFESSIONS AND THE SIGNATURE**

| Q | Asks |
|---|---|
| **Q8** | **Rows 6 + 7** — the admission sentence, the two speed clauses, and *"Someone is being harmed by what we got wrong"* |
| **Q9** | **F-A45-4 · the signature** — institution alone, or a per-band department word (Safety / Facilities) added to the rows you rewrite. **F-A45-3 is reported here, not asked** |

---

## §6 · WHAT HAPPENS WHEN THIS SHEET RETURNS

1. **A NEW MIGRATION seats `notice-templates/v1`** with your ruled bodies,
   each row `FOUNDER_RATIFIED` with `cite = 'A45-RAT <date>'`. The schema
   refuses a ratified row with no cite, and refuses a candidate wearing one —
   both driven RED.
2. **Nothing is edited.** `notice-templates/v0`'s seven candidates stay
   exactly where they are, forever, because the store is INSERT-only with
   `ENABLE ALWAYS`. The record of what the build proposed and what you ruled
   stands side by side, which is the same property the taxonomy has.
3. **`release_in_force` moves by itself** — most recently ratified wins
   (0039/Q-17's rule, reused not re-implemented), so v1 takes over with **no
   code change**.
4. **`test_notice_templates.py::test_the_SEVEN_shipped_rows_are_ALL_candidates`
   must be edited BY HAND** to name the new release. That is deliberate: a
   ratified release entering the tree cannot be a quiet migration.
5. **A shape you do not rule sends nothing** and refuses its drafts (law 4).
   If Q3 collapses rows, the collapsed shapes still each need a row — the
   UNIQUE is per shape, so two shapes sharing a sentence are two rows with
   the same body, and that is fine and explicit.
6. **§11 gains an A45 register row**, the same way A43 and A44 did.
7. `npm run gate` + the full sharded oracle go green or nothing lands.

---

## §7 · THE HONEST NOTE — nothing sends until you rule, and here is why that is true

This is the sentence I most want checked, so it is stated as a mechanism and
not as a promise:

* Every one of the seven rows is `authority = 'BUILD_AUTHORED'` with a NULL
  `cite`, and the schema's `a_ratified_text_carries_its_cite` CHECK holds the
  two together in both directions.
* **`authority` can never be flipped.** `spine.notice_templates` carries
  0005's `forbid_release_mutation` trigger with `ENABLE ALWAYS`, so
  `UPDATE … SET authority = 'FOUNDER_RATIFIED', cite = '…'` — the whole
  forgery, past every CHECK — is refused by the database. Driven: with the
  trigger removed, that statement succeeds.
* **`render_body` is the only function that reads a stored selection and
  turns it into member-facing bytes, and it REFUSES a BUILD_AUTHORED row.**
  Driven: with the check removed, it hands back the build's words. **The
  claim is narrowed to what a witness proves** — a source scan holds
  `notify/templates.py` as the ONLY production module that may name the
  store or read a template `body`, so every production path to a member goes
  through that one door. (`render`, the pure substitution primitive beside
  it, has no authority check by design and this sheet's own machinery calls
  it to compare two candidate bodies; saying otherwise would have been a
  wider claim than the code.)
* **A candidate release can never un-seat your ratified one.** `release_in_
  force` orders authority first. Driven: with the old date-only order, the
  next candidate sitting demoted every sentence you had ruled.
* And the claim is written that way — about the FUNCTION — rather than
  "nothing sends today", because nothing sends a body today anyway and a
  witness resting on that would go vacuous the hour piece 2 lands.

**What is still missing from the covenant, said plainly:** a member still
cannot read the notice's content on their page, and the operator still signs
a notice whose text is not on the card. Those are D-086 pieces 2 and 3. This
piece built the words and the lock on them. It did not put them anywhere a
person can see, and it does not claim to have.

*Dated note, 2026-09-26 03:20 IST (records part 9; the co-founder account's cross-check C7): lines 15–16 read as current; migration 0104 superseded the bodies they describe. The ledger and the notice pipeline are the measured state; this file is kept as written.*
