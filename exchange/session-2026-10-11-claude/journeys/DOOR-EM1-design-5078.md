*Saved verbatim by the orchestrating hand from worker 5078's SubagentHandback message (DOOR-EM1-design, the fresh ruling-147 design door over EM-1's texted branch of Holds.tsx on claude/em1-recut-5072 at 50385f18f; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:19 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5078: the ruling-147 design door over EM-1's texted branch of `Holds.tsx` (`claude/em1-recut-5072` at `50385f18f`, delta `a2eed0dfb..50385f18f`)

Worker 5078. Report-only. I built none of this. I wrote nothing in W or H, made no commit, push or git fetch, ran no `gh`, and started no container.

## Opening, measured
- **Clock** (`date`): started Mon Oct 12 02:00:28 IST 2026. Closed Mon Oct 12 02:14:35 IST 2026.
- **W:** HEAD `50385f18f6930cf3aa675e4ef4fc2fb2d9a2522a`, branch `claude/em1-recut-5072`. `git status --porcelain --ignored` printed only `!! web/node_modules/`, at the start and at the close.
- **The delta:** `git diff --stat a2eed0dfb..50385f18f` gives 27 files, 3968 insertions(+), 39 deletions(-).
  - Holds.tsx: 67 lines changed. Holds.test.tsx: +54.
  - release.py: 110 lines (+106 −4). holds.py: 13 lines (+12 −1). Both match the brief.
- **The export:** a `git archive` of `50385f18f` without the three walled paths, extracted under `<S>/5078/export`. `npm --prefix <export>/web ci` printed `added 167 packages in 4s` (exit 0).
- **What I read:**
  - THE_HANDOFF §8 and §8.8.
  - Rulings 126 (`RULINGS_2026-09-30.md:37-41`), 147 (`:174-177`) and 236 (`RULINGS_2026-10-11.md:9`), plus the 09-30 preface (`:5`).
  - Plan v2 §1.7, its §3 table and its founder items; errata E3 and E4; MAKER-4788's Holds and "Words and screens" sections; DOOR-4801 §5 and A1–A11; the re-cut report.
  - Door 5042's report. I reused its method: a sentence table (reader, mark, fact established, register), a promise reading and a ruling-236 boundary reading.
- **Where the brief differs from the bytes:**
  1. J6's branch tip is now `ba6d5cdf7` (round 3), not the `685fe4f51` door 5042 judged. I read J6 as `df4ffa791..ba6d5cdf7`.
  2. TERM-1 (`feb3fe991`, merge-base `a2eed0dfb`) adds two DRAFT sentences and its own mark, not one line.

## 1. The surface
`git -C W diff a2eed0dfb..50385f18f -- web/src/console/Holds.tsx web/src/console/Holds.test.tsx`, read whole. Line numbers below are at the tip.

| id | Text as rendered | Face (`Holds.tsx:line`) | When it renders | DRAFT? |
|---|---|---|---|---|
| W-1 | "This person reported by text. This panel shows no number for them, and nothing on this console can call or text them. If your campus tries to reach them by its own means, record here what was tried and what happened; the handoff can be confirmed after that." | `div.escmeta`, :393-397 | the overlay is live, `sms_only === true`, and the overlay is `engaged` | visible mark at :425; code mark `DRAFT — not seated (SR-5; ruling 126)` at :388 |
| W-2 | "A named human recorded an attempt to reach this person. A named human confirms the person reached the emergency channel — or records another attempt." | `div.escmeta`, :390-392 | the same, with the overlay at `contact_attempted` | :425, plus :388 |
| mark | "DRAFT, not locked" | `p.exportnote`, :419-426 | the overlay is live and `sms_only` is true | it is the mark |
| W-3 | "What was tried, by what means, and what happened — in your words. Not their number or name." | `label.reasonlabel` (:332, fed from :433-434) | `sms_only` and a seat | :425, plus :432 |
| W-4 | "Hold to record your attempt" | the `button.fill.signhold` label (:255, fed from :435) | the same | same |
| W-5 | "recorded", shown as "recorded by ‹seat display name› · reason required · sealed" | `<small>` in the button (:258 and :343, fed from :436) | the same | same |
| W-6 | "Your attempt is sealed in your name.", then the incumbent "The hold is the weight." | `p.wnote > b` (:348-349, fed from :437) | the same | same |
| W-7 | "your record of what was tried — never a claim that anyone was reached; the emergency hold stays until a named human confirms the handoff" | `span.wmeta` (:350, fed from :438-440) | the same | same |
| W-8 | "record a contact attempt", shown as "Asking is free; acting signs your name. Sign in to record a contact attempt." | `p.unsigned` (:291-297, fed from :446) | `sms_only` and no seat | :425, plus :445 |

