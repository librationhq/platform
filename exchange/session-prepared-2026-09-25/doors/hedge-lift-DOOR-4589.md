# DOOR 4589: the OpenSSL hedge lifted (the ordinary door; maker 4585)

*Door 4589 (Opus 5.5) wrote this at 2026-09-26 05:36 IST (00:06 UTC), with the time read from `date -u`. I made nothing, landed nothing, and spawned no agents. I opened no walled path. I worked in a throwaway detached worktree at `~/Work/.libration-platform-worktrees/door-4589`, and that worktree has since been removed: `git worktree remove` exited 0, and `git worktree list | grep -c door-4589` printed `0`. My scratch files are under `<session scratchpad>/4589/`.*

## The tip and the bytes

- **The branch.** `git fetch origin` exited 0. `origin/claude/hedge-lift-4585` = `491ae2d990ea5fca4bb198e42f6230bb5a20b7ad`.
  - It is one commit, and its parent is `2b0e9cea477a742c81649279b324dc31edfcfd34`.
  - It touches two files. `git diff --numstat 2b0e9cea HEAD` printed `20 18 exchange/CAPABILITY_LEDGER.md` and `27 15 packages/spine/tests/test_capability_ledger.py`.
  - The blobs are ledger `eb6ef0a86f851ea9…` and instrument `ede267ea445db758…`.
- **Main has moved since the maker pushed.** `origin/main` = `23cf69b7aca77b11f783708acc23478ac482644e`, which is three docs commits past `2b0e9cea`.
  - `git diff --stat 2b0e9cea origin/main` names 10 files: `ARCHITECTURE_MAP.md`, the stale-docstrings door and maker reports, `packages/spine/api/{app,console_api,session}.py`, `packages/spine/paging.py`, `session/HANDOFF_LOG.md` and `verifier/{EXPORT_FORMAT,README}.md`.
  - None of those 10 is either of this unit's two files. The ledger, the ids file, the instrument and the register are unchanged on main since `2b0e9cea`: the same diff restricted to those four paths printed nothing.
- **Door 4579's record is on main.** `git cat-file -e origin/main:evidence/doors/hedged-linux-run-2026-09-26/DOOR-4579.md` gave `door4579_on_main=0`. I read it whole, including its A2 and its Could-not-verify section.
- **The commit's trailers are contiguous.** `git show -s --format='%(trailers)'` printed:
  - `Landing-Basis: unattended · rulings 64 89 99 110 · exchange/RULINGS_2026-09-25.md at 7bd83e50`
  - `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`
  - `Claude-Session: https://claude.ai/code/session_01MFUVHVfGpZ7YgBvUT5U49C`
- **The time label.** The commit is dated `2026-09-26 04:32:56 +0530`, which is consistent with the correction line's label, "2026-09-26 04:30 IST".

## The instrument diff, line by line (`git diff 2b0e9cea HEAD -- packages/spine/tests/test_capability_ledger.py`: +27 −15)

1. **`+from unittest import mock`** (line 195). It is stdlib and has one use (item 8 below).
2. **The rule 22 comment.** "the pinned 204 as the table stood at 574820f9" becomes "the pinned 212 as the table stood at 7bd83e50".
3. **The ponytail comment.** "freezes the 204 ids of 574820f9" becomes "freezes the 212 ids of 7bd83e50".
4. **`IDS_PINNED`.** It changes from `(204, "091c08d2…0f86")` to `(212, "d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4")`.
   - **I computed both halves myself, without `_pin`.** The ids file has `wc -l` = `212` and ends in `\n`.
   - `head -n 212 … | perl -pe 'chomp if eof' | shasum -a 256` gives `d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4`. That is equal to the pin.
   - The old pin still holds over the file's first 204 lines (`091c08d287b4deeb…`), so no pinned id moved.
   - The ids file is unchanged between `7bd83e50` and `2b0e9cea` (empty diff).
