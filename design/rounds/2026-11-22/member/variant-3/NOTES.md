# NOTES — variant 3, "Her copy of the record"

Member-page round (#507), thesis C of the brief. Open `index.html` (the board) or `states.html` (every state, one list). Every page is `pages/<state id>.html`, whole from disk with no network and no script. Built by `build/build.mjs` from the brief's own word register, so no sentence of his was retyped by hand.

## The thesis in five lines

1. A member's page is her own view of the record of her matter, not a message about it.
2. Every page is an account: entries in stored order, each complete, each carrying its own state in its own words.
3. What is not known is an entry that says so; what is withheld is an entry that says it is withheld.
4. An answer stands beside what it answers, as the sealed correction stands beside its original.
5. Help comes before the account on every page, and the account draws nothing the record does not hold.

## What I chose at each fork, and why

- **The account is the sealed ledger, with order in place of time.** The ledger entry (`DESIGN.md:488-494`) has a time column. Her receipt reads no time (R-22), so the column holds the entry's name ("Your report", "Your first contest") in the human face and a mono provenance line under it ("where it stands as this page opened", "answered", "not answered", "withheld"). At 600 px and up it is two columns; on a phone the label sits above the entry. Every entry heading is a real heading, so a screen reader's heading list reads as the account itself: Your report, Your first contest (answered), Your second contest (not answered), Not on this page, This link.
- **Her receipt page draws only what its read holds.** The door reads one state, the place, the owner role and (after #624) her contests. So the account is: her report, where it stands now; each contest in stored order; then a withheld entry, "Not on this page": her own words, any date or time, any step before where it stands now. That last entry is the thesis's honesty about itself. It is marked V-01 (no history read) and V-02 (the reason her words are withheld is his to word).
- **An answered contest shows the answer beside the contest, never "held" after it was answered** (R-21). The answer sits in a struct-wash block labelled "The answer", one paragraph, one sentence mark, as the product composes it.
- **Uncertainty has its own form.** Not routed, opened again, back with the campus, "this page cannot say", not yet received, not confirmed: each is drawn in the evidence entry's presumed form (the sentence leans; the label says "not known yet" or "not confirmed" in the warn ink). Neither success nor failure. That is a sealed piece used for a second meaning, so it is marked V-03.
- **The report page becomes the first page of her account.** After sending, the form gives way to "Your report": what you sent (P-RP-ADMITTED and her own words, quoted back), your way back (her link, D-RP-KEEP, and a copy control that collects nothing). A contest she files there appends a third entry; focus moves to it. Her own words shown back is marked V-04: nothing new is collected, but a shared screen is his to weigh.
- **Help first, the account after, on every page.** The standing line is first and is the first Tab stop on all 158 states (check.log). On the emergency answer the band with the numbers comes before anything of the record; the guidance's own record ("This guidance was recorded.") arrives later as an entry in a polite live region, never before the record says so (M-06.a shows no line about the record at all).
- **The notice page is her copy of what she was told.** What you were sent (the signed words in a well, or "not published here yet"), who owns it, who approved it, how long it holds, this opening. A correction leads with what is true now; the original stands beneath under his mark (H-12), never removed. An ended notice keeps its record and says it ended; withdrawn, rejected and no-approval are drawn as breakage (alarm wash, words in ink) because a message went out that should not have; "status not known" takes the uncertainty form. Owner and approver are slots for a published name, never a handle (R-33). P-NP-911 moves from last to first (R-14, R-34).
- **One refusal stays one.** A dead notice link, a dead follow-up link, a refused Yes and a malformed token share one page, byte for byte (H-08 as its heading, the machine's words beneath in mono). The opt-out's one refusal is one page for a used link and a second press.
- **Her own door and record** are drawn from ruling 325's 22 seated rows, each in the place its row names: the code field accepts paste, says it is a one-time code, opens the numeric keypad; her contact is kept in the field on the second page so row 6 stays true (R-40). Her record is the same account grammar: entry headings are his seated kind labels ("A notice sent to you", "A need you told us about") in the human face; where no label is seated (a report she made) the heading is his placeholder.
- **The safety voice everywhere it speaks**: warn wash and a hairline, no box, no red, no size (R-04). Numbers in mono, on a ladder rung, with about 44 px of tap height made by space (R-05, R-12). "campus safety" in his seated S-SAFE is made a link to 555-0199 without changing a word (R-14).
- **Acts are plain presses on the sealed fill**, no hold and no second line (R-06). Three ride-back answers are three equal fills so the page leans on none. The send button is never disabled: pressed empty, the page says so in words tied to the field and keeps her place (with script), or the browser does (without).
- **Focus is moved and kept deliberately**: to the result after a report, to the new entry after a contest, to the heading of the emergency answer, to the code field when the code was wrong, and kept on a locked "Sending…" button while a contest sends (the cure #604 asks for).
- **Language**: room, not a mechanism (R-45). M-27.a is M-11.d pseudo-localised at 140 per cent, nothing clipping at 320; M-27.d is the same page with `dir="rtl"` on its root and no second sheet; numbers keep `dir="ltr"`.

## What I would not do

- Draw a progress line, a timeline of steps, a tick, or teal on her page. The record does not hold steps, her page offers no way to verify a seal (R-09), and a filled step would be a claim.
- Put a date on her receipt, or "when" on anything the record does not date (R-22).
- Show a status before the status is known: no skeleton, no spinner, no loading account (TR-10, M-11.m).
- Write any sentence of his: every one of the 31 kinds stands as its bracketed placeholder; slots like the leaf phrase, the published name, a named human's typed line and the third answer of the affected-sample question are drawn as slots.
- Split his seated answer line for the affected-sample question into three buttons (V-10).
- Draw a second refusal where the product draws one, or let a page's shape differ by cause.
- Name the human who holds a contest, or put a handle, an id or a typed reason anywhere.
- Load a font, an image or anything from another host. Keep anything in storage.

## What cannot be built on the present product without new behaviour

| state(s) | what is missing |
|---|---|
| M-12.i, every contest as its own entry, in stored order | the receipt's read of all contests (#624; today `appeal.py` reads the newest, `ORDER BY a.created_at DESC LIMIT 1`) |
| M-12.h | the answers to a contested handling and their sentences (#627, #635) |
| M-12.j, M-12.k | the clock (#634); a published seat name (#548, #536) |
| M-13.c, M-07.f, M-03.j | a reply that tells a refused body from a lost one (today `app.py:744-746` returns the page unchanged; the report page shows its lost-reply words) |
| M-13.d, M-26.d | a reply that says her second contest folded (H-05); today silence |
| M-13.g | a page between send and show (post, then redirect) |
| M-13.h | a script on a page the API writes, to send the contest and say a lost reply in place (V-08) |
| M-07.b | focus kept on the form while it sends (#604) |
| M-03.g | a client timer that knows the send is slow |
| M-04.a "Copy this link" | nothing on the server; a small client script |
| M-10.*, M-19.k, M-20.g, M-23.c | pages for the framework's raw answers and the JSON refusals (#445, R-35, R-46) |
| M-15.c | the throttle at the receipt door (#630, framed) |
| M-17.* | a receipt for a texted report and her reply's way back (#637) |
| M-18.* | a reference for a queued report (#485) |
| M-19.b, M-19.j | the notice's own words on the page, the correction (ruling 216) |
| M-19 owner and approver | published names and formatted dates in place of `owner_ref`, `approver_ref` (R-33) |
| M-21.* | the question to people beyond the reporter (`ride_back.askable` refuses `people_beyond_the_reporter`) |
| M-22.* | the web reporter's follow-up by email (ruling 207) |
| M-24.*, M-25.*, M-26.b-g | `member_code.py`, `member_record.py` (#504, #559), the record's fields (#496), the question's screen (#631) |
| M-27.* | her language on the record and reviewed variants (#522, #535) |
| M-28.* | the route to a named human (#528) |

Everything else is drawn from what its route serves today. The thesis's own idea needs no new read on her receipt page beyond #624: it draws one state and says plainly that it shows no history.

## Its weaknesses, honestly

- **The newest thing is not always at the top.** Contests run in stored order, so an answer to her first contest sits above a later one, and on a phone a third contest is a scroll away. The entry headings carry the state ("answered", "not answered") so the heading list shows it, but a sighted reader returning for "what changed?" must still look down the account. Thesis B would put it first.
- **More to take in than an answer.** For a frightened person, an account with labels, a withheld entry and a link section is more page than "here is what happened". The first entry is the answer, set larger, but it is not alone.
- **It repeats what it cannot say.** "Not on this page" stands on every receipt page. It is true and calm, and it may read as an institution listing its limits at someone who asked a simple question.
- **The presumed form for "not known" is a borrowed piece** (V-03), and a lean is easy to miss; the words carry it, but the founder may want a form of its own.
- **Her own words shown back** on the report page (V-04) and her answer shown back on the ride-back thanks (V-09) are true and are her copy, but they are things a shoulder-surfer can read.
- **Register notes are many.** In place, in mono, they are loud on a phone. `?clean` hides them (with script); without script they stay.
- **The thesis has the most ways to say more than the record does.** I drew no entry for a step the record does not hold, but a builder extending this grammar will be tempted to; the withheld entry is the guard and it is only words.
- **Not seen in WebKit, not heard in a screen reader.** The keyboard and the accessibility tree were exercised in one Chromium process; VoiceOver on an iPhone, the most likely member, was not.

## The keyboard path of each act, from the markup (and walked in the engine: check.log, part 3)

Every page: Tab 1 is 911 in the standing line, Tab 2 is Campus Safety's number (web pages) or "campus safety" (pages the API writes), Tab 3 on web pages is "Is this an emergency?". The last stop is always the route to a named human (H-29), then the prototype's own band. No tabindex above 0; no element is focusable that is not a link, button or field, except result regions given `tabindex="-1"` so focus can be placed on them.

- **Report (M-03.d → M-03.f)**: 911 · 555-0199 · Is this an emergency? · the field "What is happening, and where?" · Send report (Enter) · the standing question's link · the route. Empty and Enter: focus returns to the field, its error read with it, nothing sent.
- **Received (M-04.a)**: focus lands on "Your report"; Tab: Your report's status · Copy this link · the contest field · Say this is wrong.
- **Contest from the report page (M-04.a → M-07.b → M-07.c)**: field, type, Tab to Say this is wrong, Enter; focus stays on "Sending…" while it sends; on the reply focus lands on the new entry "Your contest".
- **Emergency answer (M-06.a)**: focus lands on its heading; Tab: the three numbers in the band, her link, Copy, the route. On M-06.c the retry "Try recording this guidance again" (Enter) keeps focus on itself while it runs (M-06.d).
- **Emergency page (M-08.a)**: the numbers, then "Back to reporting a non-emergency campus issue".
- **Contest from her receipt (M-13.a → M-13.b)**: 911 · campus safety · the contest field · Say this is wrong (Enter); on the new page focus lands on her new entry.
- **Follow-up question (M-20.a)**: 911 · campus safety · Yes · No · I can't tell from here (Enter or Space); on the thanks page focus lands on "Thank you. That is recorded against your report."
- **Opt-out (M-23.a → M-23.b)**: 911 · Stop routine email (Enter); focus lands on "Routine email stopped".
- **Code door (M-24.a → b → f → M-25.a → M-24.h)**: the contact field, Enter · focus on "Check your phone or email"; Tab: contact (filled) · the code · Sign in (Enter) · focus on "You are signed in"; Tab: See your record · Sign out. Wrong code (M-24.d): focus on the code field, its placeholder error tied to it; Tab: Sign in · Send a code.
- **Her record (M-25.a)**: Sign out, then the route; the follow-up question entry (M-25.g) adds its three answers.
- **Standing question (M-26.a → M-24.a; M-26.b → M-26.c)**: the link on the report page leads to her door; the form: what happened · where · when · the button; on the reply focus lands on the entry "Your question".
- **A link that opens nothing (M-15.a)**: "make a new report" inside the sentence is the way to report.

## What was checked, and what this does not show

- `check/check.mjs` (output `check.log`): jsdom + axe-core 4.12.1 over all 158 states, the board and the list, scripts off: 0 violations. Chrome Headless Shell 159 in one process over the same 160 pages, dark at 1280/640/320 and light at 1280/320, axe inside the engine with contrast: 800 runs, 0 violations; the only undecided nodes are the sealed gradient fill (both ends ≥ 14.7:1 in the ledger). No sideways scroll at any width; every focus stop on every state at 320 px shows the 2 px ink ring and is not covered; no control under 24 × 24 outside a sentence; 21 acts walked by keyboard alone, all landing where they should with focus where it should be. Screenshots: `shots/<state>.<theme>.<width>.png`.
- The brief's floor tool (`CHECK.txt`): 158 of 158 drawn, 1 FAIL (M-27.a, A-13: the tool cannot read a pseudo-localised safety line; V-12), every contrast ledger line passing.
- **Not shown**: one headless process is not how a member's browser runs; WebKit (what an iPhone runs) was not checked; no screen reader was run; 200 per cent text and user text spacing were not measured; nothing was checked on a real phone or a slow network.
