# Exact fold receipt foundation — v2

Frozen exchange-only maker candidate, T0/off-cliff, 2026-09-15. This supersedes the first candidate's faulty origin-creation/nonreuse claims and preserves that submission and its failures. It is not an approval, enactment, deployment, complete R3 implementation or portable proof claim. Independent reviews remain owed.

The parent found that a chosen event origin could precede its staging source. The actual app-role probe in `../retro-link-probe/predecessor-01/` failed to obtain the expected refusal: the later matching source/outcome committed. An independent reviewer separately found completed source IDs could be reused through an identity-changing UPDATE after cleanup. `../RETRO-LINK-CORRECTION.md` records these corrections without rewriting the earlier evidence.

## Exact cure

Each nonnull-origin event/quarantine INSERT now owns its association immediately through an AFTER INSERT trigger. The existing association validator locks and matches the current pending source before that INSERT can return successfully. The association and folded source must commit in the same transaction. There is no orphan-origin commit followed by a later matching source, and no interval before association in which maintenance can substitute a recreated source. No extra source-instance token, copied actor/narrative or retention store was added.

The obsolete Python `record_outcome` helper and both calls are removed. Association validation/infrastructure errors, including a cancellation raised within that association operation, use SQLSTATE `P0F01`; the fold converts this to its fixed `FoldOutcomeWriteFailed` and aborts the batch. Ordinary event/content failures still enter the existing poison quarantine path. The SQL wrapper is limited to association creation; it does not catch all event failures or alter the existing actor policy.

Both staging and quarantine guards now check destination tenant/ID on identity-changing UPDATE, closing the path around INSERT reuse checks. Existing null-origin legacy inserts are unchanged and cannot acquire an origin later. Raw cleanup after a completed fold, sealed receipt availability, permanent quarantine binding loss and ordinary reconciliation edits retain v1's tested behavior. There is no new tenant/session guard in the fold, no new role/grant/definer or event literal, and no canonical hash change. The resolver itself is byte-identical to v1 apart from removing the obsolete writer and adding the internal SQLSTATE constant.

## Binding and composition

The current parent is server54v3 manifest `de40bef4ba3ff5520ef27b154617ee5acdce98fd48d36dd01508e06b9352a8de`. Compared with v1's initial server54 parent, only `test_terminal_holds.py`, `test_console_quarantine.py` and `test_quarantine_review.py` differ; every inherited runtime byte is unchanged. That parent distinction is verified in this manifest. The parent's 53-case quarantine run is not claimed as this maker's run.

| Artifact | SHA-256 |
| --- | --- |
| Source manifest | `8e6f7e69a91a5be3f720592b45b4979b5af743831a69e01ad69a53419f909b57` |
| Four own targets vs actual originals | `f7bea88a322ae6e33b273e2944be49605eda40b0b7df834c9d2525a66fc001ac` |
| Four-target `v2-only.patch` vs frozen v1 | `d0957b80d77842672fa15117a0e279055bfff9eb5a75e7de2cebf7d3dffff85a` |
| Cumulative58 patch | `b4e4350d01f505daefab03ddce8681f3a9253b129371c6a02b3854ab6f91d06d` |
| Migration0128 | `87f6fbd6dd29d14d6669a1462428f657d09cc8f549d4e27385ec4c517fe8c517` |
| `fold.py` | `5fb4da854c874d358a07299a61e9d512944b1479f625bf430344196b2693f8c7` |
| `fold_receipts.py` | `a8306f89d67871def406672b6fb70018a2ddfdb8f988c4e5eeb17d7e676093a3` |
| Own tests | `d72d14091fe7699a603261753d5fcd425296c5bfda481d1961eae733897caab0` |
| Verification | `2c95476f74f6be3e3648b755164ae304d625e3a414c268321298b2ea1b3975ab` |

