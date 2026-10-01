*Saved by the orchestrator from maker 4809's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# MAKER 4809 — TH-1-W: the sixteen witnesses for the whole-campus proof, red first (returned as text; the harness refuses report files)

## Summary
- **Commits** on the local branch `claude/th1-whole-chain-witness-4809`, in worktree `~/Work/.libration-platform-worktrees/th1-whole-chain-witness-4809`. **None of them is pushed**, as the brief asks.
  - `47d88b783995d8c627cc73061886a8a05848b293` is the held verifier fix `1496ba3c`, cherry-picked with `-x`. It is not my work. Subject: "verifiers: a card's events are not sorted a second time, so seqs the first sort never compared are one verdict line (door 4628's A8, A9, A12)".
  - `4bdac91dfdf6ed6908afd4800f5032871b7fddd3` — test: TH-1's sixteen witnesses — a chain checkpoint covers the card-free record and the published verifier reads it, red first
  - `a653b705ee4bf473d11cfef5eea72fb7252918c8` — chore: ARCHITECTURE_MAP.md regenerated
- **Tip:** `a653b705`. Tip tree: `26a9dafa0c32c5513d67ee486aff0541fc6af097`.
- **What the unit now does:** `packages/spine/tests/test_whole_chain_proof.py` holds W-1…W-16 of plan TH-1 §5.
  - At the base, each witness except W-13 fails at the assertion the plan names. All are FAILs; there is no ERROR.
  - W-13, the conservation witness, passes.
  - On an uncommitted prototype of the plan's §1 design, all 16 pass. Each of 22 sabotages (σ) turns its named witness red.
- **No product byte, no migration, no verifier byte is committed.**

## Basis
- **Base.** `origin/main` = `e1273607aef850f73a6adba3d08d67d7eda3bcd3`, plus `git cherry-pick -x 1496ba3c`. It applied clean: "6 files changed, 114 insertions(+), 10 deletions(-)".
  - `shasum -a 256`:
    - `verifier/verify_libration_export.py` = `c612822961be3a03…`
    - `packages/spine/tests/test_third_party_verifier.py` = `4898fc2db945da74…`
  - Both equal door 4773's A2 values.
- **Every run is rooted in my worktree.** Each log prints `packages.spine from /Users/deepankerseth/Work/.libration-platform-worktrees/th1-whole-chain-witness-4809/packages/spine/__init__.py`.
- **Read whole:**
  - the standing brief r17 and my unit brief;
  - the plan (C `…/investigations/th1-whole-campus-proof-PLAN-INV-4753/PLAN.md`);
  - door 4760's report;
  - THE_HANDOFF §2, §3, §8 (incl. §8.8), §4.9;
  - TESTING_DOCTRINE whole;
  - STANDING_AUTHORITY's structural rules 34–38;
  - rulings 122–125, 139 and 158–164 with the hand's readings, and ruling 191 (C `exchange/RULINGS_2026-09-30.md`).
- **Read only the parts I used:**
  - the four doors' reports, of which I read door 4760's whole and the two held-fix doors (4755, 4773) only as the brief needed;
  - the product files `worker.py` (`_seal`, `_terminal`, `beat`, `assemble_signer`), `anchor.py`, `export.py`, `verify.py` and the CLI;
  - the helpers in `test_governed_handoff.py` and `test_terminal_organ.py`;
  - `test_suite_integrity.py` and `pii.py`.
- I read investigator 4753's and door 4760's scratch drives to reproduce their setups. I did not copy them.
- **Facts in my briefs or the plan that the bytes contradict:**
  1. **The stamp ceiling (brief, A9).** The brief says "the provisional ceiling of 100 a day (ruling 139)". Ruling 191 (C `RULINGS_2026-09-30.md:430`, batch 18, recorded 2026-10-01 03:00:54 IST) supersedes 139's 100 a day with "1,200 stamps a day per campus across two authorities", provisional.
     - So W-14's comment states no number. It says only that no ceiling on stamps is enforced in code, and that the founder's provisional daily ceiling is a setting for his ratification.
     - Rule 36 also keeps both rulings out of landed text except by date.
  2. **Trailers.** The standing brief asks for two `Co-Authored-By` lines (Fable 5.1 and Opus 5.5). The unit brief asks for exactly `Landing-Basis`, then one `Claude-Session`, then `Co-Authored-By: Claude Opus 5.5`. The unit brief governs, so I followed it.
  3. **The run command.** The brief's evidence command is `python3 -B -m unittest …` from the worktree as cwd. I ran `PYTHONPATH=<WT> python3 -B -P -m unittest -v …` instead, to avoid a `cd`. The printed root shows the same tree.
  4. **The bound contract is already stale at the base.** `tools/stranger_sources.json` binds `test_third_party_verifier.py` at `823143676d9b…`, but the base file is `4898fc2d…`. This is the held fix's own unbound move, as door 4760's A1 says. I did not run `test_stranger` at this base.
  5. **Plan §8 item 2 says "on the r17 queue base".** The brief's A1 already corrects this: the base is main carrying the held fix. The bytes agree with the brief.
