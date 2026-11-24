# Member pages, round #507 — judge's findings: the person under stress, and the truth

Judge: independent; built none of the variants. Written 22 November 2026.
Lens: each variant walked as a frightened person on a phone with one bar, as someone returning days later with only a link, as someone told no, and as the person in harm's way. For every act: the steps, where a wrong act is one slip away, where the screen says more than the record holds or hides what it holds, where uncertainty is drawn as certainty, where a refusal is not said where she is, where a second press acts twice, what happens when the sign-in ends mid-act or the network is slow.

Nothing in the repository was changed. No git, no GitHub, no docker. Fictional data only (the variants' own pages).

## Verdict in one paragraph

**Variant 2 is the strongest on this lens (7/10), Variant 1 is close behind (6.5/10), and Variant 3 is last (5/10).** I would trust Variant 2 with a person in harm's way. The two pages she meets are best there. The emergency answer puts the numbers as large ink slabs (911 at 67×48 px, 555-0199 at 190×48 px) and folds the explanation beneath them. The notice page leads with what bears on her now. Every act in flight keeps focus and cannot be pressed twice. Variant 2 makes its mistakes in the reporter's journey, not at the moment of harm:
- her contest is folded on every receipt page;
- the before-you-send placeholder `H-07` is missing on 36 of those pages;
- a lost contest reply is drawn as an error in her words;
- what she typed is thrown away when her sign-in ends.

Variant 1 says the least that is untrue. But a second press is live while a contest sends, its emergency retry drops focus, and a refusal on the report page is never announced. Variant 3 carries uncertainty best. But its notice page tells a person holding a withdrawn notice that it "is valid until" a date, under a red "never in effect" banner. It also buries the notice's validity behind who owns it and who approved it. On a notice page that is the one thing that must not happen.

**The one idea to graft into Variant 2:** Variant 3's V-08. With script, her contest is sent from her own receipt page, and a lost reply is said in place with his `S-445-LOST`. Her words stay in the field and the standing line stays above her. Without script the page posts as today. Today a network failure mid-contest leaves her on the browser's own error page with no safety line (M-13.h). Every variant draws that state, and only Variant 3 cures it.

---

## What was run (instruments, all mine, all under `design/member/judge-stress/`)

| instrument | what it did |
|---|---|
| `judge-stress/tools/walk.mjs` (extended from `scratchpad/tools/browser-drive-proof.mjs`) | Chrome Headless Shell 159.0.8154.6, one process (`--single-process --no-zygote`), driven over DevTools. It loaded every page of every variant (162 / 158 / 158) at 1280, 640 and 320 CSS px in the dark theme and at 320 in the light theme: **1,912 runs**. At each width it ran axe-core 4.12.1 in the engine (tags wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa, contrast included), checked sideways overflow and every element past the edge, and checked every control under 24×24 outside a sentence. It walked the Tab path from the top of the page, checking at each stop the 2 px ring, in view, not covered, and DOM order. It also compared the page's text with scripts on and off. Screenshots: `judge-stress/shots/variant-N/<state>@<width>-<theme>.(png\|jpg)` and a full page `…@320-dark-full.jpg` for every state (2,390 files). |
| `judge-stress/tools/clean-first-screen.mjs` | The member's own first screen. It hid the register notes and prototype strips, then loaded every page at 320×568, dark and light. It measured where the header ends, where the h1, the state's first sentence and the act stand, and the page height. Screenshots: `judge-stress/shots/clean/variant-N/`; side-by-side comparisons in `judge-stress/shots/compare/`. Table: `judge-stress/results/clean-first-screen.txt`. |
| `judge-stress/tools/onebar.mjs` | Each variant served on 127.0.0.1 (python3 http.server, ports 8781–8783; all three servers stopped after the run). The network was throttled in the engine to GPRS-like (500 ms, 50 kbit/s) and 2G-like (300 ms, 250 kbit/s) with the cache off. It measured when the HTML arrived and when anything was first painted. It then blocked `member.css` to see the page if the stylesheet never comes (`judge-stress/shots/no-css/`). Results: `judge-stress/results/onebar.json`. |
| `judge-stress/tools/probe.mjs`, `submit.mjs` | Targeted measurements: where the keep-link, the contest field, the errors and the validity line stand; where focus rests on arrival; whether a form submits from disk with scripts on and off; what happens to focus when a button is disabled in place. |
| the brief's `check/floor-check.cjs`, run by me | V1 FAIL 0 · V2 FAIL 0 · V3 FAIL 1 (M-27.a, A-13, the pseudo-localised standing line; argued by V3 as V-12). Output: `judge-stress/results/floor-v{1,2,3}.txt`. |
| `judge-stress/tools/dump.cjs` | A text dump of every page (headings, controls, folds, marks, register notes) that I read state by state: `judge-stress/results/dump-v{1,2,3}.txt`. |

### What the engine found, for all three alike (the designers' engine claims reproduced)

- axe-core in the engine: **0 violations in 1,912 runs.** The only incomplete results are text on a gradient. I computed text against every gradient stop: the lowest is 5.46:1 (V2, the "Second contest" label). The rest are 6.11:1 and up, and the fills are 15.58:1.
- Sideways scroll and elements past the edge: 0 at every width.
- Tab path: every stop drew the 2 px ring, was in view and was not covered, and no stop broke DOM order. **The first Tab stop is `911` on every page of every variant.** The longest path at 320 is 12 stops (V1), 16 (V2) and 18 (V3).
- No control under 24×24 outside a sentence. Every number is 44 px tall or more.
- Scripts off: only the copy-link control (V2, V3) differs, by design. Every act's form submits from disk with scripts on and off (V3's POST forms included).

