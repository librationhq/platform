*Saved verbatim by the orchestrating hand from worker 5084's SubagentHandback message (DOOR-TERM1-design, the ruling-147 design door over TERM-1's operator-facing lines at a7664287d; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:07 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5084: the ruling-147 design door over TERM-1's operator-facing lines (`claude/term1-correction-hold-5056` at `a7664287d`, delta `a2eed0dfb..a7664287d`)

Worker 5084. Report-only. I built none of this. I wrote nothing in W or H, made no commit, push or fetch, ran no `gh`, and started no container. **Verdict: REFUSED.** The round-3 stage split fixed door 5060's A1 for eight of the ten hold words. Two words are still filed under a stage whose sentence is untrue of them (B1, B2). The fix is small and reversible.

## Opening, measured
- **Clock** (`date`): started `Mon Oct 12 05:49:58 IST 2026`, closed `Mon Oct 12 06:03:46 IST 2026`.
- **W at the start:** `git rev-parse HEAD` gave `a7664287d9a770bdfe05a15247d7d1202a4a6cff`. `git status --porcelain=v1 --ignored` printed only `!! web/node_modules/`.
- **The export:**
  - `git -C W archive -o <S>/5084/tip.tar a7664287d -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`, then `tar -xf` into `<S>/5084/export`.
  - Counting the walled names in the tar (`sheets/`, both lanes, `DOSSIER`, `crucible/ANSWERS`, `.env`) gave `0`.
  - `npm --prefix <export>/web ci` printed `added 167 packages, and audited 168 packages in 4s`.
- **What I read, whole:**
  - THE_HANDOFF §8 and §8.8, and ruling 147 (`RULINGS_2026-09-30.md:174-177`) and ruling 236 (`RULINGS_2026-10-11.md:9-11`).
  - The maker's three reports and doors 5060 r2, 5061 r2, 5078 and 5042 r3.
  - `notify/correction.py` (`correction_holds`, `_reach_holds`, `RETURN_HOLDS`), `console/holds.py`'s `CorrectionHold`, the `dispose_not_campus` diff, `_a_refusal` and the not-campus route in `console_api.py`.
  - The confession authorization (`confession.py:1168-1260`), and `design/console/DESIGN.md` §3–§4.

## 1. The surface
`git -C W diff a2eed0dfb..a7664287d -- web/src/console/Holds.tsx web/src/console/Holds.test.tsx`, read whole. Line numbers below are at the tip. Separately, `git diff --name-only` lists 9 files; none is in `tools/session.py`'s `SEALED` list.

| id | Text | Face | Condition (code) | Mark renders with it? | True of `correction_holds`' state? |
|---|---|---|---|---|---|
| L1 | "A correction on this card waits for its confession." | `div.escwhat` (`Holds.tsx:776-778`) | some hold in `CONFESSION_STAGE` = {`awaiting_confession` with a `correction_event_id`, `correction_not_sealed`, `correction_unreadable`} (`:141-142`, `:677-679`) | yes: one mark in the same `(confessing \|\| reaching)` card (`:773-787`) | `awaiting_confession` with an id: **yes** (no confession of it has ended, `correction.py:183-186`). `correction_not_sealed`: **yes** (staged and not folded; no confession yet). `correction_unreadable`: **no** (B1). |
| L2 | "A harm correction on this card waits for a person to be reached." | `div.escwhat` (`:781-783`) | some hold in `REACH_STAGE` = {`last_inch_open`, `unreached`, `never_sent`, `no_last_inch`, `reach_unreadable`} (`:143-144`, `:680-681`) | yes (`:785`) | `last_inch_open`, `unreached`: **yes**. `never_sent`, `no_last_inch`: **yes in content** (a harmed person is unreached, and reached-or-walked-to is what clears them, `correction.py:489-501`), but nothing performs it (founder batch item 42). `reach_unreadable`: **no** (B2). |
| silence | none | none | only `reopen_not_sealed`, the id-less `awaiting_confession`, or `returns_to_triage` | no line and no mark; the calm is suppressed because `clear` needs `correction_holds.length === 0` (`:672`) | **true**: nothing is asserted. The id-less word is appended only when no other hold stands (`correction.py:441-442`), so no correction is waiting behind it. |
| mark | "DRAFT, not locked" | `div.escmeta` (`:785`) | whenever L1 or L2 renders | it is the mark | n/a |
| 409 | "DRAFT, not locked: a harm correction on this card is not yet made right (‹reasons›), and 'not ours' would close the card over the people it names. Nothing was written." | **no web face.** `grep -rn 'not-campus' web/src` finds only comments (`Storm.tsx:24`; `Holds.tsx:47` names `early_not_campus` the same way). The console API returns the sentence verbatim as the 409 `detail`, through `_a_refusal`'s `ValueError` branch (`console_api.py:1026` ff.; route `:1259-1311`). | `dispose_not_campus`, after its base check, when the read is non-empty (`ratify.py:440-448`) | yes: the mark is inside the same string | **yes**, for every reason reachable on its pre-active bases. The reopen-only words cannot occur there. "Not yet made right" names no stage. The raise comes before `commit_action`, so "Nothing was written" is true. |