- Nothing else in the plan's §5 contradicted the bytes. The route exports three keys at the base, and W-1's and W-2's first reds are exactly what 4753 and 4760 measured.

## What was built
**`packages/spine/tests/test_whole_chain_proof.py`** — new, 776 lines, sha256 `03164beb606076d8`. It enacts plan §5 with A2, A3, A4 and A5 applied.
- **Structure.** One class `WholeChainProof`, one database. `setUpClass` does three things:
  - calls `db_util.start_db()` (with a class cleanup) and `importlib.import_module("packages.spine.api.app")`;
  - creates the pinned authority with `_generate_local_tsa`, then `worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": …})`, as `test_terminal_organ` does;
  - creates a second authority with `name="Foreign Chain TSA"`, signed through `anchor.local_tsa_signer`.
- **`setUp`** = `gh.handoff_fixture(self)`.
- **Imports.** I import test *modules* only (`test_governed_handoff as gh`, `test_terminal_organ as terminal`), never their TestCase classes. From `test_third_party_verifier` I take only `VERIFIER`.
- **Helpers:**
  - `_lawful()`: fixture F, built lazily once per class on the seed campus — ratify (seq 1), a beat, a report from `wren@example.edu` (card A), revoke (seq 3), a beat, then the route export as a file.
  - `_rows(obj)`: asserts the four keys, then maps rows by `seq_to`.
  - `_both(path, cas, head)`: runs the CLI in its own process, then `verify_export(read_export(path))`. It asserts that exit 0 ↔ `ok`, 1 ↔ the bracketed layer, 2 ↔ `unusable`, and that every line after the first is equal. A raise from the library becomes a named FAIL. The library pins all the CAs as one concatenated PEM (A5).
  - `_relink`: re-derives edited chains with `hashlib` and the test's own canonical oracle `gh.handoff_bytes`, never a producer encoder.
  - `_chain_digest`: the 80-byte preimage, by `hashlib` alone.
  - `_with_row`, `_counted`, `_export`, `_head`, `_chain_line`.
- **The witnesses, each built from F by one named edit:**
  - W-1: E2E, plus the independent digest vector (`openssl ts -verify -digest <D>` → `Verification: OK`).
  - W-2: the terminal.
  - W-3: the converse.
  - W-4: omitted event, middle and final legs.
  - W-5: substituted payload and substituted actor.
  - W-6: relabeled campus, range and head.
  - W-7: crossed tokens.
  - W-8: unpinned authority — pinned CA only, then both CA orders.
  - W-9: appended tail.
  - W-10: gap (doubly guarded, disclosed), card-free duplicate (A3), and readable `seq_to` 2**63 − 1 (A2).
  - W-11: 23 malformed-row legs plus 3 non-array legs.
  - W-12: all card-free.
  - W-13: conservation.
  - W-14: no re-stamp.
  - W-15: lost stamp.
  - W-16: race, with the fold on a second connection.
- Names and docstrings say what is verified. A scan for "attack", "forg", "tamper", "hostile", "malicious", "spoof", "exploit" and "adversar" returns nothing (grep exit 1).
- No waits, no clock override, no trigger disablement, no network. The one bound is `SET lock_timeout = '10s'` on W-16's second connection, so a head read that held a lock across the signing FAILS instead of hanging. The header says so.

**`ARCHITECTURE_MAP.md`** — +2 −1, 1618 lines, sha256 `4e5df5a2d1ec8ce8`, in its own commit. The tests section goes from 162 → 163 files and from 153 → 154 matching `test*.py`, and lists `test_whole_chain_proof.py`.

