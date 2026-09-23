# Independent reviewer two — notice approval/refusal server

2026-09-14. T0/off-cliff, report-only. I authored none of the candidate or its dependencies. I inspected the notice-only diff and source before the maker's reasoning, then checked the contract, selected Q6/D10 basis, changed tests, relevant unchanged implementations and database constraints. I did not confer with reviewer one or use another reviewer's verdict as evidence.

**No material refusal found in this bounded server candidate.** This is an independent code-and-finite-PostgreSQL review of the identified bytes, not a formal oracle result, door identity, enacted amendment, landing authorization, deployment approval or completion of R6.

## Exact subject

| Artifact | SHA-256 |
|---|---|
| Cumulative 18-target `candidate.patch` | `5275a42863a2b676c16e1c26a9c5126cf2e631067d0bae23f4a095dabbb27827` |
| Own 11-target `notice-only.patch` | `0ac47cbefd0b7b35b44371f78ec35eb64ef040856f77b6c3aaad7b1e1d51d161` |
| `source-manifest.json` | `465e0e06b41bf19e9f663952c13b2d0025dd9766285aa56eb561805bcc974350` |
| Maker `README.md` | `fa593334051b800f30d0bf648f3466e0581b53d97d0dffd52d5a422771fdcb81` |
| Final `api/console_api.py` | `491762be16305cd732a5345543a47fa2aad19efe58a304eab4da0722968be0cb` |
| Final `notify/compose.py` | `118c32d475cd20d122084bf3ae19ce268f11fa863216371fa02bc78ced004510` |
| Final `notify/freeze.py` | `c44ec2e35a16171423d8b9d8ada3ba8a49885027742b4e489663e6e53c987fea` |
| New `notify/notice_action_review.py` | `67df7a41454ce8abcf6c899bace05361ad8e2fb2640f3540d180b18589238563` |

The cumulative dependency patches are Dispatch server `72a82c9637c112f73472ef0afbbcf3250bd1cc239947db87386bc9a1effb0dfc` and approval refusal wording `578610058c757972ce8cbe2a0089e357c10b56d245ce270cd3808ea0408a07e2`. Seven cumulative targets are byte-identical dependency carry-through; the own delta is four product sources and seven test files.

I independently reconstructed the cumulative patch from the named actual original files and the own delta from the exact dependency overlays. Both reconstructions matched all 18 candidate hashes. This used `/usr/bin/patch` in two reviewer-owned directories, with no Git operations or product writes. All twelve manifest-listed runtime dependency hashes matched. `snapshot-verification.json` records the complete measured file map. Its SHA-256 is `358c2c0e52f970f30d52cb79fbd96e235a3ca3df3112d294b212f21b8981cb24`.

## Binding and behavior assessment

The approved Q6 design requires distinct review/final actions, exact proposal and actor binding, current server eligibility, unchanged reason obligations, no silent newer-artifact substitution, and truthful result handling. The selected D10 boundary distinguishes routine factual/recovery wording from reserved authority, policy, safety and approval-consequence text. Selection of those directions is not their enactment; this report grants no reserved act.

Approval's outer HMAC binds the raw reason and all five actor fields, plus the existing v1 approval object and its commitment. That inner commitment still binds the full private artifact and snapshot commitment, not merely the displayed count. An older GET-only token cannot satisfy the final schema. The separate outer and inner final checks both execute before the existing approval write. Public `safe_view` contains the enumerated **nine** fields; I read the contract's appended count correction, and found no tenth field or wire change implied by it.

Refusal binds notice metadata, available words, exact raw reason, existing stripped recorded reason, current actor, and hidden raw template selection. Consequently equal unavailable-rendering presentations need not have equal commitments when the underlying selection changed. Refusal does not acquire audience/assessment dependencies that the existing draft-side rejection does not use. Missing rendering or an assessment remains compatible with refusing a draft. The explicit non-null approval-pointer refusal prevents treating inconsistent signed content as unsigned review content; the normal reassessment writer clears that pointer when entering pending approval. It does not change the lawful draft/pending-approval state edges or terminate an audience obligation.

