# A43_PANEL_SENTENCES.md — the two panels' sentences, for your hand

*Founder ruling **P-6**, the omnibus sitting, 2026-08-15 (`A40-PROMPT-RAT
2026-08-15`): **"ONE SHEET, BOTH PANELS"** — the refusal panel's sentences and
the quarantine card's, drafted together and ruled in one sitting. The drafting
is mine; the sitting is short.*

Companion to `design/console/DESIGN.md` §11-A42 (the quarantine card's held
list) and §11-A31/A32 (the two ceremonies already flagged and never ruled).
**Nothing on this sheet is a proposal to change the product's behaviour.**
Every row is words on a surface that is already live.

> # ⚡⚡ RETURNED AND FULLY RULED — 2026-08-15, three rounds, nothing struck
> **Cite for every entry: `A43-RAT 2026-08-15`.**
> **ROUND 1 — the four atoms RULED AS CLASSES (F1's scope settled: the class,
> all five ceremonies):** Row 1 — his two drawn forms stand untouched; the
> three acts he did not draw UNIFY on `<past-participle> by {name}` (*closed
> by · refused by · re-admitted by*); the rule: drawn present-tense where he
> drew it, participle-by for every act he did not. Rows 2/3/4 — ratified as
> classes (the reason-well shape, the hold pattern WITH the deliberate
> `& send` drop, the no-seat lead + five tails).
> **ROUND 2:** Row 6 — the terms clause CUT (*"A refusal ends this notice. It
> can never be signed or sent afterwards."* — terms carries permanence, the
> weight-note keeps the consequence). Rows 5/7/8 ratified. Rows 9/12/22 — the
> fallback family ratified AS ONE CLASS, as they are. **F3 RULED (a): the
> mono voice speaks THE MACHINE'S CLASSIFICATION, whoever worded it** — the
> practice since R4a, now his ruling; the four mono slots ratify with rows
> 15–18.
> **ROUND 3:** Rows 10–23 ALL RATIFIED (incl. the aria-label and the 401
> sentence no register carried; §11-A42's held list is brought level in the
> seating act). **F2: the sign panel + last inch (~20 sentences, incl. the
> Recipient/Reporter noun divergence) DOCKETED as A43's second half.** **THE
> GUARD: ALL FOUR TEETH** — presence · cite-shape · authority · bounded
> totality with its residual disclosed.


---

## THE LAW OF THIS SHEET

1. **Every candidate below is mine, not yours.** These are `BUILD_AUTHORED`
   sentences — chrome in your drawn grammar, not wire words, so R8's lexicon
   does not reach them and the A35 sitting never saw them. They stay marked
   until your hand touches one.
2. **Your word replaces mine wherever you touch it.** Strike (**S**), rewrite
   (**R**), ratify (**✓**) — all three are answers. A rewrite is not a
   correction of me; it is the only authorship this surface admits.
3. **A ratified entry gets your cite `A43-RAT <date>`**, in the same place a
   drawn sentence carries its `L###`. §5 says what then checks it.
4. **⚠ THE ONE PLACE THIS SHEET IS NOT A35, AND IT CHANGES WHAT AN UNTOUCHED
   ROW MEANS.** On A35, an untouched row stayed `null` and the surface fell
   back to the machine's own word — honest-ugly, safe. **There is no machine
   word behind any sentence here.** These are not translations of a wire
   literal; they are the panel's own chrome. So:
   - **An untouched row KEEPS RENDERING EXACTLY AS IT IS, still marked
     `BUILD_AUTHORED`.** That is the safe direction here, and it is the only
     one: silence cannot make a button lose its label.
   - **A STRIKE is therefore not free, and on some rows it is not available.**
     Striking `Hold to refuse` leaves the gravest button in the room with no
     word on it. §5.1 says *"every `.fill` that sends carries one, and it names
     the signer"* — the accountability line is not optional. §5.2 says the
     weight-note *"is not optional"*. A struck `.reasonlabel` leaves a typed
     input with no label at all. **So on rows 1, 2, 3, 7 and 10 the answer is R
     or ✓; an S there is a request for a replacement, and I will ask for one
     rather than ship a bare atom.**
5. **Where the live sentence is already right, my candidate is the live
   sentence, and I say so** — *unchanged, for your cite*. **Twenty-one of the
   twenty-three rows are that.** This sheet exists to give them your authority,
   not to churn them; two rows ask you to move a word and both say why.
6. **A ruling that is not a wording gets flagged, not guessed** (§3). Four
   sit there, and one of them (the scope) is answered by Round 1's first
   question rather than asked separately.
7. Fictional register only. No candidate names a real person, place or
   institution.

---

## §0 · THE MEASUREMENT

### 0.1 · What was measured

Every user-visible string in `web/src/console/CaseRoom.tsx`'s `RefusePanel`
(lines 516–652) and in all of `web/src/console/Quarantine.tsx` — including
the branches a happy path never renders: no-seat, disabled, server-refused,
401, non-JSON body, and the row that offers no act at all. The two panels'
three live siblings (`SignPanel`, `ResolveAct`, `FreezeSwitch`) were measured
too, because four of the rows below are **one atom worded four different
ways** and a ruling on one is a ruling on the class (§21 CLASS-EDIT).

### 0.2 · The slots, and which voice each one actually is

The three-voices law (§4) is enforced by the **face**, and the face is the CSS
class — so this is measured off `console-shell.css`, not off intent:

