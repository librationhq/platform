# A45_NOTICE_TEMPLATES_v2.md — the instruction slot, RULED (build spec for D-086 piece 2)

*Not a sheet awaiting marks — a RULED spec. Authority: the A45 sitting of
2026-08-20 (vault `0fdd352`), Q1(a) **an operator-typed instruction slot**;
and the fifth council of 2026-08-20 (`937dbb7`, ruling 4): **band-aware
placement — critical rows lead with it; every other row carries it after the
band clause and before the link line; an EMPTY slot renders NOTHING — the
sentence is omitted entirely, never a blank, and the body reads exactly as
ratified in v1.** Cite for the release: `A45-RAT 2026-08-20` (the same
sitting's authority, extended by the council record). Lands as
`notice-templates/v2` WITH D-086 piece 2 — never before it, because the typed
text must enter `artifact_hash` before signature and that binding does not
yet exist.*

---

## The seven bodies, slot placed per ruling — v1 text untouched around it

`{instruction}` is a declared slot in every row's `slots`. **The v1 words are
byte-identical; only the slot is added at the ruled position.**

**Row 1 · `ordinary.critical` · slots `{instruction}` `{campus}` `{place}` — INSTRUCTION FIRST**
```
{instruction}Safety notice about {place}. Someone may be in danger there right now, or cut off from where they must be. Open the link in this message for what is known. If this is an emergency, call 911. — {campus}
```

**Row 2 · `ordinary.urgent` — AFTER the band clause**
```
Campus notice about {place}. Someone is being harmed by this today. They cannot get in, get out, or get what they need. {instruction}Open the link in this message for what is known. If this is an emergency, call 911. — {campus}
```

**Row 3 · `ordinary.elevated` — AFTER the band clause**
```
Campus notice about {place}. This is degrading someone's day, and it will get worse if it waits. {instruction}Open the link in this message for what is known. — {campus}
```

**Row 4 · `ordinary.routine` — AFTER the band clause**
```
Campus notice about {place}. Something there should be fixed. Nobody is being hurt while it waits. {instruction}Open the link in this message for what is known. — {campus}
```

**Row 5 · `ordinary.unclassified` — AFTER the band clause**
```
Campus notice about {place}. We have not classed how urgent this is, so we are telling you now rather than waiting. {instruction}Open the link in this message for what is known. If this is an emergency, call 911. — {campus}
```

**Row 6 · `correction.critical` · slots `{instruction}` `{campus}` — INSTRUCTION FIRST**
```
{instruction}We told you something wrong, and this corrects it. Read this now. Someone may be in danger, or cut off from where they must be. Open the link in this message for what changed. If this is an emergency, call 911. — {campus}
```

**Row 7 · `correction.urgent` — AFTER the band clause**
```
We told you something wrong, and this corrects it. Read this today. Someone is being harmed by what we got wrong. {instruction}Open the link in this message for what changed. If this is an emergency, call 911. — {campus}
```

## The slot's law — what piece 2 must build and drive

1. **THE FILL.** `{instruction}` resolves from `notices.instruction` (new
   column, piece 2): the operator's typed text, **plus one trailing space** if
   non-empty, **or the empty string** if NULL/empty — so an empty slot leaves
   the v1 body byte-identical (no double space, no blank line). Driven: render
   with NULL == v1 body exactly, for all seven.
2. **THE TYPIST IS A NAMED HUMAN.** The console's draft well gains the field;
   the operator's seat is the author; the text is shown in the well exactly
   as it will render; the sign act signs it. The machine never fills it.
3. **THE GUARD CHAIN, in order, each driven RED-first:** the outbound
   person-data lint runs over the typed text at draft AND at render (the same
   two non-redundant checks the templates already carry) · a stray brace in
   the typed text is refused at the fill (`a slot VALUE can never BECOME a
   slot marker` — the existing witness extends) · the text enters
   `artifact_hash` before signature · immutability-after-approval: an
   `instruction` change after approval invalidates the approval (D-086 (2)).
4. **AC-7's floor over the typed text** — the operator's sentence is re-measured
   at draft (≤ 20 words per sentence; FK ≤ 8); over the floor = the well shows
   it amber and the sign act refuses with the reason. No silent accept.
5. **`release_in_force`** — v2 carries FOUNDER_RATIFIED rows (same cite, later
   date) and takes over by the authority-first order with no code change; v1
   stays forever beside it.
6. **THE BYTE-FOR-BYTE WITNESS EXTENDS**: `RATIFIED_BODIES_V2` pinned from this
   file's seven blocks; the database held to them; and a second assertion that
   each v2 body with `{instruction}` removed == the v1 body byte-for-byte (the
   ruling's "v1 text untouched").

## What this does NOT decide (flagged, not guessed)

- Whether the well offers a **ratified instruction library** (F-A45-1(b)) as
  suggestions the operator may pick — his, later; nothing here prevents it.
- A per-campus **muster-point** or **department** word (F-A45-4) — not ruled.
- F-A45-6 (the readability guard over the store) — still owed.
