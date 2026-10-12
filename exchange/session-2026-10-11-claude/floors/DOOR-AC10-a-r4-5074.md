*Saved verbatim by the orchestrating hand from door 5074's round-4 SubagentHandback message (DOOR-AC10-a round 4: the ordinary door over AC-10's round-4 delta `b53f41209..f2ae64dbd`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:19 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5074, round 4: the ordinary door's re-read of AC-10's round-4 delta `b53f41209..f2ae64dbd` on `claude/ac10-crash-5021` (8 commits, 5 files, +137/−3). It covers the record and the delta only; my round-3 SAFE on `b53f41209` stands. Report-only: nothing edited, committed, pushed or fetched; no `gh`.

**Verdict: SAFE.** All three of my round-3 advisories are cured in the bytes, every module is green, and every sabotage I re-drove turns its witness red.
- **A note for the hand, not a block (A-r4-1).** Narrowing the catch, which I asked for, brings back loop starvation, but only for a foreign refusal. The setup: a writer forges a receipt on an ambiguous row, and the provider's list then holds the real one. The beat then stops reconciling at that row on every beat, and the operator sees it only inside the INFO beat line.

**Opening (measured).**
- Clock (`date`): 13:02:59 IST at start, 13:17:06 IST at close.
- W's HEAD: `f2ae64dbd3e8944b452fb335c018a80812cad00d` at start and close. `status --porcelain --ignored`: 0 lines both times.
- Containers named 5074: 0 at start and 0 at close.
- Read first, in full: the maker's round-4 report, my round 3, and door 5075's round 3.
- The export: `git archive f2ae64dbd -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. Walled names in its listing: **0**.
- `send.py` at the tip digests 324e70a650d911a4, as the maker's table says.
- How I ran everything:
  - every test used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5074 python3 -P`, one module per call;
  - where I filtered output with `grep`, I read unittest's own result lines;
  - each sabotage was an exact-match edit, restored with `cp` and checked with `cmp` ("restored, cmp equal" each time).

## 1. A-new-1, the comment and the record (`fb29b002e`)

The correction sits at `test_migrations.py:1367–1376`, inside the 0129 authorization block. Entry 32 carries the same sentence, placed after the round-3 HELD/CEILINGS correction.

| The correction's claim | Backed by |
|---|---|
| The `literal` and `delivery_id` rewrites are refused `named="resend_seal_immutable"`, live, as both roles | `db/apply_harness.py:1908–1918`, a loop over `("spine_app", "postgres")` × the two rewrites, each `expect_fail=True, named="resend_seal_immutable"` |
| The owner's DELETE is refused by the same name, live | `db/apply_harness.py:1919–1920` (`user="postgres", expect_fail=True, named="resend_seal_immutable"`) |
| TRUNCATE is witnessed only in `test_the_SCHEMA…`, for the owner | `test_ac10_crash_replay.py:1164–1168`, inside `if who == "owner"`, asserted at `:1175` |
| `spine_app`'s DELETE is refused by privilege (42501) | Only the grant (`0116_the_role_that_rls_binds.sql:50`: `GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA spine TO spine_app`) and live measurement. No in-tree probe or witness. Door 5075 measured it in round 3; I measured it again: `[priv] spine_app DELETE refused: InsufficientPrivilege 42501 permission denied for table event_staging` (see A-r4-2). |

The comment's reason for the missing harness TRUNCATE probe ("0127's `eh_staging_no_truncate` fires first and refuses under its own name") comes from reading the code. Nobody has measured it (door 5075's round 3 said the same).

## 2. A-new-2, the product change (`3b84cbc87`), read whole

**The code.** At `send.py:1944–1962`:
- `except RaiseException as exc:` reads `said = exc.diag.message_primary or ""`.
- `if not any(word in said for word in _RESEND_REFUSALS): raise`.
- Otherwise it logs `_LOG.warning("reconcile: the schema refused the resend of delivery %s: %s", delivery_id, said)` and counts `refused`.
- `_RESEND_REFUSALS = ("already resent on ambiguity once", "may still be served")`.
- Only 0129 raises those two phrases: grep across `db/migrations` finds them in 0129 alone.

**My reset shape, through one whole `worker.beat`** (`probes/probe_r4.py` on a fresh database). Notice A was resent once, lost, had `attempt_count` reset to 0 and was aged; notice B was ambiguous, past the window, and after A in the loop.
- `dispatch.reconcile: {'reconciled': 0, 'resent': 2, 'waiting': 0, 'exhausted': 0, 'raced': 0, 'ended': 0, 'refused': 2}`
- `last_inch: {'opened': 1, 'standing': 0, 'refused': 0}`; `errors: {}`.
- After the beat: A is `('outcome_ambiguous', 0)` on both rows. B is `('gateway_accepted', 2)` and `('dispatched', 2)`. A's task: `['outcome_unknown']`.
- The WARNING lines, verbatim:
  - `reconcile: the schema refused the resend of delivery 613372ff-e77f-4402-bda8-a60eced4f367: delivery 613372ff-e77f-4402-bda8-a60eced4f367: it was already resent on ambiguity once — the bound is one resend, and the first one's seal is on the record`
  - `reconcile: the schema refused the resend of delivery e20baa59-0e4c-4d82-a48d-4e9798252878: delivery e20baa59-0e4c-4d82-a48d-4e9798252878: it was already resent on ambiguity once — the bound is one resend, and the first one's seal is on the record`
