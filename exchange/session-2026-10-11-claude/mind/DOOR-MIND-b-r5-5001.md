*Saved verbatim by the orchestrating hand from worker 5001's round-5 SubagentHandback message (DOOR-MIND-b round 5, the ruling-64(b) door over maker 4975's round-5 delta 54ecbde62..52ae908b0; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:33 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5001, round 5: ruling 64(b) over the mind unit's round-5 delta `54ecbde62..52ae908b0`

**Verdict: SAFE.** B1 is cured as driven: `'Infinity'` is refused at the seat for every price column, and no admissible price makes the sum NaN, even with a NULL-count row present. My four round-4 sabotages now fail the witness. Nothing existing was removed or weakened, and `test_migrations` is unchanged with its anchor at 109.

One thing matters before landing (A1). The round's damper-fixture change moved the floor sweep's cards onto the `authenticated_member` tier. Phase-1 production writes only `unverified`, and a tripwire lowering keyed on that tier now passes every module I ran. It failed at `54ecbde62`.

**State** (`date`, IST):

| when | time | HEAD | porcelain | containers named 5001 |
|---|---|---|---|---|
| open | Mon Oct 12 01:57:20 2026 | `52ae908b0f5fd652e8c975233f50f150e55d0fdd` | 0 | 0 |
| close | 02:28:20 | `52ae908b0…` (unchanged) | 0 | 0 |

- Thirteen commits over `54ecbde62` (`46e8959f1` … `52ae908b0`); 6 files, +293/−30. My scratch directory was absent at the start.
- The worktree did not move during this review. It was used read-only, for the module runs only.
- **Exports:** `git archive` of `52ae908b0`, and of `54ecbde62` for one comparison, both with the walled pathspecs excluded and confirmed absent.
- **Restores:** every sabotage was restored from git, and the driver printed "equal to <rev>: True" each time. At the end I compared each export's 547 files under `packages/`, `db/` and `evals/` with `git hash-object` against its commit's blobs: 0 mismatches for both. The leak file is removed.
- **Scratch deleted:** `ls` confirms `/private/tmp/claude-501/5001` is gone.
- I wrote nothing in any worktree. No `cd` was used, and `path` was never used as a shell variable.

**5. Modules and checks on the subject worktree at `52ae908b0`** (one module per call, `SPINE_TEST_WORKER=5001`):

