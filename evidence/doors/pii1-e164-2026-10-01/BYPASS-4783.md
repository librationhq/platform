*Saved by the orchestrator from bypass door 4783 (PII-1's instrument change)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# BYPASS DOOR 4783: PII-1's instrument change (the scanner's pattern, its admission rule and three pins on landed records; rulings 64 and 89)

**The bypass question, one line: NO.** Nothing the guard checks is weakened or skipped, and nothing gains a bypass. The three pins exempt nothing a person could be harmed by.

## Basis
- **Who I am.** Bypass door 4783. I ran as Opus 5.5, as dispatched. My definition pins extra-high effort and the founder asked for high; I cannot read my own effort setting from inside the run. I made none of what I judge: not the plan, the witnesses, the build or the pins. I spawned no agent. I did not read door 4782's verdict.
- **Tips.**
  - Judged: `claude/pii1-e164-build-4768` at `954e5804caff020f2ef7721a5cb966163caf1584`.
  - Base: `aec4670ba83f7613a85f83a33628e2034ffa5c3e`.
  - Also used: the control `985042b86` (the cure without the pins) and the witness tip `e05e66e5`.
  - `origin/main` in W2 now reads `85434a0e`.
  - C at HEAD `ac20fec6`, read only.
- **Read whole:** my brief; the standing door brief; door 4782's brief (for its sources only); the builder's, witness maker's, investigator's and plan door's briefs; the plan; door 4751's report; both makers' reports; THE_HANDOFF §2 and §8 (with 8.8); TESTING_DOCTRINE; `pii.py` at the tip; W1's module.
- **Read in part:**
  - STANDING_AUTHORITY rules 28, 36, 37 and 38, and the :220 amendment;
  - rulings 63, 64 and 89 of 2026-09-24, and ruling 6 of 2026-09-05;
  - CHECKER_CHANGES entries 22 and 23 whole, plus the headings of 1–24;
  - `test_fictional_register.py`: the tables, the scan and its tests;
  - `test_pii.py` :1–200; `check_landing.py` :770–918; `session.py` :2655–2750; migration 0111 :30–108; C's `copy-report.py` :1–70.
- **Where I ran.** In my own detached worktree `<S>/4783/wt` (made from W2, since removed). The tests ran with my worktree first on `PYTHONPATH` (`packages from …/4783/wt/packages/__init__.py`). The database was my own container `spine-intake-test-pg-4783`.
- **Values.** Every probe value was assembled at run time. Output was masked shapes, counts, booleans and paths only. A value-free scan of my scratch afterwards found no real-shaped value (see Closure).
- **Clock:** `date` read `Thu Oct  1 02:18:02 IST 2026` at the start and `02:42:08 IST` at closure.

## 1. Every consumer of the pattern and the rule: what it refused at `aec4670b` and what it refuses at the tip
- **How found.** `git grep` at the tip, walled paths excluded, for `PHONE`, `ALLOWED_PHONE`, `non_fictional_pii`, `addresses_a_person`, `assert_no_person_data`, `PersonalDataInPrompt`, `import pii` and `pii.py`.
- **No consumer's code changed.** `git diff --quiet aec4670b 954e5804 -- evals/ tools/ .github/ packages/spine/notify packages/spine/api packages/spine/understand packages/spine/tests/corpus_harness.py db/` gave exit 0. Only the guard under them moved.

| consumer | reads | at `aec4670b` it refused | at the tip it refuses |
|---|---|---|---|
| The tree scan: `test_fictional_register.py:925-940` (the pii-lint row; CI shards) | each `PHONE` hit, then `ALLOWED_PHONE.search(hit)`, then the `(path, sha256)` pins | any file with a hit that neither contains 555-01xx nor is pinned (1 pin) | any file with a hit that is not wholly a NANP fiction number and is not pinned (4 pins). Strictly more: see §3, and §4's control |
| The scan's planted legs (`:1205-1207`, `:1615`) | same per-hit rule | planted real shapes | the same, plus E.164 |
| `evals/check_landing.py` check 5 (`:903`; the pull request's own `pii.py`; `door.yml`) | `non_fictional_pii` over added lines. Exemptions come from `exemptions():787`, which reads **only `_COMMIT_TRAILER`** | added lines with a base-refused hit | a strict superset. **No `_VERBATIM_RECORD` pin applies.** My run printed `exemptions: 1 row(s)` and `✓ all five checks clean` over 417 added lines |
| `notify/templates.py:402` (value) and `:555` (rendered body) | `non_fictional_pii` | `PersonDataInNotice` on a base hit | a strict superset |
| `api/console_api.py:2056` (operator's typed line) | `non_fictional_pii` | 422 | a strict superset |
| `understand/pipeline.py:1357`, `:1594` | `assert_no_person_data` | `PersonalDataInPrompt`; the card goes to triage | a strict superset |
| `understand/pipeline.py:1131` (entity ids) | `addresses_a_person`, which applies no exemption | Abstained on any shape | a strict superset |
| `tools/session.py:2738` (the pause's checkpoint screen) | `non_fictional_pii` | no push | a strict superset |
| `tests/corpus_harness.py:470` | `non_fictional_pii` | `DefectiveCase` | a strict superset |
| `test_session_tool.py:2549/2584`, `test_check_landing.py:1360` | load the real `pii.py` | as above | as above |
| `exchange/…/gen_cases.py:1013` and `exchange/…/candidate03/pipeline.py:84` (tools and candidates in `exchange/`, not live) | the same functions | as above | a strict superset |
| C's `copy-report.py:28-40` (outside the tree) | per-hit `ALLOWED_PHONE.search` | gate and mark on base-refused hits | a strict superset. `align()` may now refuse to append to a copy landed before the cure (A4). Read, not run |
| `db/migrations/0111` CHECK (`:88-106`) | a POSIX **copy**, not a reader | its shapes | unchanged (immutable); it is now narrower than `pii.py` by the E.164 alternative (A5) |

**Measured, not argued.** I loaded base and tip `pii.py` side by side (`<S>/4783/diff.py` and `exhaust.py`):

| run | strings | base refuses, tip admits (`non_fictional_pii`) | base `addresses_a_person` True, tip False | base `PHONE.search` hit, tip none |
|---|---|---|---|---|
| fuzz, seed 4783 | 1,500,000 | **0** | **0** | **0** |
| exhaustive grammar enumeration | 3,240,000 | **0** | **0** | not asked |

In the enumeration the base refuses 390,458 and the tip 539,635; `addresses_a_person` is True for 722,541 at the base and 816,795 at the tip.

**Why it must be so, in outline.**
- The new alternative is appended last and needs a literal `+` followed by an unseparated run.
  - Every base alternative that starts at `+` needs a separator within four digits.
  - Every digit inside a run after its first has a hex look-behind.
  - So the only base hit the new branch can absorb is the bare ten right after a `+`.
  - That hit becomes `+` plus the ten, and the anchored rule refuses it (its `\+` must be followed by `1`, and a bare ten starts 2–9).
- Every other base hit keeps its exact bytes.
- The anchored rule admits a subset of what the unanchored rule admitted, because its body contains `555[ .-]?01\d\d`.

## 2. The strings the two rules disagree on
**What the base admitted and the tip refuses.** These are counted per hit: every hit the base rule admitted and the tip rule refuses, over the seed-4783 corpus (`classify.py`). Shapes are masked: `<FIC>` is the fiction seven and `d` is any other digit.

| class | hits | typical masked shapes | person reading |
|---|---|---|---|
| (ii) a country code other than +1 before the fiction | 51,870 | `+ddddd-<FIC>`, `+dd(ddd)<FIC>` | right: the register is NANP only |
| (iv) fiction, then a separated 2–4-digit group | 8,539 | `+ddd <FIC> dd`, `+ddd.<FIC> dddd` | over-refusal of fiction, disclosed at `pii.py:110-119` |
| (ii′) `+1` glued to digits that are no area code | 1,784 | `+ddd.<FIC>` | no NANP spelling |
| (v) the bare ten's span moved onto the `+` | 1,003 | `+ddd<FIC>`, `+dd<FIC>d` | over-refusal of fiction, disclosed |
| (iii) fiction, then more digits (includes the old `:183` fixture forms) | 80 | `<FIC>ddd` | right |
| (i) a straddle | 1 | `+d ddd.dddd-d<FIC>` | right |
| other +CC groupings | 1 | `+d-dddd-dd <FIC>` | no NANP spelling |

**Newly seen by the tip, in strings the base admitted.** Counted per hit, only in strings the base did not refuse (`diff.py`):
- 55,986 new E.164 hits, the main class, e.g. `+dddddddd`;
- 717 more glued to a hex letter after them, where the base's bare branch could not match.

**What the tip admits and the base refused: none.** 0 of 1,500,000 and 0 of 3,240,000, and the outline in §1 shows why. The tip does newly *see and admit* fiction E.164 in 1,907 fuzz strings, but the base admitted all of those strings too (it saw nothing in them).

## 3. The three pins: the spans, what they are, and whether pinning is lawful
**Located at the pinned digest** (`pins.py`; every digit masked). None of the three spans is a base hit or overlaps one. Each is a whole match of `\+\d{8,15}` and occurs exactly once in its file. None of the three files changes over the range (`git diff --quiet … -- <the three>` gave exit 0).

| pin | where | shape | digits | what it is |
|---|---|---|---|---|
| `8a59780b` | `research/FORK_SWEEP_RAW.md:447` | `+NNNNNNNNNNN` | 11 | Line: `` *late-cost:* `+NNNNNNNNNNN` vs `(NNN) NNN-NNNN` silently defeats an opt-out ``. The first row's hit is the other spelling of the same number (its digits equal `1` plus the first row's digits). A format-comparison example; area code 555. |
| `7a8e1bad` | `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md:98` | `+NNNNNNNNNNN` | 11 | A door's evidence bullet: `TestClient POST /webhooks/sms/inbound … channel_suppressions=[('+NNNNNNNNNNN',True)]`. A test run's database row read back; area code 555. Only in this file, and added only by `e4e5823f` (#81). |
| `905a4377` | `fix_plan.md:17788` | `+NNNNNNNN` | 8 | `` Scenario: `+NNNNNNNN` texts STOP; nothing is written ``. This value is the first eight characters of the FORK_SWEEP example (a byte-prefix; its one other occurrence sits inside that hit). Both came in the 2026-08-08 fork-sweep commits `9ff518d8` and `7c24316f`. `+1` followed by seven digits is not a complete NANP number. |

**Person-data or fiction/machine?** Fiction by intent, and in one case machine output (a test fixture read back). None is a person's contact:
- all three are `+1555…` with the next digits outside `01`;
- none is in the fiction register;
- each is refused wherever it could matter. At the tip, `non_fictional_pii` gives `['phone']` for each value alone and in a sentence, and `addresses_a_person` gives True. Check 5 applies no pin, so re-adding any of them anywhere, even on another line of the same file, is refused at landing. The pins act only inside the static tree scan, and only for that byte string at that path.

**Lawful to pin rather than edit:** yes.
- `fix_plan.md` is append-only (THE_HANDOFF §2.3). Check 2 enforces this; my `check_landing` run reported `append-only ✓`.
- FABLE-RECORD is a landed record of what a door found.
- FORK_SWEEP_RAW is a verbatim agent transcript whose own opening lines keep it verbatim.
- Ruling 6 of 2026-09-05 refused redacting landed transcripts (`RULINGS_2026-09-05.md:82-83`).
- **Against entries 22 and 23.** Neither concerns a person-data pin; they bear by their form. Entry 23 binds a digest to bytes as their doors judged them: one digest per changed thing, the refusal recorded first, the others unchanged. Entry 22 gives a revert order ("WITH or AFTER … never alone").
  - Here: one digest per newly seen value.
  - The refusal is recorded first: the control at `985042b8` is red on exactly these three, and I reproduced it.
  - The first row is unchanged.
  - The revert order is the pins with or after the cure, never alone. Reverting the pins alone re-reddens the scan; reverting the cure alone leaves three inert rows.
  - So pinning is lawful under ruling 64 on this door's NO. F-1 (the founder's fork) does not trigger.

## 4. The bypass charge: every move, both ends, cross-runs, sabotages
**The moves.** Nothing else moved:
- **`PHONE`:** from three alternatives to four, with `|\+\d{8,15}(?!\d)` appended. Branches 1 and 2 are byte-identical, and branch 3 differs only by the moved closing parenthesis. Every deleted line in `pii.py`, `test_fictional_register.py` and `test_pii.py` is one of:
  - prose;
  - that re-terminated line;
  - the replaced `ALLOWED_PHONE`;
  - the re-terminated last element of the quiet tuple and of the pin-on-pins set.
  No assertion was removed.
- **`ALLOWED_PHONE`:** from unanchored to `\A…\Z`. The new rule admits a subset of what the old one did (§1).
- **`_VERBATIM_RECORD`:** from 1 row to 4. Its pin-on-pins, `test_THE_EXEMPTION_TABLES_HOLD_EXACTLY_THESE_ROWS`, moves from 1 to 4 rows. The test's own rule: "a row is a ruling, and a ruling shows in the diff".
  - Tip minus base is exactly the three rows above; base minus tip is empty (`cross.py`).
- **W2 and W3 forms:** added only.
- **No other instrument moved.** No bound file (`tools/stranger_sources.json` unchanged; 14 files bound, 0 digests off, none of the 7 changed paths bound). No sealed path (0 of the 12 in `SEALED`). No count anchor or allowance.

**Re-measured at both ends, and the control.**
- The pii-lint row at the tip: `[tip-piilint] HEAD=954e5804 dirty=0 exit=0 wall=31.2s` · `Ran 31 tests in 30.836s` · `OK`.
- At `985042b8`, the pins reverted alone: `exit=1` · `Ran 31 tests in 31.054s` · `FAILED (failures=1)`, only `test_every_telephone_number_is_in_the_fictional_register`, naming exactly `['exchange/blind-investigation-2026-09-01/FABLE-RECORD.md', 'fix_plan.md', 'research/FORK_SWEEP_RAW.md']`. No walled path was named.
- **The move equals exactly what the product adds.** In each record the cure newly refuses exactly one hit, and each pin matches exactly one hit.

**Cross-runs, over named files only** (the three records, the two fixture files, `test_pii`, W1, `pii.py`, the map; no tree walk):

| instrument | over base content | over tip content |
|---|---|---|
| base | none refused | none refused |
| tip | `test_lifecycle.py` 9 hits and `test_send_worker.py` 3 | none refused |

- The tip pattern and rule with the base pin table over base content refuse 15 hits in 5 files, the plan's figure.
- Pin-on-pins: the base assertion over the tip table fails; the tip assertion over the base table fails.

**Sabotages.** One hunk each, uncommitted, in my worktree, each restored with `cmp-equal-to-HEAD=True porcelain-empty=True`. The tests run were chosen because none walks the tree: `PiiDetectorTest`, W3, the pin-on-pins, and W1. **W2 was never run under a sabotage.**

| σ | result |
|---|---|
| revert the alternative alone | `PiiDetectorTest` `FAILED (failures=13)` (W4 ×7 plus the raise, W5); W1 `FAILED (failures=2)`, both legs |
| revert the anchor alone | W5 refused side, `FAILED (failures=5)`; **W1 `OK`** (W5 is its only witness) |
| drop `(?!\d)` | W3 `FAILED (failures=1)` (`quiet='+1759236000000000'`) |
| drop `\A` | W5 `[+44 …]` ×2 |
| drop `\Z` | W5 `[the fiction and one digit more]` |
| widen the pins by one row (a fifth row) | pin-on-pins `FAILED (failures=1)` |
| move a pin to another path | pin-on-pins `FAILED (failures=1)` |
| **mine:** the rule admits `+7` beside `+1` | **every run green**: `PiiDetectorTest` 14 `OK`, W3 `OK`, W1 `OK` (A1) |
| **mine:** a four-digit area group | green; admits only `+1` plus 12 digits, which no NANP number has |
| the hex look-behind on the new branch (pattern probe only; never run as W2) | only W2's `Called+…` form goes unseen (A2) |

**The register's bar.** The landing owes one entry under rulings 64 and 89: what changed, why, the control, the ceilings and the revert order. The builder's draft carries most of this; A3 lists what it lacks. It also owes this door's report and door 4782's, and his digest line.

## What a person sees
W1 at the tip, by me: `[tip-W1] HEAD=954e5804 exit=0 wall=22.2s` · `Ran 2 tests in 21.134s` · `OK`. Its assertions, read whole, cover a reporter who types or texts a call-back number in E.164:
- The intake answers `admitted` without echoing the number.
- No prompt reaches the model, and no `ai_runs` row is sealed.
- The beat carries one value-free `PersonalDataInPrompt`.
- The card is in `triage_review`, with a sealed `understand.pipeline_degraded` whose `build_failed` is `PersonalDataInPrompt`.
- No event payload and no ledger response carries the digits.

The person is served by a human rather than the mind: Q-39's ruled fail-safe. Door 4751 showed the emergency floor does not depend on the mind.

## BLOCKING
**None.**

## Advisory
- **A1. One widening of the admission rule has no runnable witness.**
  - The one-hunk σ `\+1` → `\+[17]` in `ALLOWED_PHONE` admits a `+7` number ending in 555-01xx, which is a real-number shape; the base admitted it by containment.
  - It stays green in `PiiDetectorTest`, W3 and W1, because W5's refused side names `+44` as its only foreign code.
  - Cure: one assembled subtest on W5's refused side with a single-digit country code. This is a hypothetical future edit; the unit's own bytes refuse the shape.
- **A2. The disclosed look-behind ceiling (`pii.py:97-102`) has a cheap cure.**
  - W4 is already the "pattern-only leg outside the tree walk" that the comment's upgrade names.
  - Adding `("hex before the plus", f"Called{_REAL_E164}")` to W4 would make that sabotage runnable-red and retire the ceiling.
- **A3. What the register entry lacks** against entries 22 and 23 and the pin-on-pins' own words:
  - (a) the control at `985042b8` as the refusal recorded first;
  - (b) the revert order: the pins with or after the cure, never alone;
  - (c) that check 5 reads only `_COMMIT_TRAILER`, so the (path, digest) ceiling ("the same value … on another line … would pass") is closed at landing time;
  - (d) that the three rows are the hand's under 64 and 89 on this NO, since the test says "a row is a ruling". The digest line should name them so he can strike them (door 4751's A9).
  - Also, `test_fictional_register.py`'s claim "none is an assignable number" is not established by me (see Could not verify). Say what was measured instead, and add that the `fix_plan.md` value is a prefix of the FORK_SWEEP example.
- **A4. C's `copy-report.py` will refuse more than before.** `align()` rebuilds main's landed copies line by line with the current guard. A source line holding a span the cure newly marks will no longer align with a copy landed before the cure, and the tool refuses ("inspect by hand"). That fails safe, not by leaking; the records hand should expect it. Read, not run.
- **A5. Migration 0111's header ("The regexes are `packages/spine/pii.py`'s, translated to POSIX") is now a narrower copy.** It lacks the E.164 alternative. The migration is immutable and plan D-6 is sound, so the register entry should name the drift rather than leave the sentence to be read as true.

## Could not verify
- NANPA's assignment status of area code 555 and of 555 line numbers (no network). "None is an assignable number" stays not established by me. What is established: none of the three is in the fiction register, and each is refused by every runtime guard and by check 5.
- The full oracle and CI on Linux with Python 3.12.
- The tip's scan over `85434a0e` or r17 (door 4782's charge). Not run by me.
- C's `copy-report.py` under the cure: not run.
- W2 itself under any sabotage: not run, by law. The look-behind σ was probed at pattern level only.
- The completeness of the fuzz beyond its grammar. The outline in §1 covers the rest; it is a reading, not a proof checked by machine.

## Closure
- **Container.** `spine-intake-test-pg-4783` is gone (`docker ps -a | grep -c 4783` gave 0). The four dangling volumes on the host were created 2026-09-12 to 09-15, before my window, and are not mine.
- **Processes.** None of mine is running.
- **Scratch worktree.** Removed; `worktree list | grep -c 4783` gave 0.
- **What I wrote.** Only under `<S>/4783/`: scripts, `runs/`, `sigma/*.diff`, and copies of the base and tip `pii.py`.
- **One slip, disclosed.** I extracted the base scanner module to `old_tfr.py`. It carried that module's own two in-tree non-register literals. I never used it, and I removed it. A value-free scan of the rest found nothing.
- **Deviation from the row's command, disclosed.** My runs added `-B` and `PYTHONDONTWRITEBYTECODE` to the pii-lint row's command. That changes no semantics.
- **The harness refused nothing.**

SAFE
NO
