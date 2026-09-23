# Whole28 fixture citation correction, 2026-09-23

Preparation only. The whole-rehearsal-v3/run01 attempt using test_whole_pass_v1.py failed in shared setUp on all 28 selected methods, before their bodies. The actual routing insert violated `a_cite_names_an_authority_and_a_date`; the saved failing row identifies the literal `FICTIONAL WHOLE-PASS FIXTURE`. This is a fixture error, not evidence about the unexecuted whole-pass journeys. All v1 files and the failed run remain preserved.

The selected migration `db/migrations/0105_the_mind_is_routed_by_ratified_rows.sql` defines both routing and price citation checks as NULL or `^[A-Z][A-Za-z0-9-]+ [0-9]{4}-[0-9]{2}-[0-9]{2}$`, independently of the row's `ratified_at`. The existing `FOUNDER_RATIFIED` synthetic fixtures require a non-NULL cite. The second price literal also violates its own predicate although that insert was not reached in the failed setup.

The only executable changes in the preserved test_whole_pass_v2.py successor are these two setup literals:

- Routing: `FictionalWholePassFixture 2026-09-23`.
- Price: `FictionalWholePassPriceFixture 2026-09-23`.

The date identifies this fictional fixture's preparation, not a real founder sitting or provider-price qualification. The unmistakably fictional authority tokens satisfy the already-selected grammar without pretending to establish real ratification. Existing synthetic future `ratified_at` values, precedence, model IDs, prices, roles, grants, row authority values and production source remain unchanged. No SQL constraint or guard is weakened. The old literal is recorded as rejected history, never overwritten.

Static preparation checks reverse exactly the two substitutions to recover the v1 file byte for byte; all 28 test IDs and every test method AST remain identical. Only the `inference_whole_pass_contracts` selected alias changes. The 81 modules/11 empty modules/160 SQL inputs/28 methods, source-v6 selection, profile guard, runtime, product 6/30 and 4.5-second settings, and child480/parent600 instrument bounds remain unchanged. The patch and manifests bind exact new bytes. No target module import, SQL, test, Docker, Git or provider action was executed in this correction work. Independent selection/instrument review and actual execution remain necessary; there is no pass claim.
