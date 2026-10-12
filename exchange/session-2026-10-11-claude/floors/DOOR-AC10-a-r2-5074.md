*Saved verbatim by the orchestrating hand from worker 5074's round-2 SubagentHandback message (DOOR-AC10-a round 2, the ordinary door over AC-10's round 2, 09c46cbf5..e4717859e; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:30 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5074, round 2: ordinary door over AC-10's round-2 delta `09c46cbf5..e4717859e` on `claude/ac10-crash-5021` (12 commits; the unit `a2eed0dfb..e4717859e` is 19 files, +2036). Report-only: nothing edited, committed, pushed or fetched.

**Verdict: SAFE.** My round-1 blocking finding (B1, the double resend) is cured and doubly guarded: the code's compare-and-swap now catches the interleaving, and the schema refuses a second resend on its own. Every item you named passes:
- all 13 modules, the web suite, the archmap check and the person-data guard are green;
- the full 1,000-trial floor is green with the beat recovering by itself;
- every sabotage turns its witness red, and the restored tree is green;
- the apply harness prints `db-apply: GREEN`.

There are eight advisories and no blocking finding.

**Opening (measured).**
- Clock (`date`): start 07:03:23 IST, close 07:28:16 IST, 2026-10-12.
- W's HEAD was `e4717859eeee00cab91056e54fe09b6b28525ae9`. `git status --porcelain --ignored` printed 0 lines at the start and at the close. Containers named 5074: 0 at the start and 0 at the close.
- The export was `git archive` of `e4717859e`, excluding `sheets`, `exchange/founder-lane` and `exchange/sealed-lane`. Walled names in its listing: **0**.
- The digests of the four sabotaged files match the maker's table: `send.py` c137343d52cbdcca, `worker.py` 095bd17a47bd7e4a, `restore_reach.py` 6e59c2be6acdad7d, 0129 6304f2d35b3e8c7f.
- `npm --prefix <export>/web ci` exited 0.
- Every test ran with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5074 python3 -P`, one module per call.
- Where I filtered output through `grep`, I read unittest's own `Ran`/`OK`/`FAILED` lines, never the pipeline's exit status. Module runs captured `$?` without a pipe.
- Every sabotage was an exact-match edit in the export, restored by `cp` and checked with `cmp` (`restored, cmp equal` after each). The final digests above are unchanged.

## Items 1–10

**1. B1 (`f7b23a085`).**
- *The cure, as read.* `_resend_on_ambiguity` now:
  - takes `SELECT state FROM spine.notices … FOR SHARE` inside its own transaction, and returns `"ended"` for any state other than `dispatching`/`notice_active`;
  - updates with `… AND state = 'outcome_ambiguous' AND attempt_count = %s AND updated_at = %s` (the values the loop read);
  - returns `"raced"` on a miss and writes nothing.
- The loop counts whichever of `resent`/`raced`/`ended` comes back. Its earlier SELECT no longer reads the notice state.
- The witness `test_two_OVERLAPPING_reconcilers_resend_a_row_ONCE` is my round-1 interleaving: B stalls in its lookup while A resends, drives, and goes ambiguous again. It asserts B returns resent 0 / raced 2 and that exactly one seal per row says attempt 2. It passes at the tip.
- *Sabotage: the state-only compare-and-swap put back.* Red at `:749`: `AssertionError: RaiseException("delivery 1ba6525d-…: it was already resent on ambiguity once — the bound is one resend, and the first one's seal is on the record …") is an instance of <class BaseException>`. At the tip the red is the **schema's** once-bound refusing B's second resend, which then escapes the reconcile. The maker's `(2, 0) != (0, 2)` was recorded at `f7b23a085`, before the trigger existed.
- *Sabotage: the in-transaction ended check removed.* Red at `:772`, again with the schema refusing: `RaiseException('delivery 0fd1701d-…: its notice is expired — an ambiguous send is resent only while its notice may still be served …')`.
- So each code guard is backed by the schema: without it, the bad resend is refused, not sent.

**2. The schema wall (`60f34bc55`, 0129).**
- *What the trigger now holds.*
  - `delivery_moves_are_lawful` admits `('outcome_ambiguous','queued')` for any channel. The reconcile is admitted only as `(OLD.state, NEW.state, NEW.channel) IN (('outcome_ambiguous','gateway_accepted','sms'), ('outcome_ambiguous','dispatched','email'))`.
  - The new `an_ambiguous_send_is_resent_once()` runs `BEFORE UPDATE OF state … WHEN (OLD.state='outcome_ambiguous' AND NEW.state='queued')` under `ENABLE ALWAYS`. It takes `PERFORM … FOR SHARE` on the notice, refuses unless the notice is `dispatching`/`notice_active`, refuses if a `delivery.resent_on_ambiguity` naming the row exists in `spine.event_staging` or in `spine.events`, and then stages the seal itself.
- *The four probes, as owner and as `spine_app`.* All refused or admitted as designed; the witness `test_the_SCHEMA…` is green in the module run.
  - twice in one transaction: refused;
  - resend under an expired notice: refused;
  - email → `gateway_accepted`: refused;
  - sms → `dispatched`: refused;
  - control: one lawful resend admitted.
- *The three 0129 sabotages,* each red for both roles:
  - Once-bound off: `FAILED (failures=2)`, `owner: a second resend admitted` and `spine_app: a second resend admitted`.
  - Live-notice check inverted: `FAILED (failures=6)`. The ended probe failed with `unexpectedly None : owner: an ended notice's row resent`, and the twice probe and the lawful single resend failed on `its notice is notice_active …`.
  - Channel check opened: `FAILED (failures=4)`, `owner: gateway_accepted admitted`, `owner: dispatched admitted`, and the same two for `spine_app`.
