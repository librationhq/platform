# Private carried source review6202

Source: codex-reviews-2026-10-16/6202/FINAL.md
Original bytes: 10353
SHA256: 47972d9f39d3fdb710bea4dc0f7ea337fc5d37ac5c6fc729035b721037b13f40
Body verbatim; static source report only.

# 6202 — independent ordinary review of corrected validation source

**Changes required: two P1 findings and one P2; no supported P0.** T2 OFF-CLIFF PRIVATE, independent report-only checker; I did not build6199/6189. The complete effective eight-leaf6199 correction was reviewed over frozen6189/unchanged6153 against selected6185 CONTRACT/TEST-PLAN, prior6194/6195 findings and root6198 disposition. Those judgments were evidence, not this verdict. No source acceptance, assembled readiness, qualification pass or runtime authority follows. All174 authored Python methods and all JavaScript behavior remain UNRUN.

All source locations below refer to the exact admitted6199/source bodies. `FINDINGS.json` contains full paths, counterexamples and falsifiable consequences.

## Supported findings

**6202-F1 / P1 — finish startup adopts an unvalidated replacement claim directory as retention custody.** `js_evidence_bridge.py:183–193,243–254`; custody helper `capture_js.py:860–869`.

Start with a coherent claim, then move its directory aside and create an empty unrelated directory at the same canonical claim pathname **before** the fresh finish invocation's first identity sample. `main243` records the replacement inode and244 sets `owned=True` without reading CLAIM. `finish184` compares that sample to the same replacement,190 creates quiet-FINISH and193 publishes the original TRANSFER there. Only success validation197 then checks the missing CLAIM. The top-level error branch252 can publish STOP into that same unvalidated replacement. A malformed encoded transfer can fail at decode245 and still cause STOP there without any claim validation.

A later authorized fictional before-first-sample injection should therefore return125 while leaving TRANSFER/STOP in the unrelated directory. This is an owned-only failure-retention violation even though no clean packet or child is accepted. NewV38 checks replacement during sync_directory **after** identity sampling and does not cover this initial adoption. Do not infer acquired/continued ownership from whichever directory currently exists; establish the existing claim binding/custody before using it as a retention channel, or preserve the original and explicit uncertainty through returned diagnostics without those writes. Keep valid owned failure-first retention, no cleanup/retry and no second custodian.

**6202-F2 / P1 — postflight raw aliases are rejected only after foreign bytes are read, and those bytes still get forwarded.** `capture_js.py:1049–1055,1068–1083,1114–1120`.

At a clean fictional core return, after writing child stdout, replace the stdout.bin pathname with a symlink to a separate readable regular fictional file. Keep the owned stage directory and all other records unchanged. The old stdout descriptor remains the child's original open file and is retired/closed once. `is_file1049` follows the symlink;1051 checks only the directory; `read_bytes1052` follows the alias and1054 assigns the separate file's bytes to `raw`. The later terminal epoch correctly refuses the raw alias and changes the verdict to125. However1114 requires only `raw is not None` and known quiet streams, so1119 still forwards the separate file's bytes to tool stdout.

A later authorized core-return alias control should observe exit125 plus stdout from the separate fictional file rather than child stdout. A failed verdict does not undo that read/disclosure or restore exact raw-output fidelity. The replacement persists through postflight, so this is not an unobservable between-sample A-to-B-to-A claim. Check fixed path and retained owned raw-channel identity before reading/forwarding, and suppress forwarding of a buffer obtained under failed or uncertain raw-path custody. Preserve one-close retirement and sole5504 ownership; add no retry or secondary reap.

**6202-F3 / P2 — V07's unlisted-path negative can pass for unrelated missing data.** `test_validation_boundaries.py:141–149`; fixture36–63; production path fallback `capture_js.py:503–514`.

This subcase does not call install_operations, which creates the current BINDING-MANIFEST, and never creates its unlisted fictional file. `_path_allowed513` consequently calls manifest and fails opening that absent prerequisite before an unlisted-path refusal. The broad `(ValueError,FileNotFoundError)` expectation144 accepts this. A conceptual mutant omitting `_leaf526`'s allowlist check still opens the absent unlisted path and raises FileNotFoundError, satisfying the same negative.

A later causal control can therefore remove the path allowlist without this subcase detecting it. Supply coherent manifest prerequisites plus an existing readable unlisted fictional file; require the precise unlisted-path refusal before that file is opened, and pair it with an omitted-allowlist/effect discriminator. Keep missing-file refusal as a separate obligation. OtherV07 subcases are not accused.

## Repairs and boundaries independently supported

