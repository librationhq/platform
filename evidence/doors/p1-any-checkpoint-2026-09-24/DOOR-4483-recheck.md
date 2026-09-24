# DOOR 4483 RECHECK — P-1 cure of B1 (+ the ESS-fallback sibling)

**Worker id 4483 · Claude Opus 5.5 · report-only · security review.** Rechecking the maker's cure commit against my original REFUSED (B1). Ruling 89: only BEHAVIOUR/SECURITY blocks.

## Tip pinned
- **`e9a6f1b294264af649664adfc90301ce9c308736`** on `claude/p1-any-checkpoint-4474`, a **fast-forward over `f0f6d09a`** (confirmed `git merge-base --is-ancestor f0f6d09a e9a6f1b2` true; no amend — f0f6d09a is intact in history). Branch tip = e9a6f1b2.
- `git diff --stat f0f6d09a e9a6f1b2`: **6 files, +201/−19** — `proof/verify.py`, `verifier/verify_libration_export.py`, `verifier/EXPORT_FORMAT.md`, `verifier/README.md`, `tests/test_proof_verify.py`, `tests/test_third_party_verifier.py`. Nothing else.
- Rechecked in scratch worktrees I created and removed: `cure-wt`@e9a6f1b2, `pre-wt`@f0f6d09a. (Note: the shared `p1-4474` worktree was fast-forwarded to e9a6f1b2 by a concurrent session mid-recheck — left clean, untouched by me.)

## VERDICT: SAFE on e9a6f1b2. B1 is cured and independently verified; the ESS-fallback sibling is cured too; no new blocking finding.

---

## Findings per mandate

### 1 · B1 re-driven against e9a6f1b2 — CURED.
Both readers now run `openssl ts -reply -in R -token_out -text`, which renders the **signed** TimeStampToken's TSTInfo alone (no `PKIStatusInfo` block). openssl-level: on my original `forged.tsr`, `-reply -text` shows the planted `Time stamp: Jan  1 00:00:00 2001 GMT` first; `-reply -token_out -text` shows **only** `Time stamp: Sep 24 … 2026 GMT` and no status block.

End-to-end re-drive of my exact forgery (genuine local-TSA token re-wrapped with a status carrying the 2001 line; signed token byte-identical, `ts -verify` still OK) through **both** cured verifiers (`scratchpad/door4483/recheck-forge.out`):
- **forged, in-tree:** `ok=True`, `anchored: … at 2026-09-24T10:08:41Z` — the **signed** genTime, equal to the genuine bundle's.
- **forged, CLI:** `exit 0 GREEN`, same `2026-…` time.
The bundle can no longer choose the reported time. (Both stay GREEN, correctly — the signed token is genuine; B1 was always about the *time*, not the verdict.)

### 2 · The ESS-fallback sibling — driven; CURED; in-tree not exposed; tsa.py confirmed (P-2).
The CLI's layer-4 composed path (taken when `ts -verify` trips the ESS matcher, i.e. Sectigo tokens) checked the messageImprint by grepping hexdump lines out of `ts -reply -text` — the **unsigned status included**. Driven with a local TSA + an `--openssl` shim that refuses `ts -verify` (`scratchpad/door4483/ess.out`): a genuine token over digest D_other, its reply's unsigned status stuffed with a hexdump of THIS bundle's digest (cms-verify passes on the genuine token, so only the imprint read decides):
- **pre-cure (f0f6d09a):** planted bundle → **exit 0 GREEN, `anchored:`** — a fabricated root+range anchored on a digest no token signed (the sibling, real).
- **cured (e9a6f1b2):** planted bundle → **exit 1 RED [timestamp]**; the honest reply still **passes by the ESS path** (`the ESS wrinkle path` in the transcript) for its own digest.
The cure is the same one flag (`-token_out`) on r4.
- **In-tree `verify.py` is NOT exposed:** it has a single `ts -verify` path, no cms/imprint/ESS fallback (grep for `cms|ess|imprint|hexdump` in verify.py returns only the genTime `-token_out` lines). Correct.
- **`proof/tsa.py::verify` (P-2):** unchanged by this commit (0 lines in the diff); its imprint check still reads `reply_text()` = `ts -reply -in tsr -text` (line 135), so it carries the identical false-GREEN-on-fabricated-digest hole for a Sectigo token. It is called **only from its own `__main__`** (no gate/worker/seal caller — grep confirms), i.e. an operator-run tool, "never a gate." Correctly scoped **outside this unit's files** and dispatched by the hand as **P-2**. Confirmed as a real but operator-only follow-up; does not bear on P-1.

### 3 · Witnesses fail without the cure — re-driven in place, restored, porcelain empty.
In `cure-wt`@e9a6f1b2 (git checkout -- to restore after each):
- **S4a** (revert `_gen_time` cure → reply `-text`): `test_the_WHEN_is_the_SIGNED_genTime_never_one_PLANTED_in_the_status` → **FAILED** — `'2001-01-01T00:00:00Z' != '2026-09-24T10:17:49Z'` ("the BUNDLE chose the time"). Restored; `git status --porcelain` empty.
- **S4c** (revert CLI ESS r4 cure → reply `-text`): `test_a_PLANTED_imprint_in_the_replys_status_is_REFUSED_on_the_ESS_path` → **FAILED** — `0 != 1`, transcript `cms-verify + imprint-bytes OK (the ESS wrinkle path)` … `GREEN` (a planted imprint anchored a digest no token signed). Restored; `git status --porcelain` empty.
Both witnesses genuinely bite. (S4b — the CLI genTime witness `test_y_the_WHEN…` — is analogous to S4a and rides the passing `test_third_party_verifier`; not separately re-driven per the mandate.)

