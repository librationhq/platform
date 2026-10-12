*Saved verbatim by the orchestrating hand from worker 5000's SubagentHandback message (DOOR-MIND-a, the ordinary door over the mind on Claude; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:46 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5000 — the mind on Claude (M-MIND, maker 4975), subject `claude/mind-claude-4975` at `0deb5b21d`

**Measured opening.** Clock (`date`, IST): first command at 16:18:44, scratch deleted at 16:42:58, Sun Oct 11 2026. Subject HEAD before and after: `0deb5b21df2d4ebb9f886d9fc5704c6b361c5cbb`, unchanged. The subject is one commit over `a2eed0dfb` (`git log --oneline -3`). Porcelain line count of the subject worktree (`git status --porcelain | wc -l`): **0 before, 0 after**. Containers whose name carries 5000 (`docker ps -a --filter name=5000`): 0 at the start, **0 at the end**. Local `python3`: 3.14.3. I edited nothing in the subject worktree. Sabotages ran in a `git archive` export under `/private/tmp/claude-501/5000/`, built with the walled pathspecs excluded. The tar listing held 0 walled entries (`tar -tf … | grep -c -E 'sheets/|founder-lane/|sealed-lane/|DOSSIER|crucible/ANSWERS|.env'` → `0`). That scratch is now deleted. I read `exchange/THE_HANDOFF.md` §8 and §8.8 before running any command chain.

**(1) The diff.** `git diff --numstat a2eed0dfb 0deb5b21d`: ARCHITECTURE_MAP.md 2/1 · evals/mind_cost.py 124/0 · exchange/PROVISIONAL_SETTINGS.md 10/0 · packages/spine/tests/test_mind_claude.py 491/0 · understand/pipeline.py 4/1 · understand/router.py 26/0 · worker.py **112/39**. That matches the maker's table. router.py adds only lines 71–95: the four constants and their comments, with no logic. pipeline.py changes one docstring, at lines 1417–1420. ARCHITECTURE_MAP.md changes the file count from 163 to 164 and adds one list row. worker.py, by function:
- Lines 293 and 300: imports of `STEPS` and `spend_ceiling_reached`. Nothing runs from them alone.
- `understanding_gaps` docstring, +4 lines: docstring only.
- `_ingredients`:
  - Docstring rewritten, and comment blocks added ("THE WILDCARD MUST STAND", "ONE PROVIDER PER PASS", a `ponytail:` line, "EVERY ROUTED PAIR"). Words only.
  - **Behaviour:** lines 2060–2061 still require the wildcard, then read every step's route (its own row, else the wildcard).
  - **Behaviour:** lines 2071–2077 are new. More than one provider across the routes raises `ValueError`.
  - Line 2078: the key name now comes from `wildcard.provider`. That is the same value as before.
  - **Behaviour:** lines 2091–2093 price every distinct routed pair; before, only the wildcard's pair was priced.
  - `route` is renamed to `routes`.
- `assemble_understanding`:
  - **Behaviour:** the signature gains `tenant_id=None` (line 2116). The docstring gains 18 lines.
  - **Behaviour:** lines 2203–2207: the provider comes from `routes["u1"]`, and `pairs` is built per step. On the witnesses' explicit-model path every step gets the same pair, as before.
  - The pair-validation refusal moved into a loop. Its concatenated message text is identical to the old one.
  - **Moved:** the `build_call(...)` keyword block moved out of `Understanding(...)` into the `calls` comprehension (line 2218). The keywords are identical, plus one added comment line ("The Anthropic factory does not take it").
  - **Behaviour:** lines 2231–2235 use one call when there is one model, otherwise a dispatcher by `pairs[step][0]`.
  - **Behaviour:** lines 2236–2243 add the boot log line.
  - **Behaviour:** line 2251 makes `model_for` return `pairs[step]`.
- `main` (lines 2529–2530): passes `tenant_id`, so the boot line can print in production.