5. **`-_OPENSSL = (...)`**, two lines removed. `git grep -n -w -e HEDGED -e _OPENSSL` over the tree, with every walled path excluded, finds `_OPENSSL` nowhere else.
6. **The `HEDGED` comment.**
   - One line is extended: "carries a GREEN alone." gains "A new hedge is one entry here: `path[::Class::test]` mapped to the door's could-not-verify, in its words."
   - Thirteen lines are added. They cover "EMPTY since door 4579's record …", the five witnesses and the facts of door 4579's run, the two G-J4-d tests that run did not include, and a `ponytail:` line that names the emulation residue and the upgrade (the sealed workflow prints `openssl version`).
   - I checked each fact against DOOR-4579.md:
     - `e04556f5`, `3.0.13-0ubuntu3.15`, ubuntu 24.04, Python 3.12.14, the CLI GREEN, and A2's "I did not measure it" are all as the record states them.
     - `test_worker_seams` has 13 tests at `e04556f5` and 15 at the tip, by `grep -c 'def test_'`.
7. **`HEDGED = { …five entries… }` (nine lines) becomes `HEDGED: dict[str, str] = {}`.** The mechanism is kept: `_hedge` (lines 314–316) and rule 14 in `_check_row` (lines 675–678) are byte-identical.
8. **`+_PLANT_HEDGE`** (three comment lines and three code lines) holds the lifted hedge's two shapes: `_HEDGED`, a test by name, and the module-wide key `tests/test_third_party_verifier.py`.
   - **`+@mock.patch.dict(HEDGED, _PLANT_HEDGE)`** sits on `test_the_SELF_CHECK_every_planted_lie_is_refused_by_name` only.
9. **Nothing else changed.** No other hunk exists.
   - The rule list (1–24), the ceilings (a)–(g), `LIES`, `PLANTED`, `_check_row`'s other rules, `check`, `_id_refusals` and `_ran_green` are untouched by the diff.
   - The header comment's rule 14 text ("the hedge is never promoted") and ceiling (e) stand as they were.
   - `mock.patch.dict` mutates the same dict object that `_hedge` reads, and restores it afterwards.
   - **Measured in one process, self-check first, then the ledger:** `HEDGED after: {}`, both tests `ok`, `Ran 2 tests`, `OK`, exit 0.

## The rows moved

`<session scratchpad>/4589/rows.py` parsed both ledgers at `2b0e9cea` and `491ae2d9`. It found 212 rows at each, none added and none removed. **Sixteen rows changed:**
- **five moved AMBER → GREEN:** L-S1, L-S3, L-S4, I-5, R-S8.egress;
- **ten stayed AMBER:** L-S8, I-11, J-1, J-2, J-3, J-4, J-5, R-S8.tamper, R-S8.truncation, G-J4-d;
- **one stayed GREEN:** L-S5.

5 + 10 + 1 = 16. In each of the sixteen, the only changes are:
- the hedge clause replaced;
- `evidence/doors/hedged-linux-run-2026-09-26/DOOR-4579.md` appended to evidence;
- for the five, the state word.

The ledger has four other hunks: the correction line with its blank line, and the two counts lines.

**How I tested "the hedge was the only reason."** M-2's cure `f1aacb02` is the commit that made these rows AMBER. `rows.py f1aacb02~1 f1aacb02` shows eight rows going GREEN → AMBER:
- L-S1, L-S3, L-S4, I-5, R-S8.tamper, R-S8.truncation and R-S8.egress, each gaining only the hedge sentence and DOOR-4510;
- R-S8.immutable, for a rule 13 reason (not the hedge).

Between `f1aacb02` and `2b0e9cea`, `rows.py` shows that the five moved rows did not change at all. R-S8.tamper and R-S8.truncation each gained `test_journey_5_verifier_establishes` as a witness. So each moved row at the tip equals its pre-M-2 GREEN text, plus the new sentence and DOOR-4510/4579 in its evidence.

**Which modules door 4579 ran.** Its run set is the loop-ends test by name, plus every test at `e04556f5` of `test_third_party_verifier` (21), `test_proof_verify` (14), `test_tsa_charter` (9) and `test_worker_seams` (13). That is 58 tests, which equals its `Ran 58 tests`.

