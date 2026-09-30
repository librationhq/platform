*Saved by the orchestrator from design door 4723 (the Ledger cutoff control, marked)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DESIGN DOOR 4723: the Ledger's recorded-time cutoff control, marked "DRAFT, not locked" (ruling 147; PR-177)

The harness refuses a sub-agent's report file, so this message is the whole report. I wrote no report file.

## Basis

- **What I judged.** The tip is `274d9f3497c0aa807a90256524cbdfaccc18d9dc` on branch `claude/gh-ledger-cutoff-draft-mark-4724`. Its chain is `f3456576` (the mark's witness), then `173274fc` (L6's cut), then `f50ff788`, then the base `fe19e2b5`.
  - The change under review is `git diff --numstat fe19e2b5 274d9f34 -- web/ design/`, which touches three files:
    - `Ledger.test.tsx`: 267 added, 0 removed.
    - `Ledger.tsx`: 187 added, 33 removed.
    - `console-shell.css`: 29 added, 0 removed.
    - `design/` is untouched.
  - The mark alone (`173274fc`→tip) is `Ledger.tsx` +9/−0 (the `<p>` and its comment) and `Ledger.test.tsx` +17/−0.
- **The doors' reviews bind to the bytes that reached the tip.**
  - Doors 4651 and 4645 give `Ledger.tsx` sha256 `d2b0e6e1…`. That equals `git show 173274fc:web/src/console/Ledger.tsx | shasum -a 256`.
  - They give `console-shell.css` `d3c2ea60…`. That is identical at `173274fc` and at the tip.
  - So both doors' copy and truth reviews cover everything at the tip except the mark.
- **Scratch worktree.** I made a detached scratch worktree from W2's object store at `S/4723/wt`.
  - `web/package-lock.json` has sha256 `b30a7670…` and `web/package.json` has `76a5b902…`, the same in my tree and in `gh-ride-back-windows-end-4721`.
  - I then copied `web/node_modules` with `cp -a` (exit 0; `git status --porcelain` showed 0 lines).
- **Read whole:**
  - the brief;
  - `design/console/DESIGN.md` at the tip: 1,111 lines, §1–§12, every row of §11 including the long ones from A35 to A45, read in chunks;
  - `Ledger.tsx` at the tip;
  - the whole diff.
- **Read in part:**
  - the rules the control touches in `console-tokens.css`, `console-shell.css` and the member `web/src/tokens.css`;
  - the locked candidate at L40–56, L105–113, L132–146, L172–211, L270–278 and L417–454 (not all 533 lines).
- **The record:**
  - Ruling 147 (`exchange/RULINGS_2026-09-30.md` §147).
    - Its span is byte-identical in C and on W2's `origin/main` `b18c0420` (both sha256 `c6c57ded…`).
    - W2's local `main` ref (`cc207fd5`) does not carry the file. The brief's "on `main`" is true of `origin/main` only.
  - PR-177 (`exchange/PRESUMED_RULINGS.md:1824`).
  - Ruling 100 (`exchange/RULINGS_2026-09-25.md` §100): "wording seatings that change no promise" are the hand's.
  - Door 4645 whole, door 4651 whole (including its case-count correction), FRONTIER-4651 whole, the root maker's account, and maker 4724's report.
  - The recorded browser run `P/ledger-cutoff-browser-r1/`: `desktop-cutoff.png`, `narrow-cutoff-focus.png` and `narrow-cutoff-limits.png` (all viewed), plus `narrow-geometry.json` and the harness `main.tsx`. These were taken at `173274fc`, before the mark, with canned fetch.
- **Runs** (in the scratch tree; `PYTHONPATH=<wt>` with `-P`; `__file__` proven to resolve inside the scratch tree):

| Command | Result, verbatim |
|---|---|
| `python3 -B -P -m unittest packages.spine.tests.test_console_lexicon` | exit 0, `Ran 17 tests in 0.321s`, `OK` |
| `python3 -B -P -m unittest packages.spine.tests.test_console_design` | exit 0, `Ran 20 tests in 0.134s`, `OK` |
| `npm --prefix <wt>/web test -- Ledger` | exit 0, `Test Files  1 passed (1)`, `Tests  43 passed (43)`, `Duration  1.56s` |
| my rendering probe (item 5), `npm --prefix <wt>/web test -- door4723-probe` | exit 0, `Tests  1 passed (1)` |

