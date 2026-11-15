*Saved verbatim from the report of door 9072 on F-3; nothing below this line is added or removed.*

# F3 four-path zone correction V2 — independent review9072

Signed2026-11-12. **No supported blocking source finding in this exact four-path correction. The V2 rollback and collation additions are meaningful source witnesses. Runtime SAFE/READY remain withheld.** No imports/tests/static tests/builds/DB/Docker/source edits/commits/release occurred. Checker9072 is independent of maker9067; V1 preliminary reading is preserved separately.

## Exact scope

Owned platform-f-9002 HEAD `b9cb095b6c39b8f36ac82f1ee335e768b0535bca`. Read whole implementation-v1 and implementation-v2 reports/patches, exact V1→V2 delta and interacting actual source. V2 report `b24b7f83ee8911128d32ac7f4b499b08a5cb60aeab631a7c89a02bd153179e4c`; SOURCE-PINS.sha256 `783834eb6b7a6f0887e52aeb1afdf6b2210b805cd9fd44cd60427b64840c092d`; complete patch `118ebb2461a3f52cd5520d502c60a943a505985bd5464cf070d1f8403df67ba0`; delta `3d57704d991597cf4b7da29db56b0b44f0f05b4df8cd06a095fa6b917e6d51eb`. All hashes match, and all six live manifest entries match before/after inspection.

Four cure paths only: new0136 migration, apply_harness.py, test_migrations.py and test_operator_roles.py. Only the last differs from V1, now `74576c191a5889643c14c243625ec8b57a7fab4e87e56f9718e8e045a0d6fee2`. Original0135 remains `ae4640eb60312d17d629765cfb270627c09b3a3d7bb4cfe2e603173d4b4feafb`; complete test_workorder remains `c14af304daf9de1f0b5fe2dd008570d93f4ee31f0a38830f23ae08d332f81ba3`, independently unchanged versus HEAD. Earlier V1 preservation did not attest its changing test file; final applicability is V2, not a relabelled V1 result.

## Append-only correction and named real writes

New0136 transactionally drops/re-adds only operator_roles_zone_is_a_name, retaining its name and nullable semantics while replacing the broad non-whitespace pattern with the shared bounded printable pattern. It then performs normal migration registration. No existing row is normalized; no NOT VALID or exception bypass hides incompatible data. A failed validation rolls back the replacement. Existing0135, directory FK, role vocabulary, approver-zone allowance, shield enclosure, uniqueness, grants and FORCE RLS are untouched. There is no new role/table/FK/RI/ALWAYS census effect from this CHECK-only correction.

The new actual harness probe at545 is called in main at3021 after0135's existing probe. Its admin setup creates a valid otherwise-ungranted fictional operator, then takes SET LOCAL ROLE spine_app with a tenant context. Six actual positive INSERTs check stored NULL/ASCII boundaries/length64. Fifteen negatives require the exact zone-constraint name. Every attempt rolls back, and dedicated-operator absence is checked before/after. This prevents absent directory rows or a reused unique grant from satisfying the intended failure; positive app writes also prove the tested role is not simply denied every INSERT. It is a real effective-role SQL witness, not direct-login evidence.

The module's corresponding at-rest case requires each negative to be23514/CheckViolation and the exact constraint name, with valid approver/granted_by/FK inputs and rollback isolation. The exact L6 addition allows one DROP CONSTRAINT with its same-name replacement rationale; scanner/parser/count rules remain unchanged. The complete original workorder catalog-parity sweep still discovers every bounded regex CHECK from the live catalog and compares the SQL answer with Python. No private replacement oracle or convenient file exclusion is introduced.

## V2 candidate-body rollback witness

The new test reads the current candidate migration file, checks five statements, sole exact BEGIN/COMMIT wrappers, no other transaction-control statement, unique wrapper boundaries, comment-only prefix and no suffix. It extracts the intervening body rather than copying the proposed replacement DDL. This is appropriate to this exact small migration; it is not a general SQL parser or a full original-wrapper replay.

Inside a privileged outer rollback-only fixture, it reconstructs the prior named CHECK, creates a fresh valid operator and an actually admitted DEL-containing zone, snapshots that exact grant and old constraint OID/definition, and removes only the0136 ledger row. The candidate body executes inside a nested savepoint with prepare=False. It must fail at the actual ADD validation with23514 and operator_roles_zone_is_a_name; after nested rollback the prior constraint identity/definition and exact invalid row must remain, with no0136 ledger entry. After outer rollback, the original modern constraint and complete ledger JSON row must be identical and the fixture operator absent.

Thus a candidate that normalizes/deletes the invalid row, fails at an unrelated FK/unique constraint, leaves its DROP committed, installs NOT VALID or writes a ledger row despite failure cannot satisfy the same assertions. The privileged historical reconstruction and temporary ledger deletion are explicit rollback-only apparatus, not ordinary app authority or a historical-file edit. Assertion/SQL failure also unwinds the outer rollback-only transaction. PostgreSQL/savepoint/multi-statement details remain unexecuted and must be observed, not assumed successful from this reading.

## Collation and remaining boundary

`_zone_collations` records the actual database collation/ctype/provider/locale/catalog version and the zone column's collation namespace/name/provider/locale/version in failure context, with missing version-dependent locale keys retained as NULL. It is diagnostic catalog metadata, not observed runtime values yet, nor a universal provider-version proof. The boundary subtests and rollback assertions carry that context. Bracket-range equivalence still must be established on the admitted environment by actual INSERTs and the unchanged complete catalog/Python sweep; no locale-independent equivalence is claimed.

The old Fold RED31 and all original F3 evidence remain at their original source scope. This source cure does not prove that upgrade succeeds with compatible data, restore retains the final CHECK, both interpreter suites pass, or dependent Fold incorporates the corrected migration. Full apply/original wrapper execution and upgrade/restore/security regression remain owed alongside the new failed-body rollback case. Provisional0136 collides with dependent Fold numbering; root must re-key at actual integration, update references/pins and obtain appropriate fresh evidence. No real seat/grant/authority appointment, publication, protected-governance edit or actual use is supplied by this review.

Signed: checker9072, independent source-only disposition. Root owns adoption and separately admitted verification; no launch or whole-tree acceptance follows.