| id | before | after | witnesses' modules (door 4579's run) | verdict |
|---|---|---|---|---|
| L-S1 | AMBER | GREEN | `test_living_loop`, the loop-ends test by name (its `05-loop-ends` and `06` one-process runs) | **Correct.** The hedge was its only AMBER reason. The witness is E\* (doctrine §8.7), the floor is n/a, and rule 13 is met by DOOR-4470, 4522 and 4510. |
| L-S3 | AMBER | GREEN | the same | **Correct**, on the same grounds. Rule 13 is met by 4470, 4522 and 4510. |
| L-S4 | AMBER | GREEN | the same | **Correct.** Rule 13 is met by 4522 and 4510. |
| I-5 | AMBER | GREEN | `test_living_loop` (the loop-ends test) and `test_worker_seams` (`ProcessEntryAnchors::test_the_PROCESS_ENTRY_anchors_…`, which is present at `e04556f5`; its `04` and `06` runs) | **Correct.** It is GREEN by the loop-ends E\* witness. The worker-seams witness stays "also isolated (doctrine §8.7)". Rule 13 is met by 4454, 4522 and 4510. |
| R-S8.egress | AMBER | GREEN | `test_tsa_charter` ×2 (both present at `e04556f5`; its `03` and `06` runs) | **Correct.** `test_tsa_charter` is a module-wide carve-out (inventory §4b rule M, "TSA token verifier / no egress"). Rule 13 is met by DOOR-4510 only. |
| L-S5 | GREEN | GREEN | loop-ends (in the run) and `test_console_dispatch` ×3 (not in the run; named) | **True.** "listed but not counted, because it is `HEDGED`" would have been false once `HEDGED` is empty. |
| L-S8 | AMBER | AMBER | loop-ends and `test_third_party_verifier` (both in the run) | **Kept.** Its reasons stand: "Doors could not verify a real TSA", and it runs under the local test authority only. |
| I-11 | AMBER | AMBER | `test_third_party_verifier` and loop-ends (both in the run) | **Kept.** Its reason is "The public mirror's sync is G-J5-c", which was on the row with the hedge from `82f36169` on. The map's I-11 reads "mirror sync **NOT ESTABLISHED**". This is a judgment reading (see A6). |
| J-1 | AMBER | AMBER | loop-ends (in the run) and journey 1 (not in the run; named) | **Kept.** "The member cannot follow up". |
| J-2 | AMBER | AMBER | loop-ends (in the run), and `test_console_dispatch` and journey 2 (not in the run; named) | **Kept.** "Ten console acts have no screen". |
| J-3 | AMBER | AMBER | `test_notice_page` and journey 3 (neither in the run; both named) | **Kept.** "fake wires in tests only … no reply path". The sentence has no subject (A3). |
| J-4 | AMBER | AMBER | `test_living_loop::…PROCESS_ENTRY_runs_a_beat…` and journey 4 (neither in the run; both named) | **Kept.** "database restart … not recovered", "send crash … not built". Same wording point as J-3 (A3). |
| J-5 | AMBER | AMBER | loop-ends and `test_third_party_verifier` (in the run), and journey 5 (not in the run; named) | **Kept.** "The as-of question cannot be asked (AC-9)". |
| R-S8.tamper | AMBER | AMBER | `test_third_party_verifier` ×4 (in the run) and journey 5 (not in the run; named) | **Kept, and held by the machine.** With the row set GREEN, the new instrument goes red: "R-S8.tamper: GREEN evidence shows no green run of `test_journey_5_verifier_establishes`". The row's new text is therefore true. |
| R-S8.truncation | AMBER | AMBER | `test_third_party_verifier` and `test_proof_verify` (in the run), and journey 5 (not in the run; named) | **Kept.** The same rule 13 red, driven. |
| G-J4-d | AMBER | AMBER | `test_worker_seams::StandingWorkerReconnects` ×2 (not in the run; they were added after `e04556f5`; named) | **Kept.** "no §2 artifact" and "half-open socket" stand. "its module is HEDGED" became a true sentence. |

**Did the maker miss any row?** Nine rows that were not changed carry a witness that `HEDGED` used to cover: L-S2, L-S5.verify, L-S6, L-S7, AC-1, AC-12, I-1, I-3 and I-6. Each one's own text states another AMBER reason: a stubbed mind, the missing ride-back, step 2 not invoked, fake wires, an UNMEASURED floor, a seam, or no production signer. None was AMBER for the hedge alone. The ledger now has no row that states the 4506/4510 hedge as current: a search for `4506|4510|could not verify|openssl|hedge|P-doors|HEDGED` finds only evidence paths, L-S4.close's different could-not-verify, and G-A15-b's "which the HEDGED pin does not list", which is still true.

