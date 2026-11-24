# Variant 2 · "One thing, then the rest" · notes

Member-page round, issue #507. Thesis B of `../BRIEF.md`, and no other. Fictional data only (Meridian Ridge, `example.edu`, `555-01xx`). Nothing in the repository was changed; it was read only.

## The thesis in five lines

1. Every page decides what this person most likely came for at this moment, and gives that the page: one answer or one act, whole, in one card, first after the title.
2. The standing line comes before even that, on every page, and is never folded, moved aside or competed with.
3. Everything else the record holds stays on the page, beneath, under "More on this page", in folds named by what they hold.
4. Danger, uncertainty, the answer to her contest, a refusal, an anomaly and the warning about her link are never folded. Acts that are not this moment's act fold down, as the candidate folds a grave act. Every fold of a fact is marked for his register.
5. A frightened person on a phone should not have to read in order to find the thing she came for; she should only have to read to learn more.

## How to open it

`index.html` is the board: the thesis, the register points that bind every page, the eleven walks of the rubric as chains of links, and every state in the brief's order with what it does, where it leads and what it stands on (served today, owed by a named issue, or needing new behaviour). `states.html` is the flat list, one link per state. `pages/<state>.html` is each state as a member would be served it. Every page opens from disk with no network, works with scripts off, and is joined to the next state by ordinary links and forms. The dashed strip at the foot of each page is prototype scaffolding for the judge, not part of the page.

The pages are generated: `node tools/build.mjs` writes all of them from `tools/*.mjs`, reading every sentence of his register out of `../check/words.json` rather than typing it, so that a seated or drafted sentence is his byte for byte. `WORDS.md` and `REGISTER.md` are written by the same run from what the pages actually carry.

## What "the one thing" is, page by page

| page | the one thing (in the card) | gathered beneath |
|---|---|---|
| report page, at rest | the form: one field, one button, his placeholder for what is kept before the button | the standing question's link (his words), the route to ask |
| report page, received | "Received. Your report is on the record." and her way back: the link as a large row, with a copy control | the contest (folded), "Report something else" |
| report page, queued | the queued sentence, with its numbers | nothing (no link, no contest, as the product) |
| emergency answer (report page, receipt, standing question) | the numbers, as ink slabs inside his drafted sentence | why the page appeared (P-DF-RULE), folded |
| emergency page | "Call 911 now…" with the numbers as slabs | the campus-resource slot, the way back |
| her receipt page | what is true now: her contests first (ruling 252), then the status sentence, then "You do not need to report it again." | the link warning stays open beneath the card; the contest is folded |
| refusals and outages | the one sentence, and the way to report | nothing |
| notice page | what bears on her now: an ending or an anomaly first, the notice's own words when published, whether it is in effect | who owns and approved it; what opening the page recorded |
| did the fix hold? | the question as the page's heading, and three equal answers | nothing |
| email opt-out | what it stops, that opening changed nothing, that it cannot be undone here, then the one button | nothing |
| code door | the field and the act | asking for a new code (on the wrong-code page) |
| her record | the entries, each a fold whose summary is its seated kind and its place; a question waiting at her door comes before them | signing out |

## What I chose at each fork, and why

**The rule of what folds.** The thesis says the rest is "gathered and closed". The candidate folds grave acts and no fact. I folded acts freely (her contest, signing out, a new code) and folded facts only where they are not about now and not about her safety: who approved a notice, what opening the notice page recorded, why the emergency answer appeared, the four answers the product would show beside his placeholder, the entries of her record. Each of those is marked (V-07, V-10, V-11, V-16, R-24). On her receipt page I folded no fact at all: her contests are what is true now, and #624 says none is to be hidden (V-02).

**Her contest is folded, except when she is in it.** On the receipt page and under "Received", the contest is a fold whose summary is his drafted label itself, with its mark, so that the thing she presses to open it is the question it asks; the field inside is labelled by that same span. It is open on every state where she is acting (M-07.a, M-07.e, M-07.f, M-13.a, M-13.c) and stays open on M-13.d, because R-26 says words that name danger are never folded away. Whether her right may sit behind a fold at all is his (V-01). It is one press, by touch, Enter or Space, and a `details` element needs no script.

