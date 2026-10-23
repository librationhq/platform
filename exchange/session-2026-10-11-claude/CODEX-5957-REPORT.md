Private campaign record copy of /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5957/REPORT.md. Source SHA256: a760516e89b262b5ebd822d903ea294eb855ee813a990893396298f1a562db0d. Body below is unchanged. This is not public publication, source adoption or runtime acceptance.

# 5957 — independent ordinary source review of fixture correction 5954

Disposition: **ACCEPT the frozen 5954 component as a source input for later integration.** No supported P0–P2 defect was found in this bounded ordinary review. This is not acceptance of a runnable package, an execution result, a retry or runtime authority. All 48 tests in this proposed source remain UNRUN. The source-binding, loader/dispatcher integration, independent bypass review, fresh exact authorization and actual qualification remain owed.

T2, off-cliff, STATIC. Reviewer `fixture_ordinary_5957` did not build or change 5954. Writes were confined to private unit 5957. The registered mandatory time is 2026-10-23T07:07:58.194769+00:00; hard stop is 07:12:58.194769+00:00. No clock was reset. This is a new review of corrected source, not completion or credit for interrupted 5950/5951. The failed/nonconforming 5941 attempt, consumed lifetime and service refusals 5935/5936 remain stopped. No bypass reviewer was consulted.

## Identity and review boundary

The complete 5954 source freeze is 2,128 bytes, SHA256 `18602db09035009f7e66f784ea8cf4b35714ec2553df91314e6bd5adfce9abdc`, matching the required pin. Every file in that freeze and every member of 5954's input index was independently read as data and matched its recorded size and SHA256. These identity checks do not prove behavior.

The three reviewed source identities are:

- `5954/test_js_route.py`: 63,307 bytes; SHA256 `0153f911792210df58b13a3d51077866dc571e59b6700ca2a1db09891e608a98`.
- `5954/fixture_resource_observer.py`: 11,734 bytes; SHA256 `3dc6b513d46b817d32cb0df9bd2b8429793998a401e378eeea8566c22915b5eb`.
- `5954/fixture_core_publication.py`: 6,280 bytes; SHA256 `7e626d353c69f2a8a9e965768562d737b295e3bb044ac78b64e5eeedbd70cb2c`.

I read the complete corrected test and both helpers, unchanged 5504 core, 5872 wrapper and bridge, the case mapping, integration notes and matrix. I compared all original test bodies through nonexecuting AST data, inspected the complete 5947-to-5954 test diff and read the earlier fixture design, addendum, finalization note and 5945 review. Initial combined output and a small test-source span were truncated; both missing spans were read separately before judgment. `INPUTS.json` distinguishes complete source inspection from byte/AST comparison.

I independently regenerated the whole inert patch from the original 5872 test/matrix and proposed files, using its declared order and `/dev/null` headers for the two new helpers. It matched exactly. An initial comparison used another ordering/header convention and was unequal; this was a text-comparison convention difference, not a target test failure. No patch was applied.

## Publication fidelity and fault behavior

The correction addresses the actual discrepancy. `5504/candidate/capture_core.py:31–39` opens an exclusive partial text file, writes serialized JSON, flushes, fsyncs the file, closes it by leaving the context manager, links the final name and unlinks the temporary name. It does not open, fsync or close the containing directory. Actual `supervise` calls this function for LAUNCH at line 190. By contrast, `5872/candidate/capture_js.py:38–45` adds directory open/fsync/close after its file publication. That wrapper publisher belongs to START, TERMINAL and FINALIZATION in the reviewed path.

Both proposed fake supervisors now call the unchanged core publisher: `5954/test_js_route.py:119–136` through the exact-publication observer and `:354–370` in the composed producer/consumer fixture. The latter still runs actual wrapper/bridge joins. Its fictional child output, status and custody remain explicit external substitutions; no output record is repaired in the positive path. Tests R24/R25 deliberately construct consumer packets and are not presented as producer-publication witnesses.

`fixture_core_publication.py:18–35` reads one source buffer, checks its SHA256 against both the fixed core pin and expected wrapper pin, and later compiles/loads that same buffer. The fixture's source identity is therefore not a hash-then-reopen assertion. The production wrapper's distinct digest/import seam remains unchanged and is not qualified by this helper. Loading the module and its imports is prospective runtime behavior; none occurred during this review. The actual supervisor/process APIs are not called by these fixtures.

The seven normal publication operations required by R46 correspond to the actual publisher. R47's fault expectations are consistent with the operation order: exclusive-open failure leaves neither name; write/flush/file-fsync/after-close/link failure leaves the partial name; unlink failure leaves both partial and published names. Each selected failure must be the retained primary error, actual wrapper return must be 125, acceptance false, finalization 125, and raw-generation close assertions still apply. These are assertions about future fictional fault runs, not observed results.

The file-close injection is explicitly after the underlying context-manager exit has returned. Earlier write/flush/fsync failure also passes through that exit and records its close. The helper does not claim to observe internal flushes performed by close or unknown native close outcomes. Publication exceptions are passed to actual core `remember` before the actual wrapper's clean-capture gate. The fake supervisor does not reproduce production `supervise` cleanup/error flow, and the report correctly withholds that claim.

