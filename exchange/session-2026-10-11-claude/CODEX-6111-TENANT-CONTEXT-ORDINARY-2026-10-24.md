# 6111 — independent ordinary review of the tenant-context correction

**ACCEPT the exact 6109 candidate as a bounded source correction.** It moves the existing session-scoped tenant setting before the first tenant INSERT on the same fixture-owned autocommit connection. No further source change is required for this specific ordering defect. All 36 directly declared tests and all target behavior remain **UNRUN**. This judgment does not admit an installation, execution program, complete imported composition, database result or platform acceptance.

T2 · OFF-CLIFF · PRIVATE STATIC · INDEPENDENT ORDINARY REVIEWER. I did not build the 6107 proposal or the 6109 candidate. Only own 6111 evidence is written. Root separately adjudicates this review and any later source adoption; I arm no next firing.

## Exact subject and independent preservation evidence

The original is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5734/candidate/packages/spine/tests/test_command_runtime.py`, 75,043 bytes, SHA256 `fb3be1ca9526559229431168282f8e800f935d1b7e023f7302f216a96d1cc331`.

The candidate is `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/6109/candidate/packages/spine/tests/test_command_runtime.py`, 75,043 bytes, SHA256 `6e3fa63e76d5a5c542256a333de60f24851cf102b3ad97bdb52ef8f77c054ff9`.

Both full files were independently identity checked and freshly read in complete contiguous ranges 1–320, 321–640, 641–960 and 961–1252. The maker's whole FINAL, manifest, diff, input census, static checks and completion were read, together with root's authenticated handback and the complete 6107 and 6090 reports. Those earlier reports are evidence with their stated limits; their dependency locators were not implicitly followed.

The independent byte comparison finds one exact 289-byte block containing the two existing statements. Its 22,671-byte prefix and 52,083-byte suffix remain identical: 22,671 + 289 + 52,083 = 75,043. The candidate is exactly the original with that block's two statements reversed. Whole-file nonexecuting AST comparison agrees after reversing only the two cursor-body statements in `CommandRuntimePostgresTest.setUp`. The independently generated diff equals the maker's complete 1,247-byte diff, SHA256 `74eb9898fa79ca399f0296f500d4a2a23b9582009053ab12a174d3d7928b0080`.

All 36 directly declared test methods retain their complete source bytes: 11 `CommandRuntimeProfileTest` methods, 24 `CommandRuntimePostgresTest` methods and one `CommandRuntimeFixtureCustodyTest` method. These are source definitions, not discovered tests, executed cases or passes. `STATIC-CHECKS.json` records separate digests for the complete physical method lines and the AST source segments, with the exact boundary of each. Every maker per-method digest and byte count matches the independently recomputed AST source segment. The complete-file comparison additionally protects comments, decorators, helpers, imports and other text outside the changed block.

## Why this is the appropriate bounded correction

The fixture allocates its tenant at line 407 and obtains a fresh connection through its own ExitStack at line 417. The original INSERT at lines 419–420 precedes `set_config` at line 421. The candidate places that unchanged setting at line 419 and the unchanged INSERT at lines 420–421. The earlier `SPINE_TENANT_ID` process-environment value does not itself establish `app.tenant_id` on this database connection.

Under the ordinary, non-bypass FORCE-RLS conditions established in 6090's source analysis, an absent or other tenant context prevents the INSERT from satisfying the intended tenant policy. A later context setting cannot repair an already refused statement. This is the causal prerequisite addressed here. I did not inspect a running database, independently re-audit the public policy bodies, or observe an actual refusal; the role/RLS premise remains conditional on the actual selected installation and must be measured in qualification.

The SQL setting remains `set_config('app.tenant_id', %s, false)`, with the same parameter tuple `(self.tenant,)`. Its session scope is material because the connection remains `autocommit=True`: a transaction-local setting in a separately completed statement would not be the intended context for the next statement. The candidate changes no transaction boundary, interpolation, parameter value, cursor, connection, DSN or role. The same freshly allocated tenant is used by the setting and INSERT. No new privilege, bypass setting, owner fallback or policy exception is introduced.

Connection ownership remains explicit. `_initialize_runtime_custody` registers cleanup before acquisition; `self.stack.enter_context` owns the actual connection; the existing sticky refusal controls and class cleanup paths are unchanged. This is a newly owned fixture connection, not an unrelated caller-owned connection whose existing tenant contract is silently replaced. If the setting itself refuses, no catch was added to continue to the INSERT or substitute another identity. No new operation occurs between setting the context and inserting the tenant.

The explicit operator construction and `installation.genesis` at lines 422–426 remain separate fixture setup acts. The existing owner-close registration and close remain unchanged. The `test_actual_lifespan_reopens_without_genesis_or_lifecycle_reconcile` assertions remain intact, including refusing a startup genesis/reconciliation call and recovering the same prepared command after close and reopen. The reorder does not change ordinary service startup into a genesis or restore route.

The complete source also retains its other direct fresh-connection helpers' existing tenant setting before service use. This correction does not duplicate itself into callers or alter their import selection. The already-corrected historical seed described by 6107 is not re-diagnosed as defective; its body was not newly admitted or read in this review.

6090's narrower role conclusion remains appropriate: a business `owner_operator_id`, explicit genesis call or single DSN is not proof of SQL ownership or privilege conflation. Conversely, using another DSN would not demonstrate separation. Actual effective/session roles, ownership, grants, bypass attributes, applying-owner defaults and context must be recorded. This change justifies no additional grant or owner DSN.

## Outstanding qualification and source boundaries

The complete 6107 real-evidence obligations remain open and unchanged:

1. Select and pin the actual installation, schema applier, full imported source composition and ordinary database identity; observe actual roles, grants, ownership, FORCE RLS and initial tenant context.
2. Demonstrate absent-context and mismatched-context refusals using the same actual ordinary role and policy, paired with correctly scoped success and independent scoped observation of committed or absent rows. A missing privilege or malformed statement must not be counted as a tenant-policy discriminator.
3. Exercise the actual corrected shared setup, observe the selected context before its first tenant write on that backend, and independently observe durable tenant/operator/control state after acknowledged commits. Merely imitating the two calls in a fake cursor is insufficient.
4. Exercise ordinary open/close/reopen against explicitly installed fictional state and show preservation of the independently specified database and local-store history, accounting separately for intended command creation.
5. Demonstrate refusal of absent or inconsistent required state without ordinary startup inventing or reconstructing history; use separately selected lawful fixtures and preserve before/after evidence.
6. Establish actual participant completion, connection ownership, cleanup and any claimed process boundaries through the separately authorized witness. Source identity and same-interpreter behavior cannot demonstrate native termination or recovery.

No new order-only test was requested or authored. The meaningful obligations above test actual PostgreSQL policy and the actual fixture/service paths. All 36 definitions in this candidate are preserved and unrun; their preservation does not establish that the full current cohort can execute successfully.

The common HTTP helper, command runtime, installation/file-store delegates, database utility and complete loader/import composition are not adopted by this one-file review. The selected setup's `setUpClass` still contains database startup; this review authorizes neither calling it nor borrowing an implicit bootstrap. Atomic's preparation/clock adaptation, historical capture-only cohort placement, installation writer fencing, real old/current process cutover, authoritative original-identity recovery and native participant custody remain distinct open work. No source-only acceptance renews the stopped Node observation or later JavaScript qualification program.

## Accounting and explicit stop

The initial aggregate display exceeded its output budget. The maker documents were subsequently re-read in separate complete displays; the Card was separately re-read through line 130. Both source files were read completely without truncation. The fresh governance coverage is recorded precisely in INPUTS: START_HERE and the Codex adapter whole; constitution lines 1–130 plus its pin declaration; Vision identity only; THE_HANDOFF identity only with governing continuity retained from the inherited session context. The status helper was not invoked because the bounded brief expressly forbids it. No fresh whole-constitution or whole-handoff semantic review is claimed.

My first static audit used complete physical method lines when comparing against maker metadata derived from AST source segments. That comparison asserted before any output files were written. Source identities, the exact outside-block comparison, whole-AST comparison, method preservation and diff identity had already passed. The diagnostic confirmed the boundary difference: the physical span includes starting indentation and the final newline. The corrected independent accounting verifies both precise spans and every one of the 36 maker rows. The intermediate mismatch listing was truncated; the subsequent complete machine comparison covers all rows. This reviewer accounting correction did not execute or retry target code, alter source, or erase a target failure.

Only plain file, hash, JSON and nonexecuting AST operations were used. No target import, evaluation, bytecode compilation, discovery, test, SQL parsing/application, database/container/native/process probe, network/provider/browser action, Git mutation, installation, activation, retry, publication, deployment, spending or host-setting change occurred. No protected/stopped source, vault content or secrets were read or reproduced. No children were dispatched, and no memory or skill was used. A preserved source digest is identity evidence, not acceptance of dependencies.

Original registration **2026-10-23 20:20:30.601900 UTC**, mandatory stop **20:40:30.601900 UTC**, hard stop **20:45:30.601900 UTC**. No clock reset. COMPLETION records the actual seal and input rechecks; REPORT and FINAL are byte-identical. OUTPUT-INDEX recursively inventories own files with an explicit unhashed self-entry.

**EXPLICIT STOP. Bounded ordinary source review complete; root adjudication and any other required review remain separate. No next firing, source installation, execution, retry, publication or product acceptance is armed. Whole platform remains ACTIVE UNFINISHED.**
