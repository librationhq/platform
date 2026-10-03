# ACT-0 — erratum 3: exact policy packaging and landed-evidence admission

## 1. Effect, basis and decision

F is plan maker; a different door and root judge. Requested GPT-6.1 Sol High; independently observed served metadata is unavailable. T3 preparation, off the execution cliff. This is one ordinary investigation note, not source, witness, operative declaration, admission or activation. No execution is armed.

Composition precedence is this erratum, erratum2, erratum1, original, at their explicit replacement points. All original bytes and refusals remain history. Replace erratum2 §§1.1/2.2–2.5 only where packaging, fingerprint domains or evidence admission were incomplete; retain its operational ownership, four-path grammar, declarations, fixture supplement and terminal behavior. Do not take the permanently promotion-refusing or infrastructure-only alternative as complete ACT-0.

The chosen broader road has one policy generator and admission validator, role-specific ordinary JSON receipts and one admission manifest. It encodes the existing ceremony without a new identity service, ratification office or runtime permission framework. The actual operational consumers are (a) the runtime enclosure loader and named terminal selection/commit, consuming policy only, and (b) the offline inventory/admission generator, consuming independently accepted landed evidence to validate the limited inventory claims. Neither evidence presence nor admission state authorizes real use.

### Authenticated records, all semantically read

Paths are relative to P=exchange/session-prepared-2026-09-25 in the established continuation record checkout. Fixed main remains f05c1bc6be77437b03643cf3e9b7aac83a8eb36b.

| Record | Bytes | SHA256 |
|---|---:|---|
| briefs/CODEX-ACT0-ADMISSION-CONTRACT-COMPLETION-2026-10-03.md | 6609 | ef8f7d7a7fdd34ba20bd9023c6ad4f454a507121d275a146137c31ce83345c40 |
| investigations/CODEX-ACT0-PLAN-2026-10-01.md | 45025 | 42822f993c883989caa05170df1df5fade633c7f5a7577d58c766a1bed1cf586 |
| investigations/CODEX-ACT0-PLAN-ERRATUM-1-2026-10-01.md | 34689 | b7746c3041adb0b988db761e5684b6dadc08d46df61f1e0bd271d54bf2cd8ec3 |
| investigations/CODEX-ACT0-PLAN-ERRATUM-2-2026-10-01.md | 45534 | 5472325ed0d12803a82ccb93b4ff0fc82acaa12bd3bfedecc12b21baee30ea4e |
| doors/CODEX-ACT0-PLAN-DOOR-2026-10-01.md | 22865 | effd4e12ff7309df7072281db5dc33dbde4f6624bb17b6b77b742f4b4aaf78b0 |
| doors/CODEX-ACT0-PLAN-RECHECK-2026-10-01.md | 17762 | 81f1d7fc996be3c43bf1d8c420a7c1cee88d9e808f4d18ff50adcb06159181cd |
| doors/CODEX-ACT0-PLAN-RECHECK-2-2026-10-01.md | 19631 | 2a4f9c0d8a862a131b465f04b8377bfafecb32bd47bea65ce780acba69f4d695 |
| investigations/CODEX-ACT0-ERRATUM2-ROOT-CHECK-2026-10-01.md | 1459 | 089df21948155660b58f69db0ca39cc9bccbcce6178459dfe43ed7346d3c7d33 |

The first combined prior-door display was truncated; the missing original-door material, root check and controlling recheck tail were recovered in bounded outputs. Candidates were read completely in separate bounded cuts. These are record reading receipts, not new product-source or behavioral acceptance.

## 2. Closed policy-only payload and non-circular fingerprints

### Canonical byte domains

Define CJSON for these small metadata objects as UTF-8 of json.dumps(object,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False), without BOM or trailing LF. Reject duplicate object keys before decoding. Restrict this contract's primitive values to strings, exact integers, booleans, null and closed objects/arrays; it needs no floats. This metadata encoding is not a claimed replacement for JC-1/RFC8785 record canonicalization. Array order is defined below rather than sorted indiscriminately.

Raw file digests always mean SHA256 of the complete Git blob bytes, without newline normalization. A file-set fingerprint means SHA256(CJSON([{path,sha256},...])) with distinct repo-relative paths sorted by UTF-8 path bytes. Each sha256 is its raw blob digest. Do not use a working file in place of a referenced committed blob.

### Packaged payload

