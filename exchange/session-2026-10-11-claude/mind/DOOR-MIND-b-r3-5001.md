*Saved verbatim by the orchestrating hand from worker 5001's round-3 SubagentHandback message (DOOR-MIND-b round 3, the ruling-64(b) vantage over the mind's round-3 delta; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:17 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5001, round 3: ruling 64(b) over the mind unit's round-3 delta `6a9549d27..265fae09a`

**Verdict: SAFE.** Nothing blocks. Round 3 removes and weakens no existing check, every refusal in 0129 and 0130 holds as `spine_app`, and the five old sabotages that this round set out to catch now fail the witness. Past each widened witness, though, I found one more sabotage the witness does not catch (n2, k4, d3, v1). In every case the product itself behaves correctly, so these are witness gaps, not defects.

**Subject:** `claude/mind-claude-4975` at `265fae09a6ba7c7ff2f058617e266f700bd9c832`. Six commits over `6a9549d27`: `e97a13de5`, `5084fe70e`, `dd75c6976`, `9c4fd71b3`, `7702d583e`, `265fae09a`. `git diff --shortstat`: 10 files, +384/−54.

**Clock and state** (`date`, IST):

| when | time | HEAD | porcelain | containers named 5001 |
|---|---|---|---|---|
| open | 19:50:25 | `265fae09a…` | 0 | 0 |
| close | 20:15:23 | `265fae09a…` | 0 | 0 |

- My scratch directory was absent at the start.
- The export was a `git archive` of `265fae09a` with the walled pathspecs excluded; all three walled directories were confirmed absent.
- Every sabotage was restored from git, and the driver printed "equal to 265fae09a: True" each time. A final `git hash-object` comparison of the export's 547 files under `packages/`, `db/` and `evals/` against the tip's blobs found 0 mismatches. The leak file from k4 was removed.
- The scratch directory is deleted, and `ls` confirms it is gone.
- I wrote nothing in any worktree.
- I did not run test_access_matrix, and no container named 5001 existed at any point.
- No `cd` was used, and `path` was never used as a shell variable.

**Modules run on the subject worktree** (one module per shell call, `SPINE_TEST_WORKER=5001`):

| module | result | wall (date to date) |
|---|---|---|
| test_mind_claude | `Ran 12 tests in 99.733s` · `OK` | 20:09:56–20:11:37 |
| test_migrations | `Ran 10 tests in 0.629s` · `OK` | 20:11:43–20:11:44 |
| test_spend | `Ran 11 tests in 48.624s` · `OK` | 20:11:54–20:12:43 |
| test_provider | `Ran 12 tests in 53.104s` · `OK` | 20:12:50–20:13:44 |
| test_suite_integrity | `Ran 6 tests in 51.008s` · `OK` | 20:13:50–20:14:41 |

**1. Enumeration** (my AST method: in every class method, each call whose name starts `assert` or `fail`, compared by its `ast.unparse` text).

*test_mind_claude.py:*
- **Totals:** 70 assertion calls at `6a9549d27` and 79 at `265fae09a`. Tests went from 10 to 12.
- **Methods:** none removed. Three added: `ClaudeWire.test_a_NEGATIVE_or_NON_INT_usage_count_seals_NULL_never_a_number`, `ClaudeCampus.test_the_RUNTIME_cannot_UNPRICE_its_own_SPEND`, and the helper `ClaudeCampus._refused_as`.
- **Removed across the whole module (old multiset minus new): two texts.**
  - `self.assertIsNotNone(refused, 'spine_app raised its own ceiling')`. It is replaced by four legs, D1/D2/D4/D5, each `self.assertIsNotNone(refused, f'{leg}: the ceiling moved')` plus `self.assertIn(f'{role} may not change it', str(refused))`. D1 runs the replaced statement byte for byte. The new legs are stricter: the refusal must name the role.
  - `self.assertRaisesRegex(ValueError, 'ONE provider')`. The old u1 and u4 legs held two such call sites, each wrapped in `self.assertRaises(_Rolled)`. At the tip there is one call site inside an 8-step × 2-vendor loop (`fireworks`, `moonshot`), plus `self.assertEqual(sorted(foreign), ['fireworks', 'moonshot'])`.
