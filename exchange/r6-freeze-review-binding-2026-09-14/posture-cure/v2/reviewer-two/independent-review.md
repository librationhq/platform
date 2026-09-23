# Independent causal posture v2 review — 2026-09-14

**ACCEPT this bounded posture candidate for the inspected default-deferred caller paths.** No blocker was established in its four-file delta. The immediate-constraint limitation below is real and excluded from qualification. Corrected-core composition, consumer integration, migration enactment and release remain owed. This is delegated report-only T0/off-cliff review, not a door identity, full oracle, whole-R6, landing or served-model claim. I authored none of the candidate bytes and did not read the other review before forming this assessment.

## Exact subject and scope

| Artifact | SHA-256 |
| --- | --- |
| README.md | `a5df88a291724c295e26865434ee64174d43c67f10a975b0811a73049e1e8182` |
| candidate.patch, four targets | `55bbf933fcb1e1a5723d82af24060e3f8caabe8684a023e645918b87a59de108` |
| source-manifest.json | `d5a1bd3f782ca1111ad7dc038afa6a9e52dd8f906f340d3a8975f0d00339f1ae` |
| files/db/migrations/0125_the_switch_names_its_actual_episode.sql | `2a033f2e4d0c6ac24a86a3ecc179fcbcbd99215565a111e7879fad6966c40ecf` |
| files/packages/spine/console/posture.py | `21b25c83db8dedbf2765505c82c94076507a90e69d90fd517db703c6987ff5a2` |
| files/packages/spine/tests/test_posture_causality.py | `dd59829be0a38ba7d86ab4068baf837ee94a5d468d04e3e57dcc0df10518bec1` |
| files/packages/spine/tests/test_freeze.py | `280b2ca7072f5be2fc1642f640a0f2c525e873c9a84f9c80abc95b4f51a5fb6e` |

The exact dependency remains the **old** core patch `0752a314671243cf0aa620ca05d2398266efa79a24340a527b2dc97333e93ed1`, manifest `44db8c73aba9b10ec071d116ce11479cbf16be0b3d4c9a3438be791a9d392649`. Its UUID defect is not fixed by this packet. The optional 25-target composition is `0e62dc43881f0bb53fd0d4968685072bf692a4d5d6b0d6936e6fb6d2f9833ea8`; acceptance here does not approve that whole composition for release.

I read all four submitted changes, README/plan, finite runner/manifests, the prior core dependency and relevant existing 0067/0068/0083/0093/0116 schema, tenancy and apply-harness source. No harness or oracle was executed. Independent reconstruction matched both the four-target patch and disjoint core-plus-posture patch. Candidate/core/read-input/original hashes were verified before execution, with candidate/core and all 21 frozen original approval-file hashes checked again afterward.

## Mechanism assessment

Migration lines 9–16 add nullable references without an update/backfill. The existing guarded stores retain their original authority. The replacement function preserves human, non-transition and first-arrival refusals; a real transition forcibly assigns its own UUID at line 169. The existing AFTER seats insert that ID and verify actual `RETURNING` at lines 98–120. Caller-supplied pointers cannot become current through an ordinary real flip or a pointer-only update. The four existing ALWAYS trigger seats, episode immutability, re-key/deletion guards and global-policy guard remain in place. No table, role, grant, definer, RLS policy or guard exemption is introduced.

The transaction contains the column/constraint additions, function replacement and ledger registration. This is blocking DDL requiring the later migration rollout discipline, not an online-availability qualification. Number 0125 is still a candidate slot. The existing inability to run the unchanged release runner safely as a general repeat-release mechanism is not repaired here.

The reader uses one SQL statement for fence, heartbeat, current rows and episode joins (`posture.py:25–42,63`), removing the prior mixed-statement snapshot. The fence string is AST-value-identical to the existing reader. Global precedence, missing-global=true and missing-campus=false defaults remain unchanged. Exact pointed scope/tenant/frozen-action is checked; campus actor/reason is additionally matched. A first-insert row timestamp is not substituted for the actual episode time.

