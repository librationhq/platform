*Saved verbatim by the orchestrating hand from maker 5143's round-3 SubagentHandback message (the landing engine: the cure of door 5146's B1–B5 and door 5147's B1–B3; branch claude/landing-engine-5143 at 05815c47a; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 19:40 IST, 2026-10-15. Disclosure: the text below is the agent's own; nothing added or removed. Not carried by any landing yet; it carries the maker's worktree path under the account's home directory.*

MAKER 5143, ROUND 3: the cure of door 5146's B1–B5 and door 5147's B1–B3. The branch is pushed and every check in "done" is green, with the disclosures below.

**Tip built on:** origin/main `35ce008d8` (fetched at 19:31 IST; main had not moved, so no rebase). Branch `claude/landing-engine-5143`. Round 2 ended at `3e564e0f3`. This round adds two commits:
- `ea86361d5` — tools/landing: round 3, the cure of door 5146's B1–B5 and door 5147's B1–B3.
- `05815c47a` — tools/landing: every id of a list after an id word is glued, never spelled (door 5146's A4).

**Pushed sha:** `git ls-remote` reads `05815c47a78d37f600bccc6fcc829970a1514e98  refs/heads/claude/landing-engine-5143`.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/landing-engine-5143 revert --no-edit 05815c47a ea86361d5` (newest first).

## Files changed (3e564e0f3..05815c47a: 15 files, +1,091 −544)
Each line gives the path, its lines at HEAD, sha256 (16 hex) and +/−.
- `packages/spine/tests/test_landing_engine.py` — 1,029 lines, `7c989fd229ec1e21`, +183 −32
- `tools/landing/CATALOGUE_MAP.md` — 267, `1e630ae6536326fd`, +70 −42
- `tools/landing/__init__.py` — 167, `ff163278c6b588a8`, +44 −7
- `tools/landing/__main__.py` — 235, `e393d92dbc68a5a2`, +36 −20
- `tools/landing/carry.py` — 339, `b2db09b0542b2d0a`, +91 −40
- `tools/landing/checks.py` — 338, `8abbd0ee3360881f`, +48 −27
- `tools/landing/facts.py` — 130, `f14206e389ed1e87`, +38 −6
- `tools/landing/gate.py` — 163, `08038429850e223c`, +43 −10
- `tools/landing/manifest.py` — 169, `a6ecbf6fc15094ed`, +83 −45
- `tools/landing/manifests/j6.toml` — 328, `b480c21d9c51c8fc`, +39 −34
- `tools/landing/manifests/staging-1.toml` — 284, `b22c4a70b04e9fa8`, +40 −34
- `tools/landing/merge.py` — 284, `63047af5976a830c`, +7 −160
- `tools/landing/merged.py` — new, 162, `6766904f51b82965`, +162
- `tools/landing/texts.py` — 492, `20998b7a1a9cad2b`, +189 −78
- `tools/landing/write.py` — 129, `1aa80a9f17de46b1`, +18 −9

## Commands and their verbatim result lines
The load was read before every run. A gate's oracle (`run_evals`) ran from about 18:54 to 19:19 IST, with the load at 12–15. I waited it out (no run of mine overlapped) and resumed at a load of 6.42 with no oracle.

**Tests on the final bytes:**
- Python 3.14: `PYTHONPATH=<W> python3 -P -m unittest packages.spine.tests.test_landing_engine` gave "Ran 68 tests in 53.395s" / "OK".
- Python 3.12.14: `PYTHONPATH=<W> /opt/homebrew/bin/python3.12 -P -m unittest packages.spine.tests.test_landing_engine` gave "Ran 68 tests in 52.215s" / "OK".
- The same two runs on `ea86361d5` gave "Ran 68 tests in 52.483s" OK and "Ran 68 tests in 52.128s" OK.
- Round 2 had 57 tests; this round adds 11.
- The module was at 60.8 s mid-round. Two speed fixes bring it back under 60 s:
  - The fixture's repositories are packed, with no sample hooks; a copy dropped from 0.078 s to 0.016 s.
  - A new `show_many` reads the substance corpus and the rulings files with one `git cat-file --batch` each.

**Shard runner:** `SPINE_TESTS_ROOT=<S>/5143/shard-root3 SPINE_SHARDS=1 python3 -P evals/statespec_shards.py` gave "statespec-shards: GREEN ✅ · 1 modules · 68 tests · 1 shards · wall 52.7s · per-shard 52.7s (slowest 52.7s, idlest 52.7s)".
- With that root it is not the real suite, so it starts and sweeps no container.
- It ran on the `ea86361d5` bytes, before the list-rule commit.

**Architecture map:** `python3 -P tools/archmap.py --check` gave "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" (also before the second commit, which adds no file).

**Sabotage sweep** (`<S>/5143/sabotage3.py`; every round-3 check, marked R3, plus every earlier row; output in `<S>/5143/sabotage-run-3.txt`):
- The sweep gave "53 of 54 sabotages turned their control red". The list-rule rows then gave "2 of 2 sabotages turned their control red".
- That makes 55 distinct sabotages: 54 turned their named control red, across 43 distinct controls.
- The 55th takes the signers out of the code lane. It was refused earlier, by the class's own dry run in setUpClass, with "REFUSE: the signer exchange/session/DOOR-FX1-a-r2-5001.md is not in the code lane, so the basis would rest on a report its commit does not carry". I checked this by hand. The harness files it as "ERROR (not the control)".

**Map recount** (`<S>/5143/mapcount3.py`): "{'implemented': 116, 'generated away': 31, 'dropped': 1} rows 148" and "implemented with a tampered-fixture witness: 76 ; without: 40 ; of those, naming E2E only: 7 ['B5', 'H20', 'I1', 'I2', 'I3', 'I8', 'T14']".

**Sample dry runs** (texts in the `--out` directories under `<S>/5143/`; both clones `git status --porcelain` empty after):
- STAGING-1, on stand-in `stg/clone`, main `391225148`:
  - "PACKAGE a9363a2e7e5bfe97"
  - "The code PR: its diff, measured as the CI door measures it, is 157,800 bytes, against the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000), under it. The records lane: 27 reports in 2 part(s)."
  - Register entry 34.
- J6, on a new stand-in `j6r3/clone`, main `f27d91c3a` (why it is new is below):
  - "PACKAGE 9809db11cb280713"
  - "…is 277,421 bytes, against the hand's 400,000-byte threshold under ruling 290 … The records lane: 54 reports in 2 part(s)."
  - Register entry 38 on this stand-in. On real main the number is read at landing.
- Round 2's PACKAGEs were `7c11031f0bd8b4ba` (STAGING-1) and `c77b8a63ec254065` (J6).

**Diff reports** (`<S>/5143/difffacts.py` against the hand's texts in `<S>/5100/land` and `<S>/4956/land`):
- STAGING-1: "TOTAL 337 fact tokens in the hand's five texts; 4 absent from the generated texts". All four are the AC-10 probe's stand-in shas (`659efeedd` and `77b93485c`, twice each). Round 2 had 8 absent.
- J6: "TOTAL 554 fact tokens in the hand's five texts; 26 absent from the generated texts". The list is round 2's, except that `850569f16` (the old stand-in's commit) is now absent and `614` is now present. All 26 are stand-in shas, window paths, run timings and other derived figures from the hand's own window.
- Door 5147's B3 search phrases now appear:
  - J6: "struck" 4, "keeps both" 2, "lands second" 2, "re-pins" 4, "pass 1d stay" 1.
  - STAGING-1: "cleanups" 5, "re-shaped" 5, "apply harness" 5.
  - These are grep line counts over the five texts.

## Door 5146's blocking findings: before → after, and the witness
**B1 (the lanes and the basis).**
- Before: the code lane carried only the signing door and the final maker. The ruling-13 signers went to the records lane, and the records basis named a door in advance.
- After: `carry.lanes` puts every `[basis].signers` report into the code lane, derived from the manifest and never typed as a list.
  - A missing signer's report refuses in `carry.report` ("no such report in the hand's checkout").
  - A signer outside the code lane refuses.
  - The records basis is ruling 13's generic form: "on ruling 13's three conditions (exchange/RULINGS_2026-09-12.md:262): the suite green, a checker that built none of it signs at the pull request, the basis in this commit". Ruling 279 is cited as the lane's basis and no door is named.
  - The records README says: "The door that reads this pull request is recorded at the merge, in the hand's state file."
- Witnesses: `test_a_signer_outside_the_code_lane_refuses`. E2E asserts both signers staged under `evidence/doors/` in the code commit, and no "door" or `500N` in the records basis.

**B2 (the field rule).**
- Before: the check read only `[substance]` and masked shapes.
- After: `manifest.check_fields` runs over `manifest.fields`: the title, gloss, the cites' `what`, the six substance paragraphs, `not_carried[].why` and every disposition.
  - Outside a double-quoted span, a backticked span or a real `path:line`, it refuses any run of two or more digits. Nothing is masked by shape.
  - It refuses round(s), carried, main, main's, re-cut, "cut left/leaves", the ordinals first…tenth beside door/cut/round, and "refused … because".
  - A disposition or reason may not say carries/carried/carry/lane(s)/land(s).
  - Each quotation must be verbatim, normalised, in the tip's files or a carried report.
  - My addition: a quotation of a bare number refuses, because a bare number is verbatim in any corpus.
- Witnesses: `test_the_field_rule_refuses_each_typed_channel` (13 subtests), `test_a_number_in_substance_refuses`, `test_a_round_or_main_in_substance_refuses`, `test_a_quotation_not_in_the_units_files_refuses`, `test_a_ruling_not_on_main_refuses`.

**B3 (rule 36 on every ruling number).**
- Before: `checks.cites` checked only that each cite opens as cited.
- After: every number in `[unit].rulings`, `[unit].ruling_tag`, `[basis].under` and `[basis].ruling` must be cited by a `[[basis.cites]]` line on main that heads it. Headings are read by `manifest.HEADING`: `**N — `, `**Ruling N — `, `## N · `, `## N. `. The basis's number must equal its cited line's heading. Each refusal names the number and the line.
- Witness: `test_rule_36_on_every_ruling_the_texts_carry` (5 subtests and a passing case).

**B4 (records measured after every write).**
- Before: the part's size was measured before the log append.
- After: `__main__.records` appends the entry, then runs `carry.diff_bytes`.
- Witness: E2E asserts the stated size equals the clone's measured diff. A sabotage that measures first turns it red.

**B5 (the map).**
- The map is recounted by its own definition; E2E is no witness. 76 of 116 implemented rows have a tampered-fixture witness, against round 2's "82 of 117".
- B5, I1, I2, I3 and I8 are now marked "— E2E only". H20 is now "— H19's tamper refuses first".
- G9 now cites `manifest.check_fields`, with the field-rule test as its witness.
- F1 now says "when `[basis].under` is set". G3 now says "lands as entry 5".
- A12's claim is corrected. Its check now covers every typed field (`manifest.fields`), with a second witness row, "A12 gloss".
- A11 moved to generated away: the banner names no carried file, so I removed the stale 76-column path check.
- A17's unwitnessed paths are named in a new table of round 3's checks: the delta and rebind modes, and H32. That table also states the field rule's ceiling.

## Door 5147's blocking findings
**B1 (the law list).**
- After: `texts.law_list` generates the list from the cites and the engine's own rulings (13, 278, 279, 286, 287, 290), each with its `file:line`. `texts.generate` refuses a ruling the texts name without a line.
- Witnesses: `test_a_ruling_the_texts_name_without_its_line_refuses`; E2E asserts the lines.

**B2 (typed carry claims).**
- The field rule's carry words now apply to dispositions and reasons.
- Both manifests are rewritten:
  - STAGING-1's `not_carried` is empty. The records door 5142 and the round-10 report are now in the lanes, the latter's git-remote form redacted.
  - The CI door's R7 claim is gone; only R6 is decided.
  - J6's `not_carried` is empty, with the round-11 report in the lane.
- Witnesses: the field-rule subtests "not carried" and "disposition".

**B3 (dropped substance).**
- Both manifests now carry every S and M unit of INV §4, plus `checker_moves`, `merge_note` (J6) and `revert` paragraphs.
- A check now requires `checker_moves` whenever the cites name ruling 64 or 89.
- Witness: `test_rule_36…` (the "checker moves" subtest).

## Advisories
**Door 5146, taken:**
- A1: the gate re-runs `checks.origin` and compares the RUN-STAMP (base, date, manifest, message sha) before `land.sh`.
  - Witness: E2E's gate leg, which tampers the message and adds a pushInsteadOf rule.
  - Fixed along the way: `manifest_digest` now drops the engine's own `_` keys at every depth. A stamp written after the checks had differed from one read before them.
- A3: the capture is named `land-capture-<id>.txt`.
- A4: ids are glued; this round's second commit also covers every id of a list after an id word.
- A5: PACKAGE is matched as a line.
- A6: two distinct entry numbers in one first-parent commit refuse.
- A7: `setUpClass` patches `GIT_CONFIG_GLOBAL=/dev/null` and `GIT_CONFIG_NOSYSTEM=1`. The plain merge then needs a fictional `-c user.name/user.email`.
- A8: I removed the dead code and split `merge.py` into `merge.py` (the strategies and the merge) and `merged.py` (after, blobs, patch, migrations, ledger, stranger), so the strategy file reads as one unit.
- A9: B headings are read across a wrapped line, and a REFUSED report without one refuses.
- A10: hand cites are matched by `startswith`, with the list marker set aside.
- A12: a malformed contract refuses.
- A13: an unforeseen exception is one REFUSE line, and the real pass says the clone is left dirty.
- A16: the gate runs main's `check_landing.py`, read from the base, and prints which `land.sh` it ran.

**Door 5146, left per the brief:** A2, A11, A14.
- A15 was decided as redaction: `<git-remote>` at carry, disclosed in the header. Witness: `test_a_git_remote_is_redacted_at_carry_and_disclosed`.
- A17 is named in the map.

**Door 5147, taken:**
- A1: no signing door at dry. J6's r4-5133 and STAGING-1's 5140 are now in the lanes.
- A5 (glue).
- A6: the wrapped banner is in the PACKAGE digest. Witness: the `banner-wrapped.txt` subtest of `test_texts_that_moved_since_the_dry_run_refuse`.
- A7 (the field rule).
- A8: a README column "its line 1 says" (re-cut). A9: cut cells end in "…", with a note.
- A10: "the rest stand in the carried reports". A12: "the hand's N-byte threshold under ruling 290".
- A13: `evidence_dir` is generated; a typed one is refused unless a records part finds it on main.
- A14: the witness inventory and the register's untouched lines. A15: double spaces collapsed.

**Door 5147, informational or not mine:** A3 and A4 are measurements. A2 is answered by A6 and the new stand-in. A11 (the fork) is settled by the hand's B1 decision.

## What I did not do, and why
- I did not split `texts.py` (492 lines). A further split would add a file without separating anything that reads better apart.
- No `run`, `gate` or `records` on a real unit (the bounds).
- I did not do the hook's re-orientation `mkdir` in the hand's checkout; it writes outside my worktree.

## Found for the hand, with evidence
**1. J6's old stand-in is refused by A6, correctly.** Its probe `d28928c9f` merges MB-1 and the appeals as one commit adding entries 32 and 33. The check now refuses: "the landing `d28928c9f` adds 2 distinct register entry headings (32, 33) in one commit".
- I built a new scratch stand-in (`<S>/5143/j6r3`, by `mkstand.py`; never pushed anywhere but its own bare repo). It splits that commit into MB-1's register entries, then the appeals' entries re-headed as provisional 32.
- Every later tree is byte-equal to round 2's except the register's two heading lines (`git diff --stat e25b4a136 f27d91c3a`: 1 file, 2+/2−).

**2. The appeals' branch heads two numbered entries in one unit.** In it, "## 32 · 2026-10-11 — the appeal" and "## 33 · 2026-10-11 — the appeal's round 2" are separate numbered headings. Landed as one commit, they will trip A6 for every later landing whose scan reaches it, unless the appeals' entries are re-headed as one number before landing. This follows from the hand's A6 decision.

**3. Ceilings, stated:**
- The register-heading regex does not parse a nested-paren provisional heading such as "(provisional, MB-1 (i))". There is no live consequence: real main's first provisional heading is HARDENER-1's plain form.
- Inside the field rule, a ruling number of two or more digits refuses as a digit run before rule 36 reads it. So the hand must quote such a ruling, or point to it by a `path:line`.

**4. The sample manifests' substance is the hand's units, reworded only where the field rule refused.** Examples:
- "Ruling 126's act" → "The act it widens".
- J6's DRAFT-mark sentence now points by `exchange/RULINGS_2026-09-30.md:174` and `exchange/RULINGS_2026-10-13.md:27`.
- "Ruling 262 commits" → "The basis's ruling commits".
- "42501" is now inside the migration header's verbatim quotation.

I verified against the tip that "seven owner-run cleanups in six test modules" matches: 7 removed `event_staging` lines across 6 modules.

