*Saved verbatim by the orchestrating hand from worker 5071's SubagentHandback message (DOOR-CHAIN1-b, the ruling-64(b) and ruling-123 door over CHAIN-1 at f0298b8bc; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:09 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed. The hand's note: CHAIN-1 is held on founder item 47 (a second design for the whole-campus proof ruled as TH-1); this report is filed for whichever design lands.*

# DOOR 5071: the ruling-64(b) and ruling-123 door over CHAIN-1 ("the campus is anchored"), `claude/chain1-campus-anchor-5038`, `a2eed0dfb..f0298b8bc`

This report comes back as a message because the harness refuses sub-agent report files. All times are IST, read from `date`. I made no edits in W or H, no commits, no fetches, no `gh` calls, and no `&` chains. My scripts and logs are in `<scratchpad>/5071/`.

## Opening, measured (01:24:38 IST)
- **W:** HEAD `f0298b8bc91be2d8ab06f55308d52772be4f6d0d` on branch `claude/chain1-campus-anchor-5038`. `git status --porcelain` was empty.
- **Environment:** Docker 29.8.2. `docker ps -a … | grep -c 5071` returned `0`. Python 3.14.3; OpenSSL 3.6.3.
- **The export:** `git -C W archive … f0298b8bc -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` lists 2103 entries.
  - A grep of that listing for the walled names (`sheets/`, both lanes, `DOSSIER`, `crucible/ANSWERS`, `.env`) counted **0**.
  - I extracted it twice: `exp`, where the sabotages ran, and `pristine`, the copy every restore was compared against.
  - I also extracted `main` (`a2eed0dfb`) with the same exclusions, for the before-runs. None of these trees contained a walled directory.
- **One slip.** My first test-file grep was `cd <exp> && grep -rln …`, a `cd` inside a chain. It was read-only and ran inside my own export; every later command used absolute paths.

## 1. The delta
- **Commits:** 14 in `git rev-list`, linear on `a2eed0dfb`.
- **`git diff --name-status a2eed0dfb..f0298b8bc`:** `M ARCHITECTURE_MAP.md`, `M exchange/CHECKER_CHANGES.md`, `M packages/spine/proof/export.py`, `M packages/spine/proof/verify.py`, `M packages/spine/store/anchor.py`, `A packages/spine/tests/test_chain_campus_anchor.py`, `M packages/spine/worker.py`, `M tools/stranger_sources.json`, `M verifier/EXPORT_FORMAT.md`, `M verifier/README.md`, `M verifier/verify_libration_export.py`.
  - Numstat equals the maker's table, for example `264 0` on the new module and `24 2` on the published verifier.
- **No schema change.** `git diff a2eed0dfb f0298b8bc -- db/ | wc -c` printed `0`. `git ls-tree -r --name-only f0298b8bc -- db/migrations/ | grep -c 0130` printed `0`; the last migration is `0128_the_reporter_is_asked.sql`.
- **No sealed file touched.** The `SEALED` list is at `tools/session.py:108–121`.
- **Tests:** the only path under `packages/spine/tests/` in the diff is the new module (status `A`). No pre-existing test file changed, so there is no assertion multiset to compare.
  - **The new module's tests, with assertion calls counted by AST:**
    - `TheCampusIsAnchored.test_a_campus_that_RATIFIED_ITS_ARTIFACT_RESOLVES_and_a_STRANGER_VERIFIES_it`: assertEqual 5, assertIsNone 1, assertIn 1.
    - `NothingRidesUnanchored.test_the_campus_covers_ONLY_WHAT_ITS_LEAVES_NAME_and_no_card_is_EXEMPTED`: assertEqual 10, assertIn 4, assertTrue 2.
