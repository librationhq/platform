*Saved verbatim by the orchestrating hand from investigator 5116's SubagentHandback message (INV-LOCK-BUNDLE: every DRAFT sentence under the mark across the doored tips, with homes, counts, minting rulings and 80 rendered frames — the bundle for the founder's weekly lock; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:27 IST, 2026-10-13. The frames are copied beside this file under `lock-bundle-5116/frames/` from the investigator's scratch. Disclosure: the text below is the agent's own; nothing added or removed.*

INVESTIGATOR 5116: THE LOCK BUNDLE (report only; this message is the bundle)
Model: Claude Opus 5.5 (claude-opus-5-5). Clock, IST (`date`): started Tue Oct 13 18:00:36, closed 18:24:10.
Scratch root (call it LB): `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/lock-bundle/`. I wrote no file in any repository and made no commit, push, fetch or `gh` call. I spawned no agent and made no paid call. Two slips are disclosed in §6.

## 0. Tips, exports, walls
- I verified each tip with `git -C <worktree> log -1` at start. Main is `a2eed0dfb` (#323), and every unit branches from it.
  - J6: `76468cbbe`, stacked on EM-1 `a947eb415`.
  - TERM-1: `8c10fc724`.
  - AC-16: `d24978d4f`.
  - Appeals: `3ccfd87c5`, stacked on MB-1 `db89321a7`.
  - MB-1: `db89321a7`.
  - Ancestry was checked with `git merge-base --is-ancestor`.
- **The appeals moved during the run.** Its worktree reached `1f069b85a` at 18:04 (round 10). `git diff 3ccfd87c5 1f069b85a -- packages/spine/api/receipt_door.py packages/spine/appeal.py web/src` is empty, so no word a person reads changed and everything below holds at both tips. The other four tips were unchanged at 18:22.
- H moved from `9d3a899b8` to `061a42cd8` during the run. `exchange/SHEET-DRAFTS.md` did not change: the diff exits 0, and my copy is byte-equal (`cmp`) to the HEAD blob.
- **Exports:** `git archive <sha> -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' | tar -x` into `LB/{j6,term1,ac16,appeals,mb1}`. I listed names only with `find` for `*DOSSIER*`, `crucible/ANSWERS*`, `.env*`, `sheets` and the lanes, and it printed nothing. No walled file was opened.

## 1. The sweep: which tips carry the mark beyond main
- **Method:** `git grep -h -e 'DRAFT, not locked' -e 'DRAFT — not seated' -e '(DRAFT' -e 'BUILD_AUTHORED' <tip> -- packages web db` (walls excluded) for every worktree HEAD under `.libration-platform-worktrees/` (197 directories). I then ran `comm -23` against main's own set (63 unique lines).
- **Tips with marked lines main lacks** (count = unique marked lines, not sentences):
  - ac16-shield-5007: 8
  - appeals-recut-4976: 24
  - em1-recut-5072 `a947eb415`: 8
  - j6-recut-4956: 19
  - mb1-recut-5080: 11
  - term1-correction-hold-5056: 16
  - fd1-web-cure7 `3c75e9caf`: 5
  - fd1c-python-r3 `4f2bc6c99`: 4
  - qg1r-code-4883 `1425c79a0`: 12
  - Superseded worktrees: appeals-4976 4; em1-texted-end-build-4788 7; em1-texted-end-witness-4765 1; j6-held-card-4956 14; mb1-receipt-door-build-4795 11; mb1-receipt-door-witness-4766 6; fd1-web-4848 5; fd1c-python-4855 4; fd1c-python-r2 4.
- **Superseded worktrees.** Their marked lines that are neither on main nor in the successor number 1, 2, 0, 2, 0, 0, 0, 0 and 0 respectively. Those are earlier wordings the re-cuts struck, and they are not enumerated here.
- **FD-1, FD1c and QG-1r recorded landing tips** (`92198a659`, `725724341`, `b3d9bf33b`; H's STATE line "Landing tips at this hour") are each ancestors of their worktree's tip.
- **Main itself carries two marked surfaces, which every tip inherits** (see §2.7).

## 2. The sentences, unit by unit
- **Words** = whitespace-separated tokens: `printf '%s' "<text>" | wc -w`, run over `LB/sentences.psv`.
- **Verification:** `LB/scripts/verify.py` checked all 71 recorded texts against the unit's bytes. The corpus was AST string constants, the rendered pages and H's SHEET-DRAFTS. All 71 were FOUND.
- **Frames:** a frame name F means `LB/frames/F-1280.png` and `F-375.png`.
- **Ruling locations:** 147 is `exchange/RULINGS_2026-09-30.md:173`; 259 is `RULINGS_2026-10-13.md:7`; 267 is `:27`; 273 is `:41`; 263 is `:17`; 277 is `:53`.

### 2.1 J6 (`76468cbbe`). Operator screen; mark: an in-code `DRAFT — not seated` comment, and the row renders `DRAFT, not locked` (Holds.tsx:514; task row :721)
Minting ruling: none for any of these. They are build-authored under class 3 of ruling 259, and the design round locks them (ruling 147). J6's branch has no `exchange/SHEET-DRAFTS.md`.

| id | sentence (verbatim) | home | words | in-code mark | record copy | frame |
|---|---|---|---|---|---|---|
| J6-1 (R4-1) | The page has not confirmed it showed a better door. | web/src/console/Holds.tsx:492 | 10 | :471 | DOOR-J6-c-r4-5042.md:89 (H journeys) | j6-web-engaged-open, j6-web-engaged-young, j6-web-engaged-no-seat, j6-refusal-in-row |
| J6-2 (R4-2) | From ‹N› minutes after this case opened, a named human may record their own attempt here. | Holds.tsx:498-499 | 16 (16 rendered with N=2) | :471 | DOOR-J6-c-r4-5042.md:90 | same four |
| J6-3 | This person reported on the web. | Holds.tsx:409 | 6 | :401 | none | same four |
| J6-4 | This panel shows no way to reach them, and nothing on this console can call, text or write to them. | Holds.tsx:409-411 | 20 | :401 | none | same four |
| J6-5 (R4-3) | If you try to reach them by your campus's own means, record here what you tried and what happened. | Holds.tsx:411-412 | 19 | :401 | DOOR-J6-c-r4-5042.md:91 | same four |
| J6-6 (R4-4) | The page showed a better door after the attempt was recorded. | Holds.tsx:465 | 11 | :459 | DOOR-J6-c-r4-5042.md:92 | j6-late-render |
| J6-7 | No attempt can be recorded here for this channel. | Holds.tsx:505 | 9 | :502 | none found | j6-other-channel |
| J6-8 (R5-1, task kicker) | escalation · the handoff went unconfirmed past its clock | Holds.tsx:709 | 9 (8 letter-words) | :698-699, :705-706 | CHECKER_CHANGES.md:1206 | j6-handoff-task, j6-composed |
| J6-9 (R5-2) | What you did after the handoff went unconfirmed, in your words | Holds.tsx:737 | 11 | :731 | CHECKER_CHANGES.md:1207 | j6-handoff-task, j6-composed |
| J6-10..13 (R5-3, sentences 1–4) | A contact attempt is recorded here for two kinds of card. / One is a card whose every report arrived by text. / The other is a web report whose page never confirmed it showed a better door. / This card is neither: it holds no report, holds one from another channel, or its page showed a better door. | packages/spine/triage/release.py:246-251 | 11 / 10 / 15 / 20 | :223 | CHECKER_CHANGES.md:1208, :1264 | j6-refusal-in-row |
| J6-14 (R6-1) | Once a page has shown a better door, no further attempt is recorded here. | release.py:251-252 | 14 | :223 | CHECKER_CHANGES.md:1264 | j6-refusal-in-row |
| J6-15/16 (R4-7, API only) | The page has not confirmed it showed a better door on this web report, and it may still do so. / A named human may record their own attempt here from ‹time› UTC, ‹N› minutes after this case opened. | release.py:272-275 | 20 / 18 as a template (19 rendered, because the time `YYYY-MM-DD HH24:MI:SS`, release.py:170, is two tokens) | :261 | DOOR-J6-c-r4-5042.md:95 | not rendered |

- **How the refusal frame was made.** In `j6-refusal-in-row` the five sentences render inside the marked row as `ReleaseAct`'s `.refused` (Holds.tsx:372). The text is the AST-extracted string from release.py (`LB/scripts/refusal.py`, 70 tokens = 11+10+15+20+14). The act was answered 409 in a vitest fixture, and the capture asserts the rendered text equals that string.
- **Also under J6's marks: EM-1's W-1 to W-8.** Ruling 267 locked these "as rendered" for texted rows, and the mark comes off at EM-1's landing. Here they are W-1 (Holds.tsx:441-445; 5/17/19/6), W-2 (:398-400; 10/15), W-3 (:522-523; 18), W-4 "Hold to record your attempt" (:524; 5), W-5 "recorded" (:525), W-6 (:526; 7), W-7 (:530-532; 14/11) and W-8 (:538; rendered 14).
  - J6 reuses W-2 to W-8 on web cards: frames j6-web-engaged-open, j6-web-contact-attempted (W-2 on a web card) and j6-web-engaged-no-seat (W-8).
  - j6-composed shows the texted W-1 row still under the mark (see §4.4).
- **The overlay row's own kicker.** "emergency overlay · the hold is live" (Holds.tsx:426) is main's incumbent word (main Holds.tsx:365). It is unchanged by J6 and not under a J6 DRAFT marker; the file says it is flagged on the walled holds-lane sheet (Holds.tsx:89-100). j6-composed shows it beside R5-1.

### 2.2 TERM-1 (`8c10fc724`)

| id | sentence | home | words | mark | minting ruling | sheet copy | frame |
|---|---|---|---|---|---|---|---|
| T-1 | A named seat opened this person’s last inch and gave the reason. | web/src/console/lexicon.ts:429-430 (`reason:opened_on_request`) | 12 | `BUILD_AUTHORED` lexicon.ts:440-442; row `DRAFT, not locked` Escalations.tsx:352-354 | **273** | term1 `exchange/SHEET-DRAFTS.md:29` ("Eleven" at :31, corrected to twelve at :35) | term1-escalation-opened-on-request |
| T-2 | For the people whose notice was withdrawn before it was sent. | Holds.tsx:185 (`never_sent`) | 11 | comment :180-183 "Build-authored, DRAFT under ruling 259's class 3"; row mark :881 | none | no sheet copy; register CHECKER_CHANGES.md:959 | term1-last-inch-three-rows |
| T-3 | For the people with no delivery of this notice on record. | Holds.tsx:186 | 11 | same | none | register :960 | term1-last-inch-three-rows |
| T-4 | For the people the correction names; the record cannot say whether they were reached. | Holds.tsx:187-188 | 14 | same | none | register :961 | term1-last-inch-three-rows, term1-last-inch-no-seat |
| T-5 | Why you will walk to these people, in your words | Holds.tsx:871 | 10 | comment :848-852; mark :881 | none | register :866, :962 | three-rows |
| T-6 | Hold to open the last inch | :872 | 6 | same | none | :867, :962 | three-rows |
| T-7 | opened by ‹seat› · reason required · sealed ("opened" :873, composed at :396) | :873 | 8 rendered | same | none | :870, :962 | three-rows |
| T-8 | Opens one task for each person this hold stands on. | :874 | 10 | same | none | :957 | three-rows |
| T-9 | the record keeps your name and your sentence | :875 | 8 | same | none | :958 | three-rows |
| T-10 | Asking is free; acting signs your name. Sign in to open the last inch. | :880 (composed at :347) | 14 | same | none | :962 | term1-last-inch-no-seat |
| T-11..13 (409, API only) | DRAFT, not locked: a harm correction on this card is not yet made right (‹words›). / 'Not ours' would close the card over the people it names. / Nothing was written. | packages/spine/triage/ratify.py:459-463 | 15 (with one word) / 11 / 3 | inline prefix `DRAFT, not locked:` | none (docstring cites 147) | register :812 | term1-not-ours-refused-409 (the wire JSON; no console surface posts `/not-campus` at this tip) |

- **Refusals rendered in the last-inch row when they occur.** These are on the register's round-7 list (CHECKER_CHANGES.md:963-969), with no in-code DRAFT marker at the string. None was rendered.
  - correction.py:825-826 — 14
  - console_api.py:2260-2261, the 422 form with "—" — 15 tokens / 14 letter-words
  - correction.py:852-853 — 20
  - correction.py:858-859 — 11
  - correction.py:874-875 — 12
  - console_api.py:2269 "no such notice" — 3
- **API-only re-issue:** correction.py:249-251 — 14 tokens / 13 letter-words.
- **Locked, not under the mark:** the three seated lines at Holds.tsx:833, :838-839 and :844 (10/13/11). Ruling 267 locked them, the mark is off, and they are carried at term1 SHEET-DRAFTS.md:11-15.

### 2.3 AC-16 (`d24978d4f`)
None of these has a web caller at this tip: a grep of `web/src` for the ratify and route posts finds none. Each therefore reaches a person as a wire field.

| id | sentence | home | words | mark | ruling context | copy | frame |
|---|---|---|---|---|---|---|---|
| A-1/A-2 `UNJUDGED_RATIFY` | Answer whether this report implicates a person by ratifying again before the card routes. / Once it routes unanswered, only the campus shield officer or its named backup can place it. | packages/spine/api/console_api.py:1090-1093 | 14 / 16 | inline suffix `(DRAFT, not locked)` | ruling 266 (the field); words not minted | register :797, :865 | ac16-ratify-reply-unjudged |
| A-3 `OUTRANKED_NO` | Your answer is recorded, but an earlier answer says this report implicates a person, and that answer stands. | console_api.py:1102-1104 | 18 | inline suffix | ruling 277's option 1 text: "A DRAFT sentence will tell the operator their "no" did not govern." | register :864 | ac16-ratify-reply-outranked |
| A-4 `SHIELD_PLACEMENT_REFUSED` (409) | {actor} may not place this shielded card: only the campus shield officer or its named backup may. | packages/spine/route/apply.py:832-834 | 17 | inline suffix, plus comment :830-831 "Class 3: DRAFT until the founder's weekly lock" | none (F-2, decided by the hand under ruling 265) | **in no lock list**: it appears in the register only as red text (:773) | ac16-placement-refused-409 (actor = the fixture handle `dispatch.rivera`, :773) |
| A-5/A-6 activation (class 9 sheet line) | On a real campus no shield seat exists until the founder seats one: … so every elevated card there waits, unplaceable, until he seats both. / Seat the officer and the named backup before the first real report routes. | H `exchange/SHEET-DRAFTS.md:25`, under "DRAFT, not locked —" at :23; the same text at AC-16 CHECKER_CHANGES.md:839 | 48 / 13 | the sheet's own mark | class 9 of ruling 259 | H §3 | none (a sheet line, not a surface) |
| A-7 amendment | "…so every elevated card there waits, unplaceable, until he seats one of them." | H SHEET-DRAFTS.md:29 (17:38); the maker's dated line AC-16 CHECKER_CHANGES.md:840 (17:49) | 13 (after the ellipsis) | | | | |

### 2.4 The appeals (`3ccfd87c5`). Member pages; mark: each sentence `_drafted` with `DRAFT — not seated` (receipt_door.py:328-329), plus the page's one `DRAFT, not locked` (ride_back.py:809)

| id | sentence | home | words | ruling | sheet copy (appeals `exchange/SHEET-DRAFTS.md`) | frame |
|---|---|---|---|---|---|---|
| P-1 heading | If someone may be in danger, call 911 now | packages/spine/api/receipt_door.py:170 | 9 | none; class 3 | :50 | appeals-deflection-received, appeals-deflection-queued |
| P-2 | Your words suggest this could be an emergency. | :172 | 8 | | :51 | both |
| P-3 | Call 911, or Campus Safety at 555-0199 (demo) — a person answers, immediately. | :173-174 | 13 | | :52 | both |
| P-4 (new last line) | We received what you said, and the campus will see it too. | :175 | **12** | | :53 | appeals-deflection-received |
| P-5 (new last line) | We saved what you said, but it is still waiting in line. Do not wait for it. | :176-177 | **17** (12+5) | | :54 | appeals-deflection-queued |
| P-6 `covered` (5063 A1) | The person who checked found that our notice did reach you. | packages/spine/appeal.py:212 | 11 | **263** | :18 | appeals-receipt-held-covered |
| P-7 | The person who checked found that you should have been told, and that we did not tell you. | appeal.py:213-214 | 18 | 263 | :19 | appeals-receipt-held-should_have_been |
| P-8 `correctly_not_covered` (5063 A1) | The person who checked found the problem was not where you were, so no notice went to you. | appeal.py:215-216 | 18 | 263 | :20 | appeals-receipt-held-correctly_not_covered |
| P-9 | We no longer keep the record that would show what happened, so we cannot say more than this. | appeal.py:217-218 | 18 | 263 | :21 | appeals-receipt-held-record_expired |
| P-10 D12 widened | Anyone with this link can see this page and contest in your name, so keep it to yourself. | receipt_door.py:160-161 | 18 | 261 | :32 | every appeals-receipt-* page |
| P-11 | Anyone with this link can see this page, so keep it to yourself. | :164-165 | 13 | | :35 | appeals-appeal-own-page |
| P-12 | What is wrong with how this was handled? | receipt_door.py:179; web/src/ReportPage.tsx:263 | 8 | 261 | :41 | appeals-receipt-*, appeals-member-contest-form |
| P-13 | Say this is wrong | :180; ReportPage.tsx:274 | 4 | 261 | :42 | same |
| P-14 `HELD` | You said this was wrong. A named human holds that. | appeal.py:187 | 10 (5+5) | 252 | not a line in either sheet file (:25 says it "already exist[s]") | appeals-receipt-held-*, appeals-member-contest-held |
| P-15 `UNHELD` | You said this was wrong. | appeal.py:188 | 5 | 252 | same | appeals-receipt-unheld-unanswered |
| P-16..19 `ANSWERED` + `OUTCOME_WORDS` | Answered: you were covered. / Answered: you should have been covered, and a correction follows. / Answered: you were correctly not covered. / Answered: the record has expired under ‹policy›. | appeal.py:194-202 | 4 / 10 / 6 / 7 (8 rendered) | 252 (round 5b) | **in neither sheet file** | appeals-receipt-held-* |

- **Mark on the member-page contest form:** ReportPage.tsx:276. **Mark on the reply words:** :255.
- **Ruling 267 deferred the why-not sentences.** Its text says they "join next week's frames".

### 2.5 MB-1 (`db89321a7`)
- **Marks:** each draft `DRAFT — not seated` (ruling 69), plus the page's `DRAFT, not locked`.
- **Rulings:** 144 (the receipt door) and 100 (TITLE, REFUSED, UNAVAILABLE).
- **Sheet copy:** none (the branch has no SHEET-DRAFTS).
- **Frames:** `mb1-receipt-<key>`, rendered with the slot unfilled so the draft shows.

| id | home (receipt_door.py) | sentence | words |
|---|---|---|---|
| M-1 received | :108-109 | We have your report. It is with the campus. This page will say what happens next. | 16 (4/5/7) |
| M-2 unrouted | :110-111 | We have your report. The campus has not yet decided who will handle it. A person will look at it next. | 21 (4/10/7) |
| M-3 routed | :112 | Your report has been given to the people responsible for it. | 11 |
| M-4 done | :113 | The work you reported has been recorded as done. | 9 |
| M-5 closed_verified | :114 | Your report is closed. The fix held. | 7 |
| M-6 closed_unverified | :115-117 | Your report is closed. We could not confirm the fix with anyone. If it has not been put right, tell us again. | 22 (4/8/10) |
| M-7 not_campus | :118 | If you think that is wrong, report it again and say why. | 12 |
| M-8 reopened | :119-120 | Your report was opened again. We do not know yet what happens next. | 13 (5/8) |
| M-9 unknown | :121-122 | The campus has your report, but this page cannot say where it is now. | 14 |
| M-10 D11 | :124 | You do not need to report it again. | 8 |
| M-11 D12 | :125-126 | Anyone with this link can see this page, so keep it to yourself. | 13 |
| M-12 TITLE | :74 | Report status | 2 |
| M-13 REFUSED (page mark only) | :75-77 | This link does not open a report here. Check that the whole link was copied. To tell the campus about a problem, make a new report. | 26 (8/7/11); frame mb1-receipt-refused |
| M-14 UNAVAILABLE (page mark only) | :78 | This page cannot be shown right now. Please try again later. | 11 (7/4); frame mb1-receipt-unavailable |
| M-15 | web/src/ReportPage.tsx:195-196 | Keep this link to see what happens to your report. We cannot give it to you again. | 17 (10/7); `DRAFT — not seated`; frames mb1-member-admitted-receipt-link, mb1-member-deflection-receipt-link |
| M-16 | ReportPage.tsx:197 | Your report's status | 3; link plus `DRAFT, not locked` :198 |

`REENTERED_TRIAGE` (:84-88) is moved from main (`app.py:392`), not new, and was not rendered.

### 2.6 Other worktrees whose tips carry the mark (enumerated; not rendered)
- **EM-1 re-cut** `a947eb415`: W-1 to W-8 are locked by ruling 267; the mark comes off at landing. Their frames already exist in H at `exchange/session-2026-10-11-claude/renders-5096/shots/`.
- **FD-1 web** `3c75e9caf`:
  - `web/index.html:15` puts the page mark beside the served safety header. Its 23 words are main's SafetyLine words (main SafetyLine.tsx:11-14).
  - `index.html:24-35` is a script-less fallback under `DRAFT — not seated`: "If someone may be in danger" (6); "Call 911 now. Then, if you can, call Campus Safety at 555-0199 (demo). A person answers those numbers." (18); "This page works without scripts. Tap a number to call. To report something that is not an emergency, call Campus Facilities at 555-0100 (demo)." (24).
  - `SafetyLine.tsx:16` is the SafetyFrame's mark.
  - `ReportPage.tsx:207-212`: the "We could not confirm that your report was received. …" banner (40 words).
  - `ReportPage.tsx:218-221`: "Received. Your report is on the record under reference ‹8 chars›. Keep this reference for your records." (17).
- **FD1c** `4f2bc6c99`: `packages/spine/api/member_front_door.py:47` `MARK`, placed on every native page (:244, :255), covers 33 strings and 368 words by `wc -w`. Per-string counts are in `LB/other/fd1c-counts.tsv`; transcriptions were checked against the module's AST, and 32 of 33 match as literals. The one that does not (HELP) differs only by a paragraph break.
- **QG-1r** `1425c79a0`: `web/src/console/ConsoleShell.tsx:201` marks the signed-out sign-in card as a screen. It adds no new sentence: the card's words are main's (main ConsoleShell.tsx:173-236).

### 2.7 On main (`a2eed0dfb`), inherited by every tip
- **Ledger cutoff form** (`web/src/console/Ledger.tsx:363`, a screen mark). Its words:
  - :338 — 15
  - :364 "Recorded on or before" — 4
  - :369-370 — 20
  - :373 "Apply cutoff" — 2
  - :376 "Return to current ledger" — 4
- **No lock of the cutoff form found.** `grep -il cutoff exchange/RULINGS_*.md` matched no file. `exchange/SETTLEMENT-REGISTER-2026-10-01.md:833` lists door 4723's word advisories as "F3 — operator screen (147)".
- **Ride-back page** (`packages/spine/ride_back.py:120`, :809): a page mark only. Its sentences are his seated §1 words (:77-113), so no sentence of it waits.

### 2.8 H's `exchange/SHEET-DRAFTS.md` (29 lines, sha256/16 `1c382c3ba57f9994`) and the two branch copies
- **H's three sections:**
  - §1, the wire's four names (:5-13), and §2, the mind's key (:15-19): class 9 paste lines, **not** under the DRAFT mark.
  - §3, AC-16's activation sentence (:21-29): under "DRAFT, not locked" (:23), with the 17:38 amendment at :29.
- **TERM-1 copy** (35 lines, `8be8cb4f929717da`): "three seated lines, ruling 267" (:7; mark off) and "fourth reason word, ruling 273" (:25).
- **Appeals copy** (54 lines, `31cd03d81fd0b307`): "seated why-not sentences, ruling 263" (:10) and "deflection page" (:44).
- **Neither J6, AC-16 nor MB-1** has a branch copy.

## 3. Frames
- **Count:** 80 PNGs, 40 pages × 2 widths, all in `LB/frames/` (11 MB). Every page reported "(no console errors)": 40 at 1280 and 40 at 375 (`LB/chain-1280.log`, `LB/chain-375.log`).
- **Command:** `$B chain < chain-<w>.json`, with viewport 1280x900 or 375x812 at `--scale 2`. Pages were served by `python3 -I -m http.server 8116 --bind 127.0.0.1 --directory LB/pages`, stopped with `$B stop`, and the server was killed by its PID (45754, from `lsof -t -i :8116`); the port was then closed.
- **How each kind was made:**
  - **Console and member pages:** vitest captures. A copy of each branch's own test file had a capture appended (`LB/scripts/*.capture.tsx`); I checked the J6 copy's prefix byte-equal to its fixture file with `cmp`. Each capture runs the real component over the fixture, and the DOM was wrapped with the branch's own sheets (`LB/scripts/build.py`, after maker 5096's harness).
  - **Runs:** J6 `Tests 9 passed | 44 skipped`; TERM-1 `3 passed | 77 skipped`; MB-1 `2 passed | 33 skipped`; appeals `1 passed | 2 skipped`.
  - **Server pages:** rendered by the export's own `receipt_door` (`LB/scripts/server_pages.py`).
  - **Wire frames:** JSON composed from AST-read constants (`LB/scripts/wire_frames.py`).
  - **Mark counts per page** are from `LB/scripts/pin.py` (for example j6-composed carries `DRAFT, not locked` ×2 and term1-last-inch-three-rows ×3).
- **Each frame:** bytes at 1280 (px) | bytes at 375 (px).
  - ac16-placement-refused-409: 46495 (2000x1406) | 36094 (750x1624)
  - ac16-ratify-reply-outranked: 61951 (2000x1406) | 45584 (750x1624)
  - ac16-ratify-reply-unjudged: 76759 (2000x1406) | 56289 (750x1624)
  - appeals-appeal-own-page: 78245 (2000x1406) | 56374 (750x1624)
  - appeals-deflection-queued: 120435 (2000x1406) | 86267 (750x1624)
  - appeals-deflection-received: 118404 (2000x1406) | 84368 (750x1624)
  - appeals-member-contest-form: 307255 (2000x1486) | 316982 (668x1999)
  - appeals-member-contest-held: 296553 (2000x1406) | 159626 (750x1900)
  - appeals-receipt-held-correctly_not_covered: 174473 (2000x1406) | 123664 (750x1624)
  - appeals-receipt-held-covered: 163987 (2000x1406) | 115438 (750x1624)
  - appeals-receipt-held-record_expired: 186561 (2000x1406) | 132331 (750x1624)
  - appeals-receipt-held-should_have_been: 181031 (2000x1406) | 126794 (750x1624)
  - appeals-receipt-held-unanswered: 140940 (2000x1406) | 100215 (750x1624)
  - appeals-receipt-unheld-unanswered: 134487 (2000x1406) | 95803 (750x1624)
  - j6-composed: 339729 (2000x1416) | 295211 (569x2000)
  - j6-handoff-task: 251810 (2000x1406) | 291300 (728x2000)
  - j6-late-render: 174950 (2000x1406) | 109402 (750x1624)
  - j6-other-channel: 91171 (2000x1406) | 44881 (750x1624)
  - j6-refusal-in-row: 352909 (2000x1406) | 431136 (727x1999)
  - j6-web-contact-attempted: 288323 (2000x1406) | 318789 (708x2000)
  - j6-web-engaged-no-seat: 177696 (2000x1406) | 114487 (750x1624)
  - j6-web-engaged-open: 253741 (2000x1406) | 167343 (750x1678)
  - j6-web-engaged-young: 158718 (2000x1406) | 99677 (750x1624)
  - mb1-member-admitted-receipt-link: 266144 (2000x1406) | 139991 (750x1718)
  - mb1-member-deflection-receipt-link: 359063 (2000x1406) | 193575 (750x1624)
  - mb1-receipt-closed_unverified: 91039 (2000x1406) | 65185 (750x1624)
  - mb1-receipt-closed_verified: 74118 (2000x1406) | 52752 (750x1624)
  - mb1-receipt-done: 78249 (2000x1406) | 54485 (750x1624)
  - mb1-receipt-not_campus: 92095 (2000x1406) | 66312 (750x1624)
  - mb1-receipt-received: 99824 (2000x1406) | 73065 (750x1624)
  - mb1-receipt-refused: 73056 (2000x1406) | 49771 (750x1624)
  - mb1-receipt-reopened: 97619 (2000x1406) | 70321 (750x1624)
  - mb1-receipt-routed: 94115 (2000x1406) | 68347 (750x1624)
  - mb1-receipt-unavailable: 56520 (2000x1406) | 40041 (750x1624)
  - mb1-receipt-unknown: 83753 (2000x1406) | 59874 (750x1624)
  - mb1-receipt-unrouted: 103721 (2000x1406) | 74961 (750x1624)
  - term1-escalation-opened-on-request: 165033 (2000x1406) | 102565 (750x1624)
  - term1-last-inch-no-seat: 104609 (2000x1406) | 54798 (750x1624)
  - term1-last-inch-three-rows: 345704 (2000x1558) | 243459 (503x1999)
  - term1-not-ours-refused-409: 54791 (2000x1406) | 42111 (750x1624)

## 4. Open questions for his lock that the doors raised
1. **TERM-1's apostrophe.** Both forms are 12 words.
   - As set: "A named seat opened this person’s last inch and gave the reason." It is U+2019 (bytes `e2 80 99`) at lexicon.ts:429, at Escalations.test.tsx `DRAFT_WHY`, at term1 SHEET-DRAFTS.md:29 and on the rendered page.
   - As ruled: "A named seat opened this person's last inch and gave the reason." It is U+0027 at RULINGS_2026-10-13.md:41 and in the migration 0129:13 comment.
   - Door 5084 r5 (`floors/DOOR-TERM1-c-r5-5084.md:31-33`): "These are the words as ruled, set in the file's glyph." Its A4 (:102) asks that the frames and the paste line carry `’` explicitly.
2. **`OUTRANKED_NO` promises no shield state.**
   - By design (console_api.py:1099-1101) it says "that answer stands" and nothing about what follows.
   - Door 5028 r5 asked for this sentence (A2, `DOOR-AC16-a-r5-5028.md:179-182`) and named the cost: the card stays elevated, its notice undrafted and its work order withheld until a shield seat places it (A3, :183-186).
   - His lock decides whether the operator reads that cost.
   - No door has read round 6 (AC-16 CHECKER_CHANGES.md:904: "Neither has run on round 6").
3. **The activation sentence's "both".**
   - As drafted (H :25): "until he seats both".
   - Door 5029 r5 A3 (`DOOR-AC16-b-r5-5029.md:143`): either active seat places a card.
   - H's 17:38 amendment (:29) and the maker's 17:49 dated line (AC-16 :840) both give the mechanism's form, "until he seats one of them". The wording is his.
4. **J6's mark condition is deferred to the re-cut onto the landed EM-1.**
   - J6 register :1265; door 5042 r6 A3 (`DOOR-J6-c-r6-5042.md:142`).
   - J6 still marks every texted row, including EM-1's locked W-1 to W-8. Frame j6-composed shows the texted W-1 row under "DRAFT, not locked".
5. **Door 5063's A1 pair.**
   - `covered` (P-6) "asserts delivery", and `correctly_not_covered` (P-8) "gives one reason for every case".
   - The door's example: "found that the notice was not meant for you, so it did not go to you" (`DOOR-APPEALS-a-r6-5063.md:135-138`; appeals register :1500-1504).
6. **Door 5042, still open.**
   - r6 A2: "has shown" means the sealed showing. An alternative of 16 words: "Once a page has confirmed it showed a better door, no further attempt is recorded here." (`DOOR-J6-c-r6-5042.md:136-140`).
   - r5 A2: the 409s are capitalised sentences, while the act's other refusals are lowercase fragments (J6 register :1209; r6 :143).
   - r4: R4-2 and R4-7 share one clock phrase, so "a decision on either word reaches both" (`DOOR-J6-c-r4-5042.md:155`).

**Mine, not a door's** (from the bytes above):
7. `SHIELD_PLACEMENT_REFUSED` (A-4) is under the mark but in no lock list.
8. J6-5 (R4-3) is byte-identical to W-1's third sentence (Holds.tsx:411-412 and :443-444), which ruling 267 locked. EM-1's locked W-2 to W-8 also render on J6's web rows, which were not in the frames he locked.
9. The deflection heading and first two sentences render **unmarked** on main's member deflection (main ReportPage.tsx:212-216). On the receipt page they are DRAFT, and the heading there carries only the page mark.
10. `HELD`, `UNHELD`, `ANSWERED` and `OUTCOME_WORDS` render under `DRAFT — not seated` on her receipt page but are in neither sheet-drafts file.
11. FD-1 and MB-1 rewrite the same "Received." banner differently:
    - FD-1 (ReportPage.tsx:218-221 at `3c75e9caf`) shows a reference.
    - MB-1 (:167 plus the link) removes it, and its W1 asserts that no id is shown.
12. The appeals' "Not received. Please try again." (ReportPage.tsx:250) is new member text with no per-sentence mark.
13. **Ruling 259 class 3's two-review rule.** Ruling 267 already deferred J6's sentences and the why-not sentences once.

**Counts a record states that differ from `wc -w`:**
- TERM-1's "Eleven" (term1 SHEET-DRAFTS.md:31; CHECKER_CHANGES.md:1066) is 12. It is already corrected by dated lines (:35; :1079, :1091).
- TERM-1 register :872 says "(14)" for the "—" spelling, which `wc -w` counts as 15 (14 letter-words).
- Every other stated count I checked matches: R5-3, R6-1, R4-1..R4-7, round 7, AC-16's 14/16/18, and the appeals' 9/8/13/12/17/11/18/18/18/18/13/8/4.

## 5. Not rendered or not established
- **No backend ran.**
  - The AC-16 replies and TERM-1's 409 have no console surface at their tips. Their frames are the wire JSON as Chromium shows it: bytes, not a screen.
  - Not rendered: R4-7 (API only), TERM-1's in-row refusals, MB-1's `returned` page, and FD-1, FD1c and QG-1r.
- **Rendering ceilings:**
  - Console frames are light only (the browser's preference). The member app rendered its own dark tokens.
  - The named fonts are not loaded.
  - gstack caps the long side at 2000 px, so the 1280 frames are 2000 px wide and long 375 frames are scaled down (for example 503x1999). This matches `renders-5096`.
- **Not established:**
  - Whether any of these words already sit on his walled sheets (unread by law).
  - Whether the ledger cutoff form was locked anywhere outside the rulings files.

## 6. Slips, disclosed
1. **A stray file outside the scratch root.** One command redirected `git grep` output (product paths at `3c75e9caf`; no walled path) to `/tmp/claude-501/x` (515 bytes). I removed it at 18:08.
2. **The browser wrote into H.** gstack browse keeps its state in `<cwd>/.gstack/`, and the shell's cwd is H. My run appended to H's pre-existing `.gstack/`: `browse-audit.jsonl`, `browse-daemon.log`, `browse-network.log`, `claude-available.json` and `.gitignore`, modified 18:14–18:15. The directory existed since 2026-10-12, ignores itself, and `git status --porcelain` in H printed nothing. I did not delete those logs, because they hold the hand's earlier entries.

Everything I produced is under LB:
- `sentences.psv` and `counts.tsv`
- `scripts/`, `capture/`, `pages/` and `frames/`
- `other/fd1c-counts.tsv`
- `H-SHEET-DRAFTS.md`, a copy of H's file
- the chain JSON files and logs
