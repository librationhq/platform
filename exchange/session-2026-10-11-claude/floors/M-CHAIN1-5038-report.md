*Saved verbatim by the orchestrating hand from worker 5038's SubagentHandback message (M-CHAIN1, campus-level events anchored; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:50 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5038 — CHAIN-1: the campus is anchored. Branch `claude/chain1-campus-anchor-5038`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/chain1-campus-anchor-5038`, committed locally and **not pushed** (the brief said never push). Final tip: `f0298b8bc91be2d8ab06f55308d52772be4f6d0d`. Times are IST, read from `date`.

## The headline
The cure works end to end with **no schema change**, and that is not what the brief prescribed. The NULL-card migration (0130) was built, refused by `test_migrations`, and reverted. Card-less events are now anchored under a campus checkpoint whose leaves are keyed by the tenant's id (`card_merkle.card_id = tenant_id`). The events themselves stay card-less. This storage choice is a fork for you to accept or reverse; the details are under "What I did not do".

## Opening measurement
- Worktree created at 19:26:58 IST off `a2eed0dfb`, on the fresh branch `claude/chain1-campus-anchor-5038`.
- Docker server 29.8.2.
- `docker ps -a --format '{{.Names}}' | grep -c 5038` printed `0`.

## What I built, file by file
Numstat against `a2eed0dfb`; sha256/16 at the tip.

| file | +/− | sha256/16 |
|---|---|---|
| packages/spine/tests/test_chain_campus_anchor.py | +264 −0 | 9360aa1fe2f7d4a2 |
| packages/spine/proof/verify.py | +28 −3 | caef40573ce4b6b0 |
| verifier/verify_libration_export.py | +24 −2 | 5d1d3bc0c9acd928 |
| packages/spine/store/anchor.py | +28 −5 | fb7bd044bf985eec |
| packages/spine/worker.py | +17 −6 | f030d77b7a9d45b9 |
| packages/spine/proof/export.py | +7 −2 (words only) | ea4bb4ea2861fd37 |
| verifier/EXPORT_FORMAT.md | +37 −4 | 0597a77a4fde5bae |
| verifier/README.md | +4 −1 | 87b7b4a89129e119 |
| tools/stranger_sources.json | +1 −1 | 307ffc488b823490 |
| ARCHITECTURE_MAP.md | +2 −1 | cdc4144cc9401b6c |
| exchange/CHECKER_CHANGES.md | +23 −0 | b9b1eb398d7f7ea3 |

**The chain organ.**
- `worker.py::_unanchored_cards` drops `e.card_id IS NOT NULL` and returns `None` for the campus.
- `anchor.py::checkpoint_card(card_id=None)` selects `card_id IS NULL` events. A card keeps its `= %s` query and its index. The campus's leaves are written with `card_id` = the tenant's id, because 0002's primary key admits no NULL.
- A `ponytail:` comment names the nullable key, and the reviewed road it would need, as the upgrade.

**Both verifiers, the same rule in each.**
- A card-less event joins the campus group (printed `card None`) only when a `card_merkle` row keyed by the event's own `tenant_id` names it.
- Those leaves are re-keyed to `None`, so MERKLE and TIMESTAMP check the campus exactly as they check a card.
- COVERAGE gains one clause: `or (card_id is None and not under_campus(e))`. The rule "nothing rides unanchored, and something WAS anchored" stands.
- Nothing is exempted, and the export is not scoped down.
- The GREEN line's anchored-card count includes the campus as one. This is written into the docs.

**The re-binding.** One digest moves in `tools/stranger_sources.json`: `8efda8b7…5d5f049` (main) → `5d1d3bc0c9acd928611de2cc121917bbdc2ed385cbad20b0c3374c6135261746`. Inside the branch it went through `d5a0a110…` first.

**The register.** Entry `## 32 (provisional)` is appended under ruling 235. It names the three doors owed; the branch `claude/gate-a-fake-4957` also carries an entry 32, so whichever lands second renumbers.