Every step the pipeline calls comes from `ROUNDS`, which equals `contracts.STEPS` (contracts.py:64), so `pairs[step]` cannot raise `KeyError`. On a campus with only the wildcard, behaviour is unchanged (driven below). Today the only seated routing and price rows are 0105's fireworks wildcard (`git grep "INSERT INTO spine.ai_model_routing"` finds only 0105:168).

**(2) Driven with the fake provider.** I wrote my own drive script in scratch. It reuses only the witness's fixtures (`ClaudeDouble`, `_seat`, `_price`, the living campus) and was run with `SPINE_TEST_WORKER=5000` against the subject: `Ran 3 tests in 43.480s · OK`. Verbatim:
- `D1 shipped: build_call count = 1 models = ['accounts/fireworks/routers/kimi-k3-us'] provider = fireworks distinct model_for = [('accounts/fireworks/routers/kimi-k3-us', 'kimi-k3-us')]`
- `D2 claude campus: build_call count = 2 models = ['claude-fable-5-1', 'claude-haiku-5-5']`; `D2 beat errors = {} failures = []`
- `D2 emergency lane = ('tripwire_lexicon', 'engaged', 'active', 'owner_assigned', 1)`. Asked: u1 haiku; u2, u3, u4, u6, u7, u8 fable; u5 not asked. Sealed: u1 haiku, the rest fable.
- `D2 access lane = ('normal', 'none', 'active', 'owner_assigned', 3)`. Same models.
- `D2 irrelevant lane = ('normal', 'none', 'triage_review', 'none', 3)`. Asked `[('u1', 'claude-haiku-5-5')]` only.
- `D2 second provider: ValueError: the routes in force name more than ONE provider for one pass (anthropic, fireworks); the breaker and `ai_runs.provider` can measure only one — ratify one provider for every step`. This went through `assemble_understanding` itself, not only `understanding_gaps`.

All three lanes match the maker's prediction exactly.

**(3) The four sabotages, reproduced.** Each was applied in the export, run against `test_mind_claude` alone, then reverted.
- **Floor.** In `walk.understand_and_route`, after the pass: `UPDATE spine.cards SET overlay='none'` when U1 says `emergency_like` is false. `FAIL: test_the_MIND_answering_NORMAL_never_LOWERS_a_TRIPWIRE` with `AssertionError: Tuples differ: ('tripwire_lexicon', 'none', 1) != ('tripwire_lexicon', 'engaged', 1)` (Ran 6, failures=1). The same sabotage left `test_living_loop` green (`Ran 20 tests … OK`) and `test_full_loop_rehearsal` green (`Ran 1 test … OK`). Among the modules I ran under it, the new floor test is the only one that refuses this sabotage.
- **Intake tier lowered at rest.** Same place: `UPDATE spine.reports SET intake_priority='normal'`. `FAIL: test_the_MIND_answering_NORMAL_never_LOWERS_a_TRIPWIRE` with `('normal', 'engaged', 3) != ('tripwire_lexicon', 'engaged', 1)`.
- **Key logged.** In `router.build_call`, a log line of the key. `FAIL: test_THREE_REPORTS_take_their_LANES_…_KEY_stays_off_the_record` with `AssertionError: ['anthropic call built for claude-fable-5-1 with key <FIXTURE-KEY>', 'anthropic call built for claude-haiku-5-5 with key <FIXTURE-KEY>'] is not false`. I redacted the fictional fixture string.
- **Second provider.** `if len(providers) != 1:` changed to `if False:`. `FAIL: test_an_UNPRICED_first_pass_or_a_SECOND_provider_REFUSES_the_mind` with `AssertionError: ValueError not raised`.

