# RET1/U4 first-install driver failure — finite source investigation

## Disposition

**The actual preinstall child failed at LOAD/RET1_PREINSTALL_DRIVER. The strongest source-supported cause is missing distribution-metadata visibility in the closed loader. Actual version/implementation operands were not retained, so that cause is an inference, not a measured operand or native PASS.**

The faithful cure is to expose only the two already authenticated, retained distribution metadata inputs through the private loading/discovery road and retain benign actual guard operands before testing them. Preserve expected psycopg3.3.4/binary. Do not overwrite package version globals, weaken the guard, use ambient metadata as authority, reinstall dependencies or rerun128 baseline migrations merely to diagnose this check.

D is investigator/checker; F remains source maker. T2, off the runtime cliff. Complete root charge: briefs/CODEX-RET1-U4-FIRST-INSTALL-DRIVER-FAILURE-INVESTIGATION-2026-10-03.md4531/SHA256 `1a8ee6babe22d7eed76e4ebb0104f875427b6ff7ee97c8f9d1c97c5f2eeaf325`. Requested GPT-6.1 Sol High; no served-model telemetry. D does not accept D's SQL product here.

## 1. Actual narrow evidence

The only run lane read was the charge's exact full-install output home; no other temporary/client-state lane was inspected. These are actual read/hash identities:

| Output-relative artifact | Bytes | SHA256 |
| --- | ---: | --- |
| 145.intent.json | 1471 | 4f1ac981feb669219f4b12803eed9f993f6994f4619e463e1249ef0f4bc72cdc |
| 145.result.json | 1747 | e298510cf23caf42c5b1a6abe4c2b013b451672957f479c6c5081c29e0d7abc0 |
| 145.stdout | 265 | 7cce2053988db74c2983984a7e1a686884663969814ae41269af29a5cd088bbd |
| 145.stderr | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| PREINSTALL-REQUEST.json | 3685 | 13b1e2aca85167a2752ae0562a1f0d4f8a75b0d0eb9b981ebd96104a5218170a |
| preinstall/RECEIPT.json | 4534 | 7788a5fe0a4219c3dc5722cb7a089bd7454d6cc07061fa2fa0be67ab93af6a82 |

The intent is a before-execution record; its NOT_STARTED/null fields are not the terminal outcome. The actual result is sequence145/PYTHON_PREINSTALL, EXITED/1, complete saved streams, no capture failures, no timeout, duration2.4709980410989374s. Start12:34:21.729328UTC/end12:34:24.201377UTC. Its stdin size/hash equals the actual PREINSTALL-REQUEST bytes.

Actual argv uses `/opt/homebrew/bin/python3 -I -S -B` and the fixed runner-buffer bootstrap. The recorded environment supplies PATH=/usr/bin:/bin, LANG=C, LC_ALL=C, PSYCOPG_IMPL=binary. These supplied values are not a dump of every actual child environment key. The prior macOS optional-platform-key qualification remains separate.

Stdout reports PREINSTALL_FAILED, null case_allocation_ref and the exact receipt hash above. The actual receipt contains one failure: typeSeedFailure, phaseLOAD, codeRET1_PREINSTALL_DRIVER. Its status is PREINSTALL_FAILED, partial_stateNOT_OBSERVED and case_allocation_refnull. It contains no driver operand record, native owner, native birth inventory or successful allocation. Empty stderr does not make that failure ambiguous or successful.

Root separately supplied the complete-run indexing result: all128 ordered baseline migrations nativeEXITED/0, then this seed child exited1; B owns the independent complete native-result check. D has not independently read all128 raw streams or the complete outer/native inventory in this diagnosis. This report does not promote those index facts to a full-install verdict. The source branch described below supports no CONNECT/allocation/birth/R2 success after the observed guard failure.

## 2. Exact source and mechanism

The complete runner was read: source/ret1-u4-fixture-2026-10-03/legacy_seed_runner.py19548/SHA256 `f661bed74a27bc95b9a4c66f5da1dcd3450daeed7e1ea279ecaac5d545b3a9a0`. Its already admitted BACKEND-MANIFEST-R3.json25176/SHA256 `706d9c48e1397164d03efc74fc52eb09e0ab42539d25758710fb031e008d91c3` binds the closed105-file driver set and two metadata suppliers. I read only the concrete version/init/pq suppliers from that named set; no site-packages traversal or import occurred.