- The attempt route's refusals (W-9, W-10, W-11, W-15) render in `p.refused` (:357) inside the attempt act. They are therefore inside the marked row too.
- The two lines removed from the base are `OverlayRow`'s signature. The incumbent ternary and the incumbent confirmation are unchanged.
- **Result:** every sentence EM-1 adds renders only under `smsOnly` with a live overlay, which is exactly when the mark renders. **No EM-1 sentence is unmarked.** Whether any of them sits on a ratified sheet I cannot check, because `sheets/` is walled. The header (:101-104) says they do not, so I judged them as drafts, and they are marked as drafts.

## 2. Is each sentence true of the product?
**The states the panel reads:**
- `OVERLAY_LIVE = {engaged, contact_attempted}` (`statespec/model.py:93`).
- Product writers of `overlay = 'contact_attempted'`, from `git grep`: `api/app.py:502` and `triage/release.py:172` only.
  - `app.py` refuses any report whose channel is not web, with a 409 (`:444-447`).
- The only way off the live set is `confirm_handoff` (`release.py:65-67`).
- The statespec's overlay actions (`model.py:417-442`) have no product caller of `commit_action`; I read the census of callers.
- **One report per card:** the only product `INSERT INTO spine.reports` is `intake/intake.py:163`, right after a fresh `INSERT INTO spine.cards` (`:147`). `card.merged` has no product performer.

**Each sentence against the code:**
- **W-1, "This person reported by text."** True. `sms_only` (`release.py:113-128`) is true only when the card has at least one report and none of them is from a channel other than `member_sms`. The read takes it on its own cursor (`holds.py:320`).
- **W-1, "This panel shows no number … nothing on this console can call or text them."** True whenever W-1 can render.
  - The holds read serves a boolean (`holds.py:264-269`).
  - No console route places a call.
  - The one console act that leads to a text to a reporter is the ride-back approval (`console_api.py:3487`). It is refused while the overlay is live (`ride_back.py:247-248`, reason `overlay`). See A2.
- **W-1, "… the handoff can be confirmed after that."** True. The first attempt moves `engaged → contact_attempted` (`release.py:171-174`), and the confirmation's compare-and-set admits exactly that state (`:65-67`). The sentence also has an ownership tension; see A1.
- **W-2, first sentence.** True.
  - On a card where every report is a text, `app.py` refuses the deflection route, so the only writer is `record_contact_attempt`.
  - That act sits behind `require_operator`, with `actor_ref = operator.handle` (`console_api.py:1192-1195`) and a visible-character check.
  - It seals `redirect.contact_attempted{variant: human_recorded, by, reason}`.
  - "Recorded an attempt" claims a record. It does not claim an attempt took place or that anyone was reached, which is exactly what the record holds.
- **W-2, second sentence.** True. Both acts are offered at `contact_attempted` (:427-462), and the attempt act admits that state (`release.py:165-169`).
- **W-3.** An instruction. The route refuses a reason containing an email or a phone number, but not a name. See A6.
- **W-4 to W-6.** True.
  - `ReleaseAct` posts `{reason}` and nothing else (:321).
  - The actor is the session's handle, staged as `_actor {type: human, ref}` and sealed by the fold.
  - "Sealed in your name" is used in the same sense the sibling acts already use (the discharge act, :533).
- **W-7.** True. The act never moves the overlay off the live set; only `confirm_handoff` does. The payload carries no reach field.
- **W-8.** True. No act is offered without a seat. It is the incumbent sentence class.

**No sentence claims a page was sent, an attempt was made, or a person was reached beyond what the record says.** The delta's only web files are `Holds.tsx` and its test, so no member surface changes.

**Boundary reading (ruling 236).** EM-1's words touch one boundary: privacy, through the texter's number. That question is already routed to the founder as plan item 2 (errata E4). No provider, activation, sealed-set or canon-text boundary is touched.

## 3. The scanners (run from the export, one per call, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5078 PYTHONPATH=<export> python3 -P -m unittest …`)
- **`test_console_panel_sentences`:** `Ran 16 tests in 0.140s` / `OK`, exit 0.
  - It reaches `Holds.tsx` by name only. It lists `console/*.tsx` (`:312-318`) and requires every file to be either ruled or in `UNRULED_SURFACES` (`:175`; the Holds entry is `:200-203`, "No sentence sitting has happened since it existed").
  - That is a whole-file exemption. It reads none of W-1 to W-8, as door 4801's A9 said.