`enclosure_declarations.py` contains only four generated constants: POLICY_JSON, POLICY_SHA256, RUNTIME_SCHEMA_JSON, RUNTIME_SCHEMA_SHA256. The two JSON constants are ASCII Python string literals of the exact CJSON text, encoded with json.dumps(text,ensure_ascii=True). Fixed generated layout: a fixed header, then those four assignment lines in that order, one LF each and final LF. No timestamps, generator host, evidence, declaration-full-file digest, inventory digest or implementation/witness fingerprint appears in it. Generation must not import/evaluate product. The ordinary Python package must actually contain this module; pyproject presence alone earns no packaging proof.

POLICY_JSON decodes to exactly `{schema_version:1,runtime,rows}`. Runtime is exactly `{capability_id:'ride_back.terminal',purposes:['terminal_select','terminal_commit'],predicate:'STORED_SYNTHETIC_TRUE'}`. No other runtime capability or purpose is admitted. Rows are the exact 34-ID policy projection in UTF-8 ID order, each exactly `{id,owner,purposes,source_anchors,consumer_sites,gate_names,authority_refs,next_owned_plan}` from erratum2 §2.5. Owner is a public unit designation, not an authorization principal. ID/purpose vocabularies stay the literal erratum1 lists. Purposes and gate_names are unique and sorted; source anchors/sites use the stable named-site order declared in the independent census oracle; authority_refs use unique public record-path/section pairs sorted by that pair; next_owned_plan names the owed public unit/plan or explicit unbound placeholder, never private content.

Nested anchors/sites have the exact fields in erratum2 §§4.4/5, with strict repo-relative path, public function/binding, admitted form, occurrence, bounded span and lowercase64-hex digests. The implementation schema must spell those existing fields as closed objects; arbitrary extension maps are forbidden. Registered dependency digests include exact assignment, expression and resolved-string domains where applicable. Absence of a required binding cannot be represented by an invented digest. Planned/unverified rows retain their explicitly absent consumer and owed plan; they do not get a guessed source.

Only the four census source paths may supply operative source/consumer anchors. In particular, policy rows cannot include their own generated-module bytes, declaration-file full digest, schema-full-file digest, admission or inventory digest as a source anchor. This eliminates a generated payload hashing itself. Non-census authority/owed-plan references are documentary public pointers; the generator never recursively opens their underlying private or held source.

RUNTIME_SCHEMA_JSON is the closed schema for exactly that POLICY object, including fixed terminal runtime values and the policy-row nested grammar; no admission, state or receipt fields. Its bytes are produced from the dedicated runtime-policy schema object in ACTIVATION_DECLARATION_SCHEMA.json, not from the full declaration file or entire mixed schema. Runtime validates both JSON/hash pairs and the closed fixed runtime subset. It reads no state/evidence/admission/inventory field and imports no generator or Git resolver. All completion state, evidence_refs, acceptance result, generated timestamps and full-file bookkeeping hashes are forbidden runtime keys. The trusted stored synthetic predicate and purpose-specific transaction requirement remain in enclosure.py; no metadata field supplies another predicate.

### Exact fingerprint inventory

- POLICY fingerprint: SHA256(CJSON(the POLICY object above)); this includes all 34 projected rows and the fixed runtime subset. Any projected policy change invalidates old evidence.
- RUNTIME_SCHEMA fingerprint: SHA256(CJSON(the dedicated closed runtime-policy schema)); generated module embeds this and POLICY fingerprints only.
- SCHEMA fingerprint: raw file-set fingerprint of ACTIVATION_DECLARATION_SCHEMA.json plus new ACTIVATION_RECEIPT_SCHEMA.json. It covers their complete bytes, including declaration/receipt/admission grammars. Both files are operative instrument source.
- IMPLEMENTATION fingerprint: raw file-set fingerprint of exactly packages/spine/enclosure.py, packages/spine/enclosure_declarations.py, packages/spine/ride_back.py, packages/spine/worker.py and tools/activation_inventory.py. Source full hashes for handoff and the four-path census/context closure are additionally retained as declared subject inputs. Changed handoff bytes invalidate the source/census binding even though ACT-0 does not own its edit.
- WITNESS fingerprint: raw file-set fingerprint of exactly the two new activation test modules. Each actually invoked unchanged incumbent/support/bound source is also pinned in the run source manifest; a changed required dependency makes that run evidence stale. Do not call these two files the entire imported/runtime closure.
- DECLARATION, ADMISSIONS, INVENTORY and generated-sheet-block fingerprints: complete corresponding raw bytes for custody/deterministic regeneration. They are bookkeeping fingerprints, not embedded implementation or runtime policy fingerprints.
- Receipt/manifest digests: exact committed complete file bytes; no body contains its own digest, own storage commit or later admission-result fingerprint.

