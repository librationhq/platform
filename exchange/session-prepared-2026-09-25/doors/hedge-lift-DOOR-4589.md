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

---

## Re-check at 97bd7622 (2026-09-26 06:02 IST, 00:32 UTC; the coordinator's message)

*Door 4589 appended this section to its own report; everything above is unchanged. The SAFE a few lines above is the verdict on `491ae2d9`. The verdict on the last line of this file is the verdict on `97bd7622`. My throwaway worktree was a detached `~/Work/.libration-platform-worktrees/door-4589r` at the tip, and it has been removed: `git worktree remove` exited 0, and `git worktree list | grep -c door-4589` printed `0`. My scratch files are under `<session scratchpad>/4589/`, in `battery_r.log`, `rowdiff-r.txt`, `rowdiff-491-97b.txt` and `check-landing-r.log`.*

### The tip

- **The branch and main.** `git fetch origin` exited 0. `origin/claude/hedge-lift-4602` = `97bd762288ce63c2c7adaae087b0b242c8a3330f`, and `origin/main` = `df55890c781f5954432f26716b53dc9af962d1c4`. Main was the same when I re-read it at 00:32 UTC.
- **The commits.** There are two, on `df55890c`: `62749fcc` (the rebase) and `97bd7622` (four text points).
- **The diff.** `git diff --name-only df55890c HEAD` names only `exchange/CAPABILITY_LEDGER.md` (+20 −18) and `packages/spine/tests/test_capability_ledger.py` (+30 −16).
- **Trailers.** Both commits declare `Landing-Basis: unattended · rulings 64 89 99 · exchange/RULINGS_2026-09-25.md at df55890c`. The co-author line reads `Co-Authored-By: Claude Opus 5.5 (1M context) …`, and check_landing parsed it (see below).
- I read maker 4602's report whole, its appended section included.

### (1) The instrument against main `df55890c`

- **Main has not touched the instrument.** `git diff --stat 2b0e9cea df55890c` over the instrument and the ids file is empty. Between those commits main changed only the ledger (1 line, the G-J4-d row).
- **The interdiff is two comments.** I compared `491ae2d9`'s instrument with `97bd7622`'s. `diff` shows exactly two hunks, both comments:
  - Ceiling (e) gains "(2026-09-26: `HEDGED` is empty since door 4579's record; the mechanism stays for the next hedge class)". It is true, and the ceiling's own text is otherwise unchanged.
  - The `HEDGED` comment says "has gained **three** tests since (G-J4-d's)" where it said "two". This is true: `test_worker_seams` has 13 `def test_` at `e04556f5` and 16 at the tip, `StandingWorkerReconnects` has 0 mentions at `e04556f5`, and there are 3 tests in that class at the tip.
- **Everything else is `491ae2d9`'s change, byte for byte:** `mock`, the pin comments, `IDS_PINNED`, `_OPENSSL` removed, `HEDGED = {}`, `_PLANT_HEDGE` and the decorator. Nothing else is weakened.
- **The pin.** `IDS_PINNED` is `(212, "d32f7bb4…1ed4")`, now at line 260. I recomputed it: the ids file has 212 lines, and `head -n 212 | perl -pe 'chomp if eof' | shasum -a 256` gives `d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4`. The ids file is unchanged since `7bd83e50` (empty diff).

### (2) The G-J4-d row against main's