Supplier paths below are relative to the manifest's exact public installed-driver root:

| Supplier | Bytes | SHA256 |
| --- | ---: | --- |
| psycopg/__init__.py | 3423 | 5f1607a193cb63e60a0c5687209d2bd0e3029760b9559e9968f31d6b5d82c778 |
| psycopg/version.py | 232 | 24b5a8a6b22c0b91d5725ca19fb2f355f56936d65853e5282d0c0018c1019587 |
| psycopg/pq/__init__.py | 3976 | 6d3f05b1b5a02896fb0a4fb690c8ae810928f459c355d70426ec1be7448f50e5 |
| psycopg/_cmodule.py | 872 | d7bb5516799ff9ace28653ae3b4ff51dd3c3b578d435fedbf56a27cda7b40011 |
| psycopg_binary/__init__.py | 402 | e64c70f50767f2e6c88b88a4f769b164eb23af950ed2fc2ae53e52d018425868 |
| psycopg_binary/version.py | 246 | 01c85c2d67e86b2f74da6acfde3d50cb79d0d85e503b3348bfc632d0d77016b7 |
| psycopg-3.3.4.dist-info/METADATA | 4313 | daef30765d48b6c646bffb62457da8e1e969f0ff3bacf563c14da60f185c253d |
| psycopg_binary-3.3.4.dist-info/METADATA | 2658 | aa15ed5714933c326b24ccf796938f174968e2cb1d35d59656adee697657d437 |

The two authenticated METADATA headers declare Namepsycopg/psycopg-binary and Version3.3.4. Both actual version modules call importlib.metadata.version for their respective distribution name, and assign0.0.0.0 only when PackageNotFoundError occurs. Psycopg's public __version__ comes from its version module; the binary package similarly imports its own version module. The _cmodule binding uses the actual selected pq implementation and binary package version when binary is selected.

Runner FrozenLoader65–70 executes authenticated Python buffers. ClosedFinder72–83 implements module find_spec for the closed Python/native bindings, but has no distribution-discovery interface. prepare_loader94–138 verifies all105 driver buffers, then verifies both exact metadata inputs at120–125. Those metadata bytes are held only in the local raw variable and discarded from the returned loader state. The native projection stores only .so/.dylib inputs; Python code is supplied by FrozenLoader. No distribution metadata projection or distribution finder is established, and the installed site is not added to metadata discovery by this function. A logical __file__ spelling inside the source package is not itself an authenticated metadata supplier.

main201–203 imports psycopg and TransactionStatus before the single OR guard. Only after the guard does204 retain version/implementation/interpreter facts;205–206 load the seed/allocator,207 select CONNECT, and208 onward connect. Thus the actual retained SeedFailure/LOAD/RET1_PREINSTALL_DRIVER establishes that import returned and the guard refused. It does not establish which side of the OR differed. The driver fact assignment was not reached. This is a genuine entry/setup failure, not an intended product red.

PSYCOPG_IMPL=binary asks pq's actual import_from_libpq for only that implementation; its source raises if the requested import fails. This makes a successful alternative-fallback road unsupported by the recorded requested environment/source. It still does not measure the native module's actual __impl__ value, ABI or dynamic-library behavior. No native extension was imported or analyzed as runtime evidence in this source diagnosis.

### Inference, alternatives and limits

Missing private distribution discovery is a concrete loader omission and strongly explains a fallback version causing this refusal. Authenticating METADATA is insufficient when the actual version function cannot obtain those authenticated bytes through its lookup. This is not evidence that the installed pinned releases themselves are the wrong version.

The actual operands remain unobserved. A real implementation/version mismatch cannot be excluded by replacing those missing observations with the expected manifest fields. No claim is made that the old child actually returned0.0.0.0, that __impl__ was binary, that native library compatibility passed, or that completing discovery alone is a measured repair. Further broad metadata/source research is unnecessary for this finite diagnosis.

## 3. Minimum faithful source/observability correction

