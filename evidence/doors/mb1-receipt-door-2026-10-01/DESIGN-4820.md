*Saved by the orchestrator from design door 4820's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DESIGN DOOR 4820: MB-1's two member surfaces (the receipt's status page and the web receipt's link paragraph) at `c9d9b1cc26536a7b36501d8d67e0cf443e8c2131`

## Basis
- **Clock** (`date`, IST): started Thu Oct 1 07:30:13 and closed 07:42:25.
- **Model and effort.** Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined. I spawned no agent, built none of this unit, pushed nothing and used no network or `gh`. I did not read doors 4818 or 4819.
- **What was judged.** The diff `git diff 604cfc7d c9d9b1cc -- web/ packages/spine/api/receipt_door.py packages/spine/api/app.py`, which touches `receipt_door.py` (+297), `app.py` (+53 −67) and `ReportPage.tsx` (+23 −4). The three commits are `ee9df716f`, `99de2f643` and `c9d9b1cc2`, on `604cfc7d1`.
  - I read it in my own detached worktree `S/4820/wt`, made from W2's object store with the brief's exact command. That worktree is now removed.
  - Both `web/package-lock.json` files hash to `b30a76703eeea7bfed2cfbe86d07b469f69c5982fbf2c4df32f0d558372310ad`, so I copied `web/node_modules` from 4721's tree.
- **What I read in full:**
  - the brief;
  - THE_HANDOFF §8 with §8.8;
  - the diff and `ride_back.py` (`SAFETY` :116, `DRAFT_MARK` :120, `_place_of` :321-339, `_html` :800-809, `page`/`thanks` :812-843);
  - `ReportPage.tsx` whole, `tokens.css` whole, `router.tsx` (root header), `SafetyLine.tsx`;
  - the a11y suite's `at()` (:49-55), the axe loop (:307-330) and W1/W1b (:577-658);
  - `test_member_door.py`'s header, M1 and M2;
  - `SEATED_SENTENCES_2026-09-24.md` whole;
  - rulings 69, 100, 112, 137, 144, 147, plus 187 in C;
  - PR-146, PR-187 and PR-189 in `PRESUMED_RULINGS.md`;
  - PLAN-V2 (§0, §1.4-§1.8, §2, §3, §6-§8, the founder list), door 4740's `V2-RECHECK-REPORT.md` (A1, A7, A12, A15, A16), and the builder's (4795) and witness maker's (4766) reports;
  - `design/ACCESSIBILITY_MATRIX.md` (surface table, rows M, N, 1.3.1, 1.4.3, 2.4.4, 2.5.x, 3.1.1, 4.1.3).
- **The applicable law, stated.** No member design law is locked.
  - `design/` holds only `ACCESSIBILITY_MATRIX.md` and `console/`. `design/console/DESIGN.md` is operator law.
  - Ruling 147's letter gives member pages "one design round first … Functional work never waits on either". The hand's reading of 147 adds: "Until he has chosen, member pages are built functional and accessible on the existing tokens and carry the same mark."
  - **So the web paragraph is judged against `web/src/tokens.css`** (the member palette "DERIVED from the Libration Design System lineage", tokens.css:1-5).
  - **The status page is judged against the ride-back page's precedent.** `ride_back._html` is "the page shape `api/app.py::_notice_html` set (D-3)" (ride_back.py:801). PR-146 records its no-token server shape as door 4689's A13, put to the founder: "the reporter's page is server-rendered and uses none of the member tokens, which his design round covers".

## 1. Derived, not invented
**The status page is derived exactly.**
- `_page` (receipt_door.py:268) is `ride_back._html(TITLE, _p(ride_back.SAFETY), <h1>TITLE</h1>, *said)`. The shell, its one inline style `font:16px/1.5 system-ui;margin:2rem auto;max-width:34rem` (ride_back.py:807-808), `lang=en`, charset, viewport, the escaped `<title>` and the closing `<p><small>DRAFT, not locked</small></p>` all come from the same function. They are not a copy, so they are byte-identical by construction.
- `grep -n "style\|class" receipt_door.py` prints only `187:class Status(NamedTuple):`. **MB-1 adds no style attribute, no class and no colour**, so it reuses PR-146's A13 exactly and adds nothing to it.
- My render of all 16 pages (14 states plus refused and outage, fictional slots only) printed `style_attrs=1 class_attrs=0` for every page. The one is the shell's body style.
- **The only element the ride-back pages lack is `<h1>`.** That is the D-3 shape `_html` names as its source: `_notice_html` opens `<h1>Campus notice</h1>` (app.py:1285), and `_email_stop_html` opens `<h1>{title}</h1>` (app.py:1419). It uses user-agent styling. It is composition of the precedent, not new visual language.
- `<p>` and `<small>` are the shell's own elements.