I compared main's row (`df55890c`) with the tip's:
- **Main's stop sentence is kept whole:** "A stop during the reconnect backoff is honoured (door 4564 A1; maker 4583, door 4588) … exit 0 within 10 s".
- **Main's three witnesses are kept.** The third is `…::test_a_STOP_during_the_BACKOFF_EXITS_0_with_the_server_DOWN`.
- **Main's evidence is kept** (DOOR-4564; DOOR-4588), and DOOR-4579 is appended.
- **The hedge clause.** "its module is HEDGED" becomes "its three tests were not in door 4579's recorded run (they landed after its tree `e04556f5`)". This is true, by the counts in (1).
- **The doubling is gone.** Main's "(no §2 artifact) (no §2 artifact)" appears once.
- **The state stays AMBER.** "no §2 artifact" and the half-open socket stand as its reasons.
- **Only text holds it AMBER now.** With G-J4-d set GREEN, the new instrument is **green** (Vk below). Main's `DOOR-4588.md` gives rule 13 a green line for `test_worker_seams`: `_ran_green` is True for 4588, and False for 4564 and 4579. So at this tip, G-J4-d is held AMBER by its text alone (see A9).

### (3) My A3, A4 and A6

`rowdiff-491-97b.txt` compares `491ae2d9` with `97bd7622` row by row. The same sixteen rows differ, and **only in the capability cell**, except G-J4-d, which differs as in (2). No state, witness or evidence differs from `491ae2d9`. `rowdiff-r.txt` (main against the tip) shows the same sixteen ids and 212 rows, with none added or removed.

- **A3 is cured.**
  - Thirteen rows now read "The published verifier's OpenSSL path was witnessed at OpenSSL 3.0.13-0ubuntu3.15 — the runner image readme's package; no CI process prints it — on ubuntu 24.04 by door 4579's recorded run, under amd64 emulation on an arm64 host (a native run needs the sealed workflow to print the version)".
  - J-3 and J-4 read "Its witnesses drive the published verifier's OpenSSL path; that path was witnessed at …", followed by "That run did not include …" naming both witnesses.
  - The sentence now has its subject, and it is true of door 4579's record: its `08-verifier-cli.log` ran the published CLI GREEN, and `test_third_party_verifier` passed 21 of 21.
- **A4 is cured in the rows.** All fifteen sentence rows carry "the runner image readme's package; no CI process prints it". I counted 15 matches in the ledger. Each of the five moved rows carries both "under amd64 emulation on an arm64 host" and the readme clause, one match each.
- **A6 is cured.**
  - I-11 reads "AMBER because the public mirror's sync is not established (G-J5-c; the map's 'mirror sync NOT ESTABLISHED')". The map's line 403 reads "mirror sync **NOT ESTABLISHED**".
  - L-S8 reads "AMBER because no door could verify a real TSA."
  - The machine still passes either row as GREEN (Vk). Their AMBER stands on these stated words and a door's reading, and the register's (4590 A4) bullet says so.

### (4) The header's reconciling clause and the Python phrase, against door 4579's report

- **The residue list is true.** The clause says door 4579 "could not verify the reproduction's provenance (emulation, the readme's version string, the Python build, pip's resolution, CI's per-module lines)". That is exactly the five items of DOOR-4579's Could-not-verify section (lines 161–165) and its A2.
- **"the emulation and the readme's version string are named in every moved row"** is true (checked above).
- **"the Python build, pip's resolution and CI's per-module lines in door 4579's report and the header's correction"** is true of the two taken together. Door 4579's report names all three. The correction paragraph names the Python build in its first part, and names pip and the per-module lines only inside this clause. Maker 4602 discloses this.
- **The clause is copied faithfully.** It is verbatim, bold stripped, from line 84 of `exchange/DOCKET-2026-09-26.md` at the evidence branch's tip `911f3e42`. The one difference is the closing punctuation (`.` against `; (vii) …`). That docket line is not on main (`git show df55890c:exchange/DOCKET-2026-09-26.md | grep -c '05:41 IST'` gives `0`). But its timing is wrong (A8).
- **The Python phrase.** "Python 3.12.14 (the door's own build; its byte-equality with CI's tool-cache copy is in door 4579's could-not-verify)". The second half is DOOR-4579:164 exactly. The first half is a paraphrase, discussed in A10.

### (5) The counts, and red first on the new rows

