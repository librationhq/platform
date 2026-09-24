# DOOR 4483 — P-1: ordered export + a card anchored if ANY checkpoint over its root verifies (door 4470 §7, A2)

**Worker id 4483 · Claude Opus 5.5 · report-only · security review (this unit changes the proof verifiers a stranger relies on).**
Under ruling 89 (2026-09-24) only a BEHAVIOUR or SECURITY finding blocks; the rest is advisory.

## Tip pinned
- Branch `claude/p1-any-checkpoint-4474` @ **`f0f6d09a07f2eb6af247b2aa687274bd2b80446d`**, one commit over `3f0d8c1c`.
- Worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/p1-4474` — reviewed read-only; left **tracked-clean at f0f6d09a**, no new untracked/ignored files (verified before and after).
- `origin/main` now at **`1dbe9ab8`** (moved from `3f0d8c1c`). Its five later commits (`d4f8ecca`, `58181190`, `8a6815b9`, `54963129`, `1dbe9ab8`) touch `api/`, `console/`, `notify/`, `store/fold.py`, tests — **none touches `packages/spine/proof/` or `verifier/`** (confirmed: `git diff --name-only 3f0d8c1c origin/main` restricted to those two paths is empty). P-1's diff is therefore uncontended by main's movement.
- Diff over `3f0d8c1c`: 8 files, +679/−63, matching the brief.

## VERDICT: REFUSED — one BLOCKING security finding (B1). The rest of the unit is sound and well-witnessed.

---

## BLOCKING findings

### B1 (SECURITY) — the reported `anchored: … at <genTime>` is forgeable by the untrusted bundle; the code claims it cannot be.
Both new time readers — `packages/spine/proof/verify.py:163` `_gen_time` and `verifier/verify_libration_export.py:186` `gen_time` — read the genTime by running `openssl ts -reply -in <token> -text` and matching `re.search(r"^Time stamp: (.+) GMT$", …, re.M)`. `ts -reply -text` renders the **unsigned** `PKIStatusInfo` block (status, statusString) **before** the signed `TSTInfo`. `re.search` returns the **first** match. An attacker who edits the bundle's `tsa1_ref` can plant a `Time stamp: <any> GMT` line inside the unsigned `statusString` and it wins over the real, signed one.

Both docstrings assert the opposite, verbatim: *"Read ONLY from a token that has verified, so it is the authority's signed word, never the bundle's."* `README.md` (added lines) tells a stranger the line is *"the genTime of a token that verified."* The claim is false: the value comes from the part of the response the TSA does **not** sign.

**Driven (DB-free, fictional data, no network):** a genuine local-TSA token, re-wrapped with a forged status carrying `Time stamp: Jan  1 00:00:00 2001 GMT`:
- signed CMS token **byte-identical** to the genuine one (`cmp` of `ts -reply -token_out`); `openssl ts -verify -digest <real> -CAfile ca.crt` → **`Verification: OK`**;
- in-tree `verify_export` → **ok=True**, `anchored: card … at 2001-01-01T00:00:00Z`;
- CLI → **exit 0 GREEN**, same `anchored: … at 2001-01-01T00:00:00Z`.
Evidence: `scratchpad/door4483/forge/forge_gentime.out`, `forged.tsr`, `genuine.tsr`.

**Scope (fair to the maker):** this does **not** flip a tampered *root* to GREEN — the anchor's integrity (a pinned-CA token verifies over `digest(root, seq_from, seq_to)`) is intact; the card is genuinely anchored. What is forgeable is the **reported time**, i.e. the one fact an RFC-3161 timestamp exists to certify. Because the verifier is the stranger-facing crown jewel and this attestation is **newly introduced by this unit** (no time was reported before P-1), a hostile bundle dictating an authoritative-looking antedate/postdate is *"an attack path that did not already exist"* — door 4470's own statement of the ruling-89 bar — in exactly the surface the covenant rests on. Threat model fits: the bundle is untrusted by design; the attack needs only bundle-edit rights, no CA/TSA compromise.

**Cure (this unit; owner = P-1's maker):** read genTime from the **signed** `TSTInfo` only — extract the token (`openssl ts -reply -in resp -token_out -out token.der`) and parse the `GeneralizedTime` from the signed content (e.g. `asn1parse` of the verified `TSTInfo`), not from the full `-reply -text` rendering. Do **not** merely anchor the regex to the `TST info:` section header: `statusString` is free UTF-8 and can itself contain `TST info:\nTime stamp: …`, so a section anchor is also defeatable. Add a RED-first witness: a bundle whose signed token is intact but whose unsigned status carries a planted `Time stamp:` line — the verdict's time must be the signed one. Fix is contained to the two `*_gen_time`/`gen_time` functions.

---

## Findings per mandate item

### 1 · Soundness of any-verifies, ordering, reproducibility — SOUND (one caveat = B1's time source).
- **No false GREEN from ordering or from any-verifies.** Every candidate over a card's root is checked with `openssl ts -verify` over `_checkpoint_digest(root, seq_from, seq_to)` against the pinned CA; a tampered root/leaf makes every candidate fail → RED. Driven: bundle (b) below (card whose only checkpoint is a valid pinned token over the *wrong* digest) → both verifiers RED `[timestamp]`, card named. A tampered checkpoint beside a valid one is **named** and the card stays GREEN: bundle (a).
- **Earliest verifying genTime** selected via `min(anchored, key=lambda a: (a[0] is None, a))`; unreadable sorts last. Driven with two valid tokens ~1.1 s apart (local TSA stamps whole seconds — the finest it issues): `test_the_EARLIEST_verifying_genTime_is_the_when_in_EITHER_order` (both verifiers) pass; the "when" is the first token's, inside its signing window, in either list order. (The *value's source* is B1.)
- **Reproducible bytes.** `card_merkle ORDER BY card_id, event_id` and `checkpoints ORDER BY issued_at, checkpoint_id` are total orders (the first is the PK minus `tenant_id`). `test_the_same_store_yields_the_same_BYTES_across_a_PHYSICAL_REORDER` passes: two exports byte-identical, same sha256 after `CLUSTER … pkey` on both tables (heap move asserted via `ctid`). Re-drove it RED under **S2** (dropped the checkpoints ORDER BY): post-CLUSTER sha256 differs (`7d5226c9… != fc06739f…`). S2b (card_merkle order) is only probabilistically observable because its ids are random — but the `ORDER BY card_id,event_id` is a real total order, so reproducibility does not rest on the heap either way.
- **No verdict line depends on list order.** Grepped both verifiers for `dict(…)`/`{… : … for …}`/`by_root` over checkpoints: the only hit is the header comment naming `by_root` as **retired**. The live code iterates `enumerate(checkpoints)` and keys by `checkpoint_id` (falling back to `#i` only when a bundle omits the id, which P-1's producer never does).