F should retain the two metadata buffers before driver execution alongside the already retained source/native buffers, validate their fixed distribution names/version against their digest bindings, and expose them through the closed private metadata-discovery road used by the two actual version functions. It may use a narrowly closed finder-backed distribution representation serving those exact retained METADATA bytes; it must not add the whole mutable installed site to sys.path, discover arbitrary distributions, borrow ambient sys.modules, reopen metadata after authentication, weaken the closure, or patch __version__ globals to the expected value. New metadata plumbing must be independently source-reviewed and precisely manifest-bound.

Move benign actual driver observations before the guard: actual psycopg.__version__, psycopg_binary.__version__ when loaded, pq.__impl__, actual distribution lookup versions/bindings, and the already selected interpreter/flags. Preserve exact3.3.4 for the two matched distributions and binary implementation. On refusal, retain a closed sanitized operand record with fixed mismatch classification; do not log arbitrary exception text, arbitrary object repr, module dictionaries, environment/client state or credential-bearing connection strings. A missing operand stays explicitly unavailable. Capture/source/cleanup failures remain distinct from a version mismatch.

The existing actual-buffer/source/native projection, isolation/no-site/no-bytecode flags, binary selection, no-ambient-DSN road and no-replay behavior survive. No new dependency installation, alternate release or larger metadata inventory is needed merely to implement the missing discovery connection.

## 4. Necessary bounded discriminating evidence

Source correction alone cannot establish actual driver guard success. Before another meaningful installation attempt, one separately reviewed and explicitly armed **driver-load-only check** is sufficient for this question. It should reuse the corrected authenticated prepare_loader/guard logic, the same105+2 inputs, binary environment and fixed Python-I-S-B startup, in a new exclusively owned projection/capture. It must return immediately after recording the actual import/distribution/version/implementation observations and guard outcome. Do not call load_private on seed/allocator, CONNECT, psycopg.connect, any original producer, Docker, SQL, allocation, baseline or R2. No imports or check were executed in this report.

Its closed output should bind actual source/metadata/native inputs, actual benign guard operands, exact flags/requested implementation, whether each lookup was supplied by the authenticated private distribution, and true exit/setup/capture/cleanup. It cannot connect to a database or replay prior state. Source/capture review must ensure that the load-only selector cannot fall through to the full main path. Existing preinstall120s is an infrastructure bound, not a product floor; root must bind any actual proposed invocation/bounds before firing. No additional old-loader reproduction is needed to retroactively invent the missing historical operands.

If the corrected lookup yields3.3.4 but actual native implementation is incompatible, that is a different measured boundary and must stop for its exact evidence. A passing load-only check qualifies only the isolated driver entry; it proves no128-migration reinstallation, native seed birth, product migration, lifecycle/fixture behavior or overall installer acceptance.

## 5. Separate fixture tuple resolution and stop

B's exact two-tuple cure was checked first and the old fixture door appended. Whole door now15536/SHA256 `905ff1fdc31bd63cb22ec1d346c732a4b3b34a3b76a6f2a6b9bb78e1d3bb3e4d`; original13486/SHA256 `ab1c5faf54cf0dab1bbc829f7e520b0f2cc470ed0271d44d1774743d72057b5f` preserved; append2050/SHA256 `99baf1b1b54900c3cda7eee01db94b0dd9e078cc9f22f0282e450deae90e94d8`. Adapter81691/new074ecee81b02901f2de49983eeeb0cbad60f533c01fc2d745ba961cb9d44bf94 now places genuine stage3/receipt4. Exact inverse replacements reproduce its original whole digest and all16 preserved subject identities match. FR2-F1 is resolved only at call/source scope. Receipt isolation/registration runtime remains unobserved; all original duty/freshness obligations and stale application CONFLICT remain.

The freshness first-understanding qualification remains frozen unchanged at27161/SHA256 `43ab2f9724b8eac85bb6ce5f7e897a59c98d15822d5af9bff0bf12c5c01a2eb1`. Pending segmentation alone neither blocks lawful initial understanding nor enables prose storage; that separate disposition is not relaxed by this driver failure.

Only the authorized narrow fixture-door append and this new investigation were written. No site traversal, subject import/runtime/probe, connection, Docker/SQL, retry, source edit, Git/canon mutation, provider/paid action, held source, raw archive or client-state read occurred. No guard refusal occurred. All specific holds including Q39–Q42 survive. STOP for F/root source correction and separate evidence decision.