- **Effort.** The founder asked for high effort and my definition pins extra-high. I ran as the harness configured me and cannot observe my own effort level.

## 1. Derived, not invented

**Every token, size, colour and voice the control uses exists in the law. Nothing is minted.** The design guard is green (§12 items 6, 7, 9 and 10: no colour literal, no family outside the two voices, no off-rung size, no `style=`).

| Element | What it uses | Where the law has it |
|---|---|---|
| Mark `<p class="exportnote">` (`Ledger.tsx:363`) | the existing rule `console-shell.css:251–255`: `--fs-fine`, `--ink-muted`, max-width 320px; Switzer | §3.2 (`--fs-fine`, "the export note"), §2.2 (captions/meta), §3.1, L209 |
| Label (`:364`) | `--fs-meta`; colour inherits `--ink`; weight 600 and a 1rem top margin come from the member `tokens.css:29` `label` rule, the same rule every console label gets | §3.2, §2.2; 600 is in §3.2's closed weight set |
| Input (`:365`) | `--sunk`, `--ink`, 1px `--hair-strong`, `--r-sm`, `--fs-note`, `--mono`, padding 10px 12px. This is the house input (`.reasonin` `console-shell.css:420–432`, `.signin input` :535–546) plus mono, `min-height:44px` and `line-height:1.5` | §2.1 (a well), §2.4 ("an input edge"), §6, §3.2 ("the grave-act body and its input"), §3.1 (timestamps are mono) |
| Buttons (`:373–376`) | `.quiet` plus `min-height:44px` | §5.1, "a lateral move". This is the right weight: a read is asking (§5.9), not a `.fill` |
| Help (`:369`), input refusal (`:371`), "Not established" (`:165`) | class `who`. Its only rules are `.console .lentry .who` (`console-shell.css:195–202`), so the class does nothing here. The text falls to `.console`'s body face, `--fs-body` 16px in `--ink` (`console-tokens.css:328–333`) | §3.2 body default. Existing tokens, but in the wrong hierarchy (advisory A2) |
| Result: `dt`, `dd.mono`, `p.mono`, `ul.mono` (`:153–169`) | `--fs-meta`, `--ink-soft`, `--mono`; the `ul` keeps the browser's default disc bullets and indent | §3.2, §2.2, §3.1. The candidate draws no `ul`/`li`/`dl`/`label`/`form` (a grep of it finds only its three `<input>`s, at L314, L407 and L411) |
| Focus | `.console :focus-visible`, 2px `--ink`, offset 2px (`console-tokens.css:408–411`). It beats the member's accent ring (`tokens.css:39–43`) on specificity, (0,2,0) against (0,1,1). The recorded geometry reads `outline: rgb(232, 234, 237) solid 2px` | §7.5, DON'T 3 |

**New CSS is 11 rule blocks, 12 selectors (`console-shell.css:807–833`). Every one is a composition, none an invention.**
- Four are layout only: `.ledger-cutoff`, `.ledger-cutoff p`, `.ledger-cutoff-controls` and `.ledger-cutoff-result`.
- Two set margins only: `…-result dl` and `…-result dd`.
- Five set type or colour from existing tokens: `label`, `input`, `controls button`, `dt`, and `p, ul`.
- None mints a token, rung, family, weight, letter-spacing, colour or register, and none uppercases.
- Two things have no precedent. The 44px minimum is an accessibility floor the law does not state. The input's `line-height:1.5` is the only `/ 1.5` in either sheet or the candidate. Neither is a token.

**Placement.** The form is the first child of `<section class="ledgrid">`, above `.lhead` (`Ledger.tsx:353–378`, then `ChainHead` at `:222`).
- The locked drawing opens the ledger column with `.lhead` (L422–424). §5.7 makes that header "the chain's condition".
- The law draws no control above any screen's header:
  - its one query input, the ask-well, sits at the foot of the calm screen (§5.9, L107);
  - the ledger's one control, the export row, sits at its foot (§5.7, L448–452);
  - grave acts fold down (§5.6).
- **So the control does not sit where the law's grammar puts a control** (advisory A1).
- **It does not disturb the locked entries.** Their grammar is unchanged: `<span class="when">` became `<time class="when">`, with the same class and rule, and the headline, `who` and seal chip are unchanged.
  - In current mode, the only visible change to Screen 4 is the form block above the header.
  - In cutoff mode the export row (L448–452) is withheld, which is truthful: the export is not cutoff-scoped.