### 2 · The two verifiers — AGREE on decodable bundles; DIVERGE on a malformed row (maker finding 1, confirmed). See advisory A1.
Built three bundles from the fixtures on the running worker-4483 DB, ran **both** verifiers over each (`scratchpad/door4483/drive_agree.out`):

- **(a) foreign-authority + pinned + garbage row over the card's root.** in-tree `ok=True`; CLI `exit 0 GREEN`. Both: `anchored: card … (checkpoint <pinned>)`, and `unverified: checkpoint <foreign> [timestamp] …` + `unverified: checkpoint <garbage> [timestamp] …`. **Agree.**
- **(b) card whose only checkpoint is tampered** (valid pinned token over the wrong digest). in-tree `ok=False failed_layer=timestamp`; CLI `exit 1 RED [timestamp]: card …`. Both name the same card and the `unverified:` line. **Agree.**
- **(c) NULL-token row over a card's root.** in-tree `ok=True GREEN`, 3 anchored cards, names `unverified: checkpoint <null> [timestamp] …`. CLI `exit 2 UNUSABLE: the bundle cannot be read (ValueError: a checkpoint carries no RFC-3161 token)`. **DISAGREE**, exactly as the maker disclosed.

**Judgement on (c):** the CLI refuses the **whole tenant's** export at parse (`verify_libration_export.py:233-243`: null `tsa1_ref`, non-base64 token, or missing/out-of-range seq in **any** checkpoint row — including one over no card's root — raises → UNUSABLE, exit 2). `spine.checkpoints` is INSERT-only and anyone with insert rights can add one such row; `tsa1_ref` is nullable in `0002`. So one poison row denies the stranger the ability to verify **any** card for that tenant, forever: a proof-availability denial of service. It **fails safe** (never a false GREEN) and is **pre-existing** (P-1 does not touch that parse block). But P-1 *widens the divergence*: the in-tree verifier (which U11e/U11e-b use to seal) now names the row and stays GREEN, so on the same poisoned bundle the platform seals `resolved` while the stranger's crown-jewel tool says UNUSABLE.