- Each line carries a delivery id and the sentence, and no name, number or address. The id appears twice because the trigger's own sentence begins with it.
- The INFO beat line still carries the count: `"reconcile": {"reconciled": 0, "resent": 2, "waiting": 0, "exhausted": 0, "raced": 0, "ended": 0, "refused": 2}`.

**The "fills once" shape, through one whole beat.**
- Setup: notice D is the oldest, with a receipt a writer forged on its sms row and the real ref now on its provider's list. Notice C is ambiguous, past the window, and after D in the loop.
- `dispatch.reconcile: {'error': 'RaiseException: delivery 3bf39c6d-…: the provider receipt is what a carrier answer is matched against — it fills once and never moves\nCONTEXT:  PL/pgSQL function spine.delivery_moves_are_lawful() line 19 at RAISE'}`
- `errors: {}`; WARNING lines: `[]`.
- After the beat: D is email `('dispatched', 1)` (reconciled before the raise) and sms `('outcome_ambiguous', 1)`. **C is not reached**: still `('outcome_ambiguous', 1)` on both rows, past its window.
- **The foreign refusal propagates**, as the brief requires.

**Does the WARNING reach the operator anywhere beyond the worker log? No.**
- The reconcile report lives only in `_dispatch`'s return. `run_forever` → `_log_beat` writes it as one INFO line, and `main` sets `logging.basicConfig(level=logging.INFO)` (`worker.py:2489`). The WARNING goes to the same log.
- No console surface carries either. A grep of `packages/spine` and `web/src` finds the console serves only `spine.tenants.last_beat_at` (`console/posture.py`, `api/console_api.py`).
- What a human sees in the console is the person's `outcome_unknown` task in the last-inch queue.

**What an operator sees, round 3 against round 4.**

| Refusal | Round 3 | Round 4 |
|---|---|---|
| 0129's own | An INFO beat-line count only | The same count, plus one WARNING per row with the delivery id and the sentence |
| A foreign one | Swallowed into `refused`; the loop went on | `dispatch.reconcile.error` with the sentence, inside the INFO line, not in `errors` and with no WARNING. The loop stops at that row, so later rows are unreached on every beat while the anomaly stands (A-r4-1). |

**Sabotages, re-driven.**
- Narrowing removed: red at `:943`, `AssertionError: RaiseException not raised`.
- WARNING removed: red at `:926`, `AssertionError: no logs of level WARNING or higher triggered on packages.spine.notify.send`.

## 3. A-new-3 (`acd983eb5`)

- **Before:** `self.assertGreaterEqual(out.get("refused", 0), 2, out)`.
- **After:** `at = now + 1 min`; `base = send_mod.reconcile_ambiguous(…, Provider("sms"), Provider("email"), now=at)`, taken before the witness's notices exist. The final reconcile also uses `now=at`, and the assertion is `assertEqual({k: out[k] - base[k] for k in out}, {**dict.fromkeys(out, 0), "refused": 2, "resent": 2}, (base, out))`.
- **The hole is shown.** With the count doubled (`counts["refused"] += 2`), the new form is red at `:979`: `{… 'ended': 0, 'refused': 4} != {… 'ended': 0, 'refused': 2}`. The old `>= 2` would pass 4 by arithmetic; the maker recorded it `OK`.
- **The baseline's side effects: fragility, not a false pass.** It is a real reconcile over the campus. `setUp` has already ended every earlier notice, so leftover rows classify as `ended`, `exhausted` or `waiting`, and nothing is written. Interference would push a difference away from zero, which turns the assertion red, never green. This is the same grade as round 3.

## 4. The records and the note

- **Append-only.** Over the round, `exchange/CHECKER_CHANGES.md` is `24 0` and 0129 is `24 0`.
- **Placement.** Each dated line sits directly after the sentence it corrects:
  - 0129: the ceiling correction follows "A superuser can disable any of this", and the `spine.events` correction follows the round-3 bullet that holds "A folded seal is also in `spine.events`".
  - The register: the three corrections follow the round-3 HELD/CEILINGS line; the harness red follows round-3 part 2 item 2; the count correction follows "3. No other existing checker moved"; the TRUNCATE-leg red follows round-3 item 1's `failures=5`.
- **Quotations, checked against the saved reports:**
  - Door 5075: "**Verdict: SAFE.**" (`DOOR-AC10-b-r3-5075.md:5`), "RULING 123: not engaged (measured)" (`:82`), BLOCKING `**None.**` (`:113`), A1–A6.
  - Mine: "**Verdict: SAFE.**" (`DOOR-AC10-a-r3-5074.md:5`), `**None.**` (`:137`), A-new-1 to A-new-3, and the round-2 A5 noted unchanged.