- **Nothing the old legs asserted is lost.**
  - (u1, fireworks) and (u4, fireworks) are two of the loop's sixteen cases.
  - The d2 run below proves the loop really runs: it failed exactly the 12 cases outside u1/u4, so the four u1/u4 cases ran and passed.
  - The one detail not carried: the old legs seated the **priced** 0105 fireworks pair (`accounts/fireworks/routers/kimi-k3-us`); the loop seats unpriced `{provider}-fixture-model` ids. The outcome is the same because the provider check (`worker.py:2071`) runs before the price loop (`:2091`). Driven at the tip: u1 on the priced fireworks pair still gets `REFUSED ValueError: the routes in force name more than ONE provider…`. See A5.
- **Added** (method level): NO_ANSWER gains 2; THREE_REPORTS gains `self.assertNotIn(KEY, fds['text'])`; MONTH gains `self.assertRaises(TypeError)`; RUNTIME has 4; ClaudeWire has 1. PROCESS_ENTRY's loop gains `fds["text"]`, an operand inside an existing assertion, so the call count is unchanged.
- **Entry 32's round-3 note** matches every one of these, verbatim, including the corrected round-2 items (the lane assertion's text, `out["errors"]` marked as removed and carried, the two `_Rolled` wrappers). Its only silence is the priced-to-unpriced model change (A5).

*test_migrations.py:*
- 34 assertion calls on both sides. Exactly one changed: `…for s in stripped)), 107, …` became `…, 109, …`.
- `git diff --numstat` gives 14 added and 1 removed line. The removed line is `for s in stripped), 107,`. The added lines are `for s in stripped), 109,` plus 13 prose lines: 3 in `_WEAKENING`'s note, 8 in the docstring (one blank) and 2 in the code comment. That matches the note's count.
- The test computes the anchor itself and passed at 109.

**2 and 4. Sabotages, in the export.** Each was applied, the module run, and the file restored.

| id | sabotage | result |
|---|---|---|
| n1 | lower the overlay when `_needs_an_operator(claims, leaves) and not _gated(claims)` | **RED** `FAILED (failures=3)`: odd='an ambiguous U3', 'an unroutable U2', 'an abstaining U2', each `('tripwire_lexicon', 'none', 1) != ('tripwire_lexicon', 'engaged', 1)` |
| k3 | `os.write(2, key)` in `assemble_understanding` | **RED** `FAILED (failures=2)`: THREE_REPORTS and PROCESS_ENTRY, `'<FIXTURE-KEY>…' unexpectedly found in 'door-5001 fd leak <FIXTURE-KEY>…\n'` |
| d2 | the provider check narrowed to `{wildcard, u1, u4}` | **RED** `FAILED (failures=12)`, `ValueError not raised` at u2, u3, u5, u6, u7, u8 × {moonshot, fireworks} |
| c2 | `FIRST_PASS_STEPS` widened to all seven dispatched steps | **still GREEN** `Ran 12 … OK` (A6 of round 2 is not in this round, as the brief says) |
| c3 | haiku's published rate ×10 | **still GREEN** `Ran 12 … OK` (same) |
| R4 | `spend_ceiling_reached(conn, tenant_id=T1, now=<31 days back>)` | **impossible**: `TypeError: spend_ceiling_reached() got an unexpected keyword argument 'now'` |
| t6 | as `spine_app`: an `ai_runs` row with `tokens_in = -100000000` | **REFUSED** `CheckViolation: … violates check constraint "ai_runs_tokens_are_not_negative"` |
| t7 | as `spine_app`: a $0 FOUNDER_RATIFIED price | **REFUSED** `InsufficientPrivilege: spine_app may not write a FOUNDER_RATIFIED row of ai_model_prices: his rows are seated by migration (D-094, 0105; SPEND-3)` |
| t8 | as `spine_app`: a FOUNDER_RATIFIED route u1 → fable | **REFUSED** `InsufficientPrivilege: spine_app may not write a FOUNDER_RATIFIED row of ai_model_routing: …` |
| **n2** | the next floor gap: lower the overlay when any step's cause is `transport_error` or `breaker_open` (the provider fails, rather than the mind answering) | **GREEN**: test_mind_claude `Ran 12 … OK`; test_living_loop `Ran 20 … OK`; test_journey_1_member_reports `Ran 1 … OK`. My probe, a tripwire card whose double drops every connection, lands at `('tripwire_lexicon', 'none', 'triage_review', 'none', 1)` with causes `['transport_error']` under n2, against `('tripwire_lexicon', 'engaged', 'triage_review', 'none', 1)` unsabotaged |
| **k4** | the next key gap: the key appended to a file | **GREEN** `Ran 12 … OK`; the fixture key occurred 6 times in the file |
| **d3** | the next provider gap: the wildcard dropped from the provider set (`{r.provider for r in routes.values()}`) | **GREEN** `Ran 12 … OK`. Under d3, a fireworks wildcard over eight anthropic step rows is admitted: `gaps=[] provider=anthropic breaker=fireworks`, so dispatch goes to anthropic while the breaker measures fireworks. Unsabotaged, the same table is `REFUSED ValueError … (anthropic, fireworks)` |
| **v1** | the next token-check gap: 0130's CHECK reduced to `tokens_in >= 0` | **GREEN** `Ran 12 … OK`. Under v1, a `(0, -100000000)` row as `spine_app` is ADMITTED and `reached=False`. Unsabotaged, the same row is `REFUSED CheckViolation … "ai_runs_tokens_are_not_negative"` |

