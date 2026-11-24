
---

# 2. THE INVENTORY

{{COUNT:screens}} screens and panels, {{COUNT:states}} states. Each screen says who meets it and when, what the record holds that it may show, what it must never show, and each state with the sentence it needs. A screen marked BUILT exists in the product today; PARTLY BUILT exists and is owed more by a ruling or an open issue; NOT BUILT is ruled or filed and has no page yet.

"May claim" and "may not claim" are the truth floor for that state (part 3, TR-01). Where a state's line names a register point (R-nn), the variant marks it in place.

## 2.1 The pages of the web surface

### M-01 · The standing line and the page mark, on every page — BUILT

**Who and when.** Everyone, first, on every page, before anything is known about them. A person in danger reads this and nothing else.
**The record holds.** Nothing about the reader. The two numbers are the campus's.
**Never.** Anything placed before it. A state in which it is absent, including a page that failed to load or to render.

- **M-01.a** · At rest on a page of the web surface. {{P-SAFE-WEB}}; its link {{P-SAFE-WEB-LINK}}; its accessible name {{P-SAFE-WEB-NAME}}; then the page mark {{MARK-PAGE}}. The numbers are links a phone dials (M3). (R-04, R-05, R-14)
- **M-01.b** · At rest on a page the API writes itself (M-11 to M-16, M-20). {{S-SAFE}} as the page's first words; the page mark once. In the product today this sentence is plain text with no link, and names campus safety with no number. (R-14)
- **M-01.c** · She pressed "Is this an emergency?" and the guidance is opening in place. The header's status says, politely: {{P-HELP-OPENING}}.
- **M-01.d** · The guidance did not open in place. {{P-HELP-UNCONFIRMED}}. The link still works as a plain link.
- **M-01.e** · Scripts are off or have not loaded. The link is an ordinary link to the emergency page, and both numbers dial.

### M-02 · The page before any script — BUILT

**Who and when.** A person on one bar, or whose browser runs no script, in the seconds before the report form exists, or for good if it never loads.
**The record holds.** Nothing.

- **M-02.a** · Served, scripts pending or off. Heading {{P-DANGER-H}}; {{D-FB-1}}; {{D-FB-2}}. One mark stands for both sentences today (`web/index.html:35`). May not claim that a report can be made here: it cannot, without script; it gives the Facilities number instead.
- **M-02.b** · The page loaded its script and then failed at its root. Only M-01 remains ({{Q¦web/index.html¦21-22¦an app that mounts and then fails at its React root leaves only the header}}). No words exist for this state beyond the standing line.

### M-03 · The report page: saying what is happening — BUILT

**Who and when.** The person reporting, at the moment she has found something wrong. She may be standing in front of it. She may be frightened and not know whether it is an emergency.
**The record holds.** Before she sends: nothing of hers. One read, the safety posture: `elevate_safety_line` (`packages/spine/api/app.py:1782-1793`). The form has one field, her words (1 to 20,000 characters). The page reports as one constant, `member-demo@example.edu` (`web/src/ReportPage.tsx:16`), self-asserted and unverified.
**Never.** A claim that she is known or signed in. A field that helping does not require ({{Q¦3_Engineering.md¦215-215¦We know only what helping requires}}). A step between her and the numbers.

- **M-03.a** · First paint; the posture is not yet known. The emergency guidance is raised above the form under the heading {{P-DANGER-H}}, with the standing line inside it ({{Q¦web/src/ReportPage.tsx¦74-75¦uncertainty keeps help prominent. Only a successful, explicit false can reduce it to the permanent root safety strip.}}). The form is usable at once.
- **M-03.b** · The posture read answered "not elevated". The raised guidance leaves and M-01 remains, unless she is using it: {{Q¦web/src/ReportPage.tsx¦224-224¦A safe reply must not remove the link someone is using.}}
- **M-03.c** · The posture read failed, or said "elevated". The raised guidance stays. The form stays usable.
- **M-03.d** · The form at rest. {{B-RP-TITLE}}; {{P-RP-ID}}; {{B-RP-LABEL}}; {{B-RP-SEND}}. The button cannot be pressed until there are words (`web/src/ReportPage.tsx:253`), and today nothing says why. (R-16)
- **M-03.e** · Her words reach the limit of 20,000 characters (`web/src/ReportPage.tsx:248`). Today the field stops taking letters and says nothing. BUILDER'S words are needed.
- **M-03.f** · Sending. {{P-RP-PENDING}}; the button reads {{B-RP-SENDING}}; the field is locked. May claim: not yet received. May not claim: saved, sent, or received. "The manual path" names nothing a member can find on the page.
- **M-03.g** · Sending, and the network is slow or gone. Today the page waits with no bound: nothing ends the request but her leaving (`web/src/ReportPage.tsx:104-148`). M-03.f's words stand. BUILDER'S words may say that it is still trying; none may say it failed, or that it arrived.
- **M-03.h** · No reply confirmed her report. {{D-RP-FAILED}}. Her words are still in the form and she may send again. May not claim it was not received: {{Q¦web/src/ReportPage.tsx¦279-279¦A failed reply is not proof the server did not commit.}} Sending again may make a second report, and nothing says so today.
- **M-03.i** · The page was closed or reloaded while sending. Everything on the page is gone, and the report may or may not be saved. Nothing can be shown after the fact; M-03.f said so before.
- **M-03.j** · Her words were refused as they stand (a body the door cannot store: the route answers `Invalid report input.`, `packages/spine/api/app.py:80-81`). Today she is shown M-03.h, which tells her to send the same words again. BUILDER'S error words are needed, tied to the field, with her words kept.

