
## 2.2 The page her receipt link opens

The API writes these pages itself (`packages/spine/api/receipt_door.py`). Its own note on the page it writes today: {{Q¦packages/spine/api/receipt_door.py¦324-324¦THE PAGE (D-3's server shape; the member design round replaces it)}}. This round is that replacement.

### M-11 · Her receipt page: what became of her report — BUILT

**Who and when.** The reporter, returning: an hour later or a month later, on any device, wanting one answer, "what happened?". Or whoever holds her link. After M-17 is built, a texted reporter too, arriving on a phone with no earlier page behind her.
**The record holds.** One read: `Status(key, card_id, place, role, contest)` (`packages/spine/api/receipt_door.py:258-264`). `key` is derived from the card's `base` and `resolve` (`:187-204`), with `returned` when a not-campus verdict was the error. `place` is a label that passed the nameable gate and the person-data register, or nothing. `role` is the label of the owner when the owner is a seat, a team or a unit, never a person (`:205-207`), or nothing. `card_id` is never rendered. No time of any kind is read.
**Never.** Everything in M10. Any other report: {{Q¦packages/spine/api/receipt_door.py¦195-195¦never "joined with another"}}. A seat's name or handle. Her own words. A time or date, today (R-22).
**The order today** (`packages/spine/api/receipt_door.py:359-376`): the safety sentence; the title; her contest, first; the sentence for the state; `D-11` while the report is still open; `D-12`; the contest form; the page mark. The title is the same in every state: {{B-RC-TITLE}}.

- **M-11.a** · Received, and the place can be named. {{S-ST-received}}; {{D-11}}; {{D-12}}. May not claim that anyone has read it.
- **M-11.b** · Received, and no place can lawfully be named. {{D-ST-received}}; {{r:D-11}}; {{r:D-12}}.
- **M-11.c** · The campus has not decided who will handle it. {{D-ST-unrouted}}; {{r:D-11}}; {{r:D-12}}. Uncertainty is said as uncertainty (TR-02).
- **M-11.d** · Given to an owner; place and owner role both nameable. {{S-ST-routed}}; {{r:D-11}}; {{r:D-12}}. The role is a seat, a team or a unit: never a person's name.
- **M-11.e** · Given to an owner; the place or the role cannot be named. {{D-ST-routed}}; {{r:D-11}}; {{r:D-12}}.
- **M-11.f** · The work is recorded as done. {{S-ST-done}}, or with no place {{D-ST-done}}; {{r:D-12}}. May claim: recorded as done. May not claim: fixed, checked, or confirmed. A report whose fix was verified but whose case is not yet closed still reads this ({{Q¦packages/spine/api/receipt_door.py¦202-202¦D-6: done until proof}}).
- **M-11.g** · Closed, and the fix held. {{S-ST-closed_verified}}, or with no place {{D-ST-closed_verified}}; {{r:D-12}}.
- **M-11.h** · Closed, and nobody confirmed the fix. {{S-ST-closed_unverified}}, or with no place {{D-ST-closed_unverified}}; {{r:D-12}}.
- **M-11.i** · Not something the campus can act on. {{S-ST-not_campus}} then {{D-ST-not_campus}}; {{r:D-12}}. The draft tells her to report again; the second sentence he seated for this moment, {{S-ST-not_campus-2}}, is withheld by the code though the page now ends with the contest form. (R-13)
- **M-11.j** · The campus turned it away, that was the error, and it is back with the campus. {{P-RC-REENTERED}}; {{r:D-12}}.
- **M-11.k** · Opened again. {{D-ST-reopened}}; {{r:D-11}}; {{r:D-12}}.
- **M-11.l** · The page cannot say where the report is. {{D-ST-unknown}}; {{r:D-12}}. This covers a report merged into another, and it may never say so.
- **M-11.m** · Slow or one bar. The page arrives whole or not at all, and the safety sentence is its first bytes. There is no loading state to draw, and a variant adds none that shows a status before the status is known (TR-10).

### M-12 · Her receipt page: her contests, each with its true state — PARTLY BUILT

**Who and when.** A reporter who said "this is wrong", returning to see whether anyone answered. Issue #624: today her page reads one contest, the newest, so the answer to an earlier one never reaches her.
**The record holds.** Today, one sentence built from the newest contest (`packages/spine/appeal.py:721-763`). After #624, for each contest on her report, in their stored order: whether a named human holds it (never who), the outcome if answered, and for a record-expired outcome the name of the policy.
**Never.** The seat's handle. The seat's typed reason (M9). Who else contested. Another person's contest. An escalation or a page to on-call. A date of the record, for a record-expired answer ({{Q¦packages/spine/appeal.py¦251-251¦cited by POLICY, never by the record's own dates}}).

