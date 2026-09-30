*Saved by the orchestrator from door 4739 (re-check of the screens Errata 1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4739 — delta re-check of Errata 1 to investigator 4731's operator-screens plan (at r17 `d3c31be4`)

## Basis

- **Who I am.** I am door 4739, the plan door that judged `PLAN.md` SAFE earlier today.
- **What I made.** I made none of Errata 1, none of the plan and none of the hand's decisions. I spawned no agent.
- **Effort.** My definition pins extra-high effort; the founder asked for high. I ran as configured.
- **What I judged.** `ERRATA-1.md` in C (522 lines; C HEAD `83721028`), read whole. Beside it I re-read `PLAN.md` where the errata amends it.
  - I judged it as the hand decided (PR-188 (7)): every first recommendation stands, and **D12 is option (2)**. That means one `UNRULED_SURFACES` entry per new file, whose reason points at its exact docket, plus that docket's own equality test in the `LATE_DISPOSITION_PENDING` shape. Tooth 4 is not edited and no pin moves.
- **Tree.** A detached scratch worktree `<S>/4739/wt2` at `d3c31be4c45adb9e415cb00cef0437f7988480dd`. It is also W2's `claude/r17-integration` tip. It is 16 commits above `aec4670b`.
- **Read at that tree:**
  - `test_console_panel_sentences.py`: its residual docstring at `:72–122`, `UNRULED_SURFACES`, `LATE_DISPOSITION_PENDING`, the extractor (`:772–927`), tooth 4 (`:1207–1270`) and the census tooth (`:1275–1302`);
  - `Holds.tsx` at `:120–140`, `:300–400` and `:594–602`;
  - `escalation.py` at `:255–312`;
  - the `aec4670b..d3c31be4` diff stat;
  - every line the errata re-anchors, printed one by one.
- **What I ran:**
  - **My own route-table census** (`<S>/4739/tools/routes.py`, then `screened.py`). Result: `total routes: 66`, `POST: 37 | POST under /api/console with require_operator: 29`, `acts=29 screened=15 unscreened=14`. Output is in `<S>/4739/routes-d3c31be4.txt` and `screened-d3c31be4.txt`.
  - **A read-only import of `test_console_panel_sentences`.** Results: `ruled ['CaseRoom.tsx','ConsoleShell.tsx','Escalations.tsx','Quarantine.tsx']`; total ruled `human_strings` **110**; `LATE_DISPOSITION_PENDING len 93 equal? True`.
  - **The module's own `human_strings()` on an in-memory probe.** I wrote nothing into the tree. See finding (1).
  - **Vitest.**
    - I copied `node_modules` after `package-lock.json` (`b30a76703eeea7bf`) and `package.json` (`76a5b902b93edc8d`) proved equal in both trees.
    - Result: `Test Files  11 passed (11)`, `Tests  371 passed (371)`, `Duration  30.33s`. Log: `<S>/4739/vitest-d3c31be4.log`.
    - `git status --porcelain` showed 0 lines afterwards.
  - **Not run:** no container and no database test.
- **Clock:** Wed Sep 30 21:33:37 IST 2026, read from `date`.

## Findings

### (1) D12 (2) as the mechanism — what refuses what

**The docket is exactly as wide as the extractor.** The docket test is `assertEqual(DOCKET, tuple(human_strings(source(name))))`, the `test_console_panel_sentences.py:1304–1310` shape. `human_strings()` reads only four things:
- JSX text inside `return ( … )` blocks and arrow or paren-less JSX;
- a quoted first argument of `new Error(` or `setRefused(`;
- `aria-label="…"`;
- the `said=` and `tier=` props (`:781–911`).

So, for one of the three new files:
- **A fragment added in an extracted shape**: the file's docket equality test goes RED. Nothing else does. Tooth 4 skips `UNRULED_SURFACES` (`ruled_surfaces()`, `:316–318`), and the census tooth is satisfied (`:1288`).
- **A fragment removed, reordered or duplicated in an extracted shape**: the same equality test goes RED.
- **A fragment added or removed in a residual shape**: **nothing refuses it.** Residual shapes are:
  - any prop other than `said`, `tier` or `aria-label` (`label=`, `small=`, `act=`, `placeholder=`, `title=`);
  - a string held in a variable;
  - an argument to `announce(…)`, `setSaid(…)` or `post(…, fallback)`;
  - a `new Error(detail || …)` fallback.

  The module names these residuals itself (`:72–102`). On a ruled surface, tooth 1's presence check covers them ("Every one of the nine is held by tooth 1"). A docketed unruled file has no tooth 1.
- **Measured.** I ran `human_strings()` over an in-memory probe written in the errata's own shapes. The only strings it saw were `'DRAFT — not seated'` twice, `"{' '}The hold is the weight."` and an inline JSX sentence. It did not see:
  - the E1.1(e) example `<b>{lead}</b>`, which is where the errata puts the RESERVED drafts;
  - `announce(…)` or `setSaid(…)` carrying the result and "did not arrive" sentences;
  - `<HoldToSign label=… small=…>`;
  - `<Unsigned act=…>`;
  - `placeholder=`.

  On `Holds.tsx` itself, `'Hold to confirm the handoff'`, `'confirmed'` and `'confirm this handoff'` are all absent from `human_strings`. These are the house's own `label`, `small` and `act` props, which D8 has makers copy.
- **A docket entry whose class comment is missing**: nothing refuses it. Comments are invisible to a tuple comparison, and the precedent carries no per-entry comments (`:207–211`).
- **The file deleted**: the census tooth goes RED ("names a console surface the tree no longer has", `:1300`), and the docket test errors.
- **A fourth new surface with no entry**: the census tooth goes RED.

**Is anything a reader of `main` relies on weaker? No.**
- Tooth 4 and its pin of 110 (`:1262`; I measured 110) are byte-unchanged.
- The census tooth's code is unchanged.
- `UNRULED_SURFACES` grows by three entries, each bounded by exact equality. The six entries on `main` are unbounded except `LateDisposition.tsx`.
- Option (1) would share the same extractor and the same residual, so (2) is no weaker than (1).
- What is **overbroad** is the sentence "an unlisted fragment is refused by the docket's equality test". It is true only of extracted shapes. That is A1 below.

**Is "three new files" right? Yes:** `Triage.tsx` (the Storm row's act region), `Closing.tsx` and `Corrections.tsx`.
- E3.1's claim that `Storm.tsx` gains no human string holds only if every word stays in `Triage.tsx`.
- Storm's own entry stays unbounded, so a sentence written in `Storm.tsx` would escape everything (A2).

### (2) The census and the re-anchoring at `d3c31be4`

- **The census holds by my own route table.** 29 operator acts = 15 screened + 14 unscreened.
  - The 14 are the ledger's 10, 0127's 3, and `POST /api/console/cards/{card_id}/ride-back` (`console_api.py:3405`, behind `require_operator`).
  - The route-table diff against `aec4670b` is exactly two new routes: that one, and the member's `POST /n/{token}/{word}` (`app.py:1345`).
  - The 8 POSTs outside the definition are as the errata lists them.
  - The residue after each unit is 18/11, then 21/8, then 23/6, as E0.1 says.
- **Re-anchored lines.** I printed about 80 of them. Every route, model, refusal, guard, `REFINEMENT` line, the `Holds.tsx` helpers, journey 1's ⑤, journey 2's `:194–195` and `:714`, `pipeline.py:729`, the PR-34 witness at `ConsoleShell.test.tsx:965`, `console-shell.css:551–555` and `stranger_sources.json:17–18` hold.
  - The journey digests: `65c7ab56…` on line 17, `d9a7c75e…` on line 18.
- **Three new slips** (A11):
  - the `SHELL_DOCKET` skip is at `:1236`, not `:1231`;
  - the 110 pin is at `:1262`, not `:1260`;
  - the backtick `sentence(` form is at `CaseRoom.tsx:350`; `:348` is a comment.
- **The errata corrects my own slips, and it is right each time:**
  - journey 2's `WITH_SCREEN` comment is at `:194–195`;
  - `tokens.css:28` colours links; the underline is the browser's default;
  - my report had no A16.

### (3) My A1–A19, as the errata folds them

| mine | the errata's cure | verdict |
|---|---|---|
| A1 | F2 rewritten with his A44 seating, the frozen audience and "wiring NOT built"; L410 renders only while harmed refs are typed | cured |
| A2 | `Correction issued` through the lexicon; the attestation result is his seated sentence; R6 reworded | cured, with one residue: his headline is hard-copied into a second home (A4) |
| A3 | R9 claims authorization only; the engaged/contact_attempted split; automatic re-read; R7 reserved; "Draft correction" goes to F3 | cured, with one wording nuance: the engaged sentence (A5) |
| A4 | marker element, placement and V7 | cured, except that E1.1(e)'s own example puts the lead outside the docket (A1) |
| A5 | D12 (2) as the hand chose | the mechanism is lawful; its coverage claim is overbroad (A1) |
| A6 | the result region in every branch after the first act; V4 | cured; one placement question (A3) |
| A7 | `session` passed whole, not keyed; read effect depends on `acted` only; region keyed on the identity triple; `ConsoleShell.test.tsx:965–1001` unchanged; V11 | cured |
| A8 | E1.1(f); V12 | cured; the bare `<Storm />` default is unspecified (A3) |
| A9 | `aria-describedby`, `aria-expanded`, `a.quiet` inline-block and 44px; V3 scoped | cured |
| A10 | waits named; collection-error first reds; four-step commit order; blocks; V1 `Z` form and time zone | cured |
| A11 | `disabled={sending \|\| !ready}`; V13; the typed-desk echo | cured. E9's open question is settled by my reading (below) |
| A12 | F3 expanded | cured |
| A13 | the holds read on the not-campus face; V14 | cured |
| A14 | 29-act census; JSON line order; pair first | cured |
| A15 | stale sentences per unit, plus `ConsoleShell.tsx:704–716` and `:791–794`; line slips corrected | cured |
| A17 | D6/D7 moved to F1; A22, A23/A27 and A31 named | cured |
| A18 | F8 | cured |
| A19 | D3 leg first red (`KeyError`); `archmap --check` | cured; the σ misfires (A6) |

**E9's "whether a mistyped manual route opens the routed clock" is settled by reading.** `escalation.py:275–306` opens `card_waiting_owner_assigned` for every `active` / `owner_assigned` card with no assignment. The comment above it names the manual route's seal: no `ack_deadline`, so it falls to the ratified 240-minute `waiting_card_escalation` row by the card's birth age. The delegated sentence "the routed card's waiting clock is the net" is therefore true by reading. It is not driven.

### (4) The words, with a design door's eye

- **Classes are right**, with the exceptions below. His drawn words are L336/L344, L306, L409, L411 and L280's lead. His seated words are L410 (A44-RAT; its conditional rule is his F2 item), `Correction issued` through the lexicon, and `Verified: the fix held, attested by {attested_by}.` Attributions follow A43 row 1's participle-by class. Every sentence is at most 20 words.
- **The eleven RESERVED sentences:**
  - None claims delivery. R9 says "Authorizes"; the STOP-to-task clause is the route's own docstring (`console_api.py:2679–2681`).
  - None promises what the store refuses.
  - None restates a seated sentence. R6 ("Your attestation marks the card's work verified.") is the pre-act mechanism; his headline claims "the fix held".
- **Three wording points:**
  - The engaged sentence "The deflection has not reached the person" claims more than the record holds. The precedent says "has not been rendered to the person yet" (`Holds.tsx:378–381`). A texted emergency may have had its reply sent while still `engaged` (ruling 126's human attempt is not built) (A5).
  - R11a's "place" can be read as a campus place.
  - His seated headline is hard-copied into `Closing.tsx`, a second home outside the lexicon with no cite check (A4).
- **The marker `<span className="exportnote">DRAFT — not seated</span>`** comes from an existing rule (`console-shell.css:251–255`), placed as the next element sibling. V7 witnesses it.
- **"DRAFT, not locked"** is unchanged: once per region, as text.

### (5) The new and amended witnesses

- **First reds are named truthfully.**
  - The three new vitest files fail at collection, because each imports `HOLD_MS` from its own not-yet-existing module; 0 tests run.
  - Journey 2 fails at `:714`.
  - `check_source()` refuses at the same commit.
  - The D3 leg fails with `KeyError: 'resolve'` at `d3c31be4`. That is an ERROR, not a FAIL.
- **Each σ reddens its witness and no other, with three exceptions:**
  - **V11's σ** (add `session` to Storm's read effect) reddens both the new `Triage.test` case and the incumbent PR-34 witness. That is by construction; the incumbent is part of V11. But V11's second half ("a changed identity triple closes an open face") has **no σ named**.
  - **The D3 σ** ("drop `resolve` from the SELECT") breaks the row unpacking. The read then fails and every read in `test_disposition_preflight` goes red, not only the new leg (A6).
  - **V4's new A6 case** has no named σ. A candidate: render the region in the data branch only.
- **The rest:**
  - V12's σ (loading treated as out), V13's (`sending` dropped from `disabled`), V14's (holds check skipped), V7's (a marker deleted) and V10's (L410 rendered unconditionally) each redden their own witness only, by reading.
  - V1's expiry equality with `/Z$/` is time-zone-independent.

### (6) What goes to the founder

- **Items 1–4, 6–9 and 12 are his and fairly stated.**
- **Two are misstated:**
  - **Item 10** calls §11-A39 "your open flag". **A39 is RULED**: "✅ RULED — 2026-08-13 (C3-3 …) ANY WITNESSED SEAT may set a confession's expiry, as built" (`DESIGN.md:935`). The item asks him to re-decide it, which is a relay error. The plan's F5 made the same error, and my first report missed it. I disclose that.
  - **Item 5** says "You wrote that the card's web address would disappear". That sentence is the build's reading in A23's "My reading" and "Why I did not decide" columns ("He may want…"). It is not his.
- **Item 11** lists the eleven drafts without saying where each renders. A person who has not read the plan cannot judge "The card lands on the desk you name." without its slot.
- **Nothing of his is resolved by the errata.** Its defaults (L410 conditional, R11a/R11b rendered, his headline as the result) are each put to him or are his own words.

### (7) Can makers build U1, then U2a, then U2b asking nothing? Almost.

**Where the two documents disagree or leave a gap:**
- **(a)** E8's done list says "tooth 4's pin re-measured under D12 (1)". Under the hand's choice (2) no pin moves. E4.1 specifies (1) in seven steps and (2) in two lines.
- **(b)** E3 says the docket is "generated … with `human_strings` and checked against the table". Most table fragments are residual in the house's shapes, so the check cannot be one-to-one. No rule says what a residual fragment is.
- **(c)** Storm's `session` default when rendered bare. The existing `Storm.test.tsx` renders `<Storm />`.
- **(d)** Storm's result region is "first child after the mark", but Storm's section has no mark. It would sit above the banner and the storm brief of the locked screen.
- **(e)** Whether per-entry class comments are required under (2).
- **(f)** Whether the not-campus face fetches `/holds` when the seat is out.
- **(g)** Whether each later wording change in the three files (for example his seating of R1) is a docket edit, and so a checker change needing the bypass door and a register entry. PR-35's comment says "Retire only with a reviewed replacement docket".

## What a person sees

- **The operator** sees the screens as in my first report, with these changes:
  - "DRAFT — not seated" in small grey text beside each of eleven reserved sentences;
  - the not-campus face waits on a holds read before offering its hold;
  - an emergency row says why nothing releases it;
  - the attestation result reads in his words, "Verified: the fix held, attested by …";
  - the correction fold shows his L410 sentence only while harmed refs are typed;
  - one sentence says the entries' bodies are withheld.
- **The founder**, on the list he receives: items 5 and 10 misstate the record as written (A7).

## BLOCKING

**None.**

## Advisory

- **A1. The docket bounds only what `human_strings` extracts. Say so, and write the words that matter where it can see them.** This is the cure before makers are briefed.
  - Require every RESERVED sentence (R1–R9, R11a, R11b), every result sentence and the "did not arrive" sentence to be written as JSX text inline in a render block. Not a prop, a variable or a call argument. Rewrite E1.1(e)'s `<b>{lead}</b>` example inline.
  - List as residual, in each file's `UNRULED_SURFACES` reason and in the register entry, the house's prop-carried fragments: the hold `label`/`small`, the unsigned `act`, the `post` fallbacks and `placeholder`. Use PR-35's own clause: "The existing scanner's declared residuals still apply".
  - Restate the hand's sentence as "an unlisted fragment **in an extracted shape** is refused".
- **A2. Pin `Storm.tsx` at U1.**
  - Its `human_strings` must be equal before and after U1. The ordinary door can measure this in one line, or a one-line assertion can do it.
  - Its `UNRULED_SURFACES` entry is unbounded, so any sentence placed there escapes everything.
- **A3. Settle the three Storm ambiguities.**
  - Set `session`'s default (`{at:'out'}`, or state which).
  - Place the result region after the storm brief, not above the locked banner and brief, or put that placement to him in F1.
  - Say whether the not-campus face fetches `/holds` when the seat is out.
- **A4. His seated attestation headline is hard-copied into `Closing.tsx`.**
  - Carry its source as a comment (`SEATED_SENTENCES_2026-09-24.md:64`, ruling 90).
  - Have the design door compare it with that line byte for byte.
  - Name the drift risk until the lexicon wires `verification.confirmed`.
- **A5. Two wording points.**
  - Use the house's words for `engaged`: "has not been rendered to the person yet" (`Holds.tsx:378–381`). "Reached" claims more than the record, and a texted card can stay `engaged` after its reply was sent.
  - Replace R11a's "place" with a word that cannot be read as a campus place.
- **A6. Witness gaps.**
  - Name a σ for V11's "a changed identity triple closes the face" half (drop the region's `key`).
  - Name a σ for V4's A6 case (render the region only in the data branch).
  - Replace the D3 σ with one that selects a wrong column into `resolve`. Dropping it breaks every read in `test_disposition_preflight`.
- **A7. Cure two items before the list reaches him.**
  - Item 10: A39 is ruled (C3-3). State it as a fact the screen shows, or drop it. Correct E7's "F4 and F5 are as in the plan".
  - Item 5: the "disappears" sentence is the build's reading in A23, not his words.
  - Add each of item 11's sentences' slot on screen.
- **A8. Make D12 (2) the only D12 in the errata.**
  - Strike or mark E4.1's steps 1–7 as not taken.
  - Amend E8's done line: under (2) no pin moves; done is each docket equality test OK and the census tooth OK.
  - Say whether per-entry class comments are required.
- **A9. Say whether later word edits are checker changes.** Each future edit to the three files' words (including his seating of R1–R11b) regenerates a docket in `test_console_panel_sentences.py`. Say whether that is a checker change under ruling 64, on PR-35's "reviewed replacement docket".
- **A10. Record E9's settlement.** The routed clock covers a manual route by birth age (`escalation.py:250–306`). The delegated net sentence is true by reading, not driven.
- **A11. Three new line slips.** Tooth 4's `SHELL_DOCKET` skip is at `:1236`, not `:1231`; the 110 pin is at `:1262`, not `:1260`; the backtick `sentence(` form is at `CaseRoom.tsx:350`, not `:348`.

## Could not verify

- Everything a browser or assistive technology would show.
- Any vitest case for the new files, which do not exist yet.
- Journey 2's red-first run and U1w's σ. I ran no container.
- How D10 v3 (LK-1) classes or accepts these fragments. It is not on `main` or at `d3c31be4`.
- Whether `notices.correction_event_id` always carries the `correction.issued` event's own id. I did not read `confession.py` whole.
- The routed clock for a mistyped manual route: read, not driven.

## Closure

- **No container, volume or process of mine.** Vitest ran once and exited 0.
- **Scratch worktree removed.** `git -C W2 worktree remove --force <S>/4739/wt2` exited 0; `worktree list | grep -c 4739` gave 0; the tree was clean before removal. The copied `node_modules` went with it.
- **Files left under `<S>/4739/`:** `routes-d3c31be4.txt`, `screened-d3c31be4.txt`, `vitest-d3c31be4.log`, the earlier `routes.txt` and `tools/`.
- **Walls.**
  - On W2 I used only `cat-file`, `rev-parse`, `log`, `diff` and worktree add/remove. C was read only.
  - The extractor probe ran in memory; nothing was written into any tree.
  - No network, no `gh`, no push, no stash, no `cd` or `&` chain, no walled path opened.
- **The harness refused nothing.**

SAFE