**(4) Ruling 253's floor in the product.**
- **Where the lexicon's verdict enters.** At intake, before any pass runs. `intake/intake.py:112` `hit = tripwire_hit(content_text)`. `:113` `overlay = "engaged" if hit else "none"`. `:131-132` raise the tier to `tripwire_lexicon`. Both are written in the seal transaction (`:147-171`). The tripwire function itself is at `intake/tripwire.py:305`.
- **The pipeline never reads the lexicon or the overlay.** `grep tripwire understand/pipeline.py` finds nothing.
- **What reads the mind's U1 `emergency_like`.** Only contracts.py, prompts.py and the pipeline's clarify predicate (`pipeline.py:836`), per `git grep -l emergency_like -- packages ':!packages/spine/tests'`.
- **What writes `cards.overlay`.** Only three places:
  - `api/app.py:502` (engaged → contact_attempted);
  - `triage/release.py:53` (contact_attempted → handoff_confirmed, a human act);
  - `route/apply.py:398`, which applies statespec effects. The only effects that set the overlay are `statespec/model.py:413-442`: engage, contact_attempted, handoff_confirmed, reengage. None sets it to `NONE`.
- **The tier.** No product code UPDATEs `reports.intake_priority`; the only reports UPDATE is `store/envelope.py:64`, on `content_text`. `tier_rank` derives only from `reports.intake_priority` (the view in `db/migrations/0113_card_deadline_floors_the_queue.sql`). The member's 911 redirect reads the overlay or the lexicon (`app.py:647`, `:659`).
- **One drive, harder than the witness.** A tripwire report ("Smell of gas …") where the mind answered *not campus-relevant, not an emergency, routine* landed as `('tripwire_lexicon', 'engaged', 'triage_review', 'none', 1)`. U1 was the only step asked.

So no model output can lower the overlay or the tier in the code as it stands. The mind also adds nothing to them today: the "can only add" half of 253 is a permission, not something built.

**(5) The constants.** `git grep -n "CLAUDE_FIRST_PASS\|CLAUDE_UNDERSTANDING\|FIRST_PASS_STEPS\|CLAUDE_PUBLISHED_USD_PER_MTOK" -- packages evals tools scripts web` finds readers only in:
- router.py, where they are defined (lines 76–94);
- evals/mind_cost.py (lines 29–47 and 80);
- test_mind_claude.py (lines 52, 64, 196).

No dispatch path reads them. The literal model ids appear in product code only in router.py:79–80 and in comments (worker.py:2041–2042). Once rows are seated, dispatch still reads the rows, never the constants:
- `spine.ai_model_routing`, through `route_in_force` (router.py:116–153);
- `spine.ai_model_prices`, through `price_in_force` (router.py:156–185) and the ledger `spend._priced_spend` (spend.py:156–176).

Both tables are created by **`db/migrations/0105_the_mind_is_routed_by_ratified_rows.sql`**:
- `authority IN ('SEED','FOUNDER_RATIFIED')` at :97 and :132;
- FOUNDER_RATIFIED ⇔ cite at :102 and :138;
- insert-only triggers `ENABLE ALWAYS` at :117–120 and :152–155.

Seating therefore takes a new migration carrying FOUNDER_RATIFIED rows with a cite. After that, the constants are read only by whoever copies them into that migration, by mind_cost.py, and by the test.