The product composes one contest's words into one paragraph under one mark (`packages/spine/api/receipt_door.py:370-371`, `packages/spine/appeal.py:755-763`). A variant shows one sentence mark for the whole of one entry's words, not one beside each piece.

- **M-12.a** · No contest. Nothing is shown, and nothing is put in its place.
- **M-12.b** · One contest, held by a named human. {{D-AP-HELD}}. (R-23)
- **M-12.c** · One contest that no named human holds. {{D-AP-UNHELD}}. May not claim anyone holds it or will answer.
- **M-12.d** · Answered: she was covered. {{D-AP-ANSWERED}} with {{D-AP-OUT-covered}}; then {{D-AP-WHY-covered}}.
- **M-12.e** · Answered: she should have been covered. {{r:D-AP-ANSWERED}} with {{D-AP-OUT-should_have_been}}; then {{D-AP-WHY-should_have_been}}. "A correction follows" is a promise the page makes on the product's behalf.
- **M-12.f** · Answered: she was correctly not covered. {{r:D-AP-ANSWERED}} with {{D-AP-OUT-correctly_not_covered}}; then {{D-AP-WHY-correctly_not_covered}}.
- **M-12.g** · Answered: the record has expired. {{r:D-AP-ANSWERED}} with {{D-AP-OUT-record_expired}}; then {{D-AP-WHY-record_expired}}. `{policy}` is the policy's name. No date.
- **M-12.h** · Answered, where what she contested was how her report was handled. Three of the four why-sentences speak of a notice, and none of that is in her record. {{his:H-04¦what she is told for each answer a seat may give when she contested how her report was handled; the answers themselves are his to name}} (R-24)
- **M-12.i** · Two or more contests on one receipt: a calm one and a later alarm, an alarm in other words, or a new contest after an answer. Each is its own entry with its own state; none is hidden, merged, or shown as held after it was answered; by keyboard and by screen reader they are met in their stored order. A label that only tells entries apart is BUILDER'S. (R-21, R-22)
- **M-12.j** · A contest that has waited past its clock (issue #634, not built). {{his?:H-03¦what she is told when her contest has waited past its clock}} May not show the escalation, a page, or a handle. (R-25)
- **M-12.k** · The seat that holds her contest, by its published name (issue #548, not built; no published name exists). {{his:H-06¦how her page names the seat that holds her contest, by its published name and never its handle}} (R-23)

### M-13 · Her receipt page: saying "this is wrong" — BUILT

**Who and when.** A reporter who disagrees with what her page says, at the moment she reads it. Possibly angry, possibly frightened. Her link is her proof; nobody asks who she is.
**The record holds.** One field, `why` (up to 20,000 characters), posted to the page's own address so that her receipt is never written into the page (`packages/spine/api/receipt_door.py:348-356`). The answer is a whole page.
**Never.** A field for her name or contact. Her receipt in the page's body. A contest of anything but this one report.

- **M-13.a** · Offered, last on her page, after `D-12` has said what the link can do. Label {{D-CT-LABEL}}; button {{D-CT-BUTTON}}. (R-13, R-19)
- **M-13.b** · Taken. Her page again, her contest leading (M-12.b or M-12.c).
- **M-13.c** · Her words were refused as they stand (empty, invisible, or not storable). Today her page comes back unchanged with nothing said and nothing kept (`packages/spine/api/app.py:744-746`). BUILDER'S error words are needed, tied to the field, with her words kept.
- **M-13.d** · She contests again, in calm words, inside 24 hours, while her first contest is unanswered. Nothing new is written and her new words are not kept ({{Q¦packages/spine/appeal.py¦73-76¦the SAME IDENTITY collapses into her open, unanswered appeal, and a later submission's words are not kept}}). Today the page looks exactly as in M-13.b. {{his:H-05¦what she is told when she contests again while her earlier contest is still open, and her new words are not kept}} (R-26)
- **M-13.e** · Her words named an emergency. The emergency answer, M-14.
- **M-13.f** · The database could not answer. {{B-RC-UNAVAILABLE}}. She cannot tell whether her contest was taken. The sentence he seated for this moment on the other page is {{r:S-445-LOST}}. (R-27)
- **M-13.g** · She reloads, or goes back, after sending. The page she holds is the answer to her sending, so her browser offers to send again. (R-28)
- **M-13.h** · The network failed on the way. She sees her browser's own error page and nothing of the product's: no safety line, no way to report. (R-27)

### M-14 · The emergency answer to a contest, at her receipt's address — BUILT

**Who and when.** A reporter whose contest named danger. The page she gets is not her status page.
**The record holds.** Whether her contest was taken or waits in line. The record notes that this page was sent, never that she saw it (M5).

- **M-14.a** · Her contest was taken. {{S-SAFE}}; heading {{D-DF-HEADING}}; {{D-DF-1}}; {{D-DF-2}}; {{D-DF-RECEIVED}}. In the product today the numbers are plain text here; M3 asks for links. (R-28)
- **M-14.b** · Her contest waits in line. As M-14.a with {{D-DF-QUEUED}} in place of {{r:D-DF-RECEIVED}}. Nothing is recorded as sent.

### M-15 · The receipt door's refusals — PARTLY BUILT

**Who and when.** A person whose link opens nothing: she copied half of it, it was never valid, or the campus has since changed the key that signed it. Or a person probing. The page cannot know which, and must not say.

- **M-15.a** · The link opens nothing here. {{r:S-SAFE}}; {{r:B-RC-TITLE}}; {{B-RC-REFUSED}}. One page for every cause (M13). It keeps the safety sentence and the way to report. (R-30)
- **M-15.b** · The page cannot be shown right now. {{r:S-SAFE}}; {{r:B-RC-TITLE}}; {{r:B-RC-UNAVAILABLE}}.
- **M-15.c** · The link has been opened too often and must wait (issue #630, not built and not decided). {{his:H-02¦what she is told when her link has been opened too many times and she must wait}} The page keeps the safety line and the way to report, delays neither, and takes nothing from her right to be answered by a named human (M19). (R-29)

### M-16 · The page of a question that names no report — BUILT

**Who and when.** A person who asked "was I covered, and why not?" (M-26) and kept the link she was given. The same door serves it (`packages/spine/api/app.py:622-646`).
**The record holds.** One sentence: held or not, and the outcome if answered.
**Never.** A form: {{Q¦packages/spine/api/receipt_door.py¦47-47¦An appeal's own page has no form and keeps D12's first words.}} Anything of M-12's "never".

- **M-16.a** · Asked; a named human holds it. {{r:D-AP-HELD}}; {{D-12A}}.
- **M-16.b** · Asked; no named human holds it. {{r:D-AP-UNHELD}}; {{r:D-12A}}.
- **M-16.c** · Answered: covered. As M-12.d; {{r:D-12A}}.
- **M-16.d** · Answered: should have been covered. As M-12.e; {{r:D-12A}}.
- **M-16.e** · Answered: correctly not covered. As M-12.f; {{r:D-12A}}.
- **M-16.f** · Answered: the record has expired. As M-12.g; {{r:D-12A}}.

### M-17 · A texted reporter's way back — NOT BUILT

**Who and when.** A person who reported by text. Issue #637: today she is told her report was received and nothing else, ever. When built, the reply carries her way back, and she opens it from the text thread, on the phone she reported with. Whoever holds the phone holds the way back.
**The record holds.** What M-11 holds. Her number opens nothing by itself (ruling 145).
**Never.** A reply to a stranger's number shaped differently from a reply to a member's. A link that opens nothing.

- **M-17.a** · The reply to an admitted text (a text, not a page; shown as plain quoted text beside the page it opens). Today: {{P-SMS-RECEIVED}} and {{P-SMS-SAFETY}}. Added: {{his:H-01¦the sentence in the reply to her text that tells her how to return to her report}} (R-31)
- **M-17.b** · She opens her link on her phone. M-11, at 320 CSS pixels, with nothing before it: the page must make sense to someone who never saw M-04.
- **M-17.c** · Her text waited in line. {{P-SMS-QUEUED}}. No link is given until one opens something.
- **M-17.d** · Her text named an emergency. {{P-SMS-REDIRECT}} leads the reply, and nothing is placed before it.
- **M-17.e** · Her phone cannot open a link. Whether she is owed the contest by text alone is reserved to the founder. Nothing is drawn that says she has it. (R-31)

### M-18 · A queued report's reference — NOT BUILT

**Who and when.** A reporter whose report waited in line (M-05), who today holds nothing. Issue #485 gives her a reference that still resolves once her report is opened.

- **M-18.a** · What she is given on M-05. {{his:H-27¦what a reporter whose report waits in line is told she holds, and what its page says before her report is opened}} (R-18)
- **M-18.b** · The page her reference opens before her report is opened. {{r:S-SAFE}}; the same `H-27`; the way to report. May not use `S-ST-received` unless the record then holds what it says.
- **M-18.c** · After her report is opened. M-11.
