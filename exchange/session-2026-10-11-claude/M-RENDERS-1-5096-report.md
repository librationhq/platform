*Saved verbatim by the orchestrating hand from maker 5096's SubagentHandback message (M-RENDERS-1: the scratch-only static render harness for the founder's weekly lock under ruling 147 — seven pages of the holds panel from EM-1's re-cut at `a947eb415` and TERM-1 at `a9e3f5363`, under the session scratchpad at `5096/`; nothing written in any repository; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:08 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5096: Holds render harness for the weekly lock (ruling 147). Scratch only.

## Summary
All seven pages are built and every one is pinned OK. Each page mounts the real `Holds` component, fed the branch's own fixture, with the three real stylesheets inlined. I took no screenshot. I changed nothing in any repository or worktree, made no commit, push or fetch, ran no `gh`, and started no database or container.

Everything is in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5096/` (called `<S>/5096/` below):
- the pages: `<S>/5096/pages/*.html`
- the width viewer: `<S>/5096/pages/view.html`
- `<S>/5096/MANIFEST.md`
- `<S>/5096/pin.py`

## State at start and close
- **Clock (`date`):** start `Mon Oct 12 11:46:00 IST 2026`; close `Mon Oct 12 12:03:11 IST 2026`. The brief said "past 11:50"; the machine read 11:46 at start.
- **EM-1 tip** (`claude/em1-recut-5072`): `a947eb41512b0e1892e9c627da6f20132fcda539` at start and at close.
- **TERM-1 tip** (`claude/term1-correction-hold-5056`): `a9e3f53636f3c0815b9ae0a668d24699b189927f` at start and at close.
- **H:** HEAD `a2eed0dfb42a3416b5ef437168285d245d555c81` both times. Porcelain was the same five entries both times, the hand's own, untouched:
  - ` M session/HANDOFF_LOG.md`
  - `?? exchange/FLOOR-ENUMERATIONS.md`
  - `?? exchange/RULINGS_2026-10-11.md`
  - `?? exchange/digests/cost-ledger-2026-10-11.md`
  - `?? exchange/session-2026-10-11-claude/`
- **Walls:** `sheets/`, `exchange/founder-lane/` and `exchange/sealed-lane/` were never opened. Only `web/` was exported, so they are not in any export. No walled line was printed.

## How each page was produced, and why it is faithful
1. **Exports.** I ran `git archive <tip> web` for each branch into `<S>/5096/em1/` and `<S>/5096/term1/`.
   - `npm ci --cache <S>/5096/.npm-cache` ran in each, and that cache was deleted afterwards. Results: `added 167 packages in 4s` and `added 167 packages in 1s`.
   - `package-lock.json` and `package.json` are identical at both tips and at main (lock `b30a76703eeea7bf`).
   - A byte comparison against `git show` was `identical` for `Holds.tsx`, `Holds.test.tsx`, `reason.ts` and `package-lock.json` in both exports.
2. **Why not `renderToStaticMarkup`.** `Holds` reads in a `useEffect` (EM-1 `Holds.tsx:660-703`), so a static render returns `null`, the component's "loading is nothing" branch.
3. **The capture is a vitest render of the real fixture.**
   - I appended `scripts/em1.capture.tsx` and `scripts/term1.capture.tsx` to a copy of each branch's `Holds.test.tsx`, as `Holds.render5096.test.tsx`. The copy starts with the fixture file byte for byte (checked: `True` for both).
   - So the fixture's own code is what ran: `holds`, `CLEAR`, `TEXTED`, `SEAT`, `CARD`, `CORRECTION`, the three line constants, `withActs`/`withRead`, and the mocked `fetch`.
   - Each case makes the named fixture case's call, waits for what that case waits for, and saves `section.holds`'s `outerHTML` and the props/payload it was fed.
4. **Why it is faithful.** The DOM comes from the branch's `Holds.tsx` under the lockfile's React, from the fixture's own payload. jsdom differs from a browser in layout, not in the DOM React builds, and `outerHTML` parses back to the same tree. The resting state is the real one: no reason is typed, so each hold button is `disabled`.
5. **The page wrap (`scripts/build.py`).**
   - Structure: `div#root` (from `web/index.html`), then `main.console > div.surface > div.room` (from `ConsoleShell.tsx:730/762/779`). Between them the shell has only `<SessionRead>`, which renders a bare `Fragment` (`ConsoleShell.tsx:73-81`).
   - Sheets are inlined in the app's import order: `tokens.css` (`main.tsx`), then `console-tokens.css` and `console-shell.css` (`ConsoleShell.tsx:3-4`).
   - The three sheets hash the same at both tips and main: `d3c2ea606d940f11` (shell), `5f4b51b691b2f91d` (console tokens), `4237fd2d04079a9b` (tokens).
6. **Widths.** `view.html?s=<state>&w=1280|375` puts the state page in an iframe of that exact width. A framed page evaluates its media queries against the frame, so the shell's 920px breakpoint fires at 375.

**Commands, with their verbatim result lines:**
- EM-1 capture: `Tests  3 passed | 33 skipped (36)`, exit 0.
- TERM-1 capture: `Tests  4 passed | 40 skipped (44)`, exit 0.
- `build.py`: seven `wrote … .html` lines, exit 0.
- `manifest.py`: `wrote MANIFEST.md 98 blocks`, exit 0.

## The manifest's table
Fixture lines are in `web/src/console/Holds.test.tsx` at each branch's tip.

| page | state | fixture | sentences it must show |
|---|---|---|---|
| `em1-engaged-with-seat.html` | texted card, `engaged`, seat Dean Rivera (the fixture's name) | H-1 `:541`; call `withActs(SEAT, [{}, 200], TEXTED('engaged'))` `:543-544` | W-1, W-3, W-4, W-5 (rendered "recorded by Dean Rivera · reason required · sealed"), W-6, W-7; the mark |
| `em1-engaged-no-seat.html` | texted card, `engaged`, no seat | H-1's payload `TEXTED('engaged')` (`:537-538`, `:544`) with the no-seat call `withActs(null)` (`:338`). No fixture case renders this state: it is composed from two fixture parts, not invented | W-1, W-8 (rendered "Asking is free; acting signs your name. Sign in to record a contact attempt."); the mark |
| `em1-contact-attempted-with-seat.html` | texted card, `contact_attempted`, seat | H-2 `:580`; call `:582-583` | W-2, W-3 to W-7, plus the incumbent confirmation act; the mark |
| `term1-confession.html` | `awaiting_confession` with an id | "names the hold in one line…" `:551`; payload `:553-556` | "A harm correction on this card waits for its confession."; the mark |
| `term1-reach.html` | `last_inch_open` with an id | "a REACH-stage hold…" `:581`; payload `:584-585` | "A harm correction on this card waits for a person to be reached."; the mark |
| `term1-neutral.html` | `correction_unreadable`, no id | "correction_unreadable alone…" `:612-617`; payload `:616-617` | "A harm correction on this card is not yet made right."; the mark |
| `term1-all-three.html` | all three words | the face case `:631`; payload `:633-637` | all three lines; one mark |

`MANIFEST.md` has the rest for each page:
- the props and the exact mocked holds response, as JSON;
- every sentence verbatim, labelled with door 5078's W-numbers, and the incumbent sentences marked "not for the lock";
- the must-not-show list;
- how to open the pages.

The source lines for the sentences are EM-1 `Holds.tsx:400-407`, `:435` (the mark), `:443-453` and `:459`, and TERM-1 `Holds.tsx:798`, `:803-804`, `:809` and `:812` (the mark).

## pin.py's output (`python3 -I pin.py`, exit 0)
```
OK   em1-engaged-with-seat.html  (em1 @ a947eb415; 9 shown, 6 absent, mark x1, 3 sheets)
OK   em1-engaged-no-seat.html  (em1 @ a947eb415; 4 shown, 7 absent, mark x1, 3 sheets)
OK   em1-contact-attempted-with-seat.html  (em1 @ a947eb415; 14 shown, 4 absent, mark x1, 3 sheets)
OK   term1-confession.html  (term1 @ a9e3f5363; 1 shown, 4 absent, mark x1, 3 sheets)
OK   term1-reach.html  (term1 @ a9e3f5363; 1 shown, 4 absent, mark x1, 3 sheets)
OK   term1-neutral.html  (term1 @ a9e3f5363; 1 shown, 4 absent, mark x1, 3 sheets)
OK   term1-all-three.html  (term1 @ a9e3f5363; 3 shown, 2 absent, mark x1, 3 sheets)
```

**What pin.py checks on each page:**
- each sentence is in the page's text;
- each sentence is also in the branch's `Holds.tsx`, read with `git show` (string concatenations joined, `\'` unescaped, whitespace collapsed);
- the other states' sentences are absent;
- "DRAFT, not locked" appears exactly once;
- each inlined sheet is byte-identical to the branch's file;
- the captured section is in the page;
- nothing external is loaded.

**It turns red when the code is sabotaged.** On a copy (since deleted), `scripts/sabotage.py` made three changes and pin.py exited 1:
- one word of W-1 changed: `not on page: "This person reported by text. …"`
- a second mark on the reach page: `mark count 2 != 1`
- `1040px` changed to `1041px` in the shell sheet: `sheet differs from branch: web/src/console/console-shell.css`

The four untouched pages stayed OK.

## How the hand opens them
- **A state page alone:** `file://` works with no server, since nothing external is loaded. It renders at the window's width; use the device toolbar for 375.
- **At exactly 1280 or 375:** use `view.html`. The sure path is `python3 -m http.server 8096 --directory "<S>/5096/pages"`, then `http://localhost:8096/view.html?s=term1-reach&w=375`.
  - Under `file://` the frame's height cannot be measured, so it keeps a fixed 1400px.
  - I did not try `file://` frames in a browser.
- **Theme follows the OS**, as in the console: dark by default, light under `prefers-color-scheme: light`. For both, switch the OS appearance, or use DevTools → Rendering → "Emulate CSS prefers-color-scheme".

## What I could not make faithful
- **Fonts.** `--ui` names `'Switzer'` and `--mono` names `'JetBrains Mono'`, by family only (`console-tokens.css:122-123`).
  - Nothing in `web/` at either tip loads them: no font file, no `@font-face`, no network font (grep exit 1).
  - Neither font is in `~/Library/Fonts` or `/Library/Fonts` here (exit 1).
  - So on this machine the console itself falls back to `system-ui` / `ui-monospace`, and so do the pages. They are faithful to this machine's console, not to a Switzer screen.
- **Placement at 1280.** In the shell, `.room` is a `1fr 288px` grid whose sibling sections place themselves automatically (`console-shell.css:109-116`). So the column the panel lands in depends on how many siblings rendered before it.
  - Here the panel is the room's only child: the wide column at 1280, and the single column at 375 (exact).
  - This comes from reading the CSS, not from a measurement; the full shell was not rendered. If the reading holds, live panels can land in the 288px rail column. That is worth a look by the hand; it is not mine to judge.
- **Not on the pages:**
  - the root's safety-line header and the sandbox strip, both static, left out to keep the frame to the panel;
  - the masthead and the sibling panels, each of which needs a read with no fixture here;
  - interaction (hold-ring fill, a typed reason, the refused-act state).
- **Stylesheets** are inlined as source bytes, as Vite's dev server serves them. A production build may minify or transform them.
- **Not rendered:**
  - TERM-1's confession-plus-reach "together" case (not asked for);
  - the TERM-1 409 sentence, which has no screen;
  - one panel holding both EM-1's row and TERM-1's card, which no single branch carries.
- **Not measured:** door 5078's could-not-verify items (the mark's contrast inside `.esc.high`, 320px reflow, 200% text). These pages now make them measurable.

## Directory (`<S>/5096/`, outside the two exports): sha256 (first 16), then line count
```
861a50c9a82e809c   369  MANIFEST.md
10ce2075b0f385cc   142  pin.py
1e7f0110c58282cf  1416  pages/em1-engaged-with-seat.html
92e130202916f333  1416  pages/em1-engaged-no-seat.html
4e24bc381742dff7  1416  pages/em1-contact-attempted-with-seat.html
725ad693a6b59f62  1416  pages/term1-confession.html
f098fd35f51c3215  1416  pages/term1-reach.html
92237ed90d7d2719  1416  pages/term1-neutral.html
d2d6388651f2cd7c  1416  pages/term1-all-three.html
284ff0937df1ecb4    40  pages/view.html
8e1a27f8022155fd    46  scripts/build.py
05efb52a348b0292    41  scripts/em1.capture.tsx
fe134001a254c547    56  scripts/term1.capture.tsx
464ff46648d3893a   163  scripts/manifest.py
bb6098da8db99170    25  scripts/sabotage.py
capture/: seven *.section.html, seven *.props.json, em1-vitest.log (8e785837fa930a8a), term1-vitest.log (8acdf288d3929f80)
```
The exports `em1/` and `term1/` are kept so the capture can be re-run. Each holds `web/` with `node_modules` and `Holds.render5096.test.tsx`.

## What the brief asked that I did not do
Nothing was left undone. Two notes:
- `em1-engaged-no-seat` is the one page with no fixture case behind it, as the table says.
- I did not open the pages in a browser. The brief kept that for the hand, so the `view.html` frames are untested in a browser.

**Revert:** `rm -rf "<S>/5096"`. There is nothing in any repository to revert. **Branch pushed:** none, since the unit was scratch only.
