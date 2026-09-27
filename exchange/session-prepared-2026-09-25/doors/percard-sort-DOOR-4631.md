# DOOR 4631 — independent review checkpoint

Started clock 2026-09-27 21:44:05 UTC. Requested GPT-6 Astra/high; served metadata, tokens and cost unavailable. Built nothing; report-only; cliff-adjacent T2 proof verifier. No cure, commit, push, merge or extra worktree.

HEAD verified 4b28f9a336e476f81572fef42fadb626a796ddf8; parent 5f149842d9425cb4c025468a844960d7ebd4fea3; local origin/main ac26388c7d8173a6d0942dbbfb351a58ace913b3. Initial git status empty.

Pins (tool output):
```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

Cliff declaration before reversible probes: T2, proof-verifier integrity adjacent. Only three unsealed verifier source files temporarily replaced in the assigned review tree, restored in finally blocks and checked byte-for-byte; tests unchanged. All authored fixtures fictional. Vault and named forbidden paths not read.

Initial Docker read denied by filesystem sandbox; narrow escalation requested for assigned review tree and fictional test container only.

## Scope correction and subsequent instruction

The preceding checkpoint's sentence about temporarily replacing three verifier files was a pre-probe plan, not an executed action. **No source file was replaced or mutated.** The only parent-version source copies were read with `git show` into scratch/memory for the initial comparison. No test was changed.

During this review the orchestrator delivered a superseding instruction: the harness had ended a pass with “content was flagged for possible cybersecurity risk”; continue only source inspection, unchanged existing modules and docs; no newly constructed hostile inputs, no fault injection, no source mutation, and no retry of blocked work. I did not independently receive an auto-review rejection for the initial probe in this session; I record the orchestrator's notification as its notification, not as an observed tool result. I immediately ceased constructed probing. I did not retry or repair the initial probe after that instruction.

Accordingly, the originally required red-first test run against the parent's three files and both one-hunk restoration sabotages were **not performed**. This report is a limited review, not a completed independent door or SAFE signature. Its final status is **COULD NOT COMPLETE REQUESTED REVIEW**. The review worktree remains present and clean.

## 1. Independent inventory

Commands: `git -C <review-tree> rev-parse HEAD HEAD^ origin/main`; `git -C <review-tree> diff --numstat HEAD^ HEAD`; `git -C <review-tree> rev-parse <revision>:<path>` for each blob; SHA-256 over each on-disk file. HEAD and parent are the full SHAs above; origin/main is the locally available ref, not a fresh fetch.

```
4	2	packages/spine/proof/export.py
9	3	packages/spine/proof/verify.py
44	0	packages/spine/tests/test_proof_verify.py
29	2	packages/spine/tests/test_third_party_verifier.py
19	0	verifier/EXPORT_FORMAT.md
9	3	verifier/verify_libration_export.py
```

| path | parent blob | tip blob | SHA-256 | lines |
|---|---|---|---|---|
| packages/spine/proof/export.py | 9dd3028bf04c73879ab1d62d3a7f8f06f315a851 | 01ab0c6fda293f754b31b7f860a380cd6adb0572 | 86acf06fff80fb360ddc556b6b30459fe97edb4debb94a08d43aa6eca81a1bd5 | 182 |
| packages/spine/proof/verify.py | 038882d9bf97c03563752123702a79a18e4be141 | 3604423a915862f2797bca961e3f898ac6e07274 | 05f292cabf79ddb5b3bfcb4a55a1219a49d0200ee05eef625d78cce6efbb2309 | 562 |
| packages/spine/tests/test_proof_verify.py | 590a7e21acdbb433272bf7a3463dd85760f58240 | d4499e845449074703804b1d2a2bc62d5990a869 | 1ec3a249a6003ab97392bd945684707de91fbd317a4c24f984702ec1e578735d | 1311 |
| packages/spine/tests/test_third_party_verifier.py | 70e4bd5b470d762fc28e6dfdeb22f35c376587f0 | afa135a69902e8a2a7787c53cd83c7eca213ff3f | 4898fc2db945da7440281507b30f735baedbdf66279c2ef0238f8a3b359c51a6 | 1082 |
| verifier/EXPORT_FORMAT.md | ebc666ab6521c993ffeae6bb81c3de1f8b5b7639 | 686e0cf0b2a65719436d7541601ba7bbba7537fe | f802901be7f00b938a4ba825db52f8f8266f7a51f5c617d675dabaca13490b9e | 584 |
| verifier/verify_libration_export.py | cb01f8978afdd3fed7f1e395d2a69ac09c088eef | 12c5e23ad476d26eb7d5630748c385294dc897ad | c612822961be3a03930286ceb3d69c66378800e31d35fec0a796164f91fa3dac | 666 |

Total: six changed paths, +114 −10; the maker's table matches. The two behavior edits remove `card_events.sort` in the two verifiers. Remaining product edits are comments/docstring; the other paths add two tests and a dated documentation paragraph. No assertion was deleted or weakened: the two deleted lines in the CLI test file are a rewrapped import. No changed path is in the sealed set, Vision, contract, or either door file. The six files carry no founder marks `⌁` or `⚑` (content membership checked). EXPORT_FORMAT changes are +19/−0; previous dated history survives.

## 2. F5, re-derived before the remaining tests

### What the source proves

Both readers produce `events` with one global sort, then construct each `cards[card_id]` by appending while walking that same list. Nothing reorders `events` in between. A card's list is therefore a subsequence in the global order. With valid integer sequences the removed sort is redundant; removing it preserves leaf order and the recomputed Merkle root. This is a source argument, reinforced by the existing valid-export tests below, not an exhaustive proof for arbitrary Python objects.

NaN is different: less-than comparisons with it do not define a total order, and taking a subsequence then sorting can change its order. The maker discloses this; the narrow removal is not behavior-neutral for those invalid-number inputs. Infinity and negative infinity are nonfinite but do not have NaN's unordered comparison behavior; rejecting all nonfinite values is a format-boundary recommendation, not a claim that each triggers the same sort defect.

### Initial probe and its limitation

Before the narrowing message, I wrote and ran `/private/tmp/door-4631/f5.py`, capturing `/private/tmp/door-4631/f5.log` (script process exit 0). Command:

```
SPINE_TEST_WORKER=4631 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<review-tree> python3 -P /private/tmp/door-4631/f5.py > /private/tmp/door-4631/f5.log 2>&1
```

It loaded the parent's in-tree verifier from `git show HEAD^:packages/spine/proof/verify.py` into an isolated Python module and wrote the parent's standalone verifier to scratch. The source worktree was untouched. All events were synthetic test fixtures, and the local temporary authority was fictional.

**My probe contained an error:** it passed the digest directly to `local_tsa_signer`, whose API expects a DER query from `make_query`. Consequently its timestamp tokens did not verify, including the integer controls. I did not repair or rerun it after the scope restriction. None of its rows establishes GREEN, forged acceptance, or continued acceptance of a valid signed export. The timestamp failure does not invalidate the narrower observation about which Merkle root each version reaches, because that comparison occurs before token verification.

Own observed F5 matrix, same results in both readers (all CLI exits 1, stderr empty):

| checkpoint for first card | parent | tip |
|---|---|---|
| root over second-sort order (1, 3) | RED timestamp | RED merkle |
| root over chain/global order (3, 1) | RED merkle | RED timestamp |

Sequence stream: `3, NaN, 1`; first and third events share one fictional card, middle event a second. With no pin and with a pin to this synthetic chain's own integer tail/hash, the matrix was identical. That pin is **not an authentic producer pin**. This distinction matters to the maker's F5 statement.

The probe also reached timestamp refusal in both versions for single-event sequences `NaN`, `Infinity`, `-Infinity`, `[NaN]`, `[[Infinity]]`, quoted strings `"NaN"` and `"Infinity"`, `[1]`, `[null]`, and `null`. That establishes these values can pass the preceding layers; it does not establish accepted proofs. Quoted strings are valid JSON strings and must not be conflated with numeric nonfinite values. The matrix and exact full stdout/stderr are retained in the capture.

### Judgment, conveyed promptly to the orchestrator

**Measured F5 is advisory, not a demonstrated blocking behavior/security regression.** It changes the failure layer on a bundle carrying an invalid numeric representation, and no forged acceptance is proven. Valid integer order is unchanged by the source argument and the green existing tests. Changing RED merkle to RED timestamp is not by itself a forged GREEN. It would also be wrong to dismiss all acceptance questions merely because the example is invalid: the verifiers currently read it, and that is why further validation is sensible.

I recommend **UNUSABLE for actual nonfinite numeric values anywhere within an event's `seq`**, including nested arrays (and, for a generic recursive value walk, nested object values). Apply the same rule at both verifier boundaries, before sorting or proof-layer evaluation, with one stable line; CLI exit 2 and in-tree failed_layer `unusable`. Preserve ordinary finite integer exports and existing string-sequence semantics. Do not make this an integer-only change under the guise of nonfinite validation. A decoded-value finite check also needs to account for overflowed numeric literals; rejecting only the literal strings `NaN`/`Infinity` is neither sufficient nor correctly scoped. A global strict-JSON parser change would additionally affect payloads and checkpoint fields; that broader scope needs its own assessment rather than being silently folded into seq validation. This is a recommendation only; I implemented no cure and made no founder ruling.

**The maker's security inference needs its qualifier.** A genuine producer's pinned row_hash binds its entire canonical chain, whose seq values the producer writes as integers. A differently rebuilt malformed chain cannot match that authentic pin without defeating those hashes. But “it can only move an UNPINNED verdict or a RED” is too broad if read to include a caller pinning a malformed chain's own tail/hash. The tail in F5 can itself be integer 1 while an earlier event is NaN. Pinning that synthetic chain's own head is not forging a producer pin. Successful acceptance movement with valid timestamps, either pinned or unpinned, remains **unverified by this door**, as does a comprehensive no-forgery claim.

The recommended refusal is a clean boundary and resolves the new unordered-input semantics. On the evidence I completed, I cannot honestly elevate it to a demonstrated security blocker or sign the full narrow sort removal SAFE. The missing review coverage, not an invented finding, prevents that signature.

## 3. Parent comparison, green tests, and exact words

### Own initial comparison, not the required red-first test run

The initial scratch comparison reused the repository's existing `_percard_bundle()` with seqs `[1,"x"]`, `[NaN]`, `[1,5]`. Parent in-tree: raises `TypeError: '<' not supported between instances of 'int' and 'str'`. Parent CLI: exit 1, stdout empty, 600 bytes stderr, traceback ending at `card_events.sort(key=lambda e: e["seq"])` with that TypeError. It needs no timestamp token, so the probe's signing error does not affect this row.

At tip, exact in-tree result:

```
(False, 'merkle', 'card 00000000-0000-4000-8000-0000000000a4: a card_merkle leaf does not match sha256(0x00 ‖ row_hash)')
```

At tip, exact CLI result: exit 1, stderr empty, stdout one line ending in a newline:

```
RED [merkle]: card 00000000-0000-4000-8000-0000000000a4 — a stored leaf does not equal sha256(0x00 ‖ row_hash)
```

These are the existing separate conventions. No unrelated wording unification is required.

This parent comparison is **not** the brief's demanded run of the tip tests against all three parent verifier files. I did not relabel it as that run.

### Unchanged modules at source tip

Narrow escalation to run the assigned fictional test container was granted. Initial unelevated `docker info` had exited 1 with permission denied to the Docker socket; it was not a test failure. Command, with the assigned review tree as working directory:

```
SPINE_TEST_WORKER=4631 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<review-tree> python3 -P -m unittest -v packages.spine.tests.test_proof_verify packages.spine.tests.test_third_party_verifier > /private/tmp/door-4631/existing-modules.log 2>&1
```

Direct process exit **0**, final capture:

```
Ran 47 tests in 53.205s

