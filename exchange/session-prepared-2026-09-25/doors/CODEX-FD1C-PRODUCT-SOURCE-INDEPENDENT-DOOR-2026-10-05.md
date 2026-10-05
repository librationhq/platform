# FD1c product source and disclosure independent door — 2026-10-05

## Verdict and role

**SOURCE CORRECTIONS REQUIRED; normal unaccepted source backup READY within the exact reviewed graph and twelve-path delta.** This is a T2 source review, off the execution/activation cliffs. A authored the independent FD1c plan and witnesses, not this product. This door accepts neither A's witness apparatus nor product behavior. No subject import, test, browser, SQL, DB, resource, provider, environment-value inspection or product edit occurred.

Frozen product: `6afb6538be230431db50323901ffd265063133c3`, tree `c0556a458ea1599b835733a69a1a3c31c51dca3f`, sole parent `17aecbdbdeb339509d9fdecf78a4e020fce0dff8`. All twelve actual HEAD/index/working byte comparisons pass; status is clean. Every path outside that delta has the parent's identical mode/type/object identity. Generic Codex author and committer headers and the complete source-only commit message were inspected.

## Controlling records and coverage

All locations below are repository-relative.

- Product charge: `exchange/session-prepared-2026-09-25/briefs/CODEX-FD1C-NATIVE-REPORTING-PRODUCT-MAKER-2026-10-05.md`, 9461 bytes / SHA256 `dd0d8ec42deb1834074fce7e644b4e348af3be45b8d362298d29a65cfcefdfad`.
- Complete accepted R2 plan: `exchange/session-prepared-2026-09-25/investigations/CODEX-FD1C-R249-COMPLETE-PLAN-R2-2026-10-04.md`, 39454 / `837d501800eaacb9c03eb3a203f3417db95ea33c20c86fe37ee7e53ab8e8a1da`.
- Accepted R2 source-preparation door: `exchange/session-prepared-2026-09-25/doors/CODEX-FD1C-COMPLETE-PLAN-INDEPENDENT-DOOR-2026-10-04.md`, 25403 / `500563ea3c7fcd3f65e0f4f0d62f87581bf433f88aa6ff60e437dd6d490e7769`; controlling successor judgment lines79–113.
- Product manifest: `exchange/fd1c-native-reporting-20261005/MANIFEST.json`, 2716 / `f21a09a4c99ef379a6855eaa04a803b4520b425a48c2665ec11a651f528a93d8`.
- Product handback: same directory `HANDOFF.md`, 6424 / `3eb28ac5143aebe4fcab75850a7b60209cc1d0c09294be64d314d5e87a493a8e`.
- Maker static receipt: same directory `STATIC-CHECKS.json`, 2721 / `3995604b645f9c4984d43a212d439b36d28650739ee78a29df4864192b3680ff`.

I read both new Python modules completely, the complete additive SQL, all incumbent/frontend changes, the actual ordinary-drain function, complete maker records and relevant accepted contract. Old app/damper semantic coverage remains confined to admitted units and this delta. Actual finite Git/source check6070c8 and raw commit/records check4c7ec1 were read; no unrelated tracked-body comparison loop occurred.

## Concrete corrections

### F1 — protect cursor acquisition before poison classification (P1)

`packages/spine/intake/damper.py:982–987` enters the new linkage cursor before setting `lineage_phase=True`. Plan125 and accepted door107 require that phase **before acquiring/entering any cursor or helper context belonging to this lookup**, then through matched DELETE and transaction exit. A failure acquiring that cursor after successful `intake_report` leaves the phase false; a non-WORLD exception can therefore enter the existing quarantine/delete transaction at995–1028 and misclassify a valid queued input.

Move the phase boundary before this cursor acquisition. Retain its successful NO_WEB_MAPPING-only reset and existing pre-hook payload/WORLD semantics. The discriminator must earn a fault at that acquisition boundary, preserve the original error, and verify rollback/queue preservation and no quarantine; a setup/import denial is not evidence.

### F2 — the drain lease does not cover its owned transaction (P1)

`packages/spine/intake/web_attempts.py:603–625` obtains its only Authority lease inside `link_ordinary_receipt` and releases it on return. The caller still performs overflow DELETE at `damper.py:988–991` and exits `conn.transaction()` begun at939. Authority210 and279 describe transaction serialization/waiting; its actual active count drops in296–299, and `stop_and_wait`278–284 waits only that count. Thus a matched drain can finish the helper, remain blocked before DELETE/commit, and permit stop/bind of another generation while its old owned transaction is still live.

Plan98 requires waiting in-flight transactions before the owned restore cut; plan162 requires rollback to wait existing transactions. Missing external restore adapters remain explicit debts, but cannot make this narrower source owner a transaction-completion barrier.

The correction must retain the same qualified owner across the matched drain's actual transaction exit, including exceptional exit, without accidentally disabling lawful legacy NO_WEB_MAPPING drainage under an unbound web profile. Prove the barrier with a held matched transaction followed by stop/rollback and original commit/rollback observation; do not substitute helper-return or a declared quiescence boolean. Actual external generation custody and multi-node/worker quiescence still require qualification.

