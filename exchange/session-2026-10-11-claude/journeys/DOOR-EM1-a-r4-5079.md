*Saved verbatim by the orchestrating hand from door 5079's round-4 SubagentHandback message (DOOR-EM1-a round 4, the ordinary door over EM-1's `fcbbc7b9f..dc0adf8ee`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:45 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5079, round 4: the ordinary door over EM-1's `fcbbc7b9f..dc0adf8ee` on `claude/em1-recut-5072`

## Opening, measured
- **Who I am.** Door 5079, worker 5079. Report-only. I built none of this delta. I spawned no agents. No fetch, no `gh`, nothing written in H or W. Every write is under `<S>/5079/r4/`.
- **Clock** (`date`, IST): started Tue Oct 13 21:20:15; closed 21:43:23.
- **State at start:**
  - W HEAD `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2`; porcelain `!! web/node_modules/` only.
  - Five commits: `58f6ba137`, `781d63be7`, `fb897e66d`, `3ebaf99fc`, `dc0adf8ee`.
  - `diff --numstat`: register 40/1, `test_console_panel_sentences.py` 4/1, `Holds.test.tsx` 58/2, `Holds.tsx` 4/2.
  - Containers named 5079: 0. No r4 residue (only my own r3 directory).
- **Read whole:**
  - the maker's round-5 report;
  - my round-3 report (A1–A4 at `:128-143`);
  - doors 5077's and 5078's round-3 A1 (`DOOR-EM1-b-r3-5077.md:100-103`, `DOOR-EM1-c-r3-5078.md:129-134`).
- **Under ruling 241 I quote no ruling here.** I cite each by path and line.
- **The export.**
  - `git archive dc0adf8ee` excluding the walls. Walled names in the listing: 0.
  - Made a scratch repo. Its `ls-tree -r` is `cmp`-equal to the tip's minus the walls (1,768 entries).
  - `npm ci` exit 0.

## 1. Each cure against its advisory's words
- **My A3 (two superseded comments): cured.**
  - `Holds.tsx:436-439`: the ruling-147 sentence is wrapped in `~~…~~`, followed by a dated "(struck 2026-10-13, door 5079's A3: …)".
  - `Holds.test.tsx:591-594`: H-2's round-2 comment is wrapped the same way, with its dated line.
  - The ⚑/⌁ lines are 24 before and 24 after, `cmp` exit 0. No `+` or `-` line carries a marker.
- **My A2 (the register's ruling-267 quote): cured at line 867.** See item 3.
- **My A1, second half (PANEL-SITTING-1 named by no tracked file): cured by citation, with one condition left open.**
  - The reason string now cites `exchange/session-2026-10-11-claude/STATE-2026-10-11.md`, "which land with the session's records".
  - Syntax-tree check against `fcbbc7b9f`: same six keys; only `Holds.tsx` changed; the rest of the module is equal; the old tail is kept; the change is a pure insertion after "a question for him".
  - **The open condition** (A2 below): main's copy of that file at the local `origin/main` ref (`659efeedd`, the hand's last fetch) has 427 lines and does not contain the id. H's copy names it at `:1591` and `:1632`.