I rule this a **follow-up, not a P-1 blocker**: P-1 neither introduces nor worsens the CLI's parse refusal, and it *net-reduces* the DoS surface (the decodable-garbage tenant-wide false-RED that door 4470 §7 measured in **both** verifiers is cured — bundle (a)). It **must be cured before any AC-1 "a stranger can always verify" claim** (that claim is N4's, per door 4470 A2 — not P-1's; P-1's commit makes no AC-1 claim). The honest cure is the maker's: have the CLI **name** a malformed row (`unverified: checkpoint K [timestamp/merkle]`) and continue, exactly as the in-tree verifier does, so a card resting on a real anchor stays GREEN and one poison INSERT cannot deny the tenant. That narrows `EXPORT_FORMAT`'s UNUSABLE contract (a further dated addendum) and changes the F-1 one-line-verdict witness in `test_third_party_verifier.py` (`test_a_NULL_token_is_unusable_not_a_crash` and kin) — so it is a deliberate contract change for that door, not a silent one.

### 3 · Coupling with U11e-b — CONFIRMED against the bytes; advisory; fix + owner named.
U11e-b's `worker.py:_checkpoint_over` selects the checkpoint over the card's current root with the **latest `issued_at`** (`ORDER BY issued_at DESC LIMIT 1`) and seals `card.proof_finalized{checkpoint_id, export_sha256}` with it. P-1's `verify_export` anchors on **any** checkpoint over the root. These disagree when the newest is not a verifying one.

**Driven** (combined worktree origin/main+P-1+U11e+U11e-b, `scratchpad/door4483/coupling/drive.out`): card with C1 (real, pinned, verifying) and C2 (garbage token over the same root, newer `issued_at`):
- `verify_export.ok = True`, `anchored: … (checkpoint C1)`, `unverified: checkpoint C2 [timestamp] …`;
- `_checkpoint_over() = C2` (the garbage newest) — `is GARBAGE newest: True`, `is real verifying one: False`.

So with a tampered/garbage newest and an older verifying one, **the export is GREEN and the seal names the tampered `checkpoint_id`.** The card's *resolution* is legitimate (it is genuinely anchored by C1), but `card.proof_finalized.checkpoint_id` points at a row that fails verification — a false pointer inside a true seal. Reachable by a hostile INSERT, or non-hostilely after a CA rotation where the newest checkpoint over a root is under a no-longer-pinned authority (door 4470 §6).

