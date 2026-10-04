# ACT1 initial-four R3: independent integration door — 2026-10-04

## Verdict and scope

**R3 positive RUN/RED: one witness assertion failure, zero native/test errors; three UNRUN.** The failure is a supported P1 witness representation defect, not evidence that the native UUID result violates product/schema law. The selected narrow witness correction is justified for a different maker/door; no correction, retry or acceptance is performed here. The captured preparation guard compatibility cure now has actual installed-body and successful selected-path observations, without claiming a completed first-four positive.

Independent GPT-6.1 Sol High DOOR, neither product/witness/support maker; T2 report-only source/evidence work, no cliff action. Sole write is this NEW report with upfront escalation. No prior frozen door, result, product/test/support, Git state or runtime resource was changed; no import/test/SQL/DB/Docker/network/acquisition/retry/session.py/fetch/helper executed. Initial-four R3 captures are expressly admitted for this task. Eight-origin witnesses remain outside this actual attempt and UNRUN. All Q39–Q46 and other recorded holds persist, including stopped Q46 and incidental fetch. Root independently judges and owns the next step.

C = `/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923`; P = C + `/exchange/session-prepared-2026-09-25`. Canon authority is literal admitted `git -C C show origin/main:<path>` at `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`, not stale working product. Prior public duties and exact source qualification are retained by the frozen R2 integration door, 38090 / `041f4685484aeba58a4efc3cdea42c4b6488fbaec650c1a971bb493684059160`, unchanged here.

## Exact evidence and custody

Independently rehashed actual files:

| Evidence | Bytes | SHA256 |
| --- | ---: | --- |
| P/evidence/act1-sender-first-2026-10-04/attempt-r3/RESULT.json | 372353 | `44f2c549857b948ba532929a024ccc157e971e093b91f2cfbc0e49bc670b5a9f` |
| /private/tmp/libration-act1-sender-first-20261004-r3/RESULT.private.json | 372353 | `44f2c549857b948ba532929a024ccc157e971e093b91f2cfbc0e49bc670b5a9f` |
| Same private attempt, case-01/case-result.json | 142849 | `718896f9616bc0b70bbd92f8821969f085e216b012a81c67985b6193761e1c5e` |

All **301** named raw capture files were independently size/hash checked with zero mismatches. Actual copied caller and source caller are 49941 / `aad99dbfaff9c18d357577569885b0def3e8d68b52232851d2173d5306852a9f`; controller 53072 / `62dac68f87b28a816a5431dc3783f5fd748b7f55c4e23127ef14efce615ddc19`. These match actual result controller identities and the independently qualified R3 support. Result inputs equal its frozen support manifest; materialized incumbent map equals the admitted main manifest; actual 128-row ledger equals all 128 expected migration digests. Supplements completed with exact input/applied hashes, committed and IDLE, without prospective migration registration.

Actual loaded frozen witness is 30098 / `95970d8efe6d462f674be120417b0b0191d3b7dc024cbedb37de1e883e619188`, alias act1_sender_frozen_witness; factory is 19560 / `c243300f4f07afcfef693e623486103db907ac174b9e60a43db42dec64dc3410`. Send/entry/authority loaded paths/pins match qualified product. Seated/after-test inventories are exactly equal (161 entries); every initial 160-entry pin is unchanged, sole added entry psycopg_binary._uuid. Recorded psycopg 3.3.4 binary/libpq180000 and native Python3.14.3 match custody; psycopg.types.uuid is recorded as 1635 / `64e5e3d1bfe2ef25e9f90121dc324b058cd124db2ee33866513064ba551024c2`. These are recorded file/load identities, not a universal in-memory mutation proof.

Five distinct authenticated native sessions use creator owner and separate data/registrar/guard/observer roles. The four runtime roles have all elevated flags false; current_user=session_user, common fictional tenant/database/endpoint, UTC/read committed and IDLE. Actual attributed freeze throw/lift episodes 1/2 yield unfrozen version2 before activation. Both applies and seating/preflight succeeded.

Case1 nonce `3553452c5df171f1bf4179e4c24c2f96152f2d219ac13045b6e7303d445d267b`, name act1-sender-first-20261004-01, CID `05f394a21323734ea5a57fa48c6f8c73ab0077067e74fb7c1c442b8c56521bf5`. Child exit0 truthfully represents completed semantic RED, not pass; parent overall is positive_control_failed and stops. No cleanup errors; retirement ownership proved, existing runtime roles restored NOLOGIN, stopped/removed. Nonzero raw commands1/147 are expected absence checks;7 is an initial readiness probe. No hidden failed close is evidenced.

## P1-R3-1: raw UUID token incorrectly required to be text

Actual unittest has testsRun1, successful=false, apparatus=false, errors=[], one failure, no skip/expected/unexpected outcome. The original trace identifies exact selected test `test_positive_fixed_local_full_send`, line387:

```python
self.assertIs(type(page_token), str)
```

Actual AssertionError is `<class 'uuid.UUID'> is not <class 'str'>`. SQL selects raw `page_token`; it casts only preparation_transaction_id to text. The preceding exact result-count/session/outbox checks and delivery UUID check completed. This is correctly classified executed_test/semantic_failure, with original exception and no fabricated native SQLSTATE.

