# RET1/U4 — receipt argument source correction R3

B is fixture maker; D/root are different checkers. Requested GPT-6.1 Sol High; no serving telemetry is available. T3 fictional support source, off the execution cliff. This is a source-only correction, UNRUN and not self-accepted.

## Basis and exact correction

Whole charge: CODEX-RET1-U4-FIXTURE-RECEIPT-ARGUMENT-CURE-2026-10-03.md, 3076 bytes / d090ec25ee9ee0c0dd4ade23a5d0304e08b51e92022dfb914ca29f34d1c259af. Whole different-source finding: CODEX-RET1-U4-FIXTURE-CURES-R2-INDEPENDENT-DOOR-2026-10-03.md, 13486 bytes / ab1c5faf54cf0dab1bbc829f7e520b0f2cc470ed0271d44d1774743d72057b5f. The prior cut is retained at 71ef5d80613193eb2e145ea0af8114c12df6ca61.

Actual consumer SQL R2, 206470 bytes / 9ac2ae9518f10b79ccac435f24e7f2eb93a78132f2867a5d1ac1ef7054245432, lines 1015–1018 declares spine.register_report_source(p_tenant uuid, p_report uuid, p_stage uuid, p_receipt uuid). The only executable changes are the argument tuples at fixture_adapter.py lines 705 and 712. Genuine legacy_stage_id is now argument 3; the genuine foreign or newly captured local receipt is argument 4.

```diff
--- fixture_adapter.py@R2
+++ fixture_adapter.py@R3
@@ -703,5 +703,5 @@
             before=self._pair_retained(other)
             error=self._native_error(self.case.app,'SELECT spine.register_report_source(%s::uuid,%s::uuid,%s::uuid,%s::uuid)',
-                (self.case.tenant,subject.report_id,foreign['receipt_id'],subject.legacy_stage_id))
+                (self.case.tenant,subject.report_id,subject.legacy_stage_id,foreign['receipt_id']))
             native.append({'boundary':'register_report_source','error':error,'before':before,'after':self._pair_retained(other)})
             before=self._pair_retained(other);error=None;captured=None
@@ -710,5 +710,5 @@
                     captured=authority.capture_receipt(self.case.app,tenant_id=self.case.tenant)
                     self.case.app.execute('SELECT spine.register_report_source(%s::uuid,%s::uuid,%s::uuid,%s::uuid)',
-                        (self.case.tenant,subject.report_id,captured['receipt_id'],subject.legacy_stage_id))
+                        (self.case.tenant,subject.report_id,subject.legacy_stage_id,captured['receipt_id']))
             except psycopg.Error as caught:error=caught
             native.append({'boundary':'register_report_source_local_new','error':error,'before':before,'after':self._pair_retained(other),'capture':captured})
```

Old adapter: 81691 bytes / 5c56e075d2c97b2375ddd63e806b23f9c831239ca71a2628bc5fa5dfa6b59393.
New adapter: 81691 bytes / 074ecee81b02901f2de49983eeeb0cbad60f533c01fc2d745ba961cb9d44bf94.
Length and line count are unchanged. Exact line comparison finds only 705 and 712 changed; both literal substitutions occur once. AST parse and inert compile pass; neither compiled source nor subject imports were executed.

## Preservation and attribution

The detached R3 manifest enumerates all 15 other R2 subject identities plus the original R2 manifest. Every listed byte count and SHA matched before editing and after saving. R2 cure report, BINDINGS, HANDOFF, manifests, both proposal patches, query observer, seed, allocator, driver, ACK proxy and F backend/runner files remain byte-identical. Frozen witnesses remain untouched; no proposal is applied and no case count changes.

The genuine report/stage identities, actual receipt capture in its owning transaction, native refusal/error expectations, complete T/U rollback snapshots and lawful fresh T birth/receipt xid/backend/login positive are unchanged. This corrects the positional boundary only. Actual native refusal must still be observed and attributed to the combined real registration boundary; source readiness alone proves neither receipt isolation nor runtime behavior.

CF-F1 overdue responsibility and correction-first product binding remain UNBOUND. Stale application CONFLICT/application-ineligible disposition remains required; prose WITHHELD alone is not a replacement. No witness relaxation, product/SQL edits, imports, collection, runtime, Docker, DB, installer-capture access, Git operation, provider/paid or held input access occurred. No guard refusal occurred. Historical statements are preserved and qualified by this separate successor. Stop for D/root review, then resume the separate read-only F installation-result review.
