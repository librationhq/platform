# RC-1 independent witness addition — frozen, unrun

**Four controls added; 30 named test methods total.** No authoring dependency remains. D/root review and explicit runtime authorization are still required.

| Source | Bytes | SHA256 |
|---|---:|---|
| [Current witness](/private/tmp/libration-public-report-copy-20261002/test_copy_public_report.py) | 34,399 | `aa873365d402338ce32a888ef78b99d17043789426227274bdfb63ab38a18e2d` |
| [Preserved initial witness](/private/tmp/libration-public-report-copy-20261002/source-review-initial/test_copy_public_report.py) | 27,604 | `ad098bc0ae20a687f1d583dbb7394318d980461498dce28b87d6eb33407d92c7` |
| [Unchanged fixture guard](/private/tmp/libration-public-report-copy-20261002/witness_fixture_guard/pii.py) | 12,848 | `a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e` |

The additions distinguish:

1. Genuine absence after successful local ancestor traversal.
2. Unavailable required commit, root tree, ancestor tree or blob, requiring `MAIN_OBJECT_UNAVAILABLE`.
3. Actual CLI refusal of false absence when a required blob is withheld.
4. Every real Git child receiving lazy-fetch suppression and transport denial, including an empty protocol allow-list despite fictional repository-local `file`/`https` permissions.

Object withholding affects only exact objects in newly created, task-owned fictional fixtures and restores them afterward. No remote or network experiment is included.

**Checks performed:** whole RC-1 brief and D verdict authenticated/read; witness AST parse passed; initial witness and guard identities matched. Root confirmed the public `.code` accessor. No helper implementation was read to derive expectations.

No import, test/helper execution, Git-fixture creation or object withholding occurred. The controls establish future discrimination; they provide no observed transport or runtime result yet. The existing proposed 30-second subprocess bound remains subject to runtime qualification.

**Stopped at handback.**