OK
```

Both new per-card witnesses passed. They assert each verifier's exact line and CLI exit/status/empty stderr. The CLI twin also compares the in-tree result. Existing valid-export witnesses passed, including `test_a_real_export_VERIFIES_and_every_forgery_FAILS`, `test_the_honest_export_WITH_the_head_pinned_is_GREEN`, and `test_z_the_UNTAMPERED_bundle_is_GREEN`. These are the valid-export evidence; the flawed scratch signing probe is not.

### Required red-first and sabotages

Not performed under the superseding instruction: tip tests against the parent's three verifier files; reinsertion of the sort in the CLI; reinsertion in-tree; whole relevant modules on each sabotage; post-sabotage restoration hashes. No source mutations occurred, so no restoration is claimed. Final clean-tree/hash checks only certify unchanged bytes. **Whole E* S2 was not run.** No test signal/KEEP disposition based on S2 is made. The maker's sabotage results remain maker evidence, not my own.

## 4. Docs against code

1. **EXPORT_FORMAT's dated correction** accurately describes this tip's first-sort/global-order behavior and the A8 example's RED merkle result. The 19-line append preserves the prior dated account. Its language deliberately grants semantics to unordered seqs; that is descriptive of this tip, not a reason to retain nonfinite inputs indefinitely. If nonfinite seqs become UNUSABLE, add a dated superseding correction and update current witnesses accordingly; keep the dated history.
2. **`read_export` TypeError docstring correction** matches its `_dec` calls and iteration/indexing operations: wrong base64/object/array shapes can raise TypeError, with KeyError and ValueError still possible. This documents a possible exception surface, not an exhaustive schema validator. The existing exception carve-outs for checkpoint rows and too-deep parser results remain. I did not run a fresh A9 input matrix under the narrowed scope.
3. **A12 HEAD comments** match the equality-first branch: equal float/bool values are compared by row_hash; unequal nonintegers take the type-specific refusal, without ordering. Canonical and chain checks bind the exact representation, so a value rewritten from integer to float/bool changes its hash. This is a code argument; no new A12 acceptance probe was completed. No behavior code changed at this site.
4. No README edit is necessary merely to unify already different MERKLE sentences. The existing tests explicitly respect those conventions. The completion section remains last in EXPORT_FORMAT; `test_workorder` was not rerun by this door.

## 5. R-S8.tamper — delta only, no edit

The actual row is AMBER. Keep every existing evidence path, witness, other claim, and residue, specifically the OpenSSL 3.0.13 emulation/provenance account and journey 5 not included in door 4579's recorded run. Maker section 9 is not authority to replace the row.

Conditional wording for the narrow sort-removal behavior as currently tested, replacing only the owed-sort clause:

> and each card's events are taken in the first sort's order with no second sort; door 4628's A8 bundle (`[1, "x"]`, `[NaN]`, `[1, 5]`, the first and third on one card, with no leaves or checkpoints) yields RED [merkle] on one line in each verifier, with CLI exit 1 and empty stderr (maker 4630; door 4631's unchanged-module run; independent red-first and sabotage verification still owed)

This is explicitly conditional review wording, **not a proposed claim of a completed independent door**. Do not erase the owed verification by merely copying the successful test result. The two witness names to add, once the accountable hand integrates a completed review, are:

- `tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_CARDS_seqs_the_first_sort_never_compared_are_one_line_never_a_traceback`
- `tests/test_proof_verify.py::ProofVerify::test_a_CARDS_seqs_the_first_sort_never_compared_are_one_line_never_a_raise`

If the recommended nonfinite validation is chosen, the delta must wait for that cure, its independent review and its new expected verdicts. The current maker delta's RED merkle example would then be stale. The replacement clause should instead name the nonfinite-`seq` UNUSABLE behavior (including nested numeric values), preserve strings, cite the actual new witnesses, and retain AMBER and all old residues. Do not claim the proposed cure is already built or tested.

## 6. Deterministic checks and boundaries

Direct command: `PYTHONDONTWRITEBYTECODE=1 python3 -P <review-tree>/tools/archmap.py --check`; direct exit **0**:

```
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```

Direct command: `PYTHONDONTWRITECODE=1 python3 -P <review-tree>/evals/check_landing.py --base 5f149842 --head 4b28f9a336e476f81572fef42fadb626a796ddf8`; direct exit **0**. (The command actually used the correctly spelled `PYTHONDONTWRITEBYTECODE`; this prose spelling is corrected in the following parenthesis.) Capture:

```
check_landing: base 5f149842  head 4b28f9a336e4  1 commit(s)  6 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 4b28f9a declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 114 added line(s) in 6 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

