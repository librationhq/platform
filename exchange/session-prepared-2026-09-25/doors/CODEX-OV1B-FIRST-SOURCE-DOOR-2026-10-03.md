# OV1b first frozen witness source — independent door

## Verdict and authority

**NOT READY as the complete OV1b witness or for runtime. Three finite defects in the authored controls require a successor correction. Authenticity and the declared 51-method inventory pass static checks. Individually identified existing-path behavioral reds remain viable prospective subjects after fixture/runtime qualification.**

D is the different checker, requested GPT-6.1 Sol High; serving telemetry was unavailable. T3, queued-word-loss/person-risk cliff. B made these witnesses; F made the contract and remains the prospective product maker. This is an inert source review, not executed evidence, implementation approval, a green gate, retention acceptance or landing authority.

PR298 supports finite independent source authoring against the accepted composition. It does not establish that the first authored source is correct, that its missing integration bindings are supplied, or that an unimplemented v2 interface can run on historical source. The three findings below challenge that readiness premise without reopening the accepted engineering design.

Controlling review brief: 5,415 bytes, SHA256 34062823f6129cba65e08d21bd9bf5a3428497895250de68c892c0e270266710. Original authoring charge: 10,190 bytes, SHA256 a837714c96899cd1dc7c8bc3007f61a9be1151904f87e6a7a9fa34139e7cdc17, authenticated from the actual manifest. Accepted physical composition remains 38,275 bytes / 094b8773a955bd6c59cfe37c073c88200a8e56ca6061649aa411c82f4b231457; the corrected prior physical door remains 17,492 / efbee3f1bae0a5ddb94c961eecad480cc589e495cd72e2500905ac03b0e2115b. Prior complete plan/source readings were retained.

## Frozen subjects and independent inventory

All paths below are relative to P/witnesses/ov1b-complete-binding-2026-10-03/, where P is the session-prepared-2026-09-25 exchange directory specified in the brief.

| Subject | Bytes | SHA256 |
|---|---:|---|
| test_overflow_binding.py | 100112 | a3578fe7faacef6da1bca5e8c4a53a0b98dfcb6dc92f28ab92292496ffe00bca |
| CASE-MAP.md | 27493 | 53d53bfeff0066b173bf0fea52532926d5b84f5458778dab0e8af2eaee6c496e |
| MANIFEST.json | 38328 | bfbb34cd47d8abee79dde65afd66a8c1df369dbbb5365cdfedff7049827ac03d |
| AUTHOR.md | 8313 | c87fb89d13dcb457793183bcdaef881afe4aa1d4cf1716175bd36e2d8fa1eb09 |

I read the complete 1,654-line source in contiguous bounded spans and all three accompanying artifacts. Inert stdlib AST inspection reproduced 14 OverflowBindingWitness methods, 34 OverflowContractWitness methods and three OverflowTransportWitness methods. All 51 class/name/start/end entries and every recorded literal subTest locator match actual source. The ordered membership serialization reproduces b7766f871016259c669aea82aa6d435ca709584f26eb510ba048a040375f61ac. Literal parameter vectors/ranges were checked against the case map; method counts are not total expanded execution counts.

All seven manifest subject identities and all eight listed fixture-source identities reproduce their actual saved/fixed Git bytes. Main basis is f05c1bc6be77437b03643cf3e9b7aac83a8eb36b; the historical comparison is 985fec6261d7caeb23a35f2f5d65fd6588fa0039. The historical test source is 42,968 bytes / c7baabc13a5f37158a9622fc5c3a6dac01a178ecba55ac7b8667eb33f1926657. No original test file was edited or imported by this review. This file does not import/copy the incumbent 21 methods or the separately reviewed finite OV1 correction. The fixture base has no test methods; there is no apparent inherited duplication of the 51 authored methods. No skip, xfail or expectedFailure substitutes for missing behavior.

The manifest truthfully declares all methods UNRUN and complete integration coverage false. The earlier 25,244-byte draft has an identity record only. Its complete bytes are unavailable; this door makes no preservation, equality or restoration claim for it or other intermediate draft identities.

## Authored-control findings

### OW-F1 — P1: effective app role retains a privileged session login

Source lines 43–46 and app_connection 106–114 derive APP_DSN from db_util.DSN with startup option role=spine_app. WHO verifies current_user and that effective role's superuser/bypass flags, but never establishes session_user or the privileges of the authenticated login.

The authenticated main db_util.py is 3,843 bytes / 1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673. Its fictional DSN at line 27 names the postgres login; start_db 60–76 starts the fixture and applies migrations as postgres. The DSN literal is withheld. Changing the effective role does not remove that original superuser session authority. PostgreSQL role selection remains authorized by the privileged session login.