**(6) The $200 breaker** (`understand/spend.py`):
- **Scope.** The ceiling *value* is one global row: `spine.send_policy`, keyed by `policy_key` with no tenant column (0067:22–29). It was seeded by 0080:87 and ratified by 0082. The *spend* is summed **per tenant** (`WHERE a.tenant_id = %s`, spend.py:172). So the effective wall is $200 **per tenant**, and N tenants could spend N × $200.
- **Window.** The calendar month in UTC, not rolling: `_month_window(now or datetime.now(timezone.utc))` at spend.py:189 and :203. The pipeline passes no `now`.
- **Paid reviews are not counted.** The sum is over `spine.ai_runs` only. Paid formal reviews leave no row there. **This is the gap, named plainly:** ruling 255 says "trips at $200 per calendar month across the mind and any paid review". The code wall counts only the mind's per-tenant `ai_runs`, so mind spend plus paid reviews can exceed $200 without the code noticing. The maker discloses this.
- **The boot line, exactly:** `understanding: spend ceiling reached — every pass abstains to a named human until the UTC month turns`. It prints once, at boot (`main` → `assemble_understanding(…, tenant_id=…)`), and only when all of these hold: the mind assembled with no gaps, `tenant_id` was given, and `spend_ceiling_reached` is true at that moment. It does not print again when the ceiling trips mid-month; then each pass seals the `spend_ceiling` abstain instead (pipeline.py:1650–1668). The witness `test_a_TRIPPED_breaker_is_SAID_at_boot_and_the_LEXICON_still_holds` asserts this exact line, and it was green in my run.

**(7) `evals/mind_cost.py`.** Re-run with `PYTHONPATH=<worktree> python3 evals/mind_cost.py`, exit 0:
- `source: the-47-mind-outputs-2026-08-29.sql — 355 ai_runs rows, 47 reports, 311 with tokens (16 estimated)`
- `per report: mean $0.1745, median $0.1860, max $0.2790, min $0.0000`
- `per report, no estimated row: mean $0.1898 over 34 reports, max $0.2790`
- `ceiling per report: $0.7080 (output at MAX_TOKENS_PER_STEP=2048 on each of 7 dispatched steps, input at the largest recorded per step)`
- `passes per minute per worker at most: 20`
- `ceiling per minute: $14.16; at the mean $3.49`
- `reports per $200 month: 1146 at the mean, 1054 at the no-estimate mean`

That is byte-equal in figures to the maker's block.

