*Saved verbatim by the orchestrating hand from worker 4907's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:04 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DESIGN DOOR 4907: QG-1r's console shell change (ruling 147)

**Subject.** `claude/qg1r-code-4883` at `248571be4dce8d3b0cc35b541fd74a8802511085`, compared with main `a2eed0dfb`. I judged two files, `web/src/console/ConsoleShell.tsx` and `ConsoleShell.test.tsx`. The worktree's HEAD is `5ef842a64`. It differs from the subject only in `packages/spine/tests/test_console_route_guard.py` (+6/−2), and I did not judge it.

**Method.** I extracted both trees into scratch with `git show` and `git archive`. In each tree I ran a probe vitest that mounts the production router, with whoami answering 401 or answering the operator, and each tree's own server posture (on main, queue, notices and send-posture are open). I also ran the tip's `ConsoleShell.test.tsx` and `Dispatch.test.tsx`: `Test Files 2 passed (2)`, `Tests 102 passed (102)`, exit 0.

## Mandate answers

**1. What a seat that has never signed in sees.**
- **At the tip (probe):**
  - the masthead reads `no operator signed in`;
  - one `DRAFT, not locked` note;
  - the room has exactly one child, the sign-in card;
  - with `?card=` there is one more: LateDisposition, which is not wrapped (`:950`), saying "Late disposition facts could not be read — Sign in to read this card."
- **On main:**
  - the same masthead;
  - the amber 401 sentences of Escalations, Quarantine and Dispatch;
  - the Storm reading "no cards waiting";
  - the sign-in card;
  - the rail, showing Sends `open`, Last beat, and `.freezebox .unsigned` "Asking is free; acting signs your name. Sign in to move this switch.";
  - with a card, also CaseRoom, Holds, LateDisposition and Ledger.