## The red, then the green
**Red** — witness 1 on main's code, at commit `53eb09d05`:
- `Ran 1 test in 21.583s`, `FAILED (failures=1)`
- `AssertionError: {'resolved': 0, 'returned': 0, 'held': [{'card_id': '4[294 chars])'}]} != {'resolved': 1, 'returned': 0, 'held': []}`
- The hold: `'detail': 'event seq 1 (card None) is covered by no verified checkpoint — it cannot ride inside a green proof\n'…`, `'layer': 'coverage'`.

**Green** at `c69517817`: `Ran 2 tests in 55.025s` / `OK`.

Witness 1 ratifies the artifact through its route, walks one card to the gate with the living loop's own `_to_the_gate`, runs the chain and terminal organs through `worker.beat`, and checks:
- the card is `resolved`;
- the published CLI (CA and head pinned) says GREEN;
- `emergency_handoff.artifact_ratified` is among the verified events with `card_id` None.

Witness 2 was written after the cure, as the brief ordered; main cannot make a campus checkpoint. It checks:
- a card-less event sealed after the campus checkpoint (the artifact revoked through its route, folded and not anchored) is refused at `coverage` by both verifiers while `anchored: card None` shows the campus verified;
- the next anchoring heals it;
- a card's unanchored event is refused at `merkle` by both.

**Sabotages**, each run by a driver that restored the file byte for byte:
- **S1** — delete the in-tree clause. Witness 2 goes red (`None != 'coverage'` … `2 anchored card(s); all 3 events covered and verified`); witness 1 stays green.
- **S2** — the same in the CLI. Witness 2 goes red (`0 != 1 : GREEN: 2 anchored card(s)…`); witness 1 stays green.
- **S5** — the chain organ goes back to cards only. Both witnesses red.
- **S6** — the in-tree verifier reads campus leaves under the null card instead of the tenant. Both red.

Final S1, S2, S5 and S6 ran at `cb7e55774`. Earlier S3/S4 ran on the reverted first cut and also bit.

## Module table
Each line is copied from its log; one module per shell call, `SPINE_TEST_WORKER=5038`.

**At `cb7e55774`:**
- test_migrations: Ran 10 tests in 0.474s OK
- test_suite_integrity: Ran 6 tests in 42.677s OK
- test_tenancy_guard: Ran 11 tests in 22.289s OK
- test_schema_immutability: Ran 5 tests in 22.969s OK
- test_fictional_register: Ran 13 tests in 13.606s OK
- test_stranger: Ran 34 tests in 5.968s OK
- test_proof_verify: Ran 19 tests in 27.850s OK
- test_proof_export: Ran 2 tests in 26.993s OK
- test_proof_merkle: Ran 1 test in 27.220s OK
- test_proof_chain: Ran 1 test in 27.458s OK
- test_third_party_verifier: Ran 26 tests in 48.034s OK
- test_terminal_organ: Ran 28 tests in 39.175s OK
- test_living_loop: Ran 20 tests in 50.629s OK
- journeys 1–5: Ran 1 test in 42.567s / 47.507s / 56.262s / 61.704s / 56.728s, each OK
- test_governed_handoff: Ran 91 tests in 1203.876s OK. It started at `cb7e55774`; commits `9cfccda5`, `dbc04ae3` and `c6951781` landed while it ran, and none changed code it executes.

**At `c69517817`:**
- test_chain_campus_anchor: Ran 2 tests in 55.025s OK
- test_overlay_release: Ran 11 tests in 43.678s OK
- test_worker_seams: Ran 19 tests in 123.271s OK
- test_process_export: Ran 1 test in 34.817s OK
- test_console_ledger: Ran 9 tests in 27.994s OK
- test_walk_join: Ran 1 test in 25.132s OK
- test_full_loop_rehearsal: Ran 1 test in 28.741s OK
- test_api: Ran 23 tests in 47.934s OK
- test_intake: Ran 17 tests in 22.198s OK
- test_human_act_actor: Ran 10 tests in 25.192s OK
- test_landing_control: Ran 46 tests in 43.919s OK
- test_sms_help: Ran 4 tests in 23.408s OK
- test_tsa_charter: Ran 9 tests in 6.638s OK
- test_verification: Ran 47 tests in 226.710s OK
- test_workorder: Ran 76 tests in 54.529s OK
- test_fictional_register: Ran 13 tests in 15.163s OK