All three patches reconstructed with zero fuzz/offsets and all output hashes matched. The 58 source originals/candidates and the finite Python parse were checked. `v2-only.patch` concerns only the four owned targets; the three inherited test corrections enter through the separately bound parent, not that narrow patch.

## Actual tests and changed test premises

`candidate-01/pg.txt`: **38 passed, 0 failures/errors**, 51.65s, Python3.12.14 with the existing installed dependency environment. This consists of 30 maintained/new own methods and eight unchanged intake/actor fold compatibility methods. It applied the 128 finite fictional migrations to actual PostgreSQL18 under the bounded runner.

New witnesses establish refusal at the event INSERT when the source does not yet exist; immediate association plus refusal to commit an unfolded source for both event and quarantine; whole-transaction refusal of source deletion/recreation; both completed-ID UPDATE paths; and association query cancellation without false poison quarantine. Earlier source wait races, two folders, rollback, immutable evidence, null-card, wrong subject/actor/tenant, legacy missing-linkage, raw cleanup and monotone quarantine-loss witnesses remain covered.

The earlier standalone retro-link probe imports the removed Python writer, so it is preserved as red evidence rather than falsely described as an unchanged replay. Its successor test is stronger at the relevant boundary: `test_nonnull_event_origin_cannot_precede_source_insertion` requires refusal at the first INSERT itself, before any source could be created. Existing receipt fault tests now add a controlled SQL trigger in the owned database instead of patching the removed Python helper. The fold-first wait test pauses its actual cursor immediately after the event INSERT returns (and its association exists). The fabricated legacy/wrong-subject substitution test expects the underlying SQL refusal, since it may now occur during the event INSERT. These changes preserve their assertions about effects and source truth.

Each of the three owned fixture containers was created only after absence/port/image verification with worker4318/loopback9819, `--pull=never`, the existing immutable image, 1GiB/2CPU/256PID caps and a unique task label. Each was label-checked and removed with its volume; final absence and unchanged inputs are recorded. No other worker, service, account or provider was used. Earlier socket denial, untested draft, two original baseline failures and the first candidate's retro-link failure remain preserved.

## Limits and consumer contract

`../INTERFACE-AND-NEXT.md` remains the internal read/producer seam and R3 follow-through roadmap: its SHA is `42f2d35740ad260002a9c19e2b8c3dfeb2a51929711c29d03d67861280727cad`. No consumer calls the removed writer. A producer retains its actual staging INSERT RETURNING ID in its own scoped operation record; the resolver returns only an exactly bound readable pending/sealed/quarantined outcome or unavailable. Unavailable is not no-effects evidence or retry authority. Callers still owe current actor/session and record authorization and complete content checks; this helper is not an HTTP lookup, protected graph-role reader, initial prepared-payload commitment or proof of human contact/acceptance. Results read inside a caller's open transaction are not a claim that it committed.

Default deferred constraints are the supported fold mode. The existing tests explicitly measure atomic refusal for forcing all constraints immediate or deleting staging before the fold transaction commits; cleanup afterward is supported. The unchanged finite worker/caller lock audit is documented in the first README and bound again here. This is not a global deadlock proof, alternate-isolation-level qualification, arbitrary privileged-maintenance guarantee, performance benchmark, full oracle, repeat-release migration repair, adversarial campaign or full-platform claim. Canonical exported proof remains unchanged and does not cryptographically authenticate these internal association metadata fields.

There is no new product copy. The internal SQLSTATE reuses the already listed fixed diagnostic, “The exact fold outcome could not be recorded”; the other messages are unchanged. The fixed technical-error classification in `../COPY.md` (SHA `046a4e46c68c89894878073cc421b95593ab945eedfd478d8603069d5a82a185`) remains a maker D10 classification for independent review. It does not enact the initial reserved wording/guard act. Ground/engagement schema, real web/SMS/overflow and late signal consumers, protected routes, authentic attempt evidence, uncertainty recovery and all remaining R3 follow-through are still next units.
