*Saved by the orchestrator from design door 4723 (the Holds panel as the ride-back pair changes it)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DESIGN DOOR 4723, second judgment: the Holds panel as the reporter ride-back pair changes it (ruling 147; PR-177 (5); door 4716's finding 8)

The harness refuses a sub-agent's report file, so this message is the whole report. I wrote no report file.

## Basis

**What I judged.**
- The tip is `8255e63d9639cc98abae8853d6a7fb926fc97ed4` on `claude/r17-integration`.
- The base is `aec4670b`, which is W2's `origin/main` (`git rev-parse origin/main` returns `aec4670ba83f…`). `git log aec4670b..8255e63d` lists 13 commits.
- The web and design part of the diff (`git diff --numstat aec4670b 8255e63d -- web/ design/`):
  - `DESIGN.md` +2/−2
  - `Holds.test.tsx` +30/−0
  - `Holds.tsx` +20/−1
  - `lexicon.ts` +21/−7
- The rest of the 27-file diff is backend and tests, which I did not judge.

**The hand's reading, checked against the bytes.** It is right on every point but one.
- **Correct as read:**
  - `RideBackHold` has six fields: `ask_id`, `state`, `answer`, `why`, `unsent_until`, `window_ends_at`.
  - Its comment is quoted exactly (`Holds.tsx:126–129`).
  - The optional `ride_back?` field is at `:152`.
  - The shape check is `(h.ride_back === undefined || Array.isArray(h.ride_back))` at `:619`. It admits an absent list, which then counts as no ask.
  - The calm condition gains `&& !data.ride_back?.length` at `:650`.
  - There is one vitest case (`Holds.test.tsx:491–519`).
  - `lexicon.ts` gains `'event:verification.negative': null` with its recount comments.
  - No element is added to the panel (confirmed by rendering; see finding 1).
- **Different from the reading: the two `DESIGN.md` lines are not only counts.**
  - **The §11-A20 line** moves its four derived values (117→118, 92→93, 122→123, 91→92) at the six places they appear.
  - **The §11-A35 line** changes more than counts:
    - NINETY-ONE→NINETY-TWO; 117→118; 122→123; "(83 of his 92)"→"(84 of his 93)"; "of the 83"→"of the 84".
    - It adds `event:verification.negative` to the list.
    - It adds a heading clause: "and 0128's `verification.negative` (moved 2026-09-30 where the guard forces it, PR-118's precedent; DRAFT, not locked — ruling 147)".
    - It changes "THREE reach a real surface TODAY" to "FOUR", adding "0128's `verification.negative`, staged CARD-SCOPED by `ride_back.py` when a reporter answers No".

**The record.**
- Ruling 147's span is byte-identical at `aec4670b` and at the tip (sha256 `c6c57ded…`).
- Rulings 118, 134, 135, 136 and 137 were read in the tip's tree.
- PR-118 was read in the tip's `exchange/PRESUMED_RULINGS.md:1349`.
- PR-177 (5), which I read in my first judgment, says: "The same rule binds the ride-back pair's operator surface (`Holds.tsx`'s new list) at its landing: a design door and the mark".
- Door 4716's L8 finding 8 is at `C/exchange/session-prepared-2026-09-25/doors/l1-LANDING-DOOR-4716/L8-REPORT.md:120–124`.

**Also read:**
- `Holds.tsx` whole (733 lines);
- the server's `console/holds.py` `RideBackHold` (:210–224);
- `ride_back.py`'s `holds_rows` and `attestation_refusal` (:441–476) and its answer path (:880–915);
- `statespec/model.py:844`;
- `console/ledger.py` :235–250;
- `Ledger.tsx`'s `Headline` (:209–212);
- 0128's state CHECK;
- `console_api.py:3400–3445`;
- `console-shell.css:599`;
- the `DESIGN.md` sections cited below.

**Runs.** These ran in my own detached scratch worktree `S/4723/wt2`, made from W2's object store.
- Before the copy: `web/package-lock.json` is sha256 `b30a7670…` and `package.json` is `76a5b902…`, the same in my tree and in `gh-ride-back-windows-end-4721`.
- `node_modules` was copied with `cp -a` (exit 0), after which `git status --porcelain` showed 0 lines.
- I used `PYTHONPATH=<wt2>` with `-P` instead of a `cd` chain, and proved `__file__` resolves to the scratch tree.

| Command | Result, verbatim |
|---|---|
| `python3 -B -P -m unittest packages.spine.tests.test_console_lexicon` | exit 0, `Ran 17 tests in 0.428s`, `OK` |
| `npm --prefix <wt2>/web test -- Holds` | exit 0, `Test Files  1 passed (1)`, `Tests  31 passed (31)`, `Duration  10.67s` |
| my Holds rendering probe (deleted afterwards) | exit 0, `Tests  3 passed (3)` |
| my independent recount of `LEXICON` | 118 keys: 92 `null`, 26 with a sentence. By axis: event 93 (84 `null`), delivery 8 (6), channel 5 (2), notice_state 9 (0), reason 3 (0). This matches §11-A20 and §11-A35 at the tip. |

**Effort.** My definition pins extra-high effort; I cannot observe my own effort level.

## 1. Derived, not invented: the silenced calm

**The law has no Holds section, and the locked candidate draws no Holds panel.**
- The panel came after the drawing. It was built on 2026-08-29 "IN THE ESCALATIONS GRAMMAR, by C5-8's own standard" (`Holds.tsx:31–37`), on the precedent §11-A42 records for the quarantine.
- So the rule for when its calm may speak is the law's general one:
  - **§7.1:** "The calm screen *is* the empty state … Nothing to do is expressed as a *sentence in the calm voice*."
  - **DON'T 4:** no soft claims.
  - **§10's last-inch precedent:** the surface "admits it in amber … and NEVER shows the calm".
  - **The component's own reading** (`Holds.tsx:665–668`): "§7.1 — THE BEST STATE, only ever on a read that ANSWERED with all four clauses clear."
- **Withholding the calm while an ask stands is therefore required.** "Nothing holds this card open" over a pending ask would be a soft claim. This part is derived.

**What the panel actually shows for a card whose only hold is the ask.** I rendered it in jsdom with fictional fixtures (`S/4723/r17-holds-probe.log`):
- The section is present and empty: `<section class="holds" aria-label="What holds this card open"></section>`, with `children=0` and `text=""`.
- It is the same for a sent ask and for an ask answered No.
- It has no visible heading. Its only name is the `aria-label`.
- Its CSS is `max-width:760px; margin-bottom:16px` (`console-shell.css:599`), so on screen the panel is simply absent, with an invisible 16px gap where it would be.
- A screen-reader user meets a named region with nothing in it.

**Would an operator read that as "nothing holds"?** Many would.
- The screen looks exactly as it does while loading (§7.2, where loading renders nothing). It also looks exactly like a card held only by the two other unrendered lists.
- Only an operator who has learned that a free card speaks the calm could notice its absence.
- It asserts nothing false, but it is silent.

**How the other six holds render when their words are unseated.** None of them renders raw codes alone.
- **The four clause holds render**:
  - overlay (`OverlayRow`, `:357–403`);
  - obligation (`AudienceRow`, `:432–480`);
  - live notice (`NoticeRow`, `:485–529`);
  - open clock (`TaskRow`, `:534–571`).

  Each row carries build-authored chrome, which the component flags ⚑ and lists on the Holds sentence sheet (`Holds.tsx:85–96`; the sheet sits under `sheets/`, which I did not open). The machine's raw code sits in the mono slots: `.escwho` shows the overlay state, `audience <n>`, the notice state or the task kind, and `.escmeta` shows mono ids and status.
- **The two other lists, `correction_holds` and `rest_holds`, render nothing.** They only silence the calm (door 4613 A1's reading, `Holds.tsx:121–125`, `:638–647`).
  - Ruling 118 rules the rest itself ("Rest only when nothing is in flight"), not how it renders.
  - So the silence precedent is a door's reading, not the founder's.
- **The ride-back ask follows that fifth-and-sixth precedent exactly.**

**Which face is derived?**
- The law does have a voice for an unseated machine fact: the raw term, in mono.
  - R8/§11-A20: "raw literals survive only in the mono machine-voice".
  - §11-A35: "renders as the machine's own term — the safe direction, honest-ugly rather than fluent-false".
  - §3.1, and §11-A42(a).
- The law also rules against blanks:
  - §5.6: "Never an absence, never a blank";
  - DON'T 6: "No silent anything";
  - §7.3: "never a silent drop".
- **So a raw row is the more derived face.** That would be the ask's `state`, and `unsent_until` or `window_ends_at`, in the panel's existing mono slots, with no English minted.
- **Silence is the panel's lawful interim, by its own precedent.**
- A raw row would add an element. That is a screen change owing a design door and the mark, and any header or kicker words are his to seat. Rendering raw is advisory A1, not something this pair must do.

## 2. The words

**The "raw on the card Ledger the moment its card is opened" claim is true.**
- A No commits `resolve_reopen` on the card through `commit_action` (`ride_back.py:893–915`).
- `resolve_reopen` seals `verification.negative` (`statespec/model.py:844`).
- The ledger read keeps every event whose `card_id` matches, with no filter on the literal (`console/ledger.py:239`).
- `Ledger.tsx:209–212` renders `sentence(...) ?? literal` in `<h4 class="mono">` when the map answers `null`.
- The actor is `_human("reporter-of:<report_id>")`, so the entry reads "act of reporter-of:…".

**It is §11-A35's rule applied.**
- A word with no sentence from him is present in the map as `null`, renders raw in the machine voice, and stands on §11-A35's list. `test_console_lexicon` holds that list equal to the map's `null` keys, and the guard is green.
- The lexicon edit is exactly PR-118's form: one `null` in alphabetical position, a note naming 0128 and why it is `null`, and the header's old numbers struck rather than rewritten.

**The §11 edit is mostly the register's own form.**
- §11-A20's anchors and §11-A35's list and counts moving because the guard forces them is PR-118's precedent (0102, 0114, 0120, 0122, 0123, 0127).
- The THREE→FOUR surface clause keeps the row honest in the row's established form: it names each word that reaches a real surface, and 50 + 30 + 4 = 84.
- **One addition is new to the form:** the parenthetical "(moved 2026-09-30 where the guard forces it, PR-118's precedent; DRAFT, not locked — ruling 147)".
  - No earlier addition carries one.
  - PR-118 bounded the hand to the list and the counts, "nothing else in either file".
  - Ruling 147's mark is for operator screens; this row is the law's register, whose heading already says "**Nothing below was decided.**"
  - See advisory A3.

## 3. Ruling 147's reach

**My answer: no mark is owed for this change. In the ruling's sense it is not an operator-screen change.** The landing door judges this after me.

**Why:**
- By the bytes, the pair adds, moves and words nothing on the Holds panel.
- Its only effect on what renders is that one existing sentence, the calm, is withheld in a state that did not exist before the pair: a card with a ride-back ask.
- A screenshot of that state shows absence, and nothing that could be locked or struck.
- Door 4716's finding 8 reads the same way for L8 ("No screen is added and no element is added or moved … no operator-screen change here"), and that reading covers this `lexicon.ts` edit unchanged.
- PR-177 (5) presumed "`Holds.tsx`'s new list". The bytes refute that premise: the list is read, never rendered (advisory A4).

**If the landing door reads it otherwise, where would a mark sit?**
- There is no element belonging to the ask, so a mark could only sit at the head of the whole section.
- It would then mark the whole panel, which predates ruling 147 and was never locked, rather than anything this pair made.
- In the ask-held state it would be the only visible thing in the section: a lone "DRAFT, not locked" over nothing.
- The mark belongs on the unit that first gives the ask a face (finding 5).

## 4. What the founder will see in a screenshot of the Holds panel for an ask-held card

- **If the ask is the only hold:** no Holds panel at all. No heading, no calm, no row, and no "DRAFT, not locked" (`Holds.tsx` contains the phrase 0 times). The case-room sits directly above whatever follows. This is indistinguishable from the panel still loading, or from a card held only at rest or on its return.
- **If other holds stand too:** their usual rows, and nothing about the ask.
- **If the reporter answered No:** the panel is still silent (probed). Further down, the Ledger, which carries its own mark at this tip, shows a raw mono headline `verification.negative`, "act of reporter-of:<id>", with its seal chip.
- **He cannot lock or strike the ask's face from a screenshot, because it has none.**

## 5. What an operator cannot do from the console at all

**Confirmed: approving an ask is an API-only act.**
- The route is `POST /api/console/cards/{card_id}/ride-back` (`console_api.py:3405–3445`, `console_approve_ride_back`), behind `Depends(require_operator)`. It takes a typed reason; the approver is the session's handle.
- **No shipped web source names it:**
  - `git grep -h -o "/api/console/…"` over `web/src` (tests excluded) yields 34 distinct path strings, and none contains `ride`. (Comment spellings such as `{id}` are counted separately from template spellings.)
  - `git grep -i ride -- web/src` filtered for fetch, URL, `/api` or post matches nothing (exit 1).
  - The only web files that mention the ask are `Holds.tsx` (a type and a read), `Holds.test.tsx` and `lexicon.ts`.

**What follows:**
- From the console, an operator cannot ask a reporter, as ruling 136 requires a named operator to do for each ask.
- On a card the gate answers "ask the reporter first" (`ride_back.py:458–476`), the console offers no way forward.
- Nothing on any screen shows a pending, failed or lapsed ask.

**This is owed as its own derived-screen unit.** That unit is the approve act together with the ask's row, and it owes a design door, the mark, and his words.

## What the founder will see

For a card waiting on a reporter's answer, the Holds panel is simply not there. The only trace of the ride-back on the console is a raw `verification.negative` in the Ledger after a reporter says No, and no screen lets an operator send the ask at all.

What this pair changes on screen is an absence. It withholds a calm that would otherwise be false.

## BLOCKING

**None.**

## Advisory

- **A1. The ask-held state has no face, and the face the law derives is a raw row.**
  - Silence is the panel's own precedent (the fifth and sixth lists). It asserts nothing false.
  - But the law's voice for an unseated machine fact is the raw term in mono (R8/§11-A20, §11-A35, §3.1, §11-A42(a)), and its rules against blanks are §5.6, DON'T 6 and §7.3.
  - The derived face is a row in the panel's existing grammar with the ask's `state` and its clock in the mono slots, and no English minted. It should come with the approve act (finding 5), as one unit owing a design door and the mark.
  - Ruling 134 asks for "the reporter's answer visible to the operator". On the console today that is only the raw Ledger headline after a No; the Holds panel says nothing. Whether that meets 134 is for the landing door or for him.
- **A2. The silence covers more than the attestation gate holds.** This is the conservative direction, but it hides a failed ask.
  - `holds_rows` (`ride_back.py:441–454`) serves the newest ask in every state except an answered YES.
  - `attestation_refusal` (:458–476) refuses on the ask's account only in these cases:
    - the ask is open or lapsed;
    - or the newest ask is a No, or a withdrawal for any reason other than `not_sent`, and a new ask is askable ("ask the reporter first").
  - So for a newest ask that is `suppressed`, `failed`, or withdrawn as `not_sent`, the panel falls silent while the gate holds nothing on the ask's account. The comment's "an ask that holds the card" is broader than the store.
  - A failed ask is therefore hidden (DON'T 6), and the operator's only remedy, a new approval, is API-only.
  - This is behaviour rather than design law, and it is for the landing door to weigh. I did not establish whether the four-clause calm would be literally true in each of those states.
- **A3. The only "DRAFT, not locked" this pair carries sits in the law's register, not on a screen.**
  - The §11-A35 parenthetical is new to the register's form: no earlier guard-forced addition carries one, and PR-118 said "nothing else in either file".
  - Ruling 147's mark is for screens, and the register's heading already says nothing below was decided.
  - A reader could take it either as marking the law itself or as this pair having discharged a mark it does not owe.
  - Keeping or removing it is the hand's or his decision. The guard is indifferent to it (lexicon green).
- **A4. PR-177 (5)'s premise is refuted by the bytes.** "`Holds.tsx`'s new list" is read, not rendered.
  - A later dated line in the record should say so, pointing back to PR-177, append-only.
  - It should restate the owed design door and mark as belonging to the unit that first renders the ask and its approve act, not to this pair.
  - The Holds panel itself, landed before 147 and unmarked, stays on PR-176's list for his weekly lock. That is separate from this change.

## Could not verify

- **No browser.** The screenshot is described from the bytes and a jsdom render.
- **Not run, because not named in the brief:** `test_console_design`, `test_console_panel_sentences`, the full web suite, the web build and any backend test.
- **The new witness's red-first and sabotage runs** (the test comment claims "σ: `ride_back.length` dropped from `clear`") were not reproduced.
- **How operators actually read the empty panel.** The "would read it as nothing holds" judgment comes from the bytes and the layout; I have no evidence from real users.
- **Whether the calm would be literally true** in each silent state depends on each card's four clauses (see A2).
- **Ruling 134's "visible to the operator"**: whether the raw Ledger headline suffices is not my mandate.
- **Not judged:** the reporter-facing ask page, the architecture's cell for `verification.negative` (135's reading says the ruling does not write it), and every backend file in the diff.
- **My own effort level.**

## Closure

- **Scratch worktree removed.** `git -C W2 worktree remove S/4723/wt2` exited 0, and `worktree list` shows 0 lines matching 4723. The copied `node_modules` went with it.
- **The probe was deleted before removal.** Afterwards `git status --porcelain` showed 0 lines.
- **Logs left under `S/4723/`:**
  - `r17-lexicon.log`, `r17-holds-vitest.log`, `r17-holds-probe.log`, `design-worddiff.txt`;
  - plus the four logs from the first judgment.
- **Everything else was read-only.** On W2 I ran only `git -C` show, log, cat-file, rev-parse, merge-base, worktree add and worktree remove. In C I read `L8-REPORT.md` only.
- **What I did not do:**
  - I opened no hold-close or walled path; the Holds sentence sheet under `sheets/` is cited by path only.
  - I used no network, `gh`, push, container or `git stash`.
  - I chained no `cd` and no `&`.
  - I spawned no agents and touched no sealed file.
- **Clock:** 2026-09-30 17:13:26 IST, read from `date`.

SAFE