- **The counts equal the module's output.** `PYTHONPATH=<wt> python3 -m packages.spine.tests.test_capability_ledger` exited 0. `diff` of the ledger's `## Counts` block against its output gave `counts_diff_exit=0`: rows 212, GREEN 59, AMBER 55, RED 68, with the other lines as before.
- **Main's counts.** Main's own counts from its two files (`counts-main-df55.txt`) are GREEN 54, AMBER 60 and RED 68.
- **The battery** is `battery_r.log`: `battery_r_exit=0`, restored after every variant, `final status lines: 0`. The tip's blobs are ledger `f9916757ec3befd9` and instrument `09e3baac47f01897`. "MAIN" below means `df55890c`'s instrument bytes.

```
== V0-main-instrument-main-ledger: exit=0 (green; expected green)
== Va-main-instrument-new-ledger: exit=1 (red; expected red)
     L-S1: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
     L-S3: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
     L-S4: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
     I-5: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
     R-S8.egress: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
== Vb-new-instrument-new-ledger: exit=0 (green; expected green)
   counts: ['state GREEN: 58', 'state AMBER: 56']
== Vc1-R-S8.egress-back-to-AMBER: exit=0 (green; expected green)
   counts: ['state GREEN: 54', 'state AMBER: 60']
== Vc2-all-five-back-to-AMBER: exit=0 (green; expected green)
== Vd1-L-S3-only-witness-deleted: exit=1 (red; expected red)
     L-S3: GREEN with no witness
== Vd2iso-NEW-I-5-only-worker_seams: exit=0 (green; expected red) NOT AS EXPECTED
== Vd2iso-MAIN-I-5-only-worker_seams: exit=1 (red; expected red)
     I-5: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
== Ve1-L-S1-plus-nonEstar-witness-no-run-line: exit=1 (red; expected red)
     L-S1: GREEN evidence shows no green run of `test_proof_merkle` (a line naming it beside `OK`, `Ran N tests`, `rc=0` or `all OK`)
== Ve2iso-NEW-L-S1-only-nonEstar-proof_merkle: exit=0 (green; expected red) NOT AS EXPECTED
== Ve2iso-MAIN-L-S1-only-nonEstar-proof_merkle: exit=0 (green; expected red) NOT AS EXPECTED
== Vf-sigma1-rule14-off: exit=1 (red; expected red)
   AssertionError: False is not true : GREEN resting only on a witness a door could not verify: not refused — got []
   AssertionError: False is not true : A14 GREEN resting only on a third party's witness: not refused — got []
== Vg-sigma2-plant-removed: exit=1 (red; expected red)
   (the same two AssertionError lines)
== Vg2-sigma3-module-key-ignored: exit=1 (red; expected red)
   AssertionError: False is not true : A14 GREEN resting only on a third party's witness: not refused — got []
== Vk-R-S8.tamper-set-GREEN-new-instrument: exit=1 (red)  … no green run of `test_journey_5_verifier_establishes`
== Vk-R-S8.truncation-set-GREEN-new-instrument: exit=1 (red)  … the same
== Vk-J-5-set-GREEN-new-instrument: exit=1 (red)  … the same
== Vk-I-11-set-GREEN-new-instrument: exit=0 (green)
== Vk-L-S8-set-GREEN-new-instrument: exit=0 (green)
== Vk-G-J4-d-set-GREEN-new-instrument: exit=0 (green)
== no-leak (self-check first, then the ledger, one process): exit 0
   HEDGED after: {}
== Vh-final-again: exit=0 (green; expected green)
```

The verdicts are those of `491ae2d9` on every variant, with one exception: Vk on G-J4-d, which is new at this tip (A9).
- The teeth stand: Va, Vd1, Vf, Vg and Vg2 are red.
- No rule is weakened: Vc1 and Vc2 are green.
- The ceiling (a) and hedge-lift narrowings are unchanged: Ve2iso is green under both instruments, and Vd2iso is green under the new one and red under main's.