- **`test_console_lexicon`:** `Ran 17 tests in 0.554s` / `OK`, exit 0.
  - It reaches Holds through two code sweeps: the `??` fallback census over `console/*.tsx` (`:923`), where Holds has none and EM-1 adds none; and the rule that a server `detail` is read only when `typeof` says it is a string, over `web/src` (`:1227`), which pins Holds' two readers (`:1244-1245`).
  - So every server refusal renders as the server's string or as the fallback. EM-1 adds no reader; it reuses `post`.
  - It pins no sentence.
- **`test_readability_floor`:** `Ran 4 tests in 0.033s` / `OK`, exit 0.
  - It reads only JSX text nodes in every `web/src/**/*.tsx` (`_TEXT_NODE` at `:291`; `rglob` at `:499`). W-1 to W-8 are string literals inside `{…}` or props, so it cannot see them.
  - I measured it with the module's own extractor: Holds.tsx yields 6 sentences at the base and 7 at the tip, and the only addition is "DRAFT, not locked".
- **`test_console_design`:** `Ran 20 tests in 0.180s` / `OK`, exit 0.
  - It reaches Holds through `ACT_PANELS` (`:74-77`), the derived console glob (`:94`) and its sweeps over the console directory (`:666-669`, `:884`).
  - It pins: colour literals only in the token sheet, no inline style, the closed font-size ladder, `HOLD_MS` equal to the ring's token, no inlined `setTimeout` literal, and every panel that collects a reason being declared.
  - EM-1 adds no class, colour, style or timer (the classes it uses are the existing `escmeta` and `exportnote`). So, as far as this scanner can see, "invents no visual language" holds. It reads no sentence.
- **Web suite, whole** (`npm --prefix <export>/web test`, exit 0): `Test Files  11 passed (11)` / `Tests  373 passed (373)` / `Duration  33.15s`. H-1 passed (916ms) and H-2 passed (5ms).
- **`Holds.test.tsx` alone** (`… test -- src/console/Holds.test.tsx`, exit 0): `Test Files  1 passed (1)` / `Tests  33 passed (33)` / `Duration  12.86s`. That equals the re-cut maker's 33.

## 4. What a reader sees (the AC-7 bars in `FLOOR-ENUMERATIONS.md` §AC-7: Flesch-Kincaid ≤ 8; ≥ 95% of sentences at 20 words or fewer; CDC ≥ 90)
**Method.** My scripts are `<S>/5078/scripts/measure.py` and `measure_new.py`. They import the scanner's own `_sentences` (split after `.`, `!` or `?`; keep pieces of 3 or more tokens) and `_syllables`.
- FK = 0.39 × (words / sentences) + 11.8 × (syllables / words) − 15.59.
- Words are counted two ways: the scanner's whitespace tokens, where a dash counts as a word; and tokens containing a letter.

**Results:**

| Set | Sentences | FK (tokens / letter-words) | Share at ≤ 20 words | Over 20 words |
|---|---|---|---|---|
| As rendered (includes the incumbent "The hold is the weight." and "Asking is free; …", and W-5 with a fictional name) | 14 | 5.25 / 5.65 | 85.7% | W-1's third sentence and W-7 |
| EM-1's new words only | 11 | 5.72 / 5.99 | **81.8%** | 2: W-1's third sentence (26 words); W-7 (24 letter-words, 25 tokens) |

- **Failing sentences:** those two fail the 20-word bar. FK passes for the set.
- **Is it a defect on an operator-only screen? No floor breach either way.**
  - The scanner's own header (`test_readability_floor.py`) reads the ratified AC-7 row as scoping the plain-language legs to "every outbound template", and an operator panel is not one.
  - Under the scanner's wider reading, the console corpus is 112 sentences with 1 over 20 words (99.11%). If EM-1's 11 sentences were visible to it, the corpus would be 123 sentences with 3 over (97.56%), still ≥ 95% (`console_now.py`).
  - The 26-word sentence is still the operator's only instruction during a live emergency, so splitting it is worth doing (A3).
- **CDC Clear Communication Index:** it is not mechanical, and I did not measure it.

## 5. Consistency with the rest of the panel
**J6** (`git -C H diff df4ffa791..claude/j6-held-card-4956 -- web/src/console/Holds.tsx`): **agrees with EM-1.**
- It lifts W-2 verbatim into a constant (`ATTEMPT_RECORDED`) and reuses it.
- Its `WEB_REACH` follows W-1's shape and copies its last clause word for word ("If your campus tries to reach them by its own means, record here what was tried and what happened").
- It keeps the `.escmeta` face and the `p.exportnote` mark, and widens the mark's condition to `attemptable || renderedLate || !releasable`.

