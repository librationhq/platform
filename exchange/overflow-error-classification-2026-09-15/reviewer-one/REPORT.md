# Independent overflow review ONE — REFUSED

T0/off-cliff, exchange-only, 2026-09-15. I authored neither selected delta target and read no peer review reports or probes. This is a bounded refusal of the current two-target candidate for one P2 caller-validation inconsistency. It is not a finding of disclosure, lost data, a new authority violation, or a guarantee that every prepared review must eventually succeed.

**Finding R1 — preparation omits the newly validated reporter field.** Selected `console/quarantine_review.py:59` calls the shared validator without `reporter_ref`. The new `damper.py:441` rejects non-string/non-null reporter values, and `submit_report` now supplies that argument. Consequently unchanged input can pass preparation and deterministically fail confirmation. My actual PostgreSQL/HTTP probe seeded a malformed dictionary reporter value **before** preparation, then changed nothing: preparation returned200; confirmation returned409 with exactly `reporter_ref must be a string or None`. The separate no-DB `caller_alignment_check.py` reproduces this mismatch directly and exits1 (`caller-alignment.json`).

The existing read projection sets `readmittable` from the intake source marker alone (`console/quarantine_read.py:298`), a broader historical limitation. This review does not demand that projection solve every possible failure. The exact new inconsistency is narrower: preparation already calls the shared deterministic validator, but excludes the field this delta adds to its input contract. Align that caller and add a preparation regression covering malformed reporter values without echoing them; retain valid string/null/anonymous behavior and final rollback. No new policy decision is needed to identify this engineering defect.

**Exact source binding.** Manifest `e72ed9d49a3f1be1806f9f7df5412f7ec028b76358022cf92595a0b0fcb2562d`; patch `176940266940317b10b97424c21800fbe405071a705afe38024efb5a6d747a3d`; parent selected61 manifest `b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11`. I independently verified the supplied README/evidence bindings, all62 selected hashes and every inherited entry against the parent. Applying the patch with zero fuzz and no offsets reconstructed both targets exactly. All59 selected Python files compiled in memory. Runtime AST changes are confined to `_validate`, `submit_report`, `_drain_locked`, plus `InvalidIntakePayload` and `_queued_report_fields`; module assignments remain unchanged. This is byte reconstruction and finite dependency checking, not substantive approval of all ancestry.

**Actual verification.** `run01` executed all7 frozen ordinary candidate methods plus6 original reviewer methods:13 passed, no errors/skips, 37.883 seconds. `run01/results.json` names every method; `tests.txt` preserves their actual outcomes. The six independent methods establish:

- Seven invalid arrival forms leave existing queued work and content-key state unchanged; drain/key functions are never called. Healthy arrival then admits itself and the prior queued report.
- A Python fault after the real performer completes rolls back queue/report/card/key/proof state and propagates the same exception; recovery occurs once.
- An actual23514 fault on the second row rolls back the earlier successful row in the owned batch; healthy recovery admits both once.
- Without the hypothetical fixture DELETE grant, the actual application role still raises42501 with unchanged state. Restoring only that fixture grant enables recovery.
- ISO-week/offset timestamps and invisible reporter strings preserve submission/drain normalization; the Quarantine helper preserves the source payload.
- The already-malformed Quarantine200→409 sequence preserves all snapshot state and exposes no stored reporter marker. This passing confidentiality/rollback control does **not** qualify preparation alignment; R1 records its other consequence.

The seven maker-authored methods were executed independently here and cover actual permission/SQL/cancellation failures, malformed-row preservation with neighbor progress, existing content/time/ref compatibility, injected unexpected/retryable exceptions, and worker error boundaries. Standard unittest loading of the exact new module finds7 unique methods without foreign TestCase discovery. The separate caller-alignment challenge fails as expected; its failure remains unresolved in these frozen candidate bytes.

**Diagnostic classification under selected D10.** I read the exact public wording decision packet's delegation boundary and internal-diagnostic clarification. The four forms have these actual surfaces:

| Form | Reach and classification |
|---|---|
| `reporter_ref must be a string or None` | Reaches the existing Quarantine final409 detail; measured generic field/type fact, no stored value. Neutral technical explanation, with R1's timing defect. |
| `queued payload must be an object` | Internal queued validator detail; the drain records the exception class, not this detail. No new exposure entitlement. |
| `queued payload is missing {field!r}` | Internal detail using only a fixed required-field name; likewise not newly surfaced. |
| `undrainable intake_overflow row: InvalidIntakePayload` | Existing quarantine reason projection, now an explicit input-contract classification. No private payload echoed or additional read access. |

These meanings fit bounded technical/neutral diagnostics and do not change authority, recipient guidance, retention, or privacy promises. Internal diagnostics are not ordinary operator-copy candidates merely because they are technical. This judgment does not enact the initial reserved wording/guard amendment, grant exposure permission, or attribute maker words to founder ratification.

**Limits.** Historical127 migrations only, cached PostgreSQL18 image, Python3.12.14. Assigned worker4319/loopback9820 passed absence/port/image preflight and used no-pull,1GiB,2CPU,256PIDs and an exclusive label. Both fixture instances were label-verified removed with volumes; worker absent afterward. All285 measured run inputs remained unchanged. The HTTP probe uses the inherited legacy connection and does not qualify application-role HTTP ownership. No production DELETE grant, current-migration install, complete Quarantine journey, all caller/role/zone/officer coverage, real pooler/server/IdP, wire/P0, full oracle/platform, authority enactment, or landing is approved. No product, canon, Git, protected package, provider, or external system was changed.