## 2. One mark face across the panel (door 5078's A4; door 5042's A6)
- **Round 3 did not change the face.** At the tip, the sentences are still in `.escwhat` and the mark in `div.escmeta`. Round 3's report does not mention the face.
  - `.esccard .escwhat` is `font: 600 var(--fs-kicker) / 1 var(--mono); text-transform: uppercase`. The sheet's own comment names it "the standing card + its machine-voice heading" (`console-shell.css:652-659`; `--fs-kicker: 11px`).
  - `.escmeta` is `--fs-caption` (12.5px), `--ink-muted` (`:708-712`).
  - `.exportnote` is `--fs-fine` (12px), `--ink-muted`, `max-width: 320px` (`:251-255`).
- **The panel does not wear one face.** In TERM-1's own tree, `grep -rn 'DRAFT, not locked' web/src --include=*.tsx` (tests excluded) gives `Ledger.tsx:363 <p className="exportnote">` and `Holds.tsx:785 <div className="escmeta">`. On the sibling branches, read with `git -C H show <branch>:web/src/console/Holds.tsx`, EM-1 has `:425` and J6 has `:487`, both `<p className="exportnote">DRAFT, not locked</p>`. EM-1 and J6 put their human sentences in `div.escmeta`.
- **The voice is the same as EM-1's and J6's** (capitalised, present tense, "on this card", no id, person or count). **The face is not, and it breaks the letter of DESIGN.md:**
  - §3.2: "**Uppercase is mono-only.** … **A human sentence is never uppercased** — shouting is not a register this console has" (`DESIGN.md:283-285`).
  - §3.1 (L5): "Switzer speaks every human word" (`:39`, `:220-233`).
  - The panel's other `.escwhat` lines are lowercase machine-voice fragments ("emergency hold · blocks every terminal"). TERM-1's are whole capitalised sentences, and they render as 11px uppercase mono.
- **What TERM-1 must change** (A1): put each line in `div.escmeta`, inside an `.esc` row as its siblings do, and the mark in `p.exportnote`. That needs no new class and no new word.

## 3. Is the mark asserted at every state where a TERM-1 sentence renders?
| vitest case (`Holds.test.tsx`) | State | Line asserted | Mark asserted |
|---|---|---|---|
| "names the hold in one line…" | `awaiting_confession` with an id | L1 present | count = 1 |
| "a REACH-stage hold…" | `last_inch_open` with an id | L2 present, L1 absent | count = 1 |
| "a card going back to TRIAGE…" | `returns_to_triage` | L1 absent | not asserted (it should be absent) |
| "a reopen with NO correction yet…" | id-less `awaiting_confession`; `reopen_not_sealed` | L1 and L2 absent | not asserted |
| "…not an OBJECT is admitted amber…" | `[null]` | amber | n/a |
| **no case** | **both lines at once** | none | **none** |
| **no case** | `correction_not_sealed`, `correction_unreadable`, `unreached`, `never_sent`, `no_last_inch`, `reach_unreadable` | none | none |

- **The 409's mark** is asserted at the API (`test_ac15_worst_night.py:543-546`: status 409 and `assertIn("DRAFT, not locked", …["detail"])`) and on the act (`test_terminal_correction_hold.py:384`). Both are DB-backed; I read them and did not run them.
- **Result:** the mark is pinned at both single-line states. The mark is one element under the shared guard, so the likely drift (moving it into one branch) turns a single-line case red.
- **The hole is the same shape as EM-1's and J6's, at lower risk.** No case renders both lines at once, so a contrived condition (for example `confessing !== reaching`) would drop the mark there with all 36 cases green. This is by reading; no sabotage was named. See A2.

