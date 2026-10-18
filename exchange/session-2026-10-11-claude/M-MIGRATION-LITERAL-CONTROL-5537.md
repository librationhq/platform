5537 — missing native-event-literal negative, maker handback

T2 off-cliff STATIC MAKER, /root/triage_5534_continuation. This new unit addresses only P2-5536-1. Frozen5534 and5529 are unchanged. No stopped5518/5520/5521 review or execution work was inspected or judged. A different reviewer must judge this cure; this is no independent acceptance.

Exactly two source lines append one case to probe_0134_native_refusal_priority in candidate/db/apply_harness.py:

    ("wrong-native-literal", "understand.step_completed", native(),
     True, False, "false|false"),

The same existing fixture driver creates a report, uses the same card for the event, and supplies the otherwise-valid native() payload: cause refusal, step u1, matching fictional ai_run actor/reference and non-null run id. Only its event literal differs from the positive native case. understand.step_completed is registered by the public0002_sealed_store.sql source at line35. This source registration is not a claim about installed schema.

The new case is last, after the original24. All original cases retain their relative order and their index-derived fixture card identities. The current file has25 declared fixture cases:8 native positives,7 malformed/provenance negatives,6 retained refusal/outage conditions,3 existing presence/card boundaries and1 wrong-literal negative. These are declared fixtures, not executed test methods. All25 are UNRUN.

Static evidence

The assigned5529 base pin758a489f77b3f161e72fd9a2f05173ecf723ecab31c4e5c0252cc3f5da940786 matched before copying. Removing only the exact two added lines from the complete candidate reproduces the complete base byte-for-byte. Nonexecuting Python AST inspection separately confirms the new tuple is exactly the named literal/native()/report/same-card/false|false tuple; removing it makes the entire candidate AST identical to the base AST. Source structure counts are8+7+6+3 before and8+7+6+4 after. These checks parse inert source and do not import, evaluate or invoke the harness, its helpers, the governed scanner, SQL or tests. STATIC-PRESERVATION.json records the exact checks. SOURCE.patch and both manifests bind the complete files.

The unchanged driver wraps each case in BEGIN/ROLLBACK and reads refused then degraded from spine.card_triage_signals. Helpers, productionSQL/view, checker, assertions, call order, timeouts, resource behavior and all other file bytes are preserved. The existing len(cases) message naturally reflects the new count if this fixture is ever lawfully qualified. No numeric setting, authority, activation, migration rebake or new dependency is introduced. No extra case was added merely to enlarge the count: this one isolates the concrete predicate gap the reviewer identified.

Causal qualification still owed

1. Under an independently authorized and exactly bound future invocation, the lawful unchanged0134 view must accept fixture setup and reach this exact assertion with false|false. The case must use a real report and the same card; the valid payload must not fail an earlier prerequisite. Transaction rollback and the retained24 cases must also be qualified.
2. In a separately controlled isolated variant, remove only the native-arm s2.literal = 'understand.abstained' requirement and its conjunction, preserving the remaining native provenance/cause/step predicates, legacy arm, degraded arm, correlations and report-presence requirement. Source reasoning predicts this exact case then yields true|false and fails its expected false|false assertion. This is a prediction, not an executed mutant result.
3. A setup, migration, SQL syntax, permission, provider or process failure is not evidence that this literal safeguard was tested. If the lawful baseline fails early, or the variant never reaches the intended assertion, the causal obligation remains open. No variant SQL, execution command or STOP bypass is supplied by5537.

The new fixture is authored after the production predicate and the5536 finding; there is no retroactive tests-first, failing-before/passing-after or runtime-success claim. Future source composition, independent ordinary/different-vantage review, exact checker register/digest/revert requirements and actual qualification remain root obligations. Declining5537 retains exact5529. This tiny overlay does not independently validate5529's broader changes or the complete AC5/platform contract.

Scope and provenance

Full goal, brief,5536 FINAL,5529 REPORT and CHECKER-CHANGE-PROPOSAL were read. The relevant apply-harness header/probe/call, complete0134 view and0002 literal registration were inspected. All-read extents and hashes are in READ-PROVENANCE.json; whole-file hashing/AST comparison is distinguished from semantic line reads. One guessed0134 filename was absent and yielded no content; the exact filename was resolved from the admitted migration inventory and then read. Card3212 marker-exclusive bytes SHA256e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a and Vision SHA256512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21 matched.

Only5537 candidate/base/report artifacts were written. No imports/evaluation, subject helper/test/scanner execution, SQL/DB, native/process fixture/probe/signal, Docker/browser/network/provider, installation, host/account/spend, protected/vault/hidden/.env/sheet input, subdelegation or public act occurred. All native/resource/backend STOPs and5214round4NOT_READY persist. REPORT.md equals FINAL-TEXT.md; OUTPUT-HASHES.json pins all package files except itself. Explicit stop: source handback complete; no runtime action is armed and the full platform goal remains open.