Both statuses were read directly, not through a pipeline. `git diff --check` exited 0. Final `git status --porcelain=v1 --untracked-files=all` printed nothing. Final `docker ps -a --filter name=spine-intake-test-pg-4631 --format '{{.Names}}'` printed nothing, exit 0; the modules had removed their container. No other container was touched. Managed worktree retained. No source edit, commit, push, PR or merge. No vault, sheets, named private lanes, DOSSIER, ANSWERS or .env contents were read. No migration or SQL change.

## BLOCKING

None demonstrated by this limited review. This is **not** a completed no-blocker certification or permission to land. Required verification remains incomplete.

## Advisory

1. **F5 nonfinite sequence boundary.** Proven invalid-input failure-layer movement; no proven forged acceptance. Recommend the scoped UNUSABLE cure described in section 2. Security/acceptance movement remains unverified, so do not relay the maker's inference as measured safety.
2. **F5 pinned-head qualifier.** Distinguish an authentic producer pin from a caller pinning a malformed chain's own head. The maker's broad “only UNPINNED or RED” sentence needs that distinction; no cryptographic bypass is claimed.

## Could not verify

1. Full requested review: halted to the narrower permitted work on the orchestrator's message about the harness content flag. No retry or workaround.
2. Red-first run of the two new tests against all three parent verifier files; both one-hunk sabotages and their restoration checks; whole E* S2.
3. F5 GREEN movement using valid timestamp tokens; no-forgery inference; exhaustive NaN-free arbitrary-type behavior. The initial probe's integer controls failed because its signing call was wrong.
4. CI interpreter/OS/OpenSSL behavior, whole oracle, native x64 results, test_workorder, broader 16-module set, and journey 5. They were not run by this door.
5. Newly proposed nonfinite refusal: no implementation or new witness. Nested Infinity and quoted-string probe rows reached timestamp refusal only, not successful acceptance; no distinction beyond the captured layer is claimed.
6. Live remote refs after the locally observed origin/main; no fetch performed. Served model/effort and token/cost telemetry unavailable.

