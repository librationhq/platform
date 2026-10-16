Parent save: complete returned text from investigator5212 round2, preserved verbatim below.

Investigator 5212, round 2 — **static preparation review: one P2 gap; no P0/P1 finding in the reviewed scope.** The specification otherwise faithfully preserves Q95’s proof obligation without reviving the denied invocation.

T2, off-cliff. No runtime, imports, helpers, runners, tests, Docker, network or old resources were used. No files were edited. The original invocation remains **NOT RUN and refused**.

Verified identities:

```text
BRIEF-round2.md:
8608c2e2819a97e3b574e64ca7ae83f4abfbee2aa18891d0a76671d6ca8f1e3d

PROOF-SPEC-r1.md:
a7cf40c93f59aeb5036588c3c665465e67a6b62e1ef477373238809505510cd3

SOURCE-IDENTITIES.json:
85906879c39c682bf0007331971fb8b95db95abbb3ed3ebdbf4d610893b5a5b8

MAIN HEAD:
f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4
```

All six individually listed source-file byte counts and SHA256 values in `SOURCE-IDENTITIES.json` matched the inspected MAIN files.

The material finding is:

- **P2 — Add an explicit drift-guard sensitivity control.**  
  Path: `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/q95-replacement/PROOF-SPEC-r1.md`, heading “Witness sensitivity,” lines 54–61.

  `CURRENT-POSITIVE` and `CURRENT-MISSING-FILE` require distinct drift-guard observations at lines 30–31. The enumerated sensitivity controls cover existence, seal, both successor parsers, observation population, setup origin and identities, but do not explicitly cover the required drift observation.

  Consequence: the specification does not require a demonstration that a witness which ignores or misattributes the drift result is detected. The paired case expectations are correct, but the named sensitivity coverage is incomplete.

  Smallest correction: add an owned synthetic control that makes the drift guard always succeed. `CURRENT-POSITIVE` should remain valid, while `CURRENT-MISSING-FILE` must fail specifically because its required false drift result and missing-workflow observation were not obtained. An unrelated setup failure must not satisfy that control. This is a specification correction, not a reason to execute anything now.

The five fixed cases are otherwise supported by source:

1. **CURRENT-POSITIVE** correctly requires the controlled fixture to reach all three current predicates successfully. It avoids treating an already-broken fixture as negative evidence.

2. **CURRENT-MISSING-FILE** matches actual current behavior. `MAIN/tools/session.py:108–121` includes the workflow in `SEALED`, and `verify_rows()` at lines 1818–1820 checks actual existence. `MAIN/evals/run_evals.py:249–254` returns false and names a missing materialized target when its embedded block remains. `check_section22()` reads the embedded source manifest, so removing only the materialized workflow does not itself change the seal comparison.

3. **CURRENT-MISSING-BLOCK** correctly retains the materialized workflow and original constants. `MAIN/evals/check_pins.py:225–235` identifies a removed manifest member; lines 239–267 refuse a computed manifest different from the pinned one. The specification correctly does not require MAIN’s drift loop itself to demand five encountered source blocks.

   Existing test source supports this distinction: `MAIN/packages/spine/tests/test_section22_seal.py:288–306` includes an added-block negative and a removed `.gitignore` embedded-block negative, asserting the latter is reported `REMOVED`. This is evidence of test assertions, not a test-pass claim.

4. **SUCCESSOR-POSITIVE** requires exactly two independently identified callable results, the fixed independent membership and exact expected bodies.

5. **SUCCESSOR-MISSING-BLOCK** preserves the selected Q95 mutation and expected structural refusal. It removes the embedded workflow block while retaining the materialized file. It does not substitute filesystem absence for structural completeness.

The successor observation rules fix the earlier population weakness. Specification lines 26 and 48 freeze names, membership and cardinality independently of observed results; line 48 rejects missing, duplicate and extra keys and excludes the outer wrapper exception. Lines 44 and 50 distinguish setup failures from intended target observations. Sensitivity control 5 specifically addresses an outside-boundary exception with the same class and prefix. These requirements are sound preparation requirements.

The authority description also matches the newly admitted public source. `MAIN/exchange/RULINGS_2026-09-30.md:832–842` selects the bounded root and executable companion and requires exact five-body completeness. Lines 824–826 require refusal of missing or malformed structure and independent qualification before seating. Line 848 expressly leaves actual amendment and sealed enactment separate and accepts no current draft hash. Specification lines 7–11 and 65–71 preserve those boundaries.

Fixture isolation is properly required but **not implemented or verified yet**. In particular, the later adapter must bind all session context, not merely change process cwd:

- `MAIN/tools/session.py:704–735` has separate repository, work-directory and state-path inputs, including environment and pointer fallbacks.
- Lines 746–757 perform Git checks in the selected repository.
- Lines 866–900 read the selected repository’s constitution and Vision.
- Lines 1950–1960 inspect the selected working directory when present.

The future package should therefore freeze explicit owned `repo`, `work` and `state_path` values, reviewed environment handling and any disposable Git metadata. It must prevent fallback into the actual campaign. This is a concrete implementation obligation under specification lines 42–46, not an additional permission requirement.

The existing seal-test sandbox is useful evidence about fixture construction, but must not be reused wholesale for this proof. `MAIN/packages/spine/tests/test_section22_seal.py:104–122` copies additional pinned files and can rewrite guard constants; lines 144–149 execute the complete checker CLI. The replacement specification instead requires unchanged real predicates, bounded adapters and no complete CLI. The new package should preserve that narrower scope.

The smallest next preparation is:

- Add the drift sensitivity requirement.
- Produce the exact current-only fixture inventory and outcome schema.
- Prepare a bounded adapter and a separately defined synthetic-control adapter.
- Freeze identities and independently verify the positive fixture and each single mutation before proposing execution.

`SOURCE-IDENTITIES.json` currently identifies six review sources; it is **not yet the complete executable fixture inventory**. The current constitution, Vision, five materialized target bodies and any needed session context still require explicit inventory treatment. The adapter, runner and raw-result schema are also not supplied by this draft.

The complete composed R229 successor source is not established as ready. Specification line 38 correctly leaves both successor cells **NOT PREPARED** until that package, its independent review and exact identities exist. R229 line 848 identifies a broader composed transition; this review neither reconstructs its missing sources nor treats old proposed postimages as its executable implementation.

No requirement is falsely claimed already built: lines 3, 22, 38, 67 and 75 consistently describe preparation and future work. After the small sensitivity correction, this is a coherent preparation specification. There remains **no new runtime evidence, no Q95 closure, no acceptance, no sealed amendment and no capability-ledger GREEN**.