A scan of every non-GREEN row found **nine** rows whose GREEN flip, made with `_check_row` under the new instrument, is refused by nothing, while main's `HEDGED` would have refused them: L-S2, L-S6, L-S7, L-S8, I-1, I-3, I-6, I-11 and G-J4-d.

### (6) check_landing, archmap, the walls, status

| command | exit | verbatim |
|---|---|---|
| `python3 <wt>/evals/check_landing.py --base df55890c781f5954432f26716b53dc9af962d1c4 --head HEAD` | 0 | `check_landing: base df55890c781f  head HEAD  2 commit(s)  2 path(s)` … `trailers: ✓ 2 commit(s)` … `person-data: ✓ clean over 50 added line(s) in 2 file(s)` … `check_landing: ✓ all five checks clean` |
| `python3 <wt>/tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| `git -C <wt> status --porcelain \| wc -l`, at the tip and after the battery | 0 | `0` |

- **Walls.** The two paths are not among the 12 `SEALED` paths, and check 1 is clean. A shape search of the added lines for an email, a 3-3-4 phone number, a home path or a key prefix printed nothing (exit 1). No walled path was opened, and none printed.
- `df55890c` was `origin/main` at my fetch, so `--base origin/main` is the same range.

## BLOCKING

**None.**

## Advisory

- **A8. The header cites a docket line whose words were changed in place after the time it gives.** The reconciling clause says it is "as the hand recorded it at 2026-09-26 05:41 IST in `exchange/DOCKET-2026-09-26.md`".
  - On the evidence branch, line 84 (the 05:41 IST line) read "those are residues named in every moved row, not a hedge on the witnesses" when it was pushed in `79c971ac`.
  - Commit `5e74bd0e` (2026-09-26 05:55:14 +0530, "the hand's reconciling clause corrected on the residues") replaced those words **in place** with "the emulation and the readme's version string are named in every moved row, the Python build, pip's resolution and CI's per-module lines in door 4579's report and the header's correction — residues". I read this from `git show 5e74bd0e -- exchange/DOCKET-2026-09-26.md`, which has one `-` line and one `+` line for 05:41.
  - So the header attributes to 05:41 IST words that were written at 05:55 IST. The docket is append-only (THE_HANDOFF §8.8: "Both dockets are append-only, so the numbers hold").
  - This is not this unit's bytes. The substance of the clause is true of door 4579's report ((4) above).
  - The cure is the hand's: a dated correction line in the docket pointing back to line 84 in place of the in-place edit, and the header citing that line (or "05:41 IST, corrected 05:55 IST").
  - Separately, the line is not on main yet (maker 4602's item 4). A reader of main after this landing finds the cited file without the cited line until the records landing that carries it.
- **A9. The register entry's "(4590 A4) Eight rows rule 14 alone guarded" is nine at this tip.** G-J4-d joins: main's `DOOR-4588.md` now meets rule 13 for `test_worker_seams`, so its GREEN flip is refused by nothing but main's `HEDGED`.
  - Driven: Vk on G-J4-d is green under the new instrument. The row scan printed 9 ids: L-S2, L-S6, L-S7, L-S8, I-1, I-3, I-6, I-11, G-J4-d.
  - The (4589 A2) bullet already names G-J4-d's tests. But a headline count must enumerate its members (§3.3), so the bullet should read "Nine rows … G-J4-d" when the hand appends the entry.
  - The entry's "Commits:" and "Revert:" lines also need both shas, `62749fcc` and `97bd7622`, newest first for the revert, as maker 4602's appendix says.
- **A10. "the door's own build" is looser than the record.** DOOR-4579 calls it "**CI's own interpreter build**": the `actions/python-versions` 3.12.14 tarball that setup-python installs, "the same release artifact CI's tool cache is built from".
  - "the door's own build" is true only as "the door's own copy", and it could be read as a different build.
  - The parenthesis's second half is exact.
  - A later records landing could say "the release artifact CI's tool cache is built from; its byte-equality …". This is not blocking, because the parenthesis now carries the could-not-verify the old "CI's Python 3.12.14" dropped.
- **A11. Carried from above.** A1 (ceiling (a): Ve2iso green under both instruments) and A2 (the hedge lift's narrowing: Vd2iso, and now G-J4-d by A9) stand unchanged in substance.
  - A3, A4, A5 and A6 are cured ((3) above, and check_landing clean at `df55890c`).
  - A7's owed-unit disposition is carried by the register entry's "Disposition" bullet.
  - A7's tree-list point stands, and it is minor.

## Could not verify

- **Duplicate headings.** How the hand's extractor treats this file's two sets of `## BLOCKING`, `## Advisory` and `## Could not verify` headings. I appended rather than edited, per the coordinator's message. The re-check's advisories are numbered on from A8, and the verdict on the last line is the re-check's.
- **Whether main moves before the landing.** It was `df55890c` at 00:28 and 00:32 UTC. A move would need a re-cut and a re-run of check_landing.
- **Everything from the first pass's list still stands:**
  - emulation's effect on OpenSSL;
  - CI's own OpenSSL at test time;
  - whether G-J4-d's three tests drive OpenSSL (I did not run them);
  - the module under CI's Python 3.12 (every run here was the local Python 3.14.3);
  - the full oracle (never run).
