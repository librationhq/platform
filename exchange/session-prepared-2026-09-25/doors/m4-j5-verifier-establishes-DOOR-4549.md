# DOOR 4549 — M-4, journey rehearsal 5 of 5: the Verifier, establishing what happened (maker 4548)

Written at 2026-09-25T07:43:39Z (UTC, from the clock in the writing command). Door: worker 4549 (Opus 5.5, xhigh). I made none of this unit and spawned no agents. I wrote nothing into any checkout. Every sabotage was planted only in my throwaway worktree (`scratchpad/4549/wt`, detached at the tip), restored with `git checkout --`, and followed by a porcelain check that asserted the tree empty. The worktree has since been removed. All scratch evidence named below is under `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/4549/`, which is volatile.

## 1 · The tip and the bytes

- **Tip reviewed:** `f879b49590ce86a7d4f0101cb2ed24e46aa2cb83`, one commit on `9cda4210` (`git log --oneline -3 f879b495`).
- **`origin/main` at my start** (07:17:57Z): `8ca02dcf`. Two records commits sit after `9cda4210`: `d107ad49` and `8ca02dcf`.
  - `git diff --stat 9cda4210 origin/main -- ARCHITECTURE_MAP.md packages tools verifier evals db web` prints nothing. The drift is eight `exchange/investigations/*.md` files and `session/HANDOFF_LOG.md`.
  - `git merge-tree --write-tree origin/main f879b495` exits 0.
- **`git diff --stat 9cda4210 f879b49590ce86a7d4f0101cb2ed24e46aa2cb83`**, verbatim:
  ```
   ARCHITECTURE_MAP.md                                |   3 +-
   .../tests/test_journey_5_verifier_establishes.py   | 317 +++++++++++++++++++++
   2 files changed, 319 insertions(+), 1 deletion(-)
  ```
  The diff names only the module and the map, so no product file differs from `9cda4210`.
- **`python3 tools/archmap.py --check`** (run in the worktree): `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap-exit=0`. `git diff 9cda4210 f879b495 -- ARCHITECTURE_MAP.md` contains exactly two changes:
  - line 838 goes from `**131 files** (…; 125 match …)` to `**132 files** (…; 126 match …)`;
  - one list line is added: `` - `test_journey_5_verifier_establishes.py` ``.

### The maker's figures, driven (brief item 7)

| figure the maker states | driven by | result |
|---|---|---|
| module 317 lines, +317/−0 | `git show f879b495:<module> \| wc -l`; `git diff --numstat 9cda4210 f879b495` | 317; `317 0` ✓ |
| map 1417 lines, +2/−1 | same | 1417; `2 1` ✓ |
| module sha256 `dd1a7d86df788507` | `git show f879b495:<module> \| shasum -a 256` | `dd1a7d86df788507b26476e3…` ✓ |
| map sha256 `df04c90d45ef5a4f` | same | `df04c90d45ef5a4fdae6b02e…` ✓ |
| 319 added lines | `evals/check_landing.py` person-data line | `clean over 319 added line(s) in 2 file(s)` ✓ |
| 1 test in the module | the unittest run | `Ran 1 test` ✓ |
| 126 modules; 6 shards of 21; J-5 in shard 6 | `discover()`, `partition(mods, n)`, `check_complete()` imported from `evals/statespec_shards.py` (never `main()`), with n = `min(6, cpus−2)` = 6 on 10 CPUs | `discovered: 126 J5 in discover(): True`; `check_complete problems: [] shard sizes [21, 21, 21, 21, 21, 21] J5 in shard [6]` ✓. CI also partitions at 6 (`SPINE_SHARDS: 6`, `.github/workflows/ai-code-gates.yml:88,106`, read only) |
| 131→132 / 125→126 | the map diff above | ✓ |
| `RETURN_HOLDS` holds 9 words at line 203 | `git show 9cda4210:packages/spine/notify/correction.py`, AST `literal_eval` | `line 203 count 9` ✓ |
| `HEDGED` at `test_capability_ledger.py:140`, five hedged witnesses | `grep -n` and `sed -n 125,150p` | line 140, five entries ✓ |
| base modules: 1 / 20 / 1 tests | my runs (§5) | ✓ |
| 44 events; 6 stranger runs | my capture (§4) | 44 and 6 on my run too ✓. This is a run fact, not a constant |
| the five sabotages red at 190/218/256/279/307, "+2 lines" after a later docstring edit | my re-drive (§3) | red at 192/220/258/281/309, which is +2 on each ✓ |
| tokens 327,789, ~91 tool calls, wall 06:51:31Z–07:15:59Z | — | could not verify (see Could not verify) |

## 2 · The legs

| leg | property | refusal | organ or seam | verdict |
|---|---|---|---|---|
| ① privacy (J-all.privacy) | the export is the operator's to fetch | a cookieless `GET /api/console/cards/{card}/export` → 401; the detail contains "no witnessed session"; the body carries neither the card id, `loop-okafor` nor `member_ref` (module lines 190–196) | **real route**: the app through TestClient, behind `require_operator` | **HOLDS.** s1 turns it red at line 192 |
| ② the verdict (J-5) | the route's bytes, written to a file, are GREEN in the published CLI's own process with `--ca` and `--head` pinned. The head is read from `spine.chain_state` (the borrowed `_skeptic`, `test_living_loop.py:2498–2531`) | carried by ④. My d4a (tail dropped from the served bytes) and d4b (payload altered, not re-hashed) are each RED here | **real route + subprocess CLI** | **HOLDS.** d4a and d4b turn it red at line 201 |
| ③ what happened (J-5, U11i) | the card's literals are in order. The tail is this card's `card.reterminalized`, with `from_correction == [the correction]` and `prior_terminal == "resolved"`. That correction is a `correction.issued` in the bundle, and `checkpoint_id` is a checkpoint in the bundle. `correction.issued` and `card.reopened` are human/`dean-rivera`; the return is `system_job`/`worker.terminal`. The operator's second fetch equals the verified events | — (carried by ④) | reads the file the CLI verified (the artifact). Event ids come through the ledger **route**, and `_tuple_of` is a direct DB witness read | **PARTIAL.** s2, d5 and d7 turn it red (lines 220, 236, 231). The docstring's "the humans' acts under their names" is asserted for two acts only, and two forged approvals (d1, d2) leave it green → **B1** |
| ④a a flipped byte | — | one hex character of the correction id in the return's payload → exit 1, `RED [canonical]: event seq <tail>` | **subprocess CLI** | **HOLDS.** s3 at line 258 |
| ④b a rewritten tail event | — | the return is rewritten to `from_correction: []`, and its canonical bytes, row hash and leaf are re-derived. Pinned → exit 1, `RED [truncation]`. Unpinned → exit 1, `RED [merkle]: card … — no checkpoint carries` | **subprocess CLI** | **HOLDS.** s4 at line 281 |
| ④c a planted imprint | the honest bundle is GREEN by the ESS path first (exit 0, "the ESS wrinkle path" in `--explain`) | a genuine token over another digest, whose unsigned status carries this card's digest hexdump → exit 1, `RED [timestamp]: card …`, plus the `unverified: checkpoint … [timestamp]` line | **subprocess CLI** with the verifier arc's `openssl` shim (`test_third_party_verifier.py:202–211`) | **HOLDS.** s5 at line 309 |

