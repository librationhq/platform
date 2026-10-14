*Saved verbatim by the orchestrating hand from maker 5021's round-6 SubagentHandback message (AC-10's re-key 0129 → 0130 on `claude/ac10-crash-5021`, `b999170f4..77b93485c`, proven on a scratch merge onto 659efeedd; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:24 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5021: AC-10 round 6, the re-key 0129 → 0130, on `claude/ac10-crash-5021` in `/Users/deepankerseth/Work/.libration-platform-worktrees/ac10-crash-5021`.

The re-key is done in two commits on top of `b999170f4`, and the scratch merge onto `659efeedd` is green on every run below. Two things differ from what the brief expected:
- **A third file conflicts in the merge:** `test_migrations.py` (4 hunks), besides the register and the map. Both sides append at the same four places, so this conflict is unavoidable.
- **The branch alone is red by construction.** It has no 0129, so `test_migrations_exist_and_gapless` refuses it, and its corpus counts 109 against the anchor's 110. It is green only merged onto main.

**State**
- Start, 18:01:24 IST: HEAD `b999170f4f766ccdf8e695259e7e35e113ec29af`, porcelain 0, 0 containers named 5021.
- Close, 18:21:42 IST: HEAD `77b93485cb72ea114db6bce77ee12e40d68de54b`, `status --porcelain --ignored` 0, 0 containers named 5021.
- Nothing pushed, no `gh`, no fetch. `659efeedd` was already in the shared object store and reached the probe through a local `git clone`. Nothing was written in H.
- I read both round-5 door reports whole.

**Commits (newest first)**
- `77b93485c` — the record: entry 32's round-6 note on the re-key.
- `40447c6ec` — re-key the migration 0129 → 0130 (main took 0129 for HARDENER-1).

**Every site the re-key moved** (`40447c6ec`, 16 files, +101/−70)
1. **The migration.** `git mv` to `db/migrations/0130_an_ambiguous_send_reconciles_or_resends.sql`. Inside it:
   - line 1 now starts `-- 0130 —`;
   - self-record `VALUES ('0129', …)` → `VALUES ('0130', …)`;
   - the `COMMENT ON COLUMN spine.restore_reach_tasks.reason` text `…, 0129)` → `…, 0130)`; this is catalog text, so it changes at runtime;
   - the two comments inside `delivery_moves_are_lawful`'s body. The matrix parses only that body's RAISE sentences, and none moved;
   - a dated RE-KEYED paragraph added to the header (9 lines).
   - The older header paragraphs keep 0129 on lines 5, 7, 14, 22 and 23: they describe the number as it then stood, and they name the hardener's own 0129.
2. **`test_migrations.py`** (+38/−16):
   - the key → `"0130": ["CREATE OR REPLACE FUNCTION", "DROP CONSTRAINT"]`;
   - every 0129 in its comment block, the KNOWN_WIDENINGS row → `("0130", "spine.restore_reach_tasks.reason", …)`, and the round-2 and round-3 re-measure notes — 15 occurrences in all;
   - added: a dated RE-KEYED comment, a round-6 note in `_WEAKENING`, a round-6 docstring paragraph and a round-6 assertion comment;
   - the anchor `109` → `110`. No assertion was added, removed or loosened.