- **The seal written by the schema: the reason is sound and it is lawful in this tree.**
  - *The reason holds.* A BEFORE trigger cannot see a seal its own writer stages after the move, and a raw writer may stage none. Rule (b) alone would therefore admit two resends in one transaction, and the "twice" probe shows exactly that once the bound is switched off.
  - *Precedent.* Writing seals from SQL already exists on main: 0127's `eh_artifact_record` (`INSERT INTO spine.event_staging` at `0127:653`), `eh_revocation_record` (`:676`) and the handoff-progress capture (`:741`).
  - *Provenance, live* (`probes/probe_r2.py` on a fresh database, worker 5074):
    - The staged seal carries `'_actor': {'ref': 'spine.an_ambiguous_send_is_resent_once', 'type': 'system_job'}`, `attempt: 2`, and the channel.
    - `fold_staging` returned `{'sealed': 16, 'quarantined': 0}`.
    - The folded events read `('system_job', 'spine.an_ambiguous_send_is_resent_once', 'email', '2')` and the same for sms. The `events.actor_type` CHECK admits `system_job`, and the fold folds an explicit `{type, ref}` declaration.
    - *The events leg alone.* With the staged seal deleted (owner, inside a forced rollback: `staged seals deleted … 1`), a second resend was still `REFUSED: … it was already resent on ambiguity once`.
  - *Who is named.* The paired `delivery.state_changed` seal still names `notify.send`, so the code's act stays attributed. Nothing outside 0129 reads the resend seal's actor (`grep`: no other reader). One payload loss is noted in A4.

**3. The beat recovers by itself (`0ab86deae`, `c090188ef`).**
- *As built.*
  - `SEND_UNKNOWN_SECONDS = 60` is marked PROVISIONAL (PS-104 in `exchange/PROVISIONAL_SETTINGS.md:201`).
  - `_dispatch` runs `_resume_stranded` (any `dispatching` notice none of whose rows has moved for 60 s), then `mark_ambiguous(older_than_seconds=SEND_UNKNOWN_SECONDS)`, then the reconcile, then the release. Each runs in its own catch.
  - `mark_ambiguous` reads `updated_at` and moves with `_move(since=…)` (`… AND updated_at = %(since)s`). It skips a row it lost (`EpochStale`).
- *The floor at the full default* (not reduced): `AC-10 crash-replay table — SEED 20261011, 100 trials per point per channel, 1000 rows` / `Ran 14 tests in 191.456s` / `OK`.
  - Outcomes: 400 driven once / 301 resent once / 151 reconciled / 148 resent, duplicate visible and linked. 0 rows read FAILED.
  - Which worker died: point 5, 199 in `run_send` and 1 in `release`; point 2, 199 and 1; points 1, 3 and 4, 200 each in `run_send`.
- *Red before: the beat's recovery switched off,* both calls removed. At smoke 3: `Ran 5 tests in 27.788s` / `FAILED (failures=5)`. Every kill point fails on `notice left 'dispatching'`, and points 2–4 also on `… DROPPED …`. Restored tree at smoke 3: `Ran 5 tests in 23.897s` / `OK`.
- *Sweep witness with `since` removed:* red at `:966`, `AssertionError: 1 != 0 : the sweep took a live call for dead`.