**Faked legs: none found.** Every stand-in is named in the docstring: the stubbed model, `FakeWire`, the local test TSA, the ESS shim, and D-7's `record_poll` and protect `UPDATE` seams, inherited from `_to_the_gate`. No leg would pass on an empty system. ①'s `assertNotIn` checks are trivially true of a flat refusal, but its 401 is not: s1 turns it red.

**"Not walked" against the ledger's rows (`exchange/CAPABILITY_LEDGER.md` at the tip):**
- **J-5 (line 219).**
  - "A stranger verifies an operator-fetched export with the published CLI" is walked (②).
  - "The as-of question cannot be asked (AC-9)" is named, and I drove the claim. `git grep -n "as_of\|asof\|at_time\|valid_time" -- packages/spine/api packages/spine/console packages/spine/proof packages/spine/store` prints one line, `packages/spine/api/app.py:864`, which is a `member_contacts` column list. The CLI's filter `over = sorted((o for o in checkpoints if o[1]["root_hash"] == root), …)` is at `verifier/verify_libration_export.py:429`, so the CLI judges only checkpoints over the current root. The docstring's claim holds.
- **J-1.appeals (line 229).** Named. `git grep -c "spine.appeals" -- packages ':!packages/spine/tests'` exits 1 (no match), and `git grep -n -E '@(router|app)\.(get|post|put|patch|delete)\(.*appeal' -- packages/spine/api` exits 1. Nothing produces an appeal.
- **J-all.privacy (line 228).**
  - ① is walked, and the export's reach is named: the bundle is the tenant's whole chain, and the honest bundle's `correction.issued` carries the harmed ref.
  - The rest of that row is not on this journey's route or has no production caller: the shred home has "0 production call sites" (`evidence/maps/journeys-2026-09-24.md`, J5 (a)).
- **Nothing unwalkable is claimed.** Two walkable refusals on this journey's own routes are neither walked nor named (A2).

## 3 · The sabotages

### The maker's five, re-driven

Driver: `replant.sh`. It runs `git apply` on the maker's own diff (copied from `scratchpad/4548/`), then `SPINE_TEST_WORKER=4549 python3 -m unittest packages.spine.tests.test_journey_5_verifier_establishes > <run.txt> 2>&1`, reading the exit status directly with no pipe. It then runs `git checkout --` and asserts the porcelain is empty. All five restored clean.