### F3 — committed invalid input returns the wrong state outcome (P2)

`web_attempts.py:487–551` validates submitted fields before its COMMITTED branch. A known InvalidFields on an authenticated live COMMITTED attempt reaches `member_front_door.py:381–387`; its recheck sees COMMITTED and returns unavailable503. Plan86 explicitly specifies **changed/invalid committed body → conflict409**, without correction/reissue; plan143 preserves supported fields from this request in a protected read-only conflict response with the owned receipt link.

Keep malformed transport/forged authority fixed refusals, and preserve ISSUED422 correction. Route the known committed invalid-body case to the committed409 contract, with no producer, no editable resubmission action and no retrieval/echo of an earlier stored body. Exercise valid committed receipt, invalid changed request, unchanged producer/outcome facts, and restoration.

## Bounded erasure integration question

SQL37–38 installs default NO ACTION FKs from both report IDs. Its immutable outcome97–101/link109–111 retain those IDs, and `close_source_mapping`641–661 only changes state to CLOSED. Closing alone therefore cannot permit physical deletion of a referenced report while retaining the attempt row. Plan96 separates source-content and control-metadata lifetimes and leaves lawful minimum retention to the actual policy owner.

No admitted erasure implementation body was supplied in this review. I have not inferred that incumbent erasure physically deletes reports instead of crypto-shredding retained rows, nor opened a new supplier. The remaining integration join must establish the actual source lifecycle and deletion/closure ordering. If physical report deletion and continued minimal metadata are required together, the FK/state/history interface needs a compatible repair; if the qualified lifecycle retains report rows or lawfully deletes attempt metadata first, identify and verify that exact behavior. This question is not a proved incumbent-erasure failure.

## Source identities and backup boundary

| Payload | Bytes | SHA256 |
|---|---:|---|
| `exchange/fd1c-native-reporting-20261005/member_web_attempts.sql` |7952|0fca14eee845834c94d7b2624ffc06df95e27eb00319f2d5e64a3356638a1142|
| `packages/spine/api/app.py` |91471|6be79fb3993df21c4769373e9c24335395ffb02734dd621c6382a0a533824e0a|
| `packages/spine/api/member_front_door.py` |20143|21d0424429acf505b3b87dd17df5fd8f2079629539443dff240996b6b5b4c59c|
| `packages/spine/intake/damper.py` |78703|07175ac96934b78a5bd3fdab27b7bff9de350a4695f85ea9b94141117d812de6|
| `packages/spine/intake/web_attempts.py` |29492|9fd7087bde097847f196016af7dc7928004885155600b87f316d579e3f16d8cd|
| `web/index.html` |950|f2b5ad72315498702da5a3889ccfd9b48848f3deb30cbeaedef01a5a1ec63a47|
| `web/src/ReportPage.tsx` |1036|12d77c419703dda3108c5160090a430729ef0b6c213eced3397d5ed74aae54a7|
| `web/src/main.tsx` |889|5600a18e4dcc3b6a4aec194fbcd9ed09e4d9e4d431b40177787ad4182b98e306|
| `web/src/router.tsx` |2702|be0fe78847aac19b105a6b18a9163bbefbfb3f12e9c9a9d15614dbb0e91d823b|

Together with the three records above, this is the complete twelve-path delta. The new modules/SQL, actual changed text, records and full message contain no concrete account coordinates, credential values or private capture/inventory bodies. Secrets are generated or explicitly injected; no key is authored. The preserved incumbent bodies are inherited from the already-public17aec basis, not newly admitted by this disclosure review. Unchanged EmergencyHelp/SafetyLine object identities remain bound.

The exact sole-parent graph was checked; held5a78d8989 is not an ancestor. Root/D's earlier exclusion of later f27 browser evidence is retained as attributed evidence: the shorthand f27 was not a resolvable object in my targeted check, so I did not invent a full identity or search other refs. Root's prior495328 establishes public base/absent new remote branch; this review performs no remote action. Normal backup must preserve the unaccepted source status and these findings; it is not main integration or approval of product behavior.

## Limits and next complete action

Issuer-only existing eligibility, per-attempt cookie paths, canonical MAC domains, bounded escaped ISSUED refill, native help before optional scripts, forced tenant RLS and exact queue-origin linkage are authored interfaces, not observed behavior. No actual policy duration, word seating, external key/generation/cleanup/read-scope/readiness owner or restore-serving adapter is earned by this checkpoint. The unnumbered migration, genuine roles/constraints, all thirteen independently bound witness families, native/AT/legacy controls, runtime admission, full gates/CI and normal landing remain owed.

Different product maker repairs F1–F3 against these exact sources while preserving this checkpoint and failures. Root separately resolves the erasure supplier join and deployment bindings; independent source review follows the frozen correction before any execution. No new guard refusal or source mutation occurred in this door.

Signed: A, independent of the FD1c product maker; source/disclosure scope only.