| Slot (class) | Face | Voice |
|---|---|---|
| `.theact h4` | Switzer 600/18px `--ink` | **1 · calm** |
| `.terms` (`b` → `--ink` 600) | Switzer `--fs-note` `--ink-soft` | **1 · calm** |
| `.reasonlabel` | Switzer `--fs-meta` `--ink-muted` | **1 · calm** |
| `.fill` label | Switzer 600/15px on `--acc` | **1 · calm** |
| `.fill small` | 500/10.5px `--on-acc-soft` | **1 · calm** (the accountability line) |
| `.wnote` (`b` → `--ink` 600) | Switzer 12.5px `--ink-muted` | **1 · calm** |
| `.wnote .wmeta` | **mono, UPPERCASE, `.06em`, `--struct-text`** | **3 · honest-machine** |
| `.unsigned` | Switzer `--fs-note` `--ink-soft` | **1 · calm** |
| `.refused` | `--warn-text` | **2/3 · attention, never alarm** |
| `.esccalm` | Switzer `--fs-body` `--ink-soft` | **1 · calm** |
| `.escrefused` (+ `.qqueued`) | `--warn-text` `--fs-caption` | **3 · a limit admitted** |
| `.escwhat` | **mono 600, UPPERCASE, `--struct-text`** | **3** |
| `.esckick` | **mono, UPPERCASE, `--struct-text` → `--warn-text` when the lane earns it** | **3** |
| `.escwho` | **mono 600 `--ink`** | **3** — and this is the one slot on the card that is *not* on this sheet |
| `.escmeta` | Switzer `--fs-caption` `--ink-muted`, mono spans inline | **1**, with **3** inline |

**⚑ The measurement that surprised me: four of these slots put MY English into
the MACHINE's face.** `.wmeta`, `.escwhat`, `.esckick` and `.termsmeta` are
mono/uppercase — §3.1's *"JetBrains Mono speaks only what the machine
produced"* — and every word in them on these two panels is mine, not the
machine's. `DESTROYED` and `EMERGENCY LANE · DESTROYED` render as the machine's
own classification; the machine composed neither string. That is **flag F3**,
and it is a ruling, not a wording.

### 0.3 · What is machine-composed and is therefore NOT on this sheet

- **`Quarantine.tsx:315` — `{q.reason}`**, the machine's own recorded sentence
  for why it destroyed the row (`undrainable intake_overflow row: KeyError`,
  `queue row names no usable source_channel`, `human-act literal without its
  human: <literal>`). **Ruled by C5-8 and held by
  `test_console_design.py::test_the_MACHINE_COMPOSED_reason_stays_in_the_MACHINE_VOICE`:**
  verbatim, in `.escwho`, never mapped and never glossed, because the
  operator's whole job is judging whether that claim is TRUE about the payload
  it filed. **Not a candidate. Not on this sheet. Nothing below touches it.**
- **The mono spans beside it** — `claimed_channel`, `claimed_tier`,
  `claimed_lane`, and `age()`'s `3d` — the wire's own values.
- **The server's `detail`** on any refusal. Both panels render it unnarrowed
  (§7.3: mark + reason). Only the *fallback* used when a response carries no
  `detail` is mine, and that is rows 9 and 12.
- **`{seat.display_name}`** inside the accountability lines — the session's,
  from the signed cookie.

### 0.4 · The two reads are gated differently, so the branches differ

- `GET /api/console/quarantine` is **behind `require_operator`** (C4-3), so its
  401 is an ordinary answer and row 21's sentence is the one a signed-out
  browser actually meets. `ReadmitAct`'s `.unsigned` (row 4) is reachable only
  when the seat goes while the page is open — the file says exactly that.
- `GET /api/console/cards/{card_id}/notices` is **open** (`console_api.py:702`
  carries no `require_operator`; the two acting routes do). So the refusal
  panel's `.unsigned` sentence is fully reachable by anyone with the link, and
  it is the sentence that tells them the seat is the price of the act.
- **Neither panel changes a word in its disabled or holding state.** The button
  label, the accountability line and the weight-note are identical
  before a reason is typed, during the 900ms hold and while the request is in
  flight. Nothing anywhere says "refusing…" or "putting back…".
- **Neither panel has a success sentence.** A landed refusal re-reads the wire;
  the notice comes back `rejected`, `REFUSABLE` no longer admits it, the panel
  disappears and the kicker says **refused signature** — *your* word
  (`A35-RAT 2026-08-14`). A landed re-admission drops the row and shows the
  `overflowed` note only when the cap had no room (row 23). **The build writes
  no "you did it" sentence on either surface**, which I believe is right and
  am recording rather than assuming.

### 0.5 · DESIGN.md §11-A42 vs the file — the reconciliation

A42's held list is **accurate in every quote it makes** — I checked each one
against the source, including the weight-note's period and the interpolation
points. **No listed sentence is missing from the file, and no file sentence
contradicts its quote.** The drift is one-directional: **the register
under-enumerates by three.**

| A42 lists | In the file | Status |
|---|---|---|
| the count line *"N destroyed · never became a report"* | `:457-459` | ✅ exact |
| the kicker *"destroyed"* / *"emergency lane · destroyed"* | `:306-308` | ✅ exact |
| the meta's *"the payload names no channel"* | `:320-322` | ✅ exact |
| the meta's *"destroyed &lt;age&gt; ago"* | `:330-332` | ✅ exact |
| the act's label | `:230-232` | ✅ exact |
| its button *"Hold to put it back"* | `:260` | ✅ exact |
| its accountability line | `:263-265` | ✅ exact |
| its weight-note, both halves | `:273-278` | ✅ exact |
| the calm | `:449-451` | ✅ exact |
| the un-readmittable line | `:343-346` | ✅ exact |
| *"the amber read-failure"* (singular) | `:421-424` **+ `:386-387` + `:390` + `:403`** | ⚠ **four distinct sentences named as one** |
| the `overflowed` note | `:438-441` | ✅ exact |
| — | **`:222-225` the `.unsigned` sign-in sentence** | ⚠ **absent from the list** |
| — | **`:415` the section's `aria-label`** | ⚠ **absent from the list** |