| module or check | result | wall (date to date) |
|---|---|---|
| test_mind_claude | `Ran 21 tests in 105.820s` · `OK` | 01:59:08–02:00:56 |
| test_migrations | `Ran 10 tests in 0.637s` · `OK` | 02:01:04–02:01:05 |
| test_provider | `Ran 12 tests in 40.079s` · `OK` | 02:01:05–02:01:46 |
| test_spend | `Ran 11 tests in 37.897s` · `OK` | 02:01:54–02:02:32 |
| test_suite_integrity | `Ran 6 tests in 50.193s` · `OK` | 02:02:32–02:03:23 |
| `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 | 02:03:32 |
| person-data guard (`packages.spine.pii.non_fictional_pii` per file over the added lines of `git diff -U0 54ecbde62 52ae908b0`) | `added lines: 293 in 6 files`; files with non-fictional kinds: `{}` | 02:03:32 |

Porcelain was 0 after the runs.

**1. Enumeration** (my AST method: in every class method, each call whose name starts `assert` or `fail`, compared by its `ast.unparse` text).
- **test_mind_claude.py:** 102 assertion calls at `54ecbde62` and 116 at `52ae908b0`. Tests went from 18 to 21.
  - **Methods:** none removed. Four added: `_card` (a helper), `test_an_INFINITE_PRICE_is_REFUSED_even_to_the_OWNER`, `test_a_NON_FINITE_CEILING_is_REFUSED_at_the_READ`, and `test_a_COUNT_beyond_INTEGER_is_SEALED_as_a_flagged_ESTIMATE`.
  - **Added to existing methods:** `_report` gains `self.assertEqual(r.json()['disposition'], 'admitted', r.text)`; NO_ANSWER gains `…, 1, 'the slow pass never landed'`; the provider test gains an assembler leg (`assertRaises(_Rolled)` and `assertRaisesRegex(ValueError, 'ONE provider')`). The ClaudeWire usage table gains five cases; those are data, not new calls.
  - **Removed across the whole module (old multiset minus new): nothing.**
- **test_migrations.py:** the same blob at both commits (`8661781674847e3160bc9711a19dbcbbb5060892`), so it is unchanged. The anchor stays at 109 and the module passes.
- **The damper-fixture change.** `_report` now asserts admission, and the sweep's 14 cards enter through `intake.intake_report(..., verification_tier="authenticated_member", source_channel="member_web", intake_priority="normal")`.
  - The lexicon still floors those cards: the module passes with every sweep card at `('tripwire_lexicon', 'engaged', 1)`.
  - **But the sweep lost its bite on the production tier.** The API's `_witnessed_tier()` always returns `"unverified"` (`api/app.py:131–142`); my probe's card read `('unverified', 'member_web')`.
  - I drove **n4**: lower the overlay when U1 says `campus_relevant=False` *and* the report's `verification_tier` is `'unverified'`, at the route decision in `_run_pass`.
    - At **`54ecbde62`**: **RED** `FAILED (failures=2)`, the sweep's (relevant=False, emergency=True/False) cards, `('tripwire_lexicon', 'none', 1) != ('tripwire_lexicon', 'engaged', 1)`.
    - At **`52ae908b0`**: **GREEN** in test_mind_claude (`Ran 21 … OK`), test_living_loop (`Ran 20 … OK`) and test_journey_1_member_reports (`Ran 1 … OK`).
    - Product, unsabotaged at the tip: an API tripwire card with U1 not relevant lands at `('tripwire_lexicon', 'engaged', 'triage_review', 'none', 1)`. Under n4 it lands at `('tripwire_lexicon', 'none', 'triage_review', 'none', 1)`.
  - The `_card` docstring's reason, "the floor reads the intake tier and the overlay, never the verification tier", is true of the floor view. It does not hold for a sabotage that reads the tier. See A1.

**2. B1, driven cured** (the tip export). Fable has 7 `ai_runs` rows, 1 of them NULL-count (u5); haiku has 1 row, none NULL-count. The ceiling was tripped first. Each row below was seated as the owner, in a rolled-back transaction.

| seat | `claude-fable-5-1` | `claude-haiku-5-5` (control) |
|---|---|---|
| `'Infinity'` in usd_per_mtok_in / cached_in / out | REFUSED `ai_model_prices_are_numbers` (each column) | REFUSED (each column) |
| `'-Infinity'` | REFUSED `ai_model_prices_usd_per_mtok_in_check` | REFUSED |
| `'NaN'` | REFUSED `ai_model_prices_are_numbers` | REFUSED |
| finite 1e6 | ADMITTED; `reached=True spent=10200.000230900001`, a finite sum with the NULL-count row present | ADMITTED; `reached=True spent=1461.174` |
| finite 1e400 | REFUSED `NumericValueOutOfRange` | REFUSED |

**The ceiling row's own basis.** With `usd_month` set to the jsonb number `1e400` by the owner:
- Both readers raise `ValueError: the ai_spend_ceiling row's usd_month is not a finite number…`.
- A beat makes 0 provider connections, and its failure is that `ValueError`. The tripwire card lands at `('tripwire_lexicon', 'engaged', 'triage_review', 'none', 1)`, so the pass fails closed.
- **But the boot `assemble_understanding(tenant_id=T1)` and `console_health` also raise.** See A2.

**3. My sabotages re-driven** (tip export; each applied, test_mind_claude run whole, restored):