### M-04 · The report page: received — BUILT

**Who and when.** The same person, a second later. This is the one moment the product hands her the way back to her report.
**The record holds.** `disposition: admitted`; `receipt` (her link); `safety_line_elevated`. Also `card_id`, `report_id` and `render_token`, which the page holds and never shows.
**Never.** An id of any kind. Her link written anywhere but in the link itself. Her link kept in storage or a cookie (M6).

- **M-04.a** · Received, with her link. {{P-RP-ADMITTED}}; {{D-RP-KEEP}}; the link {{B-RP-LINK}} to `/r/{receipt}`. Focus moves to this result and it is announced (`web/src/ReportPage.tsx:175-179`, `:257-263`). The contest control (M-07) follows. May claim: received, on the record. May not claim: read, routed, being worked on, or when. (R-09, R-17)
- **M-04.b** · Received, and no link could be given (a campus that is not fictional, or the link could not be made: `packages/spine/api/app.py:844-850`). {{P-RP-ADMITTED}} alone. No contest control. No new sentence: {{Q¦web/src/ReportPage.tsx¦472-473¦Until words are seated, a receiptless reply gets no new prose.}}
- **M-04.c** · Received while the understanding service was down (`safety_line_elevated: true`). The raised guidance of M-03.a stays, with the result (`web/src/ReportPage.tsx:132-135`, `:266`).
- **M-04.d** · She leaves this page without keeping her link. It cannot be shown again: the sentence said so. What she can do then is M-15.a's "make a new report", or, once it exists, her own door (M-24). (R-17)

### M-05 · The report page: received and waiting in line — BUILT

**Who and when.** A reporter during a flood of reports.
**The record holds.** `disposition: queued`. No report id, no card, no receipt.