**3. The guards' bypass surface,** driven on a fresh class database. The ceiling was first tripped (spent $0.174231, ceiling $0.087115, `reached=True`), and every statement ran as `spine_app` in a transaction that was always rolled back:

| vector | result |
|---|---|
| g1 SEED price inserted, then UPDATE to FOUNDER_RATIFIED | REFUSED `RaiseException: INSERT-only at rest …` (0105 fires first) |
| g2 UPDATE `authority` on a ratified price row | REFUSED, the same 0105 message |
| g2b DELETE a ratified price row | REFUSED `permission denied for table ai_model_prices` |
| g3 `session_replication_role = replica` set by the superuser, then `SET LOCAL ROLE spine_app`, then a ratified INSERT | REFUSED by 0130 by name (`ENABLE ALWAYS` holds in replica mode) |
| g3b `spine_app` sets replica mode itself | REFUSED `permission denied to set parameter "session_replication_role"` |
| g4 `SET ROLE postgres` (the owner) | From the superuser test session after `SET LOCAL ROLE spine_app`: **OK**, because Postgres checks the *session* user's membership. From a session that **logs in** as a non-member (`door5001_login`, granted `spine_app`; the Gate A shape): REFUSED `permission denied to set role "postgres"`, both before and after `SET ROLE spine_app`. In that login session the 0129 UPDATE and the 0130 INSERT are refused by name |
| g5 SECURITY DEFINER functions outside the system schemas, after 0130 | **0** (catalog query on `pg_proc.prosecdef`) |
| trigger enable state | `ai_model_prices_ratified_by_migration`, `ai_model_routing_ratified_by_migration` and `send_policy_ceiling_moves_by_migration` all `A` (ALWAYS) |
| g6 TRUNCATE `ai_model_prices`, `ai_model_routing`, `ai_runs` | REFUSED `permission denied for table …` (each) |
| g7 call the 0130 guard function directly | REFUSED `FeatureNotSupported: trigger functions can only be called as triggers` |
| g8 DISABLE the routing guard; DROP the token CHECK | REFUSED `must be owner of table …` (each) |
| g9a a row with tokens (NULL, NULL) | OK; spend unchanged at $0.174231, `reached=True`. `_priced_spend` prices a NULL count as 0 (`coalesce`, `spend.py:159–162`) |
| g9b, g9c tokens (NULL, −5) and (−5, NULL) | REFUSED by the CHECK. NULL AND FALSE is FALSE, so a NULL does not sidestep it |
| g10 a positive row back-dated 40 days | OK; this month's sum unchanged |
| g11 a SEED $0 price for a routed model | OK; spend unchanged (SEED rows are priced nowhere) |
| g12 0129: the round-1 A8 UPDATE | REFUSED by name |