The legacy representations are honest: a guarded campus row can support `campus_record`, while an unbound global stop produces `unavailable` with no invented actor/reason/time. Existing fabricated/matching historical episode rows are not selected by time or sequence. Source privilege review found no new escalation or cross-campus predicate omission; I did not independently rerun the submitted app-role/catalog method and do not represent its coverage as my execution.

## Measured operating limit — immediate checking before a flip

With `SET CONSTRAINTS ALL IMMEDIATE` before `set_freeze`, **both campus and global flips fail with SQLSTATE 23503**. The referencing-row FK check can run before the custom AFTER trigger inserts the episode. Both probes preserved the exact prior switch row, pointer, version and history after rollback. A fresh default-deferred call succeeded in each scope. Explicit immediate checking **after** a completed flip also succeeded.

This is a new compatibility limit of the chosen deferred-FK mechanism, not a claim that every PostgreSQL constraint mode works. No inspected HTTP/core caller overrides the initial deferred mode before acting; I therefore found no concrete supported-caller requirement that makes this observation a blocker. A caller that introduces such an override must be separately handled and tested. The diagnostic's passing test means these outcomes were measured, not that immediate-before-flip works.

## Executed verification

**7/7 selected methods passed in 47.999 seconds on Python 3.12.14; exit 0.** Four independent methods established:

- Existing pointer, epoch, current attribution and full history survive suppressed or rewritten episode insertion during an attempted lift.
- Nested savepoint rollback restores the prior cause; only committed real acts remain, and open posture clears attribution.
- First-false insertion refuses; conflict `DO NOTHING` and same-state UPSERT cannot adopt a supplied pointer or create a phantom episode.
- Immediate-constraint behavior and default controls behave exactly as reported above.

I also reran the submitted reverse-transaction-start and coherent-snapshot regressions, plus the actual 0083-to-candidate legacy upgrade witness. The latter preserved original episode fields, left legacy pointers NULL, showed global unavailable/campus current-record evidence and acquired genuine pointers on later transitions. The submitted 80-case run is separate maker evidence, not this review's count.

My first preflight assumed globally sorted cumulative hunks. The packet concatenates two disjoint patches instead. That reviewer-only assumption failed before any Docker call or database launch. `run-order-assumption.py` and `preflight-order-assumption.txt` preserve it. I corrected only the reconstruction order; exact-byte verification then passed.

The successful run first verified `spine-intake-test-pg-4285` absent and loopback port 9786 free. It used immutable existing image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, `--pull=never`, 1 GB / 2 CPU / 256 PID bounds, and ownership label `libration.candidate=r6-posture-independent-two-20260914`. Final label-checked removal and absent-container verification succeeded; other workers were untouched and all 21 frozen originals remained unchanged.

Reproduction: `/private/tmp/libration-r6-py312-olh27u7l/bin/python -B exchange/r6-freeze-review-binding-2026-09-14/posture-cure/v2/reviewer-two/run.py`. `tests.txt` SHA `6bed386efdac5c5d7fc55462a9567926420761479d0afe244a1186abff8f6e59`; `evidence-hashes.json` SHA `a8e4d343d23799ca5056ecf4985d02b304e1ed7840c461203a09f0f3a76f7bda` binds scripts, preflight history, source and result.

## D10 and remaining obligations

**Routine classification accepted for both exact proposals:**

- “Platform sends are stopped. Attribution is unavailable in this record.” Bound to README above and the specified **globally frozen, attribution unavailable** display branch. It describes the existing send-stop state and an evidence limit. It grants no global control, implies no absence of history, and is not a delivery/recall promise. There is no consumer implementation in this packet; use in a different state or surface requires its own truth check.
- “the switch must name the actual freeze episode it recorded” — bound to migration SHA above, line 120. It describes the actual insertion-integrity refusal; the independent suppression/ID-rewrite probes triggered it with complete rollback. It introduces no new consequential policy or authority.

This is classification under selected D10 preparation, not initial authority/guard enactment. The corrected UUID core needs a newly verified composition; wire consumers must handle the added source field and unavailable attribution truthfully. Full Shell/browser/assistive-technology work, durable navigation reconciliation, historical outer-review proof, authorized migration/source enactment and the independent release gate remain outside this review. No source/product/canon/Git/protected/parked change or further run is armed by this completed report.