Each receipt retains the ordered path/digest arrays as well as the aggregates. Equality compares actual arrays and recomputes aggregates; a supplied aggregate alone is insufficient. A fingerprint proves bytes and scope, not behavior or identity.

### Stage-two allowed delta

Bookkeeping-only promotion may change only:

1. ACTIVATION_DECLARATIONS.json: `state` and `evidence_refs` for common_enclosure and ride_back.terminal; no other field or row. Allowed new states are infrastructure and shared_enforced respectively.
2. ACTIVATION_ADMISSIONS.json: the closed manifest/reference values below.
3. ACTIVATION_INVENTORY.json: deterministic state/admission results and bookkeeping fingerprints, preserving every policy/census row.
4. The exact generated inventory block in ACTIVATION_SHEET.md: corresponding deterministic state/evidence/fingerprint text; surrounding bytes unchanged.

No packaged module, runtime or receipt schema, implementation, policy projection, behavior witness, source dependency, refusal sentence, provider setting or consumer byte may change. New checker evidence authored for this stage goes only in the finite evidence directory and is not itself a runtime input. Root's reviewed prose and required ordinary generated map/ledger records remain separate hunk ownership; they cannot masquerade as one of the four operative changes or alter policy. A policy/schema/behavior change requires a newly accepted stage-one target, not a bookkeeping exemption.

## 3. Exact reference resolution and common receipt types

All schemas are version 1 and closed at every object. The following notation defines fields and types; an implementation may encode these schemas in JSON Schema but may not add optional free-form properties.

`Ref = {commit,path,sha256}`: lowercase40-hex exact commit, repo-relative path, lowercase64-hex complete blob digest. Each edge names the expected receipt role separately through its enclosing field; no caller-defined kind relabels a body. Paths must be in the exact ACT-0 public evidence prefix `evidence/doors/act-0/` or its named `evidence/makers/act-0/` native artifact prefix. A target source fingerprint instead names only its exact source allowlist. Reject absolute/escaping paths, symlinks/submodules, mutable branches, missing Git objects, wrong digest, private/held paths and unsupported modes. Require regular blob100644 or100755 only as applicable. Object lookup is local read-only with lazy fetch and all transport protocols disabled; unavailable objects make admission incomplete, never a network retry or filesystem substitution.

`Target = {unit,product_commit,landed_commit,policy_sha256,runtime_schema_sha256,schema_files,implementation_files,witness_files,census_files,schema_sha256,implementation_sha256,witness_sha256}`. Unit is ACT0-I-T. `product_commit` is exact frozen behavior candidate T; `landed_commit` is exact main integration M or null in pre-landing leaf receipts. Arrays use the file-set grammar above and exact membership. Census_files is the four-path source subject. Leaf receipts created before landing bind T with landed_commit=null; later acceptance/landing receipts bind M and reference those exact T leaves by an explicit same-operatives check. They do not rewrite leaf bytes to pretend M was known earlier.

`Scope` is ACT0-I, ACT0-T, ACT0-I-T or ACT0-ADMISSION. Only claims INFRA_IMPLEMENTED, TERMINAL_FICTIONAL_ENFORCED and ADMISSION_VALIDATED are admitted. I admits only the first, T only the second, I-T both, ADMISSION only the third. Terminal purposes must be exactly the two fixed purposes; infrastructure purpose is inventory. No real-campus, provider, ACT-1, WS-1, universal, floor or examination claim is admitted. Residual_limitations is the fixed ordered list ACT1_OWED, WS1_OWED, OTHER_INTEGRATIONS_OWED, REAL_USE_UNAUTHORIZED, BOUNDED_CENSUS_ONLY; additional actual failures remain explicit evidence facts, not dropped limitations.