## The witnesses
**Red at the tip `a653b705`** (`logs/red-at-tip.log`, dirty 0, 07:21:03 IST): `Ran 16 tests in 21.466s` / `FAILED (failures=15)`, exit 1. The count is 15 FAIL, 1 ok (W-13), 0 ERROR. The first assertions, pasted:
- **W-1:** `AssertionError: 1 != 0 : RED [coverage]: event seq 1 rides under no verified checkpoint`
- **W-2:** `AssertionError: {'resolved': 0, 'returned': 0, 'held': [{'card_id': '6[294 chars])'}]} != {'resolved': 1, 'returned': 0, 'held': []}`. Its diff carries `-            'layer': 'coverage'}],` and `'detail': 'event seq 1 (card None) is covered by no verified checkpoint — it cannot ride inside a green proof\n…'`.
- **W-3 … W-12**, each: `AssertionError: Lists differ: ['card_merkle', 'checkpoints', 'events'] != ['card_merkle', 'chain_checkpoints', 'checkpoints', 'events']`
- **W-13:** ok
- **W-14:** `AssertionError: None != 1`
- **W-15:** `AssertionError: None != 'chain_head ValueError: the fictional stamp was lost after signing'`
- **W-16:** `AssertionError: None != 2`

The same 15 reds were measured before the commit, on the same module bytes (`logs/red1.log`, 04:18:57 IST): `Ran 16 tests in 26.227s` / `FAILED (failures=15)`.