**The web paragraph is derived.**
- `ReceiptLink` (ReportPage.tsx:192-201) is a bare `<p>` holding text, `<small>DRAFT — not seated</small>`, `<a href={`/r/${receipt}`}>` and `<small>DRAFT, not locked</small>`. It has no `className` and no `style`.
- The link takes `a { color: var(--lb-accent); }` and `a:focus-visible` from tokens.css:28 and :40-43. The text takes the inherited `--lb-text`.
- `<small>` has no rule in tokens.css; console `small` rules are scoped `.console …`. So it is the user-agent default, the same element the server shell uses for the mark.
- **Placement.** In the banner it sits inside the existing `.banner.banner--ok` (ReportPage.tsx:166-169) inside `#report-status` (`role=status`, `aria-live=polite`, :143-149). In the deflection it sits at the foot of `main.deflection` after the `.dim` paragraph (:255).
- Measured in jsdom with my scratch harness: `p class=- p.parent=DIV.banner banner--ok` and `p.parent=MAIN.deflection`; the link `class=-`.
- **No new class or token is introduced.**

## 2. The words
**Seated, byte for byte.** `S/4820/words.py` reads `SEATED_SENTENCES_2026-09-24.md` §3's table rows and compares them. Verbatim output:
- `received byte-equal: True` · `routed byte-equal: True` · `done byte-equal: True` · `closed_verified byte-equal: True` · `closed_unverified byte-equal: True`.
- `not_campus is the row's first sentence: True | row's second sentence: If you think that is wrong, you can ask for it to be looked at again.` That second sentence is withheld under PLAN-V2 F-2, which is his fork, and D8 follows it.
- `SAFETY is seated §1's first sentence: True`.