- **Why the docket line was edited in place** rather than corrected by a dated line. I read only the commit's subject.

## Cost (re-check)

- **Agents.** One agent (this door, Opus 5.5). No sub-agents.
- **Tokens.** About 55k by this session's context counter (about 14,759,000 at the message and about 14,704,000 at this append). That is a counter reading, not the cost ledger.
- **Wall time.** From 00:28 UTC (the fetch) to 00:32 UTC plus the writing.
- **Docker.** None.
- **Writes.** The throwaway worktree, created, mutated per variant, restored and removed; scratch files under `<session scratchpad>/4589/`; and this append.
- **Slips.** One zsh `$r:e…` modifier slip in a read-only loop (`"$r:exchange/…"` read as a path modifier) printed `fatal: ambiguous argument`. I re-ran the reads differently, and nothing was written.

SAFE

---

## Confirmation at 0f9182a5 (2026-09-26 06:11 IST, 00:41 UTC; the coordinator's message)

*Door 4589 appended this section to its own report; everything above is unchanged. The verdict on the last line of this file is the verdict on `0f9182a5`. I worked in a detached throwaway worktree at `~/Work/.libration-platform-worktrees/door-4589c`, and it has been removed: `git worktree remove` exited 0, and `git worktree list | grep -c door-4589` printed `0`.*