- **Where the data is.** The "47" are 47 *reports* (cards) over 355 `ai_runs` rows, in `evals/records/the-47-mind-outputs-2026-08-29.sql`. The file was added by `4f4da5e19` (#70) on main, and its COPY header is at line 108.
- **The formula is not "input at the recorded means".** It is Σ over the 7 dispatched steps (u1, u2, u3, u4, u6, u7, u8; u5 is excluded by `STEPS_WITHOUT_AN_INPUT`) of (the **largest** recorded `tokens_in` for that step × the input rate + 2048 × the output rate) / 1e6.
- **The rates are router.py's.** haiku (0.10, 0.50); fable (10.00, 50.00).
- **My independent recomputation**, my own parser over the same dump: largest inputs u1 1286, u2 1495, u3 1454, u4 1455, u6 1537, u7 1700, u8 1603 → `u1 part 0.0011526 fable part 0.7068400 ceiling 0.7079926`, and × 20 → `14.1599`. The means also recomputed equal: `mean 0.1745 median 0.1860 max 0.2790 min 0.0000`, `clean n 34 mean 0.1898`, `1146 / 1054`.
- **Shape against ruling 209.** The new 8-column table header is byte-equal to the register's first table (PROVISIONAL_SETTINGS.md:5). Wording gaps are in A3.
- **PS-104 collides.** It is also claimed by `M-J6-held-card-report.md:87` (`UNRENDERED_MINUTES = 2`) and by `M-QG1r-entry-rebindings-report.md:25`. **PS-105** is also claimed by QG1r (:26).

**(8) The key's variable name.** `ANTHROPIC_API_KEY` is `PROVIDERS["anthropic"].key_env` (router.py:51–53, on main), and `build_call` reads it at router.py:216. door.yml:278–282, verbatim:

```
# ANTHROPIC_API_KEY IS ABSENT FROM THIS ENV AND MUST STAY ABSENT: in `-p`
# "the key is always used when present" (https://code.claude.com/docs/en/env-vars),
# so a key here would outrank the subscription token and bill per token —
# the thing ruling 10 forbids. `door.py` also strips it from the child's
# environment, so the two guards are independent.
```

The maker's claim matches the file. The activation-sheet line should carry:
- the variable name `ANTHROPIC_API_KEY`;
- the exact place: the environment of the worker process only (`python3 -m packages.spine.worker` on the fictional deployment);
- the exclusions: never the repository or any tracked file, never the GitHub Actions secrets or env of door.yml's Judge step, and never the shell profile or environment of any machine where Claude Code sessions or the door run;
- "the hand never reads the value back" (ruling 256).

It should also name the companion act. The key does nothing until a migration seats FOUNDER_RATIFIED `ai_model_routing` rows (u1 → anthropic claude-haiku-5-5 and the wildcard → anthropic claude-fable-5-1, **both in the same act**) and the two `ai_model_prices` rows.

**(9) No checker changed.** `git diff --name-only a2eed0dfb 0deb5b21d -- packages/spine/tests evals tools scripts .github` prints exactly `evals/mind_cost.py` and `packages/spine/tests/test_mind_claude.py`. A whole-tree `git grep mind_cost`, walls excluded, finds it referenced only in itself, PROVISIONAL_SETTINGS.md:198/202/203, a test comment (:59) and a router comment (:77). It is not in `evals/run_evals.py`, and neither run_evals.py nor test_suite_integrity.py sweeps `evals/` by glob. So it is a measurement, not a gate: it "gates nothing".

**(10) Modules**, each a separate shell call against the subject with `SPINE_TEST_WORKER=5000`, all exit 0. Test counts and times are the `Ran N tests in Ts` lines.

| module | tests | suite time | result |
|---|---|---|---|
| test_mind_claude | 6 | 41.479 s | OK |
| test_provider | 12 | 19.159 s | OK |
| test_openai_adapter | 27 | 0.248 s | OK |
| test_pipeline | 82 | 76.853 s | OK |
| test_route | 29 | 58.500 s | OK |
| test_full_loop_rehearsal | 1 | 25.048 s | OK |
| test_intake | 17 | 25.015 s | OK |
| test_api | 23 | 55.059 s | OK |
| test_tenancy_guard | 11 | 21.671 s | OK |
| test_suite_integrity | 6 | 43.288 s | OK |
| **test_model_routing** (not run by the maker) | 17 | 49.592 s | OK |
| **test_living_loop** (not run by the maker) | 20 | 53.946 s | OK |

`python3 -P tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. Its root is file-relative (`_HOME = Path(__file__).resolve().parents[1]`, archmap.py:43), so it checked the subject.

**(11) Person-data scan.** `non_fictional_pii` over every added line of `git diff -U0 a2eed0dfb 0deb5b21d`. "Added line" means a line starting `+` but not `+++`; there are 769, which equals the numstat sum 2+124+10+491+4+26+112. Result: `lines with non-fictional person-data kinds: 0`. A key-shape grep over the same added lines (`sk-ant-`, `sk-…`, `AKIA…`, `fw_…`, `-----BEGIN`) counted 0.

**(12) The maker's anomalies.** I saw neither the >600 s wall time nor the setUpClass "container … is not running". Across 19 test processes (12 modules, 1 drive, 4 sabotage runs, 2 extra modules under the floor sabotage), each wall time read from `date` stamps tracked its suite time; for example test_pipeline ran 16:32:27 → 16:33:44 for a 76.853 s suite. Absence in my runs does not establish that either cause is gone.

## BLOCKING

**None.**

## Advisory

- **A1. Ruling 255's scope is wider than the code breaker, and one record sentence equates the two.**
  - The code wall counts only the mind's `ai_runs`, per tenant (spend.py:172), against one global value. Paid reviews are not counted, and multiple tenants each get $200.
  - PROVISIONAL_SETTINGS.md:198 says "the $200 per calendar month line is his, ratified by 255 and seated since 0080/0082". But 255's line covers "the mind and any paid review" and the seated row does not.
  - The hand should say in the daily batch how the paid-review share is accounted: either a hand ledger summing mind spend and recorded review costs against $200, or a founder word lowering the mind's code wall by the review allowance. The $200 value is his (0082), so changing it is his.
  - This matters before activation; nothing is switched on by this commit.
- **A2. Register ids collide at integration.** PS-104 is claimed by three unlanded units (mind; J6 `UNRENDERED_MINUTES`; QG1r) and PS-105 by two (mind; QG1r). Renumber when they integrate.
- **A3. Wording of the new provisional rows (PROVISIONAL_SETTINGS.md:196–203).**
  - The setter is written as "maker 4975". Ruling 255 says the hand derives and records these numbers, so the hand should be named when it adopts them.
  - The section lacks ruling 209's "binds the fictional campus only" clause, which the register's other sections carry (for example :26, :44).
  - PS-104's "per report" is really per pass.
  - PS-105's "beats `BEAT_SECONDS = 30` apart" is a sleep *between* beats, and `main` accepts `--interval 0` (worker.py:2461–2465). The 20-passes-a-minute bound holds only at the default interval.
- **A4. The floor holds in code, not in the store.** Both lowering UPDATEs (`cards.overlay` engaged → none; `reports.intake_priority` → normal) succeeded at the database during the sabotages. Nothing in the product issues them today (shown in item 4). The new floor witness is the only refusal among test_mind_claude, test_living_loop and test_full_loop_rehearsal. This predates the unit; a store guard would be a schema act with its own door.
- **A5. Activation order: a half-seated route crashes the worker.**
  - Seating an anthropic u1 row while the fireworks wildcard still stands makes `_ingredients` raise `ValueError` at worker boot. `main` has try/finally and no except (worker.py:2528–2533), so the worker exits instead of logging "unconfigured".
  - That loudness is by design. It means both routing rows and both price rows must land in one migration (0105's tables are insert-only).
- **A6. The constants are a second, unreconciled copy of the founder's choice.** `CLAUDE_FIRST_PASS`, `CLAUDE_UNDERSTANDING` and `CLAUDE_PUBLISHED_USD_PER_MTOK` restate his two models and the vendor prices. Nothing checks them against the rows once seated, and mind_cost.py prices by the constants, not by `ai_model_prices`. `FIRST_PASS_STEPS = ("u1",)` is the maker's reading of "cheap first pass"; the ruling does not name steps, and the seated rows will decide.
- **A7. A stale comment.** pipeline.py:1834–1835 still says assemble_understanding "hands `build_call` the same `model[0]`". That name is gone; the meaning still holds through `pairs[step][0]`.
- **A8. A credential detail in router.py (older than this unit, not in this diff).** router.py:62–64, a comment dated 2026-08-20, carries a vendor key identifier and the key's last four characters. That is credential detail, not the secret, and I have not printed it. Noted only because the brief asks about key-shaped values in touched files.

## Could not verify

- The maker's red-first run (`FAILED (failures=3, errors=1)` before the behaviour existed). The branch has one commit, and I did not reconstruct the intermediate state.
- Anthropic's published rates (0.10/0.50 and 10.00/50.00 per MTok) and whether the model ids `claude-haiku-5-5` / `claude-fable-5-1` are accepted by the live API. I fetched nothing from the network. I checked only that mind_cost.py uses router.py's numbers.
- The docs claim quoted in door.yml:279 ("the key is always used when present"). I verified that the comment says it, not the vendor page.
- Fable's thinking inside `max_tokens=2048`, its default effort, and server-side fallbacks. The fake provider does not exercise any of these.
- Python 3.12 / CI. I ran only on local 3.14.3. The full oracle and `scripts/land.sh` were not run (the never-line).
- Whether the maker's >600 s wall time and its setUpClass "container … is not running" have a cause that persists. Not seen in my 19 runs.

SAFE