The shared phase_inventory now constrains exact claim/selection/finish/COMPLETE state at wrapper and bridge success fences, including premature, unexpected and partial entries. Directory anchors prevent the demonstrated replacements **after** acquired identities are captured; failure writes can return explicit uncertainty. The initial-adoption and raw-forwarding defects above remain distinct.

R08 now supplies the fictional prerequisites needed to reach the actual second exclusive claim refusal. invoke_main/R12-family supplies prior quiet/load clock/raw inputs while preserving actual main/resource/publication/custody assertions. FictionalEpoch now has manifest for R32's actual untouched-source positive and changed-file comparison. S01's native observation is an explicit external fixture seam; S02 asserts the exact missing PHASE-A-ADMISSION filename. S11/S31 use equal-length semantic mutations; S31's omitted-equality mutant retains real file_id observations, while V40 separately protects pinned sizes and closed leaf registration.

V25 now uses the actual production fence method with only its content comparison omitted, unchanged positive, original equal-size negative and an independent no-child effect control. The mutant can reach actual fake-core entry even if a later postflight boundary refuses, so the entry discriminator is substantive. All eight additionsV34–V41 were traced to their actual production guards/coordinators and independent effects. V38's limited after-capture coverage is stated above. `CONTROL-COVERAGE.json` records these paths and limits; names and authored counts are not passes.

The closed DAG returns detached full JSON values, rejects unknown/cyclic/incomplete nodes/edges/direct-leaf inventories, and shares semantic work only within one boundary. Same captured bytes feed hashes/parsing/joins, with fresh full-content fences and separate current guards. Each named success effect consumes its context before mutation/import; subsequent preparation, acquisition, raw open, publication, load and entry operations create fresh contexts. Byte-only publication echo supplies no successor proof. First bridge bootstrap remains the specified local fixed preimport exception, followed by existing native observation. Invocation-local definitions are not semantic proof. No fourth production runtime helper is added.

The original strict quiet age<180s, load age<20s, load<=8,30s cooperative child budget and35s observed soft total remain. Exact decision clock samples/ages/conditions are preserved in EntryRefusal diagnostics; invalid clock values use safe null/status. Completed packet identity does not revive entry freshness. Sole5504 supervision, unknown child/group debt and retirement before one close remain present. These are static source conclusions, not native timing/custody or performance measurements.

## Exact census, scope, verification and stop

Independent AST/JSON census: **53 wrapper/bridge +24 reader +21 reader-host +35 staged +41 validation =174 unique authored methods**. All133 original names and original assertion AST calls remain;33 earlier validation methods remain and eight are added. Matrix population and combined names match exactly. The explicitly reworked V25 is among the earlier33, not an original133 assertion loss. Unchanged JS matrix counts remain19/22/149. See `STATIC-CENSUS.json`.

Both byte-identical leaves received effective source review: staged_records executable definitions and constant/history inventory, and the whole route_bootstrap_models aggregator. The staged constant prefix is independently byte-identical to6153, with five HISTORY and175 SUCCESSOR_HISTORY records; those source references authorized no history-body read. Read coverage and identities are recorded in `READ-COVERAGE.md` and `CONSTANT-PREFIX.json`. Inherited6153 ROOT/owner/attempt/authority/adoption placeholders are deliberately nonoperative until separate exact root assembly and permission; they are not additional findings. Old133 acceptance remains6153-source-bound.

Initial exact verification at **2026-10-24T02:45:44.182775+00:00** matched189/189 admitted sizes/SHA256 values and both registered BRIEF/admission pins. `INPUT-CHECKS-FINAL.json` repeats the exact check after report writing. Exact body hashing is not a claim of189 whole semantic reviews. No source edit was authorized or made. No current6203 output, protected/transitive source, native logs, memory, vault, environment/secret or core5504 body was read or hashed. No target import/eval/compile/discovery/test/profile/DB/native/process/network/provider/session helper, child or fallback was used.

Original6202 clock, never reset: registered **02:44:43.340287UTC**, mandatory stop **03:19:43.340287UTC**, hard stop **03:24:43.340287UTC**, all on2026-10-24. `COMPLETION.json` records actual completion; `INDEX.json` recursively lists own6202 files including exact self size and deliberately no self hash.

**EXPLICIT STOP.** Only own6202 reports were written. No next firing armed. Node FAILED/SPENT; JavaScript HELD_UNATTEMPTED; all behavior UNRUN; whole goal ACTIVE UNFINISHED. Source correction, independent checking, complete assembly/binding/adoption and any separately authorized qualification/permission remain owed. No source/canon/history/permission/attempt/lifetime/allowance change or authority follows.