| id | sabotage | result |
|---|---|---|
| n3 | lower the overlay in walk's landed branch | **RED** `FAILED (failures=1)`: odd='a landed pass', `('tripwire_lexicon', 'none', 1) != ('tripwire_lexicon', 'engaged', 1)` |
| d5 | `_ingredients(…, check=False)` from the assembler | **RED** `FAILED (failures=1)`: `ValueError not raised` (the assembler leg) |
| v2 | 0130's CHECK floored at −1000 | **RED** `FAILED (failures=2)`: `t6c tokens_in -1: admitted`, `t6d tokens_out -1: admitted` |
| u5 | `_a_count`'s upper bound removed | **RED** `FAILED (failures=3)`: COUNT_beyond_INTEGER `Lists differ: [{… NumericValueOutOfRange …}] != []`; ClaudeWire `(1099511627776, 5) != (None, None)` and `(2147483648, 5) != (None, None)` |
| k5 | the key appended to an absolute path outside the scanned directory | **GREEN, as I left it**: `Ran 21 … OK`; 8 occurrences in the file. This is the residual the helper's docstring names |
| l1 | both guards keyed on `session_user` | **RED, as I left it**: `FAILED (failures=10)`, through the superuser-session legs (D1/D2/D4/D5, USAGE ×2, PATH_PIN ×2, t7, t8) |
| o1 | 0129's `c.oid OPERATOR(pg_catalog.=) TG_RELID` turned back into a bare `=` | **RED** `(leg='the ceiling') the ceiling: admitted`. **The shadow re-run is honest:** under o1, as shadowed `spine_app`, the qualified WHERE gives `OK rowcount=1, usd_month now 1000000000` (a real admission). The bare WHERE gives `OK rowcount=0, usd_month now 200` (the artifact), and does so unsabotaged too. Unsabotaged, the qualified WHERE is REFUSED by 0129 by name |
| o2 | 0130's `NEW.authority OPERATOR(pg_catalog.=)` turned back into a bare `=` | **RED** `(leg='a ratified price') a ratified price: admitted` |
| i1 | `'Infinity'` dropped from `usd_per_mtok_in` in the CHECK | **RED** `Infinity usd_per_mtok_in: admitted, and after a priced run and a NULL-count run the wall read (spend, reached) = (nan, False)` |
| **n4** | the tier-keyed lowering (see 1) | RED at `54ecbde62`; **GREEN at `52ae908b0`** |

- **c2/c3** (`FIRST_PASS_STEPS` and the published rates unpinned): not re-driven this round, and out of this round's brief.
- **The newly qualified WHEN and CHECK operators:** I did not drive them. They are bound by OID when the migration is applied, so as the maker says, no runtime witness can separate them.

**4. A6 (HARDENER-1):** round 5 changed only 0129 and 0130 among the migrations, and 0047 is untouched. I have nothing more to say on it.

## BLOCKING

**None.**

## Advisory

- **A1. The floor sweep now runs only on a tier that Phase-1 production never writes.**
  - Its 14 tripwire cards enter as `authenticated_member`, while every Phase-1 report carries `unverified` (`_witnessed_tier()`).
  - A lowering keyed on `unverified` plus U1 "not relevant" (n4) was red at `54ecbde62` and is green at the tip, across test_mind_claude, test_living_loop and journey 1. The product itself holds.
  - Only three witnesses still carry `unverified` tripwire cards (via `_report`): THREE_REPORTS (emergency=True, relevant=True), FAILING_PROVIDER, and the tripped breaker.
  - Cure, for the orchestrator to dispatch: give `_card` the production tier and channel. `intake_report` does not itself apply the damper's cap, so `verification_tier="unverified"` may be enough. I have not driven that. Alternatively, keep the four U1-answer cards on the API path.
  - I recommend this before landing: it is a coverage loss this round introduced on ruling 253's central condition.
- **A2. A non-finite ceiling basis fails the pass closed, but takes down two other things.**
  - The worker's boot raises: `assemble_understanding(tenant_id=…)` calls `spend_ceiling_reached`, and `main` does not catch it, so the whole worker exits, not only the mind. This is the same class as round 1's mixed-provider refusal.
  - `console_health` raises `ValueError`, while it catches only `psycopg.Error`, so the operator surface answers 500 rather than a stated field.
  - Only the owner can move that row (0129), so both are loud failures on a defective migration, not a runtime bypass. A stated console field would be kinder.
- **A3. The absolute-path key residual stays real** (k5, 8 occurrences). It is named in the helper's docstring and recorded by the maker under item 12.

## Could not verify

- **Whether a one-word `_card` tier change cures A1** without tripping some other intake limiter. Not driven, by design: a door does not make the cure it will judge.
- **c2/c3 this round:** not re-driven.
- **That n4 passes the full suite:** established only for test_mind_claude, test_living_loop and journey 1.
- **Not run:** the full oracle and the db-apply harness (the never-line), and CI on Python 3.12. Local was 3.14.3.
- **The maker's other runs** (test_model_routing, test_access_matrix, test_schema_immutability, test_living_loop, test_console, test_health_seam, test_fictional_register) are the maker's claim, except test_living_loop and journey 1, which I ran under n4 only.

SAFE