**The standing line.** The sealed safety voice (R-04): the warn wash across the top and a hairline under it, no box, no red; "Emergency?" in the warn ink. Every number is a link that dials, set in mono on the 17px rung, and made a 44px-tall target by line box and padding, not by type (R-05). Each number is held to its following punctuation so that no line begins with a comma. On the pages the API writes, his seated `S-SAFE` stands whole; its "911" dials and his own words "campus safety" are made a link that dials 555-0199. No number was added to his sentence (R-14). On the notice and opt-out pages the product's last sentence is moved first, and not repeated last (R-14, R-34); the page mark is added there, marked (R-15).

**Emergency answers.** The numbers inside his drafted sentence are drawn as the ink slab, the act's own clothes, because calling is her act (V-22). The heading takes focus on arrival. Nothing competes inside the card. "Call the numbers above" is true: they are above in reading order and at 320. Why the page appeared is folded so the page holds one instruction (V-07). The record line (`S-325-23`, `S-325-24`, `S-325-25`) is a polite live region; the retry button stays focusable while it waits (`aria-disabled`), so focus is never dropped.

**Uncertainty has its own room.** Not received yet, could not confirm, could not determine: a struct wash with a muted ink rule, never the warn colour of an error and never anything that reads as done (TR-02). An anomaly told to the person it happened to (a notice withdrawn, never approved, or with no approval on record) takes the warn wash, because attention is earned by that state. An error at a field is in words, in ink, on the warn wash, tied by `aria-describedby`, with her words kept (R-08). Nothing on any page is red; nothing is teal; nothing is green (R-09).

**Received is ink.** "Received. Your report is on the record." is a sentence in the calm voice with "Received." in weight, no tick, no chip, no colour (R-09). Her way back is the one large row on the card, then a copy control that only script can show and that collects nothing (R-17). After a report is received the form is not shown again; a builder's link offers a new report (V-23), so that she does not send the same words twice by accident.

**The report form.** The button is never greyed out. A builder's hint says what it needs, and the field's `required` gives the browser's own message with scripts off (the product disables the button and says nothing). His placeholder for what is kept stands before the button, as R-19 asks.

**The notice page is reordered.** The product begins with who owns and approved the notice and ends with the emergency sentence. Here the emergency sentence is first, then the card: an ending or anomaly, the notice's own words when published, whether it is in effect, that its content is not yet published. Owner and approval (as slots for a published name and a date, never a handle: R-33) and the fetch-count sentences are folded beneath, each fold named by what it holds (V-10, V-11, V-19). A notice with no recorded approval raises that sentence into the card (V-12). The corrected notice leads with his placeholder and the correction's words, and the original sits in a fold whose summary is his placeholder for its mark (R-32).

**Did the fix hold?** The question is the page's heading, inside the legend of its group, and the three answers are three equal buttons with an ink edge, full width, 48px tall, in his order. None is the filled slab, because none is the answer the page wants. The same page always offers all three (R-36).

**The code door.** One field, one act. On the second page the code field comes first and takes focus, because his row 6 asks for the code first, and the contact field below it is already filled with what she typed, which keeps row 6 true without asking her to retype it (R-40, V-24). The code field is one field with `autocomplete="one-time-code"` and `inputmode="numeric"`, nothing on paste. On a wrong code what she typed stays and a new code is one press away (V-14).

**Her record.** Each entry is a fold whose summary is his seated kind ("A notice sent to you", "A need you told us about") and its place; what the record holds of it opens beneath. A question waiting at her door is the one thing and comes before the entries (M-25.g). What is withheld says so, in his row 18.

**Titles.** Each page's title carries its first sentence, so that the tab and the screen reader's first announcement change with the state (V-20). Where two states differ only by a sentence he has not written, their titles are the same; the floor tool lists those, and they are listed below.

**Language and direction.** Every space is a logical property; direction is one attribute on the root (M-27.d); numbers and links carry `dir="ltr"` and isolate. Pseudo-localised text is padded by 40 per cent and nothing clips at 320 (M-27.a). The two-language emergency message puts the numbers before both blocks, each block with its own `lang` (M-27.c).

**Sealed grammar.** Every colour is a token of the locked candidate, declared once under the page's own scope class `.member` on the root, never on `:root` (R-01, R-02); both themes follow the device (R-03). Every size is a rung of the closed ladder, in rem so that her own text size carries. Weights 500 and 600 only. Uppercase only in the mono voice (the marks, the register notes). One motion: a result materialises once, 260ms, the sealed easing, cut under reduced motion. No hold anywhere (R-06). No font file (R-07). The focus ring is the sealed ink ring, 2px, offset 2px, on every control.