**5. Collision classes in local refs.** I scanned 731 refs (`refs/heads` and `refs/remotes`; no fetch) with `ls-tree` over `db/migrations`. `main` ends at `0128_the_reporter_is_asked.sql`.
- **0129:** 12 distinct file names (13 name/blob pairs) across 25 refs. The 9-ref holder is `0129_notification_activation_store.sql` (STORE). This unit's `0129_the_app_role_cannot_raise_its_own_ceiling.sql` is in 1 ref.
- **0130:** 2 names across 2 refs: `0130_the_campus_is_anchored.sql` on `claude/chain1-campus-anchor-5038`, and this unit's `0130_the_runtime_cannot_unprice_its_own_spend.sql`.

## BLOCKING

**None.**

## Advisory

- **A1. The floor sweep only ever feeds a working provider.**
  - A lowering keyed on a provider failure (n2) passes test_mind_claude, test_living_loop and journey 1. The product holds the floor on a failing provider.
  - Cure: add a tripwire card whose double drops the connection, and one taken under an open breaker, to the sweep.
- **A2. The key witness reads descriptors 1 and 2, but not files or other tables.**
  - The key appended to a file passes (k4, 6 occurrences).
  - Cure: run the key legs with `TMPDIR`/cwd pointed at a fresh directory and scan it. The tables beyond `ai_runs` and `event_staging` (for example `spine.events`, `pipeline_claims`, `provider_health`) are not scanned either; name that as a residual or scan them.
- **A3. The provider witness never seats a foreign wildcard.**
  - Dropping the wildcard from the provider set passes (d3). The product then admits anthropic dispatch measured by a fireworks breaker.
  - Cure: one leg with eight anthropic step rows under a foreign wildcard.
- **A4. The token-CHECK witness drives only `tokens_in`.**
  - A CHECK that forgets `tokens_out` passes (v1), and the ceiling is then inert again (`reached=False`).
  - Cure: a t6b leg with a negative `tokens_out`.
- **A5. The provider loop seats unpriced fixture models, where the old legs seated the priced 0105 fireworks pair.** The outcome is the same under the current order of checks (provider before price; driven at the tip: refused). Entry 32's note does not mention the change. A priced case in the loop would pin the order.
- **A6. 0130's residuals, by design: a NULL count is admitted and priced at 0, and a back-dated positive row is admitted outside the month's window (g9a, g10).** Neither lowers the sum below what was sealed. Both let a misbehaving runtime under-seal its own spend, which it could also do by sealing nothing. I name this; it is not a defect.
- **A7. The witnesses run from a superuser session.** From such a session `SET ROLE` to the owner succeeds (g4), because Postgres checks the session user. The witnesses' D5 leg holds, but no witness drives the Gate A shape (a session that logs in as a `spine_app` member). I drove it once here (refused). A login-shaped witness would pin it.
- **A8. c2 and c3 still pass.** `FIRST_PASS_STEPS` and the published rates remain unpinned, as the maker states (round 2's A6; not in this round's brief).
- **A9. Both migration numbers will collide at landing.** 0129 is claimed by 12 file names across 25 local refs, and 0130 by 2 across 2. Whichever lands second renumbers. The ALWAYS anchor (109) counts corpus content and will move with any other landing that adds an `ENABLE ALWAYS` statement, so re-measure it at landing.

## Could not verify

- **Not run under the next-gap sabotages:** test_model_routing, test_schema_immutability and test_access_matrix, so whether they catch d3 or v1 is not established.
- **That n2, k4, d3 and v1 pass the full suite** is established only for the modules named above.
- **Not run:** the full oracle and the db-apply harness (the never-line), and CI on Python 3.12. Local was 3.14.3.
- **Other key sinks:** the database tables beyond `ai_runs`/`event_staging`, and a logger with `propagate=False`, were not driven.
- **The hand's 17:22 decision on A6** (per tenant while one tenant runs): I did not read it. I carry it only as the coordinator's and the maker's words.
- **The maker's twelve module runs** are the maker's claim. I ran five of them.

SAFE
