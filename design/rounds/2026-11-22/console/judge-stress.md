# Judgment · the console's missing screens · lens: the person under stress, and the truth

*An independent judge who built none of the three variants. Written 22 November 2026. I read each variant's files and drove them in the engine. The designers' NOTES.md and check.log files are claims. I re-measured everything this judgment rests on. Fictional data only.*

**What this does not show.** All of it ran in one headless Chromium process (Chrome Headless Shell 159, `--single-process`), and no operator's or member's browser runs that way. WebKit (what an iPhone runs) and Firefox were not checked. No screen reader was run: names, descriptions, roles and live regions were read from the DOM, not heard. Pointer holds were driven with synthetic mouse events, not a real touch screen. The 320 px width stands in for 400% zoom, and no zoom was performed. Variant 2's live room answers from a pretend server that its designer wrote, not from the product's routes.

## 1 · What I ran, and where it is

Everything is under `[scratch]/design/console/judgments/stress/`. It was driven over DevTools from the founder's headless shell, and every page was opened as a `file://` path. No server was started, and every engine the scripts started was killed when its script ended.

| Script | What it did | Output |
|---|---|---|
| `sweep.mjs` (driver `cdp.mjs`, extended from `tools/browser-drive-proof.mjs`) | Ran every frame of appendix A (197 per variant) at 1280, 640 and 320 CSS px in dark, and at 1280 in light. Each run did axe-core 4.12.1 (wcag2a, wcag2aa, wcag21a, wcag21aa and wcag22aa, contrast included), my own contrast measure against every gradient stop (opacity included), overflow, a full Tab walk (ring present, in view, not covered), target sizes, and whether the operator's name, the DRAFT mark, the sandbox strip and the safety line survive at 320. It also saved a screenshot of every frame at every width. | `data/v1.jsonl`, `data/v2.jsonl`, `data/v3.jsonl` and `data/sweep-summary.txt`. Screenshots: `shots/v1`, `shots/v2` and `shots/v3`, 591 each, 1,773 in all |
| `stress.mjs` | Pressed the AP-3, OA-12 and OA-10 holds of each variant as a tired person would: Enter tapped; Enter held with auto-repeat; Space let go at 400 ms; the pointer let go at 400 ms; the pointer sliding off the button; a full hold, then a second hold. It also tried a reason of spaces and a reason of one zero-width space. On the R-29 route it tried a slow double tap, a quick double tap and a held Enter. | `data/stress-holds.json` |
| `latch-theft2.mjs` | On the R-29 route: one press, then back to the reason field to keep typing. | `data/latch-theft2.json` |
| `live2.mjs`, `live2b.mjs` | Variant 2's live room (`index.html`): lost replies, a second press while a request is in flight, a 401 in the middle of an act, then the same operator signing in again, then another operator signing in. | `data/live2.json`, `data/live2b.json` |
| `clips.mjs`, `data/ring-oa11b.mjs` | Close-up screenshots of the frames behind the findings below. | `shots/clip-*.jpg`, `shots/ring-OA-11-*.jpg` |

**Measured floor, every frame, every width (engine):**

| | Variant 1 | Variant 2 | Variant 3 |
|---|---|---|---|
| axe violations (5 tag sets, 788 runs each) | 0 | 0 | 0 |
| axe contrast "incomplete" (gradient grounds) | yes. My own measure covers these | yes | yes |
| My contrast: text under AA on an active control | 0 | 0 | 0 |
| My contrast: the unarmed hold's own label (opacity .55, `aria-disabled`) | 2.51:1 dark, 3.76:1 light | the same | the same |
| Horizontal overflow at 320 / 640 / 1280 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Tab stops with no visible ring | 0 | **6 per width** (OA-11 end-time field) | 0 |
| Tab stops covered by another element | 4 at 320 (the jump list, below) | 0 | 0 |
| Name, DRAFT mark, sandbox strip or safety line lost at 320 | none | none | none |
| Storm room height, 1280 / 320 px | 12,127 / 19,443 | 11,571 / 17,341 | 1,241 / 1,902 |

