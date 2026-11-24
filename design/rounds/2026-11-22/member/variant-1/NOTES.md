# Variant 1 · "The page is a letter" — NOTES

Member-page round (issue #507), thesis A of `../BRIEF.md`. Every state of part 2 is drawn: 158 of 158, plus four alternates so that every word of a state is seen (`M-11.f-noplace`, `M-11.g-noplace`, `M-11.h-noplace`, `M-19.f-rejected`). Open `index.html` (the board) or `states.html` (one link per state). Fictional data only: the brief's cast.

## The thesis in five lines

1. Every member page is one document, read top to bottom, in one order that never changes with the state.
2. That order is: the standing line; one sentence of what is true now; everything else the record holds, one plain paragraph each; then what she can do (last, and alone); then the route to a named human.
3. Nothing is folded, tabbed, stepped or revealed, so the page a screen reader hears, the page with scripts off and the page at 320 pixels are the same page.
4. A state is a different letter, not a different layout: the skeleton is fixed, only the sentences change.
5. It bets that a frightened person, a person on one bar and a person listening are all served by the same thing: nothing to operate before the truth is in front of her.

## What I chose at each fork, and why

- **Grammar.** The sealed console grammar throughout (R-01), both themes by `prefers-color-scheme`, tokens copied from the locked candidate and scoped to `.member` on the root element, never `:root` (R-02, R-03). One stylesheet, `member.css`, with the console's own contrast ledger at its head. No font file (R-07); no motion at all, so there is nothing to reduce.
- **The standing line (M-01).** The safety voice: the amber wash and one hairline, no box and no red (R-04). Each page keeps the sentence the product gives it (R-14): the web pages `P-SAFE-WEB` with "Is this an emergency?"; the pages the API writes the seated `S-SAFE`; the notice and opt-out pages `P-NP-911`, moved from last to first and marked (R-14, R-34). Every number is a `tel:` link set on a ladder rung (17 px mono) and made a 44 px target by padding, not by type (R-05). On the API pages "campus safety" inside the seated sentence is also made a link that dials 555-0199 (demo), because a frightened person who reads "call campus safety" should be able to; the sentence is unchanged, and this is marked V-08.
- **The page mark** stands once, in the header, under the standing line, in mono (R-12). On the notice and opt-out pages, which carry none today, it is added and marked (R-15).
- **What is true now.** The first sentence under the heading is set larger (19 px, 17 px on a phone) and in ink. On her receipt page, ruling 252 decides which sentence that is: her contest leads, then the state of her report. On the notice page, the ending or the validity leads, then the signed words, then who owns it, who approved it, and what opening the page did; the product today ends with the emergency sentence and opens with who approved it.
- **Her contests (M-12).** One contest is one paragraph under one sentence mark, as the product composes it. Two or more are an ordered list in stored order, each entry with a plain count as its heading ("First contest", "Second contest") so that a screen reader's list of headings tells them apart; an answered entry shows `Answered: …` and its why-sentence without the held sentence (R-21); no dates (R-22).
- **The act, last.** One `.fill` per page (R-06: a plain press, no hold, no second line). Her report form, her contest form, the three answers, the opt-out button and the code door are always the last thing before the footer. Before each button that sends something kept, his placeholder `H-07` stands with R-19.
- **The report form (M-03.d).** The button is never disabled for want of words; the field is `required`, so the browser says why in her own language when she presses it with nothing written (V-09). The field's limit is said before she reaches it ("Up to 20,000 characters.") and said again when she does (M-03.e).
- **After "Received" (M-04).** The result moves above the act, and the report form is not repeated beneath it; one link, "Report a campus issue", leads to a fresh form (V-01). Her link is a full-width, 17 px line of its own under `D-RP-KEEP`, never written as text (M6). No copy, share or send control is drawn (R-17): a copy needs script and is the first kind the brief allows, and I kept the letter whole without script; her phone's own long-press copies a link.
- **Equal answers (M-20).** Yes, No and "I can't tell from here" are three full-width buttons of one weight, so the page does not lean her toward an answer (V-02). Three answers always; a Yes that cannot be taken is answered by the one page of a dead link (R-36).
- **Errors.** An error is said in words, beside the field, tied to it by `aria-describedby`, with `aria-invalid`, her words kept in the field, in ink with an amber edge (never red: a refusal is not breakage, R-08). The words are mine and plain: "The campus could not take these words as they are. They are still in the box. Change them, then send again."
- **Refusals.** Every link that opens nothing has one page per door (M13): the receipt door's `B-RC-REFUSED`; the notice and follow-up door's `H-08` as the heading; the opt-out's `P-OPT-REFUSED`. Each keeps its standing line and, where it is a capability page, "Report a campus issue" as the way to report. Nothing on any of them differs by cause.
- **Messages.** A text or an email is drawn as a quoted message beside the page its link opens (M-17.a, M-22.a, M-24.c). Where no page opens (M-17.c, M-17.d, M-17.e), the message is drawn in a frame that carries the standing line; the frame's caption names no number and no address.
- **Language (M-27).** Pseudo-localised text (each letter marked, length padded by 40 per cent), never a translation; `lang` on the page and on each passage; right to left by `dir="rtl"` on the root and nothing else; numbers and fields held left to right by `dir="ltr"` on the element. On the pseudo-localised page the English standing line stays first and hers stands beside it (V-04): a link's holder may not be the person whose language is on the record, and the numbers must survive a wrong guess.
- **Focus.** The pages the API writes are new pages: focus starts at the top, where the standing line is, and the title carries the state. Where the product changes the page without a new page (the report page's results, the emergency answer's heading, the contest's sending), one small script, `focus.js`, moves focus once to the element marked `data-focus`, exactly as the product does; the page is whole without it.
- **Capability pages send nothing anywhere**: no host but this folder, `<meta name="referrer" content="no-referrer">` on every page and `rel="noreferrer"` on the way to report, so her link never walks out in a Referer (M15).

## What I would not do

- Write, shorten, split or reword any sentence of his or of the product's; every one is read out of the brief's `check/words.json` by the generator, so it cannot drift by a character. Where the seated answers line of M-21 names three buttons whose bytes are not established, the buttons are slots (V-03), not a split.
- Put teal, a tick or a chip beside "Received" or "This guidance was recorded." (R-09). Put red anywhere. Make anything bigger to make it urgent.
- Fold, tab, step or hide a fact, including the second contest, the sentence that anyone with the link can contest in her name, or the "why".
- Draw a timeline, a progress line or dates. Her page reads no time (R-22), and a step drawn for a stage the record does not hold is a false step.
- Name the seat that holds her contest, by name, role or initial (R-23).
- Join her receipt's door to the code's door (M7), or one capability page to another (R-31).
- Put the operator's hold on any member act (R-06, A-16).

## What cannot be built on the present product without new behaviour

| state | what is missing |
|---|---|
| M-02.b | keeping the pre-script help in `#root` when the app fails at its root (V-05): `web/index.html` and `web/src/main.tsx` |
| M-03.e, M-03.g | builder words and a live hint; M-03.g also needs a bound on the request (`ReportPage.tsx:104-148` waits forever) |
| M-03.j, M-07.f, M-13.c | the route's refusal (`Invalid report input.`) told apart from a lost reply, and an error page for the receipt door that keeps her words (`app.py:744-746` returns the page unchanged) |
| M-07.e | his `S-445-LOST`, which is on another branch |
| M-10.a–d | pages in place of the framework's raw answers (#445), in `packages/spine/api/app.py` |
| M-12.i | every contest as its own entry: the read in `appeal.receipt` ends `ORDER BY a.created_at DESC LIMIT 1` (#624); the page needs a list of `(held, outcome, policy)` per contest |
| M-12.h | answers to a contested handling (#627, #635) and his `H-04` |
| M-12.j | the contest clock (#634) and, if he wants one, `H-03` |
| M-12.k | a seat's published name (#536, #548) |
| M-13.g | send, then show (POST, then a redirect to the GET page) at `POST /r/{receipt}` |
| M-14 | `deflection_page` today prints the numbers as plain text and offers no way back (R-28) |
| M-15.c | the receipt door's throttle (#630, undecided) |
| M-17 | a link in the reply to a text (#637) |
| M-18 | a queued report's reference (#485) |
| M-19 | the order of `_notice_html` (validity first, emergency sentence first); M-19.b and M-19.j: the notice's own words on its page (ruling 216); M-19.k: a page in place of `{"detail": "no such notice page"}`; a published name in place of `owner_ref` and `approver_ref` (ruling 215) |
| M-20.f, M-20.g | a page in place of raw JSON for a dead or refused follow-up link |
| M-21 | `ride_back.askable` refuses `people_beyond_the_reporter` |
| M-22 | the web reporter's ask by email (ruling 207, F4-060) after #504 |
| M-23.c, M-23.d | a page in place of the JSON that carries `P-OPT-REFUSED` |
| M-24, M-25 | `packages/spine/api/member_code.py` and `member_record.py` do not exist (#504, #559, #496); the record's fields are not established |
| M-26 | the screen (#631, framed) and the route at her door; a queued question has no appeal id |
| M-27 | a member's language on the record and reviewed variants (#522, #535); no way for a link's holder to her language is ruled (R-45) |
| M-28 | the route to ask (ruling 206, #528) |
| every API page | the new markup and the one stylesheet: today `ride_back._html` writes an inline `style` and no class |

## The keyboard path of each act, walked from the markup

Tab moves forward, Shift+Tab back; Enter follows a link; Enter or Space presses a button; Enter in a single-line field sends its form. No `tabindex` above 0 exists anywhere; the only `tabindex="-1"` are the result regions and the emergency heading that receive focus. The engine walked every page at three widths and found every path in document order (check.log, part 3).

- **Every web page, first stops:** `911` → `555-0199 (demo)` → `Is this an emergency?` → (page) → the route to a named human → the prototype's two links.
- **Every API page, first stops:** `911` → `campus safety` → (page) → the route → the prototype's links.
- **Every notice and opt-out page, first stop:** `911` → (page) → the route.
- **Report (W1, M-03.d → M-03.f → M-04.a):** the three standing stops → (M-03.a/c: the raised help's `911`, `555-0199 (demo)`, `Is this an emergency?`) → the field "What is happening, and where?" (its hint is read with it) → `Send report` → Enter. Pressed empty: the browser's own message, in her language, at the field. M-03.f: focus is moved to "Not yet received…", the field is read-only and the button reads `Sending…`. M-04.a: focus is moved to the result ("Received. Your report is on the record."), announced; Tab → `Your report's status` → the contest field → `Say this is wrong` → `Report a campus issue` → the route.
- **Contest on the report page (M-07.a → b → c/d/e/f):** field → `Say this is wrong` → Enter. M-07.b: focus rests on "Sending…" in view, never on nothing (#604). M-07.c/d: focus on the product's sentence; the form is gone; Tab → `Report a campus issue`. M-07.e: focus on his sentence; Tab → the field, her words still in it → the button. M-07.f: the field is `aria-invalid` and its error is read with it.
- **Emergency answer (W2, M-06.a–f):** focus is moved to the heading "If someone may be in danger, call 911 now" → Tab → `911` (in the heading) → `911` → `555-0199 (demo)` → (M-06.c: `Try recording this guidance again` → Enter → M-06.d, the button disabled while it runs) → `Your report's status` → the route. Nothing stands before the numbers.
- **Emergency page (M-08.a):** the standing stops → `911` → `555-0199 (demo)` (in "Call 911 now…") → `Back to reporting a non-emergency campus issue` → the route.
- **Her receipt page and its contest (W4, M-11.h → M-13.a → M-13.b):** `911` → `campus safety` → the field (label, its draft mark and hint read with it) → `Say this is wrong` → Enter → a new page; focus starts at the top; the title says "You said this was wrong." and her contest leads the page.
- **Emergency answer at her receipt's address (M-14.a/b):** `911` → `campus safety` → `911` → `555-0199 (demo)` → `Your report's status` (back to her page) → the route.
- **Follow-up question (W5, M-20.a):** `911` → `campus safety` → `Yes` → `No` → `I can't tell from here` → the route. The question is the group's legend and the page's heading, so each answer is announced inside it. Enter on any answer → the thanks page, a new page.
- **Opt-out (W10, M-23.a):** `911` → `Stop routine email` → Enter → M-23.b, a new page. A second press → M-23.d, the one refusal.
- **Code door (W7, M-24.a → b → f):** `911` → `campus safety` → "Phone number or email address" → `Send a code` → Enter → M-24.b: the contact field (filled with what she typed) → "Sign-in code" (one field, numeric, `autocomplete="one-time-code"`, paste untouched) → `Sign in` → `Send a code` (a new code, without losing her place) → Enter on `Sign in` → M-24.f: `See your record` → `Sign out`. M-24.d: the code field is `aria-invalid` and tied to his placeholder; the code she typed is kept.
- **Her record (M-25.a):** `911` → `campus safety` → the `911` inside the notice's signed words → `Sign out`. Each entry's heading is its kind, read by a list of headings.
- **Standing question (W8, M-26.a → M-24.a … → M-26.b → c):** on the report page, after `Send report` → the placeholder link → her door; then what happened → where → when → the button slot → `Sign out`. M-26.c: focus on the product's sentence → `This question's page`.

## What the checks say, argued

- **The brief's floor tool** (`CHECK.txt`): FAIL 0 over 162 pages. Its LIST lines, argued:
  - `axe could not judge color-contrast` on every page: jsdom has no layout. The engine judged contrast on every page in both themes and found no violation (check.log, part 3).
  - `P-SAFE-WEB-NAME not found` (M-01.a): it is the standing line's accessible name, an `aria-label`, not visible text, exactly as the product uses it.
  - `D-ST-done`, `D-ST-closed_verified`, `D-ST-closed_unverified` not found on M-11.f/g/h, and `P-NP-OVER-rejected` on M-19.f: a page shows one form or the other; the other is drawn on the four alternates the tool lists as "not a state id".
  - `S-ST-not_campus-2` (M-11.i) and `P-NF-JSON` (M-19.k): he seated the first and the code withholds it; the second is the raw JSON the page replaces. Each stands quoted inside its register note, not as page content.
  - `P-NP-NOTCOUNTED` not on M-19.a: M-19.a draws the counted case; M-19.c to M-19.g draw the not-counted one.
  - `points by position`: "the numbers above" (M-05.b, M-06.c/d/e) and "the numbers above are" (M-09) point to the standing line, which is above in reading order at every width; "the button below" (M-23.a) and "the code below" (M-24.b–d) point to what follows in reading order.
  - `one title for N states`: the letter's point — M-04.a/b, M-07.c/h, M-08.a/b, M-09.a/c, M-17.a/b, M-17.c/d/e, M-19.a/b, M-20.a/h/i, M-20.f/g, M-23.c/d and M-27.b/d are the same page in the product's terms, and two of them must be identical by law (M13).
  - `1 script element`: `focus.js`, on the 22 pages where the product moves focus without a new page; each is whole without it.
  - `text that carries no attribute`: the prototype's own last line on every page, the field labels drawn as slots on M-26, and the pseudo-localised text of M-27; none is a member sentence.
- **My own check** (`tools/check.cjs`, `check.log` parts 1–2): header before main and the standing line first on every page; one page mark; one h1; the route first in the footer; every link and form resolves inside the folder; every state linked from the board and from `states.html`; every form sends without script; every number held left to right; no host but this folder.
- **The real engine** (`tools/browser-check.mjs`, `check.log` part 3): 162 pages, each at 1280, 640 and 320 CSS px in the dark theme and at 320 px in the light theme: 0 axe violations (WCAG 2.0, 2.1, 2.2 A and AA, contrast included); 0 pages with sideways scrolling at any width; 486 Tab paths, none out of document order, longest 11 stops; 0 focused controls without the 2 px ring, 0 hidden or covered; 0 controls under 24 x 24 px outside a sentence; 648 screenshots in `shots/` (`<state>@<width>.png`, `<state>@320-light.png`). axe left 67 nodes per run "incomplete" for contrast, argued:
  - "background gradient": the `.fill` act, an ink gradient from `--acc-hi` to `--acc`. Its words against each stop, computed by the floor tool from the ledger: dark 18.77:1 and 15.58:1; light 14.76:1 and 16.89:1. Both stops pass in both themes, so every point between them passes.
  - "only non-text characters": the `Sending…` line and the pseudo-localised padding of M-27 (`·····`), which carry no meaning by contrast.
- **Before the final run** my own check failed 102 pages on its own rule (it demanded `dir="ltr"` on the words "campus safety", which are not a number), miscounted the floor tool's summary line as a failure, and tested a link to `check.log` before writing it. The checker was corrected, not the pages. One engine run was started with a relative folder and loaded nothing; it was stopped and run again with the folder resolved. Its numbers are not used anywhere.

## What this does not show

One headless Chrome process in single-process mode is not how a member's browser runs. WebKit, which an iPhone runs, was not checked; nor Firefox; nor a real screen reader (VoiceOver, TalkBack, NVDA). Text at 200 per cent and her own text spacing were not applied by the engine. A `tel:` link was not followed to a dialler.

## Its weaknesses, honestly

- **Length.** The thesis's own risk is real. Her receipt page with two contests, the state, two drafts, the form and his placeholders is long on a phone (M-12.i is about 1,900 px tall at 320 px), and the contest form she came to use is last. A person returning to see whether anything changed must read from the top; the letter has no "new since you were here", because her page reads no time.
- **The register notes make every prototype page longer than the product's would be.** They are in place by the brief's rule; a judge must read past them to see the letter's own length.
- **The emergency answer carries more beneath the numbers than one thing**: the record's line, the fixed-rule paragraph and her link all follow the numbers, as the product's do. The numbers are first and largest by space, but the page is not "one thing".
- **Uncertainty has no shape of its own.** `D-ST-unknown`, `D-ST-unrouted`, `D-RP-FAILED` and `S-325-24` are drawn as plain paragraphs in ink, neither success nor failure, which is honest but carries the uncertainty only in words. The candidate's "presumed" lean (italic, dotted) was drawn for a model's inference, not for the record's own silence, so I did not borrow it.
- **The report form is not repeated after "Received" (V-01).** A person who wants to report a second thing must follow one link; the product today keeps both.
- **Pages the API writes start focus at the top on every new page**, so a screen-reader user who has just sent a contest hears the standing line, the mark and the heading before her contest's state. That is the letter, and it costs her three stops.
- **Pseudo-localisation shows room, not truth.** It does not prove a real Spanish or right-to-left text fits, and the doubled standing line on M-27.a (V-04) is a position the founder may strike.
- **The prototype's links stand in for the product's form posts** (`method="get"` to the next state's file, with the fields unnamed so nothing travels in the address); a judge walking it types into fields that send nothing.
