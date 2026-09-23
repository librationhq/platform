# Independent journey rehearsal outcome — failed import

2026-09-19 · `runtime_preflight_review` · T0/off-cliff, saved-evidence audit only. I authored neither subject, tests nor launcher. No rerun, target import, SQL, Docker or Git operation was performed for this review.

**The run failed before any test method started. There is no journey test success to claim.** Parent and child both report `passed: false`; the child exited 1 after 1.003909 seconds, with parent elapsed 24.458398 seconds. `tests.txt` is absent, not an empty passing suite. The empty child terminal is consistent with the error being captured in the child JSON.

| Saved artifact / input | SHA-256 |
| --- | --- |
| `run01/parent-results.json` | `425bcec31ff0dd54694eb055eada425e2c2b5853bd91a63f73b2fc7b01142334` |
| `run01/child-results.json` | `748d9906d7e488c74f9f9c405bd42dd2d23642bb3942ca1e59b57fb8f8563da3` |
| `run01/child-terminal.txt` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `run_db.py` | `97a1ce88619b9f27ee146def471f9bfc3c0ce860f23939c18d84f33857b9bbe7` |
| `SELECTION.json` | `f1ed8e120fa265554ad440377b0fa8fccc1b48e0bcaca9eaa6a6a182ebceb91a` |

All parent output hash bindings match the saved files, including the explicit null hash for absent `tests.txt`. The launcher/selection hashes match their actual files and recorded identities.

The actual error is `ImportError: cannot import name 'checkpoint_tenant' from 'packages.spine.store.anchor'`. The selected journey worker imports `checkpoint_card, checkpoint_tenant` at line 244. Its selected canonical `packages/spine/store/anchor.py`, SHA-256 `f586fd9bd563754f069e1e92116fc74020bc60c24018cc493e0d5ee0544ae419`, defines `checkpoint_digest`, `make_query`, `verify_token`, `local_tsa_signer` and `checkpoint_card`, but no `checkpoint_tenant`. Thus the selected full worker and selected anchor are incompatible even though anchor execution is forbidden during this rehearsal.

This corrects the readiness conclusion in `../journey-review-one/SOURCE-REVIEW.md` (`32f40ff9f816b99239479c180075c4e494ab6f124006c85e9776e2cd2df41ae2`): my static repository import-edge check established that module names were present, but did not validate the imported symbols. That missed a concrete dependency mismatch. The prior report and failed run remain intact. A successor must bind and review the actual compatible dependency and its closure; a dummy symbol or removing the forbidden-call observation would not repair that evidence. This audit does not approve a replacement selection or invoke any fold/checkpoint function.

All 133 applied SQL path/hash records exactly match the prepared order, and independent rehashing matches each source. There are exactly 133 `psql -X -U postgres -d postgres -v ON_ERROR_STOP=1 -q` applications to the owned container; all returned 0. Three earlier `pg_isready` probes returned 2 before the successful ready probe. Those startup probes are distinct from the import failure.

I independently rehashed all 396 observed runtime files with zero differences and matched all selected-source hashes. The record includes observed paths for the 58 selected product/package sources, but no final module-origin inventory: a source path observed while attempting import does not establish successful module initialization. Only the 12 pre-subject psycopg native images are recorded and match on rehash; no post-subject native-image check or final Pydantic assertion was reached. Both drift lists are empty and no bytecode cache creation is recorded.

The two saved container inspections agree on full ID `e5fa2847ce68c49eecea82b931185c627676fc83157254621fd48495ee03ef63`, owner label `c7b57d83ab0745bebb266f480efbc33e`, pinned ARM image and `127.0.0.1:9848`. The parent records the child reaped, exact-ID `rm -f -v` succeeded, and the subsequent exact-name check returned no container. No interruption was recorded; finalization cutoff is recorded. This is saved cleanup evidence, not a new live Docker inspection.

The failed run establishes schema setup and controlled import failure/cleanup only. It establishes none of the six journey behaviors, provider quality, fold/proof behavior, production privileges, retention qualification or platform acceptance.
