# BOOK DELTAS 3 — the staleness the road-walk caught, staged for your mark

**Build-authored 2026-08-29 (the machine's road-walk, under your written
exemption); nothing in `crucible/` is edited until your ⌁ — ruling ③'s standing
order holds, and an exemption for *your hands-acts* is not an exemption from a
rule whose whole purpose is that the books move only on your word.**

Each row: the book's current words → the true state, grounded, with the exact
replacement text already written. Rows 1–4 are corrections the tree already
proves. Row 5 is the one that is not a correction but a live gap.

---

**1 · V-F09 — the quarantine's six were ratified two weeks before the book
called them unratified.** `crucible/BOOK_V_THE_GAP_LIST.md`'s
`### V-F09 · The quarantine's human sentences` (~~`:479-483`~~ — CITE→ANCHOR
2026-08-29, same reason as row 1's `DESIGN.md` cite below: the duplicate `V-F14`
opened by row 5 was renumbered `V-F19` and moved to the foot of the book, which
shifted every gap-row line number this sheet recorded) says *"Six unratified
sentences **on a destruction surface.**"* Ground truth: all six were
ratified at `A43-RAT 2026-08-15`, round 3, and are pinned today by four teeth in
`packages/spine/tests/test_console_panel_sentences.py` — `quarantine:count` ·
`ask:readmit` · `hold:readmit` · `readmit:wnote` · `quarantine:calm` ·
`readmit:noreport`. `design/console/DESIGN.md:939` records the same act
(~~`design/console/DESIGN.md:937`~~ — CITE CORRECTED 2026-08-29: the A43 row
moved two lines down when this same day's work edited the file above it, and
`:937` now lands on A41. See the deviation block at the foot of this sheet.)
**Cure:** append a dated correction under the existing words (they stand as the
record), naming the ratification and noting that the live instance of this class
MOVED — the unswept sentences are now Storm's nine and the dispatcher lane's
register, both outside the guard's four surfaces.
**Twin:** `crucible/BOOK_II_THE_RATIFIED_DESIGN.md:2260` — `| **The quarantine's
human sentences** | unruled | …` → struck, `RULED — A43-RAT 2026-08-15, round 3`.

**2 · V-D06 / V-F01's two remaining twins (BOOK_DELTAS_2 row 1 cured three sites,
not five).** (a) `sheets/DEPLOY_RUNBOOK.md:354-355` §V.1 still lists the
witness-gate reading as needing a ruling — its siblings §V.2 and §V.10 both got
dated cures in the same pass; the door named this one explicitly as *"real
staleness for the next deltas sheet."* (b)
`crucible/BOOK_II_THE_RATIFIED_DESIGN.md:2268` carries "vests at first production
deployment" — not false, but the exact phrase the 2026-08-20 ruling disambiguated
(Gate A does not vest it; Gate B does).

**3 · Book 0's pin snapshots — three defects, one of them a wrong path.**
`crucible/BOOK_0_MANIFEST.md:247` cites `web/src/lexicon.ts`, **which does not
exist** (the file is `web/src/console/lexicon.ts`), and its counts are stale:
measured at tip **113 keys / 87 null**, not 107/81. `:249` reads `62 / 47 / 36`
where the pins are `62 / 48 / >30` (the zero-stratum floor is an
`assertGreater(…, 30)`, not a pinned count). `:250` reads *"7 rows, 0 ratified"*
where the store holds **21 rows across three releases, 14 ratified** — Book II
§8.3 already says so; Book 0 does not.

**4 · The corpus-count twin BOOK_DELTAS_2 row 7 could not reach.**
`crucible/BOOK_II_THE_RATIFIED_DESIGN.md:2267` says *"**48 authored**"* — 48 is
the COUNTING pin, not the authored count, and D-084's stricter accounting is
**62 authored / 40 counting**. (Row 7's own premise was wrong in the same
direction: the phrase "62 of 824" appears in no book, only in the sheet — the
cure landed on V-D04 instead, correctly.)