- **The revert line.** The literal line `git revert acd983eb5 … 1e2ff22ea` (29 commits) equals `git log --format=%h a2eed0dfb..acd983eb5` (`diff` empty). `f2ae64dbd` is named in words, since a commit cannot carry its own hash. That makes it complete.
- **A5 (PS-104's 60 s below PS-9's 300 s)** is unchanged. It is the founder's, batch item 50, and not blocking.

## 5. Runs

| Module | Result | Exit |
|---|---|---|
| `test_ac10_crash_replay` (full default) | `Ran 16 tests in 133.548s` / `OK` | 0 |
| `test_send_worker` | `Ran 20 tests in 17.389s` / `OK` | 0 |
| `test_restore_reach` | `Ran 16 tests in 16.762s` / `OK` | 0 |
| `test_migrations` | `Ran 10 tests in 0.416s` / `OK` | 0 |
| `test_schema_immutability` | `Ran 5 tests in 17.314s` / `OK` | 0 |
| `test_suite_integrity` | `Ran 6 tests in 36.181s` / `OK` | 0 |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 11.486s` / `OK` | 0 |
| `test_stranger` (indexed copy) | `Ran 34 tests in 4.258s` / `OK` | 0 |
| `test_cascade_wire` | `Ran 11 tests in 16.767s` / `OK` | 0 |
| `test_delivery_receipt_matrix` | `Ran 16 tests in 40.097s` / `OK` | 0 |
| `test_tenancy_guard` | `Ran 11 tests in 17.986s` / `OK` | 0 |
| `test_journey_3_recipient_guided` | `Ran 1 test in 27.852s` / `OK` | 0 |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 26.268s` / `OK` | 0 |
| `test_workorder` | `Ran 76 tests in 19.586s` / `OK` | 0 |
| `test_console_lexicon` | `Ran 17 tests in 0.441s` / `OK` | 0 |

- **The floor table** (from `test_ac10_crash_replay`): `SEED 20261011, 100 trials per point per channel, 1000 rows`. Outcomes: 400 driven once / 301 resent once / 151 reconciled / 148 resent with the duplicate visible and linked. 0 rows read FAILED.
- **The indexed copy:** `git init` + `add -A`; 1,757 indexed files, equal to the tip's tracked files outside the walls.
- **Map:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Web suite, not run, as the brief says.** `git diff --name-only b53f41209 f2ae64dbd` lists five files: 0129, `exchange/CHECKER_CHANGES.md`, `notify/send.py`, `test_ac10_crash_replay.py`, `test_migrations.py`. None is under `web/`.
- **Person-data guard** over `b53f41209..f2ae64dbd`: `• person-data: ✓ clean over 137 added line(s) in 5 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`. 137 is the sum of the numstat additions.

**Close.**
- W's HEAD is unchanged and its porcelain empty. Containers named 5074: **0**. H's porcelain is still 5 entries.
- The export, the indexed copy, the tar and the backup are deleted.
- Kept in `…/scratchpad/5074/r4/`: the logs, `probe_r4.txt` and `revert_line.txt`. The scripts `probe_r4.py` and `sab4.py` are in `…/scratchpad/5074/probes/`.

## BLOCKING

**None.**

## Advisory

- **A-r4-1. Narrowing the catch brings loop starvation back for a foreign refusal.**
  - Measured above: a "fills once" refusal on one row aborts `reconcile_ambiguous` for every row after it, on every beat while the forged receipt stands. Ambiguous person C was never reached.
  - The operator sees only `dispatch.reconcile.error` inside the INFO beat line: not in `out["errors"]`, no WARNING, no console surface.
  - The trigger needs a writer to put a receipt on an ambiguous row, which no product path does. So this is the tamper class, as round 2's A3 was.
  - The cure keeps both properties: catch per row, count 0129's two sentences as `refused` (WARNING), count any other refusal as its own key at ERROR with the row id and sentence, and continue the loop.
  - It traces back to my own round-3 suggestion, so I name it rather than block on it.
- **A-r4-2. "Refused by privilege (42501)" has no in-tree witness.** The correction rests on 0116:50's grant and on doors' live measurements (5075's round 3; mine above). A one-line `spine_app` DELETE probe in the harness, or in `test_the_SCHEMA…`, `named="permission denied"`, would put the word on a probe.
- **A5 (round 2), unchanged:** PS-104's 60 s is below PS-9's 300 s. It is the founder's, batch item 50.

## Could not verify

- **The apply harness.** Round 4 did not move it, and it was not on my list. Its probes rest on the maker's round-4 run (`db-apply: GREEN`) and door 5075.
- **The wrong-name TRUNCATE path** (0127's guard firing first with its rows staged). It is read from code only, by the maker and door 5075 alike.
- **Door 5075's own measurements** behind the round-4 corrections (the writer's `folded` flip keeping a seal out of `spine.events`; a non-superuser owner's TRUNCATE). The maker recorded them from 5075; I did not re-measure them.
- **Tests that delete staged rows** (`test_console`, `test_console_quarantine`, `test_human_act_actor`, `test_damper`) were not run. `test_governed_handoff_races` was not on this round's list.
- **Multi-process workers, real adapters, CI's Python 3.12 and the full oracle.**

SAFE
