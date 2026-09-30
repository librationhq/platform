# PR83 migration census — scratch anchor proposal

Author: Codex ordinary source checker 4651. 2026-09-29. T0 report-only; no cliff action. This is mechanical measured-anchor maintenance for parent review, not an independent signature on my own proposal, a test verdict, a new instrument grant, or formal admission.

## Exact proposal

Against W2 `ccd25e88178378d6798e1eaaeea8b18924870f19`, `anchor-update.patch` changes only the two expected source counts in `packages/spine/tests/test_migrations.py`: ALWAYS **67 → 103**, ENABLE RLS **56 → 63**. It adds a dated `_WEAKENING` comment and a dated docstring annotation. The complete 2026-09-28 PR48 paragraph (including its historical “current corpus” language) remains byte-for-byte, explicitly superseded for current numeric anchors by the appended measurement. No guard, helper, regex, error message, or other assertion changes.

The candidate is 120,620 bytes, SHA256 `a83afab68df37de46c67a54f34daa6ed478c6968ff549ceff6e77889f51b2131`; the patch is 3,412 bytes, SHA256 `cb2969dbd01353c7d2b46c61976d7307c9f14d18182edc30416ca7252c0206ce`. Removing only the two annotations and reversing the two integers restores the complete original 118,986-byte source. All ten test-function names remain; nine ASTs are unchanged, with only the targeted anchor method's docstring and two expected integers changed. Candidate syntax was parsed, not executed.

## Reproducible source census

`derive_census.py` reads immutable Git objects and extracts only the unchanged pure `strip_comments` function and `_DOLLAR` regex binding from `sqltext.py`; it does not import the project or test module. The two governing scanner regexes are checked against the actual test AST. The helper preserves dollar-quoted bodies, so “comment-stripped” means this exact existing helper, not an invented SQL parser. `census.json` binds every migration by path, bytes and SHA256 and records each file's counts.

| Source measure | 126 migrations at 76ba356a48290a665aaa9a988f574b219e00e9ba | 127 migrations at ccd25e88178378d6798e1eaaeea8b18924870f19 |
| --- | ---: | ---: |
| ALWAYS, helper-stripped / raw | 67 / 74 | 103 / 110 |
| Literal ALWAYS statements / distinct table-trigger pairs | 63 / 62 | 99 / 98 |
| Dynamic ALWAYS spellings | 4 | 4 |
| ENABLE RLS, helper-stripped / raw | 56 / 56 | 63 / 63 |
| FORCE RLS, helper-stripped / raw | 56 / 58 | 63 / 65 |

All 126 prior migration identities are unchanged. Migration 0127 adds 36 literal ALWAYS statements/pairs, seven ENABLE/FORCE RLS statements and eight spine tables. The repeated literal pair remains `spine.delivery_projections` / `delivery_moves_are_lawful`. Four dynamic spellings in 0034, 0035, 0046 and 0047 iterate internal RI triggers; their source occurrence count is not four live triggers. The recorded live query excludes internal triggers. Raw-minus-stripped textual occurrences also do not represent additional live triggers.

The 63 distinct source ENABLE RLS table names include two `intake_meta` tables and the subsequently dropped spine tables `assignments` (0049) and `deliveries` (0070). Excluding these yields 59 current spine RLS table names. The inspected literal CREATE/DROP source census yields 74 surviving spine table names. These source reconciliations explain the aggregate agreement; they do not establish equality of a live table/trigger identity set, inspect every trigger state, or prove internal-trigger hardening.

## Original runtime remains two PASS / one ERROR

I read all three existing `cut-b-record-runtime-20260929` files, without re-running or independently probing resources. stdout records PostgreSQL `18.6 (Debian 18.6-1.pgdg12+2)`, 98 noninternal spine ALWAYS triggers, 74 ordinary spine tables, 59 ENABLE and 59 FORCE RLS. stderr records three tests in 16.530 seconds: quarantine and initial discovery PASS; claimed-task history ERROR. The actual error is `psycopg.errors.AmbiguousColumn: column reference "a.tenant_id" is ambiguous`, inside `spine.eh_episode_guard()` line 109 during recovery closure. The table alias collides with the PL/pgSQL record name. This proposal neither repairs it nor relabels that run GREEN.

The recorded result has child exit 1, no timeout, reaped/group-gone true, one observed worker-85 container ID and volume, two positive absence observations, free port afterward, no observer errors and unchanged source. These are read-back claims from that bounded controller, not this reviewer's fresh daemon checks or universal descendant/resource closure proof. Parent subsequently reported a separate 19-case PASS run; it is outside this source proposal's verified runtime inputs and does not replace the original failure.

## Meaning of the live count and limits

The inspected fixture starts its owned database and applies the migration files. The final-case fixture registers cleanup before startup/imports, creates a fresh fictional tenant with row inserts, and uses the scoped app connection. The catalogue print occurs in the real-producer quarantine case, after its setup/producer flow and before the quarantine marker. It is a global schema catalogue query, not a tenant-row count. ALWAYS is filtered to `spine`, noninternal triggers and `tgenabled = 'A'`; table totals filter `spine` and ordinary relations (`relkind = 'r'`). ENABLE/FORCE count flags on those relations. No live identity list or other trigger-state census was printed.

Read scope was the whole three runtime artifacts, whole helper and target anchor method, relevant `_WEAKENING` notes, migration bodies through the reproducible scanner plus the dynamic/retirement contexts, and the relevant setup/catalogue fixture functions. An initial oversized combined source output was truncated; I followed it with bounded reads of the load-bearing portions and do not claim a substantive whole-file read of every unrelated migration test.

Only local Git-object reads, pure standard-library text/AST work and these scratch artifacts were used. No repository, index, ref, source, canon, sealed or held-lane edits; no project imports, tests, database, Docker, SQLite, child fixture, network or resource acquisition. Existing PR63/PR76/token/real-use/external and admission holds persist. Parent must separately inspect/integrate the proposal and perform any authorized checks. This handback is an explicit stop.