### 4 · Ten modules, one per process, `SPINE_TEST_WORKER=4483`, on e9a6f1b2 — all OK.
```
test_tenancy_guard          Ran 11 tests in 16.582s  OK
test_suite_integrity        Ran 6 tests in 25.742s   OK
test_proof_export           Ran 2 tests in 15.852s   OK
test_proof_verify           Ran 14 tests in 19.905s  OK   (+1: in-tree genTime witness)
test_proof_merkle           Ran 2 tests in 16.210s   OK
test_proof_chain            Ran 2 tests in 16.899s   OK
test_third_party_verifier   Ran 15 tests in 18.853s  OK   (+2: ESS imprint + CLI genTime witnesses)
test_console_ledger         Ran 9 tests in 17.543s   OK
test_full_loop_rehearsal    Ran 1 test in 17.378s    OK
test_living_loop            Ran 18 tests in 25.964s  OK
```
Container `spine-intake-test-pg-4483` removed (`docker rm -f -v`; 0 remaining).

### 5 · Nothing else changed beyond the cure + witnesses; A1/A2 stand.
- `diff --stat f0f6d09a e9a6f1b2` = the 6 files above. **Untouched:** `proof/export.py`, `worker.py`, `proof/tsa.py`, `db/migrations`, `evals/records/` (the recorded `sectigo.tsr` the maker measured on is pre-existing, not in this commit — 0 records files in the diff).
- The CLI **parse/UNUSABLE block is unchanged** → **A1 stands** exactly as in my first report: the CLI still says UNUSABLE (exit 2) on one null/undecodable-token or out-of-range-seq checkpoint row while the in-tree verifier stays GREEN — a proof-availability divergence to cure before any AC-1 "a stranger can always verify" claim (N4's). Follow-up, not blocking.
- **EXPORT_FORMAT/README** diffs are accurate descriptive addenda — they retract the false "read from `ts -reply -text`" wording I flagged in B1 and disclose the prior planted-status vuln (both the time and the ESS imprint). No contract surprise; the docs are now correct.
- **A2 (coupling) stands, and the hand's plan satisfies my condition.** My condition was that the seal must never name a non-verifying checkpoint once any-verifies is live — fix owned by the terminal-organ side. The hand landing **U11e-c ("the seal names only a verified checkpoint") BEFORE P-1** satisfies it and is in fact stronger than "with it": there is never a main state where P-1's any-verifies coexists with the old latest-by-`issued_at` seal, so the mis-seal I drove (seal names the garbage newest while GREEN) cannot arise. **Caveat:** this is landing discipline, not a code dependency — P-1 functions without U11e-c, so if P-1 were to land before U11e-c the window reopens; the ordering (U11e-c strictly before P-1 on main) must hold. I could not verify U11e-c's bytes (not provided / out of scope); the condition is satisfied *if* U11e-c does what its description says and lands first.

### 6 · Verdict
**SAFE on e9a6f1b2.** B1 is cured at every value-bearing read surface (verified: only `tsa.py`'s remaining reply-`-text` read is left, and it is P-2, out of unit); the ESS-fallback sibling is cured and does not touch the in-tree verifier; all witnesses bite without the cure and pass with it; ten modules green; the diff is confined to the cure, its docs, and its witnesses; A1/A2 remain advisory follow-ups with A2's path (U11e-c before P-1) meeting my condition.

## Advisory (carried forward)
- **A1** — CLI whole-bundle UNUSABLE on one malformed checkpoint row (proof-availability DoS + in-tree/CLI divergence). Unchanged by this commit. Cure before an AC-1 claim.
- **A2** — P-1 × terminal-organ seal coupling. Addressed by U11e-c landing before P-1 (satisfies my condition, ordering-dependent).
- **P-2** — `proof/tsa.py::verify` reads the reply's `-text` for its ESS imprint check → same false-GREEN-on-fabricated-digest hole for a Sectigo token. Operator-run only (no gate caller). Dispatched by the hand; confirmed live; must be cured before relying on that manual check.
- From the first report, unchanged: A3 (scratchpad hygiene), A4 (stale `export.py` line refs), A5 (public mirror sync — now also needs the `-token_out` cure synced), A6 (one extra openssl call per verifying checkpoint — the B1 cure keeps the same call count, no regression).

## Could not verify
- **U11e-c's bytes** — not provided; A2's satisfaction is conditional on it doing what its description states and landing strictly before P-1.
- The **recorded-Sectigo** offline measurement — I reproduced the ESS path with a local TSA + an `--openssl` shim that refuses `ts -verify` (the maker's witness shape), which is faithful and deterministic; I did not verify against the real `sectigo.tsr` (would need the Sectigo CA; walls: no network).

## Walls honoured
No `sheets/`/lane/`DOSSIER`/`ANSWERS`/`.env`/vault reads; greps scoped to `packages/ verifier/`. No network, no real TSA, no `stamp`. No keys/person-data printed (fictional fixtures only). No full oracle/`land.sh`/`boot.sh`/`test_fictional_register.py`. Only the id-named container touched, then removed; no `pkill`/`&`-chains. Scratch worktrees created and removed; `p1-4474` left clean (its concurrent fast-forward was not my doing). Spawned no agents.

SAFE
