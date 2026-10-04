# ACT-1 durable authority — independent plan door

2026-10-04. Independent checker B2; I did not author the plan. Requested GPT-6.1 Sol High; served-model telemetry is unavailable. T2 report-only planning, off runtime, activation and person-effect cliffs. Root owns disposition. This report creates no authority, acceptance receipt or executable permission.

## Verdict

**Coherent lane-S direction; correct the bounded witness contract before its freeze. The plan is not a maker-ready implementation contract.** Useful independent fixture/source preparation can proceed under a separate bounded assignment. B2 is a plausible incumbent behavioral witness at the actual fake callback, conditional on a valid control proving that callback reachable. B1 as written tests a newly selected privilege boundary. Neither has run or earned a red here.

Reviewed whole frozen plan: `investigations/CODEX-ACT1-DURABLE-AUTHORITY-PLAN-2026-10-04.md`, **51160 bytes / SHA256 `7ddf6e2d8f7a452f1b157d8637759cdde2d16c9f36b337630cc3e84ceda5c26d`**. Public source basis independently confirmed: `origin/main=f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. No stale product working file supplied evidence.

## Findings

### D1 — P1: B1's incumbent-law assertion is not established

**Claim:** plan §7.1 line166 presents any own-campus timestamp write without a new authority act as an incumbent behavioral red requiring SQL refusal.

**Evidence:** `0001` defines a nullable timestamp; `0116` grants broad tenant-table UPDATE. `0076_the_rulings_become_rows.sql` records the timestamp's named activation constraints in a column comment, including the campus clock. ACT0 original implementation §2 says changing `synthetic` or filling `activated_at` cannot by itself unlock a real capability. Corrected ACT0 does not equate every timestamp write with a real grant. The proposed ACT1 act tables do not exist on this incumbent. B1's predicate “without an authority act” therefore does not by itself prove a missing incumbent handoff/seat/clock constraint or an unlocked effect.

**Consequence:** a successful historical-field write can be recorded as violation of an invented incumbent SQL rule, while no capability was exercised. This would misstate the independent baseline and count the activation gap twice.

**Finite correction:** label B1 as the selected new-contract application privilege/projection witness. Preserve the own-campus actual-role test and registrar control after cure. If an incumbent activation red is wanted, bind its assertion to a specific existing named constraint and prove that constraint absent; still distinguish projection integrity from B2's dependent effect. Current source predicts permissive DML; only a later native observation can establish its result.

### D2 — P1: B2's no-mutation assertion precedes its proposed check

**Claim:** line167 promises zero callbacks and unchanged queued/claimable work through `run_send`/`_drive_queued`, while §6.2 line144 places the new check at per-delivery entry.

**Evidence:** complete `send.run_send`522–762 calls `claim_for_send` then `proceed_to_wire` before its notice/delivery transaction. `dispatch.claim_for_send`704–735 persists the claim; `proceed_to_wire`738–1034 persists executed/release outcomes. `run_send` then moves the notice and mints delivery rows before `_drive_queued`803–1046. The latter's `_move`164–251 commits queued→sending before `seam.send`. A check placed only there cannot preserve the initial pending outbox/approved notice/no-delivery state.

**Consequence:** a maker implementing the stated final-entry cure can correctly prevent the fake call yet fail the frozen “unchanged work” oracle for mutations the plan itself permitted. Conversely weakening final-entry checks to satisfy a startup assertion would leave revoke/resume races open.

**Finite correction:** select and name B2's exact entry. For the full `run_send` no-authority assertion, add an initial authority preflight before claim/executed/mint, and retain a current authority recheck at every delivery entry and resume/deferred entry. Freeze exact rows/columns and refusal/error expectations; distinguish authority absent before invocation from a revoke occurring after earlier lawful admission. A narrowly pre-minted `_drive_queued` witness may instead assert queued delivery unchanged at that declared boundary, but does not earn full `run_send` no-mutation coverage. The zero-callback assertion remains mandatory.

### D3 — P1 for maker dispatch: the first closed binding and registrar SQL invariants remain incomplete

**Claim:** §§4–5 specify architectural roles and proposed fields, but do not yet freeze one implementable authority contract.

**Evidence:** evidence `source_key`/`source_version` and act “typed scope” have no concrete discriminated types or first producer/consumer binding. Gate owners are to provide accepted contracts later. Candidate persistence is optional. `apply_scoped_act` owns the service checks, while the registrar's exact direct-table grants and enforceable transition/revision/seal constraints are not specified. Composite FKs and uniqueness alone cannot enforce live ratification, exact capability/scope, required members or atomic act/revision/seal coherence if that same registrar can INSERT directly around the service.

**Consequence:** separate implementations can encode incompatible scope/currentness rules; a direct registrar SQL path can bypass checks advertised as authority invariants. Fixture custody does not cure this.

**Finite correction before product maker:** freeze one useful fictional capability/purpose binding from its owning contract, exact source kinds/keys/versions/scope and canonical byte encoding, the required gate members, and exact allowed current-change writers. Decide candidate persistence for that slice. Specify which registrar invariants are enforced for every permitted SQL path and which are explicit trusted-custody obligations; add a direct-DML bypass control for the enforceable invariants. Preserve external human provenance as separately owed rather than fabricate it. This is a compact first-slice contract, not a prerequisite to B2 incumbent fixture preparation or a demand to settle all real-campus gate owners now.

### D4 — P2: two evidence paths are incorrect

Plan §9.2 lines255/260 names `0035_the_constraint_cannot_be_disarmed.sql` and `0076_the_rulings_have_a_row.sql`. The correct pinned public blobs, independently read and hashed here, are:

- `db/migrations/0035_the_ri_hardening_becomes_a_law.sql`: 5623 bytes / `ed6db61ec5572fa2a04772b79223787069b664a7e19a0e334ac8e5b9b3c52fe5`.
- `db/migrations/0076_the_rulings_become_rows.sql`: 5860 bytes / `8a39780569379a003bf6926f994c491ece484bcca5b4e9fba827be3f1d2bf40b`.

Their report hashes match these actual blobs. Correct the locators in an appended correction; otherwise a fresh reader cannot reproduce the cited source command. No permission refusal or source substitution was used here.

## Directions supported and exact acceptance limits

Lane S is justified by missing durable evidence/acts; an M-only filled-settings helper cannot meet the promised persistence and mutation boundary. Existing release, token, policy, seat, timezone and signed-word homes have distinct domains and should be reused. A login, tenant GUC, attribution string or fixture registrar role supplies no founder/campus act. Missing/unknown/currentness failures remain refusals. Revoked history, frozen pins, uncertainty and human fallback are preserved in the proposed direction.

The plan correctly identifies `0116` broad present/future DML/EXECUTE, PUBLIC/default function EXECUTE, actual creator defaults and table-level tenant UPDATE precedence. Present/future objects and actual non-owner roles need later native controls. This static door establishes no installed role, credential custody, SQL outcome or real person consent.

The transaction conflict is real: ARCHITECTURE §7.2 requires explicit transaction-local tenancy; dispatch's current connection contract requires autocommit, IDLE and READ COMMITTED to preserve durable releases/executed outcomes. Owned short transactions are a credible finite reconciliation, requiring changed dispatch contract and existing rollback/isolation witnesses together. Wrapping incumbent `proceed_to_wire` in a caller transaction is invalid. The guard-to-adapter handshake is explicitly unearned; its precise lock/connection ownership, bounded loss behavior and barrier result must be frozen before concurrency/native acceptance. A committed local entry cannot prove remote physical start or recall.

**Ready next, after root disposition of D1/D2:** independently prepare the minimal valid incumbent notice/fake callback fixture and exact B2 assertions, plus the explicitly classified B1 privilege witness. The witness maker must independently qualify exact bootstrap/migration role, compose/hash/channel/tenancy/session dependencies and any transitive source admission before native execution. A source prediction, absent new schema/API, setup/import failure or unreachable callback is not an intended red.

**Not earned:** product implementation/source acceptance, native durability or race results, full consumer coverage, held route/proof/export/worker bindings, production custody, actual campus values/names/consent/words, actual external witnesses, carrier contact or real-use activation. No need to close these external gates before useful bounded fictional preparation. ACT0 policy/admission support remains distinct from ACT1; its previously reported A1 observation and unrun cure remain attributed history, not new evidence from this task.

## Independent reading receipt and limits

All semantic source reads used `git -C C show origin/main:<path>`. Chunks were bounded to at most32KiB. Tool truncation was recovered for required spans. Hashing complete bytes is separately identified and is not a full-document reading claim.

- Whole frozen ACT1 plan, both whole saved ACT1 briefs, and the whole held-reader metadata annex for exclusions only. Independent brief identities:9536/`40f17d237b370fd3984e2c9d00ed1c34435b006a5603617a2de6beb6db11899e`;5382/`feffce870f2509f2a3d5b7ce7b2634eb211e8108234c410b2091b8c4947f1075`.
- Complete public DDL for0001,0002,0005,0006,0035(actual path above),0064,0067,0068,0075,0076(actual path above),0092,0099,0103,0106,0116. Independently measured complete blob hashes match the plan's corresponding hashes at the corrected paths. These DDL reads establish source rules, not their installed database behavior.
- Complete `api/session.py`45653/`ab8445136da275c9b52d4a88192ecf3e5498cc37b89a1481b3138802ce532192`; complete `tenancy.py`. Dispatch complete connection contract154–220, current_epoch244–452, hold455–634, canonical/notice/claim637–735 and proceed738–1034. Send complete module introduction/imports1–155, seal/move156–251, consent254–410, audience413–488, declared wires491–519, run_send522–762, drive803–1046, activate1049–1067 and resume1070–1116. Complete source identities for dispatch/send are respectively62901/`429e8becb42f290dd733fad7e35c7796e843eea0604d2d38f35bc725af96e39c` and100466/`02b3b637afced7202cd0695abfa5a2b95429893c85129cdb56e9324e658a73ec`. Not a full deferred-worker, compose/OIDC dependency or import-closure review; no native reachability claim.
- Constitution Card31–86 and relevant tier/evidence clauses87–156, epistemic/source clauses218–276, privilege/authority clauses292–365(partial E8.13 excluded), capability/credential clauses375–410, complete §16 549–583, Registry spans2106–2141/2219–2258. ARCHITECTURE emergency/shadow/human clauses1353–1469, actuation1635–1695, complete tenant transaction clause1909–1951. Neither large canon file was read whole.
- ACT0 original implementation §§0–4 lines123–247; erratum1 §4 lines130–226 and separately owed ACT1/ceremony513–589; erratum2 source/lock/authority limitations792–911; erratum3 lines1–187 with middle71–136 recovered after truncation. Complete byte identities measured and match the assignment's45025/42822f…,34689/b7746…,45534/547232…,51994/3b0977… pins. No historical claim of the previous checker is adopted as my reading.
- Ordinary Settlement PartIII54–87, PartV118–175; presumed-ruling collective pointer1948–1952; full task-relevant R198–R217 clauses450–513 and model directive onward through518; corresponding offered number/name questions108–117/164–171. Public `START_HERE.md` and Codex adapter read as orientation. No state/session instrument was executed.

Pin output measured in this task:

```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

Only this named ordinary door is created. No held44/held five consumer contents, held worker/verifier sequences, held Reading52 span, private/vault/secret/client/transcript/raw37/raw47/RET-R5/rejected checkpoint were read or hashed. No source/test/instrument/canon/sealed/metadata edit, product import, native runtime, SQL/DB/Docker/socket/provider/paid/person action, Git mutation, gate/CI/PR/merge/deploy occurred. Q39–Q44 holds and Q45's stopped metadata retry remain unchanged. No new founder question or audit resweep is proposed. A local heading-selector miss was an inert parsing error and was corrected by reading the actual headings; it was not a refusal.

**STOP:** root receives these finite findings for disposition. Any subsequent corrected-plan review, witness authoring, source or native work needs its own bounded assignment. The report's final byte identity is returned externally, avoiding self-reference.

## Control clarification for witness freeze

The incumbent B2 reachability control establishes that the otherwise valid incumbent fixture can reach its fake callback. After cure, that same no-authority fixture must refuse; its former reachability is never retained as an expectation to send. The post-cure positive uses a separately ratified and authorized fictional bundle at the exact declared scope. Keep those two controls and their source targets distinct. This clarification changes no earlier finding or acceptance limit.