- **What the rule requires.** DON'T 11 (`DESIGN.md:782–784`): "**No anonymous gravity.** The operator's name is in the masthead, in the button's second line, and in every ledger entry's `who`. A screen where an act could be taken without a name on it is in violation."
  - It forbids an act without a name. It does not require the calm sentence.
  - "asking is free; acting signs your name" (`:583–587`) is the law of the ask-well, which is not built.
  - A43 row 4 (`:939`) ratified the *words* of the five `.unsigned` sentences. It did not require that they render.
  - A44 row 10 (`A44_PANEL_SENTENCES_2.md:304`) keeps DON'T 11 by saying that a draft names no human. That is also about acts.
  - Since ruling 213 (`RULINGS_2026-09-30.md:500`, "Every console route requires a witnessed operator session"), "asking is free" would be **false** to a signed-out seat, because every read is refused. Showing it would be a soft claim (DON'T 4).
- **Verdict.** DON'T 11 holds at the tip: no act surface is mounted, and signing in is not an act (`:47–49`). DESIGN.md is LAW (`:3`). No rule is broken here.

**2. A session that lapses mid-view.**
- `SessionRead` returns null unless the seat is `in` (`:80`). `useSeat` observes whoami only on mount and on SignIn's `onSignedIn` (`:102–129`, `:903`). So a lapse never moves the shell's seat out of `in`, and **no panel goes to `''`**.
- What the seat sees instead:
  - Panels keep their last facts, because each reads once on mount (`Storm.tsx:206–235`, `:527–553`).
  - An act gets the server's 401 sentence in its refused slot (`:376–383`, `:513–518`).
  - A panel that remounts shows its own refusal. Probe at the tip, with whoami answering and every read refused: the masthead says "Dean Rivera" above five "…no operator is signed in…" sentences, plus Storm "the queue could not be read — …", CaseRoom "✕ no case — …" and the rail's "Sends could not read".
- Main showed the same five sentences under the same masthead. This change adds three more panels that can contradict it.
- The `''` in the tests (`ConsoleShell.test.tsx:1119`, `:1290`) is SessionRead's own contract. In the shell it happens only at the first observation, where the sign-in card or the error label is standing.
- Is "nothing" honest? For a signed-out seat, yes: the masthead and the sign-in card carry the state. For a lapse it is not what the seat sees; A3 below gives the smallest honest signal.

**3. The DRAFT mark at `:744`.**
- **Ruling 147** (`RULINGS_2026-09-30.md:174–177`): operator screens "land marked 'DRAFT, not locked'". The hand's reading: "a derived operator screen … carries the mark".
- **The Ledger precedent:** the mark sits *inside the derived control* (`Ledger.tsx:363`), and `Ledger.test.tsx:896–910` pins it: exactly one, inside the form, not hidden. Door 4723 held that 147 "gives only the words. Prominence and scope are his" (`DESIGN-DOOR-4723.md:220`), and refused marking "the whole panel … rather than anything this pair made" (rideback `DESIGN-DOOR-4723.md:154`).
- **The shell's mark falls short of that:**
  - It stands above the masthead on every seat state (probe), so it marks the founder's locked console (locked 2026-08-11) as "not locked".
  - It wears `.quiet`, which §5.1 defines as "**a lateral move**", a hairline-outlined button (`DESIGN.md:352`, `:358–361`).
  - Signed in with a card, two marks render, the shell's and the Ledger's.
  - No test pins it.
  - It turns the sentence guard red (B1).
- **What it should mark:** the state this change derived, the signed-out face (the sign-in card alone, with the rail and panels withheld). A test must pin it.

**4. The test changes.** 16 `expect(` lines were removed and 68 added. Diff line → what replaced it:
- 83–85 (`'This seat'` truthy, `'Sends'` null, no progressbar) → `:323` (no rail and no protected call while identity is unresolved) and `:346` (card painted, Sends not yet, no spinner, then `open`). The §7.2 witness is kept, now under a signed-in seat.
- 190 (`.freezebox` truthy in `withFreeze`) → split by session: freezebox present when signed in; sign-in region and masthead when signed out.
- 206 (`.freezebox .unsigned` truthy) → sign-in present, `.rail`, `.freezebox` and `.unsigned` null, no protected call, no throw, no automatic act. The no-act core is stronger. **The calm-sentence witness now pins its absence.**
- 244 (`getByText(refused)`) → sign-in present and `queryByText(refused)` null.
- 250 (open nodes present) → the nodes are null.
- 263–264 (open calls unchanged; the same DOM nodes kept across sign-in) → each open leaf called at least once, nodes present. Node identity is no longer pinned, because those nodes did not exist before sign-in.
- 278 (`out` shows `✕ no ledger` / `no operator is signed in`) → `toBe('')`.
- 288 (`out ? 3 : 2`) → `2`.
- 329, 331, 472–474 ("keeps open reads…": open calls made, no sibling call, `.storm` and `.rail` present) → `:1215`: the nodes are null, no protected call, no act.

All of these honestly restate ruling 213, with one loss: the `noseat:freeze` sentence has lost its only render witness (A4).

**5. Shell prose the change makes false:**
- `:771` "THE RAIL IS HERE UNCONDITIONALLY";
- `:806–807` "The READS below … stay open regardless";
- `:815–816` and `:824–826` (Escalations: "stands whether or not anyone is signed in"; "a signed-out browser meets the amber admission"; "the seat can go while the page is open");
- `:840–843` (Quarantine, the same two claims);
- `:877–878` (Storm, "stands whether or not anyone is signed in");
- `:891–893` (Dispatch, "meets the amber admission");
- `:921–922` (Ledger, "The READ above it stands regardless");
- `:923–926` "Queue, notice and send-posture GETs remain open";
- `:944–946` (Holds, "meets the amber admission");
- `:959–960` (ThisSeat, "The READ above it stands regardless");
- the test comment `ConsoleShell.test.tsx:823–824` ("A calm sentence…"), which contradicts its own assertions.

The blanket notes at `:73–76` and `:783–785` cover these only by position.

## BLOCKING

**B1. The new mark turns the design-sentence guard red, so the change cannot pass the gate as it stands.**
- `packages/spine/tests/test_console_panel_sentences.py` is the TOTALITY check the founder ratified at the A43 and A44 sittings ("with all four teeth as he ruled them", `DESIGN.md:939`). It scans `ConsoleShell.tsx` as a ruled surface: it is not in `UNRULED_SURFACES` (`:175–200`). `SHELL_DOCKET` (`:964–1016`) says "A twenty-seventh is a new sentence and reds."
- `"DRAFT, not locked"` is in neither `SHELL_DOCKET` nor `TABLE`: grep finds no `DRAFT` in the guard except a comment at `:16`. The branch does not touch the guard.
- I evaluated the guard's own `_COMMENTS` and `_JSX_TEXT` regexes (`:772`, `:781`) on both versions of the shell. The tip adds exactly one string: `in tip not main: ['DRAFT, not locked']`.
- So `test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE` (`:1210–1262`) should fail on it, and its count control (110) should read 111.
- I established this by reading and by evaluating the regex. I did not run the guard (see Could not verify).
- **Cure, for the orchestrator to dispatch:** either (a) keep the mark, scoped as in A1, add `"DRAFT, not locked"` to `SHELL_DOCKET` with ruling 147 named as its basis, and re-measure the count. That is a checker change and needs its own door. Or (b) remove the shell mark, if the orchestrator rules that this change derives no screen. Then run that one file at the new tip.

## Advisory

- **A1. The mark should say what it marks, and wear the right clothes.**
  - Render it only in the derived state, inside or beside the sign-in section (`seat.at === 'out'`, `:903`), never on the signed-in console.
  - Use the Ledger's text class (`.exportnote`), not the `.quiet` button atom.
  - Pin it the way `Ledger.test.tsx:902–909` does: exactly one when signed out, inside or next to the sign-in region, not `aria-hidden`; none of the shell's own when signed in.
- **A2. Stale prose.**
  - The sentences in Mandate 5 state the old posture in the present tense, and a reader at `:959` never sees the note at `:783`.
  - Cure: a dated one-line correction beside each, pointing back (append-only spirit), or one note that lists their line anchors.
  - Fix the test comment at `:823–824` so it says what the test now asserts.
- **A3. A lapsed session contradicts the masthead.**
  - This existed before the change for five panels; the change adds Storm, CaseRoom and the rail. The code already names it as separate work (`:76`).
  - Smallest honest signal: when a wrapped panel's read gets a 401, call the shell's `refresh`. The masthead then becomes `no operator signed in`, every panel retires, and the sign-in card appears, all in words already ruled and with no new sentence.
  - Cost: a reason the operator typed is lost when the panels unmount. A lapsed session could not submit it anyway.
  - The alternative is to leave the `:76` disclosure as the record. That is the orchestrator's call.
- **A4. The ratified no-seat sentences are now unreachable from the shell.**
  - FreezeSwitch's `noseat:freeze` (`:404–419`) can no longer be reached: ThisSeat mounts only for a signed-in seat, and FreezeSwitch is not exported.
  - Its only remaining witness is the guard's text-presence check (`test_console_panel_sentences.py:397`).
  - The panels' own tests still render their `.unsigned` sentences (`Dispatch.test.tsx:245`, `Holds.test.tsx:336`, `Ledger.test.tsx:363`).
  - Cure: one comment at `:404` saying the branch is a defensive face kept as ratified and unreachable since QG-1, so no later hand deletes it as dead code or mistakes it for live. Whether he hears of it is the orchestrator's call.
- **A5. Two pre-existing seams sit beside this change.**
  - With a card and no one signed in, LateDisposition alone shows an amber refusal, while CaseRoom, Holds and Ledger render nothing (probe; `:950`).
  - The error state is now the masthead's "the seat could not be read" with no way forward except a reload.
  - Neither misleads. Both are for the founder's weekly look at the screenshots.

## Could not verify

- I did not execute `test_console_panel_sentences.py` because the brief names no Python run. B1 rests on reading the guard and evaluating its regex. The orchestrator should run that one file at `248571be` before acting.
- I saw no real browser and no screenshot. jsdom does no layout (`vitest.config.ts`), so the mark's visual weight is read from the CSS (`console-tokens.css:380–387`), not seen.
- The probe's 401 body used a fictional detail. The real server's wording for Storm and CaseRoom was not observed.
- I did not judge HEAD `5ef842a64`.
- **The report file was not saved.** The harness instruction forbids sub-agent report files, so I did not write `DOOR-QG1r-design.md`. This text is the report, to be saved verbatim by the root.

REFUSED
