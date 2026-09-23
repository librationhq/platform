# Independent source review — test successor v2

Reviewer: `/root/qualification_store_source_review`, 2026-09-19. T0/off-cliff
source review of prospective T2 fictional mechanics. I made none of the schema,
helper, fixture or tests. This is a new report; the historical source review
`SOURCE-REVIEW.md`, SHA-256
`b5140564037581299d022ef1c363164361b0cb34c2303cac5e4d1b954ed3a231`,
is unchanged. No target import, execution, SQL, database, Docker, provider,
network, Git or parked-package operation occurred in this review.

**SAFE — bounded source preparation only.** Both earlier P2 verification gaps
are cured in the test successor. The unchanged schema/helper retain the source
conclusions and explicit fictional/cooperating-caller limits of the first
review. No new concrete source defect was found. Actual execution remains owed.

## Exact successor binding

| File | SHA-256 |
| --- | --- |
| `tests/test_store_v2.py` | `9449eb3d64b76d9228c537812220801309837711d9716b2817b32b12da181208` |
| `tests/PREPARATION-v2.json` | `27850d9673867e9410023abaed94f1312eedfefebfb05c8020acad47e8facffa` |
| `BINDINGS-v2.json` | `33de584e35140a0732f9909981a3470f20c8b782841d59097df074772128444f` |
| `tests/test-coverage-v2.patch` | `bf0fd3c21a5b0b103ebd2309477b77aa0d2d6483bd6d2a82608f9d0d70c8ad31` |
| Unchanged `schema.sql` | `8a388cfeadb4a55e740c659b465fc42ca652ec5c9bb7f035af77d1a8e5217630` |
| Unchanged `helper.py` | `2895b70b7e2f780917d3f2fe066252e54e5578af79e215aeaf3871e575f81703` |
| Unchanged `tests/fixture.sql` | `574bbb31115d00a20a71baa5d1e5f738c0407d7a228d904a0847f265f34a5337` |
| Appended `README.md` | `a2bf5db22b356ab476b762594b9fb5e47d4f74d3aa2949c8b0749d04695b700a` |

I read the complete actual patch and affected method bodies, verified that it
exactly represents the two test files, and independently compared their ASTs
without target execution. Only the two named method bodies changed. The other
eight test methods, test infrastructure, module imports and explicit ten-method
list are unchanged. The README's original 7,782-byte prefix still hashes to its
historical `fe8e0192…` digest; its appended correction does not rewrite the first
review or pretend the original malformed-byte coverage was sufficient.

## F1 disposition — cured in source

The reset now runs under the actual typed owner and calls
`enter_security_admission` before the SQL mutation. It sets a shape-valid empty
head: epoch zero and both references NULL. It requires the exact primary error
message `Configuration head must advance to its new transition`. This reaches
the epoch/transition guard, so missing admission or an independent shape CHECK
cannot silently satisfy the assertion. The following current reads and history
comparison still require the replacement head at epoch two and both original
configuration transitions. The positive publication/activation controls remain.

## F2 disposition — cured in source

The original malformed activation and canonical-but-wrong-binding current-read
checks remain. Each new malformed-byte case uses a separately bootstrapped
fictional scope and earns a successful actual current read first. The ordinary
fixture issuer then inserts new immutable configuration and qualification IDs,
coherent SQL references, transitions and heads. It does not call activation to
filter out the malformed bytes before the current reader can see them.

One case contains malformed manifest bytes; the other contains a valid manifest
and malformed envelope bytes. Before invoking the actual reader, the test
asserts that the exact active joined rows exist. The reader must produce its
specific configuration-parser or qualification-parser refusal. An absent head,
wrong FK or generic unavailable result therefore cannot satisfy either test.
The old valid configuration, qualification and transition rows are compared
unchanged. Finally, the test restores its original scope and confirms its
previous current configuration remains readable. These are expressly fixture
corruption controls, not signature qualification or a production publication.

## Limits and stop

The accompanying static review of BINDINGS-v2, PREPARATION-v2 and the finite
launcher selection verified 331 reference occurrences, 169 distinct paths,
against declared lengths/digests. Thirteen whole selected modules, three empty
initializers, 134 selected SQL inputs and ten exact test identities remain.
Hash/AST checks are preparation evidence, not PostgreSQL results.

No production publisher, verifier, served-model guarantee, actual attempt,
health settlement, accepted run, dependent-use revalidation, late safety
consumer or activation is established. Production entry points continue to
refuse. This successor resolves the earlier **source-review** refusal only for
these test gaps; it supplies no full oracle, landing or complete-Q5 verdict.
Explicit stop after returning the source and separate instrument reports.
