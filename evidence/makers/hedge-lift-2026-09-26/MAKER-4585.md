*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4585: the OpenSSL hedge lifted on door 4579's record (the maker's report)

*Maker 4585 (Opus 5.5) wrote this at 2026-09-26 04:34 IST (23:04 UTC), with the time read from `date -u`. It is a checker change under ruling 64. One commit was pushed to `claude/hedge-lift-4585`. Nothing was landed, no pull request was opened, and no agent was spawned. Scratch files are under the session scratchpad's `4585/` folder (`<session scratchpad>/4585/`).*

## The tip

- **At fetch.** `git fetch origin` exited 0, and `origin/main` was **`7bd83e50b542c469ef678ef7ca67c58366041623`** ("records: part 9 v4 of 2026-09-26 …").
  - `git cat-file -e origin/main:evidence/doors/hedged-linux-run-2026-09-26/DOOR-4579.md` gave `door_on_main=0`, so door 4579's record is on main.
- **The worktree.** `git worktree add -b claude/hedge-lift-4585 ~/Work/.libration-platform-worktrees/hedge-lift-4585 origin/main` printed "HEAD is now at 7bd83e50". I then ran `git branch --unset-upstream`, so the branch can never push to main by default.
- **Main moved before I committed.** `origin/main` became **`2b0e9cea477a742c81649279b324dc31edfcfd34`**: three RLS-probe commits. They touch `evidence/doors/rls-probe-2026-09-25/DOOR-4584.md`, `evidence/makers/rls-probe-2026-09-25/MAKER-4581.md`, `packages/spine/tests/test_rls_probe.py` and `session/HANDOFF_LOG.md`, none of which I touch.
  - While the branch was still uncommitted, I fast-forwarded it with `git merge --ff-only origin/main` ("4 files changed, 802 insertions(+), 22 deletions(-)"). No history was rewritten.
  - I then re-ran the whole battery at `2b0e9cea`. The results are identical to the run at `7bd83e50`, and the logs of that first run are kept in `4585/at-7bd83e50/`.
- **The commit is built on `2b0e9cea`.**

## The instrument diff, explained (`packages/spine/tests/test_capability_ledger.py`, +27 −15)