- **The verifiers' own refusal sites, compared by AST, main against tip.** The multisets are identical (18 sites in each verifier):
  - In-tree `_fail(<layer>)`: canonical 3, chain 3, coverage 2, merkle 4, timestamp 1, truncation 2, unusable 3.
  - CLI `return False|None, …`: RED[canonical] 3, [chain] 3, [coverage] 2, [merkle] 4, [timestamp] 1, [truncation] 2, TOO_DEEP 2, UNUSABLE 1.
  - The only code change in either verifier is the campus grouping plus the stricter COVERAGE condition shown in the diff.

## 2. The verifiers, driven
**The witness module, once, on the tip:** `Ran 2 tests in 57.175s` / `OK` (real 57.99). Both tests passed:
- `NothingRidesUnanchored.test_the_campus_covers_ONLY_WHAT_ITS_LEAVES_NAME_and_no_card_is_EXEMPTED … ok`
- `TheCampusIsAnchored.test_a_campus_that_RATIFIED_ITS_ARTIFACT_RESOLVES_and_a_STRANGER_VERIFIES_it … ok`

**A fresh database of my own.** `scripts/drive_db.py` reuses the module's class setup, so `db_util.start_db()` ran for worker 5071. It ratified the artifact through its route, made one card, beat, and kept three route-shaped exports (`export_card` then `write_export`): `green.json`, `unanch.json` (after the revocation, folded and not anchored) and `forged_db.json`.

**Ten crafted bundles.** `scripts/offline.py` built more bundles from those and from scratch, and ran both verifiers on each, the CLI in its own process. The ten bundles are those three plus `v4`, `v5`, `v6`, `v6b`, `v6c`, `v6d` and `v6e`.
- **On main's verifiers:** all ten are RED. Nine fail at `coverage`; v6d fails at `merkle`.
- **On the tip's verifiers:** exactly two turn GREEN, `green.json` and `v6_collision.json`. Each carries a campus root that a token from the pinned CA signs. The other eight stay RED, and the two verifiers agree on the layer for every bundle.

**Sabotages.** Each was applied in `exp` by `scripts/sab.py`, with an assert that the replaced text matched exactly once, then restored by `cp` from `pristine`. `cmp` returned 0 after every restore, and `diff -rq pristine exp` returned 0 at the end.
- **(a), as the brief wrote it (`or card_id is None`):** this over-refuses; it does not let anything pass wrongly.
  - CLI: witness 2 and witness 1 both red, `AssertionError: 1 != 0 : RED [coverage]: event seq 1 rides under no verified checkpoint` ×2 (`Ran 2 tests in 59.646s`, `FAILED (failures=2)`).
  - In-tree: both red, `False is not true : the control: card and campus anchored: event seq 1 (card None) is covered by no verified checkpoint …` and `{'resolved': 0, 'returned': 0, 'held': [...]} != {'resolved': 1, ...}` (`70.966s`, failures=2).
- **(a), as the brief meant it (the clause made always-true for card-less events, `… and not True`):** a verified campus then covers every card-less event.
  - CLI: `unanch.json` then passes wrongly, `CLI exit=0 | GREEN: 2 anchored card(s); all 3 events covered and verified …`. **Witness 2 goes red:** `AssertionError: 0 != 1 : GREEN: 2 anchored card(s); all 3 events covered and verified against your CA bundle(s) (HEAD NOT PINNED …)` (`46.748s`, failures=1); witness 1 stays green. `test_third_party_verifier` stays `Ran 26 tests in 53.026s` / `OK`.
  - In-tree: **witness 2 goes red**, `None != 'coverage' : a card-less event the campus never anchored was not refused at coverage: None/2 anchored card(s); all 3 events covered and verified …` (`74.727s`, failures=1). `test_proof_verify` stays `Ran 19 tests in 41.418s` / `OK`.
  - So witness 2 is the only guard of the new clause in both verifiers, which is exactly the signal the doctrine asks of it.