`Participant` is a nonempty public ceremony/task label already used by the actual record, with its pinned public authorship reference. It is neither a new permanent person identifier nor proof of legal identity. Do not put private names/contacts here. Every positive review receipt states actual authorship, product/witness maker labels and built_nothing=true. Exact string distinctness is only a machine consistency check. Human provenance judgment below must confirm actual independence, including aliases or one person using two labels.

Common receipt keys are exactly `{schema_version,role,decision,target,scope,claims,residual_limitations,author,product_maker,witness_maker}` plus the exact role fields in §4. Decision is ACCEPTED, REFUSED, INCOMPLETE or UNKNOWN. Only ACCEPTED may be consumed positively. REFUSED preserves a concrete rejection, INCOMPLETE records absent required evidence, UNKNOWN records an unestablished outcome; none is promoted through an alias, filename, exit0 or nonempty reference. Required positive fields may be null only on a non-ACCEPTED receipt, which is always inadmissible for positive admission. No body references itself or supplies its own file SHA/storage commit. Native artifact references may point to ordinary public committed captures only when actually lawful; no prior held raw37 or rejected receipt is released by this grammar.

## 4. Role-specific receipts and finite topology

These are distinct schemas with fixed roles, not one recursively permissive receipt. References must resolve to the stated schema and role.

### RUN leaf

Additional keys: `{run_kind,phase,subject_commit,mutation_ref,source_manifest_ref,invocation_ref,result_ref,stdout_ref,stderr_ref,started_at,ended_at,native_exit,case_results,cleanup_ref}`.

Run_kind is BEHAVIOR, REGRESSION, ORACLE, CI, REAL_CLOCK or CLONE. Phase is FIRST_RED, GREEN, SABOTAGE or RESTORED. Normal/RESTORED subject is T (or M for post-landing qualification) with mutation_ref=null; FIRST_RED names the actual incumbent baseline; SABOTAGE names T plus the exact committed mutation patch/artifact and mutated source manifest. Baseline or sabotage fingerprints need not equal pristine T, but their relationship is fixed and independently checked. CI/ORACLE/REAL_CLOCK/CLONE positive acceptance requires GREEN or RESTORED on pristine identical operative bytes, native_exit0 and complete required results. No setup/import/timeout/cleanup failure is an intended red.

Case_results is an ordered unique array of exact `{case_id,outcome,observation_ref}`. Outcome is PASS, INTENDED_ASSERTION_FAILURE, SETUP_FAILURE, TIMEOUT, ERROR or NOT_RUN. Actual first red and sabotage positives mean the stipulated semantic assertion fails; they do not mean native exit0. Their receipt decision ACCEPTED means the author recorded the intended observation, not independent product acceptance. Result/capture/source/cleanup are mandatory actual artifact refs. Timestamps are actual UTC RFC3339 observations, not substituted production clocks. A CI run additionally uses case IDs CI-SHARD-1 through CI-SHARD-6 and CI-COMPLETE, every required job complete/successful with the actual workflow/run target bound in its result artifact. Missing or pending jobs are INCOMPLETE. A real-clock or clone receipt names its actual apparatus/target and observations in the result/source records, not a simulated-clock label.

### SABOTAGE leaf

Additional keys: `{hunks,cases,pristine_run_refs,mutation_run_refs,restored_run_refs}`. Each hunk is exactly `{path,hunk_sha256,case_ids,essential_reach}`; essential_reach is the exact independently enumerated E* IDs or literal NONE. Each case exactly `{case_id,hunk_sha256,mutation_ref,expected_assertion,actual_run_ref,restored_run_ref,effective}`. effective must be true for accepted rows and proved by the actual stipulated assertion/negative effect. Every owned behavioral and instrument hunk has at least its real control reach. NONE excuses no instrument test. No202/171 headline count substitutes for complete actual identity/reach or the recorded limitation. Mutation runs are RUN/SABOTAGE, restored runs RUN/RESTORED; all share the exact pristine target and unchanged witness bytes. Every mutation is restored; native setup failures earn no effectiveness.

### ORDINARY leaf

Additional keys: `{built_nothing,run_refs,sabotage_ref,requirements,source_review_ref}`. Requirements is exactly `{e1_e4,c1_c4,regressions,proof,tenant_context,suite_integrity,cleanup,packaging,shard_measurement,essential_reach}`, each ACCEPTED/REFUSED/INCOMPLETE/UNKNOWN. An ACCEPTED ordinary result requires all ACCEPTED, every exact applicable run and effective sabotage, genuine intended incumbent reds, restored/pristine greens and truthful source/packaging judgment. Source_review_ref is the actual independent review, not its own receipt. Run_refs excludes later CI/landing results; those are bound by landing receipts. This role cannot certify itself as bypass or landing.