- **M-05.a** · {{P-RP-QUEUED}}. No link, no contest control. May claim: saved, not lost, will be picked up. May not claim: opened, seen by anyone, or that a reference will appear on this page (issue #445 found that the admitted state shows none either). (R-18)
- **M-05.b** · Queued, and her words named an emergency. The emergency answer, M-06.e. Guidance does not wait for the queue (M4).

### M-06 · The emergency answer on the report page — BUILT

**Who and when.** A person whose words suggested danger. The page replaces the form. The machine decided this by a fixed word rule, before any model read her words. She may be the person in harm's way.
**The record holds.** `emergency_redirect`; the report's disposition; her `receipt`. The page then asks the record to note that this guidance was shown, and holds the reply: `sealed`, `already_sealed` (`packages/spine/api/app.py:479-492`).
**Never.** A claim that the guidance was recorded before the record says so. A claim that anyone is coming, was called, or was told. A wait of any kind before the numbers. The words "you saw" or "you read".

- **M-06.a** · First shown; the record has not yet answered. Heading {{P-DF-H}}, which takes focus (`web/src/ReportPage.tsx:387-394`); {{P-DF-1}}; {{P-DF-KEPT}}; {{P-DF-RULE}}; then her link as in M-04.a. Nothing is said about the record yet. (R-04, R-05)
- **M-06.b** · The record confirmed that this guidance was shown. Adds {{P-DF-STEP}} and {{S-325-23}}, announced politely.
- **M-06.c** · The record could not be confirmed within ten seconds (`web/src/ReportPage.tsx:361`). {{S-325-24}} and the button {{S-325-25}}. Her help does not change. "The numbers above" must be above, in reading order (TR-07).
- **M-06.d** · Trying again. The button cannot be pressed while the attempt runs (`web/src/ReportPage.tsx:482-486`); {{r:S-325-24}} stays.
- **M-06.e** · Her report is waiting in line. {{P-DF-QUEUED}} in place of {{r:P-DF-KEPT}}. Nothing is recorded and nothing says it was ({{Q¦web/src/ReportPage.tsx¦437-438¦Sealing anyway would attest a deflection on a record that does not exist.}}). No link.
- **M-06.f** · No link could be given. The help, and no line about the record (`web/src/ReportPage.tsx:472-476`).
- **M-06.g** · Reached from a contest whose words named an emergency. As M-06.a to M-06.d. Today it says {{r:P-DF-KEPT}} even when the contest is waiting in line, which the code names as owed: {{Q¦web/src/ReportPage.tsx¦190-192¦a queued contest reads "continues on the normal path", not "waiting in line"}}. (R-20)
- **M-06.h** · Scripts off. The web page cannot show this answer without script. M-01 and M-02 are what she has.

### M-07 · The contest control on the report page — BUILT

**Who and when.** A reporter who has just been told her report was received, and already believes something about it is wrong. More often she will meet the same control later, on her receipt page (M-13).
**The record holds.** Her `receipt`, sent in the request and nowhere else. The reply: `words` and `mark` (the product's own sentence), `emergency_redirect`.
**Never.** Her name or any identity: {{Q¦packages/spine/api/app.py¦277-280¦an anchored appeal names nobody}}. The seat that holds it. A promise of when.

- **M-07.a** · Offered under her received report. Label {{D-CT-LABEL}}; button {{D-CT-BUTTON}}. Today one mark stands under the form for both (`web/src/ReportPage.tsx:337`). (R-13, R-19)
- **M-07.b** · Sending. Today the form leaves the page and keyboard focus falls to nothing (issue #604). No words exist for this moment. BUILDER'S words are needed, and focus must rest on something she can see.
- **M-07.c** · Taken, and a named human holds it. {{D-AP-HELD}}. May not name the human. (R-23)
- **M-07.d** · Taken, and no named human holds it. {{D-AP-UNHELD}}. May not claim that anyone holds it, will read it, or will answer.
- **M-07.e** · The reply was lost. {{S-445-LOST}} in place of {{r:P-CT-FAILED-OLD}}. Her words stay in the field, the form stays, and her received report and its link stay as they were.
- **M-07.f** · Her words were refused as they stand. Today she is shown the same words as M-07.e, which are untrue of this state. BUILDER'S error words are needed.
- **M-07.g** · Her words named an emergency. The emergency answer, M-06.g.
- **M-07.h** · After it was taken. The form is not offered again on this page (`web/src/ReportPage.tsx:320-321`). A further contest is made from her receipt page.

### M-08 · The emergency page — BUILT

**Who and when.** A person who pressed "Is this an emergency?", from any page, perhaps with a half-written report behind her.
**The record holds.** Nothing. The page is static and no model is in its path.

- **M-08.a** · Heading {{P-DANGER-H}}; {{P-EH-1}}; {{P-EH-2}}; the way back {{P-EH-BACK}}. (R-44)
- **M-08.b** · She came here with words typed in the report form. They may be gone when she returns; M-01.c said so before she left.

### M-09 · A page that is not there, and a page that failed — BUILT

**Who and when.** A person who followed a broken or mistyped link, or whose page broke. Possibly from a text, on a phone, expecting a notice.

- **M-09.a** · The path does not exist. Heading {{B-STR-404}}; {{P-STR-BODY}}; link {{B-STR-LINK}}. M-01 stands above.
- **M-09.b** · The page failed to render. Heading {{B-STR-500}}; the same {{r:P-STR-BODY}}, which is untrue here (issue #445: the page asked for may well exist); {{r:B-STR-LINK}}.
- **M-09.c** · A malformed notice link (`/n/`, `/n/a/b`) lands here on purpose, so that a frightened person gets the numbers and not a machine's error (`packages/spine/api/app.py:1877-1885`). As M-09.a.

### M-10 · A machine's answer that reaches a person — NOT BUILT

**Who and when.** A person whose request the web framework answered in its own words. Issue #445 lists them. Each arrives as raw text or JSON with no safety line.

- **M-10.a** · `Not Found`, for a path under the machine prefixes, and for every refused notice or follow-up link (M-19.k, M-20.g). (R-46)
- **M-10.b** · `Method Not Allowed`. (R-46)
- **M-10.c** · `Internal Server Error`. This is also what the notice page, the follow-up question and the opt-out answer today when the database cannot be reached: only the receipt door has a page for that (M-15.b). (R-46)
- **M-10.d** · A list ending `Invalid input.`, for a notice link whose token is not a well-formed id (`packages/spine/api/app.py:86-89`). (R-46)