1. **`HEDGED` is emptied**, as `HEDGED: dict[str, str] = {}`.
   - The name is kept, and so is the mechanism (`_hedge` and rule 14 in `_check_row`). A future hedge is one entry.
   - The comment above it now says:
     - a new hedge is one entry (`path[::Class::test]` mapped to the door's could-not-verify, in its words);
     - `HEDGED` is empty since door 4579's record, and the comment names that record's path;
     - the five witnesses ran green at its tree `e04556f5` at OpenSSL 3.0.13 (`3.0.13-0ubuntu3.15`, the runner readme's package string) on ubuntu 24.04 with Python 3.12.14, and the published CLI ran by hand GREEN;
     - `test_worker_seams` has gained two tests since then (G-J4-d's), and that run did not include them.
   - A **`ponytail:`** line names the residue and its upgrade path: "that run was the amd64 userland under emulation on an arm64 host (its A2: "I did not measure it"), and no CI log prints CI's own OpenSSL; upgrade: the sealed workflow prints `openssl version` on native x64 (the founder's act), and a door reads it."
2. **`_OPENSSL` is removed.** Nothing else reads it: `git grep -n -w -e HEDGED -e _OPENSSL` outside `evidence/` finds it only in this module.
3. **Rule 14's self-check plants the hedge in memory.** This is needed because emptying `HEDGED` leaves rule 14's two planted lies unrefused (the red is pasted below).
   - One import: `from unittest import mock`.
   - One constant beside `_HEDGED`/`_THIRD_PARTY`: `_PLANT_HEDGE`, the lifted hedge's two shapes. One key is a test by name (`_HEDGED`); the other is a module-wide key (`tests/test_third_party_verifier.py`).
   - One decorator, `@mock.patch.dict(HEDGED, _PLANT_HEDGE)`, on `test_the_SELF_CHECK_every_planted_lie_is_refused_by_name` only.
   - `patch.dict` restores `HEDGED` afterwards. Measured: after that test runs, `HEDGED == {}` and the ledger test passes in the same process.
4. **`IDS_PINNED` advances from `(204, "091c08d2…")` to `(212, "d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4")`.** That is the id file's 212 lines at `7bd83e50`, computed by the module's own `_pin(IDS.read_text())`. The ids file is unchanged at `2b0e9cea`. The pin's two comments now read "212 … 7bd83e50" in place of "204 … 574820f9".
5. **Nothing else in the instrument changed.** The rule list, the ceilings (a)–(g), the checks, `LIES` and `PLANTED` are byte-identical.

## The rows moved

The brief identified the rows by the sentence "Every witness drives the published verifier's OpenSSL path, which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x". **Only J-2, J-3 and J-4 carry it verbatim** (J-5 carries it without the word "path"), and all four keep AMBER for other reasons. **No row that the hedge alone held AMBER carries that sentence.** Their hedge is worded differently, and M-2's cure `f1aacb02` is the commit that moved seven of them from GREEN to AMBER.

So I applied the brief's rule ("decide per row by reading it") to **every row whose text states the hedge as current: sixteen rows.**
- Twelve rows name "doors 4506 and 4510".
- L-S8 says "Doors could not verify … CI's OpenSSL 3.0.x".
- I-11 says "The P-doors could not verify CI's OpenSSL 3.0.x".
- L-S5 says "because it is `HEDGED`", and G-J4-d says "its module is HEDGED". Both would be false once `HEDGED` is empty.

**How each row was edited.** Only the could-not-verify words were replaced, by ". " plus the brief's sentence S. The lead-in was kept (e.g., "Every witness drives the published verifier's OpenSSL path"), because S has no subject of its own and the lead-in is the row's other text. For I-11 the hedge was a whole sentence, and it was replaced whole.

**Where door 4579's run did not include one of a row's witnesses, the row now names it** ("That run did not include `…`"). Without that, S would promote a hedge (§3.17). A script checked all sixteen rows against the run's set (`4585/08-coverage-check.log`: 16 of 16 OK). Door 4579's report was added to all sixteen rows' evidence.

| id | before | after | reason kept (AMBER), in the row's own words |
|---|---|---|---|
| L-S1 | AMBER | **GREEN** | — |
| L-S3 | AMBER | **GREEN** | — |
| L-S4 | AMBER | **GREEN** | — |
| I-5 | AMBER | **GREEN** | — (its `test_worker_seams` witness stays "also isolated (doctrine §8.7)") |
| R-S8.egress | AMBER | **GREEN** | — |
| R-S8.tamper | AMBER | AMBER | Its `test_journey_5_verifier_establishes` witness was added by `94a280e3` after the hedge. It was not in door 4579's run, and no evidence of this row holds a line that rule 13 reads as its green run (see "What I did not do", item 3). |
| R-S8.truncation | AMBER | AMBER | The same as R-S8.tamper. |
| L-S8 | AMBER | AMBER | "All of this runs under the local test authority only (the production signer is G-I-6g). Doors could not verify a real TSA" |
| I-11 | AMBER | AMBER | "The public mirror's sync is G-J5-c" (G-J5-c is RED). The map's I-11 is "The published verifier and its public mirror", with "the mirror's sync is **NOT ESTABLISHED**" (`exchange/investigations/capability-map-INV-4526.md:255`, `:403`). |
| J-1 | AMBER | AMBER | "The member cannot follow up: no member route reads a report back" |
| J-2 | AMBER | AMBER | "Ten console acts have no screen" |
| J-3 | AMBER | AMBER | "It runs over the fake wires in tests only. A running process wires no provider … There is no reply path" |
| J-4 | AMBER | AMBER | "A database restart under a standing worker is not recovered … A send crash, a reaper, a dead-letter, a watcher on the mark and a restore are not built" |
| J-5 | AMBER | AMBER | "The as-of question cannot be asked (AC-9)" |
| G-J4-d | AMBER | AMBER | "the witness is a real worker process whose mark is read back by SQL (no §2 artifact)"; "a half-open socket is not detected (the ponytail ceiling)". Its two tests were not in the run: they landed after `e04556f5`. |
| L-S5 | GREEN | GREEN | Text only. "is listed but not counted, because it is `HEDGED`" becomes "is listed. S. That run did not include `test_console_dispatch`". |

**Rows moved: 5 to GREEN, 0 to other states.** Ten rows keep AMBER with the text changed, and L-S5 keeps GREEN with the text changed: 5 + 10 + 1 = 16.

**Why the five are GREEN.**
- M-2's cure `f1aacb02` moved each of them GREEN → AMBER with only the hedge sentence and DOOR-4510 added. I read this from `git show f1aacb02 -- exchange/CAPABILITY_LEDGER.md`: the rows' other text is identical to what they had when GREEN.
- Every witness of each of the five was in door 4579's run, and existed at `e04556f5` (`grep -c "def <test>("` = 1 for each at `e04556f5`).
- Rule 13 is met by their earlier doors (4470, 4522, 4454, 4510), not by DOOR-4579. The module's own `_ran_green` reads DOOR-4579 as a green run of **none** of the five modules, because its result lines do not name the module on the same line. DOOR-4579 is cited for the OpenSSL fact.

**The code has not changed between the door's tree and the tip on the OpenSSL path.** `git diff --numstat e04556f5 2b0e9cea` over `verifier/`, `packages/spine/proof/`, `packages/spine/store/` and the five hedged modules shows two changes:
- `129 0 packages/spine/tests/test_worker_seams.py`: G-J4-d's two tests.
- `18 1 packages/spine/worker.py`: G-J4-d's `if conn.closed: raise psycopg.OperationalError`. It is not on the OpenSSL path, and I read the diff.

**The header.** I added a dated correction line (new line 41) under the paragraph it corrects, "…so the hedge stands until a door records one." That paragraph is line 39 at this tip; the brief said line 37, and door 4579 cited :37 at `e04556f5`, before part 9 added two lines above it. The correction line carries no `|`, fence or colon-dash run. Its text is in the commit. It carries door 4579's A2 hedge in the door's own words ("I know of no mechanism by which emulation would change `openssl ts` results, but I did not measure it"), and enumerates the sixteen rows as 5 + 10 + 1. The paragraph at lines 32–39 is byte-identical.

## The counts, before and after

Each block is the module's own output (`PYTHONPATH=<worktree> python3 -m packages.spine.tests.test_capability_ledger`). The block in the ledger was pasted from that output by `4585/paste_counts.py`. `diff` of the ledger's block against the module's output exits 0.

Before, at `7bd83e50`:
```
rows: 212
class loop: 16
class ac: 72
class journey: 25
class integration: 19
class refusal: 63
class scope: 17
state GREEN: 54
state AMBER: 60
state RED: 68
state WAITS-FOUNDER: 12
state SCOPE-PHASE-2: 12
state SCOPE-PHASE-4: 2
state SCOPE-PHASE-5: 3
state SUPERSEDED: 1
```
After, at `491ae2d9`:
```
rows: 212
class loop: 16
class ac: 72
class journey: 25
class integration: 19
class refusal: 63
class scope: 17
state GREEN: 59
state AMBER: 55
state RED: 68
state WAITS-FOUNDER: 12
state SCOPE-PHASE-2: 12
state SCOPE-PHASE-4: 2
state SCOPE-PHASE-5: 3
state SUPERSEDED: 1
```

## Red first, pasted

These are the lines of `4585/battery.log`, from `zsh 4585/battery.sh` at base `2b0e9cea`. Each variant was applied to the worktree's two files, run, and then restored. The final bytes were re-hashed after each restore, and a failed restore exits 9. It never did: `battery exit=0`.

```
final ledger b5879add1bf7bf4f instrument fc0cdbbfdea299b3
== a-old-instrument-new-ledger: exit=1
  L-S1: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
  L-S3: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
  L-S4: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
  I-5: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
  R-S8.egress: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
Ran 3 tests in 0.558s
FAILED (failures=1)
== b-new-instrument-new-ledger: exit=0
Ran 3 tests in 0.541s
OK
== c-hedged-empty-no-plant: exit=1
AssertionError: False is not true : GREEN resting only on a witness a door could not verify: not refused — got []
AssertionError: False is not true : A14 GREEN resting only on a third party's witness: not refused — got []
Ran 3 tests in 0.572s
FAILED (failures=2)
== d-sigma1-rule14-off: exit=1
AssertionError: False is not true : GREEN resting only on a witness a door could not verify: not refused — got []
AssertionError: False is not true : A14 GREEN resting only on a third party's witness: not refused — got []
Ran 3 tests in 0.563s
FAILED (failures=2)
== e-sigma2-module-key: exit=1
AssertionError: False is not true : A14 GREEN resting only on a third party's witness: not refused — got []
Ran 3 tests in 0.553s
FAILED (failures=1)
state GREEN: 58
state AMBER: 56
== f-one-row-back-to-amber: exit=0
Ran 3 tests in 0.536s
OK
== g-witness-deleted: exit=1
  L-S1: GREEN with no witness
Ran 3 tests in 0.532s
FAILED (failures=1)
== h-final-again: exit=0
Ran 3 tests in 0.560s
OK
```

What each variant was:

| variant | what it ran | result |
|---|---|---|
| (a) | The instrument's old bytes (`git show origin/main:…`, `HEDGED` intact) on the new ledger | Rule 14 refuses the five GREEN rows: red. |
| (b) | My bytes | Green. |
| (c) | `HEDGED` emptied without the plant (the decorator removed) | Rule 14's two self-check lies go unrefused: red. This is why the self-check changed. |
| (d) | σ1: rule 14 switched off in `_check_row` | Red. |
| (e) | σ2: `_hedge` stops treating a module-wide key as covering its tests | Red on A14. So the plant has teeth for both shapes. |
| (f) | R-S8.egress moved back to AMBER by hand, with the counts regenerated (58/56) | Green: no rule refuses a lawful AMBER. |
| (g) | L-S1's only witness deleted | "GREEN with no witness": red, so the existing teeth stand. |
| (h) | The final bytes, re-run | Green. |

**An earlier red that changed a decision.** My first draft moved R-S8.tamper and R-S8.truncation to GREEN too. The old instrument then printed these lines beside the five rule-14 refusals (copied from the command's printed output in this session; `01-…log` was later overwritten by the re-run):
```
  R-S8.tamper: GREEN evidence shows no green run of `test_journey_5_verifier_establishes` (a line naming it beside `OK`, `Ran N tests`, `rc=0` or `all OK`)
  R-S8.truncation: GREEN evidence shows no green run of `test_journey_5_verifier_establishes` (a line naming it beside `OK`, `Ran N tests`, `rc=0` or `all OK`)
```
Rule 13 refuses them independently of the hedge, so they stay AMBER.

## The runs

| command | exit | verbatim result line(s) |
|---|---|---|
| `git -C "<repo>" fetch origin` | 0 | `origin/main` = `7bd83e50b542c469ef678ef7ca67c58366041623`; `door_on_main=0` |
| `PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.test_capability_ledger`, at the base, before any edit | 0 | `Ran 3 tests in 0.606s` / `OK` |
| `python3 4585/edit_ledger.py <wt> "2026-09-26 04:30 IST"`, where the label was read from the clock in the same command | 0 | `edited 16 rows; correction after line 39` |
| `python3 4585/paste_counts.py <wt> 4585/counts-final.txt` | 0 | `counts block replaced` |
| `python3 4585/edit_instrument_step_b.py <wt>` | 0 | `step B applied` |
| `python3 4585/edit_instrument_step_c.py <wt>` | 0 | `step C applied (6 hunks)` |
| the no-leak check (`4585/07-no-leak.log`) | 0 | `ok: True HEDGED after the self-check: {}` |
| the coverage check (`4585/08-coverage-check.log`) | 0 | `rows citing door 4579: 16`, 16 lines ending `OK` |
| `git -C <wt> merge --ff-only origin/main` | 0 | `4 files changed, 802 insertions(+), 22 deletions(-)` |
| `zsh 4585/battery.sh` at `2b0e9cea` | 0 | the battery pasted above |
| `git -C <wt> commit -q -F 4585/commit-msg.txt` | 0 | HEAD = `491ae2d990ea5fca4bb198e42f6230bb5a20b7ad` |
| `python3 <wt>/tools/archmap.py --check`, at HEAD | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| `python3 <wt>/evals/check_landing.py --base origin/main --head HEAD`, with `origin/main` = `2b0e9cea` (an ancestor of HEAD, exit 0) | 0 | `check_landing: ✓ all five checks clean` |
| `python3 <wt>/evals/check_landing.py --base origin/main --head HEAD > … 2>&1 \|\| exit 1; git -C <wt> push origin claude/hedge-lift-4585:claude/hedge-lift-4585` | 0 | ` * [new branch]        claude/hedge-lift-4585 -> claude/hedge-lift-4585` |
| `git -C <wt> ls-remote origin refs/heads/claude/hedge-lift-4585` | 0 | `491ae2d990ea5fca4bb198e42f6230bb5a20b7ad	refs/heads/claude/hedge-lift-4585` |
| `git -C <wt> status --porcelain \| wc -l` | 0 | `0` |

- **The push was gated on the checker's own exit status.** The checker ran as its own command, and `|| exit 1` stood before the push. No pipe was involved.
- **No container was used.** No docker command was run.
- **No other test module was run.** The change edits no SQL.

**Files changed:**

| file | lines | numstat vs `2b0e9cea` | sha256 (16 hex, of the committed blob) |
|---|---|---|---|
| `exchange/CAPABILITY_LEDGER.md` | 336 | +20 −18 | `b5879add1bf7bf4f` |
| `packages/spine/tests/test_capability_ledger.py` | 1270 | +27 −15 | `fc0cdbbfdea299b3` |

**The commit:** `491ae2d990ea5fca4bb198e42f6230bb5a20b7ad`, subject `ledger: the OpenSSL hedge lifted on door 4579's record; HEDGED emptied; the ids pin advanced`. Its trailers are contiguous, as `git interpret-trailers` parses them:
```
Landing-Basis: unattended · rulings 64 89 99 110 · exchange/RULINGS_2026-09-25.md at 7bd83e50
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: https://claude.ai/code/session_01MFUVHVfGpZ7YgBvUT5U49C
```
**The branch pushed:** `claude/hedge-lift-4585` at **`491ae2d990ea5fca4bb198e42f6230bb5a20b7ad`**.

**Revert:** `git revert 491ae2d990ea5fca4bb198e42f6230bb5a20b7ad`. On a re-cut, revert the landed sha instead.

## The register entry text (for `exchange/CHECKER_CHANGES.md`, appended by the hand at the landing)

```
## 5 · 2026-09-26 — the OpenSSL hedge lifted on door 4579's record: `HEDGED` emptied, rule 14's self-check planted, the ids pin advanced (rulings 64, 89, 99, 110)

- **What changed:** `packages/spine/tests/test_capability_ledger.py` — `HEDGED` is empty (its mechanism, `_hedge` and rule 14, kept; a new hedge is one entry), its comment naming door 4579's record and, as a `ponytail:` ceiling, its residue; `_OPENSSL` removed (nothing else read it); rule 14's self-check plants the lifted hedge's two shapes (one test by name, one module-wide key) in memory with `mock.patch.dict` on the one self-check method, so its two lies are still refused; `IDS_PINNED` advances from (204, `091c08d2…`) to (212, `d32f7bb4…`), the id file at `7bd83e50`. `exchange/CAPABILITY_LEDGER.md` — sixteen rows that named the hedge: five AMBER → GREEN (L-S1, L-S3, L-S4, I-5, R-S8.egress); ten keep AMBER for their own reasons (L-S8, I-11, J-1, J-2, J-3, J-4, J-5, G-J4-d, R-S8.tamper, R-S8.truncation); L-S5 stays GREEN; each row's could-not-verify words replaced, door 4579's report added to its evidence, and the witnesses that run did not include named; a dated correction under the header's hedge paragraph; the counts regenerated (GREEN 54 → 59, AMBER 60 → 55).
- **Why:** door 4579's record (`evidence/doors/hedged-linux-run-2026-09-26/DOOR-4579.md`, landed in records part 9) — the five `HEDGED` witnesses green at OpenSSL 3.0.13 (`3.0.13-0ubuntu3.15`) on ubuntu 24.04 with Python 3.12.14 at its tree `e04556f5`, each alone and together (`Ran 58 tests in 285.381s`, `OK`), and the published CLI by hand GREEN: the record the header said the hedge waited for.
- **Red first (the maker's report):** the old instrument on the new ledger refuses L-S1, L-S3, L-S4, I-5 and R-S8.egress by rule 14; `HEDGED` emptied without the plant leaves rule 14's two self-check lies unrefused; σ1 (rule 14 off) and σ2 (a module-wide key no longer covering its tests) each red the self-check; a moved row back to AMBER is green; a moved row's witness deleted is red.
- **Commits:** `491ae2d9` (maker 4585, Opus 5.5; branch `claude/hedge-lift-4585`, on main `2b0e9cea`).
- **The doors:** [the hand fills: the ordinary door; the bypass door, charged only with "does any check weaken, skip or acquire a bypass?"].
- **Disclosed ceilings:** the run was the amd64 userland under emulation on an arm64 host (door 4579's A2: "I did not measure it"), and no CI log prints CI's own OpenSSL; a native x64 run needs the sealed workflow to print `openssl version` (the founder's act) — the module's `ponytail:` line names it. `HEDGED` stays hand-kept (ceiling (e)): a witness on the same path that no door ran at CI's OpenSSL is not refused by rule 14 (the journey rehearsals never were in it; the rows say which witnesses that run did not include). Rule 13 does not read DOOR-4579 as a green run of any module; the five GREEN rows meet rule 13 through their earlier doors (4470, 4522, 4454, 4510).
- **Revert:** `git revert 491ae2d9` (on a re-cut, the landed sha).
- **Digest:** [the hand fills].
```

## What the brief asked that I did not do, or did differently, and why

1. **The row predicate.** The brief named the sentence "Every witness drives the published verifier's OpenSSL path, which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x".
   - It is verbatim in J-2, J-3 and J-4 only, and all three keep AMBER.
   - I applied the brief's rule to all sixteen rows whose text states the hedge (the variants are listed in "The rows moved").
   - This widens the brief's literal set. I did it because a literal reading would lift the hedge in the instrument while leaving thirteen rows saying it stands. The orchestrator may prefer another scope; each row is its own hunk.
2. **"Replace the hedge sentence by S."**
   - I replaced the could-not-verify clause and kept each row's lead-in. For I-11 the whole sentence was replaced.
   - Where the run did not cover a witness, I added "That run did not include `…`". Without it, S would claim a run the door did not make.
   - G-J4-d cannot take S truthfully, because its two tests were not in the run. It reads instead: "its two tests were not in door 4579's recorded run (they landed after its tree `e04556f5`)".
3. **R-S8.tamper and R-S8.truncation stay AMBER, although the hedge was their only reason at M-2's cure.**
   - Both now list `test_journey_5_verifier_establishes` (added by `94a280e3` while they were AMBER). Rule 13 refuses GREEN without a green-run line for it (pasted above).
   - No door report reads green for it by rule 13's scan, and that includes journey 5's own DOOR-4549.
   - The only tracked lines rule 13 reads as its green run are `evidence/investigations/for-the-co-founder-2026-09-25/HAND-RUNS.md:11` and `…/INV-JP-4.md:88`. Neither is a door report, and the header's GREEN definition asks for "a tracked door report". I did not cite them.
   - **The cure, for the orchestrator to dispatch:** a door records `test_journey_5_verifier_establishes` green by name, and then a data landing moves the two rows.
4. **"Nothing else in the instrument changes."**
   - I also changed the self-check: one import, one constant and one decorator. Emptying `HEDGED` alone makes the module red (variant (c)) and leaves rule 14 with no witness.
   - I also changed the two pin comments' numbers.
5. **"Correct line 37 of the header."** The corrected sentence is line 39 at this tip, so the correction line sits after it, at line 41.
6. **I-11 kept AMBER**, on the map's "mirror's sync NOT ESTABLISHED" and the row's G-J5-c pointer. This is a conservative reading and can be reversed by one hunk.
7. **L-S5 and G-J4-d were edited.** They do not carry the hedge sentence, but their text would have been false once `HEDGED` is empty.
8. **G-A15-b was left untouched.** It says the witnesses' openssl path is one "which the HEDGED pin does not list", and that is still true. Its AMBER reason (one door, cited without a re-run) stands. It is flagged here for a door's reading.
9. **The header's list of "the trees the cited doors ran" does not gain a bullet for door 4579.** The correction line names its tree `e04556f5` instead, so the header is appended to and not edited mid-list.
10. **The trailer.** I used the brief's `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`, as the RLS makers' commits on main do. The harness's attribution reminder suggested the form with "(1M context)" added.
11. **Not established:**
    - whether emulation changes any OpenSSL result (door 4579 did not measure it, and neither did I);
    - CI's own OpenSSL at test time;
    - whether the witnesses door 4579 did not run (the journey modules, `test_notice_page`, `test_console_dispatch`, the process-entry test, G-J4-d's two tests) behave the same at CI's OpenSSL;
    - whether each of those actually drives OpenSSL. I kept each row's own claim.
12. **The worktree stays** at `~/Work/.libration-platform-worktrees/hedge-lift-4585`. The brief did not ask for its removal, and it is clean.

## Cost

- **Agents.** One: this maker, Opus 5.5. No sub-agents.
- **Tokens.** About 280k, read from this session's context counter (15,000,000 at start, about 14,722,000 before this report). That is a counter reading, not the cost ledger.
- **Docker.** No container, and no docker command.
- **Wall time.** Fetch at 22:47 UTC, report at 23:04 UTC plus the writing.
- **Deliberately not done.** No other test module was run, because the brief allows only the ledger module, the map check and the landing checker.
