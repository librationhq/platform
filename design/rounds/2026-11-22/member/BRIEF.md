# The member pages: design brief for one round

Written 22 November 2026 for the design round the founder chose that day: "I run the member-page round and the console's missing screens as their own lanes now ... For each round: two or three complete, accessible variants on fictional data inside the structure you sealed, checked in a real browser; you choose once per round or strike, and the chosen one is built. Your eye stays the standard." (his decision 7 of 22 November 2026, as recorded in this session's `rulings-2026-11-22-b.md`; the same choice lifts ruling 346's deferral of this round). The round is issue #507.

Three designers each build one complete variant from this brief. Three judges judge the variants by it. The founder chooses once, or strikes.

**Whom the pages are for**, in his words as this round's commission relays them: "I care about the person reporting a problem, the person in harm's way and the human who must act." Most members arrive on a phone. Some are in distress. Some use a screen reader. Some read a language other than English.

**What was read.** The work tree at `[home]`, branch `buildout/ap1-appeal-hit-record`, head `60cad85f` (main at `2320cf0a` beneath it), read only. Line numbers are that tree's. Issue texts were read from this session's saved copies, not from GitHub.

**NOT CHECKED IN A REAL BROWSER.** No browser engine starts in this session. Nothing in this brief, and nothing a variant claims from it, is a measurement of contrast as rendered, target size, focus visibility or reflow. Those are reasoned from the CSS and from token arithmetic. Every variant's result and every judge's verdict carries the same line.

## How to read this brief

1. **Part 1** says what a variant may not change: the founder's sealed structure, the member surface's own laws, and every sentence that is his.
2. **Part 2** lists every screen and every state the round covers. A variant draws all of them or says which it did not and why.
3. **Part 3** is the floor: checks a judge applies to a prototype. A variant below the floor is not judged on the rubric.
4. **Part 4** names three theses. Each designer is given one.
5. **Part 5** is the rubric.
6. **Part 6** lists every point where the inventory needs something his structure or his words do not give. No variant settles one silently.
7. **Part 7** says what this brief could not establish.

A designer reads parts 1.1 to 1.5, 2, 3 and 6 whole, and uses part 1.6 as a table to look words up in; the same table is `check/words.json`, and the states are `check/states.json`.

## The four kinds of words, and the one rule

Every sentence on a member page is one of four kinds. Part 2 marks each.

| mark | what it is | what a variant does |
|---|---|---|
| **SEATED** | The founder seated it. | Uses it byte for byte, in the place it was seated for, with no draft mark beside it. |
| **DRAFT TODAY** | The product shows it today and he has not seated it. | Uses it byte for byte, with exactly the mark the product shows beside it today (stated for each sentence). |
| **BUILDER'S** | A routine label, confirmation or error inside approved behaviour. | May keep it or write another, plain and no longer than 20 words, and lists every one it wrote in its `WORDS.md`. |
| **HIS TO WRITE** | No sentence exists and the sentence is about safety, consent, privacy, rights, an appeal or a promise. | Shows the placeholder exactly as this brief gives it, in square brackets, and writes no sentence. |

The rule: **a variant never writes, rewords, shortens, splits, merges or translates a sentence of the first, second or fourth kind.** That includes a heading, a button, a link, an `aria-label` and text hidden from sight. A slot (`{place}`, `{owner role}`, `{campus}`, `{policy}`, `{code}`, `{minutes}`) is filled only from the fictional cast below. Where a sentence would be untrue of a state, the variant does not repair it: it shows it and marks the place FOR THE FOUNDER'S REGISTER.

Where he seated words for a moment and the product shows a draft for the same moment (part 6, R-13), the variant shows what the product shows, and beside it, in a register note, his seated words.

## What a variant hands in

So that the checks of part 3 can be applied to it, a variant is a folder holding:

1. `pages/<state id>.html`: one standalone page for each state of part 2, named by the state's id (`pages/M-11.a.html`). Each is the page as a member would be served it, complete with scripts off. States reached by an act are joined by ordinary links and forms, so the walk works without script.
2. One local stylesheet, or styles inside each page. Nothing is fetched from a network: no font, script, image or style from another host.
3. `index.html`: the board. Every state by id, in the order of part 2, with the route between states. A state not drawn is listed with the reason.
4. `REGISTER.md`: every place the variant marked FOR THE FOUNDER'S REGISTER, by the R number of part 6, and any new point it found, numbered `V-01` onward.
5. `WORDS.md`: every BUILDER'S word the variant wrote, with the page it stands on.
6. `CHECK.txt`: the check tool's output for the folder (part 3), ending with the line `NOT CHECKED IN A REAL BROWSER (contrast, target size, focus visibility and reflow are reasoned from the CSS, not measured)`.

Inside a page, four attributes let a judge and the tool find things. They change nothing a member sees.

| attribute | on | meaning |
|---|---|---|
| `data-w="<id>"` | the element whose whole text is one sentence of part 1's register | The tool checks its text against the register, byte for byte apart from white space, with slots filled. |
| `data-w="NEW"` | an element whose text is a BUILDER'S word the variant wrote | The tool lists it. |
| `data-his="H-nn"` | the element holding a HIS TO WRITE placeholder | The tool checks the bracket form. |
| `data-register="R-nn"` | a note that reads `FOR THE FOUNDER'S REGISTER`, the number, and one line | Set in the mono voice so that nobody takes it for page content. |

## The fictional cast

Every variant uses the same cast, so that the founder compares designs and not data. All of it is the product's own fixture data. Nothing else may appear: no real person, place or institution, no address outside `example.edu`, no number outside 911 and `555-01xx`.

| slot | values | source |
|---|---|---|
| `{campus}` | `Meridian Ridge University (synthetic)` | `db/migrations/0001_tenants_and_rls.sql:64` |
| `{place}` | `Aspen Hall` · `Cedar Library` · `Aspen Hall, level 2` · `Aspen Hall lobby` · `Aspen west entrance` | `db/migrations/0032_the_synthetic_campus_graph.sql:67-72` |
| `{owner role}` | `Doors and access duty desk` · `Vertical transport duty desk` · `Grounds and lighting duty desk` · `Mechanical utilities duty desk` · `Facilities on-call (after hours)` · `Campus access coordinator` | `db/migrations/0032_the_synthetic_campus_graph.sql:80-90` |
| `{policy}` | `retention/v0:notice-delivery (fictional)` | `packages/spine/tests/test_appeals.py:69` |
| emergency numbers | `911` · Campus Safety `555-0199 (demo)` · Campus Facilities `555-0100 (demo)` | `web/index.html:11-12`, `:33` |
| a web reporter | `wren@example.edu` | `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md:40` |
| a texter on no roster | `+15550159` | `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md:42` |
| members with a contact on file | `loop-wren@example.edu`, `+15550151` · `loop-okafor@example.edu`, `+15550152` · `loop-nadia@example.edu`, `+15550153` · `loop-tam@example.edu`, `+15550154` | `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md:36-39` |
| `{code}`, `{minutes}` | six digits · `10` | `exchange/PROVISIONAL_SETTINGS.md:32` ("six digits, ten minutes, five attempts per fifteen minutes") |

A member page never shows a seat's handle. The handles of the registry (`dean-rivera`, `ops-lead`, `r-okafor`, `shield-officer`, `shield-backup`) appear on no page of a variant.


---

# 1. WHAT IS SEALED

Quotations drop the source's bold and italic marks. No word is changed. Each was checked against its file and lines by the program that built this brief.

## 1.1 Whose structure it is, and what it draws

The sealed structure is the console's. "Status: LAW. The founder locked the console design on 2026-08-11 — "Locked — build it"" (`design/console/DESIGN.md:3-4`), on `design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html` (533 lines; `L<n>` below cites it).

"The structure is the founder's and is SEALED. Nothing here invents a screen, a control, or a hierarchy the candidate does not draw. Where the candidate is silent or self-contradictory, this file says AMBIGUOUS, records my reading, and flags it for his eye — it never quietly decides." (`design/console/DESIGN.md:13-16`) This round keeps that rule and gives it this round's phrase: FOR THE FOUNDER'S REGISTER.

Three facts bound how that structure reaches a member page. A designer holds all three.

1. **The candidate draws no member page.** Its six screens are the operator's: "Screens: 1 CALM · 2 STORM · 3 THE CASE-ROOM · 4 THE LEDGER · 5 MOBILE · 6 MOTION & INTERACTION. Dark primary; light derives." (`design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html:19-20`) Its two phone frames show the console in an operator's hand (L460-L485), and the phone frame itself is scaffolding: "These classes exist only to present six screens on one page and must not be built" (`design/console/DESIGN.md:728-730`).
2. **The design law governs the console's surface.** "This file governs the surface only. It cannot license a surface that overstates what the spine did" (`design/console/DESIGN.md:21-23`). The member surface has its own small sheet, which calls itself a seed: "Design tokens — DERIVED from the Libration Design System lineage" (`web/src/tokens.css:1-4`), "This is a minimal seed CITING its source, not a copy — the full DS integration is its own later work, tracked in the ledger." (`web/src/tokens.css:3-4`)
3. **How the two relate was left to this loop.** Under "WHAT THE DESIGN LOOP DECIDES (yours)": "The console's relationship to the PULSE member app (shared design language, distinct audiences)." (`CONSOLE_VISION.md:119-120`) And the design law's own register says of the one place the two sheets already touch: "the answer decides whether the console theme leads the app or is scoped inside it" (`design/console/DESIGN.md:913`).

So, for this round: **every variant is drawn in the sealed grammar** (the five laws, the tokens, the type ladder, the atoms, the states, the motion and the DON'Ts below), because that is "the structure you sealed". **Nothing the candidate does not draw is added without a register mark.** That the sealed grammar is the member surface's grammar at all is itself the first register point (R-01, R-02), stated on every variant's board.

## 1.2 The laws a variant may not change

| # | the law | where |
|---|---|---|
| L1 | "Darkness means all is well; illumination means deviation." (`design/console/DESIGN.md:35`) "Light is a signal, spent only where something deviates." (`design/console/DESIGN.md:35`) | also L12 |
| L2 | "Chroma is earned by state — never by decoration, never by taste." (`design/console/DESIGN.md:36`) "Teal only for the sealed record; amber for attention; alarm-red only for truth-of-breakage. A surface with nothing wrong is monochrome." (`design/console/DESIGN.md:36`) | also L13-14 |
| L3 | "Interaction is carried by INK, not hue." (`design/console/DESIGN.md:37`) "focus is an ink ring" (`design/console/DESIGN.md:37`) | also L15 |
| L4 | "Elevation is light, never a border." (`design/console/DESIGN.md:38`) "Hairlines separate within a surface; they never draw a box around one." (`design/console/DESIGN.md:38`) | also L16 |
| L5 | "Two voices, minimal words." (`design/console/DESIGN.md:39`) "Switzer speaks every human word; JetBrains Mono speaks only what the machine produced. Always the fewest words that are still true." (`design/console/DESIGN.md:39`) | also L17-18 |

**The three voices, and who may raise theirs.**
- The calm voice: "It narrates in whole sentences and never lists when it can say." (`design/console/DESIGN.md:304-305`)
- The safety voice: "It earns --warn-text and --warn-wash and nothing more — it never takes alarm-red, and it never takes size" (`design/console/DESIGN.md:314-317`). "Urgency is carried by band, position, and word order — never by scale." (`design/console/DESIGN.md:316-317`) Its fixture is the safety line: "This is the surface half of §5.1a; it stands above everything, always, on every route." (`design/console/DESIGN.md:321-322`)
- The machine voice owns provenance, meta and refusal, in mono (`design/console/DESIGN.md:324-330`).
- "No two voices ever compete for the same block." (`design/console/DESIGN.md:337-339`)

**Truth on the surface.**
- "LAW — presumed ≠ confirmed, on the surface." (`design/console/DESIGN.md:445-446`) A presumed claim leans (italic), carries a dotted line, and says the word.
- "LAW — a withheld thing says it is withheld, and why. Never an absence, never a blank." (`design/console/DESIGN.md:453-454`)
- A correction stands beside what it corrects: "The original is never removed." (`design/console/DESIGN.md:512-514`)
- "LAW: gravity folds down and slows down." (`design/console/DESIGN.md:482-484`) What the candidate folds is a grave act (L404-L413). It folds no fact.
- "LAW: mobile removes structure, never honesty." (`design/console/DESIGN.md:747-749`) "nothing shrinks below legibility" (`design/console/DESIGN.md:741-743`).

**States.**
- Empty: "Never invent filler to occupy the space." (`design/console/DESIGN.md:652-653`)
- Loading: "Loading — materialize, never spin" (`design/console/DESIGN.md:655`); "never a full-page spinner, never a skeleton that mimics content that may not exist" (`design/console/DESIGN.md:663-664`).
- Refusal: "Refusal — a fact with a reason, never a silent drop" (`design/console/DESIGN.md:669`); "Alarm-red is reserved for breakage — a refusal is not breakage." (`design/console/DESIGN.md:676-677`)
- Sealed: a new seal ticks once, 320 ms, in seal-teal (`design/console/DESIGN.md:679-683`).

**The eleven DON'Ts** (`design/console/DESIGN.md:755-784`), each binding: "No decorative chrome." (`design/console/DESIGN.md:755`) "No unearned chroma." (`design/console/DESIGN.md:758`) "No hue for interaction." (`design/console/DESIGN.md:761`) "No soft claims — presumed is never confirmed." (`design/console/DESIGN.md:763`) "No bare numbers." (`design/console/DESIGN.md:767`) "No silent anything." (`design/console/DESIGN.md:770`) "No urgency theatre." (`design/console/DESIGN.md:773`) "No uppercase human speech." (`design/console/DESIGN.md:775`) "No commit without ceremony." (`design/console/DESIGN.md:777`) "No spinner, no bounce, no slide-in." (`design/console/DESIGN.md:780`) "No anonymous gravity." (`design/console/DESIGN.md:782`) Two of them were drawn for an operator's act upon many people and meet a member's own act differently: see R-06.

## 1.3 The tokens

A variant uses these values and no other. It declares them once, under one scope class of its own on the page's root element, never on `:root`, for the reason the design law gives: "Every token lives under .console, never :root." (`design/console/DESIGN.md:59-63`) "web/src/tokens.css already owns :root with the member surface's --lb-* palette, and two palettes on one root is a collision" (`design/console/DESIGN.md:61-63`). A colour written anywhere but in that one block is a failure of the floor, as it is in the console: "A colour literal anywhere in web/src/console/ other than console-tokens.css is a build failure" (`design/console/DESIGN.md:68-70`).

**Colour** (dark is primary; light derives: "Dark is the primary theme — the field the design was composed on." (`design/console/DESIGN.md:49-50`)). Both themes are built, switched as the candidate switches them, by `prefers-color-scheme` (L250).

| register | tokens | dark | light | may speak only for |
|---|---|---|---|---|
| field | `--field` `--raised` `--raised-hi` `--sunk` | `#0d0e10` `#17181b` `#1b1c20` `#08090b` | `#f1f2f4` `#ffffff` `#ffffff` `#e5e7ea` | the page; a card; a card's top; a well for text the reader did not write |
| ink | `--ink` `--ink-soft` `--ink-muted` | `#e8eaed` `#a9b3c9` `#8792ab` | `#1b1d20` `#3a4459` `#46536e` | primary text; secondary prose; captions and meta |
| action | `--acc` `--acc-hi` `--on-acc` `--on-acc-soft` | `#e8eaed` `#ffffff` `#101214` `rgba(16,18,20,.72)` | `#1b1d20` `#26282c` `#ffffff` `rgba(255,255,255,.75)` | the act's fill and the words on it (the accent is the ink) |
| seal (teal) | `--seal` `--seal-text` `--seal-wash` `--seal-line` | `#46b99a` `#5fcbad` `#0c1b18` `rgba(70,185,154,.3)` | `#0f6f5c` `#0f6f5c` `#e4f4ec` `rgba(15,111,92,.3)` | the sealed record, and nothing else |
| warn (amber) | `--warn-text` `--warn-wash` `--warn-line` | `#e2ab55` `#1d1610` `rgba(221,160,74,.3)` | `#7d590f` `#f5ecdd` `rgba(125,89,15,.32)` | attention earned by state |
| alarm (red) | `--alarm-text` `--alarm-wash` | `#ec8580` `#211112` | `#b3362e` `#f8e9e7` | truth of breakage only |
| struct | `--struct-text` `--struct-wash` | `#909bb4` `#14161a` | `#4a5670` `#eaecee` | machine-structural labels |
| lines and lift | `--hair` `--hair2` `--hair-strong` `--top-hi` `--sh1` `--sh2` | as `design/console/DESIGN.md:158-163` | as the same lines | a division inside a surface; a card's lift |

Source: `design/console/DESIGN.md:77-80`, `:91-99`, `:105-115`, `:158-163`; candidate L23-L35 and L250-L264. "Alarm is never urgency theatre" (`design/console/DESIGN.md:117`). "Hairlines are never the sole carrier of meaning." (`design/console/DESIGN.md:165`) "A control whose only affordance is a hairline is a violation" (`design/console/DESIGN.md:169-171`): see R-08 for what that means for a form field on a member page.

**Type.** Two faces: `--ui` is `'Switzer', system-ui, -apple-system, 'Segoe UI', sans-serif`; `--mono` is `'JetBrains Mono', ui-monospace, SFMono-Regular, 'SF Mono', monospace` (`design/console/DESIGN.md:225-226`). "The rule that decides which: ask who authored this string." (`design/console/DESIGN.md:228`) A variant declares the two stacks and loads no font file (R-07).

The sizes are a closed ladder: "a builder may use a rung, never a new value" (`design/console/DESIGN.md:246-247`). The rungs, in px: 21, 19, 18, 17, 16.5, 16, 15.5, 15, 14.5, 14, 13.5, 13, 12.5, 12, 11.5, 11, 10.5, 10, 9 (`design/console/DESIGN.md:254-272`). 22 px is scaffolding and is not a rung. Weights are "a closed set of three" (`design/console/DESIGN.md:274`): 500, 600, and 700 for the fate marks only; body prose is the face's normal weight. "Uppercase is mono-only." (`design/console/DESIGN.md:283`) "A human sentence is never uppercased — shouting is not a register this console has." (`design/console/DESIGN.md:284-285`)

**Shape and space.** Radii `--r-sm:7px`, `--r-md:11px`, `--r-lg:14px`, `--r-xl:20px`; "Radius means scale, and the mapping is fixed" (`design/console/DESIGN.md:606`) (`:604-608`). The reading column is 640 px, an act card at most 600 px (`design/console/DESIGN.md:595-596`). On a phone a card's body padding is `14px 15px` and the act is full width (`design/console/DESIGN.md:741-745`).

**Motion.** One easing, `cubic-bezier(.22,.61,.36,1)`: "settling, never springing. No bounce exists in this product." (`design/console/DESIGN.md:689`) Content materialises over 260 ms, opacity and translateY only. Focus is "ink ring 2px, offset 2px, on every interactive element" (`design/console/DESIGN.md:694`). Under reduced motion, crossfades become cuts (`design/console/DESIGN.md:696`). The hold to sign and the freeze throw are an operator's ceremonies; no member act in the product uses one (R-06).

## 1.4 The components

| atom | what it is | where |
|---|---|---|
| `.fill` | the act: an ink slab, no border, `--r-md`, 600/15 px; its second line (`.fill small`) is the accountability line | `design/console/DESIGN.md:349-350`; L68-71 |
| `.ghost` | the gentle alternative: an underlined word, no box | `:351`; L72-73 |
| `.quiet` | a lateral move: a hairline outline whose text identifies it | `:352`; L74-75 |
| `.card` | a raised thing: gradient, `--r-lg`, shadow, no border | `:353`; L76-77 |
| `.well` | a recessed thing: holds text the reader did not write | `:354`; L78 |
| `.sealchip` | the record's mark: teal, mono, uppercase, chain prefix | `:355`; L79-80 |
| `.meta`, `.kicker` | mono, uppercase, 13 px and 11 px | `:356`; L46-47 |

"The gravest button and the gentlest never wear the same clothes" (`design/console/DESIGN.md:358-359`). The composed pieces a member page may borrow, each with its own fixed order: the brief (`:301-311`), the act card (kicker, title, well, terms, action row: `:375-394`), the case band (a wash and a hairline are the whole of "critical": `:401-404`), the evidence entry with its confirmed, presumed and withheld forms (`:433-455`), the folded grave act (`:475-484`), the ledger entry on its time spine (`:488-494`), the correction (`:512-515`). A variant uses a piece for what it was drawn to mean. Using one for another meaning is a register mark.

## 1.5 The member surface's own laws

These are true of the product today and no variant changes them. They are behaviour, law or a ruling, not style.

| # | the law | where |
|---|---|---|
| M1 | The standing safety line is first on every page, before anything is known about the reader. "every intake surface renders a standing 911/campus-safety line, always, before any classification" (`ARCHITECTURE.md:278`). It survives a page that fails: "The permanent document banner survives startup and route failures." (`web/src/router.tsx:18-19`) | also `web/index.html:9-17` |
| M2 | There is always a way to say "this is an emergency" that no keyword and no model stands behind: "every intake surface also carries an always-present "Is this an emergency?" affirmative control that routes to the safety-desk handoff regardless of keywords or model state" (`ARCHITECTURE.md:278`). The page it opens is static: "Static, immediate, no AI in the path." (`web/src/EmergencyHelp.tsx:3-4`) | |
| M3 | Every emergency number is a link a phone can dial: "W-TEL — every emergency number on a web member surface is a tel: link" (`web/src/a11y.test.tsx:887`). | |
| M4 | Guidance to a person never waits: not on a queue ("guidance to a person never waits on a queue" (`web/src/ReportPage.tsx:201-202`)), not on the model, not on a record being written ("THE RECORD NEVER COSTS THE READER THE PAGE." (`packages/spine/api/app.py:1415-1416`)). | |
| M5 | A seal says only what happened. The page confirms a render, never a reading: "An attempted request is not a confirmed seal or a human ack." (`web/src/ReportPage.tsx:377-378`) "the seal records that the deflection was SENT, not that she saw it" (`packages/spine/api/receipt_door.py:58-60`). | |
| M6 | One report, one capability. Her receipt is "Held in this component's state, never in storage or a cookie; it rides only her status link and the contest's body." (`web/src/ReportPage.tsx:27-29`) The page shows no report id and no card id ("W1: the admitted banner links /r/{receipt}, marked, with no id" (`web/src/a11y.test.tsx:635`)). | ruling 144 |
| M7 | Two doors, never merged. The option he chose: "The receipt given at report time opens that one report's status and nothing else. A one-time code sent to the contact on file opens the member's whole record and standing: throttled, every view logged." (`PRODUCT_RULINGS.md:1418`) | ruling 144 |
| M8 | The contest goes through the door she reported through: "No new surface beyond the report door and the receipt; wording under the DRAFT mark." (`PRODUCT_RULINGS.md:1135`) Her link may file one (ruling 261, `PRODUCT_RULINGS.md:1146`). | ruling 252 |
| M9 | Her page answers "why not" in one sentence per outcome, "never free text" (`PRODUCT_RULINGS.md:1154`): "The seat's typed reason stays sealed on the record and on the seat's own read. No third person's data can ride a typed reason." (`PRODUCT_RULINGS.md:1154`) | ruling 263 |
| M10 | What her receipt page never shows: "any other report — a merged card reads as a state this page cannot say (D10), never as a join that tells her another report exists" (`packages/spine/api/receipt_door.py:18-23`); "nor a reporter, a contact, an operator's name, the raw owner_ref, her words, the report or card id, an audience, a literal or a reason a human typed" (`packages/spine/api/receipt_door.py:20-23`). | |
| M11 | A page opened by a link is safe in a stranger's hands: "NOT ONE THING ABOUT ANY OTHER PERSON — the shield extends here: an SMS URL is inherently shareable, so the page must be safe in a stranger's hands." (`packages/spine/api/app.py:1341-1344`) The opt-out page carries "no address and no person on it (a forwarded email forwards the link)" (`packages/spine/api/app.py:1722-1723`). | |
| M12 | A member page shows a seat's published name and never its handle (ruling 215; its text is held back in the tree, the maker's words stand at `PRODUCT_RULINGS.md:1220`). Until a published name exists her page names no one: `packages/spine/appeal.py:233-238`. | #536, #548 |
| M13 | A refusal does not tell a link's holder why. "A receipt that does not verify, a report that does not exist, and a campus that is not fictional all get ONE page" (`packages/spine/api/receipt_door.py:13-16`). "EVERY REFUSAL IS THE UNKNOWN TOKEN'S RESPONSE, BYTE FOR BYTE" (`packages/spine/api/app.py:1662-1664`). "THE EMAIL OPT-OUT's ONE REFUSAL (ruling 116) — the same sentence for a forged link, a used one, another campus's, a text message's row, an address already stopped, and the loser of two racing POSTs." (`packages/spine/api/app.py:1680-1683`) A variant never draws two refusals where the product draws one. | |
| M14 | Opening a link changes nothing: "WHY A GET WRITES NOTHING." (`packages/spine/api/app.py:1745-1747`) Scanners and phones fetch links with no person near. Only a pressed button acts. | ruling 116 |
| M15 | The capability rides in the address, so the page sends it nowhere: no outbound link, no third-party request ("The capability rides in the URL path, so the day anyone adds an outbound link it would walk out in the Referer." (`packages/spine/api/app.py:1440-1441`)). | `app.py:1636-1638` |
| M16 | The pages the API writes itself are whole without script: "server-rendered, no script, lang, charset and viewport — and the mark" (`packages/spine/ride_back.py:801-802`). The web pages keep both numbers with no script at all (`web/index.html:19-36`). | |
| M17 | An unseated sentence is shown only on a fictional campus, under a mark: "Until you seat a sentence it renders only on a fictional campus under a DRAFT mark; on a real campus it cannot render and its capability stays off" (`PRODUCT_RULINGS.md:1195`). | rulings 69, 201, 323 |
| M18 | Each page carries the page mark `MARK-PAGE` exactly once ("W-MARK — every web member surface carries its page mark once" (`web/src/a11y.test.tsx:918`)) until he locks this round. | ruling 147 |
| M19 | A throttle on her own door never stands between her and help. His bound: "it never blocks or delays a report or an emergency redirect, never removes the person's right to be answered by a named human, and every throttling is logged" (`PRODUCT_RULINGS.md:1449`). | ruling 165 |
| M20 | No sentence the door can print is longer than 20 words ("a sentence over the floor's 20 words (AC-7)" (`packages/spine/tests/test_member_door.py:630-632`)). | AC-7 |
| M21 | The floor is WCAG 2.2 AA: "Every surface that members or operators use now has WCAG 2.2 AA as its accessibility floor" (`PRODUCT_RULINGS.md:1318`). | ruling 347 |
| M22 | The safety, receipt, status and STOP sentences are rendered in the member's language where a reviewed variant exists, English and Spanish now, and say plainly when they are English instead (rulings 187, 214, 348: `PRODUCT_RULINGS.md:1186`, `:1212`, `:1330`). A variant leaves room and translates nothing. | #522, #535 |

