*Saved verbatim by the orchestrating hand from door 5077's round-3 SubagentHandback message (DOOR-EM1-b round 3: rulings 64(b)/89/235 and 123 over EM-1's `a947eb415..fcbbc7b9f`); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 19:22 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5077, round 3: rulings 64(b), 89, 235 and 123 over EM-1's re-cut delta `a947eb415..fcbbc7b9f`, as one delta

**Verdict: SAFE, with no blocking finding.** Nothing in this delta weakens a check, and ruling 123's answer is still NO. Keeping `Holds.tsx` in the checker's exemption list with a dated reason is the honest state pending the founder's PANEL-SITTING-1, not a weakening.

## Opening (measured)
- **Who I am:** door 5077, Claude Opus 5.5, worker id 5077, report-only. I built none of rounds 3 or 4, spawned no agents, and wrote nothing in W, H or C. New scratch went only under `<S>/5077/r3/`; I also re-used, read-only, two round-1 scripts under `<S>/5077/scripts/` (`cs.py`, `piiscan.py`).
- **Clock** (`date`, IST): started Tue Oct 13 19:13:19 2026, closed 19:18:10.
- **W at start:** HEAD `fcbbc7b9f7a024148be0b2a526238a2f104f1a4e`. `status --porcelain --ignored` shows only `!! web/node_modules/`, so the tracked tree is clean. Containers named 5077: 0.
- **The delta:**
  - `git log a947eb415..fcbbc7b9f` lists four commits: 21754d229, 4464fef93, 3cfcd001e, fcbbc7b9f.
  - `--stat` gives `4 files changed, 94 insertions(+), 14 deletions(-)`, all four modified (`M`): the register (+52), `test_console_panel_sentences.py` (12 lines), `Holds.test.tsx` (12) and `Holds.tsx` (32).
- **Export:** `git -C W archive … ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` of `fcbbc7b9f`. Walled names in `tar -tf`: `0`. 1768 files.
- **Read whole:** the maker's round-3 and round-4 reports, my round-2 report (`DOOR-EM1-b-r2-5077.md`), ruling 267 (`H/exchange/RULINGS_2026-10-13.md:27`) and ruling 241 (`H/exchange/RULINGS_2026-10-11.md:29`). Both rulings are cited here by number and path only (ruling 241).

## 1. Nothing weakened

**`Holds.test.tsx`**
- `git diff -U0`, comment lines excluded, changes exactly these code lines:
  - `-      .toBe(1)` → `+      .toBe(0)` (H-1);
  - `-    expect(queryAllByText('DRAFT, not locked')).toHaveLength(1)` → `+    … .toHaveLength(0)` (H-2);
  - one line added: `+    expect(container.textContent).not.toContain('DRAFT, not locked')` (H-2).
- **Counts** (lines starting `//` excluded):
  - `expect(` goes 84→85: none removed, one added.
  - The raw count goes 84→87; the extra two are the struck old pins kept in comments.
  - `^\s*it\(` stays 27→27, and `it.each` 2→2.
  - Markers (`.skip/.only/.todo/xit/xdescribe`): 0→0.
- **No other assertion in the file moved.** The `-U0` diff's code lines are only the three above.

**`test_console_panel_sentences.py`** (AST over git objects, base `a947eb415` against tip `fcbbc7b9f`)
- **Top level:** 53 nodes before and after. The only differing node is `UNRULED_SURFACES`.
- **Inside the dict:**
  - It has 6 keys before and after, in the same order: `Dispatch.tsx`, `Entry.tsx`, `Holds.tsx`, `LateDisposition.tsx`, `Ledger.tsx`, `Storm.tsx`.
  - Only the value for `Holds.tsx` differs. It is one string literal (implicit concatenation), and the new value starts with the old one: 129 → 696 characters.
