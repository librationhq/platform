
## 2.3 The pages a link in a message opens

### M-19 · The notice page — PARTLY BUILT

**Who and when.** The person in harm's way: a recipient of a campus notice, opening the link at the end of a text or an email whose words are one of the seven ratified bodies (`S-NT-…` in part 1.6.1). Each ordinary body tells her: `Open the link in this message for what is known.` Each correction body: `Open the link in this message for what changed.` She may be at the place named, deciding what to do. Or anyone the message was forwarded to. {{Q¦packages/spine/api/app.py¦1284-1285¦THE NOTICE PAGE — the honest end of an SMS, and the ONLY place a recipient meets what a named human approved.}}
**The record holds.** `owner_ref`, `expiry`, `state`, `approver_ref`, `approved_at`, and whether this opening was counted (`packages/spine/api/app.py:1357-1367`, `:1436-1438`). The notice's own words are in the record (the signed body, with the named human's typed line) and are not read by this page today.
**Never.** Any other person (M11). Who else received it, or how many. Her own number or address. `delivery_id`, `card_id`. A handle (M12): today the page prints `owner_ref` and `approver_ref` raw (R-33). The words "read", "delivered" or "seen". A validity that outlives the notice.
**The order today** (`packages/spine/api/app.py:1590-1631`): heading; a banner if the notice is over; owner; approval; validity; the sentence that the content is absent; the sentence about the count; and last, the emergency sentence. No page mark. Its own note: {{Q¦packages/spine/api/app.py¦1547-1549¦The DESIGNED page is the founder's design loop}}.

- **M-19.a** · Live. Heading {{B-NP-TITLE}}; {{P-NP-OWNER}}; {{P-NP-APPROVED}}; {{P-NP-IS-VALID}}; {{P-NP-NOCONTENT}}; then {{P-NP-COUNTED}} or {{P-NP-NOTCOUNTED}}, each followed by {{P-NP-DEVICE}}; last {{P-NP-911}}. (R-14, R-15, R-33, R-34)
- **M-19.b** · Live, with the notice's own words on the page (ruled, not built). The signed body as she received it, for example {{S-NT-ordinary.urgent}}, with `{instruction}` filled by a named human's line or empty. What else "what is known" holds is not established. (R-32)
- **M-19.c** · Ended by a human. {{P-NP-OVER-resolved}} then {{P-NP-KEPT}}; validity as {{P-NP-WAS-RECORDED}}; {{r:P-NP-NOTCOUNTED}}. {{Q¦packages/spine/api/app.py¦1333-1335¦AN EXPIRED NOTICE STILL RENDERS, saying so with its date — a notice that silently vanishes is a rewrite of what the institution told someone}}
- **M-19.d** · Ended: its state is expired. {{P-NP-OVER-expired}} then {{r:P-NP-KEPT}}; {{r:P-NP-WAS-RECORDED}}.
- **M-19.e** · Its clock ran out while its state still read live. {{P-NP-CLOCK}} then {{r:P-NP-KEPT}}; validity as {{P-NP-WAS-VALID}}. The two endings are different facts and the page says which.
- **M-19.f** · Withdrawn, or never approved: an anomaly, because she is holding the message. {{P-NP-OVER-withdrawn}} or {{P-NP-OVER-rejected}}; then {{r:P-NP-KEPT}}.
- **M-19.g** · A state the page does not know. {{P-NP-UNKNOWN}}, and no sentence that implies an ending ({{Q¦packages/spine/api/app.py¦942-942¦NEITHER DEFAULT IS SAFE, WHICH IS WHY THERE ARE THREE OUTCOMES.}}). No validity is claimed.
- **M-19.h** · No approval is on record. {{P-NP-NOAPPROVAL}} in place of the approval line.
- **M-19.i** · No expiry is on record. {{P-NP-NOEXPIRY}} in place of the validity line.
- **M-19.j** · The notice was corrected (ruling 216; not built). {{Q¦PRODUCT_RULINGS.md¦1126-1126¦The page leads with what is true now and says this notice was corrected; once the people it harmed have been told first (your covenant's order), the original words are shown beneath, marked as withdrawn, so the record of what she was told does not vanish.}} {{his:H-11¦that this notice was corrected}} and {{his:H-12¦the mark on the withdrawn original's words}} Until every harmed person has been told or has a human going to them, the page shows the correction alone. (R-32)
- **M-19.k** · The link opens nothing. Today she receives raw JSON holding {{P-NF-JSON}}, with no safety line. {{his:H-08¦what a person is told when a notice link or a follow-up link opens nothing: one sentence for every cause}} One page for every cause (M13). (R-35)

### M-20 · The follow-up question: "did the fix hold?" — BUILT

**Who and when.** A reporter who texted, at a number the intake matched to a member, after the work was recorded as done and a named operator approved asking her. She arrives from the text {{r:S-RB-SMS}}, on her phone, some time within 72 hours, and may be standing at the place. The page asks one question.
**The record holds.** The ask's `leaf` (which of twelve questions), the place label, and then her answer (`packages/spine/ride_back.py:148-150`, `:827-837`). The window's end is in the record and the page does not say it.
**Never.** Her number. The approver. An id. The token anywhere but in the three answers' targets. A claim about who held the link ({{Q¦packages/spine/ride_back.py¦863-865¦it does not claim who held the link}}).
**The page today**: the safety sentence; the lead; the question as the legend of a group of three buttons; the page mark. Its title is the question. It has no heading.

- **M-20.a** · The question. {{r:S-SAFE}}; {{S-RB-LEAD}}; one of the twelve questions, for example {{S-RB-Q-access.entrance}} (the others: {{r:S-RB-Q-access.wayfinding}}, {{r:S-RB-Q-utility.lighting}}, {{r:S-RB-Q-utility.hot_water}}, {{r:S-RB-Q-condition.water_intrusion}}, {{r:S-RB-Q-condition.surface_obstruction}}, {{r:S-RB-Q-condition.environmental}}, {{r:S-RB-Q-condition.pest}}, {{r:S-RB-Q-service.custodial}}, {{r:S-RB-Q-service.waste}}, {{r:S-RB-Q-service.grounds}}, {{r:S-RB-Q-service.food_operations}}); the three answers, in this order: {{S-RB-A-YES}}, {{S-RB-A-NO}}, {{S-RB-A-UNSURE}}. Yes always means the fix held.
- **M-20.b** · She answered Yes. {{S-RB-THANKS}}. Her answer closes the question; the link is then spent.
- **M-20.c** · She answered No. {{r:S-RB-THANKS}}. The work reopens (ruling 134) and the page does not say so. {{his?:H-10¦what she is told after a No (that the work is opened again), after a second No (that a named human now holds it), and after "I can't tell from here" (that she may still answer, and until when)}} (R-37)
- **M-20.d** · She answered No a second time, after a second fix. {{r:S-RB-THANKS}}; {{Q¦PRODUCT_RULINGS.md¦586-586¦After a second No the card escalates to a named human}}. The same `H-10`. (R-37)
- **M-20.e** · She answered "I can't tell from here". {{r:S-RB-THANKS}}. Nothing is sealed and the question stays open until its window ends ({{Q¦exchange/SEATED_SENTENCES_2026-09-24.md¦17-17¦seals nothing and leaves the window running}}); she may come back and answer. The same `H-10`. May not claim more than "recorded against your report". (R-37)
- **M-20.f** · A Yes cannot be taken now (the case is held back while people are still owed a notice, or danger was named). The page still offers three answers and answers her Yes as it answers a dead link: {{Q¦packages/spine/ride_back.py¦855-859¦It is left so because the alternative is a page whose buttons differ by state: a surface for the founder's member design round (ruling 147), not this unit.}} A page whose answers differ by state tells a link's holder about the case. (R-36)
- **M-20.g** · The link opens nothing: it was answered, its 72 hours ended, it was never valid, or no place can lawfully be named. Raw JSON today ({{r:P-NF-JSON}}). The same `H-08` as M-19.k, and the same one page (M13). (R-35)
- **M-20.h** · Before she answers. Nothing on the page says that her answer will be recorded against her report, or what a No sets in motion. {{his?:H-09¦what she is told, before she answers, about what her answer does}} (R-37)
- **M-20.i** · Her phone or her carrier fetched the link before she did. Nothing changed: the page reads and writes nothing until an answer is pressed (M14).

### M-21 · The same question, to people beyond the reporter — NOT BUILT

**Who and when.** A person affected by a problem who did not report it, asked whether the fix holds from where she is. Seated on 24 September 2026 (the sheet's section 2); no code asks it yet.

- **M-21.a** · The question. {{r:S-SAFE}}; {{S-AS-LEAD}}.
- **M-21.b** · Its answers: {{S-AS-ANSWERS}} The third answer differs from M-20's. The exact bytes of each button are not established in code.
- **M-21.c** · After an answer. {{r:S-RB-THANKS}} speaks of "your report", and she made none. {{his:H-31¦what a person who did not report is told after she answers whether a fix held}} (R-38)

### M-22 · The follow-up question for a reporter who used the web — NOT BUILT

**Who and when.** A web reporter with a contact on file, once a web report has its real author (M-24). Ruling 207: {{Q¦PRODUCT_RULINGS.md¦634-634¦the ask goes by email with the same one-tap answer, and waits at her door too}}.

- **M-22.a** · The email that asks. {{his:H-13¦the email that asks a web reporter whether the fix held}} Opening its link changes nothing (M14); the answer is given by a button on the page, M-20.a. (R-38)
- **M-22.b** · The question waiting at her own door. An entry of her record (M-25.g), with M-20.a's words.

### M-23 · The email opt-out — BUILT

**Who and when.** A member who received a campus email and wants no more routine ones, from the link in that email. Also a mail scanner, which opens every link, and a mail client's one-press unsubscribe.
**The record holds.** Only that the link is this campus's and unused. The page knows the address and shows none of it (M11).
**Never.** The address. A promise wider than this channel and this address (ruling 116: per channel). A claim that emergency alerts stop.
**The page today**: title and heading; the lines; the button; and last, the emergency sentence. No safety sentence first, and no page mark (R-14, R-15).

- **M-23.a** · Before the act. Title, heading and button all read {{P-OPT-TITLE}}; {{P-OPT-WHAT}}; {{P-OPT-NOTHING-YET}}; last {{r:P-NP-911}}. "The button below" must be below, in reading order (TR-07).
- **M-23.b** · After the act. Title and heading {{P-OPT-TITLE-DONE}}; {{P-OPT-DONE}}; {{P-OPT-TEXTS}}; {{P-OPT-NOUNDO}}; last {{r:P-NP-911}}. That it cannot be undone here is said only now, after it is done. (R-39)
- **M-23.c** · The link stops nothing. Today she receives raw JSON holding {{P-OPT-REFUSED}}. One sentence for every cause (M13). (R-35)
- **M-23.d** · The button is pressed twice. The second press is refused exactly as M-23.c (`packages/spine/api/app.py:1712-1717`), though the first one worked.