The `.unsigned` line is the near-miss: A42's *built* column names it as an atom
taken from `Escalations.tsx`, and its *held* column then forgets it — the atom
is his, the words in it are mine (*"Sign in to put this back."*). The
`aria-label` is the surface's NAME for a screen-reader user and appears
nowhere in the register at all.

**Recommended, not done here:** when this sheet returns, §11-A42's held list is
brought level with the file in the same act (it is your ruling surface; a
register that has quietly fallen behind is the exact class
`test_console_lexicon.py` exists to refuse one layer down). This arc changed no
existing file.

### 0.6 · The precedent column's authorities — a correction I owe

Each row cites its nearest precedent, and the precedents are **not all of one
kind**. I mark which:

- **DRAWN** — a line of `design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html`
  (533 lines). The strongest authority: `test_console_lexicon.py` reads that
  HTML and refuses a cite whose line does not carry the words.
- **RATIFIED** — `A35-RAT 2026-08-14`, recorded in §11's own register.
- **FLAGGED** — mine, on your ambiguous register (§11-A31, §11-A32, §11-A42),
  asked and never ruled.
- **UNFLAGGED** — mine, in no register anywhere.

**The brief that opened this arc said the sign panel's and the last inch's
language were "both his-ratified". That is true of their LEXICON words and
false of their CHROME.** `SignPanel` and `ResolveAct` carry ~20 build-authored
sentences between them; two of `ResolveAct`'s are flagged at §11-A31 and the
rest are unflagged. So where a row's precedent is a sibling panel's wording, it
is a *consistency* precedent, not an *authority* — and I say which at the row,
because leaning on my own unratified prose as if it were yours is the exact
move this sheet exists to stop.

---

## §1 · THE SHEET — 23 rows

`⌁` = your mark. Strike (**S**) · rewrite (**R**) · ratify (**✓**).
**On rows 1, 2, 3, 7, 10 an S owes a replacement** (law 4).

### Group I — THE FOUR CEREMONY ATOMS · one row = one atom, every live wording of it

*These reach past P-6's two panels by construction: the atom is shared, and
wording it differently on two of four surfaces is how a grammar forks. Round
1 asks each as a class; the first answer settles the scope (flag F1).*

| # | Atom | The four live wordings | Nearest precedent | My candidate | ⌁ |
|---|---|---|---|---|---|
| **1** | `.fill small` — the accountability line | **yours ×2:** `signs {name} · reason required · sealed` (`CaseRoom:433`) · `signs {name} · reason required · recorded as an episode` (`ConsoleShell:459`) — **mine ×3:** `closes as {name} …` (`Escalations:231`) · `refuses as {name} …` (`CaseRoom:616`) · `re-admitted by {name} …` (`Quarantine:263`) | **DRAWN** L304 `signs R. Okafor · reason required · sealed`, and §5.8 draws it a second time for the freeze throw | **rewrite, and it does not touch either of yours:** the three acts you did not draw unify on `<past-participle> by {name}` → *closed by · refused by · re-admitted by*. Two of my three already read `as`; one reads `by`; §2.1 has the measurement. | S / **R** / ✓ |
| **2** | `.reasonlabel` — the reason well's question | `Why this notice, …` · `How you reached them, …` · `Why you are refusing, …` · `Why this should not have been destroyed, …` · `Why this campus stops, …` / `Why it is safe to send again, …` (`ConsoleShell:421-424`) — **all six end `, in your words`** | **UNFLAGGED** (all six mine, §11-A32 covers the last two by implication only); the shape is constant across all six | **unchanged, for your cite** — *"&lt;question&gt;, in your words"* already holds six times across five ceremonies, and each filling is the true question of its act. | S / R / **✓** |
| **3** | `.fill` — the hold label | `Hold to sign` · `Hold to close the last inch` · `Hold to refuse` · `Hold to put it back` · `Hold to stop every send` / `Hold to let sends resume` (§11-A32) | **DRAWN** L304 `Hold to sign & send`, L500 `Hold to sign` | **unchanged, for your cite** — *Hold to &lt;what this act does&gt;*, and `Hold to sign` drops your `& send` deliberately: this panel signs and the worker sends. | S / R / **✓** |
| **4** | `.unsigned` — no seat, no act | `…Sign in to approve this notice.` · `…to close this last inch.` · `…to refuse this notice.` · `…to put this back.` · `…to move this switch.` (`ConsoleShell:389`) | **DRAWN** L280 *"asking is free; acting signs your name"* — the lead clause is yours verbatim in all five; the tail is mine | **unchanged, for your cite** — your sentence, then one imperative naming the act that is being withheld. | S / R / **✓** |

### Group II — THE REFUSAL PANEL ALONE (`web/src/console/CaseRoom.tsx`)