The only commit after `c69517817` is `f0298b8b`, which changes words in the register entry.

**Other checks at the tip:**
- `stranger.check_source()` printed `check_source: PASS`. Before each re-binding I recorded the refusal first: `Refused: source differs from reviewed contract: verifier/verify_libration_export.py` at 19:43:13 and 19:56:29 IST, in `5038/cs-refused*.log` in the scratchpad.
- `archmap --check` printed `ARCHITECTURE_MAP.md is byte-equal to regeneration`. The map moved only by the new module row (163 → 164 files), regenerated in its own commit.
- Person-data scan with `non_fictional_pii` over every added line of `a2eed0dfb..HEAD`: `added lines scanned: 435; hits: 0`.
- `docker ps -a --format '{{.Names}}' | grep -c 5038` printed `0`.

No existing assertion changed.

## Findings I did not cure
1. The GREEN count "N anchored card(s)" includes the campus. It is documented, not reworded.
2. If a hostile row gave a card an id equal to its tenant's, that card would share a key with the campus. I read this as fail-safe, because each group still needs its own signed root, but I did not drive it.
3. Any campus with card-less events now gets one more checkpoint per beat that seals new ones: fold-quarantine `page.sent`, appeals and member views, besides artifacts. No module I ran reddened on this.
4. The terminal organ's whole-tenant export cost is unchanged; the worker's ponytail says so.
5. `test_governed_handoff_races` was not run. It is not in the brief's list and was not flagged by my import search.

## What I did not do, and why
- **No migration 0130.** I wrote it (`638008a3e`: `card_id` nullable, primary key `(tenant_id, event_id)`) and `test_migrations` refused it twice:
  - `migration numbering has gaps` — there is no 0129 on this base;
  - L6: `weakening shape(s) not enumerated in ALLOWED_WEAKENINGS: ['DROP CONSTRAINT', 'DROP NOT NULL']`.

  The lawful road for L6 is an allowlist entry plus a `named=` probe in `db/apply_harness.py`. That harness runs on the fixed container `spine-scratch-pg`, which other workers share, so I could neither run nor witness such a probe. I reverted the migration (`fb7da8b05`) and keyed the campus by the tenant. The brief's wording was "NULL card, keyed by tenant": the events are NULL-card and the leaves are keyed by the tenant. This is reversible by revert, and it is your fork.
- Not pushed; nothing opened or landed.
- I did not run db-apply, the full oracle, or CI's Python 3.12. All runs are local Python 3.14.
- Witness 2 was written after the code, as the brief ordered, not before. Its signal is shown by S1 and S2.

## Slips disclosed
- I wrote the migration before reading the migration corpus laws, which cost two commits and a revert.
- In the register entry I first typed two test counts from memory, swapped (third-party 28 / terminal 26). I corrected both from the logs before the commit.
- A docstring asserted "no card carries its campus's id" with nothing enforcing it. It was corrected in `c69517817`.
- I made three commits while test_governed_handoff was running (map, register, docstring).

## Doors owed on the tip
1. An ordinary door over the build and both witnesses (ruling 89).
2. A ruling-64(b) door charged only with "enumerate every check before and after; does any weaken or gain a bypass?", which also answers ruling 123's question on the re-binding.
3. The proof floor's reading of the coverage rule.

All three are named in register entry 32.

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/chain1-campus-anchor-5038 revert --no-edit f0298b8bc c69517817 dbc04ae39 9cfccda58 cb7e55774 e953502de 7dbcaa6be fb7da8b05 a8f56dbf5 4ff30ff86 d140fa9e8 b5da36f31 638008a3e 53eb09d05`

No reversal has been run.

## Branch tip
`claude/chain1-campus-anchor-5038` at `f0298b8bc91be2d8ab06f55308d52772be4f6d0d`, local only.

Scratch files (logs, the sabotage driver, the scan script) are in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5038/`.
