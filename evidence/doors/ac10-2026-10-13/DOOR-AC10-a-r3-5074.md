*Saved verbatim by the orchestrating hand from door 5074's round-3 SubagentHandback message (DOOR-AC10-a round 3: the ordinary door over AC-10's round-3 delta `e4717859e..b53f41209` on `claude/ac10-crash-5021`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:40 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5074, round 3: the ordinary door's re-read of AC-10's round-3 delta `e4717859e..b53f41209` on `claude/ac10-crash-5021` (6 commits, 8 files, +352/−29). Report-only: nothing edited, committed, pushed or fetched; no `gh`.

**Verdict: SAFE.** The round-3 product change works and hides no refusal a person is owed. Six of my seven round-2 advisories are cured; A5 is unchanged and stays with the founder. Every module, the floor and the web suite are green, and every bite reproduces. Two new advisories: a TRUNCATE claim in a checker comment goes beyond its evidence, and a refusal reaches the operator only as an INFO count.

**Opening (measured).**
- Clock (`date`): start 12:17:23 IST, close 12:38:55 IST, 2026-10-12.
- W's HEAD: `b53f412093b72166bf1264575226d4a9d9b214a5` at start and close. `status --porcelain --ignored` gave 0 lines both times.
- Containers named 5074: 0 at start, 0 at close.
- Read in full first: the maker's round-3 report, my round 2 (`DOOR-AC10-a-r2-5074.md`) and door 5075's round 2 (`DOOR-AC10-b-r2-5075.md`).
- Export: `git archive b53f41209 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. Walled names in the listing: **0**.
- The two files I sabotaged digest as the maker's table says: `send.py` b52db77af50a0f90 and `restore_reach.py` 7d3ff00d3698221e.
- How I ran things:
  - Every test used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5074 python3 -P`, one module per call.
  - Where output went through `grep`, I read unittest's own result lines, not the pipe's exit status.
  - Each sabotage was an exact-match edit, restored by `cp` and checked with `cmp` (`restored, cmp equal` after every one).

## Item 1: my round-2 advisories, against the bytes

| # | Status | Evidence |
|---|---|---|
| A1 | Cured | Entry 32, round 3 part 1: "`ARCHITECTURE_MAP.md` belongs in both counts: `packages/spine/tests/test_archmap.py` reads it … round 1 touched **seven** … round 2 **eleven**". |
| A2 | Cured | The record now carries the literal line `git revert 25056ee78 … 1e2ff22ea` (21 commits); the line equals `git log --format=%h a2eed0dfb..25056ee78` (`diff` printed nothing). `b53f41209` is named in words ("the commit carrying this note first"). That is complete, since a commit cannot hold its own hash. |
| A3 | Cured | See below. |
| A4 | Cured | 0129 header `:115–120`: "the seal this schema writes carries no `window_minutes` … The window … lives in the paired `delivery.state_changed` seal's `detail` sentence". |
| A5 | Unchanged | PS-104's 60 s is still below PS-9's planned 300 s. `exchange/PROVISIONAL_SETTINGS.md` is untouched this round. It is the founder's, in batch item 50, so not blocking. |
| A6 | Cured | `test_ac10_crash_replay.py:162`: `UNKNOWN = timedelta(seconds=send_mod.SEND_UNKNOWN_SECONDS)`. |
| A7 | Cured | The original "DELETE an unfolded staged seal" (`:96`) stays (append-only), followed by a dated correction (`:99–115`): "folded or not"; the `folded` flip is "the ONLY write a staged resend seal admits". Entry 32 carries the same correction. |
| A8 | Cured | Entry 32, round 3 part 1 assigns the red shapes per commit: counts at `f7b23a085`; the schema refusal escaping the loop from `60f34bc55`; counts again from `62a2cfdf9`. |

**A3 in detail.**
- The code: `send.py:1942` has `except RaiseException:` → `counts["refused"] += 1`, with `refused` added to the return. `restore_reach.py:297` makes `_EXHAUSTED` true when `attempt_count > %(resends)s` OR a `delivery.resent_on_ambiguity` naming the row exists in `event_staging` or `events`, narrowed by the notice's card.
- **My reset shape, driven through one whole `worker.beat`** (`probes/probe_r3.py` on a fresh database):
  - Setup. Notice A: resent once, lost again, then `attempt_count` reset to 0 by a raw UPDATE and aged 25 minutes. Notice B: ambiguous, aged 16 minutes, so the loop meets it after A.
  - `[beat] dispatch.reconcile: {'reconciled': 0, 'resent': 2, 'waiting': 0, 'exhausted': 0, 'raced': 0, 'ended': 0, 'refused': 2}`
  - `[beat] last_inch: {'opened': 1, 'standing': 0, 'refused': 0}`
  - `errors: {}`
  - After the beat:
    - A's rows are unchanged at `('outcome_ambiguous', 0)`, with 2 resend seals.
    - B's rows are `('gateway_accepted', 2)` and `('dispatched', 2)`, one provider send each.
    - A's last-inch task reads `('outcome_unknown', …)`. The beat's own last-inch step opened it, so a later read shows it as standing.
  - **The refused row is counted on itself, the row after it is reached, and the exhausted person gets their human.**