### BYPASS leaf

Additional keys: `{built_nothing,ordinary_ref,control_case_ids,control_run_refs,sabotage_ref,register_ref,joint_revert_ref}`. It binds the actual ordinary result and all primitive/schema/payload/census/generator/admission predicates under64, with actual accepted register/joint-revert evidence. The independent control oracle is not the product declaration/schema output. New receipt predicates receive their own actual mutations and ordinary/bypass review. No generic SAFE source report substitutes for these actual controls.

### LANDING leaf — two independently authored bodies

Additional keys: `{built_nothing,checker,ordinary_ref,bypass_ref,oracle_ref,ci_ref,real_clock_ref,clone_ref,landing_ref,same_operatives_ref}`. Checker equals actual author. Each qualification ref resolves to the appropriate RUN kind with ACCEPTED complete positive evidence; landing_ref resolves to the actual public landing record and M, including its basis. same_operatives_ref is a closed public comparison artifact containing exact T/M source/policy/schema/witness arrays and equality results; every operative array must match. It never treats a policy/implementation difference as metadata-only.

A landing receipt is authored **after** actual required CI, clock/clone observations and product landing M. It may be stored in a later evidence commit E; it cannot be inserted into M with a self-dependent M commit ID. Product's prior pre-merge built-nothing signatures still precede landing in the actual ceremony; the post-landing receipt reports/links them and actual outcomes rather than inventing a retrospective pre-merge signature. Both landing bodies are required and must have distinct actual built-nothing checkers who authored no relevant product or witness. A receipt saying a future check will pass is INCOMPLETE.

### PROVENANCE leaf

Additional keys: `{built_nothing,landing_refs,judgment_record_ref,checked_participants,judgment}`. Exactly two landing refs. Judgment is CONFIRMED, REFUSED, INCOMPLETE or UNKNOWN; only CONFIRMED with decision ACCEPTED is positive. Checked_participants is exactly `{product_maker,witness_maker,ordinary_checker,bypass_checker,landing_checkers}`, all from the real pinned records. Landing_checkers is an array of exactly two distinct entries.

A different checker writes this machine receipt after the existing accountable human provenance judgment. Root may author the ordinary human judgment record it points to, but does not author the receipt, declarations, schema, admission manifest or validator it judges. judgment_record_ref is an opaque pinned public judgment record; the parser verifies bytes/reference, not a guessed semantic approval from arbitrary Markdown. The human ceremony confirms actual authorship, independence, target/scope/requirements and two real built-nothing reviewers. Machine label inequality, matching hashes and a CONFIRMED field alone do not prove these human facts. Externally accepted provenance remains a dispatch/landing prerequisite, not a newly minted credential system.

### ADMISSION manifest — sole root

ACTIVATION_ADMISSIONS.json is exactly `{schema_version:1,role:'ADMISSION_MANIFEST',decision,target,main_anchor,requested_states,run_refs,sabotage_ref,ordinary_ref,bypass_ref,landing_refs,provenance_ref}`. It has no author/success hash/self-reference. Main_anchor is exact trusted public main cut B from the actual separately verified landing custody, not an arbitrary branch supplied inside a receipt. Requested_states is exactly `{common_enclosure:'infrastructure','ride_back.terminal':'shared_enforced'}` for positive joint admission. Other requested promotions refuse. All original34 rows remain; this root admits only those two limited claims.

Graph ranks are finite: 0 ordinary raw/source/judgment/landing artifacts; 1 RUN; 2 SABOTAGE (RUN refs); 3 ORDINARY (RUN/SABOTAGE); 4 BYPASS (ORDINARY/RUN/SABOTAGE); 5 each LANDING (ORDINARY/BYPASS/qualification RUNs/artifacts); 6 PROVENANCE (two LANDINGs plus judgment artifact); 7 ADMISSION manifest. No edge points upward or sideways to another same-role receipt, except multiple independent leaves at a lower rank. Raw artifacts are terminal blobs, never parsed recursively for new receipt refs. This is a fixed traversal with a visited exact(commit,path,sha256) set and cycle rejection, not arbitrary recursive evidence discovery.