R48 is a causal regression control for the prior wrong publisher. Its positive requires wrapper success and the exact-core witness. Its mutant explicitly substitutes the wrapper publisher and requires that the wrapper itself still return success, with an accepted terminal. The witness must then fail with the specific LAUNCH-directory-publication reason (`test_js_route.py:696–706`). A convenient unrelated nonzero exit cannot satisfy that negative control. The core's lack of directory sync is disclosed, not silently repaired.

R44 now targets the six actual wrapper conditions: START/TERMINAL/FINALIZATION multiplied by directory fsync/close. At START it requires no supervisor entry. At TERMINAL the already-published terminal can still contain exit 0, while finalization is 125. At FINALIZATION the provisional file can contain exit 0 while the actual wrapper return is 125 and its diagnostic records the fault. The assertions preserve those differences and never rewrite emitted evidence. This resolves the old prospective LAUNCH-directory claim in 5945 condition 4; the same factual correction also applies when reading the older 5943 finalization note's general LAUNCH reference. Those historical files remain unchanged.

## Shared hooks, generations and preserved obligations

The nested hooks are coherent at the declared seam. The core module is loaded before the OS mocks. Publication observation saves and delegates the current outer `os.fsync` hook; the resource observer in turn keeps the original native functions. In modeled runs its virtual descriptors are negative, preventing collision with file-object native descriptors. Exact paths identify the one core partial/final-name operation. Other Path/open/link/unlink calls delegate. Context managers restore nested patches on error; subsequent wrapper publication is not left under the LAUNCH-only observer. This is source reasoning, not host evidence.

The resource helper is byte-identical to 5947. It records allocation generations and close attempts, retires wrapper close authority before an outcome, and distinguishes known fixture backing from wrapper uncertainty. Reuse can close an old uncertainty observation only when a later allocation supplies evidence of release; the earlier close outcome and historical attempt remain. Before-release raw debt is not cleaned. Fixture cleanup is limited to a current, owned, known-open directory generation and is separately recorded.

The reviewed tests retain the important causal distinctions:

- R12 and strengthened R14 require exactly two raw generations and one close attempt for each, with success/failure expectations preserved.
- R36 uses actual wrapper/publication control flow with deterministic modeled reuse. R37 makes directory observation disappear and requires the intended generation error; R38 makes an old raw injection cross generations and requires that specific error.
- R39's repeated close, including after either uncertainty timing, cannot reach the backend a second time. R40 covers an unattributable close, exact role paths, stale cleanup and lost fixture ownership.
- R41 covers each raw channel before and after release separately. R42 preserves both unknown child and unknown group debt without a second custodian. R43 creates no owned generation for failed stderr acquisition.
- R45 uses the actual native descriptor observation seam but asserts only an honest boolean for observed reuse. It cannot obtain native-reuse credit from deterministic modeled success.

Nonexecuting AST comparison found all 35 original names retained. Only original R14's body differs, adding explicit nonacceptance and exactly-two-generation assertions. Compared with 5947, changed existing methods are `invoke_main`, `composed_triplet` and R44; the added methods are the exact-core witness and R46–R48. The shared helper changes mean unchanged test bodies alone do not establish unchanged runtime behavior.

Independent source expansion agrees with 39 `invoke_main` calls, five main calls in R33–R35 composition and one additional standalone observer trace: 44 prospective main calls and 40 resource traces. These are source-derived counts only. Full traces go to captured stderr; the original six-key stdout result remains closed. The outer wrapper captures child channels separately and forwards raw stdout, so the enlarged trace is not intentionally inserted into the bridge's stdout transfer envelope. Complete stderr retrieval and resource/time fit remain actual-run obligations.

## Conditions before any qualification claim

5954 is intentionally a component, with no sibling wrapper/bridge or source adoption. Copying or executing the directory as if it were a complete candidate would exceed this disposition. Root must integrate the three source files and matrix into a fully bound successor, include both helpers, reconcile fixed paths and hashes, and subject any further changes—including changes to the outer loader/dispatcher contract and corresponding R20/R30/R32 assumptions—to appropriate independent review.

The 48 named cases and added trace volume have no measured runtime, memory, file-count or output-size result here. Existing 30-second child and 35-second wrapper limits cannot be assumed to pass or relaxed by this source review. Native custody, crash durability, transitive imports, actual service/original-result authentication, arbitrary host behavior and recovery after controlling-session loss remain unqualified. Neither the exact-core helper nor its observer establishes production LAUNCH directory durability.

The original 5941 R12/R14 failures and outer-submission nonconformity are preserved. Source correction does not retroactively pass that attempt or restore its permission. The separate Node observation and 19/20 JavaScript programs remain outside this source judgment. Exact source integration, full permission accounting and a fresh applicable execution decision are necessary before future qualification; no command, retry, actor substitution, adoption, publication, deployment or spending is authorized by this report.

No target was imported, compiled, evaluated, tested or executed. Only text/data reads, hashes, nonexecuting AST/diff inspection and private review-record writes occurred. No process/network/DB/native probe or public act occurred. No supported P0–P2 finding remains in this bounded ordinary source review; the listed limitations are explicit withheld proofs, not claims of passing behavior.

REPORT and FINAL are identical. The completion record binds their identities and the output index. Explicit STOP after this handback; no follow-on armed.
