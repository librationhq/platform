*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4724 (the Ledger cutoff control's DRAFT mark)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

MAKER 4724: final report. The harness refuses a sub-agent's report file, so this message is the whole report. I wrote no report file.

## Summary
- **Commit 1, the witness (red first):** `f34565769b66d42cb645b685c4ec9c276128820a`, "test: the Ledger's cutoff control carries the DRAFT mark (ruling 147), witnessed first".
- **Commit 2, the mark:** `274d9f3497c0aa807a90256524cbdfaccc18d9dc`, "feat: the Ledger's cutoff control is marked "DRAFT, not locked" (ruling 147)".
- **Branch:** `claude/gh-ledger-cutoff-draft-mark-4724`.
- **Tip:** `274d9f34…`, tree `99ac6fa2c9fb8a458b6a0d5227f7fe3700d5f3af`.
- **Base (the tip I built on):** `173274fc65f5319a55b01d853965445498bf4ca2`.
- **Worktree (WT):** `~/Work/.libration-platform-worktrees/gh-ledger-cutoff-draft-mark-4724`.
- **Not pushed.** The brief narrows the maker default: never push, never open a pull request, never land. So no branch sha was pushed. The local tip is `274d9f34`.

**Files changed** (base to tip, line counts at tip, first 16 hex of sha256):
- `web/src/console/Ledger.test.tsx`: +17/−0, 910 lines, sha256 `521e10a1ed47cb08`
- `web/src/console/Ledger.tsx`: +9/−0, 489 lines, sha256 `271e5e27d8ad3fcc`
- `console-shell.css` and `design/console/DESIGN.md` are untouched. The reasons are in "The mark" below.

Each commit's `Work manifest:` is byte-equal to its own `git show --numstat` (checked with `od -c`). The four trailers parse as one contiguous paragraph under `git interpret-trailers --parse`, in both commits.

**Revert (if wanted):** `git -C "~/Work/.libration-platform-worktrees/gh-ledger-cutoff-draft-mark-4724" revert --no-edit 274d9f34 f3456576`, or simply discard the unpushed branch.

## Basis
What I verified against the bytes:
- **Base and worktree:** `173274fc` is on `origin/codex/governed-handoff-root-r3`. The worktree was created from W2 exactly as the brief says. I edited nothing in W2 and ran nothing there, apart from read-only `git -C` show, log and grep, plus the `worktree add`.
- **Lock files:** `web/package-lock.json` is equal in both trees (`b30a7670…`), and so is `package.json`. I copied `web/node_modules` from gh-ride-back-windows-end-4721 with `cp -a`. It is git-ignored. I downloaded nothing.
- **Ruling 147:** the brief's quotation is verbatim in the "As offered" text of `exchange/RULINGS_2026-09-30.md` §147. The hand's reading is also there: "a derived operator screen invents no visual language and carries the mark 'DRAFT, not locked' until he locks it". It arrived with `6192c2f3`, which is an ancestor of `origin/main`.
- **The Ledger form:** in `Ledger.tsx` and `Ledger.test.tsx` the form renders only after the first read settles, and then in every state (current, cutoff, refused). The label is "Recorded on or before". Its CSS is `.console .ledger-cutoff*`.
- **The lexicon guard:** `test_console_lexicon` is stdlib-only, with no container.
- **The doors:** 4645 and 4651 both read Ledger as a "historical whole-file docket" in the panel-sentence guard. 4645 says its green "does **not** approve this copy".

What I found wrong or loose:
1. **Local `main` is stale.** "On main since 6192c2f3" is true of `origin/main`. The local `main` ref in this repository does not contain `6192c2f3`.
2. **The precedent marks one line, not several.** The brief says the ride-back unit "marked its DESIGN §11 lines". In `4ca3790f`, only the A35 line carries "DRAFT, not locked — ruling 147". The A20 line changed without the mark.
3. **The form is not always rendered.** It is absent before the first read settles. The existing §7.2 case "renders NOTHING while the read is in flight" already holds that absence (`textContent` must be `''`), so I added no duplicate assertion.
4. **The brief omits two guards that read these files:**
   - `test_console_panel_sentences.py` lists `Ledger.tsx` in `UNRULED_SURFACES`, so the new phrase trips nothing there.
   - `test_console_design.py` scans every file in `web/src/console/` for colour literals, font faces, raw sizes and `style=`. Those are items 6, 7, 9 and 10 of DESIGN §12.

**My own error, corrected by appending.** Commit 1's body says the pull request closed for this was "PR177". The record shows the closed pull request is **311** (`exchange/DOCKET-2026-09-26.md`, the 2026-09-30T07:34:25Z line). PR-177 is the *presumed ruling* that closed it (`exchange/PRESUMED_RULINGS.md`). I did not amend commit 1. Commit 2's body carries a correction pointing back to `f3456576`. The `Landing-Basis` trailer's "PR177" is the brief's text verbatim and correctly names the presumed ruling.

The founder asked for high effort; my definition pins extra-high. I ran as the harness configured me and cannot observe my own effort level.

## The mark
- **Where it sits:** `Ledger.tsx`, as the first child of `<form className="ledger-cutoff">`, directly above the "Recorded on or before" label.
- **The exact element:** `<p className="exportnote">DRAFT, not locked</p>`. It is a paragraph of text, not a control. It has no `aria-hidden` and no `hidden`.
- **Its face:** `.console .exportnote` is this screen's own quiet-note class: `font-size: var(--fs-fine)`, `color: var(--ink-muted)`, `max-width: 320px`. The existing `.console .ledger-cutoff p` rule adds `margin:0` and `overflow-wrap:anywhere`, with no property conflict. No CSS was written. It is Switzer, the human voice, because the phrase is the founder's own (DESIGN §3.1: "ask who authored this string").
- **Why not the other classes:**
  - `.kicker` and `.meta` are mono and `text-transform: uppercase`. They would visually alter his mixed-case phrase.
  - The form's own `.who` has no rule outside `.lentry`. It would render at body size in full ink, which is not small or muted.
  - `.nodeliv` and `.escmeta` (caption size, muted) belong to other surfaces.
- **ponytail comment:** the element carries one naming the ceiling. It borrows `.exportnote`'s face instead of minting a rule; a named rule is needed only if the design door or his lock wants the two apart. The element is removed when he locks or strikes the screen.
- **For design door 4723:** the class name says "export" while the text is a draft mark. That is disclosed as a deliberate reuse, not hidden.

**The lexicon rule applied: the mark is chrome, not a wire word, so nothing may register it, and DESIGN.md is untouched.** In the tests' own words:
- `test_console_lexicon` holds `lexicon.ts`'s keys EXACTLY equal to the six registries' words. An entry for this phrase fails "THE MAP CARRIES A WORD NO REGISTRY ADMITS — a sentence for a literal that cannot arrive".
- §11-A35 is held equal to the map's null keys. A line there fails "§11-A35 asks him to rule on a word that is no longer unmapped".
- §11-A43 records the same structure for chrome: "`lexicon.ts` could not host them and extending it would have reddened its own `extra` assertion".
- `test_console_panel_sentences` exempts the file: `"Ledger.tsx": "… no ratified row governs a word on this one"`.
- The mark adds no `??` fallback and no `detail` read, so the pinned `FALLBACK_SITES` and `READER_SITES` are unchanged.

## The witness
- **The case:** one new case in `Ledger.test.tsx`, "ruling 147 — the derived cutoff control carries the DRAFT mark › marks the cutoff form "DRAFT, not locked", once, beside it". It uses the PR77 idiom `cutoffView()` and asserts three things:
  - `screen.queryAllByText('DRAFT, not locked')` has length 1;
  - the form `contains` it;
  - `closest('[aria-hidden="true"], [hidden]')` is null.
- **Red first, at `f3456576`:** `npm --prefix web test -- Ledger` exits 1. The result line is `Tests  1 failed | 42 passed (43)`, with `AssertionError: expected [] to have a length of 1 but got +0` at `Ledger.test.tsx:906:19`, which is `expect(marks).toHaveLength(1)`. Only the new case fails. The baseline at `173274fc` was `Tests  42 passed (42)`.
- **The sabotage (σ), at `274d9f34`:** I deleted the `<p className="exportnote">…</p>` line from the render (`git diff --numstat`: `0 1 web/src/console/Ledger.tsx`). The same command then exits 1: `Tests  1 failed | 42 passed (43)`, with the same `AssertionError` at `906:19`.
- **Restored:** with `git -C WT checkout -- web/src/console/Ledger.tsx`. After that, `git status --porcelain` shows 0 lines, and the file's `hash-object` `5902f67f30a73d4e0ec3beb189c6287ddd9e13db` equals `HEAD:web/src/console/Ledger.tsx`. The re-run gives `Tests  43 passed (43)`.
- **Why the case is needed:** nothing else refuses this sabotage. The full suite was green before the witness existed.

## Runs
Verbatim result lines, run in WT, with output in the S/4724 scratch folder:

| Command | Result line |
|---|---|
| `npm --prefix WT/web test -- Ledger` at base | exit 0, `Tests  42 passed (42)` |
| same, at commit 1 | exit 1, `Tests  1 failed \| 42 passed (43)` |
| same, at commit 2 | exit 0, `Tests  43 passed (43)` |
| `npm --prefix WT/web test` (all files) | exit 0, `Test Files  11 passed (11)`, `Tests  370 passed (370)` |
| `npm --prefix WT/web run build` | exit 0, `✓ built in 406ms` |
| `PYTHONPATH=WT SPINE_TEST_WORKER=4724 python3 -B -P -m unittest packages.spine.tests.test_console_lexicon` | exit 0, `Ran 17 tests in 0.291s`, `OK` |
| `python3 -B WT/tools/archmap.py --check` | exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| σ: `npm --prefix WT/web test -- Ledger` | exit 1, `Tests  1 failed \| 42 passed (43)` |
| after restoring | exit 0, `Tests  43 passed (43)` |

Notes on how two runs were made:
- **The lexicon run.** I first ran the lexicon module as `cd WT && … | tail -4`. That was a `cd` in a chain, which breaks the brief's rule, and a pipe that hid the exit status (ledger E-2). It ran in WT: `&&`-guarded, "Ran 17 tests", "OK". I re-ran it without `cd` and with the exit captured, as in the table. I proved which file loads: with `-P`, `module.__file__` and `REPO` resolve to WT.
- **archmap** takes its root from its own `__file__`, so it mapped WT.

## What I did not do
- **Did not run `test_console_design`** (or `test_console_panel_sentences`), because the brief does not allow them. By reading only, my new bytes contain:
  - no `#`-hex, no colour function, no named colour after a colon (the JSX comment is `/* */`, which that scan strips);
  - no px size and no `style=`.

  Recommend the design door or the orchestrator run `test_console_design`, since it scans both changed files.
- **Did not touch** `DESIGN.md`, `lexicon.ts` or `console-shell.css`. No test requires it, as shown above.
- **Did not push**, open a pull request, land, run the oracle, `land.sh` or `check_landing.py`, or use `gh`.
- **Did not use a container.** None was needed, and there is none to remove.
- **Did not visually check** the mark in a browser or in a screenshot. The words and markup are witnessed in jsdom; its appearance, including light and dark themes, is design door 4723's to judge.
- **Did not verify against GitHub** that pull request 311 is closed. I have only the docket's record of it.

## Closure
- **WT is clean at the tip `274d9f34`.** `git status --porcelain` is empty. Ignored and left in place: `web/node_modules/` (copied), `web/dist/` and `web/tsconfig.tsbuildinfo` (from the build).
- **W2, C and every other tree are untouched.** I only read from them.
- **Scratch is only under S/4724/** (`/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4724/`):
  - base-ledger.log, red-ledger.log, green-ledger.log, green-web-all.log, build.log
  - lexicon.log, archmap.log, sigma-ledger.log, restored-ledger.log
  - msg1.txt, msg2.txt
- **Clock:** 2026-09-30 13:13:56 IST, read from `date`.
