*Saved verbatim from the report of maker 6596 on LANDING-FOLLOWUP-1; nothing below this line is added or removed.*

#6596 — maker: the landing engine's follow-up, round 2 (engine-followup)

Status: COMPLETE for every item this brief gives (A6, D, R1-R8, the register entry and V). Should (f) stays not done, as the brief directs (section F). Each item has a witness. Each witness is red at b4dd29bd6 or under a sabotage, and green at the head.

Times are from the system clock (UTC). Start: 2026-10-28T23:08:04Z (W/6596/STARTED). Mandatory stop: 2026-10-29T00:38:04Z. The last item (R8) was committed at 23:37:36Z, before the 60-minute mark (00:08:04Z). FINAL.md was written at about 23:50Z.

Round 1 is maker 6593's claim in W/6593/FINAL.md. This report cites that file's evidence and does not re-tell it.

## Preflight (each command on its own; the result line verbatim)

- `shasum -a 256 W/6596/BRIEF.md` → `7ad438c517a6d3c43419a6e05cead7170f5de467301b404a66f3885734e8bb81`, which matches.
- `git -C <H> ls-remote origin refs/heads/main` → `964299d78c11338a511fc40f236834f342b7ef0b	refs/heads/main`. Main has not moved.
- `git -C <H> rev-parse refs/heads/claude/engine-followup-6593` → `b4dd29bd61975cfb1271e1092b6c695588a4741a`.
- `git -C <H> merge-base 964299d78c11338a511fc40f236834f342b7ef0b b4dd29bd61975cfb1271e1092b6c695588a4741a` → `964299d78c11338a511fc40f236834f342b7ef0b`.
- `git -C libration-worktrees/engine-followup-6593 status --porcelain` → no output (exit 0).
- `ps -axo pid,args= | grep -E 'engine-followup-6593' | grep -v grep` → no rows (exit 1).
- `git -C <H> rev-parse --verify --quiet refs/heads/claude/engine-followup-6596` → no output, `exit=1`.
- `shasum -a 256 W/6509/scripts/r241_6509.py` → `cf5c550abe2d8ae7c71cb66b40abeaf2eeb7c6cc1ab4e4f6592a0aa1c5cb60c3`, which matches.
- `git -C <H> worktree add -b claude/engine-followup-6596 libration-worktrees/engine-followup-6596 b4dd29bd6…` → `HEAD is now at b4dd29bd6 landing engine test: re-word one comment of the corpus screen in the module's own words`.
- GATE-ACTIVE was absent at every check (23:13Z, 23:39Z, 23:43Z, 23:46Z). The oracle check (`ps -axo args= | awk … | wc -l`) printed `0` each time. The test-agent count printed `1` at 23:39Z, which is under the ceiling of 12. There was no wait.

## Branch, head and commits

- Branch: `claude/engine-followup-6596`, worktree `libration-worktrees/engine-followup-6596`. Built on 6593's tip `b4dd29bd61975cfb1271e1092b6c695588a4741a`. The unit's base is `964299d78c11338a511fc40f236834f342b7ef0b`.
- Head: `a3a81404f11ceed7da4e1c6f7b91e3df4800ed75`.
- Not pushed. The brief says "No push", which narrows the standing instruction to push. No PR was opened, nothing was landed, and 6593's branch and worktree were not touched.
- Revert, while the branch is local only: `git -C <H> worktree remove libration-worktrees/engine-followup-6596`, then `git -C <H> branch -D claude/engine-followup-6596`. After it lands, it is undone by a reviewed reversal PR, as its register entry says.

This round's commits, oldest first, on top of 6593's five (`a0bd895b7`, `50f00b191`, `f645c1b52`, `074d1e77a`, `b4dd29bd6`):

| # | commit | files | item |
|---|---|---|---|
| 1 | `f23a7eaae5689db14b46e0ca60e3f71527d5cdca` | packages/spine/tests/test_landing_engine.py | A6 |
| 2 | `aef43c0addcf134fb2008062dd97a7451bd97743` | test_landing_engine.py, tools/landing/CATALOGUE_MAP.md | D |
| 3 | `365252ef6ba3a33ea6b3e7fd067e045607df53d5` | tools/landing/texts.py, test_landing_engine.py | R1 (and R5, which the same change resolves) |
| 4 | `290d0adccba83a52ccf76501123c233e9a2f821f` | texts.py, carry.py, CATALOGUE_MAP.md, test_landing_engine.py | R2 |
| 5 | `b82985c91deade00cbca9168a5e0ec78b12a7f18` | __init__.py, carry.py, checks.py, manifest.py, texts.py | R3 |
| 6 | `3f29eb13d217fc1b7b395b9ffd760fdfbe42b138` | texts.py, test_landing_engine.py | R4 |
| 7 | `9d7f6bd930c35b9168dc5382a6487b7a490f863c` | texts.py, carry.py, test_landing_engine.py | R6 |
| 8 | `7eaf5dd96e0a33a70a368c18d21a0f71143d7eaa` | test_landing_engine.py | R7 |
| 9 | `f36aa1357e273c22eb0cd242309f25fb817fc530` | tools/landing/gate.py, test_landing_engine.py | R8 |
| 10 | `ada0280a85b7e23ead10f351c11bbe399c2cd416` | exchange/CHECKER_CHANGES.md | the register entry |
| 11 | `a3a81404f11ceed7da4e1c6f7b91e3df4800ed75` | test_landing_engine.py | a cure found by V.7's branch screen (section V.7) |