| # | Where | Live sentence (mine) | Nearest precedent | My candidate | ⌁ |
|---|---|---|---|---|---|
| **5** | `:570` · `.theact h4` | *Refuse this notice* | **DRAWN** L296 `Tell Cadwell Commons` (an imperative in plain words); **UNFLAGGED** twin `Approve this notice` `:374` | **unchanged, for your cite** | S / R / **✓** |
| **6** | `:576-579` · `.terms` | *A refusal ends this notice. **Nobody is reached**, and it can never be signed or sent afterwards.* | **DRAWN** L300-302's terms row (the send's whole truth before the button) | **rewrite — one clause out:** *A refusal ends this notice. It can never be signed or sent afterwards.* See §2.2: today the panel says *Nobody is reached* **twice**, 50px apart. | S / **R** / ✓ |
| **7** | `:626-628` · `.wnote` | ***Nobody is reached, and this notice ends here.** The hold is the weight.* | **DRAWN** L306 `**143 phones will ring.** The hold is the weight.` — the tail is yours verbatim | **unchanged, for your cite** — the register the whole sheet is written to. | S / R / **✓** |
| **8** | `:629-632` · `.wmeta` | *your reason is sealed on the record under your name — nothing carries it to the drafter* | **FLAGGED** §11-A31's twin *"your claim to have reached them — never a delivery the wire proved"*; **DRAWN** L400's never-claim-more rule | **unchanged, for your cite** — Voice 3 admitting what the act does NOT do. Renders UPPERCASE MONO (flag F3). | S / R / **✓** |
| **9** | `:552` · `.refused` fallback | *the refusal was refused ({status})* | **UNFLAGGED** family: `the approval was refused` `:345` · `the close was refused` (`Escalations:168`) · `the re-admission was refused` (`Quarantine:194`) · `the read failed` | **unchanged, for your cite** — and near-unreachable: it renders only when a response carries no `detail` at all (a proxy page, a 502). §2.4. | S / R / **✓** |

### Group III — THE QUARANTINE CARD · the act (`web/src/console/Quarantine.tsx`)

| # | Where | Live sentence (mine) | Nearest precedent | My candidate | ⌁ |
|---|---|---|---|---|---|
| **10** | `:273-275` · `.wnote` | ***It goes back through the real intake door.** The hold is the weight.* | **DRAWN** L306 (tail verbatim); **FLAGGED** §11-A42 | **unchanged, for your cite** | S / R / **✓** |
| **11** | `:276-278` · `.wmeta` | *the cap and the lexicon decide again — it does not jump the queue* | **FLAGGED** §11-A42; the §11-A31 wmeta precedent | **unchanged, for your cite** — it refuses the one flattering reading available. | S / R / **✓** |
| **12** | `:194` | *the re-admission was refused ({status})* | see row 9 | **unchanged, for your cite** (rule with row 9 as one class) | S / R / **✓** |
| **13** | `:343-346` · `.unsigned` | *Not a queued report — this is a staged event the record could not fold, so there is nothing here to put back through intake.* | **FLAGGED** §11-A42 | **unchanged, for your cite** — it says why the act is absent instead of showing a button that would fabricate a report. | S / R / **✓** |

### Group IV — THE QUARANTINE CARD · the read

| # | Where | Live sentence (mine) | Nearest precedent | My candidate | ⌁ |
|---|---|---|---|---|---|
| **14** | `:415` · `aria-label` | *Destroyed — what the machine could not process* | **UNFLAGGED**, and **absent from §11-A42**; twin `Unreached — the last inch` (`Escalations:383`) | **unchanged, for your cite** — but it is the surface's NAME to a screen reader and nobody has ever ruled on it. | S / R / **✓** |
| **15** | `:457-459` · `.escwhat` | *{n} destroyed · never became a report* | **FLAGGED** §11-A42; **UNFLAGGED** twin `{n} unreached · a named human is owed` | **unchanged, for your cite** — DON'T 5: the count carries its basis. | S / R / **✓** |
| **16** | `:306-308` · `.esckick` | *destroyed* / *emergency lane · destroyed* | **FLAGGED** §11-A42; **UNFLAGGED** twin `unreached` / `high need · unreached` | **unchanged, for your cite** — the loud half is gated on the wire's own lane, never taste. | S / R / **✓** |
| **17** | `:320-322` · `.escmeta` | *the payload names no channel* | **FLAGGED** §11-A42 | **unchanged, for your cite** — a missing claim is SAID, never faked. | S / R / **✓** |
| **18** | `:330-332` · `.escmeta` | *· destroyed {age} ago* | **FLAGGED** §11-A42 | **unchanged, for your cite** — *destroyed*, never *reported*: the enqueue moment is not in the record. | S / R / **✓** |
| **19** | `:449-451` · `.esccalm` | *The machine has destroyed nothing that is still unreconciled.* | **FLAGGED** §11-A42; **UNFLAGGED** twin *"No one is unreached — …"* | **unchanged, for your cite** — §7.1's best state, and shown only on a read that ANSWERED. | S / R / **✓** |
| **20** | `:421-424` · `.escrefused` | *what the machine destroyed could not be read from this seat — {detail}* | **FLAGGED** §11-A42 as *"the amber read-failure"*; **UNFLAGGED** twin *"the last inch could not be read from this seat"* | **unchanged, for your cite** — never the calm, which here would report an unreadable dead-letter as *nothing was destroyed*. | S / R / **✓** |
| **21** | `:386-387` | *no operator is signed in — what a campus destroyed answers only to a witnessed seat* | **UNFLAGGED** (A42 collapses it into row 20); **UNFLAGGED** twin at `Escalations:353` | **unchanged, for your cite** — a 401 said in the surface's own words, because what a reader needs is what to DO. | S / R / **✓** |
| **22** | `:390` / `:403` | *the read failed ({status})* · *the read answered with no record* | **UNFLAGGED** (A42 collapses both into row 20) | **unchanged, for your cite** (rule as one class with row 20) | S / R / **✓** |
| **23** | `:438-441` · `.escrefused.qqueued` | ***it went back into the queue, not onto the desk** — the window was full, so it waits its turn in the law's own order. It is not lost and it did not jump the queue.* | **FLAGGED** §11-A42 | **unchanged, for your cite** — `overflowed` is not smoothed into success. §2.3 has the one thing to know before you rule it. | S / R / **✓** |