**TERM-1** (`git -C H diff a2eed0dfb..claude/term1-correction-hold-5056 -- web/src/console/Holds.tsx`): **same voice, different face.**
- Its two sentences ("A correction on this card waits for its confession." and "A harm correction on this card waits for a person to be reached.") are capitalised, present tense, "on this card", with no id, person or count. That matches EM-1's voice.
- Its mark is `<div className="escmeta">DRAFT, not locked</div>` (12.5px), not `.exportnote` (12px, max-width 320px).
- Its sentences sit in `.escwhat`, the card heading's mono uppercase kicker face (`console-shell.css:653-659`). See A4.

## 6. The design round's open question
- **Plan items the founder still owns:**
  - EM-1 names no idiom question of the kind J6 left ("confirmed the guidance").
  - Errata E4 item 2 is his: how may a named staff member lawfully reach the person who texted? The options are (i), (ii) and (iii); the first recommendation is (ii) and the second (i). What was built meanwhile assumes (i). It is a privacy boundary, so ruling 236 leaves it with him.
  - Plan item 3 is his weekly lock (ruling 147): W-1 to W-8, plus an optional console word "Contact attempted" for `redirect.contact_attempted`, which today renders raw.
  - Plan item 4 is a §5.8 sentence for ratification by digest (ruling 95).
  - I found no record that item 2 has been answered: `git grep` of `exchange/` (lanes excluded) for its phrasing, and a grep of `RULINGS_2026-10-11.md` for texter, call-back and reveal, returned nothing.
- **Open in EM-1's own wording:**
  1. Whose attempt the record holds (A1). This is the hand's to tighten under ruling 236; otherwise it goes to his batch.
  2. W-1's "by its own means" stands beside a number the Ledger and export still show (A2). That is item 2's substance, and it needs him.

