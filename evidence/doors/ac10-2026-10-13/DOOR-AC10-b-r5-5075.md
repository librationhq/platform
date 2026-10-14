*Saved verbatim by the orchestrating hand from door 5075's round-5 SubagentHandback message (DOOR-AC10-b round 5: the ruling-64(b)/89/235 and ruling-123 door over AC-10's round-5 delta `f2ae64dbd..b999170f4`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 14:10 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5075, round 5: rulings 64(b)/89/235 and 123 over AC-10's round-5 delta `f2ae64dbd..b999170f4` (three commits) on `claude/ac10-crash-5021`. Record and delta only. Report-only.

**Verdict: SAFE.** My round-4 A1 is cured: 0129's two refusals now carry names, and the catch matches the name, not the words. My round-4 sabotage, a foreign trigger whose sentence merely contains either phrase, is now counted `refused_other`. Door 5074's two round-4 advisories are cured as well. All four of the maker's sabotages and the harness red reproduce. Ruling 123 is not engaged. Three advisories, none blocking.

**What I measured first.** I read the clock with `date`: 13:51:48 IST at the start, 14:08:58 IST at the close.
- W HEAD was `b999170f4f766ccdf8e695259e7e35e113ec29af` at start and close. `status --porcelain --ignored | wc -l` gave `0` both times.
- H showed the hand's five dirty entries, unchanged. Containers named 5075: `0` at start and close.
- I read the maker's round-5 report, my round 4 (`floors/DOOR-AC10-b-r4-5075.md`, ending `SAFE`) and door 5074's round 4 (`floors/DOOR-AC10-a-r4-5074.md`, `SAFE`; its A-r4-1 and A-r4-2).
- I exported `b999170f4` and `f2ae64dbd` with `git archive … ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. The walled-name count was `0` for each. I opened no walled path, and every write went under `…/scratchpad/5075/r5/`.
- The numstat equals the hand's: 8/2 harness, 13/2 0129, 69/0 register, 44/22 `send.py`, 100/9 the harness module, 4/0 `test_migrations.py`.

## Item 1 — my A1, cured by name

**The 0129 diff.** `git diff f2ae64dbd..b999170f4 -- db/migrations/0129*`:
- The header gains (d), 9 lines.
- The two removed lines are exactly each RAISE's closing line: `coalesce(notice.state, 'not visible to this writer');` and `'record', NEW.delivery_id;`. Each is re-written without its `;`, followed by `USING ERRCODE = '23514', CONSTRAINT = 'delivery_resend_is_live';` (:270) or `… 'delivery_resend_is_once';` (:283).
- No header line was removed, and both sentences are unchanged.

**The maker's checks, confirmed.**
- `git ls-tree --name-only a2eed0dfb db/migrations/ | grep -c 0129` gives `0`: 0129 has never landed.
- The matrix's `_law()` (`test_delivery_receipt_matrix.py:133–135`) splits on the first `AS $$` and the first `$$;`. That first body is `delivery_moves_are_lawful`: it contains no `delivery_resend_is`, and it is **identical** at both tips.
- The two names appear only in 0129, `send.py`, the harness module and `test_migrations.py`.

**Live probe** (`r5/tools/probe6.py`, a fresh tip database in `spine-intake-test-pg-5075`; every case rolled back, the row `('outcome_ambiguous', 0)` before and after, the temporary function gone afterwards). All cases ran through `reconcile_ambiguous` except n1 and n2, which are direct UPDATEs.

| case | result |
|---|---|
| n1: direct resend, notice expired | REFUSED `CheckViolation` sqlstate=23514 constraint=`delivery_resend_is_live` |
| n2: direct resend, a seal already names the row | REFUSED `CheckViolation` 23514 `delivery_resend_is_once` |
| a: 0129's once refusal in the reconcile (forged seal) | `{'refused': 1}`, one WARNING with the delivery id and the sentence |
| c1: foreign plain RAISE containing "may still be served" | **`{'refused_other': 1}`**, ERROR line, row untouched |
| c2: foreign plain RAISE containing "already resent on ambiguity once" | **`{'refused_other': 1}`**, ERROR |
| c3: foreign 23514 with a name of its own (`door5075_own`), containing a phrase | **`{'refused_other': 1}`**, ERROR |
| c4: foreign plain RAISE with neither phrase | `{'refused_other': 1}`, ERROR (door 5074's A-r4-1: counted, the loop goes on) |
| c5: foreign 23514 raised under 0129's own name `delivery_resend_is_once` | `{'refused': 1}`, WARNING (A1) |
| c6: foreign 23505 | `RAISED UniqueViolation`: other error classes still propagate |
| r: "fills once" on the reconcile path (the row's receipt stands in for a forged one; the list holds the real one) | `{'refused_other': 1}`, ERROR "…: the provider receipt is what a carrier answer is matched against…", row untouched |

No log line in any case carries the row's `recipient_ref` or `endpoint`: `False`.

## Item 2 — door 5074's A-r4-1, as a bypass question

**Is any refusal a person is owed on the reconcile path now counted instead of raised? No, not in product operation.**
- The only product writes into `outcome_ambiguous` are `sending → outcome_ambiguous`, at `send.py:1055` (the drive) and `:1802` (`mark_ambiguous`). I grepped every `to="outcome_ambiguous"` and `SET state` in `packages/spine`; `ride_back.py:724` writes another table.
- A row at `sending` has no receipt and no accept moment. So "fills once" (0071's receipt guard, restated in 0089's text) and "not a second accept" can fire on the reconcile only after a writer forged a value.
- The honest-state edge guard (`0129:236`) cannot fire either: the reconcile moves only to `_ACCEPT_STATE[channel]` (channel-checked in the schema), and the resend is an edge.
- Every such refusal therefore needs a tamper or a code bug.
- Measured, the refused row is left exactly as it was: the transaction rolls back; the row read `('outcome_ambiguous', 0, …)` after each case.

**Does counting a foreign 23514 hide a schema violation a human should stop the worker for? No.**
- It is said at ERROR on every beat, with the delivery id and the guard's sentence, and counted `refused_other` in the beat line.
- Stopping the loop, which was round 4's behaviour, starved every person after the row.
- I also measured a foreign **table CHECK** on the resend path (`ALTER TABLE … ADD CONSTRAINT door5075_chk CHECK (state <> 'queued') NOT VALID`, rolled back, `r5/tools/probe7.py`):
  - the raw error is 23514, constraint `door5075_chk`, and its `message_detail` **carries the endpoint and recipient_ref (`True`)**;
  - the reconcile gives `{'refused_other': 1}`, and the ERROR line logs only `message_primary` (`new row for relation "delivery_projections" violates check constraint "door5075_chk"`), carrying neither (`False`).
- Logging `message_primary` alone is what keeps "records, never people" true for the widened catch (A2).

**The residue, graded: named and acceptable, tamper-only.**
- A `refused_other` row is never a closed channel: `_EXHAUSTED` needs `attempt_count > 1` or a seal. So a person whose every other channel closed gets no task from it.
- It needs a forged receipt or a code bug, and the `ponytail:` at the catch names its upgrade: the refused row counts as a closed channel.
- I did not re-measure the maker's `PROBE ([], {'email': ('dispatched', True, 1), 'sms': ('outcome_ambiguous', True, 1)})`.

## Item 3 — rulings 64(b)/89/235: the checker moves

**The AST, round-4 tip → round-5 tip.**
- `test_migrations.py`: 10 tests and 34 calls on both sides, markers 0 → 0. Only comments change.
- `test_ac10_crash_replay.py`: tests 16 → **17**, calls 66 → 73, markers 0 → 0.
  - Removed (only these): `assertRaises(RaiseException)` and `assertIn('fills once', str(foreign.exception))` in part 2 of `test_a_REFUSAL…`.
  - Replaced by: the later person reached (`{'sms': 'queued', 'email': 'queued'}`); the exact difference `{…, 'reconciled': 1, 'refused_other': 1, 'resent': 2}`; `assertLogs(…, level='ERROR')` with a line carrying the forged row's id and "fills once"; and the forged row left `('outcome_ambiguous', 'SM-forged-<id>')`.
  - The new witness `test_a_FOREIGN_refusal_is_known_by_its_NAME_never_by_its_WORDS` adds four calls.
- **Registered.** The before and after, with the refusal first, are at CHECKER_CHANGES.md:824–832. The helpers `_as` and `_tamper` are widened from `psycopg.errors.RaiseException` to `(CheckViolation, RaiseException)` (:833); the diff shows exactly those two `except` lines plus the import. No assertion on the sentences moved.

**The four sabotages, reproduced in a copy of the export and restored (`cmp` 0).**
- (i) The phrase match put back in place of the name, run on the name witness: `FAILED (failures=4)`, each `AssertionError: {… 'refused': 2, 'refused_other': 0} != {… 'refused': 0, 'refused_other': 2}`, `Ran 1 test in 17.871s`.
- (ii) `CONSTRAINT = 'delivery_resend_is_once'` removed from 0129, run on `test_a_REFUSED_row…`: `AssertionError: {… 'refused': 0, 'refused_other': 2} != {… 'refused': 2, 'refused_other': 0}`, `Ran 1 test in 19.330s` / `FAILED (failures=1)`.
- (iii) The foreign refusal's per-row catch removed (`raise` in the `else:`): `AssertionError: {'email': 'outcome_ambiguous', 'sms': 'outcome_ambiguous'} != {'sms': 'queued', 'email': 'queued'}`, `Ran 1 test in 17.891s` / `FAILED (failures=1)`.
- (iv) The ERROR line removed: `AssertionError: no logs of level ERROR or higher triggered on packages.spine.notify.send`, `Ran 1 test in 18.405s` / `FAILED (failures=1)`.

## Item 4 — door 5074's A-r4-2: the harness probe

- The probe at `apply_harness.py:1925` is `psql(resent + "DELETE FROM " + seal + "; ROLLBACK;", tenant=TENANT, user="spine_app", expect_fail=True, named="permission denied")`.
- The harness's `psql()` (`:178–199`) raises `✗ EMPTY WITNESS…` whenever `named` is not a substring of stderr. `named="permission denied"` is also used at `:613`, `:639` and `:687`, so the cited-name check alone would not notice this probe being removed, as the maker says.
- **Red, reproduced.** I appended `GRANT DELETE ON spine.event_staging TO spine_app;` to 0129 in my copy and ran the harness (`python3 -I -B`, `spine-scratch-pg-5075`): exit 1, `✗ EMPTY WITNESS: refusal came from something other than 'permission denied' (as spine_app):` / `ERROR:  resend_seal_immutable: a delivery.resent_on_ambiguity seal is what the once-bound reads — it is never deleted…`. The probe reaches the DELETE, and the guard answers once the privilege no longer refuses first.

## Item 5 — ruling 123

- `git diff --name-only f2ae64dbd..b999170f4` lists 6 files. Its intersection with the tip contract's 14 bound files is `[]`.
- `tools/stranger_sources.json` is byte-identical (`cmp` 0). `check_source()` gives `PASS`, exit 0.

## Item 6 — the record

- **Append-only.** The register is `69 0`, and `main` is still its byte-prefix (`True`, 188774 → 233543 bytes).
- **The correction** of round 4's phrase-match line is dated and placed right after it (:799). It says what I measured.
- **The round-5 note quotes both round-4 verdicts with line cites, and I checked each against the saved files.**
  - 5075: `:5` "**Verdict: SAFE.**", `:105` "**None.**", `:122` "RULING 123: not engaged (measured)".
  - 5074: `:5` "**Verdict: SAFE.**", `:127` "**None.**".
- **The revert line** (:875) equals `git log --format=%h a2eed0dfb..9da80df3b`: 32 commits, `diff` empty. The note names `b999170f4` in words. The maker's report gives all 33.
- **The 0129 removed-lines deviation** (2, not 0) is stated in the note (:851) and in 0129's (d).

## Item 7 — modules, one per call, from the export, worker 5075

| run | result | exit |
|---|---|---|
| `test_ac10_crash_replay` (full default) | `Ran 17 tests in 177.774s` / `OK`. Table: `SEED 20261011, 100 trials per point per channel, 1000 rows`, no SMOKE line, 0 FAILED rows; 400 driven once / 301 resent once / 151 reconciled / 148 duplicate visible and linked | 0 |
| `test_migrations` | `Ran 10 tests in 0.450s` / `OK` | 0 |
| `test_schema_immutability` | `Ran 5 tests in 20.081s` / `OK` | 0 |
| `test_send_worker` | `Ran 20 tests in 22.329s` / `OK` | 0 |
| `test_restore_reach` | `Ran 16 tests in 20.929s` / `OK` | 0 |
| `test_delivery_receipt_matrix` | `Ran 16 tests in 37.482s` / `OK` | 0 |
| `test_suite_integrity` | `Ran 6 tests in 41.793s` / `OK` | 0 |
| `test_fictional_register` (indexed copy: 1757 files, equal to the tip tree outside the walls) | `Ran 13 tests in 13.787s` / `OK` | 0 |
| `test_stranger` (the same indexed copy) | `Ran 34 tests in 6.293s` / `OK` | 0 |
| apply harness (`python3 -I -B`, `spine-scratch-pg-5075`) | `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`; prints "… the owner's DELETE refused BY NAME, spine_app's refused by privilege (42501), and the fold's `folded` flip admitted" | 0 |

- `archmap --check`: byte-equal, exit 0.
- **The person-data guard** (`non_fictional_pii`, one `git diff --no-renames --text` per path): `clean over 238 added line(s) in 6 file(s)` over `f2ae64dbd..b999170f4`. 238 is the sum of the numstat additions. Over the whole unit: `clean over 2696 added line(s) in 19 file(s)`.

## BLOCKING

**None.**

## Advisory

- **A1. A constraint name is not a credential.** A foreign trigger that raises under `delivery_resend_is_once` is counted `refused` at WARNING (measured, c5). Installing such a trigger takes the owner's power, which is already a named ceiling. Postgres constraint names are not namespaced, and 0127's convention has the same property. Name it, no cure.
- **A2. Only one choice keeps the ERROR line free of person data, and nothing pins it.**
  - For a table CHECK, the error's `message_detail` carries the endpoint and recipient_ref (measured). The line stays clean only because the code logs `message_primary` and nothing else.
  - Neither witness asserts that the line lacks the row's `endpoint` or `recipient_ref`, so a later edit to `str(exc)` would pass green.
  - The text also says "a trigger not 0129's" for what can be a table CHECK; "a guard not 0129's" would be exact.
- **A3. The residue** (a `refused_other` row never closes, so no task opens) is graded above: tamper-only, named in its `ponytail:`, acceptable. Error classes outside 23514/P0001 still propagate and stop the loop (measured, c6), as before.

## Could not verify

- Door 5074's round-5 verdict.
- The maker's `PROBE ([], …)` measurement of what a human sees; I did not re-run it.
- Modules outside my list, which I did not run: `test_cascade_wire`, `test_tenancy_guard`, the journeys, `test_workorder`, `test_console_lexicon`, `test_governed_handoff_races`, and the web suite.
- Remote refs and CI's Python 3.12. Every run here used local `python3` 3.14.3.

RULING 123: not engaged (measured)

SAFE
