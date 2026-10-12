*Saved verbatim by the orchestrating hand from worker 4975's round-2 SubagentHandback message (M-MIND round 2 on doors 5000/5001; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:22 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4975, round 2 on `claude/mind-claude-4975`

Built on round 1 (`0deb5b21d`). Head is now `6a9549d2779c38dc48c0630a4f244ca3b361be04`, local only, not pushed or fetched. Tree clean (porcelain 0). Containers for 4975 at the end: 0; I removed the one test_access_matrix leaves behind. Done: all of (i), A8 and A7. **Not done: A6.** That one is a fork for you, explained below.

**Commits** (numstat added/removed):
- `4bd25e830` witnesses: test_mind_claude 117/23
- `6ddd36c46` wording: PROVISIONAL_SETTINGS 3/3, pipeline.py 3/2
- `0842db408` 0129 migration 74/0, test_migrations 14/1, test_mind_claude 28/0
- `2b79c9e2f` database clock: test_mind_claude 27/2, spend.py 22/5
- `415115983` regenerated map 3/2
- `6a9549d27` CHECKER_CHANGES entry 33/0

**(i) The witnesses.** The product did not change, so the module was green first (`Ran 8 tests in 102.068s · OK`); each door sabotage was then applied and restored, with the sha256 re-checked equal each time:
- **A1** (floor runs over all four U1 answers and, past the gate, every U4 urgency; ten tripwire reports). Under a4: `(relevant=False, emergency=True, urgency=None)` and `(relevant=False, emergency=False, urgency=None)` both fail with `AssertionError: Tuples differ: ('tripwire_lexicon', 'none', 1) != ('tripwire_lexicon', 'engaged', 1)`, `FAILED (failures=2)`. This replaces the old floor test; its removed assertions are listed verbatim in the entry.
- **A3** (key leg now reads stdout, stderr and `/api/console/health`). Under k1: `AssertionError: '<KEY>' unexpectedly found in '<KEY>\n'` in both key legs, `FAILED (failures=2)`. The key is the test's fictional fixture, redacted here.
- **A4** (u4 seated on fireworks). Under d1: `AssertionError: ValueError not raised`.
- **A5** (constants pinned to ruling 253's literals). Under c1: `AssertionError: 'claude-fable-5-1' != 'claude-haiku-5-5'`.
- **A13** (`worker.main(["--once"])` with the key placed and a tripped ceiling). With main's `tenant_id=` reverted: `AssertionError: 'understanding: spend ceiling reached — … until the UTC month turns' not found in [...]`.
- **Wording** (5000 A3 and A7, words only, so there is no red to show):
  - PS-104/105 are now set by "the hand (ruling 255; maker 4975's measurement)" and bind the fictional campus only.
  - PS-104 is per pass. PS-105 holds only at the default `--interval`.
  - The section now says the seated ceiling counts only the mind's `ai_runs`, per tenant, with paid reviews uncounted (item 27 pending).
  - The pipeline comment names `pairs[step][0]`.
  - I edited these unlanded rows in place; the PS-104/105 id collision (5000 A2) is still open.

**A8.** The ceiling is not its own table. It is one row of `spine.send_policy` (0067; key `ai_spend_ceiling`, seeded 0080, ratified 0082). A table-level REVOKE would have broken two things: the console's freeze switch (`notify/freeze.py` updates the `global_send_freeze` row of the same table) and test_access_matrix's runtime rule (`spine_app` holds SELECT, INSERT and UPDATE on every spine table). So 0129 adds a row trigger instead: `send_policy_ceiling_moves_by_migration`, `WHEN (OLD.policy_key = 'ai_spend_ceiling')`, `ENABLE ALWAYS`. It refuses with `insufficient_privilege` for any role that is not a member of the table owner's role. The header notes the 0129 collision.
- Red before 0129: `AssertionError: unexpectedly None : spine_app raised its own ceiling`. Green after.
- Sabotage, the guard widened to the whole table: `psycopg.errors.InsufficientPrivilege: … spine_app may not change it` on the `blast_radius_cap` control.
- test_migrations' ALWAYS anchor went red as predicted (`AssertionError: 107 != 106`) and was re-measured to 107 in the assertion and its three prose places.

**A7.** Red: `AssertionError: False is not true : a process clock a month behind reopened a tripped month`. With no `now` given, both readers now window the month by the database's `now()` in UTC (`_db_now`); green after. Sabotage, the process clock restored in `spend_ceiling_reached` alone: the same AssertionError.

**A6 not built: it would need a guard exemption, and my walls forbid weakening a check.**
- A SECURITY DEFINER reader is refused by `db/apply_harness.py`'s definer check, which covers every non-system schema; the doors behind that check are named in the file at :480–503.
- A global insert-only token ledger would need a `GLOBALS` entry, which exempts the table from the FORCE-RLS census.
- Options:
  - (1) The ledger table, filled by an AFTER INSERT trigger on `ai_runs`, insert-only, token counts that cannot go negative. Nothing in it can lower the sum.
  - (2) The definer function plus a pinned single-function exemption in the harness. This reopens the attack class the harness was written against.
  - (3) Keep the wall per tenant; one tenant runs today.
- First recommendation: (3) now and (1) before a second tenant is seated. Second: (1) now.
- The paid-review share remains uncounted by code; the entry says so.

**Entry heading:** `## 32 · 2026-10-11 — the mind on Claude, round 2: its witnesses widened, the spend ceiling guarded at its row (0129), the month on the database's clock; the migration corpus's ALWAYS anchor moves 106 → 107 (M-MIND, maker 4975; rulings 64, 89 and 235)`. The number is provisional.

**Runs at the head** (every one exit 0, OK; `SPINE_TEST_WORKER=4975`, one module per call):
- test_mind_claude: 10 tests, 40.585s
- test_model_routing: 17, 37.733s
- test_living_loop: 20, 40.499s
- test_pipeline: 82, 73.500s
- test_access_matrix: 6, 21.084s (container removed)
- test_migrations: 10, 0.465s
- test_schema_immutability: 5, 20.546s
- test_tenancy_guard: 11, 18.823s
- test_suite_integrity: 6, 39.098s
- test_fictional_register: 13, 12.425s
- `archmap --check`: `ARCHITECTURE_MAP.md is byte-equal to regeneration`
- Person-data scan with `pii.non_fictional_pii` over every added line of `0deb5b21d..HEAD`: 324 lines (equal to the numstat total), 0 hits.

**Not run:** test_spend, test_provider's spend legs and test_console. They read the `spend.py` change but are outside your list. From reading test_spend: it calls the readers without `now` and stamps rows with the database's `now()`, so its legs fall on the same instant. That is reasoned, not run. The db-apply harness was not run either (part of the oracle); 0129 adds no definer and no table. Local Python is 3.14.3; CI runs 3.12, not run.

**Revert (newest first):** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/mind-claude-4975 revert 6a9549d27 415115983 2b79c9e2f 0842db408 6ddd36c46 4bd25e830`. A lone revert of a single commit has not been measured. `0842db408` must never be reverted before `415115983`.

6a9549d2779c38dc48c0630a4f244ca3b361be04