## 2. The words

| Words | Their standing |
|---|---|
| `DRAFT, not locked` | Ruling 147's own words, verbatim: the option he selected, and the hand's reading. Not in §11. Lawful by 147 itself. |
| 12 builder-authored fragments: `Recorded on or before`; `Use a full ISO date and time with Z or a numeric offset, such as 2026-01-15T14:30:00+05:30. Matching includes the cutoff.`; `Apply cutoff`; `Return to current ledger`; `Enter a full ISO date and time with seconds and Z or a numeric offset.`; `Cutoff returned by the server`; `Read started`; `Basis`; `Chain scope`; `Not established`; `the read answered with an invalid record`; `the read failed` | Not in §11's register, not seated, not raw. Each is classed as ordinary engineering copy under ruling 100 in door 4651's table (lines 37–50, 12 rows) and door 4645's table (lines 35–50: the same 12, plus the entry `recorded_at` and the breakage row). Both doors reviewed the bytes that reached the tip unchanged. |
| Machine-returned values: `stored sealed-event recorded_at`; `tenant chain at read time; not a historical prefix proof`; `matching sealed entries` / `no matching sealed entries`; the five limits; the two returned clocks | Rendered verbatim in mono. Lawful under §3.1 and the precedents in §11-A42(a) and §11-A43 F3. Both doors checked them against the unchanged backend. |
| `✕ no ledger`, `the read failed (<status>)`, `the read answered with no record`, the server's `detail`; the breakage paragraph's export-below sentence, now conditional | Already on this screen before the change, now reached by new paths. The breakage wording is unchanged and only omitted in cutoff mode. |

- **The lexicon cannot host any of this, and nothing needs it to.**
  - Chrome is not a registry word. The map's keys are held equal to the six registries' words, and §11-A43 records why chrome cannot sit there.
  - `Ledger.tsx` is listed in `UNRULED_SURFACES` in `test_console_panel_sentences.py:182–185`. I read that from the bytes; I did not run that module.
  - The lexicon guard is green 17/17. That proves no new fallback site, no new detail-reader site and no drift in the map. It does not approve the chrome.
- **Sentences neither registered nor lawfully raw: none.** Every rendered sentence is one of four things: 147's mark, ruling-100 chrome classed by two doors, a machine value shown verbatim, or wording already on this screen.

## 3. The mark