- **The tip.** `git fetch origin` exited 0. `origin/claude/hedge-lift-4602` = `0f9182a5b9a9e8d7282f667a0d9314c9c0f568be`. There are three commits on `origin/main` = `df55890c781f5954432f26716b53dc9af962d1c4` (`62749fcc`, `97bd7622`, `0f9182a5`), and main was unchanged at 00:41 UTC.
- **The diff `97bd7622..0f9182a5`.** `git diff --stat` prints `exchange/CAPABILITY_LEDGER.md | 2 +-`, `1 file changed, 1 insertion(+), 1 deletion(-)`. `--numstat` prints `1 1 exchange/CAPABILITY_LEDGER.md`. The instrument is not touched, no row is touched, and the one line changed is 41, the header's correction. A Python line-by-line comparison of the two blobs (336 lines each) found line 41 alone different. It holds exactly two phrase changes, extracted by `grep -o` from each version:
  - **A10.** "Python 3.12.14 (the door's own build; its byte-equality with CI's tool-cache copy is in door 4579's could-not-verify)" becomes "Python 3.12.14 (in door 4579's words "CI's own interpreter build": the `actions/python-versions` 3.12.14 tarball setup-python installs; its byte-equality with CI's tool-cache copy is in door 4579's could-not-verify)".
    - This is true of DOOR-4579.md:34: "**CI's own interpreter build.** The image carries `python-3.12.14-linux-24.04-x64.tar.gz` from `actions/python-versions` release `3.12.14-31661455385`, which is the tarball setup-python installs".
    - A10 is cured.
  - **A8.** "as the hand recorded it at 2026-09-26 05:41 IST in `exchange/DOCKET-2026-09-26.md`" becomes "as the hand recorded it at 05:41 IST and corrected at 05:55 IST in `exchange/DOCKET-2026-09-26.md`".
    - The correction's time matches `5e74bd0e` (05:55:14 +0530).
    - The evidence branch's docket now records it at its `(05:55 IST)` line (line 93 at the fetched tip; I found it with `grep -n 'corrected in place'`).
    - The citation is true. A8 is cured in this unit's bytes. The in-place docket edit itself is the hand's record, now disclosed there.
    - The line is still not on main until a records landing (maker 4602's item 4 and its "Still standing").
  - **A9** is not in the tree, because the ledger's header states no count of these rows. The corrected register entry text is in maker 4602's report, appended at 06:07 IST, line 404. It reads "Nine rows rule 14 alone guarded at `df55890c` — G-J4-d, I-1, I-3, I-6, I-11, L-S2, L-S6, L-S7, L-S8".
    - That is the same nine ids my row scan printed at `97bd7622`. The rows are unchanged at `0f9182a5`, so the scan stands.
    - Its "Commits:" and "Revert:" lines name the three shas, and the revert is newest first. A9 is cured in the text the hand will append.
- **The module and the counts.**
  - `PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.test_capability_ledger` exited 0 (`Ran 3 tests in 0.609s`, `OK`).
  - The counts output exited 0. Its `diff` against the ledger's `## Counts` block gave `counts_diff_exit=0`, and its `diff` against my `97bd7622` output gave `same_as_97bd_exit=0`. It reads `state GREEN: 59`, `state AMBER: 55` and `state RED: 68`.
- **check_landing.** `python3 <wt>/evals/check_landing.py --base df55890c781f5954432f26716b53dc9af962d1c4 --head HEAD` exited **0**. It printed `check_landing: base df55890c781f  head HEAD  3 commit(s)  2 path(s)`, `trailers: ✓ 3 commit(s)`, `person-data: ✓ clean over 50 added line(s) in 2 file(s)` and `check_landing: ✓ all five checks clean`.
- **Status.** `git status --porcelain | wc -l` printed `0`.
- **A correction to my own A2, pointing back.** A2 (first pass) said "No row at the tip rests on either path." That was true only of GREEN rows. G-J4-d, which is AMBER, rested on `test_worker_seams`'s reconnect tests alone then, and does now. Maker 4602's corrected register text says "no GREEN row" (door 4590's re-check A8), which is the true form.

## BLOCKING

**None.**

## Advisory

- **A12. No new advisory.** A8, A9 and A10 are cured as above.
  - A1, A2 (with its correction above) and A7's tree-list point stand as written.
  - So does the fact that the docket line is not on main until a records landing carries it.

## Could not verify

- The same list as the re-check's. In addition: the corrected register entry lives only in maker 4602's report until the hand appends it at the landing, so its bytes in `exchange/CHECKER_CHANGES.md` are not yet there to verify.

## Cost (confirmation)

- **Agents.** One agent (this door, Opus 5.5). No sub-agents.
- **Tokens.** About 15k by the context counter (about 14,697,000 at the message and about 14,682,000 at this append). That is a counter reading, not the cost ledger.
- **Wall time.** From 00:40 to 00:41 UTC, plus the writing.
- **Docker.** None.
- **Slips.** One zsh `$r:e…` slip in a read-only loop printed `fatal: ambiguous argument`. I re-ran it with `${r}`, and nothing was written.

SAFE
