# Independent freeze core v2 recheck — 2026-09-14

**ACCEPT the bounded UUID cure and core recheck on the exact bytes below. No remaining blocker was established in this two-file delta. Composed release remains unsatisfied.** This is report-only T0/off-cliff exchange review, not landing, door, full-R6 or served-model qualification. Root authored the cure; I authored only the independent probes/report. The first refusal and its actual red reproduction remain unchanged.

## Exact subject

| Artifact within the freeze packet | SHA-256 |
| --- | --- |
| v2/candidate.patch, cumulative 21 targets | `2da52926728fad3a1dcb3a4af71406d1c1cf77728c19a242ee2a84881ae7480e` |
| v2/core-v2-only.patch, two targets | `f2cd4137fdb06a77c2f5fb06ef266c04ebde72b74720ebafa202c7c4a9f2fc05` |
| v2/source-manifest.json | `f6bee08db51647e8c7009f497fb77af9ed4f1f29a9b5dee4d756184a190216e4` |
| v2/files/packages/spine/console/freeze_review.py | `5a78ff5faed0d233c0624a9e46812342e6621c3dea2270d6594518fd054793d8` |
| v2/files/packages/spine/tests/test_freeze_review.py | `ed7af00b2720790336a3fc0cc020e3903d775a624cbbe07fa9557d4e6d20ee48` |
| Unchanged candidate console_api.py | `6b963dfd1e44e6c4a4c00b7d6d9e4d8156802d72184964c86bfbb4ab46a86ddc` |
| v2/README.md | `220d91fd28b9773e33efe6fb063a90977ee8358f49d320724ddd289c1578f952` |
| v2/verification.json | `784f9d68c2f39899773fcb5233667c4204839c96ad994c040a49f0463ed7d9d4` |

The runner independently reconstructed the cumulative patch, notice-base delta and v2-only delta; verified all 21 candidate targets, 23 runtime dependency hashes and 21 frozen original approval files; and established that only freeze_review.py and its test differ from the refused core. The unchanged notice dependency remains patch `5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827`, manifest `465e0e06b41bf19e9f663952c13b2d0025dd9766285aa56eb561805bcc974350`.

## Finding resolved without weakening identity

At v2 `freeze_review.py:111`, the actual psycopg UUID is compared with `UUID(tenant_id)`. The receipt at line 114 uses the exact reviewed configured spelling only after this database identity check succeeds. This resolves the prior uppercase-valid-UUID false mismatch while preserving target equality in the wire response.

The API and `locked_actor` are byte-identical to the refused core: full current actor and fresh same-cookie identity comparisons remain exact. No session spelling is normalized behind those comparisons. SQL target predicates remain in place. The existing `notify/freeze.py:36` scope lock already canonicalizes its tenant UUID, so uppercase/lowercase spelling does not create separate advisory-lock scopes. The returned spelling therefore changes representation, not the database tenant or authority. Other episode, version, reason, actor and timestamp checks remain intact.

## Independent executed evidence

**Two selected methods passed in 31.040 seconds on Python 3.12.14; process exit 0.**

- The maintained independent uppercase-failure/lowercase-control witness now succeeds. It additionally verifies exact reviewed target and actor identity, receipt tenant spelling, raw reason and matching stored episode UUID/actor/reason. A successful uppercase freeze is lawfully lifted before the lowercase positive control. This tests the real database and API, not a mocked result.
- The submitted new regression independently rerun here passes freeze and lift under both spellings, verifies exact result target/actor/reason and stored episode sequence, and confirms a different tenant remains unauthorized. These are subcases of one method, not four separate tests.

No broad matrix rerun was needed for this narrow source delta. The prior 83-case result belongs to the prior core; root's reported 15-case v2 result is separate maker evidence. Neither is relabeled as this recheck's execution.

The run first verified `spine-intake-test-pg-4285` absent and loopback port 9786 free. It used existing immutable image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, `--pull=never`, 1 GB / 2 CPU / 256 PID bounds, and label `libration.candidate=r6-freeze-reviewer-one-v2-20260914`. Label-checked removal completed; final absence and unchanged hashes for all 21 frozen originals were verified. Other workers were untouched. No failed launch or installation occurred.

Reproduction: `/private/tmp/libration-r6-py312-olh27u7l/bin/python -B exchange/r6-freeze-review-binding-2026-09-14/reviewer-one/v2/run.py`. The assigned worker must be absent before running. `tests.txt` SHA is `7c231bfb3df43eb59afc6a734816cbd103f346195c683679e0d364b0a0c2e7b6`. `evidence-hashes.json` SHA `fa6907997512750af521d1d34085ae8f5209a60272543659f52bcb45e96820a9` binds exact sources, runner, probe, log and preserved first refusal/red evidence.

## Remaining limits

The first refusal SHA `518655972d53745ef17366f8eaa8cac6bdf8117f4e0aed5ecb8f7d2fe29212b3` remains accurate for its original bytes. Root's unsuccessful first normalization attempt is disclosed in the v2 README; I did not execute that abandoned candidate or treat it as evidence against v2.

No wording changed. I rechecked the unchanged attempt-local refusal against the v2 source and retain the routine D10 classification at this new source hash; no new authority/guard enactment is claimed.

The known posture attribution and separate-statement snapshot defects are not cured by v2 and still block composed release. The posture schema proposal, untimed consumer integration, durable navigation reconciliation, historical full-review/actor proof, full oracle and authorized independent door remain separate owed work. No posture-cure implementation, browser/assistive-technology behavior, provider or deployment was tested. This bounded recheck is complete; no product/canon/Git/protected/parked changes or further test run is armed by this report.
