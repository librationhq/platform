*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# DISPOSITIONS — G5 (proof + store + worker + verifier), ruling 99's fan-out, wave 1 (INV-4520)

> **RE-EMITTED FROM CONTEXT AFTER THE LOSS (2026-09-25).** The build machine rebooted at about 07:30 IST on 2026-09-25 and cleared the session scratchpad: the first copy of this report (written 2026-09-24, 1,033 lines) and all of `scratchpad/4520/` — every σ diff, every run record, the trace, the ledger JSON — are gone. This copy is re-written from my transcript on the coordinator's instruction. **No sabotage was re-run.** The σ definitions, the carve decisions, the per-module table, the dispositions and the uncaught-σ list are re-typed from the transcript; the test line spans were re-read from the pinned tree (`git show 30c6f776:packages/spine/tests/<m>.py`, read-only). Every detail that lived only in the lost scratch is marked "(in the lost scratch; not re-derived)". The dispositions themselves are unchanged from the first copy.

*Investigator 4520 (report-only; Claude Opus 5.5). I made nothing that lands and changed no committed file: every sabotage σ was applied in my own detached worktree, run, and reverted before the next (`git status --short` empty after each, asserted by the driver, and empty at the end); the worktree was then removed with a plain `git worktree remove` and `spine-intake-test-pg-4520` was absent. I spawned no agents; no σ touched a sealed path; no test reached a real timestamp authority (the chartered act's only egress, `proof/tsa.py::stamp`, is reached solely through `test_tsa_charter`'s recorder, `test_tsa_charter.py:609-611`, and the package's socket fence). Every number carries its definition and command.*

## 0. The tree and the group

- **Tree:** `origin/main` = **`30c6f77673891b22f07625ef1249081e3739ae4a`** ("evidence: door 4510's report on P-2d (435a85d9) …", committed 2026-09-24 20:05:58 +0530), read by `git -C "…/Libration AI Platform" fetch origin` then `git rev-parse origin/main` at 2026-09-24T15:05:38Z. **Worktree** `~/Work/.libration-platform-worktrees/inv-4520` (detached at that sha; removed at the end), `SPINE_TEST_WORKER=4520`, container `spine-intake-test-pg-4520` (removed by the driver before and after every module run).
- **What moved since the inventory's `cc207fd5`** (`git log --oneline cc207fd5..30c6f776` → **22 commits**; 12 touch G5's owned files or modules): the proof chain L3 — P-1 `439629ed` (the export ordered; any-verifies; failed checkpoints named), P-1 cure `1c88aba2` (genTime only from the signed token), P-2 `bb25b022`, P-2b `0f058e7b`, P-1b `9c33c7a1`, P-2c `307260cf` and `b0d79e73`; L3b — P-2d `520c95e4` (the chartered act checks its CA before egress; the CLI refuses a non-3.x openssl); L2, the terminal organ chain — `e7cfdbb1`, `c90e464b`, `eada77ab`; plus `d8626a32` (protect) and T-1 `0433c112` (test harness). Owned product files: `git diff --shortstat cc207fd5..30c6f776 -- packages/spine/proof packages/spine/store packages/spine/worker.py packages/spine/tenancy.py verifier infra` → **10 files, +1,173 / −162**. G5 test files: **+2,229 / −68** over 7 files, one new — **`test_terminal_organ` (9 tests)** — plus `local_tsa.py`.
- **The group now:** **10 modules, 100 tests** (the loader's count, `unittest.defaultTestLoader.loadTestsFromName("packages.spine.tests.<m>")`), against the inventory's 9 modules / 65 tests: §6a's nine plus `test_terminal_organ`.
- **Owned functions** (inventory §6a: `packages/spine/proof`, `packages/spine/store`, `packages/spine/worker.py`, `packages/spine/tenancy.py`, `verifier`, `infra`): **95** `def`s (nested included; classes and lambdas excluded) in the 11 owned Python files, by AST, plus the two refusal gates of `infra/migrate.sh`. The per-test trace at this tree reached **111** owned code objects (the 95 less the never-run SIGTERM handler, plus genexprs/lambdas/one dataclass): 91 in some test body, **0 run only in fixtures** (the inventory's 16 do not reproduce under that definition at this tree), 20 only in subprocesses. **On the stranger's CLI the brief expected the tracer to be blind; per module it is not:** the inventory's `usercustomize.py` shim rides `PYTHONPATH` into the `subprocess.run([sys.executable, VERIFIER, …])` children, so the CLI's functions were traced per module (not per test) in `test_third_party_verifier` and `test_living_loop`; `test_tsa_charter` loads the CLI in-process (`test_tsa_charter.py:70-73`). I still counted the CLI's σ by reading (34 σ over its 14 functions and module) and ran `test_third_party_verifier`, `test_tsa_charter` and `test_living_loop` on each. `infra/migrate.py::script`/`verify_sql` are never traced (the process `execvp`s psql, `infra/migrate.py:267`, before the shim's dump); their σ ran on `test_migration_release`.
- **E\*** is the named 171 (inventory §3b; doctrine §8.1: "E\* grows only by a dated append"), all 171 present at this tree. **9 are G5's** (`test_third_party_verifier`). **Not named, but E\* by §2's letter at this tree** (the inventory's classifier re-applied to the 46 tests new since `cc207fd5`): **24** — 11 new CLI tests of `test_third_party_verifier`, 8 of `test_terminal_organ` (beat → a verified export), 4 console refusals of other groups (`test_console_text_boundary` 1, `test_lifecycle` 3), and **`test_living_loop::LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT`** (`test_living_loop.py:2390-2562`): the worker's beat and the console API end a card at `resolved`, and the **console-served export is verified by the published CLI in its own process, CA and head pinned** — the doctrine's model artifact, which the inventory (§3c.1) found nowhere. Dispositions are against the named 171; where this journey would change a verdict it is said ("journey red").
- **Walls kept:** no walled path opened; every search ran over `packages/`, `verifier/`, `infra/`, `evals/` or carried the wall exclusions. No sealed file was edited (the driver refused any σ whose file is in `tools/session.py:108-121`'s `SEALED`). Fictional data only.

## 1. The baseline

*Module green* = the module's own run, one process, `SPINE_TEST_WORKER=4520 PYTHONDONTWRITEBYTECODE=1 python3 run_tests.py <out.json> <module>` from the worktree root (the baseline runner asserted a clean tree first), with no FAIL/ERROR and no fixture error. The record files named below were in the lost scratch; the numbers are re-typed from the transcript.

| when | modules | tests ran | red | fixture errors | wall (s) |
|---|---:|---:|---:|---:|---:|
| **before the first σ** (2026-09-24 ~15:59Z) | 13 (G5's 10 + `test_full_loop_rehearsal`, `test_living_loop`, `test_walk_join`) | 121 | 0 | 0 | 311 |
| clean-tree trace of the **whole suite** (15:09:43Z–15:57:22Z; the inventory's runner, worker id changed) | 123 (the runner's `discover()`) | 2,509 | 0 | 0 | 2,776 |
| **after the main σ set** (ended 22:47:11Z) | 35 (G5's 10, `test_walk_join`, all 25 E\* modules) | 577 | 0 | 0 | 749 |
| **after the last σ** (ended 22:58:51Z) | 14 (G5's 10, the three journeys, `test_console_ledger`) | 130 | 0 | 0 | 292 |

`git status --short` was empty after every σ (asserted by the driver before and after each) and at the end.

**The σ runs.** **204** sabotages over the owned functions, each **one hunk** (checked at the time: every σ diff carried exactly one `@@`), named `G5-<n>-<function>-<class>`; classes per inventory §6b: **c** change a constant/order 93 · **b** delete a refusal/raise 87 · **d** skip a write 13 · **a** invert a guard 5 · **e** swallow an error 3 · **f** drop a lock 3. By file: `worker.py` 57, the CLI 34, `proof/verify.py` 27, `infra/migrate.py` 20, `proof/tsa.py` 16, `store/anchor.py` 13, `store/fold.py` 11, `proof/export.py` 10, `tenancy.py` 5, `store/envelope.py` 5, `store/merkle.py` 4, `infra/migrate.sh` 2. 188 in the first pass (16:00:03Z–21:33:26Z); 16 added afterwards where a G5 test's assertion class had no σ (189–204). **Run rule:** phase A = every G5 module the reverse coverage map (traced at this tree) names for the function, the static scanners that read the changed tokens, the journeys where no G5 module reaches the function, and other groups' covering modules up to 45 s of their measured wall; phase B = the named-E\* modules covering the function (by test or fixture) plus `test_full_loop_rehearsal`/`test_living_loop` when they cover it, run **iff** a G5 test outside the carve-out reddened in phase A and no named E\* was already red (51 σ ran phase B; 21 skipped it because a named E\* was already red; 132 because only carved G5 tests, or none, reddened). Every σ that reddened nothing was then run on **every** remaining traced covering module (169 more module runs, all green). In all **1,013 σ×module runs**; **165 of 204 σ reddened at least one test; 39 reddened none** (§3). Fixture-red (a class whose `setUpClass` failed) is recorded apart and never counted as signal: once (σ 188 on `test_third_party_verifier`'s class).

## 2. Dispositions

**How each verdict was reached** (doctrine §3, with §8.2's FOLD/DELETE rule, §8.3 → §8.5 / ruling 110, and the coordinator's rulings): C(T) = the owned functions the test's own body ran, from the per-test trace. "T red on σ" = T FAIL/ERROR in its module's run with σ applied, not at baseline, its class fixture standing. "E\* on σ" = the named E\* tests (other than T) that went red, or whose class fixture failed, in that σ's runs. **KEEP** = some σ reddens T and no named E\* reddens on it (the sole-witness σ listed). **FOLD / DELETE** = every σ that reddens T also reddens a named E (FOLD when T asserts something about that σ no E asserts; DELETE when not; E named). **Nothing caught** = no σ reddens T → DELETE by ruling 110 — **no test outside the carve-out ended there** (ruling 110 changed **0** final dispositions). **KEEP (§5)** = carved, the reason given, whatever the table says (the table's own reading is reported beside it). **KEEP (named E\*)** = a member of the named 171, which the table disposes other tests against.

**The first-sight carve-out, confirmed or rejected** (inventory §4d named 43 G5 tests at `cc207fd5`): **confirmed 33** — `test_proof_export` 1/1; `test_proof_verify` 7/9 (rejected: `test_a_TAIL_card_drop_with_NO_pin_passes_but_SAYS_SO`, `test_the_honest_export_WITH_the_head_pinned_is_GREEN` — each witnesses a pass, not a refusal); `test_third_party_verifier` 8/10 (rejected as a *security* carve: `test_a_pinned_head_that_MATCHES_the_chain_is_GREEN`, `test_z_the_UNTAMPERED_bundle_is_GREEN` — passes; both stay as named E\*); `test_tsa_charter` 2/3 (rejected: `test_both_captured_tokens_verify_against_the_recorded_digest`, a positive control); `test_tenancy_guard` 11/11 (four on a reading — the guard's own detector self-tests, §4); `test_migration_release` 2/6 (confirmed: the firm `…changed_applied_source…` and `…ledger_corruption…`; rejected: `…ambiguous…`, `…invalid_filenames…`, `…cr_reset…`, `…parsing_controls…`, because `infra/migrate.py:9-10` states "The schema owner and reviewed migrations are trusted"); `test_worker_seams` 2/3 (rejected: `…NAMED_directory_without_tsa_cnf…`, a missing file, not a trust question). **Rejected 10**, each then disposed by the table (all ended KEEP, or stay as named E\*). **Added by the same rule, not on the inventory's list: 31** — 19 new proof/TSA/CLI refusal and pin tests, 5 pin tests of `test_worker_seams`, `test_proof_merkle::…ANCHORED_BY_A_REAL_RFC3161_TOKEN` (the token refuses the bare root and a foreign digest), 5 of `test_terminal_organ` (a tampered or laundered proof holds the card; the seal names only a verifying checkpoint), and `test_migration_release::…gate_owner_dsn…` (the app DSN alone cannot migrate). 33 + 31 = **64 carved**.

**The security witnesses the brief asked to be named** (all KEEP by §5; each subsection carries its reason): *the signed token only* — `test_proof_verify::…WHEN_is_the_SIGNED_genTime…`, `test_third_party_verifier::…PLANTED_imprint…`, `…y_the_WHEN_is_the_SIGNED_genTime…`, `test_tsa_charter::…PLANTED_imprint…`, `…PLANTED_time…`; *exact sha256 imprint* — `test_tsa_charter::…LONGER_signed_imprint…`, `test_third_party_verifier::…LONGER_signed_imprint…`; *path one strict* — `test_tsa_charter::test_PATH_ONE_reads_the_algorithm_and_SIGNER_CRAFTED_imprints_refuse_EVERYWHERE`; *the pinned anchor* — `test_tsa_charter::…trust_anchor_is_the_PIN…`, `…chartered_ACT_resolves_its_anchor_BEFORE_any_egress`, `test_proof_verify::…ANY_checkpoint…` and `…real_export_VERIFIES…` (foreign CA), `test_third_party_verifier::…FOREIGN_authority…`, the seven pin, authority and nonce tests of `test_worker_seams`, `test_terminal_organ::…SEAL_names_only…`, `…ROOT_no_checkpoint…`; *the malformed row* — `test_proof_verify::…GARBAGE_checkpoint…`, `test_third_party_verifier::…MALFORMED…` (×4), `…GARBAGE_row…`, `…UNPRINTABLE_checkpoint_id…`; *the tenancy guard* — all 11 of `test_tenancy_guard`; plus every tamper refusal of both verifiers and of the terminal.

| module | tests at `cc207fd5` | tests now | KEEP (§5) | KEEP (named E\*) | KEEP | FOLD into E | DELETE (E named) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `test_proof_chain` | 2 | 2 | 0 | 0 | 1 | 0 | 1 |
| `test_proof_export` | 1 | 2 | 1 | 0 | 1 | 0 | 0 |
| `test_proof_merkle` | 2 | 2 | 1 | 0 | 0 | 1 | 0 |
| `test_proof_verify` | 9 | 14 | 11 | 0 | 3 | 0 | 0 |
| `test_third_party_verifier` | 10 | 21 | 17 | 2 | 2 | 0 | 0 |
| `test_tsa_charter` | 3 | 9 | 8 | 0 | 1 | 0 | 0 |
| `test_worker_seams` | 9 | 12 | 7 | 0 | 5 | 0 | 0 |
| `test_tenancy_guard` | 11 | 11 | 11 | 0 | 0 | 0 | 0 |
| `test_migration_release` | 18 | 18 | 3 | 0 | 15 | 0 | 0 |
| `test_terminal_organ` | 0 | 9 | 5 | 0 | 4 | 0 | 0 |
| **total** | 65 | 100 | **64** | **2** | **32** | **1** | **1** |

*Counts re-typed from the first copy's `dispositions.json` (lost) and checked here against the per-test assignments (`gen.py` asserts 64 / 32 / 2 / 1 / 1). In each subsection: "green although σ is in C(T)" = σ of a function T itself ran that left T green; "journey red" = the unnamed E\*-by-the-letter journey `test_living_loop::…LOOP_ENDS_AT_RESOLVED…` also went red.*

### test_proof_chain

#### `ProofChain.test_A_MULTI_EVENT_TRANSACTION_FOLDS_THE_SAME_CHAIN_EVERY_TIME` — `packages/spine/tests/test_proof_chain.py:226-321`
- **C(T)** (traced, G5-owned): `store/fold.py::_canonical`, `store/fold.py::fold_staging` · class fixture only: `store/fold.py::_Refused` · 0 functions of other groups · E\* status: not E\*.
- **T on σ — red:** 027, 028, 034, 036 · green although σ is in C(T): 029, 030, 031, 032, 033, 035, 037 · σ run with its module: 15
- **E\* on each σ that reddened T:** 027 → 7 named E\* red (test_third_party_verifier); 028 → none · journey red; 034 → 6 named E\* red (test_third_party_verifier); 036 → 6 (test_third_party_verifier)
- **Disposition: KEEP** — the only witness of σ 028 (sensitivity: the unnamed journey also reddened on σ 028; were it appended to E\*, the table would read FOLD/DELETE). σ 028 (the 0096 tiebreak reverted) reddened no named E\*; it DID redden the unnamed journey `test_living_loop::LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` (the story's order on the verified chain) — probabilistically on that σ (the coin toss this test's docstring prices at 1/10! for its own witness, `test_proof_chain.py:257-259`). Were that journey appended to E\*, the table would read FOLD/DELETE against a flaky E; this test is the deterministic witness.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_chain.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofChain.test_THE_WALK_FOLDS_INTO_A_CHAIN_THAT_RECOMPUTES` — `packages/spine/tests/test_proof_chain.py:131-188`
- **C(T)** (traced, G5-owned): `store/fold.py::_canonical`, `store/fold.py::fold_staging`, `tenancy.py::_canonical`, `tenancy.py::assert_session_tenant` · class fixture only: `store/fold.py::_Refused` · 54 functions of other groups · E\* status: not E\*.
- **T on σ — red:** 034, 036 · green although σ is in C(T): 001, 002, 003, 004, 027, 028, 029, 030, 031, 032, 033, 035, 037 · σ run with its module: 15
- **E\* on each σ that reddened T:** 034 → 6 named E\* red (test_third_party_verifier); 036 → 6 named E\* red (test_third_party_verifier)
- **Disposition: DELETE (E named; conditional on G3a)**. **DELETE, naming E = the named E\* of `test_third_party_verifier` that reddened on σ 034 and 036** (the tamper legs, the pinned-head legs, `test_z_the_UNTAMPERED_bundle_is_GREEN`). Every assertion this test makes that a G5 σ reached — prev linkage and `row_hash = sha256(prev ‖ canonical)` (`test_proof_chain.py:178-188`) — is the chain layer every verifier run makes (`proof/verify.py:325-335`; the CLI, `verifier/verify_libration_export.py:376-386`). Its other assertions (the walk's three literals in order, seq 1-3, the human in the sealed actor, `:134-172`) were reached by no G5 σ; they are claims about `notify/draft.py::assess_and_draft` and `notify/compose.py::record_approval`, whose σ are G3a's — **this DELETE is conditional on G3a's ledger showing no σ of those functions for which this test is the only witness**. (Every verifier's canonical layer recomputes the actor from the columns, `proof/verify.py:308-321`, so a sealed-actor defect in the fold would redden E too.)
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_chain.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.


### test_proof_export

#### `ProofExport.test_export_round_trips_through_a_FILE_and_a_tampered_FILE_fails` — `packages/spine/tests/test_proof_export.py:114-147`
- **C(T)** (traced, G5-owned): `proof/export.py`: `_dec`, `_enc`, `export_card`, `read_export`, `write_export`; `proof/verify.py`: `_canonical`, `_checkpoint_digest`, `_defect`, `_fail`, `_gen_time`, `_leaf`, `_merkle_root`, `_node`, `_printable`, `_token_refusal`, `verify_export` (+ its said/genexpr/lambda); `store/anchor.py`: `checkpoint_card`, `checkpoint_digest`, `local_tsa_signer` (+ `sign`), `make_query`; `store/fold.py`: `_canonical`, `fold_staging`; `store/merkle.py`: `leaf_hash`, `merkle_root`, `node_hash`; `tenancy.py`: `_canonical`, `assert_session_tenant` · class fixture only: `proof/verify.py::VerifyResult`, `store/fold.py::_Refused` · 54 functions of other groups · E\* status: not E\*.
- **T on σ — red:** 006, 007, 008, 010, 011, 017, 021, 027, 034, 036, 038, 040, 047, 063, 064, 065, 066, 067, 187, 188 · σ run with its module: 65
- **E\* on each σ that reddened T:** 006, 007, 008 → 4 named E\* each (test_third_party_verifier); 010, 011 → 3; 017 → 5; 021 → 4; 027 → 7; 034, 036 → 6; 038 → 8; 040 → none; 047 → 1 (test_full_loop_rehearsal) · journey red; 063, 064, 066, 067 → 2 (test_console_ledger, test_full_loop_rehearsal) · journey red; 065 → 1 (test_full_loop_rehearsal) · journey red; 187 → none; 188 → 12 (test_console_ledger, test_full_loop_rehearsal, test_third_party_verifier) · journey red
- **Disposition: KEEP (§5)** — proof verifier refusal: a tampered export FILE refused at `chain`; an unanchored card's export refused (export_card ValueError). The §3 table alone would say KEEP (sole σ: 040, 187); where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_export.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofExport.test_the_same_store_yields_the_same_BYTES_across_a_PHYSICAL_REORDER` — `packages/spine/tests/test_proof_export.py:149-208`
- **C(T)** (traced, G5-owned): `proof/export.py`: `_enc`, `export_card`, `write_export`; `store/anchor.py`: `checkpoint_card`, `checkpoint_digest`, `local_tsa_signer` (+ `sign`), `make_query`; `store/fold.py`: `_canonical`, `fold_staging`; `store/merkle.py`: `leaf_hash`, `merkle_root`, `node_hash`; `tenancy.py`: `_canonical`, `assert_session_tenant` · 54 functions of other groups · E\* status: not E\*.
- **T on σ — red:** 032, 042, 044, 188 · σ run with its module: 65
- **E\* on each σ that reddened T:** 032 → 11 named E\* red (test_console_dispatch, test_console_holds, test_full_loop_rehearsal, test_living_loop) · journey red; 042 → none; 044 → none; 188 → 12 (test_console_ledger, test_full_loop_rehearsal, test_third_party_verifier) · journey red
- **Disposition: KEEP** — the only witness of σ 042, 044. σ 042/044 (the export's ORDER BYs dropped, `proof/export.py:113`, `:119`) redden nothing else anywhere, the journey included: no end-to-end test exports one store twice.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_export.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.


### test_proof_merkle

#### `ProofMerkle.test_A_CARD_CHECKPOINTS_TO_A_ROOT_ANCHORED_BY_A_REAL_RFC3161_TOKEN` — `packages/spine/tests/test_proof_merkle.py:165-220`
- **C(T)** (traced, G5-owned): `store/anchor.py`: `checkpoint_card`, `checkpoint_digest`, `local_tsa_signer` (+ `sign`), `make_query`, `token_refusal`, `verify_token`; `store/fold.py`: `_canonical`, `fold_staging`; `store/merkle.py`: `leaf_hash`, `merkle_root`, `node_hash`; `tenancy.py`: `_canonical`, `assert_session_tenant` · 54 functions of other groups · E\* status: not E\*.
- **T on σ — red:** 006, 011, 013, 014, 017, 020, 021, 188 · σ run with its module: 31
- **Disposition: KEEP (§5)** — proof verifier refusal: anchor.verify_token refuses the bare root and a foreign digest (the token binds exactly the root+range digest, D-141). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_merkle.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofMerkle.test_merkle_root_matches_RFC6962_known_answers` — `packages/spine/tests/test_proof_merkle.py:146-162`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 007, 008 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** 007 → 4 named E\* red (test_third_party_verifier: TIMESTAMP tamper, pinned head MATCHES, UNANCHORED, UNTAMPERED); 008 → 4, the same
- **Disposition: FOLD into E**. **FOLD, naming E = the named E\* of `test_third_party_verifier` that reddened on σ 007 and 008.** Both σ also reddened E, but E asserts only that the producer's root and each verifier's re-derived root AGREE; this test alone asserts the root is RFC 6962's by hand-computed known answers for n = 1…5 (`test_proof_merkle.py:146-162`) — the property that lets a stranger's independent implementation agree with ours (`store/merkle.py:1-13`). Moved as a named witness into E: assert the same known answers against the stranger's own `merkle_root` (`verifier/verify_libration_export.py:175-184`), then delete this test.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_merkle.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.


### test_proof_verify

#### `ProofVerify.test_ANY_checkpoint_over_the_root_anchors_it_in_EITHER_order` — `packages/spine/tests/test_proof_verify.py:617-653`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the pinned anchor: another authority's valid token is refused and named `unverified [timestamp]`. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_a_CARD_ALIGNED_WINDOW_omitting_a_WHOLE_CARD_verifies_NOTHING` — `packages/spine/tests/test_proof_verify.py:297-361`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — proof verifier refusal at `chain` (genesis rooting). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_a_FORGED_card_merkle_LEAF_is_caught` — `packages/spine/tests/test_proof_verify.py:789-833`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — proof verifier refusal at `merkle` (leaf). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_a_GARBAGE_checkpoint_over_a_cards_root_is_NAMED_and_it_stays_GREEN` — `packages/spine/tests/test_proof_verify.py:655-688`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the malformed/garbage row: refused and named, never chosen. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_a_MID_CHAIN_WINDOW_cannot_prove_its_own_prefix` — `packages/spine/tests/test_proof_verify.py:229-295`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — proof verifier refusal at `chain` (genesis rooting). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_a_TAIL_card_drop_WITH_the_head_pinned_is_REFUSED` — `packages/spine/tests/test_proof_verify.py:379-393`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — proof verifier refusal at `truncation` (pinned head). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_a_TAIL_card_drop_with_NO_pin_passes_but_SAYS_SO` — `packages/spine/tests/test_proof_verify.py:395-403`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 006, 007, 008, 010, 011, 017, 021, 027, 029, 032, 034, 036, 063, 064, 065, 066, 067, 188, 201 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** every σ but 201 → at least one named E\* (test_third_party_verifier, test_console_ledger, test_full_loop_rehearsal); 201 → none (σ 201 reddened 2 tests of test_proof_verify and nothing in test_proof_export, test_terminal_organ, test_third_party_verifier, test_walk_join, test_console_ledger, test_full_loop_rehearsal, test_living_loop)
- **Disposition: KEEP** — the only witness of σ 201. The inventory's module-wide carve is REJECTED for this test (it witnesses a pass with a disclosure, not a refusal); the table keeps it: σ 201 (head note inverted, added for its assertion class) reddens it and no E\* — the CLI's twin is a separate implementation.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_a_card_whose_ONLY_checkpoint_is_TAMPERED_is_RED_and_NAMED` — `packages/spine/tests/test_proof_verify.py:720-740`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — proof verifier refusal at `timestamp`. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_a_real_export_VERIFIES_and_every_forgery_FAILS` — `packages/spine/tests/test_proof_verify.py:470-567`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — proof verifier refusals at every layer + the pinned CA (a foreign CA refused). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_an_export_of_ONLY_SYSTEM_EVENTS_says_it_ANCHORS_NOTHING` — `packages/spine/tests/test_proof_verify.py:423-468`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — proof verifier refusal at `coverage` (the floor's reason). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_the_EARLIEST_verifying_genTime_is_the_when_in_EITHER_order` — `packages/spine/tests/test_proof_verify.py:690-718`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 006, 008, 010, 011, 017, 027, 029, 032, 034, 036, 038, 047, 063, 064, 066, 067, 075, 081, 087, 188 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** 075, 081, 087 → no named E\*; on 075 and 087 three unnamed E\*-by-the-letter CLI tests of test_third_party_verifier (the MALFORMED and UNPRINTABLE legs, which compare both verifiers) also went red; on 081 nothing else
- **Disposition: KEEP** — the only witness of σ 075, 081, 087 · sole even against all 24 unnamed E\*-by-the-letter tests: 081. No named E\* asserts the in-tree verifier's `anchored: … at <genTime>` line; the CLI's twin (`test_y_the_EARLIEST…`, not named) checks the CLI only.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_the_WHEN_is_the_SIGNED_genTime_never_one_PLANTED_in_the_status` — `packages/spine/tests/test_proof_verify.py:742-787`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the signed token only (a planted unsigned time is not reported). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_the_honest_export_WITH_the_head_pinned_is_GREEN` — `packages/spine/tests/test_proof_verify.py:416-421`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 006, 007, 008, 010, 011, 017, 021, 027, 029, 032, 034, 036, 063, 064, 065, 066, 067, 188, 201 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** as the test above: 201 → none
- **Disposition: KEEP** — the only witness of σ 201. The inventory's carve is REJECTED (a pass, not a refusal; its positive leg is also asserted inside the carved `test_a_TAIL_card_drop_WITH_the_head_pinned_is_REFUSED`, `test_proof_verify.py:386-387`); the table keeps it on σ 201 alone — its distinct assertion is the verdict's `head pinned and reached` wording (`proof/verify.py:434-441`).
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProofVerify.test_the_signed_seq_range_is_unforgeable` — `packages/spine/tests/test_proof_verify.py:405-414`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — proof verifier refusal at `timestamp` (relabelled range). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_proof_verify.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.


### test_third_party_verifier

#### `TheStandaloneVerifier.test_a_CANONICAL_tamper_is_refused_by_name` — `packages/spine/tests/test_third_party_verifier.py:214-219`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: named E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — published verifier refusal (canonical); AC-12 tamper family; AC-1 separate-process verifier. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_a_CHAIN_tamper_is_refused_by_name` — `packages/spine/tests/test_third_party_verifier.py:221-227`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: named E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — published verifier refusal (chain); AC-12. The §3 table alone would say FOLD/DELETE; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_a_LONGER_signed_imprint_holding_the_digest_is_REFUSED_on_the_ESS_path` — `packages/spine/tests/test_third_party_verifier.py:302-347`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — exact sha256 imprint (composed path). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_a_MALFORMED_row_beside_a_good_one_is_NAMED_and_the_verdict_is_the_good_ones` — `packages/spine/tests/test_third_party_verifier.py:438-462`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the malformed row: named, never anchoring. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_a_MALFORMED_row_of_EVERY_class_is_NAMED_and_both_verifiers_AGREE` — `packages/spine/tests/test_third_party_verifier.py:464-484`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the malformed row: every class named by both verifiers. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_a_MALFORMED_seq_range_is_UNUSABLE_not_a_crash` — `packages/spine/tests/test_third_party_verifier.py:404-413`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: named E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the malformed row: UNUSABLE, never a crash (the stranger's boundary). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_a_MERKLE_tamper_is_refused_by_name` — `packages/spine/tests/test_third_party_verifier.py:229-236`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: named E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — published verifier refusal (merkle); AC-12. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_a_PLANTED_imprint_in_the_replys_status_is_REFUSED_on_the_ESS_path` — `packages/spine/tests/test_third_party_verifier.py:262-300`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the signed token only (planted imprint refused). The §3 table alone would say FOLD/DELETE; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_a_TIMESTAMP_tamper_is_refused_by_name` — `packages/spine/tests/test_third_party_verifier.py:238-260`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: named E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — published verifier refusal (timestamp); AC-12. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_a_bundle_whose_EVERY_row_is_MALFORMED_is_UNUSABLE_in_both` — `packages/spine/tests/test_third_party_verifier.py:486-517`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the malformed row: all-malformed is UNUSABLE in both verifiers. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_a_pinned_head_NOT_REACHED_is_refused_as_truncation` — `packages/spine/tests/test_third_party_verifier.py:397-402`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: named E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — published verifier refusal (truncation, pinned head); AC-12. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_a_pinned_head_that_MATCHES_the_chain_is_GREEN` — `packages/spine/tests/test_third_party_verifier.py:392-395`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: named E\*.
- **T on σ — red:** 006, 007, 008, 010, 011, 017, 021, 027, 034, 036, 038, 093, 094, 095, 096, 097, 202 · fixture-red (not signal): 188 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** every one reddened at least one named E\*
- **Disposition: KEEP (named E*)**. A named E\* member (inventory §3b): the §3 table disposes other tests against E\*, not E\* itself. The inventory's module-wide *security* carve is REJECTED for it (it witnesses a pass); it stays as E\*. (Its red on σ 202 is by its assertion — the only CLI test that asserts the pinned note; the test id of σ 202's one red test was in the lost scratch.)
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_an_UNANCHORED_event_is_refused_by_name` — `packages/spine/tests/test_third_party_verifier.py:349-376`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: named E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — published verifier refusal (coverage); AC-12. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_an_UNPRINTABLE_checkpoint_id_forges_no_line_and_UNUSABLE_stays_ONE` — `packages/spine/tests/test_third_party_verifier.py:519-580`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the malformed row: an unprintable id forges no verdict line (output injection refused). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_y_a_FOREIGN_authority_beside_the_pinned_one_is_GREEN_either_order` — `packages/spine/tests/test_third_party_verifier.py:608-634`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the pinned anchor: the foreign authority's token refused and named. The §3 table alone would say FOLD/DELETE; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_y_a_GARBAGE_row_over_the_cards_root_is_NAMED_and_it_stays_GREEN` — `packages/spine/tests/test_third_party_verifier.py:636-666`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the malformed/garbage row: refused and named. The §3 table alone would say FOLD/DELETE; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_y_an_openssl_NOT_3x_is_UNUSABLE_and_SAYS_so_before_reading_anything` — `packages/spine/tests/test_third_party_verifier.py:720-774`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **T on σ — red:** 006, 007, 008, 010, 011, 017, 021, 027, 034, 036, 038, 093, 094, 095, 096, 097, 117 · fixture-red (not signal): 188 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** on 117 no named E\*
- **Disposition: KEEP** — the only witness of σ 117. Not carved: the refusal is of the stranger's toolchain (LibreSSL, 1.1.1), an honesty of the verdict rather than a security boundary; σ 117 reaches it alone.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_y_the_EARLIEST_verifying_genTime_is_the_when_in_EITHER_order` — `packages/spine/tests/test_third_party_verifier.py:668-689`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **T on σ — red:** 006, 007, 008, 010, 011, 017, 021, 027, 034, 036, 038, 093, 094, 095, 096, 097, 113, 116 · fixture-red (not signal): 188 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** on 113 no named E\*
- **Disposition: KEEP** — the only witness of σ 113. Not carved (the reported time, not a refusal); σ 113 (the CLI's `min`→`max`) reaches it alone.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_y_the_WHEN_is_the_SIGNED_genTime_never_one_PLANTED_in_the_status` — `packages/spine/tests/test_third_party_verifier.py:691-718`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the signed token only (planted time). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_z_the_UNTAMPERED_bundle_is_GREEN` — `packages/spine/tests/test_third_party_verifier.py:777-780`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: named E\*.
- **T on σ — red:** 006, 007, 008, 010, 011, 017, 021, 027, 034, 036, 038, 093, 094, 095, 096, 097 · fixture-red (not signal): 188 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** every one reddened at least one named E\*
- **Disposition: KEEP (named E*)**. A named E\* member; the AC-1 separate-process leg (inventory §4c). The security carve is REJECTED (a pass); it stays as E\*. At this tree it is no longer the only separate-process GREEN: `test_living_loop::LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` hands the console-served export to the same CLI (`test_living_loop.py:2547-2562`).
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheStandaloneVerifier.test_z_the_tool_imports_NO_libration_code` — `packages/spine/tests/test_third_party_verifier.py:782-801`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the published verifier's trust boundary (its audit surface: stdlib + openssl only) — a reading, see §4. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence. σ 186 (one stdlib import added to the tool) reddens it: an AST check of the published tool, not a run of it; carved as the verifier's trust boundary (a verifier that imports producer code can be subverted by it) — a reading, named in §4.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_third_party_verifier.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.


### test_tsa_charter

#### `TheTsaCharterHolds.test_PATH_ONE_reads_the_algorithm_and_SIGNER_CRAFTED_imprints_refuse_EVERYWHERE` — `packages/spine/tests/test_tsa_charter.py:353-473`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — path one strict + exact sha256 imprint on all four readers. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tsa_charter.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTsaCharterHolds.test_a_LONGER_signed_imprint_holding_the_digest_refuses_composed` — `packages/spine/tests/test_tsa_charter.py:317-351`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — exact sha256 imprint (composed path). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tsa_charter.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTsaCharterHolds.test_a_PLANTED_imprint_in_the_status_refuses_on_the_composed_path` — `packages/spine/tests/test_tsa_charter.py:259-294`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the signed token only. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tsa_charter.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTsaCharterHolds.test_a_PLANTED_time_in_the_status_changes_nothing_verify_says` — `packages/spine/tests/test_tsa_charter.py:296-315`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the signed token only (unsigned status changes nothing). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tsa_charter.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTsaCharterHolds.test_a_wrong_digest_refuses_on_both_tokens` — `packages/spine/tests/test_tsa_charter.py:252-257`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — token verifier refusal (wrong digest). The §3 table alone would say nothing caught; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tsa_charter.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTsaCharterHolds.test_both_captured_tokens_verify_against_the_recorded_digest` — `packages/spine/tests/test_tsa_charter.py:236-250`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 203 · green although σ is in C(T): 049, 050, 051, 052, 053, 056, 057, 058, 059, 060 (first set) · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** on 203 no named E\*
- **Disposition: KEEP** — the only witness of σ 203. The inventory's module-wide carve is REJECTED (a positive control over the recorded captures, `evals/records/tsa/`); the first σ set left it green, so σ 203 (path one's algorithm check inverted) was added for its assertion class and reddens it; no end-to-end test reads the chartered captures or runs `proof/tsa.py::verify`.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tsa_charter.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTsaCharterHolds.test_the_chartered_ACT_resolves_its_anchor_BEFORE_any_egress` — `packages/spine/tests/test_tsa_charter.py:597-653`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the egress boundary: no pinned anchor, no egress (P-2d). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tsa_charter.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTsaCharterHolds.test_the_trust_anchor_is_the_PIN_never_the_system_bundle` — `packages/spine/tests/test_tsa_charter.py:475-595`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the pinned anchor (never the system bundle). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tsa_charter.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTsaCharterHolds.test_the_verifier_refuses_garbage_and_emptiness` — `packages/spine/tests/test_tsa_charter.py:224-234`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — token verifier refusal (garbage, empty). The §3 table alone would say nothing caught; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tsa_charter.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.


### test_worker_seams

#### `AssembleSigner.test_UNSET_is_unconfigured_and_NAMES_the_variable` — `packages/spine/tests/test_worker_seams.py:90-96`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 204 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** on 204 no named E\*
- **Disposition: KEEP** — the only witness of σ 204. Nothing caught by the first σ set; σ 204 (an EMPTY `SPINE_LOCAL_TSA_DIR` no longer reads as unset, `worker.py:1886-1887`) was added for its second assertion class and reddens it alone.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `AssembleSigner.test_a_BROKEN_authority_refuses_BEFORE_any_connection` — `packages/spine/tests/test_worker_seams.py:204-231`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the pinned anchor: another authority's pin refuses the boot before any connection. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `AssembleSigner.test_a_LOCAL_TSA_signs_a_token_its_own_CA_verifies` — `packages/spine/tests/test_worker_seams.py:98-116`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 011, 013, 014, 016, 188 · green although σ is in C(T): 012, 015 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** 013, 014 → no named E\*; two unnamed E\*-by-the-letter tests of test_terminal_organ (ROOT_no_checkpoint, SEAL_names_only) also went red; 016 → none
- **Disposition: KEEP** — the only witness of σ 013, 014, 016 · sole even against all 24 unnamed E\*-by-the-letter tests: 016
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `AssembleSigner.test_a_NAMED_authority_that_CANNOT_SIGN_REFUSES_the_boot` — `packages/spine/tests/test_worker_seams.py:134-163`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the pinned anchor: a foreign ca.crt refuses the trial token. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `AssembleSigner.test_a_NAMED_directory_without_tsa_cnf_REFUSES_the_boot` — `packages/spine/tests/test_worker_seams.py:118-132`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 166 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** on 166 no named E\*
- **Disposition: KEEP** — the only witness of σ 166. The inventory's candidate carve is REJECTED (a missing configuration file, not a trust question); the table keeps it on σ 166.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `AssembleSigner.test_a_REPLY_verifies_against_ITS_OWN_query_only` — `packages/spine/tests/test_worker_seams.py:233-241`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — token verifier refusal: a reply to another query (nonce) refused. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `AssembleSigner.test_the_PIN_is_read_at_boot_and_REFUSES_what_it_does_not_verify` — `packages/spine/tests/test_worker_seams.py:165-202`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the pinned anchor (garbage/foreign pin refuses the boot). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProcessEntryAnchors.test_ANOTHER_ca_alone_after_boot_is_NOT_trusted_the_PIN_is` — `packages/spine/tests/test_worker_seams.py:374-393`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the pinned anchor (a swapped ca.crt is not trusted). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProcessEntryAnchors.test_ANOTHER_signer_after_boot_stores_NOTHING_until_restored` — `packages/spine/tests/test_worker_seams.py:360-362`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the pinned anchor (a swapped signer's tokens refused, nothing stored). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProcessEntryAnchors.test_a_WHOLE_other_authority_after_boot_stores_NOTHING_until_restored` — `packages/spine/tests/test_worker_seams.py:364-372`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the pinned anchor (a swapped whole authority refused). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProcessEntryAnchors.test_the_BOOT_says_WHICH_authority_is_PINNED` — `packages/spine/tests/test_worker_seams.py:395-426`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 011, 120, 121, 163, 172, 174, 175, 188 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** on 121, 163, 172, 174, 175 no named E\*
- **Disposition: KEEP** — the only witness of σ 121, 163, 172, 174, 175
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `ProcessEntryAnchors.test_the_PROCESS_ENTRY_anchors_with_the_local_TSA_and_SAYS_when_not` — `packages/spine/tests/test_worker_seams.py:275-304`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 011, 120, 121, 139, 140, 163, 172, 188 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** on 121, 163, 172 no named E\*
- **Disposition: KEEP** — the only witness of σ 121, 163, 172
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_worker_seams.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.


### test_tenancy_guard

#### `CensusDetectionTest.test_a_param_form_tenant_filter_is_a_subject_the_prose_match_MISSED` — `packages/spine/tests/test_tenancy_guard.py:723-740`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the tenancy guard's own red witness (a self-test of the test module's detector `_reads_tenant_scoped_set`) — a reading: inventory §7c.2 says such controls belong to the guard they certify; the guard is carved (privacy boundary). Overruled, ruling 110 makes it DELETE (nothing caught). The §3 table alone would say nothing caught; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tenancy_guard.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `CensusDetectionTest.test_the_literal_in_a_DOCSTRING_ALONE_is_NOT_a_subject` — `packages/spine/tests/test_tenancy_guard.py:742-757`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the tenancy guard's own red witness (a self-test of the test module's detector `_reads_tenant_scoped_set`) — a reading: inventory §7c.2 says such controls belong to the guard they certify; the guard is carved (privacy boundary). Overruled, ruling 110 makes it DELETE (nothing caught). The §3 table alone would say nothing caught; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tenancy_guard.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TenancyGuard.test_AN_UNSET_CONTEXT_REFUSES_AND_A_MATCHING_ONE_PASSES` — `packages/spine/tests/test_tenancy_guard.py:278-299`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the tenancy guard (unset and mismatched tenant refused). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tenancy_guard.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TenancyGuard.test_A_NON_CANONICAL_UUID_IS_THE_SAME_TENANT` — `packages/spine/tests/test_tenancy_guard.py:301-336`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the tenancy guard (canonical compare; a different tenant still differs). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tenancy_guard.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TenancyGuard.test_EVERY_SET_COMPUTING_READER_CALLS_THE_ONE_GUARD` — `packages/spine/tests/test_tenancy_guard.py:537-601`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the tenancy guard's census (every set reader calls it). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tenancy_guard.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TenancyGuard.test_NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW` — `packages/spine/tests/test_tenancy_guard.py:682-712`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the tenancy guard (one referee). The §3 table alone would say nothing caught; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tenancy_guard.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TenancyGuard.test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED` — `packages/spine/tests/test_tenancy_guard.py:603-639`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — tenancy/RLS privacy boundary (tooth two). The §3 table alone would say nothing caught; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tenancy_guard.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TenancyGuard.test_THE_HOLE_IS_REAL_FOR_A_ROLE_THAT_IS_NOT_A_SUPERUSER` — `packages/spine/tests/test_tenancy_guard.py:338-384`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — tenancy/RLS privacy boundary (measured on a NOSUPERUSER role). The §3 table alone would say nothing caught; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tenancy_guard.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TenancyGuard.test_THE_REFUSAL_TELLS_A_BYPASSING_CONNECTION_THE_OPPOSITE` — `packages/spine/tests/test_tenancy_guard.py:386-501`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the tenancy guard's refusal on a bypassing connection. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tenancy_guard.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TenancyGuard.test_THE_SEAL_REJECTS_THE_NEGATION_A_SUBSTRING_CHECK_ACCEPTS` — `packages/spine/tests/test_tenancy_guard.py:503-534`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the tenancy guard's own red witness (a self-test of the test module's detector `_states_the_non_binding_case`) — a reading: inventory §7c.2 says such controls belong to the guard they certify; the guard is carved (privacy boundary). Overruled, ruling 110 makes it DELETE (nothing caught). The §3 table alone would say nothing caught; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tenancy_guard.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TenancyGuard.test_TOOTH_TWO_actually_BITES` — `packages/spine/tests/test_tenancy_guard.py:641-680`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the tenancy guard's own red witness (a self-test of the test module's detector `_unscoped_statements`) — a reading: inventory §7c.2 says such controls belong to the guard they certify; the guard is carved (privacy boundary). Overruled, ruling 110 makes it DELETE (nothing caught). The §3 table alone would say nothing caught; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_tenancy_guard.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.


### test_migration_release

#### `MigrationReleaseTests.test_ambiguous_existing_schema_and_empty_ledger_refuse` — `packages/spine/tests/test_migration_release.py:322-330`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 191 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 191. The inventory's candidate carve is REJECTED: `infra/migrate.py:9-10` states the threat model — "The schema owner and reviewed migrations are trusted" — so these envelope refusals are correctness guards, not security refusals. The table keeps it: no E\* runs `infra/migrate.*` at all.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_changed_applied_source_refuses_without_rewriting_history` — `packages/spine/tests/test_migration_release.py:292-299`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 191 (among others; σ 191 reddened 9 tests of the module) · the full σ list run with its module (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — append-only history: a changed applied migration refused, the ledger unrewritten. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_client_death_before_and_after_commit_preserves_recoverable_prefix` — `packages/spine/tests/test_migration_release.py:372-407`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 183, 193 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 183, 193
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_cr_reset_and_unicode_escape_boundary_failures_refuse_before_connection` — `packages/spine/tests/test_migration_release.py:461-477`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 194, 195 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 194, 195. The inventory's candidate carve is REJECTED: `infra/migrate.py:9-10` states the threat model — "The schema owner and reviewed migrations are trusted" — so these envelope refusals are correctness guards, not security refusals. The table keeps it: no E\* runs `infra/migrate.*` at all.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_current_corpus_bootstrap_and_unchanged_repeat` — `packages/spine/tests/test_migration_release.py:264-279`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 193, 197 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 193, 197
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_encoded_direct_parsing_control_cannot_escape_transaction` — `packages/spine/tests/test_migration_release.py:500-509`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 196 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 196
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_failed_pending_transaction_rolls_back_and_retries` — `packages/spine/tests/test_migration_release.py:332-343`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 191, 193 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 191, 193
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_gate_owner_dsn_and_connection_failure` — `packages/spine/tests/test_migration_release.py:428-434`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** none · green although σ is in C(T): 185, 199, 200 (each leaves the other refusal layer standing)
- **Disposition: KEEP (§5)** — privilege boundary: without the gate word or the owner DSN the app DSN alone cannot migrate (D-116 Q8); added by the rule, not on the inventory's list — a reading, see §4. The §3 table alone would say nothing caught; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence. **No single-hunk σ reddens it**: the gate word and the owner DSN are each refused twice — by `infra/migrate.sh:41-54` and again by `infra/migrate.py:251-254` — so σ 185, 199 and 200 each leave the other layer standing (§3). By ruling 110 it would be DELETE (nothing caught); it is carved, so KEEP — the §5 reading is mine and is named in §4.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_hash_binds_executed_capture_when_source_changes_after_capture` — `packages/spine/tests/test_migration_release.py:409-417`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 181, 191 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 181, 191
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_invalid_filenames_and_transaction_envelopes_refuse_before_connection` — `packages/spine/tests/test_migration_release.py:436-459`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 179, 180 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 179, 180. The inventory's candidate carve is REJECTED: `infra/migrate.py:9-10` states the threat model — "The schema owner and reviewed migrations are trusted" — so these envelope refusals are correctness guards, not security refusals. The table keeps it: no E\* runs `infra/migrate.*` at all.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_ledger_corruption_refuses_before_pending_effect` — `packages/spine/tests/test_migration_release.py:301-320`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 181, 191 · the full σ list run with its module (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — append-only history: a changed, placeholder, deleted or unknown ledger row refused before any pending effect. The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_parser_defaults_are_bound_with_utf8_and_real_escape_strings` — `packages/spine/tests/test_migration_release.py:511-519`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 192, 198 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 192, 198
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_parsing_controls_refuse_and_non_utf8_server_is_not_accepted` — `packages/spine/tests/test_migration_release.py:479-498`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 184, 191, 195 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 184, 191, 195. The inventory's candidate carve is REJECTED: `infra/migrate.py:9-10` states the threat model — "The schema owner and reviewed migrations are trusted" — so these envelope refusals are correctness guards, not security refusals. The table keeps it: no E\* runs `infra/migrate.*` at all.
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_pending_suffix_runs_once` — `packages/spine/tests/test_migration_release.py:281-290`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 193 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 193
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_quoted_unicode_comments_crlf_and_escape_strings_preserve_values_and_hash` — `packages/spine/tests/test_migration_release.py:521-539`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 194, 197, 198 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 194, 197, 198
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_required_final_query_failure_is_failure_then_honest_repeat` — `packages/spine/tests/test_migration_release.py:419-426`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 191, 193 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 191, 193
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_session_lock_excludes_contenders_before_and_between_commits` — `packages/spine/tests/test_migration_release.py:353-370`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 182, 191, 193 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 182, 191, 193
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `MigrationReleaseTests.test_wrong_self_record_rolls_back_effect_and_stops_suffix` — `packages/spine/tests/test_migration_release.py:345-351`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 191 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** none: no E\* runs `infra/migrate.*`
- **Disposition: KEEP** — the only witness of σ 191
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_migration_release.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.


### test_terminal_organ

#### `TheTerminalHolds.test_EVERY_CLAUSE_the_guards_read_OFF_THE_ROWS_holds_its_card` — `packages/spine/tests/test_terminal_organ.py:348-394`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **T on σ — red:** 006, 008, 010, 017, 027, 034, 036, 038, 047, 063, 064, 066, 067, 120, 139, 141, 142, 147, 149 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** 141, 142 → none; 147, 149 → no named E\*, but another unnamed E\*-by-the-letter test of this module (OPEN_CLOCK / HELD) also went red
- **Disposition: KEEP** — the only witness of σ 141, 142, 147, 149 · sole even against all 24 unnamed E\*-by-the-letter tests: 141, 142
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_terminal_organ.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTerminalHolds.test_a_FLIPPED_BYTE_in_a_stored_token_HOLDS_the_card_and_NAMES_the_layer` — `packages/spine/tests/test_terminal_organ.py:212-238`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **T on σ — red:** 006, 008, 017, 027, 029, 034, 036, 038, 047, 063, 064, 066, 073, 085, 120, 138, 139, 148, 187 · σ run with its module: 98
- **Disposition: KEEP (§5)** — proof refusal at the terminal (a tampered token holds the card; no seal). The §3 table alone would say KEEP (sole σ: 073, 085, 148, 187); where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_terminal_organ.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTerminalHolds.test_a_HELD_card_is_NOT_RE_ANCHORED_beat_after_beat` — `packages/spine/tests/test_terminal_organ.py:323-346`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **T on σ — red:** 006, 008, 010, 017, 027, 029, 034, 036, 038, 047, 063, 064, 066, 067, 120, 138, 139, 149, 151 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** on 149, 151 no named E\*
- **Disposition: KEEP** — the only witness of σ 149, 151 (sensitivity: the unnamed journey also reddened on σ 151; on the rest it did not) · sole even against all 24 unnamed E\*-by-the-letter tests: none
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_terminal_organ.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTerminalHolds.test_a_HOLD_carries_ONLY_ITS_OWN_LINES_and_a_STRAY_ROW_is_REPORTED` — `packages/spine/tests/test_terminal_organ.py:519-561`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: not E\*.
- **T on σ — red:** 038, 120, 139, 148, 150, 151 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** on 148, 150, 151 no named E\*
- **Disposition: KEEP** — the only witness of σ 148, 150, 151 (sensitivity: the unnamed journey also reddened on σ 151; on the rest it did not) · sole even against all 24 unnamed E\*-by-the-letter tests: 150
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_terminal_organ.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTerminalHolds.test_a_REWRITTEN_TAIL_EVENT_with_its_leaf_HOLDS_at_merkle` — `packages/spine/tests/test_terminal_organ.py:269-321`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — proof refusal at the terminal (a rewritten tail event holds at merkle). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_terminal_organ.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTerminalHolds.test_a_ROOT_no_checkpoint_over_VERIFIES_HOLDS_at_seal_IN_WORDS` — `packages/spine/tests/test_terminal_organ.py:484-517`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the pinned anchor (no verifying checkpoint, no seal). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_terminal_organ.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTerminalHolds.test_an_OPEN_CLOCK_keeps_the_card_ACTIVE_until_a_human_answers_it` — `packages/spine/tests/test_terminal_organ.py:396-424`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **T on σ — red:** 006, 008, 010, 017, 027, 034, 036, 038, 047, 063, 064, 066, 067, 120, 139, 147, 151 · the full σ list run with its module (in the lost scratch; not re-derived)
- **E\* on each σ that reddened T:** on 147, 151 no named E\*
- **Disposition: KEEP** — the only witness of σ 147, 151 (sensitivity: the unnamed journey also reddened on σ 151; on the rest it did not) · sole even against all 24 unnamed E\*-by-the-letter tests: none
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_terminal_organ.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTerminalHolds.test_the_CARDS_OWN_TOKEN_flipped_HOLDS_it_and_ANCHORS_NOTHING` — `packages/spine/tests/test_terminal_organ.py:240-267`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — proof refusal at the terminal (no laundering re-anchor). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_terminal_organ.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

#### `TheTerminalHolds.test_the_SEAL_names_only_a_checkpoint_that_VERIFIES_in_either_order` — `packages/spine/tests/test_terminal_organ.py:426-482`
- **C(T)** (traced, G5-owned): (in the lost scratch; not re-derived) · E\* status: E\* by §2's letter at this tree, not named.
- **σ list · T on σ:** (in the lost scratch; not re-derived)
- **Disposition: KEEP (§5)** — the pinned anchor (the seal names only a verifying checkpoint). The §3 table alone would say KEEP; where no G5 test outside the carve-out reddened, the E\* modules outside phase A were not run, so that reading is phase-A evidence
- *Citations:* σ diffs were `scratchpad/4520/sigma/G5-<n>-….diff`, T's run lines `sigma/<σ>/test_terminal_organ.json` (+`.log`), E\* run lines `sigma/<σ>/<E module>.json` — **lost in the reboot**; each was produced by `SPINE_TEST_WORKER=4520 python3 run_tests.py <out> <module>` from the worktree root with σ applied (`sab.py`). The σ is re-typed in the appendix; the product line it touched is cited there or in §3.

## 3. Unwitnessed functions

Definition: a σ is **uncaught** when, applied alone, it reddened no test in **any** module the trace at this tree names as running its function (every covering module was run for these), nor the static scanners that read its tokens. **39 of the 204 σ are uncaught.** A function is **unwitnessed** when every σ of it is uncaught; **partly witnessed** when some are. (The σ diffs were `sigma/G5-<n>-….diff`, lost in the reboot; each σ is re-typed in the appendix.)

**Security- or person-relevant, first** (my reading of which matter; each a one-hunk change the whole suite accepts):
- **σ 004 — `tenancy.py::assert_session_tenant`: an unreadable `app.tenant_id` is swallowed and the guard returns** (`tenancy.py:87-101` → `return`). Run on all 67 covering modules: green. The guard's refusal of a malformed tenant context has no witness (its unset and mismatched refusals do: σ 002/003).
- **σ 005 — `tenancy.py::session_tenant`: an unset context is no longer refused** (`tenancy.py:144-148`); all 4 covering modules green.
- **σ 126 / σ 135 — `worker.py::_understand` / `_route_ratified`: `safety_adjacent` dropped to `False` on the way to the notice** (`worker.py:645`, `:996`) — the drop the code's own comments say "un-reaches exactly the person the carve-out exists for" (`worker.py:986-990`). Green everywhere: the only beat that drafts from the pipeline scripts `safety_adjacent: False` (`test_living_loop.py:183`).
- **σ 153 — `worker.py::_terminal`: `export_sha256` sealed as the hash of nothing** (`worker.py:1307`). The journey asserts only its hex shape (`test_living_loop.py:2530`); nothing binds the sealed hash to the bytes the route serves.
- **σ 109 / σ 108 — the stranger's CLI: its prev-linkage (genesis-rooting) check, or its `row_hash` recompute, removed** (`verifier/verify_libration_export.py:379-385`). Each alone is caught by the other on every tamper the tests drive; **no test hands the CLI a windowed or card-aligned bundle**, so the published verifier's genesis-rooting leg has no witness (the in-tree verifier's has: `test_proof_verify::…MID_CHAIN…`, `…CARD_ALIGNED…`, σ 077).
- **σ 052 / σ 098 — `proof/tsa.py::_signed_imprint` and the CLI's `signed_imprint` read the reply's `-text` instead of the signed token's (`-token_out` dropped)** (`proof/tsa.py:106-108`, `verifier/verify_libration_export.py:207-209`). The planted-status witnesses plant rows without a `Message data:` header, so the anchored parse alone refuses them; the `-token_out` half of the P-2 cure is unwitnessed in both tools.
- **σ 119 — the CLI: a `--ca` path that is no file is no longer `UNUSABLE`** (`verifier/verify_libration_export.py:526-529`); **σ 088 — the CLI decodes base64 without validation** (`:126`); **σ 039 — `proof/export.py::_dec` likewise** (`:65`).
- **σ 086 — `proof/verify.py::verify_export`: a card with no verifying anchor always reports `timestamp`** (`:414-420`): the `merkle` "no signed seq range" branch is unwitnessed.
- **σ 145 — `worker.py::_checkpoint_over`: candidates walked oldest-first** (`:1201`): which verifying checkpoint the seal names, when several verify, is unwitnessed. **σ 143 / σ 033 — the `FOR UPDATE` locks of `_real_state` (`worker.py:1161`) and `fold_staging` (`store/fold.py:234`) dropped**: no concurrent test exists.
- **σ 199 / σ 200 / σ 185 — the gated release word and the owner DSN are refused twice** (`infra/migrate.sh:41-54` and `infra/migrate.py:251-254`); removing either layer alone is invisible, so `test_gate_owner_dsn_and_connection_failure` witnesses only the pair.

**Unwitnessed functions (every σ uncaught) — 14:** `infra/migrate.sh` gate 1 (σ 199) and gate 2 (σ 200); `proof/export.py::_dec` (039), `::write_export` (045, key order of the file); `proof/tsa.py::make_query` (054, `-cert`), `::stamp` (055, content type) — the chartered act's egress is never exercised past the recorder, by design; `tenancy.py::session_tenant` (005); `worker.py::_install_signal_handlers` (173), `::_log_beat` (171), `::_pending_items` (130, the rail's `side_effect_type` filter), `::_sweep` (157, the refused count), `::_taxonomy_release_in_force` (159, newest release), `::beat` (156, the terminal's seam without a signer); the CLI's `b64` (088).

**Partly witnessed (≥1 σ uncaught) — 21:** `infra/migrate.py::main` (185), `::script` (189, 190 — the ambiguous-history refusals, each redundant with a later failure), `::statements` (176 NUL, 177 backslash, 178 a *quoted* parsing control — the last two redundant with other refusals); `proof/export.py::export_card` (041, the card-has-no-events refusal); `proof/tsa.py::_signed_imprint` (052); `proof/verify.py::verify_export` (086); `store/anchor.py::checkpoint_card` (018, the no-events refusal); `store/fold.py::fold_staging` (033); `store/merkle.py::merkle_root` (009, the empty-leaves refusal); `tenancy.py::assert_session_tenant` (004); `worker.py::_checkpoint_over` (145), `::_draft_work_orders` (137, `in_flight` never counted), `::_pending_cards` (122, organ 1's tiebreak), `::_real_state` (143), `::_route_ratified` (135), `::_terminal` (153), `::_understand` (126), `::assemble_understanding` (165, `reasoning_effort`); the CLI's `main` (119), `signed_imprint` (098), `verify_export` (108, 109).

**Owned functions with no σ:** 1 — `worker.py::_install_signal_handlers.<locals>._handler` (the SIGTERM handler; no test runs it, so no σ of it could be observed).

## 4. UNDECIDED

**None by the table.** After ruling 110 (§8.5) no G5 test outside the carve-out is "nothing caught": every one is reddened alone by at least one σ, or folds/deletes into a named E. **Changed by ruling 110: 0 final dispositions.** At interim points of the run up to 13 tests read "nothing caught" (before the worker σ and σ 189–204 ran); each then acquired a σ that reddens it, so none became DELETE. Ten carved tests are reached by no single-hunk σ (item 2); ruling 110 leaves the carve-out untouched, so they stay KEEP (§5) and are named here.

Readings the orchestrator should confirm, because a disposition rests on them:
1. **The four detector self-tests of `test_tenancy_guard`** — `…THE_SEAL_REJECTS_THE_NEGATION_A_SUBSTRING_CHECK_ACCEPTS`, `…TOOTH_TWO_actually_BITES`, `CensusDetectionTest.test_a_param_form_tenant_filter_is_a_subject_the_prose_match_MISSED`, `…the_literal_in_a_DOCSTRING_ALONE_is_NOT_a_subject` — test the test module's own detectors (`test_tenancy_guard.py:35-87`, `:124-147`, `:228-262`); no product σ can reach them. I carved them as the carved census guard's only red witnesses (inventory §7c.2: "they belong to the guard they certify"). **Overruled, ruling 110 makes them DELETE (nothing caught).**
2. **Carved tests no single-hunk σ reached** (KEEP by §5 either way): the four above; `test_tenancy_guard::…NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW`, `…NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED` (static scans; their σ would add code, not change it), `…THE_HOLE_IS_REAL_FOR_A_ROLE_THAT_IS_NOT_A_SUPERUSER` (its subject is RLS in SQL — G6's); `test_tsa_charter::…wrong_digest_refuses_on_both_tokens`, `…refuses_garbage_and_emptiness` (both verification paths refuse independently); `test_migration_release::…gate_owner_dsn…` (two layers, §3).
3. **Two carve-outs on my reading:** `test_migration_release::…gate_owner_dsn_and_connection_failure` (a privilege boundary: the app DSN alone cannot migrate, D-116 Q8) and `test_third_party_verifier::test_z_the_tool_imports_NO_libration_code` (the published verifier's independence from the producers it checks).
4. **The 24 unnamed E\*.** At this tree 24 tests are E\* by §2's letter and not named (§0); the dispositions use the named 171. For G5 this matters for `test_proof_chain::…A_MULTI_EVENT…` (its sole σ 028 also reddens the unnamed journey, probabilistically), for the four non-carved `test_terminal_organ` tests (the journey reddens on σ 151; other terminal tests — themselves unnamed E\* — redden on σ 147/149), for `test_proof_verify::…EARLIEST…` (σ 075/087 also redden unnamed CLI tests) and `test_worker_seams::…LOCAL_TSA…` (σ 013/014 also redden unnamed terminal tests). If these are appended to E\*, those tests become E\* members or FOLD/DELETE against them, per test.
5. **`test_proof_chain::…THE_WALK_FOLDS…` DELETE is conditional** on G3a's ledger: its C(T) includes `notify/draft.py::assess_and_draft` and `notify/compose.py::record_approval`, whose σ are theirs.

## 5. What a batch would remove

- **DELETE, E named — 1 test:** `test_proof_chain::ProofChain.test_THE_WALK_FOLDS_INTO_A_CHAIN_THAT_RECOMPUTES` (`test_proof_chain.py:131-188`; E = the named E\* of `test_third_party_verifier` that redden on σ 034/036), conditional on G3a (§4.5).
- **FOLD into E — 1 test:** `test_proof_merkle::ProofMerkle.test_merkle_root_matches_RFC6962_known_answers` (`test_proof_merkle.py:146-162`): its RFC 6962 known answers (n = 1…5) move into `test_third_party_verifier` as a named witness asserted against the CLI's own `merkle_root` (`verifier/verify_libration_export.py:175-184`), then the test is deleted.
- **No module disappears** (each keeps a KEEP test), so no sealed edit is needed (`evals/statespec_shards.py:155-156` names neither module in HEAVY; `evals/run_evals.py:124-145` runs neither by name). **Runtime removed:** 0.06 s + 0.00 s of in-test time (the trace's per-test durations); no container build is saved, because both modules keep a DB-building class. By these measures the G5 batch is negligible in runtime; what it buys is two fewer tests to maintain.
- **Nothing else in G5 is removable under the doctrine as ruled:** 64 KEEP (§5), 2 KEEP (named E\*), 32 KEEP as the only witness of at least one σ.

## Could not measure

- **The evidence behind this copy is gone.** The σ diffs, every run record, the trace (`trace_pass/`), `per_test.json`, `ledger.json` and `dispositions.json` were in `scratchpad/4520/`, cleared by the reboot of 2026-09-25 ~07:30 IST. What remains is re-typed from my transcript; details marked "(in the lost scratch; not re-derived)" were not in it. A door that must check a verdict against its σ's run line has to re-run that σ (the σ is re-typed, one hunk, in the appendix; the commands are in §1).
- **E\* on σ that reddened only carved tests.** Phase B ran only when a G5 test outside the carve-out reddened; for the 132 σ where none did, the carved tests' "table alone" reading rests on the E\* members phase A happened to run (always `test_third_party_verifier`'s nine when the function reaches it). Those readings never decide a disposition (the carve does).
- **Other groups' tests on my σ.** In phase A other groups' covering modules ran up to a 45 s budget per σ; only the uncaught σ were completed on every covering module. Their red/green on caught σ is partial for the shared ledger (and that ledger is now lost).
- **"At least one σ per assertion class per test" (§8.2's definition)** was not checked mechanically per test; I added σ 189–204 where a G5 test had no σ reaching it, and every non-carved test then had one. Carved tests reached by nothing are listed in §4.2.
- **One run per σ per module.** Flakiness under σ is not measured; σ 028's effect is probabilistic by construction (the fold's coin toss).
- **Subprocess code is traced per module, not per test** (the CLI, `infra/migrate.py`); `infra/migrate.py::script`/`verify_sql` and `infra/migrate.sh` not at all (exec/shell). SQL is untraced (G6's).
- **Local conditions:** Python 3.14.3 (CI 3.12), other workers' containers running beside mine; the run was paused once by a session limit and resumed with the background runs intact (their outputs read before anything was re-run; nothing was re-run).

## Appendix — the σ ledger (re-typed; one row per σ)

"Caught: N test(s) red" counts the first pass's module runs (phase A, and phase B where it ran); the extra-coverage pass is noted where it caught a σ. Line cites for the uncaught σ are in §3.

| σ | file · function · class | the sabotage (one hunk) | outcome |
|---|---|---|---|
| 001 | `tenancy.py` · `_canonical` · c | tenant ids compared as raw strings, not canonical UUIDs | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 002 | `tenancy.py` · `assert_session_tenant` · b | unset tenant context no longer refused | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 003 | `tenancy.py` · `assert_session_tenant` · b | a mismatched session tenant no longer refused | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 004 | `tenancy.py` · `assert_session_tenant` · e | an unreadable app.tenant_id swallowed (the guard returns) | **uncaught** — every covering module run, all green |
| 005 | `tenancy.py` · `session_tenant` · b | an unset context no longer refused (returns None) | **uncaught** — every covering module run, all green |
| 006 | `store/merkle.py` · `leaf_hash` · c | leaf domain byte 0x00 → 0x01 | caught: 38 test(s) red in the modules run, 4 of them named E\* |
| 007 | `store/merkle.py` · `node_hash` · c | interior node children swapped | caught: 25 test(s) red in the modules run, 4 of them named E\* |
| 008 | `store/merkle.py` · `merkle_root` · c | a one-leaf root re-hashed instead of the leaf itself | caught: 38 test(s) red in the modules run, 4 of them named E\* |
| 009 | `store/merkle.py` · `merkle_root` · b | the empty-leaf refusal removed | **uncaught** — every covering module run, all green |
| 010 | `store/anchor.py` · `checkpoint_digest` · c | the signed digest drops the seq range (bare root, pre-D-141) | caught: 33 test(s) red in the modules run, 3 of them named E\* |
| 011 | `store/anchor.py` · `make_query` · c | the query no longer asks for the signer cert (-cert dropped) | caught: 36 test(s) red in the modules run, 3 of them named E\* |
| 012 | `store/anchor.py` · `token_refusal` · b | the sha256-algorithm refusal removed (P-2c) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 013 | `store/anchor.py` · `token_refusal` · b | a failed ts-verify no longer refuses | caught: 6 test(s) red in the modules run, 0 of them named E\* |
| 014 | `store/anchor.py` · `verify_token` · b | verify_token always True | caught: 5 test(s) red in the modules run, 0 of them named E\* |
| 015 | `store/anchor.py` · `verify_reply` · b | verify_reply always True (nonce/query binding and chain ignored) | caught: 6 test(s) red in the modules run, 0 of them named E\* |
| 016 | `store/anchor.py` · `local_tsa_signer` · c | a relative TSA dir no longer made absolute | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 017 | `store/anchor.py` · `checkpoint_card` · d | the per-event card_merkle leaves never written | caught: 39 test(s) red in the modules run, 5 of them named E\* |
| 018 | `store/anchor.py` · `checkpoint_card` · b | the no-folded-events refusal removed | **uncaught** — every covering module run, all green |
| 019 | `store/anchor.py` · `checkpoint_card` · b | the session-tenant guard call removed | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 020 | `store/anchor.py` · `checkpoint_card` · c | the checkpoint's seq range is (first, first) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 021 | `store/anchor.py` · `checkpoint_card` · c | leaves read newest-first (ORDER BY seq DESC) | caught: 25 test(s) red in the modules run, 4 of them named E\* |
| 022 | `store/envelope.py` · `ensure_envelope` · c | an existing envelope never reused (a second minted) | caught; counts (in the lost scratch; not re-derived) |
| 023 | `store/envelope.py` · `content_commitment` · c | the commitment drops the salt | caught; counts (in the lost scratch; not re-derived) |
| 024 | `store/envelope.py` · `shred_envelope` · b | a shred that erased nothing no longer refused | caught; counts (in the lost scratch; not re-derived) |
| 025 | `store/envelope.py` · `shred_envelope` · d | the content scrub skipped (key shredded, content kept) | caught; counts (in the lost scratch; not re-derived) |
| 026 | `store/envelope.py` · `shred_envelope` · b | the session-tenant guard call removed | caught; counts (in the lost scratch; not re-derived) |
| 027 | `store/fold.py` · `_canonical` · c | canonical bytes no longer key-sorted | caught: 42 test(s) red in the modules run, 7 of them named E\* |
| 028 | `store/fold.py` · `fold_staging` · c | fold order tiebreak back to the random staging_id (0096 regression) | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 029 | `store/fold.py` · `fold_staging` · d | a sealed staging row never marked folded | caught: 22 test(s) red in the modules run, 2 of them named E\* |
| 030 | `store/fold.py` · `fold_staging` · b | a human-act literal without its human no longer refused | caught only in the extra-coverage pass (test_human_act_actor: 5 red) |
| 031 | `store/fold.py` · `fold_staging` · b | an _actor that is not exactly {type, ref} no longer refused | caught only in the extra-coverage pass (module in the lost scratch) |
| 032 | `store/fold.py` · `fold_staging` · d | the chain head never advanced in chain_state | caught: 33 test(s) red in the modules run, 11 of them named E\* |
| 033 | `store/fold.py` · `fold_staging` · f | the chain_state row lock (FOR UPDATE) dropped | **uncaught** — every covering module run, all green |
| 034 | `store/fold.py` · `fold_staging` · c | row_hash no longer chains prev (sha256(canonical) alone) | caught: 40 test(s) red in the modules run, 6 of them named E\* |
| 035 | `store/fold.py` · `fold_staging` · c | the quarantined count never incremented | caught only in the extra-coverage pass (module in the lost scratch) |
| 036 | `store/fold.py` · `fold_staging` · c | prev_hash stored NULL on every row | caught: 41 test(s) red in the modules run, 6 of them named E\* |
| 037 | `store/fold.py` · `fold_staging` · c | the machine default actor ref 'unattributed' → 'worker' | caught only in the extra-coverage pass (module in the lost scratch) |
| 038 | `proof/export.py` · `_enc` · c | export base64 in the URL-safe alphabet | caught: 35 test(s) red in the modules run, 8 of them named E\* |
| 039 | `proof/export.py` · `_dec` · c | read_export decodes base64 without validation | **uncaught** — every covering module run, all green |
| 040 | `proof/export.py` · `export_card` · b | the no-checkpoint refusal removed | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 041 | `proof/export.py` · `export_card` · b | the card-has-no-events refusal removed | **uncaught** — every covering module run, all green |
| 042 | `proof/export.py` · `export_card` · c | checkpoints exported in heap order (ORDER BY dropped; P-1) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 043 | `proof/export.py` · `export_card` · b | the session-tenant guard call removed | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 044 | `proof/export.py` · `export_card` · c | card_merkle exported in heap order (ORDER BY dropped) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 045 | `proof/export.py` · `write_export` · c | the export file no longer key-sorted | **uncaught** — every covering module run, all green |
| 046 | `proof/export.py` · `read_export` · b | a malformed checkpoint row raises again (P-1b tolerance removed) | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 047 | `proof/export.py` · `read_export` · d | event hashes/bytes left undecoded | caught: 21 test(s) red in the modules run, 1 of them named E\* |
| 048 | `proof/tsa.py` · `pinned_ca` · c | SPINE_TSA_CA ignored | caught: 3 test(s) red in the modules run, 0 of them named E\* |
| 049 | `proof/tsa.py` · `_anchor` · b | no pinned CA no longer refused | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 050 | `proof/tsa.py` · `_anchor` · b | a CA that is no readable file no longer refused | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 051 | `proof/tsa.py` · `_anchor` · c | the CA override logged at DEBUG, not WARNING | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 052 | `proof/tsa.py` · `_signed_imprint` · c | the imprint read from the reply's text, not the signed token's (-token_out dropped) | **uncaught** — every covering module run, all green |
| 053 | `proof/tsa.py` · `_signed_imprint` · b | the algorithm read always says sha256 | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 054 | `proof/tsa.py` · `make_query` · c | the chartered act's query drops -cert | **uncaught** — every covering module run, all green |
| 055 | `proof/tsa.py` · `stamp` · c | the egress POST drops its Content-Type header | **uncaught** — every covering module run, all green |
| 056 | `proof/tsa.py` · `verify` · b | path one no longer reads the verified token's algorithm (P-2c) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 057 | `proof/tsa.py` · `verify` · a | any path-one failure falls to the composed path | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 058 | `proof/tsa.py` · `verify` · b | the composed path's sha256 refusal removed (P-2b) | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 059 | `proof/tsa.py` · `verify` · c | the composed imprint compared by containment (P-2b regression) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 060 | `proof/tsa.py` · `verify` · c | cms -verify no longer confined to the pin (-no-CApath -no-CAstore dropped; P-2c) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 061 | `proof/tsa.py` · `reply_text` · c | reply_text renders the token alone (-token_out added) | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 062 | `proof/tsa.py` · `<module>` · b | the chartered act no longer resolves its anchor before egress (P-2d) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 063 | `proof/verify.py` · `_canonical` · c | the verifier's canonical form no longer key-sorted | caught: 33 test(s) red in the modules run, 2 of them named E\* |
| 064 | `proof/verify.py` · `_leaf` · c | the verifier's leaf prefix 0x00 → 0x01 | caught: 29 test(s) red in the modules run, 2 of them named E\* |
| 065 | `proof/verify.py` · `_node` · c | the verifier's interior node children swapped | caught: 15 test(s) red in the modules run, 1 of them named E\* |
| 066 | `proof/verify.py` · `_merkle_root` · c | the verifier re-hashes a one-leaf root | caught: 29 test(s) red in the modules run, 2 of them named E\* |
| 067 | `proof/verify.py` · `_checkpoint_digest` · c | seq_from encoded little-endian | caught: 26 test(s) red in the modules run, 2 of them named E\* |
| 068 | `proof/verify.py` · `_defect` · b | a tsa1_ref that is not base64 no longer a malformed row | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 069 | `proof/verify.py` · `_defect` · b | a non-integer seq no longer a malformed row | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 070 | `proof/verify.py` · `_defect` · b | an unprintable checkpoint_id no longer a malformed row (P-2c) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 071 | `proof/verify.py` · `_printable` · c | every checkpoint_id printed raw | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 072 | `proof/verify.py` · `_token_refusal` · b | the sha256 refusal removed (P-2c) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 073 | `proof/verify.py` · `_token_refusal` · b | a failed ts-verify no longer refuses the token | caught: 8 test(s) red in the modules run, 0 of them named E\* |
| 074 | `proof/verify.py` · `_gen_time` · c | genTime read from the reply's text, not the signed token (P-1 cure regression) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 075 | `proof/verify.py` · `_gen_time` · c | the genTime pattern never matches (every when unreadable) | caught: 7 test(s) red in the modules run, 0 of them named E\* |
| 076 | `proof/verify.py` · `verify_export` · b | the canonical layer removed | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 077 | `proof/verify.py` · `verify_export` · b | genesis rooting dropped (walk seeded from the first event's own prev_hash) | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 078 | `proof/verify.py` · `verify_export` · b | the row_hash recompute removed | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 079 | `proof/verify.py` · `verify_export` · b | the pinned-head (truncation) check removed | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 080 | `proof/verify.py` · `verify_export` · b | the card_merkle leaf comparison removed | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 081 | `proof/verify.py` · `verify_export` · c | the latest verifying genTime is the 'when' | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 082 | `proof/verify.py` · `verify_export` · b | the 'anchors nothing' coverage floor removed | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 083 | `proof/verify.py` · `verify_export` · b | the per-event coverage refusal removed | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 084 | `proof/verify.py` · `verify_export` · b | an all-malformed bundle no longer 'unusable' | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 085 | `proof/verify.py` · `verify_export` · b | any token accepted (the timestamp refusal skipped) | caught: 8 test(s) red in the modules run, 0 of them named E\* |
| 086 | `proof/verify.py` · `verify_export` · c | a card with no verifying anchor always fails as 'timestamp' | **uncaught** — every covering module run, all green |
| 087 | `proof/verify.py` · `verify_export.said` · c | the verdict's per-card lines dropped | caught; counts (in the lost scratch; not re-derived) |
| 088 | `verifier (CLI)` · `b64` · c | the CLI decodes base64 without validation | **uncaught** — every covering module run, all green |
| 089 | `verifier (CLI)` · `printable` · c | the CLI prints every checkpoint_id raw | caught; counts (in the lost scratch; not re-derived) |
| 090 | `verifier (CLI)` · `row_defect` · b | root_hash/tsa1_ref base64 no longer checked per row | caught; counts (in the lost scratch; not re-derived) |
| 091 | `verifier (CLI)` · `row_defect` · c | a non-integer seq coerced, not refused (pre-P-1b) | caught; counts (in the lost scratch; not re-derived) |
| 092 | `verifier (CLI)` · `row_defect` · b | an unprintable checkpoint_id no longer malformed (P-2c) | caught; counts (in the lost scratch; not re-derived) |
| 093 | `verifier (CLI)` · `canonical` · c | the CLI's canonical form no longer key-sorted | caught; counts (in the lost scratch; not re-derived) |
| 094 | `verifier (CLI)` · `leaf` · c | the CLI's leaf prefix 0x00 → 0x01 | caught; counts (in the lost scratch; not re-derived) |
| 095 | `verifier (CLI)` · `node` · c | the CLI's interior node children swapped | caught; counts (in the lost scratch; not re-derived) |
| 096 | `verifier (CLI)` · `merkle_root` · c | the CLI re-hashes a one-leaf root | caught; counts (in the lost scratch; not re-derived) |
| 097 | `verifier (CLI)` · `checkpoint_digest` · c | the CLI encodes seq_from little-endian | caught; counts (in the lost scratch; not re-derived) |
| 098 | `verifier (CLI)` · `signed_imprint` · c | the CLI reads the imprint from the reply's text (-token_out dropped) | **uncaught** — every covering module run, all green |
| 099 | `verifier (CLI)` · `signed_imprint` · b | the CLI's algorithm read always says sha256 | caught; counts (in the lost scratch; not re-derived) |
| 100 | `verifier (CLI)` · `verify_token` · b | path one no longer reads the verified token's algorithm | caught; counts (in the lost scratch; not re-derived) |
| 101 | `verifier (CLI)` · `verify_token` · c | a token refused for its own imprint moves on to the next CA (P-2d regression) | caught; counts (in the lost scratch; not re-derived) |
| 102 | `verifier (CLI)` · `verify_token` · a | any path-one failure falls to the composed path | caught; counts (in the lost scratch; not re-derived) |
| 103 | `verifier (CLI)` · `verify_token` · c | cms -verify no longer confined to YOUR bundle | caught; counts (in the lost scratch; not re-derived) |
| 104 | `verifier (CLI)` · `verify_token` · b | the composed path's sha256 refusal removed | caught; counts (in the lost scratch; not re-derived) |
| 105 | `verifier (CLI)` · `verify_token` · c | the composed imprint compared by containment | caught; counts (in the lost scratch; not re-derived) |
| 106 | `verifier (CLI)` · `gen_time` · c | the CLI reads genTime from the reply's text (-token_out dropped) | caught; counts (in the lost scratch; not re-derived) |
| 107 | `verifier (CLI)` · `verify_export` · b | the CLI's canonical layer removed | caught; counts (in the lost scratch; not re-derived) |
| 108 | `verifier (CLI)` · `verify_export` · b | the CLI's row_hash recompute removed | **uncaught** — every covering module run, all green |
| 109 | `verifier (CLI)` · `verify_export` · b | the CLI's prev linkage (genesis rooting) removed | **uncaught** — every covering module run, all green |
| 110 | `verifier (CLI)` · `verify_export` · b | the CLI's pinned-head check removed | caught; counts (in the lost scratch; not re-derived) |
| 111 | `verifier (CLI)` · `verify_export` · b | the CLI's leaf comparison removed | caught; counts (in the lost scratch; not re-derived) |
| 112 | `verifier (CLI)` · `verify_export` · b | the CLI accepts any token | caught; counts (in the lost scratch; not re-derived) |
| 113 | `verifier (CLI)` · `verify_export` · c | the CLI's 'when' is the latest verifying genTime | caught; counts (in the lost scratch; not re-derived) |
| 114 | `verifier (CLI)` · `verify_export` · b | the CLI's per-event coverage refusal removed | caught; counts (in the lost scratch; not re-derived) |
| 115 | `verifier (CLI)` · `verify_export` · b | an all-malformed bundle no longer UNUSABLE in the CLI | caught; counts (in the lost scratch; not re-derived) |
| 116 | `verifier (CLI)` · `verify_export.said` · c | the CLI's per-card lines dropped | caught; counts (in the lost scratch; not re-derived) |
| 117 | `verifier (CLI)` · `main` · b | the OpenSSL-3.x check removed (P-2d) | caught; counts (in the lost scratch; not re-derived) |
| 118 | `verifier (CLI)` · `main` · c | a RED verdict exits 0 | caught; counts (in the lost scratch; not re-derived) |
| 119 | `verifier (CLI)` · `main` · b | a missing CA bundle no longer UNUSABLE | **uncaught** — every covering module run, all green |
| 120 | `worker.py` · `_stop_requested` · c | a stop always requested (every organ skipped) | caught; counts (in the lost scratch; not re-derived) |
| 121 | `worker.py` · `_connect` · d | the tenant GUC never set at connect | caught; counts (in the lost scratch; not re-derived) |
| 122 | `worker.py` · `_pending_cards` · c | organ 1's tiebreak dropped | **uncaught** — every covering module run, all green |
| 123 | `worker.py` · `_pending_cards` · c | a card stranded in 'understanding' no longer picked up | caught; counts (in the lost scratch; not re-derived) |
| 124 | `worker.py` · `_recover_sealed_strand` · b | the ruled narrow recovery never fires | caught; counts (in the lost scratch; not re-derived) |
| 125 | `worker.py` · `_understand` · b | a card the pipeline parked for a human drafted anyway | caught; counts (in the lost scratch; not re-derived) |
| 126 | `worker.py` · `_understand` · c | U4's safety_adjacent dropped on the way to the notice | **uncaught** — every covering module run, all green |
| 127 | `worker.py` · `_expire` · d | the expiry sweeper ends nothing | caught; counts (in the lost scratch; not re-derived) |
| 128 | `worker.py` · `_arm_approved` · b | a confession armed by the machine (NOT harm_correction dropped) | caught only in the extra-coverage pass (module in the lost scratch) |
| 129 | `worker.py` · `_arm_approved` · b | the NOT EXISTS predicate dropped (re-arms; the index refuses) | caught; counts (in the lost scratch; not re-derived) |
| 130 | `worker.py` · `_pending_items` · c | the rail filter drops side_effect_type | **uncaught** — every covering module run, all green |
| 131 | `worker.py` · `_dispatch` · d | nothing armed onto the rail | caught; counts (in the lost scratch; not re-derived) |
| 132 | `worker.py` · `_dispatch` · d | held rows never released | caught; counts (in the lost scratch; not re-derived) |
| 133 | `worker.py` · `_ratified_claims` · c | the OLDEST ratification wins (supersession reverted) | caught; counts (in the lost scratch; not re-derived) |
| 134 | `worker.py` · `_route_ratified` · a | the window selects UNratified triaged cards | caught; counts (in the lost scratch; not re-derived) |
| 135 | `worker.py` · `_route_ratified` · c | the ratified safety_adjacent dropped | **uncaught** — every covering module run, all green |
| 136 | `worker.py` · `_draft_work_orders` · b | elevated cards no longer split out of the window | caught only in the extra-coverage pass (module in the lost scratch) |
| 137 | `worker.py` · `_draft_work_orders` · c | in_flight never counted | **uncaught** — every covering module run, all green |
| 138 | `worker.py` · `_unanchored_cards` · c | every carded event reads as unanchored (re-anchor every beat) | caught; counts (in the lost scratch; not re-derived) |
| 139 | `worker.py` · `_seal` · d | the chain organ anchors nothing | caught; counts (in the lost scratch; not re-derived) |
| 140 | `worker.py` · `_seal` · c | anchoring reported 'on' with no signer | caught; counts (in the lost scratch; not re-derived) |
| 141 | `worker.py` · `_real_state` · c | an open escalation task no longer counts as stale | caught; counts (in the lost scratch; not re-derived) |
| 142 | `worker.py` · `_real_state` · c | in-flight notices dropped from the real state | caught; counts (in the lost scratch; not re-derived) |
| 143 | `worker.py` · `_real_state` · f | the card row lock (FOR UPDATE) dropped | **uncaught** — every covering module run, all green |
| 144 | `worker.py` · `_checkpoint_over` · b | the seal names a checkpoint without verifying its token | caught; counts (in the lost scratch; not re-derived) |
| 145 | `worker.py` · `_checkpoint_over` · c | candidates walked oldest-first | **uncaught** — every covering module run, all green |
| 146 | `worker.py` · `_checkpoint_over` · b | the 'no checkpoint is over this root' refusal removed | caught; counts (in the lost scratch; not re-derived) |
| 147 | `worker.py` · `_terminal` · b | resolve_pending_proof's statespec guard ignored | caught; counts (in the lost scratch; not re-derived) |
| 148 | `worker.py` · `_terminal` · b | a verdict short of GREEN no longer holds the card | caught; counts (in the lost scratch; not re-derived) |
| 149 | `worker.py` · `_terminal` · b | seal_proof's guard ignored | caught; counts (in the lost scratch; not re-derived) |
| 150 | `worker.py` · `_terminal` · c | a hold carries every card's lines (door 4481 A2 regression) | caught; counts (in the lost scratch; not re-derived) |
| 151 | `worker.py` · `_terminal` · c | the stray-row report reads 'anchored:' lines, not 'unverified:' | caught; counts (in the lost scratch; not re-derived) |
| 152 | `worker.py` · `_terminal` · d | the just-staged seal not folded/anchored in the same beat | caught; counts (in the lost scratch; not re-derived) |
| 153 | `worker.py` · `_terminal` · c | export_sha256 is the hash of nothing | **uncaught** — every covering module run, all green |
| 154 | `worker.py` · `_mark_beat` · d | last_beat_at never stamped | caught; counts (in the lost scratch; not re-derived) |
| 155 | `worker.py` · `beat.organ` · e | an organ's error swallowed (errors stays empty) | caught; counts (in the lost scratch; not re-derived) |
| 156 | `worker.py` · `beat` · c | the terminal's seam no longer needs a signer | **uncaught** — every covering module run, all green |
| 157 | `worker.py` · `_sweep` · c | refused restore-reach tasks never counted | **uncaught** — every covering module run, all green |
| 158 | `worker.py` · `durable_health` · c | the durable breaker keyed to a fixed provider, not the routed one | caught; counts (in the lost scratch; not re-derived) |
| 159 | `worker.py` · `_taxonomy_release_in_force` · c | the OLDEST ratified taxonomy release in force | **uncaught** — every covering module run, all green |
| 160 | `worker.py` · `_ingredients` · b | a missing funded key no longer a gap | caught; counts (in the lost scratch; not re-derived) |
| 161 | `worker.py` · `_ingredients` · b | a missing calendar window no longer a gap | caught; counts (in the lost scratch; not re-derived) |
| 162 | `worker.py` · `understanding_gaps` · c | understanding_gaps reports nothing | caught; counts (in the lost scratch; not re-derived) |
| 163 | `worker.py` · `assemble_understanding` · b | the mind assembles despite gaps | caught; counts (in the lost scratch; not re-derived) |
| 164 | `worker.py` · `assemble_understanding` · b | the model-shape refusal removed | caught; counts (in the lost scratch; not re-derived) |
| 165 | `worker.py` · `assemble_understanding` · c | reasoning_effort medium → high | **uncaught** — every covering module run, all green |
| 166 | `worker.py` · `assemble_signer` · b | a named directory without tsa.cnf no longer refuses the boot | caught; counts (in the lost scratch; not re-derived) |
| 167 | `worker.py` · `assemble_signer` · c | SPINE_TSA_CA ignored (the pin is always the directory's ca.crt) | caught; counts (in the lost scratch; not re-derived) |
| 168 | `worker.py` · `assemble_signer` · b | no trial sign at boot | caught; counts (in the lost scratch; not re-derived) |
| 169 | `worker.py` · `assemble_signer.sign` · b | a token the pin refuses is stored anyway | caught; counts (in the lost scratch; not re-derived) |
| 170 | `worker.py` · `assemble_signer.sign` · c | each token verified against the directory's CURRENT ca.crt, not the boot pin | caught; counts (in the lost scratch; not re-derived) |
| 171 | `worker.py` · `_log_beat` · c | the beat never logs | **uncaught** — every covering module run, all green |
| 172 | `worker.py` · `run_forever` · c | run_forever returns an empty beat report | caught; counts (in the lost scratch; not re-derived) |
| 173 | `worker.py` · `_install_signal_handlers` · d | SIGTERM handler never installed | **uncaught** — every covering module run, all green |
| 174 | `worker.py` · `main` · b | a pin named without a signer no longer said aloud | caught; counts (in the lost scratch; not re-derived) |
| 175 | `worker.py` · `main` · c | the terminal never handed the pin | caught; counts (in the lost scratch; not re-derived) |
| 176 | `infra/migrate.py` · `statements` · b | a NUL in SQL no longer refused | **uncaught** — every covering module run, all green |
| 177 | `infra/migrate.py` · `statements` · b | psql backslash commands outside literals no longer refused | **uncaught** — every covering module run, all green |
| 178 | `infra/migrate.py` · `statements` · b | a quoted parsing control / set_config no longer refused | **uncaught** — every covering module run, all green |
| 179 | `infra/migrate.py` · `capture` · b | non-contiguous migration versions accepted | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 180 | `infra/migrate.py` · `capture` · b | a file without the BEGIN;…COMMIT; envelope accepted | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 181 | `infra/migrate.py` · `verify_sql` · c | the ledger cardinality/EXCEPT check disabled | caught: 3 test(s) red in the modules run, 0 of them named E\* |
| 182 | `infra/migrate.py` · `script` · f | the release advisory lock never refuses (lock dropped) | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 183 | `infra/migrate.py` · `script` · b | the self-record-exactly-once check disabled | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 184 | `infra/migrate.py` · `script` · b | a non-UTF8 server no longer refused | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 185 | `infra/migrate.py` · `main` · b | migrate.py's own gate-word refusal removed (the shell's stands) | **uncaught** — every covering module run, all green |
| 186 | `verifier (CLI)` · `<module>` · c | the tool grows an import outside its declared stdlib set | caught; counts (in the lost scratch; not re-derived) |
| 187 | `proof/verify.py` · `_fail` · c | a failed verdict carries no layer name | caught; counts (in the lost scratch; not re-derived) |
| 188 | `store/anchor.py` · `local_tsa_signer.sign` · c | the local authority signs outside its own directory (cwd dropped) | caught: 35 test(s) red in the modules run, 3 of them named E\* (+ 9 named E\* via the `TheStandaloneVerifier` class fixture — the one fixture-red of the run) |
| 189 | `infra/migrate.py` · `script` · b | an existing empty ledger no longer refused | **uncaught** — every covering module run, all green |
| 190 | `infra/migrate.py` · `script` · b | a spine schema without its ledger no longer refused | **uncaught** — every covering module run, all green |
| 191 | `infra/migrate.py` · `main` · e | psql run without ON_ERROR_STOP | caught: 9 test(s) red in the modules run, 0 of them named E\* |
| 192 | `infra/migrate.py` · `script` · b | the runner no longer seats standard_conforming_strings | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 193 | `infra/migrate.py` · `script` · b | every migration re-runs (the applied-prefix skip removed) | caught: 6 test(s) red in the modules run, 0 of them named E\* |
| 194 | `infra/migrate.py` · `statements` · c | a line comment no longer ends at a bare CR | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 195 | `infra/migrate.py` · `capture` · b | RESET/DISCARD no longer refused | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 196 | `infra/migrate.py` · `statements` · b | a Unicode-escaped U& token no longer refused | caught: 1 test(s) red in the modules run, 0 of them named E\* |
| 197 | `infra/migrate.py` · `statements` · c | only the anonymous $$ dollar tag recognised | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 198 | `infra/migrate.py` · `statements` · c | E-string escapes no longer honoured | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 199 | `infra/migrate.sh` · `gate 1` · b | the shell's gated-release word no longer refused | **uncaught** — every covering module run, all green |
| 200 | `infra/migrate.sh` · `gate 2` · b | the shell's owner-DSN requirement no longer refused | **uncaught** — every covering module run, all green |
| 201 | `proof/verify.py` · `verify_export` · c | the verdict's head note inverted | caught: 2 test(s) red in the modules run, 0 of them named E\* |
| 202 | `verifier (CLI)` · `verify_export` · c | the CLI's head note inverted | caught: 1 test of test_third_party_verifier (by its assertion `…pinned_head_that_MATCHES…`, named E\*; id in the lost scratch) + the unnamed journey |
| 203 | `proof/tsa.py` · `verify` · a | path one's algorithm check inverted (a genuine sha256 token refused) | caught: 3 test(s) red in the modules run, 0 of them named E\* |
| 204 | `worker.py` · `assemble_signer` · a | an EMPTY SPINE_LOCAL_TSA_DIR no longer reads as unset | caught: 1 test(s) red in the modules run, 0 of them named E\* |

---

Cost: this worker only, about 0.70 M tokens (≈ 0.63 M for the investigation by the context counter when the first copy was written, ≈ 0.07 M for this re-emission); no agents spawned; local compute ≈ 48 min for the whole-suite trace, ≈ 5.5 h for the first σ pass, ≈ 1.6 h for the added σ, the extra coverage and the closing baselines — one worker, serial. Nothing was re-run for this copy.

---

## Appended 2026-09-25 18:58 IST (13:28Z): the four unnamed console-refusal E\* of §0, named

*Asked by the coordinator for the doctrine's dated append. §0 counted "4 console refusals of other groups (`test_console_text_boundary` 1, `test_lifecycle` 3)" by module and count only. Re-applied here to every test those two modules gained since `cc207fd5`. No sabotage was run.*

**Tree and method.** `origin/main` = **`f714b7ffa981c99a677754b739e27b93933db363`** (read at 13:25:34Z after `git fetch origin`). A throwaway detached worktree at that sha. The inventory's tracer `per_test.py`, recovered verbatim from its appendix (`testing-inventory-INV-4507.md`, the appendix block), was run once per module: `SPINE_TEST_WORKER=4520 PYTHONDONTWRITEBYTECODE=1 python3 per_test.py <module> <out.json>`. Results: `test_console_text_boundary` ran 8 tests, OK; `test_lifecycle` ran 35 tests, OK. The container was removed before and after each run. The routes were enumerated as inventory §3 describes, by importing `packages.spine.api.app` and walking `app.routes`. **49 routes** came back (35 in `console_api.py`, 9 in `app.py`, 5 in `session.py`), 18 of them GET, the same as the inventory's count. One note on the walk: the installed FastAPI now wraps each included router in an `_IncludedRouter`, so the walk has to descend through `.original_router`. A naive walk finds only 9 routes. Then the inventory's `estar.py` rule, logic unchanged, was applied to each test's per-test trace plus its own body:
- ENTRY *API-drive* = a non-GET route handler (other than the session routes) ran during the test, or the body itself posts to a non-session URL.
- ARTIFACT *REFUSAL* = the body asserts a 4xx status. *VERIFIED* = `verify_export` ran. *READBACK* = a GET handler ran.
- E\* iff a driving entry **and** an artifact.

Scratch for this pass: `scratchpad/4520/estar9/` (`routes.json`, the two `*.pertest.json`, `classified.json`, `classify.py`). The worktree was removed afterwards with a plain `git worktree remove`, and no `spine-intake-test-pg-4520` remains.

**Which tests are new.** Test names come from the AST, compared at `cc207fd5`, `30c6f776` and `f714b7ff`. `test_console_text_boundary` went 6 → 8 → 8. `test_lifecycle` went 28 → 34 → 35. So there are **9 new tests**, the same set the coordinator lists. One correction to the count: **at my report's tree `30c6f776`, `test_lifecycle` had gained 6 of them, not 7.** `test_an_APPROVED_notice_on_a_card_OFF_the_live_span_is_never_ARMED` was added after `30c6f776`. It does not qualify (below), so §0's count stands at either tree.

**The count is four, the same four §0 counted.**

| # | test (`module::Class.test`, lines at `f714b7ff`) | ENTRY it runs (traced handler; body line) | ARTIFACT it asserts |
|---|---|---|---|
| 1 | `test_console_text_boundary::TextBoundaryRoutes.test_A1_the_CONFESSION_refusal_counts_the_unresolvable_names_none` (`:372-395`) | **API-drive** `POST /api/console/cards/{id}/confessions` → `console_api.py::console_authorize_confession`. Reached through the helper `_confess` (`:186-246`; the post is at `:241-245`). That helper also drives `POST …/corrections` (`console_issue_correction`, `:226`) and `POST /api/console/send-posture/freeze/lift` (`console_lift_freeze`, `:237`). Sign-in is the entry's ceremony. | **REFUSAL:** 409 asserted (`:386`); the detail states the count and leaks no part of any ref. Control: 200 (`:395`). |
| 2 | `test_lifecycle::Lifecycle.test_a_RESTING_draft_on_a_card_that_has_LEFT_the_live_span_is_REFUSED` (`:1146-1213`) | **API-drive** `POST /api/console/notices/{id}/approve` → `console_api.py::console_approve_notice` (`:1160` is the live control; `:1196-1198` is the refused draft) | **REFUSAL:** 409 asserted (`:1199`), detail "it has left the live span". Control: 200. |
| 3 | `test_lifecycle::Lifecycle.test_a_CONFESSION_refused_OFF_the_live_span_seals_NOTHING_first` (`:1215-1255`) | **API-drive** `POST /api/console/cards/{id}/confessions` → `console_authorize_confession` (`:1245-1249`) | **REFUSAL:** 409 asserted (`:1250`), naming `POST /cards/{id}/reopen`. The mint/staging counts are unchanged. |
| 4 | `test_lifecycle::Lifecycle.test_on_a_REOPENED_card_only_the_CORRECTIONS_notice_is_approved` (`:1296-1381`) | **API-drive** `POST /api/console/notices/{id}/approve` → `console_approve_notice` (`:1345-1347`) | **REFUSAL:** 409 asserted (`:1348`) for the stale ordinary draft. The correction's own notice still approves, through the library. |

None of the four runs `worker.beat`, the CLI or `verify_export`, and none reads back through a GET route. All four are API-drive → REFUSAL, the same shape as the 106 refusals already in the named E\*.

**Why the other five do not qualify.** None of them ran any route handler (traced set ∩ the 49 routes = ∅), and none ran `worker.beat`. None of them posts through the TestClient. Their refusals are Python `ValueError`s raised by library calls, not 4xx at a boundary. So none has an entry, and none has an artifact under §3.
- `test_console_text_boundary::TextBoundaryRoutes.test_A3_the_ACT_refuses_a_BLANK_ref_among_named_ones_value_free` (`:397-424`) calls `notify/correction.py::issue_correction` directly with a blank ref among named ones and asserts the `ValueError` sentence and an unchanged staging count, both read by SQL. Its docstring says the route's own refusal of the same input is U2h's (the model at the edge); this test is the act's.
- `test_lifecycle::Lifecycle.test_a_CONFESSION_on_a_TERMINAL_whose_track_is_OPEN_is_REFUSED` (`:1257-1292`) is library calls throughout: `mint_correction_audience`, a direct SQL `UPDATE` of the card, then `compose_and_approve_confession` → `ValueError`. It asserts row counts by SQL.
- `test_lifecycle::Lifecycle.test_an_APPROVAL_holding_its_locks_makes_a_racing_DISCHARGE_refuse` (`:1459-1481`) and `…test_a_DISCHARGE_holding_the_card_makes_a_racing_APPROVAL_refuse` (`:1483-1507`) both go through the helper `_race` (`:1383-`). It runs `record_approval` and `protect.py::discharge_audience` on two connections in two threads (a lock-interleaving witness). It asserts which side raised, plus rows by SQL. The second test's trace also reaches `worker.py::_arm_approved` through `_would_arm` (`:1122-1132`), an organ function called directly inside a rolled-back transaction, not the worker's beat.
- `test_lifecycle::Lifecycle.test_an_APPROVED_notice_on_a_card_OFF_the_live_span_is_never_ARMED` (`:1510-1542`; added after `30c6f776`) calls `record_approval` directly, rewrites the card's base by SQL, and counts the rail items `worker._arm_approved` would create through `_would_arm`. Again this is the organ called directly, not `beat`, and there is no §2 artifact.

**For the append:** the four tests to name are rows 1–4 above, each API-drive → REFUSAL. Named alongside §0's other 20 unnamed E\*-by-the-letter tests, that makes 24. None of these nine tests is in G5's ownership, and none changes a G5 disposition.