---

## §2 · THE CANDIDATES IN FULL — the seven rows that need room

*Twenty-one rows above are **unchanged, for your cite** and need no argument;
they are already the calm register and moving them would be churn. These are
the ones where I am either asking you to move a word, or where something must
be known before you rule.*

### 2.1 · Row 1 — the accountability line: five ceremonies, three grammars

> `signs R. Okafor · reason required · sealed`  ← **yours, L304**
> `signs Dean Rivera · reason required · recorded as an episode`  ← **yours, §5.8**
> `closes as Dean Rivera · reason required · sealed`  ← mine
> `refuses as Dean Rivera · reason required · sealed`  ← mine
> `re-admitted by Dean Rivera · reason required · sealed`  ← mine

**Why they diverged, honestly.** Your drawn form is *verb + name*, where the
name is the subject — *R. Okafor signs*. It reads cleanly for `signs` and
breaks for `refuses`: **"refuses Dean Rivera" reads as refusing the person.**
So the build reached for `as`, and then reached for `by` one file over, and the
gravest atom in the product now carries three grammars across five rooms.

**My first draft of this row proposed one shape for all five —
`<past-participle> by {name}` — and I struck it while checking my own cite.**
You drew `signs <name>` **twice**, not once: L304 for the send, and again in
§5.8's freeze-throw spec, which `ConsoleShell.tsx:459` renders. A "unify
everything" candidate quietly moves two of your sentences to tidy three of
mine. That is the wrong direction on this sheet.

> **My candidate: your two stand untouched. The three acts you did not draw
> unify on `<past-participle> by {name}`** — *closed by* · *refused by* ·
> *re-admitted by*.

The rule it seats is stateable in one line: **the drawn present-tense form
where you drew it; the participle-by form for every act you did not.** It
removes the `as`/`by` split (which is a pure accident of the order the three
were built in), survives any future verb, and changes nothing of yours.

**Ratify as-is instead if you prefer the mixture** — *signs / closes as /
refuses as / re-admitted by* is what ships today and every one of the five is
individually readable. Then the rule is *"whatever the verb wants"*, which is
a real answer; it just needs to be yours rather than mine three ceremonies
deep.

⌁ ______________________________________________________________________

### 2.2 · Row 6 — the refusal panel says "Nobody is reached" twice

Fifty pixels apart, in two different faces:

> `.terms` — A refusal ends this notice. **Nobody is reached**, and it can
> never be signed or sent afterwards.
>
> `.wnote` — **Nobody is reached, and this notice ends here.** The hold is
> the weight.

**The drawn panel repeats too, and that is why this is a judgment and not a
defect report.** L300-306 says `143 people · cap 150` in the terms and
`143 phones will ring` in the weight-note — the same number twice, saying two
different things (the audience, then the consequence). Here both slots say
*the same thing in the same words*.

> **My candidate for the terms row: *A refusal ends this notice. It can never
> be signed or sent afterwards.***

The terms row then carries what only it can carry — **permanence** — and the
weight-note keeps *Nobody is reached*, bold, beside the button, which is where
§5.2 puts the consequence. **Ratify the repetition instead if you want it:** a
grave act stating its consequence twice is not obviously wrong, and the terms
row is the one an operator reads before they have decided.

⌁ ______________________________________________________________________

### 2.3 · Row 23 — the `overflowed` note, and the thing to know before you rule it

> **it went back into the queue, not onto the desk** — the window was full, so
> it waits its turn in the law's own order. It is not lost and it did not jump
> the queue.

Two things bind this sentence and neither is a wording:

1. **It is the ONE path where a named human's act seals nothing.** An
   overflowed re-admission mints no card, and 0002's `card_scope` refuses a
   card-free `quarantine.*` seal — so on that branch the human's act stays on
   the row and never reaches the chain. That is **§11-A42's own open flag,
   yours, pinned by `test_console_quarantine.py::test_an_OVERFLOWED_re_entry_
   SEALS_NOTHING_and_the_LIMIT_IS_DECLARED`.** This sentence is currently the
   only place a person can learn that anything unusual happened.
2. **It must not cross the T1 line you reserved at C4-3** — *what the person
   is told*. It says what happened to the RECORD and stops. Any rewrite that
   reaches toward the reporter crosses a question you have not ruled.

⌁ ______________________________________________________________________

### 2.4 · Rows 9 + 12 + 22 — the `({status})` family, and how reachable it actually is

> the refusal was refused (409) · the re-admission was refused (409) · the
> approval was refused (409) · the close was refused (409) · the read failed
> (500) · the read answered with no record

Every one of these is a **fallback**: the surfaces render the server's own
`detail` unnarrowed and reach for these words only when a response carries no
`detail` at all. FastAPI always sends one, so in practice these render on a
proxy page, a 502, or a body that is not JSON. **They are honest and nearly
invisible**, and my recommendation is that you rule them as one class in one
line rather than six — *"the fallback sentences stay as they are"* is a
complete answer and closes six rows.

⌁ ______________________________________________________________________

