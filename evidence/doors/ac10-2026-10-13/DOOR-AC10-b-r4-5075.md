*Saved verbatim by the orchestrating hand from door 5075's round-4 SubagentHandback message (DOOR-AC10-b round 4: the ruling-64(b)/89/235 and ruling-123 door over AC-10's round-4 delta `b53f41209..f2ae64dbd`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:18 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5075, round 4: rulings 64(b)/89/235 and 123 over AC-10's round-4 delta `b53f41209..f2ae64dbd` (eight commits) on `claude/ac10-crash-5021`. Record and delta only. Report-only.

**Verdict: SAFE.** All six of my round-3 advisories are cured, and every correction says what I measured and no more. The narrowed catch counts 0129's refusal, logs a WARNING carrying only the delivery id and the trigger's sentence, and lets any other refusal through. One new advisory: matching by phrase also counts and logs a foreign refusal that happens to contain either phrase (measured), but no refusal a person is owed can contain them today. Ruling 123 is not engaged.

**What I measured first.** I read the clock with `date`: 13:02:56 IST at the start, 13:15:46 IST at the close.
- W HEAD was `f2ae64dbd3e8944b452fb335c018a80812cad00d` at start and close. `status --porcelain --ignored | wc -l` gave `0` both times.
- H showed the hand's five dirty entries, unchanged. Containers named 5075: `0` at start and at close.
- **A leftover container, mine, removed.** The run of `test_restore_reach` (13:12:07–13:12:25) left `spine-intake-test-pg-5075` running; it started 07:42:08Z, which is 13:12:08 IST. The module itself is not in this unit's diff. I removed the container with `docker rm -f -v spine-intake-test-pg-5075`.
- I read the maker's round-4 report, my round 3 (`floors/DOOR-AC10-b-r3-5075.md`, ending `SAFE`) and door 5074's round 3 (`floors/DOOR-AC10-a-r3-5074.md`, `**Verdict: SAFE.**`).
- I exported `f2ae64dbd` and `b53f41209` with `git archive … ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. The walled-name count was `0` for each. I opened no walled path, and every write went under `…/scratchpad/5075/r4/`.
- The round-4 numstat matches the hand's: `24 0` 0129, `24 0` register, `21 1` send.py, `58 2` the harness, `10 0` test_migrations.

## Item 1 — my round-3 A1–A6 against the bytes

- **A1 (`45357fc1b`): cured, in the words of my measurement.**
  - 0129's correction, placed after "A folded seal is also in `spine.events`", says: "true when the fold made the flip, false when a writer did … the fold then sealed the other rows and NOT the seal, which stayed staged and never reached `spine.events` — while the once-bound still held (the second resend was still REFUSED: the trigger reads the staged row too)".
  - That matches my probe: sealed 3 against 4 in the control, 0 seals in events, staged `(1, True)`, second resend REFUSED.
  - The mirror line is CHECKER_CHANGES.md:752.
  - "Docketed as STAGING-1": STAGING-1 is in the hand's untracked records (`exchange/session-2026-10-11-claude/INV-STAGING-1-5099.md`, `STATE-…`, `FOUNDER-BATCH-…`), not on any ref.
- **A2 (`42ccc270f`): cured.** "The table owner or a superuser" is in 0129 and at :753.
  - Both carry my measurement: a non-superuser owner with another tenant set had its TRUNCATE ADMITTED.
  - Both carry the maker's measurement of this tree's owner, `('postgres', True, True)`.
- **A3 (`e2e4acb2d`): cured.** The words match mine.
  - At :789: `FAILED (failures=6)`, with the sixth `… owner: the staging table truncated ADMITTED (rowcount -1)`.
  - At :783: `✗ expected refusal but succeeded (as spine_app):` at the first tamper probe, exit 1.
  - Both are recorded beside their round-3 claims and attributed to the maker's own reproduction (17.119 s; 39 s).
- **A4 (`fb29b002e`): cured.**
  - The comment correction (test_migrations.py:1367–1376) and :754 say: both rewrites are LIVE in the harness as both roles; the owner's DELETE is LIVE; the TRUNCATE is only in `test_the_SCHEMA…`, for the owner; `spine_app`'s DELETE is refused by privilege (42501).
  - `_authorization_comments()['0129']` at the tip contains the correction ("round 4; door 5075's round-3 A4") and still names `outcome_unknown`. The block grew from 3912 to 4609 characters.
  - The module's AST with comments excluded is **identical** at base and tip.
- **A6 (`4bccfe221`): cured.** :785 gives round 3 as three files: `test_migrations.py` (+26/−1), `apply_harness.py` (+49/−10) and `ARCHITECTURE_MAP.md` (+2/−2).
- **A5 (`acd983eb5`): cured, and the hole reproduced.** I quote the register (:798) and the AST.
  - Before: `assertGreaterEqual(out.get('refused', 0), 2, out)`.
  - After: `assertEqual({k: out[k] - base[k] for k in out}, {**dict.fromkeys(out, 0), 'refused': 2, 'resent': 2}, (base, out))`.
  - In a sabotage copy with `counts["refused"] += 2`, the **old** form (round 3's test file) gave `Ran 1 test in 16.971s` / **`OK`**: the hole.
  - The **exact** form gave `AssertionError: {… 'ended': 0, 'refused': 4} != {… 'ended': 0, 'refused': 2}`, `Ran 1 test in 16.983s` / `FAILED (failures=1)`.

## Item 2 — the code change `3b84cbc87`, from the bypass vantage

**What the bytes say.**
- The catch: `except RaiseException as exc:` → `said = exc.diag.message_primary or ""` → `if not any(word in said for word in _RESEND_REFUSALS): raise` → `_LOG.warning("reconcile: the schema refused the resend of delivery %s: %s", delivery_id, said)` → `counts["refused"] += 1`.
- `_RESEND_REFUSALS = ("already resent on ambiguity once", "may still be served")`.
- `_LOG = logging.getLogger(__name__)`.
- The format string has two fields only, the delivery id and the trigger's sentence. It has no name, number or address field.

**(a) Live, on a fresh tip database** (`r4/tools/probe5.py`, every case rolled back).
- A forged seal naming the row gives `RETURNED {'refused': 1}` and one `WARNING | reconcile: the schema refused the resend of delivery <id>: delivery <id>: it was already resent on ambiguity once — …`.
- The row's `recipient_ref` or `endpoint` in any log line: `False`. Its delivery id in the line: `True`.
- With the row's notice expired, the code's own check inside the transaction answers first: `RETURNED {'ended': 1}`, nothing logged.

**(b) The maker's sabotages, re-run in a copy of the export.**
- Log line removed: `AssertionError: no logs of level WARNING or higher triggered on packages.spine.notify.send`, `Ran 1 test in 16.947s` / `FAILED (failures=1)`.
- Narrowing removed: `AssertionError: RaiseException not raised`, `Ran 1 test in 17.037s` / `FAILED (failures=1)`.

**(c) My own sabotage: a temporary foreign BEFORE UPDATE trigger, inside the rolled-back transaction.**
- A sentence that merely **contains** "may still be served" ("door 5075 foreign guard: this write is refused, although the row may still be served by another wire"): **`RETURNED {'refused': 1}`, plus a WARNING carrying the foreign sentence.** The foreign refusal is counted, not raised.
- A sentence containing "already resent on ambiguity once": the same.
- A sentence with neither phrase: `RAISED RaiseException`.
- So matching by substring is not the right discriminator. Today no refusal a person is owed can be swallowed this way: grep finds both phrases only in 0129 (:259, :270), and no RAISE on the reconcile path interpolates free text. Advisory A1.

## Item 3 — assertion multiset, round-3 tip → round-4 tip (AST)

- `test_migrations.py`: 10 tests and 34 calls on both sides; markers 0 → 0. Only comments change, and the code AST is identical.
- `test_ac10_crash_replay.py`: tests 15 → **16**, calls 62 → 66, markers 0 → 0.
  - Removed: `assertGreaterEqual(out.get('refused', 0), 2, out)`, replaced by the exact dict-difference assertion.
  - Added: the new witness `test_a_REFUSAL_is_logged_by_its_row_and_a_FOREIGN_one_is_not_swallowed`, with `assertLogs(…, level='WARNING')`, `assertTrue([... delivery_id in m and 'already resent on ambiguity once' in m])`, `assertRaises(RaiseException)` and `assertIn('fills once', …)`.
- Nothing else was removed. Both changes are registered in entry 32, round 4, part 1 (:797–798), with before and after and their reds first.
- No assertion of an existing checker moved (:803). That matches the AST.

## Item 4 — ruling 123

- `git diff --name-only b53f41209..f2ae64dbd` lists 5 files: 0129, the register, `send.py`, the harness, `test_migrations.py`.
- Its intersection with the tip contract's 14 bound files is `[]`.
- `tools/stranger_sources.json` is byte-identical (`cmp` 0). `check_source()` gives `PASS`, exit 0.

## Item 5 — append-only

- `git diff --numstat b53f41209..f2ae64dbd -- exchange/CHECKER_CHANGES.md db/migrations/0129_…sql` gives `24 0` and `24 0`.
- `main`'s register is a byte-prefix of the tip's: `True`, 188774 → 220979 bytes.
- **The revert line.** The register's literal line (:806) equals `git log --format=%h a2eed0dfb..acd983eb5`: 29 commits, `diff` empty. The record names `f2ae64dbd` in words.

## Item 6 — modules, one per call, from the export, worker 5075

The capture times confirm the runs were one after another (13:08:49 → 13:14:42).

| run | result | exit |
|---|---|---|
| `test_ac10_crash_replay` (full default) | `Ran 16 tests in 143.338s` / `OK`. Table: `SEED 20261011, 100 trials per point per channel, 1000 rows`, no SMOKE line, 0 FAILED rows; 400 driven once / 301 resent once / 151 reconciled / 148 duplicate visible and linked | 0 |
| `test_migrations` | `Ran 10 tests in 0.418s` / `OK` | 0 |
| `test_schema_immutability` | `Ran 5 tests in 17.674s` / `OK` | 0 |
| `test_send_worker` | `Ran 20 tests in 17.017s` / `OK` | 0 |
| `test_restore_reach` | `Ran 16 tests in 17.087s` / `OK` | 0 |
| `test_suite_integrity` | `Ran 6 tests in 37.903s` / `OK` | 0 |
| `test_fictional_register` (indexed copy: 1757 files, equal to the tip tree outside the walls) | `Ran 13 tests in 11.648s` / `OK` | 0 |
| `test_stranger` (the same indexed copy) | `Ran 34 tests in 4.740s` / `OK` | 0 |
| apply harness (`python3 -I -B`, `spine-scratch-pg-5075`) | `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`; prints `• the resend's seal is kept (0129 round 3): …` | 0 |

