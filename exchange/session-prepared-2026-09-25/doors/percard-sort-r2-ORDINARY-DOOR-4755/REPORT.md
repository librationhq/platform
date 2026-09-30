*Saved by the orchestrator from door 4755 (ordinary door on the held per-card verifier fix, re-cut 1496ba3c)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4755: the ordinary door on the held per-card verifier fix, re-cut as `1496ba3c` (ruling 162)

*Returned as text. The harness refuses a sub-agent's report file. In this report `<S>` means the session scratchpad the brief names, and `~` means the home directory. The account name is left out of paths, following the convention of the records' landed copies.*

## Basis

- **Who judged.** Door 4755, Claude Opus 5.5, run at the effort my definition pins (the standing brief notes the founder asked for high). I cannot read any served-model metadata beyond the harness's own statement.
- **What I built.** None of it. Maker 4630 wrote the fix and both witnesses (`4b28f9a3`). The hand made the re-cut. Doors 4628 and 4631 made the earlier reviews. I spawned no agent, pushed nothing, and edited no tree except my own scratch worktree, which I have since removed.
- **Tips.** All read from the local refs of W2 (the object store); I did no fetch.
  - Judged: `1496ba3c6d05c10418930c747eb89c40ec85267a` on `claude/percard-sort-4630-r2`. Its parent is `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, the brief's `main`.
  - Original: `4b28f9a336e476f81572fef42fadb626a796ddf8`, parent `5f149842d9425cb4c025468a844960d7ebd4fea3`.
  - `main` moved during my review. Someone's fetch moved `origin/main` in the shared store to `85434a0e40a8baea4ca094a29e73f407a55e47ff` (one commit, "records: part 15 of 2026-09-30, re-cut (A) …"). `git diff --stat aec4670b 85434a0e` over the six files, `tools/stranger_sources.json`, `tools/stranger.py`, `stranger_capture.py` and `exchange/CAPABILITY_LEDGER.md` prints nothing.
  - C (the records checkout) is at `7fb00e4b8`, with other hands' uncommitted edits; I only read it.
- **Read whole, in this order:**
  - both briefs;
  - in the tree: `THE_HANDOFF.md` §2, §3, §4.7 and §8 with the §8.8 index; `TESTING_DOCTRINE.md` whole; `STANDING_AUTHORITY.md` rules 27, 28, 36–38 and entries 64 and 89; `CHECKER_CHANGES.md` entries 1–5, 12–14, 23 and 24, plus the list of all entries;
  - in C: `RULINGS_2026-09-30.md` rulings 122–125, 142, 159 and 161–164 with the hand's readings; door 4628's report; maker 4630's report (and its `failure_modes.md`, `sabotage_4630.py` and `f5_probe.txt`); door 4631's brief and its partial report;
  - at the tip: `verify.py`, `verify_libration_export.py` and `export.py` whole; both test diffs and the helpers they call; `EXPORT_FORMAT.md`'s array-order, MERKLE, A5 and A8 paragraphs; the verdict paragraph of `verifier/README.md`; ledger row `R-S8.tamper` and the rules of the ledger test; `tools/stranger.py::check_source`; `statespec_shards.discover` and `partition`.
- **What I ran.** Every item below is re-derived in the numbered findings. Captures are in `<S>/4755/`.
- **Clock.** `date` read `Wed Sep 30 22:40:58 IST 2026` (17:10:58Z) at the start and `23:29:22 IST` (17:59:22Z) at closure.
- **Environment.** macOS; Python 3.14.3 for every module run; Python 3.12.14 (no `psycopg`) for DB-free CLI and fuzz runs only; OpenSSL 3.6.3; Docker 29.8.1. This is not CI.

## Findings

**1. Red first (my own run).**
- **Setup.** I laid base `aec4670b`'s three verifier files over my worktree at `1496ba3c`. `git hash-object` confirmed base blobs `9dd3028b`, `038882d9` and `cb01f897`, and tip test blobs `d4499e84` and `afa135a6`.
- **Run.** 17:17:02Z–17:17:37Z: `Ran 2 tests in 34.208s` / `FAILED (failures=2)`.
  - In-tree witness: fails at `test_proof_verify.py:1305` with `AssertionError: "RAISES TypeError: '<' not supported betw[28 chars]str'" != (False, 'merkle', …)`. Its earlier `assertIn('"seq": [NaN]', …)` passed, so the file does carry NaN.
  - CLI twin: fails at `test_third_party_verifier.py:656` with `((1, '', 'Traceback (most recent call last):…`. The stderr ends `line 533, in verify_export` / `card_events.sort(key=lambda e: e["seq"])` / `TypeError: '<' not supported between instances of 'int' and 'str'`. Its `_verdicts` in-tree side reads `('RAISES TypeError', …)`.
- **Restore.** I restored with `git checkout 1496ba3c -- <three>`. The blobs then equalled the tip's (`01ab0c6f`, `3604423a`, `12c5e23a`) and `git status --porcelain` printed 0 lines.
- **Green.** Both witnesses pass at the tip inside my 16-module run (17:27:42Z–17:33:36Z): `Ran 280 tests in 353.380s` / `OK`.
- **The re-cut is the doored change (the unit brief's check).**
  - `git patch-id --stable` gives `a726e0b2a6d6431ba46f4d70e217554534bab573` for both `1496ba3c` and `4b28f9a3`.
  - Five of the six blobs are equal.
  - `verifier/EXPORT_FORMAT.md` differs (`686e0cf0` against `22f56648`) by exactly main's own 21-line section, "### Fictional emergency-handoff payload version (0127 candidate)". It came from `78f86039e`, the only commit on main since `5f149842` that touches any of the six paths.
  - `git diff 4b28f9a3 1496ba3c` and `git diff 5f149842 aec4670b` over the six paths are equal once hunk headers and index lines are dropped: `cmp` exit 0, 27 lines each.
  - Numstat for `aec4670b..1496ba3c` is 4/2, 9/3, 44/0, 29/2, 19/0, 9/3: +114 −10, the maker's table.
- **The witnesses are untouched by anyone after the maker** (standing item 2). The witnesses and the fix are one commit by one maker. The two test files at `1496ba3c` are blob-identical to `4b28f9a3`'s, so the re-cut touched neither.

**2. Both sort-restoration sabotages (the maker's σ, re-applied).** My driver is `<S>/4755/sigma.py`.
- Each σ inserts `card_events.sort(key=lambda e: e["seq"])` after `card = shown(card_id)` (CLI) or after `card = _shown(card_id)` (in-tree): one hunk, +1 −0. `cmp` against `sabotage_4630.py`'s own rule applied to the tip's bytes says `identical`.
- Each σ ran over 15 modules in one process: both witness modules, `test_proof_export`, journeys 1–5, and every E\* module that references either verifier or the beat (`test_console_holds`, `test_console_ledger`, `test_full_loop_rehearsal`, `test_health_seam`, `test_living_loop`, `test_triage_exits`, `test_terminal_organ`). After each, the driver asserted a restored blob and a clean tree.

| σ | run | red |
|---|---|---|
| σ-CLI | 17:34:34Z–17:40:16Z, `Ran 204 tests in 340.904s`, `FAILED (failures=1)` | only the CLI twin, at `:656`: `((1, '', 'Traceback …` |
| σ-in-tree | 17:40:16Z–17:46:13Z, `Ran 204 tests in 356.060s`, `FAILED (failures=2)` | the in-tree witness at `:1305` ("RAISES TypeError"), and the CLI twin at `:656` in its `_verdicts` in-tree element only |

This confirms the maker's sentence "Restoring the card sort in either verifier reddens its named witness and nothing else in the two modules". Nothing outside those two modules went red either.

**3. F5: sequence values that are not finite integers.** My builder is `<S>/4755/f5_build.py`, DB-free. It builds bundles of our own export format on fictional data:
- The suite's own `_chained` and `_cp` helpers.
- The suite's `_generate_local_tsa` authority, signed through `make_query` (door 4631's probe had failed by skipping that step), so the tokens really verify.
- One named edit per bundle: its seq values.
- Rows chained in the order the verifiers' one sort gives, so CANONICAL and CHAIN pass.

I read every bundle with base's and tip's verifiers: the CLI in its own process and in-tree `verify_export(read_export(…))`, pinned and unpinned (`<S>/4755/verdicts.py`, output in `f5_verdicts.txt`). At each commit the CLI and the in-tree verdict were the same kind in every row.

| seqs in chain order (cards) | pin | base | tip |
|---|---|---|---|
| 3, NaN, 1 (3 and 1 on X); X anchored over the **second** sort's order | none | GREEN (HEAD NOT PINNED) | RED [merkle] "no checkpoint carries this card's recomputed Merkle root" |
| same | `1:<the chain's own head>` | GREEN (head pinned and reached) | RED [merkle] |
| same bytes pattern; X anchored over the **one** sort's order | none | RED [merkle] | GREEN (HEAD NOT PINNED) |
| same | `1:<own head>` | RED [merkle] | GREEN (head pinned and reached) |
| same; X anchored over both orders | none / pinned | GREEN | GREEN |
| 1, NaN (NaN at the head) | none | GREEN | GREEN |
| same | `99:<head's own row_hash>` | RED [truncation] "…seq nan, not the pinned head seq 99 (not an integer)" | same |
| 1, 2, Infinity | none | GREEN | GREEN |
| same | `99:<own row_hash>` | RED [truncation] "(not an integer)" | same |
| −Infinity, 1, 2 | none / `2:<own head>` | GREEN / GREEN pinned | same |
| 1, 2.5, 3 | none / `3:<own head>` | GREEN / GREEN pinned | same |
| 1, 2.0 | none / `99:<own row_hash>` | GREEN / RED [truncation] "(not an integer)" | same |
| 1, 2, 3 (control) | none / pinned | GREEN / GREEN pinned | same |
| 1, 2, `1e400` (a *standard* JSON number; decodes to inf) | none | GREEN | GREEN |

What this establishes:
- **The only movement between base and tip is NaN's leaf order.** It flips GREEN↔RED [merkle] depending on which order the card's root was anchored over, and it does so with a pin too, when the pin is the malformed chain's own head.
  - That refutes maker 4630's F5 sentence, "it can only move an UNPINNED verdict or a RED". Door 4631 predicted this qualifier; it is now measured.
  - No forgery is shown or possible from these rows. Every GREEN required the pinned authority's token over that exact recomputed root. `seq` is bound into the canonical bytes, which bind the row hash (`_canonical` re-serializes the event's own seq; `12.0` serializes as `12.0`, not `12`). Libration's producer writes `seq bigint NOT NULL` (`db/migrations/0002_sealed_store.sql:112`). So no export the producer makes can carry NaN. The two lawful route-served exports in finding 4 read identically at both commits.
- **Pre-existing, not this unit's (identical at base and tip):**
  - −Infinity, 2.5 and `1e400` ride inside a GREEN, pinned included.
  - Whether a NaN bundle reads at all, and how, depends on the stranger's Python. Over 20,000 random NaN-bearing lists (`sortdiff_4755.py`), `sorted()` gives a different index order under 3.14.3 and 3.12.14 in 4,138 (`diff … | grep -c '^<'`). Example: `[nan, 5, 1, 5, 5, 6]` sorts to indices `[2, 0, 1, 3, 4, 5]` under 3.14 and `[0, 2, 1, 3, 4, 5]` under 3.12.
  - End to end: one bundle (seqs NaN on Y, then 5, 1, 6 on X, listed in that file order and chained in 3.14's order) is `exit 0 GREEN` under 3.14.3 with base's CLI and with tip's CLI. Under 3.12.14 it is `exit 1 RED [chain]: event seq nan — prev_hash is not the prior row's row_hash (genesis-rooted linkage broken)` with both, stderr 0 B.
  - My NaN-included fuzz (`fuzz_4755.py`) even differs on whether the first sort raises: seed 1 passed 20,934 lists under 3.12.14 and 20,935 under 3.14.3.
- **With no NaN, dropping the second sort is behaviour-neutral as measured.** Five seeds (4755, 4756, 1, 2, 3): 21,261 + 21,140 + 21,216 + 21,074 + 21,239 = 105,930 lists passed the first sort under each of 3.14.3 and 3.12.14, with per-card RAISED 0 and REORDERED 0 under both. This closes the maker's "under 3.12's sort not measured".
- **Judgment: the unit may land with F5 as an advisory; no cure is owed first.**
  - No forged acceptance exists.
  - The movement affects only non-JSON input that no Libration export can hold, and both verifiers agree at each commit.
  - The same-Python-repeatability problem and the non-finite acceptance are both pre-existing, so holding this unit cures neither.
  - The cure changes this unit's own witness expectation, so it belongs to its own unit with its own red-first run. The smallest cure and its witness are in A1.

**4. Acceptance does not move for a lawful bundle.**
- **The lawful exports.** My driver `<S>/4755/drive_lawful.py` borrows journey 5's campus and walk exactly as journey 5 borrows them from the living loop. It uses `_to_the_gate`, then one beat under the local authority (`{"resolved": 1, …}`), then `GET /api/console/cards/{id}/export`. Run at base: `Ran 1 test in 17.991s` / `OK`. It produced a 34-event export with the true head `34:5143c5df…` (from `spine.chain_state`), sha256 `9eb8a2c6ff30…`. A two-card variant (`drive_lawful2.py`, `Ran 1 test in 18.127s` / `OK`) produced 68 events, with the two cards interleaved in 4 runs in seq order and head `68:65ad5176…`.
- **Result.** Each export is GREEN in all eight readings: two verifiers, two commits, pinned and unpinned (`lawful_verdicts.txt`, `lawful2_verdicts.txt`). The CLI's stdout is byte-identical between base and tip, unpinned and pinned (`cmp` exit 0 twice), with 0 B of stderr.
- **Refusal suites.**
  - Base: `test_proof_verify`, `test_third_party_verifier`, `test_proof_export` and journey 5, 17:19:07Z–17:20:40Z: `Ran 48 tests in 93.045s` / `OK` (19 + 26 + 2 + 1).
  - Tip: the same four modules hold 50 tests, all ok inside the 280-test run. `comm` of the test ids shows no base test missing or failing at the tip; the only ids added are the two witnesses.
- **Also at the tip.** `test_process_export` (a real loopback API and worker, then the published CLI) is ok: `GREEN: 1 anchored card(s) … (head pinned and reached)`.

**5. The verdict line** (`d4628_build.py`, `d4628_verdicts.txt`). These are the bundles door 4628 named, each read by both verifiers at both commits.

| bundle | base | tip |
|---|---|---|
| A8: `_percard_bundle` (`[1,"x"]`, `[NaN]`, `[1,5]`) | CLI exit 1, **0 stdout lines, 1137 B stderr** (TypeError traceback); in-tree RAISES TypeError | CLI exit 1, **one line** `RED [merkle]: card 00000000-0000-4000-8000-0000000000a4 — a stored leaf does not equal sha256(0x00 ‖ row_hash)`, stderr 0 B; in-tree `merkle`, one line |
| A8, maker 4630's fuzz RAISED shape | CLI 0 lines, 1139 B traceback; in-tree RAISES | one RED [merkle] line in both, stderr 0 B |
| A8, maker 4630's fuzz REORDERED shape | one RED [merkle] line | one RED [merkle] line |
| A9: an event's `canonical_bytes` nested 150 deep | CLI one `UNUSABLE … nests more than 100 …` line, exit 2; in-tree `read_export` raises `TypeError` | the same (the pre-existing, documented `read_export` contract) |
| A12: head `2.0`, pinned 2 with its own row_hash / another's | GREEN pinned / RED [truncation] one line | same |
| A12: one event, seq `true`, pinned `1:<own>` | GREEN pinned | same |
| door 4628 §6 variant 7 (1, 2, "3") | UNUSABLE one line | same |
| A4: an event without `seq` | UNUSABLE `(KeyError: 'seq')` one line | same |

Across all 32 tip CLI readings in my four verdict runs, stderr was 0 B. Over 64 readings in total, CLI kind equalled in-tree kind 62 times; the 2 exceptions are A9's `read_export` path, identical at base and tip.

**6. E\* S2, as far as my runs reach.**
- Under σ-CLI, no E\* member in the 15-module set went red. That set contains the named E\* members of `test_third_party_verifier`, `test_console_ledger`, `test_full_loop_rehearsal`, `test_living_loop` (the loop-ends test included), `test_terminal_organ`, `test_console_holds`, `test_health_seam`, `test_triage_exits` and journeys 1–5. So **the CLI twin has signal (KEEP)**.
- Under σ-in-tree, the only other red was the CLI twin. That twin is E\* by the doctrine's §2 letter (the published CLI in its own process, verdict asserted) but is not named, and no named E\* member went red. So **the in-tree witness has signal (KEEP)**; its module is also carved out module-wide (doctrine §8.4).
- **Not run:** the 18 E\* modules that reference neither verifier nor the beat: `test_api`, `test_cascade_cancel`, `test_console_approve`, `test_console_dispatch`, `test_console_escalations`, `test_console_freeze`, `test_console_instruction`, `test_console_quarantine`, `test_console_reject`, `test_console_text_boundary`, `test_intake_interstitial`, `test_lifecycle`, `test_notice_page`, `test_reason_visible`, `test_session`, `test_session_oidc`, `test_stale_clock` and `test_verification`. That they cannot reach either σ is a reading, not a run:
  - the only product caller of `verify_export` is `worker._terminal` (`worker.py:1530`, called from the beat at `:1743`);
  - the console route uses the unchanged `export_card`, and the ledger uses the unchanged `_canonical`;
  - the worker functions those modules import are `_arm_approved`, `_ingredients`, `_pending_cards`, `_recover_sealed_strand` and `_ratified_claims`.

**7. The dated documentation.** I checked every sentence of the new `EXPORT_FORMAT.md` paragraph against the bytes and my runs, on joined text (§3.8).
- The quoted A5 clause occurs verbatim in the A5 paragraph, which is unchanged (+19 −0).
- "true of the verifier's first sort only": true; base's A8 shapes raise in the second sort.
- "a traceback and no verdict line … a raise from … `verify.py`": measured at base (0 stdout lines; RAISES).
- "NaN is not JSON, but Python's `json` reads it": true; `json.loads('[NaN, Infinity, -Infinity, 1e400]')` gives `[nan, inf, -inf, inf]`.
- "The second sort is gone from both": true of the diff.
- "an event without `seq`, or seqs the one sort cannot order, make the bundle UNUSABLE": measured.
- "taken in the order that sort gave … their `seq` order whenever the seqs have one, as Libration's integer seqs always do": true (bigint; 0 of 105,930 NaN-free reorders).
- "a NaN beside numbers … read in the order it gave them": measured (the NaN "one sort's order" bundle is GREEN at the tip).
- "RED at MERKLE for the first card's leaf, exit 1": measured.
- **`read_export`'s new docstring** names TypeError for exactly what raises it (A9's row above; `_dec` on a non-string).
- **The A12 head comments** are true in both verifiers:
  - an unequal non-int seq is refused "(not an integer)" (rows NaN, inf, 2.0 with pin 99);
  - an equal float or bool goes to the row_hash compare (the A12 rows);
  - `_canonical` binds the literal (`12.0` never serializes as `12`).
- **`verifier/README.md`** (unchanged by the unit): its "never a stack trace" was false at base for A8 and is true at the tip.

**8. Bound files and ruling 123.** I ran `tools/stranger.py::check_source` at `1496ba3c`, between 17:17:37Z and 17:19:07Z:
```
check_source: REFUSED — packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_third_party_verifier.py
  differs: packages/spine/tests/test_third_party_verifier.py contract=823143676d9b60593d9012948f98d7e8912676b9a8b1fb76faf46a8c05ca8e4a file=4898fc2db945da7440281507b30f735baedbdf66279c2ef0238f8a3b359c51a6
  differs: verifier/verify_libration_export.py contract=8efda8b728381e0602aee9b0dbe945efe72a585383ced30d453ef57af5d5f049 file=c612822961be3a03930286ceb3d69c66378800e31d35fec0a796164f91fa3dac
```
- At base the same call printed `check_source at base: PASS, 14 files bound`.
- The other 12 bound files' digests are equal, and the unit leaves `tools/stranger_sources.json` unchanged.
- Consequence at this commit alone: `test_stranger` fails `FAILED (errors=44)`, and all 44 errors are that same `Refused`. Run at the tip together with `test_process_export`: `Ran 35 tests in 21.696s`.
- **As the ordinary door ruling 123's condition 1 requires, I sign these exact bytes at `1496ba3c`** (sha256 by `git show 1496ba3c:<path> | shasum -a 256`):
  - `verifier/verify_libration_export.py`: blob `12c5e23ad476d26eb7d5630748c385294dc897ad`, sha256 `c612822961be3a03930286ceb3d69c66378800e31d35fec0a796164f91fa3dac`
  - `packages/spine/tests/test_third_party_verifier.py`: blob `afa135a69902e8a2a7787c53cd83c7eca213ff3f`, sha256 `4898fc2db945da7440281507b30f735baedbdf66279c2ef0238f8a3b359c51a6`
- The landing owes the rest (see A3).

**9. The ledger.**
- **The row.** The fix bears on `R-S8.tamper` (`exchange/CAPABILITY_LEDGER.md:297`, AMBER), whose clause reads "while a card's own sort can still raise on seqs the first sort never compared, on main and at the tip alike (door 4628 A8; a cure owed)". That clause becomes false of `main` the moment this lands.
- **What the ledger's rules admit once it lands.**
  - The row's state stays AMBER. Its own reasons stand: the published verifier's OpenSSL path was witnessed only under emulation, and journey 5 was not in door 4579's run. My own CI could-not-verify stands too, and law :91 says a could-not-verify keeps a row AMBER.
  - The capability cell may be rewritten by the hand on landing (ruling 125).
  - The two witnesses may be added (both exist at the tip; rule 17's "AMBER naming a mechanism names a witness" holds).
  - This report may be added as evidence only once it is a tracked file (rule 12).
  - Rule 13 binds GREEN rows only.
- **Proposed replacement for exactly that clause.** It carries no date, count or run, per law :93.
  > and a card's events are taken in that sort's order, never sorted again, so seqs it never compared with each other are one verdict line in both verifiers, never a traceback or a raise (maker 4630; door 4628 A8; door 4755); seqs with no order among them (a NaN beside numbers, which is not JSON) are read in the order the interpreter's sort gives them, so such a bundle's verdict moved when the second sort went and can differ between Python versions, and a `seq` that is NaN, an infinity or a float is not refused (door 4755's F5; a cure recommended)
- **Witnesses to add:** `tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_CARDS_seqs_the_first_sort_never_compared_are_one_line_never_a_traceback` and `tests/test_proof_verify.py::ProofVerify::test_a_CARDS_seqs_the_first_sort_never_compared_are_one_line_never_a_raise`. State: AMBER, unchanged.

**10. The build against the plan (standing item 3).** Door 4628's A8, A9 and A12 plus the maker's written failure modes F1–F8 serve as the plan.
- The behaviour change is exactly two deleted lines, one per verifier. The rest is comments, one docstring, one dated paragraph and two witnesses.
- The maker's named departures are lawful:
  - the twin asserts each verifier's own leaf sentence (they have differed since door 4628's A11);
  - there is no NaN-free second case, because none exists in my fuzz.
- F2 (the two verifiers disagreeing) did not occur in any reading.
- F3's parenthesis ("Guarded by the modules' existing GREEN witnesses") does not hold for one regression path (see A2).

**11. What the machine may not do (standing item 4).** I attacked the stranger's entry (the CLI) and the in-tree reader with every shape above.
- At the tip, no traceback appeared (stderr 0 B in 32 of 32 CLI readings).
- No GREEN appeared without the pinned authority's token over the recomputed root.
- A pin with another row_hash was refused.
- The product's own routes and the worker's beat were driven through the reach set, all green at the tip: journeys 1–5, the living loop's loop-ends test, the terminal organ and the console export round trip.

**12. Privacy and tenancy (standing item 5).**
- `check_landing` reports `person-data: ✓ clean over 114 added line(s) in 6 file(s)`.
- My own scan of the added lines found only prose hits ("KeyError", "missing key").
- The data is fictional: UUID `…0000000000b8` and `_chained`'s fictional tenant.
- Verdict lines print UUIDs, seq reprs and checkpoint names only.
- No read or write path, and no tenancy code, changes.

**13. Whole modules and instruments (standing items 7 and 9).**
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 (17:32:11Z–17:32:12Z).
- `evals/check_landing.py --base aec4670b… --head 1496ba3c…`: exit 0, `✓ all five checks clean`.
  - Sealed set untouched; `fix_plan.md` and `HANDOFF_LOG.md` untouched.
  - Trailers parse as `unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md`.
- None of the sealed fifteen appears among the changed paths (`grep -x`). No canon file changed; 0 changed paths under `exchange/`, `evidence/` or `session/`; no founder marks in the six files.
- No census anchor or pinned set moves.
- Bound files: 2 of the 14 move, and the re-binding is owed (finding 8). The other 12 are equal.
- No web work.

**14. Lean (standing item 10).**
- `A8_CARD` is a module constant with one user (`_percard_bundle`). This follows the module's `A4_CARD`/`CP_ID` convention.
- `_percard_bundle` has two users.
- The three-line comments at each drop site explain an absence; they do not restate code.
- No dead code and no duplicated helper.

**15. Runtime and shard (standing item 11).**
- `partition` is identical at base and tip. `discover()` finds 153 modules at the tip, the test-module set at base equals the tip's (`diff` exit 0), and the `HEAVY` file sizes are equal.
- `test_proof_verify` falls in shard 2 of 6 and `test_third_party_verifier` in shard 3 (`partition(discover(), 6)`, imported; `main()` not run).
- Added work, timed DB-free: 0.079 s per CLI process (the twin runs it twice) and 0.48 ms in-tree. Both witnesses reuse setUpClass work their modules already pay for. That is negligible against the 1,800 s cap.

## What a person sees

- **The stranger.** At base, the stranger handed door 4628's bundle saw nothing on stdout and a Python traceback on stderr, exit 1: no verdict, no layer, no card. At the tip they see one line: `RED [merkle]: card 00000000-0000-4000-8000-0000000000a4 — a stored leaf does not equal sha256(0x00 ‖ row_hash)`, exit 1, nothing on stderr. That says what happened (refused), where (MERKLE) and which card. It does not say the real defect: the file carries a non-JSON `NaN` seq (A1's cure would say it).
- **A lawful export** (the only kind Libration makes). The stranger sees byte-identical output before and after: GREEN, with "head pinned and reached" or the HEAD NOT PINNED warning.
- **A self-consistent NaN-bearing bundle.** This is the one place a stranger can be told different things about the same bytes: by verifier version (newly, for leaves) and by Python version (pre-existing, for the chain).
- **Operators.** No console surface changes.

## BLOCKING

**None.**

## Advisory

- **A1. F5: recommend refusing a non-finite `seq` as UNUSABLE in both verifiers, as its own unit, before any later proof work (TH-1) relies on a NaN-free reading.**
  - Measured (finding 3): NaN's leaf order flips GREEN↔RED [merkle] between base and tip, pinned to the chain's own head included. The maker's "only an UNPINNED verdict or a RED" is refuted and must not be relayed into any record.
  - Pre-existing and identical at both commits: −Infinity, 2.5 and `1e400` ride inside a GREEN, pinned included; a NaN bundle's verdict and even its readability depend on the interpreter (3.12.14 against 3.14.3).
  - Smallest cure, both verifiers alike:
    - Before the one sort, refuse an event whose `seq` holds, at any depth, a float that is not finite (`not math.isfinite`). This is an iterative walk; depth is already capped.
    - Output: one line, `UNUSABLE: the bundle cannot be read (event seq nan is not a finite number)`; CLI exit 2; in-tree `unusable`.
    - It covers NaN, ±Infinity and overflowed standard numbers like `1e400`, and leaves finite floats and string seqs as they are today (door 4631's scoping).
    - Parse-time `parse_constant` would also refuse payload values; that is broader and needs its own assessment.
  - Its witness, red first: twin tests over `_chained` bundles whose seq is NaN, `[NaN]`, Infinity, −Infinity, and a file carrying `1e400` → UNUSABLE, one line, exit 2, both verifiers agreeing. The current A8 witnesses' expected verdict moves to UNUSABLE, and a dated `EXPORT_FORMAT.md` correction follows.
- **A2. My own sabotage survives: the format's promise that `events[]` file order decides no verdict now rests on one line and no witness.**
  - σ-own changes `for e in events:` to `for e in export["events"]:` in the `cards` fill (one hunk, +1 −1).
    - In the CLI: 17:46:14Z–17:52:08Z, `Ran 204 tests in 353.956s`, `OK`.
    - In-tree: 17:52:09Z–17:57:57Z, `Ran 204 tests in 347.506s`, `OK`.
    - Each was restored blob-equal with a clean tree.
  - DB-free on copies: the two-card lawful route-served export with `events[]` reversed is GREEN at base, at the tip, and at base with σ-own (the old second sort masked it). It is RED [merkle] at the tip with σ-own, pinned and unpinned (`own_demo.txt`).
  - The only reversals in any test are of `checkpoints` (`test_proof_verify.py:860`, `test_third_party_verifier.py:836,888`).
  - Maker 4630's F3 parenthesis ("Guarded by the modules' existing GREEN witnesses") is therefore not true for this path.
  - Cure: one twin witness. A lawful export (for example `test_third_party_verifier`'s shared bundle) with `events[]` reversed must verify GREEN in both verifiers. It is red under σ-own and green at the tip. No E\* test refuses σ-own, so it would carry signal.
- **A3. The landing owes ruling 123's re-binding in the same landing (a condition, not a defect of these bytes).**
  - Without it, `test_stranger` is `FAILED (errors=44)` and the oracle cannot be green.
  - Two digest lines move in `tools/stranger_sources.json`:
    - `test_third_party_verifier.py`: `823143676d9b…` → `4898fc2db945…`;
    - `verify_libration_export.py`: `8efda8b72838…` → `c612822961be…`.
  - `reviewed_base`, `required_ids` and the other 12 stay unchanged.
  - The refusal is recorded first (I reproduced it today; finding 8).
  - A bypass door answers "does this bind unreviewed bytes or weaken the instrument?".
  - Register entry. Its revert must be done together with the unit's, never alone: either one alone restores the refusal.
- **A4. The carried commit message's figure "The sixteen modules that name the verifiers, in one process: Ran 246 tests, OK" is `4b28f9a3`'s.**
  - At `1496ba3c` the same rule (`git grep -l 'proof.verify\|verify_libration_export' -- packages/spine/tests`) names 18 modules. `test_process_export` and `test_stranger` are new on main, and `test_stranger` is red at this commit alone.
  - The landing message must re-measure rather than relay it (§3.18). Every other sentence of the message is true of the re-cut, as I checked.
- **A5. Basis and retrievability for the landing.**
  - The commit declares `rulings 89 99 110 · exchange/RULINGS_2026-09-25.md`, which is on main.
  - Ruling 162 is in C's `RULINGS_2026-09-30.md` only. Main carries rulings through the part-15 range but not 162: `grep -c '^## 162 '` is 0 at `aec4670b` and at `85434a0e`. A landing that cites 162 needs it on main first (rule 36).
  - The commit message cites maker 4630's report, which is not tracked on main. Neither is door 4631's report, and nothing percard-related is under `evidence/` (0 paths). Carry the maker's report and this report under `evidence/` (rule 38; ledger rule 12).
- **A6. The ledger row `R-S8.tamper` owes the clause replacement of finding 9 at landing,** or it states something false of main.
- **A7. Cosmetic.** The new dated paragraph sits under a 2026-09-24 heading, which widens door 4628's A13 by one. `A8_CARD` has a single user.

## Could not verify

- **CI**: ubuntu, Python 3.12 with `psycopg`, CI's OpenSSL. Every module run here was macOS, Python 3.14.3, OpenSSL 3.6.3. My 3.12.14 evidence is DB-free only: the CLI on one NaN bundle, and the fuzz and sort-order diffs. The in-tree verifier was not run under 3.12.
- **The full oracle** at any commit: not run (the never-line). That the oracle is green at `1496ba3c` is therefore not established; at this commit alone `test_stranger` is red (A3).
- **E\* S2 over the 18 E\* modules** that reach neither verifier nor the beat: not run. Reach is established by reading only.
- **The re-binding commit, its bypass door's answer, and the oracle after it**: not built and not run.
- **That no genuine producer export can carry a non-finite `seq`**: reasoned from `bigint NOT NULL` and the canonical binding, not driven through the product with a tampered row.
- **The interpreter flip through the in-tree verifier**: only the CLI was run under both interpreters.
- **Python 3.10 and 3.11**: not available.
- **The live remote**: no fetch. `origin/main` was read from the shared store and moved during my review.
- **Served model and effort metadata, and what the token counter counts**: not available to me.

## Closure

- **Container.** `spine-intake-test-pg-4755` was created and removed by the modules' own `start_db`/`stop_db`. At the end the count is 0 and no volume name contains 4755.
- **Processes and worktree.** No process of mine remains (`ps` count 0). My worktree was removed (`worktree remove` exit 0; path gone; `worktree list` has 0 entries for 4755). Before removal, its `git status --porcelain` was empty, HEAD was `1496ba3c`, and 13 ignored `__pycache__` directories, written by a test subprocess despite `PYTHONDONTWRITEBYTECODE`, were deleted.
- **Scratch.** `<S>/4755/` holds my scripts (`run_tests.py`, `sigma.py`, `verdicts.py`, `f5_build.py`, `d4628_build.py`, `drive_lawful.py`, `drive_lawful2.py`, `own_demo.py`, `interp_build.py`, `fuzz_4755.py`, `sortdiff_4755.py`), the captures named above and the fictional bundles with their CA certificates. The two local test-authority private keys were deleted.
- **Harness refusals.** The harness refused nothing in this run.
- **Slips, disclosed.**
  1. My first re-cut identity check passed a space-joined `$F` that zsh does not split. It matched nothing and its exit 0 proved nothing; I redid it with explicit paths, which is how the `EXPORT_FORMAT.md` difference was found.
  2. `verdicts.py` first crashed in my own loader (a dataclass module must be in `sys.modules`); fixed and re-run.
  3. My first fuzz invocation passed `in` where the script wanted `nan`, so all four runs were NaN-excluded; re-run correctly.
  4. One echo line printed `$?` after a `$(…)` substitution, so it showed the wrong exits; re-run with each exit captured on its own, and only that run is reported.
  5. While waiting on background runs I spaced polls with fuzz loops whose output I discarded. I report nothing from them, and I stopped once I saw it was a wait by another name.
- **Cost.** The remaining-token counter read 14,976,427 after my first tool call and 14,493,584 at my last reading, a difference of 482,843; I have not established what it counts. About 190 tool calls, by my own rough tally, not a harness count. Wall time 17:10:58Z–17:59:22Z. Agents spawned: 0.

SAFE