Consequences are specific:

- C14, test_runtime_cannot_select_private_owner_or_replica_escape 1053–1064, expects SET ROLE postgres at 1057–1058 to raise InsufficientPrivilege. This session can restore its original privileged role; a conforming product guard cannot supply that expected refusal.
- C31, test_effective_function_owners_public_grants_and_origin_rights 1485–1513, checks current-user membership at 1495–1502, then expects SET ROLE to each private function owner to be denied at 1503–1504. The current-user catalog result does not remove the session login's authority to select those roles.
- The same APP_DSN is used by secondary/factory connections. Effective spine_app writes can still exercise table/RLS/guard behavior, but these connections cannot prove a genuinely non-escalating runtime principal.

This is a fixture/readiness defect, not an observed product bypass. Minimal correction: bind a real fictional non-owner login/session fixture with no superuser, bypass or private-owner membership; assert both session and effective identity/privileges and retain a separate privileged fixture connection. Do not weaken the role-escape negatives or claim that role=spine_app alone establishes the intended principal. Its exact setup/import/resource authority must be independently qualified before execution.

### OW-F2 — P1: C27 violates the protected-card birth contract during setup

C27, test_bound_shred_unknown_class_and_zero_member_rollback_whole_slice 1390–1412, first obtains a completed protected report/card. At 1393–1395 it calls ordinary runtime ensure_envelope for an unregistered_class or ai_prose sibling on that protected card. The expected shred-refusal block begins only at 1404.

The actual admitted main envelope.py is 10,417 bytes / ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382. ensure_envelope 25–41 performs ordinary lookup and, for the new class, ordinary INSERT at 35–40. The accepted six-cure contract §6, line 104, explicitly denies runtime envelope birth/adoption on a protected fresh card, including another class/person. The absent-claim ordinary path supplies no protected creation authority. C09 939–947 independently requires that very ai_prose birth to refuse and the card's envelope count to remain one.

Thus a conforming implementation stops C27 at sibling setup; it never reaches the purported whole-slice rollback oracle. Allowing this call so C27 reaches shred would contradict C09 and the accepted birth protection.

Minimal correction: preserve the runtime birth denial and bind an explicitly qualified negative corruption fixture for the otherwise-illegal sibling, with exact isolated ownership, fault/restoration and before/after invariants. Such a fixture must be labelled adverse setup, never lawful envelope creation or a positive prose path. If that constructor is not admitted/qualified, C27 remains unbound rather than runnable. U4's successful nonzero prose scrub and failing nonzero member remain separately owed; the current source's zero-row sibling cannot satisfy them.

### OW-F3 — P1: malformed transport negatives do not detect error-detail disclosure

The accepted physical contract line 83 requires fixed OV_TRANSPORT_INVALID without row, parameters, SQL or error-detail repr. The shared invalid helper 1605–1609 and real-driver C28 1428–1431 check only the exception class name and presence of that marker. T02 supplies a negative payload echo at 1643–1644 but never checks whether that payload appears in the raised exception.

A decoder that raises OverflowTransportError with the fixed marker followed by repr(raw_row) would pass every authored malformed-row negative. These controls therefore do not establish their claimed no-echo refusal property. This is a falsifiable witness gap; no actual decoder or live leak was observed.

Minimal correction: strengthen the existing captured-exception oracle to verify the fixed public error representation and absence of row/parameter/detail values, including any exposed exception-chain formatting. Use distinct fictional sentinels in the already authored negative rows so echo is observable. Retain exact error category and the independent no-write assertions; no new case family or permissive catch is needed.

## Viable prospective old-path reds and discrimination

The B class uses incumbent call signatures/direct SQL and a fixture-only binding_version column probe; it does not install fake future APIs. Its behavior oracle does not branch to accept old behavior. Individually useful prospective reds include:

| Subject | Source-supported incompatible behavior / required failure |
|---|---|
| B07, 395–408 | A real unrelated same-tenant report is assigned while an active queue's words are scrubbed by direct UPDATE. The older id-only linkage lacks full input/result custody. The required refusal must fail when that valid unrelated assignment is accepted. |
| B08, 410–421 | Runtime born-finished INSERT adopts a real existing report. A preexisting report/FK supplies valid setup; successful insertion fails the refusal/count oracle. |
| B02, 260–280 | Actual active input UPDATE attempts expose mutable input. Its six subcases need individual classification: tenant reassignment may already refuse through RLS; that refusal is not proof every other field was protected. |
| B06, 361–393; B09, 423–439 | Marker-only paging and DL source/reason/identity mutation are real incumbent SQL paths. Acceptance of the illegal mutation fails the refusal oracle; the real pager positive remains a separate preservation leg. |
| B14, 560–570 | Integer reporter_ref reaches the real normalization failure. Main _validate 441–475 and historical 451–485 do not validate reporter_ref. The actual drain catches Exception at main 986 / historical 1031 and can destructively classify that programming failure as poison. Failure to propagate AttributeError, or filing a DL/source change, is the intended behavioral red. |