- `archmap --check`: byte-equal, exit 0.
- **The person-data guard** (`non_fictional_pii` from the export's `pii.py`, one `git diff --no-renames --text` per path): `clean over 137 added line(s) in 5 file(s)` over `b53f41209..f2ae64dbd`. 137 is the sum of the numstat additions. Over the whole unit: `clean over 2493 added line(s) in 19 file(s)`.

## BLOCKING

**None.**

## Advisory

- **A1. The narrowed catch matches by substring, so a foreign refusal that contains either phrase is counted and logged instead of raised.** Measured in item 2(c) for both phrases.
  - 0129's two messages begin `delivery <uuid>: …`, so they cannot be anchored at the start of the message.
  - Cure: give the two RAISEs in `an_ambiguous_send_is_resent_once` a `USING ERRCODE = '23514', CONSTRAINT = '<name>'`, as 0129's own `resend_seal_immutable` does, and match `exc.diag.constraint_name`. That function's text is not pinned by the matrix; only `delivery_moves_are_lawful` is.
  - The code comment and :797 say "a plpgsql RAISE carries no constraint name". That is true of these two RAISEs as written, not of plpgsql: in round 3 I measured `diag.constraint_name = 'resend_seal_immutable'` on the seal guard.
  - A second consequence of the narrowing: a foreign refusal such as "fills once" now propagates, by design. It aborts the tenant's reconcile at that row on every beat (the round-2 A2 class, made loud), and the beat's catch reports it as `reconcile: {error: …}`.

## Could not verify

- Door 5074's round-4 verdict.
- STAGING-1's investigation: it is in the hand's untracked records; I did not read it.
- Modules outside my list, which I did not run: `test_cascade_wire`, `test_delivery_receipt_matrix`, `test_tenancy_guard`, journeys 3 and 4, `test_workorder`, `test_console_lexicon`, `test_governed_handoff_races`, and the web suite.
- Remote refs and CI's Python 3.12. Every run here used local `python3` 3.14.3.

RULING 123: not engaged (measured)

SAFE