### 2.5 · Rows 14, 21 — the two sentences no register has ever carried

> *Destroyed — what the machine could not process* (the section's accessible
> name; a sighted reader never sees it)
>
> *no operator is signed in — what a campus destroyed answers only to a
> witnessed seat* (what a signed-out browser gets instead of the card)

These are on this sheet because I measured them, not because anything asked
for them: §11-A42's list does not carry either. The `aria-label` in particular
is the whole surface's name to a screen-reader user and has never been in
front of you. Both read to me as right; both are mine.

⌁ ______________________________________________________________________

### 2.6 · Rows 15–18 — the card's four machine-face lines, in one block

> `.escwhat` — **8 DESTROYED · NEVER BECAME A REPORT**
> `.esckick` — **EMERGENCY LANE · DESTROYED** / **DESTROYED**
> `.escmeta` — the payload names no channel · destroyed 3d ago

The first two render UPPERCASE MONO. They are my English in the machine's
face, and that is **flag F3** below — the words themselves I believe are
right, and if F3 rules that a build-worded classification may stand in the
mono voice, these four ratify as they are.

⌁ ______________________________________________________________________

### 2.7 · The eleven rows I have not given a block

Rows 2, 3, 4, 5, 7, 8, 10, 11, 13, 19, 20 — **unchanged, for your cite**, with
their precedent in the table and nothing further to argue. If any one of them
is wrong, it is wrong in a way I cannot see, which is what the ⌁ is for.

---

## §3 · THE FLAGS — rulings, not wordings

**F1 · SCOPE: P-6 named two panels, and rows 1–4 are four atoms shared by five
ceremonies — 21 live strings.** `SignPanel`, `ResolveAct` and the freeze switch
use the same `.fill small`, the same `.reasonlabel`, the same `Hold to …` and
the same `.unsigned` — so a class ruling on rows 1–4 either binds all of them
or forks the grammar on purpose. **My recommendation: rule the class.** It costs nothing
extra in the sitting (the four questions are asked once either way) and it is
the only way the four atoms end the day with one authority. *Answered by Round
1's Q1 rather than asked separately.*

**F2 · THE SIGN PANEL AND THE LAST INCH CARRY ~20 MORE UNRATIFIED SENTENCES,
AND THIS SHEET DOES NOT COVER THEM.** Measured, in `CaseRoom.tsx` alone:
*Approve this notice* · *not yet — no human has signed this notice* · *none
recorded* · *Nothing has been dispatched for this notice yet.* · *the wire
proves {state}, no more — never a read* · *Recipient identities are withheld
from this seat* (your L383 says **Reporter** identities, a different noun) ·
*no sealed assessment in this notice's lineage — the consequence cannot be
stated…* · *cap · channel order withheld from this read — not yet on the wire*
· *a to-be-reached count — the audience this signature binds, never a delivery*
· *✕ no case* · *No notice has been drafted on this card yet.* · the confession
line's two tails — plus `Escalations.tsx`'s calm, count line, kicker, 401 and
`.escmeta`. **Two of them are flagged at §11-A31; the rest are in no register
anywhere.** Nothing is blocked by this — every one renders honestly today —
but the true shape of the job is *four panels*, and P-6 bought two. **My
recommendation: rule these two now; docket the rest as A43's second half**,
because a second sitting on already-drafted rows is short and this one should
not grow.

**F3 · §3.1 SAYS MONO SPEAKS ONLY WHAT THE MACHINE PRODUCED, AND FOUR SLOTS
PUT MY ENGLISH THERE.** `.wmeta` (both panels), `.escwhat`, `.esckick`,
`.termsmeta`. This is C5-8's own argument pointed back at the chrome: there,
the machine's composed sentence earned the mono slot *because* the machine
wrote it. Here the reverse case renders. Two readings, and only one is yours:
**(a)** the mono voice speaks *the machine's own classification*, whoever
worded it — which is what `Escalations.tsx` has done since R4a and what A42
built on; or **(b)** §3.1 is literal, and these four slots owe either the
machine's own token or a Switzer face. **I recommend (a), recorded as a
ruling**, because (b) would move `unreached`/`destroyed` out of the register
that makes them scannable — but it must be a ruling, since today it is a
practice nobody stated.

**F4 · §11-A42's HELD LIST IS THREE SENTENCES BEHIND THE FILE** (§0.5). Not a
wording question and not a defect in the card — a register question. It should
be brought level in the same act that seats this sheet's answers. **This arc
edited nothing; the reconciliation is the landing arc's.**

---

## §4 · THE ROUND PLAN — one sitting, three rounds, twelve questions

*A35 took four rounds for 18 rows. This sheet has 23 rows and can be shorter,
because 16 of them are `unchanged, for your cite` and group cleanly.*

**ROUND 1 · THE CLASS (settles rows 1–4 = 21 live strings across 5 ceremonies)**

| Q | Asks | Options I will offer |
|---|---|---|
| **Q1** | **Row 1 · the accountability line** — *and with it, F1's scope* | (a) your two `signs` stand, my three unify on `<participle> by {name}` · (b) ratify the mixture as it ships · (c) rule only P-6's two panels and leave the other three worded as they are · (d) your words |
| **Q2** | **Row 2 · the reason label** | ratify the shape + all six fillings · rewrite the shape · rewrite one filling |
| **Q3** | **Row 3 · the hold label** | ratify all six · rule a shape · restore `& send` on the sign panel |
| **Q4** | **Row 4 · the no-seat sentence** | ratify the five tails · one tail for all · your words |

