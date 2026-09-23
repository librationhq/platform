# Independent campus freeze/lift core review — 2026-09-14

**REFUSE the frozen core candidate.** One new P2 correctness defect is reproduced below. The separately acknowledged P1 posture attribution/snapshot release dependencies also remain unsatisfied. This is delegated report-only T0/off-cliff review of exchange preparation, not implementation, clinical, whole-R6, landing, door-identity or served-model qualification. I authored none of the candidate/dependency bytes. Earlier review history remains intact.

## Exact subject

| Artifact | SHA-256 |
| --- | --- |
| README.md | `74ddc97e8ab9ea9d74d1a34bce2de986ae86def2c72bc8b7545824da8cd7acae` |
| CONTRACT.md | `b374c5f3ea885c7560a680b9866651ecfb27e644e079f6dd567a6746f1165aab` |
| candidate.patch, cumulative 21 targets | `0752a314671243cf0aa620ca05d2398266efa79a24340a527b2dc97333e93ed1` |
| freeze-only.patch, five targets | `d57cd92d3b1aa60ba715f3f50b3c7eb2184f309afdce51dc4b3b99e0790602f5` |
| source-manifest.json | `44db8c73aba9b10ec071d116ce11479cbf16be0b3d4c9a3438be791a9d392649` |
| files/packages/spine/console/freeze_review.py | `3e7cf4b1cd6f948c25854da5e7d5b0695e7ed1a50740b340c3235daf17f9811a` |
| files/packages/spine/api/console_api.py | `6b963dfd1e44e6c4a4c00b7d6d9e4d8156802d72184964c86bfbb4ab46a86ddc` |

The exact notice dependency is cumulative patch `5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827`, manifest `465e0e06b41bf19e9f663952c13b2d0025dd9766285aa56eb561805bcc974350`. It retains the Dispatch and approval/refusal wording dependencies. Independent reconstruction reproduced both the cumulative and own patch from the actual finite originals/base; all 21 candidate targets, 23 runtime dependency hashes and 21 frozen original approval files were verified. No prior approval transfers to these changed bytes.

## P2 — Equivalent valid tenant UUID configuration makes finalization fail

`files/packages/spine/console/freeze_review.py:63` retains the configured tenant spelling in the reviewed target. At line 110, `recorded_episode` compares that raw string with `str(episode[2])`, PostgreSQL's canonical UUID representation. This is string equality where tenant identity is required. The existing `packages/spine/tenancy.py:66` explicitly canonicalizes UUID spellings and documents the same class of spurious refusal.

Independent real-PostgreSQL reproduction used fictional tenant `ABCDEFAB-0000-4000-8000-000000000001` and its seeded fictional operator. With that uppercase `SPINE_TENANT_ID`, sign-in and preparation both returned 200. The exact returned commitment/raw reason then produced final HTTP 500, `Internal Server Error`. The transaction rolled back: no campus switch row and zero target episodes remained. With the lowercase configuration for the identical database tenant, a fresh sign-in/preparation/final returned 200. The discriminating assertion failed `500 != 200` in `uuid-case-test.txt`; this was a product failure, not a fixture mismatch. Freeze was directly exercised; lift shares the same failing comparison, which is a source-derived consequence rather than a second measured case.

Required correction: compare valid tenant identity canonically and keep reviewed target/result episode identity representations coherent, without dropping target checks or loosening campus scope. Preserve rollback on actual receipt mismatch. This is ordinary engineering correction, not a new founder policy choice. Recheck the maintained witness against newly bound source bytes; the current core verdict remains refusal.

## Separate P1 release dependency — Nested posture can still name the wrong stop

The existing `packages/spine/console/posture.py:123` query orders episodes by `at DESC, episode_seq DESC` (line 129). Transaction-start time can rank an earlier actual transition ahead of a later transition performed by an older transaction. The new exact own-episode receipt does not repair the nested `SendPosture` read at candidate `console_api.py:2161`.

An independent diagnostic in `probes-83.py` reproduced a final whose own episode correctly names the current actor/reason while its nested posture names `earlier-fictional-stop`. That diagnostic passing establishes the defect, not a cure. The separate ordinary read snapshot defect is recorded in `POSTURE_FINDING.md`: fence and attribution are read in separate statements (`posture.py:210` and `:244`) and can describe a combination that never coexisted. I inspected that source boundary; I did not independently rerun the ordinary snapshot race here.

