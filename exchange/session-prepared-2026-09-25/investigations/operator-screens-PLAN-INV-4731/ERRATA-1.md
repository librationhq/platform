*Saved by the orchestrator from investigator 4731 (operator screens, Errata 1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# ERRATA 1 to Investigator 4731's plan for the operator screens

*This errata is read beside the plan and governs wherever the two differ. It covers the hand's decisions on plan door 4739's advisories A1–A19 and the new base, `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`. Everything the plan leaves unsaid still holds.*

## Basis

- **Base.** I made a detached worktree `<S>/4731/wt` at `d3c31be4`. That tip is `aec4670b` plus the reporter ride-back pair, the three ratified canon texts and two small cures (16 commits by `git log aec4670b..d3c31be4`). The worktree is removed.
- **Read whole:** door 4739's report (288 lines).
- **Read in part:** the diffs `aec4670b..d3c31be4` of `console_api.py`, `holds.py`, `Holds.tsx`, `lexicon.ts` and `verification.py`.
- **Re-anchored at the new tip:** every line this errata cites.
- **Unchanged by the pair** (none appears in `git diff --stat`): `test_journey_2_operator_accepts.py`, `test_console_design.py`, `test_console_panel_sentences.py`, `test_console_lexicon.py`, `test_reason_visible.py`, `Storm.tsx`, `ConsoleShell.tsx`, `CaseRoom.tsx`, `Ledger.tsx`, `console-shell.css`, `correction.py`, `pipeline.py` and `exchange/CAPABILITY_LEDGER.md`.

**Measurements at `d3c31be4`:**
- `npm --prefix web test` → exit 0, `Test Files  11 passed (11)`, `Tests  371 passed (371)`, `Duration  30.62s` (log `<S>/4731/vitest-d3c31be4.log`). Lockfile and package sha256 equal the `node_modules` source's: `b30a7670…`, `76a5b902…`.
- My copy of the J-2 scan → `files scanned: 17`, `drawn: ['acknowledge','assign','dispatch','reassign'] | equals WITH_SCREEN: True`.
- Importing `test_console_panel_sentences` read-only:
  - `ruled_surfaces()` = `['CaseRoom.tsx','ConsoleShell.tsx','Escalations.tsx','Quarantine.tsx']`;
  - their `human_strings` total is **110**, equal to tooth 4's pin;
  - `LATE_DISPOSITION_PENDING` holds 93 strings and equals the file's current strings.
- `shasum -a 256`: journey 1 = `65c7ab56…` and journey 2 = `d9a7c75e…`, both equal to their lines in `tools/stranger_sources.json` (lines 17 and 18).

**Where I depart from a decision, or from the door, because of the bytes:**
1. **A5 as worded cannot be met by the precedent it cites.**
   - The hand's A5 says the two new files are "NOT added to `UNRULED_SURFACES`" and are docketed "on the newest precedent (`LATE_DISPOSITION_PENDING`; register entry 10; PR-35), so tooth 4 still refuses any fragment that is not listed".
   - In the bytes, that precedent's file **is** in `UNRULED_SURFACES` (`test_console_panel_sentences.py:195–199`: "Exact scanned strings are bounded by LATE_DISPOSITION_PENDING below"). Its docket is enforced by its own equality test (`:1304–1310`), not by tooth 4.
   - Tooth 4 reads only `ruled_surfaces()` (`:1207–1208`) and knows one docket, the shell's (`if where == SHELL and said in SHELL_DOCKET`, `:1231`). It pins its total at 110 (`:1260`).
   - The census tooth accepts only `TABLE` surfaces and `UNRULED_SURFACES` (`:1288`).
   - A file that is neither in `UNRULED_SURFACES` nor in `TABLE` therefore fails both teeth.
   - E4.1 specifies the mechanism the decision's words require (tooth 4 reads a per-surface docket) and names the exact precedent as the smaller alternative.
2. **A5 speaks of "two new files". The plan has three.** The Storm act region lives in a new file, `Triage.tsx` (plan §4, U1). This errata dockets all three. Under this split the act region's words do **not** escape tooth 4. The list the hand asked for is still in E3.1.
3. **Door slip:** the `WITH_SCREEN` comment is at journey 2 `:194–195`, not `:193–194`. Line 193 is the tail of the `NO_SCREEN` tuple.
4. **Door slip:** `tokens.css:28` is `a { color: var(--lb-accent); }`. It colours links; the underline is the browser's default. The cure is the same.
5. **The door's report has no A16.** It numbers A1–A15, then A17–A19.

## The section map — plan section → what this errata does to it

| plan § | this errata |
|---|---|
| Basis | E0.0: the base moves to `d3c31be4`; the baseline becomes 371 tests / 30.62 s |
| §0.1 census | **replaced** by E0.1: route-table census, 29 acts / 15 screened / 14 unscreened |
| §0.2 citations | **re-anchored** by E0.2's table; four line slips corrected (E0.3) |
| §0.3 witnessed today | unchanged in substance; E0.3 corrects its lines |
| §1.1 the one rule | **amended** by E1.1: result-region survival (A6), the reserved marker (A4), the unknown-outcome re-read (A3), `sentence(` in backtick form, commit disabled while sending (A11) |
| §1.2 Screen A | **amended** by E1.2: `session` prop and PR-34 (A7, A8); the holds read on the not-campus face (A13); markup (A9); the typed desk echo (A11); the overlay split (A3) |
| §1.3 Screen B | **amended** by E1.3: the ride-back gate on attestation; his seated result (A2); D3's leg (A19) |
| §1.4 Screen C | **amended** by E1.4: his L410 rendered conditionally (A1); "Correction issued" (A2); the withheld-body sentences (A17/A22); commit disabled while sending (A11) |
| §1.5 not built | **amended** by E1.5: the ride-back act's face is a separate unit; SC-3's needs grow |
| §2 | two lines added (E2) |
| §3 words | **replaced** by E3: new word tables per file (the dockets' source); the reserved list; the marker |
| §4 paths and instruments | **amended** by E4: the docket mechanism (A5); each move characterised; JSON lines (A14); stale sentences per unit (A15); D3's leg and `archmap` (A19) |
| §5 witnesses | **amended** by E5: V4, V7, V1 and V3 changed; V11–V14 added; first reds; commit order; waits (A10) |
| §6 decisions | **amended** by E6: D6/D7 move to F1; D9's figures; D12 (the A5 mechanism) added |
| §7 forks | **replaced** by E7: F1 lock items grow (A17); F2 rewritten (A1); F3 expanded (A12, A3); F4, F5, F7 kept; F6 re-listed; F8 added (A18) |
| §8 cut | **amended** by E8: sequencing (A14); done lists (A19); the ride-back face named outside |
| §9 unknowns | **amended** by E9 |
| (new) | **What goes to the founder**, at the end |

## E0 — base, census, re-anchors

### E0.1 The census, by the route table

**Definition.** An operator act is a POST route whose resolved dependency tree contains `packages.spine.api.session.require_operator`. The tree is FastAPI's `route.dependant`, walked recursively over the app's routes, with each `_IncludedRouter.original_router.routes` flattened (FastAPI 0.141.1).
- **Screened** means a non-test `.ts`/`.tsx` under `web/src` contains the path with `${…}` holes.
- **Command:** `<S>/4731/routes.py <tree>`; output in `<S>/4731/routes-d3c31be4.txt`.
- **Its last line, verbatim:** `POST routes: 37 | operator acts (require_operator in the dependency tree): 29 | screened: 15 | unscreened: 14`.
- **Methods:** `{'GET': 25, 'POST': 37}`.

**29 = 15 screened + 14 unscreened. The 14 = the ledger's 10 + 0127's 3 + the pair's 1.**
- **The pair's act:** `POST /api/console/cards/{card_id}/ride-back` (`console_api.py:3405`, `ride_back.approve` at `ride_back.py:510`).
- **The eight POSTs outside the definition:**
  - login and logout;
  - `/api/reports` and `…/deflection-rendered`;
  - `/n/{token}/{word}` (`ride_back_answer`, the member's answer, new with the pair);
  - `/stop-email/{token}`;
  - the two webhooks.
- **The 15 screened acts** are unchanged, with the same components and tests.

**D9's residue.** Starting from 14 unscreened:

| after | screened / unscreened |
|---|---|
| U1 | 18 / 11 |
| U2a | 21 / 8 |
| U2b | **23 / 6** |

The six left: `withdraw`, `instruction`, the three governed-handoff acts (SC-3) and **`ride-back`**. The ride-back act's own screen, the ask's operator face, is a separate unit outside SC-1–SC-3.

### E0.2 Re-anchored lines at `d3c31be4` (plan → now)

**`console_api.py`**
- Routes:
  - ratify 1112→**1122**; route 1202→**1212**; not-campus 1249→**1259**;
  - withdraw 1607→1617; instruction 1993→2003;
  - corrections 2549→**2559**; confessions 2656→**2666**; reopen 2757→**2767**;
  - attest 3306→**3316**; ride-back **3405** (new); close 3397→**3468**;
  - handoff 3499/3524/3562→3570/3595/3633.
- Models: `RatifyIn` 1060, `ManualRouteIn` 1078, `DispositionIn` 1085, `CorrectionIn` 2513 (refs rule `:2551`), `ConfessIn` 2638, `ReopenIn` 2757, `AttestIn` 3287, `RideBackIn` 3394, `CloseIn` 3447.
- Refusals and guards:
  - `_OVERLAY_REFUSAL` 1010; `_a_refusal` 1026; the escalation refusal `:1035`;
  - `_conn`'s 409s `:385`/`:392`, and "Never replay a named human's act automatically" `:389`;
  - the expiry check `:2713`; the reopen 422 `:2791`; the attest override 422 `:3377`.
- Reads: holds read `:1397`; late-disposition read `:1383`; "the read that says which of the four is speaking" `:1292–1293`.
- Docstrings and responses:
  - "a harm_correction never transmits through a live STOP" `:2679–2681`;
  - the confession response `:2753–2754`;
  - "on the reopened card the confession rides its frozen audience-of-record" `:2776–2779`;
  - the attest override text `:3299–3301`; `closed_by` `:3522`.

**`statespec/model.py`**
- `REFINEMENT` moved +11: `operator_ratify` `:821`, `manual_route` `:824`, `early_not_campus` `:825`, `reopen_for_correction` `:829`.
- Guards unchanged: `:246–253`, `:266–271`, `:273–279`, `:321–324`. `REOPENABLE` `:57–60` and `OVERLAY_LIVE` `:93` unchanged.

**`verification.py`**
- The attestation now reads the ride-back gate: `held = ride_back.attestation_refusal(...)` → `ValueError` → 409 (`:401`; `ride_back.py:459`).
- It returns `{"card_id", "resolve": "verified_resolved", "class", "attested_by": actor_ref}` (`:456–457`).

**`Holds.tsx`** moved +15 after line 125:
- `RELEASABLE_OVERLAY` `:179`, `HOLD_MS` `:192`, `HoldToSign` `:200`, `post` `:262`, `Unsigned` `:279`, `ReleaseAct` `:293`, `Holds()` `:574`, the 401 sentence `:599`;
- the engaged-overlay rule "From `engaged` there is no human act at all" `:351–356`.

**`holds.py`** `CardHolds` gains `ride_back: list[RideBackHold] = []`. `LateDisposition.tsx`'s `valid()` ignores the extra key.

**Journey 1** (the pair changed it):
- ⑤ code at `:580–605` (`b2 = self._beat(_ambiguous)` `:585`; ratify `:602`); `_ambiguous` `:223`;
- "a U3 step that ABSTAINS" `:107`;
- bound digest `65c7ab56…` on `stranger_sources.json:17`.

**Journey 2** is unchanged. Its digest `d9a7c75e…` is on line 18.

### E0.3 The four line slips, corrected

1. The scan's `assertEqual` is at journey 2 `:714` (message `:715–717`), not `:713`.
2. The scan's regex is at `:713`, not `:710–712` (`:710–711` build the source list).
3. U1w's σ `return True` is at `pipeline.py:729`, not `:720–722`.
4. The `setTimeout` guard is `test_no_console_act_commits_on_an_INLINED_setTimeout_literal` at `test_console_design.py:993–1070`. `:780–830` is the constant check.

## E1 — the design, amended

### E1.1 Additions to the one rule (plan §1.1)

- **(a) The result region (A6).**
  - Each surface keeps `said: string | null`, starting `null`. From the first commit on, **every branch the surface can render** includes `<p className="esccalm" role="status" aria-live="polite" tabIndex={-1}>{said}</p>` as its section's first child after the mark. For Storm that means the data, calm and refused branches; for Closing and Corrections, the data, render-nothing and refused branches.
  - Success sets `said` and moves focus with `useEffect(() => { if (said) ref.current?.focus() }, [said])`, the `ReportPage.tsx:84–86` shape.
  - Before the first act, no region renders. `Storm.test.tsx`'s six refused-branch `getByRole('status')` calls (`:56–79`, `:245–246`) run no act, so they still find exactly one status element.
- **(b) The unknown outcome (A3).** A fetch that rejects (no response) sets `said` to the "did not arrive" sentence and **re-reads the surface's own read**: a read, never a replay of the act. No sentence names a control the screen lacks.
- **(c) Committing twice (A11).** Every commit control is `disabled` while `sending`. For the hold buttons this is already so (`ready` includes `!sending`). The correction's `.quiet` commit must also be `disabled={sending || !ready}`.
- **(d) Lexicon reads.** A lexicon read is written `` sentence(`event:correction.issued`) `` in the backtick form (the `CaseRoom.tsx:348` shape).
  - `test_console_panel_sentences.py:814`'s `_LEXICON_CALL` strips only that form, so a quoted `sentence('…')` would reach the docket as prose.
  - No `??` is allowed (plan §1.1.8); render the call's value directly.
- **(e) The reserved-draft marker (A4).**
  - `<span className="exportnote">DRAFT — not seated</span>`: the exact text with an em dash; Switzer by inheritance; `--fs-fine`/`--ink-muted` by the existing `.console .exportnote` rule (`console-shell.css:251–255`). No new token.
  - Placement: the **next element sibling** of the element holding the reserved sentence, inside the same parent, separated by one space.
  - In a `.wnote` it reads `<b>{lead}</b>{' '}<span className="exportnote">DRAFT — not seated</span>{' '}The hold is the weight.`
- **(f) Loading and errored seats (A8).** While the seat is loading or errored, no opener and no unsigned sentence renders; only the mark and navigation. This is `SessionRead`'s posture (`ConsoleShell.tsx:76`), applied inside the region.

### E1.2 Screen A (plan §1.2), amended

- **Props and PR-34 (A7).**
  - ConsoleShell passes `<Storm session={seat} />`, the whole `SeatState`. It is not wrapped in `SessionRead` and **not keyed**.
  - Storm's read effect depends on its `acted` counter only, never on `session`.
  - Each row's act region is keyed on `JSON.stringify(session.at === 'in' ? [who.tenant_id, who.operator_id, who.handle] : null)`, SessionRead's identity triple.
  - The incumbent witness `ConsoleShell.test.tsx:965–1001` ("PR-34 existing gated reads follow ordinary sign-in": no queue re-read, and the same `.storm` node across sign-in) must stay green **unchanged**.
- **Markup (A9).**
  - The row's `.escwho` and `.escwhy` get ids from the card id. Every opener and the "Open the case-room" link carry `aria-describedby` naming both.
  - Openers carry `aria-expanded`.
  - The link gets `.console .storm .escact a.quiet { display: inline-block; text-decoration: none; min-height: 44px; }` (the `.signin a.fill` precedent, `console-shell.css:551–555`). `.quiet`'s own colour already outranks `tokens.css:28`.
- **The emergency hold, split by overlay state (A3; the `Holds.tsx:351–356` precedent).**
  - `contact_attempted`: the handoff sentence.
  - `engaged`: a sentence that names no act (E3.1).
- **The not-campus face reads the holds (A13).**
  - Opening it fetches `GET /api/console/cards/${card_id}/holds`: gated, and "the read that says which of the four is speaking" (`console_api.py:1292–1293`).
  - The hold renders only when `!live_overlays.includes(overlay)` and `unserved`, `in_flight` and `open_tasks` are all empty. Otherwise the face renders the clause's sentence and no hold.
  - The row's own `overlay`/`stale_pending` still decides whether the opener shows.
  - **I found no reason against it.** The cost is one gated read per face opened. A change between that read and the act is met by the store's 409. `rest_holds`, `correction_holds` and `ride_back` concern cards past triage, which `early_not_campus` never accepts.
- **The typed desk (A11).**
  - The route hold's `small` echoes the typed ref in mono: `routed by {name} to <span className="mono">{owner}</span> · reason required · sealed`.
  - The note names the net: the routed card's waiting clock (journey 2 ②, `:43` row; read, not driven for a manual route — E9).
  - `override()` checks only visibility (`route/apply.py:611–616`).

### E1.3 Screen B (plan §1.3), amended

- **The ride-back gate.** For a `reporter_ride_back` leaf, attestation now answers 409 in `ride_back.attestation_refusal`'s words while an ask stands, lapsed unanswered, or waits on a second No (`console_api.py:3343–3350` docstring; `verification.py:401`).
  - The face offers attestation by D3's rule and renders that 409 verbatim.
  - It **renders no ride-back word of its own**: `Holds.tsx:126–128` keeps them unrendered, "no sentence for it is seated".
- **The result (A2)** is his seated sentence verbatim: `Verified: the fix held, attested by {attested_by}.` (`SEATED_SENTENCES_2026-09-24.md:64`, ruling 90). `{attested_by}` is the server's `attested_by` (`verification.py:457`).
  - The pre-act consequence (reserved R6) survives **because its meaning differs**: it states, before the hold, what the act will do (§5.2's weight-note). His sentence is the record of the act after it. R6 is reworded so it does not paraphrase his headline.
  - His headline is still `null` in `lexicon.ts` (`'event:verification.confirmed': null`). Until an adjacent lexicon unit wires it (a checker change: the cite shape), this result is the only place his words render. The ledger keeps the raw word.
- **D3's leg (A19)** is in E5.

### E1.4 Screen C (plan §1.4), amended

- **The correction fold.** The inner text renders his L410 sentence **when the harmed-refs field holds at least one ref**, and nothing otherwise (F2, first alternative, the build default; E7 F2).
- **Withheld bodies (A17/A22).**
  - Under the entry select: the reserved sentence R11a. The ledger read carries each entry's word, sequence, time, actor and payload **keys** only; values are withheld (`console/ledger.py:113–128`; §11-A22).
  - On each confession card: R11b.
- **The result (A2):** his `Correction issued` (the lexicon's `event:correction.issued`, L438), then a delegated tail whose meaning his sentence does not carry (timing and attribution): `It is sealed on the next beat, in {issued_by}'s name.` (`console_api.py:2572–2579`; the response's `issued_by`).
  - If the correction names harmed people, the second tail from E3.3.
  - The plan's "Correction drafted by {name}" is struck.
- **The commit** stays his `.quiet` "Draft correction" (L411), `disabled` while sending, and is not inside a `<form>`. Enter in an input submits nothing. Enter on the focused button is a native click; that goes to him in F3, not into a witness.

### E1.5 Not built (plan §1.5), amended

- **The ride-back act's operator face is its own unit** (the ask's operator face). It is outside U1, U1w, U2a and U2b.
  - The census counts it.
  - Its segment `ride-back` is in neither journey 2 tuple, so that unit adds it: a widening, entered in the register.
- **SC-3 also inherits this errata's rules:** result region, reserved marker, dockets and first reds.

## E2 — what the machine may not do (plan §2), two additions

9. **It never replays an act after an unknown outcome.** It re-reads only (`console_api.py:389`: "Never replay a named human's act automatically").
10. **It never offers not-campus while the holds read shows a clause holding.** It never renders a ride-back word no sentence is seated for.

## E3 — the words (replaces plan §3)

**Classes.**
- **"deleg."** is D10's delegated class. It lands under ruling 70/100; the unit's ordinary door and design door class it.
- **"RESERVED"** is D10's reserved class. It renders followed by the marker (E1.1(e)) until he seats it.
- **"his"** is his drawn (L-cite) or seated words.

These tables are the **source of each file's docket** (E4.1). The maker generates the docket from the built file with `human_strings` and checks it against the table; it is never hand-typed. Every sentence is ≤ 20 words.

### E3.1 `Triage.tsx` (the Storm row act region)

*These are the "act region's fragments" A5 asks to see. Under this errata they are docketed and do not escape tooth 4.*

| fragment | class |
|---|---|
| `DRAFT, not locked` | ruling 147 |
| `Open the case-room` | his L336/L344 |
| `Ratify this card` · `Route it by hand` · `Close as not the campus's` | deleg. |
| `Issue class` · `The one place it is about, by its ref` · `Urgency` · `Safety-adjacent` · `choose` · `yes` · `no` · `Why these claims are right, in your words` | deleg. |
| **R1** `Yes lets its notice reach people who opted out of routine notices.` | RESERVED |
| `The desk that takes it, by its ref` · `Why this desk, in your words` · `Why this is not the campus's, in your words` | deleg. |
| `Hold to ratify` · `Hold to route by hand` · `Hold to close as not the campus's` | deleg. |
| `ratified by {name} · reason required · sealed` · `routed by {name} to {owner} · reason required · sealed` · `closed by {name} · reason required · sealed` | deleg. (attribution) |
| **R2** `A named person owns these claims; the next beat routes the card.` · **R3** `The card lands on the desk you name.` · **R4** `This card closes as not the campus's.` | RESERVED |
| `The hold is the weight.` | his L306 |
| `a later ratification supersedes this one, and the record says so` · `the store does not check the desk ref; the routed card's waiting clock is the net` · `a verdict on the record — nothing here tells the reporter` | deleg. |
| `An emergency hold is live. Confirm the handoff in the case-room first.` (overlay `contact_attempted`) · `An emergency hold is live. The deflection has not reached the person, so nothing here releases it.` (overlay `engaged`) · `An open escalation holds this card. Answer its clock in the case-room first.` · `An audience on this card is still owed a notice. Settle it in the case-room first.` · `A notice on this card is still in flight. Settle it in the case-room first.` | deleg. |
| `what holds this card open could not be read` · `no operator is signed in — what holds a card open answers only to a witnessed seat` (`Holds.tsx:599`'s own words) · `the read failed ({status})` · `the read answered with no record` | deleg. |
| `Asking is free; acting signs your name. Sign in to act on this card.` | his L280 lead + deleg. |
| `Ratified by {name}.` · `Routed by {name} to {owner}.` · `Closed as not the campus's by {name}.` · `the act was refused ({status})` · `The act's answer did not arrive. It may have landed; the queue is read again.` | deleg. |
| `DRAFT — not seated` (×4, after R1–R4) | marker |

`Storm.tsx` itself gains **no human string**: the region's words live here, and the result text reaches Storm through `announce`. Its `UNRULED_SURFACES` entry is untouched.

### E3.2 `Closing.tsx`

| fragment | class |
|---|---|
| mark · section name `Closing and reopening this card` | 147 · deleg. |
| `this card's closing acts could not be read` · `no operator is signed in — closing a card's work answers only to a witnessed seat` · `the read failed ({status})` · `the read answered with no record` | deleg. |
| `work order · open in our own store` · `Why it closes` · `choose` · `A note, if you have one, in your words` · `Hold to close the work order` · `closed by {name} · cause required · sealed` | deleg. |
| **R5** `The work order closes in our own store.` | RESERVED |
| `done records the work done; it does not verify it` | deleg. |
| `verification · a person vouches for the work` · `Why no person can be asked` · `What was tested, how, and what you saw` · `If this weakens a person-facing check, why` · `Hold to attest the work` · `attested by {name} · evidence required · sealed` | deleg. |
| **R6** `Your attestation marks the card's work verified.` · **R7** `An attestation is the floor, never the default where a person can be asked.` (reclassed per A3) | RESERVED |
| `Verified: the fix held, attested by {attested_by}.` | his, seated (`SEATED_SENTENCES_2026-09-24.md:64`) |
| `a closed card · reopening is for correction` · `What was found after it closed, in your words` · `Hold to reopen for correction` · `reopened by {name} · reason required · sealed` | deleg. |
| **R8** `This card opens again for correction.` | RESERVED |
| `the close stays on the record; the reopening stands beside it` | deleg. |
| `Closed by {name}: {cause}.` · `Reopened for correction by {name}.` · `the act was refused ({status})` · `The act's answer did not arrive. It may have landed; this card is read again.` · `Sign in to close this work order.` / `…to attest this work.` / `…to reopen this card.` (after the L280 lead) | deleg. |
| `DRAFT — not seated` (×4) | marker |

### E3.3 `Corrections.tsx`

| fragment | class |
|---|---|
| mark · section name `Corrections to this card's record` | 147 · deleg. |
| `this card's record could not be read for a correction` · `no operator is signed in — correcting a card's record answers only to a witnessed seat` · `the read failed ({status})` · `the read answered with no record` | deleg. |
| `▸ Issue a correction — an event beside the original, never over it` | his L409 |
| `The correction reaches the same audience through the same machinery.` (only while harmed refs are typed) | his L410, seated A44 (`CaseRoom.tsx:344–353`) |
| `The sealed entry it corrects` · `choose` · `The notice whose guidance was wrong (a confession needs one)` · `none` · `Member refs of anyone it harmed, separated by spaces` · `What changed, in your words` · `A member ref is printable, with no spaces, at most 64 characters.` | deleg. |
| **R11a** `Each entry shows only its word, place and time; its body is withheld from this seat.` | RESERVED (A22) |
| placeholder `what changed (required)` · commit `Draft correction` | his L411 (F3) |
| `issued by {name} · reason required · sealed on the next beat` | deleg. |
| `Correction issued` | his, L438, via the lexicon |
| `It is sealed on the next beat, in {issued_by}'s name.` · `It names people it harmed; authorize its confession once it is sealed.` | deleg. |
| `a correction waiting for its apology` · `named by {actor}` · `When this apology stops being in effect` · `Hold to authorize the confession` | deleg. |
| **R11b** `Its words, the people it names and its notice are withheld from this seat.` | RESERVED (A22) |
| `signs {actor} · clock set by {name} · sealed` | deleg. (attribution; F5) |
| **R9** `Authorizes the apology to the people it named. A live STOP is not passed; that person becomes a last-inch task.` (the A3 cure: authorization only; `console_api.py:2679–2681`) | RESERVED |
| `an authorization through the fence, never a delivery` | deleg. |
| `Confession authorized. It is signed by {approved_by}.` · `the act was refused ({status})` · `The act's answer did not arrive. It may have landed; this card is read again.` · `Sign in to correct this record.` / `…to authorize this confession.` | deleg. |
| `DRAFT — not seated` (×3) | marker |

**The RESERVED list (for F6):** R1–R9, R11a and R11b, eleven sentences. The plan's R10 slot (the confession's accountability line) is reclassed as delegated attribution and goes to him as F5.

## E4 — paths and instruments (plan §4), amended

### E4.1 The dockets (A5; D12)

**As the hand's words require (specified).** In `test_console_panel_sentences.py`:
1. Add `SURFACE_DOCKETS: dict[str, tuple[str, ...]]`. Each tuple **equals** `tuple(human_strings(source(name)))`, order and repetition included (the `LATE_DISPOSITION_PENDING` equality shape, `:1304–1310`), and gets its own equality test.
2. Tooth 4 skips a string on a docketed surface only if it is in that surface's docket. This is the `SHELL_DOCKET` shape at `:1231`, generalised.
3. Tooth 4's pin `110` (`:1260`) becomes `110 + Σ len(docket)`, re-measured and never estimated. That is an anchor move.
4. The census tooth's `accounted` (`:1288`) adds `set(SURFACE_DOCKETS)`.
5. A "really there" check for each docket, as the shell's (`:1262–1268`).
6. The docket supplies **no authority**: each entry's comment names its class from E3.
7. U1 adds the mechanism and `Triage.tsx`'s docket; U2a and U2b each add one docket.

**The exact precedent, smaller (the alternative).** One `UNRULED_SURFACES` entry per file whose reason points at its docket, plus the docket's equality test (PR-35; register entry 10). No tooth-4 edit and no pin move.
- An unlisted fragment is still refused, by the docket's equality test rather than by tooth 4.
- **This is D12; the hand chooses.**

### E4.2 Each move stated as it is (for the register and the bypass door)

- **`ACT_PANELS` subjects more files.** Adding `Triage.tsx`, `Closing.tsx` and `Corrections.tsx` makes each a subject of the arming and clock guards; both completeness directions hold (`test_console_design.py:1074–1128`).
- **`READER_SITES` pins more readers** by equality, the typeof rule still applied:
  - `Triage.tsx` +2 (`${fallback} (${r.status})`, and the holds read's `the read failed (${r.status})`);
  - `Closing.tsx` +2;
  - `Corrections.tsx` +3 (post, ledger read, notices read). Duplicates count.
- **Journey 2's tuples flip at equal strength.** Segments move from "must not be drawn" to "must be drawn"; the union of 14 is unchanged.
- **The dockets bound the new surfaces** (E4.1).

### E4.3 JSON and sequencing (A14)

- `tools/stranger_sources.json` at `d3c31be4`: journey 1 is on **line 17** (`65c7ab56…`, moved by the pair), journey 2 on **line 18**.
- The pair lands first. U1 and U1w are built on the `main` that carries it.
- U1 re-binds line 18 and U1w line 17. Adjacent lines conflict in a three-way merge. **Whichever lands second re-cuts its one-line re-binding on the `main` of its day.** Its bypass door judges the contract as it stands on that `main`: one digest moved, the other thirteen, `reviewed_base` and `required_ids` unchanged.
- Because the pair lands first, no unit re-doors the pair's contract.

### E4.4 Stale sentences, rewritten by the unit that makes them stale (A15)

**U1:**
- `Storm.tsx:24–27` ("READ-ONLY, deliberately …").
- `ConsoleShell.tsx:704–716` ("no way to pick a card … disappears the day the case-room door exists").
- `ConsoleShell.tsx:791–794` ("… door (L344), which needs the act surfaces — phase 3").
- `ConsoleShell.tsx:871–873` ("rows offer no acts").
- Journey 2:
  - `:189–190` ("The ten console acts …"): count-free wording;
  - `:194–195` (`WITH_SCREEN`'s comment): names the triage acts;
  - `:715–717` (message "one of the ten acts"): count-free;
  - `:43` (⑤ row title) and `:74–75` (the cure line).

**U2a and U2b:** the same journey 2 lines again, for their segments.

**Not a maker's edit:** DESIGN.md's §11 rows A23/A27 (the door now exists) are his register (F1).

**Comments must never spell `/<segment>` of a still-unscreened act** (plan §1.1.9).

### E4.5 D3's leg and U2a's list (A19)

- `packages/spine/console/disposition_read.py` gains `resolve`, selected beside `base` (`:103–105`).
- `packages/spine/tests/test_disposition_preflight.py` gains one leg beside `:181` (E5).
- U2a's done list adds `python3 -B tools/archmap.py --check` → exit 0.
- The door settled the plan's §9.7: that module asserts keys one at a time and pins no key set, and `LateDisposition.tsx`'s `valid()` ignores extra keys.

## E5 — the witnesses (plan §5), amended

- **Waits (A10).** Every test `setTimeout` names a drawn clock (`HOLD_MS * 3`, `HOLD_MS + 120`); `test_console_design.py:1021–1026` refuses any other. Each new test file imports `HOLD_MS` from its own module.
- **First reds, named truthfully (A10).**
  - Each new test file (`Triage.test.tsx`, `Closing.test.tsx`, `Corrections.test.tsx`) imports its new module, so before the build its first red is **the collection error** (`Failed to resolve import "./Triage"`, and so on): the file fails with 0 tests run.
  - Journey 2's first red is `:714`'s `assertEqual` once its tuples are moved.
  - At the same commit, `check_source()` refuses (ruling 123's condition 3).
- **Commit order (A10).**
  1. Witnesses and journey 2's tuple move (red).
  2. The build (vitest green; the three checker lists now red, which is the incumbents biting).
  3. The checker lists and the docket (green).
  4. The re-binding, after the ordinary door signs journey 2's bytes.
- **Blocks (A10).** The close act and the confession act, which post no `reason`, are each their own column-zero function without `const [reason, setReason]`. `test_reason_visible`'s `blocks()` skips them (`:923–924`). The attestation's state is named `evidence`, not `reason`.

**Amended witnesses**
- **V1:** the expiry is posted as `new Date(local).toISOString()` and matches `/Z$/`; asserted by that equality, so it is independent of the machine's time zone (CI runs UTC, this machine IST). Empty optionals are omitted.
- **V3**, scoped as A9 asks:
  - Enter on a hold button commits nothing (the keydown swallows it);
  - Enter in any correction input commits nothing (no form);
  - Enter on the focused "Draft correction" is a native click and goes to F3 instead.
- **V4** adds A6: after an act whose re-read returns the calm, render-nothing or refused branch, the region still holds the result and keeps focus.
- **V7** adds A4: each rendered RESERVED sentence's `nextElementSibling` is `span.exportnote` with text exactly `DRAFT — not seated`, and the count of such spans equals the RESERVED sentences rendered in that state.
- **V10 flips:** L410 is present iff at least one harmed ref is typed.

**New witnesses**

| # | failure mode | construction / first red / σ |
|---|---|---|
| V11 (A7) | a seat change re-reads the queue or leaves an old seat's draft | `ConsoleShell.test.tsx:965–1001` stays green unchanged; plus a `Triage.test.tsx` case: a changed identity triple closes an open face, and no second `/api/console/queue` GET follows. σ: add `session` to Storm's effect deps |
| V12 (A8) | an unsigned or opener region during a loading or errored seat | `session` loading and error → no opener, no "Sign in"; mark and link present. σ: treat loading as out |
| V13 (A11) | two permanent corrections from a double click | with the POST held pending, two clicks → exactly one POST; the same for a hold released and re-held while sending. σ: drop `sending` from `disabled` |
| V14 (A13) | not-campus offered while a hold clause holds | opening the face GETs `/holds`; with `unserved` or `in_flight` non-empty, or a live overlay, no `.signhold` renders and the clause's sentence does; a 401 or failure renders its admission. σ: skip the holds check |
| D3 leg (Python, shard 3) | attestation offered where the work is not recorded done | in `test_disposition_preflight`, `facts['resolve']` equals the card's `cards.resolve` before and after the close. **First red at `d3c31be4`: `KeyError: 'resolve'`.** σ: drop `resolve` from the SELECT. +0 s (a leg in an existing test) |

**Seconds.** Vitest baseline at `d3c31be4`: 371 tests, 30.62 s. The new files are estimated, not measured.

## E6 — decisions (plan §6), amended

- **D1, D2, D3 (a), D4, D5 (journey 1 ⑤), D8, D10 and D11 stand as first recommendations.** D11 adds the anchor's `inline-block`.
- **D6 (`<select>`) and D7 (`datetime-local`) move into F1 for his lock** (A17). The build default is unchanged.
- **D9:** 29 / 15 / 14 → 18/11 → 21/8 → 23/6 (E0.1).
- **D12 (new) — the docket mechanism.**
  - (1) As specified in E4.1, the hand's words: tooth 4 reads per-surface dockets. This follows A5 as worded and adds no whole-file exemption.
  - (2) The PR-35 precedent exactly: an `UNRULED_SURFACES` entry and a docket equality test per file. Smaller: no tooth-4 edit, no pin move. An unlisted fragment is still refused, by the equality test.
  - The hand's decision governs. I record that its cited precedent is (2).

## E7 — forks for the founder (replaces plan §7)

**What can be built without waiting: everything, on the defaults stated.**

- **F1 — the weekly lock, and what it now covers.**
  - the three screens;
  - **D6** and **D7**, controls his drawing never had;
  - **A22:** whether the screen says the bodies are withheld (built default: yes, as RESERVED R11a/R11b);
  - **A23/A27:** the drawn door "Open the case-room" now exists on queue rows. His own A23 said the `?card=` address "disappears the day the case-room door exists"; the door uses it, so both remain;
  - **A31's open half:** acts on queue rows rather than act cards, now on triage rows too.
- **F2 — his L410 sentence, rewritten from the record (A1).**
  - His sentence already renders, seated, on the confession line (`CaseRoom.tsx:344–353`: "A44 confession:sealed · L410 · A44-RAT 2026-08-16").
  - On a reopened card the confession rides its frozen audience-of-record (`console_api.py:2776–2779`; `correction.py:117–118`).
  - What the tree lacks is the re-notify wiring for a routine correction: "THE WIRING … is NOT built here" (`correction.py:9–11`).
  - Options:
    1. render it in the correction fold only when harmed people are named (**first**, the build default);
    2. withhold it until routine re-notify is wired (second);
    3. always.
- **F3 — his drawn plain commit for the correction (A12, A3).** Following the drawing (a `.quiet` click, no hold) is lawful: the correction sends nothing. He should know three facts:
  - a harm correction on a reopened card **holds the card's return** (`awaiting_confession`, `correction.py:183–186`) until a confession ends;
  - the act is **not idempotent**: every click appends one permanent `correction.issued`;
  - Enter on the focused button is a click.
  - His label "Draft correction" names a draft where the built act appends permanently.
  - Options: keep his button and label (**first**); a hold like its siblings, and/or a new label from him (second).
- **F4 and F5** are as in the plan.
- **F6 — words to seat:** R1–R9, R11a and R11b (E3). Default: rendered with `DRAFT — not seated`.
- **F7** is as in the plan.
- **F8 — the copy guard's order (A18).**
  - D10 v3 (LK-1) is not on `main`. Its addendum wants an exact `COPY_CATALOG.json` entry per fragment, two reviewers approving each, "No file-wide exemption", and it keeps acceptance behaviour reserved to him.
  - The dockets list exactly the fragments the catalog needs. For a delegated entry the unit's ordinary and design doors are the "same two independent … reviewers" (addendum `:33`).
  - **The risk:**
    - the guard may refuse the eleven RESERVED drafts, leaving §5.2's consequence slots empty on send acts until he seats them;
    - it may reclass some delegated fragments;
    - it may treat plan-option (2) (`UNRULED_SURFACES`) as the file-wide exemption it forbids.
  - Whether v3 admits a "DRAFT — not seated" class is his (reserved acceptance behaviour).

## E8 — the cut (plan §8), amended

- **Order.** The pair lands. Then U1 ∥ U1w are built and land one after the other (the second re-cuts its JSON line). Then U2a, then U2b.
- **The ride-back act's face is a separate unit,** outside these units.
- **Done lists:**
  - vitest `Test Files  12/13/14 passed` and `Tests  N passed (N)` with N > **371**;
  - `python3 -m unittest …test_console_panel_sentences` → `OK`, with tooth 4's pin re-measured under D12 (1);
  - U2a adds `python3 -B tools/archmap.py --check` → exit 0, and `SPINE_TEST_WORKER=<id> python3 -m unittest packages.spine.tests.test_disposition_preflight` → `OK`.
- **Row moves** are the hand's under ruling 125. D9's figures give the counts. G-A7-a stays RED.

## E9 — what the plan could not establish (plan §9), amended

- **Settled by the door:** §9.1 (`test_suite_integrity` pins no count), §9.2 (no-reason acts pass as their own blocks) and §9.7.
- **Added:**
  - whether a mistyped manual route's card opens the routed clock (journey 2 ② was read, not driven for a manual route);
  - how v3 classes the RESERVED drafts;
  - whether `notices.correction_event_id` always carries the `correction.issued` event's own id, which Screen C's "already confessed" predicate needs (not read at `confession.py`).

---

## WHAT GOES TO THE FOUNDER from this plan

*Nothing here is resolved by the errata. Each item: the question, what it decides, the first and second recommendation, and what is built meanwhile.*

1. **Do you keep or strike the three new operator screens?**
   - The screens: acts on the queue rows (ratify, route by hand, close as not the campus's); a "Closing" stack on a card (close a work order, attest the work, reopen); a folded "Issue a correction" and a confession card under the case-room.
   - *Decides:* whether these derived screens become locked design.
   - *First:* lock them as built after their design doors. *Second:* strike the queue-row placement, and the triage acts are rebuilt on the card view.
   - *Meanwhile:* built and landed, marked "DRAFT, not locked".
2. **May the console use a dropdown list?** Your drawing has none; the screens use one for urgency, the attestation reason, the close cause, and the choice of entry and notice.
   - *First:* keep the dropdown. *Second:* typed words, which the system refuses if wrong.
   - *Meanwhile:* dropdowns.
3. **May the console use the browser's date-and-time picker for when an apology stops being in effect?** Your drawing has none.
   - *First:* keep it. *Second:* a typed date and time.
   - *Meanwhile:* the picker.
4. **Should the correction and confession screens say that the correction's text, the people it names and the notice it corrects are hidden from the operator?** (Your open question §11-A22.)
   - *First:* yes, in one sentence each. *Second:* say nothing until you rule on A22.
   - *Meanwhile:* the sentences show, marked "DRAFT — not seated".
5. **The "Open the case-room" button from your drawing now exists on each queue row.** You wrote that the card's web address would disappear once it did (§11-A23). Keep both?
   - *First:* keep both, since the button uses the address. *Second:* the button only.
   - *Meanwhile:* both.
6. **Should acts on a queue row sit in the row, or open their own act card?** (The open half of §11-A31, now on triage rows too.)
   - *First:* in the row. *Second:* an act card.
   - *Meanwhile:* in the row.
7. **Your sentence "The correction reaches the same audience through the same machinery."** It already shows on the confession line. Should it also show in the correction fold?
   - *First:* only when the operator names harmed people. *Second:* not until routine corrections re-notify their audience, which is not built.
   - *Meanwhile:* only when harmed people are named.
8. **The correction's commit is your drawn plain button "Draft correction", with no hold.** Each press adds a permanent correction. A correction naming harmed people on a reopened card keeps the card from closing again until its apology ends. Enter on the button presses it. Keep the plain button and the word "Draft"?
   - *First:* keep your button and label. *Second:* a hold like the other acts, and/or a new label from you.
   - *Meanwhile:* your button and label.
9. **The confession's consequence line cannot say how many people will be told.** The count is hidden from this seat until the act. Accept a sentence without a number?
   - *First:* yes. *Second:* the console reads the count, which opens §11-A22's disclosure.
   - *Meanwhile:* the sentence without a number.
10. **One operator may set when a colleague's apology stops being in effect.** The screen shows "signs {the correction's author} · clock set by {the operator}". (Your open flag §11-A39.)
    - *First:* allow it, shown. *Second:* only the author may set the clock.
    - *Meanwhile:* allowed and shown.
11. **Seat, strike or amend these eleven sentences.** Until you do, each shows followed by "DRAFT — not seated".
    - `Yes lets its notice reach people who opted out of routine notices.`
    - `A named person owns these claims; the next beat routes the card.`
    - `The card lands on the desk you name.`
    - `This card closes as not the campus's.`
    - `The work order closes in our own store.`
    - `Your attestation marks the card's work verified.`
    - `An attestation is the floor, never the default where a person can be asked.`
    - `This card opens again for correction.`
    - `Authorizes the apology to the people it named. A live STOP is not passed; that person becomes a last-inch task.`
    - `Each entry shows only its word, place and time; its body is withheld from this seat.`
    - `Its words, the people it names and its notice are withheld from this seat.`
12. **When the copy guard (D10 v3) lands, may an unseated draft of a sentence reserved to you still show, marked "DRAFT — not seated"?** Otherwise its slot stays empty until you seat it.
    - *First:* yes, marked. *Second:* empty until seated.
    - *Meanwhile:* not yet in force; the drafts show marked.

---

## What I could not verify

- **Everything a browser would show:** rendering, the dark-theme native dropdown and picker, focus rings, 375 px layout, input-boundary contrast, real screen-reader announcements.
- **Any vitest case for the new files, and journey 2's red-first run.** No code exists yet, and I ran no container.
- **The manual-route clock net:** read in journey 2 ②, not driven.
- **How the D10 v3 guard classes or accepts these fragments.** It is not on `main`, and I did not read it on LK-1's branch.
- **The confession predicate's premise:** that `notices.correction_event_id` equals the `correction.issued` event's id (`confession.py` not read).
- **U1w's σ run and seconds:** read, not driven.
- **The exact new tooth-4 pin under D12 (1).** It depends on the built files; the maker re-measures it.

## Closure

- **Worktree removed.** `git -C "<W2>" worktree remove --force "<S>/4731/wt"` → exit 0; `worktree list | grep -c 4731` → 0; `status --porcelain` was 0 before removal. The copied `node_modules` went with it.
- **Files written, under `<S>/4731/` only:** `routes.py`, `routes-d3c31be4.txt`, `vitest-d3c31be4.log`, plus the earlier plan's working files.
- **No container, no network, no `gh`, no push, no stash, no `cd` or `&` chain.** No walled path was opened.
- **Clock:** Wed Sep 30 18:29:51 IST 2026 (12:59:51 UTC), read from `date`.