The unarmed hold's label, at 2.51:1, belongs to an inactive control, and WCAG 1.4.3 exempts inactive controls. All three variants inherit it from the built opacity. In all three, the "not armed" reason beside it is at full contrast. The designers' "lowest 5.44:1" leaves these labels out, and nothing in it is wrong.

## 2 · The engine's verdict on the holds (the slips)

| Slip | V1 | V2 | V3 |
|---|---|---|---|
| Enter tapped on an armed hold | nothing sent | nothing sent | nothing sent |
| Enter held 1.6 s (auto-repeat) | nothing sent | nothing sent | nothing sent |
| Space or pointer let go at 400 ms | nothing sent | nothing sent | nothing sent |
| Pointer slides off the button, let go at 1.2 s | nothing sent | nothing sent | nothing sent |
| Full Space-hold or pointer-hold (1.0–1.1 s) | commits | commits | commits |
| Reason of three spaces | stays unarmed | stays unarmed | stays unarmed |
| Reason of one zero-width space (no visible character) | **stays unarmed** | **arms** (live room) | **arms** ("Armed — every required field holds words") |
| R-29 route: quick double tap | nothing (focus on the second step's heading) | nothing | nothing (the second tap cancels) |
| R-29 route: Enter held 1.6 s | nothing | **commits** ("The ring is full…" then "The hold completed") | nothing (the repeats toggle start and cancel) |
| R-29 route: one press, then back to the reason field to keep typing | nothing; focus stays in the field | nothing (focusout stops the ring) | **commits**: 900 ms later the confirm button takes focus from the text field, the next Space typed seals the answer, and the page lands on `AP-3--sending.html` |

## 3 · Findings, by variant, each with its file and state

Severity: **grave** means a person is harmed or a sealed act goes wrong in one slip. **serious** means the screen says something the record does not hold, or hides what it holds, at a moment of stress. **minor** means friction or an inconsistency.

### Variant 1 · "The room" (`variant-1/`)

What holds up under stress:

- **Every shared failure state is exact.**
  - `appeal-room.html#AP-3--sending`: the radios and reason are disabled, the hold is unarmed, and the line says "Sent. Nothing more is shown until the route answers."
  - `#AP-3--outcome-unknown`: the hold is withdrawn. "No answer came back. Your answer may or may not have been recorded, and this screen does not know which. It will not send it again", then a "Read again" button, then "still listed → not answered · gone → answered by someone".
  - `#AP-3--session-ended`: the masthead reads "NO OPERATOR SIGNED IN". The hold is unarmed with "Not armed: no operator is signed in. Sign in below; your words stay here." The server's sentence is shown whole, the sign-in card stands, and the words are kept.
  - `shell.html#SE-1--signed-in-again`: "nothing was recorded from before. Your words were kept".
  - Across the whole inventory, no `sending`, `outcome-unknown`, `session-ended` or `noseat` frame offers an armed hold. The only armed hold in those states is `OA-12/result-not-confirmed`, which lawfully replays the same `request_id` through the same hold.
- **The R-29 route cannot be set off by accident** (engine, table 2). The first press opens a second step and moves focus to its heading. The commit button stands after the restated consequence.
- **Walk 1 ends where the debt is.**
  - `appeal-room.html#AP-4--ready` shows the ledger's `report.dispositioned · act of ops-lead`, with "VERDICT REASON · WITHHELD FROM THIS READ — NOT YET ON THE WIRE". The operator answering a contest of a colleague's verdict sees whose act it was and what the record will not tell them.
  - `#AP-4--done-wrong` shows H-22, then "CORRECTION · NOT BEGUN · NEXT ACT ON THIS CARD: REOPEN FOR CORRECTION (THE FOLD BELOW)", then D-14 under its mark, with the reopen fold directly below.
- **It refuses to fake the next step.** `#AP-3--done-should-have-been` says "CORRECTION · NOT BEGUN ON ANY CARD · THE NOTICE THAT MISSED HER IS NOT LINKED FROM THIS CARD" (R-16). It does not send the operator to reopen the bare appeal card, which holds no notice to correct.
- **Claiming says what it is not.** `handoffs.html#OA-12--ready` reads "OWNERSHIP OF THE FOLLOW-THROUGH · NEVER A REACH, NEVER A PERSON SAFE".
- **The apology's two names are the clearest of the three.** `correction-room.html#OA-11--ready` reads "Goes out under: ops-lead — named the harm" and "Sets how long it stands: Dean Rivera — this seat". The end time states "UTC−05:00 · no default".

Findings:

1. **serious · `index.html#RM-1--storm-all`.**
   - The live-emergency appeal ("There is a smell of gas on level 2 of Aspen Hall…", `overlay: engaged`) is amber, but it stands about 9,600 px down at 1280, below twelve follow-up rows. Screenshot: `shots/clip-v1-storm-1280-gas-appeal.jpg`.
   - In the storm room its kicker is only H-4, and the one word that says why it is loud is the raw `overlay: engaged` in the meta line.
   - The same row in `appeals.html#AP-2--row-live-emergency` carries H-30 and "the emergency hold's act stands in this card's holds: crd-4462". The storm drops both, so one row looks different in two places.
   - R-2's reason sentence files every appeal as "waiting for an answer about what was already done", and a live emergency is not that.
2. **serious · `index.html#RM-1--storm-all` and `lastinch.html#FU-1--many`.**
   - Eleven armed take holds and three claim holds. Their accessible names and descriptions carry no person ref and no episode id: every take is named "[H-70] taken by Dean Rivera", and every description is H-71 plus the weight note.
   - An operator moving by button, or by screen reader, cannot tell from the button whose follow-up or which handoff a hold binds. Variant 2 ties each hold to its row's identity.
3. **serious · `notice-room.html#OA-5--refused-already-flew`.**
   - The refusal says "Not withdrawn: the notice left approved before your hold landed. Read again, it is dispatched."
   - Above it, the same room still shows the kicker "SIGNED, NOT YET SENT · URGENT" and "Nothing has been dispatched for this notice yet." The room was not re-read after the race, and it contradicts itself at the moment it matters.
   - The withdraw hold also stays armed. That is harmless (the server would answer 409 again), but it tempts a second try.
4. **minor · `correction-room.html#OA-10--second`.**
   - The frame warns: "Pressing Draft correction again would stage a second one beside it". But the fields stay filled with the same event, the same harmed refs and the same "what changed", and «Draft correction» stays live.
   - An identical duplicate correction is two deliberate steps away. Variants 2 and 3 start a second correction empty or folded.
5. **minor · `shell.html#SO-1--unsent-text`.** Focus goes to the question, and the next Tab stop is "Sign out and clear it", before "Keep working". A reflexive Tab then Enter at the end of a shift drops the words.
6. **minor · `lastinch.html#FU-1--many` at 320.**
   - The jump list's links are 15 px tall inline text. `loop-res-05` and `loop-res-10` break across lines ("loop-res-" / "05"), and the engine found their centres covered by the neighbouring link. Screenshot: `shots/clip-v1-storm-320-jumplist.jpg`.
   - axe passes them under the spacing exception, but a person's reference split in two is easy to misread.
7. **minor · thesis cost.** Every judgment act needs a room to be opened. Walking from the storm to the Aspen appeal's room passes 70 Tab stops.

### Variant 2 · "The owed lanes" (`variant-2/`)

What holds up under stress:

- **Each hold is tied to its row by its description.**
  - The takes are described as "loop-wren | …", "loop-nadia | …" and so on.
  - The claims are described as "he-0204 · c-loop-0204 | …".
  - This is the best answer in the round to many armed holds at once.
- **The appeal frames handle failure correctly:**
  - `frames-appeals.html#AP-3/sending`: the fields are disabled, with "Sending the answer. No reply yet; nothing is shown as recorded until the reply comes."
  - `#AP-3/outcome-unknown`: the hold is withdrawn and "Read the appeals again" is offered.
  - `frames-followups.html#FU-2/outcome-unknown` handles it the same way.
- **A second correction cannot be an identical duplicate.** `frames-card.html#OA-10/second` reads: "Staging another is a second correction, not a retry; it starts empty."
- **The live-emergency row speaks in the storm.** It carries H-30, and "OVERLAY: ENGAGED" in its kicker, in `frames-shell.html#RM-1/storm-all` as well as in its own frame.

Findings:

1. **grave · R-29 latch (`frames-appeals.html#AP-3/ready`, and the live room).**
   - With "Hold without keeping a key pressed" on, holding Enter for about one second seals the appeal answer.
   - Engine: "The ring is full. Press the hold once more to commit…" then "The hold completed." The click handler takes Enter's auto-repeat as the second press. This is exactly the accidental Enter the sealed ceremony forbids («sign requires pointer-hold or Space-hold — no accidental Enter»).
2. **grave · `index.html`, the live room, walk 1. The contested handling answer:**
   - It stays armed while the request is in flight. There is no "sending" line and nothing is locked: `live2b.json` R5_sending.
   - After a lost reply it stands armed, directly above the sentence "It does not offer to send it again until the read below says what the record holds": `live2.json` L1_after.
   - The screen offers the blind second send that it says it does not.
3. **grave · `index.html`, the live room. Lost replies are reported as refusals:**
   - **Last inch close:** the screen says "the close was refused (409)" and re-arms the close (`live2.json` L3_close_lost). The operator who reached her is told they failed.
   - **Ratify:** the screen says "the store refused this act — the card is not in a state where it is lawful. Nothing was written." and re-arms (`live2b.json` R1_lost).
   - A screen that says "Nothing was written" when it does not know is saying more than the record holds (T-12).
4. **grave · `index.html`, the live room. The session's name is wrong after another operator signs in.**
   - Dean Rivera's session ends. "Operations Lead" signs in, and the masthead says OPERATIONS LEAD.
   - Every take hold still reads "taken by Dean Rivera · sealed". The kept close reads "closed by Dean Rivera". Every appeal take-over reads "taken by Dean Rivera · reason required · sealed" (`live2b.json` R3_names).
   - An operator is shown sealing under someone else's name (T-14, «No anonymous gravity»).
5. **serious · after a 401 mid-act (the live room and the frames).**
   - **Live room:** the masthead still says "MERIDIAN RIDGE · DEAN RIVERA" with Sign out, and twelve holds stay armed: eleven takes and the act that was refused (`live2b.json` R2).
   - **Frames:** `frames-appeals.html#AP-3/session-ended`, `frames-card.html#OA-10/session-ended`, `frames-handoffs.html#OA-12/session-ended`, `frames-followups.html#FU-2/session-ended` and `frames-shell.html#SE-1/room-after-expiry` all keep the hold armed with no witnessed session ("No act is offered", 2.0 `noseat`).
   - `SE-1/room-after-expiry` also keeps the gated appeals card's rows on screen next to the last inch's admission.
6. **serious · `frames-handoffs.html#OA-12/result-not-confirmed`.** The replay is "Send the same request again", a plain one-press button. If the first claim did not land, the replay is the claim, so an emergency claim can be committed with no hold (it is idempotent, but «No commit without ceremony»). Variants 1 and 3 replay through the same hold.
7. **serious · the session's name is missing before the hold.**
   - `frames-card.html#OA-10/ready` and `frames-handoffs.html#OA-12/ready` show the operator's name nowhere but the masthead.
   - On `AP-3/ready` and `AP-4/ready` the accountability line is the bare H-25 placeholder with no name. The name appears only as "held by dean-rivera" in the row's meta.
   - For the correction this matters more: the name on it «will stand as the apology's approver», and the frame never says whose name that is.
8. **serious · `frames-appeals.html#AP-4/done-wrong`, walk 1.**
   - When the answer lands, the row leaves and takes its "Open the case-room" door with it. The frame says H-22 and D-14, but nothing leads to the card that must now be reopened.
   - The operator has to remember `c-aspen-north` to type `?card=`.
   - In the live room the same answer shows no H-22 at all (`live2b.json` R5_done).
   - `#AP-3/done-should-have-been` points to reopening the appeal's own bare card ("reopen it for correction, then issue the correction"), and that card holds no notice to correct.
9. **serious · `frames-card.html#OA-11/rest`, `/ready`, `/refused-already-confessed`, `/refused-freeze`.** The apology end-time field's seventh Tab stop (the picker part) shows no focus ring at all (A-8, 2.4.7). Screenshot: `shots/ring-OA-11-ready-7th-stop-v2-640.jpg`. Variants 1 and 3 keep the ring.
10. **serious · `frames-card.html#OA-5/refused-already-flew`.** The kicker stays "SIGNED, NOT YET SENT · URGENT" beside "it was sent. The re-read shows it as going out now."
11. **minor · `frames-shell.html#RM-1/storm-all`.**
    - The frame's own note says the operator meets first "the emergency handoff nobody has claimed whose first deadline was missed". The screen actually puts the owner-left handoff `he-0203` first.
    - All three claim rows show the same request id, `RQ-7D41`.
    - A null owner is printed as a blank ("owner owner_status: unassigned").
12. **minor · the live-emergency row's answer act stands on the row** (`frames-appeals.html#AP-2/row-live-emergency`). This is what the brief asks. Still, a seat can answer "correctly not covered" to "a smell of gas" from the row, with the emergency hold's state one door away.
13. **minor · the close now waits behind the take** (R-18, marked). An operator who already reached someone holds twice, and a colleague's row offers nothing to close even if that colleague has gone home.

### Variant 3 · "The brief and one act" (`variant-3/`)

What holds up under stress:

- **The page is short.** The storm room is 1,241 px at 1280 and 1,902 px at 320.
- **It names one case, and says why.** That case is chosen by a recorded fact, with the reason in the machine voice: "FIRST BY THE RECORD: EP-0385 · FIRST_DEADLINE_MISSED_AT 12M AGO · PAGE_STATUS UNCONFIGURED_CONTACT · … A CLAIM UNTIL YOU ACT".
- **Every other debt waits behind a door that carries its count and basis.**
- **The session-end frames are careful.**
  - `SE-1--room-after-expiry.html`: the masthead reads "NO OPERATOR SIGNED IN", the lanes show their admissions, and the hold is unarmed with "Not sent. Your words are kept here."
  - `SE-1--signed-in-again.html`: "Had a different operator signed in, it would have been cleared".
- **Sign-out puts the safe choice first.** `SO-1--unsent-text.html` orders it "Stay signed in", then "Sign out and drop the typed words".
- **The replay keeps the ceremony.** `OA-12--result-not-confirmed.html` replays the same request id through the same hold ("it cannot claim twice").
- **It joins the gas appeal to its handoff.** `AP-2--row-live-emergency.html` links the appeal to `ep-0412`, on the same card.

Findings:

1. **grave · R-29 latch steals focus (`AP-3--ready.html`).**
   - Sequence: press "Start the hold without keeping a key down", then return to the reason field to finish a sentence. 900 ms later the confirm button appears and takes focus out of the text field, and the next Space typed seals the answer.
   - Engine: letters typed after the jump land on the confirm button, and one Space lands on `AP-3--sending.html?from=act`.
   - An appeal answer is «sealed once and cannot be amended». Here it is sealed with a reason cut off mid-word.
2. **grave · `OA-12--done.html`, walk 2.**
   - After the claim of `ep-0385`, the brief line reads "THE BRIEF RE-READ AFTER THE CLAIM · FIRST NOW: THE UNREACHED".
   - The door below it reads "emergency_handoffs · 4 open on this page · 2 without an active owner". One of those two is `ep-0412`, the gas leak on C-2221: unassigned, first contact "due in 4m" (`OA-12--rows.html`).
   - The variant's own R-2 rule puts "anyone in danger with no living owner" before the unreached. The brief breaks its own order exactly where a person may be in danger, and sends the operator to the last inch. Screenshot: `shots/clip-v3-OA-12-done-1280.jpg`.
3. **serious · `OA-12--done.html` and `OA-12--second.html`.** The claimed row's kicker says "OWNER_STATUS: ACTIVE", and the meta line directly under it still says "owner null · owner_status unassigned". The screen asserts both at once.
4. **serious · `OA-12--rows.html`.**
   - `ep-0398` shows "first due met". The record holds no such fact: that is a null `first_deadline_missed_at` rendered as the good case (T-15).
   - `ep-0391` shows "first due passed 35m ago". That is the client's arithmetic stated as fact, with no recorded miss.
5. **serious · every `OA-5--*.html` frame.** The brief's lead line reads "N-3301 · DRAFTED, UNSIGNED", while:
   - the notice is "SIGNED, NOT YET SENT" (`rest`, `ready`)
   - it is "WITHDRAWN BEFORE IT FLEW" (`done`)
   - it is "GOING OUT NOW · DISPATCHING" (`refused-already-flew`, screenshot `shots/clip-v3-OA-5-refused-already-flew-1280.jpg`)

   The first line the operator reads is false in each frame.
6. **serious · `OA-11--ready.html`.**
   - The frame shows S-60, S-61 and S-62 together about one correction: "waits for its confession", "waits for a person to be reached" and "is not yet made right". It marks R-15 but still displays three statements, at most one of which the record's `reason` calls for.
   - Variant 2 shows one line beside the raw reason. Variant 1 shows one line.
7. **serious · `index.html` (RM-1/storm-all).** The gas-leak appeal (live overlay) waits behind a door whose words are "appeals · 6 unanswered · the oldest waiting 2d", so the door names the oldest and not the live emergency. Its handoff waits behind "3 without an active owner", due in 4 minutes. The door counts are honest, but the person who may be in danger is not named by any door.
8. **minor · `FU-2--outcome-unknown.html`.** "No reply came, so this screen does not know…" stands above a stale "Sending — no reply yet. The fields are locked until it lands." Two contradictory statuses.
9. **minor · walk 1 breaks in the prototype.** `AP-4--done-wrong.html` "Open the reopen act for C-2207" goes to `OA-9--rest.html`, which is card C-2188 (Cedar Library). Followed as drawn, the operator holds to reopen a different case.
10. **minor · a zero-width-space reason arms the hold** (`AP-3--outcome-chosen.html`, `/\S/`).

## 4 · The three walks, as the person under stress

**Walk 1 · she contested** (Aspen north entrance → answer "wrong" → what is owed):

- **V1:** storm → appeals card → `apl-0601` → «Open the case-room» → `AP-4/ready` (the colleague's verdict on the ledger, its reason marked withheld, her words, her page quoted) → hold → `AP-4/done-wrong` (H-22, "NEXT ACT ON THIS CARD: REOPEN FOR CORRECTION", D-14, the fold right below). **Completed without remembering anything.**
- **V2 (frames):** storm → appeals lane → `ap-0101` answer inline → `AP-4/ready` → hold → `AP-4/done-wrong` (H-22, D-14). **Stopped: no door to the card that must be reopened.** In the live room it is worse: no H-22, and the act stays armed while sending.
- **V3:** brief → appeals door → `AP-1/rows` → "Open the act" → `AP-4/ready` (her words and her page, but no ledger and no verdict) → hold → `AP-4/done-wrong` (H-22, D-14) → "Open the reopen act for C-2207". **Stopped: it lands on C-2188.**

**Walk 2 · someone may be in danger** (claim → lose the reply → recover):

- **V1:** storm (handoffs first; the claim is 2 Tab stops after Sign out) → `OA-12/ready` → `result-not-confirmed` ("read again… still shows no owner. Hold again to replay the same request") → `second`. **Completed.**
- **V2:** storm (handoffs first, but `he-0203` stands before the missed-deadline row) → `ready` → `result-not-confirmed` → "Send the same request again", a one-press commit with no hold. **Completed, with no ceremony on the replay.**
- **V3:** brief (`ep-0385` named first by its recorded miss) → claim → `result-not-confirmed` (same hold, same id) → `done`. **Completed, but then the brief sends the operator to the unreached, leaving the gas-leak handoff without an owner, and the row contradicts itself.**

**Walk 3 · twelve people not reached** (who has which → take → close):

- **V1:** storm → last inch with a jump list. The rows show "ops-lead · since 25m" and "loop-night · since 30m · owner_status: disabled — left the directory" → take (hold, no reason) → `FU-2/done` → close. **Completed.** The eleven take holds cannot be told apart by name.
- **V2:** storm → last inch → take, and focus moves to the close's reason → close. **Completed.** The rows are told apart by description. A colleague's row offers nothing.
- **V3:** brief → door "12 unreached" → `FU-1/many` (a list showing "loop-okafor · has: ops-lead") → `FU-2/rest` → take → `done` ("Nobody has been reached by this; the close below is still yours to walk") → close. **Completed.**

## 5 · Scores on this lens (1–10)

| Variant | Score | What it rests on |
|---|---|---|
| 1 · The room | **7.5** | No slip that seals in one move, measured in the engine. Every reference ceremony's `sending`, `outcome-unknown`, `session-ended` and `second` states say exactly what is known. The only R-29 route that cannot be set off by accident. Walk 1 ends at the act that is owed. It does not point at a card that cannot carry the correction. Points lost: the storm distance and the live-emergency row's weaker storm form; indistinguishable armed holds; a stale room after the withdraw race. |
| 2 · The owed lanes | **4** | The frames are mostly sound, and the row-tied hold descriptions are the best idea in the round for many holds at once. But Enter held for a second seals under the R-29 latch. Session-ended frames leave armed holds. The emergency replay skips the hold. Two ready frames never show whose name seals. Walk 1 loses its door. Its front door, the live room, tells a lost reply as "refused… Nothing was written", offers the blind resend it says it withholds, and shows Dean Rivera's name on another operator's acts. |
| 3 · The brief and one act | **5** | It is the calmest first screen, and its session and retry handling are careful. But its R-29 latch steals focus and seals an appeal answer on the next typed Space. After the first claim its brief abandons its own order and leaves the gas-leak handoff without an owner. Its lead lines and rows state things the record does not hold: "DRAFTED, UNSIGNED" on a dispatching notice, "first due met" from a null, and owner both active and unassigned on one row. |

**Strongest on this lens: Variant 1.** It is the variant I would trust with a person in harm's way. It is not the fastest. But in every place I could reach in the engine, a tired or interrupted operator cannot seal by accident, cannot be told something the record does not hold about an act just taken, and is never offered a second send while the first is unknown. Its faults cost time and clarity, never a wrong seal.

**One idea to graft into it, from Variant 2:** tie every hold's `aria-describedby` to its row's machine identity: the member ref on a take or close, the episode id on a claim, the appeal id on an answer. Then eleven armed take holds, or three claim holds, can be told apart from the button itself. Variant 2 builds it as `whoId` in front of the weight note. It costs no new atom, no class and no word of his. It would cure Variant 1's finding 2.

*NOT CHECKED IN WEBKIT, AND NOT WITH A SCREEN READER. One headless single-process Chromium was the engine for every measurement above.*