Whole literal canonical `db/migrations/0073_the_inversion_becomes_real_and_the_page_gets_its_token.sql` is 6084 / `60b25ab7048f2a4b6e82313fc444bb5c62c45644212daa72424246ad3aeb8a19`: it defines `page_token uuid NOT NULL DEFAULT gen_random_uuid()`, unique, immutable. Qualified sender migration preserves that column and native type. Canonical send.py (100466 / `02b3b637afced7202cd0695abfa5a2b95429893c85129cdb56e9324e658a73ec`) and qualified send.py both interpolate the raw token with `/n/{page_token}` in an f-string. Thus the real driver's UUID object is lawful for this raw query. PostgreSQL JSON snapshot renders it as text, but that JSON rendering does not imply the raw driver value is str.

Selected C1 contract line233 requires LocalSmsCallV1 body/endpoint/client_ref exact strings and its scope IDs UUIDs; it does not require the database page token to arrive as a string. A UUID formatted into the URL yields a string body as required. The witness later constructs its expected URL by literal `... + "/n/" + page_token` (line417), which would separately TypeError once the bad type assertion is removed; both uses belong to the same representation defect.

**Concrete narrow remediation for a different maker:** keep the raw SELECT and require exact `UUID` for page_token, then serialize that UUID only where constructing the expected URL string. Preserve every other state/origin/admission/marker/receipt/body/metadata/time/seal/session/equality assertion. Do not force schema/driver/row_factory/support/product changes to manufacture text, broaden to accepting arbitrary str-or-UUID, or delete validation. Root may select the precise implementation; the corrected witness must receive independent source review and new exact input pins before a distinct authorized attempt. Original R3 RED remains immutable.

## Full installed preparation evidence

After-store focused catalog captures incumbent-only. Its actual full function body is exactly canonical 0089: 3957 / `0168be2c93a4224c033e64ac41dddff3e389e99b107363f16a9fd73591f73589`; full installed definition native/local SHA256 both `4cfe588cc0d30a0f926f87c48a298da27b83a66ee9e4a10a208a4b5cce33e4b2`.

After-sender, before-test and after-test catalogs capture exactly both focused functions. Installed incumbent body is exactly qualified SQL, 3987 / `8619779eb43e1b6268f7d5015e2c6c222924b6416d3654ca2f30a46cc617f814`; full native/local definition SHA both `064a4dbedf136ca4cb7bef73f11e5dce11f0e68705f941b0b0649244e0f30fbf`. This is the sole 30-byte marker exclusion against 0089, with every other body byte intact. Actual ACT1 origin body is exactly qualified source, 4959 / `9e688db6edcc2f3e799c869e459c2e212879ddc6491e8b1c375f16601048f33b`; full definition SHA `0130e5f22d24da4a1baafb086c0069bc761959435765637b41c1b311c9dfaa50`, native/local equal. Full actual bodies were compared as text, not inferred from existence/hash claims.

Incumbent signature/creator owner/invoker/configNone/ACL is preserved across replacement; ACT1 is creator-owned invoker with pg_catalog,pg_temp and declared ACL. Both aa_notice_origin and delivery_moves_are_lawful are ALWAYS BEFORE UPDATE row guards, in the intended alphabetical order. Before/after catalog differs only in explicit focused_guard_phase; all other captured catalog fields, functions/ACL/security/attachments/ledger are exact.

Relevant raw catalog pins:

- after-store 669991 / `20142c283ef3498d7709a56fa18b932548dc7ce1b8625b4abca799a142eaad1d`.
- after-sender 714758 / `4734af8d39d96fa958f2574491ec135b0e802d7c9c4f3640ebb8b524ed2189ef`.
- before-test 714749 / `16fd6f013a9b34f35f4123b5916528927fb38b422a413cc1ce51beaadd382d42`.
- after-test 714748 / `7763877307b675e8de3ccc3536abfb98ad82356135c74c85ed3e76ecaa84c817`.

## Actual partial behavior and remaining duties

Durable before/after captures are 17884 / `93b442d852082badea8efe4fb053e2a52cf671c0e25e6586df6632c98db682fa` and23230 / `850a3cf861232978c164e6e256647098c4955157cfbc2107be6bb6811ecd0e60`. Changed relations are outbox, notices, deliveries, staging, admissions only. Captured result shows bound executed outbox, notice_active, one gateway_accepted SMS delivery with fixture receipt, attempt_count1, accepted_at, full-xid8 preparation marker text917, and its actual admission at observed revision2. Origin/source epochs and fixture provenance remain coherent. The R2 queued-to-sending compatibility refusal is no longer the observed stopping boundary for this selected execution.

This does not turn R3 into a pass. Assertions after387 were never reached: remaining delivery/origin/marker checks, explicit admission/notice checks, immutable LocalSmsCall scope/body/timing and final history/equality/seal checks remain unexecuted. Captured durable facts and earlier counts are qualified partial observations, not a substitute for those assertions. The three negative selectors remain UNRUN. Eight-origin controls and all later native/race/pool/held/platform obligations remain as previously recorded.

Explicit stop: report saved for root; only a different maker may prepare the narrow witness correction and a different door/root may qualify it. No attempt or retry is armed here, and all prior failures/holds remain intact.