**4. An exhausted row escalates (`ab3114b21`).**
- *As built.*
  - `restore_reach._EXHAUSTED = (d.state = 'outcome_ambiguous' AND d.attempt_count > %(resends)s)` is OR'd into `_CLOSED`.
  - `bool_or(_EXHAUSTED)` picks the reason, with precedence `channel_failed` > `outcome_unknown` > `unreached_timeout`.
  - `_CLOSED` has exactly one product query, and it passes `resends` (`restore_reach.py:466–485`).
  - 0129 restates the reason CHECK as 0094's three arms plus `outcome_unknown`.
  - The lexicon carries `'reason:outcome_unknown': null` with the DRAFT sentence in a comment.
  - DESIGN.md's derived counts moved: 118 → 119, `3, **123` → `4, **124`, 92 → 93.
- *Sabotages:*
  - Exhausted rule off: red at `:889`, `Lists differ: [] != [('outcome_unknown', True)]`.
  - Word swapped: red at `:889`, `[('unreached_timeout', True)] != [('outcome_unknown', True)]`.
- `test_restore_reach` and `test_console_lexicon` are green (item 9).

**5. Vacuous runs refused (`6f36b199c`).** `SPINE_AC10_TRIALS=0` exits 1 at import with `ValueError: SPINE_AC10_TRIALS=0: the harness walks at least one trial per point per channel`. `_boundary` also asserts `runs >= len(CHANNELS)`.

**6. The prose and the re-bindings.**
- Journey 4 carries a dated correction for the two bullets. Journey 3's ⑤ now pins Tam's sms `attempt_count == 1`, and its docstring records the four sabotage outcomes.
- *Re-drive (window removed):* journey 3 red at ④, `:369`, `self.assertEqual(dispatched["last_inch"]["opened"], 2)`, `AssertionError: 3 != 2`. That matches the maker's "④ catches it first".
- The ruling-123 question is door 5075's.

**7. The apply harness (`3dc0aec96`).** One run from the export with `apply_harness.CONTAINER = 'spine-scratch-pg-5074'`: exit 0, `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`. It printed:
- `applied 0129_… · sha reconciled 6304f2d35b3e…`
- `the exhausted send's word (0129, ruling 131): the task's reason allowlist admits outcome_unknown`
- `the ambiguous send leaves (0129): reconciled onto its OWN channel's rung and refused onto the other's BY NAME · → carrier_delivered still refused BY NAME · the resend refused under a notice that may not be served, lawful once under a live one with its seal staged by the schema, and the second …`

**8. Words (`98e8d5970`) and entry 32 (`8384c370b`, `e4717859e`).**
- `_dispatch`'s docstring now matches the code: `reconcile` appears whenever any count is non-zero.
- Table rows name the dying worker (confirmed in my run).
- The per-beat lookup ceiling is named in `reconcile_ambiguous`'s docstring.
- Entry 32's round-2 section quotes every changed assertion before and after, with each refusal recorded first. Two defects in the record: the count misses a file under its own definition (A1), and the revert line is only complete outside the branch (A2).

**9. Modules,** from the export unless noted. All passed.

| Module | Result | Exit |
|---|---|---|
| `test_ac10_crash_replay` | `Ran 14 tests in 191.456s` / `OK` | 0 |
| `test_send_worker` | `Ran 20 tests in 20.984s` / `OK` | 0 |
| `test_cascade_wire` | `Ran 11 tests in 19.894s` / `OK` | 0 |
| `test_workorder` | `Ran 76 tests in 21.719s` / `OK` | 0 |
| `test_delivery_receipt_matrix` | `Ran 16 tests in 42.720s` / `OK` | 0 |
| `test_journey_3_recipient_guided` | `Ran 1 test in 31.367s` / `OK` | 0 |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 27.993s` / `OK` | 0 |
| `test_restore_reach` | `Ran 16 tests in 18.418s` / `OK` | 0 |
| `test_console_lexicon` | `Ran 17 tests in 0.456s` / `OK` | 0 |
| `test_suite_integrity` | `Ran 6 tests in 40.116s` / `OK` | 0 |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 12.394s` / `OK` | 0 |
| `test_stranger` (indexed copy) | `Ran 34 tests in 4.681s` / `OK` | 0 |