HTTP failures remain separated: schema/visible-reason failure precedes action; unreadable notice is the flat 404; expired/disabled current identity uses existing authentication failure; eligible-but-changed identity, state or commitment gives 409. Unexpected database failure unwinds the transaction rather than being converted to success. The response actor comes from the locked, reauthenticated identity used by the stored act. The approval result means approval recorded; the refusal result means the existing draft terminal recorded with zero held rows withdrawn. Neither means delivered, safe, or chain-folded.

## Lock order and atomicity

Approval takes the existing lineage advisory lock, then notice UPDATE lock, then the eventual parent-card FK KEY SHARE. Correction approval adds shared global freeze coordination then shared canonical campus coordination. The actor directory SHARE and campus SHARE locks follow; the original session cookie is reauthenticated only after those waits and all five actor fields are compared with both the original and fresh identity. These locks remain inside the transaction that verifies commitments and writes the existing business act.

The subsequent approval calls reacquire already-held lineage/notice/freeze locks and keep the existing approval insertion, state CAS and event insertion in the same transaction. The approval FK is covered before authentication. The unchanged staging table has a tenant FK, already covered by the retained campus lock, and no card FK requiring an unaccounted parent-card wait for rejection. Sealed event vocabulary is an existing dependency, not newly mutable authority in this patch.

Refusal takes the notice lock and directory locks without later requesting the lineage lock. This distinction is substantive: a refusal holding the notice cannot cycle back into an approval's lineage lock. I measured both competing final orders and separately measured refusal proceeding while approval remained blocked on lineage. The existing lifecycle state CAS, delivery-row prohibition and event write remain inside the outer transaction; the candidate does not insert a new audience-ending operation.

Supported freeze writers acquire one exclusive scope before updating it. Correction readers take shared global then shared campus scopes; the ordinary approval path and refusal do not gain a freeze prerequisite. State and versions, including explicit absent campus state, enter the correction commitment. The database version trigger changes the version on a real transition; throw/lift cannot recreate an earlier commitment just by ending open again. A rolled-back transition does not become a false historical episode or stale an otherwise unchanged review, which I measured separately.

Direct `compose.record_approval` correction callers now acquire the same freeze scopes before their existing refusal check. I inspected the confession caller and the unchanged freeze triggers. A supported standalone freeze writer requests no notice/lineage/operator lock after its exclusive scope; its tenant FK strength is compatible with the reader's campus SHARE. This is a bounded lock-order assessment for the existing call paths, not a claim that arbitrary transactions combining multiple freezes/signatures in a different order cannot deadlock. Privileged SQL that bypasses the advisory protocol, unrelated schema/DDL locks, and future callers require their own assessment. Other consequential HTTP acts, including the later Q6 campus freeze interaction, are not qualified here merely because they call the shared freeze writer.

## Independent executable evidence

Command, run with the existing Python 3.12 environment and no installation:

```text
/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/r6-notice-review-binding-2026-09-14/reviewer-two/run-probes.py --worker 4282
```

**4/4 independent method-level probes passed, 16.775 seconds, Python 3.12.14.** These comprise nine controlled scenario sequences, not nine separately counted tests. Real PostgreSQL worker 4282 used only the existing `pgvector/pgvector:pg18` image with `--pull=never`, loopback port 9783, 1 GiB/2 CPU/256 PID limits and a reviewer-specific ownership label. The runner refused an occupied name/port and performed label-checked removal including its volume. Capture confirms that the owned container was absent afterward. Other workers were untouched.

| Independent probe | Measured result |
|---|---|
| Session expires while waiting on the **campus identity row**, both acts and preparation/final phases | Four measured blocker waits; all responses 401; no approval, terminal change or rejection event. |
| Controlled approval-versus-refusal final competition, each act deliberately winning once | Winner 200 and loser 409 after a measured PostgreSQL block; exactly one corresponding event; approval row exists only for the approval-winning case. |
| Approval blocked on lineage while the refusal is prepared and committed | Refusal completes 200 while the blocker remains held; approval resumes with 409; one rejection event and no approval event. |
| Campus/global freeze throw-and-lift rolled back in an outer transaction | Fresh review equals the entire prior review; original review confirms 200 once. Rolled-back episodes do not invalidate it. |