## 5. Every edge, trusted main and later assembly

For each Ref: read exactly commit:path, verify complete raw SHA, mode/path/schema/expected role; then validate the target and the edge's precise relationship. Source manifests pin actual invocation inputs. Mutation/pristine/restored relationships are checked as §4 specifies. Ordinary refs require complete eligible run/sabotage set, bypass requires that exact ordinary target, landing requires that exact ordinary+bypass and completed oracle/CI/clock/clone, provenance requires precisely the two matching landing records. Root references must denote these exact bodies, not alternate bodies under familiar filenames.

The admission base B must be authenticated as the trusted public main cut by the existing root/landing custody ceremony. Every consumed receipt/artifact commit is an ancestor of or equal to B, and M is an ancestor of those post-landing evidence commits. T must resolve as the exact publicly retained candidate object, and its actual code/policy/schema/witness arrays equal M. A preserving merge can prove T ancestry directly; a squash/rebase requires the same full equality plus actual public candidate-to-landing record, not an ancestry fiction. If a clean public clone cannot resolve T or any required evidence object, admission is INCOMPLETE until lawful public preservation supplies it; no network fetch, reconstruction or hash-only substitution is performed by the validator. A receipt storage commit need not equal its reviewed subject commit; confusing them refuses.

At stage two, compare the actual candidate operative bytes to M and to all accepted fingerprints. Recompute policy projection, generated module/schema bytes, census context and witness/dependency hashes; require identity. Admission can then validate the historical landed I/T evidence. Its own candidate status is not a claim that stage two has landed. Stage-two ordinary/bypass/two-checker/fullgate/CI/clone/clock obligations are fulfilled and recorded after their real events outside this manifest; the manifest never references its own future CI, landing or result. If stage-two code/schema/witnesses change, abandon bookkeeping classification and require a new complete behavioral target/ceremony.

The generator returns a closed result `{schema_version:1,decision,admitted_states,errors}` where decision ACCEPTED means this specific input bundle passed the contract under already independently accepted provenance, admitted_states is the exact two-state object, and errors is empty. On REFUSED/INCOMPLETE/UNKNOWN, admitted_states is empty and errors is an ordered list of fixed codes plus public field/path identifiers only. No native diagnostics, contact data or source words. It generates inventory labels only. It does not create acceptance receipts, verify human identity, set synthetic/activated_at, grant runtime purpose or silently alter declarations. Offline producer and runtime consumer are distinct.

## 6. Ownership, stage order and bounded case membership

Product/instrument maker (non-root) owns the existing erratum2 implementation/declaration/schema/payload paths and the new exact `exchange/ACTIVATION_RECEIPT_SCHEMA.json`. Admission grammar lives in the existing tools/activation_inventory.py; no second framework is allotted. Witness maker owns the two existing new activation test modules only. Native run owner preserves actual captures, while independent ordinary/bypass/checkers author their own receipts under finite `evidence/doors/act-0/` role subdirectories; product maker never authors their acceptance. Root records reviewed ordinary prose, serialized ledger/IDs/map/canon/words and human decisions, not operative input/hunks. Each actual filename/participant is frozen at a later dispatch, with no identity or result fabricated in this plan.

1. Independent whole-plan door accepts this composed contract.
2. Witness maker authors meaningful incumbent E1–E4 reds and independent literal inventory/receipt controls. Product maker then builds exact infrastructure+terminal hunks and instrument schemas.
3. Actual ordinary/bypass review runs the candidate, unchanged C1–C4, regressions and per-hunk mutations; capture/discovery/cleanup/packaging/partition proofs are actual requirements. Two built-nothing pre-landing reviewers sign; full prescribed gate/CI/clock/clone ceremony and actual product landing M follow. States remain unearned until actual evidence exists.
4. Actual native results and different checkers' post-landing receipts are preserved through the ordinary public evidence landing at E. Human provenance judgment and its independent machine receipt are included. No record is claimed landed merely because locally saved.
5. Separate operative maker consumes only this fixed accepted main evidence cut B, updates the four stage-two bookkeeping locations and regenerates deterministically. Different actual ordinary/bypass and two built-nothing reviewers check stage two; full required landing ceremony still applies. Root records completed claims only after actual stage-two outcome.

The exact added contract cases are these IDs; witnesses pin them literally, not by importing product lists:

- FP01 bookkeeping-only state/reference changes regenerate byte-identical POLICY_JSON, packaged module, runtime schema, implementation and witnesses; only the four admitted outputs differ.
- FP02 policy-row/purpose/gate/authority/source change makes old acceptance stale. FP03 schema change stale. FP04 consumer/implementation change stale. FP05 witness/dependency change stale. FP06 excluded bookkeeping attempts to change runtime capability/purpose/predicate refuse. FP07 full declaration/evidence/file hash accidentally embedded in payload refuses; no self-hash.
- RC01 complete genuine already-landed same-target bundle admits only the two limited states. Its fixture must be a lawful synthetic committed evidence graph testing the parser; it is expressly not production acceptance or a fabricated actual behavioral red.
- RC02 each REFUSED/INCOMPLETE/UNKNOWN role, including non-CONFIRMED provenance, refuses positive admission.
- RC03 role substitution (run as ordinary, ordinary as bypass, bypass as landing) refuses. RC04 self/back/same-rank cycle refuses. RC05 mixed product/witness/policy/capability/purpose/scope target refuses. RC06 branch/working-file/symlink/missing-object/digest substitution refuses.
- RC07 incomplete CI job/shard, failed native run, missing oracle/clone/real-clock/capture or unresolved cleanup refuses. RC08 duplicate checker or product/witness checker overlap refuses; separate human control catches alias identities beyond string comparison. RC09 stale fingerprint/changed operative bytes refuses. RC10 unsupported real/universal/ACT1/WS1/floor/provider claim refuses.
- RC11 missing E1–E4/C1–C4/effective hunk sabotage refuses. RC12 source-only/local-pass/self-authored-status promotion refuses. RC13 receipt storage/subject commit confusion or non-main/non-ancestor evidence cut refuses. RC14 guessed later CI/landing/self-result dependency refuses. RC15 same-bytes true post-landing/pinned public clone succeeds, whereas unavailable candidate/evidence object stays INCOMPLETE. RC16 declared ACCEPTED without independently confirmed human provenance is unusable even if structural parsing succeeds.

Each negative changes one predicate in a temporary fictional source/evidence fixture, records its actual assertion, restores it and proves restoration. Parser tests earn instrument reach; none is substituted for E1/E2 actual card-state reds, E3 actual second-connection lock wait, E4 incumbent context refusal or C1–C4 proof/newest-No/open-window/protect observations. No new TestCase inheritance, fixture edits, skip/hook, blind import-red or frozen-model change is introduced.

## 7. Retained terminal and source boundaries; corrected digest

Retain exactly ride_back.terminal and terminal_select/terminal_commit; trusted tenant context/stored synthetic=True; selection refuses candidates off-fictional while context/DB/declaration errors remain errors. The close_unverified helper owns the real outer transaction: tenant FOR SHARE, then incumbent card FOR NO KEY UPDATE, then its existing guarded effect/checkpoint/staged seal, then outer commit. Flip-first refuses; lock-first admits the fictional close before flip commits. Preserve all domain/proof/ask/protect/overlay predicates and no repository-wide deadlock claim. No evidence admission changes this predicate or real activation authority.

Keep the 34 exact IDs/purpose vocabulary from erratum1 §7 and their qualified classifications from erratum2 §3. Keep the exact four paths, direct-local and qualified binding/shadow/alias refusal grammar, SQL Constant/registered Name/Add closure and protected handoff tuple/loop. No whole-repository census or new consumer search.

Supersede only the truncated operative `_LIVE_TOKEN` assignment text in erratum2:462. Complete assignment-domain SHA256 is **2fd734d39b669d4c4c38deb80201476528b2f45e5e8aa6b00535e5c062a8b318**. Assignment domain is UTF-8 of ast.get_source_segment(source,assignment_node), without invented LF. Expression SHA256 remains be3966a8fd4658ccdae42b12b2d697a7c1657ec26a1eaa53f405b3fe8305db3b. Resolved string SHA256 remains 3d7ff3f6598645584287a26492ec47586aebc4de1c82a801d081dffdd806dff5. These three domains are distinct; strict64-hex validation rejects the historical truncated value. This is adopted from the authenticated root reproduction and independent recheck, not a new product read by this maker.

