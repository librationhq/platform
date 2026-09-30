*Saved by the orchestrator from door 4760 (TH-1 plan)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4760: PLAN door on TH-1 (investigator 4753's plan, ruling 158)

## Basis
- **Who I am.** I am door 4760, a PLAN door running on Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined.
- **What I did not make.** I made none of what I judge. The plan is investigator 4753's. The held re-cut `1496ba3c` belongs to another maker. `main` and r17 are other hands' work.
  - The only code I wrote was a scratch prototype of the plan's design, made in my own detached worktree. It was never committed and has been removed.
  - It is evidence about the design, not a build. Nothing below claims it is what a builder will write.
- **Tips.**
  - `main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`
  - r17 = `d3c31be4c45adb9e415cb00cef0437f7988480dd`
  - Held re-cut = `1496ba3c6d05c10418930c747eb89c40ec85267a` (parent `aec4670b`)
  - C HEAD = `7fb00e4b8` (the plan read C at `83721028b`)
  - The plan: C `exchange/session-prepared-2026-09-25/investigations/th1-whole-campus-proof-PLAN-INV-4753/PLAN.md`
- **Read whole.**
  - Both of my briefs, the plan, and 4753's brief.
  - `THE_HANDOFF.md` §2, §3, §4.7 and §8; `TESTING_DOCTRINE.md`.
  - `STANDING_AUTHORITY.md`: sets one to three, rules 34–38, and the 2026-09-24 entries.
  - `CHECKER_CHANGES.md`: entries 1–13, 14 and 23 in full, and every heading at r17.
  - C `exchange/RULINGS_2026-09-30.md`: rulings 122–125, 138–143 and 157–164, with the hand's readings.
  - The two earlier tenant-head design reviews (4651).
  - Product files: `store/anchor.py`, `proof/export.py`, `proof/verify.py` and `verifier/verify_libration_export.py` whole. From `worker.py`, organ 5, `_terminal` and `beat()`. From `paging.py`, lines 1–300. `stranger_capture.verifier_verdict`.
  - Test rules: the census tests' rules, `test_rls_probe`, and `test_suite_integrity`'s database rule.
  - Migrations: excerpts of 0002, 0005, 0006, 0116 and 0127; 0128 at r17.
- **What I ran.** Everything ran in `spine-intake-test-pg-4760` only, one run at a time. Scripts and logs are under `<S>/4760/`.
  - `drive_main.py`: at `main`.
  - `anchors_r17_plus0129.log`: r17 plus the plan's migration, byte for byte.
  - `drive_r17.py`, with logs `drive_r17.log` and `drive_r17_t2.log`: r17 plus a prototype of the producer, the export and the LIBRARY rule. The published CLI was left unchanged, deliberately.
  - `incumbents_proto.log` and `census_moved_proto.log`.
  - `cost_rows.py`, `sigma_len.py`, `authority_malformed.py` and the shard partition: their output went to the terminal only, and I quote it below.
- **Clock** (from `date`): started Wed Sep 30 22:45:42 IST 2026; ended 23:31:05 IST.

## Findings, by charge

### 1. The present failures, driven at `main` (`drive_main.log`; `Ran 3 tests in 19.046s`, `OK`)
- **F (the stranger refuses).** Events: `[(1, 'emergency_handoff.artifact_ratified', True, 'tenant'), (2, 'report.received', False, None)]`.
  - Route export, then the CLI with CA and head pinned: `F CLI exit 1` / `RED [coverage]: event seq 1 rides under no verified checkpoint`.
  - Library: `F LIB False coverage`.
- **T (the terminal holds).** Three beats with sign and CA each give `'held': [{… 'layer': 'coverage', 'detail': 'event seq 1 (card None) is covered by no verified checkpoint …'}]`, then `T card base resolved_pending_proof`.
- **P (the page lane).** The plan's reading holds, now by a drive.
  - A fold-quarantine page: `P beat1 … 'quarantined': 1 … 'quarantine_pages': 1` and `P pages [('fold_quarantine', True)]`.
  - Events: `[(1, 'report.received', False, None), (2, 'page.sent', True, 'system')]`.
  - `P CLI exit 1` / `RED [coverage]: event seq 2 rides under no verified checkpoint`.
  - Only `page.sent` was driven. `page.stale_escalated` and `page.acknowledged` were read, not driven.

### 2. The digest
- **Sizes.** The tag is 24 bytes and the chain preimage is 80. This was measured on the prototype's own stamp: `VECTOR preimage bytes 80 tag bytes 24`, and `VECTOR head_hash == row_hash(seq 3): True`.
- **Independent vector.** `openssl ts -verify` over the test's own hashlib-derived digest (`bytes.fromhex` on the tenant) exited 0 against the producer's token (`uuid.UUID(t).bytes`). So the producer's and the verifiers' tenant bytes agree in practice.
- **Domain separation** (card preimage 48 bytes, root‖range; chain preimage 80 bytes, tag first). I crossed the tokens in both verifiers' own token checks:
  - Library: `card-token over chain digest: ts-verify failed`, `chain-token over card digest: ts-verify failed`, `chain-token over chain digest: None` (verifies).
  - CLI `verify_token`: `False` / `False` / `True`.
- **What the head binds.** By reading: each canonical envelope carries `tenant_id` and `seq`, and `row_hash` chains every earlier envelope from genesis. So the head's hash binds the campus, the extent and every earlier envelope.
- **No new import.** The CLI needs `bytes.fromhex` behind the existing `UUID.fullmatch`. The import pin is exact at `test_third_party_verifier.py:1044-1051`.

### 3. The covering rule and every negative the plan lists
All legs were built from the lawful fixture F, each by one named edit; the library prototype is in `drive_r17.log`. Every verdict matches the plan's §5 except the two W-10 points noted below.

| Negative | Library result |
|---|---|
| Lawful, pinned | GREEN, then `anchored: card …`, then `anchored: chain seq 1..3 of campus 00000000-0000-4000-8000-000000000001 at … (chain checkpoint …)` |
| Converse (no key) | coverage seq 1 |
| Middle event omitted | coverage seq 3 + K3 `[chain]` |
| Final event omitted, unpinned | GREEN (HEAD NOT PINNED) + K3 `[chain]` |
| Final event omitted, pinned | truncation |
| Payload substituted | coverage seq 3 + `[chain]` |
| Campus relabelled | `[chain]` |
| Range relabelled | `[timestamp]` |
| Head relabelled | `[chain]` |
| Card token as the campus's | `[timestamp]` |
| Campus token as the card's | `RED timestamp` for card A |
| Tail appended, unpinned | coverage seq 4 |
| Tail appended, pinned | truncation "past the pinned head" |
| Gap, re-stamped by the pinned authority | coverage + `[chain]` |
| Card-free duplicate, re-stamped | coverage + `[chain]` |
| Non-array | unusable |
| `version: true` | `malformed … [version] not 1` |
| All card-free, pinned | `0 anchored card(s); all 1 events covered …` |

- **Wrong authority and malformed rows** (`authority_malformed.py`, output to terminal).
  - Pinned CA only: coverage seq 2. Both CAs (one concatenated PEM): GREEN.
  - Each of the 12 malformed classes gave its named `malformed: chain checkpoint row #1 …` line and coverage, with no raise.
  - An id containing a newline is named by position only; no line was forged.
- **W-10 exceptions** (advisories A2 and A3): a duplicate of card A's event is refused at MERKLE first, and the gap leg survives its named σ.
- **No wrong GREEN.** I found no bundle the rule wrongly calls GREEN. The index rule is sound because:
  - the chain layer validates the whole seq-sorted list from genesis;
  - a verified row forces `events[:H]` to be exactly the genuine 1..H, since the head hash is bound by the token and the chain;
  - card events are covered only by their own card.
- **CLI not prototyped.** Its lines are by reading only (see Could not verify). The **unchanged** CLI refuses the new keyed bundle: `F lawful UNCHANGED CLI exit 1 | RED [coverage]: event seq 1 …`. That is the plan's "older verifier never passes it".

### 4. "Never rescues a card", "never covers above its head", and legacy bytes
- **Rescue.** Card A's own token replaced gives `RED [timestamp]` although both chain rows are valid.
- **Above the head.** An appended card-free tail is refused.
- **Legacy.** A campus with no card-free record reported `L beat1 chain {'sealed': 1, 'quarantined': 0, 'anchored': 1, 'anchoring': 'on'}` with no `chain_head`, and `L keys ['card_merkle', 'checkpoints', 'events']`. `write_export`'s bytes therefore do not change.

### 5. The producer
- **Measured** (`drive_r17_t2.log`):
  - F: `B1 … 'chain_head': 1`, `B2 … 'chain_head': 3`, then `B3` has no key.
  - No re-stamp: `R beat1 … 1`, `R beat2` has no key, `R beat3 … 2`.
  - Lost stamp: `S beat1 errors {'chain': 'chain_head ValueError: the fictional stamp was lost after signing'}` with no key, then `S beat2 … 'chain_head': 1`. That is two authority replies for one row.
  - W-2 construction: `T beat1 … 'chain_head': 2`, `T beat2 … terminal {'resolved': 1, 'returned': 0, 'held': []}`, `T base resolved`.
- **By reading:** two workers, the lost COMMIT acknowledgement, and the concurrent append.
- **The four whole-dict asserts** stay true. On the prototype, `test_terminal_organ`, `test_worker_seams`, `test_proof_verify`, `test_proof_export`, `test_overlay_release` and `test_governed_handoff` gave `Ran 170 tests in 852.280s` / `OK`. `test_governed_handoff.py:2841` holds.
- **The ceiling** (a stored row that does not verify, with a high head). Measured:
  - It silences the producer, and the terminal holds at coverage every beat (`C beat1`, `C beat2`).
  - The hold's detail carries no chain line.
  - A later card-free event lifts it: `C beat3 … 'chain_head': 3 … 'resolved': 1`.
  - **Judgment:** acceptable as a named ceiling. Nothing false is sealed. Writing such a row needs INSERT on `spine`, a power that already reaches `event_staging`. The incumbent class (a stray `card_merkle` leaf under `ON CONFLICT DO NOTHING`) wedges a card for good, which is worse.
  - Two cheap improvements are advisory (A7).
- **Unnamed failure path.** When the card loop raises, the chain step does not run that beat. By reading, the plan's failure table does not name this (A12).
- **The D-decisions.**
  - D-1 to D-3 and D-5 to D-11 are sound engineering. None of them resolves anything of the founder's.
  - D-4 is sound for correctness, but its cost is understated (A8).
  - F-1 is answered by ruling 162, F-2 is already before him, and F-3 is pre-existing.

### 6. The stamp budget
- The bound (≤ 5,760 per campus per day, 0 without a card-free record) holds by reading, **per worker process at the default interval**: at most one stamp per `_seal`, and at most two `_seal` calls per beat.
- F measured two stamps.
- TH-1 does not make AN-1 harder: v1 already binds the head, and the rows serve as they are. There is one AN-1 note in A9.

### 7. Instruments
All five anchors and the insert-only class were measured, not predicted, at r17 plus the plan's migration (`anchors_r17_plus0129.log`). The ALWAYS and RLS counts were also recomputed by the test's own regex over comment-stripped migrations: 128 files give 106/64, and 129 files give 107/65.

| Instrument | r17 | With the plan's migration |
|---|---|---|
| ENABLE ALWAYS anchor | 106 | `107 != 106` |
| ENABLE RLS anchor | 64 | 65 |
| Governed foreign keys | 53 | `54 != 53` |
| Internal RI triggers | 456 | `464 != 456` |
| Surfaces | 85 | `86 != 85` |
| `INSERT_ONLY_TABLES` | 23 | `Lists differ: ['spine.chain_checkpoints'] != []` |

- **Unedited instruments.** `test_rls_probe` passed without an edit. The other migration laws also passed (no weakening, strict CREATE shape, RLS law, self-record, gapless).
- **With the plan's moves applied** in scratch: the five census modules plus `test_third_party_verifier` gave `Ran 58 tests in 107.130s` / `OK`. That includes the insert-only UPDATE, DELETE and TRUNCATE CASCADE probes, by name and in replica mode, on the new table.
- **The named replay.** Its conclusion grammar (`stranger_capture.py:57-63`) matches only lines starting `GREEN|RED|UNUSABLE`. The new lines start with `anchored:`, `unverified:` or `malformed:`. No layer is added.
- **Bound files.**
  - Only the CLI's digest moves (1 of 14), relative to TH-1's base.
  - `test_third_party_verifier.py` is byte-unchanged by TH-1. The held unit changes it (A1).
  - Its only card-free comment (`:355-356`) stays true.
- **Disclaimers.** The governed-handoff lines `:2748`, `:2864` and `:2872-2873` are unchanged on r17 and are rightly in scope.

### 8. The held unit's overlap, against the bytes of `1496ba3c`
- **Files touched.** Six files: `export.py` (+4 −2), `verify.py`, the CLI, `EXPORT_FORMAT.md`, `test_proof_verify.py` and `test_third_party_verifier.py`. It does not touch `stranger_sources.json`.
- **Resulting digests.** The CLI becomes `c6128229…` and `test_third_party_verifier.py` becomes `4898fc2d…`. So its own landing owes a two-digest re-binding.
- **Where the plan's §4 table is wrong** (A11):
  - The EXPORT_FORMAT hunk is a mid-file insertion at `main`'s :530, not an end-of-file append, so it causes no textual conflict with TH-1's append.
  - The `export.py` hunk is `read_export`'s docstring "Raises" sentence (:149-151). This is now established.
  - `verify.py` has two hunks, :420-428 and :479; the CLI has :474-482 and :533. They are in different hunks from TH-1's regions.
- **What TH-1 rebases over:** those hunks, the adjacent `read_export` docstring, and the two re-bound digests.

### 9. The witnesses
- **Measured first reds.**
  - W-1: `RED [coverage]: event seq 1 …` (4753's log, and my F).
  - W-2: the `coverage` hold (T).
  - W-3: the three-key export.
- **First reds that hold by reading:** W-14 (`None != 1`), W-15 and W-16 (the base beat never signs).
- **First reds not named:** W-4 to W-12 (A4).
- **Sabotages.** Each σ bites by reading or prototype, except:
  - W-10's gap σ (A2): measured, the verdict is unchanged without the length check (`coverage` + `[chain]`).
  - W-8's σ, which depends on CA order (A5).
- **Shard.** Measured with the sealed `partition` (imported; `main()` never run): `153 modules; test_whole_chain_proof -> shard 2 | moved [('test_worker_seams', 2, 3), ('test_writer_order', 3, 4)]`.
- **Runtime.** The 45–75 s estimate is consistent with my prototype drives. Two drive tests took 20.4 s and 20.6 s, container included, covering about 25 verifications and 5 campuses. The doctrine's shard-2 baseline is a step mean of 661.2 s (max 733) against the 1,800 s cap.

### 10. What a person sees, and whether the plan is buildable
- The stranger's and maintainer's surfaces are as below.
- Every new sentence in `EXPORT_FORMAT.md` is a claim a stranger will rely on; several drafts need correcting (A10).
- A maker can build from the plan once A1–A6 are applied.

## What a person sees
- **The stranger.** The library prototype printed the plan's §3 lines in the plan's order:
  - `GREEN … (head pinned and reached)`
  - `anchored: card <A> at <T> (checkpoint <X>)`
  - `anchored: chain seq 1..3 of campus <id> at <T3> (chain checkpoint <K3>)`
  - Without a pin, "HEAD NOT PINNED" is still printed.
  - Refusals keep today's first line and add `unverified: chain checkpoint <K> [chain|timestamp]`.
- **The maintainer.** The beat line shows `chain: {…, "chain_head": H}` only on a stamp, and `errors: {"chain": "chain_head ValueError: …"}` on a refusal. A coverage hold never says which chain row failed (A7).
- **The operator.** Cards on such campuses now reach `resolved` (measured).
- **Member, reporter, recipient:** nothing new.

## BLOCKING
**None.**

## Advisory
- **A1. The base is `main` carrying the held fix (ruling 162), not "the r17 queue base" (plan §8).**
  - Ruling 162 lands `1496ba3c` first, and TH-1 "builds on it" (the hand's reading, C `RULINGS_2026-09-30.md:322`).
  - The held fix moves two bound digests itself and does not re-bind them. TH-1's "1 of 14" and "the other 13 unchanged" are true only relative to that base.
  - Cure: the maker briefs name the base. If door 4755 refuses, TH-1's dispatch waits (158's reading: a held file on the path goes to him).
- **A2. W-10's σ "drop the length check (gap)" does not redden W-10** (measured, `sigma_len.py`).
  - Without the length check the seq-list check still refuses the gap. The check's only effect is to prevent a `MemoryError` on a readable `seq_to` of 2**63-1; the prototype answers `[chain]` in 0.07 s.
  - Cure: add that huge-`seq_to` leg as the length check's witness, and disclose the gap leg as doubly guarded.
- **A3. W-10's duplicate must be card-free.** A duplicate of card A's seq-2 event is refused at MERKLE first (`card …: a card_merkle leaf does not match …`, measured), so the seq-list σ never reaches it.
- **A4. Name the first reds of W-4 to W-12.** Each should FAIL at `_rows`'s `Lists differ` against `['card_merkle','checkpoints','events']`. This makes §8's "a FAIL at each first assertion named in §5" checkable.
- **A5. W-8's CA order and library leg.**
  - The library takes one `trusted_ca_pem`, so "both CAs" means the two PEMs concatenated (measured GREEN).
  - The CLI leg must put the pinned CA first, or run both orders. With `--ca foreign --ca pinned`, the σ "first CA only" still reads GREEN, because K3 covers 1..3.
- **A6. Library tolerance and placement.**
  - `read_export` "with the same tolerance as `root_hash`" raises `TypeError` for `chain_checkpoints: null` or a number, where the CLI says UNUSABLE, so `_both` would ERROR. Iterate only a list.
  - The library's parse "before events" would raise `AttributeError` on a direct call with a list root. Place it after the `export["events"]` sort's try.
- **A7. The stored-row ceiling: keep it, improve it cheaply.**
  - The terminal keeps only lines containing the card id (`main` `worker.py:1553-1555`), so a stray chain row never reaches the maintainer's beat line (measured).
  - Cure: count only rows whose `head_hash` equals the event's `row_hash` at `seq_to` (one join), and let holds carry chain lines.
  - Upgrade: verify the stored maximum against the pin (this needs the pin in `_seal`).
- **A8. D-4's cost is understated and grows with the campus's history.**
  - A verifying row costs 2–3 openssl processes, not one.
  - Prototype: 1/10/50/200 rows took 0.03/0.29/1.50/5.97 s.
  - Every export carries every row at or below its head, and the terminal verifies the whole-campus export every beat that has a pending card.
  - Name this as the ceiling, or take D-4's second option (walk down from the highest head and stop at the first verifying row) for coverage.
  - By reading: `_uncovered_card_free` scans every event of a campus with no chain row, every beat. A partial index `(tenant_id, seq) WHERE card_id IS NULL` is the upgrade.
- **A9. The stamp budget statement.**
  - The bound is per worker process at the default `--interval`; two workers double it.
  - Name ruling 139's provisional ceiling of 100 a day beside it. No ceiling is enforced in code (grep found none). TH-1 alone can exceed it, so any activation of a real authority (his act) waits on AN-1 or a cap.
  - For AN-1: `card.proof_finalized.checkpoint_id` will need to say which table it names.
- **A10. `EXPORT_FORMAT.md` drafts.**
  - (i) Amend "## The file" (`:44-57`, "Three top-level keys"; "Unknown extra keys are ignored"). A fourth key is now reserved, and a mis-shaped one is UNUSABLE; review 4651 asked for this sentence.
  - (ii) Add the unchecked order promise to the opening's counted exceptions.
  - (iii) Say that the campus in `anchored: chain` is the bundle's own claim unless `--head` is pinned. Say that a timestamp proves the bytes existed at genTime, not who made them. The file does not say this today.
  - (iv) "No key without card-free records" should read: the key appears only when rows exist at or below the head.
  - (v) The exporter never produces an all-card-free bundle (`export_card` needs a card and a card checkpoint).
- **A11. Correct §4's held-unit table to the `1496ba3c` bytes (charge 8).**
- **A12. Stale words missing from the plan's file list.**
  - `_seal`'s docstring. Also add the row "card loop refused → no chain step this beat" to the failure table.
  - `_terminal`'s sentence "The only anchor this organ causes is `_seal`'s … `_unanchored_cards`' rule" (`main` :1455-1457).
  - `VerifyResult`'s list of line kinds (`verify.py:129-140`).
  - The CLI's P-1 paragraph.
- **A13. "TH-1 takes no locks" is inexact.** The INSERT's two foreign-key checks take FOR KEY SHARE on the tenant row and the head event row. Nothing in the tree conflicts with them: events are never updated, and `_mark_beat` takes FOR NO KEY UPDATE. Say so.
- **A14. Widen the builder's done list.** Add `test_overlay_release`, journeys 1–4, `test_process_export`, `test_walk_join`, `test_console_ledger`, `test_full_loop_rehearsal`, `test_walked_reach`, `test_capability_ledger`, and `test_stranger` (expected red until the re-binding).

## Could not verify
- The CLI rule was not prototyped, so its lines and the `_both` agreement are by reading only.
- Not exercised or not run:
  - the ESS fallback on chain tokens;
  - `db/apply_harness.py` with the migration;
  - the full oracle, CI, and Linux OpenSSL;
  - the named replay;
  - `test_living_loop` and journeys 1–5 on the prototype.
- W-16's race, two workers, and the lost acknowledgement are by reading only.
- `page.stale_escalated` and `page.acknowledged` were not driven.
- Door 4755's verdict on the held fix is unknown to me.
- The witness module's seconds are an estimate.
- The outputs of `cost_rows.py`, `sigma_len.py`, `authority_malformed.py` and the partition were printed, not logged.

## Closure
- **Container.** `spine-intake-test-pg-4760` is gone: `docker ps -a --filter` counts 0.
  - Every start and stop went through `db_util`'s `docker rm -f -v`.
  - Four dangling volumes exist machine-wide. I did not establish whose they are, and I touched none of them.
- **Processes.** None of mine is left running; both background runs exited 0.
- **Scratch worktree.** `<S>/4760/wt` was removed with `git worktree remove --force` (exit 0). Its prototype edits were uncommitted. W2's `git status --porcelain` is empty.
- **One slip, disclosed.** My first census run used `python3 -m unittest` with the working directory in front of `PYTHONPATH`. It imported the session's primary worktree (`ac26388c7`) read-only, under `-B`. I discarded that run and re-ran with `-P`. That tree shows only the ignored `.claude/.oriented/`. The untracked `node_modules/` listed in the session's opening snapshot is absent. I never touched that path, and I did not establish the cause.
- **Harness block.** The harness refused one command, verbatim: "Blocked: sleep 60 followed by: grep … To wait for a condition, use Monitor with an until-loop … Do not chain shorter sleeps to work around this block." I issued no sleep again.
- **Walls.** No walled path was opened, and nothing was pushed.

SAFE