**ROUND 2 · THE TWO PANELS' OWN WEIGHT (rows 5–8, 10, 11)**

| Q | Asks |
|---|---|
| **Q5** | **Rows 5 + 6** — the refusal's title and terms row, including §2.2's *"Nobody is reached" twice*: cut the clause, or ratify the repetition |
| **Q6** | **Rows 7 + 8** — the refusal's weight-note and its Voice-3 line. The gravest pair on the sheet: what the act does, and what it does not |
| **Q7** | **Rows 10 + 11** — the quarantine act's weight-note pair (the intake door, and *it does not jump the queue*) |
| **Q8** | **F3** — the mono-voice ruling, which decides how rows 15–18 and both `.wmeta`s ratify |

**ROUND 3 · THE READ, THE RESIDUE, AND WHAT GUARDS IT (rows 9, 12–23)**

| Q | Asks |
|---|---|
| **Q9** | **Rows 19–22** — the card's four read states: the calm, the amber admission, the 401, and the two no-record fallbacks |
| **Q10** | **Rows 13 + 23** — the un-readmittable line and the `overflowed` note (§2.3's two bindings named before you rule) |
| **Q11** | **Rows 14–18** — the card's own face: `aria-label`, count line, kicker, the two meta lines |
| **Q12** | **§5's guard shape** — which of the two I build, and **F2**: docket the sign panel + last inch as A43's second half, or leave them |

**Rows 9 + 12 ride Q9 as one class** (§2.4). **F4 needs no question** — it is a
register repair the landing arc owes either way.

---

## §5 · WHAT HAPPENS WHEN THIS SHEET RETURNS — and what guards it

### 5.1 · The seating

1. Every **✓** and **R** takes your cite `A43-RAT <date>` at the sentence, in
   the surface file, in the same place a lexicon entry carries its.
2. Every **S** owes a replacement on rows 1, 2, 3, 7, 10 (law 4); elsewhere it
   deletes the sentence and the slot goes empty, which for rows 6, 13, 14, 21
   and 23 means a fact stops being said — I will name which fact before
   removing it.
3. Untouched rows keep rendering, still marked.
4. §11 gains an **A43** row recording what the sitting settled — the shape
   `test_console_lexicon.py::test_every_RATIFIED_sentence_is_recorded_in_the_register`
   already proves works: the cite in the code is checked against the register,
   so `A43-RAT` cannot become a string any hand types above any sentence.
5. §11-A42's held list is brought level with the file (F4).
6. `npm run gate` + the sharded oracle go green or nothing lands.

### 5.2 · The guard — measured, then recommended

**The lexicon's machinery cannot host these sentences, and the reason is
structural, not stylistic.** `test_console_lexicon.py`'s power comes from a
**derived domain**: it reads the migrations, computes every `<axis>:<literal>`
the six registries admit, and holds the map's keys EXACTLY equal to it. A word
the schema gains goes red naming itself. **Panel chrome has no registry.**
There is nothing to derive a domain from, and putting a chrome sentence into
`lexicon.ts` would go red immediately on its own `extra` assertion — *"THE MAP
CARRIES A WORD NO REGISTRY ADMITS"*. So the map is not the home, and extending
it would break the one guard that works.

**What the existing machinery DOES give, and it is the valuable half:** the
**cite discipline** — `_CITE`, and the two checks behind it. An `L###` is
verified against the locked candidate's actual line; an `A35-RAT` is verified
against §11's register row. That half transplants cleanly.

**What the DOM witnesses give today, measured:** `CaseRoom.test.tsx` and
`Quarantine.test.tsx` between them assert on **fragments** — `'Hold to
refuse'`, `'Asking is free'`, `'re-admitted by Dean Rivera'`, `'not onto the
desk'`, `'the payload names no channel'`. They prove the sentence *renders*.
They prove nothing about *whose* it is, they do not fail when a sentence is
added, and several rows on this sheet (the `aria-label`, the `.unsigned`
sentences, the terms row, every `({status})` fallback) are asserted by nothing
at all.

> **MY RECOMMENDATION: a new sibling, `packages/spine/tests/test_console_panel_sentences.py`,
> with four teeth — the first three cheap and exact, the fourth the one that
> matters and the one that must declare its ceiling.**
>
> 1. **PRESENCE** — every sentence in the table is really in its file. A
>    ratified sentence silently reworded goes red.
> 2. **CITE SHAPE** — every entry carries `L\d{2,3}` or `A43-RAT
>    \d{4}-\d{2}-\d{2}`, and nothing else. (Rows 4 and 7 carry both: your drawn
>    clause and my tail.)
> 3. **AUTHORITY** — `L###` checked against the candidate HTML (the words are
>    really on that line); `A43-RAT` checked against §11's A43 row (the sitting
>    really settled that sentence). Both are `test_console_lexicon.py`'s own
>    checks, re-pointed.
> 4. **TOTALITY, HONESTLY BOUNDED** — a scan of the two files for JSX text
>    nodes and `new Error('…')` / `setRefused('…')` literals, failing on any
>    human-readable string not in the table, **with a count control** (the
>    `found >= 7` idiom the `??` scan already uses, so a regex gone deaf fails
>    loudly instead of passing over nothing) **and its residual named in the
>    docstring**: a sentence assembled from a variable, or concatenated across
>    a branch, is not seen. Named, not claimed closed.