3. **`test_delivery_receipt_matrix.py`:** the `LAW` path now points at `0130_…` (a functional change), plus 4 comments.
4. **`ARCHITECTURE_MAP.md`**, regenerated on the branch: the one row `0129_an_ambiguous…` → `0130_an_ambiguous…`. The branch's count stays 129, because it holds 0001–0128 and 0130.
5. **Prose and strings, "0129" → "0130" by occurrence:**
   - `apply_harness.py` 7: three printed lines and the `resolved_reason` literal "reached by hand (harness 0130 probe)";
   - `send.py` 12: one is a runtime string, so the ERROR line now reads "a trigger not 0130's refused delivery …"; no witness asserts that phrase;
   - `restore_reach.py` 5, `delivery_receipt_model.py` 2, `test_ac10_crash_replay.py` 5, `test_send_worker.py` 1, journey 3 6, journey 4 1, `lexicon.ts` 1 (a comment), `DESIGN.md` 2, `PROVISIONAL_SETTINGS.md` 2 (PS-105's row).
6. **`tools/stranger_sources.json`** (ruling 123):
   - journey 3: `b16876069b4119d7…` → `0d02dd2609c9acc9…`;
   - journey 4: `32dd9a5c376c0f24…` → `58cf8c9fb3ed6ea2…`.
   - Each refusal was recorded first:
     - with nothing re-bound, `test_stranger` gave `Ran 34 tests in 1.650s` / `FAILED (errors=44)`, each `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_3_recipient_guided.py`;
     - with journey 3 re-bound, `Ran 34 tests in 1.469s` / `FAILED (errors=44)`, each naming `packages/spine/tests/test_journey_4_maintainer_recovers.py`.
7. **The register:** append-only. A dated line says the number moved and why, inside the round-6 note.
   - It also records that main's own HARDENER-1 entry predicts the anchor would move "to 108". Measured, it is 110, because AC-10 adds three ALWAYS statements, not one.
   - Main's HARDENER-1 entry is also numbered **32**, so the two entry headings collide. The hand assigns this entry's number at landing; I edited no heading.

**The anchor, defined and counted**
- It is `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING`'s anchor. Over every `db/migrations/[0-9]*.sql`, each file goes through `packages/spine/tests/sqltext.strip_comments`. That scanner drops line and nested block comments, and keeps quoted strings and dollar-quoted bodies whole.
- ALWAYS is the sum of `len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE))`; RLS is the same with `ENABLE\s+ROW\s+LEVEL\s+SECURITY`.
- Measured with the test's own stripper (`scratchpad/5021/r6/anchor_5021.py`):

| Corpus | Migrations | ALWAYS | RLS |
|---|---|---|---|
| main `659efeedd` | 129 | 107 | 64 |
| AC-10's file alone | 1 | 3 | 0 |
| merged | 130 | **110** | 64 |

- The merged `test_migrations` is green on 110.
- No other count the branch pins moves: the gapless and release tests compute their own.

**The scratch merge** — kept for the doors at `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5021/r6/probe`
- Steps: a local clone of W at `77b93485c`, `checkout -b probe-merge 659efeedd`, `merge --no-ff --no-edit 77b93485c`, then commit `d7e6c0bd2` inside the probe only.
- The output: `CONFLICT (content)` in `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md` and `packages/spine/tests/test_migrations.py`. Everything else merged clean.
- An earlier probe of the re-key commit alone gave the same 3 files and 6 hunks. I replaced it with the fresh clone at the final tip.
- **The resolution rule:** both sides kept whole, main's first and the unit's after. Two lines can hold only one value each. It is scripted in `scratchpad/5021/r6/resolve_5021.py`, which the landing maker can reuse.
  - **Register (1 hunk):** main's HARDENER-1 entry (34 lines), one blank line, then AC-10's entry (223 lines).
  - **Map (1 hunk):** main's `0129_the_hardener…` row, then the `0130_…` row.
    - The Total row is the unit's, `65 | 95 | 234 | 64 | 52`, because main's row adds zeros; regeneration agrees.
    - `archmap --check` then refused two count lines, both merge artifacts (both sides made the identical change from the base). The first refusal:
      `archmap: ARCHITECTURE_MAP.md differs from regeneration at line 990` / `committed: **164 files** (… 155 match …)` / `generated: **165 files** (… 156 match …)`
    - Regenerated in the probe, the diff is exactly `990c990 **164 files**…155 → **165 files**…156` and `1162c1162 **129 migrations** → **130 migrations**`. After that: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
  - **`test_migrations.py` (4 hunks):**
    1. main's `"0129"` block, then AC-10's `"0130"` block, at the end of `ALLOWED_WEAKENINGS`;
    2. main's `_WEAKENING` note (107), then AC-10's three notes;
    3. main's docstring paragraph, a blank line, then AC-10's three paragraphs;
    4. main's anchor comments, then AC-10's, over **one** assertion: AC-10's `110`. Main's `…stripped), 107,` is dropped, because two assertions on one count cannot both hold.
  - One key per number afterwards: `"0129"` at line 1334, `"0130"` at line 1413.
- **The resolved files in the probe**, sha256/16 and numstat against `659efeedd`:

| File | sha256/16 | Numstat vs `659efeedd` |
|---|---|---|
| `ARCHITECTURE_MAP.md` | `baccfa12fa1d7895` | 7/4 |
| `exchange/CHECKER_CHANGES.md` | `84a1b0d022b8faf1` | 224/0 (append-only against main) |
| `packages/spine/tests/test_migrations.py` | `b4e1e64b58846079` | 128/1 |

**Runs on the probe merge** (`SPINE_TEST_WORKER=5021`, one per shell call)

| Run | Exit | Result |
|---|---|---|
| `test_migrations` | 0 | `Ran 10 tests in 0.467s` / `OK` |
| `test_migration_release` | 0 | `migration-release: current corpus 130 hashes and repeat verified` / `Ran 18 tests in 41.469s` / `OK` |
| `test_schema_immutability` | 0 | `Ran 5 tests in 21.952s` / `OK` |
| `test_ac10_crash_replay` (full default) | 0 | `AC-10 crash-replay table — SEED 20261011, 100 trials per point per channel, 1000 rows` / `Ran 17 tests in 138.015s` / `OK` |
| `test_delivery_receipt_matrix` (its LAW path moved) | 0 | `Ran 16 tests in 35.299s` / `OK` |
| `test_stranger` (re-bindings) | 0 | `Ran 34 tests in 4.440s` / `OK` |
| `test_journey_3_recipient_guided` | 0 | `Ran 1 test in 28.520s` / `OK` |
| `test_journey_4_maintainer_recovers` | 0 | `Ran 1 test in 26.527s` / `OK` |
| `test_hardener_names_its_catalogs` (main's witness) | 0 | `Ran 3 tests in 16.384s` / `OK` |
| `test_suite_integrity` | 0 | `Ran 6 tests in 35.953s` / `OK` |
| `test_fictional_register` | 0 | `Ran 13 tests in 12.041s` / `OK` |
| Apply harness (`python3 -I -B`, `spine-scratch-pg-5021`) | 0 | see below |
| `tools/archmap.py --check` (on the committed probe) | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

The harness printed:
- `• applied 0129_the_hardener_names_its_catalogs.sql · sha reconciled 919e8642d1ff…`
- `• applied 0130_an_ambiguous_send_reconciles_or_resends.sql · sha reconciled 14a7347293bb…` — the 0130 file's own sha256
- `• the exhausted send's word (0130, ruling 131)…`, `• the ambiguous send leaves (0130)…`, `• the resend's seal is kept (0130 round 3)… spine_app's refused by privilege (42501)…`
- `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`

The person-data guard over `b999170f4..HEAD`: `• person-data: ✓ clean over 561 added line(s) in 17 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`, exit 0. The 561 is higher than the numstat because the guard diffs with `--no-renames`, which counts the renamed file's 406 lines whole: 169 − 14 + 406.

**Clean-up**
- One run left `spine-intake-test-pg-5021` running (Up 2 minutes at close). By its start time it was `test_suite_integrity` or `test_fictional_register`. I removed it with `docker rm -f -v`; 0 containers named 5021 remain.
- `__pycache__` directories appeared in the probe despite `PYTHONDONTWRITEBYTECODE=1`. I removed them, and the probe's porcelain is 0. W's porcelain stayed 0 throughout.

**Files changed this round** (numstat `b999170f4..77b93485c`, sha256 first 16)

| File | Added / removed | sha256/16 |
|---|---|---|
| `ARCHITECTURE_MAP.md` | 1/1 | `0be03c82e2db871f` |
| `db/apply_harness.py` | 7/7 | `21e3fcc6d1ea8ab5` |
| `db/migrations/{0129 => 0130}_an_ambiguous_send_reconciles_or_resends.sql` | 14/5 | `14a7347293bb1158` |
| `design/console/DESIGN.md` | 1/1 | `f92774a9125b2f2a` |
| `exchange/CHECKER_CHANGES.md` | 68/0 | `3aa522f8856ab60a` |
| `exchange/PROVISIONAL_SETTINGS.md` | 1/1 | `2f83c718567674a9` |
| `packages/spine/notify/restore_reach.py` | 5/5 | `463da71ef4d664eb` |
| `packages/spine/notify/send.py` | 12/12 | `dd104c8d80cdb0cf` |
| `packages/spine/tests/delivery_receipt_model.py` | 2/2 | `285710dfd0ac699d` |
| `packages/spine/tests/test_ac10_crash_replay.py` | 5/5 | `e1992492d5bb4df6` |
| `packages/spine/tests/test_delivery_receipt_matrix.py` | 4/4 | `be2adbb875f6581e` |
| `packages/spine/tests/test_journey_3_recipient_guided.py` | 6/6 | `0d02dd2609c9acc9` |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | 1/1 | `58cf8c9fb3ed6ea2` |
| `packages/spine/tests/test_migrations.py` | 38/16 | `29932b26e402c53a` |
| `packages/spine/tests/test_send_worker.py` | 1/1 | `0a9983b41aa13bf4` |
| `tools/stranger_sources.json` | 2/2 | `e42cce04115b2f20` |
| `web/src/console/lexicon.ts` | 1/1 | `5fd22f83a974346e` |

**Not done, or not as the brief expected**
- **`test_migrations.py` conflicts (4 hunks).** The brief allowed conflicts only in the register and the map. Both sides append at the same four places, so this file cannot merge clean. The resolution is above and scripted.
  - The alternative: merge `659efeedd` into the branch as a commit on top, which would make the landing conflict-free and the branch green on its own. That is your call.
- **The branch alone is red** (gapless, and 109 against the anchor's 110). It is green only merged.
- **Not run:** the web suite (the one `lexicon.ts` change is a comment), and the round-5 advisories (5075 A1–A3, 5074 A-r5-1), which were out of this round's scope.
- **I did not edit main's HARDENER-1 register text** ("anchor to 108", entry "32"). My note corrects the 108 by a dated line; the entry number is the hand's to assign.

**Doors owed:** 5074 and 5075, round 6, on `b999170f4..77b93485c` and on the probe merge. 5075 also covers the two ruling-123 re-bindings.

**Revert, newest first:**
`git revert 77b93485c 40447c6ec b999170f4 9da80df3b b55087eff f2ae64dbd acd983eb5 3b84cbc87 4bccfe221 fb29b002e e2e4acb2d 42ccc270f 45357fc1b b53f41209 25056ee78 a87ec0add 0ba336ede 62a2cfdf9 d8b770aaf e4717859e c090188ef 8384c370b 98e8d5970 3dc0aec96 de6b94150 e67c26d64 6f36b199c ab3114b21 0ab86deae 60f34bc55 f7b23a085 09c46cbf5 0165f9073 7be70b5b1 1e2ff22ea`

77b93485cb72ea114db6bce77ee12e40d68de54b
