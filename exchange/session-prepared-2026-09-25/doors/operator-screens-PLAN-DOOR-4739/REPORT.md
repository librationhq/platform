*Saved by the orchestrator from door 4739 (the plan door on the operator screens)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4739 — the PLAN door, with a design door's eye, on investigator 4731's plan for the operator screens the console lacks

## Basis

- **Who I am.** I am door 4739 (Claude Opus 5.5). My definition pins extra-high effort; the founder asked for high. I ran as configured and cannot observe my own effort level.
- **What I did not do.** I wrote no part of this plan. I made none of its witnesses, built none of its screens and drafted none of its words. I spawned no agent. The only files I wrote are working files under `<S>/4739/`.
- **What I judged.** `exchange/session-prepared-2026-09-25/investigations/operator-screens-PLAN-INV-4731/PLAN.md` in C, 673 lines, read whole. It was judged as amended by the hand's decisions in my unit brief: the first recommendation on every one of D1–D11, and the sequencing of U1w and the JSON re-cut.
- **Tips.**
  - `origin/main` in W2 is `aec4670ba83f7613a85f83a33628e2034ffa5c3e` (`git rev-parse origin/main`). I read and measured in my own detached worktree `<S>/4739/wt` at that sha.
  - C's HEAD is `822cd0bb`. The plan read C at `9062cac4`; the files I cite from C are unchanged in substance.
  - **`claude/r17-integration` in W2 is now `fc7782e3`, not the `8255e63d` the standing plan brief names.** It is 15 commits above `aec4670b`.
- **Read whole:**
  - both of my briefs, the investigator's brief and `STANDING-PLAN-BRIEF-r17.md`;
  - `exchange/THE_HANDOFF.md` §2, §3, §4.7 and §8 with §8.8;
  - `exchange/TESTING_DOCTRINE.md`, `exchange/STANDING_AUTHORITY.md` and `exchange/RULINGS_2026-09-30.md`;
  - `design/console/DESIGN.md`, all 1,111 lines, every §11 row A1–A45 included, read in chunks;
  - door 4723's Ledger-cutoff design report and PR-177, PR-178 and PR-181 (C, `exchange/PRESUMED_RULINGS.md`);
  - `Storm.tsx`, `LateDisposition.tsx` and `console/disposition_read.py`.
- **Read in part:**
  - `exchange/CHECKER_CHANGES.md`: entries 1, 9, 10, 14 and 23 whole, and the headings of the rest;
  - `design/ACCESSIBILITY_MATRIX.md`: the header and the cited rows. `grep -c "^| \[[0-9]"` gives 50;
  - D10's addendum;
  - rulings 69 and 70;
  - `exchange/SEATED_SENTENCES_2026-09-24.md` §3–§4;
  - the locked candidate at L71, L118–131, L170–182, L280, L306, L320–416 and L438;
  - every cited block of `console_api.py`, `ratify.py`, `route/apply.py`, `correction.py`, `verification.py`, `workorder/store.py`, `statespec/model.py`, `pipeline.py`, `queue.py`, `ledger.py`, `notice_read.py`, `holds.py`, `release.py`, `Holds.tsx`, `ConsoleShell.tsx`, `CaseRoom.tsx`, `console-shell.css` and `console-tokens.css`;
  - the incumbent instruments the plan names: `test_console_design`, `test_console_panel_sentences`, `test_console_lexicon`, `test_reason_visible`, `test_suite_integrity`, `test_readability_floor`, `test_journey_2` (whole ⑤ and the scan), `test_journey_1`, `test_stranger`, `tools/stranger.py::check_source`, `test_capability_ledger`, `test_disposition_preflight`, `Storm.test.tsx`, `ConsoleShell.test.tsx` and `a11y.test.tsx`.