- *The indexed copy:* a second extract of the same tar, then `git init` and `git add -A`. It holds 1,757 indexed files, equal to the tip's tracked files minus the walled paths.
- `npm --prefix <export>/web test`: `Test Files 11 passed (11)`, `Tests 371 passed (371)`, exit 0. This covers the vitest run the maker skipped after its `lexicon.ts` change.
- `archmap --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- *Person-data guard* (`evals/check_landing.check_person_data` with `packages/spine/pii.py`, over W's git `a2eed0dfb..e4717859e`): `• person-data: ✓ clean over 2036 added line(s) in 19 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`.

**10. Close.**
- W's HEAD is unchanged (`e4717859e…`), and `status --porcelain --ignored` prints 0 lines.
- Containers named 5074: **0**. The apply harness removed its own container.
- H's porcelain shows only the hand's five entries.
- Deleted: the export, the indexed copy, the tar and the backups. Kept in `…/scratchpad/5074/r2/`: run logs and `probe_r2.txt`. The probe script is at `…/scratchpad/5074/probes/probe_r2.py`.

## BLOCKING

**None.**

## Advisory

- **A1. Entry 32's count misses a file under its own definition.**
  - It counts "existing files a checker is or reads" as six in round 1 and ten in round 2. Neither count includes `ARCHITECTURE_MAP.md`.
  - `test_archmap.py:113` reads it (`MAP = REPO / "ARCHITECTURE_MAP.md"`), and both rounds changed it.
  - Under the stated definition the counts are seven and eleven, unless the definition is narrowed to exclude generated files.
- **A2. Entry 32's revert line is complete only outside the branch.**
  - The committed section lists 13 commits.
  - The correction line says "the maker's report carries the full line", and that report is not on the branch. The record should carry the 16-commit line itself.
- **A3. A schema refusal inside the reconcile loop is not caught per row.**
  - With the code's guards intact it cannot fire on a product path. My sabotages show it fires only when a code guard is removed.
  - But 0129's header names a ceiling: any writer may reset `attempt_count`. If that happens on an exhausted row, the code tries the resend every beat, the trigger raises, and `reconcile_ambiguous` aborts.
  - Every ambiguous row ordered after it by `updated_at` is then never reached; `_dispatch`'s catch keeps the release running.
  - Catching the refusal per row and counting it would close this.
- **A4. The resend seal no longer records its window.**
  - Round 1's code wrote `window_minutes`; the trigger's payload is `delivery_id`, `notice_id`, `channel`, `attempt`, `_actor`.
  - The 15-minute window now survives only in the paired `delivery.state_changed` detail sentence.
- **A5. PS-104's 60 s is below the planned 300 s adapter timeout.**
  - PS-9 (`PROVISIONAL_SETTINGS.md:15`) plans a 300 s adapter timeout. Now that the beat sweeps by itself, a real send slower than 60 s would be taken for dead. Its accept would then be lost on the compare-and-swap, and the row resent after the window: a duplicate.
  - The maker registered this as PS-104's "what would change it". It must be settled before the first real adapter; no real adapter exists today.
- **A6. The harness duplicates the threshold.** `UNKNOWN = timedelta(seconds=60)` (`test_ac10_crash_replay.py:161`) repeats `send.SEND_UNKNOWN_SECONDS` instead of reading it. Raising PS-104 would turn the harness red loudly, not silently.
- **A7. The header's deletion ceiling understates.** 0129's header says the owner can delete an *unfolded* staged seal. My probe deleted a *folded* one (rowcount 1, rolled back). The `spine.events` leg still held the bound, so the only issue is the header's wording.
- **A8. The tip's red shapes differ from the maker's red-first record.** With the schema trigger present, the two code-guard witnesses go red because a schema refusal escapes the loop, not on the counts the maker recorded at `f7b23a085`. Both are red; the record should say which shape belongs to which commit.

## Could not verify

- `test_migrations`, `test_schema_immutability`, `test_tenancy_guard` and `test_governed_handoff_races` were not on this round's list, so I did not run them. The `ALLOWED_WEAKENINGS`/`KNOWN_WIDENINGS` moves and the ALWAYS anchor (106 → 107) rest on the maker's report and on door 5075.
- Real adapters and their timeouts: none exist.
- Behaviour under several worker processes, as opposed to threads in one process.
- The twelve sealed boundaries (walled).
- The full oracle and CI.
- The ruling-123 re-bindings of journeys 3 and 4 (door 5075's).
- Seating the `outcome_unknown` sentence (the founder's, SR-5).

SAFE