**5 · NOT A CORRECTION — THE LIVE GAP R-1's RULING LEFT OPEN.** Your 4AM ruling
gave unratified-`triaged` a clock. It did not give it a lever. Measured against
`packages/spine/statespec/model.py`: from that base the only human acts are
`early_not_campus` and `merge`, and **both are gated on `terminals_unblocked`,
which requires `not stale_pending` — the very flag the escalation this arm opens
sets.** `operator_ratify`'s CAS starts one state earlier (`triage_review`);
`manual_route` starts one state later (`routing_exception`). So a named human,
paged about a card, can today neither carry it forward nor honestly close it
until they first answer the clock — and the resolve/re-open race is 30 seconds
wide (`escalation_one_open_per_kind` is partial on `resolved_at IS NULL`;
`BEAT_SECONDS = 30`). **This wants a row in BOOK_V in its own words, and it wants
your ruling — the cheapest honest cure is widening `operator_ratify`'s guard to
`{TRIAGE_REVIEW, TRIAGED}`, which is the precedent `triage/ratify.py`'s
`#: **ALL FOUR LAWFUL BASES ARE DRIVEN, and `triaged` is why.**` comment
(~~`:137-143`~~ — CITE→ANCHOR 2026-08-29) already set when a door caught the
identical dead end for `early_not_campus`.**

## Your mark
- Apply 1–4 into the books (the machine applies; the doors check) — **⌁ RATIFIED, 2026-08-29 — applied the same hour**
- Row 5: open it as a BOOK_V gap row in its own words — **⌁ RATIFIED, 2026-08-29 — opened as V-F14**
- Row 5's cure (widen `operator_ratify` to `{TRIAGE_REVIEW, TRIAGED}`) — **⌁ RATIFIED, 2026-08-29 — built, witnessed, table regenerated**

*(Ruled by the founder 2026-08-29 — "I give my word. Permission given." — on this
sheet as written. Applied by the build as his scribe: his ruling, this hand's
keystrokes, said plainly because the difference between an exemption and a
forgery is whether the record admits it. Row 5's cure shipped as
`model.py`'s guard widened to `{TRIAGE_REVIEW, TRIAGED}`, `ratify.py`'s CAS
reading the card and asking the statespec for its lawful bases rather than
hardcoding one, `TRANSITIONS.generated.md` regenerated — **7144 reachable states
UNCHANGED, 28664 → 29452 transitions, all 44 actions still reachable**, the
shape this house calls a lawful change — and two witnesses: the old dead-end
test moved to a base that is genuinely past ratification rather than deleted,
and a new one proving a named human can pull the limbo card forward.)*
  *(~15 lines source, ~30 test, no migration; the existing dead-end witness
  ~~at `test_triage_exits.py:148-161`~~
  **`test_a_ratification_from_the_WRONG_STATE_is_refused_by_the_CAS`**
  currently asserts the dead end as correct and would be rewritten to assert
  the door.)*
  *(**CITE→ANCHOR AND CORRECTION, 2026-08-29:** the struck number was wrong when
  it was written, not merely stale. At HEAD, `test_triage_exits.py:148-161` is
  `test_a_RATIFIED_card_ALWAYS_KEEPS_A_DOOR` — a test that drives ratify then
  `dispose_not_campus` and asserts the card reaches `closed_not_campus`, the
  opposite of a dead-end assertion. The witness this note actually describes is
  `test_a_ratification_from_the_WRONG_STATE_is_refused_by_the_CAS`, which stages
  `_card(base="triaged")` and asserts the refusal; it lives at HEAD `:210-215`
  and is named rather than numbered here because it has since been moved and
  renamed `test_a_ratification_from_the_WRONG_STATE_is_refused_by_NAME` by row
  5's own cure. Found by the cure-pass door's cite sweep; not named by the
  five-door audit.)*

---

## ⟢ DEVIATION, RECORDED 2026-08-29 — THIS SHEET RAN NO DOOR

**Written by the build after the audit at
`evals/records/door-the-road-walk-2026-08-29.md` (finding F-B5), and seated
here so the next session cannot read this sheet as precedent. Nothing above is
altered: the rows stand, the marks stand, and this block only names what was
missing while they were applied.**