## 7. Close
- **W:** HEAD `50385f18f6930cf3aa675e4ef4fc2fb2d9a2522a`. With `GIT_OPTIONAL_LOCKS=0`, porcelain shows only `!! web/node_modules/`, the same as at the start. I created no new ignored file in W.
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5078` gives `0` (pipestatus `0 1`).
- **Export:** the export and `tip.tar` are deleted (`rm` exit 0).
- **Left in `<S>/5078/`:** `scripts/` (`measure.py`, `measure_new.py`, `console_now.py`, `Holds.base.tsx`), `vitest-whole.log` and `vitest-holds.log`.

## BLOCKING
**None.**

## Advisory
- **A1. Whose attempt the record holds: W-1 says "your campus", while W-4 and W-6 say "your attempt".**
  - W-1 asks: "If your campus tries to reach them by its own means, record here what was tried and what happened". W-3 and W-7 are neutral ("what was tried"). W-4 "Hold to record your attempt" and W-6 "Your attempt is sealed in your name" make it the operator's own attempt.
  - Ruling 126's selected option reads "A named human records their own contact attempt (a call-back, say)". W-14 tells a stranger the seal "records a named human's statement of their own attempt".
  - An operator who follows W-1 and records a colleague's call seals `redirect.contact_attempted{by: <the operator>}`, which a verifier then reads as the operator's own attempt.
  - No product state is misdescribed: the record is a human's statement, and W-7 disclaims any reach. So this is wording, not behaviour. J6's `WEB_REACH` copies the same clause, so the choice lands twice.
  - **First recommendation:** the hand tightens W-1 before landing, for example: "If you try to reach them by your campus's own means, record here what you tried and what happened. Then the handoff can be confirmed." That is reversible, crosses no ruling-236 boundary, and also cures A3.
  - **Second recommendation:** carry W-1 unchanged to his weekly batch, with the question named ("may an operator record a colleague's attempt?").
- **A2. Two of W-1's claims are true only within their exact scope, and a rewording must keep it.**
  - "This panel shows no number for them" is true of the holds panel. The Ledger (`Ledger.tsx:198`, per errata E4) and the export still show the number (G-A16-c, RED).
  - "Nothing on this console can call or text them" is true whenever W-1 renders. But the ride-back approval (`console_api.py:3487`) is a console act whose ask the worker texts to a `member_sms` reporter (`ride_back.py`'s header; `:260`). It is refused only while the overlay is live (`:247-248`) or on a non-synthetic tenant.
  - So errata E4's "The console cannot call or text anyone" is broader than the tree; W-1 is not. A rewording that drops "this panel", or the live-hold context, would become false.
- **A3. Two sentences run past 20 words: W-1's third (26 words) and W-7 (24).**
  - Not a floor breach (§4). They are the operator's only instruction and caveat during a live emergency. Splitting each at its semicolon gives pieces of 12 to 19 words.
  - The scanner cannot see string literals or props. That is the instrument limit (1) its own header books (a renderer is owed); it is not EM-1's defect.
- **A4. The DRAFT mark will wear two faces on this panel once TERM-1 lands.**
  - EM-1 uses `p.exportnote` (12px, `--ink-muted`, max-width 320px), following `Ledger.tsx:363`, and J6 keeps it. TERM-1 uses `div.escmeta` (12.5px) and puts its human sentences in the mono uppercase `.escwhat` face.
  - Voice: all three units write capitalised full sentences, where the incumbent ternary began lowercase.
  - Recommendation: one face for the mark across the panel. Three sites share `.exportnote`, so TERM-1 is the one to align; that is its door's question.
  - Today no card can show both rows at once: correction holds exist only on a reopened card (`holds.py`), and no product performer re-engages an overlay.
- **A5. H-2 does not check the mark at `contact_attempted`.**
  - H-1 counts the mark at `engaged` (`Holds.test.tsx:551`). H-2 checks the two acts and the absence of "the deflection was rendered", but neither the mark nor W-2.
  - By reading only (my brief names no sabotage run): gating the mark on `!releasable` would leave H-1 and H-2 green while W-2 and the attempt act render unmarked. That is ruling 147's failure mode.
  - No other web test asserts this row's mark; `grep` finds "DRAFT, not locked" in tests only at `Holds.test.tsx:551` and in the Ledger tests. Adding the count-equals-1 assertion to H-2 closes it.
- **A6. W-3's "Not their number or name" is only half enforced.**
  - `pii.non_fictional_pii` (`pii.py:170-182`) knows two kinds, `email` and `phone`. A name typed into the reason passes the route's check (`console_api.py:1178-1188`) and is sealed into the append-only chain and the export.
  - The route's ceiling paragraph (`:1166-1175`) names the number shapes it misses, but not names. The system is fictional-only today.
  - Name this ceiling beside the others. Whether to add a name guard touches person-data, so under ruling 236 it is his.
- **A7. Ruling 147's weekly lock reads screenshots, and none of the texted row exists in the carried evidence.**
  - The 27-file stat carries no image. The hand owes screenshots of both states, with and without a seat, alongside W-1 to W-8 in his batch.
  - Door 4801's A4 is still open at `Holds.tsx:101-104`: it says "in its own comment", but three comments cover eight sentences (the re-cut maker's departure 6).
- **A8. "This person" and `sms_only` both rely on one report per card.**
  - That is true today: intake inserts a fresh card for every report (`intake.py:147`, `:163`), and `card.merged` has no product performer.
  - The day a merge performer lands, W-1 and W-2's singular "this person" and `sms_only`'s every-report clause must be re-read together.

## Could not verify
- **The ratified sheets:** `sheets/` is walled, so I cannot confirm `Holds.tsx`'s claim that W-1 to W-8 are on no sheet, or the seating status of the incumbent sentences.
- **Nothing was rendered.** Placement, spacing, 320 CSS-pixel reflow, 200% text, target sizes and `.exportnote`'s contrast inside `.esc.high` are unmeasured; the brief names no render check. Door 4801's axe probe over the texted states is its own claim, and I did not re-run it.
- **The CDC index:** not mechanical, and not measured.
- **W-9 to W-15 (server refusal copy):** outside my charge, except that they render inside the marked row. I did not act as the second reviewer door 4801's A7 asks for.
- **No product drive:** the read's `sms_only` over HTTP and the state after each act come from the code and from door 4801's drive, not from a run of mine.
- **Plan item 2:** whether the founder answered it outside the files I searched.
- **J6 and TERM-1:** read from their branch bytes only. I have not seen their round-3 doors' verdicts.
- **Walls and slips, disclosed:**
  - No walled path was opened, and every `git grep` excluded the three walled paths. `test_readability_floor.py`'s header (a tracked file, not walled) quotes the two lanes' floor files; I read past it while tracing the scanner and reproduce none of it.
  - **Slip 1:** my first scanner run was piped into `tail`, which hid its exit status (the §8.8 E-2 class). I re-ran it without the pipe: exit 0.
  - **Slip 2:** my opening `git status --porcelain --ignored` on W ran without `GIT_OPTIONAL_LOCKS=0`, so it may have refreshed W's index stat cache. HEAD and porcelain were identical at the close.
  - `npm ci` downloaded 167 packages from the registry into the export. The brief named the command, but it is a network read.
  - The harness refused nothing.

SAFE