- **Where it is.** `<p className="exportnote">DRAFT, not locked</p>` at `Ledger.tsx:363`. It is the first child of the form (`:354`), directly above the label (`:364`).
  - It is text, not a control, with no `aria-hidden` and no `hidden` (the probe's attribute dump shows neither).
- **Rendered once.** My probe shows exactly one mark in each of the four settled states: current, input refused, cutoff, and server refused (`S/4723/probe.log` lines 13, 56, 81, 154).
  - It is absent only before the first read settles, when the whole section renders nothing (§7.2; `Ledger.test.tsx:115–128`).
- **It uses an existing voice**: the quiet note of L209 (`console-shell.css:251–255`).
  - The capital DRAFT in Switzer is not DON'T 8's "uppercase human speech". It is typed text, not `text-transform`, and the founder drew the same shape himself: `<b>SANDBOX</b>` in the Switzer sandbox strip (L274, with L49–51).
- **It is witnessed** by `Ledger.test.tsx:901–909`, which asserts exactly one mark, inside the form, not under `[aria-hidden="true"], [hidden]`. My run: `Tests  43 passed (43)`.
  - Red-first and the sabotage run are maker 4724's record. I did not reproduce them.
- **It is ruling 147's mark, verbatim**: "land marked 'DRAFT, not locked'", matching every character including the comma and the case.

## 4. A person's use

- **The label says neither whose clock nor what "recorded" means.**
  - Neither the label nor the help says the cutoff is the ledger's stored `recorded_at`, not when something happened, and not what was known at that moment.
  - The honest basis appears only after applying, in machine words: `Basis`, `Chain scope`, and the `Not established` list, which includes `externally authenticated event time` and `commit-time visibility`.
  - The component's comment at `:80–81` is honest in code, but on screen the honesty rests on engineering vocabulary (advisory A5).
- **The result states its basis honestly.** The basis, scope, all five limits and the read-start clock are shown. The count in the header stays the whole campus chain at read time, labelled by the existing `who` line.
- **What an operator would misunderstand: the clocks.** My probe ran in Asia/Calcutta. On one screen it showed:
  - the cutoff as `2026-08-12T20:13:03+00:00` (`probe.log:112`);
  - the entry's visible clock as `01:42`, local time with no date (`:142`);
  - the chip reading `chain verified 02:30`, which is the read time in local time (`:101`).

  An operator typing `…+05:30` gets the answer back displayed in `+00:00`. Entries cannot be compared with the cutoff by eye (advisory A4).
- **Refusals.**
  - The input refusal says what to do.
  - A server refusal renders `✕ no ledger — <server's reason>`. That says what happened in the server's words, but not what to do next. Recovery is the `Return to current ledger` button, still visible above it. "no ledger" can read as "the ledger is gone" (advisory A5).
- **Keyboard.**
  - Tab order is input, then Apply, then Return. The mark, label and help are not focusable.
  - Enter in the input submits: one form with a submit button, which is standard implicit submission. The committed witness uses `fireEvent.submit`, not a key press. The root maker's browser record says Enter submits; that is maker evidence the doors reviewed, not mine.
  - Focus stays on the control after Apply or Return, because the form stays mounted once `settled` (`:350`).
  - DON'T 9's "no Enter-to-send" is not engaged: this is a read.
- **Nothing announces the result.**
  - The result and server refusals have no live region.
  - The input refusal carries `role="status"` but is mounted already holding its text (`:371`), so whether assistive technology announces it is not established.
  - The full entry timestamp is exposed only as `aria-label` on `<time>` (`:402`). Door 4651 reports axe marked that `aria-prohibited-attr` incomplete (advisory A8).
- **44px.** The input and both buttons have `min-height:44px` (`console-shell.css:817`, `:828`). The recorded geometry at 375px shows 44/44/44.
- **Contrast.**
  - Every text pair used is a declared ledger pair on `--field` or `--sunk` (`console-tokens.css:254–262` dark, `:289–297` light), held at ≥4.5 by the green design guard.
  - The empty input's boundary is not text. I measured it with an inline WCAG 2.x computation (the border painted over the input's own sunk fill):
    - dark: edge against the field 1.51:1, fill against the field 1.03:1;
    - light: edge 1.67:1, fill 1.11:1.
  - The input has no placeholder. See advisory A3 for §2.4.
- **Phone width.** The recorded 375px captures show the controls stacked, the help wrapped, and all five limits visible. §8's "never honesty" holds.

## 5. The screen for the founder's weekly lock

I rendered the tip's Ledger in jsdom with fictional fixtures. The probe was written into my own scratch worktree and deleted before I removed it. It dumps DOM order, attributes and every console-sheet rule matching each new element (`S/4723/probe.log`). Visual weights come from those rules plus the recorded captures.

**Default (current) mode.** In the product it follows `LateDisposition`'s last `<h3>Last-inch work</h3>` (`ConsoleShell.tsx:941–944`; `LateDisposition.tsx:114`). Top to bottom:
1. `DRAFT, not locked`: 12px Switzer, muted.
2. `Recorded on or before`: 13px Switzer, weight 600, ink.
3. An empty input across the full 760px column: a sunk well with a hairline edge, 44px tall.
4. The help sentence: **16px Switzer in full ink, louder than its label.**
5. Two quiet hairline buttons, `Apply cutoff` and `Return to current ledger`, 44px tall.
6. `The ledger` (21px, weight 600) with the teal seal chip `chain verified HH:MM · N entries · 0 breaks`.
7. `this walk checked …`: 16px ink (already on this screen before the change).
8. The entries, in the locked grammar.
9. The export row.

**Cutoff mode.** Steps 1–7 as above. Then the result block: four label/value pairs (small `--ink-soft` labels over mono values), the selection line, `Not established` at 16px ink, and five disc-bulleted mono lines. Then the selected entries. No export row.

**Server refusal.** Steps 1–5, then `✕ no ledger — <reason>` at 16px ink.