| σ | hunk (the maker's diff) | exit | first failing line and assertion (copied from `maker-<σ>.run.txt`) |
|---|---|---|---|
| s1 | `console_api.py`: drop `Depends(require_operator)` from `console_card_export` | 1 | line 192: `AssertionError: 200 != 401` (①) |
| s2 | `worker.py`: `"from_correction": ids` → `[]` | 1 | line 220: `AssertionError: Tuples differ: ([], 'resolved') != (['ed9a069b-7711-4b7f-beb3-fe3984b6d6e6'], 'resolved')` (③) |
| s3 | CLI canonical check → `if False and …` | 1 | line 258: `AssertionError: 0 != 1 : GREEN: 1 anchored card(s); all 44 events covered and verified against your CA bundle(s) (head pinned and reached)` (④a) |
| s4 | CLI `if expected_head is not None:` → `if False:` | 1 | line 281: `AssertionError: False is not true : RED [merkle]: card … — no checkpoint carries this card's recomputed Merkle root` (④b) |
| s5 | CLI `if imprint != digest_hex:` → `if False:` | 1 | line 309: `AssertionError: 0 != 1 : a PLANTED imprint anchored a digest no token signed: …` (④c) |

**5 of 5 red, each at the leg the maker claimed.**

### Mine

Driver: `door_sabotage.py`. It makes one named replacement at a pinned line and asserts the result is exactly one `@@` hunk with two changed lines. It saves the diff, runs the module the same way, runs `git checkout --`, and asserts the porcelain is empty. All seven restored clean. The diffs and runs are `<name>.diff` and `<name>.run.txt`. (There is no d6: it was drafted and not planted.)

| σ | one-hunk change | J-5 | evidence |
|---|---|---|---|
| **d1 · a forged approval, sealed as the machine** | `notify/compose.py:876`: `"_actor": {"type": "human", "ref": approver_ref}` → `{"type": "system_job", "ref": "worker.beat"}` | **GREEN, exit 0 (`Ran 1 test in 27.019s` `OK`). NOT CAUGHT** | Re-run under `capture.py`: in the route export, `18 notice.approved system_job worker.beat` and `39 notice.approved system_job worker.beat`. CLI #1 exit 0, `GREEN: … (head pinned and reached)` |
| **d2 · a forged approval: the confession signed by another seat** | `notify/confession.py:1368`: `approver_ref=actor_ref,` → `approver_ref="ops-lead",` | **GREEN, exit 0 (`Ran 1 test in 24.543s` `OK`). NOT CAUGHT** | Under capture: `18 notice.approved human dean-rivera`, `39 notice.approved human ops-lead`. CLI #1 exit 0, GREEN |
| **d3 · an expired notice flies** | `notify/dispatch.py:258` (the claim fence): `(n.expiry IS NOT NULL AND n.expiry <= now()) AS expired` → `false AS expired` | **GREEN, exit 0. NOT CAUGHT** | J-5 authorizes its confession with a two-day expiry and walks no expiry. Not a claimed leg (A1) |
| **d4a · an export altered before the stranger's process: the tail dropped** | `api/console_api.py:1501`: the served bundle drops its last event | **RED, exit 1** | line 201 (in `_skeptic`, `test_living_loop.py:2526`): `AssertionError: 1 != 0 : RED [truncation]: the chain head is seq 43, not the pinned head seq 44 — a trailing card may have been deleted after export` (②) |
| **d4b · an export altered: a payload changed, not re-hashed** | `api/console_api.py:1501`: `correction.issued`'s `harmed_recipients` emptied in the served bundle | **RED, exit 1** | line 201: `RED [canonical]: event seq 35 — the canonical bytes do not reflect the event's own columns` (②) |
| d5 · the return names a checkpoint the bundle does not carry | `worker.py:1427`: a constant id before `_checkpoint_over(` | **RED, exit 1** | line 236: `AssertionError: '00000000-0000-4000-8000-0000000000c0' not found in {…}` (③) |
| d7 · the machine's return sealed as a human | `worker.py:1431`: `**_actor("worker.terminal")}` → a human `dean-rivera` actor | **RED, exit 1** | line 231: `AssertionError: ('card.reterminalized', 'system_job', 'worker.terminal') not found in {…}` (③) |

The CLI by hand, **on the captured honest export** (an export altered before the stranger's process; `forge_by_hand.py`, the CLI in its own process, the CA and head pinned):
- the confession's `notice.approved` `actor_ref` renamed in the file → exit 1, `RED [canonical]: event seq 39 — the canonical bytes do not reflect the event's own columns`;
- the same rename, with the forger re-deriving that event's canonical bytes, row hash and leaf → exit 1, `RED [chain]: event seq 40 — prev_hash is not the prior row's row_hash (genesis-rooted linkage broken)`.

The CLI refuses a forged approval **in the file**. It cannot refuse one the product sealed faithfully (d1, d2); only a reader of the verified bundle can, and in this module that reader is ③.

## 4 · The stranger's process

- **② is the borrowed `_skeptic`** (`test_living_loop.py:2508–2529`).
  - The head comes from `SELECT head_seq, head_hash FROM spine.chain_state`.
  - The call is `subprocess.run([sys.executable, VERIFIER, path, "--ca", ca_path, "--head", f"{head_seq}:{bytes(head_hash).hex()}"], capture_output=True, text=True, timeout=600)`.
  - It asserts `returncode == 0`, stdout starting `GREEN:`, and `head pinned and reached`.
- **④ is the module's `_stranger`** (lines 117–126).
  - The call is `subprocess.run([sys.executable, tpv.VERIFIER, path, "--ca", self.ca_path, *args], capture_output=True, text=True, timeout=600)`.
  - Every ④ call passes `--head <tail seq>:<tail row_hash>` except the one deliberately unpinned ④b leg.
- **`VERIFIER`** = `<repo>/verifier/verify_libration_export.py` (`test_third_party_verifier.py:55–56`), the published CLI.
- **Nothing is judged in-process.** The module imports `_canonical` (`proof/verify.py`), `leaf_hash`, `merkle_root`, `checkpoint_digest` and `make_query` only to forge ④b's bytes and to plant ④c's token. Every verdict the module asserts is the subprocess's exit status and words.
- **Captured.** `capture.py` runs the unchanged module and wraps `subprocess.run` to copy each bundle and CA handed to the CLI. The run was green (`Ran 1 test in 28.835s` `OK`) and made **6** CLI runs (`argv.jsonl`):
  - `proof.json` exit 0 `GREEN: 1 anchored card(s); all 44 events covered and verified against your CA bundle(s) (head pinned and reached)`
  - `flipped.json` exit 1 `RED [canonical]: event seq 44 — the canonical bytes do not reflect the event's own columns`
  - `rewritten.json` exit 1 `RED [truncation]: the chain head is seq 44, not the pinned head seq 44 — a trailing card may have been deleted after export`
  - `rewritten-unpinned.json` exit 1 `RED [merkle]: card 38d7ce81-4d20-4444-ac7f-619d47d3d121 — no checkpoint carries this card's recomputed Merkle root`
  - `honest-ess.json` exit 0 and `planted.json` exit 1. Their first lines are the `--explain` transcript. The module's own assertions on their verdicts held, because the run was green.
- **By hand, once, on the route export the module produced** (`cap-honest/01-proof.json`, sha256 `8c87c0dd3dba1ffef39550c17587e25cf01bf73bc3b5bd9035c89fd847bc3d08`):
  ```
  $ python3 verifier/verify_libration_export.py 01-proof.json --ca ca.crt --head 44:91454842c7f021fee61c8335b41c352728344339604642a9e8665f323d096eaf
  exit=0
  GREEN: 1 anchored card(s); all 44 events covered and verified against your CA bundle(s) (head pinned and reached)
  anchored: card 38d7ce81-4d20-4444-ac7f-619d47d3d121 at 2026-09-25T07:31:07Z (checkpoint 87f38cdc-0a12-4448-a68d-b9a1bddc650e)
  ```
  Unpinned, the same file gives exit 0 with `GREEN: … (HEAD NOT PINNED — a deleted trailing card is undetectable; pass --head SEQ:ROWHASH_HEX to close it)`.

## 5 · The base modules (on the tip)

Each was run as its own command: `SPINE_TEST_WORKER=4549 python3 -m unittest packages.spine.tests.<m> > base-<m>.txt 2>&1`, with the exit status read directly.
- `test_full_loop_rehearsal` → exit=0, `Ran 1 test in 25.388s`, `OK`
- `test_living_loop` → exit=0, `Ran 20 tests in 50.518s`, `OK`
- `test_walk_join` → exit=0, `Ran 1 test in 20.059s`, `OK`
- The unit itself → exit=0, `Ran 1 test in 25.719s`, `OK` (`green-j5.txt`)

This machine runs `Python 3.14.3` and `OpenSSL 3.6.3 9 Jun 2026`.

## 6 · The walls

- **Fictional data only.** `grep -n -E "@|555|\+1|http|[0-9]{3}-[0-9]{4}"` over the module finds nothing: it types no address, number or URL. Every name is a living-loop fixture handle. `python3 evals/check_landing.py --base 9cda4210a376… --head f879b49590ce…` exits 0: `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`; `person-data: ✓ clean over 319 added line(s) in 2 file(s)`; `check_landing: ✓ all five checks clean`.
- **No sealed file, no product change, no new dependency, migration or mechanism.** The diff has two files: one test module and the regenerated map.
- **The ledger is not edited.** It is not in the diff.
- **Nothing from the vault; no walled path opened.** My searches were path-scoped to `packages/`, `verifier/`, `evals/`, `tools/` and the named records. None printed a walled path.
- **The proposed ledger text (maker §4):**
  - **J-5: AMBER, no state move.** This is true to the row's law: the as-of leg is unbuilt, so the row can never be GREEN, and every witness drives the OpenSSL path doors 4506/4510 could not verify on CI. The added sentence is true of what the module witnesses (§2, §3): "walks a returned card (U11i) to that verdict, reads the return from the bundle alone, and the CLI refuses a flipped byte, a rewritten tail event and a planted imprint". It does not repeat B1's overclaim.
  - **J-1.appeals stays RED.** True.
  - **The optional witness appends** (J-all.privacy, R-S8.tamper, R-S8.truncation) are true as additional witnesses. On R-S8.truncation, see A4.
  - **The `HEDGED` entry** is right. The module drives the same subprocess-CLI and OpenSSL path as the five hedged witnesses, and the entry is the hand's checker change.

## BLOCKING

**B1. Leg ③ claims "the humans' acts under their names", and a forged approval passes it.** Row ③ of the docstring's leg table (module line 21) says the stranger establishes "the humans' acts under their names". Its WHICH SIDE OF THE LINE paragraph (lines 26–28) counts approve and confess among the human acts. The assertion that carries the claim (lines 226–231) checks only two acts, `correction.issued` and `card.reopened`, as human/`dean-rivera`. I planted two one-hunk forged approvals and the module stayed green on both (exit 0, `Ran 1 test … OK`; `d1-approval-sealed-as-machine.run.txt`, `d2-confession-approver-forged.run.txt`). d1 (`packages/spine/notify/compose.py:876`) seals every `notice.approved` as `system_job`/`worker.beat`. In the route export captured under it, both approvals carry the machine's name (seq 18, the notice; seq 39, the confession). d2 (`packages/spine/notify/confession.py:1368`) binds the confession to `ops-lead` instead of the human who named the harm, and the export shows `39 notice.approved human ops-lead`. In both runs the published CLI was GREEN with the head pinned, which is correct. The product sealed those names faithfully, and the fold hands this question to whoever reads the chain (`packages/spine/store/fold.py`, the comment above line 410: "a declared machine is a producer's own claim, sealed FAITHFULLY, and answered one layer up"). In this module that reader is ③, and it does not ask. The door brief names a forged approval as a required sabotage and makes a missed sabotage on a claimed leg blocking. **The cure is the orchestrator's to dispatch; I make none.** Either (a) make ③ assert what it claims: every `notice.approved` on this card is `("human", loop.SEAT)`, and the confession's approver is the correction's own actor. The bundles captured under d1 (`system_job`) and d2 (`ops-lead`) show such an assertion would go red on both; that is inferred from the captured bytes, not run. Or (b) narrow the docstring's ③ and the maker's §2 to the two acts actually asserted, and name the approvals' actors as unasserted. (a) is what the maker's brief asked for ("a forged approval refused").

## Advisory

- **A1. An expired notice flying (d3) is not caught by J-5, and J-5 claims no expiry leg.**
  - The hunk is the claim fence's expiry leg, `notify/dispatch.py:258`. It is not in the docstring, and J-5's rows (J-5, J-1.appeals, J-all.privacy) do not carry it. The confession here is authorized with a two-day expiry.
  - The covenant has a named witness elsewhere, `test_living_loop::LivingLoop::test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it`. I did not run it under d3 (see Could not verify).
- **A2. Two walkable refusals on J-5's own routes are neither walked nor named.**
  - The first is the export route's flat 404 for a card id that is not on this campus (`api/console_api.py:1500–1510`, `_FLAT_MISS`). That route's docstring calls it the answer that keeps an enumeration oracle shut. The second is the ledger route's own 401 without a session: `GET …/ledger` is in J-5's organ column, and this module uses it but never refuses at it.
  - The docstring claims neither, so neither blocks. Walking them, or naming them among the legs not walked, would complete the account.
- **A3. The docstring's not-walked list omits the blob-substitution check.** `evidence/maps/journeys-2026-09-24.md`, J5 (c): "Substituted content blob behind an intact chain: not checked" (AC-12). It is outside the three rows the brief names. It is unbuilt, so naming it is the whole cure.
- **A4. The CLI's words for a rewritten head mislead, as the maker's open concern 1 says, and I confirm them from my capture.**
  - My capture prints `RED [truncation]: the chain head is seq 44, not the pinned head seq 44 — a trailing card may have been deleted after export`. The CLI states a seq unequal to itself and blames a deletion. That is an owed wording unit in `verifier/verify_libration_export.py`, not this unit.
  - R-S8.truncation's row says "in both verifiers". J-5's ④b witnesses only the published CLI, and it witnesses a rewritten head rather than a dropped tail. My d4a shows that a dropped tail in the route's export is refused as truncation at ②. As an additional witness the append is true.
- **A5. The commit body names three of the docstring's four legs not walked.** It lists the as-of question, the appeal and a person's own record. It omits the export's reach (G-A16-c), which the docstring and the maker's §3 both carry.
- **A6. The branch stands on `9cda4210`, and `origin/main` is now `8ca02dcf`.** The drift touches no path the map reads, and `git merge-tree` is clean. Re-cutting from current main is the hand's landing act.
- **A7. Shard co-residence was not run.** The runner puts one shard's 21 modules in ONE process (`evals/statespec_shards.py:353–356`), so J-5 shares a process with 20 others in shard 6. It borrows LivingLoop's `setUpClass`, which sets the same three env vars LivingLoop sets, but not LivingLoop's `setUp` (`_close_the_circuit`). That is harmless for one test on a fresh database. The module was green alone; I did not run it inside its shard, because the oracle is not mine to run.
- **A8. Hygiene: I removed a test container of mine that one of my base-module runs left behind.** After the three base-module runs, `spine-intake-test-pg-4549` was still up, created 07:35:34Z (inside that run window). I did not establish which module leaves it. I removed my own container with `docker rm -f -v spine-intake-test-pg-4549` (exit 0), and `docker ps -a` then lists 0 containers matching `pg-4549`. No other worker's container was touched.

## Could not verify

- **CI's interpreter and OpenSSL.** CI pins Python 3.12, and doors 4506/4510 could not verify its OpenSSL 3.0.x. I only compiled the module's source in memory under the local `python3.12` (3.12.14), which succeeds. **That is a syntax check, not a run.** A local green is not a CI green, and the hedge stands.
- **Whether other modules refuse d1, d2 or d3.** By reading only: `test_full_loop_rehearsal.py:1026` and `test_walk_join.py:340` assert `("notice.approved", "human")`; `test_confession.py:876–885` reads a confession's actor and approver; and the living loop's expired-apology test exists. **None was run under these sabotages, so their catching them is not established.**
- **The module inside its shard's shared process** (A7).
- **The maker's own counters:** tokens (327,789), tool calls (~91) and wall time (06:51:31Z–07:15:59Z). I also did not see the maker's own runs beyond the five diffs I re-applied and its scratch files, which I listed but did not audit. Run facts such as card ids, the head hash and durations differ from run to run. The 44-event count and the 6 CLI runs matched on my capture.

## Cost

- **Tokens:** by my session counter, 14,987,763 left at my first tool result and 14,776,980 left at the reading before this write, so **210,783 consumed** between them. The report write and the hand-back are not counted.
- **Tool uses:** about 86, counted by hand from this session. That is not a machine count.
- **Wall time:** 07:17:57Z (first command) to 2026-09-25T07:43:39Z (this report).
- **Test compute** (container `spine-intake-test-pg-4549`, one run at a time):
  - the J-5 module 16 times: 1 green, 1 green under capture, 5 maker sabotages, 7 of mine, and 2 capture re-runs for d1 and d2;
  - the three base modules once each;
  - plus the CLI by hand 4 times: honest pinned, honest unpinned, and the two forged-approval files.

*Verdict on `f879b495`, written 2026-09-25T07:43:39Z: REFUSED (B1).*

---

## RE-CHECK — `1119e872`, the maker's cure for B1 (appended 2026-09-25T08:04:13Z UTC, from the clock in the writing command)

The same door, worker 4549. I asked for this re-check and spawned no agents. It ran in a fresh throwaway worktree, `scratchpad/4549/wt2`, detached at `1119e872a25c22de20e0df7c1075a594f18ba738`. Every plant was restored with `git checkout --` and followed by a porcelain check that asserted the tree empty, and the throwaway has been removed. I read the maker's report §9 (`scratchpad/makers/m4-j5-verifier-establishes-MAKER-4548.md`, lines 185–288) whole.

### The bytes

- `git log --oneline 9cda4210..1119e872` lists two commits: `1119e872 test: journey 5's leg ③ asserts every approval's human from the bundle alone (door 4549 B1); …` and `f879b495 …`. `git merge-base --is-ancestor f879b495 1119e872` exits 0, so this is a fast-forward.
- `git diff --stat 9cda4210 1119e872`, verbatim:
  ```
   ARCHITECTURE_MAP.md                                |   3 +-
   .../tests/test_journey_5_verifier_establishes.py   | 345 +++++++++++++++++++++
   2 files changed, 347 insertions(+), 1 deletion(-)
  ```
  Excluding those two paths from `git diff --stat 9cda4210 1119e872` prints nothing, and so does `git diff --stat f879b495 1119e872 -- ARCHITECTURE_MAP.md`: the cure leaves the map alone. `git diff --numstat f879b495 1119e872` gives `37 9` on the module only.
- The module at `1119e872` has 345 lines and sha256 `6c57fdbba443e96148d658b2f813d2858f7bf778f691189d8f3961440f33616a`, which is the maker's `6c57fdbba443e961` ✓.
- `python3 tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` and exits 0.
- `python3 evals/check_landing.py --base 9cda4210a37651d7d04307e6afe46e7abb8083de --head 1119e872a25c22de20e0df7c1075a594f18ba738` exits 0: `2 commit(s)  2 path(s)`, `sealed set: ✓`, `trailers: ✓ 2 commit(s)`, `person-data: ✓ clean over 347 added line(s) in 2 file(s)`, `check_landing: ✓ all five checks clean`.

### My two forged approvals, re-planted on the cure (`door_sabotage2.py`, the same hunks as the first pass)

| σ | exit | the failure, copied from `re-<σ>.run.txt` |
|---|---|---|
| d1 · every approval sealed as the machine (`notify/compose.py:876`) | **1** | `File "packages/spine/tests/test_journey_5_verifier_establishes.py", line 255` … `AssertionError: {'898[33 chars]': ('system_job', 'worker.beat'), 'e2a7ad60-d3[53 chars]at')} != {'898[33 chars]': ('human', 'dean-rivera'), 'e2a7ad60-d388-46[43 chars]ra')}` … `: an approval on this card names someone other than the human who made it — the machine, or another seat than the one that named the harm`; `Ran 1 test in 26.234s`, `FAILED (failures=1)` |
| d2 · the apology's approver bound to `ops-lead` (`notify/confession.py:1368`) | **1** | line 255: `AssertionError: {'e6d[64 chars]347e803-2561-4ed0-b80b-d55156445817': ('human', 'ops-lead')} != {'e6d[64 chars]347e803-2561-4ed0-b80b-d55156445817': ('human', 'dean-rivera')}`; `Ran 1 test in 25.899s`, `FAILED (failures=1)` |

Both of B1's plants **now fail at leg ③, as the maker claims.** Line 255 is ③'s approvals assertion. The maker's "line 249" was measured before the final docstring added 6 lines above it, and 249 + 6 = 255. `_skeptic` is at line 218, so ② (the CLI's GREEN with the head pinned) held before each failure.