## Item 2: the product change in `62a2cfdf9`

**Where the refusal is counted and logged.**
- Counted as `refused` in `reconcile_ambiguous`'s return.
- `_dispatch` includes `reconcile` whenever any count is non-zero.
- `run_forever` → `_log_beat` writes one **INFO** line. My captured line: `"reconcile": {"reconciled": 0, "resent": 2, "waiting": 0, "exhausted": 0, "raced": 0, "ended": 0, "refused": 2}`.
- It is not in `out["errors"]`, and the line carries neither a delivery id nor the refusal sentence.

**Does the catch hide anything a human should see?**
- **The person: no.** The seal-keyed exhaustion still opens their task (probe above).
- **The operator: partly.** On a code path, the once-bound refusal can now only follow a raw writer changing `attempt_count`, which is a tamper or manual-repair signal. It now reaches the operator as an INFO count without the sentence. Round 2 carried the sentence under `dispatch.reconcile.error`, though the loop aborted. See A-new-2.

**Does keying on the seal change who gets a task on main's paths? No.**
- Main has no producer of `delivery.resent_on_ambiguity` (0002:69 registers the word; only 0129 writes it), so main's ambiguous rows carry no seal and the new legs are false.
- `test_restore_reach`: `Ran 16 tests in 16.263s` / `OK`.

**Sabotages, re-driven.**
- Catch removed (`except RaiseException` → `except ZeroDivisionError`): red at `:923`, `psycopg.errors.RaiseException: delivery 239f0b16-…: it was already resent on ambiguity once — the bound is one resend, and the first one's seal is on the record` / `FAILED (errors=1)`.
- Seal legs removed: red at `:934`, `AssertionError: Lists differ: [] != [('outcome_unknown', True)]`.

## Item 3: `0ba336ede`, the two exact assertions

**The ended witness.**
- Before: `assertEqual(out["resent"], 0, out)`.
- After: `assertEqual({k: out[k] - base[k] for k in out}, {**dict.fromkeys(out, 0), "ended": 2}, (base, out))`.

**The bound witness.**
- Before: `assertEqual(again["resent"], 0, again)` and `assertGreaterEqual(again["exhausted"], 2, again)`.
- After: the same exact form with `"exhausted": 2`.

**The baselines.**
- `base` is one `reconcile_ambiguous` call at the same clock, taken before the witness's own notice exists. Its seams are plain `Provider`s with empty logs.
- It writes nothing, because `setUp` ends every earlier notice first, so leftover rows count only as `ended` or `exhausted`.

**"The shared campus did not force the loosening" is true at the tip.**
- Both witnesses are green with exact counts in the full module run.
- Both of the maker's bites reproduce exactly:
  - In-transaction ended check removed: red at `:961`, `{… 'exhausted': 0, 'raced': 0, 'ended': 0, 'refused': 2} != {… 'ended': 2, 'refused': 0}`.
  - Code bound removed: red at `:866`, `{… 'exhausted': 0, 'raced': 0, 'ended': 0, 'refused': 2} != {… 'exhausted': 2, … 'refused': 0}`.

## Item 4: the record and the note (`25056ee78`, `b53f41209`)

- **Append-only.** `exchange/CHECKER_CHANGES.md` over the round: `25 0` (25 added, 0 removed).
- **Quotations of the round-2 verdicts.** Checked against the saved reports:
  - Mine: "**Verdict: SAFE.**" is verbatim (`DOOR-AC10-a-r2-5074.md:5`). "eight advisories" is right (A1–A8). "BLOCKING — **None.**" renders the heading and its `**None.**` line in one line; the words are right.
  - Door 5075's: "Journey 4 re-binding … **NO**" and "Journey 3 re-binding … **NO**" are verbatim with ellipses (`:129–130`). "REFUSED" is verbatim (`:175`).
  - The B1 quote is a verbatim prefix of `:134`, but the bold is closed early: the report's bold runs on through "…the first time unsealed." Trivial.
- **Changed checker assertions.** Both are quoted before and after, refusal first:
  - `test_migrations`: anchor `107` → `109`, refusal `AssertionError: 109 != 107`.
  - `db/apply_harness.py`: probes added, plus the one reorder.
  - "No other existing checker moved in round 3" agrees with the numstat.
- **The new module's own changes and every round-3 red are listed.**
- **The doors owed are named:** door 5075's vantage first, then mine.

## Item 5: runs

**Modules** (from the export unless noted). All passed.