B03's reportless terminal UPDATE controls retain the exact FINAL text check and original row/DL comparisons. Missing exception is a reached guard-oracle failure; it does not imply that assertions after assertRaises executed. A foreign-report leg in B13 can hit an existing FK/RLS refusal: an unrelated native failure is not a demonstrated custody red. Same-tenant unrelated/other-queue assignment supplies the discriminating companion.

These are static viability assessments, not observed outcomes or permission to select/run them. The complete existing-path class still needs the corrected principal, historical migration/interface match, exclusive worker/container allocation, source import closure and actual native result inventory. Future C/T classes deliberately fail setup when their required APIs/adapter are absent; that failure is not an old-product behavioral red. No whole 51-method historical run can be called intended red merely because v2 is unimplemented.

The authored controls otherwise preserve useful concrete distinctions: real producers/artifacts and independently calculated salted UTF-8 commitment; actual backend/transaction claims; pending outer-COMMIT versus caught savepoint failures; deterministic lock ownership/skip; fresh RR read-only recovery with connection closure; unchanged source/neighbor/counts; actual page/stage faults with restoration. Receipt construction is a specified input oracle, not a copied DB protection engine. C11's post-successful-commit exception is synthetic acknowledgement loss, not a native crash or completed-COMMIT failure. C18 calls real creators before interruption but does not prove crash recovery. Factory adapter-binding patchability and real driver/backend behavior remain unqualified until actual candidate source and runtime evidence exist.

C17 correctly uses a real JSON-null queue, generated NULL channel and OV_UNCHANNELED. C28 tests real-driver SQL NULL using a fabricated SELECT row, not a genuine claim. C29 targets real wrapper nested-null/exact Decimal round-trip. T01–T03 are explicitly fabricated cursor codec supplements, not custody or real-driver evidence. No public SQL-NULL/JSON-null confusion is accepted.

## Complete ten-family coverage remains open

The map accounts for all ten families but does not furnish every required instrument. U1–U6 are consequential, truthful residuals:

- U1: actual authenticated operator/session and lawful queue HTTP consumer.
- U2: lawful positive human reentry, CAS loser, cap-to-new-queue/eventual report and actual QR1 scrub/read/export.
- U3: lawful R172/OV3 aged wordless finished-only removal and retained outcome; runtime DELETE refusal is narrower.
- U4: successful report plus nonzero prose whole-slice scrub and failing nonzero member; C27 is additionally blocked as above.
- U5: real migration/version preflight, intact active legacy upgrade and matched old-worker rejection; owner-created ambiguous history is only a negative.
- U6: separate two-poison/report-versus-poison interleave, preexisting wrong open-quarantine attachment, late/deferred artifact corruption and completed-report outer-COMMIT failure.

C15 has three matching-code positives; C32 has all 13 valid-input/code negatives. This establishes the authored scope, not exhaustive successful poison-code/first-failure execution. Sabotage specifications with real current oracles remain prospective; reopened-history/retention/mixed-version and other U-labelled instruments cannot be claimed from similarly named methods. Neither disclosure nor method count waives these obligations.

## Preservation, limits and stop

This review used raw-byte hashing, bounded text reads, stdlib AST/JSON inspection and no-network fixed-object Git reads. One inert local assertion initially used an overly narrow pattern to recognize the fixture login; it failed without printing the DSN. A corrected bounded recognition confirmed the already admitted postgres fixture login. That inspection failure was neither a test result nor an approval rejection.

No witness/product was imported, collected, compiled or executed. No DB/container, provider/network, actual environment/credential/config, held source, private/vault/transcript or paid action was accessed. No witness/product/Git mutation occurred. The only write is this new independent door. All incumbent subjects remain frozen. Q37's DL1-only release supplies no OV1b runtime or held-source authority; other specific holds and the cost pause remain.

Disposition: preserve this first freeze; correct OW-F1–F3 in a separately reviewed successor. Retain U1–U6 and actual source/runtime qualification as distinct open duties. No automatic product construction, runtime activation, full OV1b acceptance or next firing follows. **STOP for root's different actual-byte adjudication.**