- **(b) `under_campus` honours a leaf under any key:**
  - CLI: witness GREEN (`56.400s`, `OK`). `test_third_party_verifier` goes red only by accident: `test_an_UNANCHORED_event_is_refused_by_name`, `'RED [coverage]' not found in 'RED [merkle]: card None — a stored leaf does not equal sha256(0x00 ‖ row_hash)…'`. Its forged event copies the last event's `event_id` (`dict(o["events"][-1])`, `test_third_party_verifier.py:354`). The verdict stays RED.
  - In-tree: GREEN in the witness (`58.576s`), in `test_proof_verify` (`19`, `33.958s`) and in `test_third_party_verifier` (`26`, `47.707s`).
  - **The hole, named:** `v5_campus_keyed_by_card.json`, the genuine campus leaves re-keyed to the card's id, flips from RED [coverage] to GREEN. Under in-tree (b) the two verifiers then disagree on it (in-tree `ok=True`, CLI `RED [coverage]`).
  - It is not a forgery path. The GREEN is substantively true because the event lies under a signed campus root, and the key column is a transport identifier no digest covers (EXPORT_FORMAT's own words). See A2.
- **(c) the campus leaves not re-keyed to `None`:** fails closed in both verifiers; both witnesses red.
  - CLI: `RED [merkle]: card None — a stored leaf does not equal sha256(0x00 ‖ row_hash)` (`66.795s`, failures=2).
  - In-tree: `… card None: a card_merkle leaf does not match sha256(0x00 ‖ row_hash)` plus the terminal hold (`55.407s`, failures=2).
  - The other reading, the group keyed by the tenant, I read rather than drove. COVERAGE keys on `e["card_id"]`, which is `None` (`verify.py:567`, CLI `:612`), so a group verified under any other key can cover no card-less event.
- **(d) `anchor.py` writes the campus leaves under a verified card's id:** both witnesses red, `… the control: card and campus anchored: event seq 1 (card None) is covered by no verified checkpoint …` and the terminal hold (`47.186s`, failures=2).
- **The forged leaf on the unmodified code.**
  - `forged_db.json`: an INSERTed `card_merkle` row keyed by the tenant id names the revoked card-less event with its correct leaf, under no checkpoint, exported by the route code. The CLI exits 1 with **`RED [merkle]: card None — no checkpoint carries this card's recomputed Merkle root`**; in-tree: `merkle`, `card None: no checkpoint whose root_hash is this card's Merkle root`.
  - `v4`: the same leaf plus a checkpoint over the widened root, signed by a forger's local TSA. The CLI exits 1 with **`RED [timestamp]: card None — the RFC-3161 token does not verify over the root+range digest against your CA bundle(s), by either path`** / `unverified: checkpoint 00000000-0000-4000-8000-00000000f071 [timestamp] over card None's root`; in-tree: `timestamp`.

## 3. The id collision
- **How a card id is minted.** `0003:45` reads `card_id uuid PRIMARY KEY DEFAULT gen_random_uuid()`. The only product writer is `intake/intake.py:148`, `INSERT INTO spine.cards (tenant_id, overlay) … RETURNING card_id`, which lets the default mint the id. That matches `c69517817`'s docstring.
- **Can a card id equal its tenant's id?** Not from the product code (the odds are about 2^-122 per mint). But nothing in the schema forbids it: no migration has a CHECK, and an INSERT naming `card_id` can make one. `db/apply_harness.py` does exactly that for fixtures (`:663`, `:2296`, `:2404`, the last as `spine_app`).
- **What the verifiers do with such a card, driven on synthetic bundles signed by my local TSA:**
  - `v6`: card T with id = tenant, beside the campus. GREEN: `2 anchored card(s); all 4 events covered` / `anchored: card None …` / `anchored: card 00000000-0000-4000-8000-000000000001 …`.
  - `v6b`: no campus checkpoint. RED [merkle] card None.
  - `v6c`: no campus leaves. RED [coverage].
  - `v6d`: no card checkpoint. RED [merkle] card T.
  - `v6e`: a card-less event reusing a card-T event_id. RED [merkle] card None.
  - Each group still needs its own signed root, so the collision fails safe, as the maker read it.
- **In the database it is also harmless:** distinct event ids give distinct primary-key rows, and `_unanchored_cards` joins on `event_id` alone.
- **The queued round-2 CHECK (`card_id <> tenant_id`):** not needed for soundness. It is hygiene. It is only needed if `verifier/EXPORT_FORMAT.md:604` ("no card carries its campus's id") is to stay true; see A1.

## 4. `_unanchored_cards` and its callers
- Its only caller is `_seal` (`worker.py:1275–1277`), which passes each item to `checkpoint_card`, and that accepts `None` (`anchor.py:202–205`). The other mention, `:1499`, is a comment. Nothing else reads the query.
- The count `report["anchored"]` now includes the campus. The tests that assert on it (`test_worker_seams`, `test_living_loop`, `test_terminal_organ`, `test_process_export`) I did not run; see Could not verify.
- **Driven end to end on my fresh database** (`drive_db.log`):
  - `unanchored after fold, before sign: [None, 'f37acd32-9f20-45d9-8614-faa9ca51a5e8']`
  - `beat (signer): {} {'sealed': 0, 'quarantined': 0, 'anchored': 2, 'anchoring': 'on'}`
  - `unanchored after sign: []`
  - `card_merkle by key: [('00000000-0000-4000-8000-000000000001', 1), ('f37acd32-…', 1)]`
  - `checkpoints (seq ranges): [(2, 2), (1, 1)]`
  - After the revocation: `unanchored after revoke: [None]`; after the forged leaf: `[]` (see A4).
- The witness module drives the same path through `worker.beat`, ending with `anchored == 2` and then `1`.

## 5. Ruling 123
- **The tip's digest.** `shasum -a 256 exp/verifier/verify_libration_export.py` printed `5d1d3bc0c9acd928611de2cc121917bbdc2ed385cbad20b0c3374c6135261746`, and `git show f0298b8bc:…` gives the same. Main's file is `8efda8b7…5d5f049`. The intermediate is `d5a0a110…bb1a`, bound at `4ff30ff86`; `cb7e55774`'s file is `5d1d3bc0…`.
- **`check_source`,** from `tools/stranger.py:132` (`scripts/cs.py` passes the root in):
  - Tip contract on the tip: `check_source: PASS`.
  - Main's contract swapped in: `check_source: REFUSED: source differs from reviewed contract: verifier/verify_libration_export.py`. The contract was then restored, `cmp` 0.
  - Control, main on main: `PASS`.
  - `diff` of the two contracts shows only line 25. `reviewed_base`, `required_ids`, the other 13 digests and `tools/stranger.py` are unchanged; earlier re-bindings also left `reviewed_base` alone, and no `.py` reads it.
- **Register entry 32 (provisional), `exchange/CHECKER_CHANGES.md:727`, against the preamble (`:3`) and the five conditions:**
  - *What changed* is precise, both digests and the intermediate included. *Why* is AC-4's F2. Red-first is quoted.
  - *(1) An ordinary door signs the changed file:* owed (door 5068, reading now).
  - *(2) A second door answers NO in writing:* **this door, 5071, answers NO** (below).
  - *(3) One digest per changed bound file:* met. One file; at the tip the contract binds `5d1d3bc0…`.
  - *(4) The refusal recorded first:* met. I read, without writing, `<scratchpad>/5038/cs-refused.log` (mtime 19:43:13, before `4ff30ff86`'s commit time 19:43:41) and `cs-refused-2.log` (19:56:29, before `cb7e55774` at 19:56:54). Both end `Refused: source differs from reviewed contract: verifier/verify_libration_export.py`. See A6 on durability.
  - *(5) Register entry, revert path, digest:* the entry is present. Its revert order is the 14 commits newest-first and equals `git log` order (`f0298b8bc`, `c69517817`, `dbc04ae39`, …, `53eb09d05`). The founder's digest is owed ("the next digest after the landing").
  - The entry names the doors by role, not yet by id; "Their report paths are entered here when they exist".
- **What a stranger can establish now about a card-less event.**
  - They can establish that it appears, in seq order, among the card-less events named by `card_merkle` rows keyed by its own `tenant_id`. The root over exactly those events' recomputed leaves must equal a checkpoint's root, and that checkpoint's RFC-3161 token must verify, bound to its seq range, against the CA bundle the stranger pinned. So the event existed with those canonical bytes, at that chain position, no later than the printed `anchored: card None at` genTime.
  - Every other card-less event in the bundle must meet the same test or the verdict is RED [coverage]. A forged event, or one sealed after the campus checkpoint, cannot ride.
  - They cannot establish completeness beyond the HEAD pin, which is unchanged. They also cannot learn each event's own first anchoring time: the campus's time is the earliest verifying token over the campus's whole current root, which is parity with cards. And they learn no meaning: `payload` stays opaque.
  - **Nothing is exempted from verification that was verified before:** every bundle with no campus leaf follows main's code path and gives the same verdict, and every card's MERKLE, TIMESTAMP and COVERAGE path is unchanged. The one new admission requires a signed root.

## 6. The words
- **`EXPORT_FORMAT.md` matches the code.** The leaves table (`:126–136`), the struck-and-restated COVERAGE paragraph (`:200–210`) and the appended section (`:592–619`) agree. That includes "the GREEN line's count of anchored cards counts it as one" (`:609–611`; measured: `2 anchored card(s)` for one card plus the campus) and "A bundle with no campus leaf verifies exactly as before" (the refusal multisets and the before-runs agree).
- **Exception:** `:604` "(…and no card carries its campus's id.)" is unenforced (A1).
- **`README.md:131–134` matches,** but it does not say that the campus prints `card None` or that the count includes it (A3).

## 7. Module runs on the tip
Each line comes from its log; one module per call, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5071 PYTHONPATH=<exp> python3 -P -m unittest …`.
- `test_chain_campus_anchor`: `Ran 2 tests in 57.175s` / `OK`
- `test_proof_verify`: `Ran 19 tests in 29.143s` / `OK`
- `test_proof_export`: `Ran 2 tests in 26.837s` / `OK`
- `test_proof_merkle`: `Ran 1 test in 23.735s` / `OK`
- `test_proof_chain`: `Ran 1 test in 26.393s` / `OK`
- `test_third_party_verifier`: `Ran 26 tests in 74.066s` / `OK`
- `test_migrations`: `Ran 10 tests in 0.795s` / `OK`
- `test_schema_immutability`: `Ran 5 tests in 41.371s` / `OK`
- `test_suite_integrity`: `Ran 6 tests in 54.348s` / `OK`
- `python3 -P tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- Person-data guard (`packages/spine/pii.py::non_fictional_pii`) over every added line of `git diff -U0 a2eed0dfb f0298b8bc`: `added lines scanned: 435; per-line hits: 0; whole-text kinds: []`.

## 8. Close (02:07:00 IST)
- W HEAD is still `f0298b8bc91be2d8ab06f55308d52772be4f6d0d`; porcelain 0 lines.
  - W has ignored `__pycache__` directories, dated `Oct 11 20:11:23`. `find … -newermt '2026-10-12 01:24:00'` found 0 files, so they are not mine.
- H's porcelain is the hand's five entries (`M session/HANDOFF_LOG.md`, `?? exchange/FLOOR-ENUMERATIONS.md`, `?? exchange/RULINGS_2026-10-11.md`, `?? exchange/digests/cost-ledger-2026-10-11.md`, `?? exchange/session-2026-10-11-claude/`).
- `docker ps -a --format '{{.Names}}' | grep -c 5071` returned `0`.
- I deleted `exp`, `pristine`, `mainexp`, `tip.tar` and the two local-TSA key directories. Logs, scripts and the key-free bundles remain in `<scratchpad>/5071/`.

## BLOCKING
**None.**

## Advisory
- **A1. The published spec asserts a property nothing enforces.**
  - `verifier/EXPORT_FORMAT.md:604` says "no card carries its campus's id".
  - The maker withdrew this same sentence from `anchor.py` in `c69517817` because nothing enforces it (`0003:45` has no CHECK, and an INSERT naming `card_id` can make one). The stranger-facing spec still carries it.
  - The verifiers fail safe on a collision (the v6 family, item 3).
  - Either strike the clause or land the round-2 CHECK. The CHECK is not needed for soundness.
- **A2. The rule that a campus leaf is keyed by the event's own `tenant_id` has no witness in-tree, and only an accidental one in the CLI.**
  - Sabotage (b) is GREEN in `test_chain_campus_anchor`, `test_proof_verify` and `test_third_party_verifier` for the in-tree verifier. For the CLI, only `test_an_UNANCHORED_event_is_refused_by_name` turns red, and only because its forged event copies a real `event_id`.
  - Under (b) the two verifiers diverge on `v5`.
  - Not a forgery path: membership is chosen by an unsigned key, and the signed root binds what is admitted.
  - If the rule is meant as format law, a v5-shaped leg in witness 2 that asserts both verifiers refuse it would witness it.
- **A3. Words a stranger may want.**
  - `README.md` does not say the campus prints `card None` or that the GREEN count includes it (only `EXPORT_FORMAT.md:609–611` does).
  - Neither doc says that a forged card-less event carrying a forged campus leaf fails at MERKLE, or at TIMESTAMP with a forged checkpoint, rather than COVERAGE (measured in item 2).
- **A4. Liveness, pre-existing in shape but now reaching the whole campus.**
  - `_unanchored_cards` joins `card_merkle` on `event_id` alone (`worker.py:1234–1237`). One stray leaf row naming a card-less event, under any key, makes the chain organ skip the campus for good.
  - Measured: `unanchored after the forged leaf row: []`. Every export is then RED (`merkle`, card None), and the terminal organ holds every card of the tenant.
  - It fails closed; it is the same class as a card's stray leaf before CHAIN-1. For the hand.
- **A5. Two consequences that are true but unnamed.**
  - Each campus anchoring re-reads, re-hashes and re-inserts (`ON CONFLICT DO NOTHING`) every card-less event since genesis (`anchor.py:202–231`), and the campus grows without bound (the maker's finding 3). The `ponytail:` names the sentinel, not this O(n)-per-anchoring ceiling.
  - The campus's `anchored … at` time moves forward with every re-anchoring, for all card-less events at once.
- **A6. Durability and landing shape of ruling 123's evidence.**
  - Condition 4's refusal logs live only in the session scratchpad. The register quotes them; the files do not travel.
  - `4ff30ff86` bound `d5a0a110…`, first-cut bytes no door reviewed. They are superseded at the tip. A squash landing never carries that intermediate binding onto `main`; a rebase landing would.

## Could not verify
- **Not run by me:** CI's Python 3.12 (every run here was the local 3.14.3), db-apply and the apply harness, and the full named replay `tools/stranger.py` (I ran `check_source` only).
- **Modules outside the brief's list, which I did not run:** `test_worker_seams`, `test_living_loop`, `test_terminal_organ`, `test_process_export`, the five journeys, `test_stranger`, `test_governed_handoff(_races)`. Their greens are the maker's claim, not my measurement, including the `["anchored"]` count assertions that the campus now feeds.
- **Ruling 123 conditions still owed:** condition 1 (door 5068's signature) and condition 5's founder digest. If 5068's cure moves the verifier's bytes, the contract moves and this NO does not carry over.
- **Sabotages read, not driven:** the reading of (c) that keys the group by the tenant. I also did not re-run the maker's S5 and S6.
- **The doctrine's second condition** (that no other end-to-end suite already refuses a sabotage): checked only against `test_proof_verify` and `test_third_party_verifier`.
- **Multi-tenant bundles:** reasoned only. A mixed campus group would need a signed root over the mix.

NO
SAFE