- **Byte-identical:** `TABLE`, `SITTINGS`, `RATIFIED`, `SHELL_DOCKET`, `LATE_DISPOSITION_PENDING`, `_CITE`, `_RAT_CITE`, `_MARK`, and every class and function (every tooth and guard).
- **Only the keys are read.** Outside comments, `grep` finds `UNRULED_SURFACES` used only as a key set: `:328` (`ruled_surfaces`), `:1298` and `:1310`. The reason string is read by no code, and no other module names the dict.
- **`ruled_surfaces()` is unchanged.**
  - The console `.tsx` listing (excluding test and spec files) is equal at both revisions (`cmp` rc=0), and the keys are equal, so the set is the same.
  - Imported from the tip export, it returns 4 surfaces: `['CaseRoom.tsx', 'ConsoleShell.tsx', 'Escalations.tsx', 'Quarantine.tsx']`.
- **No exemption was added or widened.** `Holds.tsx` was already exempt at `a2eed0dfb` (door 4801's A9).

**`Holds.tsx`**
- I stripped every `{/*…*/}`, `/*…*/` and `//` comment from both revisions and diffed the code lines (`strip.py`).
- The code goes from 456 to 453 lines, and the only lines removed are the mark block: `{smsOnly && (`, `<p className="exportnote">DRAFT, not locked</p>`, `)}`.
- No other JSX node or expression changed. Everything else in the diff is comments.
- The rendered frames are door 5078's to measure.

## 2. The 64(b) judgment: keeping the exemption is the honest state pending PANEL-SITTING-1, not a weakening
- **Nothing the checker reads changed.** Its subject set, its cites and its teeth are byte-identical, and the eight sentences were unchecked before this delta as well as after it. Changing a reason string that no code reads cannot skip or loosen any check.
- **The file's own trigger is a sentence sitting, and its model of a sitting is narrow.**
  - `:173-174`: "The day one of these reaches a sentence sitting, it leaves this dict for `TABLE`."
  - `:330`: "His cites, one per sitting, each answering to its OWN §11 register row." `SITTINGS` holds only `A43-RAT 2026-08-15` and `A44-RAT 2026-08-16`.
  - `_CITE` (`:665`) admits only `L\d{2,3}|A4[34]-RAT \d{4}-\d{2}-\d{2}`.
  - Ruling 267 is a lock taken through the question tool, with no §11 register row. The instrument has no cite shape for it, so `TABLE` cannot hold these sentences honestly without the founder deciding what a lock is. That decision is PANEL-SITTING-1, docketed at `H/…/STATE-2026-10-11.md:1591`.
- **The ruling seated eight sentences, not the surface.**
  - Leaving the dict makes `Holds.tsx` a ruled surface. By reading `:147-148` and the tooth at `:1196` (`TheRuledSurfacesHaveNoOTHERSentences`), every rendered human string on the file must then be a `TABLE` fragment for that surface.
  - The surface's incumbent sentences (THE LAST MILE arc 1's) have had no sitting.
  - The preface names exactly that outcome as the thing to avoid (`:160-162`): "a guard demanding cites for sentences the founder has not sat on would be a red gate against his own queue".
  - I did not drive that red; this is by reading.
- **The dated reason keeps the hole the "exact size of the queue, in one place, with dates"** (`:165`). It names the eight sentences, says they are "unchecked by the teeth", and says "an exemption is not a cite". It neither claims coverage nor hides the gap.
- **The cost of the honest state:** the eight seated sentences are pinned by nothing in this checker. See A1.

## 3. Ruling 123
- **Nothing bound is in the delta.**
  - `git diff --name-only a947eb415..fcbbc7b9f` lists four files.
  - Their intersection with the 14 bound files plus `tools/stranger_sources.json` (15 paths) is `[]`.
  - Their intersection with `tools/session.py`'s `SEALED` list (12 paths, read by AST from the export) is `[]`.
- **The instrument still passes.**
  - `shasum -a 256` of journey 1 at the tip gives `c3284e34e4405d06e98701c2e05bb7c777dca72264ff696a9fa5b25bf2e25105`.
  - `check_source` over the tip export gives `PASS: 14 files, required_ids 6 reviewed_base ac26388c`, rc=0.
