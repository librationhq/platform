# Deliberate session-check focus recovery

T0/off-cliff, exchange-only fictional maker work. Current source is `web/src/MemberReport.tsx`, frozen under `candidate01/inputs/web/src/MemberReport.tsx`, SHA-256 `536b1a9087adad728b65be6bf56ab8b13af85872bcf443971305f4c4d53da2ef`. The complete implementation delta from `bf12fc0c92e81de9349d5d87c99d3ecdb735359d4039382917c963d1bcc7eea7` is `implementation.diff`.

The previous independent refusal remains intact. It reproduced a focused Check session control disappearing to BODY after unconfirmed logout was followed by a valid member or unverified context. This maker does not change that refusal into an approval. Root and two independent follow-up reviews must assess this new successor.

Only the deliberate Check session click handler changes: it focuses the existing persistent session status synchronously before calling the unchanged `owner.refresh()`. No completion effect, second session state, transport, text, scope, credential lifetime, native button behavior or keyboard interception is added. Passive pause/refresh and the existing report-return focus rules are unchanged. The same handler also covers retry from an initial failed context and a retry while the first context read is pending. A later deliberate focus choice remains untouched on completion.

## Captured evidence

- `baseline01` runs the unchanged predecessor: **95/101 pass, six fail**, zero skipped, TypeScript 0. All 89 carried maker tests pass. Five of the seven exact reviewer probes pass; both refused Check session cases fail again. Of five new cases, passive pause/external refresh passes and four deliberate-recovery checks fail.
- `candidate01`: **101/101 pass**, zero skipped, TypeScript 0. The exact reviewer probes now observe the connected `DIV#member-session-status` after both member and unverified recovery. Their test bytes and all 89 carried tests are unchanged.

The five new cases cover initial failure into member and unverified reporting, deliberate retry of the first pending request with its late stale response, repeated context failure while respecting a later selected control, and passive pause/external refresh. All assertions, fixtures and harness code are identical between baseline and candidate. The only differing runtime input is MemberReport. Both runs report no bound-input/dependency drift, no runner error, and reaped children.

`run.py` captures fixed source inputs and the exact prior refusal/probes, verifies nine cached dependency files, and refuses to overwrite a run. It uses cached TypeScript and Vitest, explicit `--configLoader runner`, one worker, disabled environment-file discovery, a local temporary directory and a fixed environment without repurposing HOME. Each child has a 55-second bound and owned termination/reaping. No installation or service is involved.

These are source and fictional jsdom results. Actual native focus, focus visibility, keyboard behavior, assistive-technology announcements and authentication remain unqualified by this unit. Existing text and all founder reservations retain their status. The previous candidate, refusal, tests, own-record work and unexecuted native packet remain unchanged.

All writes stay inside `retry-focus/`. No API/DB/service/browser, product/canon/Git/index/ref/remote, protected/vault/secret/sealed/founder/parked lane, scanner, oracle, provider or purchase action occurred. Stop: this unit ends with the frozen successor for root and two independent follow-up reviews; no further action is armed.