**Fix (owner = U11e-b's maker):** either (a) the organ **verifies its `_checkpoint_over` candidate** against the pinned CA before sealing and, on failure, seals a verifying one or holds; or (b) P-1's verdict **exposes the verifying checkpoint ids per card** (the `anchored:` line already carries the earliest-verifying id) and the organ seals that. (a) is the smaller, self-contained change and keeps the defect's fix with the code that owns the selection.

**Landing order:** P-1 is sound standalone and may land in either order relative to U11e-b. The coupling defect lives in **U11e-b's** selection, so the fix belongs with U11e-b (with it, or before its seal is trusted) — it is **not** P-1's to carry. Flag to U11e-b's door and the orchestrator. (This is advisory per the mandate and does not bear on B1.)

**Own-token flip witness under any-verifies — HOLDS.** `test_terminal_organ.test_the_CARDS_OWN_TOKEN_flipped_HOLDS_it_and_ANCHORS_NOTHING` passes on the combined stack: that card has a single checkpoint over its root, so flipping it leaves nothing verifying → RED `[timestamp]` → held, `resolved=0`, no new checkpoint signed. any-verifies does not weaken it. (The coupling in §3 is the orthogonal *two-checkpoint* case the flip witness does not exercise — see A2 witness gap.)

### 4 · Security & privacy — clean (except B1).
- **No network, no real TSA.** No `urllib`/`http`/`.stamp(`/`socket`/`timestamp.digicert|sectigo` in `export.py`, `verify.py`, or the CLI. `tsa.py:stamp` (the only egress) is never called by the unit.
- **No new person-data.** `checkpoint_id` is a uuid (a transport identifier, like `event_id`); `issued_at` deliberately does not travel. Fixtures use fictional uuids and refs only (`dean-rivera`, `ops-lead`, `space-*`, `tpv-…`); no `@`, SSN, or real phone in added lines.
- **CLI parse contract unchanged for a stranger.** `main()` untouched: flags (`--ca`, `--head`, `--openssl`, `--explain`), exit codes 0/1/2 all as before. The removed in-loop "no signed seq range" branch was genuinely unreachable — parse coerces `int(c["seq_from"/"seq_to"])` with a `0 ≤ v < 2**64` bound (raising UNUSABLE) before the merkle loop runs.
- **AST import guard widened by exactly `datetime`** (`test_third_party_verifier.py` allowed-set adds only `"datetime"`; grep confirms the CLI imports only stdlib).
- **SQL tenant scoping.** Every added test statement against `spine.checkpoints`/`cards`/`event_staging` carries `tenant_id` (INSERT columns or `WHERE tenant_id = %s`).

### 5 · Tests — all green; S1a and S2 re-driven RED then restored clean.
Re-run from the p1-4474 root, `SPINE_TEST_WORKER=4483` (container `spine-intake-test-pg-4483`, port 9984), one module per process, `SPINE_LOCAL_TSA_DIR`/`SPINE_TSA_CA` unset. Verbatim:

```
test_tenancy_guard          Ran 11 tests in 16.108s  OK
test_suite_integrity        Ran 6 tests in 23.502s   OK
test_proof_export           Ran 2 tests in 15.394s   OK
test_proof_verify           Ran 13 tests in 18.450s  OK
test_proof_merkle           Ran 2 tests in 15.650s   OK
test_proof_chain            Ran 2 tests in 15.603s   OK
test_third_party_verifier   Ran 13 tests in 17.155s  OK
test_console_ledger         Ran 9 tests in 16.877s   OK
test_full_loop_rehearsal    Ran 1 test in 17.035s    OK
test_living_loop            Ran 18 tests in 25.460s  OK
```

**Re-drove in place (edit → test → `git checkout --` → confirm clean):**
- **S1a** (restore last-wins `by_root` in `proof/verify.py`): `test_ANY_checkpoint_over_the_root_anchors_it_in_EITHER_order` and `test_a_GARBAGE_checkpoint_over_a_cards_root_is_NAMED_and_it_stays_GREEN` → **FAILED (failures=2)** (`reversed`/`as exported` orders go RED). Restored; `git status --porcelain` empty.
- **S2** (drop `ORDER BY issued_at, checkpoint_id` in `proof/export.py`): `test_the_same_store_yields_the_same_BYTES_across_a_PHYSICAL_REORDER` → **FAILED** (post-CLUSTER sha256 differs). Restored; `git status --porcelain` empty.
Both restores confirmed: tree tracked-clean at f0f6d09a.

**Container:** `docker ps -a --filter name=spine-intake-test-pg-4483` present after the run → `docker rm -f -v spine-intake-test-pg-4483` → confirmed gone (0 matches). Not refused.

### 6 · Landing — clean cherry-picks; combined bytes green.
Scratch detached worktree of `origin/main` (`1dbe9ab8`, fetched first), created and **removed** afterward (`git worktree remove --force`, prune; 0 remaining).
- `git cherry-pick --no-commit f0f6d09a` onto `origin/main` → **clean, no conflict** (8 files staged).
- U11e (`701a7d00`) and U11e-b (`ec659138`) are **not yet on main** (confirmed `merge-base --is-ancestor` false; both live only on `origin/claude/u11e-terminal-organ-4467` / `…u11eb-terminal-anchor-4475`). Cherry-picked both after P-1 → **clean** (only `Auto-merging …/test_living_loop.py`, no conflict). The combined proof/verifier diff is **patch-id identical** to P-1's original (`1d8149a6…` both sides) — U11e/U11e-b touch neither `proof/` nor `verifier/`.
- Combined stack tests (worker 4483):
```
test_terminal_organ   Ran 6 tests in 16.881s   OK
test_living_loop      Ran 19 tests in 27.807s  OK
```
The terminal's own-token flip witness holds under any-verifies (see §3).

### 7 · Claims beyond evidence.
- **Maker's report — held.** Ten modules OK (re-run above). S1a/S1b, S2, S3a/S3b each RED under sabotage (S1a and S2 re-driven here; the others witnessed by the passing named tests). S2b "red only probabilistically" — confirmed by construction (random `card_merkle` ids), and immaterial because `ORDER BY card_id,event_id` is a total order.
- **Maker outside-unit findings — advisory (below):** (1) the CLI/in-tree DoS + divergence (A1); (2) shared scratchpad collision (A3); (3) stale line refs (A4); (4) public mirror sync (A5); (5) one extra openssl call per verifying checkpoint (A6).

---

## Advisory

- **A1 — CLI whole-bundle UNUSABLE on one malformed checkpoint row = proof-availability DoS + verifier divergence** (maker finding 1). Decided in §2: follow-up, must precede any AC-1 "a stranger can always verify" claim (N4's, not P-1's); honest cure = CLI names the row and continues, a dated `EXPORT_FORMAT` narrowing + F-1 witness change under `test_third_party_verifier`'s door.
- **A2 — P-1 × U11e-b coupling: the seal can name a non-verifying checkpoint while GREEN.** Confirmed in §3. Owner U11e-b; fix = verify the `_checkpoint_over` candidate before sealing (or seal a verdict-confirmed id). Landing may be either order; the fix rides with U11e-b. Add a `test_terminal_organ` witness for the two-checkpoint (older-verifying + newer-tampered) case, which the current own-token flip witness does not reach.
- **A3 — shared scratchpad collision** (maker finding 2). The brief itself notes a generic-name overwrite today; I confined all scratch to `scratchpad/door4483/`. Process hygiene: doors should namespace scratch by worker id.
- **A4 — stale line refs to `proof/export.py`** (maker finding 3). `packages/spine/tenancy.py:42` and `packages/spine/tests/test_tenancy_guard.py:397,401` cite `proof/export.py:106` / `:72-76`; P-1 shifted `export_card`'s body (the `card_merkle`/`checkpoints` reads are now ~`:111`/`:117`). The prose claim (each guarded caller carries its own `WHERE tenant_id = %s`) remains true; only the line numbers drift. Cosmetic; fix on next touch of those files.
- **A5 — public mirror sync** (maker finding 4). `verifier/README.md:97` points at `github.com/librationhq/libration-export-verifier`; the CLI/README/EXPORT_FORMAT changes need syncing there. Out of this repo — could not verify the mirror from here.
- **A6 — one extra `openssl ts -reply -text` per verifying checkpoint** (maker finding 5). In-tree: `_verify_rfc3161` + `_gen_time` = 2 calls per verifying checkpoint (was 1); non-verifying still 1. CLI similar. Minor; the whole-tenant per-beat export already dominates (U11e A3). Note: the cure for **B1** (extract + parse the signed token) keeps this same one-extra-call cost, so B1's fix is not a perf regression.

## Could not verify
- The public mirror repo (A5) — external, not fetched (no network).
- B1's exploit was driven with the **local test TSA**; a production DigiCert/Sectigo response has the identical `TimeStampResp` shape (unsigned `PKIStatusInfo` wrapping the signed token), so the reasoning carries, but I did not (and per walls must not) exercise a real TSA.
- Two valid tokens "minutes apart" were driven ~1.1 s apart (the local TSA's whole-second granularity); the earliest-selection logic is order-independent by construction, so the finer gap adds nothing.

## Walls honoured
No `sheets/`, `exchange/…-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`, or vault read; greps scoped to `packages/ verifier/`. No network, no real TSA, no `stamp`. No key or person-data printed (fictional fixtures only). No full oracle, `land.sh`, `crucible/boot.sh`, or `test_fictional_register.py` run. Only the id-named container touched; no `pkill`, no `&`-chains. Review worktree left tracked-clean at f0f6d09a; scratch worktree and container removed. Spawned no agents.

REFUSED
