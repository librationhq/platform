*Saved verbatim by the orchestrating hand from maker 5021's round-5 SubagentHandback message (M-AC10 round 5 on `claude/ac10-crash-5021`, `f2ae64dbd..b999170f4`: the refusals named by constraint, the catch by name, a foreign refusal counted per row with the loop continuing, the privilege probe; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:49 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5021: AC-10 round 5, on `claude/ac10-crash-5021` in `/Users/deepankerseth/Work/.libration-platform-worktrees/ac10-crash-5021`.

All three advisories are cured in three new commits on `f2ae64dbd`: 5075 A1, 5074 A-r4-1 and 5074 A-r4-2. Every red came first and every module named in the brief is green at the tip. One thing the brief asked for could not be kept: 0129 has 2 removed lines, not 0. The reason is under "Not done".

**State**
- Start, 13:20:56 IST: HEAD `f2ae64dbd3e8944b452fb335c018a80812cad00d`, porcelain 0, 0 containers named 5021.
- Close, 13:48:31 IST: HEAD `b999170f4f766ccdf8e695259e7e35e113ec29af`, `status --porcelain --ignored` 0, 0 containers named 5021.
- Nothing pushed; origin is still at `f2ae64dbd`.

**Commits (newest first)**
- `b999170f4` — the record: entry 32's round-5 note, and a dated correction to round 4's phrase-match line.
- `9da80df3b` — `spine_app`'s DELETE of a staged resend seal is a harness probe, refused by privilege.
- `b55087eff` — the reconcile knows 0129's refusals by name, and a foreign refusal never stops the loop.

**Checked before editing (item 1)**
- The matrix's `_law()` (`test_delivery_receipt_matrix.py:134`) reads only the first `AS $$…$$;` body in 0129, which is `delivery_moves_are_lawful`.
- `git grep an_ambiguous_send_is_resent_once` finds the name only in 0129 and `send.py`, in no checker.
- `git ls-tree --name-only a2eed0dfb db/migrations/ | grep -c 0129` gave `0`, so 0129 has never landed and can still be edited.

**What changed**
1. **0129 names its two refusals** (`0129:270`, `:283`). Each of the two RAISEs gains `USING ERRCODE = '23514', CONSTRAINT = 'delivery_resend_is_live'` or `'delivery_resend_is_once'`. The two names are the trigger's own name, `delivery_resend_is_once_and_live`, split in two. Both sentences are unchanged, and the header gains a dated paragraph (d).
2. **`send.py` matches by name.**
   - The catch is now `except (CheckViolation, RaiseException)`, and `exc.diag.constraint_name in _RESEND_GUARDS` (`send.py:1992`) is counted `refused` at WARNING.
   - `_RESEND_GUARDS` replaces `_RESEND_REFUSALS`, and its comment carries the dated correction.
3. **A foreign refusal is counted and the loop goes on.**
   - Anything else is counted `refused_other` and logged at ERROR: "reconcile: a trigger not 0129's refused delivery %s, and the loop went on: %s" — the delivery id and the trigger's sentence only.
   - The beat line carries the new key without any change to `worker.py`.
   - One judgment call to check: I also catch a foreign `CheckViolation` (23514 with a name of its own), not only a foreign `RaiseException`. Otherwise that shape would still stop the loop at its row on every beat. The new witness covers it.
4. **Test changes, before and after** (also in the register).
   - Round 4's `test_a_REFUSAL…` part 2 was `assertRaises(RaiseException)` plus "fills once". It is now a check that the later person is reached, an exact count against a baseline, an ERROR line, and the forged row left as it was.
   - The `_as` and `_tamper` helpers widened from `RaiseException` to `(CheckViolation, RaiseException)`; every assertion on the sentences is unchanged.
5. **Harness probe.** `apply_harness.py:1925` adds `spine_app`'s DELETE with `named="permission denied"`, beside the owner's DELETE. `test_migrations.py` gains a dated comment saying where that refusal is now witnessed.
   - That name was already used by three other probes in the harness, so the cited-name check alone would not notice this probe being removed. The probe's own `named=` is what catches a wrong refusal.

**Reds and greens, verbatim**
- **Items 1 and 2, red** — the round-5 test module over `f2ae64dbd`'s code, the two witnesses only: `Ran 2 tests in 17.975s` / `FAILED (failures=3, errors=2)`.
  - Plain foreign trigger, each phrase: `AssertionError: {'rec[50 chars]': 0, 'raced': 0, 'ended': 0, 'refused': 2} != {'rec[50 chars]': 0, 'raced': 0, 'ended': 0, 'refused': 0, 'refused_other': 2}`
  - Foreign trigger with 23514 and its own name: `psycopg.errors.CheckViolation: a foreign guard: this write is refused, although the row may still be served by another wire`, and the same for the other phrase.
  - "Fills once": `AssertionError: {'email': 'outcome_ambiguous', 'sms': 'outcome_ambiguous'} != {'sms': 'queued', 'email': 'queued'}` … `: the person after the foreign refusal was never reached: RaiseException('delivery f2977652-…: the provider receipt is what a carrier answer is matched against — it fills once and never moves…`