- **My A1, first half (rule 36 and #328): not the maker's to cure, and unchanged.** `RULINGS_2026-10-13.md` is in neither the branch nor the local `origin/main` ref. The landing base must carry it.
- **Doors 5077's and 5078's A1 (whole-text pins for the six unpinned sentences): cured, and for all eight.** `SEATED` pins W-1 to W-8. S-1, S-2 and S-3 each assert exact element text. H-1 and H-2 are unchanged (item 2).

## 2. The eight pinned strings
- **Against door 5078's captures.** My `seated.cjs` evaluates the `SEATED` literal from the tip's `Holds.test.tsx` and compares each string byte for byte with `<S>/5078/r3/sentences/W-n.txt`, read only:
  - W-1 251/251, W-2 151/151, W-3 93/93, W-4 27/27, W-5 52/52, W-6 36/36, W-7 138/138, W-8 76/76 bytes;
  - `all equal true`.
- **Against the rendered sentences, independently of S-1 to S-3's selectors.** I appended a scratch test to a copy of `Holds.test.tsx` in my export only. It rendered the three states and read each capture file from disk. Then I restored the file (`diff --quiet HEAD` exit 0, porcelain 0). The result:
  - `DOOR5079-FOUND {"W1":true,"W2":true,"W3":true,"W4":true,"W5":true,"W6":true,"W7":true,"W8":true,"W1_absent_at_contact_attempted":true,"W2_absent_at_engaged":true,"mark_absent_everywhere":true}`;
  - `Tests 37 passed (37)`.
- **Red on my own one-word drift.** I changed W-2's "confirms" to "verifies" in the export's `Holds.tsx` (a different word and state from the maker's W-6 drift).
  - `× … S-2 at CONTACT_ATTEMPTED: W-2 whole as rendered`;
  - `AssertionError: expected 'A named human recorded an attempt to …' to be 'A named human recorded an attempt to …' // Object.is equality` at `Holds.test.tsx:649:8`;
  - `Tests 1 failed | 35 passed (36)`. Only S-2 went red.
- **Green after the restore** (`git checkout`, `diff --quiet` exit 0): `Tests 36 passed (36)`.
- The maker's `:640:52` is at `58f6ba137`. At the tip that assertion sits at `:641`, as their note says.

## 3. The register
- **Line 867, before** (`git show fcbbc7b9f:… | sed -n 867p`): three quoted spans, all verbatim from `RULINGS_2026-10-13.md:27`:
  - the selected label with the hand's tag;
  - the option's whole text, including its third clause;
  - the hand's annotation.
- **Line 867, after:** exactly one quoted span, the operative clause (94 characters, verbatim, the option text's first two clauses), and nothing else of his. My check returned `after quotes exactly it: True`, with no tag, no label and no third clause. The rest is cited by reference to `:27` under ruling 241.
- **The edit is one line, in place.** `diff -U0 fcbbc7b9f 3ebaf99fc -- exchange/CHECKER_CHANGES.md` shows `@@ -867 +867 @@`, +1/−1. The round-5 note is append-only: `@@ -915,0 +916,39 @@`, +39/−0.
- **The round-5 note checked against the bytes:**
  - Its cited verdict lines are right: `DOOR-EM1-a-r3-5079.md:151` SAFE, `-b-r3-5077.md:120` SAFE (`:94` NO), `-c-r3-5078.md:166` SAFE.
  - The correction of `3ebaf99fc`'s message is accurate: that message says rulings 241 and 235 and the hand's word direct the edit; the note corrects it to 241 and his word.
  - **The in-place-edit disclosure (`:922`) is true but incomplete** (A1). The earlier wording is not only in history at `4464fef93`. It is line 867 of the remote branch's current tip. The local `origin/claude/em1-recut-5072` reads `fcbbc7b9f`, `4464fef93` is its ancestor (exit 0), and `git show origin/claude/em1-recut-5072:exchange/CHECKER_CHANGES.md | sed -n 867p` still contains the third clause.
  - **The commit-message disclosure (`:923`) is inaccurate on one commit** (A1). `4464fef93`'s message carries no span of ruling 267: I searched across line breaks for the label, the tag, the operative clause and the third clause, and found nothing. Only `21754d229`'s message carries the label with the tag and the operative clause (its lines 4–5). The note and the maker's report name both commits.
- **My own search for his words** (`hiswords.py`, `<S>/5079/r4/hiswords.out`). I searched the register from 32a (`:729`) to the end, `Holds.tsx` and the reason string. A span counts if it is a quoted span of 12 or more characters found verbatim in any rulings or presumed-rulings file (branch or H), or an 8-word run found in one.
  - **Ruling 267:** only its operative clause, at `:867` and `:921`.
  - **The three spans the maker kept, each an operative clause, so I accept them:**
    - ruling 235's selected label (`RULINGS_2026-10-11.md:5`, verbatim), at `:727` and `:926`. It is the authority under which these entries are written in the landing branch.
    - ruling 123's second-door charge (`RULINGS_2026-09-30.md`), in 32b. It is the condition the re-binding rests on.
    - the mark's own words, `DRAFT, not locked` and `DRAFT — not seated`, in `Holds.tsx`'s comments. They are the object ruling 267 acts on.
  - **The other matches are not his:**
    - "nothing sends" (door 4695's) and "the same day" (the file's own), as the maker says;
    - door 4704's ceiling sentence and door 4695's A4 sentence, which `PRESUMED_RULINGS.md` also carries;
    - identifiers (`manual_required`, `redirect.contact_attempted`, `triage/release.py`).
  - The reason string has 0 hits.

## 4. Runs at the tip, one per call
I read the 1-minute load before every module over 10 s.
- **At 21:28 the load read 10.14 before `test_suite_integrity`.** The hand's `land.sh` gate had started at about 21:27:54. I waited in bounded one-minute steps, reading each time:
  - `21:29 18.51`, `21:30 32.73`, then 22.44, 21.97, 17.93, 17.50, 19.37, 18.00, 18.28, 16.97, 14.41, 12.18;
  - `21:41:50 8.91`, below 10.
- I ran the last two modules after that, while the gate was still running at load 7.7 and 7.4. During the wait I ran only `archmap` and the person-data guard, each under 2 s.

| run | load before | result |
|---|---|---|
| `npm --prefix web test` | 4.08 | exit 0, `Test Files 11 passed (11)`, `Tests 376 passed (376)`, 30.06 s |
| `npx --prefix web tsc --noEmit -p web` | — | exit 0, no output |
| `test_console_panel_sentences` | 5.40 | `Ran 16 tests in 0.098s` OK |
| `test_console` | 5.04 | `Ran 54 tests in 16.713s` OK |
| `test_console_lexicon -v` | 6.15 | `Ran 17 tests in 0.407s` OK, 17 lines `... ok` |
| `test_overlay_release` | 5.57 | `Ran 16 tests in 52.749s` OK |
| `test_journey_1_member_reports` | 4.65 | `Ran 1 test in 25.487s` OK |
| `test_suite_integrity` | 7.72 | `Ran 6 tests in 38.842s` OK |
| `test_fictional_register` | 7.38 | `Ran 13 tests in 17.699s` OK |
| `tools/archmap.py --check` | — | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| person-data guard over the delta | — | `files 4 added lines 106 non_fictional_pii hits [] … joined []` |

Every Python run started from a clean export (`dirty-before 0`).

## 5. Close
- **W:** HEAD `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2`; porcelain `!! web/node_modules/` only. Unchanged.
- **Docker:** containers named 5079 `0`; volumes `0`.
- **Deleted:** the export (`r4/tip`) and its tarball.
- **What remains in `<S>/5079/r4/`:** logs, the tree and flag lists, the line-867 files, the scripts, `delta.diff`, and the pristine copy of the test file.
- **Outside my folders:** I read door 5078's capture files and nothing else.

## BLOCKING
**None.**

## Advisory
- **A1. The round-5 note's disclosure of the earlier wording is inaccurate on one commit and incomplete on the remote.**
  - `:923` (and the maker's report) say the messages of `21754d229` and `4464fef93` quote the option's label with the tag. Only `21754d229`'s does. `4464fef93`'s carries no span of ruling 267. This overstates, in the direction of disclosing more.
  - `:922` places the earlier form "in the branch's history at `4464fef93`" on the remote. It is also the current line 867 of the remote branch's tip `fcbbc7b9f` (local ref), so a reader of that branch today reads the old line, not just its history.
  - The exposure is the hand's, docketed for the founder. These are wording corrections for a later dated line.
- **A2. PANEL-SITTING-1's citation resolves only after a records landing.**
  - The cited `STATE-2026-10-11.md` is on main (local `origin/main` `659efeedd`) in a 427-line version without the id. H's copy names it at `:1591` and `:1632`.
  - The reason string's "which land with the session's records" is true only if that records landing comes before EM-1 or with it.
  - Rule 36 (my round-3 A1, first half) is unchanged: `RULINGS_2026-10-13.md` is absent at the branch base and at the local `origin/main` ref, so EM-1 lands only on a base carrying #328.
- **A3. My round-3 A4 stands.** "Seated eight of this surface's sentences" will need dating when TERM-1's three seated lines land on this panel.

## Could not verify
- The actual remote state: #328's merge, or whether `origin/claude/em1-recut-5072` still reads `fcbbc7b9f`. I read local refs only, as last fetched by the hand.
- Ruling 147's design judgment (door 5078's) and ruling 64(b) and 123 (door 5077's).
- That door 5078's capture files are themselves faithful renders. I compared against them as given; my independent render check agrees with them at this tip.
- CI timings: all local, on Python 3.14.3. The last two modules ran while the hand's gate was still running, at a 1-minute load of 7.7 and 7.4.

SAFE