- **Condition 1 is now on record.** The register's round-3 note (`:899`) cites door 5079 r2: "**I sign journey 1's bytes at `c3284e34…` on this base**" (`DOOR-EM1-a-r2-5079.md:103`). That line reads as quoted.
- **The note's citations of my round-2 report check:** `DOOR-EM1-b-r2-5077.md:124-125` is `## RULING 123` / `**NO.** …`, and `:154` is `SAFE`.

## 4. Runs at the tip, one per call
| run | load (1-, 5-, 15-minute) | result |
|---|---|---|
| `test_console_panel_sentences` (`-v`) | not read (runs under 10 s) | `Ran 16 tests in 0.108s` / `OK`, 16 `ok`, rc=0 |
| `test_stranger` | `5.30 6.36 10.87` at 19:16:24 | `Ran 34 tests in 4.795s` / `OK`, rc=0 |
| `test_console` | `7.54 6.79 10.97` at 19:16:34 | `Ran 54 tests in 18.593s` / `OK`, rc=0 |
| `npm --prefix <export>/web test` | `8.98 7.18 11.01` at 19:16:58 | `Test Files  11 passed (11)` / `Tests  373 passed (373)`, rc=0; H-1 and H-2 `✓` |
| person-data guard, 94 added lines and the 3 touched code files whole | — | `[]` for each |

- **How the Python modules ran:** `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5077 PYTHONPATH=<export> python3 -P -m unittest …`.
- **No load wait was needed:** every 1-minute load read under 10.
- **The web run** used a copy of W's `web/node_modules`, made inside my export. W's lock file and the export's have the same sha256 (`b30a76703eeea7bf`). Vitest's cache was written only into that copy.

## Close
- **W:** HEAD `fcbbc7b9f7a024148be0b2a526238a2f104f1a4e`, porcelain `!! web/node_modules/` only, unchanged.
- **Docker:** containers named 5077: `0`. Volumes: `0`.
- **Deleted:** the export, including its node_modules copy, and the tar.

## RULING 123
**NO.** This delta binds no bytes and touches no part of the instrument. No bound file and no sealed file is in it, journey 1 still hashes to the bound `c3284e34…`, `check_source` passes, and `test_stranger` gives 34 OK.

## BLOCKING
**None.**

## Advisory
- **A1. The eight seated sentences are now guarded by less than before.**
  - With the mark off, a later edit to a seated sentence reds only if it touches W-1's or W-7's whole-text pin, or W-2's fragment. Door 5078 r2's A3 (only two of the eight pinned whole) still stands.
  - The checker's exemption leaves them "unchecked by the teeth", as its own reason now says.
  - Cure, pending PANEL-SITTING-1: whole-text vitest pins for the other six.
- **A2. Two cited rulings files are not on the branch or on `main`.**
  - The new reason string and the round-3 and round-4 notes cite `exchange/RULINGS_2026-10-13.md:27`. `git cat-file -e` gives rc=128 at both `a2eed0dfb` and `fcbbc7b9f`.
  - The notes' basis, ruling 235, is in `exchange/RULINGS_2026-10-11.md`, which is also absent at both.
  - Without them, a clone reads a checker reason that points at nothing. This is the rule-38 concern of door 4801's A8: the landing, or a records landing before it, must carry them.
- **A3. Ruling 241 and the register's round-3 note at `:867`.**
  - That line carries ruling 267's selected option in full and verbatim. Its last clause concerns other units' frames and is not this landing's basis.
  - Under ruling 241 that span should be withheld and cited by reference, keeping only the operative clause about seating the eight and taking off the mark.
  - The checker's own reason string complies: it cites by number and path only. Judging the register line is for the records door or the hand.
- **A4. Carried forward:** none of the four commits carries a `Landing-Basis` trailer (the maker says so). The landing must supply it.

## Could not verify
- **Rendered frames:** door 5078's. I confirmed only, from the comment-stripped diff, that no JSX node other than the mark changed.
- **The tooth's red if `Holds.tsx` left the dict:** by reading only. Not driven.
- **CI:** not run. Every figure here is local.
- **The rulings' wider context:** I read the rulings files and the state-note docket line in H read-only, and nothing beyond the cited lines and their immediate context.

SAFE