- **Green, the class:** `Ran 12 tests in 19.371s` / `OK`.
- **Sabotages**, each restored byte for byte:
  - Phrase match put back: `Ran 1 test in 19.499s` / `FAILED (failures=4)` — `{… 'refused': 2, 'refused_other': 0} != {… 'refused': 0, 'refused_other': 2}`
  - 0129's `CONSTRAINT = 'delivery_resend_is_once'` removed, running `test_a_REFUSED_row…`: `{… 'refused': 0, 'refused_other': 2} != {… 'refused': 2, 'refused_other': 0}`, `Ran 1 test in 19.541s` / `FAILED (failures=1)`
  - Per-row catch for a foreign refusal removed (`raise` in the `else:`): `{'email': 'outcome_ambiguous', 'sms': 'outcome_ambiguous'} != {'sms': 'queued', 'email': 'queued'}`, `Ran 1 test in 19.344s` / `FAILED (failures=1)`
  - ERROR line removed: `AssertionError: no logs of level ERROR or higher triggered on packages.spine.notify.send`, `Ran 1 test in 18.622s` / `FAILED (failures=1)`
- **Item 3, red** — the harness over a schema with `GRANT DELETE ON spine.event_staging TO spine_app;` appended to 0129 for the run: exit 1.
  - `✗ EMPTY WITNESS: refusal came from something other than 'permission denied' (as spine_app):`
  - `psql:<stdin>:2: ERROR:  resend_seal_immutable: a delivery.resent_on_ambiguity seal is what the once-bound reads — it is never deleted, and only its folded flag may move, false to true`
- **Item 3, green:** exit 0, `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.

**What a human sees for the foreign-refused row (measured)**
- A probe injected into a sabotage copy of the witness, then restored, gave `PROBE ([], {'email': ('dispatched', True, 1), 'sms': ('outcome_ambiguous', True, 1)})`:
  - no restore-reach task opens for that person;
  - their email row was reconciled;
  - their sms row stays ambiguous with the forged receipt, attempt 1.
- `restore_reach._EXHAUSTED` does not depend on that row: it needs `attempt_count > 1` or a resend seal, and the row has neither. Its lookup answers on every beat, so it takes the reconcile path and is refused there; it never reaches a resend.
- A human sees the ERROR line on every beat, and `refused_other` in the beat line.
- If that person's other channels all closed, no task would open, because the refused row never counts as a closed channel. This needs a writer to forge a receipt; no product path does that. I named it in a `ponytail:` comment at the catch, with the upgrade: count the refused row as a closed channel. It is not cured.

**Runs at the tip** (`SPINE_TEST_WORKER=5021`, one per shell call)

| Run | Result |
|---|---|
| `test_ac10_crash_replay` (full default, "100 trials per point per channel, 1000 rows") | `Ran 17 tests in 170.109s` / `OK` |
| `test_send_worker` | `Ran 20 tests in 18.631s` / `OK` |
| `test_restore_reach` | `Ran 16 tests in 18.238s` / `OK` |
| `test_delivery_receipt_matrix` | `Ran 16 tests in 38.064s` / `OK` |
| `test_migrations` | `Ran 10 tests in 0.425s` / `OK` |
| `test_schema_immutability` | `Ran 5 tests in 17.930s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 39.499s` / `OK` |
| `test_fictional_register` | `Ran 13 tests in 12.325s` / `OK` |
| `test_stranger` | `Ran 34 tests in 4.619s` / `OK` |
| Apply harness (`python3 -I -B`, `spine-scratch-pg-5021`) | exit 0, `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL` |
| `tools/archmap.py --check` | exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| Person-data guard, `f2ae64dbd..HEAD` | exit 0, `• person-data: ✓ clean over 238 added line(s) in 6 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)` |

`test_tenancy_guard` was not run: this round adds no SQL statement in Python code.

**Files changed** (numstat `f2ae64dbd..b999170f4`, sha256 first 16)

| File | Added / removed | sha256/16 |
|---|---|---|
| `db/apply_harness.py` | +8 / −2 | `a6f24816367b1ba2` |
| `db/migrations/0129_an_ambiguous_send_reconciles_or_resends.sql` | +13 / −2 | `eb309bde5e313b8e` |
| `exchange/CHECKER_CHANGES.md` | +69 / −0 | `3503c4b511be2295` |
| `packages/spine/notify/send.py` | +44 / −22 | `83e15180e089b275` |
| `packages/spine/tests/test_ac10_crash_replay.py` | +100 / −9 | `f0890da6bde35177` |
| `packages/spine/tests/test_migrations.py` | +4 / −0 | `8c229da30debb599` |

**Not done, or not as asked, and why**
- **0129 has 2 removed lines, not 0.** The cure needs a `USING` clause after each RAISE's arguments, so each RAISE's closing line had to lose its `;`: `coalesce(notice.state, 'not visible to this writer');` and `'record', NEW.delivery_id;`. No header line was removed, and this is stated plainly in the note and in 0129's (d). The register has 0 removed lines.
- **Three sabotages ran before the last comment.** Sabotages (i), (iii) and (iv) ran on `send.py` before I added the `ponytail:` comment (restore hash `252fb8a8bdd22ec3`; final `83e15180e089b275`). The difference is comment-only.
- **One slip:** the first red run's shell call was `cd $W && …`, a `cd` in a command chain, which the brief forbids. Every later call ran without one.
- I did not create the SessionStart hook's `.claude/.oriented` marker in H: H is read-only to this worker.
- Nothing pushed, no `gh`, no fetch, as the brief says.

**Doors owed:** door 5075's vantage first, then door 5074's, record and delta only over `f2ae64dbd..b999170f4`.

**Revert, newest first:**
`git revert b999170f4 9da80df3b b55087eff f2ae64dbd acd983eb5 3b84cbc87 4bccfe221 fb29b002e e2e4acb2d 42ccc270f 45357fc1b b53f41209 25056ee78 a87ec0add 0ba336ede 62a2cfdf9 d8b770aaf e4717859e c090188ef 8384c370b 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea`

b999170f4f766ccdf8e695259e7e35e113ec29af
