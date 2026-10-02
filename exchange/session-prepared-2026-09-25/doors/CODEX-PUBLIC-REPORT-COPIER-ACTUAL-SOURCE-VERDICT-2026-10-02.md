# Public report copier — actual-source and bypass verdict

**Verdict: NOT READY FOR BOUNDED FICTIONAL TESTS.** One finite **P1 `read_main` finding** remains. The helper does not establish its promised local-only Git read or reliably distinguish authenticated path absence from unavailable objects. No network experiment or runtime occurred.

## Reviewed frozen identities

All files reside under `/private/tmp/libration-public-report-copy-20261002/`.

| File | Bytes | SHA256 |
|---|---:|---|
| `copy_public_report.py` | 22,903 | `af20b8659b05261c7067e439e944e6485b3ce5829e4ef9d79a5528e47e9f8fc5` |
| `INTERFACE.md` | 8,461 | `4ca623ab639a650bbd6f2fb5b46ea6c17e8efd3f629e141a301123823b98555a` |
| `test_copy_public_report.py` | 27,604 | `ad098bc0ae20a687f1d583dbb7394318d980461498dce28b87d6eb33407d92c7` |
| `witness_fixture_guard/pii.py` | 12,848 | `a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e` |

The complete helper, interface, witness and both authenticated author handbacks were read. The fixture guard matches the complete, previously read public guard. The accepted design, C1–C4 cure and recheck govern this verdict.

## Finding RC-1 — Git read containment and absence proof

**Source:** [read_main](/private/tmp/libration-public-report-copy-20261002/copy_public_report.py:351), lines 351–369; [interface](/private/tmp/libration-public-report-copy-20261002/INTERFACE.md:76), line 76.

The child environment excludes global/system configuration, replacement objects and optional locks. It does **not** disable lazy fetching or deny transport protocols. Repository-local promisor configuration remains relevant to the two `cat-file` calls at lines 357 and 359.

Consequently, a missing promised object can cause Git to attempt a fetch. Selecting `cat-file` does not establish the interface’s categorical statement that the operation performs no network activity. This is a source containment defect; no outbound attempt was observed.

Lines 363–365 also convert a generic `missing` response directly into `None`. That response alone does not prove the selected path is absent from a completely available committed tree. The implementation supplies no separate local-object/traversal proof distinguishing:

- a genuinely absent path;
- an unavailable required tree or blob.

This weakens the meaning of authenticated absence used by `MAIN_BINDING`.

**Minimal cure:** enforce local-only object access for every Git subprocess, including explicit lazy-fetch suppression and protocol denial. Establish path absence through successful local traversal of the required committed objects; unavailable required objects must refuse. Preserve raw fixed-commit blob reads, generic protected-value-safe errors and the existing approval bindings.

**Independent witness obligation:** add bounded controls distinguishing genuine absence from an unavailable required object, and checking the actual Git subprocess containment settings. Use only owned fictional fixtures; no remote service or network experiment. The existing witness creates ordinary complete local repositories and therefore does not discriminate this finding.

## Other source checks

No additional concrete blocking defect was established in the reviewed scope.

- **Approval and schemas:** the CLI connects to the same `render_report` validation exercised by the witness. Exact approval/profile bytes, duplicated bindings, closed keys, integer types, source digest, guard digest and main binding are checked.
- **Guard use:** lines 148–154 authenticate the fixed guard bytes and both empty initializer inputs before compiling those bytes in a private namespace. There is no guard-package discovery, `sys.path` modification, `sys.modules` borrowing or mismatch fallback.
- **Identity coverage:** home/scratch substitutions and co-founder role replacement retain their specified coverage. Private identity discovery is replaced by externally reviewed source coordinates and explicit coverage counts. Unknown coverage cannot be silently treated as clean.
- **PII and exceptions:** incumbent email/phone predicates and fixed representations remain. Machine exceptions require exact original intervals and bytes; origin mapping prevents preceding substitutions from transferring an exception to an identical neighbor. Duplicate, overlapping and unused entries refuse.
- **Digest treatment:** complete qualifying-line annotations, terminator-bound digests, exact marker insertion and disclosures are enforced.
- **History:** exact approved disclosure spans replace prefix-based skipping; alignment requires one complete consumed-source boundary. Existing main bytes remain unchanged, and incompatible first-line digest disclosures refuse.
- **Publication:** destination equality is checked before and immediately before `os.replace`. Only the owned temporary file is removed on failure. Reporting failure after publication retains published bytes and returns the distinct truthful outcome. Single-writer custody remains an external requirement.
- **Disclosure safety:** named refusals and generic setup failures suppress offending values and absolute local paths. Successful receipts contain the approved relative destination and output digest.

These preserve the accepted legacy coverage and representations while strengthening byte binding, annotation completeness and history/publication checks. RC-1 is the remaining failure to satisfy the new read-boundary promise.

## Witness compatibility and limits

B’s **26 named methods** use the actual `Refusal`, `render_report`, `CopyResult`, `publish`, `report_success` and CLI interfaces. Expected replacement bytes and disclosures are independently constructed. Positive controls distinguish behavioral refusal from missing implementation or setup failure.

Declared filesystem/Git effects remain within newly owned fictional temporary fixtures, with explicit fictional configuration, empty hooks/templates, no remotes and a restricted subprocess environment. There is no old-helper execution or external-service contact.

The proposed **30-second subprocess timeout is an infrastructure bound**, not a product deadline or measured performance claim. Runtime authorization and qualification remain separate.

No helper/witness import, test, Git-fixture creation, transformation, publication or edit occurred. All holds remain; cost remains paused. **Stopped for the finite RC-1 cure and different witness authoring.**