### What this does not show

One headless Chrome process in single-process mode is not how a member's browser runs. **WebKit, which an iPhone runs, was not checked**, and Firefox was not either. No screen reader was run: the screen reader's route was read from the markup, the accessibility attributes and axe. Touch was not used and `tel:` links were not followed to a dialler. Text at 200 per cent and her own text spacing were not applied. The one-bar figures come from python's http.server, which sends no gzip; a real server would shrink the stylesheet, and the gap would shrink with it. The brief's line "NOT CHECKED IN A REAL BROWSER" was written when no engine started. These pages were checked in one real engine, Chromium, and in no other.

---

## Findings shared by all three

1. **On one bar, the standing line arrives but is not painted until the stylesheet does.** All three put the safety sentence in the page's first bytes, then link one external `member.css` (14.9 / 17.4 / 15.7 KB), which blocks rendering. Under the GPRS-like profile the HTML was in the browser at 0.8–1.3 s and nothing was painted until 3.6 s (V1), 4.1 s (V2) or 4.3–4.5 s (V3). V3 also fetches `member.js` in parallel. For about three seconds a person on one bar sees a blank screen while the numbers sit unpainted in memory (M1, M4, M-11.m). Under 2G the first paint is at 1.1–1.3 s. With the stylesheet blocked entirely, all three fall back to a readable page that still begins with the standing line and dialable numbers (`judge-stress/shots/compare/no-css-M-06.a-v1v2v3.png`). V3's hidden accessible name "Emergency guidance" then shows as stray text. **This is a note for the build, not a difference between variants:** each page should carry the standing line's few rules inline, as the API's pages carry inline style today.
2. **A double tap on the follow-up answer lands on the dead-link page.** On M-20.a, all three use a plain one-press form with no guard. A second tap after the first was recorded meets the link as spent and gets the one refusal page `[H-08]`, so a frightened person is told the link opens nothing just after her answer counted. None of the three guards against it (V2 and V3 guard the report and the contest, but not this) and none marks it. The same is true of the opt-out (M-23.d, which the brief does ask for) and of the receipt-page contest's POST.
3. **M-13.f says "Please try again" with nothing on the page to try again from.** All three show `B-RC-UNAVAILABLE` and his `S-445-LOST` (R-27 marked) and drop her words. This is faithful to the product; I record it for the register.
4. **Some titles write the gist of a sentence that is his.** V1 M-24.i "Signed in no longer"; V2 M-24.i "Your sign-in ended"; V3 M-24.i "Your sign-in has ended", and M-15.c and M-24.e "please wait". These are minor, but each is a sentence about a right or a wait that `H-16`, `H-02` or `H-15` reserve to him.
5. **No variant uses teal, a tick or a chip on "Received" or "recorded" (R-09), and none uses size for urgency.** Every refusal page keeps the standing line and a way to report. Where the product draws one refusal for several causes, each variant draws one page; I compared M-19.k with M-20.g, and M-23.c with M-23.d, and the bodies are identical byte for byte in each variant.