## Slips

1. First broad combined document reads were truncated; relevant handoff sections and testing doctrine were subsequently read in smaller slices. This was a read issue, not evidence of a check passing.
2. Initial Docker read permission failure was resolved by permitted narrow escalation for unchanged modules.
3. Initial scratch F5 signer invocation used a digest where a DER query is required. Its valid integer control correctly exposed the error. I did not repair/retry it after the narrowed instruction. Its outputs are retained, and no GREEN conclusion rests on them.
4. The checkpoint described an intended temporary parent-file replacement as if planned execution were settled; the scope correction above records that none happened.

## Cost and stop

Requested settings: GPT-6 Astra/high. Served metadata unavailable. Tokens unavailable; monetary cost unavailable. No inference from elapsed time or context length. Exact tool-invocation total was not independently metered. Zero agents spawned, one precreated review worktree used, only the assigned container used. Test runtime is the captured 53.205 seconds; whole-review clock endpoints are recorded separately below.

Explicit recorded stop: return this report to the orchestrator. A permitted, qualified independent review must complete the missing coverage before anyone uses this as a SAFE signature. This door makes no landing and implements no cure.

Final unchanged-byte assertion (not a restoration claim):
```
packages/spine/proof/export.py SHA-256 86acf06fff80fb360ddc556b6b30459fe97edb4debb94a08d43aa6eca81a1bd5 == HEAD bytes
packages/spine/proof/verify.py SHA-256 05f292cabf79ddb5b3bfcb4a55a1219a49d0200ee05eef625d78cce6efbb2309 == HEAD bytes
verifier/verify_libration_export.py SHA-256 c612822961be3a03930286ceb3d69c66378800e31d35fec0a796164f91fa3dac == HEAD bytes
packages/spine/tests/test_proof_verify.py SHA-256 1ec3a249a6003ab97392bd945684707de91fbd317a4c24f984702ec1e578735d == HEAD bytes
packages/spine/tests/test_third_party_verifier.py SHA-256 4898fc2db945da7440281507b30f735baedbdf66279c2ef0238f8a3b359c51a6 == HEAD bytes
verifier/EXPORT_FORMAT.md SHA-256 f802901be7f00b938a4ba825db52f8f8266f7a51f5c617d675dabaca13490b9e == HEAD bytes
git status --porcelain=v1 --untracked-files=all: empty
```

Exact check_landing command correction (the earlier prose typo was not executed): `PYTHONDONTWRITEBYTECODE=1 python3 -P <review-tree>/evals/check_landing.py --base 5f149842 --head 4b28f9a336e476f81572fef42fadb626a796ddf8`.

Clock: first measured 2026-09-27 21:44:05 UTC; completion measured 2026-09-27 21:52:30 UTC, 8 minutes 25 seconds between those measurements (final file closure follows). All test/probe timings without separate clock stamps remain unlabelled.

COULD NOT COMPLETE REQUESTED REVIEW