The nine original public-source identities recorded in erratum2 §8 remain source-receipt basis: handoff892399c1790a16d1317fd83559142498e7677e32ee0fe6080e825907f2b9c27f; ride_back b4923fd81b8aa189e526369729a9ec555738e96aaded3c61224bff9691cb7980; worker8402f79f3c37fbe1f4123717f9700fdabded45e60ce74220da62321376190d3d; route/apply0bfd1c908fae178e3af9e1a977634e22ffd0cccd02e83b8fb3cbf3858480eb3f; test_verification8a5ef01007462f671b14d8681a34c14fb6b2e3905427dcf3fbaff22c93fdb532; test_living_loop2ad86c75ef65a5f532ffae6f2048d94db50995065f0487724a2ab7e0c541c8d6; stranger_capture d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14; local_tsa cbcedbba1bcb196a74acf5358ecf7bc3f34a17cdb1011fad6aaa3186db01b457; migration0075 a21b2485bc4e3350290d2d155e282ef817a1ab1e95c72e218b1e2c91470d230a. Exact public paths/complete callable anchors are those in erratum2, not fresh source access here. Modified future candidate bytes must be separately pinned.

## 8. Cure mapping, current law and remaining proof

| Controlling refusal | Composed cure |
|---|---|
| Mutable bookkeeping may change packaged operative bytes | §2 policy-only module, exact domains, self-reference exclusion and four-location stage-two boundary; FP01–FP07 |
| Receipt fields lack schema/decision/roles/topology/target/trust ceremony | §§3–5 closed distinct roles, every edge, finite DAG and trusted landed evidence; RC01–RC16 |
| Truncated assignment digest | §7 exact complete assignment digest; expression/resolved domains preserved |

No essential new code fact is required to complete these contracts; no new product-source seam was opened. Implementation must still demonstrate the exact role validators, byte-invariance, real terminal behavior and public-clone availability. Human authorship/independence remains genuinely judged; machine parsing cannot settle it. If a future actual landing cannot preserve/resolve its necessary evidence objects, it is an incomplete admission, not permission to weaken resolution.

Retain proposed1200/30-second module limits as unmeasured test admission proposals, unchanged sealed1800, _room75, lock/barrier10, race joins30 and verifier600. Actual candidate/shard partition and every shifted shard still require measurement; one-based proposed indices2/3 and shards1/2 are not measured placement. Capture.check_story's five checked stories do not silently admit a new ACT story: no spoofing, bypass or bound-helper edit. Ordinary no-active-context behavior, actual stranger-clone and any new capture scope remain distinct. E* count/name mismatch retains its limitation; per-hunk actual identities or NONE must be recorded. No real-clock, packaging, proof, capture, oracle, CI, clone, duration or runtime credit follows from this plan.

Current-status correction: the old pending Q21/Q23–Q32 and cost-gated audit/Q22 language is historical. The supplied current charge records those policy answers, audit PR271 closure, cost R232 parked and Q22 retirement. Exact whole R233 was freshly read at exchange/RULINGS_2026-09-30.md:972–1003; whole-file identity at this read190091/b708095c4fe0670c4556560246f85c9536dfed9644454461205bb5d1d3d79524. It withdraws founder spending ceilings without granting paid runs, accounts, real use or lifted safety/privacy/governance holds. No obsolete dollar number becomes architecture/quality/admission criterion. R191's combined1200 timestamp operations/day/campus is separately retained historical operational/real-switch law with required code and actual fee/quota/command qualifications; this note neither treats it as a spending ceiling nor changes that operation rule. No current fee or price is asserted.

R231/R235–R238 releases are answered, with only their exact scopes. Q39–Q43, held44 readers, raw37 archive, rejected receipt/checkpoint, stopped R5 write and all private/vault/transcript/client-state/provider/paid/real/sealed boundaries survive. ACT-1, WS-1 and other integrations, real names/resources/values/seats/words, two-person coverage, genuine floor/publication, hidden twin, provider/irreversible acts stay separately owed. No retired pending question is reopened and no new founder question is manufactured.

Only this new ordinary erratum is written. No source/witness/declaration/admission/status/canon/sealed edit, import/test/SQL/Docker/network/provider/paid execution, Git/worktree or held action occurred. No guard refusal occurred. The broader contract is now concrete for independent review; it is not self-accepted, implemented, activated or complete. Next action is the different whole composed-plan door and root byte review, then a separately armed witness/product ceremony with exact actual participant/file ownership. STOP here.