**The prototype's forms** use `method="get"` with no named fields, so that nothing she types travels in the address while the walk works from disk. The product's own forms post.

## What I would not do

- Put anything before, beside or over the standing line, including a skip link or a language control.
- Fold a fact about now: her contests, the status, the warning about her link, an answer, an anomaly, a refusal.
- Draw a progress line or steps for her report. The record holds one state and no time.
- Use teal for "received" or "recorded", or red for anything.
- Change the page's shape for a refusal by cause: every link that opens nothing gets one page.
- Offer two answers instead of three when a Yes cannot be taken.
- Put the operator's hold on any member act.
- Write any sentence about safety, consent, privacy, a right, an appeal or a promise. Every such place is his placeholder or his sentence.

## What cannot be built on the present product without new behaviour

- **Every contest on her receipt (M-12.i):** `appeal.receipt` reads one contest (`ORDER BY a.created_at DESC LIMIT 1`); #624 owes the read of all of them.
- **A refused contest that keeps her words (M-13.c):** the route returns her page unchanged and keeps nothing (`packages/spine/api/app.py:744-746`). Needs the route to answer with the page, an error tied to the field, and her words.
- **A contest that collapsed into an open one (M-13.d):** the door needs a new read of whether the appeal folded (`packages/spine/appeal.py:73-76`), and his sentence `H-05`.
- **A page between sending and showing (M-13.g):** engineering (post, then redirect to a result).
- **Per-state titles on the receipt page:** `receipt_door.TITLE` is one constant.
- **`S-SAFE` with links:** `ride_back._html` and `receipt_door` print it as plain text; making "911" and "campus safety" dial is a template change.
- **The notice page's published names and dates:** ruling 215, #536, #548. The notice's own words on its page: ruling 216's unit.
- **Pages for refused links (M-19.k, M-20.g, M-23.c) and the framework's own answers (M-10):** today they are JSON or raw text (#445, R-35, R-46).
- **The report page telling a refusal from a lost reply (M-03.j, M-07.f):** client only, no route change; the route already answers `Invalid report input.`
- **The code door and her record (M-24, M-25):** `member_code.py` and `member_record.py` are not in the tree (#504, #496). The fields of a record entry are not established; they are drawn as slots.
- **The texted reporter's way back (M-17), a queued report's reference (M-18), the question to people beyond the reporter (M-21), the web reporter's question (M-22):** #637, #485, `ride_back.askable` (refuses), ruling 207.
- **The standing question (M-26):** the framed decision #631, then #504.
- **Her language (M-27):** #522, #535, ruling 348's unit.
- **The route to a named human (M-28):** #528, ruling 206.

## My own account of its weaknesses

- **A fold is a decision the page makes for her.** If she came back to her receipt to contest, the act is one press further away than on a page that shows the form. I mitigated it (the fold's summary is the question itself, it is open whenever she is acting, and it is the first control after the card), but on a page where the status invites disagreement ("not something the campus can act on", "we could not confirm the fix") a judge could fairly say the act should be open. That is V-01, and it is his.
- **The thesis is weakest on her receipt page.** Because I refused to fold her contests or the link warning, the receipt page is close to the letter of thesis A: a card, a note, a fold. The thesis shows most on the emergency answers, the notice page, the question and the door.
- **Folded facts on the notice page** (who approved it, what the page recorded) are consent and privacy facts. They are one press away and named, but they are less in view than on the product's page.
- **Inline 44px number targets** make the standing line tall: at 320 by 720 it takes about 210 of the first 720 pixels on the web pages (less on the API's pages, whose sentence is shorter and has no second link). I chose target size over compactness.
- **The emergency slabs inside a sentence** wrap: at 320 "Call" ends a line and the slab begins the next. The sentence is whole and the slabs are unmistakable, but it is not as tidy as a list of numbers, which I could not draw without writing words.
- **The register notes are many, and they sit in place,** so the pages a judge sees are busier than the pages a member would. They are set small, in mono, behind a rule, but they still compete with the calm I was after.
- **The focus ring around a whole result card** after an act (focus moved to the result) is the sealed ring and is honest about where focus is, but it is a strong white outline on a calm page.
- **Same titles for some states**: M-20.b to M-20.e (the thanks) share one title because the product says the same sentence after each answer; M-12.b, M-12.j, M-12.k differ only by his unwritten sentence; M-23.c and M-23.d are one refusal by design.
- **Prototype limits**: the forms are GET with unnamed fields; the copy control needs script; the result focus uses `autofocus`, which a real page would set by script or by the server's response.

## The keyboard path of each act, walked from the markup

Read from `check/keyboard-paths.txt` (DOM order, which is the visual order: no CSS order, no positioning) and confirmed in the engine by Tab presses at 320 (`check/browser.log`: every stop drew the 2px ring and was on screen). On every page the first stops are the standing line's numbers and, on web pages, "Is this an emergency?"; the last are the route to ask, then the prototype strip.

- **Report (M-03.d → M-03.f):** 911 · 555-0199 · Is this an emergency? · the field (label "What is happening, and where?", hint and any error read with it) · Send report (Enter or Space). The result page moves focus to the result card, which is a status region; Tab continues to "Your report's status", the contest fold, "Report something else".
- **Keep her link (M-04.a):** focus arrives on the result · Tab · "Your report's status" (Enter opens her page) · "Copy the link" (with script; announces "Copied." in a status region).
- **Emergency answer (M-06.a to M-06.d):** focus arrives on the heading · Tab · 911 in the heading · the 911 slab · the 555-0199 slab · (M-06.c) "Try recording this guidance again" · "Your report's status" · the fold "How this page was chosen" (Enter or Space opens; its sentence follows).
- **Contest from the report page (M-07.a → M-07.b → M-07.c):** the fold (open) · the field (labelled by the fold's own label) · "Say this is wrong". While sending, focus rests on "Sending what you wrote. Keep this page open.", which is visible; the button stays focusable and says "Sending…". The reply page moves focus to the reply.
- **Contest from her receipt (M-11.h → M-13.a → M-13.b):** 911 · campus safety · the fold "What is wrong with how this was handled?" (Enter or Space opens it) · the field · "Say this is wrong". The answer is a whole page; its title and first card say what happened.
- **Did the fix hold? (M-20.a):** 911 · campus safety · Yes · No · I can't tell from here. Each is one press; the thanks page moves focus to its heading.
- **Stop email (M-23.a):** 911 · "Stop routine email" (one button, after every sentence that says what it does).
- **Code door (M-24.a → M-24.b → M-24.f):** the contact field · "Send a code". Then focus arrives in the code field · the contact field (already filled) · "Sign in". Then focus on "You are signed in" · "See your record" · "Sign out".
- **Her record (M-25.a):** each entry's fold, in order (Enter or Space opens one; its contents follow) · "Sign out".
- **Standing question (M-26.b):** three fields in order (what happened, where, when) · the button.
- **Notice (M-19.a):** 911 · "Who owns and approved this notice" · "What opening this page recorded".

## The checks, and what they do not show

Three instruments, kept in `check/`:

1. **The brief's floor tool** (`../check/floor-check.cjs`, jsdom 30.0.1 and axe-core 4.12.1 from the repository's web folder): `CHECK.txt`. FAIL 0 over 158 of 158 states. Its LIST lines are argued at the head of `CHECK.txt`.
2. **My own check** (`check/check.cjs`, the same jsdom and axe-core): every state has a page; axe violations; one h1 and one main; the header first and a safety sentence as the first words; the page mark once; his words byte for byte with the marks the product shows; every placeholder exact; every number dials; nothing leaves the prototype; every link and form target resolves; no duplicate ids; every `aria-labelledby` and `aria-describedby` names a real element; a field in error is tied to words. Output in `check/check.log` (FAIL 0); keyboard paths in `check/keyboard-paths.txt`.
3. **The browser check** (`check/browser.mjs`, extended from the proof driver): Chrome Headless Shell 159, one process, every state and the board, at 1280, 640 and 320 CSS pixels in the dark theme and at 320 in the light theme. axe-core with the WCAG 2.0, 2.1 and 2.2 A and AA tags; horizontal overflow; every control's rendered size; the contrast of every text element measured in the engine against every stop of its background (axe cannot judge text on a gradient, so this measures what axe leaves incomplete); the Tab path from the top with the ring and on-screen test at each stop; screenshots in `shots/`. Summary in `check/browser.log`, detail in `check/browser-results.json`.

What this does not show: one process of one engine is not how a member's browser runs. WebKit (what an iPhone runs) and Firefox were not checked. No screen reader was run: the screen reader's route was read from the markup and from axe. Touch was not used. Text at 200 per cent and user text spacing were not measured (the sizes are in rem and nothing has a fixed height, which is reasoned, not measured).