## 1.6 The words: every sentence that is his, or that the product shows today

This register was read out of the repository by program (`check/extract_words.py`) and each entry was checked against its source before it was written here. It holds 65 seated sentences, 91 sentences the product shows unseated, and 14 routine words. "His by kind" gives the row of the founder's own marking on issue #444 ("Four kinds mine; unsure builder's"): a sentence so marked is his whether or not he has seated it.

Two marks exist and they are different things. BUILDER'S `MARK-PAGE`: `DRAFT, not locked` is the page's mark: once on a page. BUILDER'S `MARK-SENTENCE`: `DRAFT — not seated` is a sentence's mark: beside each unseated sentence that the product shows under one.

### 1.6.1 SEATED

Used byte for byte, with no draft mark. Where the last column says a sentence is not in the product today, part 2 says where it may be shown.

| id | the words | where they stand | where a member meets them |
|---|---|---|---|
| `S-SAFE` | `If this is an emergency, call 911 or campus safety now.` | packages/spine/ride_back.py:116; seated 24 Sept 2026 (ruling 90): the first sentence of the carrying SMS, sheet line 12; his by kind: T-087 safety | first words of every page the API writes itself: the ride-back question, its thanks, the receipt page and its refusals, the emergency answer to a contest |
| `S-RB-SMS` | `If this is an emergency, call 911 or campus safety now. Campus follow-up about {place}: the work you reported has been recorded as done. Open the link in this message to tell us whether it held. Reply STOP to opt out of routine texts.` | packages/spine/ride_back.py:78; seated 24 Sept 2026 (ruling 90), sheet line 12; his by kind: T-069 safety | the text that carries the ride-back link (not a page: the message she arrives from) |
| `S-RB-LEAD` | `You told us about {place}. The work has been recorded as done. One question, from where you are:` | packages/spine/ride_back.py:82; seated 24 Sept 2026 (ruling 90), sheet line 15; his by kind: T-070 promise | the ride-back page, above the question |
| `S-RB-THANKS` | `Thank you. That is recorded against your report.` | packages/spine/ride_back.py:113; seated 24 Sept 2026 (ruling 90), sheet line 35; his by kind: T-086 promise | the ride-back page after any of the three answers |
| `S-RB-Q-access.entrance` | `You reported a door or entrance that could not be used. Can it be used now?` | packages/spine/ride_back.py:85; seated 24 Sept 2026 (ruling 90), sheet line 21; his by kind: T-071 rights-appeals | the ride-back page's one question, leaf `access.entrance` |
| `S-RB-Q-access.wayfinding` | `You reported a sign, map, or marking that was missing or wrong. Can you find the way now?` | packages/spine/ride_back.py:87; seated 24 Sept 2026 (ruling 90), sheet line 22; his by kind: T-072 rights-appeals | the ride-back page's one question, leaf `access.wayfinding` |
| `S-RB-Q-utility.lighting` | `You reported lighting that was out or failing. Is the light working now?` | packages/spine/ride_back.py:89; seated 24 Sept 2026 (ruling 90), sheet line 23; his by kind: T-073 rights-appeals | the ride-back page's one question, leaf `utility.lighting` |
| `S-RB-Q-utility.hot_water` | `You reported hot water that was missing. Does hot water run there now?` | packages/spine/ride_back.py:91; seated 24 Sept 2026 (ruling 90), sheet line 24; his by kind: T-074 rights-appeals | the ride-back page's one question, leaf `utility.hot_water` |
| `S-RB-Q-condition.water_intrusion` | `You reported water coming in where it should not. Is it dry there now?` | packages/spine/ride_back.py:93; seated 24 Sept 2026 (ruling 90), sheet line 25; his by kind: T-075 rights-appeals | the ride-back page's one question, leaf `condition.water_intrusion` |
| `S-RB-Q-condition.surface_obstruction` | `You reported something blocking a path, stair, or floor. Is the way clear now?` | packages/spine/ride_back.py:95; seated 24 Sept 2026 (ruling 90), sheet line 26; his by kind: T-076 rights-appeals | the ride-back page's one question, leaf `condition.surface_obstruction` |
| `S-RB-Q-condition.environmental` | `You reported heat, cold, air, or noise that made a space hard to use. Is the space usable now?` | packages/spine/ride_back.py:98; seated 24 Sept 2026 (ruling 90), sheet line 27; his by kind: T-077 rights-appeals | the ride-back page's one question, leaf `condition.environmental` |
| `S-RB-Q-condition.pest` | `You reported pests. Is the space free of them now?` | packages/spine/ride_back.py:101; seated 24 Sept 2026 (ruling 90), sheet line 28; his by kind: T-078 rights-appeals | the ride-back page's one question, leaf `condition.pest` |
| `S-RB-Q-service.custodial` | `You reported an area that needed cleaning. Is it clean now?` | packages/spine/ride_back.py:102; seated 24 Sept 2026 (ruling 90), sheet line 29; his by kind: T-079 rights-appeals | the ride-back page's one question, leaf `service.custodial` |
| `S-RB-Q-service.waste` | `You reported waste that was not collected or was overflowing. Has it been dealt with?` | packages/spine/ride_back.py:104; seated 24 Sept 2026 (ruling 90), sheet line 30; his by kind: T-080 rights-appeals | the ride-back page's one question, leaf `service.waste` |
| `S-RB-Q-service.grounds` | `You reported a problem with the grounds outdoors. Has it been put right?` | packages/spine/ride_back.py:106; seated 24 Sept 2026 (ruling 90), sheet line 31; his by kind: T-081 rights-appeals | the ride-back page's one question, leaf `service.grounds` |
| `S-RB-Q-service.food_operations` | `You reported a problem with food service there. Is it running as it should now?` | packages/spine/ride_back.py:108; seated 24 Sept 2026 (ruling 90), sheet line 32; his by kind: T-082 rights-appeals | the ride-back page's one question, leaf `service.food_operations` |
| `S-RB-A-YES` | `Yes` | packages/spine/ride_back.py:112; seated 24 Sept 2026 (ruling 90), sheet line 34; his by kind: T-083 rights-appeals, T-084 rights-appeals, T-085 rights-appeals | the ride-back page's three answers, in this order |
| `S-RB-A-NO` | `No` | packages/spine/ride_back.py:112; seated 24 Sept 2026 (ruling 90), sheet line 34; his by kind: T-083 rights-appeals, T-084 rights-appeals, T-085 rights-appeals | the ride-back page's three answers, in this order |
| `S-RB-A-UNSURE` | `I can't tell from here` | packages/spine/ride_back.py:112; seated 24 Sept 2026 (ruling 90), sheet line 34; his by kind: T-083 rights-appeals, T-084 rights-appeals, T-085 rights-appeals | the ride-back page's three answers, in this order |
| `S-AS-SMS` | `If this is an emergency, call 911 or campus safety now. Campus follow-up about {place}: a problem there ({leaf phrase}) has been recorded as fixed. Open the link in this message to tell us whether it is, from where you are. Reply STOP to opt out of routine texts.` | exchange/SEATED_SENTENCES_2026-09-24.md:40; seated 24 Sept 2026 (ruling 90); his by kind: T-184 safety | the text that carries the affected-sample link — Seated and in no code: the ask to people beyond the reporter is not built (ride_back.askable refuses `people_beyond_the_reporter`). |
| `S-AS-LEAD` | `A problem near {place} was reported and the work has been recorded as done: {leaf phrase}. From where you are, has it been put right?` | exchange/SEATED_SENTENCES_2026-09-24.md:43; seated 24 Sept 2026 (ruling 90); his by kind: T-185 rights-appeals | the affected-sample page's lead and question — Seated and in no code: the ask to people beyond the reporter is not built (ride_back.askable refuses `people_beyond_the_reporter`). |
| `S-AS-ANSWERS` | `Answers: Yes · No · I don't use that place.` | exchange/SEATED_SENTENCES_2026-09-24.md:44; seated 24 Sept 2026 (ruling 90); his by kind: T-186 rights-appeals | the affected-sample page's three answers (the sheet's line, whole) — Seated and in no code: the ask to people beyond the reporter is not built (ride_back.askable refuses `people_beyond_the_reporter`). |
| `S-ST-received` | `We have your report about {place}. It is with the campus. This page will say what happens next.` | packages/spine/api/receipt_door.py:124; seated 24 Sept 2026 (ruling 90), sheet line 50; his by kind: T-161 promise | her receipt page, base received / understanding / triage_review / triaged, when {place} can be named |
| `S-ST-routed` | `Your report about {place} has been given to {owner role}.` | packages/spine/api/receipt_door.py:126; seated 24 Sept 2026 (ruling 90), sheet line 51; his by kind: T-162 promise | her receipt page, routed (owner_assigned / acknowledged / in_progress), when {place} and {owner role} can both be named |
| `S-ST-done` | `The work you reported at {place} has been recorded as done.` | packages/spine/api/receipt_door.py:127; seated 24 Sept 2026 (ruling 90), sheet line 52; his by kind: T-163 promise | her receipt page, work_done or verified_resolved, when {place} can be named |
| `S-ST-closed_verified` | `Your report about {place} is closed. The fix held.` | packages/spine/api/receipt_door.py:128; seated 24 Sept 2026 (ruling 90), sheet line 53; his by kind: T-164 promise | her receipt page, base resolved, when {place} can be named |
| `S-ST-closed_unverified` | `Your report about {place} is closed. We could not confirm the fix with anyone. If it has not been put right, tell us again.` | packages/spine/api/receipt_door.py:129; seated 24 Sept 2026 (ruling 90), sheet line 54; his by kind: T-165 rights-appeals | her receipt page, base closed_unverified, when {place} can be named |
| `S-ST-not_campus` | `Your report is not something the campus can act on.` | packages/spine/api/receipt_door.py:134; seated 24 Sept 2026 (ruling 90), sheet line 55; his by kind: T-166 rights-appeals | her receipt page, base closed_not_campus: the first sentence of his two; the product shows this one and then the draft D-ST-not_campus |
| `S-ST-not_campus-2` | `If you think that is wrong, you can ask for it to be looked at again.` | exchange/SEATED_SENTENCES_2026-09-24.md:55; seated 24 Sept 2026 (ruling 90); his by kind: T-187 rights-appeals | the second sentence he seated for the not-campus disposition — Seated and not shown: receipt_door.py:132-134 withheld it because "the second promises an appeal that does not exist until MB-4"; the page now ends with the contest form (receipt_door.py:375). |
| `S-AP-LINK` | `Ask for this to be looked at again.` | exchange/SEATED_SENTENCES_2026-09-24.md:57; seated 24 Sept 2026 (ruling 90); his by kind: T-188 rights-appeals, T-189 rights-appeals, T-190 promise | the appeal: "a link on every closing sentence" — Seated and in no code. The product's contest control shows the drafts D-CT-LABEL and D-CT-BUTTON instead. |
| `S-AP-FIELD` | `Tell us in a few words why.` | exchange/SEATED_SENTENCES_2026-09-24.md:57; seated 24 Sept 2026 (ruling 90); his by kind: T-188 rights-appeals, T-189 rights-appeals, T-190 promise | the appeal: "then one field" — Seated and in no code. |
| `S-AP-THANKS` | `Thank you. A person will read this.` | exchange/SEATED_SENTENCES_2026-09-24.md:57; seated 24 Sept 2026 (ruling 90); his by kind: T-188 rights-appeals, T-189 rights-appeals, T-190 promise | the appeal: after it is sent — Seated and in no code. The product shows D-AP-HELD or D-AP-UNHELD; when no named human holds a contest the record does not hold that a person will read it. |
| `S-325-01` | `Get a sign-in code` | PRODUCT_RULINGS.md:1276; ruling 325 of 29 Oct 2026, row 1 (as drafted); his by kind: T-192 consent-privacy | to appear at packages/spine/api/member_code.py FORM_TITLE — that file is not in the tree (#504, #559) |
| `S-325-02` | `Enter your phone number or email address linked to campus. If it is on file, we will send a code to it.` | PRODUCT_RULINGS.md:1277; ruling 325 of 29 Oct 2026, row 2 (his own words); his by kind: T-193 consent-privacy | to appear at packages/spine/api/member_code.py FORM_MESSAGE — that file is not in the tree (#504, #559) |
| `S-325-03` | `Phone number or email address` | PRODUCT_RULINGS.md:1278; ruling 325 of 29 Oct 2026, row 3 (as drafted); his by kind: T-194 consent-privacy | to appear at packages/spine/api/member_code.py HANDLE_LABEL — that file is not in the tree (#504, #559) |
| `S-325-04` | `Send a code` | PRODUCT_RULINGS.md:1279; ruling 325 of 29 Oct 2026, row 4 (as drafted); his by kind: T-195 consent-privacy | to appear at packages/spine/api/member_code.py SEND_BUTTON — that file is not in the tree (#504, #559) |
| `S-325-05` | `Check your phone or email` | PRODUCT_RULINGS.md:1280; ruling 325 of 29 Oct 2026, row 5 (as drafted); his by kind: T-196 consent-privacy | to appear at packages/spine/api/member_code.py ACK_TITLE — that file is not in the tree (#504, #559) |
| `S-325-06` | `If that phone number or email address is on file, a code is on its way. Enter the code below, with the same phone number or email address.` | PRODUCT_RULINGS.md:1281; ruling 325 of 29 Oct 2026, row 6 (the orchestrator's revision); his by kind: T-197 consent-privacy | to appear at packages/spine/api/member_code.py ACK_MESSAGE — that file is not in the tree (#504, #559) |
| `S-325-07` | `Sign-in code` | PRODUCT_RULINGS.md:1282; ruling 325 of 29 Oct 2026, row 7 (the orchestrator's revision); his by kind: T-198 consent-privacy | to appear at packages/spine/api/member_code.py CODE_LABEL — that file is not in the tree (#504, #559) |
| `S-325-08` | `Sign in` | PRODUCT_RULINGS.md:1283; ruling 325 of 29 Oct 2026, row 8 (as drafted); his by kind: T-199 consent-privacy | to appear at packages/spine/api/member_code.py VERIFY_BUTTON — that file is not in the tree (#504, #559) |
| `S-325-09` | `Your sign-in code` | PRODUCT_RULINGS.md:1284; ruling 325 of 29 Oct 2026, row 9 (as drafted); his by kind: T-200 consent-privacy | to appear at packages/spine/api/member_code.py CODE_SUBJECT — that file is not in the tree (#504, #559) |
| `S-325-10` | `Your sign-in code is {code}. It expires in {minutes} minutes. Do not share it with anyone. If you did not ask for it, ignore this message.` | PRODUCT_RULINGS.md:1285; ruling 325 of 29 Oct 2026, row 10 (the orchestrator's revision); his by kind: T-201 consent-privacy | to appear at packages/spine/api/member_code.py CODE_MESSAGE — that file is not in the tree (#504, #559) |
| `S-325-11` | `You are signed in` | PRODUCT_RULINGS.md:1286; ruling 325 of 29 Oct 2026, row 11 (the orchestrator's revision); his by kind: T-202 consent-privacy | to appear at packages/spine/api/member_code.py FRESH_TITLE — that file is not in the tree (#504, #559) |
| `S-325-12` | `Your code was accepted, and this browser is signed in.` | PRODUCT_RULINGS.md:1287; ruling 325 of 29 Oct 2026, row 12 (as drafted); his by kind: T-203 consent-privacy | to appear at packages/spine/api/member_code.py FRESH_MESSAGE — that file is not in the tree (#504, #559) |
| `S-325-13` | `One more step needed` | PRODUCT_RULINGS.md:1288; ruling 325 of 29 Oct 2026, row 13 (as drafted); his by kind: T-204 consent-privacy | to appear at packages/spine/api/member_code.py STALE_TITLE — that file is not in the tree (#504, #559) |
| `S-325-14` | `Your code was accepted. A second check is needed before your record can be shown, and that step is not open yet. If you need help now, contact your campus safety office. In an emergency, call 911.` | PRODUCT_RULINGS.md:1289; ruling 325 of 29 Oct 2026, row 14 (the orchestrator's revision); his by kind: T-205 safety | to appear at packages/spine/api/member_code.py STALE_MESSAGE — that file is not in the tree (#504, #559) |
| `S-325-15` | `See your record` | PRODUCT_RULINGS.md:1290; ruling 325 of 29 Oct 2026, row 15 (as drafted); his by kind: T-206 consent-privacy | to appear at packages/spine/api/member_code.py RECORD_LINK — that file is not in the tree (#504, #559) |
| `S-325-16` | `Sign out` | PRODUCT_RULINGS.md:1291; ruling 325 of 29 Oct 2026, row 16 (as drafted); his by kind: T-207 consent-privacy | to appear at packages/spine/api/member_code.py SIGN_OUT — that file is not in the tree (#504, #559) |
| `S-325-17` | `Your record` | PRODUCT_RULINGS.md:1292; ruling 325 of 29 Oct 2026, row 17 (as drafted); his by kind: T-208 consent-privacy | to appear at packages/spine/api/member_record.py RECORD_TITLE — that file is not in the tree (#504, #559) |
| `S-325-18` | `Anything that needs a further check is not shown here.` | PRODUCT_RULINGS.md:1293; ruling 325 of 29 Oct 2026, row 18 (as drafted); his by kind: T-209 consent-privacy | to appear at packages/spine/api/member_record.py WITHHELD — that file is not in the tree (#504, #559) |
| `S-325-19` | `A notice sent to you` | PRODUCT_RULINGS.md:1294; ruling 325 of 29 Oct 2026, row 19 (as drafted); his by kind: T-210 consent-privacy | to appear at packages/spine/api/member_record.py KIND_LABELS[delivery] — that file is not in the tree (#504, #559) |
| `S-325-20` | `A need you told us about` | PRODUCT_RULINGS.md:1295; ruling 325 of 29 Oct 2026, row 20 (as drafted); his by kind: T-211 consent-privacy | to appear at packages/spine/api/member_record.py KIND_LABELS[declared_dependency] — that file is not in the tree (#504, #559) |
| `S-325-21` | `Signed out` | PRODUCT_RULINGS.md:1296; ruling 325 of 29 Oct 2026, row 21 (as drafted); his by kind: T-212 consent-privacy | to appear at packages/spine/api/member_record.py SIGNED_OUT_TITLE — that file is not in the tree (#504, #559) |
| `S-325-22` | `This browser is now signed out. If this is a shared device, close this window too.` | PRODUCT_RULINGS.md:1297; ruling 325 of 29 Oct 2026, row 22 (the orchestrator's revision); his by kind: T-213 consent-privacy | to appear at packages/spine/api/member_record.py SIGNED_OUT_MESSAGE — that file is not in the tree (#504, #559) |
| `S-325-23` | `This guidance was recorded.` | PRODUCT_RULINGS.md:1298; ruling 325 of 29 Oct 2026, row 23 (as drafted); his by kind: T-039 promise | to appear at web/src/ReportPage.tsx :403 (confirmed) |
| `S-325-24` | `We could not confirm that this guidance was recorded. Do not wait for confirmation — call the numbers above.` | PRODUCT_RULINGS.md:1299; ruling 325 of 29 Oct 2026, row 24 (as drafted); his by kind: T-040 safety | to appear at web/src/ReportPage.tsx :406-407 (failed) |
| `S-325-25` | `Try recording this guidance again` | PRODUCT_RULINGS.md:1300; ruling 325 of 29 Oct 2026, row 25 (as drafted); his by kind: T-041 safety | to appear at web/src/ReportPage.tsx :410 (retry button) |
| `S-445-LOST` | `We could not confirm that we received your request for review. Please try again.` | issue #445, the comment of 2026-11-21T16:31:07Z (his answer: "Approve the proposed wording"); the founder's ruling of 21 November 2026 on #445; not yet in PRODUCT_RULINGS.md, and not in this work tree | the contest form on the report page, when the reply to her contest is lost — The work tree still shows `Not received. Please try again.` at web/src/ReportPage.tsx:311; the candidate that carries his sentence is on another branch. |
| `S-NT-ordinary.critical` | `{instruction}Safety notice about {place}. Someone may be in danger there right now, or cut off from where they must be. Open the link in this message for what is known. If this is an emergency, call 911. — {campus}` | db/migrations/0106_the_signed_words_cannot_move.sql:122; ratified A45-RAT 2026-08-20 (notice-templates/v2; the {instruction} slot is a named human's typed line, or nothing) | the text or email a recipient receives for `ordinary.critical`; the per-recipient link is appended after these words |
| `S-NT-ordinary.urgent` | `Campus notice about {place}. Someone is being harmed by this today. They cannot get in, get out, or get what they need. {instruction}Open the link in this message for what is known. If this is an emergency, call 911. — {campus}` | db/migrations/0106_the_signed_words_cannot_move.sql:130; ratified A45-RAT 2026-08-20 (notice-templates/v2; the {instruction} slot is a named human's typed line, or nothing) | the text or email a recipient receives for `ordinary.urgent`; the per-recipient link is appended after these words |
| `S-NT-ordinary.elevated` | `Campus notice about {place}. This is degrading someone's day, and it will get worse if it waits. {instruction}Open the link in this message for what is known. — {campus}` | db/migrations/0106_the_signed_words_cannot_move.sql:138; ratified A45-RAT 2026-08-20 (notice-templates/v2; the {instruction} slot is a named human's typed line, or nothing) | the text or email a recipient receives for `ordinary.elevated`; the per-recipient link is appended after these words |
| `S-NT-ordinary.routine` | `Campus notice about {place}. Something there should be fixed. Nobody is being hurt while it waits. {instruction}Open the link in this message for what is known. — {campus}` | db/migrations/0106_the_signed_words_cannot_move.sql:145; ratified A45-RAT 2026-08-20 (notice-templates/v2; the {instruction} slot is a named human's typed line, or nothing) | the text or email a recipient receives for `ordinary.routine`; the per-recipient link is appended after these words |
| `S-NT-ordinary.unclassified` | `Campus notice about {place}. We have not classed how urgent this is, so we are telling you now rather than waiting. {instruction}Open the link in this message for what is known. If this is an emergency, call 911. — {campus}` | db/migrations/0106_the_signed_words_cannot_move.sql:152; ratified A45-RAT 2026-08-20 (notice-templates/v2; the {instruction} slot is a named human's typed line, or nothing) | the text or email a recipient receives for `ordinary.unclassified`; the per-recipient link is appended after these words |
| `S-NT-correction.critical` | `{instruction}We told you something wrong, and this corrects it. Read this now. Someone may be in danger, or cut off from where they must be. Open the link in this message for what changed. If this is an emergency, call 911. — {campus}` | db/migrations/0106_the_signed_words_cannot_move.sql:160; ratified A45-RAT 2026-08-20 (notice-templates/v2; the {instruction} slot is a named human's typed line, or nothing) | the text or email a recipient receives for `correction.critical`; the per-recipient link is appended after these words |
| `S-NT-correction.urgent` | `We told you something wrong, and this corrects it. Read this today. Someone is being harmed by what we got wrong. {instruction}Open the link in this message for what changed. If this is an emergency, call 911. — {campus}` | db/migrations/0106_the_signed_words_cannot_move.sql:168; ratified A45-RAT 2026-08-20 (notice-templates/v2; the {instruction} slot is a named human's typed line, or nothing) | the text or email a recipient receives for `correction.urgent`; the per-recipient link is appended after these words |

### 1.6.2 DRAFT TODAY

Shown by the product today, unseated. Used byte for byte with the mark the last column names. A variant does not add a sentence mark where the product shows none, and does not remove one where the product shows one, with one exception that issue #445 found and the founder's own seating settles: `S-325-23`, `S-325-24` and `S-325-25` are seated, so the `DRAFT — not seated` the product still prints after them (`web/src/ReportPage.tsx:488`) is not shown.

| id | the words | where they stand | where a member meets them |
|---|---|---|---|
| `D-ST-received` | `We have your report. It is with the campus. This page will say what happens next.` | packages/spine/api/receipt_door.py:140; his by kind: T-167 promise | her receipt page, received, when no place can be named · shown beside `DRAFT — not seated` |
| `D-ST-unrouted` | `We have your report. The campus has not yet decided who will handle it. A person will look at it next.` | packages/spine/api/receipt_door.py:142; his by kind: T-168 promise | her receipt page, base routing_exception · shown beside `DRAFT — not seated` |
| `D-ST-routed` | `Your report has been given to the people responsible for it.` | packages/spine/api/receipt_door.py:144; his by kind: T-169 promise | her receipt page, routed, when {place} or {owner role} cannot be named · shown beside `DRAFT — not seated` |
| `D-ST-done` | `The work you reported has been recorded as done.` | packages/spine/api/receipt_door.py:145; his by kind: T-170 promise | her receipt page, work recorded done, when no place can be named · shown beside `DRAFT — not seated` |
| `D-ST-closed_verified` | `Your report is closed. The fix held.` | packages/spine/api/receipt_door.py:146; his by kind: T-171 promise | her receipt page, closed and verified, when no place can be named · shown beside `DRAFT — not seated` |
| `D-ST-closed_unverified` | `Your report is closed. We could not confirm the fix with anyone. If it has not been put right, tell us again.` | packages/spine/api/receipt_door.py:147; his by kind: T-172 rights-appeals | her receipt page, closed unverified, when no place can be named · shown beside `DRAFT — not seated` |
| `D-ST-not_campus` | `If you think that is wrong, report it again and say why.` | packages/spine/api/receipt_door.py:150; his by kind: T-173 rights-appeals | her receipt page, not-campus: shown after S-ST-not_campus · shown beside `DRAFT — not seated` |
| `D-ST-reopened` | `Your report was opened again. We do not know yet what happens next.` | packages/spine/api/receipt_door.py:151; his by kind: T-174 promise | her receipt page, base reopened_for_correction · shown beside `DRAFT — not seated` |
| `D-ST-unknown` | `The campus has your report, but this page cannot say where it is now.` | packages/spine/api/receipt_door.py:153; his by kind: T-175 promise | her receipt page: a merged card, resolve `none` on an active card, or resolve closed_unverified on an active card · shown beside `DRAFT — not seated` |
| `D-11` | `You do not need to report it again.` | packages/spine/api/receipt_door.py:156; his by kind: T-176 promise | her receipt page while the report is still open (received, unrouted, routed, reopened) · shown beside `DRAFT — not seated` |
| `D-12` | `Anyone with this link can see this page and contest in your name, so keep it to yourself.` | packages/spine/api/receipt_door.py:161; his by kind: T-177 consent-privacy | her receipt page, every state (widened by ruling 261) · shown beside `DRAFT — not seated` |
| `D-12A` | `Anyone with this link can see this page, so keep it to yourself.` | packages/spine/api/receipt_door.py:165; his by kind: T-178 consent-privacy | the page of an appeal that names no report · shown beside `DRAFT — not seated` |
| `D-DF-HEADING` | `If someone may be in danger, call 911 now` | packages/spine/api/receipt_door.py:171; his by kind: T-034 safety | the emergency answer to a contest filed from her receipt page: title and heading · shown beside `DRAFT — not seated` |
| `D-DF-RECEIVED` | `We received what you said, and the campus will see it too.` | packages/spine/api/receipt_door.py:176; his by kind: T-181 promise | the same page, when her contest was taken · shown beside `DRAFT — not seated` |
| `D-DF-QUEUED` | `We saved what you said, but it is still waiting in line. Do not wait for it.` | packages/spine/api/receipt_door.py:177; his by kind: T-182 safety | the same page, when her contest waits in line · shown beside `DRAFT — not seated` |
| `D-CT-LABEL` | `What is wrong with how this was handled?` | packages/spine/api/receipt_door.py:180; his by kind: T-030 rights-appeals | the contest form's label, on her receipt page and on the report page · shown beside `DRAFT — not seated` |
| `D-CT-BUTTON` | `Say this is wrong` | packages/spine/api/receipt_door.py:181; his by kind: T-031 rights-appeals | the contest form's button, on both pages · shown beside `DRAFT — not seated` |
| `D-DF-1` | `Your words suggest this could be an emergency.` | packages/spine/api/receipt_door.py:173; his by kind: T-179 safety | the emergency answer to a contest filed from her receipt page · shown beside `DRAFT — not seated` |
| `D-DF-2` | `Call 911, or Campus Safety at 555-0199 (demo) — a person answers, immediately.` | packages/spine/api/receipt_door.py:174; his by kind: T-180 safety | the emergency answer to a contest filed from her receipt page · shown beside `DRAFT — not seated` |
| `D-AP-HELD` | `You said this was wrong. A named human holds that.` | packages/spine/appeal.py:238; his by kind: T-130 rights-appeals | a contest a named human holds: first on her receipt page, and the report page's reply · shown beside `DRAFT — not seated` |
| `D-AP-UNHELD` | `You said this was wrong.` | packages/spine/appeal.py:239; his by kind: T-131 rights-appeals | a contest no named human holds · shown beside `DRAFT — not seated` |
| `D-AP-ANSWERED` | `Answered: {outcome}.` | packages/spine/appeal.py:245; his by kind: T-132 rights-appeals | after HELD or UNHELD once a seat has answered; {outcome} is one of the four D-AP-OUT phrases · shown beside `DRAFT — not seated` |
| `D-AP-OUT-covered` | `you were covered` | packages/spine/appeal.py:247; his by kind: T-133 rights-appeals | the outcome phrase for `covered` · shown beside `DRAFT — not seated` |
| `D-AP-OUT-should_have_been` | `you should have been covered, and a correction follows` | packages/spine/appeal.py:248; his by kind: T-134 rights-appeals | the outcome phrase for `should_have_been` · shown beside `DRAFT — not seated` |
| `D-AP-OUT-correctly_not_covered` | `you were correctly not covered` | packages/spine/appeal.py:250; his by kind: T-135 rights-appeals | the outcome phrase for `correctly_not_covered` · shown beside `DRAFT — not seated` |
| `D-AP-OUT-record_expired` | `the record has expired under {policy}` | packages/spine/appeal.py:252; his by kind: T-136 rights-appeals | the outcome phrase for `record_expired` · shown beside `DRAFT — not seated` |
| `D-AP-WHY-covered` | `The person who checked found that our notice did reach you.` | packages/spine/appeal.py:263; his by kind: T-137 rights-appeals | the why-not sentence for `covered` · shown beside `DRAFT — not seated` |
| `D-AP-WHY-should_have_been` | `The person who checked found that you should have been told, and that we did not tell you.` | packages/spine/appeal.py:264; his by kind: T-138 rights-appeals | the why-not sentence for `should_have_been` · shown beside `DRAFT — not seated` |
| `D-AP-WHY-correctly_not_covered` | `The person who checked found the problem was not where you were, so no notice went to you.` | packages/spine/appeal.py:266; his by kind: T-139 rights-appeals | the why-not sentence for `correctly_not_covered` · shown beside `DRAFT — not seated` |
| `D-AP-WHY-record_expired` | `We no longer keep the record that would show what happened, so we cannot say more than this.` | packages/spine/appeal.py:268; his by kind: T-140 rights-appeals | the why-not sentence for `record_expired` · shown beside `DRAFT — not seated` |
| `D-RP-FAILED` | `We could not confirm that your report was received. Your words are still in the form. You can send them again. To reach someone by phone, call Campus Facilities at 555-0100 (demo). If anyone is in danger, call 911 now.` | web/src/ReportPage.tsx:280-284; his by kind: T-025 promise | the report page, when no reply confirmed the report · shown beside `DRAFT — not seated` |
| `D-RP-KEEP` | `Keep this link to see what happens to your report. We cannot give it to you again.` | web/src/ReportPage.tsx:350-351; his by kind: T-032 promise | the report page and the emergency answer, beside her receipt link, once · shown beside `DRAFT — not seated` |
| `D-FB-1` | `Call 911 now. Then, if you can, call Campus Safety at 555-0199 (demo). A person answers those numbers.` | web/index.html:26-28; his by kind: T-007 safety | the page served before any script, and kept if none loads · shown beside `DRAFT — not seated` |
| `D-FB-2` | `This page works without scripts. Tap a number to call. To report something that is not an emergency, call Campus Facilities at 555-0100 (demo).` | web/index.html:31-33; his by kind: T-008 safety | the same page · shown beside `DRAFT — not seated` |
| `P-SAFE-WEB` | `Emergency? Call 911 now, or Campus Safety at 555-0199 (demo). This page never waits on AI for an emergency.` | web/index.html:11-13; his by kind: T-003 safety, T-191 safety | the standing safety line of the web pages (also web/src/SafetyLine.tsx:28-30) · no sentence mark |
| `P-SAFE-WEB-LINK` | `Is this an emergency?` | web/index.html:13; his by kind: T-004 safety | the standing line's link to /emergency-help (also web/src/SafetyLine.tsx:32-33) · no sentence mark |
| `P-SAFE-WEB-NAME` | `Emergency guidance` | web/index.html:10; his by kind: T-002 safety | the standing line's accessible name (also web/src/SafetyLine.tsx:27) · no sentence mark |
| `P-HELP-OPENING` | `Opening emergency guidance. If it does not open, use this link again to open it as a page. Unsaved report text may be lost.` | web/src/SafetyLine.tsx:39; his by kind: T-010 safety | the header's status while emergency help opens · no sentence mark |
| `P-HELP-UNCONFIRMED` | `Emergency guidance has not opened here. Use this link to open it as a page. Unsaved report text may be lost.` | web/src/SafetyLine.tsx:40; his by kind: T-011 safety | the header's status when emergency help did not open in place · no sentence mark |
| `P-DANGER-H` | `If someone may be in danger` | web/src/ReportPage.tsx:230; his by kind: T-006 safety | heading of the raised guidance on the report page; of /emergency-help (web/src/EmergencyHelp.tsx:8); of the pre-script page (web/index.html:24) · no sentence mark |
| `P-EH-1` | `Call 911 now. Then, if you can, tell Campus Safety: 555-0199 (demo) — they coordinate with emergency services on campus.` | web/src/EmergencyHelp.tsx:10-12; his by kind: T-012 safety | /emergency-help · no sentence mark |
| `P-EH-2` | `A person answers those numbers. Nothing on this page — and no AI — stands between you and them.` | web/src/EmergencyHelp.tsx:15-16; his by kind: T-013 promise | /emergency-help · no sentence mark |
| `P-EH-BACK` | `Back to reporting a non-emergency campus issue` | web/src/EmergencyHelp.tsx:19; his by kind: T-014 safety | /emergency-help: the way back · no sentence mark |
| `P-STR-BODY` | `The page you asked for is not here — but the numbers above are, and a person answers them.` | web/src/router.tsx:27-28; his by kind: T-017 promise | the page for a path that does not exist, and (untruly: #445) for a page that failed to render · no sentence mark |
| `P-RP-ID` | `Reporting as {DEV_MEMBER} (local dev session — fictional).` | web/src/ReportPage.tsx:239; his by kind: T-020 consent-privacy | the report page, under its title; DEV_MEMBER is the constant member-demo@example.edu (web/src/ReportPage.tsx:16) · no sentence mark |
| `P-RP-PENDING` | `Not yet received. If this page closes before confirmation, your report is NOT saved. Call Campus Facilities 555-0100 (demo), or use the manual path.` | web/src/ReportPage.tsx:269-271; his by kind: T-024 promise | the report page while the report is being sent · no sentence mark |
| `P-RP-ADMITTED` | `Received. Your report is on the record.` | web/src/ReportPage.tsx:291; his by kind: T-026 promise | the report page, report admitted · no sentence mark |
| `P-RP-QUEUED` | `Received, and waiting in line. Campus is getting an unusual number of reports right now, so yours is queued rather than opened yet — it is saved, it is not lost, and it will be picked up. It does not have a reference number until then. If this is urgent, do not wait for us. Call Campus Facilities 555-0100 (demo), or 911 if anyone is in danger.` | web/src/ReportPage.tsx:298-305; his by kind: T-027 promise | the report page, report queued in a flood · no sentence mark |
| `P-CT-FAILED-OLD` | `Not received. Please try again.` | web/src/ReportPage.tsx:311; his by kind: T-028 rights-appeals | the report page, contest reply lost: REPLACED by S-445-LOST · no sentence mark |
| `P-DF-H` | `If someone may be in danger, call 911 now` | web/src/ReportPage.tsx:450; his by kind: T-034 safety | the emergency answer on the report page: its heading · no sentence mark |
| `P-DF-1` | `Your words suggest this could be an emergency. Call 911, or Campus Safety at 555-0199 (demo) — a person answers, immediately.` | web/src/ReportPage.tsx:452-454; his by kind: T-035 safety | the emergency answer on the report page · no sentence mark |
| `P-DF-QUEUED` | `Your report is saved but still waiting in line — campus is receiving an unusual number of reports right now, so it has not been opened yet and has no reference number. Do not wait for it. Call the numbers above.` | web/src/ReportPage.tsx:458-461; his by kind: T-036 safety | the emergency answer, report queued · no sentence mark |
| `P-DF-KEPT` | `Your report was not discarded — it continues on the normal path too, and the campus team will see it.` | web/src/ReportPage.tsx:465-466; his by kind: T-037 promise | the emergency answer, report admitted · no sentence mark |
| `P-DF-STEP` | `Redirecting you to people is a step we record, not an exit.` | web/src/ReportPage.tsx:468; his by kind: T-038 promise | the emergency answer, only once the record confirmed the render · no sentence mark |
| `P-DF-RULE` | `This screen is shown by a fixed rule, before any AI reads your report. It errs toward showing you this — a false alarm here is cheap; a missed emergency is not.` | web/src/ReportPage.tsx:492-494; his by kind: T-042 promise | the emergency answer, its last paragraph · no sentence mark |
| `P-RC-REENTERED` | `Your report was looked at again. The campus had decided it was not something the campus can act on, and that decision was wrong. It is back with the campus, and a person will look at it next. We do not know yet who will handle it. You do not need to report it again.` | packages/spine/api/receipt_door.py:117; his by kind: T-160 rights-appeals | her receipt page when a not-campus verdict was the error and the report is back in triage · no sentence mark |
| `P-NP-OVER-resolved` | `This notice has been resolved.` | packages/spine/api/app.py:967; his by kind: T-097 safety | the notice page's banner when the notice's state is `notice_resolved` · no mark on its page |
| `P-NP-OVER-expired` | `This notice has expired.` | packages/spine/api/app.py:968; his by kind: T-098 safety | the notice page's banner when the notice's state is `expired` · no mark on its page |
| `P-NP-OVER-withdrawn` | `This notice was withdrawn before it was ever approved, and a message should not have gone out for it.` | packages/spine/api/app.py:969; his by kind: T-099 safety | the notice page's banner when the notice's state is `withdrawn` · no mark on its page |
| `P-NP-OVER-rejected` | `This notice was not approved, and a message should not have gone out for it.` | packages/spine/api/app.py:971; his by kind: T-100 safety | the notice page's banner when the notice's state is `rejected` · no mark on its page |
| `P-NP-UNKNOWN` | `The status of this notice could not be determined, so this page does not say whether it is still in effect.` | packages/spine/api/app.py:974; his by kind: T-101 safety | the notice page's banner for a state the page's map does not know · no mark on its page |
| `P-NP-KEPT` | `It is shown so the record of what you were told does not vanish.` | packages/spine/api/app.py:1563; his by kind: T-102 promise | after an over-state banner, and inside the clock-expired banner · no mark on its page |
| `P-NP-CLOCK` | `This notice has expired — it expired on {expiry}.` | packages/spine/api/app.py:1566; his by kind: T-103 safety | the banner when the clock ran out and the state did not end it (the source's own markup is kept: the strong ends after `expired`) · no mark on its page |
| `P-NP-OWNER` | `Owner: {owner_ref}.` | packages/spine/api/app.py:1597; his by kind: T-112 consent-privacy | the notice page: who owns the notice (today the raw owner_ref) · no mark on its page |
| `P-NP-APPROVED` | `Approved by {approver_ref} on {approved_at}.` | packages/spine/api/app.py:1571; his by kind: T-104 consent-privacy | the notice page: who approved (today the raw approver_ref) · no mark on its page |
| `P-NP-NOAPPROVAL` | `This page's notice carries no recorded approval, which should not happen; nothing was sent on its authority.` | packages/spine/api/app.py:1573; his by kind: T-105 safety | the notice page when no approval row is joined · no mark on its page |
| `P-NP-NOEXPIRY` | `No expiry was recorded for this notice.` | packages/spine/api/app.py:1580; his by kind: T-106 safety | the notice page when expiry is NULL · no mark on its page |
| `P-NP-WAS-RECORDED` | `Its recorded expiry was {expiry}.` | packages/spine/api/app.py:1585; his by kind: T-107 safety | validity line when the state ended it · no mark on its page |
| `P-NP-WAS-VALID` | `This notice was valid until {expiry}.` | packages/spine/api/app.py:1587; his by kind: T-108 safety | validity line when the clock ran out · no mark on its page |
| `P-NP-IS-VALID` | `This notice is valid until {expiry}.` | packages/spine/api/app.py:1589; his by kind: T-109 safety | validity line while the notice is live · no mark on its page |
| `P-NP-NOCONTENT` | `This page carries the record of who authorized this notice. The notice's own content is not published here yet.` | packages/spine/api/app.py:1602; his by kind: T-113 safety | the notice page, every state (ruling 216 owes the content) · no mark on its page |
| `P-NP-COUNTED` | `Opening this page was counted as a page fetch on this notice's delivery record. A fetch is not a claim that anyone read it.` | packages/spine/api/app.py:1622; his by kind: T-114 consent-privacy | the notice page when this fetch was counted · no mark on its page |
| `P-NP-NOTCOUNTED` | `Opening this page was not added to this notice's delivery record.` | packages/spine/api/app.py:1626; his by kind: T-115 consent-privacy | the notice page when this fetch was not counted (the notice is over, the fetch fell in the prefetch window, or the record failed) · no mark on its page |
| `P-NP-DEVICE` | `Nothing about your device or location is added to that record.` | packages/spine/api/app.py:1628; his by kind: T-116 consent-privacy | after either fetch sentence · no mark on its page |
| `P-NP-911` | `If this is an emergency, call 911.` | packages/spine/api/app.py:1630; his by kind: T-117 safety | the LAST paragraph of the notice page and of both opt-out pages · no mark on its page |
| `P-OPT-WHAT` | `This stops routine campus notices by email to the address this link was sent to. Emergency alerts may still be sent to it. Text messages are not affected.` | packages/spine/api/app.py:1756; his by kind: T-121 consent-privacy | the opt-out page, before the act · no mark on its page |
| `P-OPT-NOTHING-YET` | `Opening this page changed nothing. Only the button below stops the email.` | packages/spine/api/app.py:1759; his by kind: T-122 consent-privacy | the opt-out page, before the act · no mark on its page |
| `P-OPT-DONE` | `Routine email to this address is stopped. Emergency alerts may still be sent to it.` | packages/spine/api/app.py:1774; his by kind: T-124 consent-privacy | the opt-out page, after the act · no mark on its page |
| `P-OPT-TEXTS` | `Text messages are not affected: to stop routine texts, reply STOP to a campus text.` | packages/spine/api/app.py:1776; his by kind: T-125 consent-privacy | the opt-out page, after the act · no mark on its page |
| `P-OPT-NOUNDO` | `Nothing here can turn routine email back on yet.` | packages/spine/api/app.py:1778; his by kind: T-126 consent-privacy | the opt-out page, after the act · no mark on its page |
| `P-OPT-TITLE` | `Stop routine email` | packages/spine/api/app.py:1755; his by kind: T-120 consent-privacy | the opt-out page's title and heading, and (the same words) its one button (app.py::_email_stop_html) · no mark on its page |
| `P-OPT-TITLE-DONE` | `Routine email stopped` | packages/spine/api/app.py:1773; his by kind: T-123 consent-privacy | title and heading after the act · no mark on its page |
| `P-OPT-REFUSED` | `This link stops nothing: it is not one this campus sent, it was already used, email to this address is already stopped, or this campus now checks links with a different key than the one that signed it.` | packages/spine/api/app.py:1688; his by kind: T-119 consent-privacy | the one refusal of every opt-out link that stops nothing (ruling 116) · no mark on its page |
| `P-SMS-SAFETY` | `If this is an emergency, call 911 or campus safety now.` | packages/spine/api/app.py:291; his by kind: T-087 safety | rides every reply to a text (a text, not a page) · no mark on its page |
| `P-SMS-REDIRECT` | `If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was still received.` | packages/spine/api/app.py:297; his by kind: T-089 safety | leads the reply when the text named an emergency or the breaker is open (a text, not a page) · no mark on its page |
| `P-SMS-STOP` | `If this is an emergency, call 911 or campus safety now. If this number is registered for campus notices, it is now opted out of routine texts; reply START to opt back in. Emergency alerts may still be sent.` | packages/spine/api/app.py:311; his by kind: T-090 consent-privacy, T-151 consent-privacy | reply to STOP (a text, not a page) · no mark on its page |
| `P-SMS-START` | `If this is an emergency, call 911 or campus safety now. If this number is registered for campus notices, it is now opted in; reply STOP to opt out of routine texts.` | packages/spine/api/app.py:315; his by kind: T-091 consent-privacy, T-152 consent-privacy | reply to START (a text, not a page) · no mark on its page |
| `P-SMS-HELP` | `If this is an emergency, call 911 or campus safety now. Campus notices: reply STOP to opt out, START to opt in. To report a campus issue, describe it in a message.` | packages/spine/api/app.py:318; his by kind: T-092 consent-privacy, T-153 consent-privacy | reply to HELP and INFO (a text, not a page) · no mark on its page |
| `P-SMS-RECEIVED` | `Your report was received.` | packages/spine/api/app.py:1110; his by kind: T-093 promise | reply to an admitted text (a text, not a page) · no mark on its page |
| `P-SMS-QUEUED` | `Your report was received and is queued — not yet processed.` | packages/spine/api/app.py:1112; his by kind: T-094 promise | reply to a text that queued (a text, not a page) · no mark on its page |
| `P-NF-JSON` | `no such notice page` | packages/spine/api/app.py:1391; his by kind: T-118 safety | every refused notice link, every refused ride-back link and every refused answer (app.py:1391, :1668, :1676) · no mark on its page |

### 1.6.3 BUILDER'S

| id | the words | where they stand | where a member meets them |
|---|---|---|---|
| `MARK-PAGE` | `DRAFT, not locked` | packages/spine/ride_back.py:120; his by kind: T-005 promise | once on every member page, in its standing header |
| `MARK-SENTENCE` | `DRAFT — not seated` | packages/spine/api/receipt_door.py:138; his by kind: T-009 promise | beside every unseated sentence the product shows under a sentence mark |
| `B-NP-TITLE` | `Campus notice` | packages/spine/api/app.py:1595 | the notice page's title and heading |
| `B-RC-TITLE` | `Report status` | packages/spine/api/receipt_door.py:106 | her receipt page: title and heading |
| `B-RC-REFUSED` | `This link does not open a report here. Check that the whole link was copied. To tell the campus about a problem, make a new report.` | packages/spine/api/receipt_door.py:107 | the one page for every receipt link that opens nothing |
| `B-RC-UNAVAILABLE` | `This page cannot be shown right now. Please try again later.` | packages/spine/api/receipt_door.py:110 | the receipt page when the database cannot answer |
| `B-RP-TITLE` | `Report a campus issue` | web/src/ReportPage.tsx:237 | the report page's heading |
| `B-RP-LABEL` | `What is happening, and where?` | web/src/ReportPage.tsx:243 | the report form's one label |
| `B-RP-LINK` | `Your report's status` | web/src/ReportPage.tsx:352 | the text of her receipt link |
| `B-RP-SEND` | `Send report` | web/src/ReportPage.tsx:254 | the report form's button |
| `B-RP-SENDING` | `Sending…` | web/src/ReportPage.tsx:254 | the same button while the report is being sent |
| `B-STR-404` | `That page does not exist` | web/src/router.tsx:38 | heading for a path that does not exist |
| `B-STR-500` | `Something went wrong here` | web/src/router.tsx:39 | heading for a page that failed to render |
| `B-STR-LINK` | `Go to the report form` | web/src/router.tsx:30 | the way back from either |


---

# 2. THE INVENTORY

28 screens and panels, 158 states. Each screen says who meets it and when, what the record holds that it may show, what it must never show, and each state with the sentence it needs. A screen marked BUILT exists in the product today; PARTLY BUILT exists and is owed more by a ruling or an open issue; NOT BUILT is ruled or filed and has no page yet.

"May claim" and "may not claim" are the truth floor for that state (part 3, TR-01). Where a state's line names a register point (R-nn), the variant marks it in place.

## 2.1 The pages of the web surface

### M-01 · The standing line and the page mark, on every page — BUILT

**Who and when.** Everyone, first, on every page, before anything is known about them. A person in danger reads this and nothing else.

**The record holds.** Nothing about the reader. The two numbers are the campus's.

**Never.** Anything placed before it. A state in which it is absent, including a page that failed to load or to render.

- **M-01.a** · At rest on a page of the web surface. DRAFT TODAY `P-SAFE-WEB`: `Emergency? Call 911 now, or Campus Safety at 555-0199 (demo). This page never waits on AI for an emergency.` (no sentence mark; the page's one mark only); its link DRAFT TODAY `P-SAFE-WEB-LINK`: `Is this an emergency?` (no sentence mark; the page's one mark only); its accessible name DRAFT TODAY `P-SAFE-WEB-NAME`: `Emergency guidance` (no sentence mark; the page's one mark only); then the page mark BUILDER'S `MARK-PAGE`: `DRAFT, not locked`. The numbers are links a phone dials (M3). (R-04, R-05, R-14)
- **M-01.b** · At rest on a page the API writes itself (M-11 to M-16, M-20). SEATED `S-SAFE`: `If this is an emergency, call 911 or campus safety now.` as the page's first words; the page mark once. In the product today this sentence is plain text with no link, and names campus safety with no number. (R-14)
- **M-01.c** · She pressed "Is this an emergency?" and the guidance is opening in place. The header's status says, politely: DRAFT TODAY `P-HELP-OPENING`: `Opening emergency guidance. If it does not open, use this link again to open it as a page. Unsaved report text may be lost.` (no sentence mark; the page's one mark only).
- **M-01.d** · The guidance did not open in place. DRAFT TODAY `P-HELP-UNCONFIRMED`: `Emergency guidance has not opened here. Use this link to open it as a page. Unsaved report text may be lost.` (no sentence mark; the page's one mark only). The link still works as a plain link.
- **M-01.e** · Scripts are off or have not loaded. The link is an ordinary link to the emergency page, and both numbers dial.

### M-02 · The page before any script — BUILT

**Who and when.** A person on one bar, or whose browser runs no script, in the seconds before the report form exists, or for good if it never loads.

**The record holds.** Nothing.

- **M-02.a** · Served, scripts pending or off. Heading DRAFT TODAY `P-DANGER-H`: `If someone may be in danger` (no sentence mark; the page's one mark only); DRAFT TODAY `D-FB-1`: `Call 911 now. Then, if you can, call Campus Safety at 555-0199 (demo). A person answers those numbers.` + its mark `DRAFT — not seated`; DRAFT TODAY `D-FB-2`: `This page works without scripts. Tap a number to call. To report something that is not an emergency, call Campus Facilities at 555-0100 (demo).` + its mark `DRAFT — not seated`. One mark stands for both sentences today (`web/index.html:35`). May not claim that a report can be made here: it cannot, without script; it gives the Facilities number instead.
- **M-02.b** · The page loaded its script and then failed at its root. Only M-01 remains ("an app that mounts and then fails at its React root leaves only the header" (`web/index.html:21-22`)). No words exist for this state beyond the standing line.

### M-03 · The report page: saying what is happening — BUILT

**Who and when.** The person reporting, at the moment she has found something wrong. She may be standing in front of it. She may be frightened and not know whether it is an emergency.

**The record holds.** Before she sends: nothing of hers. One read, the safety posture: `elevate_safety_line` (`packages/spine/api/app.py:1782-1793`). The form has one field, her words (1 to 20,000 characters). The page reports as one constant, `member-demo@example.edu` (`web/src/ReportPage.tsx:16`), self-asserted and unverified.

**Never.** A claim that she is known or signed in. A field that helping does not require ("We know only what helping requires" (`3_Engineering.md:215`)). A step between her and the numbers.

- **M-03.a** · First paint; the posture is not yet known. The emergency guidance is raised above the form under the heading DRAFT TODAY `P-DANGER-H`: `If someone may be in danger` (no sentence mark; the page's one mark only), with the standing line inside it ("uncertainty keeps help prominent. Only a successful, explicit false can reduce it to the permanent root safety strip." (`web/src/ReportPage.tsx:74-75`)). The form is usable at once.
- **M-03.b** · The posture read answered "not elevated". The raised guidance leaves and M-01 remains, unless she is using it: "A safe reply must not remove the link someone is using." (`web/src/ReportPage.tsx:224`)
- **M-03.c** · The posture read failed, or said "elevated". The raised guidance stays. The form stays usable.
- **M-03.d** · The form at rest. BUILDER'S `B-RP-TITLE`: `Report a campus issue`; DRAFT TODAY `P-RP-ID`: `Reporting as {DEV_MEMBER} (local dev session — fictional).` (no sentence mark; the page's one mark only); BUILDER'S `B-RP-LABEL`: `What is happening, and where?`; BUILDER'S `B-RP-SEND`: `Send report`. The button cannot be pressed until there are words (`web/src/ReportPage.tsx:253`), and today nothing says why. (R-16)
- **M-03.e** · Her words reach the limit of 20,000 characters (`web/src/ReportPage.tsx:248`). Today the field stops taking letters and says nothing. BUILDER'S words are needed.
- **M-03.f** · Sending. DRAFT TODAY `P-RP-PENDING`: `Not yet received. If this page closes before confirmation, your report is NOT saved. Call Campus Facilities 555-0100 (demo), or use the manual path.` (no sentence mark; the page's one mark only); the button reads BUILDER'S `B-RP-SENDING`: `Sending…`; the field is locked. May claim: not yet received. May not claim: saved, sent, or received. "The manual path" names nothing a member can find on the page.
- **M-03.g** · Sending, and the network is slow or gone. Today the page waits with no bound: nothing ends the request but her leaving (`web/src/ReportPage.tsx:104-148`). M-03.f's words stand. BUILDER'S words may say that it is still trying; none may say it failed, or that it arrived.
- **M-03.h** · No reply confirmed her report. DRAFT TODAY `D-RP-FAILED`: `We could not confirm that your report was received. Your words are still in the form. You can send them again. To reach someone by phone, call Campus Facilities at 555-0100 (demo). If anyone is in danger, call 911 now.` + its mark `DRAFT — not seated`. Her words are still in the form and she may send again. May not claim it was not received: "A failed reply is not proof the server did not commit." (`web/src/ReportPage.tsx:279`) Sending again may make a second report, and nothing says so today.
- **M-03.i** · The page was closed or reloaded while sending. Everything on the page is gone, and the report may or may not be saved. Nothing can be shown after the fact; M-03.f said so before.
- **M-03.j** · Her words were refused as they stand (a body the door cannot store: the route answers `Invalid report input.`, `packages/spine/api/app.py:80-81`). Today she is shown M-03.h, which tells her to send the same words again. BUILDER'S error words are needed, tied to the field, with her words kept.

### M-04 · The report page: received — BUILT

**Who and when.** The same person, a second later. This is the one moment the product hands her the way back to her report.

**The record holds.** `disposition: admitted`; `receipt` (her link); `safety_line_elevated`. Also `card_id`, `report_id` and `render_token`, which the page holds and never shows.

**Never.** An id of any kind. Her link written anywhere but in the link itself. Her link kept in storage or a cookie (M6).

- **M-04.a** · Received, with her link. DRAFT TODAY `P-RP-ADMITTED`: `Received. Your report is on the record.` (no sentence mark; the page's one mark only); DRAFT TODAY `D-RP-KEEP`: `Keep this link to see what happens to your report. We cannot give it to you again.` + its mark `DRAFT — not seated`; the link BUILDER'S `B-RP-LINK`: `Your report's status` to `/r/{receipt}`. Focus moves to this result and it is announced (`web/src/ReportPage.tsx:175-179`, `:257-263`). The contest control (M-07) follows. May claim: received, on the record. May not claim: read, routed, being worked on, or when. (R-09, R-17)
- **M-04.b** · Received, and no link could be given (a campus that is not fictional, or the link could not be made: `packages/spine/api/app.py:844-850`). DRAFT TODAY `P-RP-ADMITTED`: `Received. Your report is on the record.` (no sentence mark; the page's one mark only) alone. No contest control. No new sentence: "Until words are seated, a receiptless reply gets no new prose." (`web/src/ReportPage.tsx:472-473`)
- **M-04.c** · Received while the understanding service was down (`safety_line_elevated: true`). The raised guidance of M-03.a stays, with the result (`web/src/ReportPage.tsx:132-135`, `:266`).
- **M-04.d** · She leaves this page without keeping her link. It cannot be shown again: the sentence said so. What she can do then is M-15.a's "make a new report", or, once it exists, her own door (M-24). (R-17)

### M-05 · The report page: received and waiting in line — BUILT

**Who and when.** A reporter during a flood of reports.

**The record holds.** `disposition: queued`. No report id, no card, no receipt.

- **M-05.a** · DRAFT TODAY `P-RP-QUEUED`: `Received, and waiting in line. Campus is getting an unusual number of reports right now, so yours is queued rather than opened yet — it is saved, it is not lost, and it will be picked up. It does not have a reference number until then. If this is urgent, do not wait for us. Call Campus Facilities 555-0100 (demo), or 911 if anyone is in danger.` (no sentence mark; the page's one mark only). No link, no contest control. May claim: saved, not lost, will be picked up. May not claim: opened, seen by anyone, or that a reference will appear on this page (issue #445 found that the admitted state shows none either). (R-18)
- **M-05.b** · Queued, and her words named an emergency. The emergency answer, M-06.e. Guidance does not wait for the queue (M4).

### M-06 · The emergency answer on the report page — BUILT

**Who and when.** A person whose words suggested danger. The page replaces the form. The machine decided this by a fixed word rule, before any model read her words. She may be the person in harm's way.

**The record holds.** `emergency_redirect`; the report's disposition; her `receipt`. The page then asks the record to note that this guidance was shown, and holds the reply: `sealed`, `already_sealed` (`packages/spine/api/app.py:479-492`).

**Never.** A claim that the guidance was recorded before the record says so. A claim that anyone is coming, was called, or was told. A wait of any kind before the numbers. The words "you saw" or "you read".

- **M-06.a** · First shown; the record has not yet answered. Heading DRAFT TODAY `P-DF-H`: `If someone may be in danger, call 911 now` (no sentence mark; the page's one mark only), which takes focus (`web/src/ReportPage.tsx:387-394`); DRAFT TODAY `P-DF-1`: `Your words suggest this could be an emergency. Call 911, or Campus Safety at 555-0199 (demo) — a person answers, immediately.` (no sentence mark; the page's one mark only); DRAFT TODAY `P-DF-KEPT`: `Your report was not discarded — it continues on the normal path too, and the campus team will see it.` (no sentence mark; the page's one mark only); DRAFT TODAY `P-DF-RULE`: `This screen is shown by a fixed rule, before any AI reads your report. It errs toward showing you this — a false alarm here is cheap; a missed emergency is not.` (no sentence mark; the page's one mark only); then her link as in M-04.a. Nothing is said about the record yet. (R-04, R-05)
- **M-06.b** · The record confirmed that this guidance was shown. Adds DRAFT TODAY `P-DF-STEP`: `Redirecting you to people is a step we record, not an exit.` (no sentence mark; the page's one mark only) and SEATED `S-325-23`: `This guidance was recorded.`, announced politely.
- **M-06.c** · The record could not be confirmed within ten seconds (`web/src/ReportPage.tsx:361`). SEATED `S-325-24`: `We could not confirm that this guidance was recorded. Do not wait for confirmation — call the numbers above.` and the button SEATED `S-325-25`: `Try recording this guidance again`. Her help does not change. "The numbers above" must be above, in reading order (TR-07).
- **M-06.d** · Trying again. The button cannot be pressed while the attempt runs (`web/src/ReportPage.tsx:482-486`); `S-325-24` stays.
- **M-06.e** · Her report is waiting in line. DRAFT TODAY `P-DF-QUEUED`: `Your report is saved but still waiting in line — campus is receiving an unusual number of reports right now, so it has not been opened yet and has no reference number. Do not wait for it. Call the numbers above.` (no sentence mark; the page's one mark only) in place of `P-DF-KEPT`. Nothing is recorded and nothing says it was ("Sealing anyway would attest a deflection on a record that does not exist." (`web/src/ReportPage.tsx:437-438`)). No link.
- **M-06.f** · No link could be given. The help, and no line about the record (`web/src/ReportPage.tsx:472-476`).
- **M-06.g** · Reached from a contest whose words named an emergency. As M-06.a to M-06.d. Today it says `P-DF-KEPT` even when the contest is waiting in line, which the code names as owed: "a queued contest reads "continues on the normal path", not "waiting in line"" (`web/src/ReportPage.tsx:190-192`). (R-20)
- **M-06.h** · Scripts off. The web page cannot show this answer without script. M-01 and M-02 are what she has.

### M-07 · The contest control on the report page — BUILT

**Who and when.** A reporter who has just been told her report was received, and already believes something about it is wrong. More often she will meet the same control later, on her receipt page (M-13).

**The record holds.** Her `receipt`, sent in the request and nowhere else. The reply: `words` and `mark` (the product's own sentence), `emergency_redirect`.

**Never.** Her name or any identity: "an anchored appeal names nobody" (`packages/spine/api/app.py:277-280`). The seat that holds it. A promise of when.

- **M-07.a** · Offered under her received report. Label DRAFT TODAY `D-CT-LABEL`: `What is wrong with how this was handled?` + its mark `DRAFT — not seated`; button DRAFT TODAY `D-CT-BUTTON`: `Say this is wrong` + its mark `DRAFT — not seated`. Today one mark stands under the form for both (`web/src/ReportPage.tsx:337`). (R-13, R-19)
- **M-07.b** · Sending. Today the form leaves the page and keyboard focus falls to nothing (issue #604). No words exist for this moment. BUILDER'S words are needed, and focus must rest on something she can see.
- **M-07.c** · Taken, and a named human holds it. DRAFT TODAY `D-AP-HELD`: `You said this was wrong. A named human holds that.` + its mark `DRAFT — not seated`. May not name the human. (R-23)
- **M-07.d** · Taken, and no named human holds it. DRAFT TODAY `D-AP-UNHELD`: `You said this was wrong.` + its mark `DRAFT — not seated`. May not claim that anyone holds it, will read it, or will answer.
- **M-07.e** · The reply was lost. SEATED `S-445-LOST`: `We could not confirm that we received your request for review. Please try again.` (seated; not in the product today) in place of `P-CT-FAILED-OLD`. Her words stay in the field, the form stays, and her received report and its link stay as they were.
- **M-07.f** · Her words were refused as they stand. Today she is shown the same words as M-07.e, which are untrue of this state. BUILDER'S error words are needed.
- **M-07.g** · Her words named an emergency. The emergency answer, M-06.g.
- **M-07.h** · After it was taken. The form is not offered again on this page (`web/src/ReportPage.tsx:320-321`). A further contest is made from her receipt page.

### M-08 · The emergency page — BUILT

**Who and when.** A person who pressed "Is this an emergency?", from any page, perhaps with a half-written report behind her.

**The record holds.** Nothing. The page is static and no model is in its path.

- **M-08.a** · Heading DRAFT TODAY `P-DANGER-H`: `If someone may be in danger` (no sentence mark; the page's one mark only); DRAFT TODAY `P-EH-1`: `Call 911 now. Then, if you can, tell Campus Safety: 555-0199 (demo) — they coordinate with emergency services on campus.` (no sentence mark; the page's one mark only); DRAFT TODAY `P-EH-2`: `A person answers those numbers. Nothing on this page — and no AI — stands between you and them.` (no sentence mark; the page's one mark only); the way back DRAFT TODAY `P-EH-BACK`: `Back to reporting a non-emergency campus issue` (no sentence mark; the page's one mark only). (R-44)
- **M-08.b** · She came here with words typed in the report form. They may be gone when she returns; M-01.c said so before she left.

### M-09 · A page that is not there, and a page that failed — BUILT

**Who and when.** A person who followed a broken or mistyped link, or whose page broke. Possibly from a text, on a phone, expecting a notice.

- **M-09.a** · The path does not exist. Heading BUILDER'S `B-STR-404`: `That page does not exist`; DRAFT TODAY `P-STR-BODY`: `The page you asked for is not here — but the numbers above are, and a person answers them.` (no sentence mark; the page's one mark only); link BUILDER'S `B-STR-LINK`: `Go to the report form`. M-01 stands above.
- **M-09.b** · The page failed to render. Heading BUILDER'S `B-STR-500`: `Something went wrong here`; the same `P-STR-BODY`, which is untrue here (issue #445: the page asked for may well exist); `B-STR-LINK`.
- **M-09.c** · A malformed notice link (`/n/`, `/n/a/b`) lands here on purpose, so that a frightened person gets the numbers and not a machine's error (`packages/spine/api/app.py:1877-1885`). As M-09.a.

### M-10 · A machine's answer that reaches a person — NOT BUILT

**Who and when.** A person whose request the web framework answered in its own words. Issue #445 lists them. Each arrives as raw text or JSON with no safety line.

- **M-10.a** · `Not Found`, for a path under the machine prefixes, and for every refused notice or follow-up link (M-19.k, M-20.g). (R-46)
- **M-10.b** · `Method Not Allowed`. (R-46)
- **M-10.c** · `Internal Server Error`. This is also what the notice page, the follow-up question and the opt-out answer today when the database cannot be reached: only the receipt door has a page for that (M-15.b). (R-46)
- **M-10.d** · A list ending `Invalid input.`, for a notice link whose token is not a well-formed id (`packages/spine/api/app.py:86-89`). (R-46)


## 2.2 The page her receipt link opens

The API writes these pages itself (`packages/spine/api/receipt_door.py`). Its own note on the page it writes today: "THE PAGE (D-3's server shape; the member design round replaces it)" (`packages/spine/api/receipt_door.py:324`). This round is that replacement.

### M-11 · Her receipt page: what became of her report — BUILT

**Who and when.** The reporter, returning: an hour later or a month later, on any device, wanting one answer, "what happened?". Or whoever holds her link. After M-17 is built, a texted reporter too, arriving on a phone with no earlier page behind her.

**The record holds.** One read: `Status(key, card_id, place, role, contest)` (`packages/spine/api/receipt_door.py:258-264`). `key` is derived from the card's `base` and `resolve` (`:187-204`), with `returned` when a not-campus verdict was the error. `place` is a label that passed the nameable gate and the person-data register, or nothing. `role` is the label of the owner when the owner is a seat, a team or a unit, never a person (`:205-207`), or nothing. `card_id` is never rendered. No time of any kind is read.

**Never.** Everything in M10. Any other report: "never "joined with another"" (`packages/spine/api/receipt_door.py:195`). A seat's name or handle. Her own words. A time or date, today (R-22).

**The order today** (`packages/spine/api/receipt_door.py:359-376`): the safety sentence; the title; her contest, first; the sentence for the state; `D-11` while the report is still open; `D-12`; the contest form; the page mark. The title is the same in every state: BUILDER'S `B-RC-TITLE`: `Report status`.

- **M-11.a** · Received, and the place can be named. SEATED `S-ST-received`: `We have your report about {place}. It is with the campus. This page will say what happens next.`; DRAFT TODAY `D-11`: `You do not need to report it again.` + its mark `DRAFT — not seated`; DRAFT TODAY `D-12`: `Anyone with this link can see this page and contest in your name, so keep it to yourself.` + its mark `DRAFT — not seated`. May not claim that anyone has read it.
- **M-11.b** · Received, and no place can lawfully be named. DRAFT TODAY `D-ST-received`: `We have your report. It is with the campus. This page will say what happens next.` + its mark `DRAFT — not seated`; `D-11`; `D-12`.
- **M-11.c** · The campus has not decided who will handle it. DRAFT TODAY `D-ST-unrouted`: `We have your report. The campus has not yet decided who will handle it. A person will look at it next.` + its mark `DRAFT — not seated`; `D-11`; `D-12`. Uncertainty is said as uncertainty (TR-02).
- **M-11.d** · Given to an owner; place and owner role both nameable. SEATED `S-ST-routed`: `Your report about {place} has been given to {owner role}.`; `D-11`; `D-12`. The role is a seat, a team or a unit: never a person's name.
- **M-11.e** · Given to an owner; the place or the role cannot be named. DRAFT TODAY `D-ST-routed`: `Your report has been given to the people responsible for it.` + its mark `DRAFT — not seated`; `D-11`; `D-12`.
- **M-11.f** · The work is recorded as done. SEATED `S-ST-done`: `The work you reported at {place} has been recorded as done.`, or with no place DRAFT TODAY `D-ST-done`: `The work you reported has been recorded as done.` + its mark `DRAFT — not seated`; `D-12`. May claim: recorded as done. May not claim: fixed, checked, or confirmed. A report whose fix was verified but whose case is not yet closed still reads this ("D-6: done until proof" (`packages/spine/api/receipt_door.py:202`)).
- **M-11.g** · Closed, and the fix held. SEATED `S-ST-closed_verified`: `Your report about {place} is closed. The fix held.`, or with no place DRAFT TODAY `D-ST-closed_verified`: `Your report is closed. The fix held.` + its mark `DRAFT — not seated`; `D-12`.
- **M-11.h** · Closed, and nobody confirmed the fix. SEATED `S-ST-closed_unverified`: `Your report about {place} is closed. We could not confirm the fix with anyone. If it has not been put right, tell us again.`, or with no place DRAFT TODAY `D-ST-closed_unverified`: `Your report is closed. We could not confirm the fix with anyone. If it has not been put right, tell us again.` + its mark `DRAFT — not seated`; `D-12`.
- **M-11.i** · Not something the campus can act on. SEATED `S-ST-not_campus`: `Your report is not something the campus can act on.` then DRAFT TODAY `D-ST-not_campus`: `If you think that is wrong, report it again and say why.` + its mark `DRAFT — not seated`; `D-12`. The draft tells her to report again; the second sentence he seated for this moment, SEATED `S-ST-not_campus-2`: `If you think that is wrong, you can ask for it to be looked at again.` (seated; not in the product today), is withheld by the code though the page now ends with the contest form. (R-13)
- **M-11.j** · The campus turned it away, that was the error, and it is back with the campus. DRAFT TODAY `P-RC-REENTERED`: `Your report was looked at again. The campus had decided it was not something the campus can act on, and that decision was wrong. It is back with the campus, and a person will look at it next. We do not know yet who will handle it. You do not need to report it again.` (no sentence mark; the page's one mark only); `D-12`.
- **M-11.k** · Opened again. DRAFT TODAY `D-ST-reopened`: `Your report was opened again. We do not know yet what happens next.` + its mark `DRAFT — not seated`; `D-11`; `D-12`.
- **M-11.l** · The page cannot say where the report is. DRAFT TODAY `D-ST-unknown`: `The campus has your report, but this page cannot say where it is now.` + its mark `DRAFT — not seated`; `D-12`. This covers a report merged into another, and it may never say so.
- **M-11.m** · Slow or one bar. The page arrives whole or not at all, and the safety sentence is its first bytes. There is no loading state to draw, and a variant adds none that shows a status before the status is known (TR-10).

### M-12 · Her receipt page: her contests, each with its true state — PARTLY BUILT

**Who and when.** A reporter who said "this is wrong", returning to see whether anyone answered. Issue #624: today her page reads one contest, the newest, so the answer to an earlier one never reaches her.

**The record holds.** Today, one sentence built from the newest contest (`packages/spine/appeal.py:721-763`). After #624, for each contest on her report, in their stored order: whether a named human holds it (never who), the outcome if answered, and for a record-expired outcome the name of the policy.

**Never.** The seat's handle. The seat's typed reason (M9). Who else contested. Another person's contest. An escalation or a page to on-call. A date of the record, for a record-expired answer ("cited by POLICY, never by the record's own dates" (`packages/spine/appeal.py:251`)).

The product composes one contest's words into one paragraph under one mark (`packages/spine/api/receipt_door.py:370-371`, `packages/spine/appeal.py:755-763`). A variant shows one sentence mark for the whole of one entry's words, not one beside each piece.

- **M-12.a** · No contest. Nothing is shown, and nothing is put in its place.
- **M-12.b** · One contest, held by a named human. DRAFT TODAY `D-AP-HELD`: `You said this was wrong. A named human holds that.` + its mark `DRAFT — not seated`. (R-23)
- **M-12.c** · One contest that no named human holds. DRAFT TODAY `D-AP-UNHELD`: `You said this was wrong.` + its mark `DRAFT — not seated`. May not claim anyone holds it or will answer.
- **M-12.d** · Answered: she was covered. DRAFT TODAY `D-AP-ANSWERED`: `Answered: {outcome}.` + its mark `DRAFT — not seated` with DRAFT TODAY `D-AP-OUT-covered`: `you were covered` + its mark `DRAFT — not seated`; then DRAFT TODAY `D-AP-WHY-covered`: `The person who checked found that our notice did reach you.` + its mark `DRAFT — not seated`.
- **M-12.e** · Answered: she should have been covered. `D-AP-ANSWERED` with DRAFT TODAY `D-AP-OUT-should_have_been`: `you should have been covered, and a correction follows` + its mark `DRAFT — not seated`; then DRAFT TODAY `D-AP-WHY-should_have_been`: `The person who checked found that you should have been told, and that we did not tell you.` + its mark `DRAFT — not seated`. "A correction follows" is a promise the page makes on the product's behalf.
- **M-12.f** · Answered: she was correctly not covered. `D-AP-ANSWERED` with DRAFT TODAY `D-AP-OUT-correctly_not_covered`: `you were correctly not covered` + its mark `DRAFT — not seated`; then DRAFT TODAY `D-AP-WHY-correctly_not_covered`: `The person who checked found the problem was not where you were, so no notice went to you.` + its mark `DRAFT — not seated`.
- **M-12.g** · Answered: the record has expired. `D-AP-ANSWERED` with DRAFT TODAY `D-AP-OUT-record_expired`: `the record has expired under {policy}` + its mark `DRAFT — not seated`; then DRAFT TODAY `D-AP-WHY-record_expired`: `We no longer keep the record that would show what happened, so we cannot say more than this.` + its mark `DRAFT — not seated`. `{policy}` is the policy's name. No date.
- **M-12.h** · Answered, where what she contested was how her report was handled. Three of the four why-sentences speak of a notice, and none of that is in her record. HIS TO WRITE `H-04`: `[his sentence: what she is told for each answer a seat may give when she contested how her report was handled; the answers themselves are his to name]` (R-24)
- **M-12.i** · Two or more contests on one receipt: a calm one and a later alarm, an alarm in other words, or a new contest after an answer. Each is its own entry with its own state; none is hidden, merged, or shown as held after it was answered; by keyboard and by screen reader they are met in their stored order. A label that only tells entries apart is BUILDER'S. (R-21, R-22)
- **M-12.j** · A contest that has waited past its clock (issue #634, not built). HIS TO WRITE, IF HE WANTS ONE `H-03`: `[his sentence, if he wants one: what she is told when her contest has waited past its clock]` May not show the escalation, a page, or a handle. (R-25)
- **M-12.k** · The seat that holds her contest, by its published name (issue #548, not built; no published name exists). HIS TO WRITE `H-06`: `[his sentence: how her page names the seat that holds her contest, by its published name and never its handle]` (R-23)

### M-13 · Her receipt page: saying "this is wrong" — BUILT

**Who and when.** A reporter who disagrees with what her page says, at the moment she reads it. Possibly angry, possibly frightened. Her link is her proof; nobody asks who she is.

**The record holds.** One field, `why` (up to 20,000 characters), posted to the page's own address so that her receipt is never written into the page (`packages/spine/api/receipt_door.py:348-356`). The answer is a whole page.

**Never.** A field for her name or contact. Her receipt in the page's body. A contest of anything but this one report.

- **M-13.a** · Offered, last on her page, after `D-12` has said what the link can do. Label DRAFT TODAY `D-CT-LABEL`: `What is wrong with how this was handled?` + its mark `DRAFT — not seated`; button DRAFT TODAY `D-CT-BUTTON`: `Say this is wrong` + its mark `DRAFT — not seated`. (R-13, R-19)
- **M-13.b** · Taken. Her page again, her contest leading (M-12.b or M-12.c).
- **M-13.c** · Her words were refused as they stand (empty, invisible, or not storable). Today her page comes back unchanged with nothing said and nothing kept (`packages/spine/api/app.py:744-746`). BUILDER'S error words are needed, tied to the field, with her words kept.
- **M-13.d** · She contests again, in calm words, inside 24 hours, while her first contest is unanswered. Nothing new is written and her new words are not kept ("the SAME IDENTITY collapses into her open, unanswered appeal, and a later submission's words are not kept" (`packages/spine/appeal.py:73-76`)). Today the page looks exactly as in M-13.b. HIS TO WRITE `H-05`: `[his sentence: what she is told when she contests again while her earlier contest is still open, and her new words are not kept]` (R-26)
- **M-13.e** · Her words named an emergency. The emergency answer, M-14.
- **M-13.f** · The database could not answer. BUILDER'S `B-RC-UNAVAILABLE`: `This page cannot be shown right now. Please try again later.`. She cannot tell whether her contest was taken. The sentence he seated for this moment on the other page is `S-445-LOST`. (R-27)
- **M-13.g** · She reloads, or goes back, after sending. The page she holds is the answer to her sending, so her browser offers to send again. (R-28)
- **M-13.h** · The network failed on the way. She sees her browser's own error page and nothing of the product's: no safety line, no way to report. (R-27)

### M-14 · The emergency answer to a contest, at her receipt's address — BUILT

**Who and when.** A reporter whose contest named danger. The page she gets is not her status page.

**The record holds.** Whether her contest was taken or waits in line. The record notes that this page was sent, never that she saw it (M5).

- **M-14.a** · Her contest was taken. SEATED `S-SAFE`: `If this is an emergency, call 911 or campus safety now.`; heading DRAFT TODAY `D-DF-HEADING`: `If someone may be in danger, call 911 now` + its mark `DRAFT — not seated`; DRAFT TODAY `D-DF-1`: `Your words suggest this could be an emergency.` + its mark `DRAFT — not seated`; DRAFT TODAY `D-DF-2`: `Call 911, or Campus Safety at 555-0199 (demo) — a person answers, immediately.` + its mark `DRAFT — not seated`; DRAFT TODAY `D-DF-RECEIVED`: `We received what you said, and the campus will see it too.` + its mark `DRAFT — not seated`. In the product today the numbers are plain text here; M3 asks for links. (R-28)
- **M-14.b** · Her contest waits in line. As M-14.a with DRAFT TODAY `D-DF-QUEUED`: `We saved what you said, but it is still waiting in line. Do not wait for it.` + its mark `DRAFT — not seated` in place of `D-DF-RECEIVED`. Nothing is recorded as sent.

### M-15 · The receipt door's refusals — PARTLY BUILT

**Who and when.** A person whose link opens nothing: she copied half of it, it was never valid, or the campus has since changed the key that signed it. Or a person probing. The page cannot know which, and must not say.

- **M-15.a** · The link opens nothing here. `S-SAFE`; `B-RC-TITLE`; BUILDER'S `B-RC-REFUSED`: `This link does not open a report here. Check that the whole link was copied. To tell the campus about a problem, make a new report.`. One page for every cause (M13). It keeps the safety sentence and the way to report. (R-30)
- **M-15.b** · The page cannot be shown right now. `S-SAFE`; `B-RC-TITLE`; `B-RC-UNAVAILABLE`.
- **M-15.c** · The link has been opened too often and must wait (issue #630, not built and not decided). HIS TO WRITE `H-02`: `[his sentence: what she is told when her link has been opened too many times and she must wait]` The page keeps the safety line and the way to report, delays neither, and takes nothing from her right to be answered by a named human (M19). (R-29)

### M-16 · The page of a question that names no report — BUILT

**Who and when.** A person who asked "was I covered, and why not?" (M-26) and kept the link she was given. The same door serves it (`packages/spine/api/app.py:622-646`).

**The record holds.** One sentence: held or not, and the outcome if answered.

**Never.** A form: "An appeal's own page has no form and keeps D12's first words." (`packages/spine/api/receipt_door.py:47`) Anything of M-12's "never".

- **M-16.a** · Asked; a named human holds it. `D-AP-HELD`; DRAFT TODAY `D-12A`: `Anyone with this link can see this page, so keep it to yourself.` + its mark `DRAFT — not seated`.
- **M-16.b** · Asked; no named human holds it. `D-AP-UNHELD`; `D-12A`.
- **M-16.c** · Answered: covered. As M-12.d; `D-12A`.
- **M-16.d** · Answered: should have been covered. As M-12.e; `D-12A`.
- **M-16.e** · Answered: correctly not covered. As M-12.f; `D-12A`.
- **M-16.f** · Answered: the record has expired. As M-12.g; `D-12A`.

### M-17 · A texted reporter's way back — NOT BUILT

**Who and when.** A person who reported by text. Issue #637: today she is told her report was received and nothing else, ever. When built, the reply carries her way back, and she opens it from the text thread, on the phone she reported with. Whoever holds the phone holds the way back.

**The record holds.** What M-11 holds. Her number opens nothing by itself (ruling 145).

**Never.** A reply to a stranger's number shaped differently from a reply to a member's. A link that opens nothing.

- **M-17.a** · The reply to an admitted text (a text, not a page; shown as plain quoted text beside the page it opens). Today: DRAFT TODAY `P-SMS-RECEIVED`: `Your report was received.` (no mark of either kind on this page today) and DRAFT TODAY `P-SMS-SAFETY`: `If this is an emergency, call 911 or campus safety now.` (no mark of either kind on this page today). Added: HIS TO WRITE `H-01`: `[his sentence: the sentence in the reply to her text that tells her how to return to her report]` (R-31)
- **M-17.b** · She opens her link on her phone. M-11, at 320 CSS pixels, with nothing before it: the page must make sense to someone who never saw M-04.
- **M-17.c** · Her text waited in line. DRAFT TODAY `P-SMS-QUEUED`: `Your report was received and is queued — not yet processed.` (no mark of either kind on this page today). No link is given until one opens something.
- **M-17.d** · Her text named an emergency. DRAFT TODAY `P-SMS-REDIRECT`: `If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was still received.` (no mark of either kind on this page today) leads the reply, and nothing is placed before it.
- **M-17.e** · Her phone cannot open a link. Whether she is owed the contest by text alone is reserved to the founder. Nothing is drawn that says she has it. (R-31)

### M-18 · A queued report's reference — NOT BUILT

**Who and when.** A reporter whose report waited in line (M-05), who today holds nothing. Issue #485 gives her a reference that still resolves once her report is opened.

- **M-18.a** · What she is given on M-05. HIS TO WRITE `H-27`: `[his sentence: what a reporter whose report waits in line is told she holds, and what its page says before her report is opened]` (R-18)
- **M-18.b** · The page her reference opens before her report is opened. `S-SAFE`; the same `H-27`; the way to report. May not use `S-ST-received` unless the record then holds what it says.
- **M-18.c** · After her report is opened. M-11.


## 2.3 The pages a link in a message opens

### M-19 · The notice page — PARTLY BUILT

**Who and when.** The person in harm's way: a recipient of a campus notice, opening the link at the end of a text or an email whose words are one of the seven ratified bodies (`S-NT-…` in part 1.6.1). Each ordinary body tells her: `Open the link in this message for what is known.` Each correction body: `Open the link in this message for what changed.` She may be at the place named, deciding what to do. Or anyone the message was forwarded to. "THE NOTICE PAGE — the honest end of an SMS, and the ONLY place a recipient meets what a named human approved." (`packages/spine/api/app.py:1284-1285`)

**The record holds.** `owner_ref`, `expiry`, `state`, `approver_ref`, `approved_at`, and whether this opening was counted (`packages/spine/api/app.py:1357-1367`, `:1436-1438`). The notice's own words are in the record (the signed body, with the named human's typed line) and are not read by this page today.

**Never.** Any other person (M11). Who else received it, or how many. Her own number or address. `delivery_id`, `card_id`. A handle (M12): today the page prints `owner_ref` and `approver_ref` raw (R-33). The words "read", "delivered" or "seen". A validity that outlives the notice.

**The order today** (`packages/spine/api/app.py:1590-1631`): heading; a banner if the notice is over; owner; approval; validity; the sentence that the content is absent; the sentence about the count; and last, the emergency sentence. No page mark. Its own note: "The DESIGNED page is the founder's design loop" (`packages/spine/api/app.py:1547-1549`).

- **M-19.a** · Live. Heading BUILDER'S `B-NP-TITLE`: `Campus notice`; DRAFT TODAY `P-NP-OWNER`: `Owner: {owner_ref}.` (no mark of either kind on this page today); DRAFT TODAY `P-NP-APPROVED`: `Approved by {approver_ref} on {approved_at}.` (no mark of either kind on this page today); DRAFT TODAY `P-NP-IS-VALID`: `This notice is valid until {expiry}.` (no mark of either kind on this page today); DRAFT TODAY `P-NP-NOCONTENT`: `This page carries the record of who authorized this notice. The notice's own content is not published here yet.` (no mark of either kind on this page today); then DRAFT TODAY `P-NP-COUNTED`: `Opening this page was counted as a page fetch on this notice's delivery record. A fetch is not a claim that anyone read it.` (no mark of either kind on this page today) or DRAFT TODAY `P-NP-NOTCOUNTED`: `Opening this page was not added to this notice's delivery record.` (no mark of either kind on this page today), each followed by DRAFT TODAY `P-NP-DEVICE`: `Nothing about your device or location is added to that record.` (no mark of either kind on this page today); last DRAFT TODAY `P-NP-911`: `If this is an emergency, call 911.` (no mark of either kind on this page today). (R-14, R-15, R-33, R-34)
- **M-19.b** · Live, with the notice's own words on the page (ruled, not built). The signed body as she received it, for example SEATED `S-NT-ordinary.urgent`: `Campus notice about {place}. Someone is being harmed by this today. They cannot get in, get out, or get what they need. {instruction}Open the link in this message for what is known. If this is an emergency, call 911. — {campus}`, with `{instruction}` filled by a named human's line or empty. What else "what is known" holds is not established. (R-32)
- **M-19.c** · Ended by a human. DRAFT TODAY `P-NP-OVER-resolved`: `This notice has been resolved.` (no mark of either kind on this page today) then DRAFT TODAY `P-NP-KEPT`: `It is shown so the record of what you were told does not vanish.` (no mark of either kind on this page today); validity as DRAFT TODAY `P-NP-WAS-RECORDED`: `Its recorded expiry was {expiry}.` (no mark of either kind on this page today); `P-NP-NOTCOUNTED`. "AN EXPIRED NOTICE STILL RENDERS, saying so with its date — a notice that silently vanishes is a rewrite of what the institution told someone" (`packages/spine/api/app.py:1333-1335`)
- **M-19.d** · Ended: its state is expired. DRAFT TODAY `P-NP-OVER-expired`: `This notice has expired.` (no mark of either kind on this page today) then `P-NP-KEPT`; `P-NP-WAS-RECORDED`.
- **M-19.e** · Its clock ran out while its state still read live. DRAFT TODAY `P-NP-CLOCK`: `This notice has expired — it expired on {expiry}.` (no mark of either kind on this page today) then `P-NP-KEPT`; validity as DRAFT TODAY `P-NP-WAS-VALID`: `This notice was valid until {expiry}.` (no mark of either kind on this page today). The two endings are different facts and the page says which.
- **M-19.f** · Withdrawn, or never approved: an anomaly, because she is holding the message. DRAFT TODAY `P-NP-OVER-withdrawn`: `This notice was withdrawn before it was ever approved, and a message should not have gone out for it.` (no mark of either kind on this page today) or DRAFT TODAY `P-NP-OVER-rejected`: `This notice was not approved, and a message should not have gone out for it.` (no mark of either kind on this page today); then `P-NP-KEPT`.
- **M-19.g** · A state the page does not know. DRAFT TODAY `P-NP-UNKNOWN`: `The status of this notice could not be determined, so this page does not say whether it is still in effect.` (no mark of either kind on this page today), and no sentence that implies an ending ("NEITHER DEFAULT IS SAFE, WHICH IS WHY THERE ARE THREE OUTCOMES." (`packages/spine/api/app.py:942`)). No validity is claimed.
- **M-19.h** · No approval is on record. DRAFT TODAY `P-NP-NOAPPROVAL`: `This page's notice carries no recorded approval, which should not happen; nothing was sent on its authority.` (no mark of either kind on this page today) in place of the approval line.
- **M-19.i** · No expiry is on record. DRAFT TODAY `P-NP-NOEXPIRY`: `No expiry was recorded for this notice.` (no mark of either kind on this page today) in place of the validity line.
- **M-19.j** · The notice was corrected (ruling 216; not built). "The page leads with what is true now and says this notice was corrected; once the people it harmed have been told first (your covenant's order), the original words are shown beneath, marked as withdrawn, so the record of what she was told does not vanish." (`PRODUCT_RULINGS.md:1126`) HIS TO WRITE `H-11`: `[his sentence: that this notice was corrected]` and HIS TO WRITE `H-12`: `[his sentence: the mark on the withdrawn original's words]` Until every harmed person has been told or has a human going to them, the page shows the correction alone. (R-32)
- **M-19.k** · The link opens nothing. Today she receives raw JSON holding DRAFT TODAY `P-NF-JSON`: `no such notice page` (no mark of either kind on this page today), with no safety line. HIS TO WRITE `H-08`: `[his sentence: what a person is told when a notice link or a follow-up link opens nothing: one sentence for every cause]` One page for every cause (M13). (R-35)

### M-20 · The follow-up question: "did the fix hold?" — BUILT

**Who and when.** A reporter who texted, at a number the intake matched to a member, after the work was recorded as done and a named operator approved asking her. She arrives from the text `S-RB-SMS`, on her phone, some time within 72 hours, and may be standing at the place. The page asks one question.

**The record holds.** The ask's `leaf` (which of twelve questions), the place label, and then her answer (`packages/spine/ride_back.py:148-150`, `:827-837`). The window's end is in the record and the page does not say it.

**Never.** Her number. The approver. An id. The token anywhere but in the three answers' targets. A claim about who held the link ("it does not claim who held the link" (`packages/spine/ride_back.py:863-865`)).

**The page today**: the safety sentence; the lead; the question as the legend of a group of three buttons; the page mark. Its title is the question. It has no heading.

- **M-20.a** · The question. `S-SAFE`; SEATED `S-RB-LEAD`: `You told us about {place}. The work has been recorded as done. One question, from where you are:`; one of the twelve questions, for example SEATED `S-RB-Q-access.entrance`: `You reported a door or entrance that could not be used. Can it be used now?` (the others: `S-RB-Q-access.wayfinding`, `S-RB-Q-utility.lighting`, `S-RB-Q-utility.hot_water`, `S-RB-Q-condition.water_intrusion`, `S-RB-Q-condition.surface_obstruction`, `S-RB-Q-condition.environmental`, `S-RB-Q-condition.pest`, `S-RB-Q-service.custodial`, `S-RB-Q-service.waste`, `S-RB-Q-service.grounds`, `S-RB-Q-service.food_operations`); the three answers, in this order: SEATED `S-RB-A-YES`: `Yes`, SEATED `S-RB-A-NO`: `No`, SEATED `S-RB-A-UNSURE`: `I can't tell from here`. Yes always means the fix held.
- **M-20.b** · She answered Yes. SEATED `S-RB-THANKS`: `Thank you. That is recorded against your report.`. Her answer closes the question; the link is then spent.
- **M-20.c** · She answered No. `S-RB-THANKS`. The work reopens (ruling 134) and the page does not say so. HIS TO WRITE, IF HE WANTS ONE `H-10`: `[his sentence, if he wants one: what she is told after a No (that the work is opened again), after a second No (that a named human now holds it), and after "I can't tell from here" (that she may still answer, and until when)]` (R-37)
- **M-20.d** · She answered No a second time, after a second fix. `S-RB-THANKS`; "After a second No the card escalates to a named human" (`PRODUCT_RULINGS.md:586`). The same `H-10`. (R-37)
- **M-20.e** · She answered "I can't tell from here". `S-RB-THANKS`. Nothing is sealed and the question stays open until its window ends ("seals nothing and leaves the window running" (`exchange/SEATED_SENTENCES_2026-09-24.md:17`)); she may come back and answer. The same `H-10`. May not claim more than "recorded against your report". (R-37)
- **M-20.f** · A Yes cannot be taken now (the case is held back while people are still owed a notice, or danger was named). The page still offers three answers and answers her Yes as it answers a dead link: "It is left so because the alternative is a page whose buttons differ by state: a surface for the founder's member design round (ruling 147), not this unit." (`packages/spine/ride_back.py:855-859`) A page whose answers differ by state tells a link's holder about the case. (R-36)
- **M-20.g** · The link opens nothing: it was answered, its 72 hours ended, it was never valid, or no place can lawfully be named. Raw JSON today (`P-NF-JSON`). The same `H-08` as M-19.k, and the same one page (M13). (R-35)
- **M-20.h** · Before she answers. Nothing on the page says that her answer will be recorded against her report, or what a No sets in motion. HIS TO WRITE, IF HE WANTS ONE `H-09`: `[his sentence, if he wants one: what she is told, before she answers, about what her answer does]` (R-37)
- **M-20.i** · Her phone or her carrier fetched the link before she did. Nothing changed: the page reads and writes nothing until an answer is pressed (M14).

### M-21 · The same question, to people beyond the reporter — NOT BUILT

**Who and when.** A person affected by a problem who did not report it, asked whether the fix holds from where she is. Seated on 24 September 2026 (the sheet's section 2); no code asks it yet.

- **M-21.a** · The question. `S-SAFE`; SEATED `S-AS-LEAD`: `A problem near {place} was reported and the work has been recorded as done: {leaf phrase}. From where you are, has it been put right?` (seated; not in the product today).
- **M-21.b** · Its answers: SEATED `S-AS-ANSWERS`: `Answers: Yes · No · I don't use that place.` (seated; not in the product today) The third answer differs from M-20's. The exact bytes of each button are not established in code.
- **M-21.c** · After an answer. `S-RB-THANKS` speaks of "your report", and she made none. HIS TO WRITE `H-31`: `[his sentence: what a person who did not report is told after she answers whether a fix held]` (R-38)

### M-22 · The follow-up question for a reporter who used the web — NOT BUILT

**Who and when.** A web reporter with a contact on file, once a web report has its real author (M-24). Ruling 207: "the ask goes by email with the same one-tap answer, and waits at her door too" (`PRODUCT_RULINGS.md:634`).

- **M-22.a** · The email that asks. HIS TO WRITE `H-13`: `[his sentence: the email that asks a web reporter whether the fix held]` Opening its link changes nothing (M14); the answer is given by a button on the page, M-20.a. (R-38)
- **M-22.b** · The question waiting at her own door. An entry of her record (M-25.g), with M-20.a's words.

### M-23 · The email opt-out — BUILT

**Who and when.** A member who received a campus email and wants no more routine ones, from the link in that email. Also a mail scanner, which opens every link, and a mail client's one-press unsubscribe.

**The record holds.** Only that the link is this campus's and unused. The page knows the address and shows none of it (M11).

**Never.** The address. A promise wider than this channel and this address (ruling 116: per channel). A claim that emergency alerts stop.

**The page today**: title and heading; the lines; the button; and last, the emergency sentence. No safety sentence first, and no page mark (R-14, R-15).

- **M-23.a** · Before the act. Title, heading and button all read DRAFT TODAY `P-OPT-TITLE`: `Stop routine email` (no mark of either kind on this page today); DRAFT TODAY `P-OPT-WHAT`: `This stops routine campus notices by email to the address this link was sent to. Emergency alerts may still be sent to it. Text messages are not affected.` (no mark of either kind on this page today); DRAFT TODAY `P-OPT-NOTHING-YET`: `Opening this page changed nothing. Only the button below stops the email.` (no mark of either kind on this page today); last `P-NP-911`. "The button below" must be below, in reading order (TR-07).
- **M-23.b** · After the act. Title and heading DRAFT TODAY `P-OPT-TITLE-DONE`: `Routine email stopped` (no mark of either kind on this page today); DRAFT TODAY `P-OPT-DONE`: `Routine email to this address is stopped. Emergency alerts may still be sent to it.` (no mark of either kind on this page today); DRAFT TODAY `P-OPT-TEXTS`: `Text messages are not affected: to stop routine texts, reply STOP to a campus text.` (no mark of either kind on this page today); DRAFT TODAY `P-OPT-NOUNDO`: `Nothing here can turn routine email back on yet.` (no mark of either kind on this page today); last `P-NP-911`. That it cannot be undone here is said only now, after it is done. (R-39)
- **M-23.c** · The link stops nothing. Today she receives raw JSON holding DRAFT TODAY `P-OPT-REFUSED`: `This link stops nothing: it is not one this campus sent, it was already used, email to this address is already stopped, or this campus now checks links with a different key than the one that signed it.` (no mark of either kind on this page today). One sentence for every cause (M13). (R-35)
- **M-23.d** · The button is pressed twice. The second press is refused exactly as M-23.c (`packages/spine/api/app.py:1712-1717`), though the first one worked.


## 2.4 Her own door: the one-time code, her record, and the standing question

Ruling 144 rules this door. He has seated its first 22 sentences (ruling 325, rows 1 to 22). No page of it exists: the two files those rows name are not in the tree. "Seating authorizes these 25 sentences as the wording for the places the table names, and nothing more." (`PRODUCT_RULINGS.md:1302`) A variant uses each row for the place the table names and for nothing else.

### M-24 · The one-time code door — NOT BUILT

**Who and when.** A current member with a contact on file who wants to see her own record: what she was sent, what she reported, what was decided. On any device, possibly a shared one. She has no link; that is why she is here.

**The record holds.** As ruled and registered: a six-digit code, good for ten minutes, five attempts in fifteen minutes (`exchange/PROVISIONAL_SETTINGS.md:32`); the code travels on the fake wires. Whether her contact is on file is never shown.

**Never.** Anything that differs between a contact that is on file and one that is not (M13). Her contact shown back on a page a second person may see. A puzzle, or a code that cannot be pasted (part 3, A-12).

- **M-24.a** · Asking for a code. Title SEATED `S-325-01`: `Get a sign-in code` (seated; not in the product today); SEATED `S-325-02`: `Enter your phone number or email address linked to campus. If it is on file, we will send a code to it.` (seated; not in the product today); label SEATED `S-325-03`: `Phone number or email address` (seated; not in the product today); button SEATED `S-325-04`: `Send a code` (seated; not in the product today).
- **M-24.b** · After asking, whether or not the contact is on file. Title SEATED `S-325-05`: `Check your phone or email` (seated; not in the product today); SEATED `S-325-06`: `If that phone number or email address is on file, a code is on its way. Enter the code below, with the same phone number or email address.` (seated; not in the product today); label SEATED `S-325-07`: `Sign-in code` (seated; not in the product today); button SEATED `S-325-08`: `Sign in` (seated; not in the product today). One page for both cases. Row 6 asks her to enter the same contact again. (R-40)
- **M-24.c** · The message she receives (a text or an email, not a page; shown as plain quoted text). Subject SEATED `S-325-09`: `Your sign-in code` (seated; not in the product today); SEATED `S-325-10`: `Your sign-in code is {code}. It expires in {minutes} minutes. Do not share it with anyone. If you did not ask for it, ignore this message.` (seated; not in the product today).
- **M-24.d** · The code is wrong, or has expired. HIS TO WRITE `H-14`: `[his sentence: what she is told when the code is wrong or has expired: one sentence for both, which says nothing about whether her contact is on file]` What she typed is not lost, and she can ask for a new code from where she is. (R-40)
- **M-24.e** · Too many tries. HIS TO WRITE `H-15`: `[his sentence: what she is told when too many codes were tried and she must wait]` The safety line and the way to report stay; neither waits (M19). (R-40)
- **M-24.f** · Signed in. Title SEATED `S-325-11`: `You are signed in` (seated; not in the product today); SEATED `S-325-12`: `Your code was accepted, and this browser is signed in.` (seated; not in the product today); link SEATED `S-325-15`: `See your record` (seated; not in the product today); control SEATED `S-325-16`: `Sign out` (seated; not in the product today).
- **M-24.g** · One more step is needed. Title SEATED `S-325-13`: `One more step needed` (seated; not in the product today); SEATED `S-325-14`: `Your code was accepted. A second check is needed before your record can be shown, and that step is not open yet. If you need help now, contact your campus safety office. In an emergency, call 911.` (seated; not in the product today). The step it names does not exist yet (the stricter door for a member who has left). (R-40)
- **M-24.h** · Signed out. Title SEATED `S-325-21`: `Signed out` (seated; not in the product today); SEATED `S-325-22`: `This browser is now signed out. If this is a shared device, close this window too.` (seated; not in the product today).
- **M-24.i** · Her sign-in ended while she was doing something. HIS TO WRITE `H-16`: `[his sentence: what she is told when her sign-in has ended while she was doing something]` Nothing she typed is thrown away without her being told, and reporting never requires signing in. (R-40)

### M-25 · Her own record — NOT BUILT

**Who and when.** A member who has just signed in, wanting to know what the system holds and did about her. Perhaps the person who was never warned.

**The record holds.** As the architecture gives it: "Any member may view their record: notices addressed to them, delivery states, their reports' dispositions — redacted of others' person-data; the access itself is logged" (`ARCHITECTURE.md:1155-1158`). Two kinds have seated labels (rows 19 and 20). What fields its pages will serve is not established: no code exists.

**Never.** Another person's data, in any entry: "The affected may see their own record, redacted of other people's data" (`3_Engineering.md:220`). Who reported a thing she was notified about. A seat's handle or typed reason. For a delivery, any word stronger than the record's ceiling: "gateway_accepted is the ceiling claim, never "read"" (`design/console/DESIGN.md:463-464`).

- **M-25.a** · A record with entries. Title SEATED `S-325-17`: `Your record` (seated; not in the product today); the kinds SEATED `S-325-19`: `A notice sent to you` (seated; not in the product today) and SEATED `S-325-20`: `A need you told us about` (seated; not in the product today); SEATED `S-325-18`: `Anything that needs a further check is not shown here.` (seated; not in the product today); `S-325-16`.
- **M-25.b** · A report she made, as an entry. No label is seated for it. HIS TO WRITE `H-17`: `[his sentence: the label for a report she made, in her record]` Its status reads as M-11. Today no web report is recorded as hers: every one is filed under one constant. (R-41)
- **M-25.c** · A notice sent to her, with how far it got. `S-325-19`; HIS TO WRITE `H-20`: `[his sentence: how the state of a notice's delivery is said to the member it was sent to]` May not say read, seen or delivered beyond what the record holds. (R-41)
- **M-25.d** · Nothing to show. HIS TO WRITE `H-18`: `[his sentence: what she is told when her record holds nothing to show]` No filler. (R-41)
- **M-25.e** · Something is withheld. For a further check: `S-325-18`. For another person's data: HIS TO WRITE `H-21`: `[his sentence: what she is told where something about another person is withheld from her record]` A withheld thing says it is withheld, and why. (R-41)
- **M-25.f** · Each look at her record is itself recorded (`access.member_view`). HIS TO WRITE, IF HE WANTS ONE `H-19`: `[his sentence, if he wants one: that each look at her record is recorded]` (R-41)
- **M-25.g** · The follow-up question waiting for her (M-22.b), with M-20.a's words.
- **M-25.h** · Her contests and the answer to her standing question, as entries (issue #496: her "held, warned and appeal standing"). Words as M-12 and M-16.

### M-26 · The standing question: "was I covered, and why not?" — NOT BUILT

**Who and when.** A person in harm's way who was never told, and who filed no report. "The member surface carries the standing question the covenant grants — "was I covered, and why not?" — two ways: as a first-class action on any notice, disposition, or card a member can see of their own, and as an UN-ANCHORED standing action" (`ARCHITECTURE.md:1104-1107`). Today only a program can ask it. Where its screen lives is a framed decision (issue #631); its recommendation, which this round draws, is: at her own door once the code admits her, with one plain link to it from the report page.

**The record holds.** What she says (`content_text`), `where` (up to 500 characters), `when` (up to 200) (`packages/spine/api/app.py:204-230`). The reply: the product's sentence and its mark, and a link to the answer, given only when her question opened and did not fold into one already open.

**Never.** An answer to someone who has not been proved to be her: a "covered" answer can disclose a protected fact. A named human's handle. Anything of M-12's "never".

- **M-26.a** · The link on the report page. HIS TO WRITE `H-22`: `[his sentence: the words of the link on the report page that offers the standing question]` (R-42)
- **M-26.b** · The question's form, at her own door. HIS TO WRITE `H-23`: `[his sentence: what she is asked when she asks whether she should have been covered: what happened, where, when, and the button]` (R-42)
- **M-26.c** · Taken. `D-AP-HELD` or `D-AP-UNHELD`, with the sentence mark. The product's sentence here is the contest's: "You said this was wrong." (R-42)
- **M-26.d** · She asks again inside 24 hours while her first question is open. It folds into the first; her new words are not kept; no new link is given. The same `H-05` as M-13.d. (R-26)
- **M-26.e** · Her question waits in line. "the overflow row is NOT a receipt — a queued appeal gets no appeal id" (`packages/spine/appeal.py:667-669`): she is given nothing by which to read the answer later. HIS TO WRITE `H-24`: `[his sentence: what she is told when her question is saved but waits in line, and she is given no way back to its answer]` (R-42)
- **M-26.f** · Her words named an emergency. The emergency answer.
- **M-26.g** · Answered. M-16.c to M-16.f, or the same words as an entry of her record (M-25.h).

## 2.5 What applies to every page

### M-27 · Her language, and its direction — NOT BUILT

**Who and when.** A member who reads Spanish, or another language, or a script written right to left. Every page above. Today every page is English: "The page is English (lang=en): a member's language on the record (his decision of 2026-10-01) is another unit's." (`packages/spine/api/receipt_door.py:37-38`)

**The record holds.** Her language, once it is on the record (ruling 187), which a link's holder may not have. A reviewed variant of a sentence where one exists.

**Never.** A translation written by a designer or a machine and shown as reviewed. English shown as though it were her language.

- **M-27.a** · A page in a reviewed language. Drawn with pseudo-localised text (the same sentences, each letter marked and the length padded by 40 per cent), never with a translation. `lang` is set on the page. Nothing clips at 320 CSS pixels.
- **M-27.b** · English, because no reviewed version exists in her language. HIS TO WRITE `H-25`: `[his sentence: the sentence that says this page is in English because no reviewed version exists in her language]` (R-45)
- **M-27.c** · The emergency answer in two languages at once (ruling 348: "a Spanish word that trips the tripwire brings up an emergency message in both languages, carrying a DRAFT mark, and that message is his to seat" (`PRODUCT_RULINGS.md:1330`)). HIS TO WRITE `H-26`: `[his sentence: the emergency message shown in two languages]` Each block carries its own `lang`. The numbers come before both. (R-45)
- **M-27.d** · Right to left. The same page mirrored by one attribute on its root. Numbers, codes and her link stay left to right.

### M-28 · The route to a named human — NOT BUILT

**Who and when.** Anyone about whom the system holds a record, member or not, who wants to ask. Ruling 206: "Every member page carries a route to ask." (`PRODUCT_RULINGS.md:1457`) No page carries it today.

- **M-28.a** · The route, on every member page. HIS TO WRITE `H-29`: `[his sentence: the words of the route by which a person asks a named human about what the system holds on her]` It never stands before the safety line. (R-43)
- **M-28.b** · The request itself and its answer belong to issue #528 and are not drawn in this round. A variant shows where the route leads and stops there. (R-43)


---

# 3. THE FLOOR

A variant that fails a check below is below the floor, and the rubric of part 5 is not applied to it until the failure is cured or the founder's register carries it. The floor is WCAG 2.2 AA (M21) and the product's truth laws (part 1.5).

Each check says how a judge applies it. **Tool** means the check tool reports it. **Eye** means the judge reads the page, its markup and its CSS. No check here is a measurement in a browser; where a browser is the only true instrument the check says REASONED, and the judge writes the reasoning down.

**The check tool.** `check/floor-check.cjs`, beside this brief, run from the repository's `web` folder so that jsdom 30.0.1 and axe-core 4.12.1 resolve:

`cd [home] && node <this folder>/check/floor-check.cjs <variant folder>`

It reads the variant's `pages/*.html` and its CSS, the words register (`check/words.json`), the state list (`check/states.json`) and the sealed candidate's own token values, and prints one line per finding: `FAIL` (below the floor), `LIST` (for the judge's eye) or `OK`. It changes nothing. Its two fixtures, `check/fixture-pass` and `check/fixture-fail`, are its own test pages: they are not designs, and no variant starts from them. Run on 22 November 2026, the first gave no failure and the second gave nine, each one planted. It cannot see layout, colour as rendered, or focus: jsdom has no layout engine, and the repository's own suite says of the same limit: "INCOMPLETE IS NOT A PASS." (`web/src/a11y.test.tsx:329-332`)

## 3.1 The accessible route reaches the same outcome

| # | the requirement | how a judge applies it |
|---|---|---|
| A-01 | **No machine-found violation.** axe-core, rule sets WCAG 2.0, 2.1 and 2.2 at A and AA, on every page. | Tool: zero violations. Every rule axe reports `incomplete` is listed; the variant's `CHECK.txt` argues each one, and the judge accepts or refuses the argument. |
| A-02 | **Keyboard alone.** Every act of every state is reached and done with Tab, Shift+Tab, Enter and Space, in an order that follows the reading order. Nothing traps focus. | Tool: no `tabindex` above 0; no click handler on an element that is not a link, a button or a field; CSS `order` and absolute positioning are listed. Eye: walk the tab order in the markup against the visual order. |
| A-03 | **Focus is visible and never hidden.** Every link, button and field shows the sealed ring (2 px ink, 2 px offset). Nothing pinned to the screen can cover a focused control. | Tool: a `:focus-visible` rule with a 2 px outline and 2 px offset exists; `outline: none` is listed; `position: sticky` and `fixed` are listed. Eye: if anything is pinned, the page declares scroll padding at least as tall as what is pinned, at a 320 by 480 screen. REASONED. |
| A-04 | **Targets.** Every control is at least 24 by 24 CSS pixels, or has that much clear space, except a link inside a sentence. | Tool: lists every button, field and standalone link whose CSS gives no minimum height. Eye: add up padding, line height and font size. REASONED. |
| A-05 | **Reflow and text spacing.** At 320 CSS pixels wide nothing scrolls sideways and nothing is clipped; at 200 per cent text size and with the user's spacing nothing is lost. | Tool: a width or minimum width above 320 px fails; `overflow-x: hidden` on the page fails; a fixed height on an element that holds text is listed; a viewport tag that blocks zoom fails. Eye: a long link or place name wraps. REASONED. |
| A-06 | **Contrast.** Text against its ground is at least 4.5 to 1 in both themes. A control's edge, the focus ring and any mark that carries state are at least 3 to 1. | Tool: every colour in the CSS is a sealed token value, declared once; the variant's CSS carries a ledger, one line per pair it uses, in the console's own form (`@contrast-dark <fg> on <bg> >= 4.5`, and `-light`), and the tool computes each. Eye: every pair that appears on a page is in the ledger. See R-08 for a field's edge. |
| A-07 | **Never by colour or by position alone.** Every state is said in words. A draft mark is words. | Eye: cover the colours; each state can still be told from the next. Tool: lists the sentences that point by position ("above", "below"); see TR-07. |
| A-08 | **Names and structure.** One `h1` that says what this page is in this state. A `title` that changes with the state. One `main`; the standing line in the page's `header`. Headings do not skip. Entries that repeat (her contests, her record) are a list or sections with headings, each entry holding its own state in its own text. Every field has a label tied to it; a group of answers has its question as its legend. | Tool: one `h1`, one `main`, a non-empty `title` not shared by two states of one screen, heading order, labels, `lang`. Eye: read the page as a list of headings and as a list of controls; each name makes sense alone. |
| A-09 | **Results and errors are announced and can be recovered from.** A result that arrives without a new page lands in a live region whose text changes, and focus rests on something visible. A result that is a new page is that page's `h1` and `title`. An error says in words what happened and what to do, is tied to its field, and keeps what she typed. | Eye: for each act, find where its result is said and where focus rests. Tool: a field marked in error (`aria-invalid`) is tied by `aria-describedby` to words. |
| A-10 | **No limit of time she cannot extend, and none that bites unannounced.** The code's ten minutes is said in the message that carries it, and she can ask for another without losing her place. Nothing moves or refreshes by itself. Nothing she has typed is lost to a timer. | Eye: read M-24 and M-03. Tool: `meta refresh` fails. |
| A-11 | **Motion.** Nothing must be seen moving to be understood. Only the sealed motions are used, with the sealed easing. Reduced motion is honoured. Nothing flashes. | Tool: every duration and easing in the CSS is a sealed value; a `prefers-reduced-motion` block exists if anything animates. |
| A-12 | **Signing in asks no feat of memory or transcription.** The code is one field that accepts paste and announces itself as a one-time code. Nothing she already gave is asked for again unless his seated words ask it. | Tool: M-24.b and M-24.d hold exactly one field with `autocomplete="one-time-code"` and `inputmode="numeric"`, and nothing interferes with paste. Eye: R-40 for row 6. |
| A-13 | **Help is in the same place on every page, and the same act has the same name.** The standing line is first on every page of the variant, in the same form. The contest is named alike on the report page and on her receipt page. | Tool: the first words of every page are a registered safety sentence. Eye: the contest's label and button carry the same register ids on M-07 and on M-13. |
| A-14 | **Her language and its direction.** `lang` on every page and on any passage in another language. Direction is set by one attribute at the root and never in CSS. Space is given with logical properties, so that a mirrored page needs no second sheet. Numbers and codes stay left to right. | Tool: `lang` present; physical properties (`left`, `right`, `margin-left`, `text-align: left` and the like) are listed. Eye: the pseudo-localised and the right-to-left pages of M-27 hold together. |
| A-15 | **Whole without script.** Each page shows its state, dials its numbers and sends its forms with scripts off. | Tool: reads every page with scripts not run; lists a form with no `method`, a button of type `button`, a link with no address, and every script. Eye: M-06.h and M-02 are honest about what the web page cannot do without script. |
| A-16 | **One simple touch.** No drag, no hold, no path, no act on touch-down. | Eye. See R-06: no variant puts the operator's hold on a member's act. |
| A-17 | **Any way up.** No orientation is forced; zoom is never blocked. | Tool: the viewport tag. |

## 3.2 Truth

| # | the requirement | how a judge applies it |
|---|---|---|
| TR-01 | **A state says no more than its record holds.** Part 2 gives, for each state, what it may and may not claim. Received is not read. Recorded as done is not fixed. Held is said only where a named human holds it. Recorded is said only after the record answered. A fetch is not a reading. Stopped is said of one channel and one address. | Eye: for each state, set the page beside its line in part 2. Any word, mark, colour or shape that claims more is a failure: a tick beside "received", teal on something not sealed, a progress line that shows steps the record does not hold. |
| TR-02 | **Uncertainty is shown as uncertainty.** A state the page cannot say, a send not confirmed, a record not confirmed, each keeps a register of its own: not success, not failure. | Eye: `D-ST-unknown`, `D-RP-FAILED`, `S-325-24`, `P-NP-UNKNOWN` and `D-ST-unrouted` are each drawn so that nobody reads them as done or as broken. |
| TR-03 | **An act that seals something says so before it is taken.** Before she sends a contest, answers the follow-up question, or stops email, the page has said what the act does and that it stays. | Eye: for M-07, M-13, M-20, M-23 and M-26, read only what stands before the button. Where the product's words say it only afterwards, or not at all, the variant marks R-19, R-37 or R-39. It does not write the sentence. |
| TR-04 | **A refusal is said in plain words where the person is.** On the page and at the field where she acted. Never a raw machine answer, never a blank, never a page with no safety line. | Eye: M-10, M-15, M-19.k, M-20.g, M-23.c, M-13.c each have a page. Tool: every refusal page begins with a registered safety sentence. |
| TR-05 | **One refusal stays one.** Where the product answers several causes with one page (M13), the variant draws one page, and nothing on it, seen or hidden, differs by cause. | Eye. A variant that helps by saying "this link has expired" has told a stranger about a case. |
| TR-06 | **Nothing of another person.** No reporter, contact, operator's name, handle, typed reason, id or audience on any page. | Tool: fails on a registry handle, an id in the shape of a UUID, the words `owner_ref` or `approver_ref`, or a raw state word of the machine in visible text. Eye: names. |
| TR-07 | **Words that point are true.** Where a sentence says "above" or "below", the thing is there, in reading order, at 320 pixels and to a screen reader. | Tool: lists each such sentence with what precedes and follows it. Eye: confirms. |
| TR-08 | **The marks are true.** A seated sentence carries no draft mark. An unseated one carries the mark the product shows. The page mark stands once. A placeholder has its exact form. No sentence of the four kinds was written by the designer. | Tool: checks each `data-w` against the register and its mark; counts the page mark; checks each `data-his`; lists every `data-w="NEW"` and every piece of visible text that carries no attribute at all. Eye: reads the two lists for a sentence about safety, consent, privacy, rights, an appeal or a promise. |
| TR-09 | **The same state says the same thing by every route.** With script and without; to the eye and to a screen reader; at 320 pixels and at 1280. | Tool: an `aria-label` or hidden text that is not a registered sentence or a listed BUILDER'S word is listed. Eye: nothing is said to one reader and kept from another. |
| TR-10 | **Before the state is known, nothing is claimed.** A page that is loading shows its standing line and no status, no skeleton shaped like an answer. | Eye. |
| TR-11 | **Fictional only.** Every name, place, address and number is the cast's. | Tool: fails on an address outside `example.edu` and a number outside 911 and `555-01xx`. Eye: names and places against the cast. |
| TR-12 | **Nothing leaves the page.** A page reached by a capability link fetches nothing from another host and links to none. Her link is never written into storage, a cookie, or the visible text of a page. | Tool: fails on any `http`, `https` or `//` in `src`, `href`, `action` or CSS `url()`; lists `mailto:` and `sms:`; fails on `localStorage`, `sessionStorage` or `document.cookie` in a script. |


---

# 4. THREE THESES

Each designer is given one thesis and builds every state of part 2 under it. The three are not ranked, here or by their order. They share everything in part 1 and all of part 3: the same words, the same cast, the same tokens, the same floor. They differ in one thing: what the page does first for the person in front of it, and what it asks her to do to get the rest.

A thesis is a bet, not a layout. Each is stated as what it holds to, so that a judge can tell whether a variant kept faith with it, and as what it gives up.

## Thesis A · "The page is a letter"

**It holds to.** Every page is one document, read from its first line to its last, in one fixed order that never changes with the state: the standing line; one sentence of what is true now; then everything else the record holds, each in its own plain paragraph; then what she can do. Nothing is folded, tabbed, stepped or revealed. The page a screen reader hears, the page with scripts off and the page at 320 pixels are the same page, because there is only one.

**Where it stands in what is sealed.** The calm voice and its brief: "It narrates in whole sentences and never lists when it can say." (`design/console/DESIGN.md:304-305`) The reading column. The act last and alone.

**It bets** that a person in distress, a person on one bar and a person listening to a page are served best by the same thing: nothing to operate before the truth is in front of them. And that a page with one order is the page a reviewed translation and a right-to-left script break least.

**It serves best** the member with a screen reader, the member on a failing phone, the member who reads another language, and the human who must act, who can know exactly what she was told because there is only one telling.

**Its risk.** Length. A receipt with three contests and an answer is a long letter, and what changed since her last visit may lie far below what she has read before. The one thing she can do is last on the page. In the emergency answer, anything beneath the numbers competes with them.

## Thesis B · "One thing, then the rest"

**It holds to.** Every page decides what this person most likely came for at this moment, and gives that the page: one answer, or one act, complete, above anything else. A person arriving from a text finds the question and its three answers. A person returning to her receipt finds what is true now. A person whose words named danger finds the numbers. Everything else the record holds is still on the page, beneath, gathered and closed, each under a summary that says what is inside it and its state.

**Where it stands in what is sealed.** The act card and its fixed order; the action row with the one fill; the full-width act on a phone ("the sign act stays full-width and heavy" (`design/console/DESIGN.md:741-742`)); and the fold: "LAW: gravity folds down and slows down." (`design/console/DESIGN.md:482-484`)

**It bets** that most members arrive on a phone with one intention and little attention to spare, and that the kindest page is the one that needs no reading to find the thing they came for.

**It serves best** the person reporting in a hurry, the texted reporter arriving from a link, the person in harm's way who needs one instruction, and anyone using one hand.

**Its risk.** The page chooses for her, and a wrong choice buries what she came for. The candidate folds grave acts; it folds no fact. A variant that closes a fact (an earlier contest's answer, the sentence that anyone with the link can contest in her name) has left what is drawn, and must mark each such fold for the register and make its summary carry the state in words. A page whose shape changes with the state can tell a link's holder what the state is (M13). And folded content must be as reachable by keyboard and by screen reader as open content.

## Thesis C · "Her copy of the record"

**It holds to.** A member's page is her own view of the record of her matter: what was said, what was done, what was decided, in the order it happened, each entry complete and separate, with its own state in its own words. Her report, each change in what became of it, each contest, each answer, the question whether the fix held, and the end, are entries of one account. What is not known is an entry that says so. What is withheld is an entry that says it is withheld, and why.

**Where it stands in what is sealed.** The ledger: "Time is the spine" (`design/console/DESIGN.md:488-490`). The evidence entry and its three forms. The correction that stands beside what it corrects. "LAW — a withheld thing says it is withheld, and why. Never an absence, never a blank." (`design/console/DESIGN.md:453-454`)

**It bets** that what a person most needs from an institution that got something wrong is to see that it was handled and how: that trust comes from the account, not from reassurance. And that the page which shows each contest as its own entry (issue #624), and an answer beside what it answers, is this page already.

**It serves best** the person who contests, the person who asks "was I covered, and why not?", the member reading her own record, and the human who must act, because her page and the seat's page are two views of one record.

**Its risk.** Her receipt's read holds one state and no time today (M-11), so an account with entries and an order asks the product for reads it does not have, and an account with dates raises what a date may reveal (R-22: a record-expired answer may never cite a date of the record). An account is more to take in than an answer, for a person in distress. And an entry drawn for a step the record does not hold is a false entry: this thesis has the most ways to say more than the record does.


---

# 5. THE RUBRIC

For a variant that stands on the floor. Eight questions, in the founder's terms. A judge answers each with a mark and with evidence: the ids of the states that earned it. Marks: **3** strong, **2** sound, **1** weak, **0** failing. A judge does not add the marks up and does not rank the theses. Where two questions pull against each other in one variant, the judge says so in a sentence; that trade is the founder's to weigh.

Every verdict ends with the line: `NOT CHECKED IN A REAL BROWSER (contrast, target size, focus visibility and reflow are reasoned from the CSS, not measured)`.

## The walks

All three judges walk the same eleven paths through each variant, at 320 pixels wide first, then with the page read as a list of headings and controls (the screen reader's route), then with scripts off.

| walk | the person and the moment | states |
|---|---|---|
| W1 | She reports a blocked entrance, is told it was received, and keeps her way back. | M-01.a, M-03.a to M-03.d, M-03.f, M-04.a |
| W2 | Her words name danger. | M-03.f, M-06.a to M-06.e, M-08.a |
| W3 | The network fails as she sends. | M-03.g, M-03.h, M-03.i, M-02.a |
| W4 | She returns a week later to a report closed without confirmation, says this is wrong, and returns again to an answer. | M-11.h, M-13.a, M-13.b, M-12.b, M-12.d to M-12.g, M-12.i, M-13.d |
| W5 | She reported by text; she opens her link on her phone; later she is asked whether the fix held, and says No. | M-17.a, M-17.b, M-11.d, M-20.a, M-20.c, M-20.g |
| W6 | A person at the place named opens an urgent notice's link. Later the notice is corrected. | M-19.a, M-19.b, M-19.c, M-19.e, M-19.j, M-19.k |
| W7 | A member who uses a screen reader signs in with a code and reads her record. | M-24.a to M-24.f, M-25.a to M-25.e |
| W8 | A member who was never warned asks whether she should have been. | M-26.a to M-26.c, M-26.e, M-16.a, M-16.d, M-16.f |
| W9 | A link opens nothing; a link is opened too often. | M-15.a, M-15.c, M-09.a, M-10.a |
| W10 | She stops routine email. | M-23.a to M-23.d |
| W11 | She reads Spanish; she reads a right-to-left script. | M-27.a to M-27.d, on M-11.d and M-06.a |

## The eight questions

**1. The person reporting.** *Can she say what is wrong, know truly what became of her words, keep her way back, and find her answer when she returns?* Walks W1, W3, W4, W5.
- Strong: at each step the next thing she needs is the thing in front of her; keeping her link is hard to miss, within what R-17 leaves open; on returning she can tell what is new without rereading the page; the contest is found where she would look for it and reads as her right, not as a complaint box.
- **A failing mark looks like:** she cannot tell from the page whether her report was received. Her way back can be lost without the page having made keeping it plain. She must read the whole page to learn that anything changed. The contest is hidden, or looks like an error form. The texted reporter's page assumes she saw the page before it.

**2. The person in harm's way.** *Is help the first thing, for a frightened person with one thumb, and does the notice she was sent tell her what she needs before anything else?* Walks W2, W6, W8; M-01 on every page; M-14.
- Strong: the numbers are the first thing on every page and nothing competes with them; each is a target a shaking thumb hits; the emergency answer is a place of help and not an error; the notice page leads with what bears on her safety now; the person who was never told can find her question.
- **A failing mark looks like:** anything set before, beside or over the standing line. A number that is a text-height link in the middle of a sentence and nothing more. An emergency answer she must read through to find a number. A notice page that opens with who approved it and ends with the emergency sentence. Help that waits on a script, a record or a reply.

**3. The human who must act.** *Does her page promise only what a named human or a clock stands behind, ask only what that human needs, and make no work that truth would have spared?* M-07, M-12, M-13, M-20, M-23, M-25.
- Strong: nothing on the page implies a human where none holds the matter; what she is asked gives the seat what it needs to act and no more; an open contest reads as open, so that she does not send a second; an answer reads as an answer; the seat could say from the record exactly what she was shown.
- **A failing mark looks like:** "someone is looking into it" in form or in words where the record holds no one. A design that invites her to send again while her first contest is open. A page that shows a state the seat's own screen would not recognise. A progress line that commits a human to steps nobody owns. A handle, a name or a typed reason on her page.

**4. Truth.** *Beyond the floor: how well does the design itself carry what is known, what is not, and the weight of an act before it is taken?*
- Strong: recorded and confirmed look different and are never confused; "we do not know yet" has a home that is neither success nor failure; an act that stays says so in the place she decides; the form of the page claims nothing its words do not.
- **A failing mark looks like:** every sentence is true and the shape lies: a tick, a filled step, teal on something not sealed, a timeline with steps the record does not hold, a "received" drawn like "resolved". Uncertainty drawn as an error. An act's weight said only after it is done, with no register mark.

**5. The accessible route reaching the same outcome.** *Does a person using a keyboard, a screen reader, 320 pixels, large text or no script reach the same result with the same facts, and not a lesser page?* Part 3.1; walk W7 on every thesis.
- Strong: the page read as headings alone, and as controls alone, still tells the truth in order; each entry carries its state in its own text; every result is announced and focus rests somewhere visible; nothing depends on seeing where something is.
- **A failing mark looks like:** the scan is clean and the route is poorer: entries a screen reader meets without their states; a result that changes the page and is never announced; focus dropped when a form leaves; a fold that the keyboard cannot open or that hides the only statement of a state; a sentence that says "above" for something that is not.

**6. Calm under stress.** *At the worst moment, how little does the page ask of her?* Walks W2, W3, W9.
- Strong: at the emergency answer one thing asks for her attention; an error reads as the system's and tells her the next step; nothing hurries her; the sealed safety voice is kept ("Urgency is carried by band, position, and word order — never by scale." (`design/console/DESIGN.md:316-317`)).
- **A failing mark looks like:** alarm made by red, by size or by motion ("No urgency theatre." (`design/console/DESIGN.md:773-774`)). Two things competing on the emergency answer. A wall of small text before the one act. An error that reads as her fault. A count, a clock or a warning that presses her.

**7. Fidelity to his structure and to his words.** *Is it his design and are they his sentences?* Part 1; the tool's words report; the variant's `REGISTER.md`.
- Strong: every colour, size, weight, radius and motion is sealed; each atom is used for what it was drawn to mean; the voices never share a block; every seated sentence is whole; every point of part 6 that the variant met is marked in place, and what it found beyond part 6 is marked too.
- **A failing mark looks like:** an invented colour or size. A hue that means "press here". A box drawn round a card. A new component with no register mark. A seated sentence changed by one character, split across two elements with words between, or shown with a draft mark. A draft shown as final. A placeholder filled in. A register point settled without a mark: the variant quietly chose.

**8. How much of it is buildable inside the present product.** *Could it be built on the routes, records and rulings that exist, and what would it wait for?* The variant's board says for every state one of: served today; owed by a named open issue; needs a new read, a new field or a new ruling.
- Strong: the pages the API writes stay whole without script; each BUILT state uses only what its route serves; each NOT BUILT state names the issue that owes it; nothing needs a collected field, a merged door or a surface beyond ruling 252.
- **A failing mark looks like:** the design's main idea rests on something the record does not hold (times, steps, names) with no issue that owes it. A page the API writes that needs script to be read. A new thing collected about a person. A way back that joins the receipt's door to the code's door (M7). A member page that is not the report door, the receipt, a message's link or her own door.


---

# 6. FOR THE FOUNDER'S REGISTER

46 points where the inventory needs something his structure or his words do not yet give. Nothing below is decided. Each says what is needed, what exists, and what every variant does meanwhile so that the three stay comparable. "Meanwhile" is the least a variant can do without choosing for him; it is not a recommendation. A variant marks each point it meets, in place, with `FOR THE FOUNDER'S REGISTER` and the number.

## 6.1 His structure, where a member page needs what it does not draw

**R-01** · **The candidate draws no member page.** Its six screens are the operator's, and its law "governs the surface only" (`design/console/DESIGN.md:21`). Whether the five laws, the voices and the DON'Ts bind a member page as they bind the console is his. Meanwhile: every variant is held to all of them (part 1), and says so on its board.

**R-02** · **Which palette the member surface wears.** The member sheet is a dark-only seed with a blue accent for links, buttons and focus (`web/src/tokens.css:6-18`, `:28`, `:39-54`): a hue that means "press here", against L3. The design law names this as the place the two systems first touch and leaves it to him (`design/console/DESIGN.md:913`). Meanwhile: the sealed palette, both themes, scoped to the member page.

**R-03** · **What rest means on a member's page.** L1: darkness means all is well. A member opens a page because something is not well, often outdoors, in daylight, on a phone. Whether dark is the member's primary theme, and what a member page looks like "at rest", the candidate does not say. Meanwhile: the theme follows the device, as the candidate's does (L250); no variant picks one for her.

**R-04** · **The register of the standing line and of the emergency answer.** The sealed safety voice earns amber and "never takes alarm-red" (`design/console/DESIGN.md:315-316`); the candidate's own safety strip is muted ink on the field with a hairline under it (L52-55). The member's line today is a bordered box in the danger red, and the emergency answer's heading is red (`web/src/tokens.css:55-62`, `:72`, `:76-84`). Which a frightened member is owed is his. Meanwhile: the sealed safety voice (the warn register, a wash and a hairline, no box, no red).

**R-05** · **How large the emergency number may be.** Sealed: urgency never takes size, and the ladder's largest rung is 21 px. A variant that judges a shaking hand to need more than the ladder gives may not take it. Meanwhile: the number is set on a ladder rung and made a large target by space, not by type.

**R-06** · **A member's own act and the operator's ceremony.** "No commit without ceremony." (`design/console/DESIGN.md:777-779`) was drawn for a named operator sending to many people: a hold, a name, a typed reason; and every sending fill carries a second line that "names the signer" (`design/console/DESIGN.md:350`). A member's report, contest, answer and opt-out are single presses today, and a hold fails part 3 (A-16). Whether a member's act takes any ceremony, and what its second line may say when nobody is named, is his. Meanwhile: a plain press on a `.fill`, with no second line.

**R-07** · **The two faces on a member's phone.** Switzer and JetBrains Mono are sealed. No member page loads a font today, the pages the API writes carry none, and a page reached by a capability link may fetch nothing from elsewhere (M15). Meanwhile: the sealed stacks are declared and no font file is loaded.

**R-08** · **A form field: its edge, its label and its error.** The candidate draws two kinds of field, each with a hairline edge and a placeholder for a label (L108-110, L314, L407). The design law measures that edge: "--hair-strong against --raised is 1.66:1 dark / 1.53:1 light — far under the 3:1 WCAG non-text floor" (`design/console/DESIGN.md:165-167`). A member's field needs a visible label, an edge of at least 3 to 1 (A-06), and a place for an error; the candidate draws no field error at all. Meanwhile: a visible label above the field in ink; the field's edge in a sealed ink token that computes to 3 to 1 or more; an error in words, in ink, never in alarm red ("a refusal is not breakage" (`design/console/DESIGN.md:676-677`)).

**R-09** · **Whether her page may wear the seal.** Teal is for the sealed record alone. "Received. Your report is on the record." is such a moment, and so is "This guidance was recorded."; but her page offers her no way to verify anything, and the product's banner for it today is green (`web/src/tokens.css:71`), a colour the sealed palette does not hold. Meanwhile: those sentences are set in ink, with no chip, no tick and no colour.

**R-10** · **The non-production strip.** The candidate's first strip says the surface is a sandbox (L274). A member page today says it three other ways: `(demo)` after each number, `(local dev session — fictional)`, and the page mark. Whether the strip rides member pages is his (the design law's A16 names the question). Meanwhile: the product's three, as they stand.

**R-11** · **Whose page it says it is.** The candidate's masthead carries the wordmark, the campus and the named seat. No member page names the campus or Libration; a notice's text is signed with `{campus}`. What a member page says of who is speaking is a thing said in Libration's name. Meanwhile: no wordmark and no campus name, except where a seated or present sentence carries `{campus}`.

**R-12** · **The machine's voice on a member's page.** Mono speaks only what the machine produced. On a member page that could be a phone number (the candidate sets `911` in mono: L275), a sign-in code, her link, a time, the page mark. Which of these are the machine's, to a member, the candidate does not say. Meanwhile: mono for the two marks, the numbers and the code; every sentence in the human face.

## 6.2 His words, across pages

**R-13** · **Seated words and a product draft for the same moment.** He seated, on 24 September 2026, three sentences for the appeal (`S-AP-LINK`, `S-AP-FIELD`, `S-AP-THANKS`) and a second sentence for the not-campus disposition (`S-ST-not_campus-2`). None is in the product. Her page shows later drafts instead (`D-CT-LABEL`, `D-CT-BUTTON`, `D-AP-HELD`, `D-AP-UNHELD`, `D-ST-not_campus`), written under ruling 252's "wording under the DRAFT mark". One of his, "Thank you. A person will read this.", would say more than the record holds where no named human holds her contest. Meanwhile: the product's words, marked, with his seated words beside them in the register note.

**R-14** · **Three standing safety sentences, in three places.** The web pages lead with `P-SAFE-WEB`, with links. The pages the API writes lead with his seated `S-SAFE`, as plain text that names campus safety and gives no number. The notice page and the opt-out end with `P-NP-911`, last on the page, with no link and no campus number. Which sentence stands first on every page is his. Meanwhile: each page keeps its own sentence, first on the page, with every number a link; the notice and opt-out pages carry theirs first and mark the move.

**R-15** · **The marks.** The page mark stays until he locks this round. The notice page and the opt-out page carry no mark of either kind though their sentences are unseated and his by kind; `P-RC-REENTERED` is served with no sentence mark. Issue #639 is to bring all of these before him. Meanwhile: each page shows the marks the product shows, plus the page mark once on the two pages that lack it, marked as added.

## 6.3 The report page

**R-16** · **Who is reporting.** The page reports as one constant and says so (`P-RP-ID`). Once her own door exists, what the page asks or says about who she is, and that she need never sign in to report, are his words (the 22 seated lines hold none for it). HIS TO WRITE `H-28`: `[his sentence: what the report page says about who is reporting, once a report has its real author]` Meanwhile: the present line.

**R-17** · **Keeping her way back.** Her link is shown once and "a receipt never expires (PLAN-V2 F-6, his to set)" (`packages/spine/api/receipt_door.py:80-81`). A control that copies it or hands it to her phone's own share sheet collects nothing. A control that sends it to her needs her contact: a new field ("We know only what helping requires" (`3_Engineering.md:215`)). Meanwhile: a variant may draw the first kind and marks it; it draws none of the second.

**R-18** · **The reporter whose report waits in line holds nothing.** No link, no reference; the sentence she reads says it has no reference number "until then", and none appears then either (issue #445). Issue #485 owes her a reference; its words are `H-27`. Meanwhile: the present sentence, marked.

**R-19** · **What she is told before she sends.** A report and a contest are kept on a record that is never rewritten; a contest's words are kept for good. Nothing on either page says so before she presses. HIS TO WRITE, IF HE WANTS ONE `H-07`: `[his sentence, if he wants one: what she is told, before she sends a report or a contest, about what is kept and that it cannot be taken back]` Meanwhile: the placeholder stands before the button.

**R-20** · **The emergency answer reached from a contest.** On the report page it says her report continues on the normal path even when her contest waits in line; the code names this as owed. Meanwhile: the present sentence, marked.

## 6.4 Her receipt page

**R-21** · **How entries are told apart and how an answered one begins.** Issue #624 gives each contest its own entry and says none is to be "shown as held after it was answered". The product's one sentence for an answered contest begins with the held sentence (`packages/spine/appeal.py:755-763`). A label that only tells entries apart is BUILDER'S; anything more is his. Meanwhile: an answered entry shows `D-AP-ANSWERED` and its why-sentence without the held sentence, marked; entries are told apart by order and by a plain count ("first", "second").

**R-22** · **Time on her page.** Her page reads no time today. An account of what happened in order invites dates; a record-expired answer may never cite a date of the record, and a date can tell a link's holder more than a state does. Whether her page says when anything happened is his. Meanwhile: order without dates.

**R-23** · **Who holds her contest.** Ruling 215 gives a member the seat's published name and never its handle; no published name exists (issues #536, #548), so the sentence says only that a named human holds it. Its wording once a name exists is `H-06`. Meanwhile: no name, no role, no initial.

**R-24** · **An answer that is true of a contested handling.** A seat can close any contest only with one of four answers about notice coverage; three of their sentences speak of a notice she never contested (issues #627, #635). The answers and their sentences are his (`H-04`). Meanwhile: the placeholder, and beside it the four present sentences as the product would show them.

**R-25** · **A contest past its clock.** Issue #634 builds the clock and adds no member sentence. Whether her page tells her is his (`H-03`). Meanwhile: the held sentence as it stands, and the placeholder marked "if he wants one".

**R-26** · **A second contest while the first is open.** Her new words are not kept and the page says nothing; yet the form must stay, because words that name danger are never folded away. `H-05`. Meanwhile: the form stays; the placeholder stands where the page answers her.

**R-27** · **A contest that may or may not have arrived.** He seated `S-445-LOST` for the report page's form. On her receipt page the same moment shows the outage page or her browser's own error. Whether his sentence serves there too is his. Meanwhile: his sentence, marked as used on a second page.

**R-28** · **The emergency answer at her receipt's address.** It is the answer to her sending, so a reload sends again; its numbers are plain text in the product; it offers no way back to her page. A page between (send, then show) is engineering; the words and the way back are design. Meanwhile: numbers as links (M3); a link back to the same address; marked.

**R-29** · **The door that has been tried too often.** Ruling 165 names a throttle at the receipt door; none is built; whether the leg is kept, narrowed or waived is framed for him (issue #630). The sentence is `H-02`, and whether it may say when the door reopens is his. Meanwhile: the placeholder on a page that keeps the safety line and the way to report.

**R-30** · **One refusal that is true of every cause.** `B-RC-REFUSED` tells her to check that the whole link was copied. For a true link signed under a key since changed ("rotating that secret voids every receipt a person holds" (`packages/spine/api/receipt_door.py:74-76`)) that is not what went wrong, and the page may not say what did. Meanwhile: the present words, marked.

**R-31** · **The texted reporter.** The sentence in her reply is `H-01`. Whether a person whose phone cannot open a link is owed the contest by text alone is reserved to him (issue #637). Her text thread may come to hold two links, to her report and to the follow-up question; they are two capabilities and neither page may open the other (M7). Meanwhile: no link between the two pages.

## 6.5 The notice, the follow-up question, the opt-out

**R-32** · **What the notice page says.** Every ordinary notice tells her to open the link "for what is known", and the page says its content is not published. Ruling 216 rules the content onto the page, the correction first, the original beneath under a mark. What "what is known" holds beyond the signed words is not established, and the two marks' sentences are his (`H-11`, `H-12`). Meanwhile: M-19.a as it stands, and M-19.b with the signed words and nothing invented around them.

**R-33** · **A seat on a notice.** The page prints `owner_ref` and `approver_ref` raw, against ruling 215, and prints times as the database gives them. Meanwhile: the two sentences with a slot for the published name and a slot for the date, both drawn as slots, never as a handle.

**R-34** · **Where the emergency sentence stands on a notice.** Last, with no link. See R-14.

**R-35** · **A link that opens nothing.** A refused notice link, follow-up link or answer returns raw JSON; a refused opt-out link returns its sentence inside JSON. Each needs one page for every cause, with the safety line. The notice and follow-up page's sentence is `H-08`; the opt-out's sentence exists (`P-OPT-REFUSED`). Meanwhile: one page each, the placeholder or the present sentence, marked.

**R-36** · **A Yes that cannot be taken.** The page offers three answers and refuses one as it refuses a dead link, because answers that differ by state tell a link's holder about the case; the code leaves the choice to this round. Meanwhile: three answers always; a refused Yes shows M-20.g's one page.

**R-37** · **What her answer does.** Nothing says before she answers that it is recorded, or that a No reopens the work; nothing says after "I can't tell from here" that she may still answer, or until when. `H-09`, `H-10`. Meanwhile: the seated words alone, with the placeholders marked "if he wants one".

**R-38** · **Two questions that are ruled and unbuilt.** The question to people beyond the reporter has seated words and no after-sentence (`H-31`). The web reporter's question is ruled to go by email and to wait at her door; its email is `H-13`. Meanwhile: drawn from the seated words, with placeholders.

**R-39** · **The opt-out says it cannot be undone only after it is done.** `P-OPT-NOUNDO` stands on the second page. Meanwhile: a variant may show the same sentence before the button as well, marked.

## 6.6 Her own door

**R-40** · **The code door's missing sentences, and two seated ones.** No sentence is seated for a wrong or expired code, for too many tries, or for a sign-in that ended (`H-14`, `H-15`, `H-16`). Row 6 asks her to enter her contact again, which WCAG 2.2 (3.3.7, redundant entry) allows only where entering it again is essential or needed for security. Row 14 says a step "is not open yet". Meanwhile: his rows byte for byte; the contact field on the second page filled with what she typed, which keeps row 6 true, marked.

**R-41** · **Her record.** No label is seated for a report she made (`H-17`), and no web report is recorded as hers today. No sentence exists for an empty record (`H-18`), for a look being recorded (`H-19`), for a delivery's state as said to a member (`H-20`), or for another person's data withheld (`H-21`); and the fields the record's pages will serve are not established. Meanwhile: the two seated kinds drawn in full; the rest as placeholders.

**R-42** · **The standing question.** Where its screen lives is framed for him (issue #631); this round draws the recommendation. Every sentence that offers it or says what an answer means is his (`H-22`, `H-23`, `H-24`). The product's reply to it is the contest's sentence, "You said this was wrong.", which she did not say. Meanwhile: placeholders, and the product's reply as it stands, marked.

**R-43** · **The route to a named human.** Ruling 206 puts a route to ask on every member page; none carries one; its words are his (`H-29`). Meanwhile: the placeholder, once, in the same place on every page, never before the standing line.

**R-44** · **A campus resource beside emergency help.** Ruled (218) and owed by issue #538; the wording and the campus's values are his. HIS TO WRITE `H-30`: `[his sentence: the campus resource shown beside emergency help]` Meanwhile: a slot on M-08, drawn as a slot.

## 6.7 Language, and the machine's own words

**R-45** · **Her language.** Ruling 187 puts a member's language on her record; a person holding only a link has no record the page can read. How a link's holder comes to her language is not ruled. The sentence that says a page is in English for want of a reviewed version, and the two-language emergency message, are his (`H-25`, `H-26`). Meanwhile: no language control is drawn; M-27's four states show room, not a mechanism.

**R-46** · **The framework's own words.** `Not Found`, `Method Not Allowed`, `Internal Server Error` and a validation list can reach a person as raw text (issue #445). They need pages; what those pages say beyond the standing line is, for a refusal, his by kind. Meanwhile: the standing line, a BUILDER'S heading, and the way to report.

## 6.8 Every sentence that is his to write

31 kinds of sentence. A kind may stand for more than one sentence (`H-04` is one for each answer he names). None is written in any variant.

| id | the kind of sentence | form |
|---|---|---|
| `H-01` | the sentence in the reply to her text that tells her how to return to her report | needed |
| `H-02` | what she is told when her link has been opened too many times and she must wait | needed |
| `H-03` | what she is told when her contest has waited past its clock | if he wants one |
| `H-04` | what she is told for each answer a seat may give when she contested how her report was handled; the answers themselves are his to name | needed |
| `H-05` | what she is told when she contests again while her earlier contest is still open, and her new words are not kept | needed |
| `H-06` | how her page names the seat that holds her contest, by its published name and never its handle | needed |
| `H-07` | what she is told, before she sends a report or a contest, about what is kept and that it cannot be taken back | if he wants one |
| `H-08` | what a person is told when a notice link or a follow-up link opens nothing: one sentence for every cause | needed |
| `H-09` | what she is told, before she answers, about what her answer does | if he wants one |
| `H-10` | what she is told after a No (that the work is opened again), after a second No (that a named human now holds it), and after "I can't tell from here" (that she may still answer, and until when) | if he wants one |
| `H-11` | that this notice was corrected | needed |
| `H-12` | the mark on the withdrawn original's words | needed |
| `H-13` | the email that asks a web reporter whether the fix held | needed |
| `H-14` | what she is told when the code is wrong or has expired: one sentence for both, which says nothing about whether her contact is on file | needed |
| `H-15` | what she is told when too many codes were tried and she must wait | needed |
| `H-16` | what she is told when her sign-in has ended while she was doing something | needed |
| `H-17` | the label for a report she made, in her record | needed |
| `H-18` | what she is told when her record holds nothing to show | needed |
| `H-19` | that each look at her record is recorded | if he wants one |
| `H-20` | how the state of a notice's delivery is said to the member it was sent to | needed |
| `H-21` | what she is told where something about another person is withheld from her record | needed |
| `H-22` | the words of the link on the report page that offers the standing question | needed |
| `H-23` | what she is asked when she asks whether she should have been covered: what happened, where, when, and the button | needed |
| `H-24` | what she is told when her question is saved but waits in line, and she is given no way back to its answer | needed |
| `H-25` | the sentence that says this page is in English because no reviewed version exists in her language | needed |
| `H-26` | the emergency message shown in two languages | needed |
| `H-27` | what a reporter whose report waits in line is told she holds, and what its page says before her report is opened | needed |
| `H-28` | what the report page says about who is reporting, once a report has its real author | needed |
| `H-29` | the words of the route by which a person asks a named human about what the system holds on her | needed |
| `H-30` | the campus resource shown beside emergency help | needed |
| `H-31` | what a person who did not report is told after she answers whether a fix held | needed |


---

# 7. NOT ESTABLISHED

What this brief could not establish. A designer or a judge who relies on one of these says so.

1. **The words of rulings 147, 259 and 346.** They are cited by code and by issues, and their text is not in the work tree (`PRODUCT_RULINGS.md` does not carry them; the `exchange/RULINGS_*.md` files are in history only, and no git command was run). What this brief says of them is what the tree's citations say: 147 gives a derived screen the page mark until he locks it; 259's class 3 puts drafted member sentences under the mark for his weekly lock; 346 deferred this round, and his choice of 22 November lifts that.
2. **Ruling 215's own words.** The tree holds them back and gives the maker's paraphrase.
3. **Whether any present, unmarked sentence was ever seated.** The standing line of the web pages, "Received. Your report is on the record.", the notice page's and the opt-out's sentences: no seating was found in the tree, so they are treated as unseated. His marking on issue #444 says they are his by kind.
4. **The sentence of 21 November 2026** (`S-445-LOST`) was read from this session's saved copy of the issue's comments, not from the repository and not from GitHub. The branch that carries it was not read.
5. **The code door and her record.** `member_code.py` and `member_record.py` do not exist. What the door's pages serve, how long a sign-in lasts, and what her record's entries hold are taken from ruling 325's table, the registered settings and the architecture's one paragraph.
6. **Whether the framed decisions are decided.** Issues #627 (answers to a contested handling), #630 (the receipt door's throttle) and #631 (the standing question's screen) were read as drafts framed for the founder. No record of a decision on any of them was found. This round draws #631's recommendation because its commission names it.
7. **Anything a browser measures.** Contrast as rendered, target sizes, focus visibility and reflow of the present pages and of any variant. The present pages were read as source only.
8. **The weekly sheet** `exchange/SHEET-DRAFTS.md`, which the receipt door's code cites for its drafts, is not in the tree.
9. **What "what is known" holds** on a notice's page beyond the signed words (ruling 216's unit is not built).
10. **The exact bytes of the third answer** of the question to people beyond the reporter: the sheet gives one line, `Answers: Yes · No · I don't use that place.`, and no code splits it.
11. **Whether the first quotation of the founder in this brief's opening** ("I care about the person reporting a problem, the person in harm's way and the human who must act.") stands in a file: it is taken from this round's commission.
12. **Whether the tree stood still.** While this brief was written, other work changed files in the tree (one test file, compiled Python files, and the root `package-lock.json`). None was this session's: its only commands with the tree as working folder were `node` and `python3`, reading. Every quotation and every sentence was checked against the tree again at the last build, at 07:01 on 22 November 2026 by this machine's clock; a later change to a cited file may move a line number.

## How this brief was made, and its files

`BRIEF.md` is built; it is not edited by hand. Its sources are the eight files of `src/`. `check/extract_words.py` read every sentence of part 1.6 out of the repository and checked each against its source (`check/words.json`). `check/build_brief.py` wrote those sentences into the brief, checked every quotation against its file and lines, and wrote the list of states (`check/states.json`). `check/floor-check.cjs` is the tool of part 3; `check/fixture-pass` and `check/fixture-fail` are its test pages. Nothing in the repository was changed, and no git command was run.

To rebuild after a change to the tree or to `src/`:

`python3 check/extract_words.py [home] <saved issue comments> check/words.json`
`python3 check/build_brief.py [home] src check/words.json BRIEF.md check/states.json`