These remain explicit composed-release dependencies. `POSTURE_FINDING.md` SHA `577e9c3d1e06618bbe236fe19fcfb2731fbe4707bafbcb42b0c931d4e5ac6cb4` and `posture-cure/PROPOSAL.md` SHA `c1e80cee4f150959232956de2051fe16e7751c9fa76dcb13f991a793f3e704cc` disclose them. The proposal is design evidence only. Historical sequence backfill cannot establish unknown legacy chronology; a blanket sequence-first recommendation would overclaim.

## Other assessed boundaries and D10 classification

The reviewed lock order takes shared global scope before exclusive campus scope and protects existing rows, operator and tenant before reauthenticating the original cookie. The tenant lock precedes first-insert FK work. Current full actor identity, exact raw reason, hidden versions and absent-row state bind the HMAC. Heartbeat changes are deliberately outside this act's precondition. No client-selected tenant/global scope/actor or platform-wide endpoint is introduced. The supported existing single-scope writer and correction-reader order are compatible; privileged protocol bypasses and DDL are outside the stated guarantee.

The own-episode guard checks exactly one target episode beyond the captured sequence boundary, one row-version advance, action, actor, reason and timestamp. Independent fault injections demonstrated full rollback for zero/two episodes and for returned posture-state inconsistency. No additional blocker was established in these bounded checks. This does not cure the two findings above.

**Accept the exact new refusal sentence as routine D10 copy classification only:** “This review cannot be used for this campus send change. This attempt did not record a campus send change. Review it again before confirming.” It is attempt-local, emitted before the act on review mismatch, and makes no new authority, safety, delivery or whole-history claim. Its source is the exact `freeze_review.py` hash above, lines 12–14. Classification uses the selected Q6 untimed review/final boundary and D10 W1–W6 preparation basis; initial authority/guard enactment and the second independent classification remain separate. This classification does not approve the defective core.

## Executed evidence and ownership

- `tests-1.txt`: **83/83 passed** on Python 3.12.14 in 122.555 seconds: the submitted finite 78 plus five independent methods. Independent coverage includes raw Unicode reason retention and rejected scope/actor fields, zero/two-episode rollback, posture-state rollback, heartbeat non-invalidation and the known attribution diagnostic. Submitted tests include measured waits, expiry/identity changes, hidden ABA/absence, first insertion, duplicate finals and lock compatibility. The obsolete copied frontend 3000ms source assertion was expressly excluded from this server-only selection; no source was removed.
- `uuid-case-test.txt`: **1/1 failed** in 15.562 seconds, the new valid-UUID finalization defect. No further 83-case rerun was made.
- Both runs first verified worker `spine-intake-test-pg-4285` absent and loopback port 9786 free. They used existing immutable image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, `--pull=never`, 1 GB / 2 CPU / 256 PID limits and ownership label `libration.candidate=r6-freeze-reviewer-one-20260914`. Both ended with label-checked `docker rm -f -v`, explicit absent-container verification and unchanged hashes for all 21 frozen originals. Other workers were untouched. There was no failed container launch in this review.
- Actual executed sources are preserved as `run-83.py` / `probes-83.py` and `run-uuid-red.py` / `probes-uuid-red.py`. Current `probes.py` was subsequently adapted so a future successful uppercase final is lawfully lifted before the lowercase control. That maintained adaptation was AST-checked only; it has not been executed against original or cured bytes. Current `run.py` still binds the refused original packet. A cure runner must be separately maintained against new source hashes and its own worker.

`evidence-hashes.json` SHA `8ddbc86ec97d8927549294a9122b990d97022414c8fa5b9744dc1b383dd0196a` binds the source, scripts and logs. The 83-case log is `415b18279886932ace65f12c3e04c32e648acef7b027bd8f36a2fe6b7e5ee70d`; the UUID failure log is `00288a5e784e87ebd5f941e8ca358ba9428032332cbf76848db926a219967f7b`.

No full oracle, protected scan, browser/consumer qualification, provider call, actual product/canon/Git change or real person-data action occurred. Existing Python direct pins were used without installation; this is not a fully pinned CI-environment claim. Durable navigation reconciliation and historical full-review/actor proof remain outside the change and incomplete. Review complete; frozen core refused, awaiting separately frozen correction and independent recheck.
