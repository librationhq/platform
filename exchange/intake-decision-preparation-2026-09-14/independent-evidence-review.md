# Independent evidence review — intake emergency signal

Date: 2026-09-14. Reviewer: `/root/approval_code_review_two`, independent of the probe author. Report-only T0, off-cliff. This review covers the named characterization instrument and capture; it does not review or adopt the separately prepared typed-entry/U1 amendment.

**Verdict: ACCEPT the stated bounded characterization.** No material mismatch was found between the instrument, independently reproduced output and its explicit limits. This is evidence for source-level behavior under scripted dependencies, not implementation acceptance, clinical qualification, emergency-service assurance or landing approval.

## Independent reproduction and boundary

Before source content reads, I validated the explicit eight-path source allowlist: public repository paths, no forbidden path components, traversal or symlink escape. All eight hashes matched the capture and were rechecked before this report was written. The three package initializers needed by the imports (`packages`, `packages.spine`, `packages.spine.intake`) were checked as nonsymlink, zero-byte files before execution. No protected, vault, corpus or parked-package content was read.

I independently ran the unchanged script in a separate Python process with bytecode disabled, captured stdout in memory and compared the entire parsed JSON against the held capture. The process exited 0; all ten cases and eight source hashes matched exactly, with no timestamp or field exclusions. The stdout byte digest was `5faf058d5359801d047721d0f330c9c07f29a9c71134137109e3e8a3e19f569f`, also the held capture digest. Held JSON bytes remained unchanged. No network, database, external service or full test suite was used. Only this report was written by the reviewer.

I inspected the selected production `sms_inbound` and `intake_report` bodies, relevant lexical helper context, and the separate damper `priority_of` branch. The UI and architecture entries in the source manifest were hash witnesses only in this review; they were not rendered, executed or comprehensively audited.

## What the ten cases establish

| Inputs | Scripted admission | Real lexical hit | Returned redirect / disposition | Captured intake SQL arguments |
|---|---|---|---|---|
| `EMERGENCY`, `911`, `URGENT`, `SOS` | admitted | false | true / admitted | overlay `none`; supplied priority `normal`; tripwire v1.5 / false |
| `smoke` | admitted | true | true / admitted | overlay `engaged`; priority upgraded to `tripwire_lexicon`; tripwire v1.5 / true |
| Four reserved words | overflowed | false | true / queued | none: the harness does not invoke intake in this mode |
| `smoke` | overflowed | true | true / queued | none: the harness does not invoke intake in this mode |

These are ten individual cases, grouped above. The current SMS function's reserved-word branch sets a local forced-redirect flag. The captured call to the submission replacement contains `content_text`, `occurred_at`, `provenance`, `reporter_ref`, `source_channel`, `tenant_id` and `verification_tier`; it contains no separate emergency-intent keyword argument. Captured provenance is the scripted unmatched-endpoint `member_sms` / `relay` form. This does not mean all emergency information disappears: the original content text still crosses that call boundary, and later consumers were not exercised.

The unchanged selected intake function derives its captured card overlay and tripwire event from the real lexical helper. The positive control demonstrates that this function upgrades the harness-supplied priority for a lexical hit. SQL arguments and event payloads were captured; no rows or events were persisted.

## Interpretation ceilings

1. **`normal` is a fixture input, not an observed damper decision.** The replacement bypasses `submit_report` and calls intake with fixed `intake_priority="normal"`. Actual `priority_of` has a separate LEP/low-confidence branch after the lexical check. This experiment does not compute that branch or establish the actual production priority of any reserved word, actual ordering, overflow policy or queue fairness.
2. **Overflow is scripted.** Returning `overflowed` causes the selected SMS body to return `queued`. Null captured intake fields mean the replacement never called intake; they cannot establish that a real queue drops or persists any signal, or what a later drain does.
3. **The selected functions are real; their runtime surroundings are substituted.** AST extraction removes decorators and HTTP registration. Connection/cursor responses, endpoint lookup, session checks, witnessed tier, submission/admission, envelope material and commitments are scripted. Input/output objects are simple namespaces, not actual HTTP/schema validation. The clock is fixed. No locks, authorization enforcement, transaction behavior, cryptographic storage or persistence are qualified.
4. **Returned metadata is not delivery.** The capture checks `emergency_redirect` and disposition. It does not record or assert the exact `reply` text. Even an inspected or returned reply string would not prove browser rendering, carrier transmission, receipt, service acceptance or a staffed human response. No provider call occurs in this probe.
5. **Ten strings under two fixture modes are a narrow characterization.** This does not qualify clinical classification, all emergency language, endpoint trust variations, empty or malformed input, STOP/START/HELP handling, browser entry, U1 execution, subsequent routing or support obligations. A lexical miss is not by itself a clinical verdict. No proposed policy or amendment is enacted by the evidence.

The script/capture already state the central fixed-priority and delivery limitations. Reporting the observations within these ceilings is sound; portraying them as an end-to-end failure or repair would exceed the evidence.

## Hash binding

SHA-256, exact bytes reviewed and rechecked at report creation:

| Artifact | SHA-256 |
|---|---|
| `characterize_emergency_signal.py` | `f07d0443e836778518155bcad31e866652671f1561db6685a85cf9d6e4ed215c` |
| `characterization.json` | `5faf058d5359801d047721d0f330c9c07f29a9c71134137109e3e8a3e19f569f` |

Source allowlist:

| Source | SHA-256 |
|---|---|
| `packages/spine/api/app.py` | `4a2b33e6776983313b2d40f22249a434fd1833192ede4e3ff99fb6f1023c4e5e` |
| `packages/spine/intake/intake.py` | `a824b638ede717a63996de2ae8636d4e2e7bf4467bdc7edb4ad92898928b2844` |
| `packages/spine/intake/tripwire.py` | `fc680aedcb127350538fd7c789821c663144680c3e75b88f48d2f06ca460de02` |
| `packages/spine/intake/damper.py` | `f67931f8ea76d139d9ba697cfb8f68f862a1ce807bd308ce4d35421c51d2ec46` |
| `packages/spine/reasons.py` | `0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f` |
| `web/src/SafetyLine.tsx` | `8a8ad2f2b62f504bd3ebe1d570de3d46c6bb4a310d1ea7713281c05543ccfa17` |
| `web/src/EmergencyHelp.tsx` | `603462b0eaec7488b0b455c66a881ad7806979dfca0e5d3435aa66dd2f033d41` |
| `ARCHITECTURE.md` | `8131b94d38f838b19c30531cc3f1caf72107cad33f5b13b4201af6c97984215f` |