Files at the head. `+/−` comes from `git diff --numstat 964299d78 HEAD`, with this round's own `b4dd29bd6..HEAD` in brackets. Lines are by `wc -l`; sha256 is `shasum -a 256`, 16 hex.

| path | +/− over base [this round] | lines | sha256 (16) |
|---|---|---|---|
| exchange/CHECKER_CHANGES.md | +18 −0 [+9 −4] | 2256 | `9af15e679238f4c6` |
| packages/spine/tests/test_landing_engine.py | +545 −43 [+270 −16] | 2361 | `d80fcc14c1c6cfa2` |
| tools/landing/CATALOGUE_MAP.md | +21 −21 [+16 −16] | 279 | `3a8441dde4160914` |
| tools/landing/__init__.py | +9 −6 [+9 −6] | 196 | `ce4b2247497f1b52` |
| tools/landing/carry.py | +26 −18 [+11 −6] | 379 | `489489a6cdf0c560` |
| tools/landing/checks.py | +2 −2 [+2 −2] | 410 | `0820229bbb35cde4` |
| tools/landing/gate.py | +9 −6 [+9 −6] | 187 | `2414ad0b4cdf4638` |
| tools/landing/manifest.py | +1 −1 [+1 −1] | 266 | `e73dbcbd6d468f24` |
| tools/landing/texts.py | +104 −64 [+29 −13] | 676 | `c7695eaaffa8113d` |

## A6. The corpus witness classes every generated citation as a citation

**Change.**
- `_CITATION` is new, at test_landing_engine.py:424-428. `_excused` uses it at :442. The class is the whole whitespace-bounded span `(rulings? )?N(x)? (path.md:line)` with its trailing punctuation, the same pattern as W/6509/scripts/r241_6509.py:110, and no wider.
- Its comment cites ruling 241 by its line on main (exchange/RULINGS_2026-10-11.md:29) and says what the class is in the engine's own words. It names no W path, no campaign record and no rule of root's.
- The comment above `_STRIP` (:421-422) no longer names a W path.
- `every_text` (:400-417) renders two more forms through `texts.generate`:
  - `cite-64`: a founder basis citing ruling 64 at exchange/RULINGS_2026-09-24.md:78, which is ruling 64's heading line on main. exchange/PRESUMED_RULINGS.md also cites ruling 64 as a number with its parenthesised path, so the citation's run exists. The basis is landed under an invented delegation with its own `under_cites`.
  - `unattended`: the unattended basis, with checker moves.
- The renders went from 89 (6593) to 103.

