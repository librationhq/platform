*Saved verbatim by the orchestrating hand from door 5079's round-3 SubagentHandback message (DOOR-EM1-a round 3, the ordinary door over EM-1's `a947eb415..fcbbc7b9f`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:28 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The 83 MB residue it found and did not touch under its scratch was door 5028's export from the hand's mis-addressed brief, removed by door 5028 at 19:17.*

# DOOR 5079, round 3: the ordinary door over EM-1's delta `a947eb415..fcbbc7b9f` (rounds 3 and 4 as one delta)

## Opening, measured
- **Who I am.** Door 5079, worker 5079. Report-only. I built none of this delta. I spawned no agents. No fetch, no `gh`, no provider, nothing written in H or W. Every write is under `<S>/5079/r3/`.
- **Clock** (`date`, IST): started Tue Oct 13 19:16:53; closed 19:26:17.
- **State at start:**
  - W HEAD `fcbbc7b9f7a024148be0b2a526238a2f104f1a4e`; porcelain, ignored entries included: `!! web/node_modules/` only.
  - Four commits: `21754d229`, `4464fef93`, `3cfcd001e`, `fcbbc7b9f`.
  - `diff --numstat`: register 52/0, `test_console_panel_sentences.py` 11/1, `Holds.test.tsx` 10/2, `Holds.tsx` 21/11.
  - Containers named 5079: `0`. Load at 19:16: `9.07 7.16 11.03`.
- **Residue that was not mine.** At 19:16:53 I found `<S>/5079/r3/x`, an 83 MB export: directory created 19:14, files dated 19:07. By 19:17:08 it was gone, removed by another hand; no process naming it remained. I never touched it. I built my own work beside where it had been, in `<S>/5079/r3/`.
- **Read whole:**
  - the maker's round-3 and round-4 reports;
  - my round-2 report as saved (`:103` signs journey 1, `:151` SAFE);
  - ruling 267 (`RULINGS_2026-10-13.md:27`) and ruling 241 (`RULINGS_2026-10-11.md:29`);
  - rule 36 (`STANDING_AUTHORITY.md:143-146`).
- **Under ruling 241, I quote neither ruling here.** I cite them by path and line.
- **The export.**
  - `git archive fcbbc7b9f` excluding the walls. Walled names in the listing: `0`.
  - Made a scratch repo. Its `ls-tree -r` is `cmp`-equal to the tip's minus the walls (1,768 entries).
  - `npm ci` exit 0.