- **What I ran, all in my own worktree:**
  - **My own census over the app's route table** (`<S>/4739/tools/routes.py`, which imports the app and flattens FastAPI 0.141's included routers; output `<S>/4739/routes.txt`). Result: 64 routes; `POST: 35 | POST under /api/console with require_operator: 28`; no PUT, PATCH or DELETE.
  - **My own screened-act scan** (`<S>/4739/tools/screened.py`: each act's path with its template holes, over non-test web sources). Result: `acts=28 screened=15 unscreened=13`.
  - **An AST read of every GET handler** in the three routers for write calls. It found none; the hits were docstring words and SELECTs.
  - **`evals/statespec_shards` imported read-only**; I never called `main()`. Result: `modules 153`, `sizes [26, 26, 26, 25, 25, 25]`, `check_complete []`. Journey 2 is in shard 2, journey 1 in shard 1, `test_disposition_preflight` in shard 3 (1-based).
  - **`shasum -a 256`** of journey 2 gives `d9a7c75e87c6287c…` and of journey 1 `ee9e7606f33f947b…`. Both equal their bindings in `tools/stranger_sources.json` (14 files; `reviewed_base` `ac26388c…`).
  - **Not run:** no container, no database test, no vitest and no build. Every prediction I judge below is settled by reading, or listed under Could not verify.
- **Clock:** Wed Sep 30 18:11:44 IST 2026 (12:41:44 UTC), read from `date`.

## Findings

### 0. The plan against the bytes (the standing plan-door charge)
- **What checks out.** I checked about 70 cited paths, symbols and lines by printing each one. Every quoted behaviour I checked is true of `aec4670b`.
  - The "brief is wrong" section is right on every count: 43 = 28 POST + 15 GET in `console_api.py`; 12 in `app.py`; 5 = 2 POST + 3 GET in `session.py`; `Entry.tsx` has no test; 11 vitest files.
  - Journey 2's bodies are at the lines cited.
  - The request models are as quoted.
  - The lawful states are as quoted: `model.py:57–60`, `:246–253`, `:266–271`, `:273–279` and `:810–818`; `verification.py:235–241`; `store.py:676` and `:785`.
- **Four line numbers are wrong** (A15). The things they point to are unambiguous.

### 1. The census
- **The definition is the right one, and the route table confirms it.** I read the dependency tree of every route through the app object, not the nine-lines-after-the-decorator text rule the plan used. The result is the same:
  - 28 operator POSTs;
  - 15 of them named by a non-test source; 13 not.
  - The 13 are the ledger's ten (#16–#25) plus 0127's three (#26–#28).
- **No act seals in an operator's name outside the definition.**
  - Every gated GET (`export`, `ledger`, `ledger/as-recorded`, `holds`, `late-disposition`, `stale`, `escalations`, `quarantine`, `dispatch`, `health`, the three handoff reads, `whoami`) reads only.
  - No producer of any `access.*` view literal exists in `packages/`; `grep` finds them only in `statespec/model.py:758–759` and a comment.
  - The POSTs outside the definition are session login and logout (logout only deletes the cookie, `session.py:861–869`), the member's own POSTs and the provider webhooks.
- **One fact the plan could not have known.** r17 at `fc7782e3` adds `POST /cards/{card_id}/ride-back` (`console_api.py:3405`, `Depends(require_operator)`). Once the pair lands, the census is 29 acts with 14 unscreened (A14).

### 2. Each screen, derived or invented; and F7, "locked"
- **What "locked" means in the law and the record.**
  - The law locked the candidate drawing on 2026-08-11 (`DESIGN.md:3–6`), and "the structure is the founder's and is SEALED … Nothing here invents a screen, a control, or a hierarchy the candidate does not draw" (`DESIGN.md:13`).
  - `Storm.tsx:5` says the screen was built from that lock. `UNRULED_SURFACES`' Storm entry: "The LOCK was on the screen, not on its sentences".
  - Ruling 147 (the hand's reading) keeps DESIGN.md "law and sealed in structure" and lets derived screens land marked, to be struck and rebuilt.
  - PR-177 and PR-178 already applied 147 to a new control on a locked screen (the Ledger, Screen 4): marked, doored SAFE by 4723, landed as L6.
  - The drawn storm case card itself carries an act row (`.caseact`, L334–336, L342–344).
  - The shell anticipates acts on these rows "in the escalations grammar, with the seat's name" (`ConsoleShell.tsx:871–873`).
- **My answer: adding a marked act region to the Storm row is within ruling 147 and needs no word from him before it is built.** It goes to his weekly lock (F7); a strike is rebuilt as D1(2).
- **The locked parts stay undisturbed only if:**
  - the region is appended below `.escmeta` and the kicker, `escwho`, `escwhy`, `escmeta`, the brief, the served order, the calm and refusal branches and loading-is-nothing are byte-unchanged;
  - two things are handled that the plan leaves open: the read lifecycle after an act (A6, A7) and the stale "read-only" prose (A15).
- **Derivation, element by element.** Every atom the plan reuses has a rule in the sheets. I counted each by `grep`: `.escwhat`, `.esckick`, `.escwho`, `.escmeta`, `.escact`, `.reasonlabel`, `.reasonin`, `.actrow`, `.signhold`, `.holdring`, `.wnote`, `.wmeta`, `.unsigned`, `.refused`, `.escrefused`, `.esccalm`, `.esccard`, `.quiet` and `.exportnote`.
  - `.closing` and `.corrections` join the shared section rule (`console-shell.css:595–599`), on the C5-8 precedent.
  - The `.grave` rules are transcribed from the drawing (L174–180), on the `.stormbrief` precedent. All tokens used are rungs (`--fs-meta`, `--fs-note`), and the `font:` shorthand ends in `var(--ui)`.
  - Two elements have no place in the law: the console's first `<select>` (D6) and its first `datetime-local` (D7). The plan says so. The hand settled both as orchestrator decisions, which leaves them out of the founder's strike list (A17).
  - Placements: A on the row (the drawn `.caseact` position); B between Holds and LateDisposition (no drawing; A27/A29's class); C at the foot of the case-room ("gravity folds down", §5.6). All are lawful compositions.

### 3. The acts as a person performs them
- **Bodies.** Every body equals its route model and the E\* rehearsal's body. `RatifyIn`, `ManualRouteIn`, `DispositionIn`, `CloseIn`, `AttestIn`, `ReopenIn`, `CorrectionIn` and `ConfessIn` all read as the plan quotes. `harmed_recipients` defaults to `[]` (`console_api.py:2528–2530`), so sending `[]` is lawful.
- **The expiry must be sent timezone-aware.** A naive `datetime-local` value would parse to a naive datetime. `body.expiry <= datetime.now(timezone.utc)` (`:2703`) would then raise a TypeError, which is a 500. The plan's `new Date(v).toISOString()` avoids this; the witness must pin the `Z` form (A10).
- **Every lawful state and refusal has a face in the plan's states table.** Three gaps:
  - the unknown-outcome and failed re-read paths (A6);
  - the not-campus holds the plan leaves to the 409, although a gated read names them (A13);
  - the free-text desk ref, which the store accepts even when wrong (A11).
- **The hold and unsigned grammar is the house's.** `Holds.tsx:185–270`, read.
- **F3: following his drawing is safe for the correction.**
  - `issue_correction` stages and sends nothing (`correction.py:37–105`). The send, the confession, keeps the 900 ms hold.
  - §5.6 and DON'T 9 both give grave acts a typed reason and a `.quiet` commit, and DON'T 9's hold is for sends.
  - Three caveats go to him with F3:
    - the act is not idempotent (A11);
    - Enter on the focused button is a native click (A9);
    - on a reopened card a harm correction holds the return until a confession ends (`correction.py:183–186`, `awaiting_confession`). A mistaken harm naming is therefore not free, and the drawn label "Draft correction" names a draft where the built act appends permanently (A12).

### 4. The words
- **Each of the nine drafts renders with "DRAFT — not seated", per the plan's §3.** No element, voice or witness is specified for that marker (A4).
- **Two restate seated sentences in other words:**
  - the correction result versus the lexicon's `event:correction.issued` → "Correction issued" (`lexicon.ts:181`, L438);
  - draft #6 and the attestation result versus his seated `verification.confirmed` headline, "Verified: the fix held, attested by {actor}." (`SEATED_SENTENCES_2026-09-24.md:64`).
  - So "none is in `lexicon.ts`" is true of the strings, not of their meanings (A2).
- **One promises what the act does not do.** Draft #8 says "are told". The confession never passes a live STOP, an unreached person becomes a task, and a send can be refused (`console_api.py:2667–2671`) (A3).
- **Three delegated fragments are untrue or out of class:**
  - the engaged-overlay instruction (`release.py` confirms only from `contact_attempted`; `Holds.tsx:340` says no human act exists for `engaged`);
  - "read the queue again" (Storm has no re-read control);
  - "an attestation is the floor, never the default where a person can be asked", which is policy meaning and so reserved (A3).
- **F2 misstates the record.** His L410 sentence is already seated at `A44-RAT 2026-08-16` on CaseRoom's confession line (`CaseRoom.tsx:344–353`, key `confession:sealed`). The plan does not cite that (A1).
- **The D10 risk.** The v3 guard (LK-1) is not on `main`. Its addendum requires an exact `design/console/COPY_CATALOG.json` entry per fragment, with two reviewers approving classification and truthfulness, and says "No file-wide exemption is added". That collides with the plan's whole-file `UNRULED_SURFACES` entries, whichever lands first (A18).

### 5. The instruments
- **Do the moves refuse strictly more, as the plan says? Not all three.**
  - **`ACT_PANELS`:** strictly more. New files become subjects of the arming and clock guards; both completeness directions hold (`test_console_design.py:1074–1128`).
  - **`READER_SITES`:** pinned by equality, with the typeof rule still applied (`test_console_lexicon.py:1233–1291`). No weakening. Duplicate rows count, so Corrections' two reads are two rows.
  - **`UNRULED_SURFACES`:** a whole-file exemption from tooth 4. The module's own words: "an unratified sentence on one of these five still escapes" (`test_console_panel_sentences.py:161–165`). Adding three files enlarges the hole; the census tooth reads the entry lawful (`:1275–1302`). The newest precedent bounded a new surface with an exact pending docket (`LATE_DISPOSITION_PENDING`, `:1304`; register entry 10, PR-35) (A5).
  - **Journey 2's tuples:** a flip of equal strength. Three segments move from "must not be drawn" to "must be drawn"; the union of 14 is unchanged.
- **Ruling 123.** The plan's five conditions match the ruling's selected text. Condition 3's refusal command is right (`stranger.py:132–150`; `test_stranger.py:385–395`).
- **What the bypass door will be asked.** The three lists and the tuples as characterised above. Journey 2's one digest (the other 13, `reviewed_base` and the required ids unchanged), and ruling 123's own question answered separately.
- **The plan's §9 unknowns, settled.**
  - `test_suite_integrity` pins no count. It checks that every defined test is collected, that no name is defined twice, that no test is structurally unreachable, that none is skipped or expected-to-fail, and that each database-touching TestCase builds its own database. The units obey it and do not change it.
  - `test_reason_visible` accepts an act that posts no reason **when that act is its own column-zero block without `const [reason, setReason] = useState`**: `blocks()` skips it (`:923–924`).
  - Within a block that carries the marker, every posted `reason` must be gated. Each `ACT_PANELS` file must yield at least one marked act (Closing through reopen, Corrections through the correction) and must import the shared gate (A10).

### 6. Accessibility as designed
- **Tied to rows and witnesses:**
  - V4 is tied to 2.4.3 and 4.1.3, in `a11y.test.tsx`'s shape (`:173–217`). The pattern (a live region whose text changes, focus moved to it) is `ReportPage.tsx:84–86`.
  - V3 is tied to 2.1.1 and 2.5.2; V8 to 1.3.1, 2.4.6, 3.3.2, 2.5.3 and 4.1.2; V7 to the mark as text.
  - The 44px rule maps to no row, correctly: 2.5.5 is AAA and not among the 50.
- **Designed-in gaps:**
  - the result region unmounts in Storm's calm and refused branches and in Closing's render-nothing branch (A6);
  - repeated per-row accessible names; no `aria-expanded` on the face openers; the `min-height` on an inline `<a>` never applies (A9).
- **For the founder's auditor (browser only):**
  - native `<select>` popups and the `datetime-local` picker in the dark theme. No `color-scheme` is declared in any sheet (`grep`);
  - a double announcement when focus lands on a live region;
  - the `▸` glyph read aloud in the summary;
  - hairline-only empty inputs on `--raised` (door 4723's A3 class);
  - the 375px layout of a five-field face inside a row.

### 7. The cut
- **What is buildable as written:**
  - U1 → U2a → U2b in series over the shared files;
  - U1w on the main after the ride-back pair;
  - three doors per landing;
  - the ledger rows moved by the hand under ruling 125, by the ledger's own rules (`test_capability_ledger.py:570–591`, `:652–655`, `:668–680`, read). G-A7-a stays RED (an `ac` row with an `UNMEASURED` floor).
- **Makers would have to ask about these** (A4, A6–A11, A14, A15, A19):
  - the marker element;
  - result-region survival;
  - the PR-34 witness;
  - the loading seat;
  - test-wait naming and time zone;
  - the order of the witness commit;
  - the stale prose to rewrite;
  - the adjacent-line JSON conflict with the ride-back pair (journey 1 on line 17, journey 2 on line 18);
  - `archmap --check` and D3's leg.

### The design door's five, applied to the plan
- **(1) Derived:** yes, apart from the two new control types named in A17.
- **(2) Words:** A1–A4.
- **(3) The mark:** once per region, as text, in `.exportnote`, witnessed by V7. Door 4723's A6 coupling carries over.
- **(4) A person's use:** A6–A11.
- **(5) The founder's screenshot:** below.

## What a person sees

The person is the operator. No member's or recipient's words change.

- **Storm, per triage row.** Below his row atoms, in order:
  - a small grey "DRAFT, not locked";
  - an outlined "Open the case-room" (his L336/L344 words);
  - one to three outlined openers.
- **With one opener open,** a stack of sunk wells:
  - for ratify: two text fields, two dropdowns (urgency, safety-adjacent) and a reason;
  - a white-ink hold slab carrying "ratified by {name} · reason required · sealed";
  - a weight-note, with a RESERVED consequence followed by "DRAFT — not seated".
- **What he may misread:**
  - the same mark and the same button names repeated on every row;
  - OS-drawn dropdown chrome his drawing never had.
- **After an act,** a result sentence in the calm face, which takes focus, and the queue re-reads.
- **What stays uncertain for the operator:**
  - whether an unknown-outcome act landed (no re-read control);
  - whether a typed desk ref exists;
  - on an emergency row, whether the "confirm the handoff" instruction is possible at all.
- **Card view:**
  - under the case-room, his grave fold "▸ Issue a correction — an event beside the original, never over it", with his L410 sentence withheld;
  - a select of `literal · seq · time` entries, a notice select, member refs and his `what changed (required)` placeholder, with a `.quiet` "Draft correction";
  - for each sealed correction naming a notice, a card "a correction waiting for its apology" with a date-time field and a hold. It signs under the correction's author and names the seat as the one who sets the clock;
  - between the holds and the late-disposition facts, a "Closing" stack when an act applies: close cause and note; attestation code, evidence and override; reopen reason.
- **The operator is never told** that the correction's words, the harmed set and the corrected notice are withheld from this seat (A17, his A22).

## BLOCKING

**None.**

## Advisory

- **A1. F2 misstates the record about his L410 sentence and omits his ratification.**
  - His L410 words already render, seated (`CaseRoom.tsx:344–353`: "A44 confession:sealed · L410 · A44-RAT 2026-08-16"), on the confession line of a notice that corrects an event.
  - On a reopened card the confession "rides its frozen audience-of-record" (`console_api.py:2767–2769`; `correction.py:113–118`).
  - What the tree actually lacks is the re-notify wiring for a routine correction: "THE WIRING … is NOT built here" (`correction.py:9–13`).
  - Cure: rewrite F2 with these three citations before it reaches him. Keep "withhold" only for the routine case, and offer a conditional render of his sentence when harmed people are named, which is nearer his drawing.
- **A2. Two results restate his seated sentences in other words.**
  - Use "Correction issued" (lexicon, L438) in place of "Correction drafted by {name}".
  - For the attestation result and draft #6, use his seated "Verified: the fix held, attested by {actor}." (`SEATED_SENTENCES_2026-09-24.md:64`), or put the divergence to him. This is one home per meaning, A44 row 2's rationale.
- **A3. Words to cure before build.**
  - Draft #8 "are told" claims delivery. Reword so it claims only authorization through the fence and names STOP and the last-inch task (DON'T 4; D10 "do not imply … delivery").
  - "An emergency hold is live. Confirm the handoff in the case-room first." is impossible when the overlay is `engaged`. Split it by overlay state on the `Holds.tsx:337–342` precedent.
  - "…read the queue again" names a control Storm lacks. Re-read automatically on an unknown outcome, which is a read and not a replay of the act, or say "reload this page".
  - Reclass "an attestation is the floor, never the default where a person can be asked" as RESERVED: it is policy meaning.
  - Put his "Draft correction" label to him with F3: the built act appends permanently.
- **A4. The "DRAFT — not seated" marker has no element, voice or placement and no witness.**
  - `web/src` has no precedent for it (`grep`).
  - Cure: specify it (for example an `.exportnote`-class span after the sentence) and extend V7 to assert it beside each of the nine drafts.
- **A5. State the instrument moves as they are.**
  - `UNRULED_SURFACES` enlarges a whole-file exemption. `ACT_PANELS` subjects more files. `READER_SITES` pins more readers. The journey 2 move is a flip.
  - Choose between an unbounded entry (the file's own instruction) and PR-35's bounded exact docket, and give the reason. D10's "No file-wide exemption" leans to the docket.
- **A6. The result region must survive every branch after an act.**
  - Storm's refused and calm branches return sections without it (`Storm.tsx:237–258`). Closing "renders nothing" once no act applies, for example after a reopen.
  - Cure: mount the region with the surface from the first act on, in every branch.
- **A7. Name the incumbent PR-34 witness.**
  - `ConsoleShell.test.tsx:989–1000` pins that sign-in re-reads no open read and that the `.storm` node persists.
  - So `seat` must not be a dependency of Storm's read effect, Storm must not be keyed, and the act region should be keyed on SessionRead's identity triple, not on `handle` alone.
- **A8. Hide the openers while the seat is loading or errored.** `SessionRead` returns null in those states. As designed, the unsigned "Sign in" appears during whoami load or failure.
- **A9. Markup.**
  - Give per-row openers and the case-room link the row's identity (`aria-describedby` the headline; 2.4.4, 2.4.6).
  - Openers that show a face need `aria-expanded` (4.1.2).
  - `<a className="quiet">` needs `display:inline-block` and `text-decoration:none`. Otherwise `min-height:44px` does not apply and the member `a` rule (`tokens.css:28`) underlines it.
  - Scope V3's "Enter commits nothing" to the correction's inputs; Enter on the focused button is a native click.
- **A10. Test mechanics.**
  - A test file's `setTimeout` must name `HOLD_MS` (`test_console_design.py:1021–1026`).
  - Pin the expiry's `Z` form and make the `datetime-local` witness time-zone-independent: CI runs Ubuntu in UTC, this machine is in IST.
  - For Closing and Corrections the plan's first red is an import failure, not an assertion. Commit a stub, or name the collection error as the red.
  - Commit the witnesses (with journey 2's tuple move) before the build commit, so the ordinary door's "untouched by the builder" check is meaningful.
  - Write each no-reason act as its own column-zero block.
- **A11. Idempotency and a typo hazard.**
  - A double click issues two permanent corrections. Disable the commit while sending, and witness it.
  - `override()` checks only that `owner_ref` is visible (`route/apply.py:611–616`). Echo the typed desk ref in mono in the accountability line, and name the routed clock (journey 2 ②) as the net.
- **A12. F3 must tell him what a harm correction commits the institution to.** It holds a reopened card's return (`awaiting_confession`) until a confession ends.
- **A13. Name the holds read as an option.** `GET /cards/{id}/holds` is "the read that says which of the four is speaking" (`console_api.py:1282–1283`). Fetching it when the not-campus face opens would stop the screen offering what the store will refuse; if it is rejected, say why.
- **A14. The ride-back pair moves the census and the JSON.**
  - After the pair lands the census is 29 acts with 14 unscreened. D9's residue of 5 becomes 6.
  - The `ride-back` segment is in neither journey 2 tuple, so the scan cannot see it, like #26–#28.
  - Journey 1 (line 17) and journey 2 (line 18) are adjacent JSON lines, so whichever lands second conflicts. If U1 lands first, the pair's doored contract changes; name who re-doors it.
- **A15. Stale sentences U1 must rewrite, and line slips.**
  - Stale sentences:
    - `Storm.tsx:24–27` ("READ-ONLY");
    - `ConsoleShell.tsx:870–873` ("its rows offer no acts");
    - journey 2's `NO_SCREEN` comment (`:189–190`, "The ten");
    - the assertion message (`:715`);
    - the `WITH_SCREEN` comment (`:193–194`);
    - the ⑤ row title (`:43`).
    - The plan names only `:43` and `:74–75`.
  - Line slips:
    - the scan's `assertEqual` is at `:714`, not `:713`, and its regex is at `:713`;
    - the σ's `return True` is at `pipeline.py:729`, not `:720–722`;
    - the setTimeout guard is at `test_console_design.py:993–1070`; `:810–830` is the constant check.
- **A17. Items for his lock that the plan does not list.**
  - Carry D6 (`<select>`) and D7 (`datetime-local`) into F1: the candidate draws neither, and `DESIGN.md:13` says no control is invented.
  - Name A22 for Screen C: the operator selects and confesses blind to withheld bodies, and §5.6's law says a withheld thing says so.
  - Name A23 and A27 (the drawn door now exists) and A31's open layout half, which Screen A extends.
- **A18. Name the D10 v3 (LK-1) ordering risk in §7 and §8.**
  - About 70 fragments across three files will need catalog entries with two reviewers.
  - The whole-file exemptions conflict with the addendum.
  - The guard may class some "deleg." fragments as reserved (A3).
- **A19. D3's leg and the done list.**
  - Give D3's `test_disposition_preflight` leg its failure mode and first red (`KeyError 'resolve'` at `main`).
  - Add `python3 -B tools/archmap.py --check` to U2a's done list.
  - §9.7 is settled: that module asserts keys one at a time and pins no exact key set, and `LateDisposition.tsx`'s `valid()` ignores extra keys.

## Could not verify

- Everything a browser would show. I had no browser. That covers rendering, dark-theme native controls, focus rings, 375px layout, contrast at input boundaries and real screen-reader announcements.
- Whether existing `Storm.test.tsx` and the other vitest cases stay green once the region exists: no code exists yet. I read their assertions; all but the refused-branch `getByRole('status')` cases use `toContain`, and the shell and a11y fixtures serve `rows: []`.
- U1w's σ (`return True` → `continue`) reddening journey 1 at the base-state assertion, and its seconds. I read this; I did not drive it.
- Journey 2's red-first run. I settled it by reading only: the union of segments is unchanged, so `drawn` stays at 4 against a `WITH_SCREEN` of 7. I ran no container.
- The plan's vitest baseline of 370 tests and 30.09 s. I counted 11 test files; I did not run them.
- How LK-1's D10 v3 guard will class the plan's fragments. It is not on `main`.
- Whether `notices.correction_event_id` always holds the `correction.issued` event's own id, on which Screen C's "already confessed" predicate depends. I did not read `confession.py:560–590` whole.

## Closure

- **No container, no volume and no process of mine.** I made no database test and ran no vitest.
- **Scratch worktree removed.** `git -C W2 worktree remove --force <S>/4739/wt` exited 0, and `worktree list | grep -c 4739` gave 0. It was clean before removal: `status --porcelain` showed 0 lines.
- **W2 and C.** On W2 I used only `rev-parse`, `for-each-ref`, `cat-file`, `log`, `diff`, `show` and worktree add/remove. C was read only.
- **Files left under `<S>/4739/`:** `routes.txt`, `tools/routes.py` and `tools/screened.py`.
- **Walls.**
  - I opened no walled path. Every `git grep` I ran was scoped by pathspec, or excluded `sheets`, `exchange/founder-lane` and `exchange/sealed-lane`.
  - No network, no `gh`, no push, no stash, no `&` chain.
  - One command of mine began with a harmless `cd /dev/null` that failed and changed nothing; I disclose it.
- **The harness refused nothing.**

SAFE