**Drafts, each followed by "DRAFT — not seated".** Every key of `DRAFTS` is rendered through `_drafted` (receipt_door.py:254-255).
- That covers D2 (received), D3 (unrouted), D4, D5, D6, D7, D8 (not_campus's second paragraph), D9 (reopened), and D10 (unknown, also used for `merged` at :131).
- D11 and D12 (`NO_NEED_TO_REPORT_AGAIN`, `ANYONE_WITH_THE_LINK`) go through `_drafted` too (:284-286).
- On the web, D15 is followed by `<small>DRAFT — not seated</small>` (ReportPage.tsx:195-196).
- Drafts reach only a fictional campus. `_STATUS` joins `spine.tenants t … AND t.synthetic`, so a non-fictional campus gets the refused page. `create_report` mints only `if synthetic` (app.py diff). M4 (`test_a_REAL_campus_gets_NO_draft_words`) is green.

**His to strike, under ruling 100.** `TITLE`, `REFUSED`, `UNAVAILABLE` and `REENTERED_TRIAGE` sit under the header `# ── THE HAND'S WORDS, UNDER RULING 100 (any campus; his to strike or amend) ──` (receipt_door.py:64). The module docstring repeats it. PR-187 records "the refusal page's words are the hand's" and leaves "the refusal and outage sentences, his to strike" with him.

**"Your report's status".** This is the link label, named in PLAN-V2 §3 with D15. It has no mark of its own (see A3).

**"Keep this link to see what happens to your report."** True. The link opens that report's status as it moves; M1 walks it from POST to `resolved` green.

**"We cannot give it to you again."** True of this tree.
- `receipt_door.token` has exactly one product caller, `create_report` (app.py:639).
- The receipt travels only in that one POST answer; no route returns it again.
- The SPA keeps it only in component state, so a reload or a back-navigation loses it.
- Its truth is tied to MB-2's absence (A4).

**Readability.** `PYTHONPATH=<wt> python3 -B -P -m unittest -v packages.spine.tests.test_readability_floor` gave `Ran 4 tests in 0.024s` / `OK`, exit 0. The module resolved to `<wt>/packages/spine/tests/test_readability_floor.py`, which I printed.
- **The floor's own extractor over the member surface** (`_surface_sentences`, non-`console/`):
  - at the tip: `member sentences=44 short=42 pct=95.4545`;
  - at the base (`604cfc7d`'s `ReportPage.tsx` substituted, other member files unchanged by the diff): `base member sentences=40 short=38 pct=95.0000`.
  - Both match the builder's 40 → 44 and 95.00 → 95.45 %.
  - The four added extracted sentences are "Keep this link to see what happens to your report." (10 words), "We cannot give it to you again." (7), "DRAFT — not seated" (4) and "DRAFT, not locked" (3).
  - The two over-20 sentences (32 and 22 words) are the incumbent queued-banner and queued-deflection lines, not MB-1's.
- **The server page is outside the floor's reach** (it scans `web/src/**/*.tsx` only). By the floor's `_sentences` over every receipt_door constant: `sentences=43 over20=0`. The longest is REENTERED_TRIAGE's 18. M6 asserts the same and is green.

## 3. The mark
- **Server pages.** "DRAFT, not locked" appears once on every page, through `_html`. My render printed `marks=1` for all 16 pages: every state, `refused` and `unavailable`. It is plain `<small>` text in its own `<p>`, the last paragraph. No `aria-hidden` appears anywhere in the bytes.
  - It is witnessed by whole-page equality: `_page` in test_member_door.py:78-82 ends `ride_back.DRAFT_MARK`, compared as the whole `_page_texts` list in M1, M2, M5 and M7.
- **Web.** It appears exactly once, as text, beside the link.
  - My jsdom run over the full routed document printed `marks=1 drafts=1 hiddenMarks=0` for both the banner and the deflection.
  - It is witnessed by W1 and W1b (`expect(marks()).toBe(1)` at a11y.test.tsx:622 and :646; `toBe(0)` with no receipt at :634 and :656).
- **`npm --prefix <wt>/web test -- a11y`:** exit 0, `Test Files  1 passed (1)`, `Tests  33 passed (33)`. The four MB-1 lines all show ✓:
  - "W1: the admitted banner links /r/{receipt}, marked, with no id";
  - "W1: a report with no receipt gets no link and no mark";
  - "W1b: the deflection carries the same link at its foot";
  - "W1b: a queued deflection has no receipt, so no link and no mark".
- **`SPINE_TEST_WORKER=4820 … python3 -B -P -m unittest -v packages.spine.tests.test_member_door`:** exit 0, `Ran 6 tests in 20.802s` / `OK`, run 07:35:24 to 07:35:46 IST. All of M1, M2, M4, M5, M6 and M7 were `ok`.

## 4. A person's use: in distress, on a phone, with assistive technology
**The banner.**
- It tells her what the link is for ("Keep this link to see what happens to your report.") and that she cannot get it again.
- **It does not tell her the link is hers alone.** D12 ("Anyone with this link can see this page, so keep it to yourself.") is only on the status page (A1).
- It does not tell her how to keep it on a phone. The link navigates away in the same tab, and the status page never says its own address is the thing to keep (A2).

**The status page, from the bytes.**
- The order is: the safety line FIRST ("If this is an emergency, call 911 or campus safety now."), then `<h1>Report status</h1>`, the state in the seated words where the slots fill, D11 while open, D12, and the mark.
- **The place and role are a role word only.**
  - `_role` (receipt_door.py:208-219) selects `label FROM graph.nodes WHERE … node_type = ANY(ROLE_TYPES)`, with `ROLE_TYPES = ("duty_seat", "response_team", "org_unit")` (:143). That excludes `member_ref` and `external_maintainer` (0005_releases.sql:148-155), and the label passes `non_fictional_pii`.
  - On the living campus the role is the `duty_seat` "Loop Facilities". The handle `dean-rivera` (`living.SEAT`) and the node ids are on M1's absent list.
  - That the type filter holds is established **by reading only**. No witness drives a non-role owner (4766's and 4795's U2), which leaves it to the code doors.
- **The refused page** tells her what to do next in words: "Check that the whole link was copied. To tell the campus about a problem, make a new report." It gives no link to the report form (A6).
- **The outage page** ("This page cannot be shown right now. Please try again later.") is honest and names no id. Its log line names only the exception type (app.py diff; M7 green).

**Keyboard and screen reader.**
- The server pages have no focusable element and nothing to operate. Each has `lang=en`, one `<h1>` and a `<title>` ("Report status").
- Ruling 187's honest sentence is in the module docstring (receipt_door.py:33-34): "The page is English (`lang=en`): a member's language on the record (ruling 187) is another unit's."
- **On the web,** the link's accessible name is "Your report's status", and focus moves to `#report-status` after submit (measured `focus=report-status`), so Tab reaches the link next. In the deflection, focus stays on `BODY` (measured). That is the incumbent deflection's behaviour, not MB-1's.

**axe, jsdom, axe-core 4.12.1.**
- **Server pages** (`S/4820/axe_server.cjs`, over `receipt_door.render` with fictional "Loop Hall" and "Loop Facilities"): every one of the 16 pages printed `violations=region incomplete=color-contrast,landmark-one-main,page-has-heading-one passes=10`, and `total violations=16`.
  - `region`'s tags are `["cat.keyboard","best-practice","RGAAv4","RGAA-9.2.1"]`, a best-practice rule outside the WCAG A/AA set.
  - **The ride-back precedent has the same violation:** `rb_page.html violations=region …` and `rb_thanks.html violations=region …`, `total violations=2`. MB-1 inherits it from the shell and adds none (A5).
- **The report page with the receipt present** (`S/4820/axe/receipt.test.tsx`, the suite's `at('/')` pattern over the production router):
  - banner: `violations=[] incomplete=["color-contrast"] passes=24`;
  - deflection: `violations=[] incomplete=["color-contrast"] passes=17`;
  - `Tests  2 passed (2)`.

**Target size.** No 44px rule binds member pages.
- The only `min-height: 44px` is console law, scoped `.console` (console-shell.css:817, :828).
- WCAG 2.1's 2.5.5 is AAA, outside the matrix's 50 rows.
- The link is inline in a sentence, which both 2.5.5's and 2.2's 2.5.8 inline exceptions cover.
- Not measured, because jsdom has no layout (A7).

**Contrast, by the tokens used** (computed from tokens.css hex values; rendered contrast is not measured):

| pair | ratio |
|---|---|
| text and marks on `--lb-surface` | 14.47:1 |
| link `--lb-accent` on `--lb-surface` | 7.00:1 |
| text on `--lb-bg` (deflection) | 15.71:1 |
| link on `--lb-bg` | 7.59:1 |
| link against surrounding text | 2.07:1 |

The last pair is below 3:1, so the link's distinction rests on the user-agent underline, which tokens.css does not remove. The server page sets no colours.

**What a person in distress could misunderstand:**
- two governance marks inside her confirmation (A8);
- a link with no "how to keep it" (A2);
- that the link is shareable only after she opens it (A1);
- "campus safety" with no number on the server pages (A9);
- a refused page with no way to the form (A6);
- a white, unstyled page reached from a dark one (A10);
- on a phone, text that touches both screen edges (A11).

None of these is a false sentence, a missing mark or an invention.

## What the founder will see
**1. The report page after "Send report", fictional campus** (dark `--lb-bg`), top to bottom:
- the header's red-bordered standing line ("Emergency? Call 911 now, or Campus Safety at 555-0199 (demo). …");
- h1 "Report a campus issue";
- the dim fictional-session line;
- the form;
- the green-bordered banner: bold "Received." and "Your report is on the record."; then a paragraph "Keep this link to see what happens to your report. We cannot give it to you again." with small "DRAFT — not seated", the underlined blue link "Your report's status", and small "DRAFT, not locked".
- **The mark is the last thing in the banner, right after the link.** The paragraph's default margins add space at the banner's foot.
- **What is gone, on every campus:** the old "reference `xxxxxxxx`" and "A named person owns what happens next; you can ask about this report with that reference."

**2. The deflection with a receipt.**
- The header's standing line, the red h1 "If someone may be in danger, call 911 now", the two incumbent paragraphs and the dim fixed-rule paragraph.
- Then the same receipt paragraph at the foot, with the mark last.

**3. `/r/{receipt}`, the status page.** A white user-agent page in system font 16px/1.5, one column ≤34rem, tab title "Report status". In order:
- the plain paragraph "If this is an emergency, call 911 or campus safety now.";
- h1 "Report status";
- the state paragraph(s), per state (measured from my 14 renders):

| state | what the page says after the h1 |
|---|---|
| received | D2 + mark (S:50 when a place exists), then D11, D12 |
| unrouted | D3, D11, D12 |
| routed | S:51 ("Your report about Loop Hall has been given to Loop Facilities.") or D4, then D11, D12 |
| done | S:52 or D5, then D12 |
| closed_verified | S:53 or D6, then D12 |
| closed_unverified | S:54 or D7, then D12 |
| not_campus | S:55's first sentence, then D8, D12 |
| reopened | D9, D11, D12 |
| unknown and merged | D10, D12 |
| returned | REENTERED_TRIAGE, then D12 |

- last, the small "DRAFT, not locked".

**4. The refused (404) and outage (503) pages.** The same shell: the safety line, h1 "Report status", the REFUSED or UNAVAILABLE sentences, and the mark.
- These, with SAFETY and the mark, are the only words a holder can read on a campus that is not fictional. `status` returns None there, so even REENTERED_TRIAGE becomes fictional-only in practice.

**Do screenshots show the surfaces as derived and marked?** Yes. The web paragraph sits in the banner's existing look, and the server pages are visibly the ride-back and notice shell. Each shows "DRAFT, not locked" exactly once.

**What he may strike:**
- TITLE, REFUSED, UNAVAILABLE and REENTERED_TRIAGE (ruling 100, PR-187);
- D2–D12, D15 and the link label;
- S:55 shown as its first sentence plus D8 (F-2);
- the banner's removed clause;
- the server shell's visual (PR-146's A13).

## BLOCKING
**None.**

## Advisory
- **A1. The banner does not say the link can be read by anyone who holds it.**
  - D12 appears only on the status page, so she learns it after opening.
  - Ruling 144's door is a bearer link. A reporter who forwards or screenshots her confirmation is not told what that exposes: the place, the state and the owner role, but no person.
  - This is his to word. D12 could join D15 in the banner (13 words, under the floor).
- **A2. "Keep this link" gives no means of keeping it.**
  - The link opens in the same tab (no `target`), and the SPA keeps the receipt only in state, so Back returns a fresh form.
  - The status page never says its own address is the link to keep. D12's "keep it to yourself" means "do not share", not "save it".
  - On a phone this is the likeliest way she loses it, and "We cannot give it to you again" then holds.
- **A3. The link label "Your report's status" carries no mark of its own.**
  - "DRAFT — not seated" sits before it, after D15, and "DRAFT, not locked" after it. A reader cannot tell whether the draft mark covers the label.
  - The label is fictional-only and is named in PLAN-V2 §3 with D15. Unlike `TITLE` it is not listed among the hand's ruling-100 words in code.
  - Name it in his weekly batch.
- **A4. "We cannot give it to you again" is true until MB-2.**
  - The receipt is deterministic (HMAC over campus and report, receipt_door.py:148-158). A later unit that re-shows it, such as MB-2's code door, makes D15's second sentence false.
  - Under PR-187 (1)'s rule, that landing owes D15's correction.
- **A5. Every server page fails axe's `region` (best-practice): no `<main>` landmark.**
  - The ride-back pages fail it identically, so it is inherited from `_html`.
  - The a11y suite's own loop counts default best-practice rules on SPA routes, so the same check would refuse this page there.
  - A `<main>` inside `_html` moves the ride-back page too (door 4740's A12 coupling). That is his design round's, or a shared cure's, not MB-1's.
- **A6. The refused page says "make a new report" and gives no way to the form.**
  - None of the server pages links back to `/`. The same is true of S:54's "tell us again".
  - This is the precedent's shape; a link is a word and design choice for his round.
- **A7. The link is a small inline target on a phone.**
  - It is sandwiched between two `<small>` marks inside a sentence. That is lawful under the inline exception, and no member 44px rule exists.
  - A block-level or button-sized link is a design-round choice. Not measured (jsdom has no layout).
- **A8. The two governance marks read as statements about her report.**
  - "DRAFT — not seated" and "DRAFT, not locked" are announced inside the `role=status` live region with her confirmation. A frightened reader may take "DRAFT" to mean her report is not final.
  - This is lawful and required (rulings 69 and 147). It is fictional-only on the web, but "DRAFT, not locked" also appears on the refused and outage pages on any campus.
  - Worth seeing in his screenshots.
- **A9. The server pages' safety line names "campus safety" with no number.**
  - The SPA's standing line gives "555-0199 (demo)".
  - This is his seated §1 sentence, the same on the ride-back page, so it is his to amend.
  - It is also a plain paragraph with no emphasis, where the SPA shows a red-bordered box.
- **A10. The member journey changes visual language mid-step.**
  - From the dark-token SPA she lands on a white, unstyled page. A frightened person may doubt that the page is the campus's.
  - It is inherited exactly (PR-146's A13). Ruling 147's hand's reading says member pages are built "on the existing tokens", and the server shell uses none. Already his to judge; MB-1 adds no style.
- **A11. On a phone the server page's text touches both screen edges.**
  - By CSS reading of the shell's `margin:2rem auto;max-width:34rem` (ride_back.py:807-808): below a 34rem viewport the auto side margins compute to 0, and no padding is set. Not measured.
  - Inherited; for the design round.
- **A12. Screen-reader heading navigation skips the safety line.**
  - The `<h1>` follows the safety paragraph (PLAN-V2 §1.4's order, "safety first" for 1.3.2), so jumping to the first heading lands past it.
  - The linear reading order is right; heading navigation is the risk. This is a design-round question.
- **A13. The banner's removal reaches every campus.**
  - The reference fragment and "A named person owns what happens next; you can ask about this report with that reference" are removed for all reporters. A reporter on a campus that is not fictional now gets "Received. Your report is on the record." and no handle at all.
  - The removed clause was false (PLAN-V2 §0: no route accepted it), and removing it is the honest act. But it changes what a reporter is told, and the founder list in PLAN-V2 does not name it. Show it to him.
- **A14. The matrix row M is stale at `c9d9b1cc`.**
  - At this commit it still says "The narrow GET `/api/reports/{report_id}` exists". This commit deletes that route.
  - The builder's drafted rows M and 3.1.1 are uncommitted and owed in the landing (PLAN-V2 §4, D-14).
  - The draft files an implemented page under "M — missing". A surface code of its own, beside N and O, may read truer.
- **A15. ruling 144's recorded reading differs from the any-campus words.**
  - Ruling 144's recorded reading says "Every word a member reads at either door is drafted by the hand and seated by him (SR-5)".
  - The refused and outage words are shown on any campus, unmarked, as the hand's presumed reading under ruling 100 (PR-187).
  - This is lawful until struck. Name the difference to him with those words.

## Could not verify
- No real browser, phone or assistive technology was run. So the following are by reading only: rendered contrast (jsdom marks `color-contrast` incomplete), reflow and edge margins (A11), the link's target size (A7), and VoiceOver or TalkBack announcements of the live region.
- The role-type filter by a run: no witness drives an owner that is not a role node (U2). I established it by reading `_role` and the ontology types only.
- S:50's place-filled `received` branch: rendered by me from a constructed `Status`, but no lawful path in the tree reaches it (4766's stated gap).
- CI's Python 3.12: everything ran on Python 3.14.3.
- The deploy's real page headers beyond `_PAGE_HEADERS` (app.py:1326-1328), and the access log.
- Whether `web/dist`'s presence changes `/r/` serving in a deploy. I ran with no `web/dist`.

## Closure
- **Worktree.** Before removal, `git -C <wt> status --porcelain` showed 0 lines; the only ignored item was `web/node_modules/`, and HEAD was `c9d9b1cc26536a7b36501d8d67e0cf443e8c2131`.
  - Removed with `git -C <W2> worktree remove --force <S>/4820/wt` (exit 0). `git -C <W2> worktree list | grep -c "scratchpad/4820"` now gives 0.
  - A first `grep -c 4820` gave 2. Both were other worktrees at sha `574820f91`, not mine.
- **Container.** `spine-intake-test-pg-4820` was created and removed by `db_util` within the run. `docker ps -a --format '{{.Names}}' | grep -c 4820` gives 0. I touched no other container.
- **Written, only under `S/4820/`:**
  - scripts: `floor.py`, `floor_base.py`, `words.py`, `render.py`, `render_rb.py`, `axe_server.cjs`, `axe_rb.cjs`, and `axe/` (`vitest.config.mts`, `receipt.test.tsx`, and a `node_modules` symlink to the removed worktree's copy, now dangling);
  - inputs and outputs: `ReportPage.base.tsx`, `html/`, `html_rb/`, `a11y.log`, `axe_web.log`, `member_door.log`;
  - `S/4820/node_modules/`, the vitest cache that its run created.
- **Nothing written in any worktree.** No walled path was opened, and no search printed a walled line.
- **Harness refusals:** none. **Slips:** none. I used no `cd`, no `git stash` and no pipe that hid an exit status: each test's exit was captured from the command itself.

SAFE