**Would a screenshot show the control as derived and marked?**
- **Marked:** yes, once, and legible (`--ink-muted` on `--field` is a declared pair). But it is the smallest and dimmest text in the form, and it does not say which part is the draft.
- **Derived:** yes, by tokens. He would see three visible departures:
  - the control sits above the ledger's header;
  - the help line and "Not established" are louder than their labels;
  - a bulleted list.
- The recorded captures (at `173274fc`, before the mark, in a harness that adds a fictional `<h1>Ledger</h1>` the product does not render) show steps 2–9 exactly as described. None shows the empty default state.

## What the founder will see

At the top of the ledger section: a small grey "DRAFT, not locked", then a labelled timestamp field with a large instruction sentence beneath it and two outlined buttons. Below that, his drawn ledger unchanged: the header, the entries and the export.

After a cutoff is applied, a stacked block of machine facts and a bulleted list of five limits sits between the header and the entries, and the export disappears.

It is built from his tokens and carries his mark. What he will most likely want to strike or move is:
- where the control sits (above his header, not at the foot where his drawing puts its controls);
- the oversized instruction line;
- the engineering wording of the limits.

## BLOCKING

**None.**

## Advisory

- **A1. The control sits above the ledger's header; this is his most likely strike.**
  - The locked column opens with `.lhead` (L422–424), and §5.7 makes that header law. The law's only query input and the ledger's only control both sit at the foot (§5.9, L107; §5.7, L448–452).
  - In the product the form follows `LateDisposition`'s `<h3>Last-inch work</h3>`. So in the heading outline the control belongs to the previous section, and a screen-reader user jumping to "The ledger" lands after it.
  - The options are his:
    - (a) as built: the filter above what it filters;
    - (b) at the foot, above the export row, which is the precedent of §5.9 and §5.7;
    - (c) directly under `.lhead`.
  - Not blocking: ruling 147 lets derived screens compose his grammar, the entries are undisturbed, and a struck placement is rebuilt, not argued.
- **A2. The `who` class does nothing outside `.lentry`, so the help, the input refusal and "Not established" render in the body face.**
  - Evidence: `console-shell.css:195–202` is the only `.who` rule. The probe shows no type or colour rule matching these elements (`probe.log` lines 20–21, 63–66, 132).
  - The result: a 16px full-ink instruction under a 13px label, and a 16px "Not established" over 13px mono lines.
  - It is the same accident §11-A44 F-C recorded for the case-room ("goes to a design pass and not to a quiet re-style"). It is already on this screen at `fe19e2b5`: `ChainHead`'s `who` line and the `✕ no ledger` line.
  - Not blocking: the face is existing tokens (`--fs-body`, `--ink`), not minted.
  - A cure would be a composition, for example giving these elements the `.lentry .who` face (`--fs-caption`, `--ink-muted`). That is for a design pass or his eye, and the orchestrator dispatches it.
- **A3. §2.4: the empty input's only visible boundary is its hairline.**
  - §2.4: "A control whose only affordance is a hairline is a violation — it would be invisible to a low-vision operator."
  - The input sits directly on `--field` and has no placeholder. Measured edge against the field: 1.51:1 dark, 1.67:1 light. Fill against the field: 1.03:1 and 1.11:1.
  - His drawn ask-well sits on the field too, but carries its extent in a placeholder (L108–110, L314; the ledger pair "the ask-well placeholder").
  - The house `.reasonin` / `.signin input` idiom has no placeholder anywhere in `web/src/console`. That idiom sits on cards; this is its first use on the bare field.
  - Not blocking: it is not this change's invention, and the visible label directly above is programmatically tied to the input (clicking it focuses the field).
  - Whether that adjacent label counts as the identifying text §2.4 accepts for `.quiet` is his reading. None of the recorded captures shows this empty state.
- **A4. Three clocks in two frames.**
  - The cutoff and read-start are shown as the server's ISO strings in `+00:00`. Entry clocks are local time-of-day with no date. The chip's "verified HH:MM" is local read time.
  - Probe (Asia/Calcutta): cutoff `…T20:13:03+00:00`, entry `01:42`, chip `02:30`.
  - An operator cannot compare an entry with the cutoff by eye, and may think the server changed a `+05:30` cutoff. The format and the words are his to rule.