## 4. The scanners (from the export, one per call, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5084 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<m>`; each resolves `REPO` from `__file__`, so it reads the export)
| scanner | result | how it reaches `Holds.tsx` |
|---|---|---|
| `test_console_panel_sentences` | `Ran 16 tests in 0.111s` / `OK` | By name only. The file is listed in `UNRULED_SURFACES` (`:200-203`, "No sentence sitting has happened since it existed"), which exempts the whole file, so it reads none of TERM-1's words. |
| `test_console_lexicon` | `Ran 17 tests in 0.526s` / `OK` | Two sweeps: the `??` fallback census over `console/*.tsx` (`:923`), and the typed-`detail` reader rule over `web/src` (`:1227`; Holds' two readers pinned at `:1244-1245`). TERM-1 adds no `??` and no `detail` reader. A grep of the added lines for `??`, `style=`, colour literals, `setTimeout` and `className` finds only the four existing classes. |
| `test_readability_floor` | `Ran 4 tests in 0.023s` / `OK` | `WEB.rglob("*.tsx")` (`:499`) plus `_TEXT_NODE` (`:291`). **TERM-1's lines are JSX text nodes, so this scanner does see them**, unlike EM-1's and J6's string literals. Holds.tsx yields 6 sentences on main and 9 at the tip; the three added are L1, L2 and the mark. |
| `test_console_design` | `Ran 20 tests in 0.179s` / `OK` | `ACT_PANELS` (`:74-77`), the console glob (`:94`) and the `rglob` sweeps (`:667`, `:813`, `:1029`). It pins colours, inline style, the size ladder and timers. It has no rule tying a class to a voice, so its green says nothing on §2. |

- `npm --prefix <export>/web test` (exit 0): `Test Files  11 passed (11)` / `Tests  376 passed (376)` / `Duration  33.24s`. All five TERM-1 cases passed, and so did the retitled "…— no calm line, whatever else the panel says".
- `npm --prefix <export>/web test -- src/console/Holds.test.tsx` (exit 0): `Test Files  1 passed (1)` / `Tests  36 passed (36)` / `Duration  11.35s`.

## 5. The AC-7 bars (FLOOR-ENUMERATIONS §AC-7: FK ≤ 8; ≥ 95% of sentences at 20 words or fewer; CDC ≥ 90)
**Method.** `<S>/5084/scripts/measure.py` and `corpus_main.py`, run with `python3 -I -B`. They import the scanner's own `_sentences`, `_syllables`, `_visible_texts` and `_surface_sentences`. FK = 0.39 × (words / sentences) + 11.8 × (syllables / words) − 15.59. Whitespace tokens and letter-words agree for every set (no dashes).

| set | sentences | FK | ≤ 20 words |
|---|---|---|---|
| L1 + L2 | 2 (9 and 13 words; FK 4.96 and 4.91 alone) | 4.79 | 100% |
| L1 + L2 + mark | 3 | 3.71 | 100% |
| 409, one reason (`awaiting_confession`) | 2 (27 + 3 words) | 7.17 (first sentence alone 11.55) | **50%** |
| 409, two reasons | 2 (28 + 3 words) | **8.35** (first sentence alone 13.03) | **50%** |
| operator corpus, main's Holds.tsx | 111, 1 over 20 words | 4.6601 | 99.0991% |
| operator corpus, at the tip | 114, 1 over 20 words | 4.6317 | 99.1228% |

- **Fails:** only the 409's first sentence fails the 20-word bar. With two reasons the 409 also passes FK 8; the reason words' syllables count towards that.
- **Is it a defect on an operator-only screen? Not a floor breach.**
  - The 409 is a Python string, which the scanner cannot see.
  - No web surface renders it today.
  - The scanner's header reads AC-7's plain-language legs as scoped to outbound templates.
  - The panel lines pass both bars, and the corpus the scanner does see moves the right way.
- Worth splitting anyway (A3). CDC is not mechanical; I did not measure it.

## 6. Ruling 236's boundaries
- **The lines name no person, number, provider or sealed-set matter.**
  - L1, L2 and the mark carry no id, ref, count or provider.
  - `CorrectionHold` is typed `{reason, correction_event_id?}` (`:131-134`). The id is read only as a boolean (`!!h.correction_event_id`, `:679`) and never rendered. `people` and `notice_id` are not typed.
- **The 409 names no person or number either.** It joins reason words only (`dict.fromkeys(h["reason"] …)`, `ratify.py:445-446`). "The people it names" refers to people without naming any.
- **No changed file is sealed.** No privacy, paid-run, activation or canon-text boundary is touched. The maker's claim is confirmed.

## 7. The design round's open question
- **What goes to his weekly lock under ruling 147:**
  - L1 and L2, as worded after the fix for B1 and B2;
  - the face, once moved per A1;
  - the 409 sentence, as text only, since it has no screen.
- **These belong in the same batch as item 48's W-1 to W-8 and J6's S1/S3.** It is one panel under one ruling with one shared face question, so one screenshot sitting covers them. Item 48 carries EM-1's only today. I recommend the hand extend it, or add a sibling item, for TERM-1, with renders of the card in three states (confession line, reach line, both).
- **One dependency.** Item 42's option (1) ends "with the console line saying so". L2's wording for `never_sent` and `no_last_inch` is the line that option points at. If he takes option (2) or (3), what those words should say changes, so TERM-1's lines should be sat with item 42 or after it.
- **No founder question arises before landing.** The lines ride as DRAFT, and B1, B2 and A1 are the hand's and the maker's to fix.

## 8. Close
- **W:** `git rev-parse HEAD` gives `a7664287d9a770bdfe05a15247d7d1202a4a6cff`. `GIT_OPTIONAL_LOCKS=0 git status --porcelain=v1 --ignored` prints only `!! web/node_modules/`, the same as at the start. I created no file in W.
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5084` gives `0` (pipestatus `0 1`).
- **Export:** the export and `tip.tar` are deleted (`rm exit=0`).
- **Left in `<S>/5084/`:** `scripts/` (`measure.py`, `corpus_main.py`, `Holds.base.tsx`), `vitest-whole.log` and `vitest-holds.log`.

## BLOCKING

**B1. The confession line is shown for `correction_unreadable`, and it is untrue of that hold.** `CONFESSION_STAGE` (`Holds.tsx:141-142`) includes `correction_unreadable`, and `confessing` requires an id only for `awaiting_confession` (`:677-679`), so every `correction_unreadable` hold renders "A correction on this card waits for its confession." The hold's own definition is `RETURN_HOLDS`' comment, which the stage docstring at `Holds.tsx:135-140` names as its source: "a correction on this card the record cannot read: QUARANTINED by the fold (never sealed …) … or staged/sealed with a harmed list that is not a list … only that owed re-staging act, or his ruling, clears it" (`correction.py:176-182`). In the quarantined case the hold carries no correction id (`_hold(None, None, "correction_unreadable", 0)`, `correction.py:435`), and it counts until `reconciled_at` is set (`:422-431`). The confession authorization refuses anything not driven by a sealed event: "no sealed event … names nothing this act may confess to" (`confession.py:1206-1211`). So no confession can be made for this correction, and none would clear the hold. The true state is the one `paging.py:20-25` pages the on-call for: "a quarantined seal is the record failing to keep its own promise". An operator told the card "waits for its confession" is sent looking for an act that cannot happen, on the very card founder batch item 42 says the machine holds indefinitely. Door 5061's round 2 named this word (its A4: for `correction_unreadable` "no confession clears the hold, so the line is not true there"). Round 3 adopted door 5060's filter, which kept the word in the confession stage. The fix is reversible and crosses no ruling-236 boundary: take `correction_unreadable` out of `CONFESSION_STAGE` and either leave it silent-never-calm as `reopen_not_sealed` is, or give it a DRAFT line that names no stage. The 409's own clause, "A harm correction on this card is not yet made right.", is true of every reason. Add a vitest case for the word.

**B2. The reach line is shown for `reach_unreadable`, and it is untrue of that hold.** `REACH_STAGE` (`Holds.tsx:143-144`) includes `reach_unreadable`, so the card renders "A harm correction on this card waits for a person to be reached." The hold means "the confession's sealed harmed set cannot be read" (`correction.py:200`). `_reach_holds` returns it whenever `confession_reach` finds no approval or an empty harmed set, before any delivery row is read (`correction.py:457-463`). So the record names no unreached person, and no person being reached can clear the hold, yet the line asserts both. The fix is the same as B1: take it out of `REACH_STAGE`, leave it silent or give it the stage-neutral line, and add a vitest case.

## Advisory

- **A1. The face: TERM-1 is the one to align, and round 3 did not (§2).**
  - The sentences are in `.escwhat` (11px uppercase mono, the "machine-voice heading") and the mark is in `div.escmeta`.
  - Everywhere else on the console the mark is `p.exportnote`: Ledger.tsx:363 in this very tree, EM-1 `:425`, J6 `:487`. EM-1 and J6 put human sentences in `div.escmeta`.
  - Rendering a whole human sentence in uppercase breaks DESIGN.md §3.2's letter ("A human sentence is never uppercased") and §3.1 (L5).
  - The change: lines in `div.escmeta` inside an `.esc` row, and the mark in `p.exportnote`. Make it in the same round as B1/B2, before any screenshot reaches his lock.
  - Door 5078's A4 said "today no card can show both rows". That stopped being true with TERM-1's any-base read: by reading, an active emergency card carrying a harm correction would show the overlay row and this card together.
  - Graded advisory because the brief's blocking bar is truth and marking.
- **A2. The mark at the both-lines state is unasserted, and six of the ten words are never exercised (§3).**
  - Add a case rendering L1 and L2 together with `queryAllByText('DRAFT, not locked')` of length 1. That also pins the maker's "one DRAFT mark per card".
  - The fix for B1/B2 needs cases for the two unreadable words anyway.
  - A word dropped from a stage set goes silent (never calm), not unmarked, so this is coverage, not a ruling-147 hole.
- **A3. The 409's first sentence runs 27–28 words, and the set reaches FK 8.35 with two reasons (§5).**
  - Splitting at ", and" gives two sentences under 20 words: by my hand count 15 and 11, not script-measured.
  - Not a floor breach: server copy with no surface today.
- **A4. The nouns differ.** L1 says "A correction" while L2 and the 409 say "A harm correction".
  - Every hold this read counts is a harm correction (`correction.py:396-398`, `:416-418`, `:426-429`).
  - Aligning L1 to "A harm correction" is true and makes the three agree.
- **A5. A further hold that never clears, found while checking L1 (by reading, not driven; outside the words).**
  - `CorrectionIn.corrects_notice_id` is optional (`console_api.py:2534`), so the route can stage a harm correction that names no corrected notice.
  - That correction then holds as `awaiting_confession` with an id.
  - `_authorize_under_the_lease` refuses its confession ("names no corrects_notice_id", `confession.py:1255-1260`), and `named` keeps the hold until a tied confession ends.
  - Since TERM-1, that holds a gate card with no exit. L1 is true of it (no confession), but item 42's list of words no one can clear does not name this shape.
  - For the ordinary door and the hand: either name it beside the ceilings, or require `corrects_notice_id` when `harmed_recipients` is non-empty. The second is a product decision outside this door.

## Could not verify
- **Nothing was rendered in a browser.** The uppercase, size, placement, 320px reflow and contrast of the TERM-1 card are read from CSS, not measured. No screenshot exists for ruling 147's weekly lock.
- **The ratified sheets are walled.** I cannot confirm that L1, L2 or the 409 sit on no sheet. The maker says they do not, so I judged them by the DRAFT rule.
- **B1 and B2 are established by reading** `correction.py`, `confession.py`, `fold.py` and `paging.py`, not by a drive; no DB run was named. Not driven either: whether a `correction.issued` row actually reaches quarantine (the fold quarantines any row that throws, `fold.py:208-216`), and how a confession comes to end with an unreadable harmed set.
- **No sabotage was run** (the brief says "by reading"). A2's "all 36 stay green under a contrived condition" is a reading.
- **The 409's web rendering:** none exists. The API `detail` path was read, not exercised. AC-15 `:543-546` and the witness `:384` are DB-backed and were not run by me.
- **The overlay row and the TERM-1 card on one card** (A1) is by reading.
- **The CDC index** is not mechanical and was not measured.
- **Doors 5060 and 5061's round-3 re-checks** I have not seen.
- **Token cost** was not measured.
- **Walls and slips, disclosed:**
  - No walled path was opened; the export excluded all three walled paths (count 0). FLOOR-ENUMERATIONS.md (the hand's file, not walled) quotes the founder lane; I reproduced only the three bars, as doors 5078 and 5042 did.
  - **Slip:** my opening `git status --porcelain=v1 --ignored` on W ran without `GIT_OPTIONAL_LOCKS=0`, so it may have refreshed W's index stat cache. This is the class of door 5078's slip 2. HEAD and porcelain were identical at the close.
  - `npm ci` read 167 packages from the registry; the brief named it.
  - The harness refused nothing. No `cd` in any chain, no `&`, no shell variable named `path`.

REFUSED