---

## Variant 1 · "The page is a letter" — 6.5 / 10

**The score rests on this:** it is the most truthful page set. It folds no fact, the notice leads with its validity, her words are kept when the sign-in ends, and the English standing line is kept first beside her language. Against that, three stress defects at the moment of acting: a live second press while a contest sends, focus dropped on the emergency retry, and refusals on the report page that are never announced. Uncertainty has no shape of its own.

### Where she is under stress

- **A second press acts twice while her contest sends** (`variant-1/pages/M-07.b.html`, M-07.b). The page shows "Sending…" and moves focus to it. Beneath it, though, the contest field stays editable and **"Say this is wrong" stays an enabled submit button**. In the engine, pressing it again on M-07.b sent the form again (it landed at M-07.c). V2 and V3 draw that button `aria-disabled` and the field read-only.
- **The emergency answer's retry drops focus** (`variant-1/pages/M-06.d.html`, M-06.c→M-06.d). The retry button is drawn `disabled` while it runs. In the engine I focused "Try recording this guidance again" and disabled it in place, as the product does: **focus fell to the body**. A keyboard or screen-reader user on an emergency page loses her place and hears nothing. V2 and V3 use `aria-disabled`, and focus stayed on the button.
- **A refusal on the report page is not announced** (`variant-1/pages/M-03.j.html` M-03.j; `variant-1/pages/M-07.f.html` M-07.f). The error is tied to the field (`aria-invalid`, `aria-describedby`) and her words are kept. But it is not in a live region and focus is not moved, and on the product's report page the result arrives without a new page. After pressing Send, a screen-reader user hears nothing (A-09). On the receipt page (M-13.c) the new page's title carries the refusal, so that case is said.
- **On M-04.a the contest field stands open directly under "Received"** (`variant-1/pages/M-04.a.html`). A reporter who wants to add a detail can file a contest by mistake, one slip away. This is faithful to the product (M-07.a), and V2's fold avoids it. The keep-link "Your report's status" is on the first screen (y = 517 at 320×568), but there is no copy control (R-17, argued).
- **The emergency answer is not one thing** (M-06.a–e). The numbers come first, as inline links 44 px tall. Then follow "not discarded", the fixed-rule paragraph and her link. Her link stands at y = 830, below the first screen, and V1 says so itself.
- **Told no / returning with a link** (M-11.i, M-11.h, M-17.b). This is V1's best walk. The state's sentence is at y = 173, and the contest form is open with its field at y = 531–549 on a 568 screen. Her right is visible and needs no press to reveal it.
- **Session ends mid-act** (`variant-1/pages/M-24.i.html`). What she was writing is kept in a read-only field labelled "What you were writing" (builder's), followed by "Sign in again" and a way to report. Nothing is thrown away unseen.
- **Pseudo-localised page** (`variant-1/pages/M-27.a.html`, V-04). The English standing line stays first, with hers beside it, so the numbers survive a wrong guess about a link holder's language. This is the most protective of the three.
- One bar: first paint at 3.6 s, the fastest of the three (smallest sheet).

### Truth

- No state claims more than its record. The notice page leads with the validity or the ending at y = 141 (`variant-1/pages/M-19.a.html`, M-19.b, c, e, f, g). A withdrawn notice reads "Its recorded expiry was…" (`P-NP-WAS-RECORDED`), which is correct.
- **A draft heading is shown as settled** (`variant-1/pages/M-14.a.html`, `M-14.b.html`). `D-DF-HEADING` ("If someone may be in danger, call 911 now") carries no `DRAFT — not seated` beside it, though the product shows one (TR-08). The floor tool missed it. V2 and V3 carry the mark.
- **M-01.d draws her words as already gone** (`variant-1/pages/M-01.d.html`). The guidance has merely failed to open in place, yet the report form is drawn empty. V2 and V3 keep her words in the field.
- **Uncertainty is carried in words only** (M-11.c, M-11.k, M-11.l, M-19.g, M-03.h, M-06.c): plain ink, the same as a settled state. It is honest, but "we do not know" has no home of its own (V1's own note says so).
- M-03.h marks V-06 (sending again may make a second report).
- M-20.a sets the lead and the `H-09` placeholder before the question, and the third answer "I can't tell from here" falls below the first screen (598–650 at 320×568), so on first sight only Yes and No are offered.

---

## Variant 2 · "One thing, then the rest" — 7 / 10 (strongest on this lens)

**The score rests on this:** the best page at the moment of harm. Every send, contest and retry is `aria-disabled` with focus kept and a plain sentence ("Sending what you wrote. Keep this page open."). A refusal focuses the field so it is announced. The notice leads with the ending or anomaly and the signed words. The receipt page is the most compact for someone arriving with only a link. Against that: her right to contest sits behind a fold on every receipt page, without the before-you-send placeholder; a lost contest reply is drawn as her error; and her typed words are dropped when the sign-in ends.

### Where she is under stress

- **The emergency answer is one thing** (`variant-2/pages/M-06.a.html`, M-06.a–e, M-08.a, M-14.a/b). The h1 takes focus, and the next Tab stop is the number. The numbers inside his drafted sentence are ink slabs: 911 at 67×48 px, 555-0199 at 190×48 px (y = 415 and 471 at 320). These are the clearest targets of the three for a shaking thumb, made large by space and not by type (R-05, V-22 marked). Why the page appeared is folded (V-07 marked). Only her link and the record's line follow.
- **Every in-flight act holds still.** M-03.f and M-03.g show the "Sending…" button as `type=button aria-disabled` with her words read-only (`variant-2/pages/M-03.g.html`: "Still trying to send. Your words are still here."). M-07.b keeps focus on "Sending what you wrote. Keep this page open." with the button `aria-disabled` (`variant-2/pages/M-07.b.html`). M-06.d keeps focus on the `aria-disabled` retry (focus checked in the engine). **No second press is possible on any of them.**
- **A refusal is said where she is** (M-03.j, M-07.f, M-13.c). Focus moves into the field, so the error tied to it is read aloud, and her words are kept. It is the only variant that announces the report page's refusal.
- **The notice leads with what bears on her now** (`variant-2/pages/M-19.a.html`, M-19.b, f, g, j). The validity or the ending sits at y = 160 in a card. When the notice's own words are published they come first (y = 169), with the validity beneath. Who owns and approved it, and what opening the page recorded, are folded beneath (V-10, V-11 marked). That last item is her own privacy fact, now one press away.
- **The follow-up question** (`variant-2/pages/M-20.a.html`): all three answers on the first screen at 320×568 (378–538), equal, 48 px tall. It is the only variant where "I can't tell from here" is seen without scrolling.
- **Returning with only a link** (M-17.b, M-11.*): the shortest receipt page (735 px at 320), with what is true now in a card at y = 204.
- **Told no, her right is one press away** (`variant-2/pages/M-11.i.html`, `M-11.h.html`; every M-11.*, M-12.*, M-17.b). The contest is a closed `<details>` whose summary is the drafted label itself (V-01 marked). For a person whose page has just said "not something the campus can act on" or "we could not confirm the fix", the act she is most likely to want takes one more press than in V1. The fold is native and keyboard-reachable.
- **Session ends mid-act: her words are not kept** (`variant-2/pages/M-24.i.html`). It shows only `[H-16]`, a link to get a code and a link to the report form. Nothing she typed is on the page. V1 and V3 keep it.
- **The standing line is the tallest of the three** (its band ends at y = 234 on web pages at 320, against 214 and 210). One bar: first paint at 4.1 s.

### Truth

- **A lost contest reply is drawn as her error** (`variant-2/pages/M-07.e.html`). His `S-445-LOST` stands in the error style (`.err`, warn wash, amber rule), and **her words are marked `aria-invalid="true"`**. A screen reader says "invalid entry" of words that were never refused; the record only failed to answer. Uncertainty is drawn as failure (TR-02). V2 draws the report's own lost reply correctly as `.unsure` (M-03.h), so the two are inconsistent. M-03.e also marks a full but valid field `aria-invalid`.
- **The before-you-send placeholder is missing where she actually contests.** `H-07` with R-19 stands only on M-03.d, M-07.a and M-13.a (V2's REGISTER lists exactly these three). **On 36 pages whose folded contest form is live, there is no `H-07` and no R-19 mark** before "Say this is wrong": M-01.b, M-04.a, M-04.c, M-11.a–m, M-12.a–k, M-13.b, M-13.c, M-13.d, M-13.g, M-17.b, M-18.c, M-27.b, M-27.d and M-28.a. On those pages an act that stays forever is offered with nothing standing before it (TR-03).
- **A refusal in builder's words where the sentence is his.** The visible h1 of the dead notice and follow-up page is "This link opens nothing here" (`variant-2/pages/M-19.k.html`, M-20.f, M-20.g), and M-10.a's is "Nothing is at this address". `H-08` reserves to him what a person is told when such a link opens nothing. The heading tells her before his placeholder does. The words are listed in WORDS.md but not marked for the register. They are true; whose they are is the question.
- **The title differs by cause** (`variant-2/pages/M-09.c.html`): "That page does not exist — a malformed notice link", against M-09.a's "That page does not exist" (TR-05, minor).
- M-24.e's h1 is "Get a sign-in code" (row 1, seated as the first page's title) on the page where she must wait (`variant-2/pages/M-24.e.html`). The heading invites the very act the page must hold back.
- M-14.b's link "back to her page" goes to M-12.b ("A named human holds that.") after a contest that is still waiting in line. This is the prototype's route, not page text, but it walks into a state the record would not hold.
- M-08.a and M-08.b draw the campus resource as `[campus resource]`, not as the `H-30` placeholder (fidelity, minor).
- Uncertainty has a home of its own (`.unsure`) for a send (M-03.f, g, h), a record not confirmed (M-06.c) and a notice status not determined (M-19.g). But not for her receipt's own uncertain states: M-11.c, k and l use the same card as a settled state.

---

## Variant 3 · "Her copy of the record" — 5 / 10

**The score rests on this:** the most thorough honesty apparatus.
- Uncertainty has its own form on every page.
- "where it stands as this page opened" is provenance without a time.
- Withheld things are named.
- Focus is held on `aria-disabled` buttons in flight.
- A lost contest reply is said in place (V-08).
- Words are kept when the sign-in ends.

It is let down where the stakes are highest: the notice page contradicts itself about whether a withdrawn notice holds, and it puts the notice's validity behind who owns it and who approved it. The receipt and report pages are also the longest of the three: her way back and her right to contest stand below the first screen.

### Truth

- **A withdrawn notice says it "is valid until"** (`variant-3/pages/M-19.f.html`, M-19.f and its rejected alternate in the same file). The page opens with a red banner, "never in effect" (alarm wash, `.state-banner.breakage`). Under "How long it holds" it then says **"This notice is valid until ⟨date and time⟩."** (`P-NP-IS-VALID`). That is a validity that outlives the notice, which the brief forbids on M-19 ("Never … A validity that outlives the notice"), and the page contradicts itself. The product's line for a notice ended by its state is `P-NP-WAS-RECORDED`; V1 and V2 use it. **This is a TR-01 failure**, it is not in V3's REGISTER, and it is in front of the person in harm's way.
- **The notice's validity comes fourth** (`variant-3/pages/M-19.a.html`, M-19.b, M-19.j). The order is: what you were sent, who owns it, who approved it, then how long it holds. At 320×568 the validity is at y = 572 on a live notice (just off the first screen), 732 with the signed words, and 1185 on a corrected notice. In V1 it is at 141, in V2 at 160. For the person standing at the place, who owns and who approved come before whether it still holds. That leans toward the rubric's failing pattern, "a notice page that opens with who approved it".
- **Alarm red is spent on the notice page without a register mark** (M-19.f, M-19.h). It is defensible under L2 (truth of breakage: a message went out that should not have). But a red banner reading "NEVER IN EFFECT" in front of a frightened recipient is a judgment the founder should see. It is in V3's NOTES and not in its REGISTER. "never in effect" is a builder's label on a safety status.
- **"not known yet" promises a knowing the record does not hold** (`variant-3/pages/M-11.l.html`). `D-ST-unknown` covers a report merged into another, which the page "may never say". The label's "yet" says more than the record does. It fits M-11.c, k and j; it does not fit l.
- **A refusal on the report page is not announced** (M-03.j, M-07.f). The error is tied to the field and visible near it (y = 373). But it is not in a live region and focus stays where it was, so a screen-reader user hears nothing (A-09).
- **Her own words are quoted back on the emergency answer and on "Received"** (`variant-3/pages/M-06.a.html`, e.g. "…someone near it is coughing"; M-04.a, M-05.a, M-06.b–e). They are true, and V-04 marks them. On an emergency page they stand between the numbers and her way back, readable by anyone near her screen.

### Where she is under stress

- **The way back sits below the first screen** (`variant-3/pages/M-04.a.html`). On the one moment the product hands her the link, "Your report's status" is at y = 794 at 320×568 (V1 517, V2 527), behind her quoted words. On the emergency answer it is at 920.
- **Told no, the contest is far down** (`variant-3/pages/M-11.i.html`, `M-11.h.html`). The field is at y = 769, behind the "Not on this page — WITHHELD" list (her words, any date, any step) and the "This link" entry, which repeat on every receipt page. Receipt pages run 1,218–1,775 px tall at 320. For a person who was just told no, it is the longest walk to her right of the three. On M-12.i her contests and their answers come after her report's state, whereas the product's order puts her contest first (`receipt_door.py:359-376`, as the brief gives it). A person returning to see whether anyone answered must read past the state to find out.
- **In-flight states are well held** (M-03.f/g, M-07.b, M-06.d). The buttons are `aria-disabled` with focus on them (engine-checked on M-06.d), and her words are read-only. The "not yet received" banner sits just below the button (y = 740 against the button's 647) and is announced politely.
- **Network fails mid-contest** (`variant-3/pages/M-13.h.html`, V-08). With script, the contest is sent from the page and a lost reply is said in place, with his sentence and her words kept, under the standing line. This is the graft.
- **Session ends mid-act** (`variant-3/pages/M-24.i.html`). Her words are kept in an editable field whose label is drawn as his slot, focus is on the `H-16` heading, then "Sign in again" and the way to report.
- **Uncertainty has its own shape everywhere** (M-03.f/g/h "not yet received" / "not confirmed"; M-06.c; M-11.c/k/l; M-19.g): neither done nor broken. This is the best of the three, apart from the "yet" above.
- **Pseudo-localised standing line** (`variant-3/pages/M-27.a.html`, V-12). The English line is replaced, so a wrong guess about a link holder's language leaves only the digits. The floor tool reports A-13 here.
- One bar: first paint at 4.3–4.5 s, the slowest, because `member.js` shares the bandwidth.

---

## The walks, measured (320×568, register notes and prototype strips hidden, dark theme)

| moment | V1 | V2 | V3 |
|---|---|---|---|
| Standing line ends (web page / API page / notice page) | 214 / 115 / 83 | 234 / 127 / 83 | 210 / 141 / 97 |
| Report field (M-03.d), presses to send | 451 · 1 | 451 · 1 | 477 · 1 |
| Keep-link after "Received" (M-04.a) | 517, no copy | 527, copy (with script) | 794, copy (with script) |
| Emergency answer: numbers (M-06.a) | 278–384, inline 35–158×44 | 282–471, slabs 67×48 and 190×48 | 278–398, inline 33–149×44 |
| Second press while a contest sends (M-07.b) | **live** | blocked (aria-disabled) | blocked (aria-disabled) |
| Retry on the emergency answer (M-06.d), focus | **dropped to body** | kept | kept |
| Report refusal announced (M-03.j, M-07.f) | **no** | yes (focus to the field) | **no** |
| Contest on her receipt when told no (M-11.i) | field 549, open | summary 485, **+1 press**, no `H-07` | field 769, open |
| Lost contest reply (M-07.e) | ink, focus on it | **drawn as her error, `aria-invalid`** | ink, focus on it |
| Follow-up answers (M-20.a) | 474–650 (third below the fold) | 378–538 (all three seen) | 435–599 (third below the fold) |
| Notice validity (M-19.a / M-19.b / M-19.j) | 141 / 141 / 223 | 160 / 500 / 580 | **572 / 732 / 1185** |
| Withdrawn notice's validity line (M-19.f) | "Its recorded expiry was…" | "Its recorded expiry was…" | **"This notice is valid until…"** |
| Sign-in ended mid-act (M-24.i) | words kept (read-only) | **words dropped** | words kept (editable) |
| First paint on one bar (GPRS-like) | 3.6 s | 4.1 s | 4.3–4.5 s |

## Which I would trust with a person in harm's way, and why

**Variant 2.** The person in harm's way meets three things: the standing line, the emergency answer and the notice page. The standing line is equal across all three. On the emergency answer, Variant 2 gives one instruction and two unmistakable targets, with nothing competing inside the card. On the notice page, it leads with whether the notice is over or anomalous and with the words she was sent, and folds the provenance beneath. No sentence there claims more than the record.

Its faults bear on the reporter who contests, and each is a one-line cure inside its own thesis:
- restore `H-07` and R-19 inside the fold;
- draw `S-445-LOST` in its own `.unsure` room without `aria-invalid`;
- keep her words on M-24.i as V1 and V3 do;
- mark the refusal headings for the register.

Variant 1 is the safer letter for the truth, but at the moment of acting it lets a contest go twice and drops focus on an emergency page. Variant 3's account is the most honest about what it cannot say. But it tells a person holding a withdrawn notice that the notice is valid, and it makes her read who approved a notice before learning whether it holds.

## Floor status on this lens

Each variant has one or more Eye-level floor misses that its own tools did not catch. Each is curable in a line:
- **V1:** A-09 at M-03.j and M-07.f.
- **V2:** TR-02 at M-07.e, and TR-03 (R-19 missing) on 36 pages.
- **V3:** TR-01 at M-19.f, and A-09 at M-03.j and M-07.f.

The machine floor is clean in all three: 0 axe violations in 1,912 engine runs. The brief's own floor tool gives FAIL 0, FAIL 0 and FAIL 1 (V3's M-27.a, argued as V-12).

CHECKED IN ONE ENGINE ONLY: Chrome Headless Shell 159.0.8154.6, one process in single-process mode, not how a member's browser runs. WebKit (what an iPhone runs) and Firefox were not checked. No screen reader was run, and touch, 200 per cent text and user text spacing were not applied. The brief's mandated line, "NOT CHECKED IN A REAL BROWSER (contrast, target size, focus visibility and reflow are reasoned from the CSS, not measured)", no longer describes this verdict: contrast, target size, focus visibility and reflow were measured, in Chromium alone.