**Is the new sentence true?** "Witnessed at CI's OpenSSL 3.0.13 on ubuntu 24.04 by door 4579's recorded run (under amd64 emulation on an arm64 host; a native run needs the sealed workflow to print the version)."
- For the five GREEN rows it is true as the record has it: OpenSSL 3.0.13 at package `3.0.13-0ubuntu3.15`, ubuntu 24.04, and the emulation residue of A2.
- "CI's" rests on the runner readme, per door 4579's own could-not-verify (A4).
- **The header correction (line 41)** matches the record: `e04556f5`, `Ran 58 tests in 285.381s` and `OK`, the CLI GREEN, A2's words verbatim, and "no CI log prints CI's own OpenSSL at test time". It sits under the paragraph it corrects, and rule 24 passes it (the module is green).

## Red first, driven by me

This is `<session scratchpad>/4589/battery.log`, with the isolation runs in `battery2.log` and `battery3.log`.
- Each variant was written into my throwaway worktree, run with `PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.test_capability_ledger`, and restored with `git checkout HEAD -- …`. After every restore, `git status --porcelain` was checked to be empty.
- The three batteries exited 0, and each printed `final status lines: 0`.
- Python was 3.14.3 (local; not CI's 3.12).

```
== V0-base-instrument-base-ledger: exit=0 (green; expected green)
== Va-old-instrument-new-ledger: exit=1 (red; expected red)
     L-S1: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
     L-S3: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
     L-S4: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
     I-5: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
     R-S8.egress: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
   FAILED (failures=1)
== Vb-new-instrument-new-ledger: exit=0 (green; expected green)
   counts: ['state GREEN: 58', 'state AMBER: 56']
== Vc1-I-5-back-to-AMBER: exit=0 (green; expected green)
   counts: ['state GREEN: 54', 'state AMBER: 60']
== Vc2-all-five-back-to-AMBER: exit=0 (green; expected green)
== Vd1-L-S1-only-witness-deleted: exit=1 (red; expected red)
     L-S1: GREEN with no witness
== Vd2iso-NEW-I-5-only-worker_seams: exit=0 (green; expected red) NOT AS EXPECTED
== Vd2iso-OLD-I-5-only-worker_seams: exit=1 (red; expected red)
     I-5: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
== Ve1-L-S1-plus-nonEstar-witness-no-run-line: exit=1 (red; expected red)
     L-S1: GREEN evidence shows no green run of `test_proof_merkle` (a line naming it beside `OK`, `Ran N tests`, `rc=0` or `all OK`)
== Ve2iso-NEW-L-S1-only-nonEstar-proof_merkle: exit=0 (green; expected red) NOT AS EXPECTED
== Ve2iso-OLD-L-S1-only-nonEstar-proof_merkle: exit=0 (green; expected red) NOT AS EXPECTED
== Vf-sigma1-rule14-off: exit=1 (red; expected red)
   AssertionError: False is not true : GREEN resting only on a witness a door could not verify: not refused — got []
   AssertionError: False is not true : A14 GREEN resting only on a third party's witness: not refused — got []
== Vg-sigma2-plant-removed: exit=1 (red; expected red)
   (the same two AssertionError lines)
== Vg2-sigma3-module-key-ignored: exit=1 (red; expected red)
   AssertionError: False is not true : A14 GREEN resting only on a third party's witness: not refused — got []
== Vh-final-again: exit=0 (green; expected green)
== Vk-R-S8.tamper-set-GREEN-new-instrument: exit=1 (red)  … no green run of `test_journey_5_verifier_establishes`
== Vk-R-S8.truncation-set-GREEN-new-instrument: exit=1 (red)  … the same
== Vk-J-5-set-GREEN-new-instrument: exit=1 (red)  … the same
== Vk-I-11-set-GREEN-new-instrument: exit=0 (green)
== Vk-L-S8-set-GREEN-new-instrument: exit=0 (green)
```

What the brief asked, answered:
- **The old instrument with the new rows is red, and the new instrument is green.** Va and Vb show it.
- **A moved row set back to AMBER by hand, with the counts regenerated, is green.** Vc1 did this for one row and Vc2 for all five. Vc2 regenerates exactly the base counts, 54/60.
- **A witness deleted from a moved row is red when it is the row's only witness** (Vd1).
  - When I-5's E\* witness is deleted and `test_worker_seams` is left, the new instrument is **green** and the old one red. That old red came from the lifted hedge's key alone (Vd2iso; see A2).
- **A GREEN row given a non-E\*/non-carve-out witness is red only through rule 13,** when its evidence holds no green run line for that module (Ve1).
  - When a tracked door does show that module green (`test_proof_merkle`, with DOOR-4460 added to the evidence), **both the old and the new instruments admit it** (Ve2iso). E\* membership is never machine-checked (the module's ceiling (a)), so this is not a weakening by this unit. It is also not what the brief expected (A1).
- **The plant has teeth for both shapes.** σ1, σ2 and σ3 each turn the self-check red.

The maker's report pastes a battery of variants (a)–(h). Its (a), (b), (c), (d), (e), (f) and (g) lines match my Va, Vb, Vg, Vf, Vg2, Vc and Vd1 in exit and refusal text. Its "earlier red" on R-S8.tamper and R-S8.truncation matches my Vk.

## The counts

- **The tip.** The module's output (`PYTHONPATH=<wt> python3 -m packages.spine.tests.test_capability_ledger`, exit 0) was extracted and diffed against the ledger's `## Counts` block by script: `diff_exit=0`. It reads rows 212, GREEN 59, AMBER 55, RED 68, WAITS-FOUNDER 12, SCOPE-PHASE-2 12, SCOPE-PHASE-4 2, SCOPE-PHASE-5 3 and SUPERSEDED 1. The classes are loop 16, ac 72, journey 25, integration 19, refusal 63 and scope 17.
- **The base.** The module's own output at `2b0e9cea`'s two files (`counts-base.txt`) reads GREEN 54 and AMBER 60, with every other line identical to the tip.
- **Both match the maker's before and after blocks line for line.** The maker's "before" was taken at `7bd83e50`, and the three files are identical between `7bd83e50` and `2b0e9cea` (empty diff).
- **Arithmetic.** 59 − 54 = 5 = 60 − 55, which is the five rows moved.

## The runs (item 5) and the walls

| command | exit | verbatim |
|---|---|---|
| `python3 <wt>/evals/check_landing.py --base origin/main --head HEAD` (origin/main = `23cf69b7`) | **1** | `check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD.` |
| `python3 <wt>/evals/check_landing.py --base 2b0e9cea477a742c81649279b324dc31edfcfd34 --head HEAD` (the unit's own parent) | 0 | `check_landing: ✓ all five checks clean`; `person-data: ✓ clean over 47 added line(s) in 2 file(s)` |
| `python3 <wt>/tools/archmap.py --check` at the tip | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| `git -C <wt> status --porcelain \| wc -l`, at the tip and after every battery | 0 | `0` |
| main's 10 changed files checked out over the tip (a simulation of the cherry-pick onto `23cf69b7`; the paths are disjoint), then the ledger module and archmap run, then everything restored | 0 / 0 | `Ran 3 tests … OK`; `archmap: … byte-equal to regeneration` |

- **The literal command is red because main moved.** The refusal is a range judgment and not a defect in the unit's bytes. The unit needs the re-cut that the landing rule requires anyway (A5).
- **Walls.**
  - The two changed paths are not in `tools/session.py`'s `SEALED` (12 paths, printed) and match no `NEVER_OPEN` or `NEVER_OPEN_SUBSTR` entry (`sealed hit []`, `walled hit []`).
  - A shape search of the added lines for an email, a 3-3-4 phone number, a home path or a key prefix printed nothing (grep exit 1). The checker's check 5 is clean.
  - The one new evidence path is tracked, and rule 12 passes it.
  - None of my searches printed a line from a walled path.

## The register entry (the maker's text for `exchange/CHECKER_CHANGES.md`)

- **The number.** `## 5` is the next entry: main's register has `## 1` to `## 4`.
- **What changed.** It is true line for line, checked against the diff: `HEDGED` is empty with its mechanism kept; `_OPENSSL` is removed and read nowhere else; the plant covers both shapes on the one method; and `IDS_PINNED` moves from (204, `091c08d2…`) to (212, `d32f7bb4…`) at `7bd83e50`.
- **The rows.** Sixteen, as 5 + 10 + 1, with the ids exactly as I found them. The counts are 54 → 59 and 60 → 55.
- **Why.** Every figure matches DOOR-4579.md: `e04556f5`, `3.0.13-0ubuntu3.15`, Python 3.12.14, `Ran 58 tests in 285.381s` and `OK`, and the CLI GREEN.
- **Red first.** It matches my battery.
- **The rule 13 ceiling.** It is true: `_ran_green(DOOR-4579, m)` is False for all five modules, and the moved rows meet rule 13 through 4470, 4522, 4454 and 4510.
- **Revert.** `git revert 491ae2d9` is correct for this commit, and "on a re-cut, the landed sha" is carried.
- **What it lacks** is given in A2, A4 and A5.

## BLOCKING

**None.**

## Advisory

- **A1. The brief's last red-first expectation is not what the instrument does, and it was not before this change either.** "A GREEN row given a witness in a module that is not E\* or carve-out → red" holds only through rule 13.
  - When a tracked door in the row's evidence shows that module green, the row is admitted by the old instrument and the new one alike (Ve2iso, `test_proof_merkle` with DOOR-4460). This is ceiling (a), "E\*/carve-out membership of a GREEN row's witness is a door's reading, not machine-checked", unchanged by this diff.
  - The ceiling's own upgrade trigger ("once it lands", about the inventory) has now been met. The inventory's §3b list is partly "n.r.", so an upgrade would first need a regenerated E\* and carve-out list. That is a checker unit for the orchestrator to weigh, not a cure to this landing.
- **A2. Emptying `HEDGED` removes one refusal that was not about OpenSSL in substance.** Before this change, a GREEN resting only on `test_worker_seams`'s non-E\* tests was refused by rule 14. Now nothing machine-refuses it (Vd2iso: I-5 with its E\* witness deleted is green under the new instrument and red under the old).
  - The same holds for G-J4-d's two `StandingWorkerReconnects` tests. The module-wide key hedged them, door 4579 never ran them, and they are now unhedged. The instrument's own comment says so; the register entry's "a witness on the same path that no door ran … is not refused" covers it generally.
  - I read those two tests as not driving OpenSSL: the subprocess env carries no `SPINE_LOCAL_TSA_DIR`, and the second calls `worker.beat` directly. I did not run them.
  - The register entry's disclosed ceilings could name both, so the bypass door and the digest see the narrowing in words. No row at the tip rests on either path.
- **A3. The sentence the brief prescribed has no subject.** In J-3 and J-4, none of whose witnesses was in door 4579's run, "Every witness drives the published verifier's OpenSSL path. Witnessed at CI's OpenSSL 3.0.13 … by door 4579's recorded run. That run did not include [both witnesses]" parses as "every witness was witnessed" and is then contradicted by the next sentence.
  - Read as the path (the old "which" clause's antecedent), it is true: door 4579 ran the published CLI and `test_third_party_verifier` at 3.0.13.
  - The states are right. A later records landing could give the sentence an explicit subject, for example "The verifier's OpenSSL path was witnessed at …".
  - J-3 and J-4 also now cite DOOR-4579.md in evidence though it ran none of their witnesses. It is cited for the path fact, as the row says.
- **A4. "CI's OpenSSL 3.0.13" carries one of door 4579's could-not-verify items in compressed form (§3.17).** The record: "CI's value is taken from the runner image's published readme (`OpenSSL 3.0.13-0ubuntu3.15`), not from a CI process."
  - The header correction and the module comment carry this in full. The rows carry it only through "(a native run needs the sealed workflow to print the version)".
  - The register entry and the commit carry two of the record's five could-not-verify items: CI's OpenSSL at test time, and native x64 or emulation. They do not carry the other three: CI's per-module result lines, the byte-equality of the Python build, and the transitive pip resolution.
  - The hedge-lifting decision is the hand's, recorded in `exchange/DOCKET-2026-09-26.md`'s 03:12 IST line ("answered by this record at the same OpenSSL package; the emulation residue is named in the rows"). Under the ledger's own law line, "A door's could-not-verify keeps a row AMBER", a stricter reader could hold that door 4579's residue keeps the five rows AMBER. The digest line for this landing should put the hand's reading and the residue before the founder in the door's words.
- **A5. Main has moved.** `check_landing --base origin/main --head HEAD` is refused (exit 1) at `origin/main` = `23cf69b7`. It is clean at the unit's parent.
  - The landing must be cut from current main by cherry-pick (the paths are disjoint from main's three commits; my simulation of the result was green on the ledger module and on archmap), and `check_landing` must be re-run on the cut before any push.
  - The register entry's "on main `2b0e9cea`" and the sha `491ae2d9` will then be stale. Its revert clause already says "on a re-cut, the landed sha".
- **A6. I-11 is kept AMBER on a reading, not a stated reason.** The row says "The public mirror's sync is G-J5-c" but not "AMBER because". The machine would pass it as GREEN (Vk: green).
  - The maker's conservative reading rests on the map's "mirror sync **NOT ESTABLISHED**" (`capability-map-INV-4526.md:255`, `:403`). It errs toward AMBER and is not a defect.
  - The same holds for L-S8, whose AMBER now rests on its text alone ("Doors could not verify a real TSA"). Rule 14 no longer holds either row.
- **A7. Records owed (not blocking).**
  - `exchange/DOCKET-2026-09-25.md`'s 16:57 IST owed unit (1), "the `HEDGED` pin for `test_journey_5_verifier_establishes.py`", is superseded by this unit (docket 03:12 IST: "superseding the HEDGED-pin brief 4560"). Journey 5 was never run at CI's OpenSSL by any door. The docket should record the owed unit's disposition in so many words.
  - The header's list of "the trees the cited doors ran" does not gain door 4579's `e04556f5` (the maker's item 9). The correction line names the tree, which suffices, but a reader of the list will not find it there.

## Could not verify

- **Emulation.** Whether emulation changes any `openssl ts` result: door 4579 did not measure it ("I did not measure it"), and neither did I.
- **CI's own OpenSSL at test time**, and native x64 behaviour. No CI log prints either (door 4579's could-not-verify). I did not re-read the runner readme.
- **The five modules under OpenSSL 3.0.13.** I did not run them. Door 4579's landed record is my only source for that run; I did not open its scratch logs.
- **Whether G-J4-d's two tests drive OpenSSL.** My reading says they do not (A2), but I did not run them.
- **The shards, CI and the full oracle.** The ledger module ran locally on Python 3.14.3, never under CI's 3.12 or the `spine-statespec` shards. The full oracle is the never-line and was not run.
- **The re-cut.** `check_landing` on the landing's cut does not exist yet (A5). My simulation checked out files; it was not a cherry-pick.
- **E\* and carve-out membership** of the moved rows' witnesses. I read it from `exchange/investigations/testing-inventory-INV-4507.md` §3b and §4b and from doctrine §8.7. No machine confirms it (ceiling (a)).

## Cost

- **Agents.** One agent (this door, Opus 5.5). No sub-agents.
- **Tokens.** About 230k, read from this session's context counter (15,000,000 at start, about 14,772,000 before this report). That is a counter reading, not the cost ledger.
- **Wall time.** From 23:53 UTC (the first `date -u`) to 00:06 UTC plus the writing.
- **Docker.** No container and no docker command.
- **Writes.**
  - My writes were the throwaway worktree (created, mutated and restored per variant, then removed) and scratch files under `<session scratchpad>/4589/`. A copy of the handoff was written at the scratchpad root under a `4589-` name and moved into `4589/` in the same command.
  - `git fetch origin` updated remote refs in the main checkout's object store. I wrote nothing in any other worktree.
- **Slips, disclosed.**
  - One command chain began with `cd /private/tmp`, which §8 warns against. The commands after it used an absolute `PYTHONPATH`, and nothing was written there.
  - My first restore after the main-files simulation failed, because two of main's new files had no path at HEAD and `git checkout HEAD --` aborted. I cured it by hand (the 8 files checked out, the 2 unstaged and removed), and `git status --porcelain` read `0` before the worktree was removed.

SAFE