### A third plant of my own, on the approvals (the same driver)

| σ | one-hunk change in `notify/compose.py` (`record_approval`'s seal) | J-5 | the bundle the stranger verified (captured under the plant) |
|---|---|---|---|
| **e1 · an extra approval by a second human, sealed BEFORE the real one** | line 871: stage a second `notice.approved` with the same `notice_id`/`approval_id` and `"_actor": {"type": "human", "ref": "ops-lead"}`, before the real one | **GREEN: exit 0, `Ran 1 test in 27.425s`, `OK`. NOT CAUGHT** | `18 human ops-lead` and `19 human dean-rivera` on notice `035d5810…`; `40 human ops-lead` and `41 human dean-rivera` on notice `00fc3f48…`. CLI #1: exit 0, `GREEN: 1 anchored card(s); all 46 events covered and verified against your CA bundle(s) (head pinned and reached)` |
| e2 · the same extra approval, sealed AFTER the real one | line 876: the same second INSERT appended after the real one | **RED: exit 1** at line 255, `AssertionError: {'318[42 chars]n', 'ops-lead'), 'a8caa457-…[28 chars]ad')} != {'318[42 chars]n', 'dean-rivera'), …}` | `18 dean-rivera`, `19 ops-lead`; `40 dean-rivera`, `41 ops-lead`. CLI GREEN, 46 events |
| e3 · an approval whose notice id points at a notice not on this card | line 875: `"notice_id": notice_id,` → `"notice_id": "00000000-0000-4000-8000-0000000000aa",` | **RED: exit 1** at line 255, `AssertionError: {'00000000-0000-4000-8000-0000000000aa': ('[18 chars]ra')} != {'a75a6071-…': ('[84 chars]ra')}` | both approvals name the absent notice. CLI GREEN, 44 events |

### Leg ③: the docstring read against the code

- **What the docstring claims.** Line 21, the ③ row: *"BOTH approvals on the card — the notice's and the apology's — name that human, never the machine and never another seat, and the apology's approver is the correction's own actor (C1b)"*. The refusal column says ③ is the reader that refuses a forged approval the product sealed faithfully.
- **What the code does** (lines 249–258). It builds `approvals = {e["payload"]["notice_id"]: (e["actor_type"], e["actor_ref"]) for e in this_card if e["literal"] == "notice.approved"}` and asserts it equals `{notice: ("human", loop.SEAT), confession: named}`. `named` is the correction's actor, itself asserted to be `("human", loop.SEAT)`.
  - The correction's actor, the machine refusal, the other-seat refusal on the one approval of each notice, and the apology's binding to the correction's actor are all asserted. d1, d2, e2 and e3 prove it.
- **What it misses.** A dict keeps ONE actor per notice id: the last sealed. A second approval on the same notice is visible only if it seals last. e1 and e2 are the same forgery in the two orders: e2 is caught and e1 is not. The docstring's "BOTH approvals … never another seat" and §9's "there can be no missing or extra approval" (maker's report, line 196) are both refuted by e1. Under e1 the verified bundle carries FOUR approvals on the card, two of them by a seat that never acted, and the module is green.

### Green on `1119e872`

Each was its own command, `SPINE_TEST_WORKER=4549 python3 -m unittest packages.spine.tests.<m> > re-green-<m>.txt 2>&1`, with the exit status read directly:
- `test_journey_5_verifier_establishes` → exit=0, `Ran 1 test in 25.677s`, `OK`
- `test_full_loop_rehearsal` → exit=0, `Ran 1 test in 24.518s`, `OK`
- `test_living_loop` → exit=0, `Ran 20 tests in 47.738s`, `OK`
- `test_walk_join` → exit=0, `Ran 1 test in 21.404s`, `OK`

### The advisories taken, and the reasons for those not taken

- **Taken.** I read these in the diff `f879b495..1119e872`; I did not re-drive the maker's s6/s7.
  - A2: ① now loops the cookieless GET over `export` and `ledger`, and asserts a signed-in seat's GET of a fabricated card id gets 404 with the id not echoed.
  - A3: the blob bullet is among the legs not walked.
  - A5: the cure's commit body names all five legs not walked.
- **Advisory A1 (not taken): accepted.** The expiry fence is ledger row `J-3.stale-approval` (`exchange/CAPABILITY_LEDGER.md:226`). That row names `packages.spine.notify.dispatch::current_epoch` and `test_living_loop.py::LivingLoop::test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it`, and it is not a J-5 leg.
- **Advisory A4 (not taken): accepted.** The CLI's wording is an owed product unit, and this unit makes no product change.
- **Advisory A6 (not taken): accepted.** Re-cutting onto current main is the hand's landing act.
- **Advisory A7 (not taken): accepted, with its own hedge kept.** `db_util.start_db()` (`packages/spine/tests/db_util.py:52–60`) runs `docker rm -f -v` and then `docker run`, so the class's breaker row lives in a fresh database and another module's failures cannot reach it. A shared-process run is still not established, and the maker says so.
- **Advisory A8 (not taken): accepted.** I can now name the source. `test_walk_join`'s `tearDownClass` (`packages/spine/tests/test_walk_join.py:167–169`) closes its connection and removes its TSA dir but never calls `db_util.stop_db()`, so its container outlives the run. I measured it again here: `spine-intake-test-pg-4549` was `Up 53 seconds` after my walk_join run. I removed my own container (`docker rm -f -v`, `rm-exit=0`, then 0 containers matching `pg-4549`). It is a base module's hygiene, not this unit's.

## BLOCKING

**B2. Leg ③'s approvals are a dict keyed by notice id, so an extra approval by a second seat sealed before the real one on the same notice passes.** The cured docstring's ③ row (module line 21) claims both approvals on the card name the human, "never the machine and never another seat". The maker's §9 claims "there can be no missing or extra approval". My plant e1 is one hunk at `notify/compose.py:871`: it stages a second `notice.approved` by `ops-lead` for the same notice, before the real one. The module stays green (exit 0, `Ran 1 test in 27.425s`, `OK`; `re-e1-extra-approval-by-second-human-BEFORE.run.txt`). The bundle the stranger's CLI verified GREEN carries four approvals on the card: `ops-lead` at seq 18 and 40, and `dean-rivera` at seq 19 and 41. The same forgery sealed after the real one (e2) is red at line 255. So the refusal depends on seal order, because `approvals = {notice_id: actor}` (lines 252–254) keeps only the last approval of each notice. **The cure is the orchestrator's to dispatch; I make none.** Compare the approvals as a list and not a dict. For example, compare `sorted((e["payload"]["notice_id"], e["actor_type"], e["actor_ref"]) for e in this_card if e["literal"] == "notice.approved")` against the two expected tuples, which forbids a duplicate on either notice. Read against the bundle captured under e1, that comparison would be red; this is inferred from the captured bytes, not run. The re-check brief named "an extra approval by a second human" as the plant, and it is on the leg the docstring claims.

## Advisory

- **A9. When B2 is cured, correct the maker's report §9 sentence "there can be no missing or extra approval" (line 196).**
  - The maker's report is append-only, so the correction belongs in the next dated section, as §9 itself did for §2.

## Could not verify

- **The maker's s6 and s7 were not re-driven by me.** These are A2's two sabotages: the ledger route ungated, and the export's miss echoing the id. I read the assertions they target (module lines 199–213) and not their runs.
- **e3 approximates "another card".** This campus holds one card, so I pointed the approval at a notice id that exists on no card. A real second card's notice was not driven.
- **B2's suggested cure turning red under e1 is inferred from the captured bundle, not run.**
- **CI's Python 3.12 and OpenSSL 3.0.x:** the hedge of the first pass stands unchanged.
- **The maker's §9 cost figures:** tokens 32,999 and 375,294, about 16 tool calls, and wall time 07:44:24Z–07:54:26Z.

## Cost (re-check)

- **Tokens:** by my session counter, 14,773,435 left at the first tool result of this re-check and 14,742,874 left at the reading before this append, so **30,561 consumed**. This append and the hand-back are not counted.
- **Tool uses:** about 24, counted by hand. That is not a machine count.
- **Wall time:** 07:55:23Z (first command of the re-check) to 2026-09-25T08:04:13Z.
- **Test compute:** the J-5 module 6 times (d1, d2, e1, e2 and e3 under capture, and 1 green); the three base modules once each.

*Verdict on `1119e872`, the cure: B1's two plants are now red at leg ③, but the same leg lets a same-notice extra approval through (B2).*

*Verdict on `1119e872`, written 2026-09-25T08:04:13Z: REFUSED (B2).*

---

## SECOND RE-CHECK — `65ed4135`, the maker's cure for B2 (appended 2026-09-25T08:18:55Z UTC, from the clock in the writing command)

The same door, worker 4549, and no agents spawned. The fresh throwaway was `scratchpad/4549/wt3`, detached at `65ed41353fd6dad8db67f954bb8f4b7e2ff18ca6`. Every plant was restored with `git checkout --` and followed by a porcelain check that asserted the tree empty, and the throwaway has been removed. I read the maker's report §10 (lines 290–373) whole.

### The bytes

- `git merge-base --is-ancestor 1119e872 65ed4135` exits 0, so this is a fast-forward. `git log --oneline 9cda4210..65ed4135` lists three commits: `65ed4135`, `1119e872` and `f879b495`.
- `git diff --stat 9cda4210 65ed4135`, verbatim:
  ```
   ARCHITECTURE_MAP.md                                |   3 +-
   .../tests/test_journey_5_verifier_establishes.py   | 351 +++++++++++++++++++++
   2 files changed, 353 insertions(+), 1 deletion(-)
  ```
- Excluding those two paths prints nothing. `git diff --stat 1119e872 65ed4135` touches the module only (`14 insertions(+), 8 deletions(-)`). `git diff --stat 1119e872 65ed4135 -- ARCHITECTURE_MAP.md` prints nothing, and the map's sha256 is still `df04c90d45ef5a4f…`.
- The module has **351 lines** (`git show 65ed4135:<module> | wc -l`) and sha256 `a0adb5305c2c322ed5f5499bb0f1a34ff13ea77741a97224317d5851a1eabcf9`, which matches the maker's `a0adb5305c2c322e` ✓.
- `python3 tools/archmap.py --check` prints `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` and exits 0.
- `python3 evals/check_landing.py --base 9cda4210a37651d7d04307e6afe46e7abb8083de --head 65ed41353fd6dad8db67f954bb8f4b7e2ff18ca6` exits 0: `3 commit(s)  2 path(s)`, `sealed set: ✓`, `trailers: ✓ 3 commit(s)`, `person-data: ✓ clean over 353 added line(s) in 2 file(s)`, `check_landing: ✓ all five checks clean`.
- **What the cure changes.** The diff `1119e872..65ed4135` touches only the docstring's ③ row (line 21), three lines of its red-first list, and ③'s approvals assertion. The dict becomes `sorted((notice_id, actor_type, actor_ref) …)`, compared to `sorted([(notice, "human", loop.SEAT), (confession, *named)])`. Nothing that s1–s7 target moved.

### B2's hunk re-planted in both seal orders, and my two new plants (`door_sabotage3.py`; each run under `capture3.py`)

| σ | one-hunk change in `notify/compose.py` | exit | the failure, copied from `re3-<σ>.run.txt` | approvals in the bundle the CLI verified; CLI #1 |
|---|---|---|---|---|
| **e1 · an `ops-lead` approval sealed BEFORE the real one** (B2's hunk) | line 871 | **1** | `File "packages/spine/tests/test_journey_5_verifier_establishes.py", line 260` … `AssertionError: Lists differ: [('0f[59 chars]), ('0f1819f8-f4e9-4977-aa54-9ee5642f684d', 'h[143 chars]ad')] != [('0f[59 chars]), ('bc3e8bb1-a0ab-4ef2-aac6-884e34f472f1', 'h[17 chars]ra')]` / `First differing element 1:` / `('0f1819f8-f4e9-4977-aa54-9ee5642f684d', 'human', 'ops-lead')` / `First list contains 2 additional elements.`; `Ran 1 test in 25.517s`, `FAILED (failures=1)` | 18 ops-lead, 19 dean-rivera, 40 ops-lead, 41 dean-rivera; exit 0 `GREEN: … all 46 events … (head pinned and reached)` |
| **e2 · the same approval sealed AFTER the real one** | line 876 | **1** | line 260: `AssertionError: Lists differ: [('68[60 chars], ('688f790c-4375-45cb-8655-a4b2146f00f0', 'hu[142 chars]ad')] != …` / `('688f790c-…', 'human', 'ops-lead')` / `First list contains 2 additional elements.`; `Ran 1 test in 24.701s`, `FAILED (failures=1)` | 18 dean-rivera, 19 ops-lead, 40 dean-rivera, 41 ops-lead; GREEN, 46 events |
| **f1 · the right human, the wrong actor type** | line 876: `{"type": "human", "ref": approver_ref}` → `{"type": "system_job", "ref": approver_ref}` | **1** | line 260: `AssertionError: Lists differ: [('7a[33 chars]1', 'system_job', 'dean-rivera'), ('94e169f1-a[53 chars]ra')] != [('7a[33 chars]1', 'human', 'dean-rivera'), …]` / `First differing element 0:` / `('7a96c36a-0c98-4c21-a820-d616b674d4b1', 'system_job', 'dean-rivera')`; `Ran 1 test in 23.312s`, `FAILED (failures=1)` | 18 and 39 are `system_job`/`dean-rivera`. The fold seals a declared machine faithfully. GREEN, 44 events |
| **f2 · the real approval sealed twice** | line 876: the identical `record_approval` INSERT, with `approver_ref`, executed a second time | **1** | line 260: `AssertionError: Lists differ: …` / `First differing element 1:` / `('61511b93-45ce-4c10-b6f2-fa1589ef4ba6', 'human', 'dean-rivera')` / `First list contains 2 additional elements.` / `First extra element 2:` / `('ebb9276a-3650-4d0c-878d-abda7060e1c5', 'human', 'dean-rivera')`; `Ran 1 test in 25.293s`, `FAILED (failures=1)` | 18, 19, 40 and 41 are all human/`dean-rivera`, two per notice; GREEN, 46 events |

**4 of 4 red at leg ③, line 260, in either seal order.** `_skeptic` is at line 221. In every capture the stranger's first CLI run exited 0 with the head pinned, so ② held and ③ is the reader that refused. The maker's "line 257 … in the committed file the assertion starts at line 260" matches ✓.

### Leg ③: the docstring read against the code

- **Docstring, line 21:** *"the card carries EXACTLY two approvals, one per notice (the notice's and the apology's), each naming that human — never the machine, never another seat, never an extra one in any seal order — and the apology's approver is the correction's own actor (C1b)"*.
- **Code, lines 252–265.** `named` (the correction's actor) is asserted equal to `("human", loop.SEAT)`. The sorted list of `(notice_id, actor_type, actor_ref)` over every `notice.approved` whose `card_id` is this card is asserted equal to the sorted pair `(notice, "human", SEAT)` and `(confession, *named)`.
- **Each clause, against its evidence:**
  - "Exactly two, one per notice": e1, e2 and f2 fail with 2 additional elements.
  - "Never the machine": f1 here, and d1 on `1119e872`.
  - "Never another seat": e1, e2, and d2 on `1119e872`.
  - "In any seal order": e1 and e2.
  - "The apology's approver is the correction's own actor": `(confession, *named)`.
- **The claim now equals the assertion.**
- **Scope, which is in the docstring's own words:** "the card carries". An approval sealed under another `card_id` is outside `this_card` and outside the claim.

### Green on `65ed4135`

Each was its own command, `SPINE_TEST_WORKER=4549 python3 -m unittest packages.spine.tests.<m> > re3-green-<m>.txt 2>&1`, with the exit status read directly:
- `test_journey_5_verifier_establishes` → exit=0, `Ran 1 test in 26.832s`, `OK`
- `test_full_loop_rehearsal` → exit=0, `Ran 1 test in 22.448s`, `OK`
- `test_living_loop` → exit=0, `Ran 20 tests in 47.541s`, `OK`
- `test_walk_join` → exit=0, `Ran 1 test in 20.670s`, `OK`

### The earlier findings, closed or carried

- **B1:** closed on `1119e872` (the RE-CHECK section above).
- **B2:** closed here.
- **Advisory A9 is taken.** §10 (maker's report, line 297) says §9's "no missing or extra approval" was false of `1119e872`. It leaves §9 as written, which keeps the maker's report append-only.
- **Advisories A1–A8** stand as settled in the RE-CHECK section.
- **Container:** walk_join's container outlived its run again (`spine-intake-test-pg-4549`, `Up 42 seconds`). I removed it (`rm-exit=0`, then 0 containers matching `pg-4549`).

## BLOCKING

**None.**

## Advisory

None new. A1–A9 are settled above.

## Could not verify

- **CI's Python 3.12 and OpenSSL 3.0.x:** the hedge of doors 4506/4510 stands. A local green is not a CI green.
- **The module inside its shard's shared process (A7):** not run.
- **The maker's s1–s7 were not re-driven by me on `65ed4135`.** Their target lines are untouched by the B2 cure, per the diff read above. s1–s5 were re-driven by me on `f879b495`. s6 and s7 were never run by me.
- **An approval aimed at a real second card's notice:** this campus holds one card, so my e3 on `1119e872` approximated it with a fabricated notice id.
- **The maker's §10 cost figures:** tokens 20,401 and 402,774, about 14 tool calls, and wall time 08:04:57Z–08:11:32Z.

## Cost (second re-check)

- **Tokens:** by my session counter, 14,729,806 left at the first tool result of this re-check and 14,713,478 left at the reading before this append, so **16,328 consumed**. This append and the hand-back are not counted.
- **Tool uses:** about 12, counted by hand. That is not a machine count.
- **Wall time:** 08:13:14Z (first command of this re-check) to 2026-09-25T08:18:55Z.
- **Test compute:** the J-5 module 5 times (4 plants under capture, 1 green); the three base modules once each.

*Verdict on `65ed4135`: B1 and B2 are both cured. Every approval plant I have made on this leg (d1, d2, e1, e2, e3, f1, f2) is now red at leg ③ while the stranger's pinned CLI run stays GREEN. The bytes are the module and the map only, and the map is byte-equal to regeneration.*

SAFE