- **How the tests ran.** Python modules through `<S>/5079/r3/run.py`, which reads the 1-minute load, then runs `python3 -P -m unittest` from the export with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5079 PYTHONPATH=<export>`.

## 1. The mark
- **The rendered mark is gone.** `{smsOnly && (<p className="exportnote">DRAFT, not locked</p>)}` is replaced by a JSX comment (`Holds.tsx:436-444`) in which:
  - the old ponytail is struck;
  - the old JSX is struck (`:441`);
  - a dated line says why it went.
- **Every remaining "DRAFT, not locked" in `web/src` outside tests:**
  - `Holds.tsx:104`, `:437` and `:441`, all inside comments;
  - `Ledger.tsx:356` and `:363`, the cutoff form's own mark, untouched.
- **The three `DRAFT — not seated` comments are struck** (`:395`, `:450`, `:467`). Each now reads "seated by his ruling 267 (2026-10-13), the mark off at this landing", naming the same sentences as before.
- **The header.**
  - `:102-104`, the round-2 text, is unchanged.
  - A dated correction line follows at `:107-111`. That hunk is a pure addition (+5).
  - Nothing earlier is edited.
- **The ⚑ and ⌁ lines.** I extracted every line carrying either marker from `a947eb415`'s `Holds.tsx` and from the tip: 24 and 24, `cmp` exit 0, identical in content and order. No `+` or `-` line of the diff carries a marker (`grep -c` → 0). Only their line numbers shift, by the lines inserted above them.
- **"The only words this row adds"** (`:442-444`) is true: what the texted branch adds over the incumbent row is W-1 to W-8. Its confirmation act is the incumbent one.

## 2. The pins, red first
- **The test change.**
  - H-1: `….split('DRAFT, not locked').length - 1).toBe(1)` → `.toBe(0)`, with the old line struck at `:551-552`.
  - H-2: `toHaveLength(1)` → `toHaveLength(0)`, plus `expect(container.textContent).not.toContain('DRAFT, not locked')` (`:597-598`), with the old line struck at `:594`.
- **Red first.** I exported `a947eb415 -- web` and checked that its `Holds.tsx` is `cmp`-equal to round 2's. The lock files have equal sha256 (`b30a76703eeea7bf`). I ran `npm ci`, laid the tip's `Holds.test.tsx` over it (`cmp` 0), and ran `npm test -- src/console/Holds.test.tsx`, exit 1:

  ```
  × … H-1 at ENGAGED: the attempt is the one act, and it posts the reason …
  × … H-2 at CONTACT_ATTEMPTED: both acts, and no word of a rendered …
  AssertionError: expected 1 to be +0 // Object.is equality
   ❯ src/console/Holds.test.tsx:556:8
  AssertionError: expected [ <p class="exportnote"></p> ] to have a length of +0 but got 1
   ❯ src/console/Holds.test.tsx:597:49
   Tests  2 failed | 31 passed (33)
  ```

  These are exactly the maker's two failures, at the same lines.
- **Green at the tip:** the whole web suite, 373 passed (item 5).

## 3. The exemption's reason
- **The structure is untouched.** I compared the syntax trees of round 2's and the tip's `test_console_panel_sentences.py`:
  - keys `['Dispatch.tsx', 'Entry.tsx', 'Holds.tsx', 'LateDisposition.tsx', 'Ledger.tsx', 'Storm.tsx']` on both sides, same order, `len 6`;
  - `changed values: ['Holds.tsx']`;
  - the tip's value starts with round 2's value (`True`), plus 567 characters;
  - `rest of module AST equal: True`.
- **Only the keys are read by code:**
  - `:328` (`ruled_surfaces`; this is the brief's `:318`, which is round 2's numbering);
  - `:1298` and `:1310`, the accounting.
  - No code reads the reason text.
- **Are the words true of the file?** Yes.
  - The preface at `:173-174` says a surface that reaches a sentence sitting leaves the dict for `TABLE`. `:741` says the same of `Holds.tsx`.
  - The added sentence does not claim that a sitting happened. It says ruling 267 is a ruling rather than a §11 sitting with a register row. That matches `SITTINGS` (`:330-334`: "His cites, one per sitting, each answering to its OWN §11 register row").
  - It leaves PANEL-SITTING-1 to him, and it says the eight are "unchecked by the teeth: an exemption is not a cite". That is true: an exempt surface is outside `ruled_surfaces`, so `test_NO_UNRATIFIED_SENTENCE_renders_on_ANY_RULED_SURFACE` never scans it.
- **The eight named by `OverlayRow`'s parts match the tip:**
  - the two `escmeta` sentences: W-2 `:407` and W-1 `:410`;
  - `well`, `label`, `small`, `lead` and `meta`: W-3 to W-7 at `:452-460`;
  - the `Unsigned` act: W-8 `:469`.
- **Are the words true of ruling 267?** Yes. Line 27 seats eleven sentences: EM-1's W-1 to W-8, and TERM-1's three. Only the eight are on this surface at this tip, so "seated eight of this surface's sentences" is true here.
- **Quoting.** The string cites the ruling by number, path and line and quotes none of his words, so it follows ruling 241. `test_console_panel_sentences`: 16 OK (item 5).

## 4. The register (+52, append-only)
- **Append-only.** The hunk starts after the round-2 note's last line, at `@@ -861,3 +861,55 @@`, with 0 lines removed.
- **The round-3 note's ruling quote** carries line 27's selected option, its label and its full descriptive text, verbatim. I checked it against the file: exact.
- **Against ruling 241, it exceeds the operative clause.**
  - The landing's basis is that text's first two clauses: the sentences are seated, and the mark comes off at their landings.
  - Its third clause, about which sentences join next week's frames, is not this landing's basis.
  - The "(Recommended)" tag is the hand's annotation, not his choice.
  - Ruling 241 says every span other than the operative basis clause is withheld and cited by reference. By its letter, the quote carries one clause too many (A2).
  - The rest of the note's quotes are not his words: code, door reports and maker text.
- **Its other claims, checked:**
  - my `:103` signing sentence and `:151` SAFE: correct;
  - W-1 to W-8 line numbers: correct at the tip;
  - the two before → after assertions: verbatim;
  - the red: matches mine.
- **The round-4 note** quotes no founder words.

## 5. Runs at the tip, once each, one per call
I read the load before every module that runs over 10 s; it was 4.3–6.0 each time, below 10, so I never had to wait.

| run | result | load / wall |
|---|---|---|
| `npm --prefix web test` | exit 0, `Test Files 11 passed (11)`, `Tests 373 passed (373)`, 30.16 s | 6.04 |
| `npx --prefix web tsc --noEmit -p web` | exit 0, no output (export's own TypeScript 5.9.3) | — |
| `test_console` | `Ran 54 tests in 17.358s` OK | 5.70 / 17.7 s |
| `test_console_lexicon -v` | `Ran 17 tests in 0.445s` OK, 17 lines `... ok` | 5.84 / 0.5 s |
| `test_console_panel_sentences` | `Ran 16 tests in 0.093s` OK | 5.45 / 0.2 s |
| `test_overlay_release` | `Ran 16 tests in 51.797s` OK | 4.66 / 52.5 s |
| `test_journey_1_member_reports` | `Ran 1 test in 19.613s` OK | 4.73 / 20.4 s |
| `test_suite_integrity` | `Ran 6 tests in 36.118s` OK | 5.39 / 36.3 s |
| `test_fictional_register` | `Ran 13 tests in 16.573s` OK | 4.27 / 16.7 s |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 | — |
| person-data guard over the delta's added lines | `files 4 added lines 94 non_fictional_pii hits [] … joined []` | — |

Every Python run started from a clean export (`dirty-before 0`).

## 6. Close
- **W:** HEAD `fcbbc7b9f7a024148be0b2a526238a2f104f1a4e`; porcelain `!! web/node_modules/` only. Unchanged.
- **Docker:** containers named 5079 `0`; volumes `0`.
- **Deleted:** both exports (`r3/tip`, `r3/r2`) and both tarballs.
- **What remains in `<S>/5079/r3/`:** logs, the tree listings, the flag-line lists, round 2's `Holds.tsx` and test file, `panel-r2.py`, `delta.diff`, `run.py`. Nothing of the maker's was touched.
- **One read on H, disclosed.** I ran `git -C H grep --untracked 'PANEL-SITTING-1'` to find where the docket id lives. It printed lines from `STATE-2026-10-11.md`, the cost ledger and the maker's report, none walled.

## BLOCKING
**None.**

## Advisory
- **A1. The delta cites two things its landing base does not carry; rule 36 makes landing order a condition.**
  - Ruling 267 is cited at `exchange/RULINGS_2026-10-13.md:27` in `Holds.tsx`, in the checker's reason string and in the register. That file is in neither this branch's tree nor `a2eed0dfb` (`cat-file`: does not exist). Per the brief it reaches main with #328.
  - Rule 36 (`STANDING_AUTHORITY.md:143-146`) admits a ruling only from a rulings file present at or before the landing's base. So EM-1 must land on a base that carries #328, and its `Landing-Basis` must name ruling 267.
  - PANEL-SITTING-1 lives only in H's untracked `STATE-2026-10-11.md:1591`. The tracked checker names an id that no tracked file defines. It needs a tracked home, or a citation by reference, by the landing (the door 4801 A8 class).
- **A2. The register's quote of ruling 267 carries one clause beyond this landing's basis (ruling 241).**
  - The round-3 note quotes the selected option's whole text, including its third clause (next week's frames) and the "(Recommended)" tag. By ruling 241's letter, only the operative clause travels; the rest is cited by reference.
  - If #328 publishes line 27 whole, the quote discloses nothing new. The rule still governs each record.
  - The cure is the hand's: the commits are unpushed, so `4464fef93`'s note can be re-cut before landing to carry the operative clause and cite the rest as `RULINGS_2026-10-13.md:27`.
  - This is not behaviour, so it does not block.
- **A3. Two superseded comments stand unstruck above their dated corrections.**
  - `Holds.test.tsx:591-593` still says the mark renders once at `contact_attempted`. The strike-and-date follows at `:594-596`.
  - `Holds.tsx:436-437` restates ruling 147's general rule above the removed mark.
  - Each is true as history plus its correction, the header's idiom. A reader who stops at the first line misreads it. Words only.
- **A4. The reason string's "seated eight of this surface's sentences" is true at this tip and will need dating when TERM-1 lands.**
  - Door 5078's A4 (`DOOR-EM1-design-5078.md:159-163`) says TERM-1's lines render on this panel. If so, ruling 267's other three seated lines join the same surface.
  - I did not verify TERM-1's placement.

## Could not verify
- PR #328's content and merge state (no `gh`, no fetch). That it carries line 27 as it stands in H is the brief's statement, not my measurement.
- Ruling 147's design questions on the unmarked row (door 5078's), and ruling 64(b) and 123 (door 5077's).
- TERM-1's placement on the Holds panel (A4).
- CI timings: everything here is local, on Python 3.14.3.

SAFE