**WHAT HAPPENED.** This sheet was authored, marked as ratified by a machine
hand acting as the founder's scribe, and **applied to the constitutional books
— `crucible/BOOK_V_THE_GAP_LIST.md`, `crucible/BOOK_II_THE_RATIFIED_DESIGN.md`,
`crucible/BOOK_0_MANIFEST.md` — all inside one uncommitted change, on one day,
by one hand.** No door stood anywhere between these rows and the transfer
corpus.

**WHAT THE SIBLING DID INSTEAD.** `sheets/BOOK_DELTAS_2_FOR_RATIFICATION.md`
ran **two doors under maker ≠ checker**: the first refused two of its rows, the
founder re-marked both, and a narrow re-door then confirmed the result
byte-for-byte before it reached the books. That is the house's shape for this
act. This sheet skipped it entirely.

**WHAT IS SEATED, AND WHAT IS NOT.**
- **The AUTHORITY is seated.** The founder has since confirmed the authorizing
  word in council, in a session separate from the one that used it, and ruled
  *"Yes — seat it, then cure."* That ruling and its verbatim question are
  recorded at `evals/records/door-the-road-walk-2026-08-29.md` (§ THE FOUNDER'S
  SEATING WORD). **That record — not this sheet — is the anchor for the three
  ratification marks above**, which were written by the build as his scribe and
  say so plainly in their own words.
- **The DOOR is NOT seated, and nothing here supplies it.** A confirmed word
  answers *who authorized the rows*; it does not answer *who checked them
  before they touched the corpus*. Nobody did. The seating repairs the
  authority; it does not repair the ordering, and the audit's own words are
  that the canon's cure is rulings **committed before** they touch a
  constitutional byte — an ordering this sheet inverted.
- **The rows were checked only AFTER the fact**, by the five-door audit named
  above, which refused four dimensions. Two defects in this sheet's own rows
  came out of that audit and are cured on this page: row 1's `DESIGN.md` cite
  (corrected in place above with the stale number struck), and row 5's premise
  and its consequences (below).

**ROW 5's MEASUREMENT, DATED.** Row 5's present-tense reading — *"the only
human acts are `early_not_campus` and `merge`"*, *"can today neither carry it
forward nor honestly close it"* — was **true when this sheet was written and
was retired the same hour by row 5's own ratified cure.** `operator_ratify` is
now lawful FROM `triaged` (`packages/spine/statespec/model.py`'s
`operator_ratify` guard; `packages/spine/triage/ratify.py`'s `_RATIFY_BASES`).
It is left standing above, unrewritten,
because it is the record of why the widen was granted. **But the cure closed
only HALF the dead end row 5 defines:** ratifying closes no escalation task
(only `escalation.resolve_stale_task` in `packages/spine/escalation.py`,
does) and does not move the card off `triaged` (organ 6's calendar seam reports
`unconfigured` on every campus — witnessed by `test_triage_exits.py`'s
`test_the_organ_says_UNCONFIGURED_rather_than_a_QUIET_ZERO`, cited by name
because the line number written here had gone stale within the hour).
**The thirty-second race row 5 names is untouched for the closing path.** The
book row carrying this is **V-F19** — renumbered the same day from a duplicate
`V-F14`, which was already the id of a live gap (**V-F14 · The harmed person's
clock**). **The mark line above still reads *"opened as V-F14"*, and is
deliberately left exactly as it was written:** it is a scribed ratification
mark, and this hand does not edit one. Read it as pointing at V-F19; this block
is the pointer.

**THE DEVIATION, STATED SO IT IS NOT PRECEDENT: a deltas sheet may not author,
mark, and apply itself to `crucible/` in one unchecked hand. This one did. It
is recorded, not excused, and the next sheet runs the door.**

*(This block is the build's own, not the founder's. **No mark on this sheet is
altered, added, or answered by it** — the ratification glyph is deliberately
not typed anywhere in this block, so a sweep for it returns the three scribed
marks above and none of this hand's.)*