**Tooth 4 is the whole point and I want to be precise about why.** Teeth 1–3
make a list that is *correct*; only tooth 4 makes it *complete*. Without it,
the next build-authored sentence lands on these panels and nothing notices —
which is exactly how the fate row's orphan tail survived R8's whole sweep and
sat on a live surface, unmarked and uncitable, until A35 row 12 retired it.
**A cheaper honest option exists**: teeth 1–3 alone, no scan. It is a real
option and I would take it over nothing — but it buys a table that rots
silently, and the failure it permits is the one this house has already had.

**What I am NOT recommending:** widening `test_console_lexicon.py` itself
(its totality claim is over a closed schema set and chrome would poison it);
asserting these strings from the `.tsx` witnesses (a copy edit would then fail
a behaviour test for the wrong reason); or a lint over every console surface
before F2 is ruled (three of the five ceremonies are not on this sheet, and a guard
that demands cites for sentences nobody has ruled on is a red gate against
your own queue).

---

**Nothing on this sheet is blocking.** All 23 sentences render honestly today,
on two surfaces that behave correctly. What is unfinished is whose voice they
are in — and on the panel where a named human says NO, that is worth one
short sitting.

---

## D10 — bounded routine interface wording, adopted 2026-09-14

This addendum changes the exclusive-authorship rule above and the same rule in
A44 only within the bounds below. The founder selected **“Approve bounded
delegation and W1–W6 (Recommended)”** in the buildout decision session
(consolidated Q2, recorded as answer31). The source packet was
`BUILDOUT-WORDING-DECISION-2026-09-14.md`, SHA-256
`2ec9dda0a3a1a5e6c3e52f0b84558a6fdf78e1ed9ba7547acb6973dc8ce8bff9`.
The candidate was drafted by Codex and adopted by the founder; this is not a
claim of original founder authorship. Initial authority/guard enactment and
merge remain reserved. Existing A43/A44 words keep their actual citations.

Delegated wording is limited to neutral navigation/field labels, loading,
empty and retry states, instructions for an already-authorized interface,
truthful explanations of an existing implementation limit, and accessibility
text with the same meaning. Preserve the design grammar, correct attribution,
plain language and useful recovery. Do not imply attention, delivery, safety,
access, anonymity or completeness that the evidence does not establish.

Covenant/policy meaning, emergency or protective instructions, outward notices,
who decides/approves/receives/reads, approval consequences, legal assurances,
retention/deletion/privacy guarantees, thresholds/calibrated meanings, and
material changes to existing wording about these remain founder-reserved.
Moving a sentence to a server response does not change its authority class.
Uncertain consequential classification returns to the founder while independent
work continues.

`design/console/COPY_CATALOG.json` records each exact source fragment, surface,
authority class, maker, behavioral basis, derived source instances and the
SHA-256 of the complete UTF-8 source. Instances use TypeScript UTF-16 source
coordinates; those coordinates have meaning only with the bound source hash. For delegated entries, the same
two independent feature/cure reviewers explicitly approve classification and
truthfulness. Their ordinary review records bind the entry's exact content
without its review-reference fields; this avoids circular hashes. This adds no
new reviewer role. A catalog or marker never supplies its own review authority.

The safeguard, accepted classes, required evidence, exemptions and acceptance
behavior remain reserved. Compliant routine catalog entries may accompany
ordinary reviewed features after this boundary is enacted. No file-wide
exemption is added. Counts and every authored-source occurrence are derived
per entry and surface; a count cannot be charged to another entry. W1–W6 each
retain their one adopted authored-source occurrence. A changed source hash
invalidates the prior classification evidence, including a new use of a value
whose original declaration did not change.

The proposed v2 safeguard conservatively inventories runtime string/template
literals, regex source and fixed JSX text, wherever declared. It does not try
to interpret JavaScript. Exact code/data/metadata tokens are separately
classified by the same two feature reviewers against every instance and the
entire source context. Existing visible age() machine spans remain described
as machine values under A43 §1, not as invisible code or newly ratified copy.
These technical records grant no authority to introduce, move, hide or alter
user-facing wording. Existing unratified shell/surface dockets remain debts;
review of machine classifications does not ratify them. All new/changed
machine classifications require fresh source-bound semantic evidence. A
maker cannot supply that evidence or count itself as either reviewer.

Runtime/imported behavior and computed output remain feature-review and
behavior-test obligations. The census proves authored-source coverage on its
named files, not whole-program behavior or truth. A new unsupported fixed-copy
mechanism must be made explicit and governed before it can be accepted; a
machine classification cannot be used to excuse hidden copy. Initial v2
safeguard/authority/workflow enactment remains founder-reserved.

### Exact founder-adopted initial copy

The brace expressions below are the existing source bindings for the two
placeholders in the adopted W2; they grant no new data access. All six belong
to `CaseRoom.tsx` and use the marker cite `D10-RAT 2026-09-14`.

| Key | Exact source fragment |
|---|---|
| `review:summary` | `Audience summary` |
| `review:attribution` | `Notice owner: {review.owner_ref}. Criteria version: {review.view.criteria_version}.` |
| `review:limit` | `This view does not show restricted audience details.` |
| `review:reload` | `Reload review` |
| `review:invalid` | `The review could not be verified. Reload it before approving.` |
| `review:unavailable` | `The review is unavailable.` |

The switch/seat/elapsed-time/sign-in entries newly exposed by the syntax scan have no
founder-exact-wording cite from this sitting. They use the delegated lane and
remain unaccepted until both independent semantic reviews exist. The seat-read
product cure preserves authenticated, explicitly unauthenticated, and invalid
or unavailable states. The switch-error correction claims only an error
response, preserving uncertainty about effects. Neither change activates a send
or alters the separate untimed-confirmation amendment.