The probe assertions are reviewer-authored. The runner adapts the maker's finite module-overlay and bounded container helper; fixture setup, draft creation and blocker polling use existing helpers. They are real database/HTTP tests with synthetic sessions and data, not real campus identity or provider qualification. The capture retains an existing Starlette/httpx deprecation warning; it did not skip or fail a test and prompted no dependency change.

| Reviewer evidence | SHA-256 |
|---|---|
| `probes.py` | `ffcd44ce552f433ea91cbfe271e9d26697d5323b360e9aef5a97a1fc02ddb85e` |
| `run-probes.py` | `97788b62c9361d14d93200060d86fc69db784ea77d015025036d5370a7c8bceb` |
| `probe-results-initial.txt` | `f39f1ee3c1c10625df2289eab5a62016ca7e3375678ebaf466789fbe57bc7504` |
| `verify-snapshots.py` | `4b27d55930971e2a347f4514e90845e5a5ad12fdd8ff579de88acf7e17818d50` |

I inspected the maker's 18 new tests and seven-file compatibility edits. The old refusal text assertions were narrowed with state assertions retained, not deleted to permit a new transition. The maker's reported 59-test and 58-test passing runs overlap on 18 tests, yielding 99 distinct method-level tests, not 117. I did not rerun that matrix or claim those results as my execution; the root's separate finite run is not incorporated here.

## Exact D10 wording classification

| Exact candidate text | Independent classification and behavioral basis |
|---|---|
| “This review cannot be used for this notice refusal. This attempt did not record a notice refusal. Review it again before confirming.” | **Routine factual refusal/recovery wording within the selected D10 boundary.** It reports this request's failed binding/eligibility, accurately limits the no-write claim to this attempt, and directs renewed review through the approved interaction. A previous or competing request may already have recorded an act, so the attempt-local qualification must remain. It changes no recipient, authority, policy, safety instruction or meaning of refusal. It is maker-proposed/reviewer-classified text, not founder-authored exact copy. |
| “This review cannot be used for this approval. This attempt did not record an approval. Review it again before confirming.” | **Routine factual/recovery wording, carried exactly from the identified wording dependency.** The same attempt-local reasoning applies. Reuse does not establish founder authorship. |
| “A notice action review requires its server binding key.” | **Routine factual implementation-limit error.** The helper refuses a missing/invalid byte key before any act. It grants no new key custody or authority; ordinary HTTP uses the existing key source. This is new maker text, not an inherited exact founder sentence. |
| “this attempt did not record an approval” as the new `leaves` fragment in the existing correction-freeze error | **Routine factual precision of the failed attempt's effect.** It avoids claiming a preexisting draft disappeared. The surrounding existing freeze/two-person requirement and its consequential guidance remain their existing reserved policy wording; this classification does not delegate changing them or authorize lifting a freeze. |

The existing visible-reason, session, missing-assessment and rendering refusal strings are reused from their source paths. Moving them into a review response does not make their policy content routine or transfer authorship. The two final notice action labels remain the separately approved exact Q6 labels; no new action-label approval is asserted by this server report.

## Limits retained

The outer action commitment is a transient precondition, **not retained historical proof** of the full five-field actor, raw reason and reviewed refusal/approval envelope. Existing approval-v1 private opening/artifact evidence remains its own narrower mechanism. No durable receipt or reconciliation endpoint was added. Consequently a later client must retain uncertain intent and avoid claiming an unknown result; full-page navigation, cross-process recovery and historical reconstruction of the outer review remain explicit acceptance gaps. They are not waived by this bounded verdict.

No browser, assistive-technology interaction, visual result, full oracle, protected scanner, comprehensive adversarial pass, production data, provider access, deployment or reserved enactment was performed. No current claim of full R6 or platform completion follows. Actual named source files were read/hashed for this review but never edited; all authored files are below this reviewer directory. Vault, protected lanes, parked campaign packages, Git/index/refs/remotes and real secrets were not accessed.

**Bounded verdict for the exact cumulative/own patch and dependency hashes above: SAFE TO LAND**
