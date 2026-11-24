# The member-page round: judged for fidelity to what is his, and for what can be built

Judge: fidelity lens (one of three judges). Written 22 November 2026. I built none of the three variants. I changed nothing in `[home]`: I only read files there, ran no git command, and ran `node` with the `web` folder as its working directory only to load jsdom and axe-core. All data is the brief's fictional cast.

**Verdict on this lens:** variant 1 ("The page is a letter") is strongest, scored **8/10**. Variant 2 ("One thing, then the rest") scores **7/10**. Variant 3 ("Her copy of the record") scores **4/10**. The idea to graft into variant 1 comes from variant 2: its board column "What it stands on", one line per state.

---

## 1. What I ran, and what came back

All of my files are in `design/member/judge-fidelity/`, under `tools/`, `logs/`, `engine/` and `recheck/`.

| instrument | what it does | result |
|---|---|---|
| `tools/verify_register.py` | Checks every sentence of `check/words.json` against the repository file and lines it cites. | 151 of 170 found at their lines; 1 moved within its file (`S-SAFE`, derived at `ride_back.py:118`). 17 failed only because JSX or HTML tags sit between their words; I read each one in place (`web/index.html:9-36`, `web/src/ReportPage.tsx:265-311` and `:445-495`, `app.py:291-318` and `:1566`) and they are verbatim. `S-445-LOST` has no source in this tree (brief part 7, item 4). **I trust the register as an image of the tree.** |
| `tools/fidelity.cjs` (jsdom, no scripts run) | Checks every `data-w` element against the register by exact character match with white space collapsed (the brief's tool strips white space entirely, which is looser). Also checks every slot fill against the cast, every sentence mark beside what it marks, every sentence used outside the states part 2 names, every builder's word, every untagged string, every hidden name, every title, every quotation inside a register note, and the repository's own W-TEL and W-MARK rules (`web/src/a11y.test.tsx:859-924`). | V1: 1,167 sentence elements checked, **0 mismatches**, 0 slot fills outside the cast. V2: 1,108 checked, **0 mismatches**, 0 off-cast. V3: 1,184 checked, **0 mismatches**, 0 off-cast. Logs: `logs/fid-v1.json`, `fid-v2.json`, `fid-v3.json` and `logs/titles.tsv`. |
| The brief's `check/floor-check.cjs` | Re-run by me on each folder. | V1: FAIL 0. V2: FAIL 0. V3: FAIL 1 (M-27.a A-13: the standing line is pseudo-localised; the designer argues it as V-12). Logs: `logs/floor-v1.txt`, `floor-v2.txt`, `floor-v3.txt`. |
| `tools/css_law.py` | Applies the repository's own design-law helpers to each `member.css`. They are read from `packages/spine/tests/test_console_design.py` and exec'd, never imported, so no `__pycache__` is written into the tree. | See part 4. |
| `tools/engine-walk.mjs` (extended from `scratchpad/tools/browser-drive-proof.mjs`) | Runs Chrome Headless Shell 159 (HeadlessChrome/159.0.8154.6), one single-process instance per variant, over `file://`. Every state at **1280, 640 and 320 CSS px dark, and 320 px light**. Each run checks axe-core 4.12.1 (tags wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa, contrast included), sideways overflow and rendered target sizes. In dark mode it also walks the Tab path from the top of the page, checking order, the 2 px ring and 2 px offset, that the focused control is on screen, and that it is not covered. It saves a screenshot each run. | 1,912 runs: V1 648, V2 632, V3 632. **Overflow: 0. Controls under 24×24 px outside a sentence: 0. Tab problems: 0.** On every dark run of every variant the first Tab stop is `911`. Axe: V1 0 violations. V2 3 and V3 19 contrast violations, **all transient**: axe measured text in the middle of the 260 ms "rise" and "materialise" entry animations. I re-ran all 48 affected configurations with a 900 ms settle (`recheck/`) and they came back **0 violations**. Screenshots: `engine/shots/v1`, `v2`, `v3`, named `<state>@<width>-<scheme>.jpg` (320 dark is full page). |
| `tools/post-walk.mjs` | Tests whether the prototypes' POST forms reach their next state when opened from disk. | They do in V1, V2 and V3: M-13.a→M-13.b, M-20.a→M-20.b, M-24.a→M-24.b and M-23.a→M-23.b. |

**What this does not show.** One Chromium in single-process mode is not how a member's browser runs. WebKit, which an iPhone runs, was not checked, and neither was Firefox. No screen reader was run. Text at 200 per cent and user text spacing were not applied. No `tel:` link was followed to a dialler. No real network, server or database stood behind any page. The pages were opened as files: the API's own pages were not served, and the product's React report page was not built. Every engine and every throwaway profile folder I started has been ended or removed, and I started no server.

---

## 2. What all three share (none of it separates them)

- **Every seated and draft sentence is verbatim.** In all three, every placeholder (H-01 to H-31) has its exact bracket form wherever part 2 names it. Every one of the 46 R-points is marked somewhere in the variant. One refusal stays one page: the bodies of M-19.k, M-20.f and M-20.g are identical in each variant, and so are M-23.c and M-23.d (V3 differs only in white space).
- **All three wrap "campus safety", inside his seated `S-SAFE`, in a `tel:555-0199` link** on about 100 API pages (V1 101, V2 99, V3 98). His words are unchanged, but behaviour is added to a seated sentence, and the repository's own W-TEL rule treats a `tel:` link that shows no number as a failure (`a11y.test.tsx:875-881`). That test reaches web surfaces only, so it would not fire on these pages today. V1 marks this as V-08. V2 and V3 cover it under their R-14 notes.
- **All three put state words into the page `<title>`** (A-08 asks for a title that changes with the state). The title is the first thing a screen reader announces, and the brief's rule covers "text hidden from sight". In all three, the titles of the HIS-TO-WRITE states state the substance of his sentence:

  | state | V1 title | V2 title | V3 title | his sentence |
  |---|---|---|---|---|
  | M-24.i | "Signed in no longer" | "Your sign-in ended" | "Your sign-in has ended" | H-16 |
  | M-15.c | "opened too many times" | "wait" | "please wait" | H-02 |
  | M-24.e | "too many tries" | "Too many tries" | "please wait" | H-15 |

  The degree differs by variant (part 3).
- **Buildability gaps shared by all three:** every NOT BUILT state needs what part 2 names; every API page needs new markup and one stylesheet, where today `ride_back._html` writes an inline `style`; M-12.i needs #624's read (`appeal.py` reads `ORDER BY a.created_at DESC LIMIT 1`). Building M-07.b (the cure for #604, keeping the form while it sends) would make the a11y suite's "contest sending" drive time out, because it waits for the contest label to vanish (`a11y.test.tsx` SURFACES, `'contest sending'`). Its own test changes with that cure.
- **Telling M-03.j / M-07.f apart is the same work in all three.** These states separate a refused report from a lost reply. Doing it by reading the 422's `detail` needs the typeof-guarded reader and a new pinned row in `READER_SITES` (`test_console_lexicon.py:1226-1249`, which scans all of `web/src`). Reading the status code alone needs neither.

---

## 3. Findings, variant by variant (file · state · what)

### Variant 1 · "The page is a letter"

**Fidelity**
1. **Draft sentences in titles without their mark, and inconsistently.** In `pages/M-11.b`, `M-11.c`, `M-11.e`, `M-11.k`, `M-11.l`, `M-12.b`, `M-12.c` and `M-13.b` the title carries `D-ST-*` or `D-AP-*` with no "DRAFT — not seated". In `M-07.c`, `M-07.d`, `M-12.d` to `M-12.g` and `M-16.*` the title carries the mark in brackets. A screen-reader user hears the draft as final first. (TR-08/TR-09)
2. **Shortened and lower-cased fragments of his words in titles.** `M-07.e`: "we could not confirm that we received your request for review" (seated `S-445-LOST`, with its second sentence dropped). `M-03.h`: a fragment of `D-RP-FAILED`. `M-05.b` and `M-06.e`: a fragment of `P-DF-QUEUED`.
3. **Prototype descriptions leak into member titles.**
   - `M-25.c`: "Your record — A notice sent to her, with how far it got: the delivery's state is his to say, and never 'read'". `M-25.a`, `.b`, `.d` to `.h` and `M-22.b` are alike.
   - `M-21.a`: truncated mid-slot, "…recorded as done: [what wa".
   - `M-10.d`, `M-19.k`, `M-20.f` and `M-20.g`: "Link · what a person is told when a notice link", a truncated H-08 placeholder.
   - `M-12.j` "a contest past its clock" and `M-13.d` "a second contest while the first is open" state H-03 and H-05 in substance.
4. **`M-21.a` / `M-21.b`: the answers group's legend (and the h1) is `S-AS-ANSWERS`, not the question.** `S-AS-LEAD` stands outside the fieldset, against A-08's "a group of answers has its question as its legend". V2 and V3 put the lead in the legend.
5. **Untagged strings in message frames.** "Text message from the campus", "Email from the campus" and "Text or email from the campus" (`M-17.a`, `.c` to `.e`, `M-22.a`, `M-24.c`) carry no `data-w="NEW"` and are not in `WORDS.md`. This is bookkeeping, not his kind.
6. **Error edge.** Errors take a 3 px `--warn-text` inline-start bar (`member.css` `.err`). The candidate draws no such bar. It sits inside the warn register (attention earned by state) and fits R-08's meanwhile, but it is a small new atom with no mark.

**What it does right on this lens**
- Order follows ruling 252 on every receipt with a contest (contest before state: checked on M-12.b–M-12.i, M-13.b, M-13.g and M-26.g).
- One mark for the contest label and button, as `receipt_door._form` prints it.
- The seated `S-325-23/24/25` carry no mark.
- No unmarked reuse of a sealed token for a second meaning. No motion at all. Weights 500 and 600 only.
- No sentence of his kind was written on any page body. Its builder's words are 13, all routine.
- V-01 to V-10 mark every place it departs from the product.

**Buildability**
- Its report-page markup matches what the a11y suite asserts today: `#report-status` is a polite live region holding the link "Your report's status" and the draft mark; the raised guidance is a region named "If someone may be in danger"; one page mark sits in the banner; numbers are `tel:` links that show their number; the M-06.d retry keeps `disabled`, as `a11y.test.tsx:818` and `ReportPage.test.tsx:418` expect.
- The only test change is #604's.
- It puts script on one API-type page (M-26.c), where `focus.js` moves focus. Every API page is whole without script.
- Product changes it needs: V-01 (the report form is not repeated after "Received"), V-05 (keep the pre-script help in `#root` on a root failure: `web/index.html`, `main.tsx`), V-09 (Send never disabled), per-state titles on API pages (`receipt_door.TITLE` is one constant).
- Its board says what each state stands on **per screen, not per state**, which is weaker than rubric Q8 asks.

### Variant 2 · "One thing, then the rest"

**Fidelity**
1. **It writes H-08 in substance.** `pages/M-19.k`, `M-20.f` and `M-20.g` carry a visible builder's heading, "This link opens nothing here", above the H-08 placeholder, and the title "This link opens nothing". H-08 is "what a person is told when a notice link or a follow-up link opens nothing". R-35 licenses "the placeholder or the present sentence", not a builder's heading. (R-46's licence for a builder's heading covers M-10, not these.)
2. **`M-08.a` / `M-08.b`: the H-30 placeholder is dropped** for a bare, untagged "[campus resource]" slot. V1 and V3 show `[his sentence: the campus resource shown beside emergency help]`.
3. **H-07 ("before she sends a contest") appears only when the contest fold is open** (M-07.a, M-07.e, M-07.f, M-13.a). The same form folded on every other receipt state (`M-11.*`, `M-12.*`, `M-13.b`, `M-13.d`, `M-13.g`) has no placeholder before its button, against R-19's meanwhile.
4. **A sealed token is used for a second meaning without a mark.** `--struct-wash`, which "may speak only for machine-structural labels", is the uncertainty box `.unsure` (M-03.f, M-03.g, M-03.h, M-06.c, M-06.d, M-07.b, M-19.g). A 3 px `--ink-muted` bar is added, and the candidate draws no such bar.
5. **Folded facts are marked in place on one page only.** V-10 and V-11 (who approved, what the opening recorded) are marked on `M-19.a` only, while the same folds stand unmarked on `M-19.b`–`M-19.j`. V-16 (record entries folded) is marked on `M-25.a` only, though the folds stand on `M-25.b`–`h` and `M-22.b`. V-19 states the rule on the board.
6. **Titles.** Its V-20 declares "his sentence is used whole there", but whole drafts stand unmarked in titles (`M-07.c`, `M-12.b`–`M-12.k`, `M-13.b`, `M-13.d`, `M-13.g`, `M-16.*`), and some titles chain three sentences. Others are marked (`M-11.b`, `.c`, `.e`, `.k`, `.l`). `M-17.a` "The reply to her text" and `M-13.h` "Her browser's own error page" are prototype narration in a member's title.
7. **Marks.**
   - `M-07.b`: "Sending…" is tagged NEW (the register has `B-RP-SENDING`), and a "DRAFT — not seated" stands beside it, so the mark sits beside a builder's word.
   - On every contest form a second mark is added after the button, where the product prints one for both.
8. **`M-07.b` "Sending what you wrote. Keep this page open."** "Keep this page open" implies that closing loses her contest. That is borderline his kind (promise), and no record holds it.

**What it does right on this lens**
- Ruling 252's order is kept on every receipt with a contest.
- Its register is the most complete: 46 R-points and V-01 to V-24, each explained. Every fold of a fact is named as such (V-07, V-10, V-11, V-16), and folding her right to contest is put to him as V-01.
- No red, no teal anywhere.

**Buildability (its strongest side)**
- Its board gives **each state** a "What it stands on" line (served today, owed by a named issue, or needs new behaviour).
- On API pages it moves focus with the `autofocus` attribute, so **no script reaches a page the API writes** (scripts on 15 web pages only). Folds are `<details>`, whole without script.
- Test conflicts:
  - `M-06.d` keeps the retry focusable with `aria-disabled` instead of `disabled`, so `a11y.test.tsx:818` and `ReportPage.test.tsx:418` would need to change.
  - `M-03.f`, `M-03.h` and `M-05.a` have no `#report-status`, which the W-TEL "report failed" drive looks for. The id is trivial to add.
  - The code-first field order on M-24.b/M-24.d (V-24) is new.

### Variant 3 · "Her copy of the record"

**Fidelity: two findings are graver than anything in V1 or V2**
1. **It silently reverses ruling 252's order on every receipt with a contest.** On `pages/M-12.b`, `M-12.c`, `M-12.d`, `M-12.g`, `M-12.i`, `M-13.b` and `M-13.g`, the entry "Your report" (the state) comes first and the contests after. Ruling 252 says her page "leads with that contest, before any row below" (`receipt_door.py:62-66`; brief M-11 "The order today"), and V1 and V2 keep it. No register mark names the reversal: `REGISTER.md` has no entry about the order. This is the rubric's failing mark for Q7: "A register point settled without a mark: the variant quietly chose."
2. **`M-19.f` (withdrawn, and its "rejected" alternate) says the notice is still valid.** It prints `P-NP-IS-VALID`, "This notice is valid until ⟨date and time⟩." The product prints `P-NP-WAS-RECORDED`, "Its recorded expiry was {expiry}.", for every over-state (`app.py:1580-1589`: "never as a validity window that outlived the notice"). M-19's "Never" names "A validity that outlives the notice." The same page heads the banner with a designer's label, "never in effect", which contradicts the validity line beneath it. The label itself is a safety-kind claim (the `P-NP-*` lines are T-097 to T-109 safety) and is not his words. The screenshot `engine/shots/v3/M-19.f at 320-dark.jpg` shows it.
3. **A seated sentence stands under a draft mark.** On `M-11.i` and `M-12.h`, seated `S-ST-not_campus` and draft `D-ST-not_campus` share one paragraph ending in a single "DRAFT — not seated". The product prints them as two paragraphs, the seated one unmarked (`receipt_door.py:366-369`). (TR-08)
4. **The designer writes privacy and withholding statements on 42 receipt pages.** An entry "Not on this page · withheld" lists "Your own words.", "Any date or time." and "Any step before where it stands now." It is marked V-01/V-02, which say the reason is his, but the words are the designer's, on a privacy subject. "Any step before where it stands now" says withheld steps exist on every state, including a just-received report.
5. **More words that claim beyond the record.**
   - "not known yet" labels `D-ST-unknown` on `M-11.l`. The brief: that state "may never say so".
   - "Your reference" heads H-27 on `M-18.a`, asserting she holds a reference, which is what H-27 is his to say.
   - "Write what happened, then send." on M-26.b sits under his unwritten form (H-23).
6. **Titles reword his sentences throughout.** Examples:
   - `M-11.*`: "Report status: closed, the fix held"; "not yet given to anyone" (`D-ST-unrouted` reworded).
   - `M-20.b`–`e`: "Thank you — you answered Yes" (seated `S-RB-THANKS` cut and extended).
   - `M-12.c`: "your contest is not held by a named person" (draft plus a new claim).
   - `M-13.d`: "your contest is still open" (H-05). `M-26.e`: "your question waits in line" (H-24).
   - `M-08.b`: "your words may be gone".
7. **Alarm red is used, unmarked, for the notice anomalies** (`.state-banner.breakage`: `M-19.f`, `M-19.h`). It may be "truth of breakage"; that is the founder's call, and it is not put to him.
8. **Disclosed but contrary to its own notes.** `M-21.a`/`M-21.b` reuse the reporter's seated "Yes" and "No" (`S-RB-A-YES`, `S-RB-A-NO`) as buttons of the affected-sample question. V-10 marks this, but `NOTES.md` lists "split his seated answer line" under "What I would not do".
9. **Marked in some places, unmarked in others.**
   - Her report's words are echoed back on M-06.a–g with no V-04 mark there; V-04 is marked on M-04, M-05 and M-07.
   - The ledger's entry grammar is used for the report page, the emergency answer, the notice and the opt-out. Its "presumed" lean is used for "not known" (V-03, marked).

**Buildability**
1. **`member.js` loads on 100 API-written pages** (151 pages in all). `ride_back._html` defines the API page shape as "server-rendered, no script" (`ride_back.py:829-831`). The pages stay whole without it. Building them as drawn still adds script to that shell, or drops the focus-on-load behaviour that V2 achieves with `autofocus`. `M-13.h` explicitly needs script (V-08).
2. **The received result (`M-04.a`, `M-07.*`) is neither a live region nor `#report-status`.** It is a focused `<section>`. The repository's AC-7 tests ("moves FOCUS to the status region", "ANNOUNCES the async result in a live region whose text CHANGES") and MB-1 W1 (`status.contains(link)`, the mark inside the status) would fail against it as drawn.
3. **The thanks page needs data the thanks route does not have.** `M-20.b`–`e` show the question and her answer, but `ride_back.thanks()` takes no argument and `answer()` returns a bool (`ride_back.py:869-944`). The board calls these states "served today".
4. `M-06.d` uses `aria-disabled` (the same test conflict as V2).

**What it does right on this lens**
- Every sentence is verbatim in its element.
- R-21 and R-22 are handled exactly (an answered entry has no held sentence; order without dates).
- Its board gives a stand-on line per state.

---

## 4. The repository's design-law tests, applied to each sheet

The design tests (`test_console_design.py`) and the panel-sentence tests (`test_console_panel_sentences.py`) reach `web/src/console/` only, so **none of them would fire on a member page built anywhere else**. I applied their helpers to each `member.css` as if it were a console sheet:

| check | V1 | V2 | V3 |
|---|---|---|---|
| ledger lines in the repo's form (`@contrast-… >= n -- why`) | 0 of 30: the "-- why" is missing, so the repo parser reads no pairs | 0 of 46 | 0 of 56 |
| ledger arithmetic, by the repo's own resolver | all pass | all pass | all pass |
| colour literal outside a token | none | none | none |
| font-family other than `var(--ui)` / `var(--mono)` | none | none | none |
| raw font sizes, not written as `var(--fs-*)` | 44 (all on the ladder) | 14 rem values (all on the ladder) | 35 (all on the ladder) |
| tokens on `:root` | no (`.member`) | no | no |
| alarm spent | no | no | yes, unmarked |
| motion | none | 200 ms and 260 ms, sealed easing, reduced-motion block | 260 ms, sealed easing, reduced-motion block |

All three would need the same mechanical changes to live beside the console's sheet: "-- why" on each ledger line, and `--fs-*` rungs. Nothing in any sheet is off the sealed values.

---

## 5. Scores on this lens

| variant | score | what it rests on |
|---|---|---|
| 1 · The page is a letter | **8** | Fidelity: every sentence verbatim and marked as the product marks it; ruling 252's order kept; no token or atom silently re-meant; no sentence of his kind written on any page body. Buildability: the closest fit to the routes and to the a11y suite as it stands. It loses marks on its titles (unmarked drafts, shortened seated words, prototype descriptions and truncated placeholders in member titles), on M-21's legend, and on a board that states its foundations per screen, not per state. |
| 2 · One thing, then the rest | **7** | Fidelity: every sentence verbatim; the most complete register, every fold of a fact put to him. It writes H-08 in substance as a visible heading, drops the H-30 placeholder, omits H-07 on folded forms, re-means `--struct-wash` unmarked, and marks its folds on one page each. Buildability: the best (a per-state "What it stands on" board, no script on API pages), less two test conflicts (aria-disabled retry; `#report-status` ids). |
| 3 · Her copy of the record | **4** | Words verbatim and every R-point marked. But it silently reverses ruling 252's contest-first order on every receipt with a contest, and states a validity for a withdrawn notice against the product and its own label. It puts a seated sentence under a draft mark, and writes privacy- and safety-kind labels of its own ("Not on this page… withheld", "never in effect", "not known yet", "Your reference"). Its titles reword his sentences. To build it as drawn, the API pages carry script and the received result would fail the a11y suite's live-region tests. |

**Strongest on this lens: variant 1.**

**One idea to graft into variant 1, from variant 2:** the board's per-state column "What it stands on" (served today · owed by a named issue · needs a new read, field or ruling), in place of variant 1's per-screen notes. That is exactly what rubric Q8 asks the board to say, and it is variant 1's weakest buildability artifact.

Separately from the graft: variant 1's titles should carry its builder's state labels only. Its draft sentences should not appear there unmarked, and no prototype description or truncated placeholder should reach a member's `<title>`. That is a cure within variant 1, not a graft.

---

The brief asks every verdict to end with "NOT CHECKED IN A REAL BROWSER". Here that line is true only in part. Contrast, target size, focus visibility and reflow were measured in one Chromium 159 process at 1280, 640 and 320 CSS px. They were not measured in WebKit, Firefox, a screen reader, at 200 per cent text or with user text spacing, or on a phone.