**The citation forms the landing texts generate**, found by grep in tools/landing/*.py at the head. Each is rendered by `every_text`:
- the law list's rows: `- ruling N, <what> (file:line);` for a manifest cite (texts.py:443) and `- ruling N, <gloss> (file:line);` for the engine's own (:447); and `- rule 36, … (exchange/STANDING_AUTHORITY.md:143);` and `- rule 38, … (…:158).` (:448-449);
- the basis: `ruling N (path:line): <statement>` (texts.py:303), rendered with ruling 300 by the standard fixture and with ruling 64 by `cite-64`;
- ruling 13's conditions: `meeting ruling 13 (file:line)` (texts.py:292, :298);
- the records basis: `ruling 279 (file:line):` (texts.py:292);
- `landed under <under> (<under_cites>; <file> on main at sha256 …)` (texts.py:307), rendered by `cite-64`;
- the unattended basis `unattended · <gloss> · meeting ruling 13 (…)` (texts.py:302), rendered by `unattended`;
- a decision: `(ruling N, path:line)` (texts.py:410);
- the records message: `(ruling 279, file:line)` (texts.py:662), `Under ruling 290 (file:line),` (:666), `rule 38 (exchange/STANDING_AUTHORITY.md:158)` (:663) and the head's `(rulings 279 290; rule 38)` (:661);
- the code message's head, `(rulings <unit's rulings>)` (texts.py:469);
- bare `(ruling N)` and `ruling N's …` forms: texts.py:63 (286), :79 (123), :239 and :577 (279), :644 (records entry head); carry.py:99 (287), :210 (278), :215 (279), :247 (287), :365 and :378 (290); merge.py:74 (286, the landing note).

The gate's operator lines (gate.py:47, :181, :183) are printed by `gate`. They are not landing texts, so `every_text` does not render them.

**Witnesses.**
- Sabotage (the class removed from `_excused`, which is b4dd29bd6's form of that line), run at the final head:
  - `FAIL: test_every_generated_text_copies_no_ruling_in_its_own_words`, with `AssertionError: Lists differ: [('cite-64/land-msg.txt', 46, 35), ('cite-64/log-entry.txt', 6, 35)] != []` (text name, line and length only);
  - `FAILED (failures=1)`;
  - restored: `restored: d80fcc14c1c6cfa2 committed: d80fcc14c1c6cfa2 porcelain: []`, then `Ran 1 test in 3.670s / OK` (W/6596/evidence/sabotage-A6-final-corpus.txt).
  - The same sabotage at f23a7eaae gave the same two rows and `FAILED (failures=2)` together with the control (W/6596/evidence/sabotage-A6-class.txt).
- The control, `test_the_citation_class_passes_a_cited_ruling_and_no_sentence_around_one`:
  - it passes a number with its path, with and without "ruling";
  - it refuses three spans of invented words that only begin with "ruling 7" or only end in a parenthesised path;
  - under the same sabotage it is `FAIL`, `FAILED (failures=1)`; restored, `OK` (sabotage-A6-final-control.txt).
- At b4dd29bd6, with the new renders: b4dd29bd6's `_excused` is exactly the sabotaged line, so the red above is that red. At b4dd29bd6, with its own renders, the corpus test was green while no rendered text held the two-token form, so the class had nothing to exercise.

## D. The 14 thin rows of CATALOGUE_MAP.md

**Tests.** Each subTest asserts the one REFUSE line of its own row's check: `refuses` asserts exit 1, exactly one REFUSE line, and the fragment.

| row | check (file, condition) | test (subTest) | tamper, just before the check | sabotage (that check `if False:`), then restore |
|---|---|---|---|---|
| H10 | merged.py, `if q in off_tip:` | `test_the_merged_state_compares_each_refuse_a_tamper_just_before_them` (H10) | `packages/spine/unit.py` edited on disk only | `FAIL … (row='H10')`, `FAILED (failures=1)`; `restored: 6766904f51b82965 committed: 6766904f51b82965 porcelain: []`; `Ran 1 test in 5.958s / OK` |
| H11 | merged.py, `if i != tb.get(q):` | same (H11) | the same file edited and staged | `FAIL … (row='H11')`, `FAILED (failures=1)`; same digests, porcelain empty; `Ran 1 test in 7.140s / OK` |
| H18 | merged.py, `if git(w, "diff", "--name-only").strip():` | same (H18) | a main-side file (`packages/spine/other.py`) edited on disk | one sabotage for H18 and I12: `FAIL … (row='H18')` and `FAIL … (row='I12')`, `FAILED (failures=2)`; same digests, porcelain empty; `Ran 1 test in 6.068s / OK` |
| I12 | the same check | same (I12) | a carried record edited on disk after staging | as H18 |
| H21 | merge.py, `if any(res.split("\n").count(h) != 1 for h in heads):` | `test_a_register_heading_the_tip_adds_twice_refuses` | a tip, made in a side clone and fetched, whose register addition carries its heading twice | `FAIL`, `FAILED (failures=1)`; `restored: d773efa221a96d36 committed: d773efa221a96d36 porcelain: []`; `Ran 1 test in 2.192s / OK` |
| H24 | merged.py, `if rx is ALWAYS and len(vals) != 1:` | `test_the_migration_anchors_each_refuse_a_tamper_just_before_them` (H24) | a second ALWAYS anchor assertion in the merged test_migrations.py, at the `merged.migrations` seam | `FAIL … (row='H24')`, `FAILED (failures=1)`; merged.py digests equal, porcelain empty; `Ran 1 test in 4.128s / OK` |
| H27 | merged.py, the `ALLOWED_WEAKENINGS.get(version, [])` condition | same (H27) | L6 rewritten to index without its default; the unit's 0003 has no key | `FAIL … (row='H27')`, `FAILED (failures=1)`; same; `Ran 1 test in 3.472s / OK` |
| T14 | __main__.py, `if p.returncode:` in `basis_reads` | `test_the_basis_reading_refuses_a_message_tampered_just_before_it` (T14) | the generated message's basis key broken | `FAIL … (row='T14')`, `FAILED (failures=1)`; `restored: eb76aabe1dfc5aa4 committed: eb76aabe1dfc5aa4 porcelain: []`; `Ran 1 test in 5.761s / OK` |
| T15 | __main__.py, `if not p.stdout.strip().startswith(opening):` | same (T15) | the message's basis date moved | `FAIL … (row='T15')`, `FAILED (failures=1)`; same; `Ran 1 test in 5.352s / OK` |
| W2 | write.py, the insertion-only condition | `test_the_write_checks_each_refuse_a_tamper_of_the_clone_just_before_the_write` (W2) | the wrapped banner holding the Now anchor (`write.wrap_banner`'s output plus the anchor) | `FAIL … (row='W2')`, `FAILED (failures=1)`; `restored: 1064afb04c8790c0 committed: 1064afb04c8790c0 porcelain: []`; `Ran 1 test in 9.683s / OK` |
| W3 | write.py, `entry_fits`'s six-lines-after-a-blank condition | same (W3) | the log's last newline removed | `FAIL … (row='W3')`, `FAILED (failures=1)`; same; `Ran 1 test in 9.961s / OK` |
| W5 | write.py, `if dels:` | same (W5) | a log line edited | one sabotage for W5 and W6: `FAIL … (row='W5')` and `FAIL … (row='W6')`, `FAILED (failures=2)`; same; `Ran 1 test in 9.592s / OK` |
| W6 | the same check | same (W6) | a fix_plan.md line removed | as W5 |
| W7 | write.py, `if got != want:` | same (W7) | an untracked file left in the clone | `FAIL … (row='W7')`, `FAILED (failures=1)`; same; `Ran 1 test in 10.628s / OK` |

**Notes on the sabotage runs.**
- Evidence: W/6596/evidence/sabotage-<row>.txt. The I12 and W6 files are copies of the H18 and W5 runs, because each pair shares one check.
- The sabotages ran at aef43c0ad. merged.py, merge.py, __main__.py and write.py are byte-equal at the head (the same four digests).
- Under most of the sabotages the whole dry passed (`0 != 1` on the exit code). So no later check of the module refuses these tampers either.
- As 6593 did, only the named test was run under each sabotage, not the whole module.

No row was left at `—`: a tamper reaches every one of the 14.

**Recount** (W/6596/scripts/mapcount_6596.py, a copy of 6593's):
- On b4dd29bd6's map: `rows 148 | dropped 1 · generated away 31 · implemented 116` and `implemented 116: witnessed 77, none 39`. This reproduces 6593's figures.
- On the head's map: `implemented 116: witnessed 91, none 25` and `none: A1 B5 D7 H1 H7 H12 H13 H16 H20 H22 H23 H26 H32 I1 I2 I3 I4 I8 J1 J2 J5 J6 T5 T9 T12`.
- The count paragraph (CATALOGUE_MAP.md:11) now states 91 and 25 and names the six E2E-only rows among the 25. Its follow-up sentence names what this round added.
- 6593's sentence on T14 and T15 being reached only by every dry run is gone, because both now have tampers.

## R1 and R5. A decision's id must be an advisory id

**Change.**
- `texts.ADVISORY_ID = re.compile(r"[AR][1-9][0-9]?")` (texts.py:346), with its comment at :343-345.
- The first statement of the loop in `texts.advisories` (texts.py:367-370) refuses any decision whose id parts do not all fully match. This happens before any route reads a report. The refusal does not print the id.
- The docstring at :359-360 says so.

**Why this pattern.** These are every decision id the manifests hold, read with tomllib:

| manifest | decisions | ids |
|---|---|---|
| landing-engine.toml | 3 | A1, A15 |
| living-loop-clock.toml | 10 | A1 to A7 |
| staging-1.toml | 18 | A1 to A11, R6 (the CI door's) |
| K1's prep manifest (443460a06, read only) | 30 | A1 to A7 |

`[AR][1-9][0-9]?` is the narrowest shape that admits all of them: one of the two letters, then a number from 1 to 99 with no leading zero. No B id occurs in any of the four.

**R5's choice.** A B id on a decision refuses, rather than the head naming blocking rows apart. This keeps all four manifests passing, because none uses a B id. It also makes the existing head, which calls each row an advisory, true without a new text form.

**Witness.** `test_a_decision_id_that_is_not_an_advisory_id_refuses_on_every_route` runs 3 routes (held lane, held file, carried) × 3 ids (an id made of a held fixture report's bold-line words, `B1`, `A1 and B1`). Each must refuse, and the marker appears in no output. A held `A1` still renders.
- Red: with texts.py from b4dd29bd6 in place, nine subTests fail and the run ends `FAILED (failures=9)` (W/6596/evidence/red-R1-R5.txt); every one of those nine dry runs exited 0.
- At the head: `OK`.
- The probe W/6596/scripts/probe_r1_6596.py, on the held lane with the bold-words id:
  - at b4dd29bd6: `rc 0; the held report's bold-line words in land-msg.txt: 1 time(s); REFUSE lines: 0`, so the words of a held report were printed;
  - at the head: `rc 1; the held report's bold-line words in land-msg.txt: 0 time(s); REFUSE lines: 1` (probe-R1-*.txt).

## R2. A B heading in the CI door's form

**Change.**
- carry.py:85-87: the match is `\*\*B\d+(?: — [^*\n]+?)?\.` and then the bold run to its closing `**`. The bold run must begin with B and a number, either way.
- `texts.B_HEAD` (texts.py:139-141) names both forms. `NO_B` (:143), `door_count` (:184), `refusal_sentence` and its docstring (:193, :202, :204) and the message's door label (:483) use it.
- The CATALOGUE_MAP.md row at :257 names both forms.
- `git grep -c` for the old phrase "`**B<n>.` heading" in tools/landing: at b4dd29bd6, texts.py 6 and CATALOGUE_MAP.md 1; at the head, none.
- The module's assertions of those sentences assert the same elements in the new words: 5 literals and 1 split literal were re-worded, and none was removed.
- The CI door's form was checked by shape only, against two REC files: DOOR-CI-343-libration-door.md:102 and DOOR-CI-344-libration-door.md:70. In DOOR-CI-344 the bold run is 162 characters and holds a full stop. No span was printed.

**Witness.** `test_a_B_heading_in_the_CI_doors_form_is_quoted_with_its_ground`:
- the "CI form" subTest: at b4dd29bd6's carry.py and texts.py, `FAIL … (case='CI form')`, `FAILED (failures=1)`, because the report was retold without its ground (W/6596/evidence/red-R2.txt);
- the "no B number" subTest: the report is still retold, and it is green at both;
- at the head, both are green.
- Both real records renders are still READY and NEW 0 (V.6).

## R3. The wording group (comments and docstrings only)

- **6531's A2.**
  - tools/landing/__init__.py:5-7 and carry.py:1-3 now say that each records part stays under the hand's threshold unless it is one file over it alone, ruling 290's remainder, which `carry.size_line` lets through.
  - The RESERVE comment (carry.py:20-22) says that `size_line` refuses a part over the threshold unless it is one file alone, even over the CI door's cap.
  - Checked against the code: `size_line` (carry.py:358 onwards) has no cap test. A records part with more than one file over the threshold refuses, and one file over it returns the remainder line. `size_line` is unchanged.
  - `git grep -c` for "cap of the CI door", "under the CI door's cap" or "refuses over the cap" in tools/landing: before, __init__.py 1 and carry.py 2 (and landing-engine.toml 2, a landed manifest, out of scope); after, landing-engine.toml 2 only.
- **6534's A1 and 6546's A6.** __init__.py:21-26 now says what the map gives for each disposition. Checked against the map's own contract, CATALOGUE_MAP.md:5-7.
- **6571's A3.** The comments at checks.py:253 and :275, manifest.py:120 and texts.py:275 now cite ruling 241 (exchange/RULINGS_2026-10-11.md:29) and nothing else. `git grep -c "root's rule"` in tools/landing went from checks.py 2, manifest.py 1 and texts.py 1 to none. The line checks.py:253 said only "(root's rule)". It is the same class, so I re-worded it too.
- `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. ARCHITECTURE_MAP.md is untouched.

## R4. The hand's fields labelled as the hand's words

- **Parsers.** `git grep` over evals, tools and .github for either label, or for the checker-moves words: only the engine's own files (texts.py, carry.py, checks.py, manifest.py, the map and the landed manifests' field). No parser exists in evals/ or .github/.
- **Change.**
  - texts.py:471 now reads "What it does not do, in the hand's words:".
  - texts.py:591: the log entry's summary carries "The checker moves, in the hand's words: …" when the field is set, as the banner's "THE CHECKER MOVES." does.
  - The corpus renders now include checker moves (the `unattended` variant).
- **Witness.** `test_the_hands_fields_are_labelled_as_the_hands_words_in_the_message_and_the_entry`:
  - at b4dd29bd6's texts.py: `FAIL`, `FAILED (failures=1)` (W/6596/evidence/red-R4.txt);
  - the first assertion to fail is the message's label;
  - the entry label's absence at b4dd29bd6 is shown by that file's own line, which carried the checker moves with no label. Its own assertion was not reached at the base. I disclose this.
  - At the head: `OK`.

## R6. The held endings, and whose home tokens are whose

- **A2.** At b4dd29bd6 the asymmetry held. The doors count named a held REFUSED report with its ending and was silent on a held SAFE one.
  - I took the second option the brief offers: the text says plainly which endings it gives. texts.py:181-182 adds, wherever a door report is held: "a held door report's ending is given only where it is REFUSED, the one test made of its last line". The docstring at :167-171 says so.
  - Why not give every ending: a held report's last line is that door's own free text. It is a verdict word only by convention, and `record_facts` reads it only to compare it with REFUSED. Printing it would print a held report's words, which E8 forbids.
  - The held-refused test's two assertions now include the clause (the same elements, extended).
- **A4.** The rule line of the code-lane README (carry.py:244-252) now says that the engine wrote `<HOME>` as many times as the header line gives. It also says that every other `<HOME>`, in a file with no such header or beyond that number, is the report's own text. Checked against `carried_bytes` (carry.py:95), which gives the count in the header, and `redact` (carry.py:37).
- **Witness.** `test_a_held_safe_report_and_a_writers_home_token_are_said_plainly` (a held door report that ends SAFE):
  - at b4dd29bd6's texts.py and carry.py: `FAIL`, `FAILED (failures=1)`, on the A2 clause (red-R6.txt);
  - with only carry.py at b4dd29bd6: `FAIL`, `FAILED (failures=1)`, on the A4 sentence (red-R6-readme-only.txt);
  - at the head: `OK`.

## R7. The network witness and argv it cannot read

- **Change.** `test_every_network_read_the_engine_makes_is_named_in_its_manifest` now collects every `run` or `subprocess.run` call in tools/landing/*.py whose first argument is not a list literal. It fails unless `allow` names the call by file and enclosing function, with its reason.
  - The one entry is `("__init__.py", "run")`: the wrapper, whose `subprocess.run` argv is a list comprehension over each caller's argv.
  - An AST scan at the head found that call and no other.
  - An entry that no longer names a call also fails the test.
- **Witness.** The sabotage built the ls-remote read's argv (checks.py:54) in a variable:
  - `AssertionError: Lists differ: ['checks.py:54'] != []`, `FAILED (failures=1)`;
  - restored: `restored: 0820229bbb35cde4 committed: 0820229bbb35cde4 porcelain: []`, then `Ran 1 test in 1.245s / OK` (sabotage-R7.txt).

## R8. `gate.interpreter`

- **Change.**
  - gate.py:27-28: a leading run's basename that contains `python` or begins `pypy`. The leading-run file test (`k == 1 or os.path.isfile(run_)`) and every exclusion stay as they were.
  - The docstring (:21-25) says so and that seeing too much makes the gate wait.
  - The `ponytail:` comment (:36-39) now lists what it still misses (graalpy, pyston, the env-launcher instant, a container, `-m evals.run_evals`, a run from inside evals/) and its upgrade path.
  - The A33 guard is untouched.
- **Witness.** `test_another_gates_oracle_is_seen_by_its_python_executable` holds four more rows: `ipython3`, `bpython`, `micropython` and `cpython3` running evals/run_evals.py.
  - At b4dd29bd6's gate.py: 4 `FAIL` subTests (`holds='ipython3 …'`, `'bpython …'`, `'micropython …'`, `'cpython3 …'`), `FAILED (failures=4)` (red-R8.txt).
  - At the head: `OK`.
  - Every existing row of a shell, awk, pgrep, an editor or a non-existent whitespace path is still False at both.

## No change by design (one line each)

- 6578's A5: ruling 241's gloss lives in the landed manifest (landing-engine.toml's cite `what`), which is out of scope.
- 6557's A3, 6531's A3 and CI #345's A4: the landed register entry is append-only.
- 6557's A2 and 6585's A2: held reports never land.
- 6546's A1-A3, 6578's A2-A4, 6588's A3-A5, 6534's A3, A5 and A7, and 6531's A4: records-part, manifest or founder matters, or information only, not engine code.
- 6571's A2 and A4-A6, and 6585's A1 and A4: no new measurement, or the file is a landed manifest or a brief.

## F. carry.guard's hex-run phone matches: not done (routed)

Re-verified at the head:
- packages/spine/tests/test_fictional_register.py:99-100 imports `PHONE` and `ALLOWED_PHONE` from packages/spine/pii.py. Its `test_every_telephone_number_is_in_the_fictional_register` (:925) applies `_PHONE.findall` (:929) and `_ALLOWED_PHONE` (:930) to tracked files.
- `carry.guard` (carry.py:288) calls `pii.non_fictional_pii` (carry.py:299-302).
- `pii.non_fictional_pii` (pii.py:170) runs `PHONE.findall` (pii.py:179), with `PHONE` and `ALLOWED_PHONE` defined at pii.py:67 and :120.

carry.py is unchanged. Route: "a pii.PHONE cure, outside stream L".

Observed, not changed: carry.py:300 and :302 print the guard's hits inside the REFUSE line. That line is outside this brief's items. I name it only for the orchestrator.

## The register entry

- The unit's provisional entry is re-written and is still the file's last entry. Its heading is `## 39 (provisional, engine-followup) · 2026-10-29 — …`. The date is the IST date when it was written (`TZ=Asia/Kolkata date +%F` → `2026-10-29`). The number is left to the landing (ruling 286).
- It says what the engine's code now does differently over both rounds, and it names the 17 added tests and the two strengthened ones. It names no door, no verdict and no count of reports.
- `git diff 964299d78 HEAD -- exchange/CHECKER_CHANGES.md`: 18 added lines and 0 removed, in one hunk `@@ -2236,3 +2236,21 @@`, after main's last line (2238).
- The entry screened in file mode: `FAILING HITS: 0 | by class: {}`.
- universals.tsv (W/6596/evidence/universals.tsv): 6593's 29 rows plus 17 rows for this round, so 46 rows (27 RE-WORDED, 19 TRUE). Each new row gives its file:line, its whole population and its mark.

## V. Validation at the head

1. `git diff --name-only 964299d78 HEAD` lists the nine paths of the file table. `b4dd29bd6..HEAD` lists the same nine. Each is in scope. None is walled, a manifest, evals/, .github/, pii.py or a sealed path.
2. The module, `SPINE_TEST_WORKER=6596 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<worktree> python3 -P -m unittest packages.spine.tests.test_landing_engine`:
   - at the head a3a81404f:
     - macOS: `Python 3.14.3`, then `Ran 111 tests in 157.526s` / `OK` (W/6596/evidence/tests/head2-314.txt);
     - /opt/homebrew/bin/python3.12 directly: `Python 3.12.14`, then `Ran 111 tests in 135.981s` / `OK` (head2-312.txt);
     - Linux: 6551's container command (W/6551/scripts/runtests_6551.sh:30), my unit number and container `spine-scratch-pg-6596` swapped in, `--rm`, on image `spine-linux-5154` at tag u2404-py31215, as this host already held it: `Python 3.12.15`, then `Ran 111 tests in 365.976s` / `OK` (head2-linux.txt);
   - at ada0280a8, which differs from the head only by the 7 changed lines of two test methods:
     - `Python 3.14.3`, `Ran 111 tests in 139.676s` / `OK`;
     - `Python 3.12.14`, `Ran 111 tests in 139.373s` / `OK`;
     - `Python 3.12.15` (Linux), `Ran 111 tests in 367.869s` / `OK` (final-*.txt).
   - N = 111. By AST, the test class `LandingEngine` has 111 test methods at the head, 101 at b4dd29bd6 and 94 at the base. The 10 new methods are A6's control, D's five, and R1/R5's, R2's, R4's and R6's. R7 and R8 strengthened existing tests. `def test_` also occurs inside fixture strings, which the AST count leaves out.
3. The guard suites under 3.14, one at a time:
   - test_fictional_register: `Ran 13 tests in 13.366s` / `OK`;
   - test_pii: `Ran 18 tests in 19.450s` / `OK`. Its window overlapped the A6 final sabotage, so I re-ran it clean: `Ran 18 tests in 19.278s` / `OK`;
   - test_archmap: `Ran 13 tests in 5.753s` / `OK`;
   - test_suite_integrity: `Ran 6 tests in 45.957s` / `OK`;
   - test_capability_ledger: `Ran 3 tests in 0.710s` / `OK`;
   - `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap exit=0`.
   - These ran at a3a81404f.
4. Every witness above is red at b4dd29bd6 or under a sabotage, and green at the head. 6593's seven witnesses run inside the module runs above and are green.
5. **The fixture renders.**
   - `render_6596.py` wrote `rendered 103 texts into head/` (W/6596/evidence/rendered/head/). It ran at ada0280a8, whose tools/landing and `every_text` are byte-equal to the head's.
   - Each file was screened with the instrument: `files 103 totals {'PRIOR': 54}`. NEW is 0 in every file (W/6596/evidence/screens/head/, SUMMARY.tsv).
   - The grouped table is below.
6. **The real records renders.**
   - Two clones of main, each with exit 0 and HEAD `964299d78c11338a511fc40f236834f342b7ef0b`.
   - engine: `READY — records part 1 of 2 staged in <clone>; its diff, measured as the CI door measures it, is 539,095 bytes, against the hand's 550,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it.`
   - living-loop-clock: `READY — records part 1 of 1 staged in <clone>; its diff, measured as the CI door measures it, is 136,890 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it.`
   - Screens: rec-engine land-msg `FAILING HITS: 1 | by class: {'PRIOR': 1}` (line 28, length 29); its log-entry `FAILING HITS: 0 | by class: {}`; rec-llc land-msg `FAILING HITS: 1 | by class: {'PRIOR': 1}` (line 12, length 29); its log-entry `FAILING HITS: 0 | by class: {}`.
   - Both PRIOR rows sit on the Landing-Basis trailer's `founder <date>` prefix (checked by `startswith`: True, True).
   - Afterwards the clones had HEAD unmoved and 21 and 5 staged paths. Neither was committed from or pushed from. Both were deleted, and `ls libration-worktrees | grep -c efu-rec-` printed `0`.
   - The diffs moved from 6593's 538,641 and 136,476 bytes, because the README rule line and the doors count's words changed.
7. **Message and branch screens.**
   - The 11 commit messages, each screened in file mode (W/6596/commit-msgs/): each gave `FAILING HITS: 0 | by class: {} | T1 0 T2 0`.
   - The branch screen at ada0280a8 gave `FAILING HITS: 13 | by class: {'NEW': 3, 'PRIOR': 10}`. The 3 NEW rows were test_landing_engine.py:2344 and :2351, lengths 35, 34 and 35: A6's two tests wrote the cited line as one literal. Commit 11 builds those strings from a name.
   - The branch screen at the head (`r241_6509.py <H> claude/engine-followup-6596 --frm 964299d78…`): `FAILING HITS: 10 | by class: {'PRIOR': 10} | T1 0 T2 10 | messages 16`. NEW 0 and T1 0. The rows:
     - texts.py:596, :647, :662, :663, :664 and :665, of lengths 1 to 3, all QUOTED: quote marks pairing across string literals, as in 6593's six;
     - test_landing_engine.py:881 (length 32): the E2E test's assertion of the Landing-Basis's parsed prefix, 6593's :840;
     - test_landing_engine.py:1909 (lengths 32 and 33): the T15 subTest's two basis strings, the same parsed prefix (evals/check_landing.py:241);
     - CATALOGUE_MAP.md:205 (length 25): the T14 row's "where" cell, unchanged from main. It is screened only because the row's witness cell changed. The run lies at offsets 87-112 of the 286-character line, before the witness cell at 125.
8. **Fixtures and data.**
   - Fixtures use only the module's existing fictional values, plus invented words and marker tokens (QZBOLDWORDSQZ, QZGROUNDQZ). No new number or address was invented.
   - Every construct runs under 3.12 (the 3.12 runs are green).
   - Added lines of `git diff 964299d78 HEAD` holding a home-directory prefix or the account's name: `0`.
9. This report: see its last line.

**V.5's PRIOR rows, grouped** (W/6596/scripts/group_6596.py):

| text kind | line | length | class | kind | renders |
|---|---|---|---|---|---|
| README-doors | 9 | 24 | PRIOR | RUN | 1 |
| README-doors.md | 11 | 24 | PRIOR | RUN | 9 |
| README-doors.md | 13 | 24 | PRIOR | RUN | 1 |
| README-makers | 9 | 24 | PRIOR | RUN | 1 |
| README-makers.md | 11 | 24 | PRIOR | RUN | 10 |
| README-records-1-doors.md | 9 | 24 | PRIOR | RUN | 10 |
| README-records-1-makers.md | 9 | 24 | PRIOR | RUN | 10 |
| README-reviewers | 9 | 24 | PRIOR | RUN | 1 |
| land-msg.txt | 42 | 29 | PRIOR | RUN | 1 |
| land-msg.txt | 45 | 29 | PRIOR | RUN | 5 |
| land-msg.txt | 46 | 29 | PRIOR | RUN | 3 |
| message-remainder | 14 | 29 | PRIOR | RUN | 1 |
| message-under | 14 | 29 | PRIOR | RUN | 1 |

Why each kind of row stays:
- **README rows (length 24).** Each run spans two lines, the table's header line and its rule line (`rows_spanned` 2). Checked by offset, every one of these runs holds no letter or digit: it is markdown table syntax.
  - The row at README-doors.md line 13 is the `unattended` render, where the checker-moves paragraph moves the table down two lines.
  - No checker parses these spans. Leaving them in place is my judgment, as it was 6593's.
- **land-msg and records message rows (length 29).** They lie on the Landing-Basis trailer's key and `founder <date>` prefix, which evals/check_landing.py:241 (BASIS_FORMS) parses and read_basis reads by its key.

## Not done, with reasons

- Should (f): routed as "a pii.PHONE cure, outside stream L" (section F).
- Nothing else the brief gives is undone.

## The re-dry note

The texts move again in this round: the doors count, the door label, the "what it does not do" label, the entry's checker-moves label, the README's rule line and the B-heading clause. So every package dried on main's current engine must be dried again once this lands, K1's included if it has not landed first. The records batch must be re-staged with the landed engine. V.6 shows that both part-1 renders are READY and screen NEW 0 under this head.

## What I could not establish

- Whether every CI door report heads its B findings in the `**B<n> — <words>.` form. Only two REC files were checked, and only by shape.
- Whether the code-landing texts of a real unit (its message, banner and log entry) screen NEW 0. Only the fixture renders and the two real records part-1 renders were measured.
- The founder files outside the tree are covered only by the instrument's screens (V.5, V.6, V.7 and this report), not by the corpus test.
- K1's prep manifest was checked by reading its decision ids against `ADVISORY_ID`, not by running `check` on it.
- The whole module was not run under any sabotage. Only each named test was.

## Slips, disclosed

- Several shell commands began with `cd <worktree> &&`, which the errors ledger names; the brief's own module command takes that form. One clone command began with `cd libration-worktrees &&`. Every path in those commands was absolute.
- Some result lines came through `| grep`, `| tail` or `| tee`, which hide the exit status. The verdicts quoted here are the result lines and the files under W/6596/evidence/, not exit codes.
- My first grep for ruling 241's line printed three heading lines of rulings files to my own console. Nothing from that output was copied into any file, message or test.
- An invented `under` value in A6's first draft ("a general delegation …") matched a rulings file in the corpus test. I located it by offset only and re-worded it before the first commit.
- The branch screen at ada0280a8 found 3 NEW rows in my own A6 tests. They were cured in commit 11 (V.7).
- The A6 sabotage at the final head ran while test_pii was running from the same worktree. test_pii was re-run clean.
- The first Linux run, at ada0280a8, was still running when the test file changed on disk. Its module had been imported at start. The run at the head is the verdict.
- 6593's scripts were copied into W/6596/scripts/ under this unit's name and adapted (the unit number only). Nothing under W/6593 was edited.

## Commands and result lines (in order; each verbatim result line is quoted in its section above)

- Clock: `python3 -I -c "…open('W/6596/STARTED', 'x')…"` wrote `2026-10-28T23:08:04.002014+00:00`.
- The preflight, as listed.
- `git commit -q -F W/6596/commit-msgs/<n>.txt`, 11 times, produced the commit table. Each message was first screened with `r241_6509.py <H> HEAD --textfile <msg>` → `FAILING HITS: 0 | by class: {}`.
- `python3 -I W/6596/scripts/sabotage_6596.py <worktree> <row> <file> <test> <old> [<new>]`, for each sabotage (sections A6, D and R7).
- The red runs at b4dd29bd6: b4dd29bd6's texts.py, carry.py or gate.py was put in place with `git show b4dd29bd6:<path> > <path>`, the named test was run, and the head's file was restored from a saved copy, checked by sha256 (`ac96231bbc152046`, `5410b1c586f0b66a` and `4186bf713ed30bac`, `585b339ebe95478a`, `c7695eaaffa8113d` and `489489a6cdf0c560`, `2414ad0b4cdf4638`, each equal before and after).
- The module and guard runs, the renders (`render_6596.py`, `screen_dir_6596.sh`, `group_6596.py`), `mapcount_6596.py`, the two `records` runs, the screens and the archmap check, each with its result line above.
- `docker ps -a --format '{{.Names}}' | grep -c pg-6596` → `0`: no container of mine remains, and no other container was touched.

Member-facing words: none written.

This report, screened with the instrument in file mode before this line was added: `FAILING HITS: 9 | by class: {'PRIOR': 9}`. NEW 0. The rows are at lines 3, 32, 100, 104, 113, 180, 290, 309 and 329 (lengths 23 to 27); two of them are markdown table rule lines (rows_spanned 2) and one is QUOTED. `carry.guard`, run over it as a carried report would be (W/6596/scripts/guard_final_6596.py), printed `carry.guard: passes`. The report holds 0 lines with a home-directory path.