| Module | Result | Exit |
|---|---|---|
| `test_ac10_crash_replay` (full default) | `Ran 15 tests in 125.109s` / `OK` | 0 |
| `test_send_worker` | `Ran 20 tests in 16.668s` / `OK` | 0 |
| `test_cascade_wire` | `Ran 11 tests in 16.101s` / `OK` | 0 |
| `test_delivery_receipt_matrix` | `Ran 16 tests in 36.665s` / `OK` | 0 |
| `test_restore_reach` | `Ran 16 tests in 16.263s` / `OK` | 0 |
| `test_migrations` | `Ran 10 tests in 0.406s` / `OK` | 0 |
| `test_schema_immutability` | `Ran 5 tests in 18.500s` / `OK` | 0 |
| `test_tenancy_guard` | `Ran 11 tests in 17.766s` / `OK` | 0 |
| `test_suite_integrity` | `Ran 6 tests in 38.979s` / `OK` | 0 |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 12.278s` / `OK` | 0 |
| `test_stranger` (indexed copy) | `Ran 34 tests in 4.773s` / `OK` | 0 |
| `test_journey_3_recipient_guided` | `Ran 1 test in 29.591s` / `OK` | 0 |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 27.441s` / `OK` | 0 |
| `test_console_lexicon` | `Ran 17 tests in 0.376s` / `OK` | 0 |
| `test_workorder` | `Ran 76 tests in 19.444s` / `OK` | 0 |
| `test_governed_handoff_races` | `Ran 57 tests in 403.941s` / `OK` | 0 |

- **The floor table** (from the `test_ac10_crash_replay` run): `AC-10 crash-replay table — SEED 20261011, 100 trials per point per channel, 1000 rows`; 400 driven once / 301 resent once / 151 reconciled / 148 resent with the duplicate visible and linked; 0 rows read FAILED.
- **The indexed copy:** the same tar, `git init` + `add -A`. It holds 1,757 indexed files, equal to the tip's tracked files outside the walls.
- **Map:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Web:** `npm --prefix <export>/web ci` exit 0, then `npm --prefix <export>/web test` gave `Test Files 11 passed (11)` / `Tests 371 passed (371)`, exit 0. `node_modules` was deleted with the export.
- **Person-data guard** (`evals/check_landing.check_person_data` with the export's `pii.py`, asked of W's git):
  - Round 3, `e4717859e..b53f41209`: `• person-data: ✓ clean over 352 added line(s) in 8 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`.
  - The whole unit, `a2eed0dfb..b53f41209`: `✓ clean over 2359 added line(s) in 19 file(s)`.

**Close.**
- W's HEAD is unchanged and its porcelain empty. Containers named 5074: **0**. H's porcelain still has its 5 entries.
- The export (with its `node_modules`), the indexed copy, the tar and the backups are deleted.
- Logs, `probe_r3.txt` and `revert_line.txt` remain in `…/scratchpad/5074/r3/`. The scripts are in `…/scratchpad/5074/probes/` (`probe_r3.py`, `sab3.py`).

## BLOCKING

**None.**

## Advisory

- **A-new-1. A checker comment claims a live TRUNCATE probe that does not exist.**
  - `test_migrations.py:1363–1365` (the 0129 authorization comment's round-3 correction) says "every other UPDATE, a DELETE and a TRUNCATE are refused named="resend_seal_immutable", LIVE in db/apply_harness.py as spine_app and as the owner".
  - `db/apply_harness.py` has no TRUNCATE probe for `spine.event_staging`. Its four TRUNCATE mentions are `tenant_send_freeze` and `send_policy` (`:1637–1686`). The maker's report says why: 0127's `eh_staging_no_truncate` fires first.
  - The TRUNCATE guard is witnessed only in `test_the_SCHEMA…`, for the owner. The DELETE probe is also owner-only, because `spine_app` holds no DELETE.
  - The sentence needs a dated correction. This is also door 5075's checker-register vantage.
- **A-new-2. A schema refusal reaches the operator as a bare INFO count.**
  - The per-row catch counts `refused` with no delivery id and no sentence.
  - It is broad: it would also absorb any other trigger refusal on the reconcile path, such as 0071's "fills once" receipt guard, though no product path puts a receipt on an ambiguous row today.
  - On a code path, the once-bound refusal implies a raw writer changed `attempt_count`. Recording which rows and which sentence (records, never people), or narrowing the catch to 0129's two sentences, would keep that signal.
- **A-new-3. The new refused-row witness is not exact.** `test_a_REFUSED…` asserts `assertGreaterEqual(out.get("refused", 0), 2, out)`. The per-row state assertions beside it compensate. `0ba336ede`'s baseline technique would make it exact, the same class as door 5075's round-2 A3.
- **A5 (round 2), unchanged:** PS-104's 60 s is below PS-9's 300 s. This is the founder's decision, batch item 50.

## Could not verify

- **The apply harness** was not on this round's list, so I did not run it. Its round-3 probes rest on the maker's run (`db-apply: GREEN`) and on door 5075.
- **The `test_migrations` refusal clock** (`109 != 107` recorded before its commit) is door 5075's vantage.
- **Other tests that delete staged rows** were not run: `test_console`, `test_console_quarantine`, `test_human_act_actor` and `test_damper` (grep). They delete or truncate `spine.event_staging`, and the new guard refuses any of that touching a resend seal. None of them produces resend seals as far as I read, but I did not run them.
- **Multi-process workers, real adapters, the twelve sealed boundaries, CI's Python 3.12** (all runs used this machine's Python) **and the full oracle.**

SAFE