- **A5. Words he may strike or seat.** All are ruling-100 chrome, open to his weekly strike.
  - `Recorded on or before` and its help do not say it is the ledger's stored time, as opposed to when something happened or what was known.
  - The honesty rests on machine phrases an operator is unlikely to parse (`commit-time visibility`, `graph or membership history`, `tenant chain at read time; not a historical prefix proof`). He may want seated human sentences for them, in the style of the A35 sitting.
  - `✕ no ledger` is reused for a refused cutoff, where it can read as "the ledger is gone".
  - `Cutoff returned by the server` shows the operator's own instant in a different offset.
- **A6. The mark borrows `.exportnote`.**
  - A later hand restyling the export's note restyles the mark, and nothing guards the coupling. The maker disclosed this in its `ponytail:` comment.
  - It is the quietest text in the form and does not name its scope: this control, not Screen 4's locked grammar.
  - Ruling 147 gives only the words. Prominence and scope are his.
- **A7. Compositions that depart from the nearest drawn or house precedent without minting anything.**
  - The label is in `--ink`, where the house `.reasonlabel` uses `--ink-muted` (`console-shell.css:414–419`).
  - `dt` is in `--ink-soft`, where §2.2 and `.kv .k` put key labels in `--ink-muted`. And it is a stacked `dl` rather than §5.5's `.kv` rows.
  - The `ul` shows browser-default disc bullets. The candidate draws no list; the law's list grammar is hairline-divided rows (`.kv`, `.ref`, `.fates .r`).
  - The input is mono, while both drawn inputs are Switzer (L109, L180). That is defensible under §3.1's "timestamps".
  - `--r-sm` is used outside a folded act (§6's letter), following the house `.reasonin`.
  - `line-height:1.5` has no precedent.
  - The 44px minimum makes these two `.quiet` buttons taller than every other `.quiet` in the console.
  - The input spans the full column for a value of about 32 characters.
- **A8. Announcements, for a later real-browser and assistive-technology pass.**
  - The result and server refusals have no live region.
  - The input refusal's `role="status"` element is inserted already holding its text.
  - The full entry timestamp lives only in `aria-label` on `<time>`, which door 4651 reports axe marked incomplete `aria-prohibited-attr`.
  - None of these is design law. Whether the result or the full timestamp is announced is not established.

## Could not verify

- **No browser here.**
  - I have no visual render of the tip with the mark.
  - I saw no empty default state, no light theme, and no real layout at any width.
  - I could not check whether a 13.5px input zooms on focus on phones, or what assistive technology announces.
  - The recorded captures are maker-origin, at `173274fc` before the mark, in a harness. I viewed them; I did not make them.
- **The mark witness's red-first and sabotage runs** are maker 4724's record, not reproduced.
- **`test_console_panel_sentences`** was not run, because the brief did not name it. Ledger's entry there is from the bytes only.
- **The boundary contrast figures** are my own inline computation, which assumes the border is painted over the input's sunk fill (the default `background-clip`). The §12 guard declares no non-text pairs, so it does not measure them.
- **The backend truth and ruling 100's copy classification** are the doors' reviews. I checked that their tables cover every rendered fragment; I did not re-litigate them.
- **Pull request 311's closure** was not checked on GitHub (no `gh`).
- **The founder's intended scope for the mark** (the control or the whole screen) cannot be determined from the ruling's text.
- **Other surfaces on the same page** (`Holds.tsx`, `LateDisposition.tsx`, both present at the base before ruling 147, neither marked) were not judged. PR-177 (5) records the Holds mark as owed. A screenshot of `?card=` will show one mark among several surfaces the drawing never drew.

## Closure

- **Scratch worktree removed.** `git -C W2 worktree remove S/4723/wt` exited 0, and `git -C W2 worktree list` shows 0 lines matching 4723. The copied `node_modules` went with it.
- **The probe was deleted before removal.** After deleting it, `git status --porcelain` showed 0 lines with HEAD at `274d9f34`.
- **Left under `S/4723/`:** `lexicon.log`, `design.log`, `ledger-vitest.log`, `probe.log`.
- **Everything else was read-only.** On W2 I ran only `git -C` show, log, cat-file, worktree add and worktree remove. C and the maker's worktree were read only.
- **What I did not do:**
  - I opened no hold-close or walled path.
  - I used no network, `gh`, push, container or `git stash`.
  - I chained no `cd` and no `&`.
  - I spawned no agents and touched no sealed file.
- **Clock:** 2026-09-30 13:29:56 IST, read from `date`.

SAFE