**Green on an UNCOMMITTED prototype — disclosed, never committed:**
- **What it was.** I wrote a scratch prototype of the plan's §1 design myself:
  - migration `0129` (the plan's table);
  - `anchor.chain_digest` and `checkpoint_chain`;
  - `worker._uncovered_card_free` and the chain step in `_seal`;
  - the export's `chain_checkpoints` and `read_export`'s tolerance;
  - the chain rules in both verifiers.
- **The run** (`logs/proto1.log`, dirty 7, 04:21:48 IST): `Ran 16 tests in 43.462s` / `OK`. So the witnesses can be satisfied by the plan's design.
- **Where it is kept.** The prototype's diff and copies are only in `<S>/4809/proto/` (`prototype.diff`, plus copies of the six files).
- **Removal.** I removed it with `git checkout --` on the 5 files and `rm` of the migration. `git status --porcelain` then printed only the untracked witness file, and the bound CLI was back at `c6128229…`.
- **This is not independent evidence about the builder's code.** I wrote the prototype from the same plan, so its agreement proves satisfiability only. It is not a door, and not the build.

**σ, once each, on top of that prototype.** Driver: `<S>/4809/sigma.py`. Each `old` text was asserted to occur exactly once, and each file was restored byte-equal to its prototype copy (asserted). Diffs and logs are in `<S>/4809/sigma/` (22 `.diff`). The run took 04:24:33–04:33:20 IST, `sigma.py exit: 0`. Every σ reddened its witness as FAIL:

| σ | applied to | result (first assertion) |
|---|---|---|
| S01a drop `export["chain_checkpoints"] = chain` | export | W-1 FAIL `1 != 0 : RED [coverage]: event seq 1 …` |
| S01b drop the chain step in `_seal` | worker | W-1 FAIL, same |
| S01c CLI drops `i < covered_to` | CLI | W-1 FAIL `Tuples differ: (True, None) != (False, 'coverage')` (agreement) |
| S02 library drops `i < covered_to` | library | W-2 FAIL, the terminal dict (held at coverage) |
| S03 a missing key covers all | both | W-3 FAIL `(0, 'GREEN: …') != (1, 'RED [coverage]: event seq 1 …')` |
| S04 no `[chain]` unverified line | both | W-4 FAIL ×2, `'unverified: chain checkpoint … [chain]' not found` |
| S05 no head-hash comparison | both | W-5 FAIL ×2 (GREEN where RED coverage seq 3) |
| S06a no tenant comparison | both | W-6 FAIL, `[chain]` not found (it read `[timestamp]`) |
| S06b/S07a chain token always passes | both | W-6 FAIL `[timestamp]` not found; W-7 FAIL GREEN ≠ RED coverage seq 3 |
| S07b a failed card is skipped | both | W-7 FAIL `RED [coverage]: event seq 2 …` ≠ `RED [timestamp]: card …` |
| S08 CLI checks the chain token against the first CA only | CLI | W-8 FAIL ×2 — pinned-first order: agreement; foreign-first order: lines differ (`unverified: chain checkpoint … [timestamp]`) |
| S09 any verified row covers every card-free event | both | W-9 FAIL GREEN ≠ RED coverage seq 4 |
| S10a no length check | both | W-10 FAIL ×1 at the huge leg: `the library raised MemoryError` (gap and duplicate legs stayed green — the gap leg is doubly guarded, as A2 says) |
| S10b no seq-list check | both | W-10 FAIL GREEN ≠ RED coverage seq 2 (duplicate leg) |
| S11a no version check | both | W-11 FAIL ×2 (`version` 2 and `true` legs) |
| S11b no non-array check | both | W-11 FAIL ×3 (dict, null, 7) |
| S12 floor stays `if not verified` | both | W-12 FAIL `RED [coverage]: no checkpoint verified …` ≠ GREEN 0 cards |
| S13a exporter always emits the key | export | W-13 FAIL `Lists differ: [… 'chain_checkpoints' …] != [three]` |
| S13b stamp whenever the head moves | worker | W-13 FAIL, the chain dict gains `'chain_head': 1` |
| S14 `>` → `>=` | worker | W-14 FAIL `[1, 1, 2] != [1, None, 2]` |
| S15 the chain step's refusal swallowed | worker | W-15 FAIL `None != 'chain_head ValueError: …'` |
| S16 the head is read again after signing | anchor | W-16 FAIL `3 != 2` |

"Both" means one rule restated in each verifier, one hunk in each, so that the two still agree and the witness's own assertion, not only `_both`'s agreement check, must catch it. S01c, S02 and S08 are single-verifier, as the plan names them.

## Runs
| run | HEAD / dirty | summary | wall |
|---|---|---|---|
| red1 (pre-commit, same module bytes) | `47d88b78` / 1 | `Ran 16 tests in 26.227s` `FAILED (failures=15)` | 27 s |
| proto1 (uncommitted prototype) | `47d88b78` / 7 | `Ran 16 tests in 43.462s` `OK` | 44 s |
| 22 σ runs | prototype | each `Ran 1 test` (S06b/S07a: 2) `FAILED`, 18.972–27.5 s each | 04:24:33–04:33:20 IST |
| red-at-tip | `a653b705` / 0 | `Ran 16 tests in 21.466s` `FAILED (failures=15)` | 23 s |
| guards-at-tip: `test_suite_integrity`, `test_fictional_register`, `test_pii`, `test_tenancy_guard`, `test_archmap` | `a653b705` / 0 | `Ran 57 tests in 97.265s` `OK` | 97 s |

- **`archmap --check`:**
  - at the witness commit, before the map commit: exit 1, `ARCHITECTURE_MAP.md differs from regeneration at line 989`;
  - after regeneration: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Partition.** I imported `evals/statespec_shards.py`'s `partition` and `discover`; `main()` was never run. At the tip: `154 modules; test_whole_chain_proof -> shard 2 | moved [('test_worker_seams', 2, 3), ('test_writer_order', 3, 4)]`. This equals the plan's measurement.
- **`check_landing --base e1273607… --head a653b705…`:** exit 0, `check_landing: ✓ all five checks clean`:
  - sealed set ✓;
  - append-only ✓;
  - trailers ✓ on 3 commits — the cherry-pick declares its own `unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md`;
  - digests ✓, 0 claims;
  - person-data ✓, over 892 added lines in 8 files.
- **Trailers** of both of my commits, by `git interpret-trailers --parse`: `Landing-Basis`, `Claude-Session`, `Co-Authored-By`.
- **Runtime.** The plan estimated 45–75 s. Measured: 21–26 s at the base, where most witnesses stop at `_rows`, and 43.5 s on the prototype.

## Instruments
- No census anchor, pinned set, oracle gate, `tools/` or `evals/` file, or bound file is touched. So no register entry is owed for this unit.
- The map is regenerated by its own tool. That is the lawful move `test_archmap` asks for, not a pin moved.
- The shard partition moves 2 modules (above). That is a consequence of adding the module, not an instrument change.
- The builder's moves (five pins plus the set name, and the CLI re-binding) are the builder's. "1 of 14" bound digests is true only relative to this base, and the module header says so.

## Words and screens
None. No operator, member or reporter sentence is rendered. The verdict lines the witnesses assert are the plan's §3 stranger-facing grammar, which the builder writes.

## Departures
- **W-1's order.** `_both` asserts CLI↔library agreement before it returns, so agreement comes before "exit 0" (the plan lists agreement after the lines). At the base the agreement holds: exit 1 ↔ `coverage`, and the `anchored: card` line is equal in both. So the first FAIL is exactly the exit status, as measured.
- **`_both` adds one thing the plan does not name:** a library raise becomes a named FAIL, never an ERROR.
- **W-2** asserts its CLI GREEN by regex with `\d+ events`, deliberately not pinning the count of events after the proof seal.
- **W-13** also asserts the second beat's chain dict, both beats' errors `{}`, and stamps per beat `[1, 0]`.
- **W-14** counts stamps per beat as `[1, 0, 1]`, by the authority's replies.
- **W-15** counts rows with `SELECT count(*) FROM spine.chain_checkpoints WHERE tenant_id = %s`, the plan's table name. It runs only after the first assertion, so the base FAILs and never ERRORs.
- **W-11's defect words** are the plan's §1 grammar as I read it: `[version] not 1`, `[tenant_id] not a UUID`, `[seq_to] not an integer`, `[seq_to] out of range`, `[head_hash] not base64`, `[head_hash] not 32 bytes`, `[tsa1_ref] not base64`, `[checkpoint_id] not printable`, `[row] not a JSON object`, each also as `missing` or `null`.
  - The non-array line is `UNUSABLE: the bundle cannot be read (chain_checkpoints is not an array)`.
  - The builder must use these words exactly.
- **An unmarked simplification — a slip against my own rule.** `_rows` maps rows by `seq_to`, so two rows at one head collapse to one there. W-1 asserts `sorted(K) == [1, 3]` and does not count F's rows directly; W-14 counts stamps. It carries no `ponytail:` comment.
  - The cure is one assertion in W-1: `len(F.obj["chain_checkpoints"]) == 2`.
  - Under the standing brief, a witness is changed by an agent that is not the builder.
- **The prototype and the σ runs were made by me.** They are disclosed above and never committed.

## For the ledger
- Claims for the landing, not moves now. No ledger row moves on a witness commit (ruling 125's reading: rows move only on landing).
- Plan §8 item 8: once landed, W-1 and W-2 are candidates for E\* admission under ruling 159, by a dated append, door-checked.

## Could not verify
- The prototype's agreement with the witnesses proves satisfiability only. I wrote it from the same plan as the witnesses, so it is not independent evidence about the builder's code.
- The witness module was not run under Python 3.12 (CI's interpreter); only 3.14.3 locally. The ESS-fallback path on chain tokens was not run. Linux OpenSSL was not run; the local one is 3.6.3.
- `test_stranger` and the named replay were not run. No census test was run on the prototype.
- Four dangling Docker volumes exist machine-wide. I did not establish whose they are and I touched none.

## Closure
- **Worktree.** Clean at the tip `a653b705`: `git status --porcelain` printed nothing, count 0. Not pushed.
- **Container.** `spine-intake-test-pg-4809` is absent: `docker ps -a --filter … -q | wc -l` = 0 after the last run. `db_util.stop_db` removes it with `-v`. No other worker's container was touched. The running unittest processes I saw belong to other workers (4795 and others); I touched none of them.
- **Scratch.** Only under `<S>/4809/`: `run.sh`, `sigma.py`, `logs/`, `sigma/` (22 diffs, 22 logs, `ALL.out`), `proto/`, `tmp/`, `commit-msg*.txt`, `map-msg.txt`.
- **Harness.** The harness refused no command. The session was cut by the usage limit after the σ driver had finished (04:33:20 IST, measured from the task output), and resumed at 07:19:32 IST.
  - The coordinator asked me to re-run a driver that was mid-flight at the cut. I did not re-run this one, because it was not mid-flight: the task output shows `sigma.py exit: 0`, all 22 result lines are present, and all five prototype files were byte-equal (`cmp`) to their saved copies when I resumed.
- **Revert** (newest first): `git -C <WT> revert --no-edit a653b705ee4bf473d11cfef5eea72fb7252918c8 4bdac91dfdf6ed6908afd4800f5032871b7fddd3`.
- **Clock:** `date`, IST — started Thu Oct 1 04:05:55 2026, ended Thu Oct 1 07:23:36 2026.
- **Walls.** No walled path was opened. Nothing was pushed. No `gh`, no network